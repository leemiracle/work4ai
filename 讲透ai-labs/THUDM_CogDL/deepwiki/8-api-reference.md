<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/CogDL · page 8 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cogdl/__init__.py](cogdl/__init__.py)
- [cogdl/data/dataset.py](cogdl/data/dataset.py)
- [cogdl/datasets/__init__.py](cogdl/datasets/__init__.py)
- [cogdl/experiments.py](cogdl/experiments.py)
- [cogdl/models/__init__.py](cogdl/models/__init__.py)
- [cogdl/options.py](cogdl/options.py)
- [cogdl/trainer/trainer.py](cogdl/trainer/trainer.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)

</details>



This document provides comprehensive documentation for all public interfaces and functions available in CogDL. It covers the primary entry points for experiments, dataset and model construction APIs, and core utilities that developers use to build graph deep learning applications.

For information about implementing custom datasets, see [Custom Datasets](#3.2). For details about creating custom models, see [Custom Models](#4.7). For training paradigms and task configuration, see [Training and Tasks](#5).

## API Architecture Overview

The following diagram illustrates the main API layers and their relationships in CogDL:

```mermaid
graph TB
    subgraph "Public_APIs" ["Public API Layer"]
        EXP["experiment()"]
        PIPE["pipeline()"]
        TRAIN["train()"]
    end
    
    subgraph "Factory_APIs" ["Factory API Layer"]
        BUILD_DS["build_dataset()"]
        BUILD_MODEL["build_model()"]
        GET_ARGS["get_default_args()"]
        FETCH_MW["fetch_model_wrapper()"]
        FETCH_DW["fetch_data_wrapper()"]
    end
    
    subgraph "Core_Classes" ["Core Class APIs"]
        DATASET["Dataset"]
        GRAPH["Graph"]
        BASE_MODEL["BaseModel"]
        TRAINER["Trainer"]
        MODEL_WRAPPER["ModelWrapper"]
        DATA_WRAPPER["DataWrapper"]
    end
    
    subgraph "Registry_APIs" ["Registry APIs"]
        SUPP_DS["SUPPORTED_DATASETS"]
        SUPP_MODELS["SUPPORTED_MODELS"]
        SUPP_MW["SUPPORTED_MW"]
        SUPP_DW["SUPPORTED_DW"]
    end
    
    EXP --> TRAIN
    EXP --> GET_ARGS
    PIPE --> BUILD_DS
    PIPE --> BUILD_MODEL
    
    TRAIN --> BUILD_DS
    TRAIN --> BUILD_MODEL
    TRAIN --> FETCH_MW
    TRAIN --> FETCH_DW
    TRAIN --> TRAINER
    
    BUILD_DS --> SUPP_DS
    BUILD_MODEL --> SUPP_MODELS
    FETCH_MW --> SUPP_MW
    FETCH_DW --> SUPP_DW
    
    BUILD_DS --> DATASET
    BUILD_MODEL --> BASE_MODEL
    FETCH_MW --> MODEL_WRAPPER
    FETCH_DW --> DATA_WRAPPER
    
    DATASET --> GRAPH
    TRAINER --> MODEL_WRAPPER
    TRAINER --> DATA_WRAPPER
```

**Sources:** [cogdl/__init__.py:1-5](), [cogdl/experiments.py:92-231](), [cogdl/datasets/__init__.py:41-94](), [cogdl/models/__init__.py:33-44]()

## Core APIs

### experiment()

The `experiment()` function is the primary entry point for running experiments in CogDL. It provides a high-level interface for training and evaluating models on datasets with automatic hyperparameter handling.

**Function Signature:**
```python
def experiment(dataset, model=None, **kwargs)
```

**Parameters:**
- `dataset`: Dataset name(s) or Dataset object(s) to use
- `model`: Model name(s) or model object(s) to train (defaults to "autognn")
- `**kwargs`: Additional arguments passed to the training configuration

**Basic Usage Examples:**
```python
from cogdl import experiment

# Basic experiment
experiment(dataset="cora", model="gcn")

# Multiple models and seeds
experiment(dataset="cora", model=["gcn", "gat"], seed=[1, 2])

# Custom hyperparameters
experiment(dataset="cora", model="gcn", hidden_size=32, epochs=200)
```

**AutoML Usage:**
```python
def search_space(trial):
    return {
        "lr": trial.suggest_categorical("lr", [1e-3, 5e-3, 1e-2]),
        "hidden_size": trial.suggest_categorical("hidden_size", [32, 64, 128]),
        "dropout": trial.suggest_uniform("dropout", 0.5, 0.8),
    }

experiment(dataset="cora", model="gcn", search_space=search_space)
```

**Sources:** [cogdl/experiments.py:335-371](), [cogdl/__init__.py:3]()

### train()

The `train()` function provides direct access to the training loop with full control over configuration parameters.

**Function Signature:**
```python
def train(args)
```

**Parameters:**
- `args`: Configuration object containing all training parameters

**Key Configuration Fields:**
- `dataset`: Dataset specification
- `model`: Model specification  
- `mw`: Model wrapper type
- `dw`: Data wrapper type
- `epochs`: Number of training epochs
- `lr`: Learning rate
- `seed`: Random seed

**Sources:** [cogdl/experiments.py:92-231]()

### get_default_args()

Creates default configuration arguments for experiments with automatic wrapper selection.

**Function Signature:**
```python
def get_default_args(dataset, model, **kwargs)
```

**Parameters:**
- `dataset`: Dataset name(s)
- `model`: Model name(s)
- `**kwargs`: Additional configuration overrides

**Returns:**
- Configured arguments object with default settings

**Sources:** [cogdl/options.py:121-139]()

## Factory System APIs

The following diagram shows how CogDL's factory system dynamically loads components:

```mermaid
graph LR
    subgraph "String_Identifiers" ["String Identifiers"]
        DS_NAME["dataset='cora'"]
        MODEL_NAME["model='gcn'"]
        MW_NAME["mw='node_classification_mw'"]
        DW_NAME["dw='node_classification_dw'"]
    end
    
    subgraph "Registry_Lookups" ["Registry Lookups"]
        DS_REG["SUPPORTED_DATASETS['cora']"]
        MODEL_REG["SUPPORTED_MODELS['gcn']"]
        MW_REG["SUPPORTED_MW"]
        DW_REG["SUPPORTED_DW"]
    end
    
    subgraph "Module_Paths" ["Module Paths"]
        DS_PATH["cogdl.datasets.planetoid_data.CoraDataset"]
        MODEL_PATH["cogdl.models.nn.gcn.GCN"]
        MW_PATH["cogdl.wrappers.model_wrapper.classification"]
        DW_PATH["cogdl.wrappers.data_wrapper.node_classification"]
    end
    
    subgraph "Factory_Functions" ["Factory Functions"]
        BUILD_DS_FUNC["build_dataset_from_name()"]
        BUILD_MODEL_FUNC["build_model()"]
        FETCH_MW_FUNC["fetch_model_wrapper()"]
        FETCH_DW_FUNC["fetch_data_wrapper()"]
    end
    
    subgraph "Instantiated_Objects" ["Instantiated Objects"]
        DS_OBJ["CoraDataset()"]
        MODEL_OBJ["GCN()"]
        MW_OBJ["NodeClassificationModelWrapper()"]
        DW_OBJ["NodeClassificationDataWrapper()"]
    end
    
    DS_NAME --> DS_REG
    MODEL_NAME --> MODEL_REG
    MW_NAME --> MW_REG
    DW_NAME --> DW_REG
    
    DS_REG --> DS_PATH
    MODEL_REG --> MODEL_PATH
    MW_REG --> MW_PATH
    DW_REG --> DW_PATH
    
    DS_PATH --> BUILD_DS_FUNC
    MODEL_PATH --> BUILD_MODEL_FUNC
    MW_PATH --> FETCH_MW_FUNC
    DW_PATH --> FETCH_DW_FUNC
    
    BUILD_DS_FUNC --> DS_OBJ
    BUILD_MODEL_FUNC --> MODEL_OBJ
    FETCH_MW_FUNC --> MW_OBJ
    FETCH_DW_FUNC --> DW_OBJ
```

**Sources:** [cogdl/datasets/__init__.py:41-61](), [cogdl/models/__init__.py:33-44](), [cogdl/wrappers/__init__.py]()

### Dataset Factory APIs

#### build_dataset()

Main dataset factory function that handles configuration and instantiation.

**Function Signature:**
```python
def build_dataset(args)
```

**Parameters:**
- `args`: Configuration object with dataset specification

**Key Configuration Fields:**
- `dataset`: Dataset name or path
- `split`: Data split index
- `pretrain`: Whether to use pretraining datasets

**Sources:** [cogdl/datasets/__init__.py:80-94]()

#### build_dataset_from_name()

Creates dataset instances from string identifiers using the registry system.

**Function Signature:**
```python
def build_dataset_from_name(dataset, split=0)
```

**Parameters:**
- `dataset`: Dataset name string
- `split`: Split index for datasets with multiple splits

**Supported Datasets Registry:**
The complete registry of supported datasets is maintained in `SUPPORTED_DATASETS`:

| Category | Examples |
|----------|----------|
| Citation Networks | `cora`, `citeseer`, `pubmed` |
| OGB Datasets | `ogbn-arxiv`, `ogbn-products`, `ogbg-molhiv` |
| Social Networks | `blogcatalog`, `flickr`, `youtube` |
| Heterogeneous | `gtn-acm`, `han-dblp`, `amazon` |
| Knowledge Graphs | `fb15k`, `wn18`, `fb15k237` |

**Sources:** [cogdl/datasets/__init__.py:41-61](), [cogdl/datasets/__init__.py:118-223]()

#### build_dataset_from_path()

Creates dataset instances from file paths for custom data.

**Function Signature:**
```python
def build_dataset_from_path(data_path, dataset=None)
```

**Parameters:**
- `data_path`: Path to dataset files
- `dataset`: Optional dataset type specification

**Sources:** [cogdl/datasets/__init__.py:96-116]()

### Model Factory APIs

#### build_model()

Main model factory function for creating model instances from configuration.

**Function Signature:**
```python
def build_model(args)
```

**Parameters:**
- `args`: Configuration object with model specification and parameters

**Supported Models Registry:**
The `SUPPORTED_MODELS` dictionary maps model names to implementation classes:

| Category | Examples |
|----------|----------|
| Graph Neural Networks | `gcn`, `gat`, `graphsage`, `gin` |
| Graph Embeddings | `deepwalk`, `node2vec`, `netmf` |
| Knowledge Graph | `transe`, `complex`, `rotate` |
| Self-Supervised | `dgi`, `grace`, `mvgrl` |
| Graph Classification | `diffpool`, `infograph`, `sortpool` |

**Sources:** [cogdl/models/__init__.py:33-44](), [cogdl/models/__init__.py:46-121]()

## Data APIs

### Dataset Base Class

The `Dataset` class provides the foundation for all dataset implementations in CogDL.

**Key Properties:**
- `num_features`: Number of node features
- `num_classes`: Number of target classes
- `num_nodes`: Number of nodes in the graph
- `data`: The underlying Graph object

**Key Methods:**
- `get_evaluator()`: Returns appropriate evaluator for the dataset
- `get_loss_fn()`: Returns appropriate loss function
- `download()`: Downloads raw dataset files
- `process()`: Processes raw files into CogDL format

**Sources:** [cogdl/data/dataset.py:24-173]()

### Graph Object

The `Graph` class is CogDL's core data structure for representing graph data.

**Core Attributes:**
- `x`: Node feature matrix
- `edge_index`: Edge connectivity in COO format
- `y`: Node or graph labels
- `edge_attr`: Edge features (optional)
- `train_mask`, `val_mask`, `test_mask`: Boolean masks for data splits

**Key Methods:**
- `to(device)`: Moves graph to specified device
- `num_nodes`: Returns number of nodes
- `num_edges`: Returns number of edges
- `degrees()`: Computes node degrees

**Sources:** [cogdl/data/graph.py](), [cogdl/trainer/trainer.py:32-45]()

### MultiGraphDataset

Extension of `Dataset` for handling collections of graphs (graph classification tasks).

**Key Properties:**
- `data`: List of Graph objects
- `slices`: Indexing information for batched graphs
- `max_graph_size`: Size of largest graph in collection

**Key Methods:**
- `get(idx)`: Retrieves specific graph by index
- `len()`: Returns number of graphs in dataset

**Sources:** [cogdl/data/dataset.py:175-273]()

## Model APIs

### BaseModel Interface

All CogDL models inherit from `BaseModel`, which provides the standard interface for model implementations.

**Key Class Methods:**
- `build_model_from_args(args)`: Factory method for model instantiation
- `add_args(parser)`: Adds model-specific arguments to parser

**Key Instance Methods:**
- `forward(graph)`: Forward pass computation
- `predict(graph)`: Prediction interface
- `loss(output, target)`: Loss computation

**Model Categories:**
- **GNN Models**: Inherit from `BaseModel` and implement graph neural networks
- **Embedding Models**: Generate node or graph embeddings
- **Knowledge Graph Models**: Handle relational data and link prediction

**Sources:** [cogdl/models/base_model.py](), [cogdl/models/__init__.py:3]()

### Model Construction Pattern

The following diagram shows the standard model construction flow:

```mermaid
graph TD
    subgraph "Model_Config" ["Model Configuration"]
        ARGS["args.model = 'gcn'"]
        PARAMS["args.hidden_size = 64"]
        FEATURES["args.num_features = 1433"]
        CLASSES["args.num_classes = 7"]
    end
    
    subgraph "Factory_Process" ["Factory Process"]
        LOOKUP["SUPPORTED_MODELS['gcn']"]
        IMPORT["importlib.import_module()"]
        GETATTR["getattr(module, 'GCN')"]
        BUILD["GCN.build_model_from_args()"]
    end
    
    subgraph "Model_Instance" ["Model Instance"]
        GCN_OBJ["GCN(in_features=1433, hidden_size=64, out_features=7)"]
        LAYERS["[GCNLayer(), GCNLayer()]"]
        PARAMS_OBJ["torch.nn.Parameter objects"]
    end
    
    ARGS --> LOOKUP
    PARAMS --> BUILD
    FEATURES --> BUILD
    CLASSES --> BUILD
    
    LOOKUP --> IMPORT
    IMPORT --> GETATTR
    GETATTR --> BUILD
    
    BUILD --> GCN_OBJ
    GCN_OBJ --> LAYERS
    GCN_OBJ --> PARAMS_OBJ
```

**Sources:** [cogdl/models/__init__.py:33-44](), [cogdl/models/base_model.py]()

## Wrapper APIs

### ModelWrapper System

Model wrappers define training, validation, and testing procedures for different types of models.

**Common Model Wrappers:**
- `NodeClassificationModelWrapper`: For node classification tasks
- `GraphClassificationModelWrapper`: For graph-level classification
- `EmbeddingModelWrapper`: For embedding generation models
- `LinkPredictionModelWrapper`: For link prediction tasks

**Key Methods:**
- `setup_optimizer()`: Configures optimizer and scheduler
- `on_train_step(batch)`: Defines training step logic
- `on_val_step(batch)`: Defines validation step logic
- `on_test_step(batch)`: Defines testing step logic

**Sources:** [cogdl/wrappers/model_wrapper/](), [cogdl/experiments.py:126-127]()

### DataWrapper System

Data wrappers handle data preparation and batching for different training scenarios.

**Common Data Wrappers:**
- `NodeClassificationDataWrapper`: For node-level tasks
- `GraphClassificationDataWrapper`: For graph-level tasks
- `LinkPredictionDataWrapper`: For edge prediction tasks

**Key Methods:**
- `train()`: Sets wrapper to training mode
- `eval()`: Sets wrapper to evaluation mode
- `on_train_wrapper()`: Returns training data loader
- `on_val_wrapper()`: Returns validation data loader
- `on_test_wrapper()`: Returns test data loader

**Sources:** [cogdl/wrappers/data_wrapper/](), [cogdl/experiments.py:127-147]()

## Trainer API

The `Trainer` class orchestrates the complete training and evaluation process.

### Trainer Configuration

**Core Parameters:**
- `epochs`: Maximum training epochs
- `patience`: Early stopping patience
- `devices`: GPU device specifications
- `distributed_training`: Enable distributed training
- `fp16`: Enable mixed precision training

**Logging and Checkpointing:**
- `checkpoint_path`: Model checkpoint save path
- `logger`: Logging backend (wandb, tensorboard)
- `save_emb_path`: Embedding save path

**Performance Options:**
- `cpu_inference`: Run evaluation on CPU
- `actnn`: Enable activation compression
- `clip_grad_norm`: Gradient clipping threshold

**Sources:** [cogdl/trainer/trainer.py:56-155]()

### Training Workflow

```mermaid
graph TD
    subgraph "Initialization" ["Initialization Phase"]
        INIT_MODEL["model_w.to(device)"]
        INIT_DATA["dataset_w.prepare_data()"]
        INIT_OPT["build_optimizer()"]
        INIT_SCHED["setup_lr_scheduler()"]
    end
    
    subgraph "Training_Loop" ["Training Loop"]
        EPOCH_START["epoch += 1"]
        TRAIN_STEP["train_step()"]
        VAL_STEP ["validate()"]
        EARLY_STOP["check_early_stopping()"]
        SAVE_BEST["save_model()"]
    end
    
    subgraph "Evaluation" ["Final Evaluation"]
        LOAD_BEST["load_best_model()"]
        TEST_STEP["test()"]
        COLLECT_RESULTS["collect_results()"]
    end
    
    INIT_MODEL --> INIT_DATA
    INIT_DATA --> INIT_OPT
    INIT_OPT --> INIT_SCHED
    INIT_SCHED --> EPOCH_START
    
    EPOCH_START --> TRAIN_STEP
    TRAIN_STEP --> VAL_STEP
    VAL_STEP --> EARLY_STOP
    EARLY_STOP --> SAVE_BEST
    SAVE_BEST --> EPOCH_START
    
    EARLY_STOP --> LOAD_BEST
    LOAD_BEST --> TEST_STEP
    TEST_STEP --> COLLECT_RESULTS
```

**Sources:** [cogdl/trainer/trainer.py:305-435]()

## Utility APIs

### Configuration and Arguments

**get_default_args()**: Creates default configuration with automatic wrapper selection
**parse_args_and_arch()**: Parses command-line arguments with model/dataset-specific options
**build_args_from_dict()**: Constructs argument objects from dictionaries

**Sources:** [cogdl/options.py:121-186](), [cogdl/utils.py]()

### Registry System

**SUPPORTED_DATASETS**: Maps dataset names to implementation classes
**SUPPORTED_MODELS**: Maps model names to implementation classes  
**SUPPORTED_MW**: Maps wrapper names to model wrapper classes
**SUPPORTED_DW**: Maps wrapper names to data wrapper classes

**Sources:** [cogdl/datasets/__init__.py:118-223](), [cogdl/models/__init__.py:46-121](), [cogdl/wrappers/__init__.py]()

### Evaluation and Metrics

**Evaluators**: Classes for computing task-specific metrics (Accuracy, F1Score, etc.)
**Loss Functions**: Standard loss functions (CrossEntropyLoss, MSELoss, etc.)

**Sources:** [cogdl/utils/evaluator.py](), [cogdl/data/dataset.py:130-134]()

---

