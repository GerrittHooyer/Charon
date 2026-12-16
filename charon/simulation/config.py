from .unit import UnitStats

ranger_stats = UnitStats(
    name="ranger",
    max_health=30,
    attack_damage=5,
    attack_range=6,
    attack_cooldown=3,
    movement_speed=1)

chaser_stats = UnitStats(
    name="chaser",
    max_health=30,
    attack_damage=10,
    attack_range=1,
    attack_cooldown=2,
    movement_speed=1)

class SimulationConfig:
    def __init__(
            self,
            battlefield_size = 32,
            max_ticks = 100,
            ranger_start_position = 8,
            chaser_start_position = 24,
            ranger_stats = ranger_stats,
            chaser_stats = chaser_stats
        ):
        self.battlefield_size = battlefield_size
        self.max_ticks = max_ticks
        self.ranger_start_position = ranger_start_position
        self.chaser_start_position = chaser_start_position
        self.ranger_stats = ranger_stats
        self.chaser_stats = chaser_stats