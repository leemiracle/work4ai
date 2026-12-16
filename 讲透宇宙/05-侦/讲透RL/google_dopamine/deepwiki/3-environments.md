<!-- source: DeepWiki mcp.deepwiki.com · repo google/dopamine · page 3 Environments · fetched 2026-11-13 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/discrete_domains/__init__.py](dopamine/discrete_domains/__init__.py)
- [dopamine/discrete_domains/atari_lib.py](dopamine/discrete_domains/atari_lib.py)
- [dopamine/discrete_domains/gym_lib.py](dopamine/discrete_domains/gym_lib.py)
- [dopamine/discrete_domains/legacy_networks.py](dopamine/discrete_domains/legacy_networks.py)
- [dopamine/labs/environments/brax/__init__.py](dopamine/labs/environments/brax/__init__.py)
- [dopamine/labs/environments/brax/brax_lib.py](dopamine/labs/environments/brax/brax_lib.py)
- [dopamine/labs/environments/brax/sac_brax.gin](dopamine/labs/environments/brax/sac_brax.gin)
- [dopamine/labs/environments/brax/train.py](dopamine/labs/environments/brax/train.py)

</details>



This page documents the environment interfaces and wrappers in the Dopamine reinforcement learning framework. Environments represent the tasks or problems that reinforcement learning agents interact with. Dopamine provides a unified interface for working with various environment types, including specialized preprocessing and configuration options for each.

For information about specific environment implementations like Atari, see [Atari Environments](#3.1). For other environment types, see [Other Environments](#3.2).

## Environment Types and Creation

Dopamine supports multiple environment types through dedicated creation functions, each providing appropriate preprocessing and wrappers to maintain a consistent interface across environment types.

```mermaid
graph TD
    subgraph "Environment Creation Functions"
        create_atari_env["create_atari_environment()"]
        create_gym_env["create_gym_environment()"]
        create_brax_env["create_brax_environment()"]
    end
    
    subgraph "Environment Wrappers"
        AtariPreproc["AtariPreprocessing"]
        GymPreproc["GymPreprocessing"]
        BraxEnv["BraxEnv"]
        GameOver["GameOverWrapper"]
    end
    
    subgraph "Environment Backends"
        ALE["Arcade Learning Environment (ALE)"]
        Gym["Gymnasium/Gym"]
        Brax["Brax Physics Engine"]
    end
    
    create_atari_env --> AtariPreproc
    create_gym_env --> GymPreproc
    create_brax_env --> BraxEnv
    
    AtariPreproc --> ALE
    GymPreproc --> Gym
    BraxEnv --> Brax
    
    create_atari_env -.-> GameOver
    
    Agent["Agent"] --> create_atari_env
    Agent --> create_gym_env
    Agent --> create_brax_env
    
    style Agent stroke-dasharray: 5 5
```

Sources: [dopamine/discrete_domains/atari_lib.py:69-148](), [dopamine/discrete_domains/gym_lib.py:59-101](), [dopamine/labs/environments/brax/brax_lib.py:76-79]()

### Supported Environment Types

Dopamine provides specialized support for the following environment types:

| Environment Type | Creation Function | Wrapper Class | Action Space | Example Environments |
|------------------|-------------------|---------------|--------------|----------------------|
| Atari | `create_atari_environment` | `AtariPreprocessing` | Discrete | Pong, Breakout, Space Invaders |
| Gym | `create_gym_environment` | `GymPreprocessing` | Discrete/Continuous | CartPole, MountainCar, LunarLander |
| MuJoCo | `create_gym_environment` | `GymPreprocessing` | Continuous | Ant, HalfCheetah, Hopper, Humanoid |
| Brax | `create_brax_environment` | `BraxEnv` | Continuous | Ant, Humanoid, Fetch |

Sources: [dopamine/discrete_domains/atari_lib.py:69-148](), [dopamine/discrete_domains/gym_lib.py:59-101](), [dopamine/labs/environments/brax/brax_lib.py:76-79]()

## Common Environment Interface

All environment wrappers in Dopamine implement a consistent interface to standardize agent-environment interactions:

```mermaid
classDiagram
    class EnvironmentInterface {
        +observation_space
        +action_space
        +reward_range
        +metadata
        +reset() ObservationType
        +step(action) Tuple~ObservationType, float, bool, dict~
        +close()
    }
    
    class AtariPreprocessing {
        +environment
        +frame_skip
        +terminal_on_life_loss
        +screen_size
        +game_over
        +lives
        +screen_buffer
        +reset()
        +step(action)
        -_fetch_grayscale_observation(output)
        -_pool_and_resize()
    }
    
    class GymPreprocessing {
        +environment
        +game_over
        +use_legacy_gym
        +reset()
        +step(action)
    }
    
    class BraxEnv {
        +env
        +game_over
        +_rng
        +_state
        +reset()
        +step(action)
    }
    
    EnvironmentInterface <|-- AtariPreprocessing
    EnvironmentInterface <|-- GymPreprocessing
    EnvironmentInterface <|-- BraxEnv
```

Sources: [dopamine/discrete_domains/atari_lib.py:458-667](), [dopamine/discrete_domains/gym_lib.py:446-487](), [dopamine/labs/environments/brax/brax_lib.py:30-73]()

## Environment Preprocessing

Each environment type requires specific preprocessing to standardize observations and implement features like frame skipping.

### Atari Preprocessing

The `AtariPreprocessing` class implements image preprocessing for Atari 2600 agents following the guidelines in Machado et al. (2018):

```mermaid
flowchart TD
    subgraph "AtariPreprocessing"
        A["Environment Reset/Step"] --> B["Frame Skipping (default: 4)"]
        B --> C["Grayscale Conversion"]
        C --> D["Max-Pooling of Last 2 Frames"]
        D --> E["Resize to 84x84"]
        E --> F["Return Observation"]
        
        G["Optional: Terminal on Life Loss"]
    end
```

Key preprocessing options:
- **Frame skipping**: Default 4 frames, controls action frequency
- **Terminal on life loss**: Optionally treats life loss as episode termination
- **Observation processing**: Grayscale, max-pooling, and resizing to 84x84 pixels

Sources: [dopamine/discrete_domains/atari_lib.py:458-667]()

### Gym Preprocessing

The `GymPreprocessing` class provides a simpler wrapper for Gym environments:

- Handles API differences between legacy Gym and newer Gymnasium
- Properly identifies true termination vs. time limit truncation
- Maintains the `game_over` flag to identify true termination states

Sources: [dopamine/discrete_domains/gym_lib.py:446-487]()

## Environment Creation Process

The environment creation functions encapsulate the process of creating and configuring environments with appropriate preprocessing.

### Atari Environment Creation

```mermaid
flowchart TD
    A["create_atari_environment()"] --> B{"use_legacy_gym?"}
    
    B -- "Yes" --> C["Create legacy Gym ALE environment"]
    B -- "No" --> D["Create Gymnasium ALE environment"]
    
    C --> E{"use_ppo_preprocessing?"}
    D --> E
    
    E -- "Yes" --> F["Apply PPO-specific preprocessing"]
    E -- "No" --> G["Apply standard AtariPreprocessing"]
    
    F --> H["Return wrapped environment"]
    G --> H
```

Configuration options:
- `game_name`: Name of the Atari 2600 domain
- `sticky_actions`: Enable probabilistic action repetition (default: True)
- `use_legacy_gym`: Use the legacy Gym API instead of Gymnasium (default: False)
- `use_ppo_preprocessing`: Use PPO-specific preprocessing pipeline (default: False)
- `continuous_action_threshold`: Optional threshold for continuous actions

Sources: [dopamine/discrete_domains/atari_lib.py:69-148]()

### Gym Environment Creation

```mermaid
flowchart TD
    A["create_gym_environment()"] --> B{"use_legacy_gym?"}
    
    B -- "Yes" --> C["Create legacy Gym environment"]
    B -- "No" --> D["Create Gymnasium environment"]
    
    C --> E{"use_ppo_preprocessing?"}
    D --> F["Strip TimeLimit wrapper"]
    
    E -- "Yes" --> G["Apply PPO-specific preprocessing"]
    E -- "No" --> F
    
    F --> H["Apply GymPreprocessing wrapper"]
    G --> H
    
    H --> I["Return wrapped environment"]
```

Configuration options:
- `environment_name`: Name of the environment to run
- `version`: Version of the environment to run (default: 'v0')
- `use_legacy_gym`: Use the legacy Gym API (default: False)
- `use_ppo_preprocessing`: Use PPO-specific preprocessing (default: False)

Sources: [dopamine/discrete_domains/gym_lib.py:59-101]()

## Integration with Agents

Environments interact with agents following a standard interface pattern:

```mermaid
sequenceDiagram
    participant Agent
    participant Runner
    participant Environment
    
    Runner->>Environment: create environment
    Runner->>Agent: initialize with environment specs
    
    loop For each step
        Agent->>Environment: step(action)
        Environment->>Agent: observation, reward, done, info
        Agent->>Agent: update policy
    end
    
    loop For each episode
        Agent->>Environment: reset()
        Environment->>Agent: initial observation
    end
```

Sources: [dopamine/discrete_domains/atari_lib.py:577-629](), [dopamine/discrete_domains/gym_lib.py:478-487]()

## Environment-Specific Network Architectures

Different environment types often require specific network architectures to efficiently process their observations.

### Atari Observation Processing Networks

Atari environments use convolutional network architectures to process image observations:

```mermaid
flowchart TD
    subgraph "NatureDQNNetwork"
        A["Input (84x84x4)"] --> B["Conv2D (32 filters, 8x8, stride 4)"]
        B --> C["Conv2D (64 filters, 4x4, stride 2)"]
        C --> D["Conv2D (64 filters, 3x3, stride 1)"]
        D --> E["Flatten"]
        E --> F["Dense (512 units)"]
        F --> G["Dense (num_actions units)"]
        G --> H["Q-values"]
    end
```

Sources: [dopamine/discrete_domains/atari_lib.py:179-249]()

### Gym Environment Networks

Classic control environments use fully connected networks with optional normalization:

```mermaid
flowchart TD
    subgraph "BasicDiscreteDomainNetwork"
        A["State Input"] --> B["Normalize [-1, 1]"]
        B --> C["Dense (512 units)"]
        C --> D["Dense (512 units)"]
        D --> E["Dense (num_actions units)"]
        E --> F["Output"]
    end
```

Sources: [dopamine/discrete_domains/gym_lib.py:104-164]()

## Environment Reference

### Atari Preprocessing Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `frame_skip` | 4 | Number of frames to skip between agent actions |
| `terminal_on_life_loss` | False | Whether to treat life loss as episode termination |
| `screen_size` | 84 | Size of the resized observation (square) |
| `use_legacy_gym` | False | Whether to use legacy Gym API |

Sources: [dopamine/discrete_domains/atari_lib.py:475-492]()

### MuJoCo Environments

Dopamine supports the following MuJoCo environments via the Gym interface:

```python
MUJOCO_GAMES = ('Ant', 'HalfCheetah', 'Hopper', 'Humanoid', 'Walker2d')
```

Sources: [dopamine/discrete_domains/gym_lib.py:56]()

### Network Type Constants

Dopamine defines observation shape and data type constants for various environments:

```python
# Cartpole
CARTPOLE_OBSERVATION_SHAPE = (4, 1)
CARTPOLE_OBSERVATION_DTYPE = tf.float64
CARTPOLE_STACK_SIZE = 1

# Acrobot
ACROBOT_OBSERVATION_SHAPE = (6, 1)
ACROBOT_OBSERVATION_DTYPE = tf.float64
ACROBOT_STACK_SIZE = 1

# LunarLander
LUNAR_OBSERVATION_SHAPE = (8, 1)
LUNAR_OBSERVATION_DTYPE = tf.float64
LUNAR_STACK_SIZE = 1

# MountainCar
MOUNTAINCAR_OBSERVATION_SHAPE = (2, 1)
MOUNTAINCAR_OBSERVATION_DTYPE = tf.float64
MOUNTAINCAR_STACK_SIZE = 1
```

Sources: [dopamine/discrete_domains/gym_lib.py:42-53]()

## Conclusion

Dopamine's environment interfaces provide a unified way to interact with various reinforcement learning environments. The framework includes specialized preprocessing and wrappers for different environment types, with particular emphasis on Atari games. The environment creation functions and wrapper classes ensure that all environments present a consistent interface to agents, simplifying the development of reinforcement learning algorithms.

---

