"""Lógica pura do jogo (sem dependência de Ursina/Tkinter)."""

from config import (
    BOARD_SIZE, TEAM_SIZE,
    IMPERIAL_POSITIONS, CHAOS_POSITIONS,
    DEFAULT_IMPERIAL_TEAM, DEFAULT_CHAOS_TEAM,
)
from units import create_unit


class GameState:
    def __init__(self, board_size=BOARD_SIZE):
        self.board_size = board_size
        self.reset()

    # ------------------------------------------------------------------
    # Inicialização
    # ------------------------------------------------------------------
    def reset(self, imperial_team=None, chaos_team=None):
        self.board = [[None] * self.board_size for _ in range(self.board_size)]
        self.units = []
        self.imperial_units = []
        self.chaos_units = []
        self.current_player = "IMPERIAL"
        self.game_active = False
        self.selected_unit = None
        self.available_moves = []
        self.turn_count = 1
        self._initialize_units(
            imperial_team or DEFAULT_IMPERIAL_TEAM,
            chaos_team or DEFAULT_CHAOS_TEAM,
        )

    def _initialize_units(self, imperial_team, chaos_team):
        for i, unit_type in enumerate(imperial_team[:TEAM_SIZE]):
            row, col = IMPERIAL_POSITIONS[i]
            u = create_unit(unit_type, "IMPERIAL", row, col)
            self.units.append(u)
            self.imperial_units.append(u)
            self.board[row][col] = u
        for i, unit_type in enumerate(chaos_team[:TEAM_SIZE]):
            row, col = CHAOS_POSITIONS[i]
            u = create_unit(unit_type, "CHAOS", row, col)
            self.units.append(u)
            self.chaos_units.append(u)
            self.board[row][col] = u

    # ------------------------------------------------------------------
    # Consultas
    # ------------------------------------------------------------------
    def alive_units(self, faction):
        pool = self.imperial_units if faction == "IMPERIAL" else self.chaos_units
        return [u for u in pool if u["health"] > 0]

    def unit_at(self, row, col):
        return self.board[row][col]

    def is_inside(self, row, col):
        return 0 <= row < self.board_size and 0 <= col < self.board_size

    # ------------------------------------------------------------------
    # Cálculo de ações
    # ------------------------------------------------------------------
    def calculate_moves(self, unit):
        moves = []
        for dr in range(-unit["move"], unit["move"] + 1):
            for dc in range(-unit["move"], unit["move"] + 1):
                if abs(dr) + abs(dc) > unit["move"] or (dr == 0 and dc == 0):
                    continue
                nr, nc = unit["row"] + dr, unit["col"] + dc
                if self.is_inside(nr, nc) and self.board[nr][nc] is None:
                    moves.append((nr, nc, "move"))
        return moves

    def calculate_attacks(self, unit):
        attacks = []
        for dr in range(-unit["range"], unit["range"] + 1):
            for dc in range(-unit["range"], unit["range"] + 1):
                if abs(dr) + abs(dc) > unit["range"] or (dr == 0 and dc == 0):
                    continue
                nr, nc = unit["row"] + dr, unit["col"] + dc
                if not self.is_inside(nr, nc):
                    continue
                target = self.board[nr][nc]
                if target and target["faction"] != unit["faction"] and target["health"] > 0:
                    attacks.append((nr, nc, "attack"))
        return attacks

    def available_actions_for(self, unit):
        actions = []
        if not unit["has_moved"]:
            actions.extend(self.calculate_moves(unit))
        if not unit["has_attacked"]:
            actions.extend(self.calculate_attacks(unit))
        return actions

    # ------------------------------------------------------------------
    # Seleção
    # ------------------------------------------------------------------
    def select_unit(self, unit):
        self.selected_unit = unit
        self.available_moves = self.available_actions_for(unit)

    def clear_selection(self):
        self.selected_unit = None
        self.available_moves = []

    # ------------------------------------------------------------------
    # Ações
    # ------------------------------------------------------------------
    def move_unit(self, unit, new_row, new_col):
        self.board[unit["row"]][unit["col"]] = None
        unit["row"] = new_row
        unit["col"] = new_col
        unit["has_moved"] = True
        self.board[new_row][new_col] = unit
        self.clear_selection()

    def attack_unit(self, attacker, target_row, target_col):
        target = self.board[target_row][target_col]
        if not target or target["faction"] == attacker["faction"]:
            return None

        damage = attacker["attack"]
        target["health"] -= damage
        attacker["has_attacked"] = True
        destroyed = target["health"] <= 0

        if destroyed:
            target["health"] = 0
            self.board[target_row][target_col] = None
            if target in self.imperial_units:
                self.imperial_units.remove(target)
            if target in self.chaos_units:
                self.chaos_units.remove(target)

        self.clear_selection()
        return {"attacker": attacker, "target": target,
                "damage": damage, "destroyed": destroyed}

    def end_turn(self):
        for unit in self.units:
            if unit["faction"] == self.current_player:
                unit["has_moved"] = False
                unit["has_attacked"] = False
        self.current_player = "CHAOS" if self.current_player == "IMPERIAL" else "IMPERIAL"
        self.turn_count += 1
        self.clear_selection()

    # ------------------------------------------------------------------
    # Vitória
    # ------------------------------------------------------------------
    def check_victory(self):
        if not self.alive_units("IMPERIAL"):
            return "CHAOS"
        if not self.alive_units("CHAOS"):
            return "IMPERIAL"
        return None