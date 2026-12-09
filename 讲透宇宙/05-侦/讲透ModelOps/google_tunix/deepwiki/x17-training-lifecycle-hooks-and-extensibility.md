<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page Training Lifecycle, Hooks, and Extensibility · fetched 2026-11-28 -->

# Training Lifecycle, Hooks, and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/launching.md](docs/launching.md)
- [docs/reliability.md](docs/reliability.md)
- [examples/qlora_llama3_gpu.ipynb](examples/qlora_llama3_gpu.ipynb)
- [tests/sft/checkpoint_manager_test.py](tests/sft/checkpoint_manager_test.py)
- [tests/sft/checkpoint_options_test.py](tests/sft/checkpoint_options_test.py)
- [tests/sft/peft_trainer_test.py](tests/sft/peft_trainer_test.py)
- [tests/sft/sharding_utils_test.py](tests/sft/sharding_utils_test.py)
- [tunix/rl/queue/data_queue.py](tunix/rl/queue/data_queue.py)
- [tunix/rl/trainer.py](tunix/rl/trainer.py)
- [tunix/sft/checkpoint_manager.py](tunix/sft/checkpoint_manager.py)
- [tunix/sft/checkpoint_options.py](tunix/sft/checkpoint_options.py)
- [tunix/sft/hooks.py](tunix/sft/hooks.py)
- [tunix/sft/peft_trainer.py](tunix/sft/peft_trainer.py)
- [tunix/sft/sharding_utils.py](tunix/sft/sharding_utils.py)

</details>



## Purpose and Scope

This document details the training lifecycle within the `PeftTrainer` class (`[tunix/sft/peft_trainer.py]()`), including the execution flow of training and evaluation steps, the hooks system for customizing training behavior (`[tunix/sft/hooks.py]()`), checkpoint management and options (`[tunix/sft/checkpoint_manager.py]()` and `[tunix/sft/checkpoint_options.py]()`), and data sharding utilities (`[tunix/sft/sharding_utils.py]()`). 

For information about the `PeftTrainer` base class architecture and configuration, see [PeftTrainer Base Class](#4.1.1). For algorithm-specific trainers like DPO and ORPO, see [DPO and ORPO Training](#4.1.2). For distributed model sharding strategies (FSDP, TP, DP), see [Configuration and Sharding Strategies](#2.5).

This page focuses on:
- The training loop lifecycle and step execution in `PeftTrainer.train()`
- The hooks interfaces (`TrainingHooks` and `DataHooks`)
- Checkpoint persistence via `CheckpointManager` and policy resolution via `checkpoint_options`
- Data sharding via `shard_input()`
- Metrics buffering and logging during training

---

## Training Loop Architecture

The `PeftTrainer.train()` method implements the core training loop that orchestrates data loading, step execution, evaluation, and checkpointing.

### Training Loop Flow

```mermaid
graph TB
    Start["PeftTrainer.train()"]
    JIT["jit_train_and_eval_step()"]
    InitEval["Run initial evaluation"]
    InitHook["TrainingHooks.on_train_start()"]
    LoopStart["Begin training loop"]
    
    LoadData["DataHooks.load_next_train_batch()"]
    CheckSkip{"Skip batch?"}
    CheckMaxSteps{"Reached max_steps?"}
    
    PrepareInput["_prepare_inputs()"]
    ShardInput["sharding_utils.shard_input()"]
    Throttle["inflight_throttler.wait_for_next()"]
    
    TrainStepStart["TrainingHooks.on_train_step_start()"]
    ExecuteStep["_train_step() (JIT)"]
    BufferMetrics["MetricsBuffer update"]
    PostProcess["_post_process_train_step()"]
    
    IncrIter["Increment _iter_steps"]
    CheckGradAccu{"iter_steps % grad_accum == 0?"}
    IncrTrain["Increment _train_steps"]
    WriteMetrics["_write_train_metrics()"]
    TrainStepEnd["TrainingHooks.on_train_step_end()"]
    
    Checkpoint["CheckpointManager.save()"]
    CheckEval{"Eval step?"}
    RunEval["_eval_step() loop"]
    
    WaitAll["Throttler.wait_for_all()"]
    EndHook["TrainingHooks.on_train_end()"]
    End["Return"]
    
    Start --> JIT
    JIT --> InitEval
    InitEval --> InitHook
    InitHook --> LoopStart
    
    LoopStart --> LoadData
    LoadData --> CheckSkip
    CheckSkip -->|Yes| LoopStart
    CheckSkip -->|No| CheckMaxSteps
    CheckMaxSteps -->|Yes| WaitAll
    CheckMaxSteps -->|No| PrepareInput
    
    PrepareInput --> ShardInput
    ShardInput --> Throttle
    Throttle --> TrainStepStart
    
    TrainStepStart --> ExecuteStep
    ExecuteStep --> BufferMetrics
    BufferMetrics --> PostProcess
    PostProcess --> IncrIter
    
    IncrIter --> CheckGradAccu
    CheckGradAccu -->|No| LoopStart
    CheckGradAccu -->|Yes| IncrTrain
    IncrTrain --> WriteMetrics
    WriteMetrics --> TrainStepEnd
    TrainStepEnd --> Checkpoint
    
    Checkpoint --> CheckEval
    CheckEval -->|Yes| RunEval
    CheckEval -->|No| LoopStart
    RunEval --> LoopStart
    
    LoadData -->|StopIteration| WaitAll
    WaitAll --> EndHook
    EndHook --> End
```

Sources: `[tunix/sft/peft_trainer.py:548-688]()`

### Step Counting: `train_steps` vs `iter_steps`

The trainer maintains two step counters with distinct meanings:

| Counter | Description | Increment Condition |
|---------|-------------|-------------------|
| `_iter_steps` | Number of times the training loop has executed | After every batch processed `[tunix/sft/peft_trainer.py:658-665]()` |
| `_train_steps` | Number of model parameter updates | After gradient accumulation completes `[tunix/sft/peft_trainer.py:658-665]()` |

When `gradient_accumulation_steps=N`:
- `_iter_steps` increments N times for each model update
- `_train_steps` increments once every N iterations
- `_train_steps = _iter_steps // gradient_accumulation_steps`

This distinction is critical for:
- **Checkpoint restoration**: Resume from `_iter_steps` to skip already-trained batches `[tunix/sft/peft_trainer.py:226-233]()`
- **Max steps enforcement**: Stop when `_train_steps >= max_steps` `[tunix/sft/peft_trainer.py:608-612]()`
- **Evaluation scheduling**: Evaluate every N `_train_steps` `[tunix/sft/peft_trainer.py:676-679]()`
- **Metrics logging**: Log at `_train_steps` granularity `[tunix/sft/peft_trainer.py:488]()`

Sources: `[tunix/sft/peft_trainer.py:216-217]()`, `[tunix/sft/peft_trainer.py:231-233]`, `[tunix/sft/peft_trainer.py:658-665]()`

---

## Training and Evaluation Step Execution

### Step Function Creation and JIT Compilation

The trainer creates and JIT-compiles step functions through the `jit_train_and_eval_step()` method (`[tunix/sft/peft_trainer.py:339-387]()`).

**Key implementation details:**
1. **Optimizer sharding**: Before JIT compilation, optimizer states are explicitly sharded via `_shard_optimizer()` to avoid double compilation `[tunix/sft/peft_trainer.py:347-363]()`.
2. **Donation strategy**: The `optimizer` argument is donated using `donate_argnames` to avoid memory copies `[tunix/sft/peft_trainer.py:384]()`.
3. **Caching**: Compiled functions are cached in `_jitted_train_step_fn` and `_jitted_eval_step_fn` `[tunix/sft/peft_trainer.py:381-386]()`.

Sources: `[tunix/sft/peft_trainer.py:339-387]()`

### Train Step Function

The `_train_step()` method executes a single training iteration (`[tunix/sft/peft_trainer.py:300-327]()`):
- When LoRA is enabled, gradients are computed only with respect to `nnx.LoRAParam` `[tunix/sft/peft_trainer.py:318]()`.
- Otherwise, gradients are computed for all `nnx.Param` `[tunix/sft/peft_trainer.py:200]()`.
- Loss functions returning auxiliary data via `has_aux=True` pass outputs to `_post_process_train_step()` `[tunix/sft/peft_trainer.py:274]`, `[tunix/sft/peft_trainer.py:393-395]()`.

Sources: `[tunix/sft/peft_trainer.py:300-327]()`

---

## Hooks System

Hooks provide extension points for customizing training behavior without modifying the trainer core.

### TrainingHooks Interface

The `TrainingHooks` abstract base class (`[tunix/sft/hooks.py:25-65]()`) defines lifecycle callbacks:

| Hook Method | Invocation Point | Parameters | Purpose |
|-------------|------------------|------------|---------|
| `on_train_start` | Before training loop begins | `train_ctx` | Initialize external systems, logging |
| `on_train_end` | After training loop completes | `train_ctx` | Cleanup, final logging |
| `on_train_step_start` | Before each training step | `train_ctx` | Pre-step profiling, synchronization |
| `on_train_step_end` | After each training step | `train_ctx, train_step, train_loss` | Log custom metrics, update progress |
| `on_eval_step_start` | Before each eval step | `train_ctx` | Pre-evaluation setup |
| `on_eval_step_end` | After eval loop completes | `train_ctx, eval_loss` | Post-evaluation processing |

Sources: `[tunix/sft/hooks.py:25-65]()`

### DataHooks Interface

The `DataHooks` abstract base class (`[tunix/sft/hooks.py:67-77]()`) enables custom data loading:
- `load_next_train_batch(train_ctx)`: Loads the next batch for training `[tunix/sft/hooks.py:70-72]()`.
- `load_next_eval_batch(train_ctx)`: Loads the next batch for evaluation `[tunix/sft/hooks.py:75-77]()`.

Sources: `[tunix/sft/hooks.py:67-78]`, `[tunix/sft/peft_trainer.py:588-603]()`

---

## Checkpoint Management and Options

Tunix integrates Orbax V1 checkpointing through `CheckpointManager` (`[tunix/sft/checkpoint_manager.py:124-150]()`) and structured options via `checkpoint_options` (`[tunix/sft/checkpoint_options.py:53-134]()`).

### Checkpoint Subsystem Architecture

```mermaid
graph TB
    Trainer["PeftTrainer"] --> CM["CheckpointManager<br/>(tunix/sft/checkpoint_manager.py)"]
    CM --> Opts["CheckpointingOptions / TunixCheckpointingOptions<br/>(tunix/sft/checkpoint_options.py)"]
    Opts --> Resolve["resolve_checkpointing_defaults()"]
    CM --> Ocp["ocp.training.Checkpointer"]
    Ocp --> Async["ocp.Context (AsyncOptions & Pathways)"]
    CM --> Save["save_checkpointables_async()"]
    CM --> Restore["maybe_restore()"]
```

Sources: `[tunix/sft/checkpoint_manager.py:124-185]`, `[tunix/sft/checkpoint_options.py:53-134]()`

### Checkpoint Options and Policies

The `checkpoint_options` module defines the `CheckpointingOptions` protocol and `TunixCheckpointingOptions` dataclass (`[tunix/sft/checkpoint_options.py:53-95]()`). 
- **`save_decision_policy`**: Determines when checkpoints are saved (e.g., `ContinuousCheckpointingPolicy` or `FixedIntervalPolicy`) `[tunix/sft/checkpoint_options.py:62-64]`, `[tunix/sft/checkpoint_options.py:104-106]()`.
- **`preservation_policy`**: Defines checkpoint retention (e.g., `LatestN(n=3)`) `[tunix/sft/checkpoint_options.py:67-69]`, `[tunix/sft/checkpoint_options.py:107]()`.
- **`enable_async_checkpointing`**: Controls asynchronous checkpointing via Orbax `[tunix/sft/checkpoint_options.py:77-79]()`.
- **`resolve_checkpointing_defaults()`**: Handles backwards compatibility for legacy v0 `CheckpointManagerOptions` (`save_interval_steps`, `max_to_keep`) and maps them to Orbax V1 policies `[tunix/sft/checkpoint_options.py:132-186]()`.

Sources: `[tunix/sft/checkpoint_options.py:1-186]`, `[tests/sft/checkpoint_options_test.py:24-111]()`

---

## Data Sharding

Data sharding distributes input batches across devices for parallel processing, complementing model parameter sharding (FSDP/TP/DP).

### `shard_input()` Function

The `shard_input()` function in `sharding_utils` (`[tunix/sft/sharding_utils.py:25-74]()`) handles data distribution across devices using the active physical mesh `[tunix/sft/sharding_utils.py:38-40]()`. It avoids redundant resharding by checking if input arrays already match the target `PartitionSpec` and mesh `[tunix/sft/sharding_utils.py:45-55]()`.

Sources: `[tunix/sft/sharding_utils.py:25-74]()`

---

## Metrics Buffering and Logging

The trainer uses a two-stage metrics collection system: buffering during gradient accumulation, then logging when model updates occur (`[tunix/sft/peft_trainer.py:108-137]()`, `[tunix/sft/peft_trainer.py:461-497]()`).

### Trainer Metrics Extension
The `Trainer` class in `tunix.rl.trainer` (`[tunix/rl/trainer.py:29-116]`) extends `PeftTrainer` to buffer and display RL-specific auxiliary metrics (e.g., `reward_mean`, `kl_divergence`) using custom aggregation callables `[tunix/rl/trainer.py:66-92]()`.

Sources: `[tunix/sft/peft_trainer.py:108-137]`, `[tunix/rl/trainer.py:29-115]()`

---

