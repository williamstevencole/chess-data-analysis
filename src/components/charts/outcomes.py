import html

import plotly.graph_objects as go

from src import config
from src.data.queries import PHASES

CAUSAS = ("jaque mate", "abandono", "tiempo", "tablas")
NOMBRES = {"jaque mate": "Mate", "abandono": "Abandono", "tiempo": "Por tiempo",
           "tablas": "Tablas"}
COLORES = {"jaque mate": "#2B2B2B", "abandono": "#7B4EA3",
           "tiempo": "#ED4833", "tablas": "#2A9D8F"}
AREAS = {
    "Mate": "#2B2B2B", "Abandono": "#7B4EA3",
    "Por tiempo": "#ED4833", "Tablas": "#2A9D8F",
    "Das mate": "#2B2B2B", "Rival abandona": "#7B4EA3",
    "Ganas por tiempo": "#2A9D8F", "Recibes mate": "#8E1F12",
    "Abandonas": "#ED4833", "Pierdes por tiempo": "#F9C7BE",
}
ESCALA = ((0, (243, 243, 243)), (0.5, (249, 199, 190)), (1, (237, 72, 51)))


def _leyenda() -> dict:
    return dict(orientation="h", yanchor="bottom", y=1.0, x=0.5, xanchor="center")


def _tono(parte: float) -> str:
    for (a, ca), (b, cb) in zip(ESCALA, ESCALA[1:]):
        if parte <= b:
            t = (parte - a) / (b - a)
            return "rgb({}, {}, {})".format(
                *(round(x + (y - x) * t) for x, y in zip(ca, cb)))
    return "rgb({}, {}, {})".format(*ESCALA[-1][1])


def family_table(df) -> str:
    columnas = [c for c in df.columns if c not in ("family", "partidas")]
    techo = float(df[columnas].max().max()) or 1
    cabecera = "".join(f"<th>{html.escape(c)}</th>" for c in columnas)
    filas = "".join(
        f"<tr><th>{html.escape(fila['family'])}</th>"
        + "".join(
            f'<td style="background:{_tono(fila[c] / techo)}">{fila[c]:.1f}%</td>'
            for c in columnas)
        + "</tr>"
        for fila in df.to_dict("records")
    )
    return (f'<div class="heat-scroll"><table class="heat"><thead><tr><th>Familia</th>'
            f"{cabecera}</tr></thead><tbody>{filas}</tbody></table></div>")


def phase_legend(df) -> str:
    chips = "".join(
        f'<span><i style="background:{AREAS[c]}"></i>{html.escape(c)}</span>'
        for c in df.columns if c not in ("fase", "partidas"))
    return f'<div class="legend">{chips}</div>'


def phase_lines(df) -> go.Figure:
    fig = go.Figure()
    columnas = [c for c in df.columns if c not in ("fase", "partidas")]
    for nombre in columnas:
        fig.add_trace(go.Scatter(
            x=df["fase"], y=df[nombre], name=nombre, mode="lines+markers",
            line=dict(width=2.5, color=AREAS[nombre]),
            marker=dict(size=7, color=AREAS[nombre]),
            hovertemplate="Turnos %{x}<br>%{y:.1f}%<extra>" + nombre + "</extra>",
        ))
    fig.update_layout(
        xaxis=dict(title="Turnos", categoryorder="array",
                   categoryarray=list(PHASES), automargin=True),
        yaxis=dict(range=[0, 100], ticksuffix="%", automargin=True),
        showlegend=False,
        margin=dict(l=10, r=10, t=12, b=10),
    )
    return fig


def turn_boxes(df) -> go.Figure:
    ritmos = [t for t in config.TC_ORDER if t in set(df["tc_type"])]
    fig = go.Figure()
    for o in CAUSAS:
        parte = df[df["ended_by"] == o].set_index("tc_type")
        parte = parte.reindex([t for t in ritmos if t in parte.index])
        if parte.empty:
            continue
        fig.add_trace(go.Box(
            x=[config.TC_SHORT[t] for t in parte.index],
            q1=parte["q1"], median=parte["mediana"], q3=parte["q3"],
            lowerfence=parte["bajo"], upperfence=parte["alto"],
            name=NOMBRES[o], marker_color=COLORES[o],
        ))
    fig.update_layout(
        boxmode="group",
        xaxis=dict(categoryorder="array",
                   categoryarray=[config.TC_SHORT[t] for t in ritmos]),
        yaxis=dict(title="Turnos", showgrid=True, automargin=True),
        legend=_leyenda(),
        margin=dict(l=10, r=10, t=30, b=24),
    )
    return fig
