from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

POWERBI_DIR = RAIZ / "datasets/games/powerbi"
MODEL_TABLES = (
    "dim_jugador",
    "dim_apertura",
    "dim_familia",
    "dim_tiempo",
    "dim_ritmo",
    "fact_partida",
    "fact_participacion",
)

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
    "canvas": "#0F1216",
    "card": "#181E24",
    "border": "#2C3640",
    "text": "#F4EFEA",
    "text_secondary": "#94A3B8",
    "kpi_bg": "#1E2630",
    "plot_bg": "#111518",
    "info": "#38BDF8",
    "accent": "#10B981",
    "warning": "#EF4444",
    "gold": "#D4AF37",
    "orange": "#F59E0B",
    "white": "#F8FAFC",
    "black": "#A855F7",
    "draw": "#64748B",
    "muted": "#64748B",
    "grid": "#262D35",
    "chip": "#94A3B8",
    "tick": "#D6DCE4",
}

FONT_SERIF = "Playfair Display, Georgia, serif"
FONT_SANS = "Roboto Condensed, Arial Narrow, Arial, sans-serif"

TC_COLORS = {
    "bullet": "#EF4444",
    "blitz": "#F59E0B",
    "rapid": "#10B981",
    "classical": "#38BDF8",
    "otro": "#64748B",
}
