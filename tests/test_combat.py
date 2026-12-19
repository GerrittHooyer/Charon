import pytest
from charon.simulation.environment import CombatEnvironment
from charon.simulation.config import SimulationConfig
from charon.simulation.state import GameState, Outcome, Observation, UnitId
from charon.simulation.unit import Unit, UnitStats
from charon.simulation.actions import Action


@pytest.mark.parametrize("ranger_position,ranger_range,ranger_damage,chaser_position,chaser_starting_health,chaser_expected_health,ranger_expected_cooldown,ranger_expected_health",
                         [(10,1,1,11,1,0,3,30),
                          (10,1,1,12,1,1,0,30),
                          (10,1,1,9,1,0,3,30),
                          (10,1,1,8,1,1,0,30),
                          (10,5,7,15,10,3,3,30),
                          (10,5,7,14,10,3,3,30),
                          (10,5,7,16,10,10,0,30),
                          (10,5,7,5,10,3,3,30),
                          (10,5,7,4,10,10,0,30)])
def test_attack_range(
        make_environment, 
        make_unit_stats, 
        ranger_position:int, 
        ranger_range: int, 
        ranger_damage: int, 
        chaser_position: int,
        chaser_starting_health: int, 
        chaser_expected_health: int,
        ranger_expected_cooldown: int,
        ranger_expected_health: int):    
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
    assert environment.state.ranger.cooldown_remaining == ranger_expected_cooldown
    assert environment.state.ranger.health == ranger_expected_health

@pytest.mark.parametrize("ranger_position,ranger_range,ranger_damage,chaser_position,chaser_starting_health,chaser_expected_health",
                         [(10,1,1,11,1,0),
                          (10,1,5,11,1,0),
                          (10,1,5,11,10,5)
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

@pytest.mark.parametrize("ranger_position,ranger_cooldown,chaser_position,expected_can_attack,expected_chaser_health",
                         [(10,5,11,False,29),
                          (10,5,16,True,30),
                          (10,1,11,False,29),
                          (10,1,16,True,30)
                          ])
def test_attack_cooldown(
        make_environment, 
        make_unit_stats, 
        ranger_position:int, 
        ranger_cooldown: int, 
        chaser_position: int,
        expected_can_attack: bool,
        expected_chaser_health: int):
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
    assert environment.state.ranger.can_attack == expected_can_attack
    environment.step(Action.ATTACK, Action.WAIT)
    assert environment.state.chaser.health == expected_chaser_health
    
@pytest.mark.parametrize("ranger_cooldown,attack_attempts,expected_chaser_health,expected_remaining_cooldown",
                         [(0,3,27,0),
                          (1,1,29,1),
                          (1,2,29,0),
                          (1,3,28,1),
                          (3,4,29,0),
                          (3,5,28,3),
                          (3,9,27,3)])
def test_continuous_attacks(make_environment, make_unit_stats, ranger_cooldown: int, attack_attempts: int, expected_chaser_health: int, expected_remaining_cooldown: int):
    ranger_stats = make_unit_stats(attack_cooldown=ranger_cooldown)
    chaser_stats = make_unit_stats()
    config = SimulationConfig(ranger_stats=ranger_stats, chaser_stats=chaser_stats, ranger_start_position=10, chaser_start_position=11)
    environment = make_environment(config)
    for _ in range(attack_attempts):
        environment.step(Action.ATTACK,Action.WAIT)
    assert environment.state.chaser.health == expected_chaser_health
    assert environment.state.ranger.cooldown_remaining == expected_remaining_cooldown 
    

@pytest.mark.parametrize("ranger_position,ranger_cooldown,chaser_position,ticks,expected_cooldown",
                         [(10,1,11,1,0),
                          (10,1,11,2,0),
                          (10,1,11,0,1),
                          (10,5,11,5,0),
                          (10,5,11,4,1)
                          ])
def test_cooldown_progression(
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

def test_movement_attack_interaction(make_environment, make_unit_stats):
    ranger_stats = make_unit_stats(attack_range=1, attack_damage=1, attack_cooldown=1)
    chaser_stats = make_unit_stats()
    config = SimulationConfig(
        ranger_stats=ranger_stats,
        chaser_stats=chaser_stats,
        ranger_start_position=10,
        chaser_start_position=11
    )
    environment = make_environment(config)
    environment.step(Action.ATTACK, Action.MOVE_RIGHT)
    assert environment.state.chaser.health == environment.state.chaser.stats.max_health

@pytest.mark.parametrize("ranger_action,chaser_action,expected_outcome",
                         [(Action.ATTACK, Action.WAIT, Outcome.RANGER_WIN),
                          (Action.WAIT, Action.ATTACK, Outcome.CHASER_WIN),
                          (Action.ATTACK, Action.ATTACK, Outcome.DRAW)])
def test_combat_outcome(make_environment, make_unit_stats, ranger_action: Action, chaser_action: Action, expected_outcome: Outcome):
    ranger_stats = make_unit_stats(max_health=1,attack_range=1, attack_damage=1, attack_cooldown=1)
    chaser_stats = make_unit_stats(max_health=1,attack_range=1, attack_damage=1, attack_cooldown=1)
    config = SimulationConfig(
        ranger_stats=ranger_stats,
        chaser_stats=chaser_stats,
        ranger_start_position=10,
        chaser_start_position=11
    )
    environment = make_environment(config)
    environment.step(ranger_action, chaser_action)
    assert environment.state.outcome == expected_outcome

@pytest.mark.parametrize("ranger_action,chaser_action,expected_outcome",
                         [(Action.ATTACK, Action.WAIT, Outcome.RANGER_WIN),
                          (Action.WAIT, Action.ATTACK, Outcome.CHASER_WIN),
                          (Action.ATTACK, Action.ATTACK, Outcome.DRAW),
                          (Action.WAIT, Action.WAIT, Outcome.TIMEOUT)])
def test_final_tick_combat(make_environment, make_unit_stats, ranger_action: Action, chaser_action: Action, expected_outcome: Outcome):
    ranger_stats = make_unit_stats(max_health=1,attack_range=1, attack_damage=1, attack_cooldown=1)
    chaser_stats = make_unit_stats(max_health=1,attack_range=1, attack_damage=1, attack_cooldown=1)
    config = SimulationConfig(ranger_stats=ranger_stats, chaser_stats=chaser_stats, ranger_start_position=10, chaser_start_position=11, max_ticks=1)
    environment = make_environment(config)  
    environment.step(ranger_action, chaser_action)
    assert environment.state.outcome == expected_outcome