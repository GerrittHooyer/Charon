from charon.simulation.environment import CombatEnvironment

class TerminalRenderer:
    def __init__(
            self,
            environment: CombatEnvironment):
        self._environment = environment
        self._frame = 0

    def reset(self):
        self._frame = 0

    def render(self):
        self._frame += 1
        print(self._generate_border())
        print(self._generate_battlefield()) 
        print(self._generate_stats())
        print(self._generate_border())
        print("\n")

    def _generate_battlefield(self):
        state = self._environment.state
        ranger = state.ranger
        chaser = state.chaser
        battlefield = "\n|"
        for i in range(self._environment.config.battlefield_size):
            if i == ranger.position:
                battlefield += 'R'
            elif i == chaser.position:
                battlefield += 'C'
            else:
                battlefield += '.'
        battlefield += '|'
        return battlefield

    def _generate_stats(self):
        state = self._environment.state
        ranger = state.ranger
        chaser = state.chaser
        stats = f"\nFrame: {self._frame}\n"
        stats += f"Ranger - Health: {ranger.health}, Cooldown Remaining: {ranger.cooldown_remaining}\n"
        stats += f"Chaser - Health: {chaser.health}, Cooldown Remaining: {chaser.cooldown_remaining}\n"
        return stats

    def _generate_border(self):
        return '=' * (self._environment.config.battlefield_size + 2)