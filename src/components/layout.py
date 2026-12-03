"""Cabecera con navegación, subtítulo de pestaña y títulos de sección."""

import html

import streamlit as st

from src.components import filters as filters_ui
from src.data.queries import Filters

TABS = {
    "panorama": {
        "boton": "PANORAMA COMPETITIVO Y DINÁMICA POR RITMO",
        "titulo": "TAB 1: PANORAMA COMPETITIVO Y DINÁMICA POR RITMO",
        "descripcion": ("Volumen, resultados y ritmo de juego de la muestra. "
                        "Los filtros de la izquierda se aplican a toda la pestaña."),
    },
    "aperturas": {
        "boton": "AUDITORÍA DE APERTURAS Y ABANDONO TEMPRANO",
        "titulo": "TAB 2: AUDITORÍA DE APERTURAS Y ABANDONO TEMPRANO",
        "descripcion": ("Qué se juega, con qué resultado y cómo termina cada "
                        "familia de apertura."),
    },
}
PROXIMAS = (
    ("probabilidades", "PROBABILIDADES Y FIN DE PARTIDA"),
    ("recomendador", "RECOMENDADOR ESTRATÉGICO DE REPERTORIO"),
)


def _ir(clave: str) -> None:
    st.session_state["tab"] = clave


def header(active: str) -> None:
    with st.container(border=True, key="header_box"):
        titulo, *chips = st.columns([3.1, 1, 1, 1, 1])
        with titulo:
            st.markdown(
                '<div class="dash-title"><span class="knight">♞</span>'
                "<span>DASHBOARD DE RENDIMIENTO<small>TÁCTICO Y GESTIÓN EN "
                "AJEDREZ</small></span></div>",
                unsafe_allow_html=True,
            )
        for col, (clave, meta) in zip(chips[:2], TABS.items()):
            with col:
                st.button(
                    meta["boton"], key=f"nav_{clave}",
                    type="primary" if clave == active else "secondary",
                    on_click=_ir, args=(clave,),
                )
        for col, (clave, etiqueta) in zip(chips[2:], PROXIMAS):
            with col:
                st.button(etiqueta, key=f"nav_{clave}", disabled=True)


def subtitle(active: str, filtros: Filters) -> None:
    meta = TABS[active]
    pills = "".join(f'<span class="pill">{html.escape(p)}</span>'
                    for p in filters_ui.summary_pills(filtros))
    st.markdown(
        f"""
        <div class="subtitle-row">
          <div>
            <div class="subtitle-label">TÍTULO PESTAÑA ACTUAL</div>
            <div class="subtitle-title">{html.escape(meta["titulo"])}</div>
          </div>
          <div class="subtitle-desc">{html.escape(meta["descripcion"])}</div>
          <div class="subtitle-filters">
            <span class="label">Filtros seleccionados</span>{pills}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section(title: str) -> None:
    st.markdown(f'<div class="section-title">{html.escape(title)}</div>',
                unsafe_allow_html=True)
