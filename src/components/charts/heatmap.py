import plotly.graph_objects as go

from src import config

ESCALA = [[0, "#1B2024"], [0.25, "#1F2A2C"], [0.5, "#1B4A3E"],
          [0.75, "#178A68"], [1, "#12C08C"]]


def render(df) -> go.Figure:
    matriz = (
        df.pivot_table(index="numero_dia_semana", columns="hora_utc", values="partidas",
                       aggfunc="sum", fill_value=0)
        .reindex(index=range(7), columns=range(24), fill_value=0)
    )
    horas = [f"{h:02d}:00" for h in range(24)]
    fig = go.Figure(go.Heatmap(
        z=matriz.to_numpy(),
        x=horas,
        y=list(config.DIAS),
        colorscale=ESCALA,
        showscale=False,
        xgap=2, ygap=2,
        hovertemplate="%{y} %{x}<br>%{z:,} partidas<extra></extra>",
    ))
    fig.update_layout(
        yaxis=dict(autorange="reversed", title="Día de la Semana",
                   ticks="", automargin=True),
        xaxis=dict(title=dict(text="Horas del Día (UTC)", standoff=6),
                   ticks="", tickangle=0, automargin=True),
        margin=dict(l=10, r=10, t=10, b=10),
    )
    return fig
