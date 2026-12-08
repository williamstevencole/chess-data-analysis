from __future__ import annotations

import csv
from pathlib import Path

import pandas as pd

from .pgn_io import abrir_pgn
from .pgn_parser import CABECERAS, fila_desde_partida, iterar_partidas_pgn, ply_y_mate


def convertir_pgn_a_csv(pgn_path, output_path, limite=None, progreso: int = 100_000) -> int:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    campos = CABECERAS + ["turnos", "is_mate"]
    n = 0

    with output_path.open("w", encoding="utf-8", newline="") as fout:
        writer = csv.DictWriter(fout, fieldnames=campos, extrasaction="ignore")
        writer.writeheader()

        for headers, movetext in iterar_partidas_pgn(pgn_path):
            writer.writerow(fila_desde_partida(headers, movetext))
            n += 1
            if progreso and n % progreso == 0:
                print(f"[>] {n:,} partidas extraídas")
            if limite and n >= limite:
                break

    print(
        f"[✔] {n:,} partidas → {output_path} "
        f"({output_path.stat().st_size / 1e6:,.1f} MB)"
    )
    return n


def extras_desde_pgn(pgn_path, sitios, progreso: int = 100_000) -> pd.DataFrame:
    pendientes = set(sitios)
    filas: list[dict] = []
    leidas = 0
    headers: dict[str, str] = {}
    movetext: list[str] = []

    def cerrar_partida() -> None:
        nonlocal headers, movetext, leidas
        if not headers:
            return
        leidas += 1
        sitio = headers.get("Site")
        if sitio in pendientes:
            ply, mate = ply_y_mate(movetext)
            filas.append({"Site": sitio, "turnos": ply / 2, "is_mate": mate})
            pendientes.discard(sitio)
        headers, movetext = {}, []
        if progreso and leidas % progreso == 0:
            print(f"[>] leídas {leidas:,} | encontradas {len(filas):,}/{len(sitios):,}")

    with abrir_pgn(pgn_path) as f:
        for line in f:
            if line.startswith("[Event "):
                cerrar_partida()
                if not pendientes:
                    break
            if line.startswith("[") and ' "' in line:
                clave, valor = line[1:].split(' "', 1)
                headers[clave] = valor.rstrip("\r\n").removesuffix('"]')
            elif line.strip():
                movetext.append(line)
        else:
            cerrar_partida()

    print(f"[✔] {len(filas):,} partidas enriquecidas de {leidas:,} leídas")
    return pd.DataFrame(filas, columns=["Site", "turnos", "is_mate"])
