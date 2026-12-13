"""Constantes e definições globais do jogo."""

BOARD_SIZE = 8

# Cores do tabuleiro
LIGHT_COLOR = "#3a506b"
DARK_COLOR = "#1c2541"
HIGHLIGHT_COLOR = "#ff6b6b"
LAST_MOVE_COLOR = "#5bc0be"
IMPERIAL_COLOR = "#e63946"
CHAOS_COLOR = "#7209b7"

# Cores das barras de vida
HEALTH_BAR_GREEN = "#4CAF50"
HEALTH_BAR_YELLOW = "#FFC107"
HEALTH_BAR_RED = "#F44336"
HEALTH_BAR_BG = "#333333"

# Cores de fundo / texto
BG_MAIN = "#0b132b"
BG_PANEL = "#1c2541"
FG_ACCENT = "#5bc0be"
FG_LIGHT = "#f1faee"
FG_MUTED = "#a8dadc"

# Cores de destaque
MOVE_COLOR = "#2a9d8f"
ATTACK_COLOR = "#e63946"
SELECT_COLOR = "#ffba08"

# Constantes específicas da versão 3D (Ursina)
TILE_THICKNESS = 0.1
TILE_SIZE = 0.95

# ======================================================================
# Tipos de unidades
# ======================================================================
UNIT_TYPES = {
    # ---- IMPERIUM ----
    # Space Marine atirador: acerta longe, mas é frágil
    "SPACE_MARINE": {"name": "Assaulto", "health": 2, "attack": 2,
                     "range": 3, "move": 2, "symbol": "🎯"},
    # Sternguard: combate próximo, mais resistente
    "STERNGUARD":   {"name": "Bladeguard",      "health": 4, "attack": 3,
                     "range": 1, "move": 2, "symbol": "🛡️"},
    # Dreadnought: tanque lento, muito dano
    "DREADNOUGHT":  {"name": "Dreadnought",     "health": 5, "attack": 4,
                     "range": 2, "move": 1, "symbol": "🤖"},
    # ---- CAOS ----
    "CHAOS_MARINE": {"name": "Marine do Caos",  "health": 3, "attack": 2,
                     "range": 1, "move": 2, "symbol": "👿"},
    "CHAOS_SPAWN":  {"name": "Spawn do Caos",   "health": 4, "attack": 3,
                     "range": 1, "move": 3, "symbol": "🐙"},
    "CHAOS_LORD":   {"name": "Lord do Caos",    "health": 5, "attack": 4,
                     "range": 2, "move": 2, "symbol": "👑"},
}

# ======================================================================
# Construtor de equipe
# ======================================================================
TEAM_SIZE = 6

IMPERIUM_ROSTER = ["SPACE_MARINE", "STERNGUARD", "DREADNOUGHT"]
CHAOS_ROSTER    = ["CHAOS_MARINE", "CHAOS_SPAWN", "CHAOS_LORD"]

# Time padrão do bot quando o humano está na facção oposta
DEFAULT_IMPERIAL_TEAM = [
    "DREADNOUGHT", "STERNGUARD", "STERNGUARD",
    "SPACE_MARINE", "SPACE_MARINE", "SPACE_MARINE",
]
DEFAULT_CHAOS_TEAM = [
    "CHAOS_LORD", "CHAOS_MARINE", "CHAOS_MARINE",
    "CHAOS_MARINE", "CHAOS_SPAWN", "CHAOS_SPAWN",
]

# Posição no tabuleiro por índice do time
# Índices 0-2: back row (mais longe do inimigo)
# Índices 3-5: front row
IMPERIAL_POSITIONS = [(7, 2), (7, 3), (7, 4), (6, 1), (6, 3), (6, 5)]
CHAOS_POSITIONS    = [(0, 2), (0, 3), (0, 4), (1, 1), (1, 3), (1, 5)]