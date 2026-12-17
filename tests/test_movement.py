import pytest
from charon.simulation.environment import CombatEnvironment
from charon.simulation.config import SimulationConfig
from charon.simulation.state import GameState, UnitId
from charon.simulation.unit import Unit, UnitStats
from charon.simulation.actions import Action

@pytest.mark.parametrize("starting_position,ending_position,unitId,action,movement_speed", 
                          [
                                # Valid Tests
                                # Check that both unit types can move both left and right
                                (0,1,UnitId.RANGER,Action.MOVE_RIGHT,1),
                                (1,0,UnitId.RANGER,Action.MOVE_LEFT,1),
                                (0,1,UnitId.CHASER,Action.MOVE_RIGHT,1),
                                (1,0,UnitId.CHASER,Action.MOVE_LEFT,1),
                                # Test that the movement speed stat works
                                (0,5,UnitId.RANGER,Action.MOVE_RIGHT,5),
                                (5,0,UnitId.RANGER,Action.MOVE_LEFT,5)
                              ])
def test_movement(make_unit_stats, make_environment, starting_position: int, ending_position: int, unitId: UnitId, action: Action, movement_speed: int):
    config = None
    if (unitId == UnitId.RANGER):        
        config = SimulationConfig(ranger_start_position=starting_position,ranger_stats=make_unit_stats(movement_speed=movement_speed),chaser_stats=make_unit_stats())
    elif(unitId == UnitId.CHASER):
        config = SimulationConfig(chaser_start_position=starting_position,ranger_stats=make_unit_stats(),chaser_stats=make_unit_stats(movement_speed=movement_speed))
    environment = make_environment(config)
    ranger_action = action if (unitId == UnitId.RANGER) else Action.WAIT
    chaser_action = action if (unitId == UnitId.CHASER) else Action.WAIT
    environment.step(ranger_action, chaser_action)    
    actual_position = environment.state.ranger.position if (unitId == UnitId.RANGER) else environment.state.chaser.position
    assert actual_position == ending_position
    
@pytest.mark.parametrize("starting_position, ending_position, action, movement_speed",
                         [
                            (0,0,Action.MOVE_LEFT,1),
                            (31,31,Action.MOVE_RIGHT,1)
                            (0,0,Action.MOVE_LEFT,5),
                            (31,31,Action.MOVE_RIGHT,5)
                            (4,0,Action.MOVE_LEFT,5),
                            (27,31,Action.MOVE_RIGHT,5)
                         ])
def test_boundary(make_unit_stats, make_environment, starting_position: int, ending_position:int, action: Action, movement_speed:int):
    config = SimulationConfig(ranger_start_position=starting_position,ranger_stats=make_unit_stats(movement_speed=movement_speed),chaser_stats=make_unit_stats())
    environment = make_environment(config)
    ranger_action = action
    chaser_action = Action.WAIT
    environment.step(ranger_action, chaser_action)
    assert environment.state.ranger.position == ending_position

@pytest.mark.parametrize("mover_starting_position,mover_ending_position,blocker_starting_position,blocker_ending_position,unitId,action,ranger_stats,chaser_stats", 
                          [
                                (10,10,11,11,UnitId.RANGER,Action.MOVE_RIGHT,UnitStats("Ranger",30,1,1,1,1),UnitStats("Chaser",30,1,1,1,1)),
                                (11,11,10,10,UnitId.RANGER,Action.MOVE_LEFT,UnitStats("Ranger",30,1,1,1,1),UnitStats("Chaser",30,1,1,1,1)),
                                (10,10,11,11,UnitId.CHASER,Action.MOVE_RIGHT,UnitStats("Ranger",30,1,1,1,1),UnitStats("Chaser",30,1,1,1,1)),
                                (11,11,10,10,UnitId.CHASER,Action.MOVE_LEFT,UnitStats("Ranger",30,1,1,1,1),UnitStats("Chaser",30,1,1,1,1)),
                              ])  
def test_collision(mover_starting_position: int, mover_ending_position: int, blocker_starting_position:int, blocker_ending_position: int, unitId: UnitId, action: Action, ranger_stats: UnitStats, chaser_stats: UnitStats):
    config = None
    if (unitId == UnitId.RANGER):        
        config = SimulationConfig(32,100,mover_starting_position,blocker_starting_position,ranger_stats,chaser_stats)
    elif(unitId == UnitId.CHASER):
        config = SimulationConfig(32,100,blocker_starting_position,mover_starting_position,ranger_stats,chaser_stats)
    state = GameState(Unit(config.ranger_stats,config.ranger_start_position), Unit(config.chaser_stats, config.chaser_start_position))
    environment = CombatEnvironment(config, state)
    ranger_action = action if (unitId == UnitId.RANGER) else Action.WAIT
    chaser_action = action if (unitId == UnitId.CHASER) else Action.WAIT
    environment.step(ranger_action, chaser_action)    
    mover_actual_position = environment.state.ranger.position if (unitId == UnitId.RANGER) else environment.state.chaser.position
    blocker_actual_position = environment.state.chaser.position if (unitId == UnitId.RANGER) else environment.state.ranger.position
    assert(mover_actual_position == mover_ending_position)
    assert(blocker_actual_position == blocker_ending_position)