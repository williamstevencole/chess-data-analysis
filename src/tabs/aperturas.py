import streamlit as st

from src import config
from src.components import kpi
from src.components.charts import bars, table
from src.components.layout import chart_card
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
        ("Apertura Más Jugada", kpis["top_family"], config.COLORS["orange"],
         f"{_pct(kpis['top_family_pct'])} del total"),
        ("Tasa de Abandono Global", _pct(kpis["abandon_pct"]), config.COLORS["warning"]),
        ("Tasa de Abandono Temprano", _pct(kpis["early_abandon_pct"]),
         config.COLORS["warning"]),
        ("Tasa de Jaque Mate", _pct(kpis["mate_pct"]), config.COLORS["accent"]),
    ])

    if data["top"].empty or data["early"].empty:
        st.info(
            f"Ninguna familia alcanza el mínimo de {config.MIN_GAMES} partidas "
            "con estos filtros; amplía el rango para ver los gráficos."
        )
    else:
        izquierda, derecha = st.columns(2, gap="small")
        with izquierda:
            with chart_card("Top 10 Familias de Apertura: Tasa de Victoria "
                            "Blancas vs Negras", "top"):
                glob = data["global"]
                if glob["total"]:
                    st.caption(f"Global de la muestra: blancas "
                               f"{_pct(glob['white_win_pct'])} · negras "
                               f"{_pct(glob['black_win_pct'])}")
                st.plotly_chart(
                    bars.horizontal_winrates(data["top"], color=filters.color),
                    width="stretch", config=PLOT, theme=None, height="stretch",
                )
        with derecha:
            with chart_card("Derrota temprana por abandono (antes del turno "
                            f"{config.EARLY_ABANDON_TURNS}) por familia", "early"):
                st.plotly_chart(bars.early_abandon_by_family(data["early"]),
                                width="stretch", config=PLOT, theme=None, height="stretch")

    with chart_card("Desglose de Familia a Variante Específica (ECO)", "variants"):
        table.render(data["variants"])
