"""Constantes compartidas por la app y las consultas."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

DATA_CSV = RAIZ / "datasets/games/csv/muestra_1M_enriquecido.csv"
DATA_PARQUET = RAIZ / "datasets/games/cache/games.parquet"

TC_ORDER = ("bullet", "blitz", "rapid", "classical", "otro")
ELO_ORDER = (
    "principiante (<1200)",
    "intermedio (1200-1600)",
    "avanzado (1600-2000)",
    "experto (>2000)",
)
ELO_SHORT = {
    "principiante (<1200)": "<1200",
    "intermedio (1200-1600)": "1200-1600",
    "avanzado (1600-2000)": "1600-2000",
    "experto (>2000)": ">2000",
}
TC_SHORT = {"bullet": "Bullet", "blitz": "Blitz", "rapid": "Rapid",
            "classical": "Classical", "otro": "Otro"}

DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")

MIN_GAMES = 500
EARLY_ABANDON_TURNS = 20
EXPORT_DETAIL_LIMIT = 100_000

# Paleta del dashboard.
COLORS = {
    "canvas": "#0F1216",
    "card": "#181E24",
    "border": "#2C3640",
    "text": "#FFFFFF",
    "text_secondary": "#94A3B8",
    "kpi_bg": "#1E2630",
    "info": "#38BDF8",
    "accent": "#10B981",
    "warning": "#EF4444",
    "gold": "#F59E0B",
    "white": "#F8FAFC",
    "black": "#A855F7",
    "draw": "#64748B",
    "muted": "#64748B",
    "grid": "#2C3640",
    "chip": "#CBD5E1",
}

# Dos colores por ritmo: el de la dona y el que se repite en leyendas.
TC_COLORS = {
    "bullet": "#EF4444",
    "blitz": "#F59E0B",
    "rapid": "#10B981",
    "classical": "#38BDF8",
    "otro": "#64748B",
}
