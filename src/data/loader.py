from pathlib import Path

import duckdb
import streamlit as st

from src import config
from src.data.schema import GAMES_VIEW_SQL


def _dir(model_dir: Path | None = None) -> Path:
    return Path(model_dir or config.POWERBI_DIR).resolve()


def model_exists(model_dir: Path | None = None) -> bool:
    path = _dir(model_dir)
    return all((path / f"{tabla}.parquet").exists() for tabla in config.MODEL_TABLES)


@st.cache_resource(show_spinner=False)
def get_connection(model_dir: Path | None = None) -> duckdb.DuckDBPyConnection:
    path = _dir(model_dir)
    conn = duckdb.connect()

    for tabla in config.MODEL_TABLES:
        archivo = str(path / f"{tabla}.parquet").replace("'", "''")
        conn.execute(
            f"create or replace view {tabla} as "
            f"select * from read_parquet('{archivo}')"
        )

    conn.execute(f"create or replace view games as {GAMES_VIEW_SQL}")
    return conn
