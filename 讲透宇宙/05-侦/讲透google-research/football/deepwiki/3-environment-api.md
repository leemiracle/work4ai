<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/football · page 3 Environment API · fetched 2026-11-24 -->

# Environment API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gfootball/__init__.py](gfootball/__init__.py)
- [gfootball/doc/api.md](gfootball/doc/api.md)
- [gfootball/env/__init__.py](gfootball/env/__init__.py)
- [gfootball/env/config.py](gfootball/env/config.py)
- [gfootball/env/wrappers.py](gfootball/env/wrappers.py)
- [third_party/gfootball_engine/__init__.py](third_party/gfootball_engine/__init__.py)

</details>



The Environment API provides the interface for interacting with the Google Research Football (GRF) environment. This document outlines the core API methods, observation types, environment creation, and wrapper systems available to researchers and developers working with the GRF platform. For information about specific observation formats and action spaces, see [Observations and Actions](#3.1).

## Core API Interface

The Google Research Football environment follows the OpenAI Gym API design pattern with some football-specific extensions. The basic API consists of the following core methods:

```mermaid
classDiagram
    class "FootballEnv" {
        +reset() Observation
        +step(action) Tuple~Observation,Reward,Done,Info~
        +observation() Observation
        +render(mode="human"|"rgb_array") None
        +disable_render() None
        +close() None
        +get_state() State
        +set_state(state) None
        +write_dump(name) None
    }
```

- `reset()`: Resets the environment to the initial state and returns the initial observation
- `step(action)`: Performs a single step in the environment with the given action and returns a tuple of (observation, reward, done, info)
- `observation()`: Returns the current observation without advancing the environment
- `render(mode="human"|"rgb_array")`: Enables rendering of the environment (continues rendering for all subsequent steps)
- `disable_render()`: Disables rendering previously enabled with `render()`
- `close()`: Releases the environment object and frees resources

Sources: [gfootball/doc/api.md:1-13](), [gfootball/env/__init__.py:88-86]()

### Extended API Methods

In addition to the standard Gym methods, GRF provides these extension methods:

- `get_state()`: Returns a snapshot of the current environment state, including random number generator state, players' mental model, physics, etc.
- `set_state(state)`: Restores the environment to a previously captured state, allowing experimentation with different action sequences from the same starting point
- `write_dump(name)`: Writes a dump of the current episode to disk for offline analysis

Sources: [gfootball/doc/api.md:15-28]()

## Environment Creation

GRF provides two primary functions for creating environment instances:

### Local Environment

```mermaid
flowchart LR
    A["create_environment()"] --> B["football_env.FootballEnv"]
    B --> C["Environment Configuration"]
    C --> D["Wrappers"]
    D --> E["Final Environment"]
    
    subgraph "Configuration Options"
        F["env_name (scenario)"]
        G["representation"]
        H["rewards"]
        I["number_of_players"]
        J["render/video settings"]
    end
    
    subgraph "Wrapper Types"
        K["Observation Wrappers"]
        L["Reward Wrappers"]
        M["State Management"]
    end
```

The `create_environment()` function is the primary method for creating a local GRF environment:

```python
create_environment(
    env_name='',                      # Scenario name (e.g., "11_vs_11_stochastic")
    stacked=False,                    # Whether to stack multiple observations
    representation='extracted',       # Observation representation type
    rewards='scoring',                # Reward types to include
    write_goal_dumps=False,           # Whether to write dumps near goals
    write_full_episode_dumps=False,   # Whether to write full episode dumps
    render=False,                     # Whether to render the environment
    write_video=False,                # Whether to write videos
    dump_frequency=1,                 # How often to write dumps/videos
    logdir='',                        # Directory for logs
    extra_players=None,               # Additional players to include
    number_of_left_players_agent_controls=1,  # Number of left team players controlled
    number_of_right_players_agent_controls=0, # Number of right team players controlled
    channel_dimensions=(SMM_WIDTH, SMM_HEIGHT), # Dimensions for SMM/pixels
    other_config_options={}           # Additional configuration options
)
```

Sources: [gfootball/env/__init__.py:89-225]()

### Remote Environment

For competitions and evaluations, GRF provides a remote environment interface:

```python
create_remote_environment(
    username,                         # User name for remote connection
    token,                            # Authentication token
    model_name='',                    # Model identifier for leaderboard
    track='',                         # Competition track
    stacked=False,                    # Whether to stack observations
    representation='raw',             # Observation representation
    rewards='scoring',                # Reward types
    channel_dimensions=(SMM_WIDTH, SMM_HEIGHT), # Dimensions for SMM/pixels
    include_rendering=False           # Whether to include frame rendering
)
```

Sources: [gfootball/env/__init__.py:228-269]()

## Observation System

The GRF environment supports multiple observation representations to accommodate different research needs:

```mermaid
flowchart TD
    A["Raw Observation"] --> B["Observation Wrappers"]
    B --> C["simple115/simple115v2"]
    B --> D["pixels/pixels_gray"]
    B --> E["extracted (SMM)"]
    B --> F["raw"]
    
    subgraph "Raw Observation Contents"
        G["ball position/direction"]
        H["left_team positions/directions"]
        I["right_team positions/directions"]
        J["game_mode"]
        K["score"]
        L["ball_owned_team/player"]
        M["active player"]
    end
    
    C --> N["Agent"]
    D --> N
    E --> N
    F --> N
```

### Observation Types

1. **`raw`**: The raw observation from the game engine
2. **`simple115`/`simple115v2`**: A 115-dimensional vector representation containing:
   - Ball position and direction (x,y,z)
   - One-hot encoding of ball ownership
   - One-hot encoding of active player
   - Positions and motion vectors for all players
   - One-hot encoding of game mode
3. **`pixels`**: RGB rendered view of the football field
4. **`pixels_gray`**: Grayscale rendered view 
5. **`extracted`** (aka SMM - Super Mini Map): A spatial representation with 4 planes:
   - Left team positions
   - Right team positions
   - Ball position
   - Active player position

Sources: [gfootball/env/__init__.py:34-58](), [gfootball/env/wrappers.py:96-226]()

## Wrappers System

GRF uses wrappers to modify observations, rewards, and environment behavior. The primary wrappers are:

```mermaid
classDiagram
    class "Gym Wrapper" {
        <<Abstract>>
        +env
        +step(action)
        +reset()
    }
    
    class "ObservationWrapper" {
        <<Abstract>>
        +observation(obs)
    }
    
    class "RewardWrapper" {
        <<Abstract>>
        +reward(reward)
    }
    
    "Gym Wrapper" <|-- "ObservationWrapper"
    "Gym Wrapper" <|-- "RewardWrapper"
    
    "ObservationWrapper" <|-- "Simple115StateWrapper"
    "ObservationWrapper" <|-- "PixelsStateWrapper" 
    "ObservationWrapper" <|-- "SMMWrapper"
    "ObservationWrapper" <|-- "SingleAgentObservationWrapper"
    
    "RewardWrapper" <|-- "SingleAgentRewardWrapper"
    "RewardWrapper" <|-- "CheckpointRewardWrapper"
    
    "Gym Wrapper" <|-- "FrameStack"
    "Gym Wrapper" <|-- "GetStateWrapper"
    "Gym Wrapper" <|-- "MultiAgentToSingleAgent"
    "Gym Wrapper" <|-- "PeriodicDumpWriter"
```

### Observation Wrappers

1. **`Simple115StateWrapper`**: Converts observations to a 115-dimensional vector
2. **`PixelsStateWrapper`**: Provides pixel-based observations (RGB or grayscale)
3. **`SMMWrapper`**: Provides the Super Mini Map representation
4. **`SingleAgentObservationWrapper`**: Returns observations only for the first agent in multi-agent settings

### Reward Wrappers

1. **`SingleAgentRewardWrapper`**: Returns rewards only for the first agent
2. **`CheckpointRewardWrapper`**: Adds dense rewards for moving the ball toward the opponent's goal

### Other Wrappers

1. **`FrameStack`**: Stacks multiple consecutive frames of observations
2. **`GetStateWrapper`**: Provides state saving/loading functionality
3. **`MultiAgentToSingleAgent`**: Converts multi-agent observations to single-agent format
4. **`PeriodicDumpWriter`**: Controls how frequently episode data is written to disk

Sources: [gfootball/env/wrappers.py:30-438](), [gfootball/env/__init__.py:61-86]()

## Environment Flow and Interaction

The following diagram illustrates the typical flow of interaction with the GRF environment:

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Env as "FootballEnv"
    participant Wrappers as "Wrappers"
    participant Engine as "C++ Game Engine"
    
    Agent->>Env: create_environment(...)
    Env->>Wrappers: Apply wrappers
    
    Agent->>Env: reset()
    Env->>Engine: Reset simulation
    Engine-->>Env: Initial state
    Env->>Wrappers: Process observation
    Wrappers-->>Agent: Initial observation
    
    loop Until episode ends
        Agent->>Env: step(action)
        Env->>Engine: Execute action
        Engine-->>Env: Raw observation, reward, done, info
        Env->>Wrappers: Process observation/reward
        Wrappers-->>Agent: Processed observation, reward, done, info
        
        opt State management
            Agent->>Env: get_state()
            Env->>Engine: Capture state
            Engine-->>Agent: Complete environment state
            
            Agent->>Env: set_state(state)
            Env->>Engine: Restore state
        end
    end
    
    Agent->>Env: close()
```

This flow demonstrates how agents interact with the environment:
1. Create environment with desired configuration
2. Reset environment to get initial observation
3. Repeatedly take steps with actions and process results
4. Optionally save/load states to explore alternative action sequences
5. Close environment when finished

Sources: [gfootball/doc/api.md:1-28]()

## Configuration System

The environment's behavior is controlled by a configuration system:

```mermaid
classDiagram
    class "Config" {
        -_values: dict
        -_scenario_values: dict
        +__getitem__(key)
        +__setitem__(key, value)
        +update(config)
        +get_dictionary()
        +set_scenario_value(key, value)
        +ScenarioConfig()
        +NewScenario()
        +number_of_players_agent_controls()
    }
```

Key configuration options include:

| Option | Description | Default |
|--------|-------------|---------|
| `action_set` | Which action set to use | `'default'` |
| `players` | List of player definitions | `['agent:left_players=1']` |
| `level` | Scenario to run | `'11_vs_11_stochastic'` |
| `render_resolution_x` | Horizontal rendering resolution | `1280` |
| `render_resolution_y` | Vertical rendering resolution | auto (16:9 ratio) |
| `dump_full_episodes` | Whether to dump full episodes | `False` |
| `dump_scores` | Whether to dump frames before goals | `False` |
| `write_video` | Whether to write video | `False` |
| `tracesdir` | Directory for dumps | `os.path.join(tempfile.gettempdir(), 'dumps')` |

Sources: [gfootball/env/config.py:83-161]()

## Common Usage Example

A typical usage pattern for the GRF Environment API:

```python
import gfootball.env as football_env

# Create environment
env = football_env.create_environment(
    env_name='11_vs_11_stochastic',
    representation='simple115v2',
    rewards='scoring,checkpoints',
    render=True
)

# Reset environment to get initial observation
obs = env.reset()

# Main interaction loop
done = False
while not done:
    # Agent decides on action
    action = agent.get_action(obs)
    
    # Step environment forward
    obs, reward, done, info = env.step(action)
    
    # Optional: save state
    if should_save_state:
        state = env.get_state()
        
    # Process results
    agent.process_feedback(obs, reward, done, info)

# Close environment when done
env.close()
```

Sources: [gfootball/doc/api.md:29-29]()

## Multi-Agent Support

The GRF environment supports both single-agent and multi-agent scenarios:

```mermaid
flowchart LR
    A["Environment Creation"] --> B{"Single or Multi-agent?"}
    
    B -->|"Single Agent"| C["number_of_left_players_agent_controls=1<br>number_of_right_players_agent_controls=0"]
    B -->|"Multi-agent"| D["number_of_left_players_agent_controls>1<br>or<br>number_of_right_players_agent_controls>0"]
    
    C --> E["SingleAgentObservationWrapper<br>SingleAgentRewardWrapper"]
    D --> F["Multi-agent observations<br>and rewards"]
    
    F -->|"Convert to single-agent"| G["MultiAgentToSingleAgent wrapper"]
```

When controlling multiple players:
- Observations become a list with one entry per controlled player
- Actions should be provided as a list with one entry per controlled player
- Rewards become a list with one entry per controlled player

The `MultiAgentToSingleAgent` wrapper can be used to convert between multi-agent and single-agent interfaces when needed.

Sources: [gfootball/env/__init__.py:182-216](), [gfootball/env/wrappers.py:375-438]()

---

