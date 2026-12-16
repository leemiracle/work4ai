<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/xgboost · page 2 Core C++ Implementation · fetched 2026-11-19 -->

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

