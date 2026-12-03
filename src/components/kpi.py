import html

import streamlit as st

from src import config


def card(label: str, value: str, accent: str | None = None,
         caption: str | None = None) -> None:
    color = accent or config.COLORS["gold"]
    tam = "" if len(value) <= 10 else (" kpi-value--md" if len(value) <= 18 else " kpi-value--sm")
    pie = (f'<div class="kpi-caption">{html.escape(caption)}</div>'
           if caption else "")
    st.markdown(
        f"""
        <div class="kpi-card">
          <div class="kpi-label">{html.escape(label)}</div>
          <div class="kpi-value{tam}" style="color:{html.escape(color)}">{html.escape(value)}</div>
          {pie}
        </div>
        """,
        unsafe_allow_html=True,
    )


def row(cards: list[tuple]) -> None:
    columnas = st.columns(len(cards), gap="small")
    for col, datos in zip(columnas, cards):
        with col:
            card(*datos)
