from __future__ import annotations

import re

import pandas as pd

from .pgn_io import abrir_pgn

RESULTADOS = {"1-0", "0-1", "1/2-1/2", "*"}

CABECERAS = [
    "Event",
    "Site",
    "Date",
    "UTCDate",
    "UTCTime",
    "Round",
    "White",
    "Black",
    "Result",
    "WhiteElo",
    "BlackElo",
    "WhiteRatingDiff",
    "BlackRatingDiff",
    "WhiteTitle",
    "BlackTitle",
    "ECO",
    "Opening",
    "TimeControl",
    "Termination",
]


def ply_y_mate(lineas_movetext) -> tuple[int, int]:
    texto = " ".join(lineas_movetext)
    texto = re.sub(r"\{[^}]*\}", " ", texto)

    ply = 0
    ultimo = ""
    for token in texto.split():
        if token.endswith(".") or token in RESULTADOS or token.startswith("$"):
            continue
        ply += 1
        ultimo = token

    return ply, int(ultimo.endswith("#"))


def iterar_partidas_pgn(pgn_path):
    headers: dict[str, str] = {}
    movetext: list[str] = []

    with abrir_pgn(pgn_path) as f:
        for line in f:
            if line.startswith("[Event "):
                if headers:
                    yield headers, movetext
                headers, movetext = {}, []
            if line.startswith("[") and ' "' in line:
                clave, valor = line[1:].split(' "', 1)
                headers[clave] = valor.rstrip("\r\n").removesuffix('"]')
            elif line.strip():
                movetext.append(line)
    if headers:
        yield headers, movetext


def fila_desde_partida(headers, movetext):
    fila = {cabecera: headers.get(cabecera, "") for cabecera in CABECERAS}
    ply, mate = ply_y_mate(movetext)
    fila["ply"] = ply
    fila["is_mate"] = mate
    return fila


def resumen_cabeceras_pgn(pgn_path, limite: int = 1000) -> pd.DataFrame:
    total = 0
    conteo: dict[str, int] = {}
    ejemplo: dict[str, str] = {}

    for headers, _ in iterar_partidas_pgn(pgn_path):
        total += 1
        for clave, valor in headers.items():
            conteo[clave] = conteo.get(clave, 0) + 1
            ejemplo.setdefault(clave, valor)
        if limite and total >= limite:
            break

    filas = [
        {
            "columna": clave,
            "presente_en": cantidad,
            "ejemplo": ejemplo[clave],
            "se_conserva": clave in CABECERAS,
        }
        for clave, cantidad in sorted(conteo.items(), key=lambda item: (-item[1], item[0]))
    ]
    return pd.DataFrame(filas)
