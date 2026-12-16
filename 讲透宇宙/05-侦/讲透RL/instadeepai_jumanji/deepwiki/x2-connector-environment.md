<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/jumanji · extra page Connector Environment · fetched 2026-11-13 -->

# Connector Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments/connector.md](docs/environments/connector.md)
- [jumanji/environments/routing/connector/env.py](jumanji/environments/routing/connector/env.py)
- [jumanji/environments/routing/connector/env_test.py](jumanji/environments/routing/connector/env_test.py)
- [jumanji/environments/routing/connector/reward.py](jumanji/environments/routing/connector/reward.py)
- [jumanji/environments/routing/connector/reward_test.py](jumanji/environments/routing/connector/reward_test.py)
- [jumanji/environments/routing/connector/utils.py](jumanji/environments/routing/connector/utils.py)
- [jumanji/environments/routing/connector/utils_test.py](jumanji/environments/routing/connector/utils_test.py)
- [jumanji/training/configs/env/connector.yaml](jumanji/training/configs/env/connector.yaml)

</details>



The Connector Environment is a gridworld problem where multiple pairs of points (representing sets) must be connected without overlapping paths. Each agent must find a path from its starting position to its target position. As agents move, they leave behind impassable trails, requiring strategic planning to avoid blocking other agents. The environment terminates when all agents either successfully connect to their targets or become blocked with no valid moves available.

## Environment Overview

```mermaid
graph TD
    subgraph "Environment Structure"
        A["Connector Environment"] --> B["State"]
        A --> C["Observation"]
        A --> D["Actions"]
        A --> E["Rewards"]
        
        B --> B1["Grid"]
        B --> B2["Agents"]
        B --> B3["Step Count"]
        
        C --> C1["Grid Representation"]
        C --> C2["Action Mask"]
        C --> C3["Step Count"]
        
        B2 --> B2a["Position"]
        B2 --> B2b["Target"]
        B2 --> B2c["Path"]
        B2 --> B2d["Connected Status"]
        
        D --> D1["No-Op"]
        D --> D2["Up"]
        D --> D3["Right"]
        D --> D4["Down"]
        D --> D5["Left"]
        
        E --> E1["Connected Reward"]
        E --> E2["Timestep Penalty"]
    end
```

Sources: 
- [jumanji/environments/routing/connector/env.py:50-97]()
- [jumanji/environments/routing/connector/reward.py:45-74]()

## State Representation

The Connector environment's state consists of:

1. **Grid**: A 2D integer array representing the game board
2. **Agents**: Collection of agents, each with:
   - ID: Unique identifier
   - Start: Initial position
   - Target: Goal position
   - Position: Current position
   - Connected: Boolean indicating if the agent has reached its target
3. **Step Count**: Current step in the episode

### Grid Encoding Scheme

Each agent has three components on the grid, encoded using a specific numbering system:

| Component | Encoding Pattern | Examples |
|-----------|------------------|----------|
| Position  | 2 + (3 × agent_id) | Agent 0: 2, Agent 1: 5, Agent 2: 8... |
| Target    | 3 + (3 × agent_id) | Agent 0: 3, Agent 1: 6, Agent 2: 9... |
| Path      | 1 + (3 × agent_id) | Agent 0: 1, Agent 1: 4, Agent 2: 7... |

An empty cell is represented by 0.

```mermaid
graph TD
    subgraph "Grid Encoding"
        A[["Example 6x6 Grid"]]
        
        subgraph "Agent 0"
            B0["Position (2)"]
            C0["Target (3)"]
            D0["Path (1)"]
        end
        
        subgraph "Agent 1"
            B1["Position (5)"]
            C1["Target (6)"]
            D1["Path (4)"]
        end
        
        subgraph "Agent 2"
            B2["Position (8)"]
            C2["Target (9)"]
            D2["Path (7)"]
        end
        
        A --- B0
        A --- C0
        A --- D0
        A --- B1
        A --- C1
        A --- D1
        A --- B2
        A --- C2
        A --- D2
    end
```

Sources:
- [jumanji/environments/routing/connector/utils.py:30-42]()
- [jumanji/environments/routing/connector/env.py:317-353]()
- [docs/environments/connector.md:32-61]()

## Observation Space

The observation provided by the environment consists of:

1. **Grid**: A 2D array of shape `(grid_size, grid_size)` containing the encoded grid state.
2. **Action Mask**: Boolean array of shape `(num_agents, 5)` indicating which actions are valid for each agent.
3. **Step Count**: Integer representing the current episode step.

The observation is defined in the `observation_spec` method of the Connector class:

```mermaid
classDiagram
    class Observation {
        +grid: BoundedArray(shape=(grid_size, grid_size), dtype=int32)
        +action_mask: BoundedArray(shape=(num_agents, 5), dtype=bool)
        +step_count: BoundedArray(shape=(), dtype=int32)
    }
    
    class Grid {
        +Empty cells: 0
        +Agent paths: 1, 4, 7, ...
        +Agent positions: 2, 5, 8, ...
        +Agent targets: 3, 6, 9, ...
    }
    
    Observation --> Grid
```

Sources:
- [jumanji/environments/routing/connector/env.py:317-353]()
- [docs/environments/connector.md:16-61]()

## Action Space

The action space is a `MultiDiscreteArray` of shape `(num_agents,)` with each agent selecting from 5 possible actions:

| Action ID | Direction |
|-----------|-----------|
| 0         | No Operation |
| 1         | Up |
| 2         | Right |
| 3         | Down |
| 4         | Left |

The environment provides an action mask in the observation to indicate valid actions for each agent.

Sources:
- [jumanji/environments/routing/connector/env.py:355-369]()
- [docs/environments/connector.md:63-67]()

## Environment Dynamics

```mermaid
sequenceDiagram
    participant User as "User/Agent"
    participant Env as "Connector Environment"
    participant State as "Environment State"
    
    User->>Env: reset(key)
    Env->>State: _generator(key)
    State->>Env: state
    Env->>User: state, timestep
    
    loop Until Terminal
        User->>Env: step(state, action)
        Env->>State: _step_agents(state, action)
        Note over Env,State: Update positions and handle collisions
        State->>Env: new state
        Env->>Env: _reward_fn(state, action, new_state)
        Env->>Env: Check if all agents connected or blocked
        Env->>User: new_state, timestep
    end
```

Sources:
- [jumanji/environments/routing/connector/env.py:127-195]()

### Agent Movement and Collision Handling

When the environment steps, each agent attempts to move according to its action:

1. Each agent's movement is processed through `_step_agent`, checking if the move is valid
2. Potential collisions are handled by `_step_agents`, which:
   - Moves all agents simultaneously
   - Checks for collisions (two agents attempting to occupy the same cell)
   - Creates correction masks to resolve collisions
   - Returns the updated agents and grid

When a collision occurs, the agent with the higher ID remains in its previous position, and the agent with the lower ID gets to move to its new position.

```mermaid
flowchart TD
    A["step(state, action)"] --> B["_step_agents(state, action)"]
    B --> C["Apply all agent moves simultaneously"]
    C --> D["Check for collisions"]
    D --> E["Create correction masks"]
    E --> F["Update agents and grid"]
    F --> G["Return new state"]
    
    H["_step_agent(agent, grid, action)"] --> I["Calculate new position"]
    I --> J{"Is position valid?"}
    J -- "Yes" --> K["Update agent position"]
    J -- "No" --> L["Keep agent in current position"]
```

Sources:
- [jumanji/environments/routing/connector/env.py:197-232]()
- [jumanji/environments/routing/connector/env.py:233-252]()
- [jumanji/environments/routing/connector/utils.py:85-101]()

### Valid Position Checking

The environment determines if a position is valid for an agent to move to based on three criteria:

1. The position is within the grid bounds
2. The cell is either empty or is the agent's target
3. The agent is not already connected to its target

Sources:
- [jumanji/environments/routing/connector/utils.py:103-124]()

## Reward Function

The Connector environment uses a dense reward function by default:

1. **Connection Reward**: +1.0 for each agent that connects to its target on the current step
2. **Timestep Penalty**: -0.03 at each timestep for agents that have not yet connected

The reward is provided as an array of shape `(num_agents,)`, giving each agent its individual reward.

```mermaid
flowchart TD
    A["DenseRewardFn.__call__(state, action, next_state)"] 
    --> B{"Check which agents connected\nthis step"}
    B --> C["Calculate connected_rewards: +1.0 for each\nnewly connected agent"]
    B --> D["Calculate timestep_rewards: -0.03 for each\nnot connected agent"]
    C --> E["Return connected_rewards + timestep_rewards"]
    D --> E
```

Sources:
- [jumanji/environments/routing/connector/reward.py:45-74]()
- [docs/environments/connector.md:69-73]()

## Episode Termination

An episode terminates when:

1. All agents have either connected to their targets or become blocked with no valid moves
2. The time limit is reached (default: 50 steps)

The environment provides a discount factor of 0 for terminated agents and rewards are not provided after termination.

Sources:
- [jumanji/environments/routing/connector/env.py:178-193]()
- [jumanji/environments/routing/connector/env.py:127-147]()

## Usage Example

```python
from jumanji.environments import Connector
import jax

# Create the environment
env = Connector()  # Defaults to 10x10 grid with 10 agents

# Reset the environment
key = jax.random.PRNGKey(0)
state, timestep = jax.jit(env.reset)(key)

# Render the initial state
env.render(state)

# Take a step
action = env.action_spec.generate_value()  # Random action
state, timestep = jax.jit(env.step)(state, action)

# Render the new state
env.render(state)

# Check if episode is done
is_done = timestep.step_type == StepType.LAST

# Access individual components
grid = timestep.observation.grid
action_mask = timestep.observation.action_mask
reward = timestep.reward
```

Sources:
- [jumanji/environments/routing/connector/env.py:87-96]()

## Environment Configuration

The Connector environment can be configured with the following parameters:

- **generator**: Controls how environments are generated (defaults to `RandomWalkGenerator` with grid_size=10 and num_agents=10)
- **reward_fn**: Reward function to use (defaults to `DenseRewardFn`)
- **time_limit**: Maximum steps per episode (defaults to 50)
- **viewer**: Visualization component for rendering (defaults to `ConnectorViewer`)

Sources:
- [jumanji/environments/routing/connector/env.py:99-126]()
- [jumanji/training/configs/env/connector.yaml:1-29]()

---

