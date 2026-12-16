<!-- source: DeepWiki mcp.deepwiki.com · repo ClementPerroud/Gym-Trading-Env · page 12 Integration with RL Frameworks · fetched 2026-11-13 -->

# Integration with RL Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document explains how to use Gym-Trading-Env with reinforcement learning frameworks. The trading environments (`TradingEnv` and `MultiDatasetTradingEnv`) implement the standard Gymnasium API, making them compatible with any RL framework that supports Gymnasium environments.

For basic environment usage patterns, see [Quick Start Tutorial](#2.2). For environment configuration details, see [Environment Configuration](#5.1). For advanced training features like multi-dataset and vectorized training, see [Advanced Features](#6).

## Gymnasium API Compliance

The trading environments fully implement the Gymnasium interface, providing standard methods and attributes that all RL frameworks expect.

### Standard Interface

```mermaid
classDiagram
    class Gymnasium_Env {
        <<interface>>
        +action_space: Space
        +observation_space: Space
        +reset() (observation, info)
        +step(action) (obs, reward, done, truncated, info)
        +render() Any
        +close() None
    }
    
    class TradingEnv {
        +action_space: Discrete
        +observation_space: Box
        +reset() tuple
        +step(position_index) tuple
        +render(mode) Any
        +close() None
    }
    
    class MultiDatasetTradingEnv {
        +action_space: Discrete
        +observation_space: Box
        +reset() tuple
        +step(position_index) tuple
    }
    
    Gymnasium_Env <|-- TradingEnv
    TradingEnv <|-- MultiDatasetTradingEnv
```

**Sources:** [pyproject.toml:20]() (gymnasium dependency), [rl_tutorial.rst:134-142]() (environment creation)

### Space Definitions

The environments define their spaces as follows:

| Attribute | Type | Description |
|-----------|------|-------------|
| `action_space` | `gymnasium.spaces.Discrete(n)` | Discrete space with `n` positions from the `positions` parameter |
| `observation_space` | `gymnasium.spaces.Box` | Continuous box space with shape `(n_features,)` based on DataFrame columns |

The action space size corresponds to the number of positions specified during environment initialization. For example, `positions=[-1, 0, 1]` creates a `Discrete(3)` action space.

**Sources:** [rl_tutorial.rst:11-44]() (action space explanation)

## Framework Compatibility

### Supported Frameworks

```mermaid
graph TB
    subgraph "Gym-Trading-Env Core"
        TE["TradingEnv<br/>MultiDatasetTradingEnv"]
    end
    
    subgraph "Popular RL Frameworks"
        SB3["Stable-Baselines3<br/>PPO, A2C, SAC, etc."]
        RLLIB["Ray RLlib<br/>Distributed Training"]
        CLEANRL["CleanRL<br/>Minimal Implementations"]
    end
    
    subgraph "Custom Implementations"
        CUSTOM["Custom Algorithms<br/>PyTorch/TensorFlow"]
        RESEARCH["Research Code<br/>Novel Methods"]
    end
    
    subgraph "Training Acceleration"
        VEC["gymnasium.vector<br/>SyncVectorEnv<br/>AsyncVectorEnv"]
    end
    
    TE -->|"gym.make()"| SB3
    TE -->|"RLlib config"| RLLIB
    TE -->|"gym.make()"| CLEANRL
    TE -->|"reset()/step()"| CUSTOM
    TE -->|"reset()/step()"| RESEARCH
    TE -->|"Wraps multiple envs"| VEC
    VEC -->|"Parallel rollouts"| SB3
    VEC -->|"Parallel rollouts"| RLLIB
```

The Gymnasium interface provides a stable contract between the environment and RL frameworks, ensuring compatibility across the ecosystem.

**Sources:** [README.md:27-28]() (environment purpose), [pyproject.toml:20]() (gymnasium dependency)

## Stable-Baselines3 Integration

Stable-Baselines3 (SB3) is a set of reliable implementations of RL algorithms based on PyTorch. Integration requires only standard Gymnasium environment creation.

### Basic Integration Pattern

The environment can be used directly with any SB3 algorithm:

```mermaid
sequenceDiagram
    participant User
    participant gym
    participant TradingEnv
    participant SB3_Algorithm
    
    User->>gym: gym.make("TradingEnv", df=df, ...)
    gym->>TradingEnv: __init__(df, positions, ...)
    TradingEnv-->>gym: env instance
    gym-->>User: env
    
    User->>SB3_Algorithm: PPO(policy, env, ...)
    SB3_Algorithm->>TradingEnv: reset()
    TradingEnv-->>SB3_Algorithm: observation, info
    
    loop Training Loop
        SB3_Algorithm->>TradingEnv: step(action)
        TradingEnv-->>SB3_Algorithm: obs, reward, done, truncated, info
    end
    
    User->>SB3_Algorithm: learn(total_timesteps)
    SB3_Algorithm-->>User: trained model
```

### Algorithm Selection

The following table shows common SB3 algorithms suitable for trading:

| Algorithm | Type | Best For | Action Space |
|-----------|------|----------|--------------|
| PPO | On-policy | General purpose, stable | Discrete |
| A2C | On-policy | Fast training | Discrete |
| DQN | Off-policy | Sample efficiency | Discrete |
| SAC | Off-policy | Continuous actions | Requires action space modification |
| TD3 | Off-policy | Continuous actions | Requires action space modification |

For position-based trading (discrete actions), `PPO`, `A2C`, and `DQN` work directly without modification.

**Sources:** [rl_tutorial.rst:17-30]() (position system explanation)

### Multi-Environment Training

SB3 benefits from vectorized environments for faster data collection:

```mermaid
graph LR
    subgraph "Vectorized Setup"
        VEC["SyncVectorEnv<br/>or AsyncVectorEnv"]
        E1["TradingEnv<br/>Instance 1"]
        E2["TradingEnv<br/>Instance 2"]
        EN["TradingEnv<br/>Instance N"]
    end
    
    subgraph "SB3 Training"
        ALG["PPO/A2C/DQN<br/>Algorithm"]
        BUF["Replay Buffer<br/>or Rollout Buffer"]
    end
    
    VEC --> E1
    VEC --> E2
    VEC --> EN
    ALG <--> VEC
    ALG --> BUF
```

Each vectorized environment instance can use the same or different datasets. For multi-dataset training to prevent overfitting, see [Multi-Dataset Training](#6.1).

**Sources:** [rl_tutorial.rst:134-142]() (environment creation)

## Ray RLlib Integration

Ray RLlib provides scalable distributed RL training with support for multiple frameworks and algorithms.

### Configuration Pattern

RLlib uses a configuration-based approach for environment setup:

```mermaid
graph TB
    subgraph "RLlib Configuration"
        CONFIG["RLlib Config Dict"]
        ENV_CONFIG["env_config<br/>Parameters"]
        ENV_CREATOR["Environment Creator<br/>Callable Function"]
    end
    
    subgraph "Environment Registration"
        REG["tune.register_env()"]
        FACTORY["Lambda or Function<br/>Returns TradingEnv"]
    end
    
    subgraph "Training Setup"
        TRAINER["Trainer/Algorithm<br/>PPO, APPO, etc."]
        WORKERS["RolloutWorkers<br/>Parallel Envs"]
    end
    
    CONFIG --> ENV_CONFIG
    ENV_CONFIG --> ENV_CREATOR
    ENV_CREATOR --> REG
    REG --> FACTORY
    FACTORY --> WORKERS
    CONFIG --> TRAINER
    TRAINER --> WORKERS
```

### Distributed Training Capabilities

RLlib enables distributed training across multiple CPU cores or machines:

| Feature | Description | Benefit |
|---------|-------------|---------|
| Remote Workers | Parallel environment rollouts on separate processes/machines | Faster data collection |
| GPU Utilization | Centralized policy training on GPU while CPU workers collect data | Efficient resource usage |
| Async Training | APPO algorithm with asynchronous updates | Maximum throughput |
| Hyperparameter Tuning | Integration with Ray Tune for parallel HPO | Automated optimization |

For environments with long episodes (common in trading), distributed rollouts significantly reduce wall-clock training time.

**Sources:** [README.md:38-42]() (key features)

### Multi-Dataset Distribution

RLlib workers can be configured to use different datasets, providing built-in multi-dataset training:

```mermaid
graph TB
    subgraph "Dataset Pool"
        DS1["Dataset 1<br/>2020 Data"]
        DS2["Dataset 2<br/>2021 Data"]
        DS3["Dataset 3<br/>2022 Data"]
    end
    
    subgraph "RLlib Workers"
        W1["Worker 1<br/>TradingEnv"]
        W2["Worker 2<br/>TradingEnv"]
        W3["Worker 3<br/>TradingEnv"]
    end
    
    subgraph "Central Trainer"
        POLICY["Policy Network<br/>Shared Parameters"]
        LEARNER["Learner<br/>Gradient Updates"]
    end
    
    DS1 -->|"env_config"| W1
    DS2 -->|"env_config"| W2
    DS3 -->|"env_config"| W3
    
    W1 -->|"Rollouts"| POLICY
    W2 -->|"Rollouts"| POLICY
    W3 -->|"Rollouts"| POLICY
    
    POLICY --> LEARNER
    LEARNER -->|"Updated Weights"| POLICY
```

This pattern naturally implements multi-dataset training without requiring `MultiDatasetTradingEnv`, though `MultiDatasetTradingEnv` can also be used with RLlib for per-episode dataset rotation.

**Sources:** [rl_tutorial.rst:134-142]() (environment initialization)

## Custom RL Algorithm Integration

For researchers implementing novel algorithms or custom trading strategies, the standard Gymnasium interface provides straightforward integration.

### Basic Training Loop Structure

```mermaid
sequenceDiagram
    participant Algorithm
    participant TradingEnv
    participant Policy
    participant ReplayBuffer
    
    Algorithm->>TradingEnv: reset()
    TradingEnv-->>Algorithm: observation, info
    
    loop Episode
        Algorithm->>Policy: select_action(observation)
        Policy-->>Algorithm: action
        Algorithm->>TradingEnv: step(action)
        TradingEnv-->>Algorithm: next_obs, reward, done, truncated, info
        Algorithm->>ReplayBuffer: store(obs, action, reward, next_obs, done)
        
        alt Training Step
            Algorithm->>ReplayBuffer: sample_batch()
            ReplayBuffer-->>Algorithm: batch
            Algorithm->>Policy: update(batch)
        end
        
        alt Episode Done
            Algorithm->>TradingEnv: reset()
            TradingEnv-->>Algorithm: observation, info
        end
    end
```

### State and Information Access

The environment provides rich information through the `info` dictionary returned by `reset()` and `step()`:

| Info Key | Description | Use Case |
|----------|-------------|----------|
| Custom metrics | User-defined performance indicators | Algorithm-specific tracking |
| Episode statistics | Returns, Sharpe ratio, etc. | Performance logging |
| Portfolio state | Current positions, value | State augmentation |

For accessing historical states within custom reward functions or metrics, see [History Object](#8.4).

**Sources:** [rl_tutorial.rst:154-160]() (basic training loop)

### PyTorch/TensorFlow Integration

The observation and action spaces work seamlessly with deep learning frameworks:

```mermaid
graph LR
    subgraph "Environment"
        OBS["Observations<br/>numpy.ndarray<br/>shape: (n_features,)"]
        ACT["Actions<br/>int<br/>range: [0, n_positions)"]
    end
    
    subgraph "PyTorch"
        TENSOR["torch.Tensor<br/>Batch Processing"]
        NET["Neural Network<br/>Policy/Q-Network"]
    end
    
    subgraph "TensorFlow"
        TF_TENSOR["tf.Tensor<br/>Batch Processing"]
        TF_NET["Keras Model<br/>Policy/Q-Network"]
    end
    
    OBS -->|"torch.from_numpy()"| TENSOR
    TENSOR --> NET
    NET -->|"argmax()/sample()"| ACT
    
    OBS -->|"tf.convert_to_tensor()"| TF_TENSOR
    TF_TENSOR --> TF_NET
    TF_NET -->|"argmax()/sample()"| ACT
```

The numpy array format of observations allows direct conversion to tensors without data copying overhead.

**Sources:** [pyproject.toml:20]() (numpy dependency)

## Vectorized Environment Support

Vectorized environments enable parallel rollout collection, significantly improving training efficiency for all frameworks.

### Gymnasium Vector API

```mermaid
graph TB
    subgraph "Vector Environment Types"
        SYNC["SyncVectorEnv<br/>Sequential Execution"]
        ASYNC["AsyncVectorEnv<br/>Parallel Execution"]
    end
    
    subgraph "Environment Instances"
        E1["TradingEnv 1"]
        E2["TradingEnv 2"]
        E3["TradingEnv 3"]
        EN["TradingEnv N"]
    end
    
    subgraph "RL Algorithm"
        ALG["Training Algorithm<br/>Any Framework"]
    end
    
    SYNC --> E1
    SYNC --> E2
    SYNC --> E3
    SYNC --> EN
    
    ASYNC --> E1
    ASYNC --> E2
    ASYNC --> E3
    ASYNC --> EN
    
    ALG <-->|"Batched reset()/step()"| SYNC
    ALG <-->|"Batched reset()/step()"| ASYNC
```

### Synchronous vs Asynchronous

| Type | Execution | Best For | Overhead |
|------|-----------|----------|----------|
| `SyncVectorEnv` | Sequential in single process | Debugging, light envs | Minimal |
| `AsyncVectorEnv` | Parallel across processes | Heavy computation, slow envs | Process communication |

For trading environments with moderate computation (feature calculation, portfolio updates), `SyncVectorEnv` often provides the best balance of performance and simplicity. Use `AsyncVectorEnv` when episode steps are computationally expensive or environments interact with external systems.

**Sources:** [README.md:38-42]() (performance features)

### Multi-Dataset Vectorization

Combining vectorized environments with multi-dataset training provides robust generalization:

```mermaid
graph TB
    subgraph "Vectorized Multi-Dataset Setup"
        VEC["Vector Environment<br/>N parallel envs"]
    end
    
    subgraph "Dataset Assignment Strategy"
        SAME["Same Dataset<br/>All envs use one dataset"]
        DIFF["Different Datasets<br/>Each env uses unique dataset"]
        MULTI["MultiDatasetTradingEnv<br/>Each env rotates datasets"]
    end
    
    subgraph "Training Benefits"
        SPEED["Faster Training<br/>Parallel rollouts"]
        ROBUST["Robust Learning<br/>Diverse experiences"]
        GENERAL["Better Generalization<br/>Multiple market conditions"]
    end
    
    VEC --> SAME
    VEC --> DIFF
    VEC --> MULTI
    
    SAME --> SPEED
    DIFF --> SPEED
    DIFF --> ROBUST
    MULTI --> SPEED
    MULTI --> ROBUST
    MULTI --> GENERAL
```

The choice depends on training objectives:
- **Same dataset**: Maximum sample efficiency, risk of overfitting
- **Different datasets**: Good generalization, requires more datasets
- **MultiDatasetTradingEnv**: Best generalization, automatic rotation per episode

**Sources:** [rl_tutorial.rst:134-142]() (environment creation)

## Common Integration Patterns

### Environment Factory Pattern

For reproducible training across different frameworks:

```mermaid
graph LR
    subgraph "Configuration"
        CFG["Config Dict<br/>df, positions,<br/>fees, etc."]
    end
    
    subgraph "Factory Function"
        FACTORY["make_env()<br/>Callable"]
        PREPROC["Data Preprocessing"]
        CREATE["gym.make()"]
    end
    
    subgraph "Usage Contexts"
        SB3_USE["SB3 Training"]
        RLLIB_USE["RLlib Training"]
        EVAL["Evaluation"]
        VEC_USE["Vectorized Envs"]
    end
    
    CFG --> FACTORY
    FACTORY --> PREPROC
    PREPROC --> CREATE
    CREATE --> SB3_USE
    CREATE --> RLLIB_USE
    CREATE --> EVAL
    CREATE --> VEC_USE
```

A factory function encapsulates data loading, preprocessing, and environment creation, ensuring consistent configuration across training runs and frameworks.

**Sources:** [rl_tutorial.rst:54-86]() (data loading and preprocessing)

### Episode Logging Pattern

All frameworks can leverage the environment's logging capabilities:

```mermaid
sequenceDiagram
    participant Framework
    participant TradingEnv
    participant LogFile
    
    Framework->>TradingEnv: reset()
    
    loop Training Episodes
        Framework->>TradingEnv: step(action)
        Note over TradingEnv: Records state,<br/>actions, rewards
    end
    
    Framework->>TradingEnv: save_for_render(path)
    TradingEnv->>LogFile: Serialize episode data
    
    Note over Framework,LogFile: Training continues...<br/>Logs accumulate
    
    Framework->>TradingEnv: Final episode
    Framework->>TradingEnv: save_for_render(path)
    TradingEnv->>LogFile: Serialize episode data
```

Episode logs can be saved periodically during training without interrupting the learning process, then visualized later using the Renderer. See [Renderer System](#7.1) for visualization details.

**Sources:** [rl_tutorial.rst:167]() (rendering reference)

### Reward Function Customization

All frameworks benefit from domain-specific reward shaping:

```mermaid
graph TB
    subgraph "Default Reward"
        DEF["Portfolio Value Change<br/>reward = portfolio_value[t] - portfolio_value[t-1]"]
    end
    
    subgraph "Custom Reward Functions"
        SHARPE["Sharpe Ratio<br/>Risk-adjusted returns"]
        DRAWDOWN["Drawdown Penalty<br/>Discourage large losses"]
        HOLDING["Holding Penalty<br/>Encourage trading"]
        MULTI["Multi-objective<br/>Weighted combination"]
    end
    
    subgraph "Implementation"
        FUNC["reward_function parameter<br/>Callable[History] -> float"]
        HIST["History object<br/>Access to all past states"]
    end
    
    DEF -.->|"Can replace with"| SHARPE
    DEF -.->|"Can replace with"| DRAWDOWN
    DEF -.->|"Can replace with"| HOLDING
    DEF -.->|"Can replace with"| MULTI
    
    SHARPE --> FUNC
    DRAWDOWN --> FUNC
    HOLDING --> FUNC
    MULTI --> FUNC
    
    FUNC --> HIST
```

Custom reward functions receive the `History` object, providing access to portfolio values, positions, actions, and custom metrics. See [Custom Reward Functions](#8.1) for implementation details.

**Sources:** [rl_tutorial.rst:165]() (customization reference)

## Framework-Specific Considerations

### Observation Normalization

Different frameworks handle observation normalization differently:

| Framework | Normalization | Notes |
|-----------|---------------|-------|
| Stable-Baselines3 | `VecNormalize` wrapper | Optional, tracks running statistics |
| RLlib | Built-in preprocessors | Configured in algorithm settings |
| Custom | Manual implementation | Full control over scaling method |

Features should be preprocessed to reasonable ranges (e.g., using percentage changes, ratios) before environment initialization. Additional normalization can be applied by the framework.

**Sources:** [rl_tutorial.rst:98-118]() (feature engineering)

### Action Space Handling

The discrete action space (position indices) works identically across frameworks:

```mermaid
graph LR
    subgraph "Environment Action Space"
        DISC["Discrete(N)<br/>positions = [-1, 0, 0.5, 1]<br/>N = 4"]
    end
    
    subgraph "Framework Action Selection"
        SB3_ACT["SB3: Categorical<br/>Distribution"]
        RLLIB_ACT["RLlib: Discrete<br/>Action Distribution"]
        CUSTOM_ACT["Custom: Softmax<br/>or Argmax"]
    end
    
    subgraph "Position Execution"
        ENV["TradingEnv.step(action_idx)<br/>Maps to positions[action_idx]"]
    end
    
    DISC --> SB3_ACT
    DISC --> RLLIB_ACT
    DISC --> CUSTOM_ACT
    
    SB3_ACT --> ENV
    RLLIB_ACT --> ENV
    CUSTOM_ACT --> ENV
```

The environment automatically maps action indices to position values, so frameworks only need to select an integer action in `[0, N)`.

**Sources:** [rl_tutorial.rst:14-30]() (position explanation)

### Hyperparameter Guidance

Framework-independent hyperparameter considerations for trading environments:

| Parameter | Recommendation | Rationale |
|-----------|----------------|-----------|
| Episode length | Match validation period | Realistic evaluation timeframe |
| Learning rate | Start conservative (1e-4) | Financial data is noisy |
| Batch size | Larger (256-2048) | More stable gradients |
| Training timesteps | Millions | Complex temporal patterns |
| Reward discount (γ) | 0.99-0.999 | Long-term planning needed |

These values should be tuned based on specific market conditions and trading strategies.

**Sources:** [rl_tutorial.rst:154-164]() (training loop example)

## Best Practices

### Training Workflow

```mermaid
flowchart TD
    START["Start"] --> DATA["Prepare Data<br/>Download, clean, engineer features"]
    DATA --> SINGLE["Single-Dataset Testing<br/>Verify environment setup"]
    SINGLE --> BASELINE["Baseline Evaluation<br/>Random or simple agent"]
    BASELINE --> MULTI{"Multi-Dataset<br/>Available?"}
    
    MULTI -->|"Yes"| MULTITRAIN["Multi-Dataset Training<br/>Better generalization"]
    MULTI -->|"No"| SINGLETRAIN["Single-Dataset Training<br/>Be aware of overfitting"]
    
    MULTITRAIN --> VEC{"Use<br/>Vectorization?"}
    SINGLETRAIN --> VEC
    
    VEC -->|"Yes"| VECTRAIN["Vectorized Training<br/>Faster iteration"]
    VEC -->|"No"| SEQTRAIN["Sequential Training<br/>Simpler debugging"]
    
    VECTRAIN --> MONITOR["Monitor Performance<br/>Custom metrics, episode logs"]
    SEQTRAIN --> MONITOR
    
    MONITOR --> EVAL["Evaluation<br/>Unseen test periods"]
    EVAL --> VIS["Visualization<br/>Renderer analysis"]
    VIS --> DECIDE{"Satisfactory?"}
    
    DECIDE -->|"No"| TUNE["Tune Hyperparameters<br/>Adjust rewards/features"]
    DECIDE -->|"Yes"| DEPLOY["Deploy/Publish Results"]
    
    TUNE --> MULTI
```

### Debugging Recommendations

When integrating with a new framework:

1. **Start Simple**: Use `TradingEnv` with minimal features and short episodes
2. **Verify Spaces**: Print `env.action_space` and `env.observation_space` to confirm framework compatibility
3. **Test Episode**: Run one complete episode manually before starting training
4. **Check Info Dict**: Inspect the `info` dictionary for custom metrics and episode statistics
5. **Save Early**: Use `save_for_render()` on early episodes to visualize behavior
6. **Compare Frameworks**: Test the same configuration across different frameworks to validate consistency

**Sources:** [rl_tutorial.rst:154-164]() (basic episode execution)

---

This document provides the foundation for integrating Gym-Trading-Env with any reinforcement learning framework. For specific implementation examples, see [Examples and Tutorials](#10). For advanced customization of the training process, see [Customization Guide](#8).

---

