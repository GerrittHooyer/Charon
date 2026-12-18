import pytest
from charon.simulation.environment import CombatEnvironment
from charon.simulation.config import SimulationConfig
from charon.simulation.state import GameState, Outcome, Observation, UnitId
from charon.simulation.unit import Unit, UnitStats
from charon.simulation.actions import Action


@pytest.mark.parametrize("ranger_position,ranger_range,ranger_damage,chaser_position,chaser_starting_health,chaser_expected_health",
                         [(10,1,1,11,1,0),
                          (10,1,1,12,1,1),
                          (10,1,1,9,1,0),
                          (10,1,1,8,1,1),
                          (10,5,5,15,10,5),
                          (10,5,5,14,10,5),
                          (10,5,5,16,10,10),
                          (10,5,5,5,10,5),
                          (10,5,5,4,10,10)])
def test_attack_range(
        make_environment, 
        make_unit_stats, 
        ranger_position:int, 
        ranger_range: int, 
        ranger_damage: int, 
        chaser_position: int,
        chaser_starting_health: int, 
        chaser_expected_health: int):
    
    ranger_stats = make_unit_stats(attack_range=ranger_range, attack_damage=ranger_damage)
    chaser_stats = make_unit_stats(max_health=chaser_starting_health)
    config = SimulationConfig(
        ranger_stats=ranger_stats,
        chaser_stats=chaser_stats,
        ranger_start_position=ranger_position,
        chaser_start_position=chaser_position)
    environment = make_environment(config)
    environment.step(Action.ATTACK, Action.WAIT)
    
    assert environment.state.chaser.health == chaser_expected_health

@pytest.mark.parametrize("ranger_position,ranger_range,ranger_damage,chaser_position,chaser_starting_health,chaser_expected_health",
                         [(10,1,1,11,1,0),
                          (10,1,5,11,1,0),
                          (10,1,5,11,10,5),
                          (10,1,-5,11,1,6)
                          ])
def test_attack_damage(
        make_environment, 
        make_unit_stats, 
        ranger_position:int, 
        ranger_range: int, 
        ranger_damage: int, 
        chaser_position: int,
        chaser_starting_health: int, 
        chaser_expected_health: int):
    ranger_stats = make_unit_stats(attack_range=ranger_range, attack_damage=ranger_damage)
    chaser_stats = make_unit_stats(max_health=chaser_starting_health)
    config = SimulationConfig(
            ranger_stats=ranger_stats,
            chaser_stats=chaser_stats,
            ranger_start_position=ranger_position,
            chaser_start_position=chaser_position)
    environment = make_environment(config)
    environment.step(Action.ATTACK, Action.WAIT)
        
    assert environment.state.chaser.health == chaser_expected_health

@pytest.mark.parametrize("ranger_position,ranger_cooldown,chaser_position,ticks,expected_cooldown",
                         [(10,1,11,1,0),
                          (10,1,11,2,0),
                          (10,1,11,0,1),
                          (10,5,11,5,0),
                          (10,5,11,4,1)
                          ])
def test_attack_cooldown(
        make_environment, 
        make_unit_stats, 
        ranger_position:int, 
        ranger_cooldown: int, 
        chaser_position: int,
        ticks: int,
        expected_cooldown: int):
    ranger_stats = make_unit_stats(attack_cooldown=ranger_cooldown)
    chaser_stats= make_unit_stats()
    config = SimulationConfig(
        ranger_stats = ranger_stats,
        ranger_start_position = ranger_position,
        chaser_stats=chaser_stats,
        chaser_start_position=chaser_position
    )
    environment = make_environment(config)
    
    environment.step(Action.ATTACK, Action.WAIT)
    for _ in range(ticks):
        environment.step(Action.WAIT, Action.WAIT)
    assert environment.state.ranger.cooldown_remaining == expected_cooldown