<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacLab · page 7 Reinforcement Learning · fetched 2026-11-13 -->

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/isaaclab_rl/docs/CHANGELOG.rst](source/isaaclab_rl/docs/CHANGELOG.rst)
- [source/isaaclab_rl/pyproject.toml](source/isaaclab_rl/pyproject.toml)

</details>



This page provides a high-level overview of Isaac Lab's reinforcement learning (RL) capabilities and workflows. It outlines the integration of multiple RL frameworks, the training and evaluation processes, checkpoint handling, policy export, and advanced RL features. Each area is linked to detailed child pages that describe the components and APIs in depth.

Isaac Lab enables robotics RL research by combining GPU-accelerated simulation environments with a unified interface for diverse RL backends, allowing flexible training workflows and deployment pipelines.

---

## Overview of RL Support

Isaac Lab offers multi-framework reinforcement learning support with a consistent environment interface and modular wrappers that enable seamless integration with popular RL frameworks:

- **Isaac Lab Environments** implement the standard `gymnasium.Env` interface to provide compatibility [source/isaaclab_rl/pyproject.toml:10-24]().
- **Framework Wrappers** adapt Isaac Lab environments to framework-specific APIs and vectorized environment abstractions [source/isaaclab_rl/pyproject.toml:10-24]().
- **Training and Evaluation Scripts** unify experiment setup, execution, and resource management [source/isaaclab_rl/docs/CHANGELOG.rst:1-30]().
- **Checkpoint and Export Systems** enable persistent training sessions and deployment readiness [source/isaaclab_rl/docs/CHANGELOG.rst:1-30]().
- **Advanced Features** support complex training scenarios such as multi-GPU/node scalability, distributed tuning, and reproducibility [source/isaaclab_rl/docs/CHANGELOG.rst:1-30]().

Supported RL libraries:

| Framework         | Description                                        | Wrapper/Package                 |
|-------------------|--------------------------------------------------|--------------------------------|
| **RSL-RL**         | On-policy RL library optimized for legged robots | `isaaclab_rl.rsl_rl.RslRlVecEnvWrapper` [source/isaaclab_rl/pyproject.toml:10-24]() |
| **skrl**           | Modular RL library with PyTorch, JAX, and Warp backends | `isaaclab_rl.skrl.SkrlVecEnvWrapper` [source/isaaclab_rl/docs/CHANGELOG.rst:1-15]() |
| **RL-Games**       | Multi-GPU RL framework                            | `isaaclab_rl.rl_games.RlGamesVecEnvWrapper` [source/isaaclab_rl/pyproject.toml:10-24]() |
| **Stable-Baselines3** | Widely used RL algorithms                       | `isaaclab_rl.sb3.Sb3VecEnvWrapper` [source/isaaclab_rl/pyproject.toml:10-24]() |

### RL Workflow Pipeline (High-Level)

Diagram: RL Workflow Pipeline
```mermaid
graph TB
  MBEnv["ManagerBasedRLEnvCfg or DirectRLEnvCfg"]
  GymReg["gym.register(task)"]
  EnvCreate["gym.make(task) → env"]
  
  Wrapper["Framework Wrapper"]
  
  Train["Train Entrypoint (train.py)"]
  Agent["RL Agent (Runner, Trainer)"]
  Checkpoint["Checkpoint Save/Load"]
  
  Play["Evaluation & Playing (play.py)"]
  Export["Policy Export (JIT, ONNX)"]
  Deploy["Deployment (LEAPP)"]

  MBEnv --> GymReg --> EnvCreate --> Wrapper --> Train --> Agent --> Checkpoint
  Checkpoint --> Play
  Checkpoint --> Export --> Deploy
```

This pipeline illustrates the sequential flow from environment definition, framework adaptation, training, checkpointing, evaluation, and deployment.

Sources: [source/isaaclab_rl/pyproject.toml:10-24](), [source/isaaclab_rl/docs/CHANGELOG.rst:1-30]()

---

## RL Framework Integration

Isaac Lab’s `isaaclab_rl` extension integrates with multiple RL backends, using specialized wrapper classes and config structures to adapt Isaac Lab environments to each framework’s API style. Recent updates add support for alternative runners such as skrl's Warp implementation [source/isaaclab_rl/docs/CHANGELOG.rst:1-15]().

| RL Framework    | Wrapper Class           | Configuration & Utility Modules          |
|-----------------|------------------------|-----------------------------------------|
| **RSL-RL**      | `RslRlVecEnvWrapper`    | RSL-RL runner configs and env wrappers  |
| **skrl**        | `SkrlVecEnvWrapper`     | Supports torch, jax, and warp backends [source/isaaclab_rl/docs/CHANGELOG.rst:1-15]() |
| **RL-Games**    | `RlGamesVecEnvWrapper`  | Multi-GPU, PBT and custom env support    |
| **Stable-Baselines3** | `Sb3VecEnvWrapper` | Easy-to-use standard RL algorithms      |

### Natural Language to Code Mapping Diagram: RL Frameworks to Wrappers

Diagram: RL Frameworks to Code Wrappers
```mermaid
graph TB
  subgraph IsaacLabEnvs
    MBEnv["ManagerBasedRLEnvCfg or DirectRLEnvCfg"]
    DREnv["DirectRLEnvCfg"]
    MAEnv["DirectMARLEnvCfg"]
  end

  subgraph RLI["isaaclab_rl"] Framework Adapter Modules
    SkrlWrap["SkrlVecEnvWrapper (skrl)"]
    RslWrap["RslRlVecEnvWrapper (rsl_rl)"]
    RlgWrap["RlGamesVecEnvWrapper (rl_games)"]
    Sb3Wrap["Sb3VecEnvWrapper (sb3)"]
  end

  subgraph RLFrameworks "External RL Libraries"
    Skrl["skrl (torch/jax/warp)"]
    RslRl["rsl_rl_lib"]
    RlGames["rl_games"]
    Sb3["stable-baselines3"]
  end

  MBEnv --> SkrlWrap --> Skrl
  DREnv --> RslWrap --> RslRl
  MAEnv --> RlgWrap --> RlGames
  
  MBEnv --> Sb3Wrap --> Sb3
```

This illustrates how Isaac Lab environments connect through wrappers to RL backends. For details, see [RL Framework Integration and Wrappers](#7.1).

Sources: [source/isaaclab_rl/pyproject.toml:10-24](), [source/isaaclab_rl/docs/CHANGELOG.rst:1-15]()

---

## Training Workflows

Training is driven by unified entrypoint scripts (`train.py`) per framework:

- The scripts parse command-line arguments, including environment and agent configs.
- Simulation is launched via the Isaac Lab simulation launch API.
- The RL environment is created using `gym.make()` with Hydra configurations.
- The environment is wrapped by the framework-specific vector environment wrapper.
- The training agent (runner/trainer) is instantiated and invoked to start learning.
- Checkpoints and logs are saved centrally.

### Common Training Flow Sequence Diagram

Diagram: Common Training Flow Sequence
```mermaid
sequenceDiagram
    participant CLI as CLI Entrypoint (train.py)
    participant Sim as IsaacLab Simulation (launch_simulation)
    participant Gym as Gymnasium (gym.make)
    participant Wrap as Framework Wrapper
    participant Agent as RL Agent (Runner/Trainer)

    CLI->>Sim: launch_simulation(env_cfg)
    Sim-->>CLI: simulation context ready
    CLI->>Gym: gym.make(task_id, config)
    Gym-->>CLI: env instance
    CLI->>Wrap: wrap(env)
    Wrap-->>CLI: wrapped_env
    CLI->>Agent: instantiate agent(wrapped_env, agent_cfg)
    Agent->>Agent: train()
    Agent->>Checkpoint: save periodic checkpoints
```

### Multi-GPU and Distributed Training

Several frameworks support distributed training:
- RSL-RL supports distributed execution by adjusting device and random seeds by rank.
- RL-Games supports multi-GPU with configuration fields.
- skrl supports both PyTorch and JAX/Warp backends with distributed rank seed increments [source/isaaclab_rl/docs/CHANGELOG.rst:1-15]().

For details, see [Training Workflows](#7.2).

Sources: [source/isaaclab_rl/pyproject.toml:10-24](), [source/isaaclab_rl/docs/CHANGELOG.rst:1-30]()

---

## Evaluation and Policy Playing

Isaac Lab uses `play.py` scripts to load trained agent checkpoints and run inference in simulation:

- Load environment and agent configurations matching the training setup.
- Apply environment overrides and video recording options.
- Create the environment instance with vector env wrappers.
- Load the trained model weights, utilizing robust checkpoint selectors (such as handling latest or periodic checkpoints) [source/isaaclab_rl/docs/CHANGELOG.rst:20-30]().
- Run the simulation and agent policy loop, optionally supporting recurrent policies and multi-agent evaluation.
- Export trained policies to JIT/ONNX for deployment.

### Evaluation Flow: Playback Script Overview

Diagram: Evaluation Playback Flow
```mermaid
sequenceDiagram
    participant CLI as CLI Entrypoint (play.py)
    participant Sim as IsaacLab Simulation (launch_simulation)
    participant Env as Gym Env with Wrapper
    participant Agent as RL Agent Loader

    CLI->>Sim: launch_simulation(env_cfg)
    Sim-->>CLI: simulation ready
    CLI->>Env: create and wrap environment
    CLI->>Agent: load checkpoint
    loop Play Loop
        Agent->>Env: infer policy action
        Env-->>Agent: observation
    end
```

Multiple frameworks implement this approach with framework-specific policies and checkpoint formats.

For details, see [Evaluation and Policy Playing](#7.3).

Sources: [source/isaaclab_rl/docs/CHANGELOG.rst:20-30]()

---

## Checkpoint Management

Isaac Lab provides a robust checkpointing system essential for long-running RL training:

- Checkpoints are saved during training in timestamped experiment directories inside experiment logs.
- A run manifest stores metadata for tracking runs.
- Checkpoint selection supports special selectors like `"latest"`, `"best"`, or specific metric thresholds [source/isaaclab_rl/docs/CHANGELOG.rst:20-30]().
- Published pretrained checkpoints may be resolved from cloud storage or Nucleus repositories.
- Checkpoint utilities and manifest handling are shared across scripts to unify checkpoint access.

For details, see [Checkpoint Management](#7.4).

Sources: [source/isaaclab_rl/docs/CHANGELOG.rst:20-30]()

---

## Policy Export and Deployment (LEAPP)

Isaac Lab includes a streamlined pipeline for exporting and deploying trained RL policies:

- Export policies to JIT and ONNX formats directly from runner or policy classes [source/isaaclab_rl/docs/CHANGELOG.rst:120-140]().
- Annotation and proxy classes simplify integration into deployed environments.
- Deployment workflows use the LEAPP system to package and run policies on robots or simulators.
- Supported deployment tasks include gear assembly, reach manipulation, and navigation demos.

For details, see [Policy Export and Deployment (LEAPP)](#7.5).

Sources: [source/isaaclab_rl/docs/CHANGELOG.rst:120-140]()

---

## Advanced RL Features

Isaac Lab extends standard RL workflows with advanced robotics-centric features:

- **Multi-GPU and Multi-Node Training** enabling scale-out of RL experiments.
- **Ray-Based Distributed Hyperparameter Tuning** for efficient search over training parameters.
- **RLinf Visual Language Agent (VLA) Post-Training** and alternative backend runners (such as skrl Warp) for leveraging modern hardware acceleration [source/isaaclab_rl/docs/CHANGELOG.rst:1-15]().
- **Reproducibility and Determinism** features controlling backend and simulation seeds for reliable experiment replication.

For details, see [Advanced RL Features](#7.6).

Sources: [source/isaaclab_rl/docs/CHANGELOG.rst:1-15]()

---

## Child Pages

This page serves as a parent overview and links to the following detailed child pages covering each major topic:

- [RL Framework Integration and Wrappers](#7.1) — Vecenv wrappers for RSL-RL, skrl, RL-Games, SB3, TorchRL and RLinf; RSL-RL config classes; optional dependency handling.
- [Training Workflows](#7.2) — Unified train entrypoints, per-backend train modules, agent configuration, device/physics selection, debugging tools.
- [Evaluation and Policy Playing](#7.3) — Play entrypoints, zero/random agents, video recording, multi-agent RL (MARL) modes, backend-specific nuances.
- [Checkpoint Management](#7.4) — Pretrained checkpoint publishing and caching, checkpoint manifest management, `train_and_publish_checkpoints.py` utility.
- [Policy Export and Deployment (LEAPP)](#7.5) — LEAPP policy export annotation, proxy usage, deployment environment setup, backend-specific JIT/ONNX export, real-world robot demo integration.
- [Advanced RL Features](#7.6) — Multi-GPU and multi-node training, Ray distributed tuning, RLinf VLA methods, best practice for reproducibility and determinism.

---

This high-level overview introduces Isaac Lab’s RL system and its cohesive integration across multiple libraries and workflows. Dive into the child pages for detailed usage and API documentation.

---

