"""State machine primitives for the game."""

from abc import ABC, abstractmethod
from typing import Optional


class IState(ABC):
    """Base interface for game states."""

    @abstractmethod
    def enter(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def exit(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def handle_event(self, event) -> None:
        raise NotImplementedError

    @abstractmethod
    def update(self, dt: float) -> None:
        raise NotImplementedError

    @abstractmethod
    def draw(self, screen) -> None:
        raise NotImplementedError


class GameStateMachine:
    """State machine that owns the current game state."""

    def __init__(self) -> None:
        self._state: Optional[IState] = None

    def change_state(self, new_state: IState) -> None:
        if self._state is not None:
            self._state.exit()
        self._state = new_state
        self._state.enter()

    def handle_event(self, event) -> None:
        if self._state is not None:
            self._state.handle_event(event)

    def update(self, dt: float) -> None:
        if self._state is not None:
            self._state.update(dt)

    def draw(self, screen) -> None:
        if self._state is not None:
            self._state.draw(screen)