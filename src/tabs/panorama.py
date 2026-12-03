"""Pestaña 1: panorama competitivo y dinámica por ritmo."""

import streamlit as st

from src import config
from src.components import kpi
from src.components.charts import bars, donut, heatmap
from src.data import panel
from src.data.queries import Filters

PLOT = {"displayModeBar": False}


def _fmt_int(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M".replace(".0M", "M")
    if n >= 1_000:
        return f"{n / 1_000:.0f}K"
    return f"{n:,}".replace(",", ".")


def _pct(v: float | None) -> str:
    return "—" if v is None else f"{v:.1f}%"


def render(filters: Filters) -> None:
    data = panel.panorama(filters)
    kpis = data["kpis"]
    if not kpis["total"]:
        st.warning("No hay partidas con estos filtros. Prueba a ampliarlos.")
        return

    kpi.row([
        ("Volumen total de partidas", _fmt_int(kpis["total"]), config.COLORS["info"]),
        ("Tasa de victorias de blancas", _pct(kpis["white_win_pct"]), config.COLORS["accent"]),
        ("Tasa de victorias de negras", _pct(kpis["black_win_pct"]), config.COLORS["black"]),
        ("Promedio de turnos", f"{kpis['avg_turns']:.0f}", config.COLORS["info"]),
    ])
    st.markdown('<div class="gap-kpi"></div>', unsafe_allow_html=True)

    izquierda, derecha = st.columns([1, 1.5], gap="medium")
    with izquierda:
        with st.container(border=True):
            st.plotly_chart(
                donut.render(data["by_tc"], "tc_type", "partidas",
                             "Distribución de partidas y ritmo de juego"),
                width="stretch", config=PLOT,
            )
    with derecha:
        with st.container(border=True):
            st.plotly_chart(
                bars.stacked_results(
                    data["by_tc_elo"],
                    "Proporción de resultados por ritmo y tipo de jugador",
                    color=filters.color),
                width="stretch", config=PLOT,
            )

    with st.container(border=True):
        st.plotly_chart(
            heatmap.render(data["heatmap"], "Actividad de juego por día y hora"),
            width="stretch", config=PLOT,
        )
