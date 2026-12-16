<!-- source: DeepWiki mcp.deepwiki.com · repo qgallouedec/panda-gym · page 5 Usage Guide · fetched 2026-11-13 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_static/notebook/PickAndPlace.ipynb](docs/_static/notebook/PickAndPlace.ipynb)
- [docs/custom/custom_env.rst](docs/custom/custom_env.rst)
- [docs/usage/manual_control.rst](docs/usage/manual_control.rst)
- [docs/usage/save_restore_state.rst](docs/usage/save_restore_state.rst)
- [examples/PickAndPlace.ipynb](examples/PickAndPlace.ipynb)
- [examples/reach.py](examples/reach.py)
- [examples/rgb_rendering.py](examples/rgb_rendering.py)

</details>



This page provides practical guidance for interacting with panda-gym environments through the gymnasium API. It covers the basic workflow patterns, environment lifecycle, and common usage scenarios.

For detailed information on specific topics, see:
- **Basic Interaction**: [5.1](#5.1) - Detailed explanation of the gymnasium API methods
- **Rendering Options**: [5.2](#5.2) - Visual output and display modes
- **Manual Control**: [5.3](#5.3) - Writing deterministic control policies
- **State Management**: [5.4](#5.4) - Save and restore functionality for advanced control
- **Training with RL**: [6](#6) - Integration with reinforcement learning frameworks

---

## Environment Interaction Workflow

The following diagram illustrates the standard interaction pattern with panda-gym environments:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Gym as "gymnasium.make()"
    participant Env as "PandaEnv"
    participant Sim as "PyBullet Simulation"
    
    User->>Gym: "gym.make('PandaReach-v3', render_mode='human')"
    Gym->>Env: "Instantiate environment"
    Env->>Sim: "Initialize robot and task"
    Gym-->>User: "env instance"
    
    User->>Env: "reset()"
    Env->>Sim: "Reset robot and task states"
    Sim-->>Env: "Initial state"
    Env-->>User: "observation, info"
    
    loop "Episode"
        User->>Env: "step(action)"
        Env->>Sim: "Apply action to robot"
        Sim->>Sim: "Advance physics simulation"
        Sim-->>Env: "New state"
        Env->>Env: "compute_reward(), is_success()"
        Env-->>User: "obs, reward, terminated, truncated, info"
        
        alt "Episode ends"
            User->>Env: "reset()"
            Env-->>User: "observation, info"
        end
    end
    
    User->>Env: "close()"
    Env->>Sim: "Disconnect physics engine"
```

**Sources**: [README.md:34-50](), [examples/reach.py:1-17](), [examples/PickAndPlace.ipynb:48-64]()

---

## Basic Usage Pattern

The minimal usage pattern follows the standard gymnasium interface:

```mermaid
graph TB
    Import["import gymnasium as gym<br/>import panda_gym"]
    Make["env = gym.make('PandaReach-v3')"]
    Reset["observation, info = env.reset()"]
    Loop["Episode Loop"]
    Sample["action = env.action_space.sample()"]
    Step["obs, reward, terminated,<br/>truncated, info = env.step(action)"]
    Check{"terminated or<br/>truncated?"}
    ResetAgain["observation, info = env.reset()"]
    Close["env.close()"]
    
    Import-->Make
    Make-->Reset
    Reset-->Loop
    Loop-->Sample
    Sample-->Step
    Step-->Check
    Check-->|"Yes"|ResetAgain
    ResetAgain-->Loop
    Check-->|"No"|Loop
    Loop-->|"After N steps"|Close
    
    style Make fill:#f9f9f9
    style Reset fill:#f9f9f9
    style Step fill:#f9f9f9
    style Close fill:#f9f9f9
```

**Sources**: [README.md:34-50](), [examples/reach.py:1-17]()

---

## Usage Scenarios

The following table summarizes common usage patterns and their purposes:

| Scenario | Render Mode | Action Source | Typical Use Case | Example File |
|----------|-------------|---------------|------------------|--------------|
| **Random Exploration** | `"human"` or `None` | `env.action_space.sample()` | Testing environment, debugging | [examples/reach.py:1-17]() |
| **Manual Control** | `"human"` | Deterministic policy based on observations | Algorithm development, baseline testing | [docs/usage/manual_control.rst:8-26]() |
| **RL Training** | `None` | RL agent policy | Training reinforcement learning agents | See [6](#6) |
| **Video Recording** | `"rgb_array"` | Any action source | Creating demonstrations, recording rollouts | [examples/rgb_rendering.py:1-25]() |
| **State Search** | Any | Lookahead search algorithms | Planning, model-based control | [docs/usage/save_restore_state.rst:8-42]() |

**Sources**: [README.md:34-50](), [examples/reach.py:1-17](), [examples/rgb_rendering.py:1-25](), [docs/usage/manual_control.rst:1-30](), [docs/usage/save_restore_state.rst:1-42]()

---

## Environment Creation Options

When creating environments with `gym.make()`, the following parameters are commonly used:

```mermaid
graph LR
    Make["gym.make()"]
    EnvID["env_id<br/>e.g., 'PandaReach-v3'"]
    RenderMode["render_mode<br/>'human' | 'rgb_array' | None"]
    
    Variants["Environment Variants"]
    Control["Control Type:<br/>joints vs ee"]
    Reward["Reward Type:<br/>sparse vs dense"]
    Task["Task Type:<br/>Reach, Push, Slide,<br/>PickAndPlace, Stack, Flip"]
    
    Make-->EnvID
    Make-->RenderMode
    
    EnvID-.->Variants
    Variants-->Task
    Variants-->Control
    Variants-->Reward
    
    style Make fill:#f9f9f9
    style Variants fill:#f9f9f9
```

The environment ID encodes three configuration choices:
- **Task type**: Which manipulation task to perform (6 options)
- **Control mode**: Joint-level or end-effector control (encoded in ID suffix)
- **Reward type**: Sparse or dense rewards (Dense suffix optional)

For details on environment variants, see [4.1](#4.1).

**Sources**: [README.md:34-50](), [examples/reach.py:5](), [examples/PickAndPlace.ipynb:51]()

---

## Observation and Action Spaces

All panda-gym environments use a goal-conditioned observation space structure:

```mermaid
graph TB
    ObsSpace["observation<br/>(Dict Space)"]
    
    Observation["'observation' key<br/>Robot + object state"]
    Achieved["'achieved_goal' key<br/>Current task achievement"]
    Desired["'desired_goal' key<br/>Target task goal"]
    
    ObsSpace-->Observation
    ObsSpace-->Achieved
    ObsSpace-->Desired
    
    RobotState["Robot: position,<br/>velocity, finger state"]
    ObjectState["Objects: position,<br/>velocity, orientation"]
    
    Observation-->RobotState
    Observation-->ObjectState
    
    AchGoal["Current object position<br/>or orientation"]
    Achieved-->AchGoal
    
    DesGoal["Target object position<br/>or orientation"]
    Desired-->DesGoal
    
    style ObsSpace fill:#f9f9f9
    style Observation fill:#f9f9f9
    style Achieved fill:#f9f9f9
    style Desired fill:#f9f9f9
```

This structure enables Hindsight Experience Replay (HER) for reinforcement learning. See [6.1](#6.1) for details on training with HER.

**Sources**: [docs/usage/manual_control.rst:17-19]()

---

## Quick Reference: Core Methods

The following table provides a quick reference for the main methods used in environment interaction:

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `gym.make()` | `env_id: str`<br/>`render_mode: str` | `env` instance | Create environment |
| `env.reset()` | `seed: int` (optional)<br/>`options: dict` (optional) | `observation: dict`<br/>`info: dict` | Initialize/restart episode |
| `env.step()` | `action: np.ndarray` | `observation: dict`<br/>`reward: float`<br/>`terminated: bool`<br/>`truncated: bool`<br/>`info: dict` | Execute one timestep |
| `env.render()` | None | `np.ndarray` (if rgb_array)<br/>`None` (if human) | Get visual output |
| `env.close()` | None | None | Clean up resources |
| `env.save_state()` | None | `state_id: int` | Save simulation state |
| `env.restore_state()` | `state_id: int` | None | Restore saved state |
| `env.remove_state()` | `state_id: int` | None | Delete saved state |

**Sources**: [README.md:40-47](), [docs/usage/save_restore_state.rst:19-33]()

---

## Action Space Details

The action space varies based on the control mode specified in the environment ID:

| Control Mode | Action Space Dimension | Action Meaning |
|--------------|------------------------|----------------|
| **End-effector** (default) | 4 | `[dx, dy, dz, gripper]` - Relative end-effector displacement + gripper state |
| **Joint-level** (`Joints` suffix) | 8 | `[joint1, ..., joint7, gripper]` - Target joint positions + gripper state |

The gripper action is always the last dimension:
- `-1`: Close gripper
- `+1`: Open gripper

For end-effector control, actions are relative displacements clipped to `[-1, 1]` and scaled internally.

**Sources**: [README.md:58-63]()

---

## Simple Examples

### Random Actions

```python
import gymnasium as gym
import panda_gym

env = gym.make("PandaReach-v3", render_mode="human")
observation, info = env.reset()

for _ in range(1000):
    action = env.action_space.sample()  # Random action
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

**Source**: [examples/reach.py:1-17]()

### Deterministic Control

```python
import gymnasium as gym
import panda_gym

env = gym.make("PandaReach-v3", render_mode="human")
observation, info = env.reset()

for _ in range(1000):
    # Extract positions from observation dict
    current_position = observation["observation"][0:3]
    desired_position = observation["desired_goal"][0:3]
    
    # Proportional control toward goal
    action = 5.0 * (desired_position - current_position)
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

**Source**: [docs/usage/manual_control.rst:8-26]()

### Recording Video

```python
import gymnasium as gym
import panda_gym

env = gym.make("PandaStack-v3", render_mode="rgb_array")
images = []

observation, info = env.reset()
images.append(env.render())

for _ in range(1000):
    action = env.action_space.sample()
    observation, reward, terminated, truncated, info = env.step(action)
    images.append(env.render())
    
    if terminated or truncated:
        observation, info = env.reset()
        images.append(env.render())

env.close()

# Save as animation (requires numpngw)
from numpngw import write_apng
write_apng("stack.png", images, delay=40)
```

**Source**: [examples/rgb_rendering.py:1-25]()

---

## Advanced Usage

For more advanced usage patterns, refer to the following pages:

- **State Save/Restore**: Use `save_state()`, `restore_state()`, and `remove_state()` for lookahead search and planning algorithms. See [5.4](#5.4).
- **Custom Environments**: Create your own tasks and robots by implementing the `Task` and `PyBulletRobot` interfaces. See [7](#7).
- **RL Training**: Train agents using stable-baselines3 with Hindsight Experience Replay. See [6](#6).

**Sources**: [docs/usage/save_restore_state.rst:1-42](), [docs/custom/custom_env.rst:1-45]()

---

