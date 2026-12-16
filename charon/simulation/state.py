from dataclasses import dataclass
from enum import Enum, auto
from .unit import Unit

class GameState:
    def __init__(
            self, 
            ranger: Unit, 
            chaser: Unit):
        self.ranger = ranger
        self.chaser = chaser
        self.tick = 0
        self.outcome = Outcome.ONGOING

class Outcome(Enum):
    ONGOING = auto()
    RANGER_WIN = auto()
    CHASER_WIN = auto()
    DRAW = auto()
    TIMEOUT = auto()
    
class UnitId(Enum):
    RANGER = auto()
    CHASER = auto()

@dataclass(frozen=True)
class Observation:
    own_position: int
    own_health: int
    own_cooldown: int
    enemy_position: int
    enemy_health: int
    enemy_cooldown: int
    battlefield_size: int
    ticks_remaining: int
    
    