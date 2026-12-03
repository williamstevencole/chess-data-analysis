"""Plantilla Plotly alineada con la paleta del dashboard."""

import plotly.graph_objects as go
import plotly.io as pio

from src import config

NOMBRE = "chess_dark"


def titulo(texto: str) -> dict:
    """Título centrado con la tipografía serif del dashboard.

    Se pasa como dict porque `title_text=` descarta la configuración de la
    plantilla (x, xanchor y fuente).
    """
    return dict(
        text=texto, x=0.5, xanchor="center",
        font=dict(family="Georgia, 'Times New Roman', serif", size=16,
                  color=config.COLORS["text"]),
    )


def register() -> None:
    fondo = config.COLORS["card"]
    pio.templates[NOMBRE] = go.layout.Template(
        layout=go.Layout(
            paper_bgcolor=fondo,
            plot_bgcolor=fondo,
            font=dict(color=config.COLORS["text_secondary"],
                      family="Inter, Arial, sans-serif", size=12),
            title=titulo(""),
            colorway=[config.COLORS["accent"], config.COLORS["white"],
                      config.COLORS["black"], config.COLORS["gold"],
                      config.COLORS["warning"], config.COLORS["info"],
                      config.COLORS["draw"]],
            xaxis=dict(gridcolor=config.COLORS["grid"],
                       zerolinecolor=config.COLORS["grid"],
                       linecolor=config.COLORS["border"],
                       tickfont=dict(size=10,
                                     color=config.COLORS["text_secondary"])),
            yaxis=dict(gridcolor=config.COLORS["grid"],
                       zerolinecolor=config.COLORS["grid"],
                       linecolor=config.COLORS["border"],
                       tickfont=dict(size=10,
                                     color=config.COLORS["text_secondary"])),
            margin=dict(l=45, r=18, t=58, b=42),
            legend=dict(bgcolor="rgba(0,0,0,0)",
                        font=dict(size=10,
                                  color=config.COLORS["text_secondary"])),
        )
    )
    pio.templates.default = NOMBRE
