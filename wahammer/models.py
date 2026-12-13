"""Registro central de modelos 3D.

Para usar modelos baixados da internet:
1. Coloque o(s) arquivo(s) .obj (+ .mtl + texturas) em models/
2. Edite os dicionários abaixo apontando 'file' para o nome do arquivo
3. Ajuste 'scale', 'y_offset' e 'rotation_y' conforme necessário
"""

from pathlib import Path

MODELS_DIR = Path(__file__).parent / "models"
FALLBACK = "cube"

# ======================================================================
# CONFIGURAÇÃO — edite aqui para plugar seus modelos
#   file       : arquivo em models/  (use "cube" para o cubo padrão)
#   scale      : multiplicador de tamanho (1.0 = tamanho base do tipo)
#   y_offset   : 0.0 = origem nos pés | 0.5 = origem no centro
#   rotation_y : correção de orientação em graus (0, 90, 180, 270)
#   tint       : True pinta com cor da facção, False mantém texturas
# ======================================================================

TILE_MODEL = {
    "file": "cube",
    "scale": 1.0,
    "y_offset": 0.5,
    "rotation_y": 0,
    "tint": True,
}

UNIT_MODELS = {
    # ---- IMPERIUM ----
    "SPACE_MARINE": {"file": "cube", "scale": 1.0, "y_offset": 0.5, "rotation_y": 0, "tint": True},
    "STERNGUARD":   {"file": "cube", "scale": 1.0, "y_offset": 0.5, "rotation_y": 0, "tint": True},
    "DREADNOUGHT":  {"file": "cube", "scale": 1.0, "y_offset": 0.5, "rotation_y": 0, "tint": True},
    # ---- CAOS ----
    "CHAOS_MARINE": {"file": "cube", "scale": 1.0, "y_offset": 0.5, "rotation_y": 0, "tint": True},
    "CHAOS_SPAWN":  {"file": "cube", "scale": 1.0, "y_offset": 0.5, "rotation_y": 0, "tint": True},
    "CHAOS_LORD":   {"file": "cube", "scale": 1.0, "y_offset": 0.5, "rotation_y": 0, "tint": True},
}

# Exemplo de como ficaria com um modelo real:
#   "SPACE_MARINE": {"file": "space_marine.obj", "scale": 0.4,
#                    "y_offset": 0.0, "rotation_y": 180, "tint": False},


# ======================================================================
# Resolução — valida existência e devolve config normalizada
# ======================================================================
def _resolve(entry):
    filename = entry.get("file", FALLBACK)

    if filename == FALLBACK:
        return {
            "model": FALLBACK,
            "scale": entry.get("scale", 1.0),
            "y_offset": entry.get("y_offset", 0.5),
            "rotation_y": entry.get("rotation_y", 0),
            "tint": True,
        }

    path = MODELS_DIR / filename
    if not path.exists():
        print(f"[models] AVISO: '{filename}' não encontrado — usando cube.")
        return {
            "model": FALLBACK,
            "scale": entry.get("scale", 1.0),
            "y_offset": 0.5,
            "rotation_y": 0,
            "tint": True,
        }

    return {
        "model": str(path),
        "scale": entry.get("scale", 1.0),
        "y_offset": entry.get("y_offset", 0.0),
        "rotation_y": entry.get("rotation_y", 0),
        "tint": entry.get("tint", False),
    }


def resolve_unit_model(unit_type):
    return _resolve(UNIT_MODELS.get(unit_type, {"file": FALLBACK}))


def resolve_tile_model():
    return _resolve(TILE_MODEL)