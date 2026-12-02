"""Lectura de PGN y extracción de datos que no vienen en el CSV base.

Estas funciones se conservan para poder reproducir el enriquecimiento del
dataset desde los PGN originales de Lichess. El notebook usa por defecto el
CSV ya enriquecido, porque recorrer un PGN de 2,3 GB tarda varios minutos.
"""

from __future__ import annotations

import subprocess
from contextlib import contextmanager
from pathlib import Path

import pandas as pd

RESULTADOS = {"1-0", "0-1", "1/2-1/2", "*"}
MAGIC_ZSTD = b"\x28\xb5\x2f\xfd"


def _es_zstd(path: Path, magic: bytes) -> bool:
    if path.suffix.lower() in {".zst", ".zstd"}:
        return True
    if magic == MAGIC_ZSTD:
        return True
    # Lichess antepone un "skippable frame": 50 2A 4D 18 .. 5F 2A 4D 18
    return len(magic) == 4 and 0x50 <= magic[0] <= 0x5F and magic[1:] == b"\x2a\x4d\x18"


@contextmanager
def abrir_pgn(path):
    """Abre un .pgn normal o un .pgn.zst descomprimiendo al vuelo."""
    path = Path(path)
    with open(path, "rb") as probe:
        magic = probe.read(4)

    if _es_zstd(path, magic):
        proc = subprocess.Popen(
            ["zstdcat", "-dc", str(path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="ignore",
        )
        try:
            yield proc.stdout
        finally:
            proc.stdout.close()
            if proc.poll() is None:
                proc.terminate()
            proc.wait()
    else:
        with open(path, "r", encoding="utf-8", errors="ignore") as fin:
            yield fin


def ply_y_mate(lineas_movetext) -> tuple[int, int]:
    """Cuenta medias jugadas (ply) y detecta mate por el '#' final."""
    texto = " ".join(lineas_movetext)
    # Los comentarios de Lichess pueden contener texto con números o '#';
    # se eliminan antes de contar las jugadas SAN.
    import re

    texto = re.sub(r"\{[^}]*\}", " ", texto)

    ply = 0
    ultimo = ""
    for token in texto.split():
        # "1." y "1..." son números de jugada; las SAN nunca terminan en "."
        if token.endswith(".") or token in RESULTADOS or token.startswith("$"):
            continue
        ply += 1
        ultimo = token

    return ply, int(ultimo.endswith("#"))


def extras_desde_pgn(pgn_path, sitios, progreso: int = 100_000) -> pd.DataFrame:
    """Devuelve Site, ply e is_mate para los Site solicitados.

    Corta cuando ya encontró todos los sitios pedidos. Si el CSV es una
    muestra aleatoria, recorre el PGN completo.
    """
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
            filas.append({"Site": sitio, "ply": ply, "is_mate": mate})
            pendientes.discard(sitio)
        headers, movetext = {}, []
        if leidas % progreso == 0:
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
    return pd.DataFrame(filas, columns=["Site", "ply", "is_mate"])
