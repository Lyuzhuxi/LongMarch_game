"""Simple physics helpers for platform collisions."""

from ..constants import GRAVITY


class PhysicsSystem:
    """Applies gravity and resolves platform collisions."""

    def apply(self, player, platforms, dt: float) -> None:
        player.vel_y += GRAVITY * dt
        player.rect.x += int(player.vel_x * dt)
        for plat in platforms:
            if player.rect.colliderect(plat):
                if player.vel_x > 0:
                    player.rect.right = plat.left
                elif player.vel_x < 0:
                    player.rect.left = plat.right
        player.rect.y += int(player.vel_y * dt)
        player.on_ground = False
        for plat in platforms:
            if player.rect.colliderect(plat):
                if player.vel_y > 0:
                    player.rect.bottom = plat.top
                    player.vel_y = 0
                    player.on_ground = True
                    player.jump_count = 0
                elif player.vel_y < 0:
                    player.rect.top = plat.bottom
                    player.vel_y = 0
