"""Construcción del modelo normalizado para Power BI.

Genera dimensiones y tablas de hechos a partir del dataset de análisis y del
CSV original del PGN (que es el que todavía conserva los nombres de usuario).
También deja una vista plana en Parquet para el dashboard de Streamlit.

Los archivos finales usan nombres en español, en minúsculas y con guiones
bajos. Las claves de las dimensiones conservan el sufijo ``_id``.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from utils.aperturas import opening_side

DIAS = {
    0: "lunes",
    1: "martes",
    2: "miércoles",
    3: "jueves",
    4: "viernes",
    5: "sábado",
    6: "domingo",
}


def _escapar(path: str | Path) -> str:
    return str(path).replace("'", "''")


def _registrar_dimensiones(
    con: duckdb.DuckDBPyConnection, fecha_col: str
) -> None:
    """Crea las dimensiones pequeñas (familia, apertura, tiempo, ritmo)."""
    familias = con.execute(
        "select distinct family as nombre_familia "
        "from base where family is not null order by 1"
    ).df()
    familias.insert(0, "familia_id", range(1, len(familias) + 1))
    familias["lado_apertura"] = familias["nombre_familia"].map(opening_side)
    con.register("dim_familia_df", familias)

    aperturas = con.execute(
        """
        select distinct trim(Opening) as nombre_apertura, family as nombre_familia
        from base
        where Opening is not null
        order by 1
        """
    ).df()
    aperturas = aperturas.merge(
        familias[["nombre_familia", "familia_id"]],
        on="nombre_familia",
        how="left",
    )
    aperturas.insert(0, "apertura_id", range(1, len(aperturas) + 1))
    con.register("dim_apertura_df", aperturas)

    ritmos = con.execute(
        "select distinct tc_type as tipo_ritmo "
        "from base where tc_type is not null order by 1"
    ).df()
    ritmos.insert(0, "ritmo_id", range(1, len(ritmos) + 1))
    con.register("dim_ritmo_df", ritmos)

    fechas = con.execute(
        f"select distinct cast({fecha_col} as date) as fecha from base order by 1"
    ).df()
    fechas["fecha_id"] = fechas["fecha"].dt.strftime("%Y%m%d").astype(int)
    fechas["anio"] = fechas["fecha"].dt.year.astype(int)
    fechas["mes"] = fechas["fecha"].dt.month.astype(int)
    fechas["dia_mes"] = fechas["fecha"].dt.day.astype(int)
    fechas["numero_dia_semana"] = fechas["fecha"].dt.day_of_week.astype(int)
    fechas["dia_semana"] = fechas["numero_dia_semana"].map(DIAS)
    fechas["es_fin_semana"] = (fechas["numero_dia_semana"] >= 5).astype(int)
    fechas["fecha"] = fechas["fecha"].dt.strftime("%Y-%m-%d")
    con.register("dim_tiempo_df", fechas)


def _copiar_parquet(
    con: duckdb.DuckDBPyConnection,
    consulta: str,
    destino: Path,
) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    con.execute(
        f"copy ({consulta}) to '{_escapar(destino)}' "
        "(format parquet, compression snappy)"
    )


def build_powerbi_model(
    analisis: pd.DataFrame,
    powerbi_dir: str | Path,
    dashboard_parquet: str | Path,
    raw_path: str | Path | None = None,
) -> dict:
    """Construye el modelo en estrella y la vista plana del dashboard.

    ``analisis`` debe ser el DataFrame limpio del notebook. Si ya trae las
    columnas ``White`` y ``Black``, se usan directamente. Si no, hay que
    indicar ``raw_path`` para recuperar los nombres de usuario.
    """
    powerbi_dir = Path(powerbi_dir)
    powerbi_dir.mkdir(parents=True, exist_ok=True)

    analisis = analisis.copy()
    tiene_nombres = {"White", "Black"}.issubset(analisis.columns)
    if tiene_nombres:
        analisis["White"] = analisis["White"].astype("string").str.strip()
        analisis["Black"] = analisis["Black"].astype("string").str.strip()
    # Acepta tanto el esquema del notebook (nombres del PGN) como la vista
    # plana ya normalizada.
    equivalencias = {
        "resultado": "Result",
        "elo_blancas": "WhiteElo",
        "elo_negras": "BlackElo",
        "codigo_eco": "ECO",
        "apertura": "Opening",
        "familia": "family",
        "tipo_ritmo": "tc_type",
        "motivo_fin": "ended_by",
        "elo_promedio": "elo_media",
        "banda_elo": "elo_band",
        "grupo_eco": "eco_group",
        "hora_utc": "hora",
    }
    analisis = analisis.rename(
        columns={
            k: v for k, v in equivalencias.items()
            if k in analisis.columns and v not in analisis.columns
        }
    )
    for columna in (
        "Result",
        "ECO",
        "Termination",
        "tc_type",
        "ended_by",
        "elo_band",
        "family",
    ):
        if columna in analisis.columns:
            analisis[columna] = analisis[columna].astype("string")

    if "hora" not in analisis.columns and "UTCTime" in analisis.columns:
        analisis["hora"] = pd.to_numeric(
            analisis["UTCTime"].astype("string").str.slice(0, 2),
            errors="coerce",
        ).astype("Int64")
    fecha_col = "UTCDate" if "UTCDate" in analisis.columns else "fecha"

    con = duckdb.connect()
    con.execute("SET threads=8")
    con.register("analisis_df", analisis)

    if tiene_nombres:
        if "partida_id" in analisis.columns:
            seleccion = "a.*"
        elif "Site" in analisis.columns:
            seleccion = "a.*, split_part(a.Site, '/', -1) as partida_id"
        else:
            raise ValueError(
                "El dataset debe tener 'partida_id' o 'Site' para construir el modelo."
            )
        con.execute(
            f"create or replace view base as select {seleccion} from analisis_df a"
        )
    else:
        if raw_path is None:
            raise ValueError(
                "Faltan las columnas White/Black; indica raw_path para recuperarlas."
            )
        raw_path = Path(raw_path)
        if raw_path.suffix.lower() == ".parquet":
            raw_reader = f"read_parquet('{_escapar(raw_path)}')"
        else:
            raw_reader = f"read_csv_auto('{_escapar(raw_path)}', header=true)"
        con.execute(
            f"""
            create or replace view raw as
            select
                Site,
                White,
                Black,
                split_part(Site, '/', -1) as partida_id
            from {raw_reader}
            """
        )
        if "Site" in analisis.columns:
            union = "a.Site = r.Site"
            partida = "split_part(a.Site, '/', -1)"
        else:
            union = "a.partida_id = r.partida_id"
            partida = "a.partida_id"
        con.execute(
            f"""
            create or replace view base as
            select
                a.*,
                nullif(trim(r.White), '') as White,
                nullif(trim(r.Black), '') as Black,
                {partida} as partida_id
            from analisis_df a
            join raw r on {union}
            """
        )

    _registrar_dimensiones(con, fecha_col)

    # Dimensión de jugadores: una fila por usuario único.
    con.execute(
        """
        create or replace table dim_jugador as
        select
            row_number() over (order by usuario) as jugador_id,
            usuario as nombre_usuario
        from (
            select distinct usuario
            from (
                select White as usuario from base
                union all
                select Black as usuario from base
            )
            where usuario is not null
        )
        """
    )

    # Hechos de partida.
    con.execute(
        f"""
        create or replace view fact_partida as
        select
            b.partida_id,
            t.fecha_id,
            ap.apertura_id,
            fa.familia_id,
            ri.ritmo_id,
            b.hora as hora_utc,
            b.Result as resultado,
            b.ended_by as motivo_fin,
            b.ECO as codigo_eco,
            b.eco_group as grupo_eco,
            b.turnos,
            b.elo_media as elo_promedio,
            b.elo_band as banda_elo
        from base b
        join dim_tiempo_df t on cast(b.{fecha_col} as date) = cast(t.fecha as date)
        join dim_apertura_df ap on trim(b.Opening) = ap.nombre_apertura
        join dim_familia_df fa on b.family = fa.nombre_familia
        join dim_ritmo_df ri on b.tc_type = ri.tipo_ritmo
        """
    )

    # Hechos de participación: dos filas por partida (blancas y negras).
    con.execute(
        """
        create or replace view fact_participacion as
        select
            b.partida_id,
            j.jugador_id,
            'blancas' as color,
            b.WhiteElo as elo,
            case
                when b.Result = '1-0' then 1.0
                when b.Result = '1/2-1/2' then 0.5
                else 0.0
            end as puntos
        from base b
        join dim_jugador j on b.White = j.nombre_usuario
        union all
        select
            b.partida_id,
            j.jugador_id,
            'negras' as color,
            b.BlackElo as elo,
            case
                when b.Result = '0-1' then 1.0
                when b.Result = '1/2-1/2' then 0.5
                else 0.0
            end as puntos
        from base b
        join dim_jugador j on b.Black = j.nombre_usuario
        """
    )

    # Vista plana para Streamlit: nombres descriptivos y sin claves internas.
    con.execute(
        """
        create or replace view dashboard as
        select
            f.partida_id,
            t.fecha,
            f.hora_utc,
            f.resultado,
            p.elo_blancas,
            p.elo_negras,
            f.codigo_eco,
            ap.nombre_apertura as apertura,
            fa.nombre_familia as familia,
            ri.tipo_ritmo,
            f.motivo_fin,
            f.turnos,
            f.elo_promedio,
            f.banda_elo,
            t.numero_dia_semana,
            t.dia_semana,
            t.es_fin_semana,
            f.grupo_eco,
            fa.lado_apertura,
            case
                when f.resultado = '1/2-1/2' then 'Tablas'
                when f.resultado not in ('1-0', '0-1')
                     or f.motivo_fin not in ('jaque mate', 'abandono', 'tiempo')
                    then 'Otro'
                when f.motivo_fin = 'jaque mate' and f.resultado = '1-0' then 'Das mate'
                when f.motivo_fin = 'jaque mate' and f.resultado = '0-1' then 'Recibes mate'
                when f.motivo_fin = 'abandono' and f.resultado = '1-0' then 'Rival abandona'
                when f.motivo_fin = 'abandono' and f.resultado = '0-1' then 'Abandonas'
                when f.motivo_fin = 'tiempo' and f.resultado = '1-0' then 'Ganas por tiempo'
                when f.motivo_fin = 'tiempo' and f.resultado = '0-1' then 'Pierdes por tiempo'
                else 'Otro'
            end as desenlace_blancas,
            case
                when f.resultado = '1/2-1/2' then 'Tablas'
                when f.resultado not in ('1-0', '0-1')
                     or f.motivo_fin not in ('jaque mate', 'abandono', 'tiempo')
                    then 'Otro'
                when f.motivo_fin = 'jaque mate' and f.resultado = '0-1' then 'Das mate'
                when f.motivo_fin = 'jaque mate' and f.resultado = '1-0' then 'Recibes mate'
                when f.motivo_fin = 'abandono' and f.resultado = '0-1' then 'Rival abandona'
                when f.motivo_fin = 'abandono' and f.resultado = '1-0' then 'Abandonas'
                when f.motivo_fin = 'tiempo' and f.resultado = '0-1' then 'Ganas por tiempo'
                when f.motivo_fin = 'tiempo' and f.resultado = '1-0' then 'Pierdes por tiempo'
                else 'Otro'
            end as desenlace_negras
        from fact_partida f
        join dim_tiempo_df t on f.fecha_id = t.fecha_id
        join dim_apertura_df ap on f.apertura_id = ap.apertura_id
        join dim_familia_df fa on f.familia_id = fa.familia_id
        join dim_ritmo_df ri on f.ritmo_id = ri.ritmo_id
        left join (
            select
                partida_id,
                max(case when color = 'blancas' then elo end) as elo_blancas,
                max(case when color = 'negras' then elo end) as elo_negras
            from fact_participacion
            group by partida_id
        ) p on f.partida_id = p.partida_id
        """
    )

    dims = {
        "dim_jugador": (
            "select jugador_id, nombre_usuario from dim_jugador order by jugador_id"
        ),
        "dim_apertura": (
            "select apertura_id, nombre_apertura, familia_id "
            "from dim_apertura_df order by apertura_id"
        ),
        "dim_familia": (
            "select familia_id, nombre_familia, lado_apertura "
            "from dim_familia_df order by familia_id"
        ),
        "dim_tiempo": (
            "select fecha_id, fecha, anio, mes, dia_mes, numero_dia_semana, "
            "dia_semana, es_fin_semana from dim_tiempo_df order by fecha_id"
        ),
        "dim_ritmo": (
            "select ritmo_id, tipo_ritmo from dim_ritmo_df order by ritmo_id"
        ),
    }
    for nombre, consulta in dims.items():
        _copiar_parquet(con, consulta, powerbi_dir / f"{nombre}.parquet")

    _copiar_parquet(
        con,
        "select * from fact_partida order by partida_id",
        powerbi_dir / "fact_partida.parquet",
    )
    _copiar_parquet(
        con,
        "select * from fact_participacion order by partida_id, color",
        powerbi_dir / "fact_participacion.parquet",
    )

    # Vista plana para Streamlit y para el reporte de Power BI.
    dashboard_parquet = Path(dashboard_parquet)
    dashboard_parquet.parent.mkdir(parents=True, exist_ok=True)
    _copiar_parquet(
        con,
        "select * from dashboard order by fecha, hora_utc, partida_id",
        dashboard_parquet,
    )

    filas = con.execute("select count(*) from dashboard").fetchone()[0]
    filas_partidas = con.execute("select count(*) from fact_partida").fetchone()[0]
    filas_participacion = con.execute(
        "select count(*) from fact_participacion"
    ).fetchone()[0]
    con.close()

    return {
        "partidas": int(filas_partidas),
        "participaciones": int(filas_participacion),
        "filas_dashboard": int(filas),
        "powerbi_dir": str(powerbi_dir),
        "dashboard_parquet": str(dashboard_parquet),
    }
