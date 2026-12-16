<!-- source: DeepWiki mcp.deepwiki.com · repo sktime/sktime · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/about/artwork.rst](docs/source/about/artwork.rst)
- [docs/source/about/team.rst](docs/source/about/team.rst)
- [docs/source/api_reference.rst](docs/source/api_reference.rst)
- [docs/source/api_reference/data_format.rst](docs/source/api_reference/data_format.rst)
- [docs/source/api_reference/estimator_types.rst](docs/source/api_reference/estimator_types.rst)
- [docs/source/api_reference/file_specifications/model_serialization.rst](docs/source/api_reference/file_specifications/model_serialization.rst)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/changelog_header_template.rst](docs/source/changelog_header_template.rst)
- [docs/source/glossary.rst](docs/source/glossary.rst)
- [docs/source/images/sktime-favicon.ico](docs/source/images/sktime-favicon.ico)
- [docs/source/images/sktime-logo-no-text.jpg](docs/source/images/sktime-logo-no-text.jpg)
- [docs/source/images/sktime-logo-text-horizontal.png](docs/source/images/sktime-logo-text-horizontal.png)
- [docs/source/images/sktime-logo.jpg](docs/source/images/sktime-logo.jpg)
- [docs/source/images/sktime-logo.png](docs/source/images/sktime-logo.png)
- [docs/source/images/sktime-logo.svg](docs/source/images/sktime-logo.svg)
- [pyproject.toml](pyproject.toml)
- [sktime/__init__.py](sktime/__init__.py)

</details>



sktime is a unified framework for machine learning with time series, providing consistent interfaces across multiple time series learning tasks including forecasting, classification, regression, clustering, transformation, and anomaly detection. The library integrates algorithmic implementations from the time series ecosystem while providing a scikit-learn compatible API and advanced composition tools for building complex pipelines.

For details on core concepts and terminology, see [Core Concepts](#1.1). For setup and installation instructions, see [Installation](#1.2). For guides on running notebooks, see [Tutorials and Examples](#1.3).

Sources: [pyproject.toml:1-4](), [README.md:6-10]()

## Library Identification

**Version:** 1.1.0  
**Repository:** https://github.com/sktime/sktime  
**Python Support:** `>=3.10,<3.15` (64-bit only)  
**License:** BSD 3-Clause

**Core Dependencies:**
- `numpy>=1.21,<2.6` [pyproject.toml:57-57]()
- `pandas<3.1.0,>=1.1` [pyproject.toml:59-59]()
- `scikit-learn>=0.24,<1.10.0` [pyproject.toml:61-61]()
- `scipy<2.0.0,>=1.2` [pyproject.toml:62-62]()
- `joblib>=1.2.0,<1.7` [pyproject.toml:56-56]()
- `scikit-base>=1.0.0,<1.2.0` [pyproject.toml:60-60]()

Sources: [pyproject.toml:1-63](), [sktime/__init__.py:1-6]()

## High-Level Architecture

The following diagram illustrates sktime's layered architecture, showing how core infrastructure supports base classes, which in turn enable domain-specific estimators and code entities.

```mermaid
graph TB
    subgraph "Core Infrastructure Layer"
        PYPROJECT["pyproject.toml<br/>Dependencies & Metadata"]
        REGISTRY["sktime.registry<br/>all_estimators()<br/>all_tags()"]
        TESTING["sktime.tests.test_all_estimators<br/>BaseFixtureGenerator"]
    end
    
    subgraph "Base Class Layer"
        BASEOBJECT["sktime.base.BaseObject<br/>get_params()<br/>set_params()<br/>clone()"]
        BASEESTIMATOR["sktime.base.BaseEstimator<br/>fit()<br/>is_fitted<br/>check_is_fitted()"]
    end
    
    subgraph "Domain Base Classes"
        BASEFORECASTER["sktime.forecasting.base.BaseForecaster<br/>predict()<br/>update()<br/>predict_interval()"]
        BASETRANSFORMER["sktime.transformations.base.BaseTransformer<br/>transform()<br/>inverse_transform()"]
        BASECLASSIFIER["sktime.classification.base.BaseClassifier<br/>predict()<br/>predict_proba()"]
        BASEREGRESSOR["sktime.regression.base.BaseRegressor"]
        BASECLUSTERER["sktime.clustering.base.BaseClusterer"]
    end
    
    subgraph "Implementation Layer"
        FORECASTERS["Forecasting Algorithms<br/>sktime/forecasting/"]
        TRANSFORMERS["Transformations<br/>sktime/transformations/"]
        CLASSIFIERS["Classification Algorithms<br/>sktime/classification/"]
        COMPOSITORS["Composition Tools<br/>Pipeline, Ensemble, Reduction"]
    end
    
    PYPROJECT --> BASEOBJECT
    REGISTRY --> BASEOBJECT
    TESTING --> BASEESTIMATOR
    
    BASEOBJECT --> BASEESTIMATOR
    BASEESTIMATOR --> BASEFORECASTER
    BASEESTIMATOR --> BASETRANSFORMER
    BASEESTIMATOR --> BASECLASSIFIER
    BASEESTIMATOR --> BASEREGRESSOR
    BASEESTIMATOR --> BASECLUSTERER
    
    BASEFORECASTER --> FORECASTERS
    BASETRANSFORMER --> TRANSFORMERS
    BASECLASSIFIER --> CLASSIFIERS
    
    BASEFORECASTER --> COMPOSITORS
    BASETRANSFORMER --> COMPOSITORS
```

Sources: [pyproject.toml:53-63](), [sktime/registry/__init__.py:1-29]()

## Module Structure

sktime organizes functionality into task-specific modules. The following table maps modules to their purposes and key base classes:

| Module | Path | Base Class | Purpose |
|--------|------|------------|---------|
| Forecasting | `sktime.forecasting` | `BaseForecaster` | Time series prediction with forecasting horizon |
| Classification | `sktime.classification` | `BaseClassifier` | Supervised learning on time series data |
| Regression | `sktime.regression` | `BaseRegressor` | Continuous target prediction from time series |
| Transformations | `sktime.transformations` | `BaseTransformer` | Series-to-series, series-to-features transformations |
| Clustering | `sktime.clustering` | `BaseClusterer` | Unsupervised grouping of time series |
| Detection | `sktime.detection` | `BaseDetector` | Anomaly, changepoint, and segmentation detection |
| Alignment | `sktime.alignment` | `BaseAligner` | Time series distance and alignment computation |
| Registry | `sktime.registry` | N/A | Estimator discovery and tag management |

Sources: [README.md:10-11, 75-77](), [docs/source/api_reference.rst:20-45]()

## Core Capabilities

The following diagram bridges natural language concepts to code entities for sktime's main capabilities and supporting data structures:

```mermaid
graph TB
    subgraph "Learning Tasks"
        FORECAST["sktime.forecasting<br/>Forecasting API"]
        CLASSIFY["sktime.classification<br/>Classification API"]
        REGRESS["sktime.regression<br/>Regression API"]
        CLUSTER["sktime.clustering<br/>Clustering API"]
        DETECT["sktime.detection<br/>Detection API"]
    end
    
    subgraph "Composition & Meta-Learning"
        PIPELINE["Pipelines<br/>ForecastingPipeline<br/>TransformedTargetForecaster"]
        ENSEMBLE["Ensembles<br/>EnsembleForecaster<br/>ColumnEnsembleForecaster"]
        REDUCE["Reduction<br/>DirectReductionForecaster<br/>RecursiveReductionForecaster"]
        TUNING["Tuning<br/>ForecastingGridSearchCV"]
    end
    
    subgraph "Data Infrastructure"
        DATATYPES["sktime.datatypes<br/>check_is_mtype()<br/>Series, Panel, Hierarchical"]
        DATASETS["sktime.datasets<br/>load_builtin"]
        REGISTRY["sktime.registry<br/>all_estimators()"]
    end
    
    subgraph "Evaluation & Benchmarking"
        METRICS["sktime.performance_metrics<br/>Evaluation Metrics"]
        CATALOGUE["sktime.base.BaseCatalogue<br/>Catalogues"]
        EVALUATE["evaluate()<br/>Time Series CV"]
    end
    
    FORECAST --> PIPELINE
    FORECAST --> ENSEMBLE
    FORECAST --> REDUCE
    
    DATATYPES --> FORECAST
    DATATYPES --> CLASSIFY
    
    DATASETS --> FORECAST
    
    METRICS --> EVALUATE
    CATALOGUE --> EVALUATE
    EVALUATE --> FORECAST
```

### Key Features by Category

**1. Unified Interface**
- All estimators inherit from `BaseObject` providing `get_params()`, `set_params()`, `clone()`.
- Domain-specific base classes add task-specific methods (`predict()`, `transform()`, etc.).
- Tag system describes estimator capabilities via `get_tag()` and `get_class_tag()`.

**2. Composition Tools**
- `ForecastingPipeline`: Sequential transformations followed by forecasting.
- `TransformedTargetForecaster`: Target variable transformations with automatic inverse.
- `EnsembleForecaster`: Combine multiple forecasters with aggregation strategies.
- Reduction strategies: Convert forecasting to regression problems.

**3. Foundation Models**
- Integrated support for large-scale pre-trained models including Chronos, TimesFM, LagLlama, PatchTST, Moirai, and Aurora [docs/source/changelog.rst:78-87]().
- Programmatic `pretrain` API for global forecasting [docs/source/changelog.rst:64-68]().

**4. Data Type System**
- Abstract scitypes: `Series`, `Panel`, `Hierarchical`, `Table` [docs/source/api_reference/data_format.rst:38-43]().
- Type conversion utilities and `VectorizedDF` for applying Series estimators to Panel/Hierarchical data.

Sources: [README.md:65-74](), [docs/source/changelog.rst:53-70](), [docs/source/api_reference/data_format.rst:35-44]()

## Development and Governance

sktime maintains a structured development process with automated workflows and community governance:

- **Governance:** Governed by a Community Council [pyproject.toml:19-20](). Algorithm maintainers are specified directly in estimators via tags.
- **Dependencies:** Core dependencies are kept minimal [pyproject.toml:53-54]() to maintain framework stability, with soft dependencies managed via optional sets in `pyproject.toml` and the `python_dependencies` tag [pyproject.toml:65-152]().

Sources: [pyproject.toml:19-63]()

## Version and Release Information

Current release: **1.1.0** [sktime/__init__.py:6-6]()

**Highlights of Version 1.1.0:**
- Scheduled deprecations and cleanups for estimator tags (e.g., `capability:exogenous` and `capability:multivariate`) [docs/source/changelog.rst:27-52]().
- Removal of deprecated legacy global forecasting APIs in favor of `pretrain` [docs/source/changelog.rst:64-69]().

Sources: [sktime/__init__.py:6](), [docs/source/changelog.rst:20-71]()

---

