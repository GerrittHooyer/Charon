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
            raise(ValueError("Names must be longer than 0 characters."))
        if (max_health <= 0):
            raise(ValueError("Maximum health must be greater than 0."))
        if (attack_damage < 0): 
            raise(ValueError("Attack damage cannot be negative."))
        if(attack_range < 0):
            raise(ValueError("Attack range cannot be negative."))
        if(attack_cooldown < 0):
            raise(ValueError(1004,"Attack cooldown cannot be negative."))
        if(movement_speed < 0):
            raise(ValueError("Movement speed cannot be negative."))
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
        if amount < 0:
            raise(ValueError("'amount' in take_damage cannot be negative."))
        self.health = max(self.health - amount, 0)
        self.health = min(self.health, self.stats.max_health)
        
    def tick_cooldown(self) -> None:
        if not self.just_attacked:
            self.cooldown_remaining = max(self.cooldown_remaining - 1, 0)
        else:
            self.just_attacked = False
        
    def distance_to(self, other: Unit) -> int:
        return abs(self.position - other.position)

    
