from pathlib import Path

import pandas as pd

from utils.aperturas import desenlace, eco_group, opening_side

DERIVED_COLUMNS = ["weekday", "hour", "eco_letter", "eco_group", "opening_side",
                   "desenlace_blancas", "desenlace_negras"]


def build_parquet(csv_path: str | Path, parquet_path: str | Path) -> int:
    csv_path = Path(csv_path)
    parquet_path = Path(parquet_path)
    parquet_path.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(csv_path)

    dt = pd.to_datetime(df["UTCDate"], format="%Y.%m.%d", errors="coerce")
    df["weekday"] = dt.dt.day_of_week.astype("Int64")
    df["hour"] = (
        pd.to_datetime(df["UTCTime"], format="%H:%M:%S", errors="coerce")
        .dt.hour.astype("Int64")
    )
    df["eco_letter"] = df["ECO"].astype("string").str[0].fillna("?")
    df["eco_group"] = df["ECO"].map(eco_group)
    df["opening_side"] = df["family"].map(opening_side)
    for color in ("blancas", "negras"):
        df[f"desenlace_{color}"] = [
            desenlace(r, e, color) for r, e in zip(df["Result"], df["ended_by"])
        ]

    df.to_parquet(parquet_path, index=False, compression="zstd")

    print(f"[✔] {len(df):,} filas → {parquet_path} "
          f"({parquet_path.stat().st_size / 1e6:,.1f} MB)")
    return len(df)
