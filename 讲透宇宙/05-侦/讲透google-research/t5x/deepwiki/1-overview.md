<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/t5x · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/contributions.md](docs/contributions.md)
- [docs/index.rst](docs/index.rst)
- [docs/models.md](docs/models.md)
- [docs/usage/decoding.md](docs/usage/decoding.md)
- [docs/usage/eval.md](docs/usage/eval.md)
- [docs/usage/finetune.md](docs/usage/finetune.md)
- [docs/usage/gin.md](docs/usage/gin.md)
- [docs/usage/gpu-usage.md](docs/usage/gpu-usage.md)
- [docs/usage/infer-files.md](docs/usage/infer-files.md)
- [docs/usage/infer-seqio.md](docs/usage/infer-seqio.md)
- [docs/usage/metrics.md](docs/usage/metrics.md)
- [docs/usage/partitioning.md](docs/usage/partitioning.md)
- [docs/usage/pretrain.md](docs/usage/pretrain.md)
- [t5x/contrib/gpu/README.md](t5x/contrib/gpu/README.md)

</details>



T5X is a modular, composable, research-friendly framework for high-performance, configurable, self-service training, evaluation, and inference of sequence models (starting with language) at many scales. It is essentially a new and improved implementation of the [T5 codebase](https://github.com/google-research/text-to-text-transfer-transformer) based on [JAX](https://github.com/google/jax) and [Flax](https://github.com/google/flax).

This document provides a high-level overview of the T5X architecture, its core components, and how they interact. For specific usage guides on training, fine-tuning, evaluation, or inference, see the dedicated pages in this wiki.

## Core Architecture

T5X is designed around a modular architecture that allows flexibility while maintaining performance at scale. The system consists of several key components that work together to enable training, evaluation, and inference of sequence models.

```mermaid
graph TD
    subgraph "Core T5X Architecture"
        Models["Models<br>models.py"]
        Train["Training<br>train.py"]
        Trainer["Trainer<br>trainer.py"]
        Eval["Evaluation<br>eval.py"]
        Infer["Inference<br>infer.py"]
        Checkpoints["Checkpointing<br>checkpoints.py"]
        Metrics["Metrics<br>metrics.py"]
        TrainState["TrainState<br>train_state.py"]
        Opt["Optimizers<br>optimizers.py"]
        
        Train --> Models
        Train --> Trainer
        Eval --> Models
        Infer --> Models
        Trainer --> Metrics
        Trainer --> TrainState
        TrainState --> Opt
        Trainer --> Checkpoints
        Checkpoints --> TrainState
    end
```

Sources: [README.md:1-526](), [docs/index.rst:1-25]()

### Key Components

- **Models (`models.py`)**: Defines the sequence model architectures, including `EncoderDecoderModel` and `DecoderOnlyModel`.
- **Training (`train.py`)**: Provides the main training loop and orchestration.
- **Trainer (`trainer.py`)**: Implements the training logic, including gradient computation and parameter updates.
- **Evaluation (`eval.py`)**: Implements model evaluation on datasets.
- **Inference (`infer.py`)**: Handles model inference and prediction.
- **Checkpointing (`checkpoints.py`)**: Manages saving and loading model parameters.
- **Metrics (`metrics.py`)**: Collects and computes evaluation metrics.
- **TrainState (`train_state.py`)**: Maintains the state of model parameters during training.
- **Optimizers (`optimizers.py`)**: Implements optimization algorithms for training.

## Data and Model Flow

T5X uses [SeqIO](https://github.com/google/seqio) for data processing and handling. The following diagram illustrates how data flows through the system:

```mermaid
flowchart LR
    subgraph "Input"
        SeqIO["SeqIO Tasks/Mixtures"]
        TFEx["TF Example Files"]
    end
    
    subgraph "Processing"
        Dataset["DatasetConfig"]
        Preproc["Preprocessors"]
        FeatConv["Feature Converter"]
    end
    
    subgraph "Model"
        BaseModel["BaseModel"]
        EncoderDecoder["EncoderDecoderModel"]
        DecoderOnly["DecoderOnlyModel"]
        MoE["MoE Models"]
    end
    
    subgraph "Training"
        State["TrainState"]
        Trainer["Trainer"]
        Checkpointer["Checkpointer"]
        Partitioner["Partitioner"]
    end
    
    subgraph "Output"
        Checkpoints["Checkpoints"]
        Predictions["Predictions"]
        Metrics["Metrics"]
        SavedModel["TF SavedModel"]
    end
    
    SeqIO --> Dataset
    TFEx --> Dataset
    Dataset --> Preproc
    Preproc --> FeatConv
    FeatConv --> BaseModel
    
    BaseModel --> EncoderDecoder
    BaseModel --> DecoderOnly
    EncoderDecoder --> MoE
    
    BaseModel --> State
    State --> Trainer
    Trainer --> Checkpointer
    Partitioner --> Trainer
    
    Checkpointer --> Checkpoints
    BaseModel --> Predictions
    Trainer --> Metrics
    BaseModel --> SavedModel
```

Sources: [README.md:130-146](), [docs/usage/finetune.md:1-214](), [docs/usage/pretrain.md:1-214]()

### Data Processing

1. **Input Data Sources**: T5X can use data from SeqIO tasks/mixtures or directly from TensorFlow Example files.
2. **Dataset Configuration**: Configures batch size, feature lengths, and other dataset parameters.
3. **Preprocessing**: Applies transformations to the raw data (tokenization, etc.).
4. **Feature Conversion**: Converts preprocessed data into model-ready features.

### Model Architecture

T5X provides several model architectures:

- **BaseModel**: The abstract base class for all T5X models.
- **EncoderDecoderModel**: For sequence-to-sequence tasks (like translation).
- **DecoderOnlyModel**: For language modeling tasks.
- **MoE Models**: Mixture of Experts variants of the above models.

## Training System

The training system in T5X is designed to be flexible and efficient for large-scale distributed training.

```mermaid
graph TD
    subgraph "Training Components"
        Train["train.py<br>Main training loop"]
        TrainState["train_state.py<br>Parameter state"]
        Trainer["trainer.py<br>Training logic"]
        Metrics["metrics.py<br>Training metrics"]
        Checkpoint["checkpoints.py<br>Model persistence"]
    end
    
    subgraph "Data Pipeline"
        SeqIO["SeqIO Tasks"]
        DataConfig["utils.DatasetConfig"]
        DatasetIter["Training dataset iterator"]
    end
    
    subgraph "Model Configuration"
        GinConfig["Gin configuration"]
        ModelDef["models.py<br>Model definition"]
    end
    
    GinConfig --> Train
    GinConfig --> ModelDef
    GinConfig --> DataConfig
    
    SeqIO --> DataConfig
    DataConfig --> DatasetIter
    DatasetIter --> Train
    
    Train --> Trainer
    Trainer --> TrainState
    Trainer --> Metrics
    Trainer --> Checkpoint
    ModelDef --> Train
```

Sources: [docs/usage/finetune.md:1-214](), [docs/usage/pretrain.md:1-214](), [docs/usage/metrics.md:1-267]()

### Key Training Components

- **Training Loop** (`train.py`): Orchestrates the overall training process.
- **Trainer** (`trainer.py`): Implements the core training logic, including forward/backward passes, gradient updates, and metric collection.
- **TrainState** (`train_state.py`): Maintains the current state of model parameters and optimizer state.
- **Metrics** (`metrics.py`): Collects and computes training metrics.
- **Checkpointing** (`checkpoints.py`): Saves and loads model checkpoints.

T5X supports multiple training scenarios:

- **Pretraining**: Training a model from scratch on a large corpus.
- **Fine-tuning**: Starting from a pretrained checkpoint and adapting to a specific task.
- **Distributed Training**: Training across multiple accelerators (TPUs/GPUs).

## Distributed Execution

T5X is designed for efficient distributed execution on accelerators like TPUs and GPUs.

```mermaid
graph TD
    subgraph "Hardware"
        TPU["TPU Pods/Slices"]
        GPU["GPU Clusters"]
    end
    
    subgraph "Partitioning"
        BaseP["BasePartitioner"]
        PjitP["PjitPartitioner"]
        MoEP["MoePjitPartitioner"]
        Mesh["jax.sharding.Mesh"]
        Rules["Logical Axis Rules"]
    end
    
    subgraph "Parallelism"
        DataP["Data Parallelism"]
        ModelP["Model Parallelism"]
        ExpertP["Expert Parallelism"]
    end
    
    TPU --> Mesh
    GPU --> Mesh
    
    Mesh --> BaseP
    Rules --> BaseP
    
    BaseP --> PjitP
    PjitP --> MoEP
    
    BaseP --> DataP
    BaseP --> ModelP
    MoEP --> ExpertP
```

Sources: [docs/usage/partitioning.md:1-430](), [docs/usage/gpu-usage.md:1-90]()

### Partitioning System

T5X uses JAX's partitioning capabilities to distribute computation across accelerators:

- **BasePartitioner**: The base class for partitioning strategies.
- **PjitPartitioner**: Uses JAX's pjit for efficient partitioning.
- **MoePjitPartitioner**: Specialized partitioner for Mixture of Experts models.

### Parallelism Strategies

- **Data Parallelism**: Same model replicated across devices, each processing different data.
- **Model Parallelism**: Model parameters split across devices.
- **Expert Parallelism**: For MoE models, experts distributed across devices.

The partitioning system maps logical axes (e.g., 'batch', 'heads', 'embed') to physical device axes using a set of rules.

## Checkpointing and State Management

T5X has a sophisticated checkpointing system for saving and restoring model state.

```mermaid
graph TD
    subgraph "Model State"
        TrainState["TrainState"]
        FlaxOptState["FlaxOptimTrainState"]
        InferState["InferenceState"]
    end
    
    subgraph "Checkpointing"
        Checkpointer["Checkpointer"]
        SaveConfig["SaveCheckpointConfig"]
        RestoreConfig["RestoreCheckpointConfig"]
        CkptUtils["Checkpoint Utils"]
    end
    
    subgraph "Storage"
        TS["TensorStore"]
        Orbax["Orbax"]
    end
    
    TrainState --> FlaxOptState
    TrainState --> InferState
    
    Checkpointer --> SaveConfig
    Checkpointer --> RestoreConfig
    CkptUtils --> Checkpointer
    
    Checkpointer --> TS
    Checkpointer --> Orbax
```

Sources: [docs/models.md:1-319](), [docs/usage/finetune.md:1-214]()

### State Management

- **TrainState**: Base interface for model state.
- **FlaxOptimTrainState**: Train state with optimizer state.
- **InferenceState**: Lightweight state for inference.

### Checkpointing System

- **Checkpointer**: Manages saving and loading checkpoints.
- **SaveCheckpointConfig**: Configuration for saving checkpoints.
- **RestoreCheckpointConfig**: Configuration for restoring checkpoints.

T5X supports both native checkpoints and compatibility with Mesh TensorFlow checkpoints.

## Configuration with Gin

T5X uses [Gin](https://github.com/google/gin-config) for configuration, allowing flexible parameterization of training runs.

```mermaid
graph LR
    subgraph "Gin Configuration System"
        GinFiles["Gin Config Files"]
        CmdFlags["Command Line Flags"]
        Includes["Gin Includes"]
    end
    
    subgraph "Configurable Components"
        ModelConfig["Model Configuration"]
        TrainConfig["Training Configuration"]
        DataConfig["Dataset Configuration"]
        InferConfig["Inference Configuration"]
    end
    
    GinFiles --> Includes
    Includes --> ModelConfig
    Includes --> TrainConfig
    Includes --> DataConfig
    Includes --> InferConfig
    
    CmdFlags --> ModelConfig
    CmdFlags --> TrainConfig
    CmdFlags --> DataConfig
    CmdFlags --> InferConfig
```

Sources: [docs/usage/gin.md:1-396]()

Gin configuration allows:

- **Component Configuration**: Configure model architecture, training parameters, etc.
- **Hierarchical Configuration**: Include common configuration files and override specific parameters.
- **Command-line Overrides**: Override configuration parameters via command-line flags.

Example Gin configuration for fine-tuning:

```gin
include 't5x/configs/runs/finetune.gin'
include 't5x/examples/t5/t5_1_1/small.gin'

MIXTURE_OR_TASK_NAME = "wmt_t2t_ende_v003"
TASK_FEATURE_LENGTHS = {"inputs": 256, "targets": 256}
TRAIN_STEPS = 1_020_000  # 1000000 pre-trained steps + 20000 fine-tuning steps
DROPOUT_RATE = 0.0
INITIAL_CHECKPOINT_PATH = "gs://t5-data/pretrained_models/t5x/t5_1_1_small/checkpoint_1000000"
```

## Model Variants

T5X supports various model variants and sizes:

| Model Family | Description | Use Case |
|--------------|-------------|----------|
| T5 | Original T5 models | General sequence-to-sequence tasks |
| T5 1.1 | Improved T5 models | Better performance for most research |
| mT5 | Multilingual T5 | Multilingual tasks |
| ByT5 | Byte-level T5 | Token-free models for character-level tasks |
| LongT5 | T5 for long sequences | Tasks requiring longer context |
| Flan-T5 | Instruction-tuned T5 | Few-shot learning and fine-tuning |

Sources: [docs/models.md:1-319]()

## Usage Flow

The typical usage flow in T5X follows these steps:

```mermaid
flowchart TD
    ModelSelect["Select Model"]
    DataSelect["Select Dataset/Task"]
    Config["Create Gin Configuration"]
    Train["Train or Fine-tune"]
    Eval["Evaluate"]
    Infer["Run Inference"]
    Export["Export Model"]
    
    ModelSelect --> Config
    DataSelect --> Config
    Config --> Train
    Train --> Eval
    Train --> Infer
    Infer --> Export
```

Sources: [README.md:130-313](), [docs/usage/finetune.md:1-214](), [docs/usage/eval.md:1-227](), [docs/usage/infer-seqio.md:1-242]()

1. **Select Model**: Choose a model architecture and size.
2. **Select Dataset/Task**: Choose a SeqIO Task/Mixture for training/evaluation.
3. **Create Configuration**: Write a Gin configuration file.
4. **Train/Fine-tune**: Run the training or fine-tuning process.
5. **Evaluate**: Evaluate the model on validation/test data.
6. **Run Inference**: Generate predictions using the trained model.
7. **Export Model**: Export as a TensorFlow SavedModel for deployment.

## Extensions

T5X includes several extensions that enhance its capabilities:

- **Mixture of Experts (MoE)**: Models with specialized expert networks.
- **CALM Early Exit**: Confidence-based early exit mechanism for efficiency.
- **GPU Support**: Optimized implementation for GPU hardware.

Sources: [t5x/contrib/gpu/README.md:1-91]()

## Conclusion

T5X provides a flexible, performant framework for training and using sequence models at scale. Its modular design allows researchers to easily experiment with different architectures, training strategies, and datasets, while its efficient implementation enables training on large-scale distributed systems.

For more detailed information about specific aspects of T5X, refer to the other pages in this wiki.

---

