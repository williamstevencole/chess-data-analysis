"""Utilidades de tema."""

from pathlib import Path

import streamlit as st

CSS = Path(__file__).with_name("style.css")


def load() -> None:
    st.markdown(f"<style>{CSS.read_text(encoding='utf-8')}</style>",
                unsafe_allow_html=True)
