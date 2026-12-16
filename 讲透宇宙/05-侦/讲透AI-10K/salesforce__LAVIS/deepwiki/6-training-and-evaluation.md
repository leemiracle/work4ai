<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/LAVIS · page 6 Training and Evaluation · fetched 2026-11-19 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lavis/common/config.py](lavis/common/config.py)
- [lavis/models/base_model.py](lavis/models/base_model.py)
- [lavis/runners/runner_base.py](lavis/runners/runner_base.py)
- [lavis/runners/runner_iter.py](lavis/runners/runner_iter.py)
- [lavis/tasks/base_task.py](lavis/tasks/base_task.py)
- [lavis/tasks/multimodal_classification.py](lavis/tasks/multimodal_classification.py)
- [lavis/tasks/vqa.py](lavis/tasks/vqa.py)
- [train.py](train.py)

</details>



This document provides an overview of the training and evaluation system in LAVIS. It explains how models are trained, evaluated, and how to configure the training process. For information about specific models, see [Models](#4), and for details about datasets, see [Datasets and Data Loading](#5).

## System Architecture

The training and evaluation system in LAVIS consists of several key components that work together to provide a flexible framework for training multimodal models:

```mermaid
graph TD
    subgraph "Entry Point"
        train["train.py"]
    end

    subgraph "Configuration"
        config["Config Class"]
        yaml["YAML Config Files"]
    end

    subgraph "Task System"
        task["BaseTask"]
        vqa_task["VQATask"]
        cls_task["MultimodalClassificationTask"]
        other_tasks["Other Tasks..."]
    end

    subgraph "Runner System"
        runner_base["RunnerBase"]
        runner_iter["RunnerIter"]
    end

    subgraph "Components"
        model["Model"]
        datasets["Datasets"]
        optimizer["Optimizer"]
        lr_scheduler["LR Scheduler"]
    end

    train --> |"loads"| config
    yaml --> |"defines"| config
    
    config --> |"configures"| task
    config --> |"configures"| runner_base
    
    train --> |"setup_task()"| task
    train --> |"get_runner_class()"| runner_base
    
    task --> |"build_model()"| model
    task --> |"build_datasets()"| datasets
    
    task -.-> vqa_task
    task -.-> cls_task
    task -.-> other_tasks
    
    runner_base -.-> runner_iter
    
    runner_base --> |"train()"| task
    task --> |"train_epoch()"| model
    task --> |"valid_step()"| model
    
    runner_base --> |"creates"| optimizer
    runner_base --> |"creates"| lr_scheduler
```

Sources: [train.py:92-98](), [lavis/runners/runner_base.py:47-66](), [lavis/tasks/base_task.py:29-60]()

## Training Workflow

The training workflow starts with `train.py`, which coordinates the setup and execution of the training process:

```mermaid
sequenceDiagram
    participant train as train.py
    participant config as Config
    participant task as Task
    participant runner as Runner
    
    train->>config: Parse args and load config
    Note over train: setup_seeds()
    Note over train: init_distributed_mode()
    
    train->>task: tasks.setup_task(cfg)
    task->>task: build_datasets(cfg)
    task->>task: build_model(cfg)
    
    train->>runner: get_runner_class(cfg)
    train->>runner: create Runner(cfg, task, model, datasets)
    
    runner->>runner: setup_output_dir()
    runner->>runner: Initialize optimizer, LR scheduler, etc.
    
    train->>runner: runner.train()
    
    loop For each epoch
        runner->>task: train_epoch(epoch, model, data_loader, ...)
        
        alt Validation frequency met
            runner->>task: eval_epoch(split_name, cur_epoch)
            Note over runner: Save best checkpoint if improved
        end
        
        Note over runner: Save checkpoint periodically
    end
    
    runner->>task: evaluate(cur_epoch="best")
    Note over runner: Final evaluation on test set
```

Sources: [train.py:74-99](), [lavis/runners/runner_base.py:363-434]()

## Runner System

The Runner system is responsible for managing the training process. LAVIS provides two types of runners:

1. **RunnerBase**: Epoch-based training
2. **RunnerIter**: Iteration-based training for large datasets

### RunnerBase

RunnerBase manages the training loop, optimization, checkpointing, and evaluation in an epoch-based manner:

```mermaid
classDiagram
    class RunnerBase {
        +__init__(cfg, task, model, datasets, job_id)
        +train()
        +evaluate()
        +train_epoch()
        +eval_epoch()
        +create_loaders()
        +_save_checkpoint()
        +_load_checkpoint()
        +properties: model, optimizer, lr_scheduler, dataloaders
    }
```

Key responsibilities include:
- Setting up the model, optimizer, and learning rate scheduler
- Creating data loaders
- Running the training and evaluation loops
- Saving and loading checkpoints

Sources: [lavis/runners/runner_base.py:38-189](), [lavis/runners/runner_base.py:363-434]()

### Runner Properties

The Runner exposes various properties to access training components:

```
device              - Device for training (CPU/CUDA)
use_distributed     - Whether distributed training is enabled
model               - The model (wrapped in DDP if distributed)
optimizer           - Optimizer for parameter updates
scaler              - Gradient scaler for mixed precision
lr_scheduler        - Learning rate scheduler
dataloaders         - Data loaders by split (train, val, test)
max_epoch           - Maximum training epochs
log_freq            - Logging frequency
save_freq           - Checkpoint saving frequency
val_freq            - Validation frequency
```

Sources: [lavis/runners/runner_base.py:68-336]()

## Task System

The Task system defines task-specific logic for training and evaluation. Each task provides methods for model building, dataset preparation, and evaluation metrics:

```mermaid
classDiagram
    class BaseTask {
        +setup_task()
        +build_model()
        +build_datasets()
        +train_step()
        +valid_step()
        +train_epoch()
        +evaluation()
        +before_training()
        +before_evaluation()
        +after_evaluation()
    }
    
    class VQATask {
        +setup_task()
        +build_datasets()
        +valid_step()
        +after_evaluation()
    }
    
    class MultimodalClassificationTask {
        +setup_task()
        +valid_step()
        +after_evaluation()
    }
    
    BaseTask <|-- VQATask
    BaseTask <|-- MultimodalClassificationTask
```

Sources: [lavis/tasks/base_task.py:19-294](), [lavis/tasks/vqa.py:22-93](), [lavis/tasks/multimodal_classification.py:20-49]()

### Training and Evaluation Steps

The task system implements the core training and evaluation logic:

1. **train_step()**: Performs a single training step, computing loss.
2. **valid_step()**: Performs a single validation step.
3. **train_epoch()**: Manages the training process for an epoch.
4. **evaluation()**: Manages the evaluation process.

These methods are implemented in BaseTask and can be overridden by task-specific implementations.

Sources: [lavis/tasks/base_task.py:62-103](), [lavis/tasks/base_task.py:104-254]()

## Inner Training Loop

The inner training loop, implemented in `BaseTask._train_inner_loop()`, handles both epoch-based and iteration-based training:

```mermaid
flowchart TD
    Start["_train_inner_loop()"] --> Setup["Setup metrics logger"]
    Setup --> IterLoop["Iterate through batches"]
    IterLoop --> LoadBatch["Load batch"]
    LoadBatch --> PrepSample["Prepare sample"]
    PrepSample --> UpdateLR["Update learning rate"]
    UpdateLR --> Forward["Forward pass"]
    Forward --> Loss["Compute loss"]
    Loss --> Backward["Backward pass"]
    
    Backward --> CheckAccum{"Accumulation\nstep?"}
    CheckAccum -- Yes --> Optimize["Update parameters"]
    CheckAccum -- No --> NextBatch["Next batch"]
    
    Optimize --> NextBatch
    NextBatch --> CheckDone{"Completed?"}
    CheckDone -- No --> IterLoop
    CheckDone -- Yes --> LogStats["Log statistics"]
    LogStats --> End["Return stats"]
```

The training loop supports:
- Mixed precision training with AMP
- Gradient accumulation over multiple iterations
- Learning rate scheduling
- Metric logging

Sources: [lavis/tasks/base_task.py:157-254]()

## Configuration System

LAVIS uses a YAML-based configuration system to define all aspects of training and evaluation:

```mermaid
graph TD
    ConfigFile["Configuration YAML"] --> RunConfig["run: Runner Configuration"]
    ConfigFile --> ModelConfig["model: Model Configuration"]
    ConfigFile --> DatasetConfig["datasets: Dataset Configuration"]
    
    RunConfig --> RunnerParams["Runner parameters:
    - runner (base/iter)
    - task
    - output_dir
    - batch_size_train
    - batch_size_eval
    - num_workers
    - seed
    - evaluate"]
    
    RunConfig --> OptimParams["Optimization parameters:
    - init_lr 
    - min_lr
    - weight_decay
    - max_epoch/max_iters
    - warmup_steps"]
    
    RunConfig --> SplitsParams["Split parameters:
    - train_splits
    - valid_splits
    - test_splits"]
```

The configuration is processed by the `Config` class, which loads YAML files and command-line arguments.

Sources: [lavis/common/config.py:16-167]()

## Checkpointing System

The checkpointing system saves and loads model state during training:

```mermaid
flowchart TD
    subgraph "Save Checkpoint"
        SaveStart["_save_checkpoint()"] --> ModelState["Get model state"]
        ModelState --> SaveObj["Create save object:
        - model state
        - optimizer state
        - config
        - scaler state
        - epoch/iteration"]
        SaveObj --> SaveFile["Save to file"]
    end
    
    subgraph "Load Checkpoint"
        LoadStart["_load_checkpoint()"] --> LoadFile["Load from file/URL"]
        LoadFile --> ExtractState["Extract model state"]
        ExtractState --> LoadModel["Load model state"]
        LoadModel --> LoadOptim["Load optimizer state"]
        LoadOptim --> LoadScaler["Load scaler state"]
        LoadScaler --> SetEpoch["Set starting epoch/iteration"]
    end
```

Checkpoints include the model state, optimizer state, scheduler state, and training progress.

Sources: [lavis/runners/runner_base.py:585-656]()

## Using the Training System

To train a model, you need a configuration YAML file and the training script:

```bash
python train.py --cfg-path path/to/config.yaml
```

To evaluate a model without training, set `evaluate: True` in your config:

```bash
python train.py --cfg-path path/to/config.yaml --options run.evaluate=True
```

## Example Configuration

Here's a simplified example configuration for training a VQA model:

```yaml
run:
  task: vqa
  runner: runner_base
  max_epoch: 10
  batch_size_train: 32
  batch_size_eval: 64
  num_workers: 4
  init_lr: 2e-5
  min_lr: 0
  weight_decay: 0.05
  valid_splits: [val]
  test_splits: [test]
  train_splits: [train]
  output_dir: "output/vqa_experiment"

model:
  arch: blip_vqa
  model_type: base

datasets:
  vqa:
    type: default
```

## Advanced Features

### Distributed Training

LAVIS supports distributed training using PyTorch's DistributedDataParallel (DDP):

- The model is wrapped with DDP in `RunnerBase.model`
- Distributed samplers are created for data loaders
- Metrics are synchronized across processes

Sources: [lavis/runners/runner_base.py:85-97](), [lavis/runners/runner_base.py:504-563]()

### Mixed Precision Training

Mixed precision training is supported through PyTorch's automatic mixed precision (AMP):

- A GradScaler is created in `RunnerBase.scaler`
- Training uses `torch.cuda.amp.autocast()`
- Loss is scaled during the backward pass

Sources: [lavis/runners/runner_base.py:123-130](), [lavis/tasks/base_task.py:225-233]()

### Gradient Accumulation

Gradient accumulation allows training with larger effective batch sizes:

- Gradients are accumulated over multiple iterations
- Model parameters are updated after `accum_grad_iters` iterations
- Configured with the `accum_grad_iters` parameter

Sources: [lavis/tasks/base_task.py:227-242]()

## Practical Tips

1. **Resource Management**: Adjust `batch_size_train`, `batch_size_eval`, and `num_workers` based on available GPU memory and CPU cores.

2. **Learning Rate**: Start with a reasonable `init_lr` (typically 1e-5 to 5e-5 for fine-tuning pre-trained models).

3. **Monitoring**: Use the logged metrics to monitor training progress and validation performance.

4. **Early Stopping**: The system automatically saves the best model based on validation metrics.

5. **Distributed Training**: To run distributed training, use `torchrun` or `python -m torch.distributed.launch`.

Sources: [lavis/runners/runner_base.py:247-262](), [lavis/runners/runner_base.py:386-408]()

---

