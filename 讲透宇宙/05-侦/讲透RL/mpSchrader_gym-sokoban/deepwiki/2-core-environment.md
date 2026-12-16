<!-- source: DeepWiki mcp.deepwiki.com · repo mpSchrader/gym-sokoban · page 2 Core Environment · fetched 2026-12-07 -->

# Core Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Human_Playing_Commandline.py](examples/Human_Playing_Commandline.py)
- [gym_sokoban/__init__.py](gym_sokoban/__init__.py)
- [gym_sokoban/envs/__init__.py](gym_sokoban/envs/__init__.py)
- [gym_sokoban/envs/sokoban_env.py](gym_sokoban/envs/sokoban_env.py)

</details>



The Core Environment in gym-sokoban is the foundation of all Sokoban variants implemented in this package. This page documents the `SokobanEnv` class, which serves as the base class for all environment variations and implements the OpenAI Gym interface. It provides the essential functionality for room generation, game mechanics, reward calculation, and rendering.

For specific information about environment interfaces (actions, observations, rewards), see [Environment Interface](#2.1). For details about room generation, see [Room Generation](#2.2). For information about the rendering system, see [Rendering System](#2.3).

## Environment Class Structure

```mermaid
classDiagram
    class "SokobanEnv" {
        +room_state: numpy.ndarray
        +room_fixed: numpy.ndarray
        +player_position: numpy.ndarray
        +boxes_on_target: int
        +num_env_steps: int
        +__init__(dim_room, max_steps, num_boxes, num_gen_steps, reset)
        +step(action, observation_mode): observation, reward, done, info
        +reset(second_player, render_mode): observation
        +render(mode, close, scale): image/boolean
        +get_image(mode, scale): image
        +close()
        +seed(seed): list
        -_push(action): moved_player, moved_box
        -_move(action): moved_player
        -_calc_reward()
        -_check_if_done(): boolean
        -_check_if_all_boxes_on_target(): boolean
        -_check_if_maxsteps(): boolean
    }
```

Sources: [gym_sokoban/envs/sokoban_env.py:10-266]()

## Initialization and Configuration

The `SokobanEnv` class initializes with several configurable parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `dim_room` | (10, 10) | Dimensions of the room (height, width) |
| `max_steps` | 120 | Maximum number of steps per episode |
| `num_boxes` | 4 | Number of boxes in the environment |
| `num_gen_steps` | None | Number of steps for room generation (defaults to 1.7 * (height + width)) |
| `reset` | True | Whether to initialize the room upon creation |

The environment also defines a reward structure:

| Reward Component | Value | Description |
|------------------|-------|-------------|
| `penalty_for_step` | -0.1 | Small penalty for each step to encourage efficiency |
| `penalty_box_off_target` | -1 | Penalty when a box moves off a target |
| `reward_box_on_target` | 1 | Reward when a box moves onto a target |
| `reward_finished` | 10 | Reward for completing the puzzle |

Sources: [gym_sokoban/envs/sokoban_env.py:16-49]()

## Action and Observation Spaces

The Sokoban environment supports 9 discrete actions:

```mermaid
graph TD
    subgraph "ACTION_LOOKUP"
        A0["0: no operation"]
        A1["1: push up"]
        A2["2: push down"]
        A3["3: push left"]
        A4["4: push right"]
        A5["5: move up"]
        A6["6: move down"]
        A7["7: move left"]
        A8["8: move right"]
    end
```

The observation space is a Box space containing RGB images of dimensions (`dim_room[0] * 16`, `dim_room[1] * 16`, `3`).

Sources: [gym_sokoban/envs/sokoban_env.py:272-282](), [gym_sokoban/envs/sokoban_env.py:42-45]()

## Core Game Loop

```mermaid
sequenceDiagram
    participant "Agent" as A
    participant "SokobanEnv" as E
    participant "Room State" as R
    
    A->>E: env = gym.make("Sokoban-v0")
    A->>E: observation = env.reset()
    
    loop Until done
        A->>E: action = agent.decide(observation)
        E->>E: step(action)
        
        alt action == 0
            Note over E: No operation
        else action < 5
            E->>E: _push(action)
            E->>R: Update room state (push box if possible)
        else action ≥ 5
            E->>E: _move(action)
            E->>R: Update room state (player movement)
        end
        
        E->>E: _calc_reward()
        E->>E: _check_if_done()
        E->>E: render(observation_mode)
        E-->>A: observation, reward, done, info
    end
    
    A->>E: env.close()
```

Sources: [gym_sokoban/envs/sokoban_env.py:55-92](), [examples/Human_Playing_Commandline.py:63-90]()

## Room State Representation

The `SokobanEnv` class uses two main arrays to represent the game state:

1. `room_fixed`: Represents the static elements (walls, targets)
2. `room_state`: Represents the dynamic elements (player, boxes)

```mermaid
graph TD
    subgraph "Room State Values"
        V0["0: Wall"]
        V1["1: Empty Space"]
        V2["2: Target"]
        V3["3: Box on Target"]
        V4["4: Box"]
        V5["5: Player"]
    end
```

During initialization and reset, these arrays are populated by the `generate_room` function, which creates a solvable Sokoban puzzle.

Sources: [gym_sokoban/envs/sokoban_env.py:204-218]()

## Game Mechanics

### Movement and Pushing

The environment implements two key mechanics:

1. **Movement** (`_move`): Moves the player to an adjacent empty space
2. **Pushing** (`_push`): Attempts to push a box in the direction of movement

```mermaid
flowchart TD
    Start["step(action)"] --> ActionType{{"Action type?"}}
    
    ActionType -->|"0 (no-op)"| NoOp["No change to state"]
    ActionType -->|"1-4 (push)"| PushAttempt["_push(action)"]
    ActionType -->|"5-8 (move)"| MoveAttempt["_move(action)"]
    
    PushAttempt --> BoxAhead{"Box ahead?"}
    BoxAhead -->|"Yes"| SpaceAfterBox{"Empty space after box?"}
    BoxAhead -->|"No"| MoveAttempt
    
    SpaceAfterBox -->|"Yes"| PushBox["Move player & box"]
    SpaceAfterBox -->|"No"| NoOp
    
    MoveAttempt --> SpaceAhead{"Empty space ahead?"}
    SpaceAhead -->|"Yes"| MovePlayer["Move player"]
    SpaceAhead -->|"No"| NoOp
    
    PushBox --> Reward["_calc_reward()"]
    MovePlayer --> Reward
    NoOp --> Reward
    
    Reward --> CheckDone["_check_if_done()"]
    CheckDone --> ReturnState["Return observation, reward, done, info"]
```

Sources: [gym_sokoban/envs/sokoban_env.py:94-156]()

### Reward Calculation

The reward system encourages efficient solutions and proper box placement:

1. Each step incurs a small penalty (`penalty_for_step`)
2. Moving a box onto a target earns a reward (`reward_box_on_target`)
3. Moving a box off a target incurs a penalty (`penalty_box_off_target`)
4. Solving the puzzle earns a large reward (`reward_finished`)

The method `_calc_reward` updates the `reward_last` attribute based on the current state.

Sources: [gym_sokoban/envs/sokoban_env.py:158-186]()

### Episode Termination

An episode ends when either:
1. All boxes are on targets (puzzle solved)
2. The maximum number of steps is reached

```mermaid
flowchart TD
    Start["_check_if_done()"] --> AllBoxes["_check_if_all_boxes_on_target()"]
    Start --> MaxSteps["_check_if_maxsteps()"]
    
    AllBoxes --> Done{"All boxes on targets\nOR\nMax steps reached?"}
    MaxSteps --> Done
    
    Done -->|"Yes"| ReturnTrue["Return True"]
    Done -->|"No"| ReturnFalse["Return False"]
```

Sources: [gym_sokoban/envs/sokoban_env.py:188-200]()

## Environment Reset and Initialization

When `reset()` is called, the environment:

1. Generates a new room using `generate_room`
2. Sets player position, step count, and reward to initial values
3. Returns an initial observation

If room generation fails (creates an unsolvable puzzle), it recursively tries again.

Sources: [gym_sokoban/envs/sokoban_env.py:202-221]()

## Rendering System

The environment supports multiple rendering modes:

| Render Mode | Description |
|-------------|-------------|
| `human` | Displays the environment in a window |
| `rgb_array` | Returns an RGB array representing the environment |
| `tiny_human` | Displays a simplified version in a window |
| `tiny_rgb_array` | Returns a simplified RGB array |
| `raw` | Returns raw arrays for walls, goals, boxes, and player |

The rendering is handled by utility functions in the `render_utils` module.

```mermaid
flowchart TD
    Start["render(mode, close, scale)"] --> Mode{{"Mode?"}}
    
    Mode -->|"rgb_array/tiny_rgb_array"| GetImage["get_image(mode, scale)"]
    Mode -->|"human/tiny_human"| GetImage --> Display["Display using SimpleImageViewer"]
    Mode -->|"raw"| ReturnRaw["Return raw arrays"]
    
    GetImage --> ReturnImg["Return image"]
    Display --> ReturnBool["Return is_open"]
    
    subgraph "get_image(mode, scale)"
        CheckTiny{"mode.startswith('tiny_')?"}
        CheckTiny -->|"Yes"| TinyRGB["room_to_tiny_world_rgb()"]
        CheckTiny -->|"No"| StandardRGB["room_to_rgb()"]
    end
```

Sources: [gym_sokoban/envs/sokoban_env.py:223-256]()

## Registration and Usage

The `SokobanEnv` class is registered with OpenAI Gym via the `__init__.py` files, making it available through the standard Gym interface:

```python
import gym
import gym_sokoban
env = gym.make('Sokoban-v0')
```

Sources: [gym_sokoban/__init__.py:1-19](), [gym_sokoban/envs/__init__.py:1-5]()

## Extension Points

The `SokobanEnv` class is designed to be extended by subclasses for different environment variations. Key methods that are commonly overridden include:

- `_calc_reward`: To implement custom reward schemes
- `reset`: To implement custom initialization
- `step`: To implement custom mechanics
- `_check_if_done`: To implement custom termination conditions

For more information on creating custom environments, see [Creating New Environments](#5.2).

---

