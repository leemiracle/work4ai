<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/jumanji · extra page Cleaner Environment · fetched 2026-11-13 -->

# Cleaner Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments/cleaner.md](docs/environments/cleaner.md)
- [jumanji/environments/commons/maze_utils/maze_generation.py](jumanji/environments/commons/maze_utils/maze_generation.py)
- [jumanji/environments/commons/maze_utils/maze_generation_test.py](jumanji/environments/commons/maze_utils/maze_generation_test.py)
- [jumanji/environments/routing/cleaner/env.py](jumanji/environments/routing/cleaner/env.py)
- [jumanji/environments/routing/cleaner/env_test.py](jumanji/environments/routing/cleaner/env_test.py)
- [jumanji/environments/routing/cleaner/generator.py](jumanji/environments/routing/cleaner/generator.py)
- [jumanji/environments/routing/cleaner/generator_test.py](jumanji/environments/routing/cleaner/generator_test.py)
- [jumanji/environments/routing/cleaner/types.py](jumanji/environments/routing/cleaner/types.py)

</details>



The Cleaner Environment is a multi-agent, cooperative environment where agents must clean all the dirty tiles in a maze-like room with complex barriers. This document provides a technical overview of the Cleaner environment implementation in the Jumanji framework, covering its architecture, state representation, action space, reward system, and usage patterns.

![Cleaner Environment](../env_anim/cleaner.gif)

## Overview

In the Cleaner environment, multiple agents navigate a grid-based maze with the objective of cleaning as many dirty tiles as possible within a given time budget. The environment starts with most tiles dirty (except the agents' starting position), and agents clean tiles by moving onto them. The maze contains walls that restrict agent movement.

Key features:
- Multi-agent cooperative task
- Randomly generated mazes using a recursive division method
- Shared global reward
- Action masking for valid moves
- Episode termination on invalid actions

Sources: [jumanji/environments/routing/cleaner/env.py:34-113](), [docs/environments/cleaner.md:1-15]()

## Environment Architecture

```mermaid
classDiagram
    class Environment {
        reset(key)
        step(state, action)
        observation_spec()
        action_spec()
        render(state)
    }

    class Cleaner {
        -generator: Generator
        -num_agents: int
        -num_rows: int
        -num_cols: int
        -time_limit: int
        -penalty_per_timestep: float
        +reset(key)
        +step(state, action)
        +render(state)
        +animate(states, interval, save_path)
        -_compute_reward()
        -_compute_action_mask()
        -_update_agents_locations()
        -_clean_tiles_containing_agents()
        -_should_terminate()
    }

    class Generator {
        <<abstract>>
        +num_rows: int
        +num_cols: int
        +num_agents: int
        +__call__(key): State
    }

    class RandomGenerator {
        +__call__(key): State
    }

    class State {
        +grid: Array
        +agents_locations: Array
        +action_mask: Array
        +step_count: int32
        +key: PRNGKey
    }

    class Observation {
        +grid: Array
        +agents_locations: Array
        +action_mask: Array
        +step_count: int32
    }

    class CleanerViewer {
        +render(state)
        +animate(states, interval, save_path)
    }

    Environment <|-- Cleaner
    Generator <|-- RandomGenerator
    Cleaner --> Generator: uses
    Cleaner --> CleanerViewer: uses
    Cleaner ..> State: manipulates
    Cleaner ..> Observation: returns
```

Sources: [jumanji/environments/routing/cleaner/env.py:34-381](), [jumanji/environments/routing/cleaner/generator.py:25-95](), [jumanji/environments/routing/cleaner/types.py:26-61]()

## State Representation

The Cleaner environment uses two main types to represent its state:

1. **State**: The complete internal state of the environment
2. **Observation**: What is exposed to the agent for decision making

```mermaid
flowchart LR
    subgraph "State"
        State["State"]
        Grid["grid: Array(num_rows, num_cols)"]
        AgentLocs["agents_locations: Array(num_agents, 2)"]
        ActionMask["action_mask: Array(num_agents, 4)"]
        StepCount["step_count: int32"]
        Key["key: PRNGKey"]
    end
    
    subgraph "Observation"
        Obs["Observation"]
        ObsGrid["grid: Array(num_rows, num_cols)"]
        ObsAgentLocs["agents_locations: Array(num_agents, 2)"]
        ObsActionMask["action_mask: Array(num_agents, 4)"]
        ObsStepCount["step_count: int32"]
    end
    
    subgraph "Grid Values"
        GridVals["Grid Cell Values"]
        DIRTY["DIRTY = 0"]
        CLEAN["CLEAN = 1"]
        WALL["WALL = 2"]
    end

    State -->|"_observation_from_state()"| Obs
    Grid --> ObsGrid
    AgentLocs --> ObsAgentLocs
    ActionMask --> ObsActionMask
    StepCount --> ObsStepCount
    GridVals -.-> Grid
```

### State Components

- **grid**: A 2D array of shape `(num_rows, num_cols)` representing the maze:
  - `0` (DIRTY): Dirty tiles that need to be cleaned
  - `1` (CLEAN): Already cleaned tiles
  - `2` (WALL): Wall tiles that block movement

- **agents_locations**: Array of shape `(num_agents, 2)` containing the (y, x) coordinates of each agent

- **action_mask**: Boolean array of shape `(num_agents, 4)` indicating which actions are valid for each agent
  - The four actions correspond to up, right, down, left
  - An action is invalid if it would move the agent into a wall or outside the grid

- **step_count**: Counter tracking the current step in the episode

- **key**: Random number generator key for reproducibility (only in State, not in Observation)

Sources: [jumanji/environments/routing/cleaner/types.py:26-61](), [jumanji/environments/routing/cleaner/env.py:322-328]()

## Action Space

The action space is a `MultiDiscreteArray` containing integer values in `[0, 1, 2, 3]` for each agent:

| Action | Direction |
|--------|-----------|
| 0      | Up        |
| 1      | Right     |
| 2      | Down      |
| 3      | Left      |

Each agent selects one action per time step. The action mask provided in the observation indicates which actions are valid for each agent at the current time step.

Sources: [jumanji/environments/routing/cleaner/env.py:153-164](), [docs/environments/cleaner.md:35-46]()

## Step Dynamics

During each step of the environment:

1. The validity of each agent's action is checked against the action mask
2. Agent locations are updated based on valid actions
3. Any tiles containing agents are cleaned
4. Reward is computed based on newly cleaned tiles
5. The action mask is updated for the new state
6. Termination conditions are checked

```mermaid
flowchart TB
    Start["step(state, action)"]
    ValidateAction["_is_action_valid(action, state.action_mask)"]
    UpdateLocations["_update_agents_locations(state.agents_locations, action, is_action_valid)"]
    CleanTiles["_clean_tiles_containing_agents(state.grid, agents_locations)"]
    CreateState["Create new State with updated fields"]
    ComputeReward["_compute_reward(prev_state, state)"]
    CreateObs["_observation_from_state(state)"]
    CheckTerminate["_should_terminate(state, is_action_valid)"]
    ReturnTimeStep["Return state and timestep"]
    
    Start --> ValidateAction
    ValidateAction --> UpdateLocations
    UpdateLocations --> CleanTiles
    CleanTiles --> CreateState
    CreateState --> ComputeReward
    CreateState --> CreateObs
    CreateState --> CheckTerminate
    ComputeReward --> ReturnTimeStep
    CreateObs --> ReturnTimeStep
    CheckTerminate --> ReturnTimeStep
```

Sources: [jumanji/environments/routing/cleaner/env.py:195-253]()

## Reward System

The reward is global and shared among all agents. It consists of:

1. +1 for each tile that was cleaned in the current step
2. A configurable penalty per time step (default: -0.5)

The reward function implementation:
```python
def _compute_reward(self, prev_state: State, state: State) -> chex.Array:
    """Compute the reward by counting the number of tiles which changed from previous state."""
    return jnp.sum(prev_state.grid != state.grid, dtype=float) - self.penalty_per_timestep
```

Since the only grid tiles that can change are dirty tiles becoming clean, this counts the number of newly cleaned tiles.

Sources: [jumanji/environments/routing/cleaner/env.py:290-296](), [docs/environments/cleaner.md:48-51]()

## Termination Conditions

An episode terminates when any of the following conditions are met:

1. An invalid action is selected by any agent
2. All dirty tiles have been cleaned
3. The maximum number of steps (`time_limit`) is reached

The termination check is implemented in the `_should_terminate` method:

```mermaid
flowchart TB
    Start["_should_terminate(state, valid_actions)"]
    CheckValidActions["Check if all actions are valid"]
    CheckDirtyTiles["Check if there are dirty tiles left"]
    CheckTimeLimit["Check if time limit is reached"]
    Combine["Combine conditions with OR"]
    Return["Return boolean result"]
    
    Start --> CheckValidActions
    Start --> CheckDirtyTiles
    Start --> CheckTimeLimit
    CheckValidActions -->|"~valid_actions.all()"| Combine
    CheckDirtyTiles -->|"~(state.grid == DIRTY).any()"| Combine
    CheckTimeLimit -->|"state.step_count >= time_limit"| Combine
    Combine --> Return
```

Sources: [jumanji/environments/routing/cleaner/env.py:358-371](), [docs/environments/cleaner.md:39-46]()

## Maze Generation

The Cleaner environment generates random mazes using the recursive division method implemented in the `RandomGenerator` class.

The generation process:

1. Start with an empty grid (all dirty cells)
2. Generate a maze structure using recursive division (placing walls)
3. Set the agents' starting positions at the top-left corner
4. Clean the top-left tile

```mermaid
flowchart TB
    Start["RandomGenerator.__call__(key)"]
    SplitKey["Split random key"]
    GenerateMaze["maze_generation.generate_maze(num_cols, num_rows, key)"]
    AdaptValues["_adapt_values(maze) - Convert to DIRTY/WALL"]
    SetAgentsLocations["Set agents at (0,0)"]
    CleanFirstTile["Clean tile at (0,0)"]
    CreateState["Create and return State"]
    
    Start --> SplitKey
    SplitKey --> GenerateMaze
    GenerateMaze --> AdaptValues
    AdaptValues --> SetAgentsLocations
    SetAgentsLocations --> CleanFirstTile
    CleanFirstTile --> CreateState
    
    subgraph "Recursive Division Method"
        RecStart["generate_maze()"]
        CreateEmpty["Create empty maze"]
        CreateStack["Create chambers stack (initially whole maze)"]
        WhileLoop["While chambers remain:"]
        PopChamber["Pop chamber from stack"]
        SplitChamber["Split chamber with wall (horizontal/vertical)"]
        CreatePassage["Create passage in wall"]
        PushSubchambers["Push subchambers to stack"]
        
        RecStart --> CreateEmpty
        RecStart --> CreateStack
        CreateStack --> WhileLoop
        WhileLoop --> PopChamber
        PopChamber --> SplitChamber
        SplitChamber --> CreatePassage
        CreatePassage --> PushSubchambers
        PushSubchambers --> WhileLoop
    end
```

Sources: [jumanji/environments/routing/cleaner/generator.py:50-95](), [jumanji/environments/commons/maze_utils/maze_generation.py:15-220]()

## Usage Example

Here's a basic example of how to use the Cleaner environment:

```python
from jumanji.environments import Cleaner
import jax

# Create the environment
env = Cleaner()  # Default: 10x10 grid with 3 agents

# Initialize the environment
key = jax.random.PRNGKey(0)
state, timestep = jax.jit(env.reset)(key)

# Render the initial state
env.render(state)

# Take a random action
action = env.action_spec.generate_value()
state, timestep = jax.jit(env.step)(state, action)

# Render the new state
env.render(state)
```

The environment can be customized with parameters:
- `generator`: Custom generator for maze creation (default: `RandomGenerator` with 10x10 grid, 3 agents)
- `time_limit`: Maximum number of steps (default: num_rows * num_cols)
- `penalty_per_timestep`: Penalty applied each step (default: 0.5)
- `viewer`: Custom viewer for rendering (default: `CleanerViewer` with "human" mode)

Sources: [jumanji/environments/routing/cleaner/env.py:72-81](), [jumanji/environments/routing/cleaner/env.py:84-112]()

## Visualization

The Cleaner environment provides two visualization methods:

1. `render(state)`: Renders a single state
2. `animate(states, interval, save_path)`: Creates an animation from a sequence of states

The visualization shows:
- Walls as black cells
- Dirty tiles as green cells
- Clean tiles as white cells
- Agents as red markers

When rendered, the environment passes the state to the `CleanerViewer` which handles the actual visualization.

Sources: [jumanji/environments/routing/cleaner/env.py:255-280]()

## Registered Versions

The Cleaner environment is registered with the Jumanji registry and can be instantiated using:

```python
import jumanji
env = jumanji.make("Cleaner-v0")
```

Registered versions:
- `Cleaner-v0`: A room of size 10x10 with 3 agents

Sources: [docs/environments/cleaner.md:54-55]()

---

