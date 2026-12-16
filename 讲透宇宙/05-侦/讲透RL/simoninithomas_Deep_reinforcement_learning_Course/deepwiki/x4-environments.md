<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO with Sonic the Hedgehog/play.py](PPO with Sonic the Hedgehog/play.py)
- [PPO with Sonic the Hedgehog/readme.md](PPO with Sonic the Hedgehog/readme.md)
- [PPO with Sonic the Hedgehog/sonic_env.py](PPO with Sonic the Hedgehog/sonic_env.py)
- [PPO with Sonic the Hedgehog/test.py](PPO with Sonic the Hedgehog/test.py)
- [PPO with Sonic the Hedgehog/utilities.py](PPO with Sonic the Hedgehog/utilities.py)
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb](Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb)
- [Policy Gradients/Cartpole/assets/catpole.png](Policy Gradients/Cartpole/assets/catpole.png)
- [Policy Gradients/Cartpole/models/checkpoint](Policy Gradients/Cartpole/models/checkpoint)
- [Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001](Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001)
- [Policy Gradients/Cartpole/models/model.ckpt.index](Policy Gradients/Cartpole/models/model.ckpt.index)
- [Policy Gradients/Cartpole/models/model.ckpt.meta](Policy Gradients/Cartpole/models/model.ckpt.meta)
- [Policy Gradients/Doom Deathmatch/assets/Preview.png](Policy Gradients/Doom Deathmatch/assets/Preview.png)
- [Policy Gradients/Doom Deathmatch/assets/doom.gif](Policy Gradients/Doom Deathmatch/assets/doom.gif)
- [Policy Gradients/Doom Deathmatch/assets/doomPG1.png](Policy Gradients/Doom Deathmatch/assets/doomPG1.png)
- [Policy Gradients/Doom Deathmatch/assets/stack.png](Policy Gradients/Doom Deathmatch/assets/stack.png)
- [RND Montezuma's revenge PyTorch/README.md](RND Montezuma's revenge PyTorch/README.md)
- [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc)
- [RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc)

</details>



This page provides an overview of the simulation environments used in the Deep Reinforcement Learning Course repository. These environments serve as virtual test beds for implementing and evaluating reinforcement learning algorithms. We'll cover how these environments are configured, preprocessed, and integrated with various reinforcement learning algorithms.

## Environment Overview

Reinforcement learning algorithms require interactive environments where agents can take actions and receive observations and rewards. This repository utilizes several popular environments across different domains:

```mermaid
graph TD
    subgraph "Environment Types"
        Classic["Classic Control"] --> Cartpole["Cartpole (OpenAI Gym)"]
        FPS["First-Person Shooters"] --> Doom["Doom (ViZDoom)"]
        FPS --> DoomDM["Doom Deathmatch (ViZDoom)"]
        Platform["Platformers"] --> Sonic["Sonic (Retro Contest)"]
        Atari["Atari Games"] --> Montezuma["Montezuma's Revenge"]
    end
    
    subgraph "Algorithms"
        Cartpole --- REINFORCE["REINFORCE Monte Carlo"]
        Doom --- REINFORCE_D["REINFORCE"]
        DoomDM --- REINFORCE_DD["REINFORCE"]
        Sonic --- A2C["Advantage Actor-Critic (A2C)"]
        Sonic --- PPO["Proximal Policy Optimization (PPO)"]
        Montezuma --- RND["Random Network Distillation (RND)"]
    end
```

Sources: 
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:14-17]()
- [Policy Gradients/Doom Deathmatch/assets/doomPG1.png]()
- [PPO with Sonic the Hedgehog/play.py:27-39]()
- [RND Montezuma's revenge PyTorch/README.md:1-3]()

## Common Environment Interfaces

All environments in this repository follow OpenAI Gym's interface paradigm, which provides a standardized way for reinforcement learning algorithms to interact with environments:

- `reset()`: Initializes the environment and returns an initial observation
- `step(action)`: Takes an action, advances the environment, and returns the next observation, reward, done flag, and info
- `observation_space`: Describes the format of observations
- `action_space`: Describes the format of valid actions

### Environment Wrappers

Wrappers are a key concept in this repository, allowing for consistent preprocessing of observations, action space modifications, and reward transformations. The Sonic environment, in particular, uses an extensive wrapper pipeline:

```mermaid
graph LR
    BaseEnv["Base Environment"] --> PreprocessFrame["PreprocessFrame Wrapper"]
    PreprocessFrame --> ActionDiscretizer["ActionDiscretizer Wrapper"]
    ActionDiscretizer --> RewardScaler["RewardScaler Wrapper"]
    RewardScaler --> AllowBacktracking["AllowBacktracking Wrapper"]
    AllowBacktracking --> FrameStack["FrameStack Wrapper"]
    FrameStack --> WrappedEnv["Fully Wrapped Environment"]
```

Sources: [PPO with Sonic the Hedgehog/sonic_env.py:20-149]()

## Classic Control Environments: Cartpole

Cartpole is a classic control problem from OpenAI Gym where the goal is to balance a pole on a moving cart.

### Configuration

The Cartpole environment is initialized with minimal configuration:

```python
env = gym.make('CartPole-v0')
env = env.unwrapped
env.seed(1)  # For reproducibility
```

### State and Action Space

| Property | Description |
|----------|-------------|
| State Space | 4-dimensional vector (cart position, cart velocity, pole angle, pole angular velocity) |
| Action Space | 2 discrete actions (move left or right) |
| Reward | +1 for every timestep the pole remains upright |
| Terminal Condition | Pole angle exceeds threshold, cart moves out of bounds, or episode length exceeds 200 |

No preprocessing is required for Cartpole's state observations, as they're already low-dimensional vectors.

Sources: 
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:99-128]()
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:143-150]()

## First-Person Shooter Environments: Doom

Doom environments use ViZDoom, a Doom-based AI research platform that provides a rich 3D visual environment.

### Configuration

The repository implements both basic Doom scenarios and a more complex Deathmatch scenario:

- Basic Doom: Navigation and target practice
- Doom Deathmatch: Competitive environment with multiple agents

### Observation and Action Space

| Property | Description |
|----------|-------------|
| Observation Space | RGB pixel frames from the game render |
| Action Space | Multiple discrete actions (move, turn, shoot, etc.) |
| Reward | Scenario-dependent (e.g., killing enemies, collecting items) |
| Terminal Condition | Death, time limit, or objective completion |

Frames from Doom typically undergo preprocessing such as grayscale conversion and resizing before being fed to neural networks.

Sources:
- [Policy Gradients/Doom Deathmatch/assets/doom.gif]()
- [Policy Gradients/Doom Deathmatch/assets/stack.png]()

## Platformer Environments: Sonic the Hedgehog

Sonic environments are based on the Retro Contest framework, allowing agents to play various Sonic games and levels.

### Configuration

The repository provides helper functions to create environments for specific Sonic levels:

```python
def make_train_1():
    return make_env(game='SonicTheHedgehog-Genesis', state='GreenHillZone.Act1')

def make_train_2():
    return make_env(game='SonicTheHedgehog-Genesis', state='GreenHillZone.Act2')
```

The Sonic environment includes a comprehensive set of wrappers:

### Preprocessing Pipeline

```mermaid
graph TD
    subgraph "Sonic Environment Preprocessing"
        Raw["Raw RGB Frame"] --> Gray["Grayscale Conversion"]
        Gray --> Resize["Resize to 96x96x1"]
        Resize --> Stack["Stack 4 Frames → 96x96x4"]
        Stack --> Normalize["Normalization"]
        Normalize --> Final["Final Observation"]
    end
```

### Wrappers

1. **PreprocessFrame**: Converts RGB frames to grayscale and resizes to 96x96
   ```python
   def observation(self, frame):
       # Set frame to gray
       frame = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
       # Resize
       frame = cv2.resize(frame, (self.width, self.height), interpolation=cv2.INTER_AREA)
       # Return frame with shape [96, 96, 1]
       return frame[:, :, None]
   ```

2. **ActionDiscretizer**: Simplifies the complex action space to a smaller set of useful actions
   ```python
   def action(self, act):
       return self._actions[act]
   ```

3. **RewardScaler**: Normalizes rewards for better training stability
   ```python
   def reward(self, reward):
       return reward * 0.01
   ```

4. **AllowBacktracking**: Specialized wrapper that prevents penalizing the agent for revisiting areas
   ```python
   def step(self, action):
       obs, rew, done, info = self.env.step(action)
       self.current_x = info['x']
       rew = max(0, self.current_x - self.max_x)
       self.max_x = max(self.max_x, self.current_x)
       return obs, rew, done, info
   ```

5. **FrameStack**: Stacks 4 consecutive frames to capture temporal information
   ```python
   # Uses baselines.common.atari_wrappers.FrameStack
   ```

### Observation and Action Space

| Property | Description |
|----------|-------------|
| Observation Space | 96x96x4 (grayscale, 4 stacked frames) |
| Action Space | 7 discrete actions (simplified from the full controller space) |
| Reward | Forward progress along the x-axis |
| Terminal Condition | Death, time limit, or level completion |

Sources:
- [PPO with Sonic the Hedgehog/sonic_env.py:20-149]()
- [PPO with Sonic the Hedgehog/play.py:27-39]()

## Atari Environments: Montezuma's Revenge

Montezuma's Revenge is an Atari game known for its sparse rewards, making it a challenging exploration problem.

### Configuration

The repository uses Random Network Distillation (RND) to tackle the exploration challenges in Montezuma's Revenge:

```python
# To run the trained model
python eval.py

# To train again the RND agent
python train.py
```

### Observation and Action Space

| Property | Description |
|----------|-------------|
| Observation Space | Processed pixel frames (typically resized and grayscale) |
| Action Space | Discrete Atari joystick actions |
| Reward | Sparse rewards for collecting items and completing levels |
| Exploration | RND provides intrinsic motivation for exploration |

Sources:
- [RND Montezuma's revenge PyTorch/README.md:1-10]()

## Environment Integration with Algorithms

The repository demonstrates how different reinforcement learning algorithms are applied to these environments:

```mermaid
graph TD
    subgraph "Environment-Algorithm Integration"
        Cartpole["Cartpole"] --> REINFORCE["REINFORCE Monte Carlo Policy Gradients"]
        Doom["Doom"] --> REINFORCE_Doom["REINFORCE with CNN"]
        Sonic["Sonic the Hedgehog"] --> A2C["A2C Algorithm"]
        Sonic --> PPO["PPO Algorithm"]
        Montezuma["Montezuma's Revenge"] --> RND["Random Network Distillation"]
    end
    
    subgraph "Environment Usage"
        REINFORCE --> StateVector["4D State Vector Input"]
        REINFORCE_Doom --> PixelInput1["Pixel Input → CNN"]
        A2C --> PixelInput2["Processed Frames → CNN"]
        PPO --> PixelInput3["Processed Frames → CNN"]
        RND --> PixelInput4["Processed Frames → CNN + Intrinsic Rewards"]
    end
```

Each algorithm is tailored to the specific characteristics of its target environment:

- **Cartpole with REINFORCE**: Uses a small fully-connected network for the low-dimensional state
- **Doom with REINFORCE**: Uses convolutional layers to process visual input
- **Sonic with A2C/PPO**: Uses deeper networks with more sophisticated optimization
- **Montezuma with RND**: Adds an exploration bonus to encourage discovering new states

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:204-245]()
- [PPO with Sonic the Hedgehog/play.py:41-43]()
- [PPO with Sonic the Hedgehog/test.py:15-26]()

## Multi-Environment Training

For algorithms like PPO and A2C, the repository supports running multiple environment instances in parallel using `SubprocVecEnv` and `DummyVecEnv` from the OpenAI Baselines library:

```python
from baselines.common.vec_env.subproc_vec_env import SubprocVecEnv
from baselines.common.vec_env.dummy_vec_env import DummyVecEnv

# For parallel environments
env = SubprocVecEnv([env_factory for _ in range(num_envs)])

# For single environment
env = DummyVecEnv([env_factory])
```

This parallelization allows for more efficient data collection and helps stabilize training by collecting diverse experiences.

Sources:
- [PPO with Sonic the Hedgehog/play.py:12-13]()
- [PPO with Sonic the Hedgehog/play.py:41-43]()

## Summary

The repository demonstrates a variety of environments with different characteristics:

| Environment | Type | Key Features | Preprocessing | Algorithm |
|-------------|------|--------------|--------------|-----------|
| Cartpole | Classic Control | Simple dynamics, low-dimensional state | None | REINFORCE |
| Doom | First-Person Shooter | 3D visuals, complex action space | Image processing | REINFORCE |
| Sonic | Platformer | 2D side-scrolling, temporal dynamics | Grayscale, resize, stack | A2C, PPO |
| Montezuma | Atari | Sparse rewards, exploration challenges | Image processing | RND |

Each environment presents unique challenges that highlight different aspects of reinforcement learning, from simple policy gradients to advanced exploration strategies.

---

