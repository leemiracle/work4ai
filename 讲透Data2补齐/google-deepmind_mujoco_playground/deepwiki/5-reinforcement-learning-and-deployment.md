<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_playground · page 5 Reinforcement Learning and Deployment · fetched 2026-11-22 -->

# Reinforcement Learning and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/_src/rl/env_registry.py](mujoco_playground/_src/rl/env_registry.py)
- [mujoco_playground/docs/agentic.rst](mujoco_playground/docs/agentic.rst)
- [mujoco_playground/docs/rl_training.rst](mujoco_playground/docs/rl_training.rst)
- [mujoco_playground/docs/sysid.rst](mujoco_playground/docs/sysid.rst)
- [mujoco_playground/docs/teleop.rst](mujoco_playground/docs/teleop.rst)
- [mujoco_playground/rl/rsl_rl/play.py](mujoco_playground/rl/rsl_rl/play.py)
- [mujoco_playground/rl/rsl_rl/train.py](mujoco_playground/rl/rsl_rl/train.py)
- [mujoco_playground/tasks/agentic/tabletop_v0/run.py](mujoco_playground/tasks/agentic/tabletop_v0/run.py)
- [profiling/README.md](profiling/README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the PyTorch and RSL-RL based reinforcement learning stack in MuJoCo Playground. It covers environment registration, configuration management, training execution via RSL-RL, and sim-to-real deployment pipelines. 

For deep technical details, refer to the child pages covering specific training scripts, environment wrappers, hyperparameter configurations, and hardware deployment workflows.

```mermaid
graph TB
    subgraph "Natural Language Space"
        RLTrain["RSL-RL Training"]
        EnvReg["Environment Registry"]
        ConfigSys["Configuration System"]
        SimReal["Sim-to-Real Deployment"]
    end

    subgraph "Code Entity Space"
        TrainPy["mujoco_playground.rl.rsl_rl.train"]
        PlayPy["mujoco_playground.rl.rsl_rl.play"]
        EnvRegPy["mujoco_playground._src.rl.env_registry.py"]
        EnvConfigPy["mujoco_playground._src.rl.rsl_rl.env_rl_config"]
        AgenticRunPy["mujoco_playground.tasks.agentic.tabletop_v0.run"]
    end

    RLTrain --> TrainPy
    RLTrain --> PlayPy
    EnvReg --> EnvRegPy
    ConfigSys --> EnvConfigPy
    SimReal --> AgenticRunPy
```
Sources: [mujoco_playground/_src/rl/env_registry.py:15-32](), [mujoco_playground/rl/rsl_rl/train.py:15-18](), [mujoco_playground/rl/rsl_rl/play.py:15-16](), [mujoco_playground/tasks/agentic/tabletop_v0/run.py:15-18]()

---

## 5.1 RSL-RL Training and Playback

The RSL-RL training pipeline leverages parallel GPU simulation environments wrapped via `mujoco_playground.rl.rsl_rl.vecenv_wrapper` [mujoco_playground/rl/rsl_rl/play.py:139-143]() to train PPO policies using `rsl_rl` [mujoco_playground/rl/rsl_rl/train.py:30-31](). Training sessions can be executed on single GPUs or scaled across multiple devices using `torchrun`, while logging training metrics to TensorBoard [mujoco_playground/docs/rl_training.rst:61-73](). Checkpoints can be interactively evaluated using `mujoco_playground.rl.rsl_rl.play` inside the MuJoCo Studio policy viewer plugin [mujoco_playground/docs/rl_training.rst:36-37]().

For details, see [RSL-RL Training and Playback](#5.1).

Sources: [mujoco_playground/docs/rl_training.rst:33-108](), [mujoco_playground/rl/rsl_rl/train.py:15-43](), [mujoco_playground/rl/rsl_rl/play.py:15-36]()

---

## 5.2 Environment Registry and Wrappers

Named RL environments are centralized in `mujoco_playground._src.rl.env_registry` [mujoco_playground/_src/rl/env_registry.py:15-32](), which maps environment identifiers (such as `SO101PickCube` or `G1WholeBodyTracking`) to their respective configuration functions and runner settings [mujoco_playground/_src/rl/env_registry.py:94-133](). The environment wrapper stack handles device layer abstractions, reward scaling, tensor conversions, and single-environment interfacing [mujoco_playground/rl/rsl_rl/play.py:139-143]().

For details, see [Environment Registry and Wrappers](#5.2).

Sources: [mujoco_playground/_src/rl/env_registry.py:34-91]()

---

## 5.3 Training Configuration System

Training parameters and environment configurations are managed via structured dataclasses in `env_rl_config` and `rsl_config`. These configurations define PPO hyperparameters, network architectures, and environment-specific kwargs. Users can modify parameters dynamically at runtime by passing JSON strings via `--overrides` or `--env_overrides` command-line flags [mujoco_playground/docs/rl_training.rst:51-60]().

For details, see [Training Configuration System](#5.3).

Sources: [mujoco_playground/docs/rl_training.rst:40-64](), [mujoco_playground/rl/rsl_rl/train.py:49-53]()

---

## 5.4 Sim-to-Real Deployment

Sim-to-real workflows bridge simulation-trained policies and physical robotic hardware (such as the SO-101 arm or I2RT YAM) [mujoco_playground/docs/agentic.rst:4-5](). Execution scripts like `mujoco_playground.tasks.agentic.tabletop_v0.run` support switching execution targets via `--mode=sim` or `--mode=real`, incorporating safety routines, vision observation adapters, and hardware controllers [mujoco_playground/docs/agentic.rst:4-5]().

```mermaid
graph LR
    subgraph "Execution Target"
        Sim["Simulation<br/>--mode=sim"]
        Real["Hardware<br/>--mode=real"]
    end

    subgraph "Code Entity Space"
        CreateSim["agentic_env.create_sim_env()"]
        CreateReal["agentic_env.create_real_env()"]
        ViewerSync["Viewer.sync()"]
    end

    Sim --> CreateSim
    Real --> CreateReal
    CreateSim --> ViewerSync
    CreateReal --> ViewerSync
```
Sources: [mujoco_playground/tasks/agentic/tabletop_v0/run.py:178-188](), [mujoco_playground/tasks/agentic/tabletop_v0/run.py:142-151]()

For details, see [Sim-to-Real Deployment](#5.4).

Sources: [mujoco_playground/docs/agentic.rst:4-5](), [mujoco_playground/tasks/agentic/tabletop_v0/run.py:15-29]()

---

