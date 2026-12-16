<!-- source: DeepWiki mcp.deepwiki.com · repo sktime/sktime · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [docs/source/about/artwork.rst](docs/source/about/artwork.rst)
- [docs/source/api_reference.rst](docs/source/api_reference.rst)
- [docs/source/api_reference/data_format.rst](docs/source/api_reference/data_format.rst)
- [docs/source/api_reference/estimator_types.rst](docs/source/api_reference/estimator_types.rst)
- [docs/source/api_reference/file_specifications/model_serialization.rst](docs/source/api_reference/file_specifications/model_serialization.rst)
- [docs/source/api_reference/forecasting.rst](docs/source/api_reference/forecasting.rst)
- [docs/source/api_reference/tags.rst](docs/source/api_reference/tags.rst)
- [docs/source/api_reference/transformations.rst](docs/source/api_reference/transformations.rst)
- [docs/source/glossary.rst](docs/source/glossary.rst)
- [docs/source/images/sktime-favicon.ico](docs/source/images/sktime-favicon.ico)
- [docs/source/images/sktime-logo-no-text.jpg](docs/source/images/sktime-logo-no-text.jpg)
- [docs/source/images/sktime-logo-text-horizontal.png](docs/source/images/sktime-logo-text-horizontal.png)
- [docs/source/images/sktime-logo.jpg](docs/source/images/sktime-logo.jpg)
- [docs/source/images/sktime-logo.png](docs/source/images/sktime-logo.png)
- [docs/source/images/sktime-logo.svg](docs/source/images/sktime-logo.svg)
- [sktime/datatypes/__init__.py](sktime/datatypes/__init__.py)
- [sktime/datatypes/_check.py](sktime/datatypes/_check.py)
- [sktime/datatypes/_convert.py](sktime/datatypes/_convert.py)
- [sktime/datatypes/_examples.py](sktime/datatypes/_examples.py)
- [sktime/datatypes/_registry.py](sktime/datatypes/_registry.py)
- [sktime/datatypes/tests/test_check.py](sktime/datatypes/tests/test_check.py)
- [sktime/datatypes/tests/test_convert.py](sktime/datatypes/tests/test_convert.py)
- [sktime/datatypes/tests/test_lookup.py](sktime/datatypes/tests/test_lookup.py)
- [sktime/datatypes/tests/test_vectorize.py](sktime/datatypes/tests/test_vectorize.py)
- [sktime/forecasting/compose/__init__.py](sktime/forecasting/compose/__init__.py)
- [sktime/libs/README.md](sktime/libs/README.md)
- [sktime/registry/_tags.py](sktime/registry/_tags.py)
- [sktime/tests/_config.py](sktime/tests/_config.py)
- [sktime/tests/test_all_estimators.py](sktime/tests/test_all_estimators.py)
- [sktime/utils/_testing/estimator_checks.py](sktime/utils/_testing/estimator_checks.py)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the `sktime` library. It serves as a technical reference for onboarding engineers to understand the internal nomenclature and implementation patterns.

## Core Framework Concepts

### Scitype (Scientific Type)
A high-level abstract type that defines the learning task or the nature of a data object. For estimators, this refers to the interface they implement (e.g., `forecaster`, `classifier`). For data, it refers to the structure (e.g., `Series`, `Panel`, `Hierarchical`).
*   **Code Entity**: Defined via the `object_type` tag in `BaseObject` [sktime/registry/_tags.py:67-102]().
*   **Registry**: Scitypes are listed in `BASE_CLASS_SCITYPE_LIST` [sktime/registry/_tags.py:106-107]().

### Mtype (Machine Type)
The concrete in-memory Python representation of a data object. Multiple mtypes can represent the same scitype. For example, the `Series` scitype can be represented by mtypes like `pd.Series`, `pd.DataFrame`, or `np.ndarray`.
*   **Code Entity**: Handled by the `datatypes` module [sktime/datatypes/_registry.py:1-20]().
*   **Conversion**: Managed by `convert_to` and `check_is_mtype` [sktime/datatypes/_convert.py:1-50]().

### Tag System
A metadata system used to describe the capabilities, requirements, and properties of an object without instantiating it. Tags control behavior like parallelization, dependency management, and validity checks in the registry.
*   **Base Implementation**: `BaseObject` provides `get_tags`, `get_tag`, and `set_tags` [sktime/base/_base.py:1-50]().
*   **Registration**: All valid tags are defined in the `ESTIMATOR_TAG_REGISTER` [sktime/registry/_tags.py:1-35]().

### BaseObject & BaseEstimator
The root classes of the `sktime` hierarchy. `BaseObject` handles parameters and tags, while `BaseEstimator` introduces the `fit` and `is_fitted` logic.
*   **Files**: [sktime/base/_base.py:1-100]().

### Estimator Lifecycle and Data Flow

The following diagram illustrates how a user-facing call to `fit` or `predict` traverses the framework layer into the specific implementation.

**Data Flow: Interface to Implementation**
```mermaid
graph TD
    User["User Code"] -- "fit(y, X)" --> BaseForecaster["BaseForecaster.fit"]
    BaseForecaster -- "1. _check_y_X()" --> Validation["sktime.datatypes._check"]
    BaseForecaster -- "2. convert_to(inner_mtype)" --> Conversion["sktime.datatypes._convert"]
    BaseForecaster -- "3. _fit(y_inner, X_inner)" --> Concrete["ConcreteForecaster._fit"]
    Concrete -- "Returns self" --> BaseForecaster
    BaseForecaster -- "4. set state='fitted'" --> User
    
    User -- "predict(fh)" --> BaseForecasterP["BaseForecaster.predict"]
    BaseForecasterP -- "5. check_is_fitted()" --> BaseForecasterP
    BaseForecasterP -- "6. _predict(fh_inner)" --> ConcreteP["ConcreteForecaster._predict"]
    ConcreteP -- "y_pred (inner_mtype)" --> BaseForecasterP
    BaseForecasterP -- "7. convert_to(original_mtype)" --> User
```
Sources: [sktime/forecasting/base/_base.py:86-180](), [sktime/base/_base.py:150-250](), [sktime/datatypes/_convert.py:1-30]()

## Forecasting Terminology

### Forecasting Horizon (fh)
The time points in the future for which forecasts are requested. Can be relative (e.g., "1 step ahead") or absolute (e.g., "2025-01-01").
*   **Code Entity**: `ForecastingHorizon` class [docs/source/api_reference/forecasting.rst:30-31]().
*   **Note**: Passing an integer `fh` is interpreted as `range(1, fh+1)` [sktime/changelog.rst:99-101]().

### Cutoff
The point in time that separates the training data (past) from the forecasting horizon (future). It is the "present" from the perspective of the estimator.
*   **Implementation**: Stored in `self._cutoff` after `fit` or `update` [sktime/forecasting/base/_base.py:157-158]().

### Exogenous Variables (X)
Features that are known for both the past and the future, used to improve the forecast of the target variable `y`.
*   **Tag**: `capability:exogenous` [docs/source/api_reference/tags.rst:97-97]().

### Reduction
The strategy of converting a time series forecasting problem into a standard supervised learning problem (e.g., regression).
*   **Code Entities**: `make_reduction`, `RecursiveReductionForecaster`, `DirectReductionForecaster` [docs/source/api_reference/forecasting.rst:100-128]().

## Technical Abbreviations & Jargon

| Term | Full Name | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **CV** | Cross-Validation | Temporal splitting strategies for evaluation. | `sktime.forecasting.model_selection` |
| **Dunder** | Double Underscore | Refers to magic methods like `__init__` or composition operators `*`, `|`. | [docs/source/api_reference/forecasting.rst:36-37]() |
| **Soft Dep** | Soft Dependency | An optional external package not required for core `sktime` but needed for specific estimators. | [sktime/registry/_tags.py:202-210]() |
| **Vectorization** | Vectorization | The process of applying a univariate estimator to each series in a Panel or Hierarchical collection. | `sktime.datatypes.VectorizedDF` |
| **In-sample** | In-sample | Predictions for time points that were part of the training data. | `capability:insample` tag [docs/source/api_reference/tags.rst:98-98]() |

## Registry and Metadata System

The registry is the central hub for discovering estimators based on their scitypes and tags.

**Registry Architecture**
```mermaid
graph LR
    subgraph "Registry Module"
        AE["all_estimators()"]
        AT["all_tags()"]
        ETR["ESTIMATOR_TAG_REGISTER"]
    end

    subgraph "Base Class Layer"
        BC["BaseObject"]
        BF["BaseForecaster"]
        BCL["BaseClassifier"]
    end

    AE -- "filters by" --> ETR
    AE -- "returns" --> BF
    AE -- "returns" --> BCL
    BF -- "inherits" --> BC
    BCL -- "inherits" --> BC
    BC -- "provides" --> Tags["_tags dict"]
```
Sources: [sktime/registry/_tags.py:1-40](), [sktime/registry/__init__.py:1-20](), [sktime/tests/test_all_estimators.py:1-50]()

## Implementation Detail Terms

### `_inner_mtype`
A tag (e.g., `y_inner_mtype`) that specifies the data format a concrete estimator prefers to receive in its `_fit` and `_predict` methods. The framework handles the conversion from the user's format to this inner format.
*   **Source**: [sktime/forecasting/base/_base.py:114-115]().

### `__post_init__`
A method used for light initialization logic and parameter validation, called at the end of the constructor. This is preferred over putting logic in `__init__` to maintain compatibility with `scikit-learn`'s parameter handling.
*   **Source**: [sktime/forecasting/base/_base.py:171-179](), [sktime/changelog.rst:83-88]().

### `_HeterogenousMetaEstimator`
A base class for estimators that wrap other estimators (like pipelines or ensembles), providing standard `get_params` and `set_params` for nested objects.
*   **Source**: [sktime/forecasting/compose/_pipeline.py:19-31]().

### `VectorizedDF`
A utility used by the framework to iterate over instances in a `Panel` or `Hierarchical` dataset, applying a `Series` level estimator to each instance and then recombining the results.
*   **Source**: [sktime/datatypes/tests/test_vectorize.py:1-10]().

Sources:
- [sktime/forecasting/base/_base.py:1-180]()
- [sktime/registry/_tags.py:1-210]()
- [sktime/base/_base.py:1-100]()
- [sktime/changelog.rst:1-170]()
- [sktime/forecasting/compose/_pipeline.py:1-140]()
- [docs/source/api_reference/forecasting.rst:1-130]()
- [sktime/datatypes/tests/test_vectorize.py:1-10]()
- [docs/source/api_reference/tags.rst:1-100]()