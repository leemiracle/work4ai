<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/CogDL · page 5 Training and Tasks · fetched 2026-11-19 -->

# Training and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/data/dataset.py](cogdl/data/dataset.py)
- [cogdl/datasets/__init__.py](cogdl/datasets/__init__.py)
- [cogdl/experiments.py](cogdl/experiments.py)
- [cogdl/models/__init__.py](cogdl/models/__init__.py)
- [cogdl/options.py](cogdl/options.py)
- [cogdl/trainer/trainer.py](cogdl/trainer/trainer.py)
- [tests/tasks/test_graph_classification.py](tests/tasks/test_graph_classification.py)
- [tests/tasks/test_multiplex_link_prediction.py](tests/tasks/test_multiplex_link_prediction.py)
- [tests/tasks/test_unsupervised_graph_classification.py](tests/tasks/test_unsupervised_graph_classification.py)
- [tests/tasks/test_unsupervised_node_classification.py](tests/tasks/test_unsupervised_node_classification.py)

</details>



This document covers CogDL's training system and the various machine learning tasks it supports. The training system provides a unified interface for executing different types of graph learning tasks, from node classification to graph embedding generation, with support for hyperparameter optimization, distributed training, and various evaluation metrics.

For information about specific model implementations, see [Models](#4). For dataset handling and data processing, see [Datasets](#3).

## Task Categories

CogDL supports multiple categories of graph learning tasks, each with specific training paradigms and evaluation metrics:

### Task Types Overview

```mermaid
graph TD
    subgraph "Supervised Tasks"
        NC["Node Classification<br/>node_classification_mw"]
        GC["Graph Classification<br/>graph_classification_mw"]
        LP["Link Prediction<br/>link_prediction_mw"]
    end
    
    subgraph "Unsupervised Tasks"
        UNC["Unsupervised Node Classification<br/>network_embedding_mw"]
        UGC["Unsupervised Graph Classification<br/>graph_embedding_mw"]
        GE["Graph Embedding<br/>network_embedding_mw"]
    end
    
    subgraph "Specialized Tasks"
        ML["Multiplex Networks<br/>multiplex_embedding_mw"]
        KG["Knowledge Graphs<br/>knowledge_graph_mw"]
        HG["Heterogeneous Graphs<br/>heterogeneous_mw"]
    end
    
    TRAIN["train() Function"] --> NC
    TRAIN --> GC
    TRAIN --> LP
    TRAIN --> UNC
    TRAIN --> UGC
    TRAIN --> GE
    TRAIN --> ML
    TRAIN --> KG
    TRAIN --> HG
```

**Training Task Classification**
Sources: [tests/tasks/test_unsupervised_node_classification.py:1-194](), [tests/tasks/test_graph_classification.py:1-143](), [tests/tasks/test_unsupervised_graph_classification.py:1-129](), [tests/tasks/test_multiplex_link_prediction.py:1-85]()

| Task Type | Model Wrapper | Data Wrapper | Evaluation Metrics |
|-----------|---------------|--------------|-------------------|
| Node Classification | `node_classification_mw` | `node_classification_dw` | Accuracy, F1-score |
| Graph Classification | `graph_classification_mw` | `graph_classification_dw` | Accuracy, AUC |
| Graph Embedding | `network_embedding_mw` | `network_embedding_dw` | Micro-F1, Macro-F1 |
| Link Prediction | `link_prediction_mw` | `link_prediction_dw` | AUC, Hits@K |
| Multiplex Networks | `multiplex_embedding_mw` | `multiplex_embedding_dw` | ROC-AUC |

## Training Workflow

The core training process in CogDL follows a standardized workflow that handles different task types through a unified interface:

### Main Training Pipeline

```mermaid
graph TD
    EXP["experiment()<br/>Entry Point"] --> ARGS["get_default_args()<br/>Argument Processing"]
    ARGS --> BUILD_DS["build_dataset()<br/>Dataset Factory"]
    ARGS --> BUILD_MODEL["build_model()<br/>Model Factory"]
    
    BUILD_DS --> FETCH_DW["fetch_data_wrapper()<br/>Data Wrapper Selection"]
    BUILD_MODEL --> FETCH_MW["fetch_model_wrapper()<br/>Model Wrapper Selection"]
    
    FETCH_DW --> TRAIN_FUNC["train()<br/>Core Training Function"]
    FETCH_MW --> TRAIN_FUNC
    
    TRAIN_FUNC --> TRAINER["Trainer()<br/>Training Controller"]
    TRAINER --> TRAIN_LOOP["Training Loop<br/>train_step()"]
    TRAINER --> VAL_LOOP["Validation Loop<br/>val_step()"]
    TRAINER --> TEST_LOOP["Test Loop<br/>test_step()"]
    
    TRAIN_LOOP --> RESULTS["Final Results<br/>Performance Metrics"]
    VAL_LOOP --> RESULTS
    TEST_LOOP --> RESULTS
```

**Core Training Workflow**
Sources: [cogdl/experiments.py:92-231](), [cogdl/trainer/trainer.py:305-435]()

### Training Function Implementation

The main `train()` function orchestrates the entire training process:

```mermaid
graph LR
    subgraph "Setup Phase"
        SEED["set_random_seed()"]
        DATASET["build_dataset()"]
        WRAPPERS["fetch_model_wrapper()<br/>fetch_data_wrapper()"]
    end
    
    subgraph "Training Phase"
        TRAINER_INIT["Trainer()<br/>Initialization"]
        TRAIN_RUN["trainer.run()<br/>Execute Training"]
        EARLY_STOP["Early Stopping<br/>Patience Mechanism"]
    end
    
    subgraph "Evaluation Phase"
        VALIDATE["validate()<br/>Validation Step"]
        TEST["test()<br/>Final Testing"]
        SAVE["save_model()<br/>Checkpoint Saving"]
    end
    
    SEED --> DATASET
    DATASET --> WRAPPERS
    WRAPPERS --> TRAINER_INIT
    TRAINER_INIT --> TRAIN_RUN
    TRAIN_RUN --> EARLY_STOP
    EARLY_STOP --> VALIDATE
    VALIDATE --> TEST
    TEST --> SAVE
```

**Training Function Flow**
Sources: [cogdl/experiments.py:92-231](), [cogdl/trainer/trainer.py:183-217]()

## Model and Data Wrapper System

CogDL uses a wrapper-based architecture to abstract different training paradigms and data handling strategies:

### Wrapper Architecture

```mermaid
graph TB
    subgraph "Model Wrappers"
        MW_BASE["BaseModelWrapper<br/>Abstract Base"]
        MW_SUP["SupervisedModelWrapper<br/>Supervised Learning"]
        MW_UNSUP["UnsupervisedModelWrapper<br/>Unsupervised Learning"]
        MW_EMB["EmbeddingModelWrapper<br/>Embedding Models"]
    end
    
    subgraph "Data Wrappers"
        DW_BASE["BaseDataWrapper<br/>Abstract Base"]
        DW_FULL["FullGraphDataWrapper<br/>Full Graph Training"]
        DW_SAMPLE["SamplingDataWrapper<br/>Mini-batch Sampling"]
        DW_MULTI["MultiGraphDataWrapper<br/>Multiple Graphs"]
    end
    
    subgraph "Task Combinations"
        TASK1["Node Classification<br/>SupervisedMW + FullGraphDW"]
        TASK2["Graph Classification<br/>SupervisedMW + MultiGraphDW"]
        TASK3["Graph Embedding<br/>EmbeddingMW + FullGraphDW"]
    end
    
    MW_BASE --> MW_SUP
    MW_BASE --> MW_UNSUP
    MW_BASE --> MW_EMB
    
    DW_BASE --> DW_FULL
    DW_BASE --> DW_SAMPLE
    DW_BASE --> DW_MULTI
    
    MW_SUP --> TASK1
    MW_SUP --> TASK2
    MW_EMB --> TASK3
    DW_FULL --> TASK1
    DW_MULTI --> TASK2
    DW_FULL --> TASK3
```

**Wrapper System Architecture**
Sources: [cogdl/experiments.py:126-147](), [cogdl/trainer/trainer.py:15-16]()

### Wrapper Selection Logic

The system automatically selects appropriate wrappers based on the model and task type through the `get_wrappers_name()` function, with fallback to default configurations:

| Model Type | Default Model Wrapper | Default Data Wrapper |
|------------|----------------------|---------------------|
| GCN, GAT, GraphSAGE | `node_classification_mw` | `node_classification_dw` |
| DeepWalk, Node2vec | `network_embedding_mw` | `network_embedding_dw` |
| DiffPool, GIN | `graph_classification_mw` | `graph_classification_dw` |
| CompGCN, RGCN | `link_prediction_mw` | `link_prediction_dw` |

Sources: [cogdl/options.py:159-179]()

## Hyperparameter Optimization

CogDL includes an AutoML system for automated hyperparameter optimization using Optuna:

### AutoML Process

```mermaid
graph TD
    AUTO_EXP["auto_experiment()<br/>AutoML Entry Point"] --> AUTO_ML["AutoML()<br/>Optimization Controller"]
    
    AUTO_ML --> STUDY["optuna.create_study()<br/>Optimization Study"]
    STUDY --> OBJECTIVE["_objective()<br/>Objective Function"]
    
    OBJECTIVE --> SEARCH_SPACE["search_space()<br/>Hyperparameter Space"]
    SEARCH_SPACE --> RAW_EXP["raw_experiment()<br/>Single Trial"]
    RAW_EXP --> METRICS["Performance Metrics<br/>Val/Test Results"]
    
    METRICS --> COMPARE["Best Value Comparison<br/>Maximize Metric"]
    COMPARE --> UPDATE["Update Best Params<br/>best_params, best_value"]
    
    UPDATE --> TRIALS["n_trials Completed?"]
    TRIALS -->|No| OBJECTIVE
    TRIALS -->|Yes| RESULTS["Final Results<br/>best_results"]
```

**AutoML Optimization Flow**
Sources: [cogdl/experiments.py:25-77](), [cogdl/experiments.py:302-316]()

### Default Search Space

The `default_search_space()` function defines the hyperparameter search space for AutoML:

```python
# Key hyperparameters optimized by AutoML
{
    "dropout": trial.suggest_uniform("dropout", 0.2, 0.6),
    "norm": trial.suggest_categorical("norm", ["batchnorm", "layernorm"]),
    "activation": trial.suggest_categorical("activation", ["relu", "gelu"]),
    "layers_type": trial.suggest_categorical("layers_type", ["gcn", "gat", "grand", "gcnii", "drgat"]),
    "num_layers": trial.suggest_categorical("num_layers", [2, 4, 8]),
    "lr": trial.suggest_categorical("lr", [1e-3, 5e-3, 1e-2]),
    "hidden_size": trial.suggest_categorical("hidden_size", [32, 64, 128]),
    "weight_decay": trial.suggest_categorical("weight_decay", [0, 1e-5, 1e-4])
}
```

Sources: [cogdl/experiments.py:319-333]()

## Training Configuration

### Core Training Parameters

The training system supports extensive configuration through command-line arguments and programmatic interfaces:

| Parameter Category | Key Arguments | Description |
|-------------------|---------------|-------------|
| **Optimization** | `lr`, `weight_decay`, `epochs` | Learning rate, regularization, training duration |
| **Model Architecture** | `hidden_size`, `num_layers`, `dropout` | Model capacity and regularization |
| **Training Control** | `patience`, `eval_step`, `early_stopping` | Training termination and evaluation frequency |
| **Hardware** | `devices`, `cpu`, `distributed` | Device allocation and parallel training |
| **Checkpointing** | `checkpoint_path`, `resume_training` | Model persistence and recovery |

Sources: [cogdl/options.py:13-58]()

### Training Loop Details

The `Trainer` class implements the core training loop with support for various training modes:

```mermaid
graph LR
    subgraph "Training Step"
        BATCH["move_to_device()<br/>Batch Processing"]
        FORWARD["model_w.on_train_step()<br/>Forward Pass"]
        LOSS["Loss Computation<br/>loss.backward()"]
        OPTIM["Optimizer Step<br/>optimizer.step()"]
    end
    
    subgraph "Validation Step" 
        VAL_BATCH["move_to_device()<br/>Validation Batch"]
        VAL_FORWARD["model_w.on_val_step()<br/>Validation Forward"]
        VAL_METRICS["collect_notes()<br/>Metric Collection"]
    end
    
    subgraph "Control Flow"
        EARLY_STOP["Early Stopping<br/>Patience Check"]
        CHECKPOINT["save_model()<br/>Best Model Saving"]
        LOGGING["Logger Integration<br/>wandb, tensorboard"]
    end
    
    BATCH --> FORWARD
    FORWARD --> LOSS
    LOSS --> OPTIM
    
    VAL_BATCH --> VAL_FORWARD
    VAL_FORWARD --> VAL_METRICS
    VAL_METRICS --> EARLY_STOP
    EARLY_STOP --> CHECKPOINT
    CHECKPOINT --> LOGGING
```

**Training Loop Implementation**
Sources: [cogdl/trainer/trainer.py:500-563](), [cogdl/trainer/trainer.py:305-435]()

### Distributed Training Support

CogDL supports distributed training across multiple GPUs with automatic process management:

- **Process Spawning**: Automatic multi-process creation with `torch.multiprocessing`
- **Model Synchronization**: `DistributedDataParallel` for gradient synchronization
- **Data Distribution**: Rank-based data partitioning and loading
- **Result Aggregation**: Centralized result collection from distributed processes

Sources: [cogdl/trainer/trainer.py:253-275](), [cogdl/trainer/trainer.py:291-304]()

---

