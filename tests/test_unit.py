from charon.simulation.unit import Unit, UnitStats

stats = UnitStats(
    name="Test Unit", 
    max_health=30, 
    attack_damage=1, 
    attack_range=2, 
    attack_cooldown=3, 
    movement_speed=4)

def test_new_unit_health():
    unit = Unit(
        stats=stats, 
        position=0)
    assert(
        unit.health == stats.max_health)

def test_take_damage():
    damage = 5
    unit = Unit(
        stats=stats, 
        position=0)
    unit.take_damage(damage)
    assert(unit.health == unit.stats.max_health - damage)

def test_health_integrity():
    damage = 100
    unit = Unit(
        stats=stats, 
        position=0)
    unit.take_damage(damage)
    assert(unit.health == 0)
    
def test_death():
    damage = 100
    unit = Unit(
        stats=stats, 
        position=0)
    unit.take_damage(damage)
    assert(unit.is_alive == False)
    
def test_cooldown():
    unit = Unit(
        stats = stats,
        position=0
    )
    unit.cooldown_remaining = stats.attack_cooldown
    unit.tick_cooldown()
    assert(unit.cooldown_remaining == stats.attack_cooldown - 1)
    
def test_cooldown_integrity():
    unit = Unit(
        stats = stats,
        position=0
    )
    unit.tick_cooldown()
    assert(unit.cooldown_remaining == 0)

def test_can_attack():
    unit = Unit(
        stats = stats,
        position=0
    )
    unit.cooldown_remaining = stats.attack_cooldown
    unit.tick_cooldown()
    assert(unit.can_attack == False)