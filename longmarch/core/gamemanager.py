"""Singleton game manager that orchestrates the game."""

import pygame
from typing import Optional
from ..constants import SCREEN_WIDTH, SCREEN_HEIGHT
from ..config.difficulty import DifficultyConfig
from ..config.level_config import LevelConfig
from ..core.event_bus import EventBus
from ..core.state_machine import GameStateMachine
from ..core.scene_loader import load_level, Level
from ..ui.menus import MenuState, GameOverState, ResultState
from ..ui.hud import HUD


class GameManager:
    """Singleton manager for global game state and transitions."""

    _instance: Optional["GameManager"] = None

    @classmethod
    def instance(cls) -> "GameManager":
        if cls._instance is None:
            cls._instance = GameManager()
        return cls._instance

    def __init__(self) -> None:
        if GameManager._instance is not None:
            raise RuntimeError("GameManager is a singleton.")
        pygame.init()
        pygame.font.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Long March")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 18)
        self.font_title = pygame.font.SysFont("consolas", 32, bold=True)
        self.event_bus = EventBus()
        self.state_machine = GameStateMachine()
        self.running = True
        self.difficulty_configs = DifficultyConfig.load_all()
        self.level_configs = LevelConfig.load_all()
        self.difficulty = self.difficulty_configs.get("Normal")
        self.current_level_index = 0
        self.current_level: Optional[Level] = None
        self.hud = HUD(self.event_bus, self.font)
        self.event_bus.subscribe("player_died", self._on_player_died)
        self.change_state(MenuState(self))

    def change_state(self, state) -> None:
        self.state_machine.change_state(state)
        self.event_bus.emit("state_changed", state=state.__class__.__name__)

    def set_difficulty(self, name: str) -> None:
        self.difficulty = self.difficulty_configs.get(name, self.difficulty)

    def load_level(self, index: int) -> None:
        self.current_level_index = index
        config = self.level_configs[index]
        self.current_level = load_level(config, self.difficulty, self.event_bus, self.font)
        from ..game import PlayingState

        self.change_state(PlayingState(self))

    def restart_level(self) -> None:
        self.load_level(self.current_level_index)

    def back_to_menu(self) -> None:
        self.change_state(MenuState(self))

    def _on_player_died(self) -> None:
        self.change_state(GameOverState(self))

    def finish_game(self, result_text: str) -> None:
        self.change_state(ResultState(self, result_text))

    def tick(self) -> float:
        return self.clock.tick(60) / 1000.0