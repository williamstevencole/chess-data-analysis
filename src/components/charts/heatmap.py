"""Mapa de calor de actividad por día de la semana y hora."""

import plotly.graph_objects as go

from src import config
from src.theme.plotly_theme import titulo


def render(df, title: str) -> go.Figure:
    matriz = (
        df.pivot_table(index="weekday", columns="hour", values="partidas",
                       aggfunc="sum", fill_value=0)
        .reindex(index=range(7), columns=range(24), fill_value=0)
    )
    fig = go.Figure(go.Heatmap(
        z=matriz.to_numpy(),
        x=[f"{h:02d}:00" for h in range(24)],
        y=list(config.DIAS),
        colorscale=[[0, "#0e1a1f"], [0.35, "#143a30"], [0.7, "#1e7a54"],
                    [1, "#2ecc71"]],
        colorbar=dict(title="Partidas", thickness=12, len=0.8),
        xgap=1, ygap=1,
        hovertemplate="%{y} %{x}<br>%{z:,} partidas<extra></extra>",
    ))
    fig.update_layout(
        title=titulo(title),
        height=380,
        yaxis=dict(autorange="reversed"),
        xaxis=dict(tickmode="array", tickvals=list(range(24)),
                   ticktext=[f"{h:02d}:00" for h in range(24)],
                   tickfont=dict(size=8), automargin=True),
        xaxis_title="Hora del día (UTC)",
    )
    return fig
