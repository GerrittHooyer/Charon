from config import SimulationConfig
from state import GameState, Outcome, Observation, UnitId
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
        return self.state.outcome != Outcome.ONGOING

    def reset(self) -> None:
        ranger = Unit(self.config.ranger_stats, self.config.ranger_start_position)
        chaser = Unit(self.config.chaser_stats, self.config.chaser_start_position)
        self.state = GameState(ranger=ranger, chaser=chaser)

    def step(
        self,
        ranger_action: Action, 
        chaser_action: Action) -> Outcome:        
        self._update_cooldown()
        self._resolve_movement(
            ranger_action=ranger_action,
            chaser_action=chaser_action)
        self._resolve_attacks(
            ranger_action=ranger_action,
            chaser_action=chaser_action
        )
        self.state.outcome = self._determine_outcome()
        return self.state.outcome()

    def observe(self, unitId: UnitId) -> Observation:
        observation = Observation()
        battlefield_size = self.config.battlefield_size
        ticks_remaining = self.config.max_ticks - self.state.tick
        if unitId == UnitId.RANGER:
            observation = Observation(
                own_position=self.state.ranger.position,
                own_health=self.state.ranger.health,
                own_cooldown=self.state.ranger.cooldown_remaining,
                enemy_health=self.state.chaser.health,
                enemy_position=self.state.chaser.position,
                enemy_cooldown=self.state.chaser.cooldown_remaining,
                battlefield_size=battlefield_size,
                ticks_remaining=ticks_remaining
            )
        elif unitId == UnitId.CHASER:
            observation = Observation(
                own_position=self.state.chaser.position,
                own_health=self.state.chaser.health,
                own_cooldown=self.state.chaser.cooldown_remaining,
                enemy_health=self.state.ranger.health,
                enemy_position=self.state.ranger.position,
                enemy_cooldown=self.state.ranger.cooldown_remaining,
                battlefield_size=battlefield_size,
                ticks_remaining=ticks_remaining)        
        return observation
    
    def _resolve_movement(
        self, 
        ranger_action: Action, 
        chaser_action: Action):
        self._move_unit(self.state.ranger, self.state.chaser, ranger_action)
        self._move_unit(self.state.chaser, self.state.ranger, chaser_action)
    
    def _move_unit(self, movement_unit: Unit, enemy_unit: Unit, action: Action):
        if action == Action.MOVE_LEFT:
            movement_unit.position = movement_unit.position - 1 if movement_unit.position > 0 else 1
            movement_unit.position = movement_unit.position if movement_unit.position != enemy_unit.position else movement_unit.position + 1
        elif action == Action.MOVE_RIGHT:
            movement_unit.position = movement_unit.position + 1 if movement_unit.position <= self.config.battlefield_size else self.config.battlefield_size
            movement_unit.position = movement_unit.position if movement_unit.position != enemy_unit.position else movement_unit.position - 1
    
    def _resolve_attacks(self,
        ranger_action: Action, 
        chaser_action: Action):
        self._perform_attack(self.state.ranger, self.state.chaser, ranger_action)
        self._perform_attack(self.state.chaser, self.state.ranger, chaser_action)
        
    
    def _perform_attack(self, attacking_unit: Unit, enemy_unit: Unit, action: Action):
        if action == Action.ATTACK:
            if attacking_unit.distance_to(self.state.chaser) < attacking_unit.stats.attack_range and attacking_unit.can_attack:
                enemy_unit.take_damage(attacking_unit.stats.attack_damage)
                attacking_unit.cooldown_remaining = attacking_unit.stats.attack_cooldown
    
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