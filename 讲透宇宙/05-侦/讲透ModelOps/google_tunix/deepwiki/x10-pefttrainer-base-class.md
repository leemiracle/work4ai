<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page PeftTrainer Base Class · fetched 2026-11-28 -->

# PeftTrainer Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reliability.md](docs/reliability.md)
- [tests/sft/checkpoint_manager_test.py](tests/sft/checkpoint_manager_test.py)
- [tests/sft/peft_trainer_test.py](tests/sft/peft_trainer_test.py)
- [tests/sft/sharding_utils_test.py](tests/sft/sharding_utils_test.py)
- [tunix/rl/trainer.py](tunix/rl/trainer.py)
- [tunix/sft/checkpoint_manager.py](tunix/sft/checkpoint_manager.py)
- [tunix/sft/peft_trainer.py](tunix/sft/peft_trainer.py)
- [tunix/sft/sharding_utils.py](tunix/sft/sharding_utils.py)
- [tunix/sft/utils.py](tunix/sft/utils.py)

</details>



## Purpose and Scope

`PeftTrainer` is the foundational trainer class for supervised fine-tuning (SFT) within Tunix [tunix/sft/peft_trainer.py]() and serves as the underlying engine for preference optimization [tunix/sft/peft_trainer.py]() and reinforcement learning trainers [tunix/rl/trainer.py](). It provides a robust JAX/Flax NNX native execution pipeline [tunix/sft/peft_trainer.py]() supporting parameter-efficient fine-tuning (such as LoRA via `nnx.LoRAParam`) [tunix/sft/peft_trainer.py:](), full fine-tuning (`nnx.Param`) [tunix/sft/peft_trainer.py:](), gradient accumulation [tunix/sft/peft_trainer.py:](), distributed sharding via meshes [tunix/sft/peft_trainer.py:](), checkpoint management via Orbax [tunix/sft/checkpoint_manager.py:](), and asynchronous telemetry logging [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:16-58]`, `[tunix/sft/checkpoint_manager.py:124-150]`, `[tunix/rl/trainer.py:29-52]()`

---

## Core Architecture

### Class Structure and Code Entity Mapping

The following diagram maps high-level conceptual abstractions in the SFT framework to their concrete code entities within `tunix/sft/peft_trainer.py` and supporting modules.

```mermaid
graph TB
    subgraph "Code Entity Space"
        PeftTrainer["PeftTrainer"]
        TrainingConfig["configs.TrainingConfig"]
        TrainingInput["TrainingInput"]
        MetricsBuffer["MetricsBuffer"]
        Model["nnx.Module"]
        Optimizer["nnx.Optimizer"]
        CheckpointMgr["checkpoint_manager.CheckpointManager"]
        MetricsLogger["sft_metrics_logger.MetricsLogger"]
        TrainStep["_train_step"]
        EvalStep["_eval_step"]
    end

    PeftTrainer --> TrainingConfig
    PeftTrainer --> TrainingInput
    PeftTrainer --> MetricsBuffer
    PeftTrainer --> Model
    PeftTrainer --> Optimizer
    PeftTrainer --> CheckpointMgr
    PeftTrainer --> MetricsLogger
    PeftTrainer --> TrainStep
    PeftTrainer --> EvalStep
```

Sources: `[tunix/sft/peft_trainer.py:48-240]`, `[tunix/sft/checkpoint_manager.py:124-150]()`

---

## Configuration System

### TrainingConfig and TrainingInput

Training behavior is governed by `configs.TrainingConfig` (aliased as `TrainingConfig`) [tunix/sft/peft_trainer.py:](), which specifies hyperparameters, evaluation frequency (`eval_every_n_steps`), maximum steps (`max_steps`), and gradient accumulation limits (`gradient_accumulation_steps`).

Model inputs are structured via the `TrainingInput` frozen dataclass:

```python
@flax.struct.dataclass(frozen=True)
class TrainingInput:
  input_tokens: jax.Array | np.ndarray
  input_mask: jax.Array | np.ndarray
  images: jax.Array | np.ndarray | None = None
```

Sources: `[tunix/sft/peft_trainer.py:50-71]`, `[tests/sft/peft_trainer_test.py:125-158]()`

---

## Initialization and Setup

During `PeftTrainer.__init__()`, the trainer detects whether LoRA is active by checking the model graph (`utils.is_lora_enabled`) [tunix/sft/utils.py:](), wraps the optimizer with `optax.MultiSteps` if gradient accumulation is enabled [tunix/sft/peft_trainer.py:](), and initializes an `nnx.Optimizer` targeting either `nnx.LoRAParam` or `nnx.Param` [tunix/sft/peft_trainer.py:](). It also instantiates the `CheckpointManager` forOrbax checkpoint recovery [tunix/sft/checkpoint_manager.py:]() and sets up metrics logging [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:183-252]`, `[tunix/sft/utils.py:73-77]`, `[tunix/sft/checkpoint_manager.py:124-150]()`

---

## Training Pipeline and Data Flow

```mermaid
graph TB
    subgraph "Execution Flow"
        Start["PeftTrainer.train"]
        Prep["_prepare_inputs"]
        Shard["sharding_utils.shard_input"]
        Throttle["InflightThrottler.wait_for_next"]
        Step["_train_step"]
        OptUpdate["optimizer.update"]
        Buf["_buffer_metrics"]
        Checkpt["CheckpointManager.save"]
    end

    Start --> Prep
    Prep --> Shard
    Shard --> Throttle
    Throttle --> Step
    Step --> OptUpdate
    OptUpdate --> Buf
    Buf --> Checkpt
```

Sources: `[tunix/sft/peft_trainer.py:568-699]`, `[tunix/sft/sharding_utils.py:25-74]()`

---

## JIT Compilation Strategy

The trainer compiles the training and evaluation steps using `nnx.jit`. Optimization states are pre-sharded prior to compilation (`_shard_optimizer`) to prevent double-compilation [tunix/sft/peft_trainer.py:](). Argument donation (`donate_argnames`) is employed on `optimizer` and `model` to allow JAX memory buffer reuse [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:349-391]()`

---

## Distributed Training Support

Input data is distributed across the physical mesh using `sharding_utils.shard_input()` [tunix/sft/sharding_utils.py:](). If a mesh is active (`pxla.thread_resources.env.physical_mesh`) [tunix/sft/sharding_utils.py:](), arrays are sharded along the configured `data_sharding_axis` (defaulting to `fsdp`) [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/sharding_utils.py:25-74]`, `[tunix/sft/peft_trainer.py:393-427]()`

---

## Loss Functions

The default loss function (`_default_loss_fn`) computes token-shifted cross-entropy loss with masking [tunix/sft/peft_trainer.py:](). Custom loss functions can be injected via `with_loss_fn(loss_fn, has_aux=True)` to handle auxiliary outputs and custom metrics [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:270-281]`, `[tunix/sft/peft_trainer.py:788-814]()`

---

## Metrics and Logging

Metrics are aggregated asynchronously using `MetricsBuffer` to overlap I/O with compute [tunix/sft/peft_trainer.py:](). Unreduced weighted metrics are safely aggregated via `_weighted_metric_mean` to avoid microbatch-mean bias [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:72-137]`, `[tunix/sft/peft_trainer.py:506-524]()`

---

## Checkpointing System

Checkpoint management is delegated to `CheckpointManager`, which integrates Orbax v1 training APIs (`ocp.training.Checkpointer`) [tunix/sft/checkpoint_manager.py:](). It supports asynchronous writing, retention policies, and restoring parameters or LoRA weights specifically [tunix/sft/checkpoint_manager.py:]().

Sources: `[tunix/sft/checkpoint_manager.py:124-150]`, `[tunix/sft/peft_trainer.py:222-227]()`

---

## Hook System

`PeftTrainer` accepts lifecycle hooks via `TrainingHooks` (`on_train_start`, `on_train_step_start`, `on_train_step_end`, etc.) and data loading hooks via `DataHooks` (`load_next_train_batch`, `load_next_eval_batch`) [tunix/sft/hooks.py]().

Sources: `[tunix/sft/hooks.py:23-76]`, `[tunix/sft/peft_trainer.py:594-621]()`

---

## Gradient Accumulation

Gradient accumulation over multiple micro-steps is managed by `optax.MultiSteps` [tunix/sft/peft_trainer.py:](). Step counters track `iter_steps` (every micro-batch) and `train_steps` (every weight update) [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:191-194]`, `[tunix/sft/peft_trainer.py:712-719]()`

---

## Performance Optimizations

To prevent out-of-memory errors and pipeline stalls, `PeftTrainer` integrates `InflightThrottler` to bound concurrent asynchronous execution [tunix/sft/peft_trainer.py:](), along with initial TFLOPS profiling via `system_metrics_calculator` [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:214-216]`, `[tunix/sft/peft_trainer.py:636-648]()`

---

## Usage Examples

Trainers are instantiated with a model, optimizer, and configuration, and executed via `.train()` [tests/sft/peft_trainer_test.py:](). 

```python
trainer = peft_trainer.PeftTrainer(
    model=model,
    optimizer=optimizer,
    training_config=config
)
trainer.train(train_ds, eval_ds)
```

Sources: `[tests/sft/peft_trainer_test.py:175-188]()`

---

## Extension Points and Common Patterns

Subclasses can override `_train_step`, `_eval_step`, `_post_process_train_step`, and `_post_process_eval_step` [tunix/sft/peft_trainer.py:](). When altering loss functions or input transformation functions, the JIT cache is automatically cleared or can be manually invalidated via `clear_jit_cache()` [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:261-281]`, `[tunix/sft/peft_trainer.py:341-347]()`

---

