class UnitStats:
    def __init__(
            self, 
            name: str,
            max_health: int,
            attack_damage: int,
            attack_range: int,
            attack_cooldown: int,
            movement_speed: int
            ):
        if (len(name) == 0):
            raise(ValueError)
        if (max_health <= 0):
            raise(ValueError)
        if (attack_damage < 0): 
            raise(ValueError)
        if(attack_range < 0):
            raise(ValueError)
        if(attack_cooldown < 0):
            raise(ValueError)
        if(attack_cooldown < 0):
            raise(ValueError)
        self.name = name
        self.max_health = max_health
        self.attack_damage = attack_damage
        self.attack_range = attack_range
        self.attack_cooldown = attack_cooldown
        self.movement_speed = movement_speed

class Unit:
    def __init__(
            self,
            stats: UnitStats,
            position: int
            ):
        self.stats = stats
        self.health = stats.max_health
        self.position = position
        self.cooldown_remaining = 0
        self.just_attacked = False

    @property
    def is_alive(self):
        return self.health > 0

    @property
    def can_attack(self):
        return self.cooldown_remaining == 0

    def take_damage(self, amount: int) -> None:
        self.health = max(self.health - amount, 0)
        self.health = min(self.health, self.stats.max_health)
        
    def tick_cooldown(self) -> None:
        if not self.just_attacked:
            self.cooldown_remaining = max(self.cooldown_remaining - 1, 0)
        else:
            self.just_attacked = False
        
    def distance_to(self, other: Unit) -> int:
        return abs(self.position - other.position)

    
