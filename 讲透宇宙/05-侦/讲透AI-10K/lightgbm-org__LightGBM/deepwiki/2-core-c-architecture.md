<!-- source: DeepWiki mcp.deepwiki.com · repo lightgbm-org/LightGBM · page 2 Core C++ Architecture · fetched 2026-11-19 -->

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

