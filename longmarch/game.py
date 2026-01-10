"""Main game loop and Playing state."""

import pygame
from .constants import COLOR_BG
from .core.gamemanager import GameManager
from .core.state_machine import IState
from .ui.menus import PausedState


class PlayingState(IState):
    """Active gameplay state for the current level."""

    def __init__(self, manager: GameManager) -> None:
        self.manager = manager

    def enter(self) -> None:
        pass

    def exit(self) -> None:
        pass

    def handle_event(self, event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.manager.change_state(PausedState(self.manager, self))
        elif event.type == pygame.QUIT:
            self.manager.running = False
        else:
            level = self.manager.current_level
            if level is not None:
                level.handle_event(event)

    def update(self, dt: float) -> None:
        level = self.manager.current_level
        if level is None:
            return
        keys = pygame.key.get_pressed()
        level.update(dt, keys)
        if level.cleared:
            if self.manager.current_level_index >= len(self.manager.level_configs) - 1:
                result = f"HP {level.player.hp} | Supply {level.player.supply}"
                self.manager.finish_game(result)
            else:
                self.manager.load_level(self.manager.current_level_index + 1)

    def draw(self, screen) -> None:
        screen.fill(COLOR_BG)
        level = self.manager.current_level
        if level is not None:
            level.draw(screen)
        self.manager.hud.draw(screen)


def main() -> None:
    manager = GameManager.instance()
    try:
        while manager.running:
            dt = manager.tick()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    manager.running = False
                    continue
                if event.type == pygame.KEYDOWN and event.key == pygame.K_q:
                    manager.running = False
                    continue
                manager.state_machine.handle_event(event)
            manager.state_machine.update(dt)
            manager.state_machine.draw(manager.screen)
            pygame.display.flip()
    except Exception as exc:
        print(f"Game crashed: {exc}")
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
