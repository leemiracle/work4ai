# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [LICENSE](LICENSE)
- [NEWS.md](NEWS.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [demo/README.md](demo/README.md)
- [dev/query_contributors.py](dev/query_contributors.py)
- [doc/.gitignore](doc/.gitignore)
- [doc/Makefile](doc/Makefile)
- [doc/changes/index.rst](doc/changes/index.rst)
- [doc/changes/v2.1.0.rst](doc/changes/v2.1.0.rst)
- [doc/changes/v3.1.0.rst](doc/changes/v3.1.0.rst)
- [doc/changes/v3.2.0.rst](doc/changes/v3.2.0.rst)
- [doc/contrib/community.rst](doc/contrib/community.rst)
- [doc/contrib/consistency.rst](doc/contrib/consistency.rst)
- [doc/contrib/git_guide.rst](doc/contrib/git_guide.rst)
- [doc/contrib/index.rst](doc/contrib/index.rst)
- [doc/contrib/release.rst](doc/contrib/release.rst)
- [doc/index.rst](doc/index.rst)
- [doc/python/python_api.rst](doc/python/python_api.rst)
- [doc/security.rst](doc/security.rst)
- [doc/sphinx_util.py](doc/sphinx_util.py)
- [doc/tutorials/model.rst](doc/tutorials/model.rst)
- [python-package/xgboost/__init__.py](python-package/xgboost/__init__.py)
- [src/gbm/gbtree_model.cc](src/gbm/gbtree_model.cc)

</details>



## Purpose and Scope

This document provides a high-level introduction to the XGBoost system architecture, its core concepts, and how its major components interact. It covers the fundamental design principles, the multi-language interface architecture, and the core C++ implementation that powers all language bindings.

XGBoost (eXtreme Gradient Boosting) is an optimized distributed gradient boosting library designed for efficiency, flexibility, and portability. It implements machine learning algorithms under the gradient boosting framework, providing parallel tree boosting (also known as GBDT or GBM) that can solve data science problems with speed and accuracy [README.md:21-24]().

## Gradient Boosting Fundamentals

XGBoost is used for supervised learning problems where training data $x_i$ is used to predict a target variable $y_i$ [doc/tutorials/model.rst:13-14](). The model choice is a **decision tree ensemble**, consisting of a set of Classification and Regression Trees (CART) [doc/tutorials/model.rst:73-74]().

The objective function optimized by XGBoost consists of two parts: **training loss** and **regularization** [doc/tutorials/model.rst:32-36]():
$$\text{obj}(\theta) = L(\theta) + \Omega(\theta)$$

Key enhancements in XGBoost include:
*   **Second-order optimization**: Unlike traditional GBM, XGBoost uses a Taylor expansion of the loss function up to the second order to efficiently find the optimal split points.
*   **Regularization**: The term $\Omega(f)$ penalizes the complexity of the trees to prevent overfitting [doc/tutorials/model.rst:101-106]().
*   **Sparsity Awareness**: Native handling of missing values and sparse data structures.
*   **Hardware Optimization**: Efficient use of CPU cache and GPU memory layouts like ELLPack.

**Sources:** [doc/tutorials/model.rst:13-106]()

## System Architecture

XGBoost employs a multi-tiered architecture that separates language-specific interfaces from the performance-critical core implementation.

### System Entity Map
The following diagram maps high-level system components to their respective implementation entities in the codebase.

```mermaid
graph TB
    subgraph "Language Bindings Layer"
        Python["Python Package<br/>python-package/xgboost/"]
        R["R Package<br/>R-package/"]
        JVM["JVM Packages<br/>java/xgboost4j/"]
    end
    
    subgraph "Stable Interface Boundary"
        CAPI["C API<br/>src/c_api/c_api.cc<br/>XGBoosterUpdateOneIter<br/>XGDMatrixCreateFromMat"]
    end
    
    subgraph "Core C++ Library"
        Learner["Learner Class<br/>src/learner.cc<br/>orchestrates training"]
        DMatrix["DMatrix Class<br/>src/data/data.cc<br/>optimized data storage"]
        GBM["GradientBooster<br/>src/gbm/gbtree.cc<br/>src/gbm/gblinear.cc"]
    end
    
    subgraph "Execution Engines"
        TreeUpdater["TreeUpdater<br/>src/tree/updater_quantile_hist.cc<br/>src/tree/updater_gpu_hist.cu"]
        Predictor["Predictor<br/>src/predictor/cpu_predictor.cc<br/>src/predictor/gpu_predictor.cu"]
    end
    
    Python -- "calls" --> CAPI
    R -- "calls" --> CAPI
    JVM -- "calls" --> CAPI
    
    CAPI --> Learner
    CAPI --> DMatrix
    
    Learner --> GBM
    Learner --> DMatrix
    GBM --> TreeUpdater
    GBM --> Predictor
```

**Key Architectural Principle:** The C API at `src/c_api/c_api.cc` serves as a stable interface boundary. All language bindings (Python, R, Java, etc.) communicate with the core library exclusively through this C API, ensuring consistency across platforms while allowing each binding to provide idiomatic interfaces (e.g., `XGBClassifier` in Python's `sklearn.py`) [python-package/xgboost/__init__.py:23-30]().

**Sources:** [src/c_api/c_api.cc](), [python-package/xgboost/__init__.py:9-32]()

## Core Components

### Learner System
The `Learner` class (defined in `src/learner.cc`) is the central orchestrator of the training process. It manages the training loop, validates parameters, and coordinates between the data structures and the boosting engines. It provides the high-level logic for `UpdateOneIter` and `Predict` operations.

### Data Handling: DMatrix
`DMatrix` is the internal data representation optimized for both memory efficiency and access speed. It supports various data formats and sources:
*   **SimpleDMatrix**: In-memory storage for standard datasets.
*   **QuantileDMatrix**: A specialized version for the `hist` tree method that performs pre-quantization to save memory [NEWS.md:33-34]().
*   **ExtMemQuantileDMatrix**: Supports external memory training for datasets larger than RAM [python-package/xgboost/__init__.py:13]().

### Gradient Boosters and Tree Updaters
The `GradientBooster` interface handles the boosting logic. The primary implementation is `GBTree` (`src/gbm/gbtree.cc`), which uses `TreeUpdater` components to build trees:
*   **hist**: The default tree method as of version 2.0.0, using histogram-based split finding [NEWS.md:20-21]().
*   **approx**: An approximate split finding algorithm, now supported on GPU [NEWS.md:23-24]().
*   **gpu_hist**: CUDA-accelerated histogram construction [NEWS.md:17]().

### Distributed Training and Collective Communication
XGBoost supports distributed training across various environments (Dask, Spark, Kubernetes). It uses a collective communication layer:
*   **Collective Module**: Found in `src/collective/`, it provides primitives like `Allreduce` and `Broadcast`.
*   **Tracker**: The `RabitTracker` (`python-package/xgboost/tracker.py`) coordinates nodes in a distributed setup [python-package/xgboost/__init__.py:17]().
*   **Federated Learning**: Support for vertical and horizontal federated learning via the federated plugin [NEWS.md:64-65]().

## Data Flow Pipeline

The following diagram illustrates the transformation of raw data into a trained model ensemble.

```mermaid
graph LR
    subgraph "Input Space"
        NP["numpy.ndarray"]
        DF["pandas.DataFrame"]
        CSR["Scipy CSR Mat"]
    end

    subgraph "Code Entity Space"
        Adapter["Data Adapters<br/>src/data/adapter.h"]
        DM["DMatrix<br/>src/data/data.cc"]
        Hist["QuantileHistMaker<br/>src/tree/updater_quantile_hist.cc"]
        Booster["Booster Object<br/>src/learner.cc"]
    end

    NP --> Adapter
    DF --> Adapter
    CSR --> Adapter
    Adapter --> DM
    DM -- "Quantization" --> Hist
    Hist -- "Update" --> Booster
    Booster -- "Final Model" --> UBJ[".ubj / .json"]
```

**Sources:** [src/data/adapter.h](), [src/data/data.cc](), [src/tree/updater_quantile_hist.cc](), [NEWS.md:503-513]()

## Summary of Key Features (v2.0+)
*   **Multi-target Trees**: Initial support for vector-leaf outputs for multi-label and multi-class problems [NEWS.md:12-13]().
*   **Device Parameter**: A unified `device` parameter replaces old `gpu_id` and specific GPU flags [NEWS.md:15-17]().
*   **Quantile Regression**: Native support for minimizing pinball loss [NEWS.md:54-55]().
*   **Learning to Rank**: New implementation for LambdaRank with NDCG as default [NEWS.md:35-48]().

**Sources:** [NEWS.md:8-77]()

---

# Page: Core C++ Implementation

# Core C++ Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/xgboost/c_api.h](include/xgboost/c_api.h)
- [include/xgboost/data.h](include/xgboost/data.h)
- [include/xgboost/gbm.h](include/xgboost/gbm.h)
- [include/xgboost/learner.h](include/xgboost/learner.h)
- [src/c_api/c_api.cc](src/c_api/c_api.cc)
- [src/common/common.cc](src/common/common.cc)
- [src/common/common.h](src/common/common.h)
- [src/common/cuda_dr_utils.cc](src/common/cuda_dr_utils.cc)
- [src/common/cuda_dr_utils.h](src/common/cuda_dr_utils.h)
- [src/common/cuda_pinned_allocator.cu](src/common/cuda_pinned_allocator.cu)
- [src/common/cuda_rt_utils.cc](src/common/cuda_rt_utils.cc)
- [src/common/cuda_rt_utils.h](src/common/cuda_rt_utils.h)
- [src/common/device_compression.cu](src/common/device_compression.cu)
- [src/common/device_compression.cuh](src/common/device_compression.cuh)
- [src/common/device_compression.h](src/common/device_compression.h)
- [src/common/device_helpers.cu](src/common/device_helpers.cu)
- [src/data/adapter.h](src/data/adapter.h)
- [src/data/data.cc](src/data/data.cc)
- [src/data/simple_dmatrix.cc](src/data/simple_dmatrix.cc)
- [src/data/simple_dmatrix.h](src/data/simple_dmatrix.h)
- [src/data/sparse_page_dmatrix.cc](src/data/sparse_page_dmatrix.cc)
- [src/data/sparse_page_dmatrix.h](src/data/sparse_page_dmatrix.h)
- [src/data/sparse_page_source.cc](src/data/sparse_page_source.cc)
- [src/data/sparse_page_source.h](src/data/sparse_page_source.h)
- [src/gbm/gblinear.cc](src/gbm/gblinear.cc)
- [src/gbm/gbtree.cc](src/gbm/gbtree.cc)
- [src/gbm/gbtree.h](src/gbm/gbtree.h)
- [src/learner.cc](src/learner.cc)
- [tests/cpp/c_api/test_c_api.cc](tests/cpp/c_api/test_c_api.cc)
- [tests/cpp/common/test_common.cc](tests/cpp/common/test_common.cc)
- [tests/cpp/common/test_device_compression.cu](tests/cpp/common/test_device_compression.cu)
- [tests/cpp/data/test_adapter.cc](tests/cpp/data/test_adapter.cc)
- [tests/cpp/data/test_metainfo.cc](tests/cpp/data/test_metainfo.cc)
- [tests/cpp/data/test_simple_dmatrix.cc](tests/cpp/data/test_simple_dmatrix.cc)
- [tests/cpp/gbm/test_gbtree.cc](tests/cpp/gbm/test_gbtree.cc)
- [tests/cpp/test_learner.cc](tests/cpp/test_learner.cc)
- [tests/cpp/test_serialization.cc](tests/cpp/test_serialization.cc)

</details>



## Purpose and Scope

This document describes the core C++ library that implements XGBoost's training and prediction algorithms. The C++ core provides the performance-critical functionality and serves as the foundation for all language bindings through a stable C API boundary.

**Scope:**
- Architecture of the core C++ library and its relationship to the C API
- The `Learner` orchestration system
- `GradientBooster` implementations (`GBTree`, `GBLinear`)
- `DMatrix` data structures and their variants
- `Predictor` components for CPU and GPU inference

**Related Pages:**
- For C API functions exposed to language bindings, see [C API Layer](#2.1)
- For detailed data handling and transformations, see [Data Handling System](#2.3)
- For tree construction algorithms, see [Tree Construction](#2.4)
- For language-specific bindings, see [Python Package](#3), [R Package](#4), or [JVM Packages](#5)

---

## Architecture Overview

The C++ core is organized into distinct layers with clear separation of concerns. The C API serves as the stable interface to language bindings, while internal components handle training orchestration, model building, and prediction.

```mermaid
graph TB
    subgraph "C API Boundary (c_api.cc)"
        XGDMatrixCreate["XGDMatrixCreate*()"]
        XGBoosterCreate["XGBoosterCreate()"]
        XGBoosterTrain["XGBoosterUpdateOneIter()"]
        XGBoosterPredict["XGBoosterPredict()"]
    end
    
    subgraph "Core Orchestration (learner.cc)"
        Learner["Learner"]
        LearnerModelParam["LearnerModelParam"]
        Configure["Learner::Configure()"]
        UpdateOneIter["Learner::UpdateOneIter()"]
        Predict["Learner::Predict()"]
    end
    
    subgraph "Gradient Boosters (gbm/)"
        GBTree["GBTree (gbtree.cc)"]
        GBLinear["GBLinear (gblinear.cc)"]
        GBTreeModel["GBTreeModel"]
        DoBoost["GBTree::DoBoost()"]
    end
    
    subgraph "Tree Construction"
        TreeUpdater["TreeUpdater"]
        QuantileHist["QuantileHistMaker"]
        GPUHist["GPUHistMaker"]
    end
    
    subgraph "Data Structures (data/)"
        DMatrix["DMatrix (data.h)"]
        SimpleDMatrix["SimpleDMatrix"]
        SparsePageDMatrix["SparsePageDMatrix"]
        MetaInfo["MetaInfo"]
    end
    
    subgraph "Prediction (predictor/)"
        CPUPredictor["CPUPredictor"]
        GPUPredictor["GPUPredictor"]
        PredictBatch["PredictBatch()"]
    end
    
    subgraph "Components"
        ObjFunction["ObjFunction"]
        Metric["Metric"]
    end
    
    XGDMatrixCreate --> DMatrix
    XGBoosterCreate --> Learner
    XGBoosterTrain --> UpdateOneIter
    XGBoosterPredict --> Predict
    
    Learner --> GBTree
    Learner --> GBLinear
    Learner --> ObjFunction
    Learner --> Metric
    
    UpdateOneIter --> DoBoost
    DoBoost --> TreeUpdater
    TreeUpdater --> QuantileHist
    TreeUpdater --> GPUHist
    
    GBTree --> GBTreeModel
    GBTree --> CPUPredictor
    GBTree --> GPUPredictor
    
    TreeUpdater --> DMatrix
    Predict --> PredictBatch
    PredictBatch --> DMatrix
    
    DMatrix --> SimpleDMatrix
    DMatrix --> SparsePageDMatrix
    DMatrix --> MetaInfo
```

**Sources:** [src/learner.cc:1-30](), [src/c_api/c_api.cc:1-50](), [src/gbm/gbtree.cc:1-40](), [include/xgboost/data.h:1-30]()

---

## C API Boundary

The C API layer provides a stable, version-compatible interface between language bindings and the C++ implementation. It uses opaque handles and C-compatible types to ensure ABI stability across compiler versions and platforms.

### Handle Types and Core Functions

```mermaid
graph LR
    subgraph "Opaque Handles"
        DMatrixHandle["DMatrixHandle (void*)"]
        BoosterHandle["BoosterHandle (void*)"]
    end
    
    subgraph "Factory Functions"
        XGDMatrixCreateFromURI["XGDMatrixCreateFromURI()"]
        XGDMatrixCreateFromCSR["XGDMatrixCreateFromCSR()"]
        XGDMatrixCreateFromColumnar["XGDMatrixCreateFromColumnar()"]
        XGBoosterCreate["XGBoosterCreate()"]
    end
    
    subgraph "Internal Types"
        SharedPtrDMatrix["std::shared_ptr&lt;DMatrix&gt;"]
        UniquePtrLearner["std::unique_ptr&lt;Learner&gt;"]
    end
    
    subgraph "Training/Prediction"
        XGBoosterUpdateOneIter["XGBoosterUpdateOneIter()"]
        XGBoosterPredict["XGBoosterPredict()"]
        XGBoosterSaveModel["XGBoosterSaveModel()"]
    end
    
    XGDMatrixCreateFromURI --> DMatrixHandle
    XGDMatrixCreateFromCSR --> DMatrixHandle
    XGDMatrixCreateFromColumnar --> DMatrixHandle
    DMatrixHandle -.cast.-> SharedPtrDMatrix
    
    XGBoosterCreate --> BoosterHandle
    BoosterHandle -.cast.-> UniquePtrLearner
    
    BoosterHandle --> XGBoosterUpdateOneIter
    BoosterHandle --> XGBoosterPredict
    BoosterHandle --> XGBoosterSaveModel
```

**Key Implementation Details:**

| Function | Purpose | Returns |
|----------|---------|---------|
| `XGDMatrixCreateFromURI` | Load data from file/URI | `DMatrixHandle` |
| `XGDMatrixCreateFromCSR` | Create from CSR arrays | `DMatrixHandle` |
| `XGDMatrixCreateFromColumnar` | Create from columnar format | `DMatrixHandle` |
| `XGBoosterCreate` | Initialize learner | `BoosterHandle` |
| `XGBoosterUpdateOneIter` | Train one iteration | 0 on success |
| `XGBoosterPredict` | Generate predictions | Stores in output buffer |
| `XGBoosterSaveModel` | Serialize model | 0 on success |

Handles are cast internally to C++ smart pointers or raw objects:
- `DMatrixHandle` is typically cast using `CastDMatrix` [src/c_api/c_api_utils.h:34-34]().
- `BoosterHandle` is cast to `Learner*` in functions like `XGBoosterUpdateOneIter` [src/c_api/c_api.cc:1532-1537]().

**Error Handling:**

All C API functions return `int` status codes (0 = success, -1 = error). Error messages are retrieved via `XGBGetLastError()`, which uses thread-local storage to ensure thread safety [include/xgboost/c_api.h:83-90]().

**Sources:** [include/xgboost/c_api.h:48-200](), [src/c_api/c_api.cc:147-165](), [src/c_api/c_api.cc:1532-1550]()

---

## Learner System

The `Learner` class orchestrates the entire training process, managing interactions between the gradient booster, objective function, metrics, and data. It maintains model state and coordinates configuration.

### Learner Class Hierarchy

```mermaid
graph TB
    Learner["Learner (abstract)"]
    LearnerImpl["LearnerImpl (concrete)"]
    
    Learner <|-- LearnerImpl
    
    subgraph "Core Members"
        ctx_["Context ctx_"]
        gbm_["std::unique_ptr&lt;GradientBooster&gt; gbm_"]
        obj_["std::unique_ptr&lt;ObjFunction&gt; obj_"]
        metrics_["std::vector&lt;std::unique_ptr&lt;Metric&gt;&gt; metrics_"]
        mparam_["LearnerModelParamLegacy mparam_"]
    end
    
    LearnerImpl --> ctx_
    LearnerImpl --> gbm_
    LearnerImpl --> obj_
    LearnerImpl --> metrics_
    LearnerImpl --> mparam_
```

### Model Parameters

The `Learner` maintains parameter structures for both legacy compatibility and modern internal logic:

| Parameter Class | Purpose | Key Fields |
|-----------------|---------|------------|
| `LearnerModelParamLegacy` | Binary compatible model metadata | `base_score`, `num_feature`, `num_class`, `num_target` [src/learner.cc:83-96]() |
| `LearnerTrainParam` | Training-time configuration | `objective`, `base_score`, `disable_default_eval_metric` |

### Training Flow

The `Learner` coordinates the boosting loop [src/learner.cc:79-80]():
1. **Configure**: Set up hardware context and algorithm parameters.
2. **UpdateOneIter**: Orchestrate the flow for a single boosting round.
3. **Predict**: Use the internal `GradientBooster` to generate outputs.

**Sources:** [src/learner.cc:83-138](), [include/xgboost/learner.h:67-150]()

---

## Gradient Booster Implementations

The `GradientBooster` interface defines how models are incrementally built. XGBoost provides two primary implementations: `GBTree` for tree ensembles and `GBLinear` for linear models.

### GBTree Implementation

The `GBTree` class builds tree ensembles using pluggable tree updater algorithms [src/gbm/gbtree.cc:171-175]().

**Tree Updater Selection:**
The `tree_method` parameter maps to specific updater chains [src/gbm/gbtree.cc:45-71]():
- `hist`: Maps to `grow_quantile_histmaker` (CPU) or `grow_gpu_hist` (GPU).
- `approx`: Maps to `grow_histmaker` (CPU) or `grow_gpu_approx` (GPU).
- `exact`: Maps to `grow_colmaker,prune` (CPU only).

**Multi-target Strategies:**
`GBTree` handles multi-target training via different strategies like `kOneTreePerTarget` or `kMultiTargetTree` [src/gbm/gbtree.cc:240-260]().

**Sources:** [src/gbm/gbtree.cc:45-145](), [src/gbm/gbtree.h:171-205]()

### GBLinear Implementation

The `GBLinear` class implements linear models with L1/L2 regularization (Elastic Net) using coordinate descent [src/gbm/gblinear.cc:1-7]().

**Model Structure:**
The `GBLinearModel` stores weights and bias. Training is delegated to a `LinearUpdater` (e.g., `shotgun` or `coord_descent`) [src/gbm/gblinear.cc:32-49]().

**Sources:** [src/gbm/gblinear.cc:58-87](), [src/gbm/gblinear.cc:126-144]()

---

## Data Handling System

The `DMatrix` abstraction provides uniform access to training data regardless of its storage format.

### MetaInfo Structure
The `MetaInfo` class stores dataset metadata [include/xgboost/data.h:67-120]():
- `num_row_`, `num_col_`, `num_nonzero_`.
- `labels`, `weights_`, `base_margin_`.
- Feature metadata: `feature_names`, `feature_types`, `feature_weights`.

### DMatrix Variants
- **SimpleDMatrix**: In-memory CSR format [src/data/simple_dmatrix.cc]().
- **SparsePageDMatrix**: External memory support using on-disk paging [src/data/sparse_page_dmatrix.h]().
- **IterativeDMatrix**: Used for quantized data without full CSR materialization [src/data/iterative_dmatrix.h]().

**Sources:** [include/xgboost/data.h:67-207](), [src/data/simple_dmatrix.cc:28-107]()

---

## Prediction Systems

XGBoost uses specialized `Predictor` components to handle inference on different hardware.

| Predictor | Implementation | Features |
|-----------|----------------|----------|
| `cpu_predictor` | `CPUPredictor` | Optimized for multi-core CPUs, supports SHAP contributions. |
| `gpu_predictor` | `GPUPredictor` | High-throughput CUDA kernels for tree traversal. |

The `Learner` and `GBTree` select the appropriate predictor based on the `Context` and `tree_method` [src/gbm/gbtree.cc:99-118]().

**Sources:** [src/gbm/gbtree.cc:99-118](), [include/xgboost/predictor.h:1-50]()

---

## Plugin System

XGBoost features a registration-based plugin architecture. Components like `ObjFunction`, `Metric`, and `TreeUpdater` are registered using macros (e.g., `XGBOOST_REGISTER_OBJECTIVE`) and created via factory methods.

**SYCL Plugin**: Provides Intel hardware acceleration for histogram building and prediction [src/gbm/gbtree.cc:113-118]().
**Federated Learning**: Enables training on decentralized data without raw data exchange [src/c_api/c_api.cc:127-131]().

**Sources:** [src/gbm/gbtree.cc:54-56](), [src/c_api/c_api.cc:127-131]()

---

# Page: C API Layer

# C API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/rmm_plugin/README.rst](demo/rmm_plugin/README.rst)
- [doc/contrib/donate.rst](doc/contrib/donate.rst)
- [doc/contrib/unit_tests.rst](doc/contrib/unit_tests.rst)
- [doc/tutorials/c_api_tutorial.rst](doc/tutorials/c_api_tutorial.rst)
- [doc/tutorials/saving_model.rst](doc/tutorials/saving_model.rst)
- [include/xgboost/c_api.h](include/xgboost/c_api.h)
- [include/xgboost/data.h](include/xgboost/data.h)
- [include/xgboost/intrusive_ptr.h](include/xgboost/intrusive_ptr.h)
- [include/xgboost/json.h](include/xgboost/json.h)
- [include/xgboost/json_io.h](include/xgboost/json_io.h)
- [include/xgboost/string_view.h](include/xgboost/string_view.h)
- [plugin/sycl/README.md](plugin/sycl/README.md)
- [src/c_api/c_api.cc](src/c_api/c_api.cc)
- [src/c_api/c_api_utils.h](src/c_api/c_api_utils.h)
- [src/common/io.cc](src/common/io.cc)
- [src/common/io.h](src/common/io.h)
- [src/common/json.cc](src/common/json.cc)
- [src/data/adapter.h](src/data/adapter.h)
- [src/data/data.cc](src/data/data.cc)
- [src/data/simple_dmatrix.cc](src/data/simple_dmatrix.cc)
- [src/data/simple_dmatrix.h](src/data/simple_dmatrix.h)
- [src/data/sparse_page_dmatrix.cc](src/data/sparse_page_dmatrix.cc)
- [src/data/sparse_page_dmatrix.h](src/data/sparse_page_dmatrix.h)
- [src/data/sparse_page_source.cc](src/data/sparse_page_source.cc)
- [src/data/sparse_page_source.h](src/data/sparse_page_source.h)
- [tests/cpp/c_api/test_c_api.cc](tests/cpp/c_api/test_c_api.cc)
- [tests/cpp/common/test_intrusive_ptr.cc](tests/cpp/common/test_intrusive_ptr.cc)
- [tests/cpp/common/test_io.cc](tests/cpp/common/test_io.cc)
- [tests/cpp/common/test_json.cc](tests/cpp/common/test_json.cc)
- [tests/cpp/common/test_string_view.cc](tests/cpp/common/test_string_view.cc)
- [tests/cpp/data/test_adapter.cc](tests/cpp/data/test_adapter.cc)
- [tests/cpp/data/test_metainfo.cc](tests/cpp/data/test_metainfo.cc)
- [tests/cpp/data/test_simple_dmatrix.cc](tests/cpp/data/test_simple_dmatrix.cc)
- [tests/python/test_model_io.py](tests/python/test_model_io.py)

</details>



## Purpose and Scope

The C API Layer provides a stable, language-agnostic interface between XGBoost's language bindings (Python, R, JVM) and the core C++ library. It defines a set of C functions that expose XGBoost functionality through opaque handles and plain C types, enabling Foreign Function Interface (FFI) integration from higher-level languages. This layer handles marshaling of data structures, error propagation, and thread-local state management while maintaining ABI stability across releases.

For information about the Python interface that calls these C functions, see [3.1](). For the R interface, see [4.1](). For JVM integration, see [5](). For the core C++ implementation that this layer wraps, see [2.2]() and [2.3]().

## Architecture Overview

The C API serves as the architectural boundary between language-specific code and the C++ core library. All language bindings converge on this layer, which translates between C-compatible types and C++ objects.

Title: C API Interaction Flow
```mermaid
graph TB
    subgraph "Language Bindings Layer"
        Python["Python Package<br/>xgboost.core.py<br/>ctypes.CDLL"]
        R["R Package<br/>xgb.train<br/>.Call interface"]
        JVM["JVM Packages<br/>xgboost4j<br/>JNI"]
    end
    
    subgraph "C API Layer - c_api.h / c_api.cc"
        VersionFuncs["Version Functions<br/>XGBoostVersion<br/>XGBuildInfo"]
        ConfigFuncs["Global Config<br/>XGBSetGlobalConfig<br/>XGBGetGlobalConfig"]
        DMatrixFactory["DMatrix Factory Functions<br/>XGDMatrixCreateFromURI<br/>XGDMatrixCreateFromColumnar<br/>XGDMatrixCreateFromCSR<br/>XGDMatrixCreateFromCallback"]
        ProxyDMatrix["Proxy DMatrix<br/>XGProxyDMatrixCreate<br/>XGProxyDMatrixSetData*"]
        MetaInfoAPI["MetaInfo API<br/>XGDMatrixSetInfoFromInterface<br/>XGDMatrixGetFloatInfo<br/>XGDMatrixSetStrFeatureInfo"]
        DMatrixOps["DMatrix Operations<br/>XGDMatrixSliceDMatrix<br/>XGDMatrixNumRow<br/>XGDMatrixNumCol"]
        BoosterAPI["Booster API<br/>XGBoosterCreate<br/>XGBoosterUpdateOneIter<br/>XGBoosterPredict"]
    end
    
    subgraph "C++ Core Library"
        DMatrixImpl["DMatrix Implementations<br/>SimpleDMatrix<br/>SparsePageDMatrix<br/>QuantileDMatrix"]
        LearnerImpl["Learner<br/>learner.cc"]
        MetaInfoImpl["MetaInfo<br/>data.cc"]
    end
    
    subgraph "Handle Management"
        Handles["Opaque Handle Types<br/>DMatrixHandle = void*<br/>BoosterHandle = void*<br/>(wraps std::shared_ptr)"]
    end
    
    Python --> DMatrixFactory
    Python --> MetaInfoAPI
    Python --> BoosterAPI
    R --> DMatrixFactory
    R --> ConfigFuncs
    JVM --> DMatrixFactory
    
    DMatrixFactory --> Handles
    ProxyDMatrix --> Handles
    MetaInfoAPI --> Handles
    BoosterAPI --> Handles
    
    Handles --> DMatrixImpl
    Handles --> LearnerImpl
    
    DMatrixFactory --> DMatrixImpl
    MetaInfoAPI --> MetaInfoImpl
    BoosterAPI --> LearnerImpl
```

**Sources**: [src/c_api/c_api.cc:1-143](), [include/xgboost/c_api.h:1-120]()

## Handle Types and Lifetime Management

The C API uses opaque pointer handles to wrap C++ objects, hiding implementation details from language bindings while providing reference-counted lifetime management.

### Core Handle Types

| Handle Type | C++ Type Wrapped | Defined In |
|-------------|------------------|------------|
| `DMatrixHandle` | `std::shared_ptr<DMatrix>*` | [include/xgboost/c_api.h:49]() |
| `BoosterHandle` | `std::shared_ptr<Learner>*` | [include/xgboost/c_api.h:51]() |
| `CategoriesHandle` | `CatContainer*` | [include/xgboost/c_api.h:57]() |

### Handle Creation and Destruction Pattern

Title: Handle Lifecycle Management
```mermaid
graph LR
    Create["Factory Function<br/>(e.g., XGDMatrixCreateFromCSR)"]
    Alloc["Allocate Handle<br/>new std::shared_ptr&lt;DMatrix&gt;"]
    Store["Store raw pointer<br/>in DMatrixHandle"]
    UseAPI["Use in API calls<br/>(handle passed as void*)"]
    Free["XGDMatrixFree"]
    Dealloc["delete std::shared_ptr*<br/>(decrements refcount)"]
    
    Create --> Alloc
    Alloc --> Store
    Store --> UseAPI
    UseAPI --> Free
    Free --> Dealloc
```

The handle creation pattern ensures automatic memory management through reference counting. For example, `XGDMatrixFree` deletes the allocated `shared_ptr` wrapper, which in turn decrements the reference count of the underlying `DMatrix` object.

**Sources**: [include/xgboost/c_api.h:48-57](), [src/c_api/c_api.cc:56-66]()

## DMatrix Creation Functions

The C API provides multiple factory functions for creating `DMatrix` objects from various data sources. These functions typically instantiate a specific implementation like `SimpleDMatrix` or `SparsePageDMatrix`.

### DMatrix Creation Pathways

Title: DMatrix Creation Data Flow
```mermaid
graph TB
    subgraph "In-Memory Data Sources"
        URI["XGDMatrixCreateFromURI<br/>File: libsvm, csv, parquet"]
        Columnar["XGDMatrixCreateFromColumnar<br/>DataFrame columns"]
        Dense["XGDMatrixCreateFromDense<br/>Dense arrays"]
        CSR["XGDMatrixCreateFromCSR<br/>Sparse row format"]
        CSC["XGDMatrixCreateFromCSC<br/>Sparse column format"]
    end
    
    subgraph "Iterator-Based Sources"
        ExtMem["XGDMatrixCreateFromCallback<br/>External memory"]
        Quantile["XGQuantileDMatrixCreateFromCallback<br/>In-memory quantile"]
        ExtMemQuantile["XGExtMemQuantileDMatrixCreateFromCallback<br/>External memory quantile"]
    end
    
    subgraph "Proxy Mechanism"
        Proxy["XGProxyDMatrixCreate<br/>Temporary wrapper"]
        ProxySetters["XGProxyDMatrixSetData*<br/>Set data for current batch"]
    end
    
    subgraph "DMatrix Implementations"
        SimpleDM["SimpleDMatrix<br/>In-memory CSR"]
        SparsePgDM["SparsePageDMatrix<br/>External memory"]
        QuantileDM["IterativeDMatrix<br/>Histogram optimized"]
        ExtMemQDM["ExtMemQuantileDMatrix<br/>External + quantile"]
    end
    
    URI --> SimpleDM
    Columnar --> SimpleDM
    Dense --> SimpleDM
    CSR --> SimpleDM
    CSC --> SimpleDM
    
    Proxy --> ProxySetters
    ProxySetters --> ExtMem
    ProxySetters --> Quantile
    ProxySetters --> ExtMemQuantile
    
    ExtMem --> SparsePgDM
    Quantile --> QuantileDM
    ExtMemQuantile --> ExtMemQDM
```

### Function Categories

#### File-Based Creation

| Function | Description | Implementation |
|----------|-------------|----------------|
| `XGDMatrixCreateFromURI` | Load from file with URI parameters | [src/c_api/c_api.cc:276-289]() |
| `XGDMatrixCreateFromFile` | Deprecated file loader (since 2.0.0) | [include/xgboost/c_api.h:138-146]() |

#### Array Interface-Based Creation

These functions use JSON-encoded strings to describe data layouts following the `__array_interface__` or `__cuda_array_interface__` protocols.

| Function | Format | Implementation |
|----------|--------|----------------|
| `XGDMatrixCreateFromColumnar` | Column-wise dataframe | [include/xgboost/c_api.h:165-201]() |
| `XGDMatrixCreateFromDense` | Dense row-major array | [include/xgboost/c_api.h:234-245]() |
| `XGDMatrixCreateFromCSR` | Compressed Sparse Row | [include/xgboost/c_api.h:212-232]() |
| `XGDMatrixCreateFromCSC` | Compressed Sparse Column | [include/xgboost/c_api.h:247-268]() |

**Sources**: [include/xgboost/c_api.h:123-268](), [src/c_api/c_api.cc:276-289]()

## Callback-Based Data Loading

For datasets that require lazy loading or external memory, the C API provides a pull-based mechanism using callbacks and a `DMatrixProxy`.

### Callback Architecture

Title: External Memory Callback Sequence
```mermaid
sequenceDiagram
    participant User as User Code<br/>(Python/JVM)
    participant Proxy as DMatrixProxy
    participant Factory as XGDMatrix*FromCallback
    participant Source as SparsePageSource
    participant Iter as User Iterator<br/>(DataIterHandle)
    
    User->>Factory: Call factory function<br/>with iter + callbacks
    Factory->>Proxy: Create proxy DMatrix
    Factory->>Source: Initialize page source
    
    loop For each batch
        Source->>Iter: next(iter)
        Iter->>User: Invoke user callback
        User->>Proxy: XGProxyDMatrixSetData*
        Proxy->>Source: Provide batch data
        Source->>Source: Process & cache batch
    end
    
    Factory->>User: Return DMatrixHandle
```

### Iterator Types

1.  **External Memory Iterator**: Used via `XGDMatrixCreateFromCallback` [include/xgboost/c_api.h:489-514](). It instantiates a `SparsePageDMatrix` [src/data/sparse_page_dmatrix.cc:27-38]().
2.  **Quantile DMatrix Iterator**: Used via `XGQuantileDMatrixCreateFromCallback` [include/xgboost/c_api.h:519-555]() for in-memory histogram construction.
3.  **External Memory Quantile Iterator**: Used via `XGExtMemQuantileDMatrixCreateFromCallback` [include/xgboost/c_api.h:560-597]() which combines external memory caching with quantile sketching.

**Sources**: [include/xgboost/c_api.h:453-597](), [src/data/sparse_page_dmatrix.cc:27-88](), [src/data/sparse_page_source.h:177-206]()

## MetaInfo Management

The `MetaInfo` class stores labels, weights, and other metadata. The C API provides access to these fields via specific getters and setters.

### Info Accessors

| Field | Getter | Setter |
|-------|--------|--------|
| Labels | `XGDMatrixGetFloatInfo` | `XGDMatrixSetInfoFromInterface` |
| Weights | `XGDMatrixGetFloatInfo` | `XGDMatrixSetInfoFromInterface` |
| Base Margin | `XGDMatrixGetFloatInfo` | `XGDMatrixSetInfoFromInterface` |
| Group/QID | `XGDMatrixGetUIntInfo` | `XGDMatrixSetInfoFromInterface` |

The modern way to set metadata is `XGDMatrixSetInfoFromInterface`, which accepts a JSON array interface string [include/xgboost/c_api.h:651-662]().

### Categorical Data
Categorical information is managed via `CatContainer` [include/xgboost/data.h:41](). The C API exposes this through `XGDMatrixGetCategories` [include/xgboost/c_api.h:763-774]().

**Sources**: [include/xgboost/data.h:67-208](), [src/data/data.cc:70-168](), [include/xgboost/c_api.h:608-774]()

## Global Configuration and Build Info

### Global Configuration
Global settings like `nthread` or `verbosity` are managed through JSON strings.

- `XGBSetGlobalConfig`: Updates global settings [src/c_api/c_api.cc:154-171]().
- `XGBGetGlobalConfig`: Returns the current configuration as a JSON string [include/xgboost/c_api.h:114-118]().

### Build Information
`XGBuildInfo` provides a JSON string containing compile-time flags such as `USE_CUDA`, `USE_OPENMP`, and version information for dependencies like `GLIBC` or `GCC` [src/c_api/c_api.cc:83-143]().

**Sources**: [src/c_api/c_api.cc:83-221](), [include/xgboost/c_api.h:71-118]()

## Error Handling

The C API implements a thread-local error handling mechanism. Most functions return an `int` status code (0 for success, -1 for failure).

- `XGBGetLastError`: Retrieves the last error message recorded on the current thread [include/xgboost/c_api.h:80-90]().
- `API_BEGIN` / `API_END`: Macros used internally to wrap implementation logic in try-catch blocks and manage thread-local error state [src/c_api/c_api.cc:84-144]().

**Sources**: [include/xgboost/c_api.h:80-90](), [src/c_api/c_api.cc:84-144](), [src/common/api_entry.h:18-24]()

---

# Page: Learner System

# Learner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/xgboost/context.h](include/xgboost/context.h)
- [include/xgboost/gbm.h](include/xgboost/gbm.h)
- [include/xgboost/learner.h](include/xgboost/learner.h)
- [include/xgboost/metric.h](include/xgboost/metric.h)
- [include/xgboost/objective.h](include/xgboost/objective.h)
- [plugin/example/custom_obj.cc](plugin/example/custom_obj.cc)
- [python-package/xgboost/federated.py](python-package/xgboost/federated.py)
- [src/common/math.h](src/common/math.h)
- [src/common/random.cu](src/common/random.cu)
- [src/context.cc](src/context.cc)
- [src/gbm/gblinear.cc](src/gbm/gblinear.cc)
- [src/gbm/gbtree.cc](src/gbm/gbtree.cc)
- [src/gbm/gbtree.h](src/gbm/gbtree.h)
- [src/learner.cc](src/learner.cc)
- [src/metric/auc.cc](src/metric/auc.cc)
- [src/metric/auc.cu](src/metric/auc.cu)
- [src/metric/auc.h](src/metric/auc.h)
- [src/metric/elementwise_metric.cu](src/metric/elementwise_metric.cu)
- [src/metric/metric.cc](src/metric/metric.cc)
- [src/metric/metric_common.h](src/metric/metric_common.h)
- [src/metric/multiclass_metric.cu](src/metric/multiclass_metric.cu)
- [src/metric/rank_metric.cc](src/metric/rank_metric.cc)
- [src/metric/rank_metric.cu](src/metric/rank_metric.cu)
- [src/metric/survival_metric.cu](src/metric/survival_metric.cu)
- [src/objective/aft_obj.cu](src/objective/aft_obj.cu)
- [src/objective/hinge.cu](src/objective/hinge.cu)
- [src/objective/multiclass_obj.cu](src/objective/multiclass_obj.cu)
- [src/objective/objective.cc](src/objective/objective.cc)
- [src/objective/regression_loss.h](src/objective/regression_loss.h)
- [src/objective/regression_obj.cu](src/objective/regression_obj.cu)
- [src/tree/gpu_hist/sampler.cu](src/tree/gpu_hist/sampler.cu)
- [src/tree/hist/sampler.cc](src/tree/hist/sampler.cc)
- [tests/cpp/gbm/test_gbtree.cc](tests/cpp/gbm/test_gbtree.cc)
- [tests/cpp/metric/test_rank_metric.cc](tests/cpp/metric/test_rank_metric.cc)
- [tests/cpp/metric/test_survival_metric.cu](tests/cpp/metric/test_survival_metric.cu)
- [tests/cpp/objective/test_hinge.cc](tests/cpp/objective/test_hinge.cc)
- [tests/cpp/objective/test_multiclass_obj.cc](tests/cpp/objective/test_multiclass_obj.cc)
- [tests/cpp/objective/test_regression_obj.cc](tests/cpp/objective/test_regression_obj.cc)
- [tests/cpp/test_context.cc](tests/cpp/test_context.cc)
- [tests/cpp/test_learner.cc](tests/cpp/test_learner.cc)
- [tests/cpp/test_serialization.cc](tests/cpp/test_serialization.cc)
- [tests/python/test_collective.py](tests/python/test_collective.py)
- [tests/python/test_survival.py](tests/python/test_survival.py)

</details>



The Learner System is the central orchestrator of XGBoost that coordinates training, prediction, and evaluation. It serves as the primary technical interface integrating the Gradient Booster, Objective Function, Evaluation Metrics, and Data Management components.

## Architecture Overview

The Learner System manages the lifecycle of a model, from configuration and training to serialization and prediction. It encapsulates the high-level logic of the gradient boosting algorithm while delegating specific tasks to specialized sub-components.

### Code Entity Space Mapping

The following diagram maps the conceptual systems to their specific C++ class implementations.

```mermaid
classDiagram
    class "Learner" {
        <<Interface>>
        +Configure()
        +UpdateOneIter()
        +BoostOneIter()
        +EvalOneIter()
        +Predict()
    }
    
    class "LearnerModelParam" {
        +bst_feature_t num_feature
        +int32_t num_class
        +bst_target_t num_target
        +ParamArray base_score
    }
    
    class "GradientBooster" {
        <<Interface>>
        +DoBoost()
        +PredictBatch()
        +FeatureScore()
    }
    
    class "ObjFunction" {
        <<Interface>>
        +GetGradient()
        +PredTransform()
    }
    
    class "Metric" {
        <<Interface>>
        +Eval()
    }
    
    class "Context" {
        +DeviceOrd device
        +int nthread
    }
    
    "Learner" *-- "GradientBooster" : gbm_
    "Learner" *-- "ObjFunction" : obj_
    "Learner" *-- "Metric" : metrics_
    "Learner" *-- "Context" : ctx_
    "Learner" *-- "LearnerModelParam" : mparam_
```

**Sources:** [include/xgboost/learner.h:67-175](), [src/learner.cc:83-107](), [include/xgboost/gbm.h:37-170](), [include/xgboost/objective.h:58-200](), [include/xgboost/metric.h:57-120]()

## Core Components

### LearnerModelParam
`LearnerModelParam` (and its legacy counterpart `LearnerModelParamLegacy`) stores the fundamental state of the model. 
- **`num_feature`**: Total features expected in input [src/learner.cc:87-87]().
- **`base_score`**: The initial global bias (intercept). If `boost_from_average` is enabled, this is calculated from the training data labels [src/learner.cc:85-106]().
- **`num_class`**: Number of classes for multi-class tasks [src/learner.cc:89-89]().
- **`num_target`**: Number of output targets for multi-target regression [src/learner.cc:96-96]().

### Gradient Booster (GBM)
The `GradientBooster` interface handles the actual model updates.
- **`GBTree`**: The default booster for tree-based models. It maps the `tree_method` parameter (e.g., `hist`, `approx`, `exact`) to specific `TreeUpdater` sequences [src/gbm/gbtree.cc:45-71]().
- **`GBLinear`**: Implements parallel coordinate descent for linear models [src/gbm/gblinear.cc:58-66]().

### Objective Function
The `ObjFunction` calculates the gradient statistics (Gradients and Hessians) required for boosting. For example, `RegLossObj` handles regression losses by computing `GradientPair` values for each data point [src/objective/regression_obj.cu:127-184]().

**Sources:** [src/learner.cc:83-138](), [src/gbm/gbtree.h:171-205](), [src/gbm/gblinear.cc:58-66](), [src/objective/regression_obj.cu:144-184]()

## Execution Flow

### Training Orchestration
The training process is driven by `UpdateOneIter`. This function coordinates the data flow between the objective and the booster.

```mermaid
sequenceDiagram
    participant L as Learner (MainLearner)
    participant O as ObjFunction
    participant G as GradientBooster
    participant D as DMatrix

    L->>L: InitBaseScore(train_dmatrix)
    L->>L: PredictRaw(train_dmatrix, &preds)
    L->>O: GetGradient(preds, info, iter, &gpair)
    Note over O: Calculates Grad/Hess
    L->>G: DoBoost(train_dmatrix, &gpair, &cache)
    Note over G: Builds trees or updates weights
    G->>G: UpdateTreeLeaf()
```

**Sources:** [src/learner.cc:1502-1580](), [src/gbm/gbtree.cc:203-206](), [include/xgboost/gbm.h:82-83]()

### Prediction Pipeline
Prediction supports multiple modes defined in `PredictionType`: `kValue`, `kMargin`, `kContribution`, `kLeaf`, etc. [include/xgboost/learner.h:41-49]().
1. **`PredictBatch`**: Used for standard inference. It delegates to the booster's `PredictBatch` implementation [src/gbm/gbtree.cc:497-534]().
2. **`InplacePredict`**: Optimized for low-latency inference using a `ProxyDMatrix` to avoid data copying [include/xgboost/learner.h:131-133]().

**Sources:** [src/learner.cc:1681-1817](), [src/gbm/gbtree.cc:497-534](), [src/gbm/gblinear.cc:146-153]()

## Evaluation and Metrics
The `EvalOneIter` method iterates through provided validation datasets and computes scores using registered `Metric` objects [src/learner.cc:1582-1631]().
- **Element-wise Metrics**: Metrics like `rmse`, `mae`, and `logloss` are computed via a `Reduce` operation that aggregates losses across samples [src/metric/elementwise_metric.cu:47-104]().
- **Ranking Metrics**: Metrics like `NDCG` or `MAP` require group-wise sorting and evaluation [src/metric/rank_metric.cc:111-141]().
- **GPU Metrics**: Specialized implementations for AUC and other metrics utilize Thrust for high-performance reduction on device [src/metric/auc.cu:88-170]().

**Sources:** [src/learner.cc:1582-1631](), [src/metric/elementwise_metric.cu:107-164](), [src/metric/rank_metric.cc:111-141](), [src/metric/auc.cu:88-170]()

## Serialization
The Learner manages model persistence through `SaveModel` and `LoadModel`. XGBoost uses a JSON-based format (or Universal Binary JSON) to store:
- **Model Parameters**: Stored in the `learner_model_param` field [src/learner.cc:865-915]().
- **Booster State**: The GBM serializes its internal structures (e.g., `RegTree` objects for `GBTree`) [src/gbm/gbtree.cc:418-424]().
- **Objective/Metric State**: Any internal parameters required for the task [src/objective/regression_obj.cu:135-135]().

**Sources:** [src/learner.cc:865-953](), [src/gbm/gbtree.cc:418-424](), [src/gbm/gblinear.cc:95-107]()

---

# Page: Data Handling System

# Data Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/xgboost/c_api.h](include/xgboost/c_api.h)
- [include/xgboost/data.h](include/xgboost/data.h)
- [src/c_api/c_api.cc](src/c_api/c_api.cc)
- [src/c_api/c_api.cu](src/c_api/c_api.cu)
- [src/common/ref_resource_view.h](src/common/ref_resource_view.h)
- [src/data/adapter.h](src/data/adapter.h)
- [src/data/array_interface.h](src/data/array_interface.h)
- [src/data/cat_container.cc](src/data/cat_container.cc)
- [src/data/cat_container.cu](src/data/cat_container.cu)
- [src/data/cat_container.cuh](src/data/cat_container.cuh)
- [src/data/cat_container.h](src/data/cat_container.h)
- [src/data/data.cc](src/data/data.cc)
- [src/data/data.cu](src/data/data.cu)
- [src/data/device_adapter.cuh](src/data/device_adapter.cuh)
- [src/data/ellpack_page.cc](src/data/ellpack_page.cc)
- [src/data/ellpack_page.cu](src/data/ellpack_page.cu)
- [src/data/ellpack_page.cuh](src/data/ellpack_page.cuh)
- [src/data/ellpack_page.h](src/data/ellpack_page.h)
- [src/data/ellpack_page_raw_format.cu](src/data/ellpack_page_raw_format.cu)
- [src/data/ellpack_page_raw_format.h](src/data/ellpack_page_raw_format.h)
- [src/data/ellpack_page_source.cu](src/data/ellpack_page_source.cu)
- [src/data/ellpack_page_source.h](src/data/ellpack_page_source.h)
- [src/data/extmem_quantile_dmatrix.cc](src/data/extmem_quantile_dmatrix.cc)
- [src/data/extmem_quantile_dmatrix.cu](src/data/extmem_quantile_dmatrix.cu)
- [src/data/gradient_index.cu](src/data/gradient_index.cu)
- [src/data/gradient_index_page_source.cc](src/data/gradient_index_page_source.cc)
- [src/data/gradient_index_page_source.h](src/data/gradient_index_page_source.h)
- [src/data/iterative_dmatrix.cc](src/data/iterative_dmatrix.cc)
- [src/data/iterative_dmatrix.cu](src/data/iterative_dmatrix.cu)
- [src/data/iterative_dmatrix.h](src/data/iterative_dmatrix.h)
- [src/data/proxy_dmatrix.cc](src/data/proxy_dmatrix.cc)
- [src/data/proxy_dmatrix.cu](src/data/proxy_dmatrix.cu)
- [src/data/proxy_dmatrix.h](src/data/proxy_dmatrix.h)
- [src/data/simple_dmatrix.cc](src/data/simple_dmatrix.cc)
- [src/data/simple_dmatrix.cu](src/data/simple_dmatrix.cu)
- [src/data/simple_dmatrix.h](src/data/simple_dmatrix.h)
- [src/data/sparse_page_dmatrix.cc](src/data/sparse_page_dmatrix.cc)
- [src/data/sparse_page_dmatrix.cu](src/data/sparse_page_dmatrix.cu)
- [src/data/sparse_page_dmatrix.h](src/data/sparse_page_dmatrix.h)
- [src/data/sparse_page_source.cc](src/data/sparse_page_source.cc)
- [src/data/sparse_page_source.h](src/data/sparse_page_source.h)
- [tests/cpp/c_api/test_c_api.cc](tests/cpp/c_api/test_c_api.cc)
- [tests/cpp/data/test_adapter.cc](tests/cpp/data/test_adapter.cc)
- [tests/cpp/data/test_array_interface.cc](tests/cpp/data/test_array_interface.cc)
- [tests/cpp/data/test_array_interface.h](tests/cpp/data/test_array_interface.h)
- [tests/cpp/data/test_ellpack_page.cu](tests/cpp/data/test_ellpack_page.cu)
- [tests/cpp/data/test_ellpack_page_raw_format.cu](tests/cpp/data/test_ellpack_page_raw_format.cu)
- [tests/cpp/data/test_iterative_dmatrix.cu](tests/cpp/data/test_iterative_dmatrix.cu)
- [tests/cpp/data/test_metainfo.cc](tests/cpp/data/test_metainfo.cc)
- [tests/cpp/data/test_metainfo.cu](tests/cpp/data/test_metainfo.cu)
- [tests/cpp/data/test_proxy_dmatrix.cc](tests/cpp/data/test_proxy_dmatrix.cc)
- [tests/cpp/data/test_proxy_dmatrix.cu](tests/cpp/data/test_proxy_dmatrix.cu)
- [tests/cpp/data/test_simple_dmatrix.cc](tests/cpp/data/test_simple_dmatrix.cc)
- [tests/cpp/encoder/test_ordinal.cc](tests/cpp/encoder/test_ordinal.cc)
- [tests/cpp/encoder/test_ordinal.cu](tests/cpp/encoder/test_ordinal.cu)
- [tests/cpp/encoder/test_ordinal.h](tests/cpp/encoder/test_ordinal.h)
- [tests/cpp/gbm/test_gblinear.cu](tests/cpp/gbm/test_gblinear.cu)
- [tests/cpp/gbm/test_gbtree.cu](tests/cpp/gbm/test_gbtree.cu)
- [tests/cpp/plugin/test_sycl_predictor.cc](tests/cpp/plugin/test_sycl_predictor.cc)

</details>



## Purpose and Scope

This document describes XGBoost's data handling system, which manages the ingestion, storage, and access of training and prediction data. The system centers around the `DMatrix` abstraction and provides multiple variants optimized for different scenarios (in-memory, external memory, quantized). This page covers data adapters that normalize diverse input formats, internal storage representations, metadata management through `MetaInfo`, and the batch iteration pattern used throughout training.

For information about how specific tree construction algorithms access data, see [Tree Construction](#2.4). For distributed data handling, see [Distributed and Federated Training Architecture](#diagram-4-in-overview).

## DMatrix Architecture Overview

The `DMatrix` class hierarchy provides a unified interface for accessing data regardless of the underlying storage format or memory location.

```mermaid
classDiagram
    class DMatrix {
        <<abstract>>
        +MetaInfo Info()
        +Context* Ctx()
        +GetBatches~T~()
        +Load(uri) DMatrix*
        +Create(adapter) DMatrix*
        +Slice(ridxs) DMatrix*
    }
    
    class SimpleDMatrix {
        -shared_ptr~SparsePage~ sparse_page_
        -shared_ptr~CSCPage~ column_page_
        -shared_ptr~GHistIndexMatrix~ gradient_index_
        -shared_ptr~EllpackPage~ ellpack_page_
        -MetaInfo info_
        -BatchParam batch_param_
        +GetRowBatches()
        +GetColumnBatches()
        +GetGradientIndex()
        +GetEllpackBatches()
    }
    
    class SparsePageDMatrix {
        -shared_ptr~SparsePageSource~ sparse_page_source_
        -shared_ptr~CSCPageSource~ column_source_
        -shared_ptr~GHistIndexSource~ ghist_index_source_
        -variant~EllpackPageSource~ ellpack_page_source_
        -map~string,Cache~ cache_info_
        -ExtMemInfo ext_info_
        -string cache_prefix_
        +GetRowBatches()
        +InitializeSparsePage()
        +NumBatches()
    }
    
    class IterativeDMatrix {
        -shared_ptr~GHistIndexMatrix~ page_
        -MetaInfo info_
        +GetBatches~GHistIndexMatrix~()
    }
    
    class DMatrixProxy {
        -variant adapter_
        +SetCudaArray()
        +SetColumnar()
        +SetArray()
        +SetCsr()
    }
    
    DMatrix <|-- SimpleDMatrix
    DMatrix <|-- SparsePageDMatrix
    DMatrix <|-- IterativeDMatrix
    DMatrix <|-- DMatrixProxy
```

Sources: [include/xgboost/data.h:573-707](), [src/data/simple_dmatrix.h:20-58](), [src/data/sparse_page_dmatrix.h:63-140](), [src/data/iterative_dmatrix.h:25-50]()

### DMatrix Factory Pattern

DMatrix creation is handled through factory methods that dispatch based on input type:

```mermaid
graph TD
    API["C API Functions<br/>XGDMatrixCreate*"]
    
    FromFile["XGDMatrixCreateFromURI"]
    FromIter["XGDMatrixCreateFromDataIter"]
    FromCallback["XGDMatrixCreateFromCallback<br/>XGQuantileDMatrixCreateFromCallback"]
    FromArray["XGDMatrixCreateFromDense<br/>XGDMatrixCreateFromCSR<br/>XGDMatrixCreateFromColumnar"]
    
    FileAdapter["FileAdapter"]
    DataIterAdapter["IteratorAdapter"]
    ProxyDMatrix["DMatrixProxy"]
    ArrayAdapter["ArrayAdapter<br/>CSRArrayAdapter<br/>ColumnarAdapter"]
    
    SimpleDM["SimpleDMatrix"]
    SparsePgDM["SparsePageDMatrix"]
    QuantileDM["IterativeDMatrix"]
    
    API --> FromFile
    API --> FromIter
    API --> FromCallback
    API --> FromArray
    
    FromFile --> FileAdapter
    FromIter --> DataIterAdapter
    FromCallback --> ProxyDMatrix
    FromArray --> ArrayAdapter
    
    FileAdapter --> SimpleDM
    DataIterAdapter --> SimpleDM
    ProxyDMatrix --> SparsePgDM
    ProxyDMatrix --> QuantileDM
    ArrayAdapter --> SimpleDM
```

Sources: [src/c_api/c_api.cc:262-567](), [include/xgboost/data.h:629-695]()

## Data Adapters

Data adapters normalize diverse input formats into a common interface that DMatrix can consume. Each adapter implements an iterator pattern that yields batches containing "lines" (typically rows) of data.

### Adapter Interface Contract

All adapters must provide:
- `BeforeFirst()`: Reset to beginning
- `Next()`: Advance to next batch
- `Value()`: Get current batch
- Batch must provide `GetLine(idx)` returning elements as `COOTuple{row, col, value}`

```mermaid
graph LR
    subgraph "Input Formats"
        Dense["Dense Array<br/>numpy, float*"]
        CSR["CSR Matrix<br/>scipy.sparse.csr"]
        CSC["CSC Matrix<br/>scipy.sparse.csc"]
        Columnar["Columnar<br/>pandas, cuDF"]
        File["File<br/>libsvm, csv"]
    end
    
    subgraph "Adapters"
        DenseAd["DenseAdapter<br/>ArrayAdapter"]
        CSRAd["CSRArrayAdapter"]
        CSCAd["CSCArrayAdapter"]
        ColAd["ColumnarAdapter"]
        FileAd["FileAdapter"]
    end
    
    subgraph "Batch Interface"
        Batch["AdapterBatch<br/>GetLine(idx)<br/>Size()"]
        Line["Line<br/>GetElement(idx)<br/>returns COOTuple"]
    end
    
    Dense --> DenseAd
    CSR --> CSRAd
    CSC --> CSCAd
    Columnar --> ColAd
    File --> FileAd
    
    DenseAd --> Batch
    CSRAd --> Batch
    CSCAd --> Batch
    ColAd --> Batch
    FileAd --> Batch
    
    Batch --> Line
```

Sources: [src/data/adapter.h:28-103]()

### Key Adapter Implementations

| Adapter | Input Format | Use Case | Row/Column Major |
|---------|--------------|----------|------------------|
| `DenseAdapter` | Raw float pointer | Legacy C API | Row [src/data/adapter.h:134-134]() |
| `ArrayAdapter` | Array interface JSON | NumPy, PyTorch tensors | Row [src/data/adapter.h:161-161]() |
| `CSRArrayAdapter` | Indptr + Indices + Data | scipy.sparse.csr_matrix | Row [src/data/adapter.h:225-225]() |
| `CSCArrayAdapter` | Indptr + Indices + Data | scipy.sparse.csc_matrix | Column [src/data/adapter.h:269-269]() |
| `ColumnarAdapter` | List of column arrays | pandas, cuDF DataFrames | Column [src/data/adapter.h:345-345]() |
| `FileAdapter` | File URI | LibSVM, CSV files | Row [src/data/adapter.h:501-501]() |

Sources: [src/data/adapter.h:105-560]()

### Array Interface Protocol

XGBoost uses the Python `__array_interface__` and `__cuda_array_interface__` protocols for zero-copy data sharing. The `ArrayInterfaceHandler` validates the version (up to 3) and extracts the data pointer, shape, and type string [src/data/array_interface.h:132-157]().

```mermaid
graph TD
    JSON["JSON String<br/>{data:[ptr,readonly],<br/>shape:[rows,cols],<br/>typestr:'&lt;f4',<br/>version:3}"]
    
    ArrayInterface["ArrayInterface&lt;2&gt;<br/>Parse JSON<br/>Validate shape/type"]
    
    TypeDispatch["DispatchDType<br/>Handle different types<br/>float32, float64, int32, etc"]
    
    View["ArrayInterfaceHandler<br/>Typed access<br/>operator(row,col)"]
    
    DMatrix["DMatrix Construction"]
    
    JSON --> ArrayInterface
    ArrayInterface --> TypeDispatch
    TypeDispatch --> View
    View --> DMatrix
```

Sources: [src/data/array_interface.h:102-157](), [src/c_api/c_api.cc:490-567]()

## DMatrix Variants

### SimpleDMatrix

`SimpleDMatrix` is the default in-memory implementation optimized for datasets that fit in RAM. It stores data primarily in a `SparsePage` (CSR) format [src/data/simple_dmatrix.h:46-46]().

**Key Characteristics**:
- Lazy generation of derived formats: `CSCPage`, `GHistIndexMatrix`, and `EllpackPage` [src/data/simple_dmatrix.cc:109-171]().
- Caches derived formats using `BatchParam` to track if regeneration is needed based on parameters like `max_bin` [src/data/simple_dmatrix.cc:147-167]().

Sources: [src/data/simple_dmatrix.h:20-58](), [src/data/simple_dmatrix.cc:29-220]()

### SparsePageDMatrix

`SparsePageDMatrix` implements external memory support for datasets larger than RAM. It utilizes `SparsePageSource` to manage disk-backed cache files [src/data/sparse_page_dmatrix.h:107-107]().

**Architecture**:
- **Initialization**: Iterates through the data once to build the `SparsePage` cache and collect `MetaInfo` [src/data/sparse_page_dmatrix.cc:63-88]().
- **Page Sources**: Provides specialized sources for row-wise, column-wise, and gradient index access [src/data/sparse_page_dmatrix.cc:131-165]().

Sources: [src/data/sparse_page_dmatrix.h:25-62](), [src/data/sparse_page_dmatrix.cc:23-256]()

### Cache Management

The `Cache` struct records metadata about binary cache files, including the file path and page offsets [src/data/sparse_page_source.h:44-54]().

```mermaid
classDiagram
    class Cache {
        +bool written
        +bool on_host
        +string name
        +string format
        +vector~bst_idx_t~ offset
        +Push(n_bytes)
        +View(i) pair~offset,length~
        +Bytes(i) bst_idx_t
        +Commit()
        +Size() bst_idx_t
    }
    
    class SparsePageSource {
        -shared_ptr~Cache~ cache_
        -AlignedFileWriteStream writer_
        -PrivateMmapConstStream reader_
        +Iter() BatchIterator
        +Reset()
    }
    
    SparsePageSource --> Cache
```

Sources: [src/data/sparse_page_source.h:44-89](), [src/data/sparse_page_source.cc:15-47]()

### QuantileDMatrix (IterativeDMatrix)

`IterativeDMatrix` (often referred to as `QuantileDMatrix` in the API) stores data in pre-quantized form. It is designed for histogram-based methods and can be initialized from an iterator [src/data/iterative_dmatrix.cc:36-40]().

Sources: [src/data/iterative_dmatrix.h:25-50](), [src/data/iterative_dmatrix.cc:36-40]()

## Internal Storage Formats

### SparsePage (CSR Format)

The primary storage format is Compressed Sparse Row (CSR). A `SparsePage` contains a vector of `Entry` objects and a vector of offsets defining row boundaries [include/xgboost/data.h:364-367]().

```mermaid
graph LR
    subgraph "SparsePage Structure"
        Offset["offset: HostDeviceVector&lt;bst_idx_t&gt;<br/>[0, 2, 5, 7, ...]<br/>Row boundaries"]
        Data["data: HostDeviceVector&lt;Entry&gt;<br/>[(idx:0,val:1.2),<br/>(idx:2,val:3.4), ...]<br/>Column index + value"]
        BaseRowID["base_rowid: size_t<br/>Starting row for this page"]
    end
    
    Offset -.->|"offset[i] to offset[i+1]"| Data
```

Sources: [include/xgboost/data.h:354-445]()

### EllpackPage (GPU Format)

`EllpackPage` provides a memory-efficient representation for GPU training. It uses a compressed bin buffer and histogram cuts to map feature values to bins [src/data/ellpack_page.cu:56-66]().

**Key Components**:
- `EllpackAccessorImpl`: Provides kernel-level access to bin indices [src/data/ellpack_page.cuh:26-56]().
- `CompressBinEllpackKernel`: CUDA kernel that assigns feature values to bins and writes to a compressed buffer [src/data/ellpack_page.cu:57-134]().

Sources: [src/data/ellpack_page.h](), [src/data/ellpack_page.cu:56-134](), [src/data/ellpack_page.cuh:26-160]()

## MetaInfo and Metadata Management

`MetaInfo` stores metadata such as labels, weights, and feature types. It always remains in memory [include/xgboost/data.h:67-70]().

### Supported Metadata Fields

| Field | Type | Description |
|-------|------|-------------|
| `labels` | Tensor<float,2> | Target values [include/xgboost/data.h:79-79]() |
| `weights_` | HostDeviceVector<float> | Instance weights [include/xgboost/data.h:88-88]() |
| `base_margin_` | Matrix<float> | Initial predictions [include/xgboost/data.h:94-94]() |
| `group_ptr_` | Vector<bst_group_t> | Group boundaries for ranking [include/xgboost/data.h:86-86]() |
| `feature_types` | HostDeviceVector<FeatureType> | Numerical or categorical [include/xgboost/data.h:115-115]() |

Sources: [include/xgboost/data.h:67-120](), [src/data/data.cc:206-695]()

### Category Support

XGBoost handles categorical features via `CatContainer`. It manages the encoding of categories and provides accessors for both CPU and GPU [src/data/cat_container.h:30-60]().

Sources: [src/data/cat_container.h](), [src/data/cat_container.cc:15-50]()

## C API Entry Points

The C API provides functions to create DMatrices from various sources.

| Function | Purpose |
|----------|---------|
| `XGDMatrixCreateFromURI` | Load data from a file URI [include/xgboost/c_api.h:161-161]() |
| `XGDMatrixCreateFromMat` | Create from a dense matrix [include/xgboost/c_api.h:218-218]() |
| `XGDMatrixCreateFromCSR` | Create from CSR arrays [include/xgboost/c_api.h:258-258]() |
| `XGQuantileDMatrixCreateFromCallback` | Create a QuantileDMatrix using an iterator [include/xgboost/c_api.h:545-545]() |

Sources: [include/xgboost/c_api.h:134-601](), [src/c_api/c_api.cc:262-567]()

## Data Slicing

DMatrix supports row-wise and column-wise slicing. Row slicing creates a new `SimpleDMatrix` containing only the specified rows, copying data into a new `SparsePage` [src/data/simple_dmatrix.cc:33-57]().

Sources: [src/data/simple_dmatrix.cc:33-86](), [include/xgboost/data.h:140-140]()

---

# Page: Tree Construction

# Tree Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/xgboost/base.h](include/xgboost/base.h)
- [include/xgboost/multi_target_tree_model.h](include/xgboost/multi_target_tree_model.h)
- [include/xgboost/tree_model.h](include/xgboost/tree_model.h)
- [include/xgboost/tree_updater.h](include/xgboost/tree_updater.h)
- [src/common/column_matrix.h](src/common/column_matrix.h)
- [src/common/device_helpers.cuh](src/common/device_helpers.cuh)
- [src/common/hist_util.cc](src/common/hist_util.cc)
- [src/common/hist_util.h](src/common/hist_util.h)
- [src/common/partition_builder.h](src/common/partition_builder.h)
- [src/common/random.cc](src/common/random.cc)
- [src/common/random.h](src/common/random.h)
- [src/common/row_set.h](src/common/row_set.h)
- [src/tree/common_row_partitioner.h](src/tree/common_row_partitioner.h)
- [src/tree/hist/evaluate_splits.h](src/tree/hist/evaluate_splits.h)
- [src/tree/io_utils.h](src/tree/io_utils.h)
- [src/tree/multi_target_tree_model.cc](src/tree/multi_target_tree_model.cc)
- [src/tree/param.h](src/tree/param.h)
- [src/tree/split_evaluator.h](src/tree/split_evaluator.h)
- [src/tree/tree_model.cc](src/tree/tree_model.cc)
- [src/tree/updater_approx.cc](src/tree/updater_approx.cc)
- [src/tree/updater_colmaker.cc](src/tree/updater_colmaker.cc)
- [src/tree/updater_gpu_common.cuh](src/tree/updater_gpu_common.cuh)
- [src/tree/updater_gpu_hist.cu](src/tree/updater_gpu_hist.cu)
- [src/tree/updater_prune.cc](src/tree/updater_prune.cc)
- [src/tree/updater_quantile_hist.cc](src/tree/updater_quantile_hist.cc)
- [src/tree/updater_refresh.cc](src/tree/updater_refresh.cc)
- [src/tree/updater_sync.cc](src/tree/updater_sync.cc)
- [tests/cpp/common/test_column_matrix.cc](tests/cpp/common/test_column_matrix.cc)
- [tests/cpp/common/test_device_helpers.cu](tests/cpp/common/test_device_helpers.cu)
- [tests/cpp/common/test_partition_builder.cc](tests/cpp/common/test_partition_builder.cc)
- [tests/cpp/common/test_random.cc](tests/cpp/common/test_random.cc)
- [tests/cpp/tree/hist/test_evaluate_splits.cc](tests/cpp/tree/hist/test_evaluate_splits.cc)
- [tests/cpp/tree/test_approx.cc](tests/cpp/tree/test_approx.cc)
- [tests/cpp/tree/test_column_split.cc](tests/cpp/tree/test_column_split.cc)
- [tests/cpp/tree/test_column_split.h](tests/cpp/tree/test_column_split.h)
- [tests/cpp/tree/test_common_partitioner.cc](tests/cpp/tree/test_common_partitioner.cc)
- [tests/cpp/tree/test_evaluate_splits.h](tests/cpp/tree/test_evaluate_splits.h)
- [tests/cpp/tree/test_gpu_hist.cu](tests/cpp/tree/test_gpu_hist.cu)
- [tests/cpp/tree/test_multi_target_tree_model.cc](tests/cpp/tree/test_multi_target_tree_model.cc)
- [tests/cpp/tree/test_quantile_hist.cc](tests/cpp/tree/test_quantile_hist.cc)
- [tests/cpp/tree/test_tree_model.cc](tests/cpp/tree/test_tree_model.cc)

</details>



This page explains how XGBoost builds decision trees, which is a core component of the gradient boosting algorithm. Tree construction is the process of creating decision trees that minimize a specified loss function by making optimal splits based on training data.

For prediction-related operations using the constructed trees, see [Prediction Systems](#2.5).

## Overview

XGBoost implements multiple algorithms for tree construction, each with different trade-offs in terms of accuracy, speed, and resource requirements. At a high level, all tree construction methods follow a similar process:

```mermaid
graph TD
    Init["Initialize Tree & Root Node"] --> FindSplit["Find Best Split for Current Nodes"]
    FindSplit --> ApplySplit["Apply Splits"]
    ApplySplit --> UpdatePosition["Update Data Partitioning"]
    UpdatePosition --> CheckStop{"Stopping Criteria Met?"}
    CheckStop -->|No| FindSplit
    CheckStop -->|Yes| Finalize["Finalize Tree"]
```

The key differences between the algorithms lie in how they find the best splits and how they handle data partitioning. XGBoost offers three main tree construction updaters:

1.  **Exact Greedy Algorithm** (`grow_colmaker`): Examines all possible splits on all features.
2.  **Approximate Histogram-based Algorithm** (`grow_quantile_histmaker`): Uses histograms to approximate splits.
3.  **GPU-accelerated Histogram Algorithm** (`grow_gpu_hist`): GPU implementation of the histogram approach.

Sources:
- [src/tree/updater_colmaker.cc:59-75]()
- [src/tree/updater_quantile_hist.cc:50-52]()
- [src/tree/updater_gpu_hist.cu:60-61]()

## Tree Building Process

The tree construction process consists of these key steps:

1.  **Data Preparation**: Convert input data into a format suitable for the algorithm (original format, gradient index, or ELLPACK for GPU).
2.  **Initialize Root**: Calculate gradient statistics for the root node.
3.  **Expand Nodes**: For each level of the tree:
    *   Find the best split points for current nodes.
    *   Apply the splits to create new nodes.
    *   Partition data instances to the new nodes.
4.  **Finalize Tree**: When stopping criteria are met (max depth, max leaves, min loss reduction, etc.), finalize leaf values.

The high-level orchestration is often handled by a `Driver` and specific `Updater` implementations.

Source:
- [src/tree/updater_quantile_hist.cc:94-151]()

## Tree Construction Algorithms

### Exact Greedy Algorithm

The exact algorithm (`grow_colmaker`) performs a complete scan of all possible split points for each feature to find the globally optimal split. It is implemented in the `ColMaker` class and its internal `Builder`.

```mermaid
graph TD
    subgraph "ColMaker::Builder Process"
        Initialize["InitData() & InitNewNode()"] --> Sort["Access SortedCSCPage"]
        Sort --> FindSplit["FindSplit() per feature"]
        FindSplit --> SelectBest["Update tree with best split"]
        SelectBest --> ResetPos["ResetPosition()"]
        ResetPos --> UpdateQueue["UpdateQueueExpand()"]
        UpdateQueue --> NextLevel["Process next depth"]
    end
```

Key characteristics:
*   **Precise**: Examines every possible split point.
*   **Computationally expensive**: Requires accessing sorted feature values, typically via `SortedCSCPage`.
*   **Memory constraints**: Does not support external memory or distributed training in the current implementation. [src/tree/updater_colmaker.cc:98-105]()
*   **Categorical features**: Does not support categorical features directly. [src/tree/updater_colmaker.cc:106-108]()

Source:
- [src/tree/updater_colmaker.cc:157-181]()

### Histogram-based Algorithm (CPU)

The histogram-based algorithm (`grow_quantile_histmaker`) approximates the best splits by first binning continuous features into discrete bins, then building histograms of gradient statistics.

For details, see [CPU Histogram Method](#2.4.1).

Key components:
*   **Sketching**: `SketchOnDMatrix` determines bin boundaries (`HistogramCuts`). [src/common/hist_util.cc:53-83]()
*   **Gradient Index**: `GHistIndexMatrix` maps original feature values to bin indices.
*   **Histogram Building**: Uses `MultiHistogramBuilder` to accumulate `GradientPair` statistics into bins.
*   **Row Partitioner**: `CommonRowPartitioner` tracks which instances belong to which tree node. [src/tree/common_row_partitioner.h:1-20]()

Sources:
- [src/tree/updater_quantile_hist.cc:157-162]()
- [src/common/hist_util.h:39-61]()

### GPU Histogram Algorithm

The GPU implementation (`grow_gpu_hist`) accelerates the histogram-based approach using CUDA parallelism. It uses specialized structures like `GPUHistMakerDevice` to manage device-side state.

For details, see [GPU Histogram Method](#2.4.2).

```mermaid
graph TD
    subgraph "GPUHistMaker Implementation"
        Init["GPUHistMakerDevice::Reset()"] --> Quantize["GradientQuantiser"]
        Quantize --> BuildHist["DeviceHistogramBuilder::Build()"]
        BuildHist --> Eval["GPUHistEvaluator::Evaluate()"]
        Eval --> Apply["Update RegTree on Host"]
        Apply --> Part["RowPartitioner::UpdatePosition()"]
        Part --> Loop["Next level/nodes"]
    end
```

Key optimizations:
*   **ELLPACK Format**: `EllpackPage` provides efficient memory access for GPU threads. [src/tree/updater_gpu_hist.cu:29-30]()
*   **Gradient Quantization**: `GradientQuantiser` uses fixed-point representation to leverage fast integer atomics. [src/tree/updater_gpu_hist.cu:37]()
*   **Row Partitioner**: `RowPartitioner` specialized for GPU-based instance reordering. [src/tree/updater_gpu_hist.cu:38]()

Sources:
- [src/tree/updater_gpu_hist.cu:80-167]()
- [src/tree/updater_gpu_hist.cu:172-200]()

## Core Data Structures

### HistogramCuts
Stores the bin boundaries for all features. It includes `cut_values_` (the actual thresholds) and `cut_ptrs_` (indices into values for each feature).

Source:
- [src/common/hist_util.h:39-63]()

### RegTree::Node
The physical representation of a tree node. It uses a compact bit-packed structure to store the split index, default direction, and either a split condition or a leaf value.

Source:
- [include/xgboost/tree_model.h:89-130]()

### TrainParam
Contains hyperparameters that control the tree building process, such as `max_depth`, `learning_rate`, `min_split_loss` (gamma), and `reg_lambda`.

Source:
- [src/tree/param.h:25-80]()

## Special Features

### Histogram Subtraction Trick
When a parent node is split into two children, the histogram for the second child can be calculated by subtracting the first child's histogram from the parent's histogram. This reduces computation by 50% for the second child.

Source:
- [src/common/hist_util.cc:112-121]()

### Multi-target Trees
XGBoost supports trees that predict multiple targets simultaneously. This is handled by specialized builders like `MultiTargetHistBuilder` which manage `GradientPair` vectors for multiple outputs.

Source:
- [src/tree/updater_quantile_hist.cc:157-162]()
- [include/xgboost/multi_target_tree_model.h:1-20]()

## References

*   **CPU Histogram**: [src/tree/updater_quantile_hist.cc:1-50]()
*   **GPU Histogram**: [src/tree/updater_gpu_hist.cu:1-80]()
*   **Exact Greedy**: [src/tree/updater_colmaker.cc:1-60]()
*   **Histogram Utilities**: [src/common/hist_util.h:1-100]()
*   **Tree Model**: [include/xgboost/tree_model.h:1-100]()

---

# Page: CPU Histogram Method

# CPU Histogram Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [include/xgboost/byteswap.h](include/xgboost/byteswap.h)
- [ops/pipeline/build-cuda-clang.sh](ops/pipeline/build-cuda-clang.sh)
- [ops/pipeline/run-clang-tidy-clang-cuda.sh](ops/pipeline/run-clang-tidy-clang-cuda.sh)
- [src/common/bitfield.h](src/common/bitfield.h)
- [src/common/column_matrix.h](src/common/column_matrix.h)
- [src/common/hist_util.cc](src/common/hist_util.cc)
- [src/common/hist_util.cu](src/common/hist_util.cu)
- [src/common/hist_util.cuh](src/common/hist_util.cuh)
- [src/common/hist_util.h](src/common/hist_util.h)
- [src/common/partition_builder.h](src/common/partition_builder.h)
- [src/common/quantile.cc](src/common/quantile.cc)
- [src/common/quantile.cu](src/common/quantile.cu)
- [src/common/quantile.cuh](src/common/quantile.cuh)
- [src/common/quantile.h](src/common/quantile.h)
- [src/common/row_set.h](src/common/row_set.h)
- [src/common/threading_utils.cc](src/common/threading_utils.cc)
- [src/common/threading_utils.h](src/common/threading_utils.h)
- [src/data/gradient_index.cc](src/data/gradient_index.cc)
- [src/data/gradient_index.h](src/data/gradient_index.h)
- [src/data/quantile_dmatrix.cu](src/data/quantile_dmatrix.cu)
- [src/tree/common_row_partitioner.h](src/tree/common_row_partitioner.h)
- [src/tree/constraints.cu](src/tree/constraints.cu)
- [src/tree/constraints.cuh](src/tree/constraints.cuh)
- [src/tree/hist/evaluate_splits.h](src/tree/hist/evaluate_splits.h)
- [src/tree/hist/histogram.h](src/tree/hist/histogram.h)
- [src/tree/split_evaluator.h](src/tree/split_evaluator.h)
- [src/tree/updater_approx.cc](src/tree/updater_approx.cc)
- [src/tree/updater_quantile_hist.cc](src/tree/updater_quantile_hist.cc)
- [tests/cpp/common/test_column_matrix.cc](tests/cpp/common/test_column_matrix.cc)
- [tests/cpp/common/test_hist_util.cc](tests/cpp/common/test_hist_util.cc)
- [tests/cpp/common/test_hist_util.cu](tests/cpp/common/test_hist_util.cu)
- [tests/cpp/common/test_hist_util.h](tests/cpp/common/test_hist_util.h)
- [tests/cpp/common/test_partition_builder.cc](tests/cpp/common/test_partition_builder.cc)
- [tests/cpp/common/test_quantile.cc](tests/cpp/common/test_quantile.cc)
- [tests/cpp/common/test_quantile.cu](tests/cpp/common/test_quantile.cu)
- [tests/cpp/common/test_quantile.h](tests/cpp/common/test_quantile.h)
- [tests/cpp/common/test_threading_utils.cc](tests/cpp/common/test_threading_utils.cc)
- [tests/cpp/data/test_gradient_index.cc](tests/cpp/data/test_gradient_index.cc)
- [tests/cpp/tree/hist/test_evaluate_splits.cc](tests/cpp/tree/hist/test_evaluate_splits.cc)
- [tests/cpp/tree/hist/test_histogram.cc](tests/cpp/tree/hist/test_histogram.cc)
- [tests/cpp/tree/test_approx.cc](tests/cpp/tree/test_approx.cc)
- [tests/cpp/tree/test_column_split.cc](tests/cpp/tree/test_column_split.cc)
- [tests/cpp/tree/test_column_split.h](tests/cpp/tree/test_column_split.h)
- [tests/cpp/tree/test_common_partitioner.cc](tests/cpp/tree/test_common_partitioner.cc)
- [tests/cpp/tree/test_constraints.cu](tests/cpp/tree/test_constraints.cu)
- [tests/cpp/tree/test_evaluate_splits.h](tests/cpp/tree/test_evaluate_splits.h)
- [tests/cpp/tree/test_quantile_hist.cc](tests/cpp/tree/test_quantile_hist.cc)

</details>



## Purpose and Scope

This document covers the CPU histogram-based tree construction method implemented in XGBoost, accessible via the `grow_quantile_histmaker` tree updater. This method constructs decision trees by building histograms of quantized gradient statistics and evaluating splits on these histograms. It is the default and recommended tree method for CPU training in XGBoost.

For GPU histogram construction, see [2.4.2](). For the approximate histogram method that reconstructs quantiles for each tree, see the `grow_histmaker` updater in [src/tree/updater_approx.cc]().

**Sources**: [src/tree/updater_quantile_hist.cc:1-6]()

---

## Overview

The CPU histogram method consists of two main builder classes that share common infrastructure:

- **`QuantileHistMaker`**: The tree updater interface that delegates to builder implementations [src/tree/updater_quantile_hist.cc:504-504]().
- **`HistUpdater`**: Builder for single-target (scalar output) trees [src/tree/updater_quantile_hist.cc:315-315]().
- **`MultiTargetHistBuilder`**: Builder for multi-target (vector output) trees [src/tree/updater_quantile_hist.cc:157-157]().

Both builders follow the same general pattern: quantize input data, build histograms of gradient statistics, evaluate splits on histograms, and partition rows to child nodes.

Title: CPU Histogram Architecture
```mermaid
graph TB
    QuantileHistMaker["QuantileHistMaker<br/>(TreeUpdater)"]
    HistUpdater["HistUpdater<br/>(single-target)"]
    MultiTargetHistBuilder["MultiTargetHistBuilder<br/>(multi-target)"]
    
    QuantileHistMaker -->|"delegates to"| HistUpdater
    QuantileHistMaker -->|"delegates to"| MultiTargetHistBuilder
    
    subgraph "Shared Infrastructure"
        GHistIndexMatrix["GHistIndexMatrix<br/>(quantized data)"]
        MultiHistogramBuilder["MultiHistogramBuilder<br/>(histogram construction)"]
        HistEvaluator["HistEvaluator<br/>(split evaluation)"]
        CommonRowPartitioner["CommonRowPartitioner<br/>(row assignment)"]
    end
    
    HistUpdater -->|uses| GHistIndexMatrix
    HistUpdater -->|uses| MultiHistogramBuilder
    HistUpdater -->|uses| HistEvaluator
    HistUpdater -->|uses| CommonRowPartitioner
    
    MultiTargetHistBuilder -->|uses| GHistIndexMatrix
    MultiTargetHistBuilder -->|uses| MultiHistogramBuilder
    MultiTargetHistBuilder -->|uses| HistMultiEvaluator
    MultiTargetHistBuilder -->|uses| CommonRowPartitioner
```

**Sources**: [src/tree/updater_quantile_hist.cc:118-595](), [src/tree/updater_quantile_hist.cc:504-595](), [src/tree/updater_quantile_hist.cc:315-501](), [src/tree/updater_quantile_hist.cc:118-310]()

---

## Key Data Structures

### GHistIndexMatrix

The `GHistIndexMatrix` stores the quantized representation of the training data where continuous feature values are mapped to discrete bin indices. This quantization enables efficient histogram construction and reduces memory usage.

Title: Quantized Data Representation
```mermaid
graph LR
    subgraph "Raw Data"
        SparsePage["SparsePage<br/>(CSR format)"]
    end
    
    subgraph "GHistIndexMatrix"
        index["index: Index<br/>(compressed bin indices)"]
        row_ptr["row_ptr: vector&lt;size_t&gt;<br/>(CSR row pointers)"]
        cut["cut: HistogramCuts<br/>(bin boundaries)"]
        columns["columns_: ColumnMatrix<br/>(column-wise access)"]
    end
    
    SparsePage -->|"quantize"| index
    SparsePage -->|"build"| row_ptr
    
    index -->|"compressed with"| cut
    index -->|"transposed to"| columns
```

The `Index` class supports compression for dense data by storing bin offsets per feature rather than absolute bin indices, reducing storage from 32-bit to 8-bit or 16-bit integers when possible [src/common/hist_util.h:201-205]().

**Sources**: [src/data/gradient_index.h:43-295](), [src/common/hist_util.h:228-351](), [src/common/hist_util.cc:143-147]()

### ColumnMatrix

The `ColumnMatrix` provides column-wise access to the quantized data, which is essential for efficient histogram construction. It supports both dense and sparse column representations.

Title: Columnar Data Storage
```mermaid
graph TB
    ColumnMatrix["ColumnMatrix"]
    
    subgraph "Column Types"
        DenseColumn["DenseColumnIter&lt;BinIdxT, any_missing&gt;<br/>(contiguous bin indices)"]
        SparseColumn["SparseColumnIter&lt;BinIdxT&gt;<br/>(row indices + bin indices)"]
    end
    
    subgraph "Storage"
        index_["index_: vector&lt;uint8_t&gt;<br/>(bin data)"]
        row_ind_["row_ind_: vector&lt;size_t&gt;<br/>(row indices for sparse)"]
        missing_["missing_: MissingIndicator<br/>(bitfield for missing values)"]
        type_["type_: vector&lt;ColumnType&gt;<br/>(dense/sparse per feature)"]
    end
    
    ColumnMatrix -->|contains| DenseColumn
    ColumnMatrix -->|contains| SparseColumn
    
    DenseColumn -->|reads from| index_
    DenseColumn -->|checks| missing_
    SparseColumn -->|reads from| index_
    SparseColumn -->|reads from| row_ind_
```

**Sources**: [src/common/column_matrix.h:147-436](), [src/common/column_matrix.h:112-138](), [src/common/column_matrix.h:63-106]()

### BoundedHistCollection

The `BoundedHistCollection` manages histogram storage with a cache size limit. When the cache is full, it evicts older histograms while keeping the most recently used ones.

**Sources**: [src/tree/hist/hist_cache.h:1-200]()

---

## Training Flow

The tree construction follows a breadth-first expansion strategy managed by the `Driver` class. The `UpdateTree` function template orchestrates the entire process:

Title: CPU Histogram Training Logic
```mermaid
graph TD
    Start["UpdateTree()"]
    InitData["InitData()<br/>(setup data structures)"]
    InitRoot["InitRoot()<br/>(build root histogram)"]
    
    Start --> InitData
    InitData --> InitRoot
    InitRoot --> PushDriver["driver.Push(root_candidate)"]
    PushDriver --> Pop["expand_set = driver.Pop()"]
    
    Pop --> CheckEmpty{"expand_set.empty()?"}
    CheckEmpty -->|yes| LeafPartition["LeafPartition()<br/>(assign leaf IDs)"]
    CheckEmpty -->|no| ApplySplit
    
    ApplySplit["ApplyTreeSplit()<br/>(create child nodes)"]
    ApplySplit --> UpdatePosition["UpdatePosition()<br/>(partition rows)"]
    UpdatePosition --> CheckValid{"valid_candidates?"}
    
    CheckValid -->|yes| BuildHist["BuildHistogram()<br/>(child histograms)"]
    CheckValid -->|no| Push["driver.Push(best_splits)"]
    
    BuildHist --> EvalSplits["EvaluateSplits()<br/>(find best splits)"]
    EvalSplits --> Push
    Push --> Pop
    
    LeafPartition --> End["End"]
```

### UpdateTree Function Template

The `UpdateTree` function template at [src/tree/updater_quantile_hist.cc:94-151]() is parameterized by `ExpandEntry` type (either `CPUExpandEntry` or `MultiExpandEntry`) and the updater type. Key steps:

1. **InitData** [src/tree/updater_quantile_hist.cc:99-99](): Initialize partitioner for each data batch, allocate histogram storage.
2. **InitRoot** [src/tree/updater_quantile_hist.cc:103-103](): Compute root gradient sum, build root histogram, evaluate root split.
3. **Loop until no candidates**:
   - **ApplyTreeSplit** [src/tree/updater_quantile_hist.cc:121-121](): Create child nodes in tree.
   - **UpdatePosition** [src/tree/updater_quantile_hist.cc:129-129](): Partition training instances to left/right children.
   - **BuildHistogram** [src/tree/updater_quantile_hist.cc:133-133](): Build histograms for child nodes.
   - **EvaluateSplits** [src/tree/updater_quantile_hist.cc:142-142](): Find best split for each child.
4. **LeafPartition** [src/tree/updater_quantile_hist.cc:149-149](): Assign final leaf IDs to training instances.

**Sources**: [src/tree/updater_quantile_hist.cc:94-151]()

---

## Histogram Construction

Histogram construction is the most performance-critical operation. The `MultiHistogramBuilder` class manages parallel histogram building with subtraction tricks.

### Build Strategy

For each internal node, we can either:
1. **Build explicitly**: Scan rows assigned to the node and accumulate gradient statistics into bins.
2. **Subtract from parent**: Use sibling's histogram: `hist[node] = hist[parent] - hist[sibling]`.

Title: Histogram Build Logic
```mermaid
graph TB
    subgraph "Node Assignment Strategy"
        Parent["Parent Node<br/>hist computed"]
        Left["Left Child"]
        Right["Right Child"]
        
        Parent -->|"build explicitly"| Left
        Parent -->|"subtract:<br/>right = parent - left"| Right
    end
    
    subgraph "BuildHistLeftRight"
        AssignNodes["AssignNodes()<br/>(decide build vs subtract)"]
        BuildHist["BuildHist()<br/>(parallel build)"]
        SyncHist["SyncHistogram()<br/>(reduce + subtract)"]
        
        AssignNodes --> BuildHist
        BuildHist --> SyncHist
    end
```

**Function: `BuildHistLeftRight`**

[src/tree/hist/histogram.h:197-240]() implements the main entry point that:
1. Calls `AssignNodes` to determine which nodes to build explicitly vs subtract.
2. For each data batch (page), calls `BuildHist` to accumulate histograms.
3. Calls `SyncHistogram` to perform allreduce in distributed mode and compute subtraction.

**Sources**: [src/tree/hist/histogram.h:197-240](), [src/common/hist_util.cc:88-121]()

### Parallel Histogram Accumulation

The core histogram building happens in `BuildHist`, which dispatches to specialized kernels based on data characteristics:

Title: Histogram Building Kernels
```mermaid
graph LR
    BuildHist["BuildHist&lt;any_missing&gt;()"]
    
    subgraph "Dispatch by Data Format"
        RowWise["RowsWiseBuildHistKernel<br/>(iterate rows, then features)"]
        ColWise["ColsWiseBuildHistKernel<br/>(iterate features, then rows)"]
    end
    
    subgraph "Optimizations"
        Prefetch["Software Prefetch<br/>(for sparse access)"]
        Compression["Bin Compression<br/>(8/16/32-bit indices)"]
    end
    
    BuildHist -->|"read_by_column=false"| RowWise
    BuildHist -->|"read_by_column=true"| ColWise
    
    RowWise -->|uses| Prefetch
    RowWise -->|supports| Compression
```

**Row-wise Kernel**: [src/common/hist_util.cc:212-285]()
- Iterates over rows in the node.
- For each row, iterates over features and accumulates gradients into histogram bins.
- Uses software prefetching for non-contiguous access patterns.
- Supports compressed bin indices for dense data.

**Column-wise Kernel**: [src/common/hist_util.cc:288-335]()
- Iterates over features first, then rows.
- Can be more cache-friendly for certain sparsity patterns.
- Controlled by `read_by_column` parameter.

**Sources**: [src/common/hist_util.cc:212-335](), [src/common/hist_util.cc:370-389]()

### Parallel Reduction

The `ParallelGHistBuilder` manages thread-local histogram buffers and merges them:

1. Each thread gets initialized histogram buffer.
2. Threads accumulate into their local buffers in parallel.
3. `ReduceToRows` merges thread-local histograms into the target histogram [src/tree/updater_quantile_hist.cc:59-71]().

**Sources**: [src/tree/updater_quantile_hist.cc:59-71](), [src/common/hist_util.h:473-642]()

---

## Split Evaluation

The `HistEvaluator` class evaluates potential splits by scanning histogram bins and computing gain for each possible split point.

### Split Enumeration

For numerical features, the evaluator performs both forward and backward scans to handle missing values correctly:

Title: Split Search Strategy
```mermaid
graph TB
    EvaluateSplits["EvaluateSplits()"]
    
    subgraph "Per Feature Type"
        Numerical["Numerical Feature"]
        Categorical["Categorical Feature"]
    end
    
    subgraph "Numerical Split"
        Forward["EnumerateSplit&lt;+1&gt;<br/>(left accumulate)"]
        Backward["EnumerateSplit&lt;-1&gt;<br/>(right accumulate)"]
        CheckMissing{"missing values?"}
        
        Forward --> CheckMissing
        CheckMissing -->|yes| Backward
        CheckMissing -->|no| Skip["skip backward"]
    end
    
    subgraph "Categorical Split"
        OneHot["EnumerateOneHot<br/>(one-hot encoding)"]
        Partition["EnumeratePart<br/>(partition-based)"]
        CheckBins{"n_bins <= max_cat_to_onehot?"}
        
        CheckBins -->|yes| OneHot
        CheckBins -->|no| Partition
    end
    
    EvaluateSplits --> Numerical
    EvaluateSplits --> Categorical
    Numerical --> Forward
    Categorical --> CheckBins
```

**Sources**: [src/tree/hist/evaluate_splits.h:332-414](), [src/tree/hist/evaluate_splits.h:261-329]()

### Numerical Feature Enumeration

**Forward Scan** [src/tree/hist/evaluate_splits.h:261-329]():
- Accumulates gradient sum from left to right.
- For each bin, computes: `left_sum += hist[bin]`, `right_sum = parent_sum - left_sum`.
- Evaluates split gain and updates best split if improved.

**Backward Scan**: Same as forward but accumulates right to left, handles missing values going to the right child.

**Split Gain Calculation**:
```
gain = CalcSplitGain(left_sum, right_sum) - parent_gain
```

**Sources**: [src/tree/hist/evaluate_splits.h:261-329]()

### Categorical Feature Splits

**One-Hot Encoding** [src/tree/hist/evaluate_splits.h:112-170]():
- Used when number of categories <= `max_cat_to_onehot` (default: 4).
- Each category is evaluated independently.
- Tests both `category == value` (left) and `category != value` (right).

**Partition-Based** [src/tree/hist/evaluate_splits.h:188-255]():
- Used for high-cardinality categoricals.
- Sorts categories by gradient/hessian ratio.
- Enumerates all possible partitions of sorted categories.

**Sources**: [src/tree/hist/evaluate_splits.h:112-255]()

---

## Row Partitioning

After applying a split to the tree, training instances must be partitioned to the left and right child nodes. The `CommonRowPartitioner` manages this using the `PartitionBuilder`.

Title: Row Partitioning Flow
```mermaid
graph TB
    UpdatePosition["UpdatePosition()"]
    
    subgraph "Column Split Mode"
        CollectDecisions["Collect local decisions<br/>(decision_bits_)"]
        AllreduceBits["Allreduce decision bits"]
        ApplyDecisions["Apply decisions to partition"]
    end
    
    subgraph "Row Split Mode"
        DirectPartition["Direct partition<br/>(PartitionBuilder)"]
    end
    
    UpdatePosition -->|"is_col_split_=true"| CollectDecisions
    UpdatePosition -->|"is_col_split_=false"| DirectPartition
    
    CollectDecisions --> AllreduceBits
    AllreduceBits --> ApplyDecisions
    
    subgraph "PartitionBuilder Operations"
        PartitionKernel["PartitionKernel<br/>(split rows by predicate)"]
        MergePartitions["MergePartitions<br/>(merge thread results)"]
    end
    
    DirectPartition --> PartitionKernel
    ApplyDecisions --> PartitionKernel
    PartitionKernel --> MergePartitions
```

**Sources**: [src/tree/common_row_partitioner.h:195-276](), [src/common/partition_builder.h:32-258]()

---

## Multi-Target Support

The `MultiTargetHistBuilder` extends histogram construction to vector-output trees where each leaf predicts multiple targets.

Title: Single vs Multi-Target Comparison
```mermaid
graph LR
    subgraph "Single-Target (HistUpdater)"
        ScalarHist["1D Histogram<br/>(n_bins gradients)"]
        ScalarEval["HistEvaluator<br/>(scalar weights)"]
    end
    
    subgraph "Multi-Target (MultiTargetHistBuilder)"
        VectorHist["nD Histograms<br/>(n_bins × n_targets)"]
        VectorEval["HistMultiEvaluator<br/>(vector weights)"]
    end
    
    ScalarHist -->|"extends to"| VectorHist
    ScalarEval -->|"extends to"| VectorEval
```

**Histogram Storage**: Instead of one histogram per node, we maintain `n_targets` histograms per node, one for each output dimension.

**Sources**: [src/tree/updater_quantile_hist.cc:157-310](), [src/tree/hist/evaluate_splits.h:476-600]()

---

## Distributed Training Support

Both row-split and column-split distributed training are supported.

### Row-Split Distribution

In row-split mode, each worker has all features but different training instances:

1. **Quantile Sketch**: Workers independently sketch local data, then sync via allreduce [src/common/quantile.cc:93-154]().
2. **Histogram Sync**: After building local histograms, they are allreduced in `SyncHistogram` [src/tree/hist/histogram.h:178-195]().
3. **Gradient Sum**: Root gradient sum is allreduced via `GlobalSum` [src/tree/updater_quantile_hist.cc:15-16]().

Title: Row-Split Histogram Synchronization
```mermaid
graph TB
    subgraph "Worker 0"
        Data0["Rows 0-999"]
        Hist0["Local Histogram"]
    end
    
    subgraph "Worker 1"
        Data1["Rows 1000-1999"]
        Hist1["Local Histogram"]
    end
    
    subgraph "Allreduce"
        Sync["collective::Allreduce"]
    end
    
    Hist0 -->|"partial histogram"| Sync
    Hist1 -->|"partial histogram"| Sync
    Sync -->|"global histogram"| Hist0
    Sync -->|"global histogram"| Hist1
```

**Sources**: [src/tree/hist/histogram.h:178-195](), [src/common/quantile.cc:93-154]()

### Column-Split Distribution

In column-split mode, each worker has all instances but different features:

1. **Quantile Sketch**: Each worker sketches its local features independently.
2. **Split Evaluation**: Each worker finds best split among its local features.
3. **Split Allgather**: Workers exchange their best local splits via `AllgatherColumnSplit` [src/tree/hist/evaluate_splits.h:36-70]().
4. **Row Partitioning**: All workers use the global best split to partition rows using allreduced decision bits [src/tree/common_row_partitioner.h:58-175]().

**Sources**: [src/tree/hist/evaluate_splits.h:36-70](), [src/tree/common_row_partitioner.h:32-176]()

---

## Configuration Parameters

Key parameters from `HistMakerTrainParam` [src/tree/hist/hist_param.h:1-100]():

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_cached_hist_node` | Maximum number of cached histograms | 65536 |
| `debug_synchronize` | Verify tree consistency in distributed mode | false |

Standard `TrainParam` parameters [src/tree/param.h:1-300]() that affect behavior:

| Parameter | Description |
|-----------|-------------|
| `max_bin` | Maximum number of bins for continuous features |
| `max_cat_to_onehot` | Threshold for one-hot vs partition categorical splits |
| `sparse_threshold` | Threshold to determine dense vs sparse columns |

**Sources**: [src/tree/hist/hist_param.h:1-100](), [src/tree/param.h:1-300]()

---

## Performance Characteristics

### Memory Usage

**Histogram Storage**: `n_nodes × n_bins × sizeof(GradientPairPrecise)` where typically `n_bins ≈ 256 × n_features`.

**Bin Compression**: Dense data with few bins uses 8-bit or 16-bit indices instead of 32-bit, reducing `GHistIndexMatrix` size by up to 4× [src/common/hist_util.h:201-205]().

### Computation Optimization

1. **Subtraction Trick**: Reduces histogram builds by ~50% by computing sibling histograms via subtraction [src/common/hist_util.cc:109-121]().
2. **Parallel Histogram Building**: Thread-level parallelism via `ParallelFor` [src/common/threading_utils.h:1-100]().
3. **Software Prefetching**: Used in row-wise kernel for sparse data [src/common/hist_util.cc:25-29]().

**Sources**: [src/common/hist_util.cc:25-121](), [src/tree/updater_quantile_hist.cc:59-71]()

---

# Page: GPU Histogram Method

# GPU Histogram Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/xgboost/base.h](include/xgboost/base.h)
- [python-package/xgboost/testing/multi_target.py](python-package/xgboost/testing/multi_target.py)
- [src/common/algorithm.cuh](src/common/algorithm.cuh)
- [src/common/device_helpers.cuh](src/common/device_helpers.cuh)
- [src/common/random.cc](src/common/random.cc)
- [src/common/random.h](src/common/random.h)
- [src/tree/gpu_hist/evaluate_splits.cu](src/tree/gpu_hist/evaluate_splits.cu)
- [src/tree/gpu_hist/evaluate_splits.cuh](src/tree/gpu_hist/evaluate_splits.cuh)
- [src/tree/gpu_hist/evaluator.cu](src/tree/gpu_hist/evaluator.cu)
- [src/tree/gpu_hist/expand_entry.cu](src/tree/gpu_hist/expand_entry.cu)
- [src/tree/gpu_hist/expand_entry.cuh](src/tree/gpu_hist/expand_entry.cuh)
- [src/tree/gpu_hist/feature_groups.cu](src/tree/gpu_hist/feature_groups.cu)
- [src/tree/gpu_hist/feature_groups.cuh](src/tree/gpu_hist/feature_groups.cuh)
- [src/tree/gpu_hist/histogram.cu](src/tree/gpu_hist/histogram.cu)
- [src/tree/gpu_hist/histogram.cuh](src/tree/gpu_hist/histogram.cuh)
- [src/tree/gpu_hist/leaf_sum.cu](src/tree/gpu_hist/leaf_sum.cu)
- [src/tree/gpu_hist/multi_evaluate_splits.cu](src/tree/gpu_hist/multi_evaluate_splits.cu)
- [src/tree/gpu_hist/multi_evaluate_splits.cuh](src/tree/gpu_hist/multi_evaluate_splits.cuh)
- [src/tree/gpu_hist/quantiser.cu](src/tree/gpu_hist/quantiser.cu)
- [src/tree/gpu_hist/quantiser.cuh](src/tree/gpu_hist/quantiser.cuh)
- [src/tree/gpu_hist/row_partitioner.cu](src/tree/gpu_hist/row_partitioner.cu)
- [src/tree/gpu_hist/row_partitioner.cuh](src/tree/gpu_hist/row_partitioner.cuh)
- [src/tree/param.h](src/tree/param.h)
- [src/tree/updater_colmaker.cc](src/tree/updater_colmaker.cc)
- [src/tree/updater_gpu_common.cuh](src/tree/updater_gpu_common.cuh)
- [src/tree/updater_gpu_hist.cu](src/tree/updater_gpu_hist.cu)
- [src/tree/updater_gpu_hist.cuh](src/tree/updater_gpu_hist.cuh)
- [tests/cpp/common/test_device_helpers.cu](tests/cpp/common/test_device_helpers.cu)
- [tests/cpp/common/test_random.cc](tests/cpp/common/test_random.cc)
- [tests/cpp/tree/gpu_hist/dummy_quantizer.cuh](tests/cpp/tree/gpu_hist/dummy_quantizer.cuh)
- [tests/cpp/tree/gpu_hist/test_evaluate_splits.cu](tests/cpp/tree/gpu_hist/test_evaluate_splits.cu)
- [tests/cpp/tree/gpu_hist/test_histogram.cu](tests/cpp/tree/gpu_hist/test_histogram.cu)
- [tests/cpp/tree/gpu_hist/test_multi_evaluate_splits.cu](tests/cpp/tree/gpu_hist/test_multi_evaluate_splits.cu)
- [tests/cpp/tree/gpu_hist/test_multi_histogram.cu](tests/cpp/tree/gpu_hist/test_multi_histogram.cu)
- [tests/cpp/tree/gpu_hist/test_row_partitioner.cu](tests/cpp/tree/gpu_hist/test_row_partitioner.cu)
- [tests/cpp/tree/gpu_hist/test_sampler.cu](tests/cpp/tree/gpu_hist/test_sampler.cu)
- [tests/cpp/tree/test_gpu_hist.cu](tests/cpp/tree/test_gpu_hist.cu)
- [tests/cpp/tree/test_tree_policy.cc](tests/cpp/tree/test_tree_policy.cc)
- [tests/python-gpu/test_gpu_multi_target.py](tests/python-gpu/test_gpu_multi_target.py)
- [tests/python/test_multi_target.py](tests/python/test_multi_target.py)

</details>



## Purpose and Scope

This document describes the GPU-accelerated histogram-based tree construction method in XGBoost. The GPU histogram method builds decision trees using CUDA kernels to parallelize histogram computation, split evaluation, and data partitioning across GPU threads and blocks. It is designed for high-throughput training on NVIDIA GPUs, supporting both in-core and external memory (out-of-core) datasets.

For CPU-based histogram construction, see [CPU Histogram Method](2.4.1). For how trained trees are used for inference, see [Prediction Systems](2.5).

## High-Level Architecture

The GPU histogram method is implemented as a `TreeUpdater` registered under the name `"grow_gpu_hist"`. It constructs decision trees level-by-level using gradient histograms computed on the GPU. The implementation coordinates several specialized components for histogram building, split evaluation, and data management.

### System Components and Code Entities

The following diagram maps high-level system responsibilities to specific C++/CUDA classes and functions.

**System Architecture and Code Mapping**
```mermaid
graph TD
    subgraph "Entry Point [src/tree/updater_gpu_hist.cu]"
        GPUHistMaker["GPUHistMaker<br/>(TreeUpdater)"]
    end
    
    subgraph "Core Device Logic [src/tree/updater_gpu_hist.cu]"
        GPUHistMakerDevice["GPUHistMakerDevice<br/>Main training loop"]
        MultiTargetHistMaker["MultiTargetHistMaker<br/>Multi-target variant"]
    end
    
    subgraph "Histogram Management [src/tree/gpu_hist/]"
        DeviceHistogramBuilder["DeviceHistogramBuilder<br/>Builds histograms"]
        DeviceHistogramStorage["DeviceHistogramStorage<br/>Memory allocation"]
        FeatureGroups["FeatureGroups<br/>Shared memory optimization"]
        GradientQuantiser["GradientQuantiser<br/>Fixed-point quantization"]
    end
    
    subgraph "Split Evaluation [src/tree/gpu_hist/]"
        GPUHistEvaluator["GPUHistEvaluator<br/>Evaluates split candidates"]
        EvaluateSplitAgent["EvaluateSplitAgent<br/>CUDA kernel agent"]
    end
    
    subgraph "Data Partitioning [src/tree/gpu_hist/]"
        RowPartitioner["RowPartitioner<br/>Tracks row-to-node mapping"]
        SortPositionBatch["SortPositionBatch<br/>Partitioning engine"]
    end
    
    subgraph "Data Format [src/data/]"
        EllpackPage["EllpackPage<br/>GPU-optimized data"]
    end
    
    GPUHistMaker --> GPUHistMakerDevice
    GPUHistMaker --> MultiTargetHistMaker
    
    GPUHistMakerDevice --> DeviceHistogramBuilder
    GPUHistMakerDevice --> GPUHistEvaluator
    GPUHistMakerDevice --> RowPartitioner
    GPUHistMakerDevice --> GradientQuantiser
    
    DeviceHistogramBuilder --> DeviceHistogramStorage
    DeviceHistogramBuilder --> FeatureGroups
    DeviceHistogramBuilder --> EllpackPage
    
    GPUHistEvaluator --> EvaluateSplitAgent
    RowPartitioner --> SortPositionBatch
```
Sources: [src/tree/updater_gpu_hist.cu:60-757](), [src/tree/gpu_hist/histogram.cu:1-150](), [src/tree/gpu_hist/evaluate_splits.cu:42-100](), [src/tree/gpu_hist/row_partitioner.cuh:145-150]()

## Core Training Loop

### GPUHistMakerDevice

`GPUHistMakerDevice` implements the main training loop for single-target trees. It maintains all device-side state and coordinates the lifecycle of tree construction.

**Training Iteration Data Flow**
```mermaid
graph TD
    Start["Start: UpdateTree"] --> Reset["Reset(gpair, dmat)<br/>src/tree/updater_gpu_hist.cu:172"]
    Reset --> InitRoot["InitRoot(dmat, tree)<br/>src/tree/updater_gpu_hist.cu:217"]
    InitRoot --> Pop["Pop expand_set from driver<br/>src/tree/updater_gpu_hist.cu:731"]
    Pop --> CheckEmpty{"expand_set<br/>empty?"}
    
    CheckEmpty -->|No| ApplySplits["ApplyTreeSplit<br/>src/tree/gpu_hist/evaluate_splits.cu:169"]
    ApplySplits --> PartitionBuild["PartitionAndBuildHist<br/>src/tree/updater_gpu_hist.cu:449"]
    PartitionBuild --> EvaluateSplits["EvaluateSplits<br/>src/tree/updater_gpu_hist.cu:253"]
    EvaluateSplits --> PushCandidates["Push valid candidates to driver"]
    PushCandidates --> Pop
    
    CheckEmpty -->|Yes| Finalize["FinalisePosition<br/>src/tree/updater_gpu_hist.cu:548"]
    Finalize --> End["End"]
```
Sources: [src/tree/updater_gpu_hist.cu:80-757](), [src/tree/updater_gpu_hist.cu:172-215](), [src/tree/updater_gpu_hist.cu:717-756]()

### Key Methods

| Method | Purpose | Source |
|--------|---------|--------|
| `Reset` | Initialize partitioners, evaluator, and quantiser for a new tree iteration. | [src/tree/updater_gpu_hist.cu:172-215]() |
| `PartitionAndBuildHist` | Updates row positions and builds histograms for child nodes. Dispatches to `UpdatePositionBatch` and `BuildHistogram`. | [src/tree/updater_gpu_hist.cu:449-514]() |
| `EvaluateSplits` | Evaluates split candidates for all active nodes using `GPUHistEvaluator`. | [src/tree/updater_gpu_hist.cu:253-336]() |
| `FinalisePosition` | Maps all rows to their final leaf positions after tree construction is complete. | [src/tree/updater_gpu_hist.cu:548-580]() |

## Histogram Building and Memory Management

### DeviceHistogramBuilder

The `DeviceHistogramBuilder` class is responsible for the actual computation of histograms on the GPU. It utilizes `EllpackPage` data to perform fast, binned gradient accumulation.

**Histogram Construction Strategy:**
1. **Shared Memory Histograms**: If the feature bins fit in the GPU's shared memory, the builder uses privatized shared memory histograms to reduce global memory atomic contention. [src/tree/gpu_hist/histogram.cu:500-528]()
2. **Global Memory Histograms**: For large bin counts, it falls back to global memory atomics using `AtomicAddGpairGlobal`. [src/tree/gpu_hist/histogram.cu:48-56]()
3. **Subtraction Trick**: For sibling nodes, XGBoost builds the histogram for the smaller node and computes the other by subtracting the smaller child's histogram from the parent's. [src/tree/gpu_hist/histogram.cu:621-669]()

### Gradient Quantization

To ensure deterministic results and enable efficient 64-bit integer atomics, gradients are quantized using `GradientQuantiser`.

- **Fixed-Point Conversion**: Floating-point gradients and hessians are scaled and converted to 64-bit integers. [src/tree/gpu_hist/quantiser.cuh:37-60]()
- **Atomic Operations**: `AtomicAddGpairShared` and `AtomicAddGpairGlobal` operate on `GradientPairInt64` to avoid the non-determinism of floating-point addition. [src/tree/gpu_hist/histogram.cu:36-56]()

Sources: [src/tree/gpu_hist/histogram.cu:1-138](), [src/tree/gpu_hist/quantiser.cuh:1-99]()

## Split Evaluation

### GPUHistEvaluator and EvaluateSplitAgent

Split evaluation is performed by the `EvaluateSplitsKernel`, which utilizes the `EvaluateSplitAgent` class to process feature histograms.

**Evaluation Logic:**
- **Numerical Features**: The agent performs an exclusive scan over bins using `BlockScanT` to evaluate all possible split points. [src/tree/gpu_hist/evaluate_splits.cu:110-146]()
- **Categorical Features (One-Hot)**: For low-cardinality features, it tests each category against the rest. [src/tree/gpu_hist/evaluate_splits.cu:150-185]()
- **Categorical Features (Partition)**: For high-cardinality features, it sorts categories by their gradient/hessian ratio and finds the optimal partition point. [src/tree/gpu_hist/evaluate_splits.cu:187-254]()

| Component | Type | Purpose |
|-----------|------|---------|
| `EvaluateSplitInputs` | Struct | Per-node inputs including node index and parent gradient sum. | [src/tree/gpu_hist/evaluate_splits.cuh:25-31]() |
| `EvaluateSplitSharedInputs` | Struct | Parameters shared across all nodes like feature types and bin segments. | [src/tree/gpu_hist/evaluate_splits.cuh:34-45]() |
| `DeviceSplitCandidate` | Struct | Stores the best loss change, split index, and direction found on device. | [src/tree/updater_gpu_common.cuh:52-119]() |

Sources: [src/tree/gpu_hist/evaluate_splits.cu:42-308](), [src/tree/gpu_hist/evaluate_splits.cuh:1-180]()

## Data Partitioning

### RowPartitioner

The `RowPartitioner` class tracks which training instances (rows) belong to which tree nodes. It is updated after each level of the tree is built.

**Partitioning Algorithm (`SortPositionBatch`):**
1. **Evaluate**: For each row, the split condition is evaluated (e.g., `value < threshold`).
2. **Flag**: A boolean flag is generated (true for left child, false for right).
3. **Segmented Scan**: An inclusive scan is performed over the flags within each node segment to determine the new offsets. [src/tree/gpu_hist/row_partitioner.cuh:98-108]()
4. **Scatter**: Row indices are scattered to their new positions in the `ridx_` buffer. [src/tree/gpu_hist/row_partitioner.cuh:112-140]()

Sources: [src/tree/gpu_hist/row_partitioner.cuh:1-341](), [src/tree/gpu_hist/row_partitioner.cu:1-48]()

## Device-Specific Optimizations

### FeatureGroups

`FeatureGroups` are used to partition features into sets that can fit into the GPU's shared memory. This is critical for the `SharedMem` histogram building strategy.

- **Grouping**: Features are grouped such that the sum of their bins does not exceed the `MaxSharedMemory` of the device. [src/tree/gpu_hist/feature_groups.cu:14-48]()
- **Dynamic Allocation**: The system queries `cudaDevAttrMaxSharedMemoryPerBlockOptin` to maximize shared memory usage. [src/common/device_helpers.cuh:156-159]()

### Sampler

The `cuda_impl::Sampler` provides GPU-accelerated row sampling. It supports:
- **Uniform Sampling**: Randomly selects rows based on `subsample` parameter.
- **Gradient-Based Sampling**: Selects rows with higher probability if they have larger gradients/hessians (similar to GOSS). [src/tree/updater_gpu_hist.cu:158-159]()

Sources: [src/tree/gpu_hist/feature_groups.cuh:1-109](), [src/common/device_helpers.cuh:107-159](), [src/tree/updater_gpu_hist.cu:144-167]()

---

# Page: Prediction Systems

# Prediction Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/xgboost/predictor.h](include/xgboost/predictor.h)
- [src/gbm/gbtree_model.h](src/gbm/gbtree_model.h)
- [src/predictor/array_tree_layout.h](src/predictor/array_tree_layout.h)
- [src/predictor/cpu_predictor.cc](src/predictor/cpu_predictor.cc)
- [src/predictor/gbtree_view.h](src/predictor/gbtree_view.h)
- [src/predictor/gpu_predictor.cu](src/predictor/gpu_predictor.cu)
- [src/predictor/interpretability/quadrature.h](src/predictor/interpretability/quadrature.h)
- [src/predictor/interpretability/shap.cc](src/predictor/interpretability/shap.cc)
- [src/predictor/interpretability/shap.cu](src/predictor/interpretability/shap.cu)
- [src/tree/tree_view.cc](src/tree/tree_view.cc)
- [src/tree/tree_view.h](src/tree/tree_view.h)
- [tests/cpp/plugin/test_sycl_prediction_cache.cc](tests/cpp/plugin/test_sycl_prediction_cache.cc)
- [tests/cpp/predictor/test_cpu_predictor.cc](tests/cpp/predictor/test_cpu_predictor.cc)
- [tests/cpp/predictor/test_gpu_predictor.cu](tests/cpp/predictor/test_gpu_predictor.cu)
- [tests/cpp/predictor/test_predictor.cc](tests/cpp/predictor/test_predictor.cc)
- [tests/cpp/predictor/test_predictor.h](tests/cpp/predictor/test_predictor.h)
- [tests/cpp/predictor/test_shap.cc](tests/cpp/predictor/test_shap.cc)
- [tests/cpp/predictor/test_shap.cu](tests/cpp/predictor/test_shap.cu)
- [tests/cpp/predictor/test_shap.h](tests/cpp/predictor/test_shap.h)
- [tests/cpp/tree/test_prediction_cache.h](tests/cpp/tree/test_prediction_cache.h)
- [tests/python-sycl/test_sycl_training_continuation.py](tests/python-sycl/test_sycl_training_continuation.py)
- [tests/python-sycl/test_sycl_updaters.py](tests/python-sycl/test_sycl_updaters.py)

</details>



This page describes XGBoost's prediction systems, which are responsible for applying trained models to new data to make predictions. The prediction components in XGBoost consist of a common interface with both CPU and GPU implementations, designed for efficiency with various data formats and distribution scenarios.

For information about model training, see [Tree Construction](#2.4). For information about data handling, see [Data Handling System](#2.3).

## Predictor Interface

The foundation of XGBoost's prediction system is the `Predictor` abstract class, which defines a common interface for all predictor implementations.

```mermaid
classDiagram
    class Predictor {
        <<abstract>>
        #Context* ctx_
        +Configure(Args const&)
        +InitOutPredictions(MetaInfo& info, HostDeviceVector~float~* out_predt, GBTreeModel& model)
        +PredictBatch(DMatrix* dmat, PredictionCacheEntry* out_preds, GBTreeModel& model, bst_tree_t tree_begin, bst_tree_t tree_end)* 
        +InplacePredict(shared_ptr~DMatrix~ p_fmat, GBTreeModel& model, float missing, PredictionCacheEntry* out_preds, bst_tree_t tree_begin, bst_tree_t tree_end)*
        +PredictLeaf(DMatrix* dmat, HostDeviceVector~float~* out_preds, GBTreeModel& model, bst_tree_t tree_end)*
        +PredictContribution(DMatrix* dmat, HostDeviceVector~float~* out_contribs, GBTreeModel& model, bst_tree_t tree_end, vector~float~* tree_weights, bool approximate)*
        +PredictInteractionContributions(DMatrix* dmat, HostDeviceVector~float~* out_contribs, GBTreeModel& model, bst_tree_t tree_end)*
        +static Create(string const& name, Context const* ctx) Predictor*
    }
    
    class CPUPredictor {
        +PredictBatch()
        +InplacePredict()
        +PredictLeaf()
        +PredictContribution()
    }
    
    class GPUPredictor {
        +PredictBatch()
        +InplacePredict()
        +PredictLeaf()
        +PredictContribution()
    }
    
    class PredictionCacheEntry {
        +HostDeviceVector~float~ predictions
        +uint32_t version
        +Update(uint32_t v)
        +Reset()
    }
    
    class PredictionContainer {
        +Cache(shared_ptr~DMatrix~ m, DeviceOrd device)
    }
    
    Predictor <|-- CPUPredictor
    Predictor <|-- GPUPredictor
    Predictor --> PredictionContainer
    PredictionContainer --> PredictionCacheEntry
```

The `Predictor` interface [include/xgboost/predictor.h:72-178]() defines several key prediction methods:

- **PredictBatch**: Makes predictions for a batch of data in a `DMatrix`.
- **InplacePredict**: Makes predictions directly on data (e.g., NumPy or CuPy arrays) without converting to a full `DMatrix` [include/xgboost/predictor.h:126-129]().
- **PredictLeaf**: Returns the leaf indices for each sample instead of predictions [include/xgboost/predictor.h:141-142]().
- **PredictContribution**: Calculates SHAP values for feature attribution [include/xgboost/predictor.h:159-163]().
- **PredictInteractionContributions**: Calculates SHAP interaction values [include/xgboost/predictor.h:165-169]().

Sources: [include/xgboost/predictor.h](), [src/predictor/cpu_predictor.cc](), [src/predictor/gpu_predictor.cu]()

## Prediction Process

The prediction process in XGBoost follows a consistent pattern regardless of the predictor implementation:

```mermaid
sequenceDiagram
    participant Client
    participant Learner
    participant Predictor
    participant GBTreeModel
    participant DMatrix
    participant PredictionCache

    Client->>Learner: Predict(data)
    Learner->>Predictor: Check cache
    
    alt Cache hit with valid version
        PredictionCache-->>Predictor: Return cached predictions
    else Cache miss or invalid version
        Predictor->>GBTreeModel: Get model trees
        GBTreeModel-->>Predictor: Tree structures
        Predictor->>DMatrix: Get data batches
        
        loop For each batch
            DMatrix-->>Predictor: Batch data
            Predictor->>Predictor: Process prediction
        end
        
        Predictor->>PredictionCache: Update cache
    end
    
    Predictor-->>Learner: Return predictions
    Learner-->>Client: Predictions
```

### Prediction Caching

XGBoost implements a prediction caching system via the `PredictionCacheEntry` and `PredictionContainer` classes. This improves performance when the same data is used for multiple prediction rounds (e.g., during training validation).

- `PredictionCacheEntry` [include/xgboost/predictor.h:30-44](): Stores prediction results in a `HostDeviceVector<float>` and a version counter corresponding to the number of trees.
- `PredictionContainer` [include/xgboost/predictor.h:49-62](): Manages a cache of up to 64 `DMatrix` prediction entries [include/xgboost/predictor.h:51]().

Sources: [include/xgboost/predictor.h](), [tests/cpp/predictor/test_predictor.cc:158-174]()

## CPU Predictor

The CPU predictor implements all prediction functionality optimized for CPU execution. It leverages multi-threading via OpenMP and handles various data formats including sparse pages and quantized histogram indices.

### Tree Traversal and Layout

For standard prediction, the CPU predictor uses `GetLeafIndex` [src/predictor/cpu_predictor.cc:62-72]() to traverse trees. It supports an optimized `ArrayTreeLayout` [src/predictor/array_tree_layout.h]() which flattens the tree into an array structure to improve cache locality during traversal [src/predictor/cpu_predictor.cc:93-95]().

```mermaid
graph TD
    subgraph "CPU Predictor Internals"
        CPUPredictor["CPUPredictor"] --> PredBatch["PredictBatch"]
        CPUPredictor --> PredLeaf["PredictLeaf"]
        CPUPredictor --> PredContrib["PredictContribution"]
        
        PredBatch --> ScalarPred["scalar::PredValueByOneTree"]
        PredBatch --> MultiPred["multi::PredValueByOneTree"]
        
        ScalarPred --> ArrayLayout["ProcessArrayTree"]
        ScalarPred --> GetLeaf["GetLeafIndex"]
        
        subgraph "Data Accessors"
            SparsePageView["SparsePageView"]
            GHistView["GHistIndexMatrixView"]
        end
    end
```

Key features of the CPU predictor:
1. **Scalar and Multi-Target Support**: Separate namespaces `scalar` and `multi` handle single-output and multi-target trees [src/predictor/cpu_predictor.cc:75-156]().
2. **Layer Slicing**: Supports predicting using a subset of trees via `tree_begin` and `tree_end` parameters [src/predictor/cpu_predictor.cc:1109-1111]().
3. **Categorical Splits**: Uses `RegTree::CategoricalSplitMatrix` to handle non-numerical splits [src/predictor/cpu_predictor.cc:79]().

Sources: [src/predictor/cpu_predictor.cc](), [src/predictor/array_tree_layout.h]()

## GPU Predictor

The GPU predictor implements prediction functionality optimized for GPU execution using CUDA. It features specialized data loaders and algorithms for massive parallelism.

### CUDA Kernels and Loaders

The GPU predictor utilizes several specialized loaders to fetch data into shared memory or registers:
- `SparsePageLoader`: Loads data from `SparsePageView` [src/predictor/gpu_predictor.cu:48-89]().
- `DeviceAdapterLoader`: Used for in-place prediction from raw device pointers [src/predictor/gpu_predictor.cu:95-148]().
- `EllpackLoader`: Optimized for the ELLPACK format used in histogram-based training.

```mermaid
graph TD
    subgraph "GPU Predictor CUDA Entities"
        GPUPredictor["GPUPredictor"] --> PredictLeafKernel["PredictLeafKernel"]
        GPUPredictor --> PredictKernel["PredictKernel"]
        
        PredictKernel --> GetLeafWeight["GetLeafWeight"]
        GetLeafWeight --> GetLeafIndex["GetLeafIndex"]
        GetLeafIndex --> GetNextNode["GetNextNode"]
        
        subgraph "Memory Loaders"
            Smem["__shared__ memory"]
            SparsePageLoader["SparsePageLoader"]
            DeviceAdapterLoader["DeviceAdapterLoader"]
        end
        
        PredictKernel -.-> Smem
    end
```

Key features of the GPU predictor:
1. **Shared Memory Optimization**: Loaders can optionally use `__shared__` memory to cache feature values for a block of rows [src/predictor/gpu_predictor.cu:66-80]().
2. **Dynamic Tree Representation**: Uses `TreeViewVar` (a variant of `ScalarTreeView` and `MultiTargetTreeView`) to handle different tree types on device [src/predictor/gpu_predictor.cu:177]().
3. **Categorical Support**: The `GetNextNode` function on GPU handles categorical bitsets [src/predictor/gpu_predictor.cu:157-158]().

Sources: [src/predictor/gpu_predictor.cu](), [tests/cpp/predictor/test_gpu_predictor.cu]()

## SHAP and Interpretability

XGBoost provides highly optimized implementations of TreeSHAP for both CPU and GPU.

### GPU Quadrature SHAP
The GPU implementation uses a quadrature-based approach to approximate SHAP values efficiently [src/predictor/interpretability/shap.cu:55-61](). It compresses the model into a `CompressedModel` structure [src/predictor/interpretability/shap.cu:112-117]() to minimize device memory footprint and uses depth-based buckets for kernel optimization [src/predictor/interpretability/shap.cu:129-138]().

### CPU SHAP
The CPU implementation supports:
- **Approximate Contributions**: A fast one-pass algorithm [src/predictor/interpretability/shap.cc:75-98]().
- **Quadrature SHAP**: A precise implementation using fixed-point rules [src/predictor/interpretability/shap.cc:102-121]().
- **Interaction Contributions**: Calculates interaction effects between features [src/predictor/interpretability/shap.cc:132-156]().

Sources: [src/predictor/interpretability/shap.cc](), [src/predictor/interpretability/shap.cu](), [src/predictor/interpretability/quadrature.h]()

## Summary of Prediction Modes

| Mode | Function | Output |
| :--- | :--- | :--- |
| **Margin** | `PredictBatch` | Raw margin scores (before objective transformation) |
| **Leaf** | `PredictLeaf` | Indices of leaves reached by each sample |
| **Contributions** | `PredictContribution` | SHAP values (feature attributions) |
| **Interactions** | `PredictInteractionContributions` | SHAP interaction matrices |

Sources: [include/xgboost/predictor.h:108-170](), [tests/cpp/predictor/test_predictor.cc:43-60]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/guide-python/custom_rmsle.py](demo/guide-python/custom_rmsle.py)
- [demo/guide-python/custom_softmax.py](demo/guide-python/custom_softmax.py)
- [doc/faq.rst](doc/faq.rst)
- [doc/treemethod.rst](doc/treemethod.rst)
- [doc/tutorials/custom_metric_obj.rst](doc/tutorials/custom_metric_obj.rst)
- [doc/tutorials/feature_interaction_constraint.rst](doc/tutorials/feature_interaction_constraint.rst)
- [doc/tutorials/monotonic.rst](doc/tutorials/monotonic.rst)
- [doc/tutorials/param_tuning.rst](doc/tutorials/param_tuning.rst)
- [include/xgboost/collective/poll_utils.h](include/xgboost/collective/poll_utils.h)
- [include/xgboost/collective/socket.h](include/xgboost/collective/socket.h)
- [include/xgboost/objective.h](include/xgboost/objective.h)
- [plugin/example/custom_obj.cc](plugin/example/custom_obj.cc)
- [plugin/federated/federated_tracker.cc](plugin/federated/federated_tracker.cc)
- [plugin/federated/federated_tracker.h](plugin/federated/federated_tracker.h)
- [plugin/sycl/common/hist_util.cc](plugin/sycl/common/hist_util.cc)
- [plugin/sycl/common/hist_util.h](plugin/sycl/common/hist_util.h)
- [plugin/sycl/common/linalg_op.h](plugin/sycl/common/linalg_op.h)
- [plugin/sycl/common/partition_builder.h](plugin/sycl/common/partition_builder.h)
- [plugin/sycl/data.h](plugin/sycl/data.h)
- [plugin/sycl/data/gradient_index.cc](plugin/sycl/data/gradient_index.cc)
- [plugin/sycl/data/gradient_index.h](plugin/sycl/data/gradient_index.h)
- [plugin/sycl/predictor/predictor.cc](plugin/sycl/predictor/predictor.cc)
- [plugin/sycl/tree/hist_dispatcher.h](plugin/sycl/tree/hist_dispatcher.h)
- [plugin/sycl/tree/hist_updater.cc](plugin/sycl/tree/hist_updater.cc)
- [plugin/sycl/tree/hist_updater.h](plugin/sycl/tree/hist_updater.h)
- [plugin/sycl/tree/updater_quantile_hist.cc](plugin/sycl/tree/updater_quantile_hist.cc)
- [plugin/sycl/tree/updater_quantile_hist.h](plugin/sycl/tree/updater_quantile_hist.h)
- [python-package/xgboost/federated.py](python-package/xgboost/federated.py)
- [src/c_api/coll_c_api.cc](src/c_api/coll_c_api.cc)
- [src/collective/socket.cc](src/collective/socket.cc)
- [src/collective/tracker.h](src/collective/tracker.h)
- [src/common/math.h](src/common/math.h)
- [src/metric/elementwise_metric.cu](src/metric/elementwise_metric.cu)
- [src/objective/aft_obj.cu](src/objective/aft_obj.cu)
- [src/objective/hinge.cu](src/objective/hinge.cu)
- [src/objective/multiclass_obj.cu](src/objective/multiclass_obj.cu)
- [src/objective/objective.cc](src/objective/objective.cc)
- [src/objective/regression_loss.h](src/objective/regression_loss.h)
- [src/objective/regression_obj.cu](src/objective/regression_obj.cu)
- [tests/cpp/collective/test_coll_c_api.cc](tests/cpp/collective/test_coll_c_api.cc)
- [tests/cpp/collective/test_comm.cc](tests/cpp/collective/test_comm.cc)
- [tests/cpp/collective/test_socket.cc](tests/cpp/collective/test_socket.cc)
- [tests/cpp/collective/test_tracker.cc](tests/cpp/collective/test_tracker.cc)
- [tests/cpp/objective/test_hinge.cc](tests/cpp/objective/test_hinge.cc)
- [tests/cpp/objective/test_multiclass_obj.cc](tests/cpp/objective/test_multiclass_obj.cc)
- [tests/cpp/objective/test_regression_obj.cc](tests/cpp/objective/test_regression_obj.cc)
- [tests/cpp/plugin/federated/test_federated_tracker.cc](tests/cpp/plugin/federated/test_federated_tracker.cc)
- [tests/cpp/plugin/test_sycl_ghist_builder.cc](tests/cpp/plugin/test_sycl_ghist_builder.cc)
- [tests/cpp/plugin/test_sycl_gradient_index.cc](tests/cpp/plugin/test_sycl_gradient_index.cc)
- [tests/cpp/plugin/test_sycl_hist_updater.cc](tests/cpp/plugin/test_sycl_hist_updater.cc)
- [tests/cpp/plugin/test_sycl_partition_builder.cc](tests/cpp/plugin/test_sycl_partition_builder.cc)
- [tests/cpp/plugin/test_sycl_quantile_hist_builder.cc](tests/cpp/plugin/test_sycl_quantile_hist_builder.cc)
- [tests/python/test_collective.py](tests/python/test_collective.py)
- [tests/python/test_survival.py](tests/python/test_survival.py)

</details>



## Purpose and Scope

The XGBoost plugin system provides a decoupled architecture for extending the core library with custom components without modifying the primary codebase. It leverages registration macros (`XGBOOST_REGISTER_*`) and static initialization to populate global registries at runtime. This allows developers to integrate custom objective functions, metrics, tree updaters, and gradient boosters into the XGBoost execution pipeline.

This page covers the registration mechanism, the implementation of custom objectives and metrics, and specialized built-in plugins like the SYCL plugin for Intel hardware and the federated learning plugin.

---

## Plugin Architecture Overview

The plugin system relies on a registry-based factory pattern. Components are defined in standalone source files and registered using macros that create static initializers. When the library is loaded, these initializers run, adding factory functions to global maps indexed by string identifiers.

### Registration and Discovery Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["User specifies objective='reg:squarederror'"]
    end

    subgraph "Code Entity Space"
        Registry["dmlc::Registry&lt;ObjFunctionReg&gt;"]
        Macro["XGBOOST_REGISTER_OBJECTIVE"]
        Factory["std::function&lt;ObjFunction*()&gt;"]
        Create["ObjFunction::Create()"]
        Impl["class RegLossObj"]
    end

    UserReq --> Create
    Create --> Registry
    Registry --> Factory
    Factory --> Impl
    Macro -.-> Registry
```

**Implementation Details:**
- **Registry Definition:** Components are managed by `dmlc::Registry`, a template class that stores registration entries. For example, objective functions use `ObjFunctionReg` [include/xgboost/objective.h:145-148]().
- **Lookup:** The `Learner` or C API calls static `Create` methods (e.g., `ObjFunction::Create`) which query the registry by name [include/xgboost/objective.h:139-139]().
- **Dispatch:** Once a component is instantiated, the `Learner` interacts with it through virtual interfaces like `ObjFunction` or `Metric` [include/xgboost/objective.h:28-32]().

**Sources:** [include/xgboost/objective.h:139-166](), [src/objective/objective.cc:1-50]()

---

## Custom Objectives and Metrics

### Implementing a Custom Objective
To create a custom objective, a plugin must implement the `ObjFunction` interface. The primary responsibility is providing the gradient and hessian (first and second order derivatives) of the loss function.

| Key Function | Description | Code Pointer |
| :--- | :--- | :--- |
| `GetGradient` | Calculates $g$ and $h$ for each prediction. | [include/xgboost/objective.h:51-52]() |
| `PredTransform` | Applies the inverse link function (e.g., Sigmoid). | [include/xgboost/objective.h:67-67]() |
| `ProbToMargin` | Converts base score (probability) to margin. | [include/xgboost/objective.h:86-86]() |
| `Task` | Returns if the task is regression, binary, or multi-class. | [include/xgboost/objective.h:100-100]() |

**Data Flow in GetGradient:**
1. The `Learner` passes a `HostDeviceVector<float>` of raw predictions (`preds`) and a `MetaInfo` object containing labels [include/xgboost/objective.h:51-52]().
2. The objective computes the gradient pairs and stores them in a `linalg::Matrix<GradientPair>` [src/objective/regression_obj.cu:144-145]().
3. XGBoost uses `common::Transform` to parallelize this computation across CPU threads or GPU blocks [src/objective/regression_obj.cu:169-175]().

**Sources:** [include/xgboost/objective.h:28-110](), [src/objective/regression_obj.cu:126-184](), [doc/tutorials/custom_metric_obj.rst:58-91]()

### Implementing a Custom Metric
Metrics implement the `Metric` interface to provide performance monitoring during training.

```mermaid
graph LR
    subgraph "Metric Execution"
        Eval["Metric::Eval()"]
        Reduce["metric::Reduce()"]
        Packed["PackedReduceResult"]
        AllReduce["collective::Allreduce()"]
    end

    Eval --> Reduce
    Reduce --> Packed
    Packed --> AllReduce
```

**Key Implementation Details:**
- **Reduction:** Metrics typically use a `Reduce` helper to aggregate errors across samples. This handles both CPU (OpenMP) and GPU (Thrust) execution [src/metric/elementwise_metric.cu:47-104]().
- **Distributed Training:** For distributed settings, metrics must perform an `Allreduce` on the local results to get a global error estimate [src/metric/elementwise_metric.cu:23-23]().

**Sources:** [src/metric/elementwise_metric.cu:41-104](), [doc/tutorials/custom_metric_obj.rst:113-144]()

---

## Specialized Plugins

### SYCL Plugin (Intel Hardware)
The SYCL plugin allows XGBoost to run on Intel CPUs and GPUs using the oneAPI Toolkits. It provides specialized implementations of the histogram-based tree builder and predictors.

**Key Components:**
- **`HistUpdater`:** A SYCL-specific tree updater that manages histogram construction using USM (Unified Shared Memory) [plugin/sycl/tree/hist_updater.h:48-56]().
- **`BuildHist`:** Leverages SYCL kernels to build local histograms from gradient pairs and the gradient index matrix [plugin/sycl/tree/hist_updater.h:124-132]().
- **`Predictor`:** A SYCL-optimized predictor that performs tree traversal on Intel devices [plugin/sycl/predictor/predictor.cc:168-172]().

**Sources:** [plugin/sycl/tree/hist_updater.h:1-166](), [plugin/sycl/predictor/predictor.cc:1-205]()

### Federated Learning Plugin
The federated learning plugin enables training on decentralized data without moving raw data to a central server.

**Architecture:**
- **`FederatedTracker`:** Manages the coordination between multiple workers in a federated environment [plugin/federated/federated_tracker.cc:1-10]().
- **Communication:** Uses gRPC or specialized socket layers to perform secure aggregations of gradients and histograms [python-package/xgboost/federated.py:1-20]().
- **Data Privacy:** Integrates with the core collective communication layer to ensure only aggregated statistics are shared [src/c_api/coll_c_api.cc:1-50]().

**Sources:** [python-package/xgboost/federated.py:1-30](), [plugin/federated/federated_tracker.cc:1-20]()

---

## Integration via CMake

Plugins are integrated into the XGBoost build system through conditional compilation flags in CMake.

| Flag | Plugin | Effect |
| :--- | :--- | :--- |
| `USE_SYCL` | SYCL Plugin | Compiles Intel-specific tree methods and predictors. |
| `USE_FEDERATED` | Federated Plugin | Enables federated training capabilities and gRPC dependencies. |
| `USE_CUDA` | GPU Support | While core, it uses the same registration macros for GPU-specific objectives. |

**CMake Registration Pattern:**
Plugins typically add their source files to the `objxgboost` target if their respective flag is enabled. This ensures that the static initializers defined by `XGBOOST_REGISTER_*` macros are included in the final binary.

**Sources:** [src/objective/regression_obj.cu:122-124](), [src/objective/multiclass_obj.cu:34-36](), [plugin/sycl/tree/hist_updater.cc:1-4]()

---

# Page: Python Package

# Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [demo/README.md](demo/README.md)
- [doc/.gitignore](doc/.gitignore)
- [doc/Makefile](doc/Makefile)
- [doc/python/callbacks.rst](doc/python/callbacks.rst)
- [doc/python/data_input.rst](doc/python/data_input.rst)
- [doc/python/index.rst](doc/python/index.rst)
- [doc/python/python_api.rst](doc/python/python_api.rst)
- [doc/python/python_intro.rst](doc/python/python_intro.rst)
- [doc/python/sklearn_estimator.rst](doc/python/sklearn_estimator.rst)
- [doc/sphinx_util.py](doc/sphinx_util.py)
- [doc/tutorials/input_format.rst](doc/tutorials/input_format.rst)
- [doc/tutorials/model.rst](doc/tutorials/model.rst)
- [python-package/xgboost/__init__.py](python-package/xgboost/__init__.py)
- [python-package/xgboost/callback.py](python-package/xgboost/callback.py)
- [python-package/xgboost/compat.py](python-package/xgboost/compat.py)
- [python-package/xgboost/core.py](python-package/xgboost/core.py)
- [python-package/xgboost/plotting.py](python-package/xgboost/plotting.py)
- [python-package/xgboost/sklearn.py](python-package/xgboost/sklearn.py)
- [python-package/xgboost/training.py](python-package/xgboost/training.py)
- [tests/python/test_basic.py](tests/python/test_basic.py)
- [tests/python/test_basic_models.py](tests/python/test_basic_models.py)
- [tests/python/test_callback.py](tests/python/test_callback.py)
- [tests/python/test_early_stopping.py](tests/python/test_early_stopping.py)
- [tests/python/test_eval_metrics.py](tests/python/test_eval_metrics.py)
- [tests/python/test_plotting.py](tests/python/test_plotting.py)
- [tests/python/test_training_continuation.py](tests/python/test_training_continuation.py)
- [tests/python/test_with_sklearn.py](tests/python/test_with_sklearn.py)

</details>



The Python package provides the primary interface for using XGBoost from Python. It wraps the C API layer with Pythonic interfaces, handles data conversion from various Python data structures, and provides both functional and scikit-learn compatible APIs for training and prediction.

For information about the underlying C++ implementation, see [Core C++ Implementation](#2). For details on the C API that this package wraps, see [C API Layer](#2.1). For distributed training capabilities, the Dask-specific functionality is covered in [Distributed Training with Dask](#3.3).

## Architecture Overview

The Python package is organized into several key modules that provide different levels of abstraction:

```mermaid
graph TB
    subgraph "Python Package Structure"
        Init["__init__.py<br/>Public API exports"]
        Core["core.py<br/>DMatrix, Booster, DataIter"]
        Training["training.py<br/>train(), cv()"]
        Sklearn["sklearn.py<br/>XGBClassifier, XGBRegressor"]
        Data["data.py<br/>Data dispatching and conversion"]
        Callback["callback.py<br/>TrainingCallback implementations"]
        Plotting["plotting.py<br/>plot_tree, plot_importance"]
    end
    
    subgraph "C API Bridge"
        CAPI["ctypes binding to<br/>libxgboost.so"]
    end
    
    subgraph "User Entry Points"
        FunctionalAPI["Functional API:<br/>xgb.train(), xgb.DMatrix()"]
        SklearnAPI["Sklearn API:<br/>XGBClassifier.fit()"]
    end
    
    FunctionalAPI --> Training
    FunctionalAPI --> Core
    SklearnAPI --> Sklearn
    
    Training --> Core
    Sklearn --> Core
    Sklearn --> Training
    
    Core --> Data
    Core --> CAPI
    Training --> Callback
    
    style Core fill:#e8e8e8
    style Training fill:#e8e8e8
    style Sklearn fill:#e8e8e8
```

**Sources:** [python-package/xgboost/core.py:1-46](), [python-package/xgboost/sklearn.py:1-74](), [python-package/xgboost/training.py:1-39]()

The package uses `ctypes` to load and call the native XGBoost library, with the global `_LIB` object serving as the bridge to C API functions [python-package/xgboost/core.py:39-49]().

## Core Data Structures

### DMatrix and Variants

The `DMatrix` class is the fundamental data structure used by XGBoost. It wraps the C API's `DMatrixHandle` and provides methods for setting metadata and accessing information.

```mermaid
graph TB
    subgraph "DMatrix Class Hierarchy"
        DMatrix["DMatrix<br/>core.py:828-1329<br/>XGDMatrixCreate*"]
        QuantileDMatrix["QuantileDMatrix<br/>core.py:1332-1476"]
    end
    
    subgraph "Data Sources"
        NumpyArray["np.ndarray"]
        PandasDF["pd.DataFrame"]
        ScipySparse["scipy.sparse matrices"]
        CupyArray["cupy.ndarray"]
    end
    
    NumpyArray --> DMatrix
    PandasDF --> DMatrix
    ScipySparse --> DMatrix
    CupyArray --> DMatrix
    
    DMatrix --> QuantileDMatrix
    
    style DMatrix fill:#e8e8e8
```

**DMatrix Construction**

The `DMatrix` constructor [python-package/xgboost/core.py:838-1005]() accepts various data types. For large-scale data, `QuantileDMatrix` [python-package/xgboost/core.py:1332-1476]() is preferred as it is optimized for the histogram-based tree method by performing quantile sketching during construction.

**Sources:** [python-package/xgboost/core.py:828-1476]()

### Booster

The `Booster` class [python-package/xgboost/core.py:1665-2763]() wraps a trained XGBoost model and provides methods for prediction, model inspection, and serialization.

**Key Booster Methods:**

| Method | C API Reference | Purpose |
|--------|---------------|---------|
| `update(dtrain, iteration, fobj)` | `XGBoosterUpdateOneIter` | Perform one boosting iteration [python-package/xgboost/core.py:2140-2178]() |
| `predict(data, ...)` | `XGBoosterPredictFromDMatrix` | Generate predictions [python-package/xgboost/core.py:2334-2475]() |
| `save_model(fname)` | `XGBoosterSaveModel` | Serialize model to file [python-package/xgboost/core.py:2020-2059]() |
| `get_score(importance_type)` | `XGBoosterFeatureScore` | Get feature importance scores [python-package/xgboost/core.py:2637-2688]() |

**Sources:** [python-package/xgboost/core.py:1665-2763]()

## Training and Callbacks

The functional training API is centered around the `train()` function [python-package/xgboost/training.py:53-209]().

### train() Function Workflow

1.  **Booster Initialization**: Creates a `Booster` instance using the training data and parameters [python-package/xgboost/training.py:183]().
2.  **Callback Setup**: Wraps provided callbacks into a `CallbackContainer` [python-package/xgboost/training.py:191-193]().
3.  **Training Loop**: Iterates for `num_boost_round`, calling `bst.update()` each iteration [python-package/xgboost/training.py:197-203]().
4.  **Early Stopping**: If enabled, the `EarlyStopping` callback monitors validation metrics and can terminate training early [python-package/xgboost/callback.py:189-190]().

**Sources:** [python-package/xgboost/training.py:53-209](), [python-package/xgboost/callback.py:149-208]()

## Scikit-Learn Integration

The `sklearn.py` module provides wrappers that allow XGBoost to be used as a standard scikit-learn estimator.

```mermaid
graph TB
    subgraph "Estimator Hierarchy"
        XGBModel["XGBModel<br/>Base Class"]
        XGBClassifier["XGBClassifier<br/>Classification"]
        XGBRegressor["XGBRegressor<br/>Regression"]
        XGBRanker["XGBRanker<br/>Ranking"]
    end
    
    XGBModel --> XGBClassifier
    XGBModel --> XGBRegressor
    XGBModel --> XGBRanker
    
    style XGBModel fill:#e8e8e8
```

The `XGBModel` base class [python-package/xgboost/sklearn.py:802-1381]() manages the internal `Booster` and provides the `fit()` and `predict()` methods. It automatically handles the conversion of input data to `DMatrix` or `QuantileDMatrix` based on the `tree_method` [python-package/xgboost/sklearn.py:97-99]().

For details, see [Scikit-Learn Integration](#3.2).

**Sources:** [python-package/xgboost/sklearn.py:802-1758]()

## Visualization and Analysis

XGBoost provides utilities in `plotting.py` for model interpretation:

*   **`plot_importance`**: Visualizes feature importance scores (weight, gain, or cover) [python-package/xgboost/plotting.py:21-150]().
*   **`plot_tree`**: Visualizes individual decision trees using Graphviz [python-package/xgboost/plotting.py:270-305]().
*   **`to_graphviz`**: Converts a tree to a Graphviz object for flexible rendering [python-package/xgboost/plotting.py:154-267]().

For details, see [Visualization and Analysis](#3.4).

**Sources:** [python-package/xgboost/plotting.py:1-305]()

## Distributed Computing

XGBoost supports distributed training via multiple frameworks. The Python package includes specialized logic for:

*   **Dask**: Using `DaskDMatrix` and `dask.train()` for distributed execution on Dask clusters.
*   **Collective Communication**: Using the `collective` module for synchronization across workers [python-package/xgboost/callback.py:26-27]().
*   **Distributed Validation**: Parameters are validated to ensure compatibility with distributed environments (e.g., preventing specific device ordinals) [python-package/xgboost/core.py:134-154]().

For details, see [Distributed Training with Dask](#3.3).

**Sources:** [python-package/xgboost/core.py:134-154](), [python-package/xgboost/callback.py:130-147]()

---

# Page: Core Python Interface

# Core Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/guide-python/cat_in_the_dat.py](demo/guide-python/cat_in_the_dat.py)
- [demo/guide-python/cat_pipeline.py](demo/guide-python/cat_pipeline.py)
- [demo/guide-python/categorical.py](demo/guide-python/categorical.py)
- [demo/guide-python/distributed_extmem_basic.py](demo/guide-python/distributed_extmem_basic.py)
- [demo/guide-python/external_memory.py](demo/guide-python/external_memory.py)
- [demo/guide-python/multioutput_reduced_gradient.py](demo/guide-python/multioutput_reduced_gradient.py)
- [demo/guide-python/multioutput_regression.py](demo/guide-python/multioutput_regression.py)
- [demo/guide-python/quantile_data_iterator.py](demo/guide-python/quantile_data_iterator.py)
- [demo/guide-python/spark_estimator_examples.py](demo/guide-python/spark_estimator_examples.py)
- [doc/R-package/adding_parameters.rst](doc/R-package/adding_parameters.rst)
- [doc/R-package/index.rst](doc/R-package/index.rst)
- [doc/contrib/python_packaging.rst](doc/contrib/python_packaging.rst)
- [doc/get_started.rst](doc/get_started.rst)
- [doc/jvm/java_intro.rst](doc/jvm/java_intro.rst)
- [doc/tutorials/categorical.rst](doc/tutorials/categorical.rst)
- [doc/tutorials/dart.rst](doc/tutorials/dart.rst)
- [doc/tutorials/external_memory.rst](doc/tutorials/external_memory.rst)
- [doc/tutorials/multioutput.rst](doc/tutorials/multioutput.rst)
- [python-package/xgboost/_data_utils.py](python-package/xgboost/_data_utils.py)
- [python-package/xgboost/_typing.py](python-package/xgboost/_typing.py)
- [python-package/xgboost/callback.py](python-package/xgboost/callback.py)
- [python-package/xgboost/compat.py](python-package/xgboost/compat.py)
- [python-package/xgboost/core.py](python-package/xgboost/core.py)
- [python-package/xgboost/data.py](python-package/xgboost/data.py)
- [python-package/xgboost/objective.py](python-package/xgboost/objective.py)
- [python-package/xgboost/plotting.py](python-package/xgboost/plotting.py)
- [python-package/xgboost/sklearn.py](python-package/xgboost/sklearn.py)
- [python-package/xgboost/testing/__init__.py](python-package/xgboost/testing/__init__.py)
- [python-package/xgboost/testing/data.py](python-package/xgboost/testing/data.py)
- [python-package/xgboost/training.py](python-package/xgboost/training.py)
- [src/common/categorical.h](src/common/categorical.h)
- [tests/python-gpu/test_device_quantile_dmatrix.py](tests/python-gpu/test_device_quantile_dmatrix.py)
- [tests/python-gpu/test_from_cudf.py](tests/python-gpu/test_from_cudf.py)
- [tests/python-gpu/test_from_cupy.py](tests/python-gpu/test_from_cupy.py)
- [tests/python/test_basic.py](tests/python/test_basic.py)
- [tests/python/test_basic_models.py](tests/python/test_basic_models.py)
- [tests/python/test_callback.py](tests/python/test_callback.py)
- [tests/python/test_dmatrix.py](tests/python/test_dmatrix.py)
- [tests/python/test_early_stopping.py](tests/python/test_early_stopping.py)
- [tests/python/test_eval_metrics.py](tests/python/test_eval_metrics.py)
- [tests/python/test_plotting.py](tests/python/test_plotting.py)
- [tests/python/test_quantile_dmatrix.py](tests/python/test_quantile_dmatrix.py)
- [tests/python/test_training_continuation.py](tests/python/test_training_continuation.py)
- [tests/python/test_with_pandas.py](tests/python/test_with_pandas.py)
- [tests/python/test_with_polars.py](tests/python/test_with_polars.py)
- [tests/python/test_with_sklearn.py](tests/python/test_with_sklearn.py)

</details>



The Core Python Interface provides XGBoost's native Python API. It exposes the C API layer through ctypes bindings in `xgboost.core` and provides functional training APIs in `xgboost.training`.

## Overview

The core interface consists of:

1. `DMatrix` - Data structure wrapping C API handles [python-package/xgboost/core.py:828-1028]().
2. `Booster` - Model object wrapping gradient booster [python-package/xgboost/core.py:1425-1540]().
3. `train()` - Function-based training API [python-package/xgboost/training.py:53-209]().
4. `cv()` - Cross-validation function [python-package/xgboost/training.py:434-603]().
5. `DataIter` - Iterator interface for external memory/distributed data [python-package/xgboost/core.py:449-688]().
6. `TrainingCallback` - Callback system for training control [python-package/xgboost/callback.py:51-98]().

**Architecture: Core Python Components**

```mermaid
graph TD
    subgraph "xgboost.core"
        DMatrix["DMatrix<br>handle: c_void_p"]
        QuantileDMatrix["QuantileDMatrix"]
        DataIter["DataIter<br>reset()/next()"]
        Booster["Booster<br>handle: c_void_p"]
        _LIB["_LIB<br>ctypes.CDLL"]
    end

    subgraph "xgboost.training"
        train["train()<br>→ Booster"]
        cv["cv()<br>→ dict/DataFrame"]
        CVPack["CVPack<br>dtrain/dtest"]
    end

    subgraph "xgboost.callback"
        TrainingCallback["TrainingCallback"]
        CallbackContainer["CallbackContainer<br>history: EvalsLog"]
        EarlyStopping["EarlyStopping"]
        EvaluationMonitor["EvaluationMonitor"]
    end

    DataIter --> DMatrix
    DMatrix --> train
    DMatrix --> cv
    train --> Booster
    cv --> CVPack
    TrainingCallback --> CallbackContainer
    CallbackContainer --> train
    CallbackContainer --> cv
    
    DMatrix --> _LIB
    Booster --> _LIB
```

Sources:
- [python-package/xgboost/core.py:449-688]()
- [python-package/xgboost/core.py:828-1028]()
- [python-package/xgboost/training.py:53-209]()
- [python-package/xgboost/callback.py:51-98]()
- [python-package/xgboost/callback.py:149-270]()

## DMatrix: Data Container

`DMatrix` wraps a C API handle (`c_void_p`) to XGBoost's internal data structure. Construction dispatches to type-specific backend functions in `xgboost.data`.

**DMatrix Construction and Data Dispatch**

```mermaid
graph LR
    subgraph "Input Types"
        numpy["np.ndarray"]
        scipy_csr["scipy.sparse.csr_matrix"]
        pandas["pd.DataFrame"]
        cudf["cudf.DataFrame"]
        arrow["pa.Table"]
    end

    subgraph "xgboost.data Dispatch"
        dispatch_data_backend["dispatch_data_backend()"]
        _from_numpy_array["_from_numpy_array()"]
        _from_scipy_csr["_from_scipy_csr()"]
        _from_pandas["_from_pandas()"]
        _from_cudf["_from_cudf()"]
    end

    subgraph "C API Calls"
        XGDMatrixCreateFromDense["XGDMatrixCreateFromDense"]
        XGDMatrixCreateFromCSR["XGDMatrixCreateFromCSR"]
        XGDMatrixCreateFromColumnar["XGDMatrixCreateFromColumnar"]
    end

    subgraph "xgboost.core"
        DMatrix_init["DMatrix.__init__()"]
        handle["self.handle: c_void_p"]
    end

    numpy --> dispatch_data_backend
    scipy_csr --> dispatch_data_backend
    pandas --> dispatch_data_backend
    
    dispatch_data_backend --> _from_numpy_array
    dispatch_data_backend --> _from_scipy_csr
    dispatch_data_backend --> _from_pandas
    
    _from_numpy_array --> XGDMatrixCreateFromDense
    _from_scipy_csr --> XGDMatrixCreateFromCSR
    _from_pandas --> XGDMatrixCreateFromColumnar
    
    XGDMatrixCreateFromDense --> handle
    XGDMatrixCreateFromCSR --> handle
    XGDMatrixCreateFromColumnar --> handle
    
    handle --> DMatrix_init
```

### Key Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `num_row()` | `int` | Calls `XGDMatrixNumRow` [python-package/xgboost/core.py:1141-1146]() |
| `num_col()` | `int` | Calls `XGDMatrixNumCol` [python-package/xgboost/core.py:1148-1153]() |
| `get_label()` | `np.ndarray` | Calls `XGDMatrixGetFloatInfo("label")` [python-package/xgboost/core.py:1196-1199]() |
| `set_label(label)` | `None` | Calls `XGDMatrixSetFloatInfo("label", ...)` [python-package/xgboost/core.py:1189-1194]() |
| `get_weight()` | `np.ndarray` | Calls `XGDMatrixGetFloatInfo("weight")` [python-package/xgboost/core.py:1218-1221]() |
| `set_weight(weight)` | `None` | Calls `XGDMatrixSetFloatInfo("weight", ...)` [python-package/xgboost/core.py:1211-1216]() |
| `slice(rindex)` | `DMatrix` | Calls `XGDMatrixSliceDMatrix` [python-package/xgboost/core.py:1333-1358]() |

### Variants

**`QuantileDMatrix`** - Quantizes data for reduced memory usage, specifically for the `hist` tree method [python-package/xgboost/core.py:1076-1132]().

**`ExtMemQuantileDMatrix`** - External memory version using `DataIter`. Data pages are cached on disk or host memory when GPU is used [python-package/xgboost/core.py:1006-1027]().

Sources:
- [python-package/xgboost/core.py:828-1028]()
- [python-package/xgboost/data.py:155-182]()
- [python-package/xgboost/core.py:1076-1132]()

## Booster: Model Container

`Booster` wraps a C API handle to the gradient boosting model. It provides training, prediction, evaluation, and serialization methods [python-package/xgboost/core.py:1425-1540]().

**Booster API Methods**

```mermaid
graph TD
    subgraph "Construction"
        init["Booster.__init__()<br>params, cache, model_file"]
        handle["self.handle: c_void_p"]
        XGBoosterCreate["XGBoosterCreate()"]
    end
    
    subgraph "Training"
        update["update(dtrain, iteration, fobj)"]
        XGBoosterUpdateOneIter["XGBoosterUpdateOneIter"]
        boost_one_iter["boost(dtrain, grad, hess)"]
        XGBoosterBoostOneIter["XGBoosterBoostOneIter"]
    end
    
    subgraph "Prediction"
        predict["predict(data, output_margin, ...)"]
        XGBoosterPredict["XGBoosterPredict"]
    end
    
    subgraph "Serialization"
        save_model["save_model(fname)"]
        load_model["load_model(fname)"]
        XGBoosterSaveModel["XGBoosterSaveModel"]
        XGBoosterLoadModel["XGBoosterLoadModel"]
    end

    init --> XGBoosterCreate
    XGBoosterCreate --> handle
    update --> XGBoosterUpdateOneIter
    boost_one_iter --> XGBoosterBoostOneIter
    predict --> XGBoosterPredict
    save_model --> XGBoosterSaveModel
    load_model --> XGBoosterLoadModel
```

### Core Methods

| Method | C API Call | Description |
|--------|------------|-------------|
| `update(dtrain, iteration, fobj)` | `XGBoosterUpdateOneIter` | Train one iteration [python-package/xgboost/core.py:1989-2022]() |
| `boost(dtrain, grad, hess)` | `XGBoosterBoostOneIter` | Train with custom gradients [python-package/xgboost/core.py:2024-2060]() |
| `predict(data, ...)` | `XGBoosterPredict` | Generate predictions [python-package/xgboost/core.py:2128-2283]() |
| `save_model(fname)` | `XGBoosterSaveModel` | Serialize model [python-package/xgboost/core.py:2407-2435]() |
| `get_score(...)` | `XGBoosterFeatureScore` | Get feature importance [python-package/xgboost/core.py:2557-2605]() |

Sources:
- [python-package/xgboost/core.py:1425-1540]()
- [python-package/xgboost/core.py:1989-2060]()
- [python-package/xgboost/core.py:2128-2283]()

## Training: train() Function

The `train()` function in `xgboost.training` provides the functional training API. It orchestrates the training loop, managing iterations and callbacks [python-package/xgboost/training.py:53-209]().

**train() Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant train_fn as "train() function"
    participant Booster
    participant CallbackContainer
    
    User->>train_fn: train(params, dtrain, num_boost_round, evals, callbacks, ...)
    train_fn->>Booster: Booster(params, [dtrain] + evals, model_file=xgb_model)
    train_fn->>CallbackContainer: CallbackContainer(callbacks, metric, output_margin)
    train_fn->>CallbackContainer: before_training(bst)
    
    loop i in range(num_boost_round)
        train_fn->>CallbackContainer: before_iteration(bst, i, dtrain, evals)
        train_fn->>Booster: update(dtrain, iteration=i, fobj=obj)
        train_fn->>CallbackContainer: after_iteration(bst, i, dtrain, evals)
    end
    
    train_fn->>CallbackContainer: after_training(bst)
    train_fn->>User: Return Booster
```

### Parameters

- `params`: Booster parameters [python-package/xgboost/training.py:72-73]().
- `dtrain`: Training data [python-package/xgboost/training.py:74-75]().
- `num_boost_round`: Boosting iterations [python-package/xgboost/training.py:76-77]().
- `evals`: Validation sets [python-package/xgboost/training.py:78-80]().
- `early_stopping_rounds`: Activates early stopping [python-package/xgboost/training.py:87-103]().

Sources:
- [python-package/xgboost/training.py:53-209]()
- [python-package/xgboost/callback.py:149-205]()

## Callbacks: Training Control

The callback system allows for custom logic during training, such as early stopping or evaluation monitoring [python-package/xgboost/callback.py:51-98]().

### Built-in Callbacks

- **`EarlyStopping`**: Stops training if performance plateaus [python-package/xgboost/callback.py:311-456]().
- **`EvaluationMonitor`**: Prints evaluation results periodically [python-package/xgboost/callback.py:272-308]().
- **`LearningRateScheduler`**: Adjusts learning rate per iteration [python-package/xgboost/callback.py:514-577]().

Sources:
- [python-package/xgboost/callback.py:51-98]()
- [python-package/xgboost/callback.py:149-270]()
- [python-package/xgboost/callback.py:311-456]()

---

# Page: Scikit-Learn Integration

# Scikit-Learn Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/dask/forward_logging.py](demo/dask/forward_logging.py)
- [demo/guide-python/gpu_tree_shap.py](demo/guide-python/gpu_tree_shap.py)
- [demo/guide-python/sklearn_examples.py](demo/guide-python/sklearn_examples.py)
- [demo/guide-python/sklearn_parallel.py](demo/guide-python/sklearn_parallel.py)
- [demo/guide-python/update_process.py](demo/guide-python/update_process.py)
- [python-package/xgboost/callback.py](python-package/xgboost/callback.py)
- [python-package/xgboost/compat.py](python-package/xgboost/compat.py)
- [python-package/xgboost/core.py](python-package/xgboost/core.py)
- [python-package/xgboost/plotting.py](python-package/xgboost/plotting.py)
- [python-package/xgboost/sklearn.py](python-package/xgboost/sklearn.py)
- [python-package/xgboost/training.py](python-package/xgboost/training.py)
- [tests/python-gpu/test_gpu_demos.py](tests/python-gpu/test_gpu_demos.py)
- [tests/python-gpu/test_gpu_interaction_constraints.py](tests/python-gpu/test_gpu_interaction_constraints.py)
- [tests/python/test_basic.py](tests/python/test_basic.py)
- [tests/python/test_basic_models.py](tests/python/test_basic_models.py)
- [tests/python/test_callback.py](tests/python/test_callback.py)
- [tests/python/test_early_stopping.py](tests/python/test_early_stopping.py)
- [tests/python/test_eval_metrics.py](tests/python/test_eval_metrics.py)
- [tests/python/test_interaction_constraints.py](tests/python/test_interaction_constraints.py)
- [tests/python/test_monotone_constraints.py](tests/python/test_monotone_constraints.py)
- [tests/python/test_plotting.py](tests/python/test_plotting.py)
- [tests/python/test_training_continuation.py](tests/python/test_training_continuation.py)
- [tests/python/test_with_shap.py](tests/python/test_with_shap.py)
- [tests/python/test_with_sklearn.py](tests/python/test_with_sklearn.py)
- [tests/test_distributed/test_gpu_with_dask/test_gpu_demos.py](tests/test_distributed/test_gpu_with_dask/test_gpu_demos.py)
- [tests/test_distributed/test_with_dask/test_demos.py](tests/test_distributed/test_with_dask/test_demos.py)

</details>



This page documents XGBoost's scikit-learn wrapper interface, which provides estimator classes that conform to the scikit-learn API conventions. These wrappers enable XGBoost models to be used seamlessly with scikit-learn utilities like pipelines, grid search, and cross-validation.

For the native XGBoost training API using `xgb.train()` and `Booster` objects directly, see [Core Python Interface](#3.1). For distributed training capabilities, see [Distributed Training with Dask](#3.3).

## Overview

The scikit-learn interface provides high-level estimator classes that wrap XGBoost's core functionality while conforming to scikit-learn conventions. The main estimator classes are defined in [python-package/xgboost/sklearn.py]() and include:

- `XGBClassifier` - Binary and multi-class classification [python-package/xgboost/sklearn.py:1498]()
- `XGBRegressor` - Regression tasks [python-package/xgboost/sklearn.py:1948]()
- `XGBRanker` - Learning-to-rank tasks [python-package/xgboost/sklearn.py:2413]()
- `XGBRFClassifier` - Random forest classifier variant [python-package/xgboost/sklearn.py:2819]()
- `XGBRFRegressor` - Random forest regressor variant [python-package/xgboost/sklearn.py:2990]()

These classes inherit from scikit-learn base classes (`BaseEstimator`, `ClassifierMixin`, `RegressorMixin`) when scikit-learn is available, and fall back to dummy base classes otherwise. This is handled in [python-package/xgboost/compat.py:37-70]().

**Sources**: [python-package/xgboost/sklearn.py:1-75](), [python-package/xgboost/compat.py:37-70]()

## Class Hierarchy

```mermaid
graph TB
    subgraph "Scikit-Learn Base Classes"
        BaseEstimator["BaseEstimator<br/>(sklearn)"]
        ClassifierMixin["ClassifierMixin<br/>(sklearn)"]
        RegressorMixin["RegressorMixin<br/>(sklearn)"]
    end
    
    subgraph "XGBoost Compatibility Layer"
        XGBModelBase["XGBModelBase<br/>compat.py:39"]
        XGBClassifierBase["XGBClassifierBase<br/>compat.py:40"]
        XGBRegressorBase["XGBRegressorBase<br/>compat.py:41"]
    end
    
    subgraph "XGBoost Estimators"
        XGBModel["XGBModel<br/>Base class for all estimators<br/>sklearn.py:802"]
        XGBClassifier["XGBClassifier<br/>Binary/multi-class classification<br/>sklearn.py:1498"]
        XGBRegressor["XGBRegressor<br/>Regression tasks<br/>sklearn.py:1948"]
        XGBRanker["XGBRanker<br/>Learning-to-rank<br/>sklearn.py:2413"]
        XGBRFClassifier["XGBRFClassifier<br/>Random forest classifier<br/>sklearn.py:2819"]
        XGBRFRegressor["XGBRFRegressor<br/>Random forest regressor<br/>sklearn.py:2990"]
    end
    
    subgraph "Core XGBoost"
        Booster["Booster<br/>core.py:1268"]
        train["train()<br/>training.py:53"]
    end
    
    BaseEstimator --> XGBModelBase
    ClassifierMixin --> XGBClassifierBase
    RegressorMixin --> XGBRegressorBase
    
    XGBModelBase --> XGBModel
    XGBClassifierBase --> XGBClassifier
    XGBRegressorBase --> XGBRegressor
    
    XGBModel --> XGBClassifier
    XGBModel --> XGBRegressor
    XGBModel --> XGBRanker
    XGBModel --> XGBRFClassifier
    XGBModel --> XGBRFRegressor
    
    XGBModel -.->|"uses internally"| Booster
    XGBModel -.->|"calls"| train
```

The inheritance hierarchy ensures that XGBoost estimators work with scikit-learn utilities while maintaining their own parameter system. The `XGBModel` base class [python-package/xgboost/sklearn.py:802-901]() handles common functionality like parameter management, model serialization, and booster access.

**Sources**: [python-package/xgboost/sklearn.py:798-901](), [python-package/xgboost/compat.py:37-70](), [python-package/xgboost/core.py:1268-1270](), [python-package/xgboost/training.py:53-67]()

## Parameter System

The sklearn interface uses a dual parameter system to bridge scikit-learn conventions with XGBoost's native parameters:

```mermaid
graph LR
    subgraph "User Input"
        SKLearnParams["Scikit-Learn Style Parameters<br/>n_estimators=100<br/>learning_rate=0.1<br/>max_depth=6"]
        KwArgs["**kwargs<br/>Additional XGBoost params"]
    end
    
    subgraph "XGBModel.__init__"
        StoreParams["Store as instance attributes<br/>self.n_estimators<br/>self.learning_rate<br/>self.max_depth"]
        StoreKwargs["Store in self.kwargs"]
    end
    
    subgraph "Parameter Translation"
        GetXGBParams["get_xgb_params()<br/>sklearn.py:1063"]
        Translate["Translate sklearn params to XGBoost<br/>n_estimators → num_boost_round<br/>learning_rate → eta"]
    end
    
    subgraph "Native XGBoost Format"
        XGBParams["XGBoost Parameters<br/>num_boost_round<br/>eta<br/>max_depth<br/>objective<br/>device"]
    end
    
    SKLearnParams --> StoreParams
    KwArgs --> StoreKwargs
    StoreParams --> GetXGBParams
    StoreKwargs --> GetXGBParams
    GetXGBParams --> Translate
    Translate --> XGBParams
```

### Parameter Categories

The parameters accepted by sklearn estimators fall into several categories:

| Category | Examples | Purpose |
|----------|----------|---------|
| Training Control | `n_estimators`, `early_stopping_rounds` | Control training iterations and stopping [python-package/xgboost/sklearn.py:848-850]() |
| Tree Structure | `max_depth`, `max_leaves`, `grow_policy` | Define tree architecture [python-package/xgboost/sklearn.py:814-824]() |
| Learning | `learning_rate`, `gamma`, `min_child_weight` | Control learning process [python-package/xgboost/sklearn.py:813-818]() |
| Regularization | `reg_alpha`, `reg_lambda`, `subsample` | Prevent overfitting [python-package/xgboost/sklearn.py:825-831]() |
| Hardware | `device`, `n_jobs`, `tree_method` | Hardware acceleration and parallelization [python-package/xgboost/sklearn.py:836-843]() |
| Task-Specific | `objective`, `eval_metric`, `num_class` | Task configuration [python-package/xgboost/sklearn.py:844-847]() |
| Sklearn-Specific | `importance_type`, `enable_categorical` | Sklearn integration features [python-package/xgboost/sklearn.py:851-853]() |

The `get_xgb_params()` method [python-package/xgboost/sklearn.py:1063-1112]() performs parameter translation, handling special cases like converting `n_estimators` to boosting rounds and managing `random_state`.

**Sources**: [python-package/xgboost/sklearn.py:805-901](), [python-package/xgboost/sklearn.py:1063-1112]()

## Training Workflow

The `fit()` method orchestrates the training process by converting input data to XGBoost's internal format and delegating to the core training function:

```mermaid
graph TB
    Start["fit(X, y, **fit_params)"]
    
    subgraph "Input Validation"
        CheckSklearn["Check sklearn installed<br/>sklearn.py:902"]
        ValidateParams["Validate parameters<br/>sklearn.py:916"]
    end
    
    subgraph "Data Preparation"
        ExtractMeta["Extract metadata<br/>sample_weight, base_margin<br/>eval_set, etc.<br/>sklearn.py:927-951"]
        GetCategories["get_model_categories()<br/>Extract categorical reference<br/>sklearn.py:619-644"]
        CreateDMatrix["_wrap_evaluation_matrices()<br/>Create train/eval DMatrix<br/>sklearn.py:678-793"]
        CheckQDM["_can_use_qdm()<br/>Check for QuantileDMatrix<br/>sklearn.py:97-99"]
    end
    
    subgraph "Training Execution"
        PrepareParams["Prepare XGBoost params<br/>get_xgb_params()<br/>sklearn.py:1002-1007"]
        HandleObjective["Handle objective/metric<br/>_objective_decorator<br/>_metric_decorator<br/>sklearn.py:115-184"]
        CallTrain["Call xgb.train()<br/>training.py:53-209"]
    end
    
    subgraph "Post-Training"
        ExtractBooster["Extract trained Booster<br/>sklearn.py:1038"]
        StoreResults["Store evals_result_<br/>best_score, best_iteration<br/>sklearn.py:1042-1055"]
        StoreFeatureInfo["Store feature metadata<br/>n_features_in_<br/>feature_names_in_<br/>sklearn.py:1056-1061"]
    end
    
    Start --> CheckSklearn
    CheckSklearn --> ValidateParams
    ValidateParams --> ExtractMeta
    ExtractMeta --> GetCategories
    GetCategories --> CreateDMatrix
    CreateDMatrix --> CheckQDM
    CheckQDM --> PrepareParams
    PrepareParams --> HandleObjective
    HandleObjective --> CallTrain
    CallTrain --> ExtractBooster
    ExtractBooster --> StoreResults
    StoreResults --> StoreFeatureInfo
```

### Data Matrix Creation

The `_wrap_evaluation_matrices()` function [python-package/xgboost/sklearn.py:678-793]() handles the complex task of converting various input formats to `DMatrix` or `QuantileDMatrix` objects. `QuantileDMatrix` is prioritized when `tree_method="hist"` and device is not SYCL [python-package/xgboost/sklearn.py:97-99]().

**Sources**: [python-package/xgboost/sklearn.py:902-1061](), [python-package/xgboost/sklearn.py:678-793](), [python-package/xgboost/training.py:53-209]()

## Prediction Methods

The sklearn interface provides multiple prediction methods that wrap the underlying `Booster.predict()` functionality:

```mermaid
graph TB
    subgraph "Prediction Entry Points"
        Predict["predict(X)<br/>sklearn.py:1114"]
        PredictProba["predict_proba(X)<br/>sklearn.py:1210"]
        Apply["apply(X)<br/>sklearn.py:1259"]
    end
    
    subgraph "Core Prediction"
        GetBooster["get_booster()<br/>Access internal Booster<br/>sklearn.py:1324"]
        PredictBase["_predict_fn()<br/>Internal prediction<br/>sklearn.py:1161"]
        BoosterPredict["booster.predict()<br/>core.py:2369"]
        InplacePredict["booster.inplace_predict()<br/>core.py:2587"]
    end
    
    subgraph "Post-Processing"
        HandleIterRange["Handle iteration_range<br/>Use best_iteration if available<br/>sklearn.py:1173"]
        ApplyTransform["Apply transformations<br/>argmax for classes<br/>softmax for probabilities<br/>sklearn.py:1194"]
        ValidateShape["Validate output shape<br/>sklearn.py:1228"]
    end
    
    Predict --> GetBooster
    PredictProba --> GetBooster
    Apply --> GetBooster
    
    GetBooster --> PredictBase
    PredictBase --> HandleIterRange
    HandleIterRange --> BoosterPredict
    HandleIterRange --> InplacePredict
    BoosterPredict --> ApplyTransform
    InplacePredict --> ApplyTransform
    ApplyTransform --> ValidateShape
```

The `_predict_fn()` method [python-package/xgboost/sklearn.py:1161-1208]() handles the core prediction logic, including automatic use of `best_iteration` [python-package/xgboost/sklearn.py:1173-1181]() and task-specific output transformations [python-package/xgboost/sklearn.py:1194-1207]().

**Sources**: [python-package/xgboost/sklearn.py:1114-1289](), [python-package/xgboost/core.py:2369-2738]()

## Model Introspection

The sklearn interface provides properties for model introspection that conform to scikit-learn conventions:

```mermaid
graph TB
    subgraph "Model State Properties"
        NClasses["n_classes_<br/>Number of classes<br/>sklearn.py:1299"]
        NFeaturesIn["n_features_in_<br/>Number of input features<br/>sklearn.py:1290"]
        FeatureNamesIn["feature_names_in_<br/>Feature names from training<br/>sklearn.py:1383"]
    end
    
    subgraph "Training Results"
        EvalsResult["evals_result_<br/>Evaluation history<br/>sklearn.py:1328"]
        BestScore["best_score<br/>Best eval metric value<br/>sklearn.py:1341"]
        BestIteration["best_iteration<br/>Best iteration number<br/>sklearn.py:1356"]
    end
    
    subgraph "Feature Analysis"
        FeatureImportances["feature_importances_<br/>Feature importance scores<br/>sklearn.py:1395"]
        GetBooster["get_booster()<br/>Access underlying Booster<br/>sklearn.py:1324"]
        GetScore["booster.get_score()<br/>core.py:2148"]
    end
    
    FeatureImportances --> GetBooster
    GetBooster --> GetScore
```

### Feature Importance

The `feature_importances_` property [python-package/xgboost/sklearn.py:1395-1506]() provides normalized scores based on the specified `importance_type` (e.g., `"gain"`, `"weight"`, `"cover"`). For linear boosters, it returns normalized coefficients [python-package/xgboost/sklearn.py:1438-1449]().

**Sources**: [python-package/xgboost/sklearn.py:1290-1506](), [python-package/xgboost/core.py:2148-2203]()

## Integration with Scikit-Learn Ecosystem

XGBoost estimators are tested for compatibility with the scikit-learn ecosystem, including:

- **Pipelines**: Seamlessly integrates with `sklearn.pipeline.Pipeline` [tests/python/test_with_sklearn.py:248-269]().
- **Grid Search**: Works with `GridSearchCV` and `RandomizedSearchCV` [tests/python/test_with_sklearn.py:504-518]().
- **Ensembles**: Compatible with `StackingClassifier` and `VotingClassifier` [tests/python/test_with_sklearn.py:227-246]().
- **Feature Selection**: Supports `SelectFromModel` using `feature_importances_` [tests/python/test_with_sklearn.py:430-441]().

**Sources**: [tests/python/test_with_sklearn.py:227-604]()

## Callback Integration

The sklearn interface allows using scikit-learn style metrics and objectives through decorators:

- `_metric_decorator()`: Wraps sklearn metrics (e.g., `mean_absolute_error`) to handle DMatrix data and weights [python-package/xgboost/sklearn.py:169-184]().
- `_objective_decorator()`: Converts sklearn-style objectives to XGBoost-compatible gradient/hessian functions [python-package/xgboost/sklearn.py:115-166]().
- `ltr_metric_decorator()`: Specialized decorator for Learning-to-Rank metrics that require group information [python-package/xgboost/sklearn.py:187-227]().

**Sources**: [python-package/xgboost/sklearn.py:115-227](), [python-package/xgboost/callback.py:149-270]()

## Random Forest Variants

XGBoost emulates Random Forest behavior through specialized wrappers:

- `XGBRFClassifier` [python-package/xgboost/sklearn.py:2819-2871]()
- `XGBRFRegressor` [python-package/xgboost/sklearn.py:2990-3039]()

These classes automatically configure parameters like `learning_rate=1.0`, `num_parallel_tree=n_estimators`, and `subsample=0.8` to match standard RF characteristics.

**Sources**: [python-package/xgboost/sklearn.py:2819-3039](), [tests/python/test_with_sklearn.py:443-466]()

---

# Page: Distributed Training with Dask

# Distributed Training with Dask

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/dask/README.rst](demo/dask/README.rst)
- [demo/dask/cpu_survival.py](demo/dask/cpu_survival.py)
- [demo/dask/cpu_training.py](demo/dask/cpu_training.py)
- [demo/dask/dask_callbacks.py](demo/dask/dask_callbacks.py)
- [demo/dask/gpu_training.py](demo/dask/gpu_training.py)
- [demo/dask/sklearn_cpu_training.py](demo/dask/sklearn_cpu_training.py)
- [demo/dask/sklearn_gpu_training.py](demo/dask/sklearn_gpu_training.py)
- [doc/tutorials/dask.rst](doc/tutorials/dask.rst)
- [python-package/xgboost/collective.py](python-package/xgboost/collective.py)
- [python-package/xgboost/dask/__init__.py](python-package/xgboost/dask/__init__.py)
- [python-package/xgboost/testing/dask.py](python-package/xgboost/testing/dask.py)
- [python-package/xgboost/testing/data_iter.py](python-package/xgboost/testing/data_iter.py)
- [python-package/xgboost/tracker.py](python-package/xgboost/tracker.py)
- [src/collective/allgather.cc](src/collective/allgather.cc)
- [src/collective/allgather.h](src/collective/allgather.h)
- [src/collective/allreduce.h](src/collective/allreduce.h)
- [src/collective/allreduce_v.cuh](src/collective/allreduce_v.cuh)
- [src/collective/broadcast.cc](src/collective/broadcast.cc)
- [src/collective/coll.cc](src/collective/coll.cc)
- [src/collective/coll.cu](src/collective/coll.cu)
- [src/collective/coll.cuh](src/collective/coll.cuh)
- [src/collective/coll.h](src/collective/coll.h)
- [src/collective/comm.cc](src/collective/comm.cc)
- [src/collective/comm.cu](src/collective/comm.cu)
- [src/collective/comm.cuh](src/collective/comm.cuh)
- [src/collective/comm.h](src/collective/comm.h)
- [src/collective/comm_group.cc](src/collective/comm_group.cc)
- [src/collective/topo.h](src/collective/topo.h)
- [src/collective/tracker.cc](src/collective/tracker.cc)
- [tests/cpp/collective/test_allgather.cc](tests/cpp/collective/test_allgather.cc)
- [tests/cpp/collective/test_allgather.cu](tests/cpp/collective/test_allgather.cu)
- [tests/cpp/collective/test_allreduce.cc](tests/cpp/collective/test_allreduce.cc)
- [tests/cpp/collective/test_allreduce.cu](tests/cpp/collective/test_allreduce.cu)
- [tests/cpp/collective/test_allreduce_v.cu](tests/cpp/collective/test_allreduce_v.cu)
- [tests/cpp/collective/test_worker.h](tests/cpp/collective/test_worker.h)
- [tests/python/test_tracker.py](tests/python/test_tracker.py)
- [tests/test_distributed/test_gpu_with_dask/test_gpu_with_dask.py](tests/test_distributed/test_gpu_with_dask/test_gpu_with_dask.py)
- [tests/test_distributed/test_with_dask/test_with_dask.py](tests/test_distributed/test_with_dask/test_with_dask.py)

</details>



## Purpose and Scope

This document describes XGBoost's integration with Dask for distributed training across multiple machines or processes. It covers the architecture, data structures, training workflow, and coordination via the tracker system. The implementation allows XGBoost to scale to massive datasets by leveraging Dask's task scheduling and distributed data structures (`dask.dataframe` and `dask.array`).

**Sources:** [doc/tutorials/dask.rst:1-13](), [python-package/xgboost/dask/__init__.py:5-21]()

---

## System Architecture

### Distributed Coordination and Data Flow

The integration bridges the Dask ecosystem with XGBoost's internal collective communication library.

```mermaid
graph TB
    subgraph "Client Process (User Interface)"
        UserCode["User Script"]
        DaskClient["dask.distributed.Client"]
        dxgb_train["xgboost.dask.train()"]
    end
    
    subgraph "Dask Scheduler"
        Scheduler["Scheduler Node<br/>Task Graph Coordination"]
    end
    
    subgraph "Dask Worker Cluster"
        Worker1["Worker 1<br/>Local Booster"]
        Worker2["Worker 2<br/>Local Booster"]
        WorkerN["Worker N<br/>Local Booster"]
    end
    
    subgraph "XGBoost Coordination Layer"
        RabitTracker["RabitTracker (Coordinator)<br/>xgboost.tracker.RabitTracker"]
        CommContext["CommunicatorContext<br/>xgboost.collective"]
    end
    
    UserCode --> dxgb_train
    dxgb_train --> DaskClient
    DaskClient --> Scheduler
    
    dxgb_train -.-> RabitTracker
    RabitTracker -- "Worker Args (IP/Port)" --> Worker1
    RabitTracker -- "Worker Args (IP/Port)" --> Worker2
    
    Scheduler --> Worker1
    Scheduler --> Worker2
    Scheduler --> WorkerN
    
    Worker1 <--> CommContext
    Worker2 <--> CommContext
    WorkerN <--> CommContext
```

The system relies on a centralized `RabitTracker` to facilitate the initial handshake between workers. Once workers are connected, they form a peer-to-peer network using the `collective` module for gradient synchronization.

**Sources:** [python-package/xgboost/dask/__init__.py:176-221](), [python-package/xgboost/tracker.py:17-76](), [doc/tutorials/dask.rst:38-43]()

---

## Data Structures

### DaskDMatrix and DaskQuantileDMatrix

The `DaskDMatrix` acts as a distributed proxy for the standard `DMatrix`. It does not hold data on the client but instead manages the scatter/gather of data partitions across Dask workers.

| Class | Implementation | Use Case |
| :--- | :--- | :--- |
| `DaskDMatrix` | `xgboost.dask.DaskDMatrix` | General distributed training. |
| `DaskQuantileDMatrix` | `xgboost.dask.DaskQuantileDMatrix` | Memory-efficient training for `hist` tree method. |

**Key Attributes:**
- **Client Connection**: Both classes require a `dask.distributed.Client` to coordinate data movement [python-package/xgboost/dask/data.py:105-112]().
- **Data Partitions**: Data is consumed as Dask collections (Arrays or DataFrames) and mapped to local `DMatrix` objects on each worker [python-package/xgboost/dask/data.py:125-130]().

**Sources:** [python-package/xgboost/dask/__init__.py:138-150](), [demo/dask/gpu_training.py:17-32](), [demo/dask/gpu_training.py:42-52]()

---

## Training and Coordination

### The Tracker System

The `RabitTracker` is the primary coordinator for the distributed session. It runs on the client node (or scheduler) and provides connection information to workers.

```mermaid
sequenceDiagram
    participant Client
    participant Tracker as RabitTracker (C++)
    participant Worker as Dask Worker
    
    Client->>Tracker: XGTrackerCreate(config)
    Client->>Tracker: XGTrackerRun()
    Client->>Tracker: XGTrackerWorkerArgs()
    
    Note over Client, Worker: Worker args passed via Dask task
    
    Worker->>Tracker: Connect (TCP)
    Worker->>Tracker: proto::Connect (WorkerSend)
    
    Tracker->>Tracker: Wait for n_workers
    Tracker->>Worker: Assign Rank & World Size
    Tracker->>Worker: Send Neighbor PeerInfo (Ring/Tree)
    
    Note over Worker: Worker enters collective.init()
    
    Worker->>Worker: P2P Allreduce (Training)
```

**Implementation Details:**
- **Initialization**: `_start_tracker` is called within `xgboost.dask.train` to spin up the coordination server [python-package/xgboost/dask/__init__.py:224-232]().
- **Protocol**: Uses a custom TCP protocol defined in `src/collective/protocol.h` to verify magic numbers and exchange rank/task IDs [src/collective/tracker.cc:72-115]().
- **Bootstrap**: The tracker calculates the communication topology (ring/tree) and informs workers of their immediate neighbors [src/collective/tracker.cc:143-173]().

**Sources:** [python-package/xgboost/tracker.py:84-142](), [src/collective/tracker.cc:117-134](), [src/collective/comm.cc:31-56]()

---

## Prediction Workflow

Distributed prediction is implemented using Dask's `map_blocks` (for arrays) or `map_partitions` (for dataframes).

### Prediction Flowchart

```mermaid
graph TD
    subgraph "Dask Input"
        InputData["Dask Collection<br/>(Array/DataFrame)"]
    end
    
    subgraph "Distributed Execution"
        MapOp["map_blocks / map_partitions"]
        LocalBooster["Worker Local Booster"]
        PredictKernel["Booster.predict()"]
    end
    
    subgraph "Output Collection"
        DaskRes["Dask Result<br/>(Delayed/Future)"]
    end
    
    InputData --> MapOp
    MapOp --> LocalBooster
    LocalBooster --> PredictKernel
    PredictKernel --> DaskRes
```

**Functionality:**
- **`predict`**: Returns a Dask collection (Array or Series) representing the model's output [python-package/xgboost/dask/__init__.py:148]().
- **`inplace_predict`**: Performs prediction without creating an intermediate `DMatrix`, reducing memory overhead, especially on GPUs [python-package/xgboost/dask/__init__.py:149]().
- **Performance**: Performance is sensitive to the number of partitions. If partitions are too small, the overhead of the Dask scheduler becomes significant [doc/tutorials/dask.rst:166-173]().

**Sources:** [doc/tutorials/dask.rst:130-165](), [tests/test_distributed/test_with_dask/test_with_dask.py:108-131]()

---

## Scikit-Learn Integration

XGBoost provides Dask-specific wrappers that inherit from the standard Scikit-Learn interface.

| Class | Base Class | File Reference |
| :--- | :--- | :--- |
| `DaskXGBClassifier` | `XGBClassifier` | [python-package/xgboost/dask/__init__.py:143]() |
| `DaskXGBRegressor` | `XGBModel` | [python-package/xgboost/dask/__init__.py:142]() |
| `DaskXGBRanker` | `XGBRanker` | [python-package/xgboost/dask/__init__.py:144]() |

These classes override the `fit` and `predict` methods to use the Dask functional API internally while maintaining the estimator state (e.g., `classes_`, `feature_importances_`) [tests/test_distributed/test_with_dask/test_with_dask.py:80-97]().

**Sources:** [python-package/xgboost/dask/__init__.py:109-122](), [doc/tutorials/dask.rst:122-127]()

---

## Collective Communication (Rabit)

The underlying engine for synchronization is the Rabit communicator.

- **`allreduce`**: Used for aggregating gradients and histograms across workers [python-package/xgboost/collective.py:246-271]().
- **`broadcast`**: Distributes the model or configuration from a root worker to all others [python-package/xgboost/collective.py:201-225]().
- **Error Handling**: The system supports a retry mechanism (`dmlc_retry`) and timeouts to handle worker failures during the bootstrap phase [python-package/xgboost/collective.py:66-91]().

**Sources:** [python-package/xgboost/tracker.py:17-60](), [src/collective/comm.cc:118-142](), [tests/python/test_tracker.py:14-22]()

---

# Page: Visualization and Analysis

# Visualization and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/guide-python/basic_walkthrough.py](demo/guide-python/basic_walkthrough.py)
- [demo/guide-python/boost_from_prediction.py](demo/guide-python/boost_from_prediction.py)
- [demo/guide-python/continuation.py](demo/guide-python/continuation.py)
- [demo/guide-python/cross_validation.py](demo/guide-python/cross_validation.py)
- [demo/guide-python/gamma_regression.py](demo/guide-python/gamma_regression.py)
- [demo/guide-python/generalized_linear_model.py](demo/guide-python/generalized_linear_model.py)
- [demo/guide-python/predict_first_ntree.py](demo/guide-python/predict_first_ntree.py)
- [demo/guide-python/predict_leaf_indices.py](demo/guide-python/predict_leaf_indices.py)
- [demo/guide-python/sklearn_evals_result.py](demo/guide-python/sklearn_evals_result.py)
- [demo/kaggle-higgs/higgs-cv.py](demo/kaggle-higgs/higgs-cv.py)
- [python-package/xgboost/callback.py](python-package/xgboost/callback.py)
- [python-package/xgboost/compat.py](python-package/xgboost/compat.py)
- [python-package/xgboost/core.py](python-package/xgboost/core.py)
- [python-package/xgboost/plotting.py](python-package/xgboost/plotting.py)
- [python-package/xgboost/sklearn.py](python-package/xgboost/sklearn.py)
- [python-package/xgboost/training.py](python-package/xgboost/training.py)
- [tests/python/test_basic.py](tests/python/test_basic.py)
- [tests/python/test_basic_models.py](tests/python/test_basic_models.py)
- [tests/python/test_callback.py](tests/python/test_callback.py)
- [tests/python/test_early_stopping.py](tests/python/test_early_stopping.py)
- [tests/python/test_eval_metrics.py](tests/python/test_eval_metrics.py)
- [tests/python/test_plotting.py](tests/python/test_plotting.py)
- [tests/python/test_training_continuation.py](tests/python/test_training_continuation.py)
- [tests/python/test_with_sklearn.py](tests/python/test_with_sklearn.py)

</details>



This page documents the visualization and model introspection tools available in XGBoost's Python package. These tools enable users to understand trained models through feature importance metrics, tree structure visualization, and prediction contribution analysis.

**Scope**: This page covers the analysis tools for interpreting trained models. For training interfaces, see [Core Python Interface](#3.1). For scikit-learn compatibility, see [Scikit-Learn Integration](#3.2).

## Overview

XGBoost provides several mechanisms for analyzing trained models:

1.  **Feature Importance**: Quantifies how frequently and effectively features are used in the model.
2.  **Tree Visualization**: Renders individual decision trees as graphs or text.
3.  **Prediction Contributions**: Decomposes predictions into per-feature contributions (SHAP values).
4.  **Model Dumps**: Exports tree structures in human-readable formats.

These tools operate on trained `Booster` or `XGBModel` instances and require the model to have completed at least one training iteration.

**Sources**: [python-package/xgboost/plotting.py:1-360](), [python-package/xgboost/core.py:3-12445]()

## Architecture

The visualization layer acts as a bridge between the high-level Python user interface and the C++ core's model introspection capabilities.

### Data Flow for Analysis
Title: Visualization Data Flow
```mermaid
graph TB
    subgraph "User Entry Points"
        plot_importance["plot_importance()"]
        plot_tree["plot_tree()"]
        to_graphviz["to_graphviz()"]
    end
    
    subgraph "Booster Methods (core.py)"
        get_score["Booster.get_score()"]
        get_fscore["Booster.get_fscore()"]
        get_dump["Booster.get_dump()"]
        predict["Booster.predict()"]
    end
    
    subgraph "C API Calls (_c_api.py / Core)"
        XGBoosterDumpModel["XGBoosterDumpModel*"]
        XGBoosterFeatureScore["XGBoosterFeatureScore"]
        XGBoosterPredict["XGBoosterPredict*"]
    end
    
    subgraph "Output Formats"
        matplotlib["Matplotlib Axes"]
        graphviz["Graphviz Source"]
        json_dump["JSON/Text Dump"]
        numpy_array["NumPy Arrays"]
    end
    
    plot_importance --> get_score
    plot_importance --> get_fscore
    plot_importance --> matplotlib
    
    plot_tree --> to_graphviz
    plot_tree --> matplotlib
    
    to_graphviz --> get_dump
    to_graphviz --> graphviz
    
    get_score --> XGBoosterFeatureScore
    get_fscore --> XGBoosterFeatureScore
    get_dump --> XGBoosterDumpModel
    predict --> XGBoosterPredict
    
    get_dump --> json_dump
    predict --> numpy_array
```

**Sources**: [python-package/xgboost/plotting.py:19-360](), [python-package/xgboost/core.py:1200-1400](), [python-package/xgboost/_c_api.py:1-100]()

## Feature Importance Analysis

Feature importance quantifies the contribution of each feature to the model's predictions. XGBoost supports three primary importance types:

| Importance Type | Description | Method |
| :--- | :--- | :--- |
| `weight` | Number of times a feature appears in trees | Count split occurrences |
| `gain` | Average gain when feature is used for splitting | Mean information gain |
| `cover` | Average number of samples affected by splits | Mean sample coverage |

### Booster Methods

The `Booster` class provides two methods for retrieving feature importance:

*   **`get_score(fmap='', importance_type='weight')`**: Returns a dictionary mapping feature names to importance scores.
*   **`get_fscore(fmap='')`**: Alias for `get_score(importance_type='weight')`.

Title: Feature Score Logic
```mermaid
graph LR
    User["User Code"] --> get_score["Booster.get_score()"]
    User --> get_fscore["Booster.get_fscore()"]
    
    get_score --> validate_params["Validate importance_type"]
    validate_params --> c_api_call["XGBoosterFeatureScore"]
    
    get_fscore --> get_score
    
    c_api_call --> parse_result["Parse C API output"]
    parse_result --> feature_dict["Dict[str, float]"]
```

**Sources**: [python-package/xgboost/core.py:1600-1650](), [tests/python/test_basic.py:156-176]()

### Visualization with `plot_importance`

The `plot_importance()` function creates horizontal bar charts of feature importance scores using Matplotlib.

**Function Signature**:
[python-package/xgboost/plotting.py:21-38]()

**Implementation Details**:
1.  **Input Handling**: Accepts `XGBModel`, `Booster`, or a raw dictionary [python-package/xgboost/plotting.py:91-99]().
2.  **Sorting**: Features are sorted by importance value, optionally limited by `max_num_features` [python-package/xgboost/plotting.py:107-113]().
3.  **Rendering**: Uses `ax.barh()` to create the visualization [python-package/xgboost/plotting.py:115-149]().

**Sources**: [python-package/xgboost/plotting.py:19-150](), [tests/python/test_plotting.py:29-56]()

## Tree Structure Visualization

XGBoost provides multiple methods for visualizing tree structures, ranging from text dumps to interactive graphical representations.

### Tree Dumps with `get_dump`

The `get_dump()` method exports tree structures as text or JSON.

**Method Signature**:
```python
Booster.get_dump(fmap='', with_stats=False, dump_format='text')
```

**Output Formats**:
*   `text`: Human-readable text representation.
*   `json`: Structured JSON with node metadata (gain, cover, split feature).
*   `dot`: Graphviz DOT language.

**Example from tests**:
```python
# From tests/python/test_basic.py:116-154
dump1 = bst.get_dump() # Text format
dump3 = bst.get_dump(dump_format='json') # JSON format
dump4 = bst.get_dump(dump_format='json', with_stats=True) # JSON with gain/cover
```

**Sources**: [tests/python/test_basic.py:116-154](), [python-package/xgboost/core.py:1700-1750]()

### Graphviz Conversion with `to_graphviz`

The `to_graphviz()` function converts a specified tree to a `graphviz.Source` object.

**Function Signature**:
[python-package/xgboost/plotting.py:154-167]()

**Implementation Flow**:
The function constructs a parameter string in the format `"dot:{json_params}"` and passes it to `get_dump()`. The C++ core interprets this specialized format to generate DOT output with the specified styling (colors, shapes, etc.) [python-package/xgboost/plotting.py:234-280]().

Title: Tree to DOT Serialization
```mermaid
graph TD
    Input["to_graphviz(booster, tree_idx)"] --> ExtractBooster["Extract Booster if XGBModel"]
    ExtractBooster --> BuildParams["Build DOT parameters"]
    
    BuildParams --> AddGraphAttrs["Add graph_attrs (rankdir, etc)"]
    AddGraphAttrs --> AddEdgeColors["Add edge colors"]
    AddEdgeColors --> AddNodeParams["Add node parameters"]
    
    AddNodeParams --> SerializeParams["Serialize to JSON"]
    SerializeParams --> FormatString["format = 'dot:' + json"]
    
    FormatString --> CallGetDump["get_dump(dump_format=format, tree_idx)"]
    CallGetDump --> ParseDOT["Parse DOT string"]
    ParseDOT --> CreateSource["graphviz.Source()"]
    CreateSource --> Return["Return Source object"]
```

**Sources**: [python-package/xgboost/plotting.py:152-282](), [tests/python/test_plotting.py:58-59]()

### Matplotlib Rendering with `plot_tree`

The `plot_tree()` function renders a tree directly in a matplotlib figure by piping the Graphviz DOT output through a PNG renderer.

**Function Signature**:
[python-package/xgboost/plotting.py:284-300]()

**Sources**: [python-package/xgboost/plotting.py:284-360](), [tests/python/test_plotting.py:61-62]()

## Prediction Contribution Analysis

XGBoost can decompose predictions into per-feature contributions using SHAP (SHapley Additive exPlanations) values.

### Prediction Output Modes

The `predict()` method supports various introspection modes via flags:

| Parameter | Output Type | Shape | Description |
| :--- | :--- | :--- | :--- |
| `output_margin=True` | Raw scores | `(n_samples, n_classes)` | Before the link function/objective. |
| `pred_leaf=True` | Leaf indices | `(n_samples, n_trees)` | The index of the leaf each sample falls into. |
| `pred_contribs=True` | SHAP values | `(n_samples, n_features + 1)` | Per-feature contributions + bias. |
| `pred_interactions=True` | SHAP interactions | `(n_samples, n_features+1, n_features+1)` | Pairwise feature interaction effects. |

Title: Predict Introspection Flow
```mermaid
graph TB
    subgraph "Input"
        dmatrix["DMatrix"]
        params["Prediction Parameters"]
    end
    
    subgraph "Booster.predict() (core.py)"
        validate["Validate parameters"]
        prepare["Prepare prediction cache"]
        c_predict["XGBoosterPredict* C API"]
    end
    
    subgraph "Output Processing"
        parse["Parse C output"]
        reshape["Reshape array"]
        return_numpy["Return NumPy array"]
    end
    
    dmatrix --> validate
    params --> validate
    
    validate -->|pred_contribs=False| c_predict_standard["XGBoosterPredict"]
    validate -->|pred_contribs=True| c_predict_contrib["XGBoosterPredictContrib"]
    validate -->|pred_interactions=True| c_predict_interact["XGBoosterPredictInteraction"]
    validate -->|pred_leaf=True| c_predict_leaf["XGBoosterPredictLeaf"]
    
    c_predict_standard --> parse
    c_predict_contrib --> parse
    c_predict_interact --> parse
    c_predict_leaf --> parse
    
    parse --> reshape
    reshape --> return_numpy
```

**Sources**: [python-package/xgboost/core.py:2200-2400](), [tests/python/test_basic.py:26-48]()

## Error Handling and Edge Cases

### Empty Importance Scores
If a model contains only decision stumps or no splits were found during training, `get_score()` returns an empty dictionary. `plot_importance()` explicitly checks for this to prevent cryptic errors [python-package/xgboost/plotting.py:102-106]().

### Feature Name Mismatches
When `Booster.feature_names` is set manually, it must match the actual feature count used during training. If the booster detects a mismatch between its internal feature count and the provided names, it raises a `ValueError` [tests/python/test_basic.py:162-164]().

### Optional Dependencies
Plotting utilities verify the presence of `matplotlib` and `graphviz` at runtime to allow the core package to function without them:
*   **Matplotlib check**: [python-package/xgboost/plotting.py:87-89]()
*   **Graphviz check**: [python-package/xgboost/plotting.py:229-231]()

**Sources**: [python-package/xgboost/plotting.py:86-106](), [tests/python/test_basic.py:149-170]()

---

# Page: R Package

# R Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [R-package/NAMESPACE](R-package/NAMESPACE)
- [R-package/R/callbacks.R](R-package/R/callbacks.R)
- [R-package/R/utils.R](R-package/R/utils.R)
- [R-package/R/xgb.Booster.R](R-package/R/xgb.Booster.R)
- [R-package/R/xgb.DMatrix.R](R-package/R/xgb.DMatrix.R)
- [R-package/R/xgb.cv.R](R-package/R/xgb.cv.R)
- [R-package/R/xgb.train.R](R-package/R/xgb.train.R)
- [R-package/R/xgboost.R](R-package/R/xgboost.R)
- [R-package/README.md](R-package/README.md)
- [R-package/man/a-compatibility-note-for-saveRDS-save.Rd](R-package/man/a-compatibility-note-for-saveRDS-save.Rd)
- [R-package/man/predict.xgb.Booster.Rd](R-package/man/predict.xgb.Booster.Rd)
- [R-package/man/xgb.attr.Rd](R-package/man/xgb.attr.Rd)
- [R-package/man/xgb.cv.Rd](R-package/man/xgb.cv.Rd)
- [R-package/man/xgb.params.Rd](R-package/man/xgb.params.Rd)
- [R-package/man/xgb.train.Rd](R-package/man/xgb.train.Rd)
- [R-package/man/xgboost.Rd](R-package/man/xgboost.Rd)
- [R-package/src/init.c](R-package/src/init.c)
- [R-package/src/xgboost_R.cc](R-package/src/xgboost_R.cc)
- [R-package/src/xgboost_R.h](R-package/src/xgboost_R.h)
- [R-package/tests/testthat/test_basic.R](R-package/tests/testthat/test_basic.R)
- [R-package/tests/testthat/test_callbacks.R](R-package/tests/testthat/test_callbacks.R)
- [R-package/tests/testthat/test_dmatrix.R](R-package/tests/testthat/test_dmatrix.R)
- [R-package/tests/testthat/test_helpers.R](R-package/tests/testthat/test_helpers.R)
- [R-package/vignettes/xgboost_introduction.Rmd](R-package/vignettes/xgboost_introduction.Rmd)
- [python-package/README.rst](python-package/README.rst)

</details>



## Purpose and Scope

This document describes the R package implementation of XGBoost, which provides R-idiomatic bindings to the core XGBoost library. The R package translates R data structures (matrices, data frames, sparse matrices) into XGBoost's internal formats and exposes training, prediction, and model management functionality through R functions.

For information about the core C++ implementation that this package wraps, see [Core C++ Implementation](#2). For Python-specific bindings, see [Python Package](#3). For JVM integration, see [JVM Packages](#5).

---

## Package Architecture

The R package follows a three-layer architecture: user-facing R functions, R-C bridge code, and the C API layer.

```mermaid
graph TB
    subgraph "User-Facing R Layer"
        xgboost["xgboost()<br/>High-level interface"]
        xgb_train["xgb.train()<br/>Low-level training"]
        xgb_cv["xgb.cv()<br/>Cross-validation"]
        xgb_DMatrix_R["xgb.DMatrix()<br/>xgb.QuantileDMatrix()"]
        predict_Booster["predict.xgb.Booster()"]
    end
    
    subgraph "R Helper Layer"
        utils["utils.R<br/>check.booster.params()<br/>check.custom.obj()<br/>xgb.iter.update()"]
        params_fn["xgb.params()<br/>Parameter constructor"]
        callbacks_R["callbacks.R<br/>xgb.Callback()<br/>xgb.cb.early.stop()"]
    end
    
    subgraph "R-C Bridge (C++)"
        xgboost_R_cc["xgboost_R.cc<br/>.Call() implementations"]
        XGBoosterCreate_R["XGBoosterCreate_R"]
        XGBoosterUpdateOneIter_R["XGBoosterUpdateOneIter_R"]
        XGDMatrixCreateFromMat_R["XGDMatrixCreateFromMat_R"]
        XGBoosterPredict_R["XGBoosterPredict_R"]
    end
    
    subgraph "C API Layer"
        c_api["c_api.cc<br/>XGBoosterCreate<br/>XGBoosterTrain<br/>XGDMatrixCreate*"]
    end
    
    xgboost --> xgb_DMatrix_R
    xgboost --> xgb_train
    xgb_train --> utils
    xgb_cv --> utils
    xgb_train --> params_fn
    xgb_train --> callbacks_R
    
    xgb_train --> xgboost_R_cc
    xgb_DMatrix_R --> xgboost_R_cc
    predict_Booster --> xgboost_R_cc
    
    xgboost_R_cc --> XGBoosterCreate_R
    xgboost_R_cc --> XGBoosterUpdateOneIter_R
    xgboost_R_cc --> XGDMatrixCreateFromMat_R
    xgboost_R_cc --> XGBoosterPredict_R
    
    XGBoosterCreate_R --> c_api
    XGBoosterUpdateOneIter_R --> c_api
    XGDMatrixCreateFromMat_R --> c_api
    XGBoosterPredict_R --> c_api
```

**Sources:** [R-package/R/xgb.train.R:1-412](), [R-package/R/xgboost.R:1-1010](), [R-package/src/xgboost_R.cc:1-1572]()

---

## Core Training Functions

The R package provides three main entry points for model training, each serving different use cases. For detailed documentation on training parameters and execution flow, see [Training and Cross-Validation](#4.2).

### Function Hierarchy

```mermaid
graph TB
    subgraph "User Entry Points"
        xgboost_fn["xgboost()<br/>data.frame, matrix<br/>Factor/Surv y"]
        xgb_train_fn["xgb.train()<br/>xgb.DMatrix only<br/>Custom obj/metric"]
        xgb_cv_fn["xgb.cv()<br/>xgb.DMatrix only<br/>Cross-validation"]
    end
    
    subgraph "Data Processing"
        process_x["process.x.and.col.args()<br/>Convert data to DMatrix"]
        process_y["process.y.margin.and.objective()<br/>Handle factor/Surv/numeric"]
        xgb_DMatrix["xgb.DMatrix()"]
    end
    
    subgraph "Training Loop"
        xgb_Booster["xgb.Booster()<br/>Create/load booster"]
        xgb_iter_update["xgb.iter.update()<br/>Single iteration update"]
        xgb_iter_eval["xgb.iter.eval()<br/>Evaluate metrics"]
        callbacks["Callback execution<br/>.execute.cb.*"]
    end
    
    subgraph "C API Calls"
        XGBoosterCreate["XGBoosterCreate_R"]
        XGBoosterUpdateOneIter["XGBoosterUpdateOneIter_R"]
        XGBoosterTrainOneIter["XGBoosterTrainOneIter_R"]
        XGBoosterEvalOneIter["XGBoosterEvalOneIter_R"]
    end
    
    xgboost_fn --> process_x
    xgboost_fn --> process_y
    process_x --> xgb_DMatrix
    process_y --> xgb_DMatrix
    xgb_DMatrix --> xgb_train_fn
    
    xgb_train_fn --> xgb_Booster
    xgb_cv_fn --> xgb_Booster
    
    xgb_train_fn --> xgb_iter_update
    xgb_train_fn --> xgb_iter_eval
    xgb_train_fn --> callbacks
    
    xgb_Booster --> XGBoosterCreate
    xgb_iter_update --> XGBoosterUpdateOneIter
    xgb_iter_update --> XGBoosterTrainOneIter
    xgb_iter_eval --> XGBoosterEvalOneIter
```

### xgb.train()

The primary low-level training interface that operates exclusively on `xgb.DMatrix` objects. Located at [R-package/R/xgb.train.R:113-234](), it provides:

- Direct control over training parameters via `params` argument.
- Support for custom objective and evaluation functions (`objective`, `custom_metric`).
- Evaluation monitoring through `evals` named list.
- Callback system for training control.

### xgboost()

A higher-level convenience function at [R-package/R/xgboost.R:7-67]() that accepts standard R data types like `data.frame` and `matrix`. It handles automatic conversion and objective selection based on the class of `y` [R-package/R/xgboost.R:111-125]().

### xgb.cv()

Cross-validation function at [R-package/R/xgb.cv.R:111-115]() that partitions data into folds and trains multiple boosters synchronously to return aggregated evaluation metrics.

**Sources:** [R-package/R/xgb.train.R:1-234](), [R-package/R/xgboost.R:1-125](), [R-package/R/xgb.cv.R:1-115](), [R-package/R/utils.R:70-135]()

---

## Data Matrix System

XGBoost's data representation in R centers around the `xgb.DMatrix` class, which wraps the C API's `DMatrixHandle`. For technical details on the R-C++ bridge and memory management, see [Core R Interface](#4.1).

### DMatrix Construction Pipeline

```mermaid
graph LR
    subgraph "R Input Types"
        matrix_R["matrix<br/>(numeric/integer/logical)"]
        df_R["data.frame<br/>(with factor support)"]
        dgC["dgCMatrix<br/>(CSC sparse)"]
        dgR["dgRMatrix<br/>(CSR sparse)"]
        file_path["Character path<br/>(.libsvm, .buffer)"]
    end
    
    subgraph "xgb.DMatrix Constructor"
        dispatch["Type dispatch<br/>typeof() check"]
        process_df[".process.df.for.dmatrix()<br/>Handle factors"]
    end
    
    subgraph "C++ Bridge Functions"
        XGDMatrixCreateFromMat["XGDMatrixCreateFromMat_R"]
        XGDMatrixCreateFromDF["XGDMatrixCreateFromDF_R"]
        XGDMatrixCreateFromCSC["XGDMatrixCreateFromCSC_R"]
        XGDMatrixCreateFromCSR["XGDMatrixCreateFromCSR_R"]
        XGDMatrixCreateFromURI["XGDMatrixCreateFromURI_R"]
    end
    
    subgraph "Array Interface"
        MakeArrayInterfaceFromRMat["MakeArrayInterfaceFromRMat()"]
        MakeArrayInterfaceFromRDataFrame["MakeArrayInterfaceFromRDataFrame()"]
        MakeJsonConfigForArray["MakeJsonConfigForArray()"]
    end
    
    subgraph "C API"
        XGDMatrixCreateFromCSREx["XGDMatrixCreateFromCSREx"]
        XGProxyDMatrixCreate["XGProxyDMatrixCreate"]
    end
    
    matrix_R --> dispatch
    df_R --> process_df
    dgC --> dispatch
    dgR --> dispatch
    file_path --> dispatch
    
    dispatch --> XGDMatrixCreateFromMat
    process_df --> XGDMatrixCreateFromDF
    dispatch --> XGDMatrixCreateFromCSC
    dispatch --> XGDMatrixCreateFromCSR
    dispatch --> XGDMatrixCreateFromURI
    
    XGDMatrixCreateFromMat --> MakeArrayInterfaceFromRMat
    XGDMatrixCreateFromDF --> MakeArrayInterfaceFromRDataFrame
    XGDMatrixCreateFromMat --> MakeJsonConfigForArray
    
    MakeArrayInterfaceFromRMat --> XGProxyDMatrixCreate
    XGDMatrixCreateFromCSC --> XGDMatrixCreateFromCSREx
    XGDMatrixCreateFromCSR --> XGDMatrixCreateFromCSREx
```

### xgb.DMatrix Constructor

The main constructor at [R-package/R/xgb.DMatrix.R:105-122]() dispatches based on input type:

| Input Type | Handler | C++ Function | Notes |
|------------|---------|--------------|-------|
| `character` | File path | `XGDMatrixCreateFromURI_R` [R-package/R/xgb.DMatrix.R:146]() | Supports URI strings |
| `matrix` | Dense array | `XGDMatrixCreateFromMat_R` [R-package/R/xgb.DMatrix.R:148-150]() | Uses array interface |
| `dgCMatrix` | CSC sparse | `XGDMatrixCreateFromCSC_R` [R-package/R/xgb.DMatrix.R:152-160]() | From `Matrix` package |
| `dgRMatrix` | CSR sparse | `XGDMatrixCreateFromCSR_R` [R-package/R/xgb.DMatrix.R:162-170]() | From `Matrix` package |

### xgb.QuantileDMatrix

Specialized constructor at [R-package/R/xgb.DMatrix.R:318-323]() that creates a pre-quantized DMatrix for the histogram method. This is more memory-efficient as it applies quantization during construction rather than as a separate step.

**Sources:** [R-package/R/xgb.DMatrix.R:1-323](), [R-package/src/xgboost_R.cc:109-213](), [R-package/src/xgboost_R.cc:444-547]()

---

## Model Objects and Prediction

### xgb.Booster Structure

The `xgb.Booster` object is an external pointer to the C++ Booster class, managed via R's garbage collector.

```mermaid
graph TB
    subgraph "xgb.Booster Object"
        ptr["ptr<br/>externalptr to C BoosterHandle"]
        class_attr["class = 'xgb.Booster'"]
        R_attrs["R attributes<br/>(not saved by xgb.save)"]
        params_attr["params - training parameters"]
        eval_log["evaluation_log - data.table"]
    end
    
    subgraph "Booster Attributes (saved)"
        xgb_attrs["XGBoost attributes<br/>(jsonifiable)"]
        accessed_via["Accessed via<br/>xgb.attr()<br/>xgb.attributes()"]
    end
    
    ptr --> class_attr
    ptr --> R_attrs
    R_attrs --> params_attr
    R_attrs --> eval_log
    
    ptr -.->|"stored in C++ Booster"| xgb_attrs
```

The booster handle is retrieved and validated using `xgb.get.handle()` [R-package/R/xgb.Booster.R:63-76](), which checks for null pointers via `XGCheckNullPtr_R` [R-package/R/xgb.Booster.R:58]().

### Prediction Interface

The `predict.xgb.Booster()` method [R-package/R/xgb.Booster.R:78-151]() provides various prediction modes including transformed values, raw margins, leaf indices, and feature contributions (SHAP). It internally calls `XGBoosterPredictFromDMatrix_R` [R-package/src/xgboost_R.cc:1190-1325]().

**Sources:** [R-package/R/xgb.Booster.R:1-151](), [R-package/src/xgboost_R.cc:1190-1325]()

---

## R-C Bridge Layer

The bridge between R and the C API is implemented in [R-package/src/xgboost_R.cc](), which provides `.Call()` entry points registered in [R-package/src/init.c:18-104]().

### Array Interface Conversion

Dense matrices and data frames are converted using a JSON-based array interface [R-package/src/xgboost_R.cc:109-213](). This avoids unnecessary data copies by sharing memory where possible.

Key conversions:
- R matrices use column-major order, specified as `linalg::Order::kF` [R-package/src/xgboost_R.cc:126]().
- Missing value handling: defaults to `R_NaInt` for integer arrays or `NaN` for reals [R-package/src/xgboost_R.cc:218-222]().

For more details on the .Call mechanism, see [Core R Interface](#4.1).

**Sources:** [R-package/src/xgboost_R.cc:1-213](), [R-package/src/init.c:18-104]()

---

## Parameter System

The R package uses `xgb.params()` [R-package/R/xgb.train.R:415-430]() to construct a named list of parameters. These are validated and normalized by `check.booster.params()` [R-package/R/utils.R:75-135](), which handles:
- Conversion of `.` to `_` in parameter names [R-package/R/utils.R:80]().
- Parsing of `monotone_constraints` and `interaction_constraints` [R-package/R/utils.R:106-125]().

For details on custom objective and metric integration, see [Training and Cross-Validation](#4.2).

**Sources:** [R-package/R/xgb.train.R:415-430](), [R-package/R/utils.R:75-135]()

---

## Callbacks and Training Control

Callbacks allow users to inject logic into the training loop. Built-in callbacks include:
- `xgb.cb.early.stop()`: Stops training if performance plateaus [R-package/R/xgb.train.R:71-79]().
- `xgb.cb.print.evaluation()`: Displays progress to the console [R-package/R/xgb.train.R:39-43]().
- `xgb.cb.save.model()`: Periodically saves the booster to disk [R-package/R/xgb.train.R:83-85]().

For more information on the callback lifecycle, see [Training and Cross-Validation](#4.2).

**Sources:** [R-package/R/xgb.train.R:39-85](), [R-package/R/NAMESPACE:38-44]()

---

# Page: Core R Interface

# Core R Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [R-package/R/callbacks.R](R-package/R/callbacks.R)
- [R-package/R/utils.R](R-package/R/utils.R)
- [R-package/R/xgb.Booster.R](R-package/R/xgb.Booster.R)
- [R-package/R/xgb.DMatrix.R](R-package/R/xgb.DMatrix.R)
- [R-package/R/xgb.DMatrix.save.R](R-package/R/xgb.DMatrix.save.R)
- [R-package/R/xgb.dump.R](R-package/R/xgb.dump.R)
- [R-package/R/xgb.load.R](R-package/R/xgb.load.R)
- [R-package/R/xgb.save.R](R-package/R/xgb.save.R)
- [R-package/R/xgb.save.raw.R](R-package/R/xgb.save.raw.R)
- [R-package/configure](R-package/configure)
- [R-package/configure.ac](R-package/configure.ac)
- [R-package/man/a-compatibility-note-for-saveRDS-save.Rd](R-package/man/a-compatibility-note-for-saveRDS-save.Rd)
- [R-package/man/agaricus.test.Rd](R-package/man/agaricus.test.Rd)
- [R-package/man/agaricus.train.Rd](R-package/man/agaricus.train.Rd)
- [R-package/man/getinfo.Rd](R-package/man/getinfo.Rd)
- [R-package/man/predict.xgb.Booster.Rd](R-package/man/predict.xgb.Booster.Rd)
- [R-package/man/xgb.DMatrix.Rd](R-package/man/xgb.DMatrix.Rd)
- [R-package/man/xgb.DMatrix.save.Rd](R-package/man/xgb.DMatrix.save.Rd)
- [R-package/man/xgb.attr.Rd](R-package/man/xgb.attr.Rd)
- [R-package/man/xgb.dump.Rd](R-package/man/xgb.dump.Rd)
- [R-package/man/xgb.load.Rd](R-package/man/xgb.load.Rd)
- [R-package/man/xgb.save.Rd](R-package/man/xgb.save.Rd)
- [R-package/man/xgb.save.raw.Rd](R-package/man/xgb.save.raw.Rd)
- [R-package/src/Makevars.in](R-package/src/Makevars.in)
- [R-package/src/Makevars.win.in](R-package/src/Makevars.win.in)
- [R-package/src/init.c](R-package/src/init.c)
- [R-package/src/xgboost_R.cc](R-package/src/xgboost_R.cc)
- [R-package/src/xgboost_R.h](R-package/src/xgboost_R.h)
- [R-package/tests/testthat/test_basic.R](R-package/tests/testthat/test_basic.R)
- [R-package/tests/testthat/test_callbacks.R](R-package/tests/testthat/test_callbacks.R)
- [R-package/tests/testthat/test_dmatrix.R](R-package/tests/testthat/test_dmatrix.R)
- [R-package/tests/testthat/test_helpers.R](R-package/tests/testthat/test_helpers.R)

</details>



The Core R Interface provides the foundation for interacting with XGBoost in R. This page describes the main components, functions, and workflows of the R package, focusing on the low-level API that directly interacts with XGBoost's core C++ implementation via the `.Call` mechanism.

## Overview of the R Interface Architecture

The XGBoost R package provides a complete interface to the XGBoost library. The architecture bridges the high-level R environment with the high-performance C++ core using a set of wrapper functions defined in `src/xgboost_R.cc`.

```mermaid
flowchart TD
    subgraph "R Interface (R-package/R/)"
        UserFriendly["xgboost() / predict()"]
        CoreR["xgb.train() / xgb.cv()"]
        DataHandling["xgb.DMatrix()"]
    end
    
    subgraph "R-C++ Bridge (R-package/src/)"
        RCall[".Call mechanism"]
        Wrapper["xgboost_R.cc / xgboost_R.h"]
    end
    
    subgraph "XGBoost C++ Core (src/)"
        CAPI["C API (c_api.o)"]
        Learner["Learner System"]
        Data["Data Structures (DMatrix)"]
    end
    
    UserFriendly --> CoreR
    CoreR --> DataHandling
    DataHandling --> RCall
    RCall --> Wrapper
    Wrapper --> CAPI
    CAPI --> Learner
    CAPI --> Data
```

Sources: [R-package/src/xgboost_R.cc:1-100](), [R-package/R/xgb.DMatrix.R:105-150](), [R-package/R/xgb.Booster.R:1-50]()

## Core Data Structures and Bridge Entities

The interface relies on two primary R classes that wrap C++ pointers using R's `externalptr` type.

```mermaid
classDiagram
    class xgb_DMatrix {
        <<R Class>>
        +handle: externalptr
        +dim()
        +getinfo()
        +setinfo()
    }
    
    class xgb_Booster {
        <<R Class>>
        +ptr: externalptr
        +params: list
        +predict()
    }

    class XGDMatrixCreateFromMat_R {
        <<C++ Export>>
        +mat: SEXP
        +missing: SEXP
        +n_threads: SEXP
    }

    class XGBoosterCreate_R {
        <<C++ Export>>
        +cachelist: SEXP
    }

    xgb_DMatrix ..> XGDMatrixCreateFromMat_R : calls via .Call
    xgb_Booster ..> XGBoosterCreate_R : calls via .Call
```

Sources: [R-package/R/xgb.DMatrix.R:148-150](), [R-package/R/xgb.Booster.R:63-76](), [R-package/src/xgboost_R.h:74-76]()

### xgb.DMatrix Creation

The `xgb.DMatrix` is the fundamental data structure for XGBoost training. In R, it is constructed from various sources:
- **Dense Matrices**: Handled by `XGDMatrixCreateFromMat_R` [R-package/src/xgboost_R.cc:414-434]().
- **Sparse Matrices (CSC/CSR)**: Handled by `XGDMatrixCreateFromCSC_R` and `XGDMatrixCreateFromCSR_R` [R-package/src/xgboost_R.h:87-111]().
- **Data Frames**: Handled by `XGDMatrixCreateFromDF_R`, which iterates through columns to create a columnar interface [R-package/src/xgboost_R.cc:436-464]().
- **External Files**: Handled by `XGDMatrixCreateFromURI_R` [R-package/src/xgboost_R.cc:397-412]().

The bridge logic converts R types (like `REALSXP` or `INTSXP`) into XGBoost's internal `ArrayInterface` format to minimize data copying [R-package/src/xgboost_R.cc:109-146]().

### xgb.Booster Management

The `xgb.Booster` object manages the lifecycle of the C++ `Learner` object.
- **Creation**: `XGBoosterCreate_R` initializes a new booster, optionally with a cache of DMatrices [R-package/src/xgboost_R.cc:631-645]().
- **Loading**: Models can be loaded from files (`XGBoosterLoadModel_R`) or raw memory buffers (`XGBoosterLoadModelFromRaw_R`) [R-package/R/xgb.Booster.R:15-41]().
- **Parameterization**: Parameters passed as an R list are sanitized (e.g., converting `.` to `_`) and then passed to the C++ core [R-package/R/utils.R:75-135]().

## Prediction Interface

The `predict` method for `xgb.Booster` is a complex dispatcher that interacts with the C++ `Predictor` system.

| Parameter | C++ Bridge Function | Description |
| :--- | :--- | :--- |
| `outputmargin` | `XGBoosterPredict_R` | Returns raw sum of predictions before transformation. |
| `predleaf` | `XGBoosterPredict_R` | Returns indices of leaves where instances fall. |
| `predcontrib` | `XGBoosterPredict_R` | Returns SHAP values for feature contributions. |
| `predinteraction` | `XGBoosterPredict_R` | Returns SHAP interaction values. |

The R implementation handles the shape of the returned data, ensuring that multi-class or multi-target outputs are correctly dimensioned as matrices or arrays in R [R-package/R/xgb.Booster.R:133-212]().

Sources: [R-package/R/xgb.Booster.R:78-313](), [R-package/src/xgboost_R.cc:740-833]()

## The R-C++ Bridge (.Call Mechanism)

The interface uses the R `.Call` API to invoke C++ functions. These functions are declared in `xgboost_R.h` and implemented in `xgboost_R.cc`.

### Memory Management and Safety
The bridge uses `R_UnwindProtect` to ensure that if an error occurs in the C++ layer (or during a callback to R), memory is correctly managed and R's state is preserved [R-package/src/xgboost_R.cc:42-83]().

### Data Flow Example: Setting DMatrix Info
When a user calls `setinfo(dmatrix, "label", labels)`, the following happens:
1. R checks the field name and validates the input type [R-package/R/xgb.DMatrix.R:383-430]().
2. `.Call(XGDMatrixSetInfo_R, handle, field, array)` is invoked.
3. The C++ wrapper `XGDMatrixSetInfo_R` converts the R vector into an `ArrayInterface` string [R-package/src/xgboost_R.cc:551-576]().
4. The C API function `XGDMatrixSetInfoFromInterface` is called to update the C++ `MetaInfo` structure.

Sources: [R-package/src/xgboost_R.cc:551-576](), [R-package/R/xgb.DMatrix.R:383-430]()

## Build System Integration

The R package build is controlled by `R-package/src/Makevars.in`. It defines the object files required for the shared library and handles platform-specific flags (e.g., OpenMP for Linux/macOS) [R-package/src/Makevars.in:43-150]().

- **CXX_STD**: Set to CXX17 [R-package/src/Makevars.in:6]().
- **Strict R Mode**: Enabled via `-DXGBOOST_STRICT_R_MODE=1` to ensure compliance with CRAN policies [R-package/src/Makevars.in:12]().
- **Amalgamation**: Includes `dmlc-minimum0.o` for core DMLC utilities [R-package/src/Makevars.in:150]().

Sources: [R-package/src/Makevars.in:1-151](), [R-package/configure.ac:1-126]()

---

# Page: Training and Cross-Validation

# Training and Cross-Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [R-package/NAMESPACE](R-package/NAMESPACE)
- [R-package/R/xgb.create.features.R](R-package/R/xgb.create.features.R)
- [R-package/R/xgb.cv.R](R-package/R/xgb.cv.R)
- [R-package/R/xgb.ggplot.R](R-package/R/xgb.ggplot.R)
- [R-package/R/xgb.importance.R](R-package/R/xgb.importance.R)
- [R-package/R/xgb.model.dt.tree.R](R-package/R/xgb.model.dt.tree.R)
- [R-package/R/xgb.plot.deepness.R](R-package/R/xgb.plot.deepness.R)
- [R-package/R/xgb.plot.importance.R](R-package/R/xgb.plot.importance.R)
- [R-package/R/xgb.plot.multi.trees.R](R-package/R/xgb.plot.multi.trees.R)
- [R-package/R/xgb.plot.shap.R](R-package/R/xgb.plot.shap.R)
- [R-package/R/xgb.plot.tree.R](R-package/R/xgb.plot.tree.R)
- [R-package/R/xgb.train.R](R-package/R/xgb.train.R)
- [R-package/R/xgboost.R](R-package/R/xgboost.R)
- [R-package/man/xgb.create.features.Rd](R-package/man/xgb.create.features.Rd)
- [R-package/man/xgb.cv.Rd](R-package/man/xgb.cv.Rd)
- [R-package/man/xgb.importance.Rd](R-package/man/xgb.importance.Rd)
- [R-package/man/xgb.model.dt.tree.Rd](R-package/man/xgb.model.dt.tree.Rd)
- [R-package/man/xgb.params.Rd](R-package/man/xgb.params.Rd)
- [R-package/man/xgb.plot.deepness.Rd](R-package/man/xgb.plot.deepness.Rd)
- [R-package/man/xgb.plot.importance.Rd](R-package/man/xgb.plot.importance.Rd)
- [R-package/man/xgb.plot.multi.trees.Rd](R-package/man/xgb.plot.multi.trees.Rd)
- [R-package/man/xgb.plot.shap.Rd](R-package/man/xgb.plot.shap.Rd)
- [R-package/man/xgb.plot.shap.summary.Rd](R-package/man/xgb.plot.shap.summary.Rd)
- [R-package/man/xgb.plot.tree.Rd](R-package/man/xgb.plot.tree.Rd)
- [R-package/man/xgb.train.Rd](R-package/man/xgb.train.Rd)
- [R-package/man/xgboost.Rd](R-package/man/xgboost.Rd)
- [R-package/tests/helper_scripts/generate_models.R](R-package/tests/helper_scripts/generate_models.R)
- [R-package/tests/testthat/test_custom_objective.R](R-package/tests/testthat/test_custom_objective.R)
- [R-package/tests/testthat/test_glm.R](R-package/tests/testthat/test_glm.R)
- [R-package/tests/testthat/test_interactions.R](R-package/tests/testthat/test_interactions.R)
- [R-package/tests/testthat/test_model_compatibility.R](R-package/tests/testthat/test_model_compatibility.R)
- [R-package/tests/testthat/test_monotone.R](R-package/tests/testthat/test_monotone.R)
- [R-package/tests/testthat/test_parameter_exposure.R](R-package/tests/testthat/test_parameter_exposure.R)
- [R-package/tests/testthat/test_poisson_regression.R](R-package/tests/testthat/test_poisson_regression.R)
- [R-package/tests/testthat/test_ranking.R](R-package/tests/testthat/test_ranking.R)
- [R-package/vignettes/xgboost_introduction.Rmd](R-package/vignettes/xgboost_introduction.Rmd)

</details>



This page documents the training and cross-validation interfaces in the R package, including `xgb.train()`, `xgb.cv()`, parameter management, callbacks, and custom objective/metric functions. These functions orchestrate the iterative boosting process and provide evaluation capabilities.

For data preparation before training, see [Core R Interface](#4.1). For model prediction after training, see [Core R Interface](#4.1). For high-level parameter documentation, see the parameter reference in `doc/parameter.rst`.

## Training Interface Architecture

The R package provides two primary training interfaces with different levels of abstraction:

Title: R Training Interface Flow
```mermaid
graph TB
    User["User Code"]
    
    subgraph "High-Level Interface"
        xgboost["xgboost()<br/>R-package/R/xgboost.R"]
        ProcessY["process.y.margin.and.objective()"]
        ProcessX["process.x.and.col.args()"]
    end
    
    subgraph "Core Training Interface"
        xgbTrain["xgb.train()<br/>R-package/R/xgb.train.R:237-412"]
        xgbCV["xgb.cv()<br/>R-package/R/xgb.cv.R:111-306"]
        xgbParams["xgb.params()<br/>R-package/R/xgb.train.R:415+"]
    end
    
    subgraph "Internal Operations"
        xgbBooster["xgb.Booster()<br/>Constructor"]
        xgbIterUpdate["xgb.iter.update()<br/>Update iteration"]
        xgbIterEval["xgb.iter.eval()<br/>Evaluate iteration"]
        Callbacks["Callback System<br/>.execute.cb.*"]
    end
    
    subgraph "C API Layer"
        XGBoosterCopy["XGBoosterCopyInfoFromDMatrix_R"]
        XGBoosterUpdate["XGBoosterUpdateOneIter_R"]
        XGBoosterEval["XGBoosterEvalOneIter_R"]
    end
    
    User --> xgboost
    User --> xgbTrain
    User --> xgbCV
    User --> xgbParams
    
    xgboost --> ProcessY
    xgboost --> ProcessX
    ProcessY --> xgbTrain
    ProcessX --> xgbTrain
    
    xgbParams --> xgbTrain
    xgbParams --> xgbCV
    
    xgbTrain --> xgbBooster
    xgbCV --> xgbBooster
    
    xgbTrain --> xgbIterUpdate
    xgbTrain --> xgbIterEval
    xgbTrain --> Callbacks
    
    xgbCV --> xgbIterUpdate
    xgbCV --> xgbIterEval
    xgbCV --> Callbacks
    
    xgbIterUpdate --> XGBoosterUpdate
    xgbIterEval --> XGBoosterEval
    xgbBooster --> XGBoosterCopy
```
Sources: [R-package/R/xgboost.R:7-67](), [R-package/R/xgb.train.R:1-17](), [R-package/R/xgb.train.R:237-412](), [R-package/R/xgb.cv.R:111-115]()

**Key Differences:**

| Feature | `xgboost()` | `xgb.train()` |
|---------|------------|---------------|
| Input data | R objects (data.frame, matrix) | `xgb.DMatrix` only |
| Objective inference | Automatic from `y` type | Manual specification |
| Evaluation sets | Single `eval_set` parameter | Multiple via `evals` list |
| Custom objectives | Not supported | Supported via `objective` parameter |
| Learning-to-rank | Not supported | Supported |
| Overhead | Higher (data conversion) | Lower (direct DMatrix) |

Sources: [R-package/R/xgboost.R:70-135](), [R-package/R/xgb.train.R:8-16](), [R-package/R/xgb.train.R:44-60]()

## Training with xgb.train()

### Function Signature

The `xgb.train()` function is the low-level interface recommended for developers [R-package/R/xgb.train.R:14-16](). It is defined at [R-package/R/xgb.train.R:237-241]():

```r
xgb.train(params = xgb.params(), data, nrounds, evals = list(),
          objective = NULL, custom_metric = NULL, verbose = 1, print_every_n = 1L,
          early_stopping_rounds = NULL, maximize = NULL,
          save_period = NULL, save_name = "xgboost.model",
          xgb_model = NULL, callbacks = list(), ...)
```

### Training Execution Flow

Title: xgb.train Execution Logic
```mermaid
graph TD
    Start["xgb.train() called"]
    
    CheckParams["check.booster.params()<br/>Validate parameters"]
    CheckObj["check.custom.obj()<br/>Process objective"]
    CheckEval["check.custom.eval()<br/>Process custom metric"]
    
    CreateBooster["xgb.Booster()<br/>Create/Load booster<br/>Line 311-317"]
    CopyInfo["XGBoosterCopyInfoFromDMatrix_R<br/>Copy DMatrix info<br/>Line 318-322"]
    
    SetupCallbacks["Setup Callbacks<br/>Lines 276-305"]
    CBEarlyStopping["xgb.cb.early.stop()"]
    CBPrintEval["xgb.cb.print.evaluation()"]
    CBEvalLog["xgb.cb.evaluation.log()"]
    CBSaveModel["xgb.cb.save.model()"]
    
    BeforeTraining[".execute.cb.before.training()<br/>Line 331-338"]
    
    IterLoop["For iteration in begin:end<br/>Line 343"]
    BeforeIter[".execute.cb.before.iter()<br/>Line 345-351"]
    
    Update["xgb.iter.update()<br/>Update booster<br/>Line 353-358"]
    Evaluate["xgb.iter.eval()<br/>Evaluate on evals<br/>Line 360-368"]
    
    AfterIter[".execute.cb.after.iter()<br/>Line 370-377"]
    CheckStop{"Should stop?<br/>Line 379"}
    
    AfterTraining[".execute.cb.after.training()<br/>Line 382-389"]
    
    SetAttrs["Set R attributes<br/>Lines 391-409"]
    Return["Return xgb.Booster"]
    
    Start --> CheckParams
    CheckParams --> CheckObj
    CheckObj --> CheckEval
    CheckEval --> CreateBooster
    CreateBooster --> CopyInfo
    CopyInfo --> SetupCallbacks
    
    SetupCallbacks --> CBEarlyStopping
    SetupCallbacks --> CBPrintEval
    SetupCallbacks --> CBEvalLog
    SetupCallbacks --> CBSaveModel
    
    CBEarlyStopping --> BeforeTraining
    CBPrintEval --> BeforeTraining
    CBEvalLog --> BeforeTraining
    CBSaveModel --> BeforeTraining
    
    BeforeTraining --> IterLoop
    IterLoop --> BeforeIter
    BeforeIter --> Update
    Update --> Evaluate
    Evaluate --> AfterIter
    AfterIter --> CheckStop
    
    CheckStop -->|Yes| AfterTraining
    CheckStop -->|No| IterLoop
    
    AfterTraining --> SetAttrs
    SetAttrs --> Return
```
Sources: [R-package/R/xgb.train.R:237-412]()

### Custom Objectives and Metrics

Custom functions allow extending XGBoost's learning task capabilities.

**Custom Objective Function Signature:**
Should return a list with `grad` and `hess` [R-package/R/xgb.train.R:44-50]().
```r
objective <- function(preds, dtrain) {
  # preds: current predictions (numeric vector or matrix)
  # dtrain: xgb.DMatrix object
  # Returns: list(grad = ..., hess = ...)
}
```

**Custom Metric Function Signature:**
Should return a list with `metric` (name) and `value` (scalar) [R-package/R/xgb.train.R:51-57]().
```r
custom_metric <- function(preds, dtrain) {
  # preds: current predictions
  # dtrain: xgb.DMatrix object
  # Returns: list(metric = "my_error", value = 0.5)
}
```
Sources: [R-package/R/xgb.train.R:44-60](), [R-package/man/xgb.train.Rd:54-71]()

## Cross-Validation with xgb.cv()

### CV Architecture

`xgb.cv` partitions the dataset into `nfold` subsamples and performs cross-validation [R-package/R/xgb.cv.R:11-13]().

Title: Cross-Validation System Flow
```mermaid
graph TB
    subgraph "Input"
        Data["xgb.DMatrix<br/>Full dataset"]
        Params["Parameters<br/>xgb.params()"]
    end
    
    subgraph "Fold Generation"
        GenFolds["generate.cv.folds()<br/>Line 165"]
        CheckStratified{"Stratified?"}
        CheckGroup{"Has group field?"}
        FoldsList["List of fold indices"]
    end
    
    subgraph "Booster Creation"
        CreateFolds["lapply over folds<br/>Line 205-223"]
        SliceDMatrix["xgb.slice.DMatrix()<br/>Split train/test"]
        CreateBst["xgb.Booster()<br/>Per-fold booster"]
        BstFolds["bst_folds list<br/>n boosters"]
    end
    
    subgraph "Synchronous CV Loop"
        IterLoop["For each iteration<br/>Line 242-278"]
        UpdateAll["Update all folds<br/>lapply Line 252-258"]
        EvalAll["Evaluate all folds<br/>lapply Line 259-265"]
        AggResults["simplify2array()<br/>Aggregate metrics<br/>Line 266"]
        Callbacks["Execute callbacks<br/>Lines 244-250, 268-276"]
    end
    
    subgraph "Output"
        CVResult["xgb.cv.synchronous<br/>Lines 295-304"]
        EvalLog["evaluation_log<br/>data.table"]
        Folds["folds list"]
        CVPredict["cv_predict$pred<br/>(if requested)"]
    end
    
    Data --> GenFolds
    Params --> GenFolds
    GenFolds --> CheckStratified
    CheckStratified --> CheckGroup
    CheckGroup --> FoldsList
    
    FoldsList --> CreateFolds
    Data --> CreateFolds
    CreateFolds --> SliceDMatrix
    SliceDMatrix --> CreateBst
    CreateBst --> BstFolds
    
    BstFolds --> IterLoop
    IterLoop --> UpdateAll
    UpdateAll --> EvalAll
    EvalAll --> AggResults
    AggResults --> Callbacks
    Callbacks --> IterLoop
    
    IterLoop --> CVResult
    CVResult --> EvalLog
    CVResult --> Folds
    CVResult --> CVPredict
```
Sources: [R-package/R/xgb.cv.R:111-306](), [R-package/man/xgb.cv.Rd:49-112]()

### Fold Generation and Stratification

Folds are generated based on the `stratified` and `folds` parameters [R-package/R/xgb.cv.R:139-166]().
- **Stratified**: Sampling is stratified by outcome labels. Enabled by default for classification objectives [R-package/R/xgb.cv.R:139-148]().
- **Group-based**: If the `group` field is present in the DMatrix, splitting is based on whole groups [R-package/R/xgb.cv.R:34-35]().
- **Manual Folds**: Users can provide pre-defined indices via the `folds` parameter [R-package/R/xgb.cv.R:38-44]().

Sources: [R-package/R/xgb.cv.R:26-44](), [R-package/R/xgb.cv.R:139-166]()

## Callback System

The callback system allows for modular extension of the training process, such as early stopping or periodic logging [R-package/R/xgb.train.R:89-92]().

### Callback Architecture

Title: R Callback Execution Points
```mermaid
graph LR
    subgraph "Callback Execution Points"
        BeforeTrain[".execute.cb.before.training()"]
        BeforeIter[".execute.cb.before.iter()"]
        AfterIter[".execute.cb.after.iter()"]
        AfterTrain[".execute.cb.after.training()"]
    end
    
    subgraph "Built-in Callbacks"
        EarlyStop["xgb.cb.early.stop()<br/>Stop on no improvement"]
        PrintEval["xgb.cb.print.evaluation()<br/>Print metrics"]
        EvalLog["xgb.cb.evaluation.log()<br/>Store metrics"]
        SaveModel["xgb.cb.save.model()<br/>Periodic saving"]
        CVPredict["xgb.cb.cv.predict()<br/>Save predictions"]
        ResetParams["xgb.cb.reset.parameters()<br/>Dynamic params"]
        GBLinearHist["xgb.cb.gblinear.history()<br/>Linear weights"]
    end
    
    BeforeTrain --> EarlyStop
    BeforeTrain --> EvalLog
    
    BeforeIter --> ResetParams
    
    AfterIter --> EarlyStop
    AfterIter --> PrintEval
    AfterIter --> EvalLog
    AfterIter --> SaveModel
    AfterIter --> CVPredict
    AfterIter --> GBLinearHist
    
    AfterTrain --> EvalLog
    AfterTrain --> EarlyStop
```
Sources: [R-package/R/xgb.train.R:276-305](), [R-package/R/xgb.cv.R:169-200](), [R-package/NAMESPACE:38-44]()

### Automatic Callback Registration

Callbacks are automatically added based on specific function arguments:
- `early_stopping_rounds`: Adds `xgb.cb.early.stop()` [R-package/R/xgb.train.R:71-77]().
- `verbose > 0`: Adds `xgb.cb.print.evaluation()` [R-package/R/xgb.train.R:63-64]().
- `evals`: Adds `xgb.cb.evaluation.log()` [R-package/R/xgb.train.R:34-37]().
- `save_period`: Adds `xgb.cb.save.model()` [R-package/R/xgb.train.R:83-84]().
- `prediction = TRUE` (CV only): Adds `xgb.cb.cv.predict()` [R-package/R/xgb.cv.R:12-13]().

Sources: [R-package/R/xgb.train.R:276-305](), [R-package/R/xgb.cv.R:169-200]()

## Parameter Validation and Management

### xgb.params()

The `xgb.params()` function provides a structured way to create the `params` list with documentation and type-checking support in R [R-package/R/xgb.train.R:20-28]().

### Internal Validation

Training functions perform initial checks before passing parameters to the C++ core:
- `check.booster.params()`: General parameter validation [R-package/R/xgb.train.R:243]().
- `check.custom.obj()`: Validates that `objective` is either a string or a function [R-package/R/xgb.train.R:245]().
- `check.custom.eval()`: Validates `custom_metric` and related early stopping parameters [R-package/R/xgb.train.R:248]().

Sources: [R-package/R/xgb.train.R:243-250](), [R-package/R/xgb.cv.R:127-137]()

## Model Analysis and Importance

Once trained, models can be analyzed using several utility functions:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `xgb.importance()` | Calculate feature importance (Gain, Cover, Frequency) | [R-package/R/xgb.importance.R:100-164]() |
| `xgb.model.dt.tree()` | Parse tree structure into a `data.table` | [R-package/R/xgb.model.dt.tree.R:68-185]() |
| `xgb.plot.tree()` | Visualize a single tree using GraphViz | [R-package/R/xgb.plot.tree.R:60-77]() |
| `xgb.plot.multi.trees()`| Project ensemble into a single collective tree | [R-package/R/xgb.plot.multi.trees.R:59-159]() |

Sources: [R-package/R/xgb.importance.R:20-35](), [R-package/R/xgb.model.dt.tree.R:19-35](), [R-package/R/xgb.plot.tree.R:6-17](), [R-package/R/xgb.plot.multi.trees.R:8-20]()

---

# Page: JVM Packages

# JVM Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [R-package/DESCRIPTION](R-package/DESCRIPTION)
- [include/xgboost/version_config.h](include/xgboost/version_config.h)
- [jvm-packages/README.md](jvm-packages/README.md)
- [jvm-packages/pom.xml](jvm-packages/pom.xml)
- [jvm-packages/xgboost4j-example/pom.xml](jvm-packages/xgboost4j-example/pom.xml)
- [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/flink/DistTrainWithFlink.scala](jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/flink/DistTrainWithFlink.scala)
- [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/spark/SparkMLlibPipeline.scala](jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/spark/SparkMLlibPipeline.scala)
- [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/spark/SparkTraining.scala](jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/spark/SparkTraining.scala)
- [jvm-packages/xgboost4j-example/src/test/scala/ml/dmlc/xgboost4j/java/example/flink/DistTrainWithFlinkExampleTest.scala](jvm-packages/xgboost4j-example/src/test/scala/ml/dmlc/xgboost4j/java/example/flink/DistTrainWithFlinkExampleTest.scala)
- [jvm-packages/xgboost4j-example/src/test/scala/ml/dmlc/xgboost4j/scala/example/flink/DistTrainWithFlinkSuite.scala](jvm-packages/xgboost4j-example/src/test/scala/ml/dmlc/xgboost4j/scala/example/flink/DistTrainWithFlinkSuite.scala)
- [jvm-packages/xgboost4j-example/src/test/scala/ml/dmlc/xgboost4j/scala/example/spark/SparkExamplesTest.scala](jvm-packages/xgboost4j-example/src/test/scala/ml/dmlc/xgboost4j/scala/example/spark/SparkExamplesTest.scala)
- [jvm-packages/xgboost4j-flink/pom.xml](jvm-packages/xgboost4j-flink/pom.xml)
- [jvm-packages/xgboost4j-spark-gpu/pom.xml](jvm-packages/xgboost4j-spark-gpu/pom.xml)
- [jvm-packages/xgboost4j-spark/pom.xml](jvm-packages/xgboost4j-spark/pom.xml)
- [jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostSuite.scala](jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostSuite.scala)
- [jvm-packages/xgboost4j/pom.xml](jvm-packages/xgboost4j/pom.xml)
- [python-package/xgboost/VERSION](python-package/xgboost/VERSION)

</details>



XGBoost JVM Packages provide Java, Scala, and other JVM language interfaces to XGBoost's core C++ implementation. These packages enable JVM developers to leverage XGBoost's powerful gradient boosting capabilities directly within JVM-based applications and frameworks. Additionally, they offer specialized integration with popular distributed computing frameworks such as Apache Spark and Apache Flink [jvm-packages/README.md:10-17]().

Sources: [jvm-packages/README.md:1-17](), [jvm-packages/pom.xml:1-42]()

## Package Structure

The XGBoost JVM ecosystem consists of several Maven modules, each serving a specific purpose within the distributed data processing landscape.

1.  **xgboost4j** - Core Java/Scala interface to XGBoost [jvm-packages/xgboost4j/pom.xml:11-14]().
2.  **xgboost4j-spark** - XGBoost integration with Apache Spark [jvm-packages/xgboost4j-spark/pom.xml:11-12]().
3.  **xgboost4j-flink** - XGBoost integration with Apache Flink [jvm-packages/xgboost4j-flink/pom.xml:12-14]().
4.  **xgboost4j-spark-gpu** - GPU-accelerated XGBoost for Spark [jvm-packages/xgboost4j-spark-gpu/pom.xml:11-15]().
5.  **xgboost4j-example** - Example applications using the above packages [jvm-packages/xgboost4j-example/pom.xml:11-14]().

### JVM Package Structure and Dependencies

```mermaid
graph TD
    Root["xgboost-jvm_2.12<br/>Root Maven project"] 
    XGB4J["xgboost4j_2.12<br/>Core Java/Scala interface"]
    XGB4JSpark["xgboost4j-spark_2.12<br/>Spark integration"]
    XGB4JFlink["xgboost4j-flink_2.12<br/>Flink integration"]
    XGB4JSparkGPU["xgboost4j-spark-gpu_2.12<br/>GPU-accelerated Spark"]
    XGB4JExample["xgboost4j-example_2.12<br/>Example applications"]
    
    Root --> XGB4J
    Root --> XGB4JSpark
    Root --> XGB4JFlink
    Root --> XGB4JSparkGPU
    Root --> XGB4JExample
    
    XGB4J --> XGB4JSpark
    XGB4J --> XGB4JFlink
    XGB4J --> XGB4JSparkGPU
    XGB4JSpark --> XGB4JExample
    XGB4JFlink --> XGB4JExample
    XGB4JSpark --> XGB4JSparkGPU
```

Sources: [jvm-packages/pom.xml:93-137](), [jvm-packages/xgboost4j/pom.xml:6-12](), [jvm-packages/xgboost4j-spark/pom.xml:6-12](), [jvm-packages/xgboost4j-flink/pom.xml:6-14](), [jvm-packages/xgboost4j-spark-gpu/pom.xml:6-12](), [jvm-packages/xgboost4j-example/pom.xml:6-14]()

## XGBoost4J Core

XGBoost4J is the foundational module that provides the core Java/Scala API for XGBoost. It serves as a bridge between the native C++ implementation and the JVM, using JNI (Java Native Interface) for communication.

### Architecture: Core C++ to JVM Integration

```mermaid
graph TD
    subgraph "Native Layer"
        CoreCPP["XGBoost C++ Core"]
        CAPI["C API"]
    end
    
    subgraph "JNI Bridge"
        JNI["JNI Layer<br/>create_jni.py"]
    end
    
    subgraph "Java Layer"
        JavaAPI["Java Native Methods"]
        ScalaAPI["Scala API Wrappers"]
    end
    
    CoreCPP --> CAPI
    CAPI --> JNI
    JNI --> JavaAPI
    JavaAPI --> ScalaAPI
```

The XGBoost4J module manages native library lifecycle and provides the essential `Booster` and `DMatrix` abstractions to the JVM [jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostSuite.scala:24-24](). It uses `create_jni.py` during the `generate-sources` phase to produce the necessary native bindings [jvm-packages/xgboost4j/pom.xml:83-115]().

For details on Maven structure and JNI generation, see [Build and Module Architecture](#5.1).

Sources: [jvm-packages/xgboost4j/pom.xml:16-115](), [jvm-packages/pom.xml:104-105]()

## Spark and Flink Integration

The JVM ecosystem provides high-level wrappers for distributed processing frameworks, allowing XGBoost to run as a stage in a larger data pipeline.

### XGBoost Framework Integration Architecture

```mermaid
graph TD
    subgraph "Framework Adapters"
        XGB4JSpark["xgboost4j-spark<br/>ml.dmlc.xgboost4j.scala.spark"]
        XGB4JFlink["xgboost4j-flink<br/>ml.dmlc.xgboost4j.java.flink"]
    end
    
    subgraph "Distributed Engines"
        Spark["Apache Spark<br/>RDD/DataFrame"]
        Flink["Apache Flink<br/>DataSet"]
    end
    
    XGB4JSpark -- "wraps" --> Spark
    XGB4JFlink -- "wraps" --> Flink
    
    XGB4JSpark -- "uses" --> XGB4J["xgboost4j core"]
    XGB4JFlink -- "uses" --> XGB4J
```

*   **Spark Integration**: Provides `XGBoostClassifier` and `XGBoostRegressor` compatible with Spark MLlib [jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostSuite.scala:112-114](). It supports advanced features like stage-level scheduling for GPU resources [jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostSuite.scala:31-79]().
*   **Flink Integration**: Enables training on Flink `DataSet` and inference via `XGBoostModel` [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/flink/DistTrainWithFlink.scala:27-27]().

For details on shading, GPU support, and distributed training, see [Spark and Flink Integration](#5.2).

Sources: [jvm-packages/xgboost4j-spark/pom.xml:58-82](), [jvm-packages/xgboost4j-flink/pom.xml:42-63](), [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/flink/DistTrainWithFlink.scala:89-90]()

## Build Profiles and Configuration

The JVM build is highly configurable via Maven profiles to support different environments (CPU vs GPU) and release stages [jvm-packages/pom.xml:96-121]().

| Profile | Description | Key Properties |
|---------|-------------|----------------|
| `default` | Standard CPU build | `use.cuda=OFF` [jvm-packages/pom.xml:97-109]() |
| `gpu` | CUDA-enabled build | `use.cuda=ON` [jvm-packages/pom.xml:111-121]() |
| `release` | Production deployment | Native jar packaging [jvm-packages/pom.xml:139-160]() |

Sources: [jvm-packages/pom.xml:43-68](), [jvm-packages/pom.xml:96-140]()

## Version Information

The current version of XGBoost JVM packages is `3.3.0-SNAPSHOT`, which tracks the core XGBoost development version [jvm-packages/pom.xml:9](), [include/xgboost/version_config.h:7-9]().

Sources: [jvm-packages/pom.xml:9](), [include/xgboost/version_config.h:7-9](), [python-package/xgboost/VERSION:1]()

---

# Page: Build and Module Architecture

# Build and Module Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [R-package/DESCRIPTION](R-package/DESCRIPTION)
- [dev/prepare_jvm_release.py](dev/prepare_jvm_release.py)
- [include/xgboost/version_config.h](include/xgboost/version_config.h)
- [jvm-packages/checkstyle-suppressions.xml](jvm-packages/checkstyle-suppressions.xml)
- [jvm-packages/create_jni.py](jvm-packages/create_jni.py)
- [jvm-packages/pom.xml](jvm-packages/pom.xml)
- [jvm-packages/xgboost4j-example/pom.xml](jvm-packages/xgboost4j-example/pom.xml)
- [jvm-packages/xgboost4j-flink/pom.xml](jvm-packages/xgboost4j-flink/pom.xml)
- [jvm-packages/xgboost4j-spark-gpu/pom.xml](jvm-packages/xgboost4j-spark-gpu/pom.xml)
- [jvm-packages/xgboost4j-spark/pom.xml](jvm-packages/xgboost4j-spark/pom.xml)
- [jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/EvalError.scala](jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/EvalError.scala)
- [jvm-packages/xgboost4j/pom.xml](jvm-packages/xgboost4j/pom.xml)
- [jvm-packages/xgboost4j/src/main/java/ml/dmlc/xgboost4j/java/Booster.java](jvm-packages/xgboost4j/src/main/java/ml/dmlc/xgboost4j/java/Booster.java)
- [jvm-packages/xgboost4j/src/main/java/ml/dmlc/xgboost4j/java/DMatrix.java](jvm-packages/xgboost4j/src/main/java/ml/dmlc/xgboost4j/java/DMatrix.java)
- [jvm-packages/xgboost4j/src/main/java/ml/dmlc/xgboost4j/java/XGBoost.java](jvm-packages/xgboost4j/src/main/java/ml/dmlc/xgboost4j/java/XGBoost.java)
- [jvm-packages/xgboost4j/src/main/java/ml/dmlc/xgboost4j/java/XGBoostJNI.java](jvm-packages/xgboost4j/src/main/java/ml/dmlc/xgboost4j/java/XGBoostJNI.java)
- [jvm-packages/xgboost4j/src/main/scala/ml/dmlc/xgboost4j/scala/Booster.scala](jvm-packages/xgboost4j/src/main/scala/ml/dmlc/xgboost4j/scala/Booster.scala)
- [jvm-packages/xgboost4j/src/main/scala/ml/dmlc/xgboost4j/scala/DMatrix.scala](jvm-packages/xgboost4j/src/main/scala/ml/dmlc/xgboost4j/scala/DMatrix.scala)
- [jvm-packages/xgboost4j/src/main/scala/ml/dmlc/xgboost4j/scala/EvalTrait.scala](jvm-packages/xgboost4j/src/main/scala/ml/dmlc/xgboost4j/scala/EvalTrait.scala)
- [jvm-packages/xgboost4j/src/main/scala/ml/dmlc/xgboost4j/scala/ObjectiveTrait.scala](jvm-packages/xgboost4j/src/main/scala/ml/dmlc/xgboost4j/scala/ObjectiveTrait.scala)
- [jvm-packages/xgboost4j/src/main/scala/ml/dmlc/xgboost4j/scala/XGBoost.scala](jvm-packages/xgboost4j/src/main/scala/ml/dmlc/xgboost4j/scala/XGBoost.scala)
- [jvm-packages/xgboost4j/src/native/xgboost4j.cpp](jvm-packages/xgboost4j/src/native/xgboost4j.cpp)
- [jvm-packages/xgboost4j/src/native/xgboost4j.h](jvm-packages/xgboost4j/src/native/xgboost4j.h)
- [jvm-packages/xgboost4j/src/test/java/ml/dmlc/xgboost4j/java/BoosterImplTest.java](jvm-packages/xgboost4j/src/test/java/ml/dmlc/xgboost4j/java/BoosterImplTest.java)
- [jvm-packages/xgboost4j/src/test/java/ml/dmlc/xgboost4j/java/DMatrixTest.java](jvm-packages/xgboost4j/src/test/java/ml/dmlc/xgboost4j/java/DMatrixTest.java)
- [jvm-packages/xgboost4j/src/test/scala/ml/dmlc/xgboost4j/scala/DMatrixSuite.scala](jvm-packages/xgboost4j/src/test/scala/ml/dmlc/xgboost4j/scala/DMatrixSuite.scala)
- [jvm-packages/xgboost4j/src/test/scala/ml/dmlc/xgboost4j/scala/ScalaBoosterImplSuite.scala](jvm-packages/xgboost4j/src/test/scala/ml/dmlc/xgboost4j/scala/ScalaBoosterImplSuite.scala)
- [ops/script/change_scala_version.py](ops/script/change_scala_version.py)
- [python-package/xgboost/VERSION](python-package/xgboost/VERSION)

</details>



The XGBoost JVM packages use a multi-module Maven build system that coordinates compilation of native C++ code via JNI with Java/Scala code compilation and packaging. The build system supports multiple profiles for different deployment scenarios (CPU-only, GPU-enabled, release) and manages cross-platform native library distribution.

For information about runtime integration with Apache Spark and Flink, see [Spark and Flink Integration](#5.2).

## Maven Project Structure

The JVM packages are organized as a multi-module Maven project with a parent POM that defines common configuration and build profiles.

### Parent POM Configuration

The parent POM [jvm-packages/pom.xml:1-42]() defines:
- Group ID: `ml.dmlc` [jvm-packages/pom.xml:7-7]()
- Artifact ID: `xgboost-jvm_2.12` [jvm-packages/pom.xml:8-8]()
- Version: `3.3.0-SNAPSHOT` [jvm-packages/pom.xml:9-9]()
- Packaging: `pom` (multi-module project) [jvm-packages/pom.xml:10-10]()

Key properties configured at the parent level [jvm-packages/pom.xml:43-85]():

| Property | Value | Purpose |
|----------|-------|---------|
| `scala.version` | 2.12.18 | Scala compiler version [jvm-packages/pom.xml:53-53]() |
| `scala.binary.version` | 2.12 | Scala binary compatibility version [jvm-packages/pom.xml:54-54]() |
| `spark.version` | 3.5.3 | Apache Spark version (default profile) [jvm-packages/pom.xml:50-50]() |
| `spark.version.gpu` | 3.5.1 | Apache Spark version (GPU profile) [jvm-packages/pom.xml:51-51]() |
| `flink.version` | 1.20.0 | Apache Flink version [jvm-packages/pom.xml:48-48]() |
| `hadoop.version` | 3.4.1 | Apache Hadoop version [jvm-packages/pom.xml:55-55]() |
| `use.cuda` | OFF | Enable CUDA support [jvm-packages/pom.xml:58-58]() |
| `use.openmp` | ON | Enable OpenMP parallelization [jvm-packages/pom.xml:59-59]() |
| `use.debug` | OFF | Enable debug symbols [jvm-packages/pom.xml:60-60]() |
| `plugin.rmm` | OFF | Enable RAPIDS Memory Manager [jvm-packages/pom.xml:62-62]() |
| `skip.native.build` | false | Skip native library compilation [jvm-packages/pom.xml:68-68]() |

Sources: [jvm-packages/pom.xml:1-85]()

### Module Dependency Structure

The JVM ecosystem consists of a core library with specialized extensions for distributed big data frameworks.

```mermaid
graph TD
    ParentPOM["xgboost-jvm_2.12<br/>Parent POM<br/>jvm-packages/pom.xml"]
    
    XGBoost4J["xgboost4j_2.12<br/>Core Java/Scala API<br/>jvm-packages/xgboost4j/"]
    XGBoost4JSpark["xgboost4j-spark_2.12<br/>Spark Integration<br/>jvm-packages/xgboost4j-spark/"]
    XGBoost4JFlink["xgboost4j-flink_2.12<br/>Flink Integration<br/>jvm-packages/xgboost4j-flink/"]
    XGBoost4JSparkGPU["xgboost4j-spark-gpu_2.12<br/>Spark GPU Support<br/>jvm-packages/xgboost4j-spark-gpu/"]
    XGBoost4JExample["xgboost4j-example_2.12<br/>Example Code<br/>jvm-packages/xgboost4j-example/"]
    
    ParentPOM --> XGBoost4J
    ParentPOM --> XGBoost4JSpark
    ParentPOM --> XGBoost4JFlink
    ParentPOM --> XGBoost4JSparkGPU
    ParentPOM --> XGBoost4JExample
    
    XGBoost4JSpark --> XGBoost4J
    XGBoost4JFlink --> XGBoost4J
    XGBoost4JSparkGPU --> XGBoost4JSpark
    XGBoost4JSparkGPU --> XGBoost4J
    XGBoost4JExample --> XGBoost4JSpark
    XGBoost4JExample --> XGBoost4JFlink
```

Sources: [jvm-packages/pom.xml:103-108](), [jvm-packages/xgboost4j-spark/pom.xml:59-63](), [jvm-packages/xgboost4j-flink/pom.xml:43-47](), [jvm-packages/xgboost4j-spark-gpu/pom.xml:93-108](), [jvm-packages/xgboost4j-example/pom.xml:27-42]()

## Module Overview

### xgboost4j_2.12 (Core Module)

The core module [jvm-packages/xgboost4j/pom.xml:1-149]() provides:
- Java/Scala API classes (`DMatrix`, `Booster`, `XGBoost`)
- JNI wrapper (`XGBoostJNI`) for C API interaction [jvm-packages/xgboost4j/src/main/java/ml/dmlc/xgboost4j/java/XGBoostJNI.java]()
- Native library packaging for multiple platforms [jvm-packages/xgboost4j/pom.xml:135-146]()
- Base functionality for all other JVM modules

Key dependencies [jvm-packages/xgboost4j/pom.xml:16-62]():
- `scala-library` (2.12.18): Scala runtime [jvm-packages/xgboost4j/pom.xml:23-26]()
- `scala-collection-compat`: Cross-version collection compatibility [jvm-packages/xgboost4j/pom.xml:27-31]()
- `hadoop-hdfs`, `hadoop-common` (provided): HDFS support [jvm-packages/xgboost4j/pom.xml:33-44]()

### xgboost4j-spark_2.12

Spark integration module [jvm-packages/xgboost4j-spark/pom.xml:1-83]() provides:
- Spark ML pipeline integration
- Distributed training coordination
- DataFrame-based API

Dependencies [jvm-packages/xgboost4j-spark/pom.xml:58-82]():
- `xgboost4j_2.12`: Core functionality [jvm-packages/xgboost4j-spark/pom.xml:59-63]()
- `spark-core`, `spark-sql`, `spark-mllib` (provided): Spark framework [jvm-packages/xgboost4j-spark/pom.xml:64-81]()

Build configuration:
- Uses `maven-shade-plugin` to create a shaded JAR [jvm-packages/xgboost4j-spark/pom.xml:23-43]()
- Includes `xgboost4j_2.12` in the final artifact [jvm-packages/xgboost4j-spark/pom.xml:29-33]()

### xgboost4j-flink_2.12

Flink integration module [jvm-packages/xgboost4j-flink/pom.xml:1-66]() provides:
- Flink ML integration
- Batch and streaming support

Dependencies [jvm-packages/xgboost4j-flink/pom.xml:42-63]():
- `xgboost4j_2.12`: Core functionality [jvm-packages/xgboost4j-flink/pom.xml:43-47]()
- `flink-clients` (1.20.0): Flink framework [jvm-packages/xgboost4j-flink/pom.xml:48-52]()
- `flink-ml-servable-core` (2.2.0): Flink ML API [jvm-packages/xgboost4j-flink/pom.xml:53-57]()

### xgboost4j-spark-gpu_2.12

GPU-accelerated Spark module [jvm-packages/xgboost4j-spark-gpu/pom.xml:1-148]() provides:
- RAPIDS Spark integration
- GPU-accelerated training and inference
- Compatibility with NVIDIA Spark Rapids

Dependencies [jvm-packages/xgboost4j-spark-gpu/pom.xml:92-147]():
- `xgboost4j_2.12`: Core functionality (with CUDA enabled) [jvm-packages/xgboost4j-spark-gpu/pom.xml:93-97]()
- `xgboost4j-spark_2.12`: Base Spark integration [jvm-packages/xgboost4j-spark-gpu/pom.xml:98-108]()
- `rapids-4-spark_2.12` (provided): RAPIDS Spark plugin [jvm-packages/xgboost4j-spark-gpu/pom.xml:128-133]()
- Spark 3.5.1 (GPU-compatible version) [jvm-packages/xgboost4j-spark-gpu/pom.xml:110-126]()

Build configuration:
- Shades both `xgboost4j` and `xgboost4j-spark` [jvm-packages/xgboost4j-spark-gpu/pom.xml:68-89]()
- Uses CUDA classifier for RAPIDS dependencies [jvm-packages/xgboost4j-spark-gpu/pom.xml:131]()

Sources: [jvm-packages/xgboost4j/pom.xml:1-149](), [jvm-packages/xgboost4j-spark/pom.xml:1-83](), [jvm-packages/xgboost4j-flink/pom.xml:1-66](), [jvm-packages/xgboost4j-spark-gpu/pom.xml:1-148](), [jvm-packages/xgboost4j-example/pom.xml:1-50]()

## JNI Generation and Native Build

The core module builds native libraries through a Python-based build script that invokes CMake and compiles C++ code with JNI bindings.

### Native Build Process

The following diagram bridges the Maven build lifecycle with the underlying native compilation script.

```mermaid
flowchart TD
    MavenGenerate["Maven Phase:<br/>generate-sources"]
    ExecPlugin["exec-maven-plugin<br/>jvm-packages/xgboost4j/pom.xml:82"]
    PyScript["create_jni.py<br/>jvm-packages/create_jni.py"]
    
    CMakeConfig["native_build()<br/>jvm-packages/create_jni.py:70"]
    CppCompile["cmake --build .<br/>jvm-packages/create_jni.py:138"]
    LibCreate["Native Library Creation<br/>xgboost4j.cpp"]
    
    LibCopy["cp libxgboost4j.so<br/>jvm-packages/create_jni.py:160"]
    
    MavenCompile["Maven Phase:<br/>compile"]
    JavaScalaCompile["Java/Scala Compilation"]
    ResourceFilter["maven-resources-plugin<br/>jvm-packages/xgboost4j/pom.xml:135"]
    JarPackage["JAR Packaging<br/>Native libs embedded"]
    
    MavenGenerate --> ExecPlugin
    ExecPlugin --> PyScript
    PyScript --> CMakeConfig
    CMakeConfig --> CppCompile
    CppCompile --> LibCreate
    LibCreate --> LibCopy
    
    MavenCompile --> JavaScalaCompile
    JavaScalaCompile --> ResourceFilter
    LibCopy --> ResourceFilter
    ResourceFilter --> JarPackage
```

The native build is triggered by `exec-maven-plugin` in the `xgboost4j` module [jvm-packages/xgboost4j/pom.xml:82-115](). The JNI entry point is defined in [jvm-packages/xgboost4j/src/native/xgboost4j.cpp:63]().

### Build Configuration Options

The `create_jni.py` script accepts properties that control native compilation [jvm-packages/create_jni.py:188-197]():

| Property | Maven Property | Purpose |
|----------|---------------|---------|
| `--log-capi-invocation` | `log.capi.invocation` | Enable C API call logging for debugging [jvm-packages/create_jni.py:93-94]() |
| `--use-cuda` | `use.cuda` | Compile with CUDA GPU support [jvm-packages/create_jni.py:96-99]() |
| `--use-openmp` | `use.openmp` | Enable OpenMP multi-threading [jvm-packages/create_jni.py:71-71]() |
| `--use-debug` | `use.debug` | Include debug symbols in native library [jvm-packages/create_jni.py:76-77]() |
| `--use-nvtx` | `use.nvtx` | Enable NVIDIA Tools Extension for profiling [jvm-packages/create_jni.py:78-78]() |
| `--plugin-rmm` | `plugin.rmm` | Enable RAPIDS Memory Manager plugin [jvm-packages/create_jni.py:79-79]() |

The native build can be skipped with `-Dskip.native.build=true` [jvm-packages/xgboost4j/pom.xml:111-111]().

### Native Library Packaging

Native libraries are packaged into the JAR under platform-specific paths [jvm-packages/create_jni.py:141-160]():

```
xgboost4j/src/main/resources/lib/
  linux/aarch64/libxgboost4j.so
  linux/x86_64/libxgboost4j.so
  windows/x86_64/xgboost4j.dll
  macos/aarch64/libxgboost4j.dylib
  macos/x86_64/libxgboost4j.dylib
```

The `maven-resources-plugin` prevents binary corruption during filtering [jvm-packages/xgboost4j/pom.xml:135-146]():

```xml
<nonFilteredFileExtensions>
    <nonFilteredFileExtension>dll</nonFilteredFileExtension>
    <nonFilteredFileExtension>dylib</nonFilteredFileExtension>
    <nonFilteredFileExtension>so</nonFilteredFileExtension>
</nonFilteredFileExtensions>
```

Sources: [jvm-packages/xgboost4j/pom.xml:82-146](), [jvm-packages/create_jni.py:70-160]()

## Build Profiles

The parent POM defines multiple build profiles for different scenarios [jvm-packages/pom.xml:96-252]().

### Default Profile

Active by default [jvm-packages/pom.xml:97-109]():
- Modules: `xgboost4j`, `xgboost4j-example`, `xgboost4j-spark`, `xgboost4j-flink`
- Builds CPU-only native libraries (`use.cuda=OFF`)

### GPU Profile

Enables CUDA support [jvm-packages/pom.xml:111-121]():
- Modules: `xgboost4j`, `xgboost4j-spark`, `xgboost4j-spark-gpu`
- Sets `use.cuda=ON` [jvm-packages/pom.xml:114-114]()

### Docs Profile

Used for documentation generation [jvm-packages/pom.xml:123-137]():
- Skips native build and tests [jvm-packages/pom.xml:127-129]()
- Includes all modules for API doc aggregation

### Release Profile

Configures artifact signing and deployment [jvm-packages/pom.xml:139-217]():
- Uses `maven-jar-plugin` to create empty Javadoc JARs [jvm-packages/pom.xml:143-160]()
- Uses `maven-release-plugin` for versioning [jvm-packages/pom.xml:161-171]()
- Configures `central-publishing-maven-plugin` for Maven Central deployment [jvm-packages/pom.xml:199-207]()

Sources: [jvm-packages/pom.xml:96-252]()

## Core JVM Entities

The relationship between high-level JVM classes and the underlying C++ implementation via JNI is critical for data flow.

```mermaid
classDiagram
    class XGBoostJNI {
        <<Utility>>
        +XGBoosterCreate()
        +XGBoosterLoadModel()
        +XGBoosterPredict()
        +XGDataIterNext()
    }
    class Booster {
        -long handle
        +predict(DMatrix)
        +saveModel(String)
        +inplace_predict(float[])
    }
    class DMatrix {
        -long handle
        +getLabel()
        +setLabel()
    }
    class XGBoost {
        <<Static>>
        +train(DMatrix, Map, int)
        +loadModel(String)
    }

    Booster ..> XGBoostJNI : calls
    DMatrix ..> XGBoostJNI : calls
    XGBoost ..> Booster : creates
    XGBoost ..> XGBoostJNI : calls
```

### Key Implementation Details

- **Booster**: Manages the native booster handle and provides methods for training and prediction [jvm-packages/xgboost4j/src/main/java/ml/dmlc/xgboost4j/java/Booster.java:36-40](). It supports `inplace_predict` to avoid `DMatrix` creation overhead [jvm-packages/xgboost4j/src/main/java/ml/dmlc/xgboost4j/java/Booster.java:44-58]().
- **DMatrix**: Encapsulates the native data structure used for training and inference [jvm-packages/xgboost4j/src/main/java/ml/dmlc/xgboost4j/java/DMatrix.java]().
- **XGBoostJNI**: The low-level bridge that invokes functions in `libxgboost4j.so` [jvm-packages/xgboost4j/src/main/java/ml/dmlc/xgboost4j/java/XGBoostJNI.java]().
- **Callback Data Iteration**: The JNI layer implements a callback mechanism `XGBoost4jCallbackDataIterNext` to stream data from JVM iterators into the native library [jvm-packages/xgboost4j/src/native/xgboost4j.cpp:73-196]().

Sources: [jvm-packages/xgboost4j/src/main/java/ml/dmlc/xgboost4j/java/Booster.java:36-101](), [jvm-packages/xgboost4j/src/native/xgboost4j.cpp:73-196](), [jvm-packages/xgboost4j/src/test/java/ml/dmlc/xgboost4j/java/BoosterImplTest.java:110-156]()

---

# Page: Spark and Flink Integration

# Spark and Flink Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [R-package/bootstrap.R](R-package/bootstrap.R)
- [doc/install.rst](doc/install.rst)
- [doc/jvm/api.rst](doc/jvm/api.rst)
- [doc/jvm/index.rst](doc/jvm/index.rst)
- [doc/jvm/xgboost4j_spark_gpu_tutorial.rst](doc/jvm/xgboost4j_spark_gpu_tutorial.rst)
- [doc/jvm/xgboost4j_spark_tutorial.rst](doc/jvm/xgboost4j_spark_tutorial.rst)
- [doc/jvm/xgboost_spark_migration.rst](doc/jvm/xgboost_spark_migration.rst)
- [jvm-packages/xgboost4j-example/src/main/java/ml/dmlc/xgboost4j/java/example/PredictLeafIndices.java](jvm-packages/xgboost4j-example/src/main/java/ml/dmlc/xgboost4j/java/example/PredictLeafIndices.java)
- [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/BasicWalkThrough.scala](jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/BasicWalkThrough.scala)
- [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/BoostFromPrediction.scala](jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/BoostFromPrediction.scala)
- [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/CrossValidation.scala](jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/CrossValidation.scala)
- [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/CustomObjective.scala](jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/CustomObjective.scala)
- [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/GeneralizedLinearModel.scala](jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/GeneralizedLinearModel.scala)
- [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/PredictFirstNTree.scala](jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/PredictFirstNTree.scala)
- [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/PredictLeafIndices.scala](jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/PredictLeafIndices.scala)
- [jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/util/CustomEval.scala](jvm-packages/xgboost4j-example/src/main/scala/ml/dmlc/xgboost4j/scala/example/util/CustomEval.scala)
- [jvm-packages/xgboost4j-spark-gpu/src/main/java/ml/dmlc/xgboost4j/java/ExtMemQuantileDMatrix.java](jvm-packages/xgboost4j-spark-gpu/src/main/java/ml/dmlc/xgboost4j/java/ExtMemQuantileDMatrix.java)
- [jvm-packages/xgboost4j-spark-gpu/src/main/scala/ml/dmlc/xgboost4j/scala/ExtMemQuantileDMatrix.scala](jvm-packages/xgboost4j-spark-gpu/src/main/scala/ml/dmlc/xgboost4j/scala/ExtMemQuantileDMatrix.scala)
- [jvm-packages/xgboost4j-spark-gpu/src/main/scala/ml/dmlc/xgboost4j/scala/spark/GpuXGBoostPlugin.scala](jvm-packages/xgboost4j-spark-gpu/src/main/scala/ml/dmlc/xgboost4j/scala/spark/GpuXGBoostPlugin.scala)
- [jvm-packages/xgboost4j-spark-gpu/src/test/scala/ml/dmlc/xgboost4j/scala/spark/GpuXGBoostPluginSuite.scala](jvm-packages/xgboost4j-spark-gpu/src/test/scala/ml/dmlc/xgboost4j/scala/spark/GpuXGBoostPluginSuite.scala)
- [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoost.scala](jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoost.scala)
- [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostClassifier.scala](jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostClassifier.scala)
- [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostEstimator.scala](jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostEstimator.scala)
- [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostRegressor.scala](jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostRegressor.scala)
- [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/params/GeneralParams.scala](jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/params/GeneralParams.scala)
- [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/params/LearningTaskParams.scala](jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/params/LearningTaskParams.scala)
- [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/params/ParamMapConversion.scala](jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/params/ParamMapConversion.scala)
- [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/params/TreeBoosterParams.scala](jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/params/TreeBoosterParams.scala)
- [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/params/XGBoostParams.scala](jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/params/XGBoostParams.scala)
- [jvm-packages/xgboost4j-spark/src/main/scala/org/apache/spark/ml/xgboost/SparkUtils.scala](jvm-packages/xgboost4j-spark/src/main/scala/org/apache/spark/ml/xgboost/SparkUtils.scala)
- [jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/PerTest.scala](jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/PerTest.scala)
- [jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostClassifierSuite.scala](jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostClassifierSuite.scala)
- [jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostEstimatorSuite.scala](jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostEstimatorSuite.scala)
- [jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostParamsSuite.scala](jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostParamsSuite.scala)
- [jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostRegressorSuite.scala](jvm-packages/xgboost4j-spark/src/test/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostRegressorSuite.scala)

</details>



## Purpose and Scope

This page documents XGBoost's integration with Apache Spark and Apache Flink, covering the implementation details of distributed training, GPU support via RAPIDS, stage-level scheduling, and shading strategies. These integrations enable high-performance gradient boosting on large-scale distributed datasets.

For JVM build mechanics and JNI details, see [Build and Module Architecture](#5.1).

## Overview

XGBoost provides specialized integrations for big data frameworks:

- **xgboost4j-spark**: Integration with Apache Spark MLlib, supporting `Estimator` and `Model` abstractions.
- **xgboost4j-flink**: Integration with Apache Flink (currently under construction [doc/jvm/index.rst:43-46]()).
- **xgboost4j-spark-gpu**: Specialized variant utilizing NVIDIA RAPIDS for end-to-end GPU acceleration.

Sources: [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostClassifier.scala:33-37](), [doc/jvm/index.rst:43-46]()

## Spark Integration Architecture

The Spark integration maps XGBoost's distributed training logic onto Spark's execution model. It leverages Spark's `RDD` and `Dataset` abstractions while using the Rabit tracker for distributed synchronization.

### Data Flow and Transformation
The training process involves transforming Spark `DataFrames` into XGBoost-compatible formats.

```mermaid
graph TD
    subgraph "Spark MLlib Space"
        DF["Dataset[Row]"]
        EST["XGBoostEstimator"]
        MOD["XGBoostModel"]
    end

    subgraph "Internal Transformation"
        PP["preprocess()"]
        CI["ColumnIndices"]
        LP["RDD[LabeledPoint]"]
    end

    subgraph "XGBoost Native Space"
        DM["DMatrix"]
        BST["Booster"]
    end

    DF --> EST
    EST -- "preprocess()" --> LP
    EST -- "buildColumnIndices()" --> CI
    LP -- "mapPartitions" --> DM
    DM --> BST
    BST --> MOD
```

1.  **Preprocessing**: The `XGBoostEstimator` calls `preprocess()` to cast columns to `FloatType` and handle vector/array feature columns [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostEstimator.scala:193-218]().
2.  **Column Mapping**: `buildColumnIndices()` identifies the indices for labels, features, weights, margins, and groups within the Spark schema [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostEstimator.scala:149-185]().
3.  **Distributed Training**: Data is partitioned across Spark workers, where each partition creates a `DMatrix` and participates in the boosting process.

Sources: [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostEstimator.scala:110-218]()

### Classification and Regression
XGBoost provides standard MLlib wrappers for different tasks:

*   **XGBoostClassifier**: Extends `ProbabilisticClassifier`. It automatically infers the objective (e.g., `binary:logistic` vs `multi:softprob`) based on the number of classes detected in the label column [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostClassifier.scala:49-96]().
*   **XGBoostRegressor**: Extends `Predictor`. It validates that the objective is appropriate for regression (e.g., `reg:squarederror`) [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostRegressor.scala:31-56]().

Sources: [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostClassifier.scala:33-111](), [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoostRegressor.scala:31-69]()

## GPU Support and RAPIDS Integration

XGBoost on Spark supports GPU acceleration via the `GpuXGBoostPlugin`. This allows XGBoost to consume data directly from GPU memory when using the NVIDIA RAPIDS Accelerator for Apache Spark.

### Stage-Level Scheduling
To optimize GPU utilization and avoid OOM errors, XGBoost implements Spark Stage-Level Scheduling. This ensures that training tasks are allocated appropriate GPU resources and prevents concurrent ETL tasks from interfering with training.

```mermaid
graph LR
    subgraph "Spark Resource Management"
        SC["SparkContext"]
        RPB["ResourceProfileBuilder"]
        TRR["TaskResourceRequests"]
    end

    subgraph "XGBoost Scheduling Logic"
        SLS["StageLevelScheduling"]
        TSLS["tryStageLevelScheduling()"]
        SKSLS["skipStageLevelScheduling()"]
    end

    SC --> SLS
    SLS -- "checks version/configs" --> SKSLS
    SLS -- "builds profile" --> TRR
    TRR --> RPB
    RPB -- "rdd.withResources(rp)" --> OutputRDD["RDD with GPU Resource Profile"]
```

**Key Scheduling Rules:**
- Requires Spark 3.4.0+ for full functionality [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoost.scala:70-73]().
- Only active when `runOnGpu` is true [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoost.scala:69]().
- Calculates `task_cores` to ensure only one training task runs per executor if RAPIDS is enabled, preventing GPU memory contention [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoost.scala:148-154]().

Sources: [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoost.scala:49-167]()

## Distributed Training Coordination

Distributed training is coordinated using the Rabit (Reliable Allreduce and Broadcast Interface) tracker.

| Component | Role | Code Entity |
|-----------|------|-------------|
| **Tracker** | Orchestrates worker discovery and synchronization. | `ml.dmlc.xgboost4j.java.RabitTracker` |
| **Communicator** | Handles JNI communication with the native Rabit layer. | `ml.dmlc.xgboost4j.java.Communicator` |
| **Runtime Params** | Encapsulates training configuration (workers, rounds, device). | `ml.dmlc.xgboost4j.scala.spark.RuntimeParams` |

Sources: [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/XGBoost.scala:29-44]()

## Implementation Details

### Parameter Mapping
The integration maps Spark MLlib parameters to native XGBoost parameters through `XGBoostParams` and `ParamMapConversion`.

*   **General Parameters**: Includes `booster`, `device`, `nthread`, and `verbosity` [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/params/GeneralParams.scala:25-60]().
*   **Learning Task Parameters**: Includes `objective`, `num_class`, `eval_metric`, and task-specific settings like `tweedie_variance_power` [jvm-packages/xgboost4j-spark/src/main/scala/ml/dmlc/xgboost4j/scala/spark/params/LearningTaskParams.scala:28-128]().

### Shading Strategy
To avoid dependency conflicts (specifically with different versions of common libraries used by Spark and XGBoost), the `xgboost4j-spark` module uses the **Maven Shade Plugin**.

*   It bundles `xgboost4j` (core JNI bindings) into the `xgboost4j-spark` JAR.
*   It generates a "dependency-reduced POM" to ensure downstream projects don't pull in the unshaded core library.

Sources: [jvm-packages/xgboost4j-spark/pom.xml:22-43]()

## Flink Integration

The Flink integration is designed for streaming and batch processing. It is currently under active development.

*   **Architecture**: Follows the Flink ML `Estimator`/`Transformer` pattern.
*   **Status**: The interface is "under construction" as of the current documentation [doc/jvm/index.rst:43-46]().
*   **Build**: Managed as a separate module `xgboost4j-flink` in the JVM package ecosystem.

Sources: [doc/jvm/index.rst:43-46](), [jvm-packages/xgboost4j-flink/pom.xml:12-13]()

## Summary of Integration Modules

| Module | Framework | Key Feature |
|--------|-----------|-------------|
| `xgboost4j-spark` | Apache Spark | MLlib Pipeline support, CPU/GPU training |
| `xgboost4j-spark-gpu` | Apache Spark | NVIDIA RAPIDS end-to-end GPU acceleration |
| `xgboost4j-flink` | Apache Flink | Streaming/Batch support (In Progress) |

Sources: [jvm-packages/pom.xml:103-121]()

---

# Page: Parameters and Configuration

# Parameters and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [R-package/tests/testthat/test_config.R](R-package/tests/testthat/test_config.R)
- [demo/guide-python/custom_rmsle.py](demo/guide-python/custom_rmsle.py)
- [demo/guide-python/custom_softmax.py](demo/guide-python/custom_softmax.py)
- [demo/rmm_plugin/rmm_mgpu_with_dask.py](demo/rmm_plugin/rmm_mgpu_with_dask.py)
- [demo/rmm_plugin/rmm_singlegpu.py](demo/rmm_plugin/rmm_singlegpu.py)
- [doc/build.rst](doc/build.rst)
- [doc/contrib/featuremap.rst](doc/contrib/featuremap.rst)
- [doc/faq.rst](doc/faq.rst)
- [doc/gpu/index.rst](doc/gpu/index.rst)
- [doc/parameter.rst](doc/parameter.rst)
- [doc/prediction.rst](doc/prediction.rst)
- [doc/treemethod.rst](doc/treemethod.rst)
- [doc/tutorials/custom_metric_obj.rst](doc/tutorials/custom_metric_obj.rst)
- [doc/tutorials/feature_interaction_constraint.rst](doc/tutorials/feature_interaction_constraint.rst)
- [doc/tutorials/learning_to_rank.rst](doc/tutorials/learning_to_rank.rst)
- [doc/tutorials/monotonic.rst](doc/tutorials/monotonic.rst)
- [doc/tutorials/param_tuning.rst](doc/tutorials/param_tuning.rst)
- [include/xgboost/global_config.h](include/xgboost/global_config.h)
- [python-package/packager/build_config.py](python-package/packager/build_config.py)
- [python-package/packager/nativelib.py](python-package/packager/nativelib.py)
- [python-package/packager/sdist.py](python-package/packager/sdist.py)
- [python-package/xgboost/libpath.py](python-package/xgboost/libpath.py)
- [python-package/xgboost/testing/ranking.py](python-package/xgboost/testing/ranking.py)
- [src/common/ranking_utils.h](src/common/ranking_utils.h)
- [src/global_config.cc](src/global_config.cc)
- [src/objective/lambdarank_obj.cc](src/objective/lambdarank_obj.cc)
- [src/objective/lambdarank_obj.cu](src/objective/lambdarank_obj.cu)
- [src/objective/lambdarank_obj.cuh](src/objective/lambdarank_obj.cuh)
- [src/objective/lambdarank_obj.h](src/objective/lambdarank_obj.h)
- [tests/cpp/common/test_parameter.cc](tests/cpp/common/test_parameter.cc)
- [tests/cpp/objective/test_lambdarank_obj.cc](tests/cpp/objective/test_lambdarank_obj.cc)
- [tests/cpp/objective/test_lambdarank_obj.cu](tests/cpp/objective/test_lambdarank_obj.cu)
- [tests/cpp/objective/test_lambdarank_obj.h](tests/cpp/objective/test_lambdarank_obj.h)
- [tests/cpp/test_global_config.cc](tests/cpp/test_global_config.cc)
- [tests/python/test_config.py](tests/python/test_config.py)
- [tests/python/test_ranking.py](tests/python/test_ranking.py)

</details>



This page provides a comprehensive reference for XGBoost's parameter system, covering how parameters control model training, prediction, and system behavior across all language bindings. Parameters determine everything from the boosting algorithm used to hardware acceleration, regularization, and objective functions.

For information about the data structures that parameters operate on, see [Data Handling System](#2.3). For details about the training process itself, see [Python Package](#3) in the high-level overview.

## Overview

XGBoost's parameter system is organized into several categories that control different aspects of the training and prediction pipeline. All language bindings (Python, R, JVM, CLI) converge on the same underlying C++ parameter system through the C API layer, ensuring consistent behavior across interfaces.

### Parameter Flow Through System Architecture

```mermaid
graph TB
    subgraph "Language Bindings"
        PyParams["Python: xgb.train(params=...)"]
        RParams["R: xgb.train(params=xgb.params(...))"]
        JVMParams["JVM: Map[String, Any]"]
    end
    
    subgraph "C API Layer"
        CAPI["XGBoosterCreate / XGBoosterSetParam<br/>c_api.cc"]
    end
    
    subgraph "Core Configuration System"
        LearnerConfig["Learner Configuration<br/>learner.cc"]
        BoosterParams["GradientBooster Params<br/>gbtree.cc / gblinear.cc"]
        TreeParams["TreeUpdater Params<br/>updater_quantile_hist.cc"]
        ObjParams["Objective Params<br/>objective.cc"]
    end
    
    subgraph "Parameter Categories"
        General["General Parameters<br/>booster, device, nthread"]
        TreeBased["Tree Booster Params<br/>max_depth, eta, gamma"]
        Linear["Linear Booster Params<br/>reg_lambda, reg_alpha"]
        Task["Learning Task Params<br/>objective, eval_metric"]
    end
    
    PyParams --> CAPI
    RParams --> CAPI
    JVMParams --> CAPI
    
    CAPI --> LearnerConfig
    LearnerConfig --> BoosterParams
    LearnerConfig --> ObjParams
    BoosterParams --> TreeParams
    
    LearnerConfig --> General
    BoosterParams --> TreeBased
    BoosterParams --> Linear
    LearnerConfig --> Task
```

**Sources:** [doc/parameter.rst:8-13](), [doc/parameter.rst:25-51](), [src/objective/lambdarank_obj.cc:33-36]()

### Parameter Categories

XGBoost parameters are organized into distinct categories based on their scope and purpose:

| Category | Purpose | Scope | Key Examples |
|----------|---------|-------|--------------|
| **Global Configuration** | System-wide settings that affect all operations | Process-level | `verbosity`, `use_rmm`, `nthread` |
| **General Parameters** | Control which algorithms are used | Per-model | `booster`, `device`, `validate_parameters` |
| **Tree Booster Parameters** | Configure tree-based models | `gbtree`, `dart` | `max_depth`, `eta`, `gamma`, `subsample` |
| **Linear Booster Parameters** | Configure linear models | `gblinear` | `lambda`, `alpha`, `updater` |
| **DART Parameters** | Configure dropout trees | `dart` | `rate_drop`, `skip_drop`, `normalize_type` |
| **Learning Task Parameters** | Define optimization objective | Per-model | `objective`, `eval_metric`, `base_score` |
| **Learning to Rank Parameters** | Configure ranking objectives | Ranking tasks | `lambdarank_pair_method`, `ndcg_exp_gain` |

**Sources:** [doc/parameter.rst:8-12](), [doc/parameter.rst:25-54](), [doc/parameter.rst:519-525]()

## Global Configuration

Global configuration parameters affect the entire XGBoost process and are set using `xgboost.config_context()` (Python) or `xgb.set.config()` (R).

```mermaid
graph LR
    Global["Global_Config<br/>include/xgboost/global_config.h"]
    Verbosity["verbosity<br/>0=silent, 1=warning<br/>2=info, 3=debug"]
    UseRMM["use_rmm<br/>RAPIDS memory mgmt"]
    NThread["nthread<br/>Global thread count"]
    CudaPool["use_cuda_async_pool<br/>CUDA driver pool"]
    
    Global --> Verbosity
    Global --> UseRMM
    Global --> NThread
    Global --> CudaPool
```

### Global Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `verbosity` | int | 0 | Verbosity of printing messages. 0=silent, 1=warning, 2=info, 3=debug |
| `use_rmm` | bool | false | Whether to use RAPIDS Memory Manager (RMM) for GPU memory |
| `use_cuda_async_pool` | bool | false | Use device memory pool in CUDA driver (XGBoost 3.2.0+) |
| `nthread` | int | auto | Global number of threads for OpenMP (overrides environment) |

**Sources:** [doc/parameter.rst:25-51](), [include/xgboost/global_config.h:1-20]()

## General Parameters

General parameters relate to which booster is used and hardware selection.

### Device Selection (XGBoost 2.0+)

The `device` parameter handles hardware acceleration selection.

| Parameter Value | Effect |
|----------------|--------|
| `cpu` | Use CPU (Default) |
| `cuda` | Use a GPU (CUDA device) |
| `cuda:<ordinal>` | Use specific GPU (e.g., `cuda:0`) |
| `gpu` | Default GPU device selection |

**Important:** In distributed environments, ordinal selection is handled by frameworks (Dask, Spark). Use `cuda` instead of `cuda:<ordinal>`.

**Sources:** [doc/parameter.rst:64-76](), [doc/gpu/index.rst:15-21]()

### Core General Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `booster` | string | `gbtree` | Booster to use: `gbtree`, `gblinear`, or `dart` |
| `device` | string | `cpu` | Device for XGBoost to run: `cpu`, `cuda`, `gpu` |
| `verbosity` | int | 1 | Message verbosity: 0 (silent) to 3 (debug) |
| `validate_parameters` | bool | false | Check whether a parameter is used or unknown |
| `nthread` | int | max | Number of parallel threads used to run XGBoost |

**Sources:** [doc/parameter.rst:55-94]()

## Tree Booster Parameters

Tree booster parameters control tree construction when `booster` is `gbtree` or `dart`.

### Essential Tree Parameters

| Parameter | Alias | Default | Description |
|-----------|-------|---------|-------------|
| `eta` | `learning_rate` | 0.3 | Step size shrinkage to prevent overfitting |
| `gamma` | `min_split_loss` | 0 | Minimum loss reduction for a further partition |
| `max_depth` | - | 6 | Maximum depth of a tree (0 = no limit) |
| `min_child_weight`| - | 1 | Minimum sum of instance weight (hessian) in a child |
| `subsample` | - | 1 | Subsample ratio of training instances |
| `sampling_method` | - | `uniform` | Method to sample training instances (`uniform`, `gradient_based`) |

**Sources:** [doc/parameter.rst:101-132]()

### Tree Method Selection

| Method | Description |
|--------|-------------|
| `exact` | Vanilla algorithm; iterates over all entries. Slow but accurate |
| `approx` | Uses sketching to build histograms; scalable for large data |
| `hist` | LightGBM-style histogram building. Fastest method |

**Sources:** [doc/treemethod.rst:16-51](), [doc/parameter.rst:159-170]()

## Learning to Rank Parameters

Ranking objectives (e.g., `rank:ndcg`, `rank:map`) use specialized parameters for pairwise comparisons and position debiasing.

### Ranking System Components

```mermaid
graph TB
    subgraph "Ranking Logic (src/objective/lambdarank_obj.cc)"
        LambdaObj["LambdaRankObj<br/>Base ranking class"]
        Cache["RankingCache<br/>ranking_utils.h"]
        PosBias["UpdatePositionBias<br/>cpu_impl / cuda_impl"]
    end
    
    subgraph "Ranking Parameters"
        PairMethod["lambdarank_pair_method<br/>mean / topk"]
        Unbiased["lambdarank_unbiased<br/>Boolean: Enable debiasing"]
        ExpGain["ndcg_exp_gain<br/>Boolean: 2^rel - 1"]
    end
    
    LambdaObj --> Cache
    LambdaObj --> PosBias
    Unbiased --> PosBias
```

### Ranking Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lambdarank_pair_method` | string | `topk` | Method to construct pairs: `mean` or `topk` |
| `lambdarank_num_pair_per_sample` | int | - | Number of pairs per sample for `mean` method |
| `lambdarank_unbiased` | bool | false | Enable "Unbiased LambdaMART" for position debiasing |
| `ndcg_exp_gain` | bool | true | Use exponential gain for NDCG (requires label < 32) |

**Sources:** [doc/parameter.rst:519-570](), [src/objective/lambdarank_obj.cc:89-99](), [doc/tutorials/learning_to_rank.rst:98-107]()

## Learning Task Parameters

These define the optimization objective and evaluation metrics.

### Objective Functions

| Objective | Task | Description |
|-----------|------|-------------|
| `reg:squarederror` | Regression | Mean Squared Error (Default) |
| `binary:logistic` | Classification | Logistic regression for binary classification |
| `multi:softprob` | Classification | Multi-class classification (returns probabilities) |
| `rank:ndcg` | Ranking | LambdaMART for NDCG optimization |

**Sources:** [doc/parameter.rst:382-413](), [doc/tutorials/learning_to_rank.rst:115-117]()

### Evaluation Metrics

| Metric | Task | Description |
|--------|------|-------------|
| `rmse` | Regression | Root Mean Squared Error |
| `auc` | Classification | Area Under Curve |
| `ndcg` | Ranking | Normalized Discounted Cumulative Gain |
| `map` | Ranking | Mean Average Precision |

**Sources:** [doc/parameter.rst:430-474](), [tests/python/test_ranking.py:113-116]()

## Prediction and Interaction Constraints

XGBoost supports constraints to enforce specific model behaviors.

### Monotonic Constraints
Enforces that the prediction must be a non-decreasing (1) or non-increasing (-1) function of a feature.
**Sources:** [doc/parameter.rst:224-226]()

### Interaction Constraints
Defines sets of features that are allowed to interact with each other. For example, `[[0, 1], [2, 3, 4]]` allows features 0 and 1 to interact, and features 2, 3, and 4 to interact, but no interaction between feature 0 and 2.
**Sources:** [doc/parameter.rst:228-233]()

## Prediction Options

Prediction behavior is controlled by flags in the `predict` method of the `Booster` object.

| Parameter | Effect |
|-----------|--------|
| `output_margin` | Output raw scores before transformation (e.g., logit for logistic) |
| `pred_leaf` | Output the index of the leaf node for each sample |
| `pred_contribs` | Output SHAP values (feature contributions) |
| `iteration_range` | Specify range of trees to use for prediction (e.g., `(0, 10)`) |

**Sources:** [doc/prediction.rst:15-65](), [doc/prediction.rst:73-80]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [R-package/CMakeLists.txt](R-package/CMakeLists.txt)
- [R-package/DESCRIPTION](R-package/DESCRIPTION)
- [cmake/FindOpenMPMacOS.cmake](cmake/FindOpenMPMacOS.cmake)
- [cmake/Utils.cmake](cmake/Utils.cmake)
- [doc/changes/v3.0.0.rst](doc/changes/v3.0.0.rst)
- [include/xgboost/version_config.h](include/xgboost/version_config.h)
- [jvm-packages/CMakeLists.txt](jvm-packages/CMakeLists.txt)
- [jvm-packages/pom.xml](jvm-packages/pom.xml)
- [jvm-packages/xgboost4j-example/pom.xml](jvm-packages/xgboost4j-example/pom.xml)
- [jvm-packages/xgboost4j-flink/pom.xml](jvm-packages/xgboost4j-flink/pom.xml)
- [jvm-packages/xgboost4j-spark-gpu/pom.xml](jvm-packages/xgboost4j-spark-gpu/pom.xml)
- [jvm-packages/xgboost4j-spark/pom.xml](jvm-packages/xgboost4j-spark/pom.xml)
- [jvm-packages/xgboost4j/pom.xml](jvm-packages/xgboost4j/pom.xml)
- [ops/pipeline/build-python-wheels-cpu.sh](ops/pipeline/build-python-wheels-cpu.sh)
- [ops/pipeline/build-python-wheels-macos.sh](ops/pipeline/build-python-wheels-macos.sh)
- [ops/script/change_version.py](ops/script/change_version.py)
- [ops/script/changelog.py](ops/script/changelog.py)
- [ops/script/pypi_variants.py](ops/script/pypi_variants.py)
- [ops/script/release_artifacts.py](ops/script/release_artifacts.py)
- [ops/script/run_clang_tidy.py](ops/script/run_clang_tidy.py)
- [plugin/CMakeLists.txt](plugin/CMakeLists.txt)
- [python-package/pyproject.toml](python-package/pyproject.toml)
- [python-package/pyproject.toml.in](python-package/pyproject.toml.in)
- [python-package/pyproject.toml.stub.in](python-package/pyproject.toml.stub.in)
- [python-package/xgboost/VERSION](python-package/xgboost/VERSION)
- [python-package/xgboost/config.py](python-package/xgboost/config.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [tests/cpp/CMakeLists.txt](tests/cpp/CMakeLists.txt)

</details>



This page provides an overview of the multi-system build architecture used by XGBoost. The project employs a tiered approach to support its high-performance C++ core while providing native integration for Python, R, and JVM environments.

## Overview

XGBoost's build architecture centers around a high-performance C++ core library, which is consumed by various language-specific build systems. The primary orchestration is handled by **CMake**, which generates the core shared library and manages C++ dependencies.

```mermaid
graph TD
    subgraph "Language-Specific Build Systems"
        Setuptools["setuptools / hatchling<br>(Python)"]
        Maven["Maven<br>(JVM)"]
        RBuild["R CMD build<br>(R)"]
    end

    subgraph "Core Build Orchestrator"
        CMake["CMake"]
    end

    subgraph "Source Code"
        CppCore["C++ Core<br>(src/, include/)"]
        CudaSrc["CUDA Kernels<br>(*.cu)"]
        LanguageBindings["Language Bindings<br>(python-package/, R-package/, jvm-packages/)"]
    end

    CMake -->|Compiles| CppCore
    CMake -->|Compiles| CudaSrc
    
    Setuptools -->|Invokes/Links| CMake
    Maven -->|Invokes via create_jni.py| CMake
    RBuild -->|Invokes| CMake

    subgraph "Artifacts"
        PyWheel["Python Wheels"]
        JarPkg["JAR Files"]
        RPkg["R Binary/Source"]
    end

    Setuptools --> PyWheel
    Maven --> JarPkg
    RBuild --> RPkg
```

Sources: [CMakeLists.txt:1-46](), [python-package/pyproject.toml:2-8](), [jvm-packages/pom.xml:1-10](), [R-package/DESCRIPTION:1-48]()

## Core C++ Build (CMake)

The CMake system is the foundation of XGBoost. It handles compiler verification (requiring C++17), feature detection (OpenMP, CUDA), and plugin management.

### Key Build Targets
- **`objxgboost`**: An object library containing all compiled C++ and CUDA sources [src/CMakeLists.txt:13-23](). This target is shared across language bindings to avoid redundant compilation.
- **`testxgboost`**: The main C++ testing executable using GoogleTest [tests/cpp/CMakeLists.txt:1-11]().

### Build Options
The system exposes numerous toggles to customize the binary:
- `USE_CUDA`: Enables GPU acceleration [CMakeLists.txt:75]().
- `USE_NCCL`: Enables multi-node multi-GPU support [CMakeLists.txt:76]().
- `PLUGIN_SYCL`: Enables Intel GPU support via SYCL [CMakeLists.txt:111]().
- `JVM_BINDINGS`: Configures the build for JNI compatibility [CMakeLists.txt:59]().

For a deep dive into CMake configurations, see [CMake Configuration](#7.1).

Sources: [CMakeLists.txt:23-39](), [src/CMakeLists.txt:11-23](), [tests/cpp/CMakeLists.txt:62-66]()

## Python Package Build (Setuptools/Hatchling)

The Python package uses `hatchling` as the build backend [python-package/pyproject.toml:8](). It manages metadata, dependencies like `numpy` and `scipy`, and optional dependencies for `dask` or `pyspark` [python-package/pyproject.toml:32-47]().

The build process involves:
1. Compiling the C++ core library via CMake.
2. Bundling the resulting shared library (`libxgboost.so` or `xgboost.dll`) into the wheel.
3. Managing variant-specific dependencies (e.g., `nvidia-nccl-cu12` for Linux GPU wheels) [python-package/pyproject.toml:35]().

Sources: [python-package/pyproject.toml:2-47]()

## JVM Package Build (Maven)

The JVM ecosystem (XGBoost4J) is managed by Maven. It is a multi-module project that generates JNI bindings and integrates with Spark and Flink.

```mermaid
graph TD
    subgraph "Maven Modules [jvm-packages/pom.xml]"
        Parent["xgboost-jvm (Parent POM)"]
        Core4J["xgboost4j"]
        Spark4J["xgboost4j-spark"]
        SparkGPU["xgboost4j-spark-gpu"]
        Flink4J["xgboost4j-flink"]
    end

    subgraph "Native Integration"
        JNI["create_jni.py"]
        CMakeInv["CMake"]
    end

    Parent --> Core4J
    Core4J --> Spark4J
    Core4J --> Flink4J
    Spark4J --> SparkGPU
    
    Core4J -.->|exec-maven-plugin| JNI
    JNI -.->|generates| CMakeInv
```

### Module Roles
- **`xgboost4j`**: Contains the core JNI logic and `create_jni.py` invocation [jvm-packages/xgboost4j/pom.xml:11-14]().
- **`xgboost4j-spark`**: Provides the Spark MLlib interface [jvm-packages/xgboost4j-spark/pom.xml:11-13]().
- **`xgboost4j-spark-gpu`**: Specifically for RAPIDS-accelerated Spark training [jvm-packages/xgboost4j-spark-gpu/pom.xml:11-15]().

For details on profiles and JNI generation, see [Maven Build System](#7.2).

Sources: [jvm-packages/pom.xml:96-121](), [jvm-packages/xgboost4j/pom.xml:83-115](), [jvm-packages/xgboost4j-spark/pom.xml:58-63]()

## R Package Build System

The R package build is driven by the `DESCRIPTION` file and a specialized `CMakeLists.txt` in the `R-package/` directory. It requires a C++17 compliant compiler [R-package/DESCRIPTION:75](). When `R_LIB` is enabled in the main CMake configuration, the system produces a shared library optimized for the R runtime [CMakeLists.txt:60]().

Sources: [R-package/DESCRIPTION:1-75](), [CMakeLists.txt:60]()

## CI/CD and Release

XGBoost employs a complex CI/CD pipeline primarily hosted on GitHub Actions. This system automates:
- Multi-platform testing (Linux, Windows, macOS).
- Cross-architecture builds (x86_64, aarch64).
- Python wheel auditing and distribution.
- Nightly artifact uploads to S3.

For documentation on the CI infrastructure and release scripts, see [CI/CD Pipeline and Release Process](#7.3).

Sources: [ops/script/release_artifacts.py:1-20](), [ops/script/pypi_variants.py:1-15]()

---
**Child Pages:**
- [CMake Configuration](#7.1) — Detailed C++ build options and target architecture.
- [Maven Build System](#7.2) — JVM module structure and cross-platform packaging.
- [CI/CD Pipeline and Release Process](#7.3) — Automation, S3 deployment, and release workflows.

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [R-package/CMakeLists.txt](R-package/CMakeLists.txt)
- [cmake/Doc.cmake](cmake/Doc.cmake)
- [cmake/FindOpenMPMacOS.cmake](cmake/FindOpenMPMacOS.cmake)
- [cmake/Sanitizer.cmake](cmake/Sanitizer.cmake)
- [cmake/Utils.cmake](cmake/Utils.cmake)
- [cmake/Version.cmake](cmake/Version.cmake)
- [cmake/modules/FindNVML.cmake](cmake/modules/FindNVML.cmake)
- [cmake/modules/FindNccl.cmake](cmake/modules/FindNccl.cmake)
- [cmake/xgboost-config.cmake.in](cmake/xgboost-config.cmake.in)
- [demo/c-api/CMakeLists.txt](demo/c-api/CMakeLists.txt)
- [demo/c-api/basic/CMakeLists.txt](demo/c-api/basic/CMakeLists.txt)
- [demo/c-api/inference/CMakeLists.txt](demo/c-api/inference/CMakeLists.txt)
- [demo/c-api/inference/inference.c](demo/c-api/inference/inference.c)
- [jvm-packages/CMakeLists.txt](jvm-packages/CMakeLists.txt)
- [ops/conda_env/aarch64_test.yml](ops/conda_env/aarch64_test.yml)
- [ops/conda_env/linux_cpu_test.yml](ops/conda_env/linux_cpu_test.yml)
- [ops/conda_env/linux_sycl_test.yml](ops/conda_env/linux_sycl_test.yml)
- [ops/conda_env/macos_cpu_test.yml](ops/conda_env/macos_cpu_test.yml)
- [ops/conda_env/python_lint.yml](ops/conda_env/python_lint.yml)
- [ops/conda_env/win64_test.yml](ops/conda_env/win64_test.yml)
- [plugin/CMakeLists.txt](plugin/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [tests/cpp/CMakeLists.txt](tests/cpp/CMakeLists.txt)
- [tests/cross-platform/test_cross_platform_model.py](tests/cross-platform/test_cross_platform_model.py)
- [tests/test_distributed/test_with_dask/conftest.py](tests/test_distributed/test_with_dask/conftest.py)
- [tests/test_distributed/test_with_dask/test_ranking.py](tests/test_distributed/test_with_dask/test_ranking.py)

</details>



This document details the CMake-based build system for XGBoost. It covers the configuration options, build process, platform-specific settings, and plugin mechanisms that allow you to customize XGBoost builds according to your requirements. For information about continuous integration workflows, see [CI/CD Pipeline and Release Process](#7.3), and for R-specific package building, see [Maven Build System](#7.2).

## 1. Build System Architecture

XGBoost uses CMake (minimum version 3.18) as its build system orchestrator [CMakeLists.txt:1-1](). The build system architecture consists of the main `CMakeLists.txt` file and several utility and module files that handle specific build aspects.

```mermaid
flowchart TD
    subgraph "Main Build Configuration"
        MainCMake["CMakeLists.txt"]
        Utils["cmake/Utils.cmake"]
        Version["cmake/Version.cmake"]
    end
    
    subgraph "Module Files"
        FindNccl["cmake/modules/FindNccl.cmake"]
        FindNVML["cmake/modules/FindNVML.cmake"]
        FindOpenMPMacOS["cmake/FindOpenMPMacOS.cmake"]
        Sanitizer["cmake/Sanitizer.cmake"]
        Doc["cmake/Doc.cmake"]
    end
    
    subgraph "Component CMake Files"
        SrcCMake["src/CMakeLists.txt"]
        TestCMake["tests/cpp/CMakeLists.txt"]
        PluginCMake["plugin/CMakeLists.txt"]
        JVMCMake["jvm-packages/CMakeLists.txt"]
        RCMake["R-package/CMakeLists.txt"]
    end
    
    MainCMake --> Utils
    MainCMake --> Version
    MainCMake --> FindOpenMPMacOS
    MainCMake --> SrcCMake
    MainCMake --> TestCMake
    MainCMake --> PluginCMake
    MainCMake --> JVMCMake
    MainCMake --> RCMake
    
    MainCMake --> FindNccl
    MainCMake --> Sanitizer
    MainCMake --> Doc
```

The build system performs several key functions:
1. Checks for required compiler versions and features [CMakeLists.txt:21-39]().
2. Configures build options and dependencies [CMakeLists.txt:47-112]().
3. Builds core components, language bindings, and plugins [src/CMakeLists.txt:13-23]().
4. Sets up testing and installation [tests/cpp/CMakeLists.txt:1-85]().

Sources: [CMakeLists.txt:1-112](), [cmake/Utils.cmake:1-112](), [src/CMakeLists.txt:1-43]()

## 2. Minimum Requirements and Compiler Support

XGBoost requires modern compilers that support C++17 features including `std::filesystem` [CMakeLists.txt:22-22]():

| Compiler | Minimum Version |
|----------|-----------------|
| MSVC     | 2019 (v1920)    |
| GCC      | 8.1             |
| Clang    | 9.0             |
| AppleClang | 11.0          |

```mermaid
flowchart LR
    subgraph "Compiler Requirements [CMakeLists.txt:21-39]"
        CheckCompiler["Compiler Version Check"]
        MSVCCheck["MSVC_VERSION >= 1920"]
        GCCCheck["GCC >= 8.1"]
        ClangCheck["Clang >= 9.0"]
        AppleClangCheck["AppleClang >= 11.0"]
        
        CheckCompiler --> MSVCCheck
        CheckCompiler --> GCCCheck
        CheckCompiler --> ClangCheck
        CheckCompiler --> AppleClangCheck
    end
```

Sources: [CMakeLists.txt:21-39]()

## 3. Build Options

XGBoost's build system offers numerous options to customize the build [CMakeLists.txt:47-112]().

### 3.1. Core Options

| Option | Default | Description |
|--------|---------|-------------|
| `USE_OPENMP` | ON | Build with OpenMP support [CMakeLists.txt:52-52]() |
| `BUILD_STATIC_LIB` | OFF | Build static library [CMakeLists.txt:53-53]() |
| `BUILD_DEPRECATED_CLI` | OFF | Build the deprecated command line interface [CMakeLists.txt:54-54]() |
| `FORCE_SHARED_CRT` | OFF | Build with dynamic CRT on Windows (/MD) [CMakeLists.txt:55-55]() |
| `ADD_PKGCONFIG` | ON | Add xgboost.pc into system [CMakeLists.txt:112-112]() |

### 3.2. Language Bindings

| Option | Default | Description |
|--------|---------|-------------|
| `JVM_BINDINGS` | OFF | Build JVM bindings [CMakeLists.txt:59-59]() |
| `R_LIB` | OFF | Build shared library for R package [CMakeLists.txt:60-60]() |

### 3.3. GPU Support

| Option | Default | Description |
|--------|---------|-------------|
| `USE_CUDA` | OFF | Build with GPU acceleration [CMakeLists.txt:75-75]() |
| `USE_NCCL` | OFF | Build with NCCL for distributed GPU support [CMakeLists.txt:76-76]() |
| `USE_DLOPEN_NCCL` | OFF | Load NCCL dynamically (Linux only) [CMakeLists.txt:79-79]() |
| `USE_DEVICE_DEBUG` | OFF | Generate CUDA device debug info [CMakeLists.txt:69-69]() |
| `USE_NVTX` | OFF | Build with CUDA profiling annotations [CMakeLists.txt:70-70]() |

### 3.4. Plugin Options

| Option | Default | Description |
|--------|---------|-------------|
| `PLUGIN_RMM` | OFF | Build with RAPIDS Memory Manager [CMakeLists.txt:108-108]() |
| `PLUGIN_FEDERATED` | OFF | Build with Federated Learning [CMakeLists.txt:109-109]() |
| `PLUGIN_SYCL` | OFF | SYCL plugin for Intel hardware [CMakeLists.txt:111-111]() |

Sources: [CMakeLists.txt:47-112](), [CMakeLists.txt:142-144]()

## 4. Core Library Building

### 4.1. Object Library (`objxgboost`)

The build system utilizes an `OBJECT` library target named `objxgboost` [src/CMakeLists.txt:13-13](). This target compiles the core C++ and CUDA source files without creating a final shared or static binary immediately, allowing the objects to be reused by different language bindings like `xgboost4j` [jvm-packages/CMakeLists.txt:18-18]() or the R library [R-package/CMakeLists.txt:56-59]().

```mermaid
flowchart TD
    subgraph "Source Files [src/CMakeLists.txt]"
        CPU_SRC["CPU_SOURCES (*.cc, *.h)"]
        CUDA_SRC["CUDA_SOURCES (*.cu)"]
    end
    
    subgraph "Object Library"
        objxgboost["objxgboost (OBJECT)"]
    end
    
    subgraph "Final Targets"
        xgboost_sh["xgboost (SHARED)"]
        xgboost_st["xgboost (STATIC)"]
        xgboost4j["xgboost4j (SHARED)"]
    end
    
    CPU_SRC --> objxgboost
    CUDA_SRC --"if USE_CUDA"--> objxgboost
    
    objxgboost --> xgboost_sh
    objxgboost --> xgboost_st
    objxgboost --> xgboost4j
```

Sources: [src/CMakeLists.txt:1-43](), [jvm-packages/CMakeLists.txt:12-18]()

## 5. GPU and CUDA Configuration

When `USE_CUDA` is enabled, the build system configures compiler flags and architectures via helper functions in `cmake/Utils.cmake`.

### 5.1. CUDA Flags and Architectures
The function `compute_cmake_cuda_archs` generates `CMAKE_CUDA_ARCHITECTURES` based on the detected CUDA version if not explicitly provided [cmake/Utils.cmake:62-98](). 

Key CUDA flags set in `xgboost_set_cuda_flags` [cmake/Utils.cmake:115-175]():
- `--expt-extended-lambda`: Required for device-side lambda expressions [cmake/Utils.cmake:123-123]().
- `--default-stream per-thread`: Sets the default CUDA stream behavior [cmake/Utils.cmake:126-126]().
- `-G`: Added when `USE_DEVICE_DEBUG` is ON for device-side debugging [cmake/Utils.cmake:129-129]().

### 5.2. NCCL and Distributed GPU
Distributed training on GPUs requires NCCL. The `FindNccl.cmake` module searches for `nccl.h` and the library (either `nccl` or `nccl_static`) [cmake/modules/FindNccl.cmake:45-51](). If `USE_DLOPEN_NCCL` is set, the library is not linked at build time but loaded dynamically [cmake/modules/FindNccl.cmake:57-61]().

Sources: [cmake/Utils.cmake:62-175](), [cmake/modules/FindNccl.cmake:1-77]()

## 6. Plugin Integration

XGBoost allows modular extensions through plugins.

### 6.1. SYCL Plugin
If `PLUGIN_SYCL` is enabled, the build system switches the compiler to `icpx` [plugin/CMakeLists.txt:2-2](). It removes standard regression and multiclass objective files from the CPU source list [src/CMakeLists.txt:4-9]() and replaces them with SYCL-optimized versions [plugin/CMakeLists.txt:4-8]().

### 6.2. Federated Learning Plugin
The federated learning plugin is integrated via `add_subdirectory(federated)` if `PLUGIN_FEDERATED` is enabled [plugin/CMakeLists.txt:34-36]().

Sources: [plugin/CMakeLists.txt:1-37](), [src/CMakeLists.txt:4-9]()

## 7. Testing Configuration

The `testxgboost` executable is the primary C++ testing target. It links against Google Test and includes all sources from `tests/cpp` [tests/cpp/CMakeLists.txt:1-85]().

```mermaid
flowchart TD
    subgraph "Test Sources [tests/cpp/CMakeLists.txt]"
        CC_TESTS["*.cc tests"]
        CU_TESTS["*.cu tests (if USE_CUDA)"]
        SYCL_TESTS["plugin/test_sycl_*.cc (if PLUGIN_SYCL)"]
    end
    
    subgraph "Test Executable"
        testxgboost["testxgboost"]
    end
    
    CC_TESTS --> testxgboost
    CU_TESTS --> testxgboost
    SYCL_TESTS --"via plugin_sycl_test"--> testxgboost
    
    GTest["GTest::gtest"] --> testxgboost
    objxgboost["objxgboost"] --> testxgboost
```

Sources: [tests/cpp/CMakeLists.txt:1-85]()

## 8. Platform-Specific Utils

The `cmake/Utils.cmake` file contains several helper functions used throughout the build:
- `auto_source_group`: Organizes source files in IDEs like Visual Studio based on folder structure [cmake/Utils.cmake:2-14]().
- `set_output_directory`: Sets the target output directory for all configuration types (Debug, Release, etc.) [cmake/Utils.cmake:17-34]().
- `set_default_configuration_release`: Forces the build type to `Release` if none is specified [cmake/Utils.cmake:37-44]().

Sources: [cmake/Utils.cmake:1-44]()

---

# Page: Maven Build System

# Maven Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [R-package/DESCRIPTION](R-package/DESCRIPTION)
- [dev/prepare_jvm_release.py](dev/prepare_jvm_release.py)
- [include/xgboost/version_config.h](include/xgboost/version_config.h)
- [jvm-packages/create_jni.py](jvm-packages/create_jni.py)
- [jvm-packages/pom.xml](jvm-packages/pom.xml)
- [jvm-packages/xgboost4j-example/pom.xml](jvm-packages/xgboost4j-example/pom.xml)
- [jvm-packages/xgboost4j-flink/pom.xml](jvm-packages/xgboost4j-flink/pom.xml)
- [jvm-packages/xgboost4j-spark-gpu/pom.xml](jvm-packages/xgboost4j-spark-gpu/pom.xml)
- [jvm-packages/xgboost4j-spark/pom.xml](jvm-packages/xgboost4j-spark/pom.xml)
- [jvm-packages/xgboost4j/pom.xml](jvm-packages/xgboost4j/pom.xml)
- [ops/script/change_scala_version.py](ops/script/change_scala_version.py)
- [python-package/xgboost/VERSION](python-package/xgboost/VERSION)

</details>



## Purpose and Scope

This document describes the Maven-based build system for XGBoost's JVM packages. It covers the multi-module Maven project structure, build profiles for different deployment scenarios (CPU-only, GPU-enabled, release builds), native library compilation integration, and artifact deployment mechanisms. For information about the C++ core build process, see [CMake Configuration](). For details about JVM package architecture and integration with Spark/Flink, see [Build and Module Architecture]() and [Spark and Flink Integration]().

**Sources:** [jvm-packages/pom.xml:1-11223]()

## Project Structure

The Maven build is organized as a multi-module project with a parent POM at [jvm-packages/pom.xml:1-10]() that defines shared configuration, properties, and dependencies for all child modules.

```mermaid
graph TD
    root["xgboost-jvm_2.12<br/>(Parent POM)<br/>groupId: ml.dmlc<br/>version: 3.3.0-SNAPSHOT"]
    xgboost4j["xgboost4j_2.12<br/>(Core Module)<br/>Native bindings + JVM API"]
    spark["xgboost4j-spark_2.12<br/>(Spark Module)<br/>Spark ML integration"]
    sparkgpu["xgboost4j-spark-gpu_2.12<br/>(Spark GPU Module)<br/>GPU-accelerated Spark"]
    flink["xgboost4j-flink_2.12<br/>(Flink Module)<br/>Flink ML integration"]
    example["xgboost4j-example_2.12<br/>(Examples)<br/>Usage demonstrations"]
    
    root --> xgboost4j
    root --> spark
    root --> sparkgpu
    root --> flink
    root --> example
    
    spark --> xgboost4j
    sparkgpu --> xgboost4j
    sparkgpu --> spark
    flink --> xgboost4j
    example --> spark
    example --> flink
```

**Module Artifacts and Purposes:**

| Module | Artifact ID | Packaging | Purpose |
|--------|-------------|-----------|---------|
| Parent | `xgboost-jvm_2.12` | `pom` | Defines shared properties, dependencies, plugins [jvm-packages/pom.xml:7-10]() |
| Core | `xgboost4j_2.12` | `jar` | JVM bindings via JNI, native libraries, core API [jvm-packages/xgboost4j/pom.xml:11-14]() |
| Spark | `xgboost4j-spark_2.12` | `jar` | Apache Spark integration with shaded xgboost4j [jvm-packages/xgboost4j-spark/pom.xml:11-12]() |
| Spark GPU | `xgboost4j-spark-gpu_2.12` | `jar` | GPU-enabled Spark with RAPIDS dependencies [jvm-packages/xgboost4j-spark-gpu/pom.xml:11-15]() |
| Flink | `xgboost4j-flink_2.12` | `jar` | Apache Flink integration [jvm-packages/xgboost4j-flink/pom.xml:12-14]() |
| Examples | `xgboost4j-example_2.12` | `jar` | Sample applications [jvm-packages/xgboost4j-example/pom.xml:11-14]() |

**Sources:** [jvm-packages/pom.xml:93-137](), [jvm-packages/xgboost4j/pom.xml:1-14](), [jvm-packages/xgboost4j-spark/pom.xml:1-12](), [jvm-packages/xgboost4j-spark-gpu/pom.xml:1-14](), [jvm-packages/xgboost4j-flink/pom.xml:1-14](), [jvm-packages/xgboost4j-example/pom.xml:1-14]()

## Build Profiles

The parent POM defines build profiles that control module inclusion, compilation options, and deployment targets.

```mermaid
graph LR
    default["default Profile<br/>(activeByDefault: true)<br/>Modules: xgboost4j, spark,<br/>flink, example"]
    gpu["gpu Profile<br/>use.cuda: ON<br/>Modules: xgboost4j, spark,<br/>spark-gpu"]
    docs["docs Profile<br/>skipTests: true<br/>skip.native.build: true<br/>All modules"]
    release["release Profile<br/>GPG signing<br/>Source jars<br/>Javadoc jars"]
```

### Profile Comparison

| Profile | Activation | Build Properties | Modules Included | Purpose |
|---------|-----------|------------------|------------------|---------|
| `default` | Active by default [jvm-packages/pom.xml:101]() | `use.cuda=OFF` | xgboost4j, example, spark, flink [jvm-packages/pom.xml:103-108]() | Standard CPU-only build |
| `gpu` | `-Pgpu` flag | `use.cuda=ON` [jvm-packages/pom.xml:114]() | xgboost4j, spark, spark-gpu [jvm-packages/pom.xml:116-120]() | GPU-enabled build with CUDA support |
| `docs` | `-Pdocs` flag | `use.cuda=ON`<br/>`skipTests=true`<br/>`skip.native.build=true` [jvm-packages/pom.xml:126-129]() | All modules [jvm-packages/pom.xml:131-136]() | Documentation generation without native compilation |
| `release` | `-Prelease` flag | GPG signing enabled | Inherited from active profile | Maven Central release with signatures [jvm-packages/pom.xml:140-171]() |

**Sources:** [jvm-packages/pom.xml:96-171]()

## Configuration Properties

The parent POM defines build-time properties that control compilation behavior, dependency versions, and native library options.

### Version Properties

```xml
<maven.compiler.source>1.8</maven.compiler.source>
<maven.compiler.target>1.8</maven.compiler.target>
<scala.version>2.12.18</scala.version>
<scala.binary.version>2.12</scala.binary.version>
<spark.version>3.5.3</spark.version>
<spark.version.gpu>3.5.1</spark.version.gpu>
<flink.version>1.20.0</flink.version>
<hadoop.version>3.4.1</hadoop.version>
```

**Sources:** [jvm-packages/pom.xml:46-55]()

### Native Compilation Properties

These properties are passed to the `create_jni.py` script during the `generate-sources` phase:

| Property | Default Value | Description |
|----------|---------------|-------------|
| `log.capi.invocation` | `OFF` | Enable C API call logging for debugging [jvm-packages/pom.xml:57]() |
| `use.cuda` | `OFF` | Enable CUDA GPU support [jvm-packages/pom.xml:58]() |
| `use.openmp` | `ON` | Enable OpenMP parallelization [jvm-packages/pom.xml:59]() |
| `use.debug` | `OFF` | Build with debug symbols [jvm-packages/pom.xml:60]() |
| `use.nvtx` | `OFF` | Enable NVIDIA NVTX profiling markers [jvm-packages/pom.xml:61]() |
| `plugin.rmm` | `OFF` | Enable RAPIDS Memory Manager plugin [jvm-packages/pom.xml:62]() |
| `skip.native.build` | `false` | Skip native library compilation [jvm-packages/pom.xml:68]() |

**Sources:** [jvm-packages/pom.xml:57-68](), [jvm-packages/xgboost4j/pom.xml:93-112]()

## Native Library Compilation

The `xgboost4j` module integrates native C++ library compilation into the Maven build lifecycle through the `exec-maven-plugin`.

```mermaid
graph TD
    maven_phase["Maven Phase:<br/>generate-sources"]
    exec_plugin["exec-maven-plugin<br/>executes create_jni.py"]
    python_script["create_jni.py<br/>Python build script"]
    cmake["CMake invocation<br/>Builds C++ core"]
    native_lib["Native library artifacts:<br/>libxgboost4j.so (Linux)<br/>libxgboost4j.dylib (macOS)<br/>xgboost4j.dll (Windows)"]
    resources["Maven resources phase<br/>Copies native libs to<br/>src/main/resources"]
    jar["JAR packaging<br/>Native libs embedded"]
    
    maven_phase --> exec_plugin
    exec_plugin --> python_script
    python_script --> cmake
    cmake --> native_lib
    native_lib --> resources
    resources --> jar
```

### JNI Generation Process

The native library build is triggered in the `generate-sources` phase via [jvm-packages/xgboost4j/pom.xml:86-115]():

The `create_jni.py` script [jvm-packages/create_jni.py:1-198]() performs the following:
1.  **CMake Configuration**: Maps Maven properties to CMake flags like `USE_CUDA`, `USE_OPENMP`, and `LOG_CAPI_INVOCATION` [jvm-packages/create_jni.py:17-24]().
2.  **Platform Detection**: Determines the correct library extension (`.so`, `.dylib`, or `.dll`) and architecture folder (`x86_64`, `aarch64`) [jvm-packages/create_jni.py:141-155]().
3.  **Compilation**: Invokes `cmake --build` to produce the native `xgboost4j` library [jvm-packages/create_jni.py:138]().
4.  **Artifact Distribution**: Copies the compiled binary to the module's resource directory [jvm-packages/create_jni.py:156-160]().

### Cross-Platform Binary Handling

The `maven-resources-plugin` is configured to avoid corrupting binary files during resource filtering at [jvm-packages/xgboost4j/pom.xml:135-146]():

```xml
<plugin>
    <groupId>org.apache.maven.plugins</groupId>
    <artifactId>maven-resources-plugin</artifactId>
    <configuration>
        <nonFilteredFileExtensions>
            <nonFilteredFileExtension>dll</nonFilteredFileExtension>
            <nonFilteredFileExtension>dylib</nonFilteredFileExtension>
            <nonFilteredFileExtension>so</nonFilteredFileExtension>
        </nonFilteredFileExtensions>
    </configuration>
</plugin>
```

**Sources:** [jvm-packages/xgboost4j/pom.xml:82-147](), [jvm-packages/create_jni.py:141-160]()

## Dependency Management

### Module-Specific Dependencies

**xgboost4j Dependencies** [jvm-packages/xgboost4j/pom.xml:16-62]():

| Dependency | Version Property | Scope | Purpose |
|------------|------------------|-------|---------|
| `scala-library` | `${scala.version}` | compile | Scala runtime |
| `scala-collection-compat` | `${scala-collection-compat.version}` | compile | Cross-version compatibility |
| `hadoop-hdfs` | `${hadoop.version}` | provided | HDFS file system support |
| `hadoop-common` | `${hadoop.version}` | provided | Hadoop utilities |
| `jackson-databind` | `${fasterxml.jackson.version}` | provided | JSON serialization |

**xgboost4j-spark Dependencies** [jvm-packages/xgboost4j-spark/pom.xml:58-82]():
- `xgboost4j_2.12` (project dependency)
- `spark-core`, `spark-sql`, `spark-mllib` (all `provided` scope)

**xgboost4j-spark-gpu Dependencies** [jvm-packages/xgboost4j-spark-gpu/pom.xml:92-146]():
- `xgboost4j_2.12` and `xgboost4j-spark_2.12` (project dependencies)
- `rapids-4-spark` with classifier `${spark.rapids.classifier}` (provided)
- Spark components at version `${spark.version.gpu}`

**xgboost4j-flink Dependencies** [jvm-packages/xgboost4j-flink/pom.xml:42-63]():
- `xgboost4j_2.12` (project dependency)
- `flink-clients` at version `${flink.version}`
- `flink-ml-servable-core` at version `${flink-ml.version}`

**Sources:** [jvm-packages/xgboost4j/pom.xml:16-62](), [jvm-packages/xgboost4j-spark/pom.xml:58-82](), [jvm-packages/xgboost4j-spark-gpu/pom.xml:92-146](), [jvm-packages/xgboost4j-flink/pom.xml:42-63]()

## Dependency Shading Strategy

Both `xgboost4j-spark` and `xgboost4j-spark-gpu` modules use the `maven-shade-plugin` to create fat JARs that include the `xgboost4j` dependency. This avoids dependency conflicts when deploying to Spark clusters.

```mermaid
graph LR
    xgboost4j["xgboost4j_2.12.jar<br/>(Core library)"]
    spark_pom["xgboost4j-spark POM<br/>Dependency on xgboost4j"]
    shade["maven-shade-plugin<br/>Package phase"]
    shaded_jar["xgboost4j-spark_2.12.jar<br/>(Shaded JAR)<br/>Includes xgboost4j classes"]
    
    xgboost4j --> spark_pom
    spark_pom --> shade
    shade --> shaded_jar
```

### Spark Module Shading Configuration

[jvm-packages/xgboost4j-spark/pom.xml:24-43]():

```xml
<plugin>
    <groupId>org.apache.maven.plugins</groupId>
    <artifactId>maven-shade-plugin</artifactId>
    <configuration>
        <createDependencyReducedPom>true</createDependencyReducedPom>
        <useDependencyReducedPomInJar>true</useDependencyReducedPomInJar>
        <shadedArtifactAttached>false</shadedArtifactAttached>
        <artifactSet>
            <includes>
                <include>ml.dmlc:xgboost4j_${scala.binary.version}</include>
            </includes>
        </artifactSet>
    </configuration>
</plugin>
```

### Spark GPU Module Shading Configuration

The GPU module shades both `xgboost4j` and `xgboost4j-spark` at [jvm-packages/xgboost4j-spark-gpu/pom.xml:68-89]():

```xml
<artifactSet>
    <includes>
        <include>ml.dmlc:xgboost4j_${scala.binary.version}</include>
        <include>ml.dmlc:xgboost4j-spark_${scala.binary.version}</include>
    </includes>
</artifactSet>
```

**Sources:** [jvm-packages/xgboost4j-spark/pom.xml:24-43](), [jvm-packages/xgboost4j-spark-gpu/pom.xml:68-89]()

## Release and Deployment

### Release Profile Plugins

The `release` profile [jvm-packages/pom.xml:139-171]() configures standard plugins for artifact deployment:
- `maven-jar-plugin`: Creates javadoc JARs [jvm-packages/pom.xml:143-160]().
- `maven-release-plugin`: Manages submodule versioning and deployment goals [jvm-packages/pom.xml:161-171]().

### Release Preparation Script

The `dev/prepare_jvm_release.py` script automates the release process for different Scala versions and variants (CPU/GPU) [dev/prepare_jvm_release.py:22-28]().

1.  **Scala Version Switching**: Uses `ops/script/change_scala_version.py` to update all `pom.xml` files and artifact IDs for Scala 2.12 or 2.13 [dev/prepare_jvm_release.py:140-143]().
2.  **Binary Acquisition**: Downloads pre-built native binaries from S3 to ensure consistent release artifacts across platforms [dev/prepare_jvm_release.py:175-186]().
3.  **Deployment**: Executes `mvn deploy` with the `release` profile [dev/prepare_jvm_release.py:202-205]().

**Sources:** [dev/prepare_jvm_release.py:1-210](), [ops/script/change_scala_version.py:1-82]()

## Version Management

Version numbers are centrally managed:

1.  **Maven POM versions**: [jvm-packages/pom.xml:9]() defines `3.3.0-SNAPSHOT`.
2.  **C++ version config**: [include/xgboost/version_config.h:7-9]() defines `XGBOOST_VER_MAJOR 3`, `XGBOOST_VER_MINOR 3`, `XGBOOST_VER_PATCH 0`.
3.  **Python package version**: [python-package/xgboost/VERSION:1]() contains `3.3.0-dev`.

**Sources:** [jvm-packages/pom.xml:9](), [include/xgboost/version_config.h:7-9](), [python-package/xgboost/VERSION:1]()

---

# Page: CI/CD Pipeline and Release Process

# CI/CD Pipeline and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/workflows/cccl_nightly.yml](.github/workflows/cccl_nightly.yml)
- [.github/workflows/ci_configure.yml](.github/workflows/ci_configure.yml)
- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/jvm_tests.yml](.github/workflows/jvm_tests.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/misc.yml](.github/workflows/misc.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/python_tests.yml](.github/workflows/python_tests.yml)
- [.github/workflows/python_wheels_variants.yml](.github/workflows/python_wheels_variants.yml)
- [.github/workflows/python_wheels_winarm64.yml](.github/workflows/python_wheels_winarm64.yml)
- [.github/workflows/r_nold.yml](.github/workflows/r_nold.yml)
- [.github/workflows/r_tests.yml](.github/workflows/r_tests.yml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.github/workflows/sycl_tests.yml](.github/workflows/sycl_tests.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [doc/changes/v3.0.0.rst](doc/changes/v3.0.0.rst)
- [doc/contrib/ci.rst](doc/contrib/ci.rst)
- [doc/contrib/coding_guide.rst](doc/contrib/coding_guide.rst)
- [ops/pipeline/audit-cuda-wheel.sh](ops/pipeline/audit-cuda-wheel.sh)
- [ops/pipeline/build-cuda-impl.sh](ops/pipeline/build-cuda-impl.sh)
- [ops/pipeline/build-cuda.sh](ops/pipeline/build-cuda.sh)
- [ops/pipeline/build-python-wheels-cpu.sh](ops/pipeline/build-python-wheels-cpu.sh)
- [ops/pipeline/build-python-wheels-macos.sh](ops/pipeline/build-python-wheels-macos.sh)
- [ops/pipeline/build-variant-wheels.sh](ops/pipeline/build-variant-wheels.sh)
- [ops/pipeline/nightly-test-cccl-impl.sh](ops/pipeline/nightly-test-cccl-impl.sh)
- [ops/pipeline/nightly-test-cccl.sh](ops/pipeline/nightly-test-cccl.sh)
- [ops/pipeline/nightly-test-rmm-impl.sh](ops/pipeline/nightly-test-rmm-impl.sh)
- [ops/pipeline/nightly-test-rmm.sh](ops/pipeline/nightly-test-rmm.sh)
- [ops/pipeline/query-latest-cccl.sh](ops/pipeline/query-latest-cccl.sh)
- [ops/pipeline/query-latest-rmm.sh](ops/pipeline/query-latest-rmm.sh)
- [ops/pipeline/test-python-wheel.sh](ops/pipeline/test-python-wheel.sh)
- [ops/script/change_version.py](ops/script/change_version.py)
- [ops/script/changelog.py](ops/script/changelog.py)
- [ops/script/pypi_variants.py](ops/script/pypi_variants.py)
- [ops/script/release_artifacts.py](ops/script/release_artifacts.py)
- [ops/script/run_clang_tidy.py](ops/script/run_clang_tidy.py)
- [python-package/pyproject.toml](python-package/pyproject.toml)
- [python-package/pyproject.toml.in](python-package/pyproject.toml.in)
- [python-package/pyproject.toml.stub.in](python-package/pyproject.toml.stub.in)
- [python-package/xgboost/config.py](python-package/xgboost/config.py)

</details>



XGBoost utilizes a sophisticated CI/CD infrastructure based on GitHub Actions to manage its multi-language codebase and diverse hardware support (CPU, NVIDIA GPU, JVM, R). The pipeline automates building, testing, auditing, and artifact distribution across Linux, Windows, and macOS.

## Pipeline Architecture

The CI/CD system is organized into several specialized workflows that trigger on `push` to `master` or `release_*` branches, and on `pull_request` events. The infrastructure relies heavily on `sccache` for build acceleration and Amazon S3 for intermediate artifact storage and nightly build distribution.

### Core CI Components
*   **Workflow Orchestration**: Defined in `.github/workflows/main.yml`, `.github/workflows/python_tests.yml`, `.github/workflows/jvm_tests.yml`, and `.github/workflows/r_tests.yml`.
*   **Infrastructure Configuration**: The `ci-configure` job (using `.github/workflows/ci_configure.yml`) dynamically sets Docker registry credentials and image tags for subsequent jobs [.github/workflows/main.yml:22-26]().
*   **Artifact Management**: The `ops/pipeline/manage-artifacts.py` script handles uploading and downloading build artifacts (wheels, shared libraries, test binaries) to/from S3 buckets [.github/workflows/main.yml:136-140]().

### CI/CD Data Flow and Code Entities

The following diagram illustrates how the GitHub Action workflows interact with the scripts in the `ops/` directory to produce validated artifacts.

**CI/CD Execution Flow**
```mermaid
graph TD
    subgraph "GitHub Actions Workflow (.github/workflows/main.yml)"
        A["ci-configure"] --> B["build-cuda"]
        B --> C["audit-cuda-wheel"]
        C --> D["test-python-wheels"]
    end

    subgraph "Operations Scripts (ops/pipeline/)"
        B -->|"executes"| B1["build-cuda.sh"]
        C -->|"executes"| C1["audit-cuda-wheel.sh"]
        D -->|"executes"| D1["test-python-wheel.sh"]
        
        B1 -->|"calls"| M1["manage-artifacts.py upload"]
        C1 -->|"calls"| M2["manage-artifacts.py download"]
    end

    subgraph "Storage (Amazon S3)"
        M1 --> S3[("RUNS_ON_S3_BUCKET_CACHE")]
        S3 --> M2
    end
```
Sources: [.github/workflows/main.yml:22-140](), [.github/workflows/main.yml:165-171](), [ops/pipeline/manage-artifacts.py]()

## Multi-Platform Build and Test

### Python Wheel Pipeline
XGBoost produces multiple variants of Python wheels, including standard `xgboost`, `xgboost-cpu`, and GPU-specific variants.

1.  **Build**: Python wheels are built using `hatchling` as the backend, configured via `python-package/pyproject.toml` [.python-package/pyproject.toml:2-8]().
2.  **Variant Generation**: The script `ops/script/pypi_variants.py` is used to patch `pyproject.toml` to create different distribution names (e.g., adding the `-cpu` suffix) and manage dependencies like `nvidia-nccl-cu12` [.github/workflows/python_wheels_winarm64.yml:84-85]().
3.  **Auditing**: Linux wheels undergo auditing via `auditwheel` within `manylinux` containers to ensure glibc compatibility and to bundle necessary shared libraries [.github/workflows/main.yml:194-205]().

### JVM and R Packages
*   **JVM**: The pipeline builds `libxgboost4j.so` (Linux), `libxgboost4j.dylib` (macOS), and `xgboost4j.dll` (Windows). Linux builds target `glibc 2.17` via `manylinux2014` to ensure broad compatibility [.github/workflows/jvm_tests.yml:28-31]().
*   **R**: Tests are conducted across Windows (MinGW/autotools) and Ubuntu (CMake), including documentation checks and linting via `ops/script/lint_r.R` [.github/workflows/r_tests.yml:21-35](), [.github/workflows/r_tests.yml:120]().

## Artifact Management and Nightly Builds

XGBoost maintains a nightly build repository on S3. Artifacts from successful `master` branch builds are made public for users to test the latest features.

| Artifact Type | Storage Prefix | Target OS / Arch |
| :--- | :--- | :--- |
| Python Wheels | `python-package/dist/` | x86_64, aarch64, Win-ARM64 |
| JVM Libs | `lib/` | Linux, macOS (Intel/M1), Windows |
| Documentation | `xgboost-docs` bucket | HTML (Sphinx), JVM Javadoc, R Docs |

Sources: [.github/workflows/jvm_tests.yml:104-111](), [.github/workflows/python_wheels_winarm64.yml:64-71](), [.github/workflows/misc.yml:102-107]()

## Release Process

The release process is governed by scripts in the `ops/` directory that automate versioning and artifact collection.

### Version Management
The `ops/script/change_version.py` script is used to update version strings across the entire repository (C++ headers, `pyproject.toml`, `pom.xml`, etc.) during a release cycle.

### Release Artifact Collection
The `ops/script/release_artifacts.py` script assists in gathering all audited wheels and libraries for a specific release tag to be uploaded to PyPI, CRAN, and Maven Central.

**Release Entity Mapping**
```mermaid
graph LR
    subgraph "Release Scripts (ops/script/)"
        CV["change_version.py"]
        RA["release_artifacts.py"]
        PV["pypi_variants.py"]
    end

    subgraph "Project Metadata"
        PY["python-package/pyproject.toml"]
        POM["jvm-packages/pom.xml"]
        VER["VERSION file"]
    end

    CV -->|"updates"| PY
    CV -->|"updates"| POM
    CV -->|"updates"| VER
    
    PV -->|"generates"| PY
    RA -->|"collects"| WHL["*.whl (dist/)"]
```
Sources: [ops/script/change_version.py](), [ops/script/release_artifacts.py](), [ops/script/pypi_variants.py](), [python-package/pyproject.toml:18]()

## Security and Quality Gates

*   **Linting**: The CI runs `clang-tidy` for C++, `pylint` and `mypy` for Python, and `lintr` for R [.github/workflows/lint.yml:28-62]().
*   **Sanitizers**: CPU builds are regularly tested with AddressSanitizer (ASAN) and UndefinedBehaviorSanitizer (UBSAN) to catch memory errors and undefined behavior [.github/workflows/main.yml:44-48]().
*   **Supply Chain Security**: The `Scorecards` workflow (OSSF) runs weekly to analyze the repository for security best practices [.github/workflows/scorecards.yml:1-15]().

Sources: [.github/workflows/lint.yml:28-62](), [.github/workflows/main.yml:44-48](), [.github/workflows/scorecards.yml:1-15]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [R-package/DESCRIPTION](R-package/DESCRIPTION)
- [README.md](README.md)
- [demo/README.md](demo/README.md)
- [doc/.gitignore](doc/.gitignore)
- [doc/Makefile](doc/Makefile)
- [doc/python/python_api.rst](doc/python/python_api.rst)
- [doc/sphinx_util.py](doc/sphinx_util.py)
- [doc/tutorials/model.rst](doc/tutorials/model.rst)
- [include/xgboost/base.h](include/xgboost/base.h)
- [include/xgboost/c_api.h](include/xgboost/c_api.h)
- [include/xgboost/data.h](include/xgboost/data.h)
- [include/xgboost/gbm.h](include/xgboost/gbm.h)
- [include/xgboost/learner.h](include/xgboost/learner.h)
- [include/xgboost/version_config.h](include/xgboost/version_config.h)
- [jvm-packages/pom.xml](jvm-packages/pom.xml)
- [jvm-packages/xgboost4j-example/pom.xml](jvm-packages/xgboost4j-example/pom.xml)
- [jvm-packages/xgboost4j-flink/pom.xml](jvm-packages/xgboost4j-flink/pom.xml)
- [jvm-packages/xgboost4j-spark-gpu/pom.xml](jvm-packages/xgboost4j-spark-gpu/pom.xml)
- [jvm-packages/xgboost4j-spark/pom.xml](jvm-packages/xgboost4j-spark/pom.xml)
- [jvm-packages/xgboost4j/pom.xml](jvm-packages/xgboost4j/pom.xml)
- [python-package/xgboost/VERSION](python-package/xgboost/VERSION)
- [python-package/xgboost/__init__.py](python-package/xgboost/__init__.py)
- [python-package/xgboost/callback.py](python-package/xgboost/callback.py)
- [python-package/xgboost/collective.py](python-package/xgboost/collective.py)
- [python-package/xgboost/compat.py](python-package/xgboost/compat.py)
- [python-package/xgboost/core.py](python-package/xgboost/core.py)
- [python-package/xgboost/plotting.py](python-package/xgboost/plotting.py)
- [python-package/xgboost/sklearn.py](python-package/xgboost/sklearn.py)
- [python-package/xgboost/training.py](python-package/xgboost/training.py)
- [src/c_api/c_api.cc](src/c_api/c_api.cc)
- [src/collective/allgather.cc](src/collective/allgather.cc)
- [src/collective/allgather.h](src/collective/allgather.h)
- [src/collective/broadcast.cc](src/collective/broadcast.cc)
- [src/collective/comm.cc](src/collective/comm.cc)
- [src/collective/comm.h](src/collective/comm.h)
- [src/collective/comm_group.cc](src/collective/comm_group.cc)
- [src/collective/topo.h](src/collective/topo.h)
- [src/collective/tracker.cc](src/collective/tracker.cc)
- [src/common/device_helpers.cuh](src/common/device_helpers.cuh)
- [src/common/random.cc](src/common/random.cc)
- [src/common/random.h](src/common/random.h)
- [src/data/adapter.h](src/data/adapter.h)
- [src/data/data.cc](src/data/data.cc)
- [src/data/simple_dmatrix.cc](src/data/simple_dmatrix.cc)
- [src/data/simple_dmatrix.h](src/data/simple_dmatrix.h)
- [src/data/sparse_page_dmatrix.cc](src/data/sparse_page_dmatrix.cc)
- [src/data/sparse_page_dmatrix.h](src/data/sparse_page_dmatrix.h)
- [src/data/sparse_page_source.cc](src/data/sparse_page_source.cc)
- [src/data/sparse_page_source.h](src/data/sparse_page_source.h)
- [src/gbm/gblinear.cc](src/gbm/gblinear.cc)
- [src/gbm/gbtree.cc](src/gbm/gbtree.cc)
- [src/gbm/gbtree.h](src/gbm/gbtree.h)
- [src/learner.cc](src/learner.cc)
- [src/tree/param.h](src/tree/param.h)
- [src/tree/updater_colmaker.cc](src/tree/updater_colmaker.cc)
- [src/tree/updater_gpu_common.cuh](src/tree/updater_gpu_common.cuh)
- [src/tree/updater_gpu_hist.cu](src/tree/updater_gpu_hist.cu)
- [tests/cpp/c_api/test_c_api.cc](tests/cpp/c_api/test_c_api.cc)
- [tests/cpp/collective/test_worker.h](tests/cpp/collective/test_worker.h)
- [tests/cpp/common/test_device_helpers.cu](tests/cpp/common/test_device_helpers.cu)
- [tests/cpp/common/test_random.cc](tests/cpp/common/test_random.cc)
- [tests/cpp/data/test_adapter.cc](tests/cpp/data/test_adapter.cc)
- [tests/cpp/data/test_metainfo.cc](tests/cpp/data/test_metainfo.cc)
- [tests/cpp/data/test_simple_dmatrix.cc](tests/cpp/data/test_simple_dmatrix.cc)
- [tests/cpp/gbm/test_gbtree.cc](tests/cpp/gbm/test_gbtree.cc)
- [tests/cpp/test_learner.cc](tests/cpp/test_learner.cc)
- [tests/cpp/test_serialization.cc](tests/cpp/test_serialization.cc)
- [tests/cpp/tree/test_gpu_hist.cu](tests/cpp/tree/test_gpu_hist.cu)
- [tests/python/test_basic.py](tests/python/test_basic.py)
- [tests/python/test_basic_models.py](tests/python/test_basic_models.py)
- [tests/python/test_callback.py](tests/python/test_callback.py)
- [tests/python/test_early_stopping.py](tests/python/test_early_stopping.py)
- [tests/python/test_eval_metrics.py](tests/python/test_eval_metrics.py)
- [tests/python/test_plotting.py](tests/python/test_plotting.py)
- [tests/python/test_training_continuation.py](tests/python/test_training_continuation.py)
- [tests/python/test_with_sklearn.py](tests/python/test_with_sklearn.py)

</details>



This page provides definitions and technical implementation details for codebase-specific terms, jargon, and domain concepts used within the XGBoost project.

## Core Domain Concepts

### Booster
The fundamental model object in XGBoost. It represents the ensemble of weak learners (trees or linear models). In the C++ core, the `Learner` class manages a `GradientBooster` object which performs the actual boosting iterations [src/learner.cc:46-46](). In Python, the `Booster` class wraps the C API handle [python-package/xgboost/core.py:57-57]().

### DMatrix
The internal data structure used by XGBoost to store and manage training/testing datasets. It is optimized for memory efficiency and speed.
*   **SimpleDMatrix**: In-memory version for small to medium datasets [src/data/simple_dmatrix.cc:49-49]().
*   **SparsePageDMatrix**: External memory version that swaps data to disk using `SparsePage` [src/data/sparse_page_dmatrix.cc:37-37]().
*   **QuantileDMatrix**: A specialized DMatrix that stores pre-computed quantiles (histograms), significantly reducing memory usage for the `hist` tree method [python-package/xgboost/sklearn.py:61-61]().

### Objective Function (`ObjFunction`)
The mathematical function that the booster minimizes. It provides gradients ($g$) and Hessians ($h$) for each data point to the tree builders [include/xgboost/objective.h:53-53](). Built-in objectives include `reg:squarederror`, `binary:logistic`, and `multi:softmax`.

### Metric
A function used to evaluate the model's performance on a validation set (e.g., `auc`, `rmse`, `logloss`). Unlike the objective function, metrics do not drive the optimization directly but are used for monitoring and early stopping [include/xgboost/metric.h:52-52]().

## Technical Terms & Abbreviations

### Gpair (Gradient Pairs)
A structure or vector containing the first-order gradient ($g$) and second-order gradient (Hessian, $h$) for every row in the training data. This is the primary input to the tree construction algorithms [src/learner.cc:43-43]().

### Hist (Histogram-based Tree Building)
A tree construction method that groups continuous features into discrete bins (quantiles). This reduces the complexity of finding the best split from $O(n\_samples)$ to $O(n\_bins)$.
*   **QuantileHistMaker**: The CPU implementation [src/tree/updater_gpu_hist.cu:40-40]().
*   **GPUHistMaker**: The CUDA-accelerated implementation using `GPUHistMakerDevice` [src/tree/updater_gpu_hist.cu:80-80]().

### Ellpack
A memory-efficient format for storing binned features on the GPU. It stores feature indices in a dense matrix where each row has the same number of entries, facilitating high-throughput CUDA kernels [src/data/ellpack_page.h:30-30]().

### Base Score
The initial prediction value for all instances before boosting begins. By default, it is 0.5 [src/learner.cc:85-85]().

## System Architecture Diagrams

### Data Flow: From Raw Input to Tree Split
This diagram traces how raw data is transformed into the gradient pairs used to calculate splits in a tree.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input Data (NumPy/Pandas)"]
        B["Loss Calculation"]
        C["Finding Best Split"]
    end

    subgraph "Code Entity Space"
        A --> D["DMatrix / QuantileDMatrix"]
        D --> E["Learner::UpdateOneIter"]
        E --> F["ObjFunction::GetGradient"]
        F --> G["HostDeviceVector<GradientPair> (gpair)"]
        G --> H["TreeUpdater::Update"]
        H --> I["GPUHistMaker / QuantileHistMaker"]
        I --> J["RegTree (Model Update)"]
    end
```
**Sources:** [src/learner.cc:43-53](), [src/tree/updater_gpu_hist.cu:144-159](), [python-package/xgboost/core.py:58-61]()

### Component Interaction: Learner Orchestration
This diagram shows how the `Learner` class acts as the central coordinator between various subsystems.

```mermaid
graph LR
    subgraph "Learner Orchestrator"
        L["Learner (learner.cc)"]
    end

    subgraph "Subsystems"
        GBM["GradientBooster (gbm.h)"]
        OBJ["ObjFunction (objective.h)"]
        MET["Metric (metric.h)"]
        PRED["Predictor (predictor.h)"]
    end

    L -- "Calls" --> OBJ
    L -- "Orchestrates" --> GBM
    L -- "Evaluates" --> MET
    L -- "Infers" --> PRED
    
    GBM -- "Uses" --> TU["TreeUpdater"]
    TU -- "Updates" --> RT["RegTree"]
```
**Sources:** [src/learner.cc:43-57](), [include/xgboost/learner.h:1-20](), [include/xgboost/gbm.h:1-10]()

## Codebase Jargon

| Term | Definition | Relevant File(s) |
| :--- | :--- | :--- |
| **`bst_float`** | Typedef for the floating point precision used in the core (usually `float`). | [include/xgboost/base.h:39-39]() |
| **`bst_node_t`** | Typedef for tree node indices. | [src/tree/updater_gpu_hist.cu:96-96]() |
| **`ColumnSampler`** | Component that handles feature subsampling (`colsample_bytree`, `colsample_bylevel`). | [src/tree/updater_gpu_hist.cu:84-84]() |
| **`InteractionConstraint`** | Rules that restrict which features can appear in the same tree branch. | [src/tree/updater_gpu_hist.cu:138-138]() |
| **`EarlyStopping`** | A training callback that halts iteration if a metric stops improving. | [python-package/xgboost/callback.py:26-26]() |
| **`ProxyDMatrix`** | A lightweight wrapper used during prediction to avoid full data copying. | [src/c_api/c_api.cc:30-30]() |

## Build and Environment Symbols

*   **`USE_CUDA`**: CMake flag to enable NVIDIA GPU support [jvm-packages/pom.xml:58-58]().
*   **`USE_OPENMP`**: CMake flag to enable multi-threading on CPU [jvm-packages/pom.xml:59-59]().
*   **`XGBOOST_VER_MAJOR`**: Macro defining the current major version of the library [src/c_api/c_api.cc:51-51]().
*   **`DMLC_REGISTRY`**: A macro system used to register plugins like objectives, metrics, and updaters without modifying the core `Learner` class [src/data/data.cc:7-7]().

**Sources:** [src/learner.cc:1-150](), [src/tree/updater_gpu_hist.cu:1-170](), [python-package/xgboost/core.py:1-100](), [jvm-packages/pom.xml:1-120](), [src/c_api/c_api.cc:1-150]().