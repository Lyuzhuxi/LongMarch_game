"""Polyline ground surface for Level3."""

from typing import Iterable, List, Tuple
import pygame


class GroundSurface:
    """Provides ground height from polyline segments."""

    def __init__(self, polylines: List[List[Tuple[float, float]]]) -> None:
        self.polylines = polylines

    def get_ground_y(self, x_pos: float) -> float | None:
        for polyline in self.polylines:
            if len(polyline) < 2:
                continue
            for idx in range(len(polyline) - 1):
                x1, y1 = polyline[idx]
                x2, y2 = polyline[idx + 1]
                if x1 == x2:
                    continue
                min_x = x1 if x1 < x2 else x2
                max_x = x2 if x1 < x2 else x1
                if x_pos < min_x or x_pos > max_x:
                    continue
                t = (x_pos - x1) / (x2 - x1)
                return y1 + t * (y2 - y1)
        return None

    def debug_draw(self, screen, font=None) -> None:
        for polyline in self.polylines:
            if len(polyline) < 2:
                continue
            pygame.draw.lines(screen, (220, 220, 80), False, polyline, 2)
            for idx, point in enumerate(polyline):
                x_pos, y_pos = int(point[0]), int(point[1])
                pygame.draw.circle(screen, (240, 240, 240), (x_pos, y_pos), 4)
                if font:
                    label = font.render(str(idx), True, (20, 20, 20))
                    screen.blit(label, (x_pos + 6, y_pos - 6))
