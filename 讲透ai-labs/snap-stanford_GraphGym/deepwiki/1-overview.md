<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/GraphGym · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



GraphGym is a comprehensive platform for designing, evaluating, and analyzing Graph Neural Networks (GNNs). It provides a modular, reproducible, and scalable framework that enables systematic exploration of GNN architectures and their performance on various graph-based tasks.

For installation instructions, see [Installation and Setup](#1.1). For getting started with basic examples, see [Basic Usage](#1.2).

Sources: [README.md:1-6]()

## Purpose and Design Philosophy

GraphGym addresses several key challenges in GNN research and application development:

1. **Systematic GNN Design Space Exploration**: With hundreds of possible GNN architectures, selecting the optimal model for a specific task is challenging. GraphGym enables systematic evaluation of design choices.

2. **Reproducibility**: Every experiment is fully specified through configuration files, ensuring results can be reproduced.

3. **Scalability**: Supports running thousands of experiments in parallel and automatically aggregates results.

4. **Extensibility**: Modular architecture allows for easy customization of any component.

Sources: [README.md:44-70]()

## High-Level Architecture

The following diagram illustrates the high-level architecture of GraphGym:

```mermaid
graph TD
    subgraph "Core Components"
        Config["Configuration System\n(cfg)"] --> ModelBuilder["Model Builder\n(create_model)"]
        Config --> Loader["Data Loader\n(load_dataset)"]
        Config --> Optimizer["Optimizer/Scheduler\n(create_optimizer)"]
        Config --> Logger["Logger\n(create_logger)"]
        Config --> DeviceUtils["Device Utilities"]
    end
    
    subgraph "Execution Flow"
        Loader --> Training["Training Pipeline\n(train)"]
        ModelBuilder --> Training
        Optimizer --> Training
        DeviceUtils --> Training
        Logger <--> Training
        Training --> ResultsAggregation["Results Aggregation\n(agg_runs)"]
    end
    
    subgraph "Model Components"
        ModelBuilder --> GNNLayers["GNN Layers\n(GeneralLayer, GCNConv, etc.)"]
        ModelBuilder --> GNNModels["GNN Models\n(GNN)"]
        ModelBuilder --> Pooling["Pooling\n(GlobalPooling)"]
        ModelBuilder --> Heads["GNN Heads\n(GNNNodeHead, GNNEdgeHead, etc.)"]
        ModelBuilder --> FeatureEncoding["Feature Encoding"]
    end
    
    subgraph "Experiment Management"
        Scripts["Shell Scripts\n(run_batch.sh, parallel.sh)"] --> Config
        Scripts --> BatchExecution["Batch Execution\n(configs_gen.py)"]
        BatchExecution --> Config
    end
```

Sources: [README.md:8-13](), [README.md:195-225]()

## Key Features

### 1. Modularized GNN Pipeline

GraphGym implements a highly modular pipeline covering all aspects of GNN experimentation:

| Component | Description | Example Implementations |
|-----------|-------------|------------------------|
| Data | Loading and processing graph datasets | PyG datasets, OGB, custom loaders |
| Model | Building blocks for GNN implementation | GNN layers, stages, heads, pooling methods |
| Tasks | Different graph machine learning tasks | Node/edge/graph-level prediction |
| Evaluation | Performance metrics and visualization | Accuracy, ROC AUC, automated result analysis |

Sources: [README.md:8-13]()

### 2. Reproducible Experiment Configuration

Each experiment is fully described by a configuration file:

- YAML format specifies all experiment parameters
- Unspecified parameters use defaults from `graphgym/config.py`
- Configuration objects accessible throughout the system
- Grid search files enable systematic parameter exploration

```mermaid
flowchart LR
    subgraph "Configuration System"
        config["Config Files (.yaml)"]
        grid["Grid Files (.txt)"]
        configs_gen["configs_gen.py"]
        
        grid --> configs_gen
        config --> configs_gen
        configs_gen --> experiment_configs["Generated Config Files"]
    end
    
    subgraph "Execution Pipeline"
        parallel["parallel.sh"]
        main["main.py/main_pyg.py"]
        
        experiment_configs --> parallel
        parallel --> main
        main --> train["train()"]
        train --> results["Results"]
    end
```

Sources: [README.md:15-16](), [README.md:200-225]()

### 3. Scalable Experiment Management

GraphGym includes tools for managing large batches of experiments:

- Parallel execution with controlled concurrency using `parallel.sh`
- Automatic aggregation of results across random seeds
- Summary statistics and comparative visualizations
- Integration with external analysis tools

Sources: [README.md:18-20](), [README.md:257-276]()

### 4. Component Registration System

The registration system enables users to easily extend GraphGym with custom components:

```mermaid
graph TD
    subgraph "Registration System"
        layer_dict["layer_dict"]
        network_dict["network_dict"]
        loss_dict["loss_dict"]
        stage_dict["stage_dict"]
        train_dict["train_dict"]
        optimizer_dict["optimizer_dict"]
        
        register_layer["register_layer()"]
        register_network["register_network()"]
        register_loss["register_loss()"]
        register_stage["register_stage()"]
        register_train["register_train()"]
        register_optimizer["register_optimizer()"]
        
        register_layer --> layer_dict
        register_network --> network_dict
        register_loss --> loss_dict
        register_stage --> stage_dict
        register_train --> train_dict
        register_optimizer --> optimizer_dict
    end
    
    subgraph "User Extensions"
        contrib["graphgym/contrib/"]
        contrib --> custom_layer["Custom Layer"]
        contrib --> custom_network["Custom Network"]
        contrib --> custom_loss["Custom Loss"]
        contrib --> custom_stage["Custom Stage"]
        contrib --> custom_train["Custom Training"]
        contrib --> custom_optimizer["Custom Optimizer"]
        
        custom_layer --> register_layer
        custom_network --> register_network
        custom_loss --> register_loss
        custom_stage --> register_stage
        custom_train --> register_train
        custom_optimizer --> register_optimizer
    end
    
    subgraph "Framework Usage"
        layer_dict --> create_model["create_model()"]
        network_dict --> create_model
        loss_dict --> compute_loss["compute_loss()"]
        stage_dict --> create_model
        train_dict --> train_module["train()"]
        optimizer_dict --> create_optimizer["create_optimizer()"]
    end
```

Customizable components include:

| Component Type | Purpose | Directory |
|----------------|---------|-----------|
| Activation | Custom activation functions | `graphgym/contrib/act/` |
| Configuration | Additional configuration fields | `graphgym/contrib/config/` |
| Feature augmentation | Methods for feature enhancement | `graphgym/contrib/feature_augment/` |
| Feature encoder | Feature transformation methods | `graphgym/contrib/feature_encoder/` |
| GNN head | Task-specific prediction components | `graphgym/contrib/head/` |
| GNN layer | Graph convolution implementations | `graphgym/contrib/layer/` |
| Data loader | Custom dataset loading | `graphgym/contrib/loader/` |
| Loss function | Task-specific loss functions | `graphgym/contrib/loss/` |
| GNN network | Overall network architectures | `graphgym/contrib/network/` |
| Optimizer | Custom optimization algorithms | `graphgym/contrib/optimizer/` |
| Pooling | Global graph pooling methods | `graphgym/contrib/pooling/` |
| GNN stage | Layer organization structures | `graphgym/contrib/stage/` |
| Training | Custom training procedures | `graphgym/contrib/train/` |
| Transformation | Data transformation methods | `graphgym/contrib/transform/` |

Sources: [README.md:22-25](), [README.md:292-315]()

## GNN Model Architecture

GraphGym uses a modular approach to construct GNN models. The typical architecture follows this pattern:

```mermaid
classDiagram
    class GNN {
        +preprocess
        +layers_pre_mp
        +mp
        +post_mp
        +forward(batch)
    }
    
    class GNNStackStage {
        +layers
        +forward(batch)
    }
    
    class GNNSkipStage {
        +blocks
        +forward(batch)
    }
    
    class GNNLayer {
        +dim_in
        +dim_out
        +has_act
        +has_norm
        +forward(batch)
    }
    
    class GeneralLayer {
        +layer
        +post_layer
        +forward(batch)
    }
    
    class MessagePassing {
        +propagate()
        +message()
        +update()
    }
    
    GNN *-- GNNStackStage : contains
    GNN *-- GNNSkipStage : contains
    GNNStackStage *-- GNNLayer : contains
    GNNSkipStage *-- GNNLayer : contains
    GNNLayer <|-- GeneralLayer
    MessagePassing <|-- GeneralLayer
```

The architecture consists of:

1. **Preprocessing**: Initial feature transformation
2. **Pre-Message Passing**: Feature encoding before message passing
3. **Message Passing**: Core GNN convolution operations
4. **Post-Message Passing**: Final transformations and prediction heads

For more details on the GNN architecture, see [GNN Architecture](#3).

Sources: [README.md:54-56]()

## Integration with Graph Libraries

GraphGym supports multiple backend libraries:

1. **DeepSNAP** (default): A flexible graph library built on NetworkX
2. **PyTorch Geometric** (PyG): Efficient GNN operations with a native PyG backend

The PyG backend can be used by running:
```bash
bash run_single_pyg.sh  # for single experiment
bash run_batch_pyg.sh   # for batch experiments
```

GraphGym also integrates with:
- **Open Graph Benchmark** (OGB): For standardized GNN benchmarking
- **TensorboardX**: For experiment monitoring and visualization
- **Analysis tools**: For result aggregation and visualization

Sources: [README.md:29-34](), [README.md:192-193](), [setup.py:17-25]()

## Notable Use Cases

GraphGym has been used in several significant research projects:

1. **Design Space for Graph Neural Networks** (NeurIPS 2020): Systematically evaluated over 10 million GNN design choices
2. **Identity-aware Graph Neural Networks** (AAAI 2021): Extended GNNs to capture structural identities
3. **Relational Multi-Task Learning** (ICLR 2022): Modeling relations between data and tasks
4. **ROLAND** (KDD 2022): Graph learning framework for dynamic graphs

Sources: [README.md:36-41](), [README.md:324-384]()

## Summary

GraphGym provides a comprehensive platform for GNN research and development with a focus on reproducibility, modularity, and scalability. Its design makes it suitable for users ranging from beginners to advanced researchers, and its extensible architecture enables continuous innovation in GNN design.

For detailed information on specific components and how to use them, please refer to the corresponding sections in this wiki.

Sources: [README.md:44-88]()

---

