"""Base entity for all in-game objects."""

from typing import Tuple


class Entity:
    """Lightweight entity with rect and render helpers."""

    def __init__(self, rect, color: Tuple[int, int, int], label: str) -> None:
        self.rect = rect
        self.color = color
        self.label = label
        self.active = True

    def update(self, dt: float) -> None:
        pass

    def draw(self, screen, font) -> None:
        import pygame

        image = getattr(self, "image", None)
        if image:
            screen.blit(image, self.rect.topleft)
            return
        pygame.draw.rect(screen, self.color, self.rect)
        if self.label:
            text = font.render(self.label, True, (0, 0, 0))
            screen.blit(text, (self.rect.x + 4, self.rect.y + 2))
