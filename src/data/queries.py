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
        clauses.append(f"tipo_ritmo in ({marks})")
        params.extend(filters.tc_types)
    if filters.elo_bands:
        marks = ", ".join("?" for _ in filters.elo_bands)
        clauses.append(f"banda_elo in ({marks})")
        params.extend(filters.elo_bands)
    if filters.families:
        marks = ", ".join("?" for _ in filters.families)
        clauses.append(f"familia in ({marks})")
        params.extend(filters.families)
    return " and ".join(clauses), params


def family_options(conn) -> list[str]:
    return conn.execute(
        "select familia from games group by 1 order by count(*) desc, familia"
    ).df()["familia"].tolist()


def summary_kpis(conn, filters: Filters) -> dict:
    where, params = _where(filters)
    row = conn.execute(
        f"""
        select count(*) as total,
               avg(turnos) as promedio_turnos,
               100.0 * sum(case when resultado = '1-0' then 1 else 0 end) / count(*) as pct_victorias_blancas,
               100.0 * sum(case when resultado = '0-1' then 1 else 0 end) / count(*) as pct_victorias_negras
        from games where {where}
        """,
        params,
    ).fetchone()

    total, promedio_turnos, pct_blancas, pct_negras = row
    if not total:
        return {"total": 0, "promedio_turnos": None,
                "pct_victorias_blancas": None, "pct_victorias_negras": None}
    return {
        "total": int(total),
        "promedio_turnos": float(promedio_turnos),
        "pct_victorias_blancas": float(pct_blancas),
        "pct_victorias_negras": float(pct_negras),
    }


def games_by_tc(conn, filters: Filters) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"select tipo_ritmo, count(*) as partidas from games "
        f"where {where} group by 1 order by partidas desc",
        params,
    ).df()


def results_by_tc_elo(conn, filters: Filters) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select tipo_ritmo, banda_elo, count(*) as partidas,
               100.0 * sum(case when resultado = '1-0' then 1 else 0 end) / count(*) as pct_victorias_blancas,
               100.0 * sum(case when resultado = '0-1' then 1 else 0 end) / count(*) as pct_victorias_negras,
               100.0 * sum(case when resultado = '1/2-1/2' then 1 else 0 end) / count(*) as pct_tablas,
               100.0 * sum(case when resultado not in ('1-0', '0-1', '1/2-1/2')
                                then 1 else 0 end) / count(*) as pct_otros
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
        select numero_dia_semana, hora_utc, count(*) as partidas
        from games
        where {where} and hora_utc is not null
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
          (select familia from base group by 1 order by count(*) desc, familia limit 1) as familia_top,
          (select 100.0 * count(*) / (select count(*) from base) from base
             where familia = (select familia from base group by 1
                             order by count(*) desc, familia limit 1)) as pct_familia_top,
          100.0 * sum(case when motivo_fin = 'abandono' then 1 else 0 end) / count(*) as pct_abandono,
          100.0 * sum(case when motivo_fin = 'abandono' and turnos <= ?
                           then 1 else 0 end) / count(*) as pct_abandono_temprano,
          100.0 * sum(case when motivo_fin = 'jaque mate' then 1 else 0 end) / count(*) as pct_jaque_mate
        from base
        """,
        [*params, config.EARLY_ABANDON_TURNS],
    ).fetchone()

    if fila[0] is None:
        return {"familia_top": None, "pct_familia_top": None,
                "pct_abandono": None, "pct_abandono_temprano": None,
                "pct_jaque_mate": None}
    return {
        "familia_top": fila[0],
        "pct_familia_top": float(fila[1]),
        "pct_abandono": float(fila[2]),
        "pct_abandono_temprano": float(fila[3]),
        "pct_jaque_mate": float(fila[4]),
    }


def top_families(conn, filters: Filters, limit: int = 10,
                 min_games: int = config.MIN_GAMES) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select familia, count(*) as partidas,
               100.0 * sum(case when resultado = '1-0' then 1 else 0 end) / count(*) as pct_victorias_blancas,
               100.0 * sum(case when resultado = '0-1' then 1 else 0 end) / count(*) as pct_victorias_negras
        from games where {where}
        group by 1 having count(*) >= ?
        order by partidas desc, familia
        limit ?
        """,
        [*params, min_games, limit],
    ).df()


def family_profile(conn, filters: Filters,
                   min_games: int = config.MIN_GAMES) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select familia, avg(turnos) as promedio_turnos,
               100.0 * sum(case when motivo_fin = 'abandono' then 1 else 0 end) / count(*) as pct_abandono,
               count(*) as partidas
        from games where {where}
        group by 1 having count(*) >= ?
        order by partidas desc, familia
        """,
        [*params, min_games],
    ).df()


def opening_variants(conn, filters: Filters, limit: int = 50,
                     min_games: int = config.MIN_GAMES) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select codigo_eco, familia, apertura, count(*) as partidas,
               100.0 * sum(case when resultado = '1-0' then 1 else 0 end) / count(*) as pct_victorias_blancas,
               100.0 * sum(case when resultado = '0-1' then 1 else 0 end) / count(*) as pct_victorias_negras,
               100.0 * sum(case when motivo_fin = 'abandono' then 1 else 0 end) / count(*) as pct_abandono
        from games where {where}
        group by 1, 2, 3 having count(*) >= ?
        order by partidas desc, codigo_eco, familia, apertura
        limit ?
        """,
        [*params, min_games, limit],
    ).df()


def detail_games(conn, filters: Filters,
                 limit: int = config.EXPORT_DETAIL_LIMIT) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select partida_id, fecha, hora_utc, resultado, elo_blancas, elo_negras,
               codigo_eco, apertura, familia, tipo_ritmo, motivo_fin, turnos,
               banda_elo
        from games where {where}
        order by fecha, hora_utc, partida_id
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
            "Mate": "motivo_fin = 'jaque mate'",
            "Abandono": "motivo_fin = 'abandono'",
            "Por tiempo": "motivo_fin = 'tiempo'",
            "Tablas": "motivo_fin = 'tablas'",
        }
    gana, pierde = f"resultado = '{WIN[view]}'", f"resultado = '{LOSS[view]}'"
    return {
        "Das mate": f"motivo_fin = 'jaque mate' and {gana}",
        "Recibes mate": f"motivo_fin = 'jaque mate' and {pierde}",
        "Rival abandona": f"motivo_fin = 'abandono' and {gana}",
        "Abandonas": f"motivo_fin = 'abandono' and {pierde}",
        "Ganas por tiempo": f"motivo_fin = 'tiempo' and {gana}",
        "Pierdes por tiempo": f"motivo_fin = 'tiempo' and {pierde}",
        "Tablas": "resultado = '1/2-1/2'",
    }


def _outcome_columns(view: str) -> str:
    return ", ".join(
        f'100.0 * count(*) filter (where {condicion}) / count(*) as "{nombre}"'
        for nombre, condicion in outcome_conditions(view).items()
    )


def clock_kpis(conn, filters: Filters) -> dict:
    where, params = _where(filters)
    extra = ("" if filters.view == "general"
             else f" and resultado = '{LOSS[filters.view]}'")
    total, pct_tiempo, pct_abandono, turno_critico = conn.execute(
        f"""
        select count(*),
               100.0 * count(*) filter (where motivo_fin = 'tiempo'{extra}) / nullif(count(*), 0),
               100.0 * count(*) filter (where motivo_fin = 'abandono'{extra}) / nullif(count(*), 0),
               median(turnos) filter (where motivo_fin = 'tiempo'{extra})
        from games where {where}
        """,
        params,
    ).fetchone()
    return {"total": total, "pct_tiempo": pct_tiempo,
            "pct_abandono": pct_abandono, "turno_critico": turno_critico}


def family_outcomes(conn, filters: Filters,
                    min_games: int = config.MIN_GAMES) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select familia, count(*) as partidas, {_outcome_columns(filters.view)}
        from games where {where}
        group by 1 having count(*) >= ?
        order by partidas desc, familia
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
        where += f" and resultado = '{LOSS[filters.view]}'"
    return conn.execute(
        f"""
        with base as (
          select tipo_ritmo, motivo_fin, turnos from games
          where {where} and motivo_fin <> 'otro' and tipo_ritmo <> 'otro'
        ),
        q as (
          select tipo_ritmo, motivo_fin, count(*) as partidas,
                 quantile_cont(turnos, 0.25) as q1,
                 median(turnos) as mediana,
                 quantile_cont(turnos, 0.75) as q3
          from base group by 1, 2
        )
        select q.tipo_ritmo, q.motivo_fin, q.partidas, q.q1, q.mediana, q.q3,
               min(b.turnos) filter (where b.turnos >= q.q1 - 1.5 * (q.q3 - q.q1)) as bajo,
               max(b.turnos) filter (where b.turnos <= q.q3 + 1.5 * (q.q3 - q.q1)) as alto
        from q join base b using (tipo_ritmo, motivo_fin)
        group by all
        order by 1, 2
        """,
        params,
    ).df()


def top_openings(conn, filters: Filters, side: str, limit: int = 5,
                 min_games: int = config.MIN_GAMES) -> pd.DataFrame:
    where, params = _where(filters)
    nombre = "apertura" if filters.families else "familia"
    return conn.execute(
        f"""
        select {nombre} as apertura, mode(codigo_eco::varchar) as codigo_eco,
               count(*) as partidas,
               100.0 * count(*) filter (where resultado = ?) / count(*) as pct_victorias,
               100.0 * count(*) filter (where resultado = ?) / count(*) as pct_derrotas
        from games where {where} and lado_apertura = ?
        group by 1 having count(*) >= ?
        order by pct_victorias desc, partidas desc, apertura
        limit ?
        """,
        [WIN[side], LOSS[side], *params, side, min_games, limit],
    ).df()


def loss_by_eco_tc(conn, filters: Filters,
                   min_games: int = config.MIN_GAMES) -> pd.DataFrame:
    where, params = _where(filters)
    return conn.execute(
        f"""
        select grupo_eco, tipo_ritmo, count(*) as partidas,
               100.0 * count(*) filter (where resultado = ?) / count(*) as pct_derrota
        from games where {where} and grupo_eco <> 'sin dato' and tipo_ritmo <> 'otro'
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
        f"select 100.0 * count(*) filter (where resultado = ?) / nullif(count(*), 0) "
        f"from games where {where}",
        [derrota, *params],
    ).fetchone()[0]

    def mejor(columna: str):
        return conn.execute(
            f"""
            select {columna},
                   100.0 * count(*) filter (where resultado = ?) / count(*) as pct_derrota
            from games where {where} and grupo_eco <> 'sin dato' and tipo_ritmo <> 'otro'
            group by 1 having count(*) >= ?
            order by pct_derrota, 1
            limit 1
            """,
            [derrota, *params, min_games],
        ).fetchone()

    grupo, ritmo = mejor("grupo_eco"), mejor("tipo_ritmo")
    aperturas = top_openings(conn, filters, filters.side, 1, min_games)
    apertura = None if aperturas.empty else aperturas.iloc[0]
    return {
        "pct_derrota_total": base,
        "grupo_eco": grupo[0] if grupo else None,
        "pct_derrota_grupo_eco": grupo[1] if grupo else None,
        "tipo_ritmo": ritmo[0] if ritmo else None,
        "apertura": None if apertura is None else apertura["apertura"],
        "reduccion": None if apertura is None else base - float(apertura["pct_derrotas"]),
    }
