"""Transformaciones de variables usadas en el análisis y en Power BI."""

from __future__ import annotations

import numpy as np
import pandas as pd


def banda_elo(elo: float) -> str:
    """Clasifica un ELO medio en la banda usada por el proyecto."""
    if pd.isna(elo):
        return "sin dato"
    if elo < 1200:
        return "principiante (<1200)"
    if elo < 1600:
        return "intermedio (1200-1600)"
    if elo < 2000:
        return "avanzado (1600-2000)"
    return "experto (>2000)"


def tipo_tc(tc) -> str:
    """Clasifica un TimeControl de Lichess en bullet/blitz/rapid/classical."""
    try:
        base = int(str(tc).split("+")[0])
    except (TypeError, ValueError):
        return "otro"
    if base < 180:
        return "bullet"
    if base < 480:
        return "blitz"
    if base < 1500:
        return "rapid"
    return "classical"


def clasificar_ended_by(result: pd.Series, termination: pd.Series, is_mate: pd.Series) -> pd.Series:
    """Clasifica cómo terminó la partida.

    El orden de las reglas es intencional y replica las definiciones del
    dashboard original: tiempo, otro, tablas, jaque mate y, por defecto,
    abandono.
    """
    result = pd.Series(result)
    termination = pd.Series(termination, index=result.index)
    is_mate = pd.Series(is_mate, index=result.index)

    valores = np.select(
        [
            termination.eq("Time forfeit"),
            termination.isin(["Abandoned", "Unterminated", "Rules infraction"]),
            result.eq("1/2-1/2"),
            is_mate.eq(1),
        ],
        ["tiempo", "otro", "tablas", "jaque mate"],
        default="abandono",
    )
    return pd.Series(valores, index=result.index, dtype="string")
