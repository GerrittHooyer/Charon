from config import SimulationConfig
from state import GameState, Outcome, Observation
from actions import Action
from unit import Unit, UnitStats

class CombatEnvironment:
    def __init__(
            self,
            config : SimulationConfig,
            state : GameState):
        self.config = config
        self.state = state

    @property
    def is_finished(self) -> bool:
        return self.state.outcome != Outcome.ONGOING or self.state.outcome != Outcome.TIMEOUT

    def reset(self) -> None:
        ranger = Unit(self.config.ranger_stats, self.config.ranger_start_position)
        chaser = Unit(self.config.chaser_stats, self.config.chaser_start_position)
        self.state = GameState(ranger=ranger, chaser=chaser)

    def step(
        self,
        ranger_action: Action, 
        chaser_action: Action) -> Outcome:
        self._resolve_movement(
            ranger_action=ranger_action,
            chaser_action=chaser_action)
        self._resolve_attacks(
            ranger_action=ranger_action,
            chaser_action=chaser_action
        )
        self._update_cooldown()
        return self._determine_outcome()

    def observe(self) -> Observation:
        return Observation()
    
    def _resolve_movement(
        self, 
        ranger_action: Action, 
        chaser_action: Action):
        return
    
    def _resolve_attacks(self,
        ranger_action: Action, 
        chaser_action: Action):
        return
    
    def _update_cooldown(self):
        self.state.ranger.tick_cooldown()
        self.state.chaser.tick_cooldown()
        return
    
    def _determine_outcome(self) -> Outcome:
        outcome = Outcome.ONGOING
        if (self.state.ranger.is_alive == False and self.state.chaser.is_alive == False):
            outcome = Outcome.DRAW
        elif (self.state.ranger.is_alive == False):
            outcome = Outcome.CHASER_WIN
        elif (self.state.chaser.is_alive == False):
            outcome = Outcome.RANGER_WIN
        return outcome