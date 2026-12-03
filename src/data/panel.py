"""Agregados de cada pestaña, cacheados por Streamlit.

Es la única capa que combina loader + queries + exportación: las pestañas
piden datos ya listos y no conocen DuckDB.
"""

import streamlit as st

from src.components import export
from src.data import loader, queries
from src.data.queries import Filters


@st.cache_data(show_spinner=False)
def panorama(filters: Filters) -> dict:
    conn = loader.get_connection()
    return {
        "kpis": queries.summary_kpis(conn, filters),
        "by_tc": queries.games_by_tc(conn, filters),
        "by_tc_elo": queries.results_by_tc_elo(conn, filters),
        "heatmap": queries.activity_heatmap(conn, filters),
    }


@st.cache_data(show_spinner=False)
def familias() -> list[str]:
    return queries.family_options(loader.get_connection())


@st.cache_data(show_spinner=False)
def aperturas(filters: Filters) -> dict:
    conn = loader.get_connection()
    return {
        "kpis": queries.openings_kpis(conn, filters),
        "top": queries.top_families(conn, filters),
        "profile": queries.family_profile(conn, filters),
        "variants": queries.opening_variants(conn, filters),
    }


@st.cache_data(show_spinner=False)
def aperturas_excel(filters: Filters) -> bytes:
    conn = loader.get_connection()
    return export.to_excel(
        {
            "Top familias": queries.top_families(conn, filters),
            "Perfil por familia": queries.family_profile(conn, filters),
            "Variantes ECO": queries.opening_variants(conn, filters),
        },
        detail=queries.detail_games(conn, filters),
    )
