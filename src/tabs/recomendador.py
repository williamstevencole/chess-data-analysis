import html

import streamlit as st

from src import config
from src.components import kpi
from src.components.charts import bars
from src.components.layout import chart_card
from src.data import panel
from src.data.queries import Filters

PLOT = {"displayModeBar": False}


def _ranking(df) -> None:
    if df.empty:
        st.info(f"Ninguna apertura alcanza el mínimo de {config.MIN_GAMES} partidas.")
        return
    filas = "".join(
        f'<div class="rank-row"><span class="rank-name">{i}. {html.escape(f.apertura)} '
        f'({html.escape(f.codigo_eco)})</span>'
        f'<span class="rank-pct">{f.pct_victorias:.1f}% victorias</span>'
        f'<span class="rank-bar"><span style="width:{f.pct_victorias:.1f}%"></span></span></div>'
        for i, f in enumerate(df.itertuples(), start=1)
    )
    st.markdown(f'<div class="rank">{filas}</div>', unsafe_allow_html=True)


def render(filters: Filters) -> None:
    data = panel.recomendador(filters)
    kpis = data["kpis"]
    if kpis["pct_derrota_total"] is None:
        st.warning("No hay partidas con estos filtros. Prueba a ampliarlos.")
        return

    reduccion = kpis["reduccion"]
    ritmo = kpis["tipo_ritmo"]
    kpi.row([
        ("Estructura Recomendada", kpis["grupo_eco"] or "—", config.COLORS["accent"],
         "Menor tasa de derrota"),
        ("Ritmo Recomendado", config.TC_SHORT.get(ritmo, "—"), config.COLORS["orange"]),
        ("Apertura Recomendada", kpis["apertura"] or "—", config.COLORS["orange"],
         f"Jugando con {filters.side}"),
        ("Reducción de Derrotas",
         "—" if reduccion is None else f"{reduccion:.1f} pts",
         config.COLORS["accent"], "Estimada frente al promedio filtrado"),
    ])

    izquierda, derecha = st.columns(2, gap="small")
    with izquierda:
        with chart_card("Top 5 Aperturas Recomendadas para Blancas", "best_white"):
            _ranking(data["white"])
    with derecha:
        with chart_card("Top 5 Aperturas Recomendadas para Negras", "best_black"):
            _ranking(data["black"])

    with chart_card(f"Tasa de Derrota con {filters.side.title()} por Estructura ECO y Ritmo",
                    "eco"):
        if data["eco"].empty:
            st.info(f"Ningún grupo alcanza el mínimo de {config.MIN_GAMES} partidas.")
        else:
            st.plotly_chart(bars.loss_by_eco(data["eco"]), width="stretch",
                            config=PLOT, theme=None, height="stretch")
