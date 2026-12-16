<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Distributed Training · fetched 2026-12-07 -->

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [Dockerfile](Dockerfile)
- [docs/source/training/cloud.rst](docs/source/training/cloud.rst)
- [docs/source/training/distributed_training.rst](docs/source/training/distributed_training.rst)
- [scripts/cloud/README.md](scripts/cloud/README.md)
- [scripts/cloud/sweep-agent.yaml](scripts/cloud/sweep-agent.yaml)
- [scripts/cloud/sweep-cluster.yaml](scripts/cloud/sweep-cluster.yaml)
- [scripts/cloud/sweep-launch.sh](scripts/cloud/sweep-launch.sh)
- [scripts/cloud/sweep.yaml](scripts/cloud/sweep.yaml)
- [scripts/cloud/train-docker.yaml](scripts/cloud/train-docker.yaml)
- [scripts/cloud/train.yaml](scripts/cloud/train.yaml)
- [src/mjlab/scripts/_cli.py](src/mjlab/scripts/_cli.py)
- [src/mjlab/scripts/csv_to_npz.py](src/mjlab/scripts/csv_to_npz.py)
- [src/mjlab/scripts/demo.py](src/mjlab/scripts/demo.py)
- [src/mjlab/scripts/play.py](src/mjlab/scripts/play.py)
- [src/mjlab/scripts/train.py](src/mjlab/scripts/train.py)
- [src/mjlab/utils/gpu.py](src/mjlab/utils/gpu.py)
- [src/mjlab/utils/os.py](src/mjlab/utils/os.py)
- [tests/test_gpu_selection.py](tests/test_gpu_selection.py)

</details>



This page documents mjlab's multi-GPU distributed training system using [torchrunx](https://github.com/apoorvkh/torchrunx). Each GPU runs independent rollouts with its own parallel environments, and gradients are synchronized during policy updates. Throughput scales nearly linearly with GPU count because the simulation workload is isolated on each device.

For general single-GPU training workflows, see [Training Workflows](#4.1). For policy evaluation, see [Evaluation and Playback](#4.6).

---

## Quick Start

**Multi-GPU training** (automatically spawns worker processes):

```bash
uv run train Mjlab-Velocity-Flat-Unitree-G1 --gpu-ids 0 1 --env.scene.num-envs 4096
```

This spawns 2 worker processes (one per GPU), each running 4,096 parallel environments for a total of **8,192 environments**.

**Use all available GPUs**:

```bash
uv run train Mjlab-Velocity-Flat-Unitree-G1 --gpu-ids all --env.scene.num-envs 4096
```

**GPU selection respects `CUDA_VISIBLE_DEVICES`**:

```bash
export CUDA_VISIBLE_DEVICES=2,3  # Only GPUs 2 and 3 visible
uv run train <task> --gpu-ids 0 1  # Uses physical GPUs 2 and 3
```

**Sources**: [docs/source/training/distributed_training.rst:13-36](), [src/mjlab/scripts/train.py:182-220]()

---

## Architecture Overview

mjlab's distributed training consists of three components:

1. **`select_gpus()`** ([src/mjlab/utils/gpu.py:9-81]()): Resolves `--gpu-ids` to physical GPU indices via `CUDA_VISIBLE_DEVICES`.
2. **`launch_training()`** ([src/mjlab/scripts/train.py:182-220]()): Decides between direct execution (single GPU) or `torchrunx.Launcher` (multi-GPU).
3. **`run_train()`** ([src/mjlab/scripts/train.py:49-180]()): Worker function executed by each process, with rank-based I/O coordination.

**Execution path selection**:
- `num_gpus <= 1`: Call `run_train()` directly (single process) [src/mjlab/scripts/train.py:202-203]().
- `num_gpus > 1`: Use `torchrunx.Launcher` to spawn `workers_per_host=num_gpus` [src/mjlab/scripts/train.py:214-220]().

**Sources**: [src/mjlab/scripts/train.py:49-220](), [src/mjlab/utils/gpu.py:9-81](), [docs/source/training/distributed_training.rst:61-69]()

---

## Usage Patterns

### Basic Commands

| Mode | Command | Behavior |
|------|---------|----------|
| Single GPU (default) | `uv run train <task>` | Uses GPU 0, runs directly without process spawning [src/mjlab/scripts/train.py:40-40](). |
| Single GPU (explicit) | `uv run train <task> --gpu-ids 0` | Same as default. |
| Multi-GPU (specific) | `uv run train <task> --gpu-ids 0 1 2` | Spawns 3 processes, one per GPU. |
| Multi-GPU (all) | `uv run train <task> --gpu-ids all` | Uses all GPUs visible in `CUDA_VISIBLE_DEVICES` [src/mjlab/utils/gpu.py:73-74](). |
| CPU mode | `uv run train <task> --gpu-ids None` | Runs on CPU [src/mjlab/utils/gpu.py:48-49](). |

### Scaling Behavior

Multi-GPU training is **data-parallel, not work-splitting**. Each GPU runs the full `num-envs` count independently [src/mjlab/scripts/train.py:110-112]().

**Total experience per iteration** = `num_envs` × `num_steps_per_env` × `num_gpus`.

Because `max-iterations` is not automatically adjusted, training with more GPUs runs for proportionally longer total experience. If you want the same total training time, scale `max-iterations` down by the number of GPUs [docs/source/training/cloud.rst:120-124]().

**Sources**: [docs/source/training/distributed_training.rst:38-59](), [src/mjlab/scripts/train.py:110-112](), [docs/source/training/cloud.rst:120-124]()

---

## GPU Selection Mechanism

The `select_gpus()` function resolves user-specified GPU indices to physical device IDs.

**GPU Selection: Natural Language to Code Entity Mapping**

```mermaid
graph TB
    subgraph "CLI / Config Space"
        A["TrainConfig.gpu_ids: list[int] | 'all' | None"]
    end

    subgraph "Logic: select_gpus()"
        B{"Is None?"}
        C["Return (None, 0)"]
        D["Get CUDA_VISIBLE_DEVICES"]
        E{"Is Set?"}
        F["Parse indices from CSV"]
        G["Use torch.cuda.device_count()"]
        H{"Is 'all'?"}
        I["Return all available"]
        J["Map relative indices to physical"]
    end

    A --> B
    B -- Yes --> C
    B -- No --> D
    D --> E
    E -- Yes --> F
    E -- No --> G
    F --> H
    G --> H
    H -- Yes --> I
    H -- No --> J
```

**Resolution Order**:
1. **CPU mode**: `gpu_ids=None` → `(None, 0)` [src/mjlab/utils/gpu.py:48-49]().
2. **Map indices**:
   - If `CUDA_VISIBLE_DEVICES` is set: Indices map to the list provided in the env var [src/mjlab/utils/gpu.py:54-61]().
   - If not set: Indices map to the global device list [src/mjlab/utils/gpu.py:65-69]().

**Sources**: [src/mjlab/utils/gpu.py:9-81](), [src/mjlab/scripts/train.py:193-193](), [src/mjlab/scripts/train.py:40-40]()

---

## Process Spawning and Coordination

### Execution Flow: `launch_training()`

The `launch_training()` function orchestrates the execution mode and initializes the log directory.

```mermaid
graph TD
    subgraph "launch_training() Coordination"
        S["Start"] --> LOG["Create log_dir with timestamp"]
        LOG --> SEL["Call select_gpus(TrainConfig.gpu_ids)"]
        SEL --> ENV["Set CUDA_VISIBLE_DEVICES & MUJOCO_GL=egl"]
        ENV --> CHECK{"num_gpus <= 1?"}
        CHECK -- Yes --> DIRECT["Call run_train() directly"]
        CHECK -- No --> TX["Initialize torchrunx.Launcher"]
        TX --> SPAWN["launcher.run(run_train, ...)"]
    end
```

**Key Implementation Points**:
- **Log Isolation**: Worker logs are directed to `torchrunx_log_dir` or `{log_dir}/torchrunx` [src/mjlab/scripts/train.py:205-213]().
- **MuJoCo EGL**: `MUJOCO_GL` is set to `egl` to support headless rendering on multi-GPU nodes [src/mjlab/scripts/train.py:200-200]().
- **Environment Propagation**: The launcher is configured to copy `MUJOCO*` environment variables to all worker processes [src/mjlab/scripts/train.py:220-220]().

**Sources**: [src/mjlab/scripts/train.py:182-220](), [docs/source/training/distributed_training.rst:94-110]()

---

## Worker Initialization: `run_train()`

Each spawned worker executes `run_train()`, which handles process-specific setup.

**Rank-Based Coordination**:
- **Device Selection**: Each process uses `f"cuda:{local_rank}"` and sets `MUJOCO_EGL_DEVICE_ID` to match the local rank [src/mjlab/scripts/train.py:56-60]().
- **Seed Diversification**: `seed = cfg.agent.seed + rank` ensures that parallel workers explore different parts of the environment [src/mjlab/scripts/train.py:61-62]().
- **Single-Writer I/O**: Only `rank == 0` records videos via `VideoRecorder` [src/mjlab/scripts/train.py:138-146]() and writes configuration YAML files using `dump_yaml` [src/mjlab/scripts/train.py:163-165]().

**Sources**: [src/mjlab/scripts/train.py:49-180](), [docs/source/training/distributed_training.rst:90-91](), [src/mjlab/utils/os.py:8-21]()

---

## Distributed Data Flow

The distributed training logic relies on MuJoCo Warp isolation and RSL-RL gradient reduction.

```mermaid
sequenceDiagram
    participant R0 as "run_train() Rank 0 (GPU 0)"
    participant R1 as "run_train() Rank 1 (GPU 1)"
    participant AC as "All-Reduce (RslRlVecEnvWrapper)"

    Note over R0, R1: Independent Rollouts
    R0->>R0: "collect experience (seed+0)"
    R1->>R1: "collect experience (seed+1)"
    
    Note over R0, R1: Policy Update Phase
    R0->>R0: "Compute local gradients"
    R1->>R1: "Compute local gradients"
    
    R0->>AC: "Send local gradients"
    R1->>AC: "Send local gradients"
    AC-->>R0: "Return averaged gradients"
    AC-->>R1: "Return averaged gradients"
    
    R0->>R0: "runner.learn() step"
    R1->>R1: "runner.learn() step"
    Note over R0, R1: Policies Synchronized
```

**Synchronization Process**:
1. **Isolation**: mjlab isolates MuJoCo Warp simulations on each GPU using `wp.ScopedDevice` (internal to `ManagerBasedRlEnv`).
2. **Rollouts**: Workers are completely independent during the rollout phase [docs/source/training/distributed_training.rst:71-79]().
3. **Reduction**: During the update phase, RSL-RL synchronizes gradients via `torch.distributed.all_reduce`, averaging them across all workers before the optimizer step [docs/source/training/distributed_training.rst:81-88](). This is encapsulated within the `MjlabOnPolicyRunner` and `RslRlVecEnvWrapper` [src/mjlab/scripts/train.py:148-167]().

**Sources**: [docs/source/training/distributed_training.rst:61-88](), [src/mjlab/scripts/train.py:167-177](), [src/mjlab/rl/runner.py]()

---

## Environment Variable Reference

| Variable | Set/Read By | Purpose |
|----------|-------------|---------|
| `CUDA_VISIBLE_DEVICES` | `launch_training` | Restricts physical GPUs available to the launcher [src/mjlab/scripts/train.py:199](). |
| `LOCAL_RANK` | `run_train` | Determines the local GPU ID and EGL device [src/mjlab/scripts/train.py:56-60](). |
| `RANK` | `run_train` | Used to identify the master process (Rank 0) and offset seeds [src/mjlab/scripts/train.py:57-62](). |
| `MUJOCO_EGL_DEVICE_ID` | `run_train` | Synchronizes MuJoCo EGL rendering with the assigned CUDA device [src/mjlab/scripts/train.py:59](). |
| `TORCHRUNX_LOG_DIR` | `launch_training` | Redirects worker stdout/stderr logs [src/mjlab/scripts/train.py:205-213](). |

**Sources**: [src/mjlab/scripts/train.py:49-60](), [src/mjlab/scripts/train.py:195-213]()

---

