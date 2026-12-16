<!-- source: DeepWiki mcp.deepwiki.com · repo lightgbm-org/LightGBM · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/Development-Guide.rst](docs/Development-Guide.rst)
- [docs/Experiments.rst](docs/Experiments.rst)
- [docs/FAQ.rst](docs/FAQ.rst)
- [docs/Parallel-Learning-Guide.rst](docs/Parallel-Learning-Guide.rst)
- [include/LightGBM/boosting.h](include/LightGBM/boosting.h)
- [include/LightGBM/c_api.h](include/LightGBM/c_api.h)
- [src/application/application.cpp](src/application/application.cpp)
- [src/application/predictor.hpp](src/application/predictor.hpp)
- [src/boosting/gbdt.cpp](src/boosting/gbdt.cpp)
- [src/boosting/gbdt.h](src/boosting/gbdt.h)
- [src/c_api.cpp](src/c_api.cpp)

</details>



## Purpose and Scope

This document provides a high-level introduction to the LightGBM codebase architecture, its major components, and how they interact. LightGBM is a gradient boosting framework that uses tree-based learning algorithms, designed for distributed and efficient training on large-scale data.

This overview covers the overall system architecture, core components, and entry points. For detailed information about specific subsystems:
- Core C++ implementation and algorithms: see [Core C++ Architecture](#2)
- Python package details: see [Python Package](#3)
- R package details: see [R Package](#4)
- Build and deployment: see [Build System](#5) and [CI/CD Pipeline](#6)
- Distributed training: see [Distributed Computing](#7)

## What is LightGBM

LightGBM (Light Gradient Boosting Machine) is a gradient boosting framework that implements the GBDT (Gradient Boosting Decision Tree) algorithm with optimizations for speed, memory efficiency, and accuracy. The framework provides:

- **Fast training speed** through histogram-based algorithms and leaf-wise tree growth
- **Low memory usage** via binning and efficient data structures
- **High accuracy** with advanced splitting strategies
- **Parallel, distributed, and GPU learning** capabilities
- **Large-scale data support** through various optimization techniques

**Sources:** [README.md:25-31](), [README.md:173-175]()

## System Architecture

LightGBM follows a layered architecture with a C++ core, a C API bridge, and multiple language-specific interfaces.

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Layer"
        PythonUser["Python Applications<br/>import lightgbm"]
        RUser["R Applications<br/>library(lightgbm)"]
        CLIUser["Command Line<br/>./lightgbm config.conf"]
    end
    
    subgraph "Language Bindings Layer"
        PythonPkg["Python Package<br/>python-package/lightgbm/<br/>basic.py, sklearn.py, engine.py"]
        RPkg["R Package<br/>R-package/<br/>lgb.Dataset.R, lgb.Booster.R"]
        App["Application Class<br/>src/application/"]
    end
    
    subgraph "C API Bridge"
        CAPI["C API Layer<br/>src/c_api.cpp<br/>LGBM_Dataset*, LGBM_Booster*"]
    end
    
    subgraph "Core C++ Engine"
        Dataset["Dataset<br/>src/io/dataset.cpp<br/>Data loading & binning"]
        GBDT["GBDT Boosting<br/>src/boosting/gbdt.cpp<br/>Training algorithm"]
        TreeLearner["TreeLearner<br/>src/treelearner/<br/>Histogram construction"]
        Config["Config<br/>include/LightGBM/config.h<br/>~1200 parameters"]
        Objective["ObjectiveFunction<br/>src/objective/<br/>Loss computation"]
        Metric["Metric<br/>src/metric/<br/>Evaluation"]
    end
    
    PythonUser --> PythonPkg
    RUser --> RPkg
    CLIUser --> App
    
    PythonPkg --> CAPI
    RPkg --> CAPI
    App --> GBDT
    App --> Dataset
    
    CAPI --> Dataset
    CAPI --> GBDT
    
    GBDT --> TreeLearner
    GBDT --> Objective
    GBDT --> Metric
    GBDT --> Dataset
    Config --> GBDT
    Config --> Dataset
```

**Sources:** [src/c_api.cpp:1-56](), [src/boosting/gbdt.cpp:1-54](), [src/application/application.cpp:1-46](), [README.md:1-50]()

### Component Interaction Flow

```mermaid
graph LR
    subgraph "Training Flow"
        UserCode["User Code<br/>lgb.train() or<br/>LGBMClassifier.fit()"]
        
        PyEngine["engine.py<br/>train() function"]
        
        Booster["Booster class<br/>src/c_api.cpp:166-204"]
        
        BoosterHandle["BoosterHandle<br/>Opaque pointer"]
        
        GBDTClass["GBDT class<br/>src/boosting/gbdt.cpp:33-57"]
        
        TrainIter["GBDT::TrainOneIter<br/>gbdt.cpp:352-460"]
        
        TreeLearn["TreeLearner::Train<br/>src/treelearner/"]
        
        UserCode --> PyEngine
        PyEngine --> |"LGBM_BoosterCreate"| Booster
        Booster --> BoosterHandle
        BoosterHandle --> GBDTClass
        GBDTClass --> TrainIter
        TrainIter --> TreeLearn
    end
```

**Sources:** [python-package/lightgbm/engine.py](), [src/c_api.cpp:166-197](), [src/boosting/gbdt.cpp:352-460](), [include/LightGBM/c_api.h:30-32]()

## Core Components

### C API Layer (`src/c_api.cpp`)

The C API provides the bridge between the C++ core and all language bindings. It uses opaque handles to manage C++ objects safely across language boundaries.

**Key Handle Types:**
- `DatasetHandle` - Points to `Dataset` objects [include/LightGBM/c_api.h:30]()
- `BoosterHandle` - Points to `Booster` objects [include/LightGBM/c_api.h:31]()
- `FastConfigHandle` - Points to `SingleRowPredictor` for optimized inference [include/LightGBM/c_api.h:32]()

**Thread Safety:** All C API functions use mutex locks (`UNIQUE_LOCK` and `SHARED_LOCK`) to ensure thread-safe operations [src/c_api.cpp:57-61]()

**Error Handling:** Exceptions from C++ are caught and converted to error codes with `LGBM_APIHandleException` [src/c_api.cpp:41-55]()

**Sources:** [src/c_api.cpp:1-165](), [include/LightGBM/c_api.h:13-100]()

### GBDT Boosting Engine (`src/boosting/gbdt.cpp`)

The `GBDT` class implements the core gradient boosting algorithm. It orchestrates:

- **Training iterations** via `TrainOneIter()` [src/boosting/gbdt.cpp:352-460]()
- **Objective function computation** through `Boosting()` method [src/boosting/gbdt.cpp:228-243]()
- **Tree learning** by delegating to `TreeLearner` [src/boosting/gbdt.cpp:411]()
- **Score updates** after each tree is trained [src/boosting/gbdt.cpp:501-530]()
- **Early stopping** evaluation [src/boosting/gbdt.cpp:482-499]()

**Sources:** [src/boosting/gbdt.cpp:33-168](), [src/boosting/gbdt.h:37-47]()

### Dataset Management (`src/io/dataset.cpp`)

The `Dataset` class handles data storage and preprocessing:

- **Feature binning** - Discretizes continuous features into bins
- **Categorical encoding** - Handles categorical features
- **Feature bundling** - Reduces memory through `FeatureGroup` [docs/Development-Guide.rst:30]()
- **Metadata** - Stores labels, weights, groups, init_scores

**Sources:** [include/LightGBM/c_api.h:117-201](), [docs/Development-Guide.rst:26]()

### Configuration System (`include/LightGBM/config.h`)

Manages approximately **1,200 configurable parameters** including:
- Tree structure parameters (`num_leaves`, `max_depth`)
- Learning parameters (`learning_rate`, `num_iterations`)
- Data parameters (`max_bin`, `categorical_feature`)
- Parallel parameters (`num_threads`, `tree_learner`)

The configuration uses auto-generated code for consistency and validation [src/c_api.cpp:244-357]()

**Sources:** [include/LightGBM/config.h](), [src/c_api.cpp:244-357]()

### Tree Learner (`src/treelearner/`)

Implements tree construction algorithms:
- **Histogram construction** - Col-wise and row-wise strategies
- **Split finding** - Best split search
- **Parallel strategies** - Data parallel, feature parallel, voting parallel

**Sources:** [docs/Development-Guide.rst:40-41](), [docs/Parallel-Learning-Guide.rst:16-40]()

## Language Bindings

### Python Package (Primary Interface)

The Python package is the **most important interface** (importance score: 885) and provides multiple APIs:

**Core API** (`python-package/lightgbm/basic.py`):
- `Dataset` class - Data preprocessing and binning
- `Booster` class - Model training and prediction
- `_InnerPredictor` - Optimized single-row prediction

**High-Level API** (`python-package/lightgbm/engine.py`):
- `train()` function - Main training interface
- `cv()` function - Cross-validation

**Scikit-learn API** (`python-package/lightgbm/sklearn.py`):
- `LGBMClassifier`, `LGBMRegressor`, `LGBMRanker` - Scikit-learn compatible estimators

**Distributed API** (`python-package/lightgbm/dask.py`):
- `DaskLGBMClassifier`, `DaskLGBMRegressor` - Dask integration for distributed training

**Sources:** [python-package/lightgbm/](), Diagram 2 from high-level architecture

### R Package

The R package uses R6 classes to interface with the C API:
- `lgb.Dataset` - Dataset construction and management [R-package/R/lgb.Dataset.R]()
- `lgb.Booster` - Model training and prediction [R-package/R/lgb.Booster.R]()
- `lgb.Predictor` - Prediction interface [R-package/R/lgb.Predictor.R]()

**Sources:** [R-package/](), Diagram 1 from high-level architecture

### Command Line Interface

The `Application` class provides direct C++ access via CLI:
- Reads configuration from files
- Supports training, prediction, and model conversion tasks
- No language binding overhead

**Sources:** [src/application/application.cpp:34-89]()

## Key Technical Features

### Prediction Types

LightGBM supports multiple prediction modes defined in the C API [include/LightGBM/c_api.h:40-43]():

| Constant | Value | Description |
|----------|-------|-------------|
| `C_API_PREDICT_NORMAL` | 0 | Normal prediction with transform |
| `C_API_PREDICT_RAW_SCORE` | 1 | Raw score without transform |
| `C_API_PREDICT_LEAF_INDEX` | 2 | Leaf index for each tree |
| `C_API_PREDICT_CONTRIB` | 3 | Feature contributions (SHAP values) |

**Sources:** [include/LightGBM/c_api.h:40-43]()

### Data Format Support

LightGBM can load data from multiple formats:
- **Dense matrices** via `LGBM_DatasetCreateFromMat` [include/LightGBM/c_api.h:409-416]()
- **CSR sparse** via `LGBM_DatasetCreateFromCSR` [include/LightGBM/c_api.h:340-350]()
- **CSC sparse** via `LGBM_DatasetCreateFromCSC` [include/LightGBM/c_api.h:385-395]()
- **LibSVM format** files via `LGBM_DatasetCreateFromFile` [include/LightGBM/c_api.h:127-130]()
- **Arrow** via `LGBM_DatasetCreateFromArrow` [include/LightGBM/c_api.h:451-456]()

**Sources:** [include/LightGBM/c_api.h:117-456]()

### Distributed Learning

LightGBM supports three parallelization strategies [docs/Parallel-Learning-Guide.rst:16-40]():

| Strategy | Parameter | Best For |
|----------|-----------|----------|
| Data Parallel | `tree_learner=data` | Large #data, small #features |
| Feature Parallel | `tree_learner=feature` | Small #data, any #features |
| Voting Parallel | `tree_learner=voting` | Large #data, large #features |

**Communication:** Socket-based (default) or MPI for HPC environments

**Sources:** [docs/Parallel-Learning-Guide.rst:16-40](), [src/boosting/gbdt.cpp:188-194]()

### Fast Prediction (`SingleRowPredictor`)

For production inference, LightGBM provides optimized single-row prediction:
- Caches predictor configuration via `FastConfigHandle` [include/LightGBM/c_api.h:32]()
- Avoids repeated initialization overhead
- Thread-safe with internal mutex [src/c_api.cpp:120-164]()
- Supports all prediction types (normal, raw, leaf, contrib)

**Sources:** [src/c_api.cpp:66-164](), [include/LightGBM/c_api.h:32]()

## Build and Deployment

### Build System

LightGBM uses **CMake** as the primary build system [CMakeLists.txt]() with language-specific builders:
- `build-python.sh` - Python package builder
- `build_r.R` - R package builder
- Visual Studio projects for Windows

**Key build options:**
- `USE_GPU=ON` - OpenCL GPU support
- `USE_CUDA=ON` - CUDA GPU support
- `USE_MPI=ON` - MPI for distributed training

**Sources:** [CMakeLists.txt](), Diagram 3 from high-level architecture

### CI/CD Pipeline

Continuous integration orchestrated by `.ci/test.sh` (importance: 371):
- Multi-platform testing (Linux, macOS, Windows)
- Multiple configurations (CPU, GPU, CUDA, MPI)
- Python and R package tests
- Memory sanitizers (ASAN, UBSAN, Valgrind)
- Static analysis

**Platforms:**
- GitHub Actions - Linux and macOS
- AppVeyor - Windows

**Sources:** [.ci/test.sh](), Diagram 3 from high-level architecture

## External Ecosystem

LightGBM integrates with numerous external tools [README.md:64-153]():

**Hyperparameter Optimization:**
- FLAML (Microsoft's Fast AutoML)
- Optuna

**Model Deployment:**
- Treelite (model compiler)
- lleaves (LLVM-based compiler, 10-100x faster)
- Hummingbird (tensor compilation)
- cuML FIL (GPU inference)

**Model Interpretation:**
- SHAP (tree-optimized Shapley values)
- Shapash (web dashboards)
- dtreeviz (visualization)

**Format Conversion:**
- ONNX (ONNXMLTools)
- PMML (JPMML, Nyoka)
- Native code (m2cgen)

**Distributed Frameworks:**
- Apache Spark (via SynapseML)
- Dask (native integration)
- Ray
- Mars

**Sources:** [README.md:64-153](), Diagram 6 from high-level architecture

## Getting Started

For detailed information on specific topics:

1. **Understanding the core algorithm** → [Core C++ Architecture](#2), [C API and GBDT Implementation](#2.1)
2. **Using the Python package** → [Python Package](#3)
3. **Using the R package** → [R Package](#4)
4. **Building from source** → [Build System](#5), [CMake Configuration](#5.1)
5. **Setting up distributed training** → [Distributed Computing](#7)
6. **Configuring parameters** → [Configuration System](#2.2)
7. **Loading and preprocessing data** → [Dataset Management and I/O](#2.3)

**Additional Resources:**
- Installation: https://lightgbm.readthedocs.io/en/latest/Installation-Guide.html
- Parameters: [docs/Parameters.rst]()
- Examples: [examples/]()
- FAQ: [docs/FAQ.rst]()

**Sources:** [README.md:39-58](), [docs/Development-Guide.rst]()

---

