"""Abre archivos PGN normales o comprimidos con zstd.

Centraliza el acceso al texto para que los demás módulos no tengan que
preocuparse por el formato del archivo.
"""

from __future__ import annotations

import subprocess
from contextlib import contextmanager
from pathlib import Path

MAGIC_ZSTD = b"\x28\xb5\x2f\xfd"


def _es_zstd(path: Path, magic: bytes) -> bool:
    """Detecta si un archivo es zstd por extensión o por sus primeros bytes.
    Se usa para elegir entre abrir el archivo o descomprimirlo al vuelo.
    """
    if path.suffix.lower() in {".zst", ".zstd"}:
        return True
    if magic == MAGIC_ZSTD:
        return True
    # Lichess antepone un "skippable frame": 50 2A 4D 18 .. 5F 2A 4D 18
    return len(magic) == 4 and 0x50 <= magic[0] <= 0x5F and magic[1:] == b"\x2a\x4d\x18"


@contextmanager
def abrir_pgn(path):
    """Abre un .pgn normal o un .pgn.zst descomprimiendo al vuelo.

    Devuelve un iterador de líneas de texto y cierra el proceso de zstd al
    terminar, incluso si ocurre un error durante la lectura.
    """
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
