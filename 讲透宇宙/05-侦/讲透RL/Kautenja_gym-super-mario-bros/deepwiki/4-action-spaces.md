<!-- source: DeepWiki mcp.deepwiki.com · repo Kautenja/gym-super-mario-bros · page 4 Action Spaces · fetched 2026-12-07 -->

# Action Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_super_mario_bros/actions.py](gym_super_mario_bros/actions.py)
- [gym_super_mario_bros/smb_random_stages_env.py](gym_super_mario_bros/smb_random_stages_env.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope
This document explains the action spaces available in gym-super-mario-bros and how to use them. Action spaces define the set of possible button combinations (actions) that an agent can take when interacting with Super Mario Bros environments. Understanding these action spaces is essential for developing effective reinforcement learning agents.

For information about the environments themselves, see [Core Environment Architecture](#3).

## NES Controller and Default Action Space

The NES controller has 8 buttons: A, B, SELECT, START, UP, DOWN, LEFT, RIGHT. By default, the environment uses the full NES action space of 2^8 = 256 discrete actions (all possible button combinations).

However, many of these combinations are either not useful or counterproductive for playing Super Mario Bros (like pressing LEFT and RIGHT simultaneously). To address this, gym-super-mario-bros provides predefined action sets that constrain the full action space to more manageable subsets.

Title: NES Controller Button Layout
```mermaid
graph TD
    Controller["NES Controller"]
    Controller --> A["A Button (Jump)"]
    Controller --> B["B Button (Run/Fire)"]
    Controller --> SELECT["SELECT Button"]
    Controller --> START["START Button"]
    Controller --> DPad["Directional Pad"]
    DPad --> UP["UP"]
    DPad --> DOWN["DOWN"]
    DPad --> LEFT["LEFT"]
    DPad --> RIGHT["RIGHT"]
```

Sources: [gym_super_mario_bros/actions.py]()

## Predefined Action Sets

The module `gym_super_mario_bros.actions` defines three predefined action sets with increasing complexity:

### RIGHT_ONLY

This most basic action set allows only movement to the right, jumping, and running. It's ideal for basic tasks where the agent only needs to move right:

| Action Index | Button Combination | Description |
|--------------|-------------------|-------------|
| 0 | NOOP | No buttons pressed |
| 1 | RIGHT | Move right |
| 2 | RIGHT + A | Jump right |
| 3 | RIGHT + B | Run right |
| 4 | RIGHT + A + B | Jump while running right |

Sources: [gym_super_mario_bros/actions.py:5-11]()

### SIMPLE_MOVEMENT

Extends RIGHT_ONLY by adding the ability to move left and jump in place:

| Action Index | Button Combination | Description |
|--------------|-------------------|-------------|
| 0 | NOOP | No buttons pressed |
| 1 | RIGHT | Move right |
| 2 | RIGHT + A | Jump right |
| 3 | RIGHT + B | Run right |
| 4 | RIGHT + A + B | Jump while running right |
| 5 | A | Jump in place |
| 6 | LEFT | Move left |

Sources: [gym_super_mario_bros/actions.py:15-23]()

### COMPLEX_MOVEMENT

The most comprehensive action set, adding the ability to move left while jumping/running, and adding up/down movements:

| Action Index | Button Combination | Description |
|--------------|-------------------|-------------|
| 0 | NOOP | No buttons pressed |
| 1 | RIGHT | Move right |
| 2 | RIGHT + A | Jump right |
| 3 | RIGHT + B | Run right |
| 4 | RIGHT + A + B | Jump while running right |
| 5 | A | Jump in place |
| 6 | LEFT | Move left |
| 7 | LEFT + A | Jump left |
| 8 | LEFT + B | Run left |
| 9 | LEFT + A + B | Jump while running left |
| 10 | DOWN | Duck |
| 11 | UP | Look up |

Sources: [gym_super_mario_bros/actions.py:27-40]()

Title: Action Space Hierarchy
```mermaid
graph TD
    FullSpace["Full NES Action Space (256 actions)"]
    FullSpace --> RightOnly["RIGHT_ONLY (5 actions)"]
    FullSpace --> SimpleMovement["SIMPLE_MOVEMENT (7 actions)"]
    FullSpace --> ComplexMovement["COMPLEX_MOVEMENT (12 actions)"]
    
    RightOnly --> |"subset of"| SimpleMovement
    SimpleMovement --> |"subset of"| ComplexMovement
    
    subgraph "RightOnlyActions"
        RO1["0: NOOP"]
        RO2["1: RIGHT"]
        RO3["2: RIGHT+A"]
        RO4["3: RIGHT+B"]
        RO5["4: RIGHT+A+B"]
    end
    
    RightOnly --- RO1
    RightOnly --- RO2
    RightOnly --- RO3
    RightOnly --- RO4
    RightOnly --- RO5
    
    subgraph "AddedInSimpleMovement"
        SM1["5: A"]
        SM2["6: LEFT"]
    end
    
    SimpleMovement --- SM1
    SimpleMovement --- SM2
    
    subgraph "AddedInComplexMovement"
        CM1["7: LEFT+A"]
        CM2["8: LEFT+B"]
        CM3["9: LEFT+A+B"]
        CM4["10: DOWN"]
        CM5["11: UP"]
    end
    
    ComplexMovement --- CM1
    ComplexMovement --- CM2
    ComplexMovement --- CM3
    ComplexMovement --- CM4
    ComplexMovement --- CM5
```

Sources: [gym_super_mario_bros/actions.py]()

## Using Action Spaces with JoypadSpace

To use one of these predefined action sets, you need to wrap your environment with the `JoypadSpace` wrapper from the nes-py package. This wrapper converts discrete action indices to the corresponding NES controller button combinations.

```python
from nes_py.wrappers import JoypadSpace
import gym_super_mario_bros
from gym_super_mario_bros.actions import SIMPLE_MOVEMENT

# Create the environment
env = gym_super_mario_bros.make('SuperMarioBros-v0')
# Apply the JoypadSpace wrapper with the chosen action set
env = JoypadSpace(env, SIMPLE_MOVEMENT)

# Now env.action_space is a Discrete space with 7 actions
done = True
for step in range(5000):
    if done:
        state = env.reset()
    # Take a random action from the wrapped action space
    state, reward, done, info = env.step(env.action_space.sample())
    env.render()
env.close()
```

After wrapping, the environment's `action_space` becomes a `gym.spaces.Discrete` space with `n` equal to the length of the chosen action set. When you call `env.step(action_index)`, the wrapper converts the index to the corresponding button combination.

Title: Action Spaces System Architecture
```mermaid
graph TD
    Agent["RL Agent"]
    Agent -->|"calls step(action_index)"| JoypadWrapper["JoypadSpace Wrapper"]
    
    JoypadWrapper -->|"wraps"| Env["SuperMarioBrosEnv"]
    
    ActionModule["gym_super_mario_bros.actions"]
    ActionModule -->|"provides"| RIGHT_ONLY["RIGHT_ONLY[]"]
    ActionModule -->|"provides"| SIMPLE_MOVEMENT["SIMPLE_MOVEMENT[]"]
    ActionModule -->|"provides"| COMPLEX_MOVEMENT["COMPLEX_MOVEMENT[]"]
    
    JoypadWrapper -->|"uses"| ActionSet["Selected Action Set\n(e.g., SIMPLE_MOVEMENT)"]
    RIGHT_ONLY -->|"can be selected as"| ActionSet
    SIMPLE_MOVEMENT -->|"can be selected as"| ActionSet
    COMPLEX_MOVEMENT -->|"can be selected as"| ActionSet
    
    JoypadWrapper -->|"converts action_index to\nbutton combination"| Buttons["NES Controller Buttons"]
    Buttons -->|"sent to"| Emulator["nes-py Emulator"]
    Emulator -->|"processes game state"| Env
    Env -->|"returns state, reward, done, info"| Agent
```

Sources: [README.md:42-50](), [gym_super_mario_bros/smb_random_stages_env.py:18-20]()

## Action Space Flow During Execution

When using a wrapped environment, the action flow works as follows:

1. The agent selects an `action_index` (e.g., 2 for "RIGHT + A" in SIMPLE_MOVEMENT)
2. The agent calls `env.step(action_index)`
3. The `JoypadSpace` wrapper converts the index to the corresponding button combination
4. The button combination is sent to the underlying NES emulator
5. The emulator processes the input and advances the game state
6. The new state, reward, done flag, and info dictionary are returned to the agent

Title: Action Space Execution Flow
```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant JoypadSpace as "JoypadSpace Wrapper"
    participant Actions as "gym_super_mario_bros.actions"
    participant Env as "SuperMarioBrosEnv"
    participant Emulator as "nes-py Emulator"

    Agent->>JoypadSpace: env.step(action_index)
    JoypadSpace->>Actions: Look up button combination
    Actions-->>JoypadSpace: Return button combination
    JoypadSpace->>Env: Forward button combination
    Env->>Emulator: Pass input to emulator
    Emulator->>Emulator: Process game frame
    Emulator-->>Env: Return updated game state
    Env->>Env: Calculate reward
    Env-->>JoypadSpace: Return state, reward, done, info
    JoypadSpace-->>Agent: Return state, reward, done, info
```

Sources: [README.md:42-63]()

## Choosing an Action Space

When developing a reinforcement learning agent for Super Mario Bros, the choice of action space impacts both learning efficiency and the agent's capabilities:

- **RIGHT_ONLY**: Best for simple tasks where the agent only needs to move right, like basic level completion. Provides fastest learning due to the smallest action space.

- **SIMPLE_MOVEMENT**: Good for most standard Mario levels where some backtracking might be needed. This is a good default choice that balances simplicity with capability.

- **COMPLEX_MOVEMENT**: Necessary for advanced techniques and complex levels. Provides the most flexibility but may require longer training times due to the larger action space.

Most research papers using this environment opt for either SIMPLE_MOVEMENT or COMPLEX_MOVEMENT, as they provide a good balance between action space size and agent capabilities.

Sources: [README.md:42-46](), [gym_super_mario_bros/actions.py]()

---

