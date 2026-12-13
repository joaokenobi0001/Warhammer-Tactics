"IA simples do bot."

import random


class BotAI:
    def __init__(self, faction):
        self.faction = faction

    def choose_action(self, state):
        """Retorna ('attack'|'move', unidade, row, col) ou None."""
        units = [
            u for u in state.alive_units(self.faction)
            if not u["has_moved"] or not u["has_attacked"]
        ]
        if not units:
            return None

        random.shuffle(units)
        for unit in units:
            if not unit["has_attacked"]:
                attacks = state.calculate_attacks(unit)
                if attacks:
                    r, c, _ = random.choice(attacks)
                    return ("attack", unit, r, c)
            if not unit["has_moved"]:
                moves = state.calculate_moves(unit)
                if moves:
                    r, c, _ = random.choice(moves)
                    return ("move", unit, r, c)
        return None