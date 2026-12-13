"""Renderização 3D do tabuleiro (Ursina)."""

from ursina import Entity, Vec3, color, curve, invoke, destroy

from config import (
    BOARD_SIZE, TILE_THICKNESS, TILE_SIZE,
    LIGHT_COLOR, DARK_COLOR,
    MOVE_COLOR, ATTACK_COLOR, SELECT_COLOR,
    HEALTH_BAR_GREEN, HEALTH_BAR_YELLOW, HEALTH_BAR_RED, HEALTH_BAR_BG,
    IMPERIAL_COLOR as _IMP_HEX,
    CHAOS_COLOR    as _CHAOS_HEX,
)
from models import resolve_unit_model, resolve_tile_model


def hx(hex_str):
    """'#RRGGBB' -> cor Ursina."""
    h = hex_str.lstrip('#')
    return color.rgb32(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# Paleta Ursina derivada do config
TILE_LIGHT     = hx(LIGHT_COLOR)
TILE_DARK      = hx(DARK_COLOR)
TILE_MOVE      = hx(MOVE_COLOR)
TILE_ATTACK    = hx(ATTACK_COLOR)
TILE_SELECT    = hx(SELECT_COLOR)
IMPERIAL_COLOR = hx(_IMP_HEX)
CHAOS_COLOR    = hx(_CHAOS_HEX)
HEALTH_GREEN   = hx(HEALTH_BAR_GREEN)
HEALTH_YELLOW  = hx(HEALTH_BAR_YELLOW)
HEALTH_RED     = hx(HEALTH_BAR_RED)
HEALTH_BG      = hx(HEALTH_BAR_BG)


# ======================================================================
# Entidades 3D
# ======================================================================
class Tile(Entity):
    """Casa do tabuleiro — clicável, com modelo configurável."""

    def __init__(self, row, col, click_handler):
        self.row = row
        self.col = col
        self.base_color = TILE_LIGHT if (row + col) % 2 == 0 else TILE_DARK
        self.model_info = resolve_tile_model()

        super().__init__(
            model=self.model_info["model"],
            color=self.base_color,
            position=(
                col - (BOARD_SIZE - 1) / 2,
                0,
                row - (BOARD_SIZE - 1) / 2,
            ),
            scale=(TILE_SIZE, TILE_THICKNESS, TILE_SIZE),
            rotation_y=self.model_info["rotation_y"],
            collider='box',
            on_click=lambda: click_handler(row, col),
        )

    def set_tint(self, c):
        self.color = c

    def reset_tint(self):
        self.color = self.base_color


class UnitEntity(Entity):
    """Unidade: modelo 3D + barra de vida flutuante."""

    def __init__(self, unit, tile_x, tile_z):
        self.unit = unit

        # Tamanho base por tipo (multiplicado pela escala em models.py)
        size = 0.55
        if unit['type'] in ('DREADNOUGHT', 'CHAOS_LORD'):
            size = 0.70
        elif unit['type'] in ('TERMINATOR', 'CHAOS_SPAWN', 'STERNGUARD'):
            size = 0.60
        self.size = size

        info = resolve_unit_model(unit['type'])
        height = size * info["scale"]

        tile_top = TILE_THICKNESS / 2 + 0.05
        top_y = tile_top + height * (1 - info["y_offset"]) - height * 0.5

        base_color = IMPERIAL_COLOR if unit['faction'] == 'IMPERIAL' else CHAOS_COLOR
        color_to_use = base_color if info["tint"] else color.white

        super().__init__(
            model=info["model"],
            color=color_to_use,
            position=(tile_x, top_y, tile_z),
            scale=(height, height, height),
            rotation_y=info["rotation_y"],
        )
        self.base_y = self.y

        # Barra de vida (sempre cubo, filha da unidade)
        hb_local_y = 0.5 + 0.20 / height
        self.health_bg = Entity(
            parent=self, model='cube', color=HEALTH_BG,
            position=(0, hb_local_y, 0),
            scale=(1.25, 0.15 / height, 0.15 / height),
        )
        self.health_bar = Entity(
            parent=self, model='cube', color=HEALTH_GREEN,
            position=(0, hb_local_y, -0.02 / height),
            scale=(1.20, 0.15 / height, 0.15 / height),
        )
        self.update_health_bar()

    # --- barra de vida ---
    def update_health_bar(self):
        pct = self.unit['health'] / self.unit['max_health']
        if pct > 0.7:
            c = HEALTH_GREEN
        elif pct > 0.3:
            c = HEALTH_YELLOW
        else:
            c = HEALTH_RED
        self.health_bar.color = c
        self.health_bar.scale_x = 1.2 * pct
        self.health_bar.x = -0.6 * (1 - pct)

    # --- animações ---
    def move_to(self, x, z):
        self.animate_position(
            Vec3(x, self.base_y, z), duration=0.25, curve=curve.out_quad
        )

    def bounce(self):
        self.animate_y(self.base_y + 0.3, duration=0.12, curve=curve.out_quad)
        invoke(self._return_base, delay=0.15)

    def _return_base(self):
        self.animate_y(self.base_y, duration=0.15, curve=curve.out_quad)

    def hit_shake(self):
        ox = self.x
        self.animate_x(ox + 0.08, duration=0.05)
        self.animate_x(ox - 0.08, duration=0.08, delay=0.05)
        self.animate_x(ox,        duration=0.08, delay=0.13)

    def play_death(self, on_done):
        self.animate_scale(0, duration=0.35)
        self.animate_color(color.black, duration=0.35)
        invoke(on_done, delay=0.4)

    def destroy_all(self):
        destroy(self.health_bg)
        destroy(self.health_bar)
        destroy(self)


# ======================================================================
# Fachada consumida pelo app.py
# ======================================================================
class Board3DPanel:
    """Gerencia tiles + entidades de unidade."""

    def __init__(self, on_tile_click):
        self.on_tile_click = on_tile_click
        self.tiles = {}
        self.unit_entities = {}
        self._build()

    def _build(self):
        Entity(
            model='cube', color=color.rgb32(5, 10, 21),
            position=(0, -TILE_THICKNESS / 2 - 0.05, 0),
            scale=(BOARD_SIZE + 0.6, 0.15, BOARD_SIZE + 0.6),
        )
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                self.tiles[(row, col)] = Tile(row, col, self.on_tile_click)

    def clear(self):
        for ent in self.unit_entities.values():
            ent.destroy_all()
        self.unit_entities = {}
        for tile in self.tiles.values():
            tile.reset_tint()

    def sync_units(self, state):
        for ent in self.unit_entities.values():
            ent.destroy_all()
        self.unit_entities = {}
        for unit in state.units:
            if unit['health'] > 0:
                tile = self.tiles[(unit['row'], unit['col'])]
                self.unit_entities[id(unit)] = UnitEntity(unit, tile.x, tile.z)

    def render(self, state):
        for tile in self.tiles.values():
            tile.reset_tint()
        for row, col, mtype in state.available_moves:
            self.tiles[(row, col)].set_tint(
                TILE_MOVE if mtype == 'move' else TILE_ATTACK
            )
        if state.selected_unit:
            u = state.selected_unit
            self.tiles[(u['row'], u['col'])].set_tint(TILE_SELECT)

    def entity_for(self, unit):
        return self.unit_entities.get(id(unit))

    def animate_move(self, unit):
        ent = self.entity_for(unit)
        if ent:
            tile = self.tiles[(unit['row'], unit['col'])]
            ent.move_to(tile.x, tile.z)

    def animate_hit(self, target_unit, destroyed):
        ent = self.entity_for(target_unit)
        if not ent:
            return
        if destroyed:
            def cleanup(tid=id(target_unit)):
                gone = self.unit_entities.pop(tid, None)
                if gone:
                    gone.destroy_all()
            ent.play_death(cleanup)
        else:
            ent.update_health_bar()
            ent.hit_shake()

    def bounce(self, unit):
        ent = self.entity_for(unit)
        if ent:
            ent.bounce()