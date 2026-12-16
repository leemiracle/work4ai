# Page: Overview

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

# Page: Getting Started: Installation and Configuration

# Getting Started: Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page provides a detailed guide for setting up the TabFM environment. TabFM is designed as a flexible tabular foundation model that supports multiple execution backends (JAX and PyTorch) and integrates seamlessly with the scikit-learn ecosystem.

## Installation Overview

TabFM utilizes `flit` as its build backend [pyproject.toml:90-94]() and manages dependencies through a combination of `pyproject.toml` for logical groupings and `requirements.txt` for exact environment pinning.

### Dependency Strategy
The project maintains two levels of dependency definitions:
1.  **Floating/Logical Dependencies**: Defined in `pyproject.toml`, these specify minimum versions and known incompatibilities (e.g., `jaxtyping<0.3` to maintain compatibility with `typeguard<3`) [pyproject.toml:25-34]().
2.  **Pinned Dependencies**: The `requirements.txt` file contains a fully frozen environment generated via `pip-compile` for Python 3.11, ensuring reproducibility across different installations [requirements.txt:1-5]().

### Build and Data Flow Diagram
The following diagram illustrates how the installation process interacts with the build system and external repositories.

**Installation and Build Architecture**
```mermaid
graph TD
    subgraph "LocalEnvironment" [Local Environment]
        PI["pip install -e .[extras]"]
        FLIT["flit_core.buildapi"]
        ENV["Python 3.11 VirtualEnv"]
    end

    subgraph "Configuration" [Configuration Files]
        PYPROJ["pyproject.toml"]
        REQ["requirements.txt"]
    end

    subgraph "RemoteResources" [Remote Resources]
        PYPI["PyPI (jax, torch, etc.)"]
        HF["Hugging Face Hub (Model Weights)"]
    end

    PI --> PYPROJ
    PI --> REQ
    PYPROJ --> FLIT
    FLIT --> ENV
    ENV -- "tabfm_v1_0_0.load()" --> HF
    REQ -. "pinned versions" .-> PYPI
```
Sources: [pyproject.toml:90-94](), [requirements.txt:2-5](), [README.md:11-35]()

---

## Optional Dependency Groups (Extras)

TabFM uses `optional-dependencies` to keep the base installation light. Users must specify at least one backend (`jax` or `pytorch`) to use the model.

| Extra | Purpose | Key Packages |
| :--- | :--- | :--- |
| `jax` | Default high-performance backend. | `jax`, `flax>=0.12.7`, `orbax-checkpoint`, `chex` |
| `pytorch` | Alternative backend for PyTorch ecosystems. | `torch` |
| `cuda` | GPU support for JAX. | `jax[cuda12]` |
| `examples` | Support for TabArena and OpenML scripts. | `openml` |
| `dev` | Development and CI/CD tools. | `pytest`, `pytest-xdist`, `pylint`, `pyink` |

Sources: [pyproject.toml:45-81]()

---

## Step-by-Step Environment Setup

### 1. Clone the Repository
```bash
git clone https://github.com/google-research/tabfm.git
cd tabfm
```

### 2. Install with Backend Selection
The core functionality requires choosing between JAX and PyTorch.

**JAX Installation (CPU):**
```bash
pip install -e .[jax]
```
*Note: This installs `flax` with the modern `nnx` API support [pyproject.toml:50]().*

**JAX Installation (GPU):**
```bash
pip install -e .[jax,cuda]
```
*Note: This pulls the CUDA 12 plugin and NVIDIA libraries [pyproject.toml:79-81]().*

**PyTorch Installation:**
```bash
pip install -e .[pytorch]
```
*Note: For GPU support in PyTorch, it is recommended to install the appropriate `torch` wheel for your CUDA version manually before installing TabFM [README.md:35]().*

### 3. Development Setup
To run tests or contribute to the codebase, install the development extras:
```bash
pip install -e .[dev,jax,pytorch]
```
This enables `pytest` for running the test suite and `pyink` for Google-style code formatting [pyproject.toml:62-67](), [pyproject.toml:83-89]().

Sources: [README.md:11-35](), [pyproject.toml:45-81]()

---

## Configuration and Weights

TabFM does not require manual configuration files for model weights. Instead, it utilizes the `huggingface-hub` [pyproject.toml:33]() to fetch pre-trained parameters automatically during the first call to the `load()` factory.

**Weight Loading Logic**
```mermaid
graph LR
    subgraph "UserCode" [User Code]
        CALL["tabfm_v1_0_0.load()"]
    end

    subgraph "LibraryLogic" [tabfm_v1_0_0_jax / tabfm_v1_0_0_pytorch]
        HF_DL["snapshot_download"]
        ORBAX["Orbax / Torch Load"]
    end

    subgraph "ModelStorage" [Hugging Face]
        REPO["google-research/tabfm-v1-0-0"]
    end

    CALL --> HF_DL
    HF_DL -- "fetch weights" --> REPO
    HF_DL --> ORBAX
    ORBAX --> MODEL["Ready Model Instance"]
```
Sources: [README.md:49-51](), [pyproject.toml:33](), [requirements.txt:54]()

---

## Verifying the Installation

To verify that the installation and the chosen backend are working correctly, you can run the provided example scripts.

**Classification Verification:**
```bash
# Verify JAX/PyTorch installation
python examples/classification_example.py
```
This script initializes a `TabFMClassifier` and performs a fit/predict cycle on a small synthetic dataset [README.md:141-149]().

**Regression Verification:**
```bash
python examples/regression_example.py
```

### Running the Test Suite
Tests can be executed via `unittest` or `pytest`.
```bash
# Using unittest
PYTHONPATH=. python3 -m unittest discover -s tabfm/src/ -p "*_test.py"

# Using Bazel (if installed)
bazel test //...
```
Sources: [README.md:159-175]()

---

# Page: Quick-Start Examples

# Quick-Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/classification_example.py](examples/classification_example.py)
- [examples/regression_example.py](examples/regression_example.py)
- [examples/tabarena_classification_example.py](examples/tabarena_classification_example.py)
- [examples/tabarena_regression_example.py](examples/tabarena_regression_example.py)

</details>



This page provides a technical walkthrough of the example scripts provided in the TabFM repository. These scripts demonstrate the minimal implementation required to use TabFM for classification and regression tasks using both synthetic data and real-world benchmarks from TabArena.

## Overview of Example Scripts

TabFM provides four primary example scripts designed to showcase the library's scikit-learn compatible API and its dual-backend support (JAX and PyTorch).

| Script | Purpose | Key Features |
| :--- | :--- | :--- |
| `classification_example.py` | Basic classification | Minimal `fit`/`predict_proba` pattern with dummy data. |
| `regression_example.py` | Basic regression | Minimal `fit`/`predict` pattern with dummy data. |
| `tabarena_classification_example.py` | Benchmarking classification | Evaluation on OpenML tasks using "default" and "ensemble" presets. |
| `tabarena_regression_example.py` | Benchmarking regression | Evaluation on OpenML tasks using "default" and "ensemble" presets. |

Sources: [examples/classification_example.py:15-20](), [examples/regression_example.py:15-20](), [examples/tabarena_classification_example.py:15-27](), [examples/tabarena_regression_example.py:15-28]()

## Minimal Fit/Predict Pattern

The core workflow for using TabFM follows the standard scikit-learn estimator contract. Users initialize a model, wrap it in a `TabFMClassifier` or `TabFMRegressor`, and call `.fit()` followed by `.predict()`.

### Data Flow Diagram: Minimal Pattern
The following diagram illustrates how raw data is processed through the TabFM high-level API.

"TabFM Data Flow: Raw Data to Prediction"
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputData["Raw Pandas DataFrame (X)"]
        Labels["Target Labels (y)"]
    end

    subgraph "Code Entity Space"
        Estimator["tabfm.TabFMClassifier / tabfm.TabFMRegressor"]
        Backend["tabfm_v1_0_0_jax.load() / tabfm_v1_0_0_pytorch.load()"]
        FitCall["clf.fit(X_train, y_train)"]
        PredictCall["clf.predict_proba(X_test)"]
    end

    InputData --> FitCall
    Labels --> FitCall
    Backend --> Estimator
    Estimator --> FitCall
    FitCall --> PredictCall
    PredictCall --> Result["np.ndarray (Predictions)"]
```
Sources: [examples/classification_example.py:22-55](), [examples/regression_example.py:22-49]()

### Implementation Detail
In `classification_example.py`, the `run_example` function demonstrates the sequence:
1.  **Model Loading**: The model is loaded via `tabfm.tabfm_v1_0_0_jax.load` [examples/classification_example.py:26]().
2.  **Initialization**: A `TabFMClassifier` is instantiated with the loaded model [examples/classification_example.py:32]().
3.  **Fitting**: The `.fit()` method is called with a `pd.DataFrame` containing mixed types (numerical and categorical) and a target array [examples/classification_example.py:51]().
4.  **Inference**: `.predict_proba()` returns a NumPy array of class probabilities [examples/classification_example.py:54]().

## Backend Selection

TabFM supports both JAX and PyTorch backends. The example scripts provide commented-out options to switch between them.

*   **JAX (Default)**: Loaded via `tabfm.tabfm_v1_0_0_jax.load(model_type=...)` [examples/tabarena_classification_example.py:99]().
*   **PyTorch**: Loaded via `tabfm.tabfm_v1_0_0_pytorch.load(model_type=...)` [examples/tabarena_classification_example.py:102]().

Both backends return a model object that is consumed by the same high-level `TabFMClassifier` or `TabFMRegressor` wrappers, ensuring backend-agnostic user code.

Sources: [examples/tabarena_classification_example.py:97-103](), [examples/tabarena_regression_example.py:86-92]()

## TabArena Benchmarking Examples

The `tabarena_*.py` scripts demonstrate how to evaluate TabFM on real-world datasets from OpenML and compare the "default" vs "ensemble" presets.

### Preset Comparison
The scripts compare two configurations:
1.  **Default**: Uses `TabFMClassifier(model=model)` which performs uniform logit averaging across the model's internal heads [examples/tabarena_classification_example.py:108]().
2.  **Ensemble**: Uses the `.ensemble()` factory method, which enables feature crosses, SVD features, NNLS-weighted blending, and probability calibration [examples/tabarena_classification_example.py:112]().

### Evaluation Metrics
The examples use `sklearn.metrics` to calculate performance:
*   **Classification**: ROC AUC (using `ovr` macro for multiclass) and Log Loss [examples/tabarena_classification_example.py:74-83]().
*   **Regression**: RMSE, $R^2$, and MAE [examples/tabarena_regression_example.py:71-73]().

### System Architecture: TabArena Evaluation
This diagram bridges the evaluation logic to the underlying code components.

"TabArena Evaluation Architecture"
```mermaid
graph LR
    subgraph "Natural Language Space"
        OpenML["OpenML Task (TASK_ID)"]
        Metrics["Performance Metrics"]
    end

    subgraph "Code Entity Space"
        LoadFold["_load_fold_0()"]
        Evaluate["_evaluate()"]
        DefaultClf["TabFMClassifier()"]
        EnsembleClf["TabFMClassifier.ensemble()"]
        MetricsAPI["sklearn.metrics"]
    end

    OpenML --> LoadFold
    LoadFold --> Evaluate
    DefaultClf --> Evaluate
    EnsembleClf --> Evaluate
    Evaluate --> MetricsAPI
    MetricsAPI --> Metrics
```
Sources: [examples/tabarena_classification_example.py:38-84](), [examples/tabarena_regression_example.py:39-74]()

## Key Functions and Data Handling

### Automatic Label Encoding
In classification tasks, TabFM handles raw string or categorical labels internally. In `tabarena_classification_example.py`, the `_load_fold_0` function returns raw OpenML values [examples/tabarena_classification_example.py:44](). The `TabFMClassifier` encodes these internally and exposes the original labels via the `.classes_` attribute [examples/tabarena_classification_example.py:71]().

### Categorical Feature Routing
For regression, `tabarena_regression_example.py` notes that Pandas `category` columns are handled natively by the internal `CategoricalOrdinalEncoder`, while the target is coerced to numeric via standard scikit-learn checks [examples/tabarena_regression_example.py:42-46]().

Sources: [examples/tabarena_classification_example.py:41-56](), [examples/tabarena_regression_example.py:42-59]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tabfm/__init__.py](tabfm/__init__.py)
- [tabfm/src/jax/tabfm_v1_0_0.py](tabfm/src/jax/tabfm_v1_0_0.py)
- [tabfm/src/pytorch/model.py](tabfm/src/pytorch/model.py)

</details>



TabFM is a foundation model for tabular data built on the **In-Context Learning (ICL)** paradigm. Unlike traditional tabular models that require gradient-based fine-tuning for every new dataset, TabFM performs inference by consuming a "context" of labeled examples (the training set) to predict targets for unlabeled "query" examples (the test set) in a single forward pass.

The architecture is implemented in both JAX/Flax and PyTorch, sharing a hierarchical transformer design that balances the need to model complex feature interactions with the computational constraints of large-scale tabular context.

## In-Context Learning Paradigm

TabFM treats a tabular dataset as a sequence of examples. The input to the model is a set of context rows $(X_{ctx}, Y_{ctx})$ and query rows $(X_{qry})$. The model learns a conditional distribution $P(Y_{qry} | X_{ctx}, Y_{ctx}, X_{qry})$ across the entire context window.

For details on the high-level wrappers that manage this process, see [Scikit-Learn Interface: Classifiers and Regressors](#3).

## Three-Tier Transformer Design

The model processes tabular data through a specialized three-tier transformer architecture. This hierarchy is designed to handle the permutation invariance of features and the varying lengths of tabular context.

### 1. Column Interaction (Feature Space)
Individual cells are first expanded into a high-dimensional space. The `ColEmbedding` module uses a **SetTransformer** (specifically `InducedSelfAttentionBlock` or ISAB) to allow features within a single row to interact. This stage produces a fixed-size representation for each row, regardless of the number of input columns.
*   **Key Component**: `CellEmbedder` (Fourier expansion for numerical values).
*   **Attention**: `InducedSelfAttentionBlock` (ISAB) to keep complexity linear with respect to the number of features.

### 2. Row Interaction (Local Context)
Once column-wise features are aggregated, the model performs row-level attention. This stage uses **Rotary Positional Embeddings (RoPE)** and special `CLS` tokens to capture relationships between nearby rows in the context window.
*   **Key Component**: `RowInteraction` module.
*   **Mechanism**: Uses `row_num_cls` tokens (default 8) to summarize row information.

### 3. ICL Attention (Global Context)
The final tier is the `ICLearning` predictor stack. This is a deep transformer (24 blocks) that performs attention across the entire context sequence. It integrates the embedded query rows with the labeled context rows to produce the final predictions.
*   **Key Component**: `ICLearning` stack.
*   **Depth**: 24 transformer blocks using `RMSNorm`, `SwiGLU` activations, and `PerDimScale`.

For a deep dive into these components, see [Model Architecture: Transformer Design](#2.1).

## System Flow: Data to Prediction

The following diagram illustrates how data flows through the system entities, bridging the scikit-learn API to the underlying transformer blocks.

**TabFM Data Flow Diagram**
```mermaid
graph TD
    subgraph "Scikit-Learn Interface"
        A["TabFMClassifier / TabFMRegressor"] --> B["PreprocessingPipeline"]
        B --> C["EnsembleGenerator"]
    end

    subgraph "Core Architecture (Natural Language to Code)"
        C -->|"Tensors (x, y, mask)"| D["TabFM.forward()"]
        D --> E["CellEmbedder"]
        E --> F["ColEmbedding (ISAB)"]
        F --> G["RowInteraction (RoPE)"]
        G --> H["ICLearning (24 Blocks)"]
        H --> I["Output Head (Logits/Values)"]
    end

    subgraph "Backend Execution"
        I --> J["JAX (model.py)"]
        I --> K["PyTorch (pytorch/model.py)"]
    end
```
Sources: [tabfm/src/classifier_and_regressor.py:1-100](), [tabfm/src/jax/model.py:644-710](), [tabfm/src/pytorch/model.py:15-25]()

## Backend Implementations

TabFM provides two functionally equivalent backends. While they share the same architectural logic, they are optimized for different ecosystems.

### JAX Backend
The primary implementation uses **Flax NNX**. It is optimized for high-performance training and inference on TPUs and GPUs. It utilizes `orbax` for checkpointing and `memory_efficient_attention` (Flash Attention) to handle large context windows.
*   **Factory**: `tabfm.src.jax.tabfm_v1_0_0.load()`
*   **Key Features**: JIT compilation, NamedSharding for multi-device parallelism.

For details, see [JAX Backend](#2.2).

### PyTorch Backend
A faithful port of the JAX architecture to `torch.nn.Module`. This backend is designed for users who prefer the PyTorch ecosystem or require integration with PyTorch-based deployment pipelines. It includes specific numerical parity features like `RoPE` frequency buffers to match JAX outputs exactly.
*   **Factory**: `tabfm.src.pytorch.tabfm_v1_0_0.load()`
*   **Key Features**: Eager execution, FFN/Cell chunking to prevent Out-Of-Memory (OOM) errors on large datasets.

For details, see [PyTorch Backend](#2.3).

**Backend Class Association**
```mermaid
graph LR
    subgraph "JAX Entities"
        J1["tabfm_v1_0_0.load"] --> J2["jax.model.TabFM"]
        J2 --> J3["nnx.Module"]
        J2 --> J4["checkpointing.restore_checkpoint_state"]
    end

    subgraph "PyTorch Entities"
        P1["pytorch.tabfm_v1_0_0.load"] --> P2["pytorch.model.TabFM"]
        P2 --> P3["nn.Module"]
        P2 --> P4["torch_convert.convert"]
    end
```
Sources: [tabfm/src/jax/tabfm_v1_0_0.py:127-165](), [tabfm/src/pytorch/tabfm_v1_0_0.py:60-100](), [tabfm/src/jax/model.py:644-650](), [tabfm/src/pytorch/model.py:343-350]()

## Model Persistence and Checkpoints
Weights for TabFM are hosted on Hugging Face and managed via `orbax`. The system supports loading weights into either the JAX or PyTorch backend, with the latter involving a mechanical weight mapping process to ensure numerical parity.

For details, see [Checkpointing and Model Persistence](#2.4).

Sources: [tabfm/src/jax/tabfm_v1_0_0.py:34-35](), [tabfm/src/jax/checkpointing.py:1-50]()

---

# Page: Model Architecture: Transformer Design

# Model Architecture: Transformer Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tabfm/src/jax/model.py](tabfm/src/jax/model.py)
- [tabfm/src/jax/tabfm_v1_0_0.py](tabfm/src/jax/tabfm_v1_0_0.py)
- [tabfm/src/pytorch/model.py](tabfm/src/pytorch/model.py)

</details>



This page provides a deep dive into the TabFM neural network architecture. TabFM is designed as a foundation model for tabular data, utilizing a hierarchical transformer structure that processes data through three distinct attention stages: column interaction, row interaction, and in-context learning (ICL) prediction.

The architecture is shared between the JAX (Flax NNX) and PyTorch backends to ensure numerical parity and consistent behavior across different hardware environments.

## Architecture Overview

TabFM processes tabular data using a two-pass hierarchical design. Instead of flattening a table into a sequence of tokens, it preserves the structural integrity of rows and columns.

1.  **Cell Embedding**: Individual cells (numerical or categorical) are expanded into high-dimensional vectors.
2.  **Column Interaction**: Features within a single row interact to form a unified row representation.
3.  **Row Interaction**: Row representations interact across the dataset to capture cross-sample relationships.
4.  **ICL Predictor Stack**: A deep transformer stack (24 blocks) performs the final in-context learning to predict the target for a query row based on the context of support rows.

### Data Flow Diagram

The following diagram illustrates the flow of data from raw input to the final prediction, mapping system components to their implementation classes.

"TabFM Data Flow and Component Mapping"
```mermaid
graph TD
    subgraph "Input Processing"
        Raw["Input Tensors (X, Y, Mask)"]
        CE["CellEmbedder"]
        FE["Fourier Expansion"]
    end

    subgraph "Column & Row Hierarchy"
        ISAB["InducedSelfAttentionBlock (Col)"]
        RI["RowInteraction (Row)"]
        CLS["CLS Tokens"]
    end

    subgraph "In-Context Predictor"
        ICL["ICLearning (24 Blocks)"]
        MAB["MultiheadAttentionBlock"]
        FFN["SwiGLU FFN"]
    end

    Raw --> CE
    CE --> FE
    FE --> ISAB
    ISAB -- "Row-wise Feature Aggregation" --> RI
    RI -- "Inter-row Context" --> ICL
    ICL --> Out["Final Prediction (Logits/RMSE)"]

    %% Code Entity Mapping
    CE -.-> "[jax/model.py: CellEmbedder]"
    ISAB -.-> "[jax/model.py: InducedSelfAttentionBlock]"
    RI -.-> "[jax/model.py: RowInteraction]"
    ICL -.-> "[jax/model.py: ICLearning]"
```
Sources: `[tabfm/src/jax/model.py:15-33]()`, `[tabfm/src/jax/tabfm_v1_0_0.py:38-65]()`

---

## Key Components & Layers

### CellEmbedder and Fourier Expansion
The `CellEmbedder` handles the initial transformation of numerical and categorical data. Numerical features undergo a Fourier expansion to allow the transformer to better capture high-frequency patterns in continuous data.

*   **Fourier Features**: Controlled by `fourier_features_num_frequencies` (default: 32) and `fourier_features_sigma` (default: 1.0).
*   **Implementation**: In JAX, this is handled within the `CellEmbedder` class `[tabfm/src/jax/model.py:1268-1282]()`.

### Column Interaction (SetTransformer / ISAB)
To handle a variable number of columns efficiently, TabFM uses an `InducedSelfAttentionBlock` (ISAB) based on the SetTransformer architecture. This allows the model to scale to wide datasets by attending to a fixed number of "induced tokens" rather than performing full $O(H^2)$ attention over all features.

*   **Induced Tokens**: The number of inducing points is defined by `col_num_inds` (default: 256).
*   **Logic**: Features interact with inducing points, which then interact with each other, before projecting back to the feature space.

Sources: `[tabfm/src/jax/model.py:734-777]()`, `[tabfm/src/jax/tabfm_v1_0_0.py:46-46]()`

### Row Interaction and RoPE
The `RowInteraction` layer allows information to flow between different samples in the batch. It uses Rotary Positional Embeddings (RoPE) to maintain the relative order of rows, which is critical for the in-context learning paradigm where the last row is typically the query.

*   **CLS Tokens**: `row_num_cls` (default: 8) tokens are prepended to the row sequence to aggregate global dataset statistics.
*   **RoPE**: Implemented in `RotaryEmbedding` `[tabfm/src/jax/model.py:197-238]()` and applied in the attention mechanism.

Sources: `[tabfm/src/jax/model.py:1416-1463]()`, `[tabfm/src/pytorch/model.py:71-90]()`

---

## The ICLearning Predictor Stack

The core of TabFM's predictive power resides in the `ICLearning` module. This is a deep stack of 24 `MultiheadAttentionBlock` layers.

### Transformer Block Design
Each block in the ICL stack follows a modern transformer design:
*   **RMSNorm**: Used for pre-normalization and post-normalization to ensure training stability `[tabfm/src/pytorch/model.py:42-57]()`.
*   **SwiGLU Activation**: The feed-forward networks (FFN) use the SwiGLU activation function (Gated Linear Unit with SiLU) `[tabfm/src/pytorch/model.py:144-150]()`.
*   **PerDimScale**: A custom scaling layer that applies a learnable per-dimension scale to the queries in the attention mechanism `[tabfm/src/jax/model.py:169-196]()`.

"ICL Block Internal Architecture"
```mermaid
graph LR
    subgraph "MultiheadAttentionBlock"
        In["Input (x)"]
        Norm1["RMSNorm"]
        Attn["MultiheadAttention (with RoPE & PerDimScale)"]
        Add1["Add (x + Attn)"]
        Norm2["RMSNorm"]
        FFN["SwiGLU FFN"]
        Out["Output (x + FFN)"]
    end

    In --> Norm1
    Norm1 --> Attn
    Attn --> Add1
    In --> Add1
    Add1 --> Norm2
    Norm2 --> FFN
    FFN --> Out
    Add1 --> Out

    %% Code Entity Mapping
    Norm1 -.-> "[pytorch/model.py: RMSNorm]"
    Attn -.-> "[pytorch/model.py: MultiheadAttention]"
    FFN -.-> "[pytorch/model.py: MultiheadAttentionBlock._ff_impl]"
```
Sources: `[tabfm/src/pytorch/model.py:126-171]()`, `[tabfm/src/jax/tabfm_v1_0_0.py:51-54]()`

---

## Configuration and Hyperparameters

The model architecture is strictly defined in the `Config` dataclass within `tabfm_v1_0_0.py`. This ensures that both backends initialize with identical dimensions.

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `embed_dim` | 256 | Internal hidden dimension size. |
| `col_num_blocks` | 3 | Number of transformer blocks for column interaction. |
| `row_num_blocks` | 3 | Number of transformer blocks for row interaction. |
| `icl_num_blocks` | 24 | Depth of the main ICL predictor stack. |
| `icl_nhead` | 8 | Number of attention heads in the ICL stack. |
| `ff_factor` | 4 | Expansion factor for the FFN (256 -> 1024). |
| `activation` | "swiglu" | Activation function for FFNs. |

Sources: `[tabfm/src/jax/tabfm_v1_0_0.py:38-65]()`

## Numerical Parity and Implementations

A key design goal of TabFM is that the JAX and PyTorch versions must be "faithful-ish" ports. This means:
1.  **RMSNorm Precision**: Both backends perform normalization in `float32` before casting back to the compute dtype (e.g., `bfloat16`) to prevent precision loss across the 36+ layers `[tabfm/src/pytorch/model.py:48-56]()`.
2.  **RoPE Buffers**: The PyTorch implementation registers `freqs` as a buffer loaded directly from JAX checkpoints because recomputing frequencies in `float32` vs `bfloat16` can cause divergence in long sequences `[tabfm/src/pytorch/model.py:71-80]()`.
3.  **Attention Scaling**: Both use `PerDimScale` which applies a `softplus` transformation to learnable parameters to scale the query vectors `[tabfm/src/pytorch/model.py:117-119]()`.

Sources: `[tabfm/src/pytorch/model.py:15-25]()`, `[tabfm/src/jax/model.py:169-196]()`

---

# Page: JAX Backend

# JAX Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tabfm/src/jax/__init__.py](tabfm/src/jax/__init__.py)
- [tabfm/src/jax/memory_efficient_attention.py](tabfm/src/jax/memory_efficient_attention.py)
- [tabfm/src/jax/model.py](tabfm/src/jax/model.py)
- [tabfm/src/jax/tabfm_v1_0_0.py](tabfm/src/jax/tabfm_v1_0_0.py)
- [tabfm/src/pytorch/model.py](tabfm/src/pytorch/model.py)

</details>



The JAX backend for TabFM is the primary implementation used for training and high-performance inference. It leverages **Flax NNX** for a modular, stateful object-oriented model definition and **Orbax** for robust checkpoint management. The backend is designed for memory efficiency on large tabular datasets through custom Flash Attention and JAX-native sharding.

## Model Architecture Implementation

The JAX implementation in `tabfm/src/jax/model.py` defines the three-tier transformer architecture. It uses **Flax NNX**, which allows for a more intuitive handling of model state (parameters, RNGs) compared to traditional Flax Linen.

### Key Components

| Class | Role | Source |
| :--- | :--- | :--- |
| `TabFM` | Top-level module coordinating embedding, row/column interactions, and ICL blocks. | [tabfm/src/jax/model.py:2287-2295]() |
| `CellEmbedder` | Handles numerical and categorical input embedding, including Fourier features. | [tabfm/src/jax/model.py:1260-1270]() |
| `ColEmbedding` | Implements column-wise attention (SetTransformer) to capture feature relationships. | [tabfm/src/jax/model.py:1516-1525]() |
| `RowInteraction` | Implements row-wise attention with CLS tokens and Rotary Positional Embeddings (RoPE). | [tabfm/src/jax/model.py:1865-1875]() |
| `ICLearning` | The main stack of 24 transformer blocks for in-context learning. | [tabfm/src/jax/model.py:2146-2155]() |

### Attention Variants
The model supports multiple attention implementations via the `AttentionImplementation` enum [tabfm/src/jax/model.py:61-66]():
*   **`jax`**: Standard `jax.nn.dot_product_attention`.
*   **`flash`**: Memory-efficient attention for long sequences [tabfm/src/jax/memory_efficient_attention.py:187-198]().
*   **`jax_vmap_on_head_dim`**: Saves memory by vmapping over heads.

### Numerical Stability
The implementation uses `RMSNorm` [tabfm/src/jax/model.py:321-325]() and `PerDimScale` [tabfm/src/jax/model.py:169-173]() to maintain signal variance across the deep 24-block stack. `PerDimScale` applies a learnable scaling factor initialized to zero (effectively 1.0 after softplus) to the query vectors [tabfm/src/jax/model.py:190-194]().

**Sources:** [tabfm/src/jax/model.py:61-2295](), [tabfm/src/jax/memory_efficient_attention.py:187-198]()

---

## Model Loading and Factory

The `tabfm_v1_0_0.py` module acts as the primary entry point for loading pre-trained weights. It uses a caching mechanism to avoid redundant checkpoint restoration in multi-model environments like TabArena.

### Configuration Dataclasses
Architecture hyperparameters are hardcoded into `Config`, `ClassificationConfig`, and `RegressionConfig` to ensure parity with the released weights [tabfm/src/jax/tabfm_v1_0_0.py:38-107]().

### The `load()` Function
The `load()` function [tabfm/src/jax/tabfm_v1_0_0.py:127-137]() performs the following steps:
1.  **Cache Check**: Checks `_LOAD_CACHE` using a key derived from model type and attention settings [tabfm/src/jax/tabfm_v1_0_0.py:166-175]().
2.  **Snapshot Download**: If no `checkpoint_path` is provided, it uses Hugging Face's `snapshot_download` to fetch weights from `google/tabfm-1.0.0-jax` [tabfm/src/jax/tabfm_v1_0_0.py:213-219]().
3.  **Restoration**: Uses `checkpointing.restore_checkpoint_state` (wrapping Orbax) to populate the NNX model parameters [tabfm/src/jax/tabfm_v1_0_0.py:233-242]().

### Data Flow: Loading to Model
The following diagram bridges the high-level configuration to the NNX model instance.

**Model Initialization Flow**
```mermaid
graph TD
    A["load(model_type='classification')"] --> B["ClassificationConfig()"]
    B --> C["nnx.Rngs(0)"]
    C --> D["TabFM(config, rngs=rngs)"]
    D --> E["checkpointing.restore_checkpoint_state()"]
    E --> F["ocp.CheckpointManager.restore()"]
    F --> G["nnx.update(model, restored_params)"]
    G --> H["_LOAD_CACHE[cache_key]"]
```
**Sources:** [tabfm/src/jax/tabfm_v1_0_0.py:38-250](), [tabfm/src/jax/checkpointing.py:1-100]()

---

## Memory-Efficient (Flash) Attention

To handle large tabular contexts (many rows or columns), the backend includes a custom JAX implementation of memory-efficient attention in `memory_efficient_attention.py`.

### Implementation Details
The core logic resides in `_memory_efficient_attention` [tabfm/src/jax/memory_efficient_attention.py:187-200](), which uses `jax.lax.scan` to process the sequence in chunks.

*   **Chunking**: It splits queries and keys into `query_chunk_size` and `key_chunk_size` [tabfm/src/jax/memory_efficient_attention.py:204-205]().
*   **Summarization**: For each chunk, it computes an `_AttentionSummary` containing the numerator (weighted values), denominator (sum of exponents), and the running maximum score for numerical stability [tabfm/src/jax/memory_efficient_attention.py:85-96]().
*   **Numerical Stability**: It implements the online softmax algorithm by tracking `max_so_far` and applying a `correction` factor when a new maximum is found [tabfm/src/jax/memory_efficient_attention.py:143-150]().

**Flash Attention Data Flow**
```mermaid
graph LR
    subgraph "Inner Loop (Key Chunks)"
        K["Key Chunk"] --> S["_summarize_chunk()"]
        V["Value Chunk"] --> S
        CS["Current Summary"] --> S
    end
    S --> NS["New Summary"]
    NS --> |"Next Chunk"| CS
    NS --> Final["Final Numerator / Denominator"]
    Final --> Out["Output (Num/Den)"]
```
**Sources:** [tabfm/src/jax/memory_efficient_attention.py:85-250]()

---

## JAX Patterns: Sharding and JIT

TabFM utilizes JAX's distributed array capabilities to manage memory across accelerators.

### Named Sharding
During inference, the model uses `jax.sharding.NamedSharding` to distribute the batch and ensemble dimensions. The `_batch_forward` method in the scikit-learn wrapper creates a `Mesh` and partitions the input tensors across available devices.

### JIT Compilation
The core prediction step is wrapped in `jax.jit`. To minimize re-compilation:
*   **Static Arguments**: Sequence lengths and model configurations are treated as static.
*   **Padding**: Inputs are padded to multiples of 128 to ensure consistent shapes for the JIT cache.

### Code Entity Mapping

| System Concept | JAX Code Entity |
| :--- | :--- |
| **Model State** | `flax.nnx.State` |
| **Parameter Update** | `nnx.update(model, state)` [tabfm/src/jax/tabfm_v1_0_0.py:242]() |
| **Checkpointing** | `orbax.checkpoint.CheckpointManager` [tabfm/src/jax/tabfm_v1_0_0.py:235]() |
| **Inference Step** | `_predict_step_fn` (compiled via JIT) |

**Sources:** [tabfm/src/jax/model.py:2287-2295](), [tabfm/src/jax/tabfm_v1_0_0.py:127-160]()

---

# Page: PyTorch Backend

# PyTorch Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tabfm/src/jax/tabfm_v1_0_0.py](tabfm/src/jax/tabfm_v1_0_0.py)
- [tabfm/src/pytorch/model.py](tabfm/src/pytorch/model.py)
- [tabfm/src/pytorch/tabfm_v1_0_0.py](tabfm/src/pytorch/tabfm_v1_0_0.py)

</details>



The PyTorch backend is a faithful port of the TabFM architecture designed to provide numerical parity with the original JAX implementation while offering better integration with the PyTorch ecosystem. It implements the complete forward path of the model, including the hierarchical attention mechanism and the in-context learning (ICL) predictor stack.

## Overview and Purpose
The PyTorch implementation resides primarily in `tabfm/src/pytorch/model.py` and is designed to mirror the JAX model's module and parameter names to facilitate mechanical weight conversion [tabfm/src/pytorch/model.py:15-21](). It supports both classification and regression tasks by utilizing specific configuration dataclasses and loading pre-trained weights from Hugging Face or local checkpoints [tabfm/src/pytorch/tabfm_v1_0_0.py:72-103]().

### High-Level Component Mapping
The following diagram illustrates how the PyTorch code entities map to the logical components of the TabFM architecture.

**Entity Mapping: Architecture to PyTorch Code**
```mermaid
graph TD
    subgraph "TabFM Model (PyTorch)"
        A["TabFM Class"] --> B["CellEmbedder"]
        A --> C["ColEmbedding (SetTransformer)"]
        A --> D["RowInteraction (Encoder)"]
        A --> E["ICLearning (Encoder)"]
        A --> F["Output Head"]
    end

    subgraph "Code Entities (tabfm/src/pytorch/model.py)"
        B_code["CellEmbedder"]
        C_code["SetTransformer"]
        D_code["Encoder"]
        E_code["Encoder"]
        F_code["nn.Linear"]
    end

    B --- B_code
    C --- C_code
    D --- E_code
    E --- E_code
    F --- F_code
```
Sources: [tabfm/src/pytorch/model.py:220-410](), [tabfm/src/pytorch/model.py:440-520]()

---

## Numerical Parity Considerations

Achieving numerical parity with the JAX/Flax implementation (to within ~1e-6 in float32) requires specific implementation details in the PyTorch port [tabfm/src/pytorch/model.py:17-21]().

### 1. Float32 RMSNorm
To avoid precision loss that accumulates across the ~36 RMSNorm layers in the transformer stack, the `RMSNorm` class performs normalization and scaling entirely in `float32` before casting back to the input's original dtype (e.g., `bfloat16`) [tabfm/src/pytorch/model.py:42-56]().

### 2. RoPE Frequency Buffers
Rotary Positional Embeddings (RoPE) in JAX are often computed in `bf16` during training. Recomputing these in `fp32` in PyTorch can lead to a ~1e-3 divergence. The PyTorch `RoPE` module registers a buffer named `freqs` which is intended to be overwritten by the exact frequency values loaded from the JAX checkpoint [tabfm/src/pytorch/model.py:71-80]().

### 3. PerDimScale
The attention mechanism uses a `PerDimScale` parameter. In PyTorch, this is implemented by applying a `softplus` to a learned parameter in `float32`, then multiplying by a constant factor (`1.442695041 / math.sqrt(hd)`) before casting to the computation dtype [tabfm/src/pytorch/model.py:117-119]().

Sources: [tabfm/src/pytorch/model.py:42-56](), [tabfm/src/pytorch/model.py:71-80](), [tabfm/src/pytorch/model.py:117-119]()

---

## OOM Prevention and Chunking

TabFM is designed to handle large datasets, which can lead to Out-Of-Memory (OOM) issues on GPUs. The PyTorch backend implements several "eager chunking" strategies to process tokens in slices, preventing the materialization of massive intermediate activation tensors.

| Component | Strategy | Implementation Detail |
| :--- | :--- | :--- |
| **FFN Chunking** | `ffn_chunk_size` | Processes tokens in slices within `MultiheadAttentionBlock` so the expanded `[tokens, dim_feedforward]` activation is never fully materialized [tabfm/src/pytorch/model.py:152-163](). |
| **Cell Chunking** | `cell_chunk_size` | In `CellEmbedder`, processes feature groups in chunks to bound memory during Fourier expansion [tabfm/src/pytorch/model.py:236-248](). |
| **Row Chunking** | `row_chunk_size` | In `TabFM.forward`, chunks the row-attention pass to handle datasets with many rows [tabfm/src/pytorch/model.py:479-488](). |
| **Col Chunking** | `col_chunk_size` | In `TabFM.forward`, chunks the column-attention pass to handle extremely wide datasets [tabfm/src/pytorch/model.py:465-473](). |

Sources: [tabfm/src/pytorch/model.py:152-163](), [tabfm/src/pytorch/model.py:236-248](), [tabfm/src/pytorch/model.py:465-488]()

---

## Model Loading and Factory

The `tabfm/src/pytorch/tabfm_v1_0_0.py` module provides a `load()` factory function. This function handles configuration selection, weight downloading via `huggingface_hub`, and state dictionary restoration [tabfm/src/pytorch/tabfm_v1_0_0.py:72-120]().

**Data Flow: Loading and Weights**
```mermaid
graph LR
    A["load(model_type)"] --> B{"Checkpoint Path?"}
    B -- "None" --> C["snapshot_download(HF_REPO_ID)"]
    B -- "Path" --> D["Local Path"]
    C --> E["torch.load(pytorch_model.bin)"]
    D --> E
    E --> F["model.load_state_dict(state_dict)"]
    F --> G["model.eval()"]
```

### Loading Configurations
The factory uses hardcoded architecture configurations for version 1.0.0:
*   **ClassificationConfig**: Sets `is_classifier=True` [tabfm/src/pytorch/tabfm_v1_0_0.py:62-63]().
*   **RegressionConfig**: Sets `is_classifier=False` [tabfm/src/pytorch/tabfm_v1_0_0.py:66-67]().

Both configs share standard TabFM v1.0.0 hyperparameters: `embed_dim=256`, `icl_num_blocks=24`, and `row_num_cls=8` [tabfm/src/pytorch/tabfm_v1_0_0.py:27-41]().

Sources: [tabfm/src/pytorch/tabfm_v1_0_0.py:27-67](), [tabfm/src/pytorch/tabfm_v1_0_0.py:72-132]()

---

## Forward Pass Implementation

The `TabFM.forward` method in PyTorch mirrors the JAX implementation's multi-stage process [tabfm/src/pytorch/model.py:440-520]():

1.  **Cell Embedding**: Numerical features are passed through `CellEmbedder`, which applies Fourier features and a linear projection to `embed_dim` [tabfm/src/pytorch/model.py:220-250]().
2.  **Column Interaction**: A `SetTransformer` (ISAB) processes features within each row to capture cross-feature correlations [tabfm/src/pytorch/model.py:314-343]().
3.  **Row Interaction**: An `Encoder` stack with RoPE processes the `CLS` tokens across rows to capture cross-sample relationships [tabfm/src/pytorch/model.py:476-490]().
4.  **ICL Prediction**: The `ICLearning` encoder stack processes the combined context of previous samples' features and labels to predict the target for the query sample [tabfm/src/pytorch/model.py:494-510]().

Sources: [tabfm/src/pytorch/model.py:440-520](), [tabfm/src/pytorch/model.py:220-250](), [tabfm/src/pytorch/model.py:314-343]()

---

# Page: Checkpointing and Model Persistence

# Checkpointing and Model Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tabfm/src/jax/checkpointing.py](tabfm/src/jax/checkpointing.py)
- [tabfm/src/jax/checkpointing_test.py](tabfm/src/jax/checkpointing_test.py)

</details>



This page describes the mechanisms used in TabFM to save and restore model weights and training states. The system leverages the **Orbax** library to manage checkpoints, providing support for asynchronous saving, multi-step management, and persistence of dataset iterator states.

### Overview of Orbax Integration

TabFM uses `orbax.checkpoint` to handle the serialization of `flax.nnx` model states. The checkpointing logic is centralized in `tabfm/src/jax/checkpointing.py`. It supports saving the `nnx.ModelAndOptimizer` state, which includes both model parameters and optimizer variables (like momentum buffers), ensuring that training can be resumed exactly from where it left off.

#### Key Checkpointing Workflow

The following diagram illustrates the data flow between the running JAX model, the `CheckpointManager`, and the filesystem.

**Figure 1: Checkpointing Data Flow**
```mermaid
graph TD
    subgraph "Memory Space"
        MODEL["nnx.TabFM"]
        OPT["optax.GradientTransformation"]
        STATE["nnx.ModelAndOptimizer"]
        ITER["Dataset Iterator"]
    end

    subgraph "Checkpointing Logic (checkpointing.py)"
        CM["ocp.CheckpointManager"]
        SAVE_FN["save_checkpoint_state()"]
        REST_FN["restore_checkpoint_state()"]
    end

    subgraph "Storage (Filesystem)"
        CFG_FILE["config.json"]
        ORBAX_DIR["/orbax/"]
        STEP_DIR["/orbax/1, /orbax/2, ..."]
    end

    STATE --> SAVE_FN
    ITER -- "get_state()" --> SAVE_FN
    SAVE_FN -- "ocp.args.Composite" --> CM
    CM -- "Atomic Save" --> STEP_DIR
    
    STEP_DIR -- "ocp.args.StandardRestore" --> CM
    CM -- "restored['params']" --> REST_FN
    REST_FN -- "nnx.update()" --> MODEL
    REST_FN -- "set_state()" --> ITER
```
**Sources:** [tabfm/src/jax/checkpointing.py:22-66](), [tabfm/src/jax/checkpointing_test.py:50-103]()

---

### Core Functions and Implementation

#### 1. Creating the Checkpoint Manager
The `create_checkpoint_manager` function initializes the Orbax `CheckpointManager`. It configures the storage path (appending `/orbax` to the provided directory) and sets retention policies [tabfm/src/jax/checkpointing.py:22-40]().

*   **Read-Only Mode:** During inference or model loading, `read_only=True` is used to prevent accidental modifications to the checkpoint directory [tabfm/src/jax/checkpointing.py:25-29]().
*   **Async Options:** For training, it configures `AsyncOptions` with a default timeout of 1800 seconds to allow non-blocking saves [tabfm/src/jax/checkpointing.py:34-34]().
*   **Retention:** The `max_to_keep` parameter controls how many historical checkpoints are preserved [tabfm/src/jax/checkpointing.py:32-32]().

#### 2. Saving State
The `save_checkpoint_state` function performs the following steps:
1.  Splits the `nnx.ModelAndOptimizer` to extract the underlying parameters [tabfm/src/jax/checkpointing.py:51-51]().
2.  Checks if the dataset iterator has a `get_state()` method. If so, it serializes the iterator position as JSON [tabfm/src/jax/checkpointing.py:54-57]().
3.  Uses `ocp.args.Composite` to bundle parameters and iterator state into a single atomic save operation [tabfm/src/jax/checkpointing.py:63-63]().
4.  Calls `checkpoint_manager.wait_until_finished()` to ensure data integrity before proceeding [tabfm/src/jax/checkpointing.py:65-65]().

#### 3. Restoring State
The `restore_checkpoint_state` function reverses the saving process. It requires `abstract_params` (usually obtained via `nnx.eval_shape`) to guide the restoration of the tree structure [tabfm/src/jax/checkpointing.py:69-80]().

*   **Strictness:** It uses `strict=False` in `StandardRestore` to allow for minor discrepancies in state structure if necessary [tabfm/src/jax/checkpointing.py:79-79]().
*   **Iterator Recovery:** If a `dataset_iter` is provided and a saved state exists, it calls `dataset_iter.set_state()` to resume data streaming from the correct offset [tabfm/src/jax/checkpointing.py:95-97]().

**Sources:** [tabfm/src/jax/checkpointing.py:42-106]()

---

### Model Persistence for Inference

For loading a model for prediction (inference), the `load_model` function provides a high-level wrapper. It assumes a specific directory structure where the architecture configuration and the Orbax weights reside together.

**Model Directory Structure:**
```text
checkpoint_dir/
├── config.json         # Architecture hyperparameters (embed_dim, etc.)
└── orbax/              # Orbax checkpoint steps
    ├── 1000/
    └── latest -> 1000
```

**Loading Process:**
1.  **Config Loading:** Reads `config.json` to determine the model architecture [tabfm/src/jax/checkpointing.py:128-134]().
2.  **Instantiation:** Creates a `TabFM` instance with the loaded configuration [tabfm/src/jax/checkpointing.py:137-137]().
3.  **Step Detection:** If no specific step is provided, it automatically detects the `latest_step()` from the `CheckpointManager` [tabfm/src/jax/checkpointing.py:143-146]().
4.  **Parameter Update:** Restores the weights and applies them to the model using `nnx.update()` [tabfm/src/jax/checkpointing.py:152-160]().

**Sources:** [tabfm/src/jax/checkpointing.py:108-163]()

---

### Dataset Iterator State Persistence

A unique feature of the checkpointing system is its ability to save the state of the data pipeline. This is critical for large-scale training where resuming requires starting at the exact batch where the previous run stopped.

**Interface Requirements:**
To be compatible with the checkpointing system, a dataset iterator must implement:
*   `get_state()`: Returns a dictionary representing the current position [tabfm/src/jax/checkpointing_test.py:41-42]().
*   `set_state(state)`: Restores the internal position from a dictionary [tabfm/src/jax/checkpointing_test.py:44-45]().

**Figure 2: Iterator State Interaction**
```mermaid
sequenceDiagram
    participant T as Trainer
    participant C as checkpointing.py
    participant I as DummyDatasetIter
    participant S as Orbax Storage

    T->>C: save_checkpoint_state(state, dataset_iter)
    C->>I: get_state()
    I-->>C: {"data": 42}
    C->>S: Write params + JsonSave({"data": 42})
    
    Note over T, S: --- Restoration ---
    
    T->>C: restore_checkpoint_state(abstract_params, dataset_iter)
    S->>C: Read params + JsonRestore()
    C->>I: set_state({"data": 42})
    I-->>T: (Iterator ready at pos 42)
```
**Sources:** [tabfm/src/jax/checkpointing_test.py:31-47](), [tabfm/src/jax/checkpointing.py:53-63]()

---

### Summary of Key Entities

| Entity | Role | File |
| :--- | :--- | :--- |
| `CheckpointManager` | Orbax class managing directory structure and atomic I/O. | `orbax.checkpoint` |
| `create_checkpoint_manager` | Factory function for configuring Orbax options (async, read-only). | [tabfm/src/jax/checkpointing.py:22]() |
| `save_checkpoint_state` | Serializes `nnx.ModelAndOptimizer` and iterator state. | [tabfm/src/jax/checkpointing.py:42]() |
| `restore_checkpoint_state` | Deserializes state into a model and iterator. | [tabfm/src/jax/checkpointing.py:69]() |
| `load_model` | End-to-end utility to load config + weights for inference. | [tabfm/src/jax/checkpointing.py:108]() |
| `DummyDatasetIter` | Reference implementation of a stateful iterator for testing. | [tabfm/src/jax/checkpointing_test.py:31]() |

**Sources:** [tabfm/src/jax/checkpointing.py:1-163](), [tabfm/src/jax/checkpointing_test.py:1-107]()

---

# Page: Scikit-Learn Interface: Classifiers and Regressors

# Scikit-Learn Interface: Classifiers and Regressors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tabfm/__init__.py](tabfm/__init__.py)
- [tabfm/src/classifier_and_regressor.py](tabfm/src/classifier_and_regressor.py)

</details>



The TabFM codebase provides high-level, scikit-learn compatible wrappers for the Tabular Foundation Model through the `TabFMClassifier` and `TabFMRegressor` classes. These wrappers bridge the gap between standard Python data structures (Pandas DataFrames, NumPy arrays) and the underlying JAX or PyTorch neural network backends. They implement the standard `fit`, `predict`, and `predict_proba` API contract, allowing TabFM to be used as a drop-in replacement for traditional models like XGBoost or Random Forest.

### High-Level API Overview

The primary entry points for users are defined in `tabfm/src/classifier_and_regressor.py`. These classes handle the end-to-end lifecycle of a model, including data preprocessing, model loading, ensemble generation, and post-inference calibration.

*   **`TabFMClassifier`**: Implements `ClassifierMixin` for categorical target variables. [tabfm/src/classifier_and_regressor.py:1260-1275]()
*   **`TabFMRegressor`**: Implements `RegressorMixin` for continuous target variables. [tabfm/src/classifier_and_regressor.py:1497-1510]()

Both classes inherit from a shared base that manages the backend-agnostic logic for batching and data flow.

#### System Interaction Diagram
This diagram illustrates how the high-level Scikit-Learn wrappers interact with the internal components to process raw data into predictions.

```mermaid
graph TD
    subgraph "Scikit-Learn Interface"
        A["TabFMClassifier / TabFMRegressor"]
    end

    subgraph "Data Processing Space"
        B["TransformToNumerical"]
        C["PreprocessingPipeline"]
        D["EnsembleGenerator"]
    end

    subgraph "Model Execution Space"
        E["_batch_forward"]
        F["JAX / PyTorch Model"]
    end

    A -- "1. fit(X, y)" --> B
    B -- "2. Clean/Encode" --> C
    C -- "3. Scale/Normalize" --> D
    D -- "4. Generate Views" --> E
    E -- "5. Dispatch" --> F
    F -- "6. Logits" --> A
```
**Sources:** [tabfm/src/classifier_and_regressor.py:1260-1275](), [tabfm/src/classifier_and_regressor.py:1497-1510](), [tabfm/src/classifier_and_regressor.py:1021-1045]()

---

### Data Preprocessing Pipeline
Before data reaches the transformer architecture, it must be converted from raw tabular formats into numerical tensors. This is handled by a multi-stage pipeline that detects data types (e.g., datetimes), encodes categorical variables, and normalizes numerical features.

*   **`TransformToNumerical`**: The first stage that handles datetime detection, categorical ordinal encoding, and missing value imputation. [tabfm/src/classifier_and_regressor.py:284-300]()
*   **`PreprocessingPipeline`**: The second stage that applies statistical transformations like `RTDLQuantileTransformer` or `CustomStandardScaler` to ensure features are within the expected distribution for the neural network. [tabfm/src/classifier_and_regressor.py:465-480]()

For a deep dive into the transformation logic, see **[Data Preprocessing Pipeline](#3.1)**.

**Sources:** [tabfm/src/classifier_and_regressor.py:284-300](), [tabfm/src/classifier_and_regressor.py:465-480]()

---

### Ensemble Generation
TabFM achieves state-of-the-art performance through "In-Context Ensembling." Rather than training multiple models, it generates multiple "views" of the data at inference time. The `EnsembleGenerator` class is responsible for creating these variations by shuffling rows, permuting categories, and creating feature crosses.

*   **Feature Engineering**: Automatically creates SVD components and interaction terms. [tabfm/src/classifier_and_regressor.py:688-705]()
*   **View Configuration**: Generates `ensemble_configs_` which include unique seeds for row subsampling and class-shifting. [tabfm/src/classifier_and_regressor.py:720-740]()

For details on how diverse data views are constructed, see **[Ensemble Generation](#3.2)**.

**Sources:** [tabfm/src/classifier_and_regressor.py:612-630](), [tabfm/src/classifier_and_regressor.py:720-740]()

---

### Inference and Backend Bridging
The `_batch_forward` method acts as the bridge between the Python-heavy Scikit-Learn wrapper and the high-performance compute backends (JAX or PyTorch). It manages the transfer of tensors to the GPU/TPU and handles the aggregation of results across the ensemble.

#### Logic Flow: Code Entity Mapping
This diagram maps the logical steps of inference to the specific code entities responsible for them.

```mermaid
graph LR
    subgraph "Input Handling"
        X["validate_data()"]
        Y["_preprocess_X()"]
    end

    subgraph "Execution Logic"
        Z["_batch_forward()"]
        J["_predict_step_fn (JAX)"]
        P["_predict_step_pytorch (Torch)"]
    end

    subgraph "Post-Processing"
        C["_apply_calibration()"]
        W["ensemble_weights_"]
    end

    X --> Y
    Y --> Z
    Z --> J
    Z --> P
    J --> W
    P --> W
    W --> C
```
**Sources:** [tabfm/src/classifier_and_regressor.py:1021-1045](), [tabfm/src/classifier_and_regressor.py:1120-1140](), [tabfm/src/classifier_and_regressor.py:1410-1425]()

*   **Backends**: Supports both JAX (via `flax.nnx`) and PyTorch. The backend is selected via the `backend` parameter in the constructor. [tabfm/src/classifier_and_regressor.py:1290-1305]()
*   **Calibration**: For classifiers, TabFM supports Platt scaling and vector scaling to ensure predicted probabilities are well-calibrated. [tabfm/src/classifier_and_regressor.py:1435-1450]()

For details on hardware dispatch, aggregation modes, and calibration, see **[Inference, Ensembling, and Calibration](#3.3)**.

**Sources:** [tabfm/src/classifier_and_regressor.py:1021-1045](), [tabfm/src/classifier_and_regressor.py:1435-1450]()

---

# Page: Data Preprocessing Pipeline

# Data Preprocessing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tabfm/src/classifier_and_regressor.py](tabfm/src/classifier_and_regressor.py)
- [tabfm/src/classifier_and_regressor_test.py](tabfm/src/classifier_and_regressor_test.py)

</details>



The Data Preprocessing Pipeline in TabFM is responsible for converting raw, mixed-type DataFrames into normalized numerical tensors suitable for the Transformer-based architecture. This involves a multi-stage process: detecting and parsing datetime strings, ordinal encoding for categoricals with frequency filtering, and applying robust scaling and quantile transformations to numerical features.

## Pipeline Overview

The preprocessing logic is primarily encapsulated in two main classes: `TransformToNumerical` and `PreprocessingPipeline`. The former handles the conversion from pandas-specific types to a uniform numeric representation, while the latter handles statistical normalization and outlier removal.

### Data Flow Diagram

This diagram illustrates the flow from a raw `pd.DataFrame` to the final numerical tensors used by the model backends.

**Data Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Pandas)"
        A["pd.DataFrame (Raw)"] --> B["TransformToNumerical"]
    end

    subgraph "Preprocessing Logic (classifier_and_regressor.py)"
        B --> C["_looks_like_datetime Detection"]
        C --> D["DatetimeTransformer"]
        D --> E["CategoricalOrdinalEncoder"]
        E --> F["Numerical Matrix (X_enc)"]
    end

    subgraph "Normalization Logic (PreprocessingPipeline)"
        F --> G["OutlierRemover"]
        G --> H["RTDLQuantileTransformer"]
        H --> I["CustomStandardScaler"]
    end

    subgraph "Code Entity Space (Tensors)"
        I --> J["jax.Array / torch.Tensor"]
    end
```
**Sources:** [tabfm/src/classifier_and_regressor.py:23-26](), [tabfm/src/classifier_and_regressor.py:314-318]()

---

## Numerical Transformation: `TransformToNumerical`

The `TransformToNumerical` class acts as a high-level `ColumnTransformer` that automatically detects feature types and applies appropriate initial encoding.

### Datetime Detection and Parsing
The pipeline uses a heuristic function `_looks_like_datetime` to identify strings that should be treated as timestamps [tabfm/src/classifier_and_regressor.py:270-288]().
- **Detection**: It checks if a column is of object/string type and matches a regex for common date formats (e.g., `YYYY-MM-DD` or `YYYY/MM/DD`) [tabfm/src/classifier_and_regressor.py:276-281]().
- **Transformation**: The `DatetimeTransformer` converts these strings into three distinct numerical features: **Year**, **Month**, and **Day** [tabfm/src/classifier_and_regressor.py:291-311]().

### Categorical Encoding
Categorical features are processed via the `CategoricalOrdinalEncoder` [tabfm/src/classifier_and_regressor.py:98-116]().
- **Modes**: Supports encoding by `appearance` (order in data), `frequency` (descending occurrence), or `alphabetical` [tabfm/src/classifier_and_regressor.py:109-115]().
- **Min Frequency**: Categories appearing fewer than `min_frequency` times are collapsed into an "unknown" category [tabfm/src/classifier_and_regressor.py:155-156]().
- **Missing Values**: Both `NaN` and the literal string `"nan"` are mapped to a specific `encoded_missing_value` (default: -1) [tabfm/src/classifier_and_regressor.py:177-181]().

**Sources:** [tabfm/src/classifier_and_regressor.py:98-189](), [tabfm/src/classifier_and_regressor.py:270-311](), [tabfm/src/classifier_and_regressor.py:314-460]()

---

## Normalization Pipeline: `PreprocessingPipeline`

Once data is in a numerical matrix, the `PreprocessingPipeline` applies a sequence of transformers to ensure the distribution is amenable to the Transformer's attention mechanisms.

| Component | Role | Implementation Detail |
| :--- | :--- | :--- |
| **OutlierRemover** | Clips extreme values | Uses a `quantile` threshold (default 0.0) to clip feature values [tabfm/src/classifier_and_regressor.py:532-550](). |
| **RTDLQuantileTransformer** | Non-linear mapping | Maps features to a uniform or normal distribution using a subset of samples (default 2000) [tabfm/src/classifier_and_regressor.py:553-585](). |
| **CustomStandardScaler** | Mean/Var scaling | Centers data to mean 0 and scales to unit variance. Includes a `std_epsilon` (1e-8) to prevent division by zero [tabfm/src/classifier_and_regressor.py:495-529](). |

### Quantile Transformation Logic
The `RTDLQuantileTransformer` is a wrapper around sklearn's `QuantileTransformer`. It is specifically configured with `subsample=2000` to maintain efficiency during the ensemble generation process where multiple normalization paths may be evaluated [tabfm/src/classifier_and_regressor.py:566-571]().

**Sources:** [tabfm/src/classifier_and_regressor.py:495-608]()

---

## Internal Preprocessing Entities

The following diagram maps the logical preprocessing steps to the specific Python classes and internal helper functions defined in `classifier_and_regressor.py`.

**Preprocessing Entity Mapping**
```mermaid
classDiagram
    class TransformToNumerical {
        +fit(X, y)
        +transform(X)
        -_looks_like_datetime(col)
        +categorical_features_ : List[int]
    }
    class CategoricalOrdinalEncoder {
        +min_frequency : int
        +mode : str
        +categories_ : List[np.ndarray]
    }
    class PreprocessingPipeline {
        +norm_method : str
        +steps : List[Tuple]
    }
    class DatetimeTransformer {
        +transform(X)
    }

    TransformToNumerical *-- CategoricalOrdinalEncoder : uses
    TransformToNumerical *-- DatetimeTransformer : uses
    PreprocessingPipeline o-- CustomStandardScaler : contains
    PreprocessingPipeline o-- RTDLQuantileTransformer : contains
    PreprocessingPipeline o-- OutlierRemover : contains
```
**Sources:** [tabfm/src/classifier_and_regressor.py:98-608]()

---

## Integration with Estimators

The `TabFMClassifier` and `TabFMRegressor` utilize these preprocessing components during the `fit` and `predict` cycles.

1.  **Fit Phase**:
    - `TransformToNumerical` is fitted on the training `pd.DataFrame` to establish the schema (column types, categories, datetime formats) [tabfm/src/classifier_and_regressor.py:1261-1264]().
    - The resulting numeric matrix is then passed to the `EnsembleGenerator`, which fits multiple `PreprocessingPipeline` instances based on the requested `norm_methods` (e.g., "standard", "quantile") [tabfm/src/classifier_and_regressor.py:1268-1271]().

2.  **Transform Phase**:
    - During inference, the input `X` is first converted to numeric form using the fitted `TransformToNumerical.transform()` [tabfm/src/classifier_and_regressor.py:1416-1418]().
    - This matrix is then normalized by the `PreprocessingPipeline` instances stored within the `EnsembleGenerator` [tabfm/src/classifier_and_regressor.py:848-855]().

**Sources:** [tabfm/src/classifier_and_regressor.py:1255-1275](), [tabfm/src/classifier_and_regressor.py:1410-1425]()

---

# Page: Ensemble Generation

# Ensemble Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tabfm/src/classifier_and_regressor.py](tabfm/src/classifier_and_regressor.py)
- [tabfm/src/classifier_and_regressor_test.py](tabfm/src/classifier_and_regressor_test.py)

</details>



The `EnsembleGenerator` is a core component of the TabFM system, responsible for creating diverse "views" of a dataset to drive the foundation model's ensemble inference. It handles feature engineering (crosses and SVD), stochastic augmentations (shuffling, class shifting, categorical permutations), and ensures that all data batches are padded to a uniform width for the transformer architecture.

## Overview of the Ensemble Pipeline

The generation process transforms a 2D numerical array into a 3D tensor of shape `(n_estimators, n_samples, n_features)`. This diversity is achieved through multiple strategies defined in `EnsembleGenerator` [tabfm/src/classifier_and_regressor.py:1168-1194]().

### Key Responsibilities
1.  **Feature Expansion**: Generating polynomial feature crosses and SVD components to enrich the input space [tabfm/src/classifier_and_regressor.py:1416-1453]().
2.  **Stochastic Configuration**: Building `ensemble_configs_` which contain unique shuffle patterns, class-shift offsets, and row subsampling masks for each estimator [tabfm/src/classifier_and_regressor.py:1264-1296]().
3.  **Categorical Permutation**: Relabeling categorical indices to prevent the model from over-relying on specific integer assignments [tabfm/src/classifier_and_regressor.py:1330-1351]().
4.  **Uniform Padding**: Using `_pad_features` and `_pad_cat_mask` to ensure that datasets with varying numbers of features fit the fixed-width transformer input [tabfm/src/classifier_and_regressor.py:1651-1678]().

---

## Data Flow: From 2D Array to 3D Ensemble Tensor

The following diagram illustrates how the `EnsembleGenerator` processes data through its internal pipelines.

**Ensemble Generation Logic**
```mermaid
graph TD
    subgraph "Input Processing"
        A["X (n_samples, n_features)"] --> B["fit_feature_pool()"]
        B --> C["Feature Crosses"]
        B --> D["SVD Components"]
    end

    subgraph "Ensemble Configuration"
        E["generate_configs()"] --> F["ensemble_configs_ list"]
        F --> F1["feat_indices (Shuffle/Selection)"]
        F --> F2["class_shift (Target Augmentation)"]
        F --> F3["row_indices (Subsampling)"]
    end

    subgraph "Transformation Loop"
        G["transform()"] --> H["Loop per Norm Method"]
        H --> I["Apply Categorical Permutations"]
        I --> J["Apply PreprocessingPipeline"]
        J --> K["_pad_features()"]
        K --> L["Final 3D Tensor (n_estimators, N, D)"]
    end

    C & D --> G
    F1 & F2 & F3 --> G
```
Sources: `[tabfm/src/classifier_and_regressor.py:1264-1296]()`, `[tabfm/src/classifier_and_regressor.py:1416-1453]()`, `[tabfm/src/classifier_and_regressor.py:1515-1570]()`.

---

## Feature Pool Generation

Before creating estimators, the generator builds a pool of candidate features. This allows the ensemble to select different subsets of features for each estimator.

### Feature Crosses and SVD
The generator creates feature crosses by multiplying pairs of numerical features [tabfm/src/classifier_and_regressor.py:1434-1442](). It also computes SVD components using `sklearn.decomposition.TruncatedSVD` to capture global dataset structure [tabfm/src/classifier_and_regressor.py:1444-1453]().

### Unique Feature Filter
To prevent redundant or constant features from entering the model, the `UniqueFeatureFilter` is used during the fitting process [tabfm/src/classifier_and_regressor.py:1140-1165](). It identifies and removes features that are duplicates or have zero variance.

| Feature Type | Source | Implementation |
| :--- | :--- | :--- |
| **Original** | Input `X` | Kept as base features. |
| **Crosses** | `itertools.combinations` | `x1 * x2` for numerical pairs [tabfm/src/classifier_and_regressor.py:1434-1442](). |
| **SVD** | `TruncatedSVD` | Projecting `X` onto top components [tabfm/src/classifier_and_regressor.py:1444-1453](). |

Sources: `[tabfm/src/classifier_and_regressor.py:1416-1453]()`, `[tabfm/src/classifier_and_regressor.py:1140-1165]()`.

---

## Ensemble Configuration and Diversity

Diversity is the primary goal of the `EnsembleGenerator`. It achieves this by generating a list of configurations, one for each estimator.

### Stochastic Components
*   **Class Shifting**: For classification, target labels are shifted by a random offset: `(y + offset) % n_classes` [tabfm/src/classifier_and_regressor.py:1286-1289](). This forces the model to learn the relationship between features and classes rather than memorizing specific label IDs.
*   **Feature Shuffling**: Features are randomly selected and ordered based on `feat_shuffle_method`. If `max_num_features` is set, the generator subsamples the feature pool [tabfm/src/classifier_and_regressor.py:1276-1284]().
*   **Categorical Permutation**: For every categorical feature, a random mapping (permutation) is created. This ensures that the integer representation of "Red" vs "Blue" changes across ensemble members [tabfm/src/classifier_and_regressor.py:1330-1351]().

### Code Entity Mapping
The following diagram maps the logical concepts of ensemble diversity to the specific variables and methods in `classifier_and_regressor.py`.

**Diversity Mechanism Mapping**
```mermaid
classDiagram
    class EnsembleGenerator {
        +n_estimators: int
        +ensemble_configs_: List[Dict]
        +cat_permutations_: Dict[str, List]
        +fit(X, y)
        +transform(X)
        -_generate_configs(n, seed)
        -_permute_categorical_values(X, perm)
    }

    class ConfigEntries {
        +feat_indices: np.ndarray
        +class_shift: int
        +row_indices: np.ndarray
    }

    EnsembleGenerator "1" -- "*" ConfigEntries : creates
```
Sources: `[tabfm/src/classifier_and_regressor.py:1168-1205]()`, `[tabfm/src/classifier_and_regressor.py:1264-1296]()`.

---

## Implementation Details: Padding and Masking

Because the TabFM transformer requires fixed-width inputs, but datasets have varying feature counts, the generator applies padding.

### `_pad_features`
This function pads the feature dimension of the input tensor to a multiple of a fixed block size (typically 128) [tabfm/src/classifier_and_regressor.py:1651-1663](). It uses `np.pad` with a constant value (0.0).

### `_pad_cat_mask`
Parallel to feature padding, the categorical mask (which tells the model which columns are categorical) is also padded [tabfm/src/classifier_and_regressor.py:1665-1678](). Padded positions are marked as numerical (mask value 0) so the model ignores them.

### Row and Feature Limits
*   **`max_num_rows`**: If the dataset exceeds this limit, the generator subsamples rows during `transform()` to prevent OOM (Out of Memory) errors [tabfm/src/classifier_and_regressor.py:1186]().
*   **`max_num_features`**: Limits the number of columns passed to the model. If the feature pool (original + crosses + SVD) is larger than this, only a subset is used for each estimator [tabfm/src/classifier_and_regressor.py:1185]().

Sources: `[tabfm/src/classifier_and_regressor.py:1651-1678]()`, `[tabfm/src/classifier_and_regressor.py:1180-1190]()`.

---

## Integration with Preprocessing

The `EnsembleGenerator` does not work in isolation; it wraps the `PreprocessingPipeline`. For each estimator, it:
1.  Permutes categorical values [tabfm/src/classifier_and_regressor.py:1546-1547]().
2.  Runs the `PreprocessingPipeline` (scaling, quantile transformation, etc.) [tabfm/src/classifier_and_regressor.py:1548-1549]().
3.  Applies the feature selection/shuffling indices defined in the config [tabfm/src/classifier_and_regressor.py:1552]().

This ensures that each ensemble member sees a slightly different "normalized" version of the data.

Sources: `[tabfm/src/classifier_and_regressor.py:1515-1570]()`, `[tabfm/src/classifier_and_regressor_test.py:37-90]()`.

---

# Page: Inference, Ensembling, and Calibration

# Inference, Ensembling, and Calibration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tabfm/src/classifier_and_regressor.py](tabfm/src/classifier_and_regressor.py)
- [tabfm/src/classifier_and_regressor_pytorch_test.py](tabfm/src/classifier_and_regressor_pytorch_test.py)
- [tabfm/src/classifier_and_regressor_test.py](tabfm/src/classifier_and_regressor_test.py)

</details>



This page details the inference pipeline of TabFM, focusing on how data is dispatched to the underlying backends (JAX or PyTorch), how ensemble predictions are aggregated, and how outputs are calibrated for statistical reliability.

## Inference Dispatch and Execution

The `_batch_forward` method serves as the primary entry point for model execution during inference [tabfm/src/classifier_and_regressor.py:1711-1715](). It handles the dispatch logic between JAX and PyTorch backends, ensuring that data is correctly padded and moved to the appropriate device.

### JAX Execution Flow
When using the JAX backend, TabFM utilizes `jax.jit` for optimized execution and `jax.sharding` for hardware parallelism.

1.  **Padding**: Input sequences are padded to multiples of 128 to maintain stable compilation shapes and optimize hardware utilization [tabfm/src/classifier_and_regressor.py:1738-1745]().
2.  **Sharding**: The system uses `NamedSharding` to distribute data across available devices. Data is sharded along the sample axis (replicated across other axes) using `PartitionSpec(None, "data", None)` [tabfm/src/classifier_and_regressor.py:1721-1736]().
3.  **Compiled Step**: The `_predict_step_fn` is a JIT-compiled function that executes the model's forward pass [tabfm/src/classifier_and_regressor.py:1678-1685]().

### PyTorch Execution Flow
The PyTorch backend follows a similar path but relies on standard PyTorch device management.

1.  **Device Transfer**: Data is transferred to the model's device (e.g., CUDA) and explicitly cast to `float32` to ensure numerical parity with the JAX implementation [tabfm/src/classifier_and_regressor.py:1762-1768]().
2.  **No-Grad Context**: Inference is wrapped in `torch.no_grad()` to disable gradient tracking and reduce memory overhead [tabfm/src/classifier_and_regressor.py:1697-1701]().
3.  **Step Function**: The `_predict_step_pytorch` function converts NumPy arrays to tensors and executes the `model.forward` call [tabfm/src/classifier_and_regressor.py:1694-1709]().

### System Entity Mapping: Inference Dispatch
The following diagram maps the logical inference flow to specific code entities.

```mermaid
graph TD
    subgraph "High-Level Interface"
        A["TabFMClassifier.predict()"] --> B["_batch_forward"]
        A2["TabFMRegressor.predict()"] --> B
    end

    subgraph "Dispatch Logic (_batch_forward)"
        B --> C{"Check Backend"}
        C -- "JAX" --> D["_predict_step_fn (JIT)"]
        C -- "PyTorch" --> E["_predict_step_pytorch"]
    end

    subgraph "Data Preparation"
        D --> D1["NamedSharding"]
        D --> D2["Sequence Padding (mod 128)"]
        E --> E1["float32 transfer"]
        E --> E2["torch.no_grad()"]
    end

    subgraph "Model Core"
        D1 & D2 --> F["jax/model.py: TabFM"]
        E1 & E2 --> G["pytorch/model.py: TabFM"]
    end
```
Sources: [tabfm/src/classifier_and_regressor.py:1675-1775](), [tabfm/src/pytorch/model.py:276-285]()

## Ensemble Aggregation

TabFM generates multiple "views" of the data via the `EnsembleGenerator`. Aggregating these predictions is critical for performance.

### Probability Aggregation Modes
For classification, the `average_logits` parameter determines how individual estimator outputs are combined [tabfm/src/classifier_and_regressor.py:1347-1350]():
*   **True (Mean Logits)**: Computes the arithmetic mean of the logits before applying softmax. This is the default and typically more robust.
*   **False (Mean Probs)**: Computes the softmax for each estimator individually and then averages the resulting probabilities.

### Non-Negative Least Squares (NNLS) Weighting
When `ensemble_weights_` are calculated, TabFM uses Out-of-Fold (OOF) predictions to determine the optimal weight for each estimator [tabfm/src/classifier_and_regressor.py:2276-2285]().
1.  **OOF Cross-Validation**: During `fit`, the model performs a K-Fold split (default 5-fold) [tabfm/src/classifier_and_regressor.py:2210-2215]().
2.  **Optimization**: It solves a constrained optimization problem using `scipy.optimize.nnls` to find weights that minimize the squared error between the ensemble prediction and the true labels, subject to non-negativity [tabfm/src/classifier_and_regressor.py:2287-2300]().

### Class Shifting
To increase diversity, TabFM applies a "class shift" to the target labels during training [tabfm/src/classifier_and_regressor.py:2018-2022](). If a shift of $k$ is applied, class $c$ becomes $(c + k) \pmod N$. During inference, the predicted logits are shifted back by $-k$ to restore the original class alignment [tabfm/src/classifier_and_regressor.py:1801-1804]().

Sources: [tabfm/src/classifier_and_regressor.py:1340-1360](), [tabfm/src/classifier_and_regressor.py:2270-2310]()

## Calibration

Calibration ensures that the predicted probabilities correspond to the true empirical frequencies. TabFM implements this via `_fit_calibration` and `_apply_calibration`.

### Implementation Details
The calibration is fitted using the OOF predictions generated during the training phase [tabfm/src/classifier_and_regressor.py:2250-2260]().

| Task Type | Method | Implementation |
| :--- | :--- | :--- |
| **Binary Classification** | Platt Scaling | Logistic regression on the logits [tabfm/src/classifier_and_regressor.py:1842-1850](). |
| **Multiclass Classification** | Vector Scaling | A simplified version of temperature scaling where each class has a learned scalar for its logit [tabfm/src/classifier_and_regressor.py:1852-1865](). |

### Calibration Data Flow
```mermaid
graph LR
    subgraph "Training Phase"
        T1["KFold OOF Predictions"] --> T2["_fit_calibration"]
        T2 --> T3["calibration_model_"]
    end

    subgraph "Inference Phase"
        I1["Aggregated Logits"] --> I2["_apply_calibration"]
        T3 -. "Parameters" .-> I2
        I2 --> I3["Calibrated Probs"]
    end
```
Sources: [tabfm/src/classifier_and_regressor.py:1838-1880](), [tabfm/src/classifier_and_regressor.py:2250-2265]()

## Out-of-Fold (OOF) Logic

The OOF logic is central to both ensembling and calibration. It prevents data leakage by ensuring that the metadata (weights and calibration parameters) are learned on data the model did not "see" in a specific ensemble configuration.

1.  **Fit**: The `fit` method checks if `use_oof` is enabled [tabfm/src/classifier_and_regressor.py:2210]().
2.  **Split**: `KFold` (from sklearn) splits the training data [tabfm/src/classifier_and_regressor.py:2215-2218]().
3.  **Cross-Fit**: For each fold, the model predicts the hold-out set using the ICL mechanism [tabfm/src/classifier_and_regressor.py:2230-2245]().
4.  **Storage**: These predictions are stored in `self.oof_predictions_` and used as the ground truth for fitting the NNLS weights and calibration models [tabfm/src/classifier_and_regressor.py:2248-2252]().

Sources: [tabfm/src/classifier_and_regressor.py:2205-2260]()

---

# Page: Model Distribution and Hugging Face Integration

# Model Distribution and Hugging Face Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tabfm/src/hugging_face/convert_and_upload.py](tabfm/src/hugging_face/convert_and_upload.py)
- [tabfm/src/hugging_face/torch_convert.py](tabfm/src/hugging_face/torch_convert.py)
- [tabfm/src/jax/tabfm_v1_0_0.py](tabfm/src/jax/tabfm_v1_0_0.py)
- [tabfm/src/pytorch/model.py](tabfm/src/pytorch/model.py)
- [tabfm/src/pytorch/tabfm_v1_0_0.py](tabfm/src/pytorch/tabfm_v1_0_0.py)

</details>



TabFM distributes pre-trained weights for both JAX and PyTorch backends via the Hugging Face Hub. This page details the hosting structure, the automated conversion pipeline from JAX to PyTorch, and the parity verification mechanisms that ensure cross-framework consistency.

## Hugging Face Repositories

TabFM maintains two distinct repositories on Hugging Face to serve the different backend implementations. Each repository contains weights for both "classification" and "regression" model types.

| Backend | Repository ID (`HF_REPO_ID`) | Primary Format |
| :--- | :--- | :--- |
| **JAX** | `google/tabfm-1.0.0-jax` | Orbax Checkpoint |
| **PyTorch** | `google/tabfm-1.0.0-pytorch` | `pytorch_model.bin` |

### Repository Structure
The repositories are organized by task type. For example, the PyTorch repository contains:
- `config.json`: Root metadata describing the model version and framework [[tabfm/src/hugging_face/convert_and_upload.py:213-217]().]
- `classification/pytorch_model.bin`: State dict for the classification model [[tabfm/src/hugging_face/convert_and_upload.py:163-165]().]
- `classification/config.json`: Architecture parameters for the classification variant [[tabfm/src/hugging_face/convert_and_upload.py:167-176]().]
- `regression/pytorch_model.bin`: State dict for the regression model [[tabfm/src/hugging_face/convert_and_upload.py:163-165]().]

**Sources:**
- [tabfm/src/jax/tabfm_v1_0_0.py:34-34]()
- [tabfm/src/pytorch/tabfm_v1_0_0.py:24-24]()
- [tabfm/src/hugging_face/convert_and_upload.py:160-178]()

---

## Weight Conversion Pipeline

The conversion pipeline transforms JAX/Flax parameters (stored as Orbax checkpoints) into PyTorch state dicts. This process is handled by the `convert_and_upload.py` CLI tool.

### Conversion Logic Flow
The conversion follows a strict mapping process to bridge the differences between JAX's functional parameter trees and PyTorch's object-oriented `nn.Module` state.

### Code Entity Relationship: Conversion Process
The following diagram maps the high-level conversion steps to the specific functions in `torch_convert.py` and `convert_and_upload.py`.

```mermaid
graph TD
    subgraph "Input Space (JAX)"
        A["Orbax Checkpoint"] --> B["tabfm_v1_0_0.load()"]
        B --> C["jax_params()"]
    end

    subgraph "Mapping Logic (torch_convert.py)"
        C -- "Flat Dict" --> D["to_jax_name()"]
        D -- "Remapped Keys" --> E["convert()"]
    end

    subgraph "Verification & Output"
        E -- "State Dict" --> F["torch_model.load_state_dict()"]
        F --> G["verify_parity()"]
        G -- "Max Diff < 1e-4" --> H["save_checkpoint()"]
    end

    style C font-family:monospace
    style D font-family:monospace
    style E font-family:monospace
    style G font-family:monospace
```
**Sources:**
- [tabfm/src/hugging_face/convert_and_upload.py:82-124]()
- [tabfm/src/hugging_face/torch_convert.py:22-82]()

### Key Transformation Functions

1.  **`jax_params(m)`**: Flattens the JAX `nnx.state` into a flat dictionary where keys are string paths (e.g., `icl_predictor.blocks.0.attn.q_proj.kernel`) [[tabfm/src/hugging_face/torch_convert.py:22-25]().]
2.  **`to_jax_name(tkey)`**: Maps PyTorch keys to JAX equivalents.
    *   **MLP Layer Alignment**: PyTorch `layers.k` (consecutive Linears) maps to JAX `layers.2k` because JAX includes activation modules in the child list [[tabfm/src/hugging_face/torch_convert.py:38-41]().]
    *   **Vmap Unstacking**: Identifies indices for weights that were vectorized in JAX (e.g., transformer blocks) [[tabfm/src/hugging_face/torch_convert.py:32-35]().]
3.  **`convert(jax_p, torch_model)`**: Performs the actual tensor transfer.
    *   **Kernel Transposition**: JAX `Linear` kernels are stored as `[in, out]`, while PyTorch expects `[out, in]`. The converter automatically transposes 2D kernels [[tabfm/src/hugging_face/torch_convert.py:76-77]().]
    *   **Bias Handling**: If JAX weights lack a bias (due to `use_bias=False`), the converter initializes PyTorch biases to zero [[tabfm/src/hugging_face/torch_convert.py:69-72]().]

**Sources:**
- [tabfm/src/hugging_face/torch_convert.py:22-82]()

---

## Parity Verification

To ensure the PyTorch port is numerically faithful to the JAX original, a parity check is performed during conversion using `verify_parity()`.

### Verification Mechanism
1.  **Input Synchronization**: Identical random tensors for features (`x`), targets (`y`), and training sizes (`ts`) are generated using a fixed-seed `numpy.random.default_rng(0)` [[tabfm/src/hugging_face/convert_and_upload.py:133-142]().]
2.  **Forward Pass**: Both models execute a forward pass in `eval` mode [[tabfm/src/hugging_face/convert_and_upload.py:114-118]().]
3.  **Comparison**: The maximum absolute difference between JAX and PyTorch outputs is calculated.
    *   **Threshold**: The conversion is only considered successful if the `max_diff` is less than `1e-4` [[tabfm/src/hugging_face/convert_and_upload.py:120-121]().]

### Data Flow: Parity Check
This diagram illustrates how data flows through both backend implementations to validate the conversion.

```mermaid
graph LR
    Input["Random Inputs (NumPy)"] --> JAX_In["jnp.asarray()"]
    Input --> PT_In["torch.tensor()"]
    
    subgraph "JAX Backend"
        JAX_In --> JModel["TabFM (JAX)"]
        JModel --> JOut["jout (NumPy)"]
    end
    
    subgraph "PyTorch Backend"
        PT_In --> PModel["TabFM (PyTorch)"]
        PModel --> POut["tout (NumPy)"]
    end
    
    JOut --> Diff["np.abs(jout - tout)"]
    POut --> Diff
    Diff --> Result{"max_diff < 1e-4?"}
```
**Sources:**
- [tabfm/src/hugging_face/convert_and_upload.py:131-151]()
- [tabfm/src/hugging_face/torch_convert.py:112-118]()

---

## Automated CLI Tool: `convert_and_upload.py`

The `convert_and_upload.py` script automates the end-to-end workflow of downloading JAX weights, converting them, verifying parity, and uploading to Hugging Face.

### Command Line Arguments
| Flag | Description |
| :--- | :--- |
| `--model_type` | `classification`, `regression`, or `all` [[tabfm/src/hugging_face/convert_and_upload.py:51-56]().] |
| `--output_dir` | Local path to save the `.bin` files [[tabfm/src/hugging_face/convert_and_upload.py:57-62]().] |
| `--repo_id` | Target HF repository (e.g., `google/tabfm-1.0.0-pytorch`) [[tabfm/src/hugging_face/convert_and_upload.py:63-68]().] |
| `--checkpoint_path` | Local JAX checkpoint path (if not downloading from HF) [[tabfm/src/hugging_face/convert_and_upload.py:75-79]().] |

### Execution Logic
1.  **Environment Setup**: Forces JAX to CPU mode (`JAX_PLATFORMS=cpu`) to ensure the converter runs on standard hardware without GPU/TPU requirements [[tabfm/src/hugging_face/convert_and_upload.py:187-187]().]
2.  **Conversion Loop**: Iterates through requested model types, running `convert_model()` for each [[tabfm/src/hugging_face/convert_and_upload.py:196-202]().]
3.  **Hugging Face Upload**: Uses `HfApi.upload_file` and `HfApi.upload_folder` to push weights and JSON configs to the hub [[tabfm/src/hugging_face/convert_and_upload.py:209-232]().]

**Sources:**
- [tabfm/src/hugging_face/convert_and_upload.py:49-80]()
- [tabfm/src/hugging_face/convert_and_upload.py:181-233]()

---

# Page: Benchmarking and Results

# Benchmarking and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tabarena_classification_example.py](examples/tabarena_classification_example.py)
- [examples/tabarena_regression_example.py](examples/tabarena_regression_example.py)
- [results/.gitkeep](results/.gitkeep)
- [results/tabfm-ensemble-jax-tpu-tabarena-classification.parquet](results/tabfm-ensemble-jax-tpu-tabarena-classification.parquet)
- [results/tabfm-ensemble-jax-tpu-tabarena-regression.parquet](results/tabfm-ensemble-jax-tpu-tabarena-regression.parquet)
- [results/tabfm-jax-tpu-tabarena-classification.parquet](results/tabfm-jax-tpu-tabarena-classification.parquet)
- [results/tabfm-jax-tpu-tabarena-regression.parquet](results/tabfm-jax-tpu-tabarena-regression.parquet)

</details>



This page provides a technical overview of the TabArena benchmarking suite, the evaluation methodologies used for TabFM, and the interpretation of pre-computed results stored within the repository.

## TabArena Benchmarking Suite

TabArena is the primary evaluation framework for TabFM, consisting of curated tasks from OpenML designed to test tabular model performance across diverse domains. The benchmarking logic is demonstrated in the `examples/` directory through scripts that interface with OpenML to fetch specific task IDs, splits, and metadata.

### Data Flow for Benchmarking
The evaluation process follows a structured pipeline from raw OpenML data to final performance metrics.

**TabArena Evaluation Pipeline**
```mermaid
graph TD
    subgraph "OpenML Data Layer"
        TaskID["TASK_ID (e.g., 363685)"] --> Task["openml.tasks.get_task()"]
        Task --> Dataset["task.get_dataset()"]
        Dataset --> Splits["task.download_split()"]
    end

    subgraph "TabFM Processing"
        Splits --> Fold0["Fold 0 / Repeat 0"]
        Fold0 --> Fit["clf.fit(X_train, y_train)"]
        Fit --> Predict["clf.predict_proba(X_test)"]
    end

    subgraph "Metric Calculation"
        Predict --> Metrics["sklearn.metrics"]
        Metrics --> ROC["ROC AUC"]
        Metrics --> LL["Log Loss"]
        Metrics --> RMSE["RMSE"]
    end

    Fit -.-> |"Internal"| Enc["CategoricalOrdinalEncoder"]
```
Sources: [examples/tabarena_classification_example.py:34-56](), [examples/tabarena_regression_example.py:35-59]()

## Evaluation Metrics

TabFM is evaluated using standard industry metrics to ensure comparability with other tabular models (e.g., XGBoost, CatBoost).

### Classification Metrics
For classification tasks, TabFM focuses on probability-based metrics:
*   **ROC AUC**: For binary classification, the second sorted label is treated as the positive class [examples/tabarena_classification_example.py:75-79](). For multiclass, a "one-vs-rest" (OvR) macro-averaged AUC is calculated [examples/tabarena_classification_example.py:81-83]().
*   **Log Loss**: Evaluates the quality of predicted probabilities against the ground truth labels [examples/tabarena_classification_example.py:74-74]().

### Regression Metrics
For regression tasks, the suite reports:
*   **RMSE (Root Mean Squared Error)**: The primary error metric [examples/tabarena_regression_example.py:72-72]().
*   **R² (Coefficient of Determination)**: Measures the proportion of variance explained [examples/tabarena_regression_example.py:73-73]().
*   **MAE (Mean Absolute Error)**: Provides a linear error scale [examples/tabarena_regression_example.py:73-73]().

## Pre-computed Results (`results/`)

The repository contains pre-computed performance data in Apache Parquet format. These files represent the performance of TabFM v1.0.0 across the full TabArena suite.

### Result File Schema
The result files (e.g., `results/tabfm-jax-tpu-tabarena-classification.parquet`) contain the following columns:
*   `dataset`: The name of the OpenML dataset [results/tabfm-jax-tpu-tabarena-classification.parquet:2-2]().
*   `fold`: The cross-validation fold index [results/tabfm-jax-tpu-tabarena-classification.parquet:4-4]().
*   `method`: The preset used (`TabFM` for default or `TabFM-Ensemble`) [results/tabfm-ensemble-jax-tpu-tabarena-classification.parquet:5-5]().
*   `metric`: The specific metric being reported (e.g., `roc_auc`, `log_loss`, `rmse`) [results/tabfm-jax-tpu-tabarena-classification.parquet:19-19]().
*   `metric_error`: The numerical value of the metric [results/tabfm-jax-tpu-tabarena-classification.parquet:23-23]().
*   `problem_type`: Either `binary`, `multiclass`, or `regression` [results/tabfm-jax-tpu-tabarena-classification.parquet:20-20]().

### Key Result Variants
The results are partitioned by backend, hardware, and model configuration:

| File Pattern | Description |
| :--- | :--- |
| `tabfm-jax-tpu-...` | Results using the JAX backend on TPU hardware. |
| `tabfm-ensemble-...` | Results utilizing the `.ensemble()` preset (feature crosses, SVD, and NNLS weighting). |
| `...-classification.parquet` | Metrics for classification tasks (ROC AUC, Log Loss). |
| `...-regression.parquet` | Metrics for regression tasks (RMSE). |

Sources: [results/tabfm-jax-tpu-tabarena-classification.parquet:1-25](), [results/tabfm-ensemble-jax-tpu-tabarena-regression.parquet:1-12]()

## Reproducing Benchmarks

Users can reproduce specific benchmarks using the provided example scripts. These scripts demonstrate how to load a specific fold from OpenML and compare the "default" preset against the "ensemble" preset.

### Implementation Logic
The `run_example` function in the benchmarking scripts handles the end-to-end evaluation for a single task:

1.  **Model Loading**: Loads the model for the specified backend (JAX or PyTorch) [examples/tabarena_classification_example.py:97-102]().
2.  **Data Loading**: Fetches the specific fold (Repeat 0, Fold 0) from OpenML [examples/tabarena_classification_example.py:104-104]().
3.  **Default Evaluation**: Initializes `TabFMClassifier` (or `TabFMRegressor`) with default settings and runs the `_evaluate` helper [examples/tabarena_classification_example.py:107-110]().
4.  **Ensemble Evaluation**: Initializes the model via the `.ensemble()` class method, which enables feature engineering and calibration [examples/tabarena_classification_example.py:111-114]().

**Entity Mapping: Benchmarking Script to API**
```mermaid
graph LR
    subgraph "Script: tabarena_classification_example.py"
        Run["run_example()"]
        Eval["_evaluate()"]
    end

    subgraph "Core API: classifier_and_regressor.py"
        Clf["TabFMClassifier"]
        Ens["TabFMClassifier.ensemble()"]
    end

    subgraph "Data Source"
        OML["OpenML Task 363685"]
    end

    Run --> OML
    Run --> Clf
    Run --> Ens
    Eval --> Clf
    Eval --> Ens
```
Sources: [examples/tabarena_classification_example.py:59-84](), [examples/tabarena_classification_example.py:87-115]()

### Hardware and Compilation
When running these benchmarks for the first time, JAX will perform AOT (Ahead-of-Time) compilation for the `_predict_step_fn`. This may take several minutes depending on the CPU/GPU/TPU capabilities [examples/tabarena_classification_example.py:121-122](). Subsequent runs on the same hardware with the same input shapes will be significantly faster.

Sources: [examples/tabarena_classification_example.py:1-128](), [examples/tabarena_regression_example.py:1-117](), [results/tabfm-jax-tpu-tabarena-classification.parquet:1-31]()

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest_and_autopublish.yml](.github/workflows/pytest_and_autopublish.yml)
- [conftest.py](conftest.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of the development workflow, testing strategy, and automated release pipeline for the TabFM project. The repository is designed to support multi-backend development (JAX and PyTorch) while maintaining strict numerical parity and code quality through automated checks.

### Workflow Overview

The TabFM development cycle emphasizes cross-backend consistency. Because the model is implemented in both JAX/Flax and PyTorch, the development workflow includes specialized testing to ensure that architectural changes in one backend are correctly reflected in the other.

1.  **Environment Setup**: Developers use `pip install -e .[dev,jax,pytorch]` to install the project in editable mode with all development and backend dependencies [pyproject.toml:62-67]().
2.  **Code Quality**: The project enforces Google style-guide formatting using `pyink` and linting via `pylint` [pyproject.toml:83-88]().
3.  **Testing**: Local testing is performed using `pytest`, often with the `-n auto` flag to parallelize execution across CPU cores [.github/workflows/pytest_and_autopublish.yml:46-46]().
4.  **Automation**: GitHub Actions manage the continuous integration (CI) suite and handle automated releases to PyPI when version numbers are incremented.

### Testing Strategy

The testing infrastructure is designed to handle the optional nature of TabFM's backends. Since a user might only have JAX or PyTorch installed, the test runner dynamically adjusts its collection phase to avoid `ModuleNotFoundError` [conftest.py:29-33]().

#### Backend-Specific and Parity Testing
The suite is divided into three main categories:
*   **Core Logic Tests**: Validate the high-level `TabFMClassifier` and `TabFMRegressor` interfaces [tabfm/src/classifier_and_regressor_test.py]().
*   **Backend Implementation Tests**: Deep-dive tests for the JAX `model.py` and PyTorch `model.py` implementations.
*   **Cross-Backend Parity**: Specialized tests that compare the output of the JAX and PyTorch models on identical inputs to ensure numerical equivalence [tabfm/src/pytorch/model_test.py:44-47]().

For a detailed breakdown of the test organization and how to run specific suites, see **[Testing Infrastructure](#6.1)**.

### CI/CD and Release Automation

TabFM utilizes a unified GitHub Actions workflow to manage both quality assurance and package distribution. The pipeline ensures that no code is published to PyPI unless it passes the full test suite across all supported backends.

#### CI/CD Pipeline Flow
The following diagram illustrates the relationship between the code repository, the CI environment, and the distribution targets.

**TabFM CI/CD Pipeline**
```mermaid
graph TD
    subgraph "Local_Development"
        [Developer] -- "git push" --> GitHub_Repo["GitHub Repository"]
    end

    subgraph "GitHub_Actions_Runner"
        GitHub_Repo -- "trigger" --> Pytest_Job["pytest-job (Ubuntu 3.11)"]
        
        subgraph "Environment_Setup"
            Pytest_Job --> Install_Deps["pip install -e .[dev,jax,pytorch]"]
        end
        
        subgraph "Execution"
            Install_Deps --> Run_Pytest["pytest -vv -n auto"]
        end
        
        Run_Pytest -- "Success" --> Publish_Job["publish-job"]
    end

    subgraph "Distribution"
        Publish_Job -- "etils-actions/pypi-auto-publish" --> PyPI["PyPI (tabfm)"]
        Publish_Job -- "Release Tag" --> GitHub_Releases["GitHub Releases"]
    end

    style GitHub_Repo stroke-dasharray: 5 5
```
Sources: [.github/workflows/pytest_and_autopublish.yml:21-69](), [pyproject.toml:45-67]()

The release process is "auto-publish" based: when a developer increases the `__version__` string in the codebase and merges to `main`, the `publish-job` automatically detects the version bump and pushes the new build to PyPI [.github/workflows/pytest_and_autopublish.yml:63-69]().

For details on the specific GitHub Actions configuration and build system, see **[CI/CD Pipeline and Automated Publishing](#6.2)**.

### System Entity Mapping

To assist developers in navigating the development environment, the following diagram maps the logical development tasks to the specific configuration files and tools used in the repository.

**Development Tooling Map**
```mermaid
graph LR
    subgraph "Dependency_Management"
        [pyproject.toml] --> |"Defines Extras"| JAX_Extra["[jax]"]
        [pyproject.toml] --> |"Defines Extras"| PT_Extra["[pytorch]"]
        [pyproject.toml] --> |"Build Backend"| flit_core["flit_core.buildapi"]
    end

    subgraph "Test_Execution"
        [conftest.py] --> |"Configures"| absl_flags["absl.flags"]
        [conftest.py] --> |"Filters"| collect_ignore["collect_ignore"]
        pytest["pytest"] --> |"Reads"| [conftest.py]
    end

    subgraph "Linting_and_Formatting"
        [pyink] --> |"Style"| Google_Style["Google Style Guide"]
        [.pylintrc] --> |"Rules"| pylint["pylint"]
    end

    JAX_Extra -.-> |"Required for"| JAX_Tests["jax/model_test.py"]
    PT_Extra -.-> |"Required for"| PT_Tests["pytorch/model_test.py"]
```
Sources: [pyproject.toml:90-94](), [conftest.py:34-48](), [pyproject.toml:83-88]()

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `flit_core` | Build backend used to generate wheels and source distributions. | [pyproject.toml:93-94]() |
| `collect_ignore` | List used to skip tests if optional backends are missing. | [conftest.py:36-47]() |
| `pytest_configure` | Hook used to initialize `absl` flags for compatibility with `absltest`. | [conftest.py:50-54]() |
| `pypi-auto-publish` | Action that compares local version to PyPI and publishes on increase. | [.github/workflows/pytest_and_autopublish.yml:64-69]() |

**Sources:**
- [.github/workflows/pytest_and_autopublish.yml:1-69]()
- [pyproject.toml:1-104]()
- [conftest.py:1-54]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest_and_autopublish.yml](.github/workflows/pytest_and_autopublish.yml)
- [conftest.py](conftest.py)
- [tabfm/src/classifier_and_regressor_pytorch_test.py](tabfm/src/classifier_and_regressor_pytorch_test.py)
- [tabfm/src/classifier_and_regressor_test.py](tabfm/src/classifier_and_regressor_test.py)
- [tabfm/src/jax/checkpointing_test.py](tabfm/src/jax/checkpointing_test.py)
- [tabfm/src/jax/model_test.py](tabfm/src/jax/model_test.py)
- [tabfm/src/pytorch/model_test.py](tabfm/src/pytorch/model_test.py)

</details>



The TabFM test suite is designed to ensure numerical parity across backends (JAX and PyTorch), verify the integrity of the high-level scikit-learn wrappers, and validate model persistence mechanisms. The infrastructure utilizes `pytest` as the primary runner, while leveraging `absltest` and `chex` for rigorous assertion checking and deterministic parameter initialization.

## Backend-Conditional Test Collection

The repository uses a centralized `conftest.py` to manage test collection based on the available environment. Since JAX and PyTorch are optional dependencies, the test runner dynamically ignores modules that require a missing backend to prevent `ModuleNotFoundError` during CI execution.

### Logic for Test Selection
The `collect_ignore` list is populated based on the presence of `torch` and `jax` packages [conftest.py:34-47]().

| Condition | Ignored Tests |
| :--- | :--- |
| **Missing PyTorch** | `classifier_and_regressor_pytorch_test.py` |
| **Missing JAX** | `jax/model_test.py`, `jax/checkpointing_test.py` |
| **Missing Either** | `pytorch/model_test.py` (Parity Test) |

Additionally, the `pytest_configure` hook ensures that `absl` flags (like `--test_tmpdir`) are initialized correctly even when running under `pytest`, preventing `UnparsedFlagAccessError` in tests inheriting from `absltest.TestCase` [conftest.py:50-54]().

**Sources:** [conftest.py:15-54]()

---

## Core Test Suites

### 1. High-Level API Tests
The primary interface for users is tested in `classifier_and_regressor_test.py` (JAX-based) and `classifier_and_regressor_pytorch_test.py`. These tests verify:
*   **Ensemble Generation:** Validates that `EnsembleGenerator` correctly applies categorical permutations and feature shuffling [tabfm/src/classifier_and_regressor_test.py:35-90]().
*   **Fit/Predict Contract:** Ensures that `TabFMClassifier` and `TabFMRegressor` adhere to the scikit-learn API, producing correctly shaped outputs for both point predictions and probabilities [tabfm/src/classifier_and_regressor_pytorch_test.py:27-102]().

### 2. Model Dependency and Perturbation
`jax/model_test.py` contains critical tests for the Transformer architecture's logic.
*   **Deterministic Initialization:** The `_init_model_deterministically` function uses `hashlib` to derive parameter seeds from their names, ensuring reproducible tests across different hardware [tabfm/src/jax/model_test.py:30-54]().
*   **Causal Dependencies:** The `test_call_dependencies_with_perturbation` test ensures that the In-Context Learning (ICL) mechanism respects sample boundaries. It verifies that perturbing a training sample affects all subsequent test predictions, whereas perturbing a test sample only affects its own prediction [tabfm/src/jax/model_test.py:124-163]().

### 3. Backend Parity
The `pytorch/model_test.py` suite is responsible for cross-backend verification. It instantiates both a JAX `TabFM` and a PyTorch `TabFM`, converts the JAX weights using `convert()`, and runs identical input tensors through both models [tabfm/src/pytorch/model_test.py:54-141](). It asserts that the numerical discrepancy (max difference) remains below $1 \times 10^{-4}$ [tabfm/src/pytorch/model_test.py:149-158]().

### 4. Checkpointing
`jax/checkpointing_test.py` validates the persistence of model states and training iterators.
*   **State Restoration:** It verifies that `save_checkpoint_state` and `restore_checkpoint_state` correctly handle `nnx.ModelAndOptimizer` objects [tabfm/src/jax/checkpointing_test.py:68-96]().
*   **Iterator Persistence:** It uses a `DummyDatasetIter` to confirm that the dataset position is saved and resumed accurately [tabfm/src/jax/checkpointing_test.py:31-46, 101-102]().

**Sources:** [tabfm/src/classifier_and_regressor_test.py:35-191](), [tabfm/src/classifier_and_regressor_pytorch_test.py:25-102](), [tabfm/src/jax/model_test.py:30-163](), [tabfm/src/pytorch/model_test.py:54-162](), [tabfm/src/jax/checkpointing_test.py:31-106]()

---

## Execution Flow and CI Integration

Tests are executed in parallel using `pytest -n auto` within the GitHub Actions workflow. The environment is prepared by installing the package with `dev`, `jax`, and `pytorch` extras to ensure all backend-specific tests are collected [ .github/workflows/pytest_and_autopublish.yml:41-46]().

### Data Flow: Parity Testing
This diagram illustrates how `pytorch/model_test.py` bridges the JAX and PyTorch implementations to ensure consistency.

Title: Cross-Backend Parity Verification Flow
```mermaid
graph TD
    subgraph "JAX Space"
        J_MOD["jax.model.TabFM"]
        J_PAR["jax_params()"]
    end

    subgraph "PyTorch Space"
        P_MOD["pytorch.model.TabFM"]
        CONV["torch_convert.convert()"]
        LOAD["load_state_dict()"]
    end

    J_MOD --> J_PAR
    J_PAR --> CONV
    CONV --> LOAD
    LOAD --> P_MOD

    INP["Input Tensors (NumPy)"]
    INP -->|"jnp.array"| J_MOD
    INP -->|"torch.from_numpy"| P_MOD

    J_MOD -->|"jax_out"| COMP["Numerical Comparison"]
    P_MOD -->|"torch_out"| COMP
    COMP -->|"max_diff < 1e-4"| RESULT["Test Pass/Fail"]
```
**Sources:** [tabfm/src/pytorch/model_test.py:54-162](), [tabfm/src/hugging_face/torch_convert.py:23]()

---

## Model Dependency Logic

The testing infrastructure strictly validates the Transformer's hierarchical attention mechanism. The `test_call_dependencies_with_perturbation` ensures that the `train_size` parameter correctly partitions the input sequence `T` into context and query samples.

Title: Perturbation Analysis of ICL Attention
```mermaid
graph LR
    subgraph "Input Sequence [T]"
        TRAIN["Training Samples [0:train_size]"]
        TEST["Test Samples [train_size:T]"]
    end

    subgraph "Model Forward Pass"
        ICL["ICL Attention Blocks"]
    end

    TRAIN -->|"Perturb X or y"| ICL
    TEST -->|"Perturb X"| ICL
    
    ICL --> OUT_TRAIN["Training Logits (Ignored)"]
    ICL --> OUT_TEST["Test Predictions"]

    subgraph "Verification Logic"
        V1["Perturb Train -> All Test Predictions Change"]
        V2["Perturb Test_i -> Only Prediction_i Changes"]
    end

    OUT_TEST --> V1
    OUT_TEST --> V2
```
**Sources:** [tabfm/src/jax/model_test.py:113-163]()

### Key Test Classes and Functions

| Entity | File | Role |
| :--- | :--- | :--- |
| `_init_model_deterministically` | `jax/model_test.py` | Ensures weights are identical across runs for parity tests. |
| `EnsembleGeneratorTest` | `classifier_and_regressor_test.py` | Validates data augmentation and ensembling logic. |
| `CheckpointingTest` | `jax/checkpointing_test.py` | Tests `Orbax` integration for state saving/restoration. |
| `PyTorchModelTest` | `pytorch/model_test.py` | Orchestrates the JAX-to-PyTorch numerical fidelity check. |
| `pytest_configure` | `conftest.py` | Handles `absl` flag parsing for `pytest` compatibility. |

**Sources:** [tabfm/src/jax/model_test.py:30](), [tabfm/src/classifier_and_regressor_test.py:35](), [tabfm/src/jax/checkpointing_test.py:48](), [tabfm/src/pytorch/model_test.py:26](), [conftest.py:50]()

---

# Page: CI/CD Pipeline and Automated Publishing

# CI/CD Pipeline and Automated Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/pytest_and_autopublish.yml](.github/workflows/pytest_and_autopublish.yml)
- [.pylintrc](.pylintrc)
- [BUILD](BUILD)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MODULE.bazel](MODULE.bazel)
- [conftest.py](conftest.py)

</details>



The TabFM repository utilizes a unified GitHub Actions workflow to manage continuous integration and automated releases. This pipeline ensures code quality through parallelized testing across multiple backends (JAX and PyTorch) and automates the distribution of the package to PyPI when version increments are detected on the main branch.

## GitHub Actions Workflow: pytest_and_autopublish.yml

The primary CI/CD logic is defined in `.github/workflows/pytest_and_autopublish.yml`. It is triggered on every `push` to the repository and via `workflow_dispatch` for manual runs [.github/workflows/pytest_and_autopublish.yml:18-18]().

### 1. The pytest-job
This job validates the codebase against the supported Python environment.

*   **Environment**: Runs on `ubuntu-latest` using Python 3.11 [.github/workflows/pytest_and_autopublish.yml:22-35]().
*   **Dependency Installation**: The job installs the package in editable mode with all optional extras: `pip install -e .[dev,jax,pytorch]` [.github/workflows/pytest_and_autopublish.yml:41-41](). This ensures that both the JAX-based and PyTorch-based model implementations are testable.
*   **Execution**: Tests are executed in parallel using `pytest -vv -n auto` [.github/workflows/pytest_and_autopublish.yml:46-46]().
*   **Concurrency**: To save resources, `cancel-in-progress: true` is set for the workflow group, ensuring only the latest commit on a branch is tested [.github/workflows/pytest_and_autopublish.yml:25-27]().

### 2. The publish-job
This job handles the automated release of the `tabfm` package to PyPI.

*   **Conditions**: Publishing only occurs if the `pytest-job` succeeds, the repository is the official `google-research/tabfm`, and the branch is `main` [.github/workflows/pytest_and_autopublish.yml:53-56]().
*   **Mechanism**: It uses the `etils-actions/pypi-auto-publish` action [.github/workflows/pytest_and_autopublish.yml:64-64]().
*   **Logic**: The action compares the local version (defined in the package) against the version currently available on PyPI. If the local version is higher, it triggers a release.
*   **Changelog**: The `parse-changelog: true` flag enables automatic extraction of release notes from the commit history [.github/workflows/pytest_and_autopublish.yml:68-68]().
*   **Authentication**: It requires a `PYPI_API_TOKEN` secret for PyPI access and a `GITHUB_TOKEN` for writing release metadata [.github/workflows/pytest_and_autopublish.yml:66-67]().

### Data Flow and Job Dependencies

The following diagram illustrates the progression from code push to package distribution.

**CI/CD Pipeline Flow**
```mermaid
graph TD
    Trigger["push / workflow_dispatch"] --> Checkout["actions/checkout@v4"]
    Checkout --> Setup["actions/setup-python@v5 (3.11)"]
    Setup --> Install["pip install -e .[dev,jax,pytorch]"]
    Install --> Pytest["pytest-job: pytest -vv -n auto"]
    
    subgraph "Verification Logic"
    Pytest --> Conftest["conftest.py: backend-aware collection"]
    end

    Pytest -- "Success & Branch == main" --> Publish["publish-job: pypi-auto-publish"]
    Publish -- "Version Comparison" --> PyPI["PyPI Repository"]
```
**Sources:** [.github/workflows/pytest_and_autopublish.yml:18-69](), [conftest.py:34-47]()

## Testing Infrastructure and Backend Handling

Because TabFM supports multiple backends, the test suite must gracefully handle environments where one or more backends (JAX or PyTorch) might be missing.

### Dynamic Test Collection
The `conftest.py` file manages backend-specific test exclusions. It checks for the presence of `torch` and `jax` using `importlib.util.find_spec` [conftest.py:34-35](). 

*   **PyTorch Backend**: If `torch` is missing, `classifier_and_regressor_pytorch_test.py` is ignored [conftest.py:37-38]().
*   **JAX Backend**: If `jax` is missing, `jax/model_test.py` and `jax/checkpointing_test.py` are ignored [conftest.py:39-43]().
*   **Parity Tests**: The cross-backend parity test `pytorch/model_test.py` is only collected if **both** backends are installed [conftest.py:46-47]().

### ABSL Flag Integration
The test suite uses `absltest.TestCase` helpers. To prevent `UnparsedFlagAccessError` when running under `pytest`, `conftest.py` includes a `pytest_configure` hook that manually parses flags if they haven't been initialized [conftest.py:50-54]().

**Sources:** [conftest.py:15-54]()

## Code Style and Governance

### Static Analysis
The project enforces the Google Python Style Guide using:
*   **Pyink**: A Google-internal fork of Black for code formatting.
*   **Pylint**: Configured via `.pylintrc` to ignore specific directories like `third_party` [.pylintrc:11-11]() and disable specific rules (e.g., `abstract-method`, `attribute-defined-outside-init`) to accommodate the Flax/NNX and PyTorch module patterns [.pylintrc:53-131]().

### Ownership
The `CODEOWNERS` file designates specific maintainers who are automatically requested for review on pull requests for any file in the repository [.github/CODEOWNERS:1-3]().

### Bazel Support
While primarily a Python-pip project, the repository includes Bazel configuration for hermetic builds:
*   `MODULE.bazel`: Defines the module name (`tabfm`), version, and dependencies via `rules_python` [MODULE.bazel:1-6]().
*   `pip.parse`: Configures the Python 3.11 interpreter and points to `requirements.txt`, including custom index URLs for PyTorch CPU wheels [MODULE.bazel:10-15]().

**Code Entity to Pipeline Mapping**
```mermaid
classDiagram
    class GithubWorkflow {
        +pytest_job
        +publish_job
    }
    class PytestJob {
        +pip_install_extras
        +pytest_parallel_execution
    }
    class Conftest {
        +collect_ignore
        +pytest_configure()
    }
    class PypiAutoPublish {
        +PYPI_API_TOKEN
        +parse_changelog
    }
    class BazelBuild {
        +MODULE_bazel
        +pip_parse
    }

    GithubWorkflow *-- PytestJob
    GithubWorkflow *-- PypiAutoPublish
    PytestJob ..> Conftest : uses
    PytestJob ..> BazelBuild : alternative_build
```
**Sources:** [.github/workflows/pytest_and_autopublish.yml:21-69](), [conftest.py:34-54](), [MODULE.bazel:1-18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tabarena_classification_example.py](examples/tabarena_classification_example.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tabfm/src/classifier_and_regressor.py](tabfm/src/classifier_and_regressor.py)
- [tabfm/src/classifier_and_regressor_test.py](tabfm/src/classifier_and_regressor_test.py)
- [tabfm/src/jax/model.py](tabfm/src/jax/model.py)
- [tabfm/src/jax/tabfm_v1_0_0.py](tabfm/src/jax/tabfm_v1_0_0.py)
- [tabfm/src/pytorch/model.py](tabfm/src/pytorch/model.py)

</details>



This page provides definitions for codebase-specific terms, architectural components, and domain concepts used within the TabFM repository.

## Core Concepts

### In-Context Learning (ICL)
In the context of TabFM, ICL refers to the model's ability to perform supervised learning (classification or regression) by processing a concatenated sequence of labeled "support" examples and unlabeled "query" examples in a single forward pass. The model "learns" the mapping from features to targets from the context provided in the input tensor, rather than through weight updates.
*   **Implementation**: Handled by the `ICLearning` class which manages 24 transformer blocks [tabfm/src/jax/model.py:1085-1105]().
*   **Data Flow**: The model accepts a 3D tensor where the sequence dimension contains both training rows and the target test rows [tabfm/src/classifier_and_regressor.py:1118-1135]().

### Column-Row-ICL Hierarchy
The TabFM architecture processes tabular data through three distinct attention stages to handle the structural properties of tables (permutation invariance of columns, relationship between rows).

| Stage | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Column Attention** | `ColEmbedding` | Aggregates information across features within a single row using Set Transformers [tabfm/src/jax/model.py:917-945](). |
| **Row Interaction** | `RowInteraction` | Allows rows to communicate, often using a small set of learned `CLS` tokens to summarize row state [tabfm/src/jax/model.py:996-1025](). |
| **ICL Attention** | `ICLearning` | The main predictor stack where support rows and query rows interact to produce final predictions [tabfm/src/jax/model.py:1085-1105](). |

## Codebase Entities

### TabFMClassifier / TabFMRegressor
The primary high-level interfaces that follow the `scikit-learn` API (`fit`, `predict`, `predict_proba`). They wrap the underlying JAX or PyTorch neural networks and handle the complexities of batching, ensembling, and calibration.
*   **Definition**: [tabfm/src/classifier_and_regressor.py:843-850]() (Classifier) and [tabfm/src/classifier_and_regressor.py:1414-1420]() (Regressor).
*   **Ensemble Factory**: Both classes provide a `.ensemble()` class method to instantiate a pre-configured high-performance pipeline [tabfm/src/classifier_and_regressor.py:1020-1054]().

### EnsembleGenerator
A utility class that creates multiple "views" of the input data to improve model robustness. It generates diverse feature sets by applying different normalization methods, feature crosses, and SVD components.
*   **Key Function**: `transform()` produces a dictionary of tensors, one for each normalization method [tabfm/src/classifier_and_regressor.py:734-750]().
*   **Features**: Supports `permute_categorical` to shuffle ordinal encodings and `feat_shuffle_method` to vary column order [tabfm/src/classifier_and_regressor.py:532-555]().

### TransformToNumerical
The first stage of the preprocessing pipeline. It converts a raw `pandas.DataFrame` containing mixed types (numeric, categorical, datetime) into a clean numeric `numpy` array.
*   **Definition**: [tabfm/src/classifier_and_regressor.py:280-300]().
*   **Logic**: Detects datetimes via `_looks_like_datetime` [tabfm/src/classifier_and_regressor.py:230-245]() and uses `CategoricalOrdinalEncoder` for strings [tabfm/src/classifier_and_regressor.py:98-116]().

## Technical Terms

### Induced Self-Attention Block (ISAB)
A memory-efficient attention mechanism used in the column embedding stage. Instead of $O(H^2)$ attention between $H$ features, it uses a smaller set of $I$ "induced" tokens to mediate the interaction, reducing complexity to $O(H \cdot I)$.
*   **Implementation**: `InducedSelfAttentionBlock` [tabfm/src/jax/model.py:488-510]().
*   **PyTorch Port**: `InducedSelfAttentionBlock` [tabfm/src/pytorch/model.py:174-185]().

### PerDimScale
A specialized scaling layer that applies a learned, softplus-constrained weight to each dimension of the head in the attention mechanism. This is a critical component for maintaining numerical parity between backends.
*   **JAX Implementation**: [tabfm/src/jax/model.py:169-180]().
*   **PyTorch Implementation**: [tabfm/src/pytorch/model.py:102-103]() (within `MultiheadAttention`).

### Flash Attention
A memory-efficient attention kernel. TabFM uses it by default for ICL attention to handle long sequences of rows without exceeding GPU/TPU memory.
*   **JAX Dispatch**: Managed via `AttentionImplementation.FLASH` [tabfm/src/jax/model.py:61-66]().
*   **Wrapper**: [tabfm/src/jax/memory_efficient_attention.py:25-40]().

## System Architecture Diagrams

### From Data to Model: Space Mapping
This diagram shows how high-level Python objects are transformed into the specific tensor structures required by the neural network code.

```mermaid
graph TD
    subgraph "Natural Language / Data Space"
        df["pandas.DataFrame (Raw Data)"]
        target["y (Labels/Targets)"]
    end

    subgraph "Code Entity Space (Preprocessing)"
        TTN["TransformToNumerical"]
        EG["EnsembleGenerator"]
        PP["PreprocessingPipeline"]
    end

    subgraph "Code Entity Space (Tensors)"
        XT["X_tensor (B, T, H)"]
        YT["y_tensor (B, T, 1)"]
    end

    df --> TTN
    TTN --> EG
    EG --> PP
    PP --> XT
    target --> YT
    
    XT --> TabFM_Forward["tabfm.src.jax.model.TabFM.predict()"]
    YT --> TabFM_Forward
```
**Sources**: [tabfm/src/classifier_and_regressor.py:1118-1150](), [tabfm/src/jax/model.py:1145-1160]()

### Model Execution Hierarchy
This diagram maps the architectural concepts to the specific classes implementing them in the JAX backend.

```mermaid
graph TD
    subgraph "Input Processing"
        CE["CellEmbedder (tabfm.src.jax.model.CellEmbedder)"]
        FE["Fourier Expansion (tabfm.src.jax.model.FourierFeatures)"]
    end

    subgraph "Hierarchical Attention"
        COL["ColEmbedding (tabfm.src.jax.model.ColEmbedding)"]
        ISAB["InducedSelfAttentionBlock"]
        ROW["RowInteraction (tabfm.src.jax.model.RowInteraction)"]
        ICL["ICLearning (tabfm.src.jax.model.ICLearning)"]
    end

    CE --> FE
    FE --> COL
    COL --> ISAB
    ISAB --> ROW
    ROW --> ICL
    ICL --> Output["Final Logits / Predictions"]
```
**Sources**: [tabfm/src/jax/model.py:917-1105](), [tabfm/src/jax/tabfm_v1_0_0.py:38-64]()

## Abbreviations Table

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **OOF** | Out-of-Fold | Used during ensemble weight optimization (NNLS) to prevent overfitting [tabfm/src/classifier_and_regressor.py:1260-1280](). |
| **NNLS** | Non-Negative Least Squares | The algorithm used to find optimal blending weights for the ensemble [tabfm/src/classifier_and_regressor.py:1294-1305](). |
| **RoPE** | Rotary Positional Embedding | Used in `RowInteraction` to encode the relative order of rows [tabfm/src/jax/model.py:197-215](). |
| **SwiGLU** | Swish-Gated Linear Unit | The activation function used in the transformer Feed-Forward Networks (FFN) [tabfm/src/jax/model.py:418-435](). |
| **TPU** | Tensor Processing Unit | Primary hardware target for the JAX backend, though CUDA is also supported [pyproject.toml:79-82](). |

**Sources**: [tabfm/src/classifier_and_regressor.py:1260-1305](), [tabfm/src/jax/model.py:197-435](), [pyproject.toml:79-82]()