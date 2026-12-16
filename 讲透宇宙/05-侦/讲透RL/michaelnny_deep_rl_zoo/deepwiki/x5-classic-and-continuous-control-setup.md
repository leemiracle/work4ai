<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page Classic and Continuous Control Setup · fetched 2026-12-07 -->

# Classic and Continuous Control Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/gym_env.py](deep_rl_zoo/gym_env.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the setup and preprocessing pipelines for classic control environments (CartPole, LunarLander, MountainCar) and continuous control environments (Humanoid, Ant, robotic tasks). These environments require significantly different preprocessing than Atari games due to their distinct observation and action spaces.

For Atari environment setup, see [Atari Environment Setup](#2.1.2). For details on individual wrapper implementations, see [Environment Wrappers](#2.1.1).

## Classic Control Environments

Classic control environments are vector-based tasks with low-dimensional state spaces and discrete actions. The repository supports standard OpenAI Gym environments including CartPole-v1, LunarLander-v2, MountainCar-v0, and Acrobot-v1.

### Supported Environments

The repository maintains a list of classic control environment names in [deep_rl_zoo/gym_env.py:44]():

```python
CLASSIC_ENV_NAMES = ['CartPole-v1', 'LunarLander-v2', 'MountainCar-v0', 'Acrobot-v1']
```

These environments share the following characteristics:
- **Vector observations**: Low-dimensional state vectors (typically 2-8 dimensions)
- **Discrete actions**: Small action spaces (2-4 actions)
- **Deterministic physics**: No frame-level stochasticity
- **No visual processing**: Observations are already numeric features

### Classic Control Preprocessing Pipeline

The `create_classic_environment()` function at [deep_rl_zoo/gym_env.py:508-547]() implements a minimal preprocessing pipeline suitable for vector-based control tasks.

```mermaid
graph TB
    Start["gym.make(env_name)"]
    
    CheckReward{"max_abs_reward<br/>specified?"}
    RecordRaw["RecordRawReward<br/>(save original reward)"]
    ClipReward["ClipRewardWithBound<br/>(clip to [-max, max])"]
    
    CheckObscure{"obscure_epsilon<br/>> 0.0?"}
    ObscureObs["ObscureObservation<br/>(POMDP with probability ε)"]
    
    Final["Processed Environment"]
    
    Start --> CheckReward
    CheckReward -->|Yes| RecordRaw
    RecordRaw --> ClipReward
    ClipReward --> CheckObscure
    CheckReward -->|No| CheckObscure
    
    CheckObscure -->|Yes| ObscureObs
    ObscureObs --> Final
    CheckObscure -->|No| Final
```

**Diagram: Classic Control Environment Creation Pipeline**

Sources: [deep_rl_zoo/gym_env.py:508-547]()

### Function Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `env_name` | str | required | Environment name with version (e.g., "CartPole-v1") |
| `seed` | int | 1 | Random seed (currently disabled due to multiprocessing bug) |
| `max_abs_reward` | int | None | If set, clips rewards to [-max_abs_reward, max_abs_reward] |
| `obscure_epsilon` | float | 0.0 | Probability of obscuring observation (creates POMDP) |

Sources: [deep_rl_zoo/gym_env.py:508-547]()

### Key Implementation Details

#### Reward Clipping
When `max_abs_reward` is specified, the pipeline applies two wrappers:
1. **RecordRawReward** [deep_rl_zoo/gym_env.py:409-418]() - Stores unclipped reward in `info['raw_reward']`
2. **ClipRewardWithBound** [deep_rl_zoo/gym_env.py:361-369]() - Clips reward to specified bounds

This allows algorithms to use clipped rewards for training while still tracking raw performance.

#### Seeding Issue
The seed parameter at [deep_rl_zoo/gym_env.py:536]() is commented out due to a multiprocessing bug:

```python
# env.seed(seed)  # Commented out due to multiprocessing issue
```

This bug specifically affects classic control environments when using distributed training. The error occurs during process spawning when the RandomNumberGenerator cannot be properly pickled. Atari environments are not affected by this issue.

Sources: [deep_rl_zoo/gym_env.py:527-536]()

## Continuous Control Environments

Continuous control environments represent robotic manipulation and locomotion tasks with continuous action spaces. These include MuJoCo-based environments like Humanoid, Ant, HalfCheetah, and Hopper.

### Continuous Control Preprocessing Pipeline

The `create_continuous_environment()` function at [deep_rl_zoo/gym_env.py:550-588]() implements a comprehensive normalization and clipping pipeline tailored for continuous action spaces.

```mermaid
graph TB
    Start["gym.make(env_name)"]
    
    ClipAction["gym.wrappers.ClipAction<br/>(ensure actions in valid range)"]
    NormObs["gym.wrappers.NormalizeObservation<br/>(running mean/std normalization)"]
    RecordRaw["RecordRawReward<br/>(save original reward)"]
    NormReward["gym.wrappers.NormalizeReward<br/>(running mean/std normalization)"]
    ClipObs["ClipObservationWithBound<br/>(clip to [-max_abs_obs, max_abs_obs])"]
    ClipReward["ClipRewardWithBound<br/>(clip to [-max_abs_reward, max_abs_reward])"]
    
    Seed["Seed environment,<br/>action_space,<br/>observation_space"]
    Final["Processed Environment"]
    
    Start --> ClipAction
    ClipAction --> NormObs
    NormObs --> RecordRaw
    RecordRaw --> NormReward
    NormReward --> ClipObs
    ClipObs --> ClipReward
    ClipReward --> Seed
    Seed --> Final
```

**Diagram: Continuous Control Environment Creation Pipeline**

Sources: [deep_rl_zoo/gym_env.py:550-588]()

### Function Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `env_name` | str | required | Environment name with version (e.g., "Humanoid-v3") |
| `seed` | int | 1 | Random seed for environment and spaces |
| `max_abs_obs` | int | 10 | Maximum absolute value for observations |
| `max_abs_reward` | int | 10 | Maximum absolute value for rewards |

Sources: [deep_rl_zoo/gym_env.py:550-588]()

### Preprocessing Stages

#### 1. Action Clipping
The `gym.wrappers.ClipAction` wrapper [deep_rl_zoo/gym_env.py:571]() ensures all actions are within the valid action space bounds. This is critical for continuous control where neural networks may output values outside the valid range.

#### 2. Observation Normalization
The `gym.wrappers.NormalizeObservation` wrapper [deep_rl_zoo/gym_env.py:572]() maintains running statistics (mean and standard deviation) of observations and normalizes them to have approximately zero mean and unit variance. This improves training stability for policy gradient algorithms.

#### 3. Reward Normalization
The `gym.wrappers.NormalizeReward` wrapper [deep_rl_zoo/gym_env.py:576]() applies similar running normalization to rewards. Combined with observation normalization, this stabilizes the learning signal.

#### 4. Observation and Reward Clipping
After normalization, the pipeline applies explicit clipping:
- **ClipObservationWithBound** [deep_rl_zoo/gym_env.py:582]() - Clips observations to [-max_abs_obs, max_abs_obs]
- **ClipRewardWithBound** [deep_rl_zoo/gym_env.py:583]() - Clips rewards to [-max_abs_reward, max_abs_reward]

This prevents extreme outliers from destabilizing training, even after normalization.

#### 5. Comprehensive Seeding
Unlike classic control, continuous control environments seed three components [deep_rl_zoo/gym_env.py:585-587]():

```python
env.seed(seed)
env.action_space.seed(seed)
env.observation_space.seed(seed)
```

This ensures reproducibility across all stochastic components.

Sources: [deep_rl_zoo/gym_env.py:571-587]()

## Comparison with Atari Setup

The following table contrasts preprocessing requirements across environment types:

| Preprocessing Step | Atari | Classic Control | Continuous Control |
|-------------------|-------|-----------------|-------------------|
| **Frame stacking** | Yes (4 frames) | No | No |
| **Frame resizing** | Yes (84x84) | No | No |
| **Grayscale conversion** | Yes | No | No |
| **Action repetition** | Yes (4 steps) | No | No |
| **Reward clipping** | Yes ([-1, 1]) | Optional | Yes (after normalization) |
| **Observation normalization** | No | No | Yes (running mean/std) |
| **Reward normalization** | No | No | Yes (running mean/std) |
| **Action clipping** | No (discrete) | No (discrete) | Yes (continuous bounds) |
| **Channel reordering** | Yes ([C,H,W]) | No | No |
| **Noop reset** | Yes | No | No |
| **Life loss handling** | Yes | No | No |

Sources: [deep_rl_zoo/gym_env.py:421-588]()

## Environment Creation Functions

The following diagram maps environment types to their creation functions and required dependencies:

```mermaid
graph LR
    subgraph "Entry Points"
        ClassicScript["run_classic.py"]
        ContinuousScript["run_continuous.py"]
    end
    
    subgraph "Creation Functions"
        CreateClassic["create_classic_environment()<br/>line 508-547"]
        CreateContinuous["create_continuous_environment()<br/>line 550-588"]
    end
    
    subgraph "Environment Types"
        CartPole["CartPole-v1<br/>(4D obs, 2 actions)"]
        LunarLander["LunarLander-v2<br/>(8D obs, 4 actions)"]
        MountainCar["MountainCar-v0<br/>(2D obs, 3 actions)"]
        Acrobot["Acrobot-v1<br/>(6D obs, 3 actions)"]
        
        Humanoid["Humanoid-v3<br/>(376D obs, 17 actions)"]
        Ant["Ant-v3<br/>(111D obs, 8 actions)"]
        HalfCheetah["HalfCheetah-v3<br/>(17D obs, 6 actions)"]
    end
    
    subgraph "Dependencies"
        GymCore["gym 0.25.2"]
        Box2D["box2d-py 2.3.5<br/>(for LunarLander)"]
        MuJoCo["mujoco 2.2.2<br/>(for robotic tasks)"]
    end
    
    ClassicScript --> CreateClassic
    ContinuousScript --> CreateContinuous
    
    CreateClassic --> CartPole
    CreateClassic --> LunarLander
    CreateClassic --> MountainCar
    CreateClassic --> Acrobot
    
    CreateContinuous --> Humanoid
    CreateContinuous --> Ant
    CreateContinuous --> HalfCheetah
    
    CartPole --> GymCore
    MountainCar --> GymCore
    Acrobot --> GymCore
    LunarLander --> Box2D
    
    Humanoid --> MuJoCo
    Ant --> MuJoCo
    HalfCheetah --> MuJoCo
```

**Diagram: Environment Type to Creation Function Mapping**

Sources: [deep_rl_zoo/gym_env.py:44](), [deep_rl_zoo/gym_env.py:508-588](), [requirements.txt:6-15]()

## Key Design Decisions

### Minimal Processing for Classic Control
Classic control environments receive minimal preprocessing because:
1. **Low-dimensional observations** - State vectors are already compact and informative
2. **Discrete actions** - No need for action clipping or normalization
3. **Simple dynamics** - Deterministic physics don't require frame stacking
4. **Fast episodes** - Short episode lengths make reward normalization less critical

The only modifications are optional reward clipping (to prevent extreme values) and obscuring (to study partial observability).

Sources: [deep_rl_zoo/gym_env.py:508-547]()

### Comprehensive Normalization for Continuous Control
Continuous control requires extensive preprocessing because:
1. **High-dimensional observations** - State vectors can have hundreds of dimensions with varying scales
2. **Continuous actions** - Neural network outputs must be constrained to valid ranges
3. **Sparse rewards** - Reward normalization helps with credit assignment in long episodes
4. **Multi-scale features** - Different observation dimensions may have vastly different magnitudes

The normalization pipeline (observation → reward → clipping) ensures stable training for policy gradient algorithms like PPO and SAC.

Sources: [deep_rl_zoo/gym_env.py:550-588]()

### Lambda Function Avoidance
The continuous control setup explicitly avoids using lambda functions for observation and reward transformation [deep_rl_zoo/gym_env.py:579-581]():

```python
# Notice using lambda function does not work with python multiprocessing
# env = gym.wrappers.TransformObservation(env, lambda obs: np.clip(obs, -max_abs_obs, max_abs_obs))
# env = gym.wrappers.TransformReward(env, lambda reward: np.clip(reward, -max_abs_reward, max_abs_reward))
```

Instead, the code uses explicit wrapper classes (`ClipObservationWithBound`, `ClipRewardWithBound`) that can be properly serialized for multiprocessing. This is essential for distributed training with parallel actors.

Sources: [deep_rl_zoo/gym_env.py:579-583]()

## Usage Examples

### Creating Classic Control Environment

```python
from deep_rl_zoo.gym_env import create_classic_environment

# Basic CartPole setup
env = create_classic_environment(
    env_name='CartPole-v1',
    seed=42,
)

# LunarLander with reward clipping
env = create_classic_environment(
    env_name='LunarLander-v2',
    seed=42,
    max_abs_reward=10,  # Clip rewards to [-10, 10]
)

# POMDP version with observation obscuring
env = create_classic_environment(
    env_name='CartPole-v1',
    seed=42,
    obscure_epsilon=0.3,  # 30% chance of zero observation
)
```

Sources: [deep_rl_zoo/gym_env.py:508-547]()

### Creating Continuous Control Environment

```python
from deep_rl_zoo.gym_env import create_continuous_environment

# Standard Humanoid setup
env = create_continuous_environment(
    env_name='Humanoid-v3',
    seed=42,
    max_abs_obs=10,     # Clip normalized obs to [-10, 10]
    max_abs_reward=10,  # Clip normalized reward to [-10, 10]
)

# Ant with tighter bounds
env = create_continuous_environment(
    env_name='Ant-v3',
    seed=42,
    max_abs_obs=5,
    max_abs_reward=5,
)
```

Sources: [deep_rl_zoo/gym_env.py:550-588]()

## Wrapper Reference

The following wrappers are used in classic and continuous control setups:

| Wrapper | Location | Purpose | Used In |
|---------|----------|---------|---------|
| `RecordRawReward` | [deep_rl_zoo/gym_env.py:409-418]() | Store original reward in info dict | Both |
| `ClipRewardWithBound` | [deep_rl_zoo/gym_env.py:361-369]() | Clip rewards to specified bounds | Both |
| `ObscureObservation` | [deep_rl_zoo/gym_env.py:345-358]() | Create POMDP by obscuring states | Classic only |
| `ClipObservationWithBound` | [deep_rl_zoo/gym_env.py:398-406]() | Clip observations to bounds | Continuous only |
| `gym.wrappers.ClipAction` | gym package | Clip actions to valid range | Continuous only |
| `gym.wrappers.NormalizeObservation` | gym package | Running normalization of observations | Continuous only |
| `gym.wrappers.NormalizeReward` | gym package | Running normalization of rewards | Continuous only |

Sources: [deep_rl_zoo/gym_env.py:345-418](), [deep_rl_zoo/gym_env.py:508-588]()

---

