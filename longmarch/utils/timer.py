"""Small timer helpers for cooldowns."""

class Cooldown:
    """Simple cooldown timer that ticks down in seconds."""

    def __init__(self, duration: float) -> None:
        self.duration = duration
        self.remaining = 0.0

    def trigger(self) -> None:
        self.remaining = self.duration

    def update(self, dt: float) -> None:
        if self.remaining > 0.0:
            self.remaining = max(0.0, self.remaining - dt)

    def ready(self) -> bool:
        return self.remaining <= 0.0