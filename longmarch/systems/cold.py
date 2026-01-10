"""Cold damage system for Level2."""


class ColdSystem:
    """Applies cold damage per second to the player."""

    def __init__(self, damage_per_sec: float) -> None:
        self.damage_per_sec = damage_per_sec
        self._accum = 0.0

    def update(self, player, dt: float) -> None:
        if player.hp <= 0:
            return
        self._accum += self.damage_per_sec * dt
        if self._accum >= 1.0:
            damage = int(self._accum)
            self._accum -= damage
            player.apply_true_damage(damage)
