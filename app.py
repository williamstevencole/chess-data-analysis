"""Entrada del dashboard: monta tema, cabecera, filtros y pestaña activa."""

import streamlit as st

from src.components import filters as filters_ui
from src.components import layout
from src.data import loader
from src.tabs import aperturas, panorama
from src.theme import load
from src.theme import plotly_theme


def main() -> None:
    st.set_page_config(
        page_title="Dashboard de Ajedrez",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    load()
    plotly_theme.register()

    if not loader.parquet_exists():
        st.error(
            "Falta el cache de datos. Ejecuta `python scripts/build_cache.py` "
            "antes de abrir el dashboard."
        )
        return

    st.session_state.setdefault("tab", "panorama")
    activa = st.session_state["tab"]

    layout.header(activa)
    layout.subtitle(activa, filters_ui.current_filters())

    izquierda, derecha = st.columns([1, 3.3], gap="large")
    with izquierda:
        filtros = filters_ui.render_card(activa)
    with derecha:
        if activa == "panorama":
            panorama.render(filtros)
        else:
            aperturas.render(filtros)


main()
