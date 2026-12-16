<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/jumanji · extra page Maze Environment · fetched 2026-11-13 -->

# Maze Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jumanji/environments/commons/maze_utils/maze_rendering.py](jumanji/environments/commons/maze_utils/maze_rendering.py)
- [jumanji/environments/packing/bin_pack/viewer.py](jumanji/environments/packing/bin_pack/viewer.py)
- [jumanji/environments/packing/job_shop/env.py](jumanji/environments/packing/job_shop/env.py)
- [jumanji/environments/packing/job_shop/viewer.py](jumanji/environments/packing/job_shop/viewer.py)
- [jumanji/environments/packing/knapsack/viewer.py](jumanji/environments/packing/knapsack/viewer.py)
- [jumanji/environments/routing/cleaner/viewer.py](jumanji/environments/routing/cleaner/viewer.py)
- [jumanji/environments/routing/connector/viewer.py](jumanji/environments/routing/connector/viewer.py)
- [jumanji/environments/routing/maze/env.py](jumanji/environments/routing/maze/env.py)
- [jumanji/environments/routing/maze/generator.py](jumanji/environments/routing/maze/generator.py)
- [jumanji/environments/routing/maze/viewer.py](jumanji/environments/routing/maze/viewer.py)
- [jumanji/viewer.py](jumanji/viewer.py)

</details>



The Maze environment is a 2D navigation task in Jumanji's routing environments category. This environment challenges an agent to find a path through a maze from a starting position to a target position while avoiding walls. It provides a simple yet effective testbed for pathfinding and exploration algorithms.

## Environment Overview

The Maze environment simulates a 2D grid world with walls, an agent, and a target. The goal is to navigate from the agent's starting position to the target position in the shortest number of steps.

```mermaid
classDiagram
    class Maze {
        +reset(key)
        +step(state, action)
        +observation_spec()
        +action_spec()
        +render(state)
        +animate(states, interval, save_path)
    }
    class State {
        +agent_position: Position
        +target_position: Position
        +walls: Array[bool]
        +action_mask: Array[bool]
        +step_count: int
        +key: PRNGKey
    }
    class Observation {
        +agent_position: Position
        +target_position: Position
        +walls: Array[bool]
        +action_mask: Array[bool]
        +step_count: int
    }
    class Position {
        +row: int
        +col: int
    }
    class Generator {
        <<abstract>>
        +__call__(key)
    }
    class RandomGenerator {
        +num_rows: int
        +num_cols: int
        +__call__(key)
    }
    class ToyGenerator {
        +__call__(key)
    }
    class MazeEnvViewer {
        +render(state, save_path)
        +animate(states, interval, save_path)
    }
    
    Maze --> State : "manages"
    Maze --> Observation : "provides"
    Maze --> Generator : "uses"
    Maze --> MazeEnvViewer : "uses for visualization"
    State --> Position : "contains"
    Observation --> Position : "contains"
    Generator <|-- RandomGenerator
    Generator <|-- ToyGenerator
```

Sources: [jumanji/environments/routing/maze/env.py:34-323](), [jumanji/environments/routing/maze/types.py]()

## State and Observation Structure

The Maze environment uses a structured state representation with the following components:

| Component | Type | Description |
|-----------|------|-------------|
| `agent_position` | Position(row, col) | Current 2D position of the agent |
| `target_position` | Position(row, col) | 2D position of the target |
| `walls` | Boolean array | Grid with `True` for walls and `False` for empty cells |
| `action_mask` | Boolean array | Mask of valid actions (4 directions) |
| `step_count` | Integer | Current step number in episode |
| `key` | PRNGKey | Random key for stochasticity (only in state) |

The observation contains the same information as the state except for the random key. This gives the agent complete information about the environment.

Sources: [jumanji/environments/routing/maze/env.py:34-67](), [jumanji/environments/routing/maze/env.py:123-159]()

## Action Space

The Maze environment has a discrete action space with 4 possible movements:

```mermaid
graph TD
    A["Agent Position"] --> |"Action 0 (Up)"| B["Move Up"]
    A --> |"Action 1 (Right)"| C["Move Right"]
    A --> |"Action 2 (Down)"| D["Move Down"]
    A --> |"Action 3 (Left)"| E["Move Left"]
    
    B --> F["Invalid Move (Wall)"] 
    B --> G["Valid Move (Empty)"]
    C --> F
    C --> G
    D --> F
    D --> G
    E --> F
    E --> G
    
    F --> |"No Movement"| A
    G --> |"Position Update"| H["New Agent Position"]
```

If an action would move the agent into a wall or outside the maze boundaries, the action is considered invalid and the agent doesn't move (no-op).

Sources: [jumanji/environments/routing/maze/env.py:162-168](), [jumanji/environments/routing/maze/env.py:195-227](), [jumanji/environments/routing/maze/constants.py]()

## Maze Generation

The environment supports two types of maze generation:

1. **RandomGenerator** - Creates a randomly generated maze of configurable size
2. **ToyGenerator** - Generates a fixed 5x5 toy maze for testing and demonstration

The generation process ensures that the maze is solvable, with at least one valid path from the agent's starting position to the target position.

```mermaid
graph TD
    A["Maze Creation"] --> B["Choose Generator"]
    B --> C["ToyGenerator"]
    B --> D["RandomGenerator"]
    
    C --> E["Fixed 5x5 Maze"]
    D --> F["Generate Walls with\nmaze_generation.generate_maze()"]
    F --> G["Place Agent and Target\nin Non-Wall Positions"]
    
    E --> H["Create State"]
    G --> H
    
    H --> I["Compute Action Mask"]
    I --> J["Return Initial State"]
```

Sources: [jumanji/environments/routing/maze/generator.py:24-118](), [jumanji/environments/routing/maze/env.py:84-106](), [jumanji/environments/routing/maze/env.py:170-193]()

## Environment Dynamics

### Reset

When the environment is reset:

1. A new maze instance is generated using the specified generator
2. The agent and target positions are initialized
3. The action mask is computed based on valid moves
4. A timestep with the initial observation is returned

Sources: [jumanji/environments/routing/maze/env.py:170-193]()

### Step

The step function updates the environment based on the agent's action:

1. If the action is invalid (leads to a wall), the agent doesn't move
2. Otherwise, the agent's position is updated according to the action
3. A new action mask is computed for the new position
4. The reward is computed (1 if target reached, 0 otherwise)
5. The episode termination is checked
6. A new timestep with updated observation is returned

```mermaid
flowchart TD
    A["step(state, action)"] --> B{"Is action valid?"}
    B -->|"No"| C["No Movement (No-op)"]
    B -->|"Yes"| D["Update Agent Position"]
    C --> E["Compute New Action Mask"]
    D --> E
    E --> F["Check Termination Conditions"]
    F --> G["Compute Reward"]
    G --> H["Return New State and Timestep"]
    
    subgraph "Termination Conditions"
        I["Target Reached"] 
        J["No Actions Available"]
        K["Time Limit Exceeded"]
    end
    
    F --> I
    F --> J
    F --> K
```

Sources: [jumanji/environments/routing/maze/env.py:195-263]()

### Termination Conditions

The episode terminates when any of the following conditions are met:

1. The agent reaches the target position (success)
2. The agent has no valid actions available (dead end)
3. The time limit is exceeded (default is num_rows * num_cols steps)

Sources: [jumanji/environments/routing/maze/env.py:246-253]()

## Visualization

The Maze environment includes visualization capabilities through the `MazeEnvViewer` class:

```mermaid
graph TD
    A["MazeEnvViewer"] --> B["render(state)"]
    A --> C["animate(states, interval, save_path)"]
    
    B --> D["_overlay_agent_and_target(state)"]
    D --> E["Convert state to visual representation"]
    E --> F["Display or return RGB array"]
    
    C --> G["Convert each state to visual representation"]
    G --> H["Create animation"]
    H --> I["Display or save animation"]
```

The visualization displays:
- Empty cells as white
- Walls as black
- The agent as green
- The target as red

Sources: [jumanji/environments/routing/maze/viewer.py:29-92](), [jumanji/environments/commons/maze_utils/maze_rendering.py:31-118](), [jumanji/environments/routing/maze/env.py:295-320]()

## Example Usage

Here's a basic example of how to use the Maze environment:

```python
from jumanji.environments import Maze
import jax
import jax.numpy as jnp

# Create the environment
env = Maze()  # Default is 10x10 random maze

# Reset the environment
key = jax.random.PRNGKey(0)
state, timestep = jax.jit(env.reset)(key)

# Render the initial state
env.render(state)

# Take a random action
action = env.action_spec.generate_value()
state, timestep = jax.jit(env.step)(state, action)

# Render the updated state
env.render(state)

# Run an episode with random actions
states = [state]
while not timestep.last():
    # Random valid action
    valid_actions = jnp.where(state.action_mask)[0]
    key, action_key = jax.random.split(key)
    action_idx = jax.random.choice(action_key, valid_actions)
    
    # Step the environment
    state, timestep = jax.jit(env.step)(state, action_idx)
    states.append(state)

# Create an animation of the episode
env.animate(states, interval=200, save_path="maze_episode.gif")
```

Sources: [jumanji/environments/routing/maze/env.py:69-78]()

## Implementation Details

The Maze environment is implemented using JAX for efficient computation and compatibility with Jumanji's ecosystem. The environment is fully compatible with JAX transformations like `jit`, `vmap`, and `grad`.

The action mask computation is an important part of the implementation. It ensures that only valid actions are considered by checking for boundary conditions and walls:

```mermaid
flowchart LR
    A["_compute_action_mask()"] --> B["For each direction (Up, Right, Down, Left)"]
    B --> C["Check move validity:"]
    C --> D["Within grid boundaries"]
    C --> E["Not moving into a wall"]
    D --> F["Generate boolean mask"]
    E --> F
    F --> G["Return action_mask"]
```

Sources: [jumanji/environments/routing/maze/env.py:265-283]()

---

