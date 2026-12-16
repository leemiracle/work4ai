<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/CogDL · page 2 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cogdl/__init__.py](cogdl/__init__.py)
- [cogdl/data/data.py](cogdl/data/data.py)
- [cogdl/layers/gcn_layer.py](cogdl/layers/gcn_layer.py)
- [cogdl/models/nn/gat.py](cogdl/models/nn/gat.py)
- [cogdl/models/nn/gcn.py](cogdl/models/nn/gcn.py)
- [cogdl/models/nn/grand.py](cogdl/models/nn/grand.py)
- [cogdl/utils/utils.py](cogdl/utils/utils.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [scripts/train.py](scripts/train.py)
- [tests/tasks/test_node_classification.py](tests/tasks/test_node_classification.py)

</details>



This page introduces the fundamental abstractions and architectural patterns in CogDL. It covers the primary data structures, model patterns, and execution frameworks that form the foundation of the toolkit. For specific implementation details about datasets, see [Datasets](#3). For model implementations, see [Models](#4). For training configuration, see [Training and Tasks](#5).

## Primary Abstractions

CogDL is built around several core abstractions that work together to provide a unified interface for graph deep learning tasks.

### Graph Data Structure

The `Graph` class serves as the primary data container, encapsulating both node features and graph topology. It provides a unified interface for different graph representations and operations.

```mermaid
graph TD
    subgraph "Graph Object"
        GRAPH["Graph"]
        ADJ["Adjacency"]
        FEATURES["Node Features (x)"]
        LABELS["Labels (y)"]
        MASKS["Train/Val/Test Masks"]
        METADATA["Metadata"]
    end
    
    subgraph "Adjacency Representation"
        COO["COO Format<br/>(row, col)"]
        CSR["CSR Format<br/>(row_ptr, col_indices)"]
        WEIGHT["Edge Weights"]
        ATTR["Edge Attributes"]
    end
    
    subgraph "Graph Operations"
        NORM["Normalization<br/>sym_norm(), row_norm()"]
        SAMPLE["Sampling<br/>sample_adj()"]
        CONVERT["Format Conversion<br/>_to_csr()"]
        WALK["Random Walk<br/>random_walk()"]
    end
    
    GRAPH --> ADJ
    GRAPH --> FEATURES
    GRAPH --> LABELS
    GRAPH --> MASKS
    GRAPH --> METADATA
    
    ADJ --> COO
    ADJ --> CSR
    ADJ --> WEIGHT
    ADJ --> ATTR
    
    GRAPH --> NORM
    GRAPH --> SAMPLE
    GRAPH --> CONVERT
    GRAPH --> WALK
```

**Graph Data Structure Components**

| Component | Description | Key Methods |
|-----------|-------------|-------------|
| `Graph` | Main container for graph data | `train()`, `eval()`, `sym_norm()`, `row_norm()` |
| `Adjacency` | Manages edge connectivity and weights | `edge_index`, `get_weight()`, `convert_csr()` |
| Node Features | Feature matrix for nodes | `x`, `num_features` |
| Labels | Target values for supervised learning | `y`, `num_classes` |
| Masks | Train/validation/test splits | `train_mask`, `val_mask`, `test_mask` |

The `Graph` class supports both transductive and inductive learning scenarios through separate adjacency matrices for training and full graphs.

Sources: [cogdl/data/data.py:474-791](), [cogdl/data/data.py:134-452]()

### Model Architecture Pattern

CogDL models follow a consistent architecture pattern based on the `BaseModel` class. This pattern enables modular model construction and standardized interfaces.

```mermaid
graph TD
    subgraph "Model Definition Pattern"
        BASE["BaseModel"]
        CONCRETE["Concrete Model<br/>(GCN, GAT, etc.)"]
        ARGS["add_args()"]
        BUILD["build_model_from_args()"]
        FORWARD["forward()"]
        INIT["__init__()"]
    end
    
    subgraph "Model Components"
        LAYERS["Neural Layers<br/>(GCNLayer, GATLayer)"]
        PARAMS["Model Parameters"]
        CONFIG["Configuration"]
    end
    
    subgraph "Model Lifecycle"
        CREATE["Model Creation"]
        TRAIN["Training"]
        EVAL["Evaluation"]
        PREDICT["Prediction"]
    end
    
    BASE --> CONCRETE
    CONCRETE --> ARGS
    CONCRETE --> BUILD
    CONCRETE --> FORWARD
    CONCRETE --> INIT
    
    CONCRETE --> LAYERS
    CONCRETE --> PARAMS
    CONCRETE --> CONFIG
    
    BUILD --> CREATE
    CREATE --> TRAIN
    TRAIN --> EVAL
    EVAL --> PREDICT
```

**Model Architecture Components**

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `add_args()` | Define model-specific arguments | Static method adding parser arguments |
| `build_model_from_args()` | Factory method for model creation | Class method returning configured instance |
| `__init__()` | Model initialization | Constructor with layers and parameters |
| `forward()` | Forward pass computation | Core model logic with graph input |
| `embed()` | Feature extraction | Optional method for embeddings |
| `predict()` | Prediction interface | Wrapper around forward for inference |

Sources: [cogdl/models/nn/gcn.py:7-78](), [cogdl/models/nn/gat.py:8-107](), [cogdl/models/nn/grand.py:9-130]()

### Experiment Framework

The experiment framework provides high-level APIs for running experiments and applying models to specific tasks.

```mermaid
graph LR
    subgraph "User Interface"
        EXP["experiment()"]
        PIPE["pipeline()"]
        CLI["Command Line<br/>scripts/train.py"]
    end
    
    subgraph "Configuration"
        ARGS["Arguments"]
        DEFAULTS["Default Args"]
        SEARCH["Search Space<br/>(AutoML)"]
    end
    
    subgraph "Execution"
        TRAIN_FUNC["train()"]
        BUILD_DS["build_dataset()"]
        BUILD_MD["build_model()"]
        WRAPPERS["Data/Model Wrappers"]
    end
    
    subgraph "Results"
        METRICS["Performance Metrics"]
        TABLES["Result Tables"]
        MODELS["Trained Models"]
    end
    
    EXP --> ARGS
    PIPE --> ARGS
    CLI --> ARGS
    
    ARGS --> DEFAULTS
    ARGS --> SEARCH
    
    DEFAULTS --> TRAIN_FUNC
    SEARCH --> TRAIN_FUNC
    
    TRAIN_FUNC --> BUILD_DS
    TRAIN_FUNC --> BUILD_MD
    TRAIN_FUNC --> WRAPPERS
    
    WRAPPERS --> METRICS
    METRICS --> TABLES
    METRICS --> MODELS
```

**Experiment Framework APIs**

| API | Purpose | Usage Pattern |
|-----|---------|---------------|
| `experiment()` | Run complete experiments with hyperparameter search | `experiment(dataset="cora", model="gcn")` |
| `pipeline()` | Task-specific workflows (embedding, recommendation) | `pipeline(task="embedding", model="node2vec")` |
| `train()` | Core training function | Called internally by experiment framework |
| Command Line | Script-based execution | `python scripts/train.py --dataset cora --model gcn` |

Sources: [cogdl/__init__.py:1-5](), [scripts/train.py:1-10](), [README.md:94-115]()

## System Architecture

CogDL follows a layered architecture that separates concerns and enables modularity.

```mermaid
graph TB
    subgraph "User Interface Layer"
        EXP_API["experiment()"]
        PIPE_API["pipeline()"]
        CLI_API["Command Line Interface"]
    end
    
    subgraph "Orchestration Layer"
        TRAIN_CORE["train() Function"]
        ARG_PARSER["Argument Processing"]
        FACTORY["Factory System"]
    end
    
    subgraph "Component Layer"
        DATASETS["Dataset Implementations"]
        MODELS["Model Implementations"]
        WRAPPERS["Wrapper Classes"]
    end
    
    subgraph "Data Layer"
        GRAPH_DATA["Graph Data Structure"]
        ADJACENCY["Adjacency Management"]
        FEATURES["Feature Processing"]
    end
    
    subgraph "Computation Layer"
        LAYERS["Neural Network Layers"]
        OPS["Graph Operations"]
        OPTIM["Optimized Kernels"]
    end
    
    EXP_API --> TRAIN_CORE
    PIPE_API --> TRAIN_CORE
    CLI_API --> TRAIN_CORE
    
    TRAIN_CORE --> ARG_PARSER
    TRAIN_CORE --> FACTORY
    
    ARG_PARSER --> DATASETS
    ARG_PARSER --> MODELS
    FACTORY --> WRAPPERS
    
    DATASETS --> GRAPH_DATA
    MODELS --> GRAPH_DATA
    WRAPPERS --> GRAPH_DATA
    
    GRAPH_DATA --> ADJACENCY
    GRAPH_DATA --> FEATURES
    
    MODELS --> LAYERS
    LAYERS --> OPS
    OPS --> OPTIM
```

**Architecture Layer Responsibilities**

| Layer | Components | Responsibilities |
|-------|------------|------------------|
| User Interface | `experiment()`, `pipeline()`, CLI | Entry points, parameter specification |
| Orchestration | `train()`, argument parsing, factories | Workflow coordination, component assembly |
| Component | Datasets, models, wrappers | Domain-specific implementations |
| Data | `Graph`, `Adjacency`, features | Data representation and manipulation |
| Computation | Layers, operations, kernels | Core computation primitives |

Sources: [cogdl/__init__.py:3-4](), [tests/tasks/test_node_classification.py:4-5](), [cogdl/data/data.py:474-791]()

## Key Workflows

### Experiment Execution Flow

The typical workflow from user input to results follows a structured pipeline:

```mermaid
graph TD
    subgraph "Input Processing"
        USER_INPUT["User Input<br/>dataset, model, args"]
        ARG_MERGE["Argument Merging<br/>defaults + custom"]
        VALIDATION["Input Validation"]
    end
    
    subgraph "Component Assembly"
        BUILD_DATASET["build_dataset()"]
        BUILD_MODEL["build_model()"]
        CREATE_WRAPPER["Create Wrappers"]
    end
    
    subgraph "Training Loop"
        INIT_TRAIN["Initialize Training"]
        FORWARD_PASS["Forward Pass"]
        LOSS_COMPUTE["Loss Computation"]
        BACKWARD_PASS["Backward Pass"]
        UPDATE_PARAMS["Parameter Update"]
        EVALUATE["Evaluation"]
    end
    
    subgraph "Result Generation"
        COLLECT_METRICS["Collect Metrics"]
        FORMAT_RESULTS["Format Results"]
        SAVE_MODEL["Save Model/Embeddings"]
    end
    
    USER_INPUT --> ARG_MERGE
    ARG_MERGE --> VALIDATION
    VALIDATION --> BUILD_DATASET
    VALIDATION --> BUILD_MODEL
    
    BUILD_DATASET --> CREATE_WRAPPER
    BUILD_MODEL --> CREATE_WRAPPER
    
    CREATE_WRAPPER --> INIT_TRAIN
    INIT_TRAIN --> FORWARD_PASS
    FORWARD_PASS --> LOSS_COMPUTE
    LOSS_COMPUTE --> BACKWARD_PASS
    BACKWARD_PASS --> UPDATE_PARAMS
    UPDATE_PARAMS --> EVALUATE
    EVALUATE --> FORWARD_PASS
    
    EVALUATE --> COLLECT_METRICS
    COLLECT_METRICS --> FORMAT_RESULTS
    FORMAT_RESULTS --> SAVE_MODEL
```

### Dynamic Component Loading

CogDL uses a registry-based system for dynamic component loading:

```mermaid
graph TD
    subgraph "Registry System"
        DATASET_REG["SUPPORTED_DATASETS"]
        MODEL_REG["SUPPORTED_MODELS"]
        WRAPPER_REG["SUPPORTED_WRAPPERS"]
    end
    
    subgraph "Factory Functions"
        BUILD_DS_NAME["build_dataset_from_name()"]
        BUILD_MODEL["build_model()"]
        FETCH_WRAPPER["fetch_wrapper()"]
    end
    
    subgraph "Dynamic Loading"
        IMPORT_LIB["importlib.import_module()"]
        GET_ATTR["getattr()"]
        INSTANTIATE["Class Instantiation"]
    end
    
    subgraph "Component Instances"
        DATASET_INST["Dataset Instance"]
        MODEL_INST["Model Instance"]
        WRAPPER_INST["Wrapper Instance"]
    end
    
    DATASET_REG --> BUILD_DS_NAME
    MODEL_REG --> BUILD_MODEL
    WRAPPER_REG --> FETCH_WRAPPER
    
    BUILD_DS_NAME --> IMPORT_LIB
    BUILD_MODEL --> IMPORT_LIB
    FETCH_WRAPPER --> IMPORT_LIB
    
    IMPORT_LIB --> GET_ATTR
    GET_ATTR --> INSTANTIATE
    
    INSTANTIATE --> DATASET_INST
    INSTANTIATE --> MODEL_INST
    INSTANTIATE --> WRAPPER_INST
```

**Component Registration Pattern**

Each component type follows a consistent registration pattern:

1. **String Identifier**: Components are registered with string names
2. **Module Path**: Registry maps names to module paths
3. **Dynamic Import**: `importlib.import_module()` loads modules at runtime
4. **Class Retrieval**: `getattr()` extracts the class from the module
5. **Instantiation**: Classes are instantiated with configuration arguments

This pattern enables extensibility without modifying core framework code.

Sources: [cogdl/utils/utils.py:24-34](), [tests/tasks/test_node_classification.py:27-31]()

---

