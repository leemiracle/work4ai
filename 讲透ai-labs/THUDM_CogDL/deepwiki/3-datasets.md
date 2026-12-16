<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/CogDL · page 3 Datasets · fetched 2026-11-19 -->

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/data/dataset.py](cogdl/data/dataset.py)
- [cogdl/datasets/__init__.py](cogdl/datasets/__init__.py)
- [cogdl/datasets/gatne.py](cogdl/datasets/gatne.py)
- [cogdl/datasets/gcc_data.py](cogdl/datasets/gcc_data.py)
- [cogdl/datasets/gtn_data.py](cogdl/datasets/gtn_data.py)
- [cogdl/datasets/han_data.py](cogdl/datasets/han_data.py)
- [cogdl/datasets/kg_data.py](cogdl/datasets/kg_data.py)
- [cogdl/datasets/matlab_matrix.py](cogdl/datasets/matlab_matrix.py)
- [cogdl/datasets/planetoid_data.py](cogdl/datasets/planetoid_data.py)
- [cogdl/datasets/saint_data.py](cogdl/datasets/saint_data.py)
- [cogdl/datasets/tu_data.py](cogdl/datasets/tu_data.py)
- [cogdl/experiments.py](cogdl/experiments.py)
- [cogdl/models/__init__.py](cogdl/models/__init__.py)
- [cogdl/models/nn/pprgo.py](cogdl/models/nn/pprgo.py)
- [cogdl/options.py](cogdl/options.py)
- [cogdl/trainer/trainer.py](cogdl/trainer/trainer.py)
- [cogdl/utils/evaluator.py](cogdl/utils/evaluator.py)
- [tests/datasets/test_saint_data.py](tests/datasets/test_saint_data.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document covers CogDL's comprehensive dataset ecosystem, including the dataset registry system, factory methods for dynamic loading, base dataset interfaces, and the wide variety of pre-implemented datasets. This page focuses on how datasets are organized, loaded, and processed within the CogDL framework.

For information about the Graph data structure that datasets produce, see [Core Concepts > Graph Data Structure](#2.1). For details about custom dataset implementation, see [Custom Datasets](#3.2).

## Dataset Architecture Overview

CogDL's dataset system is built around a registry-based factory pattern that enables dynamic loading of datasets by name. The architecture consists of three main layers: the registry system, base dataset classes, and concrete dataset implementations.

**Dataset System Architecture**
```mermaid
graph TB
    subgraph "Registry Layer"
        REGISTRY["SUPPORTED_DATASETS<br/>Registry Dictionary"]
        BUILD_DATASET["build_dataset()"]
        BUILD_FROM_NAME["build_dataset_from_name()"]
    end
    
    subgraph "Base Classes"
        DATASET["Dataset<br/>Base Class"]
        MULTI_DATASET["MultiGraphDataset<br/>Multi-Graph Base"]
    end
    
    subgraph "Concrete Implementations"
        PLANETOID["Planetoid Datasets<br/>Cora, CiteSeer, PubMed"]
        SAINT["SAINT Datasets<br/>Yelp, Amazon, Flickr"]
        TU["TU Datasets<br/>MUTAG, IMDB-BINARY"]
        GTN["GTN Datasets<br/>ACM, DBLP, IMDB"]
        KG["Knowledge Graph<br/>FB15K, WN18"]
        MATLAB["Matlab Matrix<br/>Blogcatalog, Wikipedia"]
    end
    
    subgraph "Data Processing"
        DOWNLOAD["download()"]
        PROCESS["process()"]
        CACHE["Processed Cache<br/>.pt files"]
    end
    
    REGISTRY --> BUILD_FROM_NAME
    BUILD_FROM_NAME --> BUILD_DATASET
    BUILD_DATASET --> DATASET
    BUILD_DATASET --> MULTI_DATASET
    
    DATASET --> PLANETOID
    DATASET --> SAINT
    DATASET --> GTN
    DATASET --> KG
    DATASET --> MATLAB
    
    MULTI_DATASET --> TU
    
    PLANETOID --> DOWNLOAD
    SAINT --> DOWNLOAD
    TU --> DOWNLOAD
    GTN --> DOWNLOAD
    KG --> DOWNLOAD
    MATLAB --> DOWNLOAD
    
    DOWNLOAD --> PROCESS
    PROCESS --> CACHE
```

Sources: [cogdl/datasets/__init__.py:1-223](), [cogdl/data/dataset.py:24-273]()

## Dataset Registry and Factory System

The dataset registry system uses the `SUPPORTED_DATASETS` dictionary to map dataset names to their implementation module paths. This enables dynamic loading without requiring imports of all dataset classes at startup.

**Dataset Registry System**
```mermaid
graph LR
    subgraph "Registry Dictionary"
        CORA['"cora"<br/>"cogdl.datasets.planetoid_data.CoraDataset"']
        CITESEER['"citeseer"<br/>"cogdl.datasets.planetoid_data.CiteSeerDataset"']
        YELP['"yelp"<br/>"cogdl.datasets.saint_data.YelpDataset"']
        MUTAG['"mutag"<br/>"cogdl.datasets.tu_data.MUTAGDataset"']
    end
    
    subgraph "Factory Functions"
        BUILD_FROM_NAME["build_dataset_from_name()"]
        IMPORTLIB["importlib.import_module()"]
        GETATTR["getattr()"]
        INSTANTIATE["Class.__init__()"]
    end
    
    subgraph "Concrete Classes"
        CORA_CLASS["CoraDataset"]
        CITESEER_CLASS["CiteSeerDataset"] 
        YELP_CLASS["YelpDataset"]
        MUTAG_CLASS["MUTAGDataset"]
    end
    
    CORA --> BUILD_FROM_NAME
    CITESEER --> BUILD_FROM_NAME
    YELP --> BUILD_FROM_NAME
    MUTAG --> BUILD_FROM_NAME
    
    BUILD_FROM_NAME --> IMPORTLIB
    IMPORTLIB --> GETATTR
    GETATTR --> INSTANTIATE
    
    INSTANTIATE --> CORA_CLASS
    INSTANTIATE --> CITESEER_CLASS
    INSTANTIATE --> YELP_CLASS
    INSTANTIATE --> MUTAG_CLASS
```

The registry contains over 80 datasets spanning multiple domains. Key factory functions include:

- `build_dataset_from_name(dataset, split=0)` - Primary factory method for loading datasets by string name
- `build_dataset(args)` - High-level builder that handles argument processing and dataset configuration
- `try_adding_dataset_args(dataset, parser)` - Dynamically adds dataset-specific command line arguments

Sources: [cogdl/datasets/__init__.py:118-223](), [cogdl/datasets/__init__.py:41-61](), [cogdl/datasets/__init__.py:80-93]()

## Dataset Base Classes

CogDL provides two primary base classes for dataset implementations:

### Dataset Class

The `Dataset` class provides the foundation for single-graph datasets with automatic download and processing capabilities:

```mermaid
graph TD
    subgraph "Dataset Lifecycle"
        INIT["__init__()"]
        DOWNLOAD_CHECK["Check raw_paths"]
        DOWNLOAD["download()"]
        PROCESS_CHECK["Check processed_paths"]
        PROCESS["process()"]
        LOAD["Load processed data"]
    end
    
    subgraph "Abstract Methods"
        RAW_NAMES["raw_file_names"]
        PROCESSED_NAMES["processed_file_names"] 
        DOWNLOAD_IMPL["download()"]
        PROCESS_IMPL["process()"]
        GET["get(idx)"]
    end
    
    subgraph "Properties"
        NUM_FEATURES["num_features"]
        NUM_CLASSES["num_classes"]
        NUM_NODES["num_nodes"]
        EVALUATOR["get_evaluator()"]
        LOSS_FN["get_loss_fn()"]
    end
    
    INIT --> DOWNLOAD_CHECK
    DOWNLOAD_CHECK --> DOWNLOAD
    DOWNLOAD --> PROCESS_CHECK
    PROCESS_CHECK --> PROCESS
    PROCESS --> LOAD
    
    DOWNLOAD --> DOWNLOAD_IMPL
    PROCESS --> PROCESS_IMPL
```

Key abstract methods that subclasses must implement:
- `raw_file_names` - List of files expected in the raw directory
- `processed_file_names` - List of files expected in the processed directory  
- `download()` - Download raw data files
- `process()` - Transform raw data into processed format
- `get(idx)` - Return the data object at index

Sources: [cogdl/data/dataset.py:24-173]()

### MultiGraphDataset Class

For datasets containing multiple graphs (like graph classification tasks), `MultiGraphDataset` extends the base functionality:

- Handles collections of graphs with slicing operations
- Provides batch access to multiple graphs
- Implements specialized indexing for graph collections
- Supports both list-based and slice-based graph storage

Sources: [cogdl/data/dataset.py:175-273]()

## Dataset Categories

CogDL's datasets span multiple graph learning domains:

| Category | Datasets | Use Cases |
|----------|----------|-----------|
| **Citation Networks** | Cora, CiteSeer, PubMed | Node classification |
| **Social Networks** | Blogcatalog, Flickr, YouTube | Network embedding, link prediction |
| **Large-scale Graphs** | Yelp, Amazon, Reddit, PPI | Scalable graph learning |
| **Heterogeneous** | ACM, DBLP, IMDB (GTN/HAN) | Heterogeneous graph learning |
| **Knowledge Graphs** | FB15K, WN18, FB15K237 | Knowledge graph completion |
| **Graph Classification** | MUTAG, IMDB-BINARY, PROTEINS | Molecular/social graph classification |
| **Academic** | OGB datasets, GCC datasets | Standardized benchmarks |

### Key Dataset Examples

**Planetoid Datasets** (Citation Networks):
- `CoraDataset`, `CiteSeerDataset`, `PubMedDataset` 
- Include train/validation/test masks
- Normalized features and standard evaluation protocols

**SAINT Datasets** (Large-scale):
- `YelpDataset`, `AmazonDataset`, `FlickrDataset`, `RedditDataset`
- Support inductive learning settings
- Include separate training and full adjacency matrices

**TU Datasets** (Graph Classification):
- `MUTAGDataset`, `ImdbBinaryDataset`, `ProteinsDataset`
- Multi-graph format for graph-level tasks
- Standardized benchmark collections

Sources: [cogdl/datasets/planetoid_data.py:184-211](), [cogdl/datasets/saint_data.py:133-234](), [cogdl/datasets/tu_data.py:259-364]()

## Dataset Processing Pipeline

All datasets follow a standardized processing pipeline that handles data downloading, caching, and transformation:

**Dataset Processing Flow**
```mermaid
graph TD
    subgraph "Initialization"
        CONSTRUCT["Dataset Construction"]
        CHECK_RAW["files_exist(raw_paths)"]
        CHECK_PROCESSED["files_exist(processed_paths)"]
    end
    
    subgraph "Download Phase"
        MAKEDIRS_RAW["makedirs(raw_dir)"]
        DOWNLOAD_FILES["download()"]
        RAW_FILES["Raw Files<br/>.mat, .txt, .npz"]
    end
    
    subgraph "Processing Phase"
        MAKEDIRS_PROC["makedirs(processed_dir)"]
        PARSE_DATA["Parse Raw Data"]
        CREATE_GRAPH["Create Graph Objects"]
        SAVE_PROCESSED["torch.save(data.pt)"]
    end
    
    subgraph "Loading Phase"
        LOAD_DATA["torch.load(processed_paths)"]
        DATA_READY["Dataset Ready"]
    end
    
    CONSTRUCT --> CHECK_RAW
    CHECK_RAW -->|"Missing"| MAKEDIRS_RAW
    CHECK_RAW -->|"Exists"| CHECK_PROCESSED
    MAKEDIRS_RAW --> DOWNLOAD_FILES
    DOWNLOAD_FILES --> RAW_FILES
    RAW_FILES --> CHECK_PROCESSED
    
    CHECK_PROCESSED -->|"Missing"| MAKEDIRS_PROC
    CHECK_PROCESSED -->|"Exists"| LOAD_DATA
    MAKEDIRS_PROC --> PARSE_DATA
    PARSE_DATA --> CREATE_GRAPH
    CREATE_GRAPH --> SAVE_PROCESSED
    SAVE_PROCESSED --> LOAD_DATA
    LOAD_DATA --> DATA_READY
```

The pipeline ensures:
- Automatic downloading of missing raw data
- Caching of processed data to avoid recomputation
- Consistent graph data structures across all datasets
- Error handling for corrupted or missing files

Sources: [cogdl/data/dataset.py:112-128](), [cogdl/datasets/planetoid_data.py:55-106]()

## Integration with Training System

Datasets integrate seamlessly with CogDL's training pipeline through the experiment and training system:

**Dataset Training Integration**
```mermaid
graph TB
    subgraph "Experiment Layer"
        EXPERIMENT["experiment()"]
        TRAIN_FUNC["train()"]
        BUILD_DATASET_CALL["build_dataset(args)"]
    end
    
    subgraph "Dataset Layer" 
        DATASET_INSTANCE["Dataset Instance"]
        NUM_FEATURES["dataset.num_features"]
        NUM_CLASSES["dataset.num_classes"]
        DATA_ACCESS["dataset.data"]
    end
    
    subgraph "Wrapper Layer"
        DATA_WRAPPER["DataWrapper"]
        MODEL_WRAPPER["ModelWrapper"]
        TRAIN_LOADER["Training Loader"]
        VAL_LOADER["Validation Loader"]
    end
    
    subgraph "Training Layer"
        TRAINER["Trainer"]
        TRAIN_STEP["Training Steps"]
        EVALUATION["Evaluation"]
    end
    
    EXPERIMENT --> TRAIN_FUNC
    TRAIN_FUNC --> BUILD_DATASET_CALL
    BUILD_DATASET_CALL --> DATASET_INSTANCE
    
    DATASET_INSTANCE --> NUM_FEATURES
    DATASET_INSTANCE --> NUM_CLASSES
    DATASET_INSTANCE --> DATA_ACCESS
    
    NUM_FEATURES --> DATA_WRAPPER
    NUM_CLASSES --> MODEL_WRAPPER
    DATA_ACCESS --> DATA_WRAPPER
    
    DATA_WRAPPER --> TRAIN_LOADER
    DATA_WRAPPER --> VAL_LOADER
    
    TRAIN_LOADER --> TRAINER
    VAL_LOADER --> TRAINER
    TRAINER --> TRAIN_STEP
    TRAINER --> EVALUATION
```

Key integration points:

- `args.num_features` and `args.num_classes` are automatically set from dataset properties
- Dataset evaluation metrics and loss functions are used as defaults for model wrappers
- Data wrappers handle dataset-specific loading and sampling strategies
- Trainers coordinate between datasets and models during training

Sources: [cogdl/experiments.py:121-165](), [cogdl/trainer/trainer.py:183-228]()

---

