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
def unit(unit_stats):
    return Unit(unit_stats, position=0)

def test_new_unit_health(unit, unit_stats):
    assert(unit.health == unit_stats.max_health)

@pytest.mark.parametrize("damage, expected", 
                         [(5,25),
                          (30,0),
                          (100,0),
                          (0,30)])
def test_take_damage(unit, damage: int, expected: int):
    unit.take_damage(damage)
    assert unit.health == expected

@pytest.mark.parametrize("damage, expected",
                         [(100, False),
                          (0,True),
                          (30, False),
                          (15,True)])
def test_is_alive(unit, damage: int, expected: bool):
    unit.take_damage(damage)
    assert unit.is_alive == expected

@pytest.mark.parametrize("starting_cooldown,ticks, expected", 
                         [(0,1,0),
                          (5,1,4),
                          (5,10,0),
                          (0,0,0),
                          (5,0,5)])
def test_cooldown(unit, starting_cooldown: int, ticks: int, expected: int):
    unit.cooldown_remaining = starting_cooldown
    for i in range(0, ticks):
        unit.tick_cooldown()
    assert(unit.cooldown_remaining == expected)

@pytest.mark.parametrize("cooldown_remaining,ticks,expected",
                         [(0,0,True),
                          (5,0,False),
                          (5,5,True),
                          (5,3,False),])
def test_can_attack(unit, cooldown_remaining: int, ticks: int, expected: bool):
    unit.cooldown_remaining = cooldown_remaining
    for i in range(0, ticks):
        unit.tick_cooldown()    
    assert unit.can_attack == expected