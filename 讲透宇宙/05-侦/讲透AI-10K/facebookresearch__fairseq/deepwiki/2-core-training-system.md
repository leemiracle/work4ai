<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fairseq · page 2 Core Training System · fetched 2026-11-19 -->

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

