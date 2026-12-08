import streamlit as st

from src import config
from src.components import kpi
from src.components.charts import bars, donut, heatmap
from src.components.layout import chart_card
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
        ("Volumen total de partidas", _fmt_int(kpis["total"]), config.COLORS["gold"]),
        ("Tasa de victorias de blancas", _pct(kpis["pct_victorias_blancas"]), config.COLORS["accent"]),
        ("Tasa de victorias de negras", _pct(kpis["pct_victorias_negras"]), config.COLORS["black"]),
        ("Promedio de turnos por partida", f"{kpis['promedio_turnos']:.0f}", config.COLORS["gold"]),
    ])

    izquierda, derecha = st.columns(2, gap="small")
    with izquierda:
        with chart_card("Distribución de partidas y ritmo de juego", "donut"):
            st.plotly_chart(
                donut.render(data["by_tc"], "tipo_ritmo", "partidas"),
                width="stretch", config=PLOT, theme=None, height="stretch",
            )
    with derecha:
        with chart_card("Proporción de Resultados por Ritmo y Tipo de Jugador",
                        "results"):
            st.plotly_chart(
                bars.stacked_results(data["by_tc_elo"]),
                width="stretch", config=PLOT, theme=None, height="stretch",
            )

    with chart_card("Actividad de Juego por Día y Hora", "heatmap"):
        st.plotly_chart(heatmap.render(data["heatmap"]),
                        width="stretch", config=PLOT, theme=None, height="stretch")
