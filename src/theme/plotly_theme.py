import plotly.graph_objects as go
import plotly.io as pio

from src import config

NOMBRE = "chess_dark"


def _eje() -> dict:
    return dict(
        gridcolor=config.COLORS["grid"],
        zerolinecolor=config.COLORS["grid"],
        linecolor=config.COLORS["grid"],
        showgrid=False,
        tickfont=dict(size=11, color=config.COLORS["tick"]),
        title=dict(font=dict(size=12, color=config.COLORS["tick"])),
    )


def register() -> None:
    fondo = config.COLORS["plot_bg"]
    pio.templates[NOMBRE] = go.layout.Template(
        layout=go.Layout(
            paper_bgcolor=fondo,
            plot_bgcolor=fondo,
            font=dict(color=config.COLORS["tick"], family=config.FONT_SANS,
                      size=11),
            colorway=[config.COLORS["accent"], config.COLORS["white"],
                      config.COLORS["black"], config.COLORS["gold"],
                      config.COLORS["warning"], config.COLORS["info"],
                      config.COLORS["draw"]],
            xaxis=_eje(),
            yaxis=_eje(),
            margin=dict(l=40, r=16, t=16, b=36),
            hoverlabel=dict(font=dict(family=config.FONT_SANS)),
            legend=dict(bgcolor="rgba(0,0,0,0)",
                        font=dict(size=11, color=config.COLORS["tick"])),
        )
    )
    pio.templates.default = NOMBRE
