<!-- source: DeepWiki mcp.deepwiki.com · repo sktime/sktime · page 2 Base Estimator Framework · fetched 2026-11-19 -->

# Base Estimator Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [docs/source/api_reference/forecasting.rst](docs/source/api_reference/forecasting.rst)
- [docs/source/api_reference/tags.rst](docs/source/api_reference/tags.rst)
- [docs/source/api_reference/transformations.rst](docs/source/api_reference/transformations.rst)
- [sktime/base/_base.py](sktime/base/_base.py)
- [sktime/base/tests/test_base.py](sktime/base/tests/test_base.py)
- [sktime/base/tests/test_base_sktime.py](sktime/base/tests/test_base_sktime.py)
- [sktime/forecasting/base/_base.py](sktime/forecasting/base/_base.py)
- [sktime/forecasting/compose/__init__.py](sktime/forecasting/compose/__init__.py)
- [sktime/forecasting/compose/_multiplexer.py](sktime/forecasting/compose/_multiplexer.py)
- [sktime/forecasting/compose/_pipeline.py](sktime/forecasting/compose/_pipeline.py)
- [sktime/forecasting/compose/tests/test_multiplex.py](sktime/forecasting/compose/tests/test_multiplex.py)
- [sktime/forecasting/compose/tests/test_pipeline.py](sktime/forecasting/compose/tests/test_pipeline.py)
- [sktime/forecasting/tests/test_all_forecasters.py](sktime/forecasting/tests/test_all_forecasters.py)
- [sktime/libs/README.md](sktime/libs/README.md)
- [sktime/registry/_tags.py](sktime/registry/_tags.py)
- [sktime/tests/_config.py](sktime/tests/_config.py)
- [sktime/tests/test_all_estimators.py](sktime/tests/test_all_estimators.py)
- [sktime/utils/_testing/estimator_checks.py](sktime/utils/_testing/estimator_checks.py)
- [sktime/utils/_testing/forecasting.py](sktime/utils/_testing/forecasting.py)

</details>



The purpose of this page is to document the foundational architecture that all **sktime** estimators inherit from, including parameter management, state handling, and the tag system. As a parent page, it provides a high-level overview of these core subsystems and links to dedicated child pages for deep technical details.

---

## Framework Overview and Class Hierarchy

The sktime architecture builds upon `skbase` to establish a unified class hierarchy for all learning tasks. Every estimator inherits from `BaseObject` and `BaseEstimator`, ensuring consistent interfaces for hyper-parameter management, state tracking, and introspection.

### Class Hierarchy Architecture

```mermaid
classDiagram
    class _BaseObject["skbase.base.BaseObject"] {
        +get_params()
        +set_params()
    }
    class BaseObject["BaseObject (sktime.base._base)"] {
        +_tags: dict
        +_config: dict
        +get_tags()
        +set_tags()
    }
    class BaseEstimator["BaseEstimator (sktime.base._base)"] {
        +_is_fitted: bool
        +fit()
        +is_fitted: property
        +check_is_fitted()
    }

    _BaseObject <|-- BaseObject
    BaseObject <|-- BaseEstimator
```

Sources: [sktime/base/_base.py:77-102](), [sktime/base/_base.py:43-54]()

---

## 2.1. BaseObject and BaseEstimator

`BaseObject` [sktime/base/_base.py:77-77]() serves as the root class for all parametric objects in sktime, supplying robust parameter inspection (`get_params`, `set_params`) and metadata tag support. `BaseEstimator` [sktime/base/_base.py:43-43]() extends this by introducing the fitting paradigm and state validation (`check_is_fitted`, `is_fitted` property).

To bridge conceptual object management to code execution, estimators manage their lifecycle through explicit state transitions and method bindings.

### Conceptual to Code Mapping: Estimator Lifecycle

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Unfitted Estimator Initialization"]
        B["Model Training / Fitting"]
        C["Fitted State Validation"]
    end
    
    subgraph "Code Entity Space"
        A1["__init__()"]
        B1["BaseEstimator.fit()"]
        C1["BaseEstimator.check_is_fitted()"]
    end
    
    A --> A1
    B --> B1
    C --> C1
```

For details, see [BaseObject and BaseEstimator](#2.1).

Sources: [sktime/base/_base.py:77-102](), [sktime/base/_base.py:43-54]()

---

## 2.2. Data Types System

sktime uses a flexible data type abstraction layer to support diverse time series representations across different libraries (such as `pandas`, `numpy`, and `dask`). Estimators define inner machine types via tags like `X_inner_mtype` and `y_inner_mtype`, allowing the framework to automatically coerce user inputs into the required format.

Data objects are categorized into high-level scientific types (scitypes) such as `Series`, `Panel`, `Hierarchical`, and `Table`, with specific machine representations (mtypes) handled via internal conversion utilities.

### Conceptual to Code Mapping: Data Types

```mermaid
graph TD
    subgraph "Natural Language Space"
        D1["Scientific Data Category"]
        D2["Concrete Data Representation"]
    end
    
    subgraph "Code Entity Space"
        E1["scitype"]
        E2["mtype_to_scitype()"]
    end
    
    D1 --> E1
    D2 --> E2
```

For details, see [Data Types System](#2.2).

Sources: [sktime/datatypes/_dtypekind.DtypeKind](), [sktime/forecasting/base/_base.py:114-116]()

---

## 2.3. Tag System

The tag metadata system attaches key-value dictionaries (`_tags`) to classes and instances to declare capabilities, requirements, and behaviors (e.g., `capability:exogenous`, `python_dependencies`, `capability:missing_values`). These tags power automated discovery, input validation, and algorithm filtering throughout the library.

Tags can be inspected or modified at runtime via methods like `get_tags()`, `get_tag()`, and `set_tags()`, providing a dynamic configuration layer for meta-estimators and pipelines.

For details, see [Tag System](#2.3).

Sources: [sktime/registry/_tags.py:1-62](), [sktime/base/_base.py:86-102]()

---

## 2.4. Testing Framework

The sktime testing framework validates estimator contracts across the entire library using parameterized test suites. Built upon test classes like `TestAllForecasters` and `TestAllTransformers`, it utilizes `BaseFixtureGenerator` to automatically generate test instances and scenario combinations.

Change-detection test switches and exclusion configurations (`EXCLUDED_TESTS`) ensure efficient execution across continuous integration pipelines while verifying compliance with interface standards.

For details, see [Testing Framework](#2.4).

Sources: [sktime/tests/test_all_estimators.py:103-175](), [sktime/tests/_config.py:33-44]()

---

