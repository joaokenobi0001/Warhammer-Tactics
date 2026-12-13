"""Controlador principal — GameState + BotAI + UI 3D."""

import math

from ursina import invoke, camera, Vec3

from config import (
    BOARD_SIZE,
    IMPERIUM_ROSTER, CHAOS_ROSTER,
    DEFAULT_IMPERIAL_TEAM, DEFAULT_CHAOS_TEAM,
)
from game_state import GameState
from bot import BotAI
from ui_board import Board3DPanel
from ui_panel import HUD3D


class GameApp3D:
    # Câmera: 25° a partir da vertical (0° = top-down puro)
    CAMERA_TILT_DEG = -15
    CAMERA_DISTANCE = 13.5
    CAMERA_FOV = 60

    def __init__(self):
        self.state = GameState(BOARD_SIZE)
        self.state.game_active = False
        self.human_faction = 'IMPERIAL'
        self.bot = BotAI('CHAOS')

        self._setup_camera()

        self.board = Board3DPanel(on_tile_click=self.on_tile_click)
        self.hud = HUD3D(callbacks={
            'end_turn': self.end_turn,
            'resign':   self.resign,
            'new_game': self.new_game,
        })
        self.hud.show_start_screen(self.start_game)

    # ------------------------------------------------------------------
    # Câmera
    # ------------------------------------------------------------------
    def _setup_camera(self):
        t = math.radians(self.CAMERA_TILT_DEG)
        y = self.CAMERA_DISTANCE * math.cos(t)
        z = self.CAMERA_DISTANCE * math.sin(t)

        camera.position = (0, y, z)
        camera.look_at(Vec3(0, 0, 0))
        camera.fov = self.CAMERA_FOV

    # ------------------------------------------------------------------
    # Fluxo: facção -> construtor -> partida
    # ------------------------------------------------------------------
    def start_game(self, faction):
        """Escolha de facção. Abre o construtor de equipe."""
        self.human_faction = faction
        bot_faction = 'CHAOS' if faction == 'IMPERIAL' else 'IMPERIAL'
        self.bot = BotAI(bot_faction)

        self.hud.hide_start_screen()
        roster = IMPERIUM_ROSTER if faction == 'IMPERIAL' else CHAOS_ROSTER
        self.hud.show_team_builder(
            roster, faction,
            on_confirm=self._on_team_confirmed,
            on_cancel=self._on_team_cancelled,
        )

    def _on_team_confirmed(self, team):
        self.hud.hide_team_builder()

        if self.human_faction == 'IMPERIAL':
            imperial_team = team
            chaos_team = DEFAULT_CHAOS_TEAM
        else:
            imperial_team = DEFAULT_IMPERIAL_TEAM
            chaos_team = team

        self.state.reset(imperial_team, chaos_team)
        self.state.game_active = True
        self.board.sync_units(self.state)
        self.board.render(self.state)
        self.hud.show_game(self.state, self.human_faction)

        if self.state.current_player == self.bot.faction:
            invoke(self.make_bot_move, delay=1.2)

    def _on_team_cancelled(self):
        self.hud.hide_team_builder()
        self.hud.show_start_screen(self.start_game)

    # ------------------------------------------------------------------
    # Clique no tabuleiro
    # ------------------------------------------------------------------
    def on_tile_click(self, row, col):
        if not self.state.game_active:
            return
        if self.state.current_player != self.human_faction:
            return

        if self.state.selected_unit:
            for mr, mc, mtype in self.state.available_moves:
                if mr == row and mc == col:
                    if mtype == 'move':
                        self._do_move(self.state.selected_unit, row, col)
                    else:
                        self._do_attack(self.state.selected_unit, row, col)
                    return

        unit = self.state.unit_at(row, col)
        if unit and unit['faction'] == self.human_faction:
            self.state.select_unit(unit)
            self.board.render(self.state)
            self.hud.show_game(self.state, self.human_faction)
            self.board.bounce(unit)
        else:
            self.state.clear_selection()
            self.board.render(self.state)
            self.hud.show_game(self.state, self.human_faction)

    # ------------------------------------------------------------------
    # Ações
    # ------------------------------------------------------------------
    def _do_move(self, unit, row, col):
        self.state.move_unit(unit, row, col)
        self.board.animate_move(unit)
        self.board.render(self.state)
        self.hud.show_game(self.state, self.human_faction)
        self._check_victory()

    def _do_attack(self, attacker, row, col):
        target = self.state.unit_at(row, col)
        result = self.state.attack_unit(attacker, row, col)
        if result:
            self.board.animate_hit(target, result['destroyed'])
        self.board.render(self.state)
        self.hud.show_game(self.state, self.human_faction)
        self._check_victory()

    def _check_victory(self):
        winner = self.state.check_victory()
        if winner:
            self.game_over(winner)

    # ------------------------------------------------------------------
    # Turnos
    # ------------------------------------------------------------------
    def end_turn(self):
        if not self.state.game_active:
            return
        if self.state.current_player != self.human_faction:
            return
        self._do_end_turn()

    def _do_end_turn(self):
        self.state.end_turn()
        self.board.render(self.state)
        self.hud.show_game(self.state, self.human_faction)
        if self.state.current_player == self.bot.faction and self.state.game_active:
            invoke(self.make_bot_move, delay=1.0)

    # ------------------------------------------------------------------
    # Bot
    # ------------------------------------------------------------------
    def make_bot_move(self):
        if not self.state.game_active:
            return
        if self.state.current_player != self.bot.faction:
            return

        action = self.bot.choose_action(self.state)
        if action is None:
            self._do_end_turn()
            return

        action_type, unit, row, col = action
        if action_type == 'attack':
            self._do_attack(unit, row, col)
        else:
            self._do_move(unit, row, col)

        if self.state.game_active and self.state.current_player == self.bot.faction:
            invoke(self.make_bot_move, delay=0.7)

    # ------------------------------------------------------------------
    # Controles
    # ------------------------------------------------------------------
    def resign(self):
        if not self.state.game_active:
            return
        winner = 'CHAOS' if self.human_faction == 'IMPERIAL' else 'IMPERIAL'
        self.game_over(winner)

    def new_game(self):
        self.board.clear()
        self.state.reset()
        self.state.game_active = False
        self.hud.show_start_screen(self.start_game)

    def game_over(self, winner):
        self.state.game_active = False
        self.hud.show_game_over(winner)