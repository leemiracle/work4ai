<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/football · page 6 Advanced Features · fetched 2026-11-24 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gfootball/env/football_env_core.py](gfootball/env/football_env_core.py)
- [gfootball/env/football_env_test.py](gfootball/env/football_env_test.py)
- [gfootball/env/observation_processor.py](gfootball/env/observation_processor.py)

</details>



The Google Research Football (GRF) environment provides several advanced features that enable researchers to implement complex reinforcement learning experiments, debug behaviors, capture environment states, and analyze agent performance. This document covers the key advanced features of the GRF environment, including state management, environment dumps, custom rendering options, and observation processing capabilities.

For basic environment usage and API information, see [Environment API](#3).

## State Management

The GRF environment offers a powerful state management system that allows you to capture, save, and restore the complete state of a football game. This feature is particularly useful for:

- Implementing experience replay with exact state reproduction
- Creating demonstrations from specific game situations
- Debugging agent behavior from particular game states
- Implementing Monte Carlo Tree Search or similar algorithms that require state rollbacks

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "FootballEnv"
    participant Core as "FootballEnvCore"
    participant Engine as "GameEngine"
    
    Agent->>Env: get_state()
    Env->>Core: get_state(to_pickle)
    Core->>Engine: get_state(pickle)
    Engine-->>Core: serialized state
    Core-->>Env: state
    Env-->>Agent: state
    
    Note over Agent,Engine: Later in training...
    
    Agent->>Env: set_state(state)
    Env->>Core: set_state(state)
    Core->>Engine: set_state(state)
    Engine-->>Core: unpickled state
    Core-->>Env: restore complete
    Env-->>Agent: unpickled state
```

Sources: [gfootball/env/football_env_core.py:386-404]()

The state includes:
- Game state (ball position, player positions, score, etc.)
- Environment state (previous score difference, game mode, etc.)
- Observation history
- Sticky action states

Example usage:

```python
# Save the current state
state = env.get_state()

# Run some steps
for _ in range(10):
    obs, reward, done, info = env.step(action)
    
# Restore to the previous state
env.set_state(state)
```

State management works across episode boundaries, meaning you can restore a state even after calling `reset()` or after an episode terminates with `done=True`.

Sources: [gfootball/env/football_env_test.py:410-452](), [gfootball/env/football_env_test.py:659-686]()

## Environment Dumps and Replays

GRF provides a comprehensive dump system for capturing episodes or specific game events for later analysis. These dumps can include:

1. Full episode recordings
2. Video files of gameplay
3. Observation data for replay
4. Debug information

```mermaid
graph TD
    subgraph "Dump Configuration"
        A["DumpConfig"] --> B["Max Count: Limit on dumps"]
        A --> C["Steps Before: History length"]
        A --> D["Steps After: Future frames"]
        A --> E["Min Frequency: Time between dumps"]
    end
    
    subgraph "Dump Triggers"
        F["Score Event"] --> J["Dump"]
        G["Episode End"] --> J
        H["Manual Trigger"] --> J
        I["Shutdown"] --> J
    end
    
    subgraph "Dump Output"
        J --> K["Video Recording (.avi/.webm)"]
        J --> L["Serialized Observations (.dump)"]
        J --> M["Debug Information"]
    end
    
    N["ObservationProcessor"] --> A
    N --> J
```

Sources: [gfootball/env/observation_processor.py:50-65](), [gfootball/env/observation_processor.py:202-362]()

The environment automatically creates dumps in several scenarios:
- When a goal is scored (`'score'` dump)
- When the opponent scores (`'lost_score'` dump)
- When an episode ends (`'episode_done'` dump)
- When the environment shuts down (`'shutdown'` dump)

You can also manually trigger dumps at any point:

```python
env.write_dump('custom_event')
```

Dump configuration can be set through the environment config:

```python
env = gfootball.env.create_environment(
    dump_full_episodes=True,
    dump_scores=True,
    tracesdir='/path/to/traces'
)
```

The dumps are written to the specified `tracesdir` directory and include:
- `.dump` files: Serialized observations and debug information
- Video files: Visual recordings of the episode in the specified format

The dump system uses a buffer to maintain the history of observations, allowing it to include frames that occurred before the dump was triggered.

Sources: [gfootball/env/observation_processor.py:404-524](), [gfootball/env/football_env_core.py:409-410]()

## Custom Rendering and Visualization

GRF provides flexible rendering capabilities that allow you to visualize the environment in different ways:

```mermaid
graph TD
    subgraph "Rendering Modes"
        A["Dynamic Rendering"] --> B["Enable/Disable on demand"]
        C["Fixed Resolution"] --> D["Configure width/height"]
        E["Output Formats"] --> F["RGB Array"]
        E --> G["Human Display"]
    end
    
    subgraph "Visualization Elements"
        H["Game Stats"] --> I["Score"]
        H --> J["Ball Possession"]
        H --> K["Step Counter"]
        L["Player Info"] --> M["Sticky Actions"]
        L --> N["Directions"]
        L --> O["Active Players"]
    end
    
    P["TextWriter"] --> H
    P --> L
    Q["render()"] --> A
    Q --> E
    R["disable_render()"] --> B
```

Sources: [gfootball/env/football_env_core.py:412-446](), [gfootball/env/observation_processor.py:67-196]()

The rendering system allows:

1. **Dynamic rendering**: Enable or disable rendering on demand using `env.render()` and `env.disable_render()`
2. **Custom display statistics**: Add debug text and information to the rendered frames
3. **Multiple rendering formats**: Get frames as RGB arrays or display them directly

Example of enabling rendering and adding custom statistics:

```python
# Enable rendering
env.render()

# Configure custom display stats
env_config = {
    'custom_display_stats': ['Agent Score: 0.75', 'Step: 1000'],
    'display_game_stats': True
}
```

The rendering system includes a `TextWriter` class that provides methods for adding text, tables, and arrows to the rendered frames, making it easy to visualize complex game states and agent information.

Sources: [gfootball/env/observation_processor.py:67-196](), [gfootball/env/football_env_test.py:285-305]()

## Observation Processing and Debugging

The GRF environment provides advanced observation processing capabilities through the `ObservationProcessor` class:

```mermaid
flowchart TD
    subgraph "Observation Flow"
        A["Raw Game State"] --> B["ObservationProcessor"]
        B --> C["ObservationState"]
        C --> D["Processed Observation"]
        C --> E["Debug Information"]
        C --> F["Reward Signal"]
        C --> G["Additional Frames"]
    end
    
    subgraph "Debugging Features"
        H["add_debug()"] --> E
        I["add_frame()"] --> G
        J["write_dump()"] --> K["Dumps"]
    end
    
    L["Environment State"] --> A
    B --> M["Agent"]
    K --> N["Analysis Tools"]
```

Sources: [gfootball/env/observation_processor.py:365-402](), [gfootball/env/observation_processor.py:403-525]()

The observation processor:

1. Maintains a history of observations for dump creation
2. Allows adding debug information to observations
3. Processes raw observations into the format expected by agents
4. Manages the creation of dumps based on configurable triggers

You can use the observation processor to add custom debug information:

```python
# Access via env._trace in custom wrappers
env._trace.add_debug("Custom debug message")
```

The observation processor also implements trajectory tracking that monitors game events like ball possession changes, score changes, and game mode changes, which can be used to implement custom rewards or debugging information.

Sources: [gfootball/env/football_env_core.py:153-271]()

## Tracker Setup and Validation

GRF includes a tracker system for validating environment behavior and measuring performance:

```python
env.tracker_setup(start, end)
```

This feature is primarily used for testing but can be valuable for validating that environment behavior is consistent across different runs or configurations.

Sources: [gfootball/env/football_env_test.py:84-91](), [gfootball/env/football_env_core.py:406-407]()

## Event Handling and Game Logic

The environment includes advanced event handling for detecting and responding to game events:

```mermaid
graph TD
    subgraph "Game Events"
        A["Score Change"] --> H["Reward Signal"]
        B["Possession Change"] --> I["Episode Termination"]
        C["Game Mode Change"] --> J["Game Flow Control"]
        D["Out of Play"] --> I
        E["Time Limit"] --> I
    end
    
    subgraph "Configuration Options"
        F["end_episode_on_score"] --> A
        G["end_episode_on_out_of_play"] --> D
        K["end_episode_on_possession_change"] --> B
        L["game_duration"] --> E
    end
    
    M["Environment Step"] --> A
    M --> B
    M --> C
    M --> D
    M --> E
```

Sources: [gfootball/env/football_env_core.py:201-240]()

These event handlers can be configured through the environment configuration:

```python
env = gfootball.env.create_environment(
    end_episode_on_score=True,
    end_episode_on_out_of_play=True,
    end_episode_on_possession_change=True,
    game_duration=1000
)
```

This allows for creating custom scenarios with specific termination conditions and reward structures.

## Integration with Custom Wrappers

Many of these advanced features can be extended through custom environment wrappers. For more information on creating custom wrappers, see [Custom Wrappers](#6.1).

Sources: [gfootball/env/football_env_test.py:138-214]()

---

