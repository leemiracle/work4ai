<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Training Workflows · fetched 2026-12-07 -->

# Training Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/training/motion_imitation.rst](docs/source/training/motion_imitation.rst)
- [docs/source/training/rsl_rl.rst](docs/source/training/rsl_rl.rst)
- [src/mjlab/rl/config.py](src/mjlab/rl/config.py)
- [src/mjlab/rl/runner.py](src/mjlab/rl/runner.py)
- [src/mjlab/rl/spatial_softmax.py](src/mjlab/rl/spatial_softmax.py)
- [src/mjlab/scripts/csv_to_npz.py](src/mjlab/scripts/csv_to_npz.py)
- [src/mjlab/scripts/demo.py](src/mjlab/scripts/demo.py)
- [src/mjlab/scripts/play.py](src/mjlab/scripts/play.py)
- [src/mjlab/scripts/train.py](src/mjlab/scripts/train.py)
- [src/mjlab/tasks/tracking/config/g1/rl_cfg.py](src/mjlab/tasks/tracking/config/g1/rl_cfg.py)
- [src/mjlab/tasks/tracking/rl/runner.py](src/mjlab/tasks/tracking/rl/runner.py)
- [src/mjlab/tasks/velocity/config/g1/rl_cfg.py](src/mjlab/tasks/velocity/config/g1/rl_cfg.py)
- [src/mjlab/tasks/velocity/config/go1/rl_cfg.py](src/mjlab/tasks/velocity/config/go1/rl_cfg.py)
- [src/mjlab/tasks/velocity/rl/runner.py](src/mjlab/tasks/velocity/rl/runner.py)
- [src/mjlab/utils/os.py](src/mjlab/utils/os.py)
- [tests/test_runner.py](tests/test_runner.py)

</details>



This page describes how to train reinforcement learning policies using mjlab's training infrastructure. It covers the training command syntax, configuration options, the training loop architecture, and monitoring capabilities.

For information about defining custom tasks before training, see [Creating Custom Tasks](). For motion-specific training workflows, see [Motion Tracking Tasks](). For evaluation and visualization of trained policies, see [Evaluation and Playback]().

## Overview

Training in mjlab uses the `train` script to execute PPO (Proximal Policy Optimization) via the `rsl-rl` library. The workflow consists of:

1.  **Task Selection**: Choose a registered environment by its `task_id`.
2.  **Configuration**: Override default hyperparameters via CLI flags.
3.  **Execution**: Run massively parallel simulation with GPU acceleration.
4.  **Monitoring**: Track metrics and checkpoints via Weights & Biases (W&B).
5.  **Checkpointing**: Save policy networks and environment states at regular intervals.

### Training System Architecture
The following diagram bridges the high-level concepts to the specific classes and files responsible for the training lifecycle.

```mermaid
graph LR
    CLI["CLI: uv run train"] --> TaskReg["Task Registry<br/>(mjlab.tasks.registry)"]
    TaskReg --> EnvCfg["ManagerBasedRlEnvCfg<br/>(mjlab.envs.ManagerBasedRlEnvCfg)"]
    TaskReg --> AgentCfg["RslRlOnPolicyRunnerCfg<br/>(mjlab.rl.config)"]
    EnvCfg --> Env["ManagerBasedRlEnv<br/>(mjlab.envs.ManagerBasedRlEnv)"]
    AgentCfg --> Runner["MjlabOnPolicyRunner<br/>(mjlab.rl.runner)"]
    Env --> Runner
    Runner --> WandB["Weights & Biases<br/>(Logging & Checkpoints)"]
```

Sources: [src/mjlab/scripts/train.py:1-23](), [src/mjlab/rl/runner.py:11-15](), [docs/source/training/rsl_rl.rst:7-11]()

## Basic Training Commands

### Velocity Tracking Task

Train a robot to follow velocity commands on flat terrain:

```bash
MUJOCO_GL=egl uv run train Mjlab-Velocity-Flat-Unitree-G1 --num-envs 4096
```

| Component | Purpose |
| :--- | :--- |
| `MUJOCO_GL=egl` | Use headless EGL rendering backend (required on servers). |
| `uv run train` | Execute training script via `uv` package manager. |
| `Mjlab-Velocity-Flat-Unitree-G1` | Task ID registered in the system. |
| `--num-envs 4096` | Override default number of parallel environments. |

Sources: [src/mjlab/scripts/train.py:49-60](), [docs/source/training/rsl_rl.rst:61-69]()

### Motion Tracking Task

Train a robot to imitate reference motions from the WandB registry:

```bash
MUJOCO_GL=egl uv run train Mjlab-Tracking-Flat-Unitree-G1 \
  --registry-name your-org/motions/motion-name \
  --num-envs 4096
```

The `--registry-name` flag specifies a WandB artifact containing the reference motion [src/mjlab/scripts/train.py:85-94](). For tracking tasks, the script checks if a `MotionCommandCfg` exists in the environment commands to handle motion file downloading [src/mjlab/scripts/train.py:73-80]().

Sources: [src/mjlab/scripts/train.py:85-100](), [src/mjlab/tasks/tracking/rl/runner.py:56-60]()

## Training Script Implementation

The training script `src/mjlab/scripts/train.py` handles environment instantiation, RL runner setup, and distributed launching.

### Execution Data Flow
This diagram maps the `run_train` and `launch_training` functions to the system execution flow.

```mermaid
graph TB
    Main["launch_training()<br/>src/mjlab/scripts/train.py:182"]
    TaskParse["TrainConfig.from_task()<br/>load_env_cfg/load_rl_cfg"]
    SelectGPU["select_gpus()<br/>mjlab.utils.gpu"]
    
    CheckGPUs{"num_gpus > 1?"}
    
    SingleGPU["run_train()<br/>Direct execution"]
    MultiGPU["torchrunx.Launcher<br/>Distributed training"]
    
    RunTrain["run_train()<br/>src/mjlab/scripts/train.py:49"]
    SetupEnv["Setup device, seed<br/>MUJOCO_EGL_DEVICE_ID"]
    
    CreateEnv["ManagerBasedRlEnv()"]
    WrapEnv["RslRlVecEnvWrapper()"]
    CreateRunner["load_runner_cls()<br/>MjlabOnPolicyRunner"]
    
    Resume{"resume=True?"}
    LoadCheckpoint["get_checkpoint_path()<br/>or get_wandb_checkpoint_path()"]
    
    Learn["runner.learn()<br/>PPO training loop"]
    
    Main --> TaskParse
    TaskParse --> SelectGPU
    SelectGPU --> CheckGPUs
    
    CheckGPUs -->|Single| SingleGPU
    CheckGPUs -->|Multi| MultiGPU
    
    SingleGPU --> RunTrain
    MultiGPU --> RunTrain
    
    RunTrain --> SetupEnv
    SetupEnv --> CreateEnv
    CreateEnv --> WrapEnv
    WrapEnv --> CreateRunner
    
    CreateRunner --> Resume
    Resume -->|Yes| LoadCheckpoint
    Resume -->|No| Learn
    LoadCheckpoint --> Learn
```

Sources: [src/mjlab/scripts/train.py:49-180](), [src/mjlab/scripts/train.py:182-205](), [src/mjlab/utils/gpu.py:18-18]()

## Configuration System

Training behavior is controlled by two primary configuration hierarchies, both exposed via `tyro` for command-line overrides [src/mjlab/scripts/train.py:25-41]().

### Environment Configuration (`ManagerBasedRlEnvCfg`)

Defines the simulation physics, scene composition, and MDP terms.

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `scene.num_envs` | `int` | Number of parallel environments. |
| `sim.mujoco.timestep` | `float` | Physics timestep (MuJoCo `opt.timestep`). |
| `decimation` | `int` | Action repeat factor (policy dt = timestep * decimation). |
| `observations` | `dict` | Observation group definitions (actor/critic). |
| `actions` | `dict` | Action term definitions (e.g., JointPosition). |
| `rewards` | `dict` | Reward term definitions and weights. |

Sources: [src/mjlab/envs/manager_based_rl_env.py:13-13](), [tests/test_runner.py:63-94]()

### RL Algorithm Configuration (`RslRlOnPolicyRunnerCfg`)

Defines PPO hyperparameters and network architecture [src/mjlab/rl/config.py:129-146]().

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `max_iterations` | `int` | Total training iterations. |
| `num_steps_per_env` | `int` | Steps per environment per update. |
| `actor` | `RslRlModelCfg` | Actor network architecture (MLP, CNN, or RNN). |
| `critic` | `RslRlModelCfg` | Critic network architecture. |
| `algorithm` | `RslRlPpoAlgorithmCfg` | PPO parameters (LR, entropy, KL, etc.). |
| `experiment_name` | `str` | Directory name for grouping runs. |
| `resume` | `bool` | Whether to load a checkpoint and continue. |

Sources: [src/mjlab/rl/config.py:129-146](), [src/mjlab/rl/config.py:42-82]()

### CLI Overrides

Every field in the config classes is exposed as a CLI flag. Note that CLI flags use hyphens while code uses underscores [docs/source/training/rsl_rl.rst:83-84]().

```bash
# Override number of environments and learning rate
uv run train Mjlab-Velocity-Flat-Unitree-G1 \
    --num-envs 4096 \
    --agent.algorithm.learning-rate 3e-4 \
    --agent.max-iterations 10000
```

Sources: [docs/source/training/rsl_rl.rst:67-88]()

## Training Loop and Runner Implementation

The `MjlabOnPolicyRunner` extends `rsl_rl.runners.OnPolicyRunner` to support environment state persistence and ONNX export.

### Environment State Persistence
The runner overrides `save()` and `load()` to preserve the `common_step_counter` from the environment [src/mjlab/rl/runner.py:73-141](). This is critical for tasks using curriculum-based difficulty.

```mermaid
sequenceDiagram
    participant Runner as MjlabOnPolicyRunner
    participant Env as ManagerBasedRlEnv
    participant Storage as rsl_rl.RolloutStorage
    participant Policy as ActorCritic
    
    loop Collect Data
        Runner->>Env: step(actions)
        Env-->>Runner: obs, rewards, dones, infos
        Runner->>Policy: forward(obs)
        Runner->>Storage: add_transitions()
    end
    Runner->>Policy: update()
    Runner->>Runner: save(checkpoint.pt)
    Note over Runner, Env: Saves policy + common_step_counter
```

Sources: [src/mjlab/rl/runner.py:67-82](), [src/mjlab/rl/runner.py:139-141](), [tests/test_runner.py:101-122]()

### ONNX Export and Metadata
Task-specific runners automatically export the policy to ONNX format during checkpointing.
- For tracking tasks, `MotionTrackingOnPolicyRunner` bundles reference motion data into the ONNX graph via `_OnnxMotionModel` [src/mjlab/tasks/tracking/rl/runner.py:18-44]().
- `VelocityOnPolicyRunner` attaches metadata such as robot configuration and run names to the ONNX file [src/mjlab/tasks/velocity/rl/runner.py:14-23]().

Sources: [src/mjlab/tasks/velocity/rl/runner.py:14-28](), [src/mjlab/tasks/tracking/rl/runner.py:61-90](), [src/mjlab/rl/runner.py:34-58]()

## Monitoring and Checkpointing

### Weights & Biases Integration
mjlab logs experiment metrics and uploads artifacts to WandB if `upload_model` is enabled [src/mjlab/rl/config.py:123-125]().
- **Metrics**: Rewards, episode lengths, and individual reward terms.
- **Artifacts**: Model checkpoints (`.pt`) and exported policies (`.onnx`).
- **Tags**: Custom tags can be added via `RslRlBaseRunnerCfg.wandb_tags` [src/mjlab/rl/config.py:109-110]().

Sources: [src/mjlab/rl/config.py:105-110](), [src/mjlab/scripts/train.py:169-170](), [src/mjlab/tasks/tracking/rl/runner.py:112-117]()

### Checkpoint Retrieval
The system provides utilities to retrieve checkpoints from local storage or WandB.
- `get_checkpoint_path`: Searches the local `log_path` for matching run and checkpoint patterns [src/mjlab/utils/os.py:23-60]().
- `get_wandb_checkpoint_path`: Downloads a checkpoint from a specified WandB run path (e.g., `entity/project/run_id`) and caches it locally [src/mjlab/utils/os.py:63-104]().

Sources: [src/mjlab/utils/os.py:23-60](), [src/mjlab/utils/os.py:63-104]()

## Distributed Training

mjlab supports multi-GPU training using `torchrunx`.
- **Launcher**: `launch_training` detects multiple GPUs via `select_gpus` and spawns workers using `torchrunx.Launcher` [src/mjlab/scripts/train.py:182-205]().
- **Rank Setup**: Workers are assigned a `LOCAL_RANK` and `RANK` from environment variables [src/mjlab/scripts/train.py:56-57]().
- **GPU Assignment**: Each worker sets `MUJOCO_EGL_DEVICE_ID` to its local rank for GPU-accelerated rendering [src/mjlab/scripts/train.py:59-60]().
- **Seeding**: The global seed is offset by `rank` to ensure environment diversity across processes [src/mjlab/scripts/train.py:62-67]().

Sources: [src/mjlab/scripts/train.py:192-201](), [src/mjlab/scripts/train.py:49-63]()

---

