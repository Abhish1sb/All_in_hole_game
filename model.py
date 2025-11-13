# model.py
# Contains all data classes and game logic (Model)
import json
import math
import os
import random
from dataclasses import dataclass
from typing import List, Tuple
import pygame

WIDTH, HEIGHT = 900, 600
BG_COLOR = (18, 18, 24)
UI_BG = (28, 28, 38)
WIN_COLOR = (80, 200, 120)
LOSE_COLOR = (220, 90, 90)
FPS = 60
ARENA_MARGIN = 40
PIXEL_FONT_PATH = os.path.join(os.path.dirname(__file__), "assets", "PressStart2P-Regular.ttf")
SAVE_FILE = "progress.json"
TOTAL_LEVELS = 100
HOLE_START_RADIUS = 28
HOLE_SPEED = 260.0
HOLE_GROWTH_PER_OBJECT = 2.4
OBJ_MIN_R = 10
OBJ_MAX_R = 26
BASE_OBJECTS = 12
OBJECTS_PER_LEVEL = 2
BASE_TIME = 40
TIME_DECAY_EVERY = 8
MIN_TIME = 18

@dataclass
class GameObject:
    x: float
    y: float
    r: float
    color: Tuple[int, int, int]
    swallowed: bool = False

@dataclass
class LevelSpec:
    index: int
    n_objects: int
    time_limit: float
    arena_rect: pygame.Rect

class Progress:
    def __init__(self, total_levels: int):
        self.total_levels = total_levels
        self.unlocked_upto = 1
        self.load()

    def load(self):
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.unlocked_upto = int(data.get("unlocked_upto", 1))
                    self.unlocked_upto = max(1, min(self.unlocked_upto, self.total_levels))
            except Exception:
                self.unlocked_upto = 1
        else:
            self.unlocked_upto = 1

    def save(self):
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump({"unlocked_upto": self.unlocked_upto}, f, indent=2)
        except Exception:
            pass

    def unlock_next(self, level_idx: int):
        if level_idx >= self.unlocked_upto and level_idx < self.total_levels:
            self.unlocked_upto = level_idx + 1
            self.save()

class Hole:
    def __init__(self, x: float, y: float, r: float):
        self.x = x
        self.y = y
        self.r = r

    def move(self, dx: float, dy: float, dt: float, bounds: pygame.Rect):
        self.x += dx * HOLE_SPEED * dt
        self.y += dy * HOLE_SPEED * dt
        self.x = max(bounds.left + self.r, min(bounds.right - self.r, self.x))
        self.y = max(bounds.top + self.r, min(bounds.bottom - self.r, self.y))

    def grow(self, amount: float):
        self.r += amount

def level_time_for(idx: int) -> float:
    reductions = max(0, (idx - 1) // TIME_DECAY_EVERY)
    return max(MIN_TIME, BASE_TIME - reductions)

def level_objects_for(idx: int) -> int:
    return BASE_OBJECTS + (idx - 1) * OBJECTS_PER_LEVEL

def level_arena_for(idx: int) -> pygame.Rect:
    margin = max(ARENA_MARGIN - idx // 6, 18)
    return pygame.Rect(margin, margin + 60, WIDTH - 2 * margin, HEIGHT - (2 * margin + 60))

def make_level_spec(idx: int) -> LevelSpec:
    return LevelSpec(
        index=idx,
        n_objects=level_objects_for(idx),
        time_limit=level_time_for(idx),
        arena_rect=level_arena_for(idx),
    )

def spawn_objects(spec: LevelSpec) -> List[GameObject]:
    objs: List[GameObject] = []
    rect = spec.arena_rect
    for _ in range(spec.n_objects):
        r = random.randint(OBJ_MIN_R, OBJ_MAX_R)
        x = random.uniform(rect.left + r, rect.right - r)
        y = random.uniform(rect.top + r, rect.bottom - r)
        color = (random.randint(120, 255), random.randint(120, 255), random.randint(120, 255))
        objs.append(GameObject(x, y, r, color))
    return objs
