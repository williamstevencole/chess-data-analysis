import html
from contextlib import contextmanager

import streamlit as st

TABS = {
    "introduccion": {
        "boton": "Introducción al dashboard",
        "numero": "INICIO",
        "titulo": "BIENVENIDA AL DASHBOARD",
        "descripcion": "Qué muestra el dashboard, cómo usar los filtros y dónde leer el manual.",
    },
    "panorama": {
        "boton": "Panorama competitivo y dinámica por ritmo",
        "numero": "TAB 1",
        "titulo": "PANORAMA COMPETITIVO Y DINÁMICA POR RITMO",
        "descripcion": ("Volumen, resultados y ritmo de juego de la muestra. "
                        "Los filtros de la izquierda se aplican a toda la pestaña."),
    },
    "aperturas": {
        "boton": "Auditoría de aperturas y abandono temprano",
        "numero": "TAB 2",
        "titulo": "AUDITORÍA DE APERTURAS Y ABANDONO TEMPRANO",
        "descripcion": ("Qué se juega, con qué resultado y cómo termina cada "
                        "familia de apertura."),
    },
    "probabilidades": {
        "boton": "Probabilidades y supervivencia de reloj",
        "numero": "TAB 3",
        "titulo": "PROBABILIDADES Y SUPERVIVENCIA DE RELOJ",
        "descripcion": ("Cómo y en qué turno terminan las partidas: tiempo, "
                        "abandono, mate o tablas."),
    },
    "recomendador": {
        "boton": "Recomendador estratégico de repertorio",
        "numero": "TAB 4",
        "titulo": "RECOMENDADOR ESTRATÉGICO DE REPERTORIO",
        "descripcion": ("Aperturas y ritmos con mejores resultados en la muestra. "
                        "Son asociaciones, no garantías."),
    },
}
KNIGHT = "app/static/img/knight.png"


def _ir(clave: str) -> None:
    st.session_state["tab"] = clave


def header(active: str) -> None:
    with st.container(key="header_box"):
        titulo, *chips = st.columns([3.8] + [1] * len(TABS), gap="small",
                                    vertical_alignment="center")
        with titulo:
            st.markdown(
                f'<div class="dash-title"><img src="{KNIGHT}" alt="">'
                "<span>DASHBOARD DE RENDIMIENTO<br>"
                "TÁCTICO Y GESTIÓN EN AJEDREZ</span></div>",
                unsafe_allow_html=True,
            )
        for col, (clave, meta) in zip(chips, TABS.items()):
            with col:
                st.button(
                    meta["boton"], key=f"nav_{clave}",
                    type="primary" if clave == active else "secondary",
                    on_click=_ir, args=(clave,),
                )


def subtitle(active: str) -> None:
    meta = TABS[active]
    st.markdown(
        f"""
        <div class="subtitle-row">
          <div class="subtitle-main">
            <div class="subtitle-label">TÍTULO PESTAÑA ACTUAL</div>
            <div class="subtitle-title"><span class="tab-num">{html.escape(meta["numero"])}</span>: {html.escape(meta["titulo"])}</div>
            <div class="subtitle-desc">{html.escape(meta["descripcion"])}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


@contextmanager
def chart_card(title: str, key: str):
    with st.container(key=f"card_{key}"):
        st.markdown(f'<div class="card-title">{html.escape(title)}</div>',
                    unsafe_allow_html=True)
        yield
