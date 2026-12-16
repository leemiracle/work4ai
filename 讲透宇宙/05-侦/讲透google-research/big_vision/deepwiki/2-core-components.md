<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_vision · page 2 Core Components · fetched 2026-11-24 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [big_vision/evaluators/common.py](big_vision/evaluators/common.py)
- [big_vision/models/vit.py](big_vision/models/vit.py)
- [big_vision/pp/ops_general.py](big_vision/pp/ops_general.py)
- [big_vision/train.py](big_vision/train.py)

</details>



The big_vision framework is built on seven fundamental components that work together to enable large-scale vision model training. This page provides an overview of these components and their interactions. Each component is documented in detail on its respective subpage.

| Component | Purpose | Details |
|-----------|---------|---------|
| Training Orchestration | Main training loop coordination | See [Training Orchestration](#2.1) |
| Configuration System | Experiment definition and parameter management | See [Configuration System](#2.2) |
| Models | Architecture definitions and checkpoint loading | See [Models](#2.3) |
| Preprocessing Pipeline | Data transformation with composable operations | See [Preprocessing Pipeline](#2.4) |
| Optimization | Optimizer creation with schedules and transformations | See [Optimization](#2.5) |
| Input Pipeline | Dataset loading, batching, and device distribution | See [Input Pipeline](#2.6) |
| Sharding & Distribution | Parameter sharding and multi-device training | See [Sharding and Distributed Training](#2.7) |

## System Architecture

Core Components and Code Entities diagram showing the primary files and their relationships:

```mermaid
flowchart TB
    subgraph "Entry & Configuration"
        train_py["train.py<br/>main(), update_fn()"]
        config["ConfigDict<br/>ml_collections"]
    end
    
    subgraph "Model Layer"
        model_mod["models/{name}.py<br/>Model class, load()"]
        vit["models/vit.py<br/>_Model, Encoder"]
        mixer["models/mlp_mixer.py"]
    end
    
    subgraph "Data Processing"
        input_pipe["input_pipeline.py<br/>training(), start_global()"]
        pp_builder["pp/builder.py<br/>get_preprocess_fn()"]
        pp_ops["pp/ops_*.py<br/>Registry operations"]
    end
    
    subgraph "Training Components"
        optax_make["optax.py<br/>make(), get_count()"]
        sharding_mod["sharding.py<br/>infer_sharding()"]
        utils["utils.py<br/>reshard(), load_params()"]
    end
    
    subgraph "Evaluation"
        eval_common["evaluators/common.py<br/>from_config(), eval_input_pipeline()"]
        evaluators["evaluators/{type}.py<br/>Evaluator classes"]
    end
    
    config --> train_py
    train_py --> model_mod
    train_py --> input_pipe
    train_py --> optax_make
    train_py --> sharding_mod
    train_py --> eval_common
    
    model_mod --> vit
    model_mod --> mixer
    
    input_pipe --> pp_builder
    pp_builder --> pp_ops
    
    eval_common --> evaluators
    eval_common --> input_pipe
```

Sources: [big_vision/train.py:1-519](), [README.md:132-148]()
</old_str>

<old_str>
## Component Interaction Flow

Training Loop Execution Flow showing how `train.py` coordinates components:

```mermaid
flowchart TD
    start["main() entry"]
    env["Configure JAX/TF<br/>jax.config.update()"]
    mesh["Create Device Mesh<br/>u.create_device_mesh()"]
    data["Initialize Input Pipeline<br/>input_pipeline.training()"]
    model["Create Model<br/>model_mod.Model()"]
    init["Initialize Parameters<br/>model.init()"]
    opt["Create Optimizer<br/>bv_optax.make()"]
    shard["Infer Sharding<br/>bv_sharding.infer_sharding()"]
    transfer["Transfer to Devices<br/>jax.jit() with out_shardings"]
    loop["Training Loop<br/>for step, batch in zip()"]
    update["Update Step<br/>update_fn(train_state, rng, batch)"]
    ckpt["Checkpoint<br/>u.save_checkpoint_ts()"]
    eval["Evaluation<br/>evaluator.run()"]
    
    start --> env
    env --> mesh
    mesh --> data
    data --> model
    model --> init
    init --> opt
    opt --> shard
    shard --> transfer
    transfer --> loop
    loop --> update
    update --> ckpt
    update --> eval
    update --> loop
```

Sources: [big_vision/train.py:72-519]()
</old_str>

<new_str>
## Component Overview

### Training Orchestration (`train.py`)

The `train.py` module contains the `main()` function that orchestrates the entire training process. It coordinates device setup, model initialization, data pipeline creation, training loop execution, and periodic evaluation. The core training step is implemented in `update_fn()`, a JIT-compiled function that performs forward pass, loss computation, gradient calculation, and parameter updates.

See [Training Orchestration](#2.1) for detailed documentation.

Sources: [big_vision/train.py:72-519](), [big_vision/train.py:270-315]()

### Configuration System

Experiments are defined using `ml_collections.ConfigDict` objects returned by `get_config()` functions in Python configuration files. The system supports hierarchical configuration with command-line overrides via `bvcc.parse_arg()`. Configuration drives all aspects of training including model architecture, hyperparameters, data pipelines, and evaluation settings.

See [Configuration System](#2.2) for detailed documentation.

Sources: [big_vision/train.py:50-52](), [big_vision/train.py:82-96]()

### Models

Models are defined in the `big_vision/models/` directory. Each model module exports a `Model()` factory function and typically a `load()` function for checkpoint initialization. The `Model` class implements the Flax `nn.Module` interface with `__call__()` for forward passes and parameter initialization. Common models include `vit.py`, `mlp_mixer.py`, and `bit_paper.py`.

See [Models](#2.3) for detailed documentation.

Sources: [big_vision/models/vit.py:279-282](), [big_vision/models/vit.py:408-433]()

### Preprocessing Pipeline

The preprocessing system uses a registry-based architecture where operations are registered via decorators in `pp/ops_*.py` modules. The `pp/builder.py` module's `get_preprocess_fn()` function parses preprocessing strings (e.g., `"decode|resize(224)|value_range(-1,1)"`) and constructs pipelines by chaining registered operations.

See [Preprocessing Pipeline](#2.4) for detailed documentation.

Sources: [big_vision/pp/ops_general.py:32-64](), [big_vision/train.py:106-108]()

### Optimization

The `big_vision.optax` module provides the `make()` function that constructs optimizer chains from configuration. It creates gradient transformations including learning rate schedules, gradient clipping, weight decay, and parameter-specific settings. The `get_count()` function retrieves the current training step from optimizer state.

See [Optimization](#2.5) for detailed documentation.

Sources: [big_vision/train.py:218-222]()

### Input Pipeline

The `input_pipeline.py` module handles dataset loading and batching. The `training()` function creates training datasets from TFDS or custom sources, while `start_global()` distributes data across devices. For evaluation, `make_for_inference()` creates padded batches with consistent sizing across devices.

See [Input Pipeline](#2.6) for detailed documentation.

Sources: [big_vision/train.py:168-182]()

### Sharding and Distributed Training

Distributed training uses JAX's mesh utilities and sharding specifications. The `u.create_device_mesh()` function creates device meshes from configuration, while `bv_sharding.infer_sharding()` determines parameter sharding strategies (replication, FSDP, etc.). The `u.reshard()` function redistributes arrays according to sharding specifications.

See [Sharding and Distributed Training](#2.7) for detailed documentation.

Sources: [big_vision/train.py:138-149](), [big_vision/train.py:234-248]()

## Training Loop

The training loop is the core orchestrator of the big_vision framework, responsible for coordinating all aspects of model training from initialization to evaluation.

```mermaid
flowchart LR
    subgraph "Training Loop Components"
        direction TB
        DeviceSetup["Device & Mesh Setup"]
        DataInit["Input Pipeline Initialization"]
        ModelInit["Model & Optimizer Creation"]
        Sharding["Parameter Sharding"]
        UpdateStep["Update Step"]
        Checkpoint["Checkpoint Management"]
        EvalRun["Evaluation"]
    end

    DeviceSetup --> DataInit
    DataInit --> ModelInit
    ModelInit --> Sharding
    Sharding --> UpdateStep
    UpdateStep --> Checkpoint
    UpdateStep --> EvalRun
```

The main training loop in `train.py` follows these steps:

1. **Setup Environment**: Configure JAX and TensorFlow
2. **Setup Logging**: Prepare directories and logging utilities
3. **Setup Mesh**: Create device mesh for distributed training
4. **Initialize Data Pipeline**: Create training dataset iterators
5. **Create Model & Optimizer**: Initialize model parameters and optimizer state
6. **Shard & Transfer**: Distribute parameters across devices
7. **Update Step**: Perform training iterations with forward/backward passes
8. **Checkpointing**: Save model state periodically
9. **Evaluation**: Run evaluations at configured intervals

The update step is a JAX-compiled function that:
- Takes batches of data and current training state
- Computes forward pass and loss
- Calculates gradients and applies parameter updates

Sources: [big_vision/train.py:15-49](), [big_vision/train.py:270-315]()

## Key Data Structures

Core data structures that flow through the system:

```mermaid
flowchart LR
    subgraph "Configuration"
        cfg_dict["ConfigDict<br/>{model, input, optax_name,<br/>lr, evals, mesh, ...}"]
    end
    
    subgraph "Training State"
        train_state["train_state<br/>{params: pytree,<br/>opt: OptState}"]
    end
    
    subgraph "Batch Data"
        batch["batch<br/>{image: Array,<br/>labels: Array,<br/>_mask: Array}"]
    end
    
    subgraph "Model Outputs"
        outputs["(logits, out)<br/>out: {encoded, pre_logits,<br/>encoder: {...}}"]
    end
    
    cfg_dict --> train_state
    batch --> outputs
    train_state --> outputs
    outputs --> train_state
```

| Structure | Type | Key Fields | Usage |
|-----------|------|------------|-------|
| `ConfigDict` | `ml_collections.ConfigDict` | `model`, `input`, `optax_name`, `evals` | Experiment configuration |
| `train_state` | `dict` | `params`, `opt` | Model parameters and optimizer state |
| `batch` | `dict` | `image`, `labels`, `_mask` | Input data batch |
| `params` | `pytree` | Model-specific structure | Trainable parameters |
| `opt` | `OptState` | Optimizer internal state | Momentum, counts, etc. |

Sources: [big_vision/train.py:255-258](), [big_vision/train.py:275-315]()

## Module Import and Registration

Component Loading Pattern used throughout the codebase:

```mermaid
flowchart TD
    subgraph "Dynamic Module Loading"
        config_name["config.model_name<br/>'vit'"]
        import_model["importlib.import_module()<br/>f'big_vision.models.{name}'"]
        model_mod["model_mod<br/>module object"]
        factory["model_mod.Model()<br/>factory function"]
        model_instance["model<br/>nn.Module instance"]
    end
    
    subgraph "Preprocessing Registration"
        pp_modules["config.pp_modules<br/>['ops_general', 'ops_image']"]
        import_pp["importlib.import_module()<br/>f'big_vision.pp.{m}'"]
        registry["Registry.register()<br/>decorator execution"]
        pp_ops["Registered operations<br/>available globally"]
    end
    
    config_name --> import_model
    import_model --> model_mod
    model_mod --> factory
    factory --> model_instance
    
    pp_modules --> import_pp
    import_pp --> registry
    registry --> pp_ops
```

The framework uses dynamic imports to load components based on configuration:

1. **Model Loading**: `train.py` imports model modules by name at runtime using `importlib.import_module(f"big_vision.models.{config.model_name}")` [big_vision/train.py:191]()

2. **Preprocessing Registration**: Operations are registered when their modules are imported. The `config.pp_modules` list specifies which preprocessing modules to load [big_vision/train.py:106-108]()

3. **Evaluator Loading**: Evaluators are dynamically imported in `eval_common.from_config()` using `importlib.import_module(f"big_vision.evaluators.{module}")` [big_vision/evaluators/common.py:62]()

This pattern enables extensibility without modifying core code.

Sources: [big_vision/train.py:106-108](), [big_vision/train.py:191-193](), [big_vision/evaluators/common.py:36-86]()

## Checkpoint Management

Checkpoint Loading and Saving Flow:

```mermaid
flowchart TB
    subgraph "Checkpoint Loading"
        resume_check["Check for resume_ckpt_path"]
        load_ts["u.load_checkpoint_ts()<br/>with shardings"]
        model_init_check["config.model_init?"]
        model_load["model_mod.load()<br/>params, init_file"]
        reshard_params["u.reshard()<br/>correct sharding"]
    end
    
    subgraph "Checkpoint Saving"
        save_condition["u.itstime(step, ckpt_steps)"]
        prepare_ckpt["ckpt = {**train_state,<br/>chrono: ...}"]
        save_ts["u.save_checkpoint_ts()<br/>ckpt_mngr, ckpt, path"]
        async_mgr["GlobalAsyncCheckpointManager<br/>background writing"]
    end
    
    resume_check -->|"exists"| load_ts
    resume_check -->|"no"| model_init_check
    model_init_check -->|"yes"| model_load
    model_load --> reshard_params
    
    save_condition -->|"yes"| prepare_ckpt
    prepare_ckpt --> save_ts
    save_ts --> async_mgr
```

The checkpoint system handles:

- **Resume from checkpoint**: Loading existing checkpoints to continue training [big_vision/train.py:328-352]()
- **Model initialization**: Loading pretrained weights via `model_mod.load()` [big_vision/train.py:353-368]()
- **Periodic saving**: Saving checkpoints at configured intervals with `GlobalAsyncCheckpointManager` [big_vision/train.py:334-336]()
- **Sharding-aware**: Checkpoints are saved and loaded with correct sharding specifications [big_vision/train.py:342-349]()

Sources: [big_vision/train.py:323-368](), [big_vision/train.py:466-483]()

## File Organization

Component File Structure:

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `.` (root) | Core training | `train.py` (main loop) |
| `big_vision/` | Framework code | `utils.py`, `sharding.py`, `optax.py`, `input_pipeline.py` |
| `big_vision/models/` | Model definitions | `vit.py`, `mlp_mixer.py`, `bit_paper.py`, `common.py` |
| `big_vision/models/proj/` | Project models | `image_text/`, `paligemma/`, `jet/`, `jetformer/` |
| `big_vision/pp/` | Preprocessing | `builder.py`, `ops_general.py`, `ops_image.py`, `ops_text.py`, `registry.py` |
| `big_vision/evaluators/` | Evaluation | `common.py`, `fewshot_lsr.py`, various evaluators |
| `big_vision/configs/` | Configurations | `vit_i1k.py`, `transfer.py`, `common_fewshot.py` |
| `big_vision/configs/proj/` | Project configs | `image_text/`, `paligemma/`, etc. |
| `big_vision/datasets/` | Custom datasets | Dataset-specific implementations |
| `big_vision/trainers/` | Custom trainers | Project-specific training loops |

Sources: [README.md:132-153]()

## Common Utilities

Core Utility Functions used across components:

```mermaid
flowchart LR
    subgraph "big_vision.utils"
        reshard["u.reshard()<br/>redistribute arrays"]
        load_params["u.load_params()<br/>load checkpoint file"]
        save_ckpt["u.save_checkpoint_ts()<br/>save with tensorstore"]
        load_ckpt["u.load_checkpoint_ts()<br/>load with tensorstore"]
        steps["u.steps()<br/>convert step specs"]
        itstime["u.itstime()<br/>check step intervals"]
        chrono["u.chrono<br/>timing and progress"]
        put_cpu["u.put_cpu()<br/>move to CPU"]
        sync["u.sync()<br/>barrier across hosts"]
    end
    
    subgraph "big_vision.sharding"
        infer_shard["infer_sharding()<br/>determine sharding specs"]
        create_mesh["create_device_mesh()<br/>device arrangement"]
    end
```

| Function | Module | Purpose |
|----------|--------|---------|
| `u.reshard(x, sharding)` | `utils.py` | Redistribute array according to sharding spec |
| `u.load_params(path)` | `utils.py` | Load parameters from checkpoint file |
| `u.save_checkpoint_ts()` | `utils.py` | Async checkpoint saving with tensorstore |
| `u.load_checkpoint_ts()` | `utils.py` | Load checkpoint with correct sharding |
| `u.steps(name, config, ...)` | `utils.py` | Convert step specification to integer |
| `u.itstime(step, interval, ...)` | `utils.py` | Check if current step matches interval |
| `u.chrono` | `utils.py` | Timing and progress tracking singleton |
| `bv_sharding.infer_sharding()` | `sharding.py` | Infer parameter sharding from strategy |
| `u.create_device_mesh()` | `utils.py` | Create JAX device mesh from config |

These utilities are used throughout `train.py` to manage distributed training, checkpointing, and timing.

Sources: [big_vision/train.py:34](), [big_vision/train.py:139](), [big_vision/train.py:244-248]()

## Extension Points

The framework provides several extension points for customization:

| Extension Point | Mechanism | Example |
|-----------------|-----------|---------|
| New Models | Add to `models/` or `models/proj/` | `models/vit.py`, `models/proj/paligemma/paligemma.py` |
| Preprocessing Ops | Register with `@Registry.register()` | `@Registry.register("preprocess_ops.my_op")` in `pp/ops_*.py` |
| Evaluators | Implement `Evaluator` class in `evaluators/` | `evaluators/fewshot_lsr.py` |
| Custom Trainers | Override in `trainers/proj/` | `trainers/proj/image_text/siglip.py` |
| Loss Functions | Add to `utils.py` | `u.sigmoid_xent()`, `u.softmax_xent()` |
| Datasets | Implement in `datasets/` | Custom TFDS dataset builders |

The modular design allows researchers to extend specific components without modifying core infrastructure.

Sources: [README.md:132-153](), [big_vision/pp/ops_general.py:32]()

## Design Patterns

Common patterns used across the codebase:

**1. Registry Pattern** - Preprocessing operations and evaluators use a central registry:
```python
@Registry.register("preprocess_ops.value_range")
def get_value_range(vmin=-1, vmax=1, ...):
  # Operation implementation
```

**2. Factory Pattern** - Models and optimizers use factory functions:
```python
model = model_mod.Model(num_classes=config.num_classes, **config.get("model", {}))
tx, sched_fns = bv_optax.make(config, params_shape, sched_kw=...)
```

**3. Configuration-Driven** - All components configured via `ConfigDict`:
```python
config.model_name = "vit"
config.model.variant = "B/16"
config.input.batch_size = 512
```

**4. Dynamic Import** - Modules loaded at runtime based on configuration:
```python
model_mod = importlib.import_module(f"big_vision.models.{config.model_name}")
```

**5. Sharded Computation** - JAX transformations for distributed execution:
```python
@functools.partial(jax.jit, out_shardings=(train_state_sharding, repl_sharding))
def update_fn(train_state, rng, batch):
  # Training step implementation
```

These patterns enable the framework's flexibility and extensibility.

Sources: [big_vision/pp/ops_general.py:32-64](), [big_vision/train.py:191-193](), [big_vision/train.py:271-274]()

## API Design Patterns

big_vision employs several consistent design patterns across its codebase:

```mermaid
flowchart TD
    subgraph "Design Patterns"
        Registry["Registry Pattern"]
        Config["Configuration-Driven"]
        Functional["Functional Composition"]
        Sharded["Sharded Computation"]
    end

    Registry --> |"Used in"| Preprocessing["Preprocessing Operations"]
    Config --> |"Used in"| All["All Components"]
    Functional --> |"Used in"| Training["Training Loop"]
    Functional --> |"Used in"| Evaluation["Evaluators"]
    Sharded --> |"Used in"| Parameters["Parameter Management"]
    Sharded --> |"Used in"| Computation["Computational Graphs"]
```

Key design patterns:

1. **Registry Pattern**: Used for extensible operation registration
2. **Configuration-Driven Design**: Components configured through config objects
3. **Functional Composition**: Pure functions composed for data processing
4. **Sharded Computation**: JAX transformations for distributed execution

These patterns enable flexibility, extensibility, and efficiency across the codebase.

Sources: [big_vision/pp/ops_general.py:32-43](), [big_vision/evaluators/common.py:36-76]()

## Component Interaction Example

Below is an example of how components interact during a typical training run:

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant TrainLoop as "Training Loop"
    participant DataPipeline as "Data Pipeline"
    participant Model as "Model"
    participant Optimizer as "Optimizer"
    participant Evaluator as "Evaluator"
    
    Config->>TrainLoop: Initialize with parameters
    TrainLoop->>DataPipeline: Configure and start
    TrainLoop->>Model: Initialize parameters
    TrainLoop->>Optimizer: Initialize state
    
    loop Each Training Step
        DataPipeline->>TrainLoop: Provide batch
        TrainLoop->>Model: Forward pass
        Model->>TrainLoop: Output logits
        TrainLoop->>Optimizer: Compute gradients
        Optimizer->>TrainLoop: Updated parameters
        
        alt Evaluation Step
            TrainLoop->>Evaluator: Run evaluation
            Evaluator->>TrainLoop: Metrics
        end
    end
```

Sources: [big_vision/train.py:432-495]()

---

