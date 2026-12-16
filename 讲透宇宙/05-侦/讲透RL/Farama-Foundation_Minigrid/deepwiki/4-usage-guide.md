<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/Minigrid · page 4 Usage Guide · fetched 2026-11-13 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [docs/content/basic_usage.md](docs/content/basic_usage.md)
- [docs/content/training.md](docs/content/training.md)

</details>



This guide provides comprehensive instructions on how to effectively use the Minigrid environments for reinforcement learning. It covers environment creation, interaction patterns, training agents, and manual control methods. For information about environment types and specifics, see [Environment Types](#3), and for creating custom environments, see [Creating Custom Environments](#3.4).

## Installation

Minigrid can be installed via pip:

```bash
python3 -m pip install minigrid
```

For development or contribution purposes, you can install from source:

```bash
git clone https://github.com/Farama-Foundation/Minigrid.git
cd Minigrid
python3 -m pip install -e .
```

Sources: [README.md:20-24](), [docs/content/basic_usage.md:22-36]()

## Basic Environment Interaction

Minigrid environments follow the Gymnasium API standard, making them easy to use with existing reinforcement learning frameworks. Here's the basic workflow for interacting with a Minigrid environment:

```python
import gymnasium as gym
import minigrid

# Create an environment
env = gym.make("MiniGrid-Empty-8x8-v0")

# Reset the environment
obs, info = env.reset()

# Step through the environment
for _ in range(1000):
    # Take a random action
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    
    # Reset if the episode is done
    if terminated or truncated:
        obs, info = env.reset()

# Close the environment
env.close()
```

### Environment Interaction Flow

```mermaid
sequenceDiagram
    participant "Agent" as agent
    participant "Gymnasium API" as gym
    participant "MiniGridEnv" as env
    participant "Grid" as grid

    agent->>gym: gym.make("MiniGrid-Empty-8x8-v0")
    gym->>env: Create environment
    env->>grid: Initialize grid
    gym-->>agent: Environment instance

    agent->>env: reset()
    env->>grid: Reset grid state
    env-->>agent: observation, info

    loop Until terminated or truncated
        agent->>env: step(action)
        env->>grid: Update grid based on action
        env-->>agent: observation, reward, terminated, truncated, info
        
        alt If terminated or truncated
            agent->>env: reset()
            env->>grid: Reset grid state
            env-->>agent: observation, info
        end
    end

    agent->>env: close()
```

Sources: [README.md:12-13]()

### Observation and Action Spaces

Minigrid environments provide partially observable grid-based worlds. By default, observations are dictionaries containing:

- `image`: A 3D tensor representing a partial view of the environment
- `direction`: Agent's orientation (0: right, 1: down, 2: left, 3: up)
- `mission`: Text string describing the goal

```mermaid
graph TD
    subgraph "Observation Space"
        obs["Observation Dictionary"] --> img["image: Partially Observable Grid View (CHW format)"]
        obs --> dir["direction: Agent Orientation (0-3)"]
        obs --> mission["mission: Goal Description"]
    end

    subgraph "Action Space"
        action["Discrete Actions"] --> left["Turn Left"]
        action --> right["Turn Right"]
        action --> forward["Move Forward"]
        action --> pickup["Pick Up Object"]
        action --> drop["Drop Object"]
        action --> toggle["Toggle/Activate"]
        action --> done["Done Action"]
    end
```

Sources: [README.md:29-34]()

## Using Environment Wrappers

Minigrid provides several wrappers to modify the environment's behavior or observation format:

```python
import gymnasium as gym
from minigrid.wrappers import ImgObsWrapper, RGBImgObsWrapper

# Create the base environment
env = gym.make("MiniGrid-Empty-8x8-v0")

# Wrap to get RGB image observations
env = RGBImgObsWrapper(env)  # Returns RGB image observations
env = ImgObsWrapper(env)     # Removes the dictionary wrapper

# Now observations will be image tensors
obs, info = env.reset()
```

Common wrappers include:

| Wrapper | Purpose |
|---------|---------|
| `ImgObsWrapper` | Converts dictionary obs to just the image array |
| `RGBImgObsWrapper` | Converts observation to RGB image |
| `FullyObsWrapper` | Makes the environment fully observable |
| `FlatObsWrapper` | Flattens observations for simpler processing |
| `ViewSizeWrapper` | Changes the agent's view size |
| `ActionBonus` | Adds exploration bonus to rewards |
| `PositionBonus` | Rewards for visiting new locations |

Sources: [training.md:56-57]()

## Training Agents

Minigrid environments can be trained using standard reinforcement learning libraries. Below we demonstrate training with StableBaselines3.

### Using StableBaselines3

Due to the nature of Minigrid's observation space, a custom feature extractor is typically needed when using StableBaselines3:

```python
import gymnasium as gym
import torch.nn as nn
import torch
from stable_baselines3 import PPO
from stable_baselines3.common.torch_layers import BaseFeaturesExtractor
from minigrid.wrappers import ImgObsWrapper

# Custom feature extractor for Minigrid observations
class MinigridFeaturesExtractor(BaseFeaturesExtractor):
    def __init__(self, observation_space: gym.Space, features_dim: int = 512):
        super().__init__(observation_space, features_dim)
        n_input_channels = observation_space.shape[0]
        self.cnn = nn.Sequential(
            nn.Conv2d(n_input_channels, 16, (2, 2)),
            nn.ReLU(),
            nn.Conv2d(16, 32, (2, 2)),
            nn.ReLU(),
            nn.Conv2d(32, 64, (2, 2)),
            nn.ReLU(),
            nn.Flatten(),
        )

        # Compute shape by doing one forward pass
        with torch.no_grad():
            n_flatten = self.cnn(torch.as_tensor(observation_space.sample()[None]).float()).shape[1]

        self.linear = nn.Sequential(nn.Linear(n_flatten, features_dim), nn.ReLU())

    def forward(self, observations: torch.Tensor) -> torch.Tensor:
        return self.linear(self.cnn(observations))

# Setting up the environment
env = gym.make("MiniGrid-Empty-16x16-v0")
env = ImgObsWrapper(env)  # Convert dict observation to image only

# Configure and train the agent
policy_kwargs = dict(
    features_extractor_class=MinigridFeaturesExtractor,
    features_extractor_kwargs=dict(features_dim=128),
)

model = PPO("CnnPolicy", env, policy_kwargs=policy_kwargs, verbose=1)
model.learn(total_timesteps=200000)
```

### Training Process Overview

```mermaid
graph TD
    subgraph "Minigrid Training Process"
        env["MiniGridEnv"] --> obs["Observations"]
        agent["RL Agent"] --> action["Actions"]
        obs --> agent
        action --> env
        
        wrapper["Environment Wrappers"]
        wrapper -.-> env
        
        subgraph "Feature Extraction"
            fext["Custom Feature Extractor"]
            obs --> fext
            fext --> features["Features"]
            features --> policy["Policy Network"]
        end
        
        policy --> action
    end
```

Sources: [docs/content/training.md:9-67](), [README.md:36-37]()

## Manual Control

Minigrid provides a UI application that allows you to manually control the agent using arrow keys. This is useful for testing environments and understanding their dynamics:

```bash
python -m minigrid.manual_control
```

You can specify which environment to run:

```bash
python -m minigrid.manual_control --env-id MiniGrid-Empty-8x8-v0
```

The manual control interface allows you to:
- Move the agent with arrow keys
- Pick up/drop objects and interact with the environment
- Toggle environment rendering options
- Capture screenshots of the current state

```mermaid
graph TD
    subgraph "Manual Control System"
        control["manual_control.py"] --> env["MiniGridEnv"]
        keyboard["Keyboard Input"] --> control
        control --> render["Environment Rendering"]
        
        subgraph "Key Controls"
            left["Left Arrow: Turn Left"]
            right["Right Arrow: Turn Right"]
            up["Up Arrow: Move Forward"]
            pickup["Pickup: Pick Up Object"]
            drop["Drop: Drop Object"]
            toggle["Toggle: Interact"]
        end
        
        left --> control
        right --> control
        up --> control
        pickup --> control
        drop --> control
        toggle --> control
    end
```

Sources: [docs/content/basic_usage.md:8-20]()

## Advanced Usage

### Customizing Environment Parameters

Many Minigrid environments accept parameters to customize difficulty, size, or behavior:

```python
# Create a larger empty environment with a different seed
env = gym.make("MiniGrid-Empty-v0", size=16, agent_start_pos=(1,1), agent_start_dir=0)

# Create a customized DoorKey environment
env = gym.make("MiniGrid-DoorKey-v0", size=8, max_steps=200)
```

### Environment Variants

Minigrid offers multiple variants of each environment with different configurations:

| Environment Family | Available Variants | Description |
|-------------------|-------------------|-------------|
| Empty | v0, 5x5, 6x6, 8x8, 16x16 | Empty grid of various sizes |
| DoorKey | v0, 5x5, 6x6, 8x8, 16x16 | Agent must find a key to unlock a door |
| MultiRoom | v0, N2, N4, N6 | Navigate through multiple connected rooms |
| Fetch | v0, 5x5, 6x6, 8x8 | Retrieve an object from another room |
| FourRooms | v0 | Navigate a classic four-room layout |
| LavaGap | v0, 5x5, 6x6, 8x8 | Cross gaps of lava to reach a goal |

Sources: [README.md:26-34]()

## Integration with RL Libraries

Minigrid environments integrate seamlessly with popular reinforcement learning libraries:

- **StableBaselines3**: As shown in the training section
- **RLlib**: Compatible through the standard Gymnasium interface
- **Cleanrl**: Can be used for single-file implementation training
- **rl-starter-files**: Repository with examples specifically for Minigrid

```python
# RLlib example
import ray
from ray import tune
from ray.rllib.algorithms.ppo import PPOConfig

config = (
    PPOConfig()
    .environment("MiniGrid-Empty-8x8-v0")
    .resources(num_gpus=0)
    .rollouts(num_rollout_workers=4)
    .framework("torch")
)

tune.run(
    "PPO",
    config=config.to_dict(),
    stop={"training_iteration": 200},
)
```

Sources: [README.md:36-37]()

---

