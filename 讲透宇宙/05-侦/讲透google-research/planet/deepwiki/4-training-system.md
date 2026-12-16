<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/planet · page 4 Training System · fetched 2026-11-24 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/training/define_model.py](planet/training/define_model.py)
- [planet/training/utility.py](planet/training/utility.py)

</details>



This document provides an overview of PlaNet's training infrastructure, which orchestrates the model learning process, optimization, and active data collection. The training system coordinates between model definition, objective computation, optimization, and monitoring to implement the complete model-based reinforcement learning pipeline.

For detailed information about the training process mechanics, see [Training Process](#4.1). For monitoring and summary generation, see [Monitoring and Summaries](#4.2). For configuration of training parameters, see [Configuration System](#2).

## Architecture Overview

PlaNet's training system is built around a central orchestration pattern that coordinates multiple subsystems. The core training loop integrates model learning with active data collection, enabling the system to learn world models while simultaneously using them for planning and control.

### Training System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["config"]
        LogDir["logdir"]
        Datasets["datasets"]
    end
    
    subgraph "Training Orchestration"
        TrainFunc["utility.train()"]
        Trainer["trainer_.Trainer"]
        DefineModel["define_model.define_model()"]
    end
    
    subgraph "Model Construction"
        Cell["config.cell()"]
        Encoder["config.encoder"]
        Heads["config.heads"]
        Graph["tools.AttrDict(graph)"]
    end
    
    subgraph "Objective System"
        ComputeObj["utility.compute_objectives()"]
        Objectives["Objective namedtuples"]
        ApplyOpt["utility.apply_optimizers()"]
    end
    
    subgraph "Data Management"
        GetBatch["utility.get_batch()"]
        InitialEpisodes["utility.collect_initial_episodes()"]
        SimulateEpisodes["utility.simulate_episodes()"]
    end
    
    subgraph "Monitoring"
        Summaries["TensorFlow summaries"]
        PrintMetrics["utility.print_metrics()"]
        SaveConfig["utility.save_config()"]
    end
    
    Config --> TrainFunc
    LogDir --> TrainFunc
    Datasets --> TrainFunc
    
    TrainFunc --> Trainer
    TrainFunc --> DefineModel
    
    DefineModel --> Cell
    DefineModel --> Encoder  
    DefineModel --> Heads
    Cell --> Graph
    Encoder --> Graph
    Heads --> Graph
    
    Graph --> ComputeObj
    ComputeObj --> Objectives
    Objectives --> ApplyOpt
    
    Datasets --> GetBatch
    GetBatch --> DefineModel
    
    DefineModel --> SimulateEpisodes
    Config --> InitialEpisodes
    
    ApplyOpt --> Summaries
    DefineModel --> PrintMetrics
    Config --> SaveConfig
```

Sources: [planet/training/utility.py:132-190](), [planet/training/define_model.py:28-96]()

## Core Training Components

The training system consists of several key components that work together to implement the complete learning pipeline.

### Training Orchestrator

The `utility.train()` function serves as the main entry point for training, coordinating between configuration loading, dataset management, and the core training loop. It creates a `trainer_.Trainer` instance that manages training phases, checkpointing, and summary generation.

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `utility.train()` | Main training orchestration | Configuration management, dataset handling, training loop |
| `trainer_.Trainer` | Training state management | Phase management, checkpointing, logging |
| `define_model.define_model()` | Model graph construction | TensorFlow graph building, objective setup |

### Objective System

The training system uses a flexible objective system based on the `Objective` namedtuple, which allows for multiple loss terms with different optimization targets and variable scoping.

```mermaid
graph LR
    subgraph "Objective Computation"
        Posterior["posterior states"]
        Prior["prior states"] 
        Target["target data"]
        
        ComputeObj["utility.compute_objectives()"]
        
        Posterior --> ComputeObj
        Prior --> ComputeObj
        Target --> ComputeObj
    end
    
    subgraph "Objective Types"
        Divergence["divergence objective"]
        Overshooting["overshooting objective"]
        HeadObj["head prediction objectives"]
        
        ComputeObj --> Divergence
        ComputeObj --> Overshooting  
        ComputeObj --> HeadObj
    end
    
    subgraph "Optimization"
        ObjectiveList["List[Objective]"]
        ApplyOpt["utility.apply_optimizers()"]
        Optimizers["config.optimizers"]
        
        Divergence --> ObjectiveList
        Overshooting --> ObjectiveList
        HeadObj --> ObjectiveList
        
        ObjectiveList --> ApplyOpt
        Optimizers --> ApplyOpt
    end
```

Sources: [planet/training/utility.py:32-34](), [planet/training/utility.py:192-235](), [planet/training/utility.py:237-277]()

### Active Data Collection

A key feature of the training system is active data collection, where the model is used during training to collect new episodes through simulation. This enables continuous improvement of the dataset as the model learns.

The data collection process involves:

1. **Initial Episode Collection**: Random episodes collected before training begins via `utility.collect_initial_episodes()`
2. **Training-time Collection**: Episodes collected using the current model through `utility.simulate_episodes()`
3. **Batch Processing**: Data loading and batching through `utility.get_batch()`

## Training Data Flow

The training system processes data through multiple stages, from initial collection through optimization:

```mermaid
graph TD
    subgraph "Data Sources"
        RandomEps["Random Episodes"]
        TrainEps["Training Episodes"]
        TestData["Test Dataset"]
    end
    
    subgraph "Data Processing"
        InitialCollect["collect_initial_episodes()"]
        GetBatch["get_batch()"]
        DataDict["data dictionary"]
    end
    
    subgraph "Model Processing"
        Embedded["encoder(data)"]
        ClosedLoop["tools.unroll.closed_loop()"]
        PriorPost["prior, posterior states"]
    end
    
    subgraph "Objective Computation"
        CompObj["compute_objectives()"]
        ObjList["objectives list"]
        ApplyOpt["apply_optimizers()"]
    end
    
    subgraph "Outputs"
        Summaries["summaries"]
        Score["score"]
        Updates["parameter updates"]
    end
    
    RandomEps --> InitialCollect
    TrainEps --> GetBatch
    TestData --> GetBatch
    
    InitialCollect --> GetBatch
    GetBatch --> DataDict
    DataDict --> Embedded
    
    Embedded --> ClosedLoop
    ClosedLoop --> PriorPost
    
    PriorPost --> CompObj
    CompObj --> ObjList
    ObjList --> ApplyOpt
    
    ApplyOpt --> Summaries
    ApplyOpt --> Updates
    CompObj --> Score
```

Sources: [planet/training/define_model.py:53-96](), [planet/training/utility.py:102-129](), [planet/training/utility.py:328-344]()

## Configuration Integration

The training system is heavily configuration-driven, with most behavior controlled through the configuration object. Key configuration aspects include:

- **Model Architecture**: Cell type, encoder/decoder specifications, head configurations
- **Training Parameters**: Batch sizes, step counts, learning rates
- **Loss Configuration**: Loss scales, gradient head specifications, free nats
- **Data Collection**: Episode collection schedules, environment parameters
- **Monitoring**: Logging frequencies, checkpoint intervals, summary settings

The configuration system enables flexible experimentation without code changes, supporting different model architectures, training strategies, and hyperparameter settings through declarative configuration.

## Training Phases

The training system supports multiple phases with different behaviors:

| Phase | Purpose | Data Source | Operations |
|-------|---------|-------------|------------|
| `train` | Model learning | Training dataset | Gradient updates, active collection |
| `test` | Evaluation | Test dataset | Forward pass only, metrics computation |

Phase switching is handled automatically by the `trainer_.Trainer` class based on the configured step counts and schedules.

Sources: [planet/training/utility.py:132-190](), [planet/training/define_model.py:28-96](), [planet/training/utility.py:237-277]()

---

