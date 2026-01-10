"""Countdown timer system for Level3."""


class TimerSystem:
    """Counts down and triggers failure when time runs out."""

    def __init__(self, time_limit: float, event_bus) -> None:
        self.time_limit = time_limit
        self.remaining = time_limit
        self.event_bus = event_bus

    def reset(self) -> None:
        self.remaining = self.time_limit
        self.event_bus.emit("timer_changed", value=self.remaining)

    def update(self, dt: float) -> None:
        if self.remaining <= 0:
            return
        self.remaining = max(0.0, self.remaining - dt)
        self.event_bus.emit("timer_changed", value=self.remaining)

    def expired(self) -> bool:
        return self.remaining <= 0