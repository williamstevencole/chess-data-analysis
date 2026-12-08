"""Vistas SQL compartidas por el dashboard.

La app no lee una tabla plana: registra las dimensiones y los hechos en DuckDB
y construye la vista ``games`` uniéndolos. Así Streamlit consume el mismo
modelo normalizado que Power BI.
"""

GAMES_VIEW_SQL = """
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
join dim_tiempo t on f.fecha_id = t.fecha_id
join dim_apertura ap on f.apertura_id = ap.apertura_id
join dim_familia fa on f.familia_id = fa.familia_id
join dim_ritmo ri on f.ritmo_id = ri.ritmo_id
left join (
    select
        partida_id,
        max(case when color = 'blancas' then elo end) as elo_blancas,
        max(case when color = 'negras' then elo end) as elo_negras
    from fact_participacion
    group by partida_id
) p on f.partida_id = p.partida_id
"""
