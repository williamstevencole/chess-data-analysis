import plotly.graph_objects as go

from src import config
from utils.aperturas import ECO_GROUPS

SERIES = (
    ("pct_victorias_blancas", "Victorias Blancas (1-0)", config.COLORS["info"]),
    ("pct_victorias_negras", "Victorias Negras (0-1)", config.COLORS["black"]),
    ("pct_tablas", "Tablas (1/2-1/2)", config.COLORS["draw"]),
)


def _series(color: str):
    if color == "blancas":
        return tuple(s for s in SERIES if s[0] == "pct_victorias_blancas")
    if color == "negras":
        return tuple(s for s in SERIES if s[0] == "pct_victorias_negras")
    return SERIES


def _series_h(color: str):
    if color == "blancas":
        return ("white",)
    if color == "negras":
        return ("black",)
    return ("white", "black")


def _leyenda() -> dict:
    return dict(orientation="h", yanchor="bottom", y=1.0, x=0, xanchor="left",
                font=dict(size=11), traceorder="normal", itemwidth=30)


def stacked_results(df, color: str = "todos", max_filas: int = 8) -> go.Figure:
    if "partidas" in df:
        df = df.nlargest(max_filas, "partidas").sort_values("partidas")
    etiquetas = [f"{config.TC_SHORT.get(tc, tc)} · {config.ELO_SHORT.get(b, b)}"
                 for tc, b in zip(df["tipo_ritmo"], df["banda_elo"])]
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
        barmode="stack",
        bargap=0.45,
        xaxis=dict(range=[0, 100], tickvals=[0, 50, 100], ticksuffix="%"),
        legend=_leyenda(),
        margin=dict(l=10, r=18, t=30, b=24),
    )
    fig.update_yaxes(automargin=True)
    return fig


def loss_by_eco(df) -> go.Figure:
    fig = go.Figure()
    for tc in config.TC_ORDER:
        parte = df[df["tipo_ritmo"] == tc]
        if parte.empty:
            continue
        fig.add_trace(go.Bar(
            x=parte["grupo_eco"], y=parte["pct_derrota"], name=config.TC_SHORT[tc],
            marker_color=config.TC_COLORS[tc],
            text=[f"{v:.1f}%" for v in parte["pct_derrota"]], textposition="outside",
            cliponaxis=False,
            hovertemplate="%{x}<br>%{y:.1f}%<extra>%{fullData.name}</extra>",
        ))
    techo = float(df["pct_derrota"].max()) * 1.18 if len(df) else 100
    fig.update_layout(
        barmode="group",
        bargap=0.3,
        xaxis=dict(categoryorder="array", categoryarray=list(ECO_GROUPS)),
        yaxis=dict(title="Tasa de derrota", ticksuffix="%", showgrid=True,
                   range=[0, techo], automargin=True),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0.5, xanchor="center"),
        margin=dict(l=10, r=10, t=30, b=24),
    )
    return fig


def horizontal_winrates(df, color: str = "todos") -> go.Figure:
    ordenado = df.sort_values("pct_victorias_blancas")
    visibles = _series_h(color)
    fig = go.Figure()
    for clave, col, nombre, tono in (
        ("black", "pct_victorias_negras", "Victorias negras", config.COLORS["black"]),
        ("white", "pct_victorias_blancas", "Victorias blancas", config.COLORS["info"]),
    ):
        if clave not in visibles:
            continue
        fig.add_trace(go.Bar(
            x=ordenado[col], y=ordenado["familia"], orientation="h",
            name=nombre, marker_color=tono,
            text=[f"{v:.1f}%" for v in ordenado[col]]
            if clave == visibles[0] else None,
            textposition="outside", cliponaxis=False, constraintext="none",
            textfont=dict(size=11, color=config.COLORS["tick"]),
            hovertemplate="%{y}<br>%{x:.1f}%<extra>" + nombre + "</extra>",
        ))
    fig.update_layout(
        barmode="group",
        bargap=0.28,
        uniformtext=dict(minsize=11, mode="show"),
        bargroupgap=0,
        showlegend=False,
        xaxis=dict(visible=False, range=[0, max(df[["pct_victorias_blancas", "pct_victorias_negras"]]
                                                .max().max() * 1.18, 1)]),
        margin=dict(l=10, r=10, t=8, b=8),
    )
    fig.update_yaxes(automargin=True)
    return fig


def early_abandon_by_family(df) -> go.Figure:
    if df.empty:
        return go.Figure()

    df = df.sort_values("pct_derrota_temprana")
    fig = go.Figure(go.Bar(
        x=df["pct_derrota_temprana"],
        y=df["familia"],
        orientation="h",
        marker_color=config.COLORS["warning"],
        text=[f"{v:.1f}%" for v in df["pct_derrota_temprana"]],
        textposition="outside",
        cliponaxis=False,
        constraintext="none",
        textfont=dict(size=11, color=config.COLORS["tick"]),
        customdata=df[["partidas", "lado_apertura"]],
        hovertemplate=("%{y}<br>Derrota temprana: %{x:.1f}%"
                       "<br>Juega la familia: %{customdata[1]}"
                       "<br>Partidas: %{customdata[0]:,}<extra></extra>"),
    ))
    fig.update_layout(
        bargap=0.25,
        uniformtext=dict(minsize=11, mode="show"),
        showlegend=False,
        xaxis=dict(visible=False, range=[0, max(df["pct_derrota_temprana"].max() * 1.18, 1)]),
        margin=dict(l=10, r=10, t=8, b=8),
    )
    fig.update_yaxes(automargin=True)
    return fig


def abandon_by_family(df, max_familias: int = 10) -> go.Figure:
    if df.empty:
        return go.Figure()

    df = df.nlargest(max_familias, "partidas").sort_values("pct_abandono")
    mediana = df["pct_abandono"].median()
    fig = go.Figure(go.Bar(
        x=df["pct_abandono"],
        y=df["familia"],
        orientation="h",
        marker_color=[config.COLORS["warning"] if v >= mediana
                      else config.COLORS["accent"] for v in df["pct_abandono"]],
        text=[f"{v:.1f}%" for v in df["pct_abandono"]],
        textposition="outside",
        cliponaxis=False,
        constraintext="none",
        textfont=dict(size=11, color=config.COLORS["tick"]),
        customdata=df[["promedio_turnos", "partidas"]],
        hovertemplate=("%{y}<br>Abandono: %{x:.1f}%"
                       "<br>Turnos medios: %{customdata[0]:.1f}"
                       "<br>Partidas: %{customdata[1]:,}<extra></extra>"),
    ))
    fig.update_layout(
        bargap=0.25,
        uniformtext=dict(minsize=11, mode="show"),
        showlegend=False,
        xaxis=dict(visible=False, range=[0, max(df["pct_abandono"].max() * 1.18, 1)]),
        margin=dict(l=10, r=10, t=8, b=8),
    )
    fig.update_yaxes(automargin=True)
    return fig
