"""Observer event bus for decoupled game events."""

from collections import defaultdict
from typing import Callable, Dict, List, Any


class EventBus:
    """Simple pub/sub event bus."""

    def __init__(self) -> None:
        self._subscribers: Dict[str, List[Callable[..., None]]] = defaultdict(list)

    def subscribe(self, event_name: str, callback: Callable[..., None]) -> None:
        if callback not in self._subscribers[event_name]:
            self._subscribers[event_name].append(callback)

    def unsubscribe(self, event_name: str, callback: Callable[..., None]) -> None:
        if callback in self._subscribers[event_name]:
            self._subscribers[event_name].remove(callback)

    def emit(self, event_name: str, **payload: Any) -> None:
        for callback in list(self._subscribers.get(event_name, [])):
            callback(**payload)