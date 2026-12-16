# Page: Overview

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/decoding.py](t5x/decoding.py)
- [t5x/decoding_test.py](t5x/decoding_test.py)
- [t5x/metrics.py](t5x/metrics.py)
- [t5x/metrics_test.py](t5x/metrics_test.py)
- [t5x/models.py](t5x/models.py)
- [t5x/models_test.py](t5x/models_test.py)
- [t5x/trainer.py](t5x/trainer.py)
- [t5x/trainer_test.py](t5x/trainer_test.py)

</details>



This page provides an overview of T5X's core architectural components and how they interact. This document focuses on the fundamental building blocks of the T5X framework - models, training, decoding, and metrics - that form the backbone of the system.

For detailed information about the training system, see [Training System](#3). For more on models, see [Models](#4).

## System Architecture Overview

```mermaid
graph TD
    subgraph "T5X Core Architecture"
        Models["Model System"]
        Training["Training System"]
        Decoding["Decoding System"] 
        Metrics["Metrics System"]
    end

    Models -->|uses| Decoding
    Models -->|produces| Metrics
    Training -->|manages| Models
    Training -->|collects| Metrics
    Decoding -->|generates| Metrics
```

The T5X framework is built around four primary component systems:

1. **Model System**: Defines model architectures, loss computation, and prediction interfaces
2. **Training System**: Orchestrates model training, evaluation, and checkpointing
3. **Decoding System**: Implements text generation algorithms like beam search
4. **Metrics System**: Collects and processes metrics during training and evaluation

## Model System

The model system provides the foundation for building and working with neural network models in T5X. It defines interfaces for model initialization, loss computation, and text generation.

### Model Class Hierarchy

```mermaid
classDiagram
    class BaseModel {
        <<abstract>>
        +loss_fn()
        +eval_fn()
        +predict_batch()
        +predict_batch_with_aux()
        +score_batch()
        +get_initial_variables()
    }
    
    class BaseTransformerModel {
        <<abstract>>
        -_compute_logits()
        +loss_fn()
        +_compute_metrics()
    }
    
    class EncoderDecoderModel {
        +get_initial_variables()
        +_compute_logits()
        +_compute_logits_from_slice()
        +predict_batch_with_aux()
        +score_batch()
    }
    
    class DecoderOnlyModel {
        +get_initial_variables()
        +_compute_logits()
        +_compute_logits_from_slice()
        +predict_batch_with_aux()
        +score_batch()
    }
    
    BaseModel <|-- BaseTransformerModel
    BaseTransformerModel <|-- EncoderDecoderModel
    BaseTransformerModel <|-- DecoderOnlyModel
```

Sources: [t5x/models.py:113-233](), [t5x/models.py:236-356](), [t5x/models.py:364-812](), [t5x/models.py:815-1011]()

### BaseModel

`BaseModel` is an abstract base class that defines the core interface for all models in T5X. It provides methods for:

- Computing loss and metrics (`loss_fn`)
- Running evaluation (`eval_fn`)
- Generating predictions (`predict_batch` and `predict_batch_with_aux`)
- Scoring sequences (`score_batch`)
- Initializing model variables (`get_initial_variables`)

Each model subclass must implement these methods to provide the specific behavior for their architecture.

Sources: [t5x/models.py:113-233]()

### BaseTransformerModel

`BaseTransformerModel` extends `BaseModel` to provide functionality common to transformer-based models. It handles loss calculation using cross-entropy and manages various transformer-specific features. It requires subclasses to implement:

- `_compute_logits`: Compute model logits from input batch
- `predict_batch_with_aux`: Generate predictions 
- `score_batch`: Score input-output pairs
- `get_initial_variables`: Initialize model parameters

Sources: [t5x/models.py:236-356]()

### EncoderDecoderModel and DecoderOnlyModel

T5X provides two concrete model implementations:

1. `EncoderDecoderModel`: A T5-style encoder-decoder architecture with separate encoder and decoder components. Suited for sequence-to-sequence tasks.

2. `DecoderOnlyModel`: A decoder-only architecture (similar to GPT models) that can optionally support bidirectional attention in the input prefix (referred to as "Prefix LM" in the literature).

Both classes implement the abstract methods from their parent classes and provide model-specific decoding logic.

Sources: [t5x/models.py:364-812](), [t5x/models.py:815-1011]()

## Training System

The training system orchestrates model training, evaluation, and metric collection.

### Trainer and MetricsManager

```mermaid
classDiagram
    class BaseTrainer {
        <<abstract>>
        -_train_state
        -_model
        -_partitioner
        -_base_rng
        +train()
        +eval()
        +compile_train()
        +compile_eval()
        +_partitioned_train_step*
        +_partitioned_eval_step*
    }
    
    class MetricsManager {
        -_writer
        -_name
        -_duration_timer
        +write_scalar()
        +write_scalars()
        +write_metrics_summary()
        +start_duration_timer()
        +flush()
    }
    
    BaseTrainer --> MetricsManager : uses
    BaseTrainer --> "1" train_state_lib.TrainState : manages
    BaseTrainer --> "1" models.BaseModel : trains
```

Sources: [t5x/trainer.py:450-701](), [t5x/trainer.py:290-444]()

The training system revolves around the `BaseTrainer` abstract class, which defines the interface for training a model. The trainer:

1. Manages model state through a `TrainState` object
2. Coordinates training and evaluation steps 
3. Collects and reports metrics
4. Handles device partitioning for distributed training

A companion class, `MetricsManager`, handles the collection, processing, and reporting of metrics during training and evaluation. It:

1. Records scalar values and metrics
2. Measures timing for performance tracking
3. Writes metrics summaries to storage (e.g., TensorBoard)

Sources: [t5x/trainer.py:290-444](), [t5x/trainer.py:450-701]()

### Training Flow

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant Trainer as BaseTrainer
    participant Model as BaseModel
    participant MetricsManager
    
    Main->>Trainer: train(batch_iter, num_steps)
    activate Trainer
    
    loop For each step
        Trainer->>Trainer: Start timer
        Trainer->>+Model: loss_fn(params, batch)
        Model-->>-Trainer: loss, metrics
        Trainer->>Trainer: Update train_state
        Trainer->>Trainer: Merge metrics
    end
    
    Trainer->>MetricsManager: write_metrics_summary()
    activate MetricsManager
    MetricsManager->>MetricsManager: Calculate timing
    MetricsManager->>MetricsManager: Process metrics
    MetricsManager-->>Trainer: Metric values
    deactivate MetricsManager
    
    Trainer-->>Main: Metric values
    deactivate Trainer
```

Sources: [t5x/trainer.py:537-579](), [t5x/trainer.py:382-436]()

The training flow begins with the `train` method on `BaseTrainer`, which:

1. Gets the current train state
2. Iterates over batches from a data iterator
3. For each batch, calls `_partitioned_train_step` to:
   - Compute model loss and gradients
   - Update model parameters
   - Collect metrics
4. Updates the train state with new parameters
5. Returns collected metrics

Helper functions `accumulate_grads_microbatched` and `apply_grads` support gradient accumulation and parameter updates, enabling features like gradient accumulation for large batches.

Sources: [t5x/trainer.py:537-579](), [t5x/trainer.py:704-896]()

## Decoding System

The decoding system provides mechanisms for generating text from models, supporting methods like beam search and temperature sampling.

### Decoding Architecture

```mermaid
graph TD
    subgraph "Decoding Components"
        DS["DecodingState"]
        TTL["TokensIdsToLogitsCallable"]
        DFC["DecodeFnCallable"]
        BS["beam_search()"]
        TS["temperature_sample()"]
    end
    
    Models["EncoderDecoderModel/\nDecoderOnlyModel"] --> |creates| TTL
    Models --> |passes to| DFC
    DFC --> |implements| BS
    DFC --> |implements| TS
    BS --> |updates| DS
    TS --> |updates| DS
    DS --> |passed to| TTL
    TTL --> |receives| DS
    TTL --> |returns| Logits["Logits + Updated Cache"]
```

Sources: [t5x/decoding.py:42-66](), [t5x/decoding.py:54-71](), [t5x/decoding.py:73-110](), [t5x/models.py:583-758]()

The decoding system is built around several key interfaces and classes:

1. `DecodingState`: A dataclass holding the current state of decoding, including:
   - Current position in the sequence
   - Generated tokens so far
   - Current token
   - Attention cache

2. `TokensIdsToLogitsCallable`: A function type that takes a `DecodingState` and returns logits and an updated cache.

3. `DecodeFnCallable`: A function type for decoding algorithms that generate multiple tokens given an initial state.

The two primary implementations of `DecodeFnCallable` are:
- `beam_search`: Uses beam search to find high-probability sequences
- `temperature_sample`: Uses sampling with temperature to generate diverse outputs

Sources: [t5x/decoding.py:42-66](), [t5x/decoding.py:54-71](), [t5x/decoding.py:73-110](), [t5x/decoding.py:115-344]()

### Decoding Process Flow

```mermaid
sequenceDiagram
    participant Model as EncoderDecoderModel
    participant Decoder as decode_fn
    participant TTL as tokens_to_logits
    
    Model->>Model: predict_batch_with_aux()
    activate Model
    
    Model->>Model: encode inputs
    Model->>Model: initialize cache
    Model->>+Decoder: decode_fn(inputs, cache, tokens_to_logits)
    
    loop Until complete or max length
        Decoder->>+TTL: tokens_to_logits(decoding_state)
        TTL->>TTL: compute logits from model
        TTL-->>-Decoder: logits, updated_cache
        Decoder->>Decoder: Apply decoding strategy
        Decoder->>Decoder: Update sequences
    end
    
    Decoder-->>-Model: decoded_sequences, scores
    Model-->>Model: Process results
    deactivate Model
```

Sources: [t5x/models.py:583-758](), [t5x/decoding.py:115-344]()

The decoding process typically follows these steps:

1. The model's `predict_batch_with_aux` method is called with input tokens
2. The model encodes the inputs and prepares the initial decoding state
3. The model creates a `tokens_to_logits` function that uses the model to generate logits
4. A decoding function (e.g., `beam_search` or `temperature_sample`) is called with:
   - Input tokens
   - Initial cache
   - The `tokens_to_logits` function
5. The decoding function iteratively:
   - Calls `tokens_to_logits` to get next token probabilities
   - Updates the generated sequences using its strategy
   - Continues until an end condition is met (max length or EOS token)
6. The model processes the results and returns the decoded sequences

Sources: [t5x/models.py:583-758](), [t5x/decoding.py:115-344]()

## Metrics System

The metrics system collects, processes, and reports metrics during training and evaluation.

### Metric Classes

```mermaid
classDiagram
    class Metric {
        <<interface>>
        +from_model_output()
        +merge()
        +compute()
    }
    
    class Sum {
        +total
        +from_model_output()
        +merge()
        +compute()
    }
    
    class Step {
        +steps
        +replace_steps()
        +compute()
    }
    
    class AveragePerStep {
        +total
        +steps
        +from_model_output()
        +merge()
        +compute()
    }
    
    class Time {
        +duration
        +replace_duration()
        +merge()
        +compute()
    }
    
    class StepsPerTime {
        +steps
        +duration
        +from_model_output()
        +merge()
        +compute()
    }
    
    Metric <|-- Sum
    Metric <|-- Step
    Step <|-- AveragePerStep
    Metric <|-- Time
    Step <|-- StepsPerTime
    Time <|-- StepsPerTime
```

Sources: [t5x/metrics.py:52-66](), [t5x/metrics.py:84-102](), [t5x/metrics.py:106-141](), [t5x/metrics.py:145-179](), [t5x/metrics.py:182-216](), [t5x/metrics.py:219-246]()

T5X provides several custom metric classes built on CLU metrics:

1. `Sum`: Computes the sum of values
2. `Step`: Abstract class for metrics that track steps
3. `AveragePerStep`: Calculates value per step (total / steps)
4. `Time`: Tracks timing information
5. `StepsPerTime`: Calculates steps per time unit (for throughput)

These metric classes follow a common interface:
- `from_model_output`: Create a metric from model outputs
- `merge`: Combine metrics from multiple steps
- `compute`: Calculate the final metric value

The metrics system also provides utilities to:
- Set durations for time-based metrics
- Set step counts for step-based metrics
- Convert between metric formats

Sources: [t5x/metrics.py:52-246](), [t5x/metrics.py:292-313]()

### Metrics Integration

```mermaid
graph TD
    subgraph "Metrics Collection Flow"
        Model["BaseModel"]
        Trainer["BaseTrainer"]
        MM["MetricsManager"]
        Consumer["TensorBoard/Logging"]
    end
    
    Model -->|"loss_fn() computes metrics"| Metrics["Metrics Map"]
    Trainer -->|"collects during training"| Metrics
    Metrics -->|"write_metrics_summary()"| MM
    MM -->|"processes and writes"| Consumer
```

Sources: [t5x/models.py:287-356](), [t5x/trainer.py:382-436](), [t5x/trainer.py:537-579]()

Metrics are integrated throughout the T5X system:

1. Models compute metrics during `loss_fn` and other methods
2. The trainer collects metrics during training and evaluation steps
3. `MetricsManager` processes metrics and writes them to TensorBoard or logs
4. Common metrics include:
   - Loss and accuracy values
   - Training speed (steps per second)
   - Parameter statistics (gradients, weights)

The metrics flow typically involves:
1. Model methods returning metrics along with primary outputs
2. Trainer accumulating metrics across steps
3. At the end of training/evaluation, metrics being processed and reported

Sources: [t5x/models.py:287-356](), [t5x/trainer.py:382-436](), [t5x/trainer.py:537-579]()

## Component Interactions

The core components work together to form a cohesive system:

1. **Model Components**:
   - Define the neural network architecture
   - Implement loss computation and prediction logic
   - Use the decoding system for text generation

2. **Trainer Components**:
   - Manage model state and optimization
   - Coordinate training and evaluation steps
   - Collect and report metrics

3. **Decoding Components**:
   - Implement text generation algorithms
   - Interface with models to obtain next-token probabilities
   - Support different decoding strategies

4. **Metrics Components**:
   - Collect performance and quality metrics
   - Process and aggregate metrics across steps
   - Report metrics for monitoring and analysis

Together, these components provide a flexible and efficient framework for training and using transformer models for natural language processing tasks.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/metrics.py](t5x/metrics.py)
- [t5x/metrics_test.py](t5x/metrics_test.py)
- [t5x/trainer.py](t5x/trainer.py)
- [t5x/trainer_test.py](t5x/trainer_test.py)

</details>



The T5X Training System provides the infrastructure for training and evaluating transformer models efficiently on accelerator hardware (TPUs/GPUs). It manages the training loop, evaluation, metrics collection, checkpointing coordination, and partitioning of computation across devices.

For information about models, see [Models](#4), and for details about partitioning, see [Partitioning](#6.1).

## System Overview

The training system in T5X consists of several cooperating components that work together to enable efficient model training.

```mermaid
graph TD
    subgraph "Core Components"
        BT["BaseTrainer<br>Abstract trainer interface"]
        T["Trainer<br>Implementation with microbatching"]
        MM["MetricsManager<br>Metrics collection/reporting"]
        WMC["WeightMetricsComputer<br>Weight statistics tracking"]
    end
    
    subgraph "Training Functions"
        AGM["accumulate_grads_microbatched<br>Computes/accumulates gradients"]
        AG["apply_grads<br>Updates model weights"]
        ES["eval_step<br>Evaluates model on batch"]
        TWL["train_with_lr<br>Main training function"]
    end
    
    subgraph "Training Actions"
        BA["BaseAction<br>Action interface"]
        ESA["EarlyStoppingAction<br>Stops on plateau"]
        TON["TerminateOnNanAction<br>Stops on NaN"]
    end
    
    subgraph "External Components"
        Model["BaseModel<br>Model implementation"]
        TS["TrainState<br>Parameters & optimizer state"]
        Part["Partitioner<br>Computation distribution"]
        Data["Dataset Iterator<br>Training data"]
    end
    
    BT --> T
    T --> AGM
    T --> AG
    T --> ES
    T --> TWL
    T --> MM
    T --> WMC
    
    BA --> ESA
    BA --> TON
    
    Model --> T
    TS --> T
    Part --> T
    Data --> T
```

Sources: [t5x/trainer.py:15-18](), [t5x/trainer.py:450-480](), [t5x/trainer.py:969-1003]()

## Trainer Classes

The training system is built around two main trainer classes:

1. **BaseTrainer** - An abstract base class that defines the training interface
2. **Trainer** - Concrete implementation supporting microbatching and learning rate schedules

```mermaid
classDiagram
    class BaseTrainer {
        <<abstract>>
        +train_state
        +train_metrics_manager: MetricsManager
        +eval_metrics_managers: Dict[str, MetricsManager]
        +train(batch_iter, num_steps, start_step): ArrayMapFuture
        +eval(batch_iters): Mapping[str, Array]
        +compile_train(batch): None
        +compile_eval(batches): None
        #_partitioned_train_step(): PartitionedTrainCallable
        #_partitioned_eval_step(): PartitionedEvalCallable
    }
    
    class Trainer {
        -_learning_rate_fn: LearningRateCallable
        -_num_microbatches: Optional[int]
        -_weight_metrics_computer: Optional[WeightMetricsComputer]
        +_partitioned_train_step(): PartitionedTrainCallable
        +_partitioned_eval_step(): PartitionedEvalCallable
    }
    
    BaseTrainer <|-- Trainer
```

Sources: [t5x/trainer.py:450-523](), [t5x/trainer.py:969-1050]()

### BaseTrainer

`BaseTrainer` is an abstract base class that defines the interface for trainers in T5X. It provides:

- Tracking of train state (model parameters and optimizer state)
- Creation and management of metrics managers
- Common logic for training loop and evaluation
- Abstract methods that subclasses must implement

Key methods:
- `train()`: Runs the training loop for a specified number of steps
- `eval()`: Runs evaluation on provided datasets
- `compile_train()`: Pre-compiles the training step for improved performance
- `compile_eval()`: Pre-compiles the evaluation step
- Abstract methods `_partitioned_train_step` and `_partitioned_eval_step`

Sources: [t5x/trainer.py:450-702]()

### Trainer

`Trainer` is a concrete implementation of `BaseTrainer` that adds:

- Support for gradient accumulation with microbatching
- Learning rate scheduling
- Weight metrics computation

The `Trainer` class implements the abstract methods from `BaseTrainer`:
- `_partitioned_train_step`: Uses `train_with_lr` to execute the training step
- `_partitioned_eval_step`: Uses `eval_step` to execute the evaluation step

Sources: [t5x/trainer.py:969-1052]()

## Training Process

The training process in T5X follows this flow:

```mermaid
flowchart TD
    Start([Begin Training]) --> Init["Initialize Trainer"]
    Init --> CompileOpt["Optionally pre-compile<br>train_step"]
    CompileOpt --> TrainLoop["Start training loop"]
    
    TrainLoop --> GetBatch["Get next batch"]
    GetBatch --> TrainStep["Execute train step:<br>1. Accumulate gradients<br>2. Apply gradients<br>3. Update metrics"]
    
    TrainStep --> CheckDone{"Completed<br>all steps?"}
    CheckDone -->|No| GetBatch
    CheckDone -->|Yes| WriteSummary["Write metrics summary"]
    
    WriteSummary --> End([End Training])
```

Sources: [t5x/trainer.py:537-579](), [t5x/trainer.py:1018-1040]()

### Training Loop

The main training loop is implemented in the `train` method of `BaseTrainer`. For each step, it:

1. Gets the next batch from the data iterator
2. Calls the partitioned train step function
3. Accumulates metrics
4. Writes metric summaries at the end

```python
# Simplified version of the training loop
def train(self, batch_iter, num_steps, start_step=None):
    # Initialize state
    train_state = self.train_state
    metrics = None
    
    # Start timer for metrics
    self.train_metrics_manager.start_duration_timer()
    
    # Main training loop
    for step_num in range(start_step, start_step + num_steps):
        # Get next batch
        batch = next(batch_iter)
        
        # Execute training step
        train_state, metrics_update = train_step_fn(train_state, batch)
        
        # Merge metrics
        metrics = merge_metrics(metrics, metrics_update) if metrics else metrics_update
    
    # Update train state
    self.train_state = train_state
    
    # Write metrics summary
    return self.train_metrics_manager.write_metrics_summary(metrics, step_num, num_steps)
```

Sources: [t5x/trainer.py:537-579]()

### Gradient Accumulation and Application

Training in T5X happens in two main phases:

1. **Gradient Accumulation** - Computes loss and gradients, optionally with microbatching
2. **Gradient Application** - Applies the accumulated gradients to update model weights

#### Gradient Accumulation with Microbatching

T5X supports gradient accumulation with microbatching to efficiently train with larger batches than would fit in memory. This is implemented in `accumulate_grads_microbatched`:

```mermaid
flowchart TD
    Start([Start]) --> CheckMicro{"Using<br>microbatches?"}
    
    CheckMicro -->|No| SingleBatch["Compute gradients<br>on full batch"]
    CheckMicro -->|Yes| SplitBatch["Split batch into<br>microbatches"]
    
    SplitBatch --> InitAccum["Initialize gradient<br>accumulator with zeros"]
    InitAccum --> LoopMicro["For each microbatch"]
    
    LoopMicro --> GetSlice["Get microbatch slice"]
    GetSlice --> ComputeGrad["Compute gradients"]
    ComputeGrad --> AddGrad["Add to accumulator"]
    AddGrad --> MergeMetrics["Merge metrics"]
    MergeMetrics --> NextMicro{"More<br>microbatches?"}
    
    NextMicro -->|Yes| GetSlice
    NextMicro -->|No| EndLoop([Return accumulated<br>gradients and metrics])
    
    SingleBatch --> EndLoop
```

Sources: [t5x/trainer.py:704-852]()

#### Gradient Application

After gradients are accumulated, they are applied to update the model parameters using the `apply_grads` function:

```mermaid
flowchart TD
    Start([Start]) --> ApplyGrad["Apply gradients to<br>optimizer state"]
    ApplyGrad --> AddLR["Add learning rate<br>to metrics"]
    AddLR --> CheckWMC{"Using Weight<br>Metrics Computer?"}
    
    CheckWMC -->|Yes| ComputeWM["Compute weight metrics<br>(RMS, max values, etc.)"]
    CheckWMC -->|No| Skip["Skip weight metrics"]
    
    ComputeWM --> Return([Return updated<br>train state and metrics])
    Skip --> Return
```

Sources: [t5x/trainer.py:855-896]()

## Metrics Management

T5X has a comprehensive metrics system built on top of CLU (Common Loop Utils) metrics.

### MetricsManager

The `MetricsManager` class handles metrics collection, aggregation, and reporting. It:

1. Collects metrics during training and evaluation
2. Aggregates metrics across devices and steps
3. Writes metrics to TensorBoard and logs
4. Tracks timing information for performance metrics

```mermaid
flowchart TD
    subgraph "MetricsManager"
        direction TB
        Timer["_AsyncTimer<br>Tracks durations"] 
        Writer["MetricWriter<br>Writes to TensorBoard"]
        Pool["Thread Pool<br>Async processing"]
    end
    
    MetricIn["Raw metrics<br>from model/trainer"] --> Fetch["Fetch metrics<br>to host"]
    Fetch --> Process["Process metrics:<br>1. Set duration<br>2. Set num_steps"]
    Process --> Compute["Compute final values"]
    Compute --> Write["Write to TensorBoard"]
    
    Timer --> Process
```

Sources: [t5x/trainer.py:290-444]()

### Metric Types

T5X defines several metric types in `metrics.py`:

| Metric Type | Purpose |
|-------------|---------|
| `Sum` | Computes the sum of values |
| `AveragePerStep` | Computes the average per step |
| `Time` | Tracks time-related metrics |
| `TimeRate` | Computes values per unit of time |
| `StepsPerTime` | Computes steps per unit of time |

Sources: [t5x/metrics.py:52-246]()

### Weight Metrics

The `WeightMetricsComputer` class calculates statistics about model weights during training:

- `weight_rms/{param}` - Root mean square of weights
- `weight_gradient_rms/{param}` - RMS of weight gradients
- `weight_update_rms/{param}` - RMS of weight updates
- `weight_max/{param}` - Maximum absolute weight values

These metrics provide insights into model behavior during training.

Sources: [t5x/trainer.py:151-232]()

## Training Actions

T5X supports actions for monitoring and controlling the training process:

```mermaid
classDiagram
    class BaseAction {
        <<abstract>>
        +run(train_state, metrics_by_task): bool
    }
    
    class EarlyStoppingAction {
        -_task: str
        -_metric: str
        -_mode: str
        -_patience: int
        -_atol: float
        -_rtol: float
        -_metric_history: List
        +run(train_state, metrics_by_task): bool
    }
    
    class TerminateOnNanAction {
        -_task: str
        -_metric: str
        +run(train_state, metrics_by_task): bool
    }
    
    BaseAction <|-- EarlyStoppingAction
    BaseAction <|-- TerminateOnNanAction
```

### Action Types

- **EarlyStoppingAction**: Terminates training when a specified metric stops improving
- **TerminateOnNanAction**: Stops training when NaN values are detected in metrics

Sources: [t5x/trainer.py:1076-1284]()

## Usage Example

Here's a simplified example of using the training system:

```python
# Create trainer
trainer = Trainer(
    model=model,
    train_state=train_state,
    partitioner=partitioner,
    eval_names=['validation'],
    summary_dir='/path/to/summaries',
    train_state_axes=train_state_axes,
    rng=jax.random.PRNGKey(seed),
    learning_rate_fn=lr_schedule,
    num_microbatches=8,  # Optional gradient accumulation
)

# Optionally pre-compile for performance
trainer.compile_train(next(train_iter))
trainer.compile_eval({
    'validation': next(validation_iter)
})

# Train
metrics = trainer.train(train_iter, num_steps=1000)

# Evaluate
eval_metrics = trainer.eval({'validation': validation_iter})
```

## Customization

To customize the training process, you can:

1. Subclass `BaseTrainer` and implement your own `_partitioned_train_step` and `_partitioned_eval_step` methods
2. Create custom training actions by subclassing `BaseAction`
3. Implement custom metrics by extending CLU metrics classes

Sources: [t5x/trainer.py:15-20](), [t5x/trainer.py:1076-1095]()

## Integration with Other T5X Components

The training system integrates with other T5X components:

```mermaid
flowchart TD
    subgraph "Training System"
        Trainer["Trainer"]
        MetricsManager["MetricsManager"]
    end
    
    subgraph "Core Components"
        Models["models.BaseModel<br>Model implementation"]
        TrainState["train_state.TrainState<br>Parameters & optimizer"]
        Partitioner["partitioning.Partitioner<br>Device distribution"]
    end
    
    subgraph "Infrastructure"
        Checkpoints["checkpoints.py<br>Model saving/loading"]
        Config["config_utils.py<br>Configuration"]
    end
    
    Trainer --> Models
    Trainer --> TrainState
    Trainer --> Partitioner
    Trainer --> Checkpoints
    Config --> Trainer
    
    MetricsManager --> TensorBoard["TensorBoard<br>Metrics visualization"]
```

Sources: [t5x/trainer.py:458-495]()

---

# Page: Training Loop

# Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/metrics.py](t5x/metrics.py)
- [t5x/metrics_test.py](t5x/metrics_test.py)
- [t5x/trainer.py](t5x/trainer.py)
- [t5x/trainer_test.py](t5x/trainer_test.py)

</details>



## Purpose and Scope

This document explains the T5X training loop implementation, which manages the iterative process of training T5X models. It covers how batches of training data are processed, how gradients are computed and applied, how the model is updated, and how metrics are collected during training. For information about model evaluation, see [Evaluation System](#5.2), and for details on saving model weights, see [Checkpointing](#3.2).

Sources: [t5x/trainer.py:15-21]()

## Architecture Overview

The training loop is primarily implemented in the `BaseTrainer` class and its subclass `Trainer` in the `trainer.py` file. These classes coordinate the training process, including batch processing, gradient computation, parameter updates, and metrics collection.

### Key Components

```mermaid
graph TD
    subgraph "Training System"
        BT["BaseTrainer (abstract)"]
        T["Trainer"]
        MM["MetricsManager"]
        WMC["WeightMetricsComputer"]
    end
    
    subgraph "Core Functions"
        AGM["accumulate_grads_microbatched()"]
        AG["apply_grads()"]
        ES["eval_step()"]
        TWLR["train_with_lr()"]
    end
    
    subgraph "Input/Output"
        BI["Batch Iterator"]
        TS["TrainState"]
        M["Metrics"]
    end
    
    BT --> T
    T --> AGM
    T --> AG
    T --> MM
    T --> WMC
    T --> TWLR
    
    BI --> T
    T --> TS
    T --> M
    
    AGM --> |"gradients, metrics"| AG
    AG --> |"updated state"| TS
```

**Title: Training Loop Core Components**

Sources: [t5x/trainer.py:450-480](), [t5x/trainer.py:969-986]()

## Training Loop Execution Flow

The main training process is executed through the `train` method of `BaseTrainer`. Here's how it works:

```mermaid
sequenceDiagram
    participant Client
    participant BT as BaseTrainer.train
    participant TS as TrainState
    participant TF as train_step_fn
    participant MM as MetricsManager
    
    Client->>BT: train(batch_iter, num_steps)
    BT->>BT: Lock train_state mutex
    BT->>TS: Get current step
    BT->>MM: start_duration_timer()
    
    loop for step_num in range(start_step, start_step + num_steps)
        BT->>BT: next(batch_iter)
        Note over BT: Retrieve next batch
        BT->>TF: train_state, batch
        TF-->>BT: new_train_state, metrics_update
        BT->>BT: merge_metrics(metrics, metrics_update)
    end
    
    BT->>BT: Add uptime metric
    BT->>MM: write_metrics_summary(metrics, step, num_steps)
    MM-->>BT: metrics_future
    BT-->>Client: Return metrics_future
```

**Title: Training Loop Execution Flow**

The execution flow involves these key steps:
1. Lock the train state to avoid race conditions
2. Determine the starting step number
3. Start timer for metrics calculation
4. For each step:
   - Get the next batch
   - Run the training step function (either compiled or partitioned)
   - Update the train state and merge metrics
5. Add uptime metric and write metrics summary
6. Return metrics future to client

Sources: [t5x/trainer.py:537-579]()

## Gradient Computation and Parameter Updates

The training step is divided into two main phases:

1. **Gradient Accumulation**: Computing loss and gradients for a batch
2. **Gradient Application**: Applying the gradients to update model parameters

### Training Step Implementation

In the `Trainer` class, the training step is implemented in the `_partitioned_train_step` property, which creates a function that calls `train_with_lr()`. This function coordinates the gradient computation and application:

```mermaid
graph TD
    TWLR["train_with_lr()"]
    AGM["accumulate_grads_microbatched()"]
    AG["apply_grads()"]
    
    TWLR --> AGM
    AGM --> |"grad_accum, metrics, flax_mutables"| AG
    AG --> |"new_train_state, metrics"| TWLR
    
    subgraph "Gradient Accumulation"
        AGM --> MF["Model loss_fn"]
        MF --> GF["jax.value_and_grad"]
        GF --> |"gradients, metrics"| AGM
    end
    
    subgraph "Gradient Application"
        AG --> LRF["Apply learning_rate"]
        AG --> TSA["train_state.apply_gradient"]
        AG --> WMC["weight_metrics_computer"]
        TSA --> |"updated state"| AG
        WMC --> |"weight metrics"| AG
    end
```

**Title: Training Step Workflow**

Sources: [t5x/trainer.py:704-950](), [t5x/trainer.py:1018-1040]()

## Microbatching Support

T5X supports microbatching, which allows processing a large batch in smaller chunks to save memory. This is implemented in the `accumulate_grads_microbatched` function:

```mermaid
flowchart TD
    AGM["accumulate_grads_microbatched()"]
    
    AGM --> CheckMB{"num_microbatches\n> 1?"}
    
    CheckMB -- "No" --> SingleBatch["Process full batch"]
    SingleBatch --> GradFn["grad_fn(params, batch, dropout_rng)"]
    GradFn --> Return1["Return gradients, metrics, mutables"]
    
    CheckMB -- "Yes" --> Split["Divide batch into microbatches"]
    Split --> InitGrad["Initialize gradient accumulator"]
    InitGrad --> Loop["For each microbatch"]
    Loop --> GetMB["Get microbatch slice"]
    GetMB --> ShardMB["Apply partitioning constraints"]
    ShardMB --> GradMB["Compute gradients for microbatch"]
    GradMB --> AddGrad["Add to gradient accumulator"]
    GradMB --> MrgMetrics["Merge with previous metrics"]
    Loop --> Return2["Return accumulated gradients,\nmerged metrics, mutables"]
```

**Title: Microbatching Process**

When microbatching is enabled:
1. The batch is divided into `num_microbatches` smaller batches
2. Gradients are computed for each microbatch separately
3. Gradients are accumulated across all microbatches
4. Metrics are merged across all microbatches

Sources: [t5x/trainer.py:704-852]()

## Metrics Collection and Management

Metrics are collected during training and managed by the `MetricsManager` class. This class handles writing metrics to TensorBoard, logging to the console, and computing summary statistics.

```mermaid
graph TD
    MM["MetricsManager"]
    
    MM --> |"Creates"| MW["MetricWriter"]
    MM --> |"Creates"| SP["Summary Pool"]
    MM --> |"Creates"| DT["Duration Timer"]
    
    MM --> WS["write_scalar()"]
    MM --> WSC["write_scalars()"]
    MM --> SDT["start_duration_timer()"]
    MM --> WMS["write_metrics_summary()"]
    
    WMS --> FMD["Fetch metrics data"]
    FMD --> GD["Get duration"]
    GD --> SMD["Set metrics duration"]
    SMD --> SNS["Set num_steps"]
    SNS --> CV["Compute values"]
    CV --> WV["Write values to log"]
    
    WV --> TBL["TensorBoard Logs"]
    WS --> TBL
```

**Title: Metrics Collection and Reporting**

The metrics system:
1. Collects metrics during each training step
2. Times the duration between steps
3. Computes summary metrics (like average loss, steps per second)
4. Writes metrics to TensorBoard and logs

Sources: [t5x/trainer.py:290-444](), [t5x/metrics.py:15-52]()

## Training State Management

The training loop maintains and updates a `TrainState` object that contains:
- Model parameters
- Optimizer state
- Current step counter
- Optional mutable variables

The training state is thread-safe, with a mutex protecting access to it during updates.

```mermaid
graph TD
    TS["TrainState"]
    
    TS --> P["params"]
    TS --> OS["optimizer_state"]
    TS --> S["step"]
    TS --> FM["flax_mutables (optional)"]
    
    BT["BaseTrainer"] --> |"Protects with mutex"| TS
    BT --> |"Updates in"| TR["train()"]
    TR --> |"Returns new"| TS
```

**Title: Training State Management**

Sources: [t5x/trainer.py:527-536](), [t5x/trainer.py:569-571]()

## Weight Metrics Computation

The training loop can optionally compute metrics about model weights, such as their magnitudes, gradients, and updates. This is handled by the `WeightMetricsComputer` class:

```mermaid
graph TD
    WMC["WeightMetricsComputer"]
    
    WMC --> CM["compute_metrics()"]
    CM --> RMS["Make RMS metrics"]
    CM --> MAX["Make max metrics"]
    CM --> GN["Compute gradient norm"]
    CM --> WU["Compute weight updates"]
    CM --> WUW["Compute weight updates / weights"]
    
    RMS --> WRM["weight_rms/{param}"]
    RMS --> WGRM["weight_gradient_rms/{param}"]
    RMS --> WURM["weight_update_rms/{param}"]
    MAX --> WM["weight_max/{param}"]
    GN --> WGN["weight_gradient_norm"]
    WUW --> WUWR["weight_update_divided_by_weight_rms/{param}"]
```

**Title: Weight Metrics Computation**

The `WeightMetricsComputer` calculates:
- Root-mean-square of weights
- Root-mean-square of weight gradients
- Root-mean-square of weight updates
- Maximum absolute weight values
- Gradient norm
- Relative weight updates

Sources: [t5x/trainer.py:151-232]()

## Customizing the Training Loop

T5X provides multiple ways to customize the training loop:

1. **Custom Trainers**: Subclass `BaseTrainer` and implement `_partitioned_train_step` and `_partitioned_eval_step`
2. **Training Actions**: Implement `BaseAction` to perform custom operations based on metrics or training state
3. **Custom Metrics**: Create custom metrics by subclassing `clu.metrics.Metric`

### Built-in Training Actions

```mermaid
graph TD
    BA["BaseAction"]
    
    BA --> ESA["EarlyStoppingAction"]
    BA --> TONA["TerminateOnNanAction"]
    
    ESA --> |"Monitors"| TM["Task Metric"]
    ESA --> |"Uses"| P["Patience"]
    ESA --> |"Checks"| MT["Mode (min/max)"]
    ESA --> |"Applies"| T["Tolerance"]
    
    TONA --> |"Monitors"| L["Loss"]
    TONA --> |"Checks for"| NAN["NaN/Inf values"]
```

**Title: Training Actions**

The built-in actions include:
- `EarlyStoppingAction`: Stops training when a metric stops improving
- `TerminateOnNanAction`: Terminates training when NaN loss is detected

Sources: [t5x/trainer.py:1076-1285]()

## Complete Training Loop Flow

The following diagram shows the complete flow of the training loop, from initialization to completion:

```mermaid
flowchart TD
    Start["Client calls train()"]
    
    Start --> Lock["Lock train_state"]
    Lock --> GetStep["Get current step"]
    GetStep --> StartTimer["Start duration timer"]
    StartTimer --> Loop["For each step"]
    
    Loop --> GetBatch["Get next batch"]
    GetBatch --> CheckCompiled{"Compiled step\navailable?"}
    CheckCompiled -- "Yes" --> CompiledStep["Run compiled_train_step"]
    CheckCompiled -- "No" --> PartitionedStep["Run partitioned_train_step"]
    
    CompiledStep --> TrainWithLR["train_with_lr()"]
    PartitionedStep --> TrainWithLR
    
    TrainWithLR --> AGM["accumulate_grads_microbatched()"]
    AGM --> AG["apply_grads()"]
    AG --> UpdateState["Update train_state"]
    UpdateState --> MergeMetrics["Merge metrics"]
    MergeMetrics --> CheckContinue{"More steps?"}
    
    CheckContinue -- "Yes" --> Loop
    CheckContinue -- "No" --> AddUptime["Add uptime metric"]
    AddUptime --> WriteSummary["Write metrics summary"]
    WriteSummary --> Return["Return metrics future"]
```

**Title: Complete Training Loop Flow**

Sources: [t5x/trainer.py:537-579](), [t5x/trainer.py:1018-1040](), [t5x/trainer.py:921-950]()

## Conclusion

The T5X training loop provides a flexible and efficient system for training language models, with support for gradient accumulation, microbatching, metric collection, and customization. By understanding the components and flow described in this document, you can effectively use and extend the training capabilities of T5X for your own models.

Sources: [t5x/trainer.py]()

---

# Page: Checkpointing

# Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/checkpoint_importer.py](t5x/checkpoint_importer.py)
- [t5x/checkpoint_utils.py](t5x/checkpoint_utils.py)
- [t5x/checkpoint_utils_test.py](t5x/checkpoint_utils_test.py)
- [t5x/checkpoints.py](t5x/checkpoints.py)
- [t5x/test_utils.py](t5x/test_utils.py)
- [t5x/testdata/tiny_orbax/1/_optimizer.state.param_states.bias/0](t5x/testdata/tiny_orbax/1/_optimizer.state.param_states.bias/0)
- [t5x/testdata/tiny_orbax/1/_optimizer.state.param_states.kernel/0.0](t5x/testdata/tiny_orbax/1/_optimizer.state.param_states.kernel/0.0)
- [t5x/testdata/tiny_orbax/1/_optimizer.state.param_states.step/0](t5x/testdata/tiny_orbax/1/_optimizer.state.param_states.step/0)
- [t5x/testdata/tiny_orbax/1/_optimizer.state.step/0](t5x/testdata/tiny_orbax/1/_optimizer.state.step/0)
- [t5x/testdata/tiny_orbax/1/checkpoint](t5x/testdata/tiny_orbax/1/checkpoint)
- [t5x/testdata/tiny_t5/checkpoint_1/checkpoint](t5x/testdata/tiny_t5/checkpoint_1/checkpoint)
- [t5x/testdata/tiny_t5/checkpoint_1/state.param_states.bias/0](t5x/testdata/tiny_t5/checkpoint_1/state.param_states.bias/0)
- [t5x/testdata/tiny_t5/checkpoint_1/state.param_states.kernel/0.0](t5x/testdata/tiny_t5/checkpoint_1/state.param_states.kernel/0.0)
- [t5x/train.py](t5x/train.py)
- [t5x/utils.py](t5x/utils.py)
- [t5x/utils_test.py](t5x/utils_test.py)

</details>



This document covers the T5X checkpoint system which handles saving and restoring model states during training and evaluation. The checkpointing system is designed to efficiently handle large, partitioned models across multiple devices, supporting different formats and providing mechanisms for checkpoint management.

For information about model export, see [Model Export](#6.3).

## Overview

The T5X checkpointing system provides two main ways to interact with checkpoints:

1. Using the `Checkpointer` class - This approach works with an optimizer and partitioning utilities to handle partitioned parameters efficiently. It allows different hosts to read different parameter partitions in a multi-host setup, resulting in faster reads. This is typically used during training.

2. Using the `load_t5x_checkpoint` function - This approach doesn't require an optimizer, making it useful for debugging and analysis. However, it can't do partitioned reads, resulting in slower loading times.

```mermaid
flowchart TD
    subgraph "Storage Layer"
        MsgPack["MsgPack File\n(for smaller parameters)"]
        TS["TensorStore\n(for large partitioned parameters)"]
        DatasetCkpt["Dataset Checkpoints\n(tf.data.Iterator state)"]
    end

    subgraph "Checkpointing System"
        Checkpointer["Checkpointer\n- Saving\n- Restoring"]
        CkptManager["CheckpointManager\nManages checkpoint lifecycle"]
        CkptConfig["CheckpointConfig\nControls save/restore settings"]
    end

    subgraph "Training System"
        Trainer["Trainer"]
        TrainState["TrainState\n- Parameters\n- Optimizer states\n- Step"]
        DataIterator["Dataset Iterator"]
    end

    Trainer -- "Requests checkpoint" --> CkptManager
    CkptManager -- "Uses" --> Checkpointer
    CkptConfig -- "Configures" --> CkptManager
    TrainState -- "Serialized by" --> Checkpointer
    DataIterator -- "Serialized by" --> Checkpointer
    Checkpointer -- "Writes" --> MsgPack
    Checkpointer -- "Writes large params to" --> TS
    Checkpointer -- "Writes dataset state to" --> DatasetCkpt
    MsgPack -- "References" --> TS
```

Sources: [t5x/checkpoints.py:15-29](). [t5x/checkpoints.py:100-101](). [t5x/checkpoints.py:496-528]().

## Checkpoint File Format

T5X checkpoints are stored using a hybrid approach:

1. A single msgpack file containing:
   - Small, non-partitioned parameters stored directly
   - References to external TensorStore files for partitioned parameters
   - Checkpoint metadata (version, etc.)

2. TensorStore files for partitioned parameters:
   - Each large partitioned parameter is stored in its own TensorStore
   - Supports concurrent reads/writes from multiple hosts
   - Enables efficient parameter access

```mermaid
flowchart TD
    subgraph "Checkpoint Directory"
        CkptFile["checkpoint\n(msgpack file)"]
        subgraph "TensorStore Files"
            Param1["param_1/"]
            Param2["param_2/"]
            ParamN["param_N/"]
        end
        DatasetState["train_ds-XXXX-of-YYYY\n(dataset iterator state)"]
        PinnedFile["PINNED\n(optional, prevents deletion)"]
    end

    CkptFile -- "References" --> Param1
    CkptFile -- "References" --> Param2
    CkptFile -- "References" --> ParamN
```

Sources: [t5x/checkpoints.py:15-29](). [t5x/checkpoints.py:88-96]().

### Path Handling and Portability

Checkpoints are designed to be portable across different storage locations:

- TensorStore paths are stored as relative paths, not absolute
- For GCS (Google Cloud Storage) paths, bucket information is dynamically updated
- This allows checkpoints to be moved between directories or storage systems

When checkpoints contain references to GCS storage, a dummy bucket name (`t5x-dummy-bucket`) is used in the stored path. The actual bucket information is parsed from the checkpoint directory and dynamically updated during reading or writing.

Sources: [t5x/checkpoints.py:240-264](). [t5x/checkpoints.py:353-377]().

## Checkpoint Configuration

T5X provides configuration classes to control checkpoint behavior:

### SaveCheckpointConfig

Configures how checkpoints are saved:

| Parameter | Description |
|-----------|-------------|
| `dtype` | Data type for saving parameters ('float32' or 'bfloat16') |
| `period` | Number of steps between checkpoints |
| `checkpoint_steps` | Specific steps to save checkpoints at |
| `keep` | Maximum number of checkpoints to keep |
| `keep_dataset_checkpoints` | Maximum number of dataset checkpoints to keep |
| `save_dataset` | Whether to save dataset iterator state |
| `state_transformation_fns` | Functions to transform state before saving |

### RestoreCheckpointConfig

Configures how checkpoints are restored:

| Parameter | Description |
|-----------|-------------|
| `path` | Path to checkpoint(s) to restore from |
| `mode` | 'specific', 'latest', or 'all' |
| `assignment_map` | Optional parameter remapping patterns |
| `strict` | Whether to restore all optimizer parameters |
| `fallback_to_scratch` | Whether to initialize missing parameters |
| `dtype` | Data type to restore as |
| `restore_dataset` | Whether to restore dataset iterator state |
| `state_transformation_fns` | Functions to transform state after loading |

These configurations are combined in a top-level `CheckpointConfig` that contains both save and restore settings.

```mermaid
classDiagram
    class CheckpointConfig {
        save: SaveCheckpointConfig
        restore: RestoreCheckpointConfig
    }
    
    class SaveCheckpointConfig {
        dtype: str
        period: int
        checkpoint_steps: Sequence[int]
        keep: int
        keep_dataset_checkpoints: int
        save_dataset: bool
        state_transformation_fns: Sequence
    }
    
    class RestoreCheckpointConfig {
        path: str or Sequence[str]
        mode: str
        assignment_map: Sequence
        strict: bool
        fallback_to_scratch: bool
        dtype: str
        restore_dataset: bool
        state_transformation_fns: Sequence
    }
    
    CheckpointConfig --> SaveCheckpointConfig
    CheckpointConfig --> RestoreCheckpointConfig
```

Sources: [t5x/utils.py:128-234]().

## Checkpoint Management

### Checkpointer Class

The `Checkpointer` class is the core component responsible for saving and restoring checkpoints.

```mermaid
classDiagram
    class Checkpointer {
        checkpoints_dir: str
        keep: int
        restore_dtype: dtype
        save_dtype: dtype
        
        save(train_state, state_transformation_fns, concurrent_gb)
        restore(step, path, state_transformation_fns, fallback_state, lazy_parameters)
        all_steps()
        latest_step()
    }
```

Key methods:
- `save()`: Saves a checkpoint from the current train state
- `restore()`: Restores a checkpoint, either by step or path
- `all_steps()`: Lists all available checkpoint steps
- `latest_step()`: Returns the most recent checkpoint step

Sources: [t5x/checkpoints.py:501-516](). [t5x/checkpoints.py:540-575](). [t5x/checkpoints.py:742-846](). [t5x/checkpoints.py:998-1025]().

### Pinning Checkpoints

T5X supports "pinning" checkpoints to prevent them from being automatically deleted:

- Pinned checkpoints are marked with a `PINNED` file in the checkpoint directory
- These checkpoints are skipped during automatic checkpoint pruning
- Useful for saving important checkpoints (e.g., best validation performance)

Functions available:
- `is_pinned_checkpoint(ckpt_dir)`: Check if a checkpoint is pinned
- `pin_checkpoint(ckpt_dir)`: Mark a checkpoint as pinned
- `unpin_checkpoint(ckpt_dir)`: Remove the pinned status

Sources: [t5x/checkpoint_utils.py:39-98]().

## Saving and Restoring Checkpoints

### Saving Process

When saving a checkpoint:

1. Create a temporary directory for the checkpoint
2. For partitioned parameters:
   - Each host writes its portion of the parameter to TensorStore in parallel
   - TensorStore handles concurrent writes
3. For non-partitioned parameters:
   - Host 0 writes them directly to the msgpack file
4. Write dataset iterator state if configured
5. Finalize the checkpoint by renaming the temporary directory
6. Optionally remove old checkpoints based on the "keep" configuration

```mermaid
sequenceDiagram
    participant Train as Trainer
    participant Ckpt as Checkpointer
    participant Host0 as Host 0
    participant HostN as Host N
    participant TS as TensorStore
    participant FS as File System

    Train->>Ckpt: save(train_state)
    Ckpt->>FS: Create temporary directory
    
    par Parallel writes of partitioned parameters
        Host0->>TS: Write parameter slice 0
        HostN->>TS: Write parameter slice N
    end
    
    Host0->>FS: Write msgpack with references
    
    alt save_dataset = True
        Host0->>FS: Write dataset iterator state
    end
    
    Host0->>FS: Rename temp dir to final checkpoint dir
    
    alt keep < num_checkpoints
        Host0->>FS: Remove oldest checkpoints
    end
    
    Ckpt-->>Train: Save complete
```

Sources: [t5x/checkpoints.py:742-846](). [t5x/checkpoints.py:847-977]().

### Restoring Process

When restoring a checkpoint:

1. Find the checkpoint to restore (by step or path)
2. Read the msgpack file to get parameter references
3. For partitioned parameters:
   - Each host reads its relevant portion from TensorStore
4. For non-partitioned parameters:
   - Read directly from the msgpack file
5. Apply any state transformation functions
6. Optionally restore dataset state

The restoration process can also handle:
- Converting between checkpoint formats
- Lazy parameter loading to preserve memory
- Falling back to initialized parameters for missing values
- Type casting of parameters

Sources: [t5x/checkpoints.py:998-1025](). [t5x/checkpoints.py:1026-1268]().

## Lazy Loading with LazyArray

T5X provides `LazyArray` implementations to defer loading large arrays until they're actually needed:

- `LazyThreadPoolArray`: For blocking operations, uses a thread pool
- `LazyAwaitableArray`: For async operations, supports TensorStore

These are used during checkpoint restoration to improve memory efficiency, particularly when only a subset of parameters might be needed.

```mermaid
classDiagram
    class LazyArray {
        <<abstract>>
        shape: Tuple
        dtype: dtype
        get() Any
        get_async() Awaitable[Any]
    }
    
    class LazyThreadPoolArray {
        executor: ThreadPoolExecutor
        get() Any
        get_async() Awaitable[Any]
    }
    
    class LazyAwaitableArray {
        get() Any
        get_async() Awaitable[Any]
        from_tensor_store_spec()
        from_array()
    }
    
    LazyArray <|-- LazyThreadPoolArray
    LazyArray <|-- LazyAwaitableArray
```

Sources: [t5x/checkpoint_importer.py:34-186]().

## Checkpoint Format Compatibility

T5X supports multiple checkpoint formats:

1. **T5X Native**: The default format using msgpack + TensorStore
2. **TensorFlow**: For importing from TensorFlow checkpoints
3. **Orbax**: A newer checkpoint system with additional features

The system can detect and handle these different formats automatically. Import utilities are provided for converting between formats, including a specialized `CheckpointTranslator` to map parameters from other model formats.

Sources: [t5x/checkpoint_utils.py:149-250](). [t5x/checkpoint_importer.py:189-253]().

## Integration with Training System

The checkpointing system integrates with T5X's training loop through the `train.py` module, which:

1. Sets up checkpoint configuration at the start of training
2. Creates a `Checkpointer` or `CheckpointManager` instance
3. Restores from the latest checkpoint if available
4. Periodically saves checkpoints during training
5. Manages checkpoint lifecycle (creation, deletion)

```mermaid
flowchart TD
    subgraph "Training Loop"
        TrainInit["Initialize Training\ntrain.py"]
        TrainLoop["Training Loop\ntrain.py"]
    end
    
    subgraph "Checkpoint System"
        CkptConfig["Configure Checkpointing\nCheckpointConfig"]
        CkptRestore["Restore Checkpoint\nCheckpointer.restore()"]
        CkptSave["Save Checkpoint\nCheckpointer.save()"]
    end
    
    TrainInit --> CkptConfig
    CkptConfig --> CkptRestore
    TrainLoop --> CkptSave
    CkptRestore --> TrainLoop
```

Sources: [t5x/train.py:308-329](). [t5x/train.py:555-566](). [t5x/train.py:706-707]().

## Best Practices

- **Memory Efficiency**: Use `lazy_parameters=True` when restoring checkpoints for evaluation to reduce memory usage
- **Checkpoint Frequency**: Balance storage costs with recovery needs when setting the checkpoint period
- **Important Checkpoints**: Use pinning to prevent automatic deletion of important checkpoints
- **Type Casting**: Control numerical precision with save/restore dtype settings
- **Concurrent Writes**: Adjust `concurrent_gb` to control memory usage during checkpoint writes

Sources: [t5x/utils.py:128-143](). [t5x/checkpoint_utils.py:52-66](). [t5x/checkpoints.py:742-757]().

---

# Page: Metrics

# Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/metrics.py](t5x/metrics.py)
- [t5x/metrics_test.py](t5x/metrics_test.py)
- [t5x/trainer.py](t5x/trainer.py)
- [t5x/trainer_test.py](t5x/trainer_test.py)

</details>



This document describes the metrics system in T5X, which is responsible for collecting, aggregating, and reporting performance indicators during model training and evaluation. The metrics system is built on top of the [CLU (Common Loop Utilities)](https://github.com/google/CommonLoopUtils) metrics library and is designed to work efficiently in distributed computing environments.

For information on how metrics are used in evaluation, see [Evaluation System](#5.2).

## Overview

The T5X metrics system is responsible for:

1. Collecting metrics from model training and evaluation
2. Aggregating metrics across multiple steps and devices
3. Computing time-based metrics (like steps per second)
4. Tracking model weight statistics
5. Reporting metrics to TensorBoard and logs

```mermaid
flowchart TD
    subgraph "Model Operation"
        Train["Training"]
        Eval["Evaluation"]
        Infer["Inference"]
    end

    subgraph "Metrics Collection & Processing"
        MetricClasses["Metric Classes
        (Sum, AveragePerStep, etc.)"]
        MetricAggregation["Metric Aggregation
        merge_metrics()"]
        MetricsManager["MetricsManager
        write_metrics_summary()"]
    end

    subgraph "Metric Outputs"
        TensorBoard["TensorBoard"]
        Logging["ABSL Logging"]
    end

    Train -->|"produce metrics"| MetricClasses
    Eval -->|"produce metrics"| MetricClasses
    Infer -->|"produce metrics"| MetricClasses
    
    MetricClasses --> MetricAggregation
    MetricAggregation --> MetricsManager
    MetricsManager -->|"write_scalar()"| TensorBoard
    MetricsManager -->|"flush()"| Logging
```

Sources: [t5x/metrics.py:15-20](), [t5x/trainer.py:15-20](), [t5x/trainer.py:290-444]()

## Core Metric Types

T5X defines several specialized metric types that extend the base `clu.metrics.Metric` class:

```mermaid
classDiagram
    class Metric {
        <<CLU>>
        +compute() Value
        +merge(other) Metric
    }
    class Sum {
        +total: Scalar
        +from_model_output(values) Sum
        +merge(other) Sum
        +compute() Value
    }
    class Step {
        +steps: int
        +replace_steps(steps) Step
        +compute() Value
    }
    class AveragePerStep {
        +total: Scalar
        +steps: int
        +from_model_output(values, steps) AveragePerStep
        +merge(other) AveragePerStep
        +compute() Value
    }
    class Time {
        +duration: Scalar
        +replace_duration(duration) Time
        +merge(other) Time
        +compute() Value
    }
    class TimeRate {
        +numerator: Scalar
        +duration: Scalar
        +from_model_output(numerator) TimeRate
        +merge(other) TimeRate
        +compute() Value
    }
    class StepsPerTime {
        +steps: int
        +duration: Scalar
        +from_model_output(steps) StepsPerTime
        +merge(other) StepsPerTime
        +compute() Value
    }

    Metric <|-- Sum
    Metric <|-- Step
    Step <|-- AveragePerStep
    Metric <|-- Time
    Time <|-- TimeRate
    Step <|-- StepsPerTime
    Time <|-- StepsPerTime
```

Sources: [t5x/metrics.py:52-247]()

### Metric Class Descriptions

| Metric Class | Purpose | Usage Example |
|--------------|---------|---------------|
| `Sum` | Computes the sum of scalar or batch values | Track total loss across batches |
| `Step` | Base class for metrics that track steps | Base for AveragePerStep |
| `AveragePerStep` | Average of a value per step | Loss per step |
| `Time` | Tracks time duration | Foundation for time-based metrics |
| `TimeRate` | Computes a value per time unit | Examples processed per second |
| `StepsPerTime` | Steps per time unit | Training steps per second |

Sources: [t5x/metrics.py:52-247](), [t5x/metrics_test.py:26-87]()

### Key Metric Helper Functions

The metrics system provides several helper functions:

- `is_metric_obj(obj)`: Checks if an object is a CLU metric
- `is_time_metric(obj)`: Checks if an object is a Time metric
- `create_metrics_dict(float_metrics_dict)`: Converts a dictionary of floats to metrics
- `set_time_metrics_duration(metrics, duration)`: Sets the duration for all Time metrics
- `set_step_metrics_num_steps(metrics, num_steps)`: Sets the number of steps for Step metrics

Sources: [t5x/metrics.py:249-313]()

## Metrics Management

The `MetricsManager` class is responsible for collecting, processing, and writing metrics. It handles thread-safety, asynchronous writing, and coordinates metric computation with timing information.

```mermaid
flowchart TD
    subgraph "MetricsManager"
        Writer["MetricWriter"]
        AsyncPool["_summary_pool"]
        DurationTimer["_duration_timer"]
        WriterLock["_writer_lock"]
    end

    subgraph "Metrics Flow"
        Metrics["Metrics Dict"]
        WriteFn["write_metrics_summary()"]
        ScalarFn["write_scalar()"]
        Flush["flush()"]
    end

    subgraph "Output"
        TB["TensorBoard"]
        Log["ABSL Log"]
    end

    Metrics --> WriteFn
    WriteFn --> AsyncPool
    ScalarFn --> Writer
    
    AsyncPool --> Writer
    Writer --> TB
    Writer --> Log
    
    Flush --> AsyncPool
    Flush --> Writer
    
    DurationTimer -->|"duration info"| WriteFn
```

Sources: [t5x/trainer.py:290-444]()

### MetricsManager Key Features

- Creates metric writers for TensorBoard and logs
- Manages timing between steps with `_duration_timer`
- Provides thread-safe writing with `_writer_lock`
- Uses a thread pool for non-blocking metrics computation
- Handles metric summarization in the background
- Sets the appropriate duration and step count on metrics

Sources: [t5x/trainer.py:290-444](), [t5x/trainer_test.py:67-199]()

### Metric Writer Configuration

`MetricsManager` initializes different types of writers based on the execution context:

- On the primary host (process_index=0), it creates writers for TensorBoard and console output
- On secondary hosts, it creates an empty writer to maintain API compatibility

Each manager is associated with a specific metric collection (e.g., "train", "eval/task1").

Sources: [t5x/trainer.py:302-323](), [t5x/trainer_test.py:73-96]()

## Merging Metrics

A critical function in the metrics system is `merge_metrics`, which combines metrics from multiple steps or devices:

```python
def merge_metrics(a, b):
  a, b = jax.tree_util.tree_map(utils.get_local_data, (a, b))
  return _merge_metrics(a, b)

@jax.jit
def _merge_metrics(a, b):
  return jax.tree_util.tree_map(
      lambda a, b: a.merge(b), a, b, is_leaf=metrics_lib.is_metric_obj
  )
```

This allows metrics to be accumulated across:
- Multiple training steps
- Multiple batches of evaluation
- Multiple devices in distributed training

Sources: [t5x/trainer.py:69-84]()

## Weight Metrics

The `WeightMetricsComputer` class computes metrics about model weights during training:

```mermaid
flowchart TD
    subgraph "WeightMetricsComputer"
        compute["compute_metrics()"]
        makeRMS["_make_rms_metrics()"]
        makeMax["_make_max_metrics()"]
    end

    subgraph "Weight Metrics Types"
        WeightRMS["weight_rms/* 
        (per parameter)"]
        GradRMS["weight_gradient_rms/* 
        (per parameter)"]
        UpdateRMS["weight_update_rms/* 
        (per parameter)"]
        WeightMax["weight_max/* 
        (per parameter)"]
        GradNorm["weight_gradient_norm 
        (global)"]
        UpdateByWeight["weight_update_divided_by_weight_rms/* 
        (per parameter)"]
    end

    compute --> makeRMS
    compute --> makeMax
    
    makeRMS --> WeightRMS
    makeRMS --> GradRMS
    makeRMS --> UpdateRMS
    makeRMS --> UpdateByWeight
    compute --> GradNorm
    makeMax --> WeightMax
```

Sources: [t5x/trainer.py:151-232]()

### Weight Metrics Types

The `WeightMetricsComputer` calculates the following metrics:

| Metric | Description |
|--------|-------------|
| `weight_rms/*` | Root mean square of each parameter |
| `weight_gradient_rms/*` | RMS of each parameter's gradient |
| `weight_update_rms/*` | RMS of each parameter's update |
| `weight_max/*` | Max absolute value of each parameter |
| `weight_gradient_norm` | Overall gradient norm |
| `weight_update_divided_by_weight_rms/*` | RMS of parameter update relative to weight magnitude |

These metrics help monitor:
- Parameter magnitudes (to detect exploding weights)
- Gradient magnitudes (to detect exploding/vanishing gradients)
- Update sizes (to evaluate optimizer behavior)

Sources: [t5x/trainer.py:151-232]()

## Integration with Training

The metrics system is deeply integrated with the T5X training system through the `Trainer` class:

```mermaid
flowchart TD
    subgraph "Trainer Classes"
        BaseTrainer["BaseTrainer
        (abstract)"]
        Trainer["Trainer
        (implementation)"]
    end

    subgraph "Metrics Integration"
        TrainMetricsMgr["train_metrics_manager
        (MetricsManager)"]
        EvalMetricsMgrs["eval_metrics_managers
        (Dict[str, MetricsManager])"]
        WeightMetricsComp["weight_metrics_computer
        (WeightMetricsComputer)"]
    end

    subgraph "Key Methods"
        train["train()"]
        eval["eval()"]
        trainStep["_partitioned_train_step()"]
        evalStep["_partitioned_eval_step()"]
    end

    BaseTrainer --> TrainMetricsMgr
    BaseTrainer --> EvalMetricsMgrs
    Trainer --> BaseTrainer
    Trainer --> WeightMetricsComp
    
    train --> trainStep
    train --> TrainMetricsMgr
    eval --> evalStep
    eval --> EvalMetricsMgrs
```

Sources: [t5x/trainer.py:450-554](), [t5x/trainer.py:969-1052]()

### Metrics in Training Flow

The training loop collects and processes metrics as follows:

1. During training, model's `loss_fn` produces initial metrics
2. `accumulate_grads_microbatched` collects these metrics along with gradients
3. `apply_grads` adds learning rate and optional weight metrics
4. Trainer merges metrics across steps using `merge_metrics`
5. `MetricsManager` writes metrics summary at the end of training loop

Sources: [t5x/trainer.py:537-579](), [t5x/trainer.py:703-896]()

### Metrics in Evaluation Flow

The evaluation loop handles metrics similarly:

1. Model's `eval_fn` produces metrics for each batch
2. Trainer merges metrics across evaluation batches
3. `MetricsManager` writes metrics summary at the end of evaluation

Sources: [t5x/trainer.py:605-649](), [t5x/trainer.py:899-917]()

## Time-based Metrics

Time-based metrics are handled specially in T5X because JAX's JIT compilation model makes it challenging to measure real-time execution:

```mermaid
flowchart TD
    subgraph "Time Tracking"
        AsyncTimer["_AsyncTimer"]
        DurationStart["start_duration_timer()"]
        DurationStop["stop()"]
    end

    subgraph "Time Metrics Flow"
        MetricsIn["Raw Metrics Dict"]
        SetDuration["set_time_metrics_duration()"]
        SetSteps["set_step_metrics_num_steps()"]
        MetricsOut["Final Metrics Dict"]
    end

    MetricsIn --> SetDuration
    SetDuration --> SetSteps
    SetSteps --> MetricsOut
    
    DurationStart -->|"records start time"| AsyncTimer
    AsyncTimer -->|"computes duration"| DurationStop
    DurationStop -->|"provides duration"| SetDuration
```

Sources: [t5x/trainer.py:235-287](), [t5x/metrics.py:144-246](), [t5x/trainer.py:402-429]()

### Handling Time in JIT-compiled Code

The challenge with time-based metrics in JAX is that normal time measurements would be evaluated during compilation rather than execution. T5X solves this with:

1. The `_AsyncTimer` class which measures time between async JAX operations
2. The `Time` and related metric classes that store duration
3. Explicit duration setting via `set_time_metrics_duration`
4. Background thread computation via `MetricsManager._summary_pool`

This approach ensures accurate time-based metrics even with JAX's compilation model.

Sources: [t5x/trainer.py:235-287](), [t5x/metrics.py:144-246]()

## Example Usage

### Example 1: Basic Metrics Computation

```python
# Create and update a Sum metric
loss_metric = metrics.Sum.from_model_output(batch_loss)

# Create and update an AveragePerStep metric
accuracy_metric = metrics.AveragePerStep.from_model_output(batch_accuracy)

# Merge metrics from multiple steps
metrics_dict = {'loss': loss_metric, 'accuracy': accuracy_metric}
updated_metrics = merge_metrics(metrics_dict, new_metrics_dict)

# Set steps information for proper computation
updated_metrics = metrics.set_step_metrics_num_steps(updated_metrics, num_steps)
```

### Example 2: Using MetricsManager

```python
# Initialize a metrics manager
metrics_manager = MetricsManager('train', summary_dir='/path/to/logs')

# Start timing
metrics_manager.start_duration_timer()

# ...perform training steps...

# Write metrics summary
metrics_manager.write_metrics_summary(metrics_dict, step=current_step, num_steps=num_steps)

# Flush to ensure writing
metrics_manager.flush()
```

## Actions Based on Metrics

T5X includes actions that can be triggered based on metrics values:

- `EarlyStoppingAction`: Stops training when a metric isn't improving
- `TerminateOnNanAction`: Stops training when NaN values are detected in metrics

These actions are particularly useful for long-running training jobs to prevent wasted compute resources.

Sources: [t5x/trainer.py:1063-1285]()

## Common Metrics

| Metric Name | Type | Description |
|-------------|------|-------------|
| `loss` | `Sum` or `AveragePerStep` | Model loss |
| `accuracy` | `Sum` or `AveragePerStep` | Model accuracy |
| `learning_rate` | `Average` | Current learning rate |
| `learning_rate/current` | `LastValue` | Most recent learning rate |
| `steps_per_second` | `StepsPerTime` | Training throughput |
| `timing/compilation_seconds` | Scalar | Time spent on compilation |
| `timing/uptime` | `LastValue` | Total training time |
| `weight_*` | Various | Weight statistics |

Sources: [t5x/trainer.py:884-895](), [t5x/trainer.py:151-232](), [t5x/trainer.py:573-575]()

## Customizing Metrics

To add custom metrics to your T5X model:

1. Create a subclass of an appropriate T5X metric class
2. Return metrics in your model's `loss_fn` or `eval_fn`
3. Metrics will automatically be collected and reported by the trainer

Metrics can be arbitrary nested dictionaries of metric objects, which will be properly merged and processed by the metrics system.

---

# Page: Train State and Optimizers

# Train State and Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/adafactor_test.py](t5x/adafactor_test.py)
- [t5x/optimizers.py](t5x/optimizers.py)
- [t5x/optimizers_test.py](t5x/optimizers_test.py)
- [t5x/train_state.py](t5x/train_state.py)
- [t5x/train_state_test.py](t5x/train_state_test.py)

</details>



This page documents the train state management and optimization components in T5X. It explains how model parameters, optimizer states, and training progress are represented, tracked, and updated during training. This system sits at the heart of T5X's training infrastructure, bridging model definitions with the training loop.

For information about the overall training loop, see [Training Loop](#3.1). For details on model architecture, see [Base Model Architecture](#4.1).

## 1. Train State Overview

The train state is a crucial concept in T5X that encapsulates the complete state of a model during training or inference. It includes model parameters, optimizer states, training step counter, and any additional mutable state.

```mermaid
classDiagram
    class TrainState {
        <<Protocol>>
        +step: ndarray
        +params: FrozenVariableDict
        +param_states: FrozenVariableDict
        +flax_mutables: FrozenVariableDict
        +state_dict()
        +restore_state()
        +replace_params()
        +replace_flax_mutables()
        +replace_step()
        +apply_gradient()
        +as_logical_axes()
    }
    
    class FlaxOptimTrainState {
        -_optimizer: OptimizerType
        +params_axes: FrozenVariableDict
        +flax_mutables: FrozenDict
        +flax_mutables_axes: FrozenVariableDict
        +create()
        +state_dict()
        +restore_state()
    }
    
    class InferenceState {
        +step: ndarray
        +params: FrozenVariableDict
        +params_axes: FrozenVariableDict
        +flax_mutables: FrozenDict
        +flax_mutables_axes: FrozenVariableDict
        +create()
        +state_dict()
        +restore_state()
    }
    
    TrainState <|.. FlaxOptimTrainState
    TrainState <|.. InferenceState
```

Sources: [t5x/train_state.py:36-85](), [t5x/train_state.py:115-231](), [t5x/train_state.py:234-318]()

### 1.1 TrainState Protocol

The `TrainState` protocol defines the interface that all train state implementations must follow. It serves as a runtime-checkable protocol to ensure consistency across different implementations.

Key properties:
- `step`: Current training step counter
- `params`: Model parameters
- `param_states`: Optimizer states for parameters
- `flax_mutables`: Flax mutable collections (e.g., batch stats for batch normalization)

Key methods:
- `state_dict()`: Converts state to a serializable dictionary
- `restore_state()`: Restores state from a dictionary
- `apply_gradient()`: Updates parameters using gradients
- `as_logical_axes()`: Provides logical axes for partitioning

Sources: [t5x/train_state.py:36-85]()

### 1.2 FlaxOptimTrainState

`FlaxOptimTrainState` is the primary implementation used during training. It contains an optimizer instance that manages parameter updates.

Key features:
- Wraps a Flax optimizer 
- Tracks partitioning information with `params_axes`
- Provides methods for state serialization and deserialization
- Handles gradient application through the optimizer

```python
# Example initialization
train_state = FlaxOptimTrainState.create(
    optimizer_def=optimizers.adam(0.1),
    model_variables={'params': params, 'batch_stats': batch_stats}
)
```

Sources: [t5x/train_state.py:115-231](), [t5x/train_state_test.py:33-465]()

### 1.3 InferenceState

`InferenceState` is a lightweight implementation for inference. It doesn't contain optimizer state or methods for applying gradients.

Key features:
- Stores only parameters and step counter
- Used for efficient serving and evaluation
- Compatible state dictionary format with `FlaxOptimTrainState`

Sources: [t5x/train_state.py:234-318](), [t5x/train_state_test.py:467-657]()

## 2. Optimizers

T5X provides a flexible optimizer system that supports both Optax optimizers through wrappers and some custom implementations.

```mermaid
classDiagram
    class OptimizerDef {
        <<Abstract>>
        +hyper_params
        +init_state()
        +apply_gradient()
        +update_hyper_params()
        +create()
        +derive_logical_axes()
    }
    
    class Optimizer {
        +optimizer_def: OptimizerDef
        +state: OptimizerState
        +target: Any
        +apply_gradient()
        +state_dict()
        +restore_state()
    }
    
    class OptimizerState {
        +step: ndarray
        +param_states: Any
    }
    
    class OptaxWrapper {
        -optax_optimizer: GradientTransformation
        +init_state()
        +apply_gradient()
        +derive_logical_axes()
    }
    
    class MultiOptimizer {
        -traversals
        -sub_optimizers
        +init_state()
        +apply_gradient()
        +update_hyper_params()
    }
    
    OptimizerDef <|-- OptaxWrapper
    OptimizerDef <|-- MultiOptimizer
    OptimizerDef ..> Optimizer: creates
    Optimizer o-- OptimizerState: contains
```

Sources: [t5x/optimizers.py:46-165](), [t5x/optimizers.py:379-525](), [t5x/optimizers.py:636-796]()

### 2.1 Core Optimizer Components

T5X's optimizer system is built around several key classes:

- `OptimizerDef`: Base class for optimizer definitions
- `OptimizerState`: Stores optimizer state (step count and parameter states)
- `Optimizer`: Combines optimizer definition, state, and target parameters

Sources: [t5x/optimizers.py:46-165]()

### 2.2 Optax Integration

T5X integrates with [Optax](https://github.com/deepmind/optax), a popular JAX optimization library, through `OptaxWrapper`. This allows T5X to leverage Optax's wide range of optimizers while maintaining compatibility with T5X's partitioning system.

```python
# Example of using an Optax optimizer in T5X
optimizer_def = optimizers.OptaxWrapper(optax.adam(learning_rate=0.01))
```

Optax optimizers available through wrappers:
- `adam`, `adamw`, `adabelief`
- `sgd`, `lion`, `lamb`
- `rmsprop`, `radam`, `yogi`
- And many more

Sources: [t5x/optimizers.py:379-525](), [t5x/optimizers.py:556-572]()

### 2.3 Optimizer State Partitioning

One of the key features of T5X optimizers is support for partitioning optimizer states across devices. The `OptaxStatePartitionRules` class defines how different optimizer states should be partitioned.

```mermaid
flowchart TD
    subgraph "Optimizer State Partitioning"
        A["User-defined\nPartitioning Rules"] --> B["derive_logical_axes()"]
        B --> C["OptaxStatePartitionRules"]
        C --> D["Partitioned\nOptimizer State"]
    end
    
    subgraph "Flax Parameters"
        E["Model Parameters\nWith AxisMetadata"] --> F["get_axis_names()"]
        F --> G["PartitionSpec Trees"]
        G --> B
    end
```

Sources: [t5x/optimizers.py:184-367]()

### 2.4 MultiOptimizer

T5X provides a `MultiOptimizer` that allows applying different optimization strategies to different parts of the model. This is useful for tasks like:

- Using different learning rates for different layers
- Freezing specific parts of the model
- Applying weight decay selectively

Sources: [t5x/optimizers.py:636-796]()

## 3. Train State Lifecycle

The train state goes through several phases during training:

```mermaid
stateDiagram-v2
    [*] --> Creation: create()
    Creation --> Training: apply_gradient()
    Training --> Training: apply_gradient()
    Training --> Checkpointing: state_dict()
    Checkpointing --> Training: restore_state()
    Training --> Inference: convert to InferenceState
    Inference --> [*]
```

### 3.1 Creation and Initialization

Train states are typically created using the `create()` class method:

```python
# Create a FlaxOptimTrainState
train_state = FlaxOptimTrainState.create(
    optimizer_def,  # Optimizer definition 
    model_variables  # Dict with 'params' and optional extras
)
```

The creation process:
1. Extracts parameters and other variables
2. Initializes the optimizer with parameters
3. Sets up partitioning information if available
4. Returns the complete train state

Sources: [t5x/train_state.py:126-168](), [t5x/train_state.py:243-267]()

### 3.2 Gradient Application

During training, gradients are applied using the `apply_gradient()` method:

```python
# Update train state with gradients
new_train_state = train_state.apply_gradient(
    grads,  # Parameter gradients
    learning_rate=lr_fn(step),  # Current learning rate
    flax_mutables=updated_mutables  # Updated mutable state
)
```

This method:
1. Delegates to the optimizer to compute parameter updates
2. Updates the step counter
3. Updates any mutable state
4. Returns a new train state with updated values

Sources: [t5x/train_state.py:188-194](), [t5x/optimizers.py:137-155]()

### 3.3 Serialization and Checkpointing

Train states can be serialized to and from dictionaries for checkpointing:

```python
# Save state
state_dict = train_state.state_dict()

# Restore state
restored_train_state = train_state.restore_state(state_dict)
```

The serialization process handles both the model parameters and optimizer states.

Sources: [t5x/train_state.py:182-186](), [t5x/train_state.py:209-216](), [t5x/optimizers.py:97-118]()

## 4. Advanced Features

### 4.1 Logical Axes for Partitioning

T5X uses a system of logical axes to represent how parameters and optimizer states should be partitioned across devices.

The `as_logical_axes()` method converts a train state to its logical axis representation, which can then be used by the partitioning system to determine the physical layout.

```mermaid
flowchart LR
    A["Model with\nAxisMetadata"] --> B["TrainState"]
    B --> C["as_logical_axes()"]
    C --> D["PartitionSpec\nTrain State"]
    D --> E["Partitioner"]
    E --> F["Partitioned\nComputation"]
```

Sources: [t5x/train_state.py:218-231](), [t5x/train_state.py:308-318](), [t5x/optimizers.py:427-451]()

### 4.2 Parameter Transformation

Train states provide methods to transform parameters and other state:

- `replace_params()`: Replaces the parameter dictionary
- `replace_step()`: Updates the step counter
- `replace_flax_mutables()`: Updates mutable state

These methods are useful for tasks like:
- Fine-tuning from pre-trained models
- Resuming interrupted training
- Parameter freezing and surgery

Sources: [t5x/train_state.py:196-202](), [t5x/train_state.py:204-207](), [t5x/train_state.py:291-297](), [t5x/train_state.py:288-290]()

## 5. Integration with Training System

The train state is a central component in the T5X training system:

```mermaid
flowchart TD
    A["Model Definition"] --> B["TrainStateInitializer"]
    C["Datasets"] --> D["Training Loop"]
    B --> E["Initial TrainState"]
    E --> D
    D --> F["Updated TrainState"]
    F --> G["Checkpointer"]
    G --> H["Checkpoint Files"]
    F --> D
```

The `Trainer` class in T5X manages this lifecycle, using the train state to:
1. Track training progress
2. Apply gradients to update parameters
3. Periodically checkpoint the state
4. Report metrics

Sources: [t5x/optimizers_test.py:314-338]()

## Summary

The train state and optimizer components form the backbone of the T5X training system, providing:

1. A consistent interface for tracking training state
2. Efficient parameter updates through various optimizers
3. Serialization for checkpointing and resuming
4. Integration with JAX's SPMD partitioning system

This design allows T5X to efficiently train large language models across multiple accelerator devices while maintaining a clean and modular code structure.

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models.md](docs/models.md)
- [docs/usage/decoding.md](docs/usage/decoding.md)
- [docs/usage/eval.md](docs/usage/eval.md)
- [docs/usage/finetune.md](docs/usage/finetune.md)
- [docs/usage/gin.md](docs/usage/gin.md)
- [docs/usage/infer-files.md](docs/usage/infer-files.md)
- [docs/usage/infer-seqio.md](docs/usage/infer-seqio.md)
- [docs/usage/metrics.md](docs/usage/metrics.md)
- [docs/usage/partitioning.md](docs/usage/partitioning.md)
- [docs/usage/pretrain.md](docs/usage/pretrain.md)
- [t5x/decoding.py](t5x/decoding.py)
- [t5x/decoding_test.py](t5x/decoding_test.py)
- [t5x/models.py](t5x/models.py)
- [t5x/models_test.py](t5x/models_test.py)

</details>



This document provides an overview of the model architecture system in T5X, explaining the types of models available, their interfaces, and how they interact with other components of the framework. For information about specific model configurations and pre-trained models, see the models documentation that lists available checkpoints.

## Model Architecture Overview

T5X models are built around a flexible architecture that provides abstractions for Transformer-based sequence models. The framework supports both encoder-decoder models (like T5) and decoder-only language models, with a common interface for training, evaluation, and inference.

```mermaid
classDiagram
    class BaseModel {
        <<abstract>>
        +loss_fn()
        +eval_fn()
        +predict_batch()
        +predict_batch_with_aux()
        +score_batch()
        +get_initial_variables()
    }
    
    class BaseTransformerModel {
        <<abstract>>
        +_compute_logits()
        +_compute_metrics()
    }
    
    class EncoderDecoderModel {
        +module
        +predict_batch_with_aux()
        +score_batch()
        +get_initial_variables()
    }
    
    class DecoderOnlyModel {
        +module
        +predict_batch_with_aux()
        +score_batch()
        +get_initial_variables()
    }
    
    BaseModel <|-- BaseTransformerModel
    BaseTransformerModel <|-- EncoderDecoderModel
    BaseTransformerModel <|-- DecoderOnlyModel
```

Sources: [t5x/models.py:113-233](). [t5x/models.py:236-357](). [t5x/models.py:364-812](). [t5x/models.py:815-1003]().

## Core Model Classes

### BaseModel

`BaseModel` is the abstract base class that defines the interface that all T5X models must implement. It provides methods for:

- Computing loss and metrics on input batches
- Making predictions
- Scoring sequences (computing log-probabilities)
- Getting initial variables (model weights)

Each model is initialized with an `optimizer_def` that defines how parameter updates are computed during training.

Key methods:
- `loss_fn`: Computes loss and metrics on a batch
- `eval_fn`: Evaluates the model on a batch (similar to `loss_fn` but with dropout disabled)
- `predict_batch`: Generates predictions for a batch of inputs
- `predict_batch_with_aux`: Generates predictions with auxiliary outputs (e.g., scores)
- `score_batch`: Computes log-likelihood scores for sequences
- `get_initial_variables`: Creates initial model variables

Sources: [t5x/models.py:113-233]().

### BaseTransformerModel

`BaseTransformerModel` extends `BaseModel` with common functionality for Transformer-based models. It adds methods for computing logits (model outputs before softmax) and computing metrics. 

This class provides a standard implementation of `loss_fn` that uses a cross-entropy loss with optional label smoothing and z-loss (for numerical stability). Implementations must provide a `_compute_logits` method.

Additional key methods:
- `_compute_logits`: Abstract method that computes logits from inputs
- `_compute_metrics`: Computes metrics from logits and targets

Sources: [t5x/models.py:236-357]().

### EncoderDecoderModel

`EncoderDecoderModel` implements a standard encoder-decoder Transformer architecture like the one used in T5. It processes input sequences with an encoder and generates output sequences with a decoder.

This class handles:
- Initializing the model with appropriate vocabularies
- Computing logits for both training and inference
- Computing sequence scores for evaluation
- Managing the decoding process (beam search or sampling)

Key functionality includes:
- Support for beam search and other decoding methods
- Prompt-based generation (through `prompt_with_targets`)
- Handling of encoder-decoder attention caching for faster inference

Sources: [t5x/models.py:364-812]().

### DecoderOnlyModel

`DecoderOnlyModel` implements a decoder-only architecture similar to traditional language models or the "Prefix LM" architecture from the T5 paper. It processes a single sequence of tokens where some tokens may be treated as "inputs" (bidirectional attention) and others as "targets" (causal attention).

This class handles:
- Computing causal or bidirectional attention patterns
- Managing the auto-regressive decoding process
- Computing sequence log-probabilities for tasks like language modeling

The decoder-only architecture is useful for:
- Traditional language modeling tasks
- Prefix language modeling (where context is processed bidirectionally)
- Applications where the distinction between "encoder" and "decoder" isn't needed

Sources: [t5x/models.py:815-1003]().

## Decoding Process

T5X models support various decoding strategies, including beam search and temperature sampling. The decoding process converts token IDs into logits (scores for each vocabulary item) and then samples or searches for the most likely sequence.

```mermaid
flowchart TD
    subgraph Dec["Decoding Process"]
        direction LR
        Inputs["Input Tokens"] --> TokensToLogits["Tokens To Logits <br> Function"]
        TokensToLogits --> DecodeFn["Decode Function <br> (beam_search/temperature_sample)"]
        DecodeFn --> Outputs["Output Sequences"]
        
        subgraph Cache["Decoding Cache"]
            KVCache["Key-Value Cache"]
            PositionIdx["Position Index"]
        end
        
        TokensToLogits <-->|"update"| Cache
        DecodeFn -->|"manages"| Cache
    end
```

The decoding process involves:

1. **Tokens to Logits Conversion**: A function that takes the current token IDs and cache, and returns the next-token logits
2. **Decoding Strategy**: Algorithms like beam search or temperature sampling that determine which tokens to generate
3. **Cache Management**: Maintaining a cache of key-value pairs from previous attention computations for efficiency

### Decoding Strategies

T5X provides two main decoding strategies:

1. **Beam Search**: Maintains multiple "beams" (partial sequences) and expands the most promising ones at each step
2. **Temperature Sampling**: Samples from the probability distribution, with parameters like temperature, top-k, and top-p filtering

The decoding strategy is configured through the `decode_fn` parameter of the model, and additional parameters can be passed through `decoder_params`.

Sources: [t5x/decoding.py:15-135](). [t5x/decoding.py:723-1157](). [t5x/models.py:373-383]().

## Model Interaction with Other Components

Models in T5X interact with several other components of the system, particularly the training system and the data pipeline.

```mermaid
flowchart TD
    subgraph ModelSystem["Model System"]
        direction TB
        BaseModel["BaseModel"]
        ModelParams["Model Parameters"]
        DecodingFn["Decoding Functions"]
    end
    
    subgraph Training["Training System"]
        direction TB
        Trainer["Trainer"]
        Optimizer["Optimizer"]
        TrainState["Train State"]
        Partitioner["Partitioner"]
    end
    
    subgraph Data["Data Pipeline"]
        direction TB
        FeatureConverter["Feature Converter"]
        TaskMixture["Tasks/Mixtures"]
        Batch["Batched Examples"]
    end
    
    TaskMixture -->|"processed by"| FeatureConverter
    FeatureConverter -->|"creates"| Batch
    Batch -->|"input to"| Trainer
    
    Trainer -->|"calls"| BaseModel
    BaseModel -->|"uses"| ModelParams
    BaseModel -->|"uses"| DecodingFn
    
    Trainer -->|"updates"| TrainState
    TrainState -->|"contains"| ModelParams
    TrainState -->|"contains"| Optimizer
    
    Partitioner -->|"partitions"| ModelParams
```

### Feature Converters

Each model type defines a `FEATURE_CONVERTER_CLS` that specifies how input examples should be preprocessed before being fed to the model. For example:

- `EncoderDecoderModel` uses `seqio.EncDecFeatureConverter`
- `DecoderOnlyModel` uses `seqio.DecoderFeatureConverter`

The feature converter handles tasks like adding the appropriate special tokens, padding, and formatting the inputs and targets as expected by the model.

Sources: [t5x/models.py:367](). [t5x/models.py:829]().

### Training Loop Integration

Models provide the `loss_fn` method which is called by the trainer during training. This method:

1. Computes logits for the current batch
2. Calculates loss using cross-entropy with optional label smoothing and z-loss
3. Computes metrics like accuracy and token counts
4. Returns the loss and metrics for optimization and logging

During evaluation and inference, the trainer calls `eval_fn`, `predict_batch`, or `predict_batch_with_aux` depending on the operation being performed.

Sources: [t5x/models.py:288-337](). [t5x/models.py:154-175]().

## Using Models in T5X

### Model Configuration

Models are typically configured using Gin files. The configuration specifies the model architecture, vocabulary, optimizer, and other parameters. For example:

```gin
# Configure an EncoderDecoderModel
models.EncoderDecoderModel:
  module = @network.Transformer()
  input_vocabulary = @seqio.SentencePieceVocabulary()
  output_vocabulary = @seqio.SentencePieceVocabulary()
  optimizer_def = @optimizers.AdamW()
  decode_fn = @decoding.beam_search
```

### Instantiating Models

Models can be instantiated programmatically by providing the required parameters:

```python
model = models.EncoderDecoderModel(
    module=network.Transformer(...),
    input_vocabulary=vocab,
    output_vocabulary=vocab,
    optimizer_def=optimizers.AdamW(...),
    decode_fn=decoding.beam_search
)
```

### Customizing Decoding

The decoding behavior can be customized by providing a different `decode_fn` or by passing parameters through `decoder_params`:

```python
# Use temperature sampling instead of beam search
model = models.EncoderDecoderModel(
    ...,
    decode_fn=decoding.temperature_sample
)

# Configure decoding parameters
predictions = model.predict_batch_with_aux(
    params=params,
    batch=batch,
    decoder_params={
        'temperature': 0.8,
        'topk': 40,
    }
)
```

Sources: [t5x/models.py:583-644](). [t5x/decoding.py:115-344]().

## Model Evaluation and Scoring

Models provide methods for evaluating and scoring sequences:

- `eval_fn`: Computes loss and metrics on a batch (used for evaluation during training)
- `score_batch`: Computes log-likelihood scores for sequences (useful for tasks like perplexity calculation)

Scoring is done by computing the cross-entropy loss without teacher forcing and then summing the per-token scores to get a sequence-level score.

Sources: [t5x/models.py:154-175](). [t5x/models.py:760-812](). [t5x/models.py:948-1003]().

## Model Integration with Partitioning

Large models can be partitioned across multiple devices using T5X's partitioning system. Models interact with this system through:

1. Providing logical axis annotations for model parameters
2. Using the partitioner for parameter initialization and computation
3. Supporting efficient partitioned decoding

The partitioning system enables training and inference with models that are too large to fit on a single accelerator.

Sources: [docs/usage/partitioning.md:1-101]().

## Summary

T5X provides a flexible model architecture system that can represent various Transformer-based architectures. The core classes are:

- `BaseModel`: The abstract interface for all models
- `BaseTransformerModel`: Common functionality for Transformer models
- `EncoderDecoderModel`: Implementation of encoder-decoder models like T5
- `DecoderOnlyModel`: Implementation of decoder-only language models

Models integrate with the rest of the T5X system through well-defined interfaces for training, evaluation, and inference, making it easy to experiment with different architectures and decoding strategies.

---

# Page: Base Model Architecture

# Base Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/decoding.py](t5x/decoding.py)
- [t5x/decoding_test.py](t5x/decoding_test.py)
- [t5x/models.py](t5x/models.py)
- [t5x/models_test.py](t5x/models_test.py)

</details>



This page documents the base model architecture in T5X, which defines the core model classes and interfaces used throughout the codebase. It covers the model hierarchy, the key functionalities of base models, and the concrete model implementations. For information about decoding strategies used with these models, see [Decoding Strategies](#4.2). For details on the network layers used by these models, see [Network Layers](#4.3).

## Model Class Hierarchy

T5X defines a clear hierarchy of model classes that provide increasingly specific functionality for different types of models.

```mermaid
classDiagram
    direction TB
    BaseModel <|-- BaseTransformerModel
    BaseTransformerModel <|-- EncoderDecoderModel
    BaseTransformerModel <|-- DecoderOnlyModel
    
    class BaseModel {
        +loss_fn(params, batch, dropout_rng)
        +eval_fn(params, batch)
        +predict_batch(params, batch, rng)
        +predict_batch_with_aux(params, batch, rng)
        +score_batch(params, batch)
        +get_initial_variables(rng, input_shapes, input_types)
    }
    
    class BaseTransformerModel {
        +_compute_logits(params, batch, dropout_rng)
        +_compute_metrics(logits, targets, mask, loss, z_loss)
    }
    
    class EncoderDecoderModel {
        +_compute_logits_from_slice(...)
        +_compute_kv_cache(...)
    }
    
    class DecoderOnlyModel {
        +_compute_logits_from_slice(...)
        +_compute_kv_cache(...)
        +_get_decoder_causal_attention(...)
    }
```

Sources: [t5x/models.py:113-233](), [t5x/models.py:236-357](), [t5x/models.py:364-813](), [t5x/models.py:815-1246]()

## BaseModel

The `BaseModel` is an abstract base class that defines the core interface for all models in T5X. It wraps a Flax module and provides methods for computing loss, evaluating metrics, making predictions, and scoring sequences.

Key methods:

| Method | Purpose |
|--------|---------|
| `loss_fn` | Computes loss and metrics for a batch |
| `eval_fn` | Evaluates model on a batch (defaults to `loss_fn` with dropout disabled) |
| `predict_batch` | Generates predictions for a batch |
| `predict_batch_with_aux` | Generates predictions with auxiliary outputs |
| `score_batch` | Computes log likelihood scores for a batch |
| `get_initial_variables` | Creates initial model variables |

All model subclasses must implement the abstract methods: `loss_fn`, `predict_batch_with_aux`, `score_batch`, and `get_initial_variables`.

Sources: [t5x/models.py:113-233]()

## BaseTransformerModel

The `BaseTransformerModel` extends `BaseModel` with functionality specific to transformer architectures. It adds methods for computing logits from inputs and computing metrics from logits and targets.

```mermaid
flowchart TD
    Input["Input Batch"] --> Compute["_compute_logits(params, batch, dropout_rng)"]
    Compute --> Logits["Logits"]
    Logits --> Loss["loss_fn(...)"]
    Logits --> Metrics["_compute_metrics(logits, targets, mask, loss, z_loss)"]
    Loss --> TotalLoss["Loss Value"]
    Metrics --> MetricsMap["Metrics Map"]
    TotalLoss --> Return["Return (loss, metrics)"]
    MetricsMap --> Return
```

The class specifies a framework for transformer models by:

1. Defining an abstract `_compute_logits` method that subclasses must implement
2. Providing a `loss_fn` that uses cross-entropy loss with optional label smoothing and z-loss
3. Implementing metrics computation based on logits and targets

Sources: [t5x/models.py:236-357]()

## Model Implementations

T5X provides two main model implementations: `EncoderDecoderModel` and `DecoderOnlyModel`.

### EncoderDecoderModel

The `EncoderDecoderModel` implements a transformer model with separate encoder and decoder components, suitable for sequence-to-sequence tasks like translation and summarization.

```mermaid
sequenceDiagram
    participant Input as "Input Sequence"
    participant Encoder as "Encoder"
    participant Decoder as "Decoder"
    participant Output as "Output Sequence"

    Input->>Encoder: encoder_input_tokens
    Encoder->>Encoder: Self Attention
    Encoder->>Decoder: encoded_inputs
    Decoder->>Decoder: Masked Self Attention
    Decoder->>Decoder: Cross Attention with Encoder
    Decoder->>Output: Logits/Predictions
```

Key features:

- Processes separate encoder and decoder inputs
- Uses the standard encoder-decoder attention mechanism
- Supports both training (teacher forcing) and inference (autoregressive decoding)
- Implements caching mechanisms for efficient decoding
- Compatible with various decoding strategies (beam search, sampling)

Sources: [t5x/models.py:364-813]()

### DecoderOnlyModel

The `DecoderOnlyModel` implements a transformer model with only a decoder component, suitable for language modeling and generative tasks.

```mermaid
flowchart LR
    subgraph DecoderOnlyModel["DecoderOnlyModel"]
        direction TB
        Input["Input tokens"] --> Attention["Self-attention\n(masked or bidirectional)"]
        Attention --> FF["Feed-forward layers"]
        FF --> Logits["Output logits"]
    end
    
    subgraph Modes["Attention Modes"]
        direction TB
        Default["Default mode:\nFully causal attention"]
        Prefix["Prefix LM mode:\nBidirectional attention in inputs\nCausal attention elsewhere"]
    end
    
    DecoderOnlyModel --- Modes
```

Key features:

- Processes a single sequence of tokens
- By default, uses causal masking where each position can only attend to previous positions
- Supports an optional "prefix LM" mode with bidirectional attention in the input region
- Uses `decoder_causal_attention` to distinguish between input/prefix (bidirectional) and target/generation regions
- Implements specialized caching for efficient autoregressive generation

Sources: [t5x/models.py:815-1246]()

## Interaction with Decoding Strategies

Both model implementations interact with decoding strategies (e.g., beam search, temperature sampling) defined in the `decoding.py` module.

```mermaid
flowchart TD
    Model["Model (EncoderDecoderModel\nor DecoderOnlyModel)"] --> Predict["predict_batch_with_aux()"]
    Predict --> PrepareDecode["Prepare for decoding\n1. Compute encoder outputs\n2. Initialize cache\n3. Prepare decoder inputs"]
    PrepareDecode --> TokensToLogits["tokens_to_logits function\n(_compute_logits_from_slice)"]
    TokensToLogits --> Decode["decode_fn\n(beam_search or temperature_sample)"]
    Decode --> Output["Decoded sequences"]
    
    subgraph DecodingMethods["Decoding Methods"]
        BeamSearch["beam_search()"]
        TempSample["temperature_sample()"]
    end
    
    Decode --- DecodingMethods
```

Each model implementation provides:

1. A method to convert a slice of tokens to logits (`_compute_logits_from_slice`)
2. A method to initialize and manage key-value caches (`_compute_kv_cache`)
3. Integration with different decoding strategies through the `predict_batch_with_aux` method

Sources: [t5x/models.py:484-757](), [t5x/models.py:1085-1245](), [t5x/decoding.py:115-716](), [t5x/decoding.py:1131-1473]()

## Model Initialization and Variables

Both model types provide methods for creating initial variables based on input shapes and types. This initialization is crucial for creating the train state and partitioning the model across devices.

```mermaid
flowchart TD
    Shapes["Input shapes\nand types"] --> InitVars["get_initial_variables()"]
    InitVars --> ModuleInit["module.init()"]
    ModuleInit --> Variables["Initial variables"]
    Variables --> Params["params"]
    Variables --> Cache["cache (for decoding)"]
```

For `EncoderDecoderModel`, initialization includes:
- Processing encoder and decoder input shapes
- Handling optional position embeddings and segment IDs
- Initializing the module with appropriate dummy inputs

For `DecoderOnlyModel`, initialization is simpler:
- Processing decoder input shapes
- Initializing the module with a single set of dummy inputs

Sources: [t5x/models.py:400-454](), [t5x/models.py:861-877]()

## Loss Computation and Metrics

Both model types compute losses using cross-entropy with optional label smoothing and z-loss (a regularization technique). The `BaseTransformerModel` provides a common framework for computing metrics.

```mermaid
flowchart TD
    Logits["Logits from model"] --> CrossEntropy["Cross entropy loss"]
    CrossEntropy --> Optional["Optional components"]
    Optional --> LabelSmoothing["Label smoothing"]
    Optional --> ZLoss["Z-loss regularization"]
    Optional --> Normalization["Loss normalization"]
    Normalization --> FinalLoss["Final loss value"]
    
    Logits --> Metrics["Metrics computation"]
    Metrics --> Accuracy["Accuracy"]
    Metrics --> Perplexity["Perplexity"]
    Metrics --> ExampleCount["Example count"]
```

Common metrics include:
- Accuracy (exact match between predictions and targets)
- Loss metrics (raw loss values, z-loss)
- Perplexity (exponential of the average per-token loss)
- Example counting (total, padding, packed)

Sources: [t5x/models.py:288-337](), [t5x/models.py:339-356]()

## Inference and Scoring

Both model types support inference (prediction) and scoring of sequences.

For prediction:
1. The model encodes inputs (for `EncoderDecoderModel`) or prepares the decoder state
2. Initializes a cache for efficient autoregressive generation
3. Sets up a function that converts tokens to logits with the cache
4. Calls the appropriate decoding strategy (`beam_search` or `temperature_sample`)
5. Returns the decoded sequences and optionally scores

For scoring:
1. The model computes logits for the full sequence
2. Calculates token-level log probabilities
3. Sums the log probabilities (weighted by the token mask) to get sequence scores

Sources: [t5x/models.py:584-758](), [t5x/models.py:760-812](), [t5x/models.py:948-1004](), [t5x/models.py:1085-1245]()

## Integration with Training Pipeline

The models integrate with the training pipeline through their `loss_fn` method, which is called during the training step to compute gradients. The loss function:

1. Computes logits from the model
2. Applies cross-entropy loss with optional label smoothing and z-loss
3. Calculates metrics for monitoring training progress
4. Returns the loss value and metrics

This tight integration allows the training loop to be model-agnostic, working with any model that implements the required interface.

Sources: [t5x/models.py:288-337]()

---

# Page: Decoding Strategies

# Decoding Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/decoding.py](t5x/decoding.py)
- [t5x/decoding_test.py](t5x/decoding_test.py)
- [t5x/models.py](t5x/models.py)
- [t5x/models_test.py](t5x/models_test.py)

</details>



This page describes the text generation strategies implemented in the T5X framework. These strategies control how models generate sequences of tokens during inference. T5X supports several decoding algorithms with configurable parameters, enabling various trade-offs between diversity, quality, and computational efficiency.

For information about the inference pipeline more broadly, see [Inference Pipeline](#5.1).

## 1. Overview of Decoding in T5X

Decoding is the process of autoregressively generating tokens from a trained language model. In T5X, decoding strategies are implemented as functions that accept a partially-decoded sequence and produce the next tokens. The framework provides two main decoding approaches:

1. **Temperature sampling** - Sample tokens from model distribution, with optional manipulations like top-k and nucleus (top-p) sampling
2. **Beam search** - Maintain multiple sequence hypotheses and select the most probable sequences

```mermaid
flowchart TD
    subgraph "Inference Process"
        direction LR
        Input["Input Sequence"]
        Encoder["Encode Inputs"]
        Init["Initialize Cache"]
        Decoder["Decoding Loop"]
        Output["Output Sequence"]
        
        Input --> Encoder
        Encoder --> Init
        Init --> Decoder
        Decoder --> Output
    end
    
    subgraph "Decoding Strategies"
        direction TB
        TS["temperature_sample()"]
        BS["beam_search()"]
        T2L["tokens_to_logits()"]
        
        TS --> T2L
        BS --> T2L
        
        subgraph "Sampling Parameters"
            Temp["temperature"]
            TopK["top-k"]
            TopP["top-p (nucleus)"]
            Temp --- TopK
            TopK --- TopP
        end
        
        subgraph "Beam Parameters"
            BeamSize["num_decodes"]
            Alpha["alpha (length penalty)"]
            BeamSize --- Alpha
        end
        
        TS --- Temp
        BS --- BeamSize
    end
    
    Decoder --> TS
    Decoder --> BS
```

Sources: [t5x/decoding.py:14-113](). [t5x/models.py:14-213]().

## 2. Decoding Strategy Interfaces

T5X defines protocol interfaces for decoding functions and token-to-logits mappings:

```mermaid
classDiagram
    class TokensIdsToLogitsCallable {
        +__call__(decoding_state: DecodingState) Tuple[jnp.ndarray, Mapping]
    }
    
    class DecodeFnCallable {
        +__call__(inputs, cache, tokens_to_logits, eos_id, num_decodes, decode_rng, cache_offset, **kwargs) Tuple[jnp.ndarray, jnp.ndarray]
    }
    
    class DecodingState {
        +cur_index: jnp.ndarray
        +sequences: jnp.ndarray
        +cur_token: jnp.ndarray
        +cache: Mapping[str, jnp.ndarray]
    }
    
    DecodeFnCallable --> TokensIdsToLogitsCallable : uses
    TokensIdsToLogitsCallable --> DecodingState : operates on
```

Sources: [t5x/decoding.py:42-67](). [t5x/models.py:54-110]().

### Key Components

The decoding process relies on several key classes and state containers:

| Component | Description |
|-----------|-------------|
| `DecodingState` | Holds current state during decoding (token indices, sequences, cache) |
| `SamplingLoopState` | Tracks state for temperature sampling (step count, sequences, RNG, log probs) |
| `BeamState` | Manages state for beam search (live sequences, finished sequences, scores) |
| `TokensIdsToLogitsCallable` | Function interface that converts token IDs to next-token logits |
| `DecodeFnCallable` | Function interface for complete decoding algorithms |

Sources: [t5x/decoding.py:42-110](). [t5x/models.py:54-110]().

## 3. Temperature Sampling

Temperature sampling generates text by sampling from the model's output distribution at each step, with optional modifications to the distribution.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `temperature` | Controls randomness (higher = more random) | 1.0 |
| `topk` | If > 0, only sample from top k most probable tokens | 1 |
| `topp` | If > 0, only sample from smallest set of tokens whose cumulative probability exceeds p | 0.0 |
| `num_decodes` | Number of independent sequences to sample | 1 |
| `max_decode_steps` | Maximum number of decoding steps | None |

Sources: [t5x/decoding.py:115-339](). 

### Sampling Implementation

Temperature sampling is implemented as a JAX while loop that iteratively samples tokens from the model's distribution:

```mermaid
flowchart TD
    subgraph "temperature_sample()"
        direction TB
        Init["Initialize state"]
        Loop["sampling_loop_while"]
        Body["sampling_loop_body_fn()"]
        Final["Post-process output"]
        
        Init --> Loop
        Loop --> |"condition = ~all_sequences_ended"|Body
        Body --> Loop
        Loop --> Final
    end
    
    subgraph "sampling_loop_body_fn()"
        GetLogits["Get logits from tokens_to_logits"]
        ModLogits["Apply temperature/topk/topp"]
        Sample["Sample next token"]
        Update["Update sequence & state"]
        
        GetLogits --> ModLogits
        ModLogits --> Sample
        Sample --> Update
    end
    
    subgraph "DecodingState"
        direction LR
        CurIndex["cur_index"]
        Sequences["sequences"]
        CurToken["cur_token"]
        Cache["cache"]
    end
    
    Body --> GetLogits
    DecodingState --> GetLogits
    Update --> DecodingState
```

Sources: [t5x/decoding.py:412-716]().

## 4. Beam Search

Beam search maintains multiple candidate sequences at each step and selects the most probable sequences based on their cumulative log probabilities.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_decodes` | Number of beams | 4 |
| `alpha` | Length penalty coefficient | 0.6 |
| `max_decode_len` | Maximum sequence length | Based on input |
| `min_log_prob` | Minimum log probability threshold | -1.0e7 |

Sources: [t5x/decoding.py:1131-1197]().

### Beam Search Implementation

```mermaid
flowchart TD
    subgraph "beam_search()"
        direction TB
        Init["beam_init()"]
        Loop["beam_search_loop"]
        Body["beam_search_loop_body_fn()"]
        Final["Select top sequences"]
        
        Init --> Loop
        Loop --> |"condition = can_improve_scores()"|Body
        Body --> Loop
        Loop --> Final
    end
    
    subgraph "beam_search_loop_body_fn()"
        GetLogits["Get logits from tokens_to_logits"]
        BeamSearch["Get top-k beams"]
        Update["Update beam state"]
        
        GetLogits --> BeamSearch
        BeamSearch --> Update
    end
    
    subgraph "BeamState"
        direction LR
        CurIndex["cur_index"]
        LiveLogprobs["live_logprobs"]
        FinishedScores["finished_scores"]
        LiveSeqs["live_seqs"]
        FinishedSeqs["finished_seqs"]
        FinishedFlags["finished_flags"]
        Cache["cache"]
    end
    
    Body --> GetLogits
    BeamState --> GetLogits
    Update --> BeamState
```

Sources: [t5x/decoding.py:1001-1461]().

## 5. Integration with Model Classes

T5X models use decoding strategies through the `predict_batch` and `predict_batch_with_aux` methods:

```mermaid
classDiagram
    class BaseTransformerModel {
        +predict_batch(params, batch, rng) jnp.ndarray
        +predict_batch_with_aux(params, batch, rng) Tuple[jnp.ndarray, Mapping]
    }
    
    class EncoderDecoderModel {
        -_decode_fn: DecodeFnCallable
        -_compute_logits_from_slice() Tuple[jnp.ndarray, Mapping]
        +predict_batch_with_aux() Tuple[jnp.ndarray, Mapping]
    }
    
    class DecoderOnlyModel {
        -_decode_fn: DecodeFnCallable
        -_compute_logits_from_slice() Tuple[jnp.ndarray, Mapping]
        +predict_batch_with_aux() Tuple[jnp.ndarray, Mapping]
    }
    
    BaseTransformerModel <|-- EncoderDecoderModel
    BaseTransformerModel <|-- DecoderOnlyModel
```

The decoding process follows these steps:

1. Encode input if using an encoder-decoder model
2. Initialize decoding state and cache
3. Create a `tokens_to_logits` function that computes next-token logits
4. Call the decoding function (e.g., `beam_search` or `temperature_sample`)
5. Process the results and return predictions

Sources: [t5x/models.py:584-758](). [t5x/models.py:1084-1244]().

### Encoder-Decoder Model Decoding

```mermaid
sequenceDiagram
    participant Client
    participant Model as EncoderDecoderModel
    participant Encoder as module.encode
    participant Decoder as module.decode
    participant DecodeFn as self._decode_fn
    
    Client->>Model: predict_batch_with_aux(params, batch, ...)
    
    Model->>Encoder: encode input tokens
    Encoder-->>Model: encoded_inputs
    
    Model->>Model: _compute_kv_cache(params, encoded_inputs, ...)
    
    Model->>Model: create tokens_to_logits function
    
    Model->>DecodeFn: call with tokens_to_logits and parameters
    
    loop Decoding Loop
        DecodeFn->>Decoder: compute logits for current tokens
        Decoder-->>DecodeFn: logits, updated cache
        DecodeFn->>DecodeFn: select next tokens
    end
    
    DecodeFn-->>Model: sequences, scores
    Model-->>Client: processed sequences, auxiliary outputs
```

Sources: [t5x/models.py:584-758]().

### Decoder-Only Model Decoding

For decoder-only models, the process is similar but handles the prefilling of attention caches for prompt tokens:

```mermaid
sequenceDiagram
    participant Client
    participant Model as DecoderOnlyModel
    participant Prefill as module.apply(..., prefill=True)
    participant Decoder as module.apply
    participant DecodeFn as self._decode_fn
    
    Client->>Model: predict_batch_with_aux(params, batch, ...)
    
    Model->>Model: Extract prompt tokens from batch
    
    Model->>Model: _compute_kv_cache(params, inputs, attention_mask)
    Model->>Prefill: Prefill cache with prompt tokens
    Prefill-->>Model: prefilled_cache, initial_index
    
    Model->>Model: create tokens_to_logits function
    
    Model->>DecodeFn: call with tokens_to_logits and initial_index
    
    loop Decoding Loop
        DecodeFn->>Decoder: compute logits for current tokens
        Decoder-->>DecodeFn: logits, updated cache
        DecodeFn->>DecodeFn: select next tokens
    end
    
    DecodeFn-->>Model: sequences, scores
    Model->>Model: remove_prefix(sequences, initial_index)
    Model-->>Client: processed sequences, auxiliary outputs
```

Sources: [t5x/models.py:1084-1244]().

## 6. Decoding Utilities

T5X provides several utility functions for cache management and tensor manipulation during decoding:

| Function | Description |
|----------|-------------|
| `cache_map` | Applies a function to all elements in an attention cache |
| `add_beam_dim` | Adds a beam dimension to tensors for beam search |
| `flatten_beam_dim` | Flattens batch and beam dimensions |
| `unflatten_beam_dim` | Restructures a flat batch*beam dimension into separate dimensions |
| `flat_batch_beam_expand` | Expands batch elements by beam size |
| `gather_beams` | Gathers specific beam slices |
| `top_k_two_stage` | Optimized implementation of top-k for large tensors |
| `brevity_penalty` | Computes length penalty for beam search |

Sources: [t5x/decoding.py:723-967]().

## 7. Advanced Features

### Custom Callbacks

T5X decoding supports callback functions to modify the decoding process:

| Callback | Description |
|----------|-------------|
| `state_callback_fn` | Modifies the sampling loop state before each step |
| `logit_callback_fn` | Modifies logits before sampling |

Example use cases include:
- Implementing controlled generation techniques
- Monitoring or logging the decoding process
- Applying custom constraints or biases to generation

Sources: [t5x/decoding.py:330-338](). [t5x/decoding_test.py:139-212]().

### Prompt Prefilling

Both encoder-decoder and decoder-only models support efficient prompt prefilling, where the attention cache is initialized with prompt tokens to avoid recomputing them during generation:

```mermaid
flowchart LR
    subgraph "Prompt Prefilling"
        direction TB
        RawPrompt["Raw Prompt Tokens"]
        Fill["Prefill Cache"]
        InitIdx["initial_index = prompt_length"]
        GenStart["Start Generation from initial_index"]
        
        RawPrompt --> Fill
        Fill --> InitIdx
        InitIdx --> GenStart
    end
    
    subgraph "Without Prefilling"
        direction TB
        StdPrompt["Prompt Tokens"]
        Pad["Padding Tokens"]
        ForceStep["Force decode on prompt tokens"]
        StdGen["Generate remaining tokens"]
        
        StdPrompt --> ForceStep
        ForceStep --> StdGen
        Pad --> ForceStep
    end
```

Sources: [t5x/models.py:517-582](). [t5x/models.py:1006-1083]().

## 8. Usage Examples

### Basic Temperature Sampling

```python
# Model setup (simplified)
model = EncoderDecoderModel(
    module=transformer_module,
    input_vocabulary=vocab,
    output_vocabulary=vocab,
    optimizer_def=optimizer_def,
    decode_fn=decoding.temperature_sample  # Use temperature sampling
)

# Decoding parameters
decoder_params = {
    'temperature': 0.8,  # Control randomness
    'topk': 40,          # Sample from top 40 tokens
}

# Generate sequences
outputs = model.predict_batch(
    params,
    batch,
    rng=jax.random.PRNGKey(0),
    decoder_params=decoder_params
)
```

### Beam Search with Custom Parameters

```python
# Model setup (simplified)
model = EncoderDecoderModel(
    module=transformer_module,
    input_vocabulary=vocab,
    output_vocabulary=vocab,
    optimizer_def=optimizer_def,
    decode_fn=decoding.beam_search  # Use beam search
)

# Decoding parameters
decoder_params = {
    'alpha': 0.7,         # Length penalty
    'eos_id': vocab.eos_id,
}

# Generate sequences with all beam outputs
outputs, aux = model.predict_batch_with_aux(
    params,
    batch,
    num_decodes=4,        # Use 4 beams
    return_all_decodes=True,
    decoder_params=decoder_params
)

# Get scores for each sequence
scores = aux['scores']  # [batch, num_decodes]
```

Sources: [t5x/models.py:584-758](). [t5x/decoding.py:1131-1197](). [t5x/decoding.py:115-344]().

## 9. Performance Considerations

- **Beam search** generally produces higher quality outputs but requires more memory and computation than sampling.
- **Temperature sampling** is faster and can provide more diverse outputs, especially with higher temperature values.
- **Cache prefilling** significantly improves performance when generating from long prompts.
- Using **top-k** and **top-p** sampling can improve generation quality while maintaining diversity.
- The **batch size** and **beam size** significantly impact memory usage, especially with large models.

Sources: [t5x/decoding.py:723-967](). [t5x/models.py:517-582]().

---

# Page: Network Layers

# Network Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [t5x/binary_search.py](t5x/binary_search.py)
- [t5x/binary_search_test.py](t5x/binary_search_test.py)
- [t5x/examples/decoder_only/layers.py](t5x/examples/decoder_only/layers.py)
- [t5x/examples/decoder_only/layers_test.py](t5x/examples/decoder_only/layers_test.py)
- [t5x/examples/scalable_t5/layers.py](t5x/examples/scalable_t5/layers.py)
- [t5x/examples/scalable_t5/layers_test.py](t5x/examples/scalable_t5/layers_test.py)
- [t5x/examples/scalable_t5/network_test.py](t5x/examples/scalable_t5/network_test.py)
- [t5x/examples/t5/layers.py](t5x/examples/t5/layers.py)
- [t5x/examples/t5/layers_test.py](t5x/examples/t5/layers_test.py)
- [t5x/examples/t5/network_test.py](t5x/examples/t5/network_test.py)

</details>



This document describes the neural network layer implementations in T5X, which are the fundamental building blocks of transformer models like T5. These layers handle operations such as attention computation, token embedding, position encoding, and feed-forward transformations. For information about how these layers are assembled into complete model architectures, see [Base Model Architecture](#4.1).

## Core Network Layer Types

T5X implements several categories of neural network layers that form the building blocks of transformer architectures:

```mermaid
graph TD
    subgraph "Network Layers in T5X"
        Attention["Attention Mechanisms"]
        Embed["Embedding Layers"]
        FFN["Feed-Forward Networks"]
        Utility["Utility Layers"]
        Masks["Masking Mechanisms"]
    end
    
    subgraph "Attention Types"
        MHDPA["MultiHeadDotProductAttention"]
        DPA["dot_product_attention"]
    end
    
    subgraph "Embedding Types"
        TokenEmbed["Embed"]
        RelPos["RelativePositionBiases"]
    end
    
    subgraph "Feed-Forward"
        MLP["MlpBlock"]
    end
    
    subgraph "Utility Layers"
        LN["LayerNorm"]
        Dense["DenseGeneral"]
    end
    
    subgraph "Masking Types"
        AttMask["make_attention_mask"]
        CausalMask["make_causal_mask"]
        DecoderMask["make_decoder_mask"]
        TopK["topk_mask"]
        TopP["topp_mask"]
    end
    
    Attention --> MHDPA
    Attention --> DPA
    Embed --> TokenEmbed
    Embed --> RelPos
    FFN --> MLP
    Utility --> LN
    Utility --> Dense
    Masks --> AttMask
    Masks --> CausalMask
    Masks --> DecoderMask
    Masks --> TopK
    Masks --> TopP
```

Sources:
- [t5x/examples/scalable_t5/layers.py](t5x/examples/scalable_t5/layers.py)
- [t5x/examples/decoder_only/layers.py](t5x/examples/decoder_only/layers.py)
- [t5x/examples/t5/layers.py](t5x/examples/t5/layers.py)

## Attention Mechanisms

Attention mechanisms are the core components that enable transformer models to focus on different parts of the input sequence when generating outputs.

### Dot-Product Attention

At the heart of transformer models is the dot-product attention function, which computes attention weights between query and key vectors, then uses those weights to take a weighted sum of value vectors.

```mermaid
graph LR
    Query["Query (Q)"] --> DotProduct["Dot Product"]
    Key["Key (K)"] --> DotProduct
    DotProduct --> Scale["Scale (÷√d_k)"]
    Scale --> Softmax["Softmax"]
    Mask["Mask (optional)"] --> Softmax
    Softmax --> Dropout["Dropout (optional)"]
    Dropout --> WeightedSum["Weighted Sum"]
    Value["Value (V)"] --> WeightedSum
    WeightedSum --> Output["Output"]
```

The `dot_product_attention` function:
1. Computes the dot product between query and key tensors
2. Applies optional bias/mask to attention scores
3. Applies softmax to get attention weights
4. Applies dropout for regularization (if enabled)
5. Computes the weighted sum of values using the attention weights

```python
# Compute dot product between query and key
attn_weights = jnp.einsum('bqhd,bkhd->bhqk', query, key)

# Apply bias/mask
if bias is not None:
    attn_weights = attn_weights + bias.astype(attn_weights.dtype)

# Apply softmax
attn_weights = jax.nn.softmax(attn_weights).astype(dtype)

# Apply dropout
if not deterministic and dropout_rate > 0.0:
    # Apply dropout to attention weights
    
# Compute weighted sum of values
output = jnp.einsum('bhqk,bkhd->bqhd', attn_weights, value)
```

Sources:
- [t5x/examples/scalable_t5/layers.py:51-148](t5x/examples/scalable_t5/layers.py:51-148)
- [t5x/examples/decoder_only/layers.py:54-131](t5x/examples/decoder_only/layers.py:54-131)

### Multi-Head Dot-Product Attention

The `MultiHeadDotProductAttention` class extends the basic dot-product attention by:
1. Projecting inputs to multiple query, key, and value representations (heads)
2. Computing attention separately for each head
3. Concatenating results and projecting back to the original dimensionality

```mermaid
graph TD
    Input["Input Tensor"] --> QProj["Query Projection\n(DenseGeneral)"]
    InputKV["Input KV Tensor"] --> KProj["Key Projection\n(DenseGeneral)"]
    InputKV --> VProj["Value Projection\n(DenseGeneral)"]
    
    QProj --> Query["Query\n[batch, q_len, num_heads, head_dim]"]
    KProj --> Key["Key\n[batch, kv_len, num_heads, head_dim]"]
    VProj --> Value["Value\n[batch, kv_len, num_heads, head_dim]"]
    
    Query --> DPA["dot_product_attention()"]
    Key --> DPA
    Value --> DPA
    Mask["Attention Mask/Bias"] --> DPA
    
    DPA --> Attn["Attention Output\n[batch, q_len, num_heads, head_dim]"]
    Attn --> OutProj["Output Projection\n(DenseGeneral)"]
    
    OutProj --> Output["Output Tensor\n[batch, q_len, embed_dim]"]

    subgraph "Cache (for decoding)"
        CachedKey["cached_key"]
        CachedValue["cached_value"]
        CacheIndex["cache_index"]
    end

    Key -.-> CachedKey
    Value -.-> CachedValue
```

The `MultiHeadDotProductAttention` class supports:
- Regular attention for encoding and cross-attention
- Autoregressive (causal) attention for decoding
- Efficient caching for fast autoregressive generation

Key parameters:
- `num_heads`: Number of attention heads
- `head_dim`: Dimension of each attention head
- `dropout_rate`: Rate for attention dropout
- `float32_logits`: Whether to compute attention logits in float32 for numerical stability

Sources:
- [t5x/examples/scalable_t5/layers.py:156-363](t5x/examples/scalable_t5/layers.py:156-363)
- [t5x/examples/decoder_only/layers.py:134-563](t5x/examples/decoder_only/layers.py:134-563)

## Embedding Layers

### Token Embedding

The `Embed` class converts token IDs to continuous vector representations.

```python
class Embed(nn.Module):
  """A parameterized function from integers [0, n) to d-dimensional vectors."""
  num_embeddings: int  # Vocabulary size
  features: int  # Embedding dimension
  cast_input_dtype: Optional[DType] = None
  dtype: DType = jnp.float32
  attend_dtype: Optional[DType] = None
  embedding_init: Initializer = default_embed_init
  one_hot: bool = False  # Whether to use one-hot contraction
```

Features:
- Supports both direct lookup (`embedding[inputs]`) and one-hot based lookup for SPMD partitioning
- Provides type checking and casting
- Includes an `attend` method for weight sharing (e.g., between embedding and output layer)

Sources:
- [t5x/examples/scalable_t5/layers.py:502-569](t5x/examples/scalable_t5/layers.py:502-569)
- [t5x/examples/decoder_only/layers.py:708-773](t5x/examples/decoder_only/layers.py:708-773)

### Relative Position Biases

T5 models use relative position biases instead of absolute position embeddings. The `RelativePositionBiases` class:

```mermaid
graph TD
    QPos["Query Position"] --> RelDist["Calculate Relative Distance\n(memory_position - query_position)"]
    KPos["Key Position"] --> RelDist
    
    RelDist --> Bucket["Bucket Distances\n_relative_position_bucket()"]
    
    Bucket --> Lookup["Lookup in Relative\nPosition Embeddings Table"]
    RelEmbed["rel_embedding\n[num_heads, num_buckets]"] --> Lookup
    
    Lookup --> Bias["Attention Bias\n[1, num_heads, query_len, key_len]"]
```

Key features:
- Buckets relative positions into a fixed number of buckets (often 32)
- Uses logarithmic bucketing for longer distances
- Supports bidirectional attention (for encoder) and unidirectional attention (for decoder)
- Maintains a learned embedding table for each attention head and relative position bucket

Sources:
- [t5x/examples/scalable_t5/layers.py:572-689](t5x/examples/scalable_t5/layers.py:572-689)

## Feed-Forward Networks

### MLP Block

The `MlpBlock` implements the feed-forward network in transformer models:

```mermaid
graph LR
    Input["Input\n[batch, len, d_model]"] --> WiProj["Wi Projection\n(DenseGeneral)"]
    WiProj --> Act["Activation\n(e.g., GELU)"]
    Act --> Dropout["Dropout"]
    Dropout --> WoProj["Wo Projection\n(DenseGeneral)"]
    WoProj --> Output["Output\n[batch, len, d_model]"]
```

Key features:
- Supports various activation functions (`relu`, `gelu`, etc.)
- Allows for gated activations with multiple parallel activation paths
- Includes dropout for regularization
- Configurable intermediate dimension (typically 4x the model dimension)

Example implementation of gated activations:
```python
# Apply multiple activation paths in parallel
activations = []
for idx, act_fn in enumerate(self.activations):
    dense_name = 'wi' if len(self.activations) == 1 else f'wi_{idx}'
    x = DenseGeneral(self.intermediate_dim, ...)(inputs)
    x = _convert_to_activation_function(act_fn)(x)
    activations.append(x)

# For gated activations (e.g., SwiGLU), take element-wise product of activations
x = functools.reduce(operator.mul, activations)
```

Sources:
- [t5x/examples/scalable_t5/layers.py:448-499](t5x/examples/scalable_t5/layers.py:448-499)
- [t5x/examples/decoder_only/layers.py:652-705](t5x/examples/decoder_only/layers.py:652-705)

## Utility Layers

### Layer Normalization

T5 uses a specialized layer normalization implementation:

```python
class LayerNorm(nn.Module):
  """T5 Layer normalization operating on the last axis of the input data."""
  epsilon: float = 1e-6
  dtype: Any = jnp.float32
  scale_init: Initializer = nn.initializers.ones

  @nn.compact
  def __call__(self, x: jnp.ndarray) -> jnp.ndarray:
    """Applies layer normalization on the input."""
    x = jnp.asarray(x, jnp.float32)
    features = x.shape[-1]
    mean2 = jnp.mean(lax.square(x), axis=-1, keepdims=True)
    y = jnp.asarray(x * lax.rsqrt(mean2 + self.epsilon), self.dtype)
    scale = param_with_axes('scale', self.scale_init, (features,), jnp.float32, axes=('embed',))
    scale = jnp.asarray(scale, self.dtype)
    return y * scale
```

Key differences from standard LayerNorm:
- Normalizes using root mean square (RMS norm) without subtracting mean
- Includes a learned scale parameter but no bias parameter
- Used in all T5 variants for stabilizing training

Sources:
- [t5x/examples/scalable_t5/layers.py:695-714](t5x/examples/scalable_t5/layers.py:695-714)

### DenseGeneral

The `DenseGeneral` class provides a flexible linear transformation:

```python
class DenseGeneral(nn.Module):
  """A linear transformation (without bias) with flexible axes."""
  features: Union[Iterable[int], int]  # Output features
  axis: Union[Iterable[int], int] = -1  # Input axes to transform
  dtype: DType = jnp.float32
  kernel_init: Initializer = nn.initializers.variance_scaling(1.0, 'fan_in', 'truncated_normal')
  kernel_axes: Tuple[str, ...] = ()  # Axes for partitioning
```

Key features:
- Supports transformations along multiple dimensions
- Configurable output feature dimensions as a tuple
- Integrates with model partitioning via `kernel_axes`
- Used extensively throughout the model for various projections

Examples from codebase:
- Query/Key/Value projections: `features=(num_heads, head_dim)`
- Output projections from attention: `axis=(-2, -1), features=d_model`
- MLP intermediate projections: `features=intermediate_dim`

Sources:
- [t5x/examples/scalable_t5/layers.py:381-428](t5x/examples/scalable_t5/layers.py:381-428)
- [t5x/examples/decoder_only/layers.py:582-632](t5x/examples/decoder_only/layers.py:582-632)

## Masking Mechanisms

Transformer models rely on various masking techniques to control information flow, especially for autoregressive decoding and handling padding.

```mermaid
graph TD
    subgraph "Basic Mask Types"
        AttentionMask["make_attention_mask()\nGeneral attention mask"]
        CausalMask["make_causal_mask()\nTriangular mask for autoregression"]
        SegmentMask["Segment mask\n(for packed sequences)"]
        PaddingMask["Padding mask\n(for variable length)"]
    end
    
    subgraph "Combined Masking"
        Combine["combine_masks()\nLogical AND of masks"]
        DecoderMask["make_decoder_mask()\nComprehensive decoder mask"]
    end
    
    AttentionMask --> Combine
    CausalMask --> Combine
    SegmentMask --> Combine
    PaddingMask --> Combine
    
    Combine --> DecoderMask
    DecoderMask --> BiasConversion["Convert to attention bias\n(-1e10 for masked positions)"]
    
    BiasConversion --> MHDPA["Used in MultiHeadDotProductAttention"]
```

### Key Masking Functions

1. **Basic mask generation**:
   - `make_attention_mask`: Creates masks from boolean arrays using a pairwise function
   - `make_causal_mask`: Creates triangular masks for autoregressive attention

2. **Mask combination**:
   - `combine_masks`: Combines multiple boolean masks with logical AND
   - `combine_biases`: Combines attention biases additively

3. **High-level mask creation**:
   - `make_decoder_mask`: Creates comprehensive masks for decoder attention with support for:
     - Standard language model attention (causal)
     - Prefix language model attention (bidirectional for prefix)
     - Packed sequences with segment IDs

Example of creating a decoder mask for a prefix language model:
```python
decoder_target_tokens = jnp.array([[5, 6, 7, 3, 4, 0]])  # Tokens (0 is padding)
decoder_causal_attention = jnp.array([[1, 1, 1, 0, 0, 0]])  # 1 = bidirectional, 0 = causal

mask = make_decoder_mask(
    decoder_target_tokens=decoder_target_tokens,
    dtype=jnp.float32,
    decoder_causal_attention=decoder_causal_attention,
)
```

Sources:
- [t5x/examples/scalable_t5/layers.py:720-936](t5x/examples/scalable_t5/layers.py:720-936)
- [t5x/examples/decoder_only/layers.py:833-1049](t5x/examples/decoder_only/layers.py:833-1049)

## Special Decoding Operations

T5X includes specialized operations for text generation, particularly for controlling the distribution of next-token predictions.

### Top-K and Top-P Sampling

The `topk_mask` and `topp_mask` functions in `binary_search.py` provide efficient implementations for common sampling strategies:

```mermaid
graph TD
    Logits["Logits\n[batch, vocab_size]"] --> TopK["topk_mask()\nKeep only top-k values"]
    Logits --> TopP["topp_mask()\nKeep minimum set with\nprobability mass >= p"]
    
    TopK --> MaskedLogits["Masked Logits\n(other values set to -1e10)"]
    TopP --> MaskedLogits
    
    MaskedLogits --> Sample["Sample from\nmodified distribution"]
```

Features:
- `topk_mask`: Keeps only the top-k values per batch element, setting others to a very low value
- `topp_mask`: Implements nucleus sampling by keeping the smallest set of tokens whose cumulative probability is >= p
- Both use efficient binary search implementation to find thresholds
- Optimized for TPU/GPU by minimizing memory transfers and expensive operations

Sample usage:
```python
# Keep only the top 5 logits, setting others to -1e10
filtered_logits = topk_mask(logits, k=5, replace_val=-1e10)

# Keep only logits that together account for 90% of probability mass
filtered_logits = topp_mask(logits, p=0.9, replace_val=-1e10)
```

Sources:
- [t5x/binary_search.py:167-227](t5x/binary_search.py:167-227)
- [t5x/binary_search.py:230-299](t5x/binary_search.py:230-299)

## Layer Integration in Transformer Architecture

The network layers described in this document are assembled into full transformer models as illustrated:

```mermaid
graph TD
    subgraph "Encoder Layer"
        EncoderInput["Input Embeddings"] --> EncoderLN1["LayerNorm"]
        EncoderLN1 --> EncoderSA["Self-Attention\n(MultiHeadDotProductAttention)"]
        EncoderSA --> EncoderAdd1["Add (Residual)"]
        EncoderInput --> EncoderAdd1
        EncoderAdd1 --> EncoderLN2["LayerNorm"]
        EncoderLN2 --> EncoderFFN["Feed-Forward\n(MlpBlock)"]
        EncoderFFN --> EncoderAdd2["Add (Residual)"]
        EncoderAdd1 --> EncoderAdd2
    end
    
    subgraph "Decoder Layer"
        DecoderInput["Input Embeddings"] --> DecoderLN1["LayerNorm"]
        DecoderLN1 --> DecoderSA["Self-Attention\n(Causal Masked)"]
        DecoderSA --> DecoderAdd1["Add (Residual)"]
        DecoderInput --> DecoderAdd1
        DecoderAdd1 --> DecoderLN2["LayerNorm"]
        DecoderLN2 --> DecoderCA["Cross-Attention\n(to Encoder)"]
        DecoderCA --> DecoderAdd2["Add (Residual)"]
        DecoderAdd1 --> DecoderAdd2
        DecoderAdd2 --> DecoderLN3["LayerNorm"]
        DecoderLN3 --> DecoderFFN["Feed-Forward\n(MlpBlock)"]
        DecoderFFN --> DecoderAdd3["Add (Residual)"]
        DecoderAdd2 --> DecoderAdd3
    end
    
    TokenIds["Token IDs"] --> Embedding["Embed Layer"]
    Embedding --> EncStack["Encoder Stack\n(N layers)"]
    Embedding --> DecStack["Decoder Stack\n(N layers)"]
    EncStack --> DecStack
    DecStack --> LNFinal["Final LayerNorm"]
    LNFinal --> OutProj["Output Projection"]
```

The full T5X implementation connects these layers with appropriate residual connections and uses specialized configurations for different model variants (T5, mT5, ByT5, etc.).

For more details on the complete model architecture and configurations, see [Base Model Architecture](#4.1).

Sources:
- [t5x/examples/t5/network.py](t5x/examples/t5/network.py)
- [t5x/examples/scalable_t5/network.py](t5x/examples/scalable_t5/network.py)

---

# Page: Inference and Evaluation

# Inference and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/configs/runs/precompile.gin](t5x/configs/runs/precompile.gin)
- [t5x/eval.py](t5x/eval.py)
- [t5x/infer.py](t5x/infer.py)
- [t5x/main.py](t5x/main.py)

</details>



This page documents the inference and evaluation capabilities of the T5X framework, which enable you to run trained models on new data and assess their performance. For information about training models, see [Training System](#3), and for details about specific model architectures, see [Models](#4).

## Overview

The T5X framework provides robust systems for performing inference on trained models and evaluating their performance using metrics defined through SeqIO tasks. These capabilities support both research and production use cases, with flexible configuration options for different deployment scenarios.

```mermaid
flowchart TD
    subgraph "Input"
        Checkpoint["Model Checkpoint"]
        Dataset["Inference/Evaluation Dataset"]
        Config["Configuration"]
    end

    subgraph "Core Systems"
        Infer["Inference System\ninfer.py"]
        Eval["Evaluation System\neval.py"]
    end

    subgraph "Output"
        Predictions["Model Predictions\nJSONL files"]
        Metrics["Evaluation Metrics"]
    end

    Checkpoint --> Infer
    Checkpoint --> Eval
    Dataset --> Infer
    Dataset --> Eval
    Config --> Infer
    Config --> Eval
    
    Infer --> Predictions
    Eval --> Metrics
```

Sources: [t5x/infer.py:365-738](), [t5x/eval.py:202-397]()

## Inference System

The inference system executes models on input data to generate predictions, scores, or auxiliary outputs. It supports a variety of use cases, from generating text completions to calculating model scores for existing completions.

### Inference Modes

T5X supports three primary inference modes:

| Mode | Description | Output |
|------|-------------|--------|
| `predict` | Generates token sequences using configured decoding strategy | Text outputs (decoded token sequences) |
| `score` | Computes log likelihood scores for provided targets | Numerical scores |
| `predict_with_aux` | Combines prediction with auxiliary outputs from model | Predictions and model-specific auxiliary values |

Sources: [t5x/infer.py:445-449]()

### Inference Pipeline

The following diagram illustrates the inference pipeline from model checkpoint to final output:

```mermaid
flowchart TD
    subgraph "Setup"
        Checkpoint["Model Checkpoint"]
        InputConfig["Dataset Config"]
        Partitioner["Partitioner"]
    end

    subgraph "Model Loading"
        LoadModel["Load Model Parameters"]
        InitTrainState["Initialize TrainState"]
    end

    subgraph "Dataset Processing"
        LoadDataset["Load Dataset"]
        FeatureConverter["Apply Feature Converter"]
        BatchData["Batch and Prefetch"]
    end

    subgraph "Inference Execution"
        InferStep["Select Inference Step\n(predict/score/predict_with_aux)"]
        InferFn["Create Partitioned Inference Function"]
        ModelPrediction["Execute Inference on Batches"]
    end

    subgraph "Output Processing"
        ExtractTokens["Extract Tokens and Aux Values"]
        WriteOutput["Write Outputs to JSONL"]
        MergeChunks["Merge Chunk Results"]
    end

    Checkpoint --> LoadModel
    InputConfig --> LoadDataset
    InputConfig --> BatchData
    Partitioner --> InitTrainState
    Partitioner --> InferFn

    LoadModel --> InitTrainState
    InitTrainState --> InferFn

    LoadDataset --> FeatureConverter
    FeatureConverter --> BatchData
    
    BatchData --> ModelPrediction
    InferStep --> InferFn
    InferFn --> ModelPrediction
    
    ModelPrediction --> ExtractTokens
    ExtractTokens --> WriteOutput
    WriteOutput --> MergeChunks
```

Sources: [t5x/infer.py:365-738]()

### Key Components

#### Dataset Configuration
The inference system accepts input data through a `DatasetConfig` object, which specifies:
- The task or mixture name (from SeqIO)
- Feature lengths (sequence dimensions)
- Batch size
- Whether to use cached tasks

For file-based inference, T5X provides `create_task_from_tfexample_file` to register ad-hoc tasks from TFExample files.

Sources: [t5x/infer.py:101-170]()

#### Chunked Processing
To handle large inference workloads efficiently, T5X processes data in chunks, with checkpointing between chunks for fault tolerance:

```mermaid
flowchart TD
    subgraph "Input Dataset"
        Dataset["Task Dataset"]
    end

    subgraph "Chunking System"
        ChunkDS["Split into Chunks\n(checkpoint_period * batch_size)"]
        ChunkLoop["Process Each Chunk"]
    end

    subgraph "Chunk Processing"
        InferModel["Run Model Inference"]
        WriteChunk["Write Chunk Results\n(Async Thread Pool)"]
        CheckpointDS["Checkpoint Iterator State"]
    end

    subgraph "Finalization"
        MergeFiles["Merge Chunk Files"]
        CleanTemp["Clean Temporary Files"]
    end

    Dataset --> ChunkDS
    ChunkDS --> ChunkLoop
    
    ChunkLoop --> InferModel
    InferModel --> WriteChunk
    InferModel --> CheckpointDS
    
    ChunkLoop --> MergeFiles
    MergeFiles --> CleanTemp
```

Sources: [t5x/infer.py:641-731]()

#### Output Format
Inference results are written to JSONL files where each line contains:
- Input features (pretokenized text)
- Prediction output (for prediction modes)
- Scores (for score mode)
- Auxiliary values (for predict_with_aux mode)

Sources: [t5x/infer.py:209-325]()

## Evaluation System

The evaluation system computes metrics to assess model performance against reference data. It integrates with SeqIO for metric definition and computation.

### Evaluation Architecture

```mermaid
flowchart TD
    subgraph "Setup"
        Model["Model"]
        DatasetCfg["Dataset Config"]
        CheckpointCfg["Checkpoint Config"]
        Partitioner["Partitioner"]
    end

    subgraph "Evaluation System"
        Evaluator["InferenceEvaluator"]
        TrainEvaluator["Training Evaluator\n(Optional)"]
        
        subgraph "SeqIO Integration"
            Tasks["SeqIO Tasks"]
            Metrics["Metric Functions"]
            FeatureConverter["Feature Converter"]
        end
    end

    subgraph "Inference Functions"
        PredictFn["predict_fn"]
        ScoreFn["score_fn"]
        PredictWithAuxFn["predict_with_aux_fn"]
    end

    subgraph "Results"
        MetricResults["Metric Results"]
        CheckpointRecord["Evaluated Checkpoint Record"]
    end

    Model --> Evaluator
    DatasetCfg --> Evaluator
    DatasetCfg --> TrainEvaluator
    Partitioner --> PredictFn
    CheckpointCfg --> LoadCheckpoint["Load Checkpoint"]
    
    Evaluator --> Tasks
    Tasks --> Metrics
    Evaluator --> FeatureConverter
    
    Evaluator --> PredictFn
    Evaluator --> ScoreFn
    Evaluator --> PredictWithAuxFn
    
    PredictFn --> MetricResults
    ScoreFn --> MetricResults
    PredictWithAuxFn --> MetricResults
    
    MetricResults --> CheckpointRecord
```

Sources: [t5x/eval.py:62-180](), [t5x/eval.py:202-397]()

### Evaluation Process

The evaluation process involves:

1. **Load and initialize the model** from checkpoint
2. **Create InferenceEvaluator** for the given task/mixture
3. **Execute evaluation** using predict, score, and predict_with_aux functions
4. **Compute metrics** on the results
5. **Record completion** of evaluation for the checkpoint

For multi-checkpoint evaluation, T5X tracks which checkpoints have been evaluated in an `eval.{task}.ckpt` file to avoid redundant work.

Sources: [t5x/eval.py:202-397]()

### InferenceEvaluator

The `InferenceEvaluator` class is the central component of the evaluation system, integrating with SeqIO's evaluator classes:

```mermaid
classDiagram
    class InferenceEvaluator {
        -model: BaseModel
        -partitioner: BasePartitioner
        -infer_eval_dataset_cfg: DatasetConfig
        -seqio_evaluator: seqio.Evaluator
        -predict_fn: Callable
        -predict_with_aux_fn: Callable
        -score_fn: Callable
        +__init__(infer_eval_dataset_cfg, inference_evaluator_cls, model, partitioner, log_dir)
        +evaluate(train_state, train_state_axes): AllMetricsFuture
        +close()
    }
    
    InferenceEvaluator --> "1" seqio.Evaluator : uses
    InferenceEvaluator --> "1" models.BaseModel : evaluates
    InferenceEvaluator --> "1" partitioning.BasePartitioner : partitions with
```

The `evaluate` method of this class:
1. Lazily initializes inference functions if not already created
2. Calls the SeqIO evaluator's evaluate method with these functions
3. Returns a future representing all metrics being computed

Sources: [t5x/eval.py:62-180]()

## Running Inference and Evaluation

Inference and evaluation can be executed via the main T5X entry point in two ways:

### Command Line Interface

Using the `main.py` entry point:

```
python -m t5x.main \
  --gin_file=t5x/configs/runs/infer.gin \  # or eval.gin
  --gin.infer.model_dir="/path/to/model" \
  --gin.infer.output_dir="/path/to/output" \
  --run_mode=infer  # or eval
```

Sources: [t5x/main.py:15-32](), [t5x/main.py:138-204]()

### Program Configuration

T5X uses Gin configuration for flexible setup of inference and evaluation runs. Key configurable parameters include:

| Parameter | Description |
|-----------|-------------|
| `model` | The model to use |
| `dataset_cfg` | Dataset configuration |
| `restore_checkpoint_cfg` | Checkpoint loading configuration |
| `partitioner` | How to partition the model across devices |
| `output_dir` | Where to write output files |
| `checkpoint_period` | How often to checkpoint intermediate state |

Sources: [t5x/infer.py:365-393](), [t5x/eval.py:202-246]()

## Integration with Other T5X Components

Inference and evaluation are integrated with other T5X systems:

```mermaid
flowchart TD
    subgraph "Core Components"
        Models["Models\nt5x/models.py"]
        TrainState["Train State\nt5x/train_state.py"]
        Partitioning["Partitioning\nt5x/partitioning.py"]
        Checkpoints["Checkpoints\nt5x/checkpoints.py"]
    end

    subgraph "Inference & Evaluation"
        Inference["Inference\nt5x/infer.py"]
        Evaluation["Evaluation\nt5x/eval.py"]
    end

    subgraph "External Systems"
        SeqIO["SeqIO\nTask & Metrics"]
        JAX["JAX\nComputation & Devices"]
    end

    Models --> Inference
    Models --> Evaluation
    
    TrainState --> Inference
    TrainState --> Evaluation
    
    Partitioning --> Inference
    Partitioning --> Evaluation
    
    Checkpoints --> Inference
    Checkpoints --> Evaluation
    
    Inference --> SeqIO
    Evaluation --> SeqIO
    
    Inference --> JAX
    Evaluation --> JAX
```

Sources: [t5x/infer.py:34-46](), [t5x/eval.py:28-44]()

### Key Integration Points

1. **Models**: Inference and evaluation use model methods like `predict_batch`, `score_batch`, and `predict_batch_with_aux`
2. **Partitioning**: Both systems use the `partitioner` to distribute computation across accelerator devices
3. **Checkpoints**: Restore model parameters from saved checkpoints
4. **SeqIO**: Handles dataset loading, preprocessing, and metric computation

The systems are designed to work with models and data at scale, with built-in support for distributed computing across multiple devices and fault tolerance for long-running inference jobs.

## Conclusion

T5X provides a comprehensive system for inference and evaluation that balances flexibility, performance, and ease of use. The modular design enables a wide range of use cases from simple inference to complex evaluation schemes across multiple checkpoints.

For more detailed information on specific aspects of these systems, see:
- [Inference Pipeline](#5.1) for details on the inference workflow
- [Evaluation System](#5.2) for in-depth coverage of evaluation metrics
- [Interactive Usage](#5.3) for notebook-based model usage

---

# Page: Inference Pipeline

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/configs/runs/precompile.gin](t5x/configs/runs/precompile.gin)
- [t5x/eval.py](t5x/eval.py)
- [t5x/infer.py](t5x/infer.py)
- [t5x/main.py](t5x/main.py)

</details>



The T5X Inference Pipeline provides functionality for running inference with trained T5X models. This system allows you to generate predictions from model inputs, score existing outputs, or extract auxiliary information during the prediction process. For evaluation of model performance against test sets, see [Evaluation System](#5.2).

## 1. Inference Pipeline Overview

The inference pipeline in T5X processes input data through a trained model to generate predictions or scores. It supports batched processing, various input formats, checkpointing for fault tolerance, and distributed execution across multiple devices.

```mermaid
flowchart TB
    subgraph "Input Sources"
        TFExamples["TFExample Files"]
        SeqIOTask["SeqIO Task"]
    end
    
    subgraph "Inference System"
        LoadModel["Load Model\nCheckpoint"]
        DataPrep["Dataset\nPreparation"]
        Partition["Partitioning\nAcross Devices"]
        InferStep["Inference\nExecution"]
        ChunkProc["Chunk-based\nProcessing"]
    end
    
    subgraph "Output Handling"
        WriteChunks["Write Chunk\nResults"]
        MergeResults["Merge\nChunked Results"]
        FinalOutput["Final\nOutput Files"]
    end
    
    TFExamples -->|"create_task_from_tfexample_file()"| DataPrep
    SeqIOTask --> DataPrep
    DataPrep --> ChunkProc
    LoadModel --> InferStep
    Partition --> InferStep
    ChunkProc --> InferStep
    InferStep --> WriteChunks
    WriteChunks --> MergeResults
    MergeResults --> FinalOutput
```

Sources: [t5x/infer.py:365-738](), [t5x/infer.py:101-170]()

## 2. Inference Modes

The T5X inference pipeline supports three distinct operational modes:

| Mode | Description | Primary Function | Output |
|------|-------------|------------------|--------|
| `predict` | Generates token sequences from inputs | `model.predict_batch` | Decoded text sequences |
| `score` | Computes log likelihood of given targets | `model.score_batch` | Scores for each example |
| `predict_with_aux` | Generates predictions plus auxiliary values | `model.predict_batch_with_aux` | Both predictions and auxiliary values |

The appropriate mode is selected based on your inference needs - use `predict` for standard generation, `score` for evaluating existing outputs, or `predict_with_aux` when you need additional model information beyond the predictions.

Sources: [t5x/infer.py:445-449](), [t5x/infer.py:533-538]()

## 3. System Components and Interactions

```mermaid
classDiagram
    class infer {
        +mode(str)
        +model(BaseTransformerModel)
        +dataset_cfg(DatasetConfig)
        +restore_checkpoint_cfg(RestoreCheckpointConfig)
        +partitioner(BasePartitioner)
        +output_dir(str)
        +checkpoint_period(int)
    }
    
    class FailFastThreadPoolExecutor {
        +submit()
        +check_for_exceptions()
        +shutdown()
    }
    
    class DatasetConfig {
        +mixture_or_task_name(str)
        +split(str)
        +batch_size(int)
        +seed(int)
        +use_cached(bool)
    }
    
    class BaseTransformerModel {
        +predict_batch()
        +score_batch()
        +predict_batch_with_aux()
    }
    
    class TrainStateInitializer {
        +from_checkpoint()
        +initialize_train_state()
    }
    
    infer --> DatasetConfig: uses
    infer --> BaseTransformerModel: calls inference methods
    infer --> TrainStateInitializer: initializes model state
    infer --> FailFastThreadPoolExecutor: manages concurrent output writing
```

Sources: [t5x/infer.py:65-98](), [t5x/infer.py:365-396]()

## 4. Inference Process Flow

The inference process follows these sequential steps:

```mermaid
sequenceDiagram
    participant User
    participant InferFunction as "infer()"
    participant Model as "Model"
    participant Data as "Dataset Processing"
    participant Writer as "Result Writer"
    
    User->>InferFunction: Call with model, dataset_cfg, partitioner
    InferFunction->>Model: Initialize train state from checkpoint
    InferFunction->>Data: Prepare dataset
    
    loop For each task
        Note over InferFunction,Data: Process dataset in chunks
        loop For each chunk
            Data->>Model: Batch examples
            InferFunction->>Model: Run inference on batch
            Model-->>InferFunction: Return predictions/scores
            InferFunction->>Writer: Write chunk results
            Note over InferFunction,Writer: Checkpoint progress
        end
        InferFunction->>Writer: Merge chunk results
    end
    
    Writer-->>User: Final output files
```

Sources: [t5x/infer.py:551-736](), [t5x/infer.py:642-672]()

## 5. Key Components in Detail

### 5.1 Input Processing

The inference pipeline can accept inputs from various sources:

1. **SeqIO Tasks/Mixtures**: The most common input source, configured via `DatasetConfig`
2. **TFExample Files**: Raw TensorFlow Example files can be processed using the `create_task_from_tfexample_file` function

Input processing includes:
- Tokenization and feature conversion via SeqIO
- Batching according to the specified batch size
- Distribution across devices when using multiple accelerators

Sources: [t5x/infer.py:101-170](), [t5x/infer.py:458-479]()

### 5.2 Model State Initialization

Before running inference, the model's parameters must be loaded from a checkpoint:

```mermaid
flowchart LR
    ckpt["Checkpoint\nFile"]
    init["TrainStateInitializer"]
    pjit["Partitioner"]
    state["Loaded\nTrainState"]
    
    ckpt --> init
    init --> pjit
    pjit --> state
```

The initialization process:
1. Creates a `TrainStateInitializer` with the model's initial variables function
2. Applies the partitioning strategy to distribute parameters
3. Loads weights from the checkpoint specified in `restore_checkpoint_cfg`
4. Returns a `TrainState` object containing the model parameters

Sources: [t5x/infer.py:501-531]()

### 5.3 Chunked Processing

For robustness with large datasets, the inference pipeline processes data in chunks:

```mermaid
flowchart TD
    dataset["Full\nDataset"]
    chunk1["Chunk 1"]
    chunk2["Chunk 2"]
    chunkN["Chunk N"]
    result1["Results 1"]
    result2["Results 2"]
    resultN["Results N"]
    merged["Merged\nResults"]
    
    dataset --> chunk1
    dataset --> chunk2
    dataset --> chunkN
    chunk1 --> result1
    chunk2 --> result2
    chunkN --> resultN
    result1 --> merged
    result2 --> merged
    resultN --> merged
```

Benefits of chunked processing:
- Allows checkpointing between chunks for fault tolerance
- Enables parallel processing of chunks
- Reduces memory pressure by processing subset of data at a time

Sources: [t5x/infer.py:480-486](), [t5x/infer.py:642-700]()

### 5.4 Output Handling

Results from inference are written to output files. The format depends on the inference mode:

1. **Predict Mode**: Outputs include decoded text predictions
2. **Score Mode**: Outputs include scalar scores for each example
3. **Predict with Aux Mode**: Outputs include both predictions and auxiliary values

The inference pipeline supports:
- JSONL output format with configurable fields
- Chunked writing with concurrent threads
- Merging of chunk results into final outputs

Sources: [t5x/infer.py:209-325](), [t5x/infer.py:173-202]()

## 6. Distributed Execution

T5X's inference pipeline supports distributed execution across multiple devices:

```mermaid
flowchart TB
    subgraph "Device 0"
        Process0["Process\nShard 0"]
    end
    
    subgraph "Device 1"
        Process1["Process\nShard 1"]
    end
    
    subgraph "Device N"
        ProcessN["Process\nShard N"]
    end
    
    Data["Input\nDataset"] --> |"shard_id=0\nnum_shards=N+1"| Process0
    Data --> |"shard_id=1\nnum_shards=N+1"| Process1
    Data --> |"shard_id=N\nnum_shards=N+1"| ProcessN
    
    Process0 --> Out0["Output\nShard 0"]
    Process1 --> Out1["Output\nShard 1"]
    ProcessN --> OutN["Output\nShard N"]
```

Key aspects of distributed execution:
- Dataset is sharded across processes using `shard_id` and `num_shards` parameters
- Model parameters are partitioned according to the `partitioner` configuration
- Each process handles a subset of the data and produces corresponding outputs
- Synchronization points ensure consistency across processes

Sources: [t5x/infer.py:373-374](), [t5x/infer.py:461-462]()

## 7. Error Handling and Recovery

The inference pipeline includes robust error handling mechanisms:

1. **FailFastThreadPoolExecutor**: Propagates exceptions from worker threads to the main thread
2. **Chunk Checkpointing**: Saves progress after each chunk to enable recovery from failures
3. **Completion Markers**: Records which chunks and tasks have been completed to avoid redundant work

Sources: [t5x/infer.py:66-98](), [t5x/infer.py:696-697]()

## 8. Usage

The inference pipeline can be invoked through the T5X main entry point or directly:

```bash
# Using main.py entry point
python -m t5x.main \
  --gin_file=t5x/configs/runs/infer.gin \
  --gin.MODEL_DIR="/path/to/model_dir" \
  --gin.MIXTURE_OR_TASK_NAME="my_task" \
  --gin.CHECKPOINT_PATH="/path/to/checkpoint" \
  --gin.BATCH_SIZE=32 \
  --run_mode=infer
```

For programmatic usage, the `infer()` function can be called directly with appropriate parameters.

Sources: [t5x/main.py:15-32](), [t5x/infer.py:365-396]()

## 9. Relationship to Other Systems

The inference pipeline is part of the larger T5X framework and interacts with several other components:

- **Models**: Provides the core prediction functionality
- **Evaluation System**: Uses inference predictions for evaluating model performance
- **Partitioning System**: Enables distributed execution across devices
- **Checkpointing System**: Loads model parameters from saved checkpoints

For more details on model evaluation, see the [Evaluation System](#5.2) documentation.

Sources: [t5x/infer.py:365-396](), [t5x/eval.py:62-180]()

---

# Page: Interactive Usage

# Interactive Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [t5x/interactive_model.py](t5x/interactive_model.py)
- [t5x/notebooks/evaluation.ipynb](t5x/notebooks/evaluation.ipynb)
- [t5x/notebooks/inference.ipynb](t5x/notebooks/inference.ipynb)
- [t5x/notebooks/introduction.ipynb](t5x/notebooks/introduction.ipynb)
- [t5x/notebooks/training.ipynb](t5x/notebooks/training.ipynb)
- [t5x/precompile.py](t5x/precompile.py)

</details>



The Interactive Usage system in T5X provides a streamlined interface for working with T5X models in interactive environments such as Jupyter notebooks. It enables researchers and practitioners to quickly train, fine-tune, evaluate, and run inference on models using natural text inputs without writing extensive configuration code.

This page documents the `InteractiveModel` class, which serves as a high-level wrapper around T5X components to provide a user-friendly interface for interactive experimentation with sequence models. For more detailed information about inference and evaluation systems, see [Inference Pipeline](#5.1) and [Evaluation System](#5.2).

## Overview and Architecture

The `InteractiveModel` class encapsulates the complexity of T5X's distributed training and inference systems, providing simple methods to perform common operations directly with natural text data.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TextExamples["Natural Text Examples"]
        MetricResults["Evaluation Metrics"]
        PredictionResults["Model Predictions"]
    end

    subgraph "Code Entity Space"
        InteractiveModel["InteractiveModel"]
        
        subgraph "Core Components"
            BaseModel["BaseTransformerModel"]
            Trainer["Trainer"]
            Partitioner["BasePartitioner"]
            CheckpointManager["LegacyCheckpointManager"]
            TrainState["TrainState"]
        end
        
        subgraph "Utility Components"
            DatasetConverter["get_dataset_from_natural_text_examples()"]
            FeatureConverter["FEATURE_CONVERTER_CLS"]
            Preprocessors["Preprocessors (tokenize, append_eos)"]
            Postprocessors["Postprocessors"]
        end
    end

    TextExamples --> DatasetConverter
    DatasetConverter --> Preprocessors
    Preprocessors --> FeatureConverter
    FeatureConverter --> InteractiveModel
    
    InteractiveModel --> BaseModel
    InteractiveModel --> Trainer
    InteractiveModel --> Partitioner
    InteractiveModel --> CheckpointManager
    
    BaseModel --> TrainState
    
    InteractiveModel --> PredictionResults
    InteractiveModel --> MetricResults
```

Sources:
- [t5x/interactive_model.py:1-150](t5x/interactive_model.py:1-150)
- [t5x/notebooks/introduction.ipynb:1-100](t5x/notebooks/introduction.ipynb:1-100)

### Key Components and Workflow

The following diagram illustrates the workflow of using the `InteractiveModel` for different operations:

```mermaid
flowchart TD
    subgraph "Model Setup"
        Init["Initialize InteractiveModel"]
        Restore["Restore from Checkpoint"]
    end

    subgraph "Data Processing"
        TextExamples["Natural Text Examples"]
        Preprocess["Apply Preprocessors"]
        TfDataset["Create tf.data.Dataset"]
        ModelFeatures["Convert to Model Features"]
    end

    subgraph "Operations"
        Train["train_step()"]
        Predict["predict_with_aux()"]
        Score["score()"]
        Evaluate["evaluate()"]
    end

    subgraph "Outputs"
        TrainMetrics["Training Metrics"]
        Predictions["Model Predictions"]
        Scores["Log Likelihoods"]
        EvalMetrics["Evaluation Metrics"]
    end

    Init --> Restore

    TextExamples --> Preprocess
    Preprocess --> TfDataset
    TfDataset --> ModelFeatures

    ModelFeatures --> Train
    ModelFeatures --> Predict
    ModelFeatures --> Score
    ModelFeatures --> Evaluate

    Train --> TrainMetrics
    Predict --> Predictions
    Score --> Scores
    Evaluate --> EvalMetrics
```

Sources:
- [t5x/interactive_model.py:320-340](t5x/interactive_model.py:320-340)
- [t5x/interactive_model.py:570-600](t5x/interactive_model.py:570-600)
- [t5x/interactive_model.py:660-710](t5x/interactive_model.py:660-710)

## Initialization

To use the `InteractiveModel`, you must first initialize it with the necessary components:

```python
interactive_model = InteractiveModel(
    batch_size=8,                            # Batch size for all operations 
    task_feature_lengths={'inputs': 38, 'targets': 18},  # Max sequence lengths
    output_dir='/tmp/output_dir',            # Directory for checkpoints
    partitioner=partitioner,                 # Model partitioning strategy
    model=model,                             # T5X model instance
    dtype='bfloat16',                        # Data type for computation
    restore_mode='specific',                 # How to restore checkpoints
    checkpoint_path='path/to/checkpoint',    # Checkpoint to restore from
    input_shapes={...}                       # Shapes for model inputs
)
```

During initialization, the `InteractiveModel`:

1. Configures the output directory
2. Initializes random number generators
3. Validates the partitioner configuration
4. Creates a checkpoint manager
5. Restores the model from a checkpoint or initializes it from scratch
6. Creates a `Trainer` instance for training operations

Sources:
- [t5x/interactive_model.py:65-128](t5x/interactive_model.py:65-128)
- [t5x/interactive_model.py:129-196](t5x/interactive_model.py:129-196)
- [t5x/notebooks/introduction.ipynb:253-296](t5x/notebooks/introduction.ipynb:253-296)

### Key Constructor Arguments

| Argument | Description |
|----------|-------------|
| `batch_size` | Number of examples per batch for all operations |
| `task_feature_lengths` | Dictionary mapping feature key to maximum length |
| `output_dir` | Path to directory for checkpoints and logs |
| `partitioner` | The partitioner for distributing computation |
| `model` | The model instance to use (BaseTransformerModel) |
| `dtype` | Data type for restoration ('float32' or 'bfloat16') |
| `restore_mode` | One of 'specific', 'latest', or 'all' |
| `checkpoint_path` | Path to checkpoint or directory for restoration |
| `input_shapes` | Mapping from key to array shape for each feature |
| `input_types` | Optional mapping from key to array type for each feature |
| `add_eos` | Whether to add the EOS token to inputs/targets |

Sources:
- [t5x/interactive_model.py:65-121](t5x/interactive_model.py:65-121)
- [t5x/notebooks/introduction.ipynb:276-296](t5x/notebooks/introduction.ipynb:276-296)

## Training

The `InteractiveModel` provides methods for training a model on natural text examples:

```python
# Basic training with default preprocessors
interactive_model.train_step(examples=training_examples)

# Training with custom preprocessors
interactive_model.train_step_with_preprocessors(
    examples=training_examples,
    preprocessors=[
        seqio.preprocessors.tokenize,
        seqio.preprocessors.append_eos,
        # Add custom preprocessors here
    ]
)
```

The training process:

1. Converts natural text examples to a TensorFlow dataset
2. Applies preprocessors (tokenization, appending EOS by default)
3. Converts features using the model's feature converter
4. Creates batches and trains for one step
5. Saves a checkpoint after training

A training loop for multiple steps can be created using `train_loop()`:

```python
predictions, scores, metrics = interactive_model.train_loop(
    num_steps=3,
    train_batches=training_batches,
    predict_batches=inference_batches,
    score_batches=scoring_batches,
    eval_batches=eval_batches,
    metrics_fns=[metric_fn]
)
```

Sources:
- [t5x/interactive_model.py:330-370](t5x/interactive_model.py:330-370)
- [t5x/interactive_model.py:815-880](t5x/interactive_model.py:815-880)
- [t5x/notebooks/introduction.ipynb:390-420](t5x/notebooks/introduction.ipynb:390-420)
- [t5x/notebooks/training.ipynb:540-605](t5x/notebooks/training.ipynb:540-605)

## Inference

The `InteractiveModel` provides two main types of inference:

1. **Prediction**: Generate output sequences for given inputs
2. **Scoring**: Compute log likelihoods of target sequences given inputs

```python
# Get predictions
examples_and_predictions, aux_values = interactive_model.predict_with_aux(examples=validation_examples)
predictions = [prediction for example, prediction in examples_and_predictions]

# Get scores
examples_and_scores = interactive_model.score(examples=validation_examples)
scores = [score for example, score in examples_and_scores]
```

For more flexibility, you can use `infer_with_preprocessors()` to specify custom preprocessors:

```python
examples_and_predictions, aux_values = interactive_model.infer_with_preprocessors(
    mode=InferenceType.PREDICT_WITH_AUX,
    examples=validation_examples,
    preprocessors=[
        seqio.preprocessors.tokenize,
        seqio.preprocessors.append_eos,
        # Add custom preprocessors here
    ]
)
```

The inference process:

1. Converts natural text examples to a TensorFlow dataset
2. Applies preprocessors
3. Converts features using the model's feature converter
4. Creates batches and runs inference
5. Decodes predictions if applicable and returns results

Sources:
- [t5x/interactive_model.py:447-570](t5x/interactive_model.py:447-570)
- [t5x/interactive_model.py:572-600](t5x/interactive_model.py:572-600)
- [t5x/notebooks/inference.ipynb:320-430](t5x/notebooks/inference.ipynb:320-430)
- [t5x/notebooks/introduction.ipynb:400-409](t5x/notebooks/introduction.ipynb:400-409)

## Evaluation

The `InteractiveModel` provides methods for evaluating a model using metrics functions:

```python
# Evaluate with default preprocessors
metrics = interactive_model.evaluate(
    examples=validation_examples,
    metric_fns=[t5_metrics.squad]  # Example metric function
)

# Evaluate with custom preprocessors and postprocessor
metrics = interactive_model.evaluate_with_preprocessors(
    examples=validation_examples,
    preprocessors=[seqio.preprocessors.tokenize, seqio.preprocessors.append_eos],
    metric_fns=[t5_metrics.squad],
    postprocessor=postprocessor_fn
)
```

The evaluation process:

1. Converts natural text examples to a TensorFlow dataset
2. Determines the metric function type (prediction-based or score-based)
3. Runs appropriate inference to generate predictions and/or scores
4. Applies postprocessing if specified
5. Computes and returns metrics

Metric functions must have one of these signatures:
- `(targets, scores)` - Score-based metrics
- `(targets, predictions)` - Prediction-based metrics
- `(targets, predictions, aux_values)` - Prediction-based metrics with auxiliary values

Sources:
- [t5x/interactive_model.py:602-695](t5x/interactive_model.py:602-695)
- [t5x/interactive_model.py:698-814](t5x/interactive_model.py:698-814)
- [t5x/notebooks/evaluation.ipynb:370-435](t5x/notebooks/evaluation.ipynb:370-435)
- [t5x/notebooks/evaluation.ipynb:520-624](t5x/notebooks/evaluation.ipynb:520-624)

## Advanced Usage

### Custom Preprocessors

By default, the `InteractiveModel` uses only tokenization and EOS appending as preprocessors. For tasks requiring custom preprocessing, you can use the `*_with_preprocessors` variants of the methods:

```python
# Define custom preprocessors
custom_preprocessors = [
    seqio.preprocessors.tokenize,
    seqio.preprocessors.append_eos,
    my_custom_preprocessor_fn
]

# Use with training
interactive_model.train_step_with_preprocessors(
    examples=examples,
    preprocessors=custom_preprocessors
)

# Use with inference
interactive_model.infer_with_preprocessors(
    mode=InferenceType.PREDICT_WITH_AUX,
    examples=examples,
    preprocessors=custom_preprocessors
)

# Use with evaluation
interactive_model.evaluate_with_preprocessors(
    examples=examples,
    preprocessors=custom_preprocessors,
    metric_fns=[metric_fn],
    postprocessor=postprocessor_fn
)
```

Sources:
- [t5x/interactive_model.py:354-394](t5x/interactive_model.py:354-394)
- [t5x/interactive_model.py:447-508](t5x/interactive_model.py:447-508)
- [t5x/interactive_model.py:702-766](t5x/interactive_model.py:702-766)
- [t5x/notebooks/introduction.ipynb:480-526](t5x/notebooks/introduction.ipynb:480-526)

### Integration with SeqIO Tasks

The `InteractiveModel` can be used with SeqIO tasks and mixtures through helper functions:

```python
# Get batches from a SeqIO task
batches = get_batches_from_seqio(
    task_or_mixture_name='natural_questions_open',
    split='validation',
    batch_size=8,
    num_batches=2,
    seed=42
)

# Use the batches for training
interactive_model.train_loop(num_steps=len(batches), train_batches=batches)
```

This integration provides a bridge between SeqIO's data processing capabilities and the `InteractiveModel`'s interactive interface.

Sources:
- [t5x/notebooks/introduction.ipynb:625-664](t5x/notebooks/introduction.ipynb:625-664)
- [t5x/notebooks/inference.ipynb:680-738](t5x/notebooks/inference.ipynb:680-738)
- [t5x/notebooks/training.ipynb:880-934](t5x/notebooks/training.ipynb:880-934)

### Accessing Internal Components

The `InteractiveModel` provides access to its internal components through properties:

```python
# Access the Trainer
trainer = interactive_model.trainer

# Access the Model
model = interactive_model.model

# Access the TrainState
train_state = interactive_model.train_state

# Get the current step number
step_number = interactive_model.step
```

This allows for more advanced customization and direct interaction with the underlying T5X components.

Sources:
- [t5x/interactive_model.py:298-328](t5x/interactive_model.py:298-328)

## Practical Example

Here's a complete example of using the `InteractiveModel` for fine-tuning and evaluating a model on question-answering:

```python
# Initialize model and components
model = models.EncoderDecoderModel(...)
partitioner = partitioning.PjitPartitioner(num_partitions=1)
interactive_model = InteractiveModel(
    batch_size=8,
    task_feature_lengths={'inputs': 38, 'targets': 18},
    output_dir='/tmp/output_dir',
    partitioner=partitioner,
    model=model,
    dtype='bfloat16',
    restore_mode='specific',
    checkpoint_path='path/to/checkpoint',
    input_shapes={...}
)

# Define question-answer examples
training_examples = [
    {
        'input': 'nq question: who wrote the book lion the witch and the wardrobe',
        'target': 'C. S. Lewis'
    },
    # More examples...
]

validation_examples = [
    {
        'input': 'nq question: who is the president of the united states',
        'target': 'Joe Biden'
    },
    # More examples...
]

# Train for one step
interactive_model.train_step(examples=training_examples)
print(f"Current step: {interactive_model.step}")

# Get predictions
examples_and_predictions, _ = interactive_model.predict_with_aux(examples=validation_examples)
for example, prediction in examples_and_predictions:
    print(f"Input: {example['inputs_pretokenized']}")
    print(f"Prediction: {prediction}\n")

# Define postprocessor for QA evaluation
def qa_postprocessor(answer, example=None, is_target=False):
    if is_target:
        return [example["targets_pretokenized"]]
    return answer

# Evaluate using SQuAD metrics
metrics = interactive_model.evaluate(
    examples=validation_examples,
    metric_fns=[t5_metrics.squad]
)
print(f"Metrics: {metrics}")
```

Sources:
- [t5x/notebooks/introduction.ipynb:300-565](t5x/notebooks/introduction.ipynb:300-565)
- [t5x/notebooks/evaluation.ipynb:498-576](t5x/notebooks/evaluation.ipynb:498-576)

---

# Page: Infrastructure

# Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/__init__.py](t5x/__init__.py)
- [t5x/config_utils.py](t5x/config_utils.py)
- [t5x/configs/__init__.py](t5x/configs/__init__.py)
- [t5x/configs/runs/__init__.py](t5x/configs/runs/__init__.py)
- [t5x/gin_utils.py](t5x/gin_utils.py)
- [t5x/partitioning.py](t5x/partitioning.py)
- [t5x/partitioning_test.py](t5x/partitioning_test.py)

</details>



This page provides an overview of the supporting infrastructure components in T5X. Infrastructure components are the foundational utilities that enable the core training and inference systems to operate efficiently on distributed hardware. 

For detailed information about specific infrastructure components, see the following pages:
- [Partitioning](#6.1) - System for distributing computation across accelerator devices
- [Configuration System](#6.2) - Managing configuration with Gin and Fiddle
- [Model Export](#6.3) - Exporting models to TensorFlow SavedModel format
- [Loss Functions](#6.4) - Loss computation and normalization strategies

## Infrastructure Components Overview

The T5X framework provides several key infrastructure components that support the main training and inference pipelines. These components are primarily utilities that enable efficient model training, evaluation, and inference across distributed hardware.

```mermaid
graph TD
    subgraph "T5X Infrastructure Components"
        Part["Partitioning System<br>partitioning.py"] --> Mesh["JAX Mesh<br>jax.sharding.Mesh"]
        Part --> LogicalRules["Logical Axis Rules<br>standard_logical_axis_rules()"]
        Part --> DataLayout["Data Layout<br>DataLayout"]
        
        Config["Configuration System"] --> Gin["Gin Config<br>gin_utils.py"]
        Config --> Fiddle["Fiddle Config<br>config_utils.py"]
        
        Export["Model Export<br>export_lib.py"]
        
        Loss["Loss Functions<br>losses.py"]
    end
    
    subgraph "Uses Infrastructure"
        Training["Training System<br>train.py"]
        Eval["Evaluation<br>eval.py"]
        Infer["Inference<br>infer.py"]
    end
    
    Part --> Training
    Part --> Eval
    Part --> Infer
    
    Config --> Training
    Config --> Eval
    Config --> Infer
    
    Export --> Infer
    
    Loss --> Training
    Loss --> Eval
```

Sources: [t5x/partitioning.py:15-16](), [t5x/gin_utils.py:15-16](), [t5x/config_utils.py:15-16]()

## Partitioning System

The partitioning system is a critical infrastructure component that enables T5X to distribute computation across hardware accelerators like TPUs and GPUs. It handles how model parameters, activations, and computations are distributed across devices.

### Core Components of the Partitioning System

```mermaid
classDiagram
    class BasePartitioner {
        <<abstract>>
        +mesh: Mesh
        +data_partition_spec
        +get_data_layout()
        +get_mesh_axes()
        +partition()
        +compile()
    }
    
    class PjitPartitioner {
        +mesh: Mesh
        +logical_axis_rules
        +partition()
        +compile()
    }
    
    Mesh -- BasePartitioner
    BasePartitioner <|-- PjitPartitioner
    
    class LocalChunker {
        +get_local_chunk_info()
        +get_shard_id()
        +get_replica_id()
    }
    
    BasePartitioner -- LocalChunker
    
    class DataLayout {
        +batch_size
        +shard_id
        +num_shards
        +is_first_host_in_replica_set
    }
    
    BasePartitioner -- DataLayout : creates
```

Sources: [t5x/partitioning.py:650-968]()

### Mesh Creation and Management

The partitioning system provides utilities for creating and managing JAX device meshes, which define how devices are organized for distributed computation:

- `default_mesh()`: Creates a default mesh for common hardware configurations
- `get_mesh()`: Constructs a specific JAX mesh for model-parallel computation
- `get_cpu_mesh()`: Creates a mesh for CPU testing
- `get_gpu_mesh()`: Creates a mesh that takes advantage of NVLink for GPUs

Partitioning also provides logical axis rules that map model dimensions (e.g., "batch", "embed", "vocab") to mesh axes (e.g., "data", "model").

Sources: [t5x/partitioning.py:294-411](), [t5x/partitioning.py:545-624]()

### Hardware Mapping Strategies

```mermaid
flowchart TD
    subgraph "Hardware"
        TPU["TPU Mesh"]
        GPU["GPU Cluster"]
        CPU["CPU"]
    end
    
    subgraph "Logical Mesh"
        DataParallel["Data Parallelism<br>'data' axis"]
        ModelParallel["Model Parallelism<br>'model' axis"]
    end
    
    subgraph "Logical Axes"
        Batch["'batch'"]
        Vocab["'vocab'"]
        Embed["'embed'"]
        Heads["'heads'"]
        Mlp["'mlp'"]
    end
    
    TPU --- Mesh
    GPU --- Mesh
    CPU --- Mesh
    
    Mesh(["Hardware Mesh<br>jax.sharding.Mesh"]) --- DataParallel
    Mesh --- ModelParallel
    
    Batch --> DataParallel
    Vocab --> ModelParallel
    Heads --> ModelParallel
    Mlp --> ModelParallel
    Embed --> ModelParallel
    
    Rules["Logical Axis Rules<br>standard_logical_axis_rules()"] -.-> |maps| Batch
    Rules -.-> |maps| Vocab
    Rules -.-> |maps| Heads
    Rules -.-> |maps| Mlp
    Rules -.-> |maps| Embed
```

Sources: [t5x/partitioning.py:77-109](), [t5x/partitioning.py:545-624]()

## Configuration System

T5X provides two configuration systems that work together to enable flexible configuration of training, evaluation, and inference pipelines:

### Gin Configuration

The Gin configuration system allows runtime configuration through gin files and command-line bindings:

- Parses configuration files and bindings
- Provides utility functions for processing gin flags and arguments
- Enables writing gin configurations to model directories and TensorBoard summaries

Sources: [t5x/gin_utils.py:15-168]()

### Fiddle Configuration

Fiddle is a more recent configuration system that complements Gin:

- Provides a Python-based configuration API
- Supports serialization and deserialization of configurations
- Integrates with command-line flags

Sources: [t5x/config_utils.py:15-216]()

### Usage Example

T5X provides infrastructure for loading configurations in multiple ways:

```
# Gin configuration
--gin_file=configs/runs/pretrain.gin
--gin.MODEL_DIR="gs://my-bucket/experiment"

# Fiddle configuration
--fdl_config_file=path/to/config.json
```

Sources: [t5x/gin_utils.py:52-91](), [t5x/config_utils.py:125-201]()

## Model Export

T5X includes infrastructure for exporting trained models to formats that can be served in production environments:

- Export to TensorFlow SavedModel format
- Support for different serving signatures
- Integration with the partitioning system to handle distributed models

The export system translates T5X JAX-based models into TensorFlow-compatible formats for deployment.

Sources: Architecture diagram

## Loss Functions

The loss functions infrastructure provides computations used for model training:

- Cross-entropy loss functions
- Z-loss (auxiliary loss to stabilize training)
- Support for different normalization strategies
- Adaptable for sequence modeling tasks

These loss functions are configurable and can be customized for different training setups.

Sources: Architecture diagram

## End-to-End Infrastructure Flow

The following diagram shows how infrastructure components interact in a typical T5X workflow:

```mermaid
sequenceDiagram
    participant Config as "Configuration System"
    participant Part as "Partitioning System"
    participant Loss as "Loss Functions"
    participant Train as "Training System"
    participant Export as "Model Export"
    participant Serve as "Serving Environment"
    
    Config->>Part: Configure partitioning strategy
    Config->>Train: Configure training parameters
    Config->>Loss: Configure loss functions
    
    Part->>Train: Set up distributed execution
    Loss->>Train: Provide loss computation
    
    Train->>Export: Trained model
    Part->>Export: Partitioning information
    Export->>Serve: Exported SavedModel
```

Sources: [t5x/partitioning.py](), [t5x/gin_utils.py](), [t5x/config_utils.py]()

## Infrastructure Integration with Models

The infrastructure components are designed to work seamlessly with T5X models:

| Infrastructure Component | Primary Role | Integration with Models |
|--------------------------|--------------|-------------------------|
| Partitioning System | Distribute computation | Maps model logical axes to hardware |
| Configuration System | Manage runtime settings | Configures model architectures and hyperparameters |
| Model Export | Enable deployment | Translates JAX models to TensorFlow format |
| Loss Functions | Enable training | Provides optimization targets for models |

Sources: [t5x/partitioning.py:545-624]()

## Key Design Principles

The T5X infrastructure components follow several key design principles:

1. **Hardware Independence**: Models can be defined without knowledge of the underlying hardware
2. **Flexible Partitioning**: Support for different parallelism strategies (data, model, expert)
3. **Configuration Flexibility**: Multiple ways to configure the system (Gin, Fiddle)
4. **Scalability**: Designed to scale from single devices to large TPU/GPU clusters

These principles enable T5X to effectively utilize modern hardware accelerators while maintaining a clean model definition interface.

Sources: [t5x/partitioning.py:650-696]()

---

# Page: Partitioning

# Partitioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/partitioning.py](t5x/partitioning.py)
- [t5x/partitioning_test.py](t5x/partitioning_test.py)

</details>



## Purpose and Scope

This document details the partitioning system in T5X, which is responsible for distributing model parameters and computation across accelerator devices (TPUs, GPUs). The partitioning system leverages JAX's SPMD (Single Program Multiple Data) capabilities to efficiently scale training and inference across multiple devices, enabling both data parallelism and model parallelism approaches.

The partitioning system provides abstractions for:
- Creating device meshes that represent physical hardware topologies
- Defining logical axis rules that map tensor dimensions to mesh axes
- Transforming functions to run in a distributed manner using JAX's `pjit`
- Managing the movement of parameters between devices and hosts

For information about the training system that uses partitioning, see [Training System](#3).

Sources: [t5x/partitioning.py:15-45]()

## Core Concepts

### Parallelism Strategies

T5X supports two main forms of parallelism:

1. **Data Parallelism**: The same model is replicated across multiple devices, with each processing different batches of data. Results are then aggregated.
2. **Model Parallelism**: Model parameters are sharded across devices, allowing larger models to fit in memory. Each device holds a portion of the model.

T5X's partitioning system allows combining these approaches by dividing available devices into a logical mesh with different axes for data and model parallelism.

Sources: [t5x/partitioning.py:543-624](), [t5x/partitioning.py:728-757]()

### Device Meshes

A device mesh is a logical arrangement of physical accelerator devices. In T5X, meshes are typically created with two axes:
- `data`: For data-parallel computation
- `model`: For model-parallel computation

For multi-slice environments, a third `replica` axis may be added.

**Device Mesh Representation**

```mermaid
flowchart TD
    subgraph "Device Mesh Hierarchy"
        GlobalMesh["Global Mesh (all devices)"]
        LocalMesh["Local Mesh (per-host devices)"]
        SubMesh["Model-parallel Submesh"]
        
        GlobalMesh --> LocalMesh
        GlobalMesh --> SubMesh
    end
    
    subgraph "Logical Structure"
        DataAxis["Data Axis (batch parallelism)"]
        ModelAxis["Model Axis (parameter parallelism)"]
        ReplicaAxis["Replica Axis (multi-slice)"]
        
        DataAxis --> GlobalMesh
        ModelAxis --> GlobalMesh
        ReplicaAxis -.-> GlobalMesh
    end
```

Sources: [t5x/partitioning.py:76-103](), [t5x/partitioning.py:105-258]()

### Logical Axis Rules

Logical axis rules define how tensor dimensions map to mesh axes. Each rule is a tuple of `(logical_axis_name, mesh_axis_name)`, where:
- `logical_axis_name`: A name for a tensor dimension (e.g., "batch", "vocab", "embed")
- `mesh_axis_name`: The mesh axis to shard along (e.g., "data", "model", or `None` for replication)

These rules allow for hardware-agnostic model definitions while enabling flexible partitioning strategies.

Sources: [t5x/partitioning.py:545-625]()

## Architecture

### Partitioner Class Hierarchy

```mermaid
classDiagram
    class BasePartitioner {
        <<abstract>>
        +mesh : Mesh
        +data_partition_spec : PartitionSpec
        +data_mesh_size : int
        +params_on_devices : bool
        +partition(fn, in_axis_resources, out_axis_resources)
        +compile(partitioned_fn, *args)
        +get_mesh_axes(train_state)
        +get_data_layout(batch_size)
    }
    
    class BasePjitPartitioner {
        +mesh : Mesh
        +_local_chunker : LocalChunker
        +partition(fn, in_axis_resources, out_axis_resources)
        +compile(partitioned_fn, *args)
    }
    
    class PjitPartitioner {
        +logical_axis_rules : LogicalAxisRules
        +get_logical_axes(train_state)
        +get_mesh_axes(train_state)
    }
    
    class PjittedFnWithContext {
        +__call__(*args, **kwargs)
        +lower(*args, **kwargs)
    }
    
    BasePartitioner <|-- BasePjitPartitioner
    BasePjitPartitioner <|-- PjitPartitioner
    BasePjitPartitioner ..> PjittedFnWithContext : creates
```

The main classes in the partitioning system are:

- **BasePartitioner**: Abstract base class defining the partitioning interface
- **BasePjitPartitioner**: Implements partitioning using JAX's `pjit`
- **PjitPartitioner**: Adds support for logical axis rules
- **PjittedFnWithContext**: Wraps pjitted functions with appropriate mesh contexts

Sources: [t5x/partitioning.py:649-936](), [t5x/partitioning.py:939-961](), [t5x/partitioning.py:963-1001](), [t5x/partitioning.py:1003-1134]()

### Mesh Creation Process

```mermaid
flowchart TD
    Start["Mesh Creation Request"] --> MeshOptions{Mesh Options?}
    
    MeshOptions -->|"Custom Submesh"| GetMesh["get_mesh(model_parallel_submesh)"]
    MeshOptions -->|"Platform specific"| PlatformCheck{Platform?}
    MeshOptions -->|"Multi-slice"| HybridMesh["create_hybrid_device_mesh()"]
    
    PlatformCheck -->|"CPU"| GetCPUMesh["get_cpu_mesh()"]
    PlatformCheck -->|"GPU"| GetGPUMesh["get_gpu_mesh(num_partitions)"]
    PlatformCheck -->|"TPU"| TPUConfig["Select TPU config based on num_partitions"]
    
    TPUConfig --> GetMesh
    GetCPUMesh --> MeshResult["Return Mesh Object"]
    GetGPUMesh --> MeshResult
    GetMesh --> MeshResult
    HybridMesh --> MeshResult
```

The mesh creation process selects the appropriate mesh configuration based on:
- Hardware platform (TPU, GPU, CPU)
- Number of desired partitions or explicit submesh configuration
- Single or multi-slice environment

Sources: [t5x/partitioning.py:294-411]()

### Data Distribution with LocalChunker

The `LocalChunker` utility determines how global arrays are divided across hosts:

- Calculates which slice of a global array belongs to the current host
- Tracks replica IDs for checkpoint writing coordination
- Computes shard IDs for data pipeline integration

Sources: [t5x/partitioning.py:416-542]()

## Usage and Configuration

### Standard Logical Axis Rules

T5X provides standard rules for common tensor dimensions:

| Logical Axis | Description | Typical Mapping |
|--------------|-------------|-----------------|
| `batch` | Batch dimension | `data` |
| `vocab` | Vocabulary dimension | `model` |
| `embed` | Embedding dimension | Varies by config |
| `mlp` | MLP dimension | `model` |
| `heads` | Attention heads | `model` |
| `kv` | Key/value dimensions | None (replicated) |
| `length` | Sequence length | None (replicated) |
| `layers` | Model layers | None (replicated) |

The exact mapping can be customized based on activation and parameter partitioning dimensions.

Sources: [t5x/partitioning.py:545-625]()

### Configuring the Partitioner

```python
# 1D parameter partitioning, 1D activation partitioning
partitioner = PjitPartitioner(
    num_partitions=8,  # or model_parallel_submesh=(2,2,1,2)
    logical_axis_rules=standard_logical_axis_rules(
        activation_partitioning_dims=1,
        parameter_partitioning_dims=1
    )
)

# 2D parameter partitioning, 1D activation partitioning
partitioner = PjitPartitioner(
    num_partitions=8, 
    logical_axis_rules=standard_logical_axis_rules(
        activation_partitioning_dims=1,
        parameter_partitioning_dims=2
    )
)
```

The partitioner can be configured with:
- Number of partitions or explicit submesh configuration
- Activation and parameter partitioning dimensionality (1D or 2D)
- Custom logical axis rules
- Hardware backend selection

Sources: [t5x/partitioning.py:1006-1081]()

### Partitioning Functions and States

```mermaid
flowchart LR
    subgraph "Partitioning Workflow"
        CreatePartitioner["Create PjitPartitioner"]
        GetLogicalAxes["Get logical axes from train state"]
        MapToMeshAxes["Map to mesh axes via rules"]
        PartitionFn["Partition function with mesh axes"]
        ExecuteFn["Execute partitioned function"]
        
        CreatePartitioner --> GetLogicalAxes
        GetLogicalAxes --> MapToMeshAxes
        MapToMeshAxes --> PartitionFn
        PartitionFn --> ExecuteFn
    end
```

To partition a function and execute it:

1. Create a partitioner with appropriate configuration
2. Get logical axes for the train state using `partitioner.get_logical_axes()`
3. Map logical axes to mesh axes using `partitioner.get_mesh_axes()`
4. Partition the function using `partitioner.partition()`
5. Optionally compile the function with `partitioner.compile()`
6. Execute the partitioned function

Sources: [t5x/partitioning.py:872-936](), [t5x/partitioning.py:1082-1134]()

## Hardware Considerations

### TPU-Specific Configurations

For TPUs, the system supports different model-parallel submesh configurations based on the TPU version and available slices:

- TPU v2/v3: Configurations optimized for 2D meshes
- TPU v4: Configurations that leverage 3D meshes and megacore

The system automatically selects an appropriate configuration based on the requested number of partitions and available devices.

Sources: [t5x/partitioning.py:362-410]()

### GPU-Specific Optimizations

For GPUs, the partitioning system:
- Creates meshes that preferentially place model parallelism on NVLink connections
- Organizes devices in a hierarchy of local devices (NVLink) and remote devices (network)
- Balances data and model parallelism based on available connections

Sources: [t5x/partitioning.py:272-291]()

## Practical Examples

### DataLayout for Distributed Data Loading

The `DataLayout` object helps coordinate data pipelines with the partitioning strategy:

```python
# Get the data layout for a given batch size
data_layout = partitioner.get_data_layout(batch_size=1024)

# Use properties for data pipeline configuration
num_shards = data_layout.num_shards  # Total number of data shards
shard_id = data_layout.shard_id      # This host's shard ID
local_batch_size = batch_size // num_shards  # Per-host batch size
```

The data layout manages:
- Mapping from global batch size to per-host batch size
- Assigning shard IDs to hosts for data loading
- Tracking which host is responsible for aggregating metrics

Sources: [t5x/partitioning.py:637-835]()

### Moving Parameters to Devices

```python
# Move parameters from host to devices
train_state = partitioner.move_params_to_devices(
    train_state,
    train_state_axes
)
```

This function:
- Transfers parameters from host memory to device memory
- Applies the appropriate sharding based on the provided train state axes
- Optimizes transfers for multi-host environments

Sources: [t5x/partitioning.py:851-864]()

## Integration with JAX

The partitioning system integrates with JAX through:

- JAX's `pjit` transform for distributed function execution
- `PartitionSpec` objects that define how arrays are sharded
- `Mesh` objects that represent device topologies
- Sharding constraints to guide JAX's automatic partitioning

The system also provides utilities like `with_sharding_constraint()` to give hints to JAX's partitioning system.

Sources: [t5x/partitioning.py:68-74](), [t5x/partitioning.py:939-1001]()

## Best Practices

- Match batch size to be divisible by the data mesh size
- Choose parameter and activation partitioning dimensions based on model size and memory constraints
- For TPUs, prefer increasing cores per chip before increasing physical chip count
- For multi-slice environments, carefully configure the replica axis for optimal collective operations
- Use `partitioner.compile()` for performance-critical functions to reduce re-compilation overhead

Sources: [t5x/partitioning.py:743-835]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/__init__.py](t5x/__init__.py)
- [t5x/config_utils.py](t5x/config_utils.py)
- [t5x/configs/__init__.py](t5x/configs/__init__.py)
- [t5x/configs/runs/__init__.py](t5x/configs/runs/__init__.py)
- [t5x/gin_utils.py](t5x/gin_utils.py)

</details>



## Purpose and Scope

This document describes the configuration system in T5X, which provides flexible ways to configure model training, evaluation, and inference runs using either Gin or Fiddle. The configuration system allows users to specify hyperparameters, model architecture details, training dynamics, and other settings without modifying code.

Sources: [t5x/gin_utils.py](), [t5x/config_utils.py]()

## Overview

T5X supports two complementary configuration frameworks:

1. **Gin** - A lightweight dependency injection framework from Google
2. **Fiddle** - A more recent configuration system with stronger typing and better IDE support

Both systems enable the separation of configuration from code, allowing you to modify experiment settings without changing the underlying implementation.

```mermaid
flowchart TD
    subgraph "User Input"
        GinFiles["Gin Files (.gin)"]
        GinBindings["Gin Bindings<br>--gin.param=value"]
        FiddleConfig["Fiddle Config<br>--fdl_config"]
        FiddleFile["Fiddle Config File<br>--fdl_config_file"]
    end

    subgraph "Configuration System"
        GinParser["parse_gin_flags()"]
        FiddleParser["config_with_fiddle()"]
        ConfigChoice["run()"]
    end

    subgraph "T5X Runtime"
        Training["Training Pipeline"]
        Evaluation["Evaluation Pipeline"]
        Inference["Inference Pipeline"]
        ConfigSummary["Configuration<br>Summarization"]
    end

    GinFiles --> GinParser
    GinBindings --> GinParser
    FiddleConfig --> FiddleParser
    FiddleFile --> FiddleParser
    
    GinParser --> ConfigChoice
    FiddleParser --> ConfigChoice
    
    ConfigChoice --> Training
    ConfigChoice --> Evaluation
    ConfigChoice --> Inference
    
    ConfigChoice --> ConfigSummary
```

Sources: [t5x/gin_utils.py](). [t5x/config_utils.py:204-215]()

## Gin Configuration

### Overview of Gin

Gin is a lightweight dependency injection framework that allows you to configure Python functions and classes. It uses a simple syntax for binding parameter values to function arguments.

### Using Gin with T5X

T5X uses Gin extensively to configure various components. The `gin_utils.py` module provides utilities for working with Gin configurations in T5X.

#### Key Functions

- `parse_gin_flags`: Parses Gin configuration files and bindings from command-line flags
- `get_gin_config_str`: Retrieves the current Gin configuration as a string
- `summarize_gin_config`: Writes the Gin configuration to the model directory and TensorBoard

```mermaid
sequenceDiagram
    participant User
    participant Main as "T5X Main Script"
    participant GinUtils as "gin_utils.run()"
    participant Parser as "parse_gin_flags()"
    participant Components as "T5X Components"
    participant Summary as "summarize_gin_config()"
    
    User->>Main: Run with --gin_file and --gin_bindings
    Main->>GinUtils: Call run(main)
    GinUtils->>Parser: Parse gin files and bindings
    Parser->>Components: Configure with @gin.configurable
    Components->>Main: Execute with configuration
    Main->>Summary: Write configuration to model_dir
    Summary-->>User: Save config.gin and TensorBoard summary
```

Sources: [t5x/gin_utils.py:52-90](), [t5x/gin_utils.py:114-130]()

### Gin Configuration Files and Bindings

T5X uses two mechanisms for Gin configuration:

1. **Gin Files**: Configuration files with `.gin` extension that contain parameter bindings
2. **Gin Bindings**: Command-line arguments that provide additional or overriding bindings

```
# Example Gin file structure
import t5.data.mixtures
import t5x.models
import t5x.partitioning

MODEL = @models.EncoderDecoderModel()
MIXTURE_OR_TASK_NAME = "c4_v220_span_corruption"
TASK_FEATURE_LENGTHS = {"inputs": 512, "targets": 114}
TRAIN_STEPS = 1000000
DROPOUT_RATE = 0.1
BATCH_SIZE = 256
```

To use a Gin configuration, you would run T5X with:

```
python -m t5x.train \
  --gin_file=t5x/configs/runs/pretrain.gin \
  --gin_file=t5x/configs/models/t5_base.gin \
  --gin.MODEL_DIR=\"/path/to/model_dir\"
```

Sources: [t5x/gin_utils.py:52-90](), [t5x/gin_utils.py:93-111]()

### Utility Functions

`gin_utils.py` also provides several utility functions that can be used within Gin configurations:

- `sum_fn`: Computes the sum of two variables
- `bool_fn`: Converts a value to boolean
- `string_split_fn`: Splits a string and optionally retrieves a specific index

These can be useful for dynamic configuration values or simple transformations within Gin files.

Sources: [t5x/gin_utils.py:143-167]()

## Fiddle Configuration

### Overview of Fiddle

Fiddle is a newer configuration system that offers stronger typing, better IDE support, and more structured configuration objects compared to Gin. It allows for more complex configurations with better validation.

### Using Fiddle with T5X

T5X supports Fiddle through the `config_utils.py` module, which provides functions for creating and manipulating Fiddle configurations.

#### Key Functions

- `using_fdl`: Determines if Fiddle configuration flags are set
- `config_with_fiddle`: Configures a T5X function (like `train` or `eval`) using Fiddle
- `summarize_fiddle_config`: Writes Fiddle configurations to the model directory and TensorBoard

```mermaid
sequenceDiagram
    participant User
    participant Main as "T5X Main Script"
    participant ConfigUtils as "config_utils.run()"
    participant FiddleConfig as "config_with_fiddle()"
    participant Components as "T5X Components"
    participant Summary as "summarize_fiddle_config()"
    
    User->>Main: Run with --fdl_config or --fdl_config_file
    Main->>ConfigUtils: Call run(main)
    ConfigUtils->>FiddleConfig: Create buildable from flags
    FiddleConfig->>Components: Configure with fdl.Buildable
    Components->>Main: Execute with configuration
    Main->>Summary: Write configuration to model_dir
    Summary-->>User: Save fiddle_config.txt, fiddle_config.json and TensorBoard summary
```

Sources: [t5x/config_utils.py:37-43](), [t5x/config_utils.py:125-201](), [t5x/config_utils.py:71-118]()

### Fiddle Configuration Files and Objects

Fiddle uses Python code to define configurations, which can be provided in two ways:

1. **Fiddle Config File**: A JSON file containing a serialized Fiddle configuration
2. **Fiddle Config**: A reference to a Python function that returns a Fiddle configuration

To use a Fiddle configuration, you would run T5X with:

```
python -m t5x.train \
  --fdl_config=path.to.config_module.get_config
```

or

```
python -m t5x.train \
  --fdl_config_file=/path/to/fiddle_config.json
```

Sources: [t5x/config_utils.py:125-201]()

## Choosing Between Gin and Fiddle

T5X supports both Gin and Fiddle, but they are mutually exclusive for a given run. The choice between them depends on your preferences and requirements:

| Feature | Gin | Fiddle |
|---------|-----|--------|
| Syntax | Simple text format | Python code or JSON |
| Type checking | Limited | Strong |
| IDE support | Basic | Better |
| Complexity | Simpler | More complex |
| Maturity in T5X | More established | Newer addition |

The choice is determined by the command-line flags:
- Use `--gin_file` and `--gin_bindings` for Gin
- Use `--fdl_config` or `--fdl_config_file` for Fiddle

```mermaid
flowchart TD
    Start["T5X Entry Point<br>t5x.main.py"] --> ConfigCheck{"Config Type?"}
    ConfigCheck -->|"--gin_file or --gin_bindings"| GinPath["Use Gin<br>gin_utils.run()"]
    ConfigCheck -->|"--fdl_config or --fdl_config_file"| FiddlePath["Use Fiddle<br>config_utils.run()"]
    ConfigCheck -->|"Both or Neither"| Error["Error:<br>Invalid Configuration"]
    
    GinPath --> ParseGin["parse_gin_flags()"]
    FiddlePath --> ConfigWithFiddle["config_with_fiddle()"]
    
    ParseGin --> RunMain["Run Main Function"]
    ConfigWithFiddle --> RunMain
    Error --> Stop["Exit Program"]
```

Sources: [t5x/config_utils.py:147-158](), [t5x/config_utils.py:204-215]()

## Configuration Persistence and Summarization

Both Gin and Fiddle configurations can be summarized and persisted for reproducibility:

- `summarize_gin_config`: Writes Gin configurations to `config.gin` in the model directory
- `summarize_fiddle_config`: Writes Fiddle configurations to `fiddle_config.txt` and `fiddle_config.json` in the model directory

Both functions also write the configuration to TensorBoard, allowing you to view the exact configuration used for a run.

```
# Example model directory structure after a run
model_dir/
├── checkpoint_0/
├── config.gin          # For Gin runs
├── fiddle_config.txt   # For Fiddle runs
├── fiddle_config.json  # For Fiddle runs, if serializable
└── events.out.tfevents # TensorBoard events with configuration
```

Sources: [t5x/gin_utils.py:114-130](), [t5x/config_utils.py:71-118]()

## Common Configuration Patterns

T5X includes common configuration patterns in the `configs` directory:

- `configs/runs`: Contains configurations for different run types (pretraining, fine-tuning, etc.)
- `configs/models`: Contains configurations for different model architectures

These provide good starting points for your own configurations and demonstrate best practices for configuring T5X.

Sources: [t5x/configs/__init__.py](), [t5x/configs/runs/__init__.py]()

---

# Page: Model Export

# Model Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/configs/runs/export.gin](t5x/configs/runs/export.gin)
- [t5x/configs/runs/export_seqio.gin](t5x/configs/runs/export_seqio.gin)
- [t5x/export.py](t5x/export.py)
- [t5x/export_lib.py](t5x/export_lib.py)

</details>



This document covers the T5X model export system, which converts trained T5X models from JAX/Flax format into TensorFlow SavedModel format suitable for deployment in production environments. The export system provides utilities for creating servable TensorFlow models that include preprocessing, inference, and postprocessing components.

## Overview

The model export functionality in T5X allows you to:

1. Load a trained T5X checkpoint
2. Convert the JAX-based model functions to TensorFlow
3. Package the model with appropriate preprocessing and postprocessing functions
4. Export as a TensorFlow SavedModel for serving

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        InputText["Input Text (batched strings)"]
        OutputText["Output Text + Scores"]
    end
    
    subgraph "Code Entity Space"
        Preprocessor["Preprocessor Function\n(tokenization, feature conversion)"]
        ModelComputation["Model Computation\n(predict_batch_with_aux/score_batch)"]
        Postprocessor["Postprocessor Function\n(detokenization)"]
        
        ExportableModule["ExportableModule\n(TF wrapper)"]
        
        SavedModel["TensorFlow SavedModel"]
    end
    
    InputText --> Preprocessor
    Preprocessor --> ModelComputation
    ModelComputation --> Postprocessor
    Postprocessor --> OutputText
    
    Preprocessor --> ExportableModule
    ModelComputation --> ExportableModule
    Postprocessor --> ExportableModule
    
    ExportableModule --> SavedModel
```

Sources: [t5x/export_lib.py:117-226](), [t5x/export_lib.py:295-414](), [t5x/export_lib.py:1050-1127]()

## Export Architecture

The T5X export system is centered around the `ExportableModule` class, which wraps all the components needed for inference and packages them as a TensorFlow module.

```mermaid
classDiagram
    class ExportableModule {
        +__init__(preproc_tf_fn, model_tf_fn, postproc_tf_fn, params, batch_size, ...)
        +__call__(*input_batches) Tuple[Any, Any]
        +_call(*args, tree_def=None)
        +preproc_func(*args)
    }
    
    class CreateInferenceFunction {
        +model: BaseTransformerModel
        +inference_mode: Union[str, CustomInferenceMode]
        +partitioner: Optional[BasePartitioner]
        +enable_jax2tf: bool
        +Returns: InferenceFn
    }
    
    class CreatePreprocessorFn {
        +batch_size: Optional[int]
        +output_features: Mapping[str, Feature]
        +task_feature_lengths: Mapping[str, int]
        +tokenized_inputs: bool
        +Returns: PreprocessorFn
    }
    
    class CreatePostprocessorFn {
        +vocab: Vocabulary
        +inference_mode: Union[str, CustomInferenceMode]
        +decode_outputs: bool
        +output_feature_names: Optional[List[str]]
        +Returns: PostprocessorFn
    }
    
    ExportableModule --> CreateInferenceFunction: uses
    ExportableModule --> CreatePreprocessorFn: uses
    ExportableModule --> CreatePostprocessorFn: uses
```

Sources: [t5x/export_lib.py:117-226](), [t5x/export_lib.py:62-115]()

### Key Components

1. **Preprocessor**: Converts input text (or tokenized inputs) to model features
2. **Model Function**: JAX model function converted to TensorFlow
3. **Postprocessor**: Converts model outputs to user-friendly formats 
4. **ExportableModule**: TensorFlow module that combines all components

The export process involves creating these components and then saving them as a TensorFlow SavedModel.

## Export Workflow

The following diagram shows the detailed workflow of the model export process:

```mermaid
flowchart TD
    start["save()"] --> load["Load parameters from checkpoint"]
    load --> prep["Create preprocessor function"]
    prep --> inference["Create inference function"]
    inference --> post["Create postprocessor function"]
    post --> module["Create ExportableModule"]
    module --> warmup["Create warmup examples (optional)"]
    warmup --> export["Export to SavedModel"]
    
    subgraph "Parameters"
        checkpoint["RestoreCheckpointConfig\n(path, mode, dtype)"]
        model["BaseTransformerModel\n(EncoderDecoderModel/DecoderOnlyModel)"]
        partitioner["PjitPartitioner"]
        task_feature_lengths["Task feature lengths mapping"]
        output_features["Output features mapping"]
        inference_mode["Inference mode (predict/score)"]
    end
    
    checkpoint --> load
    model --> inference
    partitioner --> inference
    task_feature_lengths --> prep
    output_features --> prep
    inference_mode --> inference
```

Sources: [t5x/export_lib.py:417-456](), [t5x/configs/runs/export.gin:58-74]()

### Steps in Detail

1. **Load Parameters**: Parameters are loaded from a checkpoint using `load_params_from_checkpoint`
2. **Create Preprocessor**: A preprocessor function is created based on the model's requirements
3. **Create Inference Function**: The model's prediction function is converted to TensorFlow
4. **Create Postprocessor**: A postprocessor function is created to format model outputs
5. **Create ExportableModule**: All components are wrapped in an `ExportableModule`
6. **Export to SavedModel**: The module is exported to TensorFlow SavedModel format

## Core Components

### ExportableModule

The `ExportableModule` class is a TensorFlow module that wraps the preprocessor, model, and postprocessor functions. It provides a unified interface for inference.

```python
# Core structure of ExportableModule
class ExportableModule(tf.Module):
  def __init__(self, preproc_tf_fn, model_tf_fn, postproc_tf_fn, params, batch_size, ...):
    # Initialize module with preprocessor, model function, and postprocessor
    # Convert model parameters to TensorFlow variables
    
  def __call__(self, *input_batches) -> Tuple[Any, Any]:
    # Process inputs through the model pipeline
    features = self._preproc_tf_fn(*input_batches)
    model_output = self._model_tf_fn(features)
    return self._postproc_tf_fn(model_output)
```

Sources: [t5x/export_lib.py:117-226]()

### Preprocessors

Preprocessors convert input text (or tokenized inputs) to the feature format expected by the model. T5X provides several preprocessor creation functions:

| Preprocessor Function | Description | Source |
|---|---|---|
| `create_preprocessor` | Standard text preprocessing for encoder-decoder models | [t5x/export_lib.py:553-656]() |
| `create_dual_encoder_preprocessor` | For dual encoder models with paired inputs | [t5x/export_lib.py:659-728]() |
| `create_decoder_preprocessor` | For decoder-only models | [t5x/export_lib.py:731-823]() |
| `create_preprocessor_from_task` | Uses a SeqIO task's preprocessing pipeline | [t5x/export_lib.py:939-962]() |
| `create_preprocessor_with_decoder_params` | Adds decoder parameters to inputs | [t5x/export_lib.py:965-1031]() |

The preprocessors typically handle:
- Tokenization of text inputs
- Padding/truncation to specified sequence lengths
- Creating special tokens (like autoregressive inputs)
- Formatting into the structure expected by the model

Sources: [t5x/export_lib.py:553-1031]()

### Inference Functions

The inference function is created using `create_inference_function`, which takes a model and converts its prediction function to TensorFlow:

```python
# Simplified structure of create_inference_function
def create_inference_function(
    model: models.BaseTransformerModel,
    inference_mode: Union[str, CustomInferenceMode],
    partitioner: Optional[partitioning.BasePartitioner],
    enable_jax2tf: bool,
    ...
) -> InferenceFn:
    # Get the model function based on inference_mode
    # Apply partitioning if needed
    # Convert to TensorFlow using jax2tf
    # Return a wrapped inference function
```

T5X supports two built-in inference modes:
- `predict`: Generates new sequences using `predict_batch_with_aux`
- `score`: Scores existing sequences using `score_batch`

Custom inference modes can be created using the `CustomInferenceMode` class.

Sources: [t5x/export_lib.py:295-414]()

### Postprocessors

Postprocessors convert model outputs to a user-friendly format. The main postprocessor creation function is `create_postprocessor`:

```python
# Simplified structure of create_postprocessor
def create_postprocessor(
    vocab: seqio.Vocabulary,
    inference_mode: Union[str, CustomInferenceMode],
    decode_outputs: bool = True,
    output_feature_names: Optional[List[str]] = None,
    ...
) -> PostprocessorFn:
    # Create a postprocessor based on the inference mode
    # For predict mode: handle token decoding, token counts, etc.
    # For score mode: format scores appropriately
    # Return the postprocessor function
```

The postprocessor typically handles:
- Decoding token IDs back to text
- Formatting model outputs with appropriate names
- Adding additional metadata like token counts

Sources: [t5x/export_lib.py:1050-1127]()

## Export Configuration

T5X provides standard configuration files for model export in `t5x/configs/runs/export.gin` and `t5x/configs/runs/export_seqio.gin`.

### Required Configuration

The following parameters must be specified in the export configuration:

| Parameter | Description |
|---|---|
| `MODEL` | The T5X model to export |
| `TASK_FEATURE_LENGTHS` | Maximum sequence lengths for model features |
| `CHECKPOINT_PATH` | Path to the model checkpoint |
| `MODEL_OUTPUT_DIR` | Directory to write the exported model |
| `MODEL_NAME` | Name of the exported model |

Example configuration:

```gin
# Base model configuration
MODEL = @models.EncoderDecoderModel()
TASK_FEATURE_LENGTHS = {'inputs': 512, 'targets': 128}
CHECKPOINT_PATH = '/path/to/checkpoint'
MODEL_OUTPUT_DIR = '/path/to/output/1'  # Must end with a version number
MODEL_NAME = 'my_t5_model'

# Optional configurations
BATCH_SIZE = 16  # Set to None for polymorphic batch size
BEAM_SIZE = 4  # Number of decodes for beam search
```

Sources: [t5x/configs/runs/export.gin:1-19](), [t5x/configs/runs/export.gin:35-42]()

### Common Options

| Option | Description | Default |
|---|---|---|
| `batch_size` | Batch size for the model (None for dynamic) | `None` |
| `beam_size` | Number of beams for beam search | `1` |
| `inference_mode` | Mode of inference (`'predict'` or `'score'`) | `'predict'` |
| `jit_compile` | Whether to JIT compile the TensorFlow function | `True` |
| `use_batch_function` | Use TF batch function for efficient batching | `False` |
| `enable_xla` | Enable XLA for the exported model | `True` |
| `native_lowering` | Use native serialization for the exported model | `True` |

Sources: [t5x/configs/runs/export.gin:58-74](), [t5x/configs/runs/export.gin:92-95]()

## Usage

### Basic Export Command

To export a model using the command-line interface:

```bash
python -m t5x.export \
  --gin_file=t5x/configs/runs/export.gin \
  --gin_file=t5x/configs/models/t5_1_1/base.gin \
  --gin.MODEL_OUTPUT_DIR=\"/tmp/exported_model/1\" \
  --gin.MODEL_NAME=\"t5_base\" \
  --gin.CHECKPOINT_PATH=\"/path/to/checkpoint\" \
  --gin.TASK_FEATURE_LENGTHS="{'inputs': 512, 'targets': 128}"
```

For exporting with SeqIO task-based preprocessing:

```bash
python -m t5x.export \
  --gin_file=t5x/configs/runs/export_seqio.gin \
  --gin_file=t5x/configs/models/t5_1_1/base.gin \
  --gin.MIXTURE_OR_TASK_NAME=\"my_task\" \
  --gin.MODEL_OUTPUT_DIR=\"/tmp/exported_model/1\" \
  --gin.MODEL_NAME=\"t5_base\" \
  --gin.CHECKPOINT_PATH=\"/path/to/checkpoint\" \
  --gin.TASK_FEATURE_LENGTHS="{'inputs': 512, 'targets': 128}"
```

Sources: [t5x/export.py:15-94](), [t5x/configs/runs/export_seqio.gin:1-22]()

### Using the Exported Model

The exported model can be used with TensorFlow Serving or loaded directly in Python:

```python
import tensorflow as tf

# Load the model
model = tf.saved_model.load('/tmp/exported_model/1')

# Run inference
outputs = model(tf.constant(['Translate to French: Hello world']))
text, scores = outputs

print("Generated text:", text.numpy())
print("Scores:", scores.numpy())
```

The model accepts a batch of strings as input and returns generated text and scores.

## Advanced Configuration

### Customizing Preprocessing

You can customize the preprocessing by creating a custom preprocessor function and configuring it in the export:

```gin
# Use a custom preprocessor
export_lib.save:
  create_preprocessor_fn = @my_custom_preprocessor

# Custom preprocessor configuration
my_custom_preprocessor:
  tokenized_inputs = True
  split_separator = "|"
```

### Exporting with Polymorphic Batch Size

To export a model with dynamic batch size support:

```gin
# Set batch_size to None for polymorphic batch sizes
BATCH_SIZE = None

# Configure allowed batch sizes (optional)
export_lib.ExportableModule:
  allowed_batch_sizes = [1, 8, 16, 32, 64]
```

Sources: [t5x/export_lib.py:177-182]()

### Warmup Examples

The export system can generate warmup examples to improve initial serving performance:

```gin
# Configure warmup examples
export_lib.save:
  write_warmup_example_fn = @export_lib.write_warmup_examples
  warmup_examples = ["Translate to French: Hello world", "Summarize: This is a test"]
```

Sources: [t5x/export_lib.py:1186-1248]()

## Conclusion

The T5X model export system provides a flexible way to convert JAX-based T5X models to TensorFlow SavedModel format for deployment. By understanding the components and configuration options detailed in this document, you can customize the export process to meet your specific deployment requirements.

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/losses.py](t5x/losses.py)
- [t5x/losses_test.py](t5x/losses_test.py)

</details>



This document describes the loss functions implemented in T5X, their purpose, special features, and normalization strategies. Loss functions are a critical component in the training pipeline, converting model predictions into scalar values that can be minimized through optimization. For information about optimizers, see [Train State and Optimizers](#3.4).

## Overview of Loss Functions in T5X

T5X provides specialized loss function implementations focused on training large language models efficiently, with particular attention to numerical stability, auxiliary regularization terms, and flexible normalization strategies.

```mermaid
flowchart LR
    subgraph "LossComputation"
        logits["Model Logits"] --> CEL["cross_entropy_with_logits()"]
        targets["Target Tokens"] --> CEL
        CEL --> WCE["compute_weighted_cross_entropy()"]
        weights["Token Weights"] --> WCE
        labelSmoothing["Label Smoothing"] --> WCE
        zLoss["Z-Loss Coefficient"] --> CEL
        WCE --> loss["Final Loss"]
        CEL --> zLossOut["Z-Loss Output"]
    end
```

Sources: [t5x/losses.py:15-59](). [t5x/losses.py:132-196]()

## Cross-Entropy Loss Implementation

The core of T5X's loss computation is the `cross_entropy_with_logits` function, which provides:

1. Stable gradient computation through custom forward/backward passes
2. An auxiliary "z-loss" term to prevent numerical instability
3. Efficient vectorized implementation

### Basic Cross-Entropy Computation

The basic cross-entropy is implemented as:
```
-jnp.sum(targets * log_softmax, axis=-1)
```

Where `log_softmax` is the log-softmax of the model's logits, and targets are typically one-hot encoded ground truth labels.

Sources: [t5x/losses.py:27-59]()

### Z-Loss Auxiliary Term

Z-loss is a regularization term added to the cross-entropy loss that serves two important purposes:

1. Prevents logits from drifting too far from zero, which is particularly important for bfloat16 precision
2. Encourages logits to be normalized log-probabilities

The z-loss is calculated as:
```
z_loss * (log(z))²
```

Where `z` is the softmax normalization constant and `z_loss` is a coefficient that controls the strength of this regularization.

```mermaid
flowchart TD
    subgraph "Z-Loss Computation"
        logits["Model Logits"] --> LS["logits_sum = logsumexp(logits)"]
        LS --> LZ["log_z = squeeze(logits_sum)"]
        LZ --> SQ["square(log_z)"]
        SQ --> ML["z_loss * square(log_z)"]
        coef["z_loss coefficient"] --> ML
        ML --> ZL["z_loss output"]
    end
```

Sources: [t5x/losses.py:27-59]()

### Custom Gradient Implementation

T5X implements a custom gradient for the cross-entropy loss using JAX's custom_vjp. This provides more stable gradients, especially during backward passes with very large or small logits.

The implementation consists of:
1. A forward pass function that computes the loss and stores intermediate values
2. A backward pass function that uses these intermediate values to compute stable gradients
3. Registration of these functions using JAX's VJP (vector-Jacobian product) mechanism

Sources: [t5x/losses.py:62-129]()

## Weighted Cross-Entropy and Normalization

The `compute_weighted_cross_entropy` function extends the basic cross-entropy implementation with:

1. Token weighting for handling padding and token importance
2. Label smoothing
3. Flexible loss normalization strategies

```mermaid
flowchart TD
    subgraph "Weighted Cross-Entropy Pipeline"
        logits["Logits [batch, length, vocab_size]"] --> soft["Create Soft Targets"]
        targets["Targets [batch, length]"] --> soft
        labelSmooth["Label Smoothing"] --> soft
        soft --> xent["cross_entropy_with_logits()"]
        zLoss["z_loss coefficient"] --> xent
        xent --> weighted["Apply Weights"]
        weights["Optional Weights [batch, length]"] --> weighted
        weighted --> norm["Apply Normalization"]
        normFactor["Loss Normalizing Factor"] --> norm
        norm --> finalLoss["Final Loss Scalar"]
    end
```

Sources: [t5x/losses.py:132-193]()

### Label Smoothing

Label smoothing is a regularization technique that replaces one-hot target vectors with "soft" targets that distribute some probability mass to non-target classes. This helps prevent the model from becoming overconfident.

T5X implements label smoothing by:
1. Setting the target class confidence to `1.0 - label_smoothing`
2. Distributing the remaining probability mass equally among non-target classes
3. Adjusting the loss by a normalizing constant to ensure proper scaling

Sources: [t5x/losses.py:162-177]()

### Loss Normalization Strategies

T5X provides several special loss normalization strategies through the `SpecialLossNormalizingFactor` enum:

1. `NUM_REAL_TARGET_TOKENS` - Normalizes by the number of non-padding tokens
2. `NUM_TOTAL_TARGET_TOKENS` - Normalizes by total token count (including padding)
3. `AVERAGE_PER_SEQUENCE` - Takes per-sequence average first, then averages over sequences

This allows for flexible loss calculation depending on the specific requirements of the training scenario.

```mermaid
flowchart TD
    subgraph "Loss Normalization Strategies"
        LNF["get_loss_normalizing_factor_and_weights()"]
        
        subgraph "Options"
            direction LR
            NRT["NUM_REAL_TARGET_TOKENS"] 
            NTT["NUM_TOTAL_TARGET_TOKENS"]
            APS["AVERAGE_PER_SEQUENCE"]
        end
        
        LNF --> choice{"Selected Strategy"}
        choice -->|"Count non-zero weights"| NRT
        choice -->|"Count all tokens"| NTT
        choice -->|"Per-sequence average"| APS
        
        NRT --> wNRT["weight_sum = sum(weights)"]
        NTT --> wNTT["weight_sum = batch_size * seq_length"]
        APS --> seqNorm["Normalize weights by sequence length"]
        seqNorm --> wAPS["weight_sum = sum(normalized_weights)"]
        
        wNRT --> outLNF["output_normalizing_factor"]
        wNTT --> outLNF
        wAPS --> outLNF
    end
```

Sources: [t5x/losses.py:196-356]()

## Packed Sequence Handling

T5X supports efficient training with packed sequences, where multiple examples are concatenated together with segment IDs to distinguish them. The loss computation handles this special case with:

1. `_sum_weights_per_segment` - Efficiently sums weights per segment for proper normalization
2. Special handling in `AVERAGE_PER_SEQUENCE` normalization to calculate per-sequence normalization factors

This ensures correct loss computation even when training with packed sequences.

```mermaid
flowchart LR
    subgraph "Packed Sequence Normalization"
        pos["decoder_positions"] --> swps["_sum_weights_per_segment()"]
        sid["decoder_segment_ids"] --> swps
        wgt["loss_weights"] --> swps
        
        swps --> normVec["normalization vector"]
        normVec --> divW["weights / norm_vec"]
        divW --> normW["normalized weights"]
    end
```

Sources: [t5x/losses.py:246-275](), [t5x/losses.py:335-349]()

## Loss Normalization Factor Selection Guide

The choice of loss normalization factor can significantly impact training dynamics. Here's a guide for when to use each strategy:

| Normalization Strategy | Use Case | Effect |
|------------------------|----------|--------|
| `None` | Default for most training | No normalization applied |
| `NUM_REAL_TARGET_TOKENS` | When token counts vary significantly | Balances contribution of tokens |
| `NUM_TOTAL_TARGET_TOKENS` | Similar to above, includes padding | Useful for certain objectives |
| `AVERAGE_PER_SEQUENCE` | Fine-tuning, especially multi-task | Treats all sequences equally regardless of length |
| Custom float value | Expert usage | Manual control over loss scaling |

Sources: [t5x/losses.py:196-213](), [t5x/losses_test.py:55-207]()

## Integration with Training Pipeline

Loss functions in T5X are typically integrated into the training loop through the Trainer class. The pipeline for loss computation generally follows these steps:

1. Model produces logits from input tokens
2. Loss function computes cross-entropy between logits and targets
3. Optional weighting and normalization are applied
4. The resulting scalar loss is used to compute gradients
5. Optimizer updates model parameters based on these gradients

```mermaid
flowchart TD
    subgraph "Loss Integration in Training"
        input["Input Batch"] --> model["T5X Model"]
        model --> logits["Logits"]
        
        logits --> loss["compute_weighted_cross_entropy()"]
        input --> targets["Extract Targets"]
        input --> weights["Extract Weights"]
        
        targets --> loss
        weights --> loss
        config["Configuration Parameters"] --> loss
        
        loss --> lossVal["Loss Value"]
        loss --> zLoss["Z-Loss"]
        
        lossVal --> grad["Compute Gradients"]
        grad --> opt["Optimizer Step"]
        opt --> update["Update Parameters"]
    end
```

Sources: [t5x/losses.py:132-193]()

## Example Loss Configuration

Here's an example of how loss functions might be configured for different scenarios:

| Scenario | Label Smoothing | Z-Loss | Normalization Strategy |
|----------|-----------------|--------|------------------------|
| Pretraining | 0.0 | 0.0001 | None |
| Fine-tuning | 0.1 | 0.0 | `AVERAGE_PER_SEQUENCE` |
| Mixed-length data | 0.0 | 0.0 | `NUM_REAL_TARGET_TOKENS` |
| Multi-task | 0.1 | 0.0001 | `AVERAGE_PER_SEQUENCE` |

These configurations can be specified through standard T5X configuration parameters. For information about the configuration system, see [Configuration System](#6.2).

Sources: [t5x/losses.py:132-193](), [t5x/losses.py:196-356]()

---

# Page: Extensions

# Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [t5x/contrib/calm/__init__.py](t5x/contrib/calm/__init__.py)
- [t5x/contrib/calm/decoding.py](t5x/contrib/calm/decoding.py)
- [t5x/contrib/calm/models.py](t5x/contrib/calm/models.py)
- [t5x/contrib/moe/__init__.py](t5x/contrib/moe/__init__.py)
- [t5x/contrib/moe/models.py](t5x/contrib/moe/models.py)
- [t5x/contrib/moe/models_test.py](t5x/contrib/moe/models_test.py)

</details>



The T5X framework provides extension modules that enhance the core functionality with specialized capabilities. These extensions are located in the `t5x/contrib/` directory and are designed to integrate seamlessly with the core T5X architecture while providing advanced features for specific use cases.

This page describes the currently available extensions in T5X:
- Mixture of Experts (MoE) - Support for models with specialized expert networks
- CALM (Confidence-Aware Language Models) - Early exit mechanism for adaptive computation

For information about the core architecture, see [Core Components](#2).

## Extension Architecture

Extensions in T5X follow a consistent pattern of extending the base model classes and integrating with the existing infrastructure. They are designed to be modular and composable with the rest of the framework.

```mermaid
flowchart TD
    subgraph "Core T5X Models"
        BaseModel["BaseModel"]
        EDDM["EncoderDecoderModel"]
        DOM["DecoderOnlyModel"]
    end

    subgraph "Extensions"
        MoEEDM["MoeEncoderDecoderModel"]
        MoEDOM["MoeDecoderOnlyModel"]
        CALMEDM["CALM EncoderDecoderModel"]
    end

    subgraph "Extension Support"
        MoEPart["MoePjitPartitioner"]
        MoEUtils["MoE Loss/Metrics"]
        CALMDec["CALM Decoding"]
    end

    BaseModel --> EDDM
    BaseModel --> DOM
    EDDM --> MoEEDM
    DOM --> MoEDOM
    EDDM --> CALMEDM
    
    MoEPart --> MoEEDM
    MoEPart --> MoEDOM
    MoEUtils --> MoEEDM
    MoEUtils --> MoEDOM
    CALMDec --> CALMEDM
```

Sources: [t5x/contrib/moe/models.py:1-50](), [t5x/contrib/calm/models.py:1-20]()

## Mixture of Experts (MoE)

Mixture of Experts (MoE) is an architectural pattern that distributes computation across multiple specialized "expert" neural networks with a routing mechanism determining which expert(s) process each token. This enables larger and more efficient models by activating only a subset of the network for each input.

### MoE Models

T5X provides two MoE model implementations that extend the base model classes:

1. `MoeEncoderDecoderModel` - Extends the base `EncoderDecoderModel` with MoE functionality
2. `MoeDecoderOnlyModel` - Extends the base `DecoderOnlyModel` with MoE functionality

Both models add support for MoE-specific auxiliary losses and metrics.

```mermaid
classDiagram
    class BaseModel {
        +loss_fn()
        +predict_batch_with_aux()
    }
    
    class EncoderDecoderModel {
        +loss_fn()
        +predict_batch_with_aux()
    }
    
    class DecoderOnlyModel {
        +loss_fn()
        +predict_batch_with_aux()
    }
    
    class MoeEncoderDecoderModel {
        +__init__(aux_loss_factor, router_z_loss_factor)
        +loss_fn()
    }
    
    class MoeDecoderOnlyModel {
        +__init__(aux_loss_factor, router_z_loss_factor)
        +loss_fn()
    }
    
    BaseModel <|-- EncoderDecoderModel
    BaseModel <|-- DecoderOnlyModel
    EncoderDecoderModel <|-- MoeEncoderDecoderModel
    DecoderOnlyModel <|-- MoeDecoderOnlyModel
```

Sources: [t5x/contrib/moe/models.py:49-255]()

### MoE Losses and Metrics

MoE models incorporate additional auxiliary losses and metrics to encourage load balancing across experts:

| Metric | Description |
|--------|-------------|
| `auxiliary_loss` | Load balancing loss to ensure experts receive similar numbers of tokens |
| `router_z_loss` | Loss to encourage router probabilities to be peaked |
| `fraction_tokens_left_behind` | Fraction of tokens not routed to any expert |
| `expert_usage` | Balance of expert utilization |
| `router_confidence` | Confidence of the router in its assignments |

These metrics are tracked and logged during training and can be used to diagnose MoE-specific issues such as expert under-utilization or routing collapse.

```mermaid
flowchart LR
    subgraph "MoE Loss Computation"
        direction TB
        Input["Input Batch"]
        Logits["Model Logits"]
        State["Model State"]
        
        CrossEnt["Cross Entropy Loss"]
        AuxLoss["Auxiliary Loss"]
        RouterLoss["Router Z-Loss"]
        
        TotalLoss["Total Loss"]
        
        Input --> CrossEnt
        Logits --> CrossEnt
        State --> AuxLoss
        State --> RouterLoss
        
        CrossEnt --> TotalLoss
        AuxLoss --> TotalLoss
        RouterLoss --> TotalLoss
    end
    
    subgraph "MoE Metrics"
        direction TB
        DiversityM["Diversity Metrics"]
        BaseM["Base Metrics"]
        FinalM["Final Metrics Map"]
        
        DiversityM --> FinalM
        BaseM --> FinalM
    end
    
    State --> DiversityM
```

Sources: [t5x/contrib/moe/models.py:257-426]()

### MoE Implementation Details

Key implementation features:

1. **Auxiliary Loss Extraction**: The `_extract_diversity_metrics` function extracts MoE metrics from the model's state, which are then used to compute auxiliary losses.

2. **Loss Computation**: The `_moe_loss_fn` function extends standard cross-entropy loss with MoE-specific auxiliary losses.

3. **Metric Reporting**: The `_expert_metrics` function aggregates and formats MoE metrics for monitoring.

The primary extension points are in the `loss_fn` methods of both MoE model classes, which override the base implementations to include MoE-specific losses in the total loss computation.

Sources: [t5x/contrib/moe/models.py:316-425](), [t5x/contrib/moe/models_test.py:35-128]()

## CALM Early Exit

CALM (Confidence-Aware Language Models) is an extension that implements an early exit mechanism for transformer models. It allows the model to skip computation of deeper transformer layers when a prediction can be made with high confidence at an intermediate layer, resulting in faster inference.

### CALM Architecture

The main component is the `EncoderDecoderModel` class in the CALM extension, which extends the base `EncoderDecoderModel` with early exit functionality:

```mermaid
flowchart TD
    subgraph "CALM Components"
        CALMModel["CALM EncoderDecoderModel"]
        ConfMethods["Confidence Methods"]
        EarlyExit["Early Exit Mechanism"]
        CustomDecoding["CALM Decoding"]
    end
    
    subgraph "Confidence Methods"
        SM["softmax_max"]
        SMD["softmax_diff"]
        SMDA["softmax_diff_approx"]
        State["state"]
        Meta["meta"]
    end
    
    CALMModel --> ConfMethods
    CALMModel --> EarlyExit
    CALMModel --> CustomDecoding
    
    SM --> EarlyExit
    SMD --> EarlyExit
    SMDA --> EarlyExit
    State --> EarlyExit
    Meta --> EarlyExit
```

Sources: [t5x/contrib/calm/models.py:115-176](), [t5x/contrib/calm/models.py:177-236]()

### Confidence-Based Early Exit

The core concept behind CALM is to measure the model's confidence in its predictions at each decoder layer and exit early if confidence exceeds a threshold. This avoids unnecessary computation of deeper layers when a prediction can be made with high confidence earlier.

```mermaid
flowchart LR
    subgraph "Early Exit Process"
        direction TB
        Input["Input Tokens"]
        Encode["Encode Input"]
        
        subgraph "Decoder Loop"
            Layer1["First Decoder Layer"]
            Check1["Confidence Check"]
            Layer2["Next Decoder Layer"]
            Check2["Confidence Check"]
            LastLayer["Final Decoder Layer"]
        end
        
        Output["Output Prediction"]
        
        Input --> Encode
        Encode --> Layer1
        Layer1 --> Check1
        Check1 -- "Low confidence" --> Layer2
        Check1 -- "High confidence" --> Output
        Layer2 --> Check2
        Check2 -- "Low confidence" --> LastLayer
        Check2 -- "High confidence" --> Output
        LastLayer --> Output
    end
```

Sources: [t5x/contrib/calm/models.py:540-857]()

### Confidence Scoring Methods

CALM provides several methods to calculate the confidence of a prediction:

| Method | Description |
|--------|-------------|
| `softmax_max` | Uses the maximum softmax probability as confidence |
| `softmax_diff` | Uses the difference between top two softmax probabilities |
| `softmax_diff_approx` | A faster approximation of softmax_diff |
| `state` | Uses cosine similarity between current and previous hidden states |
| `meta` | Uses a trained meta-classifier to predict confidence |

These methods offer different trade-offs between accuracy and computational efficiency.

Sources: [t5x/contrib/calm/models.py:177-236]()

### CALM Decoding

CALM also includes specialized decoding routines that track and log statistics about early exit decisions:

1. **Temperature Sampling**: The `temperature_sample` function extends standard sampling with tracking of:
   - Exit layer for each token
   - Confidence values at each exit point
   - Performance statistics

2. **Sampling Loop State**: The `SamplingLoopState` class maintains additional state information about confidence and exit layers during the decoding process.

Sources: [t5x/contrib/calm/decoding.py:37-69](), [t5x/contrib/calm/decoding.py:70-387]()

### CALM Configuration Parameters

CALM behavior can be controlled through several parameters:

| Parameter | Description |
|-----------|-------------|
| `apply_early_inference` | Whether to use early exit during inference |
| `conf_threshold` | Confidence threshold for triggering early exit |
| `min_exit` | Minimum decoder layer before allowing early exit |
| `first_exit` | First layer where early exit is considered |
| `exit_interval` | Interval between layers where early exit is possible |
| `conf_method` | Method used to calculate confidence |
| `position_adjusted_threshold` | Whether to adjust threshold based on position |

These parameters allow fine-tuning the trade-off between computation time and model accuracy.

Sources: [t5x/contrib/calm/models.py:121-165](), [t5x/contrib/calm/models.py:540-600]()

## Using Extensions

To use the extensions, import the appropriate modules from the `t5x.contrib` package and use the extended model classes in place of the base classes.

For MoE:
```python
from t5x.contrib.moe import models as moe_models

model = moe_models.MoeEncoderDecoderModel(
    module=transformer_module,
    input_vocabulary=input_vocab,
    output_vocabulary=output_vocab,
    optimizer_def=optimizer_def,
    aux_loss_factor=0.1,
    router_z_loss_factor=0.01,
)
```

For CALM:
```python
from t5x.contrib.calm import models as calm_models
from t5x.contrib.calm import decoding as calm_decoding

model = calm_models.EncoderDecoderModel(
    module=transformer_module,
    input_vocabulary=input_vocab,
    output_vocabulary=output_vocab,
    optimizer_def=optimizer_def,
    decode_fn=calm_decoding.temperature_sample,
    apply_early_inference=True,
    conf_threshold=0.9,
    conf_method='softmax_max',
)
```

These extensions are compatible with the standard T5X training and inference pipelines, making them easy to integrate into existing workflows.

Sources: [t5x/contrib/moe/__init__.py:1-24](), [t5x/contrib/calm/__init__.py:1-21]()

---

# Page: Mixture of Experts

# Mixture of Experts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [t5x/contrib/calm/__init__.py](t5x/contrib/calm/__init__.py)
- [t5x/contrib/calm/decoding.py](t5x/contrib/calm/decoding.py)
- [t5x/contrib/calm/models.py](t5x/contrib/calm/models.py)
- [t5x/contrib/moe/__init__.py](t5x/contrib/moe/__init__.py)
- [t5x/contrib/moe/adafactor_utils.py](t5x/contrib/moe/adafactor_utils.py)
- [t5x/contrib/moe/checkpoints.py](t5x/contrib/moe/checkpoints.py)
- [t5x/contrib/moe/checkpoints_test.py](t5x/contrib/moe/checkpoints_test.py)
- [t5x/contrib/moe/configs/runs/sparse_upcycle.gin](t5x/contrib/moe/configs/runs/sparse_upcycle.gin)
- [t5x/contrib/moe/models.py](t5x/contrib/moe/models.py)
- [t5x/contrib/moe/models_test.py](t5x/contrib/moe/models_test.py)
- [t5x/contrib/moe/partitioning.py](t5x/contrib/moe/partitioning.py)
- [t5x/contrib/moe/partitioning_test.py](t5x/contrib/moe/partitioning_test.py)
- [t5x/contrib/moe/trainer.py](t5x/contrib/moe/trainer.py)
- [t5x/contrib/moe/trainer_test.py](t5x/contrib/moe/trainer_test.py)
- [t5x/contrib/moe/training_utils.py](t5x/contrib/moe/training_utils.py)
- [t5x/contrib/moe/training_utils_test.py](t5x/contrib/moe/training_utils_test.py)

</details>



## Overview

This document describes the Mixture of Experts (MoE) implementation in the T5X framework. MoE is a sparse neural network architecture where each input token is routed to a subset of "expert" neural networks based on learned routing patterns. This approach enables significantly larger models with better computational efficiency compared to dense models.

The T5X MoE implementation includes specialized components for:
- Model architecture with MoE layers
- Distributed training with expert parallelism
- Partitioning and sharding strategies
- Custom checkpointing with sparse upcycling
- MoE-specific loss functions and metrics

For information about the CALM (Confidence-based Adaptive Language Modeling) early-exit mechanism, see [CALM Early Exit](#7.2).

## MoE Architecture

```mermaid
flowchart TD
    subgraph "Model Architecture"
        MoeModels["MoE Models"]
        EncoderDecoder["MoeEncoderDecoderModel"]
        DecoderOnly["MoeDecoderOnlyModel"]
        MoeMetrics["MoE Metrics & Losses"]
    end

    subgraph "Expert Parallelism"
        MoePartitioner["MoePjitPartitioner"]
        AxisRules["Logical Axis Rules"]
        ExpertSharding["Expert Sharding"]
    end

    subgraph "Checkpointing"
        UpcycleCheckpointer["UpcycleCheckpointer"]
        DenseToSparse["Dense-to-Sparse Conversion"]
    end

    subgraph "Training"
        MoeTrainer["MoeTrainer"]
        GradientScaling["Expert Gradient Scaling"]
    end

    MoeModels --> EncoderDecoder
    MoeModels --> DecoderOnly
    EncoderDecoder --> MoeMetrics
    DecoderOnly --> MoeMetrics

    MoePartitioner --> AxisRules
    MoePartitioner --> ExpertSharding

    MoeTrainer --> GradientScaling
    UpcycleCheckpointer --> DenseToSparse

    MoeModels --> MoeTrainer
    MoePartitioner --> MoeTrainer
    MoePartitioner --> UpcycleCheckpointer
```

Sources:
- [t5x/contrib/moe/models.py](t5x/contrib/moe/models.py)
- [t5x/contrib/moe/partitioning.py](t5x/contrib/moe/partitioning.py)
- [t5x/contrib/moe/checkpoints.py](t5x/contrib/moe/checkpoints.py)
- [t5x/contrib/moe/trainer.py](t5x/contrib/moe/trainer.py)

## MoE Model Classes

T5X provides specialized MoE versions of the main model classes that handle MoE-specific auxiliary losses and metrics:

```mermaid
classDiagram
    class BaseModel {
        <<Abstract>>
        +loss_fn()
        +predict_batch()
    }
    class EncoderDecoderModel {
        +loss_fn()
        +predict_batch_with_aux()
    }
    class DecoderOnlyModel {
        +loss_fn()
        +predict_batch_with_aux()
    }
    class MoeEncoderDecoderModel {
        +loss_fn()
        +predict_batch_with_aux()
        +aux_loss_factor: float
        +router_z_loss_factor: float
    }
    class MoeDecoderOnlyModel {
        +loss_fn()
        +predict_batch_with_aux()
        +aux_loss_factor: float
        +router_z_loss_factor: float
    }

    BaseModel <|-- EncoderDecoderModel
    BaseModel <|-- DecoderOnlyModel
    EncoderDecoderModel <|-- MoeEncoderDecoderModel
    DecoderOnlyModel <|-- MoeDecoderOnlyModel
```

Sources:
- [t5x/contrib/moe/models.py:49-151](t5x/contrib/moe/models.py:49-151)
- [t5x/contrib/moe/models.py:154-253](t5x/contrib/moe/models.py:154-253)

### MoeEncoderDecoderModel

The `MoeEncoderDecoderModel` extends the base `EncoderDecoderModel` to incorporate MoE auxiliary losses. Key differences include:

1. Additional constructor parameters:
   - `aux_loss_factor`: Weight for the auxiliary load balancing loss
   - `router_z_loss_factor`: Weight for the router z-loss

2. Modified `loss_fn` that:
   - Extracts MoE diversity metrics from the model state
   - Computes auxiliary MoE losses
   - Aggregates losses and adds them to the total loss
   - Adds MoE-specific metrics to the output

Sources:
- [t5x/contrib/moe/models.py:49-151](t5x/contrib/moe/models.py:49-151)

### MoeDecoderOnlyModel

Similarly, `MoeDecoderOnlyModel` extends `DecoderOnlyModel` with equivalent MoE-specific functionality.

Sources:
- [t5x/contrib/moe/models.py:154-253](t5x/contrib/moe/models.py:154-253)

### MoE Loss and Metrics

MoE models track several specialized metrics:

| Metric | Description |
|--------|-------------|
| `auxiliary_loss` | Load balancing loss that encourages uniform usage of experts |
| `router_z_loss` | Loss that encourages router logits to be small |
| `fraction_tokens_left_behind` | Fraction of tokens not routed to any expert |
| `expert_usage` | Distribution of tokens across experts |
| `router_confidence` | Average confidence level of the router |

These metrics are extracted from the model's intermediates and used to compute auxiliary losses that are added to the standard cross-entropy loss:

```
total_loss = cross_ent_loss + aux_loss * aux_loss_factor + router_z_loss * router_z_loss_factor
```

Sources:
- [t5x/contrib/moe/models.py:257-314](t5x/contrib/moe/models.py:257-314)
- [t5x/contrib/moe/models.py:316-349](t5x/contrib/moe/models.py:316-349)
- [t5x/contrib/moe/models.py:352-378](t5x/contrib/moe/models.py:352-378)
- [t5x/contrib/moe/models.py:380-426](t5x/contrib/moe/models.py:380-426)

## Expert Partitioning System

A key feature of MoE models is expert parallelism. T5X implements this through the specialized `MoePjitPartitioner` class, which extends the standard partitioning system to distribute experts across devices.

```mermaid
flowchart TD
    subgraph "Mesh Structure"
        direction TB
        Mesh["JAX Device Mesh"]
        DataAxis["'data' axis"]
        ExpertAxis["'expert' axis"]
        ModelAxis["'model' axis"]
        
        Mesh --> DataAxis
        Mesh --> ExpertAxis
        Mesh --> ModelAxis
    end

    subgraph "Partitioning Strategy"
        MoePjitPartitioner["MoePjitPartitioner"]
        LogicalAxisRules["standard_logical_axis_rules()"]
        Mapping["Logical → Physical Mapping"]
        
        MoePjitPartitioner --> LogicalAxisRules
        LogicalAxisRules --> Mapping
    end

    subgraph "Parameter Types"
        DenseParams["Dense Parameters"]
        ExpertParams["Expert Parameters"]
        
        DenseParams -- "Sharded on 'model' axis" --> ModelAxis
        ExpertParams -- "Sharded on 'expert' axis" --> ExpertAxis
    end

    subgraph "Data Sharding"
        BatchData["Batch Data"]
        
        BatchData -- "Sharded on ('expert', 'data')" --> Mesh
    end
```

Sources:
- [t5x/contrib/moe/partitioning.py:121-363](t5x/contrib/moe/partitioning.py:121-363)
- [t5x/contrib/moe/partitioning.py:365-424](t5x/contrib/moe/partitioning.py:365-424)

### MoE Device Mesh

MoE models use a 3D JAX device mesh with three axes:
1. `'data'`: For data parallelism
2. `'expert'`: For expert parallelism
3. `'model'`: For model parallelism

This is an extension of the standard T5X 2D mesh (`'data'`, `'model'`), with the additional `'expert'` axis.

```python
# Example: Creating an MoE mesh
mesh = default_moe_mesh(
    num_expert_partitions=8,   # Number of devices for expert parallelism
    num_partitions=2,          # Number of devices for model parallelism
)
```

Sources:
- [t5x/contrib/moe/partitioning.py:43-68](t5x/contrib/moe/partitioning.py:43-68)
- [t5x/contrib/moe/partitioning.py:59-117](t5x/contrib/moe/partitioning.py:59-117)

### MoePjitPartitioner

The `MoePjitPartitioner` class extends the base `PjitPartitioner` with MoE-specific functionality:

1. Uses a 3D mesh with ('data', 'expert', 'model') axes
2. Partitions MoE parameters along the 'expert' axis
3. Partitions data along both 'data' AND 'expert' axes
4. Handles special cases for Adafactor optimizer state

Key methods include:
- `get_data_layout()`: Overrides the default data layout to use 'data' and 'expert' axes
- `get_logical_axes()`: Adds 'expert' axis to MoE optimizer state
- `partition()`: Overrides partition specs to use 'data' and 'expert' axes for data parallelism

Sources:
- [t5x/contrib/moe/partitioning.py:121-363](t5x/contrib/moe/partitioning.py:121-363)

### Logical Axis Rules

Logical axis rules map model dimensions (like 'batch', 'vocab', etc.) to mesh axes. The MoE implementation adds specific rules for MoE dimensions:

```python
moe_rules = [
    ('expert', 'expert'),            # Shard experts along the expert axis
    ('expert_mlp', 'model'),         # Expert MLPs partitioned along model axis
    ('expert_replicas', 'data'),     # Experts replicated along "pure" data axis
    ('unmodeled', None),             # Replicated weights
]
```

A key difference from standard partitioning is that the 'batch' dimension is sharded across both 'expert' and 'data' axes for more efficient parallelism.

Sources:
- [t5x/contrib/moe/partitioning.py:365-424](t5x/contrib/moe/partitioning.py:365-424)

## MoE Checkpointing

The MoE implementation includes specialized checkpointing functionality, particularly for converting dense models to sparse MoE models (sparse upcycling).

### UpcycleCheckpointer

The `UpcycleCheckpointer` class extends the base `Checkpointer` to support sparse upcycling, which allows loading a dense checkpoint into a sparse MoE model:

```mermaid
flowchart TD
    DenseCheckpoint["Dense Model Checkpoint"]
    SparseModel["Sparse MoE Model"]
    UpcycleCheckpointer["UpcycleCheckpointer"]
    
    DenseCheckpoint --> UpcycleCheckpointer
    UpcycleCheckpointer --> SparseModel
    
    subgraph "Parameter Transformation"
        BroadcastWeights["Broadcast Dense Weights\nto All Experts"]
        AssignmentMap["Parameter Assignment Map"]
        MappedParams["Mapped Parameters"]
        
        AssignmentMap --> MappedParams
        BroadcastWeights --> MappedParams
    end
    
    UpcycleCheckpointer --> BroadcastWeights
```

Key functionality:
1. Reads dense model MLP weights from a checkpoint
2. Broadcasts these weights to initialize multiple experts
3. Creates a sparse MoE model with the same behavior as the original dense model
4. Handles parameter dimension differences between dense and sparse models

This allows efficient initialization of MoE models from pre-trained dense models.

Sources:
- [t5x/contrib/moe/checkpoints.py:38-167](t5x/contrib/moe/checkpoints.py:38-167)
- [t5x/contrib/moe/checkpoints.py:169-320](t5x/contrib/moe/checkpoints.py:169-320)
- [t5x/contrib/moe/configs/runs/sparse_upcycle.gin](t5x/contrib/moe/configs/runs/sparse_upcycle.gin)

### Dense-to-Sparse Conversion

The dense-to-sparse conversion involves:

1. Reading a dense model parameter (e.g., an MLP kernel)
2. Broadcasting it to create N copies (where N is the number of experts)
3. Properly partitioning the experts across devices

Example configuration for sparse upcycling:

```python
# Assignment map for dense-to-sparse conversion
assignment_map = (
    (r'(.*)mlp\/expert(.*)', r'\1mlp\2'),  # Replace dense MLPs with sparse variants
    (r'.*\/router\/.*', None),            # Initialize router weights from scratch
    (r'state\/param_states.*', None),     # Initialize optimizer states from scratch
)
```

Sources:
- [t5x/contrib/moe/checkpoints.py:169-320](t5x/contrib/moe/checkpoints.py:169-320)
- [t5x/contrib/moe/configs/runs/sparse_upcycle.gin](t5x/contrib/moe/configs/runs/sparse_upcycle.gin)

## MoE Training

MoE models require special training considerations, primarily to handle the scaling of expert parameter gradients.

### MoeTrainer

The `MoeTrainer` class extends the base `Trainer` class with MoE-specific functionality:

```mermaid
flowchart TD
    subgraph "MoeTrainer"
        TrainStep["_partitioned_train_step()"]
        GradientScaling["scale_sharded_grads()"]
    end
    
    subgraph "Gradient Computation"
        AccumulateGrads["accumulate_grads_microbatched()"]
        ScaleExperts["Scale Expert Gradients\nby num_expert_partitions"]
        ApplyGrads["apply_grads()"]
    end
    
    TrainStep --> AccumulateGrads
    AccumulateGrads --> GradientScaling
    GradientScaling --> ScaleExperts
    ScaleExperts --> ApplyGrads
```

Key functionality:
1. Scales expert parameter gradients by the number of expert partitions
2. This accounts for pjit's implicit averaging over partitioned parameter gradients
3. Uses a `sharded_match_fn` to identify which parameters are expert parameters

Sources:
- [t5x/contrib/moe/trainer.py:39-149](t5x/contrib/moe/trainer.py:39-149)
- [t5x/contrib/moe/training_utils.py:49-73](t5x/contrib/moe/training_utils.py:49-73)

### Gradient Scaling

Expert gradients need special handling because they are partitioned across devices. When using pjit, gradients from partitioned parameters are implicitly averaged, which can lead to incorrect scaling for expert parameters.

The solution is to scale expert gradients by the number of expert partitions:

```python
def scale_sharded_grads(
    grads: Gradients,
    sharded_match_fn: Callable[[str], bool],  # Function to identify expert params
    scale_factor: float,                      # Usually num_expert_partitions
) -> Gradients:
    """Scales sharded gradients by scale_factor."""
    # Implementation details...
```

The default `sharded_match_fn` matches parameter names containing "expert":
```python
sharded_match_fn = training_utils.match_fn(r'.*expert.*')
```

Sources:
- [t5x/contrib/moe/training_utils.py:49-73](t5x/contrib/moe/training_utils.py:49-73)
- [t5x/contrib/moe/training_utils.py:33-46](t5x/contrib/moe/training_utils.py:33-46)

## Integration with Adafactor Optimizer

The T5X MoE implementation includes special handling for the Adafactor optimizer, which is commonly used for training large language models.

### Logical Factor Rules

Adafactor uses factored representations for parameter gradients. The MoE implementation extends these with MoE-specific rules:

```python
# MoE-specific logical factor rules for Adafactor
rules.update({
    'expert': FactorDim.BATCH,
    'expert_mlp': FactorDim.COLUMN,
    'unmodeled': FactorDim.NONE,
    'mlp_embed': FactorDim.ROW,  # Same factoring as 'embed'
})
```

Sources:
- [t5x/contrib/moe/adafactor_utils.py](t5x/contrib/moe/adafactor_utils.py)

### Optimizer State Handling

For Adafactor, the MoE partitioner needs to correctly handle factored kernel terms (`v_col` and `v_row`) for expert parameters:

```python
# Infer state filter function for Adafactor
if opt_def.hyper_params.factored:
    # Factored kernel terms need expert sharding
    return training_utils.match_fn(r'.*expert.*/kernel/v_.*')
else:
    # Non-factored kernel terms inherit correct specs
    return None
```

Sources:
- [t5x/contrib/moe/partitioning.py:506-581](t5x/contrib/moe/partitioning.py:506-581)

## Conclusion

The T5X Mixture of Experts implementation provides a comprehensive framework for training and using MoE models. Key components include:

1. MoE model classes that handle specialized losses and metrics
2. Partitioning system for efficient expert parallelism
3. Checkpointing with support for sparse upcycling
4. Training utilities for correct gradient scaling
5. Integration with the Adafactor optimizer

This implementation enables efficient training and deployment of MoE models, which can achieve better parameter efficiency and performance compared to dense models of similar computational cost.

---

# Page: CALM Early Exit

# CALM Early Exit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [t5x/contrib/calm/__init__.py](t5x/contrib/calm/__init__.py)
- [t5x/contrib/calm/decoding.py](t5x/contrib/calm/decoding.py)
- [t5x/contrib/calm/models.py](t5x/contrib/calm/models.py)
- [t5x/contrib/moe/__init__.py](t5x/contrib/moe/__init__.py)
- [t5x/contrib/moe/models.py](t5x/contrib/moe/models.py)
- [t5x/contrib/moe/models_test.py](t5x/contrib/moe/models_test.py)

</details>



This page documents the Confidence-based Adaptive Language Model (CALM) Early Exit mechanism in T5X. CALM enables transformer models to exit early from decoding layers during inference when they have sufficient confidence in their predictions, significantly reducing computational costs while maintaining output quality.

For general information about the T5X models, see [Overview](#1). For details about other extensions like Mixture of Experts (MoE), see [Mixture of Experts](#7.1).

## Introduction

CALM is an inference optimization technique that allows language models to dynamically determine how many decoder layers to use for each token during generation. When a model is confident enough about its prediction at an intermediate layer, it can "exit early" without computing the remaining layers, resulting in faster inference.

The core principle is simple:
1. Process a token through initial decoder layers
2. Check if the model's confidence exceeds a threshold
3. If yes, return the prediction without processing remaining layers
4. If no, continue processing through more layers

This creates an adaptive computation pattern where "easy" tokens use fewer layers while "difficult" tokens use more layers.

Sources: [t5x/contrib/calm/models.py:15-165](t5x/contrib/calm/models.py:15-165)

## Architecture Overview

```mermaid
flowchart TD
    subgraph "CALM Architecture"
        BaseModel["Base T5X Model"]
        CALMModel["CALM EncoderDecoderModel"]
        ConfidenceMethods["Confidence Calculation\n- softmax_diff\n- softmax_max\n- state\n- meta"]
        EarlyExitMech["Early Exit Mechanism"]
        MetaClassifier["Optional Meta Classifier"]
        Decoding["CALM-aware Decoding"]
        
        BaseModel --> CALMModel
        CALMModel --> ConfidenceMethods
        ConfidenceMethods --> EarlyExitMech
        MetaClassifier -- "Optional" --> ConfidenceMethods
        EarlyExitMech --> Decoding
    end
```

The CALM implementation extends the standard T5X models by adding early exit capabilities. It primarily focuses on modifying the decoder component to make inference decisions based on confidence scores.

Sources: [t5x/contrib/calm/models.py:115-175](t5x/contrib/calm/models.py:115-175), [t5x/contrib/calm/__init__.py:15-20](t5x/contrib/calm/__init__.py:15-20)

## Core Components

### CALM EncoderDecoderModel

The main model class that implements early exit functionality. It extends the base `EncoderDecoderModel` from T5X with additional parameters and methods for early exit inference.

Key configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `apply_early_inference` | Whether to use early exit during inference |
| `conf_threshold` | Confidence threshold for exiting early |
| `decoder_layers` | Total number of decoder layers |
| `min_exit` | Minimum layer that must be processed before exit |
| `first_exit` | First layer where exit is possible |
| `exit_interval` | Interval between layers where exit checks occur |
| `conf_method` | Method to compute confidence scores |
| `position_adjusted_threshold` | Whether to adjust threshold based on position |

Sources: [t5x/contrib/calm/models.py:115-175](t5x/contrib/calm/models.py:115-175)

### Confidence Calculation Methods

```mermaid
flowchart LR
    Input["Input: Token Representation"] --> Confidence["Confidence\nCalculation"]
    Confidence --> SoftmaxDiff["softmax_diff:\nTop1 - Top2 Probability"]
    Confidence --> SoftmaxMax["softmax_max:\nMaximum Softmax Value"]
    Confidence --> State["state:\nCosine Similarity\nBetween States"]
    Confidence --> Meta["meta:\nClassifier Score"]
    
    SoftmaxDiff & SoftmaxMax & State & Meta --> Threshold["Compare to\nThreshold"]
    Threshold --> Decision["Exit Decision:\nContinue or Exit"]
```

CALM supports several methods to calculate confidence scores:

1. `softmax_diff`: Difference between top two softmax scores
2. `softmax_diff_approx`: Faster approximation using JAX's `approx_max_k`
3. `softmax_max`: Maximum softmax probability value
4. `state`: Cosine similarity between consecutive hidden states
5. `meta`: Scores from a trained early-exit classifier

The implementation can be found in the `get_pred_confidence()` method.

Sources: [t5x/contrib/calm/models.py:177-235](t5x/contrib/calm/models.py:177-235)

### Early Exit Mechanism

The core early exit functionality is implemented in `_compute_logits_from_slice_early_exit()`. This method:

1. Processes token representations through initial layers up to the first exit point
2. Calculates confidence using the configured method
3. Checks if confidence exceeds the threshold
4. If yes, returns prediction; if no, continues processing through additional layers
5. Repeats confidence checks at configured intervals
6. Records exit layer and confidence scores for each token

```mermaid
sequenceDiagram
    participant Input as "Token Input"
    participant FirstLayer as "Process First Layers"
    participant CheckConf as "Check Confidence"
    participant Decision as "Exit Decision"
    participant NextLayers as "Process More Layers"
    participant Output as "Final Output"
    
    Input->>FirstLayer: Process through initial layers
    FirstLayer->>CheckConf: Calculate confidence score
    CheckConf->>Decision: Compare to threshold
    
    alt Confidence > Threshold
        Decision->>Output: Exit early with current prediction
    else Confidence <= Threshold
        Decision->>NextLayers: Continue to next interval
        NextLayers->>CheckConf: Recalculate confidence
    end
    
    Note over Output: Return logits, updated cache, confidence, and exit layer
```

Sources: [t5x/contrib/calm/models.py:539-856](t5x/contrib/calm/models.py:539-856)

### CALM-Aware Decoding

CALM provides a specialized temperature sampling implementation in `decoding.py` that works with the early exit mechanism. Key differences from standard decoding:

1. Additional tracking of confidence scores and exit layers
2. Extended output tuple including early exit statistics
3. Support for passing early exit information back to the caller

The `SamplingLoopState` dataclass is extended with additional fields:
- `confidences`: Confidence scores for each token
- `exits`: Number of layers used for each token

Sources: [t5x/contrib/calm/decoding.py:15-69](t5x/contrib/calm/decoding.py:15-69), [t5x/contrib/calm/decoding.py:70-387](t5x/contrib/calm/decoding.py:70-387)

## Meta-Classifier Training

CALM optionally supports training a meta-classifier that can explicitly learn when to exit early. This is controlled by the `train_meta_cls` parameter.

Two loss functions are provided:
1. `loss_fn_meta_cls`: Standard cross-entropy loss for meta-classifier training
2. `loss_fn_meta_cls_geom_like`: Geometric-like loss based on a sequence of decisions, following the approach in https://arxiv.org/pdf/1910.10073.pdf

The meta-classifier is trained to predict whether the current layer's prediction would match the final layer's prediction, enabling more informed early exit decisions.

Sources: [t5x/contrib/calm/models.py:237-444](t5x/contrib/calm/models.py:237-444)

## Usage Flow

```mermaid
flowchart TD
    InitModel["Initialize CALM Model\nwith configuration"]
    SetParams["Set early exit parameters\n- conf_threshold\n- min_exit\n- first_exit\n- exit_interval"]
    Inference["Run predict_batch_with_aux"]
    EarlySample["Early exit temperature_sample"]
    Results["Process results\nwith exit statistics"]
    
    InitModel --> SetParams
    SetParams --> Inference
    Inference --> EarlySample
    EarlySample --> Results
    
    style InitModel fill:none
    style SetParams fill:none  
    style Inference fill:none
    style EarlySample fill:none
    style Results fill:none
```

Using CALM involves:

1. Initializing a CALM EncoderDecoderModel with appropriate early exit configuration
2. Setting confidence threshold and other parameters
3. Using the model for inference with `predict_batch_with_aux()`
4. Examining output tuple which includes:
   - Generated sequences
   - Log probabilities
   - Exit layer information (which layers were used for each token)
   - Confidence scores (what confidence was measured at exit)

Sources: [t5x/contrib/calm/models.py:858-917](t5x/contrib/calm/models.py:858-917)

## Comparison to Mixture of Experts

While both CALM and Mixture of Experts (MoE) are extensions to the base T5X models, they serve different purposes:

| Feature | CALM | MoE |
|---------|------|-----|
| Primary focus | Inference efficiency | Model capacity and training efficiency |
| Mechanism | Early exit from layers | Routing to specialized experts |
| When saves computation | Inference time | Both training and inference |
| Integration with base models | Extends EncoderDecoderModel | Extends EncoderDecoderModel and DecoderOnlyModel |
| Additional metrics | Exit layers, confidence scores | Expert usage, router confidence |

Sources: [t5x/contrib/calm/models.py:115-175](t5x/contrib/calm/models.py:115-175), [t5x/contrib/moe/models.py:49-114](t5x/contrib/moe/models.py:49-114)

## Implementation Details

### Oracle Modes for Experimentation

CALM provides several oracle modes for experimentation:

1. `oracle_tok_consistency`: Exit when prediction matches the final layer's prediction
2. `oracle_cache`: Run all layers but use early exit prediction
3. `oracle_tok_noisy_cache`: Use top layer logits but early layer hidden states

These are primarily for research and benchmarking, not for production use.

Sources: [t5x/contrib/calm/models.py:147-160](t5x/contrib/calm/models.py:147-160), [t5x/contrib/calm/models.py:779-852](t5x/contrib/calm/models.py:779-852)

### Position-Based Threshold Adjustment

The `position_adjusted_threshold` option enables decreasing confidence thresholds for tokens later in the sequence, based on the assumption that later tokens often require less computation:

```
adjusted_threshold = conf_threshold * jnp.exp(-position_temp * position / max_decode_length) / 10 + 9 * conf_threshold / 10
```

This creates a gradual decay of the threshold as position increases.

Sources: [t5x/contrib/calm/models.py:148-148](t5x/contrib/calm/models.py:148-148), [t5x/contrib/calm/models.py:763-776](t5x/contrib/calm/models.py:763-776)

## Conclusion

CALM Early Exit provides a flexible, configurable mechanism for reducing inference computation costs in transformer models. By dynamically determining how many decoder layers to use for each token based on confidence, it can significantly speed up inference while maintaining output quality. The implementation supports various confidence calculation methods and includes options for meta-classifier training to further optimize early exit decisions.

---

# Page: Usage Guides

# Usage Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models.md](docs/models.md)
- [docs/usage/decoding.md](docs/usage/decoding.md)
- [docs/usage/eval.md](docs/usage/eval.md)
- [docs/usage/finetune.md](docs/usage/finetune.md)
- [docs/usage/gin.md](docs/usage/gin.md)
- [docs/usage/infer-files.md](docs/usage/infer-files.md)
- [docs/usage/infer-seqio.md](docs/usage/infer-seqio.md)
- [docs/usage/metrics.md](docs/usage/metrics.md)
- [docs/usage/partitioning.md](docs/usage/partitioning.md)
- [docs/usage/pretrain.md](docs/usage/pretrain.md)
- [t5x/configs/runs/eval.gin](t5x/configs/runs/eval.gin)
- [t5x/configs/runs/finetune.gin](t5x/configs/runs/finetune.gin)
- [t5x/configs/runs/infer.gin](t5x/configs/runs/infer.gin)
- [t5x/configs/runs/infer_from_tfexample_file.gin](t5x/configs/runs/infer_from_tfexample_file.gin)
- [t5x/configs/runs/pretrain.gin](t5x/configs/runs/pretrain.gin)

</details>



This document provides practical guides for using T5X, a framework for training, fine-tuning, evaluating, and running inference with T5 models. These guides are intended for users already familiar with basic T5X concepts who need instructions for common workflows. For a high-level overview of the repository architecture, see [Core Components](#2).

## T5X Workflow Overview

```mermaid
flowchart TD
    subgraph InputData["Input Data"]
        Tasks["SeqIO Tasks/Mixtures"]
        TFExamples["TF Example Files"]
    end

    subgraph Configuration["Configuration"]
        GinConfig["Gin Configuration"]
        ModelParams["Model Parameters"]
        DecodingParams["Decoding Parameters"]
    end

    subgraph Execution["Execution Workflows"]
        Train["Training\ntrain.py"]
        Finetune["Fine-tuning\nfinetune.gin"]
        Evaluate["Evaluation\neval.py"]
        Infer["Inference\ninfer.py"]
    end

    subgraph Output["Output"]
        Checkpoints["Model Checkpoints"]
        Metrics["Evaluation Metrics"]
        Predictions["Prediction Results"]
    end

    Tasks --> Train
    Tasks --> Finetune
    Tasks --> Evaluate
    Tasks --> Infer
    TFExamples --> Infer
    
    GinConfig --> Train
    GinConfig --> Finetune
    GinConfig --> Evaluate
    GinConfig --> Infer
    
    ModelParams --> Train
    ModelParams --> Finetune
    ModelParams --> Evaluate
    ModelParams --> Infer
    
    DecodingParams --> Infer
    DecodingParams --> Evaluate
    
    Train --> Checkpoints
    Finetune --> Checkpoints
    Evaluate --> Metrics
    Infer --> Predictions
```

Sources: [docs/usage/finetune.md](), [docs/usage/pretrain.md](), [docs/usage/eval.md](), [docs/usage/infer-seqio.md](), [docs/usage/infer-files.md]()

## 1. Training and Fine-tuning

### 1.1 Training a Model from Scratch

Training a model from scratch involves:

1. Choose a model architecture
2. Select a SeqIO Task/Mixture 
3. Configure training parameters
4. Launch training

Basic pretraining configuration example:

```gin
include 't5x/examples/t5/t5_1_1/small.gin'
include 't5x/configs/runs/pretrain.gin'

# Register necessary SeqIO Tasks/Mixtures
import t5.data.mixtures

MIXTURE_OR_TASK_NAME = "c4_v220_span_corruption"
TASK_FEATURE_LENGTHS = {"inputs": 512, "targets": 114}
TRAIN_STEPS = 1000000
DROPOUT_RATE = 0.0
BATCH_SIZE = 256
```

To launch the training:

```bash
MODEL_DIR="/tmp/pretrain-model/"
python -m t5x.train_unfragmented \
  --gin_file=path/to/config.gin \
  --gin.MODEL_DIR=\"${MODEL_DIR}\" \
  --alsologtostderr
```

Key pretraining parameters in [t5x/configs/runs/pretrain.gin]():
- `MIXTURE_OR_TASK_NAME`: Dataset and training objective
- `TASK_FEATURE_LENGTHS`: Maximum sequence lengths
- `TRAIN_STEPS`: Total training steps
- `BATCH_SIZE`: Training batch size
- `MODEL_DIR`: Directory for checkpoints and logs

Sources: [docs/usage/pretrain.md](), [t5x/configs/runs/pretrain.gin]()

### 1.2 Fine-tuning a Model

Fine-tuning adapts a pretrained model to a downstream task:

1. Choose a pretrained model and checkpoint
2. Select a SeqIO Task/Mixture for fine-tuning
3. Configure fine-tuning parameters
4. Launch fine-tuning

Example fine-tuning configuration:

```gin
include 't5x/configs/runs/finetune.gin'
include 't5x/examples/t5/t5_1_1/small.gin'

# Register necessary SeqIO Tasks/Mixtures
import t5.data.tasks

MIXTURE_OR_TASK_NAME = "wmt_t2t_ende_v003"
TASK_FEATURE_LENGTHS = {"inputs": 256, "targets": 256}
TRAIN_STEPS = 1020000  # 1M pre-trained steps + 20k fine-tuning steps
DROPOUT_RATE = 0.0
INITIAL_CHECKPOINT_PATH = "gs://t5-data/pretrained_models/t5x/t5_1_1_small/checkpoint_1000000"
LOSS_NORMALIZING_FACTOR = 233472
```

To launch fine-tuning:

```bash
MODEL_DIR="/tmp/finetune-model/"
python -m t5x.train_unfragmented \
  --gin_file=path/to/config.gin \
  --gin.MODEL_DIR=\"${MODEL_DIR}\" \
  --alsologtostderr
```

Key fine-tuning parameters defined in [t5x/configs/runs/finetune.gin]():
- `INITIAL_CHECKPOINT_PATH`: Path to pretrained checkpoint
- `TRAIN_STEPS`: Total steps including pretrained steps
- `LOSS_NORMALIZING_FACTOR`: Required when fine-tuning Mesh TensorFlow checkpoints
- `TASK_FEATURE_LENGTHS`: Input and target sequence lengths

Sources: [docs/usage/finetune.md](), [t5x/configs/runs/finetune.gin]()

### T5X Training Pipeline

```mermaid
flowchart TD
    subgraph Inputs["Inputs"]
        GinConfig["Gin Configuration Files"]
        SeqIOTasks["SeqIO Tasks/Mixtures"]
    end
    
    subgraph CoreComponents["Core Training Components"]
        DatasetConfig["utils.DatasetConfig\nData Pipeline Configuration"]
        Trainer["trainer.Trainer\nTraining Loop Manager"]
        Model["models.BaseModel\nModel Implementation"]
        Partitioner["partitioning.PjitPartitioner\nDevice Partitioning"]
        Checkpointer["utils.CheckpointConfig\nCheckpoint Management"]
    end
    
    subgraph Outputs["Outputs"]
        Checkpoints["Model Checkpoints"]
        Metrics["TensorBoard Metrics"]
    end
    
    GinConfig --> DatasetConfig
    GinConfig --> Trainer
    GinConfig --> Model
    GinConfig --> Partitioner
    GinConfig --> Checkpointer
    
    SeqIOTasks --> DatasetConfig
    
    DatasetConfig --> Trainer
    Model --> Trainer
    Partitioner --> Trainer
    Checkpointer --> Trainer
    
    Trainer --> Checkpoints
    Trainer --> Metrics
```

Sources: [docs/usage/finetune.md](), [docs/usage/pretrain.md](), [t5x/configs/runs/pretrain.gin](), [t5x/configs/runs/finetune.gin]()

## 2. Evaluation

Evaluation measures model performance on specific tasks:

1. Choose a model and checkpoint
2. Select a task for evaluation
3. Configure evaluation parameters
4. Launch evaluation

Example evaluation configuration:

```gin
include 't5x/configs/runs/eval.gin'
include 't5x/examples/t5/t5_1_1/small.gin'

# Register necessary SeqIO Tasks/Mixtures
import google_research.t5_closed_book_qa.t5_cbqa.tasks

CHECKPOINT_PATH = 'gs://t5-data/pretrained_models/t5x/flan_t5_small/checkpoint_1198000'
MIXTURE_OR_TASK_NAME = 'natural_questions_open'
```

To launch evaluation:

```bash
EVAL_OUTPUT_DIR="/tmp/model-eval/"
python -m t5x.eval_unfragmented \
  --gin_file=path/to/config.gin \
  --gin.EVAL_OUTPUT_DIR=\"${EVAL_OUTPUT_DIR}\" \
  --alsologtostderr
```

After evaluation completes, parse metrics into CSV:

```bash
python -m t5.scripts.parse_tb \
  --summary_dir="${EVAL_OUTPUT_DIR}/inference_eval" \
  --seqio_summaries \
  --out_file="${EVAL_OUTPUT_DIR}/results.csv" \
  --alsologtostderr
```

Key evaluation parameters defined in [t5x/configs/runs/eval.gin]():
- `CHECKPOINT_PATH`: Path to model checkpoint
- `MIXTURE_OR_TASK_NAME`: Task/mixture to evaluate on
- `EVAL_OUTPUT_DIR`: Directory for evaluation results

Understanding different metrics types:
- `accuracy` and `cross_ent_loss`: Token-level teacher-forced metrics on validation data
- Metrics under the `eval` section: Task-specific metrics from inference (often what you'd report)

Sources: [docs/usage/eval.md](), [t5x/configs/runs/eval.gin]()

## 3. Inference

T5X supports two main inference modes: using SeqIO Tasks/Mixtures or using TF Example files directly.

### 3.1 Inference with SeqIO Tasks

Example configuration:

```gin
include 't5x/configs/runs/infer.gin'
include 't5x/examples/t5/t5_1_1/small.gin'

CHECKPOINT_PATH = 'gs://t5-data/pretrained_models/t5x/flan_t5_small/checkpoint_1198000'
MIXTURE_OR_TASK_NAME = 'natural_questions_open'
MIXTURE_OR_TASK_MODULE = 'google_research.t5_closed_book_qa.t5_cbqa.tasks'
TASK_FEATURE_LENGTHS = {'inputs': 38, 'targets': 18}
```

Sources: [docs/usage/infer-seqio.md](), [t5x/configs/runs/infer.gin]()

### 3.2 Inference with TF Example Files

Example configuration:

```gin
include 't5x/configs/runs/infer_from_tfexample_file.gin'
include 't5x/examples/t5/t5_1_1/small.gin'

CHECKPOINT_PATH = 'gs://t5-data/pretrained_models/t5x/flan_t5_small/checkpoint_1198000'
TF_EXAMPLE_FILE_PATHS = ['/path/to/tfrecord/files/*.tfrecord']
TF_EXAMPLE_FILE_TYPE = 'tfrecord'  # Supports 'tfrecord', 'recordio', and 'sstable'
FEATURE_LENGTHS = {'inputs': 38, 'targets': 18}
create_task_from_tfexample_file.inputs_key = 'question'  # Map TF Example field to model input
```

To launch inference (for either method):

```bash
INFER_OUTPUT_DIR="/tmp/model-infer/"
python -m t5x.infer_unfragmented \
  --gin_file=path/to/config.gin \
  --gin.INFER_OUTPUT_DIR=\"${INFER_OUTPUT_DIR}\" \
  --alsologtostderr
```

Results are written as JSON files to the output directory.

Sources: [docs/usage/infer-files.md](), [t5x/configs/runs/infer_from_tfexample_file.gin]()

### Inference Pipeline

```mermaid
flowchart TD
    subgraph InputSource["Input Source"]
        SeqIO["SeqIO Tasks/Mixtures\nutils.DatasetConfig"]
        TFExamples["TF Example Files\ncreate_task_from_tfexample_file"]
    end
    
    subgraph ModelComponents["Model Components"]
        ModelConfig["Model Definition\nmodels.BaseModel"]
        Checkpoint["Checkpoint\nutils.RestoreCheckpointConfig"]
        DecodingStrategy["Decoding Strategy\ndecoding.py"]
    end
    
    subgraph InferencePipeline["Inference Pipeline"]
        InferScript["infer.py\nMain Inference Function"]
        Partitioner["partitioning.PjitPartitioner\nDevice Management"]
    end
    
    subgraph Output["Output"]
        JSONOutput["JSON Output Files"]
    end
    
    SeqIO --> InferScript
    TFExamples --> InferScript
    
    ModelConfig --> InferScript
    Checkpoint --> InferScript
    DecodingStrategy --> InferScript
    Partitioner --> InferScript
    
    InferScript --> JSONOutput
```

Sources: [docs/usage/infer-seqio.md](), [docs/usage/infer-files.md](), [t5x/configs/runs/infer.gin](), [t5x/configs/runs/infer_from_tfexample_file.gin]()

## 4. Decoding Strategies

T5X provides several decoding strategies to control sequence generation:

### 4.1 Beam Search

Configure beam search in Gin:

```gin
models.EncoderDecoderModel.predict_batch_with_aux.num_decodes = 4  # beam size
models.EncoderDecoderModel.decode_fn = @decoding.beam_search
decoding.beam_search.alpha = 0.6  # length penalty
```

### 4.2 Temperature Sampling

Configure temperature sampling in Gin:

```gin
models.EncoderDecoderModel.predict_batch_with_aux.num_decodes = 1
models.EncoderDecoderModel.decode_fn = @decoding.temperature_sample
decoding.temperature_sample:
  temperature = 0.5  # lower = more deterministic
  topk = 20  # limit sampling to top k tokens
  # topp = 0.9  # alternatively use nucleus sampling
```

Key parameters:
- `temperature`: Controls randomness (lower = more deterministic)
- `topk`: Limits sampling to top k tokens 
- `topp`: Nucleus sampling threshold (use either topk or topp, not both)
- `num_decodes`: Number of sequences to generate

Sources: [docs/usage/decoding.md]()

## 5. Model and Data Partitioning

T5X enables efficient distribution of large models across accelerator devices.

### Partitioning Architecture

```mermaid
flowchart TD
    subgraph Hardware["Hardware Configuration"]
        Devices["Accelerator Devices\nTPU/GPU"]
        Mesh["Device Mesh\njax.sharding.Mesh"]
    end
    
    subgraph PartitioningSystem["Partitioning System"]
        PjitPartitioner["partitioning.PjitPartitioner\nMain Partitioning Class"]
        LogicalRules["Logical Axis Rules\nMap model dimensions to hardware"]
        ModelParallelSubmesh["Model Parallel Submesh\nDevice subdivision"]
    end
    
    subgraph DistributionTypes["Distribution Types"]
        DataParallel["Data Parallelism\nSharded batches"]
        ModelParallel["Model Parallelism\nSharded parameters"]
        FullSharding["2D Sharding\nBoth data and model"]
    end
    
    Devices --> Mesh
    Mesh --> PjitPartitioner
    LogicalRules --> PjitPartitioner
    ModelParallelSubmesh --> PjitPartitioner
    
    PjitPartitioner --> DataParallel
    PjitPartitioner --> ModelParallel
    PjitPartitioner --> FullSharding
```

Sources: [docs/usage/partitioning.md]()

Partitioning is configured in two steps:

1. Specify logical axes names for parameter and activation arrays
2. Map logical names to physical accelerator axes

Example partitioning configuration:

```gin
partitioning.PjitPartitioner:
  num_partitions = 8  # or use model_parallel_submesh for more control
  logical_axis_rules = @partitioning.standard_logical_axis_rules()

partitioning.standard_logical_axis_rules:
  activation_partitioning_dims = 2  # 2D activation sharding
  parameter_partitioning_dims = 2  # 2D parameter sharding
```

Common partitioning strategies:
- **Data-only parallelism**: Replicate parameters, shard batch
- **Model parallelism**: Shard model parameters, replicate batch
- **Full 2D sharding**: Shard both model parameters and batch

Sources: [docs/usage/partitioning.md]()

## 6. Model Selection

T5X provides easy access to numerous pre-trained models through configuration files and checkpoints.

| Model Family | Description | Best Use Case |
|--------------|-------------|--------------|
| T5 1.1 | Improved T5 with GEGLU activation | English-language tasks |
| mT5 | Multilingual T5 | Multilingual tasks |
| ByT5 | Token-free, byte-level model | Spelling, pronunciation, morphology tasks |
| LongT5 | Specialized for long sequences | Tasks with long contexts |
| Flan-T5 | Instruction-tuned model | Few-shot learning, instruction following |

Each model is available in various sizes (Small, Base, Large, XL, XXL) with corresponding parameter counts.

To use a pre-trained model, include its configuration file and specify its checkpoint:

```gin
include 't5x/examples/t5/t5_1_1/small.gin'  # Model architecture definition
INITIAL_CHECKPOINT_PATH = "gs://t5-data/pretrained_models/t5x/t5_1_1_small/checkpoint_1000000"  # Checkpoint
```

Sources: [docs/models.md]()

## 7. Monitoring and Debugging

### 7.1 Understanding Metrics

T5X logs several metrics to TensorBoard:

- `accuracy` and `cross_ent_loss`: Token-level teacher-forced metrics (training perspective)
- Metrics under `eval` section: Task-specific metrics (usually what to report)

Dataset splits used for different metrics:
- `train`: The main training dataset
- `training_eval`: Runs teacher-forcing on validation split for tracking training signals
- `infer_eval`: Runs full inference (not teacher-forced) for proper metrics calculation

### 7.2 Launching TensorBoard

```bash
tensorboard --logdir=/path/to/model_dir
```

### 7.3 Parsing Metrics to CSV

```bash
python -m t5.scripts.parse_tb \
  --summary_dir="${OUTPUT_DIR}/inference_eval" \
  --seqio_summaries \
  --out_file="${OUTPUT_DIR}/results.csv" \
```

Sources: [docs/usage/finetune.md](), [docs/usage/eval.md]()

---

# Page: Training and Fine-tuning

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models.md](docs/models.md)
- [docs/usage/decoding.md](docs/usage/decoding.md)
- [docs/usage/eval.md](docs/usage/eval.md)
- [docs/usage/finetune.md](docs/usage/finetune.md)
- [docs/usage/gin.md](docs/usage/gin.md)
- [docs/usage/infer-files.md](docs/usage/infer-files.md)
- [docs/usage/infer-seqio.md](docs/usage/infer-seqio.md)
- [docs/usage/metrics.md](docs/usage/metrics.md)
- [docs/usage/partitioning.md](docs/usage/partitioning.md)
- [docs/usage/pretrain.md](docs/usage/pretrain.md)
- [t5x/configs/runs/eval.gin](t5x/configs/runs/eval.gin)
- [t5x/configs/runs/finetune.gin](t5x/configs/runs/finetune.gin)
- [t5x/configs/runs/infer.gin](t5x/configs/runs/infer.gin)
- [t5x/configs/runs/infer_from_tfexample_file.gin](t5x/configs/runs/infer_from_tfexample_file.gin)
- [t5x/configs/runs/pretrain.gin](t5x/configs/runs/pretrain.gin)

</details>



This document provides a comprehensive guide to training and fine-tuning models in the T5X framework. It covers the key components, workflow, configuration options, and practical steps needed to successfully train a model from scratch or fine-tune a pre-trained model on downstream tasks. For information about evaluation and inference, see [Evaluation and Inference](#8.2).

## Overview

T5X provides infrastructure for both training models from scratch (pretraining) and fine-tuning existing pretrained models on specific tasks. The framework leverages SeqIO for data processing and Gin for configuration, making it highly flexible and customizable.

The two main training workflows are:

1. **Pretraining**: Training a model from scratch, typically on a large corpus (e.g., C4 dataset).
2. **Fine-tuning**: Taking an existing pretrained model and continuing training on a specific task.

Both workflows share the same underlying infrastructure but differ in their initialization and typical configuration parameters.

```mermaid
flowchart TD
    subgraph "Training and Fine-tuning Process"
        direction TB
        A["Model Selection"] --> B["Dataset Configuration"]
        B --> C["Training Configuration"]
        C --> D["Training Execution"]
        D --> E["Checkpoint Management"]
        E --> F["Evaluation"]
        
        style A fill:white,stroke:black
        style B fill:white,stroke:black
        style C fill:white,stroke:black
        style D fill:white,stroke:black
        style E fill:white,stroke:black
        style F fill:white,stroke:black
    end
    
    subgraph "Pretraining Flow"
        direction TB
        A1["Initialize Model\nfrom Scratch"] --> D1
        D1["Training Loop\n(Many Steps)"] --> E1["Save Checkpoint"]
        
        style A1 fill:white,stroke:black
        style D1 fill:white,stroke:black
        style E1 fill:white,stroke:black
    end
    
    subgraph "Fine-tuning Flow"
        direction TB
        A2["Load Pretrained\nCheckpoint"] --> D2
        D2["Training Loop\n(Fewer Steps)"] --> E2["Save Checkpoint"]
        
        style A2 fill:white,stroke:black
        style D2 fill:white,stroke:black
        style E2 fill:white,stroke:black
    end
    
    A --> A1
    A --> A2
    D --> D1
    D --> D2
    E --> E1
    E --> E2
```

Sources: 
- [docs/usage/finetune.md:1-22](). Overview of fine-tuning in T5X.
- [docs/usage/pretrain.md:1-20](). Overview of pretraining in T5X.

## Training Workflow Components

The T5X training system consists of several key components that work together:

```mermaid
classDiagram
    class train_script {
        train()
    }
    
    class Trainer {
        train_step()
        eval_step()
        save_checkpoint()
    }
    
    class Model {
        loss_fn()
        get_initial_variables()
        score_batch()
        predict_batch_with_aux()
    }
    
    class DatasetConfig {
        mixture_or_task_name
        task_feature_lengths
        split
        batch_size
        shuffle
        seed
        use_cached
        pack
    }
    
    class PjitPartitioner {
        partition()
        logical_axis_rules
        num_partitions
        model_parallel_submesh
    }
    
    class CheckpointConfig {
        restore
        save
    }
    
    class SeqioEvaluator {
        evaluate()
    }
    
    train_script "1" --> "1" Trainer: instantiates
    train_script "1" --> "1" Model: configures
    train_script "1" --> "3" DatasetConfig: configures train/train_eval/infer_eval
    train_script "1" --> "1" PjitPartitioner: configures
    train_script "1" --> "1" CheckpointConfig: configures
    train_script "1" --> "1" SeqioEvaluator: configures
    
    Trainer "1" --> "1" Model: uses
    Trainer --> DatasetConfig: uses
    Trainer --> PjitPartitioner: uses
    Trainer --> CheckpointConfig: uses
    Trainer --> SeqioEvaluator: uses for evaluation
```

Sources:
- [t5x/configs/runs/pretrain.gin:46-63](). Training script components.
- [t5x/configs/runs/finetune.gin:72-89](). Fine-tuning script components.

## Step-by-Step Process

### Pretraining a Model

1. **Choose a model architecture**: Select a model architecture configuration (e.g., T5 1.1 Small).

2. **Choose a SeqIO Task/Mixture**: Select the dataset for pretraining (e.g., C4 with span corruption).

3. **Write a Gin configuration file**:
   - Include base model configuration (`t5_1_1/small.gin`)
   - Include pretraining run configuration (`runs/pretrain.gin`)
   - Set required parameters: `MIXTURE_OR_TASK_NAME`, `TASK_FEATURE_LENGTHS`, `TRAIN_STEPS`, `MODEL_DIR`

4. **Launch training job**:
   ```
   python -m t5x.train_unfragmented \
     --gin_file=t5x/examples/t5/t5_1_1/examples/small_c4_pretrain.gin \
     --gin.MODEL_DIR=\"${MODEL_DIR}\" \
     --alsologtostderr
   ```

5. **Monitor training and metrics** through TensorBoard and logs.

Sources:
- [docs/usage/pretrain.md:20-150](). Step-by-step process for pretraining.

### Fine-tuning a Model

1. **Choose a pre-trained model**: Select a pretrained model checkpoint and its Gin configuration.

2. **Choose a SeqIO Task/Mixture**: Select the fine-tuning dataset (e.g., GLUE, WMT).

3. **Write a Gin configuration file**:
   - Include model configuration (e.g., `t5_1_1/small.gin`)
   - Include fine-tuning run configuration (`runs/finetune.gin`)
   - Set required parameters: 
     - `INITIAL_CHECKPOINT_PATH`: Path to the pretrained checkpoint
     - `TRAIN_STEPS`: Total steps (pretrain steps + fine-tuning steps)
     - `MIXTURE_OR_TASK_NAME`: The SeqIO task to fine-tune on
     - `TASK_FEATURE_LENGTHS`: Maximum feature lengths
     - `MODEL_DIR`: Output directory
     - `LOSS_NORMALIZING_FACTOR`: (for models pretrained with MTF)

4. **Launch fine-tuning job**:
   ```
   python -m t5x.train_unfragmented \
     --gin_file=t5x/examples/t5/t5_1_1/examples/small_wmt_finetune.gin \
     --gin.MODEL_DIR=\"${MODEL_DIR}\" \
     --alsologtostderr
   ```

5. **Monitor training metrics** and evaluate the model.

Sources:
- [docs/usage/finetune.md:11-188](). Detailed fine-tuning process.
- [docs/usage/finetune.md:93-117](). Required parameters for fine-tuning.

## Configuration with Gin

T5X uses Gin for configuration, allowing for flexible parameterization of training runs without modifying code. Key configuration files include:

1. **Model configuration files**:
   - Define model architecture (e.g., `t5x/examples/t5/t5_1_1/small.gin`)
   - Located in `t5x/examples/t5/` for T5 models

2. **Run configuration files**:
   - `t5x/configs/runs/pretrain.gin`: Default configuration for pretraining
   - `t5x/configs/runs/finetune.gin`: Default configuration for fine-tuning

3. **Example of a fine-tuning Gin file**:
   ```gin
   include 't5x/configs/runs/finetune.gin'
   include 't5x/examples/t5/t5_1_1/small.gin'

   # Register necessary SeqIO Tasks/Mixtures
   import t5.data.tasks

   MIXTURE_OR_TASK_NAME = "wmt_t2t_ende_v003"
   TASK_FEATURE_LENGTHS = {"inputs": 256, "targets": 256}
   TRAIN_STEPS = 1_020_000  # 1000000 pretrained steps + 20000 fine-tuning steps
   DROPOUT_RATE = 0.0
   INITIAL_CHECKPOINT_PATH = "gs://t5-data/pretrained_models/t5x/t5_1_1_small/checkpoint_1000000"
   LOSS_NORMALIZING_FACTOR = 233472
   ```

4. **Example of a pretraining Gin file**:
   ```gin
   include 't5x/examples/t5/t5_1_1/small.gin'
   include 't5x/configs/runs/pretrain.gin'

   # Register necessary SeqIO Tasks/Mixtures
   import t5.data.mixtures

   MIXTURE_OR_TASK_NAME = "c4_v220_span_corruption"
   TASK_FEATURE_LENGTHS = {"inputs": 512, "targets": 114}
   TRAIN_STEPS = 10000
   DROPOUT_RATE = 0.0
   BATCH_SIZE = 256
   ```

Sources:
- [docs/usage/gin.md:15-90](). Overview of Gin in T5X.
- [docs/usage/finetune.md:120-156](). Example fine-tuning Gin configuration.
- [docs/usage/pretrain.md:115-134](). Example pretraining Gin configuration.

## Dataset Configuration

T5X leverages SeqIO for data processing, which provides a unified interface for working with different datasets.

### Dataset Configurations in Training

T5X uses three different dataset configurations for fine-tuning:

```mermaid
graph TD
    subgraph "Dataset Configurations"
        A["train_dataset_cfg"] --> B["Training Loop"]
        C["train_eval_dataset_cfg"] --> D["Teacher-Forced Evaluation"]
        E["infer_eval_dataset_cfg"] --> F["Inference-Based Evaluation"]
        
        style A fill:white,stroke:black
        style B fill:white,stroke:black
        style C fill:white,stroke:black
        style D fill:white,stroke:black
        style E fill:white,stroke:black
        style F fill:white,stroke:black
    end
    
    subgraph "Dataset Properties"
        G["mixture_or_task_name"]
        H["task_feature_lengths"]
        I["split"]
        J["batch_size"]
        K["shuffle"]
        L["seed"]
        M["use_cached"]
        N["pack"]
        
        style G fill:white,stroke:black
        style H fill:white,stroke:black
        style I fill:white,stroke:black
        style J fill:white,stroke:black
        style K fill:white,stroke:black
        style L fill:white,stroke:black
        style M fill:white,stroke:black
        style N fill:white,stroke:black
    end
    
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    A --> L
    A --> M
    A --> N
    
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
    C --> L
    C --> M
    C --> N
    
    E --> G
    E --> H
    E --> I
    E --> J
    E --> K
    E --> L
    E --> M
    E --> N
```

1. **train**: Used for the actual training.
   ```gin
   train/utils.DatasetConfig:
     mixture_or_task_name = %MIXTURE_OR_TASK_NAME
     task_feature_lengths = %TASK_FEATURE_LENGTHS
     split = 'train'
     batch_size = %BATCH_SIZE
     shuffle = True
     seed = None  # use a new seed each run/restart
     use_cached = %USE_CACHED_TASKS
     pack = True
   ```

2. **train_eval**: Used for teacher-forced evaluation on the validation set.
   ```gin
   train_eval/utils.DatasetConfig:
     mixture_or_task_name = %MIXTURE_OR_TASK_NAME
     task_feature_lengths = %TASK_FEATURE_LENGTHS
     split = 'validation'
     batch_size = %BATCH_SIZE
     shuffle = False
     seed = 42
     use_cached = %USE_CACHED_TASKS
     pack = True
   ```

3. **infer_eval**: Used for inference-based evaluation.
   ```gin
   infer_eval/utils.DatasetConfig:
     mixture_or_task_name = %MIXTURE_OR_TASK_NAME
     task_feature_lengths = None  # compute max
     split = 'validation'
     batch_size = %BATCH_SIZE
     shuffle = False
     seed = 42
     use_cached = %USE_CACHED_TASKS
     pack = False
   ```

### Common Dataset Parameters

- `mixture_or_task_name`: The SeqIO Task or Mixture to use
- `task_feature_lengths`: Maximum length for each feature
- `split`: Data split to use ('train', 'validation', 'test')
- `batch_size`: Number of examples per batch
- `shuffle`: Whether to shuffle examples
- `seed`: Random seed for shuffling
- `use_cached`: Whether to use cached preprocessed data
- `pack`: Whether to pack multiple examples into a single training example

Sources:
- [t5x/configs/runs/finetune.gin:103-134](). Dataset configurations for fine-tuning.
- [t5x/configs/runs/pretrain.gin:70-90](). Dataset configurations for pretraining.
- [docs/usage/finetune.md:233-258](). Explanation of dataset configurations.

## Model and Checkpoint Management

### Model Selection

T5X provides access to many pre-trained models that can be used for fine-tuning. These are organized in different families:

| Model Family | Description | Use Case |
|--------------|-------------|----------|
| T5 | Original T5 models | Research reproducibility |
| T5 1.1 | Improved T5 models with GEGLU activation | General English sequence-to-sequence tasks |
| mT5 | Multilingual T5 | Non-English tasks |
| ByT5 | Byte-level T5 | Tasks involving word-internal phenomena |
| LongT5 | T5 for long sequences | Long input sequence tasks |
| Flan-T5 | Instruction-tuned T5 | Few-shot learning and fine-tuning |

Each model is available in various sizes (Small, Base, Large, XL, XXL) and has corresponding Gin configuration files and checkpoints.

### Checkpoint Management

T5X uses a checkpointing system that saves and restores model weights, optimizer state, and training step information.

```gin
utils.CheckpointConfig:
  restore = @utils.RestoreCheckpointConfig()
  save = @utils.SaveCheckpointConfig()

# For fine-tuning
utils.RestoreCheckpointConfig:
  path = %INITIAL_CHECKPOINT_PATH
  mode = 'specific'
  dtype = 'float32'

# For pretraining
utils.RestoreCheckpointConfig:
  path = []  # initialize from scratch

utils.SaveCheckpointConfig:
  period = 5000  # save every 5000 steps
  dtype = 'float32'
  keep = None  # keep all checkpoints
  save_dataset = False  # don't checkpoint dataset state
```

Sources:
- [docs/models.md:1-100](). Overview of available models.
- [t5x/configs/runs/finetune.gin:136-147](). Checkpoint configuration for fine-tuning.
- [t5x/configs/runs/pretrain.gin:92-101](). Checkpoint configuration for pretraining.

## Distributed Training with Partitioning

T5X supports training large models across multiple accelerator devices (TPUs/GPUs) through partitioning. This allows you to:
- Train models too large to fit on a single device
- Use larger batch sizes
- Train faster through parallelism

### Partitioning Configuration

Partitioning in T5X is primarily done through the `PjitPartitioner` which uses JAX's `pjit` backend. It is configured in two steps:

1. **Specify logical axes names** for parameter and activation array dimensions
2. **Map logical names to physical device axes** through logical axis rules

```mermaid
graph TD
    subgraph "Partitioning System"
        PJP["PjitPartitioner"] --> LR["Logical Axis Rules"]
        PJP --> MS["Model Parallel Submesh"]
        PJP --> NP["Number of Partitions"]
        
        LR --> LL["Logical to Layout Mapping"]
        MS --> PM["Physical Mesh"]
        NP --> AD["Auto Device Assignment"]
        
        LL --> SD["Sharded Dimensions"]
        PM --> SD
        AD --> SD
        
        style PJP fill:white,stroke:black
        style LR fill:white,stroke:black
        style MS fill:white,stroke:black
        style NP fill:white,stroke:black
        style LL fill:white,stroke:black
        style PM fill:white,stroke:black
        style AD fill:white,stroke:black
        style SD fill:white,stroke:black
    end
    
    subgraph "Partitioning Examples"
        DP["Data Parallelism\n('batch' → 'data')"]
        MP["Model Parallelism\n('embed' → 'model')"]
        TP["Tensor Parallelism\n('heads' → 'model')"]
        DA["2D Activation Sharding\n('embed' → ['model', 'data'])"]
        
        style DP fill:white,stroke:black
        style MP fill:white,stroke:black
        style TP fill:white,stroke:black
        style DA fill:white,stroke:black
    end
    
    LR --> DP
    LR --> MP
    LR --> TP
    LR --> DA
```

### Common Partitioning Configurations

1. **Data-only parallelism**:
   ```gin
   partitioning.PjitPartitioner.logical_axis_rules = [
       ('batch', 'data'),
       ('vocab', None),
       ('embed', None),
       ('mlp', None),
       ('heads', None),
       # Additional logical axes...
   ]
   ```

2. **Data and model parallelism**:
   ```gin
   partitioning.PjitPartitioner.logical_axis_rules = [
       ('batch', 'data'),
       ('mlp', 'model'),
       ('heads', 'model'),
       ('vocab', 'model'),
       ('embed', None),
       # Additional logical axes...
   ]
   ```

3. **Full 2D sharding**:
   ```gin
   partitioning.PjitPartitioner.logical_axis_rules = [
       ('batch', 'data'),
       ('mlp', 'model'),
       ('heads', 'model'),
       ('vocab', 'model'),
       ('embed', 'model'),
       ('embed', 'data'),
       # Additional logical axes...
   ]
   ```

Sources:
- [docs/usage/partitioning.md:1-20](). Purpose of partitioning.
- [docs/usage/partitioning.md:100-139](). Configuring PjitPartitioner.
- [docs/usage/partitioning.md:267-414](). Example partitioning configurations.

## Learning Rate Scheduling

Both pretraining and fine-tuning use learning rate scheduling, typically configured through `utils.create_learning_rate_scheduler()`:

### Pretraining Schedule
```gin
utils.create_learning_rate_scheduler:
  factors = 'constant * rsqrt_decay'
  base_learning_rate = 1.0
  warmup_steps = 10000
```

### Fine-tuning Schedule
```gin
utils.create_learning_rate_scheduler:
  factors = 'constant'
  base_learning_rate = 0.001
  warmup_steps = 1000
```

Sources:
- [t5x/configs/runs/finetune.gin:153-155](). Learning rate configuration for fine-tuning.
- [t5x/configs/runs/pretrain.gin:107-110](). Learning rate configuration for pretraining.

## Practical Example: Fine-tuning T5-Small on WMT

Here's a complete example of fine-tuning a T5-Small model on the WMT English-to-German translation task:

### Gin Configuration
```gin
include 't5x/configs/runs/finetune.gin'
include 't5x/examples/t5/t5_1_1/small.gin'

# Register necessary SeqIO Tasks/Mixtures
import t5.data.tasks

MIXTURE_OR_TASK_NAME = "wmt_t2t_ende_v003"
TASK_FEATURE_LENGTHS = {"inputs": 256, "targets": 256}
TRAIN_STEPS = 1_020_000  # 1000000 pre-trained steps + 20000 fine-tuning steps
DROPOUT_RATE = 0.0
INITIAL_CHECKPOINT_PATH = "gs://t5-data/pretrained_models/t5x/t5_1_1_small/checkpoint_1000000"
LOSS_NORMALIZING_FACTOR = 233472
```

### Launch Command
```bash
MODEL_DIR="/tmp/finetune-model/"
python -m t5x.train_unfragmented \
  --gin_file=t5x/examples/t5/t5_1_1/examples/small_wmt_finetune.gin \
  --gin.MODEL_DIR=\"${MODEL_DIR}\" \
  --alsologtostderr
```

### Extracting Results
```bash
MODEL_DIR="/tmp/finetune-model/"
VAL_DIR="$MODEL_DIR/inference_eval"
python -m t5.scripts.parse_tb \
  --summary_dir="$VAL_DIR" \
  --seqio_summaries \
  --out_file="$VAL_DIR/results.csv" \
  --alsologtostderr
```

Sources:
- [docs/usage/finetune.md:153-186](). Complete example of fine-tuning.

## Monitoring and Metrics

T5X logs multiple types of metrics during training that can be helpful for monitoring:

### Token-level Metrics
- Accuracy: Token-level teacher-forced accuracy
- Cross entropy loss: Token-level teacher-forced loss

### Task-specific Metrics
- Defined by the SeqIO Task's metric functions
- Calculated on the validation set during inference evaluation
- These are typically the metrics you would report in a paper

Results are logged to TensorBoard and can be parsed using the `t5.scripts.parse_tb` utility.

Sources:
- [docs/usage/finetune.md:188-216](). Explanation of different metrics.
- [docs/usage/metrics.md:1-26](). Overview of metrics in T5X.

---

# Page: Evaluation and Inference

# Evaluation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models.md](docs/models.md)
- [docs/usage/decoding.md](docs/usage/decoding.md)
- [docs/usage/eval.md](docs/usage/eval.md)
- [docs/usage/finetune.md](docs/usage/finetune.md)
- [docs/usage/gin.md](docs/usage/gin.md)
- [docs/usage/infer-files.md](docs/usage/infer-files.md)
- [docs/usage/infer-seqio.md](docs/usage/infer-seqio.md)
- [docs/usage/metrics.md](docs/usage/metrics.md)
- [docs/usage/partitioning.md](docs/usage/partitioning.md)
- [docs/usage/pretrain.md](docs/usage/pretrain.md)
- [t5x/configs/runs/eval.gin](t5x/configs/runs/eval.gin)
- [t5x/configs/runs/finetune.gin](t5x/configs/runs/finetune.gin)
- [t5x/configs/runs/infer.gin](t5x/configs/runs/infer.gin)
- [t5x/configs/runs/infer_from_tfexample_file.gin](t5x/configs/runs/infer_from_tfexample_file.gin)
- [t5x/configs/runs/precompile.gin](t5x/configs/runs/precompile.gin)
- [t5x/configs/runs/pretrain.gin](t5x/configs/runs/pretrain.gin)
- [t5x/eval.py](t5x/eval.py)
- [t5x/infer.py](t5x/infer.py)
- [t5x/main.py](t5x/main.py)

</details>



This page documents the evaluation and inference capabilities in T5X, covering how to evaluate models against datasets and run inference for generating predictions. For information about training models, see [Training System](#3), and for information about model architecture, see [Models](#4).

## Overview

T5X provides two primary functionalities for working with trained models:

1. **Evaluation**: Measures model performance on datasets using metrics
2. **Inference**: Generates predictions using a trained model

Both systems share common components but serve different purposes, with evaluation focused on computing metrics and inference focused on generating model outputs.

```mermaid
flowchart TD
    subgraph "Model Execution"
        Model["BaseTransformerModel"]
        Checkpoint["Checkpoint"]
        Partitioner["Partitioner"]
    end
    
    subgraph "Evaluation System"
        Evaluator["InferenceEvaluator"]
        SeqEval["seqio.Evaluator"]
        Metrics["Metrics Collection"]
    end
    
    subgraph "Inference System"
        InferFn["infer()"]
        WriteOut["write_inferences_to_file()"]
        MergeChunks["merge_chunks_to_file()"]
    end
    
    subgraph "Data Sources"
        SeqIOTask["SeqIO Task/Mixture"]
        TFExample["TFExample Files"]
    end
    
    Model --> Evaluator
    Model --> InferFn
    Checkpoint --> Model
    Partitioner --> Model
    
    SeqIOTask --> Evaluator
    SeqIOTask --> InferFn
    TFExample --> InferFn
    
    Evaluator --> SeqEval
    SeqEval --> Metrics
    
    InferFn --> WriteOut
    WriteOut --> MergeChunks
```

Sources: [t5x/eval.py:62-181](). [t5x/infer.py:365-744]().

## Evaluation System

The evaluation system measures model performance on datasets using metrics defined in SeqIO tasks.

### Components

```mermaid
flowchart TD
    subgraph "Evaluation Entry Point"
        Evaluate["evaluate()"]
    end
    
    subgraph "Core Components"
        InferenceEvaluator["InferenceEvaluator"]
        TrainStateInit["TrainStateInitializer"]
        CkptManager["CheckpointManager"]
    end
    
    subgraph "Execution"
        PredictFn["predict_fn"]
        ScoreFn["score_fn"]
        PredictWithAuxFn["predict_with_aux_fn"]
    end
    
    subgraph "Data Handling"
        DatasetCfg["DatasetConfig"]
        SeqEvaluator["seqio.Evaluator"]
    end
    
    Evaluate --> DatasetCfg
    Evaluate --> InferenceEvaluator
    Evaluate --> TrainStateInit
    Evaluate --> CkptManager
    
    InferenceEvaluator --> SeqEvaluator
    InferenceEvaluator --> PredictFn
    InferenceEvaluator --> ScoreFn
    InferenceEvaluator --> PredictWithAuxFn
    
    DatasetCfg --> SeqEvaluator
```

Sources: [t5x/eval.py:202-397]().

### The `evaluate` Function

The main entry point for evaluation is the `evaluate` function in [t5x/eval.py](). It:

1. Creates an InferenceEvaluator for the specified model and dataset
2. Loads the model checkpoint
3. Evaluates the model on the dataset
4. Writes evaluation metrics to the output directory

```python
def evaluate(
    *,
    model: models.BaseTransformerModel,
    dataset_cfg: utils.DatasetConfig,
    restore_checkpoint_cfg: utils.RestoreCheckpointConfig,
    partitioner: partitioning.BasePartitioner,
    output_dir: str,
    inference_evaluator_cls: Optional[utils.EvaluatorConstructor] = seqio.Evaluator,
    ...
):
```

Sources: [t5x/eval.py:202-397]().

### InferenceEvaluator

The `InferenceEvaluator` class handles the evaluation process:

1. Creates inference functions (`predict_fn`, `score_fn`, `predict_with_aux_fn`)
2. Sets up a SeqIO evaluator to compute metrics
3. Runs evaluation and collects metrics

The class exposes an `evaluate` method that takes a `TrainState` and returns metrics.

Sources: [t5x/eval.py:62-181]().

### Running Evaluation

Evaluation can be run using the `t5x.eval` module. You can configure the evaluation using Gin:

```bash
python -m t5x.eval \
  --gin_file=t5x/configs/runs/eval.gin \
  --gin.MIXTURE_OR_TASK_NAME="my_task" \
  --gin.CHECKPOINT_PATH="/path/to/checkpoint" \
  --gin.EVAL_OUTPUT_DIR="/tmp/eval_output"
```

Alternatively, you can use the main entry point with the `eval` run mode:

```bash
python -m t5x.main \
  --run_mode=eval \
  --gin_file=t5x/configs/runs/eval.gin \
  --gin.MIXTURE_OR_TASK_NAME="my_task" \
  --gin.CHECKPOINT_PATH="/path/to/checkpoint" \
  --gin.EVAL_OUTPUT_DIR="/tmp/eval_output"
```

Sources: [t5x/main.py:54-62](). [t5x/configs/runs/eval.gin]().

## Inference System

The inference system generates predictions using a trained model and can operate in three modes:

1. **predict**: Generates output sequences
2. **score**: Computes log likelihood scores for provided outputs
3. **predict_with_aux**: Generates output sequences along with auxiliary outputs (like scores)

```mermaid
flowchart TD
    subgraph "Inference Entry Point"
        Infer["infer()"]
    end
    
    subgraph "Data Sources"
        SeqIOTask["SeqIO Task/Mixture"]
        TFExampleFile["TFExample Files"]
        CreateTask["create_task_from_tfexample_file()"]
    end
    
    subgraph "Prediction Modes"
        Predict["model.predict_batch"]
        Score["model.score_batch"]
        PredictWithAux["model.predict_batch_with_aux"]
    end
    
    subgraph "Output Processing"
        WriteInferences["write_inferences_to_file()"]
        MergeChunks["merge_chunks_to_file()"]
        OutputFiles["JSONL Output Files"]
    end
    
    subgraph "Partitioning & Distribution"
        Partitioner["PjitPartitioner"]
        ShardInfo["ShardInfo"]
    end
    
    Infer --> SeqIOTask
    TFExampleFile --> CreateTask
    CreateTask --> Infer
    
    Infer --> Predict
    Infer --> Score
    Infer --> PredictWithAux
    
    Predict --> WriteInferences
    Score --> WriteInferences
    PredictWithAux --> WriteInferences
    
    WriteInferences --> MergeChunks
    MergeChunks --> OutputFiles
    
    Partitioner --> Infer
    ShardInfo --> Infer
```

Sources: [t5x/infer.py:365-744](). [t5x/infer.py:209-326]().

### The `infer` Function

The main entry point for inference is the `infer` function in [t5x/infer.py](). It:

1. Loads the model checkpoint
2. Sets up the input dataset
3. Runs inference in the specified mode
4. Writes outputs to files

```python
def infer(
    *,
    mode: str,
    model: models.BaseModel,
    dataset_cfg: utils.DatasetConfig,
    restore_checkpoint_cfg: utils.RestoreCheckpointConfig,
    partitioner: partitioning.BasePartitioner,
    output_dir: str,
    checkpoint_period: int,
    shard_id: int = 0,
    num_shards: int = 1,
    ...
):
```

Sources: [t5x/infer.py:365-744]().

### Inference Modes

T5X supports three inference modes:

1. **predict**: Generates output sequences using the model's `predict_batch` method
2. **score**: Computes log likelihood scores for provided outputs using the model's `score_batch` method
3. **predict_with_aux**: Generates output sequences and returns auxiliary outputs using the model's `predict_batch_with_aux` method

The mode is specified when calling the `infer` function:

```python
infer(mode='predict', ...)  # for generation
infer(mode='score', ...)    # for scoring
infer(mode='predict_with_aux', ...)  # for generation with auxiliary outputs
```

Sources: [t5x/infer.py:445-449](). [t5x/infer.py:533-538]().

### Input Sources

The inference system supports two primary input sources:

1. **SeqIO Tasks/Mixtures**: For using datasets defined in SeqIO
2. **TFExample Files**: For using raw TFExample files (requires configuration of feature mappings)

For TFExample files, use the `create_task_from_tfexample_file` function to create a SeqIO task on-the-fly:

```python
task_name = create_task_from_tfexample_file(
    paths=['/path/to/tfexamples'],
    file_type='tfrecord',
    inputs_key='inputs',
    targets_key='targets',
    features=features
)
```

Sources: [t5x/infer.py:101-170](). [t5x/configs/runs/infer_from_tfexample_file.gin]().

### Output Processing

Inference results are written to files in JSON Lines (JSONL) format. The `write_inferences_to_file` function handles this:

```python
write_inferences_to_file(
    path: str,
    inferences: Tuple[Sequence[Any], Mapping[str, Any]],
    task_ds: tf.data.Dataset,
    mode: str,
    vocabulary: Optional[seqio.Vocabulary] = None,
    ...
)
```

For large datasets, results are written in chunks and then merged using `merge_chunks_to_file`.

Sources: [t5x/infer.py:209-326](). [t5x/infer.py:173-202]().

### Running Inference

Inference can be run using the `t5x.infer` module. You can configure inference using Gin:

```bash
python -m t5x.infer \
  --gin_file=t5x/configs/runs/infer.gin \
  --gin.MIXTURE_OR_TASK_NAME="my_task" \
  --gin.CHECKPOINT_PATH="/path/to/checkpoint" \
  --gin.INFER_OUTPUT_DIR="/tmp/infer_output"
```

Alternatively, you can use the main entry point with the `infer` run mode:

```bash
python -m t5x.main \
  --run_mode=infer \
  --gin_file=t5x/configs/runs/infer.gin \
  --gin.MIXTURE_OR_TASK_NAME="my_task" \
  --gin.CHECKPOINT_PATH="/path/to/checkpoint" \
  --gin.INFER_OUTPUT_DIR="/tmp/infer_output"
```

Sources: [t5x/main.py:54-62](). [t5x/configs/runs/infer.gin]().

## Configuration Options

Both evaluation and inference use Gin for configuration. Here are the key parameters:

| Parameter | Description | Used By |
|-----------|-------------|---------|
| `MIXTURE_OR_TASK_NAME` | SeqIO Task/Mixture name | Both |
| `CHECKPOINT_PATH` | Path to model checkpoint | Both |
| `EVAL_OUTPUT_DIR` | Directory for evaluation output | Eval |
| `INFER_OUTPUT_DIR` | Directory for inference output | Infer |
| `TASK_FEATURE_LENGTHS` | Max lengths for features | Both |
| `DatasetConfig.batch_size` | Batch size for processing | Both |
| `DatasetConfig.split` | Dataset split to use | Both |
| `infer.mode` | Inference mode (predict/score/predict_with_aux) | Infer |
| `infer.checkpoint_period` | How often to checkpoint during inference | Infer |
| `PjitPartitioner.num_partitions` | Number of model partitions | Both |

Sources: [t5x/configs/runs/eval.gin](). [t5x/configs/runs/infer.gin](). [t5x/configs/runs/infer_from_tfexample_file.gin]().

## Advanced Topics

### Distributed Evaluation and Inference

Both evaluation and inference support distributed execution through partitioning. The `PjitPartitioner` handles distributing model parameters and computation across devices:

```python
partitioner = partitioning.PjitPartitioner(
    num_partitions=8,
    model_parallel_submesh=(2, 2, 2, 1),
    logical_axis_rules=partitioning.standard_logical_axis_rules(2)
)
```

For inference, you can also shard the dataset across multiple hosts using `shard_id` and `num_shards`:

```python
infer(
    ...,
    shard_id=0,  # This host's shard
    num_shards=8,  # Total number of shards
    ...
)
```

Sources: [t5x/infer.py:374-375](). [docs/usage/partitioning.md]().

### Checkpointing During Inference

Inference supports checkpointing to enable restarts after failures. The checkpoint frequency is controlled by `checkpoint_period`:

```python
infer(
    ...,
    checkpoint_period=100,  # Checkpoint every 100 batches
    ...
)
```

Source: [t5x/infer.py:406-416]().

### Custom Output Processing

You can customize output processing by providing a custom `write_fn` to the `infer` function:

```python
def my_custom_write_fn(
    path: str,
    inferences: Tuple[Sequence[Any], Mapping[str, Any]],
    task_ds: tf.data.Dataset,
    mode: str,
    vocabulary: Optional[seqio.Vocabulary] = None,
    ...
) -> None:
    # Custom output processing logic
    ...

infer(
    ...,
    write_fn=my_custom_write_fn,
    ...
)
```

This allows for custom formatting or additional processing of model outputs.

Source: [t5x/infer.py:376-377]().

## Comparison of Evaluation and Inference

| Feature | Evaluation | Inference |
|---------|------------|-----------|
| **Primary Purpose** | Compute metrics on model performance | Generate predictions from a model |
| **Entry Point** | `evaluate()` in `t5x/eval.py` | `infer()` in `t5x/infer.py` |
| **Primary Output** | Metrics (via seqio.Evaluator) | Text predictions (in JSONL files) |
| **Input Types** | SeqIO Tasks/Mixtures | SeqIO Tasks/Mixtures or TFExample files |
| **Primary Config** | `eval.gin` | `infer.gin` or `infer_from_tfexample_file.gin` |
| **Run Modes** | N/A | 'predict', 'score', 'predict_with_aux' |
| **Output Processing** | Metrics are logged to TensorBoard and JSON | Predictions are written to JSONL files |

Sources: [t5x/eval.py](). [t5x/infer.py](). [t5x/configs/runs/eval.gin](). [t5x/configs/runs/infer.gin]().

---

# Page: GPU Usage

# GPU Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/contributions.md](docs/contributions.md)
- [docs/index.rst](docs/index.rst)
- [docs/usage/gpu-usage.md](docs/usage/gpu-usage.md)
- [t5x/contrib/gpu/README.md](t5x/contrib/gpu/README.md)

</details>



This document provides technical guidance for running T5X on GPU infrastructure. It covers GPU-specific setup, training configurations, performance considerations, and example command-line usage for both single-node and multi-node GPU deployments. For information about general T5X training, see [Training and Fine-tuning](#8.1), and for TPU-specific information, consult the main [T5X documentation](#1).

## NVIDIA Rosetta Repository

> **Important Note**: NVIDIA has released an updated version of T5X with H100 FP8 support and significant GPU performance improvements (18-80% gains). For production use, it is recommended to use the NVIDIA Rosetta repository rather than the original T5X GPU implementation described in this document.

The optimizations in the NVIDIA Rosetta repository include:
- Support for H100 FP8 precision using Transformer Engine
- Improved parallelism strategies for multi-GPU setups
- Enhanced memory management
- Various GPU-specific performance optimizations

The rest of this document covers the original T5X GPU implementation, which is still functional but less optimized than the NVIDIA version.

Sources: [README.md:72-75](), [docs/usage/gpu-usage.md:1-7]()

## GPU Environment Setup

### Installation

To use T5X with GPUs, you need to install the GPU-specific dependencies:

```bash
pip install -e '.[gpu]'
```

This will install all necessary dependencies for GPU usage, including those required for The Pile dataset if you plan to use it for pretraining.

### Container Setup

Using Docker containers is recommended for consistent environments across different systems. T5X provides Docker configuration for GPU usage:

```bash
# Build the container
t5x/contrib/gpu/docker/build.sh <container_name>

# Run interactively (for single-node jobs or dataset downloading)
t5x/contrib/gpu/docker/interactive_pull_and_launch.sh [CONTAINER_URL] /path/to/dataset/dir
```

Sources: [docs/usage/gpu-usage.md:9-22](), [t5x/contrib/gpu/README.md:9-22]()

## GPU Training Architecture

### T5X GPU Training System Overview

```mermaid
flowchart TD
    subgraph "JAX/Flax Core"
        JAX["JAX Runtime"]
        Flax["Flax Neural Network Library"]
    end
    
    subgraph "T5X Framework"
        Models["T5X Models"]
        Trainer["Trainer"]
        Partitioning["Partitioning System"]
        Checkpoints["Checkpoint System"]
    end
    
    subgraph "GPU Infrastructure"
        SingleGPU["Single GPU"]
        MultiGPU["Multi-GPU (Single Node)"]
        MultiNode["Multi-Node GPU Cluster"]
    end
    
    subgraph "GPU Optimizations"
        TensorParallel["Tensor Parallelism"]
        DataParallel["Data Parallelism"]
        GradAccum["Gradient Accumulation"]
        Precision["Mixed Precision (bfloat16/float32)"]
    end
    
    JAX --> Models
    Flax --> Models
    Models --> Trainer
    Partitioning --> Trainer
    Trainer --> Checkpoints
    
    Trainer --> SingleGPU
    Trainer --> MultiGPU
    Trainer --> MultiNode
    
    TensorParallel --> Partitioning
    DataParallel --> Partitioning
    GradAccum --> Trainer
    Precision --> Models
```

Sources: [t5x/contrib/gpu/README.md:32-46](), [docs/usage/gpu-usage.md:32-46]()

## Single-Node GPU Training

For training on a single machine with multiple GPUs, T5X provides dedicated scripts optimized for GPU usage.

### Training Pipeline for Single Node

```mermaid
flowchart LR
    subgraph "Initialization"
        Config["Gin Config File"]
        ModelDef["Model Definition"]
        OptConfig["Optimizer Configuration"]
    end
    
    subgraph "GPU Layout"
        DeviceMap["Device Mesh Mapping"]
        DataParallel["Data Parallelism Strategy"]
    end
    
    subgraph "Training Loop"
        DataLoader["SeqIO Data Pipeline"]
        Forward["Forward Pass"]
        Backward["Backward Pass"]
        WeightUpdate["Weight Update"]
        Checkpointing["Save Checkpoint"]
    end
    
    Config --> ModelDef
    Config --> OptConfig
    Config --> DeviceMap
    
    ModelDef --> DataParallel
    DeviceMap --> DataParallel
    
    DataParallel --> DataLoader
    DataLoader --> Forward
    Forward --> Backward
    Backward --> WeightUpdate
    WeightUpdate --> Checkpointing
    Checkpointing --> DataLoader
```

### Example Commands

#### Pretraining on The Pile (Single Node)

For a small T5 model on 8 GPUs:

```bash
t5x/contrib/gpu/t5/scripts_gpu/singlenode_pretrain_pile.sh small bfloat16 8 256 \
  /path/to/logdir \
  /path/to/model_dir \
  1  # Gradient accumulation (default is 1)
```

#### Fine-tuning (Single Node)

For fine-tuning a small T5 model on MNLI v2:

```bash
t5x/contrib/gpu/t5/scripts_gpu/singlenode_ft_frompile.sh mnli2 small bfloat16 8 256 \
  /path/to/logdir \
  /path/to/model_dir_with_pretrained_checkpoint \
  1  # Gradient accumulation
```

Sources: [docs/usage/gpu-usage.md:25-29](), [docs/usage/gpu-usage.md:47-58](), [t5x/contrib/gpu/README.md:25-29](), [t5x/contrib/gpu/README.md:47-58]()

## Multi-Node GPU Training

For training across multiple machines, T5X uses SLURM with pyxis for job scheduling and container orchestration.

### Distributed Training Architecture

```mermaid
flowchart TD
    subgraph "Cluster Infrastructure"
        Scheduler["SLURM Scheduler"]
        Node1["GPU Node 1"]
        Node2["GPU Node 2"]
        NodeN["GPU Node N..."]
    end
    
    subgraph "Communication"
        NCCL["NCCL Communication Lib"]
        JAXDist["JAX Distribution Strategy"]
    end
    
    subgraph "T5X Partitioning"
        Partitioner["PjitPartitioner"]
        MeshDef["Device Mesh"]
        ShardingRules["Logical Axis Rules"]
    end
    
    Scheduler --> Node1
    Scheduler --> Node2
    Scheduler --> NodeN
    
    Node1 <--> NCCL
    Node2 <--> NCCL
    NodeN <--> NCCL
    
    NCCL --> JAXDist
    JAXDist --> Partitioner
    
    Partitioner --> MeshDef
    ShardingRules --> Partitioner
```

### Example SLURM Commands

For multi-node training with SLURM, use the provided submit files:

```bash
# General format
sbatch -N {NODE_COUNT} t5x/contrib/gpu/t5/scripts_gpu/example_slurm_pretrain_pile.sub \
  {MODEL_SIZE} {MODEL_PRECISION} {GPUS_PER_NODE} {BATCH_SIZE_PER_GPU} \
  {MODEL_DIR} {GRADIENT_ACCUMULATION} {TENSOR_PARALLEL}
```

#### Specific Examples

For a small model on a single node:

```bash
sbatch -N 1 t5x/contrib/gpu/t5/scripts_gpu/example_slurm_pretrain_pile.sub \
  small bfloat16 8 256 /path/to/model_dir 1 1
```

For a large model on 8 nodes:

```bash
sbatch -N 8 t5x/contrib/gpu/t5/scripts_gpu/example_slurm_pretrain_pile.sub \
  large bfloat16 8 32 /path/to/model_dir 1 1
```

For an XL model on 32 nodes:

```bash
sbatch -N 32 t5x/contrib/gpu/t5/scripts_gpu/example_slurm_pretrain_pile.sub \
  xl bfloat16 8 8 /path/to/model_dir 1 1
```

Sources: [docs/usage/gpu-usage.md:30-31](), [docs/usage/gpu-usage.md:59-76](), [t5x/contrib/gpu/README.md:30-31](), [t5x/contrib/gpu/README.md:59-76]()

## Performance and Hardware Configurations

The table below shows example hardware configurations, performance metrics, and resulting model quality for different T5 model sizes when trained on The Pile dataset:

| Model Size | GPUs | Tensor Parallel | Batch Size/GPU | Sequences/Sec | Estimated Training Time | MNLI 2.0 (matched) | SQuAD v1.1 (EM/F1) |
|------------|------|-----------------|----------------|---------------|-------------------------|--------------------|--------------------|
| small      | 8    | 1               | 256            | ~3168         | 7.48 days               | 83.06%             | 78.33 / 86.63      |
| large      | 64   | 1               | 32             | ~3886         | 6.10 days               | 90.50%             | 87.31 / 94.04      |
| xl         | 256  | 1               | 8              | ~3652         | 6.49 days               | 91.15%             | 89.36 / 95.29      |
| xxl        | 512  | 8               | 36             | ~1346         | 19.81 days              | N/A (partial run)  | N/A (partial run)  |

These configurations were tested on NVIDIA DGX A100 (8x A100 80G) nodes. The global batch size used was 2304 for XXL and 2048 for all other models, calculated as:

```
Global Batch Size = Number of GPUs × Batch Size per GPU ÷ Tensor Parallelism
```

Sources: [docs/usage/gpu-usage.md:32-41](), [t5x/contrib/gpu/README.md:32-41]()

## Fine-tuning Configuration

For fine-tuning pretrained models on downstream tasks, T5X provides specific configurations for tasks like MNLI and SQuAD:

### MNLI v2 Fine-tuning

```bash
sbatch -N {NODE_CT} t5x/contrib/gpu/t5/scripts_gpu/example_slurm_ft_frompile.sub \
  mnli2 {MODEL_SIZE} {MODEL_PRECISION} {GPUS_PER_NODE} {BATCH_SIZE_PER_GPU} \
  {MODEL_DIR} {GRADIENT_ACCUMULATION} {TENSOR_PARALLEL}
```

### SQuAD v1.1 Fine-tuning

```bash
sbatch -N {NODE_CT} t5x/contrib/gpu/t5/scripts_gpu/example_slurm_ft_frompile.sub \
  squad1 {MODEL_SIZE} {MODEL_PRECISION} {GPUS_PER_NODE} {BATCH_SIZE_PER_GPU} \
  {MODEL_DIR} {GRADIENT_ACCUMULATION} {TENSOR_PARALLEL}
```

For all fine-tuning runs, a global batch size of 128 with bfloat16 precision is recommended. 

> **Warning**: By default, fine-tuning is configured to save every checkpoint and delete none to avoid accidentally deleting pretrained checkpoints. Monitor your disk space usage carefully or modify the checkpoint configuration in `t5x/configs/runs/finetune_{TASK}.gin`.

Sources: [docs/usage/gpu-usage.md:77-90](), [t5x/contrib/gpu/README.md:77-90]()

## Technical Considerations and Practical Tips

1. **Checkpoint management**: When fine-tuning models, make sure to back up pretrained checkpoints as the default configuration preserves all checkpoints during fine-tuning.

2. **Performance overhead**: The estimated training times assume continuous throughput. In practice, compilation overhead at the beginning of runs and checkpoint operations will increase total time.

3. **Precision options**: The examples use bfloat16 precision, which offers a good balance of numerical stability and performance. Ensure your GPUs support this format (all NVIDIA Ampere and newer GPUs do).

4. **Tensor parallelism**: Larger models (like XXL) benefit from tensor parallelism to distribute model parameters across multiple GPUs. Smaller models typically use data parallelism only.

5. **Gradient accumulation**: For cases where per-GPU batch size is limited by memory, gradient accumulation allows effective batch size to be larger than what fits in memory.

6. **The Pile dataset**: For pretraining with The Pile dataset, you can download it using the provided script:
   ```bash
   python download_the_pile.py
   ```
   Set the `TFDS_DATA_DIR` environment variable to specify where the dataset should be stored.

Sources: [docs/usage/gpu-usage.md:22-45](), [t5x/contrib/gpu/README.md:22-45]()