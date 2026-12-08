import streamlit as st

from src import config
from src.components import kpi
from src.components.charts import outcomes
from src.components.layout import chart_card
from src.data import panel
from src.data.queries import Filters

PLOT = {"displayModeBar": False}


def _plot(figura) -> None:
    st.plotly_chart(figura, width="stretch", config=PLOT, theme=None, height="stretch")


def render(filters: Filters) -> None:
    data = panel.reloj(filters)
    kpis = data["kpis"]
    if not kpis["total"]:
        st.warning("No hay partidas con estos filtros. Prueba a ampliarlos.")
        return

    critico = kpis["turno_critico"]
    general = filters.view == "general"
    kpi.row([
        ("Terminan por Tiempo" if general else "Pierdes por Tiempo",
         f"{kpis['pct_tiempo']:.1f}%", config.COLORS["warning"],
         "Del total de partidas" if general else f"Jugando con {filters.view}"),
        ("Terminan por Abandono" if general else "Pierdes por Abandono",
         f"{kpis['pct_abandono']:.1f}%", config.COLORS["warning"],
         "Rendición voluntaria"),
        ("Turno Crítico de Colapso",
         "—" if critico is None else f"{critico:.0f} turnos",
         config.COLORS["orange"],
         "Mediana de las que terminan por tiempo" if general
         else "Mediana de tus derrotas por tiempo"),
    ])

    izquierda, derecha = st.columns(2, gap="small")
    with izquierda:
        with chart_card("Desenlace por Familia de Apertura", "outcomes"):
            if data["families"].empty:
                st.info(f"Ninguna familia alcanza el mínimo de {config.MIN_GAMES} partidas.")
            else:
                st.markdown(outcomes.family_table(data["families"]),
                            unsafe_allow_html=True)
    with derecha:
        with chart_card("Riesgo de Desenlace por Fase de la Partida", "phase"):
            st.markdown(outcomes.phase_legend(data["phases"]), unsafe_allow_html=True)
            _plot(outcomes.phase_lines(data["phases"]))

    titulo = ("Distribución de Turnos por Ritmo de Juego y Causa de Fin" if general
              else f"Turnos de tus Derrotas con {filters.view.title()} por Ritmo y Causa")
    with chart_card(titulo, "turns"):
        _plot(outcomes.turn_boxes(data["turns"]))
