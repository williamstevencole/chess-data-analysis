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

COLORS = {
    "canvas": "#E6E6E6",
    "card": "#FFFFFF",
    "border": "#C9C9C9",
    "line": "#D9D9D9",
    "text": "#2B2B2B",
    "text_secondary": "#4A4A4A",
    "kpi_bg": "#FFFFFF",
    "plot_bg": "#FFFFFF",
    "info": "#2B2B2B",
    "accent": "#2B2B2B",
    "warning": "#ED4833",
    "gold": "#ED4833",
    "orange": "#F4826E",
    "white": "#FFFFFF",
    "black": "#7A7A7A",
    "draw": "#B5B5B5",
    "muted": "#8A8A8A",
    "grid": "#E5E5E5",
    "chip": "#4A4A4A",
    "tick": "#4A4A4A",
}

FONT_SERIF = "Playfair Display, Georgia, serif"
FONT_SANS = "Roboto Condensed, Arial Narrow, Arial, sans-serif"

TC_COLORS = {
    "bullet": "#ED4833",
    "blitz": "#F4826E",
    "rapid": "#2B2B2B",
    "classical": "#7A7A7A",
    "otro": "#B5B5B5",
}
