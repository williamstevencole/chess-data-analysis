import streamlit as st

from src import config
from src.data import panel
from src.data.queries import Filters

EXCEL = {
    "panorama": (panel.aperturas_excel, "auditoria_aperturas.xlsx"),
    "aperturas": (panel.aperturas_excel, "auditoria_aperturas.xlsx"),
    "probabilidades": (panel.reloj_excel, "supervivencia_reloj.xlsx"),
    "recomendador": (panel.recomendador_excel, "recomendador_repertorio.xlsx"),
}
DEFAULT_TURNOS = (0, 300)


def filter_key(f: Filters) -> tuple[str, str, str, str, str, str]:
    return (
        str(f.turn_min),
        str(f.turn_max),
        "|".join(f.tc_types),
        "|".join(f.elo_bands),
        f.color,
        "|".join(f.families),
    )


RITMOS = tuple(t for t in config.TC_ORDER if t != "otro")


NIVEL_DEFECTO = config.ELO_ORDER[0]


def _ritmos() -> tuple[str, ...]:
    elegidos = st.session_state.get("f_tc") or []
    return tuple(t for t in config.TC_ORDER if t in elegidos)


def _bandas() -> tuple[str, ...]:
    elegidas = st.session_state.get("f_elo") or []
    return tuple(b for b in config.ELO_ORDER if b in elegidas)


def _nivel() -> tuple[str, ...]:
    """Tipo de jugador único (una banda) para las pestañas de preguntas."""
    return (st.session_state.get("f_nivel", NIVEL_DEFECTO),)


def _color() -> str:
    elegidos = st.session_state.get("f_color") or []
    if len(elegidos) == 2:
        return "ambas"
    return elegidos[0].lower() if elegidos else "todos"


def _familia() -> tuple[str, ...]:
    elegida = st.session_state.get("f_family", "Todas")
    return () if elegida in (None, "Todas") else (elegida,)


def current_filters(active_tab: str = "panorama") -> Filters:
    turnos = (DEFAULT_TURNOS if active_tab == "recomendador"
              else st.session_state.get("f_turn", DEFAULT_TURNOS))
    return Filters(
        turn_min=turnos[0],
        turn_max=turnos[1],
        tc_types=_ritmos(),
        elo_bands=_bandas() if active_tab == "panorama" else _nivel(),
        color=_color() if active_tab == "aperturas" else "todos",
        families=() if active_tab == "panorama" else _familia(),
        side=(st.session_state.get("f_side", "Blancas").lower()
              if active_tab == "recomendador" else "blancas"),
        view=(st.session_state.get("f_view", "General").lower()
              if active_tab == "probabilidades" else "general"),
    )


def _reiniciar() -> None:
    st.session_state["f_turn"] = DEFAULT_TURNOS
    st.session_state["f_tc"] = []
    st.session_state["f_elo"] = []
    st.session_state["f_nivel"] = NIVEL_DEFECTO
    st.session_state["f_color"] = []
    st.session_state["f_family"] = "Todas"
    st.session_state["f_view"] = "General"
    st.session_state["f_side"] = "Blancas"


def _boton_excel(f: Filters, active_tab: str) -> None:
    generar, archivo = EXCEL[active_tab]
    clave = (active_tab, f.side, f.view, *filter_key(f))
    if st.button("Exportar datos a Excel", key="export_excel", width="stretch"):
        with st.spinner("Generando Excel…"):
            st.session_state["excel_bytes"] = generar(f)
            st.session_state["excel_key"] = clave
    if st.session_state.get("excel_key") == clave and "excel_bytes" in st.session_state:
        st.download_button(
            "Descargar Excel",
            data=st.session_state["excel_bytes"],
            file_name=archivo,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="download_excel",
            width="stretch",
        )
        st.caption(f"Detalle: máx. {config.EXPORT_DETAIL_LIMIT:,} partidas."
                   .replace(",", "."))


def render_card(active_tab: str = "panorama") -> Filters:
    with st.container(key="filter_card"):
        st.markdown(
            '<div class="filter-title">FILTROS DE<br>COMPORTAMIENTO</div>',
            unsafe_allow_html=True,
        )

        if active_tab != "panorama":
            st.markdown('<div class="filter-section">Familia de Aperturas</div>',
                        unsafe_allow_html=True)
            st.selectbox(
                "Familia de aperturas", ["Todas"] + panel.familias(),
                key="f_family", label_visibility="collapsed",
            )

        if active_tab != "recomendador":
            st.markdown('<div class="filter-section">Rango de Turnos</div>',
                        unsafe_allow_html=True)
            st.slider("Rango de turnos", 0, 300, DEFAULT_TURNOS, step=5,
                      key="f_turn", label_visibility="collapsed")
            st.markdown('<div class="slider-ends"><span>Min</span><span>Max</span></div>',
                        unsafe_allow_html=True)

        st.session_state.setdefault("f_nivel", NIVEL_DEFECTO)
        st.markdown('<div class="filter-section">Ritmo de juego</div>',
                    unsafe_allow_html=True)
        st.pills("Ritmo de juego", RITMOS, selection_mode="multi", key="f_tc",
                 format_func=config.TC_SHORT.get, label_visibility="collapsed")

        st.markdown('<div class="filter-section">Tipo de Jugador</div>',
                    unsafe_allow_html=True)
        if active_tab == "panorama":
            st.pills("Tipo de jugador", config.ELO_ORDER, selection_mode="multi",
                     key="f_elo", format_func=lambda b: b[0].upper() + b[1:],
                     label_visibility="collapsed")
        else:
            st.selectbox("Tipo de jugador", config.ELO_ORDER, key="f_nivel",
                         format_func=lambda b: b[0].upper() + b[1:],
                         label_visibility="collapsed")

        if active_tab == "aperturas":
            st.markdown('<div class="filter-section">Color de piezas</div>',
                        unsafe_allow_html=True)
            st.pills("Color de piezas", ["Blancas", "Negras"],
                     selection_mode="multi", key="f_color",
                     label_visibility="collapsed")

        if active_tab == "probabilidades":
            st.markdown('<div class="filter-section">Perspectiva</div>',
                        unsafe_allow_html=True)
            st.selectbox("Perspectiva", ["General", "Blancas", "Negras"],
                         key="f_view", label_visibility="collapsed")

        if active_tab == "recomendador":
            st.markdown('<div class="filter-section">Recomendar para</div>',
                        unsafe_allow_html=True)
            st.selectbox("Recomendar para", ["Blancas", "Negras"], key="f_side",
                         label_visibility="collapsed")

        filtros = current_filters(active_tab)
        st.button("Restablecer filtros", key="reset_filters", on_click=_reiniciar,
                  width="stretch")
        _boton_excel(filtros, active_tab)
    return filtros
