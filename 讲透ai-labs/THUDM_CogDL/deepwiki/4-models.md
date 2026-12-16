<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/CogDL · page 4 Models · fetched 2026-11-19 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cogdl/__init__.py](cogdl/__init__.py)
- [cogdl/models/base_model.py](cogdl/models/base_model.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)

</details>



This document covers CogDL's comprehensive model ecosystem, including the base model architecture, model categories, registration system, and factory patterns. For information about training models, see [Training and Tasks](#5). For custom model implementation, see [Custom Models](#4.7).

CogDL provides a wide range of graph deep learning models organized into distinct categories, each serving different graph learning tasks. The model system is built around a common `BaseModel` interface with a dynamic registration and factory system for easy extensibility.

## Model Architecture Overview

The following diagram illustrates the overall model architecture and how different components interact:

**Model System Architecture**

```mermaid
graph TD
    subgraph "User Interface"
        EXPERIMENT["experiment()"]
        PIPELINE["pipeline()"]
        CLI["scripts/train.py"]
    end
    
    subgraph "Model Factory System"
        BUILD_MODEL["build_model()"]
        SUPPORTED_MODELS["SUPPORTED_MODELS Registry"]
        MODEL_WRAPPER["ModelWrapper Classes"]
    end
    
    subgraph "Base Architecture"
        BASE_MODEL["BaseModel"]
        BUILD_FROM_ARGS["build_model_from_args()"]
        ADD_ARGS["add_args()"]
    end
    
    subgraph "Model Categories"
        NN_MODELS["cogdl/models/nn/"]
        EMB_MODELS["cogdl/models/emb/"]
        
        GCN["GCN"]
        GAT["GAT"]
        GRAPHSAGE["GraphSAGE"]
        DEEPWALK["DeepWalk"]
        NODE2VEC["Node2vec"]
        DGI["DGI"]
    end
    
    EXPERIMENT --> BUILD_MODEL
    PIPELINE --> BUILD_MODEL
    CLI --> BUILD_MODEL
    
    BUILD_MODEL --> SUPPORTED_MODELS
    SUPPORTED_MODELS --> BASE_MODEL
    
    BASE_MODEL --> BUILD_FROM_ARGS
    BASE_MODEL --> ADD_ARGS
    BASE_MODEL --> MODEL_WRAPPER
    
    NN_MODELS --> GCN
    NN_MODELS --> GAT
    NN_MODELS --> GRAPHSAGE
    NN_MODELS --> DGI
    
    EMB_MODELS --> DEEPWALK
    EMB_MODELS --> NODE2VEC
    
    GCN --> BASE_MODEL
    GAT --> BASE_MODEL
    GRAPHSAGE --> BASE_MODEL
    DGI --> BASE_MODEL
    DEEPWALK --> BASE_MODEL
    NODE2VEC --> BASE_MODEL
```

Sources: [cogdl/models/base_model.py:5-37](), [README.md:14-25](), [README.md:94-115]()

## Model Categories

CogDL organizes models into several distinct categories based on their learning paradigms and target tasks:

**Model Category Hierarchy**

```mermaid
graph TD
    subgraph "Supervised Learning"
        GNN_SUP["Graph Neural Networks"]
        NODE_CLASS["Node Classification"]
        GRAPH_CLASS["Graph Classification"]
        LINK_PRED["Link Prediction"]
        
        GCN_MODEL["GCN"]
        GAT_MODEL["GAT"]
        SAGE_MODEL["GraphSAGE"]
        GIN_MODEL["GIN"]
        DIFFPOOL["DiffPool"]
        COMPGCN["CompGCN"]
    end
    
    subgraph "Unsupervised Learning"
        CLASSIC["Classical Methods"]
        SSL["Self-Supervised Learning"]
        
        DEEPWALK_MODEL["DeepWalk"]
        NODE2VEC_MODEL["Node2vec"]
        LINE_MODEL["LINE"]
        DGI_MODEL["DGI"]
        GRACE_MODEL["GRACE"]
        GRAPHMAE["GraphMAE"]
    end
    
    subgraph "Specialized Tasks"
        HETERO["Heterogeneous Graphs"]
        KG["Knowledge Graphs"]
        
        GTN_MODEL["GTN"]
        HAN_MODEL["HAN"]
        METAPATH2VEC["Metapath2vec"]
        TRANSE["TransE"]
        ROTATE["RotatE"]
    end
    
    GNN_SUP --> GCN_MODEL
    GNN_SUP --> GAT_MODEL
    GNN_SUP --> SAGE_MODEL
    
    NODE_CLASS --> GCN_MODEL
    NODE_CLASS --> GAT_MODEL
    
    GRAPH_CLASS --> GIN_MODEL
    GRAPH_CLASS --> DIFFPOOL
    
    LINK_PRED --> COMPGCN
    
    CLASSIC --> DEEPWALK_MODEL
    CLASSIC --> NODE2VEC_MODEL
    CLASSIC --> LINE_MODEL
    
    SSL --> DGI_MODEL
    SSL --> GRACE_MODEL
    SSL --> GRAPHMAE
    
    HETERO --> GTN_MODEL
    HETERO --> HAN_MODEL
    HETERO --> METAPATH2VEC
    
    KG --> TRANSE
    KG --> ROTATE
```

Sources: [README.md:123-124](), [docs/source/index.rst:19-30]()

### Graph Neural Networks

The largest category consists of neural network-based models for supervised learning tasks:

| Model Type | Key Models | Primary Use Case |
|------------|------------|------------------|
| **Message Passing** | GCN, GAT, GraphSAGE, GIN | Node/graph classification |
| **Attention-based** | GAT, Transformer variants | Complex node relationships |
| **Sampling-based** | GraphSAINT, FastGCN | Large-scale graphs |
| **Deep Networks** | GCNII, DAGNN, JKNet | Deep representation learning |

### Graph Embedding Models

Classical unsupervised methods for learning node representations:

| Model Family | Models | Technique |
|--------------|--------|-----------|
| **Random Walk** | DeepWalk, Node2vec | Skip-gram on graph walks |
| **Matrix Factorization** | HOPE, GraRep, NetMF | Spectral methods |
| **Proximity** | LINE, SDNE | Local/global structure preservation |

### Self-Supervised Learning Models

Modern contrastive and generative approaches:

| Approach | Models | Method |
|----------|--------|--------|
| **Contrastive** | DGI, GRACE, BGRL | Mutual information maximization |
| **Generative** | GraphMAE, GraphMAE2 | Masked autoencoding |
| **Augmentation** | GraphCL, SimGRACE | Data augmentation strategies |

Sources: [README.md:24](), [docs/source/index.rst:19]()

## BaseModel Interface

All models in CogDL inherit from the `BaseModel` class, which provides a standardized interface:

**BaseModel Class Structure**

```mermaid
classDiagram
    class BaseModel {
        +model_name: str
        +loss_fn: Optional
        +evaluator: Optional
        +add_args(parser)*
        +build_model_from_args(args)*
        +forward(*args)*
        +predict(data)
        +device: property
        +set_loss_fn(loss_fn)
    }
    
    class GCN {
        +num_features: int
        +num_classes: int
        +hidden_size: int
        +dropout: float
        +build_model_from_args(args)
        +forward(graph)
    }
    
    class GAT {
        +num_features: int
        +num_classes: int
        +hidden_size: int
        +num_heads: int
        +build_model_from_args(args)
        +forward(graph)
    }
    
    class DeepWalk {
        +embedding_size: int
        +walk_length: int
        +num_walks: int
        +build_model_from_args(args)
        +forward(graph)
    }
    
    BaseModel <|-- GCN
    BaseModel <|-- GAT
    BaseModel <|-- DeepWalk
```

The `BaseModel` class defines the core interface that all models must implement:

- `add_args()`: Add model-specific command-line arguments
- `build_model_from_args()`: Factory method to construct model instances
- `forward()`: Core model computation
- `predict()`: Inference interface (defaults to forward pass)

Sources: [cogdl/models/base_model.py:5-37]()

## Model Registration System

CogDL uses a registration system to dynamically load models based on string identifiers:

**Model Registration Flow**

```mermaid
sequenceDiagram
    participant USER as "User Code"
    participant BUILD as "build_model()"
    participant REG as "SUPPORTED_MODELS"
    participant IMPORT as "importlib"
    participant MODEL as "Model Class"
    
    USER->>BUILD: build_model("gcn", args)
    BUILD->>REG: lookup "gcn"
    REG->>BUILD: return "cogdl.models.nn.gcn"
    BUILD->>IMPORT: import_module("cogdl.models.nn.gcn")
    IMPORT->>BUILD: return module
    BUILD->>MODEL: getattr(module, "GCN")
    MODEL->>BUILD: return GCN class
    BUILD->>MODEL: GCN.build_model_from_args(args)
    MODEL->>BUILD: return model instance
    BUILD->>USER: return configured model
```

The registration system maps model names to their module paths, enabling:

- **Dynamic Loading**: Models are imported only when needed
- **Extensibility**: New models can be added without modifying core code
- **String-based Access**: Models can be specified by name in experiments

**Model Registry Structure**

```mermaid
graph LR
    subgraph "SUPPORTED_MODELS Dictionary"
        GCN_REG['"gcn" → "cogdl.models.nn.gcn"']
        GAT_REG['"gat" → "cogdl.models.nn.gat"']
        SAGE_REG['"graphsage" → "cogdl.models.nn.graphsage"']
        DW_REG['"deepwalk" → "cogdl.models.emb.deepwalk"']
        N2V_REG['"node2vec" → "cogdl.models.emb.node2vec"']
        DGI_REG['"dgi" → "cogdl.models.nn.dgi"']
    end
    
    subgraph "Module Paths"
        NN_DIR["cogdl/models/nn/"]
        EMB_DIR["cogdl/models/emb/"]
        
        GCN_FILE["gcn.py"]
        GAT_FILE["gat.py"]
        SAGE_FILE["graphsage.py"]
        DW_FILE["deepwalk.py"]
        N2V_FILE["node2vec.py"]
        DGI_FILE["dgi.py"]
    end
    
    GCN_REG --> NN_DIR
    GAT_REG --> NN_DIR
    SAGE_REG --> NN_DIR
    DGI_REG --> NN_DIR
    
    DW_REG --> EMB_DIR
    N2V_REG --> EMB_DIR
    
    NN_DIR --> GCN_FILE
    NN_DIR --> GAT_FILE
    NN_DIR --> SAGE_FILE
    NN_DIR --> DGI_FILE
    
    EMB_DIR --> DW_FILE
    EMB_DIR --> N2V_FILE
```

Sources: Based on CogDL's factory pattern described in high-level diagrams

## Model Directory Structure

CogDL organizes models into a clear directory hierarchy:

| Directory | Purpose | Example Models |
|-----------|---------|----------------|
| **`cogdl/models/nn/`** | Neural network models | GCN, GAT, GraphSAGE, DGI, GRACE |
| **`cogdl/models/emb/`** | Embedding models | DeepWalk, Node2vec, LINE, HOPE |
| **`cogdl/models/kg/`** | Knowledge graph models | TransE, RotatE, ComplEx |

Each model file typically contains:
- Model class inheriting from `BaseModel`
- Layer implementations
- Helper functions and utilities
- Model-specific configuration parameters

The consistent structure enables easy navigation and maintenance of the large model collection.

Sources: [README.md:123-124](), [cogdl/models/base_model.py:5-37]()

---

