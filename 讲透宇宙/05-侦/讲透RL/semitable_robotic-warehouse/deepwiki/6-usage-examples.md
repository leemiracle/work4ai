<!-- source: DeepWiki mcp.deepwiki.com · repo semitable/robotic-warehouse · page 6 Usage Examples · fetched 2026-11-13 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [human_play.py](human_play.py)
- [rware/warehouse.py](rware/warehouse.py)

</details>



This page provides practical examples and guidance for using the RWARE (Robotic Warehouse) environment in reinforcement learning applications. It covers basic environment usage, human gameplay interaction, and more advanced usage patterns. For a more detailed explanation of environment parameters and configurations, see [Environment Types and Registration](#3.2). For details on the observation space and reward system, see [Observation Space](#3.5) and [Reward System](#3.4) respectively.

## Basic Usage

The RWARE environment is designed to be compatible with the Gymnasium framework, making it straightforward to use for reinforcement learning tasks. Below are basic usage patterns for creating and interacting with the environment.

### Environment Creation

Creating an RWARE environment is similar to creating any other Gymnasium environment:

```python
import gymnasium as gym
import rware

# Create a tiny warehouse with 2 agents
env = gym.make("rware-tiny-2ag-v2")

# Or directly without explicitly importing rware
env = gym.make("rware:rware-tiny-2ag-v2")
```

You can also specify additional parameters when creating the environment:

```python
# Create a small warehouse with 4 agents, larger sensor range, and more requested shelves
env = gym.make("rware-small-4ag-v2", sensor_range=3, request_queue_size=6)
```

Sources: [README.md:91-107]()

### Environment Information

Once created, you can access information about the environment:

```python
# Number of agents
n_agents = env.n_agents  # e.g., 2

# Action space (tuple with one space per agent)
action_space = env.action_space  # e.g., Tuple(Discrete(5), Discrete(5))

# Observation space (tuple with one space per agent)
observation_space = env.observation_space
```

Sources: [README.md:168-173]()

### Basic Interaction Loop

The following diagram illustrates the basic interaction loop between an agent and the RWARE environment:

**Basic RWARE Environment Interaction Cycle**
```mermaid
sequenceDiagram
    participant Agent as "Agent(s)"
    participant Env as "Warehouse Environment"
    
    Agent->>Env: gym.make("rware-tiny-2ag-v2")
    Env-->>Agent: env
    
    Agent->>Env: env.reset()
    Env-->>Agent: observations, info
    
    loop Interaction
        Agent->>Agent: Select actions
        Agent->>Env: env.step(actions)
        Env->>Env: Process actions
        Env->>Env: Update state
        Env->>Env: Calculate rewards
        Env-->>Agent: observations, rewards, done, truncated, info
        
        opt Visualization
            Agent->>Env: env.render()
            Env-->>Agent: Visual output
        end
        
        alt if done or truncated
            Agent->>Env: env.reset()
            Env-->>Agent: observations, info
        end
    end
    
    Agent->>Env: env.close()
```

Sources: [README.md:179-197](), [rware/warehouse.py:757-803](), [rware/warehouse.py:804-946]()

### Environment Reset and Step

To interact with the environment, you use the `reset()` and `step()` methods:

```python
# Reset the environment
observations, info = env.reset()

# Take a step in the environment
actions = env.action_space.sample()  # e.g., (1, 0) for 2 agents
next_observations, rewards, done, truncated, info = env.step(actions)

# rewards is a list with one value per agent
print(rewards)  # e.g., [0.0, 0.0]

# done is a boolean indicating if the episode is complete
print(done)  # e.g., False
```

Sources: [README.md:179-187](), [rware/warehouse.py:757-803](), [rware/warehouse.py:804-946]()

### Available Environment Configurations

The following table shows some of the available pre-configured environments:

| Environment ID | Description |
|----------------|-------------|
| rware-tiny-2ag-v2 | Tiny warehouse (10x11) with 2 agents |
| rware-small-4ag-v2 | Small warehouse (10x20) with 4 agents |
| rware-medium-6ag-v2 | Medium warehouse (16x20) with 6 agents |
| rware-large-4ag-v2 | Large warehouse (16x29) with 4 agents |
| rware-tiny-2ag-easy-v2 | Tiny warehouse, 2 agents, more shelves requested (2N) |
| rware-medium-6ag-hard-v2 | Medium warehouse, 6 agents, fewer shelves requested (N/2) |

Sources: [README.md:84-98]()

## Environment Components and Interaction

Understanding the relationship between key components of the environment is essential for effective use. The following diagram illustrates the main classes and enumerations involved in the RWARE environment:

**RWARE Environment Components and Interactions**
```mermaid
classDiagram
    class Warehouse {
        +n_agents
        +grid
        +agents[]
        +shelfs[]
        +request_queue
        +goals[]
        +reset()
        +step(actions)
        +render()
    }
    
    class Agent {
        +x, y
        +dir: Direction
        +carrying_shelf
        +has_delivered
        +req_action
    }
    
    class Shelf {
        +x, y
        +in_requested_queue
    }
    
    class Action {
        <<enumeration>>
        NOOP(0)
        FORWARD(1)
        LEFT(2)
        RIGHT(3)
        TOGGLE_LOAD(4)
    }
    
    class Direction {
        <<enumeration>>
        UP(0)
        DOWN(1)
        LEFT(2)
        RIGHT(3)
    }
    
    class RewardType {
        <<enumeration>>
        GLOBAL(0)
        INDIVIDUAL(1)
        TWO_STAGE(2)
    }
    
    class ObservationType {
        <<enumeration>>
        DICT(0)
        FLATTENED(1)
        IMAGE(2)
        IMAGE_DICT(3)
    }
    
    Warehouse "1" *-- "many" Agent
    Warehouse "1" *-- "many" Shelf
    Warehouse --> RewardType
    Warehouse --> ObservationType
    Agent --> Direction
    Agent --> Action: "takes"
    Agent "0..1" --> "0..1" Shelf: "carries"
```

Sources: [rware/warehouse.py:31-56](), [rware/warehouse.py:73-137](), [rware/warehouse.py:140-958]()

## Human Play Interface

The repository includes a dedicated script for interacting with the environment as a human player. This is useful for understanding environment dynamics and debugging agent behavior.

### Running Human Play

To interact with the environment directly, you can use the `human_play.py` script:

```bash
python human_play.py --env rware-tiny-2ag-v2
```

You can also specify additional parameters:

```bash
python human_play.py --env rware-small-4ag-v2 --max_steps 1000 --display_info
```

Sources: [README.md:200-206](), [human_play.py:1-186]()

### Human Play Controls

The following table lists the available controls for the human play interface:

| Key | Action |
|-----|--------|
| Up Arrow | Move current agent forward |
| Left/Right Arrow | Rotate current agent left/right |
| P/L | Pickup/drop shelf |
| SPACE | Do nothing |
| TAB | Change the current agent |
| R | Reset the environment |
| H | Show help |
| D | Toggle display of agent info |
| ESC | Exit |

Sources: [README.md:211-221](), [human_play.py:5-14](), [human_play.py:77-86]()

**Human Play Interaction Flow**
```mermaid
flowchart TB
    Start["human_play.py"]
    Init["Initialize Environment\nInteractiveRWAREEnv"]
    Reset["Reset Environment\nenv.reset()"]
    Render["Render Environment\nenv.render()"]
    KeyboardInput["Capture Keyboard Input\n_key_press()"]
    ProcessAction["Process Action\nAction.FORWARD, Action.LEFT, etc."]
    ExecuteAction["Execute Action\nenv.step(actions)"]
    DisplayInfo["Display Information\n_display_info()"]
    End["Close Environment\nenv.close()"]
    
    Start --> Init
    Init --> Reset
    Reset --> Render
    Render --> KeyboardInput
    
    KeyboardInput --> |"Movement Keys"| ProcessAction
    KeyboardInput --> |"TAB"| ChangeAgent["Change Current Agent"]
    KeyboardInput --> |"R"| ResetEnv["Reset Environment"]
    KeyboardInput --> |"ESC"| End
    KeyboardInput --> |"H"| ShowHelp["Show Help"]
    KeyboardInput --> |"D"| ToggleInfo["Toggle Display Info"]
    
    ProcessAction --> ExecuteAction
    ChangeAgent --> Render
    ResetEnv --> Reset
    ShowHelp --> Render
    ToggleInfo --> Render
    
    ExecuteAction --> |"if display_info"| DisplayInfo
    ExecuteAction --> |"if done"| Reset
    ExecuteAction --> Render
    
    DisplayInfo --> Render
```

Sources: [human_play.py:47-179]()

## Advanced Usage Examples

### Custom Warehouse Layouts

You can create environments with custom layouts using the `layout` parameter:

```python
import gymnasium as gym
import rware

# Define a custom layout where:
# '.' represents highways
# 'x' represents shelf locations
# 'g' represents goal locations
layout = """
.......
...x...
..x.x..
.x...x.
..x.x..
...x...
.g...g.
"""

# Create environment with the custom layout
env = gym.make("rware:rware-tiny-2ag-v2", layout=layout)
```

Sources: [README.md:109-130]()

### Observation Types

The RWARE environment supports different observation types that can be specified when creating the environment. The following diagram illustrates the relationships between different observation types:

**RWARE Observation Types Hierarchy**
```mermaid
flowchart TD
    ObsType["ObservationType Enum"]
    ObsType --> DICT["DICT (0)"]
    ObsType --> FLATTENED["FLATTENED (1)"]
    ObsType --> IMAGE["IMAGE (2)"]
    ObsType --> IMAGE_DICT["IMAGE_DICT (3)"]
    
    DICT --> DictObs["Dictionary Observation\n- self: location, direction, etc.\n- sensors: nearby agents/shelves"]
    FLATTENED --> FlatObs["Flattened Vector\n- Converted from Dictionary"]
    IMAGE --> ImgObs["Image Observation\n- Shelves, Agents, Goals as channels"]
    IMAGE_DICT --> ImgDictObs["Image + Feature Vector\n- Combined observation"]
    
    subgraph "Image Layers"
        ImgLayers["ImageLayer Enum"]
        ImgLayers --> SHELVES["SHELVES (0)"]
        ImgLayers --> REQUESTS["REQUESTS (1)"]
        ImgLayers --> AGENTS["AGENTS (2)"]
        ImgLayers --> AGENT_DIRECTION["AGENT_DIRECTION (3)"]
        ImgLayers --> AGENT_LOAD["AGENT_LOAD (4)"]
        ImgLayers --> GOALS["GOALS (5)"]
        ImgLayers --> ACCESSIBLE["ACCESSIBLE (6)"]
    end
    
    ImgObs -.-> ImgLayers
    ImgDictObs -.-> ImgLayers
```

Sources: [rware/warehouse.py:52-71](), [rware/warehouse.py:352-417]()

### Working with Observations

Depending on the observation type, you'll receive different data structures. Here's how to work with each type:

```python
# Dictionary observation (ObservationType.DICT)
observations, _ = env.reset()
for agent_idx, obs in enumerate(observations):
    agent_location = obs["self"]["location"]
    agent_direction = obs["self"]["direction"]
    agent_carrying = obs["self"]["carrying_shelf"]
    
    # Access sensor data (nearby agents and shelves)
    for sensor_idx, sensor in enumerate(obs["sensors"]):
        has_agent = sensor["has_agent"]
        has_shelf = sensor["has_shelf"]
        shelf_requested = sensor["shelf_requested"]

# Flattened observation (ObservationType.FLATTENED)
# Already a vector, can be directly used in most RL algorithms

# Image observation (ObservationType.IMAGE)
# Contains image layers as specified in image_observation_layers

# Image dictionary observation (ObservationType.IMAGE_DICT)
for agent_idx, obs in enumerate(observations):
    image_data = obs["image"]  # Image layers
    feature_data = obs["features"]  # Feature vector
```

Sources: [rware/warehouse.py:598-744]()

### Example: Complete Training Loop

Here's an example of a complete training loop using the RWARE environment:

```python
import gymnasium as gym
import numpy as np
import rware

# Create the environment
env = gym.make("rware-tiny-2ag-v2")
n_agents = env.n_agents

# Initialize parameters
episodes = 1000
max_steps = 200

for episode in range(episodes):
    # Reset the environment
    observations, _ = env.reset()
    episode_rewards = np.zeros(n_agents)
    
    for step in range(max_steps):
        # Sample random actions (replace with your agent's policy)
        actions = env.action_space.sample()
        
        # Take a step in the environment
        next_observations, rewards, done, truncated, info = env.step(actions)
        
        # Update observations
        observations = next_observations
        
        # Accumulate rewards
        episode_rewards += np.array(rewards)
        
        # Optional: render the environment
        env.render()
        
        # Check if episode is done
        if done or truncated:
            break
    
    print(f"Episode {episode+1}, Rewards: {episode_rewards}")

# Close the environment
env.close()
```

Sources: [README.md:152-197](), [rware/warehouse.py:1043-1054]()

## Common Patterns and Best Practices

### Working with Multi-Agent Environments

Since RWARE is a multi-agent environment, it's important to handle the multi-agent aspects appropriately:

1. **Action Selection**: Provide actions for all agents in each step
2. **Observation Processing**: Process observations for each agent separately
3. **Reward Allocation**: Handle rewards based on the chosen reward type (global, individual, or two-stage)

### Handling Sparse Rewards

The RWARE environment can have sparse rewards, especially in larger warehouses or with fewer requested shelves. Some strategies to handle this:

1. **Curriculum Learning**: Start with smaller, easier environments and gradually increase difficulty
2. **Reward Shaping**: Add auxiliary rewards for intermediate steps (e.g., getting closer to requested shelves)
3. **Exploration Strategies**: Use exploration techniques like intrinsic motivation or count-based exploration

### Visualization and Debugging

To visualize and debug your agent's behavior:

1. Use `env.render()` to visualize the environment during training
2. Use the human play interface to understand environment dynamics
3. Print intermediate observations and actions to debug agent behavior

```python
# Example of debugging output
observations, _ = env.reset()
for agent_idx, obs in enumerate(observations):
    print(f"Agent {agent_idx} observation: {obs}")

actions = env.action_space.sample()
print(f"Actions: {actions}")

next_observations, rewards, done, truncated, info = env.step(actions)
print(f"Rewards: {rewards}")
print(f"Done: {done}")
print(f"Info: {info}")
```

Sources: [README.md:152-197](), [rware/warehouse.py:1043-1054]()

---

This page provides examples and guidance for using the RWARE environment in reinforcement learning applications. For more detailed information about specific components, refer to the related wiki pages listed at the beginning of this document.

---

