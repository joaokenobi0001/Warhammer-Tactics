"""HUD 3D — info, status, botões, start screen e construtor de equipe."""

from ursina import (
    Entity, Text, Button, camera, color, destroy, window, application,
)

from config import (
    BG_PANEL,
    IMPERIAL_COLOR as _IMP_HEX,
    CHAOS_COLOR    as _CHAOS_HEX,
    FG_ACCENT,
    UNIT_TYPES, TEAM_SIZE,
)
from ui_board import hx

IMPERIAL_COLOR = hx(_IMP_HEX)
CHAOS_COLOR    = hx(_CHAOS_HEX)
STATUS_COLOR   = hx(FG_ACCENT)


class HUD3D:
    def __init__(self, callbacks):
        self.callbacks = callbacks
        self._start_buttons = []
        self._game_buttons = []

        # Construtor de equipe
        self._tb_roster_btns = []
        self._tb_slot_displays = []
        self._tb_confirm_btn = None
        self._tb_clear_btn = None
        self._tb_cancel_btn = None
        self._tb_selection = []
        self._tb_on_confirm = None

        self._build()

    # ------------------------------------------------------------------
    # Layout fixo
    # ------------------------------------------------------------------
    def _build(self):
        left_x = -window.aspect_ratio / 2 + 0.02
        top_y = 0.45

        Entity(
            parent=camera.ui, model='quad',
            color=color.rgba32(15, 25, 45, 220),
            position=(left_x, top_y),
            scale=(0.32, 0.52),
            origin=(-0.5, 0.5),
        )
        self.info_text = Text(
            text='', parent=camera.ui,
            position=(left_x + 0.02, top_y - 0.02),
            scale=1.05, origin=(-0.5, 0.5),
        )
        self.status_text = Text(
            text='', parent=camera.ui,
            position=(left_x + 0.02, top_y - 0.55),
            scale=1.1, origin=(-0.5, 0.5),
            color=STATUS_COLOR,
        )

        right_x = window.aspect_ratio / 2 - 0.17
        bw, bh = 0.28, 0.06

        self._game_buttons = [
            Button(text='Finalizar Turno', parent=camera.ui,
                   position=(right_x, 0.42), scale=(bw, bh),
                   color=hx('#457b9d'), on_click=self.callbacks['end_turn']),
            Button(text='Desistir', parent=camera.ui,
                   position=(right_x, 0.34), scale=(bw, bh),
                   color=IMPERIAL_COLOR, on_click=self.callbacks['resign']),
            Button(text='Novo Jogo', parent=camera.ui,
                   position=(right_x, 0.26), scale=(bw, bh),
                   color=hx('#2a9d8f'), on_click=self.callbacks['new_game']),
            Button(text='Sair', parent=camera.ui,
                   position=(right_x, 0.18), scale=(bw, bh),
                   color=hx('#6d6875'), on_click=application.quit),
        ]
        self._set_game_buttons_visible(False)

    def _set_game_buttons_visible(self, visible):
        for btn in self._game_buttons:
            btn.visible = visible

    # ------------------------------------------------------------------
    # Tela inicial
    # ------------------------------------------------------------------
    def show_start_screen(self, on_faction_selected):
        self.hide_start_screen()
        self.hide_team_builder()
        self._set_game_buttons_visible(False)

        # Adiciona a imagem do logo
        self.logo_image = Entity(
            parent=camera.ui,
            model='quad',
            texture='warhammer_logo.png',
            position=(0, 0.3),            
            scale=(0.8, 0.3)              
        )

        self.status_text.text = 'Clique em IMPERIUM ou CAOS para começar'

        # Note que 'on_faction_selected' é passado como parâmetro na linha 'def' lá em cima
        imp = Button(
            text='IMPERIUM', parent=camera.ui,
            position=(-0.15, -0.25), scale=(0.25, 0.09),
            color=IMPERIAL_COLOR,
            on_click=lambda: on_faction_selected('IMPERIAL'),
        )
        chaos = Button(
            text='FORÇAS DO CAOS', parent=camera.ui,
            position=(0.15, -0.25), scale=(0.25, 0.09),
            color=CHAOS_COLOR,
            on_click=lambda: on_faction_selected('CHAOS'),
        )
        
        self._start_buttons = [imp, chaos, self.logo_image]

    def hide_start_screen(self):
        if hasattr(self, '_start_buttons'):
            for b in self._start_buttons:
                destroy(b)
            self._start_buttons = []    
    # ------------------------------------------------------------------
    # Construtor de equipe
    # ------------------------------------------------------------------
    def show_team_builder(self, roster, faction, on_confirm, on_cancel):
        self.hide_start_screen()
        self.hide_team_builder()
        self._set_game_buttons_visible(False)

        self._tb_selection = []
        self._tb_on_confirm = on_confirm

        faction_label = 'IMPERIUM' if faction == 'IMPERIAL' else 'FORÇAS DO CAOS'
        self.info_text.text = (
            f'MONTE SUA EQUIPE\n({faction_label})\n\n'
            f'Escolha {TEAM_SIZE} unidades'
        )
        self.status_text.text = f'0/{TEAM_SIZE} selecionadas'

        # Roster à esquerda
        left_x = -window.aspect_ratio / 2 + 0.22
        for i, unit_type in enumerate(roster):
            info = UNIT_TYPES[unit_type]
            btn = Button(
                text=(f"{info['symbol']} {info['name']}\n"
                      f"HP{info['health']} ATK{info['attack']} "
                      f"RNG{info['range']} MOV{info['move']}"),
                parent=camera.ui,
                position=(left_x, 0.30 - i * 0.18),
                scale=(0.40, 0.14),
                color=color.azure,
                text_size=0.7,
                on_click=lambda t=unit_type: self._tb_add(t),
            )
            self._tb_roster_btns.append(btn)

        # Slots no centro
        for i in range(TEAM_SIZE):
            txt = Text(
                text=f'[{i+1}] vazio',
                parent=camera.ui,
                position=(0.05, 0.30 - i * 0.09),
                scale=1.15, origin=(-0.5, 0.5),
            )
            self._tb_slot_displays.append(txt)

        # Botões de ação
        self._tb_confirm_btn = Button(
            text='INICIAR BATALHA', parent=camera.ui,
            position=(0.30, -0.42), scale=(0.30, 0.10),
            color=color.lime, disabled=True,
            on_click=self._tb_confirm,
        )
        self._tb_clear_btn = Button(
            text='Limpar', parent=camera.ui,
            position=(0.10, -0.42), scale=(0.15, 0.08),
            color=color.orange, on_click=self._tb_clear,
        )
        self._tb_cancel_btn = Button(
            text='Voltar', parent=camera.ui,
            position=(-0.10, -0.42), scale=(0.15, 0.08),
            color=color.gray, on_click=on_cancel,
        )

    def _tb_add(self, unit_type):
        if len(self._tb_selection) >= TEAM_SIZE:
            return
        self._tb_selection.append(unit_type)
        self._tb_refresh()

    def _tb_refresh(self):
        for i in range(TEAM_SIZE):
            if i < len(self._tb_selection):
                info = UNIT_TYPES[self._tb_selection[i]]
                self._tb_slot_displays[i].text = f"[{i+1}] {info['symbol']} {info['name']}"
            else:
                self._tb_slot_displays[i].text = f"[{i+1}] vazio"
        n = len(self._tb_selection)
        self.status_text.text = f'{n}/{TEAM_SIZE} selecionadas'
        if self._tb_confirm_btn:
            self._tb_confirm_btn.disabled = (n < TEAM_SIZE)

    def _tb_clear(self):
        self._tb_selection = []
        self._tb_refresh()

    def _tb_confirm(self):
        if len(self._tb_selection) < TEAM_SIZE:
            return
        self._tb_on_confirm(list(self._tb_selection))

    def hide_team_builder(self):
        for attr in ('_tb_roster_btns', '_tb_slot_displays'):
            for item in getattr(self, attr, []) or []:
                destroy(item)
            setattr(self, attr, [])

        for attr in ('_tb_confirm_btn', '_tb_clear_btn', '_tb_cancel_btn'):
            val = getattr(self, attr, None)
            if val:
                destroy(val)
            setattr(self, attr, None)

        self._tb_selection = []

    # ------------------------------------------------------------------
    # Gameplay
    # ------------------------------------------------------------------
    def show_game(self, state, human_faction):
        self._set_game_buttons_visible(True)

        is_imp = state.current_player == 'IMPERIAL'
        faction_name = 'IMPERIUM' if is_imp else 'FORÇAS DO CAOS'

        lines = [
            f'Facção: {faction_name}',
            f'Turno: {state.turn_count}',
            '',
            f'IMPERIUM: {len(state.alive_units("IMPERIAL"))}/6',
            f'CAOS:     {len(state.alive_units("CHAOS"))}/6',
        ]
        if state.selected_unit:
            u = state.selected_unit
            lines += [
                '',
                f'{u["symbol"]} {u["name"]}',
                f'HP: {u["health"]}/{u["max_health"]}',
                f'ATK: {u["attack"]}  ALC: {u["range"]}',
                f'MOV: {u["move"]}',
            ]
        self.info_text.text = '\n'.join(lines)

        if state.current_player == human_faction:
            self.status_text.text = 'Sua vez! Clique numa unidade.'
        else:
            self.status_text.text = 'Vez do oponente...'

    def show_game_over(self, winner):
        self._set_game_buttons_visible(True)
        if winner == 'IMPERIAL':
            self.info_text.text = 'VITÓRIA DO IMPERIUM!\n\nPelo Imperador!'
        else:
            self.info_text.text = 'VITÓRIA DO CAOS!\n\nPelo Caos!'
        self.status_text.text = 'Clique em Novo Jogo para reiniciar.'