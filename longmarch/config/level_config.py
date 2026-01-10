"""Level configuration loader."""

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


@dataclass(frozen=True)
class LevelConfig:
    """Data-only level description loaded from JSON."""

    name: str
    playerSpawn: Tuple[int, int]
    platforms: List[List[int]]
    entities: List[Dict[str, Any]]
    controlMode: Optional[str] = None
    background: Optional[str] = None
    startPlatform: Optional[Dict[str, int]] = None
    safePlatforms: Optional[List[Dict[str, int]]] = None
    riverZones: Optional[List[Dict[str, int]]] = None
    riverPolygons: Optional[List[List[List[int]]]] = None
    swampZones: Optional[List[Dict[str, int]]] = None
    spikeZones: Optional[List[Dict[str, int]]] = None
    enemies: Optional[List[Dict[str, Any]]] = None
    groundPolyline: Optional[List[Dict[str, int]]] = None
    groundPolylines: Optional[List[List[Dict[str, int]]]] = None
    needSupply: Optional[int] = None
    timeLimitOverride: Optional[float] = None
    unsafeDamagePerSec: Optional[float] = None

    @staticmethod
    def load_all() -> List["LevelConfig"]:
        base = Path(__file__).resolve().parents[1]
        path = base / "assets" / "config" / "levels.json"
        with path.open("r", encoding="utf-8-sig") as handle:
            data = json.load(handle)
        levels = []
        for raw in data.get("levels", []):
            levels.append(LevelConfig(**raw))
        return levels
