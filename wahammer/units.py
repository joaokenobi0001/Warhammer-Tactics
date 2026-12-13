"""Fábrica de unidades."""

from config import UNIT_TYPES


def create_unit(unit_type, faction, row, col):
    info = UNIT_TYPES[unit_type]
    return {
        "type": unit_type,
        "name": info["name"],
        "faction": faction,
        "health": info["health"],
        "max_health": info["health"],
        "attack": info["attack"],
        "range": info["range"],
        "move": info["move"],
        "row": row,
        "col": col,
        "symbol": info["symbol"],
        "has_moved": False,
        "has_attacked": False,
    }


def is_alive(unit):
    return unit is not None and unit["health"] > 0