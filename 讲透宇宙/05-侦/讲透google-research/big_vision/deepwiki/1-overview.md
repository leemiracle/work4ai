<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_vision · page 1 Overview · fetched 2026-11-24 -->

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

