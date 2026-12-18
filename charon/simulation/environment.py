from .config import SimulationConfig
from .state import GameState, Outcome, Observation, UnitId
from .actions import Action
from .unit import Unit, UnitStats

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
        if self.state.outcome == Outcome.ONGOING:     

            self._resolve_movement(
                ranger_action=ranger_action,
                chaser_action=chaser_action)
            self._resolve_attacks(
                ranger_action=ranger_action,
                chaser_action=chaser_action
            )
            self.state.tick = self.state.tick + 1 if self.state.tick < self.config.max_ticks else self.state.tick
            self._update_cooldown()
            self.state.outcome = self._determine_outcome()               
        return self.state.outcome

    def observe(self, unitId: UnitId) -> Observation:
        battlefield_size = self.config.battlefield_size
        ticks_remaining = self.config.max_ticks - self.state.tick
        own_unit = None
        enemy_unit = None
        if unitId == UnitId.RANGER:
            own_unit = self.state.ranger 
            enemy_unit = self.state.chaser           
        elif unitId == UnitId.CHASER:
            own_unit = self.state.chaser 
            enemy_unit = self.state.ranger       
        return Observation(
                    own_position=own_unit.position,
                    own_health=own_unit.health,
                    own_cooldown=own_unit.cooldown_remaining,
                    enemy_health=enemy_unit.health,
                    enemy_position=enemy_unit.position,
                    enemy_cooldown=enemy_unit.cooldown_remaining,
                    battlefield_size=battlefield_size,
                    ticks_remaining=ticks_remaining)
    
    def _resolve_movement(
        self, 
        ranger_action: Action, 
        chaser_action: Action):
        self._move_unit(self.state.ranger, self.state.chaser, ranger_action)
        self._move_unit(self.state.chaser, self.state.ranger, chaser_action)
    
    def _move_unit(self, movement_unit: Unit, enemy_unit: Unit, action: Action):        
        start_position = movement_unit.position
        enemy_position = enemy_unit.position
        if action == Action.MOVE_LEFT:
            intended_position = movement_unit.position - movement_unit.stats.movement_speed            
            enemy_in_path = start_position > enemy_position and intended_position <= enemy_position     
            movement_unit.position = max(intended_position, 0)
            movement_unit.position = movement_unit.position if not enemy_in_path else enemy_unit.position + 1
        elif action == Action.MOVE_RIGHT:
            intended_position = movement_unit.position + movement_unit.stats.movement_speed              
            enemy_in_path = start_position < enemy_position and intended_position >= enemy_position
            movement_unit.position = min(intended_position, self.config.battlefield_size - 1)          
            movement_unit.position = movement_unit.position if not enemy_in_path else enemy_unit.position - 1
    
    def _resolve_attacks(self,
        ranger_action: Action, 
        chaser_action: Action):
        self._perform_attack(self.state.ranger, self.state.chaser, ranger_action)
        self._perform_attack(self.state.chaser, self.state.ranger, chaser_action)
        
    
    def _perform_attack(self, attacking_unit: Unit, enemy_unit: Unit, action: Action):
        if action == Action.ATTACK:
            if attacking_unit.distance_to(enemy_unit) <= attacking_unit.stats.attack_range and attacking_unit.can_attack:
                enemy_unit.take_damage(attacking_unit.stats.attack_damage)
                attacking_unit.cooldown_remaining = attacking_unit.stats.attack_cooldown
                attacking_unit.just_attacked = True
    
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
        elif self.state.tick >= self.config.max_ticks:
            outcome = Outcome.TIMEOUT
        return outcome