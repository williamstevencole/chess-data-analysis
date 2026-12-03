"""Tabla familia → variante ECO."""

import streamlit as st

RENOMBRES = {
    "ECO": "ECO",
    "family": "Familia",
    "Opening": "Variante",
    "partidas": "Partidas",
    "white_pct": "% Victorias blancas",
    "black_pct": "% Victorias negras",
    "abandon_pct": "% Abandono",
}


def prepare(df):
    """Renombra columnas y redondea porcentajes para mostrar."""
    salida = df.rename(columns=RENOMBRES).copy()
    for col in ("% Victorias blancas", "% Victorias negras", "% Abandono"):
        if col in salida:
            salida[col] = salida[col].round(1)
    return salida


def render(df, title: str) -> None:
    st.markdown(f"**{title}**")
    st.dataframe(
        prepare(df),
        width="stretch",
        hide_index=True,
        column_config={
            "Partidas": st.column_config.NumberColumn(format="%d"),
            "% Victorias blancas": st.column_config.ProgressColumn(
                min_value=0, max_value=100, format="%.1f%%"),
            "% Victorias negras": st.column_config.ProgressColumn(
                min_value=0, max_value=100, format="%.1f%%"),
            "% Abandono": st.column_config.ProgressColumn(
                min_value=0, max_value=100, format="%.1f%%"),
        },
    )
