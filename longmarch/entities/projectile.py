"""Projectile entities for combat."""

from pathlib import Path
import pygame
from .base import Entity
from ..constants import SCREEN_WIDTH, SCREEN_HEIGHT
from ..utils.assets import load_image

_BULLET_CACHE: dict[tuple[tuple[int, int], int], pygame.Surface] = {}


def _load_bullet_image(size: tuple[int, int], facing: int) -> pygame.Surface | None:
    key = (size, 1 if facing >= 0 else -1)
    if key in _BULLET_CACHE:
        return _BULLET_CACHE[key]
    path = Path(__file__).resolve().parents[1] / "assets" / "sprites" / "bullet.png"
    base = load_image(path)
    if not base:
        return None
    rotated = pygame.transform.rotate(base, 90)
    scaled = pygame.transform.smoothscale(rotated, size)
    if facing < 0:
        scaled = pygame.transform.flip(scaled, True, False)
    _BULLET_CACHE[key] = scaled
    return scaled


class Bullet(Entity):
    """Simple projectile moving in a straight line."""

    def __init__(self, rect, vx: float, facing: int, lifetime: float = 1.5) -> None:
        super().__init__(rect, (240, 220, 80), "")
        self.vx = vx
        self.lifetime = lifetime
        self.image = _load_bullet_image((24, 8), facing)

    def update(self, dt: float) -> None:
        self.rect.x += int(self.vx * dt)
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.active = False
            return
        if self.rect.right < 0 or self.rect.left > SCREEN_WIDTH:
            self.active = False
        if self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT:
            self.active = False
