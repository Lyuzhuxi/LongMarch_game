"""Hazard entities for level mechanics."""

from .base import Entity
from ..constants import COLOR_SWAMP, COLOR_PIT, COLOR_RIVER
from ..utils.timer import Cooldown


class SwampZone(Entity):
    """Slows player while inside the zone."""

    def __init__(self, rect) -> None:
        super().__init__(rect, COLOR_SWAMP, "SW")


class PitTrap(Entity):
    """Damages player on contact with a small cooldown."""

    def __init__(self, rect, damage: int, cooldown: float = 0.5) -> None:
        super().__init__(rect, COLOR_PIT, "PT")
        self.damage = damage
        self.cooldown = Cooldown(cooldown)

    def update(self, dt: float) -> None:
        self.cooldown.update(dt)


class RiverZone(Entity):
    """Instant-fail hazard zone for the river."""

    def __init__(self, rect) -> None:
        super().__init__(rect, COLOR_RIVER, "RV")
