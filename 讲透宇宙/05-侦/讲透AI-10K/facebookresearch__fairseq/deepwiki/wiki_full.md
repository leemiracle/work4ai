# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/roberta/README.md](examples/roberta/README.md)
- [fairseq/data/encoders/fastbpe.py](fairseq/data/encoders/fastbpe.py)
- [fairseq/models/roberta/alignment_utils.py](fairseq/models/roberta/alignment_utils.py)
- [fairseq/models/roberta/hub_interface.py](fairseq/models/roberta/hub_interface.py)
- [fairseq/models/roberta/model.py](fairseq/models/roberta/model.py)
- [tests/test_roberta.py](tests/test_roberta.py)

</details>



Fairseq (Fair Sequence) is a sequence modeling toolkit developed by Facebook Research that allows researchers and developers to train custom models for translation, summarization, language modeling, and other text generation tasks. This document provides a high-level overview of the Fairseq framework, its architecture, key components, and capabilities.

For specific information about the Core Training System, see [Core Training System](#2). For details on specific model architectures, see [Model Architectures](#3).

## Purpose and Goals

Fairseq aims to provide:

1. A fast, extensible framework for sequence modeling research
2. Reference implementations of state-of-the-art papers
3. Easy-to-use training and generation tools
4. Efficient multi-GPU and distributed training support
5. High-performance inference on both CPU and GPU

The framework emphasizes both research flexibility and production-quality implementations, allowing researchers to quickly experiment with new ideas while providing optimized code for practical applications.

Sources: [README.md:15-17](), [README.md:122-136]()

## Core Capabilities

Fairseq provides the following key capabilities:

- **Multi-GPU training** on one machine or across multiple machines with data and model parallelism
- **Fast generation** on both CPU and GPU with multiple search algorithms:
  - Beam search
  - Diverse Beam Search
  - Sampling (unconstrained, top-k, top-p/nucleus)
  - Lexically constrained decoding
- **Gradient accumulation** for training with large mini-batches even on a single GPU
- **Mixed precision training** for faster training with less GPU memory
- **Extensible architecture** with support for custom models, criterions, tasks, optimizers, and learning rate schedulers
- **Flexible configuration** based on Hydra for combining code, command-line, and file-based configuration
- **Parameter and optimizer state sharding** for efficient memory usage
- **CPU offloading** for handling larger models

Sources: [README.md:122-136]()

## High-Level Architecture

Fairseq employs a modular architecture with clear separation of concerns between different components:

```mermaid
graph TD
    subgraph "Core Components"
        A["Trainer"] --- B["FairseqTask"]
        A --- C["Checkpointing"]
        A --- D["Optimizer"]
        A --- E["FairseqModel"]
        E --- F["EncoderDecoderModel"]
        E --- G["LanguageModel"]
        E --- H["MultiModel"]
    end
    
    subgraph "Data Management"
        I["Dictionary"] --- J["TokenizedDataset"]
        K["FairseqDataset"] --- L["LanguagePairDataset"]
        K --- M["MonolingualDataset"]
        K --- N["TokenBlockDataset"]
    end
    
    subgraph "Generation"
        O["SequenceGenerator"] --- P["BeamSearch"]
        O --- Q["Sampling"]
        O --- R["DiverseBeamSearch"]
        O --- S["LexicallyConstrainedSearch"]
    end
    
    subgraph "Configuration"
        T["Registry"] --- U["build_model"]
        T --- V["build_task"]
        T --- W["build_criterion"]
        T --- X["build_optimizer"]
    end
    
    subgraph "CLI Interface"
        Y["fairseq-train"]
        Z["fairseq-generate"]
        AA["fairseq-interactive"]
        AB["fairseq-eval-lm"]
        AC["fairseq-preprocess"]
    end
    
    Y --> A
    Y --> B
    Z --> O
    AC --> I
```

**Diagram: Core Components and Relationships**

The architecture enables a clear workflow from data preparation to model deployment, with each component designed to be extensible and customizable.

Sources: [README.md:15-17](), [README.md:122-136](), [fairseq/models/roberta/model.py:33-46]()

## System Workflow

The typical workflow in Fairseq follows these stages:

```mermaid
flowchart LR
    A["Raw Data"] --> B["fairseq-preprocess"]
    B --> C["Dictionary Files"]
    B --> D["Binarized Dataset"]
    
    C --> E["fairseq-train"]
    D --> E
    E --> F["Model Checkpoint"]
    
    F --> G["fairseq-generate / fairseq-interactive"]
    G --> H["Generated Output"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

**Diagram: Fairseq Data and Training Workflow**

This workflow illustrates how data flows through the system from raw text to processed output, utilizing Fairseq's command-line tools for each stage.

Sources: [README.md:183-192]()

## Core Abstractions

### Model Architecture

Fairseq organizes models in a hierarchical class structure to promote code reuse and standardization:

```mermaid
classDiagram
    BaseFairseqModel <|-- FairseqEncoderDecoderModel
    BaseFairseqModel <|-- FairseqEncoderModel
    BaseFairseqModel <|-- FairseqLanguageModel
    BaseFairseqModel <|-- FairseqMultiModel
    
    FairseqEncoderDecoderModel <|-- TransformerModel
    FairseqEncoderDecoderModel <|-- LSTMModel
    FairseqEncoderDecoderModel <|-- FConvModel
    
    FairseqEncoderModel <|-- RobertaModel
    FairseqEncoderModel <|-- Wav2Vec2Model
    
    class BaseFairseqModel {
        +forward()
        +get_normalized_probs()
        +upgrade_state_dict_named()
    }
    
    class FairseqEncoderDecoderModel {
        +encoder: FairseqEncoder
        +decoder: FairseqDecoder
        +forward()
    }
    
    class FairseqEncoderModel {
        +encoder: FairseqEncoder
        +forward()
    }
    
    class RobertaModel {
        +sentence_encoder: TransformerEncoder
        +lm_head: RobertaLMHead
        +register_classification_head()
    }
```

**Diagram: Model Class Hierarchy**

This hierarchy facilitates the implementation of different model architectures while sharing common functionality.

Sources: [fairseq/models/roberta/model.py:33-46](), [fairseq/models/roberta/model.py:536-626]()

### Component Registration System

Fairseq uses a registry pattern to manage and discover components such as models, tasks, criteria, optimizers, and learning rate schedulers:

```mermaid
graph TD
    A["Registry System"] --> B["MODEL_REGISTRY"]
    A --> C["TASK_REGISTRY"]
    A --> D["CRITERION_REGISTRY"]
    A --> E["OPTIMIZER_REGISTRY"]
    A --> F["LR_SCHEDULER_REGISTRY"]
    
    B --> G{"@register_model\ndecorater"}
    G --> H["RobertaModel"]
    
    C --> I{"@register_task\ndecorater"}
    I --> J["TranslationTask"]
    I --> K["LanguageModelingTask"]
    I --> L["MaskedLMTask"]
    
    M["Command Line Args"] --> N["build_model()"]
    N --> O["get_model_class()"]
    O --> P["MODEL_REGISTRY[arch]"]
    P --> H
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
    style L fill:white,stroke:black
    style M fill:white,stroke:black
    style N fill:white,stroke:black
    style O fill:white,stroke:black
    style P fill:white,stroke:black
```

**Diagram: Component Registration and Discovery**

The registry system allows Fairseq to be extended with new components without modifying the core codebase.

Sources: [fairseq/models/roberta/model.py:16-21](), [fairseq/models/roberta/model.py:33](), [tests/test_roberta.py:19]()

## Supported Models

Fairseq provides implementation of numerous state-of-the-art sequence modeling papers:

| Model Family | Examples | Key Features |
|--------------|----------|--------------|
| Transformer | RoBERTa, BART, XLM-R | Self-attention mechanism, encoder-decoder architecture |
| Convolutional | ConvSeq2Seq, Language Models | Convolutional neural networks for sequence modeling |
| LSTM | Seq2Seq with attention | Recurrent architectures for sequence tasks |
| LightConv/DynamicConv | - | Lightweight and dynamic convolutions |
| Speech Models | wav2vec, wav2vec2, MMS | Self-supervised speech representation learning |

Fairseq implements these models using a consistent API pattern, making it easy to swap architectures for experimentation.

Sources: [README.md:19-70]()

### RoBERTa as a Case Study

RoBERTa illustrates how models are implemented in the Fairseq framework:

```mermaid
graph TD
    A["RobertaModel\n@register_model('roberta')"] --> B["RobertaEncoder\nextends FairseqEncoder"]
    B --> C["TransformerEncoder\nsentence_encoder"]
    B --> D["RobertaLMHead\nlm_head"]
    A --> E["RobertaClassificationHead\nregistered via register_classification_head()"]
    
    F["RobertaHubInterface"] --> A
    F --> G["encode()\nBPE encoding"]
    F --> H["decode()\nBPE decoding"]
    F --> I["extract_features()\nmodel inference"]
    F --> J["fill_mask()\nmask token prediction"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
```

**Diagram: RoBERTa Model Structure**

This structure demonstrates how a specific model (RoBERTa) is organized within the Fairseq framework, with clear components for encoding, decoding, and inference.

Sources: [fairseq/models/roberta/model.py:33-468](), [fairseq/models/roberta/hub_interface.py:14-235]()

## Using Fairseq

Fairseq provides multiple ways to use its functionality:

### Command-Line Interface

The primary way to interact with Fairseq is through its command-line tools:

- `fairseq-preprocess`: Prepare data for training
- `fairseq-train`: Train a new model
- `fairseq-generate`: Generate from a trained model
- `fairseq-interactive`: Interactive generation
- `fairseq-eval-lm`: Evaluate a language model

### Python API (torch.hub)

Fairseq models can be loaded and used directly through PyTorch's hub interface:

```python
import torch
roberta = torch.hub.load('pytorch/fairseq', 'roberta.large')
roberta.eval()  # disable dropout for evaluation

# Extract features
tokens = roberta.encode('Hello world!')
features = roberta.extract_features(tokens)

# Generate from masked input
roberta.fill_mask('The first Star wars movie came out in <mask>', topk=3)
```

Sources: [README.md:139-144](), [examples/roberta/README.md:93-97](), [examples/roberta/README.md:111-117]()

### Requirements and Installation

To use Fairseq, you need:

- PyTorch version >= 1.10.0
- Python version >= 3.8
- For training, an NVIDIA GPU and NCCL
- Optional: NVIDIA's apex library for faster training
- Optional: PyArrow for large datasets

Installation is simple:

```bash
git clone https://github.com/pytorch/fairseq
cd fairseq
pip install --editable ./
```

Sources: [README.md:151-166]()

## Extension Points

Fairseq is designed to be extensible at various points:

1. **New Models**: Register a new model using the `@register_model` decorator
2. **New Tasks**: Register a new task using the `@register_task` decorator
3. **New Criteria**: Register a new loss function with `@register_criterion`
4. **New Optimizers**: Register a new optimizer with `@register_optimizer`
5. **New BPE Encoders**: Register a new encoding method with `@register_bpe`

This extensibility makes Fairseq well-suited for research, where rapid prototyping and experimentation with new ideas is essential.

Sources: [fairseq/models/roberta/model.py:33](), [fairseq/data/encoders/fastbpe.py:18](), [README.md:132]()

## Conclusion

Fairseq offers a powerful, extensible framework for sequence modeling research. Its modular design, extensive model support, and high-performance training and inference capabilities have made it a popular choice for both research and production systems in NLP and speech processing.

The subsequent sections of this wiki provide detailed information on specific components and use cases.

---

# Page: Core Training System

# Core Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairseq/checkpoint_utils.py](fairseq/checkpoint_utils.py)
- [fairseq/data/iterators.py](fairseq/data/iterators.py)
- [fairseq/dataclass/configs.py](fairseq/dataclass/configs.py)
- [fairseq/dataclass/constants.py](fairseq/dataclass/constants.py)
- [fairseq/logging/progress_bar.py](fairseq/logging/progress_bar.py)
- [fairseq/models/distributed_fairseq_model.py](fairseq/models/distributed_fairseq_model.py)
- [fairseq/options.py](fairseq/options.py)
- [fairseq/tasks/fairseq_task.py](fairseq/tasks/fairseq_task.py)
- [fairseq/trainer.py](fairseq/trainer.py)
- [fairseq/utils.py](fairseq/utils.py)
- [fairseq_cli/train.py](fairseq_cli/train.py)
- [tests/test_iterators.py](tests/test_iterators.py)
- [tests/test_train.py](tests/test_train.py)
- [train.py](train.py)

</details>



## Purpose and Scope

This page documents Fairseq's core training system, which provides a unified framework for training sequence-to-sequence models across various tasks. It covers the primary training loop, model optimization, checkpointing, and distributed training capabilities. For information about specific model architectures, see [Model Architectures](#3), for data processing see [Tasks and Datasets](#2.1), and for text generation capabilities see [Generation and Inference](#4).

## Overview

The Core Training System in Fairseq is designed to handle the complexities of modern neural network training while providing a clean abstraction for researchers. It enables efficient training across multiple GPUs and nodes, supports mixed-precision optimization, and provides extensive checkpointing functionality for experiment reproducibility.

```mermaid
flowchart TD
    subgraph "Core Training System"
        Trainer["Trainer Class"]
        Task["FairseqTask"]
        Optimizer["Optimization Framework"]
        Checkpoint["Checkpointing System"]
        Iterator["Batch Iterators"]
        
        CLI["fairseq-train CLI"]
        CLI --> Trainer
        
        Trainer --> Task
        Trainer --> Optimizer
        Trainer --> Checkpoint
        Task --> Iterator
        Trainer --> Iterator
    end
    
    subgraph "Models"
        Model["BaseFairseqModel"]
        DistributedModel["DistributedFairseqModel"]
        
        Model --> DistributedModel
        Trainer --> Model
    end
    
    subgraph "Data"
        Dataset["FairseqDataset"]
        Task --> Dataset
        Iterator --> Dataset
    end
    
    subgraph "Configuration"
        Config["Configuration (dataclasses)"]
        CLI --> Config
        Config --> Trainer
        Config --> Task
        Config --> Model
        Config --> Optimizer
    end
```

Sources:
- [fairseq/trainer.py:36-174](fairseq/trainer.py:36-174)
- [fairseq_cli/train.py:44-150](fairseq_cli/train.py:44-150)
- [fairseq/tasks/fairseq_task.py:50-65](fairseq/tasks/fairseq_task.py:50-65)

## The Trainer Class

The `Trainer` class is the central component of Fairseq's training system, orchestrating the interactions between models, tasks, optimizers, and data.

```mermaid
classDiagram
    class Trainer {
        +__init__(cfg, task, model, criterion, quantizer)
        +train_step(samples)
        +valid_step(samples)
        +get_train_iterator(epoch)
        +get_valid_iterator(subset)
        +optimizer
        +lr_scheduler
        +save_checkpoint(filename, extra_state)
        +load_checkpoint(filename, reset_optimizer, reset_lr_scheduler)
    }
    
    Trainer --> FairseqTask: task
    Trainer --> BaseFairseqModel: model
    Trainer --> FairseqCriterion: criterion
    Trainer --> Optimizer: optimizer
    Trainer --> LRScheduler: lr_scheduler
    Trainer --> EMA: model_ema
```

The `Trainer` class handles:

1. **Device management**: Placing models and data on the appropriate device (CPU, GPU, TPU)
2. **Optimization**: Coordinating optimization steps with support for various precision types (FP32, FP16, BF16)
3. **Distributed training**: Supporting multi-GPU and multi-node configurations
4. **Checkpointing**: Saving and loading model states for resumable training
5. **Training loop**: Performing forward and backward passes, gradient accumulation, and updates

Key methods include:

- `train_step()`: Performs a single training step (forward, backward, optimize)
- `valid_step()`: Performs a validation step
- `save_checkpoint()` / `load_checkpoint()`: Handles model persistence
- `get_train_iterator()` / `get_valid_iterator()`: Manages data iteration

Sources:
- [fairseq/trainer.py:36-174](fairseq/trainer.py:36-174)
- [fairseq/trainer.py:796-887](fairseq/trainer.py:796-887)

## Training Workflow

The main training workflow follows a standard epoch-based training pattern with several Fairseq-specific enhancements:

```mermaid
flowchart TD
    Start([Start Training]) --> LoadTask["Setup Task"]
    LoadTask --> BuildModel["Build Model"]
    BuildModel --> BuildCriterion["Build Criterion"]
    BuildCriterion --> InitTrainer["Initialize Trainer"]
    InitTrainer --> LoadCheckpoint["Load Checkpoint (if resuming)"]
    
    LoadCheckpoint --> TrainingLoop["Training Loop"]
    
    subgraph "Per Epoch"
        TrainingLoop --> EpochStart["Begin Epoch"]
        EpochStart --> NextIterator["Get Epoch Iterator"]
        NextIterator --> BatchLoop["Batch Processing Loop"]
        
        subgraph "Per Batch Group"
            BatchLoop --> SampleBatch["Get Batch Samples"]
            SampleBatch --> TrainStep["trainer.train_step()"]
            TrainStep --> LogMetrics["Log Metrics"]
            LogMetrics --> CheckValidation["Check for Validation"]
            
            CheckValidation -->|Yes| Validate["Validate on Dev Set"]
            Validate --> SaveCheckpoint["Save Checkpoint"]
            SaveCheckpoint --> UpdateLR["Update Learning Rate"]
            
            CheckValidation -->|No| NextBatch["Next Batch"]
            UpdateLR --> NextBatch
            NextBatch --> BatchEnd{{"End of Batches?"}}
            BatchEnd -->|No| SampleBatch
            BatchEnd -->|Yes| EndEpoch["End of Epoch"]
        end
        
        EndEpoch --> CheckMaxEpoch{{"Max Epochs Reached?"}}
        CheckMaxEpoch -->|No| EpochStart
        CheckMaxEpoch -->|Yes| EndTraining["End Training"]
    end
```

The training loop has several notable features:

1. **Gradient accumulation**: Multiple batches can contribute to a single parameter update
2. **Checkpointing**: Automatic saving based on configurable criteria (intervals, best metric)
3. **Validation-based early stopping**: Training can terminate based on validation performance
4. **Learning rate scheduling**: Dynamic adjustment of learning rates during training
5. **Distributed synchronization**: Coordinating updates across multiple GPUs/nodes

Sources:
- [fairseq_cli/train.py:194-220](fairseq_cli/train.py:194-220)
- [fairseq_cli/train.py:260-359](fairseq_cli/train.py:260-359)

## Batch Iteration System

The data iteration system is built around several key iterator classes that handle batching, sharding, and epoch management:

```mermaid
classDiagram
    class EpochBatchIterating {
        <<interface>>
        +next_epoch_itr(shuffle, fix_batches_to_gpus)
        +end_of_epoch()
        +iterations_in_epoch
        +state_dict()
        +load_state_dict()
    }
    
    class EpochBatchIterator {
        +dataset
        +batch_sampler
        +num_workers
        +seed
        +num_shards
        +shard_id
        +__iter__()
    }
    
    class CountingIterator {
        +iterable
        +n
        +total
        +has_next()
        +skip(n)
        +take(n)
    }
    
    class GroupedIterator {
        +iterable
        +chunk_size
        +__iter__()
    }
    
    class ShardedIterator {
        +iterable
        +num_shards
        +shard_id
        +__iter__()
    }
    
    EpochBatchIterating <|-- EpochBatchIterator
    EpochBatchIterator --> CountingIterator
    CountingIterator --> GroupedIterator
    CountingIterator --> ShardedIterator
```

The batch iteration system provides:

1. **Efficient batching**: Creating batches based on size constraints and padding
2. **Sharding for distributed training**: Distributing batches across GPUs
3. **Epoch state tracking**: Managing progress through the dataset
4. **Resume capability**: Continuing from the exact position in previous training runs
5. **Dynamic ordering**: Sorting by length, shuffling, and other ordering strategies

Sources:
- [fairseq/data/iterators.py:28-84](fairseq/data/iterators.py:28-84)
- [fairseq/data/iterators.py:264-347](fairseq/data/iterators.py:264-347)
- [fairseq/tasks/fairseq_task.py:208-340](fairseq/tasks/fairseq_task.py:208-340)

## Distributed Training

Fairseq supports several distributed training backends to enable scaling from single-GPU to multi-node training:

```mermaid
flowchart TD
    subgraph "Distributed Training"
        DDP["PyTorch DistributedDataParallel (ddp_backend=pytorch_ddp)"]
        FSDP["Fully Sharded Data Parallel (ddp_backend=fully_sharded)"]
        SlowMo["SlowMo Distributed Training (ddp_backend=slowmo)"]
        Legacy["Legacy DDP (ddp_backend=legacy_ddp)"]
        
        DistributedFairseqModel --> DDP
        DistributedFairseqModel --> FSDP
        DistributedFairseqModel --> SlowMo
        DistributedFairseqModel --> Legacy
    end
    
    Trainer --> DistributedFairseqModel
    DistributedFairseqModel --> BaseFairseqModel
    
    subgraph "Communication Hooks"
        FP16Hook["FP16 Compression Hook"]
        DDP --> FP16Hook
    end
    
    subgraph "Optimizer Sharding"
        ZeRO["ZeRO Optimizer Sharding"]
        Trainer --> ZeRO
    end
```

The distributed training system includes:

1. **Multiple backends**: Support for PyTorch DDP, FSDP, SlowMo, and legacy implementations
2. **Communication optimization**: FP16 compression hooks to reduce bandwidth requirements
3. **Memory optimization**: Sharded optimizer states and gradients
4. **Gradient synchronization**: Automatic all-reduce operations for parameter updates
5. **Fault tolerance**: Timeout detection for hanging workers

The choice of distributed backend is controlled through the `--ddp-backend` option, with different backends offering various trade-offs in terms of memory usage, communication overhead, and convergence properties.

Sources:
- [fairseq/models/distributed_fairseq_model.py:35-147](fairseq/models/distributed_fairseq_model.py:35-147)
- [fairseq/dataclass/configs.py:256-345](fairseq/dataclass/configs.py:256-345)

## Checkpointing System

The checkpointing system allows saving and restoring training state, enabling experiment resumability and model sharing:

```mermaid
flowchart TD
    subgraph "Checkpoint Saving"
        SaveDecision["Decide to Save Checkpoint"]
        CollectState["Collect State Dictionary"]
        ConsolidateOptimizer["Consolidate Optimizer State"]
        WriteToFile["Write to File"]
        
        SaveDecision --> CollectState
        CollectState --> ConsolidateOptimizer
        ConsolidateOptimizer --> WriteToFile
    end
    
    subgraph "Checkpoint Loading"
        LoadFile["Load Checkpoint File"]
        RestoreModel["Restore Model Parameters"]
        RestoreOptimizer["Restore Optimizer State"]
        RestoreTraining["Restore Training State"]
        
        LoadFile --> RestoreModel
        RestoreModel --> RestoreOptimizer
        RestoreOptimizer --> RestoreTraining
    end
    
    subgraph "Checkpoint Contents"
        state["State Dict:
        - model
        - criterion
        - optimizer_history
        - extra_state
          - train_iterator
          - metrics
          - previous_training_time"]
    end
    
    CollectState --> state
    state --> RestoreModel
```

Checkpoints include:

1. **Model parameters**: The trained weights of the model
2. **Optimizer state**: The state of the optimizer for resuming training
3. **Training state**: Epoch, iteration, and other training loop state
4. **Task-specific data**: Any task-specific state needed for resuming
5. **Metrics history**: Record of previous performance metrics

Fairseq supports several checkpoint saving strategies:

- Regular interval checkpoints (epoch-based or update-based)
- Best model checkpoints (based on validation metrics)
- Last checkpoint for resumability
- Sharded checkpoints for very large models

Sources:
- [fairseq/checkpoint_utils.py:35-205](fairseq/checkpoint_utils.py:35-205)
- [fairseq/checkpoint_utils.py:208-304](fairseq/checkpoint_utils.py:208-304)
- [fairseq/trainer.py:401-444](fairseq/trainer.py:401-444)
- [fairseq/trainer.py:447-463](fairseq/trainer.py:447-463)

## Optimization Framework

Fairseq's optimization framework provides flexible configuration of training optimization:

```mermaid
flowchart TD
    subgraph "Optimizer Types"
        Adam["Adam / AdamW"]
        SGD["SGD / Nesterov"]
        Adafactor["Adafactor"]
        LAMB["LAMB"]
        Adadelta["Adadelta"]
    end
    
    subgraph "Precision Wrappers"
        FP32["FP32 Optimizer"]
        FP16["FP16 Optimizer"]
        BF16["BF16 Optimizer"]
        AMP["AMP Optimizer"]
    end
    
    subgraph "LR Schedulers"
        Polynomial["Polynomial Decay"]
        Cosine["Cosine Schedule"]
        Inverse["Inverse Sqrt"]
        ReduceOnPlateau["Reduce on Plateau"]
        TriangularLR["Triangular LR"]
    end
    
    Trainer --> BaseOptimizer
    BaseOptimizer --> Adam
    BaseOptimizer --> SGD
    BaseOptimizer --> Adafactor
    BaseOptimizer --> LAMB
    BaseOptimizer --> Adadelta
    
    Trainer --> FP32
    Trainer --> FP16
    Trainer --> BF16
    Trainer --> AMP
    
    FP32 --> BaseOptimizer
    FP16 --> BaseOptimizer
    BF16 --> BaseOptimizer
    AMP --> BaseOptimizer
    
    LRScheduler --> Polynomial
    LRScheduler --> Cosine
    LRScheduler --> Inverse
    LRScheduler --> ReduceOnPlateau
    LRScheduler --> TriangularLR
    
    Trainer --> LRScheduler
```

Key features of the optimization framework:

1. **Flexible optimizer selection**: Support for standard and custom optimizers
2. **Mixed precision training**: FP16, BF16, and AMP (Automatic Mixed Precision) training
3. **Learning rate scheduling**: Various schedules for learning rate adjustment
4. **Gradient clipping**: Automatic gradient value and norm clipping
5. **Gradient accumulation**: Simulating larger batch sizes on limited hardware

The optimization components are built during the `_build_optimizer` method of the Trainer class, which combines the base optimizer with appropriate precision wrappers based on the configuration.

| Feature | Option | Description |
|---------|--------|-------------|
| FP16 Training | `--fp16` | Enable FP16 training |
| Memory-efficient FP16 | `--memory-efficient-fp16` | More memory-efficient but potentially slower FP16 implementation |
| BF16 Training | `--bf16` | Enable BFloat16 training (requires hardware support) |
| AMP Training | `--amp` | Use Automatic Mixed Precision |
| Gradient Clipping | `--clip-norm` | Clip gradient norm to specified value |
| Learning Rate | `--lr` | Initial learning rate |
| Optimizer | `--optimizer` | Optimizer type (adam, sgd, etc.) |
| LR Scheduler | `--lr-scheduler` | Learning rate scheduler type |

Sources:
- [fairseq/trainer.py:289-382](fairseq/trainer.py:289-382)
- [fairseq/dataclass/configs.py:728-835](fairseq/dataclass/configs.py:728-835)

## Training Loop Implementation

The actual training loop is implemented across several components, with the main loop in `fairseq_cli/train.py` and the individual training steps in the `Trainer` class:

```mermaid
sequenceDiagram
    participant CLI as fairseq_cli/train.py
    participant Trainer as Trainer
    participant Task as FairseqTask
    participant Model as Model
    participant Criterion as Criterion
    participant Iterator as EpochBatchIterator
    
    CLI->>Task: setup_task(cfg)
    CLI->>Model: task.build_model(cfg.model)
    CLI->>Criterion: task.build_criterion(cfg.criterion)
    CLI->>Trainer: Trainer(cfg, task, model, criterion)
    CLI->>+CLI: train(cfg, trainer, task, epoch_itr)
    
    loop For each batch
        CLI->>Iterator: next_batch = next(itr)
        CLI->>+Trainer: log_output = train_step(next_batch)
        Trainer->>Task: train_step(sample, model, criterion, optimizer)
        Task->>Model: forward(sample)
        Model-->>Task: model_output
        Task->>Criterion: criterion(model_output, sample)
        Criterion-->>Task: loss, sample_size, logging_output
        Task-->>Trainer: loss, sample_size, logging_output
        Trainer->>Trainer: backward(loss)
        Trainer->>Trainer: optimizer.step()
        Trainer-->>-CLI: logging_output
        
        CLI->>CLI: log_metrics()
    end
    
    CLI->>CLI: validate_and_save(cfg, trainer, task, epoch_itr, valid_subsets, end_of_epoch)
    CLI->>Trainer: valid_step(sample)
    CLI->>Trainer: save_checkpoint(filename, extra_state)
    CLI->>-CLI: End of epoch
```

The train step process in detail:

1. **Preparation**: Zero gradients, switch model to train mode
2. **Forward pass**: Run the model through the task's `train_step` method
3. **Backward pass**: Compute gradients with respect to the loss
4. **Optimization**: Update parameters based on gradients
5. **Logging**: Record metrics for monitoring

This loop incorporates several advanced features:

- **Gradient accumulation**: Multiple forward/backward passes before one optimizer step
- **Mixed precision training**: Automatic loss scaling and conversion
- **Distributed synchronization**: All-reduce for gradients in distributed setting
- **OOM handling**: Recovery from out-of-memory conditions
- **EMA (Exponential Moving Average)**: Maintaining smoothed parameter values

Sources:
- [fairseq_cli/train.py:260-359](fairseq_cli/train.py:260-359)
- [fairseq/trainer.py:796-887](fairseq/trainer.py:796-887)

## Configuration System

The training system's behavior is controlled through a comprehensive configuration system based on Python dataclasses:

```mermaid
flowchart TD
    CLI["Command Line Arguments"] --> Parser["Argument Parser"]
    Parser --> OmegaConf["OmegaConf / DictConfig"]
    
    subgraph "Configuration Classes"
        FairseqDataclass["FairseqDataclass"]
        CommonConfig["CommonConfig"]
        DistributedTrainingConfig["DistributedTrainingConfig"]
        OptimizationConfig["OptimizationConfig"]
        CheckpointConfig["CheckpointConfig"]
        DatasetConfig["DatasetConfig"]
        
        FairseqDataclass --> CommonConfig
        FairseqDataclass --> DistributedTrainingConfig
        FairseqDataclass --> OptimizationConfig
        FairseqDataclass --> CheckpointConfig
        FairseqDataclass --> DatasetConfig
    end
    
    OmegaConf --> CommonConfig
    OmegaConf --> DistributedTrainingConfig
    OmegaConf --> OptimizationConfig
    OmegaConf --> CheckpointConfig
    OmegaConf --> DatasetConfig
    
    CommonConfig --> Trainer
    DistributedTrainingConfig --> Trainer
    OptimizationConfig --> Trainer
    CheckpointConfig --> Trainer
    DatasetConfig --> Trainer
```

Configuration functionality includes:

1. **Dataclass-based configuration**: Structured configuration with type hints
2. **Command-line argument parsing**: Automatic conversion from CLI args to config
3. **Configuration validation**: Type checking and validation
4. **Nested configuration**: Hierarchical organization of settings
5. **Registry-based extensions**: Dynamic registration of components

The configuration flows from command-line arguments through the argument parser, which populates dataclass instances that are then passed to the various components of the training system.

Sources:
- [fairseq/options.py:37-46](fairseq/options.py:37-46)
- [fairseq/options.py:88-225](fairseq/options.py:88-225)
- [fairseq/dataclass/configs.py:27-97](fairseq/dataclass/configs.py:27-97)

## Getting Started with Fairseq Training

Here's a typical workflow for training a model with Fairseq:

1. **Prepare data**:
   ```bash
   fairseq-preprocess --source-lang src --target-lang tgt \
       --trainpref $DATA_DIR/train --validpref $DATA_DIR/valid \
       --destdir data-bin/dataset
   ```

2. **Train model**:
   ```bash
   fairseq-train data-bin/dataset \
       --arch transformer --share-decoder-input-output-embed \
       --optimizer adam --adam-betas '(0.9, 0.98)' --clip-norm 0.0 \
       --lr 5e-4 --lr-scheduler inverse_sqrt --warmup-updates 4000 \
       --dropout 0.3 --weight-decay 0.0001 \
       --criterion label_smoothed_cross_entropy --label-smoothing 0.1 \
       --max-tokens 4096 --fp16 \
       --save-dir checkpoints/transformer
   ```

3. **Resume training** (if needed):
   ```bash
   fairseq-train data-bin/dataset \
       --restore-file checkpoints/transformer/checkpoint_last.pt \
       [same options as above]
   ```

4. **Generate with trained model**:
   ```bash
   fairseq-generate data-bin/dataset \
       --path checkpoints/transformer/checkpoint_best.pt \
       --batch-size 128 --beam 5
   ```

The core training system handles all the complexity of distributed training, mixed precision, checkpointing, and optimization, allowing users to focus on model architecture and hyperparameter selection.

Sources:
- [fairseq_cli/train.py:44-81](fairseq_cli/train.py:44-81)
- [fairseq_cli/train.py:147-171](fairseq_cli/train.py:147-171)

---

# Page: Tasks and Datasets

# Tasks and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairseq/checkpoint_utils.py](fairseq/checkpoint_utils.py)
- [fairseq/data/__init__.py](fairseq/data/__init__.py)
- [fairseq/data/data_utils.py](fairseq/data/data_utils.py)
- [fairseq/data/fairseq_dataset.py](fairseq/data/fairseq_dataset.py)
- [fairseq/data/indexed_dataset.py](fairseq/data/indexed_dataset.py)
- [fairseq/data/iterators.py](fairseq/data/iterators.py)
- [fairseq/data/language_pair_dataset.py](fairseq/data/language_pair_dataset.py)
- [fairseq/data/monolingual_dataset.py](fairseq/data/monolingual_dataset.py)
- [fairseq/data/token_block_dataset.py](fairseq/data/token_block_dataset.py)
- [fairseq/options.py](fairseq/options.py)
- [fairseq/tasks/cross_lingual_lm.py](fairseq/tasks/cross_lingual_lm.py)
- [fairseq/tasks/fairseq_task.py](fairseq/tasks/fairseq_task.py)
- [fairseq/tasks/language_modeling.py](fairseq/tasks/language_modeling.py)
- [fairseq/tasks/multilingual_translation.py](fairseq/tasks/multilingual_translation.py)
- [fairseq/tasks/semisupervised_translation.py](fairseq/tasks/semisupervised_translation.py)
- [fairseq/tasks/translation.py](fairseq/tasks/translation.py)
- [fairseq/trainer.py](fairseq/trainer.py)
- [fairseq/utils.py](fairseq/utils.py)
- [tests/test_iterators.py](tests/test_iterators.py)
- [tests/test_token_block_dataset.py](tests/test_token_block_dataset.py)
- [tests/test_train.py](tests/test_train.py)
- [train.py](train.py)

</details>



This page describes how data is represented and processed in Fairseq through the Task and Dataset abstractions. These core components form the backbone of Fairseq's data handling pipeline, enabling it to support various NLP tasks while maintaining a consistent training and evaluation interface.

For information about model architectures, see [Model Architectures](#3), and for information about the preprocessing pipeline, see [Dictionary and Preprocessing](#2.2).

## Key Abstractions Overview

Fairseq's data handling is structured around two primary abstractions:

1. **FairseqTask**: Defines a specific NLP task (e.g., translation, language modeling) and manages datasets, dictionaries, and task-specific behavior.
2. **FairseqDataset**: Provides a consistent interface for accessing and batching data, with specialized implementations for different data formats and requirements.

These abstractions enable Fairseq to support diverse tasks while maintaining a unified training loop.

```mermaid
flowchart TD
    subgraph "Task Layer"
        FT["FairseqTask"] --> TT["TranslationTask"]
        FT --> LMT["LanguageModelingTask"]
        FT --> MT["MultilingualTranslationTask"]
    end
    
    subgraph "Dataset Layer"
        FD["FairseqDataset"] --> LPD["LanguagePairDataset"]
        FD --> MD["MonolingualDataset"]
        FD --> TBD["TokenBlockDataset"]
    end
    
    subgraph "Training System"
        Trainer["Trainer"]
    end
    
    TT --> LPD
    LMT --> MD
    LMT --> TBD
    MT --> LPD
    
    Trainer --> FT
```

Sources: [fairseq/tasks/fairseq_task.py:50-80](). [fairseq/data/fairseq_dataset.py:35-44](). [fairseq/data/__init__.py:1-137]().

## FairseqTask Abstraction

The `FairseqTask` class serves as the central abstraction for defining NLP tasks in Fairseq. It manages datasets, dictionaries, and provides methods for building models, criteria, and generators specific to a particular task.

### Task Registration and Lifecycle

Tasks in Fairseq follow a registry pattern, where each task implementation registers itself using the `@register_task` decorator, allowing for dynamic task loading based on configuration.

```mermaid
flowchart LR
    subgraph "Task Registration"
        TR["@register_task decorator"]
        TR --> TASK_REGISTRY["TASK_REGISTRY"]
    end
    
    subgraph "Task Setup"
        CLI["CLI Arguments"] --> SA["setup_task()"]
        SA --> TC["Task Constructor"]
    end
    
    subgraph "Task Lifecycle"
        LDS["load_dataset()"] --> DS["datasets"]
        BM["build_model()"] --> M["Model"]
        GBI["get_batch_iterator()"] --> BI["EpochBatchIterator"]
    end
    
    TASK_REGISTRY --> SA
    TC --> LDS
    TC --> BM
    TC --> GBI
```

Sources: [fairseq/tasks/fairseq_task.py:122-129](). [fairseq/tasks/translation.py:268-321](). [fairseq/tasks/language_modeling.py:109-188]().

### Core Task Methods

The `FairseqTask` class defines several key methods that form the interface between the training system and the underlying datasets:

1. **`load_dataset(split, **kwargs)`**: Loads a dataset for a specific split (train, valid, test)
2. **`get_batch_iterator(dataset, **kwargs)`**: Creates an iterator over batches from a dataset
3. **`build_model(cfg)`**: Constructs a model appropriate for the task
4. **`build_criterion(cfg)`**: Builds the criterion (loss function) for the task
5. **`build_generator(**kwargs)`**: Creates a generator for model inference

These methods provide a flexible interface that allows task-specific implementations while maintaining a consistent API for the training system.

Sources: [fairseq/tasks/fairseq_task.py:133-167](). [fairseq/tasks/fairseq_task.py:208-267](). [fairseq/tasks/fairseq_task.py:342-405]().

## Dataset Abstractions

Fairseq provides a rich hierarchy of dataset classes that handle different data formats and requirements. All dataset classes inherit from `FairseqDataset`, which extends PyTorch's `Dataset` class with additional functionality for batching, prefetching, and other operations.

### FairseqDataset Interface

The `FairseqDataset` class defines the core interface implemented by all Fairseq dataset classes:

```python
class FairseqDataset(torch.utils.data.Dataset, EpochListening):
    def __getitem__(self, index):  # Get a single sample
        raise NotImplementedError
        
    def __len__(self):  # Number of samples in the dataset
        raise NotImplementedError
        
    def collater(self, samples):  # Merge samples into a batch
        raise NotImplementedError
        
    def size(self, index):  # Size of a sample (for filtering)
        raise NotImplementedError
        
    def num_tokens(self, index):  # Number of tokens in a sample (for batching)
        raise NotImplementedError
        
    def ordered_indices(self):  # Order for batching (e.g., by length)
        return np.arange(len(self), dtype=np.int64)
```

Sources: [fairseq/data/fairseq_dataset.py:35-85]().

### Dataset Hierarchy

Fairseq includes various dataset implementations for different data formats and tasks. Here's a diagram showing the key dataset classes and their relationships:

```mermaid
classDiagram
    class FairseqDataset {
        +__getitem__(index)
        +__len__()
        +collater(samples)
        +size(index)
        +num_tokens(index)
        +ordered_indices()
    }
    
    class BaseWrapperDataset {
        +dataset
    }
    
    class LanguagePairDataset {
        +src_dataset
        +tgt_dataset
        +src_sizes
        +tgt_sizes
        +collater()
    }
    
    class MonolingualDataset {
        +dataset
        +sizes
        +vocab
        +collater()
    }
    
    class TokenBlockDataset {
        +dataset
        +block_size
        +break_mode
    }
    
    FairseqDataset <|-- BaseWrapperDataset
    FairseqDataset <|-- LanguagePairDataset
    FairseqDataset <|-- MonolingualDataset
    FairseqDataset <|-- TokenBlockDataset
```

Sources: [fairseq/data/__init__.py:7-137](). [fairseq/data/language_pair_dataset.py:16-60](). [fairseq/data/monolingual_dataset.py:60-103](). [fairseq/data/token_block_dataset.py:13-35]().

### Key Dataset Implementations

#### LanguagePairDataset

Used for translation tasks, storing parallel text in source and target languages:

```python
class LanguagePairDataset(FairseqDataset):
    def __init__(self, src_dataset, src_sizes, src_dict, 
                 tgt_dataset=None, tgt_sizes=None, tgt_dict=None, ...):
        # ...
```

This dataset handles parallel data and provides batches of source and target sequences.

Sources: [fairseq/data/language_pair_dataset.py:130-193]().

#### TokenBlockDataset

Used for language modeling tasks, dividing token sequences into blocks of specified size:

```python
class TokenBlockDataset(FairseqDataset):
    def __init__(self, dataset, sizes, block_size, pad, eos, 
                 break_mode=None, include_targets=False, ...):
        # ...
```

This dataset supports different modes for splitting sequences into blocks (e.g., complete sentences, fixed size).

Sources: [fairseq/data/token_block_dataset.py:36-83]().

#### MonolingualDataset

Used for language modeling and other single-language tasks:

```python
class MonolingualDataset(FairseqDataset):
    def __init__(self, dataset, sizes, src_vocab, tgt_vocab=None, 
                 add_eos_for_other_targets=False, shuffle=True, ...):
        # ...
```

This dataset handles monolingual data and can generate different target types (future, past, self) for different language modeling objectives.

Sources: [fairseq/data/monolingual_dataset.py:60-111]().

## Data Processing Pipeline

Fairseq's data processing pipeline transforms raw text data into batches for model training and evaluation. The pipeline involves several stages, from raw text to indexed datasets to batched data.

```mermaid
flowchart LR
    subgraph "Raw Data"
        RT["Raw Text Files"]
    end
    
    subgraph "Preprocessing"
        PP["fairseq-preprocess"]
        DICT["Dictionary Building"]
        BIN["Binarization"]
    end
    
    subgraph "Dataset Loading"
        IDX["Indexed Datasets"]
        LPD["LanguagePairDataset"]
        TBD["TokenBlockDataset"]
    end
    
    subgraph "Batch Iteration"
        OI["ordered_indices()"]
        BS["Batch Sampling"]
        COLL["collater()"]
        EBI["EpochBatchIterator"]
    end
    
    RT --> PP
    PP --> DICT
    PP --> BIN
    BIN --> IDX
    IDX --> LPD
    IDX --> TBD
    LPD --> OI
    TBD --> OI
    OI --> BS
    BS --> EBI
    EBI --> COLL
```

Sources: [fairseq/tasks/fairseq_task.py:208-340](). [fairseq/data/indexed_dataset.py:62-106](). [fairseq/data/data_utils.py:283-370]().

### From Raw Data to Indexed Datasets

Fairseq uses indexed datasets to efficiently store and access tokenized data:

1. **Raw Text Files**: Source and target language files in plain text
2. **Preprocessing**: Text tokenization and vocabulary building with `fairseq-preprocess`
3. **Binarization**: Conversion to binary format for efficient access
4. **Indexed Datasets**: Fast-access binary datasets (MMapIndexedDataset, IndexedDataset, etc.)

The `load_indexed_dataset` function loads these binary datasets for use in tasks:

```python
def load_indexed_dataset(path, dictionary=None, dataset_impl=None, combine=False, default="cached"):
    # Loads binary datasets for efficient access
    # ...
```

Sources: [fairseq/data/data_utils.py:74-124](). [fairseq/data/indexed_dataset.py:77-93]().

### Task Dataset Loading

Tasks use the indexed datasets to create task-specific dataset objects. For example, `TranslationTask` loads parallel datasets:

```python
def load_langpair_dataset(data_path, split, src, src_dict, tgt, tgt_dict, combine, dataset_impl, ...):
    # Loads source and target datasets for translation
    # ...
```

The `load_dataset` method in each task implementation handles the specifics of dataset creation for that task.

Sources: [fairseq/tasks/translation.py:40-171](). [fairseq/tasks/language_modeling.py:200-267]().

## Batch Iteration and Sampling

Fairseq uses a sophisticated batch iteration system to efficiently iterate over datasets during training and evaluation.

### EpochBatchIterator

The `EpochBatchIterator` class is the primary batch iterator in Fairseq, handling:

1. **Batch Sampling**: Creating batches from datasets based on size constraints
2. **Sharding**: Distributing batches across GPUs in distributed training
3. **Shuffling**: Randomizing batches between epochs
4. **State Management**: Tracking iteration state for checkpoint/resume

```python
class EpochBatchIterator(EpochBatchIterating):
    def __init__(self, dataset, collate_fn, batch_sampler, seed=1, num_shards=1, shard_id=0, ...):
        # ...
```

Sources: [fairseq/data/iterators.py:264-531]().

### Batch Construction

Batches are constructed using the `batch_by_size` function, which groups samples based on token count or sentence count constraints:

```python
def batch_by_size(indices, num_tokens_fn, num_tokens_vec=None, max_tokens=None, 
                  max_sentences=None, required_batch_size_multiple=1, ...):
    # Creates batches optimized for efficiency and memory constraints
    # ...
```

The batch construction process is highly optimized using Cython implementations for performance.

Sources: [fairseq/data/data_utils.py:283-370]().

### Collation

Dataset-specific `collater` methods combine individual samples into batches suitable for model processing:

```python
def collate(samples, pad_idx, eos_idx, left_pad_source=True, left_pad_target=False, ...):
    # Combines individual samples into a batch
    # ...
```

For example, the `LanguagePairDataset` collater creates batches with source and target sequences properly padded and sorted.

Sources: [fairseq/data/language_pair_dataset.py:16-128]().

## Task Examples

Let's look at concrete task implementations to understand how these abstractions are used in practice.

### Translation Task

The `TranslationTask` handles machine translation between language pairs:

```python
@register_task("translation", dataclass=TranslationConfig)
class TranslationTask(FairseqTask):
    def __init__(self, cfg, src_dict, tgt_dict):
        super().__init__(cfg)
        self.src_dict = src_dict
        self.tgt_dict = tgt_dict
        
    def load_dataset(self, split, epoch=1, combine=False, **kwargs):
        # Loads parallel data for source and target languages
        # ...
```

It uses `LanguagePairDataset` to store source and target sequences and handles the specifics of translation training and inference.

Sources: [fairseq/tasks/translation.py:268-356]().

### Language Modeling Task

The `LanguageModelingTask` handles language modeling tasks:

```python
@register_task("language_modeling", dataclass=LanguageModelingConfig)
class LanguageModelingTask(LegacyFairseqTask):
    def __init__(self, args, dictionary, output_dictionary=None, targets=None):
        super().__init__(args)
        self.dictionary = dictionary
        self.output_dictionary = output_dictionary or dictionary
        # ...
        
    def load_dataset(self, split, epoch=1, combine=False, **kwargs):
        # Loads monolingual data, applies tokenization and blocking
        # ...
```

It uses `TokenBlockDataset` to split text into blocks and `MonolingualDataset` to handle different language modeling targets.

Sources: [fairseq/tasks/language_modeling.py:109-267]().

### Multilingual Translation Task

For more complex scenarios, Fairseq provides tasks like `MultilingualTranslationTask`:

```python
@register_task("multilingual_translation")
class MultilingualTranslationTask(LegacyFairseqTask):
    def __init__(self, args, dicts, training):
        super().__init__(args)
        self.dicts = dicts
        self.training = training
        self.lang_pairs = args.lang_pairs
        # ...
```

This task handles translation between multiple language pairs within a single model.

Sources: [fairseq/tasks/multilingual_translation.py:41-120]().

## Trainer-Task-Dataset Integration

To understand how Tasks and Datasets integrate with the training system, let's examine the flow from the Trainer to Tasks and Datasets:

```mermaid
sequenceDiagram
    participant Trainer
    participant Task as FairseqTask
    participant Dataset as Dataset
    participant Iterator as EpochBatchIterator
    
    Trainer->>Task: get_train_iterator(epoch)
    Task->>Task: load_dataset(train_subset)
    Task->>Dataset: Dataset creation
    Task->>Iterator: get_batch_iterator(dataset)
    Iterator->>Dataset: ordered_indices()
    Iterator->>Iterator: batch_by_size()
    Iterator-->>Task: EpochBatchIterator
    Task-->>Trainer: EpochBatchIterator
    
    loop For each batch
        Trainer->>Iterator: next_batch = next(iterator)
        Iterator->>Dataset: collater(samples)
        Dataset-->>Iterator: batch
        Iterator-->>Trainer: batch
        Trainer->>Task: train_step(batch)
    end
```

Sources: [fairseq/trainer.py:693-737](). [fairseq/tasks/fairseq_task.py:208-340](). [fairseq/data/iterators.py:393-425]().

## Configuration System

Fairseq's data handling is highly configurable through command-line arguments. The key configuration classes include:

- **DatasetConfig**: Controls dataset behavior (max tokens, batch size, etc.)
- **TranslationConfig**: Specific settings for translation tasks
- **LanguageModelingConfig**: Specific settings for language modeling tasks

Example configuration parameters for datasets:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--max-tokens` | Maximum tokens per batch | - |
| `--batch-size` | Number of sentences per batch | - |
| `--required-batch-size-multiple` | Batch size multiple | 1 |
| `--dataset-impl` | Implementation type (mmap, cached, etc.) | mmap |
| `--tokens-per-sample` | Max tokens per sample (for LM) | 1024 |
| `--sample-break-mode` | How to break samples (none, complete, eos) | none |

Sources: [fairseq/options.py:312-316](). [fairseq/tasks/translation.py:174-266](). [fairseq/tasks/language_modeling.py:41-107]().

## Summary

Fairseq's Task and Dataset abstractions provide a flexible and efficient framework for handling diverse NLP data and tasks:

1. **Tasks** define specific NLP objectives, manage datasets, and provide task-specific methods
2. **Datasets** provide data access and batching functionality with specialized implementations
3. **Data Processing** transforms raw text into optimized binary formats for efficient access
4. **Batch Iteration** handles efficient sampling and collation of data for training

This modular design allows researchers to implement new tasks and datasets while leveraging Fairseq's optimized data pipeline and training infrastructure.

---

# Page: Dictionary and Preprocessing

# Dictionary and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairseq/binarizer.py](fairseq/binarizer.py)
- [fairseq/data/dictionary.py](fairseq/data/dictionary.py)
- [fairseq/data/lm_context_window_dataset.py](fairseq/data/lm_context_window_dataset.py)
- [fairseq/file_chunker_utils.py](fairseq/file_chunker_utils.py)
- [fairseq_cli/preprocess.py](fairseq_cli/preprocess.py)
- [tests/test_binarizer.py](tests/test_binarizer.py)
- [tests/test_dictionary.py](tests/test_dictionary.py)
- [tests/test_file_chunker_utils.py](tests/test_file_chunker_utils.py)
- [tests/test_huffman.py](tests/test_huffman.py)
- [tests/test_lm_context_window.py](tests/test_lm_context_window.py)

</details>



This document explains Fairseq's dictionary management and data preprocessing systems, which convert raw text into numerical formats suitable for model training. These components are fundamental building blocks that transform raw text data into tensors that can be efficiently processed by neural network models.

## Core Concepts

The data preprocessing pipeline in Fairseq consists of two main components:

1. **Dictionary** - Maps tokens (words/subwords) to integer IDs and manages special tokens
2. **Preprocessing Tools** - Converts raw text to binarized data using dictionaries

Together, these systems create the bridge between human-readable text and the numerical representations required by neural networks.

```mermaid
flowchart LR
    A["Raw Text Files"] --> B["fairseq-preprocess"]
    B --> C["Dictionary Creation"]
    B --> D["Binarization"]
    C --> E["Dictionary Files (.txt)"]
    D --> F["Binarized Datasets (.bin/.idx)"]
    
    E --> G["Model Training/Inference"]
    F --> G
    
    subgraph "Dictionary Operations"
    C --- H["Tokenization"]
    C --- I["Vocabulary Building"]
    C --- J["Dictionary Finalization"]
    end
    
    subgraph "Binarization Operations"
    D --- K["Token to ID Mapping"]
    D --- L["Tensor Creation"]
    D --- M["Dataset Indexing"]
    end
```

Sources: [fairseq/data/dictionary.py:18-183](), [fairseq_cli/preprocess.py:1-9](), [fairseq/binarizer.py:23-63]()

## Dictionary System

The Dictionary system provides a mapping between text tokens and numerical IDs that models can process. It's implemented through the `Dictionary` class in `fairseq/data/dictionary.py`.

### Dictionary Architecture

```mermaid
classDiagram
    class Dictionary {
        +symbols: List[str]
        +count: List[int]
        +indices: Dict[str, int]
        +nspecial: int
        +bos_index: int
        +pad_index: int
        +eos_index: int
        +unk_index: int
        +add_symbol(word, n, overwrite)
        +encode_line(line, tokenizer)
        +string(tensor, bpe_symbol)
        +finalize(threshold, nwords)
    }
    
    class TruncatedDictionary {
        +wrapped_dict: Dictionary
        +length: int
    }
    
    Dictionary <|-- TruncatedDictionary
```

Sources: [fairseq/data/dictionary.py:18-404]()

### Special Tokens

Every Dictionary contains special tokens that serve specific functions:

| Token | Default Symbol | Purpose |
|-------|----------------|---------|
| BOS   | `<s>`          | Beginning of sequence marker |
| EOS   | `</s>`         | End of sequence marker |
| PAD   | `<pad>`        | Padding for batch processing |
| UNK   | `<unk>`        | Unknown token (out-of-vocabulary) |

These special tokens are assigned the first indices in the dictionary (typically 0-3) and are preserved during dictionary finalization.

Sources: [fairseq/data/dictionary.py:21-43]()

### Dictionary Creation

There are several ways to create a dictionary:

1. **Building from text files**:
   ```python
   # Simplified example
   dictionary = Dictionary()
   for word in tokenized_text:
       dictionary.add_symbol(word)
   dictionary.finalize()
   ```

2. **Loading a pre-existing dictionary**:
   ```python
   dictionary = Dictionary.load('dict.txt')
   ```

3. **Using `fairseq-preprocess` CLI**:
   ```bash
   fairseq-preprocess --trainpref $TEXT --destdir $DATABIN --workers 20
   ```

The `Dictionary.add_file_to_dictionary` method is used to add all words from a file to a dictionary, with support for multi-processing to handle large files efficiently.

Sources: [fairseq/data/dictionary.py:217-383](), [fairseq_cli/preprocess.py:79-93]()

### Dictionary Finalization

The `finalize` method sorts tokens by frequency, applies thresholds, and optionally pads the dictionary size to a multiple of a specified factor (important for efficient processing on hardware like NVIDIA Tensor Cores).

```mermaid
flowchart TD
    A["Raw Dictionary"] --> B["Keep Special Tokens"]
    B --> C["Sort Remaining Tokens by Frequency"]
    C --> D["Apply Threshold Cutoff"]
    D --> E["Keep Top N Words"]
    E --> F["Pad Dictionary Size"]
    F --> G["Finalized Dictionary"]
```

Sources: [fairseq/data/dictionary.py:153-200]()

## Preprocessing Pipeline

The preprocessing pipeline converts raw text into binary formats for efficient model training and inference.

### Preprocessing Workflow

```mermaid
flowchart TB
    A["Raw Text Files"] --> B["fairseq-preprocess"]
    B --> C{"Build Dictionary?"}
    C -->|Yes| D["Build Dictionary"]
    C -->|No| E["Load Dictionary"]
    D --> F["Save Dictionary"]
    E --> G["Tokenize & Binarize Data"]
    F --> G
    G --> H["Binary Dataset Files"]
    
    subgraph "Dictionary Building (Task-specific)"
    D --- D1["Dictionary.add_file_to_dictionary()"]
    D1 --- D2["Count Token Frequencies"]
    D2 --- D3["Dictionary.finalize()"]
    end
    
    subgraph "Binarization Process"
    G --- G1["VocabularyDatasetBinarizer"]
    G1 --- G2["FileBinarizer.multiprocess_dataset()"]
    G2 --- G3["Create .bin and .idx Files"]
    end
```

Sources: [fairseq_cli/preprocess.py:277-383](), [fairseq/binarizer.py:83-170]()

### Command-Line Interface

The `fairseq-preprocess` tool provides a unified interface for building dictionaries and binarizing datasets:

```bash
fairseq-preprocess \
    --source-lang src --target-lang tgt \
    --trainpref $TRAIN --validpref $VALID --testpref $TEST \
    --destdir $DATABIN \
    --workers 20 \
    --thresholdsrc 3 --thresholdtgt 3
```

Key parameters include:
- `--source-lang/--target-lang`: Language codes
- `--trainpref/--validpref/--testpref`: Prefixes for data files
- `--srcdict/--tgtdict`: Optional pre-existing dictionaries
- `--joined-dictionary`: Use a single dictionary for both languages
- `--destdir`: Output directory
- `--threshold`: Minimum word frequency to include in dictionary
- `--nwords`: Maximum vocabulary size
- `--workers`: Number of parallel workers

Sources: [fairseq_cli/preprocess.py:386-393]()

## Binarization System

The binarization system converts tokenized text into numerical formats for efficient training. This involves mapping tokens to IDs and creating indexed datasets.

### Binarizer Architecture

```mermaid
classDiagram
    class Binarizer {
        <<abstract>>
        +binarize_line(line, summary)
    }
    
    class VocabularyDatasetBinarizer {
        +dict: Dictionary
        +tokenize: Callable
        +append_eos: bool
        +reverse_order: bool
        +already_numberized: bool
        +binarize_line(line, summary)
    }
    
    class AlignmentDatasetBinarizer {
        +alignment_parser: Callable
        +binarize_line(line, summary)
    }
    
    class FileBinarizer {
        <<static>>
        +multiprocess_dataset(input_file, dataset_impl, binarizer, output_prefix)
        +_binarize_file_chunk(binarizer, filename, offset_start, offset_end, output_prefix)
    }
    
    class BinarizeSummary {
        +num_seq: int
        +replaced: Counter
        +num_tok: int
        +num_replaced: int
        +replaced_percent: float
    }
    
    Binarizer <|-- VocabularyDatasetBinarizer
    Binarizer <|-- AlignmentDatasetBinarizer
    VocabularyDatasetBinarizer -- BinarizeSummary
    AlignmentDatasetBinarizer -- BinarizeSummary
    FileBinarizer -- BinarizeSummary
```

Sources: [fairseq/binarizer.py:24-310]()

### Binarization Process

The binarization process:

1. Takes raw text input files
2. Tokenizes each line (if not already tokenized)
3. Maps tokens to IDs using a Dictionary
4. Creates memory-mapped indexed datasets (.bin and .idx files)
5. Supports multi-processing for efficiency

The `VocabularyDatasetBinarizer` handles the core token-to-ID mapping, while `FileBinarizer` manages file-level operations and parallel processing.

Sources: [fairseq/binarizer.py:83-230](), [fairseq/binarizer.py:233-286]()

### Multiprocessing Support

To speed up preprocessing of large datasets, Fairseq implements multiprocessing:

1. Files are split into chunks using `find_offsets` to identify line boundaries
2. Each chunk is processed by a separate worker
3. Results are merged into a final dataset

```mermaid
flowchart TD
    A["Input File"] --> B["find_offsets()"]
    B --> C["Split into Chunks"]
    C --> D["Process Chunks in Parallel"]
    D --> D1["Worker 1"]
    D --> D2["Worker 2"]
    D --> D3["Worker N"]
    D1 --> E["Merge Results"]
    D2 --> E
    D3 --> E
    E --> F["Final Dataset (.bin/.idx)"]
```

Sources: [fairseq/binarizer.py:89-170](), [fairseq/file_chunker_utils.py:10-84]()

## Dictionary in Action

### Encoding and Decoding Text

The Dictionary provides methods to convert between text and token IDs:

```python
# Encode text to token IDs
ids = dictionary.encode_line("hello world", add_if_not_exist=False)
# [4, 5, 2]  # IDs for "hello", "world", and EOS token

# Decode token IDs back to text
text = dictionary.string(ids)
# "hello world"
```

The `encode_line` method supports:
- Custom tokenization
- Handling unknown tokens
- Appending EOS tokens
- Reverse order (for right-to-left languages)

The `string` method supports:
- BPE symbol removal
- Unknown token handling
- Special token filtering

Sources: [fairseq/data/dictionary.py:306-331](), [fairseq/data/dictionary.py:70-118]()

### Dictionary and Dataset Interaction

Dictionaries are essential components in the dataset pipeline:

```mermaid
flowchart LR
    A["Dictionary"] --> B["VocabularyDatasetBinarizer"]
    B --> C["binarize_line()"]
    C --> D["tensor of token IDs"]
    D --> E["indexed_dataset"]
    
    F["Raw Text"] --> C
    A --> G["Model Embedding Layer"]
    E --> H["FairseqDataset"]
    H --> I["Trainer/Model"]
    G --> I
```

Sources: [fairseq/binarizer.py:233-286](), [fairseq/data/dictionary.py:306-331]()

## Integration with Training Systems

The dictionary and preprocessing components integrate with other parts of Fairseq:

1. **Tasks** - Load dictionaries and datasets required for specific NLP tasks
2. **Models** - Use dictionary sizes to determine embedding dimensions 
3. **Generation** - Convert model outputs back to human-readable text

For more information on how these components connect to the rest of the training system, see [Core Training System](#2) and [Tasks and Datasets](#2.1).

Sources: [fairseq_cli/preprocess.py:308-367]()

## Conclusion

The Dictionary and Preprocessing systems in Fairseq provide the foundation for converting between human-readable text and the numerical formats required by neural models. They handle essential tasks such as:

1. Mapping tokens to IDs with configurable vocabulary sizes
2. Managing special tokens for sequence boundaries and padding
3. Efficient data processing with multiprocessing support
4. Creating indexed binary datasets for fast model training

Understanding these components is crucial for working with Fairseq for any NLP task, as they form the bridge between text data and model training.

---

# Page: Optimization and Loss Functions

# Optimization and Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairseq/criterions/adaptive_loss.py](fairseq/criterions/adaptive_loss.py)
- [fairseq/criterions/cross_entropy.py](fairseq/criterions/cross_entropy.py)
- [fairseq/criterions/fairseq_criterion.py](fairseq/criterions/fairseq_criterion.py)
- [fairseq/criterions/label_smoothed_cross_entropy.py](fairseq/criterions/label_smoothed_cross_entropy.py)
- [fairseq/criterions/label_smoothed_cross_entropy_with_alignment.py](fairseq/criterions/label_smoothed_cross_entropy_with_alignment.py)
- [fairseq/criterions/legacy_masked_lm.py](fairseq/criterions/legacy_masked_lm.py)
- [fairseq/criterions/masked_lm.py](fairseq/criterions/masked_lm.py)
- [fairseq/criterions/nat_loss.py](fairseq/criterions/nat_loss.py)
- [fairseq/criterions/sentence_prediction.py](fairseq/criterions/sentence_prediction.py)
- [fairseq/criterions/sentence_ranking.py](fairseq/criterions/sentence_ranking.py)
- [fairseq/optim/adadelta.py](fairseq/optim/adadelta.py)
- [fairseq/optim/adafactor.py](fairseq/optim/adafactor.py)
- [fairseq/optim/adagrad.py](fairseq/optim/adagrad.py)
- [fairseq/optim/adam.py](fairseq/optim/adam.py)
- [fairseq/optim/adamax.py](fairseq/optim/adamax.py)
- [fairseq/optim/bmuf.py](fairseq/optim/bmuf.py)
- [fairseq/optim/fairseq_optimizer.py](fairseq/optim/fairseq_optimizer.py)
- [fairseq/optim/fp16_optimizer.py](fairseq/optim/fp16_optimizer.py)
- [fairseq/optim/fused_adam.py](fairseq/optim/fused_adam.py)
- [fairseq/optim/nag.py](fairseq/optim/nag.py)
- [fairseq/optim/sgd.py](fairseq/optim/sgd.py)
- [fairseq/optim/shard.py](fairseq/optim/shard.py)
- [tests/test_label_smoothing.py](tests/test_label_smoothing.py)

</details>



This document describes the optimization and loss function systems in Fairseq, which are core components of the training pipeline. These systems handle parameter updates, gradient manipulation, and loss computation that drive model learning.

## Overview

Fairseq provides a modular framework for optimizers and loss functions (called "criterions" in the codebase). The framework includes:

1. A base optimizer class with common functionality
2. Mixed-precision training support
3. Various optimizer implementations (Adam, SGD, etc.)
4. A base criterion class for loss functions
5. Specialized loss functions for different tasks

```mermaid
flowchart TD
    A["Training Loop"] --> B["Model Forward Pass"]
    B --> C["Criterion (Loss Computation)"]
    C --> D["Optimizer (Backward & Update)"]
    D --> E["Mixed Precision (if enabled)"]
    D --> F["Parameter Update"]
    F --> A
```

Sources: `fairseq/optim/fairseq_optimizer.py`, `fairseq/criterions/fairseq_criterion.py`

## Optimizer Framework

### Base Optimizer Structure

The optimization system in Fairseq is built around the `FairseqOptimizer` class, which provides a consistent interface around PyTorch's native optimizers.

```mermaid
classDiagram
    class FairseqOptimizer {
        +cfg: DictConfig
        +backward(loss)
        +clip_grad_norm(max_norm)
        +step(closure, scale, groups)
        +zero_grad()
        +multiply_grads(c)
        +get_lr()
        +set_lr(lr)
        +state_dict()
        +load_state_dict(state_dict)
        +params
        +param_groups
        +supports_flat_params
    }
    
    FairseqOptimizer <|-- FP16Optimizer
    FairseqOptimizer <|-- MemoryEfficientFP16Optimizer 
    FairseqOptimizer <|-- FairseqAdam
    FairseqOptimizer <|-- FairseqNAG
    FairseqOptimizer <|-- FairseqBMUF
    
    class FairseqAdam {
        +_optimizer: Adam|FusedAdam
    }
    
    class FP16Optimizer {
        +fp16_params
        +fp32_optimizer
        +fp32_params
        +scaler
    }
    
    class MemoryEfficientFP16Optimizer {
        +wrapped_optimizer
        +scaler
    }
    
    class FairseqBMUF {
        +_optimizer
        +sync_iter
        +block_momentum
        +block_lr
    }
```

Sources: `fairseq/optim/fairseq_optimizer.py`, `fairseq/optim/fp16_optimizer.py`, `fairseq/optim/adam.py`, `fairseq/optim/bmuf.py`

Key methods in `FairseqOptimizer`:

- `backward(loss)`: Computes gradients of the given loss
- `clip_grad_norm(max_norm)`: Clips gradient norm to prevent exploding gradients
- `step(closure, scale, groups)`: Performs a parameter update step
- `zero_grad()`: Resets gradients to zero
- `multiply_grads(c)`: Scales gradients by a factor
- `state_dict()` / `load_state_dict()`: Manages optimizer state

Source: `fairseq/optim/fairseq_optimizer.py:94-173`

### Mixed Precision Training

Fairseq provides two approaches to mixed precision training:

```mermaid
flowchart TD
    subgraph "FP16 Training Approaches"
        A["FP16Optimizer"] --> B["Maintains FP32 copy of parameters"]
        A --> C["Syncs FP16↔FP32 parameters"]
        
        D["MemoryEfficientFP16Optimizer"] --> E["No extra parameter copies"]
        D --> F["On-the-fly conversion"]
    end
    
    subgraph "Dynamic Loss Scaling"
        G["Loss scaling"] --> H["Scale loss before backward()"]
        G --> I["Unscale gradients before optimization"]
        G --> J["Adjust scale factor based on gradient statistics"]
    end
    
    A --> G
    D --> G
```

Sources: `fairseq/optim/fp16_optimizer.py`

The main classes are:

1. `FP16Optimizer`: Maintains FP32 copies of all parameters and performs optimization in FP32
   - Syncs between FP16 and FP32 parameters explicitly
   - More memory usage but potentially faster

2. `MemoryEfficientFP16Optimizer`: Relies on the wrapped optimizer for precision handling
   - Converts gradients on-the-fly
   - More memory efficient but potentially slower

Both use `DynamicLossScaler` to help maintain numerical stability during training.

Source: `fairseq/optim/fp16_optimizer.py:17-466`

### Common Optimizers

#### Adam

The `FairseqAdam` optimizer wraps either PyTorch's `Adam` or a CUDA-optimized `FusedAdam` implementation.

```python
@register_optimizer("adam", dataclass=FairseqAdamConfig)
class FairseqAdam(FairseqOptimizer):
    """Adam optimizer for fairseq.

    Important note: this optimizer corresponds to the "AdamW" variant of
    Adam in its weight decay behavior. As such, it is most closely
    analogous to torch.optim.AdamW from PyTorch.
    """
```

Key configuration parameters:
- `adam_betas`: Beta parameters for Adam (default: `(0.9, 0.999)`)
- `adam_eps`: Epsilon for numerical stability (default: `1e-8`)
- `weight_decay`: Weight decay coefficient (default: `0.0`)
- `fp16_adam_stats`: Use FP16 for Adam statistics (default: `False`)

Source: `fairseq/optim/adam.py:45-107`

#### BMUF (Block Momentum Update Filtering)

The `FairseqBMUF` implements block distributed data parallelism:

```python
class FairseqBMUF(FairseqOptimizer):
    """
    Implements incremental block distributed data parallelism similar to
    https://ieeexplore.ieee.org/document/7472805
    """
```

BMUF allows training locally for several steps, then synchronizing across all GPUs using a momentum-based approach. This can improve distributed training efficiency.

Source: `fairseq/optim/bmuf.py:15-201`

#### Other Optimizers

Fairseq includes several other optimizer implementations:
- `NAG`: Nesterov Accelerated Gradient (momentum with "look-ahead")
- `Adadelta`: Adaptive learning rate method
- `Adagrad`: Adaptive gradient optimizer
- `Adamax`: A variant of Adam based on infinity norm
- `SGD`: Standard stochastic gradient descent

Sources: `fairseq/optim/nag.py`, `fairseq/optim/adadelta.py`, `fairseq/optim/adagrad.py`, `fairseq/optim/adamax.py`, `fairseq/optim/sgd.py`

## Loss Function (Criterion) Framework

The criterion system in Fairseq handles loss computation and reporting metrics during training.

### Base Criterion Structure

```mermaid
classDiagram
    class FairseqCriterion {
        +task: FairseqTask
        +padding_idx: int
        +forward(model, sample, reduce): tuple
        +reduce_metrics(logging_outputs): void
        +logging_outputs_can_be_summed(): bool
    }
    
    FairseqCriterion <|-- CrossEntropyCriterion
    FairseqCriterion <|-- LabelSmoothedCrossEntropyCriterion
    FairseqCriterion <|-- MaskedLmLoss
    FairseqCriterion <|-- AdaptiveLoss
    FairseqCriterion <|-- SentencePredictionCriterion
    
    class CrossEntropyCriterion {
        +sentence_avg: bool
        +compute_loss(model, net_output, sample, reduce): tuple
    }
    
    class LabelSmoothedCrossEntropyCriterion {
        +sentence_avg: bool
        +eps: float
        +ignore_prefix_size: int
        +compute_loss(model, net_output, sample, reduce): tuple
    }
    
    class MaskedLmLoss {
        +tpu: bool
    }
```

Sources: `fairseq/criterions/fairseq_criterion.py`, `fairseq/criterions/cross_entropy.py`, `fairseq/criterions/label_smoothed_cross_entropy.py`

The `FairseqCriterion` class defines the interface for all loss functions:

- `forward(model, sample, reduce)`: Compute loss for a batch of data
- `reduce_metrics(logging_outputs)`: Aggregate metrics across workers
- `logging_outputs_can_be_summed()`: Whether outputs can be summed across workers

Source: `fairseq/criterions/fairseq_criterion.py:16-104`

### Key Loss Functions

#### Cross Entropy

The standard cross entropy loss used for most sequence prediction tasks:

```python
@register_criterion("cross_entropy", dataclass=CrossEntropyCriterionConfig)
class CrossEntropyCriterion(FairseqCriterion):
    # ...
    def compute_loss(self, model, net_output, sample, reduce=True):
        lprobs = model.get_normalized_probs(net_output, log_probs=True)
        lprobs = lprobs.view(-1, lprobs.size(-1))
        target = model.get_targets(sample, net_output).view(-1)
        loss = F.nll_loss(
            lprobs,
            target,
            ignore_index=self.padding_idx,
            reduction="sum" if reduce else "none",
        )
        return loss, loss
```

Source: `fairseq/criterions/cross_entropy.py:22-59`

#### Label Smoothed Cross Entropy

Cross entropy with label smoothing to prevent overconfidence:

```mermaid
flowchart TD
    A["Input: logits, targets, smoothing ε"] --> B["Calculate standard NLL loss"]
    A --> C["Calculate smoothing loss"]
    B --> D["Weight NLL loss by (1-ε-ε_i)"]
    C --> E["Weight smoothing loss by ε_i"]
    D & E --> F["Combine for final loss"]
```

Label smoothing distributes some probability mass to non-target classes:

```python
def label_smoothed_nll_loss(lprobs, target, epsilon, ignore_index=None, reduce=True):
    # ...
    eps_i = epsilon / (lprobs.size(-1) - 1)
    loss = (1.0 - epsilon - eps_i) * nll_loss + eps_i * smooth_loss
    return loss, nll_loss
```

Source: `fairseq/criterions/label_smoothed_cross_entropy.py:34-51`

#### Masked Language Model Loss

Used for masked language modeling in models like BERT/RoBERTa:

```python
@register_criterion("masked_lm", dataclass=MaskedLmConfig)
class MaskedLmLoss(FairseqCriterion):
    """
    Implementation for the loss used in masked language model (MLM) training.
    """
```

Key feature: Only calculates loss on masked tokens (or all tokens on TPU).

Source: `fairseq/criterions/masked_lm.py:22-99`

#### Adaptive Loss

Used with adaptive softmax for efficient large vocabulary handling:

```python
@register_criterion("adaptive_loss", dataclass=AdaptiveLossConfig)
class AdaptiveLoss(FairseqCriterion):
    """This is an implementation of the loss function accompanying the adaptive softmax approximation for
    graphical processing units (GPU), described in the paper "Efficient softmax approximation for GPUs"
    (http://arxiv.org/abs/1609.04309)."""
```

This loss efficiently handles very large vocabulary sizes through hierarchical approximation.

Source: `fairseq/criterions/adaptive_loss.py:24-124`

#### Sentence Prediction

For sentence-level classification and regression tasks:

```python
@register_criterion("sentence_prediction", dataclass=SentencePredictionConfig)
class SentencePredictionCriterion(FairseqCriterion):
    # ...
```

Supports both classification (cross-entropy) and regression (MSE) objectives.

Source: `fairseq/criterions/sentence_prediction.py:67-288`

## Training Integration

The optimizer and criterion systems are integrated in the training loop:

```mermaid
flowchart TD
    A["Sample Batch"] --> B["Model Forward Pass"]
    B --> C["Criterion.forward()"]
    C --> |"loss, sample_size, logging_output"| D["Optimizer.backward(loss)"]
    D --> E["Gradient Clipping"]
    E --> F["Optimizer.step()"]
    F --> G["Optimizer.zero_grad()"]
    G --> H["Next Batch"]
    
    subgraph "Mixed Precision (if enabled)"
        D1["Scale Loss"] --> D2["Backward"]
        D2 --> E1["Unscale Gradients"]
        E1 --> E2["Check for Overflow"]
        E2 --> F1["Update Scale Factor"]
    end
```

In mixed precision training, the optimizer handles:
1. Loss scaling to prevent underflow
2. Gradient unscaling before the update
3. Scale factor adjustment based on gradient statistics
4. Synchronization between FP16 and FP32 parameters

Sources: `fairseq/optim/fp16_optimizer.py:99-110`, `fairseq/optim/fp16_optimizer.py:392-402`

## Conclusion

Fairseq's optimization and loss function frameworks provide:

1. A flexible foundation for training various sequence models
2. Efficient mixed precision training support
3. A variety of optimizers with different characteristics
4. Task-specific loss functions
5. Support for distributed training

The modular design allows researchers to easily customize training while leveraging optimized implementations of common components.

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairseq/checkpoint_utils.py](fairseq/checkpoint_utils.py)
- [fairseq/data/iterators.py](fairseq/data/iterators.py)
- [fairseq/optim/adadelta.py](fairseq/optim/adadelta.py)
- [fairseq/optim/adafactor.py](fairseq/optim/adafactor.py)
- [fairseq/optim/adagrad.py](fairseq/optim/adagrad.py)
- [fairseq/optim/adam.py](fairseq/optim/adam.py)
- [fairseq/optim/adamax.py](fairseq/optim/adamax.py)
- [fairseq/optim/bmuf.py](fairseq/optim/bmuf.py)
- [fairseq/optim/fairseq_optimizer.py](fairseq/optim/fairseq_optimizer.py)
- [fairseq/optim/fp16_optimizer.py](fairseq/optim/fp16_optimizer.py)
- [fairseq/optim/fused_adam.py](fairseq/optim/fused_adam.py)
- [fairseq/optim/nag.py](fairseq/optim/nag.py)
- [fairseq/optim/sgd.py](fairseq/optim/sgd.py)
- [fairseq/optim/shard.py](fairseq/optim/shard.py)
- [fairseq/options.py](fairseq/options.py)
- [fairseq/tasks/fairseq_task.py](fairseq/tasks/fairseq_task.py)
- [fairseq/trainer.py](fairseq/trainer.py)
- [fairseq/utils.py](fairseq/utils.py)
- [tests/test_iterators.py](tests/test_iterators.py)
- [tests/test_train.py](tests/test_train.py)
- [train.py](train.py)

</details>



## Overview

Fairseq provides comprehensive support for distributed training across multiple GPUs and nodes, allowing researchers to train large models efficiently. This page documents the distributed training capabilities in Fairseq, including data parallelism strategies, optimization techniques, and system configurations.

Fairseq supports multiple distributed training approaches:
- Data parallelism (DDP and FSDP)
- Mixed precision training (FP16/BF16)
- Gradient accumulation and synchronization
- Parameter sharding (ZeRO)
- Block model update filtering (BMUF)

For information about specific model architectures that can be trained with these techniques, see [Model Architectures](#3).

## Architecture

The distributed training system in Fairseq is primarily implemented through the `Trainer` class, which manages model distribution, gradient synchronization, and optimization.

### Distributed Training Architecture

```mermaid
graph TD
    subgraph "Distributed Training Flow"
        A["Trainer"] --> |"wraps model"| B["DistributedFairseqModel"]
        B --> |"uses backend"| C["DDP"]
        B --> |"uses backend"| D["FSDP"]
        B --> |"uses backend"| E["ZeRO"]
        
        A --> |"distributes data"| F["EpochBatchIterator"]
        F --> |"uses"| G["ShardedIterator"]
        F --> |"supports"| H["GroupedShuffling"]
        
        A --> |"synchronizes"| I["Gradients"]
        I --> |"all-reduce"| J["Multi-GPU Sync"]
        
        A --> |"manages"| K["Checkpoint"]
        K --> |"saves"| L["Sharded State"]
        K --> |"saves"| M["Consolidated State"]
    end
```

Sources: [fairseq/trainer.py:35-162](fairseq/trainer.py), [fairseq/trainer.py:255-266](fairseq/trainer.py)

### Model Wrapping Process

```mermaid
flowchart TD
    A["initialize_trainer()"] -->|"Creates"| B["Trainer"]
    B -->|"Checks distributed settings"| C["use_distributed_wrapper?"]
    C -->|"Yes"| D["DistributedFairseqModel"]
    C -->|"No"| E["Raw Model"]
    
    D -->|"wraps"| F["FSDP"]
    D -->|"wraps"| G["DDP"]
    D -->|"wraps"| H["ZeRO"]
    
    subgraph "Distributed Model Configuration"
        F["FSDP"] -->|"ddp_backend=fully_sharded"| I["Fully Sharded Data Parallel"]
        G["DDP"] -->|"ddp_backend=pytorch_ddp"| J["PyTorch DistributedDataParallel"]
        H["ZeRO"] -->|"zero_sharding=os"| K["Optimizer State Sharding"]
    end
```

Sources: [fairseq/trainer.py:240-266](fairseq/trainer.py)

## Data Parallelism Methods

Fairseq supports several data parallelism approaches that distribute model training across multiple GPUs and nodes.

### DistributedDataParallel (DDP)

DDP is the standard distributed training method in PyTorch, where each GPU maintains a complete copy of the model, and gradients are synchronized during backpropagation.

Key properties:
- Model is replicated on each GPU
- Gradients are synchronized via all-reduce operations
- Memory usage scales with model size

In Fairseq, DDP is used when `ddp_backend` is set to `"pytorch_ddp"` (default). The model is wrapped with `DistributedFairseqModel`, which handles gradient synchronization across processes.

```
Trainer
  └── DistributedFairseqModel (wraps model)
      └── PyTorch DistributedDataParallel
```

Sources: [fairseq/trainer.py:183-202](fairseq/trainer.py), [fairseq/trainer.py:240-266](fairseq/trainer.py)

### Fully Sharded Data Parallel (FSDP)

FSDP is an advanced data parallelism technique that shards model parameters, gradients, and optimizer states across GPUs, allowing training of models that would not otherwise fit in GPU memory.

Key properties:
- Parameters, gradients, and optimizer states are sharded across GPUs
- Reduces memory footprint significantly
- Enables training larger models with limited GPU memory
- Requires additional communication during forward and backward passes

In Fairseq, FSDP is used when `ddp_backend` is set to `"fully_sharded"`. 

```python
# Check if FSDP is being used
@property
def is_fsdp(self):
    return self.cfg.distributed_training.ddp_backend == "fully_sharded"
```

Sources: [fairseq/trainer.py:384-386](fairseq/trainer.py), [fairseq/trainer.py:68-88](fairseq/trainer.py)

### ZeRO Optimizer Sharding

ZeRO (Zero Redundancy Optimizer) shards only the optimizer states while keeping model parameters replicated. This is a middle ground between DDP and FSDP in terms of memory efficiency.

Key properties:
- Optimizer states are sharded across GPUs
- Model parameters remain replicated
- Reduces memory usage compared to standard DDP
- Less communication overhead than FSDP

In Fairseq, ZeRO is activated by setting `zero_sharding` to `"os"` (optimizer states).

```python
# ZeRO sharding implementation
if self.cfg.distributed_training.zero_sharding == "os":
    optim.shard_(self._optimizer, self.data_parallel_process_group)
```

Sources: [fairseq/trainer.py:363-374](fairseq/trainer.py), [fairseq/optim/shard.py:19-58](fairseq/optim/shard.py)

### Block Model Update Filtering (BMUF)

BMUF is an alternative distributed training method that uses periodic synchronization with momentum-based updates.

Key properties:
- Local updates are performed independently on each GPU
- Global synchronization happens periodically with momentum-based updates
- Can improve training stability in some scenarios
- Generally slower convergence but less communication overhead

BMUF is activated by setting `use_bmuf` to `True`.

```python
# BMUF implementation in the optimizer
if self.cfg.optimization.use_bmuf:
    self._optimizer = optim.FairseqBMUF(
        self.cfg.bmuf,
        self._optimizer,
    )
```

Sources: [fairseq/trainer.py:357-361](fairseq/trainer.py), [fairseq/optim/bmuf.py:15-201](fairseq/optim/bmuf.py)

## Data Distribution

Fairseq distributes data across multiple GPUs using its iterator system, which ensures efficient training in distributed settings.

### Sharded Iterators

The `ShardedIterator` divides the dataset into `num_shards` parts, with each GPU processing its assigned shard.

```python
# In get_batch_iterator method of FairseqTask
epoch_iter = iterators.EpochBatchIterator(
    dataset=dataset,
    # ... other parameters ...
    num_shards=num_shards,  # typically equals world_size
    shard_id=shard_id,      # typically equals rank
    # ... other parameters ...
)
```

Sources: [fairseq/data/iterators.py:85-130](fairseq/data/iterators.py), [fairseq/tasks/fairseq_task.py:306-340](fairseq/tasks/fairseq_task.py)

### Grouped Shuffling

To prevent imbalanced workloads in distributed training, Fairseq supports grouped shuffling, which ensures that batches with similar sequence lengths are distributed evenly across GPUs.

```python
# Grouped shuffling implementation
if self.grouped_shuffling:
    grouped_batches = [
        batches[(i * self.num_shards) : ((i + 1) * self.num_shards)]
        for i in range((len(batches) // self.num_shards))
    ]
    np.random.shuffle(grouped_batches)
    batches = list(itertools.chain(*grouped_batches))
```

Sources: [fairseq/data/iterators.py:534-546](fairseq/data/iterators.py)

### Skip Remainder Batch

When the dataset doesn't divide evenly across GPUs, the last batch might have fewer samples, which can cause issues in distributed training. The `skip_remainder_batch` option drops the final batch to ensure consistency.

```python
if self.skip_remainder_batch:
    total_num_itrs = len(itr) - 1
    itr.take(total_num_itrs)
    logger.info(f"skip final residual batch, total_num_itrs = {total_num_itrs}")
```

Sources: [fairseq/data/iterators.py:523-529](fairseq/data/iterators.py)

## Mixed Precision Training

Fairseq supports mixed precision training for faster computation and reduced memory usage, which is particularly beneficial in distributed settings.

### FP16 and BF16 Support

Fairseq provides both standard FP16 and BF16 (bfloat16) precision modes:

- FP16: Enables via `--fp16` flag
- BF16: Enables via `--bf16` flag (particularly useful for TPUs)
- Memory-efficient FP16: Enables via `--memory-efficient-fp16` flag

These options reduce memory usage and can speed up training, especially on modern GPUs with tensor cores.

```python
if self.is_fsdp and self.cfg.common.fp16:
    # FullyShardedDataParallel always uses MemoryEfficientFP16 wrapper
    self._optimizer = optim.MemoryEfficientFP16Optimizer.build_optimizer(
        self.cfg, params, allow_unsupported=not self.cfg.common.memory_efficient_fp16
    )
elif self.cfg.common.fp16 or self.cfg.common.bf16 or self.cfg.common.amp:
    if self.cfg.common.memory_efficient_fp16 or self.cfg.common.memory_efficient_bf16:
        self._optimizer = optim.MemoryEfficientFP16Optimizer.build_optimizer(self.cfg, params)
    elif self.cfg.common.amp:
        self._optimizer = optim.AMPOptimizer.build_optimizer(self.cfg, params)
    else:
        self._optimizer = optim.FP16Optimizer.build_optimizer(self.cfg, params)
```

Sources: [fairseq/trainer.py:311-338](fairseq/trainer.py), [fairseq/optim/fp16_optimizer.py:17-250](fairseq/optim/fp16_optimizer.py)

### Gradient Scaling

Fairseq implements gradient scaling to prevent underflow in low-precision training:

```python
def backward(self, loss):
    """Computes the sum of gradients of the given tensor w.r.t. graph leaves.

    Compared to :func:`fairseq.optim.FairseqOptimizer.backward`, this
    function additionally dynamically scales the loss to avoid gradient
    underflow.
    """
    if self.scaler is not None:
        loss = self.scaler.scale(loss)
    loss.backward()
    self._needs_sync = True
```

Sources: [fairseq/optim/fp16_optimizer.py:99-109](fairseq/optim/fp16_optimizer.py)

## Checkpointing in Distributed Training

Checkpointing in distributed training requires special handling, especially with sharded models.

### Sharded Checkpoints

When using FSDP with sharded state, each process saves its portion of the model and optimizer state:

```python
@property
def checkpoint_suffix(self) -> str:
    """Suffix to add to the checkpoint file name."""
    if self.is_fsdp and self.cfg.distributed_training.use_sharded_state:
        return self.cfg.checkpoint.checkpoint_suffix + "-shard{0}".format(
            self.data_parallel_rank
        )
    else:
        return self.cfg.checkpoint.checkpoint_suffix or ""
```

Sources: [fairseq/trainer.py:228-236](fairseq/trainer.py), [fairseq/checkpoint_utils.py:483-516](fairseq/checkpoint_utils.py)

### Consolidated Checkpoints

For models that don't use sharded state, Fairseq can consolidate the model parameters on rank 0 before saving:

```python
def consolidate_optimizer(self):
    """For OSS, we need to consolidate the state dict."""
    if self.cfg.checkpoint.no_save_optimizer_state:
        return
    self._gathered_optim_state = None
    if hasattr(self.optimizer.optimizer, "consolidate_state_dict"):
        self.optimizer.optimizer.consolidate_state_dict()
    elif self.is_fsdp and not self.model.use_sharded_state:
        st = self.model.gather_full_optim_state_dict(
            self.optimizer
        )  # only returns on rank 0
        self._gathered_optim_state = st
```

Sources: [fairseq/trainer.py:388-400](fairseq/trainer.py), [fairseq/checkpoint_utils.py:306-369](fairseq/checkpoint_utils.py)

## Configuration

Distributed training in Fairseq is configured through command-line arguments processed by the `DistributedTrainingConfig` class.

### Basic Configuration Options

Here are the essential options for distributed training:

```
--distributed-world-size      Total number of GPUs across all nodes
--distributed-rank            Rank of the current process
--distributed-backend         Backend for distributed training (nccl, gloo)
--distributed-init-method     Initialization method for distributed training
--ddp-backend                 DDP implementation (pytorch_ddp, c10d, fully_sharded)
--zero-sharding               ZeRO sharding strategy (none, os)
--fp16                        Use FP16 training
--memory-efficient-fp16       Use memory-efficient FP16 implementation
--bf16                        Use BF16 training
```

Sources: [fairseq/options.py:319-326](fairseq/options.py)

### Example Configuration

Here's an example of how to configure distributed training with 8 GPUs using FSDP and mixed precision:

```bash
fairseq-train data-bin/wmt17_en_de \
    --task translation \
    --arch transformer_wmt_en_de \
    --distributed-world-size 8 \
    --ddp-backend fully_sharded \
    --fp16 \
    --update-freq 4 \
    --optimizer adam \
    --adam-betas '(0.9, 0.98)' \
    --lr 0.0005 \
    --lr-scheduler inverse_sqrt \
    --max-tokens 4096
```

### Advanced Configuration Options

For more advanced distributed training setups:

```
--pipeline-model-parallel     Enable pipeline model parallelism
--pipeline-devices            Comma-separated list of devices for pipeline stages
--zero-redundancy-optimizer   Use ZeRO optimizer
--use-bmuf                    Use Block Model Update Filtering
--bmuf-block-size             Block size for BMUF
--bmuf-frequency              Synchronization frequency for BMUF
```

Sources: [fairseq/options.py:319-326](fairseq/options.py)

## Distributed Training Workflow

The overall workflow for distributed training in Fairseq is as follows:

```mermaid
sequenceDiagram
    participant User
    participant FairseqCLI
    participant Trainer
    participant DistributedModel
    participant Optimizer
    participant DataIterator

    User->>FairseqCLI: fairseq-train with distributed args
    FairseqCLI->>FairseqCLI: Initialize distributed environment
    FairseqCLI->>Trainer: Create trainer with model & task
    Trainer->>DistributedModel: Wrap model for distributed training
    Trainer->>Optimizer: Create optimizer with appropriate sharding
    Trainer->>DataIterator: Create sharded data iterator
    
    loop For each epoch
        Trainer->>DataIterator: Get next epoch iterator
        loop For each batch
            DataIterator->>Trainer: Provide sharded batch
            Trainer->>DistributedModel: Forward pass
            DistributedModel->>Trainer: Return loss
            Trainer->>DistributedModel: Backward pass & sync gradients
            Trainer->>Optimizer: Update parameters
        end
        Trainer->>FairseqCLI: Save checkpoint (sharded or consolidated)
    end
```

Sources: [fairseq/trainer.py:796-887](fairseq/trainer.py)

## Performance Tips

To get the best performance from distributed training in Fairseq:

1. **Choose the right backend**: For most GPU workloads, NCCL is the fastest backend.

2. **Use gradient accumulation**: When dealing with large models, use `--update-freq` to accumulate gradients before synchronization.

3. **Mixed precision training**: Enable `--fp16` for faster training on modern GPUs.

4. **Memory optimization**: For very large models that don't fit in GPU memory, use `--ddp-backend fully_sharded`.

5. **Grouped shuffling**: Enable `--grouped-shuffling` to balance sequence lengths across GPUs.

6. **CPU offloading**: For extreme memory constraints, combine FSDP with `--cpu-offload`.

Sources: [fairseq/trainer.py:91-117](fairseq/trainer.py)

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairseq/incremental_decoding_utils.py](fairseq/incremental_decoding_utils.py)
- [fairseq/models/fairseq_decoder.py](fairseq/models/fairseq_decoder.py)
- [fairseq/models/fairseq_encoder.py](fairseq/models/fairseq_encoder.py)
- [fairseq/models/fairseq_incremental_decoder.py](fairseq/models/fairseq_incremental_decoder.py)
- [fairseq/models/fairseq_model.py](fairseq/models/fairseq_model.py)
- [fairseq/models/fconv.py](fairseq/models/fconv.py)
- [fairseq/models/fconv_lm.py](fairseq/models/fconv_lm.py)
- [fairseq/models/fconv_self_att.py](fairseq/models/fconv_self_att.py)
- [fairseq/models/lightconv.py](fairseq/models/lightconv.py)
- [fairseq/models/lightconv_lm.py](fairseq/models/lightconv_lm.py)
- [fairseq/models/lstm.py](fairseq/models/lstm.py)
- [fairseq/models/transformer_lm.py](fairseq/models/transformer_lm.py)
- [fairseq/modules/__init__.py](fairseq/modules/__init__.py)
- [fairseq/modules/character_token_embedder.py](fairseq/modules/character_token_embedder.py)
- [fairseq/modules/dynamic_convolution.py](fairseq/modules/dynamic_convolution.py)
- [fairseq/modules/dynamicconv_layer/dynamicconv_layer.py](fairseq/modules/dynamicconv_layer/dynamicconv_layer.py)
- [fairseq/modules/lightconv_layer/lightconv_layer.py](fairseq/modules/lightconv_layer/lightconv_layer.py)
- [fairseq/modules/lightweight_convolution.py](fairseq/modules/lightweight_convolution.py)
- [fairseq/modules/unfold.py](fairseq/modules/unfold.py)
- [tests/test_binaries.py](tests/test_binaries.py)
- [tests/test_character_token_embedder.py](tests/test_character_token_embedder.py)

</details>



This document provides an overview of the model architecture system in Fairseq, including the base classes, main model types, and how they're organized. For information about how models are used during training, see [Core Training System](#2). For generation and inference details, see [Generation and Inference](#4).

## Base Model Structure

Fairseq implements a modular architecture with clear hierarchies for different types of neural network models. All models inherit from a common base class and follow established design patterns.

```mermaid
classDiagram
    class BaseFairseqModel {
        +__init__()
        +forward()
        +get_normalized_probs()
        +make_generation_fast_()
        +upgrade_state_dict()
    }
    
    class FairseqEncoderDecoderModel {
        +encoder: FairseqEncoder
        +decoder: FairseqDecoder
        +forward()
        +forward_decoder()
        +extract_features()
    }
    
    class FairseqLanguageModel {
        +decoder: FairseqDecoder
        +forward()
        +extract_features()
    }
    
    class FairseqMultiModel {
        +models: ModuleDict
        +forward()
    }
    
    class FairseqEncoderModel {
        +encoder: FairseqEncoder
        +forward()
    }
    
    BaseFairseqModel <|-- FairseqEncoderDecoderModel
    BaseFairseqModel <|-- FairseqLanguageModel
    BaseFairseqModel <|-- FairseqMultiModel
    BaseFairseqModel <|-- FairseqEncoderModel
```

### BaseFairseqModel

`BaseFairseqModel` is the root class for all models in Fairseq, providing common functionality like:

- State dictionary upgrading to ensure backward compatibility
- Model optimization for faster generation
- Normalized probability generation
- Parameter freezing and unfreezing

Sources: [fairseq/models/fairseq_model.py:39-286](fairseq/models/fairseq_model.py:39-286)

### Model Types

Fairseq implements several model types derived from `BaseFairseqModel`:

1. **FairseqEncoderDecoderModel**: The standard encoder-decoder architecture for sequence-to-sequence tasks like translation. It contains both encoder and decoder components.

2. **FairseqLanguageModel**: For decoder-only models like language models, which only use a decoder to predict the next token in a sequence.

3. **FairseqMultiModel**: For combining multiple encoder-decoder models, useful for multi-task or multilingual settings.

4. **FairseqEncoderModel**: For encoder-only models that generate representations of inputs without decoding to a sequence.

Sources: [fairseq/models/fairseq_model.py:287-579](fairseq/models/fairseq_model.py:287-579)

## Encoders and Decoders

The encoder and decoder components are the building blocks of Fairseq models. They follow standardized interfaces defined by `FairseqEncoder` and `FairseqDecoder` classes.

```mermaid
classDiagram
    class FairseqEncoder {
        +dictionary
        +forward(src_tokens, src_lengths)
        +reorder_encoder_out()
        +max_positions()
    }
    
    class FairseqDecoder {
        +dictionary
        +forward(prev_output_tokens, encoder_out)
        +extract_features()
        +output_layer()
        +get_normalized_probs()
        +max_positions()
    }
    
    class FairseqIncrementalDecoder {
        +forward(prev_output_tokens, encoder_out, incremental_state)
        +reorder_incremental_state()
    }
    
    FairseqDecoder <|-- FairseqIncrementalDecoder
```

### FairseqEncoder

`FairseqEncoder` defines the interface for all encoders, which transform input tokens into contextualized representations:

```python
def forward(self, src_tokens, src_lengths=None, **kwargs):
    """
    Args:
        src_tokens (LongTensor): tokens in the source language of shape
            `(batch, src_len)`
        src_lengths (LongTensor): lengths of each source sentence of shape
            `(batch)`
    """
    # Implementation in subclasses
```

Sources: [fairseq/models/fairseq_encoder.py:26-92](fairseq/models/fairseq_encoder.py:26-92)

### FairseqDecoder and FairseqIncrementalDecoder

`FairseqDecoder` defines the interface for all decoders, which generate output sequences:

```python
def forward(self, prev_output_tokens, encoder_out=None, **kwargs):
    """
    Args:
        prev_output_tokens (LongTensor): shifted output tokens of shape
            `(batch, tgt_len)`, for teacher forcing
        encoder_out (dict, optional): output from the encoder, used for
            encoder-side attention
    
    Returns:
        tuple:
            - the decoder's output of shape `(batch, tgt_len, vocab)`
            - a dictionary with any model-specific outputs
    """
    # Implementation in subclasses
```

`FairseqIncrementalDecoder` extends `FairseqDecoder` with additional functionality for incremental decoding (generating one token at a time), which is crucial for efficient autoregressive generation:

```python
def forward(self, prev_output_tokens, encoder_out=None, incremental_state=None, **kwargs):
    """
    Args:
        incremental_state (dict): dictionary used for storing state during
            incremental decoding
    """
    # Implementation in subclasses
```

Sources: [fairseq/models/fairseq_decoder.py:13-105](fairseq/models/fairseq_decoder.py:13-105), [fairseq/models/fairseq_incremental_decoder.py:17-119](fairseq/models/fairseq_incremental_decoder.py:17-119)

## Specific Model Architectures

Fairseq implements various neural architecture families based on these interfaces. Let's examine the main ones:

```mermaid
flowchart LR
    subgraph "Model Types"
        direction TB
        M1["Transformer Models"] 
        M2["LSTM Models"]
        M3["Convolutional Models"]
        M4["LightConv/DynamicConv"]
    end
    
    subgraph "Implementation Classes"
        direction TB
        I1["TransformerModel/TransformerLM"]
        I2["LSTMModel"]
        I3["FConvModel"]
        I4["LightConvModel/DynamicConv"]
    end
    
    M1 --> I1
    M2 --> I2
    M3 --> I3
    M4 --> I4
    
    subgraph "Base Components"
        BC1["FairseqEncoderDecoderModel"]
        BC2["FairseqLanguageModel"]
    end
    
    I1 --> BC1
    I1 --> BC2
    I2 --> BC1
    I3 --> BC1
    I4 --> BC1
```

### LSTM Models

The `LSTMModel` implements a sequence-to-sequence model with LSTM (Long Short-Term Memory) networks for both the encoder and decoder.

Key features:
- Bidirectional LSTM encoder option
- Attention mechanism in decoder
- Support for pre-trained embeddings
- Ability to share embeddings

Example architecture definition:

```python
@register_model_architecture("lstm", "lstm_wiseman_iwslt_de_en")
def lstm_wiseman_iwslt_de_en(args):
    args.dropout = getattr(args, "dropout", 0.1)
    args.encoder_embed_dim = getattr(args, "encoder_embed_dim", 256)
    args.encoder_dropout_in = getattr(args, "encoder_dropout_in", 0)
    args.encoder_dropout_out = getattr(args, "encoder_dropout_out", 0)
    args.decoder_embed_dim = getattr(args, "decoder_embed_dim", 256)
    args.decoder_out_embed_dim = getattr(args, "decoder_out_embed_dim", 256)
    args.decoder_dropout_in = getattr(args, "decoder_dropout_in", 0)
    args.decoder_dropout_out = getattr(args, "decoder_dropout_out", args.dropout)
    base_architecture(args)
```

Sources: [fairseq/models/lstm.py:27-755](fairseq/models/lstm.py:27-755)

### Convolutional Models (FConv)

The `FConvModel` implements the fully convolutional sequence-to-sequence architecture described in "Convolutional Sequence to Sequence Learning" (Gehring et al., 2017).

Key features:
- Stacked convolutional layers instead of recurrent ones
- Faster training due to parallelization
- Multi-step attention in the decoder
- Residual connections between layers

Example architecture definition:

```python
@register_model_architecture("fconv", "fconv_iwslt_de_en")
def fconv_iwslt_de_en(args):
    args.encoder_embed_dim = getattr(args, "encoder_embed_dim", 256)
    args.encoder_layers = getattr(args, "encoder_layers", "[(256, 3)] * 4")
    args.decoder_embed_dim = getattr(args, "decoder_embed_dim", 256)
    args.decoder_layers = getattr(args, "decoder_layers", "[(256, 3)] * 3")
    args.decoder_out_embed_dim = getattr(args, "decoder_out_embed_dim", 256)
    base_architecture(args)
```

Sources: [fairseq/models/fconv.py:29-739](fairseq/models/fconv.py:29-739)

### LightConv and DynamicConv Models

The `LightConvModel` and its variants implement optimized convolutional architectures from "Pay Less Attention with Lightweight and Dynamic Convolutions" (Wu et al., 2019).

Key features:
- Lightweight convolutions that use a fixed weight pattern for all channels
- Dynamic convolutions that compute weights conditioned on the current timestep
- Significantly faster and more memory-efficient than standard convolutions
- Performance comparable to or better than Transformer models for many tasks

Example architecture definition:

```python
@register_model_architecture("lightconv", "lightconv_iwslt_de_en")
def lightconv_iwslt_de_en(args):
    args.encoder_embed_dim = getattr(args, "encoder_embed_dim", 512)
    args.encoder_ffn_embed_dim = getattr(args, "encoder_ffn_embed_dim", 1024)
    args.encoder_attention_heads = getattr(args, "encoder_attention_heads", 4)
    args.encoder_layers = getattr(args, "encoder_layers", 7)
    args.decoder_embed_dim = getattr(args, "decoder_embed_dim", 512)
    args.decoder_ffn_embed_dim = getattr(args, "decoder_ffn_embed_dim", 1024)
    args.decoder_attention_heads = getattr(args, "decoder_attention_heads", 4)
    args.decoder_layers = getattr(args, "decoder_layers", 6)
    base_architecture(args)
```

Sources: [fairseq/models/lightconv.py:34-4444](fairseq/models/lightconv.py:34-4444), [fairseq/modules/lightweight_convolution.py:15-506](fairseq/modules/lightweight_convolution.py:15-506), [fairseq/modules/dynamic_convolution.py:22-487](fairseq/modules/dynamic_convolution.py:22-487)

## Model Registration and Configuration

Fairseq uses a registration mechanism to make models and architectures available to the framework. This allows models to be selected at runtime based on command-line arguments.

```mermaid
flowchart TD
    A["Command Line Args"] --> B["Model Name (--arch)"]
    B --> C["Registry Lookup"]
    C --> D["Model Class"]
    D --> E["build_model() Method"]
    E --> F["Instantiated Model"]
    
    B --> G["Architecture Name"]
    G --> H["Architecture Function"]
    H --> I["Set Default Args"]
    I --> E
```

### Model Registration

Models are registered using the `@register_model` decorator:

```python
@register_model("lstm")
class LSTMModel(FairseqEncoderDecoderModel):
    # implementation...
```

This registers the model with the name "lstm" in the model registry.

### Architecture Registration

Model architectures (specific configurations of hyperparameters) are registered using the `@register_model_architecture` decorator:

```python
@register_model_architecture("lstm", "lstm_wiseman_iwslt_de_en")
def lstm_wiseman_iwslt_de_en(args):
    # Set specific architecture parameters
```

This registers the architecture "lstm_wiseman_iwslt_de_en" for the "lstm" model.

Sources: [fairseq/models/lstm.py:27-755](fairseq/models/lstm.py:27-755), [fairseq/models/fconv.py:699-740](fairseq/models/fconv.py:699-740), [fairseq/models/lightconv.py:1054-1112](fairseq/models/lightconv.py:1054-1112)

## Special Input Embedding Types

Fairseq supports several types of input embeddings beyond standard token embeddings:

### Character-Level Embeddings

`CharacterTokenEmbedder` provides token representations based on character-level features:

Key features:
- Convolutional filters over character sequences
- Highway networks for deeper representations
- Ability to handle unknown words better than standard token embeddings

```python
class CharacterTokenEmbedder(torch.nn.Module):
    def __init__(
        self,
        vocab: Dictionary,
        filters: List[Tuple[int, int]],
        char_embed_dim: int,
        word_embed_dim: int,
        highway_layers: int,
        max_char_len: int = 50,
        char_inputs: bool = False,
    ):
        # implementation...
```

Sources: [fairseq/modules/character_token_embedder.py:22-214](fairseq/modules/character_token_embedder.py:22-214), [tests/test_character_token_embedder.py:13-48](tests/test_character_token_embedder.py:13-48)

## Forward Pass and Data Flow

To understand how a model processes data, let's trace the flow of a forward pass through a typical encoder-decoder model:

```mermaid
sequenceDiagram
    participant Input as "Input Tokens"
    participant Encoder as "Encoder"
    participant EncOut as "Encoder Output"
    participant PrevOut as "Previous Output Tokens"
    participant Decoder as "Decoder"
    participant Output as "Output Probabilities"
    
    Input ->> Encoder: src_tokens, src_lengths
    Encoder ->> EncOut: encoder_out (contextual representations)
    EncOut ->> Decoder: encoder_out
    PrevOut ->> Decoder: prev_output_tokens
    Decoder ->> Output: logits
    Output ->> Output: softmax/log_softmax
```

Let's look at a typical forward pass for an encoder-decoder model:

```python
def forward(self, src_tokens, src_lengths, prev_output_tokens, **kwargs):
    # Pass source tokens through encoder
    encoder_out = self.encoder(src_tokens, src_lengths=src_lengths, **kwargs)
    
    # Pass encoder output and previous output tokens through decoder
    decoder_out = self.decoder(
        prev_output_tokens, encoder_out=encoder_out, **kwargs
    )
    
    return decoder_out
```

The encoder processes the source tokens and produces representations. The decoder takes these representations and the previous output tokens (for teacher forcing during training) and generates predictions for the next tokens.

Sources: [fairseq/models/fairseq_model.py:304-331](fairseq/models/fairseq_model.py:304-331)

## Incremental Decoding

Incremental decoding is a critical optimization for generation speed. It allows models to reuse computations from previous timesteps when generating sequences one token at a time.

```mermaid
flowchart TD
    A["Initial State"] --> B["Generate First Token"]
    B --> C["Cache State"]
    C --> D["Generate Next Token"]
    D --> E{More tokens?}
    E -->|Yes| C
    E -->|No| F["Complete Sequence"]
    
    subgraph "Cache Management"
        G["incremental_state Dictionary"]
        H["reorder_incremental_state()"]
        I["get/set_incremental_state()"]
    end
    
    C --> G
    D --> I
    G --> D
```

The `@with_incremental_state` decorator and `FairseqIncrementalDecoder` base class provide functionality for caching and reusing states:

```python
@with_incremental_state
class SomeDecoder(FairseqIncrementalDecoder):
    def forward(self, prev_output_tokens, encoder_out=None, incremental_state=None):
        if incremental_state is not None:
            # Only process the last token for incremental generation
            prev_output_tokens = prev_output_tokens[:, -1:]
            
            # Get cached state from previous timesteps
            cached_state = self.get_incremental_state(incremental_state, "cached_state")
            
            # Update and cache state for next timestep
            self.set_incremental_state(incremental_state, "cached_state", new_state)
```

During beam search, the incremental state needs to be reordered to account for changing hypotheses:

```python
def reorder_incremental_state(self, incremental_state, new_order):
    # Reorder cached states according to new beam ordering
```

Sources: [fairseq/models/fairseq_incremental_decoder.py:17-119](fairseq/models/fairseq_incremental_decoder.py:17-119), [fairseq/incremental_decoding_utils.py:12-51](fairseq/incremental_decoding_utils.py:12-51)

## Conclusion

The Fairseq model architecture system provides a flexible, modular framework for implementing diverse sequence processing models. The clear separation between encoders, decoders, and the base model interfaces enables researchers to quickly implement new architectures while reusing standard components.

Key takeaways:
- All models extend from `BaseFairseqModel` with specific subclasses for different model types
- `FairseqEncoder` and `FairseqDecoder` define standard interfaces for components
- `@register_model` and `@register_model_architecture` enable runtime model selection
- Incremental decoding provides efficient autoregressive generation
- Support for various embedding types like character-level embeddings

To implement a new model, you should:
1. Choose the appropriate base class (`FairseqEncoderDecoderModel`, `FairseqLanguageModel`, etc.)
2. Implement the required encoder and/or decoder
3. Register your model with `@register_model`
4. Define architecture variants with `@register_model_architecture`
5. Add args with `add_args()` and implement `build_model()`

---

# Page: Transformer Models

# Transformer Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [docs/conf.py](docs/conf.py)
- [docs/tutorial_classifying_names.rst](docs/tutorial_classifying_names.rst)
- [examples/__init__.py](examples/__init__.py)
- [fairseq/__init__.py](fairseq/__init__.py)
- [fairseq/benchmark/benchmark_multihead_attention.py](fairseq/benchmark/benchmark_multihead_attention.py)
- [fairseq/distributed/fully_sharded_data_parallel.py](fairseq/distributed/fully_sharded_data_parallel.py)
- [fairseq/models/fairseq_decoder.py](fairseq/models/fairseq_decoder.py)
- [fairseq/models/fairseq_encoder.py](fairseq/models/fairseq_encoder.py)
- [fairseq/models/fairseq_incremental_decoder.py](fairseq/models/fairseq_incremental_decoder.py)
- [fairseq/models/fairseq_model.py](fairseq/models/fairseq_model.py)
- [fairseq/models/fconv.py](fairseq/models/fconv.py)
- [fairseq/models/fconv_self_att.py](fairseq/models/fconv_self_att.py)
- [fairseq/models/lstm.py](fairseq/models/lstm.py)
- [fairseq/models/speech_to_text/modules/__init__.py](fairseq/models/speech_to_text/modules/__init__.py)
- [fairseq/models/transformer_lm.py](fairseq/models/transformer_lm.py)
- [fairseq/modules/multihead_attention.py](fairseq/modules/multihead_attention.py)
- [pyproject.toml](pyproject.toml)
- [scripts/check_installation.py](scripts/check_installation.py)
- [setup.py](setup.py)
- [tests/test_binaries.py](tests/test_binaries.py)
- [tests/test_multihead_attention.py](tests/test_multihead_attention.py)

</details>



This document provides a comprehensive overview of the Transformer architecture implementation in fairseq. We cover the core components of the Transformer model, including encoder-decoder structure, multi-head attention, and the specific implementations in fairseq. For language model specific transformers, see [Transformer Language Models](#3.2).

## 1. Overview of Transformer Architecture

The Transformer is a sequence-to-sequence model architecture introduced in the paper "Attention Is All You Need" (Vaswanyi et al., 2017). Unlike recurrent models like LSTMs ([LSTM Models](fairseq/models/lstm.py)) or convolutional models like FConv ([FConv Models](fairseq/models/fconv.py)), Transformers rely entirely on self-attention mechanisms to compute representations of input and output sequences.

Key characteristics of the Transformer architecture:

- Fully attention-based (no recurrence or convolutions)
- Parallelizable computation (enabling faster training)
- Captures long-range dependencies efficiently
- Employs multi-head attention mechanisms
- Uses positional encodings for sequence order information

```mermaid
graph TD
    subgraph "Transformer Model Structure"
        A["TransformerModel"] --> B["TransformerEncoder"]
        A --> C["TransformerDecoder"]
        
        B --> D["EncoderLayer"]
        C --> E["DecoderLayer"]
        
        D --> F["MultiheadAttention"]
        D --> G["FeedForwardNetwork"]
        
        E --> H["Self MultiheadAttention"]
        E --> I["Encoder-Decoder MultiheadAttention"]
        E --> J["FeedForwardNetwork"]
    end
```

Sources: fairseq/models/fairseq_model.py, fairseq/modules/multihead_attention.py

## 2. Multi-head Attention Mechanism

At the heart of the Transformer architecture is the multi-head attention mechanism. This allows the model to jointly attend to information from different representation subspaces at different positions.

### 2.1 Multi-head Attention Implementation

The `MultiheadAttention` class in fairseq is a key module that implements this mechanism:

```mermaid
flowchart TD
    subgraph "MultiheadAttention Processing"
        A["Input Query/Key/Value"] --> B["Linear Projections"]
        B --> C["Split into Heads"]
        C --> D["Scaled Dot-Product Attention"]
        D --> E["Concatenate Heads"]
        E --> F["Final Linear Projection"]
        F --> G["Output"]
    end
```

The implementation in fairseq's `MultiheadAttention` class supports:
- Self-attention (where query = key = value)
- Encoder-decoder attention (where query comes from decoder, key/value from encoder)
- Several optimizations for training and inference

Key parameters:
- `embed_dim`: Embedding dimension
- `num_heads`: Number of attention heads
- `kdim/vdim`: Dimensions of key and value (defaults to `embed_dim`)
- `dropout`: Attention dropout probability

Sources: fairseq/modules/multihead_attention.py

### 2.2 Attention Computation

The main attention computation is implemented in the `forward` method of the `MultiheadAttention` class:

```mermaid
flowchart LR
    subgraph "Attention Computation"
        A["Query (Q)"] --> D["MatMul QK^T"]
        B["Key (K)"] --> D
        D --> E["Scale"]
        E --> F["Softmax"]
        F --> G["MatMul"]
        C["Value (V)"] --> G
        G --> H["Context Vectors"]
    end
```

The scaled dot-product attention is computed as:
1. Matrix multiplication of query and transposed key: `QK^T`
2. Scaling by `1/sqrt(d_k)` where `d_k` is the dimension of keys
3. Applying softmax to obtain attention weights
4. Matrix multiplication with value to get weighted context vectors

Sources: fairseq/modules/multihead_attention.py:469-782

## 3. TransformerModel Implementation

The `TransformerModel` class in fairseq implements the full Transformer architecture, consisting of an encoder and a decoder. It inherits from `FairseqEncoderDecoderModel`.

### 3.1 Model Components

```mermaid
classDiagram
    class BaseFairseqModel {
        <<abstract>>
        +build_model()
        +forward()
        +get_targets()
    }
    
    class FairseqEncoderDecoderModel {
        +encoder: FairseqEncoder
        +decoder: FairseqDecoder
        +forward()
    }
    
    class TransformerModel {
        +build_model()
        +forward()
        +upgrade_state_dict_named()
    }
    
    class TransformerEncoder {
        +layers: ModuleList
        +layer_norm: LayerNorm
        +forward()
    }
    
    class TransformerDecoder {
        +layers: ModuleList
        +layer_norm: LayerNorm
        +forward()
        +extract_features()
    }
    
    BaseFairseqModel <|-- FairseqEncoderDecoderModel
    FairseqEncoderDecoderModel <|-- TransformerModel
    TransformerModel *-- TransformerEncoder
    TransformerModel *-- TransformerDecoder
```

Sources: fairseq/models/fairseq_model.py:287-361

### 3.2 Encoder-Decoder Forward Pass

The Transformer model follows a standard encoder-decoder pattern:

1. The encoder processes the source sequence to create contextualized representations
2. The decoder generates the target sequence using both the encoder output and previously generated tokens

```mermaid
sequenceDiagram
    participant Input
    participant Encoder
    participant Decoder
    participant Output
    
    Input->>Encoder: Source tokens
    Encoder->>Encoder: Self-attention
    Encoder->>Decoder: Encoder outputs
    Decoder->>Decoder: Masked self-attention
    Decoder->>Decoder: Encoder-decoder attention
    Decoder->>Output: Generate output tokens
```

In the `forward` method, this is implemented as:
1. Pass source tokens through the encoder
2. Pass encoder output and previous target tokens through the decoder
3. Return decoder output

Sources: fairseq/models/fairseq_model.py:304-331

## 4. Encoder Implementation

The TransformerEncoder consists of multiple identical layers, each containing:
1. A multi-head self-attention mechanism
2. A position-wise feed-forward network
3. Layer normalization and residual connections

Each encoder layer processes the entire sequence in parallel, creating representations that capture the contextual relationships between tokens.

```mermaid
flowchart TD
    subgraph "TransformerEncoder"
        A["Input Embeddings"] --> B["Positional Encoding"]
        B --> C["Encoder Layer 1"]
        C --> D["..."]
        D --> E["Encoder Layer N"]
        E --> F["Layer Norm"]
        F --> G["Encoder Output"]
    end
    
    subgraph "Encoder Layer"
        H["Input"] --> I["Self-Attention"]
        I --> J["Add & Norm"]
        J --> K["Feed Forward"]
        K --> L["Add & Norm"]
        L --> M["Output"]
    end
```

Sources: fairseq/modules/multihead_attention.py, tests/test_multihead_attention.py

## 5. Decoder Implementation

The TransformerDecoder consists of multiple identical layers, each containing:
1. A masked multi-head self-attention mechanism (preventing attention to future positions)
2. A multi-head encoder-decoder attention mechanism
3. A position-wise feed-forward network
4. Layer normalization and residual connections

The decoder generates output tokens one at a time, using previously generated tokens and encoder context.

```mermaid
flowchart TD
    subgraph "TransformerDecoder"
        A["Target Embeddings"] --> B["Positional Encoding"]
        B --> C["Decoder Layer 1"]
        C --> D["..."]
        D --> E["Decoder Layer N"]
        E --> F["Layer Norm"]
        F --> G["Output Linear"]
        G --> H["Softmax"]
    end
    
    subgraph "Decoder Layer"
        I["Input"] --> J["Masked Self-Attention"]
        J --> K["Add & Norm"]
        K --> L["Encoder-Decoder Attention"]
        L --> M["Add & Norm"]
        M --> N["Feed Forward"]
        N --> O["Add & Norm"]
        O --> P["Output"]
    end
```

Sources: fairseq/modules/multihead_attention.py, tests/test_multihead_attention.py

## 6. Incremental Decoding for Generation

For text generation tasks, fairseq implements an optimized incremental decoding process where the decoder maintains its state across generation steps. This is particularly important for efficient inference.

```mermaid
flowchart LR
    subgraph "Incremental Decoding"
        A["Start Token"] --> B["Decoder State"]
        B --> C["Predict Next Token"]
        C --> D["Update State"]
        D --> E["Add to Generated Sequence"]
        E --> F["Stop?"]
        F -->|"No"| C
        F -->|"Yes"| G["Final Sequence"]
    end
```

The incremental state is managed through the `FairseqIncrementalDecoder` interface, which the `TransformerDecoder` implements. This interface provides methods to:
- Cache previous computations
- Reorder states during beam search
- Efficiently generate one token at a time

Sources: fairseq/models/fairseq_incremental_decoder.py:17-118

## 7. Configurability and Model Variants

Fairseq provides several pre-configured Transformer architectures, accessible through model registration. 

| Architecture Name | Description |
|-------------------|-------------|
| `transformer` | Base Transformer implementation |
| `transformer_iwslt_de_en` | Small configuration for IWSLT tasks |
| `transformer_wmt_en_de` | WMT configuration used by Vaswani et al. |
| `transformer_vaswani_wmt_en_de_big` | Larger WMT configuration |
| `transformer_vaswani_wmt_en_fr_big` | WMT English-French configuration |

These architectures can be easily used with the command-line tools like `fairseq-train` and `fairseq-generate`.

Example of how a Transformer model is tested in fairseq:

```mermaid
flowchart TD
    A["Create Test Data"] --> B["Preprocess Data"]
    B --> C["Create Model"]
    C --> D["Train Model"]
    D --> E["Generate With Model"]
    E --> F["Verify Outputs"]
```

Sources: tests/test_binaries.py:235-255

## 8. Performance Optimizations

Fairseq's Transformer implementation includes several optimizations for training and inference:

1. **Efficient Attention Computation**: Optimized matrix multiplications for attention scoring
2. **Incremental State Caching**: Avoids redundant computations during decoding
3. **XFormers Integration**: Optional integration with the XFormers library for more efficient attention
4. **FSDP Support**: Fully Sharded Data Parallel training for large models

These optimizations allow Transformer models to be trained efficiently on modern hardware and scale to very large model sizes.

Sources: fairseq/modules/multihead_attention.py:371-467, fairseq/distributed/fully_sharded_data_parallel.py

## 9. Example Usage

While the full transformer.py implementation isn't shown in the provided files, we can infer how to use it from the test files and model interfaces.

To train a Transformer model:

```bash
fairseq-train data-bin/wmt16_en_de \
    --arch transformer_wmt_en_de \
    --optimizer adam --lr 0.0005 \
    --label-smoothing 0.1 \
    --dropout 0.3 \
    --max-tokens 4096 \
    --min-lr 1e-09 \
    --lr-scheduler inverse_sqrt \
    --warmup-updates 4000 \
    --criterion label_smoothed_cross_entropy \
    --max-update 200000
```

For generation with a trained Transformer model:

```bash
fairseq-generate data-bin/wmt16_en_de \
    --path checkpoints/checkpoint_best.pt \
    --beam 5 --batch-size 128 \
    --remove-bpe
```

Sources: tests/test_binaries.py:240-254

## Conclusion

The Transformer model implementation in fairseq offers a powerful and flexible architecture for various sequence-to-sequence tasks. Its modular design allows for easy customization and extension, while optimizations enable efficient training and inference. Understanding the components described in this document will help you effectively use and modify Transformer models for your specific needs.

Sources: fairseq/models/fairseq_model.py, fairseq/modules/multihead_attention.py, fairseq/models/fairseq_encoder.py, fairseq/models/fairseq_decoder.py, fairseq/models/fairseq_incremental_decoder.py

---

# Page: RoBERTa and Masked Language Models

# RoBERTa and Masked Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/roberta/README.md](examples/roberta/README.md)
- [fairseq/data/encoders/fastbpe.py](fairseq/data/encoders/fastbpe.py)
- [fairseq/model_parallel/models/pipeline_parallel_transformer/__init__.py](fairseq/model_parallel/models/pipeline_parallel_transformer/__init__.py)
- [fairseq/model_parallel/models/pipeline_parallel_transformer/layers.py](fairseq/model_parallel/models/pipeline_parallel_transformer/layers.py)
- [fairseq/model_parallel/models/pipeline_parallel_transformer/model.py](fairseq/model_parallel/models/pipeline_parallel_transformer/model.py)
- [fairseq/models/masked_lm.py](fairseq/models/masked_lm.py)
- [fairseq/models/roberta/alignment_utils.py](fairseq/models/roberta/alignment_utils.py)
- [fairseq/models/roberta/hub_interface.py](fairseq/models/roberta/hub_interface.py)
- [fairseq/models/roberta/model.py](fairseq/models/roberta/model.py)
- [fairseq/models/transformer/transformer_decoder.py](fairseq/models/transformer/transformer_decoder.py)
- [fairseq/models/transformer/transformer_decoder_aug.py](fairseq/models/transformer/transformer_decoder_aug.py)
- [fairseq/modules/learned_positional_embedding.py](fairseq/modules/learned_positional_embedding.py)
- [fairseq/modules/positional_embedding.py](fairseq/modules/positional_embedding.py)
- [fairseq/modules/sinusoidal_positional_embedding.py](fairseq/modules/sinusoidal_positional_embedding.py)
- [fairseq/modules/transformer_sentence_encoder.py](fairseq/modules/transformer_sentence_encoder.py)
- [fairseq/modules/transformer_sentence_encoder_layer.py](fairseq/modules/transformer_sentence_encoder_layer.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_reproducibility.py](tests/test_reproducibility.py)
- [tests/test_roberta.py](tests/test_roberta.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page documents the implementation of RoBERTa (Robustly Optimized BERT Pretraining Approach) and masked language modeling in Fairseq. RoBERTa is an extension of BERT that modifies key hyperparameters and training methodology to improve performance. The primary pretraining task for RoBERTa is masked language modeling (MLM), where the model learns to predict tokens that have been masked in the input.

## Model Architecture Overview

RoBERTa is implemented in Fairseq as a subclass of `FairseqEncoderModel`, utilizing a transformer-based encoder architecture without a decoder component.

```mermaid
classDiagram
    class FairseqEncoderModel
    class RobertaModel
    class RobertaEncoder
    class TransformerEncoder
    class TransformerSentenceEncoder
    class RobertaLMHead
    class RobertaClassificationHead
    
    FairseqEncoderModel <|-- RobertaModel
    RobertaModel --> RobertaEncoder : "contains"
    RobertaModel --> RobertaClassificationHead : "contains_optional"
    RobertaEncoder --> TransformerEncoder : "builds_using"
    RobertaEncoder --> RobertaLMHead : "contains"
    TransformerEncoder --> TransformerSentenceEncoder : "wraps"
```

Sources: [fairseq/models/roberta/model.py:34-468](fairseq/models/roberta/model.py:34-468), [fairseq/modules/transformer_sentence_encoder.py:54-291](fairseq/modules/transformer_sentence_encoder.py:54-291)

The model architecture consists of several key components:

1. **RobertaModel**: The main model class that manages the encoder and optional classification heads.
2. **RobertaEncoder**: Wraps a TransformerEncoder and adds language modeling capabilities.
3. **TransformerSentenceEncoder**: Implements the core transformer architecture, including attention and feed-forward layers.
4. **RobertaLMHead**: Projects encoder outputs to vocabulary space for masked token prediction.
5. **RobertaClassificationHead**: Optional head for sentence-level classification tasks.

RoBERTa comes in several variants with different capacities:

| Architecture | Layers | Embed Dim | FFN Dim | Attn Heads |
|--------------|--------|-----------|---------|------------|
| roberta.base | 12     | 768       | 3072    | 12         |
| roberta.large| 24     | 1024      | 4096    | 16         |

Sources: [fairseq/models/roberta/model.py:627-700](fairseq/models/roberta/model.py:627-700)

## Masked Language Modeling Approach

Masked Language Modeling (MLM) is the primary pretraining objective for RoBERTa. The process works as follows:

```mermaid
flowchart LR
    A["Input Text"] --> B["BPE Tokenization"]
    B --> C["Mask Random Tokens (15%)"]
    C --> D["Transformer Encoder"]
    D --> E["RobertaLMHead"]
    E --> F["Predict Original Tokens"]
    F --> G["Compute Loss"]
    H["Original Tokens"] --> G
```

Sources: [fairseq/models/roberta/model.py:470-495](fairseq/models/roberta/model.py:470-495), [fairseq/models/masked_lm.py:30-305](fairseq/models/masked_lm.py:30-305)

The Masked Language Modeling approach:

1. Randomly mask approximately 15% of tokens in the input sequence
2. Feed the masked sequence through the transformer encoder
3. Use the RobertaLMHead to predict the original tokens at masked positions
4. Compute the cross-entropy loss between predictions and original tokens

The `RobertaLMHead` is implemented as follows:

```python
class RobertaLMHead(nn.Module):
    def __init__(self, embed_dim, output_dim, activation_fn, weight=None):
        super().__init__()
        self.dense = nn.Linear(embed_dim, embed_dim)
        self.activation_fn = utils.get_activation_fn(activation_fn)
        self.layer_norm = LayerNorm(embed_dim)
        
        if weight is None:
            weight = nn.Linear(embed_dim, output_dim, bias=False).weight
        self.weight = weight
        self.bias = nn.Parameter(torch.zeros(output_dim))
        
    def forward(self, features, masked_tokens=None, **kwargs):
        # Only project the masked tokens while training,
        # saves both memory and computation
        if masked_tokens is not None:
            features = features[masked_tokens, :]
            
        x = self.dense(features)
        x = self.activation_fn(x)
        x = self.layer_norm(x)
        # project back to size of vocabulary with bias
        x = F.linear(x, self.weight) + self.bias
        return x
```

Sources: [fairseq/models/roberta/model.py:470-495](fairseq/models/roberta/model.py:470-495)

## Model Implementation Details

RoBERTa's implementation in Fairseq consists of several key components working together:

```mermaid
flowchart TD
    subgraph "Model Initialization"
        A["register_model('roberta')"] --> B["RobertaModel.build_model"]
        B --> C["Create RobertaEncoder"]
        C --> D["Build TransformerEncoder"]
        D --> E["Initialize Embeddings"]
        D --> F["Create Transformer Layers"]
    end
    
    subgraph "Forward Pass"
        G["RobertaModel.forward"] --> H["RobertaEncoder.forward"]
        H --> I["TransformerSentenceEncoder.forward"]
        I --> J["Multiple Transformer Layers"]
        H --> K["RobertaLMHead (if not features_only)"]
    end
    
    subgraph "Prediction/Fine-tuning"
        L["Classification Head (optional)"] --> M["Sentence Level Tasks"]
        K --> N["Masked Token Prediction"]
    end
```

Sources: [fairseq/models/roberta/model.py:220-242](fairseq/models/roberta/model.py:220-242), [fairseq/models/roberta/model.py:536-625](fairseq/models/roberta/model.py:536-625)

### Key Implementation Features:

1. **Position Embeddings**: RoBERTa uses learned positional embeddings by default, unlike BERT which can use fixed sinusoidal embeddings.

   ```python
   self.embed_positions = PositionalEmbedding(
       self.max_seq_len,
       self.embedding_dim,
       padding_idx,
       learned=self.learned_pos_embedding,
   )
   ```

   Sources: [fairseq/modules/transformer_sentence_encoder.py:142-151](fairseq/modules/transformer_sentence_encoder.py:142-151), [fairseq/modules/positional_embedding.py:12-37](fairseq/modules/positional_embedding.py:12-37)

2. **Layer Normalization**: RoBERTa applies layer normalization to embeddings and within each transformer layer:

   ```python
   if self.emb_layer_norm is not None:
       x = self.emb_layer_norm(x)
   ```

   Sources: [fairseq/modules/transformer_sentence_encoder.py:260-261](fairseq/modules/transformer_sentence_encoder.py:260-261)

3. **Attention Mechanism**: Uses multi-head self-attention within each transformer layer:

   ```python
   x, _ = layer(
       x, self_attn_padding_mask=padding_mask, self_attn_mask=attn_mask
   )
   ```

   Sources: [fairseq/modules/transformer_sentence_encoder.py:277-279](fairseq/modules/transformer_sentence_encoder.py:277-279), [fairseq/modules/transformer_sentence_encoder_layer.py:109-139](fairseq/modules/transformer_sentence_encoder_layer.py:109-139)

4. **Weight Sharing**: RoBERTa can optionally share weights between the embedding layer and output projection:

   ```python
   self.lm_head = self.build_lm_head(
       embed_dim=args.encoder_embed_dim,
       output_dim=len(dictionary),
       activation_fn=args.activation_fn,
       weight=(
           self.sentence_encoder.embed_tokens.weight
           if not args.untie_weights_roberta
           else None
       ),
   )
   ```

   Sources: [fairseq/models/roberta/model.py:555-564](fairseq/models/roberta/model.py:555-564)

## Forward Pass and Inference

The forward pass for RoBERTa consists of these key steps:

1. **Tokenize and embed inputs**:
   ```python
   x, extra = self.encoder(src_tokens, features_only, return_all_hiddens, **kwargs)
   ```

2. **Apply classification head (if specified)**:
   ```python
   if classification_head_name is not None:
       x = self.classification_heads[classification_head_name](x)
   ```

3. **Return outputs and additional information**:
   ```python
   return x, extra
   ```

Sources: [fairseq/models/roberta/model.py:244-259](fairseq/models/roberta/model.py:244-259)

### The Encoder Forward Pass:

```python
def forward(self, src_tokens, features_only=False, return_all_hiddens=False, masked_tokens=None, **unused):
    x, extra = self.extract_features(src_tokens, return_all_hiddens=return_all_hiddens)
    if not features_only:
        x = self.output_layer(x, masked_tokens=masked_tokens)
    return x, extra
```

Sources: [fairseq/models/roberta/model.py:577-606](fairseq/models/roberta/model.py:577-606)

## HubInterface for Model Usage

RoBERTa provides a convenient hub interface for using pre-trained models:

```mermaid
flowchart LR
    A["RobertaHubInterface"] --> B["encode()"]
    A --> C["extract_features()"]
    A --> D["predict()"]
    A --> E["fill_mask()"]
    A --> F["disambiguate_pronoun()"]
    A --> G["extract_features_aligned_to_words()"]
```

Sources: [fairseq/models/roberta/hub_interface.py:14-235](fairseq/models/roberta/hub_interface.py:14-235)

The hub interface allows users to:

1. **Encode text into tokens**:
   ```python
   tokens = roberta.encode('Hello world!')
   ```

2. **Extract features** from the encoded text:
   ```python
   features = roberta.extract_features(tokens)
   ```

3. **Fill masked tokens** in a sentence:
   ```python
   roberta.fill_mask('The first Star wars movie came out in <mask>', topk=3)
   ```

4. **Make predictions** using fine-tuned classification heads:
   ```python
   prediction = roberta.predict('mnli', tokens).argmax()
   ```

Sources: [examples/roberta/README.md:92-150](examples/roberta/README.md:92-150)

## Fine-tuning for Downstream Tasks

RoBERTa can be fine-tuned for various downstream tasks by adding task-specific heads:

```python
def register_classification_head(self, name, num_classes=None, inner_dim=None, **kwargs):
    """Register a classification head."""
    if name in self.classification_heads:
        prev_num_classes = self.classification_heads[name].out_proj.out_features
        prev_inner_dim = self.classification_heads[name].dense.out_features
        if num_classes != prev_num_classes or inner_dim != prev_inner_dim:
            logger.warning(
                're-registering head "{}" with num_classes {} (prev: {}) '
                "and inner_dim {} (prev: {})".format(
                    name, num_classes, prev_num_classes, inner_dim, prev_inner_dim
                )
            )
    self.classification_heads[name] = RobertaClassificationHead(
        input_dim=self.args.encoder_embed_dim,
        inner_dim=inner_dim or self.args.encoder_embed_dim,
        num_classes=num_classes,
        activation_fn=self.args.pooler_activation_fn,
        pooler_dropout=self.args.pooler_dropout,
        q_noise=self.args.quant_noise_pq,
        qn_block_size=self.args.quant_noise_pq_block_size,
        do_spectral_norm=self.args.spectral_norm_classification_head,
    )
```

Sources: [fairseq/models/roberta/model.py:329-352](fairseq/models/roberta/model.py:329-352), [examples/roberta/README.md:146-150](examples/roberta/README.md:146-150)

The classification head uses the first token (`<s>`) representation for sentence-level classification:

```python
def forward(self, features, **kwargs):
    x = features[:, 0, :]  # take <s> token (equiv. to [CLS])
    x = self.dropout(x)
    x = self.dense(x)
    x = self.activation_fn(x)
    x = self.dropout(x)
    x = self.out_proj(x)
    return x
```

Sources: [fairseq/models/roberta/model.py:526-533](fairseq/models/roberta/model.py:526-533)

## Available Pre-trained Models

Fairseq provides several pre-trained RoBERTa models:

| Model | Description | Parameters | 
|-------|-------------|------------|
| roberta.base | RoBERTa using BERT-base architecture | 125M |
| roberta.large | RoBERTa using BERT-large architecture | 355M |
| roberta.large.mnli | roberta.large finetuned on MNLI | 355M |
| roberta.large.wsc | roberta.large finetuned on WSC | 355M |

Sources: [examples/roberta/README.md:20-27](examples/roberta/README.md:20-27)

## Conclusion

RoBERTa in Fairseq provides a robust implementation of the masked language modeling approach with flexible architecture options. The model architecture builds on BERT but with optimized training methodology. The implementation leverages Fairseq's modular structure, allowing for easy customization and extension while providing convenient interfaces for both training and using pre-trained models.

---

# Page: Speech Models (Wav2Vec2)

# Speech Models (Wav2Vec2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/speech_recognition/new/decoders/flashlight_decoder.py](examples/speech_recognition/new/decoders/flashlight_decoder.py)
- [examples/speech_recognition/w2l_decoder.py](examples/speech_recognition/w2l_decoder.py)
- [examples/speech_to_text/docs/covost_example.md](examples/speech_to_text/docs/covost_example.md)
- [examples/wav2vec/README.md](examples/wav2vec/README.md)
- [examples/wav2vec/config/pretraining/wav2vec2_conformer_base_librispeech.yaml](examples/wav2vec/config/pretraining/wav2vec2_conformer_base_librispeech.yaml)
- [examples/wav2vec/config/pretraining/wav2vec2_conformer_large_librivox.yaml](examples/wav2vec/config/pretraining/wav2vec2_conformer_large_librivox.yaml)
- [fairseq/clib/libnat_cuda/edit_dist.cu](fairseq/clib/libnat_cuda/edit_dist.cu)
- [fairseq/config/model/wav2vec/vq_wav2vec_gumbel.yaml](fairseq/config/model/wav2vec/vq_wav2vec_gumbel.yaml)
- [fairseq/criterions/wav2vec_criterion.py](fairseq/criterions/wav2vec_criterion.py)
- [fairseq/data/add_target_dataset.py](fairseq/data/add_target_dataset.py)
- [fairseq/data/audio/raw_audio_dataset.py](fairseq/data/audio/raw_audio_dataset.py)
- [fairseq/data/text_compressor.py](fairseq/data/text_compressor.py)
- [fairseq/hub_utils.py](fairseq/hub_utils.py)
- [fairseq/model_parallel/megatron_trainer.py](fairseq/model_parallel/megatron_trainer.py)
- [fairseq/models/nat/levenshtein_utils.py](fairseq/models/nat/levenshtein_utils.py)
- [fairseq/models/speech_to_text/hub_interface.py](fairseq/models/speech_to_text/hub_interface.py)
- [fairseq/models/speech_to_text/s2t_wav_transformer.py](fairseq/models/speech_to_text/s2t_wav_transformer.py)
- [fairseq/models/speech_to_text/xm_transformer.py](fairseq/models/speech_to_text/xm_transformer.py)
- [fairseq/models/text_to_speech/__init__.py](fairseq/models/text_to_speech/__init__.py)
- [fairseq/models/text_to_speech/hub_interface.py](fairseq/models/text_to_speech/hub_interface.py)
- [fairseq/models/text_to_speech/vocoder.py](fairseq/models/text_to_speech/vocoder.py)
- [fairseq/models/wav2vec/wav2vec.py](fairseq/models/wav2vec/wav2vec.py)
- [fairseq/models/wav2vec/wav2vec2.py](fairseq/models/wav2vec/wav2vec2.py)
- [fairseq/models/wav2vec/wav2vec2_asr.py](fairseq/models/wav2vec/wav2vec2_asr.py)
- [fairseq/tasks/audio_pretraining.py](fairseq/tasks/audio_pretraining.py)
- [fairseq_cli/score.py](fairseq_cli/score.py)

</details>



## Purpose and Scope

This document covers the Wav2Vec2 speech models in fairseq, which are self-supervised learning frameworks for speech representation. It explains the architecture, implementation, training methodology, and available pre-trained models. For speech-to-text translation models see [Speech-to-Text Models](#3.1), and for text-to-speech models see [Text-to-Speech Models](#6.3).

## Overview

Wav2Vec2 is a framework for self-supervised learning of speech representations from raw audio, introduced in [wav2vec 2.0: A Framework for Self-Supervised Learning of Speech Representations](https://arxiv.org/abs/2006.11477). It learns representations by masking the speech input in the latent space and solving a contrastive task over quantized speech representations.

Key features of Wav2Vec2 models include:

- Self-supervised learning on unlabeled audio data
- Quantization of latent representations for discrete units
- Masking mechanism to learn context-independent speech representations
- Supports both Transformer and Conformer architectures
- Fine-tuning capabilities for downstream tasks like ASR (Automatic Speech Recognition)
- Multilingual variants (XLSR) trained on multiple languages

Sources: [examples/wav2vec/README.md:1-11](), [fairseq/models/wav2vec/wav2vec2.py:1-40]()

## Architecture

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "Wav2Vec2Model"
        A["Raw Audio Input"] --> B["Feature Extractor"]
        B --> C["Feature Projection"]
        C --> D["Masking"]
        D --> E["Encoder\n(Transformer/Conformer)"]
        E --> F["Final Projection"]
        C --> G["Quantizer"] 
        G --> H["Contrastive Loss"]
        F --> H
    end

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

Sources: [fairseq/models/wav2vec/wav2vec2.py:308-417]()

### Main Components

#### 1. Feature Extractor

The feature extractor consists of a stack of 1D convolutional layers that process raw audio waveforms to extract meaningful features. It transforms the input audio from time-domain to a latent representation.

```mermaid
flowchart LR
    A["Raw Audio\n(B×T)"] --> B["ConvFeatureExtractionModel"]
    B --> C["Extracted Features\n(B×T'×C)"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
```

Sources: [fairseq/models/wav2vec/wav2vec2.py:314-322]()

#### 2. Encoder (Transformer/Conformer)

The encoder processes the masked features to learn contextual representations. It can be either a Transformer or a Conformer, depending on the configuration.

```mermaid
flowchart TD
    subgraph "EncoderOptions"
        T["TransformerEncoder"] 
        C["ConformerEncoder"]
    end
    
    A["Masked Features"] --> E{"layer_type?"}
    E -->|transformer| T
    E -->|conformer| C
    T --> F["Encoded Representations"]
    C --> F
    
    style A fill:white,stroke:black
    style E fill:white,stroke:black
    style T fill:white,stroke:black
    style C fill:white,stroke:black
    style F fill:white,stroke:black
```

Sources: [fairseq/models/wav2vec/wav2vec2.py:404-407](), [fairseq/models/wav2vec/wav2vec2.py:69-72]()

#### 3. Quantizer

The quantizer converts continuous latent representations into discrete codes, which are used for the contrastive task during pretraining.

```mermaid
flowchart LR
    A["Features"] --> B["GumbelVectorQuantizer"]
    B --> C["Quantized Representations"]
    B --> D["Codebook"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
```

Sources: [fairseq/models/wav2vec/wav2vec2.py:363-377]()

#### 4. Masking Mechanism

The masking mechanism is a key component of the self-supervised learning approach. It applies two types of masking:

1. Feature masking - Applied to time steps
2. Channel masking - Applied to feature channels

```mermaid
flowchart TD
    A["Input Features"] --> B["apply_mask()"]
    B -->|feature_mask| C["Masked Time Steps"]
    B -->|channel_mask| D["Masked Channels"]
    C --> E["Combined Masked Features"]
    D --> E
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [fairseq/models/wav2vec/wav2vec2.py:429-498]()

## Implementation Details

### Core Classes

#### Wav2Vec2Model

The main model class implementing the Wav2Vec2 architecture, registered as `wav2vec2`.

```python
@register_model("wav2vec2", dataclass=Wav2Vec2Config)
class Wav2Vec2Model(BaseFairseqModel):
    # Model implementation
```

Sources: [fairseq/models/wav2vec/wav2vec2.py:308-312]()

#### Wav2VecEncoder

An encoder wrapper for using Wav2Vec2 in downstream tasks like ASR.

```python
class Wav2VecEncoder(FairseqEncoder):
    # Encoder implementation for downstream tasks
```

Sources: [fairseq/models/wav2vec/wav2vec2_asr.py:369-373]()

#### Wav2VecCtc

A model for CTC-based ASR fine-tuning.

```python
@register_model("wav2vec_ctc", dataclass=Wav2Vec2CtcConfig)
class Wav2VecCtc(BaseFairseqModel):
    # Implementation for CTC-based ASR
```

Sources: [fairseq/models/wav2vec/wav2vec2_asr.py:208-212]()

#### Wav2Vec2Seq2SeqModel

A model for sequence-to-sequence ASR fine-tuning.

```python
@register_model("wav2vec_seq2seq", dataclass=Wav2Vec2Seq2SeqConfig)
class Wav2Vec2Seq2SeqModel(FairseqEncoderDecoderModel):
    # Implementation for seq2seq ASR
```

Sources: [fairseq/models/wav2vec/wav2vec2_asr.py:323-327]()

### Integration with fairseq Framework

Wav2Vec2 is integrated into the fairseq framework through tasks, criterions, and datasets:

```mermaid
flowchart TD
    A["AudioPretrainingTask"] --> B["Wav2Vec2Model"]
    C["Wav2vecCriterion"] --> B
    B --> D["RawAudioDataset"]
    
    E["ASR_Task"] --> F["Wav2VecCtc/Wav2Vec2Seq2SeqModel"]
    F --> G["Fine-tuning"]
    
    B --> F
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

Sources: [fairseq/tasks/audio_pretraining.py:102-104](), [fairseq/criterions/wav2vec_criterion.py:38-40](), [fairseq/data/audio/raw_audio_dataset.py:30-32]()

## Training Methodology

### Self-supervised Pretraining

The pretraining process involves:

1. Extracting features from raw audio
2. Applying masking to the latent representations
3. Quantizing the unmasked features
4. Learning to predict masked features using a contrastive task

```mermaid
flowchart TD
    A["Raw Audio"] --> B["Feature Extraction"]
    B --> C["Apply Masking"]
    B --> D["Feature Quantization"]
    C --> E["Transformer/Conformer Encoder"]
    E --> F["Predict Masked Representations"]
    D --> G["Contrastive Loss"]
    F --> G
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

Sources: [examples/wav2vec/README.md:70-105](), [fairseq/criterions/wav2vec_criterion.py:46-63]()

### Fine-tuning for ASR

After pretraining, the model can be fine-tuned for downstream tasks like ASR:

```mermaid
flowchart TD
    A["Pretrained Wav2Vec2"] --> B["Remove Quantizer"]
    B --> C{"Fine-tuning Approach"}
    C -->|CTC| D["Wav2VecCtc"]
    C -->|Seq2Seq| E["Wav2Vec2Seq2SeqModel"]
    D --> F["CTC Loss"]
    E --> G["Cross-Entropy Loss"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

Sources: [examples/wav2vec/README.md:150-180](), [fairseq/models/wav2vec/wav2vec2_asr.py:210-268]()

## Data Processing

### Audio Dataset

The RawAudioDataset and its subclasses (FileAudioDataset, BinarizedAudioDataset) handle loading and processing of audio data:

```mermaid
classDiagram
    class FairseqDataset {
        <<interface>>
    }
    
    class RawAudioDataset {
        +sample_rate
        +max_sample_size
        +min_sample_size
        +normalize
        +__getitem__(index)
        +collater(samples)
    }
    
    class FileAudioDataset {
        +fnames
        +sizes
        +__getitem__(index)
    }
    
    class BinarizedAudioDataset {
        +fnames
        +sizes
        +__getitem__(index)
    }
    
    FairseqDataset <|-- RawAudioDataset
    RawAudioDataset <|-- FileAudioDataset
    RawAudioDataset <|-- BinarizedAudioDataset
```

Sources: [fairseq/data/audio/raw_audio_dataset.py:30-134](), [fairseq/data/audio/raw_audio_dataset.py:236-346](), [fairseq/data/audio/raw_audio_dataset.py:349-432]()

### Data Flow During Training

```mermaid
flowchart TD
    A["Audio Files"] --> B["FileAudioDataset/BinarizedAudioDataset"]
    B --> C["Extract Waveforms"]
    C --> D["Apply Normalization"]
    D --> E["Batch Samples"]
    E --> F["Wav2Vec2Model"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
```

Sources: [fairseq/data/audio/raw_audio_dataset.py:99-128](), [fairseq/tasks/audio_pretraining.py:118-164]()

## Configuration Options

Wav2Vec2 provides numerous configuration options through dataclasses:

### Model Configuration (Wav2Vec2Config)

| Parameter | Description | Default |
|-----------|-------------|---------|
| extractor_mode | Feature extractor mode | "default" |
| encoder_layers | Number of encoder layers | 12 |
| encoder_embed_dim | Encoder embedding dimension | 768 |
| encoder_ffn_embed_dim | Encoder FFN embedding dimension | 3072 |
| encoder_attention_heads | Number of encoder attention heads | 12 |
| activation_fn | Activation function | "gelu" |
| layer_type | Layer type in encoder (transformer/conformer) | "transformer" |
| dropout | Dropout probability | 0.1 |
| attention_dropout | Attention dropout probability | 0.1 |
| activation_dropout | Activation dropout probability | 0.0 |
| encoder_layerdrop | Probability of dropping an encoder layer | 0.0 |
| mask_length | Mask length | 10 |
| mask_prob | Probability of masking a token | 0.65 |
| mask_selection | How to choose masks | "static" |

Sources: [fairseq/models/wav2vec/wav2vec2.py:44-306]()

### ASR Configuration (Wav2Vec2CtcConfig, Wav2Vec2Seq2SeqConfig)

| Parameter | Description | Default |
|-----------|-------------|---------|
| w2v_path | Path to pretrained wav2vec 2.0 model | (required) |
| no_pretrained_weights | If true, does not load pretrained weights | false |
| apply_mask | Apply masking during fine-tuning | false |
| freeze_finetune_updates | Don't finetune wav2vec for this many updates | 0 |
| decoder_embed_dim | Decoder embedding dimension (for seq2seq) | 768 |
| decoder_ffn_embed_dim | Decoder FFN embedding dimension (for seq2seq) | 3072 |
| decoder_layers | Number of decoder layers (for seq2seq) | 6 |

Sources: [fairseq/models/wav2vec/wav2vec2_asr.py:38-201](), [fairseq/models/wav2vec/wav2vec2_asr.py:272-320]()

## Pre-trained Models

Multiple pre-trained models are available for Wav2Vec2:

### Base Models

| Model | Dataset | Parameters | Download Link |
|-------|---------|------------|--------------|
| Wav2Vec 2.0 Base | Librispeech | ~95M | [download](https://dl.fbaipublicfiles.com/fairseq/wav2vec/wav2vec_small.pt) |
| Wav2Vec 2.0 Large | Librispeech | ~317M | [download](https://dl.fbaipublicfiles.com/fairseq/wav2vec/libri960_big.pt) |
| Wav2Vec 2.0 Large (LV-60) | Libri-Light | ~317M | [download](https://dl.fbaipublicfiles.com/fairseq/wav2vec/wav2vec_vox_new.pt) |

### Multilingual Models (XLSR)

| Model | Architecture | Hours | Languages | Datasets | Download Link |
|-------|--------------|-------|-----------|----------|---------------|
| XLSR-53 | Large | 56k | 53 | MLS, CommonVoice, BABEL | [download](https://dl.fbaipublicfiles.com/fairseq/wav2vec/xlsr_53_56k.pt) |

Sources: [examples/wav2vec/README.md:13-42](), [examples/wav2vec/README.md:45-68]()

## Usage Examples

### Pretraining

```bash
# Base model
fairseq-hydra-train \
    task.data=/path/to/data \
    --config-dir /path/to/fairseq-py/examples/wav2vec/config/pretraining \
    --config-name wav2vec2_base_librispeech
    
# Large model
fairseq-hydra-train \
    task.data=/path/to/data \
    --config-dir /path/to/fairseq-py/examples/wav2vec/config/pretraining \
    --config-name wav2vec2_large_librivox
    
# Conformer model
fairseq-hydra-train \
    task.data=/path/to/data \
    --config-dir /path/to/fairseq-py/examples/wav2vec/config/pretraining \
    --config-name wav2vec2_conformer_large_librivox
    --attn-type espnet --pos-enc-type ${POS_ENC_TYPE}
```

Sources: [examples/wav2vec/README.md:100-148]()

### Fine-tuning for ASR

```bash
fairseq-hydra-train \
    distributed_training.distributed_port=$PORT \
    task.data=/path/to/data \
    model.w2v_path=/path/to/model.pt \
    --config-dir /path/to/fairseq-py/examples/wav2vec/config/finetuning \
    --config-name base_100h
```

Sources: [examples/wav2vec/README.md:164-180]()

### Inference and Evaluation

For ASR inference with a language model:

```bash
python examples/speech_recognition/infer.py /path/to/data --task audio_finetuning \
--nbest 1 --path /path/to/model --gen-subset $subset --results-path /path/to/save/results/for/sclite --w2l-decoder kenlm \
--lm-model /path/to/kenlm.bin --lm-weight 2 --word-score -1 --sil-weight 0 --criterion ctc --labels ltr --max-tokens 4000000 \
--post-process letter
```

Sources: [examples/wav2vec/README.md:192-201]()

### Using with 🤗 Transformers

```python
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
import soundfile as sf

# Load pretrained model
processor = Wav2Vec2Processor.from_pretrained("facebook/wav2vec2-base-960h")
model = Wav2Vec2ForCTC.from_pretrained("facebook/wav2vec2-base-960h")

# Load audio
audio_input, sample_rate = sf.read("audio.wav")

# Process
input_values = processor(audio_input, sampling_rate=sample_rate, return_tensors="pt").input_values

# Inference
logits = model(input_values).logits
predicted_ids = torch.argmax(logits, dim=-1)
transcription = processor.decode(predicted_ids[0])
```

Sources: [examples/wav2vec/README.md:202-252]()

## Integration with Other Models

### Speech-to-Text Translation

Wav2Vec2 can be used as an encoder for speech-to-text translation models:

```mermaid
flowchart TD
    A["Raw Audio"] --> B["Wav2VecEncoderWithAdaptor"]
    B --> C["TransformerDecoder"]
    C --> D["Target Text"]
    
    subgraph "XMTransformerModel"
        B
        C
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
```

Sources: [fairseq/models/speech_to_text/xm_transformer.py:267-293](), [fairseq/models/speech_to_text/xm_transformer.py:489-494]()

### Decoding with KenLM

Integration with external language models for improved ASR:

```mermaid
flowchart TD
    A["Wav2Vec2 ASR Model"] --> B["Emissions"]
    B --> C["W2lKenLMDecoder"]
    C --> D["LexiconDecoder"]
    E["KenLM Language Model"] --> D
    F["Lexicon"] --> D
    D --> G["Transcription"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

Sources: [examples/speech_recognition/w2l_decoder.py:97-102](), [examples/speech_recognition/w2l_decoder.py:125-177]()

## Conclusion

Wav2Vec2 is a powerful self-supervised learning framework for speech processing that has shown impressive results across various speech tasks. It supports different architectures and can be fine-tuned for downstream applications like ASR. The fairseq implementation provides a flexible, modular system that can be extended for different use cases.

---

# Page: Other Model Architectures

# Other Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairseq/incremental_decoding_utils.py](fairseq/incremental_decoding_utils.py)
- [fairseq/models/fairseq_decoder.py](fairseq/models/fairseq_decoder.py)
- [fairseq/models/fairseq_encoder.py](fairseq/models/fairseq_encoder.py)
- [fairseq/models/fairseq_incremental_decoder.py](fairseq/models/fairseq_incremental_decoder.py)
- [fairseq/models/fairseq_model.py](fairseq/models/fairseq_model.py)
- [fairseq/models/fconv.py](fairseq/models/fconv.py)
- [fairseq/models/fconv_lm.py](fairseq/models/fconv_lm.py)
- [fairseq/models/fconv_self_att.py](fairseq/models/fconv_self_att.py)
- [fairseq/models/lightconv.py](fairseq/models/lightconv.py)
- [fairseq/models/lightconv_lm.py](fairseq/models/lightconv_lm.py)
- [fairseq/models/lstm.py](fairseq/models/lstm.py)
- [fairseq/models/transformer_lm.py](fairseq/models/transformer_lm.py)
- [fairseq/modules/__init__.py](fairseq/modules/__init__.py)
- [fairseq/modules/character_token_embedder.py](fairseq/modules/character_token_embedder.py)
- [fairseq/modules/dynamic_convolution.py](fairseq/modules/dynamic_convolution.py)
- [fairseq/modules/dynamicconv_layer/dynamicconv_layer.py](fairseq/modules/dynamicconv_layer/dynamicconv_layer.py)
- [fairseq/modules/lightconv_layer/lightconv_layer.py](fairseq/modules/lightconv_layer/lightconv_layer.py)
- [fairseq/modules/lightweight_convolution.py](fairseq/modules/lightweight_convolution.py)
- [fairseq/modules/unfold.py](fairseq/modules/unfold.py)
- [tests/test_binaries.py](tests/test_binaries.py)
- [tests/test_character_token_embedder.py](tests/test_character_token_embedder.py)

</details>



This page documents alternative model architectures in Fairseq beyond the Transformer models described in [Transformer Models](#3.1) and [RoBERTa and Masked Language Models](#3.2). These architectures include LSTM-based models, Fully Convolutional Networks (FConv), and Lightweight/Dynamic Convolution models. While Transformer-based architectures have become dominant for many NLP tasks, these alternative architectures remain valuable for specific use cases, historical comparisons, and resource-constrained environments.

## Model Architecture Hierarchy

The alternative model architectures in Fairseq follow the same inheritance pattern as other models in the codebase, extending the base `FairseqEncoderDecoderModel` class or other base classes like `FairseqLanguageModel`. This ensures a consistent interface for training and inference across all model types.

```mermaid
classDiagram
    BaseFairseqModel <|-- FairseqEncoderDecoderModel
    BaseFairseqModel <|-- FairseqLanguageModel
    
    FairseqEncoderDecoderModel <|-- LSTMModel
    FairseqEncoderDecoderModel <|-- FConvModel
    FairseqEncoderDecoderModel <|-- LightConvModel
    
    FairseqLanguageModel <|-- FConvLanguageModel
    FairseqLanguageModel <|-- LightConvLanguageModel
    
    class BaseFairseqModel {
        +forward()
        +get_normalized_probs()
    }
    
    class FairseqEncoderDecoderModel {
        +encoder: FairseqEncoder
        +decoder: FairseqDecoder
        +forward()
    }
    
    class LSTMModel {
        +build_model()
    }
    
    class FConvModel {
        +build_model()
    }
    
    class LightConvModel {
        +build_model()
    }
```

Sources: [fairseq/models/fairseq_model.py:39-225](). [fairseq/models/lstm.py:27-205](). [fairseq/models/fconv.py:29-138](). [fairseq/models/lightconv.py:34-311]().

## LSTM-based Architecture

The LSTM-based architecture in Fairseq (`LSTMModel`) provides a sequence-to-sequence model using LSTM cells for both encoder and decoder, with optional attention mechanisms in the decoder.

### Architecture Overview

```mermaid
graph TD
    subgraph "LSTMModel"
        A["Input Embeddings"] --> B["LSTMEncoder"]
        B --> C["Encoder Hidden States"]
        D["Previous Output Tokens"] --> E["Decoder Embeddings"]
        E --> F["LSTMDecoder"]
        C --> F
        F --> G["Output Probabilities"]
    end
    
    subgraph "LSTMEncoder"
        B1["Embedding Layer"] --> B2["Dropout"]
        B2 --> B3["LSTM Layers"]
        B3 --> B4["Bidirectional?"]
        B4 --> C
    end
    
    subgraph "LSTMDecoder"
        F1["Embedding Layer"] --> F2["Dropout"]
        F2 --> F3["LSTM Layers"]
        F3 --> F4["Attention Layer"]
        F4 --> F5["FC Layer"]
        F5 --> G
    end
```

Sources: [fairseq/models/lstm.py:27-205](). [fairseq/models/lstm.py:208-347](). [fairseq/models/lstm.py:385-666]().

### LSTMEncoder

The `LSTMEncoder` is responsible for encoding the source sequence:

- Accepts source tokens and their lengths as input
- Embeds tokens and applies dropout
- Processes through one or more LSTM layers
- Supports bidirectional processing (optional)
- Returns encoder outputs, final hidden states, and padding mask

Key parameters:
- `embed_dim`: Embedding dimension
- `hidden_size`: LSTM hidden dimension
- `num_layers`: Number of LSTM layers
- `bidirectional`: Whether to use bidirectional encoding

Sources: [fairseq/models/lstm.py:208-347]().

### LSTMDecoder

The `LSTMDecoder` processes the encoder outputs and generates the target sequence:

- Accepts previous output tokens and encoder output
- Embeds tokens and applies dropout
- Processes through LSTM layers
- Applies attention to encoder outputs (optional)
- Projects to the output vocabulary distribution

Key features:
- Supports incremental decoding for efficient inference
- Implements `FairseqIncrementalDecoder` for caching states
- Supports adaptive softmax for efficient large vocabulary handling

Sources: [fairseq/models/lstm.py:385-666](). [fairseq/models/fairseq_incremental_decoder.py:17-119]().

### AttentionLayer

The attention mechanism in the LSTM decoder:

```mermaid
graph TD
    A["Decoder Hidden State"] --> B["Compute Attention Scores"]
    C["Encoder Outputs"] --> B
    B --> D["Softmax"]
    D --> E["Apply Attention Weights"]
    E --> F["Concatenate with Hidden State"]
    F --> G["Linear Projection"]
    G --> H["tanh"]
    H --> I["Context Vector"]
```

Sources: [fairseq/models/lstm.py:349-383]().

### Available LSTM Architectures

Fairseq provides the following pre-defined LSTM architectures:

| Architecture Name | Description | Key Parameters |
|-------------------|-------------|----------------|
| `lstm` | Base LSTM model | Default parameters |
| `lstm_wiseman_iwslt_de_en` | Designed for IWSLT datasets | 256 embed dim, 1 layer |
| `lstm_luong_wmt_en_de` | Designed for WMT datasets | 1000 embed dim, 4 layers |

Sources: [fairseq/models/lstm.py:700-755]().

## Fully Convolutional Models (FConv)

The Fully Convolutional Model (`FConvModel`) implements the architecture described in "Convolutional Sequence to Sequence Learning" (Gehring et al., 2017), which uses convolutional neural networks for both encoder and decoder.

### Architecture Overview

```mermaid
graph TD
    subgraph "FConvModel"
        A["Input Embeddings"] --> B["FConvEncoder"]
        B --> C["Encoder Outputs"]
        D["Previous Output Tokens"] --> E["Decoder Embeddings"]
        E --> F["FConvDecoder"]
        C --> F
        F --> G["Output Probabilities"]
    end
    
    subgraph "FConvEncoder"
        B1["Token + Position Embeddings"] --> B2["FC Layer"]
        B2 --> B3["CNN Layers + GLU"]
        B3 --> B4["Residual Connections"]
        B4 --> B5["FC Layer"]
        B5 --> C
    end
    
    subgraph "FConvDecoder"
        F1["Token + Position Embeddings"] --> F2["FC Layer"]
        F2 --> F3["Linearized CNN Layers + GLU"]
        F3 --> F4["Attention Layer"]
        F4 --> F5["Residual Connections"]
        F5 --> F6["FC Layers"]
        F6 --> G
    end
```

Sources: [fairseq/models/fconv.py:29-138](). [fairseq/models/fconv.py:141-323](). [fairseq/models/fconv.py:380-633]().

### FConvEncoder

The `FConvEncoder` processes the source sequence through a series of convolutional layers:

- Embeds tokens and adds positional embeddings
- Projects to the convolution input dimension
- Applies multiple convolutional layers with GLU activations
- Supports residual connections between layers
- Projects back to embedding dimension

Convolutional specification format:
```
[(output_dim, kernel_size, residual_level), ...]
```

Sources: [fairseq/models/fconv.py:141-323]().

### FConvDecoder

The `FConvDecoder` uses linearized convolutions for autoregressive decoding:

- Embeds tokens and adds positional embeddings
- Projects to convolution input dimension
- Applies linearized convolutions with GLU activations
- Applies attention to encoder outputs at specified layers
- Supports residual connections
- Projects to output vocabulary distribution

The attention mechanism can be applied to any subset of layers, making the architecture flexible for different tasks.

Sources: [fairseq/models/fconv.py:380-633]().

### Available FConv Architectures

| Architecture Name | Description | Convolution Specification |
|-------------------|-------------|---------------------------|
| `fconv` | Base FConv model | 20 layers, 512 channels, kernel size 3 |
| `fconv_iwslt_de_en` | For IWSLT datasets | 4 encoder layers, 3 decoder layers, 256 channels |
| `fconv_wmt_en_de` | For WMT datasets | Multi-layer with increasing channel sizes (512→1024→2048) |

Sources: [fairseq/models/fconv.py:699-752]().

## LightConv and DynamicConv Models

The LightConv and DynamicConv models implement the architecture described in "Pay Less Attention with Lightweight and Dynamic Convolutions" (Wu et al., 2019). These models replace the self-attention mechanism in Transformers with more efficient convolution-based alternatives.

### Architecture Overview

```mermaid
graph TD
    subgraph "LightConvModel"
        A["Input Embeddings"] --> B["LightConvEncoder"]
        B --> C["Encoder Outputs"]
        D["Previous Output Tokens"] --> E["Decoder Embeddings"]
        E --> F["LightConvDecoder"]
        C --> F
        F --> G["Output Probabilities"]
    end
    
    subgraph "Convolutional Block"
        CB1["Layer Norm"] --> CB2["Conv Type"]
        CB2 -->|"LightConv"| CB3["Fixed Weight Conv"]
        CB2 -->|"DynamicConv"| CB4["Dynamic Weight Conv"]
        CB3 --> CB5["GLU Activation"]
        CB4 --> CB5
        CB5 --> CB6["Dropout"]
        CB6 --> CB7["Residual Connection"]
    end
    
    subgraph "Encoder/Decoder Layer"
        L1["Self Attention Block"] --> L2["Layer Norm"]
        L2 --> L3["Convolutional Block"]
        L3 --> L4["Layer Norm"]
        L4 --> L5["FFN"]
        L5 --> L6["Residual Connection"]
    end
```

Sources: [fairseq/models/lightconv.py:34-311](). [fairseq/modules/lightweight_convolution.py:15-398](). [fairseq/modules/dynamic_convolution.py:22-361]().

### LightConv vs DynamicConv

The key difference between LightConv and DynamicConv is how convolution weights are generated:

1. **LightConv**: Uses fixed, learned convolution weights that are shared across all time steps
2. **DynamicConv**: Dynamically generates convolution weights based on the current input, which makes it more expressive but computationally more expensive

Both variants support:
- Multi-head implementation similar to multi-head attention
- Weight softmax normalization
- Weight dropout for regularization

Sources: [fairseq/modules/lightweight_convolution.py:50-129](). [fairseq/modules/dynamic_convolution.py:75-177]().

### Implementation Details

The implementation includes two versions of each convolution type:

1. CUDA-optimized implementations (`LightconvLayer` and `DynamicconvLayer`) for training
2. PyTorch native implementations (`LightweightConv1dTBC` and `DynamicConv1dTBC`) as fallbacks

For efficient inference, the implementations support:
- Incremental decoding with state caching
- Two computational modes: unfolded and expanded
- Integration with the Fairseq incremental state system

Sources: [fairseq/modules/lightconv_layer/lightconv_layer.py:35-138](). [fairseq/modules/dynamicconv_layer/dynamicconv_layer.py:36-137](). [fairseq/incremental_decoding_utils.py:12-51]().

### Available Architectures

The framework provides various pre-defined architectures:

| Architecture Name | Description | Key Features |
|-------------------|-------------|--------------|
| `lightconv_iwslt_de_en` | LightConv for IWSLT | No GLU activation |
| `dynamicconv_iwslt_de_en` | DynamicConv for IWSLT | No GLU activation |
| `lightconv_wmt16_en_de` | LightConv for WMT16 | With GLU activation |
| `dynamicconv_wmt16_en_de` | DynamicConv for WMT16 | With GLU activation |

Sources: [fairseq/models/lightconv.py:398-640](). [fairseq/models/lightconv.py:66-78]().

## Character Token Embedder

The `CharacterTokenEmbedder` provides a way to represent words through character-level convolutional networks, which can be useful for handling out-of-vocabulary words and morphologically rich languages.

```mermaid
graph TD
    A["Word Tokens"] --> B["Character Encoding"]
    B --> C["Character Embeddings"]
    C --> D["Multiple Parallel CNNs"]
    D --> E["Max Pooling"]
    E --> F["Highway Network"]
    F --> G["Projection Layer"]
    G --> H["Word Representations"]
```

Key features:
- Character embeddings of size 257 (all ASCII characters plus padding/special symbols)
- Multiple parallel CNN filters with different widths to capture character n-grams
- Highway networks to allow information flow
- Projection to output embedding dimension

The embedder can be used in place of traditional word embeddings in various model architectures.

Sources: [fairseq/modules/character_token_embedder.py:22-176](). [fairseq/modules/character_token_embedder.py:179-214](). [tests/test_character_token_embedder.py:13-44]().

## Integration with Fairseq Framework

All these model architectures integrate with the Fairseq framework through consistent interfaces:

```mermaid
graph TD
    A["Model Registration"] --> B["@register_model decorator"]
    B --> C["Model Building"]
    C --> D["add_args() for CLI arguments"]
    C --> E["build_model() factory method"]
    E --> F["BaseFairseqModel derived classes"]
    F --> G["Common Training/Inference Interface"]
    
    subgraph "Incremental Decoding Support"
        H["FairseqIncrementalDecoder"] --> I["@with_incremental_state decorator"]
        I --> J["get_incremental_state() / set_incremental_state()"]
        J --> K["State Caching for Efficient Inference"]
    end
```

This consistent interface allows all model architectures to:
- Be instantiated through the Fairseq CLI
- Work with the standard training and evaluation pipelines
- Support efficient inference with beam search
- Share optimizers, learning rate schedulers, and other training components

Sources: [fairseq/models/fairseq_model.py:39-225](). [fairseq/models/fairseq_encoder.py:26-92](). [fairseq/models/fairseq_decoder.py:13-105](). [fairseq/models/fairseq_incremental_decoder.py:17-119]().

## Performance Characteristics

These alternative architectures offer different trade-offs compared to Transformer models:

| Architecture | Strengths | Limitations |
|--------------|-----------|-------------|
| LSTM | Memory-efficient, good for smaller datasets | Limited parallelization, harder to capture long-range dependencies |
| FConv | Parallelizable, captures local context well | Fixed receptive field, does not adapt to content |
| LightConv | More efficient than self-attention, flexible receptive field | Slightly lower performance than Transformer on large datasets |
| DynamicConv | Content-dependent receptive field, competitive with self-attention | More computationally expensive than LightConv |

These characteristics make these architectures valuable alternatives for specific use cases, especially when computational resources are limited or when working with specialized tasks.

Sources: [fairseq/models/lstm.py:27-205](). [fairseq/models/fconv.py:29-138](). [fairseq/models/lightconv.py:34-311]().

---

# Page: Generation and Inference

# Generation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/pointer_generator/pointer_generator_src/transformer_pg.py](examples/pointer_generator/pointer_generator_src/transformer_pg.py)
- [examples/speech_recognition/infer.py](examples/speech_recognition/infer.py)
- [examples/translation_moe/translation_moe_src/mean_pool_gating_network.py](examples/translation_moe/translation_moe_src/mean_pool_gating_network.py)
- [fairseq/models/transformer/transformer_encoder.py](fairseq/models/transformer/transformer_encoder.py)
- [fairseq/modules/transformer_layer.py](fairseq/modules/transformer_layer.py)
- [fairseq/optim/amp_optimizer.py](fairseq/optim/amp_optimizer.py)
- [fairseq/search.py](fairseq/search.py)
- [fairseq/sequence_generator.py](fairseq/sequence_generator.py)
- [fairseq_cli/eval_lm.py](fairseq_cli/eval_lm.py)
- [fairseq_cli/generate.py](fairseq_cli/generate.py)
- [fairseq_cli/interactive.py](fairseq_cli/interactive.py)
- [fairseq_cli/validate.py](fairseq_cli/validate.py)
- [tests/test_amp_optimizer.py](tests/test_amp_optimizer.py)
- [tests/test_export.py](tests/test_export.py)
- [tests/test_sequence_generator.py](tests/test_sequence_generator.py)

</details>



This page documents the generation and inference system in the Fairseq codebase, which enables sequence generation from trained models. This system is responsible for decoding outputs using methods like beam search, handling model ensembles, and providing various search strategies for optimized generation. For training-related components, see [Core Training System](#2).

## Overview

The generation and inference system takes trained models and produces output sequences (e.g., translations, summaries, or speech transcriptions) by iteratively predicting tokens. The system supports various generation strategies such as beam search, sampling, and constrained decoding, along with model ensembling for improved prediction quality.

```mermaid
flowchart TD
    A["FairseqTask.build_generator()"] --> B["SequenceGenerator"]
    B --> C["Search Strategy"]
    B --> D["EnsembleModel"]
    D --> E["Model 1"]
    D --> F["Model 2...N"]
    
    subgraph "CLI Tools"
        G["fairseq-generate"]
        H["fairseq-interactive"]
        I["fairseq-eval-lm"]
    end
    
    G --> B
    H --> B
    I --> J["SequenceScorer"]
    
    C --> K["BeamSearch"]
    C --> L["LengthConstrainedBeamSearch"]
    C --> M["LexicallyConstrainedBeamSearch"]
    C --> N["DiverseBeamSearch"]
    C --> O["Sampling"]
```

Sources: [fairseq/sequence_generator.py:20-150](). [fairseq/search.py:20-100](). [fairseq_cli/generate.py:163-169]().

## Core Components

### SequenceGenerator

The `SequenceGenerator` is the primary class responsible for generating output sequences from models. It manages the decoding process, handles beam search, applies constraints, and produces the final output sequences.

```mermaid
classDiagram
    class SequenceGenerator {
        +models
        +tgt_dict
        +beam_size
        +max_len_a/b
        +min_len
        +normalize_scores
        +len_penalty
        +unk_penalty
        +temperature
        +search
        +forward(sample)
        +_generate(sample, prefix_tokens, constraints)
        +finalize_hypos()
    }
    
    class EnsembleModel {
        +models
        +forward_encoder()
        +forward_decoder()
        +reorder_encoder_out()
    }
    
    class Search {
        <<abstract>>
        +step()
        +set_src_lengths()
    }
    
    SequenceGenerator --> EnsembleModel : uses
    SequenceGenerator --> Search : uses
```

Sources: [fairseq/sequence_generator.py:20-750]().

Key features of `SequenceGenerator`:

1. **Initialization Parameters**:
   - `beam_size`: Number of beams for beam search (default: 1)
   - `max_len_a/b`: Generates sequences of max length `ax + b`, where `x` is the source length
   - `min_len`: Minimum length of generated output
   - `normalize_scores`: Whether to normalize scores by sequence length
   - `len_penalty`: Length penalty factor (`< 1.0` favors shorter, `> 1.0` favors longer)
   - `unk_penalty`: Unknown word penalty
   - `temperature`: Controls the sharpness of the distribution
   - `search_strategy`: Search algorithm to use (e.g., beam search, sampling)

2. **Generation Process**:
   - Encodes source sequences using model encoders
   - Initializes the beam search state
   - Iteratively predicts next tokens and updates beam state
   - Handles finalization of completed hypotheses
   - Applies scoring and penalties
   - Returns the final set of hypotheses

Sources: [fairseq/sequence_generator.py:138-204](). [fairseq/sequence_generator.py:206-594]().

### EnsembleModel

The `EnsembleModel` class wraps multiple models into a single model interface for model ensemble decoding. This allows the decoder to combine predictions from multiple models to improve generation quality.

```mermaid
flowchart TD
    A["EnsembleModel"] --> B["Model 1"]
    A --> C["Model 2"]
    A --> D["Model N"]
    
    A --> E["forward_encoder()"]
    A --> F["forward_decoder()"]
    A --> G["reorder_encoder_out()"]
    A --> H["reorder_incremental_state()"]
    
    subgraph "For Each Model"
        E --> I["encoder outputs"]
        F --> J["decoder outputs + attention"]
        K["Combine logits"] --> L["Average predictions"]
    end
```

Sources: [fairseq/sequence_generator.py:760-912]().

Key operations:
- Forwarding inputs through all encoders in the ensemble
- Forwarding decoder inputs and getting scores from all models
- Averaging predictions (logits) from multiple models
- Handling incremental state for efficient decoding

### Search Strategies

Fairseq provides various search strategies that define how the decoder explores the output space during generation:

```mermaid
classDiagram
    class Search {
        <<abstract>>
        +tgt_dict
        +step()
        +init_constraints()
        +update_constraints()
        +prune_sentences()
    }
    
    class BeamSearch {
        +step()
    }
    
    class LengthConstrainedBeamSearch {
        +min_len_a/b
        +max_len_a/b
        +step()
    }
    
    class LexicallyConstrainedBeamSearch {
        +constraint_states
        +step()
        +step_sentence()
    }
    
    class DiverseBeamSearch {
        +num_groups
        +diversity_strength
        +step()
    }
    
    class Sampling {
        +sampling_topk
        +sampling_topp
        +step()
    }
    
    Search <|-- BeamSearch
    Search <|-- LengthConstrainedBeamSearch
    Search <|-- LexicallyConstrainedBeamSearch
    Search <|-- DiverseBeamSearch
    Search <|-- Sampling
```

Sources: [fairseq/search.py:20-103](). [fairseq/search.py:104-147](). [fairseq/search.py:149-210](). [fairseq/search.py:212-526](). [fairseq/search.py:528-551](). [fairseq/search.py:553-696](). [fairseq/search.py:699-763]().

1. **BeamSearch**: Standard beam search algorithm that maintains a fixed number of hypotheses.

2. **PrefixConstrainedBeamSearch**: Allows specifying constraints on what tokens can be generated at each step.

3. **LexicallyConstrainedBeamSearch**: Implements constrained beam search to ensure specific words appear in the output.

4. **LengthConstrainedBeamSearch**: Uses source length to constrain the minimum and maximum output length.

5. **DiverseBeamSearch**: Promotes diversity in the beam by grouping hypotheses and penalizing similarities.

6. **Sampling**: Implements sampling-based approaches including top-k and nucleus (top-p) sampling.

## Generation Process Workflow

The following diagram illustrates the detailed workflow during a generation operation:

```mermaid
sequenceDiagram
    participant User as "CLI/API"
    participant Gen as "SequenceGenerator"
    participant Model as "EnsembleModel"
    participant Search as "SearchStrategy"
    
    User->>Gen: forward(sample)
    Gen->>Model: forward_encoder(net_input)
    Model-->>Gen: encoder_outputs
    
    loop For each step until max_len or EOS
        Gen->>Model: forward_decoder(tokens[:step+1], encoder_out)
        Model-->>Gen: lprobs, attention_scores
        Gen->>Gen: apply penalties (UNK, length, etc.)
        Gen->>Search: step(lprobs, scores)
        Search-->>Gen: candidate_scores, indices, beam_indices
        Gen->>Gen: handle finished hypotheses
        Gen->>Gen: update tokens and scores
        Gen->>Model: reorder_incremental_state
    end
    
    Gen->>Gen: finalize and sort hypotheses
    Gen-->>User: return finalized hypotheses
```

Sources: [fairseq/sequence_generator.py:206-594]().

Key steps in the generation process:

1. **Encoder Forward Pass**: Process input sequence through the encoder
2. **Initialization**: Initialize beam state and buffers
3. **Iterative Decoding**: For each step in sequence generation:
   - Generate token probabilities using the decoder
   - Apply penalties and constraints
   - Select top candidates using the search strategy
   - Update beam state
   - Handle finished hypotheses
4. **Finalization**: Sort and finalize hypotheses
5. **Return Results**: Return the completed translations/generations

## Command-line Interface Tools

Fairseq provides several command-line tools for generation and inference:

### fairseq-generate

Used for batch generation from processed data with a trained model.

```mermaid
flowchart TD
    A["fairseq-generate"] --> B["Load model"]
    B --> C["Load data"]
    C --> D["Initialize generator"]
    D --> E["Process batches"]
    E --> F["Generate outputs"]
    F --> G["Score outputs"]
    G --> H["Print results"]
```

Sources: [fairseq_cli/generate.py:28-65](). [fairseq_cli/generate.py:164-205]().

Key features:
- Batch processing of test data
- Support for model ensembles and language models
- Output formatting with source, target, and hypothesis
- Evaluation metrics calculation

### fairseq-interactive

Enables real-time inference with trained models for interactive use.

```mermaid
flowchart TD
    A["fairseq-interactive"] --> B["Load model"]
    B --> C["Initialize generator"]
    C --> D["Read input buffer"]
    D --> E["Create batches"]
    E --> F["Generate hypothesis"]
    F --> G["Format and display"]
    G --> D
```

Sources: [fairseq_cli/interactive.py:40-108](). [fairseq_cli/interactive.py:108-334]().

Key features:
- Interactive input processing
- Buffered reading of input lines
- On-the-fly tokenization and BPE
- Support for constrained decoding

### fairseq-eval-lm

Evaluates language models by calculating perplexity and other metrics.

```mermaid
flowchart TD
    A["fairseq-eval-lm"] --> B["Load model"]
    B --> C["Initialize scorer"]
    C --> D["Process batches"]
    D --> E["Calculate token probabilities"]
    E --> F["Compute perplexity"]
    F --> G["Report metrics"]
```

Sources: [fairseq_cli/eval_lm.py:37-201](). [fairseq_cli/eval_lm.py:236-336]().

Key features:
- Perplexity calculation
- Token probability analysis
- Word statistics

## Advanced Features

### Constrained Decoding

Fairseq supports several forms of constrained decoding:

1. **Lexically Constrained Decoding**: Ensures specific phrases appear in the output.
   - Implemented in `LexicallyConstrainedBeamSearch`
   - Uses constraint states to track which constraints have been met
   - Dynamically allocates beam entries to make progress on constraints

2. **Prefix-Constrained Decoding**: Forces the output to begin with specific tokens.
   - Implemented using `prefix_tokens` parameter in `SequenceGenerator._generate`
   - Useful for guided generation and interactive refinement

3. **Length-Constrained Decoding**: Controls output length based on source length.
   - Implemented in `LengthConstrainedBeamSearch`
   - Uses min/max length parameters

Sources: [fairseq/search.py:212-526](). [fairseq/sequence_generator.py:596-628]().

### Ensemble Decoding

The `EnsembleModel` supports decoding with multiple models:

1. **Model Combination**: Averages log probabilities from multiple models for improved accuracy.
2. **Handling Heterogeneous Models**: Supports models with different architectures or parameters.
3. **Incremental State Management**: Efficiently manages incremental states for all models.

Sources: [fairseq/sequence_generator.py:760-912]().

### N-gram Blocking

N-gram repeat blocking prevents the generation of repetitive phrases:

```python
# Example usage
generator = SequenceGenerator(models, tgt_dict, beam_size=5, no_repeat_ngram_size=3)
```

This prevents any 3-gram from appearing more than once in the generated output.

Sources: [fairseq/sequence_generator.py:109-112](). [fairseq/sequence_generator.py:421-422]().

### Diverse Beam Search

Promotes diversity in generation by:

1. **Group-Based Decoding**: Divides the beam into groups 
2. **Diversity Penalty**: Penalizes similar choices across groups
3. **Cumulative Penalty**: Optionally increases penalty for similar prefixes

Sources: [fairseq/search.py:553-696]().

### Sampling-Based Generation

Supports various sampling methods:

1. **Top-K Sampling**: Samples from the top-k most likely tokens
2. **Top-P (Nucleus) Sampling**: Samples from the minimal set of tokens whose cumulative probability exceeds a threshold
3. **Temperature Sampling**: Adjusts the sharpness of the distribution before sampling

Sources: [fairseq/search.py:699-763]().

## Integration with Models

The generation system is designed to work with any Fairseq sequence model that follows the encoder-decoder pattern. Key integration points include:

```mermaid
flowchart TD
    A["Task.build_generator()"] --> B["SequenceGenerator"]
    C["Task.inference_step()"] --> B
    
    B --> D["Model.encoder.forward()"]
    B --> E["Model.decoder.forward()"]
    B --> F["Model.get_normalized_probs()"]
    
    subgraph "Transformer Integration"
        G["TransformerEncoder"]
        H["TransformerDecoder"]
        I["TransformerModel"]
    end
    
    D --> G
    E --> H
    F --> I
```

Sources: [fairseq/sequence_generator.py:280-281](). [fairseq/sequence_generator.py:360-374](). [fairseq/models/transformer/transformer_encoder.py:135-266]().

The generation system expects models to provide:

1. **Forward methods**: For encoder and decoder components
2. **Incremental decoding support**: For efficient token-by-token generation
3. **Normalized probabilities**: To obtain token likelihoods
4. **Reordering methods**: To handle beam reordering during generation

## Performance Considerations

1. **Batch Processing**: All generation happens in batches for better GPU utilization
2. **Incremental Decoding**: Reuses past computations to avoid redundant operations
3. **Early Stopping**: Ends generation once all hypotheses are finished
4. **Beam Pruning**: Removes finished sentences from the batch

Sources: [fairseq/sequence_generator.py:341-375](). [fairseq/sequence_generator.py:478-516]().

## Usage Examples

### Basic Generation

To generate outputs from a trained model:

```bash
fairseq-generate $DATA_DIR \
    --path $MODEL_PATH \
    --beam 5 \
    --lenpen 1.0 \
    --batch-size 128
```

### Interactive Generation

For real-time translation or text generation:

```bash
fairseq-interactive $DATA_DIR \
    --path $MODEL_PATH \
    --beam 5 \
    --source-lang $SRC \
    --target-lang $TGT
```

### Language Model Evaluation

To evaluate a language model:

```bash
fairseq-eval-lm $DATA_DIR \
    --path $MODEL_PATH \
    --batch-size 64 \
    --gen-subset test
```

Sources: [fairseq_cli/generate.py:401-413](). [fairseq_cli/interactive.py:333-347](). [fairseq_cli/eval_lm.py:339-347]().

---

# Page: Sequence Generator

# Sequence Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/pointer_generator/pointer_generator_src/transformer_pg.py](examples/pointer_generator/pointer_generator_src/transformer_pg.py)
- [examples/translation_moe/translation_moe_src/mean_pool_gating_network.py](examples/translation_moe/translation_moe_src/mean_pool_gating_network.py)
- [fairseq/models/transformer/transformer_encoder.py](fairseq/models/transformer/transformer_encoder.py)
- [fairseq/modules/transformer_layer.py](fairseq/modules/transformer_layer.py)
- [fairseq/optim/amp_optimizer.py](fairseq/optim/amp_optimizer.py)
- [fairseq/search.py](fairseq/search.py)
- [fairseq/sequence_generator.py](fairseq/sequence_generator.py)
- [tests/test_amp_optimizer.py](tests/test_amp_optimizer.py)
- [tests/test_export.py](tests/test_export.py)
- [tests/test_sequence_generator.py](tests/test_sequence_generator.py)

</details>



The Sequence Generator is a core component in Fairseq responsible for generating output sequences from encoder-decoder models. It implements beam search and other decoding algorithms used during inference in sequence-to-sequence tasks such as machine translation, text summarization, and conditional text generation.

For information about how to use the generator through command-line tools, see [CLI Tools for Generation](#4.2).

## Architecture Overview

```mermaid
flowchart TB
    subgraph "Generation System"
        SequenceGenerator["SequenceGenerator\n(sequence_generator.py)"]
        SearchStrategy["Search Strategy Interface\n(search.py)"]
        EnsembleModel["EnsembleModel\n(sequence_generator.py)"]
        NGramRepeatBlock["NGramRepeatBlock\n(ngram_repeat_block.py)"]
    end
    
    subgraph "Model Architecture"
        FairseqModel["FairseqModel"]
        TransformerModel["TransformerModel"]
        FairseqIncrementalDecoder["FairseqIncrementalDecoder"]
    end
    
    subgraph "Command-line Interface"
        GenerateCommand["fairseq-generate"]
        InteractiveCommand["fairseq-interactive"]
    end
    
    GenerateCommand --> SequenceGenerator
    InteractiveCommand --> SequenceGenerator
    SequenceGenerator --> EnsembleModel
    SequenceGenerator --> SearchStrategy
    SequenceGenerator -.-> NGramRepeatBlock: "optional"
    EnsembleModel --> FairseqModel
    FairseqModel --> FairseqIncrementalDecoder
    TransformerModel --> FairseqModel
```

Sources:
- [fairseq/sequence_generator.py:20-142](fairseq/sequence_generator.py:20-142)
- [fairseq/sequence_generator.py:760-812](fairseq/sequence_generator.py:760-812)
- [fairseq/search.py:20-102](fairseq/search.py:20-102)

## Core Components

### SequenceGenerator Class

The `SequenceGenerator` class orchestrates the generation process. It receives one or more models, wraps them in an `EnsembleModel`, and uses a search algorithm to generate sequences.

Key initialization parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `models` | List of models (usually just one) | Required |
| `tgt_dict` | Target dictionary for output tokens | Required |
| `beam_size` | Number of beams for beam search | 1 |
| `max_len_a/b` | Maximum length = ax + b, where x is source length | 0, 200 |
| `min_len` | Minimum generation length | 1 |
| `normalize_scores` | Normalize scores by length | True |
| `len_penalty` | Length penalty factor (>1 favors longer sequences) | 1.0 |
| `unk_penalty` | Unknown word penalty (>0 produces fewer unks) | 0.0 |
| `temperature` | Controls randomness (>1 more random, <1 more deterministic) | 1.0 |
| `no_repeat_ngram_size` | Blocks repeated n-grams of this size | 0 |
| `search_strategy` | Algorithm for selecting tokens | BeamSearch |

Sources:
- [fairseq/sequence_generator.py:20-132](fairseq/sequence_generator.py:20-132)

### EnsembleModel

The `EnsembleModel` class wraps multiple models to enable ensemble decoding, combining predictions from multiple models. Key methods include:

- `forward_encoder`: Runs the encoder of each model on the input
- `forward_decoder`: Runs the decoder of each model and averages the outputs
- `reorder_encoder_out`: Reorders encoder outputs for beam search
- `reorder_incremental_state`: Reorders incremental state for beam search

```python
class EnsembleModel(nn.Module):
    def __init__(self, models):
        # Wrap multiple models for ensemble decoding
        self.models = nn.ModuleList(models)
        self.models_size = len(models)
        # ...
```

Sources:
- [fairseq/sequence_generator.py:760-912](fairseq/sequence_generator.py:760-912)

### Search Strategies

Different algorithms for token selection during generation:

```mermaid
classDiagram
    Search <|-- BeamSearch
    Search <|-- DiverseBeamSearch
    Search <|-- Sampling
    Search <|-- LexicallyConstrainedBeamSearch
    Search <|-- PrefixConstrainedBeamSearch
    Search <|-- LengthConstrainedBeamSearch
    
    class Search {
        +step(step, lprobs, scores)
        +set_src_lengths(src_lengths)
        +init_constraints(batch_constraints, beam_size)
        +prune_sentences(batch_idxs)
        +update_constraints(active_hypos)
    }
    
    class BeamSearch {
        +step(step, lprobs, scores)
    }
    
    class Sampling {
        +step(step, lprobs, scores)
        -sampling_topk: int
        -sampling_topp: float
    }
    
    class DiverseBeamSearch {
        +step(step, lprobs, scores)
        -diversity_strength: float
        -num_groups: int
    }
```

Sources:
- [fairseq/search.py:20-102](fairseq/search.py:20-102)
- [fairseq/search.py:104-146](fairseq/search.py:104-146)
- [fairseq/search.py:553-697](fairseq/search.py:553-697)
- [fairseq/search.py:700-857](fairseq/search.py:700-857)

## Generation Process

The core generation process is implemented in the `_generate` method of `SequenceGenerator`:

```mermaid
flowchart TD
    A["_generate(sample, prefix_tokens, constraints, bos_token)"] --> B["Initialize tensors:\n- scores: torch.zeros(bsz*beam, max_len+1)\n- tokens: torch.zeros(bsz*beam, max_len+2)\n- attn: Optional[Tensor]"]
    B --> C["Compute encoder output:\nencoder_outs = self.model.forward_encoder(net_input)"]
    C --> D["Initialize first token:\ntokens[:, 0] = eos or bos_token"]
    D --> E["For step in range(max_len + 1)"]
    E --> F["Get next token probabilities:\nlprobs, avg_attn = model.forward_decoder(tokens[:, :step+1])"]
    F --> G["Apply constraints:\n- min/max length\n- prefix tokens\n- n-gram blocking"]
    G --> H["Select next tokens:\nscores_buf, indices_buf, beams_buf = search.step()"]
    H --> I["Identify completed sequences:\neos_bbsz_idx = mask where indices = eos"]
    I --> J["Finalize completed hypotheses:\nfinalized_sents = finalize_hypos()"]
    J --> K["Remove finished sentences from batch"]
    K --> L{"num_remaining_sent > 0?"}
    L -->|"Yes"| M["Reorder states for active hypotheses"]
    M --> E
    L -->|"No"| N["Sort finalized hypotheses by score\nreturn finalized"]
    
    style E loop
```

Sources:
- [fairseq/sequence_generator.py:206-594](fairseq/sequence_generator.py:206-594)

### Key Steps in Generation

1. **Initialization**: Set up data structures and compute encoder output
   ```python
   # Initialize scores, tokens, and attention tensors
   scores = torch.zeros(bsz * beam_size, max_len + 1).to(src_tokens).float()
   tokens = torch.zeros(bsz * beam_size, max_len + 2).to(src_tokens).long().fill_(self.pad)
   tokens[:, 0] = self.eos if bos_token is None else bos_token
   ```

2. **Forward Pass**: For each step, get next-token probabilities
   ```python
   lprobs, avg_attn_scores = self.model.forward_decoder(
       tokens[:, : step + 1],
       encoder_outs,
       incremental_states,
       self.temperature,
   )
   ```

3. **Constraints Application**: Apply various constraints to the probability distribution
   ```python
   # Example: Minimum length constraint
   if step < self.min_len:
       lprobs[:, self.eos] = -math.inf  # prevent EOS before min_len
   
   # Example: N-gram blocking
   if self.repeat_ngram_blocker is not None:
       lprobs = self.repeat_ngram_blocker(tokens, lprobs, bsz, beam_size, step)
   ```

4. **Token Selection**: Use search strategy to select next tokens
   ```python
   cand_scores, cand_indices, cand_beams = self.search.step(
       step,
       lprobs.view(bsz, -1, self.vocab_size),
       scores.view(bsz, beam_size, -1)[:, :, :step],
   )
   ```

5. **Hypothesis Finalization**: Finalize completed sequences
   ```python
   finalized_sents = self.finalize_hypos(
       step,
       eos_bbsz_idx,
       eos_scores,
       tokens,
       scores,
       finalized,
       finished,
       beam_size,
       attn,
       src_lengths,
       max_len,
   )
   ```

Sources:
- [fairseq/sequence_generator.py:340-375](fairseq/sequence_generator.py:340-375)
- [fairseq/sequence_generator.py:395-422](fairseq/sequence_generator.py:395-422)
- [fairseq/sequence_generator.py:425-431](fairseq/sequence_generator.py:425-431)
- [fairseq/sequence_generator.py:456-469](fairseq/sequence_generator.py:456-469)

## Beam Search Algorithm

The standard beam search algorithm is implemented in the `BeamSearch` class:

```mermaid
flowchart LR
    A["Input:\n- lprobs: token probabilities\n- scores: previous scores"] --> B["Combine scores:\nlprobs + scores[:,:,step-1]"]
    B --> C["Find top-k candidates:\ntopk(lprobs.view(bsz, -1))"]
    C --> D["Convert to indices and beams:\nbeams = indices / vocab_size\nindices = indices % vocab_size"]
    D --> E["Return:\n- scores_buf\n- indices_buf\n- beams_buf"]
```

The key function is `step`, which:
1. Combines previous scores with current token probabilities
2. Selects the top-k candidates based on score
3. Returns the selected scores, token indices, and beam indices

Sources:
- [fairseq/search.py:104-146](fairseq/search.py:104-146)

## Output Format

The output of the Sequence Generator is a list of lists, where the outer list corresponds to input sentences and the inner list contains hypotheses for each sentence:

```python
[  # List of sentences
    [  # List of hypotheses for sentence 1
        {  # Hypothesis 1
            "tokens": tensor,          # Generated token IDs
            "score": float,            # Score of the hypothesis
            "attention": tensor,       # Attention weights (if available)
            "alignment": tensor,       # Alignment information
            "positional_scores": tensor # Score for each token position
        },
        # More hypotheses...
    ],
    # More sentences...
]
```

Sources:
- [fairseq/sequence_generator.py:717-725](fairseq/sequence_generator.py:717-725)

## Advanced Features

### N-gram Repetition Blocking

When `no_repeat_ngram_size > 0`, the generator prevents repetition of n-grams:

```python
if no_repeat_ngram_size > 0:
    self.repeat_ngram_blocker = NGramRepeatBlock(no_repeat_ngram_size)
else:
    self.repeat_ngram_blocker = None

# During generation:
if self.repeat_ngram_blocker is not None:
    lprobs = self.repeat_ngram_blocker(tokens, lprobs, bsz, beam_size, step)
```

Sources:
- [fairseq/sequence_generator.py:109-112](fairseq/sequence_generator.py:109-112)
- [fairseq/sequence_generator.py:421-422](fairseq/sequence_generator.py:421-422)

### Diverse Beam Search

The `DiverseBeamSearch` strategy divides the beam into groups and applies a diversity penalty to promote variability:

```python
class DiverseBeamSearch(Search):
    def __init__(self, tgt_dict, num_groups, diversity_strength, 
                diversity_discount=1.0, candidate_multiple=1):
        # Initialize diverse beam search
        self.num_groups = num_groups
        self.diversity_strength = -diversity_strength
        # ...
```

Sources:
- [fairseq/search.py:553-697](fairseq/search.py:553-697)

### Constrained Decoding

Several search strategies support constrained decoding:

1. **LexicallyConstrainedBeamSearch**: Enforces specific tokens to appear in the output
2. **PrefixConstrainedBeamSearch**: Enforces specific prefixes in the output
3. **LengthConstrainedBeamSearch**: Controls the length of generated sequences

Sources:
- [fairseq/search.py:212-526](fairseq/search.py:212-526)
- [fairseq/search.py:149-209](fairseq/search.py:149-209)
- [fairseq/search.py:529-550](fairseq/search.py:529-550)

## Usage Example

Here's how to use the Sequence Generator:

```python
# Create the sequence generator
generator = SequenceGenerator(
    [model],                # List of models 
    tgt_dict,               # Target dictionary
    beam_size=5,            # Beam size
    max_len_b=200,          # Maximum length
    min_len=1,              # Minimum length
    normalize_scores=True,  # Normalize by length
    len_penalty=1.0,        # Length penalty
)

# Prepare input sample
sample = {
    "net_input": {
        "src_tokens": src_tokens,        # [batch, seq_len]
        "src_lengths": src_lengths,      # [batch]
    }
}

# Generate sequences
hypos = generator.forward(sample)

# Process output
for i, sent_hypos in enumerate(hypos):
    best_hypo = sent_hypos[0]  # Top hypothesis
    tokens = best_hypo["tokens"]
    text = tgt_dict.string(tokens)
    print(f"Generated: {text}")
```

Sources:
- [fairseq/sequence_generator.py:137-186](fairseq/sequence_generator.py:137-186)
- [fairseq/sequence_generator.py:189-204](fairseq/sequence_generator.py:189-204)

## Integration with Fairseq Models

The Sequence Generator works with any model that implements the required encoder-decoder interface:

```mermaid
flowchart TD
    SequenceGenerator["SequenceGenerator"] --> EnsembleModel["EnsembleModel"]
    EnsembleModel --> Model1["Model 1"]
    EnsembleModel --> Model2["Model 2 (optional)"]
    
    subgraph "Model Structure"
        Model1 --> Encoder1["model.encoder"]
        Model1 --> Decoder1["model.decoder"]
        Model2 --> Encoder2["model.encoder"]
        Model2 --> Decoder2["model.decoder"]
    end
    
    Encoder1 --> EncoderOut1["encoder_out\n(dictionary with tensors)"]
    Decoder1 --> DecoderOut1["decoder_out\n(logits, attention)"]
    
    EncoderOut1 --> DecoderInput["decoder_input"]
    DecoderOut1 --> Probabilities["token_probabilities"]
    Probabilities --> SearchStrategy["search_strategy.step()"]
    SearchStrategy --> NextTokens["next_tokens"]
```

The key interfaces are:
- `model.encoder.forward_torchscript`: Produces encoder outputs
- `model.decoder.forward`: Takes encoder outputs and previous tokens, produces next-token probabilities
- `model.decoder.reorder_incremental_state`: Reorders decoder state for beam search

Sources:
- [fairseq/sequence_generator.py:804-807](fairseq/sequence_generator.py:804-807)
- [fairseq/sequence_generator.py:810-858](fairseq/sequence_generator.py:810-858)
- [fairseq/sequence_generator.py:900-912](fairseq/sequence_generator.py:900-912)

## TorchScript Compatibility

The Sequence Generator and its components are designed to be TorchScript-compatible, allowing for deployment in production environments without Python dependencies:

```python
# Script the sequence generator
scripted_generator = torch.jit.script(generator)

# Save for later use
scripted_generator.save("sequence_generator.pt")

# Load in production
loaded_generator = torch.jit.load("sequence_generator.pt")
```

Sources:
- [fairseq/sequence_generator.py:137-138](fairseq/sequence_generator.py:137-138)
- [fairseq/sequence_generator.py:188-189](fairseq/sequence_generator.py:188-189)
- [tests/test_sequence_generator.py:132-132](tests/test_sequence_generator.py:132-132)

---

# Page: CLI Tools for Generation

# CLI Tools for Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/speech_recognition/infer.py](examples/speech_recognition/infer.py)
- [fairseq_cli/eval_lm.py](fairseq_cli/eval_lm.py)
- [fairseq_cli/generate.py](fairseq_cli/generate.py)
- [fairseq_cli/interactive.py](fairseq_cli/interactive.py)
- [fairseq_cli/validate.py](fairseq_cli/validate.py)

</details>



This document provides an overview of the command-line interface (CLI) tools in fairseq for generating text and evaluating models. These tools enable users to perform inference with trained models, interact with models in real-time, and evaluate language model performance. For information about the sequence generator implementation used by these tools, see [Sequence Generator](#4.1).

## Overview of Generation CLI Tools

Fairseq provides several command-line tools that enable inference with trained models:

1. **fairseq-generate**: Processes pre-processed data with a trained model, producing translations or other target sequences
2. **fairseq-interactive**: Provides real-time text generation for raw input, allowing interactive use
3. **fairseq-eval-lm**: Evaluates language models by computing perplexity and other metrics
4. **fairseq-validate**: Validates model performance on a dataset
5. **Speech recognition inference**: Specialized inference for speech recognition models

```mermaid
flowchart TD
    subgraph "CLI Entry Points"
        G["fairseq-generate"]
        I["fairseq-interactive"]
        EL["fairseq-eval-lm"]
        V["fairseq-validate"]
        ASR["infer.py (ASR)"]
    end

    subgraph "Core Components"
        T["Task"]
        M["Model"]
        D["Dataset"]
        SG["SequenceGenerator"]
        SS["SequenceScorer"]
    end

    G --> T
    G --> M
    G --> D
    G --> SG

    I --> T
    I --> M
    I --> SG

    EL --> T
    EL --> M
    EL --> D
    EL --> SS

    V --> T
    V --> M
    V --> D

    ASR --> T
    ASR --> M
    ASR --> D
    ASR --> ASR_D["ASR Decoders"]

    subgraph "Common Utilities"
        CU["CheckpointUtils"]
        OP["OptionsParser"]
        PB["ProgressBar"]
        SC["Scoring"]
    end

    G --> CU
    G --> OP
    G --> PB
    G --> SC

    I --> CU
    I --> OP
    I --> PB

    EL --> CU
    EL --> OP
    EL --> PB

    V --> CU
    V --> OP
    V --> PB

    ASR --> CU
    ASR --> OP
    ASR --> PB
    ASR --> SC
```

Sources: [fairseq_cli/generate.py:27-397](), [fairseq_cli/interactive.py:38-307](), [fairseq_cli/eval_lm.py:37-201](), [fairseq_cli/validate.py:30-137]()

## Common Generation Workflow

All generation CLI tools follow a similar workflow pattern:

```mermaid
flowchart TB
    A["Parse arguments"] --> B["Setup task"]
    B --> C["Load model ensemble"]
    C --> D["Prepare models for inference"]
    D --> E["Initialize generator"]
    E --> F["Process input"]
    F --> G["Generate output"]
    G --> H["Post-process results"]
    H --> I["Print output & statistics"]

    subgraph "Model Preparation"
        D1["Move to GPU/FP16 if needed"]
        D2["Call model.prepare_for_inference_()"]
        D --> D1
        D1 --> D2
    end

    subgraph "Generation Options"
        E1["Beam size"]
        E2["Sampling"]
        E3["Temperature"]
        E4["Diverse beam search"]
        E5["Constraints"]
        E --> E1
        E --> E2
        E --> E3
        E --> E4
        E --> E5
    end
```

Sources: [fairseq_cli/generate.py:60-396](), [fairseq_cli/interactive.py:108-307](), [fairseq_cli/eval_lm.py:37-201]()

## fairseq-generate

The `fairseq-generate` tool is the primary CLI for batch generation with trained models. It translates pre-processed data using a trained model and outputs translations along with scores.

### Workflow

```mermaid
flowchart TD
    A["fairseq_cli.generate.main()"] --> B["Load dataset splits"]
    B --> C["Setup task"]
    C --> D["Load model ensemble"]
    D --> E["Optimize models for generation"]
    E --> F["Initialize generator"]
    F --> G["Process batches"]
    G --> H1["Move batch to CUDA"]
    H1 --> H2["task.inference_step()"]
    H2 --> H3["Process predictions"]
    H3 --> H4["Output results"]
    H4 --> I["Print statistics"]

    subgraph "Output Format"
        O1["S-{id}: Source text"]
        O2["T-{id}: Target text (reference)"]
        O3["H-{id}: Hypothesis text with score"]
        O4["D-{id}: Detokenized hypothesis"]
        O5["P-{id}: Token-level scores"]
        O6["A-{id}: Alignment info (optional)"]
        H4 --> O1
        H4 --> O2
        H4 --> O3
        H4 --> O4
        H4 --> O5
        H4 --> O6
    end
```

### Key Features

- **Batch processing**: Efficiently processes entire test sets
- **Beam search**: Configurable beam size for better translation quality
- **Ensemble models**: Supports multiple models for improved performance
- **Scoring**: Outputs detailed scoring information for analysis
- **BPE/tokenization**: Handles various preprocessing methods

### Example Usage

```bash
fairseq-generate data-bin/wmt14_en_de \
    --path checkpoints/checkpoint_best.pt \
    --beam 5 --lenpen 0.6 \
    --batch-size 128 \
    --remove-bpe
```

Sources: [fairseq_cli/generate.py:28-398]()

## fairseq-interactive

The `fairseq-interactive` tool enables real-time interaction with trained models, accepting raw text input and providing translations or other generated text.

### Workflow

```mermaid
flowchart TD
    A["fairseq_cli.interactive.main()"] --> B["Setup task"]
    B --> C["Load model ensemble"]
    C --> D["Initialize generator"]
    D --> E["Setup tokenizer and BPE"]
    E --> F["Read input in buffer"]
    F --> G["Process input batches"]
    G --> H["task.inference_step()"]
    H --> I["Post-process predictions"]
    I --> J["Output results"]
    J --> K["Continue to next input"]

    subgraph "Batch Creation Flow"
        F1["Read from stdin or file"]
        F2["Apply tokenization/BPE"]
        F3["Convert to tensors"]
        F4["Create batches"]
        F --> F1
        F1 --> F2
        F2 --> F3
        F3 --> F4
        F4 --> G
    end
```

### Key Features

- **Interactive processing**: Processes inputs one at a time or in batches
- **Real-time generation**: Immediate feedback for user input
- **Raw text handling**: Processes untokenized, raw text input
- **Constrained decoding**: Supports lexically constrained generation
- **Timing information**: Reports translation time for performance analysis

### Example Usage

```bash
fairseq-interactive data-bin/wmt14_en_de \
    --path checkpoints/checkpoint_best.pt \
    --beam 5 --source-lang en --target-lang de \
    --tokenizer moses --bpe fastbpe
```

Sources: [fairseq_cli/interactive.py:38-317]()

## fairseq-eval-lm

The `fairseq-eval-lm` tool evaluates language models by computing perplexity and other metrics on a dataset.

### Workflow

```mermaid
flowchart TD
    A["fairseq_cli.eval_lm.main()"] --> B["Setup task"]
    B --> C["Load model ensemble"]
    C --> D["Prepare models for inference"]
    D --> E["Load dataset"]
    E --> F["Create batch iterator"]
    F --> G["Initialize SequenceScorer"]
    G --> H["Process batches"]
    H --> I["Compute scores"]
    I --> J["Calculate perplexity"]
    J --> K["Output word statistics (optional)"]
    K --> L["Print final statistics"]

    subgraph "Scoring Calculation"
        I1["Compute positional scores"]
        I2["Handle BPE continuation tokens"]
        I3["Accumulate log probabilities"]
        I4["Calculate average NLL loss"]
        I --> I1
        I1 --> I2
        I2 --> I3
        I3 --> I4
        I4 --> J
    end
```

### Key Features

- **Perplexity calculation**: Accurate evaluation of language model quality
- **Word-level statistics**: Detailed stats for individual word probabilities
- **Context window**: Support for limited context in evaluation
- **Sub-word handling**: Special handling for BPE-tokenized input

### Example Usage

```bash
fairseq-eval-lm data-bin/wikitext-103 \
    --path checkpoints/transformer_lm.pt \
    --batch-size 2 --tokens-per-sample 1024 \
    --context-window 0
```

Sources: [fairseq_cli/eval_lm.py:37-346]()

## Speech Recognition Inference

The speech recognition inference script (`examples/speech_recognition/infer.py`) is specialized for evaluating automatic speech recognition (ASR) models.

### Workflow

```mermaid
flowchart TD
    A["examples.speech_recognition.infer.main()"] --> B["Setup task"]
    B --> C["Load model ensemble"]
    C --> D["Initialize decoder"]
    D --> E["Load dataset"]
    E --> F["Process batches"]
    F --> G["Generate transcriptions"]
    G --> H["Compute Word Error Rate"]
    H --> I["Output results"]

    subgraph "Decoder Options"
        D1["Viterbi Decoder"]
        D2["KenLM Decoder"]
        D3["FairseqLM Decoder"]
        D4["Existing Emissions Decoder"]
        D --> D1
        D --> D2
        D --> D3
        D --> D4
    end
```

### Key Features

- **Multiple decoders**: Support for Viterbi, KenLM, and FairseqLM decoders
- **WER calculation**: Automatic calculation of Word Error Rate
- **Emissions handling**: Ability to dump and load acoustic model emissions
- **Feature extraction**: Support for direct feature extraction

### Example Usage

```bash
python examples/speech_recognition/infer.py data/librispeech \
    --path checkpoints/wav2vec2_asr.pt \
    --task audio_pretraining \
    --nbest 1 --criterion ctc --labels ltr --max-tokens 4000000 \
    --w2l-decoder kenlm --kenlm-model lm/4gram.bin --lexicon lm/lexicon.txt
```

Sources: [examples/speech_recognition/infer.py:216-420]()

## fairseq-validate

The `fairseq-validate` tool evaluates model performance on validation datasets.

### Workflow

```mermaid
flowchart TD
    A["fairseq_cli.validate.main()"] --> B["Load model ensemble"]
    B --> C["Move models to GPU"]
    C --> D["Build criterion"]
    D --> E["Load validation datasets"]
    E --> F["Process subsets"]
    F --> G["Create batch iterator"]
    G --> H["Process batches"]
    H --> I["task.valid_step()"]
    I --> J["Aggregate metrics"]
    J --> K["Print results"]

    subgraph "Distributed Validation"
        H1["Process on each worker"]
        H2["All-gather results"]
        H3["Aggregate across workers"]
        H --> H1
        H1 --> H2
        H2 --> H3
        H3 --> J
    end
```

### Key Features

- **Task-specific validation**: Uses the task's validation logic
- **Multiple subsets**: Supports validation on multiple data subsets
- **Distributed validation**: Efficient validation in multi-GPU setups
- **Metric aggregation**: Proper handling of distributed metrics

### Example Usage

```bash
fairseq-validate data-bin/wmt14_en_de \
    --path checkpoints/checkpoint_best.pt \
    --valid-subset valid --max-tokens 4096
```

Sources: [fairseq_cli/validate.py:30-153]()

## Common Options and Configuration

The CLI tools share many common options for configuration:

| Option Category | Key Options | Description |
|-----------------|-------------|-------------|
| **Model loading** | `--path` | Path to model checkpoint |
|  | `--checkpoint-suffix` | Suffix for checkpoint files |
|  | `--model-overrides` | JSON dict to override model args |
| **Data handling** | `--batch-size`, `--max-tokens` | Control batch size |
|  | `--skip-invalid-size-inputs-valid-test` | Skip samples that are too long |
|  | `--num-workers` | Number of dataloader workers |
| **Generation** | `--beam` | Beam size for beam search |
|  | `--nbest` | Number of hypotheses to output |
|  | `--sampling` | Sample instead of beam search |
|  | `--temperature` | Sampling temperature |
|  | `--diverse-beam-groups`, `--diverse-beam-strength` | Diverse beam search settings |
| **Output processing** | `--remove-bpe`, `--post-process` | Post-processing operations |
|  | `--quiet` | Suppress some output |
|  | `--print-alignment` | Print source-target alignments |
| **Hardware** | `--fp16` | Use half precision |
|  | `--cpu` | Use CPU even if CUDA is available |
|  | `--device-id` | Specific GPU device to use |

Sources: [fairseq_cli/generate.py:400-417](), [fairseq_cli/interactive.py:310-317](), [fairseq_cli/eval_lm.py:339-346]()

## Integration with Generation System

The CLI tools serve as interfaces to the underlying generation system:

```mermaid
flowchart TD
    subgraph "CLI Layer"
        GEN["fairseq-generate"]
        INT["fairseq-interactive"]
        ELM["fairseq-eval-lm"]
    end

    subgraph "Generation System"
        SG["SequenceGenerator"]
        SS["SequenceScorer"]
        BS["BeamSearch"]
        SM["Sampling"]
        BLC["BeamContainer"]
        PMBSC["Top-k/Top-p Sampling"]
    end

    subgraph "Task Layer"
        T["Task.inference_step()"]
    end

    subgraph "Model Layer"
        M["Model"]
        EM["EnsembleModel"]
    end

    GEN --> T
    INT --> T
    ELM --> SS

    T --> SG
    T --> SS

    SG --> BS
    SG --> SM
    BS --> BLC
    SM --> PMBSC

    SG --> EM
    SS --> EM
    EM --> M
```

The CLI tools provide user-friendly interfaces to the powerful generation capabilities in fairseq, allowing for efficient inference, interactive use, and model evaluation.

Sources: [fairseq_cli/generate.py:167-169](), [fairseq_cli/interactive.py:169-170](), [fairseq_cli/eval_lm.py:83-84]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairseq/criterions/__init__.py](fairseq/criterions/__init__.py)
- [fairseq/criterions/composite_loss.py](fairseq/criterions/composite_loss.py)
- [fairseq/criterions/ctc.py](fairseq/criterions/ctc.py)
- [fairseq/criterions/label_smoothed_cross_entropy_with_rdrop.py](fairseq/criterions/label_smoothed_cross_entropy_with_rdrop.py)
- [fairseq/criterions/model_criterion.py](fairseq/criterions/model_criterion.py)
- [fairseq/criterions/speech_to_speech_criterion.py](fairseq/criterions/speech_to_speech_criterion.py)
- [fairseq/dataclass/__init__.py](fairseq/dataclass/__init__.py)
- [fairseq/dataclass/configs.py](fairseq/dataclass/configs.py)
- [fairseq/dataclass/constants.py](fairseq/dataclass/constants.py)
- [fairseq/dataclass/utils.py](fairseq/dataclass/utils.py)
- [fairseq/logging/progress_bar.py](fairseq/logging/progress_bar.py)
- [fairseq/models/__init__.py](fairseq/models/__init__.py)
- [fairseq/models/distributed_fairseq_model.py](fairseq/models/distributed_fairseq_model.py)
- [fairseq/optim/__init__.py](fairseq/optim/__init__.py)
- [fairseq/optim/lr_scheduler/__init__.py](fairseq/optim/lr_scheduler/__init__.py)
- [fairseq/registry.py](fairseq/registry.py)
- [fairseq/tasks/__init__.py](fairseq/tasks/__init__.py)
- [fairseq_cli/train.py](fairseq_cli/train.py)

</details>



Fairseq's configuration system is a comprehensive framework for managing the numerous settings required for training and using sequence models. This page documents how configuration is defined, processed, and used throughout the codebase. The system supports both command-line arguments and configuration files, with a seamless conversion between different formats.

## Core Concepts

Fairseq's configuration system is built on three main pillars:

1. **Dataclass-based configuration** - Structured configuration classes using Python dataclasses
2. **Registry pattern** - Component registration and discovery
3. **Hydra/OmegaConf integration** - Powerful configuration composition and validation

```mermaid
graph TD
    CLI["Command Line Arguments"] --> ArgParser["Argument Parser"]
    ArgParser --> Namespace["Argparse Namespace"]
    Namespace --> Converter["convert_namespace_to_omegaconf()"]
    Converter --> OmegaConfig["OmegaConf DictConfig"]
    
    OmegaConfig --> TaskSetup["tasks.setup_task()"]
    OmegaConfig --> ModelBuild["models.build_model()"]
    OmegaConfig --> CritBuild["criterions.build_criterion()"]
    OmegaConfig --> OptBuild["optimizers.build_optimizer()"]
    
    TaskSetup --> Task["FairseqTask Instance"]
    ModelBuild --> Model["Model Instance"]
    CritBuild --> Criterion["Criterion Instance"]
    OptBuild --> Optimizer["Optimizer Instance"]
```

Sources: [fairseq_cli/train.py:45-100](fairseq_cli/train.py:45-100), [fairseq/dataclass/utils.py:386-450](fairseq/dataclass/utils.py:386-450)

## Configuration Classes Hierarchy

The core of Fairseq's configuration system is the `FairseqDataclass` base class, which extends Python's dataclasses with additional functionality for accessing attributes and metadata.

```mermaid
classDiagram
    class FairseqDataclass {
        +_name: Optional[str]
        +_get_all_attributes() List[str]
        +_get_meta(attribute_name, meta, default) Any
        +_get_default(attribute_name) Any
        +_get_type(attribute_name) Any
        +_get_help(attribute_name) Any
    }
    
    FairseqDataclass <|-- CommonConfig
    FairseqDataclass <|-- DistributedTrainingConfig
    FairseqDataclass <|-- DatasetConfig
    FairseqDataclass <|-- OptimizationConfig
    FairseqDataclass <|-- CheckpointConfig
    FairseqDataclass <|-- GenerationConfig
    
    class CommonConfig {
        +no_progress_bar: bool
        +log_interval: int
        +seed: int
        +fp16: bool
    }
    
    class DatasetConfig {
        +max_tokens: Optional[int]
        +batch_size: Optional[int]
        +required_batch_size_multiple: int
    }
    
    class OptimizationConfig {
        +max_epoch: int
        +max_update: int
        +lr: List[float]
        +clip_norm: float
    }
    
    class CheckpointConfig {
        +save_dir: str
        +restore_file: str
        +save_interval: int
    }
```

Sources: [fairseq/dataclass/configs.py:27-47](fairseq/dataclass/configs.py:27-47), [fairseq/dataclass/configs.py:98-252](fairseq/dataclass/configs.py:98-252), [fairseq/dataclass/configs.py:255-461](fairseq/dataclass/configs.py:255-461), [fairseq/dataclass/configs.py:464-584](fairseq/dataclass/configs.py:464-584), [fairseq/dataclass/configs.py:588-640](fairseq/dataclass/configs.py:588-640), [fairseq/dataclass/configs.py:643-780](fairseq/dataclass/configs.py:643-780)

## Registry System

The registry system is a key part of Fairseq's architecture that links configuration with instantiable components. Each type of component (models, tasks, criterions, optimizers, etc.) has its own registry.

```mermaid
graph TD
    subgraph "Registry Setup"
        Setup["setup_registry()"] --> |Creates| RegFuncs["Registration Functions"]
        RegFuncs --> |Creates| RegDict["REGISTRY Dictionary"]
        RegFuncs --> |Creates| DCRegDict["DATACLASS_REGISTRY Dictionary"]
        RegFuncs --> |Creates| BuildFunc["build_X Function"]
    end
    
    subgraph "Component Registration"
        Decorator["@register_X(name, dataclass)"] --> |Decorates| Component["Component Class"]
        Component --> |Added to| RegDict
        Decorator --> |Registers| DataClass["Component Dataclass"]
        DataClass --> |Added to| DCRegDict
        DataClass --> |Added to| ConfigStore["Hydra ConfigStore"]
    end
    
    subgraph "Component Building"
        Config["Configuration Object"] --> BuildFunc
        BuildFunc --> |Looks up| RegDict
        BuildFunc --> |Looks up| DCRegDict
        BuildFunc --> |Creates| Instance["Component Instance"]
    end
```

The system uses several registries to track component implementations and their configurations:

| Registry Type | Component Registry | Dataclass Registry | Build Function |
|---------------|-------------------|-------------------|---------------|
| Models | `MODEL_REGISTRY` | `MODEL_DATACLASS_REGISTRY` | `build_model()` |
| Tasks | `TASK_REGISTRY` | `TASK_DATACLASS_REGISTRY` | `setup_task()` |
| Criterions | `CRITERION_REGISTRY` | `CRITERION_DATACLASS_REGISTRY` | `build_criterion()` |
| Optimizers | `OPTIMIZER_REGISTRY` | `OPTIMIZER_DATACLASS_REGISTRY` | `build_optimizer()` |
| LR Schedulers | `LR_SCHEDULER_REGISTRY` | `LR_SCHEDULER_DATACLASS_REGISTRY` | `build_lr_scheduler()` |

Sources: [fairseq/registry.py:17-104](fairseq/registry.py:17-104), [fairseq/models/__init__.py:33-38](fairseq/models/__init__.py:33-38), [fairseq/models/__init__.py:109-158](fairseq/models/__init__.py:109-158), [fairseq/tasks/__init__.py:19-22](fairseq/tasks/__init__.py:19-22), [fairseq/tasks/__init__.py:50-103](fairseq/tasks/__init__.py:50-103), [fairseq/criterions/__init__.py:18-25](fairseq/criterions/__init__.py:18-25), [fairseq/optim/__init__.py:29-34](fairseq/optim/__init__.py:29-34), [fairseq/optim/lr_scheduler/__init__.py:18-25](fairseq/optim/lr_scheduler/__init__.py:18-25)

## Configuration Processing

The flow of configuration from the command line to component initialization involves several key steps:

### 1. Command Line Parsing

Command line arguments are parsed using a specialized argument parser that understands Fairseq's component structure.

```mermaid
graph LR
    CLI["Command Line Arguments"] --> Parser["options.get_training_parser()"]
    Parser --> ParseArgs["options.parse_args_and_arch()"]
    ParseArgs --> Namespace["Argparse Namespace"]
```

### 2. Converting to OmegaConf

The argparse Namespace is converted to an OmegaConf DictConfig for structured access and validation.

```mermaid
graph TD
    Namespace["Argparse Namespace"] --> Convert["convert_namespace_to_omegaconf()"]
    Convert --> GetOverrides["override_module_args()"]
    GetOverrides --> Overrides["Overrides List"]
    Overrides --> Compose["Hydra compose()"]
    Compose --> OmegaConfig["OmegaConf DictConfig"]
    
    subgraph "Legacy Compatibility"
        Namespace --> LegacyModules["Module-specific args"]
        LegacyModules --> LegacyNamespace["Legacy Namespace Objects"]
        LegacyNamespace --> OmegaConfig
    end
```

A key function in this process is `convert_namespace_to_omegaconf()`, which:
1. Extracts overrides from the namespace
2. Uses Hydra's `compose()` function to create a structured config
3. Handles legacy argparse namespaces for backward compatibility

Sources: [fairseq/dataclass/utils.py:386-450](fairseq/dataclass/utils.py:386-450), [fairseq/dataclass/utils.py:305-364](fairseq/dataclass/utils.py:305-364)

### 3. Configuration Usage

The OmegaConf configuration is then used to set up various components of the system.

```mermaid
graph TD
    Config["OmegaConf Config"] --> Setup["Component Setup"]
    
    subgraph "Component Setup"
        TaskSetup["tasks.setup_task(cfg.task)"]
        ModelBuild["models.build_model(cfg.model)"]
        CritBuild["criterions.build_criterion(cfg.criterion)"]
        OptBuild["optimizers.build_optimizer(cfg.optimizer)"]
    end
    
    Setup --> Components["Component Instances"]
    Components --> Training["Training Loop"]
```

Sources: [fairseq_cli/train.py:86-101](fairseq_cli/train.py:86-101), [fairseq/models/__init__.py:56-106](fairseq/models/__init__.py:56-106), [fairseq/tasks/__init__.py:24-47](fairseq/tasks/__init__.py:24-47)

## Component Registration

Components in Fairseq register themselves with specific decorators that connect them to the configuration system.

### Model Registration

```python
@register_model("lstm")
class LSTMModel(FairseqEncoderDecoderModel):
    @classmethod
    def build_model(cls, cfg, task):
        # Implementation...
        return model

@register_model_architecture("lstm", "lstm_luong_wmt_en_de")
def lstm_luong_wmt_en_de(cfg):
    # Set architecture-specific defaults
    cfg.encoder_embed_dim = getattr(cfg.model, "encoder_embed_dim", 1000)
    # ...
```

### Task Registration

```python
@register_task("translation", dataclass=TranslationConfig)
class TranslationTask(FairseqTask):
    @classmethod
    def setup_task(cls, cfg, **kwargs):
        # Implementation...
        return task
```

### Criterion Registration

```python
@register_criterion("ctc", dataclass=CtcCriterionConfig)
class CtcCriterion(FairseqCriterion):
    def __init__(self, cfg, task):
        # Implementation...
```

Sources: [fairseq/criterions/ctc.py:71-73](fairseq/criterions/ctc.py:71-73), [fairseq/models/__init__.py:109-158](fairseq/models/__init__.py:109-158), [fairseq/models/__init__.py:161-206](fairseq/models/__init__.py:161-206)

## Using the Configuration System

### From Configuration to Component Instantiation

This diagram shows the complete flow from configuration specification to component instantiation:

```mermaid
graph TD
    CLI["Command Line Arguments"] --> ArgParser["Parser"]
    ArgParser --> Namespace["Namespace"]
    Namespace --> OmegaConf["OmegaConf Config"]
    
    OmegaConf --> |cfg.task| TaskName["Task Name"]
    TaskName --> TaskReg["TASK_REGISTRY Lookup"]
    TaskReg --> TaskClass["Task Class"]
    OmegaConf --> |cfg.task| TaskDC["TASK_DATACLASS_REGISTRY Lookup"]
    TaskDC --> TaskConfig["Task Configuration"]
    TaskClass --> |setup_task| TaskInstance["Task Instance"]
    TaskConfig --> TaskInstance
    
    OmegaConf --> |cfg.model| ModelName["Model Name"]
    ModelName --> ModelReg["MODEL_REGISTRY Lookup"]
    ModelReg --> ModelClass["Model Class"]
    OmegaConf --> |cfg.model| ModelDC["MODEL_DATACLASS_REGISTRY Lookup"]
    ModelDC --> ModelConfig["Model Configuration"]
    ModelClass --> |build_model| ModelInstance["Model Instance"]
    ModelConfig --> ModelInstance
    TaskInstance --> ModelInstance
    
    OmegaConf --> |cfg.criterion| CritName["Criterion Name"]
    CritName --> CritReg["CRITERION_REGISTRY Lookup"]
    CritReg --> CritClass["Criterion Class"]
    OmegaConf --> |cfg.criterion| CritDC["CRITERION_DATACLASS_REGISTRY Lookup"]
    CritDC --> CritConfig["Criterion Configuration"]
    CritClass --> |__init__| CritInstance["Criterion Instance"]
    CritConfig --> CritInstance
    TaskInstance --> CritInstance
```

Sources: [fairseq_cli/train.py:555-574](fairseq_cli/train.py:555-574), [fairseq/registry.py:34-66](fairseq/registry.py:34-66)

### Configuration Example

Here's an example showing how different parts of the configuration relate to each other:

```
# Command line:
fairseq-train data-bin/wmt14_en_de \
  --arch transformer_wmt_en_de \
  --optimizer adam --lr 0.0005 \
  --criterion label_smoothed_cross_entropy --label-smoothing 0.1 \
  --max-tokens 4096 --fp16

# Resulting configuration structure:
config
  task:
    _name: translation
    data: data-bin/wmt14_en_de
    source_lang: en
    target_lang: de
  
  model:
    _name: transformer
    encoder_embed_dim: 512
    encoder_ffn_embed_dim: 2048
    encoder_layers: 6
    decoder_embed_dim: 512
    decoder_ffn_embed_dim: 2048
    decoder_layers: 6
    
  criterion:
    _name: label_smoothed_cross_entropy
    label_smoothing: 0.1
    
  optimizer:
    _name: adam
    lr: [0.0005]
    
  dataset:
    max_tokens: 4096
    
  common:
    fp16: true
```

## Constants and Configuration Choices

Fairseq provides enumerations for common configuration choices, which provide validation and auto-completion in IDEs.

```python
# From fairseq/dataclass/constants.py
LOG_FORMAT_CHOICES = ChoiceEnum(["json", "none", "simple", "tqdm"])
DDP_BACKEND_CHOICES = ChoiceEnum([
    "c10d", "fully_sharded", "legacy_ddp", "no_c10d", "pytorch_ddp", "slowmo"
])
DATASET_IMPL_CHOICES = ChoiceEnum(["raw", "lazy", "cached", "mmap", "fasta", "huffman"])
# And more...
```

Sources: [fairseq/dataclass/constants.py:37-56](fairseq/dataclass/constants.py:37-56)

## Extending the Configuration System

To add a new component with its own configuration, you need to:

1. Create a dataclass extending `FairseqDataclass`
2. Register your component with the appropriate registry
3. Implement the required build/setup methods

For example, to add a new criterion:

```python
@dataclass
class MyCriterionConfig(FairseqDataclass):
    weight: float = field(default=1.0, metadata={"help": "loss weight"})
    # Other configuration options...

@register_criterion("my_criterion", dataclass=MyCriterionConfig)
class MyCriterion(FairseqCriterion):
    def __init__(self, cfg: MyCriterionConfig, task):
        super().__init__(task)
        self.weight = cfg.weight
        # Initialize other components...

    # Implement required methods...
```

Sources: [fairseq/criterions/model_criterion.py:22-33](fairseq/criterions/model_criterion.py:22-33), [fairseq/criterions/model_criterion.py:35-47](fairseq/criterions/model_criterion.py:35-47)

## Distributed Training Configuration

The configuration system has special handling for distributed training options, which are encapsulated in the `DistributedTrainingConfig` class.

```mermaid
graph TD
    CLI["fairseq-train ... --distributed-world-size 8"] --> Parse["Parse Args"]
    Parse --> Config["Configuration"]
    Config --> |cfg.distributed_training| DistConfig["DistributedTrainingConfig"]
    
    DistConfig --> DDPBackend["ddp_backend Selection"]
    DDPBackend --> |ddp_backend='pytorch_ddp'| PyTorchDDP["PyTorch DistributedDataParallel"]
    DDPBackend --> |ddp_backend='fully_sharded'| FSDP["FullyShardedDataParallel"]
    DDPBackend --> |ddp_backend='slowmo'| SlowMo["SlowMo Distributed"]
    
    DistConfig --> |distributed_world_size| WorldSize["Number of GPUs/Processes"]
    DistConfig --> |distributed_rank| Rank["Process Rank"]
    DistConfig --> |distributed_init_method| InitMethod["Initialization Method"]
    
    WorldSize --> DistModel["Distributed Model Wrapper"]
    Rank --> DistModel
    InitMethod --> DistModel
    PyTorchDDP --> DistModel
    FSDP --> DistModel
    SlowMo --> DistModel
    
    DistModel --> Trainer["Fairseq Trainer"]
```

The distributed configuration options control:
- Number of GPUs/processes (`distributed_world_size`)
- Process rank (`distributed_rank`) 
- Communication backend (`ddp_backend`)
- Initialization method (`distributed_init_method`)
- Various optimization options for distributed training

Sources: [fairseq/dataclass/configs.py:255-461](fairseq/dataclass/configs.py:255-461), [fairseq/models/distributed_fairseq_model.py:35-147](fairseq/models/distributed_fairseq_model.py:35-147)

## Progress and Logging Configuration

Fairseq provides extensive configuration for logging training progress, with support for multiple backends:

```mermaid
graph TD
    Config["Configuration"] --> |cfg.common| LoggingConfig["Logging Config"]
    LoggingConfig --> |log_format| Format["Log Format Selection"]
    
    Format --> |log_format='tqdm'| Tqdm["TqdmProgressBar"]
    Format --> |log_format='json'| Json["JsonProgressBar"]
    Format --> |log_format='simple'| Simple["SimpleProgressBar"]
    Format --> |log_format='none'| Noop["NoopProgressBar"]
    
    LoggingConfig --> |tensorboard_logdir| TB["TensorboardProgressBarWrapper"]
    LoggingConfig --> |wandb_project| WandB["WandBProgressBarWrapper"]
    LoggingConfig --> |aim_repo| Aim["AimProgressBarWrapper"]
    LoggingConfig --> |azureml_logging=true| AML["AzureMLProgressBarWrapper"]
    
    TB --> |wraps| SelectedBar["Selected Progress Bar"]
    WandB --> |wraps| SelectedBar
    Aim --> |wraps| SelectedBar
    AML --> |wraps| SelectedBar
    
    Tqdm --> SelectedBar
    Json --> SelectedBar
    Simple --> SelectedBar
    Noop --> SelectedBar
```

The progress reporting and logging configuration controls:
- Output format (tqdm, json, simple, none)
- Integration with TensorBoard, Weights & Biases, Aim, and AzureML
- Log file location and content format
- Log interval and verbosity

Sources: [fairseq/logging/progress_bar.py:27-42](fairseq/logging/progress_bar.py:27-42), [fairseq/logging/progress_bar.py:42-88](fairseq/logging/progress_bar.py:42-88)

## Summary

Fairseq's configuration system provides a flexible and powerful way to configure all aspects of model training and inference. The system is built on Python dataclasses with Hydra/OmegaConf integration, providing strong typing, validation, and structured access. The registry pattern connects configuration with component instantiation, allowing for easy extension with custom components.

Understanding this configuration system is essential for effectively using and extending Fairseq for your own research and applications.

---

# Page: Applications and Examples

# Applications and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting_started.rst](docs/getting_started.rst)
- [examples/backtranslation/README.md](examples/backtranslation/README.md)
- [examples/language_model/README.md](examples/language_model/README.md)
- [examples/language_model/prepare-wikitext-103.sh](examples/language_model/prepare-wikitext-103.sh)
- [examples/speech_recognition/new/decoders/flashlight_decoder.py](examples/speech_recognition/new/decoders/flashlight_decoder.py)
- [examples/speech_recognition/w2l_decoder.py](examples/speech_recognition/w2l_decoder.py)
- [examples/speech_to_text/docs/covost_example.md](examples/speech_to_text/docs/covost_example.md)
- [examples/stories/README.md](examples/stories/README.md)
- [examples/translation/README.md](examples/translation/README.md)
- [examples/translation/prepare-iwslt14.sh](examples/translation/prepare-iwslt14.sh)
- [examples/translation/prepare-wmt14en2de.sh](examples/translation/prepare-wmt14en2de.sh)
- [examples/translation/prepare-wmt14en2fr.sh](examples/translation/prepare-wmt14en2fr.sh)
- [examples/translation_moe/README.md](examples/translation_moe/README.md)
- [examples/translation_moe/score.py](examples/translation_moe/score.py)
- [examples/wav2vec/README.md](examples/wav2vec/README.md)
- [examples/wav2vec/config/pretraining/wav2vec2_conformer_base_librispeech.yaml](examples/wav2vec/config/pretraining/wav2vec2_conformer_base_librispeech.yaml)
- [examples/wav2vec/config/pretraining/wav2vec2_conformer_large_librivox.yaml](examples/wav2vec/config/pretraining/wav2vec2_conformer_large_librivox.yaml)
- [examples/wmt19/README.md](examples/wmt19/README.md)
- [fairseq/config/model/wav2vec/vq_wav2vec_gumbel.yaml](fairseq/config/model/wav2vec/vq_wav2vec_gumbel.yaml)
- [fairseq/criterions/wav2vec_criterion.py](fairseq/criterions/wav2vec_criterion.py)
- [fairseq/data/add_target_dataset.py](fairseq/data/add_target_dataset.py)
- [fairseq/data/audio/raw_audio_dataset.py](fairseq/data/audio/raw_audio_dataset.py)
- [fairseq/data/text_compressor.py](fairseq/data/text_compressor.py)
- [fairseq/file_utils.py](fairseq/file_utils.py)
- [fairseq/models/wav2vec/wav2vec.py](fairseq/models/wav2vec/wav2vec.py)
- [fairseq/models/wav2vec/wav2vec2.py](fairseq/models/wav2vec/wav2vec2.py)
- [fairseq/models/wav2vec/wav2vec2_asr.py](fairseq/models/wav2vec/wav2vec2_asr.py)
- [fairseq/tasks/audio_pretraining.py](fairseq/tasks/audio_pretraining.py)
- [fairseq_cli/score.py](fairseq_cli/score.py)

</details>



This page provides an overview of the practical applications and examples built with Fairseq. It showcases how to use pre-trained models, train new models, and evaluate performance across various NLP and speech processing tasks. For details about specific model architectures, see [Model Architectures](#3), and for information about the core training system, refer to [Core Training System](#2).

## Speech Processing Applications

### Wav2Vec 2.0 for Speech Recognition

Wav2Vec 2.0 is a framework for self-supervised learning of speech representations. It learns speech representations from unlabeled data and can be fine-tuned for downstream tasks like speech recognition.

#### Pre-trained Models

Fairseq offers various pre-trained Wav2Vec 2.0 models:

| Model | Training Data | Fine-tuning | Model Size |
|---|---|---|---|
| Wav2Vec 2.0 Base | LibriSpeech | No fine-tuning | ~95M params |
| Wav2Vec 2.0 Base | LibriSpeech | 10 minutes | ~95M params |
| Wav2Vec 2.0 Base | LibriSpeech | 100 hours | ~95M params |
| Wav2Vec 2.0 Base | LibriSpeech | 960 hours | ~95M params |
| Wav2Vec 2.0 Large | LibriSpeech | No fine-tuning | ~317M params |
| Wav2Vec 2.0 Large | Libri-Light | No fine-tuning | ~317M params |
| XLSR-53 | MLS + CommonVoice + BABEL | No fine-tuning | ~317M params |

#### Example Usage (PyTorch Hub)

```python
import torch
import soundfile as sf
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

# Load pretrained model
processor = Wav2Vec2Processor.from_pretrained("facebook/wav2vec2-base-960h")
model = Wav2Vec2ForCTC.from_pretrained("facebook/wav2vec2-base-960h")

# Process audio
audio_input, sample_rate = sf.read("audio_file.wav")
input_values = processor(audio_input, sampling_rate=sample_rate, return_tensors="pt").input_values

# Get predictions
logits = model(input_values).logits
predicted_ids = torch.argmax(logits, dim=-1)
transcription = processor.decode(predicted_ids[0])
```

#### Training a New Model

```bash
# Prepare data manifest
python examples/wav2vec/wav2vec_manifest.py /path/to/waves --dest /manifest/path --ext wav

# Train a wav2vec 2.0 base model
fairseq-hydra-train \
    task.data=/path/to/data \
    --config-dir /path/to/fairseq-py/examples/wav2vec/config/pretraining \
    --config-name wav2vec2_base_librispeech
```

#### Fine-tuning for ASR

```bash
fairseq-hydra-train \
    distributed_training.distributed_port=$PORT \
    task.data=/path/to/data \
    model.w2v_path=/path/to/model.pt \
    --config-dir /path/to/fairseq-py/examples/wav2vec/config/finetuning \
    --config-name base_100h
```

#### Model Architecture

```mermaid
flowchart TB
    subgraph "Wav2Vec2 Model Architecture"
        A["Raw Audio"] --> B["Feature Extractor"]
        B --> C["Feature Encoder"]
        C --> D["Transformer/Conformer Encoder"]
        D --> E["Quantizer\n(for pre-training)"]
        D --> F["Final Projection\n(for ASR fine-tuning)"]
        F --> G["CTC Loss"]
    end
```

Sources: [examples/wav2vec/README.md:1-256](). [fairseq/models/wav2vec/wav2vec2.py:1-100](), [fairseq/models/wav2vec/wav2vec2_asr.py:1-100]()

### Massively Multilingual Speech (MMS)

MMS enables speech recognition and synthesis across multiple languages using a unified model. It leverages Wav2Vec 2.0 and XLSR models for multilingual capabilities.

#### Pre-trained Models

XLSR-53 model covers 53 languages from:
- MLS (Multilingual LibriSpeech): 8 languages
- CommonVoice: 36 languages
- Babel: 17 languages

#### Zero-shot Cross-lingual Recognition

Models fine-tuned on CommonVoice and BABEL can recognize phonemes across languages not seen during training:

```mermaid
flowchart LR
    A["XLSR-53 Pre-trained Model"] --> B["Fine-tune on Source Languages"]
    B --> C["Phoneme Recognition"]
    C --> D["Zero-shot Transfer to New Languages"]
```

Sources: [examples/wav2vec/README.md:45-70]()

### Speech-to-Text Translation

Fairseq supports end-to-end speech-to-text translation using the S2T framework, demonstrated with the CoVoST dataset.

#### Example on CoVoST Dataset

```bash
# Data preparation
python examples/speech_to_text/prep_covost_data.py \
  --data-root ${COVOST_ROOT} --vocab-type char \
  --src-lang fr --tgt-lang en

# Training a translation model
fairseq-train ${COVOST_ROOT}/fr \
  --config-yaml config_st_fr_en.yaml --train-subset train_st_fr_en --valid-subset dev_st_fr_en \
  --save-dir ${ST_SAVE_DIR} --num-workers 4 --max-update 30000 --max-tokens 40000 \
  --task speech_to_text --criterion label_smoothed_cross_entropy --label-smoothing 0.1 \
  --arch s2t_transformer_s --optimizer adam --lr 2e-3
```

```mermaid
flowchart TB
    A["Audio Input"] --> B["Feature Extraction"]
    B --> C["S2T Encoder\n(Transformer/Conformer)"]
    C --> D["Decoder"]
    D --> E["Translation Output"]
    
    subgraph "Training Process"
        F["Pre-train Encoder (ASR)"] -.-> C
        G["Speech-Text Parallel Data"] --> H["ST Model Training"]
    end
```

Sources: [examples/speech_to_text/docs/covost_example.md:1-100]()

## Machine Translation Applications

### Neural Machine Translation

Fairseq provides state-of-the-art neural machine translation models, including Transformer and Convolutional architectures.

#### Pre-trained Models

| Model | Architecture | Dataset | BLEU |
|---|---|---|---|
| `transformer.wmt19.en-de` | Transformer | WMT'19 English-German | 42.7 |
| `transformer.wmt19.de-en` | Transformer | WMT'19 German-English | 42.2 |
| `transformer.wmt19.en-ru` | Transformer | WMT'19 English-Russian | 36.4 |
| `transformer.wmt19.ru-en` | Transformer | WMT'19 Russian-English | 40.1 |
| `transformer.wmt16.en-de` | Transformer | WMT'16 English-German | 33.3 |
| `conv.wmt14.en-fr` | Convolutional | WMT'14 English-French | 40.8 |
| `conv.wmt14.en-de` | Convolutional | WMT'14 English-German | 25.3 |

#### Example Usage (PyTorch Hub)

```python
import torch

# Load a pre-trained model
en2de = torch.hub.load('pytorch/fairseq', 'transformer.wmt16.en-de',
                      tokenizer='moses', bpe='subword_nmt')
en2de.eval()  # disable dropout

# Translate
en2de.translate('Hello world!')  # 'Hallo Welt!'
```

#### Data Preprocessing and Training

```bash
# Download and prepare the data
cd examples/translation/
bash prepare-iwslt14.sh
cd ../..

# Preprocess/binarize the data
TEXT=examples/translation/iwslt14.tokenized.de-en
fairseq-preprocess --source-lang de --target-lang en \
    --trainpref $TEXT/train --validpref $TEXT/valid --testpref $TEXT/test \
    --destdir data-bin/iwslt14.tokenized.de-en \
    --workers 20

# Train a Transformer model
fairseq-train data-bin/iwslt14.tokenized.de-en \
    --arch transformer_iwslt_de_en --share-decoder-input-output-embed \
    --optimizer adam --adam-betas '(0.9, 0.98)' --clip-norm 0.0 \
    --lr 5e-4 --lr-scheduler inverse_sqrt --warmup-updates 4000 \
    --criterion label_smoothed_cross_entropy --label-smoothing 0.1 \
    --max-tokens 4096 --eval-bleu
```

```mermaid
flowchart TB
    subgraph "NMT Pipeline"
        A["Raw Text Data"] --> B["Text Tokenization"]
        B --> C["BPE Encoding"]
        C --> D["Data Binarization"]
        D --> E["Model Training"]
        E --> F["Model Evaluation"]
        F --> G["Translation Generation"]
    end
    
    subgraph "Model Components"
        H["Encoder"] --> I["Attention Mechanism"]
        I --> J["Decoder"]
    end
```

Sources: [examples/translation/README.md:1-100](), [docs/getting_started.rst:80-100]()

### Multilingual Translation

Fairseq supports training multilingual translation models that can translate between multiple language pairs using a single model.

#### Example: Multilingual IWSLT'17

```bash
# Prepare data
bash prepare-iwslt17-multilingual.sh

# Train a multilingual model
fairseq-train data-bin/iwslt17.de_fr.en.bpe16k/ \
    --task multilingual_translation --lang-pairs de-en,fr-en \
    --arch multilingual_transformer_iwslt_de_en \
    --share-decoders --share-decoder-input-output-embed \
    --optimizer adam --lr 0.0005 --lr-scheduler inverse_sqrt \
    --max-tokens 4000
```

```mermaid
flowchart TB
    subgraph "Multilingual Translation System"
        A["Source Text\n(Multiple Languages)"] --> B["Shared Encoder"]
        B --> C["Language-specific Attention"]
        C --> D["Shared Decoder"]
        D --> E["Target Text\n(Multiple Languages)"]
    end
    
    subgraph "Language Routing"
        F["Language ID Tokens"] --> G["Language-specific Processing"]
        G --> B
    end
```

Sources: [examples/translation/README.md:225-300]()

### Back-Translation

Fairseq implements back-translation for improved machine translation by leveraging monolingual data.

#### Example: WMT'18 English-German

```bash
# Generate synthetic source data
fairseq-generate data-bin/wmt18_de_mono \
    --path checkpoints/backward_model/checkpoint_best.pt \
    --skip-invalid-size-inputs-valid-test \
    --sampling --beam 1 \
    --gen-subset train

# Train a model with mixed BT and parallel data
fairseq-train data-bin/wmt18_en_de \
    --source-lang en --target-lang de \
    --upsample-primary 1 \
    --arch transformer_wmt_en_de_big \
    --ddp-backend=legacy_ddp \
    --optimizer adam --adam-betas '(0.9, 0.98)' \
    --lr-scheduler inverse_sqrt \
    --warmup-init-lr 1e-07 --warmup-updates 4000 \
    --lr 0.0005 --clip-norm 0.0 \
    --criterion label_smoothed_cross_entropy --label-smoothing 0.1 \
    --max-tokens 3584
```

```mermaid
flowchart LR
    A["Target Monolingual Data"] --> B["Backward MT Model"]
    B --> C["Synthetic Source Data"]
    C --> D["Forward MT Model"]
    E["Parallel Data"] --> D
    D --> F["Improved Translation"]
```

Sources: [examples/backtranslation/README.md:40-100]()

## Language Modeling Applications

### Neural Language Models

Fairseq provides powerful neural language models trained on large corpora, useful for text generation and other NLP tasks.

#### Pre-trained Models

| Model | Architecture | Dataset | Parameters |
|---|---|---|---|
| `transformer_lm.gbw.adaptive_huge` | Transformer | Google Billion Words | 1.03B |
| `transformer_lm.wiki103.adaptive` | Transformer | WikiText-103 | 247M |
| `transformer_lm.wmt19.en` | Transformer | WMT News Crawl (English) | 270M |
| `transformer_lm.wmt19.de` | Transformer | WMT News Crawl (German) | 270M |
| `transformer_lm.wmt19.ru` | Transformer | WMT News Crawl (Russian) | 270M |

#### Example Usage (PyTorch Hub)

```python
import torch

# Load an English language model
en_lm = torch.hub.load('pytorch/fairseq', 'transformer_lm.wmt19.en',
                       tokenizer='moses', bpe='fastbpe')
en_lm.eval()

# Sample from the language model
en_lm.sample('Machine learning is', beam=5)
# Output: "Machine learning is the future of computing..."

# Compute perplexity
perplexity = en_lm.score('Machine learning is advancing rapidly')['positional_scores'].mean().neg().exp()
```

#### Training a Language Model

```bash
# Preprocess data
TEXT=examples/language_model/wikitext-103
fairseq-preprocess \
    --only-source \
    --trainpref $TEXT/wiki.train.tokens \
    --validpref $TEXT/wiki.valid.tokens \
    --testpref $TEXT/wiki.test.tokens \
    --destdir data-bin/wikitext-103 \
    --workers 20

# Train a Transformer LM
fairseq-train --task language_modeling \
  data-bin/wikitext-103 \
  --arch transformer_lm --share-decoder-input-output-embed \
  --dropout 0.1 \
  --optimizer adam --adam-betas '(0.9, 0.98)' --weight-decay 0.01 \
  --lr 0.0005 --lr-scheduler inverse_sqrt --warmup-updates 4000 \
  --tokens-per-sample 512 --sample-break-mode none \
  --max-tokens 2048 --update-freq 16
```

```mermaid
flowchart TB
    subgraph "Language Model Architecture"
        A["Input Tokens"] --> B["Token Embeddings"]
        B --> C["Positional Embeddings"]
        C --> D["Transformer Decoder Layers"]
        D --> E["Output Projection"]
        E --> F["Next Token Probabilities"]
    end
    
    subgraph "Training Process"
        G["Tokenized Text"] --> H["Create Samples"]
        H --> I["Training Loop"]
        I --> J["Validation"]
        J -->|Feedback| I
    end
```

Sources: [examples/language_model/README.md:1-100](), [examples/wmt19/README.md:60-75]()

## Text Generation Applications

### Story Generation

Fairseq implements hierarchical neural story generation based on the WritingPrompts dataset.

#### Pre-trained Models

| Model | Description | Dataset |
|---|---|---|
| Convolutional Seq2Seq | Base story generation model | WritingPrompts |
| Fusion Model | Improved with LM fusion | WritingPrompts |

#### Example Usage

```bash
# Data preparation
export TEXT=examples/stories/writingPrompts
fairseq-preprocess --source-lang wp_source --target-lang wp_target \
    --trainpref $TEXT/train --validpref $TEXT/valid --testpref $TEXT/test \
    --destdir data-bin/writingPrompts --padding-factor 1 --thresholdtgt 10

# Generate stories
fairseq-generate data-bin/writingPrompts \
    --path /path/to/model/checkpoint_best.pt \
    --batch-size 32 --beam 1 --sampling --sampling-topk 10 \
    --temperature 0.8 --nbest 1
```

```mermaid
flowchart TB
    subgraph "Story Generation Process"
        A["Story Prompt"] --> B["Encoder"]
        B --> C["Attention Mechanism"]
        C --> D["Decoder"]
        D --> E["Generated Story"]
    end
    
    subgraph "Generation Methods"
        F["Beam Search"] --> G["Story Output"]
        H["Sampling with Temperature"] --> G
        I["Top-k Sampling"] --> G
    end
```

Sources: [examples/stories/README.md:1-50]()

### Mixture of Experts for Diverse Translation

Fairseq implements mixture of experts (MoE) models for generating diverse translations from a single source sentence.

#### Training an MoE Model

```bash
# Train an MoE model
fairseq-train data-bin/wmt17_en_de \
    --task translation_moe --user-dir examples/translation_moe/translation_moe_src \
    --method hMoElp --mean-pool-gating-network \
    --num-experts 3 \
    --arch transformer_wmt_en_de --share-all-embeddings \
    --optimizer adam --adam-betas '(0.9, 0.98)' --clip-norm 0.0 \
    --lr 0.0007 --dropout 0.1
```

#### Generating Diverse Translations

```bash
# Generate from different experts
for EXPERT in $(seq 0 2); do \
    fairseq-generate data-bin/wmt17_en_de \
        --path checkpoints/checkpoint_best.pt \
        --beam 1 --remove-bpe \
        --task translation_moe --user-dir examples/translation_moe/translation_moe_src \
        --method hMoElp --mean-pool-gating-network \
        --num-experts 3 \
        --gen-expert $EXPERT ; \
done
```

```mermaid
flowchart TB
    subgraph "Mixture of Experts Architecture"
        A["Source Sentence"] --> B["Encoder"]
        B --> C["Expert Router"]
        C --> D1["Expert 1"]
        C --> D2["Expert 2"]
        C --> D3["Expert 3"]
        D1 --> E["Diverse Translation 1"]
        D2 --> F["Diverse Translation 2"]
        D3 --> G["Diverse Translation 3"]
    end
```

Sources: [examples/translation_moe/README.md:1-70]()

## Speech Recognition with CTC

Fairseq supports Connectionist Temporal Classification (CTC) based speech recognition using Wav2Vec 2.0 models.

#### Decoding Options

Fairseq implements multiple decoding methods:
- Viterbi decoding (greedy)
- Beam search with language model integration
- Lexicon-based decoding with KenLM

```bash
# Evaluate with a language model
python examples/speech_recognition/infer.py /path/to/data --task audio_finetuning \
    --nbest 1 --path /path/to/model/checkpoint_best.pt --gen-subset test \
    --results-path /path/to/results --w2l-decoder kenlm \
    --lm-model /path/to/kenlm.bin --lm-weight 2 --word-score -1 \
    --criterion ctc --labels ltr --max-tokens 4000000 \
    --post-process letter
```

```mermaid
flowchart TB
    subgraph "ASR Inference Pipeline"
        A["Audio Signal"] --> B["Feature Extraction"]
        B --> C["Wav2Vec2 Model"]
        C --> D["CTC Output Layer"]
        D --> E1["Viterbi Decoder"]
        D --> E2["KenLM Decoder"]
        E1 --> F1["Greedy Transcription"]
        E2 --> F2["LM-assisted Transcription"]
    end
    
    subgraph "KenLM Components"
        G["Language Model"] --- H["Lexicon"]
        H --- I["Word Trie"]
        I --- J["Decoder"]
    end
```

Sources: [examples/speech_recognition/w2l_decoder.py:1-200](), [examples/speech_recognition/new/decoders/flashlight_decoder.py:1-150]()

## End-to-End Applications

Fairseq supports end-to-end applications that combine different components:

```mermaid
flowchart TB
    subgraph "Fairseq End-to-End Applications"
        A1["Speech Recognition"] -->|ASR Output| B["Machine Translation"]
        A2["Text Input"] --> B
        B --> C1["Text Generation"]
        B --> C2["Language Modeling"]
        A1 --> D["Direct Speech Translation"]
        D --> C1
    end
    
    subgraph "Common Infrastructure"
        E["Data Processing"]
        F["Distributed Training"]
        G["Model Checkpointing"]
        H["Evaluation Metrics"]
    end
```

This diagram shows how different components can be combined to create end-to-end applications, all supported by Fairseq's common infrastructure.

Sources: Combined from multiple files

---

# Page: Neural Machine Translation

# Neural Machine Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting_started.rst](docs/getting_started.rst)
- [examples/backtranslation/README.md](examples/backtranslation/README.md)
- [examples/language_model/README.md](examples/language_model/README.md)
- [examples/language_model/prepare-wikitext-103.sh](examples/language_model/prepare-wikitext-103.sh)
- [examples/stories/README.md](examples/stories/README.md)
- [examples/translation/README.md](examples/translation/README.md)
- [examples/translation/prepare-iwslt14.sh](examples/translation/prepare-iwslt14.sh)
- [examples/translation/prepare-wmt14en2de.sh](examples/translation/prepare-wmt14en2de.sh)
- [examples/translation/prepare-wmt14en2fr.sh](examples/translation/prepare-wmt14en2fr.sh)
- [examples/translation_moe/README.md](examples/translation_moe/README.md)
- [examples/translation_moe/score.py](examples/translation_moe/score.py)
- [examples/wmt19/README.md](examples/wmt19/README.md)
- [fairseq/file_utils.py](fairseq/file_utils.py)

</details>



This document explains how to use and train neural machine translation (NMT) models in fairseq. It covers available pre-trained models, usage patterns via both Python API and command-line tools, and instructions for training your own models. For information about language modeling, see [Neural Language Modeling](#6.2).

## Overview of NMT in fairseq

Fairseq provides a comprehensive framework for neural machine translation with support for multiple architectures, pre-trained models for various language pairs, and utilities for the complete translation pipeline from data preparation to evaluation.

### NMT Architecture in fairseq

```mermaid
flowchart TD
    subgraph "Translation Pipeline"
        A["Source Text"] --> B["Preprocessing"]
        B --> C["Encoder"]
        C --> D["Decoder"]
        D --> E["Beam Search/Generation"]
        E --> F["Translated Text"]
    end
    
    subgraph "Fairseq Model Implementations"
        G["TransformerModel"] --> H["TransformerEncoder"]
        G --> I["TransformerDecoder"]
        J["FConvModel"] --> K["FConvEncoder"]
        J --> L["FConvDecoder"]
        M["LSTMModel"] --> N["LSTMEncoder"]
        M --> O["LSTMDecoder"]
    end
    
    subgraph "Components"
        P["Dictionary"] --> B
        Q["BPE/Tokenizer"] --> B
        R["SequenceGenerator"] --> E
    end
    
    C --- H & K & N
    D --- I & L & O
    E --- R
```

Sources: [examples/translation/README.md:1-302](). This diagram shows how translation models are structured in fairseq, with different encoder-decoder architectures that plug into a common translation pipeline.

### Data Processing and Model Training

```mermaid
flowchart LR
    A["Raw Text"] --> B["Tokenization"]
    B --> C["BPE Encoding"]
    C --> D["Binarization"]
    D --> E["Training Data"]
    
    E --> F["fairseq-train"]
    F --> G["Trained Model"]
    
    G --> H["fairseq-generate"]
    H --> I["Translations"]
    I --> J["Evaluation"]
    
    subgraph "Preprocessing Scripts"
        K["prepare-wmt14en2de.sh"] --> B
        L["prepare-iwslt14.sh"] --> B
    end
    
    subgraph "Tools"
        M["fairseq-preprocess"] --> D
        N["sacrebleu/fairseq-score"] --> J
    end
```

Sources: [examples/translation/README.md:100-144](), [examples/translation/prepare-iwslt14.sh:1-116](), [examples/translation/prepare-wmt14en2de.sh:1-143]()

## Pre-trained Models

Fairseq provides numerous pre-trained translation models across several language pairs:

| Model | Description | Dataset |
|-------|-------------|---------|
| `conv.wmt14.en-fr` | Convolutional (Gehring et al., 2017) | WMT'14 English-French |
| `conv.wmt14.en-de` | Convolutional (Gehring et al., 2017) | WMT'14 English-German |
| `conv.wmt17.en-de` | Convolutional (Gehring et al., 2017) | WMT'17 English-German |
| `transformer.wmt14.en-fr` | Transformer (Ott et al., 2018) | WMT'14 English-French |
| `transformer.wmt16.en-de` | Transformer (Ott et al., 2018) | WMT'16 English-German |
| `transformer.wmt18.en-de` | Transformer (Edunov et al., 2018) | WMT'18 English-German |
| `transformer.wmt19.en-de` | Transformer (Ng et al., 2019) | WMT'19 English-German |
| `transformer.wmt19.de-en` | Transformer (Ng et al., 2019) | WMT'19 German-English |
| `transformer.wmt19.en-ru` | Transformer (Ng et al., 2019) | WMT'19 English-Russian |
| `transformer.wmt19.ru-en` | Transformer (Ng et al., 2019) | WMT'19 Russian-English |

Sources: [examples/translation/README.md:6-19](), [examples/wmt19/README.md:7-15](), [examples/backtranslation/README.md:7-9]()

## Using Pre-trained Models

### Python API (torch.hub)

```python
import torch

# List available models
torch.hub.list('pytorch/fairseq')  # [..., 'transformer.wmt16.en-de', ... ]

# Load a transformer trained on WMT'16 En-De
en2de = torch.hub.load('pytorch/fairseq', 'transformer.wmt16.en-de',
                       tokenizer='moses', bpe='subword_nmt')
en2de.eval()  # disable dropout

# Move model to GPU for faster translation
en2de.cuda()

# Translate a sentence
en2de.translate('Hello world!')
# 'Hallo Welt!'

# Batched translation
en2de.translate(['Hello world!', 'The cat sat on the mat.'])
# ['Hallo Welt!', 'Die Katze saß auf der Matte.']
```

For WMT'19 models, use the `fastbpe` tokenizer:

```python
en2de = torch.hub.load('pytorch/fairseq', 'transformer.wmt19.en-de',
                       checkpoint_file='model1.pt:model2.pt:model3.pt:model4.pt',
                       tokenizer='moses', bpe='fastbpe')
```

Sources: [examples/translation/README.md:21-77](), [examples/wmt19/README.md:26-58]()

### Command-line Interface

```bash
# Download and extract model
curl https://dl.fbaipublicfiles.com/fairseq/models/wmt14.v2.en-fr.fconv-py.tar.bz2 | tar xvjf - -C data-bin
curl https://dl.fbaipublicfiles.com/fairseq/data/wmt14.v2.en-fr.newstest2014.tar.bz2 | tar xvjf - -C data-bin

# Generate translations
fairseq-generate data-bin/wmt14.en-fr.newstest2014 \
    --path data-bin/wmt14.en-fr.fconv-py/model.pt \
    --beam 5 --batch-size 128 --remove-bpe

# Compute BLEU score
grep ^H /tmp/gen.out | cut -f3- > /tmp/gen.out.sys
grep ^T /tmp/gen.out | cut -f2- > /tmp/gen.out.ref
fairseq-score --sys /tmp/gen.out.sys --ref /tmp/gen.out.ref
```

Sources: [examples/translation/README.md:79-98](), [docs/getting_started.rst:1-127]()

## Training New Models

### Data Preparation

Before training, you need to prepare and preprocess your data:

```mermaid
flowchart LR
    A["Raw Parallel Data"] --> B["Tokenization"]
    B --> C["Apply BPE"]
    C --> D["Binarization"]
    
    subgraph "Preprocessing Tools"
        E["moses tokenizer"] -.-> B
        F["subword-nmt"] -.-> C
        G["fairseq-preprocess"] -.-> D
    end
    
    subgraph "fairseq-preprocess Output"
        H["dict.{src,tgt}.txt"]
        I["train.{src,tgt}.{bin,idx}"]
        J["valid.{src,tgt}.{bin,idx}"]
        K["test.{src,tgt}.{bin,idx}"]
    end
    
    D --> H & I & J & K
```

Sources: [examples/translation/README.md:106-119](), [examples/translation/prepare-iwslt14.sh:1-116]()

### Examples: Training a Transformer Model

#### IWSLT'14 German to English

```bash
# Download and prepare the data
cd examples/translation/
bash prepare-iwslt14.sh
cd ../..

# Preprocess/binarize the data
TEXT=examples/translation/iwslt14.tokenized.de-en
fairseq-preprocess --source-lang de --target-lang en \
    --trainpref $TEXT/train --validpref $TEXT/valid --testpref $TEXT/test \
    --destdir data-bin/iwslt14.tokenized.de-en \
    --workers 20

# Train a Transformer model
CUDA_VISIBLE_DEVICES=0 fairseq-train \
    data-bin/iwslt14.tokenized.de-en \
    --arch transformer_iwslt_de_en --share-decoder-input-output-embed \
    --optimizer adam --adam-betas '(0.9, 0.98)' --clip-norm 0.0 \
    --lr 5e-4 --lr-scheduler inverse_sqrt --warmup-updates 4000 \
    --dropout 0.3 --weight-decay 0.0001 \
    --criterion label_smoothed_cross_entropy --label-smoothing 0.1 \
    --max-tokens 4096 \
    --eval-bleu \
    --eval-bleu-args '{"beam": 5, "max_len_a": 1.2, "max_len_b": 10}' \
    --eval-bleu-detok moses \
    --eval-bleu-remove-bpe \
    --eval-bleu-print-samples \
    --best-checkpoint-metric bleu --maximize-best-checkpoint-metric

# Generate and evaluate
fairseq-generate data-bin/iwslt14.tokenized.de-en \
    --path checkpoints/checkpoint_best.pt \
    --batch-size 128 --beam 5 --remove-bpe
```

Sources: [examples/translation/README.md:102-144]()

#### WMT'14 English to German (Convolutional)

```bash
# Download and prepare data
cd examples/translation/
bash prepare-wmt14en2de.sh
cd ../..

# Binarize the dataset
TEXT=examples/translation/wmt17_en_de
fairseq-preprocess \
    --source-lang en --target-lang de \
    --trainpref $TEXT/train --validpref $TEXT/valid --testpref $TEXT/test \
    --destdir data-bin/wmt17_en_de --thresholdtgt 0 --thresholdsrc 0 \
    --workers 20

# Train the model
mkdir -p checkpoints/fconv_wmt_en_de
fairseq-train \
    data-bin/wmt17_en_de \
    --arch fconv_wmt_en_de \
    --dropout 0.2 \
    --criterion label_smoothed_cross_entropy --label-smoothing 0.1 \
    --optimizer nag --clip-norm 0.1 \
    --lr 0.5 --lr-scheduler fixed --force-anneal 50 \
    --max-tokens 4000 \
    --save-dir checkpoints/fconv_wmt_en_de
```

Sources: [examples/translation/README.md:146-189]()

## Advanced Features

### Multilingual Translation

Fairseq supports training multilingual models that can translate between multiple language pairs:

```mermaid
flowchart TD
    A["Multilingual Model"] --> B["Language-specific Embedding Layer"]
    B --> C["Shared Encoder"]
    C --> D["Shared Decoder"]
    D --> E["Language-specific Output Layer"]
    
    F["Language Identifier Token"] --> B
    
    subgraph "Language Routing"
        G["Source Language"] --> F
        H["Target Language"] --> F
    end
    
    subgraph "Training Configuration"
        I["--task multilingual_translation"]
        J["--lang-pairs de-en,fr-en"]
        K["--share-decoders"]
        L["--share-decoder-input-output-embed"]
    end
```

Example training command:

```bash
fairseq-train data-bin/iwslt17.de_fr.en.bpe16k/ \
    --task multilingual_translation --lang-pairs de-en,fr-en \
    --arch multilingual_transformer_iwslt_de_en \
    --share-decoders --share-decoder-input-output-embed \
    --optimizer adam --adam-betas '(0.9, 0.98)' \
    --lr 0.0005 --lr-scheduler inverse_sqrt \
    --warmup-updates 4000 --warmup-init-lr '1e-07' \
    --label-smoothing 0.1 --criterion label_smoothed_cross_entropy \
    --dropout 0.3 --weight-decay 0.0001
```

Sources: [examples/translation/README.md:225-278]()

### Back-translation

Back-translation improves translation quality by leveraging monolingual data in the target language:

```mermaid
flowchart LR
    A["Monolingual Target Data"] --> B["Reverse NMT Model"]
    B --> C["Synthetic Source Data"]
    C --> D["Forward NMT Model Training"]
    D --> E["Improved Translation Model"]
    
    subgraph "Implementation Steps"
        F["1. Train Target→Source model"]
        G["2. Translate target monolingual data"]
        H["3. Combine synthetic & parallel data"]
        I["4. Train on combined dataset"]
    end
```

The approach involves:
1. Training a reverse model (target→source)
2. Using it to translate monolingual target data, creating synthetic source-target pairs
3. Combining this synthetic data with authentic parallel data
4. Training the final model on the combined dataset

Sources: [examples/backtranslation/README.md:40-286]()

### Mixture of Experts

Fairseq supports Mixture of Experts (MoE) models for diverse translation outputs:

```bash
fairseq-train --ddp-backend='legacy_ddp' \
    data-bin/wmt17_en_de \
    --task translation_moe --user-dir examples/translation_moe/translation_moe_src \
    --method hMoElp --mean-pool-gating-network \
    --num-experts 3 \
    --arch transformer_wmt_en_de --share-all-embeddings
```

For evaluation, you can generate translations from each expert:

```bash
# Generate from specific expert
fairseq-generate data-bin/wmt17_en_de \
    --path checkpoints/checkpoint_best.pt \
    --task translation_moe --user-dir examples/translation_moe/translation_moe_src \
    --method hMoElp --num-experts 3 \
    --gen-expert 0
```

Sources: [examples/translation_moe/README.md:10-78](), [examples/translation_moe/score.py:1-198]()

## Interactive Translation

For real-time translation, fairseq provides the `fairseq-interactive` tool:

```bash
fairseq-interactive \
    --path model.pt data-bin/wmt16.en-de \
    --beam 5 --source-lang en --target-lang de \
    --tokenizer moses \
    --bpe subword_nmt --bpe-codes data-bin/wmt16.en-de/bpecodes
```

This allows you to type sentences and get translations interactively, which is useful for demos and testing.

Sources: [docs/getting_started.rst:22-52]()

## Performance Optimization

Fairseq provides several features to optimize training performance:

1. **Mixed Precision Training**: Use `--fp16` to enable half-precision (FP16) training
2. **Delayed Updates**: Use `--update-freq N` to simulate batch sizes N times larger
3. **Distributed Training**: Train across multiple GPUs and nodes

```bash
# Example with optimization flags
fairseq-train data-bin/wmt16_en_de_bpe32k \
    --arch transformer_wmt_en_de_big \
    --optimizer adam --lr 0.0005 \
    --max-tokens 3584 \
    --update-freq 16 \
    --fp16
```

Sources: [docs/getting_started.rst:129-198]()

## Model Architecture Details

```mermaid
classDiagram
    class BaseFairseqModel {
        +forward()
        +get_targets()
        +get_normalized_probs()
    }
    class FairseqEncoderDecoderModel {
        +encoder
        +decoder
        +forward()
    }
    class FairseqEncoder {
        +forward()
    }
    class FairseqDecoder {
        +forward()
        +extract_features()
        +output_layer()
    }
    class FairseqIncrementalDecoder {
        +forward_incremental()
    }
    class TransformerModel {
        +build_encoder()
        +build_decoder()
    }
    class FConvModel {
        +build_encoder()
        +build_decoder()
    }
    class LSTMModel {
        +build_encoder()
        +build_decoder()
    }
    class SequenceGenerator {
        +generate()
        +beam_search()
    }
    
    BaseFairseqModel <|-- FairseqEncoderDecoderModel
    FairseqEncoderDecoderModel <|-- TransformerModel
    FairseqEncoderDecoderModel <|-- FConvModel
    FairseqEncoderDecoderModel <|-- LSTMModel
    
    FairseqEncoderDecoderModel "1" *-- "1" FairseqEncoder
    FairseqEncoderDecoderModel "1" *-- "1" FairseqDecoder
    FairseqDecoder <|-- FairseqIncrementalDecoder
    
    TransformerModel --> SequenceGenerator
    FConvModel --> SequenceGenerator
    LSTMModel --> SequenceGenerator
```

The fairseq NMT implementation is highly modular with a common interface for all encoder-decoder models. This allows easy swapping of architectures (Transformer, CNN, LSTM) while reusing the same training and generation infrastructure.

---

# Page: Massively Multilingual Speech (MMS)

# Massively Multilingual Speech (MMS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mms/README.md](examples/mms/README.md)
- [examples/mms/asr/config/infer_common.yaml](examples/mms/asr/config/infer_common.yaml)
- [examples/mms/asr/infer/example_infer_adapter.sh](examples/mms/asr/infer/example_infer_adapter.sh)
- [examples/mms/asr/infer/mms_infer.py](examples/mms/asr/infer/mms_infer.py)
- [examples/mms/asr/tutorial/MMS_ASR_Inference_Colab.ipynb](examples/mms/asr/tutorial/MMS_ASR_Inference_Colab.ipynb)
- [examples/mms/data_prep/README.md](examples/mms/data_prep/README.md)
- [examples/mms/data_prep/align_and_segment.py](examples/mms/data_prep/align_and_segment.py)
- [examples/mms/data_prep/align_utils.py](examples/mms/data_prep/align_utils.py)
- [examples/mms/data_prep/norm_config.py](examples/mms/data_prep/norm_config.py)
- [examples/mms/data_prep/punctuations.lst](examples/mms/data_prep/punctuations.lst)
- [examples/mms/data_prep/text_normalization.py](examples/mms/data_prep/text_normalization.py)
- [examples/mms/lid/tutorial/MMS_LID_Inference_Colab.ipynb](examples/mms/lid/tutorial/MMS_LID_Inference_Colab.ipynb)
- [examples/mms/misc/get_sample_size.py](examples/mms/misc/get_sample_size.py)
- [examples/mms/tts/infer.py](examples/mms/tts/infer.py)
- [examples/mms/tts/tutorial/MMS_TTS_Inference_Colab.ipynb](examples/mms/tts/tutorial/MMS_TTS_Inference_Colab.ipynb)

</details>



## Purpose and Scope

This document provides technical documentation on the Massively Multilingual Speech (MMS) system, a project developed by Facebook Research to expand speech technology capabilities from approximately 100 languages to over 1,000 languages. MMS includes multilingual speech recognition models supporting 1,100+ languages, language identification models covering 4,000+ languages, pretrained models supporting 1,400+ languages, and text-to-speech models for 1,100+ languages.

This page focuses on explaining the MMS architecture, its components, workflows, and usage patterns for developers wanting to implement or extend the system.

Sources: [examples/mms/README.md:1-7]()

## System Architecture

### MMS Components Overview

```mermaid
graph TD
    subgraph "Core Infrastructure"
        PM["Pretrained Models"]
        PM --> PM1["MMS-300M"]
        PM --> PM2["MMS-1B"]
    end
    
    subgraph "Task-Specific Models"
        ASR["ASR Models"]
        TTS["TTS Models"]
        LID["LID Models"]
        
        PM --> ASR
        PM --> TTS
        PM --> LID
        
        ASR --> ASR1["MMS-1B:FL102"]
        ASR --> ASR2["MMS-1B:L1107"]
        ASR --> ASR3["MMS-1B-all"]
        
        TTS --> TTS1["1107 Language Models"]
        
        LID --> LID1["LID-126"]
        LID --> LID2["LID-256"]
        LID --> LID3["LID-512"]
        LID --> LID4["LID-1024"]
        LID --> LID5["LID-2048"]
        LID --> LID6["LID-4017"]
    end
    
    subgraph "Tools and Utilities"
        DP["Data Preparation"]
        DP --> FA["Forced Alignment"]
        DP --> TN["Text Normalization"]
        DP --> AS["Audio Segmentation"]
        
        IT["Inference Scripts"]
        IT --> IT1["mms_infer.py (ASR)"]
        IT --> IT2["infer.py (TTS)"]
        IT --> IT3["infer.py (LID)"]
    end
    
    ASR --> IT1
    TTS --> IT2
    LID --> IT3
```

MMS consists of three primary speech technology components: Automatic Speech Recognition (ASR), Text-to-Speech (TTS), and Language Identification (LID). Each component has dedicated models trained for specific language sets. The system also includes data preparation tools for processing audio and text data.

Sources: [examples/mms/README.md:1-52]()

## Automatic Speech Recognition (ASR)

The ASR component provides speech recognition capabilities across numerous languages through several model variants:

| Model | Languages | Dataset | Comments |
|-------|-----------|---------|----------|
| MMS-1B:FL102 | 102 | FLEURS | Focused on high-resource languages |
| MMS-1B:L1107 | 1107 | MMS-lab | Broad language coverage |
| MMS-1B-all | 1162 | MMS-lab + FLEURS + CV + VP + MLS | Most comprehensive coverage |

### ASR Inference Workflow

```mermaid
flowchart TD
    AudioInput["Audio Input File"] --> MMSInfer["mms_infer.py:process()"]
    MMSInfer --> TempManifest["Create Temporary Manifest Files"]
    TempManifest --> FairseqInfer["Run Inference via Fairseq"]
    FairseqInfer --> ViterbiDecode["Viterbi Decoding"]
    ViterbiDecode --> OutputText["Text Output"]
    
    subgraph "Advanced Options"
        LM["Language Model Integration"]
        BeamSearch["Beam Search"]
        KenLM["KenLM Integration"]
    end
    
    ViterbiDecode --> LM
    LM --> BeamSearch 
    BeamSearch --> KenLM
    KenLM --> OutputText
```

The ASR inference is handled by `mms_infer.py`, which provides a streamlined interface to the underlying Fairseq framework. For basic usage, the script creates a temporary manifest for the audio files, loads the model, and applies Viterbi decoding to generate transcriptions.

Advanced users can leverage language model integration through KenLM for improved recognition accuracy.

Sources: [examples/mms/asr/infer/mms_infer.py:1-64](), [examples/mms/README.md:54-127](), [examples/mms/asr/config/infer_common.yaml:1-33]()

### ASR Usage Example

Basic inference:
```bash
python examples/mms/asr/infer/mms_infer.py \
  --model "/path/to/asr/model" \
  --lang lang_code \
  --audio "/path/to/audio.wav"
```

Advanced inference with language model:
```bash
PYTHONPATH=. PREFIX=INFER HYDRA_FULL_ERROR=1 python examples/speech_recognition/new/infer.py \
  -m --config-dir examples/mms/config/ --config-name infer_common \
  decoding.type=kenlm \
  task.data=<MANIFEST_FOLDER_PATH> \
  common_eval.path='<MODEL_PATH.pt>' \
  decoding.lexicon=<LEXICON_FILE> \
  decoding.lmpath=<LM_FILE> \
  dataset.gen_subset="${LANG}:dev"
```

Sources: [examples/mms/README.md:54-115](), [examples/mms/asr/infer/mms_infer.py:16-23]()

## Text-to-Speech (TTS)

The TTS component enables speech synthesis across 1,107 languages. Each language model consists of three files:
- `G_100000.pth`: Generator model
- `config.json`: Model configuration
- `vocab.txt`: Vocabulary file

### TTS System Architecture

```mermaid
flowchart TD
    InputText["Input Text"] --> Infer["infer.py:generate()"]
    
    subgraph "Text Processing"
        TextMapper["TextMapper Class"]
        TextMapper --> TS["text_to_sequence()"]
        TextMapper --> UR["uromanize()"]
        TextMapper --> FO["filter_oov()"]
        TextMapper --> GT["get_text()"]
    end
    
    Infer --> LoadConfig["Load Config & Vocab"]
    LoadConfig --> InitModel["Initialize SynthesizerTrn"]
    
    Infer --> TextMapper
    TextMapper --> ProcessedText["Processed Text Tokens"]
    
    ProcessedText --> ModelInference["Model Inference"]
    ModelInference --> OutputAudio["Audio Output"]
```

The TTS inference process is handled by `infer.py`. It utilizes the TextMapper class for text processing, which includes optional romanization (converting text to Latin script) and filtering out-of-vocabulary (OOV) characters. The processed text is then fed into the VITS-based SynthesizerTrn model to generate speech.

Sources: [examples/mms/tts/infer.py:1-155](), [examples/mms/README.md:128-144]()

### TTS Usage Example

```bash
PYTHONPATH=$PYTHONPATH:/path/to/vits python examples/mms/tts/infer.py \
  --model-dir /path/to/model/eng \
  --wav ./example.wav \
  --txt "Text to synthesize"
```

For non-Latin script languages, text is automatically romanized:

```bash
PYTHONPATH=$PYTHONPATH:/path/to/vits python examples/mms/tts/infer.py \
  --model-dir /path/to/model/mai \
  --wav ./example.wav \
  --txt "मुदा आइ धरि ई तकनीक सौ सं किछु बेसी भाषा तक सीमित छल"
```

Sources: [examples/mms/README.md:128-144](), [examples/mms/tts/infer.py:88-151]()

## Language Identification (LID)

The LID component identifies the language of spoken audio. MMS provides multiple LID models with varying language coverage:

| Model | Languages | Dataset |
|-------|-----------|---------|
| LID-126 | 126 | FLEURS + VL + MMS-lab-U + MMS-unlab |
| LID-256 | 256 | FLEURS + VL + MMS-lab-U + MMS-unlab |
| LID-512 | 512 | FLEURS + VL + MMS-lab-U + MMS-unlab |
| LID-1024 | 1024 | FLEURS + VL + MMS-lab-U + MMS-unlab |
| LID-2048 | 2048 | FLEURS + VL + MMS-lab-U + MMS-unlab |
| LID-4017 | 4017 | FLEURS + VL + MMS-lab-U + MMS-unlab |

### LID Inference Process

```mermaid
flowchart TD
    AudioFiles["Audio Files"] --> PrepareManifest["Prepare Manifest Files"]
    PrepareManifest --> RunInference["Run infer.py"]
    RunInference --> LoadModel["Load LID Model"]
    LoadModel --> ProcessAudio["Process Audio Files"]
    ProcessAudio --> LanguageClassification["Language Classification"]
    LanguageClassification --> OutputPredictions["Output Predictions"]
```

LID inference requires preparing manifest files for the audio inputs, then running the inference script that loads the model and performs language classification.

Sources: [examples/mms/README.md:148-172](), [examples/mms/lid/tutorial/MMS_LID_Inference_Colab.ipynb:264-342]()

### LID Usage Example

```bash
# Prepare manifest files
# Create dev.tsv (audio paths and sample count) and dev.lang (language labels)

# Run inference
PYTHONPATH='.' python3 examples/mms/lid/infer.py /path/to/dict/l126/ \
  --path /path/to/models/mms1b_l126.pt \
  --task audio_classification \
  --infer-manifest /path/to/manifest.tsv \
  --output-path <OUTDIR>
```

Sources: [examples/mms/README.md:148-172]()

## Data Preparation Tools

MMS includes tools for aligning and segmenting long audio files with transcripts, which is useful for preparing training data or improving inference quality.

### Alignment and Segmentation Workflow

```mermaid
flowchart TD
    AudioInput["Long Audio File"] --> AlignSegment["align_and_segment.py"]
    TextInput["Text Transcript"] --> AlignSegment
    
    AlignSegment --> TextNorm["text_normalization.py"]
    TextNorm --> NormalizedText["Normalized Text"]
    
    NormalizedText --> GetTokens["get_uroman_tokens()"]
    GetTokens --> RomanizedTokens["Romanized Tokens"]
    
    AlignSegment --> LoadModel["load_model_dict()"]
    LoadModel --> AlignmentModel["CTC Alignment Model"]
    
    RomanizedTokens --> GetAlign["get_alignments()"]
    AlignmentModel --> GetAlign
    GetAlign --> GenerateEmit["generate_emissions()"]
    GenerateEmit --> ForceAlign["forced_align()"]
    
    ForceAlign --> MergeRepeats["merge_repeats()"]
    MergeRepeats --> GetSpans["get_spans()"]
    
    GetSpans --> SegmentAudio["Segment Audio"]
    SegmentAudio --> CreateManifest["Generate manifest.json"]
```

The data preparation process uses a forced alignment algorithm implemented with torchaudio to synchronize audio with its transcript. It then segments the audio into smaller, manageable chunks based on the transcript's structure.

Sources: [examples/mms/data_prep/README.md:1-48](), [examples/mms/data_prep/align_and_segment.py:1-192](), [examples/mms/data_prep/text_normalization.py:1-92](), [examples/mms/data_prep/align_utils.py:1-177]()

### Data Preparation Usage Example

```bash
python align_and_segment.py \
  --audio_filepath /path/to/audio.wav \
  --text_filepath /path/to/textfile \
  --lang <iso_code> \
  --outdir /path/to/output \
  --uroman_path /path/to/uroman/bin
```

The output includes segmented audio files and a manifest.json file with metadata for each segment.

Sources: [examples/mms/data_prep/README.md:30-42](), [examples/mms/data_prep/align_and_segment.py:162-187]()

## Pretrained Models

MMS provides base pretrained models that can be used for fine-tuning on specific tasks:

| Model | Download Link |
|-------|--------------|
| MMS-300M | https://dl.fbaipublicfiles.com/mms/pretraining/base_300m.pt |
| MMS-1B | https://dl.fbaipublicfiles.com/mms/pretraining/base_1b.pt |

These models serve as the foundation for the task-specific models (ASR, TTS, LID) and can be fine-tuned for other speech processing tasks.

Sources: [examples/mms/README.md:186-192]()

## Integration with Transformers

MMS models have been integrated with the Hugging Face Transformers library for easier access and use. The models can be found on the Hugging Face Hub under the "facebook" organization.

For ASR fine-tuning, MMS adapter fine-tuning has been added to the official Transformers examples. For TTS fine-tuning, guidance is provided in a separate repository.

Sources: [examples/mms/README.md:9-15](), [examples/mms/README.md:176-183]()

## Conclusion

The Massively Multilingual Speech (MMS) project represents a significant advancement in multilingual speech technology, expanding language coverage by an order of magnitude compared to previous systems. The components (ASR, TTS, LID) can be used independently or together, and the data preparation tools enable processing of audio data for various applications.

The codebase is structured to allow for easy extension to new languages and tasks, making it a valuable resource for researchers and developers working on multilingual speech technologies.

Sources: [examples/mms/README.md:1-7](), [examples/mms/README.md:199-215]()

---

# Page: Speech Processing Applications

# Speech Processing Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/speech_recognition/new/decoders/flashlight_decoder.py](examples/speech_recognition/new/decoders/flashlight_decoder.py)
- [examples/speech_recognition/w2l_decoder.py](examples/speech_recognition/w2l_decoder.py)
- [examples/speech_to_text/docs/covost_example.md](examples/speech_to_text/docs/covost_example.md)
- [examples/wav2vec/README.md](examples/wav2vec/README.md)
- [examples/wav2vec/config/pretraining/wav2vec2_conformer_base_librispeech.yaml](examples/wav2vec/config/pretraining/wav2vec2_conformer_base_librispeech.yaml)
- [examples/wav2vec/config/pretraining/wav2vec2_conformer_large_librivox.yaml](examples/wav2vec/config/pretraining/wav2vec2_conformer_large_librivox.yaml)
- [fairseq/clib/libnat_cuda/edit_dist.cu](fairseq/clib/libnat_cuda/edit_dist.cu)
- [fairseq/config/model/wav2vec/vq_wav2vec_gumbel.yaml](fairseq/config/model/wav2vec/vq_wav2vec_gumbel.yaml)
- [fairseq/criterions/wav2vec_criterion.py](fairseq/criterions/wav2vec_criterion.py)
- [fairseq/data/add_target_dataset.py](fairseq/data/add_target_dataset.py)
- [fairseq/data/audio/raw_audio_dataset.py](fairseq/data/audio/raw_audio_dataset.py)
- [fairseq/data/text_compressor.py](fairseq/data/text_compressor.py)
- [fairseq/hub_utils.py](fairseq/hub_utils.py)
- [fairseq/model_parallel/megatron_trainer.py](fairseq/model_parallel/megatron_trainer.py)
- [fairseq/models/nat/levenshtein_utils.py](fairseq/models/nat/levenshtein_utils.py)
- [fairseq/models/speech_to_text/hub_interface.py](fairseq/models/speech_to_text/hub_interface.py)
- [fairseq/models/speech_to_text/s2t_wav_transformer.py](fairseq/models/speech_to_text/s2t_wav_transformer.py)
- [fairseq/models/speech_to_text/xm_transformer.py](fairseq/models/speech_to_text/xm_transformer.py)
- [fairseq/models/text_to_speech/__init__.py](fairseq/models/text_to_speech/__init__.py)
- [fairseq/models/text_to_speech/hub_interface.py](fairseq/models/text_to_speech/hub_interface.py)
- [fairseq/models/text_to_speech/vocoder.py](fairseq/models/text_to_speech/vocoder.py)
- [fairseq/models/wav2vec/wav2vec.py](fairseq/models/wav2vec/wav2vec.py)
- [fairseq/models/wav2vec/wav2vec2.py](fairseq/models/wav2vec/wav2vec2.py)
- [fairseq/models/wav2vec/wav2vec2_asr.py](fairseq/models/wav2vec/wav2vec2_asr.py)
- [fairseq/tasks/audio_pretraining.py](fairseq/tasks/audio_pretraining.py)
- [fairseq_cli/score.py](fairseq_cli/score.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of speech processing applications within the Fairseq framework. We cover automatic speech recognition (ASR), speech-to-text translation (ST), text-to-speech synthesis (TTS), and speech-to-speech translation (S2ST) capabilities. For information about neural machine translation without speech, see [Neural Machine Translation](#6.1). For specific details on massively multilingual speech models (MMS), see [Massively Multilingual Speech](#6.2).

## Architecture Overview

Speech processing in Fairseq leverages a modular architecture that enables both self-supervised pre-training and supervised fine-tuning for various downstream tasks.

```mermaid
flowchart TB
    subgraph "Speech Processing Framework"
        A["Raw Audio Input"] --> B["Feature Extraction"]
        B --> C["Self-Supervised Pre-training\n(wav2vec 2.0, XLS-R)"]
        C --> D["Task-Specific Fine-tuning"]
        
        D --> E1["Automatic Speech\nRecognition (ASR)"]
        D --> E2["Speech Translation\n(ST)"]
        D --> E3["Text-to-Speech\n(TTS)"]
        D --> E4["Speech-to-Speech\n(S2ST)"]
        
        E1 --> F1["CTC Decoder"]
        E1 --> F2["Seq2Seq Decoder"]
        E1 --> F3["LM-integrated Decoder"]
        
        E2 --> G["XM Transformer"]
        
        E3 --> H1["Acoustic Model"]
        H1 --> H2["Vocoder"]
        
        E4 --> I["End-to-End S2ST"]
    end
```

Sources: 
- [fairseq/models/wav2vec/wav2vec2.py](fairseq/models/wav2vec/wav2vec2.py)
- [fairseq/models/wav2vec/wav2vec2_asr.py](fairseq/models/wav2vec/wav2vec2_asr.py)
- [fairseq/models/speech_to_text/xm_transformer.py](fairseq/models/speech_to_text/xm_transformer.py)
- [fairseq/models/text_to_speech/vocoder.py](fairseq/models/text_to_speech/vocoder.py)

## Self-Supervised Speech Models

Fairseq implements several self-supervised speech representation learning models, with wav2vec 2.0 being the most prominent.

### Wav2Vec 2.0

Wav2vec 2.0 is a framework for self-supervised learning of speech representations from raw audio. It uses a contrastive task to pre-train the model on unlabeled speech data, then fine-tunes on labeled data for downstream tasks.

```mermaid
flowchart TB
    subgraph "Wav2Vec 2.0 Architecture"
        A["Raw Waveform"] --> B["ConvFeatureExtractionModel\n(CNN Layers)"]
        B --> C["Feature Encoder Output"]
        
        C --> D["Quantization Module\n(Optional)"]
        C --> E["Masking"]
        
        D --> F["Codebook Vectors"]
        E --> G["Masked Features"]
        
        G --> H["Transformer/Conformer\nEncoder"]
        
        H --> I["Context Representations"]
        F --> J["Contrastive Loss"]
        I --> J
    end
```

Sources:
- [fairseq/models/wav2vec/wav2vec2.py:309-428](fairseq/models/wav2vec/wav2vec2.py:309-428)
- [examples/wav2vec/README.md:1-150](examples/wav2vec/README.md:1-150)

The model consists of several key components:

1. **Feature Extractor**: A series of 1D convolutional layers that convert raw audio into latent speech representations
2. **Transformer/Conformer Encoder**: Processes the latent representations to capture contextual information
3. **Quantization Module**: For self-supervised learning, quantizes continuous features into discrete units
4. **Masking Mechanism**: Randomly masks parts of the input to create a prediction task

The pre-trained models can be fine-tuned for downstream tasks including ASR and ST.

### Available Pre-trained Models

Multiple pre-trained models are available with varying sizes and pre-training data:

| Model | Architecture | Parameters | Pre-training Data | Download Link |
|-------|-------------|------------|-------------------|---------------|
| Wav2Vec 2.0 Base | Transformer | 95M | Librispeech (960h) | Provided in README |
| Wav2Vec 2.0 Large | Transformer | 317M | Libri-Light (60k hours) | Provided in README |
| XLSR-53 | Transformer | 317M | 56k hours, 53 languages | Provided in README |
| Wav2Vec 2.0 Conformer | Conformer | ~320M | Libri-Light (60k hours) | Provided in README |

Sources:
- [examples/wav2vec/README.md:15-40](examples/wav2vec/README.md:15-40)
- [examples/wav2vec/README.md:45-67](examples/wav2vec/README.md:45-67)

## Automatic Speech Recognition (ASR)

Fairseq supports ASR through fine-tuning pre-trained speech models (like wav2vec 2.0) with a Connectionist Temporal Classification (CTC) or sequence-to-sequence objective.

### ASR Model Architecture

```mermaid
flowchart TB
    subgraph "Wav2Vec2Ctc ASR Model"
        A["Audio Input"] --> B["Wav2VecEncoder"]
        B --> C["Feature Extraction"]
        C --> D["Feature Projection"]
        D --> E["Transformer/Conformer Layers"]
        E --> F["Output Layer"]
        F --> G["CTC Logits"]
        
        G --> H1["Greedy Decoding"]
        G --> H2["Beam Search Decoding"]
        G --> H3["Language Model Integration\n(KenLM, FairseqLM)"]
        
        H1 --> I["Transcription"]
        H2 --> I
        H3 --> I
    end
```

Sources:
- [fairseq/models/wav2vec/wav2vec2_asr.py:208-268](fairseq/models/wav2vec/wav2vec2_asr.py:208-268)
- [fairseq/models/wav2vec/wav2vec2_asr.py:369-498](fairseq/models/wav2vec/wav2vec2_asr.py:369-498)
- [examples/speech_recognition/w2l_decoder.py:49-202](examples/speech_recognition/w2l_decoder.py:49-202)

### Decoding Strategies

Fairseq offers several decoding strategies for ASR:

1. **Viterbi Decoding**: Simple greedy decoding without language model integration
2. **KenLM Decoding**: Beam search with n-gram language model integration
3. **FairseqLM Decoding**: Integration with neural language models trained in Fairseq

The integration of language models significantly improves ASR performance, especially for rare words and ambiguous contexts.

Sources:
- [examples/speech_recognition/w2l_decoder.py:97-240](examples/speech_recognition/w2l_decoder.py:97-240)
- [examples/speech_recognition/new/decoders/flashlight_decoder.py:54-229](examples/speech_recognition/new/decoders/flashlight_decoder.py:54-229)

## Speech Translation (ST)

Speech Translation converts speech from one language to text in another language. Fairseq implements both cascade (ASR+MT) and end-to-end ST systems.

### XM Transformer

The XM Transformer is a core model for speech translation tasks, implementing a Transformer-based encoder-decoder architecture optimized for cross-lingual understanding.

```mermaid
flowchart TB
    subgraph "XM Transformer Architecture"
        A["Audio Input"] --> B["Wav2VecEncoderWithAdaptor"]
        B --> C["wav2vec 2.0 Encoder"]
        C --> D["Conv1dAdaptor\n(optional downsampling)"]
        D --> E["TransformerDecoder"]
        E --> F["Output Projections"]
        F --> G["Translation Output"]
        
        H["Optional Multitask Decoders"] --> I1["CTC Decoder"]
        H --> I2["Additional TransformerDecoder"]
    end
```

Sources:
- [fairseq/models/speech_to_text/xm_transformer.py:267-291](fairseq/models/speech_to_text/xm_transformer.py:267-291)
- [fairseq/models/speech_to_text/xm_transformer.py:489-677](fairseq/models/speech_to_text/xm_transformer.py:489-677)

Key components of the XM Transformer:

1. **Wav2Vec Encoder with Adaptor**: Processes speech input using wav2vec 2.0, with an optional convolutional adaptor to reduce sequence length
2. **Transformer Decoder**: Generates text in the target language
3. **Multitask Decoders**: Optional auxiliary decoders for tasks like ASR to improve training

### CoVoST Example

Fairseq provides examples for training ST models on the CoVoST dataset, which covers many language pairs:

```mermaid
flowchart TB
    subgraph "Speech Translation Pipeline"
        A["Audio Input"] --> B["Feature Extraction\n(wav2vec 2.0)"]
        B --> C["Encoder\n(pretrained or from scratch)"]
        C --> D["Decoder\n(Transformer)"]
        D --> E["Translation Output"]
        
        F["Pretrained ASR Encoder\n(optional)"] --> |"initialize"| C
    end
```

Sources:
- [examples/speech_to_text/docs/covost_example.md:35-114](examples/speech_to_text/docs/covost_example.md:35-114)

## Text-to-Speech (TTS)

Fairseq implements text-to-speech synthesis capabilities through acoustic models and vocoders.

### Vocoder Models

```mermaid
flowchart TB
    subgraph "TTS Vocoders"
        A["Mel Spectrogram"] --> B1["GriffinLim\n(Non-neural vocoder)"]
        A --> B2["HiFiGAN\n(Neural vocoder)"]
        A --> B3["CodeHiFiGAN\n(Discrete representation vocoder)"]
        
        B1 --> C["Waveform"]
        B2 --> C
        B3 --> C
    end
```

Sources:
- [fairseq/models/text_to_speech/vocoder.py:30-258](fairseq/models/text_to_speech/vocoder.py:30-258)

### TTS Pipeline

```mermaid
flowchart TB
    subgraph "Text-to-Speech Pipeline"
        A["Text Input"] --> B["Text Preprocessing\n(Phonemization, Tokenization)"]
        B --> C["Acoustic Model\n(Tacotron2, Transformer, FastSpeech2)"]
        C --> D["Mel Spectrogram"]
        D --> E["Vocoder\n(GriffinLim, HiFiGAN, CodeHiFiGAN)"]
        E --> F["Waveform"]
    end
```

Sources:
- [fairseq/models/text_to_speech/hub_interface.py:17-56](fairseq/models/text_to_speech/hub_interface.py:17-56)
- [fairseq/models/text_to_speech/hub_interface.py:85-139](fairseq/models/text_to_speech/hub_interface.py:85-139)
- [fairseq/models/text_to_speech/__init__.py:1-10](fairseq/models/text_to_speech/__init__.py:1-10)

## Speech-to-Speech Translation (S2ST)

Fairseq supports speech-to-speech translation through the XM Transformer framework. The S2ST models typically involve:

1. Speech encoding with wav2vec 2.0
2. Translation with a Transformer decoder
3. Speech synthesis with a vocoder

Models for this task are available through the model hub:

```python
# Example of loading an S2ST model
s2st_model = torch.hub.load("facebook/fairseq", "xm_transformer_s2ut_800m-es-en-st-asr-bt_h1_2022")
```

Sources:
- [fairseq/models/speech_to_text/xm_transformer.py:495-516](fairseq/models/speech_to_text/xm_transformer.py:495-516)

## Model Loading and Inference

Fairseq provides convenient interfaces for loading and using pre-trained speech models.

### Hub Interface

```mermaid
flowchart TB
    subgraph "Hub Interface for Speech Models"
        A["from_pretrained()"] --> B["Load Model & Config"]
        B --> C["S2THubInterface"]
        
        C --> D1["predict(audio)"]
        C --> D2["generate(features)"]
        
        D1 --> E["Text Output / Speech Output"]
        D2 --> E
    end
```

Sources:
- [fairseq/hub_utils.py:23-94](fairseq/hub_utils.py:23-94)
- [fairseq/models/speech_to_text/hub_interface.py:24-128](fairseq/models/speech_to_text/hub_interface.py:24-128)

### Example Usage

For ASR:
```python
# Load a wav2vec 2.0 ASR model
model = torch.hub.load("facebook/fairseq", "wav2vec_ctc", source="github")
transcription = model.predict("audio.wav")
```

For Speech Translation:
```python
# Load an XM Transformer model
s2t_model = torch.hub.load("facebook/fairseq", "xm_transformer_600m-es_en-multi_domain")
translation = s2t_model.predict("spanish_audio.wav", tgt_lang="en")
```

For TTS:
```python
# Load a TTS model
tts_model = torch.hub.load("facebook/fairseq", "tts_transformer_fastspeech2")
waveform, sample_rate = tts_model.predict("Text to synthesize", speaker=0)
```

## Data Processing

Speech processing applications require specialized data handling pipelines:

```mermaid
flowchart TB
    subgraph "Speech Data Processing"
        A["Raw Audio Files"] --> B["RawAudioDataset"]
        B --> C1["FileAudioDataset\n(from manifest)"]
        B --> C2["BinarizedAudioDataset\n(preprocessed)"]
        
        C1 --> D["Feature Extraction"]
        C2 --> D
        
        D --> E["Optional Mask Computation"]
        E --> F["Batching with Padding"]
        F --> G["Model Input"]
        
        H["Text Data"] --> I["AddTargetDataset"]
        I --> J["Text Processing\n(for ST/TTS targets)"]
        J --> K["Collated Targets"]
        
        G --> L["Training Loop"]
        K --> L
    end
```

Sources:
- [fairseq/data/audio/raw_audio_dataset.py:30-431](fairseq/data/audio/raw_audio_dataset.py:30-431)
- [fairseq/data/add_target_dataset.py:12-83](fairseq/data/add_target_dataset.py:12-83)
- [fairseq/tasks/audio_pretraining.py:28-253](fairseq/tasks/audio_pretraining.py:28-253)

## Pretraining and Fine-tuning Configurations

Fairseq uses YAML configuration files for pretraining and fine-tuning speech models:

### Wav2Vec 2.0 Base Conformer Configuration

```yaml
# Key parameters for wav2vec 2.0 base conformer pretraining
task:
  _name: audio_pretraining
  max_sample_size: 250000
  normalize: false

model:
  _name: wav2vec2
  quantize_targets: true
  final_dim: 256
  encoder_layerdrop: 0.05
  dropout_input: 0.1
  dropout_features: 0.1
  feature_grad_mult: 0.1
  encoder_embed_dim: 768
  layer_type: conformer  # Use conformer instead of transformer
  attn_type: espnet
  pos_enc_type: rel_pos  # Use relative positional encoding
```

Sources:
- [examples/wav2vec/config/pretraining/wav2vec2_conformer_base_librispeech.yaml:1-61](examples/wav2vec/config/pretraining/wav2vec2_conformer_base_librispeech.yaml:1-61)

### Wav2Vec 2.0 Large Conformer Configuration

```yaml
# Key parameters for wav2vec 2.0 large conformer pretraining
model:
  _name: wav2vec2
  quantize_targets: true
  extractor_mode: layer_norm
  layer_norm_first: true
  final_dim: 768
  latent_temp: [2.0,0.1,0.999995]
  encoder_layerdrop: 0.00
  dropout_input: 0.0
  dropout_features: 0.0
  dropout: 0.0
  attention_dropout: 0.0
  conv_bias: true
  
  encoder_layers: 24
  encoder_embed_dim: 1024
  encoder_ffn_embed_dim: 4096
  encoder_attention_heads: 16
  
  feature_grad_mult: 1.0
  
  layer_type: conformer
  attn_type: espnet
  pos_enc_type: rel_pos
```

Sources:
- [examples/wav2vec/config/pretraining/wav2vec2_conformer_large_librivox.yaml:1-73](examples/wav2vec/config/pretraining/wav2vec2_conformer_large_librivox.yaml:1-73)

## Conclusion

Fairseq offers a comprehensive framework for speech processing applications, from self-supervised pre-training to various downstream tasks like ASR, ST, TTS, and S2ST. The modular architecture makes it easy to experiment with different model configurations and build on top of state-of-the-art speech models.