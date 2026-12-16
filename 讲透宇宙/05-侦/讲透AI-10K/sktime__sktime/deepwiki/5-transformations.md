<!-- source: DeepWiki mcp.deepwiki.com · repo sktime/sktime · page 5 Transformations · fetched 2026-11-19 -->

# Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/dists_kernels/compose_from_align.py](sktime/dists_kernels/compose_from_align.py)
- [sktime/dists_kernels/lucky.py](sktime/dists_kernels/lucky.py)
- [sktime/dists_kernels/tests/test_all_dist_kernels.py](sktime/dists_kernels/tests/test_all_dist_kernels.py)
- [sktime/dists_kernels/tests/test_compose_from_align.py](sktime/dists_kernels/tests/test_compose_from_align.py)
- [sktime/param_est/tests/test_all_param_est.py](sktime/param_est/tests/test_all_param_est.py)
- [sktime/transformations/merger.py](sktime/transformations/merger.py)
- [sktime/transformations/tests/test_all_transformers.py](sktime/transformations/tests/test_all_transformers.py)
- [sktime/transformations/tests/test_base.py](sktime/transformations/tests/test_base.py)
- [sktime/utils/_testing/scenarios.py](sktime/utils/_testing/scenarios.py)
- [sktime/utils/_testing/scenarios_aligners.py](sktime/utils/_testing/scenarios_aligners.py)
- [sktime/utils/_testing/scenarios_classification.py](sktime/utils/_testing/scenarios_classification.py)
- [sktime/utils/_testing/scenarios_clustering.py](sktime/utils/_testing/scenarios_clustering.py)
- [sktime/utils/_testing/scenarios_forecasting.py](sktime/utils/_testing/scenarios_forecasting.py)
- [sktime/utils/_testing/scenarios_transformers.py](sktime/utils/_testing/scenarios_transformers.py)
- [sktime/utils/_testing/scenarios_transformers_pairwise.py](sktime/utils/_testing/scenarios_transformers_pairwise.py)
- [sktime/utils/_testing/tests/test_testscenarios.py](sktime/utils/_testing/tests/test_testscenarios.py)

</details>



## Purpose and Scope

Transformations in sktime are operations that convert time series data from one representation to another. They implement the `BaseTransformer` interface and provide core functionality for data preprocessing, feature engineering, and data augmentation in time series workflows.

**Related pages:**
- [BaseTransformer Interface](#5.1) — Detailed documentation of the base class and its lifecycle.
- [Transformation Composition](#5.2) — Building complex pipelines and feature unions.
- [Hierarchical and Panel Transformations](#5.3) — Operations specific to multi-instance and hierarchical data.
- [Feature Extraction and Bootstrap Transformers](#5.4) — Specific types of transformers for feature generation and data augmentation.

Transformations differ from other estimators in that they:
- Transform input data `X` (and optionally `y`) to output data of potentially different shape or scitype.
- May or may not require fitting to training data (controlled by the `fit_is_empty` tag [sktime/transformations/tests/test_all_transformers.py:48-55]()).
- Can be composed via pipelines (`*`) and feature unions (`+`) [sktime/transformations/tests/test_compose.py:38-102]().
- Support inverse transformation for certain transformer types [sktime/transformations/tests/test_all_transformers.py:39-45]().

---

## BaseTransformer Interface

The `BaseTransformer` class [sktime/transformations/base.py:45]() defines the core interface for all transformers in sktime.

### Core Methods

```mermaid
graph TB
    subgraph "BaseTransformer Lifecycle"
        FIT["_fit(X, y=None)"]
        TRANSFORM["_transform(X, y=None)"]
        INVERSE["_inverse_transform(X, y=None)"]
        UPDATE["_update(X, y=None)"]
    end
    
    subgraph "State Management"
        IS_FITTED["is_fitted"]
        CHECK_FITTED["check_is_fitted()"]
    end
    
    subgraph "Parameter Management"
        GET_PARAMS["get_params()"]
        SET_PARAMS["set_params()"]
        GET_FITTED["_get_fitted_params()"]
    end
    
    FIT --> IS_FITTED
    FIT --> TRANSFORM
    FIT --> INVERSE
    TRANSFORM --> IS_FITTED
    UPDATE --> IS_FITTED
    IS_FITTED --> CHECK_FITTED
```

**Key Methods to Implement:**

| Method | Purpose | Implementation Template |
|--------|---------|-------------------------|
| `_fit(X, y=None)` | Learn transformation parameters from data | [extension_templates/transformer.py:24]() |
| `_transform(X, y=None)` | Apply transformation to data | [extension_templates/transformer.py:25]() |
| `_inverse_transform(X, y=None)` | Reverse transformation (if invertible) | [extension_templates/transformer.py:28]() |
| `_update(X, y=None)` | Update fitted parameters with new data | [extension_templates/transformer.py:29]() |

For details, see [BaseTransformer Interface](#5.1).

**Sources:** [extension_templates/transformer.py:23-31](), [sktime/transformations/base.py:45]()

---

## Transformation Types by Scitype

Transformers in sktime are categorized by their input and output scitypes, controlled by the tags `scitype:transform-input` and `scitype:transform-output` [extension_templates/transformer.py:103-116](). The `_expected_trafo_output_scitype` method in `TestAllTransformers` [sktime/transformations/tests/test_all_transformers.py:59-88]() defines the expected output scitype based on these tags and the input `X_scitype`.

```mermaid
graph LR
    subgraph "Input Scitypes"
        SERIES_IN["Series"]
        PANEL_IN["Panel"]
        HIERARCHICAL_IN["Hierarchical"]
    end
    
    subgraph "Output Scitypes"
        SERIES_OUT["Series"]
        PRIMITIVES_OUT["Table (Primitives)"]
        PANEL_OUT["Panel"]
        HIERARCHICAL_OUT["Hierarchical"]
    end
    
    SERIES_IN -->|"Series-to-Series"| SERIES_OUT
    SERIES_IN -->|"Series-to-Primitives"| PRIMITIVES_OUT
    SERIES_IN -->|"Series-to-Panel"| PANEL_OUT
    PANEL_IN -->|"Panel-to-Panel"| PANEL_OUT
    HIERARCHICAL_IN -->|"Hierarchical-to-Hierarchical"| HIERARCHICAL_OUT
    PANEL_IN -->|"Panel-to-Series"| SERIES_OUT
    HIERARCHICAL_IN -->|"Hierarchical-to-Panel/Series"| PANEL_OUT
    HIERARCHICAL_IN -->|"Hierarchical-to-Panel/Series"| SERIES_OUT
```
**Title: Transformer Input and Output Scitypes**

### Common Patterns:
- **Series-to-Series:** Input and output are both Series (e.g., `LogTransformer` [sktime/transformations/compose/tests/test_compose.py:16]()).
- **Series-to-Primitives:** Extracts features from a series to produce a tabular "Table" (e.g., `SummaryTransformer` [sktime/transformations/tests/test_base.py:27]()).
- **Panel-to-Panel:** Operations on collections of series (e.g., `PaddingTransformer` [sktime/transformations/tests/test_base.py:26]()).
- **Panel-to-Series:** Reduces a panel of series to a single series.
- **Hierarchical-to-Hierarchical:** Operations on hierarchical data.
- **Hierarchical-to-Panel/Series:** Reduces hierarchical data to panel or series data.

**Sources:** [extension_templates/transformer.py:103-116](), [sktime/transformations/tests/test_all_transformers.py:59-88]()

---

## Transformation Composition

sktime provides a powerful dunder-method syntax for building complex transformation workflows.

### Sequential and Parallel Composition

- **Pipeline (`*`):** Chains transformers sequentially. `T1 * T2` applies `T1` then `T2` [sktime/transformations/tests/test_compose.py:38-70]().
- **Feature Union (`+`):** Applies transformers in parallel and concatenates the results column-wise. `T1 + T2` creates a `FeatureUnion` [sktime/transformations/tests/test_compose.py:76-97]().

```mermaid
graph TD
    subgraph "Pipeline (T1 * T2)"
        X1["Input X"] --> T1["T1: ExponentTransformer"]
        T1 --> T2["T2: StandardScaler"]
        T2 --> X2["Output Xt"]
    end

    subgraph "Feature Union (T1 + T2)"
        X_IN["Input X"] --> T1_P["T1: Exponent(power=2)"]
        X_IN --> T2_P["T2: Exponent(power=5)"]
        T1_P --> C1["Col 1"]
        T2_P --> C2["Col 2"]
        C1 & C2 --> CONCAT["Concatenate"]
        CONCAT --> X_OUT["Output Xt"]
    end
```
**Title: Transformer Composition Patterns**

For details, see [Transformation Composition](#5.2).

**Sources:** [sktime/transformations/tests/test_compose.py:38-121](), [sktime/transformations/compose/_pipeline.py](), [sktime/transformations/compose/_featureunion.py]()

---

## Hierarchical and Panel Transformations

Transformers in sktime are designed to handle multi-level data structures. If a transformer is defined for `Series` but receives `Panel` or `Hierarchical` data, it automatically applies **vectorization** [sktime/transformations/tests/test_base.py:139-166]().

### Key Capabilities:
- **Vectorization:** Applying a univariate transformer across all instances in a collection.
- **Aggregation:** Reducing hierarchical levels (e.g., `Aggregator` [sktime/transformations/tests/test_all_transformers.py:130]()).
- **Reconciliation:** Ensuring consistency across hierarchy levels (e.g., `Reconciler` [sktime/transformations/tests/test_all_transformers.py:130]()).

For details, see [Hierarchical and Panel Transformations](#5.3).

**Sources:** [sktime/transformations/tests/test_base.py:2-9](), [sktime/transformations/tests/test_all_transformers.py:127-132]()

---

## Feature Extraction and Bootstrap Transformers

sktime offers a variety of transformers for specialized tasks such as feature extraction and data augmentation through bootstrapping.

### Feature Extraction
These transformers convert time series data into a tabular format (scitype "Table" or "Primitives") suitable for traditional machine learning algorithms. Examples include:
- **ROCKET:** A fast and effective feature extractor for time series classification.
- **Shapelet Transform:** Extracts shapelets (short, characteristic subsequences) from time series.
- **Signature-based Transformers:** Generate features based on the mathematical concept of rough path signatures.
- **Summarize/TSFresh:** Extracts a large number of statistical and domain-specific features from time series (e.g., `SummaryTransformer` [sktime/transformations/tests/test_base.py:27](), `TSFreshFeatureExtractor` [sktime/transformations/tests/test_base.py:28]()).
- **Dictionary-based Transformers (SFA):** Transforms time series into a sequence of discrete words.

### Bootstrap Transformers
These transformers generate new time series data by resampling existing data, often used for data augmentation or uncertainty quantification. Examples include:
- **Moving Block Bootstrap (MBB):** Resamples blocks of observations to preserve temporal dependencies.
- **Seasonal-Trend decomposition using Loess (STL):** Decomposes a time series into seasonal, trend, and residual components, which can then be bootstrapped.
- **`tsbootstrap`:** A general framework for time series bootstrapping.

For details, see [Feature Extraction and Bootstrap Transformers](#5.4).

**Sources:** [sktime/transformations/tests/test_base.py:27-31]()

---

## Tag System for Transformers

Transformers use the sktime tag system to declare their behavior to the framework.

```mermaid
graph TD
    A[BaseTransformer] --> B{Tags}
    B --> C1["scitype:transform-input"]
    B --> C2["scitype:transform-output"]
    B --> C3["scitype:instancewise"]
    B --> C4["capability:inverse_transform"]
    B --> C5["X_inner_mtype"]
    B --> C6["fit_is_empty"]
    B --> C7["remember_data"]
    B --> C8["capability:missing_values"]
    B --> C9["capability:multivariate"]
    B --> C10["capability:unequal_length"]
    B --> C11["symmetric"]
```
**Title: Key Transformer Tags**

| Tag | Meaning |
|-----|---------|
| `scitype:transform-input` | The scitype of the input `X` that the transformer expects (e.g., "Series", "Panel") [extension_templates/transformer.py:103](). |
| `scitype:transform-output` | The scitype of the output `Xt` produced by `transform` (e.g., "Series", "Primitives") [extension_templates/transformer.py:109](). |
| `scitype:instancewise` | If `True`, the transformation acts on each series instance independently [extension_templates/transformer.py:121](). |
| `capability:inverse_transform` | If `True`, the estimator implements `_inverse_transform` [sktime/transformations/tests/test_all_transformers.py:41](). |
| `X_inner_mtype` | The internal format (e.g., `pd.DataFrame`, `numpy3D`) used in `_fit`/`_transform` [extension_templates/transformer.py:134](). |
| `fit_is_empty` | If `True`, `fit` does nothing and doesn't need to be called before `transform` [sktime/transformations/tests/test_all_transformers.py:48](). |
| `remember_data` | If `True`, the transformer stores the input data `X` during `fit` [sktime/transformations/tests/test_all_transformers.py:49](). |
| `capability:missing_values` | If `True`, the transformer can handle missing values in the input data [sktime/dists_kernels/lucky.py:44](). |
| `capability:multivariate` | If `True`, the transformer can handle multivariate time series data [sktime/dists_kernels/lucky.py:45](). |
| `capability:unequal_length` | If `True`, the transformer can handle time series of unequal lengths [sktime/dists_kernels/lucky.py:46](). |
| `symmetric` | For pairwise transformers, indicates if the transformation is symmetric (e.g., `t(x,y) = t(y,x)`) [sktime/dists_kernels/lucky.py:43](). |

**Sources:** [extension_templates/transformer.py:73-146](), [sktime/transformations/tests/test_all_transformers.py:39-58](), [sktime/dists_kernels/lucky.py:43-46]()

---

