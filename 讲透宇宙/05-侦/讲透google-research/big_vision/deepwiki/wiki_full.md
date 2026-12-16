# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [big_vision/models/vit.py](big_vision/models/vit.py)

</details>



## Purpose and Scope

The `big_vision` repository is a JAX/Flax-based framework for training and evaluating large-scale vision models on Cloud TPU VMs and GPU machines. It provides scalable infrastructure that seamlessly scales from a single TPU core to distributed setups with up to 2048 TPU cores. The codebase uses `tf.data` and TensorFlow Datasets for reproducible input pipelines.

This page provides a high-level overview of the repository architecture, core components, and design principles. For specific subsystems:
- Configuration and experiment definition: see [Configuration System](#2.2)
- Model architectures: see [Models](#2.3)
- Data preprocessing: see [Preprocessing Pipeline](#2.4)
- Training workflows: see [Training and Evaluation Workflows](#5)
- Vision-language models: see [Vision-Language Models](#3)

**Sources:** [README.md:1-17]()

## Repository Structure

The codebase is organized into several top-level directories:

| Directory | Purpose |
|-----------|---------|
| `big_vision/` | Core framework code |
| `big_vision/models/` | Core model implementations (ViT, MLP-Mixer, BiT) |
| `big_vision/configs/` | Configuration files for experiments |
| `big_vision/pp/` | Preprocessing pipeline operations and builder |
| `big_vision/evaluators/` | Evaluation logic for different tasks |
| `big_vision/trainers/` | Training orchestration modules |
| `big_vision/proj/` | Project-specific code (image_text, paligemma, jet, etc.) |
| `big_vision/tools/` | Utility scripts (dataset download, etc.) |
| `big_vision/datasets/` | Custom dataset implementations |

The core framework is designed to be stable and fully functional, while project-specific code in `proj/` subdirectories may require specific commits to work properly.

**Sources:** [README.md:132-153]()

## Core Architecture Components

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["Command Line Interface<br/>python -m big_vision.train"]
        TPUScript["run_tpu.sh<br/>Multi-host TPU execution"]
    end
    
    subgraph "Central Orchestrator"
        TrainPy["train.py<br/>Main training loop"]
        TrainerProj["trainers/proj/*<br/>Custom trainers"]
    end
    
    subgraph "Configuration Layer"
        ConfigFiles["configs/*.py<br/>get_config() functions"]
        ConfigDict["ml_collections.ConfigDict<br/>Hierarchical parameters"]
        ArgParsing["bvcc.parse_arg<br/>CLI overrides"]
    end
    
    subgraph "Model Layer"
        ModelFactory["models/{name}.py<br/>Model(variant=...) factory"]
        LoadFunction["load() function<br/>Checkpoint loading"]
        VANITY["VANITY_NAMES<br/>Friendly checkpoint names"]
    end
    
    subgraph "Data Layer"
        InputPipeline["input_pipeline.py<br/>training(), make_for_inference()"]
        PPBuilder["pp/builder.py<br/>get_preprocess_fn()"]
        PPOps["pp/ops_*.py<br/>Registered operations"]
        TFDS["tensorflow_datasets<br/>TFDS_DATA_DIR"]
    end
    
    subgraph "Optimization Layer"
        OptaxMake["optax.py<br/>make() function"]
        Schedules["LR schedules<br/>warmup, cosine, linear"]
        GradTransforms["Gradient transforms<br/>clip, weight decay"]
    end
    
    subgraph "Infrastructure Layer"
        Sharding["sharding.py<br/>Mesh configuration"]
        Utils["utils.py<br/>JAX utilities"]
        Checkpoints["GlobalAsyncCheckpointManager<br/>Checkpoint persistence"]
    end
    
    subgraph "Evaluation Layer"
        EvalCommon["evaluators/common.py<br/>from_config() factory"]
        EvalSpecific["evaluators/*.py<br/>Task-specific evaluators"]
    end
    
    CLI --> TrainPy
    TPUScript --> TrainPy
    TrainPy --> ConfigDict
    ConfigFiles --> ConfigDict
    ArgParsing --> ConfigDict
    
    TrainPy --> ModelFactory
    ModelFactory --> LoadFunction
    LoadFunction --> VANITY
    
    TrainPy --> InputPipeline
    InputPipeline --> PPBuilder
    PPBuilder --> PPOps
    InputPipeline --> TFDS
    
    TrainPy --> OptaxMake
    OptaxMake --> Schedules
    OptaxMake --> GradTransforms
    
    TrainPy --> Sharding
    TrainPy --> Utils
    TrainPy --> Checkpoints
    
    TrainPy --> EvalCommon
    EvalCommon --> EvalSpecific
    
    TrainerProj -.-> TrainPy
```

**Diagram: Core Architecture and Component Relationships**

The architecture is centered around the `train.py` orchestrator, which coordinates all major subsystems. The design follows a modular pattern where each layer (configuration, model, data, optimization, infrastructure, evaluation) is independently composable.

**Sources:** [README.md:132-169]()

## Training Pipeline Flow

```mermaid
graph LR
    subgraph "Initialization Phase"
        LoadConfig["Load config.py<br/>get_config(arg)"]
        CreateModel["model_mod.Model<br/>(num_classes, variant)"]
        InitParams["init_params = jax.jit(model.init)"]
        LoadCheckpoint["model_mod.load()<br/>Restore or VANITY_NAMES"]
    end
    
    subgraph "Data Pipeline Phase"
        CreatePipeline["input_pipeline.training()<br/>(dataset, batch_size)"]
        BuildPreproc["pp_builder.get_preprocess_fn<br/>(pp_string)"]
        StartGlobal["input_pipeline.start_global()<br/>Device sharding"]
    end
    
    subgraph "Optimization Phase"
        CreateOptimizer["optax.make()<br/>(config, params, batch_size)"]
        UpdateFn["update_fn<br/>@jax.jit training step"]
    end
    
    subgraph "Training Loop"
        IterateData["for step, batch in enumerate(data)"]
        ComputeGrad["loss, grads = jax.value_and_grad"]
        ApplyUpdates["params = optax.apply_updates"]
        SaveCheckpoint["checkpoint_manager.save()"]
        RunEval["evaluators[name].run()"]
        LogMetrics["metric_writer.write()"]
    end
    
    LoadConfig --> CreateModel
    CreateModel --> InitParams
    InitParams --> LoadCheckpoint
    
    LoadConfig --> CreatePipeline
    CreatePipeline --> BuildPreproc
    CreatePipeline --> StartGlobal
    
    LoadConfig --> CreateOptimizer
    LoadCheckpoint --> CreateOptimizer
    CreateOptimizer --> UpdateFn
    
    StartGlobal --> IterateData
    IterateData --> ComputeGrad
    ComputeGrad --> ApplyUpdates
    ApplyUpdates --> SaveCheckpoint
    SaveCheckpoint --> RunEval
    RunEval --> LogMetrics
    LogMetrics --> IterateData
```

**Diagram: Training Pipeline Execution Flow**

The training pipeline follows a standard initialization-loop pattern. The system initializes configuration, model, data, and optimization components, then enters a training loop that processes batches, computes gradients, updates parameters, saves checkpoints, runs evaluations, and logs metrics.

**Sources:** [README.md:134-157]()

## Design Principles

### Modularity and Reusability

The codebase emphasizes modularity:
- **Models**: Located in `models/` with compatible APIs but not strictly enforced
- **Evaluators**: In `evaluators/` with task-specific implementations
- **Preprocessing operations**: In `pp/` with dynamic registry system
- **Projects**: Isolated in `proj/` namespace with custom trainers and models

**Sources:** [README.md:134-153]()

### Configuration-Driven Design

Experiments are defined declaratively in Python configuration files:
- Each config file contains a `get_config()` function returning `ml_collections.ConfigDict`
- Configs include inline comments with `COMMAND` snippets showing how to run them
- CLI arguments can override config values using `bvcc.parse_arg()`
- Configs support inheritance and composition

Example command pattern:
```bash
python -m big_vision.train --config big_vision/configs/vit_s16_i1k.py --workdir workdirs/exp_name
```

**Sources:** [README.md:146-169]()

### Checkpoint Compatibility

The system provides extensive checkpoint compatibility features:
- `VANITY_NAMES` dictionary maps friendly names to GCS paths (e.g., `"howto-i21k-B/16"`)
- `fix_old_checkpoints()` handles backward compatibility transformations
- `resample_posemb()` supports high-resolution fine-tuning
- `pyloop_to_scan()` / `scan_to_pyloop()` convert between checkpoint formats
- `model_load` config specifies which parameters to exclude (e.g., `dont_load: ['head/*']`)

**Sources:** [big_vision/models/vit.py:324-433]()

### Distributed Training Support

The framework seamlessly scales across devices:
- **JAX mesh**: Device mesh configuration via `mesh_utils.create_device_mesh()`
- **Sharding strategies**: FSDP, replication, and custom patterns
- **Multi-host**: `run_tpu.sh` handles multi-host TPU pod coordination
- **Data distribution**: `input_pipeline.start_global()` shards data across devices

**Sources:** [README.md:299-393]()

## Model System Architecture

```mermaid
graph TB
    subgraph "Model Factory Pattern"
        GetConfig["config.model_name<br/>'vit'"]
        ImportModel["importlib.import_module<br/>f'big_vision.models.{name}'"]
        ModelClass["model_mod.Model<br/>(num_classes, variant, **kwargs)"]
    end
    
    subgraph "Checkpoint Loading"
        ModelInit["config.model_init<br/>Checkpoint path or VANITY name"]
        LoadFunc["model_mod.load<br/>(init_params, init_file, cfg, dont_load)"]
        FixOld["fix_old_checkpoints()<br/>Backward compatibility"]
        ConvertScan["pyloop_to_scan()<br/>Format conversion"]
        MergeParams["common.merge_params()<br/>Selective loading"]
        ResamplePos["resample_posemb()<br/>Resolution adaptation"]
    end
    
    subgraph "Core Models"
        ViT["models/vit.py<br/>Vision Transformer"]
        MLPMixer["models/mlp_mixer.py<br/>MLP-Mixer"]
        BiT["models/bit_paper.py<br/>Big Transfer ResNet"]
    end
    
    subgraph "Project Models"
        TwoTowers["proj/image_text/two_towers.py<br/>Image-text encoders"]
        PaliGemma["proj/paligemma/paligemma.py<br/>Vision-language model"]
        Jet["proj/jet/train.py<br/>Normalizing flow"]
    end
    
    GetConfig --> ImportModel
    ImportModel --> ModelClass
    
    ModelInit --> LoadFunc
    LoadFunc --> FixOld
    FixOld --> ConvertScan
    ConvertScan --> MergeParams
    MergeParams --> ResamplePos
    
    ModelClass -.-> ViT
    ModelClass -.-> MLPMixer
    ModelClass -.-> BiT
    ModelClass -.-> TwoTowers
    ModelClass -.-> PaliGemma
    ModelClass -.-> Jet
```

**Diagram: Model Factory and Checkpoint Loading System**

Models follow a factory pattern where configuration specifies the model name and variant. The loading system handles checkpoint restoration with extensive compatibility transformations. Core models implement standard vision architectures, while project-specific models in `proj/` extend the framework for specialized tasks.

**Sources:** [big_vision/models/vit.py:279-433](), [README.md:360-364]()

## Data Pipeline System

```mermaid
graph LR
    subgraph "Data Sources"
        TFDSDatasets["tensorflow_datasets<br/>$TFDS_DATA_DIR"]
        CustomDS["datasets/*.py<br/>Custom implementations"]
        JSONL["*.jsonl files<br/>Text data"]
    end
    
    subgraph "Pipeline Construction"
        TrainingFn["input_pipeline.training<br/>(dataset, split, data_dir)"]
        InferenceFn["input_pipeline.make_for_inference<br/>(with padding)"]
        PPString["config.pp<br/>'decode|resize(224)|flip_lr'"]
        GetPreprocFn["pp_builder.get_preprocess_fn<br/>(pp_string)"]
    end
    
    subgraph "Operation Registry"
        Registry["preprocess_ops.*<br/>Registry.lookup()"]
        OpsGeneral["pp/ops_general.py<br/>value_range, onehot, keep"]
        OpsImage["pp/ops_image.py<br/>decode, resize, crop"]
        OpsText["pp/ops_text.py<br/>tokenize, lower"]
    end
    
    subgraph "Device Distribution"
        StartGlobal["input_pipeline.start_global<br/>(data, mesh)"]
        TFToNumpy["tf_to_numpy()<br/>Convert to JAX arrays"]
        FSArray["make_fsarray_from_local_slice<br/>Global device arrays"]
    end
    
    TFDSDatasets --> TrainingFn
    CustomDS --> TrainingFn
    JSONL --> TrainingFn
    
    TrainingFn --> GetPreprocFn
    InferenceFn --> GetPreprocFn
    PPString --> GetPreprocFn
    
    GetPreprocFn --> Registry
    Registry --> OpsGeneral
    Registry --> OpsImage
    Registry --> OpsText
    
    TrainingFn --> StartGlobal
    InferenceFn --> StartGlobal
    StartGlobal --> TFToNumpy
    TFToNumpy --> FSArray
```

**Diagram: Data Pipeline Construction and Processing**

The data pipeline uses a domain-specific language (DSL) for preprocessing, where operations are specified as pipe-delimited strings. Operations are dynamically loaded from a registry and applied sequentially. The pipeline handles both training (with shuffling and augmentation) and inference modes (with padding for distributed evaluation).

**Sources:** [README.md:243-279]()

## Key Abstractions

### ConfigDict Hierarchy

Configuration files return hierarchical dictionaries with standard keys:

| Config Key | Purpose | Example Values |
|------------|---------|----------------|
| `model_name` | Model module to load | `"vit"`, `"mlp_mixer"`, `"proj.image_text.two_towers"` |
| `model` | Model constructor arguments | `{"variant": "B/16", "num_classes": 1000}` |
| `model_init` | Checkpoint to load | `"howto-i21k-B/16"`, `"gs://bucket/path.npz"` |
| `model_load` | Loading configuration | `{"dont_load": ["head/*"]}` |
| `input` | Dataset configuration | `{"data": {"dataset": "imagenet2012", "split": "train"}}` |
| `pp` | Preprocessing string | `"decode\|resize(224)\|value_range(-1,1)"` |
| `optax_name` | Optimizer type | `"adamw"`, `"sgd"` |
| `lr` | Learning rate | `0.001`, `{"base": 0.001, "scale_with_batchsize": True}` |
| `schedule` | LR schedule | `{"warmup_steps": 10000, "decay_type": "cosine"}` |
| `total_steps` | Training duration | `90_000`, `1_000_000` |
| `batch_size` | Global batch size | `1024`, `4096` |
| `evals` | Evaluation configurations | `{"fewshot": {...}, "val": {...}}` |
| `mesh` | Device mesh shape | `[["data", 4], ["model", 2]]` |
| `sharding` | Parameter sharding | `{"params/.*": "model"}` for FSDP |

**Sources:** [README.md:146-148]()

### Preprocessing Pipeline DSL

Preprocessing operations use a string-based DSL:

```
"decode|resize(224)|flip_lr|value_range(-1,1)|onehot(1000)"
```

Operations are parsed by splitting on `|`, extracting names and arguments, looking up in the registry, and applying sequentially. Common operations:

| Operation | Module | Purpose |
|-----------|--------|---------|
| `decode` | `ops_image` | Decode JPEG/PNG bytes |
| `resize(size)` | `ops_image` | Resize to square |
| `crop(size)` | `ops_image` | Random/center crop |
| `flip_lr` | `ops_image` | Random horizontal flip |
| `value_range(lo,hi)` | `ops_general` | Scale pixel values |
| `onehot(depth)` | `ops_general` | One-hot encode labels |
| `keep(keys)` | `ops_general` | Keep only specified keys |
| `tokenize` | `ops_text` | Tokenize text |

**Sources:** [README.md:244-279]()

### VANITY_NAMES Mapping

The `VANITY_NAMES` dictionary provides friendly names for pre-trained checkpoints:

```python
VANITY_NAMES = {
    "howto-i21k-B/16": "gs://vit_models/augreg/B_16-i21k-300ep-lr_0.001-aug_medium1-wd_0.1-do_0.0-sd_0.0.npz",
    "i1k-s16-90ep": "gs://big_vision/vit_s16_i1k_90ep.npz",
    "SigLIP B/16 224": "gs://big_vision/siglip/webli_en_b16_224_63724782.npz:img",
    "SigLIP2 B/16 256": "gs://big_vision/siglip2/siglip2_b16_256.npz:img",
    # ... many more
}
```

The `:img` suffix extracts the image encoder from two-tower checkpoints. This system enables easy reference to published model checkpoints in configuration files.

**Sources:** [big_vision/models/vit.py:436-502]()

## Project Organization

Project-specific code lives in the `proj/` namespace:

| Project Directory | Purpose |
|-------------------|---------|
| `proj/image_text/` | Image-text models (SigLIP, two-tower architecture) |
| `proj/paligemma/` | Vision-language model with Gemma LLM |
| `proj/jet/` | Normalizing flow generative model |
| `proj/jetformer/` | Multimodal autoregressive generation |
| `proj/uvim/` | Unified vision modeling |
| `proj/cappa/` | Captioning-based vision learning |
| `proj/distill/` | Knowledge distillation |
| `proj/gsam/` | Sharpness-aware minimization |

Each project typically includes:
- Custom trainer in `trainers/proj/{name}/`
- Model implementation in `models/proj/{name}/`
- Configuration files in `configs/proj/{name}/`
- Project-specific README with instructions

Projects may require specific commits to work (see [README.md:466-479]() for commit table).

**Sources:** [README.md:29-131](), [README.md:150-153]()

## Execution Patterns

### Local GPU Execution

```bash
python -m big_vision.train \
  --config big_vision/configs/vit_s16_i1k.py \
  --workdir workdirs/exp_name
```

### TPU Multi-Host Execution

```bash
gcloud compute tpus tpu-vm ssh $NAME --zone=$ZONE --worker=all \
  --command "TFDS_DATA_DIR=gs://$BUCKET/tensorflow_datasets \
             bash big_vision/run_tpu.sh \
             big_vision.train \
             --config big_vision/configs/vit_s16_i1k.py \
             --workdir gs://$BUCKET/workdir/exp_name"
```

### Configuration Overrides

```bash
python -m big_vision.train \
  --config big_vision/configs/transfer.py:model=vit-i21k-augreg-b/32,dataset=cifar10 \
  --workdir workdirs/exp_name \
  --config.lr=0.03 \
  --config.batch_size=512
```

The `:` syntax provides config variants, while `--config.key=value` overrides specific parameters.

**Sources:** [README.md:280-393]()

## Robustness and Persistence

The framework is designed for reliable long-running training:

- **Automatic resumption**: Training jobs resume from the last checkpoint when restarted with the same `--workdir`
- **Async checkpointing**: `GlobalAsyncCheckpointManager` saves checkpoints without blocking training
- **JSON logging**: Metrics written as line-delimited JSON for easy parsing
- **Multi-format outputs**: TensorBoard metrics, JSON logs, and standard logging
- **Interrupt handling**: Clean shutdown and checkpoint saving on interrupts

Log files contain JSON objects per line:
```json
{"step": 1000, "loss": 2.3, "accuracy": 0.65, "lr": 0.001}
{"step": 2000, "loss": 1.9, "accuracy": 0.72, "lr": 0.0009}
```

**Sources:** [README.md:155-173]()

---

# Page: Core Components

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

# Page: Training Orchestration

# Training Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/evaluators/common.py](big_vision/evaluators/common.py)
- [big_vision/pp/ops_general.py](big_vision/pp/ops_general.py)
- [big_vision/train.py](big_vision/train.py)

</details>



## Purpose and Scope

This document details the main training loop implementation in `train.py`, which serves as the central orchestrator for model training in big_vision. It covers how the training script coordinates model initialization, data loading, distributed computation, optimization, checkpointing, and evaluation. For model architecture details, see [Models](#2.3). For configuration patterns, see [Configuration System](#2.2). For evaluation specifics, see [Evaluation System](#5.3).

## Overview

The training orchestration system in `train.py` implements a standard supervised learning loop with JAX, featuring:

- **Configuration-driven setup**: All experiment parameters defined via `ConfigDict`
- **Distributed training**: JAX mesh-based sharding for multi-device/multi-host execution
- **Asynchronous operations**: Non-blocking checkpointing and metrics writing
- **Modular evaluation**: Pluggable evaluators that run at configured intervals
- **Checkpoint compatibility**: Resume from existing checkpoints or initialize from pretrained models

The main entry point is the `main` function at [big_vision/train.py:72-515](), which orchestrates all training components.

```mermaid
graph TB
    Entry["main(argv)<br/>[train.py:72]"]
    Init["Initialization Phase<br/>Lines 76-122"]
    Mesh["Device Mesh Setup<br/>Lines 130-149"]
    InputPipe["Input Pipeline<br/>Lines 157-182"]
    ModelOpt["Model & Optimizer<br/>Lines 190-222"]
    Shard["Sharding & Transfer<br/>Lines 234-258"]
    UpdateFn["update_fn Definition<br/>Lines 271-315"]
    Checkpoint["Checkpoint Loading<br/>Lines 323-369"]
    Evals["Evaluators Setup<br/>Lines 377-426"]
    Loop["Training Loop<br/>Lines 433-495"]
    Cleanup["Cleanup & Sync<br/>Lines 497-514"]
    
    Entry --> Init
    Init --> Mesh
    Mesh --> InputPipe
    InputPipe --> ModelOpt
    ModelOpt --> Shard
    Shard --> UpdateFn
    UpdateFn --> Checkpoint
    Checkpoint --> Evals
    Evals --> Loop
    Loop --> Cleanup
```

**Diagram: Training Orchestration Flow**

Sources: [big_vision/train.py:72-515]()

## Initialization Phase

The initialization phase sets up logging, preprocessing modules, and global configuration.

### Environment Setup

The training script first initializes the JAX distributed environment and configures TensorFlow:

```python
# Multi-host initialization for TPU pods
if os.environ.get("BV_JAX_INIT"):
    jax.distributed.initialize()

# Prevent TF from using GPUs
tf.config.set_visible_devices([], "GPU")
```

Key JAX configurations are set at the module level:
- **Transfer guard**: Prevents implicit host-device transfers at [big_vision/train.py:63]()
- **Threefry partitionable**: Enables efficient RNG splitting at [big_vision/train.py:65]()

### Preprocessing Module Registration

The training script dynamically imports preprocessing modules specified in the configuration:

```python
for m in config.get("pp_modules", ["ops_general", "ops_image", "ops_text"]):
    importlib.import_module(f"big_vision.pp.{m}")
```

This registration pattern allows preprocessing operations to be discovered via the registry system. See [Preprocessing Pipeline](#2.4) for details.

### Logging and Metrics

Logging infrastructure is initialized at [big_vision/train.py:111-122]():

| Component | Purpose |
|-----------|---------|
| `BigVisionMetricWriter` | Writes metrics to TensorBoard format |
| `ThreadPool` | Executes async operations like logging |
| `u.chrono` | Tracks timing information and training progress |
| `write_note` | Logs formatted messages from process 0 |

Sources: [big_vision/train.py:76-122]()

## Device Mesh and Sharding

The training script creates a JAX device mesh to organize devices for distributed computation.

```mermaid
graph LR
    ConfigMesh["config.mesh<br/>[(axis, size), ...]"]
    CreateMesh["u.create_device_mesh()<br/>[train.py:139]"]
    Mesh["jax.sharding.Mesh<br/>Device organization"]
    ReplSharding["repl_sharding<br/>NamedSharding(mesh, P())"]
    DevicesFlat["devices_flat<br/>Consistent device order"]
    ShardingRules["config.sharding_rules<br/>[(logical, mesh), ...]"]
    
    ConfigMesh --> CreateMesh
    CreateMesh --> Mesh
    Mesh --> ReplSharding
    Mesh --> DevicesFlat
    ShardingRules --> Mesh
```

**Diagram: Device Mesh Configuration**

### Mesh Creation

The mesh is created based on configuration at [big_vision/train.py:133-149]():

```python
config_mesh = config.get("mesh", [("data", jax.device_count())])
mesh = u.create_device_mesh(
    config_mesh,
    allow_split_physical_axes=config.get("mesh_allow_split_physical_axes", False))
```

Default mesh: All devices along the "data" axis for data parallelism.

### Sharding Rules

Sharding rules map logical axis names to mesh axis names:

```python
sharding_rules = config.get("sharding_rules", [("act_batch", "data")])
```

These rules are used with `nn.logical_axis_rules` context to automatically infer parameter and activation sharding. See [Sharding and Distributed Training](#2.7) for details.

### Device Order Consistency

The `devices_flat` variable establishes a consistent device ordering at [big_vision/train.py:149]():

```python
devices_flat = mesh.devices.flatten()
```

This ordering is critical for:
- Input pipeline device placement
- Update step execution
- Evaluator data distribution

Sources: [big_vision/train.py:130-149]()

## Input Pipeline Setup

The training script creates the data pipeline early to allow prefetching while initialization continues.

### Dataset Creation

The dataset is created via `input_pipeline.training()` at [big_vision/train.py:168]():

```python
train_ds, ntrain_img = input_pipeline.training(config.input)
```

Returns:
- `train_ds`: TensorFlow dataset with preprocessing applied
- `ntrain_img`: Total number of training examples

### Batch Size Validation

The script validates that batch size is evenly divisible by device count at [big_vision/train.py:158-166]():

```python
batch_size = config.input.batch_size
if batch_size % jax.device_count() != 0:
    raise ValueError(f"Batch size ({batch_size}) must "
                     f"be divisible by device number ({jax.device_count()})")
```

This ensures each device receives the same number of examples per step.

### Step Calculation

Training steps are computed using the `u.steps()` helper at [big_vision/train.py:170-172]():

```python
total_steps = u.steps("total", config, ntrain_img, batch_size)
def get_steps(name, default=ValueError, cfg=config):
    return u.steps(name, cfg, ntrain_img, batch_size, total_steps, default)
```

The `get_steps` function allows flexible specification of intervals in steps, epochs, examples, or percentages.

### Data Prefetching

The iterator is started immediately to begin prefetching at [big_vision/train.py:181-182]():

```python
n_prefetch = config.get("prefetch_to_device", 1)
train_iter = input_pipeline.start_global(train_ds, devices_flat, n_prefetch)
```

The `start_global` function shards data across devices and prefetches `n_prefetch` batches ahead. See [Input Pipeline](#2.6) for implementation details.

Sources: [big_vision/train.py:157-182]()

## Model and Optimizer Creation

Model and optimizer creation uses lazy initialization to infer shapes before actual allocation.

```mermaid
graph TB
    subgraph "Model Creation"
        ModelMod["importlib.import_module<br/>big_vision.models.{name}"]
        ModelClass["model_mod.Model<br/>Instantiate with config"]
        InitFn["init(rng)<br/>[train.py:195]"]
    end
    
    subgraph "Shape Inference"
        DummyBatch["Dummy batch from<br/>train_ds.element_spec"]
        ParamsShape["jax.eval_shape(init, rng)<br/>[train.py:215]"]
        OptShape["jax.eval_shape(tx.init, params_shape)<br/>[train.py:220]"]
    end
    
    subgraph "Optimizer Construction"
        OptaxMake["bv_optax.make()<br/>[train.py:218]"]
        TX["tx: GradientTransformation"]
        SchedFns["sched_fns: List[Callable]<br/>Learning rate schedules"]
    end
    
    ModelMod --> ModelClass
    ModelClass --> InitFn
    InitFn --> DummyBatch
    DummyBatch --> ParamsShape
    ParamsShape --> OptaxMake
    OptaxMake --> TX
    OptaxMake --> SchedFns
    TX --> OptShape
```

**Diagram: Model and Optimizer Initialization**

### Model Instantiation

The model is dynamically loaded at [big_vision/train.py:191-193]():

```python
model_mod = importlib.import_module(f"big_vision.models.{config.model_name}")
model = model_mod.Model(
    num_classes=config.num_classes, **config.get("model", {}))
```

### Initialization Function

The `init` function creates initial parameters at [big_vision/train.py:195-205]():

```python
def init(rng):
    batch = jax.tree.map(lambda x: jnp.zeros(x.shape, x.dtype.as_numpy_dtype),
                         train_ds.element_spec)
    params = model.init(rng, batch["image"])["params"]
    
    # Optional head bias initialization
    if "init_head_bias" in config:
        params["head"]["bias"] = jnp.full_like(params["head"]["bias"],
                                               config["init_head_bias"])
    return params
```

The function creates a dummy batch from the dataset's element spec to avoid materializing real data.

### Shape Inference

Shape inference uses `jax.eval_shape` to avoid materializing large arrays at [big_vision/train.py:213-220]():

```python
rng, rng_init = jax.random.split(rng)
params_shape = jax.eval_shape(init, rng_init)

tx, sched_fns = bv_optax.make(config, nn.unbox(params_shape), sched_kw=dict(
    total_steps=total_steps, batch_size=batch_size, data_size=ntrain_img))
opt_shape = jax.eval_shape(tx.init, params_shape)
```

This allows determining memory requirements before allocation.

### Schedule Functions

Schedule functions are JIT-compiled for CPU execution at [big_vision/train.py:222]():

```python
sched_fns_cpu = [u.jit_cpu()(sched_fn) for sched_fn in sched_fns]
```

This enables efficient schedule evaluation during training without device transfers. See [Optimization](#2.5) for optimizer details.

Sources: [big_vision/train.py:190-227]()

## Training State and Sharding

The training state contains all parameters and optimizer state, with sharding inferred from configuration.

```mermaid
graph TB
    subgraph "Training State Structure"
        TrainState["train_state: Dict"]
        Params["params:<br/>Model parameters"]
        Opt["opt:<br/>Optimizer state"]
    end
    
    subgraph "Sharding Inference"
        Strategy["config.sharding_strategy<br/>[(regex, strategy), ...]<br/>Default: [(.*, replicate)]"]
        LogicalRules["nn.logical_axis_rules<br/>sharding_rules context"]
        InferShard["bv_sharding.infer_sharding()<br/>[train.py:239]"]
        TrainStateSharding["train_state_sharding:<br/>PyTree of NamedSharding"]
    end
    
    subgraph "Materialization"
        JitInit["jax.jit(init,<br/>out_shardings=...)<br/>[train.py:247]"]
        JitTxInit["jax.jit(tx.init,<br/>out_shardings=...)<br/>[train.py:248]"]
        MaterializedParams["Sharded params on devices"]
        MaterializedOpt["Sharded opt state on devices"]
    end
    
    Strategy --> InferShard
    LogicalRules --> InferShard
    Params --> InferShard
    Opt --> InferShard
    InferShard --> TrainStateSharding
    
    TrainStateSharding --> JitInit
    TrainStateSharding --> JitTxInit
    JitInit --> MaterializedParams
    JitTxInit --> MaterializedOpt
    MaterializedParams --> TrainState
    MaterializedOpt --> TrainState
```

**Diagram: Training State Sharding**

### Sharding Strategy

Sharding strategy is specified as regex patterns at [big_vision/train.py:234-240]():

```python
train_state_shape = {"params": params_shape, "opt": opt_shape}

strategy = config.get("sharding_strategy", [(".*", "replicate")])
with nn.logical_axis_rules(sharding_rules):
    train_state_sharding = bv_sharding.infer_sharding(
        train_state_shape, strategy=strategy, mesh=mesh)
```

Common strategies:
- `[(".*", "replicate")]`: Replicate all parameters (default)
- `[(".*", "fsdp")]`: Fully-sharded data parallel
- `[("embed.*", "fsdp"), (".*", "replicate")]`: Shard embeddings, replicate rest

### Parameter Materialization

Parameters are materialized with inferred sharding at [big_vision/train.py:242-248]():

```python
rng_init = u.reshard(rng_init, repl_sharding)

# Parameters and optimizer are now global (distributed) jax arrays
params = jax.jit(init, out_shardings=train_state_sharding["params"])(rng_init)
opt = jax.jit(tx.init, out_shardings=train_state_sharding["opt"])(params)
```

Using `jax.jit` with `out_shardings` ensures arrays are created with the correct sharding directly, avoiding resharding overhead.

### Training State Assembly

The final training state is created at [big_vision/train.py:254-258]():

```python
rng, rng_loop = jax.random.split(rng, 2)
rng_loop = u.reshard(rng_loop, repl_sharding)

train_state = nn.unbox({"params": params, "opt": opt})
```

The `nn.unbox` call removes Flax's `AxisMetadata` annotations, converting to plain JAX arrays.

Sources: [big_vision/train.py:234-263]()

## The Update Function

The `update_fn` is the core training step, JIT-compiled for efficiency.

```mermaid
graph TB
    subgraph "Function Signature"
        UpdateFn["update_fn(train_state, rng, batch)<br/>[train.py:275]"]
        Donate["donate_argnums=(0,)<br/>Donate train_state"]
        OutShard["out_shardings=<br/>(train_state_sharding, repl_sharding)"]
    end
    
    subgraph "RNG Management"
        StepCount["bv_optax.get_count(opt)<br/>Current step"]
        FoldIn["jax.random.fold_in(rng, step_count)<br/>[train.py:281]"]
        RngModel["rng_model for dropout"]
    end
    
    subgraph "Optional Mixup"
        MixupCheck["if config.get('mixup')"]
        ShardedMixup["shard_map(u.get_mixup)<br/>[train.py:286-290]"]
        MixedData["Mixed images, labels"]
    end
    
    subgraph "Loss and Gradients"
        LossFn["loss_fn(params)<br/>[train.py:295]"]
        ModelApply["model.apply(params, images,<br/>train=True, rngs={'dropout': ...})"]
        XEntLoss["u.sigmoid_xent or u.softmax_xent"]
        ValueAndGrad["jax.value_and_grad(loss_fn)<br/>[train.py:303]"]
    end
    
    subgraph "Parameter Update"
        TxUpdate["tx.update(grads, opt, params)<br/>[train.py:304]"]
        ApplyUpdates["optax.apply_updates(params, updates)<br/>[train.py:305]"]
        NewParams["Updated params"]
        NewOpt["Updated opt state"]
    end
    
    subgraph "Measurements"
        TrainingLoss["training_loss: scalar"]
        L2Grads["l2_grads: gradient norm"]
        L2Params["l2_params: parameter norm"]
        L2Updates["l2_updates: update norm"]
    end
    
    UpdateFn --> Donate
    UpdateFn --> OutShard
    UpdateFn --> StepCount
    StepCount --> FoldIn
    FoldIn --> MixupCheck
    MixupCheck --> ShardedMixup
    ShardedMixup --> LossFn
    LossFn --> ModelApply
    ModelApply --> XEntLoss
    XEntLoss --> ValueAndGrad
    ValueAndGrad --> TxUpdate
    TxUpdate --> ApplyUpdates
    ApplyUpdates --> NewParams
    ApplyUpdates --> NewOpt
    
    ValueAndGrad --> TrainingLoss
    ValueAndGrad --> L2Grads
    NewParams --> L2Params
    ApplyUpdates --> L2Updates
```

**Diagram: Update Function Structure**

### Function Decoration

The update function is decorated with JIT compilation at [big_vision/train.py:271-274]():

```python
@functools.partial(
    jax.jit,
    donate_argnums=(0,),
    out_shardings=(train_state_sharding, repl_sharding))
def update_fn(train_state, rng, batch):
```

Key decorations:
- `donate_argnums=(0,)`: Allows JAX to reuse `train_state` buffer, saving memory
- `out_shardings`: Specifies output sharding to avoid resharding

### RNG Folding

A deterministic per-step RNG is created at [big_vision/train.py:280-281]():

```python
step_count = bv_optax.get_count(train_state["opt"], jittable=True)
rng = jax.random.fold_in(rng, step_count)
```

This ensures reproducible randomness at each step while maintaining statistical independence.

### Mixup Augmentation

Optional mixup is applied with `shard_map` at [big_vision/train.py:283-290]():

```python
if config.get("mixup") and config.mixup.p:
    sharded_mixup_fn = shard_map(
        u.get_mixup(rng, config.mixup.p),
        mesh=jax.sharding.Mesh(devices_flat, ("data",)),
        in_specs=P("data"), out_specs=(P(), P("data"), P("data")))
    rng, (images, labels), _ = sharded_mixup_fn(images, labels)
```

The `shard_map` ensures mixup runs independently on each device, avoiding cross-device communication.

### Loss Computation

Loss is computed via value_and_grad at [big_vision/train.py:295-303]():

```python
def loss_fn(params):
    logits, _ = model.apply(
        {"params": params}, images,
        train=True, rngs={"dropout": rng_model})
    return getattr(u, config.get("loss", "sigmoid_xent"))(
        logits=logits, labels=labels)

params, opt = train_state["params"], train_state["opt"]
loss, grads = jax.value_and_grad(loss_fn)(params)
```

### Parameter Update

Parameters are updated using the optimizer at [big_vision/train.py:304-305]():

```python
updates, opt = tx.update(grads, opt, params)
params = optax.apply_updates(params, updates)
```

### Diagnostic Measurements

Several diagnostic metrics are computed at [big_vision/train.py:307-313]():

| Measurement | Formula | Purpose |
|-------------|---------|---------|
| `training_loss` | Loss value | Monitor convergence |
| `l2_grads` | `sqrt(sum(g^2))` | Detect exploding gradients |
| `l2_params` | `sqrt(sum(p^2))` | Monitor parameter magnitude |
| `l2_updates` | `sqrt(sum(u^2))` | Monitor update magnitude |

Sources: [big_vision/train.py:271-315]()

## Checkpoint Management

The training script supports resuming from checkpoints and initializing from pretrained models.

```mermaid
graph TB
    subgraph "Checkpoint Decision Tree"
        Start["Checkpoint Loading<br/>[train.py:323]"]
        CheckExisting["save_ckpt_path exists<br/>with -LAST suffix?"]
        CheckResume["config.resume set?"]
        CheckModelInit["config.model_init set?"]
        TrainScratch["Train from scratch"]
    end
    
    subgraph "Resume from Checkpoint"
        ResumeLoad["u.load_checkpoint_ts()<br/>[train.py:347]"]
        LoadState["Load train_state"]
        LoadChrono["Load chrono timing state"]
    end
    
    subgraph "Initialize from Pretrained"
        ModelLoad["model_mod.load()<br/>[train.py:357]"]
        LoadParams["Load only params"]
        Reshard["u.reshard() to correct sharding<br/>[train.py:363]"]
    end
    
    subgraph "Checkpoint Manager"
        CkptMngr["GlobalAsyncCheckpointManager<br/>[train.py:336]"]
        AsyncSave["Non-blocking checkpoint saves"]
    end
    
    Start --> CheckExisting
    CheckExisting -->|Yes| ResumeLoad
    CheckExisting -->|No| CheckResume
    CheckResume -->|Yes| ResumeLoad
    CheckResume -->|No| CheckModelInit
    CheckModelInit -->|Yes| ModelLoad
    CheckModelInit -->|No| TrainScratch
    
    ResumeLoad --> LoadState
    ResumeLoad --> LoadChrono
    
    ModelLoad --> LoadParams
    LoadParams --> Reshard
    
    CkptMngr --> AsyncSave
```

**Diagram: Checkpoint Loading Logic**

### Loading Priority

Checkpoint loading follows a priority order at [big_vision/train.py:323-332]():

1. **Resume existing**: If `save_ckpt_path` has a `-LAST` file, resume from there
2. **Resume configured**: If `config.resume` is set, load that checkpoint
3. **Initialize from pretrained**: If `config.model_init` is set, load those parameters
4. **Train from scratch**: Otherwise, use freshly initialized parameters

### Resume from Checkpoint

When resuming, the full training state is loaded at [big_vision/train.py:338-352]():

```python
if resume_ckpt_path:
    write_note(f"Resuming training from checkpoint {resume_ckpt_path}...")
    jax.tree.map(lambda x: x.delete(), train_state)
    del train_state
    shardings = {
        **train_state_sharding,
        "chrono": jax.tree.map(lambda _: repl_sharding, u.chrono.save()),
    }
    loaded = u.load_checkpoint_ts(
        resume_ckpt_path, tree=shardings, shardings=shardings)
    train_state = {key: loaded[key] for key in train_state_sharding.keys()}
    u.chrono.load(jax.device_get(loaded["chrono"]))
```

This loads both model parameters and timing state (`u.chrono`), allowing training to continue seamlessly.

### Initialize from Pretrained

When initializing from pretrained, only parameters are loaded at [big_vision/train.py:353-368]():

```python
elif config.get("model_init"):
    write_note(f"Initialize model from {config.model_init}...")
    train_state["params"] = model_mod.load(
        train_state["params"], config.model_init, config.get("model"),
        **config.get("model_load", {}))
    
    # Reshard if necessary
    train_state["params"] = u.reshard(
        train_state["params"], train_state_sharding["params"])
```

The `model_load` config can specify parameters to exclude (e.g., `dont_load: ['head/*']`). See [Transfer Learning](#5.1) for details.

### Checkpoint Saving

Checkpoints are saved asynchronously during training at [big_vision/train.py:464-483]():

```python
if save_ckpt_path and (
    (keep := u.itstime(step, keep_ckpt_steps, total_steps, first=False))
    or u.itstime(step, get_steps("ckpt", None), total_steps, first=True)
):
    u.chrono.pause(wait_for=train_state)
    
    ckpt = {**train_state}
    
    # Broadcast chrono state to all hosts
    with jax.transfer_guard("allow"):
        chrono_ckpt = multihost_utils.broadcast_one_to_all(u.chrono.save())
    chrono_shardings = jax.tree.map(lambda _: repl_sharding, chrono_ckpt)
    ckpt = ckpt | {"chrono": u.reshard(chrono_ckpt, chrono_shardings)}
    
    u.save_checkpoint_ts(ckpt_mngr, ckpt, save_ckpt_path, step, keep)
    u.chrono.resume()
```

Key features:
- **Async saving**: Uses `GlobalAsyncCheckpointManager` for non-blocking writes
- **Timing pause**: Training time excludes checkpoint I/O
- **Keep logic**: Saves permanent checkpoints at configured intervals

Sources: [big_vision/train.py:323-369](), [big_vision/train.py:464-483]()

## Evaluation Integration

Evaluators run at configured intervals to assess model performance.

### Evaluator Initialization

Evaluators are lazily initialized at [big_vision/train.py:396-404]():

```python
@functools.lru_cache(maxsize=None)
def evaluators():
    return eval_common.from_config(
        config, eval_fns,
        lambda s: write_note(f"Init evaluator: {s}…\n{u.chrono.note}"),
        lambda key, cfg: get_steps(key, default=None, cfg=cfg),
        devices_flat,
    )
```

The `@functools.lru_cache` decorator ensures evaluators are only created once, when first needed.

### Evaluation Functions

The training script provides two evaluation functions at [big_vision/train.py:380-394]():

```python
def eval_logits_fn(train_state, batch):
    logits, out = model.apply({"params": train_state["params"]}, batch["image"])
    return logits, out

def eval_loss_fn(train_state, batch):
    logits, _ = model.apply({"params": train_state["params"]}, batch["image"])
    loss_fn = getattr(u, config.get("loss", "sigmoid_xent"))
    return {
        "loss": loss_fn(logits=logits, labels=batch["labels"], reduction=False)
    }

eval_fns = {
    "predict": eval_logits_fn,
    "loss": eval_loss_fn,
}
```

These functions are passed to evaluators, which JIT-compile them internally.

### Evaluation Timing

Evaluations run at two points:

1. **Initial/Final evaluation** at [big_vision/train.py:415-426](): Before training starts (step 0) or after completion
2. **During training** at [big_vision/train.py:485-494](): At configured intervals

```python
for (name, evaluator, log_steps, prefix) in evaluators():
    if u.itstime(step, log_steps, total_steps, first=False, last=True):
        u.chrono.pause(wait_for=train_state)
        write_note(f"{name} evaluation...\n{u.chrono.note}")
        with u.chrono.log_timing(f"z/secs/eval/{name}"):
            with mesh, nn.logical_axis_rules(sharding_rules):
                for key, value in evaluator.run(train_state):
                    mw.measure(f"{prefix}{key}", jax.device_get(value))
        u.chrono.resume()
```

Key features:
- **Timing exclusion**: Evaluation time is paused from training time
- **Sharding context**: Evaluators run with mesh and sharding rules
- **Metric collection**: Results are written to metrics writer

Sources: [big_vision/train.py:377-426](), [big_vision/train.py:485-494]()

## Main Training Loop

The main training loop executes update steps and coordinates checkpointing and evaluation.

```mermaid
graph TB
    LoopStart["for step, batch in<br/>zip(range(first_step+1, total_steps+1), train_iter)<br/>[train.py:436]"]
    StepStart["mw.step_start(step)"]
    
    subgraph "Update Step"
        Profiler["StepTraceAnnotation"]
        Timing["u.chrono.log_timing"]
        MeshContext["with mesh, nn.logical_axis_rules"]
        UpdateCall["train_state, measurements =<br/>update_fn(train_state, rng_loop, batch)<br/>[train.py:442]"]
    end
    
    subgraph "Profiling"
        ProfCheck["jax.process_index() == 0"]
        StartStopProf["u.startstop_prof()<br/>Profile first N steps"]
    end
    
    subgraph "Logging"
        LogCheck["u.itstime(step, log_training_steps)"]
        LogSchedules["Log schedule values"]
        LogMeasurements["Log training metrics"]
        LogChrono["u.chrono.tick(step)"]
        NaNCheck["Check for NaN/inf"]
    end
    
    subgraph "Checkpointing"
        CkptCheck["u.itstime(step, ckpt_steps)"]
        SaveCkpt["u.save_checkpoint_ts()<br/>Async save"]
    end
    
    subgraph "Evaluation"
        EvalCheck["u.itstime(step, eval_steps)"]
        RunEvals["evaluator.run(train_state)"]
        LogEvals["Log eval metrics"]
    end
    
    StepEnd["mw.step_end()"]
    
    LoopStart --> StepStart
    StepStart --> Profiler
    Profiler --> Timing
    Timing --> MeshContext
    MeshContext --> UpdateCall
    
    UpdateCall --> ProfCheck
    ProfCheck --> StartStopProf
    
    StartStopProf --> LogCheck
    LogCheck --> LogSchedules
    LogSchedules --> LogMeasurements
    LogMeasurements --> LogChrono
    LogChrono --> NaNCheck
    
    NaNCheck --> CkptCheck
    CkptCheck --> SaveCkpt
    
    SaveCkpt --> EvalCheck
    EvalCheck --> RunEvals
    RunEvals --> LogEvals
    
    LogEvals --> StepEnd
    StepEnd --> LoopStart
```

**Diagram: Training Loop Structure**

### Loop Initialization

The loop iterates over steps and batches at [big_vision/train.py:436]():

```python
write_note("Starting training loop, compiling the first step...")
for step, batch in zip(range(first_step + 1, total_steps + 1), train_iter):
```

The `first_step` is determined from the optimizer state, allowing seamless resumption.

### Step Execution

Each step executes within profiling and timing contexts at [big_vision/train.py:439-442]():

```python
with jax.profiler.StepTraceAnnotation("train_step", step_num=step):
    with u.chrono.log_timing("z/secs/update0", noop=step > first_step + 1):
        with mesh, nn.logical_axis_rules(sharding_rules):
            train_state, measurements = update_fn(train_state, rng_loop, batch)
```

The first step triggers JIT compilation; subsequent steps are fast.

### Training Metrics

Training metrics are logged at configured intervals at [big_vision/train.py:449-461]():

```python
if (u.itstime(step, get_steps("log_training"), total_steps, host=0)
    or u.chrono.warmup and jax.process_index() == 0):
    for i, sched_fn_cpu in enumerate(sched_fns_cpu):
        mw.measure(f"global_schedule{i if i else ''}",
                   sched_fn_cpu(u.put_cpu(step - 1)))
    measurements = jax.device_get(measurements)
    for name, value in measurements.items():
        mw.measure(name, value)
    u.chrono.tick(step)
```

Logged metrics include:
- Learning rate schedules
- Training loss
- Gradient/parameter/update norms
- Timing information

### NaN Detection

The script checks for numerical instability at [big_vision/train.py:458-461]():

```python
for k in ("training_loss", "l2_grads", "l2_updates", "l2_params"):
    if not np.isfinite(measurements.get(k, 0.0)):
        raise RuntimeError(f"{k} became nan or inf somewhere within steps "
                           f"[{step - get_steps('log_training')}, {step}]")
```

This immediately halts training if NaN or inf values appear.

### Cleanup

After training completes, cleanup operations run at [big_vision/train.py:497-514]():

```python
# Stop profiler
if jax.process_index() == 0 and prof is not None:
    u.startstop_prof(prof)

write_note(f"Done!\n{u.chrono.note}")

pool.close()
pool.join()
mw.close()
if ckpt_mngr:
    ckpt_mngr.wait_until_finished()

# Synchronize all hosts
u.sync()

u.maybe_cleanup_workdir(workdir, flags.FLAGS.cleanup, info)
```

This ensures all async operations complete and optionally deletes the workdir.

Sources: [big_vision/train.py:433-514]()

## Summary Table

| Component | Key Functions/Classes | Configuration |
|-----------|----------------------|---------------|
| **Entry Point** | `main()` at [train.py:72]() | `--config`, `--workdir` flags |
| **Mesh Setup** | `u.create_device_mesh()` | `config.mesh`, `config.sharding_rules` |
| **Input Pipeline** | `input_pipeline.training()`, `start_global()` | `config.input` |
| **Model** | `model_mod.Model`, `init()` | `config.model_name`, `config.model` |
| **Optimizer** | `bv_optax.make()`, `tx.update()` | `config.optax_name`, `config.schedule` |
| **Update Step** | `update_fn()` at [train.py:275]() | `config.loss`, `config.mixup` |
| **Checkpoints** | `GlobalAsyncCheckpointManager`, `u.load_checkpoint_ts()` | `config.resume`, `config.model_init` |
| **Evaluation** | `eval_common.from_config()` | `config.evals` |
| **Training Loop** | Main loop at [train.py:436]() | `config.total_steps` |

Sources: [big_vision/train.py:1-519]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/common_fewshot.py](big_vision/configs/common_fewshot.py)
- [big_vision/configs/load_and_eval.py](big_vision/configs/load_and_eval.py)
- [big_vision/configs/transfer.py](big_vision/configs/transfer.py)
- [big_vision/evaluators/common.py](big_vision/evaluators/common.py)
- [big_vision/pp/ops_general.py](big_vision/pp/ops_general.py)
- [big_vision/train.py](big_vision/train.py)

</details>



## Purpose and Scope

The Configuration System provides a declarative, Python-based approach to defining experiments in big_vision. It uses `ml_collections.ConfigDict` to specify all aspects of training, evaluation, and model initialization through human-readable configuration files. This system enables reproducible experiments and flexible parameter sweeps without modifying core code.

For information about model initialization and checkpoint loading, see [Models](#2.3). For transfer learning workflows, see [Transfer Learning](#5.1). For evaluation configuration, see [Evaluation System](#5.3).

## Architecture Overview

The configuration system consists of Python files that define a `get_config()` function returning a `ConfigDict` object. These configuration files are passed to training scripts via command-line flags and parsed at runtime.

```mermaid
graph TB
    subgraph "Configuration Files"
        ConfigFile["config.py<br/>get_config()"]
        TransferConfig["transfer.py<br/>_set_model()<br/>_set_dataset()"]
        EvalConfig["load_and_eval.py<br/>eval_only()"]
        CommonConfig["common_fewshot.py<br/>get_fewshot_lsr()"]
    end
    
    subgraph "Configuration Entry Point"
        GetConfig["get_config(arg)"]
        ParseArg["bvcc.parse_arg()"]
        ConfigDict["ConfigDict"]
    end
    
    subgraph "CLI Integration"
        Flags["config_flags.DEFINE_config_file()"]
        CLIArgs["--config path/to/config.py:args"]
        CLIOverrides["--config.lr=0.01"]
    end
    
    subgraph "Training Consumption"
        TrainMain["train.py main()"]
        FlagsConfig["flags.FLAGS.config"]
        ConfigSections["config.model<br/>config.input<br/>config.optax_name<br/>config.evals"]
    end
    
    CLIArgs --> Flags
    CLIOverrides --> Flags
    Flags --> FlagsConfig
    
    ConfigFile --> GetConfig
    TransferConfig --> GetConfig
    EvalConfig --> GetConfig
    CommonConfig --> GetConfig
    
    GetConfig --> ParseArg
    ParseArg --> ConfigDict
    
    FlagsConfig --> TrainMain
    ConfigDict --> TrainMain
    TrainMain --> ConfigSections
```

**Sources:** [big_vision/train.py:50-51](), [big_vision/train.py:82](), [big_vision/configs/transfer.py:152-186](), [big_vision/configs/load_and_eval.py:41-54]()

## Configuration Structure

A `ConfigDict` is organized hierarchically into logical sections that correspond to different subsystems of the training framework.

### Core Configuration Sections

| Section | Purpose | Key Parameters |
|---------|---------|----------------|
| `model` | Model architecture configuration | `variant`, `pool_type`, `posemb`, `scan` |
| `model_name` | Model module to load | `"vit"`, `"bit_paper"`, `"mlp_mixer"` |
| `model_init` | Checkpoint initialization path | `"howto-i21k-B/32"`, `"M-imagenet2012"` |
| `model_load` | Selective parameter loading | `dont_load=['head/kernel', 'head/bias']` |
| `input` | Data pipeline configuration | `batch_size`, `data`, `pp`, `shuffle_buffer_size` |
| `optax_name` | Optimizer specification | `"big_vision.momentum_hp"`, `"scale_by_adam"` |
| `schedule` | Learning rate schedule | `warmup_steps`, `decay_type`, `cooldown_steps` |
| `evals` | Evaluation configurations | Dictionary of evaluator configs |
| `mesh` | Device mesh specification | `[('data', -1)]`, `[('fsdp', 8)]` |
| `sharding_strategy` | Parameter sharding rules | `[('.*', 'fsdp(axis="data")')]` |

**Sources:** [big_vision/configs/transfer.py:157-186](), [big_vision/train.py:82-96]()

### Hierarchical ConfigDict Structure

```mermaid
graph TB
    Root["ConfigDict"]
    
    Model["config.model<br/>{variant, pool_type, ...}"]
    ModelName["config.model_name<br/>'vit'"]
    ModelInit["config.model_init<br/>'howto-i21k-B/32'"]
    ModelLoad["config.model_load<br/>{dont_load: [...]}"]
    
    Input["config.input<br/>{batch_size, data, pp}"]
    InputData["config.input.data<br/>{name, split}"]
    InputPP["config.input.pp<br/>'decode|resize(224)|...'"]
    
    Optax["config.optax_name<br/>'big_vision.momentum_hp'"]
    LR["config.lr<br/>0.01"]
    Schedule["config.schedule<br/>{warmup_steps, decay_type}"]
    GradClip["config.grad_clip_norm<br/>1.0"]
    
    Evals["config.evals<br/>{val: {...}, test: {...}}"]
    EvalVal["config.evals.val<br/>{type, data, pp_fn, loss_name}"]
    EvalTest["config.evals.test"]
    
    Mesh["config.mesh<br/>[('data', -1)]"]
    Sharding["config.sharding_strategy<br/>[('.*', 'replicate')]"]
    
    Root --> Model
    Root --> ModelName
    Root --> ModelInit
    Root --> ModelLoad
    Root --> Input
    Root --> Optax
    Root --> LR
    Root --> Schedule
    Root --> GradClip
    Root --> Evals
    Root --> Mesh
    Root --> Sharding
    
    Input --> InputData
    Input --> InputPP
    
    Evals --> EvalVal
    Evals --> EvalTest
```

**Sources:** [big_vision/configs/transfer.py:157-186](), [big_vision/configs/load_and_eval.py:57-70]()

## Configuration Entry Point

Every configuration file must define a `get_config()` function that accepts an optional string argument and returns a `ConfigDict`.

### The get_config Function

[big_vision/configs/transfer.py:152-186]() demonstrates the standard pattern:

```python
def get_config(arg=None):
  """Config for adaptation."""
  arg = bvcc.parse_arg(arg, model='vit', dataset='cifar10', crop='resmall_crop',
                       h_res=448, l_res=384, batch_size=512, fsdp=False,
                       runlocal=False)
  config = mlc.ConfigDict()
  
  # Set up input pipeline
  config.input = {}
  config.input.batch_size = arg.batch_size if not arg.runlocal else 8
  config.input.shuffle_buffer_size = 50_000 if not arg.runlocal else 100
  
  # Set up optimizer
  config.optax_name = 'big_vision.momentum_hp'
  config.grad_clip_norm = 1.0
  config.lr = 0.01
  
  # Use helper functions to configure model and dataset
  _set_dataset(config, arg.dataset, arg.crop, arg.h_res, arg.l_res)
  _set_model(config, arg.model)
  
  return config
```

### Argument Parsing with bvcc.parse_arg

The `bvcc.parse_arg()` utility parses the argument string passed to `get_config()`:

- **Format:** `"key1=value1,key2=value2"`
- **Usage:** Command-line: `--config path/to/config.py:model=vit,dataset=cifar10`
- **Defaults:** Specified in the `parse_arg()` call
- **Type conversion:** Automatic (strings, numbers, booleans)

**Sources:** [big_vision/configs/transfer.py:154-156](), [big_vision/configs/load_and_eval.py:58]()

## Configuration Types

### Training Configurations

Standard training configurations define all components needed for training from scratch.

```mermaid
graph LR
    TrainConfig["Training Config"]
    
    ModelSpec["Model Specification<br/>model_name, model"]
    DataSpec["Data Pipeline<br/>input.data, input.pp<br/>input.batch_size"]
    OptSpec["Optimizer<br/>optax_name, lr<br/>schedule, grad_clip_norm"]
    EvalSpec["Evaluators<br/>evals.val, evals.test"]
    StepSpec["Training Schedule<br/>total_steps<br/>log_training_steps<br/>ckpt_steps"]
    
    TrainConfig --> ModelSpec
    TrainConfig --> DataSpec
    TrainConfig --> OptSpec
    TrainConfig --> EvalSpec
    TrainConfig --> StepSpec
```

**Sources:** [big_vision/configs/transfer.py:157-186]()

### Transfer Learning Configurations

Transfer learning configurations extend training configs with checkpoint initialization and selective parameter loading.

[big_vision/configs/transfer.py:39-64]() shows the transfer pattern:

```python
def _set_model(config, model):
  """Load pre-trained models: vit or bit."""
  # Reset the head to init (of zeros) when transferring.
  config.model_load = dict(dont_load=['head/kernel', 'head/bias'])
  
  if model == 'vit-i21k-augreg-b/32':
    config.model_name = 'vit'
    config.model_init = 'howto-i21k-B/32'  # Checkpoint to load
    config.model = dict(variant='B/32', pool_type='tok')
```

**Key Transfer Learning Parameters:**

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `model_init` | Source checkpoint path or friendly name | `"howto-i21k-B/32"`, `"M-imagenet2012"` |
| `model_load` | Parameters to exclude from loading | `{'dont_load': ['head/kernel', 'head/bias']}` |
| `total_steps` | Reduced training steps for fine-tuning | `10_000` (vs. `300_000` from scratch) |
| `schedule.warmup_steps` | Shorter warmup for fine-tuning | `500` (vs. `10_000` from scratch) |

**Sources:** [big_vision/configs/transfer.py:39-64](), [big_vision/configs/transfer.py:83-124]()

### Evaluation-Only Configurations

Evaluation-only configurations disable training by setting `total_steps=0` and using dummy inputs.

[big_vision/configs/load_and_eval.py:41-54]() demonstrates this pattern:

```python
def eval_only(config, batch_size, spec_for_init):
  """Set a few configs that turn trainer into (almost) eval-only."""
  config.total_steps = 0
  config.input = {}
  config.input.batch_size = batch_size
  config.input.data = dict(name='bv:dummy', spec=spec_for_init)
  config.optax_name = 'identity'
  config.lr = 0.0
```

This allows reusing the training infrastructure for evaluation without performing any training steps.

**Sources:** [big_vision/configs/load_and_eval.py:41-54]()

## Helper Functions and Patterns

### Dataset Configuration Helpers

[big_vision/configs/transfer.py:66-81]() shows dataset configuration via helper functions:

```python
def _set_dataset(config, dataset, crop='inception_crop', h_res=448, l_res=384):
  if dataset == 'cifar10':
    _set_task(config, 'cifar10', 'train[:98%]', 'train[98%:]', 'test', 10, 
              steps=10_000, warmup=500, crop=crop, h_res=h_res, l_res=l_res)
  elif dataset == 'cifar100':
    _set_task(config, 'cifar100', 'train[:98%]', 'train[98%:]', 'test', 100,
              steps=10_000, warmup=500, crop=crop, h_res=h_res, l_res=l_res)
  elif dataset == 'imagenet2012':
    _set_task(config, 'imagenet2012', 'train[:99%]', 'train[99%:]', 'validation', 1000,
              steps=20_000, warmup=500, crop=crop, h_res=h_res, l_res=l_res)
    _set_imagenet_variants(config)
```

The `_set_task()` function [big_vision/configs/transfer.py:83-124]() encapsulates common configuration patterns:

- Training/validation/test split specification
- Number of classes
- Preprocessing pipelines for train vs. eval
- Training schedule (steps, warmup)
- Evaluation configuration

**Sources:** [big_vision/configs/transfer.py:66-81](), [big_vision/configs/transfer.py:83-124]()

### Preprocessing Pipeline Strings

Configurations specify preprocessing as pipe-delimited strings:

```python
pp_train = 'decode|inception_crop(384)|flip_lr|value_range(-1, 1)|onehot(10, key="label", key_result="labels")|keep("image", "labels")'
pp_eval = 'decode|resize_small(448)|central_crop(384)|value_range(-1, 1)|onehot(10, key="label", key_result="labels")|keep("image", "labels")'
```

These strings are parsed and executed by the preprocessing pipeline system (see [Preprocessing Pipeline](#2.4)).

**Sources:** [big_vision/configs/transfer.py:94-111]()

### Evaluation Configuration Pattern

Evaluations are configured as dictionaries within `config.evals`:

[big_vision/configs/transfer.py:116-124]() shows the standard evaluation configuration:

```python
def get_eval(split):
  return dict(
      type='classification',
      data=dict(name=dataset, split=split),
      loss_name='softmax_xent',
      log_steps=100,
      pp_fn=pp,
  )
config.evals = dict(val=get_eval(val), test=get_eval(test))
```

| Field | Purpose |
|-------|---------|
| `type` | Evaluator module name (maps to `big_vision.evaluators.{type}`) |
| `data` | Dataset specification (name and split) |
| `pp_fn` | Preprocessing pipeline string |
| `loss_name` | Loss function for evaluation metrics |
| `log_steps` / `log_percent` / `log_epochs` | Evaluation frequency |

**Sources:** [big_vision/configs/transfer.py:116-124](), [big_vision/evaluators/common.py:36-88]()

## Configuration Consumption in train.py

The training script consumes configurations through a structured flow:

```mermaid
graph TB
    subgraph "Configuration Loading"
        CLI["Command Line<br/>--config path.py:args<br/>--config.lr=0.01"]
        ConfigFlags["config_flags.DEFINE_config_file()"]
        FlagsConfig["flags.FLAGS.config"]
    end
    
    subgraph "train.py Main Function"
        GetConfig["config = flags.FLAGS.config"]
        
        ModelSection["Model Creation<br/>model_mod = importlib.import_module<br/>f'big_vision.models.{config.model_name}'<br/>model = model_mod.Model<br/>num_classes=config.num_classes<br/>**config.get('model', {})"]
        
        InputSection["Input Pipeline<br/>train_ds = input_pipeline.training<br/>config.input<br/>batch_size = config.input.batch_size"]
        
        OptaxSection["Optimizer Creation<br/>bv_optax.make<br/>config, params_shape<br/>total_steps, batch_size"]
        
        EvalSection["Evaluator Creation<br/>eval_common.from_config<br/>config, eval_fns"]
        
        CheckpointSection["Checkpoint Loading<br/>if config.get('model_init'):<br/>  model_mod.load<br/>  config.model_init<br/>  **config.get('model_load', {})"]
    end
    
    CLI --> ConfigFlags
    ConfigFlags --> FlagsConfig
    FlagsConfig --> GetConfig
    
    GetConfig --> ModelSection
    GetConfig --> InputSection
    GetConfig --> OptaxSection
    GetConfig --> EvalSection
    GetConfig --> CheckpointSection
```

**Sources:** [big_vision/train.py:50-51](), [big_vision/train.py:82](), [big_vision/train.py:190-193](), [big_vision/train.py:168](), [big_vision/train.py:217-219](), [big_vision/train.py:353-359](), [big_vision/train.py:398-404]()

### Model Configuration Usage

[big_vision/train.py:190-193]() shows how model configuration is consumed:

```python
model_mod = importlib.import_module(f"big_vision.models.{config.model_name}")
model = model_mod.Model(
    num_classes=config.num_classes, **config.get("model", {}))
```

The `config.model` dictionary is unpacked as keyword arguments to the model constructor, allowing flexible model parameterization.

### Checkpoint Initialization

[big_vision/train.py:353-359]() demonstrates checkpoint loading based on configuration:

```python
if config.get("model_init"):
  write_note(f"Initialize model from {config.model_init}...")
  train_state["params"] = model_mod.load(
      train_state["params"], config.model_init, config.get("model"),
      **config.get("model_load", {}))
```

The `model_load` configuration is passed as keyword arguments, enabling selective parameter loading (e.g., `dont_load=['head/kernel', 'head/bias']`).

**Sources:** [big_vision/train.py:353-359](), [big_vision/configs/transfer.py:42]()

### Optimizer Configuration Usage

[big_vision/train.py:217-219]() shows optimizer creation from configuration:

```python
tx, sched_fns = bv_optax.make(config, nn.unbox(params_shape), sched_kw=dict(
    total_steps=total_steps, batch_size=batch_size, data_size=ntrain_img))
```

The entire `config` object is passed to `bv_optax.make()`, which extracts relevant fields like `optax_name`, `lr`, `schedule`, `grad_clip_norm`, and `wd`.

**Sources:** [big_vision/train.py:217-219]()

### Evaluation Configuration Usage

[big_vision/train.py:398-404]() shows evaluator initialization:

```python
def evaluators():
  return eval_common.from_config(
      config, eval_fns,
      lambda s: write_note(f"Init evaluator: {s}…\n{u.chrono.note}"),
      lambda key, cfg: get_steps(key, default=None, cfg=cfg),
      devices_flat,
  )
```

The `eval_common.from_config()` function [big_vision/evaluators/common.py:36-88]() parses the `config.evals` dictionary and instantiates evaluators for each configured evaluation task.

**Sources:** [big_vision/train.py:398-404](), [big_vision/evaluators/common.py:36-88]()

## Common Configuration Patterns

### Command-Line Override Pattern

Configurations support flexible command-line overrides:

```bash
# Pass arguments to get_config()
big_vision.train \
    --config big_vision/configs/transfer.py:model=vit-i21k-augreg-b/32,dataset=cifar10 \
    --config.lr=0.03

# Override nested configuration values
big_vision.train \
    --config big_vision/configs/load_and_eval.py:batch_size=8 \
    --config.model.variant=B/32 \
    --config.model_init=howto-i21k-B/32
```

**Sources:** [big_vision/configs/transfer.py:29-33](), [big_vision/configs/load_and_eval.py:24-34]()

### Conditional Configuration Pattern

Configurations often include conditional logic based on parameters:

[big_vision/configs/transfer.py:100-111]() shows conditional preprocessing:

```python
if crop == 'inception_crop':
  pp_train = f'decode|inception_crop({l_res})'
elif crop == 'resmall_crop':
  pp_train = f'decode|resize_small({h_res})|random_crop({l_res})'
elif crop == 'resize_crop':
  pp_train = f'decode|resize({h_res})|random_crop({l_res})'
```

### Configuration Reuse Pattern

[big_vision/configs/common_fewshot.py:20-60]() demonstrates reusable configuration factories:

```python
def get_fewshot_lsr(target_resolution=224, resize_resolution=256,
                    runlocal=False, pp=None, **kw):
  """Returns a standard-ish fewshot eval configuration."""
  kw.setdefault('representation_layer', 'pre_logits')
  kw.setdefault('shots', (1, 5, 10, 25))
  config = mlc.ConfigDict(kw)
  config.type = 'fewshot_lsr'
  config.datasets = { ... }
  return config
```

This factory function can be imported and used in multiple configuration files, promoting configuration reuse.

**Sources:** [big_vision/configs/common_fewshot.py:20-60](), [big_vision/configs/load_and_eval.py:65]()

### Distributed Training Configuration

[big_vision/configs/transfer.py:180-184]() shows FSDP configuration:

```python
if arg.fsdp:
  config.mesh = [('data', -1)]  # -1 means all devices
  config.sharding_strategy = [('.*', 'fsdp(axis="data")')]
  config.sharding_rules = [('act_batch', ('data',))]
  config.model.scan = True
```

This pattern enables fully-sharded data parallel training when needed.

**Sources:** [big_vision/configs/transfer.py:180-184]()

## Configuration File Organization

```mermaid
graph TB
    subgraph "Configuration Directory"
        Common["common.py<br/>bvcc.parse_arg()"]
        CommonFS["common_fewshot.py<br/>get_fewshot_lsr()"]
        
        Transfer["transfer.py<br/>Transfer learning configs"]
        LoadEval["load_and_eval.py<br/>Evaluation-only configs"]
        
        ViTI1k["vit_i1k.py<br/>ViT ImageNet training"]
        BitI1k["bit_i1k.py<br/>BiT ImageNet training"]
        MixerI1k["mlp_mixer_i1k.py<br/>MLP-Mixer training"]
        
        ProjConfigs["proj/.../config.py<br/>Project-specific configs"]
    end
    
    Transfer --> Common
    LoadEval --> Common
    LoadEval --> CommonFS
    ViTI1k --> Common
    BitI1k --> Common
    MixerI1k --> Common
    ProjConfigs --> Common
```

**Organization Principles:**

- **`common.py`**: Shared utilities like `bvcc.parse_arg()`
- **`common_fewshot.py`**: Reusable few-shot evaluation configurations
- **`transfer.py`**: Generic transfer learning template
- **`load_and_eval.py`**: Evaluation-only configurations
- **Model-specific configs**: `vit_i1k.py`, `bit_i1k.py`, etc.
- **Project configs**: Under `proj/*/` directories for project-specific models

**Sources:** [big_vision/configs/transfer.py](), [big_vision/configs/load_and_eval.py](), [big_vision/configs/common_fewshot.py]()

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [big_vision/configs/mlp_mixer_i1k.py](big_vision/configs/mlp_mixer_i1k.py)
- [big_vision/models/mlp_mixer.py](big_vision/models/mlp_mixer.py)
- [big_vision/models/vit.py](big_vision/models/vit.py)
- [big_vision/optax_test.py](big_vision/optax_test.py)
- [big_vision/requirements.txt](big_vision/requirements.txt)

</details>



This page provides an overview of the model architecture system in big_vision, covering the factory patterns, checkpoint loading mechanisms, and common model components. The model system is designed for flexibility and reusability, allowing different architectures to integrate seamlessly with the training framework.

## Model Factory Pattern

All models in big_vision follow a consistent factory pattern that separates model configuration from instantiation. This pattern enables declarative model definitions in configuration files and simplifies model variant creation.

### Factory Function Structure

Each model module (e.g., `vit.py`, `mlp_mixer.py`, `bit_paper.py`) provides a `Model()` factory function that creates model instances:

**Factory Function Pattern**
```mermaid
flowchart TB
    Config["config.model_name = 'vit'<br/>config.model = {'variant': 'B/16', ...}"]
    Factory["Model(num_classes, variant='B/16', **kw)"]
    Decode["decode_variant(variant)<br/>Returns: {width, depth, mlp_dim, num_heads, patch_size}"]
    Class["_Model(**params)<br/>Flax nn.Module instance"]
    
    Config --> Factory
    Factory --> Decode
    Decode --> Class
    Factory --> Class
    
    style Factory fill:#e1f5ff
    style Decode fill:#fff4e1
```

The factory function pattern:
1. Accepts `num_classes` (optional, for classification)
2. Accepts `variant` string (e.g., "B/16") for predefined configurations
3. Accepts arbitrary keyword arguments for custom parameters
4. Returns a configured Flax `nn.Module` instance

Example from ViT:
```python
# big_vision/models/vit.py
def Model(num_classes=None, *, variant=None, **kw):
  return _Model(num_classes, **{**decode_variant(variant), **kw})
```

Sources: [big_vision/models/vit.py:279-282](), [big_vision/models/mlp_mixer.py:87-124]()

### Variant Decoding

The `decode_variant()` function maps compact string identifiers to full model configurations:

**ViT Variant Decoding**
```mermaid
flowchart LR
    Input["variant = 'B/16'"]
    Split["Split by '/'<br/>v = 'B'<br/>patch = '16'"]
    Lookup["Lookup in variant dict:<br/>width: 768<br/>depth: 12<br/>mlp_dim: 3072<br/>num_heads: 12"]
    Patch["Add patch config:<br/>patch_size: (16, 16)"]
    Output["Return full config dict"]
    
    Input --> Split
    Split --> Lookup
    Lookup --> Patch
    Patch --> Output
```

| ViT Variant | Width | Depth | MLP Dim | Heads | Usage |
|-------------|-------|-------|---------|-------|-------|
| Ti/16 | 192 | 12 | 768 | 3 | Tiny model |
| S/16 | 384 | 12 | 1536 | 6 | Small model |
| B/16 | 768 | 12 | 3072 | 12 | Base model |
| L/16 | 1024 | 24 | 4096 | 16 | Large model |
| So400m/14 | 1152 | 27 | 4304 | 16 | SigLIP 400M |
| g/16 | 1408 | 40 | 6144 | 16 | Giant model |
| G/16 | 1664 | 48 | 8192 | 16 | Giant-Large |

Sources: [big_vision/models/vit.py:284-303]()

## Model Interface and Common Structure

All models implement a standard interface that enables uniform integration with the training system.

### Standard __call__ Method

**Model Call Pattern**
```mermaid
sequenceDiagram
    participant Train as "train.py"
    participant Model as "model (nn.Module)"
    participant Forward as "__call__(image, train=...)"
    participant Blocks as "Internal blocks"
    
    Train->>Model: model.apply(params, batch['image'], train=True)
    Model->>Forward: __call__(image, train=True)
    Forward->>Blocks: Process through layers
    Blocks-->>Forward: Collect intermediate outputs
    Forward-->>Model: Return (output, out_dict)
    Model-->>Train: (logits, {'pre_logits': ..., 'encoded': ...})
```

Standard signature:
```python
def __call__(self, image, *, train=False):
  out = {}  # Dictionary for intermediate activations
  
  # Model computation...
  x = out["stem"] = nn.Conv(...)(image)
  x = out["encoded"] = Encoder(...)(x)
  x = out["pre_logits"] = pool(x)
  x = out["logits"] = nn.Dense(num_classes)(x)
  
  return x, out
```

Key aspects:
- `train` parameter controls dropout, stochastic depth, etc.
- Returns tuple: `(final_output, intermediates_dict)`
- `intermediates_dict` contains named outputs from each layer
- Enables feature extraction, distillation, and visualization

Sources: [big_vision/models/vit.py:206-276](), [big_vision/models/mlp_mixer.py:69-84]()

### Common Return Values

The `out` dictionary typically contains:

| Key | Description | Use Case |
|-----|-------------|----------|
| `stem` | Patch embeddings or initial features | Feature visualization |
| `encoded` | Final encoder output | Transfer learning |
| `pre_logits` | Pooled features before classification | Few-shot learning |
| `logits` | Classification logits | Training and evaluation |
| `logits_2d` | Spatial logits (ViT) | Dense prediction tasks |
| `block_{i}` | Per-layer outputs | Layer-wise analysis |

Sources: [big_vision/models/vit.py:206-276]()
</old_str>
<new_str>
# Models

This page provides an overview of the model architecture system in big_vision, covering the factory patterns, checkpoint loading mechanisms, and common model components. The model system is designed for flexibility and reusability, allowing different architectures to integrate seamlessly with the training framework.

## Model Factory Pattern

All models in big_vision follow a consistent factory pattern that separates model configuration from instantiation. This pattern enables declarative model definitions in configuration files and simplifies model variant creation.

### Factory Function Structure

Each model module (e.g., `vit.py`, `mlp_mixer.py`, `bit_paper.py`) provides a `Model()` factory function that creates model instances:

**Factory Function Pattern**
```mermaid
flowchart TB
    Config["config.model_name = 'vit'<br/>config.model = {'variant': 'B/16', ...}"]
    Factory["Model(num_classes, variant='B/16', **kw)"]
    Decode["decode_variant(variant)<br/>Returns: {width, depth, mlp_dim, num_heads, patch_size}"]
    Class["_Model(**params)<br/>Flax nn.Module instance"]
    
    Config --> Factory
    Factory --> Decode
    Decode --> Class
    Factory --> Class
    
    style Factory fill:#e1f5ff
    style Decode fill:#fff4e1
```

The factory function pattern:
1. Accepts `num_classes` (optional, for classification)
2. Accepts `variant` string (e.g., "B/16") for predefined configurations
3. Accepts arbitrary keyword arguments for custom parameters
4. Returns a configured Flax `nn.Module` instance

Example from ViT:
```python
# big_vision/models/vit.py
def Model(num_classes=None, *, variant=None, **kw):
  return _Model(num_classes, **{**decode_variant(variant), **kw})
```

Sources: [big_vision/models/vit.py:279-282](), [big_vision/models/mlp_mixer.py:87-124]()

### Variant Decoding

The `decode_variant()` function maps compact string identifiers to full model configurations:

**ViT Variant Decoding**
```mermaid
flowchart LR
    Input["variant = 'B/16'"]
    Split["Split by '/'<br/>v = 'B'<br/>patch = '16'"]
    Lookup["Lookup in variant dict:<br/>width: 768<br/>depth: 12<br/>mlp_dim: 3072<br/>num_heads: 12"]
    Patch["Add patch config:<br/>patch_size: (16, 16)"]
    Output["Return full config dict"]
    
    Input --> Split
    Split --> Lookup
    Lookup --> Patch
    Patch --> Output
```

| ViT Variant | Width | Depth | MLP Dim | Heads | Usage |
|-------------|-------|-------|---------|-------|-------|
| Ti/16 | 192 | 12 | 768 | 3 | Tiny model |
| S/16 | 384 | 12 | 1536 | 6 | Small model |
| B/16 | 768 | 12 | 3072 | 12 | Base model |
| L/16 | 1024 | 24 | 4096 | 16 | Large model |
| So400m/14 | 1152 | 27 | 4304 | 16 | SigLIP 400M |
| g/16 | 1408 | 40 | 6144 | 16 | Giant model |
| G/16 | 1664 | 48 | 8192 | 16 | Giant-Large |

Sources: [big_vision/models/vit.py:284-303]()

## Model Interface and Common Structure

All models implement a standard interface that enables uniform integration with the training system.

### Standard __call__ Method

**Model Call Pattern**
```mermaid
sequenceDiagram
    participant Train as "train.py"
    participant Model as "model (nn.Module)"
    participant Forward as "__call__(image, train=...)"
    participant Blocks as "Internal blocks"
    
    Train->>Model: model.apply(params, batch['image'], train=True)
    Model->>Forward: __call__(image, train=True)
    Forward->>Blocks: Process through layers
    Blocks-->>Forward: Collect intermediate outputs
    Forward-->>Model: Return (output, out_dict)
    Model-->>Train: (logits, {'pre_logits': ..., 'encoded': ...})
```

Standard signature:
```python
def __call__(self, image, *, train=False):
  out = {}  # Dictionary for intermediate activations
  
  # Model computation...
  x = out["stem"] = nn.Conv(...)(image)
  x = out["encoded"] = Encoder(...)(x)
  x = out["pre_logits"] = pool(x)
  x = out["logits"] = nn.Dense(num_classes)(x)
  
  return x, out
```

Key aspects:
- `train` parameter controls dropout, stochastic depth, etc.
- Returns tuple: `(final_output, intermediates_dict)`
- `intermediates_dict` contains named outputs from each layer
- Enables feature extraction, distillation, and visualization

Sources: [big_vision/models/vit.py:206-276](), [big_vision/models/mlp_mixer.py:69-84]()

### Common Return Values

The `out` dictionary typically contains:

| Key | Description | Use Case |
|-----|-------------|----------|
| `stem` | Patch embeddings or initial features | Feature visualization |
| `encoded` | Final encoder output | Transfer learning |
| `pre_logits` | Pooled features before classification | Few-shot learning |
| `logits` | Classification logits | Training and evaluation |
| `logits_2d` | Spatial logits (ViT) | Dense prediction tasks |
| `block_{i}` | Per-layer outputs | Layer-wise analysis |

Sources: [big_vision/models/vit.py:206-276]()

## Checkpoint Loading System

The checkpoint loading system enables model initialization from pre-trained weights, handling backward compatibility, partial loading, and parameter adaptation.

### The load() Function

**Checkpoint Loading Flow**
```mermaid
flowchart TB
    InitParams["init_params<br/>(random initialization)"]
    InitFile["init_file<br/>('howto-i21k-B/16' or gs:// path)"]
    ModelCfg["model_cfg<br/>(model configuration)"]
    DontLoad["dont_load<br/>(['head/*'])"]
    
    LoadFn["load(init_params, init_file, model_cfg, dont_load)"]
    
    Vanity["VANITY_NAMES.get(init_file, init_file)<br/>Map friendly names to GCS paths"]
    LoadParams["utils.load_params(init_file)<br/>Load from checkpoint"]
    FixOld["fix_old_checkpoints(restored_params)<br/>Handle old format conversions"]
    ScanConvert["pyloop_to_scan() or scan_to_pyloop()<br/>Convert between scan/loop formats"]
    Merge["common.merge_params()<br/>Merge with init_params, skip dont_load"]
    Resample["resample_posemb()<br/>Resize position embeddings if needed"]
    
    Output["restored_params<br/>(loaded and adapted)"]
    
    InitParams --> LoadFn
    InitFile --> LoadFn
    ModelCfg --> LoadFn
    DontLoad --> LoadFn
    
    LoadFn --> Vanity
    Vanity --> LoadParams
    LoadParams --> FixOld
    FixOld --> ScanConvert
    ScanConvert --> Merge
    Merge --> Resample
    Resample --> Output
    
    style LoadFn fill:#e1f5ff
    style Vanity fill:#fff4e1
```

The `load()` function signature:
```python
def load(init_params, init_file, model_cfg, dont_load=()):
  # Returns: restored_params (dict)
```

Sources: [big_vision/models/vit.py:408-433](), [big_vision/models/mlp_mixer.py:127-170]()

### VANITY_NAMES Mapping

The `VANITY_NAMES` dictionary provides human-friendly aliases for checkpoint paths:

```python
VANITY_NAMES = {
    # ViT models
    "howto-i21k-B/16": "gs://vit_models/augreg/B_16-i21k-300ep-lr_0.001-aug_medium1-wd_0.1-do_0.0-sd_0.0.npz",
    "i1k-s16-90ep": "gs://big_vision/vit_s16_i1k_90ep.npz",
    
    # SigLIP models
    "SigLIP B/16 224": "gs://big_vision/siglip/webli_en_b16_224_63724782.npz:img",
    "SigLIP2 B/16 384": "gs://big_vision/siglip2/siglip2_b16_384.npz:img",
    
    # MLP-Mixer models
    "B-i1k/16": "gs://mixer_models/imagenet1k/Mixer-B_16.npz",
}
```

Usage in configs:
```python
config.model_init = "howto-i21k-B/16"  # Friendly name
config.model_load = {"dont_load": ["head/*"]}  # Skip head for transfer
```

Sources: [big_vision/models/vit.py:437-502]()

### Backward Compatibility: fix_old_checkpoints()

The `fix_old_checkpoints()` function handles parameter name changes across versions:

**Compatibility Transformations**
```mermaid
flowchart TB
    Input["Loaded checkpoint<br/>(potentially old format)"]
    
    ConvertPreLinen["convert_pre_linen(params)<br/>Handle pre-Flax-Linen checkpoints"]
    
    FixPosemb1["Move pos_embedding<br/>from Transformer.posembed_input"]
    FixPosemb2["Move pos_embedding<br/>from Transformer to root"]
    
    FixCls["Split combined cls+posemb<br/>Sum cls token with its posemb"]
    
    FixMAP["Restructure inlined MAP head<br/>to MAPHead_0 dict"]
    
    Output["Compatible params<br/>(current format)"]
    
    Input --> ConvertPreLinen
    ConvertPreLinen --> FixPosemb1
    FixPosemb1 --> FixPosemb2
    FixPosemb2 --> FixCls
    FixCls --> FixMAP
    FixMAP --> Output
```

Key compatibility fixes:
1. **Pre-Linen conversion**: Handle checkpoints from before Flax Linen
2. **Position embedding location**: Move from `Transformer.posembed_input` or `Transformer.pos_embedding` to root
3. **CLS token handling**: Split combined `[cls] + posemb` into separate parameters
4. **MAP head**: Restructure inlined parameters into `MAPHead_0` dict

Sources: [big_vision/models/vit.py:324-360]()

### Scan Format Conversion

The system handles conversion between Python loop and `lax.scan` implementations:

**Scan vs Loop Format**
```python
# Python loop format (separate encoderblocks):
params["Transformer"]["encoderblock_0"] = {...}
params["Transformer"]["encoderblock_1"] = {...}
# ...
params["Transformer"]["encoderblock_11"] = {...}

# lax.scan format (stacked encoderblock):
params["Transformer"]["encoderblock"] = {
    "LayerNorm_0": {"bias": array([depth, ...]), ...},
    "MultiHeadDotProductAttention_0": {...},
    # All blocks stacked along first axis
}
```

Conversion functions:
- `pyloop_to_scan()`: Stacks separate blocks into single array with depth axis
- `scan_to_pyloop()`: Splits stacked arrays into separate blocks

The `load()` function automatically detects format mismatches and converts as needed.

Sources: [big_vision/models/vit.py:363-405]()

### Selective Loading with dont_load

The `dont_load` parameter enables partial checkpoint loading for transfer learning:

```python
# Skip loading the classification head
dont_load = ["head/*"]

# Skip multiple components
dont_load = ["head/*", "pre_logits/*"]
```

The `common.merge_params()` function merges checkpoint parameters with random initialization, excluding patterns in `dont_load`:

**Parameter Merging**
```mermaid
flowchart LR
    Restored["restored_params<br/>(from checkpoint)"]
    Init["init_params<br/>(random)"]
    DontLoad["dont_load<br/>(['head/*'])"]
    
    Merge["common.merge_params()"]
    
    Output["merged_params<br/>head: init_params<br/>rest: restored_params"]
    
    Restored --> Merge
    Init --> Merge
    DontLoad --> Merge
    Merge --> Output
```

Sources: [big_vision/models/vit.py:424](), [big_vision/models/common.py]()

### Position Embedding Resampling

The `resample_posemb()` function adapts position embeddings for different input resolutions:

```python
def resample_posemb(old, new):
  # old: (1, H_old*W_old, D)
  # new: (1, H_new*W_new, D)
  
  gs_old = int(np.sqrt(old.shape[1]))  # Grid size old
  gs_new = int(np.sqrt(new.shape[1]))  # Grid size new
  
  grid = old.reshape(gs_old, gs_old, -1)
  zoom = (gs_new/gs_old, gs_new/gs_old, 1)
  grid = scipy.ndimage.zoom(grid, zoom, order=1)  # Bilinear interpolation
  
  return grid.reshape(1, gs_new*gs_new, -1)
```

This enables "high-resolution finetuning" where a model trained at one resolution is adapted to another.

Sources: [big_vision/models/vit.py:306-321]()

## Common Model Components

Big vision models share common building blocks defined in individual model files and `common.py`.

### Shared Patterns

**Common Building Blocks**
```mermaid
flowchart TB
    subgraph "Shared Components"
        MLP["MlpBlock<br/>(Dense -> GELU -> Dense)"]
        Attn["MultiHeadDotProductAttention<br/>(Flax built-in)"]
        LN["LayerNorm<br/>(Flax built-in)"]
        Conv["Conv / StdConv<br/>(with optional weight standardization)"]
        Dropout["Dropout<br/>(rate, deterministic)"]
        StochDepth["Stochastic Depth<br/>(_stoch_depth_mask)"]
    end
    
    subgraph "Model-Specific"
        ViTBlock["Encoder1DBlock<br/>(ViT transformer block)"]
        MixerBlock["MixerBlock<br/>(token + channel mixing)"]
        ResBlock["ResidualUnit<br/>(BiT bottleneck)"]
    end
    
    MLP --> ViTBlock
    Attn --> ViTBlock
    LN --> ViTBlock
    Dropout --> ViTBlock
    
    MLP --> MixerBlock
    LN --> MixerBlock
    StochDepth --> MixerBlock
    
    Conv --> ResBlock
    LN --> ResBlock
```

Common patterns:
1. **MlpBlock**: Dense(mlp_dim) → GELU → Dense(d)
2. **Encoder blocks**: LayerNorm → Attention/Mixing → Residual connection
3. **Stochastic depth**: Randomly drop residual paths during training
4. **Layer normalization**: Applied before each sub-layer (pre-norm)

Sources: [big_vision/models/vit.py:57-113](), [big_vision/models/mlp_mixer.py:30-56]()

### Position Embeddings

Big vision supports multiple position embedding strategies:

| Type | Description | Implementation |
|------|-------------|----------------|
| `learn` | Learned embeddings | `nn.param()` with normal initialization |
| `sincos2d` | Fixed sinusoidal | `posemb_sincos_2d()` MoCo v3 style |

```python
def get_posemb(self, typ, seqshape, width, name, dtype=jnp.float32):
  if typ == "learn":
    return self.param(name, nn.initializers.normal(stddev=1/np.sqrt(width)),
                      (1, np.prod(seqshape), width), dtype)
  elif typ == "sincos2d":
    return posemb_sincos_2d(*seqshape, width, dtype=dtype)
```

Sources: [big_vision/models/vit.py:34-54]()

## Model Zoo

The repository includes several core model architectures and project-specific variants.

### Core Models

**Model Organization**
```mermaid
flowchart TB
    subgraph "big_vision/models/"
        ViT["vit.py<br/>Vision Transformer"]
        Mixer["mlp_mixer.py<br/>MLP-Mixer"]
        BiT["bit_paper.py<br/>Big Transfer ResNet"]
        Common["common.py<br/>Shared utilities"]
    end
    
    subgraph "big_vision/models/proj/"
        ImageText["image_text/<br/>SigLIP, LiT"]
        PaliGemma["paligemma/<br/>VLM"]
        Jet["jet/<br/>Normalizing flows"]
        Other["uvim/, cappa/, clippo/, ..."]
    end
    
    ViT --> Common
    Mixer --> Common
    BiT --> Common
    
    ImageText --> ViT
    PaliGemma --> ImageText
```

| Model | File | Description | Subsection |
|-------|------|-------------|------------|
| Vision Transformer | `vit.py` | Transformer for images | [2.3.1]() |
| MLP-Mixer | `mlp_mixer.py` | All-MLP architecture | [2.3.2]() |
| Big Transfer | `bit_paper.py` | ResNet with GroupNorm | - |
| SigLIP | `proj/image_text/` | Contrastive image-text | [3.2]() |
| PaliGemma | `proj/paligemma/` | Vision-language model | [3.4]() |

Sources: [README.md:32-108]()

## Integration with Training

Models integrate with the training system through configuration-driven instantiation:

**Model Instantiation in train.py**
```mermaid
sequenceDiagram
    participant Config as "config.py"
    participant Train as "train.py"
    participant Factory as "models.{model_name}.Model()"
    participant Load as "models.{model_name}.load()"
    
    Config->>Train: config.model_name = 'vit'<br/>config.model = {'variant': 'B/16'}
    Train->>Factory: Model(num_classes=1000, **config.model)
    Factory-->>Train: model (nn.Module)
    
    Train->>Train: params = model.init(rng, dummy_input)
    
    Config->>Train: config.model_init = 'howto-i21k-B/16'
    Train->>Load: load(params, config.model_init, config.model)
    Load-->>Train: restored_params
    
    Train->>Train: Use restored_params for training
```

Configuration example:
```python
config.model_name = 'vit'
config.model = dict(
    variant='B/16',
    pool_type='gap',
    head_zeroinit=True,
)
config.model_init = 'howto-i21k-B/16'  # Optional: load pretrained
config.model_load = dict(dont_load=['head/*'])  # Skip head for transfer
```

Sources: [big_vision/models/vit.py:279-282](), [README.md:132-148]()

## Vision Transformer (ViT)

The Vision Transformer is a core architecture that adapts the Transformer model from NLP to computer vision by splitting images into patches and processing them as a sequence.

### ViT Architecture

```mermaid
flowchart TB
    subgraph "Vision Transformer"
        Input["Image Input"]
        Patches["Patch Extraction (Conv)"]
        PosEmb["Position Embedding"]
        Encoder["Transformer Encoder"]
        subgraph "Encoder Blocks"
            SA["Self-Attention"]
            LN1["Layer Norm"]
            FF["Feed Forward"]
            LN2["Layer Norm"]
        end
        Pool["Pooling (GAP/MAP/Token)"]
        Head["Classification Head"]
        
        Input --> Patches
        Patches --> PosEmb
        PosEmb --> Encoder
        Encoder --> Pool
        Pool --> Head
        
        SA --> LN1
        LN1 --> FF
        FF --> LN2
    end
```

Key components of ViT implementation:

1. **Patch Extraction**: Converts images into sequences of patches using a convolutional layer
2. **Position Embedding**: Adds positional information to patches (learned or sinusoidal)
3. **Transformer Encoder**: Stack of encoder blocks with self-attention and MLP
4. **Pooling**: Different options for aggregating sequence representations:
   - `gap`: Global average pooling
   - `map`: Multihead attention pooling with a learned query
   - `tok`: Use a special token (like BERT's [CLS])
5. **Classification Head**: Optional final linear layer for classification

The model returns both the final output and a dictionary of intermediate activations, which is useful for feature extraction, visualization, and distillation.

Sources: [big_vision/models/vit.py:186-276]()

### ViT Variants

The ViT implementation supports various model sizes through a simple variant notation:

```
{size}/{patch_size}
```

Where:
- `size`: Model size (Ti, S, B, L, H, g, G, etc.)
- `patch_size`: Size of image patches (16, 32, etc.)

For example, "B/16" means ViT-Base with 16×16 patches.

| Variant | Width | Depth | MLP Dim | Heads |
|---------|-------|-------|---------|-------|
| Ti/16   | 192   | 12    | 768     | 3     |
| S/16    | 384   | 12    | 1536    | 6     |
| B/16    | 768   | 12    | 3072    | 12    |
| L/16    | 1024  | 24    | 4096    | 16    |
| H/16    | 1280  | 32    | 5120    | 16    |
| g/16    | 1408  | 40    | 6144    | 16    |
| G/16    | 1664  | 48    | 8192    | 16    |

The variants are defined in the `decode_variant` function, which maps these compact notations to the full set of model parameters.

Sources: [big_vision/models/vit.py:284-303]()

## Big Transfer (BiT) ResNetV2

BiT is an implementation of ResNet V2 with Group Normalization and Weight Standardization, as described in the Big Transfer paper.

### BiT Architecture

```mermaid
flowchart TB
    subgraph "BiT ResNetV2"
        Input["Image Input"]
        Root["Root Block (7×7 Conv + MaxPool)"]
        Stage1["Stage 1 (ResBlocks)"]
        Stage2["Stage 2 (ResBlocks)"]
        Stage3["Stage 3 (ResBlocks)"]
        Stage4["Stage 4 (ResBlocks)"]
        
        subgraph "ResidualUnit"
            GN1["GroupNorm"]
            Conv1["1×1 Conv"]
            GN2["GroupNorm"]
            Conv2["3×3 Conv"]
            GN3["GroupNorm"]
            Conv3["1×1 Conv"]
            Residual["Residual Connection"]
        end
        
        GAP["Global Average Pooling"]
        Head["Classification Head"]
        
        Input --> Root
        Root --> Stage1
        Stage1 --> Stage2
        Stage2 --> Stage3
        Stage3 --> Stage4
        Stage4 --> GAP
        GAP --> Head
        
        GN1 --> Conv1
        Conv1 --> GN2
        GN2 --> Conv2
        Conv2 --> GN3
        GN3 --> Conv3
        Conv3 --> Residual
    end
```

Key components of BiT implementation:

1. **StdConv**: Convolution with weight standardization
2. **GroupNorm**: Group normalization for improved batch-independent normalization
3. **RootBlock**: Initial 7×7 convolution and max pooling
4. **ResidualUnit**: Bottleneck blocks with 1×1 → 3×3 → 1×1 convolutions
5. **ResNetStage**: A sequence of residual units at the same resolution
6. **Global Average Pooling**: For feature aggregation before classification

The BiT model supports various depths (50, 101, 152) and widths to scale the network capacity.

Sources: [big_vision/models/bit_paper.py:129-163]()

## Model Loading and Utilities

Both model implementations include utilities for loading pre-trained checkpoints with support for weight adaptation and partial loading.

### Checkpoint Loading

```mermaid
flowchart LR
    subgraph "Checkpoint Loading"
        InitParams["Initial Parameters"]
        InitFile["Checkpoint Path/Name"]
        ModelCfg["Model Configuration"]
        DontLoad["Parameters to Skip"]
        
        LoadFn["load() function"]
        
        FixFn["Format Conversion / Compatibility"]
        Merge["Merge with Initial Parameters"]
        Resample["Resample Position Embeddings"]
        
        LoadedParams["Loaded Parameters"]
        
        InitParams --> LoadFn
        InitFile --> LoadFn
        ModelCfg --> LoadFn
        DontLoad --> LoadFn
        
        LoadFn --> FixFn
        FixFn --> Merge
        Merge --> Resample
        Resample --> LoadedParams
    end
```

Key aspects of model loading:

1. **Vanity Names**: Mapping from human-friendly names to checkpoint URLs
2. **Backwards Compatibility**: Support for loading checkpoints from older model versions
3. **Partial Loading**: Ability to skip loading specific parameters
4. **Position Embedding Resampling**: Resize position embeddings for different input sizes

The checkpoint loading utilities enable:
- Initializing models from pre-trained weights
- Transfer learning by replacing specific layers
- Fine-tuning at different resolutions

Sources: [big_vision/models/vit.py:408-434](), [big_vision/models/bit_paper.py:166-260]()

## Pre-trained Models

The repository provides numerous pre-trained checkpoints for both ViT and BiT models. For ViT, these include models trained on ImageNet-21k, ImageNet-1k, and specialized models like SigLIP and SigLIP2.

### Available Pre-trained Models

A sampling of available pre-trained models (see VANITY_NAMES in vit.py for full list):

| Name | Description |
|------|-------------|
| howto-i21k-Ti/16 | ViT-Tiny/16 trained on ImageNet-21k |
| howto-i21k-S/16 | ViT-Small/16 trained on ImageNet-21k |
| howto-i21k-B/16 | ViT-Base/16 trained on ImageNet-21k |
| howto-i21k-L/16 | ViT-Large/16 trained on ImageNet-21k |
| i1k-s16-90ep | ViT-Small/16 trained on ImageNet-1k for 90 epochs |
| SigLIP B/16 224 | SigLIP ViT-Base/16 for 224×224 inputs |
| SigLIP2 B/16 384 | SigLIP2 ViT-Base/16 for 384×384 inputs |

The pre-trained models serve as strong starting points for downstream tasks and transfer learning.

Sources: [big_vision/models/vit.py:437-501]()

## Integration with Training Framework

Models interface with the training loop through a consistent pattern:

```mermaid
sequenceDiagram
    participant Trainer as "Training Loop"
    participant Factory as "Model Factory Function"
    participant Model as "Model Instance"
    participant Loader as "Checkpoint Loader"
    
    Trainer->>Factory: Model(num_classes, variant=..., **kwargs)
    Factory->>Model: Create model with configuration
    Factory-->>Trainer: Return model
    
    Trainer->>Loader: load(init_params, init_file, model_cfg)
    Loader-->>Trainer: Return loaded parameters
    
    Trainer->>Model: __call__(batch['image'], train=True)
    Model-->>Trainer: Return (logits, intermediates)
    
    Note over Trainer,Model: Evaluation similarly calls model with train=False
```

This standardized interface allows the training system to work with different model architectures interchangeably.

Sources: [big_vision/models/vit.py:279-303](), [README.md:132-144]()

## Conclusion

The models component in big_vision provides flexible and efficient implementations of state-of-the-art vision models. The architecture is designed to facilitate research, with a focus on:

1. **Modularity**: Clean separation between model definition and training logic
2. **Flexibility**: Support for various model sizes and configurations
3. **Extensibility**: Common patterns for adding new model architectures
4. **Transfer Learning**: Robust checkpoint loading for fine-tuning

For more specific model variants, refer to their dedicated project pages in the repository.

---

# Page: Vision Transformer (ViT)

# Vision Transformer (ViT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [big_vision/models/vit.py](big_vision/models/vit.py)

</details>



## Purpose and Scope

This document describes the Vision Transformer (ViT) implementation in big_vision, including its architecture, model variants, positional embeddings, checkpoint loading mechanisms, and available pretrained models. The ViT implementation serves as a core backbone for both standalone image classification and as a component in multimodal models.

For information about training ViT models, see [Training Orchestration](#2.1). For transfer learning workflows using ViT, see [Transfer Learning](#5.1). For ViT's use in image-text models, see [Two-Tower Architecture](#3.1) and [SigLIP](#3.2).

## Architecture Overview

The ViT model implements the Vision Transformer architecture introduced in "An Image is Worth 16x16 Words". It processes images by:

1. Splitting the image into fixed-size patches
2. Linearly embedding each patch
3. Adding positional embeddings
4. Processing through a transformer encoder
5. Pooling and producing final representations

```mermaid
graph TB
    Input["Input Image<br/>[batch, H, W, 3]"]
    
    Conv["nn.Conv<br/>name='embedding'<br/>Patch Extraction"]
    Reshape["Reshape to Sequence<br/>[batch, h*w, width]"]
    
    PosEmb["Positional Embedding<br/>get_posemb()<br/>learnable or sincos2d"]
    
    ClsToken["Optional CLS Token<br/>self.param('cls')<br/>if pool_type='tok'"]
    
    Dropout1["nn.Dropout<br/>Input dropout"]
    
    Encoder["Encoder<br/>depth transformer blocks<br/>MHSA + MLP"]
    
    Pool["Pooling Strategy<br/>pool_type:<br/>gap, map, tok, 0, none"]
    
    PreLogits["Optional pre_logits<br/>nn.Dense(rep_size)<br/>+ tanh"]
    
    Head["Classification Head<br/>nn.Dense(num_classes)<br/>name='head'"]
    
    Output["Outputs<br/>logits, pre_logits<br/>logits_2d, pre_logits_2d<br/>encoded, encoder"]
    
    Input --> Conv
    Conv --> Reshape
    Reshape --> PosEmb
    PosEmb --> ClsToken
    ClsToken --> Dropout1
    Dropout1 --> Encoder
    Encoder --> Pool
    Pool --> PreLogits
    PreLogits --> Head
    Head --> Output
    
    style Encoder fill:#f9f9f9
    style Pool fill:#f9f9f9
```

**Architecture Flow Diagram**

Sources: [big_vision/models/vit.py:186-277]()

### Core Components

The implementation is organized into several key classes:

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Main Model | `_Model` | Top-level model definition with patch extraction, encoder, and head |
| Factory | `Model()` | Factory function that decodes variants and instantiates `_Model` |
| MLP Block | `MlpBlock` | Feed-forward block with two linear layers and GELU |
| Encoder Block | `Encoder1DBlock` | Single transformer block (MHSA + MLP with residual connections) |
| Encoder | `Encoder` | Stack of encoder blocks, supports scan or python loop |
| MAP Pooling | `MAPHead` | Multihead attention pooling for global representation |

```mermaid
graph LR
    subgraph "Model Factory"
        Factory["Model(num_classes, variant, **kw)"]
        DecodeVariant["decode_variant(variant)"]
        Factory --> DecodeVariant
        DecodeVariant --> ModelClass["_Model(...)"]
    end
    
    subgraph "_Model Components"
        ModelClass --> Stem["Patch Extraction<br/>nn.Conv"]
        ModelClass --> PosEmb["Positional Embedding<br/>get_posemb()"]
        ModelClass --> TransformerEnc["Encoder"]
        ModelClass --> PoolLayer["Pooling Layer"]
        ModelClass --> ClassHead["Classification Head"]
    end
    
    subgraph "Encoder Implementation"
        TransformerEnc --> Scan["Scan Mode<br/>nn.scan + nn.remat"]
        TransformerEnc --> PyLoop["Python Loop Mode<br/>for lyr in range(depth)"]
        Scan --> Block["Encoder1DBlock"]
        PyLoop --> Block
    end
    
    subgraph "Encoder1DBlock"
        Block --> LN1["LayerNorm"]
        LN1 --> MHSA["MultiHeadDotProductAttention"]
        MHSA --> Residual1["+ Residual"]
        Residual1 --> LN2["LayerNorm"]
        LN2 --> MLP["MlpBlock"]
        MLP --> Residual2["+ Residual"]
    end
```

**Component Hierarchy**

Sources: [big_vision/models/vit.py:57-277]()

## Model Variants

ViT supports multiple predefined variants that scale the model size. Variants are specified as strings like `"B/16"` where the letter indicates the model size and the number (optional) specifies the patch size.

### Variant Parameters

| Variant | Width | Depth | MLP Dim | Num Heads | Parameters |
|---------|-------|-------|---------|-----------|------------|
| `Ti` | 192 | 12 | 768 | 3 | ~5M |
| `S` | 384 | 12 | 1536 | 6 | ~22M |
| `M` | 512 | 12 | 2048 | 8 | ~39M |
| `B` | 768 | 12 | 3072 | 12 | ~86M |
| `L` | 1024 | 24 | 4096 | 16 | ~304M |
| `So400m` | 1152 | 27 | 4304 | 16 | ~400M |
| `H` | 1280 | 32 | 5120 | 16 | ~632M |
| `g` | 1408 | 40 | 6144 | 16 | ~1B |
| `g-opt` | 1536 | 40 | 6144 | 16 | ~1.1B |
| `G` | 1664 | 48 | 8192 | 16 | ~1.8B |
| `G-opt` | 1536 | 48 | 8192 | 16 | ~1.5B |
| `e` | 1792 | 56 | 15360 | 16 | ~4B |

The `decode_variant()` function converts these string specifications into parameter dictionaries:

```mermaid
graph LR
    Input["Variant String<br/>e.g., 'B/16'"]
    
    Split["Split by '/'"]
    
    Size["Model Size<br/>'B'"]
    Patch["Patch Size<br/>'16'"]
    
    Lookup["Lookup in Tables<br/>width, depth,<br/>mlp_dim, num_heads"]
    
    PatchDict["patch_size: (16, 16)"]
    
    Output["Parameter Dict<br/>{width: 768,<br/>depth: 12,<br/>mlp_dim: 3072,<br/>num_heads: 12,<br/>patch_size: (16, 16)}"]
    
    Input --> Split
    Split --> Size
    Split --> Patch
    Size --> Lookup
    Patch --> PatchDict
    Lookup --> Output
    PatchDict --> Output
```

**Variant Decoding Process**

Sources: [big_vision/models/vit.py:284-303]()

## Positional Embeddings

ViT supports two types of positional embeddings, controlled by the `posemb` parameter:

### Learnable Positional Embeddings (`posemb="learn"`)

Standard learnable embeddings initialized from a normal distribution:

- Parameters: `[1, num_patches, width]`
- Initialized with `stddev=1/sqrt(width)`
- Default option for most models

### Sinusoidal 2D Positional Embeddings (`posemb="sincos2d"`)

Fixed sinusoidal embeddings based on 2D spatial coordinates, following MoCo v3:

- No learnable parameters
- Width must be divisible by 4
- Combines sine and cosine of x and y coordinates at different frequencies

```mermaid
graph TB
    GetPosEmb["get_posemb(self, typ, seqshape, width, name)"]
    
    Learn["typ == 'learn'"]
    SinCos["typ == 'sincos2d'"]
    
    LearnParam["self.param(name,<br/>nn.initializers.normal,<br/>(1, h*w, width))"]
    
    SinCosFunc["posemb_sincos_2d(h, w, width)"]
    
    Grid["Create 2D grid<br/>y, x = mgrid[:h, :w]"]
    Omega["Compute frequencies<br/>omega = 1/temperature^(i/(width/4-1))"]
    Products["Compute products<br/>y*omega, x*omega"]
    Concat["Concatenate<br/>sin(x), cos(x),<br/>sin(y), cos(y)"]
    
    GetPosEmb --> Learn
    GetPosEmb --> SinCos
    
    Learn --> LearnParam
    SinCos --> SinCosFunc
    
    SinCosFunc --> Grid
    Grid --> Omega
    Omega --> Products
    Products --> Concat
```

**Positional Embedding Types**

Sources: [big_vision/models/vit.py:34-54]()

### High-Resolution Finetuning

When finetuning a pretrained model at a different resolution, positional embeddings are resampled using bilinear interpolation via `resample_posemb()`:

1. Reshape embeddings to 2D grid: `[gs_old, gs_old, width]`
2. Apply `scipy.ndimage.zoom` with bilinear interpolation
3. Reshape back to sequence: `[1, gs_new*gs_new, width]`

This enables using models pretrained at 224×224 for inference at 384×384 or other resolutions.

Sources: [big_vision/models/vit.py:306-321]()

## Pooling Strategies

The `pool_type` parameter controls how the sequence of patch embeddings is aggregated into a single representation:

| Pool Type | Description | Use Case |
|-----------|-------------|----------|
| `"gap"` | Global Average Pooling - mean across all patches | Default, general purpose |
| `"tok"` | CLS token - prepends learnable token, uses first position | BERT-style, classification |
| `"0"` | First token - uses first patch (no extra token) | Efficient alternative to tok |
| `"map"` | Multihead Attention Pooling - learned query attends to patches | Advanced pooling for large models |
| `"none"` | No pooling - returns full sequence | For dense prediction tasks |

```mermaid
graph TB
    Encoded["Encoded Sequence<br/>[batch, num_patches, width]"]
    
    PoolType{"pool_type"}
    
    GAP["Global Average Pooling<br/>jnp.mean(x, axis=1)"]
    
    Tok["CLS Token<br/>x[:, 0]<br/>encoded = x[:, 1:]"]
    
    Zero["First Token<br/>x[:, 0]"]
    
    MAP["MAPHead<br/>Attention pooling<br/>with learnable probe"]
    
    None["No Pooling<br/>return full sequence"]
    
    HeadInput["head_input<br/>[batch, width]"]
    
    Encoded --> PoolType
    PoolType -->|gap| GAP
    PoolType -->|tok| Tok
    PoolType -->|0| Zero
    PoolType -->|map| MAP
    PoolType -->|none| None
    
    GAP --> HeadInput
    Tok --> HeadInput
    Zero --> HeadInput
    MAP --> HeadInput
```

**Pooling Strategy Selection**

Sources: [big_vision/models/vit.py:242-256](), [big_vision/models/vit.py:163-183]()

## Transformer Encoder

The `Encoder` class implements the transformer encoder with two execution modes:

### Python Loop Mode (Default)

Each encoder block is a separate module with unique parameters:
- Easier to debug and inspect
- Clear module hierarchy in checkpoints
- Used by default

### Scan Mode (`scan=True`)

All encoder blocks share the same parameter structure, stacked along a new dimension:
- More memory efficient with `nn.remat`
- Faster compilation
- Requires checkpoint conversion with `pyloop_to_scan()` or `scan_to_pyloop()`

```mermaid
graph LR
    subgraph "Python Loop Mode"
        Input1["Input<br/>[batch, len, width]"]
        Block0["encoderblock_0<br/>Encoder1DBlock"]
        Block1["encoderblock_1<br/>Encoder1DBlock"]
        BlockN["encoderblock_N<br/>Encoder1DBlock"]
        Output1["Output"]
        
        Input1 --> Block0
        Block0 --> Block1
        Block1 -->|...| BlockN
        BlockN --> Output1
    end
    
    subgraph "Scan Mode"
        Input2["Input<br/>[batch, len, width]"]
        ScanBlock["nn.scan(<br/>Encoder1DBlock,<br/>length=depth)"]
        Remat["nn.remat<br/>for memory efficiency"]
        Output2["Output"]
        
        Input2 --> Remat
        Remat --> ScanBlock
        ScanBlock --> Output2
    end
    
    Convert["pyloop_to_scan()<br/>scan_to_pyloop()"]
    
    Output1 -.->|checkpoint conversion| Convert
    Convert -.-> Input2
```

**Encoder Execution Modes**

Sources: [big_vision/models/vit.py:115-160](), [big_vision/models/vit.py:363-405]()

### Encoder Block Structure

Each `Encoder1DBlock` consists of:
1. Layer normalization
2. Multi-head self-attention (MHSA)
3. Residual connection
4. Layer normalization
5. MLP block (two dense layers with GELU)
6. Residual connection

The block returns both the output and a dictionary of intermediate activations for debugging/analysis.

Sources: [big_vision/models/vit.py:81-112]()

## Checkpoint Loading and Compatibility

The `load()` function provides sophisticated checkpoint loading with backward compatibility and flexible initialization:

```mermaid
graph TB
    LoadFunc["load(init_params, init_file,<br/>model_cfg, dont_load)"]
    
    Vanity["Check VANITY_NAMES<br/>mapping"]
    
    LoadParams["utils.load_params(init_file)"]
    
    FixOld["fix_old_checkpoints(params)"]
    
    subgraph "Compatibility Fixes"
        OldPosEmb["Move pos_embedding<br/>from Transformer"]
        ClsPosEmb["Split cls+posemb<br/>if combined"]
        MAPInline["Extract inlined<br/>MAPHead params"]
    end
    
    ScanCheck{"Model uses scan?"}
    
    PyToScan["pyloop_to_scan(params)"]
    ScanToPy["scan_to_pyloop(params)"]
    
    Merge["common.merge_params()<br/>Respect dont_load"]
    
    ResampleCheck{"Different resolution?"}
    
    Resample["resample_posemb()"]
    
    Return["Return restored_params"]
    
    LoadFunc --> Vanity
    Vanity --> LoadParams
    LoadParams --> FixOld
    FixOld --> OldPosEmb
    OldPosEmb --> ClsPosEmb
    ClsPosEmb --> MAPInline
    MAPInline --> ScanCheck
    
    ScanCheck -->|scan but not in ckpt| PyToScan
    ScanCheck -->|not scan but in ckpt| ScanToPy
    ScanCheck -->|match| Merge
    PyToScan --> Merge
    ScanToPy --> Merge
    
    Merge --> ResampleCheck
    ResampleCheck -->|yes| Resample
    ResampleCheck -->|no| Return
    Resample --> Return
```

**Checkpoint Loading Pipeline**

### Backward Compatibility Features

1. **Old Positional Embedding Location**: Moves `pos_embedding` from `Transformer` module to root level
2. **Combined CLS+PosEmb**: Splits old checkpoints where CLS token position embedding was part of the positional embedding array
3. **Inlined MAP Head**: Extracts MAP head parameters that were stored at module root in early ViT-G checkpoints
4. **Pre-Linen Checkpoints**: Converts very old Flax checkpoints using `convert_pre_linen()`

### Selective Parameter Loading

The `dont_load` parameter accepts patterns to exclude from loading:
- Useful for transfer learning (e.g., `dont_load=["head/*"]`)
- Allows mixing pretrained and random initialization
- Merged via `common.merge_params()`

Sources: [big_vision/models/vit.py:408-433](), [big_vision/models/vit.py:324-360]()

## Pretrained Model Zoo

The `VANITY_NAMES` dictionary provides friendly names for pretrained checkpoints stored in Google Cloud Storage:

### Available Checkpoint Collections

| Collection | Description | Variants | Source Paper |
|------------|-------------|----------|--------------|
| **howto-i21k-*** | ImageNet-21k pretrained with augmentation and regularization | Ti/16, S/32, S/16, B/32, B/16, B/8, L/16 | [How to train your ViT?](https://arxiv.org/abs/2106.10270) |
| **i1k-s16-*** | Plain ViT-S/16 baselines on ImageNet-1k | 90ep, 150ep, 300ep | [Better plain ViT baselines](https://arxiv.org/abs/2205.01580) |
| **deit3_*** | DeiT-3 models (converted from PyTorch) | S/B/L at 224/384, 1k/21k | [DeiT-3](https://github.com/facebookresearch/deit) |
| **SigLIP*** | Vision encoders from SigLIP image-text models | B/16, L/16, So400m/14 at multiple resolutions | [SigLIP paper](https://arxiv.org/abs/2303.15343) |
| **SigLIP2*** | Enhanced SigLIP 2 vision encoders | B/16, B/32, L/16, So400m/14, So400m/16, g-opt/16 | [SigLIP 2 paper](https://arxiv.org/abs/2502.14786) |

### Usage Example

Checkpoints can be referenced by friendly name in configurations:

```python
# In a configuration file
config.model_init = "howto-i21k-B/16"  # Resolves to gs://vit_models/augreg/...
config.model_init = "SigLIP2 B/16 256"  # Resolves to gs://big_vision/siglip2/...
```

The `:img` suffix extracts only the image encoder from two-tower models:

```python
"SigLIP B/16 224": "gs://big_vision/siglip/webli_en_b16_224_63724782.npz:img"
```

Sources: [big_vision/models/vit.py:436-502]()

## Model Outputs

The `_Model.__call__()` method returns a tuple `(x, out)` where:

- `x`: Primary output (logits or pooled representation)
- `out`: Dictionary of intermediate outputs for analysis and debugging

### Output Dictionary Contents

| Key | Shape | Description |
|-----|-------|-------------|
| `"stem"` | `[batch, h, w, width]` | Patch embeddings before reshaping |
| `"with_posemb"` | `[batch, num_patches, width]` | After adding positional embeddings |
| `"encoder"` | dict | All encoder block outputs |
| `"encoder/block{N:02d}"` | dict | Outputs from specific encoder block |
| `"encoded"` | `[batch, seq_len, width]` | Final encoder output |
| `"head_input"` | `[batch, width]` | After pooling |
| `"pre_logits"` | `[batch, width or rep_size]` | Before classification head |
| `"pre_logits_2d"` | `[batch, h, w, width or rep_size]` | 2D representation (for dense tasks) |
| `"logits"` | `[batch, num_classes]` | Classification logits (if num_classes set) |
| `"logits_2d"` | `[batch, h, w, num_classes]` | 2D logits (for dense tasks) |

This rich output dictionary enables:
- Feature extraction at different depths
- Analysis of attention patterns
- Dense prediction tasks
- Transfer learning at various levels

Sources: [big_vision/models/vit.py:206-276]()

## Integration with Training System

```mermaid
graph TB
    Config["Configuration<br/>config.model_name = 'vit'<br/>config.model.variant = 'B/16'"]
    
    Factory["Model Factory<br/>models.{model_name}.Model()"]
    
    InitParams["Initialize Parameters<br/>init_fn = jax.jit(model.init)"]
    
    LoadCkpt["Load Checkpoint<br/>model.load(init_params,<br/>model_init, model_cfg,<br/>dont_load)"]
    
    TrainStep["Training Step<br/>update_fn(params, batch)"]
    
    Eval["Evaluation<br/>predict_fn(params, batch)"]
    
    Config --> Factory
    Factory --> InitParams
    InitParams --> LoadCkpt
    LoadCkpt --> TrainStep
    LoadCkpt --> Eval
    
    subgraph "Model Usage"
        TrainStep
        Eval
    end
```

**ViT in Training Pipeline**

The ViT model integrates with the training system through:

1. **Configuration**: Model variant and hyperparameters specified in config files (see [Configuration System](#2.2))
2. **Factory Pattern**: `Model()` function instantiates the model with decoded variant parameters
3. **Initialization**: JAX transforms create initialized parameter pytree
4. **Checkpoint Loading**: `load()` function handles pretrained weights with compatibility fixes
5. **Training/Evaluation**: Model is JIT-compiled and called in training loops

Sources: [big_vision/models/vit.py:279-281](), [README.md:287-294]()

## Advanced Features

### Representation Size

The `rep_size` parameter adds a bottleneck layer before the classification head:

- `rep_size=True`: Uses `width` as bottleneck size
- `rep_size=int`: Uses specified size
- Applies `tanh` activation
- Useful for few-shot learning and transfer learning

### Stochastic Depth

Controlled via the `dropout` parameter, applies dropout to:
- Residual connections after attention
- Residual connections after MLP
- Input embeddings

### Mixed Precision

The `dtype_mm` parameter controls computation dtype:
- `"float32"`: Full precision (default)
- `"bfloat16"`: Mixed precision for memory efficiency
- Applied to `nn.Dense` and `nn.MultiHeadDotProductAttention` operations

### Distributed Training

Logical axis constraints enable automatic sharding (see [Sharding and Distributed Training](#2.7)):
- `("act_batch", "act_len", "act_emb")` - annotates activation dimensions
- Enables FSDP and other sharding strategies
- Applied via `nn.with_logical_constraint()`

Sources: [big_vision/models/vit.py:259-265](), [big_vision/models/vit.py:73-74](), [big_vision/models/vit.py:86](), [big_vision/models/vit.py:91-111]()

---

# Page: MLP-Mixer

# MLP-Mixer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/mlp_mixer_i1k.py](big_vision/configs/mlp_mixer_i1k.py)
- [big_vision/models/mlp_mixer.py](big_vision/models/mlp_mixer.py)
- [big_vision/optax_test.py](big_vision/optax_test.py)
- [big_vision/requirements.txt](big_vision/requirements.txt)

</details>



This page documents the MLP-Mixer model architecture and its implementation in the Big Vision repository. MLP-Mixer is an all-MLP approach for computer vision that eschews both convolutions and attention mechanisms in favor of per-location and cross-location MLPs. For information about other model architectures like Vision Transformer (ViT), see [Vision Transformer (ViT)](#2.2.1).

## 1. Overview

MLP-Mixer is a simple yet effective architecture for image classification that relies entirely on multi-layer perceptrons (MLPs) for mixing spatial and channel information. Unlike convolutional neural networks (CNNs) which use local receptive fields, or Vision Transformers which use self-attention, MLP-Mixer splits the mixing operation into two components that operate on different dimensions of the data: one for mixing spatial (token) information and one for mixing feature (channel) information.

**MLP-Mixer Architecture Overview**

```mermaid
flowchart TD
    subgraph "MLP-Mixer"
        Input["Input Image"] --> PatchEmbed["Patch Embedding\n(Conv2D)"]
        PatchEmbed --> Tokens["Token Sequence\nRearrange patches"]
        Tokens --> MixerBlock1["Mixer Block 1"]
        MixerBlock1 --> MixerBlock2["Mixer Block 2"]
        MixerBlock2 --> MixerBlockN["Mixer Block N"]
        MixerBlockN --> LN["Layer Norm"]
        LN --> GAP["Global Average Pooling"]
        GAP --> Head["Classification Head\n(Optional)"]
    end
```

Sources: [big_vision/models/mlp_mixer.py:58-84]()

## 2. Architecture Components

### 2.1. Core Building Blocks

MLP-Mixer consists of several key components that work together:

**MLP Block**

The basic building block is a simple multi-layer perceptron with two dense layers and a GELU activation function:

```mermaid
flowchart LR
    subgraph "MlpBlock"
        Input["Input"] --> Dense1["Dense(mlp_dim)"]
        Dense1 --> GELU["GELU Activation"]
        GELU --> Dense2["Dense(output_dim)"]
        Dense2 --> Output["Output"]
    end
```

Sources: [big_vision/models/mlp_mixer.py:30-37]()

**Mixer Block**

The Mixer Block combines token mixing (processing across spatial dimensions) and channel mixing (processing feature dimensions) operations:

```mermaid
flowchart TD
    subgraph "MixerBlock"
        Input["Input Tokens"] --> LN1["Layer Norm"]
        LN1 --> Transpose1["Transpose(1,2)"]
        Transpose1 --> TokenMLP["MlpBlock\n(Token Mixing)"]
        TokenMLP --> Transpose2["Transpose(1,2)"]
        Transpose2 --> SD1["Stochastic Depth"]
        SD1 --> Add1["+"]
        Input --> Add1
        Add1 --> LN2["Layer Norm"]
        LN2 --> ChannelMLP["MlpBlock\n(Channel Mixing)"]
        ChannelMLP --> SD2["Stochastic Depth"]
        SD2 --> Add2["+"]
        Add1 --> Add2
        Add2 --> Output["Output Tokens"]
    end
```

Sources: [big_vision/models/mlp_mixer.py:40-55]()

### 2.2. Full Architecture

The complete MLP-Mixer model has the following structure:

```mermaid
classDiagram
    class MlpMixer {
        patch_size: Tuple[int, int]
        num_classes: Optional[int]
        num_blocks: int
        hidden_dim: int
        tokens_mlp_dim: int
        channels_mlp_dim: int
        stoch_depth: float
        __call__(image, train=False)
    }
    
    class MixerBlock {
        tokens_mlp_dim: int
        channels_mlp_dim: int
        drop_p: float
        __call__(x, train=False)
    }
    
    class MlpBlock {
        mlp_dim: int
        __call__(x)
    }
    
    MlpMixer --> MixerBlock : uses
    MixerBlock --> MlpBlock : uses for token_mixing
    MixerBlock --> MlpBlock : uses for channel_mixing
```

Sources: [big_vision/models/mlp_mixer.py:30-84]()

### 2.3. Implementation Details

- **Patch Embedding**: The model first splits the input image into patches and linearly projects them to create token embeddings. This is implemented as a convolutional layer with kernel and stride sizes equal to the patch size.
- **Token Processing**: Rearranges the patches into a sequence of tokens.
- **Mixer Blocks**: A sequence of MixerBlocks processes the tokens.
- **Stochastic Depth**: Implements the stochastic depth regularization technique, where layers are randomly skipped during training with increasing probability with depth.
- **Global Average Pooling**: Averages all tokens to create a final representation.
- **Classification Head**: An optional linear layer for classification tasks.

Sources: [big_vision/models/mlp_mixer.py:58-84]()

## 3. Model Variants

MLP-Mixer comes in several variants with different capacity levels:

| Variant | Hidden Dimension | Number of Blocks | Channels MLP Dimension | Tokens MLP Dimension |
|---------|------------------|------------------|------------------------|----------------------|
| S/16    | 512              | 8                | 2048                   | 256                  |
| B/16    | 768              | 12               | 3072                   | 384                  |
| L/16    | 1024             | 24               | 4096                   | 512                  |
| H/16    | 1280             | 32               | 5120                   | 640                  |

The number after the slash (e.g., "/16") indicates the patch size. For example, B/16 is the base model with 16×16 patches.

Sources: [big_vision/models/mlp_mixer.py:87-122]()

## 4. Model Factory and Instantiation

The codebase provides a factory function `Model()` that makes it easy to create MLP-Mixer variants. It accepts a variant string like "B/16" and automatically configures the appropriate hyperparameters:

```mermaid
flowchart LR
    subgraph "Model Factory Function"
        Input["Model(variant='B/16')"] --> ParseVariant["Parse 'B/16' into\nmodel_size='B' and patch='16'"]
        ParseVariant --> LookupConfig["Look up config values\nfor model_size"]
        LookupConfig --> CreateModel["Create MlpMixer\nwith appropriate parameters"]
        CreateModel --> ReturnModel["Return configured model"]
    end
```

Sources: [big_vision/models/mlp_mixer.py:87-124]()

## 5. Checkpoint Loading

The repository includes functionality to load pre-trained MLP-Mixer checkpoints, with support for canonical paper checkpoints:

- B-i1k/16: Mixer-B-16 trained on ImageNet-1k
- L-i1k/16: Mixer-L-16 trained on ImageNet-1k
- B-i21k/16: Mixer-B-16 trained on ImageNet-21k
- L-i21k/16: Mixer-L-16 trained on ImageNet-21k

The loading process handles conversion of checkpoint formats and supports partial loading with the `dont_load` parameter.

Sources: [big_vision/models/mlp_mixer.py:127-169]()

## 6. Configuration Example

The repository includes a ready-to-use configuration for training MLP-Mixer-B/16 on the ImageNet-1k dataset:

```mermaid
flowchart TD
    subgraph "MLP-Mixer Training Configuration"
        Config["mlp_mixer_i1k.py"] --> ModelConfig["Model Configuration\n- variant: B/16\n- stoch_depth: 0.1"]
        Config --> DataConfig["Data Configuration\n- dataset: imagenet2012\n- batch_size: 4096"]
        Config --> PreprocessingConfig["Preprocessing Pipeline\n- decode_jpeg_and_inception_crop(224)\n- flip_lr\n- randaug(2,15)\n- value_range(-1, 1)"]
        Config --> OptimizationConfig["Optimization\n- optax_name: scale_by_adam\n- lr: 0.001\n- wd: 1e-4\n- grad_clip_norm: 1.0"]
        Config --> ScheduleConfig["Schedule\n- linear decay\n- warmup_steps: 10,000"]
        Config --> EvalConfig["Evaluation\n- on train, validation, imagenet_v2"]
    end
```

With this configuration, MLP-Mixer-B/16 achieves 76.3% top-1 accuracy on ImageNet-1k validation set when trained for 300 epochs on TPU v3-128.

Sources: [big_vision/configs/mlp_mixer_i1k.py:15-120]()

## 7. Usage

To train MLP-Mixer using the provided configuration:

```
big_vision.train \
    --config big_vision/configs/mlp_mixer_i1k.py \
    --workdir gs://[your_bucket]/big_vision/experiment_name
```

For a shorter training run (60 epochs), you can use the `mode=gpu8` parameter, which is expected to achieve around 70.5% accuracy.

Sources: [big_vision/configs/mlp_mixer_i1k.py:15-120]()

---

# Page: Preprocessing Pipeline

# Preprocessing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/bit_i1k.py](big_vision/configs/bit_i1k.py)
- [big_vision/configs/vit_i1k.py](big_vision/configs/vit_i1k.py)
- [big_vision/evaluators/common.py](big_vision/evaluators/common.py)
- [big_vision/evaluators/fewshot_lsr.py](big_vision/evaluators/fewshot_lsr.py)
- [big_vision/input_pipeline.py](big_vision/input_pipeline.py)
- [big_vision/optax.py](big_vision/optax.py)
- [big_vision/pp/builder.py](big_vision/pp/builder.py)
- [big_vision/pp/ops_general.py](big_vision/pp/ops_general.py)
- [big_vision/train.py](big_vision/train.py)

</details>



The Preprocessing Pipeline in big_vision provides a flexible and extensible system for transforming raw data into a format suitable for model training and evaluation. It uses a string-based configuration language that allows for easy composition of preprocessing operations. This page explains how the preprocessing pipeline works, the core operations available, and how to configure and extend it.

For text-specific preprocessing operations, see [Text Preprocessing](#2.3.1).

## Architecture

The preprocessing pipeline in big_vision is designed around a registry-based architecture that allows easy composition of operations through a mini-language. Each preprocessing step transforms the input data dictionary, and multiple operations can be chained together using a simple pipe syntax.

```mermaid
flowchart TD
    subgraph "Preprocessing Pipeline Architecture"
        Config["Configuration String"] -->|"Parsing"| PipelineBuilder["pp_builder.get_preprocess_fn()"]
        PipelineBuilder -->|"Looks up operations"| Registry["Registry"]
        Registry -->|"Returns instances"| Operations["Preprocessing Operations"]
        Operations -->|"Chained together"| Pipeline["Final Preprocessing Function"]
        Pipeline -->|"Transforms"| InputData["Input Data Dict"] 
        Pipeline -->|"Produces"| ProcessedData["Processed Data Dict"]
    end
```

Sources: [big_vision/pp/builder.py:22-85](), [big_vision/pp/registry.py]()

The preprocessing pipeline is specified as a string of operations separated by the pipe character (`|`). Each operation can have arguments in parentheses. For example:

```
decode_jpeg_and_inception_crop(224)|flip_lr|value_range(-1, 1)|onehot(1000, key="label", key_result="labels")
```

This string defines a sequence of operations:
1. Decode a JPEG image and apply Inception-style cropping to 224x224
2. Randomly flip the image left-right 
3. Rescale pixel values to range [-1, 1]
4. Convert labels to one-hot encoding with 1000 classes

## Registry System

The preprocessing operations are registered in a central registry that allows them to be looked up by name.

```mermaid
flowchart LR
    subgraph "Registry System"
        RegDecorator["@Registry.register('preprocess_ops.op_name')"] -->|"Registers"| OpFunction["Operation Function"]
        StringSpec["String Specification ('op_name(args)')"] -->|"Looks up"| Registry["Registry"]
        Registry -->|"Instantiates"| OpFunction
        OpFunction -->|"Returns"| OpInstance["Operation Instance"]
    end
```

Sources: [big_vision/pp/builder.py:22-85](), [big_vision/pp/registry.py]()

Operations are registered using the `@Registry.register` decorator with a prefix of `preprocess_ops.` followed by the operation name. This allows the builder to look up operations by name when parsing the preprocessing string.

## Data Flow Through the Pipeline

The preprocessing pipeline operates on dictionaries, transforming them step by step.

```mermaid
flowchart LR
    subgraph "Data Flow"
        RawData["Raw Data Dictionary\n{image: [...], label: 5}"] -->|"Operation 1"| IntermediateData1["Intermediate Dictionary"]
        IntermediateData1 -->|"Operation 2"| IntermediateData2["Intermediate Dictionary"]
        IntermediateData2 -->|"Operation N"| ProcessedData["Processed Dictionary\n{image: [...], labels: [0,0,0,0,0,1,0,...]}"]
    end
```

Sources: [big_vision/pp/builder.py:50-84](), [big_vision/input_pipeline.py:36-77]()

Each operation in the pipeline receives a dictionary, modifies it or adds new keys, and passes the result to the next operation. This allows for great flexibility in defining preprocessing pipelines.

## Creating a Preprocessing Function

The `get_preprocess_fn` function in `builder.py` is the main entry point for creating a preprocessing function from a string specification:

```mermaid
sequenceDiagram
    participant User
    participant Builder as "pp_builder.get_preprocess_fn"
    participant Registry as "Registry"
    participant Operations as "Preprocessing Operations"
    
    User->>Builder: Call with pipeline specification string
    Builder->>Builder: Parse pipeline string into operations
    loop For each operation
        Builder->>Registry: Look up operation by name
        Registry->>Builder: Return operation constructor
        Builder->>Operations: Instantiate operation
    end
    Builder->>User: Return composed preprocessing function
```

Sources: [big_vision/pp/builder.py:22-85]()

When the resulting preprocessing function is called with a data dictionary, it applies each operation in sequence, with each operation potentially modifying the dictionary or adding new keys.

## Common Preprocessing Operations

Big Vision includes several categories of preprocessing operations:

1. **General Operations** (`ops_general.py`): Operations like value range adjustments, one-hot encoding, etc.
2. **Image Operations** (`ops_image.py`): Image-specific operations like resizing, cropping, etc.
3. **Text Operations** (`ops_text.py`): Text-specific operations like tokenization, string formatting, etc.

Here's a table of some commonly used preprocessing operations:

| Operation | Purpose | Module |
|-----------|---------|--------|
| `value_range(min, max)` | Rescale values to specified range | ops_general |
| `onehot(n_classes, key)` | Convert integer labels to one-hot vectors | ops_general |
| `decode_jpeg_and_inception_crop(size)` | Decode JPEG and apply Inception-style cropping | ops_image |
| `flip_lr` | Randomly flip image horizontally | ops_image |
| `tokenize(max_len, eos, model)` | Tokenize text using a specified model | ops_text |
| `lower` | Lowercase text | ops_text |

Sources: [big_vision/pp/ops_general_test.py](), [big_vision/pp/ops_text.py:14-145]()

## Text Preprocessing

Text preprocessing operations in big_vision are particularly important for vision-language models like SigLIP, PaliGemma, and CLIPPO.

```mermaid
flowchart TD
    subgraph "Text Preprocessing"
        TextInput["Raw Text Input"] --> Lowercase["lower()"]
        Lowercase --> Tokenization["tokenize(max_len, eos, model)"]
        Tokenization --> TokenIDs["Token IDs"]
        
        subgraph "Tokenizers"
            SentencePiece["SentencepieceTokenizer"]
            KnownModels["KNOWN_TOKENIZERS\n- mc4\n- cc_all\n- c4_en\n- t5\n- mt5"]
        end
    end
```

Sources: [big_vision/pp/ops_text.py:47-205]()

The text preprocessing operations include:

1. **Tokenization**: Convert text to token IDs using SentencePiece models.
2. **Label Name Conversion**: Convert numeric labels to text (e.g., for ImageNet classes).
3. **String Formatting**: Format strings with values from the data dictionary.
4. **Text Normalization**: Operations like lowercasing.

The `tokenize` operation supports different end-of-sequence (EOS) handling strategies:
- `"none"`: No EOS token is added
- `"yes"`: An EOS token is added and retained when truncating
- `"sticky"`: An EOS token is always kept at the end even when truncating

Sources: [big_vision/pp/ops_text.py:114-201]()

## Integration with Input Pipeline

The preprocessing pipeline is integrated with the input pipeline to prepare data for model training and evaluation.

```mermaid
flowchart TD
    subgraph "Input Pipeline Integration"
        Config["Config.input.pp"] -->|"Specifies"| PPSpec["Preprocessing Specification"]
        PPSpec -->|"Builds"| PPFunc["Preprocessing Function"]
        
        RawData["TensorFlow Dataset"] -->|"map()"| PPFunc
        PPFunc -->|"Transforms"| ProcessedData["Processed Dataset"]
        
        ProcessedData -->|"batch()"| BatchedData["Batched Dataset"]
        BatchedData -->|"prefetch()"| ReadyData["Ready for Training"]
    end
```

Sources: [big_vision/input_pipeline.py:36-77](), [big_vision/configs/vit_i1k.py:100-104]()

For training, the preprocessing function is applied to each element of the dataset using the `map` operation. Different preprocessing pipelines can be specified for training and evaluation.

## Example Preprocessing Configurations

Here are examples of preprocessing configurations from the codebase:

### Vision Transformer (ViT) Training on ImageNet
```
decode_jpeg_and_inception_crop(224)|flip_lr|randaug(2,15)|value_range(-1, 1)|onehot(1000, key="label", key_result="labels")|keep("image", "labels")
```

Sources: [big_vision/configs/vit_i1k.py:100-104]()

### BiT (ResNet) Training on ImageNet
```
decode_jpeg_and_inception_crop(224)|flip_lr|onehot(1000, key="label", key_result="labels")|value_range(-1, 1)|keep("image", "labels")
```

Sources: [big_vision/configs/bit_i1k.py:50]()

## Extending the Preprocessing Pipeline

You can extend the preprocessing pipeline by creating new operations and registering them with the Registry:

1. Define a function that returns a preprocessing operation function
2. Register it using the `@Registry.register("preprocess_ops.op_name")` decorator
3. The operation function should take a data dictionary and return a modified dictionary

Here's a diagram illustrating the pattern:

```mermaid
flowchart LR
    subgraph "Creating Custom Operations"
        DefineFunc["Define Function\nthat Returns Operation"] -->|"Decorate with"| RegisterDecorator["@Registry.register('preprocess_ops.my_op')"]
        RegisterDecorator -->|"Makes Available"| InPipeline["In Pipeline as: 'my_op(args)'"]
    end
```

Sources: [big_vision/pp/ops_text.py:114-201](), [big_vision/pp/ops_general_test.py:25-35]()

## Helper Decorators

The preprocessing operations often use helper decorators like `@utils.InKeyOutKey` to simplify common patterns:

```mermaid
flowchart LR
    subgraph "Helper Decorators"
        OpFunction["Raw Operation Function"] -->|"@utils.InKeyOutKey(indefault='in', outdefault='out')"| DecoratedOp["Decorated Operation"]
        DecoratedOp -->|"Handles key extraction\nand result insertion"| Simplified["Simplified Implementation"]
    end
```

Sources: [big_vision/pp/ops_text.py:114-201]()

This decorator handles the common pattern of extracting a value from one key in the dictionary, processing it, and storing the result under another key.

## Performance Considerations

The preprocessing pipeline can significantly impact training performance. Here are some considerations:

1. **Caching**: Use `cache_raw=True` or `cache='raw_data'` to cache the raw dataset after loading
2. **Prefetching**: Use `prefetch` to overlap preprocessing with training
3. **Parallelism**: Adjust `num_parallel_calls` to control the number of parallel preprocessing threads

These options can be configured when setting up the input pipeline:

```mermaid
flowchart TD
    subgraph "Performance Configuration"
        InputConfig["input_config"] -->|"Configures"| CacheRaw["cache_raw"]
        InputConfig -->|"Configures"| ShuffleBuffer["shuffle_buffer_size"]
        InputConfig -->|"Configures"| NumParallel["num_parallel_calls"]
        InputConfig -->|"Configures"| Prefetch["prefetch"]
        
        CacheRaw & ShuffleBuffer & NumParallel & Prefetch -->|"Optimize"| Pipeline["Input Pipeline Performance"]
    end
```

Sources: [big_vision/input_pipeline.py:36-77](), [big_vision/configs/vit_i1k.py:86-114]()

## Conclusion

The preprocessing pipeline in big_vision provides a flexible and extensible way to transform raw data for model training and evaluation. Its string-based configuration language makes it easy to compose different operations, and the registry-based architecture allows for easy extension with custom operations.

---

# Page: Text Preprocessing

# Text Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/pp/ops_general_test.py](big_vision/pp/ops_general_test.py)
- [big_vision/pp/ops_text.py](big_vision/pp/ops_text.py)
- [big_vision/pp/ops_text_test.py](big_vision/pp/ops_text_test.py)

</details>



## Purpose and Scope

This document covers text-specific preprocessing operations in the big_vision framework. Text preprocessing operations transform raw text data into tokenized sequences suitable for model consumption. For general preprocessing pipeline architecture and operation registration, see [Preprocessing Pipeline](#2.4). For image-specific preprocessing, see the image operations in the same preprocessing system.

Text preprocessing primarily handles:
- Tokenization using SentencePiece models
- Text transformations (lowercasing, formatting)
- Label name conversions for classification tasks
- Token padding and truncation strategies

All text operations are defined in [big_vision/pp/ops_text.py:1-412]() and registered in the preprocessing operation registry.

---

## Text Preprocessing Operations Overview

Text preprocessing operations follow the same functional pattern as other preprocessing ops: they receive a data dictionary and return a modified dictionary. The most commonly used output key for tokenized text is `"labels"`.

```mermaid
graph TB
    subgraph "Text Preprocessing Flow"
        RawText["Raw Text Data<br/>{'text': 'Hello world'}"]
        PreprocessOp["Preprocessing Operation<br/>(e.g., tokenize, lower)"]
        TokenizedData["Tokenized Data<br/>{'labels': [1, 42, 123, 2]}"]
        
        RawText --> PreprocessOp
        PreprocessOp --> TokenizedData
    end
    
    subgraph "Operation Types"
        Tokenization["Tokenization<br/>get_pp_tokenize()"]
        TextTransforms["Text Transforms<br/>get_lower()<br/>get_strfmt()"]
        LabelConversion["Label Conversion<br/>get_pp_clip_i1k_label_names()<br/>get_pp_i21k_label_names()"]
        ExtractionOps["Extraction<br/>get_coco_captions()"]
    end
    
    PreprocessOp -.-> Tokenization
    PreprocessOp -.-> TextTransforms
    PreprocessOp -.-> LabelConversion
    PreprocessOp -.-> ExtractionOps
```

Sources: [big_vision/pp/ops_text.py:15-22]()

---

## Tokenization with SentencePiece

### Known Tokenizer Models

The framework provides several pre-configured SentencePiece tokenizer models accessible by name:

| Tokenizer Name | Vocabulary Size | Description | Model Path |
|---------------|-----------------|-------------|------------|
| `mc4` | 250,000 | Multilingual models (mT5, PaLI) | `gs://t5-data/vocabs/mc4.250000.100extra/` |
| `cc_all` | 32,000 | All languages | `gs://t5-data/vocabs/cc_all.32000/` |
| `c4_en` | 32,000 | English only (default) | `gs://t5-data/vocabs/cc_en.32000/` |
| `t5` | 32,100 | cc_all + 100 extra dummy tokens | `gs://t5-data/vocabs/cc_all.32000.100extra/` |
| `mt5` | 250,100 | mc4 + 100 extra dummy tokens | `gs://t5-data/vocabs/mc4.250000.100extra/` |

Sources: [big_vision/pp/ops_text.py:49-60]()

### Core Tokenization Function

The `tokenize()` function [big_vision/pp/ops_text.py:77-112]() provides the low-level tokenization logic with padding and EOS token handling:

```mermaid
graph TB
    InputText["Input Text<br/>(string or batch)"]
    TokenizerTokenize["tokenizer.tokenize()<br/>(TensorFlow Text)"]
    CheckMultiText{"multi_text<br/>flag?"}
    
    SingleTextPath["Single Text Path"]
    MultiTextPath["Multi-Text Path<br/>to_tensor()<br/>reshape()<br/>map_fn()"]
    
    PadLogic["Padding Logic"]
    ForceEOS{"force_eos<br/>flag?"}
    TruncateWithEOS["Truncate to max_len-1<br/>Keep final EOS token"]
    SimpleTruncate["Truncate to max_len<br/>Pad with pad_value"]
    
    FinalTokens["Final Tokens<br/>[max_len]"]
    
    InputText --> TokenizerTokenize
    TokenizerTokenize --> CheckMultiText
    CheckMultiText -->|No| SingleTextPath
    CheckMultiText -->|Yes| MultiTextPath
    
    SingleTextPath --> PadLogic
    MultiTextPath --> PadLogic
    
    PadLogic --> ForceEOS
    ForceEOS -->|Yes| TruncateWithEOS
    ForceEOS -->|No| SimpleTruncate
    
    TruncateWithEOS --> FinalTokens
    SimpleTruncate --> FinalTokens
```

Sources: [big_vision/pp/ops_text.py:77-112]()

---

## EOS Token Handling Strategies

The `get_pp_tokenize()` operation [big_vision/pp/ops_text.py:114-203]() provides three distinct strategies for handling end-of-sentence (EOS) tokens, controlled by the `eos` parameter:

### Strategy Comparison

Assuming `max_len=3`, `id("</s>")=1`, `id("a")=2`, and `pad_value=0`:

| Strategy | Short Text ("a") | Medium Text ("aa") | Long Text ("aaa") | Use Case |
|----------|------------------|-------------------|-------------------|----------|
| `eos="none"` | `[2, 0, 0]` | `[2, 2, 0]` | `[2, 2, 2]` | No EOS needed |
| `eos="yes"` | `[2, 1, 0]` | `[2, 2, 1]` | `[2, 2, 2]` | Generative models learning to predict EOS |
| `eos="sticky"` | `[2, 1, 0]` | `[2, 2, 1]` | `[2, 2, 1]` | Contrastive models using last token |

With `eos="sticky"` and `pad_value=1`:

| Text | Result | Description |
|------|--------|-------------|
| "a" | `[2, 1, 1]` | EOS followed by EOS padding |
| "aa" | `[2, 2, 1]` | Natural EOS position |
| "aaa" | `[2, 2, 1]` | EOS forced at end |

**Key Insight**: The `"sticky"` mode ensures the last token is always EOS, making it suitable for models that pool embeddings from the final position (similar to BERT's `[CLS]` token pattern in contrastive models like CLIP).

Sources: [big_vision/pp/ops_text.py:125-154]()

### EOS Handling Implementation

```mermaid
graph LR
    subgraph "eos='none'"
        NoneInput["'aaa'"] --> NoneTokenize["Tokenize without EOS"]
        NoneTokenize --> NoneTrunc["Truncate [2,2,2]"]
    end
    
    subgraph "eos='yes'"
        YesInput["'aaa'"] --> YesTokenize["Tokenize with EOS<br/>[2,2,2,1]"]
        YesTokenize --> YesTrunc["Simple truncate<br/>[2,2,2]"]
    end
    
    subgraph "eos='sticky'"
        StickyInput["'aaa'"] --> StickyTokenize["Tokenize with EOS<br/>[2,2,2,1]"]
        StickyTokenize --> StickyForce["Force EOS at end<br/>[2,2,1]"]
    end
```

Sources: [big_vision/pp/ops_text.py:83-98](), [big_vision/pp/ops_text.py:175-176]()

---

## SentencepieceTokenizer Class

The `SentencepieceTokenizer` class [big_vision/pp/ops_text.py:322-411]() wraps TensorFlow Text's SentencePiece implementation and provides a clean interface for tokenization operations.

### Architecture and Initialization

```mermaid
graph TB
    subgraph "Initialization"
        ModelPath["Model Path or Name<br/>('c4_en', 'mc4', etc.)"]
        KnownTokenizers["KNOWN_TOKENIZERS<br/>Dictionary lookup"]
        ModelBytes["Load Model Bytes<br/>from GCS"]
        
        TokensetsParam["tokensets Parameter<br/>(e.g., ['loc', 'seg'])"]
        GetExtraTokens["bv_tok.get_extra_tokens()"]
        AddPieces["_add_pieces()<br/>Extend vocabulary"]
        
        LoadProcessor["SPProcessor()<br/>LoadFromSerializedProto()"]
        
        ModelPath --> KnownTokenizers
        KnownTokenizers --> ModelBytes
        TokensetsParam --> GetExtraTokens
        ModelBytes --> AddPieces
        GetExtraTokens --> AddPieces
        AddPieces --> LoadProcessor
    end
    
    subgraph "Core Methods"
        ToInt["to_int(text, bos, eos)<br/>String → Token IDs"]
        ToStr["to_str(tokens, stop_at_eos)<br/>Token IDs → String"]
        ToPiece["to_piece(idx)<br/>ID → String piece"]
        
        Properties["Properties:<br/>pad_token<br/>eos_token<br/>bos_token<br/>vocab_size"]
    end
    
    subgraph "TensorFlow Operations"
        ToIntTF["to_int_tf_op()<br/>TF graph-compatible"]
        ToStrTF["to_str_tf_op()<br/>TF graph-compatible"]
    end
    
    LoadProcessor --> ToInt
    LoadProcessor --> ToStr
    LoadProcessor --> ToPiece
    LoadProcessor --> Properties
    
    ToInt -.-> ToIntTF
    ToStr -.-> ToStrTF
```

Sources: [big_vision/pp/ops_text.py:322-411]()

### Key Methods

#### `to_int(text, *, bos=False, eos=False)`
Converts text to token IDs. Supports both single strings and lists of strings.

```python
# Single text
tokens = tokenizer.to_int("Hello world")  # [123, 456, 789]

# With BOS/EOS
tokens = tokenizer.to_int("Hello", bos=True, eos=True)  # [1, 123, 2]

# Batch of texts
tokens = tokenizer.to_int(["Hello", "World"])  # [[123], [456]]
```

Sources: [big_vision/pp/ops_text.py:340-349]()

#### `to_str(tokens, *, stop_at_eos=True)`
Converts token IDs back to text. The `stop_at_eos` flag controls whether decoding terminates at the first EOS token.

```python
# Stop at EOS (default)
text = tokenizer.to_str([123, 2, 456])  # Returns text up to EOS

# Decode all tokens
text = tokenizer.to_str([123, 2, 456], stop_at_eos=False)  # Decodes all
```

Sources: [big_vision/pp/ops_text.py:351-362]()

### Vocabulary Extension with Tokensets

The tokenizer supports extending the base vocabulary with special tokens through the `tokensets` parameter. This is commonly used for adding location tokens (`<loc0000>` through `<loc1023>`) or segmentation tokens.

```mermaid
graph LR
    BaseModel["Base SentencePiece<br/>Model (e.g., 256k vocab)"]
    Tokensets["tokensets=['loc', 'seg']"]
    GetExtras["bv_tok.get_extra_tokens()<br/>Registry lookup"]
    ExtraTokens["Extra Tokens:<br/><loc0000>...<loc1023><br/><seg001>...<seg128>"]
    AddPieces["_add_pieces()<br/>Update model proto"]
    ExtendedModel["Extended Model<br/>(256k + 1024 + 128)"]
    
    BaseModel --> AddPieces
    Tokensets --> GetExtras
    GetExtras --> ExtraTokens
    ExtraTokens --> AddPieces
    AddPieces --> ExtendedModel
```

Sources: [big_vision/pp/ops_text.py:331-338](), [big_vision/pp/ops_text.py:274-309]()

---

## Text Transformation Operations

### Lowercasing: `get_lower()`

Simple operation that lowercases text, commonly used before tokenization to normalize input.

```python
# Usage in preprocessing pipeline
"lower|tokenize(max_len=32, eos='sticky')"
```

Sources: [big_vision/pp/ops_text.py:239-247]()

### String Formatting: `get_strfmt()`

Formats strings using template syntax with data from the input dictionary. Useful for constructing prompts or combining multiple fields.

```mermaid
graph LR
    DataDict["Data Dictionary<br/>{'label': 'cat'<br/>'count': 5}"]
    Template["Template String<br/>'A photo of {count} {label}s'"]
    Parser["string.Formatter().parse()"]
    Constructor["Build output:<br/>literals + field values"]
    Output["Output String<br/>'A photo of 5 cats'"]
    
    DataDict --> Constructor
    Template --> Parser
    Parser --> Constructor
    Constructor --> Output
```

**Example Usage:**
```python
# Create prompt from label
"strfmt(template='A photo of a {label}', outkey='text')"

# Combine multiple fields
"strfmt(template='Question: {question}. Answer: {answer}')"
```

Sources: [big_vision/pp/ops_text.py:250-271]()

### Label Name Conversion

Two operations convert numeric labels to text class names:

#### `get_pp_clip_i1k_label_names()`
Converts ImageNet-1k label indices to CLIP-style class names.

```python
# Input: {"label": 0}
# Output: {"labels": "tench"}
```

Sources: [big_vision/pp/ops_text.py:217-225]()

#### `get_pp_i21k_label_names()`
Converts ImageNet-21k label indices to class name strings.

```python
# Input: {"label": 0}
# Output: {"labels": "organism"}
```

Sources: [big_vision/pp/ops_text.py:228-236]()

---

## Integration with Preprocessing Pipeline

Text operations integrate seamlessly with the preprocessing pipeline DSL. They are registered in the operation registry and can be composed with other operations.

### Registration Pattern

```mermaid
graph TB
    Registry["Registry.register()<br/>decorator"]
    OpFunction["Operation Function<br/>get_pp_tokenize()"]
    InKeyOutKey["@utils.InKeyOutKey<br/>decorator"]
    
    RegisteredOp["Registered Operation<br/>'preprocess_ops.tokenize'"]
    PipelineString["Pipeline String<br/>'tokenize(max_len=32,eos=sticky)'"]
    Builder["pp/builder.py<br/>get_preprocess_fn()"]
    
    Registry --> OpFunction
    InKeyOutKey --> OpFunction
    OpFunction --> RegisteredOp
    RegisteredOp --> PipelineString
    PipelineString --> Builder
```

Sources: [big_vision/pp/ops_text.py:114](), [big_vision/pp/ops_text.py:322]()

### Common Pipeline Patterns

#### Contrastive Learning (CLIP-style)
```python
# Image-text pairing with sticky EOS for embedding pooling
"lower|tokenize(max_len=32, eos='sticky', pad_value=1)"
```

#### Generative Modeling
```python
# Learn to predict EOS token
"lower|tokenize(max_len=128, eos='yes', pad_value=0)"
```

#### Classification with Text Labels
```python
# Convert numeric labels to text, then format
"clip_i1k_label_names|strfmt(template='A photo of a {labels}')|tokenize"
```

#### Multi-field Text Construction
```python
# Combine caption with metadata
"strfmt(template='{caption} Taken in {location}')|lower|tokenize"
```

Sources: [big_vision/pp/ops_text.py:114-203]()

---

## Special Considerations

### Multi-Text Handling

The `sample_if_multi` parameter in `get_pp_tokenize()` controls behavior when input contains multiple texts:

- `sample_if_multi=True`: Randomly selects one text (deprecated pattern)
- `sample_if_multi=False`: Processes all texts, preserving batch dimensions

```mermaid
graph TB
    MultiInput["Input: ['Hello', 'World']"]
    CheckFlag{"sample_if_multi?"}
    
    Sample["Sample One:<br/>Randomly pick 'Hello' or 'World'"]
    ProcessAll["Process All:<br/>[[tok_hello], [tok_world]]"]
    
    SingleOutput["Output: [tok_single]"]
    BatchOutput["Output: [[tok1], [tok2]]"]
    
    MultiInput --> CheckFlag
    CheckFlag -->|True| Sample
    CheckFlag -->|False| ProcessAll
    
    Sample --> SingleOutput
    ProcessAll --> BatchOutput
```

**Note**: The `sample_if_multi=True` path is deprecated. Use explicit `choice()` and `setdefault()` operations instead.

Sources: [big_vision/pp/ops_text.py:184-189]()

### Padding Token Selection

The `pad_value` parameter can be either:
- An integer token ID
- A string (e.g., `"<pad>"`) which gets tokenized to its first token

This flexibility allows matching model-specific padding conventions:

```python
# Padding with 0 (common default)
tokenize(max_len=32, pad_value=0)

# Padding with EOS (for contrastive models)
tokenize(max_len=32, eos='sticky', pad_value=1)

# Padding with explicit token
tokenize(max_len=32, pad_value="<pad>")
```

Sources: [big_vision/pp/ops_text.py:180-181]()

### TensorFlow Graph Compatibility

The `SentencepieceTokenizer` class provides both eager and graph-mode operations:

- `to_int()`, `to_str()`: Python-native, works in eager mode
- `to_int_tf_op()`, `to_str_tf_op()`: TensorFlow operations for use in `tf.data` pipelines

The graph-compatible versions use `tf.py_function()` internally to wrap the SentencePiece C++ implementation.

Sources: [big_vision/pp/ops_text.py:390-411]()

---

## Testing and Validation

The test suite [big_vision/pp/ops_text_test.py:1-201]() validates:

1. **Tokenization correctness**: Round-trip encoding/decoding
2. **EOS handling**: All three strategies (`none`, `yes`, `sticky`)
3. **Tokenset extension**: Adding special tokens like `<loc0000>`
4. **Batch processing**: Single vs. multiple texts
5. **TensorFlow integration**: Both eager and graph modes

Example test pattern:
```python
def test_sentencepiece_tokenizer(self):
    tok = pp.SentencepieceTokenizer("test_model.model")
    assert tok.to_int("blah") == [80, 180, 60]
    assert tok.to_str([80, 180, 60]) == "blah"
```

Sources: [big_vision/pp/ops_text_test.py:88-117]()

---

# Page: Optimization

# Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/bit_i1k.py](big_vision/configs/bit_i1k.py)
- [big_vision/configs/vit_i1k.py](big_vision/configs/vit_i1k.py)
- [big_vision/evaluators/fewshot_lsr.py](big_vision/evaluators/fewshot_lsr.py)
- [big_vision/input_pipeline.py](big_vision/input_pipeline.py)
- [big_vision/optax.py](big_vision/optax.py)
- [big_vision/pp/builder.py](big_vision/pp/builder.py)

</details>



This page documents the optimization system in the Big Vision framework, which handles parameter updates during model training. The system provides a flexible configuration-based approach for defining optimizers, learning rate schedules, gradient transformations, and related parameters. The optimization system is built on top of the [optax](https://github.com/deepmind/optax) library, with custom extensions and utilities specific to Big Vision's needs.

For information about distributed training across multiple devices, see [Sharding and Distributed Training](#2.5).

## Architecture Overview

The optimization system in Big Vision is designed around configurable components that can be composed together to create the desired optimization pipeline.

```mermaid
flowchart TD
    subgraph "Optimization System"
        config["Configuration Dictionary"] --> make["optax.make()"]

        make --> |"Creates"| optimizer["Optimizer Chain"]
        make --> |"Creates"| schedules["LR Schedules"]

        optimizer --> gt1["Gradient Transformation 1"]
        optimizer --> gt2["Gradient Transformation 2"]
        optimizer --> gtN["Gradient Transformation N"]
    end

    subgraph "Components"
        grad_clip["Gradient Clipping"]
        opt_update["Optimizer Update"]
        lr_mult["Learning Rate Multipliers"]
        weight_decay["Weight Decay"]
        lr_schedule["Learning Rate Scheduling"]
        freeze["Parameter Freezing"]
    end

    gt1 --> grad_clip
    gt2 --> opt_update
    gtN --> lr_mult
    gtN --> weight_decay
    gtN --> lr_schedule
    gtN --> freeze
```

Sources: [big_vision/optax.py:75-149]()

## Optimizer Creation

The central function for creating optimizers is `make()` in the `big_vision/optax.py` file. This function takes a configuration dictionary, model parameters, and scheduling-related keywords, then returns an optimizer and learning rate schedule functions.

```mermaid
flowchart LR
    config["Configuration\nDictionary"] --> |"Input"| make["optax.make()"]
    params["Model Parameters"] --> |"Input"| make
    sched_kw["Schedule Keywords"] --> |"Input"| make
    
    make --> |"Output"| tx["Optimizer Chain"]
    make --> |"Output"| sched_fns["Schedule Functions"]
    
    subgraph "Internal Steps"
        direction TB
        mask["Create Parameter Masks"]
        freeze["Identify Frozen Parameters"]
        clip["Configure Gradient Clipping"]
        optim["Create Base Optimizer"]
        lrmult["Apply LR Multipliers"]
        wd["Apply Weight Decay"]
        chain["Chain All Transformations"]
    end

    make --> mask --> freeze --> clip --> optim --> lrmult --> wd --> chain
```

Sources: [big_vision/optax.py:75-149]()

### Key Steps in Optimizer Creation

1. **Parameter Freezing**: Parameters can be frozen by setting their schedule to `None` in the config.
2. **Gradient Clipping**: Optional global norm clipping for gradients.
3. **Base Optimizer**: The main optimizer specified by `config.optax_name`.
4. **Learning Rate Multipliers**: Different parts of the model can have different learning rates.
5. **Weight Decay**: Configurable weight decay with support for per-parameter multipliers.
6. **Learning Rate Schedules**: Schedule functions for scaling learning rates during training.

All these transformations are chained together and finally scaled by -1.0 to convert from gradient ascent to descent.

Sources: [big_vision/optax.py:75-149]()

## Parameter Masking and Freezing

A key feature of the optimization system is the ability to selectively apply different optimizations to different parts of the model using masking:

```mermaid
flowchart TD
    Model["Model Parameters"] --> |"Apply masks based on regex patterns"| MaskedParams["Masked Parameters"]
    
    MaskedParams --> FrozenParams["Frozen Parameters\n(schedule=None)"]
    MaskedParams --> RegularParams["Regular Parameters\n(optimized)"]
    
    FrozenParams --> SetZero["Apply optax.set_to_zero()"]
    RegularParams --> OptUpdate["Apply Optimizer Updates"]
    
    SetZero --> Combined["Combined Parameter Updates"]
    OptUpdate --> Combined
```

Sources: [big_vision/optax.py:143-149](), [big_vision/optax.py:152-172]()

### Mask Creation

Masks are created using regex patterns applied to flattened parameter names. The function `_make_mask_trees()` generates mask trees that match the structure of the model parameters. This allows for fine-grained control over which parameters receive updates.

Sources: [big_vision/optax.py:152-155](), [big_vision/utils.py:705-723]()

## Available Optimizers

Big Vision provides access to all optimizers from optax, plus custom optimizers optimized for scale:

### Standard Optimizers

Commonly used optimizers from optax include:
- `scale_by_adam`: Adam optimizer
- `optax.sgd`: Standard SGD 
- `momentum_hp`: Momentum with half-precision accumulators

### Custom Big Vision Optimizers

1. **Adafactor (Big Vision Variant)**

The `scale_by_adafactor` optimizer is a memory-efficient variant of Adafactor that uses significantly less memory than Adam while maintaining similar performance.

```python
def scale_by_adafactor(min_dim_size_to_factor=32,
                      decay_rate=0.8, decay_offset=0,
                      beta2_cap=0.999,
                      clipping_threshold=None,
                      momentum=0.9, dtype_momentum=jnp.bfloat16,
                      eps=1e-30):
```

Key features:
- Factored second-moment estimation to reduce memory
- Configurable momentum with half-precision accumulation
- Gradient clipping by block RMS 
- Beta2 capping to avoid instabilities

Sources: [big_vision/optax.py:187-216]()

## Learning Rate Schedules

Learning rate schedules control how the learning rate changes during training. The schedules are created by `u.create_learning_rate_schedule()` and can be specified in the configuration:

```python
config.schedule = dict(warmup_steps=10_000, decay_type='cosine')
```

Common schedule options include:
- `cosine`: Cosine decay 
- `linear`: Linear decay
- `exponential`: Exponential decay
- `constant`: No decay

Sources: [big_vision/optax.py:87](), [big_vision/configs/vit_i1k.py:141](), [big_vision/configs/bit_i1k.py:70]()

## Pattern-Based Parameter Selection

One powerful feature of the Big Vision optimization system is the ability to select parameters using regex patterns. This is used for:

1. **Learning Rate Multipliers**: Apply different learning rates to different parts of the model
   ```python
   config.lr_mults = [(".*kernel$", 2.0)]  # 2x learning rate for kernel parameters
   ```

2. **Weight Decay Multipliers**: Apply different weight decay to different parts of the model
   ```python
   config.wd_mults = [(".*/kernel$", 1.0), (".*/bias$", 0.0)]  # No weight decay for biases
   ```

3. **Schedule Selection**: Apply different learning rate schedules to different parts of the model
   ```python
   config.schedule = [(".*transformer.*", schedule1), (".*head.*", schedule2)]
   ```

Sources: [big_vision/optax.py:114-123](), [big_vision/optax.py:132-138](), [big_vision/optax.py:79-82]()

## Advanced Optimization Techniques

### Gradient Accumulation

For training with very large effective batch sizes or with memory constraints, gradient accumulation allows splitting the batch into smaller chunks and accumulating gradients:

```python
def accumulate_gradient(loss_and_grad_fn, params, images, labels, accum_steps):
```

This function divides the batch into `accum_steps` smaller batches, computes and accumulates gradients for each, and then returns the average.

Sources: [big_vision/utils.py:328-347]()

### Gradient Clipping

Two gradient clipping methods are supported:

1. **Global Norm Clipping**: Clips gradients based on their global norm
   ```python
   clip_tx = optax.clip_by_global_norm(clip_norm)
   ```

2. **Per-Example Global Norm Clipping**: Clips each example's gradient before averaging
   ```python
   clip_tx = clip_by_per_example_global_norm(clip_norm)
   ```

Sources: [big_vision/optax.py:100-107](), [big_vision/optax.py:54-72]()

## Configuration Examples

### Vision Transformer (ViT) Configuration

```python
# Optimizer configuration
config.grad_clip_norm = 1.0
config.optax_name = 'scale_by_adam'
config.optax = dict(mu_dtype='bfloat16')

# Learning rate and schedule
config.lr = 0.001
config.wd = 0.0001
config.schedule = dict(warmup_steps=10_000, decay_type='cosine')
```

Sources: [big_vision/configs/vit_i1k.py:128-141]()

### Big Transfer (BiT) Configuration

```python
# Optimizer configuration
config.optax_name = 'big_vision.momentum_hp'
config.grad_clip_norm = 1.0

# Linear scaling rule based on batch size
config.wd = (1e-4 / 256) * config.input.batch_size
config.lr = (0.1 / 256) * config.input.batch_size
config.schedule = dict(decay_type='cosine', warmup_steps=1000)
```

Sources: [big_vision/configs/bit_i1k.py:64-70]()

## Integration with Training Loop

The optimization system integrates with the training loop through these key steps:

```mermaid
flowchart TD
    config["Configuration"] --> opt_make["optax.make(config, params)"]
    opt_make --> |"Returns"| tx["Optimizer Chain"]
    opt_make --> |"Returns"| lr_fns["LR Functions"]
    
    params["Initial Parameters"] --> opt_init["opt_state = tx.init(params)"]
    opt_init --> |"Creates"| opt_state["Optimizer State"]
    
    subgraph "Training Loop"
        direction TB
        batch["Batch of Data"] --> forward["Forward Pass"]
        forward --> |"Loss"| backward["Compute Gradients"]
        backward --> |"Gradients"| clip["Clip Gradients"]
        clip --> update["Update Parameters\ntx.update(grads, opt_state, params)"]
        update --> next["Next Iteration"]
        next --> batch
    end
    
    tx --> update
    opt_state --> update
    update --> |"Updates"| opt_state
    update --> |"Updates"| params
```

Sources: [big_vision/utils.py:328-347](), [big_vision/optax.py:75-149]()

## Summary

The optimization system in Big Vision provides a flexible, configuration-driven approach to optimization, with support for:

1. **Multiple optimizers** including standard optax optimizers and custom memory-efficient variants
2. **Pattern-based parameter selection** for fine-grained control over optimization
3. **Parameter freezing** to selectively update parts of the model
4. **Learning rate schedules** with various decay types and warmup periods
5. **Gradient clipping** both globally and per-example
6. **Weight decay** with configurable multipliers
7. **Memory optimization** through gradient accumulation and half-precision states

These features enable efficient training of large vision models on limited hardware resources while maintaining the flexibility required for research exploration.

---

# Page: Input Pipeline

# Input Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/bit_i1k.py](big_vision/configs/bit_i1k.py)
- [big_vision/configs/vit_i1k.py](big_vision/configs/vit_i1k.py)
- [big_vision/evaluators/common.py](big_vision/evaluators/common.py)
- [big_vision/evaluators/fewshot_lsr.py](big_vision/evaluators/fewshot_lsr.py)
- [big_vision/input_pipeline.py](big_vision/input_pipeline.py)
- [big_vision/optax.py](big_vision/optax.py)
- [big_vision/pp/builder.py](big_vision/pp/builder.py)
- [big_vision/pp/ops_general.py](big_vision/pp/ops_general.py)
- [big_vision/train.py](big_vision/train.py)

</details>



## Purpose and Scope

The Input Pipeline system manages data loading, preprocessing, batching, and distribution across devices for both training and inference in big_vision. It bridges TensorFlow Datasets with JAX-based training loops, handling data transformations, device sharding, and multi-host distribution.

For information about the preprocessing operations applied within the pipeline, see [Preprocessing Pipeline](#2.4). For model architecture details, see [Models](#2.3). For distributed training configuration, see [Sharding and Distributed Training](#2.7).

---

## System Architecture

The input pipeline consists of three main stages: data source creation, TensorFlow data pipeline construction, and JAX device distribution.

```mermaid
graph TB
    subgraph "Data Sources"
        TFDS["TensorFlow Datasets<br/>ds_core.get()"]
        Custom["Custom Data Sources<br/>JSONL, sequences"]
    end
    
    subgraph "TF Pipeline Construction"
        MakeTrain["make_for_train()<br/>Training pipeline"]
        MakeInfer["make_for_inference()<br/>Inference pipeline"]
        Training["training()<br/>Dataset orchestrator"]
    end
    
    subgraph "Preprocessing"
        PPBuilder["pp_builder.get_preprocess_fn()<br/>Preprocessing DSL"]
        PPOps["Preprocessing Operations<br/>decode, resize, augment"]
    end
    
    subgraph "Data Operations"
        Shuffle["Shuffle<br/>shuffle_buffer_size"]
        Cache["Cache<br/>raw_data, final_data"]
        Batch["Batch<br/>batch_size // jax.process_count()"]
        Prefetch["Prefetch<br/>prefetch to host"]
    end
    
    subgraph "JAX Distribution"
        StartGlobal["start_global()<br/>Device distribution"]
        FSArray["make_fsarray_from_local_slice()<br/>Global device arrays"]
        TFToNumpy["tf_to_numpy()<br/>Tensor conversion"]
    end
    
    TFDS --> Training
    Custom --> Training
    Training --> MakeTrain
    Training --> MakeInfer
    
    MakeTrain --> PPBuilder
    MakeInfer --> PPBuilder
    PPBuilder --> PPOps
    
    PPOps --> Shuffle
    Shuffle --> Cache
    Cache --> Batch
    Batch --> Prefetch
    
    Prefetch --> StartGlobal
    StartGlobal --> TFToNumpy
    TFToNumpy --> FSArray
    
    style StartGlobal fill:#f9f9f9
    style Training fill:#f9f9f9
```

**Sources:** [big_vision/input_pipeline.py:1-358](), [big_vision/train.py:156-182]()

---

## Training Pipeline

### Function: `training(input_config)`

The `training()` function is the main entry point for creating training datasets. It handles both single-dataset and mixed-dataset scenarios.

```mermaid
graph LR
    Config["input_config<br/>ConfigDict"]
    CheckMix{"Single or<br/>Mixed Dataset?"}
    Single["Single Dataset<br/>ds_core.get()"]
    Mixed["Mixed Datasets<br/>ThreadPool loading"]
    
    MakeTrain["make_for_train()<br/>Per-dataset pipeline"]
    Sample["tf.data.Dataset.sample_from_datasets()<br/>Weighted sampling"]
    
    Output["(train_ds, total_examples)"]
    
    Config --> CheckMix
    CheckMix -->|"name is string"| Single
    CheckMix -->|"name is dict"| Mixed
    
    Single --> MakeTrain
    Mixed --> MakeTrain
    MakeTrain --> Sample
    Sample --> Output
    Single --> Output
```

**Key Behavior:**

| Configuration | Behavior |
|--------------|----------|
| `input_config.data.name` is string | Single dataset loaded via `ds_core.get()` |
| `input_config.data` is dict | Multiple datasets loaded in parallel, mixed with weights |
| `batch_size` | Global batch size, automatically divided by `jax.process_count()` |
| `shuffle_buffer_size` | Size of shuffle buffer (per host) |
| `cache_raw` | Cache raw data before preprocessing |
| `prefetch` | Number of batches to prefetch to host (default: 2) |

**Sources:** [big_vision/input_pipeline.py:80-173]()

### Function: `make_for_train()`

Creates the tf.data pipeline for training with shuffling, augmentation, and batching.

**Pipeline Stages:**

1. **Pre-filtering:** Optional `pre_filter_fn` applied before caching
2. **Caching:** `cache_raw=True` caches raw data (consumes RAM)
3. **Shuffling:** `shuffle(shuffle_buffer_size, reshuffle_each_iteration=True)`
4. **Repeat:** `repeat(None)` for infinite iteration
5. **Preprocessing:** `map(preprocess_fn, num_parallel_calls=100)`
6. **Post-filtering:** Optional `post_filter_fn` after preprocessing
7. **Error handling:** `ignore_errors()` if `skip_errors=True`
8. **Packing:** Optional sequence packing (for multi-modal data)
9. **Batching:** `batch(batch_size // jax.process_count(), drop_remainder=True)`
10. **Prefetching:** `prefetch(prefetch)`

**Important Design Decisions:**

- **Shuffle then repeat:** Each epoch sees all data before the next begins, critical for small epoch counts
- **Drop remainder:** Makes shapes fully static for JAX compilation
- **Per-process batching:** Batch size automatically divided by process count

**Sources:** [big_vision/input_pipeline.py:36-77]()

---

## Inference Pipeline

### The Padding Strategy

For distributed inference, data must be evenly distributed across all devices and hosts. The `make_for_inference()` function implements an "infinite padding" strategy to handle uneven data sizes.

```mermaid
graph TB
    Data["Original Dataset<br/>N examples"]
    AddMask["Add _mask=True<br/>_add_internal_fields()"]
    PadData["Infinite Padding Dataset<br/>zeros with _mask=False"]
    Concat["concatenate()<br/>Original + Padding"]
    
    Batch["ragged_batch()<br/>local_batch_size"]
    CalcBatches["Calculate num_batches<br/>ceil(max(num_ex_per_process) / local_batch_size)"]
    Take["take(num_batches)<br/>Finite batches"]
    
    Cache["cache()<br/>cache_final"]
    Repeat["repeat()<br/>Infinite iteration"]
    
    Data --> AddMask
    AddMask --> Concat
    PadData --> Concat
    
    Concat --> Batch
    Batch --> CalcBatches
    CalcBatches --> Take
    Take --> Cache
    Cache --> Repeat
    
    style AddMask fill:#f9f9f9
    style PadData fill:#f9f9f9
```

**How Padding Works:**

1. **Add `_mask` field:** Each real example gets `_mask=True` via `_add_internal_fields()`
2. **Concatenate padding:** Append infinite zero-valued examples with `_mask=False`
3. **Consistent batching:** All hosts process same number of batches
4. **Filter during aggregation:** Metrics ignore examples where `_mask=False`

**Sources:** [big_vision/input_pipeline.py:181-210](), [big_vision/input_pipeline.py:213-236]()

### Function: `make_for_inference()`

**Parameters:**

```python
def make_for_inference(
    data,                    # tf.data.Dataset to process
    preprocess_fn,           # Preprocessing function
    batch_size,              # Global batch size
    num_ex_per_process,      # Examples per process (for padding calculation)
    cache_raw=False,         # Cache before preprocessing
    cache_final=False,       # Cache after batching
    num_parallel_calls=100,  # Parallel preprocessing workers
    prefetch=1,              # Prefetch batches
)
```

**Returns:** `(data, num_batches)` tuple

**Key Features:**

- **Ragged batching:** `ragged_batch()` allows variable-length sequences
- **Synchronized batches:** All hosts process identical number of batches
- **Cache timing:** `cache()` called after `take()` to cache finite data
- **Repeat for multiple runs:** `repeat()` enables multiple evaluation passes

**Sources:** [big_vision/input_pipeline.py:181-210]()

---

## Device Distribution

### Function: `start_global()`

Distributes batches across global devices and converts TensorFlow tensors to JAX arrays.

```mermaid
graph LR
    TFData["tf.data.Dataset<br/>TF Tensors"]
    Iterator["Python Iterator<br/>iter(data)"]
    
    Warmup["threadstart_iterator()<br/>Pre-start in background"]
    Convert["tf_to_numpy()<br/>TF → NumPy conversion"]
    Shard["make_fsarray_from_local_slice()<br/>Create global arrays"]
    
    Prefetch["prefetch_iterator()<br/>n_prefetch batches ahead"]
    Output["Iterator yielding<br/>JAX global arrays"]
    
    TFData --> Iterator
    Iterator --> Warmup
    Warmup --> Convert
    Convert --> Shard
    Shard --> Prefetch
    Prefetch --> Output
    
    style Shard fill:#f9f9f9
```

**Signature:**

```python
def start_global(
    data,                      # tf.data.Dataset
    global_devices,            # List of all JAX devices (ordered)
    n_prefetch=1,              # Batches to prefetch
    keep_on_cpu=frozenset(),   # Keys to keep on CPU (strings, ragged)
    warmup=False,              # Start fetching immediately
)
```

**Device Order Requirement:**

The order of `global_devices` must match the device order used for model parameters and optimizer state. Typically obtained via `mesh.devices.flatten()`.

**Sources:** [big_vision/input_pipeline.py:316-329](), [big_vision/train.py:149-182]()

### Tensor Conversion: `tf_to_numpy()`

Handles conversion of TensorFlow tensors to NumPy arrays with special handling for:

- **Dense numeric tensors:** Direct `.numpy()` conversion
- **String tensors:** Decode bytes to strings using `np.vectorize(bytes.decode)`
- **RaggedTensors:** Reconstruct arrays from variable-length pieces
  - If all rows same length: return dense array
  - If truly ragged: return object array with variable-length elements

**Sources:** [big_vision/input_pipeline.py:283-311]()

---

## Dataset Mixing

For multi-task training, the input pipeline can mix multiple datasets with specified weights.

### Configuration Example

```python
config.input.data = {
    "dataset_a": 0.6,  # 60% of batches
    "dataset_b": 0.3,  # 30% of batches
    "dataset_c": 0.1,  # 10% of batches
}
config.dataset_a.data = dict(name="imagenet2012", split="train")
config.dataset_a.pp = "decode|resize(224)|value_range(-1,1)"
```

### Mixing Process

```mermaid
graph TB
    Config["Input Config<br/>data dict with weights"]
    
    subgraph "Parallel Loading"
        Pool["ThreadPool<br/>Parallel dataset creation"]
        DS_A["Dataset A<br/>make_for_train()"]
        DS_B["Dataset B<br/>make_for_train()"]
        DS_C["Dataset C<br/>make_for_train()"]
    end
    
    Normalize["Normalize Weights<br/>Sum to 1.0"]
    Sample["tf.data.Dataset.sample_from_datasets()<br/>Weighted sampling"]
    Pack["Optional Packing<br/>sequence_packing"]
    Batch["Global Batching<br/>batch(batch_size // process_count)"]
    
    Config --> Pool
    Pool --> DS_A
    Pool --> DS_B
    Pool --> DS_C
    
    DS_A --> Normalize
    DS_B --> Normalize
    DS_C --> Normalize
    
    Normalize --> Sample
    Sample --> Pack
    Pack --> Batch
```

**Key Implementation Details:**

| Aspect | Behavior |
|--------|----------|
| **Parallel loading** | `ThreadPool` with configurable size (`thread_pool_size`) |
| **Weight normalization** | Weights automatically normalized to sum to 1.0 |
| **Zero weights** | Datasets with weight=0 skipped entirely |
| **Per-dataset config** | Each dataset has own `data`, `pp`, `tfdata`, etc. |
| **Key filtering** | Optional `keep_only` to keep only specified keys |
| **No batching** | Individual datasets unbatched, batching after mixing |

**Sources:** [big_vision/input_pipeline.py:119-173]()

---

## Configuration in Training

### Training Configuration

From `train.py`, the input pipeline is configured and started:

```python
# Configuration
config.input.batch_size = 4096
config.input.data = dict(name='imagenet2012', split='train[:99%]')
config.input.pp = 'decode_jpeg_and_inception_crop(224)|flip_lr|value_range(-1,1)|onehot(1000)'
config.input.shuffle_buffer_size = 250_000
config.input.cache_raw = True  # Cache raw data (uses ~120GB RAM for ImageNet)
config.input.prefetch = 8  # Prefetch to host

# In train.py
train_ds, ntrain_img = input_pipeline.training(config.input)
train_iter = input_pipeline.start_global(train_ds, devices_flat, n_prefetch=1)
```

**Batch Size Calculation:**

The global batch size is automatically divided by `jax.device_count()`:

```python
batch_size = config.input.batch_size
local_batch_size = batch_size // jax.process_count()
per_device_batch_size = batch_size // jax.device_count()
```

**Sources:** [big_vision/train.py:157-182](), [big_vision/configs/vit_i1k.py:86-114]()

### Evaluation Configuration

From `evaluators/common.py`, evaluation uses a specialized pipeline:

```python
def eval_input_pipeline(
    data, pp_fn, batch_size, devices,
    keep_on_cpu=(),    # Keys to keep on CPU (strings, ragged)
    cache="pipeline",  # Caching strategy
    prefetch=1,
    warmup=False,      # Pre-start fetching
):
    data_source = ds_core.get(**data)
    tfdata, steps = input_pipeline.make_for_inference(
        data_source.get_tfdata(ordered=True, allow_cache=cache.lower() != "none"),
        batch_size=batch_size,
        num_ex_per_process=data_source.num_examples_per_process(),
        preprocess_fn=pp_builder.get_preprocess_fn(pp_fn, str(data)),
        cache_final=cache == "raw_data",
        cache_raw=cache == "final_data"
    )
    return lambda: input_pipeline.start_global(tfdata, devices, prefetch, keep_on_cpu, warmup), steps
```

**Sources:** [big_vision/evaluators/common.py:115-164]()

---

## Caching Strategies

The input pipeline supports multiple caching strategies to trade RAM for speed:

| Strategy | Description | RAM Usage | Speed | Use Case |
|----------|-------------|-----------|-------|----------|
| `"none"` | No caching, rebuild pipeline each run | Minimal | Slowest | Large datasets, limited RAM |
| `"pipeline"` | Keep tf.data pipeline alive | Low | Fast | Multiple eval runs |
| `"raw_data"` | Cache before preprocessing | Medium | Faster | Expensive data loading |
| `"final_data"` | Cache after preprocessing | High | Fastest | Expensive preprocessing |

**Configuration:**

```python
# Training
config.input.cache_raw = True  # Cache before preprocessing

# Evaluation
config.evals.val.cache = 'final_data'  # Cache after preprocessing
```

**Sources:** [big_vision/input_pipeline.py:51-52](), [big_vision/evaluators/common.py:128-134]()

---

## Advanced Features

### Prefetching

Two levels of prefetching exist:

1. **TensorFlow prefetching:** `data.prefetch(n)` in tf.data pipeline
2. **JAX prefetching:** `prefetch_iterator(it, n)` after conversion to JAX arrays

```python
# TensorFlow prefetch (to host memory)
config.input.prefetch = 8

# JAX prefetch (to device)
config.prefetch_to_device = 4
```

**Sources:** [big_vision/input_pipeline.py:250-267](), [big_vision/train.py:181-182]()

### Warm Start

The `warmup=True` flag pre-starts the iterator in a background thread, filling shuffle buffers before training begins:

```python
train_iter = input_pipeline.start_global(train_ds, devices_flat, n_prefetch=1)

# For evaluation with warmup
get_data_iter = lambda: input_pipeline.start_global(
    tfdata, devices, prefetch, keep_on_cpu, warmup=True
)
```

**Sources:** [big_vision/input_pipeline.py:270-280](), [big_vision/input_pipeline.py:326]()

### TPU-Specific Optimizations

The pipeline applies TPU-specific options via `_add_tpu_host_options()`:

```python
options = tf.data.Options()
options.threading.private_threadpool_size = 48
options.threading.max_intra_op_parallelism = 1
options.experimental_optimization.inject_prefetch = False  # Prevent RAM exhaustion
```

These settings prevent automatic optimizations that can consume excessive RAM on TPU hosts.

**Sources:** [big_vision/input_pipeline.py:239-247]()

### Sequence Packing

For variable-length sequences (text, patches), the pipeline supports packing multiple examples into fixed-size batches:

```python
config.input.pack = dict(
    max_length=512,
    keys=["tokens", "segment_ids"],
)
```

Packing is applied before final batching.

**Sources:** [big_vision/input_pipeline.py:66-70](), [big_vision/input_pipeline.py:162-166]()

---

## Usage Patterns

### Training Loop Integration

```python
# 1. Create pipeline
train_ds, ntrain_img = input_pipeline.training(config.input)

# 2. Start iterator with device distribution
train_iter = input_pipeline.start_global(train_ds, devices_flat, n_prefetch=1)

# 3. Iterate in training loop
for step, batch in zip(range(first_step + 1, total_steps + 1), train_iter):
    train_state, measurements = update_fn(train_state, rng_loop, batch)
```

**Sources:** [big_vision/train.py:168-182](), [big_vision/train.py:436-442]()

### Evaluation Integration

```python
# 1. Create evaluation pipeline (persistent or per-run)
get_data_iter, steps = eval_input_pipeline(
    data=config.data,
    pp_fn=config.pp_fn,
    batch_size=config.batch_size,
    devices=devices,
    cache="pipeline",
)

# 2. Run evaluation
for batch, _ in zip(get_data_iter(), range(steps)):
    labels, mask = batch.pop("label"), batch.pop("_mask")
    predictions = model.apply(params, batch["image"])
    # Filter by mask for aggregation
    predictions = predictions[mask]
    labels = labels[mask]
```

**Sources:** [big_vision/evaluators/fewshot_lsr.py:154-180](), [big_vision/evaluators/fewshot_lsr.py:186-196]()

---

## Implementation Notes

### Design Principles

1. **Automatic multi-host handling:** Batch sizes automatically divided by process count
2. **Device order consistency:** Critical for correctness across training components
3. **Static shapes:** `drop_remainder=True` ensures fully static shapes for JAX
4. **Padding for eval:** Ensures all hosts process equal batches
5. **TF to JAX boundary:** Clean conversion from TensorFlow to JAX arrays

### Common Pitfalls

| Issue | Cause | Solution |
|-------|-------|----------|
| OOM during caching | `cache_raw=True` on large dataset | Use `cache='none'` or smaller dataset |
| Batch size errors | Not divisible by device count | Ensure `batch_size % jax.device_count() == 0` |
| Slow evaluation | Recreating pipeline each run | Use `cache='pipeline'` or higher |
| NaN in metrics | Not filtering padded examples | Filter by `_mask` field in aggregation |
| Wrong epoch count | Incorrect `ntrain_img` | Verify dataset size with `total_examples` |

**Sources:** [big_vision/train.py:159-166](), [big_vision/evaluators/common.py:128-164]()

---

# Page: Sharding and Distributed Training

# Sharding and Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [big_vision/evaluators/common.py](big_vision/evaluators/common.py)
- [big_vision/models/vit.py](big_vision/models/vit.py)
- [big_vision/pp/ops_general.py](big_vision/pp/ops_general.py)
- [big_vision/train.py](big_vision/train.py)

</details>



This document explains how big_vision enables efficient distributed training across multiple devices (GPUs or TPUs) using JAX's sharding capabilities. It covers the device mesh configuration, sharding strategies, and practical implementation details for scaling large vision models across hundreds or thousands of accelerators.

## Device Mesh and Sharding Overview

In big_vision, distributed training leverages JAX's ability to shard computations and parameters across multiple devices. This is implemented through a device mesh abstraction that organizes physical devices into logical dimensions for different forms of parallelism.

```mermaid
flowchart TB
    subgraph "Distributed Training Components"
        A["Configuration"] --> B["Device Mesh"]
        A --> C["Sharding Rules"]
        A --> D["Sharding Strategy"]
        
        B --> E["Parameter Sharding"]
        C --> E
        D --> E
        
        E --> F["Distributed Computation"]
        
        G["Input Pipeline"] --> F
    end
```

Sources: [big_vision/train.py:125-144](). [big_vision/sharding.py:38-71]()

## Device Mesh Configuration

The device mesh defines how physical devices are arranged logically. This organization determines how data and parameters will be distributed and how devices will communicate.

### Creating the Device Mesh

In the training loop, the mesh is configured through the `config.mesh` parameter:

```mermaid
graph TD
    subgraph "Device Mesh Creation"
        A["config_mesh = [('data', jax.device_count())]"] --> B["Create Device Mesh"]
        B --> C["NamedSharding with PartitionSpec"]
    end
    
    subgraph "Example 8-Device Mesh"
        D0["Device 0"] --- D1["Device 1"] --- D2["Device 2"] --- D3["Device 3"]
        D4["Device 4"] --- D5["Device 5"] --- D6["Device 6"] --- D7["Device 7"]
        D0 --- D4
        D1 --- D5
        D2 --- D6
        D3 --- D7
    end
```

The default configuration creates a simple data-parallel arrangement where all devices are along a single "data" axis:

```python
config_mesh = config.get("mesh", [("data", jax.device_count())])
```

For more complex models or larger device counts, you can create multi-dimensional meshes:

```python
# Example: 2D mesh for hybrid parallelism
config_mesh = [("data", 16), ("model", 4)]  # 64 devices total
```

Sources: [big_vision/train.py:133-142]()

## Sharding Rules

Sharding rules map logical axes (used in model definitions) to mesh axes (defined in the device mesh). They provide the translation between how models express their parallelism needs and how devices are physically arranged.

### Default Sharding Rules

```python
sharding_rules = config.get("sharding_rules", [("act_batch", "data")])
```

This default rule maps the "act_batch" logical axis (typically the batch dimension in activations) to the "data" mesh axis, enabling basic data parallelism.

### Applying Sharding Rules

Rules are applied within a logical context when inferring parameter sharding:

```python
with nn.logical_axis_rules(sharding_rules):
    train_state_sharding = bv_sharding.infer_sharding(
        train_state_shape, strategy=strategy, mesh=mesh)
```

Sources: [big_vision/train.py:136-143](), [big_vision/sharding.py:38-71]()

## Sharding Strategies

Sharding strategies determine how parameters are distributed across devices. The big_vision repository provides several approaches for different use cases.

```mermaid
flowchart LR
    subgraph "Available Sharding Strategies"
        S1["replicate"] --> D1["Full parameter replication"]
        S2["fsdp"] --> D2["Fully Sharded Data Parallel"]
        S3["logical_partitioning"] --> D3["Use Flax annotations"]
        S4["shard_dim"] --> D4["Shard specific dimension"]
    end
```

### Strategy Configuration

Strategies are specified in the configuration as pattern-strategy pairs:

```python
strategy = config.get("sharding_strategy", [(".*", "replicate")])
```

Each pair consists of a regex pattern for matching parameter names, and the strategy to apply. Earlier patterns take precedence, allowing fine-grained control.

Sources: [big_vision/sharding.py:83-197]()

### Available Strategies

#### 1. Replicate

Parameters are fully replicated across all devices:

```python
@Registry.register("shardings.replicate")
def replicate():
    """Full replication sharding rule."""
```

#### 2. FSDP (Fully Sharded Data Parallel)

Shards a parameter's largest dimension across devices:

```python
@Registry.register("shardings.fsdp")
def fsdp(axis, min_size_to_shard_mb=4):
    """FSDP sharding rule.
    Shards the largest dimension that is not sharded already and is divisible
    by the total device count."""
```

#### 3. Logical Partitioning

Uses Flax's built-in logical partitioning annotations:

```python
@Registry.register("shardings.logical_partitioning")
def logical_partitioning():
    """Manual sharding based on Flax's logical partitioning annotations."""
```

#### 4. Shard Dimension

Explicitly shards a specific dimension:

```python
@Registry.register("shardings.shard_dim")
def shard_dim(axis, dim, ignore_ndim_error=False):
    """Shards the given dimension along the given axis."""
```

Sources: [big_vision/sharding.py:83-197]()

## Parameter Sharding Process

The process of sharding parameters involves several steps:

```mermaid
flowchart TD
    subgraph "Parameter Sharding Flow"
        A["Define model structure"] --> B["Infer parameter shapes"]
        B --> C["Apply sharding strategies"]
        C --> D["Create partitioning specs"]
        D --> E["Initialize with specified shardings"]
        E --> F["Transfer to devices"]
    end
```

### Sharding Inference

The `infer_sharding` function automatically determines appropriate sharding for each parameter:

```python
train_state_sharding = bv_sharding.infer_sharding(
    train_state_shape, strategy=strategy, mesh=mesh)
```

This function maps the parameter tree to shardings based on the specified strategy and mesh.

### Parameter Transfer to Devices

Once sharding is determined, parameters are initialized and transferred to devices:

```python
params = jax.jit(init, out_shardings=train_state_sharding["params"])(rng_init)
opt = jax.jit(tx.init, out_shardings=train_state_sharding["opt"])(params)
```

The `out_shardings` parameter tells JAX how to distribute the results across devices.

Sources: [big_vision/train.py:236-264](), [big_vision/sharding.py:38-71]()

## The Update Function

The core of distributed training is the update function, which processes batches of data across devices:

```python
@functools.partial(
    jax.jit,
    donate_argnums=(0,),
    out_shardings=(train_state_sharding, repl_sharding))
def update_fn(train_state, rng, batch):
    """Update step."""
    # Implementation details...
```

The `out_shardings` parameter specifies how the result should be distributed:
- `train_state_sharding` for the updated parameters and optimizer state
- `repl_sharding` for the metrics that are replicated across devices

Sources: [big_vision/train.py:271-315]()

## Data-Parallel Training Flow

For data parallelism, each device processes a different subset of the batch:

```mermaid
flowchart LR
    subgraph "Data-Parallel Training"
        A["Global Batch"] --> |"Split"| B1["Device 1 Slice"]
        A --> |"Split"| B2["Device 2 Slice"]
        A --> |"Split"| B3["..."]
        A --> |"Split"| B4["Device N Slice"]
        
        B1 --> C1["Forward & Backward"]
        B2 --> C2["Forward & Backward"]
        B3 --> C3["Forward & Backward"]
        B4 --> C4["Forward & Backward"]
        
        C1 --> D["AllReduce Gradients"]
        C2 --> D
        C3 --> D
        C4 --> D
        
        D --> E["Update Parameters"]
    end
```

### Batch Size Requirements

The global batch size must be divisible by the number of devices:

```python
batch_size = config.input.batch_size
if batch_size % jax.device_count() != 0:
  raise ValueError(f"Batch size ({batch_size}) must be divisible by device number ({jax.device_count()})")
```

This ensures that each device gets an equal number of examples.

### Input Pipeline

The input pipeline starts globally and prefetches batches to devices:

```python
train_iter = input_pipeline.start_global(train_ds, devices_flat, n_prefetch)
```

Sources: [big_vision/train.py:157-165](), [big_vision/train.py:182]()

## Specialized Sharding Techniques

### For Very Large Models

For models that exceed single-device memory:

1. Use FSDP for large parameter matrices:
```python
strategy = [(".*kernel", "fsdp(data, min_size_to_shard_mb=16)")]
```

2. Combine with parameter and optimizer state sharding:
```python
# Shard parameters across all available devices
strategy = [(".*", "fsdp(data)")]
```

### For Multi-Tower Models

For models with separate image and text encoders (like SigLIP or PaliGemma), consider sharding different components differently:

```python
strategy = [
    ("image_encoder.*", "fsdp(model)"),
    ("text_encoder.*", "fsdp(data)"),
    (".*", "replicate")
]
```

Sources: [big_vision/trainers/proj/paligemma/predict_fns.py:71-77](), [big_vision/sharding.py:104-139]()

## Checkpoint Management with Distributed Arrays

When saving and loading checkpoints, big_vision manages the complexity of distributed arrays:

```python
# Save train state with distributed arrays
u.save_checkpoint_ts(ckpt_mngr, ckpt, save_ckpt_path, step, keep)

# Load with the correct shardings
loaded = u.load_checkpoint_ts(resume_ckpt_path, tree=shardings, shardings=shardings)
```

The `GlobalAsyncCheckpointManager` handles serialization and deserialization of distributed arrays efficiently.

Sources: [big_vision/train.py:465-483](), [big_vision/train.py:338-352]()

## Evaluation in a Distributed Setting

Evaluation runs while maintaining the same sharding configuration:

```python
with mesh, nn.logical_axis_rules(sharding_rules):
    for key, value in evaluator.run(train_state):
        mw.measure(f"{prefix}{key}", value)
```

Specialized helper functions like `process_sum` in the evaluators aggregate results across processes:

```python
def process_sum(tree):
    """Sums the pytree across all processes."""
    if jax.process_count() == 1:  # Avoids corner-cases on donuts.
        return tree
    with jax.transfer_guard_device_to_host("allow"):
        gathered = jax.experimental.multihost_utils.process_allgather(tree)
    return jax.tree.map(functools.partial(np.sum, axis=0), gathered)
```

Sources: [big_vision/train.py:485-495](), [big_vision/evaluators/common.py:167-174]()

## Common Sharding Configurations

| Use Case | Mesh Configuration | Sharding Rules | Sharding Strategy |
|----------|-------------------|----------------|-------------------|
| Basic Data Parallel | `[("data", jax.device_count())]` | `[("act_batch", "data")]` | `[(".*", "replicate")]` |
| Memory-Efficient | `[("data", jax.device_count())]` | `[("act_batch", "data")]` | `[(".*kernel", "fsdp(data)")]` |
| Hybrid Parallelism | `[("data", 16), ("model", 4)]` | `[("act_batch", "data"), ("hidden", "model")]` | Complex strategies |

## Best Practices

1. **Batch Size**: Choose a batch size divisible by device count and large enough for efficient utilization
2. **Memory Management**: Use FSDP for large parameters with appropriate `min_size_to_shard_mb`
3. **Communication Efficiency**: Organize device mesh to match physical topology
4. **Parameter Sharing**: Consider replicating small, frequently accessed parameters
5. **Sharding Strategy Order**: Pattern order matters - more specific patterns should come first

## Debugging Tips

- Use `parameter_overview.log_parameter_overview()` to inspect parameter distribution
- Check device memory utilization with profiling tools
- Verify that the global batch size is divisible by the device count
- Ensure that sharding patterns match parameter names correctly

Sources: [big_vision/train.py:260-263]()

---

# Page: Vision-Language Models

# Vision-Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/proj/image_text/README.md](big_vision/configs/proj/image_text/README.md)
- [big_vision/configs/proj/image_text/README_lit.md](big_vision/configs/proj/image_text/README_lit.md)
- [big_vision/configs/proj/image_text/README_siglip2.md](big_vision/configs/proj/image_text/README_siglip2.md)
- [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb](big_vision/configs/proj/image_text/SigLIP2_demo.ipynb)
- [big_vision/models/proj/image_text/text_transformer.py](big_vision/models/proj/image_text/text_transformer.py)
- [big_vision/models/proj/image_text/two_towers.py](big_vision/models/proj/image_text/two_towers.py)

</details>



This document covers the multimodal vision-language models in big_vision that process both images and text to produce aligned embeddings. These models enable zero-shot classification, image-text retrieval, and serve as visual encoders for larger vision-language systems.

For information about training workflows for these models, see [Transfer Learning](#5.1). For details on specific model architectures, see the sub-pages: [Two-Tower Architecture](#3.1), [SigLIP](#3.2), [SigLIP2](#3.3), and [PaliGemma](#3.4).

**Scope**: This page covers the common patterns, components, and infrastructure shared across image-text models. Individual model implementations and training recipes are detailed in their respective sub-pages.

## Overview

Vision-language models in big_vision are primarily built on a **two-tower architecture** where separate encoders process images and text independently, projecting them into a shared embedding space. The models support:

- **Contrastive learning** with pairwise similarity computation
- **Zero-shot classification** using text prompts as class labels
- **Image-text retrieval** in both directions (I→T and T→I)
- **Transfer learning** as feature extractors for downstream tasks

The repository contains implementations ranging from the foundational two-tower pattern through SigLIP (Sigmoid Loss for Language Image Pre-training) to advanced multilingual variants with variable resolution support.

**Sources**: [big_vision/configs/proj/image_text/README.md:1-7]()

## Architecture Components

```mermaid
graph TB
    subgraph "Model Factory Pattern"
        TwoTowersModel["two_towers.Model<br/>(nn.Module)"]
        ImageModelStr["image_model: str<br/>default='vit'"]
        TextModelStr["text_model: str<br/>default='proj.image_text.text_transformer'"]
        OutDim["out_dim: Union[int, Tuple[int,int]]"]
        TempInit["temperature_init: float"]
        BiasInit["bias_init: Optional[float]"]
    end
    
    subgraph "Image Tower"
        ImportImage["importlib.import_module<br/>f'big_vision.models.{image_model}'"]
        ImageEncoder["ViT / NaFlex ViT"]
        ImageParams["image: ConfigDict"]
        ZImg["zimg: (B,C) embeddings"]
        ImgNorm["img/normalized"]
    end
    
    subgraph "Text Tower"
        ImportText["importlib.import_module<br/>f'big_vision.models.{text_model}'"]
        TextEncoder["text_transformer.Model"]
        TextParams["text: ConfigDict"]
        ZTxt["ztxt: (B,C) embeddings"]
        TxtNorm["txt/normalized"]
    end
    
    subgraph "Learned Parameters"
        TParam["t: exp(log(temperature_init))<br/>Trainable temperature"]
        BParam["b: bias_init<br/>Optional bias"]
    end
    
    subgraph "Output Dictionary"
        OutputDict["out dict:<br/>- img/norm, txt/norm<br/>- img/normalized, txt/normalized<br/>- t, t/parameter<br/>- b (optional)"]
    end
    
    TwoTowersModel --> ImageModelStr
    TwoTowersModel --> TextModelStr
    TwoTowersModel --> OutDim
    TwoTowersModel --> TempInit
    TwoTowersModel --> BiasInit
    
    ImageModelStr --> ImportImage
    ImportImage --> ImageEncoder
    ImageParams --> ImageEncoder
    ImageEncoder --> ZImg
    ZImg --> ImgNorm
    
    TextModelStr --> ImportText
    ImportText --> TextEncoder
    TextParams --> TextEncoder
    TextEncoder --> ZTxt
    ZTxt --> TxtNorm
    
    TwoTowersModel --> TParam
    TwoTowersModel --> BParam
    
    ImgNorm --> OutputDict
    TxtNorm --> OutputDict
    TParam --> OutputDict
    BParam --> OutputDict
```

**Core Model Structure**

The `two_towers.Model` class implements the foundational pattern where image and text encoders operate independently:

| Component | Type | Purpose |
|-----------|------|---------|
| `image_model` | `str` | Module path for image encoder (default: `"vit"`) |
| `text_model` | `str` | Module path for text encoder (default: `"proj.image_text.text_transformer"`) |
| `out_dim` | `int` or `(int, int)` | Output embedding dimension(s) |
| `temperature_init` | `float` | Initial value for learnable temperature parameter |
| `bias_init` | `float` or `None` | Optional learnable bias for similarity scores |

The model dynamically imports encoder implementations using `importlib.import_module()` and instantiates them with configuration dictionaries. Each encoder produces embeddings that are L2-normalized before being returned.

**Sources**: [big_vision/models/proj/image_text/two_towers.py:28-91]()

## Image and Text Encoders

```mermaid
graph LR
    subgraph "Image Encoding Pipeline"
        ImageInput["Image<br/>(H,W,3)"]
        ImagePreproc["Preprocessing<br/>resize + value_range"]
        ViT["ViT Encoder<br/>variants: B/16, L/16, So400m"]
        ViTPool["Pooling<br/>pool_type='map'"]
        ImageDense["Dense(out_dim)"]
        ImageEmbed["Image Embedding<br/>(B,C)"]
    end
    
    subgraph "Text Encoding Pipeline"
        TextInput["Text tokens<br/>(B,seqlen)"]
        Embedding["nn.Embed<br/>vocab_size=256k"]
        PosEmb["pos_embedding"]
        TextTransformer["Transformer Encoder<br/>depth=12, width=512"]
        TextPool["Pooling<br/>last/first/mean/max/map"]
        TextDense["Dense(num_classes)"]
        TextEmbed["Text Embedding<br/>(B,C)"]
    end
    
    subgraph "Normalization"
        L2Norm["L2 Normalization<br/>x / (norm + 1e-8)"]
        NormEmbed["Normalized Embeddings<br/>used for similarity"]
    end
    
    ImageInput --> ImagePreproc
    ImagePreproc --> ViT
    ViT --> ViTPool
    ViTPool --> ImageDense
    ImageDense --> ImageEmbed
    
    TextInput --> Embedding
    Embedding --> PosEmb
    PosEmb --> TextTransformer
    TextTransformer --> TextPool
    TextPool --> TextDense
    TextDense --> TextEmbed
    
    ImageEmbed --> L2Norm
    TextEmbed --> L2Norm
    L2Norm --> NormEmbed
```

**Image Encoder Configuration**

The image encoder is typically a Vision Transformer (ViT) configured through the `image` parameter dictionary:

```python
# Example configuration from SigLIP2
image=dict(
    pool_type='map',
    scan=True,
    variant='So400m/16',
)
```

Key parameters:
- `variant`: Model size and patch size (e.g., `"B/16"`, `"L/16"`, `"So400m/14"`)
- `pool_type`: Aggregation strategy (`"map"`, `"gap"`, `"gmp"`, `"token"`)
- `scan`: Enable JAX scan for memory efficiency during training

**Text Encoder Configuration**

The text encoder is a transformer-based model with CLIP-style architecture:

```python
# Example configuration
text=dict(
    scan=True,
    variant='So400m',  # Determines width, depth, mlp_dim, num_heads
    vocab_size=256_000,
    pool_type='last',  # Use last token (EOS) for embedding
)
```

The `text_transformer.Model` implements a causal transformer with:
- Token embeddings via `nn.Embed`
- Learned positional embeddings
- Multi-head self-attention with optional autoregressive masking
- Pooling strategies: `"last"` (EOS token), `"first"` (BOS), `"mean"`, `"max"`, `"map"` (attention pooling)

**Sources**: [big_vision/models/proj/image_text/two_towers.py:49-75](), [big_vision/models/proj/image_text/text_transformer.py:29-99]()

## Embedding Space and Similarity Computation

The two-tower architecture produces normalized embeddings that enable efficient similarity computation:

**Normalization Process**

```python
# From two_towers.py __call__ method
out["img/norm"] = jnp.linalg.norm(zimg, axis=1, keepdims=True)
out["img/normalized"] = zimg = zimg / (out["img/norm"] + 1e-8)

out["txt/norm"] = jnp.linalg.norm(ztxt, axis=1, keepdims=True)
out["txt/normalized"] = ztxt = ztxt / (out["txt/norm"] + 1e-8)
```

**Learned Temperature and Bias**

The model includes learnable parameters for scaling similarities:

| Parameter | Purpose | Initialization |
|-----------|---------|----------------|
| `t` | Temperature scaling | `exp(log(temperature_init))` |
| `b` | Additive bias | `bias_init` (optional) |

The temperature parameter `t` is stored in log-space as a trainable parameter and exponentiated during inference. Typical learned values are in the range 50-110.

**Similarity Computation**

```python
# From SigLIP2_demo.ipynb
tempered_logits = zimg @ ztxt.T * t  # (B_img, B_txt)
probs = 1 / (1 + np.exp(-tempered_logits - b))  # Sigmoid with bias
```

This produces a matrix of probabilities where `probs[i, j]` indicates the likelihood that image `i` matches text `j`.

**Sources**: [big_vision/models/proj/image_text/two_towers.py:59-86](), [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:471-476]()

## Model Variants and Checkpoints

The repository provides multiple families of vision-language models with varying capabilities:

| Model Family | Key Features | Checkpoint Access |
|--------------|--------------|-------------------|
| **SigLIP** | English-only, contrastive learning with sigmoid loss | `VANITY_NAMES` dictionary |
| **SigLIP 2** | Multilingual, captioning pretraining, NaFlex variants | `VANITY_NAMES` + README tables |
| **LiT** | Locked-image text tuning, BERT text encoder | Direct GCS paths |

**SigLIP/SigLIP2 Checkpoint Naming**

The `VANITY_NAMES` dictionary in `two_towers.py` maps friendly names to Google Cloud Storage paths:

```python
VANITY_NAMES = {
    "SigLIP B/16 224": "gs://big_vision/siglip/webli_en_b16_224_63724782.npz",
    "SigLIP So400m/14 384": "gs://big_vision/siglip/webli_en_so400m_384_58765454.npz",
    "SigLIP2 B/16 256": "gs://big_vision/siglip2/siglip2_b16_256.npz",
    "SigLIP2 So400m/16 256": "gs://big_vision/siglip2/siglip2_so400m16_256.npz",
    # ... additional variants
}
```

**Supported Resolutions and Variants**

| Encoder Size | Patch Sizes | Resolutions | Special Variants |
|--------------|-------------|-------------|------------------|
| B (Base, 86M) | 16, 32 | 224, 256, 384, 512 | NaFlex |
| L (Large, 303M) | 16 | 256, 384, 512 | - |
| So400m (400M) | 14, 16 | 224, 256, 384, 512 | NaFlex |
| g-opt (1B) | 16 | 256, 384 | - |

**NaFlex Variants** support native aspect ratio preservation and variable sequence lengths, requiring special preprocessing and a different ViT implementation (`proj.image_text.naflex_vit`).

**Sources**: [big_vision/models/proj/image_text/two_towers.py:141-176](), [big_vision/configs/proj/image_text/README_siglip2.md:15-35]()

## Checkpoint Loading System

```mermaid
graph TB
    subgraph "Load Function Entry"
        LoadFunc["two_towers.load(init_params,<br/>init_files, model_cfg)"]
        InitFiles["init_files:<br/>str or dict"]
        VanityCheck["Check VANITY_NAMES"]
    end
    
    subgraph "File Resolution"
        SingleFile["Single file path:<br/>Load img, txt, t, b<br/>from same checkpoint"]
        DictFiles["Dict with keys:<br/>img/image, txt/text,<br/>t/temperature, b/bias"]
    end
    
    subgraph "Image Tower Loading"
        ImgInit["init_files['img']"]
        ImgModel["importlib.import_module<br/>models.{image_model}"]
        ImgLoad["image_model.load(...)"]
        ImgParams["restored_params['img']"]
    end
    
    subgraph "Text Tower Loading"
        TxtInit["init_files['txt']"]
        TxtModel["importlib.import_module<br/>models.{text_model}"]
        TxtLoad["text_model.load(...)"]
        TxtParams["restored_params['txt']"]
    end
    
    subgraph "Parameter Loading"
        TLoad["utils.load_params(t_init)"]
        BLoad["utils.load_params(b_init)"]
        TParams["restored_params['t']"]
        BParams["restored_params['b']"]
    end
    
    subgraph "Validation"
        AssertEmpty["assert not init_files<br/>(detect typos)"]
        Restored["restored_params"]
    end
    
    LoadFunc --> InitFiles
    InitFiles --> VanityCheck
    VanityCheck --> SingleFile
    VanityCheck --> DictFiles
    
    SingleFile --> ImgInit
    DictFiles --> ImgInit
    SingleFile --> TxtInit
    DictFiles --> TxtInit
    
    ImgInit --> ImgModel
    ImgModel --> ImgLoad
    ImgLoad --> ImgParams
    
    TxtInit --> TxtModel
    TxtModel --> TxtLoad
    TxtLoad --> TxtParams
    
    SingleFile --> TLoad
    DictFiles --> TLoad
    TLoad --> TParams
    
    SingleFile --> BLoad
    DictFiles --> BLoad
    BLoad --> BParams
    
    ImgParams --> AssertEmpty
    TxtParams --> AssertEmpty
    TParams --> AssertEmpty
    BParams --> AssertEmpty
    AssertEmpty --> Restored
```

**Loading Mechanisms**

The `two_towers.load()` function supports flexible checkpoint initialization:

**1. Vanity Name Loading**
```python
# Uses friendly name from VANITY_NAMES dictionary
params = model_mod.load(None, "SigLIP2 So400m/16 256", model_cfg)
```

**2. Single File Loading**
```python
# Loads all components from one checkpoint
params = model_mod.load(None, "/tmp/siglip2_b16_256.npz", model_cfg)
# Expands to: {"img": "file:img", "txt": "file:txt", "t": "file:t", "b": "file:b"}
```

**3. Selective Loading**
```python
# Load specific components from different sources
init_files = {
    "img": "gs://path/to/vit_checkpoint.npz",
    "txt": "gs://path/to/text_checkpoint.npz:txt",
    "t": "gs://path/to/temperature.npz",
}
```

**Key Loading Parameters**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `init_params` | `dict` | Initial parameters for shape validation (optional) |
| `init_files` | `str` or `dict` | Checkpoint path(s) to load |
| `model_cfg` | `ConfigDict` | Model configuration with `image_model` and `text_model` keys |
| `img_load_kw` | `dict` | Additional kwargs for image encoder's `load()` function |
| `txt_load_kw` | `dict` | Additional kwargs for text encoder's `load()` function |

The function delegates to each tower's specific `load()` implementation, enabling complex scenarios like loading a ViT trained for classification and repurposing it for contrastive learning.

**Sources**: [big_vision/models/proj/image_text/two_towers.py:93-137]()

## Text Preprocessing and Tokenization

Vision-language models require consistent text tokenization. SigLIP2 uses the Gemma tokenizer with specific settings:

**Tokenization Pipeline**
```python
# From SigLIP2_demo.ipynb
pp_txt = pp_builder.get_preprocess_fn(
    'lower(key="text")|tok(length=64, model="gemma", bos="no", eos="sticky", key="text")'
)
```

**Tokenization Parameters**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model` | `"gemma"` | Use Gemma SentencePiece tokenizer |
| `vocab_size` | `256_000` | Base vocabulary size |
| `length` | `64` (typical) | Fixed sequence length with padding |
| `bos` | `"no"` | Do not add beginning-of-sequence token |
| `eos` | `"sticky"` | Ensure EOS token at sequence end |

**Lowercase Normalization**

SigLIP2 models work best with lowercase text inputs:
```python
# Preprocessing includes lowercase operation
'lower(key="text")|tok(...)'
```

This enables better multilingual understanding and consistency with training data.

**Pooling Strategies**

The text encoder's `pool_type` parameter determines how sequence embeddings are aggregated:

- `"last"`: Use the final token (EOS) representation - assumes "sticky" EOS tokenization
- `"first"`: Use the first token (BOS) representation
- `"mean"`: Average all token embeddings
- `"max"`: Max-pool across sequence dimension  
- `"map"`: Multi-head attention pooling (similar to image MAP pooling)

The `"last"` strategy is most common, assuming the EOS token aggregates sequence information.

**Sources**: [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:437-447](), [big_vision/models/proj/image_text/text_transformer.py:82-95]()

## Usage Patterns

**Basic Inference**

```python
import big_vision.models.proj.image_text.two_towers as model_mod

# Create model
model = model_mod.Model(**model_cfg)

# Load checkpoint
params = model_mod.load(None, "SigLIP2 B/16 256", model_cfg)

# Embed images and text
zimg, ztxt, out = model.apply({'params': params}, images, texts)

# Compute similarities
t, b = out['t'].item(), out['b'].item()
logits = zimg @ ztxt.T * t + b
probs = jax.nn.sigmoid(logits)
```

**Separate Tower Inference**

The model supports calling with only image or text inputs:

```python
# Image-only (e.g., for few-shot learning)
zimg, _, out_img = model.apply({'params': params}, images, None)

# Text-only (e.g., for cached text embeddings)
_, ztxt, out_txt = model.apply({'params': params}, None, texts)
```

This is useful for caching text embeddings when performing repeated image queries.

**Zero-Shot Classification**

```python
# Define class labels as text
class_texts = ["a dog", "a cat", "a bird"]
_, ztxt, out = model.apply({'params': params}, None, tokenized_texts)

# Embed image
zimg, _, _ = model.apply({'params': params}, image, None)

# Classify
logits = zimg @ ztxt.T * out['t'] + out['b']
predictions = jax.nn.softmax(logits, axis=-1)
```

**Image-Text Retrieval**

```python
# Embed corpus
image_embeds = []  # (N_images, embed_dim)
text_embeds = []   # (N_texts, embed_dim)

# Retrieve top-k images for query text
similarities = query_text_embed @ image_embeds.T * t + b
top_k_indices = jnp.argsort(similarities, axis=-1)[:, -k:]
```

**Sources**: [big_vision/models/proj/image_text/two_towers.py:39-90](), [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:383-447]()

## Configuration Examples

**SigLIP2 Standard Model**

```python
model_cfg = ml_collections.ConfigDict(dict(
    image_model='vit',
    image=dict(
        pool_type='map',
        scan=True,
        variant='So400m/16',
    ),
    text_model='proj.image_text.text_transformer',
    text=dict(
        scan=True,
        variant='So400m',
        vocab_size=256_000,
        pool_type='last',
    ),
    out_dim=[None, 1152],  # None uses encoder's natural dimension
    bias_init=-10,
))
```

**SigLIP2 NaFlex Model**

```python
model_cfg = ml_collections.ConfigDict(dict(
    image_model='proj.image_text.naflex_vit',  # Different ViT implementation
    image=dict(
        pool_type='map',
        nposemb=16,           # 4x4 grid of position embeddings
        posemb='learn_2d',    # 2D learnable position embeddings
        variant='B',
    ),
    text_model='proj.image_text.text_transformer',
    text=dict(
        scan=True,
        variant='B',
        vocab_size=256_000,
    ),
    out_dim=[None, 768],
    bias_init=-10,
))
```

NaFlex models require special preprocessing that preserves native aspect ratios and uses sequence-based patch representations.

**Sources**: [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:267-291]()

## Performance Characteristics

**Typical Model Sizes**

| Variant | Parameters | Embed Dim | Typical Use Case |
|---------|-----------|-----------|------------------|
| B/16 | 86M | 768 | Fast inference, mobile deployment |
| L/16 | 303M | 1024 | Balanced accuracy/speed |
| So400m | 400M | 1152 | High accuracy, reasonable speed |
| g-opt | 1B | 1536 | Maximum accuracy |

**Zero-Shot Performance** (SigLIP2 models)

| Model | ImageNet 0-shot | COCO I→T | COCO T→I |
|-------|-----------------|----------|----------|
| B/16 @ 256 | 79.1% | 53.2 | 69.7 |
| L/16 @ 384 | 83.1% | 55.3 | 71.4 |
| So400m/16 @ 384 | 84.1% | 56.0 | 71.2 |
| g-opt/16 @ 384 | 85.0% | 56.1 | 72.8 |

**Memory Considerations**

- Enabling `scan=True` reduces memory usage during training via JAX scan
- MAP pooling (`pool_type='map'`) adds ~2-5% overhead but improves accuracy
- NaFlex variants support variable sequence lengths, enabling dynamic batching

**Sources**: [big_vision/configs/proj/image_text/README_siglip2.md:15-35]()

---

# Page: Two-Tower Architecture

# Two-Tower Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/models/proj/image_text/text_transformer.py](big_vision/models/proj/image_text/text_transformer.py)
- [big_vision/models/proj/image_text/two_towers.py](big_vision/models/proj/image_text/two_towers.py)

</details>



## Purpose and Overview

The Two-Tower Architecture is a foundational design pattern used in vision-language models within the big_vision repository. It consists of two separate encoder networks (towers) - one for processing images and another for processing text - that work in parallel to map different modalities into a shared embedding space. This architecture is the backbone for models like SigLIP and SigLIP2 that perform contrastive learning between image and text pairs.

This document focuses specifically on the design and implementation of the two-tower approach. For details about specific models using this architecture, see [SigLIP and SigLIP2](#3.2) and [PaliGemma](#3.3).

Sources: [big_vision/models/proj/image_text/two_towers.py:15-27]()

## Architectural Design

### Two-Tower Architecture Overview

```mermaid
flowchart TD
    subgraph "Two-Tower Model"
        direction TB
        subgraph "Image Tower"
            direction TB
            image["Image Input"] --> img_encoder["Image Encoder (ViT)"]
            img_encoder --> img_embed["Image Embedding"]
            img_embed --> img_norm["Normalized Image Embedding"]
        end
        
        subgraph "Text Tower"
            direction TB
            text["Text Input"] --> txt_encoder["Text Encoder (Transformer)"]
            txt_encoder --> txt_embed["Text Embedding"]
            txt_embed --> txt_norm["Normalized Text Embedding"]
        end
        
        params["Temperature (t)\nOptional Bias (b)"]
        
        img_norm --> out_img["Image Output Vector"]
        txt_norm --> out_txt["Text Output Vector"]
        
        out_img & out_txt --> cont_loss["Contrastive Training\n(not part of the model)"]
        params --> cont_loss
    end
```

The Two-Tower Architecture separates the processing of images and text into two independent pathways that project each modality into a common embedding space. This approach allows each tower to specialize in its respective modality while enabling cross-modal learning through a shared objective.

Sources: [big_vision/models/proj/image_text/two_towers.py:28-39](), [big_vision/models/proj/image_text/two_towers.py:40-90]()

### Component Implementation

```mermaid
classDiagram
    class Model {
        +image: ConfigDict
        +text: ConfigDict
        +text_model: str
        +image_model: str
        +out_dim: Union[int, Tuple[int, int]]
        +temperature_init: float
        +bias_init: Optional[float]
        +__call__(image, text, **kw)
    }
    
    class ImageModel {
        +__call__(image, **kw)
    }
    
    class TextModel {
        +__call__(text, **kw)
    }
    
    Model --> ImageModel : imports and uses
    Model --> TextModel : imports and uses
    
    note for Model "Main Two-Tower implementation\n[two_towers.py:28-90]()"
    note for ImageModel "Usually Vision Transformer\nDynamically imported"
    note for TextModel "Text Transformer\nDynamically imported"
```

The Two-Tower model is implemented as a Flax Module that dynamically imports and initializes the image and text encoder models based on configuration. It processes inputs separately through each tower and returns normalized embeddings along with additional outputs.

Sources: [big_vision/models/proj/image_text/two_towers.py:28-90]()

## Implementation Details

### Model Class

The `Model` class in [big_vision/models/proj/image_text/two_towers.py:28-90]() is implemented as a Flax `nn.Module` that coordinates the two-tower architecture:

**Dynamic Model Loading**: The class uses `importlib.import_module()` to dynamically load image and text encoder implementations at runtime based on the `image_model` and `text_model` configuration parameters. This allows swapping between different encoder architectures (e.g., ViT, BiT, custom transformers) without modifying the two-tower wrapper.

**Configuration Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image` | `Optional[ConfigDict]` | `None` | Configuration dictionary passed to image tower model |
| `text` | `Optional[ConfigDict]` | `None` | Configuration dictionary passed to text tower model |
| `text_model` | `str` | `"proj.image_text.text_transformer"` | Module path for text encoder (imported as `big_vision.models.{text_model}`) |
| `image_model` | `str` | `"vit"` | Module path for image encoder (imported as `big_vision.models.{image_model}`) |
| `out_dim` | `Union[int, Tuple[int, int]]` | `128` | Output embedding dimension(s); single int uses same for both towers |
| `temperature_init` | `float` | `1.0` | Initial value for temperature parameter (stored as log, output as exp) |
| `bias_init` | `Optional[float]` | `None` | If not None, adds learnable bias parameter initialized to this value |

Sources: [big_vision/models/proj/image_text/two_towers.py:28-37]()
</thinking>

### Forward Pass Logic

The model's `__call__` method handles the following operations:

1. Processes image inputs through the image tower (if present)
2. Processes text inputs through the text tower (if present)
3. Normalizes the output embeddings from both towers
4. Manages the temperature parameter (and optional bias parameter)
5. Returns normalized embeddings and additional outputs

The model supports processing either modality independently or both together, making it flexible for different usage scenarios like few-shot evaluation.

Sources: [big_vision/models/proj/image_text/two_towers.py:38-90]()
</old_str>
<new_str>
### Forward Pass and Output Structure

The `__call__` method [big_vision/models/proj/image_text/two_towers.py:39-90]() supports flexible input configurations:

**Input Modes**:
- Both `image` and `text` provided: Full two-tower forward pass
- Only `image`: Image tower only (useful for few-shot evaluation)
- Only `text`: Text tower only (useful for text-only tasks)

**Processing Pipeline**:
1. **Tower Instantiation**: Each tower's model is dynamically imported and instantiated with `num_classes=out_dim` and the respective configuration dictionary
2. **Embedding Computation**: Each tower produces raw embeddings `(B, C)` where B is batch size and C is `out_dim`
3. **Normalization**: Embeddings are L2-normalized: `ztxt = ztxt / (norm + 1e-8)` and `zimg = zimg / (norm + 1e-8)`
4. **Parameter Management**: Temperature parameter `t` is stored as log-space but output as `exp(t)`; optional bias `b` is stored directly

**Return Values**:
```python
return zimg, ztxt, out
```

Where `out` is a dictionary containing:
- `"img/normalized"`: Normalized image embeddings `(B, C)`
- `"txt/normalized"`: Normalized text embeddings `(B, C)`
- `"img/norm"`: L2 norms of raw image embeddings `(B, 1)`
- `"txt/norm"`: L2 norms of raw text embeddings `(B, 1)`
- `"t"`: Exponentiated temperature parameter `exp(t)`
- `"t/parameter"`: Raw (log-space) temperature parameter
- `"b"`: Bias parameter (if `bias_init` is not None)
- `"img/{key}"`: Additional outputs from image tower
- `"txt/{key}"`: Additional outputs from text tower

Sources: [big_vision/models/proj/image_text/two_towers.py:39-90]()

### Forward Pass Logic

The model's `__call__` method handles the following operations:

1. Processes image inputs through the image tower (if present)
2. Processes text inputs through the text tower (if present)
3. Normalizes the output embeddings from both towers
4. Manages the temperature parameter (and optional bias parameter)
5. Returns normalized embeddings and additional outputs

The model supports processing either modality independently or both together, making it flexible for different usage scenarios like few-shot evaluation.

Sources: [big_vision/models/proj/image_text/two_towers.py:38-90]()

## Image Tower

The image tower processes image inputs into fixed-dimensional embeddings. The default implementation uses Vision Transformer (ViT), but the architecture is pluggable.

**Image Tower Instantiation and Processing**

```mermaid
flowchart TD
    cfg["image_model='vit'<br/>image={...config...}"] --> import["importlib.import_module<br/>big_vision.models.vit"]
    import --> init["Model(num_classes=out_dim[0],<br/>**config.image,<br/>name='img')"]
    
    input["image: (B, H, W, 3)"] --> init
    init --> forward["zimg, out_img = image_model(image, **kw)"]
    
    forward --> raw["zimg: (B, out_dim[0])"]
    raw --> norm_calc["norm = ||zimg||_2"]
    norm_calc --> normalized["zimg = zimg / (norm + 1e-8)"]
    
    normalized --> output["Returns:<br/>zimg (normalized)<br/>out['img/norm']<br/>out['img/normalized']<br/>out['img/{tower_outputs}']"]
```

**Implementation Details**:
- **Module Loading** [big_vision/models/proj/image_text/two_towers.py:64-66](): Uses `importlib.import_module(f"big_vision.models.{self.image_model}")` to dynamically load the encoder
- **Default Encoder**: `"vit"` (Vision Transformer) from `big_vision/models/vit.py`
- **Common Alternatives**: `"bit_paper"` (ResNet-based), `"proj.image_text.naflex_vit"` (variable aspect ratio ViT)
- **Output Dimension**: First element of `out_dim` tuple, or the single value if `out_dim` is an integer
- **Name Scoping**: Image tower parameters are scoped under `"img"` for checkpoint compatibility

Sources: [big_vision/models/proj/image_text/two_towers.py:63-74]()

## Text Tower

The text tower processes tokenized text sequences into fixed-dimensional embeddings. The default implementation is a CLIP-style transformer encoder.

**Text Tower Instantiation and Processing**

```mermaid
flowchart TD
    cfg["text_model='proj.image_text.text_transformer'<br/>text={...config...}"] --> import["importlib.import_module<br/>big_vision.models.proj.image_text.text_transformer"]
    import --> init["Model(num_classes=out_dim[1],<br/>**config.text,<br/>name='txt')"]
    
    input["text: (B, seq_len)<br/>tokenized integers"] --> init
    init --> forward["ztxt, out_txt = text_model(text, **kw)"]
    
    forward --> raw["ztxt: (B, out_dim[1])"]
    raw --> norm_calc["norm = ||ztxt||_2"]
    norm_calc --> normalized["ztxt = ztxt / (norm + 1e-8)"]
    
    normalized --> output["Returns:<br/>ztxt (normalized)<br/>out['txt/norm']<br/>out['txt/normalized']<br/>out['txt/{tower_outputs}']"]
```

**Text Transformer Architecture** [big_vision/models/proj/image_text/text_transformer.py:29-99]():

The default text encoder is similar to CLIP's text transformer with key components:

| Component | Implementation | Configuration |
|-----------|---------------|---------------|
| **Token Embedding** | `nn.Embed(vocab_size, width)` | Default vocab: 32,000 |
| **Position Embedding** | Learned, added to token embeddings | Shape: `(1, seq_len, width)` |
| **Transformer Encoder** | Shares architecture with ViT encoder | Configurable depth, mlp_dim, num_heads |
| **Pooling Strategy** | `pool_type` parameter | Options: "last", "first", "mean", "max", "map" |
| **Output Projection** | `nn.Dense(num_classes, name="head")` | num_classes = out_dim |

**Pooling Strategies**:
- `"last"`: Uses final token (assumes sticky EOS tokenization)
- `"first"`: Uses first token (BOS-style)
- `"mean"` or `"gap"`: Average over sequence dimension
- `"max"` or `"gmp"`: Max over sequence dimension
- `"map"`: Multi-head attention pooling via `MAPHead`

**Name Scoping**: Text tower parameters are scoped under `"txt"` for checkpoint compatibility.

Sources: [big_vision/models/proj/image_text/two_towers.py:50-62](), [big_vision/models/proj/image_text/text_transformer.py:29-99]()

## Embedding Normalization and Temperature

The two-tower model applies L2 normalization to constrain embeddings to the unit hypersphere and includes learnable parameters for scaling similarity scores.

**Normalization and Parameter Management**

```mermaid
flowchart TB
    subgraph towers["Tower Outputs"]
        img_raw["zimg_raw: (B, C)"]
        txt_raw["ztxt_raw: (B, C)"]
    end
    
    subgraph normalization["L2 Normalization"]
        img_raw --> img_norm_calc["img_norm = ||zimg||_2<br/>(B, 1)"]
        img_norm_calc --> img_normalized["zimg = zimg / (img_norm + 1e-8)"]
        
        txt_raw --> txt_norm_calc["txt_norm = ||ztxt||_2<br/>(B, 1)"]
        txt_norm_calc --> txt_normalized["ztxt = ztxt / (txt_norm + 1e-8)"]
    end
    
    subgraph params["Learnable Parameters"]
        t_param["t (log-space)<br/>initialized: log(temperature_init)"]
        t_param --> t_exp["out['t'] = exp(t)"]
        
        b_param["b (optional)<br/>initialized: bias_init"]
    end
    
    img_normalized --> usage["Downstream Usage:<br/>similarity = zimg @ ztxt.T<br/>scaled_sim = similarity * out['t']<br/>(+ out['b'] if present)"]
    txt_normalized --> usage
    t_exp --> usage
    b_param -.-> usage
```

**Implementation Details** [big_vision/models/proj/image_text/two_towers.py:58-86]():

**Temperature Parameter**:
- Stored in **log-space** as parameter `"t"` for numerical stability
- Initialized: `t_param = log(temperature_init)` (default: log(1.0) = 0.0)
- Output: `out["t"] = exp(t_param)` for use in similarity scaling
- Both raw (`out["t/parameter"]`) and exponentiated (`out["t"]`) values are returned

**Bias Parameter**:
- Only created if `bias_init` is not `None`
- Initialized: `b = bias_init * ones((1,), float32)`
- Directly stored as `out["b"]` (no transformation)

**Normalization**:
```python
# Image normalization (lines 73-74)
out["img/norm"] = jnp.linalg.norm(zimg, axis=1, keepdims=True)
out["img/normalized"] = zimg = zimg / (out["img/norm"] + 1e-8)

# Text normalization (lines 60-61)
out["txt/norm"] = jnp.linalg.norm(ztxt, axis=1, keepdims=True)
out["txt/normalized"] = ztxt = ztxt / (out["txt/norm"] + 1e-8)
```

The epsilon (`1e-8`) prevents division by zero for pathological inputs.

Sources: [big_vision/models/proj/image_text/two_towers.py:60-61](), [big_vision/models/proj/image_text/two_towers.py:73-86]()

## Loading Pre-trained Models

The `load` function [big_vision/models/proj/image_text/two_towers.py:93-137]() provides flexible checkpoint loading for two-tower models with support for both unified and separate checkpoint files.

**Load Function Signature**

```python
def load(init_params, init_files, model_cfg, img_load_kw={}, txt_load_kw={}):
```

**Loading Strategies**:

1. **Vanity Name** (string): Maps friendly names to GCS paths
   ```python
   init_files = "SigLIP B/16 224"  # Resolved via VANITY_NAMES dict
   ```

2. **Single Checkpoint File** (string): Loads all components from one file
   ```python
   init_files = "gs://bucket/checkpoint.npz"
   # Automatically splits into: {"img": "...npz:img", "txt": "...npz:txt", "t": "...npz:t"}
   ```

3. **Component Dictionary**: Loads each component separately
   ```python
   init_files = {
       "img": "gs://bucket/image_encoder.npz",
       "txt": "gs://bucket/text_encoder.npz",
       "t": "gs://bucket/temperature.npz"
   }
   ```

**Checkpoint Component Keys**:

| Key | Aliases | Component | Loaded Via |
|-----|---------|-----------|------------|
| `"img"` | `"image"` | Image tower parameters | Tower-specific `load()` function |
| `"txt"` | `"text"` | Text tower parameters | Tower-specific `load()` function |
| `"t"` | `"temperature"` | Temperature parameter | `utils.load_params()` |
| `"b"` | `"bias"` | Bias parameter (optional) | `utils.load_params()` |

**Processing Flow**:

```mermaid
flowchart TD
    input["init_files"] --> check_vanity{"Is string?"}
    check_vanity -->|Yes| resolve["Resolve VANITY_NAMES<br/>if key exists"]
    resolve --> check_single{"Still string?"}
    check_single -->|Yes| split["Split into dict:<br/>{img: path:img,<br/>txt: path:txt,<br/>t: path:t,<br/>b: path:b}"]
    check_vanity -->|No| check_single
    
    check_single -->|No| dict_input["Dictionary input"]
    split --> dict_input
    
    dict_input --> load_img["Load 'img' via<br/>image_model.load()"]
    dict_input --> load_txt["Load 'txt' via<br/>text_model.load()"]
    dict_input --> load_t["Load 't' via<br/>utils.load_params()"]
    dict_input --> load_b["Load 'b' via<br/>utils.load_params()<br/>(if present)"]
    
    load_img --> merge["Merge into<br/>restored_params"]
    load_txt --> merge
    load_t --> merge
    load_b --> merge
    
    merge --> validate["Assert no unused keys"]
    validate --> return["Return restored_params"]
```

**VANITY_NAMES Examples** [big_vision/models/proj/image_text/two_towers.py:140-176]():

Selected canonical checkpoints:

| Name | Path | Description |
|------|------|-------------|
| `"SigLIP B/16 224"` | `gs://big_vision/siglip/webli_en_b16_224_63724782.npz` | SigLIP Base, 16x16 patches, 224px |
| `"SigLIP So400m/14 384"` | `gs://big_vision/siglip/webli_en_so400m_384_58765454.npz` | SigLIP 400M, 14x14 patches, 384px |
| `"SigLIP2 B/16 256"` | `gs://big_vision/siglip2/siglip2_b16_256.npz` | SigLIP2 Base, multilingual |
| `"SigLIP2 So400m/16 NaFlex"` | `gs://big_vision/siglip2/siglip2_so400m16_naflex.npz` | SigLIP2 with variable aspect ratio |

**Tower-Specific Loading**:
- Image tower: Delegates to `importlib.import_module(f"big_vision.models.{model_cfg.image_model}").load()`
- Text tower: Delegates to `importlib.import_module(f"big_vision.models.{model_cfg.text_model}").load()`
- Each tower's `load()` function handles architecture-specific checkpoint compatibility (e.g., positional embedding resizing)

Sources: [big_vision/models/proj/image_text/two_towers.py:93-137](), [big_vision/models/proj/image_text/two_towers.py:140-176]()

## Usage in Vision-Language Models

The Two-Tower Architecture serves as the foundation for several vision-language models in the big_vision repository:

```mermaid
flowchart TD
    two_tower["Two-Tower Architecture"] --> siglip["SigLIP Models"]
    two_tower --> siglip2["SigLIP2 Models"]
    two_tower --> lit["LiT Models"]
    
    siglip --> paligemma["PaliGemma\n(uses SigLIP visual encoder)"]
    
    subgraph "Alternative Architectures"
        one_tower["One-Tower Architecture"] --> clippo["CLIPPO"]
    end
```

The Two-Tower Architecture specifically supports:

1. **Contrastive Learning**: By computing similarities between normalized image and text embeddings
2. **Zero-shot Classification**: Using the similarity between images and class names/descriptions
3. **Retrieval**: Finding the most similar images for a text query or vice versa
4. **Transfer Learning**: Using pre-trained towers as feature extractors or starting points for fine-tuning

Sources: [big_vision/models/proj/image_text/two_towers.py:140-176]()

---

# Page: SigLIP

# SigLIP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/proj/image_text/SigLIP_demo.ipynb](big_vision/configs/proj/image_text/SigLIP_demo.ipynb)
- [big_vision/models/proj/image_text/text_transformer.py](big_vision/models/proj/image_text/text_transformer.py)
- [big_vision/models/proj/image_text/two_towers.py](big_vision/models/proj/image_text/two_towers.py)

</details>



SigLIP is a contrastive image-text model that learns aligned representations for images and text using sigmoid loss instead of the traditional softmax loss used in CLIP. This page describes the original SigLIP model architecture, variants, and usage. For the enhanced SigLIP 2 with multilingual support and NaFlex variants, see [SigLIP2](#3.3).

## Architecture Overview

SigLIP is built on the two-tower architecture pattern (see [Two-Tower Architecture](#3.1)) with the following key characteristics:
- **Separate encoders**: Independent image and text transformers
- **Sigmoid loss**: Pairwise sigmoid loss instead of softmax-based contrastive loss
- **Learned parameters**: Temperature (`t`) and bias (`b`) for probability calibration
- **Normalized embeddings**: Both image and text outputs are L2-normalized

```mermaid
graph TB
    subgraph Input["Input Data"]
        ImageInput["Image<br/>(H, W, 3)"]
        TextInput["Text Tokens<br/>(batch, seq_len)"]
    end
    
    subgraph TwoTowers["two_towers.Model"]
        ImageEncoder["Image Encoder<br/>vit.Model<br/>pool_type='map'"]
        TextEncoder["Text Encoder<br/>text_transformer.Model"]
        
        ImageNorm["L2 Normalization<br/>img/normalized"]
        TextNorm["L2 Normalization<br/>txt/normalized"]
        
        Temperature["Temperature Parameter<br/>t (learned)"]
        Bias["Bias Parameter<br/>b (learned)"]
    end
    
    subgraph Output["Output"]
        ZImg["Image Embeddings<br/>zimg (batch, out_dim)"]
        ZTxt["Text Embeddings<br/>ztxt (batch, out_dim)"]
        Params["Parameters<br/>t: temperature<br/>b: bias"]
    end
    
    ImageInput --> ImageEncoder
    TextInput --> TextEncoder
    
    ImageEncoder --> ImageNorm
    TextEncoder --> TextNorm
    
    ImageNorm --> ZImg
    TextNorm --> ZTxt
    
    Temperature --> Params
    Bias --> Params
```

**Diagram: SigLIP Two-Tower Architecture**

Sources: [big_vision/models/proj/image_text/two_towers.py:28-91]()

## Model Implementation

The core model is implemented in `two_towers.Model` class with the following signature:

```python
class Model(nn.Module):
  image: Optional[ConfigDict] = None
  text: Optional[ConfigDict] = None
  text_model: str = "proj.image_text.text_transformer"
  image_model: str = "vit"
  out_dim: Union[int, Tuple[int, int]] = 128
  temperature_init: float = 1.0
  bias_init: Optional[float] = None
```

### Forward Pass

The `__call__` method processes images and text independently:

1. **Text Processing** (if `text` is provided):
   - Instantiates text encoder: `text_transformer.Model`
   - Computes text embeddings
   - L2 normalizes: `ztxt = ztxt / (norm + 1e-8)`

2. **Image Processing** (if `image` is provided):
   - Instantiates image encoder: `vit.Model`
   - Computes image embeddings
   - L2 normalizes: `zimg = zimg / (norm + 1e-8)`

3. **Learned Parameters**:
   - Temperature: `t = exp(t_param)` where `t_param` is initialized to `log(temperature_init)`
   - Bias: `b` initialized to `bias_init` (typically -10.0)

The model returns `(zimg, ztxt, out)` where `out` is a dictionary containing intermediate activations and parameters.

Sources: [big_vision/models/proj/image_text/two_towers.py:38-90]()

## Sigmoid Loss and Probability Computation

Unlike CLIP which uses softmax-based contrastive loss, SigLIP uses **pairwise sigmoid loss**. During inference, probabilities are computed as:

```
logits = zimg @ ztxt.T * t + b
probs = sigmoid(logits)
```

Where:
- `zimg @ ztxt.T` produces a similarity matrix (batch_img, batch_txt)
- `t` scales the logits (learned temperature)
- `b` applies a bias offset (learned bias)
- `sigmoid` converts to probabilities: `1 / (1 + exp(-logits))`

This formulation allows independent predictions for each image-text pair rather than treating them as mutually exclusive classes.

Sources: [big_vision/configs/proj/image_text/SigLIP_demo.ipynb:354-378]()

## Model Variants and Checkpoints

SigLIP provides multiple pretrained variants with different architectures and resolutions. All variants are trained on the WebLI English dataset.

| Variant | Resolution | Text Variant | Embed Dim | Seq Len | Vocab Size | Checkpoint Name |
|---------|-----------|--------------|-----------|---------|------------|-----------------|
| B/16 | 224 | B | 768 | 64 | 32,000 | `SigLIP B/16 224` |
| B/16 | 256 | B | 768 | 64 | 32,000 | `SigLIP B/16 256` |
| B/16 | 384 | B | 768 | 64 | 32,000 | `SigLIP B/16 384` |
| B/16 | 512 | B | 768 | 64 | 32,000 | `SigLIP B/16 512` |
| L/16 | 256 | L | 1024 | 64 | 32,000 | `SigLIP L/16 256` |
| L/16 | 384 | L | 1024 | 64 | 32,000 | `SigLIP L/16 384` |
| So400m/14 | 224 | So400m | 1152 | 16 | 32,000 | `SigLIP So400m/14 224` |
| So400m/14 | 384 | So400m | 1152 | 64 | 32,000 | `SigLIP So400m/14 384` |
| B/16-i18n | 256 | B | 768 | 64 | 250,000 | `SigLIP B/16-i18n 256` |

### VANITY_NAMES Mapping

Friendly checkpoint names are mapped to Google Cloud Storage paths in `VANITY_NAMES`:

```python
VANITY_NAMES = {
    "SigLIP B/16 224": "gs://big_vision/siglip/webli_en_b16_224_63724782.npz",
    "SigLIP L/16 384": "gs://big_vision/siglip/webli_en_l16_384_63634585.npz",
    "SigLIP So400m/14 384": "gs://big_vision/siglip/webli_en_so400m_384_58765454.npz",
    # ... more variants
}
```

The i18n variants use a larger vocabulary (250k tokens) for multilingual support.

Sources: [big_vision/models/proj/image_text/two_towers.py:140-176](), [big_vision/configs/proj/image_text/SigLIP_demo.ipynb:159-170]()

## Checkpoint Loading

```mermaid
graph LR
    InitFiles["init_files<br/>(str or dict)"]
    VanityCheck["VANITY_NAMES<br/>lookup"]
    
    subgraph LoadProcess["load() function"]
        ParseFiles["Parse checkpoint paths<br/>Support single file or dict"]
        LoadImg["Load image encoder<br/>vit.load()"]
        LoadTxt["Load text encoder<br/>text_transformer.load()"]
        LoadT["Load temperature<br/>utils.load_params()"]
        LoadB["Load bias<br/>utils.load_params()"]
    end
    
    RestoredParams["Restored Parameters<br/>{img, txt, t, b}"]
    
    InitFiles --> VanityCheck
    VanityCheck --> ParseFiles
    ParseFiles --> LoadImg
    ParseFiles --> LoadTxt
    ParseFiles --> LoadT
    ParseFiles --> LoadB
    
    LoadImg --> RestoredParams
    LoadTxt --> RestoredParams
    LoadT --> RestoredParams
    LoadB --> RestoredParams
```

**Diagram: SigLIP Checkpoint Loading Flow**

The `load` function supports multiple formats:

1. **Single string (vanity name or path)**:
   ```python
   init_files = "SigLIP L/16 384"  # Looks up in VANITY_NAMES
   # or
   init_files = "gs://path/to/checkpoint.npz"
   ```

2. **Single string with bias**:
   - Automatically extracts `img`, `txt`, `t`, and `b` from single checkpoint

3. **Dictionary format**:
   ```python
   init_files = {
       "img": "path/to/image_encoder.npz",
       "txt": "path/to/text_encoder.npz", 
       "t": "path/to/temperature.npz",
       "b": "path/to/bias.npz"
   }
   ```

Each encoder delegates to its respective `load` function for parameter restoration and compatibility handling.

Sources: [big_vision/models/proj/image_text/two_towers.py:93-137]()

## Text Encoder Architecture

The text encoder (`text_transformer.Model`) is a transformer similar to CLIP's text encoder:

### Key Components

```mermaid
graph TB
    TextTokens["Text Tokens<br/>(batch, seq_len)"]
    Embed["nn.Embed<br/>vocab_size → width"]
    PosEmbed["Positional Embedding<br/>learned, shape (1, seq_len, width)"]
    
    subgraph Encoder["vit.Encoder"]
        Blocks["Transformer Blocks<br/>depth layers"]
    end
    
    subgraph Pooling["Pooling Strategy"]
        Last["'last': x[:, -1, :]<br/>(EOS token)"]
        First["'first': x[:, 0, :]"]
        Mean["'mean'/'gap': x.mean(axis=1)"]
        Max["'max'/'gmp': x.max(axis=1)"]
        MAP["'map': MAPHead"]
    end
    
    PreLogits["pre_logits<br/>(batch, width)"]
    Head["Dense Head<br/>width → num_classes"]
    
    TextTokens --> Embed
    Embed --> PosEmbed
    PosEmbed --> Encoder
    Encoder --> Pooling
    Pooling --> PreLogits
    PreLogits --> Head
```

**Diagram: Text Encoder Architecture**

### Configuration

```python
class _Model(nn.Module):
  num_classes: int
  width: int = 512
  depth: int = 12
  mlp_dim: int = 2048
  num_heads: int = 8
  dropout: float = 0.0
  vocab_size: int = 32_000
  pool_type: str = "last"  # For SigLIP: uses EOS token
```

### Pooling Strategies

- **`"last"`**: Uses final token (EOS) - standard for SigLIP with "sticky" EOS tokenization
- **`"first"`**: Uses first token (like BERT's [CLS])
- **`"mean"`/`"gap"`**: Global average pooling over sequence
- **`"max"`/`"gmp"`**: Global max pooling
- **`"map"`**: Multi-head attention pooling

Sources: [big_vision/models/proj/image_text/text_transformer.py:29-99]()

## Preprocessing Pipeline

SigLIP uses specific preprocessing for images and text:

### Image Preprocessing

```python
pp_img = pp_builder.get_preprocess_fn(f'resize({RES})|value_range(-1, 1)')
```

Operations:
1. **Resize**: To target resolution (224, 256, 384, or 512)
2. **Value range**: Normalize to [-1, 1] range

### Text Preprocessing

```python
pp_txt = pp_builder.get_preprocess_fn(
    f'tokenize(max_len={SEQLEN}, model="{TOKENIZER}", eos="sticky", '
    f'pad_value=1, inkey="text")'
)
```

Tokenizer models:
- `"c4_en"`: For 32k vocabulary (English models)
- `"mc4"`: For 250k vocabulary (i18n models)

The `eos="sticky"` parameter ensures the EOS token is always at the end, which is critical for the "last" pooling strategy.

Sources: [big_vision/configs/proj/image_text/SigLIP_demo.ipynb:256-257](), [big_vision/configs/proj/image_text/SigLIP_demo.ipynb:327-328]()

## Usage Example

### Model Initialization

```python
import big_vision.models.proj.image_text.two_towers as model_mod
import ml_collections

# Configure model
model_cfg = ml_collections.ConfigDict()
model_cfg.image_model = 'vit'
model_cfg.text_model = 'proj.image_text.text_transformer'
model_cfg.image = dict(variant='L/16', pool_type='map')
model_cfg.text = dict(variant='L', vocab_size=32_000)
model_cfg.out_dim = (None, 1024)  # (image_out_dim, text_out_dim)
model_cfg.bias_init = -10.0
model_cfg.temperature_init = 10.0

# Create model
model = model_mod.Model(**model_cfg)

# Load checkpoint
params = model_mod.load(None, 'SigLIP L/16 384', model_cfg)
```

### Inference

```python
# Compute image embeddings
zimg, _, out = model.apply({'params': params}, images, None)

# Compute text embeddings
_, ztxt, out = model.apply({'params': params}, None, text_tokens)

# Calculate probabilities
t = out['t'].item()  # Learned temperature
b = out['b'].item()  # Learned bias
probs = jax.nn.sigmoid(zimg @ ztxt.T * t + b)
```

The probability matrix `probs[i, j]` represents the probability that image `i` matches text `j`.

Sources: [big_vision/configs/proj/image_text/SigLIP_demo.ipynb:178-195](), [big_vision/configs/proj/image_text/SigLIP_demo.ipynb:256-260](), [big_vision/configs/proj/image_text/SigLIP_demo.ipynb:354-378]()

## Model Outputs

The forward pass returns `(zimg, ztxt, out)` where `out` is a dictionary containing:

| Key | Description | Shape |
|-----|-------------|-------|
| `"img/norm"` | L2 norm before normalization | (batch_img, 1) |
| `"img/normalized"` | Normalized image embeddings (same as `zimg`) | (batch_img, out_dim) |
| `"txt/norm"` | L2 norm before normalization | (batch_txt, 1) |
| `"txt/normalized"` | Normalized text embeddings (same as `ztxt`) | (batch_txt, out_dim) |
| `"t"` | Learned temperature (exponential of parameter) | (1,) |
| `"t/parameter"` | Raw temperature parameter (log space) | (1,) |
| `"b"` | Learned bias (if configured) | (1,) |

Additional encoder-specific outputs are prefixed with `"img/"` or `"txt/"` and include intermediate activations from the respective encoders.

Sources: [big_vision/models/proj/image_text/two_towers.py:44-86]()

## Typical Hyperparameters

Based on the demo notebook and checkpoint configurations:

### Common Settings

- **Temperature init**: 10.0 (results in learned values around 100-120)
- **Bias init**: -10.0 (results in learned values around -12 to -13)
- **Image pooling**: `"map"` (Multi-head attention pooling)
- **Text pooling**: Default (last token/EOS)
- **Sequence length**: 16 or 64 depending on variant
- **Embedding dimensions**: 768 (B), 1024 (L), 1152 (So400m)

### Training Details (Inference from Paper)

- **Loss**: Sigmoid pairwise loss
- **Dataset**: WebLI English (for base models)
- **Normalization**: L2 normalization of embeddings
- **Architecture**: ViT for images, Transformer for text

Sources: [big_vision/configs/proj/image_text/SigLIP_demo.ipynb:159-188]()

---

# Page: SigLIP2

# SigLIP2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/proj/image_text/README.md](big_vision/configs/proj/image_text/README.md)
- [big_vision/configs/proj/image_text/README_lit.md](big_vision/configs/proj/image_text/README_lit.md)
- [big_vision/configs/proj/image_text/README_siglip2.md](big_vision/configs/proj/image_text/README_siglip2.md)
- [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb](big_vision/configs/proj/image_text/SigLIP2_demo.ipynb)

</details>



## Purpose and Scope

This page documents **SigLIP 2**, the second generation of SigLIP (Sigmoid Loss for Language-Image Pre-training) models that provide multilingual vision-language encoders with improved semantic understanding, localization, and dense features. SigLIP2 extends the original SigLIP architecture with captioning-based pretraining, self-supervised losses, and support for variable aspect ratios.

For information about:
- The foundational two-tower architecture used by SigLIP2, see [Two-Tower Architecture](#3.1)
- The original SigLIP models, see [SigLIP](#3.2)
- Using SigLIP2 as a vision encoder in vision-language models, see [PaliGemma](#3.4)

Sources: [big_vision/configs/proj/image_text/README_siglip2.md:1-9]()

## Overview

SigLIP2 is a family of vision-language models that encode images and text into a shared embedding space. The models support zero-shot classification, image-text retrieval, and serve as feature extractors for downstream tasks including vision-language models like PaliGemma.

**Key improvements over SigLIP:**
- **Multilingual support**: Uses the Gemma tokenizer with 256k vocabulary instead of the original 32k vocabulary
- **Enhanced training recipe**: Incorporates captioning-based pretraining, self-distillation, and masked prediction
- **Variable resolution support**: NaFlex variants preserve native aspect ratios
- **Improved performance**: Better zero-shot classification, retrieval, localization, and dense prediction capabilities
- **Multiple scales**: Available at four sizes: ViT-B (86M), L (303M), So400m (400M), and g (1B)

The models are trained on a diverse multilingual data mixture with de-biasing techniques for improved fairness and multilingual understanding.

Sources: [big_vision/configs/proj/image_text/README_siglip2.md:7-9](), [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:20-40]()

## Architecture

SigLIP2 uses the foundational two-tower architecture where image and text inputs are processed by separate encoders that produce normalized embeddings. The architecture is implemented in `two_towers.Model` with specific configurations for SigLIP2.

```mermaid
graph TB
    Input["Input<br/>Images + Texts"]
    
    subgraph ImageTower["Image Tower"]
        ImgEnc["Image Encoder<br/>vit.py or naflex_vit.py"]
        ImgPool["MAP Pooling"]
        ImgProj["Optional Projection<br/>to out_dim"]
        ImgNorm["L2 Normalization"]
    end
    
    subgraph TextTower["Text Tower"]
        TextEnc["Text Encoder<br/>proj.image_text.text_transformer"]
        TextPool["Text Pooling<br/>last token"]
        TextProj["Optional Projection<br/>to out_dim"]
        TextNorm["L2 Normalization"]
    end
    
    subgraph Output["Learned Parameters"]
        Temp["Temperature t<br/>~110"]
        Bias["Bias b<br/>~-16"]
    end
    
    Input --> ImgEnc
    Input --> TextEnc
    
    ImgEnc --> ImgPool
    ImgPool --> ImgProj
    ImgProj --> ImgNorm
    ImgNorm --> ZImg["zimg<br/>Image embeddings"]
    
    TextEnc --> TextPool
    TextPool --> TextProj
    TextProj --> TextNorm
    TextNorm --> ZTxt["ztxt<br/>Text embeddings"]
    
    ZImg --> Similarity["Similarity<br/>sigmoid(zimg @ ztxt.T * t + b)"]
    ZTxt --> Similarity
    Temp --> Similarity
    Bias --> Similarity
```

**Architecture Components**

| Component | Configuration | Details |
|-----------|--------------|---------|
| **Image Model** | `vit` or `proj.image_text.naflex_vit` | Standard or NaFlex ViT variants |
| **Image Pooling** | `pool_type='map'` | Multi-head attention pooling |
| **Text Model** | `proj.image_text.text_transformer` | Transformer encoder |
| **Text Tokenizer** | Gemma tokenizer | 256k vocabulary, sequence length 64 |
| **Embedding Dimension** | Varies by variant | B: 768, L: 1024, So400m: 1152, g-opt: 1536 |
| **Temperature** | Learned | ~109.9 (model-specific) |
| **Bias** | Learned, init=-10 | ~-15.9 (model-specific) |

Sources: [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:266-298](), [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:459-477]()

### Image Encoder

The image encoder can be either a standard ViT or a NaFlex ViT for variable resolution support:

**Standard ViT Configuration:**
```python
image_model='vit'
image=dict(
    pool_type='map',
    scan=True,
    variant='B/16',  # or 'L/16', 'So400m/16', 'So400m/14', 'g-opt/16'
)
```

**NaFlex ViT Configuration:**
```python
image_model='proj.image_text.naflex_vit'
image=dict(
    pool_type='map',
    nposemb=16,
    posemb='learn_2d',
    variant='B'  # or 'So400m'
)
```

The NaFlex variant uses sequence-based patch representations to handle variable aspect ratios without distortion.

Sources: [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:266-290]()

### Text Encoder

The text encoder uses a transformer architecture with the Gemma tokenizer:

```python
text_model='proj.image_text.text_transformer'
text=dict(
    scan=True,
    variant='B',  # or 'L', 'So400m'
    vocab_size=256_000,
)
```

**Key text processing characteristics:**
- **Tokenizer**: Gemma tokenizer (256k base vocab + 1k location tokens + 128 segmentation tokens)
- **Sequence length**: 64 tokens
- **Text preprocessing**: Lowercase text before tokenization
- **EOS handling**: Sticky EOS (always appended)
- **BOS handling**: No BOS token
- **Pooling**: Last token pooling (default)

Sources: [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:274-281](), [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:436-437]()

## Model Variants and Checkpoints

### Standard Resolution Models

SigLIP2 provides models at multiple scales and resolutions. All models use square input images at fixed resolutions.

| Variant | Parameters | Patch Size | Resolution | ImageNet 0-shot | COCO T→I | COCO I→T | Checkpoint |
|---------|-----------|------------|------------|----------------|----------|----------|------------|
| **B/32** | 86M | 32 | 256 | 74.0% | 47.2 | 63.7 | `siglip2_b32_256.npz` |
| **B/16** | 86M | 16 | 224 | 78.2% | 52.1 | 68.9 | `siglip2_b16_224.npz` |
| **B/16** | 86M | 16 | 256 | 79.1% | 53.2 | 69.7 | `siglip2_b16_256.npz` |
| **B/16** | 86M | 16 | 384 | 80.6% | 54.6 | 71.4 | `siglip2_b16_384.npz` |
| **B/16** | 86M | 16 | 512 | 81.2% | 55.2 | 71.2 | `siglip2_b16_512.npz` |
| **L/16** | 303M | 16 | 256 | 82.5% | 54.7 | 71.5 | `siglip2_l16_256.npz` |
| **L/16** | 303M | 16 | 384 | 83.1% | 55.3 | 71.4 | `siglip2_l16_384.npz` |
| **L/16** | 303M | 16 | 512 | 83.5% | 55.2 | 72.1 | `siglip2_l16_512.npz` |
| **So400m/14** | 400M | 14 | 224 | 83.2% | 55.1 | 71.5 | `siglip2_so400m14_224.npz` |
| **So400m/14** | 400M | 14 | 384 | 84.1% | 55.8 | 71.7 | `siglip2_so400m14_384.npz` |
| **So400m/16** | 400M | 16 | 256 | 83.4% | 55.4 | 71.5 | `siglip2_so400m16_256.npz` |
| **So400m/16** | 400M | 16 | 384 | 84.1% | 56.0 | 71.2 | `siglip2_so400m16_384.npz` |
| **So400m/16** | 400M | 16 | 512 | 84.3% | 56.0 | 71.3 | `siglip2_so400m16_512.npz` |
| **g-opt/16** | 1B | 16 | 256 | 84.5% | 55.7 | 72.5 | `siglip2_g-opt16_256.npz` |
| **g-opt/16** | 1B | 16 | 384 | 85.0% | 56.1 | 72.8 | `siglip2_g-opt16_384.npz` |

All checkpoints are stored at: `gs://big_vision/siglip2/{CKPT}`

Sources: [big_vision/configs/proj/image_text/README_siglip2.md:15-33]()

### NaFlex Variable Resolution Models

NaFlex models support variable aspect ratios and resolutions by using sequence-based patch representations.

| Variant | Sequence Length | ImageNet 0-shot | COCO T→I | COCO I→T | Checkpoint |
|---------|----------------|----------------|----------|----------|------------|
| **B/16 NaFlex** | 256 patches | 78.5% | 51.1 | 67.3 | `siglip2_b16_naflex.npz` |
| **So400m/16 NaFlex** | 256 patches | 83.5% | 55.1 | 71.2 | `siglip2_so400m16_naflex.npz` |

NaFlex models require special preprocessing (see NaFlex section below) and use `naflex_vit.py` instead of the standard `vit.py`.

Sources: [big_vision/configs/proj/image_text/README_siglip2.md:32-35](), [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:283-290]()

## Key Features

### Multilingual Support

SigLIP2 models are trained on multilingual data and use the Gemma tokenizer with a 256k vocabulary, enabling strong performance across many languages.

```python
# Text preprocessing with lowercase and Gemma tokenizer
pp_txt = pp_builder.get_preprocess_fn(
    'lower(key="text")|'
    'tok(length=64, model="gemma", bos="no", eos="sticky", key="text")'
)
```

**Multilingual capabilities:**
- Supports diverse languages including English, Greek, Russian, Irish, Danish, Dutch, Chinese, Sundanese, Hindi, Romanian, Indonesian, Japanese, Swedish, Finnish, French, Hebrew, and Croatian
- Uses lowercase text normalization for better cross-lingual performance
- Extended vocabulary includes location tokens (+1k) and segmentation tokens (+128)

The demo notebook demonstrates multilingual understanding by matching English prompts with translations:

| English | Translation | Language |
|---------|------------|----------|
| "an apple" | "tufaha" | Swahili |
| "a picture of an apple" | "ένα μήλο" | Greek |
| "a cold drink on a hot day" | "en kold drink på en varm dag" | Danish |
| "a photo of the SigLIP authors" | "foto para penulis SigLIP" | Indonesian |

Sources: [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:408-447](), [big_vision/configs/proj/image_text/README_siglip2.md:9]()

### NaFlex: Variable Resolution and Aspect Ratio Support

NaFlex (Native Flexible) variants handle variable image resolutions and aspect ratios without distorting the input. Instead of resizing to square images, NaFlex models use sequence-based patch representations.

```mermaid
graph LR
    Input["Original Image<br/>Any aspect ratio"]
    
    subgraph StandardPreprocessing["Standard Preprocessing"]
        Resize1["Resize to square<br/>e.g., 256×256"]
        Distort1["May distort<br/>aspect ratio"]
    end
    
    subgraph NaFlexPreprocessing["NaFlex Preprocessing"]
        Patchify["Patchify into<br/>16×16 patches"]
        Sequence["Create patch sequence<br/>with position indices"]
        Pad["Pad to max length<br/>e.g., 256 patches"]
    end
    
    Input --> Resize1
    Input --> Patchify
    
    Resize1 --> Distort1
    Distort1 --> StandardViT["Standard ViT<br/>Fixed grid"]
    
    Patchify --> Sequence
    Sequence --> Pad
    Pad --> NaFlexViT["NaFlex ViT<br/>naflex_vit.py"]
```

**NaFlex preprocessing pipeline:**

```python
get_pp_naflex = lambda n_patches, patch_size: pp_builder.get_preprocess_fn('|'.join((
    'value_range(-1, 1)',
    f'resize_to_sequence({patch_size}, {n_patches}, outkey="image")',
    f'patchify({patch_size}, key="image")',
    'flatten(["image"])',
    f'pad_to_shape(key="image/patches", shape=({n_patches}, None))',
    f'pad_to_shape(key="image/type", shape=({n_patches},))',
    f'pad_to_shape(key="image/yidx", shape=({n_patches},))',
    f'pad_to_shape(key="image/xidx", shape=({n_patches},))',
    'tuplify(["image/patches", "image/type", "image/yidx", "image/xidx"], "image")',
)))
```

The NaFlex preprocessing produces a tuple of:
1. **patches**: Flattened patch embeddings `(n_patches, patch_dim)`
2. **type**: Patch type indicators `(n_patches,)`
3. **yidx**: Y-coordinate indices `(n_patches,)`
4. **xidx**: X-coordinate indices `(n_patches,)`

These position indices allow the model to reconstruct the original spatial layout without assuming a fixed grid.

Sources: [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:359-375](), [big_vision/configs/proj/image_text/README_siglip2.md:13]()

### Training Improvements

SigLIP2 incorporates several training enhancements beyond the original SigLIP:

**Enhanced training recipe:**
- **Captioning-based pretraining**: Uses image captioning as an auxiliary task during pretraining
- **Self-supervised losses**: 
  - Self-distillation: Teacher-student framework for knowledge transfer
  - Masked prediction: Predicting masked patches/tokens
- **Online data curation**: Dynamic filtering and balancing of training data
- **Diverse data mixture**: Multilingual datasets with de-biasing techniques

These improvements lead to:
- Better zero-shot classification performance
- Improved image-text retrieval metrics
- Enhanced localization capabilities
- Stronger dense prediction features
- Better fairness across demographic groups

Sources: [big_vision/configs/proj/image_text/README_siglip2.md:7-9]()

## Loading and Using Models

### Model Configuration and Loading

Loading a SigLIP2 model involves configuring the model architecture and loading checkpoint parameters:

```mermaid
graph TB
    SelectVariant["Select Model Variant<br/>VARIANT, RES"]
    
    CreateConfig["Create model_cfg<br/>ConfigDict"]
    
    subgraph ConfigComponents["Configuration Components"]
        ImgCfg["image_model<br/>image dict"]
        TxtCfg["text_model<br/>text dict"]
        OutCfg["out_dim<br/>bias_init"]
    end
    
    InitModel["Initialize model<br/>two_towers.Model(**model_cfg)"]
    
    LoadCkpt["Load checkpoint<br/>two_towers.load()"]
    
    Params["Model parameters<br/>params dict"]
    
    SelectVariant --> CreateConfig
    CreateConfig --> ImgCfg
    CreateConfig --> TxtCfg
    CreateConfig --> OutCfg
    
    ImgCfg --> InitModel
    TxtCfg --> InitModel
    OutCfg --> InitModel
    
    InitModel --> LoadCkpt
    LoadCkpt --> Params
```

**Example configuration for So400m/16 @ 256:**

```python
VARIANT, RES = 'So400m/16', 256
CKPT = f'siglip2_{VARIANT.lower().replace("/", "")}_{RES}.npz'
TXTVARIANT, PATCH_SIZE = VARIANT.split('/')
EMBDIM = {'B': 768, 'L': 1024, 'So400m': 1152, 'g-opt': 1536}[TXTVARIANT]
TXTVARIANT = 'So400m' if TXTVARIANT == 'g-opt' else TXTVARIANT

model_cfg = ml_collections.ConfigDict(dict(
    image_model='vit',
    image=dict(
        pool_type='map',
        scan=True,
        variant=VARIANT,
    ),
    text_model='proj.image_text.text_transformer',
    text=dict(
        scan=True,
        variant=TXTVARIANT,
        vocab_size=256_000,
    ),
    out_dim=[None, EMBDIM],
    bias_init=-10,
))

model = model_mod.Model(**model_cfg)
params = model_mod.load(init_params, f'/tmp/{CKPT}', model_cfg)
```

**Note on g-opt models:** The g-opt vision encoder (1B parameters) is paired with a So400m text encoder, so `TXTVARIANT` is adjusted accordingly.

Sources: [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:232-298]()

### Image Preprocessing

Standard models use square resizing with value range normalization:

```python
# Standard preprocessing
pp_img = pp_builder.get_preprocess_fn(f'resize({RES})|value_range(-1, 1)')
imgs = np.array([pp_img({'image': np.array(image)})['image'] for image in images])
```

NaFlex models require special sequence-based preprocessing:

```python
# NaFlex preprocessing
pp_img = get_pp_naflex(N_PATCHES, PATCH_SIZE)
imgs = [pp_img(dict(image=np.array(image)))['image'] for image in images]
imgs = tuple(np.stack(_) for _ in zip(*imgs))  # Batch the tuple components
```

Sources: [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:334-385]()

### Text Preprocessing

Text preprocessing requires lowercase normalization and Gemma tokenization:

```python
# ‼️ NOTE: SigLIP 2 models work best with lowercase texts
pp_txt = pp_builder.get_preprocess_fn(
    f'lower(key="text")|'
    f'tok(length={SEQLEN}, model="gemma", bos="no", eos="sticky", key="text")'
)

txts = np.array([pp_txt({'text': text})['text'] for text in texts])
```

**Tokenization parameters:**
- `length=64`: Maximum sequence length
- `model="gemma"`: Use Gemma tokenizer (256k vocabulary)
- `bos="no"`: No beginning-of-sequence token
- `eos="sticky"`: Always append end-of-sequence token

Sources: [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:408-447]()

### Computing Embeddings and Similarities

After preprocessing, compute embeddings and similarity scores:

```python
# Compute image embeddings
zimg, _, out = model.apply({'params': params}, imgs, None)

# Compute text embeddings
_, ztxt, out = model.apply({'params': params}, None, txts)

# Compute probabilities using learned temperature and bias
t, b = out['t'].item(), out['b'].item()  # t ≈ 109.9, b ≈ -15.9
probs = jax.nn.sigmoid(zimg @ ztxt.T * t + b)
```

**Output shapes:**
- `zimg`: `(num_images, embedding_dim)` - Normalized image embeddings
- `ztxt`: `(num_texts, embedding_dim)` - Normalized text embeddings  
- `out['t']`: Scalar - Learned temperature parameter
- `out['b']`: Scalar - Learned bias parameter
- `probs`: `(num_images, num_texts)` - Probability that each image matches each text

The sigmoid with temperature and bias converts dot products into calibrated probabilities.

Sources: [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:383-447](), [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:459-477]()

## Integration with Other Systems

### PaliGemma Vision Encoder

SigLIP2 models serve as the vision encoder for PaliGemma, a vision-language model that combines SigLIP2 with the Gemma language model. The SigLIP2 vision tower extracts visual features that are fed as soft tokens to the language model.

```mermaid
graph LR
    Image["Input Image"]
    
    subgraph PaliGemma["PaliGemma Architecture"]
        SigLIP2Vision["SigLIP2 Vision Encoder<br/>So400m/14 or similar"]
        SoftTokens["Visual Soft Tokens<br/>256 tokens"]
        GemmaLM["Gemma Language Model<br/>2B/9B/27B variants"]
    end
    
    TextPrompt["Text Prompt"]
    
    Output["Generated Text<br/>with location/seg tokens"]
    
    Image --> SigLIP2Vision
    SigLIP2Vision --> SoftTokens
    SoftTokens --> GemmaLM
    TextPrompt --> GemmaLM
    GemmaLM --> Output
```

**Integration details:**
- PaliGemma uses SigLIP2's image encoder (typically So400m/14)
- Vision features are converted to 256 soft tokens
- Extended vocabulary includes SigLIP2's location (+1k) and segmentation (+128) tokens
- Enables tasks like image captioning, VQA, object detection, and segmentation

For more details on PaliGemma architecture and fine-tuning, see [PaliGemma](#3.4).

Sources: [big_vision/configs/proj/image_text/README_siglip2.md:9]()

### Checkpoint Compatibility

SigLIP2 checkpoints are stored in `.npz` format and are compatible with:

**Standard models:**
- `vit.py` - Vision transformer implementation
- `two_towers.py` - Two-tower image-text model
- Standard preprocessing operations in `pp/ops_image.py`

**NaFlex models:**
- `proj.image_text.naflex_vit.py` - NaFlex vision transformer
- `two_towers.py` - Same two-tower wrapper
- NaFlex preprocessing operations in `pp/proj/image_text/ops_naflex.py`

**Model loading function:**
The `two_towers.load()` function handles checkpoint loading with automatic parameter mapping and compatibility checks.

Sources: [big_vision/configs/proj/image_text/README_siglip2.md:13-14](), [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:265-298]()

## Citation

When using SigLIP2 models, cite:

```bibtex
@article{tschannen2025siglip,
  title={SigLIP 2: Multilingual Vision-Language Encoders with Improved Semantic Understanding, Localization, and Dense Features},
  author={Tschannen, Michael and Gritsenko, Alexey and Wang, Xiao and Naeem, Muhammad Ferjad and Alabdulmohsin, Ibrahim and Parthasarathy, Nikhil and Evans, Talfan and Beyer, Lucas and Xia, Ye and Mustafa, Basil and H\'enaff, Olivier and Harmsen, Jeremiah and Steiner, Andreas and Zhai, Xiaohua},
  year={2025},
  journal={arXiv preprint arXiv:2502.14786}
}
```

**Paper:** [https://arxiv.org/abs/2502.14786](https://arxiv.org/abs/2502.14786)

**Demo Colab:** [SigLIP2_demo.ipynb](https://colab.research.google.com/github/google-research/big_vision/blob/main/big_vision/configs/proj/image_text/SigLIP2_demo.ipynb)

**Hugging Face Models:** [SigLIP2 Collection](https://huggingface.co/collections/google/siglip2-67b5dcef38c175486e240107)

Sources: [big_vision/configs/proj/image_text/README_siglip2.md:37-45](), [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:20-40]()

---

# Page: PaliGemma

# PaliGemma

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/proj/paligemma/README.md](big_vision/configs/proj/paligemma/README.md)
- [big_vision/configs/proj/paligemma/finetune_paligemma.ipynb](big_vision/configs/proj/paligemma/finetune_paligemma.ipynb)
- [big_vision/configs/proj/paligemma/paligemma.png](big_vision/configs/proj/paligemma/paligemma.png)
- [big_vision/configs/proj/paligemma/transfers/forkme.py](big_vision/configs/proj/paligemma/transfers/forkme.py)
- [big_vision/datasets/imagenet/class_names.py](big_vision/datasets/imagenet/class_names.py)
- [big_vision/datasets/sequence_packing.py](big_vision/datasets/sequence_packing.py)

</details>



PaliGemma is an open vision-language model (VLM) in the Big Vision repository that combines the SigLIP vision model with the Gemma language model. It is designed as a versatile model for transfer to a wide range of vision-language tasks such as image and short video captioning, visual question answering, text reading, object detection, and object segmentation.

This document covers the architecture, training methodology, and usage of PaliGemma models in the Big Vision codebase. For information about other vision-language models like SigLIP or CLIPPO, see [Two-Tower Architecture](#3.1) and [CLIPPO](#3.4).

## Architecture Overview

PaliGemma combines a SigLIP vision encoder with a Gemma language model to create a versatile vision-language model. The model takes as input one or more images, which are encoded into "soft tokens" by the SigLIP encoder, and input text (the "prefix") that is tokenized by Gemma's tokenizer. The image tokens and prefix tokens are concatenated (in this order) and passed to the Gemma decoder with full block-attention, which then generates an output text (the "suffix") auto-regressively with masked attention.

### PaliGemma Model Architecture

```mermaid
graph TD
    subgraph "PaliGemma Model"
        Images[/"Images"/] --> SigLIP["SigLIP Visual Encoder"]
        SigLIP --> ImageTokens["Image Tokens (Soft tokens)"]
        Text[/"Text Prefix"/] --> GemmaTokenizer["Gemma Tokenizer"]
        GemmaTokenizer --> TextTokens["Text Tokens"]
        ImageTokens --> Concatenate["Concatenate Tokens"]
        TextTokens --> Concatenate
        Concatenate --> GemmaDecoder["Gemma Decoder"]
        GemmaDecoder --> OutputText[/"Generated Text (Suffix)"/]
    end
```

Sources: [big_vision/configs/proj/paligemma/README.md:53-64](), [big_vision/configs/proj/paligemma/paligemma.png:1-337]()

The key distinction in PaliGemma model versions:
- PaliGemma (original): Uses Gemma 2B language model
- PaliGemma 2: Uses Gemma 2 models in three sizes - 2B, 9B, and 27B

## Code Components and Organization

PaliGemma is implemented across several modules in the Big Vision codebase:

### PaliGemma Code Structure

```mermaid
graph TD
    subgraph "PaliGemma Implementation"
        ModelDef["models/proj/paligemma/paligemma.py
        - Model definition
        - load/save functions"]
        
        Tokenizer["paligemma_tokenizer.model
        - Gemma tokenizer with extensions
        - 256K tokens + special tokens"]
        
        Preprocessing["big_vision/pp/ modules
        - ops_image.py: Image preprocessing
        - ops_text.py: Text preprocessing
        - proj/paligemma/ops.py: PaliGemma-specific ops"]
        
        Trainers["trainers/proj/paligemma/train.py
        - Training loop
        - Loss calculation"]
        
        PredictFns["trainers/proj/paligemma/predict_fns.py
        - Inference functions
        - decode(), generate(), etc."]
        
        Configs["configs/proj/paligemma/
        - Model configurations
        - Transfer configurations"]
        
        ModelDef --> Trainers
        Tokenizer --> Preprocessing
        Preprocessing --> Trainers
        ModelDef --> PredictFns
        Configs --> Trainers
    end
```

Sources: [big_vision/configs/proj/paligemma/README.md:50-109](), [big_vision/configs/proj/paligemma/finetune_paligemma.ipynb:212-229]()

## Training Methodology

PaliGemma's training consists of multiple stages, similar to the approach used in PaLI-3:

### PaliGemma Training Stages

```mermaid
flowchart LR
    subgraph "PaliGemma Training Stages"
        Stage0["Stage 0: Unimodal Pre-training
        - SigLIP pre-trained on images
        - Gemma pre-trained on text"]
        Stage1["Stage 1: Multimodal Pre-training
        - Combined model trained on multimodal data
        - 224px² resolution, 128 tokens sequence length"]
        Stage2["Stage 2: High-resolution Pre-training
        - Continue training at 448px²
        - Then at 896px²
        - 512 tokens sequence length"]
        Stage3["Stage 3: Fine-tuning
        - Task-specific fine-tuning
        - Mix of tasks for general usage"]
        
        Stage0 --> Stage1
        Stage1 --> Stage2
        Stage2 --> Stage3
    end
```

Sources: [big_vision/configs/proj/paligemma/README.md:69-93]()

1. **Stage 0: Unimodal pre-training**
   - Uses publicly available off-the-shelf SigLIP and Gemma models pre-trained unimodally

2. **Stage 1: Multimodal pre-training**
   - The combined PaliGemma model is pre-trained on a fully multimodal training dataset
   - Uses 224px² resolution and prefix+suffix sequence length of 128 tokens
   - Results in the base model (pt-224)

3. **Stage 2: High-resolution pre-training**
   - Continues pre-training at 448px² with sequence length 512 tokens
   - Further pre-training at 896px²
   - Results in "high res" base models (pt-448, pt-896)

4. **Stage 3: Fine-tuning**
   - Base models are transferred to specific tasks through fine-tuning
   - A "mix" transfer model is also provided, fine-tuned on a wide variety of data for use in interactive demos

## Tokenizer

PaliGemma uses the Gemma tokenizer with 256,000 tokens, further extended with:
- 1024 coordinate tokens (`<loc0000>` to `<loc1023>`) that represent coordinates in normalized image space
- 128 segmentation tokens (`<seg000>` to `<seg127>`) for a lightweight referring-expression segmentation VQ-VAE

These additional tokens enable PaliGemma to handle spatial reasoning and segmentation tasks.

Sources: [big_vision/configs/proj/paligemma/README.md:95-107]()

## Model Variants and Checkpoints

PaliGemma provides multiple pre-trained checkpoints to support different use cases:

1. **Pre-trained checkpoints:**
   - `pt-224`: Base model for tasks not requiring small details
   - `pt-448`: Higher resolution model for accessing smaller details
   - `pt-896`: Scaled-up version, especially good at reading very small text

2. **Mixture checkpoint (for PaliGemma only):**
   - `mix-224`: Good for natural image tasks
   - `mix-448`: Better for tasks requiring higher resolution

Each checkpoint is available in different precision formats: float32, bfloat16, and float16.

Sources: [big_vision/configs/proj/paligemma/README.md:114-160]()

## Usage and Fine-tuning

### Data Processing Pipeline

```mermaid
flowchart LR
    subgraph "PaliGemma Data Processing"
        ImgInput["Input Image"] --> ImgPP["Image Preprocessing
        - resize(size)
        - value_range(-1, 1)"]
        ImgPP --> ImgFeatures["Image Features"]
        
        TextInput["Input Text"] --> TextPP["Text Preprocessing
        - tokenize()
        - add_bos/add_eos"]
        TextPP --> TextTokens["Text Tokens"]
        
        ImgFeatures --> ModelInput["Model Input"]
        TextTokens --> ModelInput
        
        ModelInput --> PaliGemma["PaliGemma Model"]
        PaliGemma --> Loss["Training Loss"] 
        PaliGemma --> Generation["Text Generation"]
    end
```

Sources: [big_vision/configs/proj/paligemma/finetune_paligemma.ipynb:387-436]()

### Fine-tuning Process

The model can be fine-tuned on specific vision-language tasks. PaliGemma's design allows selective fine-tuning of specific components:

```mermaid
flowchart TD
    subgraph "PaliGemma Fine-tuning Pipeline"
        Checkpoint["Pre-trained Checkpoint
        - pt-224/448/896"] --> ModelInit["Model Initialization"]
        
        Dataset["Task Dataset
        - JSONL or TFDS"] --> DataLoader["Data Pipeline
        - Preprocessing
        - Batching"]
        
        Config["Fine-tuning Config
        - Learning rate
        - Trainable params
        - Sequence length"] --> TrainConfig["Training Configuration"]
        
        ModelInit --> TrainingLoop["Training Loop
        - trainers/proj/paligemma/train.py"]
        DataLoader --> TrainingLoop
        TrainConfig --> TrainingLoop
        
        TrainingLoop --> Evaluator["Evaluation
        - Perplexity
        - Task metrics"]
        
        Evaluator --> FineTuned["Fine-tuned Model"]
    end
```

Sources: [big_vision/configs/proj/paligemma/finetune_paligemma.ipynb:248-377](), [big_vision/configs/proj/paligemma/transfers/forkme.py:30-160]()

### Fine-tuning Example Configuration

For fine-tuning PaliGemma, the Big Vision repository provides example configurations like the `forkme.py` config that demonstrates how to fine-tune on a JSONL data source:

```python
# Command to run this config:
env BV_GEMMA_DIR=ckpts/ python -m big_vision.trainers.proj.paligemma.train \
    --config big_vision/configs/proj/paligemma/transfers/forkme.py \
    --workdir workdirs/`date '+%m-%d_%H%M'`
```

Key configuration components:
- Data loading (from JSONL files)
- Preprocessing pipeline
- Training parameters (learning rate, batch size, etc.)
- Evaluation metrics
- Model configuration

The fine-tuning process can be customized to freeze certain components (like the visual encoder) while only training others (like the attention layers):

```python
def is_trainable_param(name, param):  # pylint: disable=unused-argument
  if name.startswith("llm/layers/attn/"):  return True
  if name.startswith("llm/"):              return False
  if name.startswith("img/"):              return False
  raise ValueError(f"Unexpected param name {name}")
trainable_mask = big_vision.utils.tree_map_with_names(is_trainable_param, params)
```

Sources: [big_vision/configs/proj/paligemma/finetune_paligemma.ipynb:273-302](), [big_vision/configs/proj/paligemma/transfers/forkme.py:15-28](), [big_vision/configs/proj/paligemma/transfers/forkme.py:101-161]()

## Performance and Benchmarks

PaliGemma has been evaluated on a wide variety of vision-language tasks. The models achieve strong performance on tasks such as:

1. **Captioning:**
   - COCO captions, NoCaps, COCO-35L, TextCaps, SciCap, etc.

2. **Question Answering:**
   - VQAv2, OKVQA, A-OKVQA, GQA, NLVR2, TextVQA, DocVQA, etc.

3. **Segmentation:**
   - RefCOCO, RefCOCO+, RefCOCOg

4. **Video tasks:**
   - MSR-VTT, ActivityNet, VATEX, MSVD

The benchmark results show strong performance across these tasks, with higher resolution models generally performing better on tasks that require reading fine text or analyzing small details.

Sources: [big_vision/configs/proj/paligemma/README.md:161-237]()

## Sequence Packing for Efficient Training

PaliGemma's training leverages sequence packing to efficiently train on multi-modal data:

```mermaid
graph LR
    subgraph "Sequence Packing"
        RawData["Raw Examples"] --> PackOp["Packing Operation
        big_vision/datasets/sequence_packing.py"]
        PackOp --> PackedData["Packed Examples"]
        
        subgraph "Example Transformation"
            Input1["Example 1
            inputs: [8, 7, 1, 0]
            targets: [4, 1, 0]"] --> Packing
            Input2["Example 2
            inputs: [2, 3, 4, 1]
            targets: [5, 6, 1]"] --> Packing
            
            Packing --> Output["Packed Example
            inputs: [8, 7, 1, 2, 3, 4, 1, 0, 0, 0]
            inputs_seg: [1, 1, 1, 2, 2, 2, 2, 0, 0, 0]
            inputs_pos: [0, 1, 2, 0, 1, 2, 3, 0, 0, 0]
            targets: [4, 1, 5, 6, 1, 0, 0, 0, 0, 0]
            targets_seg: [1, 1, 2, 2, 2, 0, 0, 0, 0, 0]
            targets_pos: [0, 1, 0, 1, 2, 0, 0, 0, 0, 0]"]
        end
    end
```

The sequence packing approach:
1. Combines multiple examples into a single packed example
2. Adds segment IDs to identify parts from the original examples
3. Adds position IDs to maintain original positions
4. Improves training efficiency, especially on TPUs

Sources: [big_vision/datasets/sequence_packing.py:15-77]()

## Conclusion

PaliGemma represents a significant advancement in vision-language models by combining the strengths of the SigLIP vision encoder and the Gemma language model. Its multi-stage training approach and versatile architecture enable strong performance across a wide range of vision-language tasks.

The Big Vision codebase provides comprehensive support for using pre-trained PaliGemma models and fine-tuning them for specific tasks, making it accessible for researchers and practitioners to build upon this foundation for their own vision-language applications.

---

# Page: Generative Models

# Generative Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/proj/jet/imagenet64.py](big_vision/configs/proj/jet/imagenet64.py)
- [big_vision/models/proj/jet/jet.py](big_vision/models/proj/jet/jet.py)
- [big_vision/models/proj/jetformer/jetformer.py](big_vision/models/proj/jetformer/jetformer.py)
- [big_vision/models/proj/jetformer/patch_pca.py](big_vision/models/proj/jetformer/patch_pca.py)
- [big_vision/trainers/proj/jet/train.py](big_vision/trainers/proj/jet/train.py)
- [big_vision/trainers/proj/jetformer/predict_fns.py](big_vision/trainers/proj/jetformer/predict_fns.py)
- [big_vision/trainers/proj/jetformer/train.py](big_vision/trainers/proj/jetformer/train.py)

</details>



This page documents the generative modeling approaches in big_vision, focusing on likelihood-based and autoregressive models for image and multimodal generation. The repository includes two main generative model families: **Jet** (a transformer-based normalizing flow for image generation) and **JetFormer** (a multimodal autoregressive model for joint image-text generation).

For discriminative vision models (ViT, MLP-Mixer, BiT), see [Core Components - Models](#2.3). For vision-language models focused on retrieval and classification, see [Vision-Language Models](#3).

---

## Architecture Overview

The generative models in big_vision follow two distinct paradigms:

| Model | Type | Modality | Key Architecture | Training Objective |
|-------|------|----------|------------------|-------------------|
| **Jet** | Normalizing Flow | Image-only | Transformer coupling layers | Bits per dimension (NLL) |
| **JetFormer** | Autoregressive Transformer | Image + Text | Gemma decoder + adaptor | Next-token prediction (NLL) |

### High-Level Generative Model System

```mermaid
graph TB
    subgraph "Jet: Normalizing Flow"
        JetModel["jet.Model<br/>(proj/jet/jet.py)"]
        JetCoupling["Coupling layers<br/>forward/inverse"]
        JetDNN["DNN blocks<br/>(ViT-based)"]
        JetTrain["train.py<br/>bits_per_dim loss"]
        
        JetModel --> JetCoupling
        JetCoupling --> JetDNN
        JetTrain --> JetModel
    end
    
    subgraph "JetFormer: Multimodal AR"
        JFModel["jetformer.Model<br/>(proj/jetformer/jetformer.py)"]
        PatchPCA["patch_pca.Model<br/>Image encoder"]
        Adaptor["Invertible adaptor<br/>(NVP)"]
        GemmaBackbone["GemmaBackbone<br/>Transformer decoder"]
        JFTrain["train.py<br/>NLL loss"]
        JFPredict["predict_fns<br/>Sampling functions"]
        
        JFModel --> PatchPCA
        JFModel --> Adaptor
        JFModel --> GemmaBackbone
        JFTrain --> JFModel
        JFPredict --> JFModel
    end
    
    subgraph "Shared Infrastructure"
        InputPipe["input_pipeline<br/>Data loading"]
        Optax["bv_optax<br/>Optimizer"]
        Sharding["bv_sharding<br/>Distributed training"]
        EvalCommon["eval_common<br/>Evaluation"]
    end
    
    JetTrain --> InputPipe
    JetTrain --> Optax
    JetTrain --> Sharding
    JFTrain --> InputPipe
    JFTrain --> Optax
    JFTrain --> Sharding
    JFTrain --> EvalCommon
```

**Sources:**
- [big_vision/models/proj/jet/jet.py:1-335]()
- [big_vision/models/proj/jetformer/jetformer.py:1-657]()
- [big_vision/trainers/proj/jet/train.py:1-536]()
- [big_vision/trainers/proj/jetformer/train.py:1-888]()

---

## Jet: Normalizing Flow Model

Jet is a modern transformer-based normalizing flow model for image generation. It uses reversible coupling layers parameterized by Vision Transformer blocks to learn a bijective mapping between image space and a simple latent distribution (standard Gaussian).

### Model Architecture

The `jet.Model` class implements a normalizing flow with the following key components:

| Component | Description | Configuration |
|-----------|-------------|---------------|
| **Coupling layers** | Reversible transformations (channel-wise or spatial) | `depth` (number of layers) |
| **DNN blocks** | ViT-based neural networks inside couplings | `block_depth`, `emb_dim`, `num_heads` |
| **Projection matrices** | Fixed permutation/splitting patterns | `channels_coupling_projs`, `spatial_coupling_projs` |
| **Patch size** | Image patchification before processing | `ps` (default: 4) |

### Jet Model Components

```mermaid
graph TB
    Input["Input image<br/>[B, H, W, C]"]
    Patchify["Patchify<br/>einops.rearrange<br/>[B, N, ps²·C]"]
    
    subgraph "Coupling Layers (scanned)"
        C1["Coupling 1"]
        C2["Coupling 2"]
        Cn["Coupling n"]
        
        C1 -.-> C2
        C2 -.-> Cn
    end
    
    subgraph "Single Coupling Layer"
        Split["split_channels or<br/>split_spatial"]
        DNN["DNN(x1, context)<br/>→ bias, scale"]
        Transform["x2 = (x2+bias)·scale<br/>logdet = Σlog(scale)"]
        Merge["merge_channels or<br/>merge_spatial"]
        
        Split --> DNN
        DNN --> Transform
        Transform --> Merge
    end
    
    subgraph "DNN Block"
        InitProj["Dense(emb_dim)"]
        PosEmb["+ posemb"]
        CtxAttn["Cross-attention<br/>(if context)"]
        ViTEnc["vit.Encoder<br/>(depth layers)"]
        FinalProj["Dense(2·out_dim)<br/>→ split to bias,scale"]
        
        InitProj --> PosEmb
        PosEmb --> CtxAttn
        CtxAttn --> ViTEnc
        ViTEnc --> FinalProj
    end
    
    Unpatchify["Unpatchify<br/>einops.rearrange<br/>[B, H, W, C]"]
    Output["Output latent<br/>(or reconstructed image)"]
    
    Input --> Patchify
    Patchify --> C1
    Cn --> Unpatchify
    Unpatchify --> Output
```

**Sources:**
- [big_vision/models/proj/jet/jet.py:150-263]()
- [big_vision/models/proj/jet/jet.py:68-148]()
- [big_vision/models/proj/jet/jet.py:34-66]()

### Forward and Inverse Passes

Jet implements bidirectional transformations:

**Forward pass** (`model.forward`): Maps images to latent space
```
image → patchify → coupling layers → latent + log_det
```

**Inverse pass** (`model.inverse`): Maps latent back to images
```
latent → coupling layers (reversed) → unpatchify → image - log_det
```

The coupling layers are applied in sequence during the forward pass and in reverse order during the inverse pass. Each coupling layer modifies half the variables while using the other half as input to a DNN.

**Coupling Layer Mechanics:**
1. **Split**: Divide input into two parts (x1, x2) using channel-wise or spatial projections
2. **Transform**: Compute `bias, scale = DNN(x1, context)` and apply affine transformation to x2
3. **Merge**: Concatenate transformed parts back together
4. **Invertibility**: The affine transformation `x2' = (x2 + bias) * scale` is inverted as `x2 = x2' / scale - bias`

**Sources:**
- [big_vision/models/proj/jet/jet.py:232-246]()
- [big_vision/models/proj/jet/jet.py:248-262]()
- [big_vision/models/proj/jet/jet.py:133-148]()

### Coupling Projections

Jet supports multiple coupling projection patterns for splitting/merging data:

**Channel-wise projections:**
- `"random"`: Random permutation of channels (frozen during training)

**Spatial projections:**
- `"checkerboard"` / `"checkerboard-inv"`: Checkerboard pattern splitting
- `"vstripes"` / `"vstripes-inv"`: Vertical stripe pattern
- `"hstripes"` / `"hstripes-inv"`: Horizontal stripe pattern

These projection matrices are initialized once and frozen (indicated by the parameter name suffix `-FREEZE_ME`).

### Coupling Projection Initialization

```mermaid
graph LR
    subgraph "Channel-wise Coupling"
        CInit["get_channels_coupling_init"]
        CPerm["Random permutation<br/>jax.random.permutation"]
        CMask["Projection matrix<br/>[depth, C, C]"]
        
        CInit --> CPerm
        CPerm --> CMask
    end
    
    subgraph "Spatial Coupling"
        SInit["get_spatial_coupling_init"]
        SPattern["Checkerboard/stripes pattern"]
        SMask["Projection matrix<br/>[depth, N, N]"]
        
        SInit --> SPattern
        SPattern --> SMask
    end
    
    FrozenParam["Param name:<br/>*-FREEZE_ME<br/>(excluded from optimization)"]
    
    CMask --> FrozenParam
    SMask --> FrozenParam
```

**Sources:**
- [big_vision/models/proj/jet/jet.py:265-283]()
- [big_vision/models/proj/jet/jet.py:286-318]()
- [big_vision/configs/proj/jet/imagenet64.py:69]()

### Training Objective

Jet is trained to maximize the log-likelihood of the data, which is equivalent to minimizing the negative log-likelihood measured in bits per dimension (bpd).

**Loss Computation:**
```python
def _bits_per_dim(logits, logdet, dim_count):
    normal = distrax.Normal(0.0, 1.0)
    nll = -normal.log_prob(logits)  # NLL in latent space
    nll = sum(nll + log(127.5))     # Account for quantization
    bits = (nll - logdet) / (log(2) * dim_count)
    return bits
```

**Training Loop Components:**

| Component | Purpose |
|-----------|---------|
| **Dequantization noise** | Add uniform[0, 1/127.5] to images during training |
| **Condition dropping** | Randomly drop class labels with probability `condition_drop_prob` |
| **Log-determinant** | Track volume change through coupling layers |
| **Bits per dimension** | Normalize NLL by image dimensions and log(2) |

### Jet Training Flow

```mermaid
graph TB
    Batch["Batch: image, label"]
    AddNoise["Add dequant noise<br/>uniform(0, 1/127.5)"]
    DropCond["Condition dropping<br/>(cfg support)"]
    
    Forward["model.forward<br/>(images, context)"]
    Latent["latent, logdet"]
    
    BPD["_bits_per_dim<br/>Normal(0,1).nll(latent)<br/>- logdet"]
    Loss["Loss: bits"]
    
    Grad["jax.value_and_grad"]
    Update["tx.update<br/>optax.apply_updates"]
    
    Batch --> AddNoise
    AddNoise --> DropCond
    DropCond --> Forward
    Forward --> Latent
    Latent --> BPD
    BPD --> Loss
    Loss --> Grad
    Grad --> Update
```

**Sources:**
- [big_vision/trainers/proj/jet/train.py:272-286]()
- [big_vision/trainers/proj/jet/train.py:291-333]()
- [big_vision/trainers/proj/jet/train.py:298-303]()

### Configuration Example

```python
# From imagenet64.py
config.model = dict(
    depth=32,                    # 32 coupling layers
    block_depth=2,               # 2 ViT layers per DNN
    emb_dim=512,                 # Embedding dimension
    num_heads=8,                 # Attention heads
    kinds=('channels', 'channels', 'channels', 'channels', 'spatial'),
    channels_coupling_projs=('random',),
    spatial_coupling_projs=('checkerboard', 'checkerboard-inv',
                            'vstripes', 'vstripes-inv',
                            'hstripes', 'hstripes-inv')
)
```

**Sources:**
- [big_vision/configs/proj/jet/imagenet64.py:48-56]()

---

## JetFormer: Multimodal Autoregressive Generation

JetFormer is a transformer-based autoregressive model that supports joint image-text generation. Unlike Jet's normalizing flow approach, JetFormer uses next-token prediction with a Gemma-style decoder architecture.

### Overall Architecture

JetFormer combines three main components:

1. **Patch PCA encoder**: Converts images to latent sequences (replaces VAE)
2. **Invertible adaptor** (optional): Maps PCA latents to modeling space
3. **Gemma backbone**: Autoregressive transformer decoder

### JetFormer Architecture Diagram

```mermaid
graph TB
    subgraph "Image Path"
        Img["Input Image<br/>[B, H, W, 3]"]
        PCA["patch_pca.encode<br/>→ mu, logvar"]
        Reparam["reparametrize<br/>(add noise)"]
        LatSeq["Latent sequence<br/>[B, N, D]"]
        
        Img --> PCA
        PCA --> Reparam
        Reparam --> LatSeq
    end
    
    subgraph "Adaptor (optional)"
        Unflatten["unflatten_latents<br/>[B,N,D]→[B,H,W,D]"]
        NVP["adaptor.forward<br/>(normalizing flow)"]
        Flatten["flatten_latents<br/>[B,H,W,D]→[B,N,D]"]
        
        LatSeq --> Unflatten
        Unflatten --> NVP
        NVP --> Flatten
    end
    
    subgraph "Text Path"
        Text["Text tokens<br/>[B, L]"]
        TextEmb["text_emb<br/>Embed(vocab_size)"]
        TextSeq["Text sequence<br/>[B, L, E]"]
        
        Text --> TextEmb
        TextEmb --> TextSeq
    end
    
    subgraph "Sequence Preparation"
        ImgEmb["img_emb<br/>Dense(width)"]
        Concat["embed_image_and_text<br/>[BOS, prefix, suffix]"]
        Mask["Attention mask<br/>(causal + prefix)"]
        
        Flatten --> ImgEmb
        TextSeq --> Concat
        ImgEmb --> Concat
        Concat --> Mask
    end
    
    subgraph "GemmaBackbone"
        Decoder["GemmaBackbone<br/>(depth layers)"]
        Norm["RMSNorm"]
        PreLogits["pre_logits"]
        
        Mask --> Decoder
        Decoder --> Norm
        Norm --> PreLogits
    end
    
    subgraph "Output Heads"
        TextLogits["text_logits<br/>→ Categorical PMF"]
        ImgLogits["img_logits<br/>→ GMM PDF"]
        
        PreLogits --> TextLogits
        PreLogits --> ImgLogits
    end
```

**Sources:**
- [big_vision/models/proj/jetformer/jetformer.py:220-322]()
- [big_vision/models/proj/jetformer/jetformer.py:452-500]()
- [big_vision/trainers/proj/jetformer/train.py:188-267]()

### Patch PCA Encoding

The `patch_pca.Model` replaces traditional VAE encoders with a simpler PCA-based approach:

**Key Features:**
- Pre-trained PCA components loaded from file (`pca_init_file`)
- Whitening transformation for normalized latents
- Optional VAE-style reparametrization with Gaussian noise
- Deterministic reconstruction via inverse PCA transform

**Encoding Process:**

| Step | Operation | Shape |
|------|-----------|-------|
| 1. Flatten | `einops.rearrange` patches to vectors | `[B, N, p²·3]` |
| 2. PCA project | `x @ components.T - mean @ components.T` | `[B, N, D]` |
| 3. Whiten | `x / sqrt(explained_variance)` | `[B, N, D]` |
| 4. Reparametrize | `mu + noise * exp(logvar/2)` | `[B, N, D]` |

**Decoding Process:**
```python
# Inverse PCA transform
scaled_components = sqrt(explained_variance) * components
x_rec = x @ scaled_components + mean
x_rec = unflatten_patches(x_rec)
```

**Sources:**
- [big_vision/models/proj/jetformer/patch_pca.py:44-159]()
- [big_vision/models/proj/jetformer/patch_pca.py:85-120]()
- [big_vision/models/proj/jetformer/patch_pca.py:133-158]()

### Invertible Adaptor

An optional normalizing flow adaptor (typically another normalizing flow model like Jet) maps PCA latents to a different space:

**Usage in Training:**
```python
image_tokens = patch_pca_encode(images, rng)
if adaptor is not None:
    image_tokens = unflatten_latents(image_tokens)  # [B,N,D]→[B,H,W,D]
    image_tokens, log_det = adaptor.forward(image_tokens)
    image_tokens = flatten_latents(image_tokens)    # [B,H,W,D]→[B,N,D]
```

**Benefits:**
- Additional modeling flexibility
- Can learn better latent distributions
- Invertible for both encoding and decoding
- Log-determinant contributes to training loss

**Sources:**
- [big_vision/trainers/proj/jetformer/train.py:219-228]()
- [big_vision/trainers/proj/jetformer/train.py:372-378]()
- [big_vision/trainers/proj/jetformer/predict_fns.py:27-53]()

### Sequence Embedding and Masking

JetFormer supports two sequence orderings:
1. **Text-first**: `[BOS, text, BOI, image]` (for image generation given text)
2. **Image-first**: `[BOI, image, BOS, text]` (for captioning given image)

The `embed_image_and_text` method handles:
- Token embedding for both modalities
- Special tokens (BOS, BOI) insertion
- Sequence concatenation based on `text_first_mask`
- Input masking for variable-length sequences
- Causal attention mask construction

**Attention Mask Configuration:**

```mermaid
graph LR
    subgraph "Text-first Sequence"
        TF_Seq["BOS text BOI image"]
        TF_Mask["Causal mask"]
        TF_Prefix["Optional: full attention<br/>on prefix (text+BOI)"]
    end
    
    subgraph "Image-first Sequence"
        IF_Seq["BOI image BOS text"]
        IF_Mask["Causal mask"]
        IF_Prefix["Optional: full attention<br/>on prefix (image+BOI)"]
    end
    
    Config["causal_mask_on_prefix<br/>(config flag)"]
    
    Config --> TF_Prefix
    Config --> IF_Prefix
```

**Sources:**
- [big_vision/models/proj/jetformer/jetformer.py:501-592]()
- [big_vision/models/proj/jetformer/jetformer.py:573-585]()

### Loss Function and Training

JetFormer is trained with a combined loss function:

**Loss Components:**

| Component | Description | Weight |
|-----------|-------------|--------|
| `nll_text` | Negative log-likelihood of text tokens | `text_loss_weight` |
| `nll_image` | Bits per dimension for image latents | 1.0 |
| `nll_image_tokens` | NLL before log-determinant adjustment | - |
| `logdet` | Log-determinant from adaptor (if used) | - |
| `noise_nll` | NLL of dropped latent dimensions | - |

**Training Features:**
- **Prefix dropping**: Randomly drop prefix for classifier-free guidance (CFG) support
- **Input noise**: Add Gaussian noise to latents during training for robustness
- **RGB noise**: Optionally add pixel-level noise before PCA encoding
- **Loss on prefix**: Configure whether to compute loss on prefix tokens

### JetFormer Training Loss Computation

```mermaid
graph TB
    Batch["Batch<br/>image, text, masks"]
    
    subgraph "Preprocessing"
        RGBNoise["Optional: RGB noise<br/>scale * N(0,1)"]
        PCAEnc["patch_pca_encode"]
        AdaptorFwd["adaptor.forward<br/>(if present)"]
        NoiseSplit["Split latent noise dims<br/>(if configured)"]
        InputNoise["Optional: input noise<br/>for teacher forcing"]
    end
    
    subgraph "Forward Pass"
        EmbedSeq["embed_image_and_text"]
        Decoder["GemmaBackbone"]
        SplitPre["split prelogits<br/>text/image parts"]
    end
    
    subgraph "Loss Computation"
        TextNLL["text NLL<br/>-log p(text|prefix)"]
        ImgNLL["image NLL<br/>-log p(image|prefix)"]
        LogDet["adaptor logdet<br/>/ num_subpixels"]
        Combined["Combined loss<br/>text_w*nll_text + nll_image"]
    end
    
    Batch --> RGBNoise
    RGBNoise --> PCAEnc
    PCAEnc --> AdaptorFwd
    AdaptorFwd --> NoiseSplit
    NoiseSplit --> InputNoise
    InputNoise --> EmbedSeq
    EmbedSeq --> Decoder
    Decoder --> SplitPre
    SplitPre --> TextNLL
    SplitPre --> ImgNLL
    AdaptorFwd --> LogDet
    TextNLL --> Combined
    ImgNLL --> Combined
    LogDet --> ImgNLL
```

**Sources:**
- [big_vision/trainers/proj/jetformer/train.py:345-502]()
- [big_vision/trainers/proj/jetformer/train.py:359-370]()
- [big_vision/trainers/proj/jetformer/train.py:442-499]()

### Autoregressive Sampling with KV-Cache

JetFormer implements efficient autoregressive sampling using key-value caching to avoid recomputing previous tokens.

**Sampling Process:**

1. **Prefill**: Initialize cache with prefix tokens (text for image generation, image for captioning)
2. **Sample first token**: Decode initial output token from prefilled state
3. **Extend loop**: Iteratively sample remaining tokens using cached representations

**Cache Management:**

```python
def prefill_cache(x, attn_mask, input_mask, cache_size):
    """Initializes KV-cache and returns pre-logits for last position."""
    # Right-align inputs for variable-length sequences
    x, attn_mask, input_mask = right_align(x, attn_mask, input_mask)
    
    # Store cache metadata
    seq_len = sum(input_mask, axis=-1)
    cache["seq_len"] = seq_len
    cache["cache_begin"] = prefill_len - seq_len
    cache["cache_end"] = prefill_len
    
    # Run decoder with decode=True
    x, out = decoder(x, positions=positions, mask=attn_mask, decode=True)
    return x

def extend_cache(x):
    """Extends cache by one token and returns pre-logits."""
    positions = cache["seq_len"]
    cache["seq_len"] = positions + 1
    cache["cache_end"] += 1
    
    # Construct attention mask for new token
    mask = (arange(cache_size) >= cache_begin) & (arange(cache_size) < cache_end)
    
    x, out = decoder(x, positions=positions, mask=mask, decode=True)
    return x
```

**Sources:**
- [big_vision/models/proj/jetformer/jetformer.py:323-374]()
- [big_vision/trainers/proj/jetformer/predict_fns.py:65-193]()

### Sampling Functions

The `predict_fns` module provides high-level sampling functions:

**Image Generation:**
```python
sample_image_latents(params, batch, model, 
                     decode_len=256,           # Number of latent tokens to sample
                     temperature=1.0,          # Scale sampling distribution
                     temperature_probs=1.0,    # Scale mixture weights
                     cfg_weight=0.0)           # Classifier-free guidance weight
```

**Text Generation:**
```python
sample_text(params, batch, model,
            decode_len=64,                    # Number of text tokens to sample
            temperature=1.0)                  # Sampling temperature
```

**Classifier-Free Guidance (CFG):**
- Requires both conditional and unconditional forward passes
- Combines distributions: `p_cfg = p_uncond^(1-w) * p_cond^w`
- Controlled via `cfg_weight` parameter

### JetFormer Sampling Flow

```mermaid
graph TB
    Input["Input:<br/>text (for images) or<br/>image (for text)"]
    
    subgraph "Preparation"
        Encode["Encode input<br/>(PCA + adaptor)"]
        PrepSeq["Prepare sequence<br/>[prefix, BOI/BOS]"]
        CFGDup["Duplicate for CFG<br/>(if cfg_weight > 0)"]
    end
    
    subgraph "Prefill Phase"
        PrefillCache["prefill_cache<br/>(initialize KV-cache)"]
        SampleFirst["Sample first token<br/>from pre_logits"]
    end
    
    subgraph "Extend Loop (nn.scan)"
        LoopState["State:<br/>out_tokens, out_logp"]
        Embed["Embed last token"]
        ExtendCache["extend_cache<br/>(append to cache)"]
        SampleNext["Sample next token"]
        UpdateState["Update state arrays<br/>dynamic_update_slice"]
        
        LoopState --> Embed
        Embed --> ExtendCache
        ExtendCache --> SampleNext
        SampleNext --> UpdateState
        UpdateState --> LoopState
    end
    
    subgraph "Post-processing"
        RemoveCFG["Remove unconditional<br/>(if CFG used)"]
        Decode["Decode outputs<br/>(adaptor.inverse + PCA)"]
    end
    
    Output["Generated<br/>image or text"]
    
    Input --> Encode
    Encode --> PrepSeq
    PrepSeq --> CFGDup
    CFGDup --> PrefillCache
    PrefillCache --> SampleFirst
    SampleFirst --> LoopState
    UpdateState --> RemoveCFG
    RemoveCFG --> Decode
    Decode --> Output
```

**Sources:**
- [big_vision/trainers/proj/jetformer/predict_fns.py:65-193]()
- [big_vision/trainers/proj/jetformer/predict_fns.py:195-297]()
- [big_vision/trainers/proj/jetformer/predict_fns.py:162-180]()

### Output Distribution Modeling

JetFormer uses different distributions for text and image modalities:

**Text Tokens:** Categorical distribution
```python
text_logits = model.text_logits(pre_logits)     # [B, L, vocab_size]
pmf = distrax.Categorical(logits=text_logits)
```

**Image Latents:** Gaussian mixture model (GMM) or multivariate Gaussian
```python
image_logits = model.img_logits(pre_logits)     # [B, L, num_logits]
pdf = model.get_pdf(image_logits,               # distrax.MixtureSameFamily
                    temperature_scales=temp,
                    temperature_probs=temp_probs)
```

**GMM Parameters:**
- `num_mixtures`: Number of Gaussian components (default: 4)
- `multivariate`: If True, use full covariance matrix (single component only)
- Logits encode: mixture weights + means + scales (or covariance)

**Sources:**
- [big_vision/models/proj/jetformer/jetformer.py:380-446]()
- [big_vision/models/proj/jetformer/jetformer.py:621-631]()

---

## Training Infrastructure

Both Jet and JetFormer share common training infrastructure patterns:

### Common Training Components

| Component | File | Purpose |
|-----------|------|---------|
| **Device mesh** | `train.py:131-150` | Configure data and model parallelism |
| **Sharding strategy** | `train.py:233-240` (Jet), `train.py:303-306` (JetFormer) | Distribute parameters across devices |
| **Input pipeline** | `train.py:158-183` | Load and preprocess training data |
| **Optimizer** | `train.py:214-218` (Jet), `train.py:279-284` (JetFormer) | Create optimizer with schedules |
| **Checkpoint management** | `train.py:341-387` (Jet), `train.py:563-606` (JetFormer) | Save/restore training state |
| **Evaluation** | `train.py:398-423` (Jet), `train.py:614-796` (JetFormer) | Run validation during training |

### Distributed Training Configuration

```python
# Mesh configuration (data and model parallelism)
config.mesh = [("data", 16), ("fsdp", -1)]

# Sharding rules (logical to physical axis mapping)
config.sharding_rules = [("act_batch", "data")]

# Sharding strategy (parameter distribution)
config.sharding_strategy = [(".*", "fsdp(axis='fsdp')")]
```

**Sources:**
- [big_vision/trainers/proj/jet/train.py:127-150]()
- [big_vision/trainers/proj/jetformer/train.py:127-147]()
- [big_vision/configs/proj/jet/imagenet64.py:73-75]()

### Evaluation Modes

**Jet Evaluators:**
- `loss`: Compute bits-per-dimension on validation split

**JetFormer Evaluators:**
- `validation`: Compute NLL metrics without training
- `sample_images`: Generate images from text prompts
- `sample_text`: Generate captions from images
- `score_captions`: Rank multiple captions for images (retrieval)
- `image_representation`: Extract pooled features from images

**Sources:**
- [big_vision/trainers/proj/jet/train.py:398-413]()
- [big_vision/trainers/proj/jetformer/train.py:614-758]()
- [big_vision/trainers/proj/jetformer/train.py:761-775]()

---

# Page: Jet: Normalizing Flow

# Jet: Normalizing Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/proj/jet/imagenet64.py](big_vision/configs/proj/jet/imagenet64.py)
- [big_vision/models/proj/jet/jet.py](big_vision/models/proj/jet/jet.py)
- [big_vision/trainers/proj/jet/train.py](big_vision/trainers/proj/jet/train.py)

</details>



This document describes the Jet normalizing flow model, a transformer-based generative model for image generation. Jet uses a sequence of invertible coupling layers that alternate between channel-wise and spatial transformations, with each coupling parameterized by Vision Transformer (ViT) blocks.

For multimodal generation capabilities that build on Jet, see [JetFormer: Multimodal Generation](#4.2). For general information about the preprocessing pipeline used in Jet training, see [Preprocessing Pipeline](#2.4).

## Overview

Jet is a normalizing flow model that learns a bijective mapping between images and a simple prior distribution (typically Gaussian). The model consists of stacked coupling layers that use transformer blocks to parameterize affine transformations. Key characteristics:

- **Invertibility**: Both forward (image → latent) and inverse (latent → image) directions are supported
- **Transformer-based**: Uses ViT encoder blocks within coupling layers
- **Flexible coupling patterns**: Supports channel-wise and spatial coupling strategies
- **Conditional generation**: Optional label conditioning via cross-attention
- **Bits-per-dim objective**: Trains using negative log-likelihood with Jacobian determinant

Sources: [big_vision/models/proj/jet/jet.py:15-18]()

## Architecture Components

### Model Hierarchy

```mermaid
graph TB
    subgraph "Model Class"
        Model["Model<br/>(jet.py)"]
    end
    
    subgraph "Coupling Layer Stack"
        CouplingBlock["Coupling<br/>(nn.scan over depth)"]
        Forward["forward()<br/>image → latent"]
        Inverse["inverse()<br/>latent → image"]
    end
    
    subgraph "Single Coupling Layer"
        Coupling["Coupling"]
        Split["split<br/>(channel or spatial)"]
        DNN["DNN"]
        Affine["Affine Transform<br/>x2 = (x2 + bias) * scale"]
        Merge["merge"]
    end
    
    subgraph "DNN Block"
        DNNClass["DNN<br/>(ViT-based)"]
        InitProj["init_proj<br/>(Dense)"]
        PosEmb["posemb<br/>(learned)"]
        CrossAttn["Cross Attention<br/>(optional, for context)"]
        ViTEncoder["vit.Encoder<br/>(depth layers)"]
        FinalProj["final_proj<br/>(→ bias, scale)"]
    end
    
    Model --> CouplingBlock
    CouplingBlock --> Forward
    CouplingBlock --> Inverse
    Forward --> Coupling
    Inverse --> Coupling
    
    Coupling --> Split
    Split --> DNN
    DNN --> Affine
    Affine --> Merge
    
    DNN --> DNNClass
    DNNClass --> InitProj
    InitProj --> PosEmb
    PosEmb --> CrossAttn
    CrossAttn --> ViTEncoder
    ViTEncoder --> FinalProj
```

Sources: [big_vision/models/proj/jet/jet.py:34-262]()

### DNN Block

The `DNN` class is the core non-invertible compute block used within coupling layers. It processes half of the split input to produce parameters for the affine transformation.

**Structure**:
1. **Initial Projection**: Maps input to embedding dimension via `nn.Dense`
2. **Positional Embeddings**: Learned position-specific parameters added to embeddings
3. **Optional Cross-Attention**: If `context` is provided, applies multi-head attention where input queries attend to context
4. **ViT Encoder**: Stack of transformer blocks (`vit.Encoder`) with configurable depth
5. **Final Projection**: Projects to `2 × out_dim` and splits into bias and scale parameters

**Key Parameters**:
- `depth`: Number of transformer layers (default: 1)
- `emb_dim`: Embedding dimension (default: 256)
- `num_heads`: Number of attention heads (default: 4)

The scale output is passed through sigmoid and scaled by `scale_factor` to ensure stable gradients.

Sources: [big_vision/models/proj/jet/jet.py:34-65]()

### Coupling Layer

The `Coupling` class implements invertible coupling transformations that can operate in two modes: channel-wise and spatial.

```mermaid
graph LR
    subgraph "Channel Coupling"
        X1["x"]
        Split1["split_channels<br/>(via channel_proj)"]
        X1a["x1"]
        X1b["x2"]
        DNN1["DNN(x1)"]
        Params1["bias, scale"]
        Transform1["x2' = (x2 + bias) * scale"]
        Merge1["merge_channels"]
        Out1["x'"]
        
        X1 --> Split1
        Split1 --> X1a
        Split1 --> X1b
        X1a --> DNN1
        DNN1 --> Params1
        X1b --> Transform1
        Params1 --> Transform1
        X1a --> Merge1
        Transform1 --> Merge1
        Merge1 --> Out1
    end
```

```mermaid
graph LR
    subgraph "Spatial Coupling"
        X2["x"]
        Split2["split_spatial<br/>(via spatial_proj)"]
        X2a["x1"]
        X2b["x2"]
        DNN2["DNN(x1)"]
        Params2["bias, scale"]
        Transform2["x2' = (x2 + bias) * scale"]
        Merge2["merge_spatial"]
        Out2["x'"]
        
        X2 --> Split2
        Split2 --> X2a
        Split2 --> X2b
        X2a --> DNN2
        DNN2 --> Params2
        X2b --> Transform2
        Params2 --> Transform2
        X2a --> Merge2
        Transform2 --> Merge2
        Merge2 --> Out2
    end
```

**Channel-wise Coupling**:
- Applies projection via `channel_proj` matrix: `x @ channel_proj`
- Splits along channel dimension
- Transforms second half using DNN output from first half
- Inverse projection: `x @ channel_proj.T`

**Spatial Coupling**:
- Applies projection via `spatial_proj` matrix: different token selection
- Splits along token (spatial) dimension
- Includes depth-to-space reshape to maintain consistent output shape
- Inverse uses transposed projection

Both forward and inverse directions compute the same DNN outputs but apply transformations differently:
- **Forward**: `x2_new = (x2 + bias) * scale`
- **Inverse**: `x2_new = (x2 / scale) - bias`

The log determinant of the Jacobian is tracked for density estimation:
- **Forward**: `sum(log_sigmoid(raw_scale) + log(scale_factor))`
- **Inverse**: Negation of forward log determinant

Sources: [big_vision/models/proj/jet/jet.py:68-148]()

### Model Class

The `Model` class orchestrates the complete normalizing flow by stacking coupling layers.

**Configuration Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `depth` | int | 2 | Number of coupling layers |
| `block_depth` | int | 1 | Depth of DNN ViT encoder per coupling |
| `emb_dim` | int | 256 | Embedding dimension in DNN |
| `num_heads` | int | 4 | Number of attention heads |
| `scale_factor` | float | 2.0 | Scaling factor for affine transformations |
| `ps` | int | 4 | Patch size for image patchification |
| `channels_coupling_projs` | Sequence[str] | `("random",)` | Channel projection types |
| `spatial_coupling_projs` | Sequence[str] | `("checkerboard", "checkerboard-inv")` | Spatial projection types |
| `kinds` | Sequence[str] | `("channels", "channels", "spatial")` | Sequence of coupling types |

**Data Flow**:

```mermaid
graph TB
    Input["Image<br/>[B, H, W, C]"]
    Patchify["einops.rearrange<br/>→ [B, N, P²C]<br/>N = (H/ps) × (W/ps)"]
    Scan["nn.scan over couplings<br/>(depth iterations)"]
    Unpatchify["einops.rearrange<br/>→ [B, H, W, C]"]
    Output["Latent / Reconstructed"]
    
    Input --> Patchify
    Patchify --> Scan
    Scan --> Unpatchify
    Unpatchify --> Output
    
    subgraph "Per-Coupling Iteration"
        Kind["Select kind<br/>(channel or spatial)"]
        Proj["Select projection<br/>(c_proj or s_proj)"]
        Apply["Coupling.forward/inverse<br/>(with context)"]
        LogDet["Accumulate log_det"]
        
        Kind --> Proj
        Proj --> Apply
        Apply --> LogDet
    end
    
    Scan -.contains.- Kind
```

**Patchification**: Images are divided into non-overlapping patches of size `ps × ps`. Each patch is flattened, converting an image of shape `[B, H, W, C]` to tokens `[B, (H/ps)×(W/ps), ps²×C]`.

**Coupling Sequence**: The `kinds` parameter defines the coupling pattern. For example, `("channels", "channels", "spatial")` creates three couplings that alternate between operating on channel dimensions and spatial (token) dimensions. Specific projection patterns are drawn cyclically from `channels_coupling_projs` and `spatial_coupling_projs`.

**Scan Implementation**: Uses `nn.scan` to efficiently apply coupling layers with:
- `variable_axes={"params": 0}`: Parameters for each layer stored in stacked array
- `split_rngs={"params": True}`: Different random keys per layer
- `reverse=True` for inverse pass: Applies couplings in reverse order

Sources: [big_vision/models/proj/jet/jet.py:150-262]()

## Coupling Projections

Coupling projections define how the input is split between the unchanged part and the transformed part. These are **frozen** (non-trainable) permutation matrices.

### Channel Projections

Channel projections permute the flattened patch features (of size `ps² × C`).

**Types**:
- `"random"`: Random permutation matrix initialized once via `jax.random.permutation`

Implementation creates a `[depth, c, c]` matrix where each `[c, c]` slice is a permutation:
```python
# Simplified from get_channels_coupling_init
p = jax.random.permutation(key, c)  # Random ordering
w[i, p, jnp.arange(c)] = 1.0  # One-hot rows
```

The projection splits channels by `jnp.einsum("ntk,km->ntm", x, channel_proj)`, then splits the result in half.

Sources: [big_vision/models/proj/jet/jet.py:265-283]()

### Spatial Projections

Spatial projections permute tokens (spatial positions) in the sequence.

**Types**:

| Type | Description | Pattern |
|------|-------------|---------|
| `"checkerboard"` | Alternating spatial pattern like a checkerboard | Positions where `(row + col) % 2 == 0` |
| `"checkerboard-inv"` | Inverse of checkerboard | Positions where `(row + col) % 2 == 1` |
| `"vstripes"` | Vertical stripes | Even/odd column indices |
| `"vstripes-inv"` | Inverse vertical stripes | Odd/even column indices |
| `"hstripes"` | Horizontal stripes | Even/odd row indices |
| `"hstripes-inv"` | Inverse horizontal stripes | Odd/even row indices |

Implementation creates a `[depth, n, n]` binary matrix where each `[n, n]` slice splits the `n` tokens into two groups:

```python
# Example for checkerboard pattern
vals = jnp.arange(n).reshape([nh, nw]) + jnp.arange(nh).reshape([nh, 1])
idx1 = jnp.where((vals.flatten() % 2) == 0)[0]  # First half positions
idx2 = jnp.where((vals.flatten() % 2) == 1)[0]  # Second half positions
w[i, idx1, jnp.arange(n//2)] = 1
w[i, idx2, jnp.arange(n//2, n)] = 1
```

The `"-inv"` suffix swaps which group is untransformed vs transformed.

Sources: [big_vision/models/proj/jet/jet.py:286-318]()

## Training

### Training Loop

The Jet training loop is specialized for normalizing flows and differs from the standard `train.py`.

**Key Differences**:
1. **Dequantization**: Adds uniform noise to discrete pixel values
2. **Bits-per-dim loss**: Uses distrax to compute negative log-likelihood
3. **Conditional dropout**: Randomly drops context labels during training
4. **Custom update function**: Computes both NLL and log determinant

```mermaid
graph TB
    Batch["batch<br/>{image, label}"]
    Dequant["Dequantization<br/>image + Uniform(0, 1/127.5)"]
    Context["Context Dropout<br/>label × (1 - dropout)"]
    Forward["model.forward()<br/>→ logits, logdet"]
    BPD["bits_per_dim()<br/>NLL + logdet"]
    Grad["jax.value_and_grad"]
    Update["optax.apply_updates"]
    
    Batch --> Dequant
    Batch --> Context
    Dequant --> Forward
    Context --> Forward
    Forward --> BPD
    BPD --> Grad
    Grad --> Update
```

**Update Function** (simplified):

1. **Fold in RNG**: `rng = jax.random.fold_in(rng, step_count)` ensures different noise per step
2. **Add uniform noise**: `images = batch["image"] + jax.random.uniform(..., maxval=1.0/127.5)`
3. **Context dropout**: `context = batch["label"][:, None] * (~drop)` where `drop` is sampled per batch
4. **Forward pass**: `logits, logdet = model.apply(..., images, context=context)`
5. **Compute loss**: `bits = (nll - logdet) / (log(2) * dim_count)`
6. **Gradient step**: Standard optax update

Sources: [big_vision/trainers/proj/jet/train.py:272-333]()

### Bits-Per-Dim Loss

The loss function measures how many bits are needed to encode each dimension of the data under the learned distribution.

```python
def _bits_per_dim(logits, logdet, dim_count, reduce=True):
    normal = distrax.Normal(0.0, 1.0)
    nll = -normal.log_prob(logits)  # Negative log-likelihood under N(0, 1)
    nll = jnp.sum(nll + np.log(127.5), axis=range(1, nll.ndim))
    
    bits = nll - logdet  # Adjust for change of variables
    normalizer = np.log(2) * dim_count
    
    return (reduce_fn(bits) / normalizer,
            reduce_fn(nll) / normalizer,
            reduce_fn(logdet) / normalizer)
```

**Components**:
- **NLL**: Negative log-probability of latent `logits` under standard normal prior
- **+log(127.5)**: Adjusts for the scaling of pixel values from [0, 255] to [-1, 1]
- **logdet**: Log determinant of the Jacobian, accounting for volume change
- **Normalization**: Divides by `log(2) × dim_count` to get bits per dimension

Lower bits-per-dim indicates better model fit.

Sources: [big_vision/trainers/proj/jet/train.py:272-285]()

### Configuration Example

The ImageNet64 configuration demonstrates a production setup:

```python
config.model = dict(
    depth=32,              # 32 coupling layers
    block_depth=2,         # 2 ViT layers per coupling
    emb_dim=512,          # 512-dim embeddings
    num_heads=8,          # 8 attention heads
    kinds=('channels', 'channels', 'channels', 'channels', 'spatial'),
    channels_coupling_projs=('random',),
    spatial_coupling_projs=('checkerboard', 'checkerboard-inv',
                             'vstripes', 'vstripes-inv',
                             'hstripes', 'hstripes-inv')
)

config.optax_name = 'scale_by_adam'
config.optax = dict(mu_dtype='bfloat16', b2=0.95)
config.lr = 3e-4
config.schedule = [
    ('.*FREEZE_ME.*', None),  # Freeze coupling projections
    ('.*', dict(decay_type='cosine', warmup_percent=0.1)),
]
```

**Important**: Coupling projection parameters (marked with `"FREEZE_ME"` suffix) must remain frozen during training as they define the coupling structure.

Sources: [big_vision/configs/proj/jet/imagenet64.py:26-107]()

## Inference and Generation

### Forward Pass (Encoding)

```python
# Convert image to latent representation
logits, logdet = model.apply(
    {"params": params},
    images,
    context=labels,  # Optional conditioning
    method=model.forward
)
```

The forward pass:
1. Patchifies the image
2. Applies coupling layers sequentially
3. Unpatchifies to image shape
4. Returns latent `logits` (transformed data) and `logdet` (for likelihood computation)

### Inverse Pass (Generation)

```python
# Generate image from latent (typically sampled from N(0, 1))
latent = jax.random.normal(key, shape=(batch_size, height, width, channels))
generated_image, logdet = model.apply(
    {"params": params},
    latent,
    context=labels,  # Optional conditioning
    method=model.inverse
)
```

The inverse pass:
1. Patchifies the latent
2. Applies coupling layers in **reverse order** with **inverse transformations**
3. Unpatchifies to image shape
4. Returns generated image and negative log determinant

Sources: [big_vision/models/proj/jet/jet.py:232-262](), [big_vision/trainers/proj/jet/train.py:398-409]()

## Evaluation

The training loop evaluates using bits-per-dim on validation data:

```python
def eval_loss_fn(train_state, batch):
    noise = jax.lax.rng_uniform(0.0, 1.0, batch["image"].shape) / 127.5
    logits, logdet = model.apply(
        {"params": train_state["params"]},
        batch["image"] + noise,
        context=batch["label"][:, None] if "label" in batch else None,
        method=model.forward)
    bits, nll, logdet = _bits_per_dim(
        logits, logdet,
        np.prod(batch["image"].shape[1:]),
        reduce=False)
    return {"bits": bits, "nll": nll, "logdet": logdet}
```

Evaluation metrics:
- **bits**: Final bits-per-dim (lower is better)
- **nll**: Negative log-likelihood component
- **logdet**: Log determinant component

Typical ImageNet64 results:
- 32 couplings, depth 2: ~3.72 bpd
- 64 couplings, depth 5: ~3.66 bpd

Sources: [big_vision/trainers/proj/jet/train.py:398-409](), [big_vision/configs/proj/jet/imagenet64.py:18-20]()

## Checkpoint Management

Jet uses the standard big_vision checkpoint system with special handling for frozen parameters.

**Loading Checkpoints**:

```python
def load(init_params, init_file, model_params=None, dont_load=()):
    ckpt_params = flax.core.unfreeze(utils.load_params(init_file))
    if init_params is not None:
        ckpt_params = common.merge_params(ckpt_params, init_params, dont_load)
    return ckpt_params
```

The `load` function supports:
- Loading pretrained weights from `init_file`
- Merging with initialized parameters
- Selective parameter exclusion via `dont_load` patterns

**Saving Checkpoints**:

Checkpoints include:
- `params`: Model parameters
- `opt`: Optimizer state
- `chrono`: Training progress metadata (step, epoch, etc.)

The training loop uses `GlobalAsyncCheckpointManager` for efficient multi-host checkpoint writing.

Sources: [big_vision/models/proj/jet/jet.py:321-333](), [big_vision/trainers/proj/jet/train.py:352-387](), [big_vision/trainers/proj/jet/train.py:481-500]()

---

# Page: JetFormer: Multimodal Generation

# JetFormer: Multimodal Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/models/proj/jetformer/jetformer.py](big_vision/models/proj/jetformer/jetformer.py)
- [big_vision/models/proj/jetformer/patch_pca.py](big_vision/models/proj/jetformer/patch_pca.py)
- [big_vision/trainers/proj/jetformer/predict_fns.py](big_vision/trainers/proj/jetformer/predict_fns.py)
- [big_vision/trainers/proj/jetformer/train.py](big_vision/trainers/proj/jetformer/train.py)

</details>



## Purpose and Scope

This page describes the **JetFormer** architecture, a multimodal generative model that jointly models images and text using a transformer-based approach. JetFormer can generate images conditioned on text prompts and generate text conditioned on images, supporting bidirectional generation tasks.

JetFormer distinguishes itself by:
- Using **Patch PCA** instead of a VAE for image encoding ([proj/jetformer/patch_pca.py]())
- Employing an optional **adaptor network** (normalizing flow) to transform latent representations
- Modeling continuous image tokens with **mixture of Gaussians** distributions
- Supporting **bidirectional training** where either modality can be the prefix
- Enabling **classifier-free guidance** (CFG) during inference

For information about the base normalizing flow architecture that inspired JetFormer, see [Jet: Normalizing Flow](#4.1). For general training workflows, see [Training and Evaluation Workflows](#5).

---

## Architecture Overview

JetFormer consists of several key components that transform images and text into a unified latent space for joint modeling.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Image Path"
        RawImage["Raw Image<br/>[B, H, W, 3]"]
        PatchPCA["patch_pca.Model<br/>PCA encoding"]
        ImageLatents["Image Latents<br/>[B, N_patches, D]"]
        Adaptor["adaptor.Model<br/>(Optional NVP)"]
        TransformedLatents["Transformed Latents<br/>[B, N_patches, D]"]
    end
    
    subgraph "Text Path"
        RawText["Text Tokens<br/>[B, L]"]
        TextEmbed["text_emb<br/>nn.Embed"]
        TextEmbedded["Text Embeddings<br/>[B, L, E]"]
    end
    
    subgraph "Joint Modeling"
        Concat["embed_image_and_text<br/>Concatenate with special tokens"]
        Backbone["GemmaBackbone<br/>Transformer decoder"]
        Prelogits["Pre-logits<br/>[B, SeqLen, E]"]
    end
    
    subgraph "Output Heads"
        TextLogits["text_logits<br/>Categorical distribution"]
        ImageLogits["img_logits<br/>Mixture of Gaussians"]
    end
    
    RawImage --> PatchPCA
    PatchPCA --> ImageLatents
    ImageLatents --> Adaptor
    Adaptor --> TransformedLatents
    
    RawText --> TextEmbed
    TextEmbed --> TextEmbedded
    
    TransformedLatents --> Concat
    TextEmbedded --> Concat
    Concat --> Backbone
    Backbone --> Prelogits
    
    Prelogits --> TextLogits
    Prelogits --> ImageLogits
    
    style PatchPCA fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Adaptor fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Backbone fill:#e8f4f8,stroke:#333,stroke-width:2px
```

**Sources:** [big_vision/models/proj/jetformer/jetformer.py:220-642](), [big_vision/trainers/proj/jetformer/train.py:186-267]()

### Core Components Mapping

| Component | Class/Function | File | Purpose |
|-----------|---------------|------|---------|
| **Model** | `Model` | [jetformer.py:220-642]() | Main multimodal transformer |
| **Backbone** | `GemmaBackbone` | [jetformer.py:93-217]() | Gemma-based decoder |
| **Block** | `GemmaBlock` | [jetformer.py:73-90]() | Individual transformer layer |
| **Patch PCA** | `patch_pca.Model` | [patch_pca.py:44-159]() | Image encoder |
| **Adaptor** | NVP model | [train.py:211-218]() | Optional normalizing flow |
| **Encoding** | `encode_images` | [predict_fns.py:27-40]() | Image encoding pipeline |
| **Decoding** | `decode_images` | [predict_fns.py:43-52]() | Image decoding pipeline |

**Sources:** [big_vision/models/proj/jetformer/jetformer.py:1-657](), [big_vision/trainers/proj/jetformer/predict_fns.py:1-298]()

---

## Image Encoding: Patch PCA

Instead of using a learned VAE, JetFormer uses **Patch PCA** to encode images into latent representations. This approach is deterministic and requires no trainable parameters for encoding.

### Patch PCA Process

```mermaid
graph LR
    subgraph "Encoding Pipeline"
        Input["Input Image<br/>[B, H, W, 3]<br/>Range: [-1, 1]"]
        Flatten["_flatten_images<br/>Divide into patches"]
        Patches["Flattened Patches<br/>[B, N, P*P*3]"]
        PCATransform["PCA Transform<br/>X @ components.T"]
        Centered["Center + Scale"]
        Latents["PCA Latents<br/>[B, N, D]"]
        Noise["Reparametrize<br/>(optional noise)"]
        Final["Final Latents<br/>[B, N, D]"]
    end
    
    Input --> Flatten
    Flatten --> Patches
    Patches --> PCATransform
    PCATransform --> Centered
    Centered --> Latents
    Latents --> Noise
    Noise --> Final
```

**Sources:** [big_vision/models/proj/jetformer/patch_pca.py:85-131]()

### Key Configuration Parameters

The Patch PCA model is configured with the following parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `pca_init_file` | str | Path to pre-trained PCA parameters |
| `codeword_dim` | int | Dimensionality of PCA latents |
| `input_size` | Sequence[int] | Image dimensions (e.g., `[256, 256]`) |
| `patch_size` | Sequence[int] | Patch dimensions (e.g., `[16, 16]`) |
| `whiten` | bool | Whether to whiten latents |
| `noise_std` | float | Std dev for VAE-like reparametrization |
| `depth_to_seq` | int | Convert depth to sequence dimension |

**Sources:** [big_vision/models/proj/jetformer/patch_pca.py:44-60]()

### Encoding Implementation

The encoding process follows these steps:

1. **Flatten images** into patches: [patch_pca.py:70-75]()
   ```
   patches = einops.rearrange(x, "b (h p) (w q) c -> b (h w) (p q c)", ...)
   ```

2. **Apply PCA transformation**: [patch_pca.py:102-109]()
   ```
   x_emb = x @ components.T - mean @ components.T
   if whiten:
       x_emb /= sqrt(explained_variance)
   ```

3. **Optional depth-to-sequence rearrangement**: [patch_pca.py:111-113]()

4. **Add Gaussian noise** (VAE-like reparametrization): [patch_pca.py:115-131]()

The decoder reverses this process to reconstruct images: [patch_pca.py:133-158]()

**Sources:** [big_vision/models/proj/jetformer/patch_pca.py:85-158]()

---

## Adaptor Network (Optional)

The adaptor is an optional **normalizing flow** (typically a coupling network) that transforms PCA latents into a new latent space. This component is invertible, allowing bidirectional transformations.

### Adaptor Data Flow

```mermaid
graph TB
    subgraph "Forward (Encoding)"
        PCALatents["PCA Latents<br/>[B, N, D]"]
        Unflatten1["unflatten_latents<br/>[B, sqrt(N), sqrt(N), D]"]
        Forward["adaptor.forward<br/>Invertible transformation"]
        Flatten1["flatten_latents<br/>[B, N, D]"]
        TransformedLatents["Transformed Latents<br/>[B, N, D]"]
        LogDet["sum_log_det<br/>For loss computation"]
    end
    
    subgraph "Inverse (Decoding)"
        SampledLatents["Sampled Latents<br/>[B, N, D]"]
        Unflatten2["unflatten_latents"]
        Inverse["adaptor.inverse<br/>Reverse transformation"]
        Flatten2["flatten_latents"]
        ReconstructedPCA["Reconstructed PCA Latents"]
    end
    
    PCALatents --> Unflatten1
    Unflatten1 --> Forward
    Forward --> Flatten1
    Flatten1 --> TransformedLatents
    Forward --> LogDet
    
    SampledLatents --> Unflatten2
    Unflatten2 --> Inverse
    Inverse --> Flatten2
    Flatten2 --> ReconstructedPCA
    
    style Forward fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Inverse fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [big_vision/trainers/proj/jetformer/train.py:219-227](), [big_vision/trainers/proj/jetformer/predict_fns.py:43-52]()

### Adaptor Application

The adaptor is applied in the training loop: [train.py:373-378]()

```
if adaptor is not None:
    image_tokens, sum_log_det = adaptor_apply(
        params["params_adaptor"], image_tokens)
else:
    sum_log_det = jnp.zeros((images.shape[0],))
```

The `sum_log_det` term is used to adjust the loss computation, accounting for the change of variables introduced by the normalizing flow: [train.py:454-457]()

**Sources:** [big_vision/trainers/proj/jetformer/train.py:373-378](), [big_vision/trainers/proj/jetformer/predict_fns.py:27-52]()

---

## Transformer Backbone: GemmaBackbone

JetFormer uses a **Gemma-based transformer decoder** as its core architecture. The backbone processes sequences of embedded image and text tokens.

### GemmaBackbone Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        Input["Embedded Tokens<br/>[B, SeqLen, E]"]
        Positions["positions<br/>[B, SeqLen]"]
        AttentionMask["attn_mask<br/>[B, 1, SeqLen, CacheSize]"]
    end
    
    subgraph "Transformer Layers"
        Layer0["GemmaBlock 0<br/>Attention + FFN"]
        Layer1["GemmaBlock 1<br/>Attention + FFN"]
        LayerN["GemmaBlock N<br/>Attention + FFN"]
    end
    
    subgraph "Output Processing"
        FinalNorm["RMSNorm<br/>final_norm"]
        PreLogits["Pre-logits<br/>[B, SeqLen, E]"]
        Outputs["Intermediate Outputs<br/>block00_rep, ..., encoded, pre_logits"]
    end
    
    Input --> Layer0
    Positions --> Layer0
    AttentionMask --> Layer0
    Layer0 --> Layer1
    Layer1 --> LayerN
    LayerN --> FinalNorm
    FinalNorm --> PreLogits
    PreLogits --> Outputs
    
    style Layer0 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FinalNorm fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [big_vision/models/proj/jetformer/jetformer.py:93-217]()

### Key Backbone Features

1. **KV-Cache Support**: The backbone supports efficient autoregressive decoding with key-value caching: [jetformer.py:323-374]()

2. **Scan Implementation**: Can use `nn.scan` to reduce memory usage during compilation: [jetformer.py:180-198]()

3. **Remat Policy**: Supports gradient checkpointing with configurable policies: [jetformer.py:155-163]()

4. **Intermediate Outputs**: Collects outputs from each layer for potential auxiliary losses or analysis: [jetformer.py:88-90](), [jetformer.py:199-212]()

### GemmaBlock Implementation

Each transformer block consists of:
- **Pre-attention normalization** (RMSNorm)
- **Multi-head attention** with query pre-attention normalization
- **Pre-FFN normalization** (RMSNorm)
- **MLP/FFN** layers
- **Dropout** (optional)
- **Residual connections**

**Sources:** [big_vision/models/proj/jetformer/jetformer.py:73-90](), [big_vision/models/ppp/gemma.py]()

---

## Training Process

JetFormer training supports **bidirectional generation**, where either text or images can serve as the conditioning prefix.

### Training Data Flow

```mermaid
graph TB
    subgraph "Input Preparation"
        Batch["Training Batch<br/>text, image, masks"]
        OrderSample["Sample text_first_mask<br/>Bernoulli(text_prefix_prob)"]
        OptionalNoise["Optional RGB Noise<br/>noise_scale * N(0,1)"]
    end
    
    subgraph "Encoding"
        EncodeImage["patch_pca_encode<br/>+ reparametrize"]
        ApplyAdaptor["adaptor_apply<br/>(if available)"]
        LatentNoise["Add latent_noise_dim<br/>(optional)"]
        InputNoise["Add input_noise_std<br/>(optional)"]
    end
    
    subgraph "Forward Pass"
        Embed["embed_image_and_text<br/>Concatenate sequences"]
        DropLabels["Apply drop_prefix<br/>(for CFG training)"]
        Forward["model.apply<br/>Transformer forward"]
        Distributions["pmf (text)<br/>pdf (image)"]
    end
    
    subgraph "Loss Computation"
        TextNLL["Text NLL<br/>-log_prob(text)"]
        ImageNLL["Image NLL<br/>-log_prob(image_tokens)"]
        LogDet["LogDet Adjustment<br/>(from adaptor)"]
        TotalLoss["Total Loss<br/>Weighted combination"]
    end
    
    Batch --> OrderSample
    OrderSample --> OptionalNoise
    OptionalNoise --> EncodeImage
    EncodeImage --> ApplyAdaptor
    ApplyAdaptor --> LatentNoise
    LatentNoise --> InputNoise
    InputNoise --> Embed
    Embed --> DropLabels
    DropLabels --> Forward
    Forward --> Distributions
    Distributions --> TextNLL
    Distributions --> ImageNLL
    ApplyAdaptor --> LogDet
    TextNLL --> TotalLoss
    ImageNLL --> TotalLoss
    LogDet --> TotalLoss
    
    style Forward fill:#e8f4f8,stroke:#333,stroke-width:2px
    style TotalLoss fill:#f9e8e8,stroke:#333,stroke-width:2px
```

**Sources:** [big_vision/trainers/proj/jetformer/train.py:344-502]()

### Bidirectional Training

JetFormer randomly samples whether text or image comes first for each example: [train.py:356-357]()

```
text_first_mask = jax.random.bernoulli(
    rng_order, config.get("text_prefix_prob", 0.5), (batch_size,))
```

This creates two training scenarios:
1. **Text → Image**: Text is the prefix, model generates image latents
2. **Image → Text**: Image is the prefix, model generates text tokens

The sequences are arranged differently based on `text_first_mask`: [jetformer.py:544-562]()
- Text first: `[BOS, text, BOI, image]`
- Image first: `[BOI, image, BOS, text]`

**Sources:** [big_vision/trainers/proj/jetformer/train.py:356-357](), [big_vision/models/proj/jetformer/jetformer.py:501-591]()

### Training Augmentations

Several augmentation techniques improve robustness:

1. **RGB Noise**: Add Gaussian noise to input images (in uint8 space): [train.py:359-370]()
   - Noise scale follows cosine schedule
   - Optional: skip noise when image is prefix

2. **Input Noise**: Add noise to latent inputs during teacher forcing: [train.py:389-401]()
   - Makes autoregressive sampling more robust
   - Only applied during training

3. **Label Dropping**: Randomly drop conditioning prefix for CFG: [train.py:405-411]()
   - Controlled by `drop_labels_probability`
   - Enables classifier-free guidance at inference time

**Sources:** [big_vision/trainers/proj/jetformer/train.py:359-420]()

### Loss Computation

The loss function combines text and image negative log-likelihoods: [train.py:442-502]()

#### Text Loss
```
nll_txt = -log_prob(text)  # [BS, TXT_LEN]
nll_txt = mean(nll_txt, where=text_loss)
```

#### Image Loss
The image loss accounts for:
- **Token-level NLL**: From mixture of Gaussians: [train.py:449-452]()
- **LogDet adjustment**: From adaptor transformation: [train.py:454-457]()
- **Noise dimensions**: If using `latent_noise_dim`: [train.py:380-387]()

Final image loss (in bits per subpixel):
```
nll_image = nll_image_tokens - logdet
```

#### Combined Loss
The losses are combined based on whether prefix loss is included: [train.py:478-499]()

```
loss = (mean(nll_txt, where=valid_txt_nll) * text_w
        + mean(nll_image, where=valid_img_nll))
```

**Sources:** [big_vision/trainers/proj/jetformer/train.py:442-502]()

---

## Inference and Sampling

JetFormer supports autoregressive sampling with KV-cache for efficient generation.

### Image Generation Pipeline

```mermaid
graph TB
    subgraph "Prefill Phase"
        TextInput["Text Prompt<br/>[B, L]"]
        EmbedText["text_emb<br/>Embed tokens"]
        ZeroLenImage["Empty Image Sequence<br/>[B, 0, D]"]
        CombineInputs["embed_image_and_text<br/>Format: [BOS, text, BOI]"]
        PrefillCache["prefill_cache<br/>Initialize KV-cache"]
        FirstToken["Sample First Token<br/>_sample_prelogits"]
    end
    
    subgraph "Autoregressive Loop"
        LoopState["Loop State<br/>out_tokens, out_logp"]
        ExtendCache["extend_cache<br/>Update KV-cache"]
        SampleToken["_sample_prelogits<br/>Sample next token"]
        UpdateState["Update out_tokens<br/>Dynamic slice"]
    end
    
    subgraph "Post-Processing"
        ImageTokens["Sampled Image Latents<br/>[B, N, D]"]
        AddNoise["Add noise_dim<br/>(if configured)"]
        AdaptorInverse["adaptor.inverse<br/>(if available)"]
        PCAdecode["patch_pca.decode<br/>Reconstruct image"]
        FinalImage["Generated Image<br/>[B, H, W, 3]"]
    end
    
    TextInput --> EmbedText
    EmbedText --> CombineInputs
    ZeroLenImage --> CombineInputs
    CombineInputs --> PrefillCache
    PrefillCache --> FirstToken
    FirstToken --> LoopState
    
    LoopState --> ExtendCache
    ExtendCache --> SampleToken
    SampleToken --> UpdateState
    UpdateState --> LoopState
    
    LoopState --> ImageTokens
    ImageTokens --> AddNoise
    AddNoise --> AdaptorInverse
    AdaptorInverse --> PCAdecode
    PCAdecode --> FinalImage
    
    style PrefillCache fill:#e8f4f8,stroke:#333,stroke-width:2px
    style ExtendCache fill:#e8f4f8,stroke:#333,stroke-width:2px
```

**Sources:** [big_vision/trainers/proj/jetformer/predict_fns.py:65-192]()

### Prefill and Cache Initialization

The prefill phase initializes the KV-cache with the text prompt: [jetformer.py:323-348]()

1. **Right-align inputs**: Use `right_align` to handle variable-length sequences: [jetformer.py:36-70]()
2. **Initialize cache variables**: Store `seq_len`, `cache_begin`, `cache_end`: [jetformer.py:336-339]()
3. **Run transformer**: Process all prefix tokens in parallel: [jetformer.py:345]()

### Autoregressive Loop

The generation loop uses `nn.scan` for efficient iteration: [predict_fns.py:161-180]()

```python
def loop_step(model, state, xs):
    x = model.img_emb(state["last_tokens"])
    prelogits = model.extend_cache(x)  # Single-token forward pass
    tokens, logp = _sample_prelogits(model, prelogits)
    # Update state with new tokens...
    return state, None

xs = jnp.arange(1, decode_len)
state, _ = nn.scan(loop_step, ...)(model, state, xs)
```

**Sources:** [big_vision/trainers/proj/jetformer/predict_fns.py:161-181]()

### Classifier-Free Guidance (CFG)

CFG improves generation quality by combining conditional and unconditional predictions: [predict_fns.py:73-100]()

1. **Duplicate inputs**: Create conditional and unconditional versions: [predict_fns.py:115-121]()
   ```
   drop_prefix = jnp.tile(jnp.array([False, True]), text.shape[0])
   text = jnp.repeat(text, 2, axis=0)
   ```

2. **Sample with CFG density**: Combine distributions: [predict_fns.py:86-100]()
   ```
   pdf = parallel_decode.CFGDensity(
       pdf_cond, pdf_uncond, w=cfg_weight, rng=rng)
   samples = pdf.sample(seed=rng)
   ```

**Sources:** [big_vision/trainers/proj/jetformer/predict_fns.py:65-100]()

### Temperature Control

JetFormer supports separate temperature parameters for different aspects: [predict_fns.py:631-632]()

- `temperature`: Applied to mixture scales (variance)
- `temperature_probs`: Applied to mixture weights (categorical distribution)

These are applied in `get_pdf`: [jetformer.py:398-430]()

**Sources:** [big_vision/trainers/proj/jetformer/predict_fns.py:631-632](), [big_vision/models/proj/jetformer/jetformer.py:380-446]()

### Text Generation Pipeline

Text generation follows a similar pattern but with discrete token sampling: [predict_fns.py:195-297]()

1. **Encode image**: Use `encode_images` to get latents: [predict_fns.py:657-663]()
2. **Prefill cache**: With image tokens and optional text prefix
3. **Autoregressive loop**: Sample text tokens one at a time
4. **Temperature sampling**: Apply temperature to text logits: [predict_fns.py:206-212]()

**Sources:** [big_vision/trainers/proj/jetformer/predict_fns.py:195-297](), [big_vision/trainers/proj/jetformer/train.py:655-687]()

---

## Model Configuration

### Key Configuration Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `width` | int | - | Transformer embedding dimension |
| `depth` | int | - | Number of transformer layers |
| `num_heads` | int | - | Number of attention heads |
| `vocab_size` | int | 1000 | Text vocabulary size |
| `out_dim` | int | 32 | Dimension of image latents |
| `num_mixtures` | int | 4 | Number of Gaussian components |
| `multivariate` | bool | False | Use full covariance Gaussian |
| `bos_id` | int | - | Beginning-of-sequence token ID |
| `boi_id` | int | - | Beginning-of-image token ID |
| `text_prefix_prob` | float | 0.5 | Probability of text-first ordering |
| `drop_labels_probability` | float | 0.0 | Probability of dropping prefix (CFG) |
| `scan` | bool | False | Use scan for memory efficiency |
| `remat_policy` | str | "nothing_saveable" | Gradient checkpointing policy |
| `cache_dtype` | str | None | KV-cache dtype (e.g., "bfloat16") |

**Sources:** [big_vision/models/proj/jetformer/jetformer.py:220-260]()

### Training-Specific Configuration

| Parameter | Purpose |
|-----------|---------|
| `text_loss_weight` | Weight for text loss vs image loss |
| `loss_on_prefix` | Whether to compute loss on prefix tokens |
| `noise_scale` | RGB noise standard deviation (cosine schedule) |
| `input_noise_std` | Latent input noise during teacher forcing |
| `latent_noise_dim` | Extra noise dimensions in latent space |
| `stop_grad_nvp_prefix` | Stop gradients through adaptor for prefix |
| `ema_decay` | Exponential moving average decay rate |

**Sources:** [big_vision/trainers/proj/jetformer/train.py:478-522](), [big_vision/configs/proj/jetformer/]()

---

## Integration with Training Loop

The JetFormer trainer integrates with the big_vision framework: [train.py:71-887]()

### Update Function

The main training step is implemented in `update_fn`: [train.py:504-555]()

```python
@functools.partial(jax.jit, donate_argnums=(0,), ...)
def update_fn(train_state, rng, batch):
    # Compute loss and gradients
    (loss, metrics), grads = jax.value_and_grad(loss_fn, has_aux=True)(
        params, batch, rng_model, noise_scale=noise_scale)
    
    # Update parameters
    updates, opt = tx.update(grads, opt, params)
    params = optax.apply_updates(params, updates)
    
    # Update EMA (if configured)
    if ema_decay > 0.0:
        new_params_ema = jax.tree.map(
            lambda pe, p: ema_decay * pe + (1 - ema_decay) * p,
            train_state["params_ema"], params)
    
    return new_train_state, measurements
```

**Sources:** [big_vision/trainers/proj/jetformer/train.py:504-555]()

### Evaluators

JetFormer supports multiple evaluation modes: [train.py:614-775]()

| Evaluator | Function | Purpose |
|-----------|----------|---------|
| `validation` | `validation_fn` | Compute validation loss |
| `sample_images` | `sample_images_fn` | Generate images from text |
| `sample_text` | `sample_text` | Generate text from images |
| `score_captions` | `score_captions_fn` | Rank captions by likelihood |
| `image_representation` | `image_rep_fn` | Extract image representations |

**Sources:** [big_vision/trainers/proj/jetformer/train.py:614-775]()

---

## Summary

JetFormer is a sophisticated multimodal generation model that combines:

- **Patch PCA** for parameter-free image encoding
- **Optional adaptor** (normalizing flow) for latent space transformation
- **Gemma-based transformer** for joint sequence modeling
- **Mixture of Gaussians** for continuous image token generation
- **Bidirectional training** supporting both text→image and image→text
- **KV-cache** for efficient autoregressive sampling
- **Classifier-free guidance** for high-quality generation

The architecture enables flexible multimodal generation tasks while maintaining computational efficiency through techniques like KV-caching, scan-based loops, and gradient checkpointing.

**Key files:**
- Model architecture: [big_vision/models/proj/jetformer/jetformer.py]()
- Training loop: [big_vision/trainers/proj/jetformer/train.py]()
- Patch PCA: [big_vision/models/proj/jetformer/patch_pca.py]()
- Sampling functions: [big_vision/trainers/proj/jetformer/predict_fns.py]()

---

# Page: Training and Evaluation Workflows

# Training and Evaluation Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/bit_i1k.py](big_vision/configs/bit_i1k.py)
- [big_vision/configs/common_fewshot.py](big_vision/configs/common_fewshot.py)
- [big_vision/configs/load_and_eval.py](big_vision/configs/load_and_eval.py)
- [big_vision/configs/transfer.py](big_vision/configs/transfer.py)
- [big_vision/configs/vit_i1k.py](big_vision/configs/vit_i1k.py)
- [big_vision/evaluators/fewshot_lsr.py](big_vision/evaluators/fewshot_lsr.py)
- [big_vision/input_pipeline.py](big_vision/input_pipeline.py)
- [big_vision/optax.py](big_vision/optax.py)
- [big_vision/pp/builder.py](big_vision/pp/builder.py)

</details>



This page documents the key training and evaluation workflows in the big_vision repository. It covers how to train models from scratch, perform transfer learning, evaluate models with different methodologies, and use dataset utilities. For information on specific model architectures, see [Models](#2.2), and for details on the preprocessing pipeline, see [Preprocessing Pipeline](#2.3).

## Overview of Workflows

Big Vision provides several standardized workflows for training and evaluating vision models at scale. These workflows are designed to be modular, configurable, and capable of handling large-scale experiments on TPU/GPU clusters.

**Standard Training Workflow Diagram**

```mermaid
flowchart TD
    subgraph Configuration
        Config["Configuration File"]
    end

    subgraph "Training Initialization"
        LoadConfig["Parse Config"]
        CreateMesh["Create Device Mesh"]
        InitDS["Initialize Dataset"]
        InitModel["Create Model"]
        InitOpt["Create Optimizer"]
    end

    subgraph "Training Loop"
        TrainStep["Training Step"]
        UpdateParams["Update Parameters"]
        Checkpoint["Checkpoint (Periodic)"]
        Evaluate["Evaluation (Periodic)"]
    end

    Config --> LoadConfig
    LoadConfig --> CreateMesh
    LoadConfig --> InitDS
    LoadConfig --> InitModel
    LoadConfig --> InitOpt
    
    InitDS --> TrainStep
    InitModel --> TrainStep
    InitOpt --> TrainStep
    
    TrainStep --> UpdateParams
    UpdateParams --> TrainStep
    UpdateParams --> Checkpoint
    UpdateParams --> Evaluate
    
    Evaluate --> TrainStep
```

Sources: [big_vision/train.py:432-496]()

## Standard Training Loop

The big_vision repository implements a flexible training loop system that allows for diverse model training workflows. The main components of the training loop are:

1. **Configuration loading and parsing**: The training loop starts by parsing a configuration file that defines parameters for the model, optimizer, data, and evaluation.

2. **Device mesh setup**: It creates a device mesh for efficient data-parallel or model-parallel training.

3. **Input pipeline initialization**: A dataset is created and data preprocessing is applied.

4. **Model and optimizer creation**: The model is initialized based on the configuration, and an optimizer is created.

5. **Training step definition**: The core training logic, including forward pass, loss calculation, gradient computation, and parameter updates.

6. **Checkpoint management**: Periodically saves model checkpoints for resuming training or evaluation.

7. **Evaluation**: Runs evaluations on validation sets at specified intervals.

**Training Loop Implementation**

The core training loop iterates through batches of data, performs update steps, and periodically runs evaluations:

```python
for step, batch in zip(range(first_step + 1, total_steps + 1), train_iter):
    # Update model parameters
    train_state, measurements = update_fn(train_state, rng_loop, batch)
    
    # Periodic logging
    if u.itstime(step, get_steps("log_training"), total_steps, host=0):
        # Measure and log metrics
        
    # Periodic checkpointing
    if u.itstime(step, get_steps("ckpt", None), total_steps, first=True):
        # Save checkpoint
        
    # Periodic evaluation
    for (name, evaluator, log_steps, prefix) in evaluators():
        if u.itstime(step, log_steps, total_steps, first=False, last=True):
            # Run evaluation
```

The main training file uses a series of initialization steps followed by the training loop:

1. **Environment Setup**: Sets up JAX and TensorFlow environment [big_vision/train.py:72-83]()
2. **Logging Initialization**: Configures logging and metrics writer [big_vision/train.py:89-123]()
3. **Device Mesh Creation**: Creates the computational mesh for distributed training [big_vision/train.py:134-142]()
4. **Data Pipeline**: Sets up the input pipeline and prefetching [big_vision/train.py:157-183]()
5. **Model & Optimizer**: Creates model and optimization strategy [big_vision/train.py:190-222]()
6. **Training State**: Initializes or loads training state [big_vision/train.py:322-369]()
7. **Evaluation Setup**: Configures evaluators [big_vision/train.py:376-410]()
8. **Training Loop**: Executes the main training loop [big_vision/train.py:432-496]()

Sources: [big_vision/train.py:1-518]()

## Transfer Learning Workflow

Transfer learning is a common workflow in computer vision where a pre-trained model is fine-tuned on a target dataset. Big Vision provides streamlined configurations and utilities for transfer learning.

**Transfer Learning Workflow Diagram**

```mermaid
flowchart TD
    subgraph "Model Selection"
        SelectModel["Select Pre-trained Model"]
        LoadModel["Load Pre-trained Weights"]
        ResetHead["Reset Classification Head"]
    end

    subgraph "Dataset Configuration"
        SelectDataset["Select Target Dataset"]
        ConfigPreprocessing["Configure Preprocessing"]
    end

    subgraph "Training Configuration"
        ConfigSchedule["Configure Learning Rate Schedule"]
        ConfigOptimizer["Configure Optimizer"]
        ConfigSteps["Set Training Steps"]
    end

    subgraph "Fine-tuning"
        Train["Fine-tune Model"]
        Evaluate["Evaluate Performance"]
    end

    SelectModel --> LoadModel
    LoadModel --> ResetHead
    
    SelectDataset --> ConfigPreprocessing
    
    ConfigSchedule --> Train
    ConfigOptimizer --> Train
    ConfigSteps --> Train
    ResetHead --> Train
    ConfigPreprocessing --> Train
    
    Train --> Evaluate
```

The transfer learning workflow in big_vision supports various pre-trained models and target datasets:

1. **Model selection**: Choose from pre-trained models such as ViT (Vision Transformer), BiT (Big Transfer), and MLP-Mixer.

2. **Dataset configuration**: Configure the target dataset, such as CIFAR-10, CIFAR-100, ImageNet, Oxford Pets, or Oxford Flowers.

3. **Preprocessing configuration**: Set up preprocessing operations appropriate for the target dataset, such as resizing, cropping, and data augmentation.

4. **Training configuration**: Configure learning rate, schedule, optimizer, and number of training steps.

The transfer learning configuration in [big_vision/configs/transfer.py]() provides functions for:

- Loading pre-trained models and resetting the classification head (`_set_model`)
- Configuring datasets and preprocessing (`_set_dataset`)
- Setting up task-specific configurations (`_set_task`)
- Configuring specialized evaluation for ImageNet variants (`_set_imagenet_variants`)

Key configuration options include:

- **Model initialization**: `config.model_init` specifies which pre-trained weights to load.
- **Head reset**: `config.model_load = dict(dont_load=['head/kernel', 'head/bias'])` ensures the classification head is reinitialized.
- **Learning rate scheduling**: Warm-up steps and cosine decay are configured for smooth fine-tuning.
- **Preprocessing**: Different crop strategies (inception_crop, resmall_crop, resize_crop) are available for different datasets.

Example command for transfer learning:
```
big_vision.train \
    --config big_vision/configs/transfer.py:model=vit-i21k-augreg-b/32,dataset=cifar10,crop=resmall_crop \
    --workdir gs://$GS_BUCKET_NAME/big_vision/workdir/`date '+%m-%d_%H%M'` --config.lr=0.03
```

Sources: [big_vision/configs/transfer.py:1-186]()

## Knowledge Distillation

Knowledge distillation is a technique where a smaller "student" model is trained to mimic the behavior of a larger "teacher" model. Big Vision supports knowledge distillation workflows by allowing the training loop to use teacher model predictions as soft targets.

The distillation workflow typically involves:

1. Loading a pre-trained teacher model
2. Creating a smaller student model
3. Using the teacher's predictions (logits) to guide the student's training
4. Combining this distillation loss with standard task loss

While there isn't a dedicated file for knowledge distillation in the provided sources, the training framework is flexible enough to implement distillation by modifying the loss function and using multiple models.

## Evaluation Workflows

Big Vision provides a comprehensive evaluation framework that supports various evaluation methodologies. Evaluations can be run both during training (periodically) and as standalone operations.

**Evaluation Workflow Diagram**

```mermaid
flowchart TD
    subgraph "Evaluation Configuration"
        ConfigEval["Define Evaluation Config"]
        SelectMetrics["Select Metrics"]
        SelectDataset["Select Evaluation Dataset"]
        ConfigPreprocessing["Configure Preprocessing"]
    end

    subgraph "Evaluation Setup"
        LoadModel["Load Model Checkpoint"]
        CreateEvaluator["Create Evaluator"]
        PrepareDataset["Prepare Evaluation Dataset"]
    end

    subgraph "Evaluation Loop"
        RunInference["Run Model Inference"]
        ComputeMetrics["Compute Metrics"]
        LogResults["Log Results"]
    end

    ConfigEval --> SelectMetrics
    ConfigEval --> SelectDataset
    ConfigEval --> ConfigPreprocessing
    
    LoadModel --> CreateEvaluator
    SelectMetrics --> CreateEvaluator
    PrepareDataset --> RunInference
    SelectDataset --> PrepareDataset
    ConfigPreprocessing --> PrepareDataset
    
    CreateEvaluator --> RunInference
    RunInference --> ComputeMetrics
    ComputeMetrics --> LogResults
```

Sources: [big_vision/evaluators/common.py:1-229](), [big_vision/configs/load_and_eval.py:1-144]()

### Standard Model Evaluation

Standard evaluation involves assessing a model's performance on a test dataset using metrics like accuracy, precision, recall, or F1 score.

The evaluator system in big_vision is designed to be modular and configurable:

1. **Evaluator Creation**: Evaluators are created from configuration and provided with prediction functions.
   ```python
   evaluators = eval_common.from_config(
       config, eval_fns,
       lambda s: write_note(f"Init evaluator: {s}…\n{u.chrono.note}"),
       lambda key, cfg: get_steps(key, default=None, cfg=cfg),
       devices_flat,
   )
   ```

2. **Evaluation Input Pipeline**: A custom input pipeline is created for evaluation with options for caching and prefetching.
   ```python
   def eval_input_pipeline(
       data, pp_fn, batch_size, devices, keep_on_cpu=(),
       cache="pipeline", prefetch=1, warmup=False,
   ):
   ```

3. **Evaluation Execution**: Evaluations are run on a model to produce metrics.
   ```python
   for key, value in evaluator.run(train_state):
       mw.measure(f"{prefix}{key}", value)
   ```

The `common.py` file provides utilities for:
- Creating evaluators from configuration
- Setting up evaluation input pipelines
- Handling distributed evaluation across multiple processes
- Saving evaluation results

Sources: [big_vision/evaluators/common.py:36-164]()

### Few-Shot Learning Evaluation

Few-shot learning evaluation assesses how well a model can generalize to new classes with only a few examples. Big Vision provides specialized configurations for few-shot evaluations.

**Few-Shot Evaluation Workflow**

```mermaid
flowchart TD
    subgraph "Few-Shot Configuration"
        ConfigShots["Configure Shot Counts (1,5,10,25)"]
        ConfigDatasets["Select Evaluation Datasets"]
        ConfigRegularization["Set L2 Regularization"]
        ConfigSeeds["Set Number of Seeds"]
    end

    subgraph "Few-Shot Evaluation"
        ExtractFeatures["Extract Features from Model"]
        TrainLinearClassifier["Train Linear Classifier on K Examples"]
        EvaluateClassifier["Evaluate Classifier Performance"]
        AggregateResults["Aggregate Results Across Seeds"]
    end

    ConfigShots --> TrainLinearClassifier
    ConfigDatasets --> ExtractFeatures
    ConfigRegularization --> TrainLinearClassifier
    ConfigSeeds --> AggregateResults
    
    ExtractFeatures --> TrainLinearClassifier
    TrainLinearClassifier --> EvaluateClassifier
    EvaluateClassifier --> AggregateResults
```

The few-shot learning evaluation in Big Vision:

1. Takes a pre-trained model and extracts features from the dataset using a specified representation layer (usually `pre_logits`).
2. For each specified shot count (e.g., 1, 5, 10, 25 examples per class), trains a linear classifier on these features.
3. Evaluates the performance of this classifier on test data.
4. Repeats the process with multiple seeds for statistical significance.

The `common_fewshot.py` file defines the configuration for few-shot learning:
- Shot counts: `config.setdefault('shots', (1, 5, 10, 25))`
- L2 regularization: `config.setdefault('l2_reg', 2.0 ** 10)`
- Number of seeds: `config.setdefault('num_seeds', 3)`
- Datasets: Caltech101, Cars196, CIFAR100, DTD, Oxford Pets, etc.
- Preprocessing pipeline: Resizing, cropping, and normalization

Sources: [big_vision/configs/common_fewshot.py:1-61]()

### Load and Evaluate Workflow

Big Vision supports loading pre-trained models and evaluating them without training, which is useful for benchmarking and analysis.

The `load_and_eval.py` config demonstrates this workflow:

1. **Model Loading**: Load a pre-trained model checkpoint.
   ```python
   config.model_name = 'vit'
   config.model_init = 'howto-i21k-B/32'
   config.model = dict(variant='B/32', pool_type='tok')
   ```

2. **Evaluation Configuration**: Configure evaluation datasets and metrics.
   ```python
   config.evals.test = get_eval('validation', 'original_label')
   config.evals.real = get_eval('validation', 'real_label')
   config.evals.v2 = get_eval('test', 'label', 'imagenet_v2')
   ```

3. **Making Training Loop Eval-Only**: Set parameters to turn the training loop into an evaluation-only run.
   ```python
   def eval_only(config, batch_size, spec_for_init):
     config.total_steps = 0
     config.input = {}
     config.input.batch_size = batch_size
     config.input.data = dict(name='bv:dummy', spec=spec_for_init)
     config.optax_name = 'identity'
     config.lr = 0.0
   ```

This workflow is particularly useful for evaluating pre-trained models on new datasets or with new metrics without requiring training resources.

Sources: [big_vision/configs/load_and_eval.py:1-144]()

## Dataset Utilities

Big Vision provides utilities for handling datasets in training and evaluation workflows.

### Preprocessing Operations

The preprocessing pipeline in Big Vision is built around composable operations registered in a central registry. These operations transform the input data before feeding it to the model.

**Key preprocessing operations include**:

- `value_range`: Transforms image values to a specified range
- `onehot`: One-hot encodes labels
- `keep`/`drop`: Filters keys in the data dictionary
- `copy`: Copies values between keys
- `choice`: Randomly samples elements from arrays
- `pad_to_shape`: Pads tensors to a specific shape
- `reshape`: Reshapes tensors

Example preprocessing pipeline string:
```
decode|resize_small(256)|central_crop(224)|value_range(-1, 1)|onehot(1000, key="label", key_result="labels")|keep("image", "labels")
```

These operations are composed in a pipeline specified as a string in the configuration, making it easy to define and modify data processing workflows.

Sources: [big_vision/pp/ops_general.py:1-469]()

### Dataset Configuration

Datasets are configured through a dictionary specifying the dataset name, split, and preprocessing. For example:

```python
config.input.data = dict(name='imagenet2012', split='train[:99%]')
config.input.pp = 'decode|inception_crop(384)|flip_lr|value_range(-1, 1)|onehot(1000, key="label", key_result="labels")|keep("image", "labels")'
```

For evaluation, datasets are configured similarly:
```python
config.evals.val = dict(
    type='classification',
    data=dict(name='imagenet2012', split='validation'),
    pp_fn='decode|resize_small(256)|central_crop(224)|value_range(-1, 1)|onehot(1000, key="label", key_result="labels")|keep("image", "labels")',
    loss_name='softmax_xent',
)
```

This configuration approach allows for flexibility in defining data sources and preprocessing for different phases of the model lifecycle.

Sources: [big_vision/configs/transfer.py:66-81](), [big_vision/configs/load_and_eval.py:105-113]()

## Summary

The training and evaluation workflows in Big Vision provide a comprehensive framework for developing, training, and evaluating vision models at scale. The modular design allows for easy customization while maintaining reproducibility across experiments.

Key components of these workflows include:
- Configurable training loop with periodic evaluation and checkpointing
- Transfer learning support for fine-tuning pre-trained models
- Comprehensive evaluation framework supporting standard, few-shot, and custom evaluations
- Flexible dataset utilities for preprocessing and configuration

These workflows enable researchers and practitioners to efficiently work with state-of-the-art vision models and contribute to advancing computer vision research.

---

# Page: Transfer Learning

# Transfer Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/common_fewshot.py](big_vision/configs/common_fewshot.py)
- [big_vision/configs/load_and_eval.py](big_vision/configs/load_and_eval.py)
- [big_vision/configs/transfer.py](big_vision/configs/transfer.py)

</details>



This page documents the transfer learning capabilities in the Big Vision repository, which allows you to fine-tune pre-trained vision models on new datasets. The system provides a configurable framework for loading pre-trained models (like ViT or BiT), resetting the classification head, and adapting them to new tasks.

For information about few-shot learning evaluation, see [Few-Shot Learning](#5.3).

## System Overview

Transfer learning in Big Vision is primarily configured through `big_vision/configs/transfer.py`, which generates configuration dictionaries consumed by `train.py`. The system enables efficient repurposing of large pre-trained models for downstream tasks with smaller datasets by:
1. Loading a pre-trained checkpoint via `model_init`
2. Selectively excluding parameters (typically the classification head) via `model_load`
3. Fine-tuning on the target dataset with adjusted hyperparameters

**Diagram: Transfer Learning Integration with Training Framework**

```mermaid
flowchart TB
    subgraph "Configuration Generation"
        GetConfig["get_config()<br/>transfer.py:152"]
        SetModel["_set_model()<br/>transfer.py:39"]
        SetDataset["_set_dataset()<br/>transfer.py:66"]
        SetTask["_set_task()<br/>transfer.py:83"]
    end
    
    subgraph "Training Orchestration"
        TrainMain["train.py main()"]
        ModelFactory["models/{model_name}.py<br/>load() function"]
        CheckpointLoad["Checkpoint Loading<br/>model_init path"]
        ParamFilter["Parameter Filtering<br/>model_load dont_load"]
    end
    
    subgraph "Execution"
        NewHead["Fresh Head Init<br/>head/kernel, head/bias"]
        PretrainedBody["Pre-trained Body<br/>All other parameters"]
        FineTune["Fine-tuning Loop<br/>update_fn"]
        Evaluation["Evaluators<br/>val/test splits"]
    end
    
    GetConfig --> SetModel
    GetConfig --> SetDataset
    SetDataset --> SetTask
    
    SetModel --> TrainMain
    SetTask --> TrainMain
    
    TrainMain --> ModelFactory
    ModelFactory --> CheckpointLoad
    CheckpointLoad --> ParamFilter
    
    ParamFilter --> NewHead
    ParamFilter --> PretrainedBody
    
    NewHead --> FineTune
    PretrainedBody --> FineTune
    FineTune --> Evaluation
```

Sources: [big_vision/configs/transfer.py:39-63](), [big_vision/configs/transfer.py:66-80](), [big_vision/configs/transfer.py:83-124](), [big_vision/configs/transfer.py:152-186]()

## Configuration Components

The transfer learning system is organized into helper functions that populate a `ConfigDict`:

**Diagram: Configuration Component Structure**

```mermaid
graph TD
    GetConfig["get_config(arg)<br/>Entry point"] --> ParseArg["bvcc.parse_arg()<br/>Parse CLI arguments"]
    ParseArg --> BaseConfig["ml_collections.ConfigDict()<br/>Base configuration"]
    
    BaseConfig --> SetModel["_set_model(config, model)<br/>line 39"]
    BaseConfig --> SetDataset["_set_dataset(config, dataset, crop, h_res, l_res)<br/>line 66"]
    
    subgraph "Model Configuration Output"
        SetModel --> ModelName["config.model_name<br/>'vit' or 'bit_paper'"]
        SetModel --> ModelInit["config.model_init<br/>'howto-i21k-B/32', etc."]
        SetModel --> ModelConfig["config.model<br/>dict(variant='B/32', ...)"]
        SetModel --> ModelLoad["config.model_load<br/>dict(dont_load=['head/kernel', 'head/bias'])"]
    end
    
    subgraph "Dataset Configuration Output"
        SetDataset --> SetTask["_set_task(config, dataset, train, val, test, n_cls)<br/>line 83"]
        SetDataset --> ImageNetVariants["_set_imagenet_variants(config)<br/>line 127<br/>Only for ImageNet"]
        
        SetTask --> InputData["config.input.data<br/>dict(name, split)"]
        SetTask --> InputPP["config.input.pp<br/>Preprocessing string"]
        SetTask --> TotalSteps["config.total_steps"]
        SetTask --> Schedule["config.schedule<br/>dict(warmup_steps, decay_type)"]
        SetTask --> Evals["config.evals<br/>dict(val, test)"]
    end
```

Sources: [big_vision/configs/transfer.py:39-186]()

## Supported Models

The `_set_model` function configures pre-trained models for transfer learning. All models reset the classification head by excluding it from checkpoint loading.

**Diagram: Model Configuration Mapping**

```mermaid
graph TB
    SetModel["_set_model(config, model)<br/>line 39-63"]
    
    subgraph "ViT Models"
        ViTB32["model='vit-i21k-augreg-b/32'"]
        ViTL16["model='vit-i21k-augreg-l/16'"]
        ViTS16["model='vit-s16'"]
        
        ViTB32 --> ConfigB32["config.model_name = 'vit'<br/>config.model_init = 'howto-i21k-B/32'<br/>config.model = dict(variant='B/32', pool_type='tok')"]
        ViTL16 --> ConfigL16["config.model_name = 'vit'<br/>config.model_init = 'howto-i21k-L/16'<br/>config.model = dict(variant='L/16', pool_type='tok')"]
        ViTS16 --> ConfigS16["config.model_name = 'vit'<br/>config.model_init = 'i1k-s16-300ep'<br/>config.model = dict(variant='S/16', pool_type='gap',<br/>posemb='sincos2d', rep_size=True)"]
    end
    
    subgraph "BiT Models"
        BitM["model='bit-m-r50x1'"]
        BitM --> ConfigBit["config.model_name = 'bit_paper'<br/>config.model_init = 'M'<br/>config.model = dict(depth=50, width=1)"]
    end
    
    SetModel --> HeadReset["config.model_load = dict(<br/>dont_load=['head/kernel', 'head/bias'])<br/>line 42"]
    
    SetModel --> ViTB32
    SetModel --> ViTL16
    SetModel --> ViTS16
    SetModel --> BitM
```

The `model_init` string is resolved by the model's `load()` function (see [Section 2.3]()), which can use:
- Short names like `'howto-i21k-B/32'` that map to checkpoint paths via `VANITY_NAMES`
- Direct paths to checkpoint files (e.g., `gs://...` or local paths)

The `dont_load` list in `model_load` ensures excluded parameters (typically `head/kernel` and `head/bias`) are initialized from scratch rather than loaded from the checkpoint. This is critical for transfer learning as the pre-trained head was designed for a different number of classes.

Sources: [big_vision/configs/transfer.py:39-63]()

## Dataset Configuration

The `_set_dataset` function configures the target dataset for transfer learning:

| Dataset | Train Split | Val Split | Test Split | Classes | Steps | Warmup |
|---------|-------------|-----------|------------|---------|-------|--------|
| CIFAR10 | train[:98%] | train[98%:] | test | 10 | 10,000 | 500 |
| CIFAR100 | train[:98%] | train[98%:] | test | 100 | 10,000 | 500 |
| ImageNet2012 | train[:99%] | train[99%:] | validation | 1000 | 20,000 | 500 |
| Oxford IIIT Pet | train[:90%] | train[90%:] | test | 37 | 500 | 100 |
| Oxford Flowers102 | train[:90%] | train[90%:] | test | 102 | 500 | 100 |

Each dataset configuration specifies the number of training steps, warmup steps, and appropriate cropping strategy.

Sources: [big_vision/configs/transfer.py:66-80]()

## Preprocessing Pipeline

The `_set_task` function generates preprocessing pipeline strings that are parsed by `pp/builder.py`. The pipeline is specified as a pipe-delimited string of operations.

**Diagram: Preprocessing Pipeline Construction**

```mermaid
graph LR
    SetTask["_set_task()<br/>line 83-124"] --> TrainPP["config.input.pp<br/>(training pipeline)"]
    SetTask --> EvalPP["pp_fn in config.evals<br/>(evaluation pipeline)"]
    
    subgraph "Training Pipeline Components"
        Decode["decode"]
        CropStrategy["Crop Strategy"]
        FlipLR["flip_lr<br/>(if flip=True)"]
        ValueRange["value_range(-1, 1)"]
        OneHot["onehot(n_cls, key='label',<br/>key_result='labels')"]
        Keep["keep('image', 'labels')"]
        
        Decode --> CropStrategy
        CropStrategy --> FlipLR
        FlipLR --> ValueRange
        ValueRange --> OneHot
        OneHot --> Keep
    end
    
    subgraph "Crop Strategies"
        InceptionCrop["crop='inception_crop'<br/>→ 'inception_crop(l_res)'<br/>line 101"]
        ResmallCrop["crop='resmall_crop'<br/>→ 'resize_small(h_res)|random_crop(l_res)'<br/>line 103"]
        ResizeCrop["crop='resize_crop'<br/>→ 'resize(h_res)|random_crop(l_res)'<br/>line 105"]
    end
    
    CropStrategy --> InceptionCrop
    CropStrategy --> ResmallCrop
    CropStrategy --> ResizeCrop
    
    TrainPP --> PPBuilder["pp/builder.py<br/>get_preprocess_fn()"]
    EvalPP --> PPBuilder
```

**Example Pipeline Strings:**

For training with `resmall_crop`:
```
decode|resize_small(448)|random_crop(384)|flip_lr|value_range(-1, 1)|onehot(10, key="label", key_result="labels")|keep("image", "labels")
```

For evaluation:
```
decode|resize_small(448)|central_crop(384)|value_range(-1, 1)|onehot(10, key="label", key_result="labels")|keep("image", "labels")
```

The three cropping strategies (lines 100-108):
- `inception_crop`: Random crop with aspect ratio distortion (good for diverse image sizes)
- `resmall_crop`: Resize shortest edge then random crop (common for small images)
- `resize_crop`: Resize to fixed size then random crop (deterministic initial sizing)

Sources: [big_vision/configs/transfer.py:94-111]()

## Training Configuration

The training configuration includes:

- **Optimizer**: `big_vision.momentum_hp`
- **Gradient Clipping**: `grad_clip_norm = 1.0` 
- **Loss Function**: `softmax_xent`
- **Learning Rate**: Default `0.01` (customizable)
- **Schedule**: Cosine decay with warmup
- **Mixup**: Available but disabled by default (`p=0.0`)

```python
config.optax_name = 'big_vision.momentum_hp'
config.grad_clip_norm = 1.0
config.wd = None  # Default is no weight decay
config.loss = 'softmax_xent'
config.lr = 0.01
config.mixup = dict(p=0.0)
```

Sources: [big_vision/configs/transfer.py:168-174](), [big_vision/configs/transfer.py:87-93]()

## Expected Performance

Based on documented benchmarks, here are expected test results for ViT-Augreg-B/32:

| Dataset | Crop Strategy | Learning Rate | Accuracy (%) | Range (%) |
|---------|---------------|---------------|--------------|-----------|
| ImageNet | inception_crop | 0.03 | 83.27 | 83.22-83.33 |
| CIFAR10 | resmall_crop | 0.003 | 98.55 | 98.46-98.6 |
| CIFAR100 | resmall_crop | 0.01 | 91.35 | 91.09-91.62 |
| Pets | inception_crop | 0.003 | 93.78 | 93.62-94.00 |
| Flowers | inception_crop | 0.003 | 99.43 | 99.42-99.45 |

Sources: [big_vision/configs/transfer.py:18-26]()

## Usage Example

To transfer a ViT model to CIFAR10:

```bash
big_vision.train \
    --config big_vision/configs/transfer.py:model=vit-i21k-augreg-b/32,dataset=cifar10,crop=resmall_crop \
    --workdir gs://$GS_BUCKET_NAME/big_vision/workdir/`date '+%m-%d_%H%M'` --config.lr=0.003
```

The configuration arguments specify:
- `model`: Pre-trained model to use
- `dataset`: Target dataset for fine-tuning
- `crop`: Cropping strategy
- `--config.lr`: Custom learning rate

Sources: [big_vision/configs/transfer.py:30-32]()

## Advanced Options

### Distributed Training

For large models, Fully Sharded Data Parallelism (FSDP) can be enabled:

```python
config.mesh = [('data', -1)]
config.sharding_strategy = [('.*', 'fsdp(axis="data")')]
config.sharding_rules = [('act_batch', ('data',))]
config.model.scan = True
```

This shards parameters across devices, enabling training of larger models than would fit on a single device.

Sources: [big_vision/configs/transfer.py:180-184]()

### ImageNet Variants Evaluation

For ImageNet fine-tuning, additional evaluation on ImageNet variants (v2 and real) is automatically configured:

```python
# Special-case rename for i1k (val+test -> minival+val)
config.evals.minival = config.evals.val
config.evals.val = config.evals.test

# Add evaluation on ImageNet-Real
config.evals.real = dict(type='classification')
config.evals.real.data = dict(name='imagenet2012_real', split='validation')

# Add evaluation on ImageNet-v2
config.evals.v2 = dict(type='classification')
config.evals.v2.data = dict(name='imagenet_v2', split='test')
```

Sources: [big_vision/configs/transfer.py:127-149]()

---

# Page: Few-Shot Learning

# Few-Shot Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/bit_i1k.py](big_vision/configs/bit_i1k.py)
- [big_vision/configs/vit_i1k.py](big_vision/configs/vit_i1k.py)
- [big_vision/evaluators/fewshot_lsr.py](big_vision/evaluators/fewshot_lsr.py)
- [big_vision/input_pipeline.py](big_vision/input_pipeline.py)
- [big_vision/optax.py](big_vision/optax.py)
- [big_vision/pp/builder.py](big_vision/pp/builder.py)

</details>



## Purpose and Scope

This document describes the few-shot evaluation system in big_vision, which measures a model's ability to classify examples when trained on very few labeled samples per class. The system uses L2-regularized least-squares regression (LSR) on frozen model representations to efficiently evaluate transfer learning performance across multiple datasets, shot counts, and random seeds.

For general evaluation orchestration and other evaluator types, see [Evaluation System](#5.3). For transfer learning workflows that fine-tune model parameters, see [Transfer Learning](#5.1).

## Overview

The few-shot evaluator computes learned representations on fixed train and test splits, then solves multiple L2-regularized linear regression problems for different numbers of training examples ("shots") per class. This approach is computationally efficient because:

1. Representations are computed once and cached for all shot counts
2. Eigendecomposition enables solving for multiple L2 regularization values without re-computation
3. Computation runs on CPU to avoid competing with TPU/GPU training

The evaluator reports accuracy metrics for each combination of dataset, shot count, and random seed, providing robust performance measurements across multiple experimental conditions.

**Sources:** [big_vision/evaluators/fewshot_lsr.py:1-246]()

## System Architecture

```mermaid
graph TB
    subgraph "Evaluator Class"
        EvalInit["Evaluator.__init__<br/>Configure datasets, shots, L2 reg"]
        RepresentFn["get_representation_fn<br/>Extract model representations"]
        RunMethod["run()<br/>Main evaluation loop"]
    end
    
    subgraph "Data Loading"
        GetDataset["_get_dataset<br/>Load train/test splits"]
        TFDS["ds_core.get<br/>TFDS dataset access"]
        InferencePipe["input_pipeline.make_for_inference<br/>Padded batching"]
        PPBuilder["pp_builder.get_preprocess_fn<br/>Preprocessing pipeline"]
    end
    
    subgraph "Representation Computation"
        GetRepr["_get_repr<br/>Process entire dataset"]
        StartGlobal["input_pipeline.start_global<br/>Distributed batching"]
        ReprJIT["repr_fn (JIT compiled)<br/>predict_fn + all_gather"]
        Cache["_repr dict<br/>Cache representations"]
    end
    
    subgraph "LSR Solver (CPU)"
        PrecomputeCache["_precompute_cache<br/>Whiten, add bias, eigendecomp"]
        EigFewshot["_eig_fewshot_acc_fn<br/>Solve LSR, compute accuracy"]
    end
    
    subgraph "Metrics Collection"
        ComputeMetrics["compute_fewshot_metrics<br/>Per dataset/seed"]
        SampleShots["Sample K shots per class<br/>np.random permutation"]
        Results["Yield metric key/value<br/>dataset_Kshot-seed-N"]
    end
    
    EvalInit --> RunMethod
    RepresentFn --> ReprJIT
    
    RunMethod --> ComputeMetrics
    ComputeMetrics --> GetDataset
    ComputeMetrics --> GetRepr
    ComputeMetrics --> SampleShots
    ComputeMetrics --> PrecomputeCache
    ComputeMetrics --> EigFewshot
    ComputeMetrics --> Results
    
    GetDataset --> TFDS
    GetDataset --> InferencePipe
    GetDataset --> PPBuilder
    
    GetRepr --> StartGlobal
    GetRepr --> ReprJIT
    GetRepr --> Cache
    
    PrecomputeCache --> EigFewshot
    SampleShots --> PrecomputeCache
    
    style RunMethod fill:#e1f5ff
    style PrecomputeCache fill:#c8e6c9
    style Cache fill:#fff4e1
```

**Sources:** [big_vision/evaluators/fewshot_lsr.py:114-246]()

## Evaluation Workflow

The few-shot evaluation proceeds through distinct phases, with careful caching to minimize redundant computation:

```mermaid
graph TB
    Start["train_state<br/>(model parameters)"]
    
    subgraph "Phase 1: Setup (Per Dataset)"
        LoadData["Load dataset splits<br/>train_split, test_split"]
        BuildPipes["Build inference pipelines<br/>make_for_inference"]
        GetNumClasses["Extract num_classes<br/>from dataset metadata"]
    end
    
    subgraph "Phase 2: Representation (Once Per Dataset)"
        CheckCache{"Representations<br/>cached?"}
        ComputeTrainRepr["Compute train representations<br/>_get_repr on train_ds"]
        ComputeTestRepr["Compute test representations<br/>_get_repr on test_ds"]
        CacheRepr["Store in _repr dict<br/>(repr_train, labels_train,<br/>repr_test, labels_test, num_classes)"]
    end
    
    subgraph "Phase 3: Few-Shot Regression (Per Seed)"
        LoopSeeds["For seed in range(num_seeds)"]
        PermuteSamples["Permute class indices<br/>np.random.permutation"]
        
        subgraph "Per Shot Count"
            LoopShots["For shots in [1, 5, 10, 25, ...]"]
            SampleK["Sample K examples per class<br/>indices[:shots]"]
            Precompute["_precompute_cache<br/>Whiten, eigendecompose"]
            SolveLSR["_eig_fewshot_acc_fn<br/>Solve with L2 regularization"]
            Accuracy["Compute accuracy<br/>argmax predictions"]
        end
    end
    
    Output["Yield metrics<br/>'dataset_Kshot-seed-N': acc"]
    
    Start --> LoadData
    LoadData --> BuildPipes
    BuildPipes --> GetNumClasses
    GetNumClasses --> CheckCache
    
    CheckCache -->|No| ComputeTrainRepr
    ComputeTrainRepr --> ComputeTestRepr
    ComputeTestRepr --> CacheRepr
    CacheRepr --> LoopSeeds
    CheckCache -->|Yes| LoopSeeds
    
    LoopSeeds --> PermuteSamples
    PermuteSamples --> LoopShots
    LoopShots --> SampleK
    SampleK --> Precompute
    Precompute --> SolveLSR
    SolveLSR --> Accuracy
    Accuracy --> Output
    
    style CheckCache fill:#fff4e1
    style CacheRepr fill:#fff4e1
    style Precompute fill:#c8e6c9
```

**Sources:** [big_vision/evaluators/fewshot_lsr.py:236-246](), [big_vision/evaluators/fewshot_lsr.py:199-234]()

## Representation Extraction

The evaluator extracts frozen representations from the model, supporting both standard output embeddings and intermediate layer activations:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `get_representation_fn` | Creates JIT-compiled representation extractor | [fewshot_lsr.py:141-151]() |
| `repr_fn` | Applies predict_fn and extracts layer | Uses `u.tree_get` for layer selection |
| Output sharding | Gathers distributed outputs to host | `out_shardings=Sharding(mesh, P())` |
| `_get_repr` | Processes entire dataset in batches | [fewshot_lsr.py:182-197]() |
| Mask filtering | Removes padding examples | Uses `_mask` field |

The representation function signature:
```python
def _repr_fn(train_state, batch, labels, mask):
    zimg, *_, out = predict_fn(train_state, batch)
    if representation_layer is not None:
        rep = u.tree_get(out, representation_layer)
    else:
        rep = zimg
    return rep, labels, mask
```

The `representation_layer` parameter allows extracting features from intermediate model layers (e.g., `"stage3/block2/norm"` for a specific ViT block). If `None`, the default image embedding (`zimg`) is used.

**Sources:** [big_vision/evaluators/fewshot_lsr.py:141-151](), [big_vision/evaluators/fewshot_lsr.py:182-197]()

## Eigendecomposition-Based LSR Solver

The core innovation is an efficient L2-regularized least-squares solver that handles both overdetermined and underdetermined cases:

### Mathematical Formulation

For training data `x` (N × D) and labels `y` (N × C), L2-regularized least-squares solves:

- **Case A (N ≥ D):** `(x^T x + λI)^{-1} x^T y`
- **Case B (D > N):** `x^T (x x^T + λI)^{-1} y`

Both can be expressed as: `lhs (diag(eigs) + λI)^{-1} rhs`

where eigendecomposition pre-computes `eigs` and matrices `lhs`/`rhs`.

### Preprocessing Steps

```mermaid
graph LR
    Input["Input<br/>x: representations<br/>y: labels"]
    
    Whiten["Whiten<br/>(x - mean) / std"]
    AddBias["Add bias feature<br/>pad with BIAS_CONSTANT=100"]
    OneHot["One-hot labels<br/>rescale to {-1, 1}"]
    
    SelectCase{"N >= D?"}
    
    CaseA["Case A: N ≥ D<br/>eigs, q = eigh(x^T x)<br/>lhs = q<br/>rhs = q^T x^T y"]
    
    CaseB["Case B: D > N<br/>eigs, q = eigh(x x^T)<br/>lhs = x^T q<br/>rhs = q^T y"]
    
    Cache["Cache dict<br/>{eigs, lhs, rhs,<br/>mean, std}"]
    
    Input --> Whiten
    Input --> OneHot
    Whiten --> AddBias
    AddBias --> SelectCase
    
    SelectCase -->|Yes| CaseA
    SelectCase -->|No| CaseB
    
    CaseA --> Cache
    CaseB --> Cache
    
    style Cache fill:#fff4e1
    style SelectCase fill:#c8e6c9
```

**Sources:** [big_vision/evaluators/fewshot_lsr.py:38-91]()

### Prediction and Accuracy Computation

The cached eigendecomposition enables efficient solving for any L2 regularization value:

```python
# From _eig_fewshot_acc_fn
scaling = 1.0 / (eigs + l2_reg * jnp.ones_like(eigs))
scaling = scaling.reshape((1, -1))
w = (lhs * scaling) @ rhs  # Compute weights
preds = jnp.argmax(x_test @ w, axis=1)  # Predict
return jnp.mean(preds == y_test)  # Accuracy
```

The large `BIAS_CONSTANT = 100.0` ensures the bias term is nearly unregularized, effectively learning an offset for each class without penalization.

**Sources:** [big_vision/evaluators/fewshot_lsr.py:94-112](), [big_vision/evaluators/fewshot_lsr.py:30]()

## Configuration

Few-shot evaluation is configured through the `evals` section of training configs:

### Basic Configuration

```python
# From configs/vit_i1k.py
from big_vision.configs.common_fewshot import get_fewshot_lsr

config.fewshot = get_fewshot_lsr(runlocal=arg.runlocal)
config.fewshot.log_steps = 10_000
```

### Evaluator Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `datasets` | dict | Mapping of dataset names to (dataset, train_split, test_split) tuples | Required |
| `shots` | list[int] | Number of examples per class to evaluate | [1, 5, 10, 25] |
| `l2_reg` | float | L2 regularization strength | Dataset-dependent |
| `pp_train` | str | Preprocessing pipeline for training split | Required |
| `pp_eval` | str | Preprocessing pipeline for test split | Required |
| `num_seeds` | int | Number of random seeds for sampling | 3 |
| `representation_layer` | str | Layer path for intermediate representations | None (use default) |
| `batch_size` | int | Batch size for representation computation | Required |
| `display_first` | set | Dataset/shot pairs to display prominently | set() |

**Sources:** [big_vision/configs/vit_i1k.py:163-164](), [big_vision/evaluators/fewshot_lsr.py:117-139]()

### Standard Datasets

Common few-shot benchmark datasets include:

- `caltech101`: 101 object categories
- `cars196`: 196 car models
- `cifar10`: 10 classes, 32×32 images
- `cifar100`: 100 classes, 32×32 images
- `dtd`: 47 texture categories
- `oxford_iiit_pet`: 37 pet breeds
- `uc_merced`: 21 land use classes

Each dataset is evaluated with separate train/test splits and multiple shot counts to provide comprehensive transfer learning metrics.

**Sources:** [big_vision/evaluators/fewshot_lsr.py:114-246]()

## Data Pipeline Integration

The few-shot evaluator uses the inference pipeline with specific requirements:

### Pipeline Configuration

```mermaid
graph LR
    DatasetCore["ds_core.get<br/>name, split, data_dir"]
    
    GetTFData["get_tfdata(ordered=True)<br/>Deterministic ordering"]
    
    MakeInference["make_for_inference<br/>batch_size, preprocess_fn"]
    
    subgraph "Inference Features"
        Padding["Infinite padding<br/>_mask field"]
        RaggedBatch["ragged_batch<br/>Variable shapes"]
        Caching["cache='final_data'<br/>After preprocessing"]
    end
    
    StartGlobal["start_global<br/>Distribute across devices"]
    
    ReprCompute["repr_fn<br/>JIT-compiled extraction"]
    
    MaskFilter["Filter by _mask<br/>Remove padding"]
    
    DatasetCore --> GetTFData
    GetTFData --> MakeInference
    MakeInference --> Padding
    MakeInference --> RaggedBatch
    MakeInference --> Caching
    Padding --> StartGlobal
    RaggedBatch --> StartGlobal
    Caching --> StartGlobal
    StartGlobal --> ReprCompute
    ReprCompute --> MaskFilter
    
    style MakeInference fill:#e1f5ff
    style StartGlobal fill:#c8e6c9
```

Key aspects:
- **Ordered data:** `ordered=True` ensures deterministic representation extraction
- **Padding:** Enables consistent batch sizes across distributed devices
- **Mask filtering:** `_mask` field identifies real vs. padded examples
- **Caching:** `cache='final_data'` caches preprocessed batches for efficiency

**Sources:** [big_vision/evaluators/fewshot_lsr.py:154-180](), [big_vision/evaluators/fewshot_lsr.py:182-197]()

## CPU Execution Strategy

All few-shot computation runs on CPU using the `@u.jit_cpu()` decorator to avoid competing with TPU/GPU training:

```python
# Setup function for few-shot regression on CPU
@u.jit_cpu(static_argnums=(2,))
def _precompute_cache(x, y, num_classes):
    # Eigendecomposition and preprocessing
    ...

@u.jit_cpu()
def _eig_fewshot_acc_fn(cache, x_test, y_test, l2_reg):
    # Solve LSR and compute accuracy
    ...
```

The `jit_cpu` decorator:
1. Compiles functions for CPU execution
2. Moves data to CPU before computation with `u.put_cpu()`
3. Returns results to host memory
4. Prevents device memory contention during training

This strategy enables few-shot evaluation to run concurrently with training without performance impact.

**Sources:** [big_vision/evaluators/fewshot_lsr.py:38-39](), [big_vision/evaluators/fewshot_lsr.py:94](), [big_vision/evaluators/fewshot_lsr.py:223-231]()

## Metric Reporting

The evaluator yields metrics through the generator interface:

### Metric Key Format

```python
# Format: {prefix}{dataset}_{shots}shot-seed-{seed}
# prefix: "a/" for display_first, "z/" otherwise

"a/cifar10_5shot-seed-0": 0.8523
"a/cifar10_5shot-seed-1": 0.8491
"a/cifar10_5shot-seed-2": 0.8556
"z/dtd_25shot-seed-0": 0.6234
```

The prefix system (`"a/"` vs `"z/"`) controls metric display order:
- `"a/"` prefix: High-priority metrics displayed first (configured via `display_first`)
- `"z/"` prefix: Lower-priority metrics displayed later

This enables focusing on key datasets while still logging comprehensive results.

### Aggregation

The training loop typically aggregates metrics across seeds to report:
- Mean accuracy per dataset/shot combination
- Standard deviation across seeds
- Min/max values for robustness assessment

**Sources:** [big_vision/evaluators/fewshot_lsr.py:236-246]()

## Implementation Details

### Memory Optimization

The implementation includes several memory optimizations:

| Technique | Benefit | Implementation |
|-----------|---------|----------------|
| Representation caching | Avoid recomputation across shots/seeds | `self._repr` dict persists during `run()` |
| Eigendecomposition caching | Solve for multiple L2 values efficiently | `cache` dict with precomputed matrices |
| CPU execution | Frees GPU/TPU memory | `@u.jit_cpu()` decorators |
| Lazy dataset loading | Load only when needed | `self._datasets` cache with setdefault |

### Numerical Stability

The solver includes several stability measures:

- **Whitening:** Centers and scales features to unit variance with `std + 1e-5` to prevent division by zero
- **Large bias constant:** `BIAS_CONSTANT = 100.0` ensures bias term remains unregularized
- **Eigendecomposition:** More numerically stable than direct matrix inversion
- **32-bit precision:** CPU computation uses float32 for accuracy

**Sources:** [big_vision/evaluators/fewshot_lsr.py:38-91](), [big_vision/evaluators/fewshot_lsr.py:30]()

### Dataset Caching Strategy

The evaluator maintains two levels of caching:

```python
self._datasets = {}  # Persists while object is alive (across all runs)
self._repr = {}      # Persists within single run() call (cleared each run)
```

This design:
- Caches TensorFlow datasets across multiple evaluation checkpoints
- Recomputes representations when model parameters change
- Balances memory usage with computational efficiency

**Sources:** [big_vision/evaluators/fewshot_lsr.py:130-131](), [big_vision/evaluators/fewshot_lsr.py:238]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/bit_i1k.py](big_vision/configs/bit_i1k.py)
- [big_vision/configs/vit_i1k.py](big_vision/configs/vit_i1k.py)
- [big_vision/evaluators/common.py](big_vision/evaluators/common.py)
- [big_vision/evaluators/fewshot_lsr.py](big_vision/evaluators/fewshot_lsr.py)
- [big_vision/input_pipeline.py](big_vision/input_pipeline.py)
- [big_vision/optax.py](big_vision/optax.py)
- [big_vision/pp/builder.py](big_vision/pp/builder.py)
- [big_vision/pp/ops_general.py](big_vision/pp/ops_general.py)
- [big_vision/train.py](big_vision/train.py)

</details>



## Purpose and Scope

This document describes the evaluation system in big_vision, which provides comprehensive model assessment capabilities during and after training. The system orchestrates multiple evaluators that run on different datasets and compute various metrics (classification accuracy, few-shot learning, retrieval, perplexity, etc.). It handles distributed inference with proper padding strategies, metric aggregation across processes, and flexible result reporting.

For information about the training loop that invokes evaluators, see [Training Orchestration](#2.1). For details on few-shot learning specifically, see [Few-Shot Learning](#5.2).

## System Overview

The evaluation system is built around three core concepts:

1. **Evaluator Factory** - Creates evaluator instances from configuration
2. **Evaluation Input Pipeline** - Provides data with consistent batching across devices
3. **Evaluator Implementations** - Specific evaluators for different tasks (classification, few-shot, retrieval, etc.)

The system is designed to work seamlessly with both training (periodic evaluation during training) and inference-only modes (evaluating pre-trained checkpoints).

```mermaid
graph TB
    Config["config.evals<br/>{name: {...}}"]
    Factory["eval_common.from_config()"]
    
    subgraph "Evaluator Creation"
        PredictFns["predict_fns<br/>{'predict': fn, 'loss': fn}"]
        EvalModule["evaluators/{type}.py"]
        EvaluatorClass["Evaluator class"]
    end
    
    subgraph "Evaluation Execution"
        TrainState["train_state<br/>params + opt"]
        InputPipe["eval_input_pipeline()<br/>data iterator"]
        RunMethod["evaluator.run(train_state)"]
        Metrics["yield (key, value)<br/>metric pairs"]
    end
    
    subgraph "Result Reporting"
        MetricWriter["BigVisionMetricWriter"]
        JSONOutput["multiprocess_write_json()"]
        TensorBoard["TensorBoard logs"]
    end
    
    Config --> Factory
    PredictFns --> Factory
    Factory --> EvalModule
    EvalModule --> EvaluatorClass
    
    EvaluatorClass --> InputPipe
    TrainState --> RunMethod
    InputPipe --> RunMethod
    RunMethod --> Metrics
    
    Metrics --> MetricWriter
    Metrics --> JSONOutput
    MetricWriter --> TensorBoard
    
    style Factory fill:#f9f9f9
    style RunMethod fill:#f9f9f9
    style Metrics fill:#f9f9f9
```

**Sources:** [big_vision/evaluators/common.py:36-88](), [big_vision/train.py:371-426]()

## Evaluator Factory System

The `from_config()` function in `eval_common` serves as the central factory for creating evaluator instances. It processes the `config.evals` dictionary and instantiates appropriate evaluators with their dependencies.

### Factory Function Signature

[big_vision/evaluators/common.py:36-39]()

```python
def from_config(config, predict_fns,
                write_note=lambda s: s,
                get_steps=lambda key, cfg: cfg[f"{key}_steps"],
                devices=None):
```

### Evaluator Creation Flow

```mermaid
graph LR
    ConfigEvals["config.evals<br/>{name: cfg}"]
    
    subgraph "Per Evaluator"
        ExtractCfg["Extract config<br/>type, pred, prefix, etc"]
        ImportModule["importlib.import_module<br/>('big_vision.evaluators.{type}')"]
        SelectPredictFn["predict_fns[pred_key]<br/>or wrap with _CacheablePartial"]
        InstantiateEval["module.Evaluator(predict_fn, **cfg)"]
    end
    
    OutputList["[(name, evaluator,<br/>log_steps, prefix)]"]
    
    ConfigEvals --> ExtractCfg
    ExtractCfg --> ImportModule
    ExtractCfg --> SelectPredictFn
    ImportModule --> InstantiateEval
    SelectPredictFn --> InstantiateEval
    InstantiateEval --> OutputList
    
    style ExtractCfg fill:#f9f9f9
    style InstantiateEval fill:#f9f9f9
```

**Sources:** [big_vision/evaluators/common.py:36-88]()

### Configuration Processing

The factory processes several generic settings from each evaluator config:

| Config Key | Purpose | Default |
|------------|---------|---------|
| `type` | Evaluator module name | Same as eval name |
| `pred` | Which predict function to use | `"predict"` |
| `pred_kw` | Additional kwargs for predict_fn | `None` |
| `prefix` | Metric name prefix | `"{name}/"` |
| `skip_first` | Skip at step 0 | `False` |
| `log_steps`, `log_epochs`, etc. | When to run | Required |
| `batch_size` | Batch size for evaluation | From training config |

**Sources:** [big_vision/evaluators/common.py:44-60]()

### Cacheable Partial Wrapper

When `pred_kw` is provided, the predict function is wrapped in `_CacheablePartial` to avoid JIT cache pollution:

[big_vision/evaluators/common.py:91-112]()

This ensures that multiple evaluator instances with the same predict function but different arguments don't trigger unnecessary recompilation.

**Sources:** [big_vision/evaluators/common.py:83-85](), [big_vision/evaluators/common.py:91-112]()

## Evaluation Input Pipeline

The evaluation input pipeline differs from training in several key ways to ensure correctness in distributed settings:

1. **Ordered Data** - Examples are processed in a consistent order
2. **Infinite Padding** - Ensures all devices process the same number of batches
3. **Mask Field** - Tracks which examples are real vs. padding
4. **Caching Options** - Various levels to trade speed vs. memory

### Pipeline Creation

```mermaid
graph TB
    DataSource["ds_core.get(**data)<br/>TensorFlow Dataset"]
    TFData["data_source.get_tfdata(ordered=True)"]
    
    subgraph "make_for_inference()"
        AddFields["_add_internal_fields(pp_fn)<br/>Add _mask and _id"]
        PadData["concatenate(_get_pad_data())<br/>Infinite zero padding"]
        RaggedBatch["ragged_batch(local_batch_size)<br/>Allow variable shapes"]
        TakeNBatches["take(num_batches)<br/>Ensure same count"]
        CacheRepeat["cache() + repeat()"]
    end
    
    StartGlobal["start_global(data, devices)<br/>Shard across devices"]
    Iterator["get_data_iter()"]
    
    DataSource --> TFData
    TFData --> AddFields
    AddFields --> PadData
    PadData --> RaggedBatch
    RaggedBatch --> TakeNBatches
    TakeNBatches --> CacheRepeat
    CacheRepeat --> StartGlobal
    StartGlobal --> Iterator
    
    style AddFields fill:#f9f9f9
    style StartGlobal fill:#f9f9f9
```

**Sources:** [big_vision/evaluators/common.py:115-164](), [big_vision/input_pipeline.py:181-210]()

### Padding Strategy

The system uses an "infinite padding" trick to ensure all devices process the same number of batches even when the dataset size is not evenly divisible:

[big_vision/input_pipeline.py:213-219]()

```python
def _get_pad_data(data):
  def zeros_like_spec(spec):
    return tf.zeros([x or 0 for x in spec.shape], spec.dtype)
  zero = jax.tree.map(zeros_like_spec, data.element_spec)
  return tf.data.Dataset.from_tensors(zero).repeat()
```

Padded examples have `_mask=False`, allowing evaluators to filter them out during metric computation.

**Sources:** [big_vision/input_pipeline.py:176-210](), [big_vision/input_pipeline.py:222-236]()

### Cache Levels

The `cache` parameter controls what gets cached across evaluation runs:

| Cache Level | What's Cached | RAM Usage | Speed |
|-------------|---------------|-----------|-------|
| `"none"` | Nothing | Minimal | Slowest |
| `"pipeline"` | tf.data pipeline object | Low | Fast |
| `"raw_data"` | Pre-preprocessing data | Medium | Faster |
| `"final_data"` | Post-preprocessing data | High | Fastest |

**Sources:** [big_vision/evaluators/common.py:128-134](), [big_vision/input_pipeline.py:183-210]()

### Device Distribution

The `start_global()` function distributes batches across devices using JAX's device mesh:

[big_vision/input_pipeline.py:316-329]()

```python
def start_global(data, global_devices, n_prefetch=1, 
                 keep_on_cpu=frozenset(), warmup=False):
  def maybe_shard(name, x):
    if name in keep_on_cpu:
      return tf_to_numpy(x)
    return u.make_fsarray_from_local_slice(x, global_devices)
  
  it = iter(data)
  if warmup:
    it = threadstart_iterator(it)
  
  it = (u.tree_map_with_names(maybe_shard, elem) for elem in it)
  return prefetch_iterator(it, n_prefetch)
```

The `keep_on_cpu` parameter allows certain fields (like strings or variable-length data) to remain on CPU.

**Sources:** [big_vision/input_pipeline.py:316-329]()

## Evaluator Types and API

### Evaluator API Contract

All evaluators must implement the following interface based on their API type:

**JIT-based API** (modern, recommended):
- Accept `devices` parameter in constructor
- Implement `run(train_state)` method that yields `(metric_name, value)` pairs
- Set module-level `API = "jit"` variable

**PMAP-based API** (deprecated):
- Do not accept `devices` parameter
- Old parallel mapping approach

[big_vision/evaluators/common.py:67-75]()

**Sources:** [big_vision/evaluators/common.py:67-75](), [big_vision/evaluators/fewshot_lsr.py:34]()

### Classification Evaluator

The classification evaluator computes standard accuracy metrics. It's configured with:

```python
config.evals.val = dict(
    type='classification',
    data=dict(name='imagenet2012', split='validation'),
    pp_fn='decode|resize_small(256)|central_crop(224)|value_range(-1,1)|keep("image","labels")',
    loss_name='sigmoid_xent',
    log_steps=1000,
)
```

**Sources:** [big_vision/configs/vit_i1k.py:146-154]()

### Few-Shot Evaluator

The few-shot evaluator is more complex and deserves detailed explanation. It evaluates model representations using L2-regularized least-squares regression.

#### Few-Shot Evaluator Architecture

```mermaid
graph TB
    subgraph "Initialization"
        Constructor["Evaluator.__init__()"]
        ReprFn["get_representation_fn()<br/>JIT-compiled"]
        Mesh["jax.sharding.Mesh(devices)"]
    end
    
    subgraph "run() Execution"
        ClearCache["self._repr = {}"]
        LoopSeeds["for seed in range(num_seeds)"]
        LoopDatasets["for name, dataset_args"]
        ComputeMetrics["compute_fewshot_metrics()"]
    end
    
    subgraph "compute_fewshot_metrics()"
        CheckCache["if dataset in self._repr"]
        GetDataset["_get_dataset()<br/>Lazy load tfds"]
        GetRepr["_get_repr()<br/>Compute representations"]
        CacheReprs["Store in self._repr"]
        SampleShots["Sample K examples per class"]
        PrecomputeCache["_precompute_cache()<br/>Eigendecomposition"]
        SolveLSR["_eig_fewshot_acc_fn()<br/>Solve regression"]
        YieldResults["yield metric_name, accuracy"]
    end
    
    Constructor --> ReprFn
    Constructor --> Mesh
    
    ClearCache --> LoopSeeds
    LoopSeeds --> LoopDatasets
    LoopDatasets --> ComputeMetrics
    
    ComputeMetrics --> CheckCache
    CheckCache -->|miss| GetDataset
    CheckCache -->|hit| SampleShots
    GetDataset --> GetRepr
    GetRepr --> CacheReprs
    CacheReprs --> SampleShots
    SampleShots --> PrecomputeCache
    PrecomputeCache --> SolveLSR
    SolveLSR --> YieldResults
    
    style GetRepr fill:#f9f9f9
    style PrecomputeCache fill:#f9f9f9
    style SolveLSR fill:#f9f9f9
```

**Sources:** [big_vision/evaluators/fewshot_lsr.py:114-246]()

#### Representation Computation

The evaluator first computes representations for all examples:

[big_vision/evaluators/fewshot_lsr.py:182-197]()

```python
def _get_repr(self, params, data, steps):
  pre_logits_list = []
  labels_list = []
  for batch, _ in zip(
      input_pipeline.start_global(data, self.devices, 0), range(steps)):
    labels, mask = batch.pop(self.label_key), batch.pop(self.mask_key)
    pre_logits, labels, mask = jax.device_get(self.repr_fn(
        params, batch, labels, mask))
    mask = mask.astype(bool)
    pre_logits_list.append(pre_logits[mask])  # Filter padding
    labels_list.append(labels[mask])
  return np.concatenate(pre_logits_list), np.concatenate(labels_list)
```

The `mask` field filters out padded examples to ensure correct metrics.

**Sources:** [big_vision/evaluators/fewshot_lsr.py:182-197]()

#### L2-Regularized Least-Squares

The evaluator uses an efficient eigendecomposition-based approach to solve multiple L2-regularized regression problems:

[big_vision/evaluators/fewshot_lsr.py:38-91]()

The key insight is pre-computing the eigendecomposition of either `x^T x` (when N ≥ D) or `x x^T` (when D > N), allowing efficient computation for different L2 regularization strengths.

**Mathematical formulation:**
- Case A (N ≥ D): `(x^T x + λI)^(-1) x^T y`
- Case B (D > N): `x^T (x x^T + λI)^(-1) y`

Both can be computed as `lhs (diag(eigs) + λI)^(-1) rhs` where eigendecomposition is pre-computed.

**Sources:** [big_vision/evaluators/fewshot_lsr.py:38-91]()

#### Few-Shot Configuration

```python
config.fewshot = dict(
    type='fewshot_lsr',
    representation_layer='pre_logits',
    log_steps=10_000,
    datasets={
        'cifar10': ('cifar10', 'train', 'test'),
        'pets': ('oxford_iiit_pet', 'train', 'test'),
    },
    shots=[1, 5, 10, 25],
    l2_reg=0.0316,  # Approximately 1/sqrt(1000)
    pp_train='decode|resize(224)|value_range(-1,1)',
    pp_eval='decode|resize(224)|value_range(-1,1)',
)
```

**Sources:** [big_vision/evaluators/fewshot_lsr.py:117-139]()

## Integration with Training Loop

### Evaluator Setup in Training

The training loop creates evaluators lazily using `functools.lru_cache`:

[big_vision/train.py:396-404]()

```python
@functools.lru_cache(maxsize=None)
def evaluators():
  return eval_common.from_config(
      config, eval_fns,
      lambda s: write_note(f"Init evaluator: {s}…\n{u.chrono.note}"),
      lambda key, cfg: get_steps(key, default=None, cfg=cfg),
      devices_flat,
  )
```

This lazy initialization means evaluators are only created when first needed, saving startup time.

**Sources:** [big_vision/train.py:396-404]()

### Predict Functions

The training loop provides two standard predict functions to evaluators:

[big_vision/train.py:380-394]()

```python
def eval_logits_fn(train_state, batch):
  logits, out = model.apply({"params": train_state["params"]}, batch["image"])
  return logits, out

def eval_loss_fn(train_state, batch):
  logits, _ = model.apply({"params": train_state["params"]}, batch["image"])
  loss_fn = getattr(u, config.get("loss", "sigmoid_xent"))
  return {
      "loss": loss_fn(logits=logits, labels=batch["labels"], reduction=False)
  }

eval_fns = {
    "predict": eval_logits_fn,
    "loss": eval_loss_fn,
}
```

**Sources:** [big_vision/train.py:380-394]()

### Evaluation Execution

Evaluators run at specific steps based on their `log_steps` configuration:

[big_vision/train.py:485-494]()

```python
for (name, evaluator, log_steps, prefix) in evaluators():
  if u.itstime(step, log_steps, total_steps, first=False, last=True):
    u.chrono.pause(wait_for=train_state)
    u.chrono.tick(step)
    write_note(f"{name} evaluation...\n{u.chrono.note}")
    with u.chrono.log_timing(f"z/secs/eval/{name}"):
      with mesh, nn.logical_axis_rules(sharding_rules):
        for key, value in evaluator.run(train_state):
          mw.measure(f"{prefix}{key}", jax.device_get(value))
    u.chrono.resume()
```

**Sources:** [big_vision/train.py:485-494]()

### Initial and Final Evaluation

The training loop also runs evaluations at step 0 (initial) and at the final step:

[big_vision/train.py:415-425]()

```python
if first_step in (total_steps, 0):
  write_note("Running initial or final evals...")
  mw.step_start(first_step)
  for (name, evaluator, _, prefix) in evaluators():
    if config.evals[name].get("skip_first") and first_step != total_steps:
      continue
    write_note(f"{name} evaluation...\n{u.chrono.note}")
    with u.chrono.log_timing(f"z/secs/eval/{name}"):
      with mesh, nn.logical_axis_rules(sharding_rules):
        for key, value in evaluator.run(train_state):
          mw.measure(f"{prefix}{key}", value)
```

**Sources:** [big_vision/train.py:415-425]()

## Metric Collection and Reporting

### Process-Level Aggregation

Evaluators often need to aggregate metrics across multiple processes/hosts. The `process_sum()` function handles this:

[big_vision/evaluators/common.py:167-174]()

```python
def process_sum(tree):
  """Sums the pytree across all processes."""
  if jax.process_count() == 1:
    return tree
  
  with jax.transfer_guard_device_to_host("allow"):
    gathered = jax.experimental.multihost_utils.process_allgather(tree)
  return jax.tree.map(functools.partial(np.sum, axis=0), gathered)
```

**Sources:** [big_vision/evaluators/common.py:167-174]()

### Multi-Process JSON Output

For detailed results (e.g., per-example predictions), evaluators can write JSON files combining all processes:

[big_vision/evaluators/common.py:194-228]()

```python
def multiprocess_write_json(outfile, jobj):
  # Each process writes its own file
  with gfile.GFile(outfile + f".p{jax.process_index()}", "w+") as f:
    f.write(json.dumps(jobj))
  
  u.sync()  # Wait for all files
  
  # Process 0 collects and writes final output
  all_json = type(jobj)()
  if jax.process_index() == 0:
    for pid in range(jax.process_count()):
      with gfile.GFile(outfile + f".p{pid}", "r") as f:
        combine_fn(all_json, json.loads(f.read()))
    with gfile.GFile(outfile, "w+") as f:
      f.write(json.dumps(all_json))
  
  u.sync()
  gfile.remove(outfile + f".p{jax.process_index()}")
```

**Sources:** [big_vision/evaluators/common.py:194-228]()

### Metric Writer Integration

The `BigVisionMetricWriter` receives metrics and writes them to TensorBoard-compatible formats:

[big_vision/train.py:119]()

Metrics are prefixed with:
- `"a/"` for display-first metrics (shown prominently)
- `"z/"` for secondary metrics
- Custom prefix from evaluator config

**Sources:** [big_vision/train.py:119](), [big_vision/train.py:492-493]()

## Configuration Examples

### Basic Classification Evaluation

```python
config.evals.val = dict(
    type='classification',
    data=dict(name='imagenet2012', split='validation'),
    pp_fn='decode|resize_small(256)|central_crop(224)|value_range(-1,1)|onehot(1000)|keep("image","labels")',
    loss_name='sigmoid_xent',
    log_steps=1000,
    batch_size=2048,
    cache='final_data',
)
```

**Sources:** [big_vision/configs/vit_i1k.py:146-154]()

### Few-Shot Evaluation

```python
from big_vision.configs.common_fewshot import get_fewshot_lsr

config.fewshot = get_fewshot_lsr(runlocal=False)
config.fewshot.log_steps = 10_000
```

The `get_fewshot_lsr()` helper provides a standard configuration for multiple few-shot datasets.

**Sources:** [big_vision/configs/vit_i1k.py:163-164]()

### Multiple Dataset Evaluation

```python
config.evals = {}
config.evals.train = get_eval('train[:2%]')
config.evals.minival = get_eval('train[99%:]')
config.evals.val = get_eval('validation')
config.evals.v2 = get_eval('test', dataset='imagenet_v2')
config.evals.real = get_eval('validation', dataset='imagenet2012_real')
```

**Sources:** [big_vision/configs/vit_i1k.py:155-161]()

### Custom Predict Function

```python
config.evals.custom = dict(
    type='my_evaluator',
    pred='loss',  # Use eval_loss_fn instead of eval_logits_fn
    pred_kw={'reduction': 'none'},  # Additional kwargs
    log_steps=5000,
)
```

**Sources:** [big_vision/evaluators/common.py:50-51](), [big_vision/evaluators/common.py:83-85]()

## Summary

The evaluation system provides:

1. **Flexible Factory Pattern** - Easy configuration and instantiation of diverse evaluators
2. **Robust Distributed Inference** - Proper padding and masking for multi-device evaluation
3. **Efficient Caching** - Multiple cache levels to optimize speed vs. memory
4. **Comprehensive Metrics** - Classification, few-shot, retrieval, and custom evaluators
5. **Seamless Integration** - Works during training and in inference-only mode
6. **Multi-Process Coordination** - Proper aggregation and JSON output across processes

The system's design allows researchers to easily add custom evaluators by implementing the simple `run(train_state)` interface while benefiting from the shared infrastructure for data loading, metric collection, and reporting.

**Sources:** [big_vision/evaluators/common.py:1-229](), [big_vision/train.py:371-494](), [big_vision/input_pipeline.py:176-329]()