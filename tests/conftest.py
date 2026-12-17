import pytest
from charon.simulation.environment import CombatEnvironment
from charon.simulation.config import SimulationConfig
from charon.simulation.state import GameState
from charon.simulation.unit import Unit, UnitStats

@pytest.fixture
def unit_stats(make_unit_stats):
    return make_unit_stats()
    
@pytest.fixture
def make_unit_stats():
    def _make_unit_stats(
        name="Test Unit",
        max_health=30,
        attack_damage=1,
        attack_range=2,
        attack_cooldown=3,
        movement_speed=4
        ) -> UnitStats:
        return UnitStats(
            name,
            max_health,
            attack_damage,
            attack_range,
            attack_cooldown,
            movement_speed)
    return _make_unit_stats

@pytest.fixture
def unit(make_unit) -> Unit:
    return make_unit(0)

@pytest.fixture
def make_unit(unit_stats: UnitStats):
    def _make_unit(position: int) -> Unit:
        return Unit(unit_stats, position)
    return _make_unit

@pytest.fixture
def make_environment():
    def _make_environment(config: SimulationConfig) -> CombatEnvironment:
        state = GameState(Unit(config.ranger_stats,config.ranger_start_position),Unit(config.chaser_stats, config.chaser_start_position))
        return CombatEnvironment(config, state)
    return _make_environment

@pytest.fixture
def environment(make_environment) -> CombatEnvironment:
    config = SimulationConfig()
    return make_environment(config)