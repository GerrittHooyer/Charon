import pytest
from charon.simulation.environment import CombatEnvironment
from charon.simulation.config import SimulationConfig
from charon.simulation.state import GameState, Outcome, Observation, UnitId
from charon.simulation.unit import Unit, UnitStats
from charon.simulation.actions import Action

@pytest.mark.parametrize("end_tick,iterations",
                         [(0,0),
                          (1,1),
                          (100,100),
                          (100,110)])
def test_tick(end_tick: int, iterations: int):
    stats = UnitStats("test",1,0,0,0,0)
    config = SimulationConfig(32,100,0,1,stats,stats)
    state = GameState(Unit(stats,config.ranger_start_position),Unit(stats,config.chaser_start_position))
    environment = CombatEnvironment(config,state)
    for i in range(0,iterations):
        action = Action.WAIT
        environment.step(action, action)
    assert(end_tick == environment.state.tick)
    
@pytest.mark.parametrize("iterations,config,ranger_actions,chaser_actions",
                         [(0,SimulationConfig(),[],[]),
                          (5,SimulationConfig(),
                           [Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT],
                           [Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT])])
def test_reset(iterations: int, config: SimulationConfig, ranger_actions: list[Action], chaser_actions: list[Action]):
    assert(len(ranger_actions) == iterations)
    assert(len(chaser_actions) == iterations)
    state = GameState(Unit(config.ranger_stats, config.ranger_start_position), Unit(config.chaser_stats, config.chaser_start_position))
    environment = CombatEnvironment(config, state)
    for i in range(0, iterations):
        environment.step(ranger_actions[i], chaser_actions[i])
    environment.reset()
    assert(environment.state.outcome == Outcome.ONGOING)
    assert(environment.state.ranger.position == config.ranger_start_position)
    assert(environment.state.chaser.position == config.chaser_start_position)
    assert(environment.state.ranger.health == config.ranger_stats.max_health)
    assert(environment.state.chaser.health == config.chaser_stats.max_health)
    assert(environment.state.ranger.cooldown_remaining == 0)
    assert(environment.state.chaser.cooldown_remaining == 0)
    assert(environment.state.tick == 0)

@pytest.mark.parametrize("iterations,config,ranger_actions,chaser_actions,unitId,expected_observation",
                         [(0,SimulationConfig(),[],[],UnitId.RANGER, Observation(8,30,0,24,30,0,32,100)),
                          (5,SimulationConfig(),
                           [Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT],
                           [Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT],
                           UnitId.RANGER,
                           Observation(3,30,0,19,30,0,32,95))])
def test_observations(iterations: int, config: SimulationConfig, ranger_actions: list[Action], chaser_actions: list[Action], unitId: UnitId, expected_observation: Observation):
    assert(len(ranger_actions) == iterations)
    assert(len(chaser_actions) == iterations)
    state = GameState(Unit(config.ranger_stats, config.ranger_start_position), Unit(config.chaser_stats, config.chaser_start_position))
    environment = CombatEnvironment(config, state)
    for i in range(0, iterations):
        environment.step(ranger_actions[i], chaser_actions[i])
    observation = environment.observe(unitId)
    assert(observation.battlefield_size == expected_observation.battlefield_size)
    assert(observation.ticks_remaining == expected_observation.ticks_remaining)
    assert(observation.own_health == expected_observation.own_health)
    assert(observation.enemy_health == expected_observation.enemy_health)
    assert(observation.own_cooldown == expected_observation.own_cooldown)
    assert(observation.enemy_cooldown == expected_observation.enemy_cooldown)
    assert(observation.own_position == expected_observation.own_position)
    assert(observation.enemy_position == expected_observation.enemy_position)
    
@pytest.mark.parametrize("iterations,config,ranger_actions,chaser_actions,expected_outcome",
                         [(0,SimulationConfig(),[],[],Outcome.ONGOING),
                          (5,SimulationConfig(),
                           [Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT],
                           [Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT,Action.MOVE_LEFT],
                           Outcome.ONGOING),
                          (5,SimulationConfig(max_ticks=5),
                           [Action.WAIT,Action.WAIT,Action.WAIT,Action.WAIT,Action.WAIT],
                           [Action.WAIT,Action.WAIT,Action.WAIT,Action.WAIT,Action.WAIT],
                           Outcome.TIMEOUT),                          
                          ])
def test_outcome(iterations: int, config: SimulationConfig, ranger_actions: list[Action], chaser_actions: list[Action], expected_outcome: Outcome):
    assert(len(ranger_actions) == iterations)
    assert(len(chaser_actions) == iterations)
    state = GameState(Unit(config.ranger_stats, config.ranger_start_position), Unit(config.chaser_stats, config.chaser_start_position))
    environment = CombatEnvironment(config, state)
    for i in range(0, iterations):
        environment.step(ranger_actions[i], chaser_actions[i])
    assert(environment.state.outcome == expected_outcome)