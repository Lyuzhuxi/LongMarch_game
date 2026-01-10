"""Menu and overlay states."""

import pygame
from ..constants import COLOR_BG, COLOR_TEXT, COLOR_ACCENT
from ..core.state_machine import IState


class MenuState(IState):
    """Main menu state with difficulty selection."""

    def __init__(self, manager) -> None:
        self.manager = manager
        self.options = ["Easy", "Normal", "Hard"]
        self.index = 1

    def enter(self) -> None:
        pass

    def exit(self) -> None:
        pass

    def handle_event(self, event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.index = (self.index - 1) % len(self.options)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.index = (self.index + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                choice = self.options[self.index]
                self.manager.set_difficulty(choice)
                self.manager.load_level(0)
        elif event.type == pygame.QUIT:
            self.manager.running = False

    def update(self, dt: float) -> None:
        pass

    def draw(self, screen) -> None:
        screen.fill(COLOR_BG)
        title = self.manager.font_title.render("Long March", True, COLOR_TEXT)
        screen.blit(title, (screen.get_width() // 2 - title.get_width() // 2, 80))
        y = 180
        for i, option in enumerate(self.options):
            color = COLOR_ACCENT if i == self.index else COLOR_TEXT
            text = self.manager.font.render(option, True, color)
            screen.blit(text, (screen.get_width() // 2 - text.get_width() // 2, y))
            y += 40
        hint = self.manager.font.render("Enter: Start", True, COLOR_TEXT)
        screen.blit(hint, (screen.get_width() // 2 - hint.get_width() // 2, 340))


class PausedState(IState):
    """Paused overlay state."""

    def __init__(self, manager, playing_state) -> None:
        self.manager = manager
        self.playing_state = playing_state

    def enter(self) -> None:
        pass

    def exit(self) -> None:
        pass

    def handle_event(self, event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.manager.change_state(self.playing_state)
        elif event.type == pygame.QUIT:
            self.manager.running = False

    def update(self, dt: float) -> None:
        pass

    def draw(self, screen) -> None:
        self.playing_state.draw(screen)
        overlay = self.manager.font_title.render("Paused", True, COLOR_ACCENT)
        screen.blit(overlay, (screen.get_width() // 2 - overlay.get_width() // 2, 180))
        hint = self.manager.font.render("ESC: Resume", True, COLOR_TEXT)
        screen.blit(hint, (screen.get_width() // 2 - hint.get_width() // 2, 240))


class GameOverState(IState):
    """Game over prompt state."""

    def __init__(self, manager) -> None:
        self.manager = manager

    def enter(self) -> None:
        pass

    def exit(self) -> None:
        pass

    def handle_event(self, event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                self.manager.restart_level()
            elif event.key == pygame.K_m:
                self.manager.back_to_menu()
        elif event.type == pygame.QUIT:
            self.manager.running = False

    def update(self, dt: float) -> None:
        pass

    def draw(self, screen) -> None:
        screen.fill(COLOR_BG)
        title = self.manager.font_title.render("Game Over", True, COLOR_ACCENT)
        screen.blit(title, (screen.get_width() // 2 - title.get_width() // 2, 150))
        hint = self.manager.font.render("R: Retry  M: Menu", True, COLOR_TEXT)
        screen.blit(hint, (screen.get_width() // 2 - hint.get_width() // 2, 230))


class ResultState(IState):
    """Result screen shown after clearing all levels."""

    def __init__(self, manager, result_text: str) -> None:
        self.manager = manager
        self.result_text = result_text

    def enter(self) -> None:
        pass

    def exit(self) -> None:
        pass

    def handle_event(self, event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            self.manager.back_to_menu()
        elif event.type == pygame.QUIT:
            self.manager.running = False

    def update(self, dt: float) -> None:
        pass

    def draw(self, screen) -> None:
        screen.fill(COLOR_BG)
        title = self.manager.font_title.render("Victory!", True, COLOR_ACCENT)
        screen.blit(title, (screen.get_width() // 2 - title.get_width() // 2, 140))
        summary = self.manager.font.render(self.result_text, True, COLOR_TEXT)
        screen.blit(summary, (screen.get_width() // 2 - summary.get_width() // 2, 210))
        hint = self.manager.font.render("Enter: Menu", True, COLOR_TEXT)
        screen.blit(hint, (screen.get_width() // 2 - hint.get_width() // 2, 260))