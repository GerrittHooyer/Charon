from charon.simulation.environment import CombatEnvironment
from charon.simulation.config import SimulationConfig
from charon.simulation.state import GameState, Outcome, Observation, UnitId
from charon.simulation.unit import Unit, UnitStats
from charon.simulation.actions import Action
from charon.rendering.terminal import TerminalRenderer
import random

if __name__ == "__main__":
    config = SimulationConfig()
    environment = CombatEnvironment(
        config=config, 
        state=GameState(
            Unit(
                config.ranger_stats, 
                config.ranger_start_position), 
            Unit(
                config.chaser_stats, 
                config.chaser_start_position)))
    environment.reset()
    renderer = TerminalRenderer(environment=environment)
    actions = [Action.MOVE_LEFT, Action.MOVE_RIGHT, Action.ATTACK, Action.WAIT]

    outcomes = {
        Outcome.RANGER_WIN: 0,
        Outcome.CHASER_WIN: 0,
        Outcome.DRAW: 0,
        Outcome.TIMEOUT: 0
    }

    for _ in range(100):
        while not environment.is_finished:
            renderer.render()
            ranger_action = random.choice(actions)
            chaser_action = random.choice(actions)
            environment.step(ranger_action=ranger_action, chaser_action=chaser_action)    
        renderer.render()
        print(f"Simulation finished with outcome: {environment.state.outcome}")
        outcomes[environment.state.outcome] += 1
        environment.reset()
        renderer.reset()

    print("Simulation outcomes after 100 runs:")
    for outcome, count in outcomes.items():
        print(f"{outcome}: {count}")