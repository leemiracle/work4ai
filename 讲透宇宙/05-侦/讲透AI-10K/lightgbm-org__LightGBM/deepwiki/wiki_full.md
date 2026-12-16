# Page: Overview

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

# Page: Core C++ Architecture

# Core C++ Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Parameters.rst](docs/Parameters.rst)
- [include/LightGBM/boosting.h](include/LightGBM/boosting.h)
- [include/LightGBM/c_api.h](include/LightGBM/c_api.h)
- [include/LightGBM/config.h](include/LightGBM/config.h)
- [src/application/application.cpp](src/application/application.cpp)
- [src/application/predictor.hpp](src/application/predictor.hpp)
- [src/boosting/gbdt.cpp](src/boosting/gbdt.cpp)
- [src/boosting/gbdt.h](src/boosting/gbdt.h)
- [src/c_api.cpp](src/c_api.cpp)
- [src/io/config.cpp](src/io/config.cpp)
- [src/io/config_auto.cpp](src/io/config_auto.cpp)

</details>



This page provides an overview of LightGBM's C++ implementation layer, which forms the computational core underlying all language bindings (Python, R, etc.). It explains the separation between the C++ core engine, the C API boundary layer, and how language interfaces connect to it.

For detailed information about specific subsystems:
- C API implementation and GBDT algorithm details, see [C API and GBDT Implementation](#2.1)
- Configuration parameter system, see [Configuration System](#2.2)  
- Data loading and preprocessing, see [Dataset Management and I/O](#2.3)
- Python interface specifics, see [Python Package](#3)
- R interface specifics, see [R Package](#4)

## Architectural Layering

LightGBM employs a three-tier architecture that cleanly separates language-agnostic core logic from language-specific bindings:

```mermaid
graph TB
    subgraph "Layer 3: Language Bindings"
        Python["Python Package<br/>python-package/lightgbm/<br/>Booster, Dataset classes"]
        R["R Package<br/>R-package/<br/>lgb.Booster, lgb.Dataset"]
        CLI["CLI Application<br/>src/application/"]
    end
    
    subgraph "Layer 2: C API Boundary"
        CAPI["C API Layer<br/>src/c_api.cpp<br/>include/LightGBM/c_api.h"]
        Handles["Opaque Handle Types<br/>DatasetHandle<br/>BoosterHandle<br/>FastConfigHandle"]
        ThreadSafe["Thread Safety<br/>Mutexes & Locks<br/>yamc::alternate::shared_mutex"]
    end
    
    subgraph "Layer 1: C++ Core Engine"
        Config["Config<br/>include/LightGBM/config.h<br/>~1200 parameters"]
        GBDT["GBDT<br/>src/boosting/gbdt.cpp<br/>Boosting algorithm"]
        Dataset["Dataset<br/>src/io/dataset.cpp<br/>Binned data storage"]
        TreeLearner["TreeLearner<br/>Histogram construction<br/>Split finding"]
        Objective["ObjectiveFunction<br/>Gradient computation"]
        Metric["Metric<br/>Evaluation metrics"]
    end
    
    Python --> CAPI
    R --> CAPI
    CLI --> GBDT
    CLI --> Dataset
    
    CAPI --> Handles
    CAPI --> ThreadSafe
    Handles --> GBDT
    Handles --> Dataset
    
    Config --> GBDT
    Config --> Dataset
    GBDT --> TreeLearner
    GBDT --> Dataset
    GBDT --> Objective
    GBDT --> Metric
```

**Sources:** [src/c_api.cpp:1-819](), [include/LightGBM/c_api.h:1-334](), [src/boosting/gbdt.cpp:1-100](), [src/application/application.cpp:1-50]()

### Layer 1: C++ Core Engine

The core engine implements all gradient boosting logic in pure C++. Key characteristics:

- **Performance-critical code**: Uses OpenMP for parallelization, SIMD optimizations, and efficient memory layouts
- **Platform-independent**: Works on CPU, GPU (OpenCL), and CUDA devices
- **Statically typed**: Strong type safety with templates for flexibility
- **Zero language dependencies**: No Python or R dependencies

The core is compiled into a shared library (`lib_lightgbm.so`/`.dll`/`.dylib`) that exposes only C symbols.

### Layer 2: C API Boundary

The C API provides a stable, language-neutral interface:

- **C linkage**: All functions use `extern "C"` to prevent name mangling
- **Opaque handles**: Pointers are wrapped as `void*` handles (`BoosterHandle`, `DatasetHandle`)
- **Exception translation**: C++ exceptions converted to integer return codes
- **Thread safety**: Protects shared state with read-write locks

This design allows language bindings to be built without C++ compiler dependencies.

**Sources:** [src/c_api.cpp:30-165](), [include/LightGBM/c_api.h:30-34]()

### Layer 3: Language Bindings

High-level interfaces that expose LightGBM functionality in idiomatic ways for each language:

- **Python**: Uses ctypes to call C API, provides `Booster` and `Dataset` classes
- **R**: Uses R's C interface, provides R6 classes `lgb.Booster` and `lgb.Dataset`
- **CLI**: Directly links against C++ core without C API overhead

**Sources:** [src/c_api.cpp:166-198](), [src/application/application.cpp:34-89]()

## Core Component Architecture

The C++ core consists of six primary subsystems that collaborate to implement gradient boosting:

```mermaid
graph TB
    Config["Config<br/>Parameter Management<br/>~1200 configurable parameters<br/>include/LightGBM/config.h"]
    
    Dataset["Dataset<br/>Data Storage & Preprocessing<br/>Feature binning, bundling<br/>src/io/dataset.cpp"]
    
    GBDT["GBDT<br/>Boosting Orchestrator<br/>Training loop coordinator<br/>src/boosting/gbdt.cpp"]
    
    TreeLearner["TreeLearner<br/>Decision Tree Construction<br/>Histogram-based splitting<br/>Serial/Parallel/Voting modes"]
    
    ObjectiveFunction["ObjectiveFunction<br/>Loss & Gradient Computation<br/>Binary, multiclass, regression, ranking<br/>include/LightGBM/objective_function.h"]
    
    Metric["Metric<br/>Evaluation Metrics<br/>AUC, NDCG, RMSE, etc.<br/>include/LightGBM/metric.h"]
    
    ScoreUpdater["ScoreUpdater<br/>Prediction Tracking<br/>Maintains current scores<br/>src/boosting/score_updater.hpp"]
    
    Config -->|"configures"| GBDT
    Config -->|"configures"| Dataset
    Config -->|"configures"| TreeLearner
    
    Dataset -->|"provides binned data"| TreeLearner
    Dataset -->|"provides metadata"| ObjectiveFunction
    Dataset -->|"provides metadata"| Metric
    
    GBDT -->|"manages"| TreeLearner
    GBDT -->|"uses"| ObjectiveFunction
    GBDT -->|"evaluates"| Metric
    GBDT -->|"updates"| ScoreUpdater
    
    ObjectiveFunction -->|"computes gradients/hessians"| GBDT
    TreeLearner -->|"produces Tree"| GBDT
    ScoreUpdater -->|"tracks predictions"| GBDT
```

**Sources:** [src/boosting/gbdt.cpp:59-168](), [include/LightGBM/config.h:40-1173]()

### Config: Central Parameter System

The `Config` class manages all algorithmic and system parameters:

| Aspect | Details |
|--------|---------|
| **Location** | [include/LightGBM/config.h:40-1773]() |
| **Parameters** | ~1200 configurable options organized into sections |
| **Auto-generation** | [src/io/config_auto.cpp]() generated from header comments |
| **Parsing** | String-based key-value pairs, supports aliases |
| **Validation** | Constraint checking, conflict detection |

Key configuration categories:
- Core: `objective`, `boosting`, `num_iterations`, `learning_rate`, `num_leaves`
- Learning control: `max_depth`, `min_data_in_leaf`, `bagging_fraction`, `feature_fraction`
- Dataset: `max_bin`, `categorical_feature`, `ignore_column`
- Distributed: `tree_learner`, `num_machines`, `local_listen_port`
- GPU: `device_type`, `gpu_device_id`, `gpu_use_dp`

**Sources:** [src/io/config.cpp:92-314](), [src/io/config_auto.cpp:16-187]()

### GBDT: Boosting Algorithm Orchestrator

The `GBDT` class implements the gradient boosting algorithm and coordinates all training activities:

```mermaid
graph LR
    Init["GBDT::Init<br/>Initialize subsystems"]
    Train["GBDT::TrainOneIter<br/>Single iteration"]
    Boost["GBDT::Boosting<br/>Compute gradients"]
    TreeFit["TreeLearner::Train<br/>Fit tree to gradients"]
    Update["GBDT::UpdateScore<br/>Update predictions"]
    Eval["GBDT::EvalAndCheckEarlyStopping<br/>Evaluate metrics"]
    
    Init --> Train
    Train --> Boost
    Boost --> TreeFit
    TreeFit --> Update
    Update --> Eval
    Eval -->|"not converged"| Train
    Eval -->|"converged"| Stop["Training complete"]
```

Key responsibilities (from [src/boosting/gbdt.h:37-460]()):
- **Initialization**: `Init()` sets up tree learner, objective, metrics
- **Training loop**: `TrainOneIter()` executes one boosting round
- **Gradient computation**: `Boosting()` calls objective function for gradients/hessians
- **Tree construction**: Delegates to `TreeLearner::Train()`
- **Score tracking**: Uses `ScoreUpdater` to maintain current predictions
- **Early stopping**: `EvalAndCheckEarlyStopping()` monitors validation metrics

**Sources:** [src/boosting/gbdt.cpp:33-460](), [src/boosting/gbdt.h:37-460]()

### Dataset: Data Storage and Preprocessing

The `Dataset` class handles all data-related operations:

| Component | Purpose | Details |
|-----------|---------|---------|
| **Feature Binning** | Discretize continuous values | Reduces memory, enables histogram-based learning |
| **Feature Bundling** | Group sparse features | Exclusive Feature Bundling (EFB) algorithm |
| **Metadata** | Store labels, weights, groups | Required for training and evaluation |
| **Binary Format** | Fast data loading | Serialized format for repeated training |

The dataset is constructed through a multi-stage pipeline:
1. **Sampling**: Sample data for constructing bin boundaries
2. **Bin creation**: Determine thresholds for discretization
3. **Data loading**: Read and bin full dataset
4. **Feature grouping**: Bundle mutually exclusive sparse features

**Sources:** [include/LightGBM/config.h:660-789]() (dataset parameters)

### TreeLearner: Decision Tree Construction

Implements histogram-based tree growing with multiple parallelization strategies:

| Strategy | Use Case | Description |
|----------|----------|-------------|
| `serial` | Single machine | No parallelization across machines |
| `feature` | Wide data | Parallel over features (columns) |
| `data` | Tall data | Parallel over data points (rows) |
| `voting` | Large data | Combines data and feature parallel |

The tree learner:
- Builds histograms of gradients/hessians per feature bin
- Finds optimal splits using gain calculations
- Grows trees leaf-wise (best-first) rather than depth-wise
- Supports categorical features with optimal multi-way splits
- Optionally fits linear models at leaves (linear tree boosting)

**Sources:** [include/LightGBM/config.h:222-229](), [src/boosting/gbdt.cpp:113-118]()

### ObjectiveFunction: Loss and Gradient Computation

Provides gradient and hessian calculations for various loss functions:

**Regression objectives**:
- `regression` (L2), `regression_l1` (L1)
- `huber`, `fair`, `poisson`, `quantile`
- `gamma`, `tweedie`

**Classification objectives**:
- `binary` (log loss)
- `multiclass` (softmax), `multiclassova` (one-vs-all)
- `cross_entropy` (general probability labels)

**Ranking objectives**:
- `lambdarank` (pairwise ranking)
- `rank_xendcg` (XE_NDCG_MART)

Each objective implements:
- `GetGradients()`: Compute first and second derivatives
- `ConvertOutput()`: Transform raw scores to predictions
- `BoostFromScore()`: Initialize with average label value

**Sources:** [include/LightGBM/config.h:133-180](), [src/boosting/gbdt.cpp:207-231]()

## C API Handle Management

The C API uses an opaque handle pattern to safely expose C++ objects:

```mermaid
graph TB
    subgraph "Language Binding Layer"
        PyBooster["Python: ctypes.c_void_p<br/>_BoosterHandle"]
        RBooster["R: externalptr<br/>lgb.Booster.handle"]
    end
    
    subgraph "C API Layer"
        BoosterHandle["BoosterHandle<br/>typedef void*"]
        DatasetHandle["DatasetHandle<br/>typedef void*"]
        FastConfigHandle["FastConfigHandle<br/>typedef void*"]
        
        CreateBooster["LGBM_BoosterCreate<br/>Returns BoosterHandle"]
        UpdateIter["LGBM_BoosterUpdateOneIter<br/>Uses BoosterHandle"]
        FreeBooster["LGBM_BoosterFree<br/>Deletes object"]
    end
    
    subgraph "C++ Implementation"
        BoosterClass["class Booster<br/>std::unique_ptr&lt;Boosting&gt; boosting_<br/>yamc::alternate::shared_mutex mutex_"]
        DatasetClass["class Dataset<br/>Binned feature data<br/>Metadata"]
        SingleRowPredictor["class SingleRowPredictor<br/>Fast single-row prediction<br/>Thread-safe predictor cache"]
    end
    
    PyBooster --> BoosterHandle
    RBooster --> BoosterHandle
    
    BoosterHandle --> CreateBooster
    BoosterHandle --> UpdateIter
    BoosterHandle --> FreeBooster
    
    CreateBooster --> BoosterClass
    UpdateIter --> BoosterClass
    FreeBooster --> BoosterClass
    
    DatasetHandle --> DatasetClass
    FastConfigHandle --> SingleRowPredictor
```

**Sources:** [src/c_api.cpp:166-205](), [include/LightGBM/c_api.h:30-34]()

### Handle Lifecycle

**Creation**: Functions like `LGBM_BoosterCreate()` allocate C++ objects and return them as `void*` handles:

```
LGBM_BoosterCreate(train_data, parameters, &out_handle)
  → new Booster(train_data, parameters)
  → reinterpret_cast<BoosterHandle>(booster_ptr)
```

**Usage**: All API functions accept handles and cast them back to C++ objects:

```
LGBM_BoosterUpdateOneIter(booster_handle, gradients, hessians)
  → auto* booster = reinterpret_cast<Booster*>(booster_handle)
  → booster->TrainOneIter(gradients, hessians)
```

**Destruction**: Explicit free functions deallocate the C++ objects:

```
LGBM_BoosterFree(booster_handle)
  → delete reinterpret_cast<Booster*>(booster_handle)
```

**Sources:** [src/c_api.cpp:166-198](), [src/c_api.cpp:1246-1305]()

### Thread Safety Mechanisms

The C API provides thread safety through multiple mechanisms:

**Read-write locks**: The `Booster` class uses `yamc::alternate::shared_mutex` for reader-writer synchronization:
- Multiple threads can predict simultaneously (shared lock)
- Only one thread can train at a time (unique lock)
- Prediction blocks training and vice versa

**API macros**: 
- `UNIQUE_LOCK(mtx)`: Exclusive access for modifications
- `SHARED_LOCK(mtx)`: Shared access for read-only operations
- `API_BEGIN()` / `API_END()`: Exception handling and error code conversion

**Fast prediction optimization**: `SingleRowPredictor` (aliased as `FastConfig` in public API) caches prediction resources per thread to avoid contention during high-throughput inference.

**Sources:** [src/c_api.cpp:50-62](), [src/c_api.cpp:120-164]()

## Exception Handling and Error Propagation

The C API translates C++ exceptions into C-style error codes:

```mermaid
graph LR
    CPPCode["C++ Core Code<br/>throw std::exception"]
    APIHandler["API_BEGIN/API_END macros<br/>LGBM_APIHandleException"]
    ErrorBuffer["static thread_local buffer<br/>last error message"]
    ReturnCode["Return -1<br/>Success returns 0"]
    GetError["LGBM_GetLastError<br/>Retrieve error string"]
    
    CPPCode -->|"exception thrown"| APIHandler
    APIHandler --> ErrorBuffer
    APIHandler --> ReturnCode
    ReturnCode -->|"caller checks"| GetError
    GetError --> ErrorBuffer
```

All C API functions are wrapped with exception handling:

```cpp
int LGBM_BoosterUpdateOneIter(BoosterHandle handle, ...) {
  API_BEGIN();
  // C++ code that may throw
  auto* booster = reinterpret_cast<Booster*>(handle);
  booster->TrainOneIter(...);
  API_END();
}
```

The macros expand to:
- `API_BEGIN()`: `try {`
- `API_END()`: `} catch(...) { return LGBM_APIHandleException(...); } return 0;`

Error messages are stored in thread-local storage and retrieved via `LGBM_GetLastError()`.

**Sources:** [src/c_api.cpp:41-55](), [include/LightGBM/c_api.h:52-55]()

## Factory Pattern for Component Creation

LightGBM uses factory methods to instantiate polymorphic components based on string identifiers:

**Boosting creation**:
```cpp
Boosting::CreateBoosting(config_.boosting, filename, device_type, num_gpu)
```
Supports: `"gbdt"`, `"rf"` (Random Forest), `"dart"` (DART)

**Objective creation**:
```cpp
ObjectiveFunction::CreateObjectiveFunction(config_.objective, config_)
```
Supports: `"regression"`, `"binary"`, `"multiclass"`, `"lambdarank"`, etc.

**Metric creation**:
```cpp
Metric::CreateMetric(metric_type, config_)
```
Supports: `"rmse"`, `"auc"`, `"ndcg"`, `"binary_logloss"`, etc.

**Tree learner creation**:
```cpp
TreeLearner::CreateTreeLearner(config_.tree_learner, device_type, config_, boosting_on_gpu)
```
Supports: `"serial"`, `"feature"`, `"data"`, `"voting"`

This design allows runtime selection of algorithms and easy extension with new implementations.

**Sources:** [src/application/application.cpp:188-213](), [src/boosting/gbdt.cpp:207-231]()

## Key Design Principles

**Separation of concerns**: Clear boundaries between data preprocessing (Dataset), algorithm (GBDT), and evaluation (Metric)

**Configuration-driven**: Nearly all behavior controlled through `Config` object, making the system highly customizable

**Performance-first**: C++ core optimized for speed with minimal overhead, while language bindings provide convenience

**Extensibility**: Factory pattern and abstract base classes enable adding new objectives, metrics, and tree learners without modifying core code

**Thread safety by design**: C API carefully manages shared state to support concurrent prediction while maintaining training integrity

**Sources:** [src/boosting/gbdt.cpp:59-168](), [src/c_api.cpp:166-242]()

---

# Page: C API and GBDT Implementation

# C API and GBDT Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/LightGBM/boosting.h](include/LightGBM/boosting.h)
- [include/LightGBM/c_api.h](include/LightGBM/c_api.h)
- [src/application/application.cpp](src/application/application.cpp)
- [src/application/predictor.hpp](src/application/predictor.hpp)
- [src/boosting/gbdt.cpp](src/boosting/gbdt.cpp)
- [src/boosting/gbdt.h](src/boosting/gbdt.h)
- [src/c_api.cpp](src/c_api.cpp)

</details>



## Purpose and Scope

This page documents the C API layer and the core GBDT (Gradient Boosting Decision Tree) implementation that form the foundation of LightGBM. The C API provides a stable, language-agnostic interface for all language bindings (Python, R, etc.), while the GBDT class implements the core gradient boosting algorithm.

For configuration management, see [Configuration System](#2.2). For dataset handling, see [Dataset Management and I/O](#2.3). For Python package details, see [Python Package](#3).

---

## System Architecture Overview

The C API and GBDT implementation form a two-layer architecture where the C API provides thread-safe access to C++ objects through opaque handles, while GBDT orchestrates the training and prediction workflow.

### Overall Component Relationships

```mermaid
graph TB
    subgraph "Language Bindings Layer"
        PythonAPI["Python API<br/>lightgbm.basic"]
        RAPI["R API<br/>lgb.Booster.R"]
    end
    
    subgraph "C API Layer - src/c_api.cpp"
        CAPI_Dataset["LGBM_Dataset* Functions<br/>Dataset Creation & Management"]
        CAPI_Booster["LGBM_Booster* Functions<br/>Training & Prediction"]
        CAPI_FastConfig["LGBM_Fast* Functions<br/>Single-Row Prediction"]
        
        HandleSystem["Handle Management System<br/>Opaque Pointers"]
        ErrorHandler["Error Handling<br/>API_BEGIN/API_END Macros"]
        MutexSystem["Thread Safety<br/>UNIQUE_LOCK/SHARED_LOCK"]
    end
    
    subgraph "C++ Wrapper Classes - src/c_api.cpp"
        BoosterWrapper["Booster Class<br/>Wraps Boosting Interface"]
        SingleRowPredictor["SingleRowPredictor<br/>Fast Prediction State"]
        SingleRowPredictorInner["SingleRowPredictorInner<br/>Predictor Cache"]
    end
    
    subgraph "Core GBDT - src/boosting/gbdt.cpp"
        GBDT["GBDT Class<br/>Main Boosting Algorithm"]
        TreeLearner["TreeLearner<br/>Tree Construction"]
        ObjectiveFunction["ObjectiveFunction<br/>Gradient Computation"]
        ScoreUpdater["ScoreUpdater<br/>Score Tracking"]
        SampleStrategy["SampleStrategy<br/>Bagging Logic"]
    end
    
    subgraph "Supporting Components"
        Dataset["Dataset<br/>Training Data"]
        Config["Config<br/>Parameters"]
        Predictor["Predictor<br/>Batch Prediction"]
    end
    
    PythonAPI --> CAPI_Booster
    PythonAPI --> CAPI_Dataset
    RAPI --> CAPI_Booster
    RAPI --> CAPI_Dataset
    
    CAPI_Dataset --> HandleSystem
    CAPI_Booster --> HandleSystem
    CAPI_FastConfig --> HandleSystem
    
    CAPI_Booster --> BoosterWrapper
    CAPI_FastConfig --> SingleRowPredictor
    
    HandleSystem --> ErrorHandler
    HandleSystem --> MutexSystem
    
    BoosterWrapper --> GBDT
    BoosterWrapper --> Predictor
    SingleRowPredictor --> SingleRowPredictorInner
    SingleRowPredictorInner --> Predictor
    
    GBDT --> TreeLearner
    GBDT --> ObjectiveFunction
    GBDT --> ScoreUpdater
    GBDT --> SampleStrategy
    GBDT --> Dataset
    GBDT --> Config
```

**Sources:** [src/c_api.cpp:1-1000](), [src/boosting/gbdt.cpp:1-800](), [include/LightGBM/c_api.h:1-100]()

---

## C API Layer Architecture

### Handle Management System

The C API uses opaque pointer handles to provide a stable ABI (Application Binary Interface) that hides C++ implementation details from language bindings. Four primary handle types are exposed:

| Handle Type | C++ Type | Purpose |
|------------|----------|---------|
| `DatasetHandle` | `Dataset*` | Training/validation data management |
| `BoosterHandle` | `Booster*` | Model training and prediction |
| `FastConfigHandle` | `SingleRowPredictor*` | Optimized single-row prediction |
| `ByteBufferHandle` | `ByteBuffer*` | Serialized data transfer |

```mermaid
graph LR
    subgraph "C API Layer"
        DH["DatasetHandle<br/>(void*)"]
        BH["BoosterHandle<br/>(void*)"]
        FCH["FastConfigHandle<br/>(void*)"]
    end
    
    subgraph "C++ Wrapper Layer"
        Dataset["Dataset Object<br/>bin mappers, metadata"]
        BoosterObj["Booster Object<br/>wraps GBDT + config"]
        SRP["SingleRowPredictor<br/>cached predictor"]
    end
    
    subgraph "Core Implementation"
        DatasetCore["Dataset Class<br/>io/dataset.cpp"]
        GBDTCore["GBDT Class<br/>boosting/gbdt.cpp"]
        PredictorCore["Predictor Class<br/>application/predictor.hpp"]
    end
    
    DH -.opaque pointer.-> Dataset
    BH -.opaque pointer.-> BoosterObj
    FCH -.opaque pointer.-> SRP
    
    Dataset --> DatasetCore
    BoosterObj --> GBDTCore
    SRP --> PredictorCore
```

**Sources:** [include/LightGBM/c_api.h:30-33](), [src/c_api.cpp:166-205]()

### Error Handling Pattern

All C API functions use a consistent error handling pattern via macros that catch C++ exceptions and convert them to integer return codes:

```mermaid
graph TB
    Entry["C API Function Entry<br/>API_BEGIN macro"]
    TryBlock["Try Block<br/>C++ Operations"]
    Success["Return 0<br/>Success"]
    CatchStd["Catch std::exception<br/>LGBM_APIHandleException"]
    CatchStr["Catch std::string<br/>LGBM_APIHandleException"]
    CatchAll["Catch ...<br/>unknown exception"]
    SetError["LGBM_SetLastError<br/>Store error message"]
    ReturnError["Return -1<br/>Error"]
    
    Entry --> TryBlock
    TryBlock -->|no exception| Success
    TryBlock -->|exception| CatchStd
    TryBlock -->|exception| CatchStr
    TryBlock -->|exception| CatchAll
    CatchStd --> SetError
    CatchStr --> SetError
    CatchAll --> SetError
    SetError --> ReturnError
```

The macros are defined as:
- `API_BEGIN()` - Starts a try block
- `API_END()` - Catches exceptions, sets last error, returns -1 on failure or 0 on success

**Sources:** [src/c_api.cpp:41-55]()

### Thread Safety Mechanisms

The C API implements thread safety using shared mutexes from the `yamc` library, supporting both exclusive and shared access patterns:

| Lock Type | Macro | Use Case |
|-----------|-------|----------|
| Exclusive Lock | `UNIQUE_LOCK(mtx)` | Modifying operations (training, parameter updates) |
| Shared Lock | `SHARED_LOCK(mtx)` | Read-only operations (prediction, model queries) |

```mermaid
graph TB
    subgraph "Write Operations"
        Train["LGBM_BoosterUpdateOneIter"]
        Reset["LGBM_BoosterResetParameter"]
        AddValid["LGBM_BoosterAddValidData"]
    end
    
    subgraph "Read Operations"
        Predict["LGBM_BoosterPredictForMat"]
        GetEval["LGBM_BoosterGetEval"]
        SaveModel["LGBM_BoosterSaveModel"]
    end
    
    subgraph "Booster Object"
        Mutex["yamc::alternate::shared_mutex<br/>booster_mutex_"]
        GBDTObj["GBDT boosting_<br/>models, config, scores"]
    end
    
    Train -->|UNIQUE_LOCK| Mutex
    Reset -->|UNIQUE_LOCK| Mutex
    AddValid -->|UNIQUE_LOCK| Mutex
    
    Predict -->|SHARED_LOCK| Mutex
    GetEval -->|SHARED_LOCK| Mutex
    SaveModel -->|SHARED_LOCK| Mutex
    
    Mutex --> GBDTObj
```

**Sources:** [src/c_api.cpp:57-61](), [src/c_api.cpp:166-205](), [src/c_api.cpp:413-416]()

---

## Booster Wrapper Class

The `Booster` class in `src/c_api.cpp` is a C++ wrapper that bridges the C API and the core GBDT implementation. It manages lifecycle, coordinates components, and enforces thread safety.

### Booster Class Structure

```mermaid
graph TB
    subgraph "Booster Class Components"
        BoosterObj["Booster Object<br/>src/c_api.cpp:166"]
        
        TrainData["train_data_<br/>const Dataset*"]
        BoostingPtr["boosting_<br/>unique_ptr&lt;Boosting&gt;"]
        ConfigPtr["config_<br/>unique_ptr&lt;Config&gt;"]
        ObjFunc["objective_fun_<br/>unique_ptr&lt;ObjectiveFunction&gt;"]
        TrainMetrics["train_metric_<br/>vector&lt;unique_ptr&lt;Metric&gt;&gt;"]
        ValidMetrics["valid_metrics_<br/>vector&lt;vector&lt;unique_ptr&lt;Metric&gt;&gt;&gt;"]
        SingleRowPred["single_row_predictor_<br/>array[4]"]
        Mutex["mutex_<br/>shared_mutex"]
    end
    
    subgraph "Core GBDT"
        GBDT["GBDT Class<br/>boosting/gbdt.cpp"]
    end
    
    BoosterObj --> TrainData
    BoosterObj --> BoostingPtr
    BoosterObj --> ConfigPtr
    BoosterObj --> ObjFunc
    BoosterObj --> TrainMetrics
    BoosterObj --> ValidMetrics
    BoosterObj --> SingleRowPred
    BoosterObj --> Mutex
    
    BoostingPtr --> GBDT
```

**Sources:** [src/c_api.cpp:166-205](), [src/c_api.cpp:882-893]()

### Booster Initialization Workflow

```mermaid
sequenceDiagram
    participant API as C API Function
    participant Booster as Booster Constructor
    participant Config as Config::Str2Map
    participant GBDT as GBDT::Init
    participant TreeLearner as TreeLearner
    participant Objective as ObjectiveFunction
    
    API->>Booster: new Booster(train_data, parameters)
    Booster->>Config: Parse parameters string
    Config-->>Booster: param map
    Booster->>Booster: CreateObjectiveAndMetrics()
    Booster->>Objective: CreateObjectiveFunction(config.objective)
    Objective-->>Booster: objective_fun_
    Booster->>Booster: Create metrics
    Booster->>GBDT: CreateBoosting(config.boosting)
    GBDT-->>Booster: boosting_ pointer
    Booster->>GBDT: Init(config, train_data, objective, metrics)
    GBDT->>TreeLearner: CreateTreeLearner(config.tree_learner)
    GBDT->>TreeLearner: Init(train_data)
    GBDT->>GBDT: Initialize score updaters
    GBDT-->>Booster: Initialized
    Booster-->>API: Booster handle
```

**Sources:** [src/c_api.cpp:172-197](), [src/c_api.cpp:207-231]()

---

## GBDT Core Algorithm Implementation

The `GBDT` class implements the core gradient boosting algorithm, coordinating tree learning, gradient computation, score updates, and early stopping.

### GBDT Class Architecture

```mermaid
graph TB
    subgraph "GBDT Class - gbdt.h"
        GBDTObj["GBDT Object"]
        
        Config["config_<br/>unique_ptr&lt;Config&gt;"]
        TrainData["train_data_<br/>const Dataset*"]
        TreeLearner["tree_learner_<br/>unique_ptr&lt;TreeLearner&gt;"]
        ObjectiveFn["objective_function_<br/>const ObjectiveFunction*"]
        TrainScoreUpd["train_score_updater_<br/>unique_ptr&lt;ScoreUpdater&gt;"]
        ValidScoreUpd["valid_score_updater_<br/>vector&lt;unique_ptr&lt;ScoreUpdater&gt;&gt;"]
        Models["models_<br/>vector&lt;unique_ptr&lt;Tree&gt;&gt;"]
        Gradients["gradients_<br/>vector&lt;score_t&gt;"]
        Hessians["hessians_<br/>vector&lt;score_t&gt;"]
        SampleStrat["data_sample_strategy_<br/>unique_ptr&lt;SampleStrategy&gt;"]
    end
    
    GBDTObj --> Config
    GBDTObj --> TrainData
    GBDTObj --> TreeLearner
    GBDTObj --> ObjectiveFn
    GBDTObj --> TrainScoreUpd
    GBDTObj --> ValidScoreUpd
    GBDTObj --> Models
    GBDTObj --> Gradients
    GBDTObj --> Hessians
    GBDTObj --> SampleStrat
```

**Sources:** [src/boosting/gbdt.h:472-621]()

### GBDT Training Iteration Workflow

```mermaid
sequenceDiagram
    participant API as C API
    participant Booster as Booster::TrainOneIter
    participant GBDT as GBDT::TrainOneIter
    participant Objective as ObjectiveFunction
    participant Sample as SampleStrategy
    participant TreeLearn as TreeLearner
    participant ScoreUpd as ScoreUpdater
    
    API->>Booster: LGBM_BoosterUpdateOneIter()
    Booster->>GBDT: TrainOneIter(nullptr, nullptr)
    
    GBDT->>GBDT: BoostFromAverage(class_id)
    Note over GBDT: Initialize score if first iteration
    
    GBDT->>GBDT: Boosting()
    GBDT->>Objective: GetGradients(scores)
    Objective-->>GBDT: gradients, hessians
    
    GBDT->>Sample: Bagging(iter, gradients, hessians)
    Sample-->>GBDT: bag_data_indices
    
    loop For each tree in iteration
        GBDT->>TreeLearn: Train(gradients, hessians)
        TreeLearn-->>GBDT: new_tree
        
        GBDT->>GBDT: RenewTreeOutput(tree)
        GBDT->>GBDT: Shrinkage(learning_rate)
        
        GBDT->>GBDT: UpdateScore(tree, cur_tree_id)
        GBDT->>ScoreUpd: AddScore(tree, cur_tree_id)
        
        GBDT->>GBDT: Add tree to models_
    end
    
    GBDT->>GBDT: iter_++
    GBDT-->>Booster: continue/stop
    Booster-->>API: 0 (success)
```

**Sources:** [src/boosting/gbdt.cpp:352-460](), [src/boosting/gbdt.cpp:228-243]()

### Key GBDT Methods and Responsibilities

| Method | Responsibility | Source Lines |
|--------|---------------|--------------|
| `Init()` | Initialize boosting, create tree learner, allocate buffers | [gbdt.cpp:59-168]() |
| `Boosting()` | Compute gradients/hessians from objective function | [gbdt.cpp:228-243]() |
| `TrainOneIter()` | Main training loop: gradient computation, bagging, tree training | [gbdt.cpp:352-460]() |
| `UpdateScore()` | Update training/validation scores after tree is trained | [gbdt.cpp:501-530]() |
| `BoostFromAverage()` | Initialize model with label average (if configured) | [gbdt.cpp:327-350]() |
| `EvalAndCheckEarlyStopping()` | Evaluate metrics and check early stopping criteria | [gbdt.cpp:482-499]() |
| `RefitTree()` | Refit tree leaves given leaf predictions | [gbdt.cpp:266-304]() |

**Sources:** [src/boosting/gbdt.cpp:59-800](), [src/boosting/gbdt.h:1-625]()

---

## Prediction System

LightGBM provides multiple prediction modes through both batch and single-row interfaces, each optimized for different use cases.

### Prediction Architecture

```mermaid
graph TB
    subgraph "C API Prediction Functions"
        PredForMat["LGBM_BoosterPredictForMat<br/>Batch dense matrix"]
        PredForCSR["LGBM_BoosterPredictForCSR<br/>Batch sparse CSR"]
        PredForFile["LGBM_BoosterPredictForFile<br/>File-based prediction"]
        PredSingleRow["LGBM_BoosterPredictForMatSingleRow<br/>Single row (deprecated)"]
        FastPred["LGBM_BoosterPredictForMatSingleRowFast<br/>Fast single row"]
    end
    
    subgraph "Booster Methods"
        CreatePredictor["CreatePredictor<br/>Build Predictor object"]
        Predict["Predict<br/>Batch prediction loop"]
        PredictSingleRowMethod["PredictSingleRow<br/>Using cached predictor"]
        InitSingleRowPredictor["InitSingleRowPredictor<br/>Create SingleRowPredictor"]
    end
    
    subgraph "Prediction Objects"
        PredictorObj["Predictor<br/>application/predictor.hpp"]
        SRP["SingleRowPredictor<br/>Cached state"]
        SRPI["SingleRowPredictorInner<br/>Predictor + config"]
    end
    
    subgraph "Core Prediction"
        GBDTPred["GBDT::PredictRaw/Predict<br/>Tree traversal"]
    end
    
    PredForMat --> CreatePredictor
    PredForCSR --> CreatePredictor
    PredForFile --> CreatePredictor
    PredSingleRow --> PredictSingleRowMethod
    FastPred --> InitSingleRowPredictor
    
    CreatePredictor --> PredictorObj
    Predict --> PredictorObj
    PredictSingleRowMethod --> SRPI
    InitSingleRowPredictor --> SRP
    
    PredictorObj --> GBDTPred
    SRP --> SRPI
    SRPI --> PredictorObj
```

**Sources:** [src/c_api.cpp:470-518](), [src/c_api.cpp:120-164]()

### Prediction Types and Constants

The C API supports four prediction modes defined as constants:

| Constant | Value | Purpose |
|----------|-------|---------|
| `C_API_PREDICT_NORMAL` | 0 | Normal prediction with transform (default) |
| `C_API_PREDICT_RAW_SCORE` | 1 | Raw score without transform |
| `C_API_PREDICT_LEAF_INDEX` | 2 | Return leaf indices instead of scores |
| `C_API_PREDICT_CONTRIB` | 3 | Return SHAP feature contributions |

**Sources:** [include/LightGBM/c_api.h:40-43]()

### Fast Single-Row Prediction

The `SingleRowPredictor` and `SingleRowPredictorInner` classes optimize single-row prediction by caching the predictor configuration and avoiding repeated initialization:

```mermaid
graph TB
    subgraph "SingleRowPredictor - src/c_api.cpp:120"
        SRP["SingleRowPredictor"]
        Config["config<br/>Config object"]
        DataType["data_type<br/>int (float32/float64)"]
        NumCols["num_cols<br/>int32_t"]
        Inner["single_row_predictor_inner<br/>SingleRowPredictorInner"]
        BoosterMutex["booster_mutex<br/>shared_mutex*"]
        SRPMutex["single_row_predictor_mutex<br/>shared_mutex"]
    end
    
    subgraph "SingleRowPredictorInner - src/c_api.cpp:66"
        SRPI["SingleRowPredictorInner"]
        PredictFunc["predict_function<br/>PredictFunction"]
        NumPredRow["num_pred_in_one_row<br/>int64_t"]
        PredictorPtr["predictor_<br/>unique_ptr&lt;Predictor&gt;"]
        EarlyStop["early_stop_<br/>bool"]
    end
    
    SRP --> Config
    SRP --> DataType
    SRP --> NumCols
    SRP --> Inner
    SRP --> BoosterMutex
    SRP --> SRPMutex
    
    Inner --> PredictFunc
    Inner --> NumPredRow
    Inner --> PredictorPtr
    Inner --> EarlyStop
```

The workflow for fast prediction:

1. **Initialization** (`LGBM_BoosterPredictForMatSingleRowFastInit`): Create and cache `SingleRowPredictor` with prediction configuration
2. **Prediction** (`LGBM_BoosterPredictForMatSingleRowFast`): Use cached predictor with thread-safe access via mutex
3. **Cleanup** (`LGBM_FastConfigFree`): Free the predictor when done

**Sources:** [src/c_api.cpp:66-110](), [src/c_api.cpp:120-164]()

---

## Training Configuration Management

The `Booster` class enforces strict rules about which parameters can be changed after dataset construction, preventing inconsistencies between configuration and data preparation.

### Parameter Change Restrictions

```mermaid
graph TB
    subgraph "Dataset-Locked Parameters"
        DataSeed["data_random_seed"]
        MaxBin["max_bin<br/>max_bin_by_feature"]
        BinSample["bin_construct_sample_cnt"]
        MinDataBin["min_data_in_bin"]
        UseMissing["use_missing<br/>zero_as_missing"]
        CatFeature["categorical_feature"]
        FeatureFilter["feature_pre_filter"]
        Sparse["is_enable_sparse"]
        PrePartition["pre_partition"]
        Bundle["enable_bundle"]
        FileFormat["header, two_round"]
        Columns["label_column<br/>weight_column<br/>group_column<br/>ignore_column"]
        ForcedBins["forcedbins_filename"]
        LinearTree["linear_tree"]
        FloatParser["precise_float_parser"]
    end
    
    subgraph "Training-Locked Parameters"
        NumClass["num_class"]
        Boosting["boosting type"]
        Metric["metric"]
    end
    
    subgraph "Changeable Parameters"
        NumThreads["num_threads"]
        LearningRate["learning_rate"]
        TreeParams["Tree structure params<br/>(within limits)"]
    end
    
    Dataset["Dataset Construction"] -.locks.-> DataSeed
    Dataset -.locks.-> MaxBin
    Dataset -.locks.-> CatFeature
    
    Training["Training Start"] -.locks.-> NumClass
    Training -.locks.-> Boosting
    Training -.locks.-> Metric
    
    AnyTime["Any Time"] -.can change.-> NumThreads
    AnyTime -.can change.-> LearningRate
```

**Sources:** [src/c_api.cpp:244-357]()

### CheckDatasetResetConfig Method

The `Booster::CheckDatasetResetConfig` static method validates parameter changes:

```mermaid
sequenceDiagram
    participant API as LGBM_BoosterResetParameter
    participant Booster as Booster::ResetConfig
    participant Check as CheckDatasetResetConfig
    
    API->>Booster: ResetConfig(parameters)
    Booster->>Check: CheckDatasetResetConfig(old_config, new_param)
    
    loop For each restricted parameter
        Check->>Check: Compare old vs new value
        alt Parameter changed
            Check->>Check: Log::Fatal (abort)
        end
    end
    
    Check-->>Booster: Validation passed
    Booster->>Booster: Update config_
    Booster->>Booster: OMP_SET_NUM_THREADS
    
    alt Objective changed
        Booster->>Booster: CreateObjectiveFunction
        Booster->>Booster: ResetTrainingData
    end
    
    Booster->>Booster: boosting_->ResetConfig
    Booster-->>API: Success
```

**Sources:** [src/c_api.cpp:244-357](), [src/c_api.cpp:359-395]()

---

## Score Management and Updates

The `ScoreUpdater` class tracks prediction scores for training and validation data throughout the boosting process, enabling efficient incremental updates.

### ScoreUpdater Architecture

```mermaid
graph TB
    subgraph "Training Score Management"
        TrainScoreUpd["train_score_updater_<br/>unique_ptr&lt;ScoreUpdater&gt;"]
        TrainScores["score_<br/>vector&lt;double&gt;<br/>size: num_data * num_tree_per_iter"]
    end
    
    subgraph "Validation Score Management"
        ValidScoreUpd["valid_score_updater_<br/>vector&lt;unique_ptr&lt;ScoreUpdater&gt;&gt;"]
        ValidScores["Each ScoreUpdater has:<br/>score_ vector for that dataset"]
    end
    
    subgraph "Score Update Flow"
        NewTree["New Tree Trained"]
        AddScore["ScoreUpdater::AddScore(tree)"]
        UpdateScores["Update score_ buffer"]
    end
    
    NewTree --> AddScore
    AddScore --> UpdateScores
    UpdateScores --> TrainScores
    UpdateScores --> ValidScores
```

**Sources:** [src/boosting/gbdt.h:532-539](), [src/boosting/gbdt.cpp:501-530]()

### UpdateScore Method Workflow

```mermaid
sequenceDiagram
    participant GBDT as GBDT::UpdateScore
    participant TrainUpd as train_score_updater_
    participant ValidUpd as valid_score_updater_
    participant Sample as SampleStrategy
    
    GBDT->>GBDT: Tree trained and shrunk
    
    alt Using full dataset (no bagging subset)
        GBDT->>TrainUpd: AddScore(tree_learner, tree, cur_tree_id)
        Note over TrainUpd: Update all in-bag samples
        
        GBDT->>Sample: Get bag_data_cnt
        alt Has out-of-bag samples
            GBDT->>TrainUpd: AddScore(tree, oob_indices, num_oob, cur_tree_id)
            Note over TrainUpd: Update out-of-bag samples
        end
    else Using bagging subset
        GBDT->>TrainUpd: AddScore(tree, cur_tree_id)
        Note over TrainUpd: Update all training samples
    end
    
    loop For each validation dataset
        GBDT->>ValidUpd: AddScore(tree, cur_tree_id)
        Note over ValidUpd: Update validation scores
    end
```

**Sources:** [src/boosting/gbdt.cpp:501-530]()

---

## Gradient Buffer Management

GBDT maintains separate gradient and hessian buffers that are sized based on the number of data points and trees per iteration. The memory layout and pointer management varies between CPU and GPU execution.

### Gradient Buffer Structure

```mermaid
graph LR
    subgraph "CPU Mode"
        GradCPU["gradients_<br/>vector&lt;score_t&gt;<br/>size: num_data * num_tree_per_iter"]
        HessCPU["hessians_<br/>vector&lt;score_t&gt;<br/>size: num_data * num_tree_per_iter"]
        GradPtrCPU["gradients_pointer_<br/>= gradients_.data()"]
        HessPtrCPU["hessians_pointer_<br/>= hessians_.data()"]
    end
    
    subgraph "GPU Mode (CUDA)"
        GradGPU["cuda_gradients_<br/>CUDAVector&lt;score_t&gt;"]
        HessGPU["cuda_hessians_<br/>CUDAVector&lt;score_t&gt;"]
        GradPtrGPU["gradients_pointer_<br/>= cuda_gradients_.RawData()"]
        HessPtrGPU["hessians_pointer_<br/>= cuda_hessians_.RawData()"]
    end
    
    GradCPU --> GradPtrCPU
    HessCPU --> HessPtrCPU
    GradGPU --> GradPtrGPU
    HessGPU --> HessPtrGPU
```

**Sources:** [src/boosting/gbdt.h:563-589]()

### ResetGradientBuffers Method

The `ResetGradientBuffers()` method is called when sample strategy changes to ensure proper buffer sizing:

```mermaid
sequenceDiagram
    participant GBDT as GBDT
    participant Sample as data_sample_strategy_
    
    GBDT->>Sample: Get bag_data_cnt
    GBDT->>Sample: Get is_use_subset
    
    alt Bagging with subset enabled
        GBDT->>GBDT: Allocate buffers for bag_data_cnt
    else Full dataset or no bagging
        GBDT->>GBDT: Allocate buffers for num_data_
    end
    
    alt GPU boosting enabled
        GBDT->>GBDT: cuda_gradients_.Resize(total_size)
        GBDT->>GBDT: cuda_hessians_.Resize(total_size)
        GBDT->>GBDT: gradients_pointer_ = cuda_gradients_.RawData()
        GBDT->>GBDT: hessians_pointer_ = cuda_hessians_.RawData()
    else CPU boosting
        GBDT->>GBDT: gradients_.resize(total_size)
        GBDT->>GBDT: hessians_.resize(total_size)
        GBDT->>GBDT: gradients_pointer_ = gradients_.data()
        GBDT->>GBDT: hessians_pointer_ = hessians_.data()
    end
```

**Sources:** [src/boosting/gbdt.cpp:1-800]() (implementation in gbdt.cpp)

---

## API Function Categories

The C API is organized into several functional categories, each serving specific purposes in the LightGBM workflow.

### C API Function Categories

| Category | Function Prefix | Purpose | Example Functions |
|----------|----------------|---------|-------------------|
| Dataset Creation | `LGBM_Dataset*` | Create and manage datasets | `LGBM_DatasetCreateFromMat`, `LGBM_DatasetCreateFromCSR` |
| Dataset Streaming | `LGBM_DatasetPush*` | Stream data into dataset | `LGBM_DatasetPushRows`, `LGBM_DatasetPushRowsByCSR` |
| Dataset Properties | `LGBM_Dataset*` | Get/set dataset metadata | `LGBM_DatasetSetField`, `LGBM_DatasetGetField` |
| Booster Creation | `LGBM_BoosterCreate*` | Create booster from dataset or file | `LGBM_BoosterCreate`, `LGBM_BoosterCreateFromModelfile` |
| Training | `LGBM_Booster*` | Train and update model | `LGBM_BoosterUpdateOneIter`, `LGBM_BoosterRollbackOneIter` |
| Prediction (Batch) | `LGBM_BoosterPredictFor*` | Batch prediction on multiple formats | `LGBM_BoosterPredictForMat`, `LGBM_BoosterPredictForCSR` |
| Prediction (Fast) | `LGBM_BoosterPredictFor*Fast*` | Optimized single-row prediction | `LGBM_BoosterPredictForMatSingleRowFast` |
| Model I/O | `LGBM_Booster*` | Save and load models | `LGBM_BoosterSaveModel`, `LGBM_BoosterLoadModelFromString` |
| Model Inspection | `LGBM_Booster*` | Query model properties | `LGBM_BoosterGetNumFeature`, `LGBM_BoosterGetEval` |
| Utilities | `LGBM_*` | Helper functions | `LGBM_GetLastError`, `LGBM_RegisterLogCallback` |

**Sources:** [include/LightGBM/c_api.h:1-1200]()

### Dataset API Pattern

```mermaid
sequenceDiagram
    participant User as Language Binding
    participant API as C API
    participant Loader as DatasetLoader
    participant Dataset as Dataset Object
    
    User->>API: LGBM_DatasetCreateFromMat(data, params)
    API->>API: API_BEGIN
    API->>Loader: Create DatasetLoader(config)
    API->>Loader: LoadFromMemory(data, nrow, ncol)
    Loader->>Dataset: Create Dataset
    Loader->>Dataset: PushData (binning)
    Loader->>Dataset: FinishLoad
    Dataset-->>Loader: Initialized dataset
    Loader-->>API: Dataset*
    API->>API: Cast to DatasetHandle
    API->>API: API_END (return 0)
    API-->>User: DatasetHandle
```

**Sources:** [src/c_api.cpp:2100-2300]() (approximate location of dataset functions)

---

## Error Propagation

The C API uses a thread-local error message storage mechanism to communicate detailed error information back to language bindings.

### Error Handling Flow

```mermaid
graph TB
    Start["C++ Exception Thrown<br/>(std::exception or string)"]
    Catch["Caught by API_END Macro"]
    Handler["LGBM_APIHandleException(ex)"]
    SetLast["LGBM_SetLastError(ex.what())"]
    Store["Store in thread_local<br/>LastErrorMsg()"]
    Return["Return -1 to caller"]
    Check["Language binding checks<br/>return code"]
    GetError["LGBM_GetLastError()"]
    Raise["Raise language-specific exception"]
    
    Start --> Catch
    Catch --> Handler
    Handler --> SetLast
    SetLast --> Store
    Store --> Return
    Return --> Check
    Check -->|return code == -1| GetError
    GetError --> Raise
```

**Sources:** [src/c_api.cpp:41-55](), implementation in c_api.cpp

The `LastErrorMsg()` function returns a static thread-local string that persists the last error message:

```cpp
static std::string& LastErrorMsg() {
  static thread_local std::string last_error;
  return last_error;
}

void LGBM_SetLastError(const char* msg) {
  LastErrorMsg() = msg;
}

const char* LGBM_GetLastError() {
  return LastErrorMsg().c_str();
}
```

This pattern ensures that:
1. Error messages are thread-safe
2. Each thread maintains its own error state
3. Language bindings can retrieve detailed error information after any API call fails

**Sources:** [src/c_api.cpp:1-100]() (approximate location in file)

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Parameters.rst](docs/Parameters.rst)
- [include/LightGBM/config.h](include/LightGBM/config.h)
- [src/io/config.cpp](src/io/config.cpp)
- [src/io/config_auto.cpp](src/io/config_auto.cpp)

</details>



## Purpose and Scope

The Configuration System manages approximately 1200 parameters that control all aspects of LightGBM's behavior, from core training algorithms to I/O operations. This document describes the parameter definition infrastructure, parsing mechanisms, alias resolution, validation logic, and the auto-generation pipeline that maintains consistency across the C++ core and language bindings.

For information about the Dataset parameters specifically, see [Dataset Management and I/O](#2.3). For information about how Python and R packages expose these parameters, see [Python Package](#3) and [R Package](#4).

---

## System Architecture

The Configuration System is built on three primary components working together to provide a unified parameter management interface:

**Diagram: Configuration System Architecture**

```mermaid
graph TB
    subgraph "Parameter Definition Source"
        ConfigH["config.h<br/>~1200 parameter definitions<br/>with annotations"]
    end
    
    subgraph "Auto-Generation Pipeline"
        ParamGen[".ci/parameter-generator.py<br/>Python script"]
        ConfigH --> ParamGen
        ParamGen --> ConfigAuto["config_auto.cpp<br/>Generated code"]
        ParamGen --> ParamsRst["Parameters.rst<br/>Generated docs"]
    end
    
    subgraph "Runtime Components"
        ConfigStruct["Config struct<br/>Member variables"]
        ConfigCpp["config.cpp<br/>Manual parsing logic"]
        
        ConfigH -.defines.-> ConfigStruct
        ConfigAuto -.implements.-> ConfigStruct
        ConfigCpp -.implements.-> ConfigStruct
    end
    
    subgraph "User Input Flow"
        UserParams["User Parameters<br/>string/map"]
        Str2Map["Config::Str2Map()"]
        KV2Map["Config::KV2Map()"]
        KeepFirst["Config::KeepFirstValues()"]
        SetVerbosity["Config::SetVerbosity()"]
        AliasTransform["ParameterAlias::KeyAliasTransform()"]
        
        UserParams --> Str2Map
        Str2Map --> KV2Map
        KV2Map --> SetVerbosity
        SetVerbosity --> KeepFirst
        KeepFirst --> AliasTransform
    end
    
    subgraph "Config Object Construction"
        GetMembers["Config::GetMembersFromString()"]
        CheckConflict["Config::CheckParamConflict()"]
        ConfigInstance["Config instance<br/>Ready for use"]
        
        AliasTransform --> GetMembers
        ConfigAuto -.provides.-> GetMembers
        GetMembers --> CheckConflict
        ConfigCpp -.provides.-> CheckConflict
        CheckConflict --> ConfigInstance
    end
```

**Sources:**
- [include/LightGBM/config.h:1-1310]()
- [src/io/config.cpp:1-519]()
- [src/io/config_auto.cpp:1-1096]()

---

## Parameter Definition System

Parameters are defined in [include/LightGBM/config.h]() using a structured comment-based annotation system that drives auto-generation.

### Annotation Tags

| Tag | Purpose | Example |
|-----|---------|---------|
| `// type = enum` | Specifies enumerated parameter | `options = cpu, gpu, cuda` |
| `// default = value` | Sets default value | `default = 0.1` |
| `// alias = name1, name2` | Defines parameter aliases | `alias = shrinkage_rate, eta` |
| `// check = constraint` | Validation constraint | `check = >0.0` |
| `// desc = description` | Single-line description | `desc = shrinkage rate` |
| `// descl2 = description` | Extended description | `descl2 = used in dart mode` |
| `// [no-save]` | Exclude from model serialization | CLI-only parameters |
| `// [no-automatically-extract]` | Requires custom parsing logic | Complex types |

**Diagram: Parameter Definition Structure**

```mermaid
graph LR
    subgraph "config.h Definition"
        Comment["// alias = learning_rate, eta<br/>// check = >0.0<br/>// desc = shrinkage rate"]
        Member["double learning_rate = 0.1;"]
        Comment --> Member
    end
    
    subgraph "Auto-Generated Components"
        AliasTable["alias_table()<br/>shrinkage_rate → learning_rate<br/>eta → learning_rate"]
        ParamSet["parameter_set()<br/>learning_rate"]
        ParamTypes["ParameterTypes()<br/>learning_rate: double"]
        GetMembers["GetMembersFromString()<br/>GetDouble(params, learning_rate, &learning_rate)"]
        SaveMembers["SaveMembersToString()<br/>learning_rate: 0.1"]
        Param2Alias["parameter2aliases()<br/>learning_rate: [shrinkage_rate, eta]"]
    end
    
    Member -.generates.-> AliasTable
    Member -.generates.-> ParamSet
    Member -.generates.-> ParamTypes
    Member -.generates.-> GetMembers
    Member -.generates.-> SaveMembers
    Member -.generates.-> Param2Alias
```

**Sources:**
- [include/LightGBM/config.h:1-15]()
- [include/LightGBM/config.h:200-211]() (learning_rate example)
- [src/io/config_auto.cpp:16-187]() (alias_table)
- [src/io/config_auto.cpp:189-334]() (parameter_set)

### Parameter Categories

The configuration is organized into hierarchical sections using `#pragma region` directives:

| Region | Line Range | Parameter Count | Purpose |
|--------|------------|-----------------|---------|
| Core Parameters | [include/LightGBM/config.h:107-273]() | ~15 | Task, objective, boosting type, basic settings |
| Learning Control | [include/LightGBM/config.h:275-653]() | ~70 | Tree structure, regularization, sampling |
| IO / Dataset | [include/LightGBM/config.h:656-816]() | ~25 | Data loading, binning, missing values |
| Predict Parameters | [include/LightGBM/config.h:820-899]() | ~10 | Prediction behavior control |
| Objective Parameters | [include/LightGBM/config.h:901-1036]() | ~20 | Objective-specific settings |
| Metric Parameters | [include/LightGBM/config.h:1038-1085]() | ~8 | Evaluation metrics |
| Network Parameters | [include/LightGBM/config.h:1087-1136]() | ~7 | Distributed learning |
| GPU Parameters | [include/LightGBM/config.h:1138-1183]() | ~6 | GPU device configuration |

**Sources:**
- [include/LightGBM/config.h:104-273]()
- [include/LightGBM/config.h:275-653]()

---

## Alias Resolution System

LightGBM maintains extensive parameter aliases for compatibility across different frameworks (XGBoost, scikit-learn) and naming conventions.

### Alias Table Structure

The `alias_table()` function at [src/io/config_auto.cpp:16-187]() provides a mapping from every alias to its canonical parameter name:

```
shrinkage_rate → learning_rate
eta → learning_rate
num_tree → num_iterations
n_estimators → num_iterations
subsample → bagging_fraction
```

### Alias Priority Rules

When multiple parameter names/aliases are provided, resolution follows these rules as documented in [docs/Parameters.rst:18-65]():

1. **Primary parameter name** always takes precedence over aliases
2. **First alias** in the internal alias list takes precedence over others
3. Warnings are issued for ignored duplicate values

The `ParameterAlias::KeyAliasTransform()` function performs the transformation, called by [src/io/config.cpp:101]().

**Diagram: Alias Resolution Flow**

```mermaid
graph TB
    Input["User Input<br/>{eta: 0.07, shrinkage_rate: 0.12}"]
    
    AliasTable["alias_table()<br/>eta → learning_rate<br/>shrinkage_rate → learning_rate"]
    
    Transform["KeyAliasTransform()"]
    
    Resolution["Resolution Logic<br/>Check if learning_rate exists<br/>Check priority of aliases"]
    
    Warning["Log::Warning<br/>shrinkage_rate will be ignored"]
    
    Output["Resolved Parameters<br/>{learning_rate: 0.07}"]
    
    Input --> Transform
    Transform --> AliasTable
    AliasTable --> Resolution
    Resolution --> Warning
    Resolution --> Output
```

**Sources:**
- [src/io/config.cpp:78-103]()
- [src/io/config_auto.cpp:16-187]()
- [docs/Parameters.rst:34-65]()

---

## Parsing and Validation Workflow

### Parsing Pipeline

The `Config::Set()` method at [src/io/config.cpp:263-314]() orchestrates the entire parsing process:

**Diagram: Parameter Parsing Workflow**

```mermaid
graph TB
    Start["Config::Set(params)"]
    
    GenSeeds["Generate derived seeds<br/>from master seed<br/>[config.cpp:265-274]"]
    
    GetTask["GetTaskType()<br/>Parse task enum<br/>[config.cpp:276]"]
    
    GetBoost["GetBoostingType()<br/>Parse boosting enum<br/>[config.cpp:277]"]
    
    GetStrategy["GetDataSampleStrategy()<br/>[config.cpp:278]"]
    
    GetObj["GetObjectiveType()<br/>Parse objective<br/>[config.cpp:279]"]
    
    GetMetric["GetMetricType()<br/>Parse metrics<br/>[config.cpp:280]"]
    
    GetDevice["GetDeviceType()<br/>[config.cpp:281-284]"]
    
    GetTree["GetTreeLearnerType()<br/>[config.cpp:285]"]
    
    GetMembers["GetMembersFromString()<br/>Parse all parameters<br/>[config_auto.cpp:336-679]"]
    
    GetAuc["GetAucMuWeights()<br/>[config.cpp:289]"]
    
    GetInteraction["GetInteractionConstraints()<br/>[config.cpp:291]"]
    
    ValidSort["Sort eval_at<br/>[config.cpp:294]"]
    
    ValidFilter["Filter validation sets<br/>[config.cpp:296-305]"]
    
    CheckConflict["CheckParamConflict()<br/>Validate parameter combinations<br/>[config.cpp:313]"]
    
    Complete["Config Ready"]
    
    Start --> GenSeeds
    GenSeeds --> GetTask
    GetTask --> GetBoost
    GetBoost --> GetStrategy
    GetStrategy --> GetObj
    GetObj --> GetMetric
    GetMetric --> GetDevice
    GetDevice --> GetTree
    GetTree --> GetMembers
    GetMembers --> GetAuc
    GetAuc --> GetInteraction
    GetInteraction --> ValidSort
    ValidSort --> ValidFilter
    ValidFilter --> CheckConflict
    CheckConflict --> Complete
```

**Sources:**
- [src/io/config.cpp:263-314]()
- [src/io/config_auto.cpp:336-679]()

### Type-Specific Parsing

The auto-generated `GetMembersFromString()` function at [src/io/config_auto.cpp:336-679]() uses type-specific helper methods:

| Type | Helper Function | Example Parameter |
|------|----------------|-------------------|
| `int` | `Config::GetInt()` | `num_iterations`, `num_leaves` |
| `double` | `Config::GetDouble()` | `learning_rate`, `lambda_l1` |
| `bool` | `Config::GetBool()` | `deterministic`, `linear_tree` |
| `string` | `Config::GetString()` | `objective`, `tree_learner` |
| `vector<int>` | `Common::StringToArray<int>()` | `monotone_constraints` |
| `vector<double>` | `Common::StringToArray<double>()` | `feature_contri` |
| `vector<string>` | `Common::Split()` | `valid`, `metric` |

Each parsed parameter includes validation via `CHECK_*` macros. For example, at [src/io/config_auto.cpp:345-352]():

```cpp
GetInt(params, "num_iterations", &num_iterations);
CHECK_GE(num_iterations, 0);

GetDouble(params, "learning_rate", &learning_rate);
CHECK_GT(learning_rate, 0.0);

GetInt(params, "num_leaves", &num_leaves);
CHECK_GT(num_leaves, 1);
CHECK_LE(num_leaves, 131072);
```

**Sources:**
- [src/io/config_auto.cpp:336-679]()
- [include/LightGBM/config.h:54-89]()

---

## Conflict Detection and Resolution

The `CheckParamConflict()` method at [src/io/config.cpp:320-480]() validates parameter combinations and resolves conflicts through several strategies:

### Conflict Categories

**1. Multi-class vs. Single-class Validation** [src/io/config.cpp:321-344]()

Ensures `objective` and `metric` parameters match in terms of multi-class expectations:
- Multi-class objectives: `multiclass`, `multiclassova`
- Multi-class metrics: `multi_logloss`, `multi_error`, `auc_mu`
- Fatal error if mismatch detected

**2. Parallel Learning Configuration** [src/io/config.cpp:346-379]()

Adjusts tree learner and parallelization settings:
- Sets `is_parallel = true` if `num_machines > 1`
- Forces `tree_learner = "serial"` if single machine
- Disables `histogram_pool_size` for data-parallel learners
- Prohibits `forcedsplits_filename` with data-parallel modes

**3. Tree Depth vs. Number of Leaves** [src/io/config.cpp:390-404]()

Handles the interaction between `max_depth` and `num_leaves`:
- If `max_depth` is explicitly set but `num_leaves` is default (31)
- Warns if `2^max_depth > num_leaves` (potential underfitting)
- Reduces `num_leaves` to `2^max_depth` if `2^max_depth < num_leaves`

**4. Device-Specific Constraints** [src/io/config.cpp:405-423]()

| Device | Forced Settings | Warnings |
|--------|----------------|----------|
| `gpu` | `force_col_wise=true`, `force_row_wise=false` | Non-deterministic results |
| `cuda` | `force_row_wise=true`, `force_col_wise=false` | Non-deterministic results |
| `gpu`/`cuda` | Disables `use_quantized_grad` | Not supported on GPU |

**5. Linear Tree Constraints** [src/io/config.cpp:425-440]()

When `linear_tree=true`:
- Restricts to `cpu` or `gpu` device types
- Forces `tree_learner="serial"`
- Fatal error if `zero_as_missing=true`
- Fatal error if `objective="regression_l1"`

**6. Path Smoothing Constraints** [src/io/config.cpp:445-448]()

Enforces `min_data_in_leaf >= 2` when `path_smooth > 0` to prevent zero-gradient splits.

**7. Monotone Constraints Restrictions** [src/io/config.cpp:449-462]()

Downgrades `monotone_constraints_method` from `intermediate`/`advanced` to `basic` when:
- Distributed learning is enabled (`is_parallel=true`)
- Feature fraction by node is active (`feature_fraction_bynode != 1.0`)

**8. GOSS Backwards Compatibility** [src/io/config.cpp:469-474]()

Converts deprecated `boosting="goss"` to `boosting="gbdt"` with `data_sample_strategy="goss"`.

**Sources:**
- [src/io/config.cpp:320-480]()

---

## Auto-Generation Pipeline

The auto-generation system ensures consistency between parameter definitions and implementation code.

### Generator Script

The Python script at `.ci/parameter-generator.py` (referenced in [src/io/config_auto.cpp:5-6]()) parses [include/LightGBM/config.h]() and generates:

1. **config_auto.cpp** - C++ implementation code
2. **Parameters.rst** - ReStructuredText documentation

### Generated Functions

**Diagram: Auto-Generated Function Structure**

```mermaid
graph TB
    subgraph "Input: config.h"
        ParamDef1["double learning_rate = 0.1;<br/>// alias = shrinkage_rate, eta<br/>// check = >0.0"]
        ParamDef2["bool deterministic = false;"]
        ParamDef3["std::vector&lt;int8_t&gt; monotone_constraints;"]
    end
    
    subgraph "Generated: alias_table()"
        Alias1["shrinkage_rate → learning_rate"]
        Alias2["eta → learning_rate"]
        Alias3["No aliases for deterministic"]
    end
    
    subgraph "Generated: parameter_set()"
        Set["Unordered set of all canonical names:<br/>learning_rate, deterministic,<br/>monotone_constraints, ..."]
    end
    
    subgraph "Generated: GetMembersFromString()"
        Get1["GetDouble(params, learning_rate, &learning_rate);<br/>CHECK_GT(learning_rate, 0.0);"]
        Get2["GetBool(params, deterministic, &deterministic);"]
        Get3["if (GetString(params, monotone_constraints, &tmp_str))<br/>  monotone_constraints = StringToArray&lt;int8_t&gt;(tmp_str, ',');"]
    end
    
    subgraph "Generated: SaveMembersToString()"
        Save["str_buf << [learning_rate: << learning_rate << ]\\n;<br/>str_buf << [deterministic: << deterministic << ]\\n;"]
    end
    
    subgraph "Generated: parameter2aliases()"
        P2A["learning_rate: [shrinkage_rate, eta]<br/>deterministic: []<br/>monotone_constraints: [mc, monotone_constraint, monotonic_cst]"]
    end
    
    subgraph "Generated: ParameterTypes()"
        Types["learning_rate: double<br/>deterministic: bool<br/>monotone_constraints: vector&lt;int&gt;"]
    end
    
    ParamDef1 -.generates.-> Alias1
    ParamDef1 -.generates.-> Alias2
    ParamDef1 -.generates.-> Get1
    ParamDef1 -.generates.-> P2A
    
    ParamDef2 -.generates.-> Get2
    
    ParamDef3 -.generates.-> Get3
```

### Generated Code Sections

The [src/io/config_auto.cpp]() file contains these auto-generated sections:

| Function | Lines | Purpose |
|----------|-------|---------|
| `alias_table()` | [16-187]() | Maps all aliases to canonical names |
| `parameter_set()` | [189-334]() | Set of all valid parameter names |
| `GetMembersFromString()` | [336-679]() | Parses string map into Config members |
| `SaveMembersToString()` | [681-800]() | Serializes Config to string |
| `parameter2aliases()` | [802-947]() | Reverse mapping: canonical → aliases |
| `ParameterTypes()` | [949-1093]() | Type information for each parameter |

**Special Handling for Manual Extraction**

Parameters marked with `[no-automatically-extract]` in [include/LightGBM/config.h]() are excluded from `GetMembersFromString()` and require custom parsing logic in [src/io/config.cpp]():

- `task` - Enum parsing via `GetTaskType()` [src/io/config.cpp:170-189]()
- `boosting` - Enum parsing via `GetBoostingType()` [src/io/config.cpp:105-121]()
- `objective` - Alias resolution via `GetObjectiveType()` [src/io/config.cpp:150-156]()
- `device_type` - Enum parsing via `GetDeviceType()` [src/io/config.cpp:191-205]()
- `tree_learner` - Enum parsing via `GetTreeLearnerType()` [src/io/config.cpp:207-223]()

**Sources:**
- [src/io/config_auto.cpp:1-7]()
- [src/io/config_auto.cpp:16-1096]()
- [include/LightGBM/config.h:110-117]()

---

## String Parsing Utilities

The `Config::Str2Map()` function at [src/io/config.cpp:92-103]() converts raw parameter strings into structured maps:

```mermaid
graph LR
    Input["Parameter String<br/>num_leaves=31 learning_rate=0.1"]
    
    Split["Common::Split()<br/>Split by whitespace"]
    
    KV["Config::KV2Map()<br/>Parse key=value pairs<br/>[config.cpp:22-36]"]
    
    Verb["Config::SetVerbosity()<br/>Set log level early<br/>[config.cpp:48-76]"]
    
    Keep["Config::KeepFirstValues()<br/>Warn about duplicates<br/>[config.cpp:78-90]"]
    
    Alias["ParameterAlias::KeyAliasTransform()<br/>Resolve aliases<br/>[config.cpp:101]"]
    
    Output["Map&lt;string, string&gt;<br/>{num_leaves: 31, learning_rate: 0.1}"]
    
    Input --> Split
    Split --> KV
    KV --> Verb
    Verb --> Keep
    Keep --> Alias
    Alias --> Output
```

### Key Parsing Functions

**`Config::KV2Map()`** [src/io/config.cpp:22-36]()
- Splits on `=` separator
- Removes quotation symbols and whitespace
- Handles parameters with and without values
- Accumulates multiple values for same key (later resolved by `KeepFirstValues`)

**`Config::SetVerbosity()`** [src/io/config.cpp:48-76]()
- Processes `verbosity`/`verbose` parameter early to control logging
- Maps integer values to `LogLevel` enum:
  - `< 0` → `Fatal`
  - `= 0` → `Warning`
  - `= 1` → `Info`
  - `> 1` → `Debug`

**`Config::KeepFirstValues()`** [src/io/config.cpp:78-90]()
- Takes the first value when a parameter is specified multiple times
- Issues warnings about ignored duplicate values

**Sources:**
- [src/io/config.cpp:22-103]()

---

## Serialization and Introspection

### Config to String Conversion

The `Config::ToString()` method at [src/io/config.cpp:482-491]() produces a human-readable representation of the configuration:

```cpp
std::string Config::ToString() const {
  std::stringstream str_buf;
  str_buf << "[boosting: " << boosting << "]\n";
  str_buf << "[objective: " << objective << "]\n";
  str_buf << "[metric: " << Common::Join(metric, ",") << "]\n";
  str_buf << "[tree_learner: " << tree_learner << "]\n";
  str_buf << "[device_type: " << device_type << "]\n";
  str_buf << SaveMembersToString();
  return str_buf.str();
}
```

This delegates to the auto-generated `SaveMembersToString()` at [src/io/config_auto.cpp:681-800](), which serializes all parameters marked without `[no-save]` annotation.

### Alias Introspection

The `Config::DumpAliases()` method at [src/io/config.cpp:493-516]() generates a JSON representation of all parameter aliases, sorted by `Config::SortAlias()` which prioritizes shorter aliases first.

**Sources:**
- [src/io/config.cpp:482-516]()
- [src/io/config_auto.cpp:681-800]()

---

# Page: Dataset Management and I/O

# Dataset Management and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/LightGBM/dataset.h](include/LightGBM/dataset.h)
- [include/LightGBM/dataset_loader.h](include/LightGBM/dataset_loader.h)
- [src/io/dataset.cpp](src/io/dataset.cpp)
- [src/io/dataset_loader.cpp](src/io/dataset_loader.cpp)
- [src/io/metadata.cpp](src/io/metadata.cpp)

</details>



## Overview

This document covers the data loading, preprocessing, and storage systems in LightGBM's C++ core. The Dataset Management and I/O subsystem is responsible for reading training and validation data from various sources, performing feature discretization (binning), applying memory optimizations like feature bundling, and managing metadata such as labels, weights, and query boundaries.

For information about configuration parameters that control dataset behavior, see [Configuration System](#2.2). For details on the C API functions that expose dataset functionality to language bindings, see [C API and GBDT Implementation](#2.1).

**Sources:** [include/LightGBM/dataset.h:1-1078](), [src/io/dataset.cpp:1-100](), [include/LightGBM/dataset_loader.h:1-111]()

---

## Core Classes

### Dataset Class

The `Dataset` class is the central data structure that stores preprocessed training or validation data. It manages binned feature values organized into feature groups, along with associated metadata.

**Key Responsibilities:**
- Store binned feature data in `FeatureGroup` objects
- Maintain feature-to-group mappings and bin boundaries
- Interface with metadata (labels, weights, queries)
- Support both dense and sparse data representations
- Provide methods for histogram construction during training
- Handle CUDA data transfers when GPU training is enabled

**Important Members:**
- `feature_groups_`: Vector of `FeatureGroup` objects containing binned feature data
- `metadata_`: `Metadata` object storing labels, weights, queries, initial scores
- `used_feature_map_`: Maps column indices to internal feature indices
- `num_data_`: Total number of data rows
- `num_features_`: Number of used features (after filtering)
- `num_total_features_`: Total number of columns in the input data

**Sources:** [include/LightGBM/dataset.h:484-1074](), [src/io/dataset.cpp:34-53]()

---

### DatasetLoader Class

The `DatasetLoader` class handles all data loading operations, including reading from files, sampling for bin construction, and creating `BinMapper` objects.

**Key Responsibilities:**
- Parse text files (CSV, TSV, LibSVM formats) using `Parser` implementations
- Load pre-saved binary files for fast dataset reconstruction
- Sample data to construct bin boundaries efficiently
- Create `BinMapper` objects for feature discretization
- Handle distributed data loading across multiple machines
- Extract features and populate `Dataset` objects

**Important Members:**
- `config_`: Configuration parameters controlling I/O behavior
- `label_idx_`, `weight_idx_`, `group_idx_`: Column indices for metadata fields
- `ignore_features_`: Set of feature indices to skip
- `categorical_features_`: Set of categorical feature indices
- `feature_names_`: Column names from file headers

**Sources:** [include/LightGBM/dataset_loader.h:17-108](), [src/io/dataset_loader.cpp:27-40]()

---

### Metadata Class

The `Metadata` class manages non-feature data associated with training examples, including labels, instance weights, ranking queries, and initial predictions.

**Key Metadata Fields:**
- **Labels** (`label_`): Target values for each training instance
- **Weights** (`weights_`): Optional instance weights for weighted learning
- **Query Boundaries** (`query_boundaries_`): Boundaries for ranking queries in LambdaRank
- **Query Weights** (`query_weights_`): Aggregated weights per query
- **Initial Scores** (`init_score_`): Pre-computed predictions to continue training from
- **Positions** (`positions_`): Position identifiers for learning-to-rank tasks

The metadata can be loaded from separate files (`.weight`, `.query`, `.init`, `.position`) or embedded in the main data file.

**Sources:** [include/LightGBM/dataset.h:48-397](), [src/io/metadata.cpp:15-41]()

---

## Data Loading Pipeline

### High-Level Data Loading Flow

```mermaid
graph TB
    Input["Input Data<br/>(Text/Binary File)"]
    CheckBinary["CheckCanLoadFromBin()"]
    
    subgraph "Binary Path"
        LoadBin["LoadFromBinFile()"]
        ReadHeader["Read Header<br/>(num_features, num_data)"]
        ReadMeta["Read Metadata"]
        ReadFeatures["Read Feature Groups"]
    end
    
    subgraph "Text Path"
        CreateParser["Parser::CreateParser()"]
        SampleData["SampleTextData()"]
        ConstructBins["ConstructBinMappersFromTextData()"]
        ExtractFeatures["ExtractFeaturesFromMemory()<br/>or ExtractFeaturesFromFile()"]
    end
    
    subgraph "Post-Processing"
        FinishLoad["Dataset::FinishLoad()"]
        CheckValidate["CheckOrPartition()"]
        CreateCUDA["CreateCUDAColumnData()<br/>(if CUDA enabled)"]
    end
    
    Output["Dataset Object"]
    
    Input --> CheckBinary
    CheckBinary -->|"Binary exists"| LoadBin
    CheckBinary -->|"Text only"| CreateParser
    
    LoadBin --> ReadHeader --> ReadMeta --> ReadFeatures --> FinishLoad
    
    CreateParser --> SampleData --> ConstructBins --> ExtractFeatures --> FinishLoad
    
    FinishLoad --> CheckValidate --> CreateCUDA --> Output
```

**Sources:** [src/io/dataset_loader.cpp:210-304](), [src/io/dataset.cpp:447-467]()

---

### Text File Loading

Text file loading operates in two modes controlled by the `two_round` configuration parameter:

#### Single-Pass Mode (two_round=false)
1. **Load all data into memory** via `LoadTextDataToMemory()`
2. **Sample data** from memory via `SampleTextDataFromMemory()`
3. **Construct bin mappers** using sampled data
4. **Extract features** from memory in a single pass

#### Two-Pass Mode (two_round=true)
1. **First pass**: Sample data directly from file via `SampleTextDataFromFile()`
2. **Construct bin mappers** using sampled data
3. **Second pass**: Extract features from file via `ExtractFeaturesFromFile()`

Two-pass mode is more memory-efficient for very large datasets that don't fit in RAM.

**Sources:** [src/io/dataset_loader.cpp:236-276]()

---

### Binary File Format

LightGBM can save datasets to a binary format (`.bin` files) for fast reloading. The binary format includes:

**File Structure:**
```
[Token: "______LightGBM_Binary_File_Token______\n"]
[Header Size: size_t]
[Header Data: serialized dataset metadata]
[Metadata Size: size_t]
[Metadata Data: labels, weights, queries]
[For each feature group:]
    [Feature Size: size_t]
    [Feature Data: serialized bins]
[Raw Data (if has_raw_=true):]
    [For each row:]
        [Raw feature values: num_numeric_features * sizeof(float)]
```

**Header Contents:**
- `num_data_`, `num_features_`, `num_total_features_`
- `label_idx_`, `max_bin_`, `bin_construct_sample_cnt_`
- `used_feature_map_`, `real_feature_idx_`
- `feature2group_`, `feature2subfeature_`
- `group_bin_boundaries_`, `feature_names_`
- `forced_bin_bounds_`

**Advantages:**
- 10-100x faster loading compared to text files
- Preserves exact binning from training set
- No need to recompute bin boundaries

**Sources:** [src/io/dataset.cpp:1478-1554](), [src/io/dataset_loader.cpp:424-598]()

---

## Feature Preprocessing

### Feature Binning with BinMapper

Feature binning (discretization) is a critical preprocessing step that converts continuous features into discrete bins. This reduces memory usage and accelerates histogram construction during training.

**Bin Construction Process:**

```mermaid
graph TB
    SampleData["Sample Data<br/>(bin_construct_sample_cnt)"]
    SortValues["Sort Sample Values"]
    
    CheckType{"Feature Type?"}
    
    subgraph "Numerical Features"
        FindBoundaries["Find Bin Boundaries<br/>(max_bin bins)"]
        MergeSparse["Merge Rare Bins<br/>(min_data_in_bin)"]
        SetDefault["Set Default Bin<br/>(for missing values)"]
    end
    
    subgraph "Categorical Features"
        CountCategories["Count Categories"]
        MapCategories["Map to Bins<br/>(each category = 1 bin)"]
    end
    
    CreateMapper["Create BinMapper"]
    
    SampleData --> SortValues --> CheckType
    CheckType -->|"Numerical"| FindBoundaries
    CheckType -->|"Categorical"| CountCategories
    
    FindBoundaries --> MergeSparse --> SetDefault --> CreateMapper
    CountCategories --> MapCategories --> CreateMapper
```

**Key Configuration Parameters:**
- `max_bin`: Maximum number of bins per feature (default: 255)
- `max_bin_by_feature`: Per-feature bin limits
- `min_data_in_bin`: Minimum data points required in a bin
- `bin_construct_sample_cnt`: Number of samples for bin construction

**Sources:** [src/io/dataset_loader.cpp:600-761](), [src/io/dataset.cpp:86-109]()

---

### Fast Feature Bundling

Feature bundling is a memory optimization technique that groups multiple sparse features into a single `FeatureGroup`, reducing memory usage and improving cache locality.

**Algorithm Overview:**

The `FastFeatureBundling` function implements an Exclusive Feature Bundling (EFB) algorithm:

1. **Identify Conflicts**: Two features conflict if they have non-zero values for the same data instance
2. **Greedy Bundling**: Iteratively add features to groups while minimizing conflicts
3. **Conflict Threshold**: Allow a small number of conflicts (10% of samples) for better bundling

**Single-Value vs Multi-Value Bins:**
- **Single-value bins**: Each data instance has at most one non-zero feature in the group (sparse representation)
- **Multi-value bins**: Multiple features in the group can be non-zero for the same instance (dense representation)

```mermaid
graph LR
    Features["Sparse Features<br/>f1, f2, ..., fn"]
    SortDensity["Sort by Non-Zero Count"]
    
    subgraph "Conflict Detection"
        CheckConflict["Check Conflict<br/>with Existing Groups"]
        FindBestGroup["Find Group with<br/>Minimal Conflicts"]
    end
    
    Decision{"Conflicts<br/>< Threshold?"}
    AddToGroup["Add to Group"]
    CreateNewGroup["Create New Group"]
    
    Groups["Feature Groups<br/>(Bundled)"]
    
    Features --> SortDensity --> CheckConflict --> FindBestGroup --> Decision
    Decision -->|"Yes"| AddToGroup --> Groups
    Decision -->|"No"| CreateNewGroup --> Groups
```

**Benefits:**
- Reduces memory usage by 20-50% for sparse datasets
- Improves histogram construction speed
- Maintains model accuracy with controlled conflicts

**Sources:** [src/io/dataset.cpp:250-327](), [src/io/dataset.cpp:111-248]()

---

## Dataset Construction Details

### Feature Group Organization

Features are organized into `FeatureGroup` objects. Each group contains one or more features with their bin data stored contiguously.

**Feature Indexing:**
- **Real Feature Index**: Original column index in input data
- **Inner Feature Index**: Index after removing ignored features (0 to `num_features_-1`)
- **Group Index**: Which `FeatureGroup` contains this feature
- **Sub-feature Index**: Position within the feature group

**Mapping Structures:**
- `used_feature_map_`: Maps real index → inner index (-1 if ignored)
- `real_feature_idx_`: Maps inner index → real index
- `feature2group_`: Maps inner index → group index
- `feature2subfeature_`: Maps inner index → sub-feature index

```mermaid
graph TB
    subgraph "Input Data"
        Col0["Column 0"]
        Col1["Column 1<br/>(ignored)"]
        Col2["Column 2"]
        Col3["Column 3"]
        Col4["Column 4"]
    end
    
    subgraph "Dataset Internal Structure"
        F0["Inner Feature 0<br/>(real: 0)"]
        F1["Inner Feature 1<br/>(real: 2)"]
        F2["Inner Feature 2<br/>(real: 3)"]
        F3["Inner Feature 3<br/>(real: 4)"]
        
        Group0["FeatureGroup 0<br/>(F0, F1 bundled)"]
        Group1["FeatureGroup 1<br/>(F2)"]
        Group2["FeatureGroup 2<br/>(F3)"]
    end
    
    Col0 --> F0
    Col2 --> F1
    Col3 --> F2
    Col4 --> F3
    
    F0 --> Group0
    F1 --> Group0
    F2 --> Group1
    F3 --> Group2
```

**Sources:** [src/io/dataset.cpp:379-415](), [include/LightGBM/dataset.h:638-656]()

---

### Bin Boundaries and Offsets

Each feature group tracks bin boundaries to enable efficient lookups:

- `group_bin_boundaries_`: Cumulative bin counts across all groups
  - `group_bin_boundaries_[i]` = total bins in groups 0 to i-1
  - Used for global bin indexing in histograms

**Example:**
```
Group 0: 128 bins  →  group_bin_boundaries_[0] = 0
Group 1: 64 bins   →  group_bin_boundaries_[1] = 128
Group 2: 256 bins  →  group_bin_boundaries_[2] = 192
                       group_bin_boundaries_[3] = 448 (total)
```

**Sources:** [src/io/dataset.cpp:386-414]()

---

## Metadata Management

### Metadata Loading and Validation

Metadata can be loaded from several sources:

1. **Embedded in data file**: label, weight, and query columns
2. **Separate files**: 
   - `<datafile>.weight` - instance weights
   - `<datafile>.query` - query boundaries
   - `<datafile>.init` - initial scores
   - `<datafile>.position` - position identifiers

**Loading Order:**
```mermaid
graph TB
    Init["Metadata::Init(filename)"]
    
    LoadQuery["LoadQueryBoundaries()<br/>(from .query file)"]
    LoadWeights["LoadWeights()<br/>(from .weight file)"]
    LoadPositions["LoadPositions()<br/>(from .position file)"]
    LoadInit["LoadInitialScore()<br/>(from .init file)"]
    
    CalcQueryWeights["CalculateQueryWeights()<br/>(aggregate by query)"]
    
    CheckPartition["CheckOrPartition()<br/>(validate sizes)"]
    
    Init --> LoadQuery --> LoadWeights --> LoadPositions --> CalcQueryWeights --> LoadInit --> CheckPartition
```

**Validation Checks:**
- Weight size must match data size
- Query boundaries must match data size
- Initial score size must be divisible by data size (for multi-class)
- Position count must match data size

**Sources:** [src/io/metadata.cpp:30-38](), [src/io/metadata.cpp:214-359]()

---

### Query Boundaries for Ranking

For learning-to-rank tasks (LambdaRank), query boundaries define groups of documents:

**Query File Format:**
```
5      # Query 1 has 5 documents (rows 0-4)
3      # Query 2 has 3 documents (rows 5-7)
7      # Query 3 has 7 documents (rows 8-14)
```

**Internal Representation:**
```cpp
query_boundaries_ = [0, 5, 8, 15]  // Cumulative boundaries
num_queries_ = 3
```

Documents in query `i` span rows `[query_boundaries_[i], query_boundaries_[i+1])`.

**Query Weights:**
If instance weights are provided, query weights are computed as the average weight of documents in each query:

```
query_weights_[i] = sum(weights[j] for j in query i) / query_size[i]
```

**Sources:** [src/io/metadata.cpp:729-749](), [src/io/metadata.cpp:751-765]()

---

### Initial Scores

Initial scores allow training to continue from pre-computed predictions, useful for:
- Warm-starting training
- Ensembling multiple models
- Transfer learning scenarios

**Multi-class Format:**
Initial scores are stored in column-major order for multi-class problems:
```
[class_0_score_0, class_0_score_1, ..., class_0_score_n,
 class_1_score_0, class_1_score_1, ..., class_1_score_n,
 ...,
 class_k_score_0, class_k_score_1, ..., class_k_score_n]
```

This allows efficient per-class access during training.

**Sources:** [src/io/metadata.cpp:685-727](), [src/io/metadata.cpp:391-397]()

---

## Parser Interface

### Parser Abstraction

The `Parser` interface provides an abstraction for reading different data formats:

**Built-in Parsers:**
- **CSV/TSV Parser**: Comma or tab-separated values
- **LibSVM Parser**: Sparse format `label index:value index:value ...`

**Custom Parsers:**
LightGBM supports custom parser plugins through the `ParserFactory` and `ParserReflector` system, allowing users to implement domain-specific data formats.

**Key Methods:**
```cpp
virtual void ParseOneLine(
    const char* str,
    std::vector<std::pair<int, double>>* out_features,
    double* out_label) const = 0;
```

Each parser converts a line of text into feature-value pairs and optionally a label.

**Sources:** [include/LightGBM/dataset.h:400-473](), [src/io/dataset_loader.cpp:227-233]()

---

## Streaming and Incremental Loading

### Streaming Dataset Construction

LightGBM supports streaming dataset construction where data is pushed incrementally:

**Workflow:**
1. Create `Dataset` with target `num_data`
2. Call `InitStreaming()` to prepare feature groups
3. Push rows one at a time via `PushOneRow()`
4. Call `FinishLoad()` when all data is loaded

**Key Methods:**
```cpp
void PushOneRow(int tid, data_size_t row_idx,
                const std::vector<std::pair<int, double>>& feature_values);
void FinishOneRow(int tid, data_size_t row_idx,
                  const std::vector<bool>& is_feature_added);
void FinishLoad();
```

**Thread Safety:**
- Multiple threads can push rows concurrently using different `tid` values
- Each thread maintains separate buffers in feature groups
- `FinishLoad()` merges thread-local buffers

**Sources:** [include/LightGBM/dataset.h:518-536](), [include/LightGBM/dataset.h:556-627]()

---

## CUDA Support

### GPU Data Structures

When `device_type="cuda"`, the dataset creates CUDA-specific data structures:

**CUDAColumnData:**
- Stores binned feature data in GPU memory
- Optimized for column-wise histogram construction
- Created via `CreateCUDAColumnData()`

**CUDAMetadata:**
- Stores labels, weights, queries in GPU memory
- Created via `metadata_.CreateCUDAMetadata()`

**Transfer Points:**
- After `FinishLoad()`: Initial transfer to GPU
- During `CopySubrow()`: Transfer subset for tree node splits

**Sources:** [src/io/dataset.cpp:458-465](), [src/io/dataset.cpp:899-907]()

---

## Memory Efficiency Optimizations

### Sparse vs Dense Representations

**Sparse Storage:**
- Used when `is_enable_sparse=true` and sparsity > 60%
- Stores only non-zero bin values with indices
- Significantly reduces memory for high-dimensional sparse data

**Dense Storage:**
- Stores all bin values in a contiguous array
- Faster access for dense features
- Better cache locality

**Multi-Val Bins:**
- For bundled features, can use either sparse or dense based on aggregate density
- Sparse multi-val: stores (feature_offset + bin_value) pairs
- Dense multi-val: stores bin values for all sub-features

**Sources:** [src/io/dataset.cpp:469-518](), [src/io/dataset.cpp:199-247]()

---

## Validation Dataset Construction

### CreateValid Pattern

Validation datasets are constructed differently to ensure alignment with the training dataset:

**Process:**
1. Copy bin mappers from training dataset
2. Do NOT perform feature bundling (each feature gets its own group)
3. Extract features using the training dataset's bin boundaries

**Why No Bundling?**
- Validation dataset may have different sparsity patterns
- Bundling decisions should be based only on training data
- Simpler structure for validation improves debugging

**Alignment Verification:**
```cpp
bool CheckAlign(const Dataset& other) const {
  // Check same number of features
  // Check same feature bin boundaries
  // Check same label index
}
```

**Sources:** [src/io/dataset.cpp:778-824](), [include/LightGBM/dataset.h:538-554]()

---

## Data Partitioning for Distributed Training

### Distributed Data Loading

In distributed training (`num_machines > 1`), data is partitioned across workers:

**Pre-Partitioned Mode** (`pre_partition=true`):
- Each worker loads its own partition file
- No communication needed during loading

**Auto-Partition Mode** (`pre_partition=false`):
- All workers load the full dataset metadata
- Each worker randomly samples its subset
- Query boundaries preserved: entire queries assigned to single workers

**Partitioning Logic:**
```cpp
// For each data point
if (random.NextShort(0, num_machines) == rank) {
    used_data_indices.push_back(i);
}

// For query-based data
if (random.NextShort(0, num_machines) == rank) {
    // Include entire query
    for (j in query_boundaries[qid] to query_boundaries[qid+1])
        used_data_indices.push_back(j);
}
```

**Sources:** [src/io/dataset_loader.cpp:500-533](), [src/io/dataset_loader.cpp:666-751]()

---

## Summary of Key File Roles

| File | Primary Responsibilities |
|------|-------------------------|
| `dataset.h` | Dataset, Metadata, Parser class interfaces |
| `dataset.cpp` | Dataset construction, feature bundling, binary I/O |
| `dataset_loader.h` | DatasetLoader interface |
| `dataset_loader.cpp` | Text/binary loading, sampling, bin construction |
| `metadata.cpp` | Label/weight/query management, metadata I/O |

**Sources:** [include/LightGBM/dataset.h:1-1078](), [src/io/dataset.cpp:1-100](), [src/io/dataset_loader.cpp:1-100](), [src/io/metadata.cpp:1-100]()

---

# Page: Python Package

# Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python-package/lightgbm/basic.py](python-package/lightgbm/basic.py)
- [python-package/lightgbm/callback.py](python-package/lightgbm/callback.py)
- [python-package/lightgbm/compat.py](python-package/lightgbm/compat.py)
- [python-package/lightgbm/dask.py](python-package/lightgbm/dask.py)
- [python-package/lightgbm/engine.py](python-package/lightgbm/engine.py)
- [python-package/lightgbm/sklearn.py](python-package/lightgbm/sklearn.py)
- [tests/python_package_test/test_basic.py](tests/python_package_test/test_basic.py)
- [tests/python_package_test/test_callback.py](tests/python_package_test/test_callback.py)
- [tests/python_package_test/test_dask.py](tests/python_package_test/test_dask.py)
- [tests/python_package_test/test_engine.py](tests/python_package_test/test_engine.py)
- [tests/python_package_test/test_sklearn.py](tests/python_package_test/test_sklearn.py)
- [tests/python_package_test/utils.py](tests/python_package_test/utils.py)

</details>



The Python package provides the primary user-facing interface for LightGBM, wrapping the C++ core engine through the C API. It implements multiple interaction paradigms including functional training API, scikit-learn compatible estimators, and distributed training via Dask.

For information about the underlying C API and GBDT implementation, see [C API and GBDT Implementation](#2.1). For the R package interface, see [R Package](#4). For distributed computing framework integrations, see [Distributed Computing](#7).

## Package Architecture

The Python package is organized into focused modules, each handling a specific aspect of the user interface:

```mermaid
graph TB
    subgraph "User Entry Points"
        TrainFunc["lightgbm.train()<br/>Functional API"]
        SklearnAPI["LGBMClassifier/Regressor/Ranker<br/>Scikit-learn API"]
        DaskAPI["DaskLGBMClassifier/Regressor/Ranker<br/>Distributed API"]
    end
    
    subgraph "Core Modules"
        BasicPy["basic.py<br/>Booster, Dataset, _InnerPredictor"]
        EnginePy["engine.py<br/>train(), cv(), CVBooster"]
        SklearnPy["sklearn.py<br/>LGBMModel base class"]
        DaskPy["dask.py<br/>Dask integration"]
        CallbackPy["callback.py<br/>Callback system"]
        CompatPy["compat.py<br/>Dependency compatibility"]
    end
    
    subgraph "C API Layer"
        CAPI["C API<br/>LGBM_* functions<br/>src/c_api.cpp"]
    end
    
    TrainFunc --> EnginePy
    SklearnAPI --> SklearnPy
    DaskAPI --> DaskPy
    
    EnginePy --> BasicPy
    EnginePy --> CallbackPy
    SklearnPy --> BasicPy
    SklearnPy --> EnginePy
    DaskPy --> SklearnPy
    
    BasicPy --> CompatPy
    BasicPy --> CAPI
    SklearnPy --> CompatPy
    DaskPy --> CompatPy
```

Sources: [python-package/lightgbm/basic.py:1-100](), [python-package/lightgbm/engine.py:1-50](), [python-package/lightgbm/sklearn.py:1-60](), [python-package/lightgbm/dask.py:1-60]()

## Module Organization

### basic.py - Core Classes and C API Wrapper

The `basic.py` module (importance: 418.32) provides the foundational classes that wrap the C API:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Booster` | Trained model management | `update()`, `predict()`, `save_model()`, `eval()` |
| `Dataset` | Training data container | `construct()`, `create_valid()`, `set_label()`, `get_data()` |
| `_InnerPredictor` | Optimized prediction-only model | `predict()` (from Booster or file) |
| `Sequence` | Abstract data access interface | `__getitem__()`, `__len__()` |

The module also provides utility functions for parameter handling, logging, and data conversion between Python types and C API representations.

Sources: [python-package/lightgbm/basic.py:58-65](), [python-package/lightgbm/basic.py:981-1200]()

### engine.py - Training Orchestration

The `engine.py` module implements the core training loop and cross-validation:

- `train()` - Main training function accepting `Dataset`, parameters, and callbacks
- `cv()` - K-fold cross-validation with multiple evaluation metrics
- `CVBooster` - Container for multiple Booster objects from cross-validation

The training flow delegates to `Booster` for the actual model updates while managing callbacks, early stopping, and evaluation.

Sources: [python-package/lightgbm/engine.py:29-34](), [python-package/lightgbm/engine.py:109-354]()

### sklearn.py - Scikit-learn Interface

The `sklearn.py` module provides scikit-learn compatible estimators:

- `LGBMModel` - Base class implementing `BaseEstimator` interface
- `LGBMClassifier` - Binary and multiclass classification
- `LGBMRegressor` - Regression tasks
- `LGBMRanker` - Learning-to-rank tasks

These classes delegate to `engine.train()` internally while providing scikit-learn conventions like `fit()`, `predict()`, and `score()` methods.

Sources: [python-package/lightgbm/sklearn.py:57-62](), [python-package/lightgbm/sklearn.py:532-677]()

### dask.py - Distributed Training

The `dask.py` module enables distributed training on Dask clusters:

- `DaskLGBMClassifier`, `DaskLGBMRegressor`, `DaskLGBMRanker` - Dask-enabled estimators
- `_train_part()` - Worker function executing training on data partitions
- Network setup utilities for worker coordination

Sources: [python-package/lightgbm/dask.py:55-59](), [python-package/lightgbm/dask.py:187-376]()

### callback.py - Training Callbacks

The `callback.py` module provides extensible callbacks for training:

- `early_stopping()` - Stop training when validation metric stops improving
- `log_evaluation()` - Log metrics during training
- `record_evaluation()` - Record metrics to dictionary
- `reset_parameter()` - Dynamically adjust parameters during training

Sources: [python-package/lightgbm/callback.py:21-27](), [python-package/lightgbm/callback.py:93-133]()

### compat.py - Dependency Compatibility

The `compat.py` module handles optional dependencies and version compatibility:

- Conditional imports for scikit-learn, pandas, dask, pyarrow
- Version-specific shims for API changes
- Dummy classes when dependencies are unavailable

This allows the package to function with varying dependency availability.

Sources: [python-package/lightgbm/compat.py:1-10](), [python-package/lightgbm/compat.py:114-158]()

## User Interaction Flow

The following diagram shows how user code flows through the Python package layers to the C API:

```mermaid
graph TB
    subgraph "User Code"
        UserTrain["lgb.train(params, train_set)"]
        UserSklearn["clf = LGBMClassifier()<br/>clf.fit(X, y)"]
        UserDask["dclf = DaskLGBMClassifier()<br/>dclf.fit(dX, dy)"]
    end
    
    subgraph "Python API Layer"
        TrainFunc["engine.train()"]
        SklearnFit["LGBMModel.fit()"]
        DaskFit["DaskLGBMClassifier.fit()"]
        
        BoosterCreate["Booster.__init__()"]
        BoosterUpdate["Booster.update()"]
        BoosterPredict["Booster.predict()"]
        
        DatasetCreate["Dataset.__init__()"]
        DatasetConstruct["Dataset.construct()"]
    end
    
    subgraph "C API Calls"
        LGBM_BoosterCreate["LGBM_BoosterCreate"]
        LGBM_BoosterUpdateOneIter["LGBM_BoosterUpdateOneIter"]
        LGBM_BoosterPredictForMat["LGBM_BoosterPredictForMat"]
        LGBM_DatasetCreateFrom["LGBM_DatasetCreateFromMat<br/>LGBM_DatasetCreateFromCSR"]
    end
    
    UserTrain --> TrainFunc
    UserSklearn --> SklearnFit
    UserDask --> DaskFit
    
    TrainFunc --> DatasetCreate
    TrainFunc --> BoosterCreate
    TrainFunc --> BoosterUpdate
    
    SklearnFit --> TrainFunc
    DaskFit --> SklearnFit
    
    BoosterCreate --> LGBM_BoosterCreate
    BoosterUpdate --> LGBM_BoosterUpdateOneIter
    BoosterPredict --> LGBM_BoosterPredictForMat
    
    DatasetCreate --> DatasetConstruct
    DatasetConstruct --> LGBM_DatasetCreateFrom
```

Sources: [python-package/lightgbm/engine.py:109-244](), [python-package/lightgbm/sklearn.py:683-871](), [python-package/lightgbm/basic.py:2200-2300]()

## Core Classes

### Booster Class

The `Booster` class manages trained models and provides methods for prediction and evaluation.

**Key Attributes:**
- `_handle` - Opaque pointer to C++ Booster object
- `params` - Training parameters dictionary
- `train_set` - Reference to training Dataset
- `best_iteration` - Best iteration index (for early stopping)
- `best_score` - Best scores on validation sets

**Key Methods:**

```mermaid
graph LR
    subgraph "Training Methods"
        Update["update(fobj=None)<br/>Single iteration"]
        SetTrain["set_train_data_name(name)"]
        AddValid["add_valid(data, name)"]
    end
    
    subgraph "Prediction Methods"
        Predict["predict(data, **kwargs)<br/>Returns predictions"]
        PredictRaw["raw_score=True<br/>Raw scores"]
        PredictLeaf["pred_leaf=True<br/>Leaf indices"]
        PredictContrib["pred_contrib=True<br/>SHAP values"]
    end
    
    subgraph "Evaluation Methods"
        EvalTrain["eval_train(feval=None)"]
        EvalValid["eval_valid(feval=None)"]
    end
    
    subgraph "Persistence Methods"
        SaveModel["save_model(filename)"]
        ModelToString["model_to_string()"]
        ModelFromString["model_from_string(model_str)"]
    end
```

Sources: [python-package/lightgbm/basic.py:2200-2250](), [python-package/lightgbm/basic.py:2800-3000](), [python-package/lightgbm/basic.py:3200-3400]()

**Usage Pattern:**

The typical low-level training pattern is:
1. Create `Dataset` from training data
2. Instantiate `Booster` with parameters and training Dataset
3. Call `Booster.update()` in a loop for each boosting iteration
4. Evaluate with `Booster.eval_train()` or `Booster.eval_valid()`
5. Predict with `Booster.predict()`

Sources: [tests/python_package_test/test_basic.py:21-96]()

### Dataset Class

The `Dataset` class represents training or validation data with associated metadata.

**Key Attributes:**
- `_handle` - Opaque pointer to C++ Dataset object
- `data` - Feature matrix (numpy array, DataFrame, sparse matrix, or Sequence)
- `label` - Target values
- `weight` - Sample weights
- `group` - Group/query identifiers (for ranking)
- `init_score` - Initial prediction scores

**Construction Flow:**

```mermaid
graph TB
    Init["Dataset.__init__()<br/>(stores raw data)"]
    Construct["Dataset.construct()<br/>(calls C API)"]
    
    CheckData["_data_from_pandas()<br/>or validate numpy/sparse"]
    ProcessParams["_update_params()<br/>merge parameters"]
    CallC["LGBM_DatasetCreateFromMat<br/>or LGBM_DatasetCreateFromCSR"]
    SetFields["set_label(), set_weight()<br/>set_group(), set_init_score()"]
    
    Init --> Construct
    Construct --> CheckData
    Construct --> ProcessParams
    Construct --> CallC
    Construct --> SetFields
```

Sources: [python-package/lightgbm/basic.py:1500-1600](), [python-package/lightgbm/basic.py:1800-2000]()

**Reference Dataset Pattern:**

Validation datasets use a reference to the training dataset to ensure consistent feature binning:

```python
train_data = lgb.Dataset(X_train, label=y_train)
valid_data = lgb.Dataset(X_valid, label=y_valid, reference=train_data)
# or
valid_data = train_data.create_valid(X_valid, label=y_valid)
```

Sources: [python-package/lightgbm/basic.py:2100-2150]()

### _InnerPredictor Class

The `_InnerPredictor` class is an optimized prediction-only representation of a trained model.

**Purpose:**
- Reduce memory overhead by discarding training-specific data structures
- Faster loading from saved model files
- Cannot be used for continued training or evaluation

**Creation Methods:**

| Method | Source | Use Case |
|--------|--------|----------|
| `from_booster()` | Existing Booster | Convert after training |
| `from_model_file()` | Model file | Load for prediction only |

When `keep_training_booster=False` in `train()`, the returned Booster is automatically converted to `_InnerPredictor` via `model_from_string(model_to_string())`.

Sources: [python-package/lightgbm/basic.py:981-1093](), [python-package/lightgbm/engine.py:351-353]()

## Training Workflow

### Functional API: train()

The `train()` function in `engine.py` implements the main training loop:

```mermaid
graph TB
    Start["train(params, train_set, ...)"]
    
    ValidateInput["Validate train_set is Dataset"]
    ResolveParams["Resolve num_iterations<br/>from params or num_boost_round"]
    SetupPredictor["Setup _InnerPredictor<br/>if init_model provided"]
    
    CreateBooster["Booster(params, train_set)"]
    AddValidSets["booster.add_valid(valid_set)"]
    
    SetupCallbacks["Setup callbacks<br/>(early_stopping, etc.)"]
    
    LoopStart["for i in range(iterations)"]
    CallbacksBefore["Execute before_iteration callbacks"]
    UpdateBooster["booster.update(fobj)"]
    EvalSets["Evaluate on validation sets"]
    CallbacksAfter["Execute after_iteration callbacks"]
    CheckEarlyStop{"Early stopping<br/>triggered?"}
    
    ConvertModel["Convert to _InnerPredictor<br/>if not keep_training_booster"]
    ReturnBooster["return booster"]
    
    Start --> ValidateInput
    ValidateInput --> ResolveParams
    ResolveParams --> SetupPredictor
    SetupPredictor --> CreateBooster
    CreateBooster --> AddValidSets
    AddValidSets --> SetupCallbacks
    
    SetupCallbacks --> LoopStart
    LoopStart --> CallbacksBefore
    CallbacksBefore --> UpdateBooster
    UpdateBooster --> EvalSets
    EvalSets --> CallbacksAfter
    CallbacksAfter --> CheckEarlyStop
    CheckEarlyStop -->|No| LoopStart
    CheckEarlyStop -->|Yes| ConvertModel
    
    ConvertModel --> ReturnBooster
```

Sources: [python-package/lightgbm/engine.py:109-354]()

**Key Parameters:**

- `params` - Dictionary of training parameters (objective, num_leaves, learning_rate, etc.)
- `train_set` - Dataset object with training data
- `num_boost_round` - Number of boosting iterations (default: 100)
- `valid_sets` - List of Dataset objects for validation
- `feval` - Custom evaluation function(s)
- `init_model` - Path to model file or Booster for continued training
- `callbacks` - List of callback functions

Sources: [python-package/lightgbm/engine.py:120-168]()

### Cross-Validation: cv()

The `cv()` function performs k-fold cross-validation:

```mermaid
graph TB
    CVStart["cv(params, train_set, nfold=5, ...)"]
    
    MakeFolds["_make_n_folds()<br/>Split data into k folds"]
    
    CreateCVBooster["CVBooster()"]
    
    FoldLoop["for each fold"]
    CreateTrainSet["Create training Dataset<br/>(k-1 folds)"]
    CreateValidSet["Create validation Dataset<br/>(1 fold)"]
    CreateBooster["Create Booster for fold"]
    AddToCV["Add to CVBooster.boosters"]
    
    IterLoop["for iteration"]
    UpdateAll["Update all fold boosters"]
    EvalAll["Evaluate all fold boosters"]
    AggregateMetrics["Aggregate metrics<br/>(mean, stddev)"]
    CallCallbacks["Execute callbacks"]
    
    ReturnCV["return CVBooster"]
    
    CVStart --> MakeFolds
    MakeFolds --> CreateCVBooster
    CreateCVBooster --> FoldLoop
    FoldLoop --> CreateTrainSet
    CreateTrainSet --> CreateValidSet
    CreateValidSet --> CreateBooster
    CreateBooster --> AddToCV
    AddToCV --> IterLoop
    
    IterLoop --> UpdateAll
    UpdateAll --> EvalAll
    EvalAll --> AggregateMetrics
    AggregateMetrics --> CallCallbacks
    CallCallbacks --> IterLoop
    
    IterLoop --> ReturnCV
```

Sources: [python-package/lightgbm/engine.py:522-700]()

The `CVBooster` class holds multiple Booster objects (one per fold) and redirects method calls to all of them, returning results as a list.

Sources: [python-package/lightgbm/engine.py:356-429]()

## Scikit-learn Interface

### LGBMModel Base Class

The `LGBMModel` class in `sklearn.py` provides the scikit-learn compatible interface. All estimators inherit from it:

```mermaid
graph TB
    subgraph "Inheritance Hierarchy"
        LGBMModel["LGBMModel<br/>BaseEstimator"]
        
        LGBMClassifier["LGBMClassifier<br/>LGBMModel, ClassifierMixin"]
        LGBMRegressor["LGBMRegressor<br/>LGBMModel, RegressorMixin"]
        LGBMRanker["LGBMRanker<br/>LGBMModel"]
    end
    
    subgraph "Key Methods"
        Init["__init__(**kwargs)<br/>Store parameters"]
        Fit["fit(X, y, **kwargs)<br/>Delegate to train()"]
        Predict["predict(X, **kwargs)<br/>Delegate to booster"]
        PredictProba["predict_proba(X)<br/>(Classifier only)"]
        Score["score(X, y)<br/>accuracy/r2"]
    end
    
    LGBMModel --> LGBMClassifier
    LGBMModel --> LGBMRegressor
    LGBMModel --> LGBMRanker
    
    LGBMModel --> Init
    LGBMModel --> Fit
    LGBMModel --> Predict
    LGBMClassifier --> PredictProba
    LGBMModel --> Score
```

Sources: [python-package/lightgbm/sklearn.py:532-677]()

### fit() Method Implementation

The `fit()` method converts input data to Dataset and delegates to `engine.train()`:

1. Validate and prepare input data (X, y, sample_weight, etc.)
2. Handle categorical features
3. Create Dataset objects for training and validation
4. Wrap custom objective/eval functions for signature compatibility
5. Call `engine.train()` with constructed datasets
6. Store trained Booster and metadata (feature names, classes, etc.)

Sources: [python-package/lightgbm/sklearn.py:683-871]()

**Objective and Eval Function Wrappers:**

Custom functions in scikit-learn API accept `(y_true, y_pred)` signatures, but `engine.train()` expects `(preds, dataset)`. The wrappers `_ObjectiveFunctionWrapper` and `_EvalFunctionWrapper` bridge this gap:

```mermaid
graph LR
    UserObj["User: objective(y_true, y_pred)"]
    Wrapper["_ObjectiveFunctionWrapper"]
    EngineFormat["Engine: fobj(preds, dataset)"]
    
    UserObj --> Wrapper
    Wrapper --> EngineFormat
    
    ExtractLabel["Extract dataset.get_label()"]
    CallUser["Call user function"]
    
    EngineFormat --> ExtractLabel
    ExtractLabel --> CallUser
```

Sources: [python-package/lightgbm/sklearn.py:155-240](), [python-package/lightgbm/sklearn.py:242-321]()

### Validation Set Handling

The scikit-learn interface supports multiple validation sets via `eval_X` and `eval_y` parameters (or deprecated `eval_set`):

```python
# Single validation set
model.fit(X_train, y_train, eval_X=X_val, eval_y=y_val)

# Multiple validation sets
model.fit(X_train, y_train, 
          eval_X=(X_val1, X_val2), 
          eval_y=(y_val1, y_val2),
          eval_names=['val1', 'val2'])
```

Sources: [python-package/lightgbm/sklearn.py:496-530]()

## Dask Distributed Training

### Architecture Overview

Dask integration enables distributed training on clusters:

```mermaid
graph TB
    subgraph "Client Side"
        UserCode["user: dclf.fit(dX, dy)"]
        DaskModel["DaskLGBMClassifier"]
    end
    
    subgraph "Scheduler Coordination"
        AssignPorts["_assign_open_ports_to_workers()"]
        ScatterParts["Scatter data partitions<br/>to workers"]
        SubmitTrain["Submit _train_part()<br/>to each worker"]
    end
    
    subgraph "Worker 1"
        W1Data["Local data partition"]
        W1Network["Network setup<br/>local_listen_port"]
        W1Train["_train_part()<br/>Local training"]
        W1Model["Local LGBMModel"]
    end
    
    subgraph "Worker 2"
        W2Data["Local data partition"]
        W2Network["Network setup<br/>local_listen_port"]
        W2Train["_train_part()<br/>Local training"]
        W2Model["Local LGBMModel"]
    end
    
    subgraph "Aggregation"
        GatherModels["Gather trained models"]
        ConsensusModel["Consensus model<br/>(all workers converge)"]
    end
    
    UserCode --> DaskModel
    DaskModel --> AssignPorts
    AssignPorts --> ScatterParts
    ScatterParts --> SubmitTrain
    
    SubmitTrain --> W1Data
    SubmitTrain --> W2Data
    
    W1Data --> W1Network
    W1Network --> W1Train
    W1Train --> W1Model
    
    W2Data --> W2Network
    W2Network --> W2Train
    W2Train --> W2Model
    
    W1Model --> GatherModels
    W2Model --> GatherModels
    GatherModels --> ConsensusModel
```

Sources: [python-package/lightgbm/dask.py:670-850]()

### _train_part() Worker Function

Each worker executes `_train_part()` which:

1. Concatenates its assigned data partitions
2. Constructs local Dataset objects
3. Configures network parameters (machines list, local port)
4. Creates and trains a local LGBMModel instance
5. Frees network resources after training

The network configuration enables workers to communicate for distributed tree learning (data parallel, feature parallel, or voting parallel modes).

Sources: [python-package/lightgbm/dask.py:187-376]()

### Evaluation Set Handling in Dask

Dask training supports evaluation sets that may be distributed across workers. Special sentinel values (`_DatasetNames.TRAINSET`, `_DatasetNames.SAMPLE_WEIGHT`, etc.) indicate when eval data should reference the training data to avoid duplication:

```python
# If eval data is training data, use sentinel
if eval_X is train_X:
    eval_set_parts.append(_DatasetNames.TRAINSET)
```

Workers detect these sentinels and construct appropriate local evaluation sets.

Sources: [python-package/lightgbm/dask.py:84-94](), [python-package/lightgbm/dask.py:256-326]()

## Callback System

### Callback Environment

Callbacks receive a `CallbackEnv` dataclass with training state:

| Field | Type | Description |
|-------|------|-------------|
| `model` | Booster or CVBooster | Current model being trained |
| `params` | dict | Training parameters |
| `iteration` | int | Current iteration (0-based) |
| `begin_iteration` | int | Starting iteration |
| `end_iteration` | int | Final iteration |
| `evaluation_result_list` | list or None | Evaluation results |

Sources: [python-package/lightgbm/callback.py:64-72]()

### Callback Execution Order

Callbacks have an `order` attribute and `before_iteration` flag:

- `before_iteration=True` callbacks execute before `Booster.update()`
- `before_iteration=False` callbacks execute after evaluation
- Lower `order` values execute first

Default orders:
- `reset_parameter`: order=10, before_iteration=True
- `log_evaluation`: order=10, before_iteration=False  
- `record_evaluation`: order=20, before_iteration=False
- `early_stopping`: order=30, before_iteration=False

Sources: [python-package/lightgbm/callback.py:93-107](), [python-package/lightgbm/engine.py:290-293]()

### Early Stopping Implementation

The `early_stopping()` callback monitors validation metrics and raises `EarlyStopException` when no improvement is detected:

```mermaid
graph TB
    Init["early_stopping(stopping_rounds=5)"]
    
    CheckEnabled{"Is stopping_rounds > 0?"}
    SetDisabled["enabled = False"]
    SetEnabled["enabled = True<br/>Initialize tracking"]
    
    Callback["__call__(env)"]
    CheckResults{"Has eval results?"}
    
    FindBest["Find best metric value"]
    Compare{"Better than<br/>best_score?"}
    UpdateBest["Update best_score<br/>best_iteration<br/>Reset counter"]
    IncrementCounter["Increment counter"]
    
    CheckStop{"counter >= stopping_rounds?"}
    RaiseException["Raise EarlyStopException"]
    Continue["Continue training"]
    
    Init --> CheckEnabled
    CheckEnabled -->|No| SetDisabled
    CheckEnabled -->|Yes| SetEnabled
    
    Callback --> CheckResults
    CheckResults -->|No| Continue
    CheckResults -->|Yes| FindBest
    
    FindBest --> Compare
    Compare -->|Yes| UpdateBest
    Compare -->|No| IncrementCounter
    
    IncrementCounter --> CheckStop
    CheckStop -->|Yes| RaiseException
    CheckStop -->|No| Continue
```

Sources: [python-package/lightgbm/callback.py:287-429]()

## Data Type Support

### Supported Input Formats

The Python package accepts diverse input formats through compatibility utilities:

| Format | Classes | Conversion Function |
|--------|---------|-------------------|
| NumPy arrays | `numpy.ndarray` | Direct C API call |
| Pandas DataFrames | `pandas.DataFrame` | `_data_from_pandas()` |
| Sparse matrices | `scipy.sparse.csr_matrix`, `csc_matrix` | Direct C API call |
| PyArrow tables | `pyarrow.Table` | `_export_arrow_to_c()` via C Data Interface |
| Custom sequences | `lightgbm.Sequence` | Batch-based construction |

Sources: [python-package/lightgbm/basic.py:827-873](), [python-package/lightgbm/basic.py:445-471]()

### Categorical Feature Handling

Pandas categorical columns are automatically detected and passed to LightGBM:

```python
# Automatic detection
df = pd.DataFrame({'cat_col': pd.Categorical(['a', 'b', 'a'])})
ds = lgb.Dataset(df, categorical_feature='auto')  # Detects cat_col

# Manual specification
ds = lgb.Dataset(df, categorical_feature=['cat_col'])
```

The `_data_from_pandas()` function converts categorical codes to integer values and stores category mappings.

Sources: [python-package/lightgbm/basic.py:845-872]()

### Sequence Interface for Large Data

The `Sequence` abstract class enables batch-wise data loading for datasets too large for memory:

```python
class CustomSequence(lgb.Sequence):
    def __init__(self, data_source):
        self.data_source = data_source
        self.batch_size = 10000
    
    def __getitem__(self, idx):
        # Load data on-demand for index/slice/list
        return self.data_source[idx]
    
    def __len__(self):
        return len(self.data_source)
```

LightGBM constructs the Dataset by calling `__getitem__()` with slices of size `batch_size`.

Sources: [python-package/lightgbm/basic.py:915-979](), [tests/python_package_test/test_basic.py:141-176]()

## Parameter Management

### Parameter Aliases

LightGBM supports multiple names for the same parameter. The `_ConfigAliases` class manages these mappings:

```python
# All equivalent
params = {'num_iterations': 100}
params = {'num_boost_round': 100}
params = {'n_estimators': 100}
params = {'num_trees': 100}
```

The `_choose_param_value()` function resolves conflicts by preferring the main parameter name.

Sources: [python-package/lightgbm/basic.py:589-695](), [python-package/lightgbm/engine.py:53-107]()

### Parameter Validation and Defaults

Parameters are validated at different levels:

1. **Python level**: Type checking and range validation in sklearn estimators
2. **C API level**: The C++ core validates parameter consistency
3. **Default inference**: Objectives are inferred from task type (binary, multiclass, regression)

Sources: [python-package/lightgbm/sklearn.py:559-640]()

## C API Integration Points

### Handle Management

Python classes maintain opaque pointers (`_handle`) to C++ objects:

- `Booster._handle` → `_BoosterHandle` (ctypes.c_void_p)
- `Dataset._handle` → `_DatasetHandle` (ctypes.c_void_p)

The `__del__()` methods call corresponding C API free functions:
- `LGBM_BoosterFree()`
- `LGBM_DatasetFree()`

Sources: [python-package/lightgbm/basic.py:67-68](), [python-package/lightgbm/basic.py:1087-1092]()

### Thread Safety

The C API is designed to be thread-safe for prediction but not for training. The Python package:

- Allows concurrent predictions on the same Booster
- Does not support concurrent training on the same Booster
- Uses thread-local state for logging callbacks

Sources: [python-package/lightgbm/basic.py:295-307]()

### Error Handling

C API functions return integer status codes. The `_safe_call()` utility checks these and raises `LightGBMError` with messages from `LGBM_GetLastError()`:

```python
def _safe_call(ret: int) -> None:
    if ret != 0:
        raise LightGBMError(_LIB.LGBM_GetLastError().decode('utf-8'))
```

Sources: [python-package/lightgbm/basic.py:312-321]()

### Data Transfer

Numeric data is transferred via ctypes pointers with type information:

```python
ptr_data, type_data, data_array = _c_float_array(data)
_safe_call(_LIB.LGBM_DatasetSetField(
    handle,
    field_name,
    ptr_data,
    len(data),
    type_data
))
```

The `_c_float_array()` and `_c_int_array()` functions return appropriate pointers for float32/64 and int32/64 types.

Sources: [python-package/lightgbm/basic.py:751-791]()

---

# Page: Core Classes: Booster and Dataset

# Core Classes: Booster and Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python-package/lightgbm/basic.py](python-package/lightgbm/basic.py)
- [python-package/lightgbm/callback.py](python-package/lightgbm/callback.py)
- [python-package/lightgbm/compat.py](python-package/lightgbm/compat.py)
- [python-package/lightgbm/dask.py](python-package/lightgbm/dask.py)
- [python-package/lightgbm/engine.py](python-package/lightgbm/engine.py)
- [python-package/lightgbm/sklearn.py](python-package/lightgbm/sklearn.py)
- [tests/python_package_test/test_basic.py](tests/python_package_test/test_basic.py)
- [tests/python_package_test/test_callback.py](tests/python_package_test/test_callback.py)
- [tests/python_package_test/test_dask.py](tests/python_package_test/test_dask.py)
- [tests/python_package_test/test_engine.py](tests/python_package_test/test_engine.py)
- [tests/python_package_test/test_sklearn.py](tests/python_package_test/test_sklearn.py)
- [tests/python_package_test/utils.py](tests/python_package_test/utils.py)

</details>



## Purpose and Scope

This page documents the two fundamental Python classes in LightGBM's core API: `Dataset` and `Booster`, along with the `_InnerPredictor` helper class. These classes form the foundation for all LightGBM training and prediction workflows.

- `Dataset`: Handles data preprocessing, feature binning, and metadata management
- `Booster`: Manages model training, prediction, and persistence
- `_InnerPredictor`: Provides optimized prediction interface for deployed models

For information about the scikit-learn compatible estimators (e.g., `LGBMClassifier`, `LGBMRegressor`), see [Scikit-learn Interface](#3.3). For the training orchestration functions (`train()`, `cv()`), see [Training Engine and Callbacks](#3.2).

---

## Dataset Class

### Overview

The `Dataset` class is the data container used by LightGBM for training and evaluation. It performs critical preprocessing steps including feature binning, categorical encoding, and feature bundling before training begins.

**Class Definition:** [python-package/lightgbm/basic.py:1916-2767]()

```mermaid
graph TB
    subgraph "Dataset Construction"
        Input["Input Data<br/>(numpy, pandas, scipy,<br/>pyarrow, file path)"]
        Dataset["Dataset Object"]
        CHandle["_DatasetHandle<br/>(C API pointer)"]
    end
    
    subgraph "Preprocessing Steps"
        Binning["Feature Binning<br/>(BinMapper in C++)"]
        Categorical["Categorical Encoding<br/>(integer codes)"]
        Bundling["Feature Bundling<br/>(FeatureGroup in C++)"]
    end
    
    subgraph "Metadata Fields"
        Label["label"]
        Weight["weight"]
        Group["group (ranking)"]
        InitScore["init_score"]
        Position["position"]
    end
    
    Input --> Dataset
    Dataset --> Binning
    Dataset --> Categorical
    Dataset --> Bundling
    Dataset --> CHandle
    
    Dataset -.->|"set_field()"| Label
    Dataset -.->|"set_field()"| Weight
    Dataset -.->|"set_field()"| Group
    Dataset -.->|"set_field()"| InitScore
    Dataset -.->|"set_field()"| Position
```

**Sources:** [python-package/lightgbm/basic.py:1916-2767](), [python-package/lightgbm/basic.py:827-872]()

### Construction from Multiple Data Formats

The `Dataset` constructor accepts data in multiple formats through the `data` parameter:

| Data Type | Description | Handled By |
|-----------|-------------|------------|
| `np.ndarray` | 2D NumPy array | Direct C API call |
| `pd.DataFrame` | Pandas DataFrame with automatic categorical detection | `_data_from_pandas()` |
| `scipy.sparse.spmatrix` | Sparse matrices (CSR/CSC) | Direct C API call |
| `pa.Table` | PyArrow Table | Arrow C Data Interface |
| `str` / `Path` | File path (LibSVM, CSV, TSV) | Direct C API call |
| `Sequence` | Custom lazy-loading sequence | Batch reading protocol |
| `List[Sequence]` | Multiple sequences (for distributed scenarios) | Concatenation logic |

**Key Constructor Parameters:**

```python
Dataset(
    data,                    # Input data in various formats
    label=None,              # Target values
    reference=None,          # Reference dataset for validation sets
    weight=None,             # Sample weights
    group=None,              # Query groups (for ranking)
    init_score=None,         # Initial predictions
    feature_name='auto',     # Feature names
    categorical_feature='auto',  # Categorical feature indices/names
    params=None,             # Dataset construction parameters
    free_raw_data=True       # Whether to free raw data after construction
)
```

**Sources:** [python-package/lightgbm/basic.py:1916-2090](), [python-package/lightgbm/basic.py:827-872]()

### Feature Preprocessing Pipeline

#### Categorical Feature Handling

When using pandas DataFrames with `pd.CategoricalDtype` columns:

1. Categories are extracted and stored in `pandas_categorical`
2. Categorical codes are computed (`.cat.codes`)
3. Missing categories are encoded as `-1` (treated as missing)
4. The `categorical_feature='auto'` parameter automatically detects unordered categoricals

```mermaid
graph LR
    PandasDF["pd.DataFrame<br/>with categorical cols"]
    ExtractCat["Extract Categories<br/>(list per column)"]
    EncodeCodes["Encode to Codes<br/>(-1 for missing)"]
    PassToC["Pass to C API<br/>with categorical_feature"]
    
    PandasDF --> ExtractCat
    ExtractCat --> EncodeCodes
    EncodeCodes --> PassToC
```

**Sources:** [python-package/lightgbm/basic.py:827-872](), [python-package/lightgbm/basic.py:845-860]()

#### Feature Binning

Feature binning (discretization) is performed in the C++ core during dataset construction:

- Continuous features are discretized into bins (default: `max_bin=255`)
- Binning reduces memory usage and speeds up tree construction
- The `BinMapper` in C++ handles the mapping from raw values to bin indices
- Validation datasets reuse the binning from the training dataset (via `reference` parameter)

**Configuration Parameters:**
- `max_bin`: Maximum number of bins per feature (default: 255)
- `min_data_in_bin`: Minimum data count in one bin (default: 3)
- `bin_construct_sample_cnt`: Number of samples for bin construction (default: 200000)

**Sources:** [python-package/lightgbm/basic.py:2149-2191](), [tests/python_package_test/test_basic.py:178-243]()

### Field Management

The `Dataset` class manages several metadata fields beyond the feature matrix:

#### Setting Fields

```python
# Set label (target variable)
dataset.set_label(y_train)

# Set sample weights
dataset.set_weight(sample_weights)

# Set query groups for ranking (run-length encoding)
dataset.set_group([10, 20, 30])  # 3 queries with 10, 20, 30 docs each

# Set initial predictions (for continued training)
dataset.set_init_score(init_predictions)

# Set position (for position-biased ranking)
dataset.set_position(positions)
```

**Internal Implementation:** All field setters call `_set_field()` which maps to C API functions like `LGBM_DatasetSetField()`.

**Sources:** [python-package/lightgbm/basic.py:2373-2634]()

#### Getting Fields

```python
# Retrieve label
labels = dataset.get_label()

# Retrieve weight
weights = dataset.get_weight()

# Retrieve group
groups = dataset.get_group()
```

**Important:** Fields return `None` if not set, or `np.ndarray` if available.

**Sources:** [python-package/lightgbm/basic.py:2636-2767]()

### Reference Datasets for Validation

When creating validation datasets, they must share the same binning scheme as the training data. This is achieved through the `reference` parameter:

```python
# Create training dataset
train_data = lgb.Dataset(X_train, label=y_train)

# Create validation dataset with same binning
valid_data = lgb.Dataset(X_valid, label=y_valid, reference=train_data)

# Alternative: use create_valid() method
valid_data = train_data.create_valid(X_valid, label=y_valid)
```

**Reference Dataset Behavior:**
- Validation dataset inherits feature names and binning from reference
- Categorical feature mappings are shared
- Parameters (`params`) are copied from reference if not provided

```mermaid
graph TB
    TrainData["Training Dataset<br/>(constructs binning)"]
    ValidData["Validation Dataset<br/>(reference=train_data)"]
    
    BinMapper["BinMapper<br/>(created once)"]
    CatMapping["Categorical Mapping<br/>(shared)"]
    
    TrainData --> BinMapper
    TrainData --> CatMapping
    BinMapper -.->|"reused"| ValidData
    CatMapping -.->|"reused"| ValidData
    
    ValidData -->|"reference"| TrainData
```

**Sources:** [python-package/lightgbm/basic.py:2108-2130](), [python-package/lightgbm/basic.py:2132-2172]()

### Dataset Construction and Lazy Evaluation

Dataset construction is lazy by default - the C++ dataset object is only built when needed (e.g., during training). You can force construction:

```python
# Lazy construction (deferred until training)
dataset = lgb.Dataset(X, label=y)

# Explicit construction
dataset.construct()

# Check if constructed
if dataset._handle is not None:
    print("Dataset is constructed")
```

**Construction Process:**
1. `_lazy_init()` creates the `_DatasetHandle` via C API
2. Feature binning and bundling occur in C++
3. Metadata fields are set via `LGBM_DatasetSetField()`
4. Raw data can be freed if `free_raw_data=True`

**Sources:** [python-package/lightgbm/basic.py:2192-2291]()

### Persistence

#### Binary Format

```python
# Save to binary format (fastest for large datasets)
dataset.save_binary('train_data.bin')

# Load from binary format
dataset = lgb.Dataset('train_data.bin')
```

Binary format preserves:
- Feature binning information
- Categorical encodings
- All metadata fields
- Feature names

#### Data Subset

```python
# Create subset using row indices
subset = dataset.subset([0, 1, 2, 100, 101])  # Creates new Dataset

# Useful for stratified sampling or CV folds
```

**Sources:** [python-package/lightgbm/basic.py:2293-2324](), [python-package/lightgbm/basic.py:2326-2371]()

---

## Booster Class

### Overview

The `Booster` class represents a trained LightGBM model and provides methods for training iterations, prediction, evaluation, and model persistence. It directly interfaces with the C++ gradient boosting implementation.

**Class Definition:** [python-package/lightgbm/basic.py:3256-4173]()

```mermaid
graph TB
    subgraph "Booster Lifecycle"
        Init["Initialization<br/>Booster(params, train_set)"]
        Train["Training Loop<br/>update() called N times"]
        Eval["Evaluation<br/>eval_train(), eval_valid()"]
        Predict["Prediction<br/>predict(X)"]
        Save["Persistence<br/>save_model()"]
    end
    
    subgraph "C API Interaction"
        Handle["_BoosterHandle<br/>(opaque C pointer)"]
        UpdateCall["LGBM_BoosterUpdateOneIter()"]
        PredictCall["LGBM_BoosterPredictForMat()"]
    end
    
    Init --> Train
    Train --> Eval
    Eval --> Train
    Train --> Predict
    Predict --> Save
    
    Init -.->|"creates"| Handle
    Train -.->|"calls"| UpdateCall
    Predict -.->|"calls"| PredictCall
```

**Sources:** [python-package/lightgbm/basic.py:3256-3450]()

### Construction and Initialization

#### From Dataset

```python
params = {
    'objective': 'binary',
    'metric': 'auc',
    'num_leaves': 31,
    'learning_rate': 0.05
}

train_data = lgb.Dataset(X_train, label=y_train)
booster = lgb.Booster(params=params, train_set=train_data)

# Can add validation sets
valid_data = lgb.Dataset(X_valid, label=y_valid, reference=train_data)
booster.add_valid(valid_data, 'validation')
```

**Sources:** [python-package/lightgbm/basic.py:3256-3450](), [tests/python_package_test/test_basic.py:21-46]()

#### From Model File

```python
# Load pre-trained model
booster = lgb.Booster(model_file='model.txt')

# Or from model string
with open('model.txt', 'r') as f:
    model_str = f.read()
booster = lgb.Booster(model_str=model_str)
```

**Model File Format:** Text-based format containing tree structures, parameters, and metadata. Can be loaded by any LightGBM API (Python, R, CLI).

**Sources:** [python-package/lightgbm/basic.py:3291-3324]()

### Training Workflow

The training process involves repeated calls to `update()`:

```python
# Manual training loop
for i in range(num_boost_round):
    booster.update()
    
    # Optional: evaluate on validation set
    if i % 10 == 0:
        train_result = booster.eval_train()
        valid_result = booster.eval_valid()
        print(f"[{i}] Train: {train_result}, Valid: {valid_result}")
```

**What `update()` Does:**
1. Calls `LGBM_BoosterUpdateOneIter()` in C API
2. Computes gradients using objective function
3. Builds one tree (or multiple trees per iteration for multiclass/multi-output)
4. Updates internal score predictions

**Custom Objective Function:**

```python
def custom_objective(preds, train_data):
    """Custom objective function.
    
    Returns:
        grad: gradient (1D or 2D array)
        hess: hessian (1D or 2D array)
    """
    labels = train_data.get_label()
    grad = preds - labels
    hess = np.ones_like(grad)
    return grad, hess

# Use in update
booster.update(fobj=custom_objective)
```

**Sources:** [python-package/lightgbm/basic.py:3572-3622](), [python-package/lightgbm/engine.py:296-353]()

### Prediction Methods

The `Booster` provides flexible prediction with multiple output formats:

#### Standard Prediction

```python
# Standard prediction (transformed output)
preds = booster.predict(X_test)

# For binary: probabilities [0, 1]
# For multiclass: probabilities [n_samples, n_classes]
# For regression: continuous values
```

#### Raw Score Prediction

```python
# Raw scores (before sigmoid/softmax)
raw_preds = booster.predict(X_test, raw_score=True)

# Useful for custom calibration or threshold tuning
```

#### Leaf Index Prediction

```python
# Get leaf index for each tree
leaf_indices = booster.predict(X_test, pred_leaf=True)
# Shape: [n_samples, n_trees] for single-output
#        [n_samples, n_trees * n_classes] for multiclass
```

**Use Cases:**
- Feature engineering: use leaf indices as categorical features
- Model interpretation: analyze which leaves are used
- Ensemble methods: combine with other models

#### Feature Contribution Prediction (SHAP Values)

```python
# Get SHAP-style feature contributions
contribs = booster.predict(X_test, pred_contrib=True)
# Shape: [n_samples, n_features + 1]
# Last column is the expected value (base prediction)
```

**Note:** For more advanced SHAP analysis (interaction values, etc.), use the `shap` package.

**Sources:** [python-package/lightgbm/basic.py:3624-3981]()

### Prediction Optimization Techniques

#### Early Stopping During Prediction

```python
# Stop prediction early if confidence is high
preds = booster.predict(
    X_test,
    pred_early_stop=True,
    pred_early_stop_freq=5,      # Check every 5 iterations
    pred_early_stop_margin=1.5   # Stop if margin > 1.5
)
```

**When to Use:** Large models where full prediction is expensive and early confidence is acceptable.

**Sources:** [python-package/lightgbm/basic.py:1100-1271](), [tests/python_package_test/test_engine.py:487-502]()

#### Start and Number of Iterations

```python
# Use only first 10 trees
preds = booster.predict(X_test, num_iteration=10)

# Use trees from iteration 10 to 20
preds = booster.predict(X_test, start_iteration=10, num_iteration=10)

# Use best iteration from early stopping
preds = booster.predict(X_test, num_iteration=booster.best_iteration)
```

**Sources:** [python-package/lightgbm/basic.py:3624-3696]()

### Model Evaluation

```python
# Evaluate on training data
train_result = booster.eval_train(feval=None)
# Returns: [('training', 'metric_name', value, is_higher_better), ...]

# Evaluate on validation data
valid_result = booster.eval_valid(feval=None)
# Returns: [('valid_0', 'metric_name', value, is_higher_better), ...]

# Custom evaluation function
def custom_metric(preds, train_data):
    labels = train_data.get_label()
    # Calculate your metric
    return 'my_metric', metric_value, is_higher_better

result = booster.eval_train(feval=custom_metric)
```

**Sources:** [python-package/lightgbm/basic.py:3983-4064]()

### Model Persistence and Serialization

#### Save and Load Model Files

```python
# Save to text file (human-readable)
booster.save_model('model.txt')

# Save with specific options
booster.save_model(
    'model.txt',
    num_iteration=50,        # Save only first 50 iterations
    start_iteration=0,       # Start from first iteration
    importance_type='gain'   # Feature importance type to save
)

# Load model
booster = lgb.Booster(model_file='model.txt')
```

**Model File Contents:**
- Model parameters
- Tree structures (splits, leaf values)
- Feature names
- Categorical mappings
- Pandas categorical information (if applicable)

#### Model String Serialization

```python
# Convert to string (JSON format)
model_str = booster.model_to_string()

# Load from string
booster = lgb.Booster(model_str=model_str)
```

**Sources:** [python-package/lightgbm/basic.py:3452-3560]()

### Feature Importance

```python
# Feature importance by split count
importance_split = booster.feature_importance(importance_type='split')

# Feature importance by gain
importance_gain = booster.feature_importance(importance_type='gain')

# Returns numpy array with shape [n_features]
# Indices correspond to feature order in training data
```

**Sources:** [python-package/lightgbm/basic.py:4074-4102]()

### Model Introspection

```python
# Get model information
num_trees = booster.num_trees()
current_iter = booster.current_iteration()
num_features = booster.num_feature()

# Get feature names
feature_names = booster.feature_name()

# Dump model to dict/JSON (detailed tree structure)
model_dict = booster.dump_model()
```

**Model Dictionary Structure:**

```python
{
    'name': 'tree',
    'version': 'v3',
    'num_class': 1,
    'num_tree_per_iteration': 1,
    'feature_names': ['feature_0', 'feature_1', ...],
    'tree_info': [
        {
            'tree_index': 0,
            'tree_structure': {
                'split_feature': 5,
                'threshold': 0.5,
                'left_child': {...},
                'right_child': {...}
            }
        },
        ...
    ]
}
```

**Sources:** [python-package/lightgbm/basic.py:4104-4173]()

---

## _InnerPredictor Class

### Purpose and Design

The `_InnerPredictor` class is an internal optimization for prediction-only workflows. It provides:

1. **Memory Efficiency**: Avoids storing training metadata
2. **Serialization Optimization**: Smaller pickle files
3. **Prediction Performance**: Direct access to C API without overhead

**Key Characteristics:**
- Cannot be used for further training
- Cannot call `eval()`, `eval_train()`, or `eval_valid()` methods
- Can be created from `Booster` or model file
- **Not part of public API** (prefixed with `_`)

**Class Definition:** [python-package/lightgbm/basic.py:981-1276]()

```mermaid
graph TB
    subgraph "Booster to _InnerPredictor Conversion"
        Booster["Booster<br/>(full model)"]
        ModelString["Model String<br/>(serialization)"]
        InnerPred["_InnerPredictor<br/>(prediction only)"]
    end
    
    subgraph "Creation Paths"
        FromBooster["from_booster()<br/>classmethod"]
        FromFile["from_model_file()<br/>classmethod"]
    end
    
    subgraph "Use Cases"
        Prediction["Prediction Only"]
        ContinuedTraining["Init Model for<br/>Continued Training"]
        MemoryOpt["Memory Optimization<br/>(large models)"]
    end
    
    Booster --> FromBooster
    Booster --> ModelString
    ModelString --> FromFile
    FromBooster --> InnerPred
    FromFile --> InnerPred
    
    InnerPred --> Prediction
    InnerPred --> ContinuedTraining
    InnerPred --> MemoryOpt
```

**Sources:** [python-package/lightgbm/basic.py:981-1055]()

### Creation from Booster

```python
# Create Booster
booster = lgb.Booster(params, train_set)
# ... train the model ...

# Convert to _InnerPredictor
predictor = lgb.basic._InnerPredictor.from_booster(
    booster=booster,
    pred_parameter={}
)

# Now use for prediction only
preds = predictor.predict(X_test)
```

**What Gets Transferred:**
- Model handle (C API pointer)
- Pandas categorical information
- Prediction parameters
- Number of classes

**What Gets Lost:**
- Training dataset reference
- Evaluation capability
- Update capability

**Sources:** [python-package/lightgbm/basic.py:1027-1054]()

### Creation from Model File

```python
# Load directly as _InnerPredictor
predictor = lgb.basic._InnerPredictor.from_model_file(
    model_file='model.txt',
    pred_parameter={'num_threads': 4}
)

preds = predictor.predict(X_test)
```

**Use Case:** Production inference where training capabilities are not needed.

**Sources:** [python-package/lightgbm/basic.py:1056-1085]()

### Use in train() Function

The `train()` function uses `_InnerPredictor` by default (unless `keep_training_booster=True`):

```python
# In engine.py train() function
if not keep_training_booster:
    # Convert to _InnerPredictor before returning
    booster.model_from_string(booster.model_to_string()).free_dataset()
```

**Rationale:**
- Reduces memory for large models (no dataset reference)
- Prevents accidental misuse (can't call `eval()` on returned model)
- Still allows prediction and model persistence

**Sources:** [python-package/lightgbm/engine.py:351-353]()

### Memory Management

```python
# Explicitly managed C++ handle
class _InnerPredictor:
    def __init__(self, booster_handle, ..., manage_handle):
        self._handle = booster_handle
        self.__is_manage_handle = manage_handle
    
    def __del__(self):
        if self.__is_manage_handle:
            _safe_call(_LIB.LGBM_BoosterFree(self._handle))
```

**Handle Management:**
- `manage_handle=True`: `_InnerPredictor` owns the C++ object, will free it on deletion
- `manage_handle=False`: C++ object is owned elsewhere (e.g., by original `Booster`)

**Sources:** [python-package/lightgbm/basic.py:992-1092]()

---

## Class Interaction Patterns

### Training Pipeline

```mermaid
graph TB
    RawData["Raw Data<br/>(numpy, pandas, etc)"]
    TrainDS["Training Dataset"]
    ValidDS["Validation Dataset"]
    Booster["Booster"]
    
    RawData -->|"lgb.Dataset()"| TrainDS
    RawData -->|"lgb.Dataset(reference=train)"| ValidDS
    
    TrainDS -->|"Booster(train_set=...)"| Booster
    ValidDS -->|"add_valid()"| Booster
    
    Booster -->|"update() loop"| Booster
    Booster -->|"eval_train()<br/>eval_valid()"| Booster
    
    Booster -->|"predict()"| Preds["Predictions"]
    Booster -->|"save_model()"| ModelFile["Model File"]
```

**Sources:** [python-package/lightgbm/engine.py:109-353](), [tests/python_package_test/test_basic.py:21-96]()

### Prediction Pipeline Variations

```mermaid
graph LR
    subgraph "Option 1: Direct Booster"
        B1["Booster"] --> P1["predict()"]
    end
    
    subgraph "Option 2: Via _InnerPredictor"
        B2["Booster"] --> IP["_InnerPredictor<br/>(from_booster)"]
        IP --> P2["predict()"]
    end
    
    subgraph "Option 3: Load from File"
        File["Model File"] --> B3["Booster<br/>(model_file=...)"]
        B3 --> P3["predict()"]
    end
    
    subgraph "Option 4: Direct _InnerPredictor"
        File2["Model File"] --> IP2["_InnerPredictor<br/>(from_model_file)"]
        IP2 --> P4["predict()"]
    end
```

**Sources:** [python-package/lightgbm/basic.py:981-1276](), [python-package/lightgbm/basic.py:3624-3981]()

### Dataset Reference Chain

```mermaid
graph TB
    Train["Training Dataset<br/>constructs bins"]
    Valid1["Validation Set 1<br/>reference=train"]
    Valid2["Validation Set 2<br/>reference=train"]
    
    BinMapper["BinMapper<br/>(shared)"]
    CatMap["Categorical Mapping<br/>(shared)"]
    FeatNames["Feature Names<br/>(shared)"]
    
    Train --> BinMapper
    Train --> CatMap
    Train --> FeatNames
    
    Valid1 -.->|"reference"| Train
    Valid2 -.->|"reference"| Train
    
    BinMapper -.->|"reused"| Valid1
    BinMapper -.->|"reused"| Valid2
    CatMap -.->|"reused"| Valid1
    CatMap -.->|"reused"| Valid2
    FeatNames -.->|"reused"| Valid1
    FeatNames -.->|"reused"| Valid2
```

**Sources:** [python-package/lightgbm/basic.py:2108-2172]()

### C API Boundary

The Python classes interact with C++ through a well-defined C API:

```mermaid
graph TB
    subgraph "Python Layer"
        PyDataset["Dataset<br/>(Python)"]
        PyBooster["Booster<br/>(Python)"]
        PyPredictor["_InnerPredictor<br/>(Python)"]
    end
    
    subgraph "C API Layer (src/c_api.cpp)"
        DatasetCreate["LGBM_DatasetCreateFrom*"]
        DatasetSetField["LGBM_DatasetSetField"]
        BoosterCreate["LGBM_BoosterCreate"]
        BoosterUpdate["LGBM_BoosterUpdateOneIter"]
        BoosterPredict["LGBM_BoosterPredictForMat"]
        BoosterSave["LGBM_BoosterSaveModel"]
    end
    
    subgraph "C++ Core"
        CppDataset["Dataset<br/>(C++)"]
        CppBooster["GBDT<br/>(C++)"]
        TreeLearner["TreeLearner<br/>(C++)"]
    end
    
    PyDataset -->|"ctypes"| DatasetCreate
    PyDataset -->|"ctypes"| DatasetSetField
    DatasetCreate --> CppDataset
    DatasetSetField --> CppDataset
    
    PyBooster -->|"ctypes"| BoosterCreate
    PyBooster -->|"ctypes"| BoosterUpdate
    PyBooster -->|"ctypes"| BoosterPredict
    PyBooster -->|"ctypes"| BoosterSave
    
    PyPredictor -->|"ctypes"| BoosterPredict
    
    BoosterCreate --> CppBooster
    BoosterUpdate --> CppBooster
    BoosterPredict --> CppBooster
    BoosterSave --> CppBooster
    
    CppBooster --> TreeLearner
    CppBooster --> CppDataset
```

**Sources:** [python-package/lightgbm/basic.py:67-68](), [python-package/lightgbm/libpath.py:1-104]()

---

## Advanced Topics

### Thread Safety

`Booster` and `Dataset` objects are **not thread-safe** for training operations:

- Multiple threads should not call `update()` on the same `Booster`
- However, prediction is thread-safe when using different `Booster` instances
- For parallel inference, create multiple `Booster` instances from the same model file

**Sources:** [python-package/lightgbm/basic.py:3256-3450]()

### Memory Management Best Practices

1. **Free raw data after construction:**
   ```python
   dataset = lgb.Dataset(X, label=y, free_raw_data=True)
   ```

2. **Use `_InnerPredictor` for large models in production:**
   ```python
   booster = lgb.train(params, train_set, keep_training_booster=False)
   # Returns _InnerPredictor, saves memory
   ```

3. **Free network resources in distributed training:**
   ```python
   booster.free_network()  # After distributed training completes
   ```

**Sources:** [python-package/lightgbm/basic.py:1916-2090](), [python-package/lightgbm/engine.py:351-353]()

### Custom Sequence for Large Datasets

For datasets too large to fit in memory, implement the `Sequence` interface:

```python
class MySequence(lgb.Sequence):
    def __init__(self, file_path):
        self.file_path = file_path
        self.batch_size = 4096
        
    def __getitem__(self, idx):
        # Load data on-demand
        if isinstance(idx, int):
            return self._load_row(idx)
        elif isinstance(idx, slice):
            return self._load_rows(idx.start, idx.stop)
    
    def __len__(self):
        return self._count_rows()

# Use in Dataset
dataset = lgb.Dataset(MySequence('data.bin'), label=y)
```

**Benefits:**
- Memory-efficient for huge datasets
- Data loaded in batches during binning
- Supports random access for sampling

**Sources:** [python-package/lightgbm/basic.py:915-979](), [tests/python_package_test/test_basic.py:141-243]()

---

## Summary

The `Dataset` and `Booster` classes form LightGBM's core Python API:

**Dataset:**
- Handles diverse input formats (numpy, pandas, sparse, Arrow, files)
- Performs feature preprocessing (binning, categorical encoding, bundling)
- Manages metadata (label, weight, group, init_score)
- Supports validation datasets via reference chains

**Booster:**
- Manages model training through `update()` iterations
- Provides flexible prediction modes (standard, raw, leaf, contribution)
- Supports model persistence (save/load, string serialization)
- Enables model introspection (feature importance, tree structure)

**_InnerPredictor:**
- Optimized prediction-only interface
- Reduces memory footprint for deployed models
- Used internally by `train()` function

These classes interact through a well-defined boundary with the C++ core, using ctypes to call C API functions while maintaining Pythonic interfaces.

---

# Page: Training Engine and Callbacks

# Training Engine and Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python-package/lightgbm/basic.py](python-package/lightgbm/basic.py)
- [python-package/lightgbm/callback.py](python-package/lightgbm/callback.py)
- [python-package/lightgbm/compat.py](python-package/lightgbm/compat.py)
- [python-package/lightgbm/dask.py](python-package/lightgbm/dask.py)
- [python-package/lightgbm/engine.py](python-package/lightgbm/engine.py)
- [python-package/lightgbm/sklearn.py](python-package/lightgbm/sklearn.py)
- [tests/python_package_test/test_basic.py](tests/python_package_test/test_basic.py)
- [tests/python_package_test/test_callback.py](tests/python_package_test/test_callback.py)
- [tests/python_package_test/test_dask.py](tests/python_package_test/test_dask.py)
- [tests/python_package_test/test_engine.py](tests/python_package_test/test_engine.py)
- [tests/python_package_test/test_sklearn.py](tests/python_package_test/test_sklearn.py)
- [tests/python_package_test/utils.py](tests/python_package_test/utils.py)

</details>



## Purpose and Scope

This page documents the Python training engine that orchestrates model training through the `train()` and `cv()` functions, and the callback system that provides extensibility during training. The training engine coordinates between the high-level Python API and the core C++ boosting algorithm, managing the training loop, validation sets, and iteration callbacks.

For information about the core `Booster` and `Dataset` classes used by the training engine, see [Core Classes: Booster and Dataset](#3.1). For the scikit-learn wrapper interface that builds on top of `train()`, see [Scikit-learn Interface](#3.3).

---

## Training Flow Architecture

The training engine is built around two main entry points in [python-package/lightgbm/engine.py]():

- **`train()`** [engine.py:109-354](): Single training run with optional validation sets
- **`cv()`** [engine.py:522+](): K-fold cross-validation training

Both functions follow a similar pattern: construct datasets, initialize booster(s), execute training loop with callbacks, and return trained model(s).

```mermaid
graph TB
    subgraph "User API"
        TrainFunc["train()"]
        CVFunc["cv()"]
    end
    
    subgraph "Training Orchestration"
        ChooseNumIter["_choose_num_iterations()<br/>Resolve num_boost_round"]
        PrepareDatasets["Prepare Datasets<br/>train_set, valid_sets"]
        ConstructBooster["Construct Booster<br/>or CVBooster"]
        TrainingLoop["Training Loop<br/>for i in range(iterations)"]
    end
    
    subgraph "Callback System"
        BeforeCallbacks["Before-iteration callbacks<br/>reset_parameter"]
        UpdateStep["booster.update()<br/>C++ boosting step"]
        Evaluation["Evaluate on validation sets<br/>booster.eval_valid()"]
        AfterCallbacks["After-iteration callbacks<br/>log_evaluation, record_evaluation,<br/>early_stopping"]
    end
    
    subgraph "Result"
        ReturnBooster["Return Booster<br/>with best_iteration, best_score"]
        EarlyStop["EarlyStopException<br/>breaks loop early"]
    end
    
    TrainFunc --> ChooseNumIter
    CVFunc --> ChooseNumIter
    ChooseNumIter --> PrepareDatasets
    PrepareDatasets --> ConstructBooster
    ConstructBooster --> TrainingLoop
    
    TrainingLoop --> BeforeCallbacks
    BeforeCallbacks --> UpdateStep
    UpdateStep --> Evaluation
    Evaluation --> AfterCallbacks
    AfterCallbacks --> TrainingLoop
    AfterCallbacks -.->|"raises exception"| EarlyStop
    
    TrainingLoop --> ReturnBooster
    EarlyStop --> ReturnBooster
```

**Sources:** [python-package/lightgbm/engine.py:109-354](), [python-package/lightgbm/callback.py:64-72]()

---

## The train() Function

### Function Signature and Parameters

The `train()` function is the primary interface for training a LightGBM model [engine.py:109-119]():

| Parameter | Type | Description |
|-----------|------|-------------|
| `params` | `Dict[str, Any]` | Training parameters (objective, metric, learning_rate, etc.) |
| `train_set` | `Dataset` | Training data |
| `num_boost_round` | `int` | Number of boosting iterations (default=100) |
| `valid_sets` | `List[Dataset]` | Optional validation datasets |
| `valid_names` | `List[str]` | Names for validation sets |
| `feval` | `callable` | Custom evaluation function(s) |
| `init_model` | `str/Path/Booster` | Model to continue training from |
| `keep_training_booster` | `bool` | Whether to keep full Booster (vs. converting to _InnerPredictor) |
| `callbacks` | `List[callable]` | Callback functions applied at each iteration |

**Sources:** [python-package/lightgbm/engine.py:109-194]()

### Training Loop Implementation

The training loop executes in three phases per iteration [engine.py:309-347]():

1. **Before-iteration callbacks**: Executed before the boosting update (e.g., parameter adjustment)
2. **Boosting update**: `booster.update(fobj=fobj)` calls into C++ to grow one tree
3. **After-iteration callbacks**: Executed after update (e.g., logging, early stopping)

```mermaid
sequenceDiagram
    participant train as train()
    participant callbacks as Callback Functions
    participant booster as Booster
    participant cpp as C++ Core
    
    train->>train: Validate inputs, resolve params
    train->>booster: Booster(params, train_set)
    train->>booster: add_valid(valid_sets)
    
    loop for each iteration i
        train->>callbacks: Before-iteration callbacks
        callbacks->>booster: reset_parameter(new_params)
        
        train->>booster: update(fobj)
        booster->>cpp: LGBM_BoosterUpdateOneIter
        cpp-->>booster: Updated model
        
        train->>booster: eval_train(), eval_valid()
        booster-->>train: evaluation_result_list
        
        train->>callbacks: After-iteration callbacks
        alt Early stopping triggered
            callbacks-->>train: raise EarlyStopException
            train->>train: Set best_iteration, break loop
        end
    end
    
    train->>train: Set best_score from final results
    train-->>User: Return Booster
```

**Sources:** [python-package/lightgbm/engine.py:309-353](), [python-package/lightgbm/callback.py:40-61]()

### Parameter Resolution and Objective Handling

The `train()` function performs several parameter preprocessing steps [engine.py:207-231]():

1. **Objective extraction**: If `params["objective"]` is callable, it's extracted as `fobj` and replaced with `"none"` [engine.py:213-216]()
2. **Iteration count resolution**: `_choose_num_iterations()` resolves conflicts between `num_boost_round` and `params["num_iterations"]` [engine.py:53-107]()
3. **Early stopping setup**: If `params["early_stopping_round"]` is set, automatically adds early stopping callback [engine.py:224-288]()

**Sources:** [python-package/lightgbm/engine.py:207-231](), [python-package/lightgbm/engine.py:53-107]()

### Validation Set Handling

The training function supports multiple validation sets with special handling for the training set [engine.py:246-266]():

- If `train_set` appears in `valid_sets`, it's detected as `is_valid_contain_train = True` to avoid duplicate evaluation
- Each validation set is linked to the training set via `valid_data.set_reference(train_set)` for consistent binning
- Validation set names default to `"valid_0"`, `"valid_1"`, etc., unless custom `valid_names` provided

**Sources:** [python-package/lightgbm/engine.py:246-266]()

---

## The cv() Function and CVBooster

### Cross-Validation Architecture

The `cv()` function performs K-fold cross-validation by training multiple boosters in parallel [engine.py:522+](). Unlike `train()`, it:

1. Creates K train/validation splits from the input data
2. Trains K separate `Booster` objects (one per fold)
3. Aggregates evaluation metrics across folds (mean and standard deviation)
4. Returns a `CVBooster` object containing all K boosters

```mermaid
graph TB
    subgraph "cv() Function"
        CVInput["Input: train_set, params<br/>nfold or folds"]
        MakeFolds["_make_n_folds()<br/>Create train/val splits"]
        CVLoop["Training Loop<br/>Update all K boosters per iteration"]
        AggregateMetrics["Aggregate metrics<br/>Mean ± stddev across folds"]
        ReturnCV["Return CVBooster"]
    end
    
    subgraph "Fold Creation"
        StratifiedKFold["StratifiedKFold<br/>for classification"]
        GroupKFold["GroupKFold<br/>if 'group' field present"]
        CustomFolds["Custom folds iterator<br/>if 'folds' provided"]
    end
    
    subgraph "CVBooster Object"
        BoosterList["boosters: List[Booster]<br/>One per fold"]
        BestIter["best_iteration: int<br/>From early stopping"]
        Methods["Methods redirect to<br/>all boosters in list"]
    end
    
    CVInput --> MakeFolds
    MakeFolds --> StratifiedKFold
    MakeFolds --> GroupKFold
    MakeFolds --> CustomFolds
    StratifiedKFold --> CVLoop
    GroupKFold --> CVLoop
    CustomFolds --> CVLoop
    
    CVLoop --> AggregateMetrics
    AggregateMetrics --> ReturnCV
    
    ReturnCV --> BoosterList
    ReturnCV --> BestIter
    ReturnCV --> Methods
```

**Sources:** [python-package/lightgbm/engine.py:522-804](), [python-package/lightgbm/engine.py:356-520]()

### CVBooster Class

The `CVBooster` class [engine.py:356-520]() is a container that holds multiple `Booster` objects and provides unified methods:

**Key Attributes:**
- `boosters: List[Booster]` - One booster per fold [engine.py:387]()
- `best_iteration: int` - Best iteration determined by early stopping [engine.py:388]()

**Method Delegation:**
Most methods are delegated to all underlying boosters via `__getattr__()` [engine.py:418-428]():
```python
def __getattr__(self, name: str) -> Callable:
    def handler_function(*args, **kwargs):
        ret = []
        for booster in self.boosters:
            ret.append(getattr(booster, name)(*args, **kwargs))
        return ret
    return handler_function
```

This allows calls like `cvbooster.predict(X)` to return a list of predictions, one per fold.

**Special Methods:**
- `model_to_string()` [engine.py:452-480](): Serializes all boosters to JSON
- `model_from_string()` [engine.py:436-450](): Deserializes from JSON
- `save_model()` [engine.py:482-519](): Saves all boosters to file

**Sources:** [python-package/lightgbm/engine.py:356-520]()

### Fold Creation Strategy

The `_make_n_folds()` function [engine.py:522-616]() creates train/validation splits based on the data type:

| Condition | Strategy |
|-----------|----------|
| Custom `folds` provided | Use the provided iterator of (train_idx, val_idx) tuples |
| Dataset has `group` field | `GroupKFold` - ensures groups aren't split across folds |
| Classification task | `StratifiedKFold` - maintains class balance in folds |
| Regression task | Standard `KFold` - random splits |

**Sources:** [python-package/lightgbm/engine.py:522-616]()

### Metric Aggregation

Cross-validation produces evaluation results with both mean and standard deviation [engine.py:714-777]():

- Each fold's `eval_valid()` returns metrics for that fold
- Metrics are aggregated: `(mean, stddev)` across all K folds
- Early stopping uses the mean metric value for decision making
- Results stored in `eval_result` dict with keys like `"train-logloss-mean"`, `"train-logloss-stdv"`

**Sources:** [python-package/lightgbm/engine.py:714-777]()

---

## Callback System

### CallbackEnv Dataclass

Every callback receives a `CallbackEnv` object [callback.py:64-72]() containing:

```python
@dataclass
class CallbackEnv:
    model: Union[Booster, CVBooster]
    params: Dict[str, Any]
    iteration: int
    begin_iteration: int
    end_iteration: int
    evaluation_result_list: Optional[List[Tuple]]
```

| Field | Description |
|-------|-------------|
| `model` | The `Booster` or `CVBooster` being trained |
| `params` | Training parameters (can be modified) |
| `iteration` | Current iteration (0-indexed) |
| `begin_iteration` | Starting iteration (for continue training) |
| `end_iteration` | Final iteration to train until |
| `evaluation_result_list` | Current iteration's eval results: `[(dataset_name, metric_name, value, is_higher_better), ...]` |

**Sources:** [python-package/lightgbm/callback.py:64-72]()

### Callback Execution Order

Callbacks have an `order` attribute and `before_iteration` flag that determine execution [engine.py:268-293]():

1. **Sorting**: Callbacks are sorted by their `order` attribute (lower = earlier)
2. **Timing**: Separated into before-iteration and after-iteration sets
3. **Before-iteration callbacks** (e.g., `reset_parameter` with `order=10`) execute before `booster.update()`
4. **After-iteration callbacks** (e.g., `log_evaluation` with `order=10`, `record_evaluation` with `order=20`, `early_stopping` with `order=30`) execute after evaluation

```mermaid
graph LR
    subgraph "Before-iteration Callbacks"
        ResetParam["reset_parameter<br/>order=10<br/>before_iteration=True"]
    end
    
    subgraph "Boosting Update"
        Update["booster.update()"]
        Eval["booster.eval_valid()"]
    end
    
    subgraph "After-iteration Callbacks (sorted by order)"
        LogEval["log_evaluation<br/>order=10<br/>before_iteration=False"]
        RecordEval["record_evaluation<br/>order=20<br/>before_iteration=False"]
        EarlyStop["early_stopping<br/>order=30<br/>before_iteration=False"]
    end
    
    ResetParam --> Update
    Update --> Eval
    Eval --> LogEval
    LogEval --> RecordEval
    RecordEval --> EarlyStop
    
    EarlyStop -.->|"may raise EarlyStopException"| Stop["Break training loop"]
```

**Sources:** [python-package/lightgbm/engine.py:268-293](), [python-package/lightgbm/callback.py:93-133]()

### EarlyStopException

Callbacks can trigger early stopping by raising `EarlyStopException` [callback.py:40-61]():

```python
class EarlyStopException(Exception):
    def __init__(self, best_iteration: int, best_score: List[Tuple]):
        self.best_iteration = best_iteration  # 0-indexed
        self.best_score = best_score  # eval results from best iteration
```

The training loop catches this exception and:
1. Sets `booster.best_iteration = exception.best_iteration + 1` (converts to 1-indexed)
2. Populates `booster.best_score` from the exception
3. Breaks the training loop

**Sources:** [python-package/lightgbm/callback.py:40-61](), [python-package/lightgbm/engine.py:342-350]()

---

## Built-in Callbacks

### early_stopping()

Factory function returning `_EarlyStoppingCallback` [callback.py:287+]():

**Parameters:**
- `stopping_rounds: int` - Stop if metric doesn't improve for this many rounds
- `first_metric_only: bool` - Only monitor first metric (default=False)
- `verbose: bool` - Print early stopping messages (default=True)
- `min_delta: float` - Minimum change to qualify as improvement (default=0.0)

**Logic** [callback.py:287-386]():
1. Tracks best score and iteration for each validation set/metric combination
2. Considers an iteration an improvement if `new_score - best_score >= min_delta` (for higher-is-better metrics, reversed for lower-is-better)
3. If no improvement for `stopping_rounds` consecutive iterations, raises `EarlyStopException`
4. Uses `order=30` to run after logging callbacks

**Special Behavior:**
- Can be enabled via `params["early_stopping_round"]` - automatically added to callbacks [engine.py:275-288]()
- `_should_enable_early_stopping()` checks if rounds > 0 [callback.py:258-260]()

**Sources:** [python-package/lightgbm/callback.py:287-386](), [python-package/lightgbm/engine.py:275-288]()

### log_evaluation()

Factory function returning `_LogEvaluationCallback` [callback.py:109-133]():

**Parameters:**
- `period: int` - Log every N iterations (default=1)
- `show_stdv: bool` - Show standard deviation for CV results (default=True)

**Logic** [callback.py:93-107]():
1. On every `period`-th iteration, formats evaluation results as tab-separated string
2. Logs via `_log_info()` which uses the registered logger (default: print)
3. Format: `"[iteration]\tdataset's metric: value\tdataset's metric: value..."`
4. For CV, appends ` + stddev` if `show_stdv=True`

**Example output:**
```
[1]    training's auc: 0.95    valid_0's auc: 0.93
[2]    training's auc: 0.96    valid_0's auc: 0.94
```

**Sources:** [python-package/lightgbm/callback.py:93-133]()

### record_evaluation()

Factory function returning `_RecordEvaluationCallback` [callback.py:183-217]():

**Parameters:**
- `eval_result: Dict[str, Dict[str, List]]` - Dictionary to populate with eval history

**Logic** [callback.py:136-181]():
1. On first iteration, initializes the dict structure based on `evaluation_result_list`
2. Each iteration, appends metric values to the appropriate list
3. For `train()`: stores as `eval_result[dataset_name][metric_name] = [val1, val2, ...]`
4. For `cv()`: stores as `eval_result[dataset_name][f"{metric_name}-mean"]` and `..."-stdv"]`

**Example structure after training:**
```python
{
    'training': {'auc': [0.80, 0.85, 0.90, ...]},
    'valid_0': {'auc': [0.78, 0.83, 0.88, ...]}
}
```

**Sources:** [python-package/lightgbm/callback.py:136-217]()

### reset_parameter()

Factory function returning `_ResetParameterCallback` [callback.py:254-285]():

**Parameters:**
- `**kwargs` - Parameter name to new value mapping (list or callable)

**Logic** [callback.py:219-252]():
1. Runs **before** each iteration with `before_iteration=True`, `order=10`
2. For each parameter in `kwargs`:
   - If value is a `list`, uses `value[iteration - begin_iteration]`
   - If value is a `callable`, calls `value(iteration - begin_iteration)`
3. Calls `booster.reset_parameter(new_parameters)` to update the C++ booster
4. Updates `env.params` to keep Python-side params in sync

**Usage example:**
```python
# Decay learning rate
lgb.train(
    params,
    train_set,
    callbacks=[lgb.reset_parameter(learning_rate=lambda i: 0.1 * (0.99 ** i))]
)

# Or use a list
lgb.train(
    params,
    train_set,
    callbacks=[lgb.reset_parameter(num_leaves=[31]*10 + [15]*10))]
)
```

**Sources:** [python-package/lightgbm/callback.py:219-285]()

---

## Integration with Booster Class

### Booster Methods Called by Training Engine

The training engine relies on these `Booster` methods [basic.py]():

| Method | Purpose | Called From |
|--------|---------|-------------|
| `update(fobj)` | Grow one tree | Main training loop [engine.py:322]() |
| `eval_train(feval)` | Evaluate on training data | If train set in valid_sets [engine.py:328]() |
| `eval_valid(feval)` | Evaluate on validation sets | Every iteration [engine.py:329]() |
| `set_train_data_name(name)` | Set training data name | If train set appears in valid_sets [engine.py:299]() |
| `add_valid(dataset, name)` | Add validation dataset | Before training loop [engine.py:300-301]() |
| `reset_parameter(params)` | Update parameters | From reset_parameter callback [callback.py:246]() |

**Sources:** [python-package/lightgbm/basic.py:2598-2876](), [python-package/lightgbm/engine.py:296-353]()

### Result Attributes Set by train()

After training completes, the `Booster` object has these attributes populated:

- `booster.best_iteration: int` - Best iteration (1-indexed), default 0 if no early stopping [engine.py:306, 343]()
- `booster.best_score: Dict[str, Dict[str, float]]` - Best scores, structure: `{dataset_name: {metric_name: score}}` [engine.py:348-350]()

**Sources:** [python-package/lightgbm/engine.py:306-353]()

---

## Usage Examples

### Basic Training with Callbacks

```python
import lightgbm as lgb

# Prepare data
train_data = lgb.Dataset(X_train, label=y_train)
valid_data = lgb.Dataset(X_valid, label=y_valid, reference=train_data)

# Training with callbacks
evals_result = {}
bst = lgb.train(
    params={
        'objective': 'binary',
        'metric': 'auc',
        'learning_rate': 0.1
    },
    train_set=train_data,
    num_boost_round=100,
    valid_sets=[train_data, valid_data],
    valid_names=['train', 'valid'],
    callbacks=[
        lgb.log_evaluation(period=10),
        lgb.record_evaluation(evals_result),
        lgb.early_stopping(stopping_rounds=5)
    ]
)

print(f"Best iteration: {bst.best_iteration}")
print(f"Best score: {bst.best_score}")
print(f"Training history: {evals_result}")
```

**Sources:** [tests/python_package_test/test_engine.py:90-109]()

### Cross-Validation

```python
# Cross-validation with stratified folds
cv_results = lgb.cv(
    params={
        'objective': 'multiclass',
        'num_class': 3,
        'metric': 'multi_logloss'
    },
    train_set=train_data,
    num_boost_round=50,
    nfold=5,  # 5-fold CV
    stratified=True,
    callbacks=[
        lgb.early_stopping(stopping_rounds=5),
        lgb.log_evaluation(period=10)
    ]
)

# Returns dict with mean and stddev for each metric
print(cv_results['valid multi_logloss-mean'])
print(cv_results['valid multi_logloss-stdv'])
```

**Sources:** [tests/python_package_test/test_engine.py:1177-1237]()

### Custom Callbacks

```python
def custom_callback(env):
    """Custom callback to log iteration and score"""
    if env.iteration % 5 == 0 and env.evaluation_result_list:
        print(f"Iteration {env.iteration}: {env.evaluation_result_list}")

# Assign order and timing
custom_callback.order = 15  # Between log and record
custom_callback.before_iteration = False

lgb.train(
    params,
    train_set,
    callbacks=[custom_callback, lgb.early_stopping(5)]
)
```

**Sources:** [python-package/lightgbm/callback.py:64-72]()

---

## Key Design Patterns

### 1. Callback Ordering via Attributes

Callbacks use `order` and `before_iteration` attributes instead of explicit interfaces:
- Lower `order` values execute first
- `before_iteration=True` callbacks run before `booster.update()`
- `before_iteration=False` callbacks run after evaluation

**Sources:** [python-package/lightgbm/engine.py:268-293]()

### 2. Exception-Based Control Flow

Early stopping uses exception raising rather than return values:
- Callbacks are called in a try-except block [engine.py:331-347]()
- `EarlyStopException` carries the best iteration and scores
- Allows early stopping from any callback without special coordination

**Sources:** [python-package/lightgbm/callback.py:40-61](), [python-package/lightgbm/engine.py:342-347]()

### 3. CVBooster Method Delegation

`CVBooster` uses `__getattr__()` to dynamically delegate method calls:
- Most methods return `List[result]`, one per fold
- Special methods (`model_to_string`, `save_model`) aggregate all boosters
- Enables transparent handling of multiple models

**Sources:** [python-package/lightgbm/engine.py:418-428]()

### 4. Parameter Resolution Hierarchy

Multiple ways to specify parameters are resolved with clear precedence:
1. Main parameter name in `params` dict (e.g., `num_iterations`)
2. Aliases of main parameter in `params` dict
3. Dedicated keyword argument (e.g., `num_boost_round`)

This is handled by `_choose_num_iterations()` and `_choose_param_value()`.

**Sources:** [python-package/lightgbm/engine.py:53-107](), [python-package/lightgbm/basic.py:650-695]()

---

## Testing and Validation

The training engine is extensively tested in [tests/python_package_test/test_engine.py]() and [tests/python_package_test/test_callback.py]():

**Key test coverage:**
- Callback pickling and serialization [test_callback.py:13-65]()
- Early stopping behavior and edge cases [test_engine.py:1177+]()
- Cross-validation with different fold strategies [test_engine.py:1329+]()
- Custom objectives and evaluation functions [test_engine.py:52-84]()
- Parameter conflict resolution [test_engine.py]()
- Distributed training callback coordination [tests/python_package_test/test_dask.py]()

**Sources:** [tests/python_package_test/test_engine.py](), [tests/python_package_test/test_callback.py]()

---

# Page: Scikit-learn Interface

# Scikit-learn Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python-package/lightgbm/basic.py](python-package/lightgbm/basic.py)
- [python-package/lightgbm/callback.py](python-package/lightgbm/callback.py)
- [python-package/lightgbm/compat.py](python-package/lightgbm/compat.py)
- [python-package/lightgbm/dask.py](python-package/lightgbm/dask.py)
- [python-package/lightgbm/engine.py](python-package/lightgbm/engine.py)
- [python-package/lightgbm/sklearn.py](python-package/lightgbm/sklearn.py)
- [tests/python_package_test/test_basic.py](tests/python_package_test/test_basic.py)
- [tests/python_package_test/test_callback.py](tests/python_package_test/test_callback.py)
- [tests/python_package_test/test_dask.py](tests/python_package_test/test_dask.py)
- [tests/python_package_test/test_engine.py](tests/python_package_test/test_engine.py)
- [tests/python_package_test/test_sklearn.py](tests/python_package_test/test_sklearn.py)
- [tests/python_package_test/utils.py](tests/python_package_test/utils.py)

</details>



## Purpose and Scope

This document describes the scikit-learn-compatible interface for LightGBM, which provides estimator classes that integrate seamlessly with the scikit-learn ecosystem. The scikit-learn interface wraps LightGBM's core training functionality in classes that follow scikit-learn's `BaseEstimator` conventions, enabling use with scikit-learn utilities like `GridSearchCV`, `Pipeline`, and cross-validation.

For information about the core training engine that these estimators delegate to, see [Training Engine and Callbacks](#3.2). For information about distributed training with Dask using scikit-learn-style estimators, see [Distributed Training with Dask](#3.4).

## Architecture Overview

The scikit-learn interface sits as a compatibility layer between scikit-learn's API conventions and LightGBM's core training functionality. It translates scikit-learn method calls into the appropriate calls to `lightgbm.train()` and manages state to maintain sklearn compatibility.

```mermaid
graph TB
    subgraph "User Code"
        User["User calls<br/>fit(), predict()"]
    end
    
    subgraph "Scikit-learn Interface (sklearn.py)"
        LGBMModel["LGBMModel<br/>(Base Class)"]
        LGBMClassifier["LGBMClassifier"]
        LGBMRegressor["LGBMRegressor"]
        LGBMRanker["LGBMRanker"]
        ObjWrapper["_ObjectiveFunctionWrapper"]
        EvalWrapper["_EvalFunctionWrapper"]
    end
    
    subgraph "Core LightGBM"
        Train["lightgbm.train()<br/>(engine.py)"]
        Dataset["lightgbm.Dataset<br/>(basic.py)"]
        Booster["lightgbm.Booster<br/>(basic.py)"]
    end
    
    subgraph "Scikit-learn Base"
        BaseEstimator["sklearn.base.BaseEstimator"]
        ClassifierMixin["sklearn.base.ClassifierMixin"]
        RegressorMixin["sklearn.base.RegressorMixin"]
    end
    
    User --> LGBMClassifier
    User --> LGBMRegressor
    User --> LGBMRanker
    
    LGBMClassifier --> LGBMModel
    LGBMRegressor --> LGBMModel
    LGBMRanker --> LGBMModel
    
    LGBMModel --> BaseEstimator
    LGBMClassifier --> ClassifierMixin
    LGBMRegressor --> RegressorMixin
    
    LGBMModel --> ObjWrapper
    LGBMModel --> EvalWrapper
    LGBMModel --> Train
    LGBMModel --> Dataset
    
    Train --> Booster
```

**Sources**: [python-package/lightgbm/sklearn.py:1-62](), [python-package/lightgbm/engine.py:109-354]()

## Class Hierarchy

The scikit-learn interface consists of a base class `LGBMModel` and three specialized estimators, each tailored for specific machine learning tasks.

```mermaid
graph TB
    BaseEstimator["sklearn.base.BaseEstimator<br/>(from scikit-learn)"]
    ClassifierMixin["sklearn.base.ClassifierMixin"]
    RegressorMixin["sklearn.base.RegressorMixin"]
    
    LGBMModel["LGBMModel<br/>Base estimator class<br/>Defines common interface"]
    
    LGBMClassifier["LGBMClassifier<br/>Binary & multiclass<br/>classification"]
    LGBMRegressor["LGBMRegressor<br/>Regression tasks"]
    LGBMRanker["LGBMRanker<br/>Learning-to-rank tasks"]
    
    BaseEstimator --> LGBMModel
    LGBMModel --> LGBMClassifier
    LGBMModel --> LGBMRegressor
    LGBMModel --> LGBMRanker
    
    ClassifierMixin --> LGBMClassifier
    RegressorMixin --> LGBMRegressor
```

### LGBMModel Base Class

`LGBMModel` [python-package/lightgbm/sklearn.py:532-1254]() is the base class that implements core functionality shared by all estimators:

| Component | Description | Location |
|-----------|-------------|----------|
| `__init__()` | Initializes common parameters (boosting_type, num_leaves, learning_rate, etc.) | Lines 535-676 |
| `fit()` | Main training method that delegates to `lightgbm.train()` | Lines 683-1106 |
| `predict()` | Prediction method with support for raw scores, leaf indices, and SHAP values | Lines 1108-1254 |
| `_process_params()` | Internal method to validate and transform parameters | Lines 778-837 |
| Attribute storage | Stores fitted model as `self.booster_` and results as `self.evals_result_` | Throughout |

### Task-Specific Estimators

Each specialized estimator extends `LGBMModel` with task-specific behavior:

| Estimator | Objective | Key Methods | Location |
|-----------|-----------|-------------|----------|
| `LGBMRegressor` | Regression (L2, L1, Huber, etc.) | `fit()`, `predict()`, `score()` (R²) | Lines 1256-1510 |
| `LGBMClassifier` | Classification (binary/multiclass) | `fit()`, `predict()`, `predict_proba()`, `score()` (accuracy) | Lines 1512-2100 |
| `LGBMRanker` | Learning-to-rank (LambdaRank) | `fit()` (with `group` parameter), `predict()`, `score()` (NDCG) | Lines 2102-2353 |

**Sources**: [python-package/lightgbm/sklearn.py:532-2353]()

## Wrapper Classes for Custom Functions

The scikit-learn interface uses wrapper classes to adapt custom objective and evaluation functions to the signatures expected by the core training engine.

```mermaid
graph LR
    subgraph "User-Provided Functions"
        UserObj["Custom Objective<br/>f(y_true, y_pred)<br/>f(y_true, y_pred, weight)<br/>f(y_true, y_pred, weight, group)"]
        UserEval["Custom Eval Function<br/>f(y_true, y_pred)<br/>f(y_true, y_pred, weight)<br/>f(y_true, y_pred, weight, group)"]
    end
    
    subgraph "Wrapper Classes"
        ObjWrapper["_ObjectiveFunctionWrapper<br/>Lines 155-240"]
        EvalWrapper["_EvalFunctionWrapper<br/>Lines 242-321"]
    end
    
    subgraph "Expected by Core"
        CoreObj["Expected Signature:<br/>f(preds, Dataset)<br/>-> (grad, hess)"]
        CoreEval["Expected Signature:<br/>f(preds, Dataset)<br/>-> (name, value, higher_better)"]
    end
    
    UserObj --> ObjWrapper
    UserEval --> EvalWrapper
    
    ObjWrapper --> CoreObj
    EvalWrapper --> CoreEval
```

### _ObjectiveFunctionWrapper

This class [python-package/lightgbm/sklearn.py:155-240]() transforms custom objective functions to match the core engine's expected signature:

**Input**: User functions with signatures:
- `f(y_true, y_pred)` → `(grad, hess)`
- `f(y_true, y_pred, weight)` → `(grad, hess)`
- `f(y_true, y_pred, weight, group)` → `(grad, hess)`

**Output**: Function with signature `f(preds, dataset)` → `(grad, hess)`

**Implementation**: The wrapper inspects the user function's signature using `inspect.signature()` [Line 225]() and extracts the appropriate data from the `Dataset` object (labels, weights, groups) before calling the user function.

### _EvalFunctionWrapper

This class [python-package/lightgbm/sklearn.py:242-321]() transforms custom evaluation functions similarly:

**Input**: User functions returning `(eval_name, eval_result, is_higher_better)` or a list of such tuples

**Output**: Function with signature `f(preds, dataset)` matching core engine expectations

Both wrappers use helper functions to extract data from constructed datasets:
- `_get_label_from_constructed_dataset()` [Lines 135-143]()
- `_get_weight_from_constructed_dataset()` [Lines 145-153]()
- `_get_group_from_constructed_dataset()` [Lines 125-133]()

**Sources**: [python-package/lightgbm/sklearn.py:125-321]()

## The fit() Method

The `fit()` method is the core training interface that converts scikit-learn calls into LightGBM training operations.

```mermaid
graph TB
    FitCall["fit(X, y, sample_weight, eval_set, ...)"]
    
    subgraph "Parameter Processing"
        ValidateParams["Validate parameters<br/>_process_params()"]
        HandleEvalSet["Process eval_set<br/>_validate_eval_set_Xy()"]
        ClassWeights["Compute class_weight<br/>(classifier only)"]
    end
    
    subgraph "Dataset Construction"
        CreateTrain["Create training Dataset<br/>lgb.Dataset(X, y, ...)"]
        CreateValid["Create validation Dataset(s)<br/>lgb.Dataset(X_val, y_val, ...)"]
        SetReference["Set reference dataset<br/>for validation sets"]
    end
    
    subgraph "Training Delegation"
        WrapCallbacks["Wrap objective/eval<br/>functions if needed"]
        CallTrain["Call lightgbm.train()<br/>with params, datasets,<br/>callbacks"]
    end
    
    subgraph "Post-Training"
        StoreBooster["Store as self.booster_"]
        StoreResults["Store evals_result_"]
        StoreBestIter["Store best_iteration_"]
        ComputeFeatures["Compute feature_importances_<br/>n_features_in_"]
    end
    
    FitCall --> ValidateParams
    ValidateParams --> HandleEvalSet
    HandleEvalSet --> ClassWeights
    
    ClassWeights --> CreateTrain
    CreateTrain --> CreateValid
    CreateValid --> SetReference
    
    SetReference --> WrapCallbacks
    WrapCallbacks --> CallTrain
    
    CallTrain --> StoreBooster
    StoreBooster --> StoreResults
    StoreResults --> StoreBestIter
    StoreBestIter --> ComputeFeatures
```

### Key Steps in fit()

1. **Parameter Validation** [Lines 783-837](): Calls `_process_params()` to:
   - Handle parameter aliases (e.g., `n_estimators` → `num_iterations`)
   - Set default objectives based on estimator type
   - Validate parameter conflicts

2. **Data Validation** [Lines 851-885](): Uses sklearn's `validate_data()`:
   - Checks array shapes and types
   - Validates pandas DataFrames and sparse matrices
   - Stores `n_features_in_` attribute

3. **Class Weight Handling** (Classifier only) [Lines 898-944]():
   - Computes sample weights from `class_weight` parameter
   - Combines with user-provided `sample_weight`

4. **Dataset Construction** [Lines 957-1027]():
   - Creates `lgb.Dataset` from training data
   - Wraps custom objective/eval functions
   - Creates validation datasets with proper references

5. **Training** [Lines 1029-1042]():
   - Calls `lgb.train()` with processed parameters
   - Passes callbacks (early_stopping, record_evaluation, etc.)

6. **Result Storage** [Lines 1044-1106]():
   - Stores fitted `Booster` as `self.booster_`
   - Extracts and stores `evals_result_`, `best_score_`, `best_iteration_`
   - Computes `feature_importances_` attribute

**Sources**: [python-package/lightgbm/sklearn.py:683-1106]()

## The predict() Method

The `predict()` method provides flexible prediction capabilities with support for various output formats.

### Prediction Flow

```mermaid
graph TB
    PredictCall["predict(X, raw_score, start_iteration,<br/>num_iteration, pred_leaf, pred_contrib, ...)"]
    
    CheckFitted["Check estimator is fitted<br/>check_is_fitted()"]
    ValidateX["Validate input X<br/>validate_data()"]
    
    subgraph "Prediction Delegation"
        CallBooster["self.booster_.predict()<br/>with parameters"]
        GetRawPreds["Get raw predictions<br/>from C++ core"]
    end
    
    subgraph "Post-Processing (Classifier)"
        CheckBinary["Binary classification?"]
        BinaryProba["Convert to probabilities:<br/>sigmoid(raw)"]
        MultiProba["Multiclass probabilities:<br/>softmax(raw) if not custom obj"]
        BinaryClass["Threshold at 0.5<br/>for class labels"]
        MultiClass["argmax for class labels"]
    end
    
    ReturnPreds["Return predictions"]
    
    PredictCall --> CheckFitted
    CheckFitted --> ValidateX
    ValidateX --> CallBooster
    CallBooster --> GetRawPreds
    
    GetRawPreds --> CheckBinary
    CheckBinary -->|Yes| BinaryProba
    CheckBinary -->|No| MultiProba
    BinaryProba --> BinaryClass
    MultiProba --> MultiClass
    BinaryClass --> ReturnPreds
    MultiClass --> ReturnPreds
```

### Prediction Parameters

| Parameter | Description | Default | Lines |
|-----------|-------------|---------|-------|
| `raw_score` | Return raw predictions without transformation | `False` | 1124 |
| `start_iteration` | Start index of iteration to predict | `0` | 1125 |
| `num_iteration` | Number of iterations to use | `None` (uses best_iteration) | 1126 |
| `pred_leaf` | Return leaf indices instead of predictions | `False` | 1127 |
| `pred_contrib` | Return SHAP feature contributions | `False` | 1128 |
| `validate_features` | Ensure feature names match training | `False` | 1129 |

### Specialized Prediction Methods

**LGBMClassifier** provides additional methods:
- `predict_proba(X)` [Lines 1836-1931](): Returns class probabilities
- `predict_log_proba(X)` [Lines 1933-1950](): Returns log probabilities

**LGBMRegressor** uses `predict()` directly for continuous outputs [Lines 1108-1254]()

**LGBMRanker** uses `predict()` for ranking scores [Lines 2102-2353]()

**Sources**: [python-package/lightgbm/sklearn.py:1108-1950]()

## Parameter Handling and Translation

The scikit-learn interface manages parameter translation between sklearn conventions and LightGBM's core parameter names.

### Parameter Categories

| Category | Examples | Handling |
|----------|----------|----------|
| **Common sklearn params** | `n_estimators`, `learning_rate`, `random_state` | Translated to LightGBM equivalents |
| **LightGBM-specific** | `num_leaves`, `min_child_samples`, `subsample_for_bin` | Passed directly |
| **Aliases** | `n_estimators` ↔ `num_iterations`, `learning_rate` ↔ `eta` | Resolved using `_ConfigAliases` |
| **Objective/metric** | Set automatically based on estimator type | Can be overridden |

### Parameter Translation Table

| Scikit-learn Parameter | LightGBM Parameter | Notes |
|------------------------|-------------------|-------|
| `n_estimators` | `num_iterations` | Number of boosting rounds |
| `learning_rate` | `learning_rate` | Passed directly |
| `max_depth` | `max_depth` | Passed directly |
| `random_state` | `seed`, `feature_fraction_seed`, `bagging_seed` | Splits into multiple seeds |
| `n_jobs` | `num_threads` | Controls parallelism |

### _process_params() Method

This internal method [python-package/lightgbm/sklearn.py:778-837]() performs parameter processing:

1. **Copy parameters**: Creates deep copy to avoid modifying originals
2. **Handle aliases**: Uses `_choose_param_value()` to resolve parameter aliases
3. **Set defaults**: Sets objective based on estimator type if not provided
4. **Random state handling**: Splits `random_state` into multiple seed parameters
5. **Handle n_jobs**: Converts to `num_threads` for core engine

**Example of alias resolution**:
```python
# Both are valid and equivalent
LGBMRegressor(n_estimators=100)
LGBMRegressor(num_iterations=100)
```

**Sources**: [python-package/lightgbm/sklearn.py:778-837](), [python-package/lightgbm/basic.py:650-695]()

## Integration with Scikit-learn Ecosystem

The LightGBM scikit-learn interface is designed to work seamlessly with sklearn's ecosystem tools.

```mermaid
graph TB
    subgraph "Scikit-learn Utilities"
        GridSearch["GridSearchCV<br/>RandomizedSearchCV"]
        Pipeline["Pipeline"]
        StackingEst["StackingClassifier<br/>StackingRegressor"]
        MultiOutput["MultiOutputClassifier<br/>MultiOutputRegressor"]
        CrossVal["cross_val_score<br/>cross_validate"]
    end
    
    subgraph "LightGBM Estimators"
        LGBMC["LGBMClassifier"]
        LGBMR["LGBMRegressor"]
        LGBMRank["LGBMRanker"]
    end
    
    GridSearch --> LGBMC
    GridSearch --> LGBMR
    Pipeline --> LGBMC
    Pipeline --> LGBMR
    StackingEst --> LGBMC
    StackingEst --> LGBMR
    MultiOutput --> LGBMC
    MultiOutput --> LGBMR
    CrossVal --> LGBMC
    CrossVal --> LGBMR
    CrossVal --> LGBMRank
```

### GridSearchCV Support

LightGBM estimators fully support hyperparameter tuning with `GridSearchCV` and `RandomizedSearchCV`:

**Key features**:
- All constructor parameters can be tuned
- `refit=True` (default) automatically refits on full dataset
- Early stopping works within grid search via `fit_params`
- Results stored in `best_params_`, `best_score_`, `best_estimator_`

**Example test case**: [tests/python_package_test/test_sklearn.py:361-387]()

### Pipeline Support

LightGBM estimators work in sklearn pipelines:

**Compatible with**:
- `Pipeline`: Sequential transformers + estimator
- `ColumnTransformer`: Different transformations per column group
- `FeatureUnion`: Parallel feature extraction

**Feature name handling**: If features have names (e.g., from pandas DataFrame), they are preserved through `feature_name='auto'`

### Stacking Support

Works as base and meta estimators in ensemble stacking:

**Stacking configurations**:
- As base estimator in `StackingClassifier`/`StackingRegressor` [tests/python_package_test/test_sklearn.py:323-359]()
- As final estimator (meta-learner)
- With `passthrough=True` to pass original features to meta-learner

### Multi-output Support

Compatible with sklearn's multi-output wrappers:

**Wrappers**:
- `MultiOutputClassifier`: Train one binary classifier per target
- `MultiOutputRegressor`: Train one regressor per target
- `ClassifierChain`: Chain of classifiers for multi-label
- `RegressorChain`: Chain of regressors

**Sources**: [tests/python_package_test/test_sklearn.py:323-387](), [tests/python_package_test/test_sklearn.py:697-876]()

## Evaluation Set Handling

The scikit-learn interface provides flexible ways to specify validation data during training.

### Evaluation Set API

```mermaid
graph TB
    subgraph "fit() Method Signature"
        EvalSet["eval_set: List[Tuple[X, y]]<br/>(deprecated)"]
        EvalX["eval_X: X or Tuple[X, X, ...]"]
        EvalY["eval_y: y or Tuple[y, y, ...]"]
    end
    
    subgraph "Additional Evaluation Parameters"
        EvalNames["eval_names: List[str]<br/>Names for each eval set"]
        EvalMetric["eval_metric: str or callable<br/>Additional metrics"]
        EvalSampleWeight["eval_sample_weight:<br/>List[weights]"]
        EvalInitScore["eval_init_score:<br/>List[init_scores]"]
        EvalGroup["eval_group: List[groups]<br/>(ranker only)"]
    end
    
    subgraph "Internal Processing"
        Validate["_validate_eval_set_Xy()"]
        CreateDatasets["Create lgb.Dataset<br/>for each eval set"]
        SetReference["Set reference to<br/>training dataset"]
    end
    
    EvalSet --> Validate
    EvalX --> Validate
    EvalY --> Validate
    
    Validate --> CreateDatasets
    CreateDatasets --> SetReference
    
    EvalNames --> CreateDatasets
    EvalMetric --> CreateDatasets
    EvalSampleWeight --> CreateDatasets
    EvalInitScore --> CreateDatasets
    EvalGroup --> CreateDatasets
```

### New API (Preferred)

**Since version 4.7.0**: Use `eval_X` and `eval_y` instead of `eval_set`:

```python
# Single validation set
model.fit(X_train, y_train, 
          eval_X=X_val, eval_y=y_val)

# Multiple validation sets
model.fit(X_train, y_train,
          eval_X=(X_val1, X_val2),
          eval_y=(y_val1, y_val2))
```

### Validation Function

`_validate_eval_set_Xy()` [python-package/lightgbm/sklearn.py:496-530]() handles:

1. **Deprecation warning**: If `eval_set` is used
2. **Mutual exclusivity**: Ensures `eval_set` and `eval_X`/`eval_y` aren't both provided
3. **Tuple consistency**: Validates that tuple lengths match
4. **Conversion**: Converts to internal list format

### Evaluation Results Storage

After training, evaluation results are accessible via:

- `estimator.evals_result_`: Dictionary of metric values per dataset per iteration
- `estimator.best_score_`: Dictionary of best scores per dataset per metric
- `estimator.best_iteration_`: Iteration number with best score (if early stopping used)

**Sources**: [python-package/lightgbm/sklearn.py:496-530](), [python-package/lightgbm/sklearn.py:1044-1106]()

## Classifier-Specific Features

`LGBMClassifier` includes specialized functionality for classification tasks.

### Label Encoding

```mermaid
graph LR
    InputY["Input labels<br/>(any type)"]
    LabelEncoder["sklearn.LabelEncoder<br/>self._le"]
    EncodedY["Encoded labels<br/>(integers 0, 1, 2, ...)"]
    StoredClasses["self.classes_<br/>(original labels)"]
    
    InputY --> LabelEncoder
    LabelEncoder --> EncodedY
    LabelEncoder --> StoredClasses
    EncodedY --> Training["Pass to lgb.train()"]
    
    Predictions["predict() output"]
    InverseTransform["self._le.inverse_transform()"]
    OriginalLabels["Original label values"]
    
    Predictions --> InverseTransform
    InverseTransform --> OriginalLabels
```

**Label encoding process** [python-package/lightgbm/sklearn.py:1646-1671]():

1. Creates `LabelEncoder` instance: `self._le = _LGBMLabelEncoder()`
2. Fits on training labels: `self._le.fit(y)`
3. Transforms labels to integers: `y = self._le.transform(y)`
4. Stores original classes: `self.classes_ = self._le.classes_`
5. Inverse transforms predictions: `self._le.inverse_transform(predictions)`

### Class Weights

The `class_weight` parameter allows balancing class distribution:

**Modes**:
- `None`: No weighting (default)
- `'balanced'`: Automatically compute weights as `n_samples / (n_classes * np.bincount(y))`
- `dict`: Manual mapping of `{class_label: weight}`

**Implementation** [python-package/lightgbm/sklearn.py:898-944]():
```python
# Compute sample weights from class_weight
sample_weight = compute_sample_weight(
    class_weight=self.class_weight, 
    y=y
)
# Combine with user-provided sample_weight if exists
if user_sample_weight is not None:
    sample_weight *= user_sample_weight
```

### Probability Prediction

`predict_proba()` [python-package/lightgbm/sklearn.py:1836-1931]() converts raw scores to probabilities:

**Binary classification**:
- Applies sigmoid: `1.0 / (1.0 + np.exp(-raw_score))`
- Returns 2D array with `[:, 0]` = P(class 0), `[:, 1]` = P(class 1)

**Multiclass classification**:
- Applies softmax (if not using custom objective)
- Returns 2D array of shape `(n_samples, n_classes)`

**Custom objectives**: May return probabilities directly without transformation

**Sources**: [python-package/lightgbm/sklearn.py:1512-2100]()

## Ranker-Specific Features

`LGBMRanker` is specialized for learning-to-rank tasks.

### Group Parameter Handling

Learning-to-rank requires grouping samples by query:

```mermaid
graph TB
    GroupParam["group parameter<br/>in fit()"]
    
    QueryGroups["Query groups<br/>[10, 20, 30]<br/>means 3 queries with<br/>10, 20, 30 docs each"]
    
    Dataset["lgb.Dataset<br/>with group info"]
    
    Training["Training with<br/>ranking objective"]
    
    EvalGroup["eval_group parameter<br/>for validation sets"]
    
    GroupParam --> QueryGroups
    QueryGroups --> Dataset
    Dataset --> Training
    EvalGroup --> Dataset
```

**Group format**: Array of integers indicating the number of samples in each group
- `[10, 20, 30]` means: first 10 samples are group 0, next 20 are group 1, last 30 are group 2
- `sum(group)` must equal number of samples

**Implementation** [python-package/lightgbm/sklearn.py:2220-2249]():
- Converts group array to proper format
- Passes to `lgb.Dataset` constructor
- Handles eval_group for validation sets similarly

### Default Objective and Metric

**Default configuration**:
- Objective: `'lambdarank'` [Line 2137]()
- Metric: `'ndcg'` (Normalized Discounted Cumulative Gain)
- Eval positions: Specified via `eval_at` parameter (e.g., `eval_at=[1, 3, 5]`)

### Score Method

Unlike classifiers/regressors, ranker uses a ranking-specific scoring metric:

**score()** [python-package/lightgbm/sklearn.py:2334-2353]():
- Computes NDCG (Normalized Discounted Cumulative Gain) by default
- Requires `group` parameter to identify query boundaries
- Returns higher-is-better score (range 0-1)

**Sources**: [python-package/lightgbm/sklearn.py:2102-2353]()

## Feature Importance and Attributes

After fitting, sklearn estimators expose several useful attributes.

### Standard Attributes

| Attribute | Description | Set By | Lines |
|-----------|-------------|--------|-------|
| `booster_` | Underlying `Booster` object | `fit()` | 1094 |
| `n_features_in_` | Number of features seen during fit | `validate_data()` | 885 |
| `feature_name_` | List of feature names | `Dataset` or auto-generated | 1102 |
| `feature_importances_` | Feature importance array | Computed after fit | 1096-1100 |
| `classes_` | Class labels (classifier only) | Label encoder | 1666 |
| `n_classes_` | Number of classes (classifier only) | Computed | 1667 |

### Feature Importance

Computed using `self.booster_.feature_importance()` [python-package/lightgbm/sklearn.py:1096-1100]():

**Types** (controlled by `importance_type` parameter):
- `'split'`: Number of times feature is used in a split (default)
- `'gain'`: Total gain of splits using the feature

**Access**:
```python
model.fit(X, y)
importances = model.feature_importances_  # numpy array
```

### Best Iteration Tracking

When early stopping is used:

| Attribute | Description | Lines |
|-----------|-------------|-------|
| `best_iteration_` | 1-based iteration with best score | 1086-1090 |
| `best_score_` | Dict of best scores per dataset per metric | 1087 |
| `evals_result_` | Full history of evaluation metrics | 1082-1084 |

**Sources**: [python-package/lightgbm/sklearn.py:1044-1106]()

## Serialization and Model Persistence

LightGBM scikit-learn estimators support multiple serialization methods.

### Serialization Methods

```mermaid
graph TB
    Estimator["Fitted LGBMModel"]
    
    subgraph "Serialization Options"
        Pickle["Python pickle<br/>Entire estimator"]
        Joblib["joblib.dump()<br/>sklearn standard"]
        CloudPickle["cloudpickle<br/>For lambdas"]
        BoosterSave["booster_.save_model()<br/>Model only"]
    end
    
    subgraph "Deserialization"
        PickleLoad["pickle.load()"]
        JoblibLoad["joblib.load()"]
        CloudLoad["cloudpickle.load()"]
        BoosterLoad["Booster(model_file=...)"]
    end
    
    Estimator --> Pickle
    Estimator --> Joblib
    Estimator --> CloudPickle
    Estimator --> BoosterSave
    
    Pickle --> PickleLoad
    Joblib --> JoblibLoad
    CloudPickle --> CloudLoad
    BoosterSave --> BoosterLoad
    
    PickleLoad --> Restored["Restored Estimator"]
    JoblibLoad --> Restored
    CloudLoad --> Restored
```

### Pickle Support

**Standard pickle** [tests/python_package_test/test_sklearn.py:1193-1236]():
```python
import pickle
# Save
with open('model.pkl', 'wb') as f:
    pickle.dump(model, f)
# Load
with open('model.pkl', 'rb') as f:
    model = pickle.load(f)
```

**What's serialized**:
- All estimator parameters
- Fitted `booster_` object
- `classes_`, `n_features_in_`, etc.
- Training history (`evals_result_`)

### Joblib Support

**Preferred for large numpy arrays**:
```python
import joblib
# Save
joblib.dump(model, 'model.pkl')
# Load
model = joblib.load('model.pkl')
```

### Model-Only Serialization

**Save just the booster** (no sklearn wrapper):
```python
model.booster_.save_model('model.txt')
# Later, load into new estimator
new_model = LGBMClassifier()
new_model.booster_ = lgb.Booster(model_file='model.txt')
```

**Limitations**: Loses sklearn-specific attributes like `classes_`, training history

**Sources**: [tests/python_package_test/test_sklearn.py:1193-1326]()

## Custom Objective and Evaluation Functions

The sklearn interface supports custom objectives and metrics with automatic signature adaptation.

### Custom Objective Usage

```mermaid
graph LR
    UserFunc["User custom objective<br/>def obj(y_true, y_pred, weight):<br/>    return grad, hess"]
    
    Wrapper["_ObjectiveFunctionWrapper<br/>wraps user function"]
    
    CoreSig["Core signature:<br/>def obj(preds, dataset):<br/>    return grad, hess"]
    
    Train["lightgbm.train()<br/>receives wrapped function"]
    
    UserFunc --> Wrapper
    Wrapper --> CoreSig
    CoreSig --> Train
```

**Example custom objective** [tests/python_package_test/test_sklearn.py:119-124]():
```python
def custom_asymmetric_obj(y_true, y_pred):
    residual = (y_true - y_pred).astype(np.float64)
    grad = np.where(residual < 0, -2 * 10.0 * residual, -2 * residual)
    hess = np.where(residual < 0, 2 * 10.0, 2.0)
    return grad, hess

model = LGBMRegressor(objective=custom_asymmetric_obj)
model.fit(X, y)
```

**Supported signatures**:
- `f(y_true, y_pred)` → `(grad, hess)`
- `f(y_true, y_pred, weight)` → `(grad, hess)`
- `f(y_true, y_pred, weight, group)` → `(grad, hess)` (for ranker)

### Custom Evaluation Usage

**Example custom metric** [tests/python_package_test/test_sklearn.py:143-145]():
```python
def constant_metric(y_true, y_pred):
    return "custom_metric", 0.0, False  # name, value, is_higher_better

model = LGBMRegressor()
model.fit(X, y, eval_set=[(X_val, y_val)], eval_metric=constant_metric)
```

**Return format**:
- Single tuple: `(eval_name, eval_result, is_higher_better)`
- List of tuples: For multiple metrics

**Access results**:
```python
model.evals_result_['valid_0']['custom_metric']  # list of values per iteration
```

### Wrapper Behavior

The wrappers [python-package/lightgbm/sklearn.py:155-321]():

1. **Signature inspection**: Use `inspect.signature()` to determine function arity
2. **Data extraction**: Extract labels, weights, groups from `Dataset`
3. **Function call**: Call user function with appropriate arguments
4. **Return handling**: Pass through user function's return value

**Sources**: [python-package/lightgbm/sklearn.py:155-321](), [tests/python_package_test/test_sklearn.py:119-176]()

## Common Patterns and Best Practices

### Early Stopping Pattern

```python
# Use early_stopping callback
model = LGBMClassifier(n_estimators=1000)
model.fit(
    X_train, y_train,
    eval_X=X_val, eval_y=y_val,
    callbacks=[lgb.early_stopping(stopping_rounds=50)]
)
print(f"Best iteration: {model.best_iteration_}")
print(f"Best score: {model.best_score_}")
```

**Automatically used**: If `early_stopping_round` is in parameters [Line 275-288 in engine.py]()

### Feature Importance Analysis

```python
import matplotlib.pyplot as plt

model.fit(X, y)

# Get importance
importance = model.feature_importances_
feature_names = model.feature_name_

# Plot
plt.barh(feature_names, importance)
plt.xlabel('Importance')
```

### GridSearchCV Pattern

```python
from sklearn.model_selection import GridSearchCV

param_grid = {
    'num_leaves': [31, 50, 70],
    'learning_rate': [0.01, 0.1],
    'n_estimators': [100, 200]
}

grid = GridSearchCV(
    estimator=LGBMClassifier(),
    param_grid=param_grid,
    cv=5,
    scoring='accuracy'
)

grid.fit(X, y)
print(f"Best params: {grid.best_params_}")
```

### Pipeline Pattern

```python
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('classifier', LGBMClassifier())
])

pipeline.fit(X_train, y_train)
predictions = pipeline.predict(X_test)
```

**Sources**: [tests/python_package_test/test_sklearn.py:361-387]()

---

# Page: Distributed Training with Dask

# Distributed Training with Dask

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
- [python-package/lightgbm/basic.py](python-package/lightgbm/basic.py)
- [python-package/lightgbm/callback.py](python-package/lightgbm/callback.py)
- [python-package/lightgbm/compat.py](python-package/lightgbm/compat.py)
- [python-package/lightgbm/dask.py](python-package/lightgbm/dask.py)
- [python-package/lightgbm/engine.py](python-package/lightgbm/engine.py)
- [python-package/lightgbm/sklearn.py](python-package/lightgbm/sklearn.py)
- [tests/python_package_test/test_basic.py](tests/python_package_test/test_basic.py)
- [tests/python_package_test/test_callback.py](tests/python_package_test/test_callback.py)
- [tests/python_package_test/test_dask.py](tests/python_package_test/test_dask.py)
- [tests/python_package_test/test_engine.py](tests/python_package_test/test_engine.py)
- [tests/python_package_test/test_sklearn.py](tests/python_package_test/test_sklearn.py)
- [tests/python_package_test/utils.py](tests/python_package_test/utils.py)

</details>



## Purpose and Scope

This page documents LightGBM's integration with Dask for distributed training, which allows training gradient boosting models on large datasets that are distributed across multiple machines or workers. The integration is maintained by LightGBM's core maintainers and supports Dask Array and Dask DataFrame collections.

**Scope:**
- Dask-specific estimator classes (`DaskLGBMClassifier`, `DaskLGBMRegressor`, `DaskLGBMRanker`)
- Worker coordination and network communication setup
- Distributed training and prediction workflows
- Data partitioning and handling in distributed environments

**Out of scope:** For general distributed learning concepts and other frameworks (Apache Spark, Ray, Mars), see the Parallel Learning Guide. For the core training engine and base estimator classes that Dask builds upon, see [3.3](#3.3) for scikit-learn interfaces and [3.2](#3.2) for the training engine.

Sources: [python-package/lightgbm/dask.py:1-8](), [docs/Parallel-Learning-Guide.rst:58-73]()

## System Architecture Overview

```mermaid
graph TB
    subgraph "User API Layer"
        DaskClassifier["DaskLGBMClassifier"]
        DaskRegressor["DaskLGBMRegressor"]
        DaskRanker["DaskLGBMRanker"]
    end
    
    subgraph "Dask Collections"
        DaskArray["dask.Array"]
        DaskDataFrame["dask.DataFrame"]
        DaskSeries["dask.Series"]
    end
    
    subgraph "Coordination Layer"
        DaskClient["dask.distributed.Client"]
        DaskScheduler["Dask Scheduler"]
        TrainFunc["_train() function"]
        PredictFunc["_predict() function"]
    end
    
    subgraph "Worker Execution"
        Worker1["Dask Worker 1<br/>_train_part()"]
        Worker2["Dask Worker 2<br/>_train_part()"]
        WorkerN["Dask Worker N<br/>_train_part()"]
    end
    
    subgraph "LightGBM Core per Worker"
        LocalModel1["LGBMClassifier/<br/>LGBMRegressor/<br/>LGBMRanker"]
        LocalModel2["LGBMClassifier/<br/>LGBMRegressor/<br/>LGBMRanker"]
        LocalModelN["LGBMClassifier/<br/>LGBMRegressor/<br/>LGBMRanker"]
    end
    
    subgraph "Network Communication"
        SocketComm["Socket Communication<br/>machines parameter"]
        PortAssign["_assign_open_ports_to_workers()"]
    end
    
    DaskClassifier --> TrainFunc
    DaskRegressor --> TrainFunc
    DaskRanker --> TrainFunc
    
    DaskArray --> TrainFunc
    DaskDataFrame --> TrainFunc
    DaskSeries --> TrainFunc
    
    TrainFunc --> DaskClient
    DaskClient --> DaskScheduler
    
    DaskScheduler --> Worker1
    DaskScheduler --> Worker2
    DaskScheduler --> WorkerN
    
    TrainFunc --> PortAssign
    PortAssign --> SocketComm
    
    Worker1 --> LocalModel1
    Worker2 --> LocalModel2
    WorkerN --> LocalModelN
    
    LocalModel1 -.network.-> SocketComm
    LocalModel2 -.network.-> SocketComm
    LocalModelN -.network.-> SocketComm
    
    SocketComm -.sync histograms/trees.-> LocalModel1
    SocketComm -.sync histograms/trees.-> LocalModel2
    SocketComm -.sync histograms/trees.-> LocalModelN
```

**Key Design Principles:**
- Each Dask worker trains a local LightGBM model on its data partition
- Workers communicate via sockets to synchronize during training (histogram aggregation, tree structure sync)
- Only one worker's trained model is returned to the client
- Data remains distributed throughout training (no centralization)

Sources: [python-package/lightgbm/dask.py:55-59](), [python-package/lightgbm/dask.py:377-685]()

## Core Components

### Estimator Classes

The Dask integration provides three main estimator classes that inherit from and extend the standard scikit-learn compatible LightGBM estimators:

| Class | Inherits From | Purpose |
|-------|---------------|---------|
| `DaskLGBMClassifier` | `LGBMClassifier` | Binary and multiclass classification |
| `DaskLGBMRegressor` | `LGBMRegressor` | Regression tasks |
| `DaskLGBMRanker` | `LGBMRanker` | Learning-to-rank tasks |

All three classes override the `fit()` and `predict()` methods to handle distributed data collections.

Sources: [python-package/lightgbm/dask.py:699-736](), [python-package/lightgbm/dask.py:1145-1182](), [python-package/lightgbm/dask.py:1542-1579]()

### Key Functions

```mermaid
graph TB
    subgraph "Public API Functions"
        Train["_train(client, data, label, ...)"]
        Predict["_predict(model, data, ...)"]
    end
    
    subgraph "Worker Functions"
        TrainPart["_train_part(params, model_factory,<br/>list_of_parts, machines, ...)"]
        PredictPart["_predict_part(model, data, ...)"]
    end
    
    subgraph "Network Setup"
        GetClient["_get_dask_client(client)"]
        AssignPorts["_assign_open_ports_to_workers(client, workers)"]
        AcquirePort["_acquire_port()"]
        RemoteSocket["_RemoteSocket"]
    end
    
    subgraph "Data Processing"
        SplitToParts["_split_to_parts(data, is_matrix)"]
        Concat["_concat(seq)"]
        RemoveListPadding["_remove_list_padding(*args)"]
    end
    
    Train --> GetClient
    Train --> SplitToParts
    Train --> AssignPorts
    Train --> TrainPart
    
    Predict --> GetClient
    Predict --> SplitToParts
    Predict --> PredictPart
    
    AssignPorts --> AcquirePort
    AcquirePort --> RemoteSocket
    
    TrainPart --> Concat
    TrainPart --> RemoveListPadding
```

**Function Responsibilities:**

- `_train()` [python-package/lightgbm/dask.py:377-685](): Orchestrates distributed training, handles data partitioning, network setup, and launches `_train_part()` on each worker
- `_train_part()` [python-package/lightgbm/dask.py:187-376](): Executed on each worker, concatenates local data partitions, sets up network parameters, and calls the standard LightGBM `fit()` method
- `_predict()` [python-package/lightgbm/dask.py:688-805](): Orchestrates distributed prediction across workers
- `_predict_part()` [python-package/lightgbm/dask.py:808-848](): Executed on each worker for local prediction

Sources: [python-package/lightgbm/dask.py:187-376](), [python-package/lightgbm/dask.py:377-685](), [python-package/lightgbm/dask.py:688-848]()

## Network Setup and Communication

### Port Assignment and Socket Management

LightGBM's distributed training uses socket-based communication for synchronizing histogram data and tree structures between workers. The Dask integration handles network setup automatically.

```mermaid
graph TB
    subgraph "Network Setup Process"
        Start["Start: _assign_open_ports_to_workers()"]
        SubmitAcquire["Submit _acquire_port() to each worker"]
        RemoteSocket["Worker creates _RemoteSocket"]
        BindSocket["Socket binds to port 0<br/>(OS assigns available port)"]
        GatherPorts["Gather port numbers from all workers"]
        BuildMachines["Build machines string:<br/>'host1:port1,host2:port2,...'"]
    end
    
    subgraph "Worker Socket Lifecycle"
        Acquire["_RemoteSocket.acquire()"]
        HoldPort["Socket held open during training"]
        Release["_RemoteSocket.release()<br/>after model.fit()"]
    end
    
    Start --> SubmitAcquire
    SubmitAcquire --> RemoteSocket
    RemoteSocket --> Acquire
    Acquire --> BindSocket
    BindSocket --> GatherPorts
    GatherPorts --> BuildMachines
    
    BuildMachines -.passed to.-> HoldPort
    HoldPort --> Release
```

**Key Classes:**

- `_RemoteSocket` [python-package/lightgbm/dask.py:67-76](): Wrapper for socket management on workers
  - `acquire()`: Creates and binds a socket to get an available port
  - `release()`: Closes the socket after training completes

- `_acquire_port()` [python-package/lightgbm/dask.py:78-82](): Returns a tuple of (`_RemoteSocket` instance, port number)

**Network Parameters:**

When `_train_part()` executes on each worker, it receives these network parameters:

```python
network_params = {
    "machines": "host1:port1,host2:port2,...",  # All worker addresses
    "local_listen_port": port,                   # This worker's port
    "time_out": time_out,                        # Socket timeout in minutes
    "num_machines": num_machines                 # Total number of workers
}
```

These parameters are merged into the model's training parameters and passed to LightGBM's C++ core, which handles the actual socket communication.

Sources: [python-package/lightgbm/dask.py:67-150](), [python-package/lightgbm/dask.py:200-207]()

### Machine String Construction

The `machines` parameter is a comma-separated list of `hostname:port` pairs. The Dask integration constructs this from worker information:

1. Get list of Dask workers from the scheduler
2. Extract hostname from each worker's address (via `urlparse`)
3. Assign ports to workers using `_assign_open_ports_to_workers()`
4. Build string: `"worker1_host:port1,worker2_host:port2,..."`

Sources: [python-package/lightgbm/dask.py:115-150](), [python-package/lightgbm/dask.py:461-476]()

## Training Workflow

### End-to-End Training Process

```mermaid
sequenceDiagram
    participant User
    participant DaskEstimator["DaskLGBMClassifier/<br/>Regressor/Ranker"]
    participant TrainFunc["_train()"]
    participant Client["Dask Client"]
    participant Worker1["Worker 1"]
    participant Worker2["Worker 2"]
    participant LGB1["LGBMModel (Worker 1)"]
    participant LGB2["LGBMModel (Worker 2)"]
    
    User->>DaskEstimator: fit(dX, dy)
    DaskEstimator->>TrainFunc: _train(client, data, label, ...)
    TrainFunc->>TrainFunc: _split_to_parts(data)
    TrainFunc->>Client: Get worker list
    Client-->>TrainFunc: [worker1, worker2, ...]
    TrainFunc->>Client: _assign_open_ports_to_workers()
    Client->>Worker1: _acquire_port()
    Client->>Worker2: _acquire_port()
    Worker1-->>Client: (socket1, port1)
    Worker2-->>Client: (socket2, port2)
    TrainFunc->>TrainFunc: Build machines string
    TrainFunc->>Client: Submit _train_part() to workers
    Client->>Worker1: _train_part(params, list_of_parts, ...)
    Client->>Worker2: _train_part(params, list_of_parts, ...)
    
    Worker1->>Worker1: _concat() local parts
    Worker2->>Worker2: _concat() local parts
    Worker1->>LGB1: model.fit(data, label, ...)
    Worker2->>LGB2: model.fit(data, label, ...)
    
    Note over LGB1,LGB2: Socket communication for<br/>histogram sync, tree sync
    
    LGB1-->>Worker1: Trained model
    LGB2-->>Worker2: Trained model
    Worker1->>Worker1: socket.release()
    Worker2->>Worker2: socket.release()
    Worker1-->>Client: model (if return_model=True)
    Worker2-->>Client: None
    Client-->>TrainFunc: Local model from one worker
    TrainFunc-->>DaskEstimator: model
    DaskEstimator-->>User: self (with fitted model)
```

**Key Steps:**

1. **Data Partitioning** [python-package/lightgbm/dask.py:378-439](): `_split_to_parts()` converts Dask collections to delayed objects representing partitions

2. **Worker Assignment** [python-package/lightgbm/dask.py:441-460](): Determine which workers will participate and how many parts each will receive

3. **Network Setup** [python-package/lightgbm/dask.py:461-493](): Assign ports and build the `machines` string

4. **Launch Training** [python-package/lightgbm/dask.py:495-660](): Submit `_train_part()` to each worker with its assigned data partitions and network parameters

5. **Local Training** [python-package/lightgbm/dask.py:187-376](): Each worker:
   - Concatenates its assigned partitions using `_concat()`
   - Creates a local `LGBMClassifier`, `LGBMRegressor`, or `LGBMRanker`
   - Calls `fit()` with network parameters
   - LightGBM's C++ core handles socket communication with other workers
   - Releases the socket after training

6. **Model Collection** [python-package/lightgbm/dask.py:661-684](): Only one worker returns its trained model; others return `None`

Sources: [python-package/lightgbm/dask.py:377-685](), [python-package/lightgbm/dask.py:187-376]()

### Evaluation Set Handling

The Dask integration supports distributed evaluation sets with special handling to avoid data duplication:

**Special Sentinel Values** [python-package/lightgbm/dask.py:84-94]():

```python
class _DatasetNames(Enum):
    TRAINSET = auto()      # Refers to training data
    SAMPLE_WEIGHT = auto() # Refers to training sample_weight
    INIT_SCORE = auto()    # Refers to training init_score
    GROUP = auto()         # Refers to training group
```

These sentinels allow a validation set to reference the training data (e.g., for in-sample evaluation) without duplicating the data across workers.

**Evaluation Set Construction** [python-package/lightgbm/dask.py:229-373]():

During `_train_part()`, the function:
1. Checks the maximum number of eval sets across all parts
2. Consolidates each eval set component across parts
3. Replaces sentinels with actual data references
4. Builds `local_eval_set`, `local_eval_sample_weight`, `local_eval_init_score`, and `local_eval_group`
5. Pads missing eval set names in `evals_result_` and `best_score_` dictionaries

Sources: [python-package/lightgbm/dask.py:84-94](), [python-package/lightgbm/dask.py:229-373](), [python-package/lightgbm/dask.py:169-185]()

## Prediction Workflow

### Distributed Prediction Process

```mermaid
graph TB
    subgraph "Prediction Orchestration"
        PredictCall["predict(dX)"]
        CheckFitted["Check model is fitted"]
        GetParams["Get prediction parameters"]
        CallPredict["_predict(model, data, params)"]
    end
    
    subgraph "Data Distribution"
        SplitData["_split_to_parts(data)"]
        AssignToWorkers["Assign parts to workers"]
    end
    
    subgraph "Worker Prediction"
        PredictPart["_predict_part(model, parts)"]
        LocalPredict["model.predict(local_data)"]
        ReturnPreds["Return predictions"]
    end
    
    subgraph "Result Aggregation"
        GatherPreds["Gather all prediction futures"]
        ReconstructDask["Reconstruct Dask collection"]
        ReturnResult["Return dask.Array or dask.DataFrame"]
    end
    
    PredictCall --> CheckFitted
    CheckFitted --> GetParams
    GetParams --> CallPredict
    CallPredict --> SplitData
    SplitData --> AssignToWorkers
    AssignToWorkers --> PredictPart
    PredictPart --> LocalPredict
    LocalPredict --> ReturnPreds
    ReturnPreds --> GatherPreds
    GatherPreds --> ReconstructDask
    ReconstructDask --> ReturnResult
```

**Prediction Methods:**

Each Dask estimator provides these prediction methods:

| Method | Returns | Use Case |
|--------|---------|----------|
| `predict()` | Class labels (classifier) or values (regressor/ranker) | Standard predictions |
| `predict_proba()` | Class probabilities | Classification probability estimates |
| `to_local()` | Standard `LGBMClassifier`/`LGBMRegressor`/`LGBMRanker` | Convert to non-distributed model |

**Key Implementation Details:**

1. **No Network Communication**: Unlike training, prediction does not require workers to communicate with each other. Each worker independently applies the model to its local data partition.

2. **Model Broadcasting** [python-package/lightgbm/dask.py:713-730](): The fitted model is broadcast to all workers, so each has a complete copy.

3. **Partition-wise Prediction** [python-package/lightgbm/dask.py:808-848](): `_predict_part()` receives the model and data parts, calls the standard `predict()` method, and returns results.

4. **Result Reconstruction** [python-package/lightgbm/dask.py:750-805](): Predictions from all workers are collected as delayed objects and reassembled into a Dask Array or DataFrame matching the input structure.

Sources: [python-package/lightgbm/dask.py:688-805](), [python-package/lightgbm/dask.py:808-848](), [python-package/lightgbm/dask.py:920-1006]()

## Data Handling

### Supported Data Types

The Dask integration accepts multiple Dask collection types as inputs:

| Collection Type | Training Features (X) | Labels (y) | Sample Weights | Groups (ranking) |
|-----------------|----------------------|------------|----------------|-------------------|
| `dask.array.Array` | ✓ | ✓ | ✓ | ✓ |
| `dask.dataframe.DataFrame` | ✓ | ✗ | ✓ | ✗ |
| `dask.dataframe.Series` | ✗ | ✓ | ✓ | ✓ |

Sources: [python-package/lightgbm/dask.py:61-65]()

### Data Partitioning Strategy

```mermaid
graph LR
    subgraph "Input Collections"
        DX["dask.Array or<br/>dask.DataFrame<br/>(partitioned)"]
        DY["dask.Array or<br/>dask.Series<br/>(partitioned)"]
    end
    
    subgraph "Partition Conversion"
        ToDelayed["to_delayed()"]
        DelayedParts["List of delayed objects<br/>(one per partition)"]
    end
    
    subgraph "Worker Assignment"
        Worker1Parts["Worker 1: parts [0,3,6]"]
        Worker2Parts["Worker 2: parts [1,4,7]"]
        Worker3Parts["Worker 3: parts [2,5,8]"]
    end
    
    subgraph "Local Concatenation"
        Concat1["_concat([part0, part3, part6])"]
        Concat2["_concat([part1, part4, part7])"]
        Concat3["_concat([part2, part5, part8])"]
    end
    
    DX --> ToDelayed
    DY --> ToDelayed
    ToDelayed --> DelayedParts
    DelayedParts --> Worker1Parts
    DelayedParts --> Worker2Parts
    DelayedParts --> Worker3Parts
    Worker1Parts --> Concat1
    Worker2Parts --> Concat2
    Worker3Parts --> Concat3
```

**Partitioning Process:**

1. **Convert to Delayed** [python-package/lightgbm/dask.py:378-439](): `_split_to_parts()` calls `to_delayed()` on Dask collections to get a list/array of delayed objects

2. **Flatten Arrays** [python-package/lightgbm/dask.py:379-392](): For 2D Dask Arrays, flatten to 1D list of delayed objects (each representing one chunk)

3. **Round-Robin Assignment** [python-package/lightgbm/dask.py:441-460](): Distribute parts to workers in round-robin fashion to balance load

4. **Local Concatenation** [python-package/lightgbm/dask.py:152-163](), [python-package/lightgbm/dask.py:210-212](): `_concat()` handles multiple data types:
   - `numpy.ndarray`: Uses `np.concatenate()`
   - `pandas.DataFrame`/`Series`: Uses `concat()` from compat module
   - `scipy.sparse` matrices: Uses `scipy.sparse.vstack()`

Sources: [python-package/lightgbm/dask.py:152-163](), [python-package/lightgbm/dask.py:378-460](), [python-package/lightgbm/dask.py:210-212]()

### Categorical Feature Support

For Dask DataFrames with categorical columns, the integration preserves categorical types through the distribution process:

1. **DataFrame Chunking** [python-package/lightgbm/dask.py:396-405](): When splitting DataFrames, the code checks if columns have categorical dtype
2. **Category Preservation**: Pandas categorical columns are maintained during partition-wise processing
3. **Automatic Detection**: If `categorical_feature='auto'`, the standard LightGBM logic detects categorical columns from pandas dtypes

Sources: [python-package/lightgbm/dask.py:396-405](), [tests/python_package_test/test_dask.py:174-181]()

## Configuration and Parameters

### Dask-Specific Parameters

The Dask estimators accept all standard LightGBM parameters plus these Dask-specific ones:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `client` | `dask.distributed.Client` or `None` | `None` | Dask client for job submission. If `None`, uses `default_client()` |
| `time_out` | `int` | `120` | Socket timeout in minutes for network communication |
| `return_model` | `bool` | `True` | (Internal) Whether to return the trained model from workers |

Sources: [python-package/lightgbm/dask.py:851-912](), [python-package/lightgbm/dask.py:187-199]()

### Tree Learner Selection

When using Dask, the `tree_learner` parameter determines the parallelization strategy:

| Value | Description | Best For |
|-------|-------------|----------|
| `"data"` | Data parallel | Large number of rows, moderate features |
| `"feature"` | Feature parallel | Large number of features, moderate rows |
| `"voting"` | Voting parallel | Both dimensions large |

This parameter is passed to LightGBM's C++ core and controls how workers communicate during histogram construction and tree building.

Sources: [docs/Parallel-Learning-Guide.rst:16-40](), [python-package/lightgbm/dask.py:377-398]()

### Client Management

The Dask integration provides flexible client handling:

```python
# Option 1: Explicit client
from dask.distributed import Client, LocalCluster

cluster = LocalCluster(n_workers=4)
client = Client(cluster)
dask_model = lgb.DaskLGBMClassifier(client=client)

# Option 2: Use default client
# (assumes a client is already active in the session)
dask_model = lgb.DaskLGBMClassifier()  # Uses default_client()
```

The `_get_dask_client()` function [python-package/lightgbm/dask.py:96-113]() handles both cases.

Sources: [python-package/lightgbm/dask.py:96-113]()

## Relationship to Core LightGBM Components

### Inheritance and Delegation

```mermaid
graph TB
    subgraph "Scikit-learn Base Classes"
        BaseEstimator["sklearn.base.BaseEstimator"]
        ClassifierMixin["sklearn.base.ClassifierMixin"]
        RegressorMixin["sklearn.base.RegressorMixin"]
    end
    
    subgraph "LightGBM Estimators"
        LGBMModel["LGBMModel"]
        LGBMClassifier["LGBMClassifier"]
        LGBMRegressor["LGBMRegressor"]
        LGBMRanker["LGBMRanker"]
    end
    
    subgraph "Dask Estimators"
        DaskLGBMClassifier["DaskLGBMClassifier"]
        DaskLGBMRegressor["DaskLGBMRegressor"]
        DaskLGBMRanker["DaskLGBMRanker"]
    end
    
    subgraph "Core Classes"
        Booster["Booster<br/>(C++ wrapper)"]
        Dataset["Dataset<br/>(data handler)"]
    end
    
    BaseEstimator --> LGBMModel
    ClassifierMixin --> LGBMClassifier
    RegressorMixin --> LGBMRegressor
    
    LGBMModel --> LGBMClassifier
    LGBMModel --> LGBMRegressor
    LGBMModel --> LGBMRanker
    
    LGBMClassifier --> DaskLGBMClassifier
    LGBMRegressor --> DaskLGBMRegressor
    LGBMRanker --> DaskLGBMRanker
    
    LGBMModel -.creates.-> Booster
    LGBMModel -.creates.-> Dataset
```

**Key Relationships:**

1. **Inheritance**: Dask estimators inherit from their non-distributed counterparts (`DaskLGBMClassifier` extends `LGBMClassifier`, etc.)

2. **Override Pattern**: Dask estimators override only `fit()` and `predict()` methods. All other methods (`get_params()`, `set_params()`, `score()`, etc.) are inherited.

3. **Delegation**: Inside `_train_part()`, the Dask integration creates a standard `LGBMClassifier`/`LGBMRegressor`/`LGBMRanker` and calls its `fit()` method with network parameters.

4. **Model Reuse**: The `to_local()` method [python-package/lightgbm/dask.py:1007-1047]() returns the underlying standard LightGBM model, allowing seamless transition between distributed and local execution.

Sources: [python-package/lightgbm/dask.py:699-736](), [python-package/lightgbm/dask.py:1145-1182](), [python-package/lightgbm/dask.py:1542-1579](), [python-package/lightgbm/dask.py:334-366]()

### Training Engine Integration

The Dask integration leverages the standard LightGBM training engine:

```mermaid
graph LR
    subgraph "Dask Layer"
        TrainPart["_train_part()"]
    end
    
    subgraph "Estimator Layer"
        EstimatorFit["LGBMModel.fit()"]
    end
    
    subgraph "Engine Layer"
        TrainFunc["train() function"]
    end
    
    subgraph "Core Layer"
        BoosterUpdate["Booster.update()"]
        NetworkSync["Network synchronization<br/>(C++ core)"]
    end
    
    TrainPart --> EstimatorFit
    EstimatorFit --> TrainFunc
    TrainFunc --> BoosterUpdate
    BoosterUpdate -.-> NetworkSync
    NetworkSync -.histogram aggregation.-> BoosterUpdate
```

**Integration Points:**

1. `_train_part()` creates a local model instance (e.g., `LGBMClassifier(local_listen_port=port, machines=machines_str, ...)`)

2. Calls `model.fit(data, label, ...)` with network parameters included

3. The standard `LGBMModel.fit()` method [python-package/lightgbm/sklearn.py:683-954]() delegates to `train()` [python-package/lightgbm/engine.py:109-354]()

4. `train()` creates a `Booster` and calls `update()` in a loop

5. The C++ `Booster` implementation uses the `machines` and `local_listen_port` parameters to establish socket connections and synchronize data

Sources: [python-package/lightgbm/dask.py:334-366](), [python-package/lightgbm/sklearn.py:683-954](), [python-package/lightgbm/engine.py:109-354]()

---

# Page: R Package

# R Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [R-package/R/lgb.Booster.R](R-package/R/lgb.Booster.R)
- [R-package/R/lgb.Dataset.R](R-package/R/lgb.Dataset.R)
- [R-package/R/lgb.Predictor.R](R-package/R/lgb.Predictor.R)
- [R-package/R/utils.R](R-package/R/utils.R)
- [R-package/man/predict.lgb.Booster.Rd](R-package/man/predict.lgb.Booster.Rd)
- [R-package/tests/testthat/test_Predictor.R](R-package/tests/testthat/test_Predictor.R)
- [R-package/tests/testthat/test_dataset.R](R-package/tests/testthat/test_dataset.R)
- [R-package/tests/testthat/test_utils.R](R-package/tests/testthat/test_utils.R)

</details>



## Purpose and Scope

The R package provides an R interface to LightGBM's core C++ engine. It wraps the C API using R6 classes and exposes gradient boosting functionality through idiomatic R functions and methods. This page covers the overall architecture, R6 class system, C API integration, and handle management patterns.

For detailed documentation on the core R6 objects (`lgb.Dataset`, `lgb.Booster`, `lgb.Predictor`), see [Core R6 Objects](#4.1). For training and prediction workflows including field management and validation patterns, see [Training and Prediction Workflow](#4.2).

## Package Architecture

The R package is organized around three primary R6 classes that manage opaque C++ pointers (handles) to objects in the core library. All data exchange with the C++ layer happens through `.Call()` invocations defined in the C API.

### High-Level Component Structure

```mermaid
graph TB
    subgraph "R User Space"
        UserFunctions["User-facing functions<br/>lgb.train(), lgb.cv()<br/>lgb.Dataset(), lgb.Dataset.create.valid()"]
        S3Methods["S3 methods<br/>predict.lgb.Booster<br/>dim.lgb.Dataset<br/>dimnames.lgb.Dataset"]
    end
    
    subgraph "R6 Class Layer"
        Dataset["Dataset R6 Class<br/>R-package/R/lgb.Dataset.R<br/>Manages training/validation data"]
        Booster["Booster R6 Class<br/>R-package/R/lgb.Booster.R<br/>Manages model training/evaluation"]
        Predictor["Predictor R6 Class<br/>R-package/R/lgb.Predictor.R<br/>Manages model inference"]
    end
    
    subgraph "Utilities"
        Utils["Helper Functions<br/>R-package/R/utils.R<br/>.params2str(), .check_eval()<br/>.check_wrapper_param()"]
        Validation[".is_Booster()<br/>.is_Dataset()<br/>.is_Predictor()<br/>.is_null_handle()"]
    end
    
    subgraph "C API Interface Layer"
        DatasetCAPI["Dataset C API<br/>LGBM_DatasetCreateFromMat_R<br/>LGBM_DatasetCreateFromCSC_R<br/>LGBM_DatasetSetField_R"]
        BoosterCAPI["Booster C API<br/>LGBM_BoosterCreate_R<br/>LGBM_BoosterUpdateOneIter_R<br/>LGBM_BoosterPredictForMat_R"]
        PredictorCAPI["Predictor C API<br/>LGBM_BoosterPredictForFile_R<br/>LGBM_BoosterPredictForCSR_R<br/>LGBM_BoosterPredictSparseOutput_R"]
        HandleMgmt["Handle Management<br/>LGBM_DatasetFree_R<br/>LGBM_BoosterFree_R<br/>LGBM_HandleIsNull_R"]
    end
    
    subgraph "C++ Core Engine"
        CoreDataset["Dataset Class<br/>C++ Implementation"]
        CoreBooster["GBDT Class<br/>C++ Implementation"]
        CoreCAPI["C API Layer<br/>src/c_api.cpp"]
    end
    
    UserFunctions --> Dataset
    UserFunctions --> Booster
    UserFunctions --> Predictor
    S3Methods --> Dataset
    S3Methods --> Booster
    S3Methods --> Predictor
    
    Dataset --> Utils
    Booster --> Utils
    Predictor --> Utils
    
    Dataset -.-> Validation
    Booster -.-> Validation
    Predictor -.-> Validation
    
    Dataset --> DatasetCAPI
    Booster --> BoosterCAPI
    Predictor --> PredictorCAPI
    
    DatasetCAPI --> HandleMgmt
    BoosterCAPI --> HandleMgmt
    PredictorCAPI --> HandleMgmt
    
    DatasetCAPI --> CoreCAPI
    BoosterCAPI --> CoreCAPI
    PredictorCAPI --> CoreCAPI
    
    CoreCAPI --> CoreDataset
    CoreCAPI --> CoreBooster
```

**Sources:** [R-package/R/lgb.Dataset.R](), [R-package/R/lgb.Booster.R](), [R-package/R/lgb.Predictor.R](), [R-package/R/utils.R]()

## R6 Class System

The R package uses R6 (reference classes) rather than S3 or S4 for its core objects. This provides encapsulation, private members, and mutable state suitable for managing C++ handles with finalizers.

### Core R6 Classes and Their Responsibilities

```mermaid
graph LR
    subgraph "Dataset R6 Class"
        DatasetPublic["Public Methods<br/>initialize()<br/>construct()<br/>create_valid()<br/>get_field() / set_field()<br/>get_colnames() / set_colnames()<br/>dim()<br/>slice()<br/>save_binary()"]
        DatasetPrivate["Private Members<br/>handle (externalptr)<br/>raw_data<br/>params<br/>reference<br/>categorical_feature<br/>predictor<br/>info (label, weight, group, init_score)<br/>finalize()"]
    end
    
    subgraph "Booster R6 Class"
        BoosterPublic["Public Methods<br/>initialize()<br/>update()<br/>rollback_one_iter()<br/>eval() / eval_train() / eval_valid()<br/>predict()<br/>save_model()<br/>dump_model()<br/>to_predictor()<br/>configure_fast_predict()"]
        BoosterPrivate["Private Members<br/>handle (externalptr)<br/>train_set<br/>valid_sets<br/>num_class<br/>predict_buffer<br/>fast_predict_config<br/>inner_predict() / inner_eval()<br/>finalize()"]
    end
    
    subgraph "Predictor R6 Class"
        PredictorPublic["Public Methods<br/>initialize()<br/>current_iter()<br/>predict()"]
        PredictorPrivate["Private Members<br/>handle (externalptr)<br/>need_free_handle<br/>params<br/>fast_predict_config<br/>check_can_use_fast_predict_config()<br/>finalize()"]
    end
    
    DatasetPublic --- DatasetPrivate
    BoosterPublic --- BoosterPrivate
    PredictorPublic --- PredictorPrivate
    
    BoosterPrivate --> DatasetPrivate
    BoosterPrivate --> PredictorPrivate
```

**Sources:** [R-package/R/lgb.Dataset.R:28-759](), [R-package/R/lgb.Booster.R:3-874](), [R-package/R/lgb.Predictor.R:5-530]()

### Class Definitions and Key Patterns

All three R6 classes follow a consistent pattern:

1. **Handle Management**: Each class stores a C++ pointer in `private$handle` with class `"lgb.Dataset.handle"`, `"lgb.Booster.handle"`, or `"lgb.Predictor.handle"` [R-package/R/lgb.Dataset.R:280-281](), [R-package/R/lgb.Booster.R:96-97](), [R-package/R/lgb.Predictor.R:45-46]()

2. **Lazy Construction**: Dataset objects can exist in an unconstructed state (NULL handle) until `construct()` is called [R-package/R/lgb.Dataset.R:126-131]()

3. **Finalizers**: Private `finalize()` methods free C++ resources when R objects are garbage collected [R-package/R/lgb.Dataset.R:708-715](), [R-package/R/lgb.Booster.R:706-713](), [R-package/R/lgb.Predictor.R:518-527]()

4. **Validation Helpers**: Package exports type-checking functions: `.is_Dataset()`, `.is_Booster()`, `.is_Predictor()`, `.is_null_handle()` [R-package/R/utils.R:1-20]()

## C API Integration

The R package communicates with the C++ core exclusively through C API functions exposed via `.Call()`. The C API provides handle-based access to LightGBM's core functionality.

### C API Function Categories

| Category | Representative Functions | Purpose |
|----------|-------------------------|---------|
| **Dataset Creation** | `LGBM_DatasetCreateFromMat_R`, `LGBM_DatasetCreateFromCSC_R`, `LGBM_DatasetCreateFromFile_R` | Construct Dataset handles from matrices, sparse matrices, or files |
| **Dataset Field Access** | `LGBM_DatasetSetField_R`, `LGBM_DatasetGetField_R`, `LGBM_DatasetGetFieldSize_R` | Get/set label, weight, group, init_score |
| **Dataset Properties** | `LGBM_DatasetGetNumData_R`, `LGBM_DatasetGetNumFeature_R`, `LGBM_DatasetGetFeatureNames_R` | Query dimensions and feature names |
| **Booster Creation** | `LGBM_BoosterCreate_R`, `LGBM_BoosterCreateFromModelfile_R`, `LGBM_BoosterLoadModelFromString_R` | Create Booster from Dataset or load from file/string |
| **Booster Training** | `LGBM_BoosterUpdateOneIter_R`, `LGBM_BoosterUpdateOneIterCustom_R`, `LGBM_BoosterRollbackOneIter_R` | Execute boosting iterations |
| **Booster Prediction** | `LGBM_BoosterPredictForMat_R`, `LGBM_BoosterPredictForCSR_R`, `LGBM_BoosterPredictForCSC_R` | Generate predictions from various input formats |
| **Fast Single-Row Prediction** | `LGBM_BoosterPredictForMatSingleRowFast_R`, `LGBM_BoosterPredictForCSRSingleRowFast_R` | Optimized single-row inference |
| **Handle Management** | `LGBM_DatasetFree_R`, `LGBM_BoosterFree_R`, `LGBM_HandleIsNull_R` | Free resources and check handle validity |

**Sources:** [R-package/R/lgb.Dataset.R:213-275](), [R-package/R/lgb.Booster.R:31-85](), [R-package/R/lgb.Predictor.R:93-441]()

### Data Type Support Matrix

The R package handles multiple input data types through specialized C API functions:

```mermaid
graph TB
    subgraph "R Data Types"
        DenseMatrix["Dense Matrix<br/>(matrix, double)"]
        SparseCSC["Sparse CSC<br/>(dgCMatrix)"]
        SparseCSR["Sparse CSR<br/>(dgRMatrix)"]
        SparseVector["Sparse Vector<br/>(dsparseVector)"]
        TextFile["Text File<br/>(character path)"]
        BinaryFile["Binary Dataset<br/>(character path)"]
    end
    
    subgraph "C API Functions"
        CreateFromMat["LGBM_DatasetCreateFromMat_R<br/>storage.mode: double<br/>nrow, ncol"]
        CreateFromCSC["LGBM_DatasetCreateFromCSC_R<br/>@p, @i, @x<br/>length(p), length(x), nrow"]
        CreateFromFile["LGBM_DatasetCreateFromFile_R<br/>path, params_str"]
    end
    
    subgraph "Prediction Functions"
        PredictMat["LGBM_BoosterPredictForMat_R<br/>Single/multi-row dense"]
        PredictCSR["LGBM_BoosterPredictForCSR_R<br/>Multi-row sparse CSR"]
        PredictCSC["LGBM_BoosterPredictForCSC_R<br/>Multi-row sparse CSC"]
        PredictCSRSingle["LGBM_BoosterPredictForCSRSingleRow_R<br/>Single-row sparse"]
        PredictFile["LGBM_BoosterPredictForFile_R<br/>File-based prediction"]
    end
    
    DenseMatrix --> CreateFromMat
    SparseCSC --> CreateFromCSC
    TextFile --> CreateFromFile
    BinaryFile --> CreateFromFile
    
    DenseMatrix --> PredictMat
    SparseCSR --> PredictCSR
    SparseCSC --> PredictCSC
    SparseVector --> PredictCSRSingle
    TextFile --> PredictFile
```

**Sources:** [R-package/R/lgb.Dataset.R:220-257](), [R-package/R/lgb.Predictor.R:244-448]()

### Storage Mode Conversion

The R package automatically converts matrix storage modes to `"double"` before passing to C API:

```r
# From lgb.Dataset.R:73-75
if (storage.mode(data) != "double") {
  storage.mode(data) <- "double"
}

# From lgb.Predictor.R:246-249
if (storage.mode(data) != "double") {
  storage.mode(data) <- "double"
}
```

This ensures compatibility with LightGBM's C++ implementation which expects double-precision floating point arrays.

**Sources:** [R-package/R/lgb.Dataset.R:70-76](), [R-package/R/lgb.Predictor.R:244-249]()

## Handle Management and Lifecycle

The R package uses a handle-based pattern to manage C++ object lifetimes across the R-C++ boundary. Each R6 object maintains an external pointer (`externalptr`) that references a C++ object.

### Handle Lifecycle Pattern

```mermaid
graph TB
    R_Creation["R Object Creation<br/>Dataset$new() or Booster$new()"]
    Uninitialized["Uninitialized State<br/>private$handle = NULL"]
    Construction["Construction<br/>$construct() or initialize()"]
    API_Call[".Call(LGBM_*Create*_R, ...)"]
    Handle_Set["Handle Assignment<br/>class(handle) = 'lgb.*.handle'<br/>private$handle = handle"]
    Active_Use["Active Usage<br/>Methods use private$handle"]
    Finalization["Garbage Collection<br/>or explicit finalize()"]
    API_Free[".Call(LGBM_*Free_R, handle)"]
    Handle_NULL["Handle Set to NULL<br/>private$handle = NULL"]
    
    R_Creation --> Uninitialized
    Uninitialized --> Construction
    Construction --> API_Call
    API_Call --> Handle_Set
    Handle_Set --> Active_Use
    Active_Use --> Finalization
    Finalization --> API_Free
    API_Free --> Handle_NULL
```

**Sources:** [R-package/R/lgb.Dataset.R:126-281](), [R-package/R/lgb.Booster.R:14-107]()

### Dataset Lazy Construction

Dataset objects can exist in two states:

1. **Unconstructed**: `private$handle` is NULL, but `private$raw_data` contains the source data [R-package/R/lgb.Dataset.R:79-89]()
2. **Constructed**: `private$handle` contains valid C++ Dataset pointer, `private$raw_data` may be freed [R-package/R/lgb.Dataset.R:311-313]()

The `construct()` method transitions from state 1 to state 2:

```r
# From lgb.Dataset.R:126-131
construct = function() {
  if (!.is_null_handle(x = private$handle)) {
    return(invisible(self))
  }
  # ... perform construction via C API
}
```

The `free_raw_data` parameter controls whether raw data is retained after construction [R-package/R/lgb.Dataset.R:41,311-313]().

**Sources:** [R-package/R/lgb.Dataset.R:126-336]()

### Handle Validation

The `.is_null_handle()` utility checks if a handle is NULL or points to a freed C++ object:

```r
# From utils.R:13-20
.is_null_handle <- function(x) {
  if (is.null(x)) {
    return(TRUE)
  }
  return(
    isTRUE(.Call(LGBM_HandleIsNull_R, x))
  )
}
```

This is used throughout the codebase to avoid operations on invalid handles [R-package/R/lgb.Dataset.R:129,344,384,408,448,477]().

**Sources:** [R-package/R/utils.R:13-20]()

### Booster Handle Serialization

The Booster class supports serialization via `saveRDS()` by storing the model as raw bytes:

- `$save_raw()`: Converts handle to raw bytes and stores in `self$raw` [R-package/R/lgb.Booster.R:656-661]()
- `$restore_handle()`: Reconstructs handle from `self$raw` if handle is NULL [R-package/R/lgb.Booster.R:673-681]()
- `$check_null_handle()`: Returns whether handle is currently NULL [R-package/R/lgb.Booster.R:669-671]()

This pattern allows Booster objects to be saved/loaded across R sessions.

**Sources:** [R-package/R/lgb.Booster.R:653-685]()

## Parameter Handling

The R package implements sophisticated parameter handling to support aliases, type conversion, and merging across different sources.

### Parameter String Conversion

The `.params2str()` utility converts R lists to LightGBM's parameter string format:

```r
# Input: list(num_leaves = 31, learning_rate = 0.1)
# Output: "num_leaves=31 learning_rate=0.1"
```

Key features:
- Converts `.` to `_` in parameter names [R-package/R/utils.R:28]()
- Handles multi-valued parameters by comma-joining [R-package/R/utils.R:37-45]()
- Uses scientific=FALSE to avoid exponential notation [R-package/R/utils.R:41]()
- Trims whitespace from formatted values [R-package/R/utils.R:38]()

**Sources:** [R-package/R/utils.R:22-60]()

### Parameter Alias Resolution

The `.check_wrapper_param()` function resolves parameter aliases according to priority:

1. Main parameter name (highest priority)
2. First alias found in params
3. Keyword argument value (lowest priority)

Example: `num_iterations` has aliases `num_tree`, `n_estimators`, `num_round`, `num_boost_round` [R-package/R/utils.R:195-223]()

**Sources:** [R-package/R/utils.R:195-223]()

### Dataset Parameter Extraction

The `Dataset$get_params()` method filters parameters to return only Dataset-specific ones:

```r
# From lgb.Dataset.R:614-623
get_params = function() {
  dataset_params <- unname(unlist(.DATASET_PARAMETERS()))
  ret <- list()
  for (param_key in names(private$params)) {
    if (param_key %in% dataset_params) {
      ret[[param_key]] <- private$params[[param_key]]
    }
  }
  return(ret)
}
```

This prevents non-Dataset parameters (like `verbose`) from being incorrectly applied to Datasets.

**Sources:** [R-package/R/lgb.Dataset.R:609-623]()

## Reference Dataset Pattern

Datasets use a reference system where validation datasets inherit settings from training datasets:

### Reference Dataset Workflow

```mermaid
graph LR
    TrainDataset["Training Dataset<br/>categorical_feature<br/>colnames<br/>predictor<br/>params"]
    CreateValid["$create_valid()<br/>or lgb.Dataset.create.valid()"]
    ValidDataset["Validation Dataset<br/>reference = train_dataset"]
    Inherit["Inherits:<br/>categorical_feature<br/>colnames<br/>predictor<br/>params (merged)"]
    
    TrainDataset --> CreateValid
    CreateValid --> ValidDataset
    ValidDataset --> Inherit
```

When creating a validation dataset:
1. The `reference` parameter points to the training Dataset [R-package/R/lgb.Dataset.R:109]()
2. Categorical features, column names, and predictor are inherited [R-package/R/lgb.Dataset.R:110-112]()
3. Parameters are merged with priority given to validation-specific params [R-package/R/lgb.Dataset.R:103]()
4. The reference handle is passed to the C API [R-package/R/lgb.Dataset.R:193-196]()

**Sources:** [R-package/R/lgb.Dataset.R:95-122](), [R-package/R/lgb.Dataset.R:193-196]()

## Field Management

Dataset "fields" are metadata arrays associated with the data: `label`, `weight`, `group`, `init_score`.

### Field Access Pattern

| Field | Type | Purpose |
|-------|------|---------|
| `label` | numeric | Target values for supervised learning |
| `weight` | numeric | Sample weights for weighted training |
| `group` | integer | Group sizes for learning-to-rank |
| `init_score` | numeric | Initial predictions to boost from |

Fields are accessed via `get_field()` and `set_field()` methods:

```r
# From lgb.Dataset.R:464-512
get_field = function(field_name) {
  # Check if field is cached in private$info
  if (is.null(private$info[[field_name]])) {
    # Fetch from C++ if handle exists
    if (.is_null_handle(x = private$handle)) {
      stop("Cannot perform Dataset$get_field() before constructing Dataset.")
    }
    # Get field size and data via C API
    .Call(LGBM_DatasetGetFieldSize_R, ...)
    .Call(LGBM_DatasetGetField_R, ...)
  }
  return(private$info[[field_name]])
}
```

The `set_field()` method:
- Validates field_name against `.INFO_KEYS()` [R-package/R/lgb.Dataset.R:518-523]()
- Converts group to integer, others to numeric [R-package/R/lgb.Dataset.R:526-530]()
- Caches in `private$info` [R-package/R/lgb.Dataset.R:533]()
- Syncs to C++ if handle exists [R-package/R/lgb.Dataset.R:535-549]()
- Increments `private$version` to track changes [R-package/R/lgb.Dataset.R:547]()

**Sources:** [R-package/R/lgb.Dataset.R:21-23](), [R-package/R/lgb.Dataset.R:464-555]()

## Fast Single-Row Prediction

The package includes an optimization for repeated single-row predictions through pre-configured prediction state.

### Fast Predict Configuration

The `Booster$configure_fast_predict()` method creates a persistent prediction configuration:

```r
# From lgb.Booster.R:601-650
configure_fast_predict = function(csr = FALSE,
                                  start_iteration = NULL,
                                  num_iteration = NULL,
                                  rawscore = FALSE,
                                  predleaf = FALSE,
                                  predcontrib = FALSE,
                                  params = list()) {
  # Select appropriate init function
  if (!csr) {
    fun <- LGBM_BoosterPredictForMatSingleRowFastInit_R
  } else {
    fun <- LGBM_BoosterPredictForCSRSingleRowFastInit_R
  }
  
  # Create persistent config handle
  fast_handle <- .Call(fun, private$handle, ...)
  
  # Store configuration
  private$fast_predict_config <- list(
    handle = fast_handle,
    csr = as.logical(csr),
    ncols = ncols,
    # ... other params
  )
}
```

The `Predictor$predict()` method checks if fast config can be used:

```r
# From lgb.Predictor.R:486-515
check_can_use_fast_predict_config = function(...) {
  if (!NROW(private$fast_predict_config)) {
    return(FALSE)
  }
  # Verify all prediction parameters match config
  return(
    private$params == "" &&
    private$fast_predict_config$rawscore == rawscore &&
    # ... other checks
  )
}
```

If checks pass, uses `LGBM_BoosterPredictForMatSingleRowFast_R` or `LGBM_BoosterPredictForCSRSingleRowFast_R` instead of general prediction functions [R-package/R/lgb.Predictor.R:263-268,324-331,375-382]().

**Sources:** [R-package/R/lgb.Booster.R:601-650](), [R-package/R/lgb.Predictor.R:486-515,252-283,301-348,358-399]()

## Testing Infrastructure

The R package includes comprehensive test coverage using `testthat`.

### Test Organization

| Test File | Focus Area | Key Tests |
|-----------|-----------|-----------|
| `test_dataset.R` | Dataset creation, slicing, field management | Construction from matrices/files, field get/set, reference datasets, categorical features |
| `test_Predictor.R` | Prediction functionality | Multi-row vs single-row, sparse outputs, fast predict config, prediction types |
| `test_utils.R` | Utility functions | Parameter string conversion, alias resolution, interaction constraints |

### Handle Lifecycle Tests

Tests verify that finalizers work correctly and multiple finalization doesn't cause errors:

```r
# From test_dataset.R:358-374
test_that("Dataset's finalizer should not fail on an already-finalized Dataset", {
  dtest <- lgb.Dataset(data = test_data, label = test_label)
  expect_true(.is_null_handle(dtest$.__enclos_env__$private$handle))
  
  dtest$construct()
  expect_false(.is_null_handle(dtest$.__enclos_env__$private$handle))
  
  dtest$.__enclos_env__$private$finalize()
  expect_true(.is_null_handle(dtest$.__enclos_env__$private$handle))
  
  # calling finalize() a second time shouldn't cause any issues
  dtest$.__enclos_env__$private$finalize()
  expect_true(.is_null_handle(dtest$.__enclos_env__$private$handle))
})
```

### Sparse Matrix Support Tests

Tests verify correct handling of CSR (`dgRMatrix`), CSC (`dgCMatrix`), and sparse vector (`dsparseVector`) formats for both Dataset creation and prediction [R-package/tests/testthat/test_Predictor.R:116-145,539-598]().

**Sources:** [R-package/tests/testthat/test_dataset.R](), [R-package/tests/testthat/test_Predictor.R](), [R-package/tests/testthat/test_utils.R]()

---

For implementation details on the R6 class methods and their C API bindings, see [Core R6 Objects](#4.1).

For the complete training and prediction workflows including callbacks and evaluation, see [Training and Prediction Workflow](#4.2).

---

# Page: Core R6 Objects

# Core R6 Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [R-package/R/lgb.Booster.R](R-package/R/lgb.Booster.R)
- [R-package/R/lgb.Dataset.R](R-package/R/lgb.Dataset.R)
- [R-package/R/lgb.Predictor.R](R-package/R/lgb.Predictor.R)
- [R-package/R/utils.R](R-package/R/utils.R)
- [R-package/man/predict.lgb.Booster.Rd](R-package/man/predict.lgb.Booster.Rd)
- [R-package/tests/testthat/test_Predictor.R](R-package/tests/testthat/test_Predictor.R)
- [R-package/tests/testthat/test_dataset.R](R-package/tests/testthat/test_dataset.R)
- [R-package/tests/testthat/test_utils.R](R-package/tests/testthat/test_utils.R)

</details>



This page documents the three core R6 classes in the LightGBM R package: `lgb.Dataset`, `lgb.Booster`, and `lgb.Predictor`. These classes provide object-oriented wrappers around the C API and manage opaque handles to C++ objects. For information about the training workflow that uses these objects, see [Training and Prediction Workflow](#4.2). For details on the C API layer these classes interact with, see [C API and GBDT Implementation](#2.1).

## Class Architecture Overview

The R package defines three primary R6 classes, each managing a handle to a corresponding C++ object:

```mermaid
graph TB
    subgraph "R6 Classes"
        Dataset["Dataset R6 Class<br/>(lgb.Dataset.R:28-759)"]
        Booster["Booster R6 Class<br/>(lgb.Booster.R:3-874)"]
        Predictor["Predictor R6 Class<br/>(lgb.Predictor.R:5-529)"]
    end
    
    subgraph "C API Handles"
        DatasetHandle["lgb.Dataset.handle<br/>LGBM_Dataset*"]
        BoosterHandle["lgb.Booster.handle<br/>LGBM_Booster*"]
    end
    
    subgraph "User Functions"
        lgbDataset["lgb.Dataset()"]
        lgbTrain["lgb.train()"]
        lgbPredict["predict()"]
    end
    
    lgbDataset --> Dataset
    lgbTrain --> Booster
    Dataset --> DatasetHandle
    Booster --> BoosterHandle
    Booster --> Predictor
    Predictor --> BoosterHandle
    
    Dataset -.reference.-> Dataset
    Booster -.train_set.-> Dataset
    Booster -.valid_sets.-> Dataset
    Booster -.init_predictor.-> Predictor
    Dataset -.predictor.-> Predictor
```

**Sources:** [R-package/R/lgb.Dataset.R:28-759](), [R-package/R/lgb.Booster.R:3-874](), [R-package/R/lgb.Predictor.R:5-529]()

## lgb.Dataset Class

The `Dataset` R6 class encapsulates preprocessed training data, managing feature binning, categorical encoding, and metadata. It is defined at [R-package/R/lgb.Dataset.R:28-759]() and instantiated via the `lgb.Dataset()` constructor at [R-package/R/lgb.Dataset.R:805-833]().

### Public Interface

| Method | Purpose |
|--------|---------|
| `initialize()` | Creates Dataset from matrix, sparse matrix, or file path [R-package/R/lgb.Dataset.R:35-93]() |
| `construct()` | Builds the C++ Dataset object and creates the handle [R-package/R/lgb.Dataset.R:126-338]() |
| `create_valid()` | Creates validation dataset with same binning as training data [R-package/R/lgb.Dataset.R:95-123]() |
| `dim()` | Returns `c(num_rows, num_cols)` [R-package/R/lgb.Dataset.R:341-380]() |
| `get_colnames()` / `set_colnames()` | Manages feature names [R-package/R/lgb.Dataset.R:405-462]() |
| `get_field()` / `set_field()` | Accesses label, weight, group, init_score [R-package/R/lgb.Dataset.R:464-555]() |
| `slice()` | Creates subset Dataset [R-package/R/lgb.Dataset.R:557-572]() |
| `update_params()` | Updates Dataset parameters [R-package/R/lgb.Dataset.R:577-607]() |
| `get_params()` | Returns Dataset-specific parameters [R-package/R/lgb.Dataset.R:614-623]() |
| `save_binary()` | Saves to binary format [R-package/R/lgb.Dataset.R:681-691]() |
| `get_feature_num_bin()` | Returns number of bins for a feature [R-package/R/lgb.Dataset.R:383-402]() |
| `set_categorical_feature()` | Specifies categorical features [R-package/R/lgb.Dataset.R:626-646]() |
| `set_reference()` | Sets reference dataset for consistent binning [R-package/R/lgb.Dataset.R:648-678]() |

### Private Fields

| Field | Type | Purpose |
|-------|------|---------|
| `handle` | externalptr | C API handle to LGBM_Dataset* [R-package/R/lgb.Dataset.R:695]() |
| `raw_data` | matrix/dgCMatrix/character | Input data, freed if `free_raw_data=TRUE` [R-package/R/lgb.Dataset.R:696]() |
| `params` | list | Dataset construction parameters [R-package/R/lgb.Dataset.R:697]() |
| `reference` | Dataset | Reference dataset for binning consistency [R-package/R/lgb.Dataset.R:698]() |
| `colnames` | character | Feature names [R-package/R/lgb.Dataset.R:699]() |
| `categorical_feature` | integer/character | Categorical feature indices or names [R-package/R/lgb.Dataset.R:700]() |
| `predictor` | Predictor | For generating init_score [R-package/R/lgb.Dataset.R:701]() |
| `free_raw_data` | logical | Whether to free raw_data after construction [R-package/R/lgb.Dataset.R:702]() |
| `used_indices` | integer | For sliced datasets [R-package/R/lgb.Dataset.R:703]() |
| `info` | list | Metadata: label, weight, group, init_score [R-package/R/lgb.Dataset.R:704]() |
| `version` | integer | Version counter for change tracking [R-package/R/lgb.Dataset.R:705]() |

### Dataset Construction Flow

```mermaid
graph TB
    Start["lgb.Dataset() called"] --> Init["Dataset$initialize()"]
    Init --> StoreRaw["Store raw_data, params,<br/>reference, etc. in private"]
    StoreRaw --> ReturnSelf["Return Dataset object<br/>(handle is NULL)"]
    
    ReturnSelf --> ConstructCall["Dataset$construct() or<br/>lgb.Dataset.construct()"]
    ConstructCall --> CheckHandle{"Handle<br/>NULL?"}
    CheckHandle -->|No| ReturnEarly["Return self"]
    CheckHandle -->|Yes| PrepareParams["Process categorical_feature<br/>indices, create params_str"]
    
    PrepareParams --> GetRefHandle["Get reference handle<br/>if reference exists"]
    GetRefHandle --> CheckIndices{"used_indices<br/>NULL?"}
    
    CheckIndices -->|Yes| CheckDataType{"Data<br/>type?"}
    CheckDataType -->|character| CallFile["LGBM_DatasetCreateFromFile_R"]
    CheckDataType -->|matrix| CallMat["LGBM_DatasetCreateFromMat_R"]
    CheckDataType -->|dgCMatrix| CallCSC["LGBM_DatasetCreateFromCSC_R"]
    
    CheckIndices -->|No| CallSubset["LGBM_DatasetGetSubset_R"]
    
    CallFile --> SetHandle["Set private$handle"]
    CallMat --> SetHandle
    CallCSC --> SetHandle
    CallSubset --> SetHandle
    
    SetHandle --> SetColnames["Set feature names"]
    SetColnames --> SetInfo["Set info fields<br/>(label, weight, etc.)"]
    SetInfo --> FreeRaw{"free_raw_data?"}
    FreeRaw -->|TRUE| NullRaw["Set raw_data = NULL"]
    FreeRaw -->|FALSE| KeepRaw["Keep raw_data"]
    NullRaw --> ReturnConstructed["Return self"]
    KeepRaw --> ReturnConstructed
```

**Sources:** [R-package/R/lgb.Dataset.R:35-338]()

### Valid Field Names

The `.INFO_KEYS()` function at [R-package/R/lgb.Dataset.R:21-23]() defines the valid metadata fields:

- `"label"` - Target variable (numeric)
- `"weight"` - Sample weights (numeric)
- `"init_score"` - Initial predictions for boosting (numeric)
- `"group"` - Group sizes for ranking tasks (integer)

These fields are accessed via `get_field()` and `set_field()` methods at [R-package/R/lgb.Dataset.R:464-555]().

**Sources:** [R-package/R/lgb.Dataset.R:21-23](), [R-package/R/lgb.Dataset.R:464-555]()

### Reference Dataset Pattern

Validation datasets use the `reference` parameter to inherit binning boundaries, categorical encoding, and feature names from the training dataset:

```mermaid
graph LR
    Train["Training Dataset"] --> ValidRef["Validation Dataset<br/>(reference = train)"]
    Train -.copies.-> Binning["Binning boundaries"]
    Train -.copies.-> CatFeatures["Categorical features"]
    Train -.copies.-> Colnames["Column names"]
    Train -.copies.-> Predictor["Predictor for init_score"]
    
    Binning --> ValidRef
    CatFeatures --> ValidRef
    Colnames --> ValidRef
    Predictor --> ValidRef
```

The `create_valid()` method at [R-package/R/lgb.Dataset.R:95-123]() creates a validation dataset with `reference = self`. The `set_reference()` method at [R-package/R/lgb.Dataset.R:648-678]() updates an existing dataset's reference.

**Sources:** [R-package/R/lgb.Dataset.R:95-123](), [R-package/R/lgb.Dataset.R:648-678]()

## lgb.Booster Class

The `Booster` R6 class represents a trained or training LightGBM model. It is defined at [R-package/R/lgb.Booster.R:3-874]() and typically created via `lgb.train()` or loaded from a file.

### Public Fields

| Field | Type | Purpose |
|-------|------|---------|
| `best_iter` | integer | Best iteration from early stopping [R-package/R/lgb.Booster.R:8]() |
| `best_score` | numeric | Best metric score [R-package/R/lgb.Booster.R:9]() |
| `params` | list | Training parameters [R-package/R/lgb.Booster.R:10]() |
| `record_evals` | list | Evaluation history [R-package/R/lgb.Booster.R:11]() |
| `data_processor` | function/NULL | Data preprocessing function [R-package/R/lgb.Booster.R:12]() |
| `raw` | raw/NULL | Serialized model bytes [R-package/R/lgb.Booster.R:653]() |

### Public Methods

| Method | Purpose |
|--------|---------|
| `initialize()` | Creates Booster from train_set, modelfile, or model_str [R-package/R/lgb.Booster.R:15-109]() |
| `set_train_data_name()` | Sets name for training data [R-package/R/lgb.Booster.R:112-118]() |
| `add_valid()` | Adds validation dataset [R-package/R/lgb.Booster.R:121-152]() |
| `reset_parameter()` | Updates parameters [R-package/R/lgb.Booster.R:154-173]() |
| `update()` | Performs one boosting iteration [R-package/R/lgb.Booster.R:176-264]() |
| `rollback_one_iter()` | Removes last tree [R-package/R/lgb.Booster.R:267-283]() |
| `current_iter()` | Returns current iteration [R-package/R/lgb.Booster.R:286-298]() |
| `num_trees_per_iter()` | Trees per iteration (multiclass) [R-package/R/lgb.Booster.R:301-313]() |
| `num_trees()` | Total number of trees [R-package/R/lgb.Booster.R:316-328]() |
| `num_iter()` | Total number of iterations [R-package/R/lgb.Booster.R:331-338]() |
| `upper_bound()` / `lower_bound()` | Prediction bounds [R-package/R/lgb.Booster.R:341-368]() |
| `eval()` | Evaluates dataset on metrics [R-package/R/lgb.Booster.R:371-421]() |
| `eval_train()` / `eval_valid()` | Evaluates train/valid sets [R-package/R/lgb.Booster.R:424-446]() |
| `save_model()` | Saves to file [R-package/R/lgb.Booster.R:449-474]() |
| `save_model_to_string()` | Returns model as string [R-package/R/lgb.Booster.R:476-503]() |
| `dump_model()` | Returns model as JSON [R-package/R/lgb.Booster.R:506-526]() |
| `predict()` | Generates predictions [R-package/R/lgb.Booster.R:529-594]() |
| `to_predictor()` | Creates Predictor object [R-package/R/lgb.Booster.R:597-599]() |
| `configure_fast_predict()` | Configures fast single-row prediction [R-package/R/lgb.Booster.R:601-650]() |
| `save_raw()` / `drop_raw()` | Manages serialized bytes [R-package/R/lgb.Booster.R:656-667]() |
| `check_null_handle()` | Checks if handle is NULL [R-package/R/lgb.Booster.R:669-671]() |
| `restore_handle()` | Restores handle from raw bytes [R-package/R/lgb.Booster.R:673-681]() |

### Private Fields

| Field | Type | Purpose |
|-------|------|---------|
| `handle` | externalptr | C API handle to LGBM_Booster* [R-package/R/lgb.Booster.R:689]() |
| `train_set` | Dataset | Training dataset [R-package/R/lgb.Booster.R:690]() |
| `name_train_set` | character | Name of training set [R-package/R/lgb.Booster.R:691]() |
| `valid_sets` | list | Validation datasets [R-package/R/lgb.Booster.R:692]() |
| `name_valid_sets` | list | Validation set names [R-package/R/lgb.Booster.R:693]() |
| `predict_buffer` | list | Cached predictions by dataset name [R-package/R/lgb.Booster.R:694]() |
| `is_predicted_cur_iter` | logical | Whether current iteration predicted [R-package/R/lgb.Booster.R:695]() |
| `num_class` | integer | Number of classes (multiclass) [R-package/R/lgb.Booster.R:696]() |
| `num_dataset` | integer | Total number of datasets [R-package/R/lgb.Booster.R:697]() |
| `init_predictor` | Predictor | Initial predictor from train_set [R-package/R/lgb.Booster.R:698]() |
| `eval_names` | character | Evaluation metric names [R-package/R/lgb.Booster.R:699]() |
| `higher_better_inner_eval` | logical | Whether higher is better for metrics [R-package/R/lgb.Booster.R:700]() |
| `set_objective_to_none` | logical | Custom objective flag [R-package/R/lgb.Booster.R:701]() |
| `train_set_version` | integer | Training set version tracking [R-package/R/lgb.Booster.R:702]() |
| `fast_predict_config` | list | Fast prediction configuration [R-package/R/lgb.Booster.R:703]() |

### Booster Initialization Modes

```mermaid
graph TB
    Init["Booster$initialize()"]
    
    Init --> CheckTrainSet{"train_set<br/>provided?"}
    CheckTrainSet -->|Yes| CreateFromData["Create from Dataset"]
    CheckTrainSet -->|No| CheckModelfile{"modelfile<br/>provided?"}
    
    CreateFromData --> GetTrainHandle["Get train_set handle"]
    GetTrainHandle --> MergeParams["Merge train_set params"]
    MergeParams --> CallCreate["LGBM_BoosterCreate_R"]
    CallCreate --> CheckPredictor{"init_predictor<br/>exists?"}
    CheckPredictor -->|Yes| MergeBooster["LGBM_BoosterMerge_R"]
    CheckPredictor -->|No| SetHandle1["Set handle"]
    MergeBooster --> SetHandle1
    
    CheckModelfile -->|Yes| LoadFromFile["LGBM_BoosterCreateFromModelfile_R"]
    CheckModelfile -->|No| CheckModelStr{"model_str<br/>provided?"}
    LoadFromFile --> GetParams["Get loaded params"]
    GetParams --> SetHandle2["Set handle"]
    
    CheckModelStr -->|Yes| LoadFromString["LGBM_BoosterLoadModelFromString_R"]
    CheckModelStr -->|No| Error["Throw error"]
    LoadFromString --> SetHandle3["Set handle"]
    
    SetHandle1 --> GetNumClasses["LGBM_BoosterGetNumClasses_R"]
    SetHandle2 --> GetNumClasses
    SetHandle3 --> GetNumClasses
    GetNumClasses --> Return["Return self"]
```

**Sources:** [R-package/R/lgb.Booster.R:15-109]()

### Prediction Buffer Caching

The Booster maintains a prediction cache (`predict_buffer`) indexed by dataset name. The `inner_predict()` private method at [R-package/R/lgb.Booster.R:716-759]() checks `is_predicted_cur_iter` flags to avoid redundant C API calls during evaluation.

**Sources:** [R-package/R/lgb.Booster.R:716-759]()

### Serialization Pattern

Boosters support serialization for persistence (e.g., `saveRDS()`):

1. `save_raw()` stores model bytes in `self$raw` [R-package/R/lgb.Booster.R:656-662]()
2. Handle becomes NULL when R object is serialized
3. `restore_handle()` recreates handle from `self$raw` [R-package/R/lgb.Booster.R:673-681]()
4. All public methods call `restore_handle()` before C API operations

This pattern allows models to survive R session boundaries.

**Sources:** [R-package/R/lgb.Booster.R:656-681]()

## lgb.Predictor Class

The `Predictor` R6 class provides a lightweight, prediction-only interface to a trained model. It is defined at [R-package/R/lgb.Predictor.R:5-529]() and created via `Booster$to_predictor()` or directly from a model file.

### Public Methods

| Method | Purpose |
|--------|---------|
| `initialize()` | Creates from modelfile, Booster handle, or Booster object [R-package/R/lgb.Predictor.R:12-50]() |
| `current_iter()` | Returns current iteration [R-package/R/lgb.Predictor.R:53-63]() |
| `predict()` | Generates predictions [R-package/R/lgb.Predictor.R:66-478]() |

### Private Fields

| Field | Type | Purpose |
|-------|------|---------|
| `handle` | externalptr | C API handle to LGBM_Booster* [R-package/R/lgb.Predictor.R:482]() |
| `need_free_handle` | logical | Whether to free handle on finalize [R-package/R/lgb.Predictor.R:483]() |
| `params` | character | Prediction parameters as string [R-package/R/lgb.Predictor.R:484]() |
| `fast_predict_config` | list | Fast prediction configuration [R-package/R/lgb.Predictor.R:485]() |

### Prediction Input Types

The `predict()` method supports multiple input data types:

| Input Type | R Class | C API Function |
|------------|---------|----------------|
| File path | character | `LGBM_BoosterPredictForFile_R` [R-package/R/lgb.Predictor.R:93-105]() |
| Dense matrix | matrix | `LGBM_BoosterPredictForMat_R` [R-package/R/lgb.Predictor.R:285-299]() |
| Dense single row | matrix (nrow=1) | `LGBM_BoosterPredictForMatSingleRow_R` [R-package/R/lgb.Predictor.R:270-282]() |
| Sparse CSC | dgCMatrix | `LGBM_BoosterPredictForCSC_R` [R-package/R/lgb.Predictor.R:425-442]() |
| Sparse CSR | dgRMatrix | `LGBM_BoosterPredictForCSR_R` [R-package/R/lgb.Predictor.R:402-417]() |
| Sparse vector | dsparseVector | `LGBM_BoosterPredictForCSRSingleRow_R` [R-package/R/lgb.Predictor.R:333-347]() |
| Sparse CSR single row | dgRMatrix (nrow=1) | `LGBM_BoosterPredictForCSRSingleRow_R` [R-package/R/lgb.Predictor.R:384-398]() |

For feature contributions (`predcontrib=TRUE`) with sparse inputs, specialized functions return sparse outputs:
- `LGBM_BoosterPredictSparseOutput_R` [R-package/R/lgb.Predictor.R:132-215]()

**Sources:** [R-package/R/lgb.Predictor.R:66-478]()

### Fast Single-Row Prediction

For high-frequency single-row predictions, Predictors support fast configuration:

```mermaid
graph TB
    Configure["Booster$configure_fast_predict()"]
    Configure --> CreateConfig{"CSR or<br/>dense?"}
    CreateConfig -->|Dense| InitMat["LGBM_BoosterPredictForMatSingleRowFastInit_R"]
    CreateConfig -->|CSR| InitCSR["LGBM_BoosterPredictForCSRSingleRowFastInit_R"]
    
    InitMat --> StoreFastHandle["Store fast_predict_config:<br/>handle, csr, ncols, params, etc."]
    InitCSR --> StoreFastHandle
    StoreFastHandle --> Ready["Fast config ready"]
    
    Ready --> PredictCall["Predictor$predict()"]
    PredictCall --> CheckConfig["check_can_use_fast_predict_config()"]
    CheckConfig --> ValidConfig{"Config valid<br/>and matches<br/>params?"}
    ValidConfig -->|Yes| FastPath["Use fast C API:<br/>*SingleRowFast_R"]
    ValidConfig -->|No| SlowPath["Use regular C API"]
    
    FastPath --> Return["Return predictions"]
    SlowPath --> Return
```

The configuration stores a specialized handle and checks at [R-package/R/lgb.Predictor.R:486-515]() verify that prediction parameters match the configuration before using the fast path.

**Sources:** [R-package/R/lgb.Booster.R:601-650](), [R-package/R/lgb.Predictor.R:486-515]()

## Handle Management Pattern

All three R6 classes share a common pattern for managing C API handles (opaque pointers to C++ objects):

### Type Checking Functions

Helper functions in [R-package/R/utils.R:1-11]() check object types:

```r
.is_Booster <- function(x) {
  return(all(c("R6", "lgb.Booster") %in% class(x)))
}

.is_Dataset <- function(x) {
  return(all(c("R6", "lgb.Dataset") %in% class(x)))
}

.is_Predictor <- function(x) {
  return(all(c("R6", "lgb.Predictor") %in% class(x)))
}
```

### Null Handle Checking

The `.is_null_handle()` function at [R-package/R/utils.R:13-20]() safely checks if a handle is NULL:

```r
.is_null_handle <- function(x) {
  if (is.null(x)) {
    return(TRUE)
  }
  return(isTRUE(.Call(LGBM_HandleIsNull_R, x)))
}
```

This is used throughout the codebase to determine if objects need construction or restoration.

**Sources:** [R-package/R/utils.R:1-20]()

### Finalizer Pattern

Each class implements a private `finalize()` method that R's garbage collector calls automatically:

```mermaid
graph LR
    Object["R6 Object"] --> GC["R garbage collector"]
    GC --> Finalizer["private$finalize()"]
    Finalizer --> FreeCall["LGBM_*Free_R"]
    FreeCall --> HandleNull["handle = NULL"]
```

**Dataset finalizer:** [R-package/R/lgb.Dataset.R:708-715]()  
**Booster finalizer:** [R-package/R/lgb.Booster.R:706-713]()  
**Predictor finalizer:** [R-package/R/lgb.Predictor.R:518-527]()

Finalizers can be called multiple times safely (idempotent) and are tested to ensure they don't error on already-freed handles.

**Sources:** [R-package/R/lgb.Dataset.R:708-715](), [R-package/R/lgb.Booster.R:706-713](), [R-package/R/lgb.Predictor.R:518-527]()

## Lifecycle and Memory Management

### Dataset Lifecycle

```mermaid
graph TB
    Create["lgb.Dataset() called"]
    Create --> Initialized["Dataset object created<br/>handle = NULL<br/>raw_data stored"]
    Initialized --> Construct["construct() called"]
    Construct --> HandleCreated["Handle created via C API<br/>Data binned in C++"]
    
    HandleCreated --> CheckFree{"free_raw_data?"}
    CheckFree -->|TRUE| FreeRaw["raw_data = NULL<br/>(saves memory)"]
    CheckFree -->|FALSE| KeepRaw["raw_data retained<br/>(allows reconstruction)"]
    
    FreeRaw --> InUse["Dataset in use"]
    KeepRaw --> InUse
    
    InUse --> Modify["Modify params/categorical"]
    Modify --> Deconstruct["finalize() called<br/>handle freed"]
    Deconstruct --> Reconstruct["construct() called again"]
    Reconstruct --> CheckRaw{"raw_data<br/>available?"}
    CheckRaw -->|Yes| HandleCreated
    CheckRaw -->|No| Error["Error: cannot reconstruct"]
    
    InUse --> GC["R garbage collection"]
    GC --> Finalize["finalize() called<br/>LGBM_DatasetFree_R"]
    Finalize --> Freed["Handle freed"]
```

The `free_raw_data` parameter controls whether the Dataset can be reconstructed after modification. When `TRUE` (default), memory is saved but the Dataset becomes immutable after construction. See [R-package/R/lgb.Dataset.R:41]().

**Sources:** [R-package/R/lgb.Dataset.R:35-93](), [R-package/R/lgb.Dataset.R:126-338](), [R-package/R/lgb.Dataset.R:708-715]()

### Booster Lifecycle

```mermaid
graph TB
    Create["Booster created"]
    Create --> Training["Training loop:<br/>update() called"]
    Training --> Eval["Evaluation:<br/>eval() caches predictions"]
    Eval --> Training
    
    Training --> Trained["Training complete"]
    Trained --> SaveRaw["save_raw() called<br/>Model bytes stored"]
    SaveRaw --> Serialize["saveRDS() called<br/>Handle becomes NULL"]
    
    Serialize --> Restore["Object restored<br/>restore_handle() called"]
    Restore --> HandleRecreated["Handle recreated from bytes"]
    HandleRecreated --> PredictReady["Predict ready"]
    
    Trained --> ToPredictor["to_predictor() called"]
    ToPredictor --> PredictorCreated["Predictor created<br/>(shares handle)"]
    PredictorCreated --> PredictReady
    
    PredictReady --> GC["R garbage collection"]
    GC --> Finalize["finalize() called<br/>LGBM_BoosterFree_R"]
    Finalize --> Freed["Handle freed"]
```

**Sources:** [R-package/R/lgb.Booster.R:15-109](), [R-package/R/lgb.Booster.R:176-264](), [R-package/R/lgb.Booster.R:656-681]()

### Handle Sharing vs. Ownership

- **Dataset to Dataset (reference):** New Dataset gets its own handle but shares binning logic via `reference` parameter
- **Booster to Predictor:** Predictor shares the Booster's handle (does not free on finalize, `need_free_handle=FALSE`)
- **File to Predictor:** Predictor creates and owns handle (frees on finalize, `need_free_handle=TRUE`)

This distinction is managed in `Predictor$initialize()` at [R-package/R/lgb.Predictor.R:12-50](), where `need_free_handle` is set based on whether the handle was created or received.

**Sources:** [R-package/R/lgb.Predictor.R:12-50](), [R-package/R/lgb.Predictor.R:518-527]()

---

# Page: Training and Prediction Workflow

# Training and Prediction Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [R-package/R/lgb.Booster.R](R-package/R/lgb.Booster.R)
- [R-package/R/lgb.Dataset.R](R-package/R/lgb.Dataset.R)
- [R-package/R/lgb.Predictor.R](R-package/R/lgb.Predictor.R)
- [R-package/R/utils.R](R-package/R/utils.R)
- [R-package/man/predict.lgb.Booster.Rd](R-package/man/predict.lgb.Booster.Rd)
- [R-package/tests/testthat/test_Predictor.R](R-package/tests/testthat/test_Predictor.R)
- [R-package/tests/testthat/test_dataset.R](R-package/tests/testthat/test_dataset.R)
- [R-package/tests/testthat/test_utils.R](R-package/tests/testthat/test_utils.R)

</details>



This page documents the training and prediction workflow in the R package, focusing on the lifecycle of Dataset and Booster objects, field management, and prediction methods. For the core R6 class structures themselves, see [4.1](#4.1). For distributed training with Dask, see [3.4](#3.4).

## Overview

The R package training workflow follows this sequence:

1. **Dataset Construction**: Create and configure `lgb.Dataset` objects with data and metadata fields
2. **Booster Initialization**: Create `lgb.Booster` with training dataset and optional validation sets
3. **Training Loop**: Iterative boosting updates with evaluation
4. **Prediction**: Generate predictions using `Booster` or optimized `Predictor` objects

The workflow uses a reference dataset pattern for validation sets to ensure consistent binning and preprocessing across training and validation data.

```mermaid
graph TB
    RawData["Raw Data<br/>(matrix/sparse/file)"]
    TrainFields["Training Fields<br/>(label, weight, group, init_score)"]
    
    TrainDataset["lgb.Dataset<br/>(training)"]
    ValidDataset["lgb.Dataset<br/>(validation)"]
    
    Construct["construct()<br/>Binning & Preprocessing"]
    
    Booster["lgb.Booster"]
    
    Training["update()<br/>Iterative Boosting"]
    Eval["eval_train()<br/>eval_valid()"]
    
    Predictor["lgb.Predictor"]
    
    Predict["predict()<br/>Inference"]
    
    RawData --> TrainDataset
    TrainFields --> TrainDataset
    TrainDataset --> Construct
    
    RawData --> ValidDataset
    TrainFields --> ValidDataset
    ValidDataset --> Construct
    
    TrainDataset -.reference.-> ValidDataset
    
    Construct --> Booster
    
    Booster --> Training
    Training --> Eval
    Training --> Booster
    
    Booster --> Predictor
    Booster --> Predict
    Predictor --> Predict
```

**Sources**: [R-package/R/lgb.Dataset.R:1-950](), [R-package/R/lgb.Booster.R:1-874]()

## Dataset Construction and Field Management

### Dataset Creation Process

Dataset creation follows a two-phase initialization pattern: object creation and handle construction.

```mermaid
graph TB
    subgraph "Phase 1: R Object Creation"
        New["Dataset$new()"]
        StoreData["Store raw_data, params"]
        StoreFields["Store info fields<br/>(label, weight, group, init_score)"]
    end
    
    subgraph "Phase 2: C++ Handle Construction"
        ConstructCall["construct()"]
        CheckRef["Check reference dataset"]
        BinData["C++ Binning<br/>LGBM_DatasetCreateFrom*"]
        SetFields["Set fields on C++ side<br/>LGBM_DatasetSetField_R"]
        FreeRaw["Free raw_data<br/>(if free_raw_data=TRUE)"]
    end
    
    New --> StoreData
    StoreData --> StoreFields
    
    StoreFields --> ConstructCall
    ConstructCall --> CheckRef
    CheckRef --> BinData
    BinData --> SetFields
    SetFields --> FreeRaw
```

**Dataset Construction from Different Sources**

The Dataset class supports multiple data source types, each with a different C API call:

| Data Type | C API Function | File Location |
|-----------|---------------|---------------|
| Dense matrix | `LGBM_DatasetCreateFromMat_R` | [lgb.Dataset.R:223-230]() |
| Sparse CSC matrix | `LGBM_DatasetCreateFromCSC_R` | [lgb.Dataset.R:237-247]() |
| File (CSV/LibSVM) | `LGBM_DatasetCreateFromFile_R` | [lgb.Dataset.R:213-218]() |
| Subset of dataset | `LGBM_DatasetGetSubset_R` | [lgb.Dataset.R:267-273]() |

**Sources**: [R-package/R/lgb.Dataset.R:28-338]()

### Field Management

The Dataset class manages four metadata fields through `get_field()` and `set_field()` methods:

```mermaid
graph LR
    subgraph "Info Fields (.INFO_KEYS)"
        Label["label<br/>Target values"]
        Weight["weight<br/>Sample weights"]
        Group["group<br/>Ranking groups"]
        InitScore["init_score<br/>Base predictions"]
    end
    
    subgraph "Storage"
        PrivateInfo["private$info<br/>(R-side cache)"]
        CppHandle["Dataset Handle<br/>(C++ side)"]
    end
    
    Label --> PrivateInfo
    Weight --> PrivateInfo
    Group --> PrivateInfo
    InitScore --> PrivateInfo
    
    PrivateInfo --> CppHandle
```

Fields are stored in `private$info` and synchronized to the C++ side when the dataset is constructed or when `set_field()` is called on a constructed dataset.

**Field Validation and Type Conversion**

[lgb.Dataset.R:515-555]() shows the field setter implementation:

- **label**: Converted to numeric, required for training
- **weight**: Converted to numeric, optional for weighted samples
- **group**: Converted to integer, required for ranking tasks ([lgb.Dataset.R:241-252]())
- **init_score**: Converted to numeric, optional for warm-starting

**Sources**: [R-package/R/lgb.Dataset.R:464-555](), [R-package/R/lgb.Dataset.R:21-23]()

### Reference Dataset Pattern

Validation datasets use the reference dataset pattern to ensure consistent preprocessing:

```mermaid
graph TB
    TrainDS["Training Dataset"]
    ValidDS["Validation Dataset"]
    
    TrainBins["Binning Config"]
    TrainCat["Categorical Features"]
    TrainCols["Column Names"]
    TrainPred["Predictor (optional)"]
    
    ValidDS --> |"set_reference()"| TrainDS
    
    TrainDS --> TrainBins
    TrainDS --> TrainCat
    TrainDS --> TrainCols
    TrainDS --> TrainPred
    
    TrainBins -.copy.-> ValidDS
    TrainCat -.copy.-> ValidDS
    TrainCols -.copy.-> ValidDS
    TrainPred -.copy.-> ValidDS
```

The `create_valid()` method ([lgb.Dataset.R:95-123]()) automatically sets the training dataset as reference. The `set_reference()` method ([lgb.Dataset.R:648-677]()) copies categorical features, column names, and predictor from the reference dataset.

**Sources**: [R-package/R/lgb.Dataset.R:95-123](), [R-package/R/lgb.Dataset.R:648-677](), [R-package/R/lgb.Dataset.R:835-922]()

## Booster Training Workflow

### Booster Initialization

The Booster class supports three initialization modes:

```mermaid
graph TB
    subgraph "Initialization Modes"
        FromTrain["From Training Dataset"]
        FromFile["From Model File"]
        FromString["From Model String"]
    end
    
    FromTrain --> CreateHandle["LGBM_BoosterCreate_R"]
    FromFile --> LoadFile["LGBM_BoosterCreateFromModelfile_R"]
    FromString --> LoadString["LGBM_BoosterLoadModelFromString_R"]
    
    CreateHandle --> MergePredictor["Merge init_predictor<br/>(if exists)"]
    
    MergePredictor --> BoosterHandle["lgb.Booster.handle"]
    LoadFile --> BoosterHandle
    LoadString --> BoosterHandle
```

When initializing from a training dataset ([lgb.Booster.R:22-52]()), the Booster:

1. Extracts the dataset handle via `train_set$.__enclos_env__$private$get_handle()`
2. Merges parameters from dataset via `train_set$get_params()`
3. Creates C++ booster handle with `LGBM_BoosterCreate_R`
4. Merges any initial predictor from dataset with `LGBM_BoosterMerge_R`

**Sources**: [R-package/R/lgb.Booster.R:14-109]()

### Adding Validation Sets

Validation datasets are added after booster creation:

```mermaid
graph LR
    Booster["lgb.Booster"]
    ValidDS["Validation Dataset"]
    
    AddValid["add_valid(data, name)"]
    
    Booster --> AddValid
    ValidDS --> AddValid
    
    AddValid --> ValidatePredictor["Check init_predictor match"]
    ValidatePredictor --> CallAPI["LGBM_BoosterAddValidData_R"]
    CallAPI --> UpdateState["Update private$valid_sets<br/>private$name_valid_sets<br/>private$num_dataset"]
```

The `add_valid()` method ([lgb.Booster.R:121-151]()) validates that the validation dataset has the same predictor as the training set, then adds it to the C++ booster.

**Sources**: [R-package/R/lgb.Booster.R:121-151]()

### Training Loop and Updates

The core training iteration is performed by the `update()` method:

```mermaid
graph TB
    Update["update(train_set, fobj)"]
    
    CheckTrainSet{{"train_set<br/>provided?"}}
    CheckVersion{{"Dataset version<br/>changed?"}}
    ResetData["LGBM_BoosterResetTrainingData_R"]
    
    CheckObj{{"Custom<br/>objective?"}}
    
    BuiltInUpdate["LGBM_BoosterUpdateOneIter_R"]
    
    CustomPred["inner_predict(1L)<br/>Get predictions"]
    CustomGrad["fobj(preds, train_set)<br/>Calculate gradients"]
    CustomUpdate["LGBM_BoosterUpdateOneIterCustom_R<br/>(grad, hess)"]
    
    ResetPredFlags["Reset is_predicted_cur_iter"]
    
    Update --> CheckTrainSet
    CheckTrainSet -->|Yes| CheckVersion
    CheckTrainSet -->|No| CheckObj
    CheckVersion -->|Yes| ResetData
    CheckVersion -->|No| CheckObj
    ResetData --> CheckObj
    
    CheckObj -->|Built-in| BuiltInUpdate
    CheckObj -->|Custom| CustomPred
    
    CustomPred --> CustomGrad
    CustomGrad --> CustomUpdate
    
    BuiltInUpdate --> ResetPredFlags
    CustomUpdate --> ResetPredFlags
```

**Built-in Objectives**: Direct C++ update via `LGBM_BoosterUpdateOneIter_R` ([lgb.Booster.R:211-214]())

**Custom Objectives**: The workflow ([lgb.Booster.R:217-254]()):
1. Gets predictions from current model state
2. Calls custom objective function to compute gradients and hessians
3. Updates model with custom gradients via `LGBM_BoosterUpdateOneIterCustom_R`

**Sources**: [R-package/R/lgb.Booster.R:176-263]()

### Evaluation During Training

The Booster provides three evaluation methods:

```mermaid
graph TB
    subgraph "Evaluation Methods"
        EvalTrain["eval_train()<br/>Training data"]
        EvalValid["eval_valid()<br/>All validation sets"]
        Eval["eval(data, name, feval)<br/>Arbitrary dataset"]
    end
    
    InnerEval["inner_eval(data_name, data_idx, feval)"]
    
    EvalTrain --> InnerEval
    EvalValid --> InnerEval
    Eval --> InnerEval
    
    subgraph "Inner Evaluation Logic"
        GetEvalInfo["get_eval_info()<br/>Get metric names"]
        CallCAPI["LGBM_BoosterGetEval_R<br/>Built-in metrics"]
        CustomEval["feval(predictions, data)<br/>Custom metrics"]
    end
    
    InnerEval --> GetEvalInfo
    InnerEval --> CallCAPI
    InnerEval --> CustomEval
```

The `inner_eval()` method ([lgb.Booster.R:802-871]()):

1. Retrieves built-in metric values from C++ via `LGBM_BoosterGetEval_R`
2. Parses metric names (e.g., "ndcg@1" → "ndcg") and determines `higher_better`
3. If custom evaluation function provided, calls it with predictions and dataset
4. Returns list of evaluation results with `data_name`, `name`, `value`, `higher_better`

**Sources**: [R-package/R/lgb.Booster.R:424-445](), [R-package/R/lgb.Booster.R:802-871]()

## Prediction Workflow

### Prediction Methods and Types

The R package provides multiple prediction interfaces with different optimization characteristics:

```mermaid
graph TB
    subgraph "Prediction Interfaces"
        BoosterPredict["Booster$predict()"]
        S3Predict["predict.lgb.Booster()"]
        PredictorPredict["Predictor$predict()"]
    end
    
    subgraph "Prediction Types"
        Response["type='response'<br/>Transformed predictions"]
        Raw["type='raw'<br/>Raw scores"]
        Leaf["type='leaf'<br/>Leaf indices"]
        Contrib["type='contrib'<br/>SHAP values"]
        Class["type='class'<br/>Predicted class"]
    end
    
    subgraph "Optimization Paths"
        FastSingleRow["Fast Single Row<br/>LGBM_Booster*SingleRowFast_R"]
        StandardSingleRow["Standard Single Row<br/>LGBM_Booster*SingleRow_R"]
        MultiRow["Multi-Row<br/>LGBM_BoosterPredictFor*_R"]
    end
    
    BoosterPredict --> PredictorPredict
    S3Predict --> BoosterPredict
    
    Response --> PredictorPredict
    Raw --> PredictorPredict
    Leaf --> PredictorPredict
    Contrib --> PredictorPredict
    Class --> PredictorPredict
    
    PredictorPredict --> FastSingleRow
    PredictorPredict --> StandardSingleRow
    PredictorPredict --> MultiRow
```

**Prediction Type Mapping**

| Type | Parameter | Output Format | Use Case |
|------|-----------|---------------|----------|
| `response` | `rawscore=FALSE` | Transformed scores (e.g., probabilities) | Standard inference |
| `raw` | `rawscore=TRUE` | Untransformed scores (e.g., log-odds) | Custom post-processing |
| `leaf` | `predleaf=TRUE` | Integer matrix (nrow × ntrees) | Tree structure analysis |
| `contrib` | `predcontrib=TRUE` | Matrix (nrow × nfeatures+1) | SHAP explanations |
| `class` | N/A | Integer/factor classes | Classification decisions |

**Sources**: [R-package/R/lgb.Booster.R:529-594](), [R-package/R/lgb.Booster.R:876-921]()

### Predictor Class for Optimized Inference

The `Predictor` class ([lgb.Predictor.R:1-529]()) provides optimized prediction without modifying the original Booster:

```mermaid
graph TB
    subgraph "Predictor Initialization"
        FromFile["Predictor$new(modelfile)"]
        FromHandle["Predictor$new(booster_handle)"]
        FromBooster["Booster$to_predictor()"]
    end
    
    subgraph "Prediction Dispatch by Data Type"
        CheckDataType{{"Data Type?"}}
        
        FilePredict["File Path<br/>LGBM_BoosterPredictForFile_R"]
        MatrixPredict["Matrix<br/>LGBM_BoosterPredictForMat_R"]
        CSCPredict["dgCMatrix<br/>LGBM_BoosterPredictForCSC_R"]
        CSRPredict["dgRMatrix/dsparseVector<br/>LGBM_BoosterPredictForCSR_R"]
        
        CheckDataType --> FilePredict
        CheckDataType --> MatrixPredict
        CheckDataType --> CSCPredict
        CheckDataType --> CSRPredict
    end
    
    FromFile --> PredictorHandle["Predictor Handle"]
    FromHandle --> PredictorHandle
    FromBooster --> PredictorHandle
    
    PredictorHandle --> CheckDataType
```

**Predictor Initialization Modes**:

- From file: Creates new handle with `LGBM_BoosterCreateFromModelfile_R`, sets `need_free_handle=TRUE` ([lgb.Predictor.R:16-23]())
- From handle: Reuses existing handle, sets `need_free_handle=FALSE` ([lgb.Predictor.R:25-29]())
- From Booster: Calls `Booster$to_predictor()` which creates Predictor from handle ([lgb.Booster.R:597-599]())

**Sources**: [R-package/R/lgb.Predictor.R:11-50](), [R-package/R/lgb.Predictor.R:66-478]()

### Fast Single-Row Prediction

For high-throughput single-row prediction scenarios, LightGBM provides optimized fast predict configuration:

```mermaid
graph TB
    subgraph "Fast Predict Setup"
        Configure["Booster$configure_fast_predict(csr, ...)"]
        
        ChooseAPI{{"CSR or<br/>Dense?"}}
        
        DenseInit["LGBM_BoosterPredictForMatSingleRowFastInit_R"]
        CSRInit["LGBM_BoosterPredictForCSRSingleRowFastInit_R"]
        
        StoreFastConfig["Store fast_predict_config:<br/>handle, csr, ncols, params"]
    end
    
    subgraph "Fast Predict Usage"
        SingleRowPred["predict(single_row_data)"]
        
        CheckCanUseFast["check_can_use_fast_predict_config()"]
        
        UseFast{{"Config<br/>matches?"}}
        
        FastDense["LGBM_BoosterPredictForMatSingleRowFast_R"]
        FastCSR["LGBM_BoosterPredictForCSRSingleRowFast_R"]
        
        SlowPath["Standard prediction path"]
    end
    
    Configure --> ChooseAPI
    ChooseAPI -->|Dense| DenseInit
    ChooseAPI -->|CSR| CSRInit
    
    DenseInit --> StoreFastConfig
    CSRInit --> StoreFastConfig
    
    SingleRowPred --> CheckCanUseFast
    CheckCanUseFast --> UseFast
    
    UseFast -->|Yes, Dense| FastDense
    UseFast -->|Yes, CSR| FastCSR
    UseFast -->|No| SlowPath
```

**Fast Predict Configuration** ([lgb.Booster.R:601-650]()):

The `configure_fast_predict()` method:
1. Determines data format (CSR vs dense)
2. Calls appropriate initialization C API
3. Stores configuration in `private$fast_predict_config` with:
   - `handle`: Fast predict handle
   - `csr`: Boolean for format
   - `ncols`, `start_iteration`, `num_iteration`: Prediction parameters
   - `rawscore`, `predleaf`, `predcontrib`: Prediction type flags

**Configuration Checking** ([lgb.Predictor.R:486-515]()):

The `check_can_use_fast_predict_config()` validates:
- Config exists and handle is not null
- Data format matches (CSR vs dense)
- No additional params passed
- Prediction type flags match configured values
- Iteration parameters match or are both null

**Sources**: [R-package/R/lgb.Booster.R:601-650](), [R-package/R/lgb.Predictor.R:244-283](), [R-package/R/lgb.Predictor.R:486-515]()

### Sparse Feature Contribution Predictions

For `type='contrib'` predictions on sparse inputs, the R package returns sparse outputs to preserve memory efficiency:

```mermaid
graph TB
    subgraph "Sparse Contrib Input Types"
        SparseVector["dsparseVector<br/>(single observation)"]
        CSRMatrix["dgRMatrix<br/>(CSR multi-row)"]
        CSCMatrix["dgCMatrix<br/>(CSC multi-row)"]
    end
    
    subgraph "Sparse Contrib API"
        SparseAPI["LGBM_BoosterPredictSparseOutput_R"]
        
        OutputFormat{{"Input<br/>Format?"}}
        
        VectorOut["dsparseVector<br/>length = ncols_out"]
        CSROut["dgRMatrix<br/>nrow × ncols_out"]
        CSCOut["dgCMatrix<br/>nrow × ncols_out"]
    end
    
    SparseVector --> SparseAPI
    CSRMatrix --> SparseAPI
    CSCMatrix --> SparseAPI
    
    SparseAPI --> OutputFormat
    
    OutputFormat -->|Vector| VectorOut
    OutputFormat -->|CSR| CSROut
    OutputFormat -->|CSC| CSCOut
```

**Sparse Contribution Implementation**:

The sparse contribution path ([lgb.Predictor.R:112-215]()):

1. Checks input is sparse type: `dsparseVector`, `dgRMatrix`, or `dgCMatrix`
2. Computes output dimensions: `ncols_out = (nfeatures + 1) × num_classes`
3. Calls `LGBM_BoosterPredictSparseOutput_R` with indices and values
4. Constructs sparse output of same type as input

For `dsparseVector` ([lgb.Predictor.R:125-149]()):
- Input: Sparse vector with `@i` (indices), `@x` (values), `@length`
- Output: `dsparseVector` with result indices/values

For `dgRMatrix` (CSR) ([lgb.Predictor.R:151-176]()):
- Input: CSR matrix with `@p` (row pointers), `@j` (column indices), `@x` (values)
- Output: `dgRMatrix` with result structure

For `dgCMatrix` (CSC) ([lgb.Predictor.R:177-201]()):
- Input: CSC matrix with `@p` (column pointers), `@i` (row indices), `@x` (values)  
- Output: `dgCMatrix` with result structure

**Sources**: [R-package/R/lgb.Predictor.R:112-215]()

## Parameter Management During Workflow

### Parameter Flow and Precedence

Parameters flow through the training workflow with specific precedence rules:

```mermaid
graph TB
    subgraph "Parameter Sources"
        DatasetParams["Dataset params"]
        BoosterParams["Booster params"]
        WrapperKwargs["Wrapper kwargs<br/>(e.g., nrounds)"]
    end
    
    subgraph "Parameter Resolution"
        CheckWrapper[".check_wrapper_param()"]
        ModifyList["utils::modifyList()"]
        Params2Str[".params2str()"]
    end
    
    subgraph "Final Parameters"
        ParamString["Parameter String<br/>(passed to C API)"]
    end
    
    WrapperKwargs --> CheckWrapper
    BoosterParams --> CheckWrapper
    
    CheckWrapper --> ModifyList
    DatasetParams --> ModifyList
    
    ModifyList --> Params2Str
    Params2Str --> ParamString
```

**Parameter Precedence** ([utils.R:195-223]()):

The `.check_wrapper_param()` function resolves conflicts:

1. Main parameter name (e.g., `num_iterations`)
2. Highest-priority alias in params (e.g., `num_tree`)
3. Keyword argument value (e.g., `nrounds`)

When a Booster is created from a training dataset, dataset-specific parameters are merged into booster parameters via `train_set$get_params()` ([lgb.Booster.R:28]()).

**Sources**: [R-package/R/utils.R:195-223](), [R-package/R/lgb.Dataset.R:614-623]()

### Parameter String Serialization

The `.params2str()` utility ([utils.R:22-60]()) converts R lists to parameter strings:

```mermaid
graph LR
    ParamsList["list(<br/>objective='binary',<br/>num_leaves=31,<br/>metric=c('auc','error')<br/>)"]
    
    ProcessNames["Replace '.' with '_'"]
    JoinValues["Collapse multi-value<br/>params with ','"]
    JoinPairs["Join key=value pairs"]
    
    ParamString["'objective=binary<br/>num_leaves=31<br/>metric=auc,error'"]
    
    ParamsList --> ProcessNames
    ProcessNames --> JoinValues
    JoinValues --> JoinPairs
    JoinPairs --> ParamString
```

**Multi-value Parameters**: Parameters with multiple values (e.g., metrics) are collapsed with commas ([utils.R:37-45]())

**Numeric Formatting**: Uses `format(scientific=FALSE)` to prevent scientific notation, then `trimws()` to remove padding ([utils.R:38-43]())

**Sources**: [R-package/R/utils.R:22-60]()

## Model Serialization and Persistence

### Saving and Loading Models

The Booster class provides multiple serialization methods:

```mermaid
graph TB
    subgraph "Save Methods"
        SaveFile["save_model(filename)"]
        SaveString["save_model_to_string(as_char)"]
        DumpModel["dump_model()"]
        SaveRaw["save_raw()"]
    end
    
    subgraph "C API Calls"
        APIFile["LGBM_BoosterSaveModel_R"]
        APIString["LGBM_BoosterSaveModelToString_R"]
        APIDump["LGBM_BoosterDumpModel_R"]
    end
    
    subgraph "Load Methods"
        LoadFile["Booster$new(modelfile)"]
        LoadString["Booster$new(model_str)"]
        RestoreHandle["restore_handle()"]
    end
    
    SaveFile --> APIFile
    SaveString --> APIString
    DumpModel --> APIDump
    
    SaveRaw --> SaveString
    
    LoadFile --> CreateFromFile["LGBM_BoosterCreateFromModelfile_R"]
    LoadString --> LoadFromString["LGBM_BoosterLoadModelFromString_R"]
    RestoreHandle --> LoadFromString
```

**Save Methods** ([lgb.Booster.R:449-525]()):

- `save_model(filename, num_iteration, feature_importance_type, start_iteration)`: Saves model to text file
- `save_model_to_string(num_iteration, feature_importance_type, as_char, start_iteration)`: Returns model as string/raw bytes
- `dump_model(num_iteration, feature_importance_type, start_iteration)`: Returns JSON model structure

**Load Methods** ([lgb.Booster.R:57-93]()):

- From file: `Booster$new(modelfile="path/to/model.txt")`
- From string: `Booster$new(model_str=raw_bytes_or_string)`

**Handle Restoration**: The `restore_handle()` method ([lgb.Booster.R:673-681]()) checks if handle is null and recreates it from `self$raw` if necessary, supporting serialization via R's `saveRDS()`.

**Sources**: [R-package/R/lgb.Booster.R:449-525](), [R-package/R/lgb.Booster.R:57-93](), [R-package/R/lgb.Booster.R:652-681]()

### Dataset Serialization

Datasets can be saved in LightGBM's binary format:

```mermaid
graph LR
    Dataset["lgb.Dataset"]
    
    Construct["construct()<br/>(if not already)"]
    
    SaveBinary["save_binary(fname)"]
    
    CAPI["LGBM_DatasetSaveBinary_R"]
    
    BinaryFile["Binary .bin file"]
    
    LoadBinary["lgb.Dataset(data='path.bin')"]
    
    Dataset --> Construct
    Construct --> SaveBinary
    SaveBinary --> CAPI
    CAPI --> BinaryFile
    
    BinaryFile --> LoadBinary
```

**Binary Serialization** ([lgb.Dataset.R:680-691]()):

The `save_binary()` method:
1. Ensures dataset is constructed
2. Calls `LGBM_DatasetSaveBinary_R` with handle and file path
3. Saves binned data, not raw data

**Loading Binary Dataset** ([lgb.Dataset.R:211-218]()):

When `data` parameter is a file path, the constructor:
1. Detects file path as character string
2. Calls `LGBM_DatasetCreateFromFile_R` which handles binary `.bin` and text formats

**Sources**: [R-package/R/lgb.Dataset.R:680-691](), [R-package/R/lgb.Dataset.R:211-218]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [R-package/DESCRIPTION](R-package/DESCRIPTION)
- [R-package/README.md](R-package/README.md)
- [R-package/src/install.libs.R](R-package/src/install.libs.R)
- [build-cran-package.sh](build-cran-package.sh)
- [build-python.sh](build-python.sh)
- [build_r.R](build_r.R)
- [docs/Installation-Guide.rst](docs/Installation-Guide.rst)
- [python-package/README.rst](python-package/README.rst)

</details>



## Purpose and Scope

This document describes LightGBM's multi-layered build system, which orchestrates cross-platform compilation of the C++ core library and language-specific package creation. The build system uses CMake as the primary build orchestrator for the C++ core, with language-specific wrapper scripts for Python and R packages.

For information about the continuous integration and testing infrastructure that uses this build system, see [CI/CD Pipeline](#6).

For details on CMake configuration options and compiler selection, see [CMake Configuration](#5.1).

For Python package-specific build workflows, see [Python Package Build Process](#5.2).

For R package-specific build workflows, see [R Package Build Process](#5.3).

## Architecture Overview

LightGBM's build system consists of three layers:

1. **C++ Core Build**: CMake-based compilation of `lib_lightgbm` shared library
2. **Language Package Builders**: Shell scripts that prepare source distributions and invoke CMake
3. **Platform Toolchains**: Compiler-specific configurations (Visual Studio, GCC, Clang, MinGW)

```mermaid
graph TB
    subgraph "Build Entry Points"
        BuildPy["build-python.sh<br/>Python Package Builder"]
        BuildR["build_r.R<br/>R Package Builder"]
        BuildCRAN["build-cran-package.sh<br/>CRAN Package Builder"]
        DirectCMake["Direct CMake<br/>CLI/Library Build"]
    end
    
    subgraph "Build Configuration"
        CMakeLists["CMakeLists.txt<br/>Main Build Configuration<br/>Lines 1-866"]
        PyProject["pyproject.toml<br/>Python Metadata<br/>scikit-build-core"]
        RDesc["R-package/DESCRIPTION<br/>R Package Metadata"]
        InstallLibs["R-package/src/install.libs.R<br/>R CMake Integration"]
    end
    
    subgraph "Platform Detection"
        Windows["Windows Detection<br/>VS Build Tools / MinGW / MSYS2"]
        Linux["Linux Detection<br/>gcc / Clang"]
        macOS["macOS Detection<br/>Apple Clang / gcc / Homebrew"]
    end
    
    subgraph "CMake Build Options"
        UseGPU["USE_GPU<br/>OpenCL-based"]
        UseCUDA["USE_CUDA<br/>NVIDIA GPUs"]
        UseROCm["USE_ROCM<br/>AMD GPUs"]
        UseMPI["USE_MPI<br/>Distributed Training"]
        UseOpenMP["USE_OPENMP<br/>Threading (default ON)"]
        UseDebug["USE_DEBUG<br/>Debug Mode"]
        UseSanitizer["USE_SANITIZER<br/>Memory Safety"]
    end
    
    subgraph "Compilation Output"
        LibLightGBM["lib_lightgbm.{so,dll,dylib}<br/>Shared Library"]
        LightGBMCLI["lightgbm{.exe}<br/>CLI Executable"]
        PythonWheel["lightgbm-*.whl<br/>Python Wheel"]
        RTarball["lightgbm_*.tar.gz<br/>R Source Package"]
    end
    
    subgraph "External Dependencies"
        Eigen["Eigen<br/>Linear Algebra<br/>external_libs/eigen"]
        FMT["fmt<br/>String Formatting<br/>external_libs/fmt"]
        FastDouble["fast_double_parser<br/>Number Parsing<br/>external_libs/fast_double_parser"]
        Boost["Boost.Compute<br/>GPU Support (optional)<br/>external_libs/compute"]
    end
    
    BuildPy --> PyProject
    BuildR --> InstallLibs
    BuildCRAN --> RDesc
    DirectCMake --> CMakeLists
    
    PyProject --> CMakeLists
    InstallLibs --> CMakeLists
    RDesc --> InstallLibs
    
    CMakeLists --> Windows
    CMakeLists --> Linux
    CMakeLists --> macOS
    
    CMakeLists --> UseGPU
    CMakeLists --> UseCUDA
    CMakeLists --> UseROCm
    CMakeLists --> UseMPI
    CMakeLists --> UseOpenMP
    CMakeLists --> UseDebug
    CMakeLists --> UseSanitizer
    
    CMakeLists --> Eigen
    CMakeLists --> FMT
    CMakeLists --> FastDouble
    UseGPU --> Boost
    
    Windows --> LibLightGBM
    Linux --> LibLightGBM
    macOS --> LibLightGBM
    
    CMakeLists --> LightGBMCLI
    BuildPy --> PythonWheel
    BuildR --> RTarball
    BuildCRAN --> RTarball
```

**Build System Component Hierarchy**

Sources: [CMakeLists.txt:1-866](), [build-python.sh:1-401](), [build_r.R:1-426](), [build-cran-package.sh:1-215]()

## Core Build Configuration

### CMakeLists.txt Structure

The main [CMakeLists.txt:1-866]() file orchestrates all compilation tasks with the following sections:

| Section | Lines | Purpose |
|---------|-------|---------|
| Build Options | 1-25 | CMake option declarations (`USE_GPU`, `USE_CUDA`, `USE_MPI`, etc.) |
| Compiler Requirements | 67-83 | Minimum compiler versions (GCC 4.8.2+, Clang 3.8+, MSVC 1900+) |
| External Libraries | 113-124 | Integration of Eigen, fmt, fast_double_parser |
| Platform Configuration | 126-211 | R, MPI, OpenMP, GPU, CUDA, ROCm setup |
| Sanitizer Support | 44-51 | Address/Leak/Undefined/Thread sanitizers |
| Source Files | 404-481 | C++ and CUDA source file lists |
| Target Definition | 494-533 | `lightgbm_objs`, `_lightgbm`, `lightgbm` CLI targets |
| Installation Rules | 716-865 | Header and library installation paths |

**Key CMake Options**

```mermaid
graph LR
    subgraph "Parallelization Options"
        UseOpenMP["USE_OPENMP (default ON)<br/>Multi-threading support"]
        UseMPI["USE_MPI (default OFF)<br/>Distributed training"]
    end
    
    subgraph "Hardware Acceleration"
        UseGPU["USE_GPU (default OFF)<br/>OpenCL GPU support"]
        UseCUDA["USE_CUDA (default OFF)<br/>NVIDIA CUDA support"]
        UseROCm["USE_ROCM (default OFF)<br/>AMD ROCm support"]
    end
    
    subgraph "Development Options"
        UseDebug["USE_DEBUG (default OFF)<br/>Debug build mode"]
        UseSanitizer["USE_SANITIZER (default OFF)<br/>Memory sanitizers"]
        UseTimeTag["USE_TIMETAG (default OFF)<br/>Performance profiling"]
    end
    
    subgraph "Package Options"
        BuildForR["__BUILD_FOR_R<br/>R package build"]
        BuildForPython["__BUILD_FOR_PYTHON<br/>Python package build"]
        BuildCLI["BUILD_CLI (default ON)<br/>Command-line interface"]
        BuildStatic["BUILD_STATIC_LIB (default OFF)<br/>Static library"]
    end
    
    subgraph "Advanced Options"
        UseSWIG["USE_SWIG (default OFF)<br/>Java API generation"]
        IntegrateOpenCL["__INTEGRATE_OPENCL<br/>Bundled OpenCL ICD"]
        UseHomebrewFallback["USE_HOMEBREW_FALLBACK (macOS)<br/>Brew dependency search"]
    end
```

**CMake Build Options and Dependencies**

Sources: [CMakeLists.txt:1-25](), [CMakeLists.txt:44-51](), [CMakeLists.txt:59-65]()

### Compiler Detection and Configuration

The build system adapts to different compilers and platforms:

**Compiler Version Enforcement** [CMakeLists.txt:67-83]():
- GCC: minimum 4.8.2
- Clang: minimum 3.8
- AppleClang: minimum 8.1.0
- MSVC: minimum version 1900 (Visual Studio 2015)

**Compiler-Specific Flags** [CMakeLists.txt:325-391]():
- **Unix/MinGW**: `-pthread -Wextra -Wall -Wno-ignored-attributes -O3`
- **MSVC**: `/W4 /MP /utf-8 /O2 /Ob2 /Oi /Ot /Oy`
- **Debug Mode**: `-g -O0` (GCC/Clang) or `/Od` (MSVC)

**Platform-Specific Compilation** [CMakeLists.txt:325-391]():

| Platform | Default Compiler | Flags |
|----------|-----------------|-------|
| Windows | Visual Studio | `/W4 /MP /utf-8`, multi-processor compilation |
| Linux | GCC | `-pthread -fPIC -funroll-loops` |
| macOS | Apple Clang | OpenMP via Homebrew libomp |

Sources: [CMakeLists.txt:67-83](), [CMakeLists.txt:325-391]()

## External Dependencies Integration

LightGBM bundles several header-only libraries to minimize external dependencies:

### Eigen (Linear Algebra)

**Location**: [external_libs/eigen/]()

**Integration** [CMakeLists.txt:113-118]():
```cmake
set(EIGEN_DIR "${PROJECT_SOURCE_DIR}/external_libs/eigen")
include_directories(${EIGEN_DIR})
add_definitions(-DEIGEN_MPL2_ONLY)
add_definitions(-DEIGEN_DONT_PARALLELIZE)
```

The R and Python packages include only specific Eigen modules to reduce package size [build_r.R:232-269](), [build-python.sh:250-269]():
- Cholesky, Core, Dense, Eigenvalues, Geometry, Householder, Jacobi, LU, QR, SVD

### fmt (String Formatting)

**Location**: [external_libs/fmt/]()

**Integration** [CMakeLists.txt:123-124]():
```cmake
set(FMT_INCLUDE_DIR "${PROJECT_SOURCE_DIR}/external_libs/fmt/include")
include_directories(${FMT_INCLUDE_DIR})
```

### fast_double_parser (Number Parsing)

**Location**: [external_libs/fast_double_parser/]()

**Integration** [CMakeLists.txt:120-121]():
```cmake
set(FAST_DOUBLE_PARSER_INCLUDE_DIR "${PROJECT_SOURCE_DIR}/external_libs/fast_double_parser/include")
include_directories(${FAST_DOUBLE_PARSER_INCLUDE_DIR})
```

### Boost.Compute (GPU Support)

**Location**: [external_libs/compute/]()

**Usage**: Required only for GPU builds (`USE_GPU=ON`)

**Integration** [CMakeLists.txt:186-202]():
- Boost.Filesystem and Boost.System libraries required
- OpenCL headers and libraries located via `find_package(OpenCL)`

Sources: [CMakeLists.txt:113-124](), [CMakeLists.txt:186-202](), [build_r.R:232-269](), [build-python.sh:250-269]()

## Python Package Build System

### Build Script Architecture

The [build-python.sh:1-401]() script orchestrates Python package creation through these stages:

1. **Source Preparation**: Create isolated build directory `lightgbm-python/`
2. **Build Type Selection**: sdist, wheel, or install
3. **CMake Configuration**: Pass build options to scikit-build-core
4. **Compilation**: Build `lib_lightgbm` shared library
5. **Package Assembly**: Bundle library with Python code

```mermaid
graph TB
    Start["build-python.sh invoked<br/>with command and options"]
    
    subgraph "Argument Parsing"
        ParseCmd["Parse command:<br/>install, sdist, bdist_wheel"]
        ParseFlags["Parse flags:<br/>--gpu, --cuda, --mpi, etc."]
        ParsePaths["Parse library paths:<br/>--boost-root, --opencl-library"]
    end
    
    subgraph "Source Isolation"
        CreateDir["create_isolated_source_dir()<br/>Create lightgbm-python/"]
        CopyCore["Copy C++ source:<br/>cmake/, src/, include/"]
        CopyPy["Copy Python package:<br/>python-package/"]
        CopyDeps["Copy external_libs:<br/>Eigen, fmt, fast_double_parser"]
    end
    
    subgraph "Build Configuration"
        Precompile{"--precompile<br/>flag set?"}
        ConfigPrecomp["Replace pyproject.toml<br/>Use hatchling backend<br/>Copy pre-built lib"]
        ConfigCMake["Build with scikit-build-core<br/>Pass CMake options:<br/>-DUSE_GPU, -DUSE_CUDA, etc."]
    end
    
    subgraph "Package Build"
        BuildSdist["python -m build --sdist<br/>Create source distribution"]
        BuildWheel["python -m build --wheel<br/>Compile and create wheel"]
        Install["pip install<br/>Install built package"]
    end
    
    Output["dist/lightgbm-*.{whl,tar.gz}<br/>Built package artifact"]
    
    Start --> ParseCmd
    ParseCmd --> ParseFlags
    ParseFlags --> ParsePaths
    ParsePaths --> CreateDir
    
    CreateDir --> CopyCore
    CopyCore --> CopyPy
    CopyPy --> CopyDeps
    
    CopyDeps --> Precompile
    Precompile -->|Yes| ConfigPrecomp
    Precompile -->|No| ConfigCMake
    
    ConfigPrecomp --> BuildWheel
    ConfigCMake --> BuildSdist
    ConfigCMake --> BuildWheel
    
    BuildSdist --> Output
    BuildWheel --> Install
    BuildWheel --> Output
    Install --> Output
```

**Python Package Build Flow**

Sources: [build-python.sh:1-401]()

### Build Options Mapping

The shell script translates command-line arguments to CMake definitions [build-python.sh:95-175]():

| Shell Argument | CMake Definition | Purpose |
|----------------|------------------|---------|
| `--gpu` | `-DUSE_GPU=ON` | Enable OpenCL GPU support |
| `--cuda` | `-DUSE_CUDA=ON` | Enable NVIDIA CUDA support |
| `--rocm` | `-DUSE_ROCM=ON` | Enable AMD ROCm support |
| `--mpi` | `-DUSE_MPI=ON` | Enable MPI distributed training |
| `--nomp` | `-DUSE_OPENMP=OFF` | Disable OpenMP threading |
| `--mingw` | `-G"MinGW Makefiles"` | Use MinGW compiler on Windows |
| `--bit32` | `-AWin32` | Build 32-bit version (Windows only) |
| `--boost-root=PATH` | `-DBOOST_ROOT=PATH` | Boost installation prefix |
| `--opencl-library=PATH` | `-DOpenCL_LIBRARY=PATH` | OpenCL library location |

### pyproject.toml Configuration

The Python package uses [scikit-build-core](https://scikit-build-core.readthedocs.io/) as the build backend, configured in `python-package/pyproject.toml`:

**Build System Declaration**:
```toml
[build-system]
requires = ["scikit-build-core>=0.10.7"]
build-backend = "scikit_build_core.build"
```

**CMake Integration**:
- Build options passed via `--config-setting=cmake.define.OPTION=VALUE`
- Example: `pip install . --config-settings=cmake.define.USE_GPU=ON`

### Precompiled Library Mode

When `--precompile` flag is used [build-python.sh:299-352]():

1. **Backend Switch**: Replace scikit-build-core with hatchling
2. **Library Detection**: Search for `lib_lightgbm.{so,dll,dylib}` in standard locations
3. **Copy Operation**: Place library in `lightgbm/lib/` directory
4. **Fast Build**: Skip C++ compilation entirely

This mode is useful for:
- Custom C++ builds with specific compiler flags
- Distributing pre-compiled binaries
- Reducing installation time in CI/CD pipelines

Sources: [build-python.sh:78-186](), [build-python.sh:299-352]()

## R Package Build System

### Build Script Architecture

LightGBM provides two R package build scripts:

1. **[build_r.R:1-426]()**: CMake-based build (default, supports GPU/MPI)
2. **[build-cran-package.sh:1-215]()**: CRAN-compliant build (Autoconf-based)

```mermaid
graph TB
    subgraph "build_r.R - CMake Build"
        BuildR["build_r.R<br/>Parse arguments"]
        CreateTempR["Create lightgbm_r/<br/>Temporary R package directory"]
        CopySource["Copy R-package/<br/>Copy src/, include/"]
        CopyEigen["Copy Eigen modules<br/>Remove pragmas for CRAN"]
        ModifyInstallLibs["Modify install.libs.R<br/>Set use_gpu, use_mingw flags"]
        BuildTarball["R CMD build<br/>Create lightgbm_*.tar.gz"]
        InstallPkg["R CMD INSTALL<br/>Compile and install"]
    end
    
    subgraph "install.libs.R - Compilation"
        InstallLibsR["install.libs.R executed<br/>During R CMD INSTALL"]
        SetupBuild["Setup build/<br/>Copy CMakeLists.txt"]
        DetectPlatform{"Platform?"}
        GenMakefiles["Generate build files:<br/>Visual Studio / MinGW / make"]
        RunCMake["cmake .. with options"]
        Compile["Build lib_lightgbm<br/>make or MSBuild"]
        CopyLib["Copy library to<br/>libs{R_ARCH}/lightgbm.{so,dll}"]
    end
    
    subgraph "build-cran-package.sh - CRAN Build"
        BuildCRAN["build-cran-package.sh<br/>Create CRAN tarball"]
        CreateCRANTemp["Create lightgbm_r/<br/>CRAN-specific structure"]
        RemoveCMake["Remove install.libs.R<br/>Add configure, Makevars.in"]
        RemovePragmas["Strip all #pragma directives<br/>CRAN compliance"]
        RemoveProcessx["Remove processx from DESCRIPTION<br/>Not in CRAN tarball"]
        BuildVignettes["Build vignettes<br/>(optional)"]
        CreateCRANTarball["R CMD build --keep-empty-dirs<br/>CRAN-ready lightgbm_*.tar.gz"]
    end
    
    BuildR --> CreateTempR
    CreateTempR --> CopySource
    CopySource --> CopyEigen
    CopyEigen --> ModifyInstallLibs
    ModifyInstallLibs --> BuildTarball
    BuildTarball --> InstallPkg
    
    InstallPkg --> InstallLibsR
    InstallLibsR --> SetupBuild
    SetupBuild --> DetectPlatform
    DetectPlatform -->|Windows| GenMakefiles
    DetectPlatform -->|Linux/Mac| GenMakefiles
    GenMakefiles --> RunCMake
    RunCMake --> Compile
    Compile --> CopyLib
    
    BuildCRAN --> CreateCRANTemp
    CreateCRANTemp --> RemoveCMake
    RemoveCMake --> RemovePragmas
    RemovePragmas --> RemoveProcessx
    RemoveProcessx --> BuildVignettes
    BuildVignettes --> CreateCRANTarball
```

**R Package Build System Architecture**

Sources: [build_r.R:1-426](), [build-cran-package.sh:1-215](), [R-package/src/install.libs.R:1-243]()

### CMake-Based Build (build_r.R)

The [build_r.R:1-426]() script creates a temporary R package structure and delegates to CMake:

**Command-Line Arguments** [build_r.R:42-76]():

| Argument | Effect |
|----------|--------|
| `--skip-install` | Build tarball but don't install |
| `--no-build-vignettes` | Skip vignette creation |
| `--use-gpu` | Enable GPU support |
| `--use-mingw` | Force MinGW on Windows |
| `--use-msys2` | Force MSYS2 on Windows |
| `--boost-root=PATH` | Specify Boost location |
| `--opencl-library=PATH` | Specify OpenCL library |
| `-j[N]` | Parallel compilation with N threads |

**Source Preparation** [build_r.R:184-335]():

1. Copy `R-package/` → `lightgbm_r/`
2. Copy `include/`, `src/` → `lightgbm_r/src/`
3. Copy Eigen modules selectively (only 10 modules to reduce size)
4. Copy `external_libs/` (fmt, fast_double_parser)
5. Copy `cmake/modules/FindLibR.cmake`
6. Remove `#pragma` directives from Eigen headers for CRAN compliance

**install.libs.R Customization** [build_r.R:89-130]():

The script modifies `install.libs.R` to inject build flags:
```r
use_gpu <- FALSE  # Replaced with actual value
use_mingw <- FALSE
use_msys2 <- FALSE
```

### CRAN-Compliant Build (build-cran-package.sh)

The [build-cran-package.sh:1-215]() script creates packages suitable for CRAN submission:

**CRAN Requirements**:
- No CMake dependency (uses Autoconf `configure` script)
- No custom pragmas in source code
- Minimal package size (selective file inclusion)
- Reproducible builds

**File Transformations** [build-cran-package.sh:69-156]():

1. **Remove CMake files**: `install.libs.R`, `inst/bin/`
2. **Keep Autoconf files**: `configure`, `configure.ac`, `Makevars.in`
3. **Strip pragmas**: Remove all `#pragma` directives from C++ code
4. **Version substitution**: Replace `~~VERSION~~` in DESCRIPTION
5. **Minimize dependencies**: Remove `processx` from Suggests

**Vignette Handling** [build-cran-package.sh:159-206]():
- Build vignettes if `--no-build-vignettes` not specified
- Remove compiled object files after vignette creation
- Re-tar package to exclude build artifacts

### Platform-Specific R Package Builds

**Windows Toolchain Detection** [R-package/src/install.libs.R:62-91]():

The `install.libs.R` script attempts build strategies in order:

1. **Visual Studio** (default): Try VS 2022, 2019, 2017 generators
2. **MSYS2** (fallback): Use if Visual Studio unavailable
3. **MinGW** (optional): Force with `--use-mingw` flag

**Compiler Selection Logic** [R-package/src/install.libs.R:176-203]():

```r
if (WINDOWS) {
  if (!use_visual_studio) {
    # Use MinGW or MSYS2 with Makefiles
    cmake_args <- c(cmake_args, "-G", shQuote(windows_makefile_generator))
    build_cmd <- windows_build_tool  # mingw32-make.exe or make.exe
  } else {
    # Try Visual Studio generators
    visual_studio_succeeded <- .generate_vs_makefiles(cmake_args)
    if (!visual_studio_succeeded) {
      # Fall back to MSYS2
      cmake_args <- c(cmake_args, "-G", shQuote("MSYS Makefiles"))
    }
  }
}
```

**macOS OpenMP Integration** [CMakeLists.txt:162-184]():
- Search Homebrew prefix for OpenMP: `brew --prefix libomp`
- Add RPATH entries to find `libomp.dylib` at runtime
- Priority order: R's libomp, Homebrew's libomp, MacPorts libomp

Sources: [build_r.R:1-426](), [build-cran-package.sh:1-215](), [R-package/src/install.libs.R:62-91](), [R-package/src/install.libs.R:176-203](), [CMakeLists.txt:162-184]()

## Platform-Specific Build Strategies

### Windows Build Toolchains

LightGBM supports three Windows toolchains with different trade-offs:

| Toolchain | Build Tool | Generator | Performance | Notes |
|-----------|-----------|-----------|-------------|-------|
| **Visual Studio** | MSBuild | "Visual Studio 17 2022" | Best multi-core | Recommended for production |
| **MinGW-w64** | mingw32-make | "MinGW Makefiles" | Good single-core | Portable, slower on many cores |
| **MSYS2** | make | "MSYS Makefiles" | Good single-core | Rtools 4.0+ default |

**Visual Studio Detection** [R-package/src/install.libs.R:62-91]():

The build system tries Visual Studio versions in descending order:
1. Visual Studio 17 2022 (MSVC v143)
2. Visual Studio 16 2019 (MSVC v142)
3. Visual Studio 15 2017 (MSVC v141)

**MinGW/MSYS2 Configuration** [CMakeLists.txt:353-356]():
```cmake
if(WIN32 AND MINGW)
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -static-libstdc++")
endif()
```

**Platform Toolset Selection**: Users can override in Visual Studio GUI via:
- Project → Properties → Configuration Properties → General → Platform Toolset

Sources: [R-package/src/install.libs.R:62-91](), [CMakeLists.txt:353-356](), [docs/Installation-Guide.rst:117-161]()

### Linux Build Configuration

**Default Compiler**: GCC with standard flags

**Compilation Flags** [CMakeLists.txt:325-351]():
```cmake
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -pthread -Wextra -Wall -Wno-ignored-attributes")
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -O3 -funroll-loops -fPIC")
```

**OpenMP Detection** [CMakeLists.txt:162-184]():
```cmake
if(USE_OPENMP)
    find_package(OpenMP REQUIRED)
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${OpenMP_CXX_FLAGS}")
endif()
```

**MPI Support** [CMakeLists.txt:144-149]():
```cmake
if(USE_MPI)
    find_package(MPI REQUIRED)
    include_directories(${MPI_CXX_INCLUDE_PATH})
    target_link_libraries(lightgbm_objs PUBLIC ${MPI_CXX_LIBRARIES})
endif()
```

Sources: [CMakeLists.txt:144-149](), [CMakeLists.txt:162-184](), [CMakeLists.txt:325-351]()

### macOS Build Configuration

**Compiler Options**:
1. **Apple Clang** (default): Requires separate OpenMP installation
2. **GCC via Homebrew**: Includes OpenMP support

**OpenMP Setup** [CMakeLists.txt:162-184]():

For Apple Clang, the build system searches Homebrew for OpenMP:
```cmake
if(APPLE AND NOT OpenMP_FOUND AND USE_HOMEBREW_FALLBACK)
    execute_process(COMMAND brew --prefix libomp
                    OUTPUT_VARIABLE HOMEBREW_LIBOMP_PREFIX)
    set(OpenMP_C_FLAGS "-Xpreprocessor -fopenmp -I${HOMEBREW_LIBOMP_PREFIX}/include")
    set(OpenMP_omp_LIBRARY ${HOMEBREW_LIBOMP_PREFIX}/lib/libomp.dylib)
endif()
```

**RPATH Configuration** [CMakeLists.txt:732-842]():

The build system sets RPATH to locate OpenMP at runtime:
```cmake
set_target_properties(_lightgbm PROPERTIES
    BUILD_WITH_INSTALL_RPATH TRUE
    INSTALL_RPATH "${__omp_install_rpaths}"
)
```

RPATH search order (for R package):
1. `${LIBR_LIBS_DIR}` (R's vendored libraries)
2. `${OpenMP_LIBRARY_DIR}` (build-time location)
3. `/opt/homebrew/opt/libomp/lib` (Homebrew ARM64)
4. `/opt/local/lib/libomp` (MacPorts)

**install_name_tool** [CMakeLists.txt:777-788]():

Modify OpenMP dependency reference to use `@rpath`:
```cmake
install_name_tool -change 
    ${OpenMP_LIBRARY_LOCATION}
    "@rpath/${OpenMP_LIBRARY_NAME}"
    "${__LIB_LIGHTGBM_FILENAME}"
```

Sources: [CMakeLists.txt:162-184](), [CMakeLists.txt:732-842](), [CMakeLists.txt:777-788]()

## Build Variants and Options

### GPU Acceleration Builds

LightGBM supports three GPU acceleration technologies:

| Technology | CMake Flag | Platform Support | Use Case |
|------------|-----------|------------------|----------|
| **OpenCL** | `USE_GPU=ON` | Windows, Linux | General GPU (AMD, NVIDIA, Intel) |
| **CUDA** | `USE_CUDA=ON` | Linux | NVIDIA GPUs (compute capability 6.0+) |
| **ROCm** | `USE_ROCM=ON` | Linux | AMD GPUs |

**OpenCL Build** [CMakeLists.txt:186-202]():

Dependencies:
- OpenCL headers and library (`find_package(OpenCL)`)
- Boost.Compute, Boost.Filesystem, Boost.System

**CUDA Build** [CMakeLists.txt:218-262]():

Requirements:
- CUDA Toolkit 11.0+
- NCCL library for multi-GPU support
- Supported architectures: 60, 61, 62, 70, 75, 80, 86, 87, 89, 90, 100, 120

CMake configuration:
```cmake
set(CMAKE_CUDA_STANDARD 17)
set(CMAKE_CUDA_FLAGS "${CMAKE_CUDA_FLAGS} -Xcompiler=${OpenMP_CXX_FLAGS}")
set_target_properties(lightgbm_objs PROPERTIES
    CUDA_SEPARABLE_COMPILATION ON
    CUDA_ARCHITECTURES "${CUDA_ARCHS}"
)
```

**ROCm Build** [CMakeLists.txt:264-293]():

Uses HIP language for AMD GPU support:
```cmake
enable_language(HIP)
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -D__HIP_PLATFORM_AMD__")
set(CMAKE_HIP_FLAGS "${CMAKE_HIP_FLAGS} ${OpenMP_CXX_FLAGS} -fPIC")
```

Sources: [CMakeLists.txt:186-202](), [CMakeLists.txt:218-262](), [CMakeLists.txt:264-293]()

### MPI Distributed Training Build

**Configuration** [CMakeLists.txt:144-149]():
```cmake
if(USE_MPI)
    find_package(MPI REQUIRED)
    add_definitions(-DUSE_MPI)
    include_directories(${MPI_CXX_INCLUDE_PATH})
    target_link_libraries(lightgbm_objs PUBLIC ${MPI_CXX_LIBRARIES})
else()
    add_definitions(-DUSE_SOCKET)
endif()
```

**Platform-Specific MPI**:
- **Windows**: MS-MPI (requires `msmpisdk.msi` and `msmpisetup.exe`)
- **Linux/macOS**: Open MPI or MPICH

**Network Layer** [src/network/]():
- MPI build uses `linkers_mpi.cpp` for communication
- Socket build (default) uses `linkers_socket.cpp`

Sources: [CMakeLists.txt:144-149](), [docs/Installation-Guide.rst:441-581]()

### Debug and Sanitizer Builds

**Debug Mode** [CMakeLists.txt:140-142]():
```cmake
if(USE_DEBUG)
    add_definitions(-DDEBUG)
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -g -O0")  # GCC/Clang
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} /Od")     # MSVC
endif()
```

**Sanitizers** [CMakeLists.txt:44-51]():

Supported sanitizer types:
- `address`: AddressSanitizer (ASan) - detects memory errors
- `leak`: LeakSanitizer (LSan) - detects memory leaks
- `undefined`: UndefinedBehaviorSanitizer (UBSan) - detects undefined behavior
- `thread`: ThreadSanitizer (TSan) - detects data races (incompatible with others)

Configuration:
```cmake
-DUSE_SANITIZER=ON -DENABLED_SANITIZERS="address;leak;undefined"
```

**ASAN/UBSAN Testing**: CI uses Docker images from [wch/r-debug](https://github.com/wch/r-debug) to replicate CRAN's sanitizer checks [R-package/README.md:404-449]().

Sources: [CMakeLists.txt:44-51](), [CMakeLists.txt:140-142](), [docs/Installation-Guide.rst:76-89]()

## Build Target Definitions

### C++ Library Targets

The build system defines several CMake targets:

```mermaid
graph LR
    subgraph "Source Objects"
        LGBM_SOURCES["LGBM_SOURCES<br/>C++ core files<br/>Lines 404-440"]
        LGBM_CUDA_SOURCES["LGBM_CUDA_SOURCES<br/>CUDA/ROCm files<br/>Lines 441-477"]
    end
    
    subgraph "Object Libraries"
        lightgbm_objs["lightgbm_objs<br/>Compiled object files<br/>OBJECT library"]
        lightgbm_capi_objs["lightgbm_capi_objs<br/>C API wrapper<br/>src/c_api.cpp"]
    end
    
    subgraph "Link Libraries"
        LibLightGBM["_lightgbm<br/>Shared library<br/>lib_lightgbm.{so,dll,dylib}"]
        StaticLib["_lightgbm (static)<br/>BUILD_STATIC_LIB=ON"]
        CLI["lightgbm<br/>Command-line executable<br/>BUILD_CLI=ON"]
    end
    
    subgraph "Language Wrappers"
        SwigLib["_lightgbm_swig<br/>Java JNI wrapper<br/>USE_SWIG=ON"]
    end
    
    LGBM_SOURCES --> lightgbm_objs
    LGBM_CUDA_SOURCES -->|USE_CUDA or USE_ROCM| lightgbm_objs
    lightgbm_objs --> LibLightGBM
    lightgbm_capi_objs --> LibLightGBM
    lightgbm_objs --> CLI
    LibLightGBM --> SwigLib
    lightgbm_objs --> StaticLib
```

**Target Dependency Graph**

Sources: [CMakeLists.txt:404-533]()

### Target Compilation Details

**lightgbm_objs** [CMakeLists.txt:494]():
- Object library containing all C++ core logic
- Compiled once and linked into both CLI and shared library
- Includes CUDA sources when `USE_CUDA=ON` or `USE_ROCM=ON`

**lightgbm_capi_objs** [CMakeLists.txt:508]():
- C API wrapper (src/c_api.cpp)
- R-specific API (src/lightgbm_R.cpp) when `__BUILD_FOR_R=ON`

**_lightgbm shared library** [CMakeLists.txt:510-533]():
```cmake
if(BUILD_STATIC_LIB)
    add_library(_lightgbm STATIC)
else()
    add_library(_lightgbm SHARED)
endif()
target_link_libraries(_lightgbm PUBLIC lightgbm_capi_objs lightgbm_objs)
```

**Output naming**:
- Default: `lib_lightgbm.{so,dll,dylib}`
- R package: `lightgbm.{so,dll,dylib}` (no "lib" prefix)
- MSVC non-R: `lib_lightgbm.dll`

**lightgbm CLI** [CMakeLists.txt:496-499]():
```cmake
if(BUILD_CLI)
    add_executable(lightgbm src/main.cpp src/application/application.cpp)
    target_link_libraries(lightgbm PRIVATE lightgbm_objs)
endif()
```

Sources: [CMakeLists.txt:494-533]()

## Installation and Artifact Management

### Installation Rules

**Library Installation** [CMakeLists.txt:844-849]():
```cmake
install(TARGETS _lightgbm
    RUNTIME DESTINATION ${CMAKE_INSTALL_PREFIX}/bin
    LIBRARY DESTINATION ${CMAKE_INSTALL_PREFIX}/lib
    ARCHIVE DESTINATION ${CMAKE_INSTALL_PREFIX}/lib
)
```

**Header Installation** [CMakeLists.txt:851-865]():

When `INSTALL_HEADERS=ON` (default for CLI builds):
- Copy `include/LightGBM/` → `${CMAKE_INSTALL_PREFIX}/include/LightGBM/`
- Copy `fast_double_parser.h` → `${CMAKE_INSTALL_PREFIX}/include/LightGBM/utils/`
- Copy `fmt/*.h` → `${CMAKE_INSTALL_PREFIX}/include/LightGBM/utils/fmt/`

**CLI Installation** [CMakeLists.txt:716-720]():
```cmake
if(BUILD_CLI)
    install(TARGETS lightgbm
        RUNTIME DESTINATION ${CMAKE_INSTALL_PREFIX}/bin
    )
endif()
```

**Python Package Installation** [CMakeLists.txt:722-724]():
```cmake
if(__BUILD_FOR_PYTHON)
    set(CMAKE_INSTALL_PREFIX "lightgbm")
endif()
```

### Build Artifacts by Package Type

| Package Type | Artifacts | Location | Installation |
|--------------|----------|----------|--------------|
| **Direct CMake** | `lightgbm` (CLI)<br/>`lib_lightgbm.so` | `./` | `make install` → system paths |
| **Python Wheel** | `lightgbm-*.whl` | `dist/` | `pip install dist/*.whl` |
| **Python Source** | `lightgbm-*.tar.gz` | `dist/` | `pip install dist/*.tar.gz` |
| **R Binary** | `lightgbm_*.tar.gz` | `./` | `R CMD INSTALL lightgbm_*.tar.gz` |
| **CRAN Package** | `lightgbm_*.tar.gz` | `./` | Submit to CRAN |

Sources: [CMakeLists.txt:716-865]()

## Build Performance Optimization

### Parallel Compilation

**CMake Multi-threaded Build** [docs/Installation-Guide.rst:183-184]():
```sh
cmake --build build -j4  # Compile 4 files simultaneously
```

**R Package Parallel Compilation** [build_r.R:27-28]():
- Accepts `-j[N]` argument: `Rscript build_r.R -j4`
- Passed to `make` via `make_args_from_build_script`

**Python Package Parallel Compilation**:
- Handled automatically by scikit-build-core
- Respects system `CMAKE_BUILD_PARALLEL_LEVEL` environment variable

### Compiler Optimization Flags

**Release Mode** (default) [CMakeLists.txt:339-341](), [CMakeLists.txt:382]():
- GCC/Clang: `-O3 -funroll-loops`
- MSVC: `/O2 /Ob2 /Oi /Ot /Oy`

**Debug Mode** [CMakeLists.txt:337-338](), [CMakeLists.txt:380]():
- GCC/Clang: `-g -O0`
- MSVC: `/Od`

### Build Time Profiling

**Time Tag Feature** [CMakeLists.txt:136-138]():
```cmake
if(USE_TIMETAG)
    add_definitions(-DTIMETAG)
endif()
```

Enables internal performance measurements for:
- Histogram construction time
- Split finding time
- Tree update time
- Data I/O time

**Usage**:
- Python: `sh ./build-python.sh install --time-costs`
- R: Configure not supported directly (use CMake)
- CMake: `cmake -DUSE_TIMETAG=ON`

Sources: [CMakeLists.txt:136-138](), [CMakeLists.txt:337-341](), [CMakeLists.txt:380-382]()

## Troubleshooting Common Build Issues

### Windows Build Problems

**Issue**: `sh.exe was found in your PATH`

**Solution** [docs/Installation-Guide.rst:157](), [CMakeLists.txt:353-356]():
- Add `-DCMAKE_SH=CMAKE_SH-NOTFOUND` to CMake flags
- Or run CMake command again (often resolves issue)

**Issue**: Platform Toolset errors in Visual Studio

**Solution** [docs/Installation-Guide.rst:118-120]():
- Go to Project → Properties → Configuration Properties → General
- Select correct Platform Toolset for your Visual Studio version

**Issue**: Windows SDK Version errors

**Solution** [docs/Installation-Guide.rst:120]():
- Go to Project → Properties → Configuration Properties → General
- Select Windows SDK installed on your machine

### macOS Build Problems

**Issue**: OpenMP not found with Apple Clang

**Solution** [docs/Installation-Guide.rst:242-246]():
```sh
brew install cmake libomp
```

**Issue**: Multiple OpenMP libraries loaded (segfault)

**Explanation** [CMakeLists.txt:807-830]():
- R's libomp.dylib conflicts with Homebrew's
- Build system sets RPATH to prioritize R's library for R package builds
- Use `install_name_tool` to modify library dependency references

### Linux Build Problems

**Issue**: Missing OpenMP library

**Solution**:
- Install `libomp-dev` (Debian/Ubuntu) or `libomp-devel` (RHEL/Fedora)

**Issue**: GPU build fails to find OpenCL

**Solution** [docs/Installation-Guide.rst:661-663]():
```sh
cmake -B build -S . -DUSE_GPU=ON \
    -DOpenCL_LIBRARY=/usr/local/cuda/lib64/libOpenCL.so \
    -DOpenCL_INCLUDE_DIR=/usr/local/cuda/include/
```

Sources: [docs/Installation-Guide.rst:157](), [docs/Installation-Guide.rst:242-246](), [docs/Installation-Guide.rst:661-663](), [CMakeLists.txt:807-830]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [R-package/README.md](R-package/README.md)
- [R-package/src/install.libs.R](R-package/src/install.libs.R)
- [docs/Installation-Guide.rst](docs/Installation-Guide.rst)
- [python-package/README.rst](python-package/README.rst)

</details>



This document describes LightGBM's CMake build system, which orchestrates the compilation of the C++ core library (`lib_lightgbm`), the command-line interface (`lightgbm` executable), and language-specific bindings. CMake handles cross-platform compilation, external dependency integration, compiler selection, and build variant configuration (GPU, CUDA, MPI, etc.).

For information about language-specific build processes that invoke CMake, see [Python Package Build Process](#5.2) and [R Package Build Process](#5.3). For CI/CD automation that uses these CMake configurations, see [CI Script System](#6.1).

## CMake Build Options

The top-level `CMakeLists.txt` defines numerous build options that control which features are enabled. These options are set via `-D` flags when invoking CMake.

### Core Build Options

| Option | Default | Purpose |
|--------|---------|---------|
| `USE_OPENMP` | `ON` | Enable OpenMP for multi-threading |
| `USE_MPI` | `OFF` | Enable MPI-based distributed learning |
| `USE_GPU` | `OFF` | Enable GPU training (OpenCL-based) |
| `USE_CUDA` | `OFF` | Enable CUDA-accelerated training (NVIDIA GPUs) |
| `USE_ROCM` | `OFF` | Enable ROCm-accelerated training (AMD GPUs) |
| `USE_SWIG` | `OFF` | Generate Java API via SWIG |
| `BUILD_CLI` | `ON` | Build the `lightgbm` command-line executable |
| `BUILD_STATIC_LIB` | `OFF` | Build static library instead of shared |
| `BUILD_CPP_TEST` | `OFF` | Build C++ unit tests with Google Test |
| `INSTALL_HEADERS` | `ON` | Install headers to system directories |

**Key Dependencies:**
- CUDA and ROCm builds force `USE_OPENMP=ON` [CMakeLists.txt:154-155](), [CMakeLists.txt:159]()
- Language packages disable `BUILD_CLI` and `INSTALL_HEADERS` [CMakeLists.txt:59-64]()

Sources: [CMakeLists.txt:1-24]()

### Developer and Debug Options

| Option | Default | Purpose |
|--------|---------|---------|
| `USE_DEBUG` | `OFF` | Disable optimizations, enable debug checks |
| `USE_TIMETAG` | `OFF` | Output time costs for internal routines |
| `USE_SANITIZER` | `OFF` | Enable compiler sanitizers (ASAN, LSAN, UBSAN, TSAN) |
| `ENABLED_SANITIZERS` | `"address;leak;undefined"` | List of sanitizers to enable |

Sources: [CMakeLists.txt:8-17](), [CMakeLists.txt:44-51]()

### Language Package Options

| Option | Default | Purpose |
|--------|---------|---------|
| `__BUILD_FOR_PYTHON` | `OFF` | Configure for Python package build |
| `__BUILD_FOR_R` | `OFF` | Configure for R package build |
| `__INTEGRATE_OPENCL` | `OFF` | Include OpenCL ICD Loader in build |

Sources: [CMakeLists.txt:23-25](), [CMakeLists.txt:53-57]()

## CMake Build Flow

The following diagram illustrates how CMake processes configuration options and produces build artifacts:

```mermaid
graph TB
    CMakeLists["CMakeLists.txt<br/>Root Configuration"]
    Options["Build Options<br/>USE_GPU, USE_CUDA, etc"]
    CompilerCheck["Compiler Detection<br/>gcc/Clang/MSVC"]
    ExternalLibs["External Dependencies<br/>Eigen, fmt, fast_double_parser"]
    
    SourceList["Source File Lists<br/>LGBM_SOURCES<br/>LGBM_CUDA_SOURCES"]
    ObjectLib["lightgbm_objs<br/>OBJECT Library"]
    APILib["lightgbm_capi_objs<br/>OBJECT Library"]
    
    SharedLib["_lightgbm<br/>SHARED/STATIC Library"]
    CLI["lightgbm<br/>Executable"]
    SWIG["_lightgbm_swig<br/>Java JAR"]
    Tests["testlightgbm<br/>C++ Tests"]
    
    CMakeLists --> Options
    CMakeLists --> CompilerCheck
    CMakeLists --> ExternalLibs
    
    Options --> SourceList
    CompilerCheck --> SourceList
    
    SourceList --> ObjectLib
    SourceList --> APILib
    
    ObjectLib --> SharedLib
    APILib --> SharedLib
    ObjectLib --> CLI
    ObjectLib --> Tests
    APILib --> Tests
    
    Options -.BUILD_CLI=ON.-> CLI
    Options -.USE_SWIG=ON.-> SWIG
    Options -.BUILD_CPP_TEST=ON.-> Tests
    SharedLib --> SWIG
    
    ExternalLibs --> ObjectLib
```

Sources: [CMakeLists.txt:37-42](), [CMakeLists.txt:404-440](), [CMakeLists.txt:494-514]()

## Compiler Requirements and Detection

LightGBM enforces minimum compiler versions and detects the active compiler to apply appropriate flags.

### Minimum Compiler Versions

```mermaid
graph LR
    subgraph "Compiler Version Requirements"
        GCC["gcc >= 4.8.2"]
        Clang["Clang >= 3.8"]
        AppleClang["AppleClang >= 8.1.0"]
        MSVC["MSVC >= 1900<br/>Visual Studio 2015"]
    end
```

The version checks are performed early in the CMake configuration [CMakeLists.txt:67-83](). If the compiler is too old, CMake emits a fatal error.

### C++ Standard

LightGBM requires C++17:
- `CMAKE_CXX_STANDARD` is set to `17` [CMakeLists.txt:39]()
- `CMAKE_CXX_STANDARD_REQUIRED` is `ON` [CMakeLists.txt:40]()
- For CUDA builds, `CMAKE_CUDA_STANDARD` is also set to `17` [CMakeLists.txt:258-261]()

Sources: [CMakeLists.txt:67-83](), [CMakeLists.txt:39-40](), [CMakeLists.txt:258-261]()

### Compiler-Specific Flags

**Unix/Linux (gcc/Clang/MinGW):**
```cmake
# Base flags
-pthread -Wextra -Wall -Wno-ignored-attributes -Wno-unknown-pragmas -Wno-return-type
```
[CMakeLists.txt:325-329]()

**MSVC:**
```cmake
# Base flags
/W4 /MP /utf-8
```
[CMakeLists.txt:369-371]()

**Optimization Flags:**
- Debug mode: `-g -O0` (Unix) or `/Od` (MSVC) [CMakeLists.txt:337-338](), [CMakeLists.txt:379-380]()
- Release mode: `-O3 -funroll-loops` (Unix) or `/O2 /Ob2 /Oi /Ot /Oy` (MSVC) [CMakeLists.txt:340](), [CMakeLists.txt:382]()

Sources: [CMakeLists.txt:325-391]()

## External Library Integration

CMake configures multiple external libraries that LightGBM depends on.

### Header-Only Libraries

These are included directly from `external_libs/`:

| Library | Path | Purpose |
|---------|------|---------|
| **Eigen** | `external_libs/eigen` | Linear algebra operations (MPL2 license) |
| **fmt** | `external_libs/fmt/include` | Fast string formatting |
| **fast_double_parser** | `external_libs/fast_double_parser/include` | High-performance float parsing |

Configuration:
```cmake
set(EIGEN_DIR "${PROJECT_SOURCE_DIR}/external_libs/eigen")
include_directories(${EIGEN_DIR})
add_definitions(-DEIGEN_MPL2_ONLY)
add_definitions(-DEIGEN_DONT_PARALLELIZE)
```
[CMakeLists.txt:113-118]()

Sources: [CMakeLists.txt:113-124]()

### OpenMP Integration

OpenMP is critical for multi-threaded performance. On macOS, special handling is required to locate OpenMP installed via Homebrew:

```mermaid
graph TB
    UseOpenMP["USE_OPENMP=ON"]
    Platform{"Platform?"}
    MacOS["macOS"]
    NonMacOS["Linux/Windows"]
    
    FindOpenMP["find_package(OpenMP)"]
    Found{"Found?"}
    Homebrew["USE_HOMEBREW_FALLBACK=ON?"]
    BrewSearch["execute_process<br/>brew --prefix libomp"]
    ManualConfig["Set OpenMP_C_FLAGS<br/>OpenMP_CXX_FLAGS<br/>OpenMP_omp_LIBRARY"]
    RetryFind["find_package(OpenMP REQUIRED)"]
    Success["Apply OpenMP flags"]
    
    UseOpenMP --> Platform
    Platform --> MacOS
    Platform --> NonMacOS
    
    MacOS --> FindOpenMP
    NonMacOS --> FindOpenMP
    
    FindOpenMP --> Found
    Found -->|Yes| Success
    Found -->|No| Homebrew
    
    Homebrew -->|Yes| BrewSearch
    Homebrew -->|No| RetryFind
    
    BrewSearch --> ManualConfig
    ManualConfig --> RetryFind
    RetryFind --> Success
```

Sources: [CMakeLists.txt:162-184]()

### GPU Dependencies (OpenCL)

For `USE_GPU=ON` builds, CMake locates OpenCL and Boost:

```cmake
find_package(OpenCL REQUIRED)
include_directories(${OpenCL_INCLUDE_DIRS})

find_package(Boost 1.56.0 COMPONENTS filesystem system REQUIRED)
include_directories(${Boost_INCLUDE_DIRS})

add_definitions(-DUSE_GPU)
```
[CMakeLists.txt:186-202]()

The Boost.Compute headers are included from `external_libs/compute/include` [CMakeLists.txt:187-188]().

Sources: [CMakeLists.txt:186-202]()

### CUDA Dependencies

For `USE_CUDA=ON` builds, CMake enables CUDA as a language and configures architecture support:

```cmake
enable_language(CUDA)
find_package(CUDAToolkit 11.0 REQUIRED)
find_package(NCCL REQUIRED)
```
[CMakeLists.txt:151-153](), [CMakeLists.txt:219-221]()

**CUDA Architecture Selection:**
The build automatically detects supported architectures based on CUDA Toolkit version:

| CUDA Toolkit | Architectures Added |
|--------------|---------------------|
| 11.0+ | 60, 61, 62, 70, 75, 80 |
| 11.1+ | 86 |
| 11.5+ | 87 |
| 11.8+ | 89, 90 |
| 12.8+ | 100, 120 |

The most recent architecture generates both real and virtual PTX for forward compatibility [CMakeLists.txt:226-248]().

Sources: [CMakeLists.txt:218-262]()

### MPI Dependencies

For `USE_MPI=ON` builds:

```cmake
find_package(MPI REQUIRED)
include_directories(${MPI_CXX_INCLUDE_PATH})
target_link_libraries(lightgbm_objs PUBLIC ${MPI_CXX_LIBRARIES})
```
[CMakeLists.txt:144-149](), [CMakeLists.txt:586-588]()

This switches from socket-based networking to MPI:
```cmake
if(USE_MPI)
  add_definitions(-DUSE_MPI)
else()
  add_definitions(-DUSE_SOCKET)
endif()
```
[CMakeLists.txt:144-149]()

Sources: [CMakeLists.txt:144-149](), [CMakeLists.txt:400-402](), [CMakeLists.txt:586-588]()

## Platform-Specific Configuration

### Windows-Specific Settings

**Visual Studio Generator Detection:**
CMake forces Windows SDK 10.x for Visual Studio generators to avoid outdated registry entries [CMakeLists.txt:29-35]():

```cmake
if(CMAKE_GENERATOR MATCHES "Visual Studio")
    set(CMAKE_SYSTEM_VERSION 10.0 CACHE INTERNAL "target Windows SDK version" FORCE)
endif()
```

**MinGW `sh.exe` Workaround:**
When using MinGW, if `sh.exe` is found in PATH, CMake may fail. The workaround is to add `-DCMAKE_SH=CMAKE_SH-NOTFOUND` [docs/Installation-Guide.rst:157]().

**Windows Networking:**
On Windows with MinGW/Cygwin, WinSock libraries are required:
```cmake
if(WIN32)
    if(MINGW OR CYGWIN)
      target_link_libraries(lightgbm_objs PUBLIC ws2_32 iphlpapi)
    endif()
endif()
```
[CMakeLists.txt:655-659]()

**`inet_pton` Detection:**
Recent MinGW versions include `inet_pton`, so CMake checks for it to avoid conflicts:
```cmake
check_symbol_exists(inet_pton "ws2tcpip.h" WIN_INET_PTON_FOUND)
if(WIN_INET_PTON_FOUND)
  add_definitions(-DWIN_HAS_INET_PTON)
endif()
```
[CMakeLists.txt:359-366]()

Sources: [CMakeLists.txt:29-35](), [CMakeLists.txt:353-367](), [CMakeLists.txt:655-659]()

### macOS-Specific Settings

**OpenMP Library Path Handling:**

On macOS, the linker embeds absolute paths to linked libraries in the resulting dylib. For OpenMP, this can cause conflicts when multiple OpenMP implementations are loaded. CMake uses `install_name_tool` to replace the absolute path with an `@rpath` relative path [CMakeLists.txt:732-788]():

```mermaid
graph TB
    Build["Build _lightgbm.dylib"]
    GetPath["Get OpenMP library path<br/>from OpenMP::OpenMP_CXX"]
    ExtractName["Extract filename<br/>libomp.dylib/libgomp.dylib"]
    PostBuild["POST_BUILD command:<br/>install_name_tool -change"]
    
    RPath["Set INSTALL_RPATH"]
    RToolsLib["R framework libs<br/>LIBR_LIBS_DIR"]
    BrewPath["Homebrew paths<br/>/opt/homebrew/opt/libomp/lib"]
    MacPorts["MacPorts paths<br/>/opt/local/lib/libomp"]
    
    Build --> GetPath
    GetPath --> ExtractName
    ExtractName --> PostBuild
    
    PostBuild --> RPath
    RPath --> RToolsLib
    RPath --> BrewPath
    RPath --> MacPorts
```

This ensures compatibility with CRAN-distributed R packages that have their own OpenMP dependencies [CMakeLists.txt:808-833]().

Sources: [CMakeLists.txt:732-842]()

## Target Definitions

CMake defines several build targets with specific purposes:

### Object Libraries

```mermaid
graph LR
    Sources["C++ Source Files<br/>LGBM_SOURCES<br/>LGBM_CUDA_SOURCES"]
    ObjLib["lightgbm_objs<br/>OBJECT library"]
    APIObj["lightgbm_capi_objs<br/>OBJECT library"]
    
    CoreSrc["src/boosting/<br/>src/io/<br/>src/metric/<br/>src/treelearner/<br/>src/network/"]
    APISrc["src/c_api.cpp<br/>src/lightgbm_R.cpp (R only)"]
    
    CoreSrc --> ObjLib
    APISrc --> APIObj
    
    Sources --> ObjLib
```

**`lightgbm_objs`** [CMakeLists.txt:494]():
- Compiles all core C++ sources (boosting, I/O, metrics, tree learner, network)
- Type: `OBJECT` library (compiled but not linked)
- Reused by multiple targets

**`lightgbm_capi_objs`** [CMakeLists.txt:508]():
- Compiles the C API layer (`src/c_api.cpp`)
- For R builds, also includes `src/lightgbm_R.cpp` [CMakeLists.txt:504-506]()
- Type: `OBJECT` library

Sources: [CMakeLists.txt:404-440](), [CMakeLists.txt:494-508]()

### Shared/Static Library

**`_lightgbm`** [CMakeLists.txt:510-514]():
- The main library artifact
- Shared library by default, static if `BUILD_STATIC_LIB=ON`
- Links both `lightgbm_objs` and `lightgbm_capi_objs`
- Output name:
  - R package: `lightgbm.{so,dll,dylib}` [CMakeLists.txt:517-524]()
  - Python/default: `lib_lightgbm.{so,dll,dylib}` [CMakeLists.txt:530-532]()

Sources: [CMakeLists.txt:510-532]()

### Command-Line Executable

**`lightgbm`** [CMakeLists.txt:496-499]():
- Built when `BUILD_CLI=ON`
- Compiles `src/main.cpp` and `src/application/application.cpp`
- Links against `lightgbm_objs`
- Installed to `${CMAKE_INSTALL_PREFIX}/bin` [CMakeLists.txt:715-720]()

Sources: [CMakeLists.txt:496-499](), [CMakeLists.txt:715-720]()

### Optional Targets

**`_lightgbm_swig`** (Java wrapper) [CMakeLists.txt:534-584]():
- Built when `USE_SWIG=ON`
- Generates Java JNI wrapper using SWIG
- Produces `lightgbmlib.jar` and `lib_lightgbm_swig.{so,dll,dylib}`
- Requires Java JDK and SWIG

**`testlightgbm`** (C++ tests) [CMakeLists.txt:674-713]():
- Built when `BUILD_CPP_TEST=ON`
- Uses Google Test (fetched automatically if not found)
- Compiles tests from `tests/cpp_tests/`
- Links against both `lightgbm_objs` and `lightgbm_capi_objs`

Sources: [CMakeLists.txt:534-584](), [CMakeLists.txt:674-713]()

## Language Package Integration

### R Package Build

When `__BUILD_FOR_R=ON`:

1. CMake searches for R installation using `FindLibR` module [CMakeLists.txt:127-134]()
2. R headers are added to include path
3. `LGB_R_BUILD` macro is defined [CMakeLists.txt:133]()
4. R-specific source file is added to API library [CMakeLists.txt:504-506]()
5. Library links against R core library [CMakeLists.txt:661-671]()
6. Output name is set to `lightgbm` (without `lib_` prefix) [CMakeLists.txt:517-524]()

The R package build script `build_r.R` invokes CMake with these options. The `install.libs.R` script handles the actual CMake invocation during package installation [R-package/src/install.libs.R:127-207]().

**R Package CMake Arguments:**
```cmake
-D__BUILD_FOR_R=ON
-DCMAKE_R_VERSION='<major>.<minor>'
-DCMAKE_SHARED_LIBRARY_SUFFIX_CXX='<SHLIB_EXT>'
```
[R-package/src/install.libs.R:127-133]()

Sources: [CMakeLists.txt:126-134](), [CMakeLists.txt:504-506](), [CMakeLists.txt:517-524](), [CMakeLists.txt:661-671](), [R-package/src/install.libs.R:127-207]()

### Python Package Build

When `__BUILD_FOR_PYTHON=ON`:

1. `CMAKE_INSTALL_PREFIX` is set to `"lightgbm"` (local directory) [CMakeLists.txt:722-724]()
2. Library is installed relative to the Python package directory
3. No CLI or headers are installed [CMakeLists.txt:59-64]()

The Python package uses `scikit-build-core` to invoke CMake during `pip install`. Configuration options are passed via `--config-settings=cmake.define.OPTION=VALUE` [python-package/README.rst:119](), [python-package/README.rst:147]().

**Common Python Build Commands:**
```bash
# GPU build
pip install lightgbm --no-binary lightgbm --config-settings=cmake.define.USE_GPU=ON

# CUDA build
pip install lightgbm --no-binary lightgbm --config-settings=cmake.define.USE_CUDA=ON

# MPI build
pip install lightgbm --no-binary lightgbm --config-settings=cmake.define.USE_MPI=ON
```
[python-package/README.rst:147](), [python-package/README.rst:186](), [python-package/README.rst:132]()

Sources: [CMakeLists.txt:722-724](), [CMakeLists.txt:59-64](), [python-package/README.rst:97-227]()

## Source File Organization

LightGBM's C++ sources are organized by module and collected into CMake lists:

### Core Sources (`LGBM_SOURCES`)

```mermaid
graph TB
    subgraph "Boosting Module"
        Boosting["boosting.cpp<br/>gbdt.cpp<br/>gbdt_model_text.cpp<br/>gbdt_prediction.cpp<br/>prediction_early_stop.cpp<br/>sample_strategy.cpp"]
    end
    
    subgraph "I/O Module"
        IO["bin.cpp<br/>config.cpp/config_auto.cpp<br/>dataset.cpp/dataset_loader.cpp<br/>file_io.cpp<br/>metadata.cpp<br/>parser.cpp<br/>tree.cpp"]
    end
    
    subgraph "Metric Module"
        Metric["metric.cpp<br/>dcg_calculator.cpp"]
    end
    
    subgraph "Tree Learner Module"
        TreeLearner["tree_learner.cpp<br/>serial_tree_learner.cpp<br/>feature_parallel_tree_learner.cpp<br/>data_parallel_tree_learner.cpp<br/>voting_parallel_tree_learner.cpp<br/>gpu_tree_learner.cpp<br/>gradient_discretizer.cpp<br/>feature_histogram.cpp<br/>linear_tree_learner.cpp"]
    end
    
    subgraph "Network Module"
        Network["network.cpp<br/>linker_topo.cpp<br/>linkers_socket.cpp<br/>linkers_mpi.cpp"]
    end
    
    subgraph "Objective Module"
        Objective["objective_function.cpp"]
    end
    
    subgraph "Utils Module"
        Utils["openmp_wrapper.cpp"]
    end
```

All core sources are listed in `LGBM_SOURCES` [CMakeLists.txt:404-440]().

Sources: [CMakeLists.txt:404-440]()

### CUDA/ROCm Sources (`LGBM_CUDA_SOURCES`)

When `USE_CUDA=ON` or `USE_ROCM=ON`, additional sources are compiled:

| Module | Files |
|--------|-------|
| **Boosting (CUDA)** | `cuda_score_updater.cpp/cu`, `nccl_gbdt.cpp` |
| **Metrics (CUDA)** | `cuda_*_metric.cpp/cu` files |
| **Objectives (CUDA)** | `cuda_*_objective.cpp/cu` files |
| **Tree Learner (CUDA)** | `cuda_*_tree_learner.cpp/cu`, `cuda_histogram_constructor.cpp/cu`, etc. |
| **I/O (CUDA)** | `cuda_column_data.cpp/cu`, `cuda_tree.cpp/cu`, `cuda_metadata.cpp`, etc. |
| **CUDA Utils** | `cuda_utils.cpp`, `cuda_algorithms.cu` |

[CMakeLists.txt:441-477]()

For ROCm builds, `.cu` files are marked as HIP language [CMakeLists.txt:483-492]().

Sources: [CMakeLists.txt:441-492]()

## Compiler Feature Detection

CMake performs compile-time checks for specific features:

### SSE Prefetch Instructions

```cmake
check_cxx_source_compiles("
#include <xmmintrin.h>
int main() {
  int a = 0;
  _mm_prefetch(&a, _MM_HINT_NTA);
  return 0;
}
" MM_PREFETCH)

if(${MM_PREFETCH})
  add_definitions(-DMM_PREFETCH)
endif()
```
[CMakeLists.txt:295-308]()

### Aligned Memory Allocation

```cmake
check_cxx_source_compiles("
#include <mm_malloc.h>
int main() {
  char *a = (char*)_mm_malloc(8, 16);
  _mm_free(a);
  return 0;
}
" MM_MALLOC)

if(${MM_MALLOC})
  add_definitions(-DMM_MALLOC)
endif()
```
[CMakeLists.txt:310-323]()

These feature tests define preprocessor macros that enable optimized code paths.

Sources: [CMakeLists.txt:295-323]()

## Installation Rules

CMake defines installation rules for different artifact types:

### Library Installation

```cmake
install(
  TARGETS _lightgbm
  RUNTIME DESTINATION ${CMAKE_INSTALL_PREFIX}/bin
  LIBRARY DESTINATION ${CMAKE_INSTALL_PREFIX}/lib
  ARCHIVE DESTINATION ${CMAKE_INSTALL_PREFIX}/lib
)
```
[CMakeLists.txt:844-849]()

- **RUNTIME**: `.dll` files (Windows)
- **LIBRARY**: `.so` or `.dylib` files (Linux/macOS)
- **ARCHIVE**: `.a` or `.lib` files (static libraries)

### Header Installation

When `INSTALL_HEADERS=ON`:

```cmake
install(
  DIRECTORY ${LightGBM_HEADER_DIR}/LightGBM
  DESTINATION ${CMAKE_INSTALL_PREFIX}/include
)
install(
  FILES ${FAST_DOUBLE_PARSER_INCLUDE_DIR}/fast_double_parser.h
  DESTINATION ${CMAKE_INSTALL_PREFIX}/include/LightGBM/utils
)
install(
  DIRECTORY ${FMT_INCLUDE_DIR}/
  DESTINATION ${CMAKE_INSTALL_PREFIX}/include/LightGBM/utils
  FILES_MATCHING PATTERN "*.h"
)
```
[CMakeLists.txt:851-865]()

This installs:
- All headers from `include/LightGBM/`
- External library headers (`fast_double_parser.h`, `fmt/*.h`)

Sources: [CMakeLists.txt:844-865]()

## CMake Configuration Summary Diagram

The following diagram summarizes the entire CMake configuration flow:

```mermaid
graph TB
    Entry["CMakeLists.txt"]
    
    subgraph "Configuration Phase"
        Options["Parse Build Options<br/>USE_GPU, USE_CUDA, etc"]
        Compiler["Detect Compiler<br/>Check Version"]
        Platform["Platform Detection<br/>Windows/Linux/macOS"]
        Features["Feature Detection<br/>MM_PREFETCH, MM_MALLOC"]
        ExtLibs["External Libraries<br/>OpenMP, MPI, CUDA, OpenCL"]
    end
    
    subgraph "Source Organization"
        CoreSrc["LGBM_SOURCES<br/>Core C++ files"]
        CUDASrc["LGBM_CUDA_SOURCES<br/>GPU-specific files"]
        APISrc["API Sources<br/>c_api.cpp, lightgbm_R.cpp"]
    end
    
    subgraph "Target Creation"
        ObjLib["lightgbm_objs<br/>OBJECT Library"]
        APILib["lightgbm_capi_objs<br/>OBJECT Library"]
        MainLib["_lightgbm<br/>SHARED/STATIC Library"]
        CLI["lightgbm<br/>Executable"]
        Optional["Optional Targets<br/>SWIG, Tests"]
    end
    
    subgraph "Build Phase"
        Compile["Compile Sources"]
        Link["Link Libraries"]
        PostBuild["Post-Build Steps<br/>install_name_tool (macOS)<br/>JAR creation (SWIG)"]
    end
    
    subgraph "Installation"
        InstallLib["Install Library<br/>lib/, bin/"]
        InstallHeaders["Install Headers<br/>include/"]
        InstallCLI["Install CLI<br/>bin/"]
    end
    
    Entry --> Options
    Options --> Compiler
    Compiler --> Platform
    Platform --> Features
    Features --> ExtLibs
    
    ExtLibs --> CoreSrc
    ExtLibs --> CUDASrc
    ExtLibs --> APISrc
    
    CoreSrc --> ObjLib
    CUDASrc --> ObjLib
    APISrc --> APILib
    
    ObjLib --> MainLib
    APILib --> MainLib
    ObjLib --> CLI
    ObjLib --> Optional
    MainLib --> Optional
    
    MainLib --> Compile
    CLI --> Compile
    Optional --> Compile
    
    Compile --> Link
    Link --> PostBuild
    
    PostBuild --> InstallLib
    PostBuild --> InstallHeaders
    PostBuild --> InstallCLI
```

Sources: [CMakeLists.txt:1-866]()

---

# Page: Python Package Build Process

# Python Package Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [R-package/DESCRIPTION](R-package/DESCRIPTION)
- [R-package/configure](R-package/configure)
- [R-package/cran-comments.md](R-package/cran-comments.md)
- [R-package/pkgdown/_pkgdown.yml](R-package/pkgdown/_pkgdown.yml)
- [VERSION.txt](VERSION.txt)
- [build-cran-package.sh](build-cran-package.sh)
- [build-python.sh](build-python.sh)
- [build_r.R](build_r.R)
- [python-package/pyproject.toml](python-package/pyproject.toml)

</details>



## Purpose and Scope

This document describes the build process for the LightGBM Python package, including source distribution (sdist) and wheel creation, build configuration, and installation workflows. The Python package build system wraps the C++ core library compilation with Python-specific packaging tools and distributes it via PyPI.

For information about the underlying CMake configuration that compiles the C++ library, see [CMake Configuration](#5.1). For information about CI/CD automation of Python package builds, see [CI/CD Pipeline](#6) and [CI Script System](#6.1).

## Build System Architecture

The Python package build system uses a multi-layered approach that coordinates shell scripts, Python build tools, and CMake:

```mermaid
graph TB
    User["User Invocation<br/>sh build-python.sh"]
    
    BuildScript["build-python.sh<br/>Orchestration Script"]
    PyProject["pyproject.toml<br/>Package Metadata"]
    
    subgraph "Build Tools"
        PyBuild["python -m build<br/>PEP 517 Builder"]
        ScikitBuild["scikit-build-core<br/>Build Backend"]
        Hatchling["hatchling<br/>Precompile Mode"]
    end
    
    CMakeSystem["CMakeLists.txt<br/>C++ Compilation"]
    
    subgraph "Source Preparation"
        IsolatedDir["lightgbm-python/<br/>Isolated Source Dir"]
        CppSrc["C++ Sources<br/>src/, include/"]
        ExternalLibs["External Libraries<br/>Eigen, fmt, fast_double_parser"]
        PySrc["Python Sources<br/>python-package/lightgbm/"]
    end
    
    subgraph "Build Artifacts"
        Wheel["Wheel File<br/>dist/*.whl"]
        Sdist["Source Distribution<br/>dist/*.tar.gz"]
        CompiledLib["lib_lightgbm.so/dll/dylib"]
    end
    
    User --> BuildScript
    BuildScript --> IsolatedDir
    BuildScript --> PyProject
    
    PyProject --> PyBuild
    PyBuild --> ScikitBuild
    PyBuild --> Hatchling
    
    ScikitBuild --> CMakeSystem
    CMakeSystem --> CompiledLib
    
    CppSrc --> IsolatedDir
    ExternalLibs --> IsolatedDir
    PySrc --> IsolatedDir
    
    IsolatedDir --> PyBuild
    CompiledLib --> Wheel
    IsolatedDir --> Sdist
    
    Wheel --> User
    Sdist --> User
```

**Sources:** [build-python.sh:1-401](), [python-package/pyproject.toml:1-221]()

## Build Script Organization

The `build-python.sh` script is the primary entry point for building the Python package. It handles argument parsing, source preparation, and invocation of Python build tools.

### Command-Line Interface

```mermaid
graph LR
    subgraph "Commands"
        Install["install"]
        Sdist["sdist"]
        Wheel["bdist_wheel"]
    end
    
    subgraph "Build Variants"
        GPU["--gpu"]
        CUDA["--cuda"]
        ROCm["--rocm"]
        MPI["--mpi"]
        NoMP["--nomp"]
    end
    
    subgraph "Custom Paths"
        BoostDir["--boost-dir<br/>--boost-include-dir<br/>--boost-librarydir<br/>--boost-root"]
        OpenCLPaths["--opencl-include-dir<br/>--opencl-library"]
    end
    
    subgraph "Options"
        Precompile["--precompile"]
        NoIsolation["--no-isolation"]
        User["--user"]
        Bit32["--bit32"]
        MinGW["--mingw"]
    end
    
    Install --> BuildType["Selects Build Type"]
    Sdist --> BuildType
    Wheel --> BuildType
    
    GPU --> CMakeDefines["CMAKE Defines"]
    CUDA --> CMakeDefines
    ROCm --> CMakeDefines
    MPI --> CMakeDefines
    NoMP --> CMakeDefines
    
    BoostDir --> CMakeDefines
    OpenCLPaths --> CMakeDefines
    
    Precompile --> SkipCompilation["Skip C++ Compilation"]
    NoIsolation --> BuildEnv["Build Environment"]
    User --> InstallTarget["Installation Target"]
```

**Sources:** [build-python.sh:78-186]()

### Argument Processing

The script parses command-line arguments and converts them to appropriate flags:

| Argument | Purpose | Translated To |
|----------|---------|---------------|
| `--gpu` | Enable GPU support | `--config-setting=cmake.define.USE_GPU=ON` |
| `--cuda` | Enable CUDA support | `--config-setting=cmake.define.USE_CUDA=ON` |
| `--rocm` | Enable ROCm support | `--config-setting=cmake.define.USE_ROCM=ON` |
| `--mpi` | Enable MPI support | `--config-setting=cmake.define.USE_MPI=ON` |
| `--nomp` | Disable OpenMP | `--config-setting=cmake.define.USE_OPENMP=OFF` |
| `--boost-root=PATH` | Boost installation prefix | `--config-setting=cmake.define.Boost_ROOT='PATH'` |
| `--opencl-include-dir=PATH` | OpenCL headers | `--config-setting=cmake.define.OpenCL_INCLUDE_DIR='PATH'` |
| `--precompile` | Use pre-built library | Switches to hatchling backend |
| `--no-isolation` | Skip dependency installation | `--no-isolation`, `--no-build-isolation` |

**Sources:** [build-python.sh:95-178]()

## Source Directory Preparation

The build process creates an isolated source directory (`lightgbm-python/`) containing only the files needed for the Python package. This ensures clean builds and smaller distribution sizes.

```mermaid
graph TB
    subgraph "create_isolated_source_dir Function"
        CleanOld["Delete Old Builds<br/>lightgbm-python/<br/>python-package/build/*"]
        CopyPy["Copy Python Package<br/>python-package/ → lightgbm-python/"]
        CopyCore["Copy Core Files<br/>LICENSE, VERSION.txt<br/>CMakeLists.txt"]
        CopyCpp["Copy C++ Sources<br/>src/, include/, cmake/"]
    end
    
    subgraph "External Libraries Selection"
        FastDouble["fast_double_parser/<br/>CMakeLists.txt, LICENSE<br/>include/fast_double_parser.h"]
        Fmt["fmt/<br/>CMakeLists.txt, LICENSE<br/>include/fmt/*.h"]
        Eigen["eigen/<br/>Specific modules only:<br/>Cholesky, Core, Dense<br/>Eigenvalues, Geometry, etc."]
        Compute["compute/ (Boost OpenCL)<br/>Only if --gpu"]
    end
    
    CleanOld --> CopyPy
    CopyPy --> CopyCore
    CopyCore --> CopyCpp
    CopyCpp --> FastDouble
    FastDouble --> Fmt
    Fmt --> Eigen
    Eigen --> Compute
    
    Compute --> IsolatedDir["lightgbm-python/<br/>Complete Isolated Source"]
```

**Sources:** [build-python.sh:192-291]()

### External Library Filtering

The build script selectively includes external library files to minimize package size and avoid license conflicts:

**fast_double_parser:**
- [build-python.sh:218-231]() copies only `CMakeLists.txt`, `LICENSE*`, and `fast_double_parser.h`

**fmt:**
- [build-python.sh:233-247]() copies only header files from `include/fmt/`

**Eigen:**
- [build-python.sh:249-281]() copies specific modules: `Cholesky`, `Core`, `Dense`, `Eigenvalues`, `Geometry`, `Householder`, `Jacobi`, `LU`, `QR`, `SVD`
- Includes `src/misc/` and `src/plugins/` subdirectories
- Excludes full source tree to reduce size

**compute (Boost OpenCL wrapper):**
- [build-python.sh:283-290]() only included if `--gpu` flag is used
- Contains Boost.Compute headers for GPU support

**Sources:** [build-python.sh:217-290]()

## pyproject.toml Configuration

The `pyproject.toml` file defines package metadata and build system configuration using modern Python packaging standards (PEP 517/518).

### Build System Configuration

```mermaid
graph TB
    subgraph "Build Backends"
        ScikitBuild["scikit-build-core<br/>Default Backend"]
        Hatchling["hatchling<br/>Precompile Mode"]
    end
    
    subgraph "scikit-build-core Settings"
        CMakeVersion["cmake.version<br/>Read from CMakeLists.txt"]
        BuildType["cmake.build-type<br/>Release"]
        Defines["cmake.define<br/>__BUILD_FOR_PYTHON=ON"]
        Targets["build.targets<br/>['_lightgbm']"]
        Ninja["ninja.version >= 1.11<br/>ninja.make-fallback=true"]
    end
    
    subgraph "Package Metadata"
        Name["name: lightgbm"]
        Version["version: 4.6.0.99"]
        PythonReq["requires-python: >=3.9"]
        Deps["dependencies:<br/>numpy>=1.17.0<br/>scipy"]
    end
    
    PyProject["pyproject.toml"]
    
    PyProject --> ScikitBuild
    PyProject --> Hatchling
    
    ScikitBuild --> CMakeVersion
    ScikitBuild --> BuildType
    ScikitBuild --> Defines
    ScikitBuild --> Targets
    ScikitBuild --> Ninja
    
    PyProject --> Name
    PyProject --> Version
    PyProject --> PythonReq
    PyProject --> Deps
```

**Sources:** [python-package/pyproject.toml:62-89]()

### Optional Dependencies

The package defines optional dependency groups for different use cases:

| Group | Dependencies | Purpose |
|-------|-------------|---------|
| `arrow` | `cffi>=1.15.1`, `pyarrow>=6.0.1` | Apache Arrow integration |
| `dask` | `dask[array,dataframe,distributed]>=2.0.0`, `pandas>=0.24.0` | Distributed training via Dask |
| `pandas` | `pandas>=0.24.0` | pandas DataFrame support |
| `plotting` | `graphviz`, `matplotlib` | Tree visualization |
| `scikit-learn` | `scikit-learn>=0.24.2` | sklearn-compatible estimators |

Users can install these with `pip install lightgbm[dask,plotting]` syntax.

**Sources:** [python-package/pyproject.toml:36-54]()

### scikit-build-core Integration

The build system uses `scikit-build-core` as the build backend, which bridges Python packaging with CMake:

**Key Configuration:**
- [python-package/pyproject.toml:69-80]() defines scikit-build settings
- `build.targets = ["_lightgbm"]` specifies the C++ library target
- `cmake.define.__BUILD_FOR_PYTHON = "ON"` signals Python-specific build
- `install.strip = true` removes debug symbols from wheels
- `wheel.py-api = "py3"` creates pure-Python tag (C extension loaded dynamically)

**Sources:** [python-package/pyproject.toml:62-89]()

## Build Modes

The Python package supports two distinct build modes with different backend configurations.

```mermaid
graph TB
    BuildMode{"Build Mode Selection"}
    
    NormalMode["Normal Mode<br/>Compile from Source"]
    PrecompileMode["Precompile Mode<br/>Use Existing Library"]
    
    subgraph "Normal Mode Flow"
        ScikitBuildBackend["scikit-build-core backend"]
        InvokeCMake["Invoke CMake"]
        CompileLib["Compile lib_lightgbm"]
        PackageWheel["Package into wheel"]
    end
    
    subgraph "Precompile Mode Flow"
        HatchlingBackend["hatchling backend"]
        RemoveBuildFiles["Remove C++ build files<br/>cmake/, src/, include/"]
        FindPrecompiled["Find lib_lightgbm.so/dll/dylib"]
        CopyLib["Copy to lightgbm/lib/"]
        PackagePrebuilt["Package pre-built library"]
    end
    
    BuildMode -->|Default| NormalMode
    BuildMode -->|--precompile flag| PrecompileMode
    
    NormalMode --> ScikitBuildBackend
    ScikitBuildBackend --> InvokeCMake
    InvokeCMake --> CompileLib
    CompileLib --> PackageWheel
    
    PrecompileMode --> HatchlingBackend
    HatchlingBackend --> RemoveBuildFiles
    RemoveBuildFiles --> FindPrecompiled
    FindPrecompiled --> CopyLib
    CopyLib --> PackagePrebuilt
```

**Sources:** [build-python.sh:298-360]()

### Normal Compilation Mode

In normal mode, the package is built from source using `scikit-build-core`:

1. **Keep all source files:** C++, CMake, headers, external libraries
2. **Use scikit-build-core backend:** Integrates Python packaging with CMake
3. **Compile lib_lightgbm:** CMake invoked automatically by scikit-build-core
4. **Package compiled library:** Shared library included in wheel

**Sources:** [build-python.sh:298-298](), [python-package/pyproject.toml:62-89]()

### Precompile Mode

Precompile mode is used when `lib_lightgbm` has already been compiled separately:

**Trigger:** `--precompile` flag in [build-python.sh:172-173]()

**Process:**
1. **Switch to hatchling backend:** [build-python.sh:311-325]() removes scikit-build-core configuration and adds hatchling
2. **Remove build files:** [build-python.sh:303-309]() deletes `cmake/`, `CMakeLists.txt`, `external_libs/`, `include/`, `src/`, `swig/`
3. **Locate pre-built library:** [build-python.sh:327-349]() searches for:
   - `lib_lightgbm.so` (Linux)
   - `lib_lightgbm.dylib` (macOS)
   - `lib_lightgbm.dll` (Windows, multiple possible locations)
4. **Copy library:** Places found library in `lightgbm/lib/` directory
5. **Package as wheel:** Simple file packaging without compilation

**Library Search Locations:**
```
../lib_lightgbm.{so,dylib,dll}
../Release/lib_lightgbm.dll
../windows/x64/DLL/lib_lightgbm.dll
../windows/x64/Debug_DLL/lib_lightgbm.dll
```

**Sources:** [build-python.sh:299-352]()

## Build Artifacts

The build process produces different artifact types depending on the command used.

```mermaid
graph TB
    subgraph "Build Commands"
        SdistCmd["sh build-python.sh sdist"]
        WheelCmd["sh build-python.sh bdist_wheel"]
        InstallCmd["sh build-python.sh install"]
    end
    
    subgraph "python -m build Invocation"
        BuildSdist["python -m build --sdist"]
        BuildWheel["python -m build --wheel"]
    end
    
    subgraph "Artifacts"
        SdistFile["dist/lightgbm-VERSION.tar.gz<br/>Source distribution<br/>All sources included"]
        WheelFile["dist/lightgbm-VERSION-py3-none-PLATFORM.whl<br/>Binary wheel<br/>Compiled library included"]
    end
    
    subgraph "Installation"
        PipInstall["pip install PACKAGE_FILE<br/>--force-reinstall<br/>--no-cache-dir<br/>--no-deps"]
        SitePackages["Install to site-packages"]
    end
    
    SdistCmd --> BuildSdist
    WheelCmd --> BuildWheel
    InstallCmd --> BuildWheel
    
    BuildSdist --> SdistFile
    BuildWheel --> WheelFile
    
    InstallCmd --> PipInstall
    SdistFile --> PipInstall
    WheelFile --> PipInstall
    PipInstall --> SitePackages
```

**Sources:** [build-python.sh:362-397]()

### Source Distribution (sdist)

**Command:** `sh build-python.sh sdist`

**Creates:** `dist/lightgbm-VERSION.tar.gz`

**Contents:**
- Complete Python package source code
- C++ library source files
- CMake build files
- External library sources (filtered subset)
- Package metadata (`pyproject.toml`, `README.rst`, `LICENSE`)

**Build Process:**
- [build-python.sh:362-370]() invokes `python -m build --sdist`
- Output directory: `../dist/` (relative to `lightgbm-python/`)
- All sources required for compilation included
- Users can compile on their own system

**Sources:** [build-python.sh:362-370]()

### Wheel Distribution (bdist_wheel)

**Command:** `sh build-python.sh bdist_wheel [OPTIONS]`

**Creates:** `dist/lightgbm-VERSION-py3-none-PLATFORM.whl`

**Contents:**
- Python package code
- **Compiled `lib_lightgbm` library** (platform-specific)
- Package metadata
- No C++ source code or build files

**Build Process:**
- [build-python.sh:372-380]() invokes `python -m build --wheel`
- CMake compilation happens automatically via scikit-build-core
- Platform tag added automatically (e.g., `linux_x86_64`, `win_amd64`, `macosx_*`)
- Library stripped of debug symbols if `install.strip = true` in pyproject.toml

**Platform-Specific Wheels:**
The wheel filename includes platform information:
- Linux: `lightgbm-VERSION-py3-none-manylinux1_x86_64.whl`
- Windows: `lightgbm-VERSION-py3-none-win_amd64.whl`
- macOS: `lightgbm-VERSION-py3-none-macosx_10_9_x86_64.whl`

**Sources:** [build-python.sh:372-380]()

### Installation

**Command:** `sh build-python.sh install [OPTIONS]`

**Process:**
1. **Choose package type:** [build-python.sh:355-359]() defaults to wheel if not specified
2. **Build package:** Creates wheel or sdist as intermediate step
3. **Install with pip:** [build-python.sh:382-396]() uses `pip install` with flags:
   - `--force-reinstall`: Replace existing installation
   - `--no-cache-dir`: Don't use cached packages
   - `--no-deps`: Don't install dependencies (assumes already present)
   - `--user` (optional): Install to user site-packages

**Installation Flags:**
- `--user` → installs to user site-packages directory
- `--no-isolation` → assumes build dependencies already installed

**Sources:** [build-python.sh:382-397]()

## Build Variants

The build script supports multiple hardware and distributed computing configurations through CMake defines.

| Build Variant | Flag | CMake Define | Purpose |
|--------------|------|--------------|---------|
| **GPU (OpenCL)** | `--gpu` | `USE_GPU=ON` | OpenCL GPU acceleration |
| **CUDA** | `--cuda` | `USE_CUDA=ON` | NVIDIA CUDA GPU support |
| **ROCm** | `--rocm` | `USE_ROCM=ON` | AMD ROCm GPU support |
| **MPI** | `--mpi` | `USE_MPI=ON` | MPI distributed training |
| **No OpenMP** | `--nomp` | `USE_OPENMP=OFF` | Disable multithreading |
| **Integrated OpenCL** | `--integrated-opencl` | `__INTEGRATE_OPENCL=ON` | Bundle OpenCL loader |
| **Time Costs** | `--time-costs` | `USE_TIMETAG=ON` | Internal profiling |
| **32-bit** | `--bit32` | `-AWin32` | 32-bit Windows build |
| **MinGW** | `--mingw` | Generator: MinGW Makefiles | Windows MinGW toolchain |

**Build Variant Examples:**

```bash
# GPU build with OpenCL
sh build-python.sh bdist_wheel --gpu

# CUDA build
sh build-python.sh bdist_wheel --cuda

# MPI distributed training
sh build-python.sh bdist_wheel --mpi

# Custom Boost paths for GPU
sh build-python.sh bdist_wheel --gpu \
    --boost-root=/usr/local \
    --opencl-include-dir=/usr/local/cuda/include
```

**Sources:** [build-python.sh:95-178](), [build-python.sh:140-176]()

## CI Integration

The build script is invoked by CI systems for automated testing and artifact creation.

### AppVeyor (Windows)

**Configuration:** [.appveyor.yml:1-45]()

**Build Matrix:**
- Compiler: MSVC or MinGW ([.appveyor.yml:14-18]())
- Python version: 3.9 ([.appveyor.yml:5-6]())
- Platform: x64 ([.appveyor.yml:4]())

**Environment Variables:**
- `CMAKE_BUILD_PARALLEL_LEVEL = 4`: Parallel compilation
- `APPVEYOR = "true"`: Signals CI environment
- `BUILD_ARTIFACTSTAGINGDIRECTORY`: Artifact output location

**Build Process:**
- [.appveyor.yml:44]() invokes `.ci\test-windows.ps1` PowerShell script
- PowerShell script internally calls `build-python.sh` or equivalent

**Sources:** [.appveyor.yml:14-44]()

### Build Isolation

**Flag:** `--no-isolation`

**Purpose:** Skip automatic installation of build dependencies

**Usage in CI:**
- Pre-install build dependencies in CI environment
- Pass `--no-isolation` to skip redundant installation
- Reduces build time and network usage

**Effect:**
- Adds `--no-isolation` to `python -m build` command
- Adds `--no-build-isolation` to `pip install` command

**Sources:** [build-python.sh:164-167]()

## Version Management

Package version is managed centrally and propagated through the build system.

```mermaid
graph LR
    VersionFile["VERSION.txt<br/>4.6.0.99"]
    
    PyProjectVersion["pyproject.toml<br/>version = '4.6.0.99'"]
    
    CopiedVersion["lightgbm-python/lightgbm/VERSION.txt"]
    
    RuntimeVersion["lightgbm.__version__<br/>Read at runtime"]
    
    WheelName["Wheel filename<br/>lightgbm-4.6.0.99-*.whl"]
    
    VersionFile --> PyProjectVersion
    VersionFile --> CopiedVersion
    
    CopiedVersion --> RuntimeVersion
    PyProjectVersion --> WheelName
```

**Version Flow:**
1. **Source of truth:** [VERSION.txt:1]() contains `4.6.0.99`
2. **Package metadata:** [python-package/pyproject.toml:34]() duplicates version
3. **Runtime access:** [build-python.sh:205]() copies `VERSION.txt` to `lightgbm/VERSION.txt`
4. **Python reads at runtime:** `lightgbm/__init__.py` reads from `VERSION.txt` to set `__version__`

**Note:** Version must be manually synchronized between `VERSION.txt` and `pyproject.toml`. There is no automatic propagation during build.

**Sources:** [VERSION.txt:1](), [python-package/pyproject.toml:34](), [build-python.sh:205]()

## Cleanup

The build process creates temporary directories that are cleaned up automatically:

**Temporary Directories Created:**
- `lightgbm-python/`: Isolated source directory for building
- `python-package/build/`: scikit-build-core build artifacts
- `python-package/build_cpp/`: C++ compilation artifacts
- `python-package/compile/`: Additional build artifacts
- `python-package/dist/`: Package artifacts (wheels/sdists)
- `python-package/lightgbm.egg-info/`: Egg metadata

**Cleanup Locations:**
1. **Pre-build cleanup:** [build-python.sh:193-200]() removes all temporary directories before starting
2. **Post-build cleanup:** [build-python.sh:399-400]() removes `lightgbm-python/` directory

**Preserved Artifacts:**
- `dist/`: Wheel and sdist files in repository root
- Installed package in site-packages (if `install` command used)

**Sources:** [build-python.sh:193-200](), [build-python.sh:399-400]()

---

# Page: R Package Build Process

# R Package Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [R-package/DESCRIPTION](R-package/DESCRIPTION)
- [R-package/README.md](R-package/README.md)
- [R-package/src/install.libs.R](R-package/src/install.libs.R)
- [build-cran-package.sh](build-cran-package.sh)
- [build-python.sh](build-python.sh)
- [build_r.R](build_r.R)
- [docs/Installation-Guide.rst](docs/Installation-Guide.rst)
- [python-package/README.rst](python-package/README.rst)

</details>



## Purpose and Scope

This document describes the build process for the LightGBM R-package, covering both development builds (CMake-based) and CRAN submission builds (Autoconf-based). It explains the build scripts, compiler detection, OpenMP handling, and CRAN compliance requirements.

For information about the CMake configuration used by all packages, see [CMake Configuration](#5.1). For the Python package build process, see [Python Package Build Process](#5.2).

## Overview

The R-package build system supports two distinct build workflows:

1. **Development builds** via `build_r.R`: Uses CMake directly through `install.libs.R` for fast iteration
2. **CRAN builds** via `build-cran-package.sh`: Creates Autoconf-based tarballs that meet CRAN requirements

Both workflows compile the same C++ core library (`lib_lightgbm`) but differ in their build orchestration and compliance requirements.

```mermaid
graph TB
    subgraph "Development Build Path"
        DevUser["Developer"]
        BuildR["build_r.R<br/>Command-line Interface"]
        TempDir["lightgbm_r/<br/>Temporary Build Directory"]
        InstallLibs["src/install.libs.R<br/>CMake-based Build"]
        CMakeBuild["CMake Build System"]
        DevLib["lib_lightgbm.{so,dylib,dll}"]
        
        DevUser -->|"Rscript build_r.R"| BuildR
        BuildR -->|"Creates & populates"| TempDir
        BuildR -->|"Modifies based on flags"| InstallLibs
        TempDir -->|"R CMD build/install"| InstallLibs
        InstallLibs -->|"Invokes"| CMakeBuild
        CMakeBuild -->|"Compiles"| DevLib
    end
    
    subgraph "CRAN Build Path"
        CRANUser["Maintainer"]
        BuildCRAN["build-cran-package.sh<br/>CRAN Tarball Builder"]
        CRANTemp["lightgbm_r/<br/>CRAN-compliant Directory"]
        ConfigureAC["configure.ac<br/>Autoconf Source"]
        Configure["configure<br/>Generated Shell Script"]
        Makevars["src/Makevars<br/>Generated from Makevars.in"]
        CRANLib["lib_lightgbm.{so,dylib,dll}"]
        
        CRANUser -->|"sh build-cran-package.sh"| BuildCRAN
        BuildCRAN -->|"Creates"| CRANTemp
        BuildCRAN -->|"Removes pragmas from"| CRANTemp
        CRANTemp -->|"Contains"| ConfigureAC
        ConfigureAC -->|"autoconf generates"| Configure
        Configure -->|"Creates from template"| Makevars
        Makevars -->|"make builds"| CRANLib
    end
    
    style BuildR fill:#f9f9f9,stroke:#333,stroke-width:2px
    style InstallLibs fill:#f9f9f9,stroke:#333,stroke-width:2px
    style BuildCRAN fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Configure fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [build_r.R:1-426](), [build-cran-package.sh:1-215](), [R-package/src/install.libs.R:1-243]()

## Development Build with build_r.R

The `build_r.R` script provides the primary interface for building and installing the R-package during development.

### Script Workflow

```mermaid
graph TB
    Start["Rscript build_r.R"]
    ParseArgs[".parse_args()<br/>Parse Command-line Arguments"]
    CreateTemp["Create lightgbm_r/<br/>Temporary Directory"]
    CopyFiles["Copy R-package Files"]
    CopySource["Copy C++ Source<br/>(src/, include/)"]
    CopyEigen["Copy Eigen Modules<br/>(Selective Copying)"]
    ModifyInstallLibs["Modify install.libs.R<br/>Based on Flags"]
    ReplacePragmas[".replace_pragmas()<br/>Remove Warning Suppressions"]
    CopyCMake["Copy CMakeLists.txt<br/>to inst/bin/"]
    CopySubmodules["Copy External Libs<br/>(fmt, fast_double_parser)"]
    UpdateDescription["Update DESCRIPTION<br/>Version & Date"]
    RCMDBuild["R CMD build"]
    RCMDInstall["R CMD INSTALL<br/>(if --skip-install not set)"]
    
    Start --> ParseArgs
    ParseArgs --> CreateTemp
    CreateTemp --> CopyFiles
    CopyFiles --> CopySource
    CopySource --> CopyEigen
    CopyEigen --> ModifyInstallLibs
    ModifyInstallLibs --> ReplacePragmas
    ReplacePragmas --> CopyCMake
    CopyCMake --> CopySubmodules
    CopySubmodules --> UpdateDescription
    UpdateDescription --> RCMDBuild
    RCMDBuild --> RCMDInstall
    
    style ParseArgs fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ModifyInstallLibs fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ReplacePragmas fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [build_r.R:8-426]()

### Command-line Arguments

The script accepts the following flags and keyword arguments:

| Argument | Type | Purpose |
|----------|------|---------|
| `--skip-install` | Flag | Build package but don't install |
| `--no-build-vignettes` | Flag | Skip vignette compilation |
| `--use-gpu` | Flag | Enable GPU support (`USE_GPU=ON`) |
| `--use-mingw` | Flag | Force MinGW toolchain on Windows |
| `--use-msys2` | Flag | Force MSYS2 toolchain on Windows |
| `-j[N]` | Flag | Parallel compilation (N threads) |
| `--boost-root=PATH` | Keyword | Boost installation prefix |
| `--boost-dir=PATH` | Keyword | Boost CMake config directory |
| `--boost-include-dir=PATH` | Keyword | Boost headers directory |
| `--boost-librarydir=PATH` | Keyword | Boost library directory |
| `--opencl-include-dir=PATH` | Keyword | OpenCL headers directory |
| `--opencl-library=PATH` | Keyword | OpenCL library path |

**Sources:** [build_r.R:47-76](), [R-package/README.md:164-174]()

### install.libs.R Modification

The `build_r.R` script modifies `install.libs.R` dynamically to inject build options:

- **use_gpu**, **use_mingw**, **use_msys2** boolean flags are set based on command-line arguments
- **command_line_args** is populated with CMake defines for boost and OpenCL paths
- **make_args_from_build_script** is set if `-j[N]` flag is provided

**Sources:** [build_r.R:79-130]()

### Eigen Module Copying

Only specific Eigen modules are copied to minimize package size and avoid license conflicts:

```mermaid
graph LR
    ExternalLibs["external_libs/eigen/"]
    TempEigen["lightgbm_r/src/include/Eigen/"]
    
    Modules["Modules:<br/>Cholesky, Core, Dense,<br/>Eigenvalues, Geometry,<br/>Householder, Jacobi,<br/>LU, QR, SVD"]
    SrcDirs["src/ subdirectories:<br/>misc, plugins,<br/>+ per-module dirs"]
    
    ExternalLibs -->|"Copy module headers"| Modules
    Modules --> TempEigen
    ExternalLibs -->|"Copy source dirs"| SrcDirs
    SrcDirs --> TempEigen
```

The selective copying avoids including Eigen's full source tree (which contains GPL-licensed components) while retaining only the MPL2-licensed parts needed by LightGBM.

**Sources:** [build_r.R:229-294]()

### Pragma Removal

CRAN does not allow compiler pragmas that suppress warnings. The `.replace_pragmas()` function removes them:

```
Removed patterns:
- #pragma clang diagnostic
- #pragma diag_suppress
- #pragma GCC diagnostic
- #pragma region / endregion
- #pragma warning
```

**Sources:** [build_r.R:271-293]()

## Install.libs.R Build Process

The `R-package/src/install.libs.R` script is executed by `R CMD INSTALL` and handles the actual compilation.

### Windows Toolchain Selection

```mermaid
graph TB
    Start["install.libs.R Execution"]
    CheckFlags{"Check user flags:<br/>use_mingw, use_msys2"}
    UseVisualStudio["use_visual_studio = TRUE"]
    UseAltToolchain["use_visual_studio = FALSE<br/>windows_toolchain = MinGW/MSYS2"]
    
    TryVS[".generate_vs_makefiles()<br/>Try Visual Studio Versions"]
    VSSuccess{"Visual Studio<br/>succeeded?"}
    FallbackMSYS2["Fall back to MSYS2"]
    
    SetVSBuild["build_cmd = 'cmake'<br/>build_args = --build --target _lightgbm"]
    SetMakeBuild["build_cmd = mingw32-make/make.exe<br/>build_args = _lightgbm"]
    
    RunCMake["cmake -D__BUILD_FOR_R=ON"]
    RunBuild["Execute build command"]
    CopyLib["Copy lightgbm.dll to libs/"]
    
    Start --> CheckFlags
    CheckFlags -->|"Neither set"| UseVisualStudio
    CheckFlags -->|"Either set"| UseAltToolchain
    
    UseVisualStudio --> TryVS
    TryVS --> VSSuccess
    VSSuccess -->|"Yes"| SetVSBuild
    VSSuccess -->|"No"| FallbackMSYS2
    
    UseAltToolchain --> SetMakeBuild
    FallbackMSYS2 --> SetMakeBuild
    
    SetVSBuild --> RunCMake
    SetMakeBuild --> RunCMake
    RunCMake --> RunBuild
    RunBuild --> CopyLib
    
    style TryVS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RunCMake fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RunBuild fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [R-package/src/install.libs.R:111-212]()

### Visual Studio Version Detection

The `.generate_vs_makefiles()` function attempts multiple Visual Studio versions in order:

1. Visual Studio 17 2022
2. Visual Studio 16 2019
3. Visual Studio 15 2017

For each version, it runs `cmake -G "Visual Studio X Y" -A x64` and checks the exit code. The first successful version is used.

**Sources:** [R-package/src/install.libs.R:63-91]()

### CMake Configuration

Key CMake arguments passed by `install.libs.R`:

| Argument | Purpose |
|----------|---------|
| `-D__BUILD_FOR_R=ON` | Enables R-specific build settings |
| `-DCMAKE_R_VERSION='X.Y'` | R version for FindLibR module |
| `-DCMAKE_SHARED_LIBRARY_SUFFIX_CXX` | Ensures correct extension (.so, .dylib, .dll) |
| `-DUSE_GPU=ON` | If GPU flag set |
| `-G "MinGW Makefiles"` | If using MinGW |
| `-G "MSYS Makefiles"` | If using MSYS2 |

**Sources:** [R-package/src/install.libs.R:127-169]()

### Windows Build Tools

Two toolchains are supported on Windows besides Visual Studio:

```
WINDOWS_BUILD_TOOLS = {
  "MinGW": {
    build_tool: "mingw32-make.exe"
    makefile_generator: "MinGW Makefiles"
  },
  "MSYS2": {
    build_tool: "make.exe"
    makefile_generator: "MSYS Makefiles"
  }
}
```

Rtools 4.0+ uses MSYS2 by default. Earlier versions use MinGW.

**Sources:** [R-package/src/install.libs.R:143-165](), [R-package/README.md:113-116]()

## CRAN Package Build with build-cran-package.sh

The `build-cran-package.sh` script creates CRAN-compliant source distributions.

### CRAN Build Workflow

```mermaid
graph TB
    Start["sh build-cran-package.sh"]
    ParseArgs["Parse Arguments<br/>--no-build-vignettes<br/>--r-executable"]
    CreateTemp["Create lightgbm_r/<br/>Temporary Directory"]
    CopyRPackage["Copy R-package Files"]
    CopyIncludes["Copy include/ to src/"]
    CopySrc["Copy src/ to src/"]
    CopyFastDouble["Copy fast_double_parser.h"]
    CopyFmt["Copy fmt/*.h"]
    CopyEigenModules["Copy Selective Eigen Modules"]
    
    RemoveNonCRAN["Remove Non-CRAN Files:<br/>- install.libs.R<br/>- inst/<br/>- pkgdown/<br/>- application.cpp"]
    UpdateVersions["Update configure.ac & DESCRIPTION<br/>Version & Date"]
    RemovePragmas["Remove Pragmas:<br/>sed -i patterns"]
    RemoveProcessx["Remove processx from DESCRIPTION"]
    
    BuildVignettes{"BUILD_VIGNETTES?"}
    RCMDBuildWithVignettes["R CMD build<br/>--keep-empty-dirs"]
    UntarTarball["Untar Tarball"]
    RemoveObjects["Remove .o Files<br/>Left by Vignettes"]
    RetarTarball["Re-tar Tarball"]
    
    RCMDBuildNoVignettes["R CMD build<br/>--keep-empty-dirs<br/>--no-build-vignettes"]
    
    Done["lightgbm_X.Y.Z.tar.gz"]
    
    Start --> ParseArgs
    ParseArgs --> CreateTemp
    CreateTemp --> CopyRPackage
    CopyRPackage --> CopyIncludes
    CopyIncludes --> CopySrc
    CopySrc --> CopyFastDouble
    CopyFastDouble --> CopyFmt
    CopyFmt --> CopyEigenModules
    
    CopyEigenModules --> RemoveNonCRAN
    RemoveNonCRAN --> UpdateVersions
    UpdateVersions --> RemovePragmas
    RemovePragmas --> RemoveProcessx
    
    RemoveProcessx --> BuildVignettes
    BuildVignettes -->|"true"| RCMDBuildWithVignettes
    BuildVignettes -->|"false"| RCMDBuildNoVignettes
    
    RCMDBuildWithVignettes --> UntarTarball
    UntarTarball --> RemoveObjects
    RemoveObjects --> RetarTarball
    RetarTarball --> Done
    
    RCMDBuildNoVignettes --> Done
    
    style RemoveNonCRAN fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RemovePragmas fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RemoveProcessx fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [build-cran-package.sh:1-215]()

### Files Removed for CRAN Compliance

The following files are removed because they're not compatible with CRAN's build system:

```
Removed files:
- src/install.libs.R           # CMake-based build not used by CRAN
- inst/                         # Contains CMakeLists.txt and helpers
- pkgdown/                      # Website generation files
- cran-comments.md              # Developer notes
- AUTOCONF_UBUNTU_VERSION       # CI-specific file
- recreate-configure.sh         # CI-specific script
- src/application/application.cpp  # CLI not needed in R package
- src/include/LightGBM/application.h
- src/main.cpp
```

**Sources:** [build-cran-package.sh:110-123]()

### Pragma Removal for CRAN

CRAN does not allow pragmas that suppress compiler warnings. The script uses `sed` to remove them:

```bash
find . \( -name '*.h' -o -name '*.hpp' -o -name '*.cpp' \) -exec \
  sed \
    -i.bak \
    -e 's/^.*#pragma clang diagnostic.*$//' \
    -e 's/^.*#pragma diag_suppress.*$//' \
    -e 's/^.*#pragma GCC diagnostic.*$//' \
    -e 's/^.*#pragma region.*$//' \
    -e 's/^.*#pragma endregion.*$//' \
    -e 's/^.*#pragma warning.*$//' \
    {} +
```

**Sources:** [build-cran-package.sh:135-144]()

### Version Substitution

Both `configure.ac` and `DESCRIPTION` contain placeholders that are replaced:

- `~~VERSION~~` → LightGBM version from `VERSION.txt` (with `rc` → `-` substitution)
- `~~DATE~~` → Current date in YYYY-MM-DD format

**Sources:** [build-cran-package.sh:62-128](), [R-package/DESCRIPTION:4-5]()

### Vignette Object File Cleanup

When building vignettes, R compiles the package to generate examples. This leaves `.o` object files that must be removed to avoid CRAN rejection:

```mermaid
graph LR
    Build["R CMD build<br/>with vignettes"]
    Tarball["lightgbm_X.Y.Z.tar.gz<br/>Contains .o files"]
    Untar["tar -xf"]
    RemoveO["rm -f .o files in:<br/>src/, src/boosting/,<br/>src/io/, src/metric/,<br/>src/network/, src/objective/,<br/>src/treelearner/, src/utils/"]
    Retar["tar -cz --no-xattrs"]
    Clean["Clean tarball"]
    
    Build --> Tarball
    Tarball --> Untar
    Untar --> RemoveO
    RemoveO --> Retar
    Retar --> Clean
```

**Sources:** [build-cran-package.sh:176-201]()

## Autoconf-based CRAN Build

CRAN packages cannot use CMake directly. Instead, they use Autoconf to generate a `configure` script that creates `Makevars` files.

### Configure Script Generation

```mermaid
graph TB
    ConfigureAC["configure.ac<br/>Autoconf Source"]
    Ubuntu["Ubuntu 22.04<br/>autoconf 2.71"]
    Configure["configure<br/>Shell Script"]
    
    MakevarsIn["src/Makevars.in<br/>Template"]
    MakevarsWinIn["src/Makevars.win.in<br/>Template"]
    
    Runtime["R CMD INSTALL<br/>(User Environment)"]
    DetectCompiler["configure script:<br/>- Detects R<br/>- Detects compiler<br/>- Detects OpenMP"]
    
    Makevars["src/Makevars<br/>Generated (Linux/Mac)"]
    MakevarsWin["src/Makevars.win<br/>Generated (Windows)"]
    
    Make["make/mingw32-make<br/>Compiles lightgbm.so/dll"]
    
    ConfigureAC -->|"autoconf"| Ubuntu
    Ubuntu -->|"Generates"| Configure
    
    MakevarsIn --> Runtime
    MakevarsWinIn --> Runtime
    Configure --> Runtime
    
    Runtime --> DetectCompiler
    DetectCompiler -->|"Processes template"| Makevars
    DetectCompiler -->|"Processes template"| MakevarsWin
    
    Makevars --> Make
    MakevarsWin --> Make
    
    style Configure fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DetectCompiler fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Makevars fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MakevarsWin fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [R-package/README.md:317-376]()

### Configure Script Responsibilities

The `configure` script (generated from `configure.ac` by Autoconf) handles:

1. **Compiler Detection**: Finds appropriate C and C++ compilers
2. **R Detection**: Locates R installation and determines library paths
3. **OpenMP Detection**: Checks for OpenMP support and finds libraries
4. **Platform-specific Settings**: Adjusts compilation flags for Linux, macOS, Windows
5. **Makevars Generation**: Creates `src/Makevars` from `src/Makevars.in`

The script must be generated on Ubuntu 22.04 to match CRAN's Autoconf version requirements.

**Sources:** [R-package/README.md:354-376](), [build-cran-package.sh:125-128]()

### Makevars Template System

The build uses template files that are processed by `configure`:

| Template | Generated | Platform |
|----------|-----------|----------|
| `src/Makevars.in` | `src/Makevars` | Linux, macOS |
| `src/Makevars.win.in` | `src/Makevars.win` | Windows |

Variables substituted by `configure`:

- `@OPENMP_CXXFLAGS@` - OpenMP compiler flags
- `@OPENMP_LIB@` - OpenMP library linker flags
- `@R_INCLUDE_DIR@` - R header directory
- Platform-specific compiler flags

**Sources:** [R-package/README.md:353-392]()

## Compiler and OpenMP Detection

### OpenMP Handling on macOS

On macOS, OpenMP is not included with Apple Clang by default. The build system handles this:

```mermaid
graph TB
    MacOS["macOS Build"]
    Compiler{"Compiler<br/>choice?"}
    
    AppleClang["Apple Clang"]
    GCC["gcc from Homebrew"]
    
    CheckOpenMP["Check for OpenMP"]
    OpenMPFound{"OpenMP<br/>found?"}
    
    BrewFallback["USE_HOMEBREW_FALLBACK"]
    BrewPrefix["Execute: brew --prefix libomp"]
    SetFlags["Set OpenMP_C_FLAGS,<br/>OpenMP_CXX_FLAGS,<br/>OpenMP_omp_LIBRARY"]
    
    ConfigureRPATH["Set INSTALL_RPATH:<br/>1. LIBR_LIBS_DIR (R's libs)<br/>2. OpenMP_LIBRARY_DIR<br/>3. /opt/homebrew/opt/libomp/lib<br/>4. /opt/local/lib/libomp"]
    
    UseOpenMP["Build with OpenMP"]
    NoOpenMP["Build without OpenMP<br/>(not recommended)"]
    
    MacOS --> Compiler
    Compiler --> AppleClang
    Compiler --> GCC
    
    AppleClang --> CheckOpenMP
    GCC --> CheckOpenMP
    
    CheckOpenMP --> OpenMPFound
    OpenMPFound -->|"No"| BrewFallback
    OpenMPFound -->|"Yes"| UseOpenMP
    
    BrewFallback --> BrewPrefix
    BrewPrefix --> SetFlags
    SetFlags --> ConfigureRPATH
    ConfigureRPATH --> UseOpenMP
    
    BrewFallback -.->|"Still not found"| NoOpenMP
    
    style BrewFallback fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ConfigureRPATH fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [CMakeLists.txt:162-184](), [CMakeLists.txt:790-842](), [R-package/README.md:146-152]()

### RPATH Configuration for macOS

To avoid runtime linking issues with multiple OpenMP libraries, the macOS build sets specific RPATH entries:

```
INSTALL_RPATH search order:
1. ${LIBR_LIBS_DIR}              # R's bundled libraries (highest priority)
2. ${OpenMP_LIBRARY_DIR}         # Where OpenMP was found at build time
3. /opt/homebrew/opt/libomp/lib  # Homebrew libomp (Apple Silicon)
4. /opt/local/lib/libomp         # MacPorts libomp
```

This ensures compatibility with R packages that also use OpenMP (e.g., `data.table`).

**Sources:** [CMakeLists.txt:790-842]()

## Windows Compiler Toolchains

### Toolchain Comparison

| Toolchain | Build Tool | Makefile Generator | Performance | Compatibility |
|-----------|------------|-------------------|-------------|---------------|
| Visual Studio | MSBuild / cmake | Visual Studio X Y | Best (many cores) | Windows only |
| MinGW | mingw32-make.exe | MinGW Makefiles | Good (few cores) | Cross-platform |
| MSYS2 | make.exe | MSYS Makefiles | Good | Used by Rtools 4.0+ |

Visual Studio is recommended for many-core systems due to better multithreading efficiency.

**Sources:** [R-package/README.md:117-144](), [R-package/src/install.libs.R:143-199]()

### Visual Studio Fallback Logic

```mermaid
graph TB
    StartWindows["Windows Build"]
    UserChoice{"User specified<br/>toolchain?"}
    
    TryVS["Try Visual Studio<br/>17, 16, 15"]
    VSWorks{"Visual Studio<br/>succeeded?"}
    
    UseVS["Use Visual Studio"]
    FallbackToolchain["Fall back to MSYS2<br/>(Rtools 4.0+)"]
    UseMinGW["Use MinGW<br/>(user-specified)"]
    UseMSYS2["Use MSYS2<br/>(user-specified)"]
    
    Build["Build _lightgbm"]
    
    StartWindows --> UserChoice
    UserChoice -->|"--use-mingw"| UseMinGW
    UserChoice -->|"--use-msys2"| UseMSYS2
    UserChoice -->|"None"| TryVS
    
    TryVS --> VSWorks
    VSWorks -->|"Yes"| UseVS
    VSWorks -->|"No"| FallbackToolchain
    
    UseVS --> Build
    FallbackToolchain --> Build
    UseMinGW --> Build
    UseMSYS2 --> Build
    
    style TryVS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FallbackToolchain fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [R-package/src/install.libs.R:175-199]()

## CRAN Compliance Requirements

### Forbidden Constructs

CRAN enforces strict rules that affect the R-package build:

| Restriction | Impact | Solution |
|-------------|--------|----------|
| No compiler warning suppression pragmas | Cannot use `#pragma GCC diagnostic` | Remove all pragmas with sed |
| No CMake in standard flow | Cannot rely on CMake being present | Use Autoconf-generated configure |
| No binary dependencies | Cannot bundle pre-compiled libraries | Compile from source on CRAN |
| No vignette build artifacts | Cannot include .o files in tarball | Remove objects after vignette build |
| Strict license compliance | Cannot include GPL code | Copy only MPL2 Eigen modules |
| Specific Autoconf version | configure must match CRAN's version | Generate on Ubuntu 22.04 |

**Sources:** [build-cran-package.sh:130-155](), [R-package/README.md:317-376]()

### Package Size Optimization

To keep the R-package small and license-compliant:

1. **Eigen**: Only copy specific modules (Cholesky, Core, Dense, Eigenvalues, Geometry, Householder, Jacobi, LU, QR, SVD) and exclude GPL-licensed components
2. **Boost Compute**: Only included for GPU builds (`--use-gpu` flag)
3. **External libs**: Only include fast_double_parser and fmt headers needed for compilation

**Sources:** [build_r.R:229-270](), [build-cran-package.sh:86-106]()

## Testing the R-package

### Local Testing

```bash
# Build CRAN package
sh build-cran-package.sh

# Check as CRAN would
R CMD check --as-cran lightgbm_*.tar.gz

# Install from source
R CMD INSTALL lightgbm_*.tar.gz

# Run tests
cd R-package/tests
Rscript testthat.R
```

**Sources:** [R-package/README.md:246-259](), [R-package/README.md:399-402]()

### Sanitizer Testing

CRAN tests with AddressSanitizer (ASAN) and UndefinedBehaviorSanitizer (UBSAN):

```bash
# Using wch1/r-debug Docker image
docker run --rm -it -v $(pwd):/opt/LightGBM -w /opt/LightGBM \
  --env R_CUSTOMIZATION=san \
  wch1/r-debug:latest /bin/bash

# Build and test with sanitizers
RDscriptsan -e "install.packages(c('R6', 'data.table', 'jsonlite', ...))"
sh build-cran-package.sh --r-executable=RDsan
RDsan CMD INSTALL lightgbm_*.tar.gz
cd R-package/tests
RDscriptsan testthat.R
```

**Sources:** [R-package/README.md:404-449]()

### Valgrind Testing

```bash
# Using r-debug Docker image
docker run --rm -v $(pwd):/opt/LightGBM -w /opt/LightGBM -it wch1/r-debug

RDscriptvalgrind -e "install.packages(c('R6', 'data.table', ...))"
sh build-cran-package.sh --r-executable=RDvalgrind
RDvalgrind CMD INSTALL --preclean --install-tests lightgbm_*.tar.gz
cd R-package/tests
RDvalgrind --no-readline --vanilla \
  -d "valgrind --tool=memcheck --leak-check=full --track-origins=yes" \
  -f testthat.R
```

**Sources:** [R-package/README.md:451-485]()

## Build Script Reference

### build_r.R Functions

| Function | Purpose |
|----------|---------|
| `.parse_args(args)` | Parse command-line arguments into flags and keyword args |
| `.replace_flag(variable, value, content)` | Modify install.libs.R flag values |
| `.handle_result(res)` | Convert file.copy() FALSE to error |
| `.run_shell_command(cmd, args, strict)` | Execute shell command with error handling |
| `.replace_pragmas(filepath)` | Remove compiler pragmas from file |

**Sources:** [build_r.R:20-178]()

### install.libs.R Functions

| Function | Purpose |
|----------|---------|
| `.run_shell_command(cmd, args, strict)` | Execute shell command with processx or system() |
| `.generate_vs_makefiles(cmake_args)` | Try multiple Visual Studio versions |

**Sources:** [R-package/src/install.libs.R:28-91]()

### Environment Variables

| Variable | Set By | Purpose |
|----------|--------|---------|
| `R_PACKAGE_SOURCE` | R | Source directory during installation |
| `R_PACKAGE_DIR` | R | Target installation directory |
| `R_ARCH` | R | Architecture suffix (e.g., `/x64`) |
| `SHLIB_EXT` | R | Shared library extension (.so, .dylib, .dll) |
| `WINDOWS` | R | TRUE if building on Windows |

**Sources:** [R-package/src/install.libs.R:19-219]()

---

# Page: Windows Build with Visual Studio

# Windows Build with Visual Studio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [R-package/configure](R-package/configure)
- [R-package/cran-comments.md](R-package/cran-comments.md)
- [R-package/pkgdown/_pkgdown.yml](R-package/pkgdown/_pkgdown.yml)
- [VERSION.txt](VERSION.txt)
- [python-package/pyproject.toml](python-package/pyproject.toml)
- [windows/LightGBM.vcxproj](windows/LightGBM.vcxproj)
- [windows/LightGBM.vcxproj.filters](windows/LightGBM.vcxproj.filters)

</details>



## Purpose and Scope

This document describes how to build LightGBM on Windows using Visual Studio project files. It covers the Visual Studio project structure, available build configurations, compiler settings, and the relationship between the Visual Studio build system and LightGBM's broader build infrastructure.

For building LightGBM on Windows using CMake, see [CMake Configuration](#5.1). For Python package builds on Windows, see [Python Package Build Process](#5.2). For Windows-specific CI testing, see [AppVeyor Windows CI](#6.3).

---

## Visual Studio Project Structure

LightGBM provides a native Visual Studio project file that allows building the C++ core directly within the Visual Studio IDE or via MSBuild command-line tools.

```mermaid
graph TB
    subgraph "Visual Studio Project Files"
        vcxproj["windows/LightGBM.vcxproj<br/>Main Project File"]
        filters["windows/LightGBM.vcxproj.filters<br/>Source Organization"]
    end
    
    subgraph "Source Code"
        include["include/LightGBM/<br/>Public Headers"]
        src_cpp["src/<br/>Implementation Files"]
        src_app["src/application/"]
        src_boosting["src/boosting/"]
        src_io["src/io/"]
        src_metric["src/metric/"]
        src_network["src/network/"]
        src_objective["src/objective/"]
        src_treelearner["src/treelearner/"]
    end
    
    subgraph "External Libraries"
        eigen["external_libs/eigen"]
        fdp["external_libs/fast_double_parser"]
        fmt["external_libs/fmt"]
    end
    
    subgraph "Build Outputs"
        exe["lightgbm.exe<br/>Command-line executable"]
        dll["lib_lightgbm.dll<br/>Shared library"]
    end
    
    vcxproj --> include
    vcxproj --> src_cpp
    src_cpp --> src_app
    src_cpp --> src_boosting
    src_cpp --> src_io
    src_cpp --> src_metric
    src_cpp --> src_network
    src_cpp --> src_objective
    src_cpp --> src_treelearner
    
    vcxproj --> eigen
    vcxproj --> fdp
    vcxproj --> fmt
    
    vcxproj --> exe
    vcxproj --> dll
    
    filters --> vcxproj
```

**Sources:** [windows/LightGBM.vcxproj:1-358](), [windows/LightGBM.vcxproj.filters:1-353]()

---

## Build Configurations

The Visual Studio project defines six build configurations, each targeting different use cases:

| Configuration | Platform | Output Type | Network Backend | Optimization | Target Name |
|--------------|----------|-------------|-----------------|--------------|-------------|
| `Debug` | x64 | Executable | Socket | Disabled | `lightgbm` |
| `Release` | x64 | Executable | Socket | MaxSpeed | `lightgbm` |
| `Debug_DLL` | x64 | DLL | Socket | Disabled | `lib_lightgbm` |
| `DLL` | x64 | DLL | Socket | MaxSpeed | `lib_lightgbm` |
| `Debug_mpi` | x64 | Executable | MPI | Disabled | `lightgbm` |
| `Release_mpi` | x64 | Executable | MPI | MaxSpeed | `lightgbm` |

**Configuration Preprocessor Definitions:**

```mermaid
graph LR
    subgraph "All Configurations"
        common["EIGEN_MPL2_ONLY<br/>EIGEN_DONT_PARALLELIZE<br/>WIN_HAS_INET_PTON"]
    end
    
    subgraph "Debug Configurations"
        debug["USE_DEBUG"]
    end
    
    subgraph "Socket Configurations"
        socket["USE_SOCKET"]
    end
    
    subgraph "MPI Configurations"
        mpi["USE_MPI"]
    end
    
    subgraph "Release Configurations"
        release["_MBCS<br/>_CRT_SECURE_NO_WARNINGS"]
    end
    
    Debug --> common
    Debug --> debug
    Debug --> socket
    
    Release --> common
    Release --> socket
    Release --> release
    
    Debug_DLL --> common
    Debug_DLL --> debug
    Debug_DLL --> socket
    
    DLL --> common
    DLL --> socket
    DLL --> release
    
    Debug_mpi --> common
    Debug_mpi --> debug
    Debug_mpi --> mpi
    
    Release_mpi --> common
    Release_mpi --> mpi
    Release_mpi --> release
```

**Sources:** [windows/LightGBM.vcxproj:3-28](), [windows/LightGBM.vcxproj:102-247]()

---

## Prerequisites

### Required Software

1. **Visual Studio 2017 or later**
   - The project uses Platform Toolset v141 (Visual Studio 2017)
   - Windows SDK 10.0.19041.0 or compatible version
   - C++ desktop development workload

2. **For MPI Configurations:**
   - Microsoft MPI (MS-MPI) SDK and runtime
   - Environment variables `MSMPI_INC` and `MSMPI_LIB64` must be set

3. **Git** (for fetching external libraries):
   ```bash
   git submodule update --init --recursive
   ```

**Sources:** [windows/LightGBM.vcxproj:37-38](), [windows/LightGBM.vcxproj:84-86](), [.appveyor.yml:23]()

---

## External Library Integration

LightGBM's Visual Studio build integrates three header-only external libraries through additional include directories:

```mermaid
graph TB
    subgraph "Project Include Paths"
        default_inc["..\\include<br/>LightGBM public headers"]
    end
    
    subgraph "External Libraries<br/>(AdditionalIncludeDirectories)"
        eigen["..\\external_libs\\eigen<br/>Linear algebra templates"]
        fdp["..\\external_libs\\fast_double_parser\\include<br/>Fast numeric parsing"]
        fmt["..\\external_libs\\fmt\\include<br/>String formatting"]
    end
    
    subgraph "System Includes"
        vc_inc["VC_IncludePath"]
        sdk_inc["WindowsSDK_IncludePath"]
    end
    
    default_inc --> Compilation
    eigen --> Compilation
    fdp --> Compilation
    fmt --> Compilation
    vc_inc --> Compilation
    sdk_inc --> Compilation
```

These libraries are specified in the `<AdditionalIncludeDirectories>` tag for all configurations:

- **Eigen**: Matrix operations and linear algebra (MPL2-only subset used)
- **fast_double_parser**: High-performance string-to-double conversion
- **fmt**: Modern C++ formatting library

**Sources:** [windows/LightGBM.vcxproj:120](), [windows/LightGBM.vcxproj:144](), [windows/LightGBM.vcxproj:189](), [windows/LightGBM.vcxproj:104]()

---

## Compiler Settings

### Debug Configurations

Debug builds (`Debug`, `Debug_DLL`, `Debug_mpi`) use the following settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `<Optimization>` | `Disabled` | No optimization for easier debugging |
| `<InlineFunctionExpansion>` | `Default` | Minimal inlining |
| `<IntrinsicFunctions>` | `false` | No intrinsic replacements |
| `<WholeProgramOptimization>` | `false` | Disabled |
| `<RuntimeLibrary>` | `MultiThreadedDebugDLL` | Debug CRT with DLL linkage |
| `<OpenMPSupport>` | `true` | Enable parallel processing |
| `<WarningLevel>` | `Level4` | Strict warning level |
| `<MultiProcessorCompilation>` | `true` | Parallel compilation |
| `<AdditionalOptions>` | `/utf-8` | UTF-8 source encoding |

**Sources:** [windows/LightGBM.vcxproj:131-146](), [windows/LightGBM.vcxproj:152-167]()

### Release Configurations

Release builds (`Release`, `DLL`, `Release_mpi`) use aggressive optimization:

| Setting | Value | Purpose |
|---------|-------|---------|
| `<Optimization>` | `MaxSpeed` | Maximum speed optimization |
| `<FavorSizeOrSpeed>` | `Speed` | Optimize for execution speed |
| `<InlineFunctionExpansion>` | `AnySuitable` | Aggressive inlining |
| `<IntrinsicFunctions>` | `true` | Replace calls with intrinsics |
| `<OmitFramePointers>` | `true` | Additional register optimization |
| `<FunctionLevelLinking>` | `true` | Enable COMDAT folding |
| `<RuntimeLibrary>` | `MultiThreadedDLL` | Release CRT with DLL linkage |
| `<OpenMPSupport>` | `true` | Enable parallel processing |
| `<MultiProcessorCompilation>` | `true` | Parallel compilation |
| `<AdditionalOptions>` | `/utf-8` | UTF-8 source encoding |

**Sources:** [windows/LightGBM.vcxproj:203-224](), [windows/LightGBM.vcxproj:225-247]()

---

## Source File Organization

The Visual Studio project includes all C++ source and header files organized by functional area:

```mermaid
graph TB
    subgraph "Include Headers (ClInclude)"
        api_h["LightGBM/c_api.h<br/>LightGBM/config.h<br/>LightGBM/dataset.h<br/>etc."]
        utils_h["LightGBM/utils/*.h<br/>Common utilities"]
        impl_h["src/*/*.hpp<br/>Internal headers"]
    end
    
    subgraph "Implementation Files (ClCompile)"
        c_api["src/c_api.cpp<br/>C API implementation"]
        main["src/main.cpp<br/>CLI entry point"]
        app["src/application/*.cpp"]
        boost["src/boosting/*.cpp"]
        io["src/io/*.cpp"]
        metric["src/metric/*.cpp"]
        network["src/network/*.cpp"]
        objective["src/objective/*.cpp"]
        tree["src/treelearner/*.cpp"]
    end
    
    api_h --> Build
    utils_h --> Build
    impl_h --> Build
    
    c_api --> Build
    main --> Build
    app --> Build
    boost --> Build
    io --> Build
    metric --> Build
    network --> Build
    objective --> Build
    tree --> Build
```

The project file lists 316 header files and 354 source files across the following categories:

- **Application**: Entry points and prediction logic
- **Boosting**: GBDT, DART, GOSS, RF implementations
- **I/O**: Dataset loading, parsing, configuration, serialization
- **Metric**: Evaluation metrics (binary, multiclass, ranking, regression)
- **Network**: Socket and MPI communication layers
- **Objective**: Loss functions
- **Tree Learner**: Histogram construction, split finding, parallel tree learning

**Sources:** [windows/LightGBM.vcxproj:248-354](), [windows/LightGBM.vcxproj.filters:1-353]()

---

## Building the Project

### Using Visual Studio IDE

1. **Open the solution:**
   ```
   windows/LightGBM.vcxproj
   ```

2. **Select configuration and platform:**
   - Configuration: `Debug`, `Release`, `Debug_DLL`, `DLL`, `Debug_mpi`, or `Release_mpi`
   - Platform: `x64`

3. **Build the project:**
   - Menu: Build → Build Solution (or press `Ctrl+Shift+B`)

4. **Output location:**
   - Executables: Build directory (configuration-dependent)
   - Target names defined in `<TargetName>` tags

### Using MSBuild Command Line

```bash
# Build Release configuration
msbuild windows\LightGBM.vcxproj /p:Configuration=Release /p:Platform=x64

# Build DLL
msbuild windows\LightGBM.vcxproj /p:Configuration=DLL /p:Platform=x64

# Build MPI version
msbuild windows\LightGBM.vcxproj /p:Configuration=Release_mpi /p:Platform=x64
```

**Sources:** [windows/LightGBM.vcxproj:73-101]()

---

## MPI Configuration

MPI-enabled configurations (`Debug_mpi`, `Release_mpi`) require additional setup:

```mermaid
graph LR
    subgraph "MPI Environment Variables"
        msmpi_inc["MSMPI_INC<br/>MPI header path"]
        msmpi_lib["MSMPI_LIB64<br/>MPI library path"]
    end
    
    subgraph "Project Settings"
        inc_path["IncludePath<br/>$MSMPI_INC"]
        lib_path["LibraryPath<br/>$MSMPI_LIB64"]
        link["AdditionalDependencies<br/>msmpi.lib"]
        define["PreprocessorDefinitions<br/>USE_MPI"]
    end
    
    msmpi_inc --> inc_path
    msmpi_lib --> lib_path
    msmpi_lib --> link
    
    inc_path --> Compilation
    lib_path --> Linking
    link --> Linking
    define --> Compilation
```

**Include Paths for MPI:**
- Header files: `$(MSMPI_INC);..\include;$(VC_IncludePath);$(WindowsSDK_IncludePath)`

**Library Paths for MPI:**
- Libraries: `$(MSMPI_LIB64);$(VC_LibraryPath_x64);$(WindowsSDK_LibraryPath_x64)`

**Additional Dependencies:**
- `msmpi.lib` linked for MPI communication

**Sources:** [windows/LightGBM.vcxproj:83-86](), [windows/LightGBM.vcxproj:93-96](), [windows/LightGBM.vcxproj:107-130](), [windows/LightGBM.vcxproj:173-202]()

---

## DLL vs Executable Builds

The project supports building both as a command-line executable and as a shared library:

| Build Type | Configurations | ConfigurationType | Output |
|------------|---------------|------------------|--------|
| Executable | `Debug`, `Release`, `Debug_mpi`, `Release_mpi` | (default) | `lightgbm.exe` |
| DLL | `Debug_DLL`, `DLL` | `DynamicLibrary` | `lib_lightgbm.dll` |

**Configuration Type Specification:**

```xml
<!-- DLL Configuration -->
<PropertyGroup Condition="'$(Configuration)|$(Platform)'=='DLL|x64'" Label="Configuration">
  <PlatformToolset>v141</PlatformToolset>
  <ConfigurationType>DynamicLibrary</ConfigurationType>
</PropertyGroup>
```

**Target Names:**
- Executable configurations: `<TargetName>lightgbm</TargetName>`
- DLL configurations: `<TargetName>lib_lightgbm</TargetName>`

The DLL builds are used by language bindings (Python, R) to interface with LightGBM's C++ core through the C API defined in [src/c_api.cpp]().

**Sources:** [windows/LightGBM.vcxproj:46-56](), [windows/LightGBM.vcxproj:76-101]()

---

## AppVeyor CI Integration

The Visual Studio project is used by AppVeyor for continuous integration testing on Windows:

```mermaid
graph TB
    subgraph "AppVeyor Configuration"
        yaml[".appveyor.yml<br/>CI Definition"]
        env_msvc["COMPILER: MSVC<br/>TASK: python"]
        env_mingw["COMPILER: MINGW<br/>TASK: python"]
    end
    
    subgraph "Test Script"
        ps1[".ci/test-windows.ps1<br/>PowerShell orchestrator"]
    end
    
    subgraph "Build Artifacts"
        python_wheel["Python wheel<br/>(using MSVC or MinGW)"]
    end
    
    yaml --> env_msvc
    yaml --> env_mingw
    yaml --> ps1
    
    ps1 --> python_wheel
```

**AppVeyor Environment:**
- Image: Visual Studio 2017
- Platform: x64
- Python versions tested: Configurable via `PYTHON_VERSION` environment variable
- Parallel compilation: `CMAKE_BUILD_PARALLEL_LEVEL=4`

**Build Matrix:**
1. **MSVC Compiler**: Uses Visual Studio toolchain
2. **MinGW Compiler**: Uses MinGW-w64 from `C:\mingw-w64\x86_64-8.1.0-posix-seh-rt_v6-rev0`

**Test Execution:**
The PowerShell script `.ci/test-windows.ps1` orchestrates the build and test process, setting up Miniconda and building the Python package.

**Sources:** [.appveyor.yml:1-45]()

---

## Build Output Artifacts

Depending on the configuration, the Visual Studio build produces different artifacts:

| Configuration | Output Binary | Symbol Files | Runtime Library |
|---------------|--------------|--------------|-----------------|
| `Debug` | `lightgbm.exe` | `.pdb` | `msvcr141d.dll` (Multi-threaded Debug DLL) |
| `Release` | `lightgbm.exe` | `.pdb` | `msvcr141.dll` (Multi-threaded DLL) |
| `Debug_DLL` | `lib_lightgbm.dll` + `.lib` | `.pdb` | `msvcr141d.dll` |
| `DLL` | `lib_lightgbm.dll` + `.lib` | `.pdb` | `msvcr141.dll` |
| `Debug_mpi` | `lightgbm.exe` | `.pdb` | `msvcr141d.dll` + `msmpi.dll` |
| `Release_mpi` | `lightgbm.exe` | `.pdb` | `msvcr141.dll` + `msmpi.dll` |

The `.lib` import library file is generated for DLL configurations and is required for linking applications that use `lib_lightgbm.dll`.

**Sources:** [windows/LightGBM.vcxproj:73-101]()

---

## Common Preprocessor Definitions

All configurations share these base preprocessor definitions:

```cpp
// Eigen configuration
EIGEN_MPL2_ONLY          // Use only MPL2-licensed parts of Eigen
EIGEN_DONT_PARALLELIZE   // Disable Eigen's internal parallelization (use OpenMP instead)

// Windows compatibility
WIN_HAS_INET_PTON        // Enable inet_pton function on Windows
```

**Configuration-Specific Definitions:**

```mermaid
graph TB
    subgraph "Debug Builds"
        use_debug["USE_DEBUG<br/>Enable debug logging and assertions"]
    end
    
    subgraph "Socket Builds"
        use_socket["USE_SOCKET<br/>TCP/IP network communication"]
    end
    
    subgraph "MPI Builds"
        use_mpi["USE_MPI<br/>Message Passing Interface"]
    end
    
    subgraph "Release Builds"
        mbcs["_MBCS<br/>Multi-byte character set"]
        crt["_CRT_SECURE_NO_WARNINGS<br/>Suppress CRT security warnings"]
    end
```

These definitions control conditional compilation throughout the codebase, particularly in:
- [src/network/linkers_socket.cpp]() (socket communication)
- [src/network/linkers_mpi.cpp]() (MPI communication)
- Logging and assertion macros in [include/LightGBM/utils/log.h]()

**Sources:** [windows/LightGBM.vcxproj:102-106](), [windows/LightGBM.vcxproj:107-130](), [windows/LightGBM.vcxproj:131-151](), [windows/LightGBM.vcxproj:173-202](), [windows/LightGBM.vcxproj:203-247]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/setup.sh](.ci/setup.sh)
- [.ci/test.sh](.ci/test.sh)
- [.github/workflows/cuda.yml](.github/workflows/cuda.yml)
- [.github/workflows/optional_checks.yml](.github/workflows/optional_checks.yml)
- [.github/workflows/python_package.yml](.github/workflows/python_package.yml)
- [.github/workflows/r_configure.yml](.github/workflows/r_configure.yml)
- [.github/workflows/r_package.yml](.github/workflows/r_package.yml)
- [.github/workflows/r_valgrind.yml](.github/workflows/r_valgrind.yml)
- [.github/workflows/static_analysis.yml](.github/workflows/static_analysis.yml)

</details>



## Purpose and Scope

The CI/CD Pipeline system automates testing, building, and artifact generation for LightGBM across multiple platforms, compilers, and configurations. This page documents the continuous integration infrastructure, test orchestration scripts, and workflow definitions.

For information about the build system itself (CMake configuration, build scripts), see [Build System](#5). For language-specific package structures, see [Python Package](#3) and [R Package](#4).

**Sources:** [.ci/test.sh:1-302](), [.github/workflows/python_package.yml:1-488](), [.github/workflows/r_package.yml:1-365]()

## Architecture Overview

The CI/CD system consists of three layers: CI platforms (GitHub Actions, AppVeyor), orchestration scripts, and build/test targets.

```mermaid
graph TB
    subgraph "CI Platforms"
        GHA["GitHub Actions<br/>Linux/macOS"]
        AppVeyor["AppVeyor<br/>Windows"]
    end
    
    subgraph "Orchestration Scripts"
        setup["setup.sh<br/>Environment & Dependencies"]
        test["test.sh<br/>Task Router & Build Orchestrator"]
        testWindows["test-windows.ps1<br/>Windows Task Router"]
    end
    
    subgraph "Build Scripts"
        buildPython["build-python.sh<br/>Python Package Builder"]
        buildR["build_r.R<br/>R Package Builder"]
        CMake["CMake<br/>C++ Core Build"]
    end
    
    subgraph "Test Suites"
        pytestSuite["pytest<br/>Python Tests"]
        rCmdCheck["R CMD check<br/>R Tests"]
        cppTests["testlightgbm<br/>C++ Unit Tests"]
        sanitizers["Sanitizers<br/>ASAN/UBSAN/Valgrind"]
    end
    
    subgraph "Artifacts"
        wheels["Python Wheels<br/>.whl files"]
        rPkg["R Packages<br/>.tar.gz"]
        libs["Shared Libraries<br/>.so/.dll/.dylib"]
        nuget["NuGet Package<br/>.nupkg"]
    end
    
    GHA --> setup
    AppVeyor --> setup
    setup --> test
    setup --> testWindows
    
    test --> buildPython
    test --> buildR
    test --> CMake
    testWindows --> buildPython
    testWindows --> CMake
    
    buildPython --> pytestSuite
    buildR --> rCmdCheck
    CMake --> cppTests
    CMake --> sanitizers
    
    pytestSuite --> wheels
    rCmdCheck --> rPkg
    CMake --> libs
    libs --> nuget
```

**Sources:** [.ci/test.sh:1-302](), [.ci/setup.sh:1-163](), [.github/workflows/python_package.yml:1-488]()

## CI Script System

### setup.sh - Environment Preparation

The `setup.sh` script installs compilers, dependencies, and CMake on CI runners before tests execute.

**Key Responsibilities:**
- Installs CMake 3.30.0 on Linux [.ci/setup.sh:45-51]()
- Configures Xcode version on macOS [.ci/setup.sh:15-21]()
- Installs compilers: gcc-14, clang, clang-17 [.ci/setup.sh:22-84]()
- Installs task-specific dependencies (MPI, OpenCL, CUDA support) [.ci/setup.sh:94-145]()
- Sets up Miniforge conda environment [.ci/setup.sh:149-162]()

**Environment Variables:**
| Variable | Purpose | Example Values |
|----------|---------|----------------|
| `OS_NAME` | Operating system | `linux`, `macos` |
| `COMPILER` | Compiler toolchain | `gcc`, `clang`, `clang-17` |
| `TASK` | Test task to run | `regular`, `gpu`, `cuda`, `mpi`, `r-package` |
| `IN_UBUNTU_BASE_CONTAINER` | Running in bare Ubuntu container | `true`, `false` |
| `SETUP_CONDA` | Whether to install conda | `true`, `false` |

**Sources:** [.ci/setup.sh:1-163]()

### test.sh - Task Orchestration

The `test.sh` script is the central orchestrator that routes execution to different build and test configurations based on the `TASK` environment variable.

```mermaid
graph TB
    testsh["test.sh<br/>Entry Point"]
    
    subgraph "Task Routing Logic"
        taskCheck{{"TASK value"}}
    end
    
    subgraph "Task Handlers"
        rpackage["r-package task<br/>Delegates to test-r-package.sh"]
        swig["swig task<br/>BUILD_SWIG=ON"]
        cppTests["cpp-tests task<br/>BUILD_CPP_TEST=ON"]
        ifelse["if-else task<br/>C++ Prediction Code Gen"]
        sdist["sdist task<br/>Source Distribution"]
        bdist["bdist task<br/>Binary Wheel"]
        gpu["gpu task<br/>USE_GPU=ON"]
        cuda["cuda task<br/>USE_CUDA=ON"]
        mpi["mpi task<br/>USE_MPI=ON"]
        regular["regular task<br/>Standard Build + Examples"]
    end
    
    subgraph "Build Methods"
        pip["METHOD=pip<br/>pip install with cmake.define"]
        wheel["METHOD=wheel<br/>build-python.sh bdist_wheel"]
        source["METHOD=source<br/>cmake + install --precompile"]
        withSanitizers["METHOD=with-sanitizers<br/>ASAN/UBSAN/Valgrind"]
    end
    
    testsh --> taskCheck
    taskCheck -->|"r-package"| rpackage
    taskCheck -->|"swig"| swig
    taskCheck -->|"cpp-tests"| cppTests
    taskCheck -->|"if-else"| ifelse
    taskCheck -->|"sdist"| sdist
    taskCheck -->|"bdist"| bdist
    taskCheck -->|"gpu"| gpu
    taskCheck -->|"cuda"| cuda
    taskCheck -->|"mpi"| mpi
    taskCheck -->|"regular"| regular
    
    gpu --> pip
    gpu --> wheel
    gpu --> source
    cuda --> pip
    cuda --> wheel
    cuda --> source
    mpi --> pip
    mpi --> wheel
    mpi --> source
    cppTests --> withSanitizers
```

**Task Implementations:**

**`r-package`** [.ci/test.sh:48-50]()
- Delegates to `test-r-package.sh`
- Exits immediately after R package tests complete

**`swig`** [.ci/test.sh:55-67]()
- Builds Java wrapper with `-DUSE_SWIG=ON`
- Checks dynamic dependencies with `objdump` on Linux/gcc
- Produces `lightgbmlib.jar` artifact

**`cpp-tests`** [.ci/test.sh:69-84]()
- Compiles C++ unit tests with `-DBUILD_CPP_TEST=ON -DUSE_DEBUG=ON`
- Optionally enables sanitizers: `-DUSE_SANITIZER=ON -DENABLED_SANITIZERS=$SANITIZERS`
- Executes `./testlightgbm` binary

**`if-else`** [.ci/test.sh:90-102]()
- Converts GBDT model to C++ if-else prediction code
- Tests that generated code produces identical predictions
- Uses `convert_model_language=cpp` parameter

**`sdist`** [.ci/test.sh:126-134]()
- Creates source distribution: `build-python.sh sdist`
- Validates distribution with `check-python-dists.sh`
- Installs from tarball: `pip install "./dist/lightgbm-${LGB_VER}.tar.gz"`
- Runs pytest on installed package

**`bdist`** [.ci/test.sh:135-182]()
- Creates binary wheel: `build-python.sh bdist_wheel`
- On Linux: repairs wheel with `auditwheel` to set manylinux tags [.ci/test.sh:146-175]()
- Excludes `libgomp.so` from vendoring to prevent OpenMP conflicts [.ci/test.sh:153-154]()
- Sets `LIGHTGBM_TEST_DUAL_CPU_GPU=1` on Linux to test both CPU and GPU modes [.ci/test.sh:177]()

**`gpu`** [.ci/test.sh:184-205]()
- Modifies config.h to set `device_type = "gpu"` [.ci/test.sh:185-186]()
- Supports three methods: `pip`, `wheel`, `source`
- `pip`: installs from sdist with `--config-settings=cmake.define.USE_GPU=ON`
- `wheel`: builds wheel with `--gpu` flag
- `source`: builds with `cmake -DUSE_GPU=ON`

**`cuda`** [.ci/test.sh:206-230]()
- Modifies config.h to set `device_type = "cuda"` [.ci/test.sh:207-208]()
- Sets `gpu_use_dp = true` for exact CI test results [.ci/test.sh:210-211]()
- Supports same three methods as `gpu` with `USE_CUDA` instead

**`mpi`** [.ci/test.sh:231-250]()
- Builds with MPI support for distributed training
- Supports three methods: `pip`, `wheel`, `source`

**`regular`** [.ci/test.sh:260-301]()
- Standard CPU build with all features
- Runs all Python examples in `examples/python-guide/` [.ci/test.sh:283]()
- Executes Jupyter notebooks [.ci/test.sh:286]()
- Tests that package imports work without optional dependencies [.ci/test.sh:289-300]()

**Environment Variables:**

| Variable | Purpose | Set By |
|----------|---------|--------|
| `BUILD_DIRECTORY` | Repository root path | GitHub Actions |
| `BUILD_ARTIFACTSTAGINGDIRECTORY` | Artifact output directory | GitHub Actions |
| `TASK` | Task identifier | Workflow matrix |
| `METHOD` | Build method for gpu/cuda/mpi | Workflow matrix |
| `COMPILER` | Compiler name | Workflow matrix |
| `OS_NAME` | Platform name | Workflow/script |
| `PYTHON_VERSION` | Python version | Workflow matrix |
| `PRODUCES_ARTIFACTS` | Whether to copy artifacts | Workflow matrix |
| `SANITIZERS` | Which sanitizers to enable | Workflow matrix |
| `CONDA_ENV` | Conda environment name | Script [.ci/test.sh:6]() |
| `MACOSX_DEPLOYMENT_TARGET` | macOS minimum version | Script [.ci/test.sh:43-46]() |

**Sources:** [.ci/test.sh:1-302]()

## GitHub Actions Workflows

### Python Package Workflow

The `python_package.yml` workflow tests Python package builds across platforms, compilers, and Python versions.

**Workflow Structure:**

```mermaid
graph TB
    subgraph "Jobs"
        aarch64["test-linux-aarch64<br/>ARM64 wheel build"]
        test["test<br/>Main test matrix"]
        nuget["create-nuget<br/>NuGet package"]
        latest["test-latest-versions<br/>Latest dependencies"]
        oldest["test-old-versions<br/>Oldest dependencies"]
        success["all-python-package-jobs-successful<br/>Status aggregator"]
    end
    
    subgraph "Test Matrix Dimensions"
        os["OS: ubuntu/macos/windows"]
        task["Task: regular/sdist/bdist/gpu/cuda/mpi"]
        compiler["Compiler: gcc/clang/clang-17/MSVC"]
        python["Python: 3.9-3.13"]
        method["Method: pip/wheel/source"]
    end
    
    aarch64 --> success
    test --> success
    test --> nuget
    latest --> success
    oldest --> success
```

**Key Test Configurations:**

| OS | Task | Compiler | Python | Container | Purpose |
|----|------|----------|--------|-----------|---------|
| ubuntu22.04 | regular | clang-17 | 3.13 | ubuntu:22.04 | Standard CPU build |
| ubuntu22.04 | sdist | clang-17 | 3.13 | ubuntu:22.04 | Source distribution |
| ubuntu22.04-with-gpu | bdist | clang-17 | 3.11 | cuda:12.9.1 | GPU wheel on real GPU |
| ubuntu22.04-with-gpu | gpu | clang-17 | 3.12 | cuda:12.9.1 | GPU source build |
| manylinux_2_28 | gpu | gcc | 3.13 | manylinux image | GPU build (CPU-only test) |
| manylinux_2_28 | mpi | gcc | 3.10 | manylinux image | MPI source build |
| ubuntu22.04 | mpi | clang-17 | 3.13/3.12/3.10 | ubuntu:22.04 | MPI all methods |
| macos-15-intel | mpi | gcc | 3.12/3.13/3.10 | none | MPI all methods |
| macos-15-intel | bdist | clang | 3.13 | none | macOS AMD64 wheel |
| macos-14 | bdist | clang | 3.11 | none | macOS ARM64 wheel |
| windows-2022 | bdist | MSVC | 3.13 | none | Windows wheel |
| windows-2022 | regular | MSVC | 3.11 | none | Windows CLI + lib |

**Artifact Production:**

The workflow produces artifacts when `produces-artifacts: 'true'` [.github/workflows/python_package.yml:218-277]():

- **macOS wheels:** `lightgbm-{ver}-py3-none-macosx_{arch}.whl`
- **Linux wheels:** `lightgbm-{ver}-py3-none-manylinux_2_27_x86_64.whl` (AMD64) [.ci/test.sh:174]()
- **Linux wheels:** `lightgbm-{ver}-py3-none-manylinux2014_aarch64.whl` (ARM64)
- **Windows wheel:** `lightgbm-{ver}-py3-none-win_amd64.whl`
- **Source distribution:** `lightgbm-{ver}.tar.gz`
- **Shared libraries:** `lib_lightgbm.so/dylib/dll`

**Wheel Repair Process (Linux):**

Linux wheels are processed through `auditwheel repair` to ensure manylinux compatibility [.ci/test.sh:146-174]():

1. Build wheel with `build-python.sh bdist_wheel --integrated-opencl`
2. Check GLIBC version with `auditwheel show`
3. Repair wheel: `auditwheel repair --exclude 'libgomp.so*' --lib-sdir '' --wheel-dir dist-fixed/`
4. Verify platform tag matches expected manylinux version

**NuGet Package Job:**

The `create-nuget` job [.github/workflows/python_package.yml:370-410]():
1. Downloads all platform-specific `lib_lightgbm` artifacts
2. Runs `create-nuget.py` to organize files
3. Builds `.nupkg` with `nuget pack .ci/nuget/LightGBM.nuspec`

**Dependency Testing:**

- **Latest versions:** Tests with newest available package versions [.github/workflows/python_package.yml:412-439]()
- **Oldest versions:** Tests with minimum supported versions (Python 3.9) [.github/workflows/python_package.yml:440-474]()

**Sources:** [.github/workflows/python_package.yml:1-488](), [.ci/test.sh:126-301]()

### R Package Workflow

The `r_package.yml` workflow tests R package builds with multiple compilers and build types.

**Job Structure:**

```mermaid
graph TB
    subgraph "Main Test Job"
        test["test<br/>Matrix across OS/compiler/build-type"]
    end
    
    subgraph "Sanitizer Jobs"
        san["test-r-sanitizers<br/>gcc ASAN/UBSAN"]
        csan["test-r-sanitizers<br/>clang ASAN/UBSAN"]
    end
    
    subgraph "Extra Checks"
        clang16["clang16"]
        clang17["clang17"]
        clang18["clang18"]
        clang19["clang19"]
        clang20["clang20"]
        gcc14["gcc14"]
        intel["intel"]
        rchk["rchk"]
    end
    
    subgraph "Build Types"
        cmake["cmake<br/>Standard CMake build"]
        cran["cran<br/>CRAN submission build"]
    end
    
    test --> cmake
    test --> cran
    san -.-> extraChecks
    csan -.-> extraChecks
    clang16 -.-> extraChecks
    clang17 -.-> extraChecks
```

**Test Matrix:**

| OS | Compiler | R Version | Build Type | Container | Special |
|----|----------|-----------|------------|-----------|---------|
| ubuntu22.04 | gcc | 4.3 | cmake | ubuntu:22.04 | Standard |
| ubuntu22.04 | clang | 4.3 | cmake | ubuntu:22.04 | Standard |
| macos-15-intel | gcc | 4.3 | cmake | none | Standard |
| macos-15-intel | clang | 4.3 | cmake | none | Standard |
| windows-latest | MINGW | 4.3 | cmake | none | MSYS toolchain |
| windows-2022 | MSVC | 4.3 | cmake | none | Visual Studio |
| ubuntu22.04 | gcc | 4.3 | cran | ubuntu:22.04 | Produces artifact |
| macos-15-intel | clang | 4.3 | cran | none | Standard |
| macos-14 | clang | 4.3 | cran | none | ARM64 |

**Build Type Differences:**

**CMake build:**
- Uses standard CMake workflow
- Compiles with full feature set
- Tests with `R CMD check`

**CRAN build:**
- Uses `build-cran-package.sh` script
- Creates CRAN-compliant package structure
- Strips unnecessary files
- Single artifact: `lightgbm_*.tar.gz` [.github/workflows/r_package.yml:123-124]()

**Sanitizer Testing:**

The `test-r-sanitizers` job [.github/workflows/r_package.yml:219-255]() runs with specialized R-devel builds:
- Container: `wch1/r-debug` (contains R-devel with sanitizers)
- gcc sanitizers: `RDscriptsan` and `RDsan`
- clang sanitizers: `RDscriptcsan` and `RDcsan`
- Installs dependencies with `.ci/install-r-deps.R`
- Builds with `build-cran-package.sh --r-executable=RD{san|csan}`
- Runs tests with sanitizer-enabled R

**Extra Compiler Checks:**

The `test-r-extra-checks` job [.github/workflows/r_package.yml:256-355]() tests against multiple compiler versions:
- Uses R-hub containers: `ghcr.io/r-hub/containers/{image}:latest`
- Tests clang 16-20, gcc 14, Intel compiler
- Special `rchk` check for memory safety using `r-check` tool [.github/workflows/r_package.yml:317-333]()

**Environment Variables:**

| Variable | Purpose | Value |
|----------|---------|-------|
| `BUILD_ARTIFACTSTAGINGDIRECTORY` | Artifact directory | `${{ github.workspace }}/artifacts` |
| `CMAKE_BUILD_PARALLEL_LEVEL` | Parallel compilation | `4` |
| `DEBIAN_FRONTEND` | Non-interactive apt | `noninteractive` |
| `DSYMUTIL_REPRODUCER_PATH` | Suppress dsymutil artifacts | `/dev/null` |
| `MAKEFLAGS` | Parallel make | `-j4` |
| `_R_CHECK_SYSTEM_CLOCK_` | Ignore clock check | `0` |
| `_R_CHECK_CRAN_INCOMING_REMOTE_` | Skip submission check | `0` |
| `_R_CHECK_PKG_SIZES_THRESHOLD_` | Size limit in MB | `100` |

**Sources:** [.github/workflows/r_package.yml:1-365]()

### CUDA Workflow

The `cuda.yml` workflow tests CUDA builds on GPU-enabled runners.

**Configuration:**

```mermaid
graph LR
    subgraph "Test Matrix"
        wheel["METHOD=wheel<br/>gcc, Python 3.11<br/>CUDA 12.8.0"]
        source["METHOD=source<br/>gcc, Python 3.13<br/>CUDA 12.2.2"]
        pip["METHOD=pip<br/>clang, Python 3.12<br/>CUDA 11.8.0"]
    end
    
    subgraph "Runner Configuration"
        runner["runs-on: LightGBM-GPU<br/>Self-hosted GPU runner"]
        container["nvcr.io/nvidia/cuda:{version}-devel-ubuntu{22.04|20.04}"]
        gpuOptions["--gpus all<br/>GPU access"]
    end
    
    wheel --> runner
    source --> runner
    pip --> runner
    runner --> container
    container --> gpuOptions
```

**Test Configurations:**

| Method | Compiler | Python | CUDA | Linux | Task |
|--------|----------|--------|------|-------|------|
| wheel | gcc | 3.11 | 12.8.0 | ubuntu22.04 | cuda |
| source | gcc | 3.13 | 12.2.2 | ubuntu22.04 | cuda |
| pip | clang | 3.12 | 11.8.0 | ubuntu20.04 | cuda |

**Key Features:**

- Runs on `LightGBM-GPU` self-hosted runner with NVIDIA GPUs [.github/workflows/cuda.yml:24]()
- Uses official NVIDIA CUDA development containers [.github/workflows/cuda.yml:26]()
- Sets `--gpus all` option for GPU access [.github/workflows/cuda.yml:37]()
- Checks GPU with `nvidia-smi` before testing [.github/workflows/cuda.yml:86]()
- Environment variable `TASK=cuda` triggers CUDA-specific build in test.sh [.github/workflows/cuda.yml:35]()

**Sources:** [.github/workflows/cuda.yml:1-100]()

### Static Analysis Workflow

The `static_analysis.yml` workflow performs non-functional checks on code quality and documentation.

**Jobs:**

```mermaid
graph TB
    subgraph "Static Analysis Jobs"
        lint["lint<br/>Code style checks"]
        checkDocs["check-docs<br/>Python/C++ docs"]
        rCheckDocs["r-check-docs<br/>R documentation"]
    end
    
    subgraph "Lint Tools"
        ruff["ruff<br/>Python linter"]
        mypy["mypy<br/>Type checker"]
        cpplint["C++ style checks"]
    end
    
    subgraph "Documentation Tools"
        sphinx["Sphinx<br/>Python docs"]
        doxygen["Doxygen<br/>C++ docs"]
        roxygen2["roxygen2<br/>R docs"]
    end
    
    lint --> ruff
    lint --> mypy
    lint --> cpplint
    checkDocs --> sphinx
    checkDocs --> doxygen
    rCheckDocs --> roxygen2
```

**Lint Job** [.github/workflows/static_analysis.yml:24-42]():
- Runs `.ci/lint-all.sh` script
- Checks Python code with `ruff` and `mypy`
- Checks C++ code style
- No compilation required

**Check-Docs Job** [.github/workflows/static_analysis.yml:43-61]():
- Runs `.ci/build-docs.sh` script
- Builds Sphinx documentation for Python
- Builds Doxygen documentation for C++
- Validates links and formatting

**R-Check-Docs Job** [.github/workflows/static_analysis.yml:62-98]():
- Container: `rocker/verse` (R + LaTeX + pandoc)
- Installs R build dependencies with `.ci/install-r-deps.R --build --include=roxygen2`
- Builds CRAN package with `build-cran-package.sh`
- Regenerates documentation with `roxygen2::roxygenize()`
- Fails if documentation changed (indicates uncommitted changes) [.github/workflows/static_analysis.yml:87-98]()

**Sources:** [.github/workflows/static_analysis.yml:1-108]()

### Valgrind and Optional Checks

**R Valgrind Workflow** [.github/workflows/r_valgrind.yml:1-99]():

This is a manually-triggered workflow for memory leak detection:
- Trigger: `workflow_dispatch` with PR branch and number as inputs
- Container: `wch1/r-debug` (R with Valgrind)
- Runtime: Up to 6 hours [.github/workflows/r_valgrind.yml:42]()
- Runs `.ci/test-r-package-valgrind.sh`
- Reports status back to PR via GitHub CLI
- Re-triggers `optional_checks.yml` workflow after completion

**Optional Checks Workflow** [.github/workflows/optional_checks.yml:1-31]():

Monitors completion of manually-triggered workflows:
- Runs on every PR
- Checks status of `r_valgrind.yml` workflow for current branch
- Uses `.ci/check-workflow-status.sh` to verify completion
- Blocks PR merge if Valgrind tests haven't completed

**R Configure Workflow** [.github/workflows/r_configure.yml:1-62]():

Auto-generates R package configure script:
- Trigger: `workflow_dispatch` with target branch
- Runs `R-package/recreate-configure.sh`
- Commits and pushes updated `R-package/configure` file
- Used when Autoconf configuration needs regeneration

**Sources:** [.github/workflows/r_valgrind.yml:1-99](), [.github/workflows/optional_checks.yml:1-31](), [.github/workflows/r_configure.yml:1-62]()

## Build Configurations and Tasks

### Task Classification

Tasks are classified by their primary purpose:

```mermaid
graph TB
    subgraph "Package Build Tasks"
        sdist["sdist<br/>Python source distribution"]
        bdist["bdist<br/>Python binary wheel"]
        rpkg["r-package<br/>R package"]
    end
    
    subgraph "Feature-Specific Tasks"
        gpu["gpu<br/>OpenCL GPU support"]
        cuda["cuda<br/>NVIDIA CUDA support"]
        mpi["mpi<br/>MPI distributed training"]
        swig["swig<br/>Java binding"]
    end
    
    subgraph "Testing Tasks"
        regular["regular<br/>Standard CPU build + examples"]
        cppTests["cpp-tests<br/>C++ unit tests"]
        ifelse["if-else<br/>C++ code generation"]
    end
```

**Sources:** [.ci/test.sh:48-301]()

### Build Method Matrix

For tasks supporting multiple build methods (gpu, cuda, mpi):

| Method | Installation Command | Configuration |
|--------|---------------------|---------------|
| `pip` | `pip install --config-settings=cmake.define.USE_{FEATURE}=ON ./dist/*.tar.gz` | CMake define via pip config |
| `wheel` | `build-python.sh bdist_wheel --{feature}` | Pre-built wheel with feature |
| `source` | `cmake -DUSE_{FEATURE}=ON && build-python.sh install --precompile` | Manual CMake + install |

**GPU Task Methods** [.ci/test.sh:184-205]():
- `pip`: Source install with `--config-settings=cmake.define.USE_GPU=ON` [.ci/test.sh:190-194]()
- `wheel`: Wheel build with `--gpu` flag [.ci/test.sh:197-202]()
- `source`: CMake build with `-DUSE_GPU=ON` [.ci/test.sh:203-205]()

**CUDA Task Methods** [.ci/test.sh:206-230]():
- `pip`: Source install with `--config-settings=cmake.define.USE_CUDA=ON` [.ci/test.sh:215-220]()
- `wheel`: Wheel build with `--cuda` flag [.ci/test.sh:222-227]()
- `source`: CMake build with `-DUSE_CUDA=ON` [.ci/test.sh:228-230]()

**MPI Task Methods** [.ci/test.sh:231-250]():
- `pip`: Source install with `--config-settings=cmake.define.USE_MPI=ON` [.ci/test.sh:235-241]()
- `wheel`: Wheel build with `--mpi` flag [.ci/test.sh:242-247]()
- `source`: CMake build with `-DUSE_MPI=ON -DUSE_DEBUG=ON` [.ci/test.sh:248-250]()

**Sources:** [.ci/test.sh:184-250]()

### Platform and Compiler Matrix

**Linux Platforms:**

| Container | Purpose | Python | Usage |
|-----------|---------|--------|-------|
| `ubuntu:22.04` | Base Ubuntu | System | Clean environment tests |
| `manylinux_2_28_x86_64` | Wheel building | 3.9-3.13 | AMD64 wheels |
| `manylinux2014_aarch64` | Wheel building | 3.13 | ARM64 wheels |
| `nvcr.io/nvidia/cuda:*` | CUDA development | 3.11-3.13 | GPU/CUDA builds |
| `wch1/r-debug` | R sanitizers | R-devel | ASAN/UBSAN testing |
| `ghcr.io/r-hub/containers/*` | R compilers | R-devel | Extra compiler checks |

**Compiler Configurations:**

| Platform | Compiler Options | Selection Logic |
|----------|------------------|-----------------|
| macOS | gcc-14, clang | Xcode 15.0/16.0 based on OS version [.ci/setup.sh:15-26]() |
| Linux | gcc, clang, clang-17 | Installed via apt/yum [.ci/setup.sh:70-84]() |
| Windows | MSVC, MINGW | MSYS or Visual Studio toolchain |

**Compiler Setup (test.sh)** [.ci/test.sh:19-28]():
```
if [[ $OS_NAME == "macos" ]] && [[ $COMPILER == "gcc" ]]; then
    export CXX=g++-14
    export CC=gcc-14
elif [[ $OS_NAME == "linux" ]] && [[ $COMPILER == "clang" ]]; then
    export CXX=clang++
    export CC=clang
elif [[ $OS_NAME == "linux" ]] && [[ $COMPILER == "clang-17" ]]; then
    export CXX=clang++-17
    export CC=clang-17
fi
```

**macOS Deployment Targets** [.ci/test.sh:42-46]():
- x86_64: `MACOSX_DEPLOYMENT_TARGET=10.15`
- ARM64: `MACOSX_DEPLOYMENT_TARGET=12.0`

**Sources:** [.ci/test.sh:19-46](), [.ci/setup.sh:12-145](), [.github/workflows/python_package.yml:113-277]()

## Artifact Generation and Collection

### Artifact Types and Locations

```mermaid
graph TB
    subgraph "Build Jobs"
        pythonBuild["Python Package Build Jobs"]
        rBuild["R Package Build Jobs"]
        cudaBuild["CUDA Build Jobs"]
    end
    
    subgraph "Artifact Staging"
        staging["BUILD_ARTIFACTSTAGINGDIRECTORY<br/>Temporary collection directory"]
    end
    
    subgraph "Uploaded Artifacts"
        pyWheels["Python Wheels<br/>platform-specific .whl"]
        pySdist["Source Distribution<br/>lightgbm-{ver}.tar.gz"]
        libs["Shared Libraries<br/>lib_lightgbm.{so,dll,dylib}"]
        rPkg["R CRAN Package<br/>lightgbm_*.tar.gz"]
        nuget["NuGet Package<br/>LightGBM.{ver}.nupkg"]
        swig["SWIG JAR<br/>lightgbmlib_{os}.jar"]
    end
    
    pythonBuild --> staging
    rBuild --> staging
    cudaBuild --> staging
    
    staging --> pyWheels
    staging --> pySdist
    staging --> libs
    staging --> rPkg
    staging --> swig
    libs --> nuget
```

**Artifact Collection Logic:**

Jobs set `produces-artifacts: 'true'` to enable artifact collection [.github/workflows/python_package.yml:218]():

```yaml
- os: macos-15-intel
  task: bdist
  compiler: clang
  method: wheel
  produces-artifacts: 'true'
  artifact-name: 'macosx-amd64-wheel'
  python_version: '3.13'
```

The `test.sh` script copies files when `PRODUCES_ARTIFACTS=true`:

**Python Wheels (bdist)** [.ci/test.sh:139-175]():
- macOS: `cp "$(echo "dist/lightgbm-${LGB_VER}-py3-none-macosx"*.whl)" "${BUILD_ARTIFACTSTAGINGDIRECTORY}"`
- Linux: `cp "dist/lightgbm-${LGB_VER}-py3-none-${PLATFORM}.whl" "${BUILD_ARTIFACTSTAGINGDIRECTORY}"`

**Source Distribution (sdist)** [.ci/test.sh:130-131]():
- `cp "./dist/lightgbm-${LGB_VER}.tar.gz" "${BUILD_ARTIFACTSTAGINGDIRECTORY}"`

**Shared Libraries (regular)** [.ci/test.sh:261-270]():
- macOS: `cp ./lib_lightgbm.dylib "${BUILD_ARTIFACTSTAGINGDIRECTORY}/lib_lightgbm.dylib"`
- Linux: `cp ./lib_lightgbm.so "${BUILD_ARTIFACTSTAGINGDIRECTORY}/lib_lightgbm.so"`

**SWIG JAR (swig)** [.ci/test.sh:63-65]():
- `cp ./build/lightgbmlib.jar "${BUILD_ARTIFACTSTAGINGDIRECTORY}/lightgbmlib_${OS_NAME}.jar"`

**R CRAN Package** [.github/workflows/r_package.yml:212-218]():
- `cp "${BUILD_ARTIFACTSTAGINGDIRECTORY}"/*.tar.gz`
- Only produced by `build_type: cran` with `produces-artifacts: 'true'`

**Artifact Upload Action:**

All workflows use `actions/upload-artifact@v7` [.github/workflows/python_package.yml:357-369]():

```yaml
- name: Upload artifacts
  if: ${{ matrix.produces-artifacts == 'true' }}
  uses: actions/upload-artifact@v7
  with:
    name: ${{ matrix.artifact-name }}
    path: |
      artifacts/*.dll
      artifacts/*.dylib
      artifacts/*.exe
      artifacts/*.so
      artifacts/*.tar.gz
      artifacts/*.whl
    if-no-files-found: error
```

**NuGet Package Creation:**

The `create-nuget` job [.github/workflows/python_package.yml:370-410]():
1. Depends on `test` job completion
2. Downloads all platform-specific library artifacts with pattern `*amd64*-liblightgbm`
3. Runs `python .ci/create-nuget.py` to organize files
4. Executes `nuget pack .ci/nuget/LightGBM.nuspec`
5. Uploads resulting `.nupkg` file

**Sources:** [.ci/test.sh:63-270](), [.github/workflows/python_package.yml:212-410](), [.github/workflows/r_package.yml:212-218]()

## Test Execution Flow

### Conda Environment Setup

All Python-based tasks create a conda environment before testing:

```mermaid
graph TB
    condaReq["Determine requirements file"]
    condaReq --> py39Check{{"Python 3.9?"}}
    py39Check -->|"Yes"| useCore39["Use .ci/conda-envs/ci-core-py39.txt"]
    py39Check -->|"No"| useCore["Use .ci/conda-envs/ci-core.txt"]
    
    useCore39 --> condaCreate["conda create -y -n test-env<br/>--file {requirements}<br/>python={version}"]
    useCore --> condaCreate
    
    condaCreate --> condaList["conda list -n test-env<br/>Print environment"]
    condaList --> activate["source activate test-env"]
```

**Environment Creation** [.ci/test.sh:104-122]():
```bash
if [[ $PYTHON_VERSION == "3.9" ]]; then
    CONDA_REQUIREMENT_FILE="${BUILD_DIRECTORY}/.ci/conda-envs/ci-core-py39.txt"
else
    CONDA_REQUIREMENT_FILE="${BUILD_DIRECTORY}/.ci/conda-envs/ci-core.txt"
fi

conda create \
    -y \
    -n "${CONDA_ENV}" \
    --file "${CONDA_REQUIREMENT_FILE}" \
    "${CONDA_PYTHON_REQUIREMENT}" \
|| exit 1
```

**Sources:** [.ci/test.sh:104-122]()

### Test Suite Execution

**Python Tests:**

All Python tasks except `cpp-tests`, `if-else`, and `swig` run pytest:
- Main test suite: `pytest ./tests` [.ci/test.sh:258]()
- Package-only tests: `pytest ./tests/python_package_test` [.ci/test.sh:133]()

**R Tests:**

R package testing is handled by separate scripts:
- Standard tests: `test-r-package.sh` [.ci/test.sh:49]()
- Valgrind tests: `test-r-package-valgrind.sh` [.github/workflows/r_valgrind.yml:78]()
- Sanitizer tests: Explicit `RDscript{san,csan} testthat.R` [.github/workflows/r_package.yml:253]()

**C++ Tests:**

C++ unit tests run via compiled binary [.ci/test.sh:82]():
```bash
./testlightgbm || exit 1
```

**Example Validation (regular task):**

The regular task runs all Python examples and notebooks [.ci/test.sh:272-286]():
1. Modifies `plot_example.py` to disable interactive plotting
2. Installs additional dependencies: h5py, ipywidgets, notebook
3. Runs all `.py` files: `for f in *.py **/*.py; do python "${f}"; done`
4. Executes notebooks: `jupyter nbconvert --ExecutePreprocessor.timeout=180 --execute`

**Import-Only Test:**

The regular task verifies package works without optional dependencies [.ci/test.sh:289-300]():
```bash
conda uninstall -n $CONDA_ENV --force --yes \
    cffi \
    dask \
    distributed \
    joblib \
    matplotlib-base \
    pandas \
    psutil \
    pyarrow \
    python-graphviz \
    scikit-learn || exit 1
python -c "import lightgbm" || exit 1
```

**Sources:** [.ci/test.sh:133-300](), [.github/workflows/r_package.yml:242-255]()

### Dynamic Dependency Checking

Linux builds with gcc check shared library dependencies to prevent unintended symbols [.ci/test.sh:59-61](), [.ci/test.sh:266-267]():

```bash
objdump -T ./lib_lightgbm.so > ./objdump.log || exit 1
./.ci/check-dynamic-dependencies.sh ./objdump.log || exit 1
```

This ensures the library doesn't link against unexpected system libraries that might not be available on user systems.

**Sources:** [.ci/test.sh:59-67](), [.ci/test.sh:260-270]()

## Workflow Orchestration Patterns

### Job Dependencies

**Python Package Workflow:**
```mermaid
graph LR
    test["test<br/>Main matrix"] --> nuget["create-nuget<br/>Assembles libs"]
    aarch64["test-linux-aarch64"] --> success
    test --> success["all-python-package-jobs-successful"]
    latest["test-latest-versions"] --> success
    oldest["test-old-versions"] --> success
```

**Sources:** [.github/workflows/python_package.yml:370-487]()

### Concurrency Control

All workflows use automatic cancellation of in-progress builds [.github/workflows/python_package.yml:12-14]():

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

This prevents redundant builds when new commits are pushed to a PR.

**Sources:** [.github/workflows/python_package.yml:12-14](), [.github/workflows/r_package.yml:12-14]()

### Matrix Strategy

Workflows use `fail-fast: false` to continue testing other configurations even if one fails [.github/workflows/python_package.yml:88]():

```yaml
strategy:
  fail-fast: false
  matrix:
    include:
      - os: macos-15-intel
        task: regular
        compiler: gcc
        python_version: '3.11'
      # ... more configurations
```

**Sources:** [.github/workflows/python_package.yml:87-277](), [.github/workflows/r_package.yml:58-137]()

---

# Page: CI Script System

# CI Script System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/setup.sh](.ci/setup.sh)
- [.ci/test.sh](.ci/test.sh)

</details>



## Purpose and Scope

The CI Script System is the orchestration layer that coordinates builds, tests, and artifact generation across multiple platforms, compilers, and build configurations. This system consists primarily of two shell scripts in the `.ci/` directory that are invoked by CI platforms (GitHub Actions, AppVeyor) to execute build and test tasks.

This page documents the architecture and operation of the shell-based orchestration scripts. For information about the CI platform configurations themselves, see [GitHub Actions Workflows](#6.2) and [AppVeyor Windows CI](#6.3). For build system internals (CMake, Python package building, R package building), see [Build System](#5).

**Sources:** [.ci/test.sh:1-302](), [.ci/setup.sh:1-163]()

## System Overview

The CI Script System implements a task-based routing architecture where a single entry point script (`test.sh`) dispatches to different build and test workflows based on environment variables. The system is designed to handle the complexity of LightGBM's multi-language, multi-platform, multi-configuration build matrix through shared infrastructure and conditional execution paths.

### Core Components

| Component | File | Purpose | Lines of Code |
|-----------|------|---------|---------------|
| Test Orchestrator | `.ci/test.sh` | Main task router and build executor | 302 |
| Environment Setup | `.ci/setup.sh` | Platform preparation and dependency installation | 163 |

**Sources:** [.ci/test.sh:1-302](), [.ci/setup.sh:1-163]()

## Environment Setup System

### Setup Script Architecture

The `setup.sh` script prepares the build environment by installing compilers, build tools, and task-specific dependencies. It handles three primary platforms: macOS, Linux (Ubuntu-based), and Linux (manylinux-based).

```mermaid
graph TB
    Start["setup.sh Entry Point"]
    
    DetectPlatform["Detect Platform<br/>(OS_NAME, ARCH)"]
    
    MacOS["macOS Setup"]
    Linux["Linux Setup"]
    
    XcodeSelect["Select Xcode Version<br/>(15.0 or 16.0)"]
    InstallMacOSDeps["Install Dependencies<br/>(libomp, gcc@14, open-mpi, swig)"]
    
    InstallCMake["Install CMake 3.30.0<br/>(from GitHub releases)"]
    UbuntuSetup["Ubuntu Container Setup"]
    ManylinuxSetup["Manylinux Setup"]
    
    BasePackages["Install Base Packages<br/>(build-essential, git, curl)"]
    CompilerInstall["Install Compiler<br/>(clang, clang-17, gcc)"]
    TaskDeps["Install Task Dependencies<br/>(MPI, OpenCL, CUDA, SWIG)"]
    
    CondaSetup["Conda Setup<br/>(miniforge installation)"]
    
    Start --> DetectPlatform
    DetectPlatform --> MacOS
    DetectPlatform --> Linux
    
    MacOS --> XcodeSelect
    XcodeSelect --> InstallMacOSDeps
    
    Linux --> InstallCMake
    InstallCMake --> UbuntuSetup
    InstallCMake --> ManylinuxSetup
    
    UbuntuSetup --> BasePackages
    BasePackages --> CompilerInstall
    CompilerInstall --> TaskDeps
    
    ManylinuxSetup --> TaskDeps
    
    InstallMacOSDeps --> CondaSetup
    TaskDeps --> CondaSetup
```

**Sources:** [.ci/setup.sh:1-163]()

### Platform-Specific Setup

#### macOS Setup

On macOS, the script configures Xcode and installs compiler toolchains via Homebrew:

- **Xcode Selection**: Selects Xcode 15.0 or 16.0 based on macOS version ([.ci/setup.sh:15-21]())
- **Compiler Installation**: Installs `libomp` for Clang or `gcc@14` for GCC ([.ci/setup.sh:22-26]())
- **Task Dependencies**: Conditionally installs `open-mpi` and `swig` ([.ci/setup.sh:27-32]())

#### Linux Setup (Ubuntu)

For Ubuntu-based containers (`IN_UBUNTU_BASE_CONTAINER=true`):

- **CMake Installation**: Downloads and installs CMake 3.30.0 from GitHub releases ([.ci/setup.sh:45-51]())
- **Base System**: Installs build tools, Git, locales ([.ci/setup.sh:58-69]())
- **Compiler Selection**: 
  - Standard Clang from Ubuntu repos ([.ci/setup.sh:70-73]())
  - Clang-17 from LLVM apt repository ([.ci/setup.sh:74-84]())
- **Locale Configuration**: Sets `LANG=en_US.UTF-8` ([.ci/setup.sh:86-88]())

#### Linux Setup (Manylinux)

For manylinux container builds (detected by `yum` availability):

- Uses `yum` package manager instead of `apt` ([.ci/setup.sh:40-44]())
- Installs manylinux-compatible packages for MPI and OpenCL ([.ci/setup.sh:100-121]())

#### Task-Specific Dependencies

The script installs additional packages based on the `TASK` environment variable:

| Task | Dependencies | Package Manager |
|------|-------------|-----------------|
| `mpi` | `libopenmpi-dev`, `openmpi-bin` (Ubuntu) or `openmpi-devel` (manylinux) | apt/yum |
| `gpu` | `libboost1.74-dev`, `ocl-icd-opencl-dev`, `pocl-opencl-icd` | apt/yum |
| `cuda` | `clang`, `libomp-dev` (if using Clang compiler) | apt |
| `r-package` | `libomp-dev` (if using Clang) | apt |
| `bdist` | `patchelf`, `pocl-opencl-icd` | apt |

**Sources:** [.ci/setup.sh:90-146]()

### Conda Environment Initialization

For tasks other than `cpp-tests`, `r-package`, and `swig`, the script installs Miniforge:

1. Downloads Miniforge for the current platform and architecture ([.ci/setup.sh:150-154]())
2. Configures conda to auto-approve operations ([.ci/setup.sh:156-157]())
3. Outputs `conda info` for debugging ([.ci/setup.sh:159-161]())

**Sources:** [.ci/setup.sh:148-162]()

## Test Orchestration System

### Task Routing Architecture

The `test.sh` script implements a task-based dispatch system that routes execution to different build and test workflows. The routing is controlled by the `TASK` environment variable.

```mermaid
graph TB
    Entry["test.sh Entry Point"]
    
    SetDefaults["Set Default Environment Variables<br/>(CONDA_ENV, METHOD, PRODUCES_ARTIFACTS, etc.)"]
    
    ConfigureCompiler["Configure Compiler<br/>(CC, CXX based on OS_NAME + COMPILER)"]
    
    SetMacOSDeployment["Set MACOSX_DEPLOYMENT_TARGET<br/>(10.15 for x86_64, 12.0 for ARM64)"]
    
    TaskRouter{"Route by TASK"}
    
    RPackage["r-package<br/>Delegate to test-r-package.sh"]
    Swig["swig<br/>Build SWIG Java bindings"]
    CppTests["cpp-tests<br/>Build C++ test suite"]
    IfElse["if-else<br/>Test C++ model export"]
    
    CreateConda["Create Conda Environment<br/>(Python + dependencies)"]
    
    Sdist["sdist<br/>Python source distribution"]
    Bdist["bdist<br/>Python binary wheel"]
    Gpu["gpu<br/>OpenCL GPU build"]
    Cuda["cuda<br/>CUDA build"]
    Mpi["mpi<br/>MPI distributed build"]
    Regular["regular<br/>Standard CPU build"]
    
    RunTests["Run Tests<br/>(pytest, examples, notebooks)"]
    
    Entry --> SetDefaults
    SetDefaults --> ConfigureCompiler
    ConfigureCompiler --> SetMacOSDeployment
    SetMacOSDeployment --> TaskRouter
    
    TaskRouter --> RPackage
    TaskRouter --> Swig
    TaskRouter --> CppTests
    TaskRouter --> IfElse
    TaskRouter --> CreateConda
    
    CreateConda --> Sdist
    CreateConda --> Bdist
    CreateConda --> Gpu
    CreateConda --> Cuda
    CreateConda --> Mpi
    CreateConda --> Regular
    
    Sdist --> RunTests
    Bdist --> RunTests
    Gpu --> RunTests
    Cuda --> RunTests
    Mpi --> RunTests
    Regular --> RunTests
```

**Sources:** [.ci/test.sh:1-302]()

### Environment Variable Configuration

#### Compiler Selection

The script sets `CC` and `CXX` based on the combination of `OS_NAME` and `COMPILER`:

- **macOS + gcc**: `CC=gcc-14`, `CXX=g++-14` ([.ci/test.sh:19-21]())
- **Linux + clang**: `CC=clang`, `CXX=clang++` ([.ci/test.sh:22-24]())
- **Linux + clang-17**: `CC=clang-17`, `CXX=clang++-17` ([.ci/test.sh:25-28]())

#### macOS Deployment Target

Sets `MACOSX_DEPLOYMENT_TARGET` to control minimum supported macOS version:

- **x86_64**: `10.15` (macOS Catalina) ([.ci/test.sh:42-43]())
- **ARM64**: `12.0` (macOS Monterey) ([.ci/test.sh:44-46]())

This affects CMake configuration and Python wheel tags.

**Sources:** [.ci/test.sh:19-46]()

### Task Implementations

#### R Package Task

Routes to a separate script for R package testing:

```bash
bash "${BUILD_DIRECTORY}/.ci/test-r-package.sh"
```

This is an early-exit task that delegates all R package logic to a dedicated script ([.ci/test.sh:48-51]()).

**Sources:** [.ci/test.sh:48-51]()

#### SWIG Task

Builds Java bindings using SWIG:

1. Configures CMake with `-DUSE_SWIG=ON` ([.ci/test.sh:56]())
2. Builds the project ([.ci/test.sh:57]())
3. On Linux with GCC, checks dynamic library dependencies using `objdump` and `check-dynamic-dependencies.sh` ([.ci/test.sh:58-62]())
4. Collects the JAR artifact if `PRODUCES_ARTIFACTS=true` ([.ci/test.sh:63-65]())

**Sources:** [.ci/test.sh:55-67]()

#### C++ Tests Task

Builds and runs the C++ test suite:

1. Configures CMake with `-DBUILD_CPP_TEST=ON -DUSE_DEBUG=ON` ([.ci/test.sh:70-73]())
2. If `METHOD=with-sanitizers`, enables sanitizers with optional `SANITIZERS` specification ([.ci/test.sh:74-79]())
3. Builds the `testlightgbm` target ([.ci/test.sh:81]())
4. Executes `./testlightgbm` ([.ci/test.sh:82]())

**Sources:** [.ci/test.sh:69-84]()

#### If-Else Task

Tests the C++ model export feature:

1. Creates a minimal conda environment with NumPy ([.ci/test.sh:91]())
2. Builds LightGBM with CMake ([.ci/test.sh:94-95]())
3. Converts a trained model to C++ code using `convert_model_language=cpp` ([.ci/test.sh:97]())
4. Runs predictions with both original and exported models ([.ci/test.sh:98-99]())
5. Validates output with Python test ([.ci/test.sh:100]())

**Sources:** [.ci/test.sh:90-102]()

### Python Package Build Tasks

#### Conda Environment Creation

For most Python-related tasks, the script creates a conda environment with dependencies:

```bash
conda create \
    -y \
    -n "${CONDA_ENV}" \
    --file "${CONDA_REQUIREMENT_FILE}" \
    "${CONDA_PYTHON_REQUIREMENT}"
```

The requirement file is selected based on Python version:
- Python 3.9: `.ci/conda-envs/ci-core-py39.txt` ([.ci/test.sh:105]())
- Other versions: `.ci/conda-envs/ci-core.txt` ([.ci/test.sh:107]())

**Sources:** [.ci/test.sh:104-122]()

#### Source Distribution (sdist) Task

Builds and tests a Python source distribution:

1. Builds source distribution: `sh ./build-python.sh sdist` ([.ci/test.sh:127]())
2. Validates distribution: `sh .ci/check-python-dists.sh ./dist` ([.ci/test.sh:128]())
3. Installs from source: `pip install "./dist/lightgbm-${LGB_VER}.tar.gz"` ([.ci/test.sh:129]())
4. Copies artifact if needed ([.ci/test.sh:130-132]())
5. Runs pytest: `pytest ./tests/python_package_test` ([.ci/test.sh:133]())

**Sources:** [.ci/test.sh:126-135]()

#### Binary Distribution (bdist) Task

Builds platform-specific binary wheels:

##### macOS Wheel

1. Builds wheel: `sh ./build-python.sh bdist_wheel` ([.ci/test.sh:137]())
2. Validates wheel ([.ci/test.sh:138]())
3. Copies artifact with macOS-specific naming ([.ci/test.sh:139-141]())

##### Linux Wheel (manylinux)

1. Builds wheel with integrated OpenCL: `sh ./build-python.sh bdist_wheel --integrated-opencl` ([.ci/test.sh:143]())
2. Checks wheel properties with `auditwheel show` ([.ci/test.sh:146-147]())
3. Repairs wheel with `auditwheel repair` to set manylinux tags, excluding libgomp to avoid OpenMP conflicts ([.ci/test.sh:153-157]())
4. Validates repaired wheel ([.ci/test.sh:164]())
5. Copies artifact with hard-coded platform tag validation:
   - x86_64: `manylinux_2_27_x86_64.manylinux_2_28_x86_64` ([.ci/test.sh:170]())
   - aarch64: `manylinux2014_aarch64.manylinux_2_17_aarch64` ([.ci/test.sh:172]())
6. Enables dual CPU/GPU testing: `LIGHTGBM_TEST_DUAL_CPU_GPU=1` ([.ci/test.sh:177]())

**Sources:** [.ci/test.sh:135-182]()

#### GPU Task (OpenCL)

Builds LightGBM with GPU support:

1. Modifies default device type to GPU by editing `config.h` ([.ci/test.sh:185-186]())
2. Routes to one of three methods:
   - **pip**: Builds from source distribution with `--config-settings=cmake.define.USE_GPU=ON` ([.ci/test.sh:187-196]())
   - **wheel**: Builds binary wheel with `--gpu` flag ([.ci/test.sh:197-202]())
   - **source**: Configures CMake directly with `-DUSE_GPU=ON` ([.ci/test.sh:203-205]())

**Sources:** [.ci/test.sh:184-205]()

#### CUDA Task

Builds LightGBM with CUDA support:

1. Modifies default device type to CUDA ([.ci/test.sh:207-208]())
2. Enables double precision for exact test results: `gpu_use_dp = true` ([.ci/test.sh:210-211]())
3. Routes to three methods similar to GPU task ([.ci/test.sh:212-230]())

**Sources:** [.ci/test.sh:206-230]()

#### MPI Task

Builds LightGBM with MPI support for distributed training:

1. Routes to three methods:
   - **pip**: Uses `--config-settings=cmake.define.USE_MPI=ON` ([.ci/test.sh:232-241]())
   - **wheel**: Uses `--mpi` flag ([.ci/test.sh:242-247]())
   - **source**: Configures with `-DUSE_MPI=ON -DUSE_DEBUG=ON` ([.ci/test.sh:248-250]())

**Sources:** [.ci/test.sh:231-251]()

#### Regular Task

Default CPU build for tasks not matching special cases:

1. Configures CMake without special flags ([.ci/test.sh:252]())
2. Builds `_lightgbm` target ([.ci/test.sh:255]())
3. Installs with `build-python.sh install --precompile` ([.ci/test.sh:257]())
4. Runs full test suite: `pytest ./tests` ([.ci/test.sh:258]())
5. If `PRODUCES_ARTIFACTS=true`:
   - Checks dynamic dependencies on Linux with GCC ([.ci/test.sh:265-268]())
   - Copies compiled library (`lib_lightgbm.dylib` or `lib_lightgbm.so`) ([.ci/test.sh:263-270]())
6. Runs all Python examples and Jupyter notebooks ([.ci/test.sh:272-286]())
7. Tests minimal import (uninstalls optional dependencies and verifies `import lightgbm` works) ([.ci/test.sh:289-301]())

**Sources:** [.ci/test.sh:251-302]()

## Build Method Variants

### METHOD Environment Variable

Several tasks support a `METHOD` environment variable to select build approach:

```mermaid
graph LR
    Task["TASK=gpu/cuda/mpi"]
    
    Pip["METHOD=pip<br/>Build from source<br/>via pip install"]
    Wheel["METHOD=wheel<br/>Build binary wheel<br/>via build-python.sh"]
    Source["METHOD=source<br/>Build C++ library<br/>via CMake"]
    Sanitizers["METHOD=with-sanitizers<br/>(cpp-tests only)<br/>Enable ASAN/UBSAN"]
    
    Task --> Pip
    Task --> Wheel
    Task --> Source
    Task --> Sanitizers
```

#### pip Method

Installs from source distribution using pip with CMake configuration settings:
```bash
pip install \
    -v \
    --config-settings=cmake.define.USE_GPU=ON \
    "./dist/lightgbm-${LGB_VER}.tar.gz"
```

This method tests the PEP 517 build backend configuration in `pyproject.toml`.

**Sources:** [.ci/test.sh:187-196](), [.ci/test.sh:212-221](), [.ci/test.sh:232-241]()

#### wheel Method

Builds binary wheel using `build-python.sh` with flags:
```bash
sh ./build-python.sh bdist_wheel --gpu
sh ./build-python.sh bdist_wheel --cuda
sh ./build-python.sh bdist_wheel --mpi
```

**Sources:** [.ci/test.sh:197-202](), [.ci/test.sh:222-227](), [.ci/test.sh:242-247]()

#### source Method

Configures and builds C++ library directly:
```bash
cmake -B build -S . -DUSE_GPU=ON
cmake -B build -S . -DUSE_CUDA=ON
cmake -B build -S . -DUSE_MPI=ON -DUSE_DEBUG=ON
```

Then installs Python package using the precompiled library:
```bash
sh ./build-python.sh install --precompile
```

**Sources:** [.ci/test.sh:203-205](), [.ci/test.sh:228-230](), [.ci/test.sh:248-258]()

#### with-sanitizers Method

For C++ tests, enables Address Sanitizer (ASAN) and Undefined Behavior Sanitizer (UBSAN):
```bash
cmake_args+=("-DUSE_SANITIZER=ON")
if [[ -n $SANITIZERS ]]; then
    cmake_args+=("-DENABLED_SANITIZERS=$SANITIZERS")
fi
```

**Sources:** [.ci/test.sh:74-79]()

## Artifact Collection

### Artifact Staging System

When `PRODUCES_ARTIFACTS=true`, the script copies build outputs to `BUILD_ARTIFACTSTAGINGDIRECTORY`:

| Task | Artifact | Filename Pattern |
|------|----------|------------------|
| swig | JAR file | `lightgbmlib_${OS_NAME}.jar` |
| sdist | Source tarball | `lightgbm-${LGB_VER}.tar.gz` |
| bdist (macOS) | Wheel | `lightgbm-${LGB_VER}-py3-none-macosx*.whl` |
| bdist (Linux) | Wheel | `lightgbm-${LGB_VER}-py3-none-${PLATFORM}.whl` |
| regular (macOS) | Shared library | `lib_lightgbm.dylib` |
| regular (Linux) | Shared library | `lib_lightgbm.so` |

The artifact directory is created at script start: `mkdir -p "${BUILD_ARTIFACTSTAGINGDIRECTORY}"` ([.ci/test.sh:17]()).

**Sources:** [.ci/test.sh:16-17](), [.ci/test.sh:63-65](), [.ci/test.sh:130-132](), [.ci/test.sh:139-175](), [.ci/test.sh:261-270]()

## Dynamic Dependency Checking

For Linux builds with GCC compiler, the script validates dynamic library dependencies to ensure compatibility:

```bash
objdump -T ./lib_lightgbm.so > ./objdump.log
./.ci/check-dynamic-dependencies.sh ./objdump.log
```

This check runs for:
- SWIG task ([.ci/test.sh:58-62]())
- Regular task ([.ci/test.sh:265-268]())

This ensures the library doesn't depend on symbols from newer GLIBC versions than intended, which would break compatibility with older Linux distributions.

**Sources:** [.ci/test.sh:58-62](), [.ci/test.sh:265-268]()

## Testing Strategies

### Test Scope by Task

```mermaid
graph TB
    subgraph "Python Package Tests"
        Sdist["sdist task<br/>python_package_test only"]
        Bdist["bdist task<br/>Full test suite"]
        Gpu["gpu/cuda/mpi (pip/wheel)<br/>Respective test suites"]
        Source["gpu/cuda/mpi (source)<br/>Full test suite"]
        Regular["regular task<br/>Full suite + examples + notebooks"]
    end
    
    subgraph "C++ Tests"
        CppTest["cpp-tests task<br/>testlightgbm binary"]
    end
    
    subgraph "R Tests"
        RTest["r-package task<br/>Delegated to test-r-package.sh"]
    end
    
    subgraph "Integration Tests"
        IfElseTest["if-else task<br/>C++ export validation"]
    end
```

**Sources:** [.ci/test.sh:69-302]()

### Regular Task Extended Testing

The regular task includes comprehensive testing beyond basic pytest:

1. **Python Examples**: Runs all `.py` files in `examples/python-guide` ([.ci/test.sh:283]())
   - Disables interactive plotting ([.ci/test.sh:273-277]())
   - Installs example-specific dependencies (h5py, ipywidgets, notebook) ([.ci/test.sh:279-282]())

2. **Jupyter Notebooks**: Executes all `.ipynb` files with 180-second timeout ([.ci/test.sh:285-286]())

3. **Minimal Import Test**: Uninstalls optional dependencies and verifies `import lightgbm` works ([.ci/test.sh:289-301]())
   - Removed packages: cffi, dask, distributed, joblib, matplotlib-base, pandas, psutil, pyarrow, python-graphviz, scikit-learn

**Sources:** [.ci/test.sh:272-301]()

## Integration with CI Platforms

### Environment Variables Provided by CI

The scripts expect certain environment variables to be set by the calling CI platform:

| Variable | Source | Purpose |
|----------|--------|---------|
| `OS_NAME` | CI platform | Operating system (linux, macos, windows) |
| `COMPILER` | CI platform | Compiler to use (gcc, clang, clang-17) |
| `TASK` | CI platform | Build/test task to execute |
| `METHOD` | CI platform | Build method variant (optional) |
| `PYTHON_VERSION` | CI platform | Python version (e.g., "3.9", "3.11") |
| `BUILD_DIRECTORY` | CI platform | Repository root path |
| `BUILD_ARTIFACTSTAGINGDIRECTORY` | CI platform | Artifact upload directory |
| `PRODUCES_ARTIFACTS` | CI platform | Whether to collect artifacts ("true"/"false") |
| `IN_UBUNTU_BASE_CONTAINER` | CI platform | Whether running in Ubuntu container |
| `SANITIZERS` | CI platform | Specific sanitizers to enable (optional) |

**Sources:** [.ci/test.sh:5-10](), [.ci/setup.sh:6-7]()

### Call Pattern

CI platforms typically invoke the scripts in sequence:

```bash
# 1. Setup environment
bash .ci/setup.sh

# 2. Run build and tests
bash .ci/test.sh
```

See [GitHub Actions Workflows](#6.2) and [AppVeyor Windows CI](#6.3) for platform-specific configurations.

**Sources:** [.ci/setup.sh:1-163](), [.ci/test.sh:1-302]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cuda.yml](.github/workflows/cuda.yml)
- [.github/workflows/optional_checks.yml](.github/workflows/optional_checks.yml)
- [.github/workflows/python_package.yml](.github/workflows/python_package.yml)
- [.github/workflows/r_configure.yml](.github/workflows/r_configure.yml)
- [.github/workflows/r_package.yml](.github/workflows/r_package.yml)
- [.github/workflows/r_valgrind.yml](.github/workflows/r_valgrind.yml)
- [.github/workflows/static_analysis.yml](.github/workflows/static_analysis.yml)

</details>



## Purpose and Scope

This document describes the GitHub Actions workflow definitions that orchestrate LightGBM's continuous integration (CI) and continuous delivery (CD) processes. These workflows define test matrices, platform configurations, and artifact generation strategies. For details about the underlying CI scripts that workflows invoke, see [CI Script System](#6.1).

The workflows are located in [.github/workflows/]() and cover:
- R package testing across compilers, operating systems, and build types
- Python package testing including GPU, CUDA, and MPI variants
- CUDA-specific builds on GPU-enabled runners
- Static analysis, linting, and documentation checks
- Optional manually-triggered workflows for valgrind and configuration generation

## Workflow Architecture Overview

The LightGBM project uses multiple specialized workflows that run in parallel, each targeting specific build configurations and platforms. Workflows are triggered on pushes to `master` and pull requests, with automatic cancellation of in-progress builds when new commits are pushed.

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMaster["push to master"]
        PullRequest["pull_request"]
        ManualDispatch["workflow_dispatch<br/>(manual trigger)"]
    end
    
    subgraph "Main Workflows"
        RPkg[".github/workflows/r_package.yml<br/>R-package workflow"]
        PyPkg[".github/workflows/python_package.yml<br/>Python-package workflow"]
        CUDA[".github/workflows/cuda.yml<br/>CUDA Version workflow"]
        Static[".github/workflows/static_analysis.yml<br/>Static Analysis workflow"]
    end
    
    subgraph "Optional Workflows"
        RValgrind[".github/workflows/r_valgrind.yml<br/>R valgrind tests"]
        RConfigure[".github/workflows/r_configure.yml<br/>R generate configure"]
        OptCheck[".github/workflows/optional_checks.yml<br/>Optional checks status"]
    end
    
    subgraph "Status Aggregation"
        RSuccess["all-r-package-jobs-successful"]
        PySuccess["all-python-package-jobs-successful"]
        CudaSuccess["all-cuda-jobs-successful"]
        StaticSuccess["all-static-analysis-jobs-successful"]
    end
    
    PushMaster --> RPkg
    PushMaster --> PyPkg
    PushMaster --> CUDA
    PushMaster --> Static
    
    PullRequest --> RPkg
    PullRequest --> PyPkg
    PullRequest --> CUDA
    PullRequest --> Static
    PullRequest --> OptCheck
    
    ManualDispatch --> RValgrind
    ManualDispatch --> RConfigure
    
    RPkg --> RSuccess
    PyPkg --> PySuccess
    CUDA --> CudaSuccess
    Static --> StaticSuccess
    
    OptCheck -.checks status.-> RValgrind
```

**Sources:** [.github/workflows/r_package.yml:3-9](), [.github/workflows/python_package.yml:3-9](), [.github/workflows/cuda.yml:3-11](), [.github/workflows/static_analysis.yml:5-11](), [.github/workflows/r_valgrind.yml:11-22](), [.github/workflows/r_configure.yml:3-9](), [.github/workflows/optional_checks.yml:3-6]()

### Common Workflow Configuration

All workflows share common configuration patterns:

| Configuration | Purpose | Implementation |
|--------------|---------|----------------|
| `concurrency.group` | Prevent duplicate runs | `${{ github.workflow }}-${{ github.ref }}` |
| `concurrency.cancel-in-progress` | Auto-cancel old runs | `true` |
| `BUILD_ARTIFACTSTAGINGDIRECTORY` | Artifact staging location | `${{ github.workspace }}/artifacts` |
| `CMAKE_BUILD_PARALLEL_LEVEL` | Parallel compilation | `4` |
| `DEBIAN_FRONTEND` | Non-interactive apt | `noninteractive` |

**Sources:** [.github/workflows/r_package.yml:12-49](), [.github/workflows/python_package.yml:12-29](), [.github/workflows/cuda.yml:14-36]()

## R Package Workflow

The R package workflow ([.github/workflows/r_package.yml]()) is the most comprehensive, testing across multiple compilers, operating systems, and build types with extensive quality checks.

```mermaid
graph TB
    subgraph "Main Job: test"
        Matrix["strategy.matrix<br/>fail-fast: false"]
        
        CMakeBuild["CMake builds<br/>6 configurations"]
        CranBuild["CRAN builds<br/>4 configurations"]
        
        UbuntuGCC["ubuntu22.04 + gcc"]
        UbuntuClang["ubuntu22.04 + clang"]
        MacIntelGCC["macos-15-intel + gcc"]
        MacIntelClang["macos-15-intel + clang"]
        WinMINGW["windows + MINGW"]
        WinMSVC["windows-2022 + MSVC"]
        
        Matrix --> CMakeBuild
        Matrix --> CranBuild
        
        CMakeBuild --> UbuntuGCC
        CMakeBuild --> UbuntuClang
        CMakeBuild --> MacIntelGCC
        CMakeBuild --> MacIntelClang
        CMakeBuild --> WinMINGW
        CMakeBuild --> WinMSVC
    end
    
    subgraph "Sanitizer Job: test-r-sanitizers"
        SanMatrix["strategy.matrix"]
        GCASAN["gcc ASAN/UBSAN<br/>r_customization: san"]
        ClangASAN["clang ASAN/UBSAN<br/>r_customization: csan"]
        Container["container: wch1/r-debug"]
        
        SanMatrix --> GCASAN
        SanMatrix --> ClangASAN
        Container --> GCASAN
        Container --> ClangASAN
    end
    
    subgraph "Extra Checks Job: test-r-extra-checks"
        ExtraMatrix["strategy.matrix"]
        Images["ghcr.io/r-hub/containers"]
        
        Clang16["clang16"]
        Clang17["clang17"]
        Clang18["clang18"]
        Clang19["clang19"]
        Clang20["clang20"]
        GCC14["gcc14"]
        Intel["intel"]
        Rchk["rchk"]
        
        ExtraMatrix --> Images
        Images --> Clang16
        Images --> Clang17
        Images --> Clang18
        Images --> Clang19
        Images --> Clang20
        Images --> GCC14
        Images --> Intel
        Images --> Rchk
    end
    
    subgraph "CI Script Invocation"
        SetupSh[".ci/setup.sh"]
        TestSh[".ci/test.sh"]
        TestWindows[".ci/test-windows.ps1"]
    end
    
    UbuntuGCC --> SetupSh
    MacIntelClang --> SetupSh
    WinMINGW --> TestWindows
    
    SetupSh --> TestSh
```

**Sources:** [.github/workflows/r_package.yml:51-218](), [.github/workflows/r_package.yml:219-255](), [.github/workflows/r_package.yml:256-355]()

### R Package Matrix Strategy

The `test` job uses a comprehensive matrix covering 10 configurations:

| OS | Compiler | R Version | Build Type | Produces Artifacts | Notes |
|----|----------|-----------|------------|-------------------|-------|
| ubuntu22.04 | gcc | 4.3 | cmake | No | |
| ubuntu22.04 | clang | 4.3 | cmake | No | |
| macos-15-intel | gcc | 4.3 | cmake | No | |
| macos-15-intel | clang | 4.3 | cmake | No | |
| windows-latest | MINGW | 4.3 | cmake | No | MSYS toolchain |
| windows-2022 | MSVC | 4.3 | cmake | No | Visual Studio 2022 |
| windows-latest | MINGW | 4.3 | cran | No | MSYS toolchain |
| ubuntu22.04 | gcc | 4.3 | cran | **Yes** | r-cran-package artifact |
| macos-15-intel | clang | 4.3 | cran | No | Intel Mac |
| macos-14 | clang | 4.3 | cran | No | ARM64 Mac |

**Sources:** [.github/workflows/r_package.yml:61-137]()

### R Package Build Steps

The workflow follows this execution pattern for Linux/macOS:

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant Container as Container/Runner
    participant Setup as .ci/setup.sh
    participant Test as .ci/test.sh
    
    GHA->>Container: Checkout repository
    GHA->>Container: Install pandoc
    GHA->>Container: Set environment variables
    Note over GHA,Container: TASK=r-package<br/>COMPILER={matrix.compiler}<br/>R_VERSION={matrix.r_version}<br/>R_BUILD_TYPE={matrix.build_type}
    Container->>Setup: Execute .ci/setup.sh
    Setup->>Setup: Install R, dependencies
    Setup->>Setup: Configure environment
    Container->>Test: Execute .ci/test.sh
    Test->>Test: Build R package
    Test->>Test: Run R CMD check
    Test->>Test: Run tests
    GHA->>GHA: Upload artifacts (if configured)
```

**Sources:** [.github/workflows/r_package.yml:181-199](), [.github/workflows/r_package.yml:200-211]()

### R Sanitizer Tests

The `test-r-sanitizers` job runs Address Sanitizer (ASAN) and Undefined Behavior Sanitizer (UBSAN) using the `wch1/r-debug` container, which provides instrumented R builds:

| Sanitizer | Compiler | R Customization | R Executable |
|-----------|----------|----------------|--------------|
| ASAN/UBSAN | gcc | `san` | `RDsan`, `RDscriptsan` |
| ASAN/UBSAN | clang | `csan` | `RDcsan`, `RDscriptcsan` |

The workflow executes `RDscript{san,csan} ./.ci/install-r-deps.R`, builds with `build-cran-package.sh`, and runs tests via `RDscript{san,csan} testthat.R`.

**Sources:** [.github/workflows/r_package.yml:219-255]()

### R Extra Checks

The `test-r-extra-checks` job validates compatibility with CRAN's additional checks using R-Hub containers:

- **Compiler images:** clang16, clang17, clang18, clang19, clang20, gcc14, intel
- **Special check:** rchk (R memory checking tool)

For `rchk`, the workflow uses `r-check` command and filters output for `[PB]` or `ERROR` patterns, excluding known false positives like "too many states".

**Sources:** [.github/workflows/r_package.yml:256-355]()

## Python Package Workflow

The Python package workflow ([.github/workflows/python_package.yml]()) tests across multiple dimensions: operating systems, compilers, Python versions, and build methods, with special handling for GPU and MPI builds.

```mermaid
graph TB
    subgraph "Main Job: test"
        MainMatrix["strategy.matrix<br/>30+ configurations"]
        
        RegularBuilds["Regular builds"]
        SDist["Source distribution builds"]
        BDist["Binary distribution builds"]
        GPU["GPU builds (OpenCL)"]
        MPI["MPI builds"]
        
        MainMatrix --> RegularBuilds
        MainMatrix --> SDist
        MainMatrix --> BDist
        MainMatrix --> GPU
        MainMatrix --> MPI
    end
    
    subgraph "ARM64 Job: test-linux-aarch64"
        ARM64["bdist wheel<br/>manylinux2014-arm<br/>Python 3.13"]
        DockerRun["docker run<br/>lightgbm/vsts-agent:manylinux2014_aarch64"]
        ARM64 --> DockerRun
    end
    
    subgraph "Version Compatibility Jobs"
        Latest["test-latest-versions<br/>Python 3.13<br/>newest dependencies"]
        Oldest["test-old-versions<br/>Python 3.9<br/>oldest dependencies"]
    end
    
    subgraph "Artifact Generation"
        NuGet["create-nuget<br/>NuGet package"]
        NuGetDeps["Requires: test job<br/>Downloads lib_lightgbm artifacts"]
        NuGet --> NuGetDeps
    end
    
    subgraph "Artifact Types"
        LinuxWheel["linux-amd64-wheel"]
        MacWheel["macosx-arm64-wheel<br/>macosx-amd64-wheel"]
        WinWheel["windows-amd64-wheel"]
        LibLightGBM["lib_lightgbm.so/dylib/dll"]
        SDist["sdist .tar.gz"]
        NuGetPkg["LightGBM.nupkg"]
    end
    
    BDist -.produces.-> LinuxWheel
    BDist -.produces.-> MacWheel
    BDist -.produces.-> WinWheel
    RegularBuilds -.produces.-> LibLightGBM
    SDist -.produces.-> SDist
    NuGetDeps -.produces.-> NuGetPkg
```

**Sources:** [.github/workflows/python_package.yml:32-80](), [.github/workflows/python_package.yml:81-369](), [.github/workflows/python_package.yml:370-410](), [.github/workflows/python_package.yml:412-474]()

### Python Package Matrix Dimensions

The `test` job matrix includes these key configurations:

**Regular Builds:**
- macOS-15-intel with gcc or clang, Python 3.10-3.13
- ubuntu22.04 with clang-17, Python 3.13
- Artifact-producing builds for release

**GPU Builds (OpenCL):**
- LightGBM-GPU runners (actual hardware) with clang-17
- Container: `nvcr.io/nvidia/cuda:12.9.1-devel-ubuntu22.04`
- Methods: `wheel`, `source`

**MPI Builds:**
- macOS-15-intel: methods `source`, `pip`, `wheel`
- ubuntu22.04: clang-17, methods `source`, `pip`, `wheel`
- manylinux_2_28: gcc, method `source`

**Sources:** [.github/workflows/python_package.yml:90-277]()

### Python Build Methods

The workflow supports three build methods, controlled by the `METHOD` environment variable:

| Method | Description | Use Case |
|--------|-------------|----------|
| `source` | Build from source, run tests | Development testing |
| `pip` | Install via pip, run tests | Pip installation testing |
| `wheel` | Build wheel, install wheel, run tests | Release artifact creation |

**Sources:** [.github/workflows/python_package.yml:310-333]()

### GPU Build Configuration

GPU builds use special runners and containers:

```mermaid
graph LR
    subgraph "GPU Runner Configuration"
        Runner["runs-on: LightGBM-GPU"]
        Container["container:<br/>nvcr.io/nvidia/cuda:12.9.1-devel-ubuntu22.04"]
        Options["options: --gpus all"]
        EnvVar["NVIDIA_VISIBLE_DEVICES: all"]
    end
    
    Runner --> Container
    Container --> Options
    EnvVar --> Runner
    
    subgraph "GPU Test Execution"
        NvidiaSMI["nvidia-smi<br/>Verify GPU access"]
        SetupSh[".ci/setup.sh<br/>Install dependencies"]
        TestSh[".ci/test.sh<br/>Run GPU tests"]
    end
    
    Options --> NvidiaSMI
    NvidiaSMI --> SetupSh
    SetupSh --> TestSh
```

The `LightGBM-GPU` runner is a GitHub-hosted larger runner with NVIDIA GPUs. The `--gpus all` option ensures GPUs are accessible inside the container.

**Sources:** [.github/workflows/python_package.yml:134-149](), [.github/workflows/cuda.yml:24-37]()

### Artifact Production Strategy

Specific matrix configurations produce release artifacts:

| Artifact Name | OS | Compiler | Python | Task/Method |
|---------------|-----|----------|--------|-------------|
| `macosx-amd64-wheel` | macos-15-intel | clang | 3.13 | bdist/wheel |
| `macosx-arm64-wheel` | macos-14 | clang | 3.11 | bdist/wheel |
| `macosx-amd64-liblightgbm` | macos-15-intel | clang | 3.11 | regular |
| `linux-amd64-liblightgbm` | manylinux_2_28 | gcc | 3.11 | regular |
| `linux-amd64-wheel` | manylinux_2_28 | gcc | 3.10 | bdist/wheel |
| `linux-aarch64-wheel` | manylinux2014-arm | gcc | 3.13 | bdist/wheel |
| `sdist` | manylinux_2_28 | gcc | 3.9 | sdist |
| `windows-amd64-wheel` | windows-2022 | MSVC | 3.13 | bdist/wheel |
| `windows-amd64-cli-and-liblightgbm` | windows-2022 | MSVC | 3.11 | regular |

Artifacts are uploaded via `actions/upload-artifact@v7` when `produces-artifacts: 'true'` is set in the matrix.

**Sources:** [.github/workflows/python_package.yml:214-277](), [.github/workflows/python_package.yml:357-369]()

### NuGet Package Creation

The `create-nuget` job depends on the `test` job and creates a .NET NuGet package:

```mermaid
sequenceDiagram
    participant Test as test job
    participant Download as actions/download-artifact@v8
    participant Create as create-nuget job
    participant NuGet as NuGet CLI
    
    Test->>Test: Build lib_lightgbm artifacts
    Test->>Test: Upload artifacts
    Create->>Download: Download artifacts
    Note over Download: Pattern: '*amd64*-liblightgbm'<br/>Merges multiple artifacts
    Download->>Create: Extract to BUILD_ARTIFACTSTAGINGDIRECTORY
    Create->>Create: python .ci/create-nuget.py
    Create->>NuGet: nuget pack .ci/nuget/LightGBM.nuspec
    NuGet->>Create: Generate .nupkg file
    Create->>Create: Upload nuget-package artifact
```

The script [.ci/create-nuget.py]() organizes platform-specific libraries into the NuGet package structure.

**Sources:** [.github/workflows/python_package.yml:370-410]()

## CUDA Workflow

The CUDA workflow ([.github/workflows/cuda.yml]()) tests CUDA builds on GPU-enabled runners with multiple CUDA versions.

```mermaid
graph TB
    subgraph "CUDA Workflow Configuration"
        Trigger["Triggers:<br/>push, pull_request,<br/>workflow_dispatch"]
        Runner["runs-on: LightGBM-GPU"]
        
        Trigger --> Runner
    end
    
    subgraph "Matrix Strategy"
        M1["method: wheel<br/>compiler: gcc<br/>cuda: 12.8.0<br/>ubuntu22.04<br/>python: 3.11"]
        M2["method: source<br/>compiler: gcc<br/>cuda: 12.2.2<br/>ubuntu22.04<br/>python: 3.13"]
        M3["method: pip<br/>compiler: clang<br/>cuda: 11.8.0<br/>ubuntu20.04<br/>python: 3.12"]
    end
    
    Runner --> M1
    Runner --> M2
    Runner --> M3
    
    subgraph "Container Images"
        C1["nvcr.io/nvidia/cuda:12.8.0-devel-ubuntu22.04"]
        C2["nvcr.io/nvidia/cuda:12.2.2-devel-ubuntu22.04"]
        C3["nvcr.io/nvidia/cuda:11.8.0-devel-ubuntu20.04"]
    end
    
    M1 --> C1
    M2 --> C2
    M3 --> C3
    
    subgraph "Environment Variables"
        E1["CMAKE_BUILD_PARALLEL_LEVEL: 4"]
        E2["COMPILER: matrix.compiler"]
        E3["TASK: cuda"]
        E4["METHOD: matrix.method"]
        E5["PYTHON_VERSION: matrix.python_version"]
    end
```

The workflow sets `options: --gpus all` on the container and runs `nvidia-smi` to verify GPU access before building.

**Sources:** [.github/workflows/cuda.yml:1-99]()

## Static Analysis Workflow

The static analysis workflow ([.github/workflows/static_analysis.yml]()) runs code quality checks without building or executing tests.

```mermaid
graph TB
    subgraph "lint Job"
        LintTask["TASK=lint"]
        LintScript[".ci/lint-all.sh"]
        
        LintTask --> LintScript
    end
    
    subgraph "check-docs Job"
        DocsTask["TASK=check-docs"]
        DocsScript[".ci/build-docs.sh"]
        
        DocsTask --> DocsScript
    end
    
    subgraph "r-check-docs Job"
        RDocsContainer["container: rocker/verse"]
        InstallR[".ci/install-r-deps.R --build --include=roxygen2"]
        BuildCRAN["build-cran-package.sh"]
        Roxygen["roxygen2::roxygenize"]
        CheckDiff["git diff .Rd files"]
        
        RDocsContainer --> InstallR
        InstallR --> BuildCRAN
        BuildCRAN --> Roxygen
        Roxygen --> CheckDiff
    end
    
    subgraph "Validation"
        NoChanges["Ensure documentation<br/>is up-to-date"]
        CheckDiff --> NoChanges
    end
```

The `r-check-docs` job ensures R documentation is synchronized by running `roxygen2::roxygenize()` and verifying no files changed.

**Sources:** [.github/workflows/static_analysis.yml:24-98]()

## Optional Workflows

### R Valgrind Workflow

The R valgrind workflow ([.github/workflows/r_valgrind.yml]()) is manually triggered via `workflow_dispatch` with inputs for PR branch and number:

```mermaid
graph TB
    subgraph "Workflow Dispatch Inputs"
        PRBranch["pr-branch<br/>Branch name (fork: user:branch)"]
        PRNumber["pr-number<br/>Pull request ID"]
    end
    
    subgraph "Execution"
        Container["container: wch1/r-debug"]
        InstallCLI["Install GitHub CLI<br/>gh version 2.83.0"]
        Checkout["Checkout<br/>refs/pull/{pr-number}/merge"]
        TestScript[".ci/test-r-package-valgrind.sh"]
    end
    
    PRBranch --> Checkout
    PRNumber --> Checkout
    Container --> InstallCLI
    InstallCLI --> Checkout
    Checkout --> TestScript
    
    subgraph "Status Reporting"
        SetStatus[".ci/set-commit-status.sh<br/>Update commit status"]
        Comment[".ci/append-comment.sh<br/>Add PR comment"]
        Rerun[".ci/rerun-workflow.sh<br/>Trigger optional_checks.yml"]
    end
    
    TestScript --> SetStatus
    TestScript --> Comment
    TestScript --> Rerun
```

The workflow has extended permissions to write commit statuses and PR comments, and can trigger the `optional_checks.yml` workflow.

**Sources:** [.github/workflows/r_valgrind.yml:1-98]()

### Optional Checks Status Workflow

The `optional_checks.yml` workflow validates that optional workflows (like R valgrind) have been successfully executed:

```bash
# From .github/workflows/optional_checks.yml:23-30
PR_BRANCH="${GITHUB_HEAD_REF:-${GITHUB_REF#refs/heads/}}"
./.ci/check-workflow-status.sh \
    "${PR_BRANCH}" \
    'r_valgrind.yml' \
    ${{ github.event.number }}
```

This ensures that PRs cannot be merged without passing valgrind tests, even though they're manually triggered.

**Sources:** [.github/workflows/optional_checks.yml:8-30]()

### R Configure Workflow

The `r_configure.yml` workflow auto-generates the `R-package/configure` script:

```mermaid
sequenceDiagram
    participant Dispatch as workflow_dispatch
    participant Checkout as Checkout Step
    participant Script as recreate-configure.sh
    participant Git as Git Commands
    
    Dispatch->>Checkout: Trigger with pr-branch input
    Checkout->>Script: Execute ./R-package/recreate-configure.sh
    Script->>Script: Generate configure script
    Script->>Git: Stage ./R-package/configure
    Git->>Git: git commit -m "Auto-update configure"
    Git->>Git: git push to pr-branch
```

This workflow requires `contents: write` permission to push changes back to the repository.

**Sources:** [.github/workflows/r_configure.yml:1-61]()

## Integration with CI Scripts

All workflows delegate actual build and test logic to CI scripts in [.ci/]() directory:

```mermaid
graph LR
    subgraph "GitHub Actions Workflows"
        Workflow["Workflow YAML"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "CI Scripts"
        Setup[".ci/setup.sh"]
        Test[".ci/test.sh"]
        TestWin[".ci/test-windows.ps1"]
    end
    
    subgraph "Environment Variables Passed"
        TASK["TASK<br/>(r-package, bdist, gpu, cuda, mpi, lint)"]
        COMPILER["COMPILER<br/>(gcc, clang, MSVC, MINGW)"]
        METHOD["METHOD<br/>(source, pip, wheel)"]
        OS_NAME["OS_NAME<br/>(linux, macos)"]
        PYTHON_VERSION["PYTHON_VERSION"]
        R_VERSION["R_VERSION"]
        R_BUILD_TYPE["R_BUILD_TYPE<br/>(cmake, cran)"]
        BUILD_DIRECTORY["BUILD_DIRECTORY"]
        PRODUCES_ARTIFACTS["PRODUCES_ARTIFACTS"]
    end
    
    Workflow --> EnvVars
    EnvVars --> TASK
    EnvVars --> COMPILER
    EnvVars --> METHOD
    EnvVars --> OS_NAME
    EnvVars --> PYTHON_VERSION
    EnvVars --> R_VERSION
    EnvVars --> R_BUILD_TYPE
    EnvVars --> BUILD_DIRECTORY
    EnvVars --> PRODUCES_ARTIFACTS
    
    TASK --> Setup
    COMPILER --> Setup
    METHOD --> Test
    OS_NAME --> Setup
    PYTHON_VERSION --> Setup
    R_VERSION --> Setup
    R_BUILD_TYPE --> Test
    BUILD_DIRECTORY --> Setup
    PRODUCES_ARTIFACTS --> Test
    
    Setup --> Test
    EnvVars --> TestWin
```

**Example: R Package on Linux/macOS**

```bash
# From .github/workflows/r_package.yml:184-199
export TASK="${{ matrix.task }}"
export COMPILER="${{ matrix.compiler }}"
export OS_NAME="macos"  # or "linux"
export BUILD_DIRECTORY="$GITHUB_WORKSPACE"
export LGB_VER=$(head -n 1 "${BUILD_DIRECTORY}/VERSION.txt")
export PRODUCES_ARTIFACTS="${{ matrix.produces-artifacts }}"
export R_VERSION="${{ matrix.r_version }}"
export R_BUILD_TYPE="${{ matrix.build_type }}"
$GITHUB_WORKSPACE/.ci/setup.sh
$GITHUB_WORKSPACE/.ci/test.sh
```

**Example: Python Package on Linux/macOS**

```bash
# From .github/workflows/python_package.yml:312-333
export COMPILER="${{ matrix.compiler }}"
export IN_UBUNTU_BASE_CONTAINER="${{ matrix.in-ubuntu-base-container }}"
export SETUP_CONDA="${{ matrix.setup-conda }}"
export TASK="${{ matrix.task }}"
export METHOD="${{ matrix.method }}"
export OS_NAME="linux"  # or "macos"
export PYTHON_VERSION="${{ matrix.python_version }}"
export BUILD_DIRECTORY="$GITHUB_WORKSPACE"
export CONDA=${HOME}/miniforge
export PATH=${CONDA}/bin:${PATH}
export PRODUCES_ARTIFACTS="${{ matrix.produces-artifacts }}"
$GITHUB_WORKSPACE/.ci/setup.sh || exit 1
$GITHUB_WORKSPACE/.ci/test.sh || exit 1
```

**Sources:** [.github/workflows/r_package.yml:181-211](), [.github/workflows/python_package.yml:309-333](), [.github/workflows/cuda.yml:79-90]()

## Artifact Upload and Download Patterns

Workflows use consistent patterns for artifact management:

### Upload Pattern

```yaml
# From .github/workflows/python_package.yml:357-369
- name: Upload artifacts
  if: ${{ matrix.produces-artifacts == 'true' }}
  uses: actions/upload-artifact@v7
  with:
    name: ${{ matrix.artifact-name }}
    path: |
      artifacts/*.dll
      artifacts/*.dylib
      artifacts/*.exe
      artifacts/*.so
      artifacts/*.tar.gz
      artifacts/*.whl
    if-no-files-found: error
```

### Download Pattern

```yaml
# From .github/workflows/python_package.yml:382-388
- name: Download lib_lightgbm (all operating systems) and Windows CLI
  uses: actions/download-artifact@v8
  with:
    merge-multiple: true
    path: ${{ env.BUILD_ARTIFACTSTAGINGDIRECTORY }}
    pattern: '*amd64*-liblightgbm'
    run-id: ${{ github.run_id }}
```

The `merge-multiple: true` option combines artifacts from multiple matrix jobs into a single directory.

**Sources:** [.github/workflows/python_package.yml:357-369](), [.github/workflows/python_package.yml:382-388](), [.github/workflows/r_package.yml:212-218]()

## Success Aggregation Pattern

All main workflows include a final job that aggregates status of all matrix jobs:

```yaml
# From .github/workflows/r_package.yml:356-364
all-r-package-jobs-successful:
  if: always()
  runs-on: ubuntu-latest
  needs: [test, test-r-sanitizers, test-r-extra-checks]
  steps:
    - name: Note that all tests succeeded
      uses: re-actors/alls-green@v1.2.2
      with:
        jobs: ${{ toJSON(needs) }}
```

The `re-actors/alls-green@v1.2.2` action evaluates whether all dependent jobs succeeded, failed, or were skipped, and fails the aggregation job if any required job failed.

**Sources:** [.github/workflows/r_package.yml:356-364](), [.github/workflows/python_package.yml:475-487](), [.github/workflows/cuda.yml:91-99](), [.github/workflows/static_analysis.yml:99-107]()

## Container Usage Patterns

Workflows use containers to ensure consistent build environments:

### Ubuntu Base Container Pattern

For Ubuntu-based builds, workflows use the `ubuntu:22.04` base image and install minimal dependencies:

```yaml
# From .github/workflows/r_package.yml:70-71, 144-163
container: 'ubuntu:22.04'
steps:
  - name: Install packages used by third-party actions
    shell: bash
    run: |
      apt-get update -y
      apt-get install --no-install-recommends -y \
        ca-certificates \
        dirmngr \
        gpg \
        gpg-agent \
        software-properties-common \
        sudo
      add-apt-repository ppa:git-core/ppa -y
      apt-get update -y
      apt-get install --no-install-recommends -y git
```

This pattern ensures compatibility with `actions/checkout@v6`, which requires a recent Git version.

### Specialized Container Pattern

For GPU and CUDA builds, workflows use NVIDIA containers:

```yaml
# From .github/workflows/cuda.yml:25-26
container:
  image: nvcr.io/nvidia/cuda:${{ matrix.cuda_version }}-devel-${{ matrix.linux_version }}
  options: --gpus all
```

### Manylinux Container Pattern

For Linux wheel builds, workflows use manylinux containers:

```yaml
# From .github/workflows/python_package.yml:151-152
container: lightgbm.azurecr.io/vsts-agent:manylinux_2_28_x86_64
```

These containers include pre-installed compilers and Python versions to ensure wheel compatibility.

**Sources:** [.github/workflows/r_package.yml:70-71,144-163](), [.github/workflows/python_package.yml:113-114,151-152](), [.github/workflows/cuda.yml:25-37]()

---

# Page: AppVeyor Windows CI

# AppVeyor Windows CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [R-package/configure](R-package/configure)
- [R-package/cran-comments.md](R-package/cran-comments.md)
- [R-package/pkgdown/_pkgdown.yml](R-package/pkgdown/_pkgdown.yml)
- [VERSION.txt](VERSION.txt)
- [python-package/pyproject.toml](python-package/pyproject.toml)

</details>



## Purpose and Scope

This page documents the AppVeyor continuous integration system used by LightGBM for Windows-specific builds and testing. AppVeyor provides Windows virtual machines with Visual Studio toolchains, complementing the Linux and macOS testing performed by GitHub Actions.

For information about the broader CI/CD pipeline, see [CI/CD Pipeline](#6). For GitHub Actions workflows (Linux/macOS), see [GitHub Actions Workflows](#6.2). For the shared CI script infrastructure, see [CI Script System](#6.1).

## Overview

AppVeyor is LightGBM's dedicated Windows CI platform, executing builds and tests on Windows Server with Visual Studio 2017. The system focuses exclusively on Windows-specific scenarios that cannot be adequately tested on other platforms, particularly:

- **MSVC compiler compatibility**: Ensuring the C++ codebase compiles with Microsoft Visual C++
- **MinGW-w64 compatibility**: Testing the GCC-based Windows toolchain
- **Python package Windows builds**: Validating Python package installation on Windows
- **Windows-specific execution paths**: Testing code that only runs on Windows

The configuration is defined in [.appveyor.yml:1-45]() at the repository root.

**Sources:** [.appveyor.yml:1-45]()

## Configuration File Structure

```mermaid
graph TB
    subgraph "AppVeyor Configuration"
        AppVeyorYML[".appveyor.yml<br/>Main Configuration"]
        
        Version["version: 4.6.0.99.{build}<br/>Auto-incrementing build number"]
        Image["image: Visual Studio 2017<br/>Windows Server VM"]
        Platform["platform: x64<br/>64-bit builds only"]
        Config["configuration: '3.9'<br/>Python version"]
        
        AppVeyorYML --> Version
        AppVeyorYML --> Image
        AppVeyorYML --> Platform
        AppVeyorYML --> Config
    end
    
    subgraph "Branch Filtering"
        Branches["branches:<br/>only: master<br/>+ Pull Requests"]
    end
    
    subgraph "Build Matrix"
        Matrix["environment.matrix"]
        MSVC["COMPILER: MSVC<br/>TASK: python"]
        MINGW["COMPILER: MINGW<br/>TASK: python"]
        
        Matrix --> MSVC
        Matrix --> MINGW
    end
    
    subgraph "Build Phases"
        CloneDepth["clone_depth: 5<br/>Shallow clone"]
        Install["install:<br/>Environment setup"]
        Build["build: false<br/>Custom build process"]
        TestScript["test_script:<br/>Conda + PowerShell"]
    end
    
    AppVeyorYML --> Branches
    AppVeyorYML --> Matrix
    AppVeyorYML --> CloneDepth
    AppVeyorYML --> Install
    AppVeyorYML --> Build
    AppVeyorYML --> TestScript
```

**Sources:** [.appveyor.yml:1-45]()

## Build Matrix Configuration

AppVeyor executes a 2x1 matrix of builds, testing two compiler toolchains against Python package tasks:

| Matrix Cell | Compiler | Task | Purpose |
|-------------|----------|------|---------|
| 1 | MSVC | python | Build Python package with Microsoft Visual C++ compiler |
| 2 | MinGW | python | Build Python package with MinGW-w64 GCC compiler |

Both configurations target:
- **Python version**: 3.9 (configurable via `CONFIGURATION` variable)
- **Platform**: x64 only
- **Operating System**: Windows Server 2016 (Visual Studio 2017 image)

The environment matrix is defined in [.appveyor.yml:13-18]():

```yaml
environment:
  matrix:
    - COMPILER: MSVC
      TASK: python
    - COMPILER: MINGW
      TASK: python
```

**Sources:** [.appveyor.yml:13-18]()

## Environment Setup Process

```mermaid
graph TB
    Start["AppVeyor VM Start"]
    
    subgraph "Install Phase"
        Submodules["git submodule update --init --recursive<br/>Fetch external_libs"]
        SetPath["Add MinGW to PATH<br/>C:\mingw-w64\x86_64-8.1.0-posix-seh-rt_v6-rev0\mingw64\bin"]
        SetPythonVer["PYTHON_VERSION = CONFIGURATION"]
        
        PSBlock["PowerShell Environment Setup"]
        SetAppVeyor["APPVEYOR = 'true'"]
        SetParallel["CMAKE_BUILD_PARALLEL_LEVEL = 4"]
        SetMiniconda["MINICONDA = C:\Miniconda3-x64"]
        UpdatePath["PATH = MINICONDA + MINICONDA\Scripts + PATH"]
        SetSourceDir["BUILD_SOURCESDIRECTORY = APPVEYOR_BUILD_FOLDER"]
        SetArtifactDir["BUILD_ARTIFACTSTAGINGDIRECTORY = APPVEYOR_BUILD_FOLDER/artifacts"]
    end
    
    subgraph "Test Script Phase"
        CondaConfig1["conda config --remove channels defaults"]
        CondaConfig2["conda config --add channels nodefaults"]
        CondaConfig3["conda config --add channels conda-forge"]
        CondaConfig4["conda config --set channel_priority strict"]
        CondaInit["conda init powershell"]
        ExecutePS["powershell.exe -ExecutionPolicy Bypass<br/>-File .ci\test-windows.ps1"]
    end
    
    Start --> Submodules
    Submodules --> SetPath
    SetPath --> SetPythonVer
    SetPythonVer --> PSBlock
    
    PSBlock --> SetAppVeyor
    SetAppVeyor --> SetParallel
    SetParallel --> SetMiniconda
    SetMiniconda --> UpdatePath
    UpdatePath --> SetSourceDir
    SetSourceDir --> SetArtifactDir
    
    SetArtifactDir --> CondaConfig1
    CondaConfig1 --> CondaConfig2
    CondaConfig2 --> CondaConfig3
    CondaConfig3 --> CondaConfig4
    CondaConfig4 --> CondaInit
    CondaInit --> ExecutePS
```

### Key Environment Variables

The PowerShell block in [.appveyor.yml:26-34]() configures critical environment variables:

| Variable | Value | Purpose |
|----------|-------|---------|
| `APPVEYOR` | `"true"` | Flag indicating AppVeyor environment |
| `CMAKE_BUILD_PARALLEL_LEVEL` | `4` | CMake parallel compilation jobs |
| `MINICONDA` | `C:\Miniconda3-x64` | Miniconda installation path |
| `PATH` | `$MINICONDA;$MINICONDA\Scripts;...` | Add conda to PATH |
| `BUILD_SOURCESDIRECTORY` | `$APPVEYOR_BUILD_FOLDER` | Source root (Azure DevOps compatibility) |
| `BUILD_ARTIFACTSTAGINGDIRECTORY` | `$APPVEYOR_BUILD_FOLDER/artifacts` | Artifact output location |

**Note**: The `BUILD_SOURCESDIRECTORY` and `BUILD_ARTIFACTSTAGINGDIRECTORY` variables maintain compatibility with the original Azure DevOps-based CI system, as documented in [.appveyor.yml:33-34]().

**Sources:** [.appveyor.yml:22-34]()

## Conda Environment Configuration

Before executing tests, AppVeyor configures conda to use only the `conda-forge` channel with strict priority:

```yaml
test_script:
  - conda config --remove channels defaults
  - conda config --add channels nodefaults
  - conda config --add channels conda-forge
  - conda config --set channel_priority strict
  - conda init powershell
  - powershell.exe -ExecutionPolicy Bypass -File %APPVEYOR_BUILD_FOLDER%\.ci\test-windows.ps1
```

This configuration ensures:
1. **Reproducibility**: Removes default Anaconda channels to prevent version conflicts
2. **Open Source**: Uses `conda-forge` community packages exclusively
3. **Determinism**: Strict priority prevents package mixing across channels
4. **PowerShell Integration**: Initializes conda for PowerShell execution

**Sources:** [.appveyor.yml:38-44]()

## Build and Test Execution Flow

```mermaid
graph TB
    CondaSetup["Conda Channel Configuration<br/>conda-forge only, strict priority"]
    
    CondaInit["conda init powershell<br/>Initialize PowerShell integration"]
    
    LaunchPS["powershell.exe -ExecutionPolicy Bypass<br/>-File .ci\test-windows.ps1"]
    
    TestWindowsPS[".ci\test-windows.ps1<br/>Windows-specific CI orchestration"]
    
    subgraph "Executed by test-windows.ps1"
        DetectCompiler["Detect COMPILER variable<br/>MSVC or MINGW"]
        DetectTask["Detect TASK variable<br/>python"]
        
        SetupEnv["Setup build environment<br/>Compiler paths, Python version"]
        
        BuildPackage["Build Python package<br/>Different methods for MSVC/MinGW"]
        
        RunTests["Execute test suite<br/>pytest or R CMD check"]
        
        CollectArtifacts["Collect build artifacts<br/>to BUILD_ARTIFACTSTAGINGDIRECTORY"]
    end
    
    CondaSetup --> CondaInit
    CondaInit --> LaunchPS
    LaunchPS --> TestWindowsPS
    
    TestWindowsPS --> DetectCompiler
    DetectCompiler --> DetectTask
    DetectTask --> SetupEnv
    SetupEnv --> BuildPackage
    BuildPackage --> RunTests
    RunTests --> CollectArtifacts
```

### Build Process Details

The `build: false` directive in [.appveyor.yml:36]() disables AppVeyor's automatic MSBuild invocation. Instead, the build process is delegated to `.ci\test-windows.ps1`, which:

1. **Compiler Selection**: Chooses build method based on `COMPILER` environment variable
   - `MSVC`: Uses Visual Studio toolchain via `CMake` with appropriate generators
   - `MINGW`: Uses MinGW-w64 GCC toolchain already added to PATH in [.appveyor.yml:24]()

2. **Task Execution**: Routes to appropriate build and test logic based on `TASK` variable
   - `python`: Builds Python package using `scikit-build-core` (see [pyproject.toml](#5.2))

3. **Artifact Collection**: Stores build outputs in `BUILD_ARTIFACTSTAGINGDIRECTORY`
   - Compiled libraries (`.dll` files)
   - Python wheels (`.whl` files)
   - Test results and logs

**Sources:** [.appveyor.yml:36](), [.appveyor.yml:38-44](), [.appveyor.yml:24]()

## Integration with Shared CI Infrastructure

AppVeyor leverages LightGBM's shared CI script system, specifically designed to provide consistent build and test orchestration across all platforms:

```mermaid
graph LR
    subgraph "Platform-Specific Entry Points"
        AppVeyorYML[".appveyor.yml<br/>test_script section"]
        TestWindowsPS[".ci/test-windows.ps1<br/>PowerShell wrapper"]
    end
    
    subgraph "Shared CI Scripts (Cross-Platform)"
        TestSh[".ci/test.sh<br/>Bash orchestrator<br/>Importance: 371"]
        SetupSh[".ci/setup.sh<br/>Environment setup<br/>Compiler installation"]
    end
    
    subgraph "Build Scripts"
        BuildPython["build-python.sh<br/>Python package builder"]
        CMakeLists["CMakeLists.txt<br/>C++ build configuration<br/>Importance: 350"]
    end
    
    AppVeyorYML --> TestWindowsPS
    TestWindowsPS --> TestSh
    TestWindowsPS --> SetupSh
    
    TestSh --> BuildPython
    BuildPython --> CMakeLists
    
    SetupSh --> BuildPython
```

### Script Responsibilities

| Script | Platform | Purpose |
|--------|----------|---------|
| `.ci\test-windows.ps1` | Windows only | PowerShell wrapper that translates Windows environment to Unix-like shell scripts |
| `.ci/test.sh` | All platforms | Main build/test router, reads `TASK` and `COMPILER` variables |
| `.ci/setup.sh` | All platforms | Installs compilers, dependencies, sets up build environment |
| `build-python.sh` | All platforms | Builds Python package using `scikit-build-core` |

This architecture ensures that Windows builds use the same core logic as Linux/macOS builds, with only a thin PowerShell translation layer. The high importance score of `.ci/test.sh` (371) reflects its central role in orchestrating all CI builds.

**Sources:** [.appveyor.yml:38-44]()

## Version Management

The AppVeyor build version is configured in [.appveyor.yml:1]() as:

```yaml
version: 4.6.0.99.{build}
```

This format combines:
- **Package version**: `4.6.0.99` - matches [VERSION.txt:1]() and is the development version
- **Build number**: `{build}` - AppVeyor's auto-incrementing build counter

The development version `4.6.0.99` follows semantic versioning with `.99` indicating pre-release status. This version is synchronized across:
- [VERSION.txt:1]() - Central version file
- [python-package/pyproject.toml:34]() - Python package metadata
- [R-package/configure:3]() and [R-package/configure:610]() - R package configuration

**Sources:** [.appveyor.yml:1](), [VERSION.txt:1](), [python-package/pyproject.toml:34]()

## Branch and Pull Request Policy

AppVeyor builds are triggered for:

```yaml
branches:
  only:
    - master
```

As configured in [.appveyor.yml:8-11](), this policy:
- **Triggers builds for**: 
  - Commits pushed to `master` branch
  - Pull requests targeting `master` branch (AppVeyor default behavior)
- **Skips builds for**: 
  - All other branches (feature branches, release branches)
  - Tags and releases

This conservative approach minimizes Windows CI resource consumption while ensuring all code merged to master is validated on Windows with both MSVC and MinGW compilers.

**Sources:** [.appveyor.yml:8-11]()

## Shallow Clone Optimization

The configuration uses [.appveyor.yml:20]() to set:

```yaml
clone_depth: 5
```

This performs a shallow clone fetching only the 5 most recent commits, which:
- **Reduces clone time**: Especially important for the large LightGBM repository
- **Saves disk space**: On AppVeyor's temporary VMs
- **Sufficient for CI**: Tests don't require full repository history

The depth of 5 provides a balance between performance and having enough history for `git describe` operations and merge base detection in pull request builds.

**Sources:** [.appveyor.yml:20]()

## Windows-Specific Compiler Configuration

### MinGW-w64 Path Setup

AppVeyor pre-installs MinGW-w64 on the Visual Studio 2017 image. The installation path is added to `PATH` in [.appveyor.yml:24]():

```yaml
- set PATH=C:\mingw-w64\x86_64-8.1.0-posix-seh-rt_v6-rev0\mingw64\bin;%PATH%
```

This specific path indicates:
- **Architecture**: `x86_64` (64-bit)
- **GCC version**: 8.1.0
- **Threading model**: `posix` (POSIX threads for better C++11 compatibility)
- **Exception handling**: `seh` (Structured Exception Handling, native Windows mechanism)
- **Runtime**: `rt_v6-rev0` (MinGW-w64 runtime version 6, revision 0)

### MSVC Toolchain

For the `COMPILER: MSVC` configuration, the Visual Studio 2017 toolchain is automatically available through the base image. No explicit PATH manipulation is needed because:
- Visual Studio 2017 is pre-installed on the `image: Visual Studio 2017` environment
- CMake automatically detects Visual Studio generators
- The build scripts invoke CMake with appropriate generator selection

**Sources:** [.appveyor.yml:3](), [.appveyor.yml:24]()

## Platform Targeting

The configuration explicitly targets 64-bit Windows only:

```yaml
platform: x64
```

This decision in [.appveyor.yml:4]() means:
- **No 32-bit (x86) builds**: Reflects declining relevance of 32-bit Windows
- **Simplified testing**: Reduces matrix size and build time
- **Resource efficiency**: Focuses CI resources on the dominant platform

Note that this differs from R package CRAN submission requirements, which historically required 32-bit Windows support. The R package team handles 32-bit testing separately for CRAN submissions, as documented in [R-package/cran-comments.md:848-861]() where they encountered 32-bit-specific test failures.

**Sources:** [.appveyor.yml:4](), [R-package/cran-comments.md:848-861]()

## Relationship to Historical Azure DevOps Migration

The environment variable names in [.appveyor.yml:31-34]() preserve compatibility with LightGBM's previous CI platform:

```yaml
$env:BUILD_SOURCESDIRECTORY = "$env:APPVEYOR_BUILD_FOLDER"
# tell scripts where to put artifacts
# (this variable name is left over from when jobs ran on Azure DevOps)
$env:BUILD_ARTIFACTSTAGINGDIRECTORY = "$env:APPVEYOR_BUILD_FOLDER/artifacts"
```

These variables (`BUILD_SOURCESDIRECTORY`, `BUILD_ARTIFACTSTAGINGDIRECTORY`) are Azure DevOps naming conventions. By mapping them to AppVeyor equivalents, the shared CI scripts in `.ci/` can remain platform-agnostic without requiring Windows-specific code paths.

This demonstrates LightGBM's migration path: Azure DevOps → AppVeyor, while maintaining script compatibility.

**Sources:** [.appveyor.yml:31-34]()

## Summary Architecture Diagram

```mermaid
graph TB
    subgraph "AppVeyor Platform"
        VM["Windows Server 2016<br/>Visual Studio 2017 Image<br/>Pre-installed: MinGW-w64, Miniconda"]
    end
    
    subgraph "Trigger Events"
        MasterPush["Push to master branch"]
        PR["Pull request to master"]
    end
    
    subgraph "Build Matrix (2 jobs)"
        Job1["Job 1: MSVC + Python 3.9"]
        Job2["Job 2: MinGW + Python 3.9"]
    end
    
    subgraph "Execution Pipeline"
        Clone["Shallow clone (depth=5)<br/>+ git submodules"]
        SetupEnv["Environment Setup<br/>PATH, conda, variables"]
        TestScript[".ci\test-windows.ps1<br/>PowerShell orchestrator"]
        SharedCI[".ci/test.sh + .ci/setup.sh<br/>Shared CI logic"]
        BuildTest["Build + Test<br/>Python package with pytest"]
        Artifacts["Collect artifacts<br/>.whl, .dll, logs"]
    end
    
    MasterPush --> VM
    PR --> VM
    
    VM --> Job1
    VM --> Job2
    
    Job1 --> Clone
    Job2 --> Clone
    
    Clone --> SetupEnv
    SetupEnv --> TestScript
    TestScript --> SharedCI
    SharedCI --> BuildTest
    BuildTest --> Artifacts
```

**Sources:** [.appveyor.yml:1-45]()

---

# Page: Distributed Computing

# Distributed Computing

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

This page provides an overview of LightGBM's distributed computing capabilities, including parallelization strategies, communication infrastructure, and integration with distributed computing frameworks. For detailed information on parallelization algorithms and communication protocols, see [Parallelization and Communication](#7.1). For framework-specific integration details (Dask, Spark, Ray, Mars), see [Framework Integrations](#7.2).

LightGBM supports distributed training across multiple machines to handle large-scale datasets and accelerate model training. The distributed architecture enables linear speedup while maintaining model accuracy.

## Distributed Learning Architecture

LightGBM's distributed learning system consists of three main layers: the parallelization strategy layer, the communication layer, and the framework integration layer.

```mermaid
graph TB
    subgraph "User Layer"
        PythonDask["Python Dask API<br/>lightgbm.dask"]
        SynapseML["SynapseML<br/>Spark Integration"]
        RayTune["Ray Tune"]
        CLI["LightGBM CLI"]
    end
    
    subgraph "Parallelization Strategy Layer"
        DataParallel["Data Parallel<br/>tree_learner=data"]
        FeatureParallel["Feature Parallel<br/>tree_learner=feature"]
        VotingParallel["Voting Parallel<br/>tree_learner=voting"]
    end
    
    subgraph "Communication Layer"
        NetworkAbstraction["Network Class<br/>Network::Init()"]
        SocketLinker["Socket Communication<br/>TCP/IP"]
        MPILinker["MPI Communication<br/>Message Passing"]
    end
    
    subgraph "Core Boosting Layer"
        GBDT["GBDT::Init()<br/>GBDT::TrainOneIter()"]
        TreeLearner["TreeLearner::Train()"]
        Dataset["Dataset<br/>Local Data Chunks"]
    end
    
    PythonDask --> DataParallel
    SynapseML --> SocketLinker
    RayTune --> SocketLinker
    CLI --> DataParallel
    CLI --> MPILinker
    
    DataParallel --> TreeLearner
    FeatureParallel --> TreeLearner
    VotingParallel --> TreeLearner
    
    TreeLearner --> NetworkAbstraction
    NetworkAbstraction --> SocketLinker
    NetworkAbstraction --> MPILinker
    
    TreeLearner --> Dataset
    GBDT --> TreeLearner
    
    SocketLinker --> GBDT
    MPILinker --> GBDT
```

**Sources:** [src/boosting/gbdt.cpp:113-118](), [docs/Parallel-Learning-Guide.rst:10-45](), [README.md:25-31]()

## Parallelization Strategies

LightGBM provides three distributed learning algorithms optimized for different data characteristics. The choice depends on the dataset dimensions.

### Strategy Selection Matrix

| Data Characteristics | #data is small | #data is large |
|---------------------|----------------|----------------|
| **#features is small** | Feature Parallel | Data Parallel |
| **#features is large** | Feature Parallel | Voting Parallel |

### Configuration

Each strategy is configured via the `tree_learner` parameter:

- **Data Parallel** (`tree_learner=data`): Optimized for datasets with many rows but relatively few features
- **Feature Parallel** (`tree_learner=feature`): Optimized for datasets with many features
- **Voting Parallel** (`tree_learner=voting`): Optimized for datasets large in both dimensions

```mermaid
graph LR
    subgraph "Data Parallel Strategy"
        D1["Machine 1<br/>Data Partition 1"]
        D2["Machine 2<br/>Data Partition 2"]
        D3["Machine 3<br/>Data Partition 3"]
        DSync["Histogram<br/>AllReduce"]
        
        D1 --> DSync
        D2 --> DSync
        D3 --> DSync
    end
    
    subgraph "Feature Parallel Strategy"
        F1["Machine 1<br/>Feature Partition 1"]
        F2["Machine 2<br/>Feature Partition 2"]
        F3["Machine 3<br/>Feature Partition 3"]
        FSync["Best Split<br/>AllReduce"]
        
        F1 --> FSync
        F2 --> FSync
        F3 --> FSync
    end
    
    subgraph "Voting Parallel Strategy"
        V1["Machine 1<br/>Local Tree"]
        V2["Machine 2<br/>Local Tree"]
        V3["Machine 3<br/>Local Tree"]
        VSync["Vote & Merge<br/>Global Tree"]
        
        V1 --> VSync
        V2 --> VSync
        V3 --> VSync
    end
```

**Sources:** [docs/Parallel-Learning-Guide.rst:15-40](), [src/boosting/gbdt.cpp:188-194]()

## Communication Infrastructure

LightGBM abstracts network communication through the `Network` class, supporting two communication backends: socket-based TCP/IP and MPI.

### Network Initialization and Configuration

The distributed training setup requires network initialization before boosting begins. This is handled differently depending on the execution context.

```mermaid
graph TB
    subgraph "Network Configuration Flow"
        AppInit["Application::InitTrain()"]
        NetworkInit["Network::Init(config)"]
        CheckMachines["Check num_machines()"]
        SetupComm["Setup Communication<br/>Socket or MPI"]
        SyncParams["Sync Parameters<br/>GlobalSyncUpByMin()"]
    end
    
    subgraph "Communication Backends"
        SocketBackend["Socket Backend<br/>machines parameter<br/>TCP/IP ports"]
        MPIBackend["MPI Backend<br/>machinefile parameter<br/>MPI ranks"]
    end
    
    AppInit --> NetworkInit
    NetworkInit --> CheckMachines
    CheckMachines --> SetupComm
    SetupComm --> SocketBackend
    SetupComm --> MPIBackend
    SetupComm --> SyncParams
    
    subgraph "Worker Coordination Patterns"
        AllReduce["AllReduce<br/>Histogram Aggregation"]
        Broadcast["Broadcast<br/>Tree Structure Sync"]
        AllGather["AllGather<br/>Gradient Communication"]
    end
    
    SyncParams --> AllReduce
    SyncParams --> Broadcast
    SyncParams --> AllGather
```

**Sources:** [src/application/application.cpp:176-186](), [src/boosting/gbdt.cpp:191-194](), [docs/Parallel-Learning-Guide.rst:158-196]()

### Key Communication Operations

The `Network` class provides several synchronization primitives used during distributed training:

- **`Network::Init(config)`**: Initializes the network layer with configuration
- **`Network::num_machines()`**: Returns the number of worker machines
- **`Network::rank()`**: Returns the current machine's rank (0 to num_machines-1)
- **`Network::GlobalSyncUpByMin(value)`**: Synchronizes a value across all workers using minimum
- **`Network::GlobalSyncUpByMean(value)`**: Synchronizes a value across all workers using mean

**Sources:** [src/boosting/gbdt.cpp:321-323](), [src/application/application.cpp:103-105](), [src/application/application.cpp:180-185]()

## Framework Integrations

LightGBM integrates with multiple distributed computing frameworks, each providing different abstraction levels and use cases.

### Integration Architecture Overview

```mermaid
graph TB
    subgraph "High-Level Frameworks"
        Dask["Dask<br/>lightgbm.dask<br/>Python native"]
        Spark["Apache Spark<br/>SynapseML<br/>Scala/PySpark"]
        Ray["Ray Tune<br/>lightgbm_ray<br/>Distributed tuning"]
        Mars["Mars<br/>Tensor framework"]
        Kubeflow["Kubeflow<br/>Kubernetes operator"]
    end
    
    subgraph "LightGBM Core API"
        PythonAPI["Python API<br/>lightgbm.train()"]
        CAPI["C API<br/>LGBM_BoosterCreate"]
        NetworkLayer["Network Layer<br/>Socket/MPI"]
    end
    
    subgraph "Worker Setup"
        DaskWorker["Dask Workers<br/>Task-based"]
        SparkExecutor["Spark Executors<br/>JVM-based"]
        RayWorker["Ray Actors<br/>Python processes"]
    end
    
    Dask --> PythonAPI
    Spark --> NetworkLayer
    Ray --> PythonAPI
    Mars --> PythonAPI
    Kubeflow --> CAPI
    
    Dask --> DaskWorker
    Spark --> SparkExecutor
    Ray --> RayWorker
    
    DaskWorker --> NetworkLayer
    SparkExecutor --> NetworkLayer
    RayWorker --> NetworkLayer
```

### Integration Characteristics

| Framework | Maintained By | Language | Communication Method | Use Case |
|-----------|--------------|----------|---------------------|----------|
| **Dask** | LightGBM maintainers | Python | Socket (auto-configured) | Python-native distributed workflows |
| **SynapseML** | Microsoft (external) | Scala/PySpark | Socket | Spark ML pipelines |
| **Ray** | Ray community (external) | Python | Socket | Distributed hyperparameter tuning |
| **Mars** | Mars community (external) | Python | Socket | Tensor-based workflows |
| **Kubeflow** | Kubeflow community (external) | Various | Socket/MPI | Kubernetes deployments |

**Sources:** [README.md:100-111](), [docs/Parallel-Learning-Guide.rst:42-67]()

### Dask Integration Details

The Dask integration is the most tightly integrated framework, maintained directly by LightGBM developers. It uses Dask's distributed scheduler to coordinate LightGBM workers.

**Key Classes:**
- `lightgbm.dask.DaskLGBMClassifier`
- `lightgbm.dask.DaskLGBMRegressor`
- `lightgbm.dask.DaskLGBMRanker`

**Worker Setup Process:**
1. Dask client distributes data partitions to workers
2. LightGBM establishes network connections between workers
3. Data partitions are concatenated on each worker
4. Standard LightGBM distributed training proceeds
5. Final model is collected and returned to client

**Sources:** [docs/Parallel-Learning-Guide.rst:59-196]()

## Performance Characteristics

Distributed LightGBM achieves near-linear speedup with proper configuration. Experimental results demonstrate this scalability.

### Speedup with Increasing Machines

The following table shows results from distributed training on a 1.7 billion record dataset with 67 features:

| #Machines | Time per Tree | Memory per Machine | Speedup Factor |
|-----------|---------------|-------------------|----------------|
| 1         | 627.8 s       | 176 GB            | 1.0×           |
| 2         | 311 s         | 87 GB             | 2.0×           |
| 4         | 156 s         | 43 GB             | 4.0×           |
| 8         | 80 s          | 22 GB             | 7.8×           |
| 16        | 42 s          | 11 GB             | 14.9×          |

These results demonstrate:
- **Linear speedup**: Near-perfect scaling with added machines
- **Memory efficiency**: Memory usage per machine decreases proportionally
- **Data parallel strategy**: Used for datasets with many rows (tree_learner=data)

**Sources:** [docs/Experiments.rst:177-242](), [docs/Parallel-Learning-Guide.rst:220-223]()

### Configuration Recommendations

For optimal distributed performance:

1. **Data Partitioning**: Ensure each worker has roughly equal amounts of data
2. **Network Configuration**: Use high-bandwidth, low-latency networks (RDMA recommended for HPC)
3. **Thread Allocation**: Allocate at least 2 threads per Dask worker for communication and computation overlap
4. **Memory Management**: Monitor memory usage to avoid disk spilling
5. **Parameter Synchronization**: Network automatically synchronizes random seeds for reproducibility

**Sources:** [docs/Parallel-Learning-Guide.rst:82-106](), [docs/Experiments.rst:201-210]()

## Key Configuration Parameters

Essential parameters for distributed training:

| Parameter | Values | Description |
|-----------|--------|-------------|
| `tree_learner` | `serial`, `data`, `feature`, `voting` | Parallelization strategy |
| `machines` | `host1:port1,host2:port2,...` | Socket communication endpoints |
| `local_listen_port` | Integer (default: random) | Port for listening to other workers |
| `num_machines` | Integer | Total number of worker machines |
| `machine_list_file` | File path | Alternative to `machines` parameter |

**Important Notes:**
- `tree_learner=serial` is used for single-machine training (default)
- `tree_learner=feature` is not supported in the C API and raises a fatal error
- Socket communication uses random ports by default; specify `machines` parameter for firewall configurations
- MPI communication requires a machine file and is initialized through environment

**Sources:** [src/boosting/gbdt.cpp:188-194](), [docs/Parallel-Learning-Guide.rst:163-196](), [src/application/application.cpp:176-186]()

## Limitations and Constraints

1. **Feature Parallel in C API**: Not supported; raises fatal error if attempted
2. **Single Machine Auto-Switch**: Automatically switches to serial learning if `num_machines() == 1`
3. **Network Initialization**: Must call `Network::Init()` before distributed training begins
4. **Data Alignment**: All workers must have compatible bin mappers for the same features
5. **Firewall Requirements**: Socket mode requires open TCP ports between all workers

**Sources:** [src/boosting/gbdt.cpp:188-194](), [docs/FAQ.rst:134-152]()

---

# Page: Parallelization and Communication

# Parallelization and Communication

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

This page documents LightGBM's distributed training infrastructure, including the three parallelization strategies (data parallel, feature parallel, and voting parallel), communication protocols (socket and MPI), and worker coordination patterns for histogram aggregation and tree structure synchronization.

For information about framework-specific distributed training integrations (Dask, Spark, Ray), see [Framework Integrations](#7.2). For the core GBDT algorithm that orchestrates these parallel learners, see [C API and GBDT Implementation](#2.1).

## Parallelization Strategies

LightGBM implements three distinct parallel tree learning algorithms, each optimized for different data characteristics. The strategy is selected via the `tree_learner` parameter.

### Strategy Selection Matrix

| Data Characteristics | Recommended Strategy | Parameter Value |
|---------------------|---------------------|-----------------|
| Small #features, Small #data | Feature Parallel | `tree_learner=feature` |
| Small #features, Large #data | Data Parallel | `tree_learner=data` |
| Large #features, Small #data | Feature Parallel | `tree_learner=feature` |
| Large #features, Large #data | Voting Parallel | `tree_learner=voting` |

**Sources:** [docs/Parallel-Learning-Guide.rst:15-40]()

### Tree Learner Architecture

```mermaid
graph TB
    subgraph "GBDT Boosting Layer"
        GBDT["GBDT::Init()<br/>src/boosting/gbdt.cpp"]
        TreeLearnerFactory["TreeLearner::CreateTreeLearner()"]
    end
    
    subgraph "Tree Learner Implementations"
        SerialLearner["SerialTreeLearner<br/>Serial (single machine)"]
        DataParallelLearner["DataParallelTreeLearner<br/>Parallel across rows"]
        FeatureParallelLearner["FeatureParallelTreeLearner<br/>Parallel across columns"]
        VotingParallelLearner["VotingParallelTreeLearner<br/>Hybrid approach"]
    end
    
    subgraph "Configuration"
        Config["config_.tree_learner<br/>serial | data | feature | voting"]
        DeviceType["config_.device_type<br/>cpu | cuda"]
    end
    
    subgraph "Communication Layer"
        Network["Network<br/>include/LightGBM/network.h"]
        SocketLinker["Socket Communication<br/>TCP/IP"]
        MPILinker["MPI Communication<br/>Message Passing"]
    end
    
    GBDT --> TreeLearnerFactory
    Config --> TreeLearnerFactory
    DeviceType --> TreeLearnerFactory
    
    TreeLearnerFactory --> SerialLearner
    TreeLearnerFactory --> DataParallelLearner
    TreeLearnerFactory --> FeatureParallelLearner
    TreeLearnerFactory --> VotingParallelLearner
    
    DataParallelLearner --> Network
    FeatureParallelLearner --> Network
    VotingParallelLearner --> Network
    
    Network --> SocketLinker
    Network --> MPILinker
```

**Sources:** [src/boosting/gbdt.cpp:113-118](), [docs/Parallel-Learning-Guide.rst:15-40]()

### Data Parallel Strategy

In data parallel mode, each worker holds the complete feature set but only a subset of the data rows. During histogram construction, workers build local histograms on their data subset, then merge via AllReduce operations.

**Use case:** Large number of rows, manageable number of features (e.g., Criteo dataset with 1.7 billion rows, 67 features)

**Key characteristic:** Linear speedup with number of machines when data volume is the bottleneck

**Sources:** [docs/Parallel-Learning-Guide.rst:222-223](), [docs/Experiments.rst:186-200]()

### Feature Parallel Strategy

In feature parallel mode, each worker holds all data rows but only a subset of features. Workers independently find best splits for their features, then communicate to determine the global best split.

**Use case:** Large number of features, smaller datasets

**Warning:** Not supported via C API according to codebase constraints

**Sources:** [src/boosting/gbdt.cpp:188-189](), [docs/Parallel-Learning-Guide.rst:15-40]()

### Voting Parallel Strategy

Voting parallel combines aspects of both data and feature parallelism for scenarios with large dimensions in both rows and columns.

**Use case:** Both large #rows and large #features

**Sources:** [docs/Parallel-Learning-Guide.rst:15-40]()

## Communication Layers

LightGBM provides two communication backends with different tradeoffs for network protocols and deployment environments.

### Communication Layer Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        GBDT["GBDT::Boosting()"]
        TreeLearner["TreeLearner<br/>(Parallel implementations)"]
    end
    
    subgraph "Network Abstraction"
        NetworkInit["Network::Init(config_)"]
        NetworkNumMachines["Network::num_machines()"]
        NetworkRank["Network::rank()"]
        NetworkGlobalSync["Network::GlobalSyncUpByMean()"]
        NetworkGlobalSyncMin["Network::GlobalSyncUpByMin()"]
    end
    
    subgraph "Communication Backends"
        SocketBackend["Socket Linker<br/>TCP/IP based<br/>Default"]
        MPIBackend["MPI Linker<br/>Message Passing Interface<br/>HPC environments"]
    end
    
    subgraph "Configuration Parameters"
        MachinesParam["machines parameter<br/>comma-delimited list<br/>host:port,host:port,..."]
        MachineFileParam["machinefile parameter<br/>for MPI"]
        LocalListenPort["local_listen_port<br/>for socket communication"]
    end
    
    GBDT --> TreeLearner
    TreeLearner --> NetworkInit
    TreeLearner --> NetworkNumMachines
    TreeLearner --> NetworkRank
    TreeLearner --> NetworkGlobalSync
    
    NetworkInit --> SocketBackend
    NetworkInit --> MPIBackend
    
    MachinesParam --> SocketBackend
    LocalListenPort --> SocketBackend
    MachineFileParam --> MPIBackend
```

**Sources:** [src/application/application.cpp:176-186](), [src/boosting/gbdt.cpp:191-194](), [docs/Parallel-Learning-Guide.rst:156-196]()

### Socket Communication (Default)

Socket-based communication uses TCP/IP for worker coordination. This is the default and most flexible option.

**Configuration via `machines` parameter:**
```
machines = "10.0.1.0:12401,10.0.2.0:12402,10.0.3.0:15000"
```

Each entry specifies `hostname_or_ip:port` for one worker. When multiple Dask workers run on the same physical host, multiple entries with different ports are required.

**Random port allocation:** If `machines` is not specified, LightGBM randomly selects open ports. For firewall-restricted environments, explicit port specification via `machines` is required.

**Sources:** [docs/Parallel-Learning-Guide.rst:156-196]()

### MPI Communication

MPI (Message Passing Interface) communication is optimized for HPC environments with dedicated MPI infrastructure.

**Configuration via `machinefile` parameter:** Points to a file listing worker hosts

**Selection:** Determined at runtime based on whether MPI libraries are available and configured

**Sources:** [docs/Parallel-Learning-Guide.rst:156-196](), [README.md:177]()

## Worker Coordination and Initialization

### Network Initialization Sequence

```mermaid
sequenceDiagram
    participant App as Application::InitTrain()
    participant Net as Network::Init()
    participant GBDT as GBDT::Init()
    participant Sync as Network::GlobalSyncUpByMin()
    participant TreeLearner as TreeLearner
    
    App->>Net: Check config_.is_parallel
    Net->>Net: Initialize socket/MPI backend
    Net->>Net: Establish worker connections
    Note over Net: Each worker gets unique rank<br/>0 to num_machines-1
    
    App->>Sync: Sync feature_fraction_seed
    Sync-->>App: Globally consistent seed
    
    App->>Sync: Sync feature_fraction
    Sync-->>App: Globally consistent fraction
    
    App->>Sync: Sync drop_seed
    Sync-->>App: Globally consistent seed
    
    App->>GBDT: Init with config, data, objective
    
    GBDT->>GBDT: Check Network::num_machines()
    alt num_machines == 1
        GBDT->>GBDT: Force tree_learner = "serial"
        Note over GBDT: Warning: switching to serial mode
    end
    
    GBDT->>TreeLearner: CreateTreeLearner(config_.tree_learner)
    TreeLearner->>TreeLearner: Init(train_data, is_constant_hessian)
```

**Sources:** [src/application/application.cpp:175-214](), [src/boosting/gbdt.cpp:59-168]()

### Parameter Synchronization

To ensure deterministic behavior across workers, critical parameters are synchronized during initialization:

| Parameter | Sync Function | Purpose |
|-----------|--------------|---------|
| `feature_fraction_seed` | `Network::GlobalSyncUpByMin()` | Consistent random feature selection |
| `feature_fraction` | `Network::GlobalSyncUpByMin()` | Consistent feature sampling rate |
| `drop_seed` | `Network::GlobalSyncUpByMin()` | Consistent dropout behavior |
| `data_random_seed` | `Network::GlobalSyncUpByMin()` | Consistent data partitioning |
| Automatic init score | `Network::GlobalSyncUpByMean()` | Average initial score across workers |

**Sources:** [src/application/application.cpp:103-105](), [src/application/application.cpp:180-186](), [src/boosting/gbdt.cpp:316-325]()

## Histogram Aggregation

Histogram aggregation is the core communication-intensive operation in parallel tree learning. Each worker builds local histograms, which are then combined across workers.

### Histogram Construction and Aggregation Pattern

```mermaid
graph TB
    subgraph "Worker 0"
        Data0["Local Data Subset<br/>rows 0-N/k"]
        LocalHist0["Local Histogram<br/>Feature bins → gradients/hessians"]
    end
    
    subgraph "Worker 1"
        Data1["Local Data Subset<br/>rows N/k - 2N/k"]
        LocalHist1["Local Histogram<br/>Feature bins → gradients/hessians"]
    end
    
    subgraph "Worker k-1"
        DataK["Local Data Subset<br/>rows (k-1)N/k - N"]
        LocalHistK["Local Histogram<br/>Feature bins → gradients/hessians"]
    end
    
    subgraph "Communication"
        AllReduce["AllReduce Operation<br/>Sum histograms element-wise"]
    end
    
    subgraph "All Workers"
        GlobalHist["Global Histogram<br/>Complete across all data"]
        SplitFinding["Split Finding<br/>Find best split from global histogram"]
    end
    
    Data0 --> LocalHist0
    Data1 --> LocalHist1
    DataK --> LocalHistK
    
    LocalHist0 --> AllReduce
    LocalHist1 --> AllReduce
    LocalHistK --> AllReduce
    
    AllReduce --> GlobalHist
    GlobalHist --> SplitFinding
```

**Description:** In data parallel mode, each worker constructs histograms over its local data partition. The `AllReduce` collective operation sums histogram bins across all workers, producing a global histogram equivalent to processing all data on a single machine.

**Sources:** [docs/Parallel-Learning-Guide.rst:10-40](), [src/boosting/gbdt.cpp:228-243]()

### Gradient and Hessian Communication

For data parallel learning, gradients and hessians are computed locally but must be aggregated for histogram construction:

**Bagging by query scenario:**
```cpp
// src/boosting/gbdt.cpp:236-238
data_sample_strategy_->Bagging(iter_, tree_learner_.get(), 
                               gradients_.data(), hessians_.data());
objective_function_->GetGradientsWithSampledQueries(
    GetTrainingScore(&num_score), 
    data_sample_strategy_->num_sampled_queries(), 
    data_sample_strategy_->sampled_query_indices(), 
    gradients_pointer_, hessians_pointer_);
```

**Standard scenario:**
```cpp
// src/boosting/gbdt.cpp:240-242
objective_function_->GetGradients(GetTrainingScore(&num_score), 
                                  gradients_pointer_, hessians_pointer_);
```

**Sources:** [src/boosting/gbdt.cpp:228-243](), [src/boosting/gbdt.h:569-573]()

## Tree Structure Synchronization

After determining the best split on each node, the tree structure must be synchronized across all workers to ensure consistent model state.

### Tree Structure Broadcast Pattern

```mermaid
graph LR
    subgraph "Master Worker (rank 0)"
        TreeStructMaster["Tree Structure<br/>split decisions, leaf values"]
    end
    
    subgraph "Communication"
        Broadcast["Broadcast Operation<br/>One-to-all distribution"]
    end
    
    subgraph "Worker 1"
        TreeStruct1["Tree Structure Copy"]
    end
    
    subgraph "Worker 2"
        TreeStruct2["Tree Structure Copy"]
    end
    
    subgraph "Worker k-1"
        TreeStructK["Tree Structure Copy"]
    end
    
    TreeStructMaster --> Broadcast
    Broadcast --> TreeStruct1
    Broadcast --> TreeStruct2
    Broadcast --> TreeStructK
```

**Description:** The `Broadcast` pattern distributes the finalized tree structure from the master worker (typically rank 0) to all other workers, ensuring all workers have identical model state for the next iteration.

**Sources:** [docs/Parallel-Learning-Guide.rst:10-40]()

## Score Updater and Distributed State

Each worker maintains local score state that must be kept consistent during distributed training.

### Score Updater Architecture

```mermaid
graph TB
    subgraph "Training Data Scoring"
        TrainScoreUpdater["train_score_updater_<br/>ScoreUpdater or CUDAScoreUpdater"]
        TrainScore["Training scores<br/>num_data × num_class array"]
    end
    
    subgraph "Validation Data Scoring"
        ValidScoreUpdaters["valid_score_updater_<br/>vector of ScoreUpdaters"]
        ValidScores["Validation scores<br/>per dataset"]
    end
    
    subgraph "Tree Learning"
        TreeLearner["tree_learner_->Train()"]
        NewTree["New Tree"]
    end
    
    subgraph "Score Update Operations"
        UpdateTrainScore["UpdateScore(tree, cur_tree_id)"]
        AddScoreTrain["train_score_updater_->AddScore()"]
        AddScoreValid["valid_score_updater_->AddScore()"]
    end
    
    TreeLearner --> NewTree
    NewTree --> UpdateTrainScore
    
    UpdateTrainScore --> AddScoreTrain
    UpdateTrainScore --> AddScoreValid
    
    AddScoreTrain --> TrainScore
    AddScoreValid --> ValidScores
    
    TrainScore --> TrainScoreUpdater
    ValidScores --> ValidScoreUpdaters
```

**Key operations:**

1. **Local score update:** Each worker updates its local data scores after each tree
2. **Consistency:** All workers must have identical trees to maintain consistent scores
3. **Bagging support:** Out-of-bag data handled separately when bagging is enabled

**Sources:** [src/boosting/gbdt.cpp:501-530](), [src/boosting/gbdt.h:532-537]()

### Bagging and Score Update Logic

```cpp
// src/boosting/gbdt.cpp:504-523
if (!data_sample_strategy_->is_use_subset()) {
    train_score_updater_->AddScore(tree_learner_.get(), tree, cur_tree_id);
    
    const data_size_t bag_data_cnt = data_sample_strategy_->bag_data_cnt();
    // Predict out-of-bag scores
    if (num_data_ - bag_data_cnt > 0) {
        #ifdef USE_CUDA
        if (config_->device_type == std::string("cuda")) {
            train_score_updater_->AddScore(tree, 
                data_sample_strategy_->cuda_bag_data_indices().RawData() + bag_data_cnt, 
                num_data_ - bag_data_cnt, cur_tree_id);
        } else {
        #endif
            train_score_updater_->AddScore(tree, 
                data_sample_strategy_->bag_data_indices().data() + bag_data_cnt, 
                num_data_ - bag_data_cnt, cur_tree_id);
        #ifdef USE_CUDA
        }
        #endif
    }
} else {
    train_score_updater_->AddScore(tree, cur_tree_id);
}
```

**Sources:** [src/boosting/gbdt.cpp:501-530]()

## Distributed Training Workflow

### Complete Training Iteration

```mermaid
sequenceDiagram
    participant GBDT as GBDT::TrainOneIter()
    participant Obj as ObjectiveFunction
    participant Sample as DataSampleStrategy
    participant TreeLearner as TreeLearner
    participant Network as Network Layer
    participant ScoreUpdate as ScoreUpdater
    
    Note over GBDT: Iteration begins
    
    GBDT->>Obj: GetGradients(scores)
    Obj-->>GBDT: gradients[], hessians[]
    
    GBDT->>Sample: Bagging(iter, gradients, hessians)
    Note over Sample: Select data subset if bagging enabled
    
    GBDT->>TreeLearner: Train(gradients, hessians)
    
    Note over TreeLearner: Build local histograms
    TreeLearner->>Network: AllReduce(local_histogram)
    Network-->>TreeLearner: global_histogram
    
    Note over TreeLearner: Find best splits from global histogram
    TreeLearner->>Network: Broadcast(tree_structure)
    Network-->>TreeLearner: synchronized tree
    
    TreeLearner-->>GBDT: new_tree
    
    GBDT->>GBDT: RenewTreeOutput(new_tree)
    GBDT->>GBDT: Shrinkage(learning_rate)
    
    GBDT->>ScoreUpdate: UpdateScore(new_tree, cur_tree_id)
    
    alt Bagging enabled
        ScoreUpdate->>ScoreUpdate: Update in-bag scores
        ScoreUpdate->>ScoreUpdate: Update out-of-bag scores separately
    else No bagging
        ScoreUpdate->>ScoreUpdate: Update all scores
    end
    
    Note over GBDT: Iteration complete
```

**Sources:** [src/boosting/gbdt.cpp:352-460](), [src/boosting/gbdt.cpp:501-530]()

## Data Partitioning for Distributed Learning

### Data Parallel Partitioning

```mermaid
graph TB
    subgraph "Full Dataset"
        FullData["Complete Dataset<br/>N rows × M features"]
    end
    
    subgraph "DatasetLoader"
        Loader["DatasetLoader::LoadFromFile()<br/>with rank and num_machines"]
    end
    
    subgraph "Worker 0 (rank=0)"
        Data0["Rows 0 to N/k<br/>All M features"]
    end
    
    subgraph "Worker 1 (rank=1)"
        Data1["Rows N/k to 2N/k<br/>All M features"]
    end
    
    subgraph "Worker k-1 (rank=k-1)"
        DataK["Rows (k-1)N/k to N<br/>All M features"]
    end
    
    FullData --> Loader
    Loader -->|rank=0, num_machines=k| Data0
    Loader -->|rank=1, num_machines=k| Data1
    Loader -->|rank=k-1, num_machines=k| DataK
```

**Implementation:**
```cpp
// src/application/application.cpp:111-118
if (config_.is_data_based_parallel) {
    // Load data for distributed training
    train_data_.reset(dataset_loader.LoadFromFile(config_.data.c_str(),
                                                   Network::rank(), 
                                                   Network::num_machines()));
} else {
    // Load data for single machine
    train_data_.reset(dataset_loader.LoadFromFile(config_.data.c_str(), 0, 1));
}
```

**Sources:** [src/application/application.cpp:103-118]()

## Network Configuration Parameters

### Key Configuration Options

| Parameter | Type | Description | Used By |
|-----------|------|-------------|---------|
| `tree_learner` | string | Parallel strategy: `serial`, `data`, `feature`, `voting` | TreeLearner selection |
| `machines` | string | Comma-delimited `host:port` list for socket communication | Socket backend |
| `local_listen_port` | int | Port for local worker to listen on | Socket backend |
| `machine_list_file` / `machinefile` | string | File containing worker host list | MPI backend |
| `num_machines` | int | Total number of workers (auto-detected in most cases) | All parallel modes |
| `is_parallel` | bool | Enable distributed training | Network initialization |
| `is_data_based_parallel` | bool | Internal flag for data parallel partitioning | Data loading |

**Sources:** [docs/Parallel-Learning-Guide.rst:156-196](), [src/application/application.cpp:176-186](), [include/LightGBM/config.h]()

## Error Handling and Validation

### Parallel Mode Validation

```cpp
// src/boosting/gbdt.cpp:188-194
if (config_.tree_learner == std::string("feature")) {
    Log::Fatal("Do not support feature parallel in c api");
}

if (Network::num_machines() == 1 && config_.tree_learner != std::string("serial")) {
    Log::Warning("Only find one worker, will switch to serial tree learner");
    config_.tree_learner = "serial";
}
```

**Validation logic:**
- Feature parallel is disabled via C API
- Single-machine deployments automatically downgrade to serial mode
- Warnings issued when configuration doesn't match detected topology

**Sources:** [src/boosting/gbdt.cpp:188-194]()

## Performance Characteristics

### Linear Speedup Results (Criteo Dataset)

From distributed experiments on a 1.7 billion row dataset:

| #Machines | Time per Tree | Memory per Machine | Speedup |
|-----------|---------------|-------------------|---------|
| 1 | 627.8 s | 176 GB | 1.0× |
| 2 | 311 s | 87 GB | 2.0× |
| 4 | 156 s | 43 GB | 4.0× |
| 8 | 80 s | 22 GB | 7.8× |
| 16 | 42 s | 11 GB | 14.9× |

**Key observations:**
- Near-linear speedup demonstrates efficient communication
- Memory consumption scales inversely with number of machines
- Communication overhead remains minimal even at 16 machines

**Sources:** [docs/Experiments.rst:177-242]()

---

This page describes the parallelization and communication infrastructure that enables LightGBM's distributed training capabilities. The three parallelization strategies (data, feature, voting) are selected based on data characteristics, while the communication layer (socket or MPI) handles worker coordination through histogram aggregation and tree structure synchronization patterns.

---

# Page: Framework Integrations

# Framework Integrations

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
- [python-package/lightgbm/basic.py](python-package/lightgbm/basic.py)
- [python-package/lightgbm/callback.py](python-package/lightgbm/callback.py)
- [python-package/lightgbm/compat.py](python-package/lightgbm/compat.py)
- [python-package/lightgbm/dask.py](python-package/lightgbm/dask.py)
- [python-package/lightgbm/engine.py](python-package/lightgbm/engine.py)
- [python-package/lightgbm/sklearn.py](python-package/lightgbm/sklearn.py)
- [tests/python_package_test/test_basic.py](tests/python_package_test/test_basic.py)
- [tests/python_package_test/test_callback.py](tests/python_package_test/test_callback.py)
- [tests/python_package_test/test_dask.py](tests/python_package_test/test_dask.py)
- [tests/python_package_test/test_engine.py](tests/python_package_test/test_engine.py)
- [tests/python_package_test/test_sklearn.py](tests/python_package_test/test_sklearn.py)
- [tests/python_package_test/utils.py](tests/python_package_test/utils.py)

</details>



## Purpose and Scope

This document describes how LightGBM integrates with distributed computing frameworks to enable training and prediction across multiple machines. It covers the architecture and usage patterns for each supported framework.

For information about LightGBM's internal distributed training mechanisms (parallelization strategies, communication protocols, and worker coordination), see [Parallelization and Communication](#7.1).

**Covered frameworks:**
- **Dask** - Native Python integration maintained by LightGBM (detailed)
- **Apache Spark** - Via SynapseML (external project)
- **Ray** - Via lightgbm_ray (external project)
- **Mars** - Via Mars integration (external project)
- **Kubeflow** - For Kubernetes deployments

---

## Integration Overview

LightGBM supports distributed training through multiple frameworks, each suited for different ecosystems and use cases. The integration approaches vary:

```mermaid
graph TB
    subgraph "Native Integration"
        Dask["Dask Integration<br/>lightgbm.dask module<br/>Maintained by LightGBM team"]
    end
    
    subgraph "External Integrations"
        Spark["Apache Spark<br/>SynapseML project<br/>Microsoft maintained"]
        Ray["Ray<br/>lightgbm_ray package<br/>Ray team maintained"]
        Mars["Mars<br/>mars-project/mars<br/>Mars team maintained"]
        Kubeflow["Kubeflow<br/>xgboost-operator<br/>Kubeflow team maintained"]
    end
    
    subgraph "LightGBM Core"
        SocketComm["Socket Communication<br/>machines parameter"]
        MPIComm["MPI Communication<br/>Optional HPC mode"]
    end
    
    Dask --> SocketComm
    Spark --> SocketComm
    Ray --> SocketComm
    Mars --> SocketComm
    Kubeflow --> SocketComm
    
    SocketComm -.alternative.-> MPIComm
```

**Framework Integration Comparison**

| Framework | Integration Type | Maintained By | Primary Use Case |
|-----------|-----------------|---------------|------------------|
| Dask | Native Python API | LightGBM team | Python data science workflows |
| Apache Spark | SynapseML library | Microsoft | Big data processing pipelines |
| Ray | lightgbm_ray package | Ray team | Distributed ML training |
| Mars | Mars tensor framework | Mars team | NumPy-like distributed computing |
| Kubeflow | Operator deployment | Kubeflow team | Kubernetes ML workflows |

Sources: [README.md:100-111](), [docs/Parallel-Learning-Guide.rst:42-57](), [python-package/lightgbm/dask.py:1-8]()

---

## Dask Integration (Native)

### Architecture Overview

The Dask integration is LightGBM's only native distributed computing framework integration, implemented in the `lightgbm.dask` module. It provides scikit-learn compatible estimators that work with Dask collections.

```mermaid
graph TB
    subgraph "User API Layer"
        DaskClassifier["DaskLGBMClassifier"]
        DaskRegressor["DaskLGBMRegressor"]
        DaskRanker["DaskLGBMRanker"]
    end
    
    subgraph "Dask Coordination"
        Client["Dask Client<br/>Task scheduler"]
        Workers["Dask Workers<br/>Distributed processes"]
        
        Client --> Workers
    end
    
    subgraph "Training Orchestration"
        TrainFunc["_train()<br/>Coordinates distributed training"]
        PredictFunc["_predict()<br/>Coordinates distributed prediction"]
        TrainPart["_train_part()<br/>Trains on worker partition"]
        PredictPart["_predict_part()<br/>Predicts on worker partition"]
        
        TrainFunc --> TrainPart
        PredictFunc --> PredictPart
    end
    
    subgraph "Worker Setup"
        PortAssign["_assign_open_ports_to_workers()<br/>Network port allocation"]
        RemoteSocket["_RemoteSocket<br/>Socket management"]
        
        PortAssign --> RemoteSocket
    end
    
    subgraph "Data Handling"
        SplitParts["_split_to_parts()<br/>Partition data"]
        Concat["_concat()<br/>Combine partitions"]
    end
    
    subgraph "LightGBM Core"
        LGBMModel["LGBMClassifier/Regressor/Ranker<br/>Base estimators"]
        NetworkParams["Network Parameters<br/>machines, local_listen_port"]
    end
    
    DaskClassifier --> TrainFunc
    DaskRegressor --> TrainFunc
    DaskRanker --> TrainFunc
    
    TrainFunc --> PortAssign
    TrainFunc --> SplitParts
    
    TrainPart --> LGBMModel
    TrainPart --> NetworkParams
    
    Workers --> TrainPart
    Workers --> PredictPart
```

Sources: [python-package/lightgbm/dask.py:1-60](), [python-package/lightgbm/dask.py:115-150]()

### Key Classes and Functions

**Estimator Classes**

The Dask integration provides three main estimator classes that mirror the standard LightGBM scikit-learn API:

- `DaskLGBMClassifier` - Binary and multiclass classification
- `DaskLGBMRegressor` - Regression tasks
- `DaskLGBMRanker` - Learning-to-rank tasks

These classes inherit from their respective base classes and add distributed training capabilities.

Sources: [python-package/lightgbm/dask.py:55-59]()

**Core Functions**

| Function | Location | Purpose |
|----------|----------|---------|
| `_train()` | [python-package/lightgbm/dask.py]() | Main distributed training orchestrator |
| `_predict()` | [python-package/lightgbm/dask.py]() | Main distributed prediction orchestrator |
| `_train_part()` | [python-package/lightgbm/dask.py:187-376]() | Trains model on single worker's data partition |
| `_predict_part()` | [python-package/lightgbm/dask.py]() | Generates predictions on single worker's partition |
| `_assign_open_ports_to_workers()` | [python-package/lightgbm/dask.py:115-149]() | Allocates network ports for worker communication |

**Helper Classes**

```mermaid
graph LR
    RemoteSocket["_RemoteSocket<br/>Socket lifecycle manager"]
    DatasetNames["_DatasetNames enum<br/>TRAINSET, SAMPLE_WEIGHT,<br/>INIT_SCORE, GROUP"]
    
    RemoteSocket --> Acquire["acquire()<br/>Bind to port"]
    RemoteSocket --> Release["release()<br/>Close socket"]
```

Sources: [python-package/lightgbm/dask.py:67-95]()

### Distributed Training Workflow

The training workflow coordinates multiple Dask workers to collectively train a single LightGBM model:

```mermaid
sequenceDiagram
    participant User
    participant DaskEstimator as DaskLGBM Estimator
    participant DaskClient as Dask Client
    participant Workers as Dask Workers
    participant TrainPart as _train_part()
    participant LGBMCore as LightGBM Core
    
    User->>DaskEstimator: fit(X, y)
    DaskEstimator->>DaskClient: Get workers
    DaskClient-->>DaskEstimator: Worker addresses
    
    DaskEstimator->>DaskClient: Assign ports to workers
    DaskClient->>Workers: _acquire_port()
    Workers-->>DaskClient: Open ports
    
    DaskEstimator->>DaskClient: Split data to workers
    DaskClient->>Workers: Distribute partitions
    
    DaskEstimator->>DaskClient: Submit training tasks
    DaskClient->>Workers: _train_part()
    
    Workers->>TrainPart: Execute with data partition
    TrainPart->>LGBMCore: Configure network params
    TrainPart->>LGBMCore: model.fit()
    
    Note over LGBMCore: Distributed training<br/>via socket communication
    
    LGBMCore-->>TrainPart: Trained model
    TrainPart->>TrainPart: Release socket
    TrainPart-->>Workers: Local model
    
    Workers-->>DaskClient: Training complete
    DaskClient->>DaskEstimator: Gather models
    DaskEstimator->>DaskEstimator: Select representative model
    DaskEstimator-->>User: Fitted estimator
```

Sources: [python-package/lightgbm/dask.py:187-376](), [tests/python_package_test/test_dask.py:246-280]()

### Network Configuration

**Port Allocation**

Each Dask worker needs an open port for LightGBM's socket-based communication:

```mermaid
graph TB
    subgraph "Port Assignment Process"
        GetWorkers["Get Dask worker addresses"]
        SubmitSocket["Submit _acquire_port() to each worker"]
        BindSocket["Worker binds socket to port 0<br/>OS assigns available port"]
        RetrievePort["Retrieve assigned port number"]
        BuildMachines["Build machines string<br/>host1:port1,host2:port2,..."]
    end
    
    GetWorkers --> SubmitSocket
    SubmitSocket --> BindSocket
    BindSocket --> RetrievePort
    RetrievePort --> BuildMachines
    
    subgraph "Network Parameters"
        MachinesParam["machines parameter<br/>Passed to LightGBM"]
        ListenPort["local_listen_port<br/>Worker's assigned port"]
        NumMachines["num_machines<br/>Total worker count"]
        TimeOut["time_out<br/>Connection timeout"]
    end
    
    BuildMachines --> MachinesParam
    RetrievePort --> ListenPort
```

**Key Parameters Added to Each Worker**

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `machines` | Built from worker addresses and ports | Comma-separated list of `host:port` for all workers |
| `local_listen_port` | From `_acquire_port()` | Port this worker listens on |
| `num_machines` | Count of workers | Total number of distributed workers |
| `time_out` | User configurable (default 120s) | Network timeout for communication |

Sources: [python-package/lightgbm/dask.py:67-82](), [python-package/lightgbm/dask.py:115-149](), [python-package/lightgbm/dask.py:200-206]()

### Data Distribution and Partitioning

**Data Partitioning Strategy**

Dask collections are already partitioned across workers. The integration splits these to individual workers:

```mermaid
graph TB
    subgraph "Dask Collections"
        DaskArray["dask.array<br/>Chunked arrays"]
        DaskDataFrame["dask.dataframe<br/>Partitioned DataFrames"]
        DaskSeries["dask.series<br/>Partitioned Series"]
    end
    
    subgraph "Partitioning"
        ToDelayed["to_delayed()<br/>Convert to delayed objects"]
        SplitParts["_split_to_parts()<br/>Organize by worker"]
    end
    
    subgraph "Worker Data"
        Worker1["Worker 1<br/>Partitions 0,3,6"]
        Worker2["Worker 2<br/>Partitions 1,4,7"]
        Worker3["Worker 3<br/>Partitions 2,5,8"]
    end
    
    subgraph "Concatenation"
        ConcatFunc["_concat()<br/>Combine multiple partitions<br/>on same worker"]
    end
    
    DaskArray --> ToDelayed
    DaskDataFrame --> ToDelayed
    DaskSeries --> ToDelayed
    
    ToDelayed --> SplitParts
    
    SplitParts --> Worker1
    SplitParts --> Worker2
    SplitParts --> Worker3
    
    Worker1 --> ConcatFunc
    Worker2 --> ConcatFunc
    Worker3 --> ConcatFunc
```

**Supported Data Types**

The `_concat()` function handles multiple data types on workers:

- `numpy.ndarray` - Concatenated with `np.concatenate()`
- `pandas.DataFrame` / `pandas.Series` - Concatenated with `pd.concat()`
- `scipy.sparse.spmatrix` - Stacked with `scipy.sparse.vstack()`

Sources: [python-package/lightgbm/dask.py:152-163](), [python-package/lightgbm/dask.py:378-404]()

### Evaluation Set Handling

**Distributed Evaluation Sets**

The Dask integration supports evaluation sets that may span multiple workers. It uses placeholder enums to avoid duplicating training data:

```mermaid
graph TB
    subgraph "DatasetNames Enum"
        TRAINSET["TRAINSET<br/>Reference to training data"]
        SAMPLE_WEIGHT["SAMPLE_WEIGHT<br/>Reference to training weights"]
        INIT_SCORE["INIT_SCORE<br/>Reference to training init_score"]
        GROUP["GROUP<br/>Reference to training groups"]
    end
    
    subgraph "Evaluation Set Processing"
        CheckEval["Check if eval_set is TRAINSET"]
        UseTrainData["Use worker's training partition"]
        UseEvalData["Use separate eval partition"]
    end
    
    TRAINSET --> CheckEval
    CheckEval -->|Yes| UseTrainData
    CheckEval -->|No| UseEvalData
    
    subgraph "On Each Worker"
        ConcatEval["Concatenate eval partitions"]
        PadEvalNames["_pad_eval_names()<br/>Ensure expected keys exist"]
    end
    
    UseTrainData --> ConcatEval
    UseEvalData --> ConcatEval
    ConcatEval --> PadEvalNames
```

**Padding Evaluation Names**

The `_pad_eval_names()` function ensures consistent `evals_result_` and `best_score_` dictionaries across workers, even when some workers don't have certain evaluation set partitions:

Sources: [python-package/lightgbm/dask.py:84-95](), [python-package/lightgbm/dask.py:169-184](), [python-package/lightgbm/dask.py:230-326]()

### Prediction Workflow

**Distributed Prediction**

Predictions are computed independently on each worker and then concatenated:

```mermaid
graph TB
    subgraph "Prediction Orchestration"
        PredictFunc["_predict()<br/>Main prediction function"]
        CheckModel["Check model is fitted"]
        SplitData["Split prediction data to workers"]
    end
    
    subgraph "Worker Prediction"
        PredictPart["_predict_part()<br/>On each worker"]
        LoadModel["Load model from bytes"]
        LocalPredict["model.predict()<br/>On local partition"]
    end
    
    subgraph "Result Assembly"
        GatherResults["Gather predictions from workers"]
        ConcatResults["Concatenate with dask.array"]
        ComputeOption["Optional .compute()"]
    end
    
    PredictFunc --> CheckModel
    CheckModel --> SplitData
    SplitData --> PredictPart
    
    PredictPart --> LoadModel
    LoadModel --> LocalPredict
    LocalPredict --> GatherResults
    
    GatherResults --> ConcatResults
    ConcatResults --> ComputeOption
```

Sources: [python-package/lightgbm/dask.py]() (prediction functions)

### Configuration Considerations

**Thread Allocation**

From the documentation and code, each Dask worker should have at least 2 threads to avoid blocking between communication and computation:

**Memory Management**

- Workers automatically spill to disk when memory pressure is high (Dask default behavior)
- Monitor memory usage via Dask diagnostic dashboard
- Use `histogram_pool_size` parameter to limit LightGBM's memory usage

**Recommended Setup Example**

```python
from dask.distributed import Client, LocalCluster

# Allocate 2+ threads per worker
cluster = LocalCluster(n_workers=4, threads_per_worker=2)
client = Client(cluster)

# Use with LightGBM
dask_model = lgb.DaskLGBMClassifier(
    n_estimators=100,
    tree_learner='data',  # Data parallel for large datasets
)
```

Sources: [docs/Parallel-Learning-Guide.rst:79-112](), [tests/python_package_test/test_dask.py:62-74]()

---

## Apache Spark Integration (SynapseML)

### Overview

Apache Spark users access LightGBM through **SynapseML** (formerly MMLSpark), a Microsoft-maintained library that provides Spark ML estimators wrapping LightGBM.

```mermaid
graph TB
    subgraph "User Layer"
        SparkML["Spark ML Pipeline API"]
    end
    
    subgraph "SynapseML"
        LightGBMClassifier["LightGBMClassifier<br/>SynapseML"]
        LightGBMRegressor["LightGBMRegressor<br/>SynapseML"]
        LightGBMRanker["LightGBMRanker<br/>SynapseML"]
    end
    
    subgraph "Communication"
        SparkWorkers["Spark Executors"]
        SocketProtocol["Socket Communication<br/>machines parameter"]
    end
    
    subgraph "LightGBM Core"
        LGBMNative["lib_lightgbm native library"]
    end
    
    SparkML --> LightGBMClassifier
    SparkML --> LightGBMRegressor
    SparkML --> LightGBMRanker
    
    LightGBMClassifier --> SparkWorkers
    LightGBMRegressor --> SparkWorkers
    LightGBMRanker --> SparkWorkers
    
    SparkWorkers --> SocketProtocol
    SocketProtocol --> LGBMNative
```

**Key Characteristics:**

- **Maintained by:** Microsoft SynapseML team (not LightGBM maintainers)
- **Integration method:** Uses LightGBM's socket-based distributed training
- **API style:** Spark ML Estimator/Transformer pattern
- **Issue reporting:** https://github.com/microsoft/SynapseML/issues

**Usage Pattern:**

```python
from synapse.ml.lightgbm import LightGBMClassifier

# Spark DataFrame
spark_df = spark.read.parquet("data.parquet")

# Create LightGBM estimator
lgbm = LightGBMClassifier(
    numLeaves=31,
    numIterations=100,
    learningRate=0.1
)

# Fit and transform (Spark ML pattern)
model = lgbm.fit(spark_df)
predictions = model.transform(test_df)
```

Sources: [README.md:100](), [docs/Parallel-Learning-Guide.rst:47-56]()

---

## Ray Integration

### Overview

Ray users can perform distributed LightGBM training through the **lightgbm_ray** package, which integrates with Ray's distributed computing framework.

```mermaid
graph TB
    subgraph "User API"
        RayTrain["ray.tune<br/>Hyperparameter tuning"]
        RayLGBM["lightgbm_ray package"]
    end
    
    subgraph "Ray Framework"
        RayCluster["Ray Cluster"]
        RayActors["Ray Actors<br/>Distributed workers"]
    end
    
    subgraph "Training Execution"
        SocketComm["Socket Communication"]
        LGBMCore["LightGBM Core"]
    end
    
    RayTrain --> RayLGBM
    RayLGBM --> RayActors
    RayActors --> SocketComm
    SocketComm --> LGBMCore
```

**Key Characteristics:**

- **Maintained by:** Ray team (not LightGBM maintainers)
- **Package:** `lightgbm_ray` (separate installation)
- **Primary use case:** Distributed hyperparameter tuning with Ray Tune
- **Communication:** Uses LightGBM's socket protocol
- **Issue reporting:** https://github.com/ray-project/lightgbm_ray/issues

**Example Use Case:**

The Ray integration is particularly useful for distributed hyperparameter search:

```python
from ray import tune
from lightgbm_ray import RayDMatrix, train, RayParams

# Define search space
config = {
    "objective": "binary",
    "metric": "binary_logloss",
    "learning_rate": tune.loguniform(0.001, 0.1),
    "num_leaves": tune.randint(10, 100),
}

# Distributed training with Ray Tune
analysis = tune.run(
    train,
    config=config,
    num_samples=100,
    resources_per_trial={"CPU": 4}
)
```

Sources: [README.md:106](), [README.md:108]()

---

## Mars Integration

### Overview

**Mars** is a tensor-based distributed computing framework that provides a NumPy-like interface for distributed arrays. LightGBM can be trained on Mars tensors through Mars's LightGBM integration.

```mermaid
graph TB
    subgraph "User API"
        MarsArray["Mars Tensor<br/>NumPy-like distributed arrays"]
        MarsDataFrame["Mars DataFrame<br/>Pandas-like distributed DataFrames"]
    end
    
    subgraph "Mars Framework"
        MarsWorkers["Mars Workers<br/>Distributed execution"]
        MarsScheduler["Mars Scheduler"]
    end
    
    subgraph "LightGBM Integration"
        MarsLGBM["mars.learn.LightGBM"]
        SocketComm["Socket Communication"]
    end
    
    subgraph "LightGBM Core"
        LGBMLib["LightGBM Library"]
    end
    
    MarsArray --> MarsLGBM
    MarsDataFrame --> MarsLGBM
    
    MarsLGBM --> MarsWorkers
    MarsWorkers --> SocketComm
    SocketComm --> LGBMLib
```

**Key Characteristics:**

- **Maintained by:** Mars team (not LightGBM maintainers)
- **Package:** `pymars` with `mars.learn` module
- **Primary use case:** Large-scale tensor/array computations with LightGBM
- **API style:** Similar to scikit-learn but works with Mars tensors
- **Issue reporting:** https://github.com/mars-project/mars/issues

Sources: [README.md:110]()

---

## Kubeflow Integration

### Overview

**Kubeflow** provides Kubernetes operators for running distributed machine learning workloads. LightGBM can be deployed on Kubernetes clusters through Kubeflow's XGBoost operator (which also supports LightGBM).

```mermaid
graph TB
    subgraph "Kubernetes Cluster"
        K8sAPI["Kubernetes API"]
    end
    
    subgraph "Kubeflow Components"
        XGBOperator["XGBoost Operator<br/>Supports LightGBM"]
        Fairing["Kubeflow Fairing<br/>SDK for training jobs"]
    end
    
    subgraph "Training Job"
        Master["Master Pod<br/>Coordinates training"]
        Worker1["Worker Pod 1"]
        Worker2["Worker Pod 2"]
        WorkerN["Worker Pod N"]
    end
    
    subgraph "LightGBM Communication"
        SocketLayer["Socket Communication<br/>Between pods"]
    end
    
    K8sAPI --> XGBOperator
    XGBOperator --> Master
    XGBOperator --> Worker1
    XGBOperator --> Worker2
    XGBOperator --> WorkerN
    
    Master --> SocketLayer
    Worker1 --> SocketLayer
    Worker2 --> SocketLayer
    WorkerN --> SocketLayer
    
    Fairing --> XGBOperator
```

**Key Characteristics:**

- **Maintained by:** Kubeflow team (not LightGBM maintainers)
- **Deployment method:** Kubernetes pods coordinated by operator
- **Use case:** Production ML training on Kubernetes infrastructure
- **Network:** Pods communicate via Kubernetes service networking and LightGBM sockets
- **Issue reporting:** 
  - Operator: https://github.com/kubeflow/xgboost-operator/issues
  - Fairing: https://github.com/kubeflow/fairing/issues

**Configuration Example:**

Kubeflow operators use YAML manifests to define distributed training jobs:

```yaml
apiVersion: "xgboost.org/v1"
kind: "XGBoostJob"
metadata:
  name: "lightgbm-training"
spec:
  xgboostReplicaSpecs:
    Master:
      replicas: 1
      template:
        spec:
          containers:
          - name: xgboost
            image: lightgbm-training:latest
    Worker:
      replicas: 3
      template:
        spec:
          containers:
          - name: xgboost
            image: lightgbm-training:latest
```

Sources: [README.md:102-104]()

---

## Framework Comparison Summary

### Integration Maturity and Support

| Framework | Native Support | Maintenance | API Completeness | Recommended For |
|-----------|----------------|-------------|------------------|-----------------|
| **Dask** | ✓ Yes | LightGBM team | Full scikit-learn API | Python-native distributed workflows |
| **Spark** | ✗ External (SynapseML) | Microsoft SynapseML | Spark ML API | Spark data pipelines |
| **Ray** | ✗ External (lightgbm_ray) | Ray team | Ray-specific | Hyperparameter tuning at scale |
| **Mars** | ✗ External | Mars team | NumPy-like | Tensor-based distributed computing |
| **Kubeflow** | ✗ External | Kubeflow team | Kubernetes-native | Production ML on K8s |

### Communication Architecture

All frameworks ultimately use LightGBM's socket-based communication protocol:

```mermaid
graph TB
    subgraph "Framework Layer"
        Dask["Dask Workers"]
        Spark["Spark Executors"]
        Ray["Ray Actors"]
        Mars["Mars Workers"]
        K8s["Kubernetes Pods"]
    end
    
    subgraph "Network Configuration"
        Machines["machines parameter<br/>host1:port1,host2:port2,..."]
        LocalPort["local_listen_port<br/>Worker's listening port"]
        NumMachines["num_machines<br/>Total worker count"]
    end
    
    subgraph "LightGBM Socket Protocol"
        SocketComm["Socket Communication<br/>TCP/IP connections"]
        TreeLearner["Distributed Tree Learner<br/>Data/Feature/Voting parallel"]
    end
    
    Dask --> Machines
    Spark --> Machines
    Ray --> Machines
    Mars --> Machines
    K8s --> Machines
    
    Machines --> SocketComm
    LocalPort --> SocketComm
    NumMachines --> SocketComm
    
    SocketComm --> TreeLearner
```

### Data Distribution Strategies

| Framework | Data Model | Partitioning | Worker Assignment |
|-----------|------------|--------------|-------------------|
| **Dask** | Lazy collections (Array, DataFrame) | Chunked by Dask scheduler | Automatic by Dask |
| **Spark** | Resilient Distributed Datasets (RDD) | Spark partitions | Spark executor assignment |
| **Ray** | Ray object store | User-defined sharding | Ray actor placement |
| **Mars** | Mars tensors/dataframes | Chunk-based | Mars worker assignment |
| **Kubeflow** | User-provided in pods | Pod-based | Kubernetes scheduling |

Sources: [python-package/lightgbm/dask.py:378-404](), [docs/Parallel-Learning-Guide.rst:42-112]()

---

## Choosing a Framework

**Decision Factors:**

1. **Existing Infrastructure:**
   - Already using Spark? → SynapseML
   - Already using Kubernetes? → Kubeflow
   - Python-centric workflow? → Dask

2. **Scale Characteristics:**
   - Large #rows, moderate #features → Any framework with data parallel
   - Large #features → Any framework with voting parallel
   - Massive scale with HPC → MPI mode (see [Parallelization and Communication](#7.1))

3. **Ecosystem Integration:**
   - Hyperparameter tuning focus → Ray with Ray Tune
   - NumPy/tensor workflows → Mars
   - scikit-learn pipelines → Dask

4. **Support Requirements:**
   - Need LightGBM team support → Dask (native)
   - OK with external project support → Other frameworks

**Resource Allocation Guidelines:**

For all frameworks:
- Allocate at least 2 threads per worker to avoid communication/computation blocking
- Monitor memory usage and adjust `histogram_pool_size` if needed
- Use appropriate `tree_learner` setting based on data dimensions (see [Parallelization and Communication](#7.1))

Sources: [docs/Parallel-Learning-Guide.rst:1-112](), [README.md:100-111]()

---

# Page: External Ecosystem

# External Ecosystem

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

</details>



## Purpose and Scope

This document provides an overview of the external tools, libraries, and frameworks that integrate with LightGBM to extend its functionality beyond core gradient boosting capabilities. These integrations cover hyperparameter optimization, model deployment and compilation, format conversion, model interpretation, serving infrastructure, and language bindings.

This page serves as a high-level guide to the external ecosystem. For detailed information on specific integration categories, see:
- [Hyperparameter Optimization](#8.1) - FLAML, Optuna, and AutoML tools
- [Model Deployment and Compilation](#8.2) - Treelite, lleaves, Hummingbird, cuML FIL, daal4py
- [Model Interpretation and Visualization](#8.3) - SHAP, Shapash, dtreeviz, supertree

For information about distributed computing frameworks maintained by the LightGBM project, see [Distributed Computing](#7) and [Framework Integrations](#7.2).

**Note**: Projects listed in this document are **not maintained or officially endorsed** by the LightGBM development team. They are community-driven efforts that enhance the LightGBM ecosystem.

**Sources**: [README.md:64-69]()

## Integration Architecture

LightGBM provides multiple integration points for external tools, with the Python API and Booster object serving as the primary interfaces. The following diagram illustrates the core integration architecture:

```mermaid
graph TB
    subgraph "LightGBM Core"
        CppCore["C++ Core Engine<br/>src/boosting/gbdt.cpp"]
        CAPI["C API Layer<br/>src/c_api.cpp"]
        Booster["lightgbm.Booster<br/>python-package/lightgbm/basic.py"]
        PythonAPI["Python Package API<br/>python-package/lightgbm/"]
        RPackage["R Package<br/>R-package/"]
    end
    
    subgraph "Integration Points"
        BoosterObj["Booster Object<br/>Trained Model"]
        ModelFile["Model Files<br/>.txt, .json"]
        TrainingAPI["Training Functions<br/>lightgbm.train()"]
        SklearnAPI["Scikit-learn API<br/>LGBMClassifier, etc."]
    end
    
    subgraph "External Ecosystem"
        direction TB
        AutoML["Hyperparameter<br/>Optimization"]
        Deployment["Model Deployment<br/>& Compilation"]
        Conversion["Format<br/>Conversion"]
        Interpretation["Model<br/>Interpretation"]
        Platforms["ML Platforms<br/>& Serving"]
        Languages["Language<br/>Bindings"]
    end
    
    CppCore --> CAPI
    CAPI --> Booster
    CAPI --> RPackage
    Booster --> PythonAPI
    
    PythonAPI --> BoosterObj
    PythonAPI --> TrainingAPI
    PythonAPI --> SklearnAPI
    Booster --> ModelFile
    
    TrainingAPI --> AutoML
    SklearnAPI --> AutoML
    
    BoosterObj --> Deployment
    BoosterObj --> Conversion
    BoosterObj --> Interpretation
    ModelFile --> Conversion
    ModelFile --> Deployment
    
    PythonAPI --> Platforms
    BoosterObj --> Languages
    CAPI --> Languages
```

**Primary Integration Patterns**:
1. **Pre-training Integration**: Tools like FLAML and Optuna wrap the training process to optimize hyperparameters
2. **Post-training Integration**: Tools like Treelite and SHAP consume trained `Booster` objects for deployment or interpretation
3. **Format Conversion**: Tools like ONNX and PMML converters read model files or Booster objects to produce cross-platform model formats
4. **API Extensions**: Tools like MLflow and MLServer integrate at the Python API level for experiment tracking and serving

**Sources**: [README.md:64-152]()

## Categories of External Tools

### Hyperparameter Optimization

Tools that automate the search for optimal LightGBM hyperparameters through techniques like Bayesian optimization, genetic algorithms, or learned cost models.

| Tool | Maintainer | Primary Use Case |
|------|-----------|------------------|
| **FLAML** | Microsoft Research | Fast AutoML with cost-frugal hyperparameter optimization |
| **Optuna** | Preferred Networks | General-purpose Bayesian optimization framework |
| **MLJAR AutoML** | mljar | Automated machine learning on tabular data |

These tools typically integrate by wrapping `lightgbm.train()` or the scikit-learn estimators and evaluating many parameter combinations.

**Sources**: [README.md:50-52, 130-134]()

For detailed usage patterns and configuration, see [Hyperparameter Optimization](#8.1).

### Model Deployment and Compilation

Tools that compile trained LightGBM models into optimized formats for production inference, often achieving significant speedups.

| Tool | Technology | Performance Gain | Target Environment |
|------|-----------|-----------------|-------------------|
| **Treelite** | C code generation | Moderate | C/Python/JVM |
| **lleaves** | LLVM compilation | 10-100x | CPU inference |
| **Hummingbird** | Tensor compilation | Varies | PyTorch/TensorFlow/ONNX |
| **cuML FIL** | GPU acceleration | High for batch | NVIDIA GPUs |
| **daal4py** | Intel oneDAL | Moderate | Intel CPUs |

These tools consume the `lightgbm.Booster` object and produce optimized inference engines that eliminate Python overhead and apply hardware-specific optimizations.

**Sources**: [README.md:74-84]()

For detailed compilation workflows and performance characteristics, see [Model Deployment and Compilation](#8.2).

### Format Conversion and Interoperability

Tools that convert LightGBM models to standardized formats for cross-platform deployment and integration with enterprise ML infrastructure.

| Tool | Output Format | Language | Primary Use Case |
|------|--------------|----------|------------------|
| **JPMML** | PMML | Java | Enterprise model governance |
| **Nyoka** | PMML | Python | Model standardization |
| **ONNXMLTools** | ONNX | Python | Cross-framework deployment |
| **m2cgen** | Native code | Multiple | Embedding in applications |
| **leaves** | Go code | Go | Go application integration |

**Standard Formats**:
- **PMML (Predictive Model Markup Language)**: XML-based standard for model exchange
- **ONNX (Open Neural Network Exchange)**: Cross-framework model format with broad runtime support

**Sources**: [README.md:70-90]()

### Model Interpretation and Visualization

Tools that explain LightGBM model predictions through feature importance analysis, Shapley values, and tree visualization.

| Tool | Technique | Output Type | Specialty |
|------|-----------|------------|-----------|
| **SHAP** | Shapley values | Per-prediction explanations | Tree-optimized algorithms |
| **Shapash** | Multiple methods | Interactive web dashboard | Business user-friendly |
| **dtreeviz** | Tree traversal | Static visualizations | Academic/research |
| **supertree** | Interactive trees | Web interface | Tree structure exploration |

**SHAP Integration**: LightGBM provides optimized SHAP value computation through `Booster.predict(pred_contrib=True)`, which is significantly faster than model-agnostic SHAP methods.

**Sources**: [README.md:92-98]()

For detailed interpretation workflows and API usage, see [Model Interpretation and Visualization](#8.3).

### ML Platforms and Serving

Infrastructure tools for experiment tracking, model registry, and production inference serving.

```mermaid
graph LR
    subgraph "Development"
        Training["LightGBM Training"]
        MLflow["MLflow<br/>Experiment Tracking"]
    end
    
    subgraph "Production"
        Registry["Model Registry<br/>MLflow/BentoML"]
        MLServer["MLServer<br/>Inference Server"]
        KServe["KServe/Seldon"]
    end
    
    Training --> MLflow
    MLflow --> Registry
    Registry --> MLServer
    MLServer --> KServe
```

**Key Platforms**:
- **MLflow**: Tracks experiments, logs hyperparameters, stores trained models in a registry
- **MLServer**: Provides REST/gRPC inference endpoints compatible with KServe and Seldon Core
- **SynapseML**: Enables LightGBM on Apache Spark for large-scale distributed training (see [Framework Integrations](#7.2))

**Sources**: [README.md:100-102, 126-128]()

### Language Bindings

Community-maintained bindings that enable LightGBM usage in languages beyond Python, R, and C++.

| Language | Package | Binding Method | Status |
|----------|---------|---------------|--------|
| **.NET** | ML.NET | Native binding | Microsoft-maintained |
| **Java** | lightgbm4j | JNI | Active |
| **Julia** | LightGBM.jl | ccall | Active |
| **Ruby** | lightgbm-ruby | FFI | Active |
| **Rust** | lightgbm3-rs | rust-bindgen | Active |

These bindings typically interface directly with the C API defined in [include/LightGBM/c_api.h]() rather than using SWIG, allowing for idiomatic APIs in each language.

**Sources**: [README.md:112-124]()

### Specialized Applications

Domain-specific tools that adapt LightGBM for specialized use cases:

**Time Series Forecasting**:
- **mlforecast**: Time series forecasting with LightGBM backend
- **skforecast**: Forecasting toolkit with LightGBM support

**Probabilistic Modeling**:
- **LightGBMLSS**: Location, scale, and shape modeling for distributional predictions

**R Ecosystem Integration**:
- **bonsai**: `{parsnip}`-compliant interface for tidymodels workflow
- **mlr3extralearners**: `{mlr3}` machine learning framework integration

**Data Engineering**:
- **lightgbm-transform**: Feature transformation binding
- **postgresml**: LightGBM training and prediction in SQL via PostgreSQL extension
- **vaex-ml**: DataFrame library with LightGBM interface

**Web Deployment**:
- **pyodide**: Run `lightgbm` Python package in web browsers via WebAssembly

**Sources**: [README.md:136-152]()

## Integration Pattern Details

### Consuming the Booster Object

Most post-training tools integrate by consuming the `lightgbm.Booster` object, which represents a trained model. The `Booster` class is defined in [python-package/lightgbm/basic.py]() and provides the following key integration points:

**Model Export Methods**:
- `booster.save_model(filename)`: Serialize to text file
- `booster.model_to_string()`: Export model as string
- `booster.dump_model()`: Export as Python dictionary

**Prediction Methods**:
- `booster.predict(data)`: Standard predictions
- `booster.predict(data, pred_contrib=True)`: SHAP values for interpretation
- `booster.predict(data, pred_leaf=True)`: Leaf indices for each tree

**Model Introspection**:
- `booster.feature_importance()`: Feature importance scores
- `booster.num_trees()`: Number of trees in model
- `booster.model_from_string()`: Reconstruct from serialized format

**Sources**: [python-package/lightgbm/basic.py]()

### Wrapping Training Functions

Hyperparameter optimization tools typically wrap either `lightgbm.train()` or the scikit-learn estimators:

```mermaid
graph TB
    subgraph "User Code"
        UserParams["Parameter Space<br/>Definition"]
        Objective["Objective Function"]
    end
    
    subgraph "Optimizer"
        Search["Search Strategy<br/>Bayesian/Random/Grid"]
        Evaluator["Model Evaluator"]
    end
    
    subgraph "LightGBM"
        TrainFunc["lightgbm.train()"]
        Dataset["lightgbm.Dataset"]
        Booster["lightgbm.Booster"]
    end
    
    UserParams --> Search
    Search --> Evaluator
    Evaluator --> TrainFunc
    Dataset --> TrainFunc
    TrainFunc --> Booster
    Booster --> Objective
    Objective --> Evaluator
```

The optimizer repeatedly calls the training function with different parameter combinations, evaluates performance metrics, and uses that feedback to guide the search for optimal parameters.

**Sources**: [README.md:50-52]()

### Model File Format Integration

Format conversion tools typically read the model file format directly. LightGBM models are serialized as human-readable text files with the following structure:

**Key Sections**:
- **Tree structure**: JSON-like representation of decision trees
- **Feature names**: Mapping of feature indices to names
- **Parameters**: Training configuration used
- **Metadata**: Version, objective function, number of classes

This format enables tools like JPMML and m2cgen to parse and convert models without requiring the LightGBM library at deployment time.

**Sources**: [README.md:70-90]()

## Maintenance and Support

### Project Status

All external ecosystem projects listed are **community-maintained** and not officially supported by the LightGBM development team. Bug reports and feature requests should be directed to the respective project repositories.

### Microsoft-Maintained Integrations

The following integrations are maintained by Microsoft and have stronger support guarantees:
- **FLAML**: Microsoft Research project for AutoML
- **SynapseML**: Spark integration maintained by Microsoft
- **ML.NET**: Official .NET machine learning framework
- **Hummingbird**: Model-to-tensor compiler

**Sources**: [README.md:68-69](), [docs/FAQ.rst:56]()

### Finding Additional Integrations

For the most up-to-date list of external integrations, refer to the "External (Unofficial) Repositories" section in [README.md:64-152](). This section is regularly updated as new community projects emerge.

**Contribution**: If you maintain an integration project, you can submit a pull request to add it to the README following the existing format.

**Sources**: [README.md:64-152](), [CONTRIBUTING.md]()

---

This document provides a comprehensive overview of the external ecosystem. For implementation details and usage examples for specific integration categories, proceed to the subsection pages:
- [Hyperparameter Optimization](#8.1)
- [Model Deployment and Compilation](#8.2)  
- [Model Interpretation and Visualization](#8.3)

---

# Page: Hyperparameter Optimization

# Hyperparameter Optimization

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

</details>



## Purpose and Scope

This document describes hyperparameter optimization (HPO) for LightGBM models, focusing on integration with external AutoML libraries and optimization frameworks. Hyperparameter optimization is the process of automatically searching for optimal parameter configurations to improve model performance.

LightGBM itself does not include built-in automated hyperparameter tuning functionality. Instead, it provides a flexible parameter system and training API that integrates seamlessly with external optimization tools. This page covers:

- The parameter system that HPO tools interact with (see [Configuration System](#2.2) for implementation details)
- Integration patterns with external HPO libraries (FLAML, Optuna, and others)
- How optimization tools interface with LightGBM's training API

For information about LightGBM's core training workflow, see [Training Engine and Callbacks](#3.2). For details on the scikit-learn interface that many HPO tools use, see [Scikit-learn Interface](#3.3).

Sources: [README.md:39-53](), [docs/FAQ.rst:36-52]()

---

## LightGBM's Parameter System

LightGBM exposes approximately 1,200 configurable parameters that control every aspect of model training and prediction. These parameters are the target of hyperparameter optimization efforts.

### Parameter Categories

Parameters fall into several categories that HPO tools typically search over:

| Category | Example Parameters | Impact |
|----------|-------------------|--------|
| **Tree Structure** | `num_leaves`, `max_depth`, `min_data_in_leaf` | Control model complexity and overfitting |
| **Learning** | `learning_rate`, `num_iterations`, `min_gain_to_split` | Control training dynamics and convergence |
| **Regularization** | `lambda_l1`, `lambda_l2`, `min_sum_hessian_in_leaf` | Prevent overfitting |
| **Sampling** | `bagging_fraction`, `bagging_freq`, `feature_fraction` | Control stochasticity and generalization |
| **Categorical** | `cat_smooth`, `max_cat_threshold` | Handle categorical features |
| **Objective** | `objective`, `metric`, `num_class` | Define task and evaluation |

### Parameter Configuration Mechanisms

HPO tools interact with LightGBM's parameters through multiple interfaces:

```mermaid
graph TB
    subgraph "HPO Tool Layer"
        Optimizer["Hyperparameter Optimizer<br/>(FLAML, Optuna, etc.)"]
        SearchSpace["Search Space Definition<br/>Parameter ranges/choices"]
    end
    
    subgraph "LightGBM Python API"
        TrainFunc["lightgbm.train()<br/>python-package/lightgbm/engine.py"]
        CVFunc["lightgbm.cv()<br/>python-package/lightgbm/engine.py"]
        SklearnEstimator["LGBMClassifier/Regressor<br/>python-package/lightgbm/sklearn.py"]
    end
    
    subgraph "Core Parameter System"
        ConfigDict["Parameter Dictionary<br/>(Python dict)"]
        BoosterInit["Booster.__init__()<br/>python-package/lightgbm/basic.py"]
        CAPIConfig["LGBM_BoosterCreate<br/>src/c_api.cpp"]
        ConfigParser["Config::LoadFromString<br/>include/LightGBM/config.h"]
    end
    
    subgraph "C++ Core"
        GBDTConfig["GBDT::ResetConfig()<br/>src/boosting/gbdt.cpp"]
        TreeLearnerConfig["TreeLearner config<br/>src/treelearner/"]
        DatasetConfig["Dataset config<br/>src/io/dataset.cpp"]
    end
    
    Optimizer --> SearchSpace
    SearchSpace --> TrainFunc
    SearchSpace --> CVFunc
    SearchSpace --> SklearnEstimator
    
    TrainFunc --> ConfigDict
    CVFunc --> ConfigDict
    SklearnEstimator --> ConfigDict
    
    ConfigDict --> BoosterInit
    BoosterInit --> CAPIConfig
    CAPIConfig --> ConfigParser
    
    ConfigParser --> GBDTConfig
    ConfigParser --> TreeLearnerConfig
    ConfigParser --> DatasetConfig
```

**Parameter Flow During HPO**

1. HPO tool samples parameter values from search space
2. Parameters passed as Python dictionary to `lightgbm.train()`, `lightgbm.cv()`, or scikit-learn estimator
3. Python API forwards parameters to `Booster` initialization
4. C API converts dictionary to configuration string
5. C++ configuration parser validates and distributes parameters to subsystems

Sources: [include/LightGBM/config.h](), [python-package/lightgbm/engine.py](), [python-package/lightgbm/sklearn.py](), [src/c_api.cpp]()

---

## Integration with External HPO Tools

LightGBM integrates with external hyperparameter optimization libraries through its Python API. The two most prominent integrations are FLAML and Optuna, both explicitly mentioned in LightGBM's documentation.

### FLAML (Fast and Lightweight AutoML)

**FLAML** is Microsoft Research's AutoML library that provides cost-effective automated hyperparameter tuning with a focus on large-scale data.

#### Architecture

```mermaid
graph TB
    subgraph "FLAML Library"
        AutoML["flaml.AutoML class"]
        LGBMEstimator["flaml LGBMEstimator wrapper"]
        SearchAlgorithm["Cost-Frugal Optimization<br/>CFO algorithm"]
        TimeController["Time/Resource Controller"]
    end
    
    subgraph "LightGBM Integration Point"
        FLAMLConfig["FLAML config dict<br/>estimator='lgbm'"]
        SKLearnWrapper["lightgbm.LGBMClassifier<br/>lightgbm.LGBMRegressor"]
    end
    
    subgraph "LightGBM Core"
        FitMethod["estimator.fit(X, y)<br/>sklearn.py:fit()"]
        TrainEngine["lgb.train()<br/>engine.py"]
        CVEvaluation["lgb.cv()<br/>engine.py"]
    end
    
    subgraph "Evaluation Loop"
        MetricCompute["Metric Calculation<br/>Validation Score"]
        SearchUpdate["Update Search Space<br/>Based on Cost/Performance"]
    end
    
    AutoML --> LGBMEstimator
    LGBMEstimator --> SearchAlgorithm
    SearchAlgorithm --> FLAMLConfig
    TimeController --> SearchAlgorithm
    
    FLAMLConfig --> SKLearnWrapper
    SKLearnWrapper --> FitMethod
    FitMethod --> TrainEngine
    FitMethod --> CVEvaluation
    
    TrainEngine --> MetricCompute
    CVEvaluation --> MetricCompute
    MetricCompute --> SearchUpdate
    SearchUpdate --> SearchAlgorithm
```

**Key Integration Features:**

- **Estimator Type**: FLAML wraps `lightgbm.LGBMClassifier` and `lightgbm.LGBMRegressor` from the scikit-learn API
- **Search Strategy**: Uses Cost-Frugal Optimization (CFO) algorithm that considers both model performance and training cost
- **Parameter Space**: FLAML defines its own default search spaces optimized for different data scales
- **Time Budget**: Supports time-constrained optimization with automatic early stopping

**Usage Pattern:**

FLAML users specify `estimator='lgbm'` in the `AutoML` configuration. FLAML then:
1. Proposes hyperparameter configurations based on CFO algorithm
2. Instantiates `LGBMClassifier`/`LGBMRegressor` with proposed parameters
3. Calls `.fit()` method on training data
4. Evaluates model on validation data
5. Updates search based on performance and computational cost
6. Repeats until time budget exhausted or convergence

Sources: [README.md:50](), [README.md:130]()

### Optuna Hyperparameter Tuner

**Optuna** is a general-purpose hyperparameter optimization framework that provides a LightGBM-specific integration called `LightGBMTuner`.

#### Architecture

```mermaid
graph TB
    subgraph "Optuna Framework"
        Study["optuna.Study<br/>Optimization orchestrator"]
        Sampler["Sampler<br/>TPE/CMA-ES/Grid/Random"]
        Pruner["Pruner<br/>MedianPruner/HyperbandPruner"]
        Storage["optuna.Storage<br/>Trial history database"]
    end
    
    subgraph "LightGBM Integration"
        LGBMTuner["optuna.integration.LightGBMTuner<br/>Specialized tuner class"]
        LGBMTunerCV["LightGBMTunerCV<br/>Cross-validation variant"]
        CallbackIntegration["Pruning Callback<br/>Early stopping integration"]
    end
    
    subgraph "LightGBM Training API"
        TrainCall["lgb.train(params, train_set)<br/>engine.py:train()"]
        CVCall["lgb.cv(params, train_set)<br/>engine.py:cv()"]
        CallbackSystem["Callback System<br/>early_stopping, record_evaluation"]
    end
    
    subgraph "Optimization Loop"
        TrialSuggest["Trial.suggest_*()<br/>Parameter sampling"]
        ModelTrain["Model Training<br/>N boosting iterations"]
        IntermediateReport["Trial.report(metric, step)<br/>Intermediate results"]
        PruningDecision["Should Prune?<br/>Based on intermediate results"]
    end
    
    Study --> Sampler
    Study --> Pruner
    Study --> Storage
    Study --> LGBMTuner
    
    LGBMTuner --> TrialSuggest
    LGBMTunerCV --> CVCall
    LGBMTuner --> TrainCall
    
    TrialSuggest --> ModelTrain
    ModelTrain --> CallbackSystem
    CallbackSystem --> IntermediateReport
    IntermediateReport --> PruningDecision
    PruningDecision --> Pruner
    
    TrainCall --> CallbackIntegration
    CVCall --> CallbackIntegration
    CallbackIntegration --> IntermediateReport
```

**Key Integration Features:**

- **Multiple Backends**: Optuna can use various sampling strategies (Tree-structured Parzen Estimator, CMA-ES, random)
- **Pruning Integration**: Leverages LightGBM's callback system to enable early pruning of unpromising trials
- **Two Modes**:
  - `LightGBMTuner`: Single train/validation split
  - `LightGBMTunerCV`: Cross-validation based optimization
- **Callback Coordination**: Integrates with `lightgbm.callback.early_stopping` and `lightgbm.callback.record_evaluation`

**Trial-Level Pruning:**

Optuna's unique advantage is intermediate result reporting. During training:
1. After each boosting iteration, callbacks report current validation metric
2. Optuna's pruner evaluates if trial is promising based on historical trials
3. If deemed unpromising, training stops early, saving computation
4. This is implemented via the callback system in [python-package/lightgbm/callback.py]()

Sources: [README.md:51](), [README.md:134]()

---

## Integration Patterns and API Surface

### Training Function Interface

The primary integration point for HPO tools is through LightGBM's training functions. Most HPO tools use one of these three approaches:

```mermaid
graph LR
    subgraph "Integration Approach 1: Direct train()"
        DirectParams["Parameter Dict<br/>{num_leaves: 31, learning_rate: 0.1, ...}"]
        DirectDataset["lgb.Dataset<br/>train_set, valid_set"]
        DirectTrain["lgb.train(params, train_set,<br/>valid_sets=[valid_set],<br/>callbacks=[...])<br/>engine.py:train()"]
        DirectBooster["Returns: lgb.Booster<br/>Trained model"]
        
        DirectParams --> DirectTrain
        DirectDataset --> DirectTrain
        DirectTrain --> DirectBooster
    end
    
    subgraph "Integration Approach 2: sklearn estimator"
        SKParams["Constructor params<br/>LGBMClassifier(num_leaves=31,<br/>learning_rate=0.1, ...)"]
        SKFit["estimator.fit(X, y,<br/>eval_set=[(X_val, y_val)])<br/>sklearn.py:fit()"]
        SKPredict["estimator.predict(X_test)<br/>sklearn.py:predict()"]
        
        SKParams --> SKFit
        SKFit --> SKPredict
    end
    
    subgraph "Integration Approach 3: cv()"
        CVParams["Parameter Dict"]
        CVDataset["lgb.Dataset<br/>train_set only"]
        CVCall["lgb.cv(params, train_set,<br/>nfold=5, stratified=True,<br/>callbacks=[...])<br/>engine.py:cv()"]
        CVResult["Returns: dict<br/>CV scores per iteration"]
        
        CVParams --> CVCall
        CVDataset --> CVCall
        CVCall --> CVResult
    end
```

**Approach 1: `lightgbm.train()` function**
- Most flexible, direct access to C++ core
- Used by: Optuna's `LightGBMTuner`, custom HPO implementations
- Requires manual dataset creation via `lightgbm.Dataset`
- Returns `lightgbm.Booster` object

**Approach 2: Scikit-learn estimator API**
- Easiest integration with sklearn-compatible HPO tools
- Used by: FLAML, scikit-optimize, hyperopt
- Parameters passed to constructor or `set_params()`
- Automatically handles dataset conversion

**Approach 3: `lightgbm.cv()` function**
- Built-in cross-validation eliminates need for manual splits
- Used by: Optuna's `LightGBMTunerCV`, custom CV-based optimization
- Returns aggregated CV metrics for robust evaluation
- Automatically creates folds and manages training

Sources: [python-package/lightgbm/engine.py](), [python-package/lightgbm/sklearn.py](), [python-package/lightgbm/basic.py]()

### Callback System for HPO Integration

LightGBM's callback system enables sophisticated integration with HPO frameworks:

| Callback | Purpose for HPO | Implementation |
|----------|----------------|----------------|
| `early_stopping(stopping_rounds)` | Stop unpromising trials early to save computation | [python-package/lightgbm/callback.py]() |
| `record_evaluation(eval_result)` | Collect evaluation metrics for optimization decisions | [python-package/lightgbm/callback.py]() |
| `log_evaluation(period)` | Monitor training progress during optimization | [python-package/lightgbm/callback.py]() |
| Custom callbacks | Report intermediate results to HPO framework | User-defined, inherits callback protocol |

**Callback Integration Flow:**

1. HPO tool constructs callback list including framework-specific callbacks
2. Callbacks passed to `train()` or `cv()` via `callbacks` parameter
3. During training, C++ core invokes Python callbacks after each iteration
4. Callbacks access `env.evaluation_result_list` for current metrics
5. Custom callbacks can call HPO framework's reporting methods (e.g., `trial.report()` for Optuna)
6. Early stopping callback can halt training based on validation performance

Sources: [python-package/lightgbm/callback.py](), [python-package/lightgbm/engine.py]()

---

## Common HPO Parameter Search Spaces

While HPO tools define their own search spaces, certain parameter ranges are commonly explored:

### Typical Search Space Example

```python
# Example search space structure (not actual code, for illustration)
search_space = {
    # Tree structure parameters
    'num_leaves': (20, 200),           # Integer range
    'max_depth': (-1, 15),             # -1 means no limit
    'min_data_in_leaf': (10, 100),     # Integer range
    
    # Learning parameters
    'learning_rate': (0.01, 0.3),      # Float range (log scale often used)
    'num_iterations': (50, 500),       # Typically fixed or set high with early stopping
    
    # Regularization parameters
    'lambda_l1': (0.0, 10.0),          # Float range
    'lambda_l2': (0.0, 10.0),          # Float range
    'min_gain_to_split': (0.0, 5.0),   # Float range
    
    # Sampling parameters
    'bagging_fraction': (0.5, 1.0),    # Float range
    'bagging_freq': [0, 1, 5, 10],     # Categorical choices
    'feature_fraction': (0.5, 1.0),    # Float range
    
    # Histogram parameters
    'max_bin': [127, 255, 511],        # Categorical choices (power of 2 - 1)
    
    # Categorical feature parameters (if applicable)
    'cat_smooth': (1.0, 100.0),        # Float range
    'max_cat_threshold': (16, 64),     # Integer range
}
```

### Parameter Importance for Tuning

Different parameters have varying impact on model performance:

**High Impact Parameters** (should always be tuned):
- `num_leaves` / `max_depth`: Control model complexity
- `learning_rate`: Affects convergence and final performance
- `min_data_in_leaf`: Prevents overfitting on small leaves
- `lambda_l1` / `lambda_l2`: Regularization strength

**Medium Impact Parameters** (often beneficial to tune):
- `bagging_fraction` / `feature_fraction`: Control randomness and generalization
- `min_gain_to_split`: Additional regularization
- `max_bin`: Trade-off between speed and accuracy

**Low Impact Parameters** (dataset-specific, optional):
- `bagging_freq`: When to perform bagging
- `cat_smooth` / `max_cat_threshold`: Only for categorical features
- Specific objective parameters

Sources: [docs/Parameters.rst](), [include/LightGBM/config.h]()

---

## Other HPO Approaches

Beyond FLAML and Optuna, LightGBM integrates with various other hyperparameter optimization tools:

### General-Purpose HPO Libraries

| Library | Integration Method | Key Features |
|---------|-------------------|--------------|
| **Hyperopt** | Via scikit-learn API | Bayesian optimization (TPE algorithm), parallel trials |
| **Scikit-Optimize** | Via scikit-learn API | Gaussian process optimization, supports `BayesSearchCV` |
| **Ray Tune** | Via Ray Train or custom training function | Distributed HPO, advanced schedulers (ASHA, PBT) |
| **NNI (Neural Network Intelligence)** | Via scikit-learn API or custom trial code | Microsoft's AutoML platform, supports Optuna tuner |
| **Neptune.ai** | Via logging/tracking integration | Experiment tracking with HPO visualization |

### Grid Search and Random Search

LightGBM is compatible with scikit-learn's built-in search methods:

**Grid Search:**
- Uses `sklearn.model_selection.GridSearchCV` with `LGBMClassifier`/`LGBMRegressor`
- Exhaustively searches all parameter combinations
- Best for small search spaces or final refinement

**Random Search:**
- Uses `sklearn.model_selection.RandomizedSearchCV`
- Samples random parameter combinations
- More efficient than grid search for large search spaces
- Can be combined with cross-validation via `cv` parameter

**Manual Tuning:**
- Direct use of `lightgbm.cv()` with different parameter sets
- Most control but requires manual iteration
- Common pattern:
  1. Fix most parameters
  2. Tune high-impact parameters (e.g., `num_leaves`, `learning_rate`)
  3. Tune regularization parameters
  4. Fine-tune sampling parameters

Sources: [README.md:52](), [README.md:130-134](), [docs/FAQ.rst:52]()

---

## Practical Considerations for HPO

### Early Stopping and Iteration Count

When using HPO, the relationship between `num_iterations` (number of boosting rounds) and early stopping is important:

**Best Practice:**
- Set `num_iterations` to a large value (e.g., 1000-5000)
- Use `early_stopping(stopping_rounds=50)` callback
- Let early stopping determine actual number of trees
- This allows different parameter configurations to converge at different rates

**Why This Matters:**
- Some parameters (e.g., low `learning_rate`) require more iterations to converge
- Early stopping prevents overfitting and saves computation
- HPO tools can more fairly compare configurations that need different iteration counts

### Validation Strategy

HPO tools need proper validation to avoid overfitting the hyperparameter search:

**Single Train/Valid Split:**
- Fast but less robust
- Used by: Optuna's `LightGBMTuner`
- Risk: May overfit to specific validation set

**Cross-Validation:**
- More robust but slower
- Used by: Optuna's `LightGBMTunerCV`, FLAML (optional)
- Provides better generalization estimates
- Implemented via `lightgbm.cv()` function

**Nested Cross-Validation:**
- Most robust but computationally expensive
- Outer CV: Select best hyperparameters
- Inner CV: Evaluate each configuration
- Required for unbiased performance estimation

### Computational Budget Management

HPO can be computationally expensive. Strategies to manage cost:

1. **Time-Based Budgets**: FLAML's primary approach - stop after fixed time
2. **Trial-Based Budgets**: Stop after N trials (Optuna, Hyperopt)
3. **Progressive Sampling**: Start with small data subsets, increase for promising configs
4. **Multi-Fidelity Optimization**: Train with fewer iterations early, full training for final configs
5. **Pruning**: Optuna's approach - stop unpromising trials early

### Distributed HPO

For large-scale hyperparameter searches:

**Parallel Trials:**
- Most HPO frameworks support parallel evaluation of different parameter configurations
- Each trial trains independently on separate resources
- Example: Optuna with multiple workers sharing a database storage

**Distributed Training per Trial:**
- Combine distributed LightGBM training (see [Distributed Training with Dask](#3.4)) with HPO
- Each trial uses multiple machines for training
- Useful for very large datasets where single-machine training is slow

Sources: [python-package/lightgbm/callback.py](), [python-package/lightgbm/engine.py](), [docs/Parallel-Learning-Guide.rst]()

---

## Summary

Hyperparameter optimization for LightGBM is achieved through external tools that interface with LightGBM's flexible parameter system and training APIs. The key integration points are:

1. **Parameter System**: ~1,200 parameters defined in [include/LightGBM/config.h]() that HPO tools search over
2. **Training APIs**: `lightgbm.train()`, `lightgbm.cv()`, and scikit-learn estimators provide entry points
3. **Callback System**: Enables sophisticated integrations including early stopping and intermediate result reporting
4. **Primary Tools**: FLAML (cost-frugal optimization) and Optuna (Bayesian optimization with pruning)
5. **Validation**: Multiple strategies from simple train/test splits to nested cross-validation

HPO dramatically improves LightGBM model performance by automatically exploring the large parameter space to find optimal configurations for specific datasets and tasks.

Sources: [README.md:39-53](), [README.md:130-134](), [include/LightGBM/config.h](), [python-package/lightgbm/engine.py](), [python-package/lightgbm/sklearn.py](), [python-package/lightgbm/callback.py]()

---

# Page: Model Deployment and Compilation

# Model Deployment and Compilation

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

</details>



## Purpose and Scope

This document describes external tools and libraries that enable efficient deployment and inference of trained LightGBM models. These tools compile, optimize, or accelerate LightGBM models for production environments, targeting different hardware platforms and deployment scenarios.

For information about training models with LightGBM, see the Python Package documentation ([3](#3)) and Core Classes ([3.1](#3.1)). For hyperparameter optimization tools, see [8.1](#8.1). For model interpretation tools, see [8.3](#8.3).

**Important**: All tools described in this document are maintained externally and are not part of the core LightGBM project. Bug reports and feature requests should be directed to the respective project repositories.

## Model Deployment Requirements

After training a LightGBM model, production deployment often requires:

- **Lower latency**: Faster inference time for real-time applications
- **Higher throughput**: More predictions per second for batch processing
- **Reduced dependencies**: Minimal runtime requirements for embedded systems
- **Hardware optimization**: Leveraging specific CPU instructions or GPU acceleration
- **Cross-platform support**: Deploying to languages or platforms beyond Python

LightGBM's native inference through the `Booster` class provides good performance but may not be optimal for all deployment scenarios. The compilation and optimization tools described below address these needs.

Sources: [README.md:74-84]()

## Integration Architecture

The following diagram shows how deployment tools integrate with LightGBM's model objects:

```mermaid
graph TB
    subgraph "LightGBM Core"
        Booster["Booster Object<br/>(lightgbm.Booster)"]
        SklearnModel["Sklearn Estimators<br/>(LGBMClassifier, etc)"]
        ModelFile["Model Files<br/>(.txt, .json)"]
    end
    
    subgraph "Compilation & Optimization Tools"
        Treelite["Treelite<br/>Tree Compiler"]
        lleaves["lleaves<br/>LLVM JIT Compiler"]
        Hummingbird["Hummingbird<br/>Tensor Compiler"]
        cuMLFIL["cuML FIL<br/>GPU Inference"]
        daal4py["daal4py<br/>Intel oneDAL"]
    end
    
    subgraph "Deployment Targets"
        NativeCode["Native Code<br/>(C/C++/Java/Go)"]
        LLVMRuntime["LLVM Runtime<br/>(In-Process)"]
        TensorFramework["Tensor Frameworks<br/>(PyTorch/TF/ONNX)"]
        GPURuntime["GPU Runtime<br/>(CUDA)"]
        IntelCPU["Intel CPUs<br/>(AVX-512)"]
    end
    
    Booster --> Treelite
    Booster --> lleaves
    Booster --> cuMLFIL
    SklearnModel --> Hummingbird
    SklearnModel --> daal4py
    ModelFile --> Treelite
    
    Treelite --> NativeCode
    lleaves --> LLVMRuntime
    Hummingbird --> TensorFramework
    cuMLFIL --> GPURuntime
    daal4py --> IntelCPU
```

Sources: [README.md:74-84](), [docs/FAQ.rst:1-419]()

## Deployment Tool Comparison

The following table summarizes the key characteristics of each deployment tool:

| Tool | Target Platform | Speedup Range | Primary Use Case | Input Format |
|------|----------------|---------------|------------------|--------------|
| Treelite | C/Python/JVM/Go | 1-10x | Cross-language deployment | Booster, model file |
| lleaves | Python (LLVM) | 10-100x | High-throughput Python inference | Booster, model file |
| Hummingbird | PyTorch/TensorFlow/ONNX | Variable | ML pipeline integration | Sklearn estimators |
| cuML FIL | NVIDIA GPUs | 10-50x | GPU-accelerated batch inference | Booster, Treelite model |
| daal4py | Intel CPUs | 2-5x | Intel hardware optimization | Sklearn estimators |

Sources: [README.md:74-84]()

## Treelite

### Overview

Treelite is a model compiler that translates tree ensemble models into optimized native code. It converts LightGBM models into standalone C code or shared libraries that can be deployed without Python dependencies.

**Project**: https://github.com/dmlc/treelite

**Maintainer**: External (DMLC community)

### Integration with LightGBM

Treelite accepts LightGBM models through multiple input formats:

1. **Direct Booster import**: Load from a `lightgbm.Booster` object
2. **Model file import**: Load from LightGBM's saved model files (`.txt` or `.json`)

```mermaid
graph LR
    subgraph "LightGBM Model Sources"
        BoosterObj["Booster.save_model()"]
        ModelTxt["model.txt file"]
    end
    
    subgraph "Treelite Processing"
        TreeliteModel["treelite.Model"]
        Compiler["treelite.Compiler"]
        SharedLib["libmodel.so/.dll/.dylib"]
    end
    
    subgraph "Deployment Options"
        CPython["Python Runtime<br/>(treelite_runtime)"]
        CCode["C/C++ Application"]
        Java["Java/JVM Application"]
        Go["Go Application"]
    end
    
    BoosterObj --> TreeliteModel
    ModelTxt --> TreeliteModel
    TreeliteModel --> Compiler
    Compiler --> SharedLib
    
    SharedLib --> CPython
    SharedLib --> CCode
    SharedLib --> Java
    SharedLib --> Go
```

### Use Cases

- **Embedded systems**: Deploy models on devices with limited resources
- **Microservices**: Create lightweight inference services without Python
- **Cross-language deployment**: Use LightGBM models in Java, C++, or other languages
- **Reduced dependencies**: Eliminate Python runtime requirements in production

### Performance Characteristics

- **Compilation overhead**: One-time cost to compile model (seconds to minutes)
- **Inference speedup**: 1-10x compared to native LightGBM, depending on model size
- **Memory efficiency**: Smaller memory footprint than Python-based inference

Sources: [README.md:74]()

## lleaves

### Overview

lleaves is an LLVM-based compiler that converts LightGBM models into highly optimized machine code using just-in-time (JIT) compilation. It focuses on maximum throughput for Python-based inference workloads.

**Project**: https://github.com/siboehm/lleaves

**Maintainer**: External (Simon Boehm)

### Technical Approach

lleaves leverages LLVM's optimization pipeline to generate vectorized, cache-friendly code:

1. Parse LightGBM model structure
2. Generate LLVM intermediate representation (IR)
3. Apply LLVM optimization passes (vectorization, loop unrolling)
4. JIT compile to native machine code

```mermaid
graph TB
    subgraph "Model Loading"
        LGBMModel["LightGBM Model<br/>(Booster or file)"]
        Parser["lleaves Parser"]
    end
    
    subgraph "LLVM Compilation Pipeline"
        IRGen["LLVM IR Generator"]
        Optimizer["LLVM Optimizer<br/>(Auto-vectorization)"]
        JIT["LLVM JIT Compiler"]
    end
    
    subgraph "Runtime Execution"
        OptCode["Optimized Machine Code"]
        Cache["CPU L1/L2 Cache<br/>(Optimized Access)"]
        SIMD["SIMD Instructions<br/>(AVX2/AVX-512)"]
    end
    
    LGBMModel --> Parser
    Parser --> IRGen
    IRGen --> Optimizer
    Optimizer --> JIT
    JIT --> OptCode
    OptCode --> Cache
    OptCode --> SIMD
```

### Use Cases

- **High-throughput batch inference**: Processing millions of predictions per second
- **Real-time APIs**: Serving low-latency predictions in Python services
- **CPU-bound applications**: Maximizing CPU utilization for inference

### Performance Characteristics

- **Speedup**: 10-100x compared to native LightGBM for single-row predictions
- **Warmup time**: First prediction may be slower due to JIT compilation
- **Best for**: Small to medium-sized models with high prediction frequency

Sources: [README.md:76]()

## Hummingbird

### Overview

Hummingbird is a model compiler developed by Microsoft that converts traditional ML models (including LightGBM) into tensor computation graphs compatible with PyTorch, TensorFlow, or ONNX Runtime.

**Project**: https://github.com/microsoft/hummingbird

**Maintainer**: External (Microsoft Research)

### Integration with LightGBM

Hummingbird works with LightGBM's scikit-learn compatible estimators:

```mermaid
graph LR
    subgraph "LightGBM Models"
        LGBMClassifier["LGBMClassifier"]
        LGBMRegressor["LGBMRegressor"]
        LGBMRanker["LGBMRanker"]
    end
    
    subgraph "Hummingbird Conversion"
        Converter["hummingbird.ml.convert()"]
    end
    
    subgraph "Tensor Backends"
        PyTorch["PyTorch Model<br/>(torch.nn.Module)"]
        TF["TensorFlow Model"]
        ONNX["ONNX Model"]
        TorchScript["TorchScript<br/>(Serialized)"]
    end
    
    subgraph "Deployment"
        PyTorchServe["TorchServe"]
        TFServing["TF Serving"]
        ONNXRuntime["ONNX Runtime"]
    end
    
    LGBMClassifier --> Converter
    LGBMRegressor --> Converter
    LGBMRanker --> Converter
    
    Converter --> PyTorch
    Converter --> TF
    Converter --> ONNX
    PyTorch --> TorchScript
    
    PyTorch --> PyTorchServe
    TF --> TFServing
    ONNX --> ONNXRuntime
```

### Use Cases

- **ML pipeline integration**: Combine LightGBM with neural networks in unified pipelines
- **Inference framework standardization**: Deploy all models through a single framework
- **Hardware acceleration**: Leverage GPU acceleration through tensor frameworks
- **Model serving platforms**: Use existing TensorFlow or PyTorch serving infrastructure

### Performance Characteristics

- **GPU acceleration**: Can leverage GPU for large batch predictions
- **Overhead**: Some overhead from tensor operations for tree models
- **Best for**: Integration with deep learning workflows and GPU batch inference

Sources: [README.md:78]()

## cuML Forest Inference Library (FIL)

### Overview

cuML FIL is part of the RAPIDS ecosystem, providing GPU-accelerated inference for tree-based models including LightGBM. It achieves high throughput by executing tree traversals massively in parallel on NVIDIA GPUs.

**Project**: https://github.com/rapidsai/cuml

**Maintainer**: External (NVIDIA RAPIDS team)

### GPU Inference Architecture

```mermaid
graph TB
    subgraph "Model Input"
        LGBMBooster["LightGBM Booster"]
        TreeliteModel["Treelite Model"]
    end
    
    subgraph "cuML FIL Loading"
        FILModel["ForestInference.load()"]
        GPUMemory["GPU Memory<br/>(Tree Structure)"]
    end
    
    subgraph "Data Input"
        CPUData["CPU Data<br/>(NumPy/Pandas)"]
        GPUData["GPU Data<br/>(cuDF/CuPy)"]
    end
    
    subgraph "GPU Execution"
        ThreadBlocks["CUDA Thread Blocks"]
        TreeTraversal["Parallel Tree Traversal"]
        Reduction["Result Aggregation"]
    end
    
    subgraph "Output"
        Predictions["Predictions<br/>(GPU or CPU)"]
    end
    
    LGBMBooster --> FILModel
    TreeliteModel --> FILModel
    FILModel --> GPUMemory
    
    CPUData --> ThreadBlocks
    GPUData --> ThreadBlocks
    
    GPUMemory --> TreeTraversal
    ThreadBlocks --> TreeTraversal
    TreeTraversal --> Reduction
    Reduction --> Predictions
```

### Use Cases

- **Large batch inference**: Processing millions of rows simultaneously
- **GPU-accelerated pipelines**: Integrating with GPU-based ETL and feature engineering
- **Real-time scoring**: High-throughput prediction services
- **Data science platforms**: Leveraging existing GPU infrastructure

### Performance Characteristics

- **Speedup**: 10-50x compared to CPU for large batches (>10,000 rows)
- **Memory transfer overhead**: Significant for small batches
- **Best for**: Batch sizes > 10,000 rows, models with many trees
- **Hardware requirement**: NVIDIA GPU with CUDA support

Sources: [README.md:82]()

## daal4py

### Overview

daal4py is an Intel-optimized library that provides accelerated inference for machine learning models, including LightGBM, using Intel's oneDAL (Data Analytics Library). It optimizes execution on Intel CPUs through vectorization and threading.

**Project**: https://github.com/intel/scikit-learn-intelex/tree/master/daal4py

**Maintainer**: External (Intel)

### Integration with LightGBM

daal4py works with LightGBM's scikit-learn interface and leverages Intel-specific CPU instructions:

```mermaid
graph TB
    subgraph "LightGBM Models"
        SklearnEstimator["LGBMClassifier/<br/>LGBMRegressor"]
    end
    
    subgraph "daal4py Conversion"
        Converter["daal4py.mb.convert_model()"]
        OneDAAL["oneDAL Tree Model"]
    end
    
    subgraph "Intel Optimizations"
        AVX512["AVX-512 Instructions"]
        Threading["Intel Threading<br/>(TBB)"]
        Cache["Cache Optimization"]
    end
    
    subgraph "Inference"
        Predictor["daal4py.gbt_regression_prediction()"]
        Results["Predictions"]
    end
    
    SklearnEstimator --> Converter
    Converter --> OneDAAL
    
    OneDAAL --> Predictor
    Predictor --> AVX512
    Predictor --> Threading
    Predictor --> Cache
    
    AVX512 --> Results
    Threading --> Results
    Cache --> Results
```

### Use Cases

- **Intel CPU optimization**: Maximizing performance on Intel Xeon processors
- **Enterprise deployments**: Leveraging existing Intel infrastructure
- **Drop-in replacement**: Minimal code changes to existing scikit-learn pipelines
- **Batch scoring**: Optimized for moderate to large batch sizes

### Performance Characteristics

- **Speedup**: 2-5x on Intel CPUs with AVX-512 support
- **Hardware specific**: Best performance on modern Intel processors
- **Best for**: Intel Xeon systems, batch sizes > 1,000 rows
- **Overhead**: Minimal for compatible hardware, some overhead on non-Intel CPUs

Sources: [README.md:84]()

## Additional Deployment Tools

### m2cgen

**Project**: https://github.com/BayesWitnesses/m2cgen

m2cgen (Model to Code Generator) transpiles LightGBM models into native code in multiple programming languages including C, Java, Go, JavaScript, PHP, and others. Unlike Treelite which compiles to shared libraries, m2cgen generates human-readable source code.

**Use cases**:
- **Code review**: Generate readable source code for model inspection
- **No runtime dependencies**: Pure code implementation without libraries
- **Legacy systems**: Deploy to platforms without modern ML library support

### leaves (Go)

**Project**: https://github.com/dmitryikh/leaves

A pure Go implementation for evaluating LightGBM models. Enables native Go deployment without CGO or external dependencies.

**Use cases**:
- **Go microservices**: Native integration with Go applications
- **No CGO**: Simplifies cross-compilation and deployment
- **Containerized services**: Lightweight Docker images

Sources: [README.md:86-88]()

## Deployment Decision Matrix

The following decision tree helps select the appropriate deployment tool based on requirements:

```mermaid
graph TD
    Start["Choose Deployment Tool"]
    
    Platform{"Target<br/>Platform?"}
    Python{"Python<br/>Required?"}
    Hardware{"Hardware<br/>Type?"}
    Batch{"Batch<br/>Size?"}
    
    Framework{"Need Tensor<br/>Framework?"}
    Language{"Target<br/>Language?"}
    
    Start --> Platform
    
    Platform -->|"Python Only"| Python
    Platform -->|"Cross-Language"| Language
    Platform -->|"GPU Available"| Hardware
    
    Python -->|"Yes"| Hardware
    Python -->|"No"| Treelite
    
    Hardware -->|"NVIDIA GPU"| cuMLFIL["cuML FIL"]
    Hardware -->|"Intel CPU"| IntelCheck{"Intel<br/>Processor?"}
    Hardware -->|"Any CPU"| Batch
    
    IntelCheck -->|"Yes"| daal4py["daal4py"]
    IntelCheck -->|"No"| Batch
    
    Batch -->|"Small (< 100)"| lleaves["lleaves"]
    Batch -->|"Large (> 1000)"| lleaves
    Batch -->|"Variable"| Framework
    
    Framework -->|"Yes"| Hummingbird["Hummingbird"]
    Framework -->|"No"| lleaves
    
    Language -->|"C/C++"| Treelite["Treelite"]
    Language -->|"Java/JVM"| Treelite
    Language -->|"Go"| GoChoice{"Pure Go?"}
    Language -->|"Other"| m2cgen["m2cgen"]
    
    GoChoice -->|"Yes"| leaves["leaves (Go)"]
    GoChoice -->|"No"| Treelite
```

Sources: [README.md:74-88]()

## Model Export Formats

LightGBM models can be saved in multiple formats for different deployment scenarios:

| Format | Extension | Description | Compatible Tools |
|--------|-----------|-------------|------------------|
| Text | `.txt` | Human-readable tree structure | Treelite, lleaves, m2cgen |
| JSON | `.json` | Structured JSON representation | Treelite, custom parsers |
| Binary | `.bin` | Compact binary format | LightGBM native only |
| Pickle | `.pkl` | Python serialization | Python-based tools |

**Recommended export approach**:

1. For production deployment: Use `.txt` or `.json` formats for maximum compatibility
2. For Python-only deployment: Pickle files are acceptable but version-specific
3. For archival: Store both `.txt` (portable) and `.pkl` (convenience)

The `Booster.save_model()` method is the primary interface for exporting models, as referenced in the Python package core classes.

Sources: [README.md:74-90]()

## Performance Benchmarking

When evaluating deployment tools, consider these benchmark dimensions:

### Latency Benchmarks

- **Single-row prediction time**: Critical for real-time APIs (lleaves excels)
- **Cold start overhead**: First prediction latency (LLVM JIT compilation impact)
- **Warmup behavior**: Performance after N predictions

### Throughput Benchmarks

- **Predictions per second**: Batch processing capacity
- **Hardware utilization**: CPU/GPU usage efficiency
- **Memory bandwidth**: Impact on large batch inference

### Resource Benchmarks

- **Memory footprint**: Runtime memory consumption
- **Binary size**: Deployment package size
- **Dependency weight**: Total library dependencies

**Recommendation**: Always benchmark with your specific model and data characteristics, as performance varies significantly based on:
- Number of trees
- Tree depth
- Number of features
- Batch size
- Hardware specifications

Sources: [docs/Experiments.rst:1-254]()

## Integration with Model Serving Platforms

Deployment tools enable integration with various model serving frameworks:

```mermaid
graph TB
    subgraph "Compilation Tools"
        TreeliteBin["Treelite<br/>(Shared Library)"]
        HBird["Hummingbird<br/>(ONNX/PyTorch)"]
    end
    
    subgraph "Serving Platforms"
        TorchServe["TorchServe"]
        TFServing["TensorFlow Serving"]
        ONNXRuntime["ONNX Runtime"]
        MLServer["MLServer<br/>(KServe/Seldon)"]
        Custom["Custom REST API"]
    end
    
    subgraph "Deployment Targets"
        Kubernetes["Kubernetes"]
        Lambda["AWS Lambda"]
        EdgeDevice["Edge Devices"]
    end
    
    HBird --> TorchServe
    HBird --> TFServing
    HBird --> ONNXRuntime
    TreeliteBin --> MLServer
    TreeliteBin --> Custom
    
    TorchServe --> Kubernetes
    ONNXRuntime --> Kubernetes
    MLServer --> Kubernetes
    TreeliteBin --> Lambda
    TreeliteBin --> EdgeDevice
```

**MLServer** (https://github.com/SeldonIO/MLServer) provides native LightGBM support and can be used with compiled models for production inference servers compatible with KServe and Seldon Core.

Sources: [README.md:126]()

## External Maintenance Notice

All tools described in this document are maintained by external organizations and communities:

- **Treelite**: DMLC community
- **lleaves**: Individual contributor (Simon Boehm)
- **Hummingbird**: Microsoft Research
- **cuML FIL**: NVIDIA RAPIDS team
- **daal4py**: Intel Corporation

Bug reports, feature requests, and support questions should be directed to the respective project repositories, not to the LightGBM issue tracker. However, if LightGBM model export or compatibility issues are suspected, they may be reported to the LightGBM project.

For updates on compatibility and integration status, monitor the README and documentation of both LightGBM and the deployment tool being used.

Sources: [README.md:64-152](), [docs/FAQ.rst:14-23]()

---

# Page: Model Interpretation and Visualization

# Model Interpretation and Visualization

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

</details>



## Purpose and Scope

This document describes external tools and libraries that integrate with LightGBM to provide model interpretation and visualization capabilities. Model interpretation helps users understand how LightGBM models make predictions, identify important features, and visualize decision paths. All tools described here are maintained by external projects, not by LightGBM's core maintainers.

For information about model deployment and compilation, see [Model Deployment and Compilation](#8.2). For hyperparameter optimization, see [Hyperparameter Optimization](#8.1).

**Sources:** [README.md:64-98]()

## Model Interpretation Concepts

Model interpretation for gradient boosting decision trees involves several analysis dimensions:

| Interpretation Type | Description | Use Case |
|---------------------|-------------|----------|
| **Feature Importance** | Global measure of feature contribution across all predictions | Identify most influential features |
| **Shapley Values** | Per-prediction feature attribution with game-theoretic guarantees | Explain individual predictions |
| **Partial Dependence** | Average model output as a function of feature values | Understand feature relationships |
| **Tree Visualization** | Visual representation of decision tree structure | Inspect learned patterns |
| **Interactive Exploration** | Web-based dashboards for model analysis | Comprehensive model exploration |

LightGBM models are particularly amenable to interpretation because:

1. **Tree Structure Access**: The `Booster` object exposes complete tree structures via `dump_model()` and related methods
2. **Feature Information**: Dataset objects maintain feature names and types
3. **Prediction Paths**: Tree traversal can be tracked to explain individual predictions
4. **Ensemble Properties**: As an additive ensemble, contributions from individual trees can be isolated

**Sources:** [README.md:92-98]()

## LightGBM Model Access Points

External interpretation tools integrate with LightGBM through several access patterns:

### Booster Model Interface

```mermaid
graph TB
    subgraph "Python Package"
        Booster["lightgbm.Booster<br/>Trained Model Object"]
        Dataset["lightgbm.Dataset<br/>Feature Metadata"]
        SKLearn["lightgbm.sklearn.*<br/>Scikit-learn Estimators"]
    end
    
    subgraph "Model Information"
        DumpModel["dump_model()<br/>JSON Tree Structure"]
        ModelStr["model_to_string()<br/>Text Format"]
        FeatureNames["feature_name()<br/>Feature List"]
        FeatureImportance["feature_importance()<br/>Importance Scores"]
    end
    
    subgraph "Prediction Interface"
        Predict["predict()<br/>Standard Predictions"]
        PredictContrib["predict(pred_contrib=True)<br/>SHAP Values"]
        PredictLeaf["predict(pred_leaf=True)<br/>Leaf Indices"]
    end
    
    Booster --> DumpModel
    Booster --> ModelStr
    Booster --> FeatureNames
    Booster --> FeatureImportance
    
    Booster --> Predict
    Booster --> PredictContrib
    Booster --> PredictLeaf
    
    SKLearn --> Booster
    Dataset --> FeatureNames
    
    style Booster fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PredictContrib fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Integration Access Points Diagram**

The `lightgbm.Booster` class provides several methods specifically designed for model interpretation:

- `dump_model()`: Returns complete tree structure as dictionary/JSON
- `predict(pred_contrib=True)`: Computes native TreeSHAP values
- `predict(pred_leaf=True)`: Returns leaf node indices for each tree
- `feature_importance()`: Calculates gain, split, or coverage-based importance

**Sources:** [README.md:92-98](), [python-package/lightgbm/basic.py]() (implied from architecture diagrams)

## External Interpretation Tools

### SHAP (SHapley Additive exPlanations)

**Project**: https://github.com/slundberg/shap

SHAP is a unified framework for interpreting model predictions using Shapley values from cooperative game theory. LightGBM has special significance in the SHAP ecosystem because SHAP implements tree-optimized algorithms specifically for tree-based models.

```mermaid
graph TB
    subgraph "User Code"
        LGBModel["lightgbm.Booster or<br/>lightgbm.sklearn.*"]
        TestData["X_test<br/>numpy/pandas"]
    end
    
    subgraph "SHAP Library"
        TreeExplainer["shap.TreeExplainer<br/>Tree-Optimized Algorithm"]
        ShapValues["SHAP Values<br/>Feature Attributions"]
        Visualizations["shap.plots.*<br/>waterfall, force, dependence"]
    end
    
    subgraph "SHAP Computation"
        TreeTraversal["Tree Path Traversal<br/>O(TLD) Algorithm"]
        ShapleyCalc["Shapley Value Calculation<br/>Game-Theoretic Attribution"]
    end
    
    LGBModel --> TreeExplainer
    TestData --> TreeExplainer
    
    TreeExplainer --> TreeTraversal
    TreeTraversal --> ShapleyCalc
    ShapleyCalc --> ShapValues
    
    ShapValues --> Visualizations
    
    style TreeExplainer fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TreeTraversal fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**SHAP Integration Architecture**

#### TreeSHAP Algorithm

SHAP uses the TreeSHAP algorithm for LightGBM models, which provides:

- **Polynomial Time Complexity**: O(TLD) where T=trees, L=leaves, D=depth
- **Exact Shapley Values**: Not approximations
- **Local Explanations**: Per-prediction feature attributions
- **Additivity**: Sum of SHAP values equals model output - expected value

#### Native LightGBM Support

LightGBM provides built-in SHAP value computation:

```python
# Using native LightGBM TreeSHAP
shap_values = booster.predict(X, pred_contrib=True)

# Using SHAP library (wraps above or uses own implementation)
import shap
explainer = shap.TreeExplainer(booster)
shap_values = explainer.shap_values(X)
```

The `pred_contrib=True` parameter in LightGBM's predict method triggers native TreeSHAP calculation, which SHAP library can leverage.

#### Common SHAP Visualizations

| Visualization | Purpose | Code |
|---------------|---------|------|
| Waterfall Plot | Show individual prediction breakdown | `shap.plots.waterfall()` |
| Force Plot | Interactive individual explanation | `shap.plots.force()` |
| Summary Plot | Global feature importance | `shap.plots.summary()` |
| Dependence Plot | Feature interaction analysis | `shap.plots.dependence()` |
| Decision Plot | Multi-output prediction paths | `shap.plots.decision()` |

**Sources:** [README.md:92]()

### Shapash

**Project**: https://github.com/MAIF/shapash

Shapash is a Python library that provides web-based interactive dashboards for model interpretation, built on top of SHAP. It offers a higher-level interface specifically designed for business users and data scientists to explore model behavior.

```mermaid
graph TB
    subgraph "Model Training"
        TrainModel["lightgbm.train() or<br/>LGBMClassifier.fit()"]
        TrainedModel["Trained LightGBM Model"]
    end
    
    subgraph "Shapash Setup"
        SmartExplainer["shapash.explainer.smart_explainer.SmartExplainer"]
        CompileData["compile()<br/>Compute SHAP Values"]
    end
    
    subgraph "Interactive Dashboard"
        WebApp["run_app()<br/>Plotly Dash Server"]
        LocalExplanations["Local Explanations Tab<br/>Individual Predictions"]
        GlobalExplanations["Features Importance Tab<br/>Global Analysis"]
        FeatureContrib["Feature Contribution Tab<br/>Distribution Analysis"]
    end
    
    subgraph "SHAP Backend"
        ShapCalc["SHAP TreeExplainer<br/>Value Computation"]
    end
    
    TrainModel --> TrainedModel
    TrainedModel --> SmartExplainer
    SmartExplainer --> CompileData
    CompileData --> ShapCalc
    ShapCalc --> WebApp
    
    WebApp --> LocalExplanations
    WebApp --> GlobalExplanations
    WebApp --> FeatureContrib
    
    style SmartExplainer fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WebApp fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Shapash Dashboard Architecture**

#### Key Features

- **Web Dashboard**: Interactive Plotly Dash application for exploring predictions
- **Business-Friendly**: Labels and explanations designed for non-technical stakeholders  
- **Multi-Model Support**: Works with LightGBM, XGBoost, CatBoost, scikit-learn
- **Report Generation**: Exportable HTML reports for documentation
- **Feature Engineering**: Supports custom feature transformations and grouping

#### Typical Workflow

```python
from shapash import SmartExplainer

# Create explainer with LightGBM model
explainer = SmartExplainer(
    model=lgbm_model,
    features_dict=feature_descriptions  # Optional feature labels
)

# Compile with training data
explainer.compile(
    x=X_train,
    y_pred=y_pred,  # Optional: pre-computed predictions
    y_target=y_train  # Optional: true labels
)

# Launch interactive web application
explainer.run_app(port=8050)

# Or generate static report
explainer.generate_report(
    output_file='model_report.html',
    title_story='LightGBM Model Analysis'
)
```

#### Dashboard Components

| Component | Description |
|-----------|-------------|
| **Features Importance** | Global feature ranking with distributions |
| **Local Explanation** | SHAP values for individual predictions |
| **Feature Contribution** | Distribution of contributions across dataset |
| **Interactions** | Feature interaction detection and visualization |
| **Groups of Features** | Aggregate related features for simplified view |

**Sources:** [README.md:94]()

### dtreeviz

**Project**: https://github.com/parrt/dtreeviz

dtreeviz provides detailed, publication-quality visualizations of individual decision trees. It renders tree structures with statistical information about node splits, feature distributions, and prediction paths.

```mermaid
graph TB
    subgraph "LightGBM Model"
        Booster["lightgbm.Booster"]
        TreeJSON["dump_model()<br/>Tree Structure JSON"]
    end
    
    subgraph "dtreeviz Library"
        ModelWrapper["dtreeviz.models.lightgbm_decision_tree.ShadowLightGBMTree"]
        TreeExtractor["_extract_tree_structure()<br/>Parse Tree JSON"]
    end
    
    subgraph "Visualization Engine"
        SVGRenderer["SVG/PNG Rendering<br/>Graphviz Backend"]
        NodeViz["Node Statistics<br/>Split Conditions"]
        PathHighlight["Prediction Path<br/>Highlight Sample Route"]
        HistogramViz["Feature Distributions<br/>At Each Node"]
    end
    
    subgraph "Output"
        TreeDiagram["Decision Tree Diagram<br/>Publication Quality"]
    end
    
    Booster --> TreeJSON
    TreeJSON --> ModelWrapper
    ModelWrapper --> TreeExtractor
    
    TreeExtractor --> SVGRenderer
    TreeExtractor --> NodeViz
    TreeExtractor --> PathHighlight
    TreeExtractor --> HistogramViz
    
    SVGRenderer --> TreeDiagram
    NodeViz --> TreeDiagram
    PathHighlight --> TreeDiagram
    HistogramViz --> TreeDiagram
    
    style ModelWrapper fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TreeDiagram fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**dtreeviz Tree Visualization Pipeline**

#### Visualization Capabilities

dtreeviz for LightGBM provides:

- **Tree Structure Diagrams**: Complete decision tree with all splits and leaves
- **Feature Distributions**: Histograms showing data distribution at each node
- **Prediction Paths**: Highlight specific sample's decision path through tree
- **Class Distributions**: For classification, show class proportions at each node
- **Split Statistics**: Display split thresholds, impurity measures, sample counts

#### Individual Tree Extraction

```python
import dtreeviz
from lightgbm import Booster

# Get specific tree from ensemble
booster = Booster(model_file='model.txt')
tree_index = 0  # First tree in ensemble

# Create visualization
viz = dtreeviz.model(
    booster,
    tree_index=tree_index,
    X_train=X_train,
    y_train=y_train,
    feature_names=feature_names,
    target_name='target',
    class_names=['class_0', 'class_1']  # For classification
)

# Render and save
viz.view()  # Display in notebook
viz.save('tree_viz.svg')
```

#### Prediction Path Visualization

For explaining individual predictions, dtreeviz can highlight the decision path:

```python
# Show path for specific sample
viz = dtreeviz.model(
    booster,
    tree_index=0,
    X_train=X_train,
    y_train=y_train,
    feature_names=feature_names,
    X=X_test[0]  # Specific sample to explain
)
```

This creates a diagram where the prediction path for `X_test[0]` is highlighted through the tree structure.

**Sources:** [README.md:96]()

### supertree

**Project**: https://github.com/mljar/supertree

supertree provides interactive visualizations of decision trees with dynamic filtering and exploration capabilities. It renders trees as interactive HTML/JavaScript widgets suitable for Jupyter notebooks.

```mermaid
graph TB
    subgraph "LightGBM Model"
        BoosterModel["lightgbm.Booster or<br/>lightgbm.sklearn.*"]
        ModelDump["dump_model()<br/>Tree Structure"]
    end
    
    subgraph "supertree Library"
        SuperTree["supertree.SuperTree"]
        Parser["parse_lightgbm()<br/>Tree Structure Parser"]
        TreeData["Internal Tree<br/>Representation"]
    end
    
    subgraph "Interactive Widget"
        HTMLGenerator["HTML/JS Generator<br/>Interactive Tree Widget"]
        NodeInteraction["Click Nodes<br/>Filter/Expand"]
        PathExplorer["Path Explorer<br/>Follow Decisions"]
        StatDisplay["Statistics Display<br/>Node Information"]
    end
    
    subgraph "Jupyter Output"
        NotebookWidget["IPython Display<br/>Interactive Tree"]
    end
    
    BoosterModel --> ModelDump
    ModelDump --> SuperTree
    SuperTree --> Parser
    Parser --> TreeData
    
    TreeData --> HTMLGenerator
    HTMLGenerator --> NodeInteraction
    HTMLGenerator --> PathExplorer
    HTMLGenerator --> StatDisplay
    
    NodeInteraction --> NotebookWidget
    PathExplorer --> NotebookWidget
    StatDisplay --> NotebookWidget
    
    style SuperTree fill:#f9f9f9,stroke:#333,stroke-width:2px
    style NotebookWidget fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**supertree Interactive Visualization Architecture**

#### Key Features

- **Interactive Exploration**: Click to expand/collapse tree nodes
- **Path Filtering**: Filter tree to show only relevant decision paths
- **Sample Highlighting**: Show which samples pass through each node
- **Jupyter Integration**: Native IPython widget for notebooks
- **Ensemble Navigation**: Navigate between trees in boosting ensemble

#### Usage Pattern

```python
from supertree import SuperTree
import lightgbm as lgb

# Train LightGBM model
model = lgb.LGBMClassifier()
model.fit(X_train, y_train)

# Create interactive tree visualization
tree_viz = SuperTree(
    model,
    X_train,
    y_train,
    tree_index=0  # Visualize first tree
)

# Display in Jupyter notebook
tree_viz.view()
```

#### Interactive Capabilities

| Interaction | Behavior |
|-------------|----------|
| **Node Click** | Expand/collapse children nodes |
| **Path Trace** | Follow decision path for sample |
| **Filter View** | Show only paths meeting criteria |
| **Statistics Hover** | Display detailed node statistics |
| **Tree Navigation** | Switch between trees in ensemble |

**Sources:** [README.md:98]()

## Integration Pattern Summary

```mermaid
graph TB
    subgraph "LightGBM Core"
        Train["Training Process<br/>lgb.train() or sklearn API"]
        BoosterOutput["lightgbm.Booster<br/>Trained Model"]
    end
    
    subgraph "Model Access Layer"
        PredictAPI["predict()<br/>Standard Inference"]
        ContribAPI["predict(pred_contrib=True)<br/>Native TreeSHAP"]
        DumpAPI["dump_model()<br/>Tree Structure Export"]
        ImportanceAPI["feature_importance()<br/>Importance Scores"]
    end
    
    subgraph "External Tools"
        SHAP["SHAP<br/>Game-Theoretic Attribution"]
        Shapash["Shapash<br/>Interactive Dashboard"]
        dtreeviz["dtreeviz<br/>Tree Visualization"]
        supertree["supertree<br/>Interactive Tree Widget"]
    end
    
    subgraph "User Applications"
        ModelDebug["Model Debugging<br/>Identify Issues"]
        StakeholderComm["Stakeholder Communication<br/>Explain Decisions"]
        FeatureEng["Feature Engineering<br/>Understand Importance"]
        RegCompliance["Regulatory Compliance<br/>Model Transparency"]
    end
    
    Train --> BoosterOutput
    
    BoosterOutput --> PredictAPI
    BoosterOutput --> ContribAPI
    BoosterOutput --> DumpAPI
    BoosterOutput --> ImportanceAPI
    
    ContribAPI --> SHAP
    DumpAPI --> SHAP
    
    ContribAPI --> Shapash
    SHAP --> Shapash
    
    DumpAPI --> dtreeviz
    
    DumpAPI --> supertree
    
    SHAP --> ModelDebug
    SHAP --> StakeholderComm
    Shapash --> StakeholderComm
    dtreeviz --> FeatureEng
    supertree --> ModelDebug
    
    SHAP --> RegCompliance
    Shapash --> RegCompliance
    
    style BoosterOutput fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SHAP fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Shapash fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**External Interpretation Tools Integration Overview**

All external interpretation tools share common integration patterns:

1. **Model Object Access**: Accept `lightgbm.Booster` or `lightgbm.sklearn.*` estimators
2. **Feature Metadata**: Use feature names and types from Dataset/Booster
3. **Tree Structure Extraction**: Parse tree structure via `dump_model()` or internal APIs
4. **SHAP Integration**: Leverage LightGBM's native TreeSHAP when available
5. **Prediction Access**: Use standard `predict()` methods for inference

**Sources:** [README.md:92-98]()

## Tool Selection Guidelines

| Use Case | Recommended Tool | Rationale |
|----------|------------------|-----------|
| **Feature Attribution** | SHAP | Theoretically grounded, exact Shapley values |
| **Business Reporting** | Shapash | User-friendly dashboards, exportable reports |
| **Academic Publication** | dtreeviz | High-quality tree diagrams, detailed statistics |
| **Interactive Debugging** | supertree | Dynamic exploration, Jupyter integration |
| **Regulatory Compliance** | SHAP + Shapash | Rigorous explanations with accessible presentation |
| **Feature Engineering** | dtreeviz + SHAP | Understand splits and feature interactions |
| **Model Comparison** | SHAP | Consistent methodology across models |
| **Single Prediction Explanation** | SHAP + dtreeviz | Detailed path tracing and attribution |

**Sources:** [README.md:92-98]()

## Maintenance and Support

All interpretation tools described in this document are maintained by external projects, not by LightGBM's core maintainers. For issues, feature requests, or questions specific to these tools:

| Tool | Repository | Issue Tracker |
|------|------------|---------------|
| SHAP | https://github.com/slundberg/shap | https://github.com/slundberg/shap/issues |
| Shapash | https://github.com/MAIF/shapash | https://github.com/MAIF/shapash/issues |
| dtreeviz | https://github.com/parrt/dtreeviz | https://github.com/parrt/dtreeviz/issues |
| supertree | https://github.com/mljar/supertree | https://github.com/mljar/supertree/issues |

For issues related to LightGBM's integration points (e.g., `predict(pred_contrib=True)`, `dump_model()`), report to the LightGBM repository: https://github.com/microsoft/LightGBM/issues

**Sources:** [README.md:64-68](), [README.md:92-98]()