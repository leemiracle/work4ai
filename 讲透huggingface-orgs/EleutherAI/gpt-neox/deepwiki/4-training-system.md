<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/gpt-neox · page 4 Training System · fetched 2026-11-18 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/neox_arguments.md](configs/neox_arguments.md)
- [deepy.py](deepy.py)
- [megatron/logging.py](megatron/logging.py)
- [megatron/neox_arguments/arguments.py](megatron/neox_arguments/arguments.py)
- [megatron/neox_arguments/neox_args.py](megatron/neox_arguments/neox_args.py)
- [megatron/training.py](megatron/training.py)
- [megatron/utils.py](megatron/utils.py)
- [train.py](train.py)

</details>



The Training System in GPT-NeoX is responsible for the actual training process of language models, orchestrating the interaction between model components, optimizers, data loaders, and distributed training infrastructure. This page explains the design and operation of the training system, including the main workflows, components, and their interactions.

For configuration details, see [Configuration System](#2). For information about the model architecture, see [Model Architecture](#3).

## Overview of the Training System

The GPT-NeoX Training System provides a comprehensive framework for training large language models across multiple GPUs and nodes. It handles everything from initializing the training environment to managing the training loop, validation, checkpointing, and logging metrics.

The training system is designed with distributed training in mind, supporting various forms of parallelism (tensor, pipeline, and data) to enable efficient training of large models on multiple GPUs.

```mermaid
graph TD
    subgraph "Training Execution Flow"
        train_py["train.py"] --> |calls| pretrain["pretrain()"]
        deepy_py["deepy.py"] --> |launches| train_py
        
        pretrain --> initialize["Initialize Megatron"]
        pretrain --> build_dataloaders["Build Data Loaders"]
        pretrain --> setup_model["Setup Model & Optimizer"]
        pretrain --> train_loop["Training Loop"]
        
        train_loop --> forward["Forward Pass"]
        train_loop --> backward["Backward Pass"]
        train_loop --> optimize["Optimizer Step"]
        train_loop --> checkpoint["Checkpoint (periodic)"]
        train_loop --> validate["Validation (periodic)"]
        
        validate --> eval["evaluate_and_print_results()"]
    end
```

Sources: [megatron/training.py:219-352](megatron/training.py:219-352), [train.py:18-35](train.py:18-35), [deepy.py:1-42](deepy.py:1-42)

## Training System Architecture

The Training System is built around a few central components that work together to enable efficient distributed training of large language models:

```mermaid
graph TD
    subgraph "Training System Components"
        pretrain_func["pretrain() Function"] --> train_func["train() Function"]
        train_func --> forward_step["forward_step() Function"]
        train_func --> backward_step["backward_step() Function"]
        
        pretrain_func --> setup_model["setup_model_and_optimizer()"]
        pretrain_func --> data_loaders["build_train_valid_test_data_loaders()"]
        
        forward_step --> get_batch["get_batch()"]
        
        train_func --> lr_scheduler["Learning Rate Scheduler"]
        train_func --> logging["Training Logging"]
        train_func --> checkpointing["Save Checkpoint"]
        
        logging --> wandb["WandB Integration"]
        logging --> tensorboard["TensorBoard Integration"]
        logging --> comet["Comet Integration"]
    end
```

Sources: [megatron/training.py:219-352](megatron/training.py:219-352), [megatron/training.py:597-713](megatron/training.py:597-713), [megatron/logging.py:240-589](megatron/logging.py:240-589)

## Training Pipeline

The training pipeline in GPT-NeoX consists of several stages that are executed in sequence. The entire process is orchestrated by the `pretrain()` function in the `megatron/training.py` file.

### Initialization and Setup

The training process begins with initializing the Megatron framework, building data loaders, and setting up the model and optimizer:

1. **Configuration Loading**: The `NeoXArgs` class parses configuration files and command-line arguments
2. **Megatron Initialization**: Initializes distributed training environment and sets up communication
3. **Data Loader Creation**: Builds data loaders for training, validation, and testing
4. **Model and Optimizer Setup**: Creates the model, optimizer, and learning rate scheduler

```mermaid
sequenceDiagram
    participant train_py as "train.py"
    participant neox_args as "NeoXArgs"
    participant pretrain as "pretrain() Function"
    participant megatron as "Megatron Initialization"
    participant data as "Data Loaders"
    participant model as "Model & Optimizer"
    
    train_py->>neox_args: Parse arguments
    train_py->>neox_args: Configure distributed args
    train_py->>neox_args: Build tokenizer
    train_py->>neox_args: Initialize tensorboard/comet
    train_py->>pretrain: Call pretrain(neox_args)
    
    pretrain->>neox_args: Initialize wandb
    pretrain->>megatron: Initialize Megatron framework
    pretrain->>data: Build data loaders
    pretrain->>model: Setup model & optimizer
    pretrain->>pretrain: Update iterations count
    pretrain->>pretrain: Start training loop
```

Sources: [train.py:18-35](train.py:18-35), [megatron/training.py:219-254](megatron/training.py:219-254)

### Training Loop

The core of the training system is the `train()` function, which implements the training loop:

1. **Iteration Loop**: Loops through the specified number of training iterations
2. **Forward Pass**: Processes a batch of data through the model
3. **Backward Pass**: Computes gradients for the model parameters
4. **Optimizer Step**: Updates model parameters using the computed gradients
5. **Logging**: Records and reports various metrics during training
6. **Checkpointing**: Periodically saves model state to disk
7. **Validation**: Periodically evaluates the model on validation data

```mermaid
graph TD
    subgraph "Training Loop Workflow"
        start["Start Training Loop"] --> |"for each iteration"| forward["Forward Pass"]
        forward --> backward["Backward Pass"]
        backward --> optimize["Optimizer Step"]
        optimize --> skipped{"Iteration Skipped?"}
        
        skipped -->|"Yes"| adjust["Adjust LR Schedule"]
        skipped -->|"No"| update["Update LR Schedule"]
        
        adjust --> next_iter["Next Iteration"]
        update --> should_log{"Log Interval?"}
        
        should_log -->|"Yes"| log["Log Metrics"]
        should_log -->|"No"| should_checkpoint{"Checkpoint Interval?"}
        log --> should_checkpoint
        
        should_checkpoint -->|"Yes"| save["Save Checkpoint"]
        should_checkpoint -->|"No"| should_validate{"Validation Interval?"}
        save --> should_validate
        
        should_validate -->|"Yes"| validate["Run Validation"]
        should_validate -->|"No"| next_iter
        validate --> next_iter
        
        next_iter --> |"check if done"| done{"Training Complete?"}
        done -->|"Yes"| end["End Training"]
        done -->|"No"| forward
    end
```

Sources: [megatron/training.py:714-1030](megatron/training.py:714-1030)

## Data Processing for Training

The training system includes specialized functions for processing data batches during training. The key components include:

1. **Batch Generation**: Functions like `get_batch()` and `get_batch_pipe()` prepare batches of data for training
2. **Attention Mask Generation**: Creates masks to ensure autoregressive behavior during training
3. **Position ID Generation**: Generates position embeddings for transformer models

```mermaid
graph TB
    subgraph "Data Flow in Training"
        data_iterator["Data Iterator"] --> get_batch["get_batch()"]
        
        get_batch --> tokens["Tokens (Input)"]
        get_batch --> labels["Labels (Target)"]
        get_batch --> loss_mask["Loss Mask"]
        get_batch --> attention_mask["Attention Mask"]
        get_batch --> position_ids["Position IDs"]
        
        tokens --> forward_step["forward_step()"]
        labels --> forward_step
        loss_mask --> forward_step
        attention_mask --> forward_step
        position_ids --> forward_step
        
        forward_step --> loss["Loss Calculation"]
    end
```

Sources: [megatron/training.py:355-530](megatron/training.py:355-530), [megatron/utils.py:83-110](megatron/utils.py:83-110)

## Optimization Process

The training system includes an optimization process that handles learning rate scheduling, gradient computation, and parameter updates:

1. **Learning Rate Scheduling**: Manages learning rate decay and warmup
2. **Gradient Computation**: Calculates gradients during the backward pass
3. **Optimizer State Management**: Maintains optimizer states for efficient updates
4. **Distributed Optimization**: Handles gradient synchronization across distributed processes

```mermaid
graph TD
    subgraph "Optimization Process"
        loss["Loss Calculation"] --> backward["Backward Pass"]
        backward --> gradients["Gradients"]
        
        gradients --> grad_norm["Gradient Normalization"]
        grad_norm --> update["Parameter Update"]
        
        lr_scheduler["Learning Rate Scheduler"] --> |"provides LR"| update
        
        iteration["Iteration Counter"] --> lr_scheduler
        update --> next_iter["Next Iteration"]
        next_iter --> iteration
    end
```

Sources: [megatron/training.py:714-817](megatron/training.py:714-817), [megatron/neox_arguments/neox_args.py:660-689](megatron/neox_arguments/neox_args.py:660-689)

## Distributed Training Features

GPT-NeoX implements several distributed training strategies to efficiently train large models across multiple GPUs and nodes:

1. **Tensor Parallelism**: Splits model layers across GPUs to enable larger models
2. **Pipeline Parallelism**: Distributes model layers across multiple nodes
3. **Data Parallelism**: Processes different batches of data on different GPUs
4. **Mixed Precision Training**: Supports FP16 and BF16 for more efficient computation

The training system handles the complexities of these parallelism strategies automatically based on the configuration.

```mermaid
graph TD
    subgraph "Distributed Training Components"
        train_func["train() Function"] --> |uses| mpu["Model Parallel Utility"]
        train_func --> |uses| dist["Distributed Communication"]
        
        forward_step["forward_step()"] --> |"with"| tensor_parallel["Tensor Parallelism"]
        forward_step --> |"or"| pipeline_parallel["Pipeline Parallelism"]
        
        backward_step["backward_step()"] --> |"with"| allreduce["Gradient AllReduce"]
        
        mpu --> tensor_parallel
        mpu --> pipeline_parallel
        dist --> allreduce
    end
```

Sources: [megatron/training.py:919-1030](megatron/training.py:919-1030), [megatron/neox_arguments/neox_args.py:54-98](megatron/neox_arguments/neox_args.py:54-98)

## Checkpointing and Logging

The training system includes comprehensive checkpointing and logging features to monitor training progress and resume from saved states:

1. **Checkpoint Saving**: Periodically saves model, optimizer, and training state
2. **Metric Logging**: Records various metrics during training
3. **External Integration**: Supports WandB, TensorBoard, and Comet for visualization
4. **Performance Monitoring**: Tracks iteration time, throughput, loss, and other metrics

```mermaid
graph TD
    subgraph "Checkpointing and Logging"
        train_func["train() Function"] --> |calls| save_checkpoint["save_checkpoint()"]
        train_func --> |calls| training_log["training_log()"]
        
        training_log --> wandb_log["WandB Logging"]
        training_log --> tb_log["TensorBoard Logging"]
        training_log --> comet_log["Comet Logging"]
        training_log --> console_log["Console Logging"]
        
        metrics["Training Metrics"] --> training_log
        
        subgraph "Metrics Tracked"
            loss["Loss Values"]
            lr["Learning Rate"]
            iter_time["Iteration Time"]
            samples_sec["Samples/Second"]
            flops["FLOPS/GPU"]
            memory["Memory Usage"]
        end
        
        loss --> metrics
        lr --> metrics
        iter_time --> metrics
        samples_sec --> metrics
        flops --> metrics
        memory --> metrics
    end
```

Sources: [megatron/training.py:240-254](megatron/training.py:240-254), [megatron/logging.py:240-589](megatron/logging.py:240-589)

## Training Configuration Options

The training system is highly configurable through the `NeoXArgs` configuration system. Here are the key training-related configuration options:

| Category | Parameter | Description |
|----------|-----------|-------------|
| **Training** | `train_iters` | Number of training iterations |
| | `train_batch_size` | Global batch size for training |
| | `train_micro_batch_size_per_gpu` | Batch size per GPU |
| | `gradient_accumulation_steps` | Steps for gradient accumulation |
| | `checkpoint_activations` | Whether to use gradient checkpointing |
| **Learning Rate** | `lr` | Base learning rate |
| | `lr_decay_style` | Learning rate schedule (constant, linear, cosine) |
| | `lr_decay_iters` | Number of iterations to decay LR over |
| | `warmup` | Percentage of training for LR warmup |
| | `min_lr` | Minimum learning rate |
| **Optimizer** | `optimizer_type` | Type of optimizer (adam, onebitadam, etc.) |
| | `zero_stage` | ZeRO optimizer stage for memory efficiency |
| | `zero_contiguous_gradients` | Contiguous memory for gradients |
| **Checkpointing** | `save` | Whether to save checkpoints |
| | `save_interval` | Iterations between checkpoints |
| | `no_save_optim` | Don't save optimizer state |
| **Logging** | `log_interval` | Iterations between logging |
| | `tensorboard_dir` | Directory for TensorBoard logs |
| | `use_wandb` | Whether to use Weights & Biases |

Sources: [megatron/neox_arguments/neox_args.py:660-689](megatron/neox_arguments/neox_args.py:660-689), [megatron/neox_arguments/neox_args.py:1462-1732](megatron/neox_arguments/neox_args.py:1462-1732)

## Training System Implementation

The core implementation of the Training System is spread across several key files:

1. **Entry Points**:
   - `train.py`: Main script for launching training
   - `deepy.py`: Wrapper around DeepSpeed launcher for distributed training

2. **Core Training Logic**:
   - `megatron/training.py`: Contains the primary training functions including `pretrain()` and `train()`
   - `megatron/utils.py`: Utility functions for training

3. **Configuration**:
   - `megatron/neox_arguments/neox_args.py`: Defines training configuration parameters
   - `megatron/neox_arguments/arguments.py`: Handles argument parsing and configuration loading

4. **Metrics and Logging**:
   - `megatron/logging.py`: Functions for logging metrics and training progress

The `pretrain()` function in `megatron/training.py` is the main entry point that orchestrates the entire training process, while the `train()` function implements the actual training loop.

```mermaid
graph TD
    subgraph "Training System Code Organization"
        train_py["train.py"] --> |main entry point| megatron_training["megatron/training.py"]
        deepy_py["deepy.py"] --> |launcher| train_py
        
        megatron_training --> |defines| pretrain["pretrain()"]
        megatron_training --> |defines| train_func["train()"]
        megatron_training --> |defines| forward_step["forward_step()"]
        
        megatron_arguments["megatron/neox_arguments/"] --> |provides config to| megatron_training
        megatron_utils["megatron/utils.py"] --> |utility functions| megatron_training
        megatron_logging["megatron/logging.py"] --> |logging utilities| megatron_training
    end
```

Sources: [train.py:18-35](train.py:18-35), [deepy.py:1-42](deepy.py:1-42), [megatron/training.py:219-352](megatron/training.py:219-352)

## Performance Monitoring and Optimization

The Training System includes features for monitoring performance and optimizing training efficiency:

1. **Timers**: Track time spent in different parts of the training loop
2. **FLOPS Calculation**: Estimates computational efficiency
3. **Memory Usage Tracking**: Monitors GPU memory usage
4. **Overflow Detection**: Detects and handles numerical instabilities
5. **Gradient Norm Tracking**: Monitors gradient magnitudes during training

```mermaid
graph TD
    subgraph "Performance Monitoring"
        train_func["train()"] --> |initializes| timers["Timers"]
        
        timers --> forward_time["Forward Pass Time"]
        timers --> backward_time["Backward Pass Time"]
        timers --> optimizer_time["Optimizer Time"]
        timers --> batch_time["Batch Loading Time"]
        
        train_func --> |calculates| throughput["Throughput (samples/sec)"]
        train_func --> |calculates| flops["FLOPS per GPU"]
        train_func --> |monitors| memory["Memory Usage"]
        train_func --> |detects| overflow["Overflow Monitor"]
        
        logging["training_log()"] --> |reports| console["Console Output"]
        logging --> |logs to| wandb["WandB Dashboard"]
        logging --> |logs to| tensorboard["TensorBoard"]
        
        forward_time --> logging
        backward_time --> logging
        optimizer_time --> logging
        batch_time --> logging
        throughput --> logging
        flops --> logging
        memory --> logging
    end
```

Sources: [megatron/utils.py:230-323](megatron/utils.py:230-323), [megatron/logging.py:240-589](megatron/logging.py:240-589)

## Example Training Workflow

Here's a typical workflow of using the GPT-NeoX Training System:

1. Create or modify configuration YAML files with desired settings
2. Launch training using the `deepy.py` wrapper:
   ```bash
   ./deepy.py train.py ./configs/my_model.yml ./configs/my_cluster.yml
   ```
3. Monitor training progress through logs and metrics dashboards
4. After training completes, use the saved checkpoints for inference or fine-tuning

The Training System handles all the complexities of distributed training, optimization, and model management, allowing users to focus on the configurations and hyperparameters.

Sources: [README.md:374-393](README.md:374-393)

---

