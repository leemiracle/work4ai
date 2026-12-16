<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/CogDL · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cogdl/__init__.py](cogdl/__init__.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)

</details>



This document provides an overview of CogDL, a comprehensive graph deep learning toolkit designed for researchers and developers working with graph-structured data. CogDL enables efficient training and comparison of models for node classification, graph classification, link prediction, and other graph-based machine learning tasks.

For detailed installation instructions, see [Installation and Setup](#1.1). For a hands-on introduction, see [Quick Start](#1.2). For in-depth coverage of specific components, see [Core Concepts](#2), [Datasets](#3), [Models](#4), and [Training and Tasks](#5).

## Purpose and Key Features

CogDL serves as a unified framework for graph deep learning research and applications, built on PyTorch. The toolkit addresses three primary objectives:

- **Efficiency**: Utilizes optimized operators including custom CUDA kernels for sparse matrix operations to accelerate GNN training and reduce GPU memory usage
- **Ease of Use**: Provides simple APIs for running experiments with automatic hyperparameter search capabilities
- **Extensibility**: Offers a modular architecture that allows easy integration of custom datasets, models, and training procedures

Sources: [README.md:14-20](), [docs/source/index.rst:8-14]()

## High-Level Architecture

CogDL follows a layered architecture that separates concerns between user interfaces, orchestration logic, data management, model implementations, and performance optimizations.

### System Architecture Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        EXP["experiment()"]
        PIPE["pipeline()"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Core Orchestration"
        TRAIN["train() Function"]
        BUILDER["Factory System"]
        TRAINER["Trainer Classes"]
    end
    
    subgraph "Data Management"
        DATASETS["Dataset Implementations"]
        GRAPH["Graph Data Structure"]
        WRAPPERS["Data/Model Wrappers"]
    end
    
    subgraph "Model Layer"
        GNN["Graph Neural Networks"]
        EMB["Embedding Models"]
        SSL["Self-Supervised Models"]
    end
    
    subgraph "Optimization Layer"
        SPMM["Optimized SPMM Operations"]
        LAYERS["Optimized Layers"]
        OPS["Graph Operations"]
    end
    
    EXP --> TRAIN
    PIPE --> BUILDER
    CLI --> TRAIN
    TRAIN --> BUILDER
    TRAIN --> TRAINER
    BUILDER --> DATASETS
    BUILDER --> GNN
    DATASETS --> GRAPH
    GRAPH --> GNN
    GNN --> LAYERS
    LAYERS --> SPMM
```

The architecture enables flexible experimentation through multiple entry points while maintaining consistent data flow and optimization across all components.

Sources: README.md, cogdl/__init__.py:3-4

## Primary Usage Patterns

CogDL supports three main usage patterns, each targeting different user needs and complexity levels.

### API Usage Pattern

```mermaid
graph LR
    subgraph "Simple API Usage"
        USER["User Code"]
        EXP_CALL["experiment(dataset, model)"]
        RESULTS["Results"]
    end
    
    subgraph "Advanced API Usage"
        SEARCH["search_space() Function"]
        AUTOML["AutoML Features"]
        MULTI["Multi-seed Experiments"]
    end
    
    USER --> EXP_CALL
    EXP_CALL --> RESULTS
    USER --> SEARCH
    SEARCH --> AUTOML
    AUTOML --> MULTI
    MULTI --> RESULTS
```

The `experiment` function serves as the primary entry point, supporting both basic usage and advanced features like hyperparameter optimization and multi-configuration experiments.

Sources: [README.md:94-114](), [cogdl/__init__.py:3]()

### Command Line Usage Pattern

For users preferring command-line interfaces, CogDL provides a script-based approach:

```bash
python scripts/train.py --dataset cora --model gcn gat --seed 0 1 2 3 4
```

This pattern supports batch experiments across multiple datasets, models, and random seeds with parallel GPU execution.

Sources: [README.md:117-130]()

## Core Component System

CogDL's modular design centers around several key component types that work together to provide comprehensive graph learning capabilities.

### Component Interaction Flow

```mermaid
graph TD
    subgraph "Configuration Phase"
        ARGS["Argument Processing"]
        CONFIG["Configuration Merging"]
    end
    
    subgraph "Component Factory"
        BUILD_DS["build_dataset()"]
        BUILD_MD["build_model()"]
        REGISTRY["Component Registry"]
    end
    
    subgraph "Execution Framework"
        WRAPPER["Wrapper System"]
        TRAINING["Training Loop"]
        EVALUATION["Evaluation"]
    end
    
    ARGS --> CONFIG
    CONFIG --> BUILD_DS
    CONFIG --> BUILD_MD
    BUILD_DS --> REGISTRY
    BUILD_MD --> REGISTRY
    REGISTRY --> WRAPPER
    WRAPPER --> TRAINING
    TRAINING --> EVALUATION
```

The system uses a factory pattern with string-based component registration, enabling dynamic loading of datasets and models without requiring code changes to the core framework.

Sources: README.md, system architecture diagrams provided

## Dataset and Model Ecosystem

CogDL provides extensive built-in support for common graph learning scenarios while maintaining extensibility for custom use cases.

### Supported Categories

| Category | Examples | Use Cases |
|----------|----------|-----------|
| **Classic Graph Embeddings** | DeepWalk, Node2vec, LINE | Node similarity, graph analysis |
| **Graph Neural Networks** | GCN, GAT, GraphSAGE | Node/graph classification |
| **Self-Supervised Learning** | DGI, GRACE, GraphMAE | Representation learning |
| **Heterogeneous Graphs** | GTN, HAN, Metapath2vec | Multi-type node/edge graphs |
| **Graph Classification** | DiffPool, GIN, InfoGraph | Graph-level predictions |
| **Link Prediction** | CompGCN, RGCN | Knowledge graphs, recommendations |

The framework supports automatic dataset downloading, preprocessing, and caching, with standardized interfaces across all dataset types.

Sources: [README.md:122-124](), system diagrams

## Performance Optimization Features

CogDL includes several performance optimization mechanisms designed to handle large-scale graph data efficiently.

### Optimization Components

```mermaid
graph LR
    subgraph "Memory Optimization"
        SPMM_OPT["Custom SPMM Kernels"]
        EDGE_SOFT["Edge Softmax"]
        SCATTER["Scatter Operations"]
    end
    
    subgraph "Training Acceleration"
        FP16["Mixed Precision Training"]
        BATCH["Efficient Batching"]
        SAMPLE["Graph Sampling"]
    end
    
    subgraph "Third-Party Integration"
        FASTMOE["FastMoE Integration"]
        ACTNN["ActNN Support"]
        JITTOR["Jittor Backend"]
    end
    
    SPMM_OPT --> FP16
    BATCH --> SAMPLE
    FASTMOE --> ACTNN
```

These optimizations are automatically applied when available, requiring no changes to user code while providing significant speedups for GNN training.

Sources: [README.md:18](), [README.md:160-162](), [README.md:28]()

## Extension Points

CogDL's architecture provides clear extension points for researchers and developers to integrate custom components.

### Extensibility Framework

The framework supports custom implementations through:

- **Custom Datasets**: Inherit from base dataset classes and implement required methods
- **Custom Models**: Extend `BaseModel` with task-specific forward passes
- **Custom Training**: Implement custom `DataWrapper` and `ModelWrapper` classes
- **Custom Pipelines**: Create task-specific workflows using the `pipeline` API

Each extension point maintains compatibility with the existing experiment framework and optimization features.

Sources: README.md, architectural patterns from provided diagrams

---

