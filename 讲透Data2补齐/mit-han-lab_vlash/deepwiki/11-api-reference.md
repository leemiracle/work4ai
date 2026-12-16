<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/vlash · page 11 API Reference · fetched 2026-11-22 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vlash/run.py](vlash/run.py)
- [vlash/train.py](vlash/train.py)

</details>



This document provides technical reference for the VLASH Python API. It covers the public interfaces, classes, and functions in the `vlash` package that developers can use for training and deploying VLA policies with asynchronous inference.

For high-level usage patterns and examples, see:
- Training guide: [Training Policies](#4)
- Inference guide: [Running Inference](#5)
- CLI documentation: [Command-Line Interface](#9)

## Module Organization

The VLASH package is organized into three primary modules:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `vlash.train` | Training pipeline implementation | `train()`, `make_vlash_dataset()`, `update_policy()`, `auto_resume()` |
| `vlash.run` | Inference execution and robot control | `run()`, `VLASHAsyncManager`, `run_loop()`, `load_and_compile_policy()` |
| `vlash.datasets` | Dataset compatibility and temporal augmentation | `VLASHDataset`, compatibility utilities |

### Module Dependency Graph

```mermaid
graph TD
    Train["vlash.train<br/>Training Pipeline"]
    Run["vlash.run<br/>Inference Pipeline"]
    Datasets["vlash.datasets<br/>Dataset Layer"]
    LoRA["vlash.lora<br/>LoRA Utilities"]
    Configs["vlash.configs<br/>Configuration Classes"]
    Factory["vlash.policies.factory<br/>Policy Factory"]
    
    Train --> Datasets
    Train --> LoRA
    Train --> Configs
    Train --> Factory
    
    Run --> Configs
    Run --> Factory
    
    Datasets --> |"inherits"| LeRobotDS["lerobot.datasets.lerobot_dataset"]
    LoRA --> |"uses"| PEFT["peft library"]
    Factory --> |"extends"| LeRobotPolicy["lerobot.policies"]
    
    CLI["CLI Entry Points<br/>vlash train<br/>vlash run"]
    CLI --> Train
    CLI --> Run
```

**Sources**: [vlash/train.py:1-596](), [vlash/run.py:1-532]()

---

## vlash.run Module

The `vlash.run` module implements real-time robot control with asynchronous inference. It provides the core infrastructure for deploying trained policies on physical robots.

### Primary Entry Point

#### `run(cfg: RunConfig)`

Main function for executing trained policies on robots with VLASH's async inference strategy.

**Location**: [vlash/run.py:463-523]()

**Parameters**:
- `cfg` (`RunConfig`): Configuration object containing robot settings, policy path, inference parameters, and control settings.

**Behavior**:
1. Validates task description is provided
2. Initializes Rerun visualization if `cfg.display_data=True`
3. Creates robot connection via `make_robot_from_config()`
4. Validates camera configuration matches policy expectations
5. Loads and optionally compiles policy
6. Executes `run_loop()` for real-time control
7. Handles cleanup on exit

**Raises**:
- `ValueError`: If `single_task` is None or placeholder value

**Example Configuration**:
```yaml
single_task: "pick up the cube"
policy:
  pretrained_path: "outputs/train/checkpoint-50000/pretrained_model"
  type: "pi0"
  compile_model: true
fps: 30
inference_overlap_steps: 4
action_quant_ratio: 1
control_time_s: 60
```

**Sources**: [vlash/run.py:463-523]()

---

### VLASHAsyncManager Class

Core class implementing asynchronous chunk-based action execution with future-state awareness.

**Location**: [vlash/run.py:57-246]()

```mermaid
classDiagram
    class VLASHAsyncManager {
        -PreTrainedPolicy policy
        -Robot robot
        -str single_task
        -int n_action_steps
        -int overlap_steps
        -ndarray current_chunk
        -Tensor next_chunk
        -int chunk_index
        -Device device
        
        +__init__(policy, robot, single_task, overlap_steps)
        +bool is_running()
        +bool should_switch_chunk()
        +bool should_launch_next_inference()
        +bool should_fetch_observation()
        +dict get_current_action()
        +Tensor launch_next_inference(observation)
        +dict get_action(observation_frame)
    }
    
    class PreTrainedPolicy {
        +predict_action_chunk(observation)
        +reset()
    }
    
    class Robot {
        +get_observation()
        +send_action(action)
    }
    
    VLASHAsyncManager --> PreTrainedPolicy
    VLASHAsyncManager --> Robot
```

#### Constructor

```python
__init__(
    policy: PreTrainedPolicy,
    robot: Robot,
    single_task: str | None,
    overlap_steps: int,
)
```

**Parameters**:
- `policy`: Trained policy for action prediction
- `robot`: Robot instance to control
- `single_task`: Task description string for language conditioning
- `overlap_steps`: Number of steps before chunk end to trigger next inference. Higher values provide more inference time but reduce prediction accuracy.

**Validation**:
- Asserts `n_action_steps >= overlap_steps`
- Asserts `overlap_steps >= 0`

**Sources**: [vlash/run.py:87-122]()

#### Core Methods

##### `get_action(observation_frame: dict) -> dict[str, float]`

Main interface called each control loop iteration. Manages chunk lifecycle and returns next action.

**Behavior**:
1. **Bootstrap** (first call): Computes first chunk synchronously
2. **Chunk transition** (`chunk_index == 0`): Transfers pre-computed next_chunk to current_chunk
3. **Async trigger** (`chunk_index == n_action_steps - overlap_steps`): Starts computing next chunk
4. **Action extraction**: Returns current action at `chunk_index`
5. **Index advancement**: Increments `chunk_index` modulo `n_action_steps`

**Returns**: Action dictionary mapping feature names to values (e.g., `{"action.joint_0": 0.5, ...}`)

**Sources**: [vlash/run.py:214-245]()

##### `launch_next_inference(observation: dict[str, np.ndarray]) -> torch.Tensor`

Computes next action chunk using policy inference with future-state awareness.

**Key Innovation**: If `current_chunk` exists, replaces `observation["observation.state"]` with the final action of the current chunk (`current_chunk[n_action_steps - 1]`). This conditions inference on where the robot *will be* when the current chunk completes, rather than where it currently is.

**Returns**: Action chunk tensor of shape `[n_action_steps, action_dim]`

**Sources**: [vlash/run.py:179-212]()

##### State Query Methods

| Method | Returns | When True |
|--------|---------|-----------|
| `is_running()` | `bool` | Manager has active or pending chunks |
| `should_switch_chunk()` | `bool` | At start of new chunk cycle (`chunk_index == 0`) |
| `should_launch_next_inference()` | `bool` | `overlap_steps` before current chunk ends |
| `should_fetch_observation()` | `bool` | Need fresh observation (not running OR launching inference) |

**Sources**: [vlash/run.py:123-160]()

---

### Async Inference Timeline

```mermaid
sequenceDiagram
    participant Loop as "Control Loop<br/>(30 Hz)"
    participant Manager as "VLASHAsyncManager"
    participant Policy as "Policy.predict_action_chunk()<br/>(GPU)"
    participant Robot as "robot.send_action()"
    
    Note over Loop,Robot: n_action_steps=32, overlap_steps=4
    
    Loop->>Manager: get_action(obs) [step 0]
    Manager->>Policy: Bootstrap: launch_next_inference(obs)
    Policy-->>Manager: Chunk 0 [actions 0-31]
    Manager-->>Loop: action[0]
    Loop->>Robot: send_action(action[0])
    
    rect rgb(240, 240, 240)
        Note over Loop,Robot: Steps 1-27: Execute from Chunk 0
        loop Actions 1-27
            Loop->>Manager: get_action(obs) [no obs fetch]
            Manager-->>Loop: action[i]
            Loop->>Robot: send_action(action[i])
        end
    end
    
    rect rgb(250, 250, 200)
        Note over Loop,Robot: Step 28: Trigger async inference
        Loop->>Manager: get_action(obs) [step 28]
        Manager->>Manager: should_launch_next_inference() = True
        Manager->>Manager: Set obs["observation.state"] = chunk0[31]
        Manager->>Policy: launch_next_inference(obs) [ASYNC]
        Note over Policy: Inference runs in parallel<br/>while actions 28-31 execute
        Manager-->>Loop: action[28]
        Loop->>Robot: send_action(action[28])
    end
    
    rect rgb(240, 240, 240)
        Note over Loop,Robot: Steps 29-31: Continue execution
        loop Actions 29-31
            Loop->>Manager: get_action(obs)
            Manager-->>Loop: action[i]
            Loop->>Robot: send_action(action[i])
        end
        Policy-->>Manager: Chunk 1 [actions 32-63]
    end
    
    rect rgb(200, 250, 200)
        Note over Loop,Robot: Step 32 (index=0): Switch chunks
        Loop->>Manager: get_action(obs) [step 32]
        Manager->>Manager: should_switch_chunk() = True
        Manager->>Manager: current_chunk = next_chunk.cpu().numpy()
        Manager-->>Loop: action[32]
        Loop->>Robot: send_action(action[32])
    end
```

**Sources**: [vlash/run.py:57-246]()

---

### Supporting Functions

#### `run_loop(...)`

Core control loop executing policy at target frequency.

**Location**: [vlash/run.py:284-365]()

**Key Parameters**:
- `fps` (`int`): Target control frequency (typically 30 Hz)
- `inference_overlap_steps` (`int`): Overlap window for async inference
- `action_quant_ratio` (`int`): Action decimation ratio (1=no decimation)
- `display_data` (`bool`): Enable Rerun visualization

**Behavior**:
1. Initializes `VLASHAsyncManager` with scaled `overlap_steps = inference_overlap_steps * action_quant_ratio`
2. Runs control loop until `control_time_s` elapsed or early exit
3. Fetches observations only when `should_fetch_observation()` returns True
4. Sends actions every `action_quant_ratio` steps (action quantization)
5. Uses `busy_wait()` to maintain precise timing

**Sources**: [vlash/run.py:284-365]()

#### `load_and_compile_policy(cfg: RunConfig) -> PreTrainedPolicy`

Loads pretrained policy and optionally compiles for optimized inference.

**Location**: [vlash/run.py:367-385]()

**Compilation**: If `cfg.policy.compile_model=True`, calls `warmup_compiled_policy()` to trigger `torch.compile()` optimization before real control begins.

**Sources**: [vlash/run.py:367-385]()

#### `validate_robot_cameras(robot: Robot, policy_config: PreTrainedConfig)`

Validates robot camera configuration matches policy expectations.

**Location**: [vlash/run.py:248-281]()

**Validation**: Ensures exact match between robot's camera names (with `observation.images.` prefix) and policy's `image_features` keys. Raises `ValueError` on mismatch.

**Sources**: [vlash/run.py:248-281]()

---

## vlash.train Module

The `vlash.train` module implements the training pipeline for VLASH policies with temporal delay augmentation and LoRA fine-tuning.

### Primary Entry Point

#### `train(cfg: VLASHTrainConfig, accelerator: Accelerator | None = None)`

Main training function orchestrating the complete training pipeline.

**Location**: [vlash/train.py:284-588]()

**Parameters**:
- `cfg` (`VLASHTrainConfig`): Training configuration with dataset, policy, optimizer, and LoRA settings
- `accelerator` (`Accelerator | None`): Optional Hugging Face Accelerator instance. Created automatically if None.

**Pipeline Stages**:

1. **Setup** ([vlash/train.py:308-346]()):
   - Auto-resume from checkpoints via `auto_resume()`
   - Initialize Accelerator for distributed training
   - Setup logging and W&B
   - Set random seed

2. **Data** ([vlash/train.py:348-359]()):
   - Create `VLASHDataset` with temporal delay augmentation
   - Main process downloads first to avoid race conditions

3. **Model** ([vlash/train.py:360-372]()):
   - Create policy via `make_policy()`
   - Apply LoRA adapters via `apply_lora()`

4. **Optimization** ([vlash/train.py:374-391]()):
   - Create optimizer and LR scheduler
   - Load checkpoint state if resuming

5. **Training Loop** ([vlash/train.py:472-574]()):
   - Gradient accumulation over `grad_accum_steps`
   - Forward/backward with mixed precision
   - Logging to console and W&B
   - Checkpointing with LoRA merging

6. **Cleanup** ([vlash/train.py:576-587]()):
   - Push to Hub if configured
   - Synchronize distributed processes

**Sources**: [vlash/train.py:284-588]()

---

### Training Pipeline Data Flow

```mermaid
graph TB
    Config["VLASHTrainConfig<br/>YAML + CLI args"]
    AutoResume["auto_resume(cfg)<br/>Check for checkpoints"]
    Dataset["make_vlash_dataset(cfg)<br/>VLASHDataset"]
    Policy["make_policy(cfg.policy, ds_meta)<br/>PreTrainedPolicy"]
    LoRA["apply_lora(cfg.lora, policy)<br/>Inject LoRA adapters"]
    Optimizer["make_optimizer_and_scheduler(cfg, policy)<br/>AdamW + CosineDecay"]
    
    LoadCheckpoint{"cfg.resume?"}
    LoadLoRA["load_lora_adapters(policy, checkpoint_path)"]
    LoadTrainState["load_training_state(checkpoint_path, optimizer, scheduler)"]
    
    DataLoader["DataLoader<br/>EpisodeAwareSampler"]
    Accelerator["accelerator.prepare()<br/>Wrap for distributed training"]
    
    TrainLoop["Training Loop<br/>for step in range(cfg.steps)"]
    GradAccum["Gradient Accumulation<br/>for micro_step in grad_accum_steps"]
    UpdatePolicy["update_policy()<br/>Forward + Backward + Step"]
    
    Checkpoint{"Save checkpoint?<br/>step % save_freq == 0"}
    MergeLoRA["clone_and_merge_lora_policy()<br/>Merge adapters into base model"]
    SaveCheckpoint["save_checkpoint()<br/>Save model + optimizer + scheduler"]
    
    Config --> AutoResume
    AutoResume --> Dataset
    Dataset --> Policy
    Policy --> LoRA
    LoRA --> Optimizer
    
    Optimizer --> LoadCheckpoint
    LoadCheckpoint -->|Yes| LoadLoRA
    LoadLoRA --> LoadTrainState
    LoadCheckpoint -->|No| DataLoader
    LoadTrainState --> DataLoader
    
    DataLoader --> Accelerator
    Accelerator --> TrainLoop
    TrainLoop --> GradAccum
    GradAccum --> UpdatePolicy
    UpdatePolicy --> GradAccum
    GradAccum --> Checkpoint
    
    Checkpoint -->|Yes + LoRA| MergeLoRA
    Checkpoint -->|Yes + No LoRA| SaveCheckpoint
    MergeLoRA --> SaveCheckpoint
    SaveCheckpoint --> TrainLoop
    Checkpoint -->|No| TrainLoop
```

**Sources**: [vlash/train.py:284-588]()

---

### Key Functions

#### `make_vlash_dataset(cfg: VLASHTrainConfig) -> VLASHDataset`

Creates dataset with temporal delay augmentation for asynchronous training.

**Location**: [vlash/train.py:76-137]()

**Temporal Delay Augmentation**:
- Given `max_delay_steps=8` and `n_action_steps=32`
- For each sample, generates random offset `offset ∈ [0, 8]`
- Returns action chunk starting at `idx + offset` instead of `idx`
- Teaches policy to handle observations that are stale by up to 8 steps

**Returns**: `VLASHDataset` instance with temporal augmentation enabled

**Sources**: [vlash/train.py:76-137]()

#### `update_policy(...) -> tuple[MetricsTracker, dict]`

Performs single training step with forward/backward pass and optimizer update.

**Location**: [vlash/train.py:140-221]()

**Parameters**:
- `train_metrics` (`MetricsTracker`): Tracks loss, grad_norm, lr
- `policy` (`PreTrainedPolicy`): Model being trained
- `batch` (`Any`): Training batch from dataloader
- `optimizer` (`Optimizer`): Parameter optimizer
- `grad_clip_norm` (`float`): Max gradient norm (0 to disable)
- `accelerator` (`Accelerator`): For mixed precision and distributed training
- `lr_scheduler`: Learning rate scheduler
- `loss_scale` (`float`): Loss scaling factor (1/grad_accum_steps)
- `do_step` (`bool`): Whether to perform optimizer step (False during accumulation)

**Behavior**:
1. Forward pass with `accelerator.autocast()` for mixed precision
2. Backward pass via `accelerator.backward()`
3. Gradient clipping (if `grad_clip_norm > 0`)
4. Optimizer step (if `do_step=True`)
5. Scheduler step (if `do_step=True`)
6. Update policy buffers (if policy has `update()` method)

**Returns**: 
- Updated `MetricsTracker` with loss, grad_norm, lr
- Output dictionary from policy's forward pass

**Sources**: [vlash/train.py:140-221]()

#### `auto_resume(cfg: VLASHTrainConfig)`

Automatically resumes training from last checkpoint if available.

**Location**: [vlash/train.py:224-282]()

**Behavior**:
1. Checks if `output_dir/checkpoints/last` exists
2. If yes:
   - Sets `cfg.resume=True`
   - Updates `--config_path` in `sys.argv` to checkpoint's config
   - Enables seamless continuation
3. If checkpoints exist but no `last` symlink: removes output_dir for fresh start
4. If output_dir exists but no checkpoints: removes output_dir for fresh start

**Sources**: [vlash/train.py:224-282]()

---

### Training Step Details

```mermaid
graph TB
    Start["Start Training Step"]
    GradAccumLoop["for micro_step in range(grad_accum_steps)"]
    
    FetchBatch["batch = next(dl_iter)<br/>Load training batch"]
    Forward["policy.forward(batch)<br/>with accelerator.autocast()"]
    ScaleLoss["loss *= (1 / grad_accum_steps)"]
    Backward["accelerator.backward(loss)"]
    
    CheckStep{"micro_step ==<br/>grad_accum_steps - 1?"}
    
    ClipGrad["accelerator.clip_grad_norm_()<br/>Clip gradients"]
    OptimStep["optimizer.step()<br/>Update parameters"]
    ZeroGrad["optimizer.zero_grad()<br/>Clear gradients"]
    SchedulerStep["lr_scheduler.step()<br/>Update learning rate"]
    PolicyUpdate["policy.update()<br/>Update internal buffers"]
    
    LogMetrics["Log: loss, grad_norm, lr"]
    CheckSave{"step % save_freq == 0?"}
    
    CheckLoRA{"LoRA enabled?"}
    MergeSave["clone_and_merge_lora_policy()<br/>Merge adapters + save"]
    DirectSave["save_checkpoint()<br/>Save directly"]
    
    UpdateSymlink["update_last_checkpoint()<br/>Update symlink"]
    
    Start --> GradAccumLoop
    GradAccumLoop --> FetchBatch
    FetchBatch --> Forward
    Forward --> ScaleLoss
    ScaleLoss --> Backward
    Backward --> CheckStep
    
    CheckStep -->|No| GradAccumLoop
    CheckStep -->|Yes| ClipGrad
    ClipGrad --> OptimStep
    OptimStep --> ZeroGrad
    ZeroGrad --> SchedulerStep
    SchedulerStep --> PolicyUpdate
    PolicyUpdate --> LogMetrics
    
    LogMetrics --> CheckSave
    CheckSave -->|No| Start
    CheckSave -->|Yes| CheckLoRA
    
    CheckLoRA -->|Yes| MergeSave
    CheckLoRA -->|No| DirectSave
    MergeSave --> UpdateSymlink
    DirectSave --> UpdateSymlink
    UpdateSymlink --> Start
```

**Sources**: [vlash/train.py:472-574]()

---

## Configuration Classes

### RunConfig

Configuration for inference execution. Defined in `vlash/configs`.

**Key Fields**:
- `policy.pretrained_path` (`str`): Path to trained model checkpoint
- `policy.type` (`str`): Policy architecture ("pi0" or "pi05")
- `policy.compile_model` (`bool`): Enable torch.compile optimization
- `single_task` (`str`): Task description for language conditioning
- `fps` (`int`): Control frequency in Hz
- `inference_overlap_steps` (`int`): Overlap window for async inference
- `action_quant_ratio` (`int`): Action decimation ratio
- `control_time_s` (`float`): Total runtime
- `display_data` (`bool`): Enable Rerun visualization

**Sources**: [vlash/run.py:463-523]()

### VLASHTrainConfig

Configuration for training pipeline. Defined in `vlash/configs/train_config.py`.

**Key Fields**:
- `dataset.repo_id` (`str`): Hugging Face dataset identifier
- `policy.type` (`str`): Policy architecture
- `max_delay_steps` (`int`): Temporal delay augmentation range [0, max_delay_steps]
- `lora.enable` (`bool`): Enable LoRA fine-tuning
- `lora.rank` (`int`): LoRA rank (typically 16)
- `lora.alpha` (`int`): LoRA alpha scaling (typically 16)
- `batch_size` (`int`): Per-device batch size
- `grad_accum_steps` (`int`): Gradient accumulation steps
- `steps` (`int`): Total training steps
- `save_freq` (`int`): Checkpoint frequency
- `wandb.enable` (`bool`): Enable W&B logging

**Sources**: [vlash/train.py:76-137]()

---

## Code Entity to Natural Language Mapping

The following table maps VLASH concepts to their concrete code implementations:

| Concept | Code Entity | Location |
|---------|-------------|----------|
| **Async Inference Manager** | `VLASHAsyncManager` class | [vlash/run.py:57-246]() |
| **Current executing chunk** | `VLASHAsyncManager.current_chunk` | [vlash/run.py:111]() |
| **Pre-computed next chunk** | `VLASHAsyncManager.next_chunk` | [vlash/run.py:112]() |
| **Chunk transition trigger** | `should_switch_chunk()` method | [vlash/run.py:131-137]() |
| **Async inference trigger** | `should_launch_next_inference()` method | [vlash/run.py:139-148]() |
| **Future-state awareness** | `launch_next_inference()` line 195-197 | [vlash/run.py:195-197]() |
| **Temporal delay augmentation** | `VLASHDataset.max_delay_steps` | Referenced in [vlash/train.py:128]() |
| **LoRA adapter application** | `apply_lora(cfg.lora, policy)` | [vlash/train.py:370]() |
| **LoRA adapter merging** | `clone_and_merge_lora_policy()` | [vlash/train.py:541-545]() |
| **Gradient accumulation** | Loop at [vlash/train.py:478-500]() | [vlash/train.py:478-500]() |
| **Action quantization** | `action_quant_ratio` parameter | [vlash/run.py:292]() |
| **Control loop** | `run_loop()` function | [vlash/run.py:284-365]() |
| **Training step** | `update_policy()` function | [vlash/train.py:140-221]() |
| **Auto-resume** | `auto_resume(cfg)` function | [vlash/train.py:224-282]() |

**Sources**: [vlash/run.py:1-532](), [vlash/train.py:1-596]()

---

## Method Call Patterns

### Typical Inference Usage

```python
# 1. Load policy
policy = load_and_compile_policy(cfg)

# 2. Create robot
robot = make_robot_from_config(cfg.robot)
robot.connect()

# 3. Initialize async manager
manager = VLASHAsyncManager(
    policy=policy,
    robot=robot,
    single_task="pick up the cube",
    overlap_steps=4,
)

# 4. Control loop
while True:
    # Fetch observation when needed
    if manager.should_fetch_observation():
        observation = robot.get_observation()
        observation_frame = build_dataset_frame(features, observation, prefix="observation")
    
    # Get action (handles async logic internally)
    action = manager.get_action(observation_frame)
    
    # Send to robot
    robot.send_action(action)
```

**Sources**: [vlash/run.py:284-365](), [vlash/run.py:463-523]()

### Typical Training Usage

```python
# 1. Create configuration
cfg = VLASHTrainConfig.from_yaml("examples/train/pi05/async_lora.yaml")

# 2. Create dataset with temporal augmentation
dataset = make_vlash_dataset(cfg)  # Uses max_delay_steps from cfg

# 3. Create policy and apply LoRA
policy = make_policy(cfg.policy, dataset.meta)
apply_lora(cfg.lora, policy)

# 4. Create optimizer
optimizer, scheduler = make_optimizer_and_scheduler(cfg, policy)

# 5. Training loop with gradient accumulation
for step in range(cfg.steps):
    for micro_step in range(cfg.grad_accum_steps):
        batch = next(dataloader)
        update_policy(
            train_metrics,
            policy,
            batch,
            optimizer,
            cfg.optimizer.grad_clip_norm,
            accelerator,
            lr_scheduler=scheduler if micro_step == cfg.grad_accum_steps - 1 else None,
            loss_scale=1.0 / cfg.grad_accum_steps,
            do_step=(micro_step == cfg.grad_accum_steps - 1),
        )
    
    # Checkpoint with LoRA merging
    if step % cfg.save_freq == 0:
        merged_policy = clone_and_merge_lora_policy(policy, cfg.lora)
        save_checkpoint(checkpoint_dir, step, cfg, merged_policy, optimizer, scheduler)
```

**Sources**: [vlash/train.py:284-588]()

---

## Sub-Module References

For detailed documentation of specific modules:
- Training API details: [vlash.train module](#11.1)
- Inference API details: [vlash.run module](#11.2)
- Dataset API details: [vlash.datasets module](#11.3)

---

