"""Dona de distribución por ritmo."""

import plotly.graph_objects as go

from src import config
from src.theme.plotly_theme import titulo


def _compacto(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M".replace(".0M", "M")
    if n >= 1_000:
        return f"{n / 1_000:.1f}K".replace(".0K", "K")
    return f"{n:,}".replace(",", ".")


def render(df, label_col: str, value_col: str, title: str) -> go.Figure:
    total = int(df[value_col].sum())
    colores = [config.TC_COLORS.get(str(v), config.COLORS["draw"])
               for v in df[label_col]]
    fig = go.Figure(
        go.Pie(
            labels=df[label_col],
            values=df[value_col],
            hole=0.58,
            textinfo="none",
            texttemplate="%{label}<br>(%{percent:.1%})",
            textposition="outside",
            textfont=dict(size=10, color=config.COLORS["text_secondary"]),
            marker=dict(colors=colores, line=dict(color=config.COLORS["card"], width=2)),
            sort=False,
        )
    )
    fig.update_layout(
        title=titulo(title),
        showlegend=False,
        height=380,
        margin=dict(l=30, r=30, t=58, b=20),
        annotations=[dict(text=f'<span style="font-size:20px">{_compacto(total)}</span>'
                              "<br>Total", showarrow=False,
                          font=dict(size=12, color=config.COLORS["text"]))],
    )
    return fig
