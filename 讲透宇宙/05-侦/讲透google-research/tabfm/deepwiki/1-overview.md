<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tabfm · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [tabfm/__init__.py](tabfm/__init__.py)

</details>



TabFM (Tabular Foundation Model) is a library designed for zero-shot classification and regression on tabular datasets with mixed column types [README.md:1-3](). It addresses the traditional need for extensive per-dataset model training by leveraging **In-Context Learning (ICL)**. In this paradigm, the model treats training data as "context" to make instant predictions on new samples without updating any internal parameters at inference time [README.md:5-5]().

The repository provides a scikit-learn compatible interface, allowing it to drop into existing data science workflows while supporting multiple high-performance backends (JAX and PyTorch) [README.md:3-3, 58-71]().

## Key Design Principles

TabFM is built around three core pillars that ensure it is both easy to use and technically robust:

1.  **In-Context Learning (ICL):** Unlike standard gradient-boosted trees or neural networks that require a `fit` step to optimize weights, TabFM uses a transformer architecture to learn the relationship between features and targets directly from the provided context samples [README.md:5-5]().
2.  **Scikit-Learn Compatibility:** The library exposes `TabFMClassifier` and `TabFMRegressor` classes [tabfm/__init__.py:30-30](). These follow the standard `fit(X, y)` and `predict(X)` API, making them compatible with the broader Python data ecosystem [README.md:88-92]().
3.  **Multi-Backend Support:** TabFM supports both **JAX/Flax (NNX)** and **PyTorch** [README.md:13-34](). This allows users to leverage JAX for high-performance TPU/GPU execution or PyTorch for integration into existing Torch-based pipelines [tabfm/__init__.py:17-28]().

## System Architecture

The following diagram illustrates how TabFM bridges the gap between high-level scikit-learn API calls and the underlying neural network backends.

### Logical Flow: API to Backend

```mermaid
graph TD
    subgraph "Natural Language Space (User API)"
        A["User Script"] -- "fit(X_train, y_train)" --> B["TabFMClassifier / TabFMRegressor"]
        A -- "predict(X_test)" --> B
    end

    subgraph "Code Entity Space (Core Logic)"
        B --> C["classifier_and_regressor.py"]
        C --> D["PreprocessingPipeline"]
        D --> E["EnsembleGenerator"]
    end

    subgraph "Backend Space (Neural Network)"
        E --> F{"Backend Selector"}
        F -- "JAX" --> G["tabfm_v1_0_0_jax.load()"]
        F -- "PyTorch" --> H["tabfm_v1_0_0_pytorch.load()"]
        G --> I["jax/model.py"]
        H --> J["pytorch/model.py"]
    end
```
**Sources:** [tabfm/src/classifier_and_regressor.py:1-30](), [README.md:53-113](), [tabfm/__init__.py:17-30]()

## Repository Organization

The repository is structured to separate the high-level API from the backend-specific implementations and evaluation tools.

| Directory / File | Description |
| :--- | :--- |
| `tabfm/src/` | Core source code including the scikit-learn wrappers. |
| `tabfm/src/jax/` | JAX/Flax NNX implementation, model definitions, and checkpointing logic. |
| `tabfm/src/pytorch/` | PyTorch port of the model architecture and weight loading utilities. |
| `examples/` | Runnable scripts demonstrating basic classification and regression. |
| `results/` | Pre-computed evaluation results on the TabArena benchmark. |

### Component Mapping

The diagram below maps the internal system components to their specific code entities, showing how data flows from raw DataFrames to the Foundation Model.

```mermaid
graph LR
    subgraph "Data Transformation"
        DF["pd.DataFrame"] --> T["TransformToNumerical"]
        T --> PP["PreprocessingPipeline"]
    end

    subgraph "Model Execution"
        PP --> EG["EnsembleGenerator"]
        EG --> FM["TabFM Model Entity"]
        
        subgraph "Backends"
            FM --> JAX["jax/model.py:TabFM"]
            FM --> PT["pytorch/model.py:TabFM"]
        end
    end

    subgraph "In-Context Context"
        JAX --> ICL["In-Context Learning Stack"]
        PT --> ICL
    end
```
**Sources:** [tabfm/src/classifier_and_regressor.py:1-50](), [README.md:139-155](), [tabfm/__init__.py:1-35]()

## Next Steps

To get started with TabFM, please refer to the following guides:

*   **[Getting Started: Installation and Configuration](#1.1)**: Instructions for installing the library with specific backends (JAX vs. PyTorch) and managing dependencies.
*   **[Quick-Start Examples](#1.2)**: A walkthrough of the example scripts to help you run your first classification or regression task.

---

