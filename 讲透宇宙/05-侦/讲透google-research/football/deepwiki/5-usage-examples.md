<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/football · page 5 Usage Examples · fetched 2026-11-24 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gfootball/colabs/gfootball_example_from_prebuild.ipynb](gfootball/colabs/gfootball_example_from_prebuild.ipynb)
- [gfootball/colabs/gfootball_example_from_scratch.ipynb](gfootball/colabs/gfootball_example_from_scratch.ipynb)

</details>



This document provides practical examples of how to use the Google Research Football (GRF) environment for reinforcement learning research and experimentation. It covers basic environment interaction, configurations, observation types, action spaces, rendering options, and advanced usage patterns. For installation instructions, see [Installation](#2).

## Basic Environment Interaction

The most basic interaction with the GRF environment follows the standard gym interface pattern. Here's a minimal example showing how to create an environment, reset it, and take random actions:

```python
import gfootball.env as football_env

# Create a simple environment with the academy_empty_goal_close scenario
env = football_env.create_environment(
    env_name="academy_empty_goal_close", 
    stacked=False,
    logdir='/tmp/football', 
    write_goal_dumps=False, 
    write_full_episode_dumps=False, 
    render=False
)

# Reset the environment to get initial observation
env.reset()

# Run random actions for some steps
steps = 0
while True:
    # Sample a random action from the action space
    obs, rew, done, info = env.step(env.action_space.sample())
    steps += 1
    
    # Optional: print progress
    if steps % 100 == 0:
        print(f"Step {steps} Reward: {rew}")
        
    # Check if episode is done
    if done:
        break

print(f"Steps: {steps} Reward: {rew:.2f}")
```

This pattern forms the foundation for any interaction with the environment.

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Environment Interaction Flow

The following diagram illustrates the standard interaction flow between an agent and the GRF environment:

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Env as "football_env"
    participant Core as "football_env_core"
    participant Engine as "C++ Game Engine"
    
    Agent->>Env: reset()
    Env->>Core: reset()
    Core->>Engine: reset(scenario_config)
    Engine-->>Core: initial_observation
    Core-->>Env: processed_observation
    Env-->>Agent: initial_state
    
    loop Until done=True
        Agent->>Env: step(action)
        Env->>Core: step(action)
        Core->>Engine: action(players, action_id)
        Engine->>Engine: simulate()
        Engine-->>Core: raw_observation, reward, done, info
        Core-->>Env: processed_observation, reward, done, info
        Env-->>Agent: observation, reward, done, info
    end
```

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Environment Configuration Options

The `create_environment` function provides numerous configuration options to customize the environment:

```python
env = football_env.create_environment(
    # Basic configuration
    env_name="11_vs_11_stochastic",  # Scenario name
    stacked=False,                   # Whether to stack multiple frames
    
    # Observation options
    representation="simple115",      # Observation representation type
    
    # Logging options
    logdir='/tmp/football',          # Directory for logs
    write_goal_dumps=False,          # Whether to write goal dumps
    write_full_episode_dumps=False,  # Whether to write full episode dumps
    dump_frequency=1,                # How often to write dumps
    
    # Rendering options
    render=False,                    # Whether to render the game
    
    # Multi-agent options
    number_of_left_players_agent_controls=1,  # Number of left players controlled
    number_of_right_players_agent_controls=0, # Number of right players controlled
    
    # Control options
    other_config_options={}          # Other configuration options
)
```

The following diagram shows the key configuration components:

```mermaid
graph TD
    subgraph "Environment Configuration"
        A["env_name"] --> B["Scenario Selection"]
        C["representation"] --> D["Observation Type"]
        E["rewards"] --> F["Reward Function"]
        G["stacked"] --> H["Frame Stacking"]
        I["number_of_left/right_players_agent_controls"] --> J["Multi-Agent Setup"]
        K["logdir"] --> L["Logging Directory"]
        M["write_goal/full_episode_dumps"] --> N["Event Recording"]
        O["render"] --> P["Visualization"]
    end
    
    B --> Q["football_env.create_environment()"]
    D --> Q
    F --> Q
    H --> Q
    J --> Q
    L --> Q
    N --> Q
    P --> Q
```

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Available Scenarios

GRF comes with a variety of built-in scenarios, ranging from simple skill-focused tasks to full matches:

| Scenario Name | Description | Difficulty |
|---------------|-------------|------------|
| academy_empty_goal_close | Score from close range with no goalkeeper | Beginner |
| academy_empty_goal | Score with no goalkeeper | Beginner |
| academy_run_to_score | Run to a good position and score | Beginner |
| academy_run_to_score_with_keeper | Run to a good position and score with keeper | Intermediate |
| academy_pass_and_shoot_with_keeper | Pass to teammate and score with keeper | Intermediate |
| academy_corner | Score from a corner situation | Intermediate |
| 11_vs_11_stochastic | Full game with 11 players on each team | Advanced |
| 11_vs_11_kaggle | Kaggle competition version | Advanced |

You can specify these scenarios using the `env_name` parameter:

```python
# Create an environment with the academy_corner scenario
env = football_env.create_environment(env_name="academy_corner")
```

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Observation Types

GRF supports multiple observation types that provide different representations of the game state:

```mermaid
graph TD
    subgraph "Observation Formats"
        A["Simple115"] --> D["Dense Vector (115 values)"]
        B["Pixels"] --> E["RGB Rendered Game (720x1280x3)"]
        C["SMM"] --> F["Simplified Spatial Maps (Multiple 72x96 channels)"]
    end
    
    subgraph "Wrapper Classes"
        G["SimpleStateWrapper"]
        H["PixelsStateWrapper"]
        I["SMMWrapper"]
    end
    
    D --> G
    E --> H
    F --> I
    
    G --> J["Agent Policy"]
    H --> J
    I --> J
```

Each observation type can be selected using the `representation` parameter:

```python
# Dense vector representation (default)
env_simple = football_env.create_environment(
    env_name="academy_empty_goal_close",
    representation="simple115"
)

# Pixel-based representation
env_pixels = football_env.create_environment(
    env_name="academy_empty_goal_close",
    representation="pixels"
)

# Simplified Match Mode (SMM) representation
env_smm = football_env.create_environment(
    env_name="academy_empty_goal_close",
    representation="extracted"
)
```

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Action Spaces

GRF provides different action spaces of varying complexity:

| Action Set | Description | Number of Actions |
|------------|-------------|------------------|
| default | Basic actions (move, shoot, pass, etc.) | 19 |
| full | Full control with more fine-grained actions | 21+ |

You can select the action set when creating the environment:

```python
# Default action set
env_default = football_env.create_environment(
    env_name="academy_empty_goal_close",
    action_set="default"
)

# Full action set
env_full = football_env.create_environment(
    env_name="academy_empty_goal_close",
    action_set="full"
)
```

To take an action, simply call the `step` method with an action ID:

```python
# Take the "idle" action (do nothing)
observation, reward, done, info = env.step(0)

# Take the "top" action (move up)
observation, reward, done, info = env.step(1)

# Take the "shoot" action 
observation, reward, done, info = env.step(12)
```

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Advanced Usage Examples

### Multi-Agent Control

You can control multiple players on a team:

```python
# Control 3 players on the left team
env_multi = football_env.create_environment(
    env_name="academy_3_vs_1_with_keeper",
    number_of_left_players_agent_controls=3
)

# After reset, you get one observation per controlled player
observations = env_multi.reset()

# When taking a step, provide one action per controlled player
actions = [env_multi.action_space.sample() for _ in range(3)]
observations, rewards, done, info = env_multi.step(actions)
```

### Recording Episodes

You can record episodes for later analysis:

```python
# Enable full episode recording
env_record = football_env.create_environment(
    env_name="academy_empty_goal_close",
    logdir='/tmp/football_recordings',
    write_full_episode_dumps=True,
    dump_frequency=1
)
```

### Custom Reward Functions

GRF supports different reward functions:

```python
# Use the scoring,checkpoints reward
env_reward = football_env.create_environment(
    env_name="academy_empty_goal_close",
    rewards="scoring,checkpoints"
)

# Available rewards include:
# - scoring: +1 for goal, -1 for opponent goal
# - checkpoints: additional rewards for moving toward goal
# - scoring,checkpoints: combination of both
```

```mermaid
graph TD
    subgraph "Advanced Features"
        A["Multi-Agent Control"] --> G["Cooperative/Competitive Policies"]
        B["Episode Recording"] --> H["Analysis & Visualization"]
        C["Custom Rewards"] --> I["Task-Specific Training"]
        D["Replay System"] --> J["Imitation Learning"]
        E["State Saving/Loading"] --> K["Environment Checkpointing"]
        F["Scenario Configuration"] --> L["Custom Training Scenarios"]
    end
    
    G --> M["Research Applications"]
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M
```

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Using the Environment in Google Colab

GRF can be easily used in Google Colab, which is particularly useful for running experiments without needing to set up a local environment. The following steps show how to install and run GRF in Colab:

```python
# Install dependencies
!apt-get update
!apt-get install libsdl2-gfx-dev libsdl2-ttf-dev

# Clone the repository
!git clone -b v2.9 https://github.com/google-research/football.git
!mkdir -p football/third_party/gfootball_engine/lib

# Download pre-built engine binary
!wget https://storage.googleapis.com/gfootball/prebuilt_gameplayfootball_v2.8.so -O football/third_party/gfootball_engine/lib/prebuilt_gameplayfootball.so

# Install the package
!cd football && GFOOTBALL_USE_PREBUILT_SO=1 python3 -m pip install .
```

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:44-53]()

## Performance Considerations

When running GRF, consider these performance tips:

1. **Rendering:** Disable rendering (`render=False`) during training to improve performance
2. **Observation Type:** Simple115 is much faster than pixels or SMM
3. **Dump Frequency:** Set appropriate `dump_frequency` to avoid excessive disk I/O
4. **Stacking:** Disable stacking (`stacked=False`) if you don't need frame history

These optimizations can significantly improve training speed, especially on resource-constrained systems.

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Integration with ML Frameworks

GRF follows the OpenAI Gym interface, making it easy to integrate with popular ML frameworks:

```python
# Example with a simple random policy
import numpy as np
import gfootball.env as football_env

env = football_env.create_environment(env_name="academy_empty_goal_close")
obs = env.reset()

# Run for 1000 steps or until episode ends
for _ in range(1000):
    # Replace this with your ML model's action selection
    action = env.action_space.sample()
    
    # Take a step in the environment
    obs, reward, done, info = env.step(action)
    
    if done:
        break
```

For more complex integrations with frameworks like TensorFlow or PyTorch, see the corresponding framework documentation on using OpenAI Gym environments.

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

---

