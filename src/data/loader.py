from pathlib import Path

import duckdb
import streamlit as st

from src import config


def parquet_exists(parquet_path: Path | None = None) -> bool:
    return (parquet_path or config.DATA_PARQUET).exists()


@st.cache_resource(show_spinner=False)
def get_connection(parquet_path: Path | None = None) -> duckdb.DuckDBPyConnection:
    path = Path(parquet_path or config.DATA_PARQUET).resolve()
    conn = duckdb.connect()
    escaped = str(path).replace("'", "''")
    conn.execute(
        f"create or replace view games as select * from read_parquet('{escaped}')"
    )
    return conn
