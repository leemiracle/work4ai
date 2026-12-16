<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/xgboost · page 8 Glossary · fetched 2026-11-19 -->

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