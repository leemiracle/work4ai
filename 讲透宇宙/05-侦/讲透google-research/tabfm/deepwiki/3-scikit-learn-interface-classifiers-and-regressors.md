<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tabfm · page 3 Scikit-Learn Interface: Classifiers and Regressors · fetched 2026-11-24 -->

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

