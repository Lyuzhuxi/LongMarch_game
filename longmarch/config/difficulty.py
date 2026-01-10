"""Difficulty settings loaded via Strategy pattern."""

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Dict


@dataclass(frozen=True)
class DifficultyConfig:
    """Configuration parameters that scale game difficulty."""

    name: str
    enemySpeedMul: float
    coldDamagePerSec: float
    swampSlowFactor: float
    timeLimit: float
    pitDamage: int
    hazardDamagePerSec: float
    level3KillRequired: int
    playerMaxHp: int

    @staticmethod
    def load_all() -> Dict[str, "DifficultyConfig"]:
        base = Path(__file__).resolve().parents[1]
        path = base / "assets" / "config" / "difficulty.json"
        with path.open("r", encoding="utf-8-sig") as handle:
            data = json.load(handle)
        configs = {}
        for name, values in data.items():
            configs[name] = DifficultyConfig(name=name, **values)
        return configs
