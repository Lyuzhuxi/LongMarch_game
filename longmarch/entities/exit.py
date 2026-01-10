"""Exit trigger entity."""

from pathlib import Path
from .base import Entity
from ..constants import COLOR_EXIT
from ..utils.assets import load_image


class ExitTrigger(Entity):
    """Marks the end of a level when touched."""

    def __init__(self, rect) -> None:
        super().__init__(rect, COLOR_EXIT, "EX")
        self.image = None
        self._load_sprite()

    def _load_sprite(self) -> None:
        path = Path(__file__).resolve().parents[1] / "assets" / "sprites" / "flag.png"
        self.image = load_image(path, self.rect.size)
