<!-- source: DeepWiki mcp.deepwiki.com · repo rll/rllab · extra page Gym Integration · fetched 2026-11-13 -->

# Gym Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user/experiments.rst](docs/user/experiments.rst)
- [docs/user/gym_integration.rst](docs/user/gym_integration.rst)
- [environment.yml](environment.yml)
- [rllab/envs/gym_env.py](rllab/envs/gym_env.py)
- [scripts/submit_gym.py](scripts/submit_gym.py)

</details>



## Purpose and Scope

This document describes how rllab integrates with OpenAI Gym environments, allowing rllab's reinforcement learning algorithms to be applied to the wide range of environments provided by OpenAI Gym. It covers the `GymEnv` wrapper class that makes this integration possible, how to use it, video monitoring capabilities, and submitting results to the OpenAI Gym scoreboard.

For information about MuJoCo-specific environments, see [MuJoCo Environments](#3.1.2).

## Integration Architecture

The integration between rllab and OpenAI Gym is achieved through a wrapper class that adapts Gym environments to be compatible with rllab's environment interface.

**Gym Integration Architecture**

```mermaid
graph TD
    subgraph "rllab Core"
        rllab_env["Env (Base Class)"]
        rllab_spaces["rllab Spaces"]
        rllab_step["Step Object"]
        rllab_algo["RL Algorithms"]
    end
    
    subgraph "Gym Integration"
        GymEnv["GymEnv Wrapper"]
        convert_space["convert_gym_space()"]
        video_schedules["Video Schedules"]
    end
    
    subgraph "OpenAI Gym"
        gym_env["gym.envs"]
        gym_spaces["gym.spaces"]
        gym_wrappers["gym.wrappers.Monitor"]
    end
    
    GymEnv -.-> rllab_env
    GymEnv --> gym_env
    GymEnv --> gym_wrappers
    
    convert_space --> gym_spaces
    convert_space --> rllab_spaces
    
    GymEnv --> convert_space
    
    rllab_algo --> GymEnv
    
    GymEnv --> video_schedules
    video_schedules --> gym_wrappers
```

Sources: [rllab/envs/gym_env.py:1-134]()

## GymEnv Wrapper Class

The `GymEnv` class is the core component that enables rllab to work with Gym environments. It wraps Gym environments to conform to rllab's `Env` interface.

**GymEnv Class Structure**

```mermaid
classDiagram
    class Env {
        <<abstract>>
        +observation_space
        +action_space
        +reset()
        +step(action)
        +render()
    }
    
    class Serializable {
        +quick_init()
    }
    
    class GymEnv {
        -env
        -env_id
        -monitoring
        -_observation_space
        -_action_space
        -_horizon
        -_log_dir
        -_force_reset
        +__init__(env_name, record_video, video_schedule, log_dir, record_log, force_reset)
        +observation_space()
        +action_space()
        +horizon()
        +reset()
        +step(action)
        +render()
        +terminate()
    }
    
    Env <|-- GymEnv
    Serializable <|-- GymEnv
```

Sources: [rllab/envs/gym_env.py:58-134]()

### Constructor Parameters

The `GymEnv` constructor accepts several parameters:

- `env_name`: Name of the Gym environment to load
- `record_video`: Whether to record videos of episodes (default: `True`)
- `video_schedule`: Schedule for when to record videos (default: `CappedCubicVideoSchedule`)
- `log_dir`: Directory to save logs and videos (default: uses rllab's snapshot directory)
- `record_log`: Whether to record logs (default: `True`)
- `force_reset`: Whether to force reset of environment between episodes (default: `False`)

Sources: [rllab/envs/gym_env.py:58-92]()

### Video Recording Schedules

The wrapper provides several video recording schedules:

1. `CappedCubicVideoSchedule`: Records videos with increasing frequency based on episode count
2. `FixedIntervalVideoSchedule`: Records videos at fixed intervals
3. `NoVideoSchedule`: Disables video recording

Sources: [rllab/envs/gym_env.py:36-56]()

### Space Conversion

A key aspect of the integration is the conversion between Gym spaces and rllab spaces. This is handled by the `convert_gym_space` function:

- `gym.spaces.Box` → `rllab.spaces.box.Box`
- `gym.spaces.Discrete` → `rllab.spaces.discrete.Discrete`
- `gym.spaces.Tuple` → `rllab.spaces.product.Product`

Sources: [rllab/envs/gym_env.py:25-33]()

## Using Gym Environments with rllab

### Basic Example

Here's how to use a Gym environment with rllab algorithms:

```python
from rllab.envs.gym_env import GymEnv
from rllab.envs.normalized_env import normalize

# Create a wrapped Gym environment
env = normalize(GymEnv("Pendulum-v0"))

# Use with any rllab algorithm
algo = TRPO(
    env=env,
    policy=policy,
    baseline=baseline,
    # other algorithm parameters
)
algo.train()
```

The `GymEnv` wrapper makes the Gym environment behave like a native rllab environment, allowing it to be used with any algorithm in rllab.

Sources: [docs/user/gym_integration.rst:12-61]()

### Workflow

**Gym Integration Workflow**

```mermaid
sequenceDiagram
    participant User
    participant GymEnv
    participant gym as OpenAI Gym
    participant algo as rllab Algorithm
    participant Monitor as gym.wrappers.Monitor
    
    User->>GymEnv: create(env_name)
    GymEnv->>gym: make(env_name)
    gym-->>GymEnv: env instance
    
    alt record_video or record_log
        GymEnv->>Monitor: wrap env with Monitor
        Monitor-->>GymEnv: monitored env
    end
    
    GymEnv->>GymEnv: convert spaces
    
    User->>algo: create(env=GymEnv, ...)
    User->>algo: train()
    
    loop for each iteration
        algo->>GymEnv: reset()
        GymEnv->>gym: reset()
        gym-->>GymEnv: initial observation
        GymEnv-->>algo: initial observation
        
        loop until episode end
            algo->>GymEnv: step(action)
            GymEnv->>gym: step(action)
            gym-->>GymEnv: next_obs, reward, done, info
            GymEnv-->>algo: Step(next_obs, reward, done, **info)
        end
    end
    
    User->>GymEnv: terminate()
    
    alt if monitoring enabled
        GymEnv->>Monitor: _close()
        GymEnv->>User: display submission instructions
    end
```

Sources: [rllab/envs/gym_env.py:94-134](), [docs/user/gym_integration.rst:62-79]()

## Submitting Results to OpenAI Gym

After running an experiment, you can submit the results to the OpenAI Gym scoreboard:

1. Register for an account on https://gym.openai.com
2. Set the environment variable `OPENAI_GYM_API_KEY` to your API key
3. Run the submission script: `python scripts/submit_gym.py <log_dir>`

The path to the log directory will be shown at the end of the experiment if recording was enabled.

Sources: [scripts/submit_gym.py:1-23](), [rllab/envs/gym_env.py:122-133]()

## Comparison with Native OpenAI Gym

| Feature | rllab | OpenAI Gym |
|---------|-------|------------|
| Environment Range | Limited built-in environments | Wide range of environments |
| Algorithm Implementations | Provides algorithm implementations | No algorithm implementations |
| Policy Implementations | Various policy types included | No policy implementations |
| Interface | Structured object-oriented framework | Simple functional interface |
| Online Scoreboard | Can submit via integration | Native support |
| Experiment Management | Full experiment infrastructure | Basic logging only |

The `GymEnv` wrapper gives you the best of both worlds: access to OpenAI Gym's diverse environments while leveraging rllab's algorithm implementations and experiment management tools.

Sources: [docs/user/gym_integration.rst:82-93]()

## Installation Requirements

OpenAI Gym is installed as a dependency of rllab. The specific version used is:

```
git+https://github.com/openai/gym.git@v0.7.4#egg=gym
```

Sources: [environment.yml:30-52]()

---

