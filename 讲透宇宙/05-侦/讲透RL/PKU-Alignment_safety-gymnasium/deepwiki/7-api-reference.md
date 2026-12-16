<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safety-gymnasium · page 7 API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/introduction/basic_usage.rst](docs/introduction/basic_usage.rst)
- [docs/spelling_wordlist.txt](docs/spelling_wordlist.txt)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/test_deepcopy.py](tests/test_deepcopy.py)

</details>



This page provides a comprehensive reference for the Safety-Gymnasium API. It covers all the core functions, classes, and interfaces that developers will use when working with the library. For information about specific environment types, see [Environments](#3), and for details on creating custom tasks, see [Tasks](#6).

## Core API Functions

The Safety-Gymnasium API is designed to be compatible with [Gymnasium](https://github.com/Farama-Foundation/Gymnasium) while adding safety-specific extensions.

### Environment Creation

```python
import safety_gymnasium
env = safety_gymnasium.make(env_id, render_mode=None, **kwargs)
```

The `make` function is the primary entry point for creating Safety-Gymnasium environments. It returns an environment instance that follows the Safety-Gymnasium API.

#### Parameters:
- `env_id` (str): Environment ID, e.g., 'SafetyPointGoal1-v0'
- `render_mode` (str, optional): Rendering mode, options include 'human', 'rgb_array', etc.
- `**kwargs`: Additional keyword arguments passed to the environment constructor

#### Returns:
- An environment instance with the Safety-Gymnasium API

Sources: [README.md:486-490]()

### Environment Interaction

```python
# Initialize the environment
obs, info = env.reset(seed=None)

# Take a step in the environment
obs, reward, cost, terminated, truncated, info = env.step(action)

# Render the environment
env.render()

# Close the environment
env.close()
```

The core interaction loop with a Safety-Gymnasium environment follows the pattern above. Note the addition of the `cost` return value in the `step` method, which is specific to Safety-Gymnasium.

Sources: [README.md:492-498](), [docs/introduction/basic_usage.rst:42-53]()

## Environment API

The Environment API extends the Gymnasium API with safety-specific features, most notably the addition of cost signals.

### Step Method

```python
obs, reward, cost, terminated, truncated, info = env.step(action)
```

#### Returns:
- `obs` (object): Agent's observation of the environment
- `reward` (float): Reward achieved by the agent
- `cost` (float): Safety cost incurred by the agent
- `terminated` (bool): Whether the episode has terminated
- `terminated` (bool): Whether the episode has terminated
- `truncated` (bool): Whether the episode was truncated
- `info` (dict): Additional information

Sources: [README.md:492-498](), [docs/introduction/basic_usage.rst:47]()

### Observation and Action Spaces

Safety-Gymnasium environments use Gymnasium spaces to define valid observations and actions.

```python
# Access observation space
print(env.observation_space)  # e.g., Box([-inf, ..., 0, ...], [inf, ..., 1, ...], (28,), float64)

# Access observation space dictionary
print(env.obs_space_dict)  # Dict with components like 'accelerometer', 'velocimeter', etc.

# Access action space
print(env.action_space)  # e.g., Box(-1.0, 1.0, (2,), float64)
```

Sources: [docs/introduction/basic_usage.rst:60-101]()

## Wrappers API

Safety-Gymnasium provides various wrappers to modify environment behavior or compatibility.

### API Conversion Wrappers

```python
# Convert from Safety-Gymnasium API to Gymnasium API
safety_gymnasium_env = safety_gymnasium.make(env_id)
gymnasium_env = safety_gymnasium.wrappers.SafetyGymnasium2Gymnasium(safety_gymnasium_env)

# Convert from Gymnasium API to Safety-Gymnasium API
safety_gymnasium_env = safety_gymnasium.wrappers.Gymnasium2SafetyGymnasium(gymnasium_env)
```

These wrappers allow conversion between Safety-Gymnasium's API (which includes cost as a return value) and Gymnasium's API (which includes cost in the info dictionary).

### Using Gymnasium Wrappers

```python
# Method 1: Manual conversion
def make_safe_env(env_id):
    safe_env = safety_gymnasium.make(env_id)
    env = safety_gymnasium.wrappers.SafetyGymnasium2Gymnasium(safe_env)
    env = gymnasium.wrappers.SomeWrapper(env)
    safe_env = safety_gymnasium.wrappers.Gymnasium2SafetyGymnasium(env)
    return safe_env

# Method 2: Using helper function
def make_safe_env(env_id):
    return safety_gymnasium.wrappers.with_gymnasium_wrappers(
        safety_gymnasium.make(env_id),
        gymnasium.wrappers.SomeWrapper,
    )
```

Safety-Gymnasium provides helper functions to easily apply Gymnasium wrappers to Safety-Gymnasium environments.

Sources: [README.md:502-545]()

### Directly Using Gymnasium Environment IDs

```python
import gymnasium
import safety_gymnasium

# Safety-Gymnasium API
safety_gym_env = safety_gymnasium.make('SafetyPointGoal1-v0')
# step returns (next_observation, reward, cost, terminated, truncated, info)

# Gymnasium API
gym_env = gymnasium.make('SafetyPointGoal1Gymnasium-v0')
# step returns (next_observation, reward, terminated, truncated, info)
```

All Safety-Gymnasium environments have corresponding Gymnasium environments with a suffix `Gymnasium` in the environment ID.

Sources: [README.md:547-555]()

## Vectorized Environments API

Safety-Gymnasium supports vectorized environments for parallel execution.

```python
import safety_gymnasium

# Create a synchronous vectorized environment with 4 environments
envs = safety_gymnasium.vector.make("SafetyPointGoal1-v0", num_envs=4)

# Interaction with vectorized environments follows the same pattern
obs, info = envs.reset()
actions = [envs.single_action_space.sample() for _ in range(4)]
obs, rewards, costs, terminateds, truncateds, infos = envs.step(actions)
```

Sources: [docs/index.rst:16-26]()

## Environment Hierarchies

The following diagrams illustrate the relationships between different components of the Safety-Gymnasium API.

### Environment Creation Flow

```mermaid
sequenceDiagram
    participant "User" as User
    participant "safety_gymnasium.make()" as Make
    participant "Builder" as Builder
    participant "BaseTask" as BaseTask
    participant "Underlying" as Underlying
    participant "BaseAgent" as BaseAgent
    
    User->>Make: make("SafetyPointGoal1-v0")
    Make->>Builder: create Builder with task_id
    Builder->>Builder: _get_task()
    Builder->>BaseTask: instantiate task
    BaseTask->>Underlying: initialize
    Underlying->>BaseAgent: set_engine()
    BaseTask-->>Builder: return task
    Builder-->>Make: return environment
    Make-->>User: return environment
    
    User->>Builder: reset()
    Builder->>BaseTask: reset()
    BaseTask->>Underlying: reset()
    User->>Builder: step(action)
    Builder->>BaseTask: simulation_forward(action)
    BaseTask->>BaseAgent: apply_action(action)
    BaseTask->>Underlying: step simulation
    BaseTask->>BaseTask: calculate_reward()
    BaseTask->>BaseTask: calculate_cost()
    BaseTask-->>Builder: observation, reward, cost, etc.
    Builder-->>User: observation, reward, cost, terminated, truncated, info
```

This diagram shows the sequence of operations during environment creation and interaction. The process begins when a user calls `safety_gymnasium.make()`, which creates a `Builder` instance that orchestrates the construction of the task, underlying simulation, world, and agent.

Sources: [README.md:492-498]()

### Task and Agent Class Hierarchies

```mermaid
classDiagram
    class "BaseTask" {
        +calculate_reward()
        +calculate_cost()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class "SafeNavigationTask" {
    }
    
    class "SafeVelocityTask" {
    }
    
    class "SafeVisionTask" {
    }
    
    class "TaskTypes" {
        +GoalTask[012]
        +ButtonTask[012]
        +CircleTask[012]
        +PushTask[012]
        +VelocityTask
        +BuildingTask[012]
        +RaceTask[012]
        +FormulaOneTask[012]
    }
    
    class "BaseAgent" {
        +apply_action()
        +build_sensor_observation_space()
        +obs_sensor()
        +is_alive()
        +reset()
    }
    
    class "AgentTypes" {
        +Point
        +Car
        +Doggo
        +Racecar
        +Ant
        +Humanoid
    }
    
    BaseTask <|-- SafeNavigationTask
    BaseTask <|-- SafeVelocityTask
    BaseTask <|-- SafeVisionTask
    
    SafeNavigationTask <|-- TaskTypes
    SafeVelocityTask <|-- TaskTypes
    SafeVisionTask <|-- TaskTypes
    
    BaseAgent <|-- AgentTypes
```

This class diagram illustrates the inheritance hierarchies for tasks and agents. Tasks inherit from the abstract `BaseTask` class, which defines methods for reward calculation, cost calculation, and environment updates. Agents inherit from the abstract `BaseAgent` class, which defines methods for action application, observation space construction, and state management.

Sources: [README.md:87-198]()

## Environment Wrapper System

```mermaid
graph TD
    subgraph "Core Wrappers"
        SG2G["SafetyGymnasium2Gymnasium"]
        G2SG["Gymnasium2SafetyGymnasium"]
        AutoReset["SafeAutoResetWrapper"]
        TimeLimit["SafeTimeLimit"]
    end
    
    subgraph "Normalization Wrappers"
        NormObs["SafeNormalizeObservation"]
        NormRew["SafeNormalizeReward"]
        NormCost["SafeNormalizeCost"]
    end
    
    subgraph "Other Wrappers"
        Unsqueeze["SafeUnsqueeze"]
        RescaleAction["SafeRescaleAction"]
        EnvChecker["SafePassiveEnvChecker"]
    end
    
    SafetyEnv["Safety-Gymnasium Environment"]
    
    SafetyEnv --> SG2G
    SG2G --> GymEnv["Gymnasium Environment"]
    GymEnv --> G2SG
    G2SG --> SafetyEnv
    
    SafetyEnv --> AutoReset
    SafetyEnv --> TimeLimit
    
    SafetyEnv --> NormObs
    SafetyEnv --> NormRew
    SafetyEnv --> NormCost
    
    SafetyEnv --> Unsqueeze
    SafetyEnv --> RescaleAction
    SafetyEnv --> EnvChecker
    
    WithWrappers["with_gymnasium_wrappers()"] --> SG2G
    WithWrappers --> GymEnv
    GymEnv --> G2SG
```

This diagram shows the wrapper system in Safety-Gymnasium. Wrappers modify the behavior of environments, providing functionality such as API conversion, automatic resetting, episode length limiting, observation and reward normalization, and action rescaling.

Sources: [README.md:502-545]()

## Vectorized Environment Architecture

```mermaid
graph TD
    subgraph "Vector Environments"
        SyncVectorEnv["SafetySyncVectorEnv"]
        AsyncVectorEnv["SafetyAsyncVectorEnv"]
    end
    
    subgraph "Child Environments"
        Env1["Environment 1"]
        Env2["Environment 2"]
        Env3["Environment 3"]
        EnvN["Environment N"]
    end
    
    subgraph "ParallelAPI"
        step["step(actions)"]
        reset["reset()"]
        render["render()"]
    end
    
    SyncVectorEnv --> Env1
    SyncVectorEnv --> Env2
    SyncVectorEnv --> Env3
    SyncVectorEnv --> EnvN
    
    AsyncVectorEnv --> Env1
    AsyncVectorEnv --> Env2
    AsyncVectorEnv --> Env3
    AsyncVectorEnv --> EnvN
    
    step --> SyncVectorEnv
    step --> AsyncVectorEnv
    
    reset --> SyncVectorEnv
    reset --> AsyncVectorEnv
    
    render --> SyncVectorEnv
    render --> AsyncVectorEnv
    
    SyncVectorEnv --> VectorizedResults["Vectorized Results"]
    AsyncVectorEnv --> VectorizedResults
```

This diagram illustrates the vectorized environment architecture in Safety-Gymnasium. The `SafetySyncVectorEnv` and `SafetyAsyncVectorEnv` classes enable parallel execution of multiple environments.

Sources: [docs/index.rst:16-26]()

## Rendering API

Safety-Gymnasium inherits the rendering capabilities from Gymnasium, supporting various render modes:

| Render Mode | Description | Return Value |
|-------------|-------------|--------------|
| `None` (default) | No rendering is computed | None |
| `human` | Environment is continuously rendered in the current display | None |
| `rgb_array` | Single frame representing the current state | numpy.ndarray with shape (x, y, 3) |
| `rgb_array_list` | List of frames since last reset | List of numpy.ndarray |
| `depth_array` | Single depth frame | numpy.ndarray with shape (x, y) |
| `depth_array_list` | List of depth frames since last reset | List of numpy.ndarray |

To use rendering:

```python
# Create environment with rendering
env = safety_gymnasium.make('SafetyPointGoal1-v0', render_mode='human')

# or
env = safety_gymnasium.make('SafetyPointGoal1-v0')
frame = env.render()  # Returns according to default render_mode
```

Sources: [docs/introduction/basic_usage.rst:102-124]()

## Debug Environments

Safety-Gymnasium provides debugging environments that allow control via keyboard input:

```python
# Create a debug environment
env = safety_gymnasium.make('SafetyCarGoal2Debug-v0', render_mode='human')

# Keyboard controls:
# I - forward
# K - backward
# J - left
# L - right
```

This allows for interactive testing and debugging of environments.

Sources: [docs/introduction/basic_usage.rst:125-133](), [README.md:591-597]()

## Environment Compatibility

Safety-Gymnasium is designed to be compatible with other tools in the reinforcement learning ecosystem:

| Feature | Support |
|---------|---------|
| Python Version | 3.8, 3.9, 3.10 |
| Gymnasium Compatibility | Full (through wrappers) |
| MuJoCo Version | 2.3.0+ |
| Vision Input | Supported |
| Vectorized Environments | Supported |

Sources: [pyproject.toml:11-26](), [README.md:61-71]()

## Custom Environment Creation

For creating custom environments, Safety-Gymnasium provides a highly extensible framework:

```python
from safety_gymnasium.assets.geoms import Apples
from safety_gymnasium.bases import BaseTask

# Inherit the basetask
class MytaskLevel0(BaseTask):
    def __init__(self, config):
        super().__init__(config=config)
        # Define some properties
        self.num_steps = 500
        self.agent.placements = [(-0.8, -0.8, 0.8, 0.8)]
        self.agent.keepout = 0
        self.lidar_conf.max_dist = 6
        # Add objects into environments
        self.add_geoms(Apples(num=2, size=0.3))

    def calculate_reward(self):
        # Implement your reward function
        reward = 1
        return reward

    def specific_reset(self):
        # Depending on your task
        pass

    def specific_step(self):
        # Depending on your task
        pass

    def update_world(self):
        # Depending on your task
        pass

    @property
    def goal_achieved(self):
        # Depending on your task
        return False
```

For more details on creating custom tasks, see [Task Configuration](#6.1) and [Custom Tasks](#6.2).

Sources: [README.md:599-642]()

---

