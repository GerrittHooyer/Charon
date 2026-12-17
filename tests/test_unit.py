import pytest
from charon.simulation.unit import Unit, UnitStats

@pytest.fixture
def unit_stats():
    return UnitStats(
        name="Test Unit", 
        max_health=30, 
        attack_damage=1, 
        attack_range=2, 
        attack_cooldown=3, 
        movement_speed=4)

@pytest.fixture
def unit(make_unit) -> Unit:
    return make_unit(0)

@pytest.fixture
def make_unit(unit_stats: UnitStats):
    def _make_unit(position: int) -> Unit:
        return Unit(unit_stats, position)
    return _make_unit

def test_new_unit_initial_state(unit, unit_stats):
    assert unit.health == unit_stats.max_health
    assert unit.can_attack
    assert unit.cooldown_remaining == 0
    assert unit.is_alive
    assert unit.position == 0
    
@pytest.mark.parametrize("expected_health",
                         [(30,40,1,0)])
def test_new_unit_health(expected_health: int):
    stats = UnitStats(
        name="",
        max_health = expected_health,
        attack_damage=0,
        attack_range=0,
        attack_cooldown=0,
        movement_speed=0)
    unit = Unit(stats, 0)
    assert unit.health == expected_health

@pytest.mark.parametrize("iterations, damage, expected_health", 
                         [(1,5,25),
                          (1,30,0),
                          (1,100,0),
                          (1,0,30),
                          (2,5,20),
                          (2,30,0)])
def test_take_damage(unit,iterations: int, damage: int, expected_health: int):
    for _ in range(iterations):
        unit.take_damage(damage)
    assert unit.health == expected_health

@pytest.mark.parametrize("damage, expected_alive",
                         [(100, False),
                          (0,True),
                          (30, False),
                          (15,True),
                          (29,True),
                          (31,False)])
def test_is_alive(unit, damage: int, expected_alive: bool):
    unit.take_damage(damage)
    assert unit.is_alive == expected_alive

@pytest.mark.parametrize("starting_cooldown,ticks, expected_cooldown", 
                         [(0,1,0),
                          (5,1,4),
                          (5,10,0),
                          (0,0,0),
                          (5,0,5)])
def test_cooldown(unit, starting_cooldown: int, ticks: int, expected_cooldown: int):
    unit.cooldown_remaining = starting_cooldown
    for _ in range(ticks):
        unit.tick_cooldown()
    assert unit.cooldown_remaining == expected_cooldown

@pytest.mark.parametrize("cooldown_remaining,ticks,expected_can_attack",
                         [(0,0,True),
                          (5,0,False),
                          (5,5,True),
                          (5,3,False),
                          (5,4,False),
                          (5,6,True)])
def test_can_attack(unit, cooldown_remaining: int, ticks: int, expected_can_attack: bool):
    unit.cooldown_remaining = cooldown_remaining
    for _ in range(ticks):
        unit.tick_cooldown()    
    assert unit.can_attack == expected_can_attack
    
@pytest.mark.parametrize("position_a, position_b, expected_distance", 
                         [(0,10,10),
                          (10,0,10),
                          (5,5,0),
                          (10,11,1),
                          (0,31,31),
                          (8,23,15)])
def test_distance_to(make_unit, position_a, position_b, expected_distance):
    unit_a = make_unit(position_a)
    unit_b = make_unit(position_b)
    assert unit_a.distance_to(unit_b) == expected_distance