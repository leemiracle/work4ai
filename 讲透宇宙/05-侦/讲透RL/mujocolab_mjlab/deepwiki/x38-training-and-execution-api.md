<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Training and Execution API · fetched 2026-12-07 -->

# Training and Execution API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mjlab/__init__.py](src/mjlab/__init__.py)
- [src/mjlab/rl/config.py](src/mjlab/rl/config.py)
- [src/mjlab/rl/runner.py](src/mjlab/rl/runner.py)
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
- [src/mjlab/utils/spaces.py](src/mjlab/utils/spaces.py)
- [src/mjlab/utils/wrappers/__init__.py](src/mjlab/utils/wrappers/__init__.py)
- [src/mjlab/utils/wrappers/video_recorder.py](src/mjlab/utils/wrappers/video_recorder.py)
- [tests/test_runner.py](tests/test_runner.py)
- [tests/test_video_recorder.py](tests/test_video_recorder.py)

</details>



This page documents the API for training and evaluating RL policies in mjlab. It covers the primary entry points in `train.py` and `play.py`, their configuration dataclasses, and the execution flow for single-GPU and multi-GPU training scenarios.

For information about the underlying task system that these scripts operate on, see [Task Registry API (6.5)](./6.5). For practical usage guides, see [Training Workflows (4.1)](./4.1) and [Evaluation and Playback (4.6)](./4.6).

---

## Training API

The training API is implemented in [src/mjlab/scripts/train.py]() and provides three main components: the `TrainConfig` dataclass for configuration, `launch_training()` for orchestrating execution, and `run_train()` for the actual training loop.

### TrainConfig

The `TrainConfig` dataclass defines all parameters for a training run:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `env` | `ManagerBasedRlEnvCfg` | (required) | Environment configuration [src/mjlab/scripts/train.py:27]() |
| `agent` | `RslRlBaseRunnerCfg` | (required) | RL runner configuration [src/mjlab/scripts/train.py:28]() |
| `registry_name` | `str \| None` | `None` | W&B motion registry name (for tracking tasks) [src/mjlab/scripts/train.py:29]() |
| `video` | `bool` | `False` | Enable video recording during training [src/mjlab/scripts/train.py:30]() |
| `video_length` | `int` | `200` | Length of recorded videos in steps [src/mjlab/scripts/train.py:31]() |
| `video_interval` | `int` | `2000` | Record video every N steps [src/mjlab/scripts/train.py:32]() |
| `enable_nan_guard` | `bool` | `False` | Enable NaN detection and debugging [src/mjlab/scripts/train.py:33]() |
| `log_root` | `str` | `"logs/rsl_rl"` | Root directory for experiment logs [src/mjlab/scripts/train.py:34]() |
| `wandb_run_path` | `str \| None` | `None` | W&B run path for checkpoint loading [src/mjlab/scripts/train.py:37]() |
| `gpu_ids` | `list[int] \| Literal["all"] \| None` | `[0]` | GPU indices to use for training [src/mjlab/scripts/train.py:40]() |

**Factory Method:**

```python
TrainConfig.from_task(task_id: str) -> TrainConfig
```

Creates a `TrainConfig` by loading the environment and RL configurations from the task registry via `load_env_cfg` and `load_rl_cfg` [src/mjlab/scripts/train.py:42-46]().

**Sources:** [src/mjlab/scripts/train.py:25-46]()

---

### launch_training

```python
def launch_training(task_id: str, args: TrainConfig | None = None) -> None
```

The main entry point for training. This function handles:
1. Creating the log directory structure with timestamp [src/mjlab/scripts/train.py:186-190]().
2. GPU selection via `select_gpus()` [src/mjlab/scripts/train.py:193]().
3. Routing to single-GPU or multi-GPU execution paths.
4. Setting environment variables like `MUJOCO_EGL_DEVICE_ID` for workers [src/mjlab/scripts/train.py:59]().

**Multi-GPU Path:** Uses `torchrunx.Launcher` to spawn multiple worker processes, each calling `run_train()` with a unique `LOCAL_RANK` and `RANK` [src/mjlab/scripts/train.py:214-219]().

**Sources:** [src/mjlab/scripts/train.py:182-220]()

---

### run_train

```python
def run_train(task_id: str, cfg: TrainConfig, log_dir: Path) -> None
```

The core training execution function. This function:
1. Detects the execution context (CPU, single-GPU, or distributed worker) [src/mjlab/scripts/train.py:50-62]().
2. Configures device, seed, and rank.
3. Loads motion data for tracking tasks from W&B or local files [src/mjlab/scripts/train.py:78-100]().
4. Creates the `ManagerBasedRlEnv` with optional `VideoRecorder` [src/mjlab/scripts/train.py:110-145]().
5. Loads checkpoints if resuming, supporting local paths via `get_checkpoint_path` or W&B run paths via `get_wandb_checkpoint_path` [src/mjlab/scripts/train.py:117-135]().
6. Instantiates the `runner_cls` (e.g., `MjlabOnPolicyRunner`) and executes `runner.learn()` [src/mjlab/scripts/train.py:153-177]().

**Sources:** [src/mjlab/scripts/train.py:49-180]()

---

### Training Execution Flow

```mermaid
graph TB
    CLI["run_train() [src/mjlab/scripts/train.py]"]
    REGISTRY["Task Registry [src/mjlab/tasks/registry.py]"]
    LAUNCH["launch_training()"]
    SELECT["select_gpus() [src/mjlab/utils/gpu.py]"]
    
    subgraph "Execution Modes"
        DIRECT["run_train() (Single Process)"]
        TRX["torchrunx.Launcher (Distributed)"]
    end
    
    subgraph "Training Loop Components"
        ENV["ManagerBasedRlEnv [src/mjlab/envs/rl_env.py]"]
        WRAP["RslRlVecEnvWrapper [src/mjlab/rl/vecenv_wrapper.py]"]
        RUNNER["MjlabOnPolicyRunner [src/mjlab/rl/runner.py]"]
        PPO["PPO Algorithm [rsl_rl]"]
    end
    
    CLI --> REGISTRY
    REGISTRY --> LAUNCH
    LAUNCH --> SELECT
    
    SELECT -->|"num_gpus <= 1"| DIRECT
    SELECT -->|"num_gpus > 1"| TRX
    
    DIRECT --> ENV
    TRX -->|"Spawn Workers"| ENV
    
    ENV --> WRAP
    WRAP --> RUNNER
    RUNNER -->|"runner.learn()"| PPO
```

**Diagram: Training Script Execution Flow**

**Sources:** [src/mjlab/scripts/train.py:1-251](), [src/mjlab/rl/runner.py:11-32]()

---

## Evaluation API

The evaluation API is implemented in [src/mjlab/scripts/play.py]() and provides components for loading trained policies and running interactive evaluation.

### PlayConfig

The `PlayConfig` dataclass defines parameters for evaluation:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `agent` | `Literal["zero", "random", "trained"]` | `"trained"` | Agent type to use [src/mjlab/scripts/play.py:35]() |
| `wandb_run_path` | `str \| None` | `None` | W&B run path for checkpoint/motion [src/mjlab/scripts/play.py:37]() |
| `checkpoint_file` | `str \| None` | `None` | Local checkpoint file path [src/mjlab/scripts/play.py:40]() |
| `motion_file` | `str \| None` | `None` | Motion file path [src/mjlab/scripts/play.py:41]() |
| `viewer` | `Literal["auto", "native", "viser"]` | `"auto"` | Viewer backend [src/mjlab/scripts/play.py:49]() |
| `no_terminations` | `bool` | `False` | Disable termination conditions [src/mjlab/scripts/play.py:50]() |

**Sources:** [src/mjlab/scripts/play.py:34-56]()

---

### run_play

```python
def run_play(task_id: str, cfg: PlayConfig) -> None
```

The main execution function for evaluation. This function:
1. Loads environment and agent configurations from the task registry [src/mjlab/scripts/play.py:64-65]().
2. Handles motion data resolution for tracking tasks, downloading from W&B if needed [src/mjlab/scripts/play.py:86-130]().
3. Creates the environment with optional video recording [src/mjlab/scripts/play.py:170-181]().
4. Defines the policy based on `cfg.agent` (Zero, Random, or Trained) [src/mjlab/scripts/play.py:184-245]().
5. Launches the selected viewer (Native MuJoCo or Viser) [src/mjlab/scripts/play.py:247-261]().

**Sources:** [src/mjlab/scripts/play.py:59-264]()

---

## Runner API

Mjlab extends the `rsl_rl` runners to handle environment state persistence and ONNX export.

### MjlabOnPolicyRunner

Defined in [src/mjlab/rl/runner.py](), this class extends `OnPolicyRunner`.

*   **`save(path, infos)`**: Saves the model and includes the environment's `common_step_counter` in the `env_state` dictionary to preserve curriculum progress [src/mjlab/rl/runner.py:67-81]().
*   **`load(path, ...)`**: Restores the model and the `common_step_counter`. It also handles migrating legacy checkpoint formats (e.g., migrating `actor.*` keys to `mlp.*` and updating distribution parameters like `std` to `distribution.std_param`) [src/mjlab/rl/runner.py:83-141]().
*   **`export_policy_to_onnx(path, filename)`**: Exports the policy using `torch.onnx.export` with `dynamo=False` to ensure compatibility with deployment runtimes [src/mjlab/rl/runner.py:34-58]().

### Specialized Runners

Certain tasks use specialized runners to bundle metadata or reference data during export:
*   **`MotionTrackingOnPolicyRunner`**: Bundles reference motion buffers (joint positions, velocities, etc.) into the ONNX model via a `_OnnxMotionModel` wrapper [src/mjlab/tasks/tracking/rl/runner.py:18-90]().
*   **`VelocityOnPolicyRunner`**: Attaches task-specific metadata to the ONNX file during save and optionally uploads to W&B [src/mjlab/tasks/velocity/rl/runner.py:11-28]().

**Sources:** [src/mjlab/rl/runner.py:11-141](), [src/mjlab/tasks/tracking/rl/runner.py:47-118](), [src/mjlab/tasks/velocity/rl/runner.py:11-28]()

---

## Configuration and Runner Mapping

```mermaid
graph LR
    subgraph "Task Registry [src/mjlab/tasks/registry.py]"
        TASK_ID["task_id"]
        L_ENV["load_env_cfg()"]
        L_RL["load_rl_cfg()"]
        L_RUN["load_runner_cls()"]
    end
    
    subgraph "Execution API"
        TRAIN_SCRIPT["run_train() [src/mjlab/scripts/train.py]"]
        PLAY_SCRIPT["run_play() [src/mjlab/scripts/play.py]"]
    end
    
    subgraph "Runner Entities"
        BASE_RUNNER["MjlabOnPolicyRunner [src/mjlab/rl/runner.py]"]
        TRACK_RUNNER["MotionTrackingOnPolicyRunner [src/mjlab/tasks/tracking/rl/runner.py]"]
        VEL_RUNNER["VelocityOnPolicyRunner [src/mjlab/tasks/velocity/rl/runner.py]"]
    end
    
    TASK_ID --> L_ENV & L_RL & L_RUN
    L_ENV & L_RL & L_RUN --> TRAIN_SCRIPT & PLAY_SCRIPT
    
    TRAIN_SCRIPT -->|"instantiates"| BASE_RUNNER
    TRAIN_SCRIPT -->|"instantiates"| TRACK_RUNNER
    TRAIN_SCRIPT -->|"instantiates"| VEL_RUNNER
```

**Diagram: Configuration to Runner Entity Mapping**

**Sources:** [src/mjlab/tasks/registry.py:43-71](), [src/mjlab/scripts/train.py:153-167]()

---

## Checkpoint Utilities

The framework provides robust utilities for resolving checkpoint paths in [src/mjlab/utils/os.py]().

| Function | Description |
|----------|-------------|
| `get_checkpoint_path()` | Resolves the latest local checkpoint matching a regex in a run directory [src/mjlab/utils/os.py:23-60](). |
| `get_wandb_checkpoint_path()` | Queries the W&B API for a run, finds the latest `model_*.pt` file, and downloads it to a local cache (`wandb_checkpoints/`) if not present [src/mjlab/utils/os.py:63-104](). |

**Sources:** [src/mjlab/utils/os.py:23-104]()

---

