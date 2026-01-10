"""Pickup entities for health and supplies."""

from pathlib import Path
from .base import Entity
from ..constants import COLOR_PICKUP
from ..utils.assets import load_image


class MedkitPickup(Entity):
    """Restores player HP on contact."""

    def __init__(self, rect, amount: int) -> None:
        super().__init__(rect, COLOR_PICKUP, "HP")
        self.amount = amount
        self.image = None
        self._load_sprite()

    def _load_sprite(self) -> None:
        path = Path(__file__).resolve().parents[1] / "assets" / "sprites" / "Cherry Marble.png"
        self.image = load_image(path, self.rect.size)


class SupplyPickup(Entity):
    """Adds supply count on contact."""

    def __init__(self, rect, amount: int) -> None:
        super().__init__(rect, COLOR_PICKUP, "SP")
        self.amount = amount
        self.image = None
        self._load_sprite()

    def _load_sprite(self) -> None:
        path = Path(__file__).resolve().parents[1] / "assets" / "sprites" / "AK-12.png"
        self.image = load_image(path, self.rect.size)
