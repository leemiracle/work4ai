<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vmoe · page 4 Training System · fetched 2026-11-24 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/data/input_pipeline.py](vmoe/data/input_pipeline.py)
- [vmoe/data/pp_ops.py](vmoe/data/pp_ops.py)
- [vmoe/data/pp_ops_test.py](vmoe/data/pp_ops_test.py)
- [vmoe/train/trainer.py](vmoe/train/trainer.py)

</details>



## Purpose and Scope

This document provides an overview of the VMoE training system, which orchestrates the complete training lifecycle from data loading through model updates to checkpointing. The training system integrates multiple subsystems to enable efficient distributed training of Mixture of Experts vision models.

This page covers:
- High-level training architecture and orchestration
- Core training components and their interactions
- Data pipeline integration
- Training enhancement mechanisms

For detailed information about specific subsystems, see:
- **Training Loop and Orchestration** ([4.1](#4.1)) - Detailed documentation of `train_and_evaluate`, `TrainState`, optimization steps, and periodic actions
- **Data Pipeline** ([4.2](#4.2)) - Comprehensive guide to dataset loading, preprocessing operations, and the declarative process string DSL
- **Training Enhancements** ([4.3](#4.3)) - Documentation of mixup augmentation, adversarial training, and gradient accumulation
- **Model Architecture** ([3](#3)) - Details about the VisionTransformerMoe model
- **Distributed Computing** ([5](#5)) - Information about mesh management and SPMD execution
- **Checkpoint Management** ([6](#6)) - Checkpoint saving, loading, and initialization

## System Architecture

The training system is centered around the `train_and_evaluate` function in [vmoe/train/trainer.py:689-841](), which orchestrates all training activities. The following diagram shows the high-level architecture:

```mermaid
graph TB
    subgraph "Configuration"
        Config["ml_collections.ConfigDict"]
    end
    
    subgraph "Initialization Phase"
        GetDatasets["get_datasets()"]
        CreateModel["create_flax_model()"]
        MakeCreateFn["make_create_train_state_fn()"]
        RestoreCreate["restore_or_create_train_state()"]
    end
    
    subgraph "Training Components"
        TrainState["TrainState<br/>params, opt_state, rngs"]
        TrainStepFn["train_step_fn<br/>core update logic"]
        TrainStepPjit["train_step_pjit<br/>compiled pjit version"]
    end
    
    subgraph "Data System"
        TrainDataset["Training Dataset Iterator"]
        EvalDatasets["Evaluation Dataset Iterators"]
    end
    
    subgraph "Periodic Actions"
        ProgressHook["ReportProgress"]
        ProfileHook["ProfileAction"]
        EvalHook["EvaluateMultipleDatasets"]
        FewshotHook["FewShotPeriodicAction"]
        CkptSave["save_checkpoint()"]
    end
    
    subgraph "Enhancements"
        Mixup["wrap_train_step_with_mixup()"]
        Adversarial["wrap_train_step_with_adversarial_attack()"]
        GradAccum["accumulate_gradients_and_metrics()"]
    end
    
    Config --> GetDatasets
    Config --> CreateModel
    Config --> MakeCreateFn
    Config --> RestoreCreate
    
    GetDatasets --> TrainDataset
    GetDatasets --> EvalDatasets
    CreateModel --> MakeCreateFn
    MakeCreateFn --> RestoreCreate
    RestoreCreate --> TrainState
    
    TrainState --> TrainStepFn
    Mixup -.wraps.-> TrainStepFn
    Adversarial -.wraps.-> TrainStepFn
    GradAccum -.used by.-> TrainStepFn
    
    TrainStepFn --> TrainStepPjit
    
    TrainDataset --> TrainStepPjit
    TrainStepPjit --> TrainState
    
    TrainState --> ProgressHook
    TrainState --> ProfileHook
    TrainState --> EvalHook
    TrainState --> FewshotHook
    TrainState --> CkptSave
    
    EvalDatasets --> EvalHook
    EvalDatasets --> FewshotHook
```

**Sources:** [vmoe/train/trainer.py:689-841]()

## Core Training Components

### The train_and_evaluate Function

The `train_and_evaluate` function is the main entry point for training. It coordinates initialization, training loop execution, evaluation, and checkpointing.

**Key responsibilities:**
1. Load and validate datasets
2. Create or restore `TrainState`
3. Set up the training step function with optional enhancements
4. Compile the training step with `pjit`
5. Execute the training loop
6. Trigger periodic actions (evaluation, checkpointing, profiling)

**Function signature:**
```python
def train_and_evaluate(
    config: ml_collections.ConfigDict,
    workdir: str,
    mesh: Mesh,
    writer: metric_writers.MetricWriter
)
```

The function flow is illustrated in the following diagram:

```mermaid
graph TD
    Start["train_and_evaluate() called"]
    
    LoadData["Load datasets via get_datasets()"]
    ValidateTrain["Validate 'train' variant exists"]
    ComputeSteps["Compute train_steps and train_epochs"]
    
    CreateCkptMgr["Create CheckpointManager"]
    CreateInitFn["Create train_state_initialize_fn via<br/>make_create_train_state_fn()"]
    RestoreState["Restore or create TrainState via<br/>restore_or_create_train_state()"]
    
    GetIterator["Get dataset iterator with prefetching"]
    GetLossFn["Get loss functions via get_loss_fn()"]
    CreateSummarizer["Create TreeSummarizer (optional)"]
    
    CreateTrainStep["Create train_step_fn with partial()"]
    
    WrapAdversarial{"Adversarial<br/>enabled?"}
    ApplyAdversarial["Wrap with wrap_train_step_with_adversarial_attack()"]
    
    WrapMixup{"Mixup<br/>enabled?"}
    ApplyMixup["Wrap with wrap_train_step_with_mixup()"]
    
    CreatePjit["Create train_step_pjit with pjit()"]
    Compile["Explicitly compile train_step_pjit"]
    ReportCompile["Report compilation metrics"]
    
    SetupHooks["Setup periodic hooks:<br/>profile, progress, evaluation, fewshot"]
    
    SaveInit{"Init step == 0<br/>and no ckpt?"}
    SaveInitCkpt["Save initial checkpoint"]
    
    TrainLoop["Training Loop<br/>for step in range(init_step+1, train_steps+1)"]
    ExecuteStep["Execute train_step_pjit(state, images, labels)"]
    UpdateState["Update TrainState"]
    ReportProgress["Call progress_hook()"]
    SaveCkpt["Call save_checkpoint() (periodic)"]
    RunEval["Call evaluation_hook() (periodic)"]
    RunFewshot["Call fewshot_hook() (periodic)"]
    
    WaitCkpt["Wait for checkpoints to finish"]
    SaveFinal{"Final step saved?"}
    SaveFinalCkpt["Force save final checkpoint"]
    
    Sync["Sync devices"]
    End["Training completed"]
    
    Start --> LoadData
    LoadData --> ValidateTrain
    ValidateTrain --> ComputeSteps
    ComputeSteps --> CreateCkptMgr
    CreateCkptMgr --> CreateInitFn
    CreateInitFn --> RestoreState
    RestoreState --> GetIterator
    GetIterator --> GetLossFn
    GetLossFn --> CreateSummarizer
    CreateSummarizer --> CreateTrainStep
    CreateTrainStep --> WrapAdversarial
    
    WrapAdversarial -->|Yes| ApplyAdversarial
    WrapAdversarial -->|No| WrapMixup
    ApplyAdversarial --> WrapMixup
    
    WrapMixup -->|Yes| ApplyMixup
    WrapMixup -->|No| CreatePjit
    ApplyMixup --> CreatePjit
    
    CreatePjit --> Compile
    Compile --> ReportCompile
    ReportCompile --> SetupHooks
    SetupHooks --> SaveInit
    
    SaveInit -->|Yes| SaveInitCkpt
    SaveInit -->|No| TrainLoop
    SaveInitCkpt --> TrainLoop
    
    TrainLoop --> ExecuteStep
    ExecuteStep --> UpdateState
    UpdateState --> ReportProgress
    ReportProgress --> SaveCkpt
    SaveCkpt --> RunEval
    RunEval --> RunFewshot
    RunFewshot --> TrainLoop
    
    TrainLoop -->|Complete| WaitCkpt
    WaitCkpt --> SaveFinal
    
    SaveFinal -->|No| SaveFinalCkpt
    SaveFinal -->|Yes| Sync
    SaveFinalCkpt --> Sync
    
    Sync --> End
```

**Sources:** [vmoe/train/trainer.py:689-841]()

### TrainState

The `TrainState` object encapsulates all training state, including model parameters, optimizer state, and PRNG keys. It is defined in `vmoe/train/train_state.py` and extends `flax.training.train_state.TrainState`.

**Key attributes:**
- `params`: Model parameters (PyTree)
- `opt_state`: Optimizer state
- `rngs`: Dictionary of PRNG keys for different purposes
- `step`: Current training step
- `apply_fn`: Model's apply function
- `tx`: Optax optimizer (GradientTransformation)

**Creation flow:**

```mermaid
graph LR
    Config["Configuration"]
    Model["Flax Model"]
    Optimizer["Optimizer Config"]
    InputShapes["Input Shapes/Dtypes"]
    
    MakeFn["make_create_train_state_fn()"]
    InitFn["initialize() closure"]
    
    InitModel["model.init() with random inputs"]
    Variables["Variables (params, etc)"]
    CreateState["TrainState.create()"]
    
    NewState["TrainState instance"]
    
    Config --> MakeFn
    Model --> MakeFn
    Optimizer --> MakeFn
    InputShapes --> MakeFn
    
    MakeFn --> InitFn
    
    InitFn --> InitModel
    InitModel --> Variables
    Variables --> CreateState
    CreateState --> NewState
```

**Sources:** [vmoe/train/trainer.py:331-368]()

### The train_step Function

The `train_step` function performs a single optimization step. It computes gradients, applies them to parameters, and returns updated state and metrics.

**Function signature:**
```python
def train_step(
    state: TrainState,
    images: Array,
    labels: Array,
    loss_fn: Callable[[Array, Array], Array],
    microsteps: Optional[int] = None,
    summarizer: Optional[TreeSummarizer] = None,
) -> Tuple[TrainState, Mapping[str, Any]]
```

**Internal structure:**

```mermaid
graph TD
    Input["train_step() called<br/>state, images, labels"]
    
    DefineGrad["Define compute_grads_and_metrics()<br/>with @jax.grad(has_aux=True)"]
    
    SplitRngs["Split RNGs for next step"]
    ApplyFn["Call state.apply_fn() for forward pass"]
    GetMetrics["Extract metrics from model"]
    ComputeLoss["Compute main_loss via loss_fn()"]
    TotalLoss["Compute total_loss = main_loss + auxiliary_loss"]
    ReturnGrad["Return (total_loss, (next_rngs, metrics))"]
    
    WrapMicrosteps{"microsteps > 1?"}
    WrapFn["Wrap with accumulate_gradients_and_metrics()"]
    
    CallCompute["Call compute_grads_and_metrics()"]
    Grads["Receive grads and metrics"]
    
    ApplyGrads["Call state.apply_gradients_and_compute_global_norms()"]
    UpdatedState["Receive updated state and global_norms"]
    
    AddNorms["Add global_norm/* metrics"]
    
    CheckSummarizer{"summarizer<br/>exists?"}
    SummarizeArrays["Summarize arrays in state/gradients"]
    
    Return["Return (state, metrics)"]
    
    Input --> DefineGrad
    
    DefineGrad --> SplitRngs
    SplitRngs --> ApplyFn
    ApplyFn --> GetMetrics
    GetMetrics --> ComputeLoss
    ComputeLoss --> TotalLoss
    TotalLoss --> ReturnGrad
    
    ReturnGrad --> WrapMicrosteps
    
    WrapMicrosteps -->|Yes| WrapFn
    WrapMicrosteps -->|No| CallCompute
    WrapFn --> CallCompute
    
    CallCompute --> Grads
    Grads --> ApplyGrads
    ApplyGrads --> UpdatedState
    UpdatedState --> AddNorms
    AddNorms --> CheckSummarizer
    
    CheckSummarizer -->|Yes| SummarizeArrays
    CheckSummarizer -->|No| Return
    SummarizeArrays --> Return
```

**Sources:** [vmoe/train/trainer.py:650-687]()

## Data Pipeline Integration

The training system integrates with the data pipeline to load and preprocess training and evaluation data.

### Dataset Loading

Datasets are loaded through the `get_datasets` function, which returns a dictionary mapping variant names (e.g., "train", "validation") to `DatasetIterator` objects.

**Key functions:**
- `get_datasets(config)` - Returns dictionary of iterators for all variants ([vmoe/data/input_pipeline.py:41-52]())
- `get_dataset(variant, name, split, batch_size, process, ...)` - Returns a single dataset iterator ([vmoe/data/input_pipeline.py:55-151]())
- `get_data_process_fn(process_str)` - Converts processing string to function ([vmoe/data/input_pipeline.py:166-182]())

### Processing String DSL

The data pipeline uses a declarative mini-language to specify preprocessing operations:

```
"decode|resize(224)|flip_lr|value_range(-1, 1)|onehot(1000)|keep('image', 'labels')"
```

The processing string is parsed and composed into a single function that transforms data dictionaries.

**Common operations** (from `vmoe/data/pp_ops.py`):

| Operation | Description | Example |
|-----------|-------------|---------|
| `decode` | Decode image from bytes | `decode(channels=3)` |
| `decode_jpeg_and_inception_crop` | Decode JPEG and apply inception crop | `decode_jpeg_and_inception_crop(224)` |
| `resize` | Resize image | `resize(224)` or `resize([224, 224])` |
| `resize_small` | Resize smaller dimension | `resize_small(256)` |
| `central_crop` | Central crop | `central_crop(224)` |
| `inception_crop` | Random inception-style crop | `inception_crop(224)` |
| `flip_lr` | Random horizontal flip | `flip_lr()` |
| `value_range` | Normalize value range | `value_range(-1, 1)` |
| `onehot` | One-hot encode labels | `onehot(1000)` |
| `randaug` | RandAugment | `randaug(num_layers=2, magnitude=10)` |
| `keep` | Keep only specified keys | `keep('image', 'labels')` |
| `copy` | Copy value to new key | `copy('image', 'image_orig')` |
| `flatten` | Flatten dictionary keys | `flatten()` |

### Training vs Evaluation Pipelines

The data pipeline creates different processing paths for training and evaluation variants:

| Aspect | Training | Evaluation |
|--------|----------|------------|
| **Repeat** | `data.repeat()` - infinite loop | No repeat - single pass |
| **Shuffle** | `data.shuffle(buffer_size)` | No shuffle - deterministic order |
| **Fake Examples** | Not added | Added to ensure even batch distribution |
| **VALID_KEY** | Not included | Included to mark real vs fake examples |
| **Caching** | Optional | Optional |

**Sources:** [vmoe/data/input_pipeline.py:55-151](), [vmoe/data/pp_ops.py:1-434]()

## Training Enhancements

The training system supports several optional enhancements that wrap the core `train_step` function. These are configured through the main config and applied conditionally.

### Enhancement Architecture

```mermaid
graph LR
    BaseStep["train_step<br/>(base function)"]
    
    Microsteps["accumulate_gradients_and_metrics()<br/>(if microsteps > 1)"]
    
    Adversarial["wrap_train_step_with_adversarial_attack()<br/>(if adversarial config exists)"]
    
    Mixup["wrap_train_step_with_mixup()<br/>(if mixup config exists)"]
    
    Pjit["pjit()<br/>(compilation)"]
    
    Final["train_step_pjit<br/>(compiled function)"]
    
    BaseStep --> Microsteps
    Microsteps -.wraps gradient computation.-> BaseStep
    
    BaseStep --> Adversarial
    Adversarial -.wraps entire step.-> BaseStep
    
    Adversarial --> Mixup
    Mixup -.wraps entire step.-> Adversarial
    
    Mixup --> Pjit
    Pjit --> Final
```

### Gradient Accumulation (Microsteps)

The `accumulate_gradients_and_metrics` function enables gradient accumulation across multiple micro-batches. This is useful when the desired batch size is too large to fit in memory.

**Key mechanism:**
1. Split input batch into `microsteps` chunks
2. Compute gradients and metrics for each chunk
3. Sum gradients and metrics across chunks
4. Average the accumulated values

**Configuration:**
```python
config.microsteps = 4  # Accumulate gradients over 4 micro-batches
```

**Sources:** [vmoe/train/trainer.py:76-131]()

### Mixup Augmentation

The `wrap_train_step_with_mixup` function applies mixup augmentation, which creates synthetic training examples by linearly interpolating between pairs of examples.

**Key parameters:**
- `concentration`: Dirichlet concentration parameter (alpha)
- `granularity`: "batch", "device", or "example" level mixing
- `size`: Number of examples to mix (typically 2)

**Requires:** A PRNGKey named "mixup" in `TrainState.rngs`

**Sources:** [vmoe/train/trainer.py:891-970](), [vmoe/train/trainer.py:558-637]()

### Adversarial Training

The `wrap_train_step_with_adversarial_attack` function performs adversarial training using Projected Gradient Descent (PGD) attacks.

**Key parameters:**
- `max_epsilon`: Maximum perturbation per pixel
- `num_updates`: Number of PGD iterations
- `attack_auxiliary_loss`: Whether to attack the MoE auxiliary loss

**Mechanism:**
1. Before each training step, generate adversarial examples
2. Apply PGD to maximize the loss
3. Train on the adversarial examples

**Sources:** [vmoe/train/trainer.py:843-888]()

## Loss Functions and Metrics

The training system supports multiple loss functions through the `get_loss_fn` function:

| Loss Type | Training Loss | Evaluation Loss | Use Case |
|-----------|---------------|-----------------|----------|
| `softmax_xent` | `optax.softmax_cross_entropy` | `optax.softmax_cross_entropy` | Standard classification |
| `sigmoid_xent` | Binary cross-entropy | Binary cross-entropy | Multi-label classification |
| `ensemble_softmax_xent` | Ensemble training loss | Ensemble eval loss | Ensemble models |
| `ensemble_sigmoid_xent` | Ensemble binary CE | Ensemble binary CE | Ensemble multi-label |

**Returned tuple:**
```python
train_loss_fn, eval_loss_fn, label_pred_fn = get_loss_fn(name="softmax_xent")
```

**Sources:** [vmoe/train/trainer.py:443-479]()

## Checkpoint Management Integration

The training system creates and manages checkpoints through the `create_checkpoint_manager` function, which returns an `orbax.checkpoint.CheckpointManager`.

**Checkpoint contents:**
- `state`: The complete `TrainState` object
- `dataset_iterator`: Metadata including `last_seen_index` for resuming

**Configuration parameters:**
- `every_steps`: Save checkpoint every N steps
- `keep_last`: Maximum number of checkpoints to keep
- `keep_steps_multiple_of`: Keep checkpoints at multiples of this value
- `wait_seconds`: Timeout for async checkpoint operations

**Checkpoint locations:**
- Directory: `{workdir}/ckpt/`
- Format: `{workdir}/ckpt/{step}/`

**Sources:** [vmoe/train/trainer.py:134-165]()

## Periodic Actions and Hooks

The training system executes periodic actions throughout training using the CLU library's `PeriodicAction` framework.

### Hook Types

```mermaid
graph TB
    TrainLoop["Training Loop"]
    
    subgraph "Reporting"
        Progress["ReportProgress<br/>Report training metrics"]
        Profile["ProfileAction<br/>Performance profiling"]
    end
    
    subgraph "Evaluation"
        MultiDataset["EvaluateMultipleDatasets<br/>Standard evaluation"]
        Fewshot["FewShotPeriodicAction<br/>Few-shot evaluation"]
    end
    
    subgraph "Persistence"
        Checkpoint["save_checkpoint<br/>Save TrainState"]
    end
    
    TrainLoop --> Progress
    TrainLoop --> Profile
    TrainLoop --> MultiDataset
    TrainLoop --> Fewshot
    TrainLoop --> Checkpoint
    
    Progress -.writes to.-> Writer["MetricWriter"]
    MultiDataset -.writes to.-> Writer
    Fewshot -.writes to.-> Writer
```

### Hook Creation Functions

| Function | Purpose | Configuration |
|----------|---------|---------------|
| `create_progress_hook` | Create progress reporting hook | `config.report_progress` |
| `create_profile_hook` | Create profiling hook | `config.profile` |
| `create_evaluation_hook` | Create multi-dataset evaluation hook | `config.evaluate` |
| `create_fewshot_hook` | Create few-shot evaluation hook | `config.fewshot` |

**Common pattern:**
All hooks support an `on_steps` parameter that specifies when they should execute. By default, they run on the first and last training steps.

**Sources:** [vmoe/train/trainer.py:168-261]()

## PRNG Key Management

The training system maintains multiple PRNG keys for different sources of randomness:

**Standard keys:**
- `params`: Used for parameter initialization (consumed during `model.init`)
- `dropout`: Used for dropout layers (if present)

**Optional keys (configured via `config.extra_rng_keys`):**
- `mixup`: Required for mixup augmentation
- `gating`: Used by MoE router layers
- Other model-specific keys

**Key splitting:**
PRNG keys are automatically split and updated after each forward pass using `utils.tree_rngs_split`, ensuring that each step uses unique random values.

**Sources:** [vmoe/train/trainer.py:331-368](), [vmoe/train/trainer.py:650-687]()

## Distributed Training Integration

The training system integrates with the distributed computing infrastructure through several mechanisms:

### Mesh Context

The `train_and_evaluate` function receives a `Mesh` object that defines the logical device layout. This mesh is used throughout training for:
- Device prefetching of data
- Sharding specifications in `pjit`
- Checkpoint restoration with correct sharding

### Compilation with pjit

The training step is compiled using `pjit` to enable efficient distributed execution:

```python
train_step_pjit = pjit.pjit(
    fun=train_step_fn,
    out_shardings=(
        jax.tree_util.tree_map(lambda x: x.sharding, train_state),
        None,  # metrics are not sharded
    ),
    donate_argnums=(0, 1, 2),  # donate state, images, labels
)
```

The `out_shardings` specification ensures that the updated `TrainState` maintains the same sharding as the input state.

### Explicit Compilation

The training step is explicitly compiled before the training loop to measure and report compilation time:

```python
train_step_pjit = train_step_pjit.lower(
    train_state,
    dataset_element_shape_dtype['image'],
    dataset_element_shape_dtype['labels']
).compile()
```

**Sources:** [vmoe/train/trainer.py:753-821]()

## Utility Functions

### Configuration Utilities

| Function | Purpose |
|----------|---------|
| `override_base_config` | Merge base config with overrides |
| `create_flax_model` | Instantiate Flax model from config |
| `get_train_steps_and_epochs` | Convert between steps and epochs |

### Initialization Utilities

| Function | Purpose |
|----------|---------|
| `make_create_train_state_fn` | Create factory function for TrainState |
| `create_or_reuse_train_state` | Partially initialize TrainState |
| `restore_or_create_train_state` | Restore from checkpoint or create new |

### Training Utilities

| Function | Purpose |
|----------|---------|
| `make_train_cost_fn` | Compute training cost metrics (FLOPs, device-seconds) |
| `create_tree_summarizer` | Create array summarizer for gradient monitoring |
| `get_dataset_iterator` | Wrap dataset with device prefetching |

**Sources:** [vmoe/train/trainer.py:233-261](), [vmoe/train/trainer.py:272-320](), [vmoe/train/trainer.py:482-556]()

## Configuration Schema

The training system expects a configuration with the following structure:

```python
config = ml_collections.ConfigDict({
    # Dataset configuration
    'dataset': {
        'train': {...},      # Training dataset config
        'validation': {...}, # Validation dataset config
        # Additional variants as needed
    },
    
    # Model configuration
    'model': {
        'name': 'VisionTransformerMoe',  # Model class name
        # Model-specific parameters
    },
    
    # Optimizer configuration
    'optimizer': {
        'name': 'adam',
        'learning_rate': {...},
        # Optimizer-specific parameters
    },
    
    # Training duration (specify one)
    'train_steps': 10000,      # Number of steps
    # OR
    'train_epochs': 100,        # Number of epochs
    
    # Loss function
    'loss': {
        'name': 'softmax_xent',
        # Loss-specific parameters
    },
    
    # Distributed training
    'params_axis_resources': [...],  # Sharding specifications
    
    # Optional: Training enhancements
    'microsteps': 4,           # Gradient accumulation
    'mixup': {                 # Mixup augmentation
        'concentration': 0.2,
        'granularity': 'device',
        'size': 2,
    },
    'adversarial': {           # Adversarial training
        'max_epsilon': 0.1,
        'num_updates': 7,
        'attack_auxiliary_loss': False,
    },
    
    # Optional: Monitoring and evaluation
    'report_progress': {...},
    'profile': {...},
    'evaluate': {...},
    'fewshot': {...},
    
    # Optional: Checkpointing
    'save_checkpoint': {
        'every_steps': 1000,
        'keep_last': 5,
    },
    
    # Optional: Initialization from checkpoint
    'initialization': {
        'name': 'initialize_from_vmoe',
        'checkpoint_path': '/path/to/checkpoint',
        # Initialization-specific parameters
    },
    
    # Optional: Additional PRNG keys
    'extra_rng_keys': ['mixup', 'gating'],
    
    # Random seed
    'seed': 0,
})
```

**Sources:** [vmoe/train/trainer.py:689-841]()

---

