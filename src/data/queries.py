from dataclasses import dataclass

import pandas as pd

from src import config


@dataclass(frozen=True)
class Filters:
    turn_min: int = 0
    turn_max: int = 300
    tc_types: tuple[str, ...] = ()
    elo_bands: tuple[str, ...] = ()
    color: str = "todos"
    families: tuple[str, ...] = ()
    side: str = "blancas"
    view: str = "general"


def _where(filters: Filters) -> tuple[str, list]:
    clauses = ["turnos between ? and ?"]
    params: list = [filters.turn_min, filters.turn_max]
    if filters.tc_types:
        marks = ", ".join("?" for _ in filters.tc_types)
        clauses.append(f"tc_type in ({marks})")
        params.extend(filters.tc_types)
    if filters.elo_bands:
        marks = ", ".join("?" for _ in filters.elo_bands)
        clauses.append(f"elo_band in ({marks})")
        params.extend(filters.elo_bands)
    if filters.families:
        marks = ", ".join("?" for _ in filters.families)
        clauses.append(f"family in ({marks})")
        params.extend(filters.families)
    return " and ".join(clauses), params


def family_options(conn) -> list[str]:
    return conn.execute(
        "select family from games group by 1 order by count(*) desc, family"
    ).df()["family"].tolist()


def summary_kpis(conn, filters: Filters) -> dict:
    where, params = _where(filters)
    row = conn.execute(
        f"""
        select count(*) as total,
               avg(turnos) as avg_turns,
               100.0 * sum(case when Result = '1-0' then 1 else 0 end) / count(*) as white_pct,
               100.0 * sum(case when Result = '0-1' then 1 else 0 end) / count(*) as black_pct
        from games where {where}
        """,
        params,
    ).fetchone()

    total, avg_turns, white_pct, black_pct = row
    if not total:
        return {"total": 0, "avg_turns": None, "white_win_pct": None,
                "black_win_pct": None}
    return {
        "total": int(total),
        "avg_turns": float(avg_turns),
        "white_win_pct": float(white_pct),
        "black_win_pct": float(black_pct),
    }


def games_by_tc(conn, filters: Filters) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"select tc_type, count(*) as partidas from games where {where} "
        f"group by 1 order by partidas desc",
        params,
    ).df()


def results_by_tc_elo(conn, filters: Filters) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select tc_type, elo_band, count(*) as partidas,
               100.0 * sum(case when Result = '1-0' then 1 else 0 end) / count(*) as white_pct,
               100.0 * sum(case when Result = '0-1' then 1 else 0 end) / count(*) as black_pct,
               100.0 * sum(case when Result = '1/2-1/2' then 1 else 0 end) / count(*) as draw_pct,
               100.0 * sum(case when Result not in ('1-0', '0-1', '1/2-1/2')
                                then 1 else 0 end) / count(*) as other_pct
        from games where {where}
        group by 1, 2
        order by 1, 2
        """,
        params,
    ).df()


def activity_heatmap(conn, filters: Filters) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select weekday, hour, count(*) as partidas
        from games
        where {where} and hour is not null
        group by 1, 2
        order by 1, 2
        """,
        params,
    ).df()


def openings_kpis(conn, filters: Filters) -> dict:
    where, params = _where(filters)
    fila = conn.execute(
        f"""
        with base as (select * from games where {where})
        select
          (select family from base group by 1 order by count(*) desc, family limit 1) as top_family,
          (select 100.0 * count(*) / (select count(*) from base) from base
             where family = (select family from base group by 1
                             order by count(*) desc, family limit 1)) as top_family_pct,
          100.0 * sum(case when ended_by = 'abandono' then 1 else 0 end) / count(*) as abandon_pct,
          100.0 * sum(case when ended_by = 'abandono' and turnos <= ?
                           then 1 else 0 end) / count(*) as early_abandon_pct,
          100.0 * sum(case when ended_by = 'jaque mate' then 1 else 0 end) / count(*) as mate_pct
        from base
        """,
        [*params, config.EARLY_ABANDON_TURNS],
    ).fetchone()

    if fila[0] is None:
        return {"top_family": None, "top_family_pct": None, "abandon_pct": None,
                "early_abandon_pct": None, "mate_pct": None}
    return {
        "top_family": fila[0],
        "top_family_pct": float(fila[1]),
        "abandon_pct": float(fila[2]),
        "early_abandon_pct": float(fila[3]),
        "mate_pct": float(fila[4]),
    }


def top_families(conn, filters: Filters, limit: int = 10,
                 min_games: int = config.MIN_GAMES) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select family, count(*) as partidas,
               100.0 * sum(case when Result = '1-0' then 1 else 0 end) / count(*) as white_pct,
               100.0 * sum(case when Result = '0-1' then 1 else 0 end) / count(*) as black_pct
        from games where {where}
        group by 1 having count(*) >= ?
        order by partidas desc, family
        limit ?
        """,
        [*params, min_games, limit],
    ).df()


def family_profile(conn, filters: Filters,
                   min_games: int = config.MIN_GAMES) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select family, avg(turnos) as avg_turns,
               100.0 * sum(case when ended_by = 'abandono' then 1 else 0 end) / count(*) as abandon_pct,
               count(*) as partidas
        from games where {where}
        group by 1 having count(*) >= ?
        order by partidas desc, family
        """,
        [*params, min_games],
    ).df()


def early_abandon_by_family(conn, filters: Filters, limit: int = 10,
                            min_games: int = config.MIN_GAMES) -> pd.DataFrame:
    """Porcentaje de partidas en que el jugador que lleva la familia pierde
    por abandono antes del turno EARLY_ABANDON_TURNS."""
    where, params = _where(filters)
    return conn.execute(
        f"""
        select family, opening_side, count(*) as partidas,
               100.0 * count(*) filter (
                   where ended_by = 'abandono' and turnos <= ?
                     and ((opening_side = 'blancas' and Result = '0-1')
                          or (opening_side = 'negras' and Result = '1-0'))
               ) / count(*) as early_loss_pct
        from games where {where}
        group by 1, 2 having count(*) >= ?
        order by early_loss_pct desc, partidas desc, family
        limit ?
        """,
        [config.EARLY_ABANDON_TURNS, *params, min_games, limit],
    ).df()


def opening_variants(conn, filters: Filters, limit: int = 50,
                     min_games: int = config.MIN_GAMES) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select ECO, family, Opening, count(*) as partidas,
               100.0 * sum(case when Result = '1-0' then 1 else 0 end) / count(*) as white_pct,
               100.0 * sum(case when Result = '0-1' then 1 else 0 end) / count(*) as black_pct,
               100.0 * sum(case when ended_by = 'abandono' then 1 else 0 end) / count(*) as abandon_pct
        from games where {where}
        group by 1, 2, 3 having count(*) >= ?
        order by partidas desc, ECO, family, Opening
        limit ?
        """,
        [*params, min_games, limit],
    ).df()


def detail_games(conn, filters: Filters,
                 limit: int = config.EXPORT_DETAIL_LIMIT) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select Site, UTCDate, UTCTime, Result, WhiteElo, BlackElo, ECO, Opening,
               family, tc_type, ended_by, turnos, elo_band
        from games where {where}
        order by UTCDate, UTCTime, Site
        limit ?
        """,
        [*params, limit],
    ).df()


PHASES = ("1-10", "11-20", "21-30", "31-40", "41-50", "51+")
LOSS = {"blancas": "0-1", "negras": "1-0"}
WIN = {"blancas": "1-0", "negras": "0-1"}


def outcome_conditions(view: str) -> dict[str, str]:
    if view == "general":
        return {
            "Mate": "ended_by = 'jaque mate'",
            "Abandono": "ended_by = 'abandono'",
            "Por tiempo": "ended_by = 'tiempo'",
            "Tablas": "ended_by = 'tablas'",
        }
    gana, pierde = f"Result = '{WIN[view]}'", f"Result = '{LOSS[view]}'"
    return {
        "Das mate": f"ended_by = 'jaque mate' and {gana}",
        "Recibes mate": f"ended_by = 'jaque mate' and {pierde}",
        "Rival abandona": f"ended_by = 'abandono' and {gana}",
        "Abandonas": f"ended_by = 'abandono' and {pierde}",
        "Ganas por tiempo": f"ended_by = 'tiempo' and {gana}",
        "Pierdes por tiempo": f"ended_by = 'tiempo' and {pierde}",
        "Tablas": "Result = '1/2-1/2'",
    }


def _outcome_columns(view: str) -> str:
    return ", ".join(
        f'100.0 * count(*) filter (where {condicion}) / count(*) as "{nombre}"'
        for nombre, condicion in outcome_conditions(view).items()
    )


def _derrota_tiempo_abandono(view: str) -> str:
    """Porcentaje que termina por tiempo o abandono. En perspectiva de un color
    solo cuenta las derrotas de ese color."""
    if view == "general":
        condicion = "ended_by in ('tiempo', 'abandono')"
        nombre = "Tiempo o abandono"
    else:
        condicion = f"ended_by in ('tiempo', 'abandono') and Result = '{LOSS[view]}'"
        nombre = "Derrota por tiempo o abandono"
    return f'100.0 * count(*) filter (where {condicion}) / count(*) as "{nombre}"'


def clock_kpis(conn, filters: Filters) -> dict:
    where, params = _where(filters)
    extra = ("" if filters.view == "general"
             else f" and Result = '{LOSS[filters.view]}'")
    total, tiempo, abandono, critico = conn.execute(
        f"""
        select count(*),
               100.0 * count(*) filter (where ended_by = 'tiempo'{extra}) / nullif(count(*), 0),
               100.0 * count(*) filter (where ended_by = 'abandono'{extra}) / nullif(count(*), 0),
               median(turnos) filter (where ended_by = 'tiempo'{extra})
        from games where {where}
        """,
        params,
    ).fetchone()
    return {"total": total, "time_pct": tiempo, "abandon_pct": abandono,
            "critical_turn": critico}


def family_outcomes(conn, filters: Filters,
                    min_games: int = config.MIN_GAMES) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select family, count(*) as partidas, {_derrota_tiempo_abandono(filters.view)},
               {_outcome_columns(filters.view)}
        from games where {where}
        group by 1 having count(*) >= ?
        order by partidas desc, family
        """,
        [*params, min_games],
    ).df()


def phase_outcomes(conn, filters: Filters) -> pd.DataFrame:
    where, params = _where(filters)
    casos = " ".join(f"when turnos <= {10 * (i + 1)} then {i}"
                     for i in range(len(PHASES) - 1))
    df = conn.execute(
        f"""
        select case {casos} else {len(PHASES) - 1} end as orden,
               count(*) as partidas, {_outcome_columns(filters.view)}
        from games where {where}
        group by 1 order by 1
        """,
        params,
    ).df()
    df.insert(0, "fase", [PHASES[int(i)] for i in df["orden"]])
    return df.drop(columns="orden")


def turn_distribution(conn, filters: Filters) -> pd.DataFrame:
    where, params = _where(filters)
    if filters.view != "general":
        where += f" and Result = '{LOSS[filters.view]}'"
    return conn.execute(
        f"""
        with base as (
          select tc_type, ended_by, turnos from games
          where {where} and ended_by <> 'otro' and tc_type <> 'otro'
        ),
        q as (
          select tc_type, ended_by, count(*) as partidas,
                 quantile_cont(turnos, 0.25) as q1,
                 median(turnos) as mediana,
                 quantile_cont(turnos, 0.75) as q3
          from base group by 1, 2
        )
        select q.tc_type, q.ended_by, q.partidas, q.q1, q.mediana, q.q3,
               min(b.turnos) filter (where b.turnos >= q.q1 - 1.5 * (q.q3 - q.q1)) as bajo,
               max(b.turnos) filter (where b.turnos <= q.q3 + 1.5 * (q.q3 - q.q1)) as alto
        from q join base b using (tc_type, ended_by)
        group by all
        order by 1, 2
        """,
        params,
    ).df()


def top_openings(conn, filters: Filters, side: str, limit: int = 5,
                 min_games: int = config.MIN_GAMES) -> pd.DataFrame:
    where, params = _where(filters)
    nombre = "Opening" if filters.families else "family"
    return conn.execute(
        f"""
        select {nombre} as apertura, mode(ECO::varchar) as eco, count(*) as partidas,
               100.0 * count(*) filter (where Result = ?) / count(*) as win_pct,
               100.0 * count(*) filter (where Result = ?) / count(*) as loss_pct
        from games where {where} and opening_side = ?
        group by 1 having count(*) >= ?
        order by win_pct desc, partidas desc, apertura
        limit ?
        """,
        [WIN[side], LOSS[side], *params, side, min_games, limit],
    ).df()


def loss_by_eco_tc(conn, filters: Filters,
                   min_games: int = config.MIN_GAMES) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select eco_group, tc_type, count(*) as partidas,
               100.0 * count(*) filter (where Result = ?) / count(*) as loss_pct
        from games where {where} and eco_group <> 'sin dato' and tc_type <> 'otro'
        group by 1, 2 having count(*) >= ?
        order by 1, 2
        """,
        [LOSS[filters.side], *params, min_games],
    ).df()


def recommendation(conn, filters: Filters,
                   min_games: int = config.MIN_GAMES) -> dict:
    where, params = _where(filters)
    derrota = LOSS[filters.side]
    base = conn.execute(
        f"select 100.0 * count(*) filter (where Result = ?) / nullif(count(*), 0) "
        f"from games where {where}",
        [derrota, *params],
    ).fetchone()[0]

    # Mejor combinación de estructura ECO y ritmo, evaluada en conjunto.
    combo = conn.execute(
        f"""
        select eco_group, tc_type,
               100.0 * count(*) filter (where Result = ?) / count(*) as loss_pct
        from games where {where} and eco_group <> 'sin dato' and tc_type <> 'otro'
        group by 1, 2 having count(*) >= ?
        order by loss_pct, 1, 2
        limit 1
        """,
        [derrota, *params, min_games],
    ).fetchone()

    aperturas = top_openings(conn, filters, filters.side, 1, min_games)
    apertura = None if aperturas.empty else aperturas.iloc[0]
    return {
        "total_loss_pct": base,
        "eco_group": combo[0] if combo else None,
        "eco_group_loss_pct": combo[2] if combo else None,
        "tc_type": combo[1] if combo else None,
        "opening": None if apertura is None else apertura["apertura"],
        "reduction": None if apertura is None else base - float(apertura["loss_pct"]),
    }
