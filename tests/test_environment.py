import pytest
from charon.simulation.config import SimulationConfig
from charon.simulation.state import Outcome, Observation, UnitId
from charon.simulation.unit import UnitStats
from charon.simulation.actions import Action

@pytest.mark.parametrize("max_ticks,iterations,expected_tick",
                         [(0,0,0),
                          (1,1,1),
                          (5,10,5),
                          (1,10,1),
                          (100,1,1),
                          (100,99,99),
                          (100,100,100),
                          (100,110,100)])
def test_tick(make_environment, max_ticks: int, iterations: int, expected_tick):
    config = SimulationConfig(max_ticks=max_ticks)
    environment = make_environment(config)
    for _ in range(iterations):
        action = Action.WAIT
        environment.step(action, action)
    assert environment.state.tick == expected_tick

@pytest.mark.parametrize("action_pairs",
                         [[],
                          [(Action.WAIT, Action.WAIT)]*5,
                          [(Action.MOVE_LEFT, Action.MOVE_RIGHT)]*5,
                          [(Action.MOVE_RIGHT, Action.MOVE_LEFT)]*5,
                          [(Action.MOVE_RIGHT,Action.WAIT),(Action.ATTACK,Action.WAIT)]*30
                          ])
def test_reset(environment, action_pairs: list[tuple[Action, Action]]):
    for ranger_action, chaser_action in action_pairs:
        environment.step(ranger_action, chaser_action)
    environment.reset()
    assert(environment.state.outcome == Outcome.ONGOING)
    assert(environment.state.ranger.position == environment.config.ranger_start_position)
    assert(environment.state.chaser.position == environment.config.chaser_start_position)
    assert(environment.state.ranger.health == environment.config.ranger_stats.max_health)
    assert(environment.state.chaser.health == environment.config.chaser_stats.max_health)
    assert(environment.state.ranger.cooldown_remaining == 0)
    assert(environment.state.chaser.cooldown_remaining == 0)
    assert(environment.state.tick == 0)
    
def test_reset_manual_adjustment(environment):
    environment.state.outcome = Outcome.DRAW
    environment.state.ranger.position = 800
    environment.state.chaser.position = -800
    environment.state.ranger.health = 1
    environment.state.chaser.health = 1
    environment.state.ranger.cooldown_remaining = 2
    environment.state.chaser.cooldown_remaining = 2
    environment.state.tick = 50
    environment.reset()
    assert(environment.state.outcome == Outcome.ONGOING)
    assert(environment.state.ranger.position == environment.config.ranger_start_position)
    assert(environment.state.chaser.position == environment.config.chaser_start_position)
    assert(environment.state.ranger.health == environment.config.ranger_stats.max_health)
    assert(environment.state.chaser.health == environment.config.chaser_stats.max_health)
    assert(environment.state.ranger.cooldown_remaining == 0)
    assert(environment.state.chaser.cooldown_remaining == 0)
    assert(environment.state.tick == 0)

@pytest.mark.parametrize("action_pairs,unit_id,expected_observation",
                         [([],
                           UnitId.RANGER, 
                           Observation(
                               own_position=8,
                               own_health=30,
                               own_cooldown=0,
                               enemy_position=24,
                               enemy_health=30,
                               enemy_cooldown=0,
                               battlefield_size=32,
                               ticks_remaining=100)),
                          ([],
                           UnitId.CHASER, 
                           Observation(
                               own_position=24,
                               own_health=30,
                               own_cooldown=0,
                               enemy_position=8,
                               enemy_health=30,
                               enemy_cooldown=0,
                               battlefield_size=32,
                               ticks_remaining=100)),
                          ([(Action.MOVE_LEFT,Action.MOVE_RIGHT)] * 5,
                           UnitId.RANGER, 
                           Observation(
                               own_position=3,
                               own_health=30,
                               own_cooldown=0,
                               enemy_position=29,
                               enemy_health=30,
                               enemy_cooldown=0,
                               battlefield_size=32,
                               ticks_remaining=95)),
                          ([(Action.MOVE_LEFT,Action.MOVE_RIGHT)] * 5,
                           UnitId.CHASER, 
                           Observation(
                               own_position=29,
                               own_health=30,
                               own_cooldown=0,
                               enemy_position=3,
                               enemy_health=30,
                               enemy_cooldown=0,
                               battlefield_size=32,
                               ticks_remaining=95))
                          ])
def test_observations(environment, action_pairs: list[tuple[Action,Action]], unit_id: UnitId, expected_observation: Observation):
    for ranger_action, chaser_action in action_pairs:
        environment.step(ranger_action, chaser_action)
    observation = environment.observe(unit_id)
    assert observation == expected_observation

@pytest.mark.parametrize("config, unit_id, expected_observation",
                         [(SimulationConfig(
                             ranger_stats=UnitStats("Ranger",15,10,10,10,5),
                             ranger_start_position = 10,
                             chaser_stats=UnitStats("Chaser",5,5,5,5,10),
                             chaser_start_position=15),
                           UnitId.RANGER,
                           Observation(
                               own_position=10,
                               own_health=10,
                               own_cooldown=7,
                               enemy_position=15,
                               enemy_health=1,
                               enemy_cooldown=5,
                               battlefield_size=32,
                               ticks_remaining=100
                           )),
                          (SimulationConfig(
                             ranger_stats=UnitStats("Ranger",15,10,10,10,5),
                             ranger_start_position = 10,
                             chaser_stats=UnitStats("Chaser",5,5,5,5,10),
                             chaser_start_position=15),
                           UnitId.CHASER,
                           Observation(
                               own_position=15,
                               own_health=1,
                               own_cooldown=5,
                               enemy_position=10,
                               enemy_health=10,
                               enemy_cooldown=7,
                               battlefield_size=32,
                               ticks_remaining=100
                           ))
                          ])
def test_asymmetric_observations(make_environment, config: SimulationConfig, unit_id: UnitId, expected_observation: Observation):
    environment = make_environment(config)
    environment.state.ranger.cooldown_remaining = 7
    environment.state.chaser.cooldown_remaining = 5
    environment.state.ranger.take_damage(5)
    environment.state.chaser.take_damage(4)
    observation = environment.observe(unit_id)
    assert observation == expected_observation
    
@pytest.mark.parametrize("config,action_pairs,expected_outcome",
                         [(SimulationConfig(),[],Outcome.ONGOING),
                          (SimulationConfig(),
                           [(Action.WAIT, Action.WAIT)] * 5,
                           Outcome.ONGOING),
                          (SimulationConfig(max_ticks=5),
                           [(Action.WAIT, Action.WAIT)] * 5,
                           Outcome.TIMEOUT),                          
                          ])
def test_outcome(make_environment, config: SimulationConfig, action_pairs: list[tuple[Action,Action]], expected_outcome: Outcome):
    environment = make_environment(config)
    outcome = environment.state.outcome
    for ranger_action, chaser_action in action_pairs:
        outcome = environment.step(ranger_action, chaser_action)
    assert outcome == environment.state.outcome == expected_outcome
    
@pytest.mark.parametrize("outcome, expected_is_finished",
                         [(Outcome.ONGOING, False),
                          (Outcome.DRAW, True),
                          (Outcome.TIMEOUT, True),
                          (Outcome.CHASER_WIN, True),
                          (Outcome.RANGER_WIN, True)])
def test_is_finished(environment, outcome: Outcome, expected_is_finished: bool):
    environment.state.outcome = outcome
    assert environment.is_finished == expected_is_finished
    
@pytest.mark.parametrize("outcome,action_pairs",
                         [(Outcome.RANGER_WIN,[(Action.MOVE_RIGHT,Action.MOVE_RIGHT)]*5),
                          (Outcome.CHASER_WIN,[(Action.MOVE_RIGHT,Action.MOVE_RIGHT)]*5),
                          (Outcome.TIMEOUT,[(Action.MOVE_RIGHT,Action.MOVE_RIGHT)]*5),
                          (Outcome.DRAW,[(Action.MOVE_RIGHT,Action.MOVE_RIGHT)]*5)])
def test_finished_environment(environment, outcome: Outcome, action_pairs: list[tuple[Action,Action]]):
    environment.state.outcome = outcome
    observation_a = environment.observe(UnitId.RANGER)
    for ranger_action, chaser_action in action_pairs:
        environment.step(ranger_action, chaser_action)
    observation_b = environment.observe(UnitId.RANGER)
    assert observation_a == observation_b