"""Player entity with movement and stats."""

from typing import Tuple
from pathlib import Path
import pygame
from .base import Entity
from ..constants import (
    COLOR_PLAYER,
    PLAYER_SPEED,
    PLAYER_JUMP,
    PLAYER_INVULN,
    TOPDOWN_Y_SPEED_MUL,
    TOPDOWN_Z_GRAVITY,
    TOPDOWN_JUMP_VEL,
    TOPDOWN_MAX_JUMPS,
)
from ..utils.timer import Cooldown
from ..utils.assets import load_image


class Player(Entity):
    """Player-controlled entity with HP and Supply."""

    def __init__(self, rect, max_hp: int, event_bus) -> None:
        super().__init__(rect, COLOR_PLAYER, "P")
        self.max_hp = max_hp
        self.hp = max_hp
        self.supply = 0
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.on_ground = False
        self.move_x = 0.0
        self.move_y = 0.0
        self.z = 0.0
        self.vz = 0.0
        self.max_jumps = TOPDOWN_MAX_JUMPS
        self.jump_count = 0
        self._jump_was_down = False
        self.event_bus = event_bus
        self.invuln = Cooldown(PLAYER_INVULN)
        self._dead_emitted = False
        self.image = None
        self.image_left = None
        self.image_right = None
        self.facing = 1
        self._load_sprite()

    def _load_sprite(self) -> None:
        path = Path(__file__).resolve().parents[1] / "assets" / "sprites" / "Soldier.png"
        sprite = load_image(path, self.rect.size)
        if sprite:
            self.image_right = sprite
            self.image_left = pygame.transform.flip(sprite, True, False)
            self.image = self.image_right

    def reset_stats(self) -> None:
        self.hp = self.max_hp
        self.supply = 0
        self._dead_emitted = False
        self.event_bus.emit("hp_changed", value=self.hp, max_value=self.max_hp)
        self.event_bus.emit("supply_changed", value=self.supply)

    def reset_motion(self) -> None:
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.move_x = 0.0
        self.move_y = 0.0
        self.z = 0.0
        self.vz = 0.0
        self.jump_count = 0
        self.on_ground = False
        self._jump_was_down = False

    def handle_input(self, keys, slow_factor: float) -> None:
        self.vel_x = 0.0
        speed = PLAYER_SPEED * slow_factor
        if keys[0]:
            self.vel_x -= speed
            self.facing = -1
        if keys[1]:
            self.vel_x += speed
            self.facing = 1
        jump_pressed = keys[2] and not self._jump_was_down
        if jump_pressed and (self.on_ground or self.jump_count < self.max_jumps):
            self.vel_y = -PLAYER_JUMP
            self.on_ground = False
            self.jump_count += 1
        self._jump_was_down = keys[2]

    def handle_topdown_input(self, keys) -> None:
        self.move_x = 0.0
        self.move_y = 0.0
        if keys["left"]:
            self.move_x -= PLAYER_SPEED
            self.facing = -1
        if keys["right"]:
            self.move_x += PLAYER_SPEED
            self.facing = 1
        if keys["up"]:
            self.move_y -= PLAYER_SPEED * TOPDOWN_Y_SPEED_MUL
        if keys["down"]:
            self.move_y += PLAYER_SPEED * TOPDOWN_Y_SPEED_MUL
        jump_pressed = keys["jump"] and not self._jump_was_down
        if jump_pressed and self.jump_count < self.max_jumps:
            self.vz = TOPDOWN_JUMP_VEL
            self.jump_count += 1
        self._jump_was_down = keys["jump"]

    def update_topdown(self, dt: float, screen_width: int, screen_height: int) -> None:
        self.rect.x += int(self.move_x * dt)
        self.rect.y += int(self.move_y * dt)
        self.rect.x = max(0, min(screen_width - self.rect.width, self.rect.x))
        self.rect.y = max(0, min(screen_height - self.rect.height, self.rect.y))
        self.vz -= TOPDOWN_Z_GRAVITY * dt
        self.z += self.vz * dt
        if self.z <= 0.0:
            self.z = 0.0
            self.vz = 0.0
            self.jump_count = 0

    def apply_damage(self, amount: int) -> None:
        if not self.invuln.ready():
            return
        self.invuln.trigger()
        self._apply_damage(amount)

    def apply_true_damage(self, amount: int) -> None:
        self._apply_damage(amount)

    def _apply_damage(self, amount: int) -> None:
        self.hp = max(0, self.hp - amount)
        self.event_bus.emit("hp_changed", value=self.hp, max_value=self.max_hp)
        if self.hp <= 0 and not self._dead_emitted:
            self._dead_emitted = True
            self.event_bus.emit("player_died")

    def add_hp(self, amount: int) -> None:
        self.hp = min(self.max_hp, self.hp + amount)
        self.event_bus.emit("hp_changed", value=self.hp, max_value=self.max_hp)

    def add_supply(self, amount: int) -> None:
        self.supply += amount
        self.event_bus.emit("supply_changed", value=self.supply)

    def update(self, dt: float) -> None:
        self.invuln.update(dt)
        self._update_facing()

    def _update_facing(self) -> None:
        if self.facing < 0 and self.image_left:
            self.image = self.image_left
        elif self.facing > 0 and self.image_right:
            self.image = self.image_right

    def draw(self, screen, font) -> None:
        if self.image:
            screen.blit(self.image, self.rect.topleft)
            return
        super().draw(screen, font)
