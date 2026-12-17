import pytest
from charon.simulation.environment import CombatEnvironment
from charon.simulation.config import SimulationConfig
from charon.simulation.state import GameState, UnitId
from charon.simulation.unit import Unit, UnitStats
from charon.simulation.actions import Action

@pytest.mark.parametrize("starting_position,ending_position,unit_id,action,movement_speed", 
                          [
                                (0,1,UnitId.RANGER,Action.MOVE_RIGHT,1),
                                (1,0,UnitId.RANGER,Action.MOVE_LEFT,1),
                                (0,1,UnitId.CHASER,Action.MOVE_RIGHT,1),
                                (1,0,UnitId.CHASER,Action.MOVE_LEFT,1),
                                (10,10,UnitId.RANGER,Action.WAIT,1),
                                (0,5,UnitId.RANGER,Action.MOVE_RIGHT,5),
                                (5,0,UnitId.RANGER,Action.MOVE_LEFT,5)
                              ])
def test_movement(make_unit_stats, make_environment, starting_position: int, ending_position: int, unit_id: UnitId, action: Action, movement_speed: int):
    config = None
    if (unit_id == UnitId.RANGER):        
        config = SimulationConfig(ranger_start_position=starting_position,ranger_stats=make_unit_stats(movement_speed=movement_speed),chaser_stats=make_unit_stats())
    elif(unit_id == UnitId.CHASER):
        config = SimulationConfig(chaser_start_position=starting_position,ranger_stats=make_unit_stats(),chaser_stats=make_unit_stats(movement_speed=movement_speed))
    environment = make_environment(config)
    ranger_action = action if (unit_id == UnitId.RANGER) else Action.WAIT
    chaser_action = action if (unit_id == UnitId.CHASER) else Action.WAIT
    environment.step(ranger_action, chaser_action)    
    actual_position = environment.state.ranger.position if (unit_id == UnitId.RANGER) else environment.state.chaser.position
    assert actual_position == ending_position
    
@pytest.mark.parametrize("starting_position, ending_position, action, movement_speed",
                         [
                            (0,0,Action.MOVE_LEFT,1),
                            (31,31,Action.MOVE_RIGHT,1),
                            (0,0,Action.MOVE_LEFT,5),
                            (31,31,Action.MOVE_RIGHT,5),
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

@pytest.mark.parametrize("mover_starting_position,mover_ending_position,blocker_starting_position,blocker_ending_position,unit_id,action,movement_speed", 
                          [
                                (10,10,11,11,UnitId.RANGER,Action.MOVE_RIGHT,1),
                                (11,11,10,10,UnitId.RANGER,Action.MOVE_LEFT,1),
                                (10,10,11,11,UnitId.RANGER,Action.MOVE_RIGHT,5),
                                (11,11,10,10,UnitId.RANGER,Action.MOVE_LEFT,5),
                                (14,12,11,11,UnitId.RANGER,Action.MOVE_LEFT,5),
                                (10,13,14,14,UnitId.RANGER,Action.MOVE_RIGHT,5),
                                (10,10,11,11,UnitId.CHASER,Action.MOVE_RIGHT,1),
                                (11,11,10,10,UnitId.CHASER,Action.MOVE_LEFT,1),
                                (10,10,11,11,UnitId.CHASER,Action.MOVE_RIGHT,5),
                                (11,11,10,10,UnitId.CHASER,Action.MOVE_LEFT,5),
                              ])  
def test_collision(make_unit_stats, make_environment, mover_starting_position: int, mover_ending_position: int, blocker_starting_position:int, blocker_ending_position: int, unit_id: UnitId, action: Action, movement_speed: int):
    config = None
    if (unit_id == UnitId.RANGER):        
        config = SimulationConfig(
            ranger_start_position=mover_starting_position,
            chaser_start_position=blocker_starting_position,
            ranger_stats=make_unit_stats(movement_speed=movement_speed),
            chaser_stats=make_unit_stats())
    elif(unit_id == UnitId.CHASER):
        config = SimulationConfig(
            ranger_start_position=blocker_starting_position,
            chaser_start_position=mover_starting_position,
            ranger_stats=make_unit_stats(),
            chaser_stats=make_unit_stats(movement_speed=movement_speed))
    environment = make_environment(config)
    ranger_action = action if (unit_id == UnitId.RANGER) else Action.WAIT
    chaser_action = action if (unit_id == UnitId.CHASER) else Action.WAIT
    environment.step(ranger_action, chaser_action)    
    mover_actual_position = environment.state.ranger.position if (unit_id == UnitId.RANGER) else environment.state.chaser.position
    blocker_actual_position = environment.state.chaser.position if (unit_id == UnitId.RANGER) else environment.state.ranger.position
    assert(mover_actual_position == mover_ending_position)
    assert(blocker_actual_position == blocker_ending_position)

@pytest.mark.parametrize("ranger_start_position,ranger_end_position,chaser_start_position,chaser_end_position,ranger_action,chaser_action,ranger_movement_speed,chaser_movement_speed",
                         [(5,10,20,15,Action.MOVE_RIGHT,Action.MOVE_LEFT,5,5),
                          (5,5,6,7,Action.MOVE_RIGHT,Action.MOVE_RIGHT,1,1),
                          (5,4,6,5,Action.MOVE_LEFT,Action.MOVE_LEFT,1,1),
                          (5,6,7,7,Action.MOVE_RIGHT,Action.MOVE_LEFT,1,1),
                          (5,5,6,6,Action.MOVE_RIGHT,Action.MOVE_LEFT,1,1)])
def test_simultaneous_movement(make_unit_stats, make_environment, ranger_start_position:int, ranger_end_position:int, chaser_start_position:int, chaser_end_position:int, ranger_action:Action, chaser_action:Action, ranger_movement_speed: int, chaser_movement_speed:int):
    config = SimulationConfig(
        ranger_start_position=ranger_start_position,
        chaser_start_position=chaser_start_position,
        ranger_stats=make_unit_stats(movement_speed=ranger_movement_speed),
        chaser_stats=make_unit_stats(movement_speed=chaser_movement_speed))
    environment = make_environment(config)
    environment.step(ranger_action, chaser_action)
    ranger_position = environment.state.ranger.position
    chaser_position = environment.state.chaser.position
    assert(ranger_position == ranger_end_position)
    assert(chaser_position == chaser_end_position)