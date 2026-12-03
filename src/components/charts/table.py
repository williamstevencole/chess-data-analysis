import streamlit as st

from src import config

PARTIDAS = "Total Partidas"
BLANCAS = "Tasa de Victoria Blancas (%)"
NEGRAS = "Tasa de Victoria Negras (%)"
ABANDONO = "Tasa de Abandono (%)"

RENOMBRES = {
    "ECO": "ECO",
    "family": "Familia (family)",
    "Opening": "Variante (Opening)",
    "partidas": PARTIDAS,
    "white_pct": BLANCAS,
    "black_pct": NEGRAS,
    "abandon_pct": ABANDONO,
}


def prepare(df):
    salida = df.rename(columns=RENOMBRES).copy()
    for col in (BLANCAS, NEGRAS, ABANDONO):
        if col in salida:
            salida[col] = salida[col].round(1)
    return salida


def _barra(color: str, maximo: float = 100, formato: str = "%.1f%%"):
    return st.column_config.ProgressColumn(
        min_value=0, max_value=maximo, format=formato, color=color)


def render(df) -> None:
    datos = prepare(df)
    maximo = float(datos[PARTIDAS].max()) if PARTIDAS in datos and len(datos) else 1
    st.dataframe(
        datos,
        width="stretch",
        height="stretch",
        row_height=24,
        hide_index=True,
        column_config={
            PARTIDAS: _barra("#7A7A7A", maximo, "%d"),
            BLANCAS: _barra(config.COLORS["accent"]),
            NEGRAS: _barra(config.COLORS["accent"]),
            ABANDONO: _barra(config.COLORS["warning"]),
        },
    )
