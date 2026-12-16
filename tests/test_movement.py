import pytest
from charon.simulation.environment import CombatEnvironment
from charon.simulation.config import SimulationConfig
from charon.simulation.state import GameState, UnitId
from charon.simulation.unit import Unit, UnitStats
from charon.simulation.actions import Action

@pytest.mark.parametrize("starting_position,ending_position,unitId,action", 
                          [
                                # Valid Tests
                                (0,1,UnitId.RANGER,Action.MOVE_RIGHT),
                                (1,0,UnitId.RANGER,Action.MOVE_LEFT),
                                (3,4,UnitId.RANGER,Action.MOVE_RIGHT),
                                (4,3,UnitId.RANGER,Action.MOVE_LEFT),
                                (0,1,UnitId.CHASER,Action.MOVE_RIGHT),
                                (1,0,UnitId.CHASER,Action.MOVE_LEFT),
                                (3,4,UnitId.CHASER,Action.MOVE_RIGHT),
                                (4,3,UnitId.CHASER,Action.MOVE_LEFT),
                                (0,1,UnitId.RANGER,Action.MOVE_RIGHT),
                                # Boundary Tests
                                (31,31,UnitId.RANGER,Action.MOVE_RIGHT),
                                (0,0,UnitId.RANGER,Action.MOVE_LEFT),
                                (31,31,UnitId.CHASER,Action.MOVE_RIGHT),
                                (0,0,UnitId.CHASER,Action.MOVE_LEFT),
                              ])
def test_movement(starting_position: int, ending_position: int, unitId: UnitId, action: Action):
    ranger_stats = UnitStats("Ranger",30,1,1,1,1)
    chaser_stats = UnitStats("Chaser",30,1,1,1,1)
    config = None
    if (unitId == UnitId.RANGER):        
        config = SimulationConfig(32,100,starting_position,24,ranger_stats,chaser_stats)
    elif(unitId == UnitId.CHASER):
        config = SimulationConfig(32,100,24,starting_position,ranger_stats,chaser_stats)
    state = GameState(Unit(config.ranger_stats,config.ranger_start_position), Unit(config.chaser_stats, config.chaser_start_position))
    environment = CombatEnvironment(config, state)
    ranger_action = action if (unitId == UnitId.RANGER) else Action.WAIT
    chaser_action = action if (unitId == UnitId.CHASER) else Action.WAIT
    environment.step(ranger_action, chaser_action)    
    actual_position = environment.state.ranger.position if (unitId == UnitId.RANGER) else environment.state.chaser.position
    assert(actual_position == ending_position)