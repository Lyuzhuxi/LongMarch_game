"""Factory for creating entities from config."""

import pygame
from .enemy import PatrolEnemy, WanderEnemy
from .pickups import MedkitPickup, SupplyPickup
from .hazards import SwampZone, PitTrap
from .exit import ExitTrigger


class EntityFactory:
    """Creates entities based on a type string."""

    @staticmethod
    def create(entity_type: str, difficulty, **kwargs):
        rect = pygame.Rect(kwargs.get("x"), kwargs.get("y"), kwargs.get("w"), kwargs.get("h"))
        if entity_type == "enemy":
            patrol = kwargs.get("patrol", [rect.x - 60, rect.x + 60])
            base_speed = 80.0 * difficulty.enemySpeedMul
            return PatrolEnemy(rect, patrol_min=patrol[0], patrol_max=patrol[1], speed=base_speed)
        if entity_type == "wander":
            area = kwargs.get("patrol_area", [rect.x - 60, rect.y - 40, 120, 80])
            patrol_area = pygame.Rect(*area)
            base_speed = 70.0 * difficulty.enemySpeedMul
            return WanderEnemy(rect, patrol_area=patrol_area, speed=base_speed)
        if entity_type == "medkit":
            return MedkitPickup(rect, amount=kwargs.get("amount", 20))
        if entity_type == "supply":
            return SupplyPickup(rect, amount=kwargs.get("amount", 1))
        if entity_type == "swamp":
            return SwampZone(rect)
        if entity_type == "pit":
            return PitTrap(rect, damage=difficulty.pitDamage)
        if entity_type == "exit":
            return ExitTrigger(rect)
        raise ValueError(f"Unknown entity type: {entity_type}")
