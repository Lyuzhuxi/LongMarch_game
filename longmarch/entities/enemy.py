"""Enemy entities."""

import random
from pathlib import Path
import pygame
from .base import Entity
from ..constants import COLOR_ENEMY
from ..utils.assets import load_tilesheet

_ENEMY_SPRITE_PATH = Path(__file__).resolve().parents[1] / "assets" / "sprites" / "DeathSoldierTilesheet.png"


def _load_enemy_frames(size):
    frames = load_tilesheet(_ENEMY_SPRITE_PATH, size=size)
    if not frames:
        return [], []
    flipped = [pygame.transform.flip(frame, True, False) for frame in frames]
    return frames, flipped


class PatrolEnemy(Entity):
    """Enemy that patrols between two x positions."""

    def __init__(self, rect, patrol_min: int, patrol_max: int, speed: float) -> None:
        super().__init__(rect, COLOR_ENEMY, "E")
        self.patrol_min = patrol_min
        self.patrol_max = patrol_max
        self.speed = speed
        self.direction = 1
        self.anim_frames_right, self.anim_frames_left = _load_enemy_frames(rect.size)
        self.anim_fps = 8.0
        self.anim_time = 0.0
        self.frame_index = 0
        self.image = self.anim_frames_right[0] if self.anim_frames_right else None
        self.facing = 1

    def update(self, dt: float) -> None:
        self.rect.x += int(self.direction * self.speed * dt)
        if self.rect.left <= self.patrol_min:
            self.rect.left = self.patrol_min
            self.direction = 1
        elif self.rect.right >= self.patrol_max:
            self.rect.right = self.patrol_max
            self.direction = -1
        self.facing = 1 if self.direction >= 0 else -1
        self._update_animation(dt, moving=True)

    def _update_animation(self, dt: float, moving: bool) -> None:
        frames = self.anim_frames_left if self.facing < 0 else self.anim_frames_right
        if not frames:
            return
        if moving:
            frame_time = 1.0 / self.anim_fps
            self.anim_time += dt
            while self.anim_time >= frame_time:
                self.anim_time -= frame_time
                self.frame_index = (self.frame_index + 1) % len(frames)
        else:
            self.anim_time = 0.0
            self.frame_index = 0
        self.image = frames[self.frame_index]


class PathEnemy(Entity):
    """Enemy that patrols along a list of points."""

    def __init__(self, rect, patrol_points, speed: float) -> None:
        super().__init__(rect, COLOR_ENEMY, "E")
        if not patrol_points:
            patrol_points = [{"x": rect.centerx, "y": rect.centery}]
        self.patrol_points = [(p["x"], p["y"]) for p in patrol_points]
        self.speed = speed
        self._pos_x = float(rect.centerx)
        self._pos_y = float(rect.centery)
        self._index = 0
        self._target = self.patrol_points[0]
        self.anim_frames_right, self.anim_frames_left = _load_enemy_frames(rect.size)
        self.anim_fps = 8.0
        self.anim_time = 0.0
        self.frame_index = 0
        self.image = self.anim_frames_right[0] if self.anim_frames_right else None
        self.facing = 1

    def update(self, dt: float) -> None:
        dx = self._target[0] - self._pos_x
        dy = self._target[1] - self._pos_y
        dist_sq = dx * dx + dy * dy
        if dist_sq <= 36.0:
            self._index = (self._index + 1) % len(self.patrol_points)
            self._target = self.patrol_points[self._index]
            self._update_animation(dt, moving=False)
            return
        dist = dist_sq ** 0.5
        if dist > 0.0:
            self._pos_x += (dx / dist) * self.speed * dt
            self._pos_y += (dy / dist) * self.speed * dt
        self.rect.centerx = int(self._pos_x)
        self.rect.centery = int(self._pos_y)
        if abs(dx) > 0.5:
            self.facing = 1 if dx > 0 else -1
        self._update_animation(dt, moving=True)

    def _update_animation(self, dt: float, moving: bool) -> None:
        frames = self.anim_frames_left if self.facing < 0 else self.anim_frames_right
        if not frames:
            return
        if moving:
            frame_time = 1.0 / self.anim_fps
            self.anim_time += dt
            while self.anim_time >= frame_time:
                self.anim_time -= frame_time
                self.frame_index = (self.frame_index + 1) % len(frames)
        else:
            self.anim_time = 0.0
            self.frame_index = 0
        self.image = frames[self.frame_index]


class WanderEnemy(Entity):
    """Enemy that wanders within a rectangular patrol area."""

    def __init__(self, rect, patrol_area, speed: float) -> None:
        super().__init__(rect, COLOR_ENEMY, "E")
        self.patrol_area = patrol_area
        self.speed = speed
        self._pos_x = float(rect.centerx)
        self._pos_y = float(rect.centery)
        self._target = self._pick_target()
        self.anim_frames_right, self.anim_frames_left = _load_enemy_frames(rect.size)
        self.anim_fps = 8.0
        self.anim_time = 0.0
        self.frame_index = 0
        self.image = self.anim_frames_right[0] if self.anim_frames_right else None
        self.facing = 1

    def _pick_target(self):
        x = random.randint(self.patrol_area.left, self.patrol_area.right)
        y = random.randint(self.patrol_area.top, self.patrol_area.bottom)
        return (x, y)

    def update(self, dt: float) -> None:
        dx = self._target[0] - self._pos_x
        dy = self._target[1] - self._pos_y
        dist_sq = dx * dx + dy * dy
        if dist_sq < 16:
            self._target = self._pick_target()
            self._update_animation(dt, moving=False)
            return
        dist = dist_sq ** 0.5
        if dist > 0:
            self._pos_x += (dx / dist) * self.speed * dt
            self._pos_y += (dy / dist) * self.speed * dt
        self.rect.centerx = int(self._pos_x)
        self.rect.centery = int(self._pos_y)
        if abs(dx) > 0.5:
            self.facing = 1 if dx > 0 else -1
        self._update_animation(dt, moving=True)

    def _update_animation(self, dt: float, moving: bool) -> None:
        frames = self.anim_frames_left if self.facing < 0 else self.anim_frames_right
        if not frames:
            return
        if moving:
            frame_time = 1.0 / self.anim_fps
            self.anim_time += dt
            while self.anim_time >= frame_time:
                self.anim_time -= frame_time
                self.frame_index = (self.frame_index + 1) % len(frames)
        else:
            self.anim_time = 0.0
            self.frame_index = 0
        self.image = frames[self.frame_index]
