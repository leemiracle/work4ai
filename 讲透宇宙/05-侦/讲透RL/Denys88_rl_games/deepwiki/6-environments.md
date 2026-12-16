<!-- source: DeepWiki mcp.deepwiki.com · repo Denys88/rl_games · page 6 Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/algos_torch/players.py](rl_games/algos_torch/players.py)
- [rl_games/common/env_configurations.py](rl_games/common/env_configurations.py)
- [rl_games/common/player.py](rl_games/common/player.py)
- [rl_games/common/vecenv.py](rl_games/common/vecenv.py)
- [rl_games/common/wrappers.py](rl_games/common/wrappers.py)
- [rl_games/configs/atari/ppo_breakout.yaml](rl_games/configs/atari/ppo_breakout.yaml)
- [rl_games/configs/atari/ppo_breakout_envpool.yaml](rl_games/configs/atari/ppo_breakout_envpool.yaml)
- [rl_games/configs/atari/ppo_pong_envpool.yaml](rl_games/configs/atari/ppo_pong_envpool.yaml)
- [rl_games/configs/mujoco/ant.yaml](rl_games/configs/mujoco/ant.yaml)
- [rl_games/configs/mujoco/ant_envpool.yaml](rl_games/configs/mujoco/ant_envpool.yaml)
- [rl_games/configs/mujoco/humanoid_envpool.yaml](rl_games/configs/mujoco/humanoid_envpool.yaml)
- [rl_games/envs/cule.py](rl_games/envs/cule.py)
- [rl_games/envs/envpool.py](rl_games/envs/envpool.py)

</details>



This document covers the environment management system in RL Games, including environment configuration, vectorized execution backends, preprocessing wrappers, and the player interface for environment interaction. For information about training algorithms that interact with these environments, see [Algorithms](#4). For details about the training orchestration system, see [Training Orchestration](#3.1).

## Environment Configuration System

RL Games uses a registry-based system to manage different environment types and their creation. The central configuration system is implemented in `env_configurations.py` and provides a unified interface for creating environments across different backends.

```mermaid
graph TB
    ConfigRegistry["configurations dict<br/>[env_configurations.py:263-444]"]
    EnvFactory["Environment Factory Functions<br/>[env_configurations.py:47-254]"]
    BasePlayer["BasePlayer<br/>[player.py:16]"]
    VecEnvFactory["create_vec_env()<br/>[vecenv.py:270-272]"]
    
    ConfigRegistry --> EnvFactory
    ConfigRegistry --> VecEnvFactory
    EnvFactory --> BasePlayer
    VecEnvFactory --> BasePlayer
    
    ConfigRegistry --> AtariFactory["create_atari_gym_env()<br/>[env_configurations.py:96-103]"]
    ConfigRegistry --> GymFactory["create_default_gym_env()<br/>[env_configurations.py:47-61]"]
    ConfigRegistry --> SmacFactory["create_smac()<br/>[env_configurations.py:161-179]"]
    ConfigRegistry --> DMControlFactory["create_dm_control_env()<br/>[env_configurations.py:105-114]"]
```

The configuration system maps environment names to factory functions and vectorization types:

| Environment Key | Factory Function | Vectorization Type | Purpose |
|----------------|------------------|-------------------|---------|
| `envpool` | `create_envpool` | `ENVPOOL` | High-performance C++ environments |
| `cule` | `create_cule` | `CULE` | GPU-accelerated Atari |
| `brax` | `create_brax_env` | `BRAX` | JAX-based physics simulation |
| `atari_gym` | `create_atari_gym_env` | `RAY` | Standard Atari environments |
| `openai_gym` | `create_default_gym_env` | `RAY` | OpenAI Gym environments |
| `smac` | `create_smac` | `RAY` | StarCraft II multi-agent |

Sources: [rl_games/common/env_configurations.py:263-444](), [rl_games/common/env_configurations.py:446-472]()

## Vectorized Environment Backends

RL Games supports multiple vectorized environment backends for parallel execution. Each backend provides different performance characteristics and capabilities.

```mermaid
graph TB
    IVecEnv["IVecEnv Interface<br/>[ivecenv.py]"]
    
    RayVecEnv["RayVecEnv<br/>[vecenv.py:116-257]"]
    EnvpoolBackend["Envpool<br/>[envs/envpool.py:14-104]"]
    CuleBackend["CuleEnv<br/>[envs/cule.py:7-84]"]
    BraxBackend["BraxEnv<br/>[envs/brax.py]"]
    
    IVecEnv --> RayVecEnv
    IVecEnv --> EnvpoolBackend
    IVecEnv --> CuleBackend
    IVecEnv --> BraxBackend
    
    RayVecEnv --> RayWorker["RayWorker<br/>[vecenv.py:10-114]"]
    EnvpoolBackend --> EnvPoolCore["envpool library<br/>C++ backend"]
    CuleBackend --> TorchCule["torchcule.atari.Env<br/>GPU Atari backend"]
    BraxBackend --> BraxCore["JAX physics<br/>simulation"]
```

### Ray Vectorized Environments

The `RayVecEnv` class provides distributed environment execution using Ray:

- **Ray Workers**: Each environment runs in a separate Ray actor ([vecenv.py:10-114]())
- **Asynchronous Execution**: Environments step independently and results are collected ([vecenv.py:166-212]())
- **Observation Concatenation**: Results are automatically concatenated across environments ([vecenv.py:196-212]())

### High-Performance Backends

Specialized backends provide optimized execution:

- **EnvPool**: C++ implementation for Atari and MuJoCo with minimal Python overhead ([envs/envpool.py:14-104]())
- **Cule**: GPU-accelerated Atari environments using PyTorch tensors ([envs/cule.py:7-84]())
- **Brax**: JAX-based physics simulation with GPU acceleration

Sources: [rl_games/common/vecenv.py:116-286](), [rl_games/envs/envpool.py:1-104](), [rl_games/envs/cule.py:1-84]()

## Environment Wrappers and Preprocessing

RL Games provides extensive environment preprocessing through wrapper chains. These wrappers standardize observations, handle frame stacking, and apply common transformations.

```mermaid
graph LR
    RawEnv["Raw Environment"]
    
    AtariWrapper["make_atari_deepmind()<br/>[wrappers.py:751-753]"]
    FrameWrap["WarpFrame<br/>[wrappers.py:191-212]"]
    FrameStack["FrameStack<br/>[wrappers.py:214-261]"]
    ClipReward["ClipRewardEnv<br/>[wrappers.py:182-188]"]
    
    ProcessedEnv["Processed Environment"]
    
    RawEnv --> AtariWrapper
    AtariWrapper --> FrameWrap
    FrameWrap --> FrameStack  
    FrameStack --> ClipReward
    ClipReward --> ProcessedEnv
    
    BatchWrap["BatchedFrameStack<br/>[wrappers.py:264-304]"]
    BatchWithState["BatchedFrameStackWithStates<br/>[wrappers.py:306-364]"]
    
    RawEnv --> BatchWrap
    RawEnv --> BatchWithState
```

### Common Wrapper Types

| Wrapper Class | Purpose | Key Features |
|---------------|---------|--------------|
| `WarpFrame` | Image preprocessing | Resize to 84x84, grayscale conversion |
| `FrameStack` | Temporal context | Stack k recent frames |
| `ClipRewardEnv` | Reward normalization | Clip rewards to {-1, 0, 1} |
| `BatchedFrameStack` | Multi-agent stacking | Handle batched observations |
| `EpisodicLifeEnv` | Atari life handling | Treat life loss as episode end |

### Atari Preprocessing Pipeline

The standard Atari preprocessing chain ([wrappers.py:717-733]()):

1. **NoopResetEnv**: Random no-op actions at reset ([wrappers.py:32-59]())
2. **MaxAndSkipEnv**: Frame skipping with max pooling ([wrappers.py:142-179]())
3. **EpisodicLifeEnv**: Life-based episode termination ([wrappers.py:83-117]())
4. **FireResetEnv**: Handle environments requiring fire action ([wrappers.py:62-80]())
5. **WarpFrame**: Image resizing and grayscale conversion ([wrappers.py:191-212]())
6. **FrameStack**: Stack 4 consecutive frames ([wrappers.py:214-261]())

Sources: [rl_games/common/wrappers.py:717-753](), [rl_games/common/wrappers.py:32-261]()

## Player System for Environment Interaction

The `BasePlayer` class provides a unified interface for environment interaction during both training and inference. It handles observation preprocessing, action execution, and state management.

```mermaid
graph TB
    BasePlayer["BasePlayer<br/>[player.py:16-449]"]
    
    EnvCreation["Environment Creation<br/>[player.py:29-41]"]
    ObsProcessing["Observation Processing<br/>[player.py:167-230]"]
    ActionExecution["Action Execution<br/>[player.py:180-194]"]
    StateManagement["State Management<br/>[player.py:56-84]"]
    
    BasePlayer --> EnvCreation
    BasePlayer --> ObsProcessing  
    BasePlayer --> ActionExecution
    BasePlayer --> StateManagement
    
    EnvCreation --> VecEnvCreate["vecenv.create_vec_env()<br/>[player.py:33-34]"]
    EnvCreation --> RegularEnv["env_configurations<br/>[player.py:38-39]"]
    
    ObsProcessing --> CastObs["cast_obs()<br/>[player.py:219-230]"]
    ObsProcessing --> PreprocObs["_preproc_obs()<br/>[player.py:167-178]"]
    
    ActionExecution --> EnvStep["env_step()<br/>[player.py:180-194]"]
    ActionExecution --> EnvReset["env_reset()<br/>[player.py:237-239]"]
```

### Player Lifecycle

The player manages the complete environment interaction lifecycle:

1. **Initialization**: Environment creation and configuration ([player.py:18-101]())
2. **Episode Loop**: Repeated observation-action cycles ([player.py:273-425]())
3. **Observation Processing**: Convert observations to tensors ([player.py:196-230]())
4. **Action Preprocessing**: Scale and clip actions as needed ([player.py:232-235]())
5. **State Management**: Handle RNN states and episode boundaries ([player.py:267-271]())

### Evaluation and Checkpoint Monitoring

The player supports dynamic evaluation with checkpoint monitoring:

- **File Watching**: Monitor directory for new checkpoints ([player.py:86-101]())
- **Safe Loading**: Validate checkpoints before loading ([player.py:118-139]())
- **Continuous Evaluation**: Load new models during evaluation runs ([player.py:323-324]())

Sources: [rl_games/common/player.py:16-449](), [rl_games/algos_torch/players.py:1-242]()

## Supported Environment Types

RL Games supports a wide range of environment types through its modular configuration system. Each environment type has specific integration patterns and preprocessing requirements.

```mermaid
graph TB
    subgraph "Classical Control"
        CartPole["CartPole-v1<br/>[env_configurations.py:264-267]"]
        MountainCar["MountainCar-v0<br/>[env_configurations.py:276-279]"]
        Pendulum["Pendulum-v0<br/>[env_configurations.py:284-287]"]
    end
    
    subgraph "Atari Games"  
        AtariEnvPool["Atari + EnvPool<br/>[configs/atari/ppo_breakout_envpool.yaml]"]
        AtariCule["Atari + Cule<br/>[envs/cule.py:7-84]"]
        AtariGym["Atari + Gym<br/>[env_configurations.py:96-103]"]
    end
    
    subgraph "Continuous Control"
        MuJoCo["MuJoCo Environments<br/>[configs/mujoco/ant.yaml]"]
        DMControl["DM Control<br/>[env_configurations.py:105-114]"]
        BraxPhysics["Brax Physics<br/>[envs/brax.py]"]
    end
    
    subgraph "Multi-Agent"
        SMAC["StarCraft II SMAC<br/>[env_configurations.py:161-179]"]
        SMACv2["SMAC v2<br/>[env_configurations.py:181-194]"]
    end
```

### Environment-Specific Configurations

Different environment types require specific configuration parameters:

**Atari with EnvPool** ([configs/atari/ppo_breakout_envpool.yaml:72-76]()):
```yaml
env_config:
  env_name: Breakout-v5
  episodic_life: True
  has_lives: True
```

**MuJoCo Environments** ([configs/mujoco/ant.yaml:59-62]()):
```yaml
env_config:
  name: Ant-v3
  seed: 5
```

**Multi-Agent SMAC** ([env_configurations.py:161-179]()):
- Supports frame stacking for temporal information
- Handles central value functions for multi-agent training
- Provides both flattened and spatial observation formats

Sources: [rl_games/common/env_configurations.py:263-444](), [rl_games/configs/atari/ppo_breakout_envpool.yaml:1-82](), [rl_games/configs/mujoco/ant.yaml:1-64]()

---

