<!-- source: DeepWiki mcp.deepwiki.com · repo mosaicml/llm-foundry · page 4 Training · fetched 2026-11-28 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/command_utils/train.py](llmfoundry/command_utils/train.py)
- [llmfoundry/utils/builders.py](llmfoundry/utils/builders.py)
- [llmfoundry/utils/config_utils.py](llmfoundry/utils/config_utils.py)
- [scripts/eval/eval.py](scripts/eval/eval.py)
- [scripts/train/train.py](scripts/train/train.py)
- [tests/utils/test_builders.py](tests/utils/test_builders.py)
- [tests/utils/test_mlflow_logging.py](tests/utils/test_mlflow_logging.py)

</details>



## Overview

This page provides an overview of the LLM Foundry training system, which orchestrates the end-to-end process of training and evaluating large language models. The training system handles configuration parsing, component construction, distributed training setup, and execution of the training loop using the [Composer](https://github.com/mosaicml/composer) framework.

**Scope**: This page covers the overall training architecture, configuration system, component builders, and training execution flow. For specific subsections:
- For detailed training configuration and YAML structure, see [Training Configuration and Workflows](#4.1)
- For distributed training setup (FSDP, TP), see [Distributed Training with FSDP](#4.2)
- For callbacks and monitoring, see [Callbacks and Monitoring](#4.3)
- For the registry and builder system details, see [Component Builders and Registry System](#4.4)
- For evaluation specifics, see [Evaluation System](#5.1)
- For data pipeline details, see [Data Processing](#2)

## Training Pipeline Overview

The training system follows a structured pipeline from configuration to trained model:

```mermaid
graph TB
    YAMLConfig["YAML Configuration File"]
    EntryPoint["scripts/train/train.py<br/>train_from_yaml()"]
    ConfigParse["llmfoundry/command_utils/train.py<br/>make_dataclass_and_log_config()"]
    TrainConfig["TrainConfig Dataclass"]
    Validate["validate_config()"]
    
    BuildPhase["Component Building Phase"]
    BuildTokenizer["build_tokenizer()"]
    BuildModel["build_composer_model()"]
    BuildOptim["build_optimizer()"]
    BuildSched["build_scheduler()"]
    BuildCallbacks["build_callback()"]
    BuildLoggers["build_logger()"]
    BuildDataloaders["build_dataloader()"]
    
    InitContext["process_init_device()<br/>FSDP/TP Context"]
    
    CreateTrainer["Composer Trainer<br/>Construction"]
    
    Execute["trainer.fit()<br/>Training Execution"]
    
    YAMLConfig --> EntryPoint
    EntryPoint --> ConfigParse
    ConfigParse --> TrainConfig
    TrainConfig --> Validate
    Validate --> BuildPhase
    
    BuildPhase --> BuildTokenizer
    BuildPhase --> InitContext
    BuildPhase --> BuildModel
    BuildPhase --> BuildOptim
    BuildPhase --> BuildSched
    BuildPhase --> BuildCallbacks
    BuildPhase --> BuildLoggers
    BuildPhase --> BuildDataloaders
    
    BuildTokenizer --> BuildModel
    BuildTokenizer --> BuildDataloaders
    InitContext --> BuildModel
    
    BuildModel --> CreateTrainer
    BuildOptim --> CreateTrainer
    BuildSched --> CreateTrainer
    BuildCallbacks --> CreateTrainer
    BuildLoggers --> CreateTrainer
    BuildDataloaders --> CreateTrainer
    
    CreateTrainer --> Execute
```

**Sources**: [scripts/train/train.py:1-10](), [llmfoundry/command_utils/train.py:211-667]()

## Configuration System

Training is configured through YAML files that are parsed into a type-safe `TrainConfig` dataclass.

### TrainConfig Dataclass

The `TrainConfig` dataclass defines all training parameters with type annotations:

```mermaid
classDiagram
    class TrainConfig {
        +dict model
        +dict tokenizer
        +dict optimizer
        +dict scheduler
        +dict train_loader
        +Union[int, float] device_train_batch_size
        +Union[int, float] device_eval_batch_size
        +Union[int, str] max_duration
        +int max_seq_len
        +int seed
        +str precision
        +dict fsdp_config
        +dict tp_config
        +dict eval_loader
        +list icl_tasks
        +dict callbacks
        +dict loggers
        +str save_folder
        +Union[str, int] save_interval
        +str load_path
        +int n_gpus
        +Union[str, int] device_train_grad_accum
    }
    
    class ConfigUtils {
        +make_dataclass_and_log_config()
        +update_batch_size_info()
        +process_init_device()
        +validate_config()
    }
    
    ConfigUtils --> TrainConfig: creates
```

**Key Configuration Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `model` | dict | Model architecture and initialization config |
| `tokenizer` | dict | Tokenizer name and kwargs |
| `optimizer` | dict | Optimizer name and hyperparameters |
| `scheduler` | dict | Learning rate scheduler config |
| `train_loader` | dict | Training data loader configuration |
| `device_train_batch_size` | int/float | Per-device batch size |
| `max_duration` | int/str | Training duration (e.g., "10ep", "1000ba") |
| `fsdp_config` | dict | FSDP distributed training settings |
| `callbacks` | dict | Dictionary of callback configurations |
| `save_folder` | str | Checkpoint save directory |

**Sources**: [llmfoundry/utils/config_utils.py:98-203]()

### Configuration Parsing Flow

```mermaid
sequenceDiagram
    participant YAML as YAML File
    participant Entry as train_from_yaml()
    participant OmegaConf
    participant Parser as make_dataclass_and_log_config()
    participant Transforms as Config Transforms
    participant DataClass as TrainConfig
    participant Validator as validate_config()
    
    YAML->>Entry: Read YAML file
    Entry->>OmegaConf: om.load()
    Entry->>OmegaConf: Merge CLI overrides
    Entry->>Parser: Pass DictConfig
    Parser->>Parser: Flatten union types
    Parser->>Transforms: apply_transforms_to_config()
    Transforms->>Parser: Transformed config
    Parser->>DataClass: Create structured config
    DataClass->>Parser: Type-checked config
    Parser->>Validator: validate_config()
    Validator->>Validator: Check model/dataloader compatibility
```

The configuration pipeline uses OmegaConf to load and merge YAML configs with CLI overrides, then converts to a type-safe dataclass:

1. **Load**: YAML file loaded via `om.load()` [llmfoundry/command_utils/train.py:658-665]()
2. **Merge**: CLI arguments merged using `om.merge()` 
3. **Transform**: Config transforms applied (e.g., `update_batch_size_info`) [llmfoundry/utils/config_utils.py:255-299]()
4. **Parse**: Converted to `TrainConfig` dataclass [llmfoundry/utils/config_utils.py:302-376]()
5. **Validate**: Compatibility checks performed [llmfoundry/command_utils/train.py:68-157]()

**Sources**: [llmfoundry/command_utils/train.py:653-667](), [llmfoundry/utils/config_utils.py:302-376]()

## Component Builder System

The training system uses a registry-based builder pattern to construct components from configuration dictionaries. All builders follow a consistent interface.

### Builder Functions and Registry

```mermaid
graph TB
    subgraph "Registry System"
        ModelReg["registry.models"]
        OptimizerReg["registry.optimizers"]
        SchedulerReg["registry.schedulers"]
        CallbackReg["registry.callbacks"]
        LoggerReg["registry.loggers"]
        DataloaderReg["registry.dataloaders"]
        TokenizerReg["registry.tokenizers"]
    end
    
    subgraph "Builder Functions"
        BuildModel["build_composer_model()<br/>line 228"]
        BuildOpt["build_optimizer()<br/>line 453"]
        BuildSched["build_scheduler()<br/>line 479"]
        BuildCallback["build_callback()<br/>line 281"]
        BuildLogger["build_logger()<br/>line 308"]
        BuildDataloader["build_dataloader()"]
        BuildTokenizer["build_tokenizer()<br/>line 493"]
    end
    
    subgraph "Components"
        Model["ComposerModel"]
        Optimizer["torch.optim.Optimizer"]
        Scheduler["ComposerScheduler"]
        Callback["Composer Callback"]
        Logger["LoggerDestination"]
        Dataloader["DataSpec"]
        Tokenizer["PreTrainedTokenizerBase"]
    end
    
    ModelReg --> BuildModel
    OptimizerReg --> BuildOpt
    SchedulerReg --> BuildSched
    CallbackReg --> BuildCallback
    LoggerReg --> BuildLogger
    DataloaderReg --> BuildDataloader
    TokenizerReg --> BuildTokenizer
    
    BuildModel --> Model
    BuildOpt --> Optimizer
    BuildSched --> Scheduler
    BuildCallback --> Callback
    BuildLogger --> Logger
    BuildDataloader --> Dataloader
    BuildTokenizer --> Tokenizer
```

**Sources**: [llmfoundry/utils/builders.py:40-53](), [llmfoundry/utils/builders.py:228-724]()

### Key Builder Functions

| Builder Function | Registry | Returns | Config Key |
|------------------|----------|---------|------------|
| `build_composer_model()` | `registry.models` | `ComposerModel` | `model['name']` |
| `build_optimizer()` | `registry.optimizers` | `Optimizer` | `optimizer['name']` |
| `build_scheduler()` | `registry.schedulers` | `ComposerScheduler` | `scheduler['name']` |
| `build_tokenizer()` | `registry.tokenizers` | `PreTrainedTokenizerBase` | `tokenizer['name']` |
| `build_callback()` | `registry.callbacks` | `Callback` | callback name |
| `build_logger()` | `registry.loggers` | `LoggerDestination` | logger name |
| `build_dataloader()` | `registry.dataloaders` | `DataSpec` | `train_loader['name']` |

**Example: Building the Optimizer**

The optimizer builder extracts parameter groups and constructs the optimizer:

```python
# From config:
# optimizer:
#   name: decoupled_adamw
#   lr: 1e-3
#   weight_decay: 0.01
#   param_groups:
#     - param_str_match: 'norm'
#       lr: 1e-4
#       weight_decay: 0.0

optimizer = build_optimizer(
    model=model,
    name='decoupled_adamw',
    optimizer_config={'lr': 1e-3, 'weight_decay': 0.01, ...}
)
```

The `_extract_param_groups()` helper function [llmfoundry/utils/builders.py:350-451]() handles:
- **Parameter freezing**: Via `disable_grad` config
- **Parameter groups**: Via `param_groups` config with regex matching
- **Custom hyperparameters**: Per-group learning rates, weight decay, etc.

**Sources**: [llmfoundry/utils/builders.py:228-279](), [llmfoundry/utils/builders.py:453-491]()

## Training Execution Flow

The `train()` function in [llmfoundry/command_utils/train.py:211-651]() orchestrates the complete training workflow:

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant Init as Initialization
    participant Build as Component Building
    participant Trainer as Composer Trainer
    participant Fit as Training Loop
    
    Config->>Init: Set seed, logging, dist
    Init->>Init: reproducibility.seed_all()
    Init->>Init: dist.initialize_dist()
    
    Init->>Build: Build tokenizer
    Build->>Build: build_tokenizer()
    
    Init->>Build: Build model
    Build->>Build: process_init_device()<br/>(FSDP/meta context)
    Build->>Build: build_composer_model()
    
    Build->>Build: Build optimizer
    Build->>Build: build_optimizer()
    
    Build->>Build: Build scheduler
    Build->>Build: build_scheduler()
    
    Build->>Build: Build dataloaders
    Build->>Build: build_dataloader()
    
    Build->>Build: Build callbacks & loggers
    Build->>Build: build_callback()<br/>build_logger()
    
    Build->>Build: Build evaluators
    Build->>Build: build_evaluators()
    
    Build->>Trainer: Create Trainer
    Trainer->>Trainer: Configure FSDP/TP
    Trainer->>Trainer: Setup checkpointing
    
    Trainer->>Fit: trainer.fit()
    Fit->>Fit: Training loop
    Fit->>Config: Save checkpoints
    Fit->>Config: Run callbacks
    Fit->>Config: Evaluate
```

**Sources**: [llmfoundry/command_utils/train.py:211-651]()

### Key Execution Steps

**1. Environment Setup** [llmfoundry/command_utils/train.py:224-278]()
- Set Python logging level
- Initialize distributed training with `dist.initialize_dist()`
- Configure CUDA memory allocation
- Set random seed via `reproducibility.seed_all()`

**2. Component Construction** [llmfoundry/command_utils/train.py:334-556]()

The components are built in a specific order due to dependencies:

```mermaid
graph LR
    Tokenizer["1. Tokenizer<br/>build_tokenizer()"]
    InitContext["2. Init Context<br/>process_init_device()"]
    Model["3. Model<br/>build_composer_model()"]
    Optimizer["4. Optimizer<br/>build_optimizer()"]
    Scheduler["5. Scheduler<br/>build_scheduler()"]
    Dataloaders["6. Dataloaders<br/>build_dataloader()"]
    Callbacks["7. Callbacks<br/>build_callback()"]
    Loggers["8. Loggers<br/>build_logger()"]
    Evaluators["9. Evaluators<br/>build_evaluators()"]
    
    Tokenizer --> Model
    Tokenizer --> Dataloaders
    InitContext --> Model
    Model --> Optimizer
    Scheduler -.-> Trainer
    Optimizer -.-> Trainer
    Model -.-> Trainer
    Dataloaders -.-> Trainer
    Callbacks -.-> Trainer
    Loggers -.-> Trainer
    Evaluators -.-> Trainer
    
    Trainer["Composer Trainer"]
```

**3. Trainer Construction** [llmfoundry/command_utils/train.py:560-603]()

The Composer `Trainer` is initialized with all components:

```python
trainer = Trainer(
    run_name=run_name,
    seed=seed,
    model=model,
    train_dataloader=train_loader,
    eval_dataloader=evaluators,
    optimizers=optimizer,
    schedulers=scheduler,
    max_duration=train_cfg.max_duration,
    eval_interval=train_cfg.eval_interval,
    callbacks=callbacks,
    loggers=loggers,
    precision=train_cfg.precision,
    parallelism_config={'fsdp': fsdp_config, 'tp': tp_config},
    save_folder=train_cfg.save_folder,
    save_interval=train_cfg.save_interval,
    load_path=train_cfg.load_path,
    autoresume=train_cfg.autoresume,
    device_train_microbatch_size=train_cfg.device_train_microbatch_size,
    # ... more params
)
```

**4. Training Loop Execution** [llmfoundry/command_utils/train.py:642-647]()

```python
# Optional: Eval before training
if train_cfg.eval_first and trainer.state.timestamp.batch.value == 0:
    trainer.eval()

# Main training loop
trainer.fit()
```

**Sources**: [llmfoundry/command_utils/train.py:560-647]()

## Model Initialization and FSDP Context

Model initialization requires special handling for distributed training:

```mermaid
graph TB
    Config["model_cfg['init_device']"]
    Decision{"init_device value?"}
    
    Config --> Decision
    
    Decision -->|"'cpu'"| CPUInit["CPU Initialization<br/>Standard torch init"]
    Decision -->|"'meta'"| MetaInit["Meta Device<br/>init_empty_weights()"]
    Decision -->|"'mixed'"| MixedInit["Mixed Initialization<br/>Rank 0: CPU<br/>Others: Meta"]
    
    MetaInit --> FSDPCheck{"FSDP enabled?"}
    FSDPCheck -->|No| Error["Error: Meta only<br/>valid with FSDP"]
    FSDPCheck -->|Yes| BuildModel["build_composer_model()<br/>with init_context"]
    
    CPUInit --> BuildModel
    MixedInit --> FSDPSyncCheck{"sync_module_states?"}
    FSDPSyncCheck -->|No| SetSync["Set sync_module_states=True"]
    SetSync --> BuildModel
    FSDPSyncCheck -->|Yes| BuildModel
    
    BuildModel --> FSDPWrap["FSDP wraps model<br/>Shards parameters"]
```

The `process_init_device()` function [llmfoundry/utils/config_utils.py:512-625]() handles:

- **`init_device='meta'`**: Uses `init_empty_weights()` context to create tensors on meta device (no memory allocation). Only valid with FSDP.
- **`init_device='cpu'`**: Standard initialization on CPU, then moved to GPU during FSDP wrapping.
- **`init_device='mixed'`**: Rank 0 initializes on CPU, other ranks on meta device. FSDP then syncs weights from rank 0.

**Sources**: [llmfoundry/utils/config_utils.py:512-625](), [llmfoundry/command_utils/train.py:334-336]()

## Batch Size Configuration

The training system automatically calculates batch size parameters based on global batch size and world size:

```mermaid
graph LR
    GlobalBatch["global_train_batch_size<br/>(User Config)"]
    WorldSize["World Size<br/>dist.get_world_size()"]
    Microbatch["device_train_microbatch_size<br/>(User Config)"]
    
    GlobalBatch --> Calc["calculate_batch_size_info()"]
    WorldSize --> Calc
    Microbatch --> Calc
    
    Calc --> DeviceBatch["device_train_batch_size<br/>= global / world_size"]
    Calc --> GradAccum["device_train_grad_accum<br/>= device_batch / microbatch"]
    
    DeviceBatch --> Update["update_config_with_batch_size_info()"]
    GradAccum --> Update
    
    Update --> TrainConfig["Updated TrainConfig"]
```

**Calculation**:
```
device_train_batch_size = global_train_batch_size / world_size
device_train_grad_accum = ceil(device_train_batch_size / device_train_microbatch_size)
```

If `device_train_microbatch_size='auto'`, Composer automatically determines it based on GPU memory.

**Sources**: [llmfoundry/utils/config_utils.py:425-509]()

## Callback System Integration

Callbacks are constructed and sorted before training begins:

```mermaid
graph TB
    CallbackConfigs["callbacks config dict"]
    
    BuildCB["For each callback:<br/>build_callback()"]
    
    CallbackConfigs --> BuildCB
    
    BuildCB --> CheckAsyncEval{"AsyncEval<br/>callback?"}
    CheckAsyncEval -->|Yes| DisableEvalFirst["Disable eval_first<br/>Not supported"]
    CheckAsyncEval -->|No| Continue
    
    DisableEvalFirst --> TrainerInit
    Continue --> TrainerInit
    
    TrainerInit["Trainer initialization<br/>with callbacks list"]
    
    TrainerInit --> SortCB["_sort_callbacks()<br/>Checkpoint callbacks first"]
    
    SortCB --> Order1["1. CheckpointSaver"]
    SortCB --> Order2["2. HuggingFaceCheckpointer"]
    SortCB --> Order3["3. Other callbacks"]
```

**Callback Sorting**: The `_sort_callbacks()` function [llmfoundry/command_utils/train.py:193-209]() orders callbacks so checkpoint savers run first, minimizing blocking time while async uploads happen.

**Special Callbacks**:
- **HuggingFaceCheckpointer**: Requires `train_config` parameter, uses `registry.callbacks_with_config` [llmfoundry/utils/builders.py:286-297]()
- **AsyncEval**: Incompatible with `eval_first=True` [llmfoundry/command_utils/train.py:474-480]()
- **EvalGauntlet**: Auto-added when `eval_gauntlet_config` is specified [llmfoundry/command_utils/train.py:495-496]()

**Sources**: [llmfoundry/command_utils/train.py:437-496](), [llmfoundry/callbacks/__init__.py:1-87]()

## Evaluator Construction

Evaluators are built from multiple sources and combined:

```mermaid
graph TB
    EvalLoaderCfg["eval_loader /<br/>eval_loaders config"]
    ICLTasks["icl_tasks config"]
    EvalGauntlet["eval_gauntlet config"]
    
    BuildEval["build_evaluators()"]
    
    EvalLoaderCfg --> BuildEval
    ICLTasks --> BuildEval
    EvalGauntlet --> BuildEval
    
    BuildEval --> BuildEvalLoaders["build_eval_loaders()<br/>Standard eval dataloaders"]
    BuildEval --> BuildICL["build_icl_evaluators()<br/>In-context learning tasks"]
    BuildEval --> BuildGauntlet["EvalGauntlet callback<br/>(if configured)"]
    
    BuildEvalLoaders --> EvalList["List of Evaluators"]
    BuildICL --> EvalList
    
    BuildGauntlet --> CallbackList["Callbacks list"]
    
    EvalList --> AddMetrics["add_metrics_to_eval_loaders()<br/>Add model.get_metrics()"]
    
    AddMetrics --> FinalEvalList["Final Evaluator List"]
    
    FinalEvalList --> Trainer["Composer Trainer<br/>eval_dataloader param"]
    CallbackList --> Trainer
```

**Evaluator Types**:

1. **Standard Eval Loaders** [llmfoundry/utils/builders.py:98-132]()
   - Built from `eval_loader` or `eval_loaders` config
   - Uses `build_dataloader()` for each config
   - Labeled as `'eval'` or `'eval/{label}'`

2. **ICL Evaluators** [llmfoundry/utils/builders.py:550-706]()
   - Built from `icl_tasks` config (YAML file or list)
   - Uses `get_icl_task_dataloader()` for each task
   - Labeled as `'{task_label}/{num_fewshot}-shot'`

3. **Eval Gauntlet** [llmfoundry/utils/builders.py:150-185]()
   - Optional callback for aggregating ICL metrics
   - Requires `icl_tasks` to be configured
   - Tracks benchmark sizes and logger keys

**Metrics Assignment**:
After model construction, standard eval loaders get model metrics added via `add_metrics_to_eval_loaders()` [llmfoundry/utils/builders.py:134-148](), which adds all non-ICL metrics from `model.get_metrics(is_train=False)`.

**Sources**: [llmfoundry/utils/builders.py:56-96](), [llmfoundry/utils/builders.py:550-706](), [llmfoundry/command_utils/train.py:483-556]()

## Error Handling

Training uses structured exceptions for better debugging:

```mermaid
graph TB
    Try["try: build_dataloader()"]
    Catch["except BaseContextualError"]
    
    Try -->|Success| Continue["Continue training"]
    Try -->|Error| Catch
    
    Catch --> SetLocation["e.location = TrainDataLoaderLocation"]
    SetLocation --> Reraise["raise e"]
    
    Reraise --> Display["Error shows:<br/>- What failed<br/>- Where (train/eval dataloader)<br/>- Attribution (user/network/internal)"]
```

The training code wraps dataloader construction in try-except blocks to add context:

```python
try:
    train_loader = build_dataloader(...)
except BaseContextualError as e:
    e.location = TrainDataLoaderLocation
    raise e
```

This adds `FailureLocation` information to exceptions, making it clear whether the error occurred in the train dataloader, eval dataloader, or elsewhere. For more on the exception system, see [Error Handling and Exception System](#7.2).

**Sources**: [llmfoundry/command_utils/train.py:460-468](), [llmfoundry/command_utils/train.py:483-499]()

## Key Classes and Functions Reference

### Entry Points

| Function | Location | Description |
|----------|----------|-------------|
| `train_from_yaml()` | [llmfoundry/command_utils/train.py:653-667]() | CLI entry point, loads YAML and calls `train()` |
| `train()` | [llmfoundry/command_utils/train.py:211-651]() | Main training orchestration function |

### Configuration

| Class/Function | Location | Description |
|----------------|----------|-------------|
| `TrainConfig` | [llmfoundry/utils/config_utils.py:98-202]() | Type-safe training configuration dataclass |
| `make_dataclass_and_log_config()` | [llmfoundry/utils/config_utils.py:302-376]() | Converts DictConfig to dataclass |
| `validate_config()` | [llmfoundry/command_utils/train.py:68-157]() | Validates model/dataloader compatibility |
| `update_batch_size_info()` | [llmfoundry/utils/config_utils.py:496-509]() | Calculates distributed batch size params |
| `process_init_device()` | [llmfoundry/utils/config_utils.py:512-625]() | Sets up FSDP initialization context |

### Component Builders

| Function | Location | Returns |
|----------|----------|---------|
| `build_composer_model()` | [llmfoundry/utils/builders.py:228-279]() | `ComposerModel` |
| `build_optimizer()` | [llmfoundry/utils/builders.py:453-477]() | `Optimizer` |
| `build_scheduler()` | [llmfoundry/utils/builders.py:479-491]() | `ComposerScheduler` |
| `build_tokenizer()` | [llmfoundry/utils/builders.py:493-547]() | `PreTrainedTokenizerBase` |
| `build_callback()` | [llmfoundry/utils/builders.py:281-306]() | `Callback` |
| `build_logger()` | [llmfoundry/utils/builders.py:308-321]() | `LoggerDestination` |
| `build_evaluators()` | [llmfoundry/utils/builders.py:56-96]() | `tuple[list[Evaluator], list[str], Optional[EvalGauntlet]]` |

### Utilities

| Function | Location | Description |
|----------|----------|-------------|
| `_initialize_dist_with_barrier()` | [llmfoundry/command_utils/train.py:180-191]() | Initialize distributed training |
| `_log_num_params()` | [llmfoundry/command_utils/train.py:159-178]() | Log model parameter counts |
| `_sort_callbacks()` | [llmfoundry/command_utils/train.py:193-209]() | Sort callbacks for optimal checkpoint timing |
| `_extract_param_groups()` | [llmfoundry/utils/builders.py:350-451]() | Create optimizer parameter groups |

**Sources**: [llmfoundry/command_utils/train.py:1-667](), [llmfoundry/utils/builders.py:1-724](), [llmfoundry/utils/config_utils.py:1-888]()

---

