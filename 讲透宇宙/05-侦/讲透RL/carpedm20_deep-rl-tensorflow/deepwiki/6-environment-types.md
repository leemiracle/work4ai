<!-- source: DeepWiki mcp.deepwiki.com · repo carpedm20/deep-rl-tensorflow · page 6 Environment Types · fetched 2026-12-07 -->

# Environment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environments/corridor.py](environments/corridor.py)
- [environments/environment.py](environments/environment.py)

</details>



This document covers the different types of environments supported by the deep reinforcement learning framework. The environment system provides abstractions for various types of reinforcement learning tasks, from simple discrete state spaces to complex visual environments like Atari games.

For information about how agents interact with environments during training, see [Core Architecture](#3). For details about the neural network architectures used with different environment types, see [Network Architectures](#5).

## Environment System Architecture

The framework implements a hierarchical environment system with a base `Environment` class and specialized implementations for different types of tasks.

### Environment Class Hierarchy

```mermaid
classDiagram
    class Environment {
        +gym.Env env
        +int n_action_repeat
        +int max_random_start
        +int action_size
        +bool display
        +str data_format
        +tuple observation_dims
        +bool use_cumulated_reward
        +new_game()
        +new_random_game()
        +step(action, is_training)
        +preprocess()*
    }
    
    class ToyEnvironment {
        +preprocess(obs)
    }
    
    class AtariEnvironment {
        +int lives
        +new_game(from_random_game)
        +new_random_game()
        +step(action, is_training)
        +preprocess(raw_screen, terminal)
    }
    
    class CorridorEnv {
        +numpy.ndarray desc
        +int nrow
        +int ncol
        +dict P
        +get_action_meanings()
        +_render(mode, close)
    }
    
    Environment <|-- ToyEnvironment
    Environment <|-- AtariEnvironment
    discrete.DiscreteEnv <|-- CorridorEnv
```

Sources: [environments/environment.py:19-48](), [environments/environment.py:50-54](), [environments/environment.py:56-124](), [environments/corridor.py:32-101]()

## Base Environment Class

The `Environment` class provides a common interface that wraps OpenAI Gym environments with additional functionality needed for deep reinforcement learning.

### Core Functionality

| Method | Purpose | Returns |
|--------|---------|---------|
| `new_game()` | Start a new episode | `(observation, reward, terminal)` |
| `new_random_game()` | Start with random initialization | `(observation, reward, terminal)` |
| `step(action, is_training)` | Execute an action | `(observation, reward, terminal, info)` |
| `preprocess()` | Transform raw observations | Processed observation |

### Configuration Parameters

The base environment accepts several configuration parameters that control its behavior:

- `n_action_repeat`: Number of times to repeat each action
- `max_random_start`: Maximum random steps at episode start
- `observation_dims`: Target dimensions for observations
- `data_format`: Data format for observations ('NHWC' or 'NCHW')
- `display`: Whether to render the environment
- `use_cumulated_reward`: Whether to accumulate rewards over action repeats

Sources: [environments/environment.py:20-35]()

## ToyEnvironment Implementation

The `ToyEnvironment` class handles discrete state spaces by converting integer observations to one-hot encoded vectors.

### Data Flow

```mermaid
flowchart LR
    GymEnv["gym.make(env_name)"] --> IntObs["Integer Observation"]
    IntObs --> Preprocess["ToyEnvironment.preprocess()"]
    Preprocess --> OneHot["One-Hot Vector"]
    OneHot --> Agent["RL Agent"]
    
    subgraph "Preprocessing Details"
        IntObs2["obs = 2"] --> Array["zeros([n_states])"]
        Array --> SetBit["new_obs[2] = 1"]
        SetBit --> OneHot2["[0,0,1,0,0,...]"]
    end
```

### Implementation Details

The preprocessing converts discrete observations to binary vectors:

```python
def preprocess(self, obs):
    new_obs = np.zeros([self.env.observation_space.n])
    new_obs[obs] = 1
    return new_obs
```

This encoding ensures that discrete state information is properly formatted for neural network input layers.

Sources: [environments/environment.py:50-54]()

## AtariEnvironment Implementation

The `AtariEnvironment` class handles visual environments with image preprocessing and game-specific mechanics like life tracking.

### Image Preprocessing Pipeline

```mermaid
flowchart TD
    RawScreen["Raw RGB Screen\n(210×160×3)"] --> Grayscale["RGB to Grayscale\nY = 0.2126*R + 0.7152*G + 0.0722*B"]
    Grayscale --> Resize["Resize to Target Dims\n(84×84 default)"]
    Resize --> Output["Preprocessed Screen\n(84×84×1)"]
    
    subgraph "Action Handling"
        Action["Agent Action"] --> Repeat["Repeat n_action_repeat times"]
        Repeat --> GymStep["gym.step(action)"]
        GymStep --> Accumulate["Accumulate Rewards"]
    end
    
    subgraph "Life Tracking"
        Lives["Track Lives"] --> LifeLoss{"Life Lost?"}
        LifeLoss -->|Yes| Terminal["Set Terminal=True"]
        LifeLoss -->|No| Continue["Continue Episode"]
    end
```

### Atari-Specific Features

The `AtariEnvironment` implements several features specific to Atari games:

1. **Action Repetition**: Each action is repeated `n_action_repeat` times to reduce computational overhead
2. **Life Tracking**: Episodes terminate when the agent loses a life (during training)
3. **Random Starts**: Episodes begin with up to `max_random_start` random actions
4. **Reward Handling**: Option to use cumulated rewards over action repeats

### Key Methods

| Method | Purpose | Special Behavior |
|--------|---------|------------------|
| `new_random_game()` | Random episode start | Executes 0-30 random actions |
| `step(action, is_training)` | Execute action | Handles life loss as terminal state |
| `preprocess(raw_screen, terminal)` | Image preprocessing | RGB→Grayscale→Resize |

Sources: [environments/environment.py:56-124]()

## CorridorEnv Custom Environment

The framework includes a custom grid-world environment called `CorridorEnv` that implements a navigation task with multiple goal types.

### Grid Layout

The corridor environment uses character-based grid maps:

```
HHHD
FFFF
FHHH
SHHH
```

Where:
- `S`: Starting position (safe)
- `F`: Frozen surface (safe)
- `H`: Hole (terminal, negative reward)
- `A`: Adjacent goal (reward = 1.0)
- `D`: Distant goal (reward = 10.0)

### Registered Variants

The framework registers multiple corridor environment variants:

| Environment ID | Map Size | Actions | Time Limit |
|----------------|----------|---------|------------|
| `CorridorSmall-v5` | 4×4 | 5 | 100 steps |
| `CorridorSmall-v10` | 4×4 | 10 | 100 steps |
| `CorridorBig-v5` | 9×9 | 5 | 100 steps |
| `CorridorBig-v10` | 9×9 | 10 | 100 steps |

### Action Space

The corridor environment supports configurable action spaces:
- Actions 0-3: Left, Down, Right, Up
- Additional actions (5-9): NoOp actions for exploration

Sources: [environments/corridor.py:32-162]()

## Environment Integration

### Environment Factory Pattern

The framework determines environment type based on the environment name and creates appropriate wrappers:

```mermaid
flowchart TD
    EnvName["env_name parameter"] --> Check{"Environment Type?"}
    Check -->|"Atari games"| AtariEnv["AtariEnvironment"]
    Check -->|"Discrete spaces"| ToyEnv["ToyEnvironment"]
    Check -->|"Custom corridors"| CorridorEnv["CorridorEnv"]
    
    AtariEnv --> GymMake["gym.make(env_name)"]
    ToyEnv --> GymMake
    CorridorEnv --> GymRegister["gym.register()"]
    
    GymMake --> Wrapper["Environment Wrapper"]
    GymRegister --> Wrapper
    Wrapper --> Agent["RL Agent"]
```

### Environment Selection Logic

Environment types are automatically determined by analyzing the environment name:

- Names containing common Atari game identifiers → `AtariEnvironment`
- Names for discrete/simple environments → `ToyEnvironment`
- Registered custom environments → Direct instantiation

### Preprocessing Compatibility

Different environment types produce observations compatible with specific network architectures:

| Environment Type | Output Format | Compatible Networks |
|------------------|---------------|---------------------|
| `ToyEnvironment` | One-hot vectors | MLP networks |
| `AtariEnvironment` | Grayscale images | CNN networks |
| `CorridorEnv` | Discrete integers | MLP networks (via ToyEnvironment) |

Sources: [environments/environment.py:19-48](), [environments/corridor.py:124-162]()

---

