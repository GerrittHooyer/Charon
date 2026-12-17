# Experiment 001 — Developing the Combat Simulator
## 2026-12-17

## Objective

The first thing that needs to be accomplished is creating the basic 1D simulation of combat.
We need to implement Unit classes (as in RTS units, the characters that the players move around and fight with), the environment, game states, actions and configurations.
We'll also need to set up a way for our agents to observe the world.

Once we're through with that, creating unit tests is the next step. We want to ensure that the classes we've created function as we expect, and automating this testing via PyTest is our best bet.
This way, once we start creating changes to our 1D environment, we can test that those changes still adhere to the rules of the environment as we envision it.

## Implementation

I built the following:

    1. A Unit Class, along with a UnitStats class. This is very generic right now, as there's no meaningful change in behaviour between our Ranger and Chaser units.

    2. An Action enumeration, so we have an easy reference to what we want our Units to do.

    3. A GameState class, that stores the current state of the simulation, including our ranger, chaser, the tick of the simulation, and the Outcome, which is another Enum covering all of our valid simulation outcomes. There is also a UnitId Enum to allow us to easily 'select' which unit we are interested in. It's very simple for now, as we only have 2 units in the entire simulation.
    
    4. An Observation class. This lives alongside the GameState, and will be the interface through which our agents see the world.
    
    5. A CombatEnvironment class, that controls moving the simulation forward and sets the rules of collision, attack resolution, cooldowns, and setting the outcome.
    
    6. A SimulationConfig class, that allows us to easily change the parameters of the simulation. Great for testing, and in the future, training the agents!
    
    7. Unit tests to make sure all of this stuff works. We want to be able to ensure that any changes we make to these classes conform to the expected behaviour we lay out in these tests.

## Problems encountered

I learned a lot about edge cases. Movement, ticks, and dealing with collision. Collision caused me my biggest troubles, and currently the simulation uses incredibly simple movement rules with a few strange methods.
For example, the chaser will block a ranger if the ranger attempts to move into the space the chaser occupies at the beginning of the tick, even if the chaser will end up moving away from this space by the end of the tick.
Conversely, the ranger is permissive, the chaser *can* move into the space occupied by the ranger at the start of the tick.
The ranger makes up for this by having priority should both attempt to move into the same space (though this would mean that the ranger is now in attack range of the chaser, so how beneficial this behaviour of the simulation is for the ranger remains to be seen).

## Lessons learned

I've learned a ton about PyTest, fixtures, parametrization of PyTests, and building a simulation with deterministic outcomes and behaviours. I've also brushed up on writing cleaner code, and while I'm sure what I have isn't perfect, I think it's pretty good relative to what I've written up to now.

## Next steps

The next steps are implementing an actual simulation, with a very simple agents. The Chaser will chase and attempt to attack the Ranger by observing the world around it, and the Ranger will attempt to kill the chaser with a pre-defined script of actions.

## References
[PyTest Documentation](https://docs.pytest.org/en/stable/index.html)

[Python Dataclass Documentation](https://docs.python.org/3/library/dataclasses.html)