"""Tarjeta de filtros y exportación a Excel."""

import streamlit as st

from src import config
from src.data import panel
from src.data.queries import Filters

COLOR_LABELS = {"todos": "Todas", "blancas": "Blancas", "negras": "Negras",
                "ambas": "Blancas y negras"}
DEFAULT_TURNOS = (0, 300)


def filter_key(f: Filters) -> tuple[str, str, str, str, str, str]:
    """Serializa los filtros para cachear agregados y para tests."""
    return (
        str(f.turn_min),
        str(f.turn_max),
        "|".join(f.tc_types),
        "|".join(f.elo_bands),
        f.color,
        "|".join(f.families),
    )


def _ritmos() -> tuple[str, ...]:
    return tuple(t for t in config.TC_ORDER
                 if st.session_state.get(f"f_tc_{t}", True))


def _bandas() -> tuple[str, ...]:
    return tuple(b for b in config.ELO_ORDER
                 if st.session_state.get(f"f_elo_{b}", True))


def _color() -> str:
    blancas = st.session_state.get("f_color_blancas", False)
    negras = st.session_state.get("f_color_negras", False)
    if blancas and negras:
        return "ambas"
    if blancas:
        return "blancas"
    if negras:
        return "negras"
    return "todos"


def _familia() -> tuple[str, ...]:
    elegida = st.session_state.get("f_family", "Todas")
    return () if elegida in (None, "Todas") else (elegida,)


def current_filters() -> Filters:
    """Lee los filtros desde el estado de la sesión (sin dibujar widgets)."""
    turnos = st.session_state.get("f_turn", DEFAULT_TURNOS)
    return Filters(
        turn_min=turnos[0],
        turn_max=turnos[1],
        tc_types=_ritmos(),
        elo_bands=_bandas(),
        color=_color(),
        families=_familia(),
    )


def summary_pills(f: Filters) -> list[str]:
    """Etiquetas cortas con los filtros activos."""
    pills = [f"Turnos {f.turn_min}–{f.turn_max}"]
    if len(f.tc_types) < len(config.TC_ORDER):
        nombres = [config.TC_SHORT.get(t, t) for t in f.tc_types]
        pills.append("Ritmo: " + (", ".join(nombres) or "ninguno"))
    if len(f.elo_bands) < len(config.ELO_ORDER):
        nombres = [b.split(" (")[0] for b in f.elo_bands]
        pills.append("Elo: " + (", ".join(nombres) or "ninguno"))
    if f.families:
        pills.append("Apertura: " + f.families[0])
    if f.color != "todos":
        pills.append(f"Color: {COLOR_LABELS[f.color].lower()}")
    return pills[:3]


def _boton_excel(f: Filters) -> None:
    clave = filter_key(f)
    if st.button("📊 Exportar datos a Excel", key="export_excel", width="stretch"):
        with st.spinner("Generando Excel…"):
            st.session_state["excel_bytes"] = panel.aperturas_excel(f)
            st.session_state["excel_key"] = clave
    if st.session_state.get("excel_key") == clave and "excel_bytes" in st.session_state:
        st.download_button(
            "Descargar Excel",
            data=st.session_state["excel_bytes"],
            file_name="auditoria_aperturas.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="download_excel",
            width="stretch",
        )
        st.caption(f"Detalle: máx. {config.EXPORT_DETAIL_LIMIT:,} partidas."
                   .replace(",", "."))


def render_card(active_tab: str = "panorama") -> Filters:
    with st.container(border=True, key="filter_card"):
        st.markdown(
            '<div class="filter-title">FILTROS DE<br>COMPORTAMIENTO</div>',
            unsafe_allow_html=True,
        )

        if active_tab == "aperturas":
            st.markdown('<div class="filter-section">Familia de aperturas</div>',
                        unsafe_allow_html=True)
            st.selectbox(
                "Familia de aperturas", ["Todas"] + panel.familias(),
                key="f_family", label_visibility="collapsed",
            )
            st.markdown('<div class="filter-divider"></div>', unsafe_allow_html=True)

        st.markdown('<div class="filter-section">Rango de Turnos</div>',
                    unsafe_allow_html=True)
        st.slider("Rango de turnos", 0, 300, DEFAULT_TURNOS, step=5,
                  key="f_turn", label_visibility="collapsed")
        st.markdown('<div class="slider-ends"><span>Min</span><span>Max</span></div>',
                    unsafe_allow_html=True)

        st.markdown('<div class="filter-section">Ritmo de juego</div>',
                    unsafe_allow_html=True)
        for i in range(0, len(config.TC_ORDER), 2):
            par = st.columns(2)
            for col, ritmo in zip(par, config.TC_ORDER[i:i + 2]):
                with col:
                    st.checkbox(config.TC_SHORT[ritmo], value=True,
                                key=f"f_tc_{ritmo}")

        st.markdown('<div class="filter-section">Tipo de Jugador</div>',
                    unsafe_allow_html=True)
        for banda in config.ELO_ORDER:
            etiqueta = banda[0].upper() + banda[1:]
            st.checkbox(etiqueta, value=True, key=f"f_elo_{banda}")

        st.markdown('<div class="filter-section">Color de piezas</div>',
                    unsafe_allow_html=True)
        colores = st.columns(2)
        with colores[0]:
            st.checkbox("Blancas", value=False, key="f_color_blancas")
        with colores[1]:
            st.checkbox("Negras", value=False, key="f_color_negras")

        filtros = current_filters()
        _boton_excel(filtros)
    return filtros
