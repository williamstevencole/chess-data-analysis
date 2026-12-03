"""Barras de resultados por ritmo y banda de Elo."""

import plotly.graph_objects as go

from src import config
from src.theme.plotly_theme import titulo

SERIES = (
    ("white_pct", "Victorias blancas", config.COLORS["info"]),
    ("black_pct", "Victorias negras", config.COLORS["black"]),
    ("draw_pct", "Tablas", config.COLORS["draw"]),
    ("other_pct", "Otros", "#475569"),
)


def _series(color: str):
    if color == "blancas":
        return tuple(s for s in SERIES if s[0] == "white_pct")
    if color == "negras":
        return tuple(s for s in SERIES if s[0] == "black_pct")
    return SERIES


def _series_h(color: str):
    if color == "blancas":
        return ("white",)
    if color == "negras":
        return ("black",)
    return ("white", "black")


def stacked_results(df, title: str, color: str = "todos",
                    max_filas: int = 12) -> go.Figure:
    if "partidas" in df:
        df = df.nlargest(max_filas, "partidas").sort_values("partidas")
    etiquetas = [f"{config.TC_SHORT.get(tc, tc)} · {config.ELO_SHORT.get(b, b)}"
                 for tc, b in zip(df["tc_type"], df["elo_band"])]
    fig = go.Figure()
    for col, nombre, color_serie in _series(color):
        if col not in df:
            continue
        fig.add_trace(go.Bar(
            x=df[col],
            y=etiquetas,
            name=nombre,
            orientation="h",
            marker_color=color_serie,
            hovertemplate="%{y}<br>%{x:.1f}%<extra>%{fullData.name}</extra>",
        ))
    fig.update_layout(
        title=titulo(title),
        barmode="stack",
        height=380,
        xaxis_title="% de partidas",
        xaxis_range=[0, 100],
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0,
                    font=dict(size=10), traceorder="normal"),
        margin=dict(l=45, r=18, t=96, b=42),
    )
    return fig


def horizontal_winrates(df, title: str, color: str = "todos") -> go.Figure:
    ordenado = df.sort_values("white_pct")
    fig = go.Figure()
    if "white" in _series_h(color):
        fig.add_trace(go.Bar(
            x=ordenado["white_pct"], y=ordenado["family"], orientation="h",
            name="Victorias blancas", marker_color=config.COLORS["info"],
            marker_cornerradius=3,
            hovertemplate="%{y}<br>%{x:.1f}%<extra>Victorias blancas</extra>",
        ))
    if "black" in _series_h(color):
        fig.add_trace(go.Bar(
            x=ordenado["black_pct"], y=ordenado["family"], orientation="h",
            name="Victorias negras", marker_color=config.COLORS["black"],
            marker_cornerradius=3,
            hovertemplate="%{y}<br>%{x:.1f}%<extra>Victorias negras</extra>",
        ))
    fig.update_layout(
        title=titulo(title),
        barmode="group",
        height=380,
        xaxis_title="% de victorias",
        xaxis_range=[0, 100],
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0,
                    font=dict(size=10)),
        margin=dict(l=45, r=18, t=96, b=42),
    )
    return fig
