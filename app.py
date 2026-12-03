import streamlit as st

from src.components import filters as filters_ui
from src.components import layout
from src.data import loader
from src.tabs import aperturas, introduccion, panorama, probabilidades, recomendador
from src.theme import load
from src.theme import plotly_theme


TABS = {
    "introduccion": introduccion,
    "panorama": panorama,
    "aperturas": aperturas,
    "probabilidades": probabilidades,
    "recomendador": recomendador,
}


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

    st.session_state.setdefault("tab", "introduccion")
    activa = st.session_state["tab"]

    layout.header(activa)
    layout.subtitle(activa)

    if activa == "introduccion":
        with st.container(key="tab_body_introduccion"):
            TABS[activa].render()
        return

    izquierda, derecha = st.columns([324, 1336], gap="medium")
    with izquierda:
        filtros = filters_ui.render_card(activa)
    with derecha:
        espacios = {clave: st.empty() for clave in TABS}
        with espacios[activa].container(key=f"tab_body_{activa}"):
            TABS[activa].render(filtros)


main()
