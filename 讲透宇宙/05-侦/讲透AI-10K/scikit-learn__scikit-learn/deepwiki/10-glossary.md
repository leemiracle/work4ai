<!-- source: DeepWiki mcp.deepwiki.com · repo scikit-learn/scikit-learn · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.rst](README.rst)
- [build_tools/circle/build_doc.sh](build_tools/circle/build_doc.sh)
- [build_tools/circle/doc_environment.yml](build_tools/circle/doc_environment.yml)
- [build_tools/circle/doc_min_dependencies_environment.yml](build_tools/circle/doc_min_dependencies_environment.yml)
- [build_tools/update_environments_and_lock_files.py](build_tools/update_environments_and_lock_files.py)
- [doc/Makefile](doc/Makefile)
- [doc/conf.py](doc/conf.py)
- [doc/data_interoperability.rst](doc/data_interoperability.rst)
- [doc/developers/contributing.rst](doc/developers/contributing.rst)
- [doc/developers/develop.rst](doc/developers/develop.rst)
- [doc/developers/maintainer.rst.template](doc/developers/maintainer.rst.template)
- [doc/developers/tips.rst](doc/developers/tips.rst)
- [doc/faq.rst](doc/faq.rst)
- [doc/glossary.rst](doc/glossary.rst)
- [doc/install.rst](doc/install.rst)
- [doc/metadata_routing.rst](doc/metadata_routing.rst)
- [doc/modules/df_output_transform.rst](doc/modules/df_output_transform.rst)
- [doc/sphinxext/allow_nan_estimators.py](doc/sphinxext/allow_nan_estimators.py)
- [doc/whats_new/_contributors.rst](doc/whats_new/_contributors.rst)
- [doc/whats_new/v1.3.rst](doc/whats_new/v1.3.rst)
- [doc/whats_new/v1.4.rst](doc/whats_new/v1.4.rst)
- [examples/miscellaneous/plot_metadata_routing.py](examples/miscellaneous/plot_metadata_routing.py)
- [examples/release_highlights/plot_release_highlights_1_0_0.py](examples/release_highlights/plot_release_highlights_1_0_0.py)
- [examples/release_highlights/plot_release_highlights_1_1_0.py](examples/release_highlights/plot_release_highlights_1_1_0.py)
- [maint_tools/bump-dependencies-versions.py](maint_tools/bump-dependencies-versions.py)
- [pyproject.toml](pyproject.toml)
- [sklearn/_min_dependencies.py](sklearn/_min_dependencies.py)
- [sklearn/base.py](sklearn/base.py)
- [sklearn/tests/metadata_routing_common.py](sklearn/tests/metadata_routing_common.py)
- [sklearn/tests/test_base.py](sklearn/tests/test_base.py)
- [sklearn/tests/test_common.py](sklearn/tests/test_common.py)
- [sklearn/tests/test_docstring_parameters.py](sklearn/tests/test_docstring_parameters.py)
- [sklearn/tests/test_metadata_routing.py](sklearn/tests/test_metadata_routing.py)
- [sklearn/tests/test_metaestimators_metadata_routing.py](sklearn/tests/test_metaestimators_metadata_routing.py)
- [sklearn/utils/_metadata_requests.py](sklearn/utils/_metadata_requests.py)
- [sklearn/utils/_tags.py](sklearn/utils/_tags.py)
- [sklearn/utils/_test_common/instance_generator.py](sklearn/utils/_test_common/instance_generator.py)
- [sklearn/utils/_testing.py](sklearn/utils/_testing.py)
- [sklearn/utils/estimator_checks.py](sklearn/utils/estimator_checks.py)
- [sklearn/utils/tests/test_estimator_checks.py](sklearn/utils/tests/test_estimator_checks.py)
- [sklearn/utils/tests/test_tags.py](sklearn/utils/tests/test_tags.py)
- [sklearn/utils/tests/test_testing.py](sklearn/utils/tests/test_testing.py)

</details>



This page defines codebase-specific terms, jargon, and domain concepts essential for engineers onboarding to the scikit-learn repository. It maps high-level machine learning concepts to their specific implementations and architectural patterns within the code.

## Core API Concepts

### Estimator
The fundamental object in scikit-learn. Any object that can learn from data is an estimator. It must implement a `fit` method and inherit from `sklearn.base.BaseEstimator` [sklearn/base.py:165-185]().
*   **Implementation Requirements**: All parameters must be provided as keyword arguments in `__init__` and assigned to attributes of the same name [sklearn/base.py:182-184](). No data validation should happen in `__init__` [sklearn/utils/estimator_checks.py:144-144]().
*   **Key Methods**: `get_params` and `set_params` are provided by `BaseEstimator` for hyperparameter introspection and modification [sklearn/base.py:170-171]().

### Transformer
An estimator that implements a `transform` method to modify data (e.g., scaling, encoding).
*   **Mixin**: `sklearn.base.TransformerMixin` provides a default `fit_transform` implementation [sklearn/base.py:848-874]().
*   **State**: Usually stores learned statistics (like mean/std) as "fitted attributes" ending in an underscore (e.g., `mean_`).

### Predictor
An estimator that implements a `predict` method (and optionally `predict_proba` or `decision_function`).
*   **Classifier**: Inherits from `sklearn.base.ClassifierMixin` [sklearn/base.py:657-674]().
*   **Regressor**: Inherits from `sklearn.base.RegressorMixin` [sklearn/base.py:793-810]().

### Fitted Attribute
Attributes estimated during the `fit` process. By convention, these always end with a single trailing underscore (e.g., `coef_`, `classes_`) [sklearn/base.py:88-91](). The presence of these attributes is used by `check_is_fitted` to verify the model state [sklearn/utils/validation.py:109-109]().

## Architectural Patterns

### Metadata Routing
A system introduced to pass non-X/y data (like `sample_weight` or `groups`) through composite estimators (Pipelines, Meta-estimators) [doc/whats_new/v1.4.rst:41-45]().
*   **Core Entities**: `MetadataRouter` and `_MetadataRequester` [sklearn/utils/_metadata_requests.py:20-20]().
*   **Configuration**: Enabled via `sklearn.set_config(enable_metadata_routing=True)`.

### Parameter Validation
A decorator-based system using `_parameter_constraints` to validate input types and values at the start of `fit` [sklearn/base.py:22-22]().
*   **Constraints**: Uses classes like `Interval`, `StrOptions`, and `HasMethods` [sklearn/utils/_param_validation.py:74-81]().

### Tag System
A mechanism for estimators to describe their capabilities (e.g., handling missing values, sparse data support) without executing code.
*   **Storage**: Defined in `__sklearn_tags__` method [sklearn/utils/_tags.py:82-89]().
*   **Usage**: Used by `check_estimator` to determine which tests are applicable to a specific class [sklearn/utils/estimator_checks.py:135-155]().

## Natural Language to Code Entity Mapping

### Estimator Lifecycle
The following diagram bridges the conceptual "training and deployment" phases to the specific code entities and method calls involved.

**Title: Estimator Lifecycle and Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Initialization"]
        B["Training / Fitting"]
        C["Inference / Transformation"]
    end

    subgraph "Code Entity Space"
        A --> INIT["BaseEstimator.__init__"]
        B --> VAL["utils.validation.validate_data"]
        B --> FIT["Estimator.fit(X, y)"]
        C --> PRED["Predictor.predict(X)"]
        C --> TRANS["Transformer.transform(X)"]
    end

    INIT -->|"Set Params"| FIT
    FIT -->|"Learns"| ATTR["Fitted Attributes (self.attr_)"]
    ATTR -->|"Used by"| PRED
    ATTR -->|"Used by"| TRANS

    style ATTR stroke-dasharray: 5 5
```
Sources: [sklearn/base.py:165-195](), [sklearn/utils/validation.py:104-105](), [sklearn/utils/estimator_checks.py:143-155]()

### Validation and Testing Infrastructure
The relationship between high-level quality assurance and the internal testing suite.

**Title: Testing and API Compliance Architecture**
```mermaid
graph LR
    subgraph "User / Developer Goal"
        QA["Ensure API Compatibility"]
        DOC["Validate Docstrings"]
    end

    subgraph "Test Suite Entities"
        QA --> CE["check_estimator()"]
        QA --> PWC["parametrize_with_checks"]
        DOC --> TDP["test_docstring_parameters"]
    end

    subgraph "Internal Utilities"
        CE --> YC["_yield_checks()"]
        PWC --> TE["_tested_estimators()"]
        YC --> ST["get_tags()"]
    end

    subgraph "Source Files"
        CE --- SEC["sklearn/utils/estimator_checks.py"]
        TDP --- STD["sklearn/tests/test_docstring_parameters.py"]
        TE --- STC["sklearn/tests/test_common.py"]
    end
```
Sources: [sklearn/utils/estimator_checks.py:158-210](), [sklearn/tests/test_common.py:112-116](), [sklearn/tests/test_docstring_parameters.py:76-88]()

## Domain-Specific Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Clone** | Creating a new estimator with the same hyperparameters but without the fitted state. | `sklearn.base.clone` [sklearn/base.py:46-97]() |
| **Sample Weight** | An array of weights assigned to individual samples in the training set. | `has_fit_parameter(est, "sample_weight")` [sklearn/utils/validation.py:60-60]() |
| **Sparse Support** | Ability of an estimator to accept `scipy.sparse` matrices without converting to dense. | `InputTags.sparse` [sklearn/utils/_tags.py:84-84]() |
| **Array API** | Support for non-NumPy backends (CuPy, PyTorch) via the Array API standard. | `sklearn.utils._array_api` [sklearn/utils/estimator_checks.py:63-72]() |
| **Memmap** | Memory-mapped files used for large datasets to avoid loading everything into RAM. | `check_readonly_memmap_input` [sklearn/utils/estimator_checks.py:149-149]() |

## Infrastructure Terms

*   **Conda-Lock**: Tool used to generate platform-specific lock files for CI environments [build_tools/update_environments_and_lock_files.py:21-22]().
*   **Meson**: The build backend used for compiling C/Cython extensions [pyproject.toml:101-104]().
*   **ASV**: Airspeed Velocity, the benchmarking suite used to track performance regressions [README.rst:30-31]().
*   **Numpydoc**: The Sphinx extension used to parse and validate scikit-learn's docstring format [doc/conf.py:59-59]().

Sources: [sklearn/base.py:1-165](), [sklearn/utils/estimator_checks.py:1-210](), [sklearn/tests/test_common.py:1-120](), [pyproject.toml:1-110](), [build_tools/update_environments_and_lock_files.py:1-100]()