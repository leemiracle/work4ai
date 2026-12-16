<!-- source: DeepWiki mcp.deepwiki.com · repo vwxyzjn/cleanrl · page 5 Environment Integrations · fetched 2026-11-19 -->

# Environment Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/get-started/installation.md](docs/get-started/installation.md)
- [docs/index.md](docs/index.md)
- [docs/rl-algorithms/overview.md](docs/rl-algorithms/overview.md)
- [docs/rl-algorithms/ppo.md](docs/rl-algorithms/ppo.md)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This document provides an overview of how CleanRL integrates with different reinforcement learning environment libraries. CleanRL supports six major environment families, each requiring specific preprocessing pipelines, wrappers, and dependencies. For detailed implementation specifics of each environment type, see the child pages: [Classic Control](#5.1), [Atari Games](#5.2), [MuJoCo and Continuous Control](#5.3), [Procgen and Generalization](#5.4), [Multi-agent Environments](#5.5), and [Isaac Gym Integration](#5.6). For high-performance vectorized environments, see [EnvPool Integration](#6).

Sources: [README.md:1-29](), [mkdocs.yml:31-63](), [docs/index.md:1-40]()

## Supported Environment Types

CleanRL supports the following environment families, each with specific installation requirements and algorithm variants:

| Environment Type | Library | Action Space | Observation Space | Installation Extra | Primary Use Case |
|-----------------|---------|--------------|-------------------|-------------------|------------------|
| Classic Control | `gymnasium` | Discrete/Box | Box (low-dim) | Core dependency | Simple testing, debugging |
| Atari | `gymnasium` + `ale-py` | Discrete | Box (84×84×4) | `[atari]` | Discrete action, visual input |
| MuJoCo | `gymnasium` + `mujoco` | Box (continuous) | Box (low-dim) | `[mujoco]` | Continuous control |
| dm_control | `shimmy` + `dm_control` | Box (continuous) | Box (low-dim) | `[dm_control]` | Physics simulation |
| Procgen | `procgen` | Discrete | Box (64×64×3) | `[procgen]` | Generalization testing |
| PettingZoo | `pettingzoo` | Discrete | Box (84×84×4) | `[pettingzoo]` | Multi-agent scenarios |
| Isaac Gym | `isaacgym` | Box (continuous) | Box (low-dim) | Manual install | GPU-accelerated physics |
| EnvPool | `envpool` | Discrete | Box (84×84×4) | `[envpool]` | High-throughput training |

Sources: [README.md:99-126](), [docs/get-started/installation.md:48-67](), [docs/rl-algorithms/overview.md:5-33]()

## Installation Architecture

CleanRL uses optional dependency groups defined in `pyproject.toml` to manage environment-specific dependencies. Each environment type requires a separate installation extra:

```mermaid
graph TB
    subgraph "Core Installation"
        CORE["uv pip install ."]
    end
    
    subgraph "Optional Environment Dependencies"
        ATARI["[atari]<br/>━━━━━━<br/>ale-py<br/>gymnasium[atari]<br/>AutoROM"]
        MUJOCO["[mujoco]<br/>━━━━━━<br/>mujoco<br/>gymnasium[mujoco]"]
        DM["[dm_control]<br/>━━━━━━<br/>dm_control<br/>shimmy[dm-control]"]
        PROCGEN["[procgen]<br/>━━━━━━<br/>procgen"]
        ENVPOOL["[envpool]<br/>━━━━━━<br/>envpool"]
        PETTING["[pettingzoo]<br/>━━━━━━<br/>pettingzoo<br/>supersuit"]
    end
    
    subgraph "Usage Commands"
        ATARI_CMD["python cleanrl/ppo_atari.py<br/>--env-id BreakoutNoFrameskip-v4"]
        MUJOCO_CMD["python cleanrl/ppo_continuous_action.py<br/>--env-id Hopper-v4"]
        DM_CMD["python cleanrl/ppo_continuous_action.py<br/>--env-id dm_control/cartpole-balance-v0"]
        PROCGEN_CMD["python cleanrl/ppo_procgen.py<br/>--env-id starpilot"]
        ENVPOOL_CMD["python cleanrl/ppo_atari_envpool.py<br/>--env-id Breakout-v5"]
        PETTING_CMD["python cleanrl/ppo_pettingzoo_ma_atari.py<br/>--env-id pong_v3"]
    end
    
    CORE --> ATARI & MUJOCO & DM & PROCGEN & ENVPOOL & PETTING
    ATARI --> ATARI_CMD
    MUJOCO --> MUJOCO_CMD
    DM --> DM_CMD
    PROCGEN --> PROCGEN_CMD
    ENVPOOL --> ENVPOOL_CMD
    PETTING --> PETTING_CMD
```

**Installation pattern:**
```bash
# Install core dependencies
uv pip install .

# Install environment-specific extras
uv pip install ".[atari]"
uv pip install ".[mujoco]"
uv pip install ".[dm_control]"
uv pip install ".[procgen]"
uv pip install ".[envpool]"
uv pip install ".[pettingzoo]"
```

Sources: [README.md:76-93](), [docs/get-started/installation.md:48-67]()

## Algorithm Variant Naming Convention

CleanRL uses a systematic file naming convention to indicate environment-specific algorithm variants. The pattern follows: `{algorithm}_{environment_type}_{optional_modifiers}.py`

```mermaid
graph LR
    subgraph "Naming Pattern"
        BASE["algorithm"]
        ENV["environment_type"]
        MOD["optional_modifiers"]
        
        BASE --> ENV
        ENV --> MOD
    end
    
    subgraph "Examples"
        PPO_BASE["ppo.py<br/>(Classic Control)"]
        PPO_ATARI["ppo_atari.py<br/>(Atari games)"]
        PPO_CONT["ppo_continuous_action.py<br/>(MuJoCo/dm_control)"]
        PPO_PROCGEN["ppo_procgen.py<br/>(Procgen)"]
        PPO_PETTING["ppo_pettingzoo_ma_atari.py<br/>(Multi-agent Atari)"]
        PPO_ISAAC["ppo_continuous_action_isaacgym.py<br/>(Isaac Gym)"]
        PPO_ENVPOOL["ppo_atari_envpool.py<br/>(EnvPool Atari)"]
        PPO_LSTM["ppo_atari_lstm.py<br/>(Atari + LSTM)"]
        PPO_JAX["ppo_atari_envpool_xla_jax.py<br/>(EnvPool + JAX)"]
    end
    
    BASE -.-> PPO_BASE & PPO_ATARI & PPO_CONT
    ENV -.-> PPO_PROCGEN & PPO_PETTING & PPO_ISAAC
    MOD -.-> PPO_ENVPOOL & PPO_LSTM & PPO_JAX
```

**Naming components:**

| Component | Purpose | Examples |
|-----------|---------|----------|
| Algorithm | Base RL algorithm | `ppo`, `dqn`, `sac`, `ddpg`, `td3` |
| Environment Type | Target environment family | `atari`, `continuous_action`, `procgen`, `pettingzoo_ma_atari` |
| Modifiers | Additional features | `lstm`, `envpool`, `multigpu`, `isaacgym`, `jax` |

Sources: [README.md:135-167](), [docs/rl-algorithms/ppo.md:24-35](), [docs/rl-algorithms/overview.md:5-33]()

## Environment Wrapper Architecture

All CleanRL environment integrations follow a common pattern: environment creation through wrapper chains. Each environment type uses specific wrappers for preprocessing.

```mermaid
graph TB
    subgraph "Base Environment Creation"
        GYM_MAKE["gym.make(env_id)"]
    end
    
    subgraph "Common Wrappers (All Environments)"
        RECORD["gym.wrappers.RecordEpisodeStatistics"]
        VIDEO["gym.wrappers.RecordVideo<br/>(if --capture-video)"]
    end
    
    subgraph "Atari-Specific Wrappers"
        NOOP["NoopResetEnv<br/>(Random no-ops at reset)"]
        MAXSKIP["MaxAndSkipEnv<br/>(Frame skipping)"]
        EPISODIC["EpisodicLifeEnv<br/>(Life as episode)"]
        FIRE["FireResetEnv<br/>(Auto-fire action)"]
        RESIZE["ResizeObservation<br/>(84x84)"]
        GRAY["GrayScaleObservation"]
        CLIP["ClipRewardEnv<br/>(Reward clipping)"]
        FRAME["FrameStack<br/>(4 frames)"]
    end
    
    subgraph "Continuous Control Wrappers"
        NORM_OBS["VecNormalize<br/>(Observation normalization)"]
        CLIP_OBS["ObservationClipping"]
        REWARD_SCALE["RewardScaling"]
        REWARD_CLIP["RewardClipping"]
    end
    
    subgraph "Vectorization"
        SYNC["gym.vector.SyncVectorEnv"]
        ASYNC["gym.vector.AsyncVectorEnv"]
        ENVPOOL["envpool.make<br/>(High-performance)"]
    end
    
    GYM_MAKE --> RECORD
    RECORD --> VIDEO
    
    VIDEO --> NOOP
    NOOP --> MAXSKIP
    MAXSKIP --> EPISODIC
    EPISODIC --> FIRE
    FIRE --> RESIZE
    RESIZE --> GRAY
    GRAY --> CLIP
    CLIP --> FRAME
    
    VIDEO --> NORM_OBS
    NORM_OBS --> CLIP_OBS
    CLIP_OBS --> REWARD_SCALE
    REWARD_SCALE --> REWARD_CLIP
    
    FRAME --> SYNC
    REWARD_CLIP --> SYNC
    SYNC --> ASYNC
    ASYNC --> ENVPOOL
```

Sources: [docs/rl-algorithms/ppo.md:174-183](), [README.md:111-116]()

## Environment-Specific make_env Functions

Each algorithm variant implements a `make_env` function that returns a thunk (zero-argument callable) for lazy environment creation. This pattern enables proper environment seeding and video capture.

### Classic Control Pattern

The standard PPO implementation for classic control tasks uses a basic wrapper setup.

```python
# Conceptual pattern used in ppo.py
def make_env(env_id, seed, idx, capture_video, run_name):
    def thunk():
        if capture_video and idx == 0:
            env = gym.make(env_id, render_mode="rgb_array")
            env = gym.wrappers.RecordVideo(env, f"videos/{run_name}")
        else:
            env = gym.make(env_id)
        env = gym.wrappers.RecordEpisodeStatistics(env)
        env.action_space.seed(seed)
        return env
    return thunk
```

### Atari Pattern

Atari implementations include a standard set of wrappers defined in the script to match the "Nature DQN" preprocessing.

```python
# Conceptual pattern used in ppo_atari.py
def make_env(env_id, seed, idx, capture_video, run_name):
    def thunk():
        if capture_video and idx == 0:
            env = gym.make(env_id, render_mode="rgb_array")
            env = gym.wrappers.RecordVideo(env, f"videos/{run_name}")
        else:
            env = gym.make(env_id)
        env = gym.wrappers.RecordEpisodeStatistics(env)
        
        env = NoopResetEnv(env, noop_max=30)
        env = MaxAndSkipEnv(env, skip=4)
        env = EpisodicLifeEnv(env)
        if "FIRE" in env.unwrapped.get_action_meanings():
            env = FireResetEnv(env)
        env = ClipRewardEnv(env)
        env = gym.wrappers.ResizeObservation(env, (84, 84))
        env = gym.wrappers.GrayScaleObservation(env)
        env = gym.wrappers.FrameStack(env, 4)
        
        env.action_space.seed(seed)
        return env
    return thunk
```

Sources: [docs/rl-algorithms/ppo.md:174-183](), [README.md:20-21]()

## Environment Integration Mapping

The following table maps CleanRL algorithm files to their supported environment types:

| Algorithm Files | Classic Control | Atari | MuJoCo | dm_control | Procgen | PettingZoo | Isaac Gym | EnvPool |
|----------------|----------------|-------|--------|------------|---------|------------|-----------|---------|
| `ppo.py` | ✓ | | | | | | | |
| `ppo_atari.py` | | ✓ | | | | | | |
| `ppo_continuous_action.py` | | | ✓ | ✓ | | | | |
| `ppo_procgen.py` | | | | | ✓ | | | |
| `ppo_pettingzoo_ma_atari.py` | | | | | | ✓ | | |
| `ppo_continuous_action_isaacgym.py` | | | | | | | ✓ | |
| `ppo_atari_envpool.py` | | | | | | | | ✓ |
| `ppo_atari_lstm.py` | | ✓ | | | | | | |
| `dqn.py` | ✓ | | | | | | | |
| `dqn_atari.py` | | ✓ | | | | | | |
| `sac_continuous_action.py` | | | ✓ | | | | | |
| `sac_atari.py` | | ✓ | | | | | | |

Sources: [docs/rl-algorithms/ppo.md:24-35](), [docs/rl-algorithms/overview.md:5-33](), [README.md:135-167]()

## Action and Observation Space Handling

CleanRL algorithms automatically detect and handle different space types.

```mermaid
graph TB
    subgraph "Space Detection"
        ENV["Environment Created"]
        OBS_SPACE["envs.single_observation_space"]
        ACT_SPACE["envs.single_action_space"]
    end
    
    subgraph "Observation Space Types"
        BOX_LOW["Box (low-dim)<br/>━━━━━━<br/>Shape: (n,)<br/>CartPole, MuJoCo"]
        BOX_IMG["Box (image)<br/>━━━━━━<br/>Shape: (C,H,W)<br/>Atari: (4,84,84)"]
    end
    
    subgraph "Action Space Types"
        DISCRETE["Discrete<br/>━━━━━━<br/>gym.spaces.Discrete<br/>Atari, Classic Control"]
        CONTINUOUS["Box (continuous)<br/>━━━━━━<br/>gym.spaces.Box<br/>MuJoCo, dm_control"]
    end
    
    subgraph "Network Architecture Selection"
        MLP["MLP Network<br/>━━━━━━<br/>Low-dim observations"]
        CNN["CNN Network<br/>━━━━━━<br/>Nature CNN (Atari)<br/>IMPALA CNN (Procgen)"]
        CATEGORICAL["Categorical Policy<br/>━━━━━━<br/>Discrete actions"]
        GAUSSIAN["Gaussian Policy<br/>━━━━━━<br/>Continuous actions"]
    end
    
    ENV --> OBS_SPACE & ACT_SPACE
    OBS_SPACE --> BOX_LOW & BOX_IMG
    ACT_SPACE --> DISCRETE & CONTINUOUS
    
    BOX_LOW --> MLP
    BOX_IMG --> CNN
    DISCRETE --> CATEGORICAL
    CONTINUOUS --> GAUSSIAN
```

Sources: [docs/rl-algorithms/ppo.md:43-45](), [README.md:21]()

## Environment-Specific Implementation Details

Each environment type requires specific preprocessing and implementation details:

### Classic Control
- **Observation**: Box space with low-dimensional features.
- **Action**: Discrete or Box.
- **Preprocessing**: Minimal (`RecordEpisodeStatistics` only).
- **Network**: Simple MLP.
- **See**: [Classic Control](#5.1)

### Atari Games  
- **Observation**: Box (210, 160, 3) RGB images.
- **Action**: Discrete.
- **Preprocessing**: `NoopReset`, `MaxAndSkip`, `EpisodicLife`, `FireReset`, `ClipReward`, `Resize`, `GrayScale`, `FrameStack`.
- **Network**: Nature CNN (3 conv layers).
- **See**: [Atari Games](#5.2)

### MuJoCo and Continuous Control
- **Observation**: Box space with proprioceptive state.
- **Action**: Box (continuous).
- **Preprocessing**: `NormalizeObservation` and `NormalizeReward` wrappers.
- **Network**: Separate MLPs for actor/critic with Gaussian policy.
- **See**: [MuJoCo and Continuous Control](#5.3)

### Procgen
- **Observation**: Box (64, 64, 3) RGB images.
- **Action**: Discrete.
- **Preprocessing**: Handled internally by `procgen`.
- **Network**: IMPALA-style residual network.
- **See**: [Procgen and Generalization](#5.4)

### PettingZoo Multi-Agent
- **Observation**: Per-agent observations.
- **Action**: Per-agent discrete actions.
- **Preprocessing**: `SuperSuit` wrappers for vectorization and Atari-like preprocessing.
- **See**: [Multi-agent Environments](#5.5)

### Isaac Gym
- **Observation**: GPU-resident observation tensors.
- **Action**: Box (continuous).
- **Preprocessing**: High-speed parallel environment vectorization on GPU.
- **See**: [Isaac Gym Integration](#5.6)

Sources: [docs/rl-algorithms/ppo.md:24-35](), [README.md:104-126]()

---

