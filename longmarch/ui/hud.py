"""HUD UI tied to the event bus."""

from ..constants import COLOR_HUD_TEXT


class HUD:
    """Displays player stats and timer based on events."""

    def __init__(self, event_bus, font) -> None:
        self.font = font
        self.hp = 0
        self.hp_max = 0
        self.supply = 0
        self.level_name = ""
        self.timer = None
        self.kill_count = 0
        self.kill_required = None
        event_bus.subscribe("hp_changed", self.on_hp)
        event_bus.subscribe("supply_changed", self.on_supply)
        event_bus.subscribe("level_started", self.on_level)
        event_bus.subscribe("timer_changed", self.on_timer)
        event_bus.subscribe("enemy_killed", self.on_kill)

    def on_hp(self, value: int, max_value: int) -> None:
        self.hp = value
        self.hp_max = max_value

    def on_supply(self, value: int) -> None:
        self.supply = value

    def on_level(self, name: str, kill_required: int | None = None) -> None:
        self.level_name = name
        self.timer = None
        self.kill_count = 0
        self.kill_required = kill_required if name == "Level3" else None

    def on_kill(self, kill_count: int) -> None:
        self.kill_count = kill_count

    def on_timer(self, value: float) -> None:
        self.timer = value

    def draw(self, screen) -> None:
        lines = [
            f"HP: {self.hp}/{self.hp_max}",
            f"Supply: {self.supply}",
            f"Level: {self.level_name}",
        ]
        if self.timer is not None:
            lines.append(f"Timer: {self.timer:0.1f}")
        if self.kill_required is not None:
            lines.append(f"Kills: {self.kill_count}/{self.kill_required}")
        y = 10
        for line in lines:
            text = self.font.render(line, True, COLOR_HUD_TEXT)
            screen.blit(text, (10, y))
            y += 22
