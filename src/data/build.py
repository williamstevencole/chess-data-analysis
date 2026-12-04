from pathlib import Path

import pandas as pd

from utils.aperturas import desenlace, eco_group, opening_side

# Equivalencias entre el esquema plano antiguo y el actual.
RENOMBRES = {
    "Result": "resultado",
    "WhiteElo": "elo_blancas",
    "BlackElo": "elo_negras",
    "ECO": "codigo_eco",
    "Opening": "apertura",
    "family": "familia",
    "tc_type": "tipo_ritmo",
    "ended_by": "motivo_fin",
    "elo_media": "elo_promedio",
    "elo_band": "banda_elo",
    "weekday": "numero_dia_semana",
    "hour": "hora_utc",
    "eco_group": "grupo_eco",
    "opening_side": "lado_apertura",
}

DIAS = {
    0: "lunes", 1: "martes", 2: "miércoles", 3: "jueves",
    4: "viernes", 5: "sábado", 6: "domingo",
}


def build_parquet(source_path: str | Path, parquet_path: str | Path) -> int:
    """Convierte la vista plana a Parquet y completa columnas derivadas.

    Acepta tanto el esquema plano actual como el antiguo, de modo que sirve
    como respaldo si se parte de un CSV previo a la normalización.
    """
    source_path = Path(source_path)
    parquet_path = Path(parquet_path)
    parquet_path.parent.mkdir(parents=True, exist_ok=True)

    if source_path.suffix == ".parquet":
        df = pd.read_parquet(source_path)
    else:
        df = pd.read_csv(source_path)

    df = df.rename(columns={k: v for k, v in RENOMBRES.items() if k in df.columns})

    if "fecha" not in df.columns and "UTCDate" in df.columns:
        df["fecha"] = (
            pd.to_datetime(df["UTCDate"], errors="coerce")
            .dt.strftime("%Y-%m-%d")
        )
    if "hora_utc" not in df.columns and "UTCTime" in df.columns:
        df["hora_utc"] = pd.to_numeric(
            df["UTCTime"].astype("string").str.slice(0, 2), errors="coerce"
        ).astype("Int64")

    fecha = pd.to_datetime(df.get("fecha"), errors="coerce")
    if "numero_dia_semana" not in df.columns:
        df["numero_dia_semana"] = fecha.dt.day_of_week.astype("Int64")
    if "dia_semana" not in df.columns:
        df["dia_semana"] = fecha.dt.day_of_week.map(DIAS).astype("string")
    if "es_fin_semana" not in df.columns:
        df["es_fin_semana"] = fecha.dt.day_of_week.ge(5).astype(int)
    if "grupo_eco" not in df.columns and "codigo_eco" in df.columns:
        df["grupo_eco"] = df["codigo_eco"].astype("string").map(eco_group)
    if "lado_apertura" not in df.columns and "familia" in df.columns:
        df["lado_apertura"] = df["familia"].astype("string").map(opening_side)
    if "desenlace_blancas" not in df.columns and "resultado" in df.columns:
        for color in ("blancas", "negras"):
            df[f"desenlace_{color}"] = [
                desenlace(r, m, color)
                for r, m in zip(df["resultado"], df["motivo_fin"])
            ]

    df.to_parquet(parquet_path, index=False, compression="snappy")

    print(f"[✔] {len(df):,} filas → {parquet_path} "
          f"({parquet_path.stat().st_size / 1e6:,.1f} MB)")
    return len(df)
