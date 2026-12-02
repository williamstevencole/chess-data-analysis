"""Utilidades reutilizables del análisis de partidas de ajedrez.

Agrupa la lectura, el parseo y la extracción de PGN en módulos pequeños y
especializados.
"""

from .pgn_extract import convertir_pgn_a_csv, extras_desde_pgn
from .pgn_io import abrir_pgn
from .pgn_parser import (
    CABECERAS,
    fila_desde_partida,
    iterar_partidas_pgn,
    ply_y_mate,
    resumen_cabeceras_pgn,
)

__all__ = [
    "CABECERAS",
    "abrir_pgn",
    "convertir_pgn_a_csv",
    "extras_desde_pgn",
    "fila_desde_partida",
    "iterar_partidas_pgn",
    "ply_y_mate",
    "resumen_cabeceras_pgn",
]
