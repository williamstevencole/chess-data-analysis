"""Tarjetas de KPI en HTML."""

import html

import streamlit as st

from src import config


def card(label: str, value: str, accent: str | None = None) -> None:
    """Dibuja una tarjeta KPI.

    El acento solo colorea la cifra; las métricas neutrales (volumen,
    duración) se muestran en blanco.
    """
    color = accent or config.COLORS["gold"]
    valor = config.COLORS["text"] if color == config.COLORS["info"] else color
    st.markdown(
        f"""
        <div class="kpi-card">
          <div class="kpi-label">{html.escape(label)}</div>
          <div class="kpi-value" style="color:{html.escape(valor)}">{html.escape(value)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def row(cards: list[tuple[str, str, str]]) -> None:
    """Dibuja una fila de tarjetas: (etiqueta, valor, color de acento)."""
    columnas = st.columns(len(cards))
    for col, (label, value, accent) in zip(columnas, cards):
        with col:
            card(label, value, accent)
