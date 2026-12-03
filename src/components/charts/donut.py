import plotly.graph_objects as go

from src import config


def _compacto(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M".replace(".0M", "M")
    if n >= 1_000:
        return f"{n / 1_000:.1f}K".replace(".0K", "K")
    return f"{n:,}".replace(",", ".")


def render(df, label_col: str, value_col: str) -> go.Figure:
    total = int(df[value_col].sum())
    colores = [config.TC_COLORS.get(str(v), config.COLORS["draw"])
               for v in df[label_col]]
    etiquetas = [config.TC_SHORT.get(str(v), str(v)) for v in df[label_col]]
    plantillas = ["%{label}<br>(%{percent:.1%})" if v / max(total, 1) >= 0.02 else ""
                  for v in df[value_col]]
    fig = go.Figure(
        go.Pie(
            labels=etiquetas,
            values=df[value_col],
            hole=0.58,
            texttemplate=plantillas,
            textposition="outside",
            textfont=dict(size=12, color=config.COLORS["tick"]),
            marker=dict(colors=colores,
                        line=dict(color=config.COLORS["plot_bg"], width=1)),
            sort=False,
            direction="clockwise",
            hovertemplate="%{label}<br>%{value:,} partidas<extra></extra>",
        )
    )
    fig.update_layout(
        showlegend=False,
        margin=dict(l=60, r=60, t=24, b=24),
        annotations=[dict(
            text=(f'<span style="font-size:24px">{_compacto(total)}</span>'
                  "<br>Total"),
            showarrow=False,
            font=dict(size=14, color=config.COLORS["white"],
                      family=config.FONT_SANS),
        )],
    )
    return fig
