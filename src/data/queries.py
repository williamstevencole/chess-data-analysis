"""Consultas agregadas sobre la vista `games`. Sin dependencias de Streamlit."""

from dataclasses import dataclass

import pandas as pd

from src import config


@dataclass(frozen=True)
class Filters:
    turn_min: int = 0
    turn_max: int = 300
    tc_types: tuple[str, ...] = ()
    elo_bands: tuple[str, ...] = ()
    color: str = "todos"  # todos | blancas | negras
    families: tuple[str, ...] = ()  # vacío = todas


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
    """Familias de apertura ordenadas por volumen."""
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
