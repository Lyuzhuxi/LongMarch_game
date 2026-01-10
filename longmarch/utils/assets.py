"""Cached sprite loading helpers."""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Tuple

import pygame

_IMAGE_CACHE: dict[tuple[str, Optional[Tuple[int, int]]], pygame.Surface] = {}
_TILE_CACHE: dict[
    tuple[str, Optional[int], Optional[int], Optional[int], Optional[Tuple[int, int]]],
    List[pygame.Surface],
] = {}
_WARNED: set[str] = set()


def _warn_once(key: str, message: str) -> None:
    if key in _WARNED:
        return
    _WARNED.add(key)
    print(message)


def load_image(path: str | Path, size: Optional[Tuple[int, int]] = None) -> Optional[pygame.Surface]:
    """Load a single image as a pygame surface, optionally scaled, with caching."""
    key = (str(path), size)
    if key in _IMAGE_CACHE:
        return _IMAGE_CACHE[key]
    try:
        image = pygame.image.load(path).convert_alpha()
    except Exception as exc:
        _warn_once(f"image:{path}", f"[assets] Failed to open image {path}: {exc}")
        return None
    if size:
        image = pygame.transform.smoothscale(image, size)
    _IMAGE_CACHE[key] = image
    return image


def load_tilesheet(
    path: str | Path,
    frame_w: Optional[int] = None,
    frame_h: Optional[int] = None,
    count: Optional[int] = None,
    size: Optional[Tuple[int, int]] = None,
) -> List[pygame.Surface]:
    """Load tilesheet frames as pygame surfaces, optionally scaled, with caching."""
    key = (str(path), frame_w, frame_h, count, size)
    if key in _TILE_CACHE:
        return _TILE_CACHE[key]
    try:
        sheet = pygame.image.load(path).convert_alpha()
    except Exception as exc:
        _warn_once(f"tilesheet:{path}", f"[assets] Failed to open tilesheet {path}: {exc}")
        _TILE_CACHE[key] = []
        return _TILE_CACHE[key]
    if frame_h is None:
        frame_h = sheet.get_height()
    if frame_w is None:
        frame_w = frame_h
    if count is None:
        count = max(1, sheet.get_width() // frame_w)
    frames: List[pygame.Surface] = []
    for idx in range(count):
        rect = pygame.Rect(idx * frame_w, 0, frame_w, frame_h)
        frame = pygame.Surface((frame_w, frame_h), pygame.SRCALPHA)
        frame.blit(sheet, (0, 0), rect)
        frame = frame.convert_alpha()
        if size:
            frame = pygame.transform.smoothscale(frame, size)
        frames.append(frame)
    _TILE_CACHE[key] = frames
    return frames
