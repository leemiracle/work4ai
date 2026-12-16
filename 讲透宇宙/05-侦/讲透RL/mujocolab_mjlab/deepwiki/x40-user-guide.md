<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page User Guide · fetched 2026-12-07 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [notebooks/create_new_task.ipynb](notebooks/create_new_task.ipynb)
- [notebooks/demo.ipynb](notebooks/demo.ipynb)
- [src/mjlab/scripts/csv_to_npz.py](src/mjlab/scripts/csv_to_npz.py)
- [src/mjlab/scripts/demo.py](src/mjlab/scripts/demo.py)
- [src/mjlab/scripts/play.py](src/mjlab/scripts/play.py)
- [src/mjlab/scripts/train.py](src/mjlab/scripts/train.py)
- [src/mjlab/tasks/velocity/config/g1/env_cfgs.py](src/mjlab/tasks/velocity/config/g1/env_cfgs.py)
- [src/mjlab/tasks/velocity/config/go1/env_cfgs.py](src/mjlab/tasks/velocity/config/go1/env_cfgs.py)
- [src/mjlab/tasks/velocity/mdp/observations.py](src/mjlab/tasks/velocity/mdp/observations.py)
- [src/mjlab/tasks/velocity/mdp/rewards.py](src/mjlab/tasks/velocity/mdp/rewards.py)
- [src/mjlab/tasks/velocity/velocity_env_cfg.py](src/mjlab/tasks/velocity/velocity_env_cfg.py)
- [src/mjlab/utils/os.py](src/mjlab/utils/os.py)
- [tests/test_notebooks.py](tests/test_notebooks.py)

</details>



This page provides practical guidance for common mjlab workflows, from training policies to evaluating and deploying them. It covers command-line interface usage, configuration patterns, and typical development cycles.

For installation instructions, see [Installation](#2.1). For detailed architecture and design patterns, see [Core Architecture](#3). For specific workflow deep-dives, refer to the child pages of this section.

---

## Overview of mjlab Workflows

mjlab supports end-to-end RL workflows for robotics research. The primary workflows are:

| Workflow | Entry Point | Output | Description |
|----------|-------------|--------|-------------|
| **Training** | `uv run train <task-id>` | Checkpoint, W&B logs | Train a policy on a registered task |
| **Evaluation** | `uv run play <task-id>` | Visual playback | Evaluate policy with interactive viewer |
| **Demo** | `uv run demo` | Visual playback | Run pre-trained example (G1 tracking) |
| **Artifact Prep**| `uv run csv_to_npz` | `.npz` motion file | Convert CSV motion data for tracking tasks |

These workflows operate on **tasks**, which are registered configurations that define an RL problem. Tasks map to environment configurations (`ManagerBasedRlEnvCfg`), RL algorithm configurations (`RslRlBaseRunnerCfg`), and optional custom runner classes.

Sources: [src/mjlab/scripts/train.py:25-46](), [src/mjlab/scripts/play.py:59-65](), [src/mjlab/scripts/csv_to_npz.py:183-214]()

---

## Task-Based Execution Model

```mermaid
graph TB
    subgraph "Task Registry System"
        TASK_ID["Task ID<br/>(e.g., Mjlab-Velocity-Flat-Unitree-G1)"]
        REGISTRY["Task Registry Functions<br/>load_env_cfg()<br/>load_rl_cfg()<br/>load_runner_cls()"]
    end
    
    subgraph "Configuration Layer"
        ENV_CFG["ManagerBasedRlEnvCfg<br/>observations, actions,<br/>rewards, events"]
        RL_CFG["RslRlBaseRunnerCfg<br/>algorithm params,<br/>experiment name"]
        RUNNER_CLS["Runner Class<br/>(default: MjlabOnPolicyRunner)"]
    end
    
    subgraph "Execution Layer"
        TRAIN_CMD["uv run train <task-id>"]
        PLAY_CMD["uv run play <task-id>"]
        TRAIN_CONFIG["TrainConfig<br/>env, agent,<br/>gpu_ids, video"]
        PLAY_CONFIG["PlayConfig<br/>checkpoint loading,<br/>viewer selection"]
    end
    
    subgraph "Runtime"
        ENV["ManagerBasedRlEnv<br/>Scene + Managers"]
        RUNNER["MjlabOnPolicyRunner<br/>rollout + update"]
        VIEWER["BaseViewer<br/>NativeMujocoViewer or<br/>ViserPlayViewer"]
    end
    
    TASK_ID --> REGISTRY
    REGISTRY --> ENV_CFG
    REGISTRY --> RL_CFG
    REGISTRY --> RUNNER_CLS
    
    TRAIN_CMD --> TRAIN_CONFIG
    PLAY_CMD --> PLAY_CONFIG
    
    TRAIN_CONFIG --> ENV_CFG
    TRAIN_CONFIG --> RL_CFG
    PLAY_CONFIG --> ENV_CFG
    
    ENV_CFG --> ENV
    RL_CFG --> RUNNER
    RUNNER_CLS --> RUNNER
    ENV --> RUNNER
    ENV --> VIEWER
    
    RUNNER --> CHECKPOINT["Checkpoint<br/>(model_XXXX.pt)"]
    CHECKPOINT --> PLAY_CMD
```

**Task ID Resolution Flow:** Users invoke commands with a task ID. Registry functions [src/mjlab/tasks/registry.py:16-17]() resolve the ID to configuration objects. These configs are instantiated into runtime objects like `ManagerBasedRlEnv` [src/mjlab/envs/manager_based_rl_env.py:13]() and `MjlabOnPolicyRunner` [src/mjlab/rl/runner.py:11](). Training produces checkpoints that can be loaded during evaluation using `get_wandb_checkpoint_path` [src/mjlab/utils/os.py:63-104]().

Sources: [src/mjlab/scripts/train.py:13-22](), [src/mjlab/scripts/play.py:14-24](), [src/mjlab/utils/os.py:63-104](), [src/mjlab/rl/runner.py:11-15]()

---

## Command-Line Interface Patterns

### Training Command Structure

```bash
uv run train <task-id> [task overrides] [training flags]
```

**Task ID:** Required first positional argument. Must match a registered task.

**Task Overrides:** Configuration parameters passed via CLI. mjlab uses `tyro` for configuration, which allows dotted path syntax:

```bash
# Override environment parameters
uv run train Mjlab-Velocity-Flat-Unitree-G1 --env.scene.num-envs 4096

# Override agent/RL parameters
uv run train Mjlab-Velocity-Flat-Unitree-G1 --agent.max_iterations 5000
```

**Training Flags:** Control training execution behavior:

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--gpu-ids` | `list[int] \| "all" \| None` | `[0]` | GPU device indices for multi-GPU training [src/mjlab/scripts/train.py:40]() |
| `--video` | `bool` | `False` | Record rollout videos to disk [src/mjlab/scripts/train.py:30]() |
| `--enable-nan-guard` | `bool` | `False` | Enable NaN detection and logging [src/mjlab/scripts/train.py:33]() |
| `--registry-name` | `str \| None` | `None` | W&B motion artifact for tracking tasks [src/mjlab/scripts/train.py:29]() |

Sources: [src/mjlab/scripts/train.py:26-40]()

### Evaluation Command Structure

```bash
uv run play <task-id> [evaluation flags]
```

**Evaluation Flags:**

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--wandb-run-path` | `str \| None` | `None` | Load checkpoint from W&B run [src/mjlab/scripts/play.py:37]() |
| `--checkpoint-file` | `str \| None` | `None` | Local checkpoint path [src/mjlab/scripts/play.py:40]() |
| `--viewer` | `"native" \| "viser"` | `"auto"` | Viewer backend selection [src/mjlab/scripts/play.py:49]() |
| `--agent` | `"zero" \| "random" \| "trained"` | `"trained"` | Use dummy agent instead of policy [src/mjlab/scripts/play.py:35]() |

Dummy agents (`--agent zero` or `--agent random`) are useful for sanity-checking MDP definitions before training [src/mjlab/scripts/play.py:184-210]().

Sources: [src/mjlab/scripts/play.py:34-52](), [src/mjlab/scripts/play.py:184-210]()

---

## Configuration System Architecture

```mermaid
graph TB
    subgraph "User-Facing CLI"
        CLI["uv run train Mjlab-Task-Id<br/>--env.scene.num-envs 4096<br/>--agent.max_iterations 1000"]
    end
    
    subgraph "Configuration Loading"
        TYRO["tyro.cli()<br/>Parse CLI args"]
        TASK_LOAD["TrainConfig.from_task(task_id)"]
        LOAD_ENV["load_env_cfg(task_id)"]
        LOAD_RL["load_rl_cfg(task_id)"]
    end
    
    subgraph "Configuration Objects"
        TRAIN_CFG["TrainConfig<br/>@dataclass(frozen=True)"]
        ENV_CFG["ManagerBasedRlEnvCfg"]
        RL_CFG["RslRlBaseRunnerCfg"]
    end
    
    subgraph "Runtime Instantiation"
        ENV_INIT["ManagerBasedRlEnv(cfg=env_cfg)"]
        WRAPPER["RslRlVecEnvWrapper(env)"]
        RUNNER_INIT["MjlabOnPolicyRunner(env, agent_cfg)"]
    end
    
    CLI --> TYRO
    TYRO --> TASK_LOAD
    TASK_LOAD --> LOAD_ENV
    TASK_LOAD --> LOAD_RL
    
    LOAD_ENV --> ENV_CFG
    LOAD_RL --> RL_CFG
    
    ENV_CFG --> TRAIN_CFG
    RL_CFG --> TRAIN_CFG
    
    TRAIN_CFG --> ENV_INIT
    ENV_INIT --> WRAPPER
    WRAPPER --> RUNNER_INIT
    RUNNER_INIT --> LEARN["runner.learn()"]
```

**Configuration Flow:** CLI arguments are parsed by `tyro`, which loads default configurations from the task registry and applies user overrides [src/mjlab/scripts/train.py:42-46](). The frozen `TrainConfig` dataclass ensures immutability. Runtime objects are instantiated from these configs, maintaining separation between configuration and execution [src/mjlab/scripts/train.py:110-167]().

Sources: [src/mjlab/scripts/train.py:26-46](), [src/mjlab/scripts/train.py:150-167]()

---

## GPU Selection and Device Management

mjlab's GPU selection system maps user-specified indices to physical devices via the `select_gpus()` utility [src/mjlab/utils/gpu.py:18]():

```mermaid
graph LR
    subgraph "User Input"
        USER_FLAGS["--gpu-ids [0, 1]"]
    end
    
    subgraph "Environment Reading"
        READ_ENV["Read CUDA_VISIBLE_DEVICES"]
    end
    
    subgraph "Selection Logic"
        SELECT["select_gpus(gpu_ids)"]
        MAP["Map indices to physical IDs"]
    end
    
    subgraph "Environment Setting"
        SET_CUDA["Set CUDA_VISIBLE_DEVICES"]
        SET_EGL["Set MUJOCO_EGL_DEVICE_ID<br/>(per worker)"]
    end
    
    USER_FLAGS --> READ_ENV
    READ_ENV --> SELECT
    SELECT --> MAP
    MAP --> SET_CUDA
    SET_CUDA --> SET_EGL
```

**GPU Selection Behavior:**
- **Distributed Training:** Scale to multiple GPUs using `--gpu-ids` [src/mjlab/scripts/train.py:40]().
- **EGL Device ID:** The script automatically sets `MUJOCO_EGL_DEVICE_ID` to match the local rank for efficient rendering [src/mjlab/scripts/train.py:59]().
- **CPU Mode:** If `CUDA_VISIBLE_DEVICES` is empty, the system defaults to CPU [src/mjlab/scripts/train.py:51-54]().

Sources: [src/mjlab/scripts/train.py:50-63](), [src/mjlab/utils/gpu.py:18]()

---

## Workflow Execution Modes

```mermaid
graph TB
    subgraph "Process Spawning"
        GPU_COUNT{GPU Count?}
        DIRECT["Direct Execution<br/>(Single GPU/CPU)"]
        MULTI["torchrunx.Launcher<br/>(Multi-GPU)"]
    end
    
    subgraph "Worker Logic"
        W0["Rank 0 Worker<br/>I/O + Training"]
        WN["Rank N Worker<br/>Training only"]
    end
    
    subgraph "Training Loop"
        ENV["ManagerBasedRlEnv"]
        WRAP["RslRlVecEnvWrapper"]
        RUNNER["MjlabOnPolicyRunner"]
    end
    
    GPU_COUNT -->|1| DIRECT
    GPU_COUNT -->|>1| MULTI
    DIRECT --> W0
    MULTI --> W0 & WN
    W0 & WN --> ENV --> WRAP --> RUNNER
```

**Single vs Multi-GPU Execution:**
- **Multi-GPU:** Uses `torchrunx` to spawn processes [src/mjlab/scripts/train.py:214-219](). Each worker sets its own seed based on `RANK` to ensure exploration diversity [src/mjlab/scripts/train.py:62]().
- **I/O Handling:** Only Rank 0 writes config files [src/mjlab/scripts/train.py:163-165]() and records videos [src/mjlab/scripts/train.py:138-145]() to avoid race conditions.

Sources: [src/mjlab/scripts/train.py:49-170](), [src/mjlab/scripts/train.py:214-219]()

---

## Typical Development Cycle

```mermaid
graph TB
    START["Define Robot XML"]
    CONFIG["Configure Task MDP<br/>(obs, rewards, events)"]
    REGISTER["Register Task"]
    SANITY["Sanity Check<br/>(play --agent random)"]
    TRAIN["Train Policy"]
    PLAY["Visual Playback<br/>(play script)"]
    
    START --> CONFIG --> REGISTER --> SANITY --> TRAIN --> PLAY
```

**Key Development Steps:**
1. **Robot Definition:** Create MuJoCo XML and robot configuration [notebooks/create_new_task.ipynb:151-188]().
2. **Task Configuration:** Define rewards and observations in `ManagerBasedRlEnvCfg` [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-148]().
3. **Sanity Check:** Use `play --agent random` to ensure physics and observations are valid before training [src/mjlab/scripts/play.py:35]().
4. **Motion Preparation:** For tracking tasks, use `csv_to_npz.py` to process reference data [src/mjlab/scripts/csv_to_npz.py:23-43]().

Sources: [notebooks/create_new_task.ipynb:19-28](), [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-201](), [src/mjlab/scripts/csv_to_npz.py:23-43]()

---

## Next Steps

This page provides an overview of mjlab's practical workflows. For detailed guides on specific topics, see:

- **[Training Workflows](#4.1)** — Detailed training script usage and W&B monitoring.
- **[Distributed Training](#4.2)** — Scaling to multi-GPU clusters.
- **[Creating Custom Tasks](#4.3)** — Tutorial on defining new robots and MDPs using the CartPole example.
- **[Motion Tracking Tasks](#4.4)** — Training humanoid imitation policies and using `csv_to_npz`.
- **[Manipulation Tasks](#4.5)** — Gripper control and camera observations for the YAM robot.
- **[Evaluation and Playback](#4.6)** — Using the interactive viewer and loading checkpoints from W&B.
- **[Working with Terrains](#4.7)** — Procedural terrain generation and curriculum.
- **[Domain Randomization](#4.8)** — Randomizing physics and actuators using `randomize_field`.
- **[Troubleshooting](#4.9)** — Solving common runtime issues like NaNs or CUDA graph errors.

Sources: [src/mjlab/scripts/train.py:1-48](), [src/mjlab/scripts/play.py:1-58](), [notebooks/create_new_task.ipynb:19-28]()

---

