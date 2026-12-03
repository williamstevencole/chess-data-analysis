"""Burbujas: turnos medios frente a tasa de abandono por familia."""

import plotly.graph_objects as go

from src import config
from src.theme.plotly_theme import titulo


def bubbles(df, title: str, max_familias: int = 10) -> go.Figure:
    if df.empty:
        return go.Figure().update_layout(title=titulo(title), height=400)

    df = df.nlargest(max_familias, "partidas")
    tam = df["partidas"]
    escala = 8 + 32 * (tam - tam.min()) / max(tam.max() - tam.min(), 1)
    fig = go.Figure(go.Scatter(
        x=df["avg_turns"],
        y=df["abandon_pct"],
        mode="markers+text",
        text=df["family"],
        textposition="top center",
        cliponaxis=False,
        textfont=dict(size=9, color=config.COLORS["text_secondary"]),
        marker=dict(size=escala, color=config.COLORS["info"], opacity=0.35,
                    line=dict(color=config.COLORS["info"], width=1)),
        customdata=df[["partidas"]],
        hovertemplate=("%{text}<br>Turnos medios: %{x:.1f}"
                       "<br>Abandono: %{y:.1f}%<br>Partidas: %{customdata[0]:,}"
                       "<extra></extra>"),
    ))
    fig.update_layout(
        title=titulo(title),
        height=400,
        xaxis_title="Promedio de turnos",
        xaxis=dict(automargin=True),
        yaxis_title="% de abandono",
    )
    return fig
