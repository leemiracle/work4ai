<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/xgboost · page 1 Overview · fetched 2026-11-19 -->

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

