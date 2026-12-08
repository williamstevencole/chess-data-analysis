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
        "global": queries.summary_kpis(conn, filters),
        "top": queries.top_families(conn, filters),
        "early": queries.early_abandon_by_family(conn, filters),
        "variants": queries.opening_variants(conn, filters),
    }


@st.cache_data(show_spinner=False)
def aperturas_excel(filters: Filters) -> bytes:
    conn = loader.get_connection()
    return export.to_excel(
        {
            "Top familias": queries.top_families(conn, filters),
            "Perfil por familia": queries.family_profile(conn, filters),
            "Derrota temprana": queries.early_abandon_by_family(conn, filters),
            "Variantes ECO": queries.opening_variants(conn, filters),
        },
        detail=queries.detail_games(conn, filters),
    )


@st.cache_data(show_spinner=False)
def reloj(filters: Filters) -> dict:
    conn = loader.get_connection()
    return {
        "kpis": queries.clock_kpis(conn, filters),
        "families": queries.family_outcomes(conn, filters),
        "phases": queries.phase_outcomes(conn, filters),
        "turns": queries.turn_distribution(conn, filters),
    }


@st.cache_data(show_spinner=False)
def recomendador(filters: Filters) -> dict:
    conn = loader.get_connection()
    return {
        "kpis": queries.recommendation(conn, filters),
        "white": queries.top_openings(conn, filters, "blancas"),
        "black": queries.top_openings(conn, filters, "negras"),
        "eco": queries.loss_by_eco_tc(conn, filters),
    }


@st.cache_data(show_spinner=False)
def reloj_excel(filters: Filters) -> bytes:
    conn = loader.get_connection()
    return export.to_excel(
        {
            "Desenlace por familia": queries.family_outcomes(conn, filters),
            "Desenlace por fase": queries.phase_outcomes(conn, filters),
            "Turnos por ritmo": queries.turn_distribution(conn, filters),
        },
        detail=queries.detail_games(conn, filters),
    )


@st.cache_data(show_spinner=False)
def recomendador_excel(filters: Filters) -> bytes:
    conn = loader.get_connection()
    return export.to_excel(
        {
            "Top blancas": queries.top_openings(conn, filters, "blancas"),
            "Top negras": queries.top_openings(conn, filters, "negras"),
            "Derrota por ECO y ritmo": queries.loss_by_eco_tc(conn, filters),
        },
        detail=queries.detail_games(conn, filters),
    )
