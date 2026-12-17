import pytest
from charon.simulation.environment import CombatEnvironment
from charon.simulation.config import SimulationConfig
from charon.simulation.state import GameState, Outcome, Observation, UnitId
from charon.simulation.unit import Unit, UnitStats
from charon.simulation.actions import Action

@pytest.fixture
def make_environment(config: SimulationConfig):
    def _make_environment(config: SimulationConfig) -> CombatEnvironment:
        state = GameState(Unit(config.ranger_stats,config.ranger_start_position),Unit(config.chaser_stats, config.chaser_start_position))
        return CombatEnvironment(config, state)
    return _make_environment

@pytest.fixture
def environment(make_environment) -> CombatEnvironment:
    config = SimulationConfig()
    return make_environment(config)


@pytest.mark.parametrize("max_ticks,iterations,expected_tick",
                         [(0,0,0),
                          (1,1,1),
                          (100,1,1),
                          (100,99,99),
                          (100,100,100),
                          (100,110,100)])
def test_tick(make_environment, max_ticks: int, iterations: int, expected_tick):
    config = SimulationConfig(max_ticks)
    environment = make_environment(config)
    for _ in range(iterations):
        action = Action.WAIT
        environment.step(action, action)
    assert environment.state.tick == expected_tick

@pytest.mark.parametrize("action_pairs",
                         [([]),
                          ([(Action.WAIT, Action.WAIT), (Action.WAIT, Action.WAIT), (Action.WAIT, Action.WAIT), (Action.WAIT, Action.WAIT), (Action.WAIT, Action.WAIT)])])
def test_reset(environment, action_pairs: list[(Action, Action)]):
    for actions in action_pairs:
        environment.step(actions[0], actions[1])
    environment.reset()
    assert(environment.state.outcome == Outcome.ONGOING)
    assert(environment.state.ranger.position == environment.config.ranger_start_position)
    assert(environment.state.chaser.position == environment.config.chaser_start_position)
    assert(environment.state.ranger.health == environment.config.ranger_stats.max_health)
    assert(environment.state.chaser.health == environment.config.chaser_stats.max_health)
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
    assert observation == expected_observation
    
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
    

