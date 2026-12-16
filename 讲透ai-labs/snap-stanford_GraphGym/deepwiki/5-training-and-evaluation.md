<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/GraphGym · page 5 Training and Evaluation · fetched 2026-11-19 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/logger.py](graphgym/logger.py)
- [run/main.py](run/main.py)

</details>



This page provides an overview of GraphGym's training and evaluation system, explaining how models are trained and how their performance is assessed. For specific details about the training loop implementation, see [Training Loop](#5.1); for loss functions, see [Loss Functions](#5.2); for optimization strategies, see [Optimization](#5.3); and for logging mechanisms, see [Logging and Metrics](#5.4).

## Overview

GraphGym provides a comprehensive framework for training and evaluating Graph Neural Networks (GNNs). The training and evaluation process is highly configurable through the configuration system and follows a standard machine learning workflow. The system supports various training modes, evaluation metrics, and logging mechanisms.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        direction TB
        cfg["Configuration"]
        model["GNN Model"]
        data["Data Loaders"]
        optim["Optimizer"]
        sched["Scheduler"]
        logger["Loggers"]
        
        cfg -->|controls| model
        cfg -->|controls| data
        cfg -->|controls| optim
        cfg -->|controls| sched
        cfg -->|controls| logger
        
        model -->|forward pass| train["train()"]
        data -->|batches| train
        optim -->|updates parameters| train
        sched -->|adjusts learning rate| train
        train -->|logs metrics| logger
    end
    
    subgraph "Evaluation Components"
        direction TB
        metrics["Evaluation Metrics"]
        custom["Custom Metrics"]
        default["Default Metrics"]
        agg["Results Aggregation"]
        
        metrics --> custom
        metrics --> default
        logger -->|writes stats| agg
    end
```

Sources: [run/main.py:35-53](), [graphgym/logger.py:160-213]()

## Training Setup

The training process in GraphGym is initialized in the main script. The system first sets up the necessary components based on the configuration:

1. Datasets and data loaders
2. Loggers for train, validation, and test splits
3. Model based on the specified architecture
4. Optimizer for parameter updates
5. Learning rate scheduler

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Config as "Configuration"
    participant Dataset as "create_dataset()"
    participant Loader as "create_loader()"
    participant Logger as "create_logger()"
    participant ModelBuilder as "create_model()"
    participant Optimizer as "create_optimizer()"
    participant Scheduler as "create_scheduler()"
    participant Train as "train()"
    
    Main->>Config: load_cfg()
    Main->>Dataset: create_dataset()
    Dataset-->>Main: datasets
    Main->>Loader: create_loader(datasets)
    Loader-->>Main: loaders
    Main->>Logger: create_logger()
    Logger-->>Main: loggers
    Main->>ModelBuilder: create_model()
    ModelBuilder-->>Main: model
    Main->>Optimizer: create_optimizer(model.parameters())
    Optimizer-->>Main: optimizer
    Main->>Scheduler: create_scheduler(optimizer)
    Scheduler-->>Main: scheduler
    Main->>Train: train(loggers, loaders, model, optimizer, scheduler)
```

Sources: [run/main.py:36-53]()

## Training Process

After setup, GraphGym executes the training process. The default training mode is 'standard', but the system supports custom training modes registered via the `train_dict` registry. The training function handles:

1. Epoch-based training loops
2. Forward and backward passes
3. Model parameter updates
4. Metrics calculation
5. Logging of results

The training process runs for a configurable number of epochs (`cfg.optim.max_epoch`) and evaluates the model on validation and test sets at regular intervals.

Sources: [run/main.py:49-53]()

## Evaluation Metrics

GraphGym automatically selects appropriate evaluation metrics based on the task type (regression, binary classification, or multi-class classification).

### Default Metrics

- **Regression tasks**: Mean Absolute Error (MAE), Mean Squared Error (MSE), Root Mean Squared Error (RMSE)
- **Binary classification tasks**: Accuracy, Precision, Recall, F1 Score, AUC-ROC
- **Multi-class classification tasks**: Accuracy

```mermaid
flowchart TD
    task["Task Type"]
    
    task -->|"regression"| reg["Regression Metrics"]
    task -->|"classification_binary"| bin["Binary Classification Metrics"]
    task -->|"classification_multi"| multi["Multi-class Classification Metrics"]
    
    reg --> mae["MAE"]
    reg --> mse["MSE"]
    reg --> rmse["RMSE"]
    
    bin --> acc1["Accuracy"]
    bin --> prec["Precision"]
    bin --> rec["Recall"]
    bin --> f1["F1 Score"]
    bin --> auc["AUC-ROC"]
    
    multi --> acc2["Accuracy"]
```

Sources: [graphgym/logger.py:89-132]()

### Custom Metrics

GraphGym also supports custom evaluation metrics that can be registered and used during evaluation. These custom metrics are specified in the configuration via `cfg.custom_metrics`.

Sources: [graphgym/logger.py:167-174]()

## Logging System

GraphGym uses a comprehensive logging system to track training progress and evaluation results. The `Logger` class maintains statistics for:

1. Basic metrics (loss, learning rate, parameter count, time per iteration)
2. Task-specific metrics (based on task type)
3. Custom metrics (user-defined)

```mermaid
classDiagram
    class Logger {
        +name: str
        +task_type: str
        +out_dir: str
        +tb_writer: SummaryWriter
        +reset()
        +update_stats()
        +write_epoch()
        +close()
        -_true: List
        -_pred: List
        -_loss: float
        -_iter: int
        -_custom_stats: Dict
    }
    
    Logger "1" --> "*" Metrics: calculates
    
    class Metrics {
        <<interface>>
        +classification_binary()
        +classification_multi()
        +regression()
    }
    
    class Output {
        <<interface>>
        +console_output
        +json_files
        +tensorboard
    }
    
    Logger "1" --> "*" Output: writes to
```

The logging system outputs results to:
- Console (configurable via `cfg.print`)
- JSON files (for later aggregation and analysis)
- TensorBoard (if enabled via `cfg.tensorboard_each_run`)

Sources: [graphgym/logger.py:34-218]()

## Results Aggregation

After multiple training runs (with different random seeds), GraphGym aggregates the results using the `agg_runs()` function. This provides statistical summaries of model performance across different runs, which is useful for assessing model robustness and variability.

Sources: [run/main.py:54-55]()

## Training Configuration Options

The training and evaluation process in GraphGym can be customized using various configuration parameters:

| Configuration | Description | Default |
|---------------|-------------|---------|
| `cfg.optim.max_epoch` | Maximum number of training epochs | - |
| `cfg.train.mode` | Training mode (standard or custom) | 'standard' |
| `cfg.custom_metrics` | List of custom metric functions to use | [] |
| `cfg.tensorboard_each_run` | Whether to log to TensorBoard | False |
| `cfg.metric_best` | Metric to use for selecting the best model | - |
| `cfg.seed` | Random seed for reproducibility | - |
| `cfg.print` | Where to print logs (file, stdout, or both) | 'both' |

Sources: [run/main.py:29-34](), [graphgym/logger.py:44-46](), [graphgym/logger.py:211-212]()

## Task Type Inference

GraphGym automatically infers the task type based on the dataset and configuration. This determines which evaluation metrics to use:

```mermaid
flowchart TD
    infer["infer_task()"]
    dataset["cfg.dataset.task_type"]
    dim_out["cfg.share.dim_out"]
    
    infer -->|check| dataset
    infer -->|check| dim_out
    
    dataset -->|"regression"| reg["regression"]
    dataset -->|"classification"| class["classification check"]
    
    class -->|"dim_out <= 2"| binary["classification_binary"]
    class -->|"dim_out > 2"| multi["classification_multi"]
    
    reg --> task["task_type"]
    binary --> task
    multi --> task
```

Sources: [graphgym/logger.py:220-229]()

---

