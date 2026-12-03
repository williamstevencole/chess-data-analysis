"""Pestaña 2: auditoría de aperturas y abandono temprano."""

import streamlit as st

from src import config
from src.components import kpi
from src.components.charts import bars, scatter, table
from src.data import panel
from src.data.queries import Filters

PLOT = {"displayModeBar": False}


def _pct(v: float | None) -> str:
    return "—" if v is None else f"{v:.1f}%"


def render(filters: Filters) -> None:
    data = panel.aperturas(filters)
    kpis = data["kpis"]
    if kpis["top_family"] is None:
        st.warning("No hay partidas con estos filtros. Prueba a ampliarlos.")
        return

    kpi.row([
        ("Apertura más jugada", kpis["top_family"], config.COLORS["gold"]),
        ("Tasa de abandono global", _pct(kpis["abandon_pct"]), config.COLORS["warning"]),
        ("Tasa de abandono temprano", _pct(kpis["early_abandon_pct"]), config.COLORS["warning"]),
        ("Tasa de jaque mate", _pct(kpis["mate_pct"]), config.COLORS["accent"]),
    ])
    st.markdown('<div class="gap-kpi"></div>', unsafe_allow_html=True)

    if data["top"].empty or data["profile"].empty:
        st.info(
            f"Ninguna familia alcanza el mínimo de {config.MIN_GAMES} partidas "
            "con estos filtros; amplía el rango para ver los gráficos."
        )
    else:
        izquierda, derecha = st.columns([1.35, 1], gap="medium")
        with izquierda:
            with st.container(border=True):
                st.plotly_chart(
                    bars.horizontal_winrates(
                        data["top"],
                        "Top familias de apertura: victorias blancas vs negras",
                        color=filters.color),
                    width="stretch", config=PLOT,
                )
        with derecha:
            with st.container(border=True):
                st.plotly_chart(
                    scatter.bubbles(
                        data["profile"],
                        "Turnos medios vs tasa de abandono por familia"),
                    width="stretch", config=PLOT,
                )

    with st.container(border=True):
        table.render(data["variants"],
                     "Desglose de familia a variante específica (ECO)")
