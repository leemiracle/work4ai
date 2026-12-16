<!-- source: DeepWiki mcp.deepwiki.com · repo scikit-learn/scikit-learn · page 8 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/metadata_routing.rst](doc/metadata_routing.rst)
- [doc/modules/array_api.rst](doc/modules/array_api.rst)
- [doc/whats_new/v1.4.rst](doc/whats_new/v1.4.rst)
- [doc/whats_new/v1.6.rst](doc/whats_new/v1.6.rst)
- [examples/miscellaneous/plot_metadata_routing.py](examples/miscellaneous/plot_metadata_routing.py)
- [sklearn/metrics/_regression.py](sklearn/metrics/_regression.py)
- [sklearn/metrics/tests/test_common.py](sklearn/metrics/tests/test_common.py)
- [sklearn/metrics/tests/test_regression.py](sklearn/metrics/tests/test_regression.py)
- [sklearn/tests/metadata_routing_common.py](sklearn/tests/metadata_routing_common.py)
- [sklearn/tests/test_metadata_routing.py](sklearn/tests/test_metadata_routing.py)
- [sklearn/tests/test_metaestimators_metadata_routing.py](sklearn/tests/test_metaestimators_metadata_routing.py)
- [sklearn/utils/_array_api.py](sklearn/utils/_array_api.py)
- [sklearn/utils/_metadata_requests.py](sklearn/utils/_metadata_requests.py)
- [sklearn/utils/tests/test_array_api.py](sklearn/utils/tests/test_array_api.py)

</details>



This document provides an overview of advanced functionality and experimental features in scikit-learn that extend beyond the core machine learning algorithms and basic data processing capabilities. These features enable sophisticated workflows, multi-backend execution, and explicit control over parameter passing in complex estimator hierarchies.

Scikit-learn's advanced features are designed to:
- Enable fine-grained control over parameter routing in meta-estimators.
- Support execution on different hardware backends (GPU, TPU) via array libraries.
- Provide a standardized framework for monitoring training progress via callbacks.
- Support experimental functionality that may evolve in future releases.

For foundational concepts, see [Core Foundation & API Design](#2). For standard machine learning workflows, see [Model Evaluation & Selection](#5).

## Overview of Advanced Features

Scikit-learn's advanced features fall into four main categories:

### 1. Metadata Routing System
A framework for explicit control over how metadata parameters (like `sample_weight`, `groups`, or custom parameters) flow through meta-estimators and pipelines. This system solves the problem of passing auxiliary data through complex estimator hierarchies.

**Key capabilities:**
- Explicit declaration of metadata requirements using `set_{method}_request()`.
- Automatic routing of metadata through meta-estimators via `MetadataRouter` [sklearn/utils/_metadata_requests.py:46-55]().
- Support for parameter aliasing and conditional routing [sklearn/utils/_metadata_requests.py:37-44]().

**Detailed documentation:** See [Metadata Routing](#8.1) for implementation details, API reference, and usage examples.

### 2. Array API Support
Compatibility with the [Array API standard](https://data-apis.org/array-api/latest/), enabling scikit-learn estimators to execute on different array libraries (NumPy, CuPy, PyTorch, dpnp) without code changes. This allows models to run on GPUs and other accelerators [doc/modules/array_api.rst:9-16]().

**Key capabilities:**
- Transparent execution on different hardware (CPU, GPU, TPU, MPS) [doc/modules/array_api.rst:42-55]().
- Support for multiple array backends through a unified interface via `get_namespace` [sklearn/utils/_array_api.py:92]().
- Device-aware computation and utility for moving estimators between devices using `move_estimator_to` [sklearn/utils/_array_api.py:657-659]().

**Detailed documentation:** See [Array API Support](#8.2) for compatibility matrix, configuration, and examples.

### 3. Callback Framework
A new standardized framework for monitoring and interacting with the training process of estimators. It provides protocols for logging, progress bars, and early stopping.

**Key capabilities:**
- `FitCallback` and `AutoPropagatedCallback` protocols for consistent monitoring.
- Integration with standard utilities like `ProgressBar` and `ScoringMonitor`.
- Support for custom user-defined callbacks to inspect intermediate model states.

**Detailed documentation:** See [Callback Framework](#8.3) for details on the `sklearn.callback` module.

### 4. Specialized Estimators and Imputation
Advanced strategies for handling missing values and calibrating model outputs.

**Key capabilities:**
- Multivariate imputation via `IterativeImputer` [sklearn/tests/test_metaestimators_metadata_routing.py:26]().
- Probability calibration using `CalibratedClassifierCV` [sklearn/tests/test_metaestimators_metadata_routing.py:9]().
- Handling read-only inputs in `TargetEncoder` [doc/whats_new/v1.4.rst:180-184]().

**Detailed documentation:** See [Imputation, Calibration, and Specialized Estimators](#8.4).

## Feature Interaction and Architecture

The advanced features in scikit-learn work together to enable flexible, high-performance workflows:

### Advanced Features Architecture Diagram

```mermaid
graph TB
    subgraph UserSpace["Natural Language Space (User Intent)"]
        UserIntent["'I want to run my Pipeline on a GPU with Sample Weights'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Config["sklearn.set_config(array_api_dispatch=True, enable_metadata_routing=True)"]
        Pipe["sklearn.pipeline.Pipeline"]
        MetaRouter["sklearn.utils.metadata_routing.MetadataRouter"]
        ArrayAPI["sklearn.utils._array_api.get_namespace"]
        DeviceMove["sklearn.utils._array_api.move_to"]
    end
    
    subgraph Execution["Execution Layer"]
        Torch["torch.Tensor (CUDA/MPS)"]
        CuPy["cupy.ndarray"]
        NumPy["numpy.ndarray"]
    end
    
    UserIntent -.-> Config
    Config --> Pipe
    Pipe --> MetaRouter
    Pipe --> ArrayAPI
    MetaRouter --> DeviceMove
    ArrayAPI --> Torch
    ArrayAPI --> CuPy
    ArrayAPI --> NumPy
```
**Sources:** [sklearn/utils/_metadata_requests.py:12-24](), [sklearn/utils/_array_api.py:1-25](), [doc/modules/array_api.rst:62-75]()

### Interaction Between Advanced Features

| Feature | Enables | Works With | Configuration |
|---------|---------|------------|---------------|
| **Metadata Routing** | Parameter passing in meta-estimators | `Pipeline`, `GridSearchCV`, `VotingClassifier` | `set_config(enable_metadata_routing=True)` [doc/metadata_routing.rst:12-17]() |
| **Array API Support** | GPU/TPU execution | `PCA`, `LogisticRegression`, `LinearDiscriminantAnalysis` | `set_config(array_api_dispatch=True)` [doc/modules/array_api.rst:62-64]() |
| **Callbacks** | Training monitoring | `fit` methods of supported estimators | `CallbackSupportMixin` |

**Sources:** [doc/metadata_routing.rst:82-96](), [doc/modules/array_api.rst:158-166](), [sklearn/utils/_metadata_requests.py:160-171]()

## Enabling Advanced Features

### Configuration Methods

Advanced features are often experimental and must be enabled through configuration:

**1. Runtime Configuration**
Use `sklearn.set_config()` or `config_context()` [sklearn/utils/tests/test_array_api.py:11]():

```python
import sklearn
from sklearn import config_context

# Enable globally
sklearn.set_config(enable_metadata_routing=True, array_api_dispatch=True)

# Scoped enabling
with config_context(array_api_dispatch=True):
    # Array API dispatch active here
    pass
```
**Sources:** [doc/metadata_routing.rst:12-17](), [doc/modules/array_api.rst:112-114]()

**2. Environment Variables**
For Array API support, `SCIPY_ARRAY_API=1` must be set before importing `scipy` or `sklearn` [sklearn/utils/_array_api.py:181-187]().

### Metadata Routing Workflow

The routing mechanism uses a `MetadataRouter` to align requested parameters between callers (e.g., `fit`) and callees (e.g., a sub-estimator's `fit`) [sklearn/utils/_metadata_requests.py:49-55]().

```mermaid
graph LR
    subgraph "Routing Logic"
        User["User: .set_fit_request(sample_weight=True)"]
        Process["process_routing()"]
        Request["MetadataRequest"]
        Router["MetadataRouter"]
    end

    subgraph "Code Entities"
        BaseEst["sklearn.base.BaseEstimator"]
        ReqMeth["sklearn.utils._metadata_requests.RequestMethod"]
    end

    User --> ReqMeth
    ReqMeth --> BaseEst
    BaseEst --> Request
    Request --> Router
    Router --> Process
```
**Sources:** [sklearn/utils/_metadata_requests.py:7-18](), [sklearn/utils/_metadata_requests.py:90-96](), [sklearn/tests/test_metadata_routing.py:46-53]()

## Supported Estimators for Array API

Estimators updated for Array API support can accept inputs from libraries like PyTorch or CuPy and return outputs in the same namespace [doc/modules/array_api.rst:125-129]().

| Category | Supported Entities |
|----------|-------------------|
| **Linear Models** | `LogisticRegression`, `Ridge` |
| **Decomposition** | `PCA` (full, randomized), `Nystroem` |
| **Metrics** | `accuracy_score`, `mean_squared_error`, `cosine_similarity` |
| **Preprocessing** | `MaxAbsScaler`, `StandardScaler`, `LabelEncoder` |

**Sources:** [doc/modules/array_api.rst:158-180](), [doc/whats_new/v1.6.rst:118-187](), [sklearn/metrics/tests/test_common.py:88-96]()

## Error Handling and Validation

The advanced features introduce specific validation logic:
- **Device Consistency**: Inputs to `predict` or `transform` must use the same device as `fit` [doc/modules/array_api.rst:128-135]().
- **Explicit Routing**: If metadata is passed to a meta-estimator but not requested by sub-estimators, `UnsetMetadataPassedError` is raised [doc/metadata_routing.rst:109-114]().

**Sources:** [sklearn/utils/_metadata_requests.py:108](), [sklearn/utils/_array_api.py:135-149]()

---

