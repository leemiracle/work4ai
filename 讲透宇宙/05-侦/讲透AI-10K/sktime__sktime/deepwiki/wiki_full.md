# Page: Overview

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/_nopytest_tests.py](sktime/_nopytest_tests.py)
- [sktime/datatypes/__init__.py](sktime/datatypes/__init__.py)
- [sktime/datatypes/_check.py](sktime/datatypes/_check.py)
- [sktime/datatypes/_convert.py](sktime/datatypes/_convert.py)
- [sktime/datatypes/_examples.py](sktime/datatypes/_examples.py)
- [sktime/datatypes/_registry.py](sktime/datatypes/_registry.py)
- [sktime/datatypes/tests/test_check.py](sktime/datatypes/tests/test_check.py)
- [sktime/datatypes/tests/test_convert.py](sktime/datatypes/tests/test_convert.py)
- [sktime/datatypes/tests/test_lookup.py](sktime/datatypes/tests/test_lookup.py)
- [sktime/datatypes/tests/test_vectorize.py](sktime/datatypes/tests/test_vectorize.py)
- [sktime/registry/__init__.py](sktime/registry/__init__.py)
- [sktime/registry/_base_classes.py](sktime/registry/_base_classes.py)
- [sktime/registry/_config.py](sktime/registry/_config.py)
- [sktime/registry/_craft.py](sktime/registry/_craft.py)
- [sktime/registry/_lookup.py](sktime/registry/_lookup.py)
- [sktime/registry/_lookup_sklearn.py](sktime/registry/_lookup_sklearn.py)
- [sktime/registry/_scitype.py](sktime/registry/_scitype.py)
- [sktime/registry/tests/test_craft.py](sktime/registry/tests/test_craft.py)
- [sktime/registry/tests/test_lookup.py](sktime/registry/tests/test_lookup.py)
- [sktime/registry/tests/test_scitype.py](sktime/registry/tests/test_scitype.py)
- [sktime/registry/tests/test_tags.py](sktime/registry/tests/test_tags.py)
- [sktime/utils/sklearn/__init__.py](sktime/utils/sklearn/__init__.py)
- [sktime/utils/sklearn/_adapt_df.py](sktime/utils/sklearn/_adapt_df.py)
- [sktime/utils/sklearn/_scitype.py](sktime/utils/sklearn/_scitype.py)
- [sktime/utils/sklearn/tests/__init__.py](sktime/utils/sklearn/tests/__init__.py)

</details>



This page explains the fundamental concepts that underpin sktime's design: **scitypes vs mtypes**, **estimators**, the **fit-predict paradigm**, and the role of **tags**.

## Overview

sktime is a unified framework for machine learning with time series. It provides a consistent interface across multiple time series learning tasks: forecasting, classification, regression, clustering, transformation, and anomaly detection.

Four core concepts enable this unified architecture:

1.  **Scitypes and mtypes**: Abstract data types (`scitype`) and their concrete representations (`mtype`) handled via data registry modules [sktime/datatypes/_registry.py:1-40]().
2.  **Estimators**: Objects that learn from data, following a class hierarchy rooted in `BaseObject` and `BaseEstimator` [sktime/registry/_base_classes.py:35-103]().
3.  **Fit-predict paradigm**: Standard workflow of `fit()` then `predict()` or `transform()` following the template method pattern.
4.  **Tags**: Declarative metadata describing estimator capabilities and properties [sktime/registry/_tags.py:1-48]() (accessed via utilities like `all_estimators` [sktime/registry/_lookup.py:35-44]()).

### High-Level Architecture (Code Entity Mapping)

```mermaid
graph TB
    subgraph "sktime.datatypes"
        Scitypes["scitype_registry<br/>sktime/datatypes/_registry.py"]
        Mtypes["check_is_mtype()<br/>sktime/datatypes/_check.py"]
        Convert["convert_to()<br/>sktime/datatypes/_convert.py"]
        Scitypes --> Mtypes
        Mtypes --> Convert
    end
    
    subgraph "sktime.base"
        BaseObject["BaseObject<br/>sktime/base/_base.py"]
        BaseEstimator["BaseEstimator<br/>sktime/base/_base.py"]
        BaseObject --> BaseEstimator
    end
    
    subgraph "sktime.registry"
        AllEstimators["all_estimators()<br/>sktime/registry/_lookup.py"]
        ScitypeFunc["scitype()<br/>sktime/registry/_scitype.py"]
        AllEstimators --> ScitypeFunc
    end
    
    BaseEstimator -.->|"Inherits"| TaskEstimators["Task Estimators<br/>(BaseForecaster, BaseClassifier)"]
    Convert -.->|"Validates/Converts"| TaskEstimators
    AllEstimators -.->|"Queries"| TaskEstimators
```

Sources: [sktime/datatypes/_registry.py:1-40](), [sktime/datatypes/_check.py:122-130](), [sktime/datatypes/_convert.py:63-65](), [sktime/registry/_lookup.py:35-44](), [sktime/registry/_scitype.py:34-40](), [sktime/registry/_base_classes.py:35-103]()

## Scitypes vs Mtypes

sktime distinguishes between **scientific types (scitypes)** and **machine types (mtypes)** to decouple algorithmic logic from specific data containers.

### Scitypes: Abstract Data Types

**Scitypes** represent abstract time series concepts and correspond to base classes registered in `sktime.registry._base_classes` [sktime/registry/_base_classes.py:1-36]():

| Scitype | Description | Base Class Module |
| :--- | :--- | :--- |
| `Series` | Single time series (univariate or multivariate) | `sktime/forecasting/base` |
| `Panel` | Collection of time series instances | `sktime/classification/base` |
| `Hierarchical` | Nested collections with hierarchy levels | `sktime/forecasting/base` |
| `Table` | Tabular/cross-sectional data | `sktime/datatypes` |
| `Proba` | Probabilistic forecasts and distributions | `sktime/datatypes` |

### Mtypes: Concrete Representations

Each scitype can be represented in multiple **mtypes** (machine types) verified by `check_is_mtype` and converted via `convert_to` [sktime/datatypes/_check.py:122-130](), [sktime/datatypes/_convert.py:6-7]().

*   **Series mtypes**: `pd.Series`, `pd.DataFrame`, `np.ndarray`.
*   **Panel mtypes**: `pd-multiindex`, `numpy3D`, `df-list`.
*   **Hierarchical mtypes**: `pd_multiindex_hier`.

### Type System and Conversion Flow

```mermaid
graph TD
    subgraph "Abstract Space"
        ScitypeDef["Scitype Registry<br/>sktime/datatypes/_registry.py"]
    end
    
    subgraph "Concrete Space"
        MtypeCheck["check_is_mtype(obj, mtype, scitype)<br/>sktime/datatypes/_check.py"]
        MtypeConvert["convert_to(obj, to_type, as_scitype)<br/>sktime/datatypes/_convert.py"]
    end
    
    ScitypeDef --> MtypeCheck
    MtypeCheck -->|"Validates Format"| MtypeConvert
```

Sources: [sktime/datatypes/_registry.py:1-45](), [sktime/datatypes/_check.py:122-130](), [sktime/datatypes/_convert.py:6-15]()

## Estimators

**Estimators** are stateful objects that learn from data. All estimators inherit from `BaseObject` and `BaseEstimator` [sktime/registry/_base_classes.py:52-103]().

### Estimator Class Hierarchy

```mermaid
graph TB
    BaseObject["object (sktime.registry._base_classes)<br/>BaseObject"]
    EstimatorClass["estimator (sktime.registry._base_classes)<br/>BaseEstimator"]
    ForecasterClass["forecaster (sktime.registry._base_classes)<br/>BaseForecaster"]
    ClassifierClass["classifier (sktime.registry._base_classes)<br/>BaseClassifier"]
    
    BaseObject --> EstimatorClass
    EstimatorClass --> ForecasterClass
    EstimatorClass --> ClassifierClass
```

Sources: [sktime/registry/_base_classes.py:52-162]()

### BaseObject and BaseEstimator

`BaseObject` provides parameter management (`get_params`, `set_params`) and tag lookup. `BaseEstimator` adds fitting infrastructure, state tracking, and the `is_fitted` property [sktime/registry/_base_classes.py:81-103]().

## The Fit-Predict Paradigm

sktime estimators follow a consistent lifecycle and API pattern.

### Standard Workflow and Methods

```mermaid
graph LR
    Instantiate["__init__()"] --> Fit["fit(y, X, fh)<br/>Learns parameters"]
    Fit --> Predict["predict(fh, X)<br/>Returns predictions"]
    Predict --> Update["update(y_new)<br/>Streaming update"]
    Update --> Predict
```

Sources: [sktime/registry/_base_classes.py:81-86]()

## Tags: Describing Estimator Capabilities

**Tags** are declarative metadata dictionaries attached to estimator classes that define capabilities (e.g., `capability:multivariate`, `capability:exogenous`, `python_dependencies`) [sktime/registry/_tags.py:1-48]().

### Registry Lookup

The `all_estimators` function queries estimators filtered by scitype or tag values [sktime/registry/_lookup.py:35-44]().

```python
from sktime.registry import all_estimators

estimators = all_estimators(
    estimator_types="forecaster",
    filter_tags={"capability:multivariate": True}
)
```

Sources: [sktime/registry/_lookup.py:35-60](), [sktime/registry/_tags.py:1-48]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/test-base/action.yml](.github/actions/test-base/action.yml)
- [.github/actions/test-component/action.yml](.github/actions/test-component/action.yml)
- [.github/schema/schema_contributorsrc.json](.github/schema/schema_contributorsrc.json)
- [.github/scripts/install_osx_dependencies.sh](.github/scripts/install_osx_dependencies.sh)
- [.github/workflows/contributors_checks.yml](.github/workflows/contributors_checks.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/test_all.yml](.github/workflows/test_all.yml)
- [.github/workflows/test_base.yml](.github/workflows/test_base.yml)
- [.github/workflows/test_datasets.yml](.github/workflows/test_datasets.yml)
- [.github/workflows/update_contributors.yml](.github/workflows/update_contributors.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/source/about/team.rst](docs/source/about/team.rst)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/changelog_header_template.rst](docs/source/changelog_header_template.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)
- [sktime/__init__.py](sktime/__init__.py)

</details>



This page provides comprehensive guidance for installing `sktime` in various configurations, from basic usage to development setups. For information about getting started with `sktime` after installation, see [Core Concepts](#1.1). For contributing and development workflows, see [Contributing](#11.1).

## Overview

`sktime` can be installed through multiple package managers (`pip`, `conda`) with flexible dependency configurations. The installation system is designed to support:

- **Minimal installations** for basic time series tasks with core dependencies only.
- **Task-specific installations** for focused use cases (`forecasting`, `classification`, etc.).
- **Full installations** with all optional dependencies.
- **Development installations** for contributors.

The configuration is centrally managed in [pyproject.toml:1-203]() following modern Python packaging standards (PEP 517/518).

Sources: [pyproject.toml:1-203](), [README.md:6-10]()

## System Requirements

### Supported Platforms

```mermaid
graph LR
    subgraph "Operating Systems"
        MacOS["MacOS"]
        Linux["POSIX / Unix / Linux"]
        Windows["Microsoft Windows"]
    end
    
    subgraph "Python Versions"
        Py310["Python 3.10"]
        Py311["Python 3.11"]
        Py312["Python 3.12"]
        Py313["Python 3.13"]
        Py314["Python 3.14"]
    end
    
    subgraph "Architecture"
        Arch["64-bit only"]
    end
    
    MacOS --> Arch
    Linux --> Arch
    Windows --> Arch
    
    Arch --> Py310
    Arch --> Py311
    Arch --> Py312
    Arch --> Py313
    Arch --> Py314
```

**Platform Requirements:**
- Operating systems: MacOS, POSIX, Unix, Linux, Microsoft Windows [pyproject.toml:38-41]().
- Python: 3.10, 3.11, 3.12, 3.13, 3.14 (64-bit only) [pyproject.toml:44-48]().
- Python version bounds defined as `>=3.10,<3.15` [pyproject.toml:33]().

Sources: [pyproject.toml:33-52]()

## Dependency Architecture

### Core Dependencies

`sktime` maintains a minimal core dependency set to reduce installation overhead. These are always installed:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `joblib` | `>=1.2.0,<1.7` | Required for parallel processing [pyproject.toml:56]() |
| `numpy` | `>=1.21,<2.6` | Required for framework layer and base class logic [pyproject.toml:57]() |
| `packaging` | (no bound) | For estimator specific dependency parsing [pyproject.toml:58]() |
| `pandas` | `<3.1.0,>=1.1` | Main in-memory data container [pyproject.toml:59]() |
| `scikit-base` | `>=1.0.0,<1.2.0` | Base module for sklearn compatible base API [pyproject.toml:60]() |
| `scikit-learn` | `>=0.24,<1.10.0` | Required for estimators and framework layer [pyproject.toml:61]() |
| `scipy` | `<2.0.0,>=1.2` | Required for estimators and framework layer [pyproject.toml:62]() |

```mermaid
graph TD
    sktime["sktime core"]
    
    subgraph "Core Dependencies"
        joblib["joblib<br/>parallel processing"]
        numpy["numpy<br/>arrays & numerics"]
        packaging["packaging<br/>dependency parsing"]
        pandas["pandas<br/>data containers"]
        scikit_base["scikit-base<br/>base API"]
        scikit_learn["scikit-learn<br/>ML framework"]
        scipy["scipy<br/>scientific computing"]
    end
    
    sktime --> joblib
    sktime --> numpy
    sktime --> packaging
    sktime --> pandas
    sktime --> scikit_base
    sktime --> scikit_learn
    sktime --> scipy
```

Sources: [pyproject.toml:55-63]()

### Optional Dependencies

Optional dependencies (soft dependencies) are organized into **dependency sets** that can be installed selectively. Soft dependencies are not required for core functionality but are required by specific estimators like `prophet` or `tbats` [pyproject.toml:72-73]().

```mermaid
graph TB
    sktime["sktime[base]"]
    
    subgraph "Comprehensive Sets"
        all_extras["all_extras<br/>common soft dependencies"]
    end
    
    subgraph "Task-Specific Sets"
        forecasting["forecasting<br/>pmdarima, prophet, etc."]
        classification["classification<br/>numba, tensorflow, etc."]
        transformations["transformations<br/>holidays, pycatch22, etc."]
        clustering["clustering<br/>networkx, tslearn, etc."]
        regression["regression<br/>numba, tensorflow"]
        detection["detection<br/>hmmlearn, pyod"]
        alignment["alignment<br/>dtaidistance, dtw-python"]
        param_est["param_est<br/>seasonal, statsmodels"]
        networks["networks<br/>tensorflow"]
    end
    
    subgraph "Development Sets"
        dev["dev<br/>testing & pre-commit"]
        docs["docs<br/>Sphinx & documentation"]
        tests["tests<br/>pytest framework"]
    end
    
    sktime --> all_extras
    sktime --> forecasting
    sktime --> classification
    sktime --> transformations
    sktime --> clustering
    sktime --> regression
    sktime --> detection
    sktime --> alignment
    sktime --> param_est
    sktime --> networks
    sktime --> dev
    sktime --> docs
    sktime --> tests
```

**Dependency Set Categories:**

1. **Comprehensive sets** ([pyproject.toml:84-93]())
   - `all_extras`: Curated set of common soft dependencies compatible with pandas 2 and numpy 2. Includes `matplotlib`, `seaborn`, `statsmodels`, `polars`, `skpro`, `numba`, `cloudpickle`, `holidays`.

2. **Task-specific sets** ([pyproject.toml:104-152]())
   - `forecasting`: `arch`, `pmdarima`, `prophet`, `skforecast`, `skpro`, `statsforecast`, `statsmodels`.
   - `classification`: `numba`, `tensorflow`, `tsfresh`.
   - `transformations`: `holidays`, `numba`, `pycatch22`, `simdkalman`, `statsmodels`, `tsfresh`.
   - `clustering`: `networkx`, `numba`, `tslearn`, `ts2vg`.
   - `regression`: `numba`, `tensorflow`.
   - `detection`: `hmmlearn`, `numba`, `pyod`.
   - `alignment`: `dtaidistance`, `dtw-python`, `numba`.
   - `param_est`: `seasonal`, `statsmodels`.
   - `networks`: `tensorflow`.

3. **Development sets** ([pyproject.toml:155-188]())
   - `dev`: `backoff`, `httpx`, `pre-commit`, `pytest`, `pytest-randomly`, `pytest-timeout`, `pytest-xdist`, `wheel`.
   - `docs`: `jupyter`, `myst-parser`, `nbsphinx`, `numpydoc`, `pydata-sphinx-theme`, `Sphinx`, `sphinx-copybutton`, `sphinx-design`, `sphinx-gallery`, `sphinx-issues`, `tabulate`.
   - `tests`: `pytest`, `pytest-randomly`, `pytest-timeout`, `pytest-xdist`.

Sources: [pyproject.toml:65-203]()

## Installation Methods

### pip Installation

`pip` is the primary installation method, offering flexibility in dependency selection via bracket notation.

#### Basic Installation
Installs `sktime` with core dependencies only:
```bash
pip install sktime
```

#### Full Installation
Installs the curated set of common soft dependencies:
```bash
pip install sktime[all_extras]
```

#### Task-Specific Installation
Install dependencies for specific learning tasks to avoid dependency conflicts:
```bash
# Single task
pip install sktime[forecasting]

# Multiple tasks
pip install sktime[forecasting,transformations]
```

Sources: [pyproject.toml:79-102](), [docs/source/installation.rst:34-56]()

### conda Installation

`conda` installation is available through the `conda-forge` channel [docs/source/installation.rst:69-85]():
```bash
# Basic installation
conda install -c conda-forge sktime

# Full installation with available extras
conda install -c conda-forge sktime-all-extras
```
Sources: [README.md:20](), [docs/source/installation.rst:69-89]()

### Development Installation

For contributors who need to modify `sktime` source code [docs/source/installation.rst:134-174]():
```bash
# Clone the repository
git clone https://github.com/sktime/sktime.git
cd sktime

# Install in editable mode with development dependencies
pip install -e .[dev]
```
The `dev` dependency set includes `pre-commit` for code quality and the `pytest` suite [pyproject.toml:155-164]().

## Installation Decision Flow

```mermaid
flowchart TD
    Start["Need to install sktime"]
    
    Purpose{"Installation<br/>purpose?"}
    
    UseCase["Using sktime<br/>for projects"]
    DevCase["Contributing to<br/>sktime development"]
    
    TaskKnown{"Know specific<br/>task needs?"}
    
    BasicInstall["pip install sktime"]
    TaskInstall["pip install sktime[task]<br/>e.g., sktime[forecasting]"]
    FullInstall["pip install sktime[all_extras]"]
    
    PkgMgr{"Package<br/>manager?"}
    
    PipFull["pip install sktime[all_extras]"]
    CondaBase["conda install -c conda-forge sktime"]
    
    DevInstall["git clone repo<br/>pip install -e .[dev]"]
    DevFull["pip install -e .[dev,all_extras]"]
    
    Start --> Purpose
    
    Purpose -->|Using| UseCase
    Purpose -->|Contributing| DevCase
    
    UseCase --> TaskKnown
    
    TaskKnown -->|Just exploring| BasicInstall
    TaskKnown -->|Yes, specific task| TaskInstall
    TaskKnown -->|Need everything| PkgMgr
    
    PkgMgr -->|pip| PipFull
    PkgMgr -->|conda| CondaBase
    
    DevCase -->|Basic dev setup| DevInstall
    DevCase -->|Full dev + all estimators| DevFull
```

Sources: [pyproject.toml:65-170](), [README.md:20]()

## Verification and Troubleshooting

### Verify Installation

After installation, verify `sktime` is correctly installed and check version alignment:

```python
import sktime

# Check version
print(sktime.__version__)

# Show all installed dependencies and system info
sktime.show_versions()
```

The `show_versions` utility is located in `sktime.utils._maint._show_versions` and provides a diagnostic report of core and soft dependencies [sktime/__init__.py:8-10]().

### Common Issues

**Missing Soft Dependencies:**
Many estimators (e.g., `Prophet`, `AutoARIMA`) require optional dependencies. If an estimator is called without its required package, `sktime` raises an error. To identify required dependencies for an estimator, use the registry:

```python
from sktime.registry import all_estimators

# Find estimators and their dependency tags
estimators = all_estimators(return_names=True, as_dataframe=True)
# The 'python_dependencies' tag lists required soft deps
print(estimators['python_dependencies'])
```
Estimator-specific soft dependencies are handled via the `python_dependencies` tag rather than being forced in `all_extras` [pyproject.toml:82-83]().

**Python Version Constraints:**
Several soft dependencies are constrained by Python versions (e.g., Python 3.13 or 3.14). For example:
- `hmmlearn` and `tsfresh` specify compatibility constraints like `python_version < "3.13"` or `python_version < "3.12"` [pyproject.toml:111, 117, 121]().
- `numba` specifies `python_version` bounds [pyproject.toml:105]().

Sources: [sktime/__init__.py:1-10](), [pyproject.toml:104-152]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/01_forecasting.ipynb](examples/01_forecasting.ipynb)
- [examples/01a_forecasting_sklearn.ipynb](examples/01a_forecasting_sklearn.ipynb)
- [examples/01c_forecasting_hierarchical_global.ipynb](examples/01c_forecasting_hierarchical_global.ipynb)
- [examples/02_classification.ipynb](examples/02_classification.ipynb)
- [examples/07_detection_anomaly_changepoints.ipynb](examples/07_detection_anomaly_changepoints.ipynb)
- [examples/AA_datatypes_and_datasets.ipynb](examples/AA_datatypes_and_datasets.ipynb)
- [examples/global_fc/X.pkl](examples/global_fc/X.pkl)
- [examples/global_fc/y.pkl](examples/global_fc/y.pkl)
- [examples/img/hierarchytree.png](examples/img/hierarchytree.png)
- [examples/img/hierarchytree_grouped.png](examples/img/hierarchytree_grouped.png)
- [sktime/detection/adapters/_pyod.py](sktime/detection/adapters/_pyod.py)
- [sktime/detection/bs.py](sktime/detection/bs.py)
- [sktime/detection/clasp.py](sktime/detection/clasp.py)
- [sktime/detection/clust.py](sktime/detection/clust.py)
- [sktime/detection/eagglo.py](sktime/detection/eagglo.py)
- [sktime/detection/hmm.py](sktime/detection/hmm.py)
- [sktime/detection/stray.py](sktime/detection/stray.py)
- [sktime/detection/wclust.py](sktime/detection/wclust.py)
- [sktime/utils/_testing/__init__.py](sktime/utils/_testing/__init__.py)
- [sktime/utils/_testing/scenarios_detection.py](sktime/utils/_testing/scenarios_detection.py)
- [sktime/utils/_testing/scenarios_getter.py](sktime/utils/_testing/scenarios_getter.py)

</details>



## Purpose and Scope
This page serves as a guide to `sktime`'s collection of example notebooks located in the `examples/` directory. It explains how to set up the environment to run notebooks, outlines key tutorials covering forecasting, classification, panel data, and detection/annotation tasks, and maps natural language learning concepts to concrete code entities and classes within the codebase.

Sources: `examples/01_forecasting.ipynb:1-40` [examples/01_forecasting.ipynb:1-40](), `examples/02_classification.ipynb:1-25` [examples/02_classification.ipynb:1-25](), `examples/AA_datatypes_and_datasets.ipynb:1-54` [examples/AA_datatypes_and_datasets.ipynb:1-54]()

---

## 1. Getting Started and Environment Setup
To execute the `sktime` tutorial notebooks successfully, users can utilize cloud-based execution environments like Binder or configure a local Python environment. For local execution, an editable developer installation is recommended to ensure access to all soft dependencies and local changes.

- **Basic Installation:** Installs core dependencies required for standard estimators (`pip install sktime`).
- **Developer Installation:** Recommended for running all notebooks including advanced adapters (`pip install -e .[all_extras]`).
- **Data Containers:** Notebooks rely on `sktime` in-memory representations built on `pandas` and `numpy`.

Sources: `examples/01_forecasting.ipynb:1-14` [examples/01_forecasting.ipynb:1-14](), `examples/AA_datatypes_and_datasets.ipynb:1-44` [examples/AA_datatypes_and_datasets.ipynb:1-44]()

---

## 2. Forecasting Notebook Collection
The forecasting tutorial series (`examples/01_forecasting.ipynb` [examples/01_forecasting.ipynb:1-40](), `examples/01a_forecasting_sklearn.ipynb` [examples/01a_forecasting_sklearn.ipynb:1-18](), `examples/01c_forecasting_hierarchical_global.ipynb` [examples/01c_forecasting_hierarchical_global.ipynb:1-27]()) introduces time series forecasting as distinct from standard cross-sectional regression.

### Core Workflows Covered:
- **Batch Fitting and Forecasting:** Training on historical series and generating forward predictions across a `ForecastingHorizon`.
- **Exogenous Data and Multivariate Series:** Handling external drivers and multi-variable targets.
- **Evaluation:** Using point and probabilistic metrics via function and class interfaces.
- **Advanced Composition:** Building pipelines (`ForecastingPipeline`, `TransformedTargetForecaster`), reductions (forecasting via tabular regressors), grid-search tuning (`ForecastingGridSearchCV`), and ensembling.
- **Hierarchical and Global Forecasting:** Managing hierarchical trees and panel aggregation (`examples/01c_forecasting_hierarchical_global.ipynb:45-86` [examples/01c_forecasting_hierarchical_global.ipynb:45-86]()).

### Diagram: Forecasting Architecture (Natural Language to Code Entities)
The following diagram maps high-level forecasting concepts to their corresponding `sktime` classes and orchestration patterns:

```mermaid
graph TD
    UserTask["ForecastingTask"] --> Base["BaseForecaster"]
    Base --> SimpleModel["StatsmodelsAdapter / NaiveForecaster"]
    Base --> Pipe["ForecastingPipeline"]
    Base --> TargetPipe["TransformedTargetForecaster"]
    Pipe --> Reducer["Reduction / SklearnRegressor"]
    TargetPipe --> Tuner["ForecastingGridSearchCV"]
```
Sources: `examples/01_forecasting.ipynb:40-95` [examples/01_forecasting.ipynb:40-95](), `examples/01c_forecasting_hierarchical_global.ipynb:45-86` [examples/01c_forecasting_hierarchical_global.ipynb:45-86]()

---

## 3. Classification and Panel Data Tutorials
Time series classification, regression, and clustering operate on collections of time series known as `Panel` data (`examples/02_classification.ipynb:28-43` [examples/02_classification.ipynb:28-43]()). 

### Data Format Specification
`sktime` abstracts data types into `scitypes` and concrete representations into `mtypes`:
- **`pd-multiindex`:** A `pandas.DataFrame` featuring a 2-level `MultiIndex` `(instance, time)` where columns represent variables (`examples/02_classification.ipynb:88-92` [examples/02_classification.ipynb:88-92]()).
- **3D `np.ndarray`:** A 3-dimensional array structured as `(instance, variable, time)` (`examples/02_classification.ipynb:90-92` [examples/02_classification.ipynb:90-92]()).

Tutorials demonstrate loading benchmark panels (e.g., `load_italy_power_demand` [examples/02_classification.ipynb:120-120]()) and running dictionary-based, distance-based, interval-based, and deep learning classifiers.

Sources: `examples/02_classification.ipynb:15-43` [examples/02_classification.ipynb:15-43](), `examples/02_classification.ipynb:71-96` [examples/02_classification.ipynb:71-96]()

---

## 4. Detection and Annotation Notebooks
Anomaly detection, change point detection (CPD), and segmentation are covered in `examples/07_detection_anomaly_changepoints.ipynb` [examples/07_detection_anomaly_changepoints.ipynb:1-10](). The module handles point outliers, subsequence outliers, and structural shifts.

### Diagram: Detection Architecture (Natural Language to Code Entities)
The following diagram connects detection learning tasks to their respective implementation classes in `sktime.detection`:

```mermaid
graph TD
    DetectionTask["AnnotationTask"] --> PointOutliers["PointOutlierDetection"]
    DetectionTask --> CPDTask["ChangePointDetection"]
    DetectionTask --> SegTask["Segmentation"]

    PointOutliers --> PyODAdapter["_pyod.py"]
    
    CPDTask --> ClaSP["ClaSPSegmentation"]
    CPDTask --> EAgglo["EAgglo"]

    SegTask --> WindowSeg["WindowSegmenter"]
    SegTask --> ClusterSeg["ClusterSegmenter"]
    SegTask --> HMMModel["HMM"]

    subclassW["sktime.detection.wclust.WindowSegmenter"] --> WindowSeg
    subclassC["sktime.detection.clasp.ClaSPSegmentation"] --> ClaSP
    subclassCS["sktime.detection.clust.ClusterSegmenter"] --> ClusterSeg
    subclassH["sktime.detection.hmm.HMM"] --> HMMModel
    subclassE["sktime.detection.eagglo.EAgglo"] --> EAgglo
```

- `WindowSegmenter` [sktime/detection/wclust.py:144-144](): Sliding-window clustering segmentation utilizing majority vote aggregation.
- `ClaSPSegmentation` [sktime/detection/clasp.py:177-177](): Classification Score Profile segmentation based on recursive split estimation.
- `ClusterSegmenter` [sktime/detection/clust.py:17-17](): Direct cluster-based time series segmentation.
- `HMM` [sktime/detection/hmm.py:20-20](): Hidden Markov Model annotation estimator fitted via the Viterbi algorithm.
- `EAgglo` [sktime/detection/eagglo.py:16-16](): Non-parametric agglomerative clustering for multiple change point detection preserving observation order.

Sources: `examples/07_detection_anomaly_changepoints.ipynb:1-54` [examples/07_detection_anomaly_changepoints.ipynb:1-54](), `sktime/detection/wclust.py:144-183` [sktime/detection/wclust.py:144-183](), `sktime/detection/clasp.py:177-212` [sktime/detection/clasp.py:177-212](), `sktime/detection/clust.py:17-49` [sktime/detection/clust.py:17-49](), `sktime/detection/hmm.py:20-44` [sktime/detection/hmm.py:20-44](), `sktime/detection/eagglo.py:16-35` [sktime/detection/eagglo.py:16-35]()

---

# Page: Base Estimator Framework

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

# Page: BaseObject and BaseEstimator

# BaseObject and BaseEstimator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/base/_base.py](sktime/base/_base.py)
- [sktime/base/tests/test_base.py](sktime/base/tests/test_base.py)
- [sktime/base/tests/test_base_sktime.py](sktime/base/tests/test_base_sktime.py)
- [sktime/forecasting/base/_base.py](sktime/forecasting/base/_base.py)
- [sktime/forecasting/compose/_multiplexer.py](sktime/forecasting/compose/_multiplexer.py)
- [sktime/forecasting/compose/_pipeline.py](sktime/forecasting/compose/_pipeline.py)
- [sktime/forecasting/compose/tests/test_multiplex.py](sktime/forecasting/compose/tests/test_multiplex.py)
- [sktime/forecasting/compose/tests/test_pipeline.py](sktime/forecasting/compose/tests/test_pipeline.py)
- [sktime/forecasting/tests/test_all_forecasters.py](sktime/forecasting/tests/test_all_forecasters.py)
- [sktime/utils/_testing/forecasting.py](sktime/utils/_testing/forecasting.py)

</details>



Purpose and Scope: Detail the `BaseObject` and `BaseEstimator` classes which form the architectural root for all objects and machine learning estimators in sktime. This page covers parameter management, the metadata tag system, configuration handling, state management, the estimator lifecycle, and integration with the testing framework.

## Architecture Overview

The base class hierarchy follows a strict inheritance pattern where `BaseObject` provides fundamental parametric object capabilities (parameters, cloning, tagging, and configuration) and `BaseEstimator` extends this with fitting capabilities and fitted state management. Task-specific scitypes (such as `BaseForecaster`, `BaseClassifier`, and `BaseTransformer`) inherit from these foundational classes.

### Class Hierarchy and Data Flow

The following diagram bridges the Natural Language Space of estimator tasks to the Code Entity Space of core base classes and their primary interface methods.

```mermaid
graph TD
    subgraph "Base Infrastructure"
        BaseObject["BaseObject<br/>[sktime/base/_base.py]"]
        BaseEstimator["BaseEstimator<br/>[sktime/base/_base.py]"]
    end

    subgraph "Task-Specific Interfaces (Scitypes)"
        BaseForecaster["BaseForecaster<br/>fit(), predict(), update()<br/>[sktime/forecasting/base/_base.py]"]
        BaseClassifier["BaseClassifier<br/>fit(), predict(), predict_proba()<br/>[sktime/classification/base.py]"]
        BaseTransformer["BaseTransformer<br/>fit(), transform(), inverse_transform()<br/>[sktime/transformations/base.py]"]
    end

    BaseObject --> BaseEstimator
    BaseEstimator --> BaseForecaster
    BaseEstimator --> BaseClassifier
    BaseEstimator --> BaseTransformer

    subgraph "Concrete Implementations"
        NaiveForecaster["NaiveForecaster"]
        ExponentTransformer["ExponentTransformer"]
    end

    BaseForecaster -.-> NaiveForecaster
    BaseTransformer -.-> ExponentTransformer
```

Sources: `[sktime/base/_base.py:77-83]()`, `[sktime/forecasting/base/_base.py:86-93]()`, `[sktime/base/_base.py:43-54]()`

---

## BaseObject Core Functionality

`BaseObject` serves as the base class for all parametric objects in sktime `[sktime/base/_base.py:77-78]()`. It extends `skbase.base.BaseObject` `[sktime/base/_base.py:61-62]()` with advanced tagging, configuration management, and object blueprinting (`clone`, `reset`) `[sktime/base/_base.py:33-36]()`.

### Parameter Management Interface

`BaseObject` implements parameter inspection and manipulation methods fully compatible with standard scikit-learn conventions:

| Method | Purpose | Implementation Detail |
|--------|---------|-----------------------|
| `get_params(deep=True)` | Retrieve all hyper-parameters | Inherited from `skbase` `[sktime/base/_base.py:15-16]()` |
| `set_params(**params)` | Set hyper-parameter values | Supports nested parameter updates `[sktime/base/_base.py:17-17]()` |
| `get_param_names()` | List constructor argument names | Inspection on `__init__` `[sktime/base/_base.py:18-18]()` |
| `reset()` | Reset object to post-init state | Clears fitted state and dynamic tags `[sktime/base/_base.py:34-34]()` |

Sources: `[sktime/base/_base.py:13-40]()`, `[sktime/base/_base.py:77-83]()`

---

## BaseEstimator Estimation Interface

`BaseEstimator` inherits from `BaseObject` and `scikit-learn`'s base estimator `[sktime/base/_base.py:43-65]()`. It adds the concept of a "fitted state" and data-dependent learning.

### Fitting and State Management

*   **Fitted State Flag**: The `is_fitted` property verifies whether the estimator has been successfully fitted `[sktime/base/_base.py:50-52]()`. Calling `check_is_fitted()` raises a `NotFittedError` if the model has not been trained `[sktime/base/_base.py:53-53]()`.
*   **Fitted Parameters**: By convention, any attribute learned during `fit()` must be stored with a trailing underscore (e.g., `self.coef_`) `[sktime/base/_base.py:51-51]()`.

### Estimator Lifecycle

The following state machine diagram illustrates the lifecycle of a `BaseEstimator` subclass from instantiation through fitting and prediction.

```mermaid
stateDiagram-v2
    [*] --> New: "__init__(params)"
    New --> Fitting: "fit(X, y)"
    state Fitting {
        direction TB
        InputCheck: "_check_X_y() / _check_input()"
        CoreFit: "_fit(X, y)"
        SetFitted: "self._is_fitted = True"
        InputCheck --> CoreFit
        CoreFit --> SetFitted
    }
    Fitting --> Fitted
    Fitted --> Predicting: "predict(X)"
    state Predicting {
        direction TB
        CheckFitted: "check_is_fitted()"
        Convert: "convert_to(inner_mtype)"
        CorePredict: "_predict(X)"
        CheckFitted --> Convert
        Convert --> CorePredict
    }
    Predicting --> Fitted
    Fitted --> New: "reset()"
```

Sources: `[sktime/base/_base.py:43-54]`, `[sktime/forecasting/base/_base.py:154-164]()`

---

## Tag System Architecture

Tags declare estimator capabilities, packaging requirements, and structural properties. They are defined as class-level dictionaries (`_tags`) and can be overridden dynamically at the instance level (`_tags_dynamic`).

```mermaid
graph LR
    subgraph "Tag Resolution Logic"
        ClassTags["_tags (Class Attribute)<br/>Static metadata"]
        DynamicTags["_tags_dynamic (Instance Attribute)<br/>Runtime overrides"]
        GetTag["get_tag(tag_name)"]
    end

    ClassTags --> GetTag
    DynamicTags --> GetTag

    subgraph "Example Tag Categories"
        Packaging["Packaging<br/>'python_dependencies'<br/>'authors'"]
        Capability["Capability<br/>'capability:multivariate'<br/>'capability:missing_values'"]
        DataIO["Data Handling<br/>'X_inner_mtype'<br/>'y_inner_mtype'"]
    end

    GetTag --> Packaging
    GetTag --> Capability
    GetTag --> DataIO
```

### Common Capability Tags

| Tag Name | Target Scitype | Purpose |
|----------|---------|---------|
| `python_dependencies` | General | Required soft-dependencies as PEP 440 strings `[sktime/base/_base.py:88-88]()` |
| `capability:multivariate` | General | Whether the estimator handles multiple series columns `[sktime/forecasting/base/_base.py:107-107]()` |
| `capability:missing_values` | General | Whether the estimator natively supports `NaN` values `[sktime/forecasting/base/_base.py:112-112]()` |
| `X_inner_mtype` | Developer | Internal data container format for features `[sktime/forecasting/base/_base.py:116-116]()` |

Sources: `[sktime/base/_base.py:77-101]`, `[sktime/forecasting/base/_base.py:97-124]()`

---

## Configuration Management

`BaseObject` manages runtime settings via the `_config` dictionary `[sktime/base/_base.py:103-112]()`. Configurations control execution behavior (such as warnings and parallelization backends) without changing mathematical results.

*   `warnings`: Controls whether sktime warnings are raised (`"on"` or `"off"`) `[sktime/base/_base.py:104-129]`.
*   `backend:parallel`: Specifies parallelization backends (`None`, `"loky"`, `"threading"`, `"dask"`, `"ray"`) `[sktime/base/_base.py:105-110]()`.
*   `backend:parallel:params`: Parameters passed directly to the chosen parallelization backend `[sktime/base/_base.py:111-111]()`.

Sources: `[sktime/base/_base.py:29-32]`, `[sktime/base/_base.py:103-160]()`

---

## Testing Framework Integration

Base classes enforce structural and behavioral contracts tested automatically via `QuickTester` and `BaseFixtureGenerator` `[sktime/forecasting/tests/test_all_forecasters.py:32-62]()`.

*   `get_test_params()`: Returns a list of dictionaries containing valid test parameter configurations for an estimator `[sktime/base/_base.py:38-38]()`.
*   `create_test_instance()`: Instantiates the estimator with test parameters for unit testing `[sktime/base/_base.py:39-39]()`.
*   Contract tests iterate over all registered estimators to verify interface compliance, serialization, cloning, and expected edge-case handling `[sktime/forecasting/tests/test_all_forecasters.py:62-90]()`.

Sources: `[sktime/base/_base.py:37-40]`, `[sktime/forecasting/tests/test_all_forecasters.py:62-90]()`

---

# Page: Data Types System

# Data Types System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/datatypes/_adapter/dask_to_pd.py](sktime/datatypes/_adapter/dask_to_pd.py)
- [sktime/datatypes/_adapter/tests/__init__.py](sktime/datatypes/_adapter/tests/__init__.py)
- [sktime/datatypes/_adapter/tests/test_dask_pd.py](sktime/datatypes/_adapter/tests/test_dask_pd.py)
- [sktime/datatypes/_alignment/__init__.py](sktime/datatypes/_alignment/__init__.py)
- [sktime/datatypes/_alignment/_base.py](sktime/datatypes/_alignment/_base.py)
- [sktime/datatypes/_alignment/_check.py](sktime/datatypes/_alignment/_check.py)
- [sktime/datatypes/_alignment/_examples.py](sktime/datatypes/_alignment/_examples.py)
- [sktime/datatypes/_hierarchical/__init__.py](sktime/datatypes/_hierarchical/__init__.py)
- [sktime/datatypes/_hierarchical/_base.py](sktime/datatypes/_hierarchical/_base.py)
- [sktime/datatypes/_hierarchical/_check.py](sktime/datatypes/_hierarchical/_check.py)
- [sktime/datatypes/_hierarchical/_convert.py](sktime/datatypes/_hierarchical/_convert.py)
- [sktime/datatypes/_hierarchical/_examples.py](sktime/datatypes/_hierarchical/_examples.py)
- [sktime/datatypes/_panel/__init__.py](sktime/datatypes/_panel/__init__.py)
- [sktime/datatypes/_panel/_base.py](sktime/datatypes/_panel/_base.py)
- [sktime/datatypes/_panel/_check.py](sktime/datatypes/_panel/_check.py)
- [sktime/datatypes/_panel/_convert.py](sktime/datatypes/_panel/_convert.py)
- [sktime/datatypes/_panel/_examples.py](sktime/datatypes/_panel/_examples.py)
- [sktime/datatypes/_proba/__init__.py](sktime/datatypes/_proba/__init__.py)
- [sktime/datatypes/_proba/_base.py](sktime/datatypes/_proba/_base.py)
- [sktime/datatypes/_proba/_check.py](sktime/datatypes/_proba/_check.py)
- [sktime/datatypes/_proba/_convert.py](sktime/datatypes/_proba/_convert.py)
- [sktime/datatypes/_proba/_examples.py](sktime/datatypes/_proba/_examples.py)
- [sktime/datatypes/_series/__init__.py](sktime/datatypes/_series/__init__.py)
- [sktime/datatypes/_series/_base.py](sktime/datatypes/_series/_base.py)
- [sktime/datatypes/_series/_check.py](sktime/datatypes/_series/_check.py)
- [sktime/datatypes/_series/_convert.py](sktime/datatypes/_series/_convert.py)
- [sktime/datatypes/_series/_examples.py](sktime/datatypes/_series/_examples.py)
- [sktime/datatypes/_table/__init__.py](sktime/datatypes/_table/__init__.py)
- [sktime/datatypes/_table/_base.py](sktime/datatypes/_table/_base.py)
- [sktime/datatypes/_table/_check.py](sktime/datatypes/_table/_check.py)
- [sktime/datatypes/_table/_convert.py](sktime/datatypes/_table/_convert.py)
- [sktime/datatypes/_table/_examples.py](sktime/datatypes/_table/_examples.py)

</details>



## Purpose and Scope

This document describes sktime's data type system, which provides an abstraction layer between logical scientific data types (:term:`scitypes <scitype>`) and concrete machine representations (:term:`mtypes <mtype>`). This system enables sktime to work seamlessly with multiple data formats (`pandas`, `numpy`, `dask`, `polars`, etc.) while maintaining a unified interface for time series operations.

For information about how estimators use tags to declare their data type requirements, see [Tag System](#2.3). For information about the testing framework that validates data type handling, see [Testing Framework](#2.4).

Sources: [sktime/datatypes/__init__.py:1-50](), [sktime/datatypes/_registry.py:1-50]()

---

## Scitypes and Mtypes: Core Abstraction

sktime distinguishes between:

- **Scitype** (scientific type): Abstract logical data type (e.g., "a single time series").
- **Mtype** (machine type): Concrete in-memory representation (e.g., `pd.DataFrame`, `np.ndarray`).

This separation allows algorithms to operate on abstract scitypes while the framework handles conversions between concrete mtypes transparently.

### Key Concepts

| Concept | Description | Code Entity / Example |
|---------|-------------|-----------------------|
| **Scitype** | Abstract data type category | `"Series"`, `"Panel"`, `"Hierarchical"`, `"Table"` |
| **Mtype** | Concrete format implementing a scitype | `SeriesPdDataFrame` [sktime/datatypes/_series/_check.py:57-57](), `PanelDfList` [sktime/datatypes/_panel/_check.py:84-84]() |
| **Inner Mtype** | Format an estimator's internal methods expect | Specified by `X_inner_mtype`, `y_inner_mtype` estimator tags |
| **Conversion** | Transform data between mtypes of the same scitype | `convert_to()` [sktime/datatypes/_convert.py:195-204]() |

**Diagram: Scitype-to-Code Mtype Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        L_SERIES["Single Time Series"]
        L_PANEL["Collection of Time Series"]
        L_HIER["Hierarchical Collection"]
        L_TABLE["Tabular Data"]
    end

    subgraph "Code Entity Space - Scitypes & Mtype Classes"
        SC_SERIES["ScitypeSeries<br/>sktime.datatypes._series"]
        SC_PANEL["ScitypePanel<br/>sktime.datatypes._panel"]
        SC_HIER["ScitypeHierarchical<br/>sktime.datatypes._hierarchical"]
        SC_TABLE["ScitypeTable<br/>sktime.datatypes._table"]

        M_SERIES_DF["SeriesPdDataFrame<br/>pd.DataFrame"]
        M_PANEL_LIST["PanelDfList<br/>df-list"]
        M_HIER_MI["HierarchicalPdMultiIndex<br/>pd_multiindex_hier"]
        M_TABLE_DF["TablePdDataFrame<br/>pd_DataFrame_Table"]
    end

    L_SERIES --> SC_SERIES --> M_SERIES_DF
    L_PANEL --> SC_PANEL --> M_PANEL_LIST
    L_HIER --> SC_HIER --> M_HIER_MI
    L_TABLE --> SC_TABLE --> M_TABLE_DF
```

Sources: [sktime/datatypes/_registry.py:1-150](), [sktime/datatypes/_series/_check.py:57-122](), [sktime/datatypes/_panel/_check.py:84-166]()

---

## The Four Core Scitypes

### Series Scitype

Represents a **single time series** with one or more variables observed over time.

**Supported Mtypes:**

| Mtype | Format | Univariate | Multivariate | Unequal Spacing | Missing Values |
|-------|--------|------------|--------------|-----------------|----------------|
| `pd.Series` | `pandas.Series` | ✓ | ✗ | ✓ | ✓ [sktime/datatypes/_series/_check.py:110-122]() |
| `pd.DataFrame` | `pandas.DataFrame` | ✓ | ✓ | ✓ | ✓ [sktime/datatypes/_series/_check.py:110-122]() |
| `np.ndarray` | 1D or 2D `numpy.ndarray` | ✓ | ✓ | ✗ | ✓ |
| `xr.DataArray` | `xarray.DataArray` | ✓ | ✓ | ✓ | ✓ |
| `dask_series` | `dask.dataframe.Series`/`DataFrame` | ✓ | ✓ | ✓ | ✓ |

**Structure Convention for `pd.DataFrame` (most common):**
- **Rows**: Time points (index must be monotonic) [sktime/datatypes/_series/_check.py:75-80]()
- **Columns**: Variables [sktime/datatypes/_series/_check.py:77-78]()
- **Index types**: `RangeIndex`, `DatetimeIndex`, `PeriodIndex` [sktime/datatypes/_series/_check.py:51-51]()

**Metadata Inferred by `SeriesPdDataFrame` [sktime/datatypes/_series/_check.py:57-145]():**
- `is_univariate`: Whether series has one variable [sktime/datatypes/_series/_check.py:30-30]()
- `is_equally_spaced`: Whether time index is equally spaced [sktime/datatypes/_series/_check.py:31-31]()
- `is_empty`: Whether series has no variables/observations [sktime/datatypes/_series/_check.py:32-32]()
- `has_nans`: Whether series contains NaN values [sktime/datatypes/_series/_check.py:33-33]()
- `n_features`: Number of variables [sktime/datatypes/_series/_check.py:34-34]()
- `feature_names`: Names of variables [sktime/datatypes/_series/_check.py:35-35]()

Sources: [sktime/datatypes/_series/_check.py:1-150](), [sktime/datatypes/_series/_examples.py:1-100]()

---

### Panel Scitype

Represents a **collection of time series** (panel data, multiple instances).

**Supported Mtypes:**

| Mtype | Format | Description | Unequal Length | Different Variables |
|-------|--------|-------------|----------------|---------------------|
| `df-list` | List of `pd.DataFrame` | Each list element is one instance [sktime/datatypes/_panel/_check.py:91-93]() | ✓ [sktime/datatypes/_panel/_check.py:132-132]() | ✓ [sktime/datatypes/_panel/_check.py:123-124]() |
| `numpy3D` | 3D `numpy.ndarray` | Shape: `(n_instances, n_columns, n_timepoints)` [sktime/datatypes/_panel/_convert.py:176-177]() | ✗ | ✗ |
| `pd-multiindex` | `pd.DataFrame` with `MultiIndex` | Row levels: `(instance, time)` [sktime/datatypes/_panel/_check.py:58-60]() | ✓ | ✗ |
| `nested_univ` | `pd.DataFrame` with nested cells | Cells contain `pd.Series` or `np.ndarray` [sktime/datatypes/_panel/_convert.py:84-85]() | ✓ | ✓ |

**Structure Convention for `PanelDfList` [sktime/datatypes/_panel/_check.py:84-166]():**
An object `obj: list` follows the specification iff `obj` is a list of `pandas.DataFrames` where list elements follow the `"pd.DataFrame"` mtype convention for the `"Series"` scitype [sktime/datatypes/_panel/_check.py:101-105]().

**Metadata Inferred by `PanelDfList` [sktime/datatypes/_panel/_check.py:84-166]():**
- `is_equal_length`: True iff all series in panel are of equal length [sktime/datatypes/_panel/_check.py:32-32]()
- `is_one_series`: True iff there is only one series in the panel [sktime/datatypes/_panel/_check.py:34-34]()
- `n_instances`: Number of instances in the panel [sktime/datatypes/_panel/_check.py:36-36]()

Sources: [sktime/datatypes/_panel/_check.py:1-250](), [sktime/datatypes/_panel/_examples.py:1-150](), [sktime/datatypes/_panel/_convert.py:43-54]()

---

### Hierarchical Scitype

Represents **hierarchical or nested collections** of time series with multiple grouping levels.

**Supported Mtypes:**

| Mtype | Format | Description |
|-------|--------|-------------|
| `pd_multiindex_hier` | `pd.DataFrame` with 3+ level `MultiIndex` | Row levels: `(hierarchy_1, ..., hierarchy_n, time)` [sktime/datatypes/_hierarchical/_check.py:82-85]() |
| `dask_hierarchical` | Dask DataFrame with multiindex convention | Distributed hierarchical data [sktime/datatypes/_hierarchical/_examples.py:91-97]() |

**Metadata Inferred by `HierarchicalPdMultiIndex` [sktime/datatypes/_hierarchical/_check.py:65-154]():**
- `n_panels`: Number of flat panels in the hierarchical panel [sktime/datatypes/_hierarchical/_check.py:38-38]()
- `is_one_panel`: True iff there is only one flat panel in the hierarchical collection [sktime/datatypes/_hierarchical/_check.py:35-35]()

Sources: [sktime/datatypes/_hierarchical/_check.py:1-200](), [sktime/datatypes/_hierarchical/_examples.py:1-100]()

---

### Table Scitype

Represents **tabular data** without time dimension (e.g., features for classification).

**Supported Mtypes:**

| Mtype | Format | Description |
|-------|--------|-------------|
| `pd_DataFrame_Table` | `pd.DataFrame` | Rows = instances, Columns = features [sktime/datatypes/_table/_check.py:53-55]() |
| `pd_Series_Table` | `pd.Series` | Rows = instances, single feature [sktime/datatypes/_table/_check.py:175-177]() |
| `numpy2D` | 2D `numpy.ndarray` | Shape: `(n_instances, n_features)` |

**Metadata Inferred by `TablePdDataFrame` [sktime/datatypes/_table/_check.py:47-166]():**
- `n_instances`: Number of rows [sktime/datatypes/_table/_check.py:32-32]()
- `n_features`: Number of columns [sktime/datatypes/_table/_check.py:33-33]()
- `feature_names`: Column names [sktime/datatypes/_table/_check.py:34-34]()

Sources: [sktime/datatypes/_table/_check.py:1-200](), [sktime/datatypes/_table/_examples.py:1-100]()

---

## Type Checking and Validation System

The type checking system validates data conformance and infers metadata via concrete checker classes inheriting from scitype base classes.

**Diagram: Type Validation Execution Flow**

```mermaid
graph TB
    INPUT["Input Object obj"] --> CHECK_CALL["check_is_mtype(obj, mtype, return_metadata=True)"]
    
    CHECK_CALL --> LOOKUP["Lookup mtype class in check registry"]
    
    LOOKUP --> CLASS_CHECK["ScitypeSeries._check() or PanelDfList._check()"]
    
    CLASS_CHECK --> COND{"Is valid?"}
    
    COND -->|Yes| RET_VALID["Return (True, None, metadata)"]
    COND -->|No| RET_INVALID["Return (False, msg, None)"]
```

### Core Functions

- `check_is_mtype(obj, mtype, scitype=None, return_metadata=False)`: Validates whether an object conforms to a specific mtype specification [sktime/datatypes/_check.py:122-129]().

```python
# Example usage
valid, msg, metadata = check_is_mtype(
    obj=my_data,
    mtype="pd.DataFrame",
    scitype="Series",
    return_metadata=True
)
```

Sources: [sktime/datatypes/_check.py:122-250](), [sktime/datatypes/_series/_check.py:57-145]()

---

## Type Conversion System

The conversion system transforms data between different mtypes of the same scitype using registered conversion maps.

**Diagram: Conversion Execution Flow**

```mermaid
graph TB
    CONVERT_CALL["convert_to(obj, to_type, as_scitype)"] --> INFER["mtype(obj) determines from_type"]
    
    INFER --> LOOKUP["Query convert_dict[(from_type, to_type, as_scitype)]"]
    
    LOOKUP --> EXECUTE["Execute conversion function (e.g. convert_UvS_to_MvS_as_Series)"]
    
    EXECUTE --> RESULT["Return converted object in to_type format"]
```

### Core Functions

- `convert_to(obj, to_type, as_scitype, store=None)`: Converts an object to a target mtype, automatically inferring the source mtype [sktime/datatypes/_convert.py:195-204]().
- `convert(obj, from_type, to_type, as_scitype, store=None)`: Converts an object when the source mtype is explicitly known [sktime/datatypes/_convert.py:89-97]().

### Conversion Registry

Converters are registered in `convert_dict` dictionaries within each scitype module [sktime/datatypes/_series/_convert.py:55-66](), [sktime/datatypes/_panel/_convert.py:62-71]().

**Example Conversions:**

| From | To | Scitype | Function |
|------|-----|---------|-------------|
| `pd.Series` | `pd.DataFrame` | Series | `convert_UvS_to_MvS_as_Series` [sktime/datatypes/_series/_convert.py:69-90]() |
| `pd.DataFrame` | `np.ndarray` | Series | `convert_MvS_to_np_as_Series` [sktime/datatypes/_series/_convert.py:119-132]() |
| `numpy3D` | `numpyflat` | Panel | `from_3d_numpy_to_2d_array_adp` [sktime/datatypes/_panel/_convert.py:194-198]() |

Sources: [sktime/datatypes/_convert.py:1-250](), [sktime/datatypes/_series/_convert.py:55-203](), [sktime/datatypes/_panel/_convert.py:62-200]()

---

## Testing and Examples

The system includes fixture generation in `sktime/datatypes/_examples.py` and scitype-specific example modules. Examples are grouped by `index` (content-wise same) and `mtype` (representation format) [sktime/datatypes/_panel/_examples.py:7-12](), serving as test fixtures for checkers and converters.

Sources: [sktime/datatypes/_panel/_examples.py:1-200](), [sktime/datatypes/_series/_examples.py:1-150]()

---

# Page: Tag System

# Tag System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [docs/source/api_reference/forecasting.rst](docs/source/api_reference/forecasting.rst)
- [docs/source/api_reference/tags.rst](docs/source/api_reference/tags.rst)
- [docs/source/api_reference/transformations.rst](docs/source/api_reference/transformations.rst)
- [sktime/_nopytest_tests.py](sktime/_nopytest_tests.py)
- [sktime/forecasting/compose/__init__.py](sktime/forecasting/compose/__init__.py)
- [sktime/libs/README.md](sktime/libs/README.md)
- [sktime/registry/__init__.py](sktime/registry/__init__.py)
- [sktime/registry/_base_classes.py](sktime/registry/_base_classes.py)
- [sktime/registry/_config.py](sktime/registry/_config.py)
- [sktime/registry/_craft.py](sktime/registry/_craft.py)
- [sktime/registry/_lookup.py](sktime/registry/_lookup.py)
- [sktime/registry/_lookup_sklearn.py](sktime/registry/_lookup_sklearn.py)
- [sktime/registry/_scitype.py](sktime/registry/_scitype.py)
- [sktime/registry/_tags.py](sktime/registry/_tags.py)
- [sktime/registry/tests/test_craft.py](sktime/registry/tests/test_craft.py)
- [sktime/registry/tests/test_lookup.py](sktime/registry/tests/test_lookup.py)
- [sktime/registry/tests/test_scitype.py](sktime/registry/tests/test_scitype.py)
- [sktime/registry/tests/test_tags.py](sktime/registry/tests/test_tags.py)
- [sktime/tests/_config.py](sktime/tests/_config.py)
- [sktime/tests/test_all_estimators.py](sktime/tests/test_all_estimators.py)
- [sktime/utils/_testing/estimator_checks.py](sktime/utils/_testing/estimator_checks.py)
- [sktime/utils/sklearn/__init__.py](sktime/utils/sklearn/__init__.py)
- [sktime/utils/sklearn/_adapt_df.py](sktime/utils/sklearn/_adapt_df.py)
- [sktime/utils/sklearn/_scitype.py](sktime/utils/sklearn/_scitype.py)
- [sktime/utils/sklearn/tests/__init__.py](sktime/utils/sklearn/tests/__init__.py)

</details>



## Purpose and Scope

The tag system is `sktime`'s metadata framework for describing estimator capabilities, properties, and requirements. Every estimator class and instance in `sktime` inherits from `BaseObject` [sktime/base/_base.py:77-100]() and possesses a set of tags stored in a dictionary that control its behavior, data conversion preferences, soft dependencies, and enable programmatic filtering.

This page documents the tag structure, inheritance logic, registration via `_BaseTag` [sktime/registry/_tags.py:50-61](), inspection utilities, and how tags drive registries, pipelines, and test suites.

Sources: [sktime/base/_base.py:77-100](), [sktime/registry/_tags.py:50-61]()

---

## Tag Architecture

### Tag Storage and Inheritance

Tags are defined as key-value pairs in the `_tags` class attribute across the estimator hierarchy. The `skbase` underlying library handles tag inheritance, allowing child classes to override parent tags while retaining unset inherited defaults.

Natural language descriptions of estimator capabilities are tied directly to code-level methods and class hierarchies.

Title: Tag Resolution and Inheritance Flow
```mermaid
graph TB
    BaseObject["BaseObject (sktime.base._base:77-100)"]
    BaseEstimator["BaseEstimator (sktime.base._base:176-180)"]
    BaseForecaster["BaseForecaster (sktime.forecasting.base._base:86-123)"]
    NaiveForecaster["NaiveForecaster (sktime.forecasting.naive:1-50)"]
    
    BaseObject --> BaseEstimator
    BaseEstimator --> BaseForecaster
    BaseForecaster --> NaiveForecaster
    
    subgraph "Tag_Resolution_Mechanism"
        Query["get_tag('capability:pred_int')"] --> SearchChild["Search NaiveForecaster._tags"]
        SearchChild --> SearchParent["Search BaseForecaster._tags"]
        SearchParent --> SearchGrandparent["Search BaseEstimator._tags"]
        SearchGrandparent --> SearchRoot["Search BaseObject._tags"]
        SearchRoot --> Default["Return default fallback value"]
    end
```
Sources: [sktime/base/_base.py:77-180](), [sktime/forecasting/base/_base.py:86-123](), [sktime/registry/_tags.py:50-61]()

### Tag Definition and Registry Structure

Tags are formally documented and validated through subclasses of `_BaseTag` [sktime/registry/_tags.py:50-61](). The registry module exports `ESTIMATOR_TAG_REGISTER`, `ESTIMATOR_TAG_TABLE`, and `ESTIMATOR_TAG_LIST` [sktime/registry/_tags.py:9-35]() to list valid tags.

Title: Tag Registry and Validation Architecture
```mermaid
graph LR
    _BaseTag["_BaseTag (sktime.registry._tags:50-61)"]
    object_type["object_type (sktime.registry._tags:67-102)"]
    maintainers["maintainers (sktime.registry._tags:110-149)"]
    authors["authors (sktime.registry._tags:152-190)"]
    check_tag_is_valid["check_tag_is_valid (sktime.registry._tags:38-39)"]
    ESTIMATOR_TAG_REGISTER["ESTIMATOR_TAG_REGISTER (sktime.registry._tags:9-26)"]
    
    _BaseTag --> object_type
    _BaseTag --> maintainers
    _BaseTag --> authors
    object_type --> ESTIMATOR_TAG_REGISTER
    maintainers --> ESTIMATOR_TAG_REGISTER
    authors --> ESTIMATOR_TAG_REGISTER
    ESTIMATOR_TAG_REGISTER --> check_tag_is_valid
```
Sources: [sktime/registry/_tags.py:9-61](), [sktime/registry/_tags.py:67-190]()

---

## Tag Categories

### Packaging and Metadata Tags

General tags apply to all objects in `sktime` and are used for packaging, attribution, and version compatibility.

| Tag Name | Value Type | Description | Cited Code Entity |
|----------|------------|-------------|-------------------|
| `object_type` | `str` or `list[str]` | Scientific type of the object | [sktime/registry/_tags.py:67-102]() |
| `maintainers` | `list[str]` | GitHub handles of current maintainers | [sktime/registry/_tags.py:110-149]() |
| `authors` | `list[str]` | GitHub handles of authors | [sktime/registry/_tags.py:152-190]() |
| `python_version` | `str` | Required Python version specifier | [sktime/registry/_tags.py:193-214]() |
| `python_dependencies` | `str` or `list[str]` | Required third-party dependencies | [sktime/registry/_tags.py:217-237]() |

Sources: [sktime/registry/_tags.py:67-237]()

### Capability Tags

Capability tags indicate whether an estimator supports specific statistical or structural properties, such as handling exogenous variables (`capability:exogenous`), missing values (`capability:missing_values`), or generating probabilistic forecasts/intervals (`capability:pred_int`) [sktime/forecasting/base/_base.py:97-123]().

Sources: [sktime/forecasting/base/_base.py:97-123]()

### Data Type Tags (Inner Mtype)

Data type tags control automatic internal data conversions. For example, `y_inner_mtype` and `X_inner_mtype` specify what internal format (e.g., `pd.Series`, `pd.DataFrame`, `np.ndarray`) the estimator's `_fit` and `_predict` methods expect [sktime/forecasting/base/_base.py:114-115]().

Sources: [sktime/forecasting/base/_base.py:114-115]()

---

## Tag Inspection and Modification

Estimators inherit several runtime tag inspection and modification methods from `BaseObject` [sktime/base/_base.py:77-100]():

- `get_tags()`: Returns a `dict` of all instantiated or class-level tags.
- `get_tag(tag_name, tag_value_default=None)`: Retrieves the value of a single tag.
- `get_class_tags()`: Retrieves static class-level tags without instantiation.
- `set_tags(**tag_dict)`: Mutates or sets tag values on an estimator instance dynamically.

Sources: [sktime/base/_base.py:77-100]()

---

## Tag Usage in the Framework

### Registry and Discovery

The `all_estimators` utility leverages `filter_tags` to query and retrieve estimators matching specific criteria [sktime/registry/_lookup.py:35-100]().

```python
from sktime.registry import all_estimators

# Retrieve all forecasters supporting exogenous features and missing values
forecasters = all_estimators(
    estimator_types="forecaster",
    filter_tags={
        "capability:exogenous": True,
        "capability:missing_values": True,
    },
)
```
Sources: [sktime/registry/_lookup.py:35-100]()

### Soft Dependency Management

The `python_dependencies` tag is checked via soft dependency utilities during instantiation or method execution, preventing runtime errors by gracefully handling missing optional packages [sktime/tests/_config.py:46-61]().

Sources: [sktime/tests/_config.py:46-61]()

### Pipeline Composition

Composition objects like `TransformedTargetForecaster` check specific tags (e.g., `skip_inverse_transform`) to determine data routing and transformation inversion behavior during prediction [docs/source/api_reference/forecasting.rst:46-55]().

Sources: [docs/source/api_reference/forecasting.rst:46-55]()

### Test Framework Integration

The testing architecture defined in `test_all_estimators.py` reads estimator tags to determine which tests apply, skip incompatible scenarios, or filter fixtures based on capabilities [sktime/tests/test_all_estimators.py:103-175]().

Sources: [sktime/tests/test_all_estimators.py:103-175]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [docs/source/api_reference/forecasting.rst](docs/source/api_reference/forecasting.rst)
- [docs/source/api_reference/tags.rst](docs/source/api_reference/tags.rst)
- [docs/source/api_reference/transformations.rst](docs/source/api_reference/transformations.rst)
- [docs/source/developer_guide/add_estimators.rst](docs/source/developer_guide/add_estimators.rst)
- [docs/source/developer_guide/testing_framework.rst](docs/source/developer_guide/testing_framework.rst)
- [examples/03_transformers.ipynb](examples/03_transformers.ipynb)
- [examples/03a_transformers_cheat_sheet.ipynb](examples/03a_transformers_cheat_sheet.ipynb)
- [examples/03b_forecasting_transformers_pipelines_tuning.ipynb](examples/03b_forecasting_transformers_pipelines_tuning.ipynb)
- [sktime/alignment/tests/test_all_aligners.py](sktime/alignment/tests/test_all_aligners.py)
- [sktime/base/adapters/__init__.py](sktime/base/adapters/__init__.py)
- [sktime/base/adapters/_pyts.py](sktime/base/adapters/_pyts.py)
- [sktime/base/adapters/_tslearn.py](sktime/base/adapters/_tslearn.py)
- [sktime/classification/dictionary_based/_boss_pyts.py](sktime/classification/dictionary_based/_boss_pyts.py)
- [sktime/classification/distance_based/_time_series_neighbors_pyts.py](sktime/classification/distance_based/_time_series_neighbors_pyts.py)
- [sktime/classification/early_classification/tests/test_all_early_classifiers.py](sktime/classification/early_classification/tests/test_all_early_classifiers.py)
- [sktime/classification/shapelet_based/_learning_pyts.py](sktime/classification/shapelet_based/_learning_pyts.py)
- [sktime/clustering/tests/test_all_clusterers.py](sktime/clustering/tests/test_all_clusterers.py)
- [sktime/datasets/tests/test_all_classification_datasets.py](sktime/datasets/tests/test_all_classification_datasets.py)
- [sktime/datasets/tests/test_all_datasets.py](sktime/datasets/tests/test_all_datasets.py)
- [sktime/datasets/tests/test_all_forecasting_datasets.py](sktime/datasets/tests/test_all_forecasting_datasets.py)
- [sktime/datasets/tests/test_all_regression_datasets.py](sktime/datasets/tests/test_all_regression_datasets.py)
- [sktime/datatypes/tests/test_convert_bugfixes.py](sktime/datatypes/tests/test_convert_bugfixes.py)
- [sktime/forecasting/compose/__init__.py](sktime/forecasting/compose/__init__.py)
- [sktime/libs/README.md](sktime/libs/README.md)
- [sktime/registry/_tags.py](sktime/registry/_tags.py)
- [sktime/tests/_config.py](sktime/tests/_config.py)
- [sktime/tests/test_all_estimators.py](sktime/tests/test_all_estimators.py)
- [sktime/tests/test_class_register.py](sktime/tests/test_class_register.py)
- [sktime/tests/test_switch.py](sktime/tests/test_switch.py)
- [sktime/tests/tests/__init__.py](sktime/tests/tests/__init__.py)
- [sktime/tests/tests/test_test_utils.py](sktime/tests/tests/test_test_utils.py)
- [sktime/transformations/rocket/_rocket_pyts.py](sktime/transformations/rocket/_rocket_pyts.py)
- [sktime/transformations/shapelet_transform/_shapelet_transform_pyts.py](sktime/transformations/shapelet_transform/_shapelet_transform_pyts.py)
- [sktime/utils/_testing/estimator_checks.py](sktime/utils/_testing/estimator_checks.py)
- [sktime/utils/estimator_checks.py](sktime/utils/estimator_checks.py)
- [sktime/utils/estimators/__init__.py](sktime/utils/estimators/__init__.py)
- [sktime/utils/estimators/_forecasters.py](sktime/utils/estimators/_forecasters.py)
- [sktime/utils/estimators/dispatch.py](sktime/utils/estimators/dispatch.py)
- [sktime/utils/estimators/tests/test_forecasters.py](sktime/utils/estimators/tests/test_forecasters.py)
- [sktime/utils/git_diff.py](sktime/utils/git_diff.py)
- [sktime/utils/tests/test_check_estimator.py](sktime/utils/tests/test_check_estimator.py)

</details>



## Purpose and Scope

This page documents `sktime`'s testing framework, which validates that all estimators conform to the base estimator interface contracts and behave correctly. The testing framework automatically discovers estimators, generates test fixtures, checks change-detection switches, and runs comprehensive compliance suites across diverse time-series data scenarios.

For information about the base estimator interfaces being tested, see [BaseObject and BaseEstimator](#2.1). For details on the tag system used for test configuration and capability queries, see [Tag System](#2.3).

---

## Architecture Overview

The testing framework is built around four core pillars:
1. **Automated estimator discovery** via the registry.
2. **Change-detection test switching** via `run_test_for_class()` to skip unchanged modules in pull requests [sktime/tests/test_switch.py:15-108]().
3. **Dynamic fixture generation** that parametrizes estimator classes, instances, and validation scenarios [sktime/tests/test_all_estimators.py:137-175]().
4. **Contract validation** ensuring estimators implement required methods and obey state-invariance rules [sktime/utils/_testing/estimator_checks.py:22-69]().

### System Mapping: Natural Language to Code Entities

The following diagram links testing concepts to concrete code entities in the `sktime` repository.

"TestingSystemMapping"
```mermaid
graph TB
    subgraph "Test Discovery & Config Space"
        REGISTRY["all_estimators()"]
        CONFIG["sktime/tests/_config.py"]
        SWITCH["sktime/tests/test_switch.py::run_test_for_class()"]
    end
    
    subgraph "Fixture Generation Space"
        FIXTURE_GEN["sktime/tests/test_all_estimators.py::BaseFixtureGenerator"]
        SCENARIO_GET["sktime/utils/_testing/scenarios_getter.py::retrieve_scenarios()"]
    end
    
    subgraph "Execution & Validation Space"
        TEST_ALL["sktime/tests/test_all_estimators.py"]
        CHECK_EST["sktime/utils/estimator_checks.py::check_estimator()"]
        EST_CHECKS["sktime/utils/_testing/estimator_checks.py"]
    end
    
    REGISTRY --> FIXTURE_GEN
    CONFIG --> SWITCH
    SWITCH --> TEST_ALL
    FIXTURE_GEN --> TEST_ALL
    SCENARIO_GET --> TEST_ALL
    CHECK_EST --> EST_CHECKS
    TEST_ALL --> EST_CHECKS
```
Sources: [sktime/tests/test_all_estimators.py:103-175](), [sktime/tests/_config.py:1-44](), [sktime/tests/test_switch.py:15-164](), [sktime/utils/estimator_checks.py:7-175]()

---

## Test Configuration System and Change-Detection Switch

The configuration system (`sktime/tests/_config.py`) and test switch utility (`sktime/tests/test_switch.py`) manage when and how tests execute, balancing thorough test coverage with CI speed.

### Configuration Variables

| Configuration Variable | File Location | Purpose |
| :--- | :--- | :--- |
| `EXCLUDED_TESTS` | [sktime/tests/_config.py:35-35]() | Maps estimator names to lists of tests to exclude. |
| `EXCLUDED_TESTS_BY_TEST` | [sktime/tests/_config.py:40-43]() | Maps test names to lists of estimators exempt from that test. |
| `MATRIXDESIGN` | [sktime/tests/_config.py:22-22]() | Boolean flag to subsample estimators across the OS/Python matrix [sktime/tests/_config.py:20-22](). |
| `ONLY_CHANGED_MODULES` | [sktime/tests/_config.py:26-26]() | Boolean flag to test only estimators from modules modified relative to main [sktime/tests/_config.py:24-26](). |
| `ONLY_VM_ESTIMATORS` | [sktime/tests/_config.py:30-30]() | Boolean flag to isolate estimators requiring dedicated Virtual Machines [sktime/tests/_config.py:28-30](). |

### The Change-Detection Test Switch (`run_test_for_class`)

When `ONLY_CHANGED_MODULES` is active, `run_test_for_class()` inspects git diffs and dependency graphs to decide whether an estimator class should execute its test suite [sktime/tests/test_switch.py:15-108]().

"ChangeDetectionFlow"
```mermaid
graph TD
    Start["run_test_for_class(cls)"] --> CheckSkipTag{"tests:skip_all tag True?"}
    CheckSkipTag -- Yes --> Skip["Return False ('False_exclude_list')"]
    CheckSkipTag -- No --> CheckDeps{"Soft dependencies present?"}
    CheckDeps -- No --> SkipDeps["Return False ('False_required_deps_missing')"]
    CheckDeps -- Yes --> CheckMode{"ONLY_CHANGED_MODULES = False?"}
    CheckMode -- Yes --> RunAlways["Return True ('True_run_always')"]
    CheckMode -- No --> CheckConditions{"Any conditions 2-7 met?"}
    CheckConditions -- Yes --> RunTest["Return True (Run Reason)"]
    CheckConditions -- No --> SkipNoChange["Return False ('False_no_change')"]
```

The seven conditions evaluated under change detection include:
1. **Dependency check**: Prerequisite soft dependencies must be present [sktime/tests/test_switch.py:20-21]().
2. **Class module change**: The module containing the class (or parent classes) has changed [sktime/tests/test_switch.py:28-34]().
3. **Test module change**: Test classes covering the object have changed [sktime/tests/test_switch.py:36-39]().
4. **Pyproject dependency change**: Requirements in `pyproject.toml` changed [sktime/tests/test_switch.py:41-45]().
5. **Framework module change**: Core framework modules (`datatypes`, `tests`, `utils`) changed [sktime/tests/test_switch.py:47-51]().
6. **Library tag change**: Modules listed in class tag `tests:libs` changed [sktime/tests/test_switch.py:53-56]().
7. **Specific test change**: Modules listed in class tag `tests:specific` changed [sktime/tests/test_switch.py:58-61]().

Sources: [sktime/tests/_config.py:1-95](), [sktime/tests/test_switch.py:15-164]()

---

## Fixture Generation and Parametrization

Test parametrization relies on `BaseFixtureGenerator` in `sktime/tests/test_all_estimators.py`, which integrates with `scikit-base` to generate test arguments [sktime/tests/test_all_estimators.py:137-175]().

### Fixture Sequence
The `fixture_sequence` property dictates order of parametrization:
1. `object_class`: Estimator classes matching scitype filters and excluding `tests:skip_all` [sktime/tests/test_all_estimators.py:166-167]().
2. `object_instance`: Instances generated via `create_test_instance()` [sktime/tests/test_all_estimators.py:168-170]().
3. `scenario`: Test scenario objects retrieved via `retrieve_scenarios()` [sktime/tests/test_all_estimators.py:171-173]().
4. `method_nsc`: Non-state-changing methods (`predict`, `transform`, etc.) [sktime/tests/test_all_estimators.py:174-175]().

Sources: [sktime/tests/test_all_estimators.py:103-175]()

---

## Estimator Contracts and Checks

Estimators must conform to strict behavioral and structural contracts verified by `_list_required_methods()` and `_has_capability()` [sktime/utils/_testing/estimator_checks.py:22-212]().

### Required Methods by Scitype

| Base Class / Scitype | Required Methods |
| :--- | :--- |
| `BaseObject` | `set_params`, `get_params` [sktime/utils/_testing/estimator_checks.py:25-25]() |
| `BaseEstimator` | `fit`, `check_is_fitted`, `is_fitted` (property) [sktime/utils/_testing/estimator_checks.py:28-31]() |
| `forecaster`, `regressor`, `clusterer` | `fit`, `check_is_fitted`, `predict` [sktime/utils/_testing/estimator_checks.py:34-38](), [sktime/utils/_testing/estimator_checks.py:54-55]() |
| `transformer` | `fit`, `check_is_fitted`, `transform` [sktime/utils/_testing/estimator_checks.py:40-44](), [sktime/utils/_testing/estimator_checks.py:57-58]() |
| `aligner` | `get_alignment`, `get_alignment_loc`, `get_aligned`, `get_distance`, `get_distance_matrix` [sktime/utils/_testing/estimator_checks.py:60-67]() |

### State Invariance of Non-State-Changing Methods
Methods such as `predict`, `predict_proba`, `transform`, and `get_fitted_params` are designated as non-state-changing (`NON_STATE_CHANGING_METHODS`) [sktime/tests/_config.py:81-95](). The testing framework verifies that executing these methods does not alter fitted internal parameters or hyper-parameters.

Sources: [sktime/utils/_testing/estimator_checks.py:22-212](), [sktime/tests/_config.py:81-95]()

---

## Summary of Testing Infrastructure

| Utility / Class | Code Location | Role |
| :--- | :--- | :--- |
| `test_all_estimators.py` | [sktime/tests/test_all_estimators.py:1-175]() | Pytest test suite class running compliance checks across all registered estimators. |
| `check_estimator` | [sktime/utils/estimator_checks.py:7-129]() | Developer helper function to run the full conformance suite on a single estimator class or instance. |
| `run_test_for_class` | [sktime/tests/test_switch.py:15-108]() | Change-detection switch filtering test runs based on git diffs and module changes. |
| `_has_capability` | [sktime/utils/_testing/estimator_checks.py:175-212]() | Inspects tags and attributes to determine if an estimator supports methods like `inverse_transform` or probabilistic forecasting. |

Sources: [sktime/tests/test_all_estimators.py:1-175](), [sktime/utils/estimator_checks.py:7-129](), [sktime/tests/test_switch.py:15-108](), [sktime/utils/_testing/estimator_checks.py:175-212]()

---

# Page: Forecasting

# Forecasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/base/_base.py](sktime/base/_base.py)
- [sktime/base/tests/test_base.py](sktime/base/tests/test_base.py)
- [sktime/base/tests/test_base_sktime.py](sktime/base/tests/test_base_sktime.py)
- [sktime/forecasting/base/_base.py](sktime/forecasting/base/_base.py)
- [sktime/forecasting/compose/_multiplexer.py](sktime/forecasting/compose/_multiplexer.py)
- [sktime/forecasting/compose/_pipeline.py](sktime/forecasting/compose/_pipeline.py)
- [sktime/forecasting/compose/tests/test_multiplex.py](sktime/forecasting/compose/tests/test_multiplex.py)
- [sktime/forecasting/compose/tests/test_pipeline.py](sktime/forecasting/compose/tests/test_pipeline.py)
- [sktime/forecasting/tests/test_all_forecasters.py](sktime/forecasting/tests/test_all_forecasters.py)
- [sktime/utils/_testing/forecasting.py](sktime/utils/_testing/forecasting.py)

</details>



This page provides an overview of forecasting capabilities in `sktime`, including the `BaseForecaster` interface, composition strategies, and links to child pages covering specific subsystems. For detailed documentation on specific aspects, see the sub-pages: [BaseForecaster](#3.1), [Forecasting Pipelines](#3.2), [Reduction Approaches](#3.3), [Ensemble Forecasting](#3.4), [Model Evaluation and Tuning](#3.5), [Naive and Baseline Forecasters](#3.6), [Performance Metrics](#3.7), [Statistical and External Library Adapters](#3.8), [Foundation Models and Deep Learning Forecasters](#3.9), and [Probabilistic Wrappers and Hierarchical Forecasting](#3.10).

## Purpose and Scope

Forecasting in `sktime` refers to the task of predicting future values of a time series given historical observations. All forecasters in `sktime` implement a unified interface defined by `BaseForecaster`, which extends the `BaseEstimator` class with forecasting-specific methods [sktime/forecasting/base/_base.py:86-93]().

The forecasting module supports:
- Univariate and multivariate time series forecasting [sktime/forecasting/base/_base.py:107]().
- Exogenous variables (`X`) integration [sktime/forecasting/base/_base.py:108]().
- Probabilistic forecasting (prediction intervals, quantiles, distributions) [sktime/forecasting/base/_base.py:18-21]().
- Composition, reduction, ensembles, evaluation, tuning, and external library integration.

Sources: [sktime/forecasting/base/_base.py:1-93]()

## Forecasting Architecture

The following diagram illustrates the mapping between natural language concepts and code entities in `sktime`'s forecasting framework:

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Base["Base Forecaster Interface"]
        NL_Pipeline["Pipelines & Transforms"]
        NL_Reduction["Reduction Strategies"]
        NL_Ensemble["Ensembles"]
        NL_Evaluation["Evaluation & Tuning"]
        NL_Baselines["Baseline Models"]
        NL_Metrics["Performance Metrics"]
        NL_Adapters["External Adapters"]
        NL_Foundations["Foundation Models"]
        NL_Probabilistic["Probabilistic Wrappers"]
    end

    subgraph "Code Entity Space"
        CE_Base["BaseForecaster<br/>(forecasting/base/_base.py)"]
        CE_FH["ForecastingHorizon<br/>(forecasting/base/_fh.py)"]
        CE_Pipeline["ForecastingPipeline, TransformedTargetForecaster<br/>(forecasting/compose/_pipeline.py)"]
        CE_Reduce["make_reduction<br/>(forecasting/compose/_reduce.py)"]
        CE_Ensemble["EnsembleForecaster, MultiplexForecaster<br/>(forecasting/compose/_ensemble.py, _multiplexer.py)"]
        CE_Eval["evaluate()<br/>(forecasting/model_evaluation/_evaluate.py)"]
        CE_Naive["NaiveForecaster<br/>(forecasting/naive.py)"]
        CE_Adapter["StatsForecastAdapter, PytorchForecastingNBeats<br/>(forecasting/statsforecast.py)"]
    end

    NL_Base --> CE_Base
    NL_Base --> CE_FH
    NL_Pipeline --> CE_Pipeline
    NL_Reduction --> CE_Reduce
    NL_Ensemble --> CE_Ensemble
    NL_Evaluation --> CE_Eval
    NL_Baselines --> CE_Naive
    NL_Adapters --> CE_Adapter
```
Title: Forecasting Architecture: Natural Language to Code Entity Mapping

Sources: [sktime/forecasting/base/_base.py:86-93](), [sktime/forecasting/compose/_pipeline.py:4-19](), [sktime/forecasting/compose/_multiplexer.py:14-22]()

## Subsystem Overviews and Child Pages

### 3.1. BaseForecaster
The `BaseForecaster` class defines the foundational interface for all forecasters, including `fit`, `predict`, `update`, `predict_quantiles`, `predict_interval`, and `predict_proba` [sktime/forecasting/base/_base.py:7-21](). It manages parameter configuration, tags, and streaming/delegation wrappers. For details, see [BaseForecaster](#3.1).
Sources: [sktime/forecasting/base/_base.py:1-93]()

### 3.2. Forecasting Pipelines
Pipelines enable chaining transformations with forecasters. `ForecastingPipeline` handles exogenous variable transformations (`X`), while `TransformedTargetForecaster` handles target transformations (`y`) with automatic inverse-transformation of predictions [sktime/forecasting/compose/_pipeline.py:4]() [sktime/forecasting/compose/tests/test_pipeline.py:56-81](). Generic graph pipelines and dunder compositions (such as `|` via `MultiplexForecaster`) are also supported [sktime/forecasting/compose/tests/test_multiplex.py:107-143](). For details, see [Forecasting Pipelines](#3.2).
Sources: [sktime/forecasting/compose/_pipeline.py:1-19](), [sktime/forecasting/compose/_multiplexer.py:14-22]()

### 3.3. Reduction Approaches
Reduction strategies convert time series forecasting into tabular regression problems using sliding windows. Supported strategies include direct, recursive, multioutput, and dirrec, along with local vs global pooling and skforecast/var reduction wrappers. For details, see [Reduction Approaches](#3.3).
Sources: [sktime/forecasting/compose/_pipeline.py:21-25]()

### 3.4. Ensemble Forecasting
Ensemble forecasters combine multiple model predictions. Key classes include `EnsembleForecaster`, `AutoEnsembleForecaster`, `StackingForecaster`, `ColumnEnsembleForecaster`, and `MultiplexForecaster` for selecting among different model classes (often used in auto-ML pipelines with grid search) [sktime/forecasting/compose/_multiplexer.py:14-32](). For details, see [Ensemble Forecasting](#3.4).
Sources: [sktime/forecasting/compose/_multiplexer.py:1-22]()

### 3.5. Model Evaluation and Tuning
Model evaluation provides robust time series cross-validation via `evaluate()`, supporting sliding and expanding windows, global evaluation mode, and hyperparameter tuning using grid, random, or Optuna search. For details, see [Model Evaluation and Tuning](#3.5).
Sources: [sktime/forecasting/model_selection/]()

### 3.6. Naive and Baseline Forecasters
Simple baseline models such as `NaiveForecaster`, polynomial trend forecasters, Croston, and Theta models provide reference points for benchmarking advanced algorithms [sktime/forecasting/compose/tests/test_pipeline.py:25-27](). For details, see [Naive and Baseline Forecasters](#3.6).
Sources: [sktime/forecasting/naive.py]()

### 3.7. Performance Metrics
Evaluation metrics quantify forecasting accuracy, including point metrics (MAE, MASE, MAPE), probabilistic metrics (PinballLoss, Coverage), distributional metrics (CRPS), and detection metrics. For details, see [Performance Metrics](#3.7).
Sources: [sktime/performance_metrics/forecasting/]()

### 3.8. Statistical and External Library Adapters
`sktime` provides seamless adapters for prominent external forecasting libraries, including statsmodels (ARIMA, ETS, VAR, VECM), pmdarima, Prophet, TBATS, statsforecast, NeuralForecast, darts, autots, and pytorch-forecasting [sktime/forecasting/compose/tests/test_pipeline.py:26](). For details, see [Statistical and External Library Adapters](#3.8).
Sources: [sktime/forecasting/pytorchforecasting.py]()

### 3.9. Foundation Models and Deep Learning Forecasters
Pre-trained and deep learning forecasters integrate cutting-edge architectures such as Chronos, TimesFM, TinyTimeMixer, Moirai, LagLlama, PatchTST, Flowstate, and vendor forks supporting them. For details, see [Foundation Models and Deep Learning Forecasters](#3.9).
Sources: [sktime/forecasting/foundation/]()

### 3.10. Probabilistic Wrappers and Hierarchical Forecasting
Probabilistic wrappers (e.g., ConformalIntervals, EnbPI, residual squaring) and hierarchical reconciliation methods handle grouped and hierarchical time series structures. For details, see [Probabilistic Wrappers and Hierarchical Forecasting](#3.10).
Sources: [sktime/forecasting/hierarchical/]()

## Data Flow and Execution Architecture

```mermaid
graph LR
    subgraph "Input Space"
        y["y (Target Series)"]
        X["X (Exogenous)"]
        fh["ForecastingHorizon"]
    end

    subgraph "Execution Pipeline"
        Base["BaseForecaster._fit() / _predict()"]
        Pipe["TransformedTargetForecaster / ForecastingPipeline"]
        Model["Concrete Forecaster / Adapter"]
    end

    subgraph "Output Space"
        Pred["Point Forecast (pd.Series / pd.DataFrame)"]
        Prob["Probabilistic Forecast (Quantiles / Intervals)"]
    end

    y --> Base
    X --> Base
    fh --> Base
    Base --> Pipe
    Pipe --> Model
    Model --> Pred
    Model --> Prob
```
Title: Forecasting Data Flow and Execution Pipeline

Sources: [sktime/forecasting/base/_base.py:7-21](), [sktime/forecasting/compose/_pipeline.py:4-19]()

---

# Page: BaseForecaster

# BaseForecaster

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/base/_base.py](sktime/base/_base.py)
- [sktime/base/tests/test_base.py](sktime/base/tests/test_base.py)
- [sktime/base/tests/test_base_sktime.py](sktime/base/tests/test_base_sktime.py)
- [sktime/datatypes/_utilities.py](sktime/datatypes/_utilities.py)
- [sktime/datatypes/tests/test_panel_converters.py](sktime/datatypes/tests/test_panel_converters.py)
- [sktime/datatypes/tests/test_utils.py](sktime/datatypes/tests/test_utils.py)
- [sktime/detection/tests/test_plotting.py](sktime/detection/tests/test_plotting.py)
- [sktime/forecasting/base/_base.py](sktime/forecasting/base/_base.py)
- [sktime/forecasting/base/_delegate.py](sktime/forecasting/base/_delegate.py)
- [sktime/forecasting/base/tests/test_base.py](sktime/forecasting/base/tests/test_base.py)
- [sktime/forecasting/compose/_multiplexer.py](sktime/forecasting/compose/_multiplexer.py)
- [sktime/forecasting/compose/_pipeline.py](sktime/forecasting/compose/_pipeline.py)
- [sktime/forecasting/compose/tests/test_multiplex.py](sktime/forecasting/compose/tests/test_multiplex.py)
- [sktime/forecasting/compose/tests/test_pipeline.py](sktime/forecasting/compose/tests/test_pipeline.py)
- [sktime/forecasting/stream/_update.py](sktime/forecasting/stream/_update.py)
- [sktime/forecasting/tests/test_all_forecasters.py](sktime/forecasting/tests/test_all_forecasters.py)
- [sktime/forecasting/tests/test_exp_smoothing.py](sktime/forecasting/tests/test_exp_smoothing.py)
- [sktime/forecasting/tests/test_naive.py](sktime/forecasting/tests/test_naive.py)
- [sktime/forecasting/tests/test_theta.py](sktime/forecasting/tests/test_theta.py)
- [sktime/transformations/tests/test_bkfilter.py](sktime/transformations/tests/test_bkfilter.py)
- [sktime/transformations/tests/test_cffilter.py](sktime/transformations/tests/test_cffilter.py)
- [sktime/transformations/tests/test_hpfilter.py](sktime/transformations/tests/test_hpfilter.py)
- [sktime/utils/_testing/forecasting.py](sktime/utils/_testing/forecasting.py)

</details>



This page documents `BaseForecaster`, the abstract base class that defines the unified interface for all forecasting models in sktime. For information about forecasting pipelines and composition, see [Forecasting Pipelines](3.2). For reduction strategies, see [Reduction Approaches](3.3). For evaluation, see [Model Evaluation](3.5).

---

## Overview and Purpose

`BaseForecaster` is the foundational class for all forecasting estimators in sktime. It inherits from `BaseEstimator` ([see page 2.1](2.1)) and `_PredictProbaMixin`, providing:

- A standardized interface for fitting models, making predictions, and updating with new data.
- Support for point forecasts, probabilistic forecasts (quantiles, intervals, distributions).
- Automatic data type conversion and validation.
- Tag-based capability declaration.
- Composition operators for building pipelines.

All forecasters in sktime must inherit from this class and implement the abstract methods `_fit` and `_predict`.

**Sources:** [sktime/forecasting/base/_base.py:4-33](), [sktime/forecasting/base/_base.py:86-93]()

---

## Class Architecture

### Inheritance Hierarchy

```mermaid
graph TB
    BaseObject["BaseObject<br/>get_params, set_params<br/>get_tags, set_tags"]
    BaseEstimator["BaseEstimator<br/>is_fitted, check_is_fitted<br/>get_fitted_params"]
    PredictProbaMixin["_PredictProbaMixin<br/>predict_proba utilities"]
    StateAtMixin["_StateAtMixin<br/>State management"]
    BaseForecaster["BaseForecaster<br/>fit, predict, update<br/>predict_quantiles, predict_interval"]
    ConcreteForecasters["Concrete Forecasters<br/>NaiveForecaster<br/>ARIMA, AutoETS, etc."]
    
    BaseObject --> BaseEstimator
    BaseEstimator --> BaseForecaster
    PredictProbaMixin --> BaseForecaster
    StateAtMixin --> BaseForecaster
    BaseForecaster --> ConcreteForecasters
```

**Sources:** [sktime/forecasting/base/_base.py:86-86](), [sktime/base/_base.py:77-83](), [sktime/base/_base.py:43-54]()

### Key Attributes and State

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_is_fitted` | bool | Flag indicating whether forecaster has been fitted. |
| `_y` | pd.Series/DataFrame or None | Training endogenous data (if `remember_data=True`). |
| `_X` | pd.DataFrame or None | Training exogenous data (if `remember_data=True`). |
| `_fh` | ForecastingHorizon or None | The forecasting horizon. |
| `_cutoff` | pd.Index element | Last time point of training data, reference for relative fh. |
| `_state` | str | Current lifecycle state (e.g., "new", "fitted"). |

**Sources:** [sktime/forecasting/base/_base.py:151-161](), [sktime/forecasting/base/_base.py:140-149]()

---

## Core Forecasting Interface

### The fit-predict-update Lifecycle

```mermaid
graph LR
    Init["Forecaster<br/>Initialized"] --> Fit["fit(y, X, fh)<br/>State: fitted<br/>cutoff set"]
    Fit --> Predict["predict(fh, X)<br/>Returns: y_pred"]
    Predict --> Update["update(y, X)<br/>cutoff updated"]
    Update --> Predict
    Fit --> FitPredict["fit_predict(y, X, fh)<br/>Combined operation"]
    FitPredict --> Predict
```

**Sources:** [sktime/forecasting/base/_base.py:7-13](), [sktime/forecasting/base/_base.py:322-322](), [sktime/forecasting/base/_base.py:407-407](), [sktime/forecasting/base/_base.py:938-938]()

### fit Method

The `fit` method trains the forecaster on time series data.

**Signature:**
```python
def fit(self, y, X=None, fh=None)
```

**Behavior:**
1. Resets the forecaster to unfitted state.
2. Validates and converts `X` and `y` to internal mtypes defined by tags `y_inner_mtype` and `X_inner_mtype`.
3. Updates `self._y`, `self._X`, `self._cutoff`. 
4. Checks and stores the forecasting horizon `fh`.
5. Calls `_fit` (the internal implementation logic).
6. Sets the fitted state flag.

**Sources:** [sktime/forecasting/base/_base.py:322-405](), [sktime/forecasting/base/_base.py:114-115]()

### predict Method

The `predict` method generates forecasts at the specified horizon.

**Signature:**
```python
def predict(self, fh=None, X=None)
```

**Behavior:**
1. Checks that forecaster is fitted via `check_is_fitted`.
2. Validates and converts `X`. 
3. Checks/coerces `fh` to `ForecastingHorizon`.
4. Calls `_predict` (the internal implementation logic).
5. Converts output to original mtype of `y`.

**Sources:** [sktime/forecasting/base/_base.py:407-472]()

### update Method

The `update` method updates the forecaster with new observations.

**Signature:**
```python
def update(self, y, X=None, update_params=True)
```

**Behavior:**
1. Validates and converts new data.
2. Updates `self._y` and `self._X` by appending new data (if `remember_data` is True).
3. Updates `self._cutoff` to the last time point in updated data.
4. Calls `_update` to update internal model state.

**Sources:** [sktime/forecasting/base/_base.py:938-1016](), [sktime/forecasting/base/_base.py:127-127]()

---

## Probabilistic Forecasting Methods

`BaseForecaster` provides a unified interface for probabilistic forecasting through methods representing different levels of distributional information.

### Method Hierarchy

```mermaid
graph TB
    Point["predict()<br/>Point Forecasts<br/>y_pred: Series/DataFrame"]
    Variance["predict_var()<br/>Variance Forecasts<br/>pred_var: DataFrame"]
    Interval["predict_interval()<br/>Prediction Intervals<br/>pred_int: DataFrame<br/>MultiIndex: [var, coverage, bound]"]
    Quantile["predict_quantiles()<br/>Quantile Forecasts<br/>pred_quantiles: DataFrame<br/>MultiIndex: [var, alpha]"]
    Proba["predict_proba()<br/>Full Distribution<br/>pred_dist: skpro Distribution"]
    
    Point --> Variance
    Variance --> Interval
    Interval --> Quantile
    Quantile --> Proba
```

**Sources:** [sktime/forecasting/base/_base.py:18-21](), [sktime/forecasting/base/_base.py:578-937]()

### predict_quantiles

Computes quantile forecasts at specified probability levels.

**Signature:**
```python
def predict_quantiles(self, fh=None, X=None, alpha=None)
```

**Returns:**
- DataFrame with MultiIndex columns: `(variable, alpha)`.
- Rows indexed by forecasting horizon.

**Sources:** [sktime/forecasting/base/_base.py:578-669]()

### predict_interval

Computes symmetric prediction intervals at specified coverage levels.

**Signature:**
```python
def predict_interval(self, fh=None, X=None, coverage=0.90)
```

**Returns:**
- DataFrame with MultiIndex columns: `(variable, coverage, bound)` where bound is "lower" or "upper".

**Sources:** [sktime/forecasting/base/_base.py:671-762]()

### predict_proba

Computes fully probabilistic forecasts as distribution objects. Requires the `skpro` package.

**Signature:**
```python
def predict_proba(self, fh=None, X=None, marginal=True)
```

**Sources:** [sktime/forecasting/base/_base.py:855-937]()

---

## ForecastingHorizon and Cutoff

The forecasting horizon (`fh`) and cutoff define prediction time points.

| Concept | Description | Implementation |
|---------|-------------|----------------|
| **Cutoff** | Last time point of training data. | `self._cutoff` |
| **Relative fh** | Steps ahead from cutoff (e.g., `[1, 2]`). | `is_relative=True` |
| **Absolute fh** | Actual time points (e.g., `2023-01-01`). | `is_relative=False` |

The `ForecastingHorizon` class handles conversion between relative and absolute representations.

**Sources:** [sktime/forecasting/base/_fh.py:202-231](), [sktime/forecasting/base/_base.py:157-157]()

---

## Tag System

`BaseForecaster` uses tags to declare capabilities. These are inspected via `get_tag`.

### Core Forecaster Tags

| Tag | Type | Purpose |
|-----|------|---------|
| `capability:exogenous` | bool | Does the estimator support exogenous `X`? |
| `capability:insample` | bool | Can the estimator make in-sample predictions? |
| `capability:pred_int` | bool | Can the estimator produce prediction intervals? |
| `requires-fh-in-fit` | bool | Is the horizon required during `fit`? |
| `y_inner_mtype` | str | Internal data type requirement for `y`. |
| `X_inner_mtype` | str | Internal data type requirement for `X`. |

**Sources:** [sktime/forecasting/base/_base.py:97-123]()

---

## Delegation and Streaming Wrappers

`BaseForecaster` includes mechanisms for delegation and streaming, which are crucial for handling complex forecasting scenarios and optimizing performance.

### Delegation (`_DelegatedForecaster`)

The `_DelegatedForecaster` mixin allows a forecaster to delegate its core methods (like `_fit`, `_predict`, `_update`) to an internal "delegate" estimator. This is particularly useful for meta-estimators or wrappers that modify the input/output or combine multiple estimators.

For example, `MultiplexForecaster` uses delegation to switch between different underlying forecasters based on a `selected_forecaster` parameter.

```mermaid
graph TD
    A[MultiplexForecaster] --> B{selected_forecaster};
    B -- "selected_forecaster = 'ets'" --> C[AutoETS];
    B -- "selected_forecaster = 'naive'" --> D[NaiveForecaster];
    C -- "Delegates _fit, _predict, etc." --> E[Internal AutoETS Instance];
    D -- "Delegates _fit, _predict, etc." --> F[Internal NaiveForecaster Instance];
```

**Sources:**
- [sktime/forecasting/base/_delegate.py]()
- [sktime/forecasting/compose/_multiplexer.py:14-15]()
- [sktime/forecasting/compose/_multiplexer.py:100-103]()

### Streaming and Update Strategies

The `update` method in `BaseForecaster` is designed to handle new data efficiently. The `remember_data` configuration parameter (`self.get_config()["remember_data"]`) controls whether `self._X` and `self._y` are stored and updated.

- If `remember_data=True` (default), the forecaster accumulates data, which can be memory-intensive but allows for full refitting on updated data.
- If `remember_data=False`, `_X` and `_y` are not stored. This reduces memory footprint but means the default `update` will only advance the `cutoff` and warn if `update_params=True` is requested without a refit. For explicit refitting with `remember_data=False`, `UpdateRefitsEvery` from `sktime.forecasting.stream` can be used.

**Sources:**
- [sktime/forecasting/base/_base.py:127-127]()
- [sktime/forecasting/base/_base.py:140-152]()
- [sktime/forecasting/stream/_update.py]()

### Vectorization for Panel/Hierarchical Data

`BaseForecaster` automatically vectorizes operations for Panel and Hierarchical data when the underlying forecaster is designed for Series data. This means a forecaster implemented for a single time series can be applied to multiple series (Panel) or nested series (Hierarchical) without explicit looping by the user.

The `VectorizedDF` utility plays a key role in this process, allowing Series-level estimators to operate on higher-dimensional data structures by iterating over instances and reconstructing the results.

```mermaid
graph TD
    InputData["Panel/Hierarchical Data<br/>(e.g., pd-multiindex)"] --> VectorizationWrapper["BaseForecaster<br/>(Vectorization Logic)"];
    VectorizationWrapper --> Loop["Iterate over each Series instance"];
    Loop --> SeriesForecaster["_fit / _predict<br/>(Series-level implementation)"];
    SeriesForecaster --> SeriesOutput["Series Forecast"];
    Loop --> Reconstruct["Reconstruct Panel/Hierarchical Output"];
    Reconstruct --> OutputData["Panel/Hierarchical Forecast"];
```

**Sources:**
- [sktime/forecasting/base/_base.py:61-61]()
- [sktime/datatypes/_utilities.py:59-60]()
- [sktime/forecasting/base/tests/test_base.py:43-88]()
- [sktime/forecasting/base/tests/test_base.py:94-144]()
- [sktime/forecasting/base/tests/test_base.py:154-187]()

---

## Composition Patterns

`BaseForecaster` implements dunder methods for composition.

### Composition Operators

| Operator | Class Result | Purpose |
|----------|--------------|---------|
| `*` | `TransformedTargetForecaster` | Apply transformer to `y` before forecasting. |
| `**` | `ForecastingPipeline` | Apply transformer to `X` before forecasting. |
| `\|` | `MultiplexForecaster` | Define a choice between multiple forecasters. |

**Sources:** [sktime/forecasting/base/_base.py:182-198](), [sktime/forecasting/base/_base.py:200-216](), [sktime/forecasting/base/_base.py:236-252]()

---

## Related Pages

- [BaseEstimator](2.1) - Parent class for all estimators.
- [ForecastingHorizon](7.2) - Specification of prediction time points.
- [Forecasting Pipelines](3.2) - Composing forecasters with transformers.
- [Model Evaluation](3.5) - Evaluating forecaster performance.

**Primary Sources:** [sktime/forecasting/base/_base.py](), [sktime/forecasting/base/_fh.py](), [sktime/base/_base.py]()

---

# Page: Forecasting Pipelines

# Forecasting Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/base/_base.py](sktime/base/_base.py)
- [sktime/base/tests/test_base.py](sktime/base/tests/test_base.py)
- [sktime/base/tests/test_base_sktime.py](sktime/base/tests/test_base_sktime.py)
- [sktime/forecasting/base/_base.py](sktime/forecasting/base/_base.py)
- [sktime/forecasting/compose/_multiplexer.py](sktime/forecasting/compose/_multiplexer.py)
- [sktime/forecasting/compose/_pipeline.py](sktime/forecasting/compose/_pipeline.py)
- [sktime/forecasting/compose/tests/test_multiplex.py](sktime/forecasting/compose/tests/test_multiplex.py)
- [sktime/forecasting/compose/tests/test_pipeline.py](sktime/forecasting/compose/tests/test_pipeline.py)
- [sktime/forecasting/tests/test_all_forecasters.py](sktime/forecasting/tests/test_all_forecasters.py)
- [sktime/pipeline/pipeline.py](sktime/pipeline/pipeline.py)
- [sktime/pipeline/step.py](sktime/pipeline/step.py)
- [sktime/pipeline/tests/regression_tests/test_pipeline_regression.py](sktime/pipeline/tests/regression_tests/test_pipeline_regression.py)
- [sktime/utils/_testing/forecasting.py](sktime/utils/_testing/forecasting.py)

</details>





## Purpose and Scope

This page documents the forecasting pipeline system in sktime, which enables composition of transformers with forecasters to create complex forecasting workflows. Two main pipeline classes are covered: `ForecastingPipeline` for transforming exogenous data (X) and `TransformedTargetForecaster` for transforming target data (y). This page also explains the dunder method composition syntax using `*` and `**` operators.

For information about the base forecaster interface, see [BaseForecaster](#3.1). For ensemble-based composition strategies, see [Ensemble Forecasting](#3.4). For reduction-based composition, see [Reduction Approaches](#3.3).

---

## Overview

Forecasting pipelines provide a structured way to combine transformers and forecasters into a single estimator. The pipeline system supports two fundamental composition patterns:

1. **Exogenous Transformation** (`ForecastingPipeline`): Transform exogenous variables X before passing to the forecaster.
2. **Target Transformation** (`TransformedTargetForecaster`): Transform the target variable y, forecast in transformed space, then inverse transform predictions.

Both pipeline types maintain the `BaseForecaster` interface, meaning they can be used anywhere a forecaster is expected. They handle parameter management, fitted state tracking, and support all standard forecasting methods including probabilistic predictions.

**Key Benefits:**
- Modular composition of preprocessing and modeling steps.
- Automatic handling of transform/inverse-transform logic.
- Clean parameter management via sklearn-style nesting.
- Support for dunder method (`*`, `**`) composition syntax.
- Proper handling of prediction intervals and probabilistic forecasts.

Sources: [sktime/forecasting/compose/_pipeline.py:1-20](), [sktime/forecasting/compose/_pipeline.py:315-360](), [sktime/forecasting/compose/_pipeline.py:758-810]()

---

## Class Architecture

```mermaid
graph TB
    BaseObject["BaseObject<br/>Parameter & Tag System"]
    BaseEstimator["BaseEstimator<br/>fit, is_fitted"]
    BaseForecaster["BaseForecaster<br/>predict, update, predict_quantiles"]
    HeteroMeta["_HeterogenousMetaEstimator<br/>Parameter Management"]
    
    BasePipeline["_Pipeline<br/>Abstract Base<br/>_check_steps, _iter_transformers"]
    
    ForecastPipe["ForecastingPipeline<br/>X Transformation<br/>T1 → T2 → Forecaster"]
    TransformedTarget["TransformedTargetForecaster<br/>y Transformation<br/>T1 → T2 → F → InvT2 → InvT1"]
    
    BaseObject --> BaseEstimator
    BaseEstimator --> BaseForecaster
    BaseObject --> HeteroMeta
    
    HeteroMeta --> BasePipeline
    BaseForecaster --> BasePipeline
    
    BasePipeline --> ForecastPipe
    BasePipeline --> TransformedTarget
```

**Class Hierarchy for Forecasting Pipelines**

The pipeline classes inherit from both `_HeterogenousMetaEstimator` (for parameter management) and `BaseForecaster` (for forecasting interface). The abstract `_Pipeline` class provides shared functionality for both concrete implementations.

Sources: [sktime/forecasting/compose/_pipeline.py:19-32](), [sktime/forecasting/compose/_pipeline.py:315-316](), [sktime/forecasting/compose/_pipeline.py:758](), [sktime/base/_base.py:77-83]()

---

## ForecastingPipeline: Transforming Exogenous Data

### Purpose

`ForecastingPipeline` applies a sequence of transformers to exogenous variables X before passing them to a forecaster. The target variable y remains untransformed. This is useful when feature engineering or preprocessing is needed on the exogenous data.

### Data Flow

```mermaid
graph LR
    X_raw["X<br/>(raw exog)"]
    y_raw["y<br/>(target)"]
    
    T1["Transformer 1<br/>fit_transform(X, y)"]
    T2["Transformer 2<br/>fit_transform(X, y)"]
    TN["Transformer N<br/>fit_transform(X, y)"]
    
    Forecaster["Forecaster<br/>fit(y, X_transformed)"]
    
    X_raw --> T1
    y_raw --> T1
    T1 --> |"X₁"| T2
    y_raw --> T2
    T2 --> |"X₂"| TN
    y_raw --> TN
    TN --> |"X_final"| Forecaster
    y_raw --> Forecaster
    
    Forecaster --> |"y_pred"| Output["Predictions"]
    
    subgraph "Fit Phase"
    T1
    T2
    TN
    Forecaster
    end
```

**ForecastingPipeline Data Flow During Fit**

During prediction, X flows through the transformers using `transform()` (not `fit_transform()`), and the forecaster's `predict()` method is called with the transformed X.

Sources: [sktime/forecasting/compose/_pipeline.py:315-340](), [sktime/forecasting/compose/_pipeline.py:503-547]()

### Key Implementation Details

| Aspect | Behavior |
|--------|----------|
| **Transformer Input** | Each transformer receives X and y; X is transformed, y is passed through unchanged. |
| **Transform Chain** | Sequential application: `X → T1 → T2 → ... → TN → Forecaster`. |
| **Forecaster Input** | Forecaster receives original y and transformed X. |
| **Skip Logic** | If forecaster has `capability:exogenous=False`, transformers are skipped entirely. |
| **Prediction** | During predict, X flows through `transform()` (not `fit_transform()`). |
| **Update** | Transformers can be updated if they implement `update()`. |

Sources: [sktime/forecasting/compose/_pipeline.py:503-547](), [sktime/forecasting/compose/_pipeline.py:549-565](), [sktime/forecasting/compose/_pipeline.py:701-722]()

### Constructor and Usage

```python
# Constructor signature from _pipeline.py
ForecastingPipeline(steps)
```

The `steps` parameter accepts:
- A list of transformers and a forecaster: `[transformer1, transformer2, forecaster]`.
- A list of (name, estimator) tuples: `[("t1", transformer1), ("f", forecaster)]`.
- Mixed format is also supported.

**Requirements:**
- Exactly one forecaster must be present in the steps.
- Forecaster must be the last element (unless `allow_postproc=True`).
- All other elements must be transformers.

Sources: [sktime/forecasting/compose/_pipeline.py:360-416](), [sktime/forecasting/compose/_pipeline.py:434-448]()

### Example Configuration

From test cases, here's a typical usage pattern:

```python
# From test_pipeline.py
from sktime.forecasting.compose import ForecastingPipeline
from sktime.transformations.impute import Imputer
from sklearn.preprocessing import MinMaxScaler

pipe = ForecastingPipeline([
    ("imputer", Imputer(method="mean")),
    ("scaler", MinMaxScaler()),
    ("forecaster", NaiveForecaster(strategy="drift"))
])
```

Sources: [sktime/forecasting/compose/tests/test_pipeline.py:391-398](), [sktime/forecasting/compose/_pipeline.py:377-399]()

### Tag Handling

`ForecastingPipeline` clones specific tags from the forecaster to ensure correct behavior:

| Tag | Purpose |
|-----|---------|
| `capability:exogenous` | Whether the pipeline can handle exogenous X. |
| `capability:pred_int` | Whether prediction intervals are supported. |
| `capability:pred_int:insample` | Whether in-sample prediction intervals work. |
| `capability:insample` | Whether in-sample predictions are supported. |
| `requires-fh-in-fit` | Whether forecasting horizon is required in fit. |
| `enforce_index_type` | Required index type for X/y. |

The tag `X-y-must-have-same-index` is **not** cloned because transformers can create new indices.

Sources: [sktime/forecasting/compose/_pipeline.py:438-449]()

---

## TransformedTargetForecaster: Transforming Target Data

### Purpose

`TransformedTargetForecaster` applies transformers to the target variable y, performs forecasting in the transformed space, then inverse-transforms predictions back to the original scale. This is essential for techniques like log transformation, differencing, or detrending.

### Data Flow

```mermaid
graph TB
    subgraph "Fit Phase"
        y_raw["y (original)"]
        X_raw["X (exogenous)"]
        
        T1_fit["T1.fit_transform(y)"]
        T2_fit["T2.fit_transform(y₁)"]
        
        F_fit["Forecaster.fit(y₂, X)"]
        
        y_raw --> T1_fit
        T1_fit --> |"y₁"| T2_fit
        T2_fit --> |"y₂"| F_fit
        X_raw --> F_fit
    end
    
    subgraph "Predict Phase"
        F_pred["Forecaster.predict(X)"]
        
        T2_inv["T2.inverse_transform"]
        T1_inv["T1.inverse_transform"]
        
        F_pred --> |"ŷ₂"| T2_inv
        T2_inv --> |"ŷ₁"| T1_inv
        T1_inv --> |"ŷ"| Output["Final Predictions"]
    end
```

**TransformedTargetForecaster Data Flow**

The pipeline supports pre-processing transformers (applied before forecaster) and post-processing transformers (applied after inverse transformation). Post-processing transformers are useful for final adjustments to predictions.

Sources: [sktime/forecasting/compose/_pipeline.py:758-788](), [sktime/forecasting/compose/_pipeline.py:865-1000]()

### Transformer Phases

`TransformedTargetForecaster` supports transformers in three positions:

1. **Pre-processing transformers**: Applied to y before forecasting.
2. **Forecaster**: The forecasting model.
3. **Post-processing transformers**: Applied after inverse transformation.

```mermaid
graph LR
    y_orig["Original y"]
    
    subgraph Pre["Pre-processing"]
        T1["T1"]
        T2["T2"]
    end
    
    F["Forecaster"]
    
    subgraph Inv["Inverse Transform"]
        InvT2["InvT2"]
        InvT1["InvT1"]
    end
    
    subgraph Post["Post-processing"]
        TP1["TP1"]
        TP2["TP2"]
    end
    
    y_orig --> T1 --> T2 --> F --> InvT2 --> InvT1 --> TP1 --> TP2
    
    TP2 --> y_pred["Final Predictions"]
```

**Three-Phase Transformer Processing**

Sources: [sktime/forecasting/compose/_pipeline.py:765-788]()

### Inverse Transform Logic

The inverse transformation process has special handling:

| Feature | Behavior |
|---------|----------|
| **Skip Tag** | Transformers with tag `skip-inverse-transform=True` are skipped during inverse transform. |
| **Probabilistic Forecasts** | For quantile/interval predictions, each quantile/coverage level is inverse-transformed separately. |
| **Multi-level Index** | Handles multi-level column indices for probabilistic forecasts. |
| **Transformer Order** | Inverse transforms are applied in reverse order. |

The logic for probabilistic forecasts slices by quantile/coverage, inverse transforms each slice, then reconstructs the full prediction DataFrame.

Sources: [sktime/forecasting/compose/_pipeline.py:147-205](), [sktime/forecasting/compose/tests/test_pipeline.py:91-110]()

### Constructor and Usage

```python
# Constructor signature
TransformedTargetForecaster(steps)
```

The `steps` parameter accepts the same formats as `ForecastingPipeline`. The key difference is that `allow_postproc=True` in the steps validation, meaning transformers can appear after the forecaster.

**Example with post-processing:**

```python
# From documentation
TransformedTargetForecaster([
    ("imputer", Imputer(method="mean")),
    ("detrender", Detrender()),
    ("forecaster", NaiveForecaster(strategy="drift")),
    ("exponentiator", ExponentTransformer())  # Post-processing
])
```

Sources: [sktime/forecasting/compose/_pipeline.py:813-868](), [sktime/forecasting/compose/_pipeline.py:856-867]()

---

## Dunder Method Composition

### Overview

Both pipeline classes support "magic" composition using Python's dunder methods. This provides a concise, readable syntax for building pipelines:

- `*` operator: Creates `TransformedTargetForecaster` (target transformation).
- `**` operator: Creates `ForecastingPipeline` (exogenous transformation).

Sources: [sktime/forecasting/compose/_pipeline.py:351-359](), [sktime/forecasting/compose/_pipeline.py:802-810]()

### The `*` Operator: Target Transformation

The `*` operator creates a `TransformedTargetForecaster`. The `*` operator has higher precedence than `**`, so `T1 * T2 ** F` is evaluated as `(T1 * T2) ** F`.

**Implementation:** The `*` operator is implemented via the `__mul__` and `__rmul__` methods. When a transformer or forecaster encounters the `*` operator, it creates or extends a `TransformedTargetForecaster`.

Sources: [sktime/forecasting/compose/tests/test_pipeline.py:316-349](), [sktime/forecasting/compose/_pipeline.py:802-810](), [sktime/forecasting/compose/_pipeline.py:1002-1040]()

### The `**` Operator: Exogenous Transformation

The `**` operator creates a `ForecastingPipeline`.

**Implementation:** The `**` operator is implemented via `__pow__` and `__rpow__` methods. The `__rpow__` method in `ForecastingPipeline` handles left-concatenation of transformers.

Sources: [sktime/forecasting/compose/_pipeline.py:459-501](), [sktime/forecasting/compose/tests/test_pipeline.py:356-405]()

---

## Generic `sktime.pipeline.Pipeline`

Beyond the specialized forecasting pipelines, `sktime` also offers a generic `Pipeline` class located at `sktime.pipeline.pipeline.Pipeline`. This class is designed for more general graph-based pipeline construction, supporting various `sktime` estimator types (forecasters, classifiers, transformers, etc.) and non-linear data flows.

### Purpose

The generic `Pipeline` allows users to define arbitrary computational graphs where each node is an `sktime` object. It provides fine-grained control over how inputs are passed between steps and which methods are called.

### Key Features

- **Graph-based structure**: Unlike linear pipelines, `sktime.pipeline.Pipeline` allows steps to have multiple predecessors and successors, enabling complex data flows.
- **Flexible input mapping**: Users explicitly define how the output of one step maps to the input arguments of subsequent steps using an `edges` dictionary.
- **Method override**: The `method` parameter in `add_step` allows specifying which method (`transform`, `predict`, `fit`, etc.) of an `skobject` should be called.
- **Generalized estimator support**: Can contain any `sktime` estimator type (forecaster, classifier, transformer, etc.).

Sources: [sktime/pipeline/pipeline.py:26-53]()

### Data Flow and Implementation

The `Pipeline` manages its steps using `Step` objects [sktime/pipeline/step.py:38-76](). Each `Step` stores the `skobject`, its name, input edges, the method to call, and parameters.

```mermaid
graph TD
    InputData["Initial Inputs (y, X, fh, etc.)"]
    
    Step1["Step 1<br/>skobject_A"]
    Step2["Step 2<br/>skobject_B"]
    Step3["Step 3<br/>skobject_C"]
    Step4["Step 4<br/>skobject_D"]
    
    InputData -- "y" --> Step1
    InputData -- "X" --> Step2
    
    Step1 -- "output_A" --> Step3
    Step2 -- "output_B" --> Step3
    
    Step3 -- "output_C" --> Step4
    
    Step4 --> FinalOutput["Final Output"]
```

**Generic `sktime.pipeline.Pipeline` Data Flow**

During `fit` or `predict`, the `Pipeline` traverses its graph, calling the specified methods on each `skobject` and passing results according to the defined `edges`. The `Step.get_result()` method [sktime/pipeline/step.py:93-194]() is central to this execution, handling input fetching, method invocation, and result buffering.

### Constructor and Usage

The `sktime.pipeline.Pipeline` is constructed with an optional list of `steps`, where each step is a dictionary:

```python
Pipeline(steps=None)
```

Each step dictionary requires:
- `skobject`: The `sktime` estimator.
- `name`: A unique identifier for the step.
- `edges`: A dictionary mapping input argument names (e.g., "X", "y") to the names of predecessor steps or initial inputs ("X", "y", "fh").
- `method` (optional): The method to call on `skobject` (e.g., "transform", "predict"). If not specified, it defaults based on the pipeline's called method.
- `kwargs` (optional): Additional parameters passed to the `skobject`'s method.

Steps can also be added dynamically using `add_step()` [sktime/pipeline/pipeline.py:300-329]().

**Example:**

```python
from sktime.pipeline import Pipeline
from sktime.transformations.exponent import ExponentTransformer
from sktime.forecasting.naive import NaiveForecaster

# Example of a forecasting pipeline with exogenous features
general_pipeline = Pipeline()
general_pipeline = general_pipeline.add_step(
    skobject=ExponentTransformer(),
    name="exp_transform_X",
    edges={"X": "X"} # Transform the exogenous X
)
general_pipeline = general_pipeline.add_step(
    skobject=NaiveForecaster(),
    name="forecaster_step",
    edges={"X": "exp_transform_X", "y": "y"} # Forecaster uses transformed X and original y
)
```

Sources: [sktime/pipeline/pipeline.py:103-136]()

---

## Common Pipeline Behavior

### Parameter Management

Both pipeline classes use the `_HeterogenousMetaEstimator` pattern for parameter management. This provides sklearn-compatible nested parameter access using the `{step_name}__{parameter_name}` convention.

Sources: [sktime/forecasting/compose/_pipeline.py:9](), [sktime/forecasting/compose/_pipeline.py:22-26]()

### Step Access

| Property/Method | Returns | Description |
|-----------------|---------|-------------|
| `steps` | list | Blueprint estimators (not fitted). |
| `steps_` | list | Fitted estimators. |
| `named_steps` | dict | Dictionary mapping names to estimators. |
| `forecaster_` | estimator | Reference to the forecaster in the pipeline. |

Sources: [sktime/forecasting/compose/_pipeline.py:207-218](), [sktime/forecasting/compose/_pipeline.py:451-457]()

### Step Validation

The `_check_steps()` method enforces validation rules:
- `steps` must be a list of estimators or (name, estimator) tuples.
- Exactly one forecaster must be contained in the chain.
- For `ForecastingPipeline`, the last estimator must be a forecaster.
- Names in `estimators` must be unique.

Sources: [sktime/forecasting/compose/_pipeline.py:42-131]()

### Probabilistic Forecasting

`TransformedTargetForecaster` handles probabilistic forecasting by applying inverse transformations to predicted quantiles or intervals.

```python
# Logic for inverse transforming probabilistic returns
for _, transformer in reversed(transformers):
    skip_trafo = transformer.get_tag("skip-inverse-transform", False)
    if not skip_trafo:
        if mode is None:
            y = transformer.inverse_transform(y, X)
```

Sources: [sktime/forecasting/compose/_pipeline.py:147-173](), [sktime/forecasting/compose/_pipeline.py:602-639]()

---

Sources: [sktime/forecasting/compose/_pipeline.py](), [sktime/forecasting/compose/tests/test_pipeline.py](), [sktime/base/_base.py](), [sktime/forecasting/base/_base.py](), [sktime/forecasting/compose/_multiplexer.py](), [sktime/pipeline/pipeline.py](), [sktime/pipeline/step.py]()

---

# Page: Reduction Approaches

# Reduction Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/clustering/compose/_pipeline.py](sktime/clustering/compose/_pipeline.py)
- [sktime/clustering/compose/tests/test_pipeline.py](sktime/clustering/compose/tests/test_pipeline.py)
- [sktime/forecasting/base/tests/test_base_bugs.py](sktime/forecasting/base/tests/test_base_bugs.py)
- [sktime/forecasting/compose/_fallback.py](sktime/forecasting/compose/_fallback.py)
- [sktime/forecasting/compose/_reduce.py](sktime/forecasting/compose/_reduce.py)
- [sktime/forecasting/compose/_skforecast_reduce.py](sktime/forecasting/compose/_skforecast_reduce.py)
- [sktime/forecasting/compose/tests/test_bagging.py](sktime/forecasting/compose/tests/test_bagging.py)
- [sktime/forecasting/compose/tests/test_column_ensemble.py](sktime/forecasting/compose/tests/test_column_ensemble.py)
- [sktime/forecasting/compose/tests/test_fallback.py](sktime/forecasting/compose/tests/test_fallback.py)
- [sktime/forecasting/compose/tests/test_groupbycategoryforecaster.py](sktime/forecasting/compose/tests/test_groupbycategoryforecaster.py)
- [sktime/forecasting/compose/tests/test_reduce.py](sktime/forecasting/compose/tests/test_reduce.py)
- [sktime/forecasting/compose/tests/test_reduce_global.py](sktime/forecasting/compose/tests/test_reduce_global.py)
- [sktime/forecasting/compose/tests/test_skforecast_reduce.py](sktime/forecasting/compose/tests/test_skforecast_reduce.py)
- [sktime/forecasting/mapa.py](sktime/forecasting/mapa.py)
- [sktime/forecasting/scinet.py](sktime/forecasting/scinet.py)
- [sktime/forecasting/var_reduce.py](sktime/forecasting/var_reduce.py)
- [sktime/regression/tests/test_categorical_in_composite.py](sktime/regression/tests/test_categorical_in_composite.py)
- [sktime/transformations/tests/test_multiplexer.py](sktime/transformations/tests/test_multiplexer.py)
- [sktime/transformations/tests/test_transformif.py](sktime/transformations/tests/test_transformif.py)

</details>



## Purpose and Scope

This page documents sktime's **reduction approaches** for forecasting, which convert forecasting problems into supervised regression problems. Reduction enables the use of any regression algorithm (from scikit-learn or sktime) for time series forecasting by transforming historical time series data into a tabular format suitable for regression.

For information about forecasting pipelines that transform features, see [Forecasting Pipelines](#3.2). For ensemble forecasting methods, see [Ensemble Forecasting](#3.4). For the base forecaster interface, see [BaseForecaster](#3.1).

---

## Overview

Reduction approaches transform a time series forecasting problem into a supervised learning problem by creating lagged features from historical observations. This enables leveraging the vast ecosystem of regression algorithms for forecasting tasks.

**Key capabilities:**
- Convert forecasting to tabular or time-series regression
- Support multiple reduction strategies: direct, recursive, multioutput, and hybrid
- Enable use of sklearn regressors and sktime time-series regressors
- Support global forecasting across multiple time series (local vs global pooling)
- Integrate with transformers for automated feature engineering
- Support probabilistic forecasting via skpro regressors

Sources: [sktime/forecasting/compose/_reduce.py:1-30]()

---

## Core Reduction Concept

```mermaid
graph LR
    subgraph "Time Series Data"
        TS["y: [y₁, y₂, ..., yₜ]"]
    end
    
    subgraph "Sliding Window Transform"
        SW["_sliding_window_transform"]
        SW_DESC["Creates lagged features<br/>from past observations"]
    end
    
    subgraph "Supervised Learning Format"
        X["X: [yₜ₋ᵥ, ..., yₜ₋₁]<br/>(window_length features)"]
        Y["y: yₜ₊ₕ<br/>(target at horizon h)"]
    end
    
    subgraph "Regression Model"
        REG["Regressor<br/>(sklearn/sktime)"]
    end
    
    subgraph "Forecast"
        PRED["ŷₜ₊ₕ"]
    end
    
    TS --> SW
    SW --> X
    SW --> Y
    X --> REG
    Y --> REG
    REG --> PRED
    
    style SW fill:#f9f9f9
    style REG fill:#f9f9f9
```

**Diagram: Reduction Transforms Forecasting to Regression**

The reduction approach uses a **sliding window** to create training examples:
- **Window length** (w): Number of past observations used as features. [sktime/forecasting/compose/_reduce.py:85-86]()
- **Forecasting horizon** (h): Steps ahead to predict. [sktime/forecasting/compose/_reduce.py:87-88]()
- **Features (X)**: Past w observations [yₜ₋ᵥ, ..., yₜ₋₁]. [sktime/forecasting/compose/_reduce.py:116-119]()
- **Target (y)**: Future observation yₜ₊ₕ. [sktime/forecasting/compose/_reduce.py:114-115]()

Sources: [sktime/forecasting/compose/_reduce.py:68-149]()

---

## Reduction Strategies

Reduction supports four main strategies for converting forecasting to regression:

### Strategy Comparison

| Strategy | Models Fitted | Prediction Method | Use Case |
|----------|--------------|-------------------|----------|
| **Recursive** | 1 model | Iterative 1-step ahead | Captures autoregressive patterns |
| **Direct** | N models (one per horizon) | Independent predictions | Avoids error accumulation |
| **Multioutput** | 1 model | Predicts all horizons simultaneously | Efficient for multi-output regressors |
| **DirRec** | Mix of direct & recursive | Hybrid approach | Balances efficiency and accuracy |

Sources: [sktime/forecasting/compose/_reduce.py:484-488](), [sktime/forecasting/compose/_reduce.py:770-774](), [sktime/forecasting/compose/_reduce.py:862-864](), [sktime/forecasting/compose/_reduce.py:1070-1074]()

### Recursive Strategy

```mermaid
graph TD
    subgraph "Training"
        TRAIN_DATA["Historical y"]
        WIN1["Window at t-w:t"]
        TARGET1["Target: yₜ₊₁"]
        MODEL["Single Model<br/>fit(X, y)"]
        
        TRAIN_DATA --> WIN1
        WIN1 --> MODEL
        TARGET1 --> MODEL
    end
    
    subgraph "Prediction for fh=[1,2,3]"
        LAST_WIN["Last w observations"]
        PRED1["Predict ŷₜ₊₁"]
        UPDATE1["Update window with ŷₜ₊₁"]
        PRED2["Predict ŷₜ₊₂"]
        UPDATE2["Update window with ŷₜ₊₂"]
        PRED3["Predict ŷₜ₊₃"]
        
        LAST_WIN --> PRED1
        PRED1 --> UPDATE1
        UPDATE1 --> PRED2
        PRED2 --> UPDATE2
        UPDATE2 --> PRED3
    end
    
    MODEL -.->|"Use same model"| PRED1
    MODEL -.->|"Use same model"| PRED2
    MODEL -.->|"Use same model"| PRED3
```

**Diagram: Recursive Strategy - Iterative One-Step Forecasting**

The recursive strategy:
- Fits a **single model** to predict one step ahead. [sktime/forecasting/compose/_reduce.py:909-915]()
- At prediction time, iteratively forecasts one step at a time. [sktime/forecasting/compose/_reduce.py:978-1002]()
- Uses previous predictions as inputs for subsequent forecasts. [sktime/forecasting/compose/_reduce.py:1022-1035]()
- Can accumulate errors but captures temporal dependencies.

**Implementation:** `_RecursiveReducer` class at [sktime/forecasting/compose/_reduce.py:862-1067]()

Sources: [sktime/forecasting/compose/_reduce.py:862-1067](), [sktime/forecasting/compose/tests/test_reduce.py:573-599]()

### Direct Strategy

```mermaid
graph TD
    subgraph "Training"
        TRAIN_DATA["Historical y"]
        WIN1["Windows for h=1"]
        WIN2["Windows for h=2"]
        WIN3["Windows for h=3"]
        TARGET1["Targets: yₜ₊₁"]
        TARGET2["Targets: yₜ₊₂"]
        TARGET3["Targets: yₜ₊₃"]
        MODEL1["Model for h=1"]
        MODEL2["Model for h=2"]
        MODEL3["Model for h=3"]
        
        TRAIN_DATA --> WIN1 --> MODEL1
        TARGET1 --> MODEL1
        TRAIN_DATA --> WIN2 --> MODEL2
        TARGET2 --> MODEL2
        TRAIN_DATA --> WIN3 --> MODEL3
        TARGET3 --> MODEL3
    end
    
    subgraph "Prediction for fh=[1,2,3]"
        LAST_WIN["Last w observations"]
        PRED1["ŷₜ₊₁"]
        PRED2["ŷₜ₊₂"]
        PRED3["ŷₜ₊₃"]
        
        LAST_WIN --> PRED1
        LAST_WIN --> PRED2
        LAST_WIN --> PRED3
    end
    
    MODEL1 -.->|"Independent"| PRED1
    MODEL2 -.->|"Independent"| PRED2
    MODEL3 -.->|"Independent"| PRED3
```

**Diagram: Direct Strategy - Independent Models per Horizon**

The direct strategy:
- Fits **N separate models** (one for each forecast horizon). [sktime/forecasting/compose/_reduce.py:532-544]()
- Each model directly predicts its target horizon. [sktime/forecasting/compose/_reduce.py:654-678]()
- Predictions are independent (no error accumulation).
- Requires more computational resources but often more accurate.

**Implementation:** `_DirectReducer` class at [sktime/forecasting/compose/_reduce.py:484-768]()

The `windows_identical` parameter controls whether all models use the same number of training observations (True) or use all available data for each horizon (False). [sktime/forecasting/compose/_reduce.py:105-111]()

Sources: [sktime/forecasting/compose/_reduce.py:484-768](), [sktime/forecasting/compose/tests/test_reduce.py:649-678]()

### Multioutput Strategy

The multioutput strategy fits a **single model** that predicts all forecast horizons simultaneously:
- Uses multi-output regressors (e.g., `MultiOutputRegressor` from sklearn). [sktime/forecasting/compose/_reduce.py:34]()
- More efficient than direct strategy for compatible regressors.
- For linear regression, produces identical results to direct strategy.

**Implementation:** `_MultioutputReducer` class at [sktime/forecasting/compose/_reduce.py:770-860]()

Sources: [sktime/forecasting/compose/_reduce.py:770-860](), [sktime/forecasting/compose/tests/test_reduce.py:478-496]()

### DirRec (Hybrid) Strategy

The DirRec strategy combines direct and recursive approaches:
- Fits models that use both past observations and predictions for shorter horizons as inputs for longer horizons. [sktime/forecasting/compose/_reduce.py:1070-1074]()
- Switches to recursive behavior by augmenting the feature set iteratively. [sktime/forecasting/compose/_reduce.py:1174-1188]()

**Implementation:** `_DirRecReducer` class at [sktime/forecasting/compose/_reduce.py:1070-1217]()

Sources: [sktime/forecasting/compose/_reduce.py:1070-1217](), [sktime/forecasting/compose/tests/test_reduce.py:622-643]()

---

## Class Architecture

```mermaid
graph TD
    BaseForecaster["BaseForecaster<br/>(base/BaseForecaster)"]
    BaseWindow["_BaseWindowForecaster<br/>(base/_sktime)"]
    Reducer["_Reducer<br/>Common reduction logic"]
    
    Direct["_DirectReducer<br/>strategy='direct'"]
    Recursive["_RecursiveReducer<br/>strategy='recursive'"]
    Multioutput["_MultioutputReducer<br/>strategy='multioutput'"]
    DirRec["_DirRecReducer<br/>strategy='dirrec'"]
    
    DirectTab["DirectTabularRegressionForecaster"]
    DirectTS["DirectTimeSeriesRegressionForecaster"]
    RecursiveTab["RecursiveTabularRegressionForecaster"]
    RecursiveTS["RecursiveTimeSeriesRegressionForecaster"]
    MultioutputTab["MultioutputTabularRegressionForecaster"]
    MultioutputTS["MultioutputTimeSeriesRegressionForecaster"]
    DirRecTab["DirRecTabularRegressionForecaster"]
    DirRecTS["DirRecTimeSeriesRegressionForecaster"]
    
    MakeReduction["make_reduction()<br/>Factory function"]
    
    BaseForecaster --> BaseWindow
    BaseWindow --> Reducer
    Reducer --> Direct
    Reducer --> Recursive
    Reducer --> Multioutput
    Reducer --> DirRec
    
    Direct --> DirectTab
    Direct --> DirectTS
    Recursive --> RecursiveTab
    Recursive --> RecursiveTS
    Multioutput --> MultioutputTab
    Multioutput --> MultioutputTS
    DirRec --> DirRecTab
    DirRec --> DirRecTS
    
    MakeReduction -.->|"Creates"| DirectTab
    MakeReduction -.->|"Creates"| RecursiveTab
    MakeReduction -.->|"Creates"| MultioutputTab
    MakeReduction -.->|"Creates"| DirRecTab
    
    style Reducer fill:#f9f9f9
    style MakeReduction fill:#f9f9f9
```

**Diagram: Reduction Class Hierarchy**

### Key Classes

- **`_Reducer`** [sktime/forecasting/compose/_reduce.py:219-482](): Base class containing shared logic for all reduction strategies.
  - Handles window management, parameter validation, and common utilities.
  - Implements `_is_predictable()` [sktime/forecasting/compose/_reduce.py:280-286]() and `_predict_quantiles()` [sktime/forecasting/compose/_reduce.py:288-305]().
  
- **`_DirectReducer`** [sktime/forecasting/compose/_reduce.py:484-768](): Implements direct strategy with `requires-fh-in-fit=True`.

- **`_RecursiveReducer`** [sktime/forecasting/compose/_reduce.py:862-1067](): Implements recursive strategy with iterative prediction.

- **`_MultioutputReducer`** [sktime/forecasting/compose/_reduce.py:770-860](): Implements multioutput strategy.

- **`_DirRecReducer`** [sktime/forecasting/compose/_reduce.py:1070-1217](): Implements hybrid strategy.

### Public API Classes

The public API provides convenience classes combining strategies with scitype:

**Tabular Regressor** (for sklearn regressors):
- `DirectTabularRegressionForecaster` [sktime/forecasting/compose/_reduce.py:1229-1256]()
- `RecursiveTabularRegressionForecaster` [sktime/forecasting/compose/_reduce.py:1307-1334]()
- `MultioutputTabularRegressionForecaster` [sktime/forecasting/compose/_reduce.py:1385-1412]()
- `DirRecTabularRegressionForecaster` [sktime/forecasting/compose/_reduce.py:1463-1490]()

**Time-Series Regressor** (for sktime regressors):
- `DirectTimeSeriesRegressionForecaster` [sktime/forecasting/compose/_reduce.py:1268-1295]()
- `RecursiveTimeSeriesRegressionForecaster` [sktime/forecasting/compose/_reduce.py:1346-1373]()
- `MultioutputTimeSeriesRegressionForecaster` [sktime/forecasting/compose/_reduce.py:1424-1451]()
- `DirRecTimeSeriesRegressionForecaster` [sktime/forecasting/compose/_reduce.py:1502-1529]()

Sources: [sktime/forecasting/compose/_reduce.py:16-29](), [sktime/forecasting/compose/_reduce.py:1220-1534]()

---

## Sliding Window Transformation

The sliding window transformation is the core mechanism that converts time series into supervised learning format.

```mermaid
graph TD
    subgraph "Input Time Series"
        Y["y = [1, 2, 3, 4, 5, 6, 7, 8, 9]<br/>X = optional exogenous"]
    end
    
    subgraph "Sliding Window Parameters"
        WL["window_length = 3"]
        FH["fh = [1, 2]"]
    end
    
    subgraph "Transformation Process"
        CONCAT["Concatenate y and X"]
        SLIDE["Slide window across data"]
        EXTRACT["Extract features (past w)<br/>and targets (future fh)"]
    end
    
    subgraph "Output Format"
        XT["Xt (features):<br/>[[1,2,3], [2,3,4], [3,4,5], ...]"]
        YT["yt (targets):<br/>[[4,5], [5,6], [6,7], ...]"]
    end
    
    Y --> CONCAT
    WL --> SLIDE
    FH --> EXTRACT
    CONCAT --> SLIDE --> EXTRACT
    EXTRACT --> XT
    EXTRACT --> YT
    
    style EXTRACT fill:#f9f9f9
```

**Diagram: Sliding Window Transformation Process**

### Transformation Details

The function `_sliding_window_transform()` [sktime/forecasting/compose/_reduce.py:68-149]() performs the transformation.

**Parameters:**
- `y`: Target time series (pd.Series). [sktime/forecasting/compose/_reduce.py:83-84]()
- `window_length`: Number of lagged observations to use as features. [sktime/forecasting/compose/_reduce.py:85-86]()
- `fh`: Forecasting horizon (must be relative and out-of-sample). [sktime/forecasting/compose/_reduce.py:87-88]()
- `X`: Optional exogenous variables. [sktime/forecasting/compose/_reduce.py:89-90]()
- `transformers`: Optional list of transformers for feature engineering (global pooling only). [sktime/forecasting/compose/_reduce.py:91-97]()
- `scitype`: Either `"tabular-regressor"` or `"time-series-regressor"`. [sktime/forecasting/compose/_reduce.py:101-104]()
- `pooling`: Either `"local"` or `"global"`. [sktime/forecasting/compose/_reduce.py:98-100]()

**Returns:**
- `yt`: Target array. [sktime/forecasting/compose/_reduce.py:114-115]()
- `Xt`: Feature array. [sktime/forecasting/compose/_reduce.py:116-119]()

Sources: [sktime/forecasting/compose/_reduce.py:68-149](), [sktime/forecasting/compose/tests/test_reduce.py:159-200]()

### Local vs Global Sliding Window

**Local pooling** (`_sliding_window_transform_local`) [sktime/forecasting/compose/_reduce.py:152-193]():
- Creates windows independently for each time series.
- Fits separate models per instance (default behavior).

**Global pooling** (`_sliding_window_transform_global`) [sktime/forecasting/compose/_reduce.py:196-217]():
- Creates windows across all time series.
- Fits a single model for all instances.
- Requires `transformers` parameter (e.g., `WindowSummarizer`) to generate features. [sktime/forecasting/compose/_reduce.py:131-132]()

Sources: [sktime/forecasting/compose/_reduce.py:152-217](), [sktime/forecasting/compose/tests/test_reduce_global.py:283-314]()

---

## Global Forecasting and Pooling

Global forecasting enables training a single model across multiple time series.

### Pooling Configuration

The `pooling` parameter controls the behavior:

**Local Pooling** (`pooling="local"`):
- Default behavior. [sktime/forecasting/compose/_reduce.py:133]()
- Separate models per time series instance.

**Global Pooling** (`pooling="global"`):
- Single model across all instances. [sktime/forecasting/compose/_reduce.py:130]()
- Requires `transformers` parameter for feature engineering. [sktime/forecasting/compose/_reduce.py:131]()
- `window_length` is inferred from transformers. [sktime/forecasting/compose/_reduce.py:546-550]()

Sources: [sktime/forecasting/compose/_reduce.py:240-251](), [sktime/forecasting/compose/tests/test_reduce_global.py:157-177]()

---

## Factory Function: make_reduction()

The `make_reduction()` factory function provides a convenient way to create reduction forecasters. [sktime/forecasting/compose/_reduce.py:1536-1629]()

```mermaid
graph TD
    MR["make_reduction()"]
    
    subgraph "Input Parameters"
        EST["estimator"]
        STRAT["strategy<br/>(direct/recursive/multioutput/dirrec)"]
        SCI["scitype<br/>(tabular-regressor/time-series-regressor/infer)"]
        WL["window_length"]
        TRANS["transformers"]
        POOL["pooling"]
    end
    
    subgraph "Scitype Inference"
        INFER["scitype='infer'"]
        CHECK_SK["is_sklearn_estimator()"]
        CHECK_SKT["is_scitype('regressor')"]
        RESULT["Inferred scitype"]
    end
    
    subgraph "Registry Lookup"
        REG["_REGISTRY mapping<br/>(scitype, strategy) -> Class"]
    end
    
    subgraph "Output"
        INSTANCE["Instantiated Forecaster<br/>(e.g., DirectTabularRegressionForecaster)"]
    end
    
    EST --> MR
    STRAT --> MR
    SCI --> MR
    WL --> MR
    TRANS --> MR
    POOL --> MR
    
    MR --> INFER
    INFER --> CHECK_SK
    INFER --> CHECK_SKT
    CHECK_SK --> RESULT
    CHECK_SKT --> RESULT
    
    MR --> REG
    RESULT --> REG
    STRAT --> REG
    
    REG --> INSTANCE
    
    style MR fill:#f9f9f9
    style REG fill:#f9f9f9
```

**Diagram: make_reduction() Factory Function Flow**

### Scitype Inference

When `scitype="infer"`, the function automatically detects the estimator type:
1. Check if `estimator` is an sklearn estimator. [sktime/forecasting/compose/_reduce.py:1584]()
2. Check if `estimator` is sktime regressor. [sktime/forecasting/compose/_reduce.py:1586]()

The inference logic is at [sktime/forecasting/compose/_reduce.py:1582-1596]().

### Registry Mapping

The `_REGISTRY` at [sktime/forecasting/compose/_reduce.py:1220-1227]() maps (scitype, strategy) pairs to classes.

Sources: [sktime/forecasting/compose/_reduce.py:1536-1629](), [sktime/forecasting/compose/tests/test_reduce.py:404-466]()

---

## Probabilistic Forecasting Support

Reduction forecasters support probabilistic forecasting through integration with **skpro** probabilistic regressors.

### Probabilistic Capability

The capability is detected via the estimator's tags: [sktime/forecasting/compose/_reduce.py:263-276]()

```python
if hasattr(estimator, "get_tags"):
    _est_type = estimator.get_tag("object_type", "regressor", False)
else:
    _est_type = "regressor"

# Enable probabilistic mode for regressor_proba
self.set_tags(**{"capability:pred_int": _est_type == "regressor_proba"})
```

### Quantile Prediction Implementation

The `_predict_quantiles()` method [sktime/forecasting/compose/_reduce.py:288-305]() handles quantile forecasting by delegating to the underlying regressor.

Sources: [sktime/forecasting/compose/_reduce.py:263-276](), [sktime/forecasting/compose/_reduce.py:288-305](), [sktime/forecasting/compose/tests/test_reduce.py:714-726]()

---

## Exogenous Variables (X) Support

All reduction strategies support exogenous variables (X) that provide additional context for forecasting.

### X Treatment in Reduction

**During Training:**
- X values are concatenated with y values via `_concat_y_X()`. [sktime/forecasting/compose/_reduce.py:51-58]()

**During Prediction:**
- The forecasters validate X consistency: [sktime/forecasting/compose/_reduce.py:663-666]()

```python
if self._X is not None and X is None:
    raise ValueError(
        "`X` must be passed to `predict` if `X` is given in `fit`."
    )
```

Sources: [sktime/forecasting/compose/_reduce.py:51-58](), [sktime/forecasting/compose/_reduce.py:663-666](), [sktime/forecasting/compose/tests/test_reduce.py:765-802]()

---

## Key Implementation Details

### Handling Missing Values

The `_is_predictable()` method [sktime/forecasting/compose/_reduce.py:280-286]() checks if valid predictions can be made:

```python
def _is_predictable(self, last_window):
    return (
        len(last_window) == self.window_length_
        and np.sum(np.isnan(last_window)) == 0
        and np.sum(np.isinf(last_window)) == 0
    )
```

### Timezone Awareness

Reduction forecasters handle timezone-aware datetime indices correctly: [sktime/forecasting/compose/_reduce.py:439-442]()

```python
if isinstance(cutoff, pd.DatetimeIndex):
    if cutoff.tzinfo is not None:
        index_range = index_range.tz_localize(cutoff.tzinfo)
```

Sources: [sktime/forecasting/compose/_reduce.py:280-286](), [sktime/forecasting/compose/_reduce.py:439-442](), [sktime/forecasting/compose/tests/test_reduce_global.py:320-364]()

---

## `skforecast` and `VARReduce` Wrappers

`sktime` provides wrappers for external libraries and specialized reduction models.

### `SkforecastAutoreg`

The `SkforecastAutoreg` class [sktime/forecasting/compose/_skforecast_reduce.py:14-15]() acts as an adapter for `skforecast.ForecasterAutoreg`, allowing its use within the `sktime` framework. This enables leveraging `skforecast`'s reduction capabilities, which are built around `sklearn` regressors and offer features like lag selection, exogenous variable handling, and transformations.

**Key Parameters:**
- `regressor`: An `sklearn`-compatible regressor. [sktime/forecasting/compose/_skforecast_reduce.py:19-20]()
- `lags`: Specifies the lags to use as predictors. Can be an `int`, `list`, `numpy.ndarray`, or `range`. [sktime/forecasting/compose/_skforecast_reduce.py:21-27]()
- `transformer_y`: Optional transformer for the target variable `y`. [sktime/forecasting/compose/_skforecast_reduce.py:28-33]()
- `transformer_exog`: Optional transformer for exogenous variables `X`. [sktime/forecasting/compose/_skforecast_reduce.py:34-38]()
- `differentiation`: Order of differencing applied to the time series. [sktime/forecasting/compose/_skforecast_reduce.py:42-47]()

**Capabilities:**
- Supports both univariate and multivariate forecasting.
- Handles exogenous features.
- Provides `predict_interval` and `predict_quantiles` capabilities. [sktime/forecasting/compose/_skforecast_reduce.py:130-131]()

Sources: [sktime/forecasting/compose/_skforecast_reduce.py:14-15](), [sktime/forecasting/compose/_skforecast_reduce.py:137-155]()

### `VARReduce`

The `VARReduce` class [sktime/forecasting/var_reduce.py:12-13]() implements a generalized Vector Autoregression (VAR) model by combining tabularization with a `scikit-learn` regressor. It transforms multivariate time series data into a supervised learning problem by creating lagged features for each series.

**Core Mechanism:**
1.  **Tabularization:** For each time step and each time series, lagged values are generated based on the `lags` parameter. [sktime/forecasting/var_reduce.py:40-59]()
2.  **Regression:** The chosen `regressor` (defaulting to `LinearRegression`) is fitted with the current time series values as targets and the lagged features as predictors. [sktime/forecasting/var_reduce.py:61-66]()

**Key Parameters:**
-   `lags`: The number of lagged values to include for each time series. [sktime/forecasting/var_reduce.py:97-98]()
-   `regressor`: Any `scikit-learn`-compatible regressor (e.g., `Lasso`, `Ridge`, `ElasticNet`). [sktime/forecasting/var_reduce.py:99-100]()

**Attributes after fitting:**
-   `coefficients_`: The estimated coefficients (if the regressor has a `coef_` attribute). [sktime/forecasting/var_reduce.py:104-106]()
-   `intercept_`: The intercept for each time series (if the regressor has an `intercept_` attribute). [sktime/forecasting/var_reduce.py:107-109]()
-   `num_series`: The number of time series in the input data. [sktime/forecasting/var_reduce.py:110-111]()
-   `var_names`: The names of the time series. [sktime/forecasting/var_reduce.py:112-113]()

Sources: [sktime/forecasting/var_reduce.py:12-13](), [sktime/forecasting/var_reduce.py:139-142](), [sktime/forecasting/var_reduce.py:157-165]()

---

# Page: Ensemble Forecasting

# Ensemble Forecasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/related_software.rst](docs/source/related_software.rst)
- [sktime/base/_meta.py](sktime/base/_meta.py)
- [sktime/datatypes/_adapter/gluonts.py](sktime/datatypes/_adapter/gluonts.py)
- [sktime/datatypes/_adapter/tests/test_gluonts.py](sktime/datatypes/_adapter/tests/test_gluonts.py)
- [sktime/forecasting/base/_meta.py](sktime/forecasting/base/_meta.py)
- [sktime/forecasting/compose/_bagging.py](sktime/forecasting/compose/_bagging.py)
- [sktime/forecasting/compose/_column_ensemble.py](sktime/forecasting/compose/_column_ensemble.py)
- [sktime/forecasting/compose/_ensemble.py](sktime/forecasting/compose/_ensemble.py)
- [sktime/forecasting/compose/_grouped.py](sktime/forecasting/compose/_grouped.py)
- [sktime/forecasting/compose/_hierarchy_ensemble.py](sktime/forecasting/compose/_hierarchy_ensemble.py)
- [sktime/forecasting/compose/_stack.py](sktime/forecasting/compose/_stack.py)
- [sktime/forecasting/compose/_transform_select_forecaster.py](sktime/forecasting/compose/_transform_select_forecaster.py)
- [sktime/forecasting/compose/tests/test_hierarchy_ensemble.py](sktime/forecasting/compose/tests/test_hierarchy_ensemble.py)
- [sktime/forecasting/conformal.py](sktime/forecasting/conformal.py)
- [sktime/forecasting/naive/_naive.py](sktime/forecasting/naive/_naive.py)
- [sktime/forecasting/online_learning/_online_ensemble.py](sktime/forecasting/online_learning/_online_ensemble.py)
- [sktime/forecasting/online_learning/_prediction_weighted_ensembler.py](sktime/forecasting/online_learning/_prediction_weighted_ensembler.py)
- [sktime/forecasting/reconcile.py](sktime/forecasting/reconcile.py)
- [sktime/forecasting/squaring_residuals.py](sktime/forecasting/squaring_residuals.py)
- [sktime/forecasting/tests/test_interval_wrappers.py](sktime/forecasting/tests/test_interval_wrappers.py)
- [sktime/forecasting/tests/test_reconcile.py](sktime/forecasting/tests/test_reconcile.py)
- [sktime/forecasting/theta.py](sktime/forecasting/theta.py)
- [sktime/transformations/tests/test_optionalpassthrough.py](sktime/transformations/tests/test_optionalpassthrough.py)

</details>



Ensemble forecasting combines predictions from multiple base forecasters to improve accuracy and robustness. sktime implements several ensemble strategies: simple aggregation (`EnsembleForecaster`), automated weight optimization (`AutoEnsembleForecaster`), meta-learning (`StackingForecaster`), per-column ensembling (`ColumnEnsembleForecaster`), hierarchical ensembling (`HierarchyEnsembleForecaster`), model selection (`MultiplexForecaster`), and online learning (`OnlineEnsembleForecaster`).

## Overview of Ensemble Forecasting

All ensemble forecasters inherit from `_HeterogenousEnsembleForecaster` in [sktime/forecasting/base/_meta.py:13-148](), which extends both `_HeterogenousMetaEstimator` and `BaseForecaster`. This base class provides common functionality for managing collections of forecasters and handling parallel execution.

```mermaid
graph TB
    subgraph "Ensemble Forecaster Classes"
        HEF["_HeterogenousEnsembleForecaster<br/>sktime/forecasting/base/_meta.py"]
        EF["EnsembleForecaster<br/>sktime/forecasting/compose/_ensemble.py:276"]
        AEF["AutoEnsembleForecaster<br/>sktime/forecasting/compose/_ensemble.py:37"]
        SF["StackingForecaster<br/>sktime/forecasting/compose/_stack.py:17"]
        CEF["ColumnEnsembleForecaster<br/>sktime/forecasting/compose/_column_ensemble.py:17"]
        HIER["HierarchyEnsembleForecaster<br/>sktime/forecasting/compose/_hierarchy_ensemble.py:18"]
        MF["MultiplexForecaster<br/>sktime/forecasting/compose/_transform_select_forecaster.py:14"]
        OEF["OnlineEnsembleForecaster<br/>sktime/forecasting/online_learning/_online_ensemble.py:13"]
    end
    
    HEF --> EF
    HEF --> AEF
    HEF --> SF
    HEF --> CEF
    HEF --> HIER
    HEF --> MF
    EF --> OEF
    
    subgraph "Core Methods"
        FIT["_fit_forecasters()<br/>sktime/forecasting/base/_meta.py:103-126"]
        PRED["_predict_forecasters()<br/>sktime/forecasting/base/_meta.py:127-131"]
        UPD["_update()<br/>sktime/forecasting/base/_meta.py:133-148"]
    end
    
    HEF --> FIT
    HEF --> PRED
    HEF --> UPD
    
    subgraph "VALID_AGG_FUNCS"
        MEAN["mean: np.mean / np.average"]
        MEDIAN["median: np.median / _weighted_median"]
        MIN["min: np.min / _weighted_min"]
        MAX["max: np.max / _weighted_max"]
        GMEAN["gmean: gmean / _weighted_geometric_mean"]
    end
    
    EF --> MEAN
    EF --> MEDIAN
    EF --> MIN
    EF --> MAX
    EF --> GMEAN
```

Sources:
- [sktime/forecasting/base/_meta.py:13-148]()
- [sktime/forecasting/compose/_ensemble.py:1-490]()
- [sktime/base/_meta.py:1-1007]()
- [sktime/forecasting/compose/_transform_select_forecaster.py:1-251]()
- [sktime/forecasting/online_learning/_online_ensemble.py:1-143]()
- [sktime/forecasting/compose/_column_ensemble.py:1-440]()
- [sktime/forecasting/compose/_hierarchy_ensemble.py:1-834]()
- [sktime/forecasting/compose/_stack.py:1-214]()

## Basic Ensemble Forecasting

### EnsembleForecaster

`EnsembleForecaster` at [sktime/forecasting/compose/_ensemble.py:276-448]() aggregates predictions from multiple forecasters using a specified aggregation function. The aggregation functions are defined in `VALID_AGG_FUNCS` at [sktime/forecasting/compose/_ensemble.py:28-34]().

```mermaid
graph TB
    subgraph "EnsembleForecaster._fit"
        F1["forecasters parameter"]
        F2["_parse_fc_multiplicities()<br/>sktime/forecasting/compose/_ensemble.py:348-369"]
        F3["_fit_forecasters()<br/>sktime/forecasting/base/_meta.py:103-126"]
        F1 --> F2
        F2 --> F3
    end
    
    subgraph "EnsembleForecaster._predict"
        P1["_predict_forecasters()<br/>sktime/forecasting/base/_meta.py:127-131"]
        P2["pd.concat()<br/>sktime/forecasting/compose/_ensemble.py:406"]
        P3["groupby + agg()<br/>sktime/forecasting/compose/_ensemble.py:408-415"]
        P4["_aggregate()<br/>sktime/forecasting/compose/_ensemble.py:450-474"]
        P5["_check_aggfunc()<br/>sktime/forecasting/compose/_ensemble.py:477-481"]
        P1 --> P2
        P2 --> P3
        P3 --> P4
        P4 --> P5
    end
    
    subgraph "VALID_AGG_FUNCS Dictionary"
        M["mean: np.mean / np.average"]
        MED["median: np.median / _weighted_median"]
        MIN["min: np.min / _weighted_min"]
        MAX["max: np.max / _weighted_max"]
        GM["gmean: scipy.stats.gmean / _weighted_geometric_mean"]
    end
    
    P5 --> M
    P5 --> MED
    P5 --> MIN
    P5 --> MAX
    P5 --> GM
```

Parameters:
- `forecasters`: list of estimator, `(str, estimator)`, or `(str, estimator, count)` tuples. If `count` is provided, the estimator is replicated that many times [sktime/forecasting/compose/_ensemble.py:286-291]()
- `aggfunc`: str in `{'mean', 'median', 'min', 'max', 'gmean'}`. Default is `'mean'` [sktime/forecasting/compose/_ensemble.py:297]()
- `weights`: list of floats for weighted aggregation [sktime/forecasting/compose/_ensemble.py:299]()
- `n_jobs`: int for parallel execution via joblib [sktime/forecasting/compose/_ensemble.py:293-296]()

The `_parse_fc_multiplicities()` method at [sktime/forecasting/compose/_ensemble.py:348-369]() handles the `(str, estimator, count)` tuple format by expanding it into multiple `(str, estimator)` tuples.

Sources:
- [sktime/forecasting/compose/_ensemble.py:276-482]()
- [sktime/forecasting/base/_meta.py:103-131]()

### AutoEnsembleForecaster

`AutoEnsembleForecaster` at [sktime/forecasting/compose/_ensemble.py:37-256]() automatically computes optimal weights for ensemble forecasters. It supports two methods: `feature-importance` and `inverse-variance`.

```mermaid
graph TB
    subgraph "AutoEnsembleForecaster._fit"
        S1["temporal_train_test_split()<br/>sktime/forecasting/compose/_ensemble.py:157-162"]
        S2["_fit_forecasters() on train<br/>sktime/forecasting/compose/_ensemble.py:166"]
        S3["_predict_forecasters() on test<br/>sktime/forecasting/compose/_ensemble.py:172"]
        
        S1 --> S2
        S2 --> S3
        
        subgraph "method='feature-importance'"
            FI1["check_regressor()<br/>sktime/forecasting/compose/_ensemble.py:176-178"]
            FI2["regressor_.fit(X_meta, y_test)<br/>sktime/forecasting/compose/_ensemble.py:181"]
            FI3["_get_weights(regressor_)<br/>sktime/forecasting/compose/_ensemble.py:182-184, 258-273"]
            FI1 --> FI2
            FI2 --> FI3
        end
        
        subgraph "method='inverse-variance'"
            IV1["1 / np.var(y_test - y_pred_test)<br/>sktime/forecasting/compose/_ensemble.py:190-195"]
            IV2["standardize: inv_var / sum<br/>sktime/forecasting/compose/_ensemble.py:197"]
            IV1 --> IV2
        end
        
        S3 --> FI1
        S3 --> IV1
        
        FI3 --> RF["_fit_forecasters() on full y<br/>sktime/forecasting/compose/_ensemble.py:204"]
        IV2 --> RF
    end
    
    subgraph "AutoEnsembleForecaster._predict"
        P1["_predict_forecasters()<br/>sktime/forecasting/compose/_ensemble.py:220"]
        P2["np.average(x, weights=weights_)<br/>sktime/forecasting/compose/_ensemble.py:222"]
        P1 --> P2
    end
    
    subgraph "_get_weights function"
        GW1["Check feature_importances_<br/>sktime/forecasting/compose/_ensemble.py:260-261"]
        GW2["Check coef_<br/>sktime/forecasting/compose/_ensemble.py:263-264"]
        GW3["Avoid ZeroDivisionError<br/>sktime/forecasting/compose/_ensemble.py:271-272"]
        GW1 --> GW3
        GW2 --> GW3
    end
```

Parameters:
- `forecasters`: list of `(str, estimator)` tuples [sktime/forecasting/compose/_ensemble.py:48-49]()
- `method`: str, `"feature-importance"` or `"inverse-variance"`. Default is `"feature-importance"` [sktime/forecasting/compose/_ensemble.py:51-60]()
- `regressor`: sklearn-like regressor or None. If None, uses `GradientBoostingRegressor(max_depth=5)`. Can be sklearn.Pipeline [sktime/forecasting/compose/_ensemble.py:62-66]()
- `test_size`: int or float for internal train-test split. Default is 0.25 [sktime/forecasting/compose/_ensemble.py:67-71]()

The `_get_weights()` function at [sktime/forecasting/compose/_ensemble.py:258-273]() extracts weights from `feature_importances_` or `coef_` attributes of the fitted regressor. For sklearn.Pipeline, it extracts the last step at [sktime/forecasting/compose/_ensemble.py:180-184]().

Attributes:
- `regressor_`: fitted regressor used for weight computation [sktime/forecasting/compose/_ensemble.py:81-82]()
- `weights_`: np.array of computed weights [sktime/forecasting/compose/_ensemble.py:83-85]()

Sources:
- [sktime/forecasting/compose/_ensemble.py:37-273]()
- [sktime/split.py:19]()
- [sktime/utils/validation/forecasting.py:26]()

## Specialized Ensemble Methods

### StackingForecaster

`StackingForecaster` at [sktime/forecasting/compose/_stack.py:17-195]() uses a meta-model (regressor) to combine predictions from base forecasters. It requires `fh` in `fit()` because it needs to perform an internal train-validation split to train the meta-model.

```mermaid
graph TB
    subgraph "StackingForecaster._fit"
        F1["SingleWindowSplitter(fh=inner_fh)<br/>sktime/forecasting/compose/_stack.py:117"]
        F2["split y into y_train, y_test<br/>sktime/forecasting/compose/_stack.py:118-127"]
        F3["_fit_forecasters(forecasters, y_train)<br/>sktime/forecasting/compose/_stack.py:129"]
        F4["_predict_forecasters(fh, X_test)<br/>sktime/forecasting/compose/_stack.py:130"]
        F5["X_meta = np.column_stack(y_preds)<br/>sktime/forecasting/compose/_stack.py:133"]
        F6["regressor_.fit(X_meta, y_meta)<br/>sktime/forecasting/compose/_stack.py:136"]
        F7["_fit_forecasters(forecasters, y)<br/>sktime/forecasting/compose/_stack.py:139"]
        
        F1 --> F2
        F2 --> F3
        F3 --> F4
        F4 --> F5
        F5 --> F6
        F6 --> F7
    end
    
    subgraph "StackingForecaster._predict"
        P1["_predict_forecasters(fh, X)<br/>sktime/forecasting/compose/_stack.py:177"]
        P2["y_preds = np.column_stack()<br/>sktime/forecasting/compose/_stack.py:177"]
        P3["regressor_.predict(y_preds)<br/>sktime/forecasting/compose/_stack.py:178"]
        P4["pd.Series with cutoff index<br/>sktime/forecasting/compose/_stack.py:180-181"]
        
        P1 --> P2
        P2 --> P3
        P3 --> P4
    end
    
    subgraph "check_regressor"
        CR["check_regressor()<br/>sktime/utils/validation/forecasting.py:26"]
        GBR["Default: GradientBoostingRegressor(max_depth=5)"]
        CR --> GBR
    end
    
    F6 --> CR
```

Parameters:
- `forecasters`: list of `(str, estimator)` tuples [sktime/forecasting/compose/_stack.py:25-26]()
- `regressor`: sklearn-like regressor or None. If None, uses `GradientBoostingRegressor(max_depth=5)`. Can be sklearn.Pipeline [sktime/forecasting/compose/_stack.py:27-32]()
- `random_state`: int, RandomState or None [sktime/forecasting/compose/_stack.py:33]()
- `n_jobs`: int for parallel execution [sktime/forecasting/compose/_stack.py:34-38]()

Tag: `requires-fh-in-fit: True` at [sktime/forecasting/compose/_stack.py:69]()

Attributes:
- `regressor_`: fitted meta-model [sktime/forecasting/compose/_stack.py:42-43]()

The `_update()` method at [sktime/forecasting/compose/_stack.py:143-160]() warns that updating the final regressor is not implemented.

Sources:
- [sktime/forecasting/compose/_stack.py:17-214]()
- [sktime/split.py:12]()
- [sktime/utils/validation/forecasting.py:26]()

### ColumnEnsembleForecaster

`ColumnEnsembleForecaster` at [sktime/forecasting/compose/_column_ensemble.py:17-425]() applies different forecasters to different columns of multivariate time series. It uses `_ColumnEstimator` mixin from [sktime/base/_meta.py:824-1007]().

```mermaid
graph TB
    subgraph "ColumnEnsembleForecaster Structure"
        CE["ColumnEnsembleForecaster"]
        HEF["_HeterogenousEnsembleForecaster"]
        COL["_ColumnEstimator"]
        CE --> HEF
        CE --> COL
    end
    
    subgraph "ColumnEnsembleForecaster._fit"
        F1["_check_forecasters(y)<br/>sktime/forecasting/compose/_column_ensemble.py:184, 370-395"]
        F2["Loop over forecasters<br/>sktime/forecasting/compose/_column_ensemble.py:189-195"]
        F3["_coerce_to_pd_index(index)<br/>sktime/base/_meta.py:856-895"]
        F4["forecaster.fit(y.loc[:, pd_index])<br/>sktime/forecasting/compose/_column_ensemble.py:194"]
        
        F1 --> F2
        F2 --> F3
        F3 --> F4
    end
    
    subgraph "Index Handling"
        IDX1["int: column iloc"]
        IDX2["str: column name"]
        IDX3["list: multiple columns"]
        IDX4["pd.Index: column subset"]
    end
    
    F3 --> IDX1
    F3 --> IDX2
    F3 --> IDX3
    F3 --> IDX4
    
    subgraph "ColumnEnsembleForecaster._predict"
        P1["_by_column('predict', fh, X)<br/>sktime/forecasting/compose/_column_ensemble.py:242, sktime/base/_meta.py:905-942"]
        P2["Iterate forecasters"]
        P3["pd.concat predictions"]
        
        P1 --> P2
        P2 --> P3
    end
```

Parameters:
- `forecasters`: If single `BaseForecaster`, applies clones to all columns. If list of `(str, estimator, index)` tuples, applies each forecaster to specified columns [sktime/forecasting/compose/_column_ensemble.py:33-40]()
  - Index can be: int (column iloc), str (column name), list thereof, or pd.Index [sktime/forecasting/compose/_column_ensemble.py:23-24]()

Key methods from `_ColumnEstimator`:
- `_coerce_to_pd_index()` at [sktime/base/_meta.py:856-895](): converts various index formats to pd.Index
- `_by_column()` at [sktime/base/_meta.py:905-942](): applies method to each forecaster and combines results
- `_check_col_estimators()` at [sktime/base/_meta.py:944-1007](): validates forecaster-column assignments

Tags are dynamically set based on component forecasters at [sktime/forecasting/compose/_column_ensemble.py:123-138]().

Internal attributes:
- `_forecasters`: property returning list of `(name, forecaster)` tuples [sktime/forecasting/compose/_column_ensemble.py:155-166]()
- `forecasters_`: fitted forecasters as `(name, forecaster, index)` tuples [sktime/forecasting/compose/_column_ensemble.py:115]()

Sources:
- [sktime/forecasting/compose/_column_ensemble.py:17-440]()
- [sktime/base/_meta.py:824-1007]()

### HierarchyEnsembleForecaster

`HierarchyEnsembleForecaster` at [sktime/forecasting/compose/_hierarchy_ensemble.py:18-559]() applies different forecasters to hierarchical levels or nodes. It uses `Aggregator` from [sktime/transformations/hierarchical/aggregate.py:14]() to add total levels if needed.

```mermaid
graph TB
    subgraph "HierarchyEnsembleForecaster._fit"
        F1["_aggregate(y) if needed<br/>sktime/forecasting/compose/_hierarchy_ensemble.py:235-243"]
        F2["_check_forecasters(y, z)<br/>sktime/forecasting/compose/_hierarchy_ensemble.py:247, 470-516"]
        F3["_ensure_clone(forecasters_)<br/>sktime/forecasting/compose/_hierarchy_ensemble.py:248"]
        
        F1 --> F2
        F2 --> F3
        
        subgraph "by='level'"
            L1["_get_hier_dict(z)<br/>sktime/forecasting/compose/_hierarchy_ensemble.py:260-331"]
            L2["parallelize(_level_fit)<br/>sktime/forecasting/compose/_hierarchy_ensemble.py:263-269"]
            L3["_level_fit(forecaster, level)<br/>sktime/forecasting/compose/_hierarchy_ensemble.py:561-588"]
        end
        
        subgraph "by='node'"
            N1["_get_node_dict(z)<br/>sktime/forecasting/compose/_hierarchy_ensemble.py:278, 333-392"]
            N2["parallelize(_node_fit)<br/>sktime/forecasting/compose/_hierarchy_ensemble.py:281-287"]
            N3["_node_fit(node, df)<br/>sktime/forecasting/compose/_hierarchy_ensemble.py:591-602"]
        end
        
        F3 --> L1
        F3 --> N1
        L1 --> L2
        N1 --> N2
        L2 --> L3
        N2 --> N3
    end
    
    subgraph "HierarchyEnsembleForecaster._predict"
        P1["parallelize(_predict_one_forecaster)<br/>sktime/forecasting/compose/_hierarchy_ensemble.py:458-464"]
        P2["pd.concat + sort_index<br/>sktime/forecasting/compose/_hierarchy_ensemble.py:466-468"]
        
        P1 --> P2
    end
    
    subgraph "Helper Functions"
        AGG["Aggregator().fit_transform()<br/>sktime/forecasting/reconcile.py:179-181"]
        CHK["_check_index_no_total()<br/>sktime/forecasting/compose/_grouped.py:14"]
        PAR["parallelize()<br/>sktime/utils/parallel.py:14"]
    end
```

Parameters:
- `forecasters`: If single `BaseForecaster`, replicates across levels/nodes. If list of `(name, forecaster, level/node)` tuples [sktime/forecasting/compose/_hierarchy_ensemble.py:40-46]()
  - For `by='level'`: level is int >= 0 where 0 is topmost [sktime/forecasting/compose/_hierarchy_ensemble.py:25-26]()
  - For `by='node'`: node is tuple or list of tuples [sktime/forecasting/compose/_hierarchy_ensemble.py:26-28]()
- `by`: str, `'level'` or `'node'` [sktime/forecasting/compose/_hierarchy_ensemble.py:48-52]()
- `default`: `BaseForecaster` or None for unassigned levels/nodes [sktime/forecasting/compose/_hierarchy_ensemble.py:54-56]()
- `backend` / `backend_params`: for parallelization via `parallelize()` [sktime/forecasting/compose/_hierarchy_ensemble.py:58-100]()

The `_get_hier_dict()` at [sktime/forecasting/compose/_hierarchy_ensemble.py:293-331]() creates a dict mapping levels to MultiIndex. The `_get_node_dict()` at [sktime/forecasting/compose/_hierarchy_ensemble.py:333-392]() creates dicts for node-based assignment.

Tags: `y_inner_mtype` and `X_inner_mtype` restricted to hierarchical mtypes at [sktime/forecasting/compose/_hierarchy_ensemble.py:150-151]()

Attributes:
- `fitted_list_`: list of `(forecaster, index)` tuples tracking fitted forecasters [sktime/forecasting/compose/_hierarchy_ensemble.py:249]()

Sources:
- [sktime/forecasting/compose/_hierarchy_ensemble.py:18-834]()
- [sktime/forecasting/reconcile.py:179-181]()
- [sktime/forecasting/compose/_grouped.py:14]()
- [sktime/utils/parallel.py:14]()

### MultiplexForecaster

`MultiplexForecaster` at [sktime/forecasting/compose/_transform_select_forecaster.py:14-251]() selects a single forecaster from a set of candidate forecasters. It uses `_DelegatedForecaster` to delegate all methods to the selected forecaster.

```mermaid
graph TB
    subgraph "MultiplexForecaster Structure"
        MF["MultiplexForecaster"]
        HME["_HeterogenousMetaEstimator"]
        DF["_DelegatedForecaster"]
        MF --> HME
        MF --> DF
    end
    
    subgraph "Selection Logic"
        INIT["__init__(forecasters, selected_forecaster)"]
        CHECK["_check_selected_forecaster()<br/>sktime/forecasting/compose/_transform_select_forecaster.py:144-152"]
        SET["_set_forecaster()<br/>sktime/forecasting/compose/_transform_select_forecaster.py:208-217"]
        CLONE["forecaster_.clone()"]
        
        INIT --> CHECK
        CHECK --> SET
        SET --> CLONE
    end
    
    subgraph "Delegation"
        ATTR["_delegate_name = 'forecaster_'<br/>sktime/forecasting/compose/_transform_select_forecaster.py:103"]
        METHODS["fit, predict, update, etc.<br/>delegated to forecaster_"]
        
        ATTR --> METHODS
    end
    
    subgraph "Dunder Methods"
        OR["__or__() for | operator<br/>sktime/forecasting/compose/_transform_select_forecaster.py:154-181"]
        ROR["__ror__() for reverse |<br/>sktime/forecasting/compose/_transform_select_forecaster.py:183-206"]
        DUNDER["_dunder_concat()<br/>sktime/base/_meta.py:474-585"]
        
        OR --> DUNDER
        ROR --> DUNDER
    end
```

Parameters:
- `forecasters`: list of forecasters or `(str, forecaster)` tuples [sktime/forecasting/compose/_transform_select_forecaster.py:35-38]()
- `selected_forecaster`: str or None. If None, uses first forecaster [sktime/forecasting/compose/_transform_select_forecaster.py:40-47]()

The `_set_forecaster()` method at [sktime/forecasting/compose/_transform_select_forecaster.py:208-217]() clones the selected forecaster to `forecaster_`. All forecasting methods are delegated to `forecaster_` via `_DelegatedForecaster` at [sktime/forecasting/compose/_transform_select_forecaster.py:103]().

Typical usage: with `ForecastingGridSearchCV` to perform AutoML by tuning `selected_forecaster` parameter:

| Tuning Parameter | Effect |
|------------------|--------|
| `selected_forecaster` | Selects which forecaster to use |
| `<name>__<param>` | Sets parameter on selected forecaster |

The `|` operator at [sktime/forecasting/compose/_transform_select_forecaster.py:154-206]() concatenates `MultiplexForecaster` instances for easy construction.

Attributes:
- `forecaster_`: clone of selected forecaster [sktime/forecasting/compose/_transform_select_forecaster.py:51]()
- `_forecasters`: property returning list of tuples [sktime/forecasting/compose/_transform_select_forecaster.py:145-149]()

Sources:
- [sktime/forecasting/compose/_transform_select_forecaster.py:14-251]()
- [sktime/forecasting/base/_delegate.py:8]()
- [sktime/base/_meta.py:474-585]()

## Bagging Ensemble

`BaggingForecaster` at [sktime/forecasting/compose/_bagging.py:18-465]() aggregates forecasts from bootstrapped time series. It uses a `bootstrap_transformer` to generate multiple versions of the input series and then applies a `forecaster` to each bootstrapped series.

```mermaid
graph TD
    subgraph "BaggingForecaster Workflow"
        B1["__init__(): Initialize bootstrap_transformer and forecaster<br/>sktime/forecasting/compose/_bagging.py:109-117"]
        B2["_fit(y, X, fh):"]
        B3["bootstrap_transformer_.fit_transform(y, X)<br/>sktime/forecasting/compose/_bagging.py:170"]
        B4["Loop over bootstrapped series (y_boot, X_boot)<br/>sktime/forecasting/compose/_bagging.py:173-174"]
        B5["forecaster_.fit(y_boot, X_boot, fh)<br/>sktime/forecasting/compose/_bagging.py:175"]
        B6["_predict(fh, X):"]
        B7["Loop over fitted forecasters<br/>sktime/forecasting/compose/_bagging.py:200-201"]
        B8["forecaster.predict(fh, X)<br/>sktime/forecasting/compose/_bagging.py:202"]
        B9["Aggregate predictions (mean for point, quantiles for intervals)<br/>sktime/forecasting/compose/_bagging.py:204-220"]
    end

    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
    B5 --> B6
    B6 --> B7
    B7 --> B8
    B8 --> B9
```

Parameters:
- `bootstrap_transformer`: `sktime` transformer instance (default `STLBootstrapTransformer`) [sktime/forecasting/compose/_bagging.py:33-38]()
- `forecaster`: `sktime` forecaster instance (default `AutoETS`) [sktime/forecasting/compose/_bagging.py:39-42]()
- `sp`: int, seasonal period (default 2) [sktime/forecasting/compose/_bagging.py:43-45]()
- `random_state`: int or `np.random.RandomState` [sktime/forecasting/compose/_bagging.py:46-47]()

The `__dynamic_tags__` method at [sktime/forecasting/compose/_bagging.py:121-141]() sets `python_dependencies` to `statsmodels` if the default `STLBootstrapTransformer` is used. It also clones tags from the `forecaster` if provided.

Sources:
- [sktime/forecasting/compose/_bagging.py:18-465]()
- [sktime/transformations/bootstrap/stl.py:14]()
- [sktime/forecasting/ets.py:14]()

## Online Ensemble Learning

### OnlineEnsembleForecaster

`OnlineEnsembleForecaster` at [sktime/forecasting/online_learning/_online_ensemble.py:13-143]() extends `EnsembleForecaster` with online weight updating via `ensemble_algorithm`.

```mermaid
graph TB
    subgraph "OnlineEnsembleForecaster Workflow"
        F1["_fit(): Initialize uniform weights<br/>sktime/forecasting/online_learning/_online_ensemble.py:53-72"]
        U1["_update(y, X)<br/>sktime/forecasting/online_learning/_online_ensemble.py:94-113"]
        U2["_fit_ensemble(y, X)<br/>sktime/forecasting/online_learning/_online_ensemble.py:74-92"]
        U3["ensemble_algorithm.update()<br/>sktime/forecasting/online_learning/_online_ensemble.py:92"]
        U4["forecaster.update() for all<br/>sktime/forecasting/online_learning/_online_ensemble.py:110-111"]
        
        F1 --> U1
        U1 --> U2
        U2 --> U3
        U1 --> U4
    end
    
    subgraph "Ensemble Algorithms"
        PWE["_PredictionWeightedEnsembler<br/>sktime/forecasting/online_learning/_prediction_weighted_ensembler.py:9"]
        HEE["HedgeExpertEnsemble<br/>sktime/forecasting/online_learning/_prediction_weighted_ensembler.py:96-126"]
        NHE["NormalHedgeEnsemble<br/>sktime/forecasting/online_learning/_prediction_weighted_ensembler.py:128-243"]
        NNLS["NNLSEnsemble<br/>sktime/forecasting/online_learning/_prediction_weighted_ensembler.py:245-284"]
        
        PWE --> HEE
        PWE --> NHE
        PWE --> NNLS
    end
    
    subgraph "Weight Update Methods"
        HED["Hedge: exponential weights"]
        NH["Normal Hedge: potential function"]
        NN["NNLS: non-negative least squares"]
        
        HEE --> HED
        NHE --> NH
        NNLS --> NN
    end
```

Parameters:
- `forecasters`: list of estimator or `(str, estimator)` tuples [sktime/forecasting/online_learning/_online_ensemble.py:20-25]()
- `ensemble_algorithm`: instance of `_PredictionWeightedEnsembler` or None [sktime/forecasting/online_learning/_online_ensemble.py:18]()
- `n_jobs`: int for parallel execution [sktime/forecasting/online_learning/_online_ensemble.py:26-30]()

The `_fit()` method at [sktime/forecasting/online_learning/_online_ensemble.py:53-72]() initializes uniform weights. The `_update()` method at [sktime/forecasting/online_learning/_online_ensemble.py:94-113]() calls `_fit_ensemble()` if `len(y) >= 1`, which then calls `ensemble_algorithm.update()`.

Ensemble algorithms available:
- `HedgeExpertEnsemble` at [sktime/forecasting/online_learning/_prediction_weighted_ensembler.py:96-126](): base class for hedge algorithms
- `NormalHedgeEnsemble` at [sktime/forecasting/online_learning/_prediction_weighted_ensembler.py:128-243](): parameter-free hedging with potential function optimization via `bisect()`
- `NNLSEnsemble` at [sktime/forecasting/online_learning/_prediction_weighted_ensembler.py:245-284](): non-negative least squares via `scipy.optimize.nnls`

Tag: `scitype:y: "univariate"` at [sktime/forecasting/online_learning/_online_ensemble.py:44]()

Sources:
- [sktime/forecasting/online_learning/_online_ensemble.py:13-143]()
- [sktime/forecasting/online_learning/_prediction_weighted_ensembler.py:9-284]()

## Implementation Architecture

All ensemble forecasters inherit from `_HeterogenousEnsembleForecaster` which combines `_HeterogenousMetaEstimator` and `BaseForecaster`.

```mermaid
classDiagram
    _HeterogenousMetaEstimator <|-- _HeterogenousEnsembleForecaster
    BaseForecaster <|-- _HeterogenousEnsembleForecaster
    _HeterogenousEnsembleForecaster <|-- EnsembleForecaster
    _HeterogenousEnsembleForecaster <|-- AutoEnsembleForecaster
    _HeterogenousEnsembleForecaster <|-- StackingForecaster
    _HeterogenousEnsembleForecaster <|-- ColumnEnsembleForecaster
    _HeterogenousEnsembleForecaster <|-- HierarchyEnsembleForecaster
    _HeterogenousEnsembleForecaster <|-- MultiplexForecaster
    EnsembleForecaster <|-- OnlineEnsembleForecaster
    
    class _HeterogenousMetaEstimator {
        +_steps_attr: str
        +_steps_fitted_attr: str
        +get_params(deep)
        +set_params(**kwargs)
        +_get_params(attr, deep)
        +_set_params(attr, **params)
        +_check_estimators(estimators, attr_name, cls_type)
        +_get_estimator_tuples(estimators)
    }
    
    class _HeterogenousEnsembleForecaster {
        +_steps_attr = "_forecasters"
        +_steps_fitted_attr = "forecasters_"
        +forecasters_: list
        +n_jobs: int
        +_fit_forecasters(forecasters, y, X, fh)
        +_predict_forecasters(fh, X)
        +_update(y, X, update_params)
    }
    
    class EnsembleForecaster {
        +aggfunc: str
        +weights: list
        +_fit(y, X, fh)
        +_predict(fh, X)
        -_parse_fc_multiplicities(forecasters)
        -_aggregate(y, aggfunc, weights)
    }
    
    class AutoEnsembleForecaster {
        +method: str
        +regressor: object
        +test_size: float
        +weights_: ndarray
        +regressor_: object
        +_fit(y, X, fh)
        +_predict(fh, X)
    }
    
    class StackingForecaster {
        +regressor: object
        +random_state: int
        +regressor_: object
        +_fit(y, X, fh)
        +_predict(fh, X)
        +_update(y, X, update_params)
    }
    
    class ColumnEnsembleForecaster {
        +forecasters: object
        +y_columns: list
        +_fit(y, X, fh)
        +_predict(fh, X)
        +_update(y, X, update_params)
        -_check_forecasters(y)
    }
    
    class HierarchyEnsembleForecaster {
        +by: str
        +default: object
        +backend: str
        +fitted_list_: list
        +_fit(y, X, fh)
        +_predict(fh, X)
        +_update(y, X, update_params)
        -_get_hier_dict(z)
        -_get_node_dict(z)
    }
    
    class MultiplexForecaster {
        +selected_forecaster: str
        +forecaster_: object
        -_delegate_name = "forecaster_"
        -_set_forecaster()
        -_check_selected_forecaster()
        +__or__(other)
        +__ror__(other)
    }
    
    class OnlineEnsembleForecaster {
        +ensemble_algorithm: object
        +weights: ndarray
        +_fit(y, X, fh)
        +_predict(fh, X)
        +_update(y, X, update_params)
        -_fit_ensemble(y, X)
    }
```

Sources:
- [sktime/base/_meta.py:18-750]()
- [sktime/forecasting/base/_meta.py:13-148]()
- [sktime/forecasting/compose/_ensemble.py:37-482]()
- [sktime/forecasting/compose/_column_ensemble.py:17-425]()
- [sktime/forecasting/compose/_hierarchy_ensemble.py:18-559]()
- [sktime/forecasting/compose/_stack.py:17-195]()
- [sktime/forecasting/compose/_transform_select_forecaster.py:14-251]()
- [sktime/forecasting/online_learning/_online_ensemble.py:13-143]()

## Key Interfaces and Extension Points

### Common Methods

All ensemble forecasters implement `BaseForecaster` interface. Key methods:

| Method | Source | Description |
|--------|--------|-------------|
| `fit(y, X, fh)` | BaseForecaster | Calls `_fit()` after validation |
| `predict(fh, X)` | BaseForecaster | Calls `_predict()` after validation |
| `update(y, X, update_params)` | _HeterogenousEnsembleForecaster | Updates all forecasters in `forecasters_` [sktime/forecasting/base/_meta.py:133-148]() |
| `get_params(deep)` | _HeterogenousMetaEstimator | Gets params from `_steps_attr` [sktime/base/_meta.py:37-50]() |
| `set_params(**kwargs)` | _HeterogenousMetaEstimator | Sets params via `_set_params()` [sktime/base/_meta.py:54-66]() |

### _HeterogenousEnsembleForecaster Base Class

Methods provided at [sktime/forecasting/base/_meta.py:13-148]():

| Method | Line | Purpose |
|--------|------|---------|
| `__init__()` | 28-40 | Initializes with `forecasters`, `n_jobs`, validates via `_check_forecasters_init()` |
| `_check_forecasters_init()` | 59-93 | Validates all estimators are forecasters |
| `_fit_forecasters()` | 103-126 | Fits all forecasters in parallel via `joblib.Parallel` |
| `_predict_forecasters()` | 127-131 | Collects predictions from all forecasters |
| `_update()` | 133-148 | Calls `update()` on each forecaster |

### Creating Custom Ensemble Forecasters

To create a custom ensemble forecaster:

1. Inherit from `_HeterogenousEnsembleForecaster`
2. Set `_steps_attr` (default `"_forecasters"`) and `_steps_fitted_attr` (default `"forecasters_"`)
3. Implement `_fit(y, X, fh)`: use `_fit_forecasters()` to fit component forecasters
4. Implement `_predict(fh, X)`: use `_predict_forecasters()` to get predictions, then combine
5. Optionally override `_update(y, X, update_params)` for custom update logic

Example structure:
```python
class CustomEnsemble(_HeterogenousEnsembleForecaster):
    _steps_attr = "_forecasters"
    _steps_fitted_attr = "forecasters_"
    
    def _fit(self, y, X, fh):
        forecasters = [x[1] for x in self.forecasters_]
        self._fit_forecasters(forecasters, y, X, fh)
        # Custom logic here
        return self
    
    def _predict(self, fh, X):
        y_preds = self._predict_forecasters(fh, X)
        # Custom combination logic
        return combined_prediction
```

Sources:
- [sktime/forecasting/base/_base.py]()
- [sktime/forecasting/base/_meta.py:13-148]()
- [sktime/base/_meta.py:18-750]()

## Summary

Ensemble forecasting in sktime offers a flexible framework for combining multiple forecasting models to improve prediction accuracy and robustness. The key components include:

1. **Basic Ensembling**: `EnsembleForecaster` for simple aggregation of forecasts
2. **Automated Weight Optimization**: `AutoEnsembleForecaster` for finding optimal weights
3. **Meta-Learning Approaches**: `StackingForecaster` for using a regressor to learn optimal combinations
4. **Specialized Ensembling**: `ColumnEnsembleForecaster` and `HierarchyEnsembleForecaster` for multivariate and hierarchical data
5. **Bagging**: `BaggingForecaster` for aggregating forecasts from bootstrapped series.
6. **Online Learning**: `OnlineEnsembleForecaster` for adapting weights as new data arrives

These components can be combined with any sktime forecasters and integrated into larger forecasting pipelines, providing a powerful toolkit for time series forecasting tasks.

---

# Page: Model Evaluation and Tuning

# Model Evaluation and Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/base/_panel/_tune.py](sktime/base/_panel/_tune.py)
- [sktime/base/_panel/tests/__init__.py](sktime/base/_panel/tests/__init__.py)
- [sktime/base/_panel/tests/test_tune.py](sktime/base/_panel/tests/test_tune.py)
- [sktime/benchmarking/_benchmarking_dataclasses.py](sktime/benchmarking/_benchmarking_dataclasses.py)
- [sktime/benchmarking/_utils.py](sktime/benchmarking/_utils.py)
- [sktime/benchmarking/classification.py](sktime/benchmarking/classification.py)
- [sktime/benchmarking/forecasting.py](sktime/benchmarking/forecasting.py)
- [sktime/benchmarking/tests/test_classification.py](sktime/benchmarking/tests/test_classification.py)
- [sktime/benchmarking/tests/test_forecasting.py](sktime/benchmarking/tests/test_forecasting.py)
- [sktime/classification/model_selection/_tune.py](sktime/classification/model_selection/_tune.py)
- [sktime/classification/model_selection/tests/__init__.py](sktime/classification/model_selection/tests/__init__.py)
- [sktime/classification/model_selection/tests/test_tune.py](sktime/classification/model_selection/tests/test_tune.py)
- [sktime/datatypes/_vectorize.py](sktime/datatypes/_vectorize.py)
- [sktime/forecasting/model_evaluation/_functions.py](sktime/forecasting/model_evaluation/_functions.py)
- [sktime/forecasting/model_evaluation/tests/test_evaluate.py](sktime/forecasting/model_evaluation/tests/test_evaluate.py)
- [sktime/forecasting/model_selection/_gridsearch.py](sktime/forecasting/model_selection/_gridsearch.py)
- [sktime/forecasting/model_selection/tests/test_tune.py](sktime/forecasting/model_selection/tests/test_tune.py)
- [sktime/regression/model_selection/_tune.py](sktime/regression/model_selection/_tune.py)
- [sktime/regression/model_selection/tests/test_tune.py](sktime/regression/model_selection/tests/test_tune.py)
- [sktime/utils/parallel.py](sktime/utils/parallel.py)
- [sktime/utils/sklearn/_model_selection.py](sktime/utils/sklearn/_model_selection.py)
- [sktime/utils/tests/test_parallel.py](sktime/utils/tests/test_parallel.py)

</details>



## Purpose and Scope

The Model Evaluation system provides comprehensive infrastructure for evaluating forecasting models using time series cross-validation. This system implements statistical performance benchmarking utilities that run backtest experiments and return summary results. The core functionality centers around the `evaluate` function which orchestrates the entire evaluation process, including splitting, fitting, predicting, and scoring across multiple windows.

For information about performance metrics used in evaluation, see [Performance Metrics](#3.7). For cross-validation splitting strategies, see [Tag System](#2.3) and [Splitting](#10).

## Core Architecture

The model evaluation system is built around several key components that work together to provide flexible and scalable forecasting model evaluation.

### Model Evaluation Architecture

```mermaid
graph TB
    subgraph "Core Evaluation Engine"
        evaluate["evaluate()"]
        _evaluate_window["_evaluate_window()"]
        _check_scores["_check_scores()"]
        _check_strategy["_check_strategy()"]
    end
    
    subgraph "Cross-Validation Integration"
        cv["BaseSplitter"]
        cv_global["cv_global"]
        split_generators["gen_y_X_train_test()"]
    end
    
    subgraph "Metrics System"
        scoring["scoring metrics"]
        BaseMetric["BaseMetric"]
        point_metrics["Point Forecast Metrics"]
        prob_metrics["Probabilistic Metrics"]
    end
    
    subgraph "Parallelization Backend"
        parallelize["parallelize()"]
        backends["joblib/dask/ray/threading"]
    end
    
    subgraph "Data Handling"
        VectorizedDF["VectorizedDF"]
        data_conversion["Type Conversion"]
        validation["Data Validation"]
    end
    
    evaluate --> _evaluate_window
    evaluate --> _check_scores
    evaluate --> _check_strategy
    evaluate --> cv
    evaluate --> parallelize
    
    _evaluate_window --> scoring
    cv --> split_generators
    scoring --> BaseMetric
    
    parallelize --> backends
    evaluate --> VectorizedDF
    VectorizedDF --> data_conversion
    data_conversion --> validation
```

Sources: [sktime/forecasting/model_evaluation/_functions.py:1-189](), [sktime/datatypes/_vectorize.py:21-59](), [sktime/utils/parallel.py:20-89]()

## The evaluate Function

The central `evaluate` function [sktime/forecasting/model_evaluation/_functions.py:410-415]() provides a comprehensive interface for time series cross-validation with support for multiple evaluation strategies, metrics, and parallelization backends.

### Function Signature and Core Parameters

The `evaluate` function accepts the following key parameters:
- `forecaster`: sktime `BaseForecaster` descendant.
- `cv`: sktime `BaseSplitter` descendant for temporal splitting.
- `y`: target time series data.
- `X`: optional exogenous time series data.
- `strategy`: evaluation strategy ("refit", "update", "no-update_params") [sktime/forecasting/model_evaluation/_functions.py:426-427]().
- `scoring`: metrics for evaluation (supports single metric or list) [sktime/forecasting/model_evaluation/_functions.py:429-430]().
- `backend`: parallelization backend (e.g., "loky", "threading", "ray") [sktime/forecasting/model_evaluation/_functions.py:452-453]().
- `return_data`: whether to return actual data (y_train, y_test, y_pred) in results [sktime/forecasting/model_evaluation/_functions.py:441-442]().
- `return_model`: whether to return fitted models [sktime/forecasting/model_evaluation/_functions.py:444-445]().

### Evaluation Process Flow

```mermaid
graph TD
    start["evaluate() called"]
    validate_inputs["Validate inputs and strategy"]
    setup_cv["Setup cross-validation splitter"]
    setup_scoring["Setup scoring metrics"]
    setup_parallel["Setup parallelization backend"]
    
    check_global{"Global evaluation mode?"}
    gen_splits_global["gen_y_X_train_test_global()"]
    gen_splits_local["gen_y_X_train_test()"]
    
    check_parallel{"Sequential strategies?"}
    sequential_loop["Sequential evaluation loop"]
    parallel_loop["Parallel evaluation via parallelize()"]
    
    _evaluate_window["_evaluate_window() for each split"]
    collect_results["Collect and format results"]
    return_df["Return pd.DataFrame with results"]
    
    start --> validate_inputs
    validate_inputs --> setup_cv
    setup_cv --> setup_scoring
    setup_scoring --> setup_parallel
    setup_parallel --> check_global
    
    check_global -->|Yes| gen_splits_global
    check_global -->|No| gen_splits_local
    
    gen_splits_global --> check_parallel
    gen_splits_local --> check_parallel
    
    check_parallel -->|Yes| sequential_loop
    check_parallel -->|No| parallel_loop
    
    sequential_loop --> _evaluate_window
    parallel_loop --> _evaluate_window
    
    _evaluate_window --> collect_results
    collect_results --> return_df
```

Sources: [sktime/forecasting/model_evaluation/_functions.py:410-834](), [sktime/forecasting/model_evaluation/_functions.py:193-353]()

## Evaluation Strategies

The system supports three distinct evaluation strategies [sktime/forecasting/model_evaluation/_functions.py:41-42]() that control how the forecaster processes new data during cross-validation.

### Strategy Types

1. **"refit"**: The forecaster is refitted to each training window from scratch using `fit()` [sktime/forecasting/model_evaluation/_functions.py:224-225]().
2. **"update"**: The forecaster is updated with new training data using the `update(update_params=True)` method [sktime/forecasting/model_evaluation/_functions.py:227-228]().
3. **"no-update_params"**: The forecaster parameters remain fixed; only the data and cutoff are updated using `update(update_params=False)` [sktime/forecasting/model_evaluation/_functions.py:230-231]().

### Strategy Implementation

The strategy logic is implemented in the `_evaluate_window` function. Sequential strategies ("update", "no-update_params") cannot be parallelized due to state dependencies where each iteration depends on the previous forecaster state [sktime/forecasting/model_evaluation/_functions.py:789-795]().

Sources: [sktime/forecasting/model_evaluation/_functions.py:224-231](), [sktime/forecasting/model_evaluation/_functions.py:789-803]()

## Cross-Validation Integration

The evaluation system integrates with sktime's cross-validation framework to generate train/test splits and manage forecasting horizons.

### Split Generation

```mermaid
graph TD
    subgraph "Local Evaluation Mode"
        gen_y_X_train_test["gen_y_X_train_test()"]
        cv_split["cv.split_series()"]
    end
    
    subgraph "Global Evaluation Mode"
        gen_y_X_train_test_global["gen_y_X_train_test_global()"]
        cv_global_split["cv_global.split_series()"]
    end
    
    subgraph "Data Splitting"
        y_train["y_train"]
        y_test["y_test"]
        X_train["X_train"]
        X_test["X_test"]
        fh_selection["_select_fh_from_y()"]
    end
    
    gen_y_X_train_test --> cv_split
    cv_split --> y_train
    cv_split --> y_test
    
    gen_y_X_train_test_global --> cv_global_split
    
    y_test --> fh_selection
```

The system handles both standard cross-validation and global evaluation modes. `_select_fh_from_y` is used to derive the forecasting horizon from the test set index if not explicitly provided [sktime/forecasting/model_evaluation/_functions.py:167-178]().

Sources: [sktime/forecasting/model_evaluation/_functions.py:750-787](), [sktime/forecasting/model_evaluation/_functions.py:355-408](), [sktime/forecasting/model_evaluation/_functions.py:167-178]()

## Metrics Integration

The evaluation system supports multiple types of forecasting metrics, including point, interval, quantile, and distributional forecasts.

### Metric Type Handling

The `_check_scores` function segregates metrics based on their `scitype:y_pred` tag [sktime/forecasting/model_evaluation/_functions.py:45-74](). This allows the engine to call the appropriate prediction method (e.g., `predict_quantiles` for probabilistic metrics) and cache the results to avoid redundant computations [sktime/forecasting/model_evaluation/_functions.py:234-283]().

Sources: [sktime/forecasting/model_evaluation/_functions.py:45-74](), [sktime/forecasting/model_evaluation/_functions.py:234-283]()

## Parallelization Support

The model evaluation system leverages sktime's `parallelize` utility [sktime/utils/parallel.py:20-89]() to accelerate evaluation across multiple backends.

### Parallelization Architecture

```mermaid
graph TB
    subgraph "Backend Selection"
        backend_param["backend parameter"]
        backend_dict["backend_dict mapping"]
        para_dict["para_dict functions"]
    end
    
    subgraph "Execution Modes"
        sequential["Sequential (None)"]
        joblib_backends["joblib (loky/multiprocessing/threading)"]
        dask_backend["dask/dask_lazy"]
        ray_backend["ray"]
    end
    
    backend_param --> backend_dict
    backend_dict --> para_dict
    para_dict --> sequential
    para_dict --> joblib_backends
    para_dict --> dask_backend
    para_dict --> ray_backend
```

Parallel execution is only available for the "refit" strategy [sktime/forecasting/model_evaluation/_functions.py:796-803](). For "update" strategies, the system forces sequential execution to maintain forecaster state consistency.

Sources: [sktime/forecasting/model_evaluation/_functions.py:789-816](), [sktime/utils/parallel.py:20-89](), [sktime/utils/parallel.py:92-101]()

## Global vs Local Evaluation

The system supports two evaluation modes:
- **Local Evaluation**: Standard temporal cross-validation on a single series or vectorized over multiple series.
- **Global Evaluation**: Uses a `cv_global` splitter to divide data into training and testing instances (e.g., training on some series and testing on others) [sktime/forecasting/model_evaluation/_functions.py:463-486](). This mode is particularly useful for benchmarking global models, as seen in `ForecastingBenchmark` [sktime/benchmarking/forecasting.py:29-41]().

Sources: [sktime/forecasting/model_evaluation/_functions.py:463-486](), [sktime/forecasting/model_evaluation/_functions.py:355-408](), [sktime/benchmarking/forecasting.py:29-41]()

## Data Flow and Vectorization

The evaluation system handles various data types through sktime's `VectorizedDF` infrastructure [sktime/datatypes/_vectorize.py:21-59]().

### Data Processing Pipeline

1. **Validation**: Input `y` and `X` are validated and converted to supported pandas mtypes [sktime/forecasting/model_evaluation/_functions.py:714-735]().
2. **Vectorization**: If input is Panel or Hierarchical, `VectorizedDF` is used to iterate over instances [sktime/datatypes/_vectorize.py:159-183]().
3. **Reconstruction**: Results from individual splits are collected and formatted into a final `pd.DataFrame` [sktime/forecasting/model_evaluation/_functions.py:77-116]().

Sources: [sktime/forecasting/model_evaluation/_functions.py:714-735](), [sktime/datatypes/_vectorize.py:61-111](), [sktime/forecasting/model_evaluation/_functions.py:77-116]()

## Error Handling

The evaluation system manages failures during model fitting and prediction via the `error_score` parameter.

### Error Management Strategy

When an exception occurs in `_evaluate_window`:
- If `error_score == "raise"`, the exception is propagated [sktime/forecasting/model_evaluation/_functions.py:302]().
- Otherwise, the `error_score` value is assigned to metrics, and a `FitFailedWarning` is issued [sktime/forecasting/model_evaluation/_functions.py:304-309]().

Sources: [sktime/forecasting/model_evaluation/_functions.py:287-309](), [sktime/forecasting/model_evaluation/_functions.py:209-216]()

## Model Tuning

sktime provides several classes for hyperparameter tuning, including grid search, randomized search, and Optuna-based search. These tuners wrap forecasters and use the `evaluate` function internally for cross-validation.

### Tuner Classes

The primary tuner classes for forecasting are:
- `ForecastingGridSearchCV` [sktime/forecasting/model_selection/_gridsearch.py:11-139](): Performs an exhaustive search over a specified parameter grid.
- `ForecastingRandomizedSearchCV` [sktime/forecasting/model_selection/tests/test_tune.py:161-194](): Samples a fixed number of parameter settings from specified distributions.
- `ForecastingOptunaSearchCV` [sktime/forecasting/model_selection/tests/test_tune.py:50-56](): Uses Optuna for more advanced hyperparameter optimization strategies.
- `ForecastingSkoptSearchCV` [sktime/forecasting/model_selection/tests/test_tune.py:50-56](): Uses scikit-optimize for Bayesian optimization.

These tuners inherit from `_base.BaseGridSearch` [sktime/forecasting/model_selection/_gridsearch.py:11-139]() and share a common interface for `fit`, `predict`, and accessing `cv_results_`.

### Tuning Process

The tuning process generally involves:
1. **Estimator and Parameter Grid**: Providing a forecaster and a dictionary (`param_grid` or `param_distributions`) defining the hyperparameters to search and their possible values or distributions.
2. **Cross-Validation Strategy**: Specifying a `cv` splitter (e.g., `SlidingWindowSplitter`, `SingleWindowSplitter`) to define how the data is split for evaluation.
3. **Scoring Metric**: Defining the `scoring` metric to optimize.
4. **Fitting**: Calling the `fit` method on the tuner with the time series data (`y` and optional `X`). During `fit`, the tuner iteratively:
    - Clones the base forecaster.
    - Sets a combination of hyperparameters.
    - Calls `evaluate` internally to assess the forecaster's performance on the cross-validation splits.
5. **Best Estimator Selection**: After evaluating all parameter combinations, the tuner identifies the best performing set of parameters based on the chosen `scoring` metric.
6. **Refitting (Optional)**: If `refit=True` (default), the best forecaster is refitted on the entire dataset. This allows the tuner to be used directly for prediction.

### Example: `ForecastingGridSearchCV`

```python
from sktime.forecasting.model_selection import ForecastingGridSearchCV
from sktime.forecasting.naive import NaiveForecaster
from sktime.split import SlidingWindowSplitter
from sktime.performance_metrics.forecasting import MeanAbsolutePercentageError
from sktime.datasets import load_airline

# 1. Load data
y = load_airline()

# 2. Define forecaster and parameter grid
forecaster = NaiveForecaster(strategy="mean")
param_grid = {"window_length": [5, 10, 15]}

# 3. Define cross-validation splitter and scoring metric
cv = SlidingWindowSplitter(initial_window=20, window_length=10, step_length=1, fh=1)
scoring = MeanAbsolutePercentageError(symmetric=True)

# 4. Initialize and fit the tuner
gscv = ForecastingGridSearchCV(
    forecaster=forecaster,
    param_grid=param_grid,
    cv=cv,
    scoring=scoring,
    error_score="raise",
    verbose=0,
)
gscv.fit(y)

# Access results
print(gscv.best_params_)
print(gscv.best_score_)
print(gscv.cv_results_)
```

Sources: [sktime/forecasting/model_selection/_gridsearch.py:11-139](), [sktime/forecasting/model_selection/tests/test_tune.py:1-194](), [sktime/forecasting/model_selection/tests/test_tune.py:133-159]()

### Tuning for Panel/Hierarchical Data

Tuners support `tune_by_instance` and `tune_by_variable` parameters [sktime/forecasting/model_selection/_gridsearch.py:98-117]():
- `tune_by_instance=True`: Tunes parameters for each time series instance separately in Panel or Hierarchical data. This is equivalent to wrapping the tuner with `ForecastByLevel`.
- `tune_by_variable=True`: Tunes parameters for each variable separately in multivariate data. This is equivalent to wrapping the tuner with `ColumnEnsembleForecaster`.

These options allow for more granular tuning strategies tailored to the structure of the input data.

Sources: [sktime/forecasting/model_selection/_gridsearch.py:98-117]()

---

# Page: Naive and Baseline Forecasters

# Naive and Baseline Forecasters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/base/_meta.py](sktime/base/_meta.py)
- [sktime/forecasting/base/_meta.py](sktime/forecasting/base/_meta.py)
- [sktime/forecasting/compose/_bagging.py](sktime/forecasting/compose/_bagging.py)
- [sktime/forecasting/compose/_column_ensemble.py](sktime/forecasting/compose/_column_ensemble.py)
- [sktime/forecasting/compose/_ensemble.py](sktime/forecasting/compose/_ensemble.py)
- [sktime/forecasting/compose/_stack.py](sktime/forecasting/compose/_stack.py)
- [sktime/forecasting/compose/tests/__init__.py](sktime/forecasting/compose/tests/__init__.py)
- [sktime/forecasting/conformal.py](sktime/forecasting/conformal.py)
- [sktime/forecasting/croston.py](sktime/forecasting/croston.py)
- [sktime/forecasting/model_evaluation/tests/__init__.py](sktime/forecasting/model_evaluation/tests/__init__.py)
- [sktime/forecasting/model_selection/tests/__init__.py](sktime/forecasting/model_selection/tests/__init__.py)
- [sktime/forecasting/naive/_naive.py](sktime/forecasting/naive/_naive.py)
- [sktime/forecasting/online_learning/__init__.py](sktime/forecasting/online_learning/__init__.py)
- [sktime/forecasting/online_learning/_online_ensemble.py](sktime/forecasting/online_learning/_online_ensemble.py)
- [sktime/forecasting/online_learning/_prediction_weighted_ensembler.py](sktime/forecasting/online_learning/_prediction_weighted_ensembler.py)
- [sktime/forecasting/online_learning/tests/__init__.py](sktime/forecasting/online_learning/tests/__init__.py)
- [sktime/forecasting/squaring_residuals.py](sktime/forecasting/squaring_residuals.py)
- [sktime/forecasting/tests/__init__.py](sktime/forecasting/tests/__init__.py)
- [sktime/forecasting/tests/test_croston.py](sktime/forecasting/tests/test_croston.py)
- [sktime/forecasting/theta.py](sktime/forecasting/theta.py)

</details>



## Overview

This page documents naive and baseline forecasting models in `sktime`. These are simple forecasting methods primarily used for benchmarking and as building blocks in ensemble forecasters. They provide computationally efficient predictions based on historical patterns without complex modeling.

For information about forecaster composition and ensembles, see [Ensemble Forecasting](#3.4). For the base forecaster interface, see [BaseForecaster](#3.1).

## Purpose and Scope

Naive forecasters generate predictions using straightforward rules applied to historical data, such as:
- Repeating the last observed value.
- Using the mean of a window of observations.
- Extrapolating a linear trend.

These methods serve two primary purposes:
1. **Benchmarking**: Establishing baseline performance that more complex models should exceed.
2. **Ensemble Components**: Providing simple, fast predictions within ensemble forecasters.

## NaiveForecaster

The `NaiveForecaster` class implements multiple naive forecasting strategies through a unified interface. It inherits from `_BaseWindowForecaster` and supports both non-seasonal and seasonal variants.

**Sources**: [sktime/forecasting/naive/_naive.py:34-118](), [sktime/forecasting/tests/test_naive.py:1-486]()

### Architecture

```mermaid
graph TB
    BaseForecaster["BaseForecaster<br/>(sktime.forecasting.base)"]
    BaseWindowForecaster["_BaseWindowForecaster<br/>(sktime.forecasting.base._sktime)"]
    NaiveForecaster["NaiveForecaster<br/>(sktime.forecasting.naive._naive)"]
    
    BaseForecaster --> BaseWindowForecaster
    BaseWindowForecaster --> NaiveForecaster
    
    Last["Strategy: 'last'<br/>_fit, _predict"]
    Mean["Strategy: 'mean'<br/>_fit, _predict"]
    Drift["Strategy: 'drift'<br/>_fit, _predict"]
    
    NaiveForecaster --> Last
    NaiveForecaster --> Mean
    NaiveForecaster --> Drift
    
    Pivot["_pivot_sp<br/>(sktime.utils.seasonality)"]
    NaiveForecaster -.-> Pivot
```

**Sources**: [sktime/forecasting/naive/_naive.py:34-156](), [sktime/utils/seasonality.py:69-102]()

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `strategy` | str | "last" | Forecasting strategy: "last", "mean", or "drift" |
| `sp` | int | 1 | Seasonal periodicity (1 for non-seasonal) |
| `window_length` | int or None | None | Number of observations to use; None means all available |

**Sources**: [sktime/forecasting/naive/_naive.py:146-156]()

### Strategy: Last

Repeats the last observed value for all forecast horizons. For non-seasonal data, this is equivalent to a naive forecast. For seasonal data with periodicity `sp`, it repeats the last complete seasonal cycle. Internally, this is implemented by selecting the last non-NaN row after a seasonal pivot.

**Sources**: [sktime/forecasting/naive/_naive.py:71-77](), [sktime/forecasting/tests/test_naive.py:35-42]()

### Strategy: Mean

Uses the mean of a window of observations. For seasonal data, it computes the mean for each position in the seasonal cycle across the provided `window_length`.

**Sources**: [sktime/forecasting/naive/_naive.py:78-83](), [sktime/forecasting/tests/test_naive.py:49-61]()

### Strategy: Drift

Fits a line between the first and last point of the window and extrapolates it into the future. Note that this strategy is not robust against NaN values.

**Sources**: [sktime/forecasting/naive/_naive.py:84-87](), [sktime/forecasting/tests/test_naive.py:151-166]()

## Trend Forecasters

Beyond the `NaiveForecaster`, `sktime` provides specialized trend-based baseline models that regress values against the time index.

### TrendForecaster
`TrendForecaster` performs regression on time series values against their corresponding indices. By default, it uses `sklearn.linear_model.LinearRegression`.

**Sources**: [sktime/forecasting/trend/_trend_forecaster.py:16-59]()

### PolynomialTrendForecaster
`PolynomialTrendForecaster` extends trend forecasting by applying `PolynomialFeatures` to the time index before regression. It supports prediction intervals if the `prediction_intervals` parameter is set to `True`.

**Sources**: [sktime/forecasting/trend/_polynomial_trend_forecaster.py:19-116]()

### STLForecaster
`STLForecaster` uses Seasonal-Trend decomposition using LOESS (via `statsmodels`). It decomposes the series into trend, seasonal, and residual components, fitting separate forecasters to each. By default, it uses:
- `NaiveForecaster(strategy="drift")` for trend.
- `NaiveForecaster(strategy="last")` for seasonality.
- `NaiveForecaster(strategy="mean")` for residuals.

**Sources**: [sktime/forecasting/trend/_stl_forecaster.py:14-116]()

## Probabilistic Forecasting

`NaiveForecaster` supports probabilistic forecasting by estimating the standard error of prediction residuals.

### Variance and Quantiles
The forecast variance is computed by multiplying the residual variance by a strategy-specific constant (small-sample bias adjustment), following the formulas in the "Forecasting: Principles and Practice" textbook.

**Sources**: [sktime/forecasting/naive/_naive.py:56-64](), [sktime/forecasting/naive/_naive.py:140-144]()

### Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant NF as NaiveForecaster
    participant NV as NaiveVariance
    
    User->>NF: predict_interval(fh, coverage)
    NF->>NF: _predict(fh)
    NF->>NV: get_variance(strategy, window_length, sp)
    NV-->>NF: variance_values
    NF->>NF: apply normal distribution z-scores
    NF-->>User: Pred_interval (pd.DataFrame)
```

**Sources**: [sktime/forecasting/naive/_naive.py:43-64](), [sktime/forecasting/naive/_naive.py:120-144]()

## Missing Value Handling

The `NaiveForecaster` is partially robust against missing values. The `last` and `mean` strategies are robust, while `drift` is not. This is reflected in the estimator tags which are dynamically updated in `__init__`.

**Sources**: [sktime/forecasting/naive/_naive.py:152-155](), [sktime/forecasting/naive/_naive.py:137]()

## Croston's Method

`Croston` implements Croston's method for forecasting intermittent time series. This method is designed for series with many zero values and non-periodic gaps between non-zero entries. It predicts a constant value for all future times.

### Implementation Details

The method calculates two exponentially smoothed averages:
- `v`: exponentially smoothed average of non-zero values.
- `z`: exponentially smoothed average of the number of consecutive zeros plus one between non-zero values.

The forecast is then `v / z`.

**Sources**: [sktime/forecasting/croston.py:10-31]()

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `smoothing` | float | 0.1 | Smoothing parameter for exponential smoothing. |

**Sources**: [sktime/forecasting/croston.py:45-48]()

### Fit and Update

The `_fit` method initializes `q` (level), `a` (periodicity), and `f` (forecast) arrays, and then iteratively updates them based on the historical data. The `_update` method continues this recursion incrementally, avoiding refitting from scratch.

**Sources**: [sktime/forecasting/croston.py:94-147](), [sktime/forecasting/croston.py:149-186]()

## Theta Forecaster

The `ThetaForecaster` implements the Theta method, which is equivalent to simple exponential smoothing (SES) with drift. It can handle seasonality by deseasonalizing the series before applying the Theta method and then reseasonalizing the forecasts.

### Implementation Details

The `ThetaForecaster` inherits from `ExponentialSmoothing` and includes logic for deseasonalization. If seasonality is detected and `deseasonalize` is `True`, it uses a `Deseasonalizer` to adjust the data. Prediction intervals are computed using the underlying state space model.

**Sources**: [sktime/forecasting/theta.py:22-38](), [sktime/forecasting/theta.py:138-179]()

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `initial_level` | float, optional | None | Alpha value for SES; if None, estimated from data. |
| `deseasonalize` | bool or `BaseTransformer` | True | Whether and how to deseasonalize the data. |
| `sp` | int | 1 | Seasonal period for multiplicative deseasonalizer. |
| `deseasonalize_model` | str | "multiplicative" | Type of seasonal decomposition ("additive" or "multiplicative"). |

**Sources**: [sktime/forecasting/theta.py:40-62]()

## Advanced Baseline: ARAR Forecaster

The `ARARForecaster` implements the ARAR algorithm, which consists of two main steps:
1. **Memory Shortening**: Applying a filter to the series to make it "short-memoried" (stationary).
2. **Subset AR Modeling**: Fitting a subset autoregressive model to the transformed series.

**Sources**: [sktime/forecasting/arar/_arar_forecaster.py:62-174]()

## API Reference and Tags

### Key Methods
| Method | Description |
|--------|-------------|
| `_fit(y, X, fh)` | Internal fit logic, calculates `window_length_` and `sp_`. |
| `_predict(fh, X)` | Generates point forecasts based on the chosen strategy. |
| `get_test_params()` | Returns parameter sets for testing (e.g., different strategies). |

**Sources**: [sktime/forecasting/naive/_naive.py:157-190](), [sktime/forecasting/trend/_trend_forecaster.py:132-154]()

### Capability Tags
| Tag | Value | Description |
|-----|-------|-------------|
| `capability:missing_values` | True/False | Dependent on strategy for `NaiveForecaster`. |
| `capability:pred_int` | True | Supported by `NaiveForecaster` and `PolynomialTrendForecaster`. |
| `requires-fh-in-fit` | False | Baselines generally do not require the horizon during fitting. |

**Sources**: [sktime/forecasting/naive/_naive.py:120-144](), [sktime/forecasting/trend/_polynomial_trend_forecaster.py:92-100]()

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/performance_metrics.rst](docs/source/api_reference/performance_metrics.rst)
- [sktime/forecasting/compose/tests/test_ensemble.py](sktime/forecasting/compose/tests/test_ensemble.py)
- [sktime/param_est/fixed.py](sktime/param_est/fixed.py)
- [sktime/performance_metrics/base/__init__.py](sktime/performance_metrics/base/__init__.py)
- [sktime/performance_metrics/forecasting/__init__.py](sktime/performance_metrics/forecasting/__init__.py)
- [sktime/performance_metrics/forecasting/_base.py](sktime/performance_metrics/forecasting/_base.py)
- [sktime/performance_metrics/forecasting/_coerce.py](sktime/performance_metrics/forecasting/_coerce.py)
- [sktime/performance_metrics/forecasting/_functions.py](sktime/performance_metrics/forecasting/_functions.py)
- [sktime/performance_metrics/forecasting/_gmae.py](sktime/performance_metrics/forecasting/_gmae.py)
- [sktime/performance_metrics/forecasting/_gmrelae.py](sktime/performance_metrics/forecasting/_gmrelae.py)
- [sktime/performance_metrics/forecasting/_gmrelse.py](sktime/performance_metrics/forecasting/_gmrelse.py)
- [sktime/performance_metrics/forecasting/_maape.py](sktime/performance_metrics/forecasting/_maape.py)
- [sktime/performance_metrics/forecasting/_mae.py](sktime/performance_metrics/forecasting/_mae.py)
- [sktime/performance_metrics/forecasting/_mape.py](sktime/performance_metrics/forecasting/_mape.py)
- [sktime/performance_metrics/forecasting/_mase.py](sktime/performance_metrics/forecasting/_mase.py)
- [sktime/performance_metrics/forecasting/_medae.py](sktime/performance_metrics/forecasting/_medae.py)
- [sktime/performance_metrics/forecasting/_medape.py](sktime/performance_metrics/forecasting/_medape.py)
- [sktime/performance_metrics/forecasting/_medase.py](sktime/performance_metrics/forecasting/_medase.py)
- [sktime/performance_metrics/forecasting/_medrelae.py](sktime/performance_metrics/forecasting/_medrelae.py)
- [sktime/performance_metrics/forecasting/_medse.py](sktime/performance_metrics/forecasting/_medse.py)
- [sktime/performance_metrics/forecasting/_medspe.py](sktime/performance_metrics/forecasting/_medspe.py)
- [sktime/performance_metrics/forecasting/_mse.py](sktime/performance_metrics/forecasting/_mse.py)
- [sktime/performance_metrics/forecasting/_msep.py](sktime/performance_metrics/forecasting/_msep.py)
- [sktime/performance_metrics/forecasting/_msle.py](sktime/performance_metrics/forecasting/_msle.py)
- [sktime/performance_metrics/forecasting/_mspe.py](sktime/performance_metrics/forecasting/_mspe.py)
- [sktime/performance_metrics/forecasting/_owa.py](sktime/performance_metrics/forecasting/_owa.py)
- [sktime/performance_metrics/forecasting/probabilistic/__init__.py](sktime/performance_metrics/forecasting/probabilistic/__init__.py)
- [sktime/performance_metrics/forecasting/probabilistic/_classes.py](sktime/performance_metrics/forecasting/probabilistic/_classes.py)
- [sktime/performance_metrics/forecasting/probabilistic/tests/test_distr_metrics.py](sktime/performance_metrics/forecasting/probabilistic/tests/test_distr_metrics.py)
- [sktime/performance_metrics/forecasting/probabilistic/tests/test_probabilistic_metrics.py](sktime/performance_metrics/forecasting/probabilistic/tests/test_probabilistic_metrics.py)
- [sktime/performance_metrics/forecasting/tests/test_all_metrics_forecasting.py](sktime/performance_metrics/forecasting/tests/test_all_metrics_forecasting.py)
- [sktime/performance_metrics/forecasting/tests/test_metrics.py](sktime/performance_metrics/forecasting/tests/test_metrics.py)
- [sktime/performance_metrics/tests/__init__.py](sktime/performance_metrics/tests/__init__.py)
- [sktime/performance_metrics/tests/_config.py](sktime/performance_metrics/tests/_config.py)
- [sktime/performance_metrics/tests/test_metrics_classes.py](sktime/performance_metrics/tests/test_metrics_classes.py)
- [sktime/performance_metrics/tests/test_numpy_metrics.py](sktime/performance_metrics/tests/test_numpy_metrics.py)
- [sktime/performance_metrics/tests/test_performance_metrics_forecasting.py](sktime/performance_metrics/tests/test_performance_metrics_forecasting.py)
- [sktime/utils/_testing/panel.py](sktime/utils/_testing/panel.py)
- [sktime/utils/_testing/tests/test_panel.py](sktime/utils/_testing/tests/test_panel.py)
- [sktime/utils/stats.py](sktime/utils/stats.py)
- [sktime/utils/validation/detection.py](sktime/utils/validation/detection.py)

</details>



Performance metrics in `sktime` provide comprehensive evaluation tools for forecasting models, supporting point forecasts, probabilistic predictions, and distributional outputs. This system enables quantitative assessment of forecast quality across different prediction types and use cases.

For information about model evaluation workflows and cross-validation, see [Model Evaluation and Tuning](#3.5). For forecasting algorithms and pipelines, see [Forecasting](#3).

## Architecture Overview

The performance metrics system is organized into a hierarchical structure supporting different types of forecasting outputs. All metrics inherit from a common base to ensure a consistent interface for point, interval, and distributional predictions.

### Core Metrics Architecture

```mermaid
graph TB
    subgraph "Base Framework"
        BaseMetric["BaseMetric"]
        BaseForecastingErrorMetric["BaseForecastingErrorMetric"]
        BaseProbaMetric["_BaseProbaForecastingErrorMetric"]
    end

    subgraph "Point Forecast Metrics"
        MAE["MeanAbsoluteError"]
        MSE["MeanSquaredError"]
        MASE["MeanAbsoluteScaledError"]
        MAPE["MeanAbsolutePercentageError"]
        Functions["mean_absolute_error()"]
    end

    subgraph "Probabilistic Metrics"
        PinballLoss["PinballLoss"]
        EmpiricalCoverage["EmpiricalCoverage"]
        IntervalWidth["IntervalWidth"]
        ConstraintViolation["ConstraintViolation"]
    end

    subgraph "Distribution Metrics"
        CRPS["CRPS"]
        LogLoss["LogLoss"]
        AUCalibration["AUCalibration"]
    end

    BaseMetric --> BaseForecastingErrorMetric
    BaseForecastingErrorMetric --> BaseProbaMetric
    BaseForecastingErrorMetric --> PointMetrics["Point Forecast Metrics"]
    BaseProbaMetric --> ProbabilisticMetrics["Probabilistic Metrics"]
    BaseProbaMetric --> DistributionMetrics["Distribution Metrics"]
```

Sources: [sktime/performance_metrics/forecasting/_base.py:52-107](), [sktime/performance_metrics/forecasting/probabilistic/_classes.py:17-48](), [sktime/performance_metrics/forecasting/__init__.py:13-63]()

### Metric Type System

The metric system uses tags to define which prediction scitypes it can evaluate. For example, point metrics use `scitype:y_pred = "pred"`, while probabilistic metrics use `pred_quantiles`, `pred_interval`, or `pred_proba`.

```mermaid
graph LR
    subgraph "Input Types"
        PointPred["Point Forecasts<br/>pd.Series/DataFrame"]
        QuantilePred["Quantile Forecasts<br/>pred_quantiles"]
        IntervalPred["Interval Forecasts<br/>pred_interval"]
        DistrPred["Distribution Forecasts<br/>pred_proba"]
    end

    subgraph "Metric Classes"
        PointMetrics["Point Metrics<br/>MAE, MSE, MASE"]
        QuantileMetrics["PinballLoss"]
        IntervalMetrics["EmpiricalCoverage<br/>IntervalWidth<br/>ConstraintViolation"]
        DistrMetrics["CRPS, LogLoss<br/>AUCalibration"]
    end

    PointPred --> PointMetrics
    QuantilePred --> QuantileMetrics
    IntervalPred --> IntervalMetrics
    DistrPred --> DistrMetrics
```

Sources: [sktime/performance_metrics/forecasting/probabilistic/_classes.py:43-48](), [sktime/performance_metrics/forecasting/_base.py:94-107](), [docs/source/api_reference/performance_metrics.rst:23-172]()

## Point Forecast Metrics

Point forecast metrics evaluate deterministic predictions against true values. They are implemented both as class-based metrics and function-based metrics.

### Core Point Metrics

| Metric Class | Function | Purpose | Formula |
|--------------|----------|---------|---------|
| `MeanAbsoluteError` | `mean_absolute_error()` | Average absolute deviation | MAE = mean(\|y_true - y_pred\|) |
| `MeanSquaredError` | `mean_squared_error()` | Average squared deviation | MSE = mean((y_true - y_pred)²) |
| `MedianAbsoluteError` | `median_absolute_error()` | Robust absolute deviation | MdAE = median(\|y_true - y_pred\|) |
| `MedianSquaredError` | `median_squared_error()` | Robust squared deviation | MdSE = median((y_true - y_pred)²) |

Sources: [sktime/performance_metrics/forecasting/__init__.py:19-47](), [sktime/performance_metrics/forecasting/_functions.py:41-55]()

### Percentage Error Metrics

Percentage-based metrics measure relative errors, often used when scale varies across series.

| Metric Class | Function | Purpose |
|--------------|----------|---------|
| `MeanAbsolutePercentageError` | `mean_absolute_percentage_error()` | Percentage-based error |
| `MedianAbsolutePercentageError` | `median_absolute_percentage_error()` | Robust percentage error |
| `MeanSquaredPercentageError` | `mean_squared_percentage_error()` | Squared percentage error |
| `MeanArctangentAbsolutePercentageError` | `mean_arctangent_absolute_percentage_error()` | MAPE robust to zeros |

Sources: [sktime/performance_metrics/forecasting/__init__.py:20-37](), [sktime/performance_metrics/forecasting/_maape.py:98-101]()

### Scaled Error Metrics

Scaled metrics normalize errors by a baseline (usually a naive seasonal forecast) to enable comparison across different time series.

| Metric Class | Function | Purpose |
|--------------|----------|---------|
| `MeanAbsoluteScaledError` | `mean_absolute_scaled_error()` | MAE scaled by naive forecast |
| `MedianAbsoluteScaledError` | `median_absolute_scaled_error()` | MdAE scaled by naive forecast |
| `MeanSquaredScaledError` | `mean_squared_scaled_error()` | MSE scaled by naive forecast |
| `MedianSquaredScaledError` | `median_squared_scaled_error()` | MdSE scaled by naive forecast |

The `MeanAbsoluteScaledError` implementation uses a seasonal periodicity `sp` to calculate the denominator based on in-sample training data `y_train`.
Sources: [sktime/performance_metrics/forecasting/_mase.py:18-44](), [sktime/performance_metrics/forecasting/_functions.py:37-40]()

### Relative Error Metrics

Relative metrics compare forecast performance against a specific benchmark forecast (`y_pred_benchmark`).

| Metric Class | Function | Purpose |
|--------------|----------|---------|
| `MeanRelativeAbsoluteError` | `mean_relative_absolute_error()` | MAE relative to benchmark |
| `MedianRelativeAbsoluteError` | `median_relative_absolute_error()` | MdAE relative to benchmark |
| `GeometricMeanRelativeAbsoluteError` | `geometric_mean_relative_absolute_error()` | Geometric mean of relative errors |
| `GeometricMeanRelativeSquaredError` | `geometric_mean_relative_squared_error()` | Geometric mean of relative squared errors |
| `RelativeLoss` | `relative_loss()` | General relative loss function |

Sources: [sktime/performance_metrics/forecasting/__init__.py:15-18](), [sktime/performance_metrics/forecasting/_functions.py:51-55]()

### Asymmetric Loss Functions

**MeanLinexError**: Linex (linear-exponential) loss function.
- Formula: `b * (np.exp(a * error) - a * error - 1)` [sktime/performance_metrics/forecasting/_functions.py:146]()
- Parameters: `a` (controls asymmetry), `b` (multiplicative penalty).
- If `a > 0`, under-predictions are penalized exponentially.

**MeanAsymmetricError**: Customizable asymmetric loss.
- Applies different weights to positive and negative errors.
- Supports `asymmetric_threshold` to define the point of asymmetry.

Sources: [sktime/performance_metrics/forecasting/_functions.py:83-149](), [sktime/performance_metrics/forecasting/_functions.py:198-259]()

### Logarithmic Error Metrics

**MeanSquaredLogError**: Mean Squared Error in logarithmic space.
- Formula: `MSLE = mean((log(1 + y_true) - log(1 + y_pred))²)`
- Useful for targets with exponential growth.
- Classes: `MeanSquaredLogError`, Function: `mean_squared_log_error`.

Sources: [sktime/performance_metrics/forecasting/_msle.py:94](), [sktime/performance_metrics/forecasting/__init__.py:61-62]()

## Probabilistic Forecast Metrics

Probabilistic metrics evaluate uncertainty predictions including quantiles, intervals, and full distributions.

### Probabilistic Metric Class Hierarchy

```mermaid
graph TB
    BaseProba["_BaseProbaForecastingErrorMetric"]
    BaseDistr["_BaseDistrForecastingMetric"]

    subgraph "Quantile Metrics"
        PinballLoss["PinballLoss<br/>scitype: pred_quantiles"]
    end

    subgraph "Interval Metrics"
        EmpiricalCoverage["EmpiricalCoverage<br/>scitype: pred_interval"]
        IntervalWidth["IntervalWidth<br/>scitype: pred_interval"]
        ConstraintViolation["ConstraintViolation<br/>scitype: pred_interval"]
    end

    subgraph "Distribution Metrics"
        CRPS["CRPS<br/>scitype: pred_proba"]
        LogLoss["LogLoss<br/>scitype: pred_proba"]
        AUCalibration["AUCalibration<br/>scitype: pred_proba"]
    end

    BaseProba --> PinballLoss
    BaseProba --> EmpiricalCoverage
    BaseProba --> IntervalWidth
    BaseProba --> ConstraintViolation
    BaseDistr --> CRPS
    BaseDistr --> LogLoss
    BaseDistr --> AUCalibration
```

Sources: [sktime/performance_metrics/forecasting/probabilistic/_classes.py:17-48](), [sktime/performance_metrics/forecasting/probabilistic/_classes.py:924-935]()

### Key Probabilistic Metrics

**PinballLoss**: Evaluates quantile predictions with an asymmetric penalty based on the quantile level $\alpha$.
- Tag: `scitype:y_pred = "pred_quantiles"` [sktime/performance_metrics/forecasting/probabilistic/_classes.py:43]().
- Implementation: `_evaluate` iterates over columns to calculate loss for each alpha.

**EmpiricalCoverage**: Measures the proportion of true values that fall within the predicted intervals.
- Tag: `lower_is_better = False`.
- Useful for validating if a 95% interval actually contains 95% of data points.

**IntervalWidth**: Measures the "sharpness" or spread of the prediction interval.
- Formula: `upper_bound - lower_bound`.
- Lower values are preferred as long as coverage is maintained.

**ConstraintViolation**: Measures the absolute distance by which the ground truth falls outside the prediction interval.

**CRPS (Continuous Ranked Probability Score)**: Evaluates the entire predicted distribution against the true value.
- Tag: `scitype:y_pred = "pred_proba"`.
- Generalization of MAE to distributional forecasts.

Sources: [sktime/performance_metrics/forecasting/probabilistic/_classes.py:437-450](), [sktime/performance_metrics/forecasting/probabilistic/_classes.py:593-605](), [sktime/performance_metrics/forecasting/probabilistic/_classes.py:705-715](), [sktime/performance_metrics/forecasting/probabilistic/_classes.py:805-816](), [sktime/performance_metrics/forecasting/probabilistic/_classes.py:1010-1025]()

## Metric Evaluation Workflow

### Evaluation Methods

All metrics support primary evaluation via `evaluate` or the `__call__` method.

```mermaid
graph TB
    subgraph "Input"
        y_true["y_true<br/>Ground Truth"]
        y_pred["y_pred<br/>Predictions"]
    end

    subgraph "Evaluation Methods"
        evaluate["evaluate()<br/>Aggregate Score"]
        evaluate_by_index["evaluate_by_index()<br/>Per-Timepoint"]
    end

    subgraph "Output Processing"
        multioutput["multioutput<br/>Aggregation"]
        score_average["score_average<br/>Quantile/Interval"]
    end

    y_true --> evaluate
    y_pred --> evaluate
    y_true --> evaluate_by_index
    y_pred --> evaluate_by_index
    evaluate --> multioutput
    evaluate_by_index --> multioutput
    multioutput --> score_average
```

Sources: [sktime/performance_metrics/forecasting/probabilistic/_classes.py:55-80](), [sktime/performance_metrics/forecasting/probabilistic/_classes.py:82-145](), [sktime/performance_metrics/forecasting/_base.py:124-173]()

### Multioutput and Multilevel Handling

Metrics can aggregate results across multiple variables (`multioutput`) or hierarchical levels (`multilevel`).

| Parameter | Options | Behavior |
|-----------|---------|----------|
| `multioutput` | `"uniform_average"`, `"raw_values"`, array | How to aggregate multivariate errors. |
| `multilevel` | `"uniform_average"`, `"raw_values"`, `"uniform_average_time"` | How to aggregate hierarchical errors. |
| `score_average` | `True`, `False` | For probabilistic metrics, whether to average across quantiles/intervals. |

Sources: [sktime/performance_metrics/forecasting/_base.py:64-92](), [sktime/performance_metrics/forecasting/probabilistic/_classes.py:36-41]()

## Testing and Validation Framework

### Test Data Generation

The testing framework utilizes fixtures like `sample_data` to generate synthetic series and corresponding interval/quantile predictions.

```mermaid
graph TD
    sample_data_fixture["sample_data fixture<br/>(sktime/performance_metrics/forecasting/probabilistic/tests/test_probabilistic_metrics.py:39)"]
    n_columns_param["n_columns parameter"]
    pred_type_param["pred_type: interval/quantile"]
    y_test_output["y_test (pd.Series/DataFrame)"]
    interval_pred_output["interval_pred (pd.DataFrame)<br/>(col, coverage, bound)"]
    quantile_pred_output["quantile_pred (pd.DataFrame)<br/>(col, alpha)"]

    sample_data_fixture --> n_columns_param
    sample_data_fixture --> pred_type_param
    sample_data_fixture --> y_test_output
    sample_data_fixture --> interval_pred_output
    sample_data_fixture --> quantile_pred_output

    subgraph "Generated Data Structure"
        interval_pred_output
        quantile_pred_output
    end

    subgraph "Test Cases"
        output_tests["test_output_quantiles<br/>test_output_intervals<br/>(sktime/performance_metrics/forecasting/probabilistic/tests/test_probabilistic_metrics.py:185, 206)"]
        boundary_tests["Boundary Condition Tests"]
        alpha_tests["Alpha Validation Tests"]
    end

    interval_pred_output --> output_tests
    quantile_pred_output --> output_tests
    interval_pred_output --> boundary_tests
    quantile_pred_output --> alpha_tests
```

Sources: [sktime/performance_metrics/forecasting/probabilistic/tests/test_probabilistic_metrics.py:39-75](), [sktime/performance_metrics/forecasting/probabilistic/tests/test_probabilistic_metrics.py:105-166]()

### Metric Compliance Testing

Metrics are validated for:
- Correct output shapes for multivariate and hierarchical data.
- Correct behavior of the `score_average` parameter in probabilistic metrics.
- Consistency between `evaluate` and `evaluate_by_index`.

Sources: [sktime/performance_metrics/forecasting/probabilistic/tests/test_probabilistic_metrics.py:105-166](), [sktime/performance_metrics/tests/test_metrics_classes.py:33-71]()

---

# Page: Statistical and External Library Adapters

# Statistical and External Library Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [sktime/forecasting/arch/_statsforecast_arch.py](sktime/forecasting/arch/_statsforecast_arch.py)
- [sktime/forecasting/arch/_uarch.py](sktime/forecasting/arch/_uarch.py)
- [sktime/forecasting/ardl.py](sktime/forecasting/ardl.py)
- [sktime/forecasting/arima/__init__.py](sktime/forecasting/arima/__init__.py)
- [sktime/forecasting/arima/_pmdarima.py](sktime/forecasting/arima/_pmdarima.py)
- [sktime/forecasting/arima/_statsmodels.py](sktime/forecasting/arima/_statsmodels.py)
- [sktime/forecasting/autots.py](sktime/forecasting/autots.py)
- [sktime/forecasting/base/adapters/_darts.py](sktime/forecasting/base/adapters/_darts.py)
- [sktime/forecasting/base/adapters/_fbprophet.py](sktime/forecasting/base/adapters/_fbprophet.py)
- [sktime/forecasting/base/adapters/_generalised_statsforecast.py](sktime/forecasting/base/adapters/_generalised_statsforecast.py)
- [sktime/forecasting/base/adapters/_neuralforecast.py](sktime/forecasting/base/adapters/_neuralforecast.py)
- [sktime/forecasting/base/adapters/_pmdarima.py](sktime/forecasting/base/adapters/_pmdarima.py)
- [sktime/forecasting/base/adapters/_pytorch.py](sktime/forecasting/base/adapters/_pytorch.py)
- [sktime/forecasting/base/adapters/_pytorchforecasting.py](sktime/forecasting/base/adapters/_pytorchforecasting.py)
- [sktime/forecasting/base/adapters/_statsforecast.py](sktime/forecasting/base/adapters/_statsforecast.py)
- [sktime/forecasting/base/adapters/_statsmodels.py](sktime/forecasting/base/adapters/_statsmodels.py)
- [sktime/forecasting/base/adapters/_tbats.py](sktime/forecasting/base/adapters/_tbats.py)
- [sktime/forecasting/bats.py](sktime/forecasting/bats.py)
- [sktime/forecasting/darts.py](sktime/forecasting/darts.py)
- [sktime/forecasting/dummy_global.py](sktime/forecasting/dummy_global.py)
- [sktime/forecasting/dynamic_factor.py](sktime/forecasting/dynamic_factor.py)
- [sktime/forecasting/ets.py](sktime/forecasting/ets.py)
- [sktime/forecasting/exp_smoothing.py](sktime/forecasting/exp_smoothing.py)
- [sktime/forecasting/fbprophet.py](sktime/forecasting/fbprophet.py)
- [sktime/forecasting/ltsf.py](sktime/forecasting/ltsf.py)
- [sktime/forecasting/neuralforecast.py](sktime/forecasting/neuralforecast.py)
- [sktime/forecasting/prophetverse.py](sktime/forecasting/prophetverse.py)
- [sktime/forecasting/pytorchforecasting.py](sktime/forecasting/pytorchforecasting.py)
- [sktime/forecasting/sarimax.py](sktime/forecasting/sarimax.py)
- [sktime/forecasting/statsforecast.py](sktime/forecasting/statsforecast.py)
- [sktime/forecasting/structural.py](sktime/forecasting/structural.py)
- [sktime/forecasting/tbats.py](sktime/forecasting/tbats.py)
- [sktime/forecasting/tests/test_arch.py](sktime/forecasting/tests/test_arch.py)
- [sktime/forecasting/tests/test_autots_custom.py](sktime/forecasting/tests/test_autots_custom.py)
- [sktime/forecasting/tests/test_darts.py](sktime/forecasting/tests/test_darts.py)
- [sktime/forecasting/tests/test_mapa.py](sktime/forecasting/tests/test_mapa.py)
- [sktime/forecasting/tests/test_neuralforecast.py](sktime/forecasting/tests/test_neuralforecast.py)
- [sktime/forecasting/tests/test_prophet.py](sktime/forecasting/tests/test_prophet.py)
- [sktime/forecasting/tests/test_pytorchforecasting.py](sktime/forecasting/tests/test_pytorchforecasting.py)
- [sktime/forecasting/tests/test_sarimax.py](sktime/forecasting/tests/test_sarimax.py)
- [sktime/forecasting/tests/test_statsforecast.py](sktime/forecasting/tests/test_statsforecast.py)
- [sktime/forecasting/tests/test_structural.py](sktime/forecasting/tests/test_structural.py)
- [sktime/forecasting/trend/_pwl_trend_forecaster.py](sktime/forecasting/trend/_pwl_trend_forecaster.py)
- [sktime/forecasting/trend/tests/test_pwl_trend.py](sktime/forecasting/trend/tests/test_pwl_trend.py)
- [sktime/forecasting/var.py](sktime/forecasting/var.py)
- [sktime/forecasting/varmax.py](sktime/forecasting/varmax.py)
- [sktime/forecasting/vecm.py](sktime/forecasting/vecm.py)
- [sktime/utils/mlflow_sktime.py](sktime/utils/mlflow_sktime.py)
- [sktime/utils/tests/test_mlflow_sktime_model_export.py](sktime/utils/tests/test_mlflow_sktime_model_export.py)

</details>



The `sktime` library provides a unified interface for various established time series forecasting libraries. This is achieved through a robust adapter framework that translates `sktime`'s data formats and estimator lifecycle (fit/predict) into the specific requirements of external backends like `statsmodels`, `pmdarima`, `prophet`, and `neuralforecast`.

## Adapter Architecture

The adapter system is built on a hierarchy of base classes that inherit from `BaseForecaster`. These adapters handle the heavy lifting of index conversion, exogenous variable alignment, and probabilistic output formatting.

### Core Adapter Flow
The following diagram illustrates how an `sktime` estimator call is delegated to an external library.

**Adapter Delegation Pattern**
```mermaid
graph TD
    User["User Code"] -->|fit/predict| SKT["sktime Forecaster (e.g., AutoARIMA)"]
    SKT -->|_fit/_predict| ADP["Adapter (e.g., _PmdArimaAdapter)"]
    ADP -->|coerce/convert| DATA["External Data Format (e.g., np.ndarray)"]
    ADP -->|call| EXT["External Library (e.g., pmdarima.ARIMA)"]
    EXT -->|results| ADP
    ADP -->|reformat| OUT["sktime Output (pd.Series/pd.DataFrame)"]
    OUT --> User
```
Sources: `[sktime/forecasting/base/adapters/_pmdarima.py:46-67]()`, `[sktime/forecasting/base/adapters/_statsmodels.py:45-77]()`

## Statsmodels Adapter

The `_StatsModelsAdapter` `[sktime/forecasting/base/adapters/_statsmodels.py:17-18]()` provides the foundation for integrating the `statsmodels` ecosystem, including `ARIMA`, `VAR`, and `ETS`.

### Key Implementation Details
- **Index Coercion**: `statsmodels` often requires `pd.RangeIndex`. The adapter uses `_coerce_int_to_range_index` to handle integer indices `[sktime/forecasting/base/adapters/_statsmodels.py:82-83]()`.
- **Horizon Translation**: `sktime`'s `ForecastingHorizon` is converted into `start` and `end` integer offsets relative to the training data `[sktime/forecasting/base/adapters/_statsmodels.py:156-157]()`.
- **Exogenous Alignment**: It ensures that exogenous variables `X` passed during `predict` only contain indices relevant to the forecast horizon `[sktime/forecasting/base/adapters/_statsmodels.py:162-166]()`.

### Statistical Model Mapping
| sktime Class | External Backend | Multivariate |
| :--- | :--- | :--- |
| `AutoETS` `[sktime/forecasting/ets.py:17]()` | `statsmodels.tsa.exponential_smoothing.ets.ETSModel` | No |
| `VAR` `[sktime/forecasting/var.py:15]()` | `statsmodels.tsa.vector_ar.var_model.VAR` | Yes |
| `VECM` `[sktime/forecasting/vecm.py:13]()` | `statsmodels.tsa.vector_ar.vecm.VECM` | Yes |
| `ARIMA` `[sktime/forecasting/arima/_statsmodels.py:13]()` | `statsmodels.tsa.arima.model.ARIMA` | No |
| `SARIMAX` `[sktime/forecasting/sarimax.py:13]()` | `statsmodels.tsa.statespace.sarimax.SARIMAX` | No |
| `VARMAX` `[sktime/forecasting/varmax.py:13]()` | `statsmodels.tsa.statespace.varmax.VARMAX` | Yes |
| `DynamicFactor` `[sktime/forecasting/dynamic_factor.py:13]()` | `statsmodels.tsa.statespace.dynamic_factor.DynamicFactor` | Yes |
| `ARDL` `[sktime/forecasting/ardl.py:13]()` | `statsmodels.tsa.ardl.ARDL` | No |
| `Structural` `[sktime/forecasting/structural.py:13]()` | `statsmodels.tsa.statespace.structural.Structural` | No |

Sources: `[sktime/forecasting/ets.py:17-31]()`, `[sktime/forecasting/var.py:15-22]()`, `[sktime/forecasting/vecm.py:13-20]()`, `[sktime/forecasting/arima/_statsmodels.py:13]()`, `[sktime/forecasting/sarimax.py:13]()`, `[sktime/forecasting/varmax.py:13]()`, `[sktime/forecasting/dynamic_factor.py:13]()`, `[sktime/forecasting/ardl.py:13]()`, `[sktime/forecasting/structural.py:13]()`

## Pmdarima Adapter

The `_PmdArimaAdapter` `[sktime/forecasting/base/adapters/_pmdarima.py:15]()` interfaces with the `pmdarima` library, primarily for automated ARIMA model selection.

- **In-Sample Prediction**: Handles the complex logic of differencing orders where early points in a series cannot be forecast. It returns `NaN` for these points to maintain index alignment `[sktime/forecasting/base/adapters/_pmdarima.py:186-189]()`.
- **Update Logic**: Supports the `_update` method, allowing the underlying `pmdarima` model to incorporate new observations without necessarily refitting all parameters `[sktime/forecasting/base/adapters/_pmdarima.py:83-101]()`.

Sources: `[sktime/forecasting/base/adapters/_pmdarima.py:15-37]()`

## Prophet Adapter

The `_ProphetAdapter` `[sktime/forecasting/base/adapters/_fbprophet.py:15]()` wraps Facebook's `prophet` (and `neuralprophet`). 

### Data Flow and Transformation
`prophet` requires a specific `pd.DataFrame` format with columns `ds` and `y`. The adapter automates this conversion:
1. **Index Conversion**: Non-datetime indices (Integer, Period) are converted to `DatetimeIndex` as `prophet` only operates in time-space `[sktime/forecasting/base/adapters/_fbprophet.py:46-54]()`.
2. **Column Mapping**: The target series is reset into a dataframe with the required `ds` column `[sktime/forecasting/base/adapters/_fbprophet.py:94-98]()`.
3. **Component Handling**: Logic for `add_seasonality` and `add_country_holidays` is mapped from constructor parameters to `prophet` method calls `[sktime/forecasting/base/adapters/_fbprophet.py:99-119]()`.

**Prophet Adapter Data Transformation**
```mermaid
graph LR
    subgraph sktime_Space ["sktime Space"]
        Y_Series["y (pd.Series)"]
        X_DF["X (pd.DataFrame)"]
    end
    
    subgraph Adapter_Logic ["_ProphetAdapter._fit"]
        Conv["_convert_input_to_date"]
        Merge["_merge_X"]
    end
    
    subgraph Prophet_Space ["Prophet Space"]
        P_DF["df (columns=['ds', 'y', ...])"]
        Model["prophet.Prophet.fit(df)"]
    end

    Y_Series --> Conv
    X_DF --> Conv
    Conv --> Merge
    Merge --> P_DF
    P_DF --> Model
```
Sources: `[sktime/forecasting/base/adapters/_fbprophet.py:82-124]()`, `[sktime/forecasting/fbprophet.py:13-26]()`

## StatsForecast and NeuralForecast Adapters

These adapters interface with Nixtla's high-performance forecasting libraries.

### StatsForecast
The `_GeneralisedStatsForecastAdapter` `[sktime/forecasting/base/adapters/_generalised_statsforecast.py:17]()` handles a wide range of models (AutoARIMA, ETS, MSTL). It includes a unique parameter validation step that compares `sktime` parameters against the underlying `statsforecast` `__init__` signature to ensure compatibility across versions `[sktime/forecasting/base/adapters/_generalised_statsforecast.py:85-128]()`.

**StatsForecast Adapter Parameter Validation**
```mermaid
graph TD
    A[sktime Forecaster Parameters] --> B{_get_validated_statsforecast_params};
    B --> C{_get_statsforecast_class};
    C --> D[statsforecast Class __init__ Signature];
    B --> E{Compare and Filter};
    E --> F[Filtered Parameters for statsforecast];
    E --> G{Warn if Mismatched Parameters};
```
Sources: `[sktime/forecasting/base/adapters/_generalised_statsforecast.py:87-129]()`

### NeuralForecast
The `_NeuralForecastAdapter` `[sktime/forecasting/base/adapters/_neuralforecast.py:29]()` manages deep learning models. 
- **Global Forecasting**: Supports the `capability:global_forecasting` tag, allowing models to be trained on multiple parallel series (Panel data) `[sktime/forecasting/base/adapters/_neuralforecast.py:103-109]()`.
- **Internal Scaling**: Integrates `local_scaler_type` to apply per-series scaling (standard, robust, etc.) which is automatically inverted during prediction `[sktime/forecasting/base/adapters/_neuralforecast.py:39-50]()`.

Sources: `[sktime/forecasting/statsforecast.py:26-39]()`, `[sktime/forecasting/base/adapters/_neuralforecast.py:29-60]()`

## TBATS Adapter

The `_TbatsAdapter` `[sktime/forecasting/base/adapters/_tbats.py:15]()` interfaces with the `tbats` library. It specifically manages:
- **Multiprocessing**: Maps `n_jobs` to the underlying `tbats` parallel execution context `[sktime/forecasting/base/adapters/_tbats.py:80-93]()`.
- **In-Sample/Out-Sample Merging**: TBATS generates point forecasts by combining its internal `y_hat` (fitted values) with the future `forecast` results, then slicing based on the `ForecastingHorizon` `[sktime/forecasting/base/adapters/_tbats.py:172-196]()`.

Sources: `[sktime/forecasting/base/adapters/_tbats.py:16-34]()`, `[sktime/forecasting/base/adapters/_tbats.py:202-212]()`

## Darts Adapter

The `_DartsAdapter` `[sktime/forecasting/base/adapters/_darts.py:15]()` provides an interface to the `darts` library, supporting a wide range of models from statistical to deep learning.
- **Data Conversion**: Handles conversion between `sktime`'s `pd.Series` or `pd.DataFrame` and `darts.TimeSeries` objects.
- **Model Flexibility**: Allows `darts` models to be used with `sktime`'s `ForecastingHorizon` and `X` (exogenous variables) handling.

Sources: `[sktime/forecasting/base/adapters/_darts.py:15-37]()`

## AutoTS Adapter

The `_AutoTSAdapter` `[sktime/forecasting/autots.py:13]()` integrates the `AutoTS` library, which automatically selects and optimizes time series models.
- **Automated Model Selection**: Leverages `AutoTS`'s capabilities for automated model selection and hyperparameter tuning.
- **Data Preparation**: Prepares `sktime` data formats for consumption by `AutoTS`.

Sources: `[sktime/forecasting/autots.py:13-30]()`

## PyTorch Forecasting Adapter

The `_PytorchForecastingAdapter` `[sktime/forecasting/base/adapters/_pytorchforecasting.py:23]()` provides a base for integrating models from the `pytorch-forecasting` library, such as the `TemporalFusionTransformer`.
- **Hierarchical Data Support**: Designed to handle hierarchical time series data, converting `sktime`'s `pd-multiindex` and `pd_multiindex_hier` mtypes into the `TimeSeriesDataSet` format required by `pytorch-forecasting` `[sktime/forecasting/base/adapters/_pytorchforecasting.py:66-70]()`.
- **Trainer and Dataset Parameters**: Allows extensive configuration of `pytorch-forecasting`'s `TimeSeriesDataSet` and `pytorch_lightning.Trainer` via `dataset_params` and `trainer_params` `[sktime/forecasting/base/adapters/_pytorchforecasting.py:95-108]()`.
- **Model Instantiation**: The `_instantiate_model` method creates the `pytorch-forecasting` model from the dataset and specified parameters `[sktime/forecasting/base/adapters/_pytorchforecasting.py:162-170]()`.

The `PytorchForecastingTFT` `[sktime/forecasting/pytorchforecasting.py:16]()` is a concrete implementation of this adapter for the Temporal Fusion Transformer.

Sources: `[sktime/forecasting/base/adapters/_pytorchforecasting.py:23-144]()`, `[sktime/forecasting/pytorchforecasting.py:16-166]()`

---

# Page: Foundation Models and Deep Learning Forecasters

# Foundation Models and Deep Learning Forecasters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conftest.py](conftest.py)
- [sktime/forecasting/__init__.py](sktime/forecasting/__init__.py)
- [sktime/forecasting/auto_reg.py](sktime/forecasting/auto_reg.py)
- [sktime/forecasting/chronos.py](sktime/forecasting/chronos.py)
- [sktime/forecasting/chronos2.py](sktime/forecasting/chronos2.py)
- [sktime/forecasting/cisco_tsm.py](sktime/forecasting/cisco_tsm.py)
- [sktime/forecasting/es_rnn.py](sktime/forecasting/es_rnn.py)
- [sktime/forecasting/falcon_tst.py](sktime/forecasting/falcon_tst.py)
- [sktime/forecasting/flowstate.py](sktime/forecasting/flowstate.py)
- [sktime/forecasting/hf_transformers.py](sktime/forecasting/hf_transformers.py)
- [sktime/forecasting/kronos.py](sktime/forecasting/kronos.py)
- [sktime/forecasting/lagllama.py](sktime/forecasting/lagllama.py)
- [sktime/forecasting/mantis.py](sktime/forecasting/mantis.py)
- [sktime/forecasting/moirai.py](sktime/forecasting/moirai.py)
- [sktime/forecasting/moirai2.py](sktime/forecasting/moirai2.py)
- [sktime/forecasting/patch_tsmixer.py](sktime/forecasting/patch_tsmixer.py)
- [sktime/forecasting/patch_tst.py](sktime/forecasting/patch_tst.py)
- [sktime/forecasting/sundial.py](sktime/forecasting/sundial.py)
- [sktime/forecasting/tests/test_chronos.py](sktime/forecasting/tests/test_chronos.py)
- [sktime/forecasting/tests/test_cisco_tsm.py](sktime/forecasting/tests/test_cisco_tsm.py)
- [sktime/forecasting/tests/test_dynamic_dep_tags.py](sktime/forecasting/tests/test_dynamic_dep_tags.py)
- [sktime/forecasting/tests/test_flowstate.py](sktime/forecasting/tests/test_flowstate.py)
- [sktime/forecasting/tests/test_mantis.py](sktime/forecasting/tests/test_mantis.py)
- [sktime/forecasting/tests/test_timesfm2.py](sktime/forecasting/tests/test_timesfm2.py)
- [sktime/forecasting/tests/test_timesfm3.py](sktime/forecasting/tests/test_timesfm3.py)
- [sktime/forecasting/tests/test_ttm.py](sktime/forecasting/tests/test_ttm.py)
- [sktime/forecasting/timemoe.py](sktime/forecasting/timemoe.py)
- [sktime/forecasting/timer.py](sktime/forecasting/timer.py)
- [sktime/forecasting/timesfm.py](sktime/forecasting/timesfm.py)
- [sktime/forecasting/timesfm2.py](sktime/forecasting/timesfm2.py)
- [sktime/forecasting/timesfm3.py](sktime/forecasting/timesfm3.py)
- [sktime/forecasting/tirex.py](sktime/forecasting/tirex.py)
- [sktime/forecasting/ttm.py](sktime/forecasting/ttm.py)
- [sktime/libs/chronos/README.md](sktime/libs/chronos/README.md)
- [sktime/libs/chronos/__init__.py](sktime/libs/chronos/__init__.py)
- [sktime/libs/chronos/chronos.py](sktime/libs/chronos/chronos.py)
- [sktime/libs/chronos/chronos_bolt.py](sktime/libs/chronos/chronos_bolt.py)
- [sktime/libs/falcon_tst/__init__.py](sktime/libs/falcon_tst/__init__.py)
- [sktime/libs/falcon_tst/configuration_FalconTST.py](sktime/libs/falcon_tst/configuration_FalconTST.py)
- [sktime/libs/falcon_tst/modeling_FalconTST.py](sktime/libs/falcon_tst/modeling_FalconTST.py)
- [sktime/libs/granite_ttm/__init__.py](sktime/libs/granite_ttm/__init__.py)
- [sktime/libs/granite_ttm/configuration_tinytimemixer.py](sktime/libs/granite_ttm/configuration_tinytimemixer.py)
- [sktime/libs/granite_ttm/modeling_tinytimemixer.py](sktime/libs/granite_ttm/modeling_tinytimemixer.py)
- [sktime/libs/granite_ttm/tests/__init__.py](sktime/libs/granite_ttm/tests/__init__.py)
- [sktime/libs/granite_ttm/tests/test_modeling_tinytimemixer.py](sktime/libs/granite_ttm/tests/test_modeling_tinytimemixer.py)
- [sktime/libs/timemoe/timemoe.py](sktime/libs/timemoe/timemoe.py)
- [sktime/libs/timemoe/timemoe_config.py](sktime/libs/timemoe/timemoe_config.py)
- [sktime/libs/timemoe/ts_generation_mixin.py](sktime/libs/timemoe/ts_generation_mixin.py)
- [sktime/libs/timesfm/patched_decoder.py](sktime/libs/timesfm/patched_decoder.py)
- [sktime/networks/cinn.py](sktime/networks/cinn.py)
- [sktime/networks/es_rnn.py](sktime/networks/es_rnn.py)
- [sktime/networks/ltsf/models/linear.py](sktime/networks/ltsf/models/linear.py)
- [sktime/networks/ltsf/models/transformers.py](sktime/networks/ltsf/models/transformers.py)

</details>



This section documents `sktime`'s integration of Large Time Series Models (LTSMs) and deep learning forecasters. These models leverage transformer architectures and pre-training on massive datasets to provide zero-shot forecasting capabilities, where a model can predict future values for a series it has never seen during training.

`sktime` provides a unified interface for these models, handling the complexities of tensor conversion, device management (`cpu`, `cuda`), and weight loading while adhering to the standard `fit`/`predict` paradigm [sktime/forecasting/base.py:13-17]().

## Architectural Overview

The integration follows a tiered structure:
1.  **Forecaster Interface**: High-level classes inheriting from `BaseForecaster` (e.g., `ChronosForecaster`).
2.  **Internal Libraries (`sktime/libs`)**: Private vendor forks or minimal implementations of original research code to ensure stability and reduce dependency bloat [sktime/libs/README.md:1-5]().
3.  **Caching Layer**: A multiton pattern used to cache model weights in memory across estimator instances [sktime/forecasting/chronos.py:15]().

### Data Flow: From sktime to Deep Learning Kernels

The following diagram illustrates how a standard `pd.Series` or `pd.DataFrame` is processed by a foundation model forecaster.

**Deep Learning Forecaster Data Flow**
```mermaid
graph TD
    subgraph "sktime Interface Space"
        Input["y (pd.Series/DataFrame)"]
        Forecaster["ChronosForecaster.predict()"]
    end

    subgraph "Internal Processing (sktime/forecasting/chronos.py)"
        Check["_check_soft_dependencies('torch')"]
        TensorConv["Convert y to torch.Tensor"]
        Strategy["ChronosModelStrategy.predict()"]
    end

    subgraph "Vendor Library Space (sktime/libs/chronos/)"
        Pipeline["ChronosPipeline"]
        Model["ChronosModel (T5-based)"]
        Inference["Model Inference (Forward Pass)"]
    end

    Input --> Forecaster
    Forecaster --> Check
    Check --> TensorConv
    TensorConv --> Strategy
    Strategy --> Pipeline
    Pipeline --> Model
    Model --> Inference
    Inference --> Strategy
    Strategy --> Forecaster
    Forecaster --> Output["y_pred (pd.Series)"]
```
Sources: [sktime/forecasting/chronos.py:17-116](), [sktime/libs/chronos/chronos_bolt.py:1-9]()

---

## Foundation Model Implementations

### Chronos and Chronos-Bolt
Chronos is a family of pretrained time-series foundation models based on the T5 architecture. It treats time series values as tokens via quantization [sktime/forecasting/chronos.py:181-185]().

*   **`ChronosForecaster`**: Supports both vanilla Chronos and the faster `Chronos-Bolt` via strategy patterns [sktime/forecasting/chronos.py:119-178]().
*   **Strategy Pattern**: `ChronosDefaultStrategy` handles standard sampling-based models, while `ChronosBoltStrategy` handles the quantized, faster variant [sktime/forecasting/chronos.py:119-178]().
*   **Internal Fork**: Uses `sktime/libs/chronos/` to provide the `ChronosPipeline` and `ChronosBoltPipeline` [sktime/libs/chronos/chronos_bolt.py:1-42]().

Sources: [sktime/forecasting/chronos.py:179-200](), [sktime/libs/chronos/chronos_bolt.py:52-62]()

### Chronos-2
Chronos-2 is an improved encoder-only time series foundation model from Amazon, designed for zero-shot forecasting. It natively handles multivariate targets and covariates (past-only and known-future) using a group attention mechanism [sktime/forecasting/chronos2.py:19-24]().

*   **`Chronos2Forecaster`**: Provides an interface to the Chronos-2 model [sktime/forecasting/chronos2.py:12-13]().
*   **Configuration**: Allows overriding default model configurations such as `limit_prediction_length`, `torch_dtype`, `device_map`, `batch_size`, `context_length`, and `cross_learning` [sktime/forecasting/chronos2.py:30-47]().
*   **Dynamic Tags**: Adjusts `python_dependencies` if `ignore_deps` is set to `True` [sktime/forecasting/chronos2.py:129-131]().
*   **Caching**: Uses `_CachedChronos2` to load the model pipeline, preventing redundant checkpoint loads [sktime/forecasting/chronos2.py:174-176]().

Sources: [sktime/forecasting/chronos2.py:12-106](), [sktime/forecasting/chronos2.py:129-131](), [sktime/forecasting/chronos2.py:174-176]()

### TinyTimeMixer (TTM)
TTM is a compact pre-trained model (<1M parameters) developed by IBM Research for multivariate forecasting [sktime/forecasting/ttm.py:41-49]().

*   **Fit Strategies**: Supports `zero-shot`, `minimal` (lightweight adaptation), and `full` fine-tuning [sktime/forecasting/ttm.py:51-57]().
*   **Resolution Prefix Tuning**: Uses frequency tokens (e.g., 'min', 'h', 'd') to inform the model about data granularity [sktime/forecasting/ttm.py:26-37]().
*   **Internal Lib**: Supported by `sktime/libs/granite_ttm/`, which contains the `TinyTimeMixerModel` and its configuration [sktime/libs/granite_ttm/modeling_tinytimemixer.py:6-36]().

Sources: [sktime/forecasting/ttm.py:40-117](), [sktime/libs/granite_ttm/modeling_tinytimemixer.py:74-100]()

### MOIRAI (Masked Encoder-based Universal Forecaster)
Developed by Salesforce, MOIRAI uses a Masked Encoder architecture with Multi-Patch Size Training [sktime/forecasting/moirai.py:14-15]().

*   **`MOIRAIForecaster`**: Interfaces with the `uni2ts` library [sktime/forecasting/moirai.py:14-78]().
*   **Variate Packing**: Efficiently handles multivariate data by packing multiple series into a single sequence [sktime/libs/uni2ts/moirai_module.py:128-159]().
*   **Flexible Patching**: Supports multiple patch sizes (e.g., 8, 16, 32, 64, 128) within a single model [sktime/libs/uni2ts/moirai_module.py:84-102]().

Sources: [sktime/forecasting/moirai.py:14-121](), [sktime/libs/uni2ts/moirai_module.py:74-127]()

### LagLlama
LagLlama is a foundation model for univariate probabilistic time series forecasting based on a decoder-only transformer architecture. It supports both zero-shot prediction and fine-tuning [sktime/forecasting/lagllama.py:130-135]().

*   **`LagLlamaForecaster`**: Provides the `sktime` interface for LagLlama [sktime/forecasting/lagllama.py:129-130]().
*   **Workflows**: Supports "Zero-shot" (default) for fast inference and "Fine-tuning via pretrain()" for domain-specific adaptation [sktime/forecasting/lagllama.py:139-150]().
*   **Caching**: Uses `_CachedLagLlama` to ensure only one instance of the predictor is loaded per unique configuration, optimizing memory usage [sktime/forecasting/lagllama.py:13-20]().
*   **ROPE Scaling**: Can use RoPE scaling for handling longer context lengths [sktime/forecasting/lagllama.py:77-86]().

Sources: [sktime/forecasting/lagllama.py:129-174](), [sktime/forecasting/lagllama.py:13-20](), [sktime/forecasting/lagllama.py:77-86]()

### TimesFM
TimesFM (Time Series Foundation Model) is a decoder-only model from Google Research [sktime/forecasting/timesfm.py:19-24]().

*   **Patch-based Processing**: Processes input in fixed-length patches (default 32) [sktime/forecasting/timesfm.py:78-80]().
*   **Zero-Shot Focus**: Optimized for high-performance zero-shot forecasting across various frequencies [sktime/forecasting/timesfm.py:61-70]().
*   **Vendor Fork**: Uses `sktime/libs/timesfm/` to avoid the heavy dependencies of the original package while maintaining core inference logic [sktime/libs/README.md:48-49]().

Sources: [sktime/forecasting/timesfm.py:19-114](), [sktime/libs/README.md:48-49]()

### TimeMoE
TimeMoE is a decoder-only time series foundational model that uses a mixture of experts algorithm. It operates in an auto-regressive manner, enabling universal forecasting with arbitrary prediction horizons and context lengths [sktime/forecasting/timemoe.py:20-24]().

*   **`TimeMoEForecaster`**: Provides the `sktime` interface for TimeMoE [sktime/forecasting/timemoe.py:4-5]().
*   **Training Strategies**: Supports zero-shot forecasting, fine-tuning via `pretrain`, and training from scratch [sktime/forecasting/timemoe.py:28-31]().
*   **Configuration**: Allows detailed configuration of model architecture parameters like `input_size`, `hidden_size`, `num_hidden_layers`, and `num_experts` [sktime/forecasting/timemoe.py:50-80]().
*   **Sliding Window**: Uses `context_length` and `stride` for sliding-window processing during `pretrain` [sktime/forecasting/timemoe.py:104-109]().

Sources: [sktime/forecasting/timemoe.py:16-141](), [sktime/forecasting/timemoe.py:20-24](), [sktime/forecasting/timemoe.py:28-31]()

### PatchTST
PatchTST is a transformer model that splits time series data into patches for processing. It supports full training, minimal fine-tuning, and zero-shot forecasting [sktime/forecasting/patch_tst.py:34-49]().

*   **`PatchTSTForecaster`**: The `sktime` adapter for the Huggingface `PatchTST` model [sktime/forecasting/patch_tst.py:32-33]().
*   **Fit Strategies**: Offers `full`, `minimal`, and `zero-shot` strategies, similar to TinyTimeMixer [sktime/forecasting/patch_tst.py:67-92]().
*   **Configuration**: Allows detailed configuration of the PatchTST model, including `num_input_channels`, `context_length`, `patch_length`, `num_hidden_layers`, and `num_attention_heads` [sktime/forecasting/patch_tst.py:103-142]().
*   **Hugging Face Integration**: Directly uses `transformers.PatchTSTConfig` and `transformers.PatchTSTForPrediction` [sktime/forecasting/patch_tst.py:25-26]().

Sources: [sktime/forecasting/patch_tst.py:32-142](), [sktime/forecasting/patch_tst.py:67-92](), [sktime/forecasting/patch_tst.py:25-26]()

### FlowState
FlowState, developed by IBM Research, is an encoder-decoder architecture for zero-shot forecasting, employing an S5-based encoder and a functional basis decoder [sktime/forecasting/flowstate.py:22-24]().

*   **`FlowStateForecaster`**: The `sktime` interface for the FlowState model [sktime/forecasting/flowstate.py:5-6]().
*   **Univariate Only**: Currently supports only univariate time series forecasting [sktime/forecasting/flowstate.py:25]().
*   **Configuration**: Allows setting `model_path`, `revision`, `scale_factor`, and various encoder/decoder parameters via the `config` dictionary [sktime/forecasting/flowstate.py:31-87]().
*   **Probabilistic Forecasting**: `predict_proba` returns a `skpro` `HistogramQPD` based on FlowState's native quantile grid [sktime/forecasting/flowstate.py:93-96]().

Sources: [sktime/forecasting/flowstate.py:21-162](), [sktime/forecasting/flowstate.py:25](), [sktime/forecasting/flowstate.py:93-96]()

---

## Technical Implementation Details

### The Vendor Library System (`sktime/libs`)
To maintain high availability and minimize breaking changes from upstream research repositories, `sktime` uses a "vendor fork" approach in `sktime/libs/`.

| Library | Role | Source/Origin |
| :--- | :--- | :--- |
| `granite_ttm` | TinyTimeMixer implementation | IBM TSFM |
| `uni2ts` | MOIRAI model logic | Salesforce AI Research |
| `lag_llama` | Lag-Llama forecaster | time-series-foundation-models |
| `timesfm` | Google's TimesFM core | Google Research |
| `timemoe` | Mixture-of-Experts forecaster | Time-MoE |
| `chronos` | Chronos and Chronos-Bolt models | Amazon Research |
| `falcon_tst` | FalconTST model | Hugging Face |

Sources: [sktime/libs/README.md:24-61]()

### Model Component Mapping
The following diagram maps the high-level `sktime` classes to their internal components and the corresponding vendor library modules.

**System Entity Mapping**
```mermaid
classDiagram
    class BaseForecaster {
        <<interface>>
        +fit(y, X, fh)
        +predict(fh, X)
    }

    class TinyTimeMixerForecaster {
        +model_path: str
        +fit_strategy: str
        -_fit(y, X, fh)
    }

    class MOIRAIForecaster {
        +checkpoint_path: str
        +patch_size: int
        -_instantiate_patched_model()
    }

    class LagLlamaForecaster {
        +ckpt_path: str
        +context_length: int
        -_load_predictor()
    }

    class TTM_Internal {
        <<module>>
        sktime.libs.granite_ttm.modeling_tinytimemixer
        +TinyTimeMixerModel
        +TinyTimeMixerConfig
    }

    class MOIRAI_Internal {
        <<module>>
        sktime.libs.uni2ts.moirai_module
        +MoiraiModule
        +MoiraiForecast
    }

    class LagLlama_Internal {
        <<module>>
        sktime.libs.lag_llama.gluon.estimator
        +LagLlamaEstimator
    }

    BaseForecaster <|-- TinyTimeMixerForecaster
    BaseForecaster <|-- MOIRAIForecaster
    BaseForecaster <|-- LagLlamaForecaster
    TinyTimeMixerForecaster ..> TTM_Internal : uses
    MOIRAIForecaster ..> MOIRAI_Internal : uses
    LagLlamaForecaster ..> LagLlama_Internal : uses
```
Sources: [sktime/forecasting/ttm.py:40-41](), [sktime/forecasting/moirai.py:14-15](), [sktime/forecasting/lagllama.py:129-130](), [sktime/libs/granite_ttm/modeling_tinytimemixer.py:6-36](), [sktime/libs/uni2ts/moirai_module.py:74-78](), [sktime/libs/lag_llama/gluon/estimator.py:1-2]()

### Generic Hugging Face Adapters
For models not explicitly vendored, `sktime` provides generic adapters:
*   **`HFTransformersForecaster`**: A general-purpose adapter for Hugging Face `transformers` models like `Informer`, `Autoformer`, and `TimeSeriesTransformer` [sktime/forecasting/hf_transformers.py:23-30]().
*   **`PatchTSTForecaster`**: Specifically for the `PatchTST` model, supporting `full`, `minimal`, and `zero-shot` fit strategies [sktime/forecasting/patch_tst.py:36-71]().

Sources: [sktime/forecasting/hf_transformers.py:23-76](), [sktime/forecasting/patch_tst.py:36-118]()

---

## Usage Patterns

### Zero-Shot Forecasting
The primary use case for these models is zero-shot prediction, where `fit` only serves to provide the context (history) for the model, but no weights are updated.

```python
from sktime.forecasting.chronos import ChronosForecaster
from sktime.datasets import load_airline

y = load_airline()
# No training happens here, just data preparation
forecaster = ChronosForecaster(model_path="amazon/chronos-t5-tiny")
forecaster.fit(y)
y_pred = forecaster.predict(fh=[1, 2, 3])
```
Sources: [sktime/forecasting/chronos.py:228-232]()

### Fine-Tuning (Full vs Minimal)
Models like `TinyTimeMixerForecaster` and `PatchTSTForecaster` allow for weight updates:
*   **Full**: Updates all model parameters [sktime/forecasting/patch_tst.py:74-81]().
*   **Minimal**: Only updates/reinitializes weights where shapes mismatch (e.g., if changing the prediction horizon or context length) [sktime/forecasting/patch_tst.py:83-91]().

Sources: [sktime/forecasting/ttm.py:91-104](), [sktime/forecasting/patch_tst.py:71-95]()

---

# Page: Probabilistic Wrappers and Hierarchical Forecasting

# Probabilistic Wrappers and Hierarchical Forecasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/related_software.rst](docs/source/related_software.rst)
- [sktime/datatypes/_adapter/gluonts.py](sktime/datatypes/_adapter/gluonts.py)
- [sktime/datatypes/_adapter/tests/test_gluonts.py](sktime/datatypes/_adapter/tests/test_gluonts.py)
- [sktime/forecasting/compose/_grouped.py](sktime/forecasting/compose/_grouped.py)
- [sktime/forecasting/compose/_hierarchy_ensemble.py](sktime/forecasting/compose/_hierarchy_ensemble.py)
- [sktime/forecasting/compose/_transform_select_forecaster.py](sktime/forecasting/compose/_transform_select_forecaster.py)
- [sktime/forecasting/compose/tests/test_hierarchy_ensemble.py](sktime/forecasting/compose/tests/test_hierarchy_ensemble.py)
- [sktime/forecasting/enbpi.py](sktime/forecasting/enbpi.py)
- [sktime/forecasting/reconcile.py](sktime/forecasting/reconcile.py)
- [sktime/forecasting/tests/test_interval_wrappers.py](sktime/forecasting/tests/test_interval_wrappers.py)
- [sktime/forecasting/tests/test_reconcile.py](sktime/forecasting/tests/test_reconcile.py)
- [sktime/transformations/tests/test_optionalpassthrough.py](sktime/transformations/tests/test_optionalpassthrough.py)

</details>



This page documents `sktime`'s capabilities for probabilistic forecasting and handling hierarchical or grouped time series data. It covers estimators that provide prediction intervals, such as `ConformalIntervals` and `EnbPIForecaster`, as well as strategies for forecasting hierarchical data, including `ReconcilerForecaster` and `HierarchyEnsembleForecaster`. The page delves into their implementation details, data flow, and key functionalities.

## Probabilistic Forecasting Wrappers

`sktime` provides wrappers that enhance existing forecasters with probabilistic forecasting capabilities, allowing them to produce prediction intervals or variances.

### ConformalIntervals

The `ConformalIntervals` wrapper [sktime/forecasting/conformal.py:10-10]() allows any `sktime` forecaster to produce prediction intervals using conformal prediction techniques. Conformal prediction is a framework for quantifying the uncertainty of predictions, providing statistically valid prediction intervals without strong distributional assumptions.

The core idea is to use a calibration set to estimate the non-conformity scores, which measure how "unusual" a new observation is compared to past observations. These scores are then used to construct prediction intervals.

**Implementation Details:**
The `ConformalIntervals` class wraps a base `forecaster`. During `fit`, it performs an internal sliding window cross-validation on the training data to generate residuals. These residuals are then used to compute the non-conformity scores.

- `_fit(self, y, X, fh)`:
    - Clones the base `forecaster` and fits it on the training data `y` and `X`.
    - If `initial_window` is provided, it performs a sliding window evaluation to compute residuals. This involves iterating through windows of the training data, fitting the base forecaster, and making predictions to calculate errors.
    - The `residuals_matrix_` is stored, which contains the absolute errors from this internal cross-validation. [sktime/forecasting/conformal.py:103-103]()
- `_predict_interval(self, fh, X, coverage)`:
    - First, it calls the base forecaster's `predict` method to get point forecasts.
    - It then uses the `residuals_matrix_` to determine the prediction intervals. For a given `coverage` level, it calculates the appropriate quantile of the absolute residuals to define the interval width around the point forecast.
    - The `sample_frac` parameter [sktime/forecasting/conformal.py:104-104]() can be used to sample a fraction of the residuals, which can be useful for large datasets.

**Data Flow:**

```mermaid
graph TD
    A[Input: y, X, fh] --> B{ConformalIntervals.fit(y, X, fh)}
    B --> C{BaseForecaster.fit(y_train_window, X_train_window)}
    C --> D{BaseForecaster.predict(fh_window, X_test_window)}
    D --> E[Calculate Residuals]
    E --> F[Store residuals_matrix_]
    F --> G{ConformalIntervals.predict_interval(fh, X, coverage)}
    G --> H{BaseForecaster.predict(fh, X)}
    H --> I[Point Forecasts]
    I --> J[Use residuals_matrix_ to compute interval width]
    J --> K[Output: Prediction Intervals]
```

**Key Functions/Classes:**
- `ConformalIntervals` [sktime/forecasting/conformal.py:10-10](): The main wrapper class.
- `_fit` [sktime/forecasting/conformal.py:100-100](): Handles the fitting process and internal residual calculation.
- `_predict_interval` [sktime/forecasting/conformal.py:130-130](): Computes prediction intervals based on the fitted residuals.
- `residuals_matrix_`: Stores the absolute errors used for interval calculation.

Sources:
* [sktime/forecasting/conformal.py]()
* [sktime/forecasting/tests/test_interval_wrappers.py:20-20]()

### EnbPIForecaster

The `EnbPIForecaster` [sktime/forecasting/enbpi.py:14-14]() combines `sktime` forecasters with `tsbootstrap` bootstrappers and the EnbPI (Ensemble Bootstrap Prediction Interval) algorithm from `fortuna` to generate prediction intervals. This approach leverages bootstrapping to create multiple versions of the training data, fits a base forecaster on each, and then uses the EnbPI algorithm to construct statistically sound prediction intervals.

**Implementation Details:**
The forecaster operates in two main phases: training and prediction.

**Training (`_fit`):**
1. **Bootstrap Sampling:** It uses a `bootstrap_transformer` (e.g., `MovingBlockBootstrap`) to generate multiple bootstrap samples of the input time series `y`. Crucially, this transformer must return the indices of the original time series for each bootstrap sample. [sktime/forecasting/enbpi.py:31-37]()
2. **Forecaster Fitting:** For each bootstrap sample, a clone of the base `forecaster` is fitted. The fitting is done on a subset of the bootstrap sample, excluding the last `max(fh)` values, which are reserved for in-sample prediction. [sktime/forecasting/enbpi.py:39-40]()
3. **In-sample Prediction:** Each fitted forecaster then predicts the held-out last `max(fh)` values of its corresponding bootstrap sample. [sktime/forecasting/enbpi.py:41-42]()
4. **Store Results:** The predictions and the original indices from the bootstrap samples are stored for use in `predict_interval`.

**Prediction (`_predict`, `_predict_interval`):**
1. **Point Forecast:** For `_predict`, the point forecasts are generated by averaging (or taking the median of) the predictions from all fitted forecasters on the new `fh` and `X`. [sktime/forecasting/enbpi.py:45-46]()
2. **Prediction Intervals:** For `_predict_interval`, the `EnbPI` algorithm from `fortuna` is used. It takes the stored bootstrap indices, the in-sample predictions from the `_fit` step, the point predictions for the test set, and the desired `coverage` to calculate the prediction intervals. [sktime/forecasting/enbpi.py:50-56]()

**Data Flow:**

```mermaid
graph TD
    A[Input: y, X, fh] --> B{EnbPIForecaster.fit(y, X, fh)}
    B --> C[BootstrapTransformer.fit_transform(y)]
    C --> D{For each bootstrap sample:}
    D --> E[Clone BaseForecaster]
    E --> F[Fit on bootstrap sample (excluding last fh)]
    F --> G[Predict last fh of bootstrap sample]
    G --> H[Store bootstrap_indices, in_sample_preds]
    H --> I{EnbPIForecaster.predict(fh, X)}
    I --> J[BaseForecasters.predict(fh, X)]
    J --> K[Aggregate predictions (mean/median)]
    K --> L[Output: Point Forecasts]
    H --> M{EnbPIForecaster.predict_interval(fh, X, coverage)}
    M --> N[EnbPI algorithm (from fortuna)]
    N --> O[Output: Prediction Intervals]
```

**Key Functions/Classes:**
- `EnbPIForecaster` [sktime/forecasting/enbpi.py:14-14](): The main forecaster class.
- `forecaster`: The base `sktime` forecaster to be wrapped. [sktime/forecasting/enbpi.py:126-126]()
- `bootstrap_transformer`: A `tsbootstrap.BootstrapTransformer` instance, configured to return indices. [sktime/forecasting/enbpi.py:127-127]()
- `_fit` [sktime/forecasting/enbpi.py:170-170](): Orchestrates the bootstrapping, fitting, and in-sample prediction.
- `_predict` [sktime/forecasting/enbpi.py:230-230](): Computes the aggregated point forecasts.
- `_predict_interval` [sktime/forecasting/enbpi.py:246-246](): Uses the `fortuna.enbpi.EnbPI` class to calculate prediction intervals.
- `_aggregation_function`: Either `np.mean` or `np.median` based on `aggregation_function` parameter. [sktime/forecasting/enbpi.py:138-141]()

Sources:
* [sktime/forecasting/enbpi.py]()

## Hierarchical and Grouped Forecasting

`sktime` offers specialized forecasters and transformers for handling hierarchical or grouped time series data, ensuring consistency and potentially improving forecast accuracy across different levels of aggregation.

### ReconcilerForecaster

The `ReconcilerForecaster` [sktime/forecasting/reconcile.py:15-15]() is designed to make forecasts in a hierarchy of time series sum together appropriately, a process known as reconciliation. It first generates base forecasts for each series in the hierarchy using a specified forecaster, and then adjusts these forecasts to ensure hierarchical consistency. This reconciliation step can often improve forecast accuracy.

**Implementation Details:**
The `ReconcilerForecaster` wraps a base `forecaster` and applies a chosen reconciliation `method`.

- `_fit(self, y, X, fh)`:
    - It first ensures that the input `y` (and `X` if provided) includes all aggregate levels by calling `_add_totals` if necessary. [sktime/forecasting/reconcile.py:182-182]()
    - It then fits the base `forecaster` to the aggregated hierarchical data. [sktime/forecasting/reconcile.py:190-190]()
    - The `_fit` method also initializes a `Reconciler` transformer based on the specified `method` (e.g., "mint_shrink", "ols", "bu"). This `Reconciler` transformer is responsible for the actual reconciliation logic. [sktime/forecasting/reconcile.py:200-200]()
    - The `Reconciler` transformer is fitted on the residuals of the base forecaster's in-sample predictions to learn the relationships and covariance structures needed for reconciliation. [sktime/forecasting/reconcile.py:210-210]()
- `_predict(self, fh, X)`:
    - The base `forecaster` first generates raw predictions for all series in the hierarchy. [sktime/forecasting/reconcile.py:240-240]()
    - These raw predictions are then passed to the fitted `Reconciler` transformer's `transform` method, which adjusts them to be hierarchically consistent. [sktime/forecasting/reconcile.py:243-243]()
    - The `return_totals` parameter [sktime/forecasting/reconcile.py:171-171]() controls whether the output includes the aggregated total levels or only the bottom-level series.

**Reconciliation Methods:**
The `method` parameter [sktime/forecasting/reconcile.py:33-43]() supports various reconciliation approaches, which are mapped to different `sktime.transformations.hierarchical.reconcile` classes:
- `"mint_cov"`, `"mint_shrink"`, `"ols"`, `"wls_var"`, `"wls_str"`: These typically map to `OptimalReconciler` or `NonNegativeOptimalReconciler` with different covariance matrix estimation strategies. [sktime/forecasting/reconcile.py:143-152]()
- `"bu"`: Maps to `BottomUpReconciler`. [sktime/forecasting/reconcile.py:143-143]()
- `"td_fcst"`: Maps to `TopdownReconciler` based on forecast proportions. [sktime/forecasting/reconcile.py:150-150]()

**Data Flow:**

```mermaid
graph TD
    A[Input: Hierarchical y, X, fh] --> B{ReconcilerForecaster.fit(y, X, fh)}
    B --> C[Ensure y has total levels (Aggregator)]
    C --> D{BaseForecaster.fit(y_agg, X_agg)}
    D --> E[BaseForecaster.predict(fh_in_sample, X_in_sample)]
    E --> F[Calculate Residuals]
    F --> G{ReconcilerTransformer.fit(residuals)}
    G --> H{ReconcilerForecaster.predict(fh, X)}
    H --> I[BaseForecaster.predict(fh, X)]
    I --> J[Raw Predictions]
    J --> K{ReconcilerTransformer.transform(raw_predictions)}
    K --> L[Output: Reconciled Predictions (with/without totals)]
```

**Key Functions/Classes:**
- `ReconcilerForecaster` [sktime/forecasting/reconcile.py:15-15](): The main forecaster for hierarchical reconciliation.
- `forecaster`: The base `sktime` forecaster used to generate initial predictions. [sktime/forecasting/reconcile.py:170-170]()
- `method`: Specifies the reconciliation strategy. [sktime/forecasting/reconcile.py:171-171]()
- `_decode_reconciler_method` [sktime/forecasting/reconcile.py:119-119](): Maps string method names to `Reconciler` transformer classes.
- `_add_totals` [sktime/forecasting/reconcile.py:177-177](): Utility to add aggregate levels using `Aggregator`.
- `_fit` [sktime/forecasting/reconcile.py:182-182](): Fits the base forecaster and the reconciliation transformer.
- `_predict` [sktime/forecasting/reconcile.py:230-230](): Generates and reconciles predictions.
- `return_totals`: Boolean flag to control output format. [sktime/forecasting/reconcile.py:171-171]()

Sources:
* [sktime/forecasting/reconcile.py]()
* [sktime/forecasting/tests/test_reconcile.py]()

### HierarchyEnsembleForecaster

The `HierarchyEnsembleForecaster` [sktime/forecasting/compose/_hierarchy_ensemble.py:17-17]() allows applying different univariate forecasters to different levels of aggregation or specific hierarchical nodes within a hierarchical time series dataset. This provides flexibility to tailor forecasting models to the characteristics of different parts of the hierarchy.

**Implementation Details:**
The forecaster takes a list of `forecasters`, each associated with a specific `level` (integer, 0 for top-most) or `node` (tuple of strings). A `default` forecaster can be provided for levels/nodes not explicitly specified.

- `__init__(self, forecasters, by='level', default=None, backend=None, backend_params=None)`:
    - `forecasters`: A list of tuples `(name, estimator, target_level_or_node)`. [sktime/forecasting/compose/_hierarchy_ensemble.py:39-40]()
    - `by`: Determines whether forecasters are applied `by='level'` or `by='node'`. [sktime/forecasting/compose/_hierarchy_ensemble.py:47-47]()
    - `default`: A forecaster to use for any levels/nodes not covered by `forecasters`. [sktime/forecasting/compose/_hierarchy_ensemble.py:53-53]()
    - `backend` and `backend_params`: Support parallelization of fitting and prediction across different hierarchical components. [sktime/forecasting/compose/_hierarchy_ensemble.py:57-99]()
- `_fit(self, y, X, fh)`:
    - It first aggregates the input `y` to include all hierarchical levels using `Aggregator`. [sktime/forecasting/compose/_hierarchy_ensemble.py:200-200]()
    - It then identifies which forecaster (from `forecasters` or `default`) should be applied to each unique level or node based on the `by` parameter.
    - For each identified group (level or node), it extracts the relevant subset of `y` and `X`.
    - It then fits the corresponding forecaster to this subset. This process can be parallelized using the specified `backend`. [sktime/forecasting/compose/_hierarchy_ensemble.py:210-210]()
    - The fitted forecasters and their associated levels/nodes are stored in `fitted_list_`. [sktime/forecasting/compose/_hierarchy_ensemble.py:212-212]()
- `_predict(self, fh, X)`:
    - For each entry in `fitted_list_`, it retrieves the fitted forecaster and the corresponding data subset.
    - It then calls `predict` on each fitted forecaster with the appropriate `fh` and `X`.
    - The individual predictions are then concatenated back into a single hierarchical `pd.DataFrame`. [sktime/forecasting/compose/_hierarchy_ensemble.py:260-260]()

**Data Flow:**

```mermaid
graph TD
    A[Input: Hierarchical y, X, fh] --> B{HierarchyEnsembleForecaster.fit(y, X, fh)}
    B --> C[Aggregate y (Aggregator)]
    C --> D{Identify groups (by 'level' or 'node')}
    D --> E{For each group (level/node):}
    E --> F[Extract y_subset, X_subset]
    E --> G[Select Forecaster (from forecasters or default)]
    G --> H[Clone and Fit Forecaster on y_subset, X_subset]
    H --> I[Store fitted_forecaster, group_identifier]
    I --> J{HierarchyEnsembleForecaster.predict(fh, X)}
    J --> K{For each stored fitted_forecaster:}
    K --> L[Predict on corresponding X_subset]
    L --> M[Concatenate all predictions]
    M --> N[Output: Hierarchical Predictions]
```

**Key Functions/Classes:**
- `HierarchyEnsembleForecaster` [sktime/forecasting/compose/_hierarchy_ensemble.py:17-17](): The main class for ensemble forecasting on hierarchical data.
- `forecasters`: List of `(name, estimator, target)` tuples. [sktime/forecasting/compose/_hierarchy_ensemble.py:39-40]()
- `by`: Strategy for grouping ('level' or 'node'). [sktime/forecasting/compose/_hierarchy_ensemble.py:47-47]()
- `default`: Fallback forecaster. [sktime/forecasting/compose/_hierarchy_ensemble.py:53-53]()
- `_fit` [sktime/forecasting/compose/_hierarchy_ensemble.py:190-190](): Handles the fitting of individual forecasters per group.
- `_predict` [sktime/forecasting/compose/_hierarchy_ensemble.py:250-250](): Collects and concatenates predictions from all fitted forecasters.
- `parallelize` [sktime/utils/parallel.py:1-1]() (used internally): Enables parallel execution of fitting and prediction.

Sources:
* [sktime/forecasting/compose/_hierarchy_ensemble.py]()
* [sktime/forecasting/compose/tests/test_hierarchy_ensemble.py]()

### ForecastByLevel

The `ForecastByLevel` [sktime/forecasting/compose/_grouped.py:16-16]() compositor applies multiple copies of a `forecaster` either by instance, by panel, or globally. It's a flexible way to handle grouped data where you might want to fit separate models to different granularities of the time series.

**Implementation Details:**
- `__init__(self, forecaster, groupby="local")`:
    - `forecaster`: The base `sktime` forecaster to be cloned and applied. [sktime/forecasting/compose/_grouped.py:84-84]()
    - `groupby`: Determines the grouping strategy:
        - `"local"`: Fits a clone of `forecaster` per time series instance (lowest hierarchy level). [sktime/forecasting/compose/_grouped.py:33-33]()
        - `"global"`: Fits one `forecaster` to the entire pooled dataset, ignoring hierarchical levels. [sktime/forecasting/compose/_grouped.py:34-34]()
        - `"panel"`: Fits a clone of `forecaster` per panel (second lowest level). [sktime/forecasting/compose/_grouped.py:35-35]()
- `_fit(self, y, X, fh)`:
    - Based on the `groupby` parameter, it determines how to split the input `y` and `X` into sub-datasets.
    - For each sub-dataset, it clones the base `forecaster` and fits it.
    - The fitted forecasters are stored in `forecasters_` (if multiple) or `forecaster_` (if `groupby="global"`).
- `_predict(self, fh, X)`:
    - It iterates through the stored fitted forecasters.
    - For each forecaster, it extracts the relevant `X` data (if provided) and calls `predict`.
    - The individual predictions are then combined back into a single output.

**Data Flow:**

```mermaid
graph TD
    A[Input: Hierarchical y, X, fh] --> B{ForecastByLevel.fit(y, X, fh)}
    B --> C{Determine Grouping Strategy (groupby)}
    C -- "local" --> D[Split y, X by instance]
    C -- "panel" --> E[Split y, X by panel]
    C -- "global" --> F[Use entire y, X]
    D & E & F --> G{For each split/entire dataset:}
    G --> H[Clone BaseForecaster]
    H --> I[Fit ClonedForecaster]
    I --> J[Store FittedForecaster]
    J --> K{ForecastByLevel.predict(fh, X)}
    K --> L{For each FittedForecaster:}
    L --> M[Predict on corresponding X_subset]
    M --> N[Combine all predictions]
    N --> O[Output: Predictions]
```

**Key Functions/Classes:**
- `ForecastByLevel` [sktime/forecasting/compose/_grouped.py:16-16](): The main compositor class.
- `forecaster`: The base forecaster. [sktime/forecasting/compose/_grouped.py:84-84]()
- `groupby`: The grouping strategy. [sktime/forecasting/compose/_grouped.py:85-85]()
- `forecaster_`: Stores a single fitted forecaster if `groupby="global"`. [sktime/forecasting/compose/_grouped.py:43-43]()
- `forecasters_`: Stores a `pd.DataFrame` of fitted forecasters if `groupby` is "local" or "panel". [sktime/forecasting/compose/_grouped.py:44-44]()

Sources:
* [sktime/forecasting/compose/_grouped.py]()

### GroupbyCategoryForecaster

The `GroupbyCategoryForecaster` [sktime/forecasting/compose/_grouped.py:157-157]() is a meta-estimator that allows choosing a global forecaster based on a category or cluster of time series. It's a programmatic generalization of approaches like "cluster then apply forecaster" or heuristics that apply different forecasters based on time series characteristics (e.g., smooth, erratic, intermittent, lumpy).

**Implementation Details:**
This forecaster works by first transforming the input time series into a category using a `transformer`. Based on this category, it selects a pre-defined forecaster from a dictionary and applies it to the entire group of time series belonging to that category.

- `__init__(self, forecasters, transformer=None, fallback_forecaster=None)`:
    - `forecasters`: A dictionary where keys are categories (e.g., "smooth", "erratic") and values are `sktime` forecasters. [sktime/forecasting/compose/_grouped.py:172-173]()
    - `transformer`: A series-to-primitives `sktime` transformer (or clusterer) that generates a category for each time series. The transformer must store the generated category in the first column of its output.
    - `fallback_forecaster`: An optional forecaster to use if a generated category doesn't match any in `forecasters`.
- `_fit(self, y, X, fh)`:
    - The `transformer` is applied to `y` (and `X` if applicable) to generate categories for each time series.
    - Time series are then grouped by these categories.
    - For each category, the corresponding forecaster from `self.forecasters` (or the `fallback_forecaster`) is selected.
    - This selected forecaster is then fitted to all time series belonging to that category.
- `_predict(self, fh, X)`:
    - Similar to `_fit`, it groups the input `X` by the categories determined during `fit`.
    - For each group, it uses the corresponding fitted forecaster to make predictions.
    - All predictions are then combined into a single output.

**Distinction from `TransformSelectForecaster`:**
Unlike `TransformSelectForecaster` [sktime/forecasting/compose/_transform_select_forecaster.py:11-11](), which applies a transformer to *each individual time series* and then selects a forecaster for *that single series*, `GroupbyCategoryForecaster` applies the transformer to the *entire dataset*, groups series by the *resulting categories*, and then applies a *single forecaster to all series within each category*. This makes `GroupbyCategoryForecaster` suitable for "global" application of forecasters per category, rather than "local" application per series.

**Data Flow:**

```mermaid
graph TD
    A[Input: Hierarchical y, X, fh] --> B{GroupbyCategoryForecaster.fit(y, X, fh)}
    B --> C[Transformer.fit_transform(y)]
    C --> D[Generated Categories for each series]
    D --> E{Group series by Category}
    E --> F{For each Category Group:}
    F --> G[Select Forecaster (from dict or fallback)]
    G --> H[Fit SelectedForecaster on Category Group data]
    H --> I[Store FittedForecaster_category]
    I --> J{GroupbyCategoryForecaster.predict(fh, X)}
    J --> K{Group X by Category (from fit)}
    K --> L{For each Category Group:}
    L --> M[Use FittedForecaster_category to predict on X_group]
    M --> N[Combine all predictions]
    N --> O[Output: Hierarchical Predictions]
```

**Key Functions/Classes:**
- `GroupbyCategoryForecaster` [sktime/forecasting/compose/_grouped.py:157-157](): The main class.
- `forecasters`: Dictionary mapping categories to forecasters. [sktime/forecasting/compose/_grouped.py:172-173]()
- `transformer`: Used to assign categories to time series. [sktime/forecasting/compose/_grouped.py:174-174]()
- `fallback_forecaster`: Optional forecaster for unmapped categories. [sktime/forecasting/compose/_grouped.py:175-175]()

Sources:
* [sktime/forecasting/compose/_grouped.py]()
* [sktime/forecasting/compose/_transform_select_forecaster.py]()

---

# Page: Classification

# Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/base/_base_panel.py](sktime/base/_base_panel.py)
- [sktime/classification/all/__init__.py](sktime/classification/all/__init__.py)
- [sktime/classification/base.py](sktime/classification/base.py)
- [sktime/classification/distance_based/__init__.py](sktime/classification/distance_based/__init__.py)
- [sktime/classification/dummy/_dummy.py](sktime/classification/dummy/_dummy.py)
- [sktime/classification/early_classification/base.py](sktime/classification/early_classification/base.py)
- [sktime/classification/kernel_based/__init__.py](sktime/classification/kernel_based/__init__.py)
- [sktime/classification/kernel_based/_svc.py](sktime/classification/kernel_based/_svc.py)
- [sktime/classification/kernel_based/tests/__init__.py](sktime/classification/kernel_based/tests/__init__.py)
- [sktime/classification/shapelet_based/__init__.py](sktime/classification/shapelet_based/__init__.py)
- [sktime/classification/shapelet_based/_mrseql.py](sktime/classification/shapelet_based/_mrseql.py)
- [sktime/classification/shapelet_based/_mrsqm.py](sktime/classification/shapelet_based/_mrsqm.py)
- [sktime/classification/tests/test_all_classifiers.py](sktime/classification/tests/test_all_classifiers.py)
- [sktime/classification/tests/test_base.py](sktime/classification/tests/test_base.py)
- [sktime/detection/all/__init__.py](sktime/detection/all/__init__.py)
- [sktime/forecasting/all/__init__.py](sktime/forecasting/all/__init__.py)
- [sktime/forecasting/tests/test_categorical.py](sktime/forecasting/tests/test_categorical.py)
- [sktime/param_est/base.py](sktime/param_est/base.py)
- [sktime/performance_metrics/_annotation/__init__.py](sktime/performance_metrics/_annotation/__init__.py)
- [sktime/performance_metrics/_annotation/metrics.py](sktime/performance_metrics/_annotation/metrics.py)
- [sktime/performance_metrics/all/__init__.py](sktime/performance_metrics/all/__init__.py)
- [sktime/performance_metrics/tests/test_annotation_metrics.py](sktime/performance_metrics/tests/test_annotation_metrics.py)
- [sktime/performance_metrics/tests/test_segmentation_metrics.py](sktime/performance_metrics/tests/test_segmentation_metrics.py)
- [sktime/regression/all/__init__.py](sktime/regression/all/__init__.py)
- [sktime/regression/base.py](sktime/regression/base.py)
- [sktime/regression/interval_based/__init__.py](sktime/regression/interval_based/__init__.py)
- [sktime/regression/tests/test_all_regressors.py](sktime/regression/tests/test_all_regressors.py)
- [sktime/transformations/all/__init__.py](sktime/transformations/all/__init__.py)
- [sktime/transformations/tests/test_categorical_in_composite.py](sktime/transformations/tests/test_categorical_in_composite.py)
- [sktime/utils/_testing/scenarios_param_est.py](sktime/utils/_testing/scenarios_param_est.py)
- [sktime/utils/sklearn/_metrics.py](sktime/utils/sklearn/_metrics.py)

</details>



Time series classification in sktime predicts class labels for time series data. The classification module provides a unified interface through `BaseClassifier` and implements various algorithm families optimized for time series characteristics. These include dictionary-based methods that convert series to symbolic representations, distance-based methods that use specialized time series distance measures, interval-based methods that extract features from random intervals, and shapelet-based methods that discover discriminative subsequences.

All classifiers inherit from `BaseClassifier` which provides standardized `fit`, `predict`, and `predict_proba` methods compatible with scikit-learn workflows.

## Classification Module Architecture

Classification Module Structure
```mermaid
graph TB
    subgraph "Base Layer"
        BaseEstimator["BaseEstimator<br/>sktime/base/_base.py"]
        BaseClassifier["BaseClassifier<br/>sktime/classification/base.py"]
    end
    
    subgraph "Algorithm Families"
        DictionaryBased["Dictionary-Based<br/>sktime/classification/dictionary_based/"]
        DistanceBased["Distance-Based<br/>sktime/classification/distance_based/"]
        IntervalBased["Interval-Based<br/>sktime/classification/interval_based/"]
        ShapeletBased["Shapelet-Based<br/>sktime/classification/shapelet_based/"]
        KernelBased["Kernel-Based<br/>sktime/classification/kernel_based/"]
    end
    
    subgraph "Dictionary-Based Classifiers"
        BOSS["BOSSEnsemble<br/>_boss.py"]
        TDE["TemporalDictionaryEnsemble<br/>_tde.py"]
WEASEL["WEASEL<br/>_weasel.py"]
        MUSE["MUSE<br/>_muse.py"]
        CBOSS["ContractableBOSS<br/>_cboss.py"]
    end
    
    subgraph "Distance-Based Classifiers"
        KNN["KNeighborsTimeSeriesClassifier<br/>_time_series_neighbors.py"]
        ElasticEns["ElasticEnsemble<br/>_elastic_ensemble.py"]
        ProxForest["ProximityForest<br/>_proximity_forest.py"]
    end
    
    subgraph "Interval/Shapelet/Kernel Classifiers"
        TSF["TimeSeriesForestClassifier<br/>_tsf.py"]
        STC["ShapeletTransformClassifier<br/>_stc.py"]
        Arsenal["Arsenal<br/>_arsenal.py"]
    end
    
    BaseEstimator --> BaseClassifier
    BaseClassifier --> DictionaryBased
    BaseClassifier --> DistanceBased
    BaseClassifier --> IntervalBased
    BaseClassifier --> ShapeletBased
    BaseClassifier --> KernelBased
    
    DictionaryBased --> BOSS
    DictionaryBased --> TDE
    DictionaryBased --> WEASEL
    DictionaryBased --> MUSE
    DictionaryBased --> CBOSS
    
    DistanceBased --> KNN
    DistanceBased --> ElasticEns
    DistanceBased --> ProxForest
    
    IntervalBased --> TSF
    ShapeletBased --> STC
    KernelBased --> Arsenal
```

Sources: [sktime/classification/base.py:35-89](), [sktime/classification/distance_based/_elastic_ensemble.py:31-102](), [sktime/classification/distance_based/_proximity_forest.py:658-721](), [sktime/classification/distance_based/_time_series_neighbors.py:28-140](), [sktime/classification/shapelet_based/_stc.py:20-144]()

## BaseClassifier Interface

The `BaseClassifier` class in [sktime/classification/base.py:35-89]() provides the unified interface for all time series classifiers. It inherits from `BasePanelMixin` and `BaseEstimator`, following scikit-learn conventions while supporting time series specific data types.

### Core Methods

| Method | Description | Returns |
|--------|-------------|---------|
| `fit(X, y)` | Train the classifier on time series X with labels y. Calls `_fit` internally. | `self` |
| `predict(X)` | Predict class labels for time series X. Calls `_predict` internally. | `ndarray` of shape (n_instances,) |
| `predict_proba(X)` | Predict class probabilities for time series X. Calls `_predict_proba` internally. | `ndarray` of shape (n_instances, n_classes) |
| `get_fitted_params()` | Retrieve fitted parameters from the estimator. | `dict` |

### Implementation Requirements

Concrete classifiers must implement:
- **`_fit(X, y)`**: Core training logic. X is typically converted to `numpy3D` format (n_instances, n_channels, n_timepoints) by default [sktime/classification/base.py:53-54]().
- **`_predict(X)`**: Core prediction logic. Returns predicted class labels.
- **`_predict_proba(X)`** (optional): Returns class probability estimates.

The base class handles all data validation, type conversion, and vectorization automatically based on capability tags [sktime/classification/base.py:31-35]().

### Key Capability Tags

Classifiers declare their capabilities via the `_tags` dictionary [sktime/classification/base.py:51-71]():

| Tag | Purpose |
|-----|---------|
| `capability:multivariate` | Whether classifier handles multivariate time series. |
| `capability:unequal_length` | Whether classifier handles unequal length series. |
| `capability:missing_values` | Whether classifier handles missing values. |
| `capability:predict_proba` | Whether `predict_proba` is available. |
| `capability:contractable` | Whether classifier supports time-limited training (contracts). |
| `object_type` | Algorithm family (e.g., "classifier", "early_classifier"). |

For details on the `BaseClassifier` interface, including panel base classes and classification-specific tags, see [BaseClassifier](#4.1). For early classification, refer to `BaseEarlyClassifier` [sktime/classification/early_classification/base.py:38-84]().

Sources: [sktime/classification/base.py:35-105](), [sktime/classification/base.py:51-71](), [sktime/classification/early_classification/base.py:38-84]()

## Algorithm Families

sktime organizes time series classifiers into several algorithm families, each exploiting different characteristics of time series data.

### Dictionary-Based Classifiers

Dictionary-based classifiers convert time series to symbolic representations using sliding windows and discretization via the Symbolic Fourier Approximation (SFA) transform.

Dictionary-Based Classification Pipeline
```mermaid
graph LR
    TimeSeries["Time Series<br/>X: (n_instances, n_dims, length)"]
    SFA["SFA Transform<br/>sktime/transformations/dictionary_based/"]
    Histogram["Word Histograms<br/>Bag of Patterns"]
    Distance["Histogram Distance<br/>or Linear Model"]
    Prediction["Class Prediction"]
    
    TimeSeries --> SFA
    SFA --> Histogram
    Histogram --> Distance
    Distance --> Prediction
```

Key classifiers:
- **BOSSEnsemble**: An ensemble of Bag of Symbolic Fourier Approximation Symbols (BOSS). Uses 1-NN with a bespoke asymmetric distance function.
- **TemporalDictionaryEnsemble (TDE)**: Advanced dictionary ensemble using Gaussian process parameter selection and spatial pyramids.
- **WEASEL**: Word Extraction for Time Series Classification. Builds a BoP model and learns a logistic regression or Ridge classifier.
- **MUSE**: Multivariate Symbolic Extension. The multivariate version of WEASEL.
- **ContractableBOSS (cBOSS)**: A faster, time-contractable version of BOSS that randomly samples parameters.

For details on these algorithms and the SFA transformation, see [Dictionary-based Classifiers](#4.2).

Sources: [sktime/classification/base.py:51-71]()

### Distance-Based Classifiers

Distance-based classifiers use specialized time series distance measures (like DTW) with nearest-neighbor approaches.

Distance-Based Classification Flow
```mermaid
graph LR
    TimeSeries["Time Series<br/>X_test"]
    Dist["Distance Measure<br/>sktime.dists_kernels"]
    KNN["KNeighborsTimeSeriesClassifier<br/>sktime/classification/distance_based/_time_series_neighbors.py"]
    Vote["Majority Vote<br/>or Weighted"]
    Prediction["Class Prediction"]
    
    TimeSeries --> Dist
    Dist --> KNN
    KNN --> Vote
    Vote --> Prediction
```

Key classifiers:
- **KNeighborsTimeSeriesClassifier** [sktime/classification/distance_based/_time_series_neighbors.py:28-140](): Adapted version of scikit-learn's KNN supporting distances like DTW, MSM, and LCSS.
- **ElasticEnsemble** [sktime/classification/distance_based/_elastic_ensemble.py:31-102](): An ensemble of elastic nearest neighbor classifiers using multiple distance measures.
- **ProximityForest** [sktime/classification/distance_based/_proximity_forest.py:658-721](): A forest of trees that uses distance measures to partition data at each node.
- **ShapeDTW** [sktime/classification/distance_based/_shape_dtw.py:20-100](): Uses Shape Dynamic Time Warping for classification.
- Adapters for `tslearn` and `pyts` distance-based classifiers are also available, such as `KNeighborsTimeSeriesClassifierPyts` [sktime/classification/distance_based/_time_series_neighbors_pyts.py:20-100]() and `KNeighborsTimeSeriesClassifierTslearn` [sktime/classification/distance_based/_time_series_neighbors_tslearn.py:20-100]().

For details, see [Distance-based Classifiers](#4.3).

Sources: [sktime/classification/distance_based/_elastic_ensemble.py:31-102](), [sktime/classification/distance_based/_proximity_forest.py:658-721](), [sktime/classification/distance_based/_shape_dtw.py:20-100](), [sktime/classification/distance_based/_time_series_neighbors.py:28-140](), [sktime/classification/distance_based/_time_series_neighbors_pyts.py:20-100](), [sktime/classification/distance_based/_time_series_neighbors_tslearn.py:20-100]()

### Interval, Shapelet and Hybrid Classifiers

These classifiers focus on local features, either by extracting summary statistics from random intervals or finding discriminative subsequences (shapelets).

- **TimeSeriesForestClassifier**: Extracts mean, std, and slope from random intervals to build an ensemble of trees.
- **RISE**: Random Interval Spectral Ensemble.
- **DrCIF**: Diverse Random CIF.
- **STSF**: Supervised Time Series Forest.
- **CIF**: Canonical Interval Forest.
- **ShapeletTransformClassifier (STC)** [sktime/classification/shapelet_based/_stc.py:20-144](): Transforms series into a vector of distances to "shapelets" (subsequences) and trains a standard classifier (Rotation Forest by default).
- **MrSQM** [sktime/classification/shapelet_based/_mrsqm.py:20-100](): Multi-Resolution Shapelet Quality Measure.
- **MrSEQL** [sktime/classification/shapelet_based/_mrseql.py:20-100](): Multi-Resolution Symbolic-representation-based time series Classifier.
- **HIVE-COTE**: A hybrid ensemble combining multiple types of classifiers for state-of-the-art performance.
- `RotationForest` and `CanonicalIntervalTree` from `sklearn` are also supported.

For details, see [Interval, Shapelet and Hybrid Classifiers](#4.4).

Sources: [sktime/classification/shapelet_based/_mrseql.py:20-100](), [sktime/classification/shapelet_based/_mrsqm.py:20-100](), [sktime/classification/shapelet_based/_stc.py:20-144]()

### Deep Learning and Feature-based Classifiers

This family includes neural network architectures and methods that transform time series into a high-dimensional feature space.

- **Deep Learning Classifiers**: sktime includes wrappers for various deep learning architectures such as FCN, ResNet, and InceptionTime. These often leverage `sktime/networks` for their backbones.
- **ROCKET/Arsenal** [sktime/classification/kernel_based/_arsenal.py:29-110](): An ensemble of ROCKET (Random Convolutional Kernel Transform) classifiers using Ridge regression.
- **Feature-based Classifiers**: These transform time series into a tabular feature representation using libraries like `TSFresh`, `Catch22`, or `FreshPRINCE`, and then apply standard tabular classifiers.

For details, see [Deep Learning and Feature-based Classifiers](#4.5).

Sources: [sktime/classification/kernel_based/_arsenal.py:29-110]()

### Classifier Composition and Ensembles

sktime supports various methods for combining classifiers and building complex classification workflows. This includes:
- **Classification Pipelines**: Combining transformers with classifiers.
- **Column Ensembles**: Applying different classifiers to different columns (features) of multivariate time series.
- **Weighted/Bagging Ensembles**: Combining predictions from multiple classifiers.
- **Classifier Tuning**: Optimizing hyperparameters of classifiers using search strategies.

For details, see [Classifier Composition and Ensembles](#4.6).

## Choosing a Classifier

| Requirement | Recommended Family | Example |
|-------------|--------------------|---------|
| **High Accuracy (SOTA)** | Kernel-based / Ensemble | `Arsenal`, `HIVE-COTE V2` |
| **Speed / Large Data** | Interval-based | `TimeSeriesForestClassifier` |
| **Interpretability** | Shapelet-based | `ShapeletTransformClassifier` |
| **Robustness to Noise** | Dictionary-based | `BOSSEnsemble` |
| **Custom Distances** | Distance-based | `KNeighborsTimeSeriesClassifier` |

### Example: Basic Usage

```python
from sktime.classification.distance_based import KNeighborsTimeSeriesClassifier
from sktime.datasets import load_unit_test

X_train, y_train = load_unit_test(split="train", return_X_y=True)
X_test, y_test = load_unit_test(split="test", return_X_y=True)

# Using DTW distance
clf = KNeighborsTimeSeriesClassifier(distance="dtw")
clf.fit(X_train, y_train)
y_pred = clf.predict(X_test)
```

Sources: [sktime/classification/distance_based/_time_series_neighbors.py:28-140]()

---

# Page: BaseClassifier

# BaseClassifier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/base/_base_panel.py](sktime/base/_base_panel.py)
- [sktime/benchmarking/regression.py](sktime/benchmarking/regression.py)
- [sktime/benchmarking/tests/test_regression.py](sktime/benchmarking/tests/test_regression.py)
- [sktime/classification/base.py](sktime/classification/base.py)
- [sktime/classification/early_classification/base.py](sktime/classification/early_classification/base.py)
- [sktime/classification/model_evaluation/__init__.py](sktime/classification/model_evaluation/__init__.py)
- [sktime/classification/model_evaluation/_functions.py](sktime/classification/model_evaluation/_functions.py)
- [sktime/classification/model_evaluation/tests/__init__.py](sktime/classification/model_evaluation/tests/__init__.py)
- [sktime/classification/model_evaluation/tests/test_evaluate.py](sktime/classification/model_evaluation/tests/test_evaluate.py)
- [sktime/classification/tests/test_all_classifiers.py](sktime/classification/tests/test_all_classifiers.py)
- [sktime/classification/tests/test_base.py](sktime/classification/tests/test_base.py)
- [sktime/forecasting/tests/test_categorical.py](sktime/forecasting/tests/test_categorical.py)
- [sktime/param_est/base.py](sktime/param_est/base.py)
- [sktime/regression/base.py](sktime/regression/base.py)
- [sktime/regression/model_evaluation/__init__.py](sktime/regression/model_evaluation/__init__.py)
- [sktime/regression/model_evaluation/_functions.py](sktime/regression/model_evaluation/_functions.py)
- [sktime/regression/model_evaluation/tests/__init__.py](sktime/regression/model_evaluation/tests/__init__.py)
- [sktime/regression/model_evaluation/tests/test_evaluate.py](sktime/regression/model_evaluation/tests/test_evaluate.py)
- [sktime/regression/tests/test_all_regressors.py](sktime/regression/tests/test_all_regressors.py)
- [sktime/transformations/tests/test_categorical_in_composite.py](sktime/transformations/tests/test_categorical_in_composite.py)
- [sktime/utils/_testing/scenarios_param_est.py](sktime/utils/_testing/scenarios_param_est.py)
- [sktime/utils/multiindex.py](sktime/utils/multiindex.py)
- [sktime/utils/sklearn/_metrics.py](sktime/utils/sklearn/_metrics.py)
- [sktime/utils/tests/test_multiindex.py](sktime/utils/tests/test_multiindex.py)

</details>



BaseClassifier serves as the foundation class for all time series classification algorithms in sktime. It defines the core interface, data handling mechanisms, and capability system that enables consistent behavior across different classification approaches. This includes standard classifiers, deep learning models, and composite estimators.

For time series forecasting, see [BaseForecaster](#3.1). For regression tasks, see [Time Series Regression](#8.1).

## Architecture Overview

BaseClassifier sits at the center of sktime's classification module, providing a unified interface for diverse classification algorithms while handling the complexities of time series data formats and capabilities. It inherits from `BasePanelMixin` to share common panel data logic with regressors.

```mermaid
graph TB
    BaseEstimator["BaseEstimator<br/>(sktime.base)"]
    BasePanelMixin["BasePanelMixin<br/>(sktime.base._base_panel)"]
    BaseClassifier["BaseClassifier<br/>(sktime.classification.base)"]
    BaseDeepClassifier["BaseDeepClassifier<br/>(sktime.classification.deep_learning.base)"]
    BaseEarlyClassifier["BaseEarlyClassifier<br/>(sktime.classification.early_classification.base)"]
    ConcreteClassifiers["Concrete Classifiers<br/>(BOSS, TDE, KNN, etc.)"]
    
    BaseEstimator --> BasePanelMixin
    BasePanelMixin --> BaseClassifier
    BaseClassifier --> BaseDeepClassifier
    BaseClassifier --> BaseEarlyClassifier
    BaseClassifier --> ConcreteClassifiers
    
    subgraph "Core Methods"
        fit["fit(X, y)"]
        predict["predict(X)"]
        predict_proba["predict_proba(X)"]
        score["score(X, y)"]
    end
    
    subgraph "Composition"
        rmul["__rmul__<br/>(Pipeline)"]
        or["__or__<br/>(Multiplex)"]
    end
    
    BaseClassifier --> fit
    BaseClassifier --> predict
    BaseClassifier --> predict_proba
    BaseClassifier --> score
    BaseClassifier --> rmul
    BaseClassifier --> or
```

Sources: [sktime/classification/base.py:35-105](), [sktime/base/_base_panel.py:21-27](), [sktime/classification/early_classification/base.py:38-106]()

## Core Interface and Methods

BaseClassifier defines the essential methods that all time series classifiers must implement or inherit. The interface follows sklearn conventions while handling time series-specific requirements.

### Abstract Methods and Data Flow

The public interface methods (e.g., `fit`, `predict`) wrap private abstract methods (e.g., `_fit`, `_predict`) which concrete subclasses must implement.

```mermaid
graph LR
    subgraph "Abstract Interface"
        _fit["_fit(X, y)<br/>Abstract"]
        _predict["_predict(X)<br/>Abstract"]
        _predict_proba["_predict_proba(X)<br/>Default Implementation"]
    end
    
    subgraph "Public Interface"
        fit["fit(X, y)"]
        predict["predict(X)"]
        predict_proba["predict_proba(X)"]
    end
    
    fit --> _fit
    predict --> _predict
    predict_proba --> _predict_proba
    
    subgraph "Data Flow"
        input_validation["Input Validation<br/>_check_input()"]
        capability_check["Capability Check<br/>_check_capabilities()"]
        data_conversion["Data Conversion<br/>_convert_X()"]
    end
    
    fit --> input_validation
    input_validation --> capability_check
    capability_check --> data_conversion
    data_conversion --> _fit
```

The core methods include:

- **`fit(X, y)`**: Trains the classifier. It records `fit_time_`, sets `classes_`, and updates the internal state to fitted. [sktime/classification/base.py:168-269]()
- **`predict(X)`**: Returns class predictions as a 1D numpy array. It triggers input conversion to the format specified by the `X_inner_mtype` tag. [sktime/classification/base.py:608-664]()
- **`predict_proba(X)`**: Returns a 2D numpy array of class probability estimates. [sktime/classification/base.py:666-707]()
- **`score(X, y)`**: Evaluates accuracy by comparing `predict(X)` results with ground truth labels `y`. [sktime/classification/base.py:541-581]()

Sources: [sktime/classification/base.py:168-707]()

### Fitted State Management

Attributes with a trailing underscore are set during the `fit` call.

| Attribute | Role |
|-----------|------|
| `classes_` | Unique class labels seen during training. [sktime/classification/base.py:93]() |
| `n_classes_` | Count of unique classes. [sktime/classification/base.py:94]() |
| `fit_time_` | Wall clock time (in milliseconds) for the fit execution. [sktime/classification/base.py:95]() |
| `_class_dictionary` | Mapping of class labels to integer indices. [sktime/classification/base.py:96]() |
| `_estimator_type` | String identifier for the estimator type, set to "classifier". [sktime/classification/base.py:101]() |
| `_is_vectorized` | Boolean flag indicating if the estimator is vectorized. [sktime/classification/base.py:102]() |
| `_converter_store_y` | Internal storage for y data converters. [sktime/classification/base.py:103]() |

Sources: [sktime/classification/base.py:91-105]()

## Capability System

BaseClassifier uses a tag-based capability system to declare what types of data and operations each classifier supports. This enables automatic validation and appropriate error handling via `_check_capabilities`.

### Core Capabilities

| Capability | Tag | Description |
|------------|-----|-------------|
| Multivariate | `capability:multivariate` | Can handle multiple time series dimensions. |
| Unequal Length | `capability:unequal_length` | Can handle variable-length time series. |
| Missing Values | `capability:missing_values` | Can handle NaN values in data. |
| Multioutput | `capability:multioutput` | Whether the classifier supports multioutput. [sktime/classification/base.py:54]() |
| Class Weights | `capability:class_weight` | Can the classifier use class weights? [sktime/classification/base.py:66]() |
| Probability Estimates | `capability:predict_proba` | Provides probability predictions. [sktime/classification/base.py:65]() |
| Train Estimate | `capability:train_estimate` | Whether the classifier can produce estimates on training data. [sktime/classification/base.py:60]() |
| Feature Importance | `capability:feature_importance` | Whether the classifier can provide feature importance. [sktime/classification/base.py:61]() |
| Contractable | `capability:contractable` | Whether the classifier supports contractable training. [sktime/classification/base.py:62]() |
| Multithreading | `capability:multithreading` | Whether the classifier supports multithreading. [sktime/classification/base.py:63]() |
| Categorical in X | `capability:categorical_in_X` | Whether the classifier can handle categorical features in X. [sktime/classification/base.py:64]() |
| Python Version | `python_version` | PEP 440 python version specifier to limit versions. [sktime/classification/base.py:67]() |
| Requires Cython | `requires_cython` | Whether a C compiler is required in the environment. [sktime/classification/base.py:68]() |

```mermaid
graph TB
    subgraph "Data Characteristics"
        missing["has_nans"]
        multivariate["is_multivariate"]
        unequal["is_unequal_length"]
    end
    
    subgraph "Capability Tags"
        cap_missing["capability:missing_values"]
        cap_multivariate["capability:multivariate"]
        cap_unequal["capability:unequal_length"]
    end
    
    subgraph "Validation Logic"
        check_capabilities["_check_capabilities()"]
        error_or_warn["Error/Warning"]
    end
    
    missing --> check_capabilities
    multivariate --> check_capabilities
    unequal --> check_capabilities
    
    cap_missing --> check_capabilities
    cap_multivariate --> check_capabilities
    cap_unequal --> check_capabilities
    
    check_capabilities --> error_or_warn
```

Sources: [sktime/classification/base.py:51-71](), [sktime/base/_base_panel.py:261-309]()

## Data Handling and Conversion

BaseClassifier handles multiple time series data formats (scitype `Panel`) through sktime's datatype system, automatically converting between formats as needed for the specific implementation.

### Internal Conversion Flow

Classifiers define their preferred input format via the `X_inner_mtype` tag (defaulting to `numpy3D`).

```mermaid
graph LR
    subgraph "Input Formats"
        numpy3D["numpy3D<br/>3D np.ndarray"]
        pd_multiindex["pd-multiindex<br/>MultiIndex DataFrame"]
        nested_univ["nested_univ<br/>Nested DataFrame"]
        df_list["df-list<br/>List of DataFrames"]
    end
    
    subgraph "Internal Format"
        X_inner_mtype["X_inner_mtype<br/>(Tag-specified)"]
    end
    
    subgraph "Conversion Pipeline"
        _internal_convert["_internal_convert()"]
        _check_input["_check_input()"]
        _convert_X["_convert_X()"]
    end
    
    numpy3D --> _internal_convert
    pd_multiindex --> _internal_convert
    nested_univ --> _internal_convert
    df_list --> _internal_convert
    
    _internal_convert --> _check_input
    _check_input --> _convert_X
    _convert_X --> X_inner_mtype
```

Sources: [sktime/classification/base.py:234-244](), [sktime/base/_base_panel.py:311-335](), [sktime/base/_base_panel.py:585-609]()

### Vectorization for Multioutput

If `y` contains multiple columns and `capability:multioutput` is `False`, `BasePanelMixin` handles vectorization by iterating over target columns and fitting one estimator per column. These are stored in the attribute defined by `VECTORIZATION_ATTR` (defaulting to `classifiers_`).

```mermaid
graph TB
    subgraph "Input"
        y_multioutput["y (multioutput)<br/>DataFrame with multiple columns"]
    end
    
    subgraph "Vectorization Check"
        capability_multioutput["capability:multioutput"]
        vectorization_required["Vectorization Required?"]
    end
    
    subgraph "Vectorized Execution"
        VectorizedDF["VectorizedDF"]
        multiple_classifiers["classifiers_<br/>One per output column"]
        _vectorize["_vectorize()"]
    end
    
    y_multioutput --> capability_multioutput
    capability_multioutput --> vectorization_required
    vectorization_required --> VectorizedDF
    VectorizedDF --> _vectorize
    _vectorize --> multiple_classifiers
```

Sources: [sktime/classification/base.py:84](), [sktime/base/_base_panel.py:46-95]()

## Composition Patterns

`BaseClassifier` implements magic methods to allow intuitive estimator composition.

### Pipeline Composition (`__rmul__`)
Using the `*` operator (e.g., `transformer * classifier`) returns a `ClassifierPipeline`. It supports both sktime transformers and sklearn transformers (via `TabularToSeriesAdaptor`). [sktime/classification/base.py:124-161]()

### Multiplexing (`__or__`)
Using the `|` operator (e.g., `clf1 | clf2`) returns a `MultiplexClassifier`, allowing for model selection or ensembling strategies. [sktime/classification/base.py:163-169]()

Sources: [sktime/classification/base.py:124-182]()

## Testing Framework

`BaseClassifier` functionality is validated through both generic estimator checks and classification-specific unit tests.

- **`test_base_classifier_fit`**: Verifies that `fit` correctly handles various input formats, calculates classes, and sets `is_fitted`. [sktime/classification/tests/test_base.py:130-163]()
- **`test_check_capabilities`**: Validates that the capability tag system correctly identifies data compatibility (multivariate, missing values, unequal length). [sktime/classification/tests/test_base.py:175-218]()
- **`TestAllClassifiers`**: A comprehensive suite that iterates over all registered classifiers, checking output shapes, probability sum constraints, and multioutput behavior. [sktime/classification/tests/test_all_classifiers.py:47-123]()

Sources: [sktime/classification/tests/test_base.py:1-218](), [sktime/classification/tests/test_all_classifiers.py:47-123]()

## Key Implementation Details

### Single Class Handling
If the training data contains only one unique class label, the classifier handles this by setting a constant prediction in `_single_class_y_pred`, returning that class for all instances in `predict` and `[1.0]` in `predict_proba`. [sktime/base/_base_panel.py:241-259]()

### Performance Monitoring
The `fit_time_` attribute is populated by measuring the time delta around the `_fit` call in milliseconds. [sktime/classification/base.py:253-258]()

### Early Classification Base
The `BaseEarlyClassifier` [sktime/classification/early_classification/base.py:38-106]() extends `BaseClassifier` for early classification tasks. It introduces additional methods like `update_predict` and `update_predict_proba` for streaming predictions and includes a `state_info` attribute to store decision-making information.

Sources: [sktime/classification/base.py:253-258](), [sktime/base/_base_panel.py:241-259](), [sktime/classification/early_classification/base.py:38-106]()

---

# Page: Dictionary-based Classifiers

# Dictionary-based Classifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ESTIMATOR_OVERVIEW.md](ESTIMATOR_OVERVIEW.md)
- [sktime/classification/dictionary_based/__init__.py](sktime/classification/dictionary_based/__init__.py)
- [sktime/classification/dictionary_based/_boss.py](sktime/classification/dictionary_based/_boss.py)
- [sktime/classification/dictionary_based/_cboss.py](sktime/classification/dictionary_based/_cboss.py)
- [sktime/classification/dictionary_based/_muse.py](sktime/classification/dictionary_based/_muse.py)
- [sktime/classification/dictionary_based/_tde.py](sktime/classification/dictionary_based/_tde.py)
- [sktime/classification/dictionary_based/_weasel.py](sktime/classification/dictionary_based/_weasel.py)
- [sktime/classification/dictionary_based/tests/test_boss.py](sktime/classification/dictionary_based/tests/test_boss.py)
- [sktime/classification/dictionary_based/tests/test_tde.py](sktime/classification/dictionary_based/tests/test_tde.py)
- [sktime/classification/distance_based/_elastic_ensemble.py](sktime/classification/distance_based/_elastic_ensemble.py)
- [sktime/classification/distance_based/_proximity_forest.py](sktime/classification/distance_based/_proximity_forest.py)
- [sktime/classification/distance_based/_shape_dtw.py](sktime/classification/distance_based/_shape_dtw.py)
- [sktime/classification/distance_based/_time_series_neighbors.py](sktime/classification/distance_based/_time_series_neighbors.py)
- [sktime/classification/hybrid/tests/test_hivecote_v2.py](sktime/classification/hybrid/tests/test_hivecote_v2.py)
- [sktime/classification/interval_based/_tsf.py](sktime/classification/interval_based/_tsf.py)
- [sktime/classification/interval_based/tests/test_drcif.py](sktime/classification/interval_based/tests/test_drcif.py)
- [sktime/classification/kernel_based/tests/test_arsenal.py](sktime/classification/kernel_based/tests/test_arsenal.py)
- [sktime/classification/shapelet_based/_stc.py](sktime/classification/shapelet_based/_stc.py)
- [sktime/classification/shapelet_based/tests/test_stc.py](sktime/classification/shapelet_based/tests/test_stc.py)

</details>



Dictionary-based classifiers represent a family of time series classification algorithms in `sktime` that transform time series into symbolic representations and build dictionaries or "bags of words" from these symbols for classification. These algorithms excel at capturing local patterns and recurring shapes in time series data.

## Overview of Dictionary-based Classifiers

Dictionary-based classifiers in `sktime` operate by transforming time series into symbolic representations, creating word histograms, and using these histograms for classification. The core concept shared by these classifiers is **Symbolic Fourier Approximation (SFA)**, which transforms time series segments into discrete words by applying a Fourier transform, selecting coefficients, and discretizing them into symbols.

### Dictionary Classifier Hierarchy

```mermaid
classDiagram
    BaseClassifier <|-- BOSSEnsemble
    BaseClassifier <|-- IndividualBOSS
    BaseClassifier <|-- TemporalDictionaryEnsemble
    BaseClassifier <|-- IndividualTDE
    BaseClassifier <|-- WEASEL
    BaseClassifier <|-- MUSE
    BaseClassifier <|-- ContractableBOSS
    
    BOSSEnsemble "1" *-- "many" IndividualBOSS : manages
    TemporalDictionaryEnsemble "1" *-- "many" IndividualTDE : manages
    ContractableBOSS "1" *-- "many" IndividualBOSS : manages
    
    class BaseClassifier {
        +fit(X, y)
        +predict(X)
        +predict_proba(X)
    }
    
    class BOSSEnsemble {
        +threshold: float
        +max_ensemble_size: int
        +estimators_: list
        #_fit(X, y)
    }
    
    class IndividualBOSS {
        +window_size: int
        +word_length: int
        +alphabet_size: int
        +norm: bool
        #_fit(X, y)
    }
    
    class TemporalDictionaryEnsemble {
        +n_parameter_samples: int
        +max_ensemble_size: int
        +estimators_: list
        #_fit(X, y)
    }
    
    class WEASEL {
        +anova: bool
        +bigrams: bool
        +window_inc: int
        +SFA_transformers: list
        +clf: RidgeClassifierCV
    }
    
    class MUSE {
        +use_first_order_differences: bool
        +support_probabilities: bool
        +SFA_transformers: list
    }
```
Sources: [sktime/classification/dictionary_based/_boss.py:32-130](), [sktime/classification/dictionary_based/_tde.py:26-148](), [sktime/classification/dictionary_based/_weasel.py:21-121](), [sktime/classification/dictionary_based/_muse.py:23-118](), [sktime/classification/dictionary_based/_cboss.py:23-130]()

### General Workflow of Dictionary-based Classification

The data flow typically involves sliding a window across the series, applying SFA to each window to generate "words", and aggregating these into a histogram (Bag-of-Patterns).

```mermaid
flowchart TD
    subgraph "Data Preparation"
        X["Time Series Data (X)"] --> SW["Sliding Window (w)"]
    end

    subgraph "SFA Transformation (SFAFast/SFA)"
        SW --> FFT["Fourier Transform"]
        FFT --> CS["Coefficient Selection (l)"]
        CS --> DISC["Discretization (alpha)"]
        DISC --> WORD["Symbolic Word"]
    end
    
    subgraph "Histogram Construction"
        WORD --> BOP["Bag of Patterns (Histogram)"]
    end
    
    subgraph "Classification Strategy"
        BOP --> BOSS_DIST["1-NN with BOSS Distance"]
        BOP --> LOG_REG["Linear Classifier (Ridge/Logistic)"]
        
        BOSS_DIST --- BOSS_CLF["BOSS / cBOSS"]
        LOG_REG --- WEASEL_CLF["WEASEL / MUSE"]
    end
```
Sources: [sktime/classification/dictionary_based/_boss.py:37-55](), [sktime/classification/dictionary_based/_tde.py:32-57](), [sktime/classification/dictionary_based/_weasel.py:24-50]()

## Key Dictionary-based Classifiers

### BOSS (Bag of SFA Symbols)

BOSS transforms time series into histograms of SFA words and classifies using a 1-nearest neighbor classifier with a bespoke asymmetric distance measure.

*   **`IndividualBOSS`**: A single classifier with fixed parameters (`window_size`, `word_length`, `alphabet_size`, `norm`) [sktime/classification/dictionary_based/_boss.py:471-471]().
*   **`BOSSEnsemble`**: Performs a grid search over parameters using Leave-One-Out Cross-Validation (LOOCV) and retains members within 92% of the best performer [sktime/classification/dictionary_based/_boss.py:32-39]().

### ContractableBOSS (cBOSS)

`ContractableBOSS` is an efficient ensemble that improves on BOSS by randomly sampling parameter combinations rather than performing a full grid search. It supports a `time_limit_in_minutes` contract [sktime/classification/dictionary_based/_cboss.py:23-60]().

### Temporal Dictionary Ensemble (TDE)

TDE is the most advanced dictionary ensemble in `sktime`. It incorporates:
*   **Spatial Pyramids**: Captures temporal information by creating histograms at multiple levels [sktime/classification/dictionary_based/_tde.py:42-43]().
*   **Gaussian Process Search**: Uses a GP regressor to select the next best parameter samples instead of random or grid search [sktime/classification/dictionary_based/_tde.py:33-34]().
*   **Bigrams**: Optionally uses pairs of words to capture local transitions [sktime/classification/dictionary_based/_tde.py:71-73]().

### WEASEL and MUSE

Unlike the BOSS family which uses 1-NN, these use linear models on the extracted histograms.
*   **`WEASEL`**: Extracts words from multiple window lengths and uses Chi-squared feature selection to keep the most discriminative words [sktime/classification/dictionary_based/_weasel.py:65-69]().
*   **`MUSE`**: The multivariate extension of WEASEL. it can incorporate first-order differences of dimensions to capture derivatives [sktime/classification/dictionary_based/_muse.py:29-32]().

## Comparison of Dictionary-based Classifiers

| Classifier | Algorithm Family | Base Classifier | Multivariate | Key Parameters |
| :--- | :--- | :--- | :--- | :--- |
| `BOSSEnsemble` | BOSS | 1-NN (BOSS Dist) | No | `threshold`, `max_ensemble_size` |
| `ContractableBOSS` | BOSS | 1-NN (BOSS Dist) | No | `n_parameter_samples`, `time_limit_in_minutes` |
| `TemporalDictionaryEnsemble` | TDE | 1-NN (Intersection) | Yes | `n_parameter_samples`, `max_dims` |
| `WEASEL` | WEASEL | Ridge/Logistic | No | `anova`, `p_threshold`, `window_inc` |
| `MUSE` | WEASEL | Ridge/Logistic | Yes | `use_first_order_differences`, `anova` |

Sources: [sktime/classification/dictionary_based/_boss.py:132-145](), [sktime/classification/dictionary_based/_tde.py:150-165](), [sktime/classification/dictionary_based/_weasel.py:123-136](), [sktime/classification/dictionary_based/_muse.py:120-135](), [sktime/classification/dictionary_based/_cboss.py:132-147]()

## Implementation Details

### The SFA Transformation

The symbolic transformation is primarily handled by `SFAFast` or `SFA` transformers. In `IndividualBOSS`, the `_fit` method initializes an `SFAFast` instance [sktime/classification/dictionary_based/_boss.py:560-569]().

```python
# SFA discretization in IndividualBOSS
self.transformer_ = SFAFast(
    word_length=self.word_length,
    alphabet_size=self.alphabet_size,
    window_size=self.window_size,
    norm=self.norm,
    feature_selection=self.feature_selection,
    random_state=self.random_state,
)
```
Sources: [sktime/classification/dictionary_based/_boss.py:560-569]()

### Feature Selection

Feature selection is critical to keep the "bag of words" manageable.
*   **Chi2**: Used in `WEASEL` and `MUSE` to filter words based on their relationship to class labels [sktime/classification/dictionary_based/_weasel.py:65-69]().
*   **ANOVA**: Used during the SFA process to select the best Fourier coefficients [sktime/classification/dictionary_based/_weasel.py:53-56]().

### Distance Measures

BOSS-based classifiers use a custom asymmetric distance. If a word exists in the test histogram but not the train histogram, it is ignored [sktime/classification/dictionary_based/_boss.py:76-78](). TDE uses `histogram_intersection` [sktime/classification/dictionary_based/_tde.py:55-56]().

## Performance and Scalability

1.  **Contracting**: `ContractableBOSS` and `TemporalDictionaryEnsemble` implement the `capability:contractable` tag, allowing them to stop searching for new parameter combinations once a `time_limit_in_minutes` is reached [sktime/classification/dictionary_based/_cboss.py:141-141](), [sktime/classification/dictionary_based/_tde.py:159-159]().
2.  **Parallelization**: All major dictionary classifiers support `n_jobs` for parallel parameter evaluation or ensemble member fitting [sktime/classification/dictionary_based/_boss.py:157-157](), [sktime/classification/dictionary_based/_weasel.py:160-160]().
3.  **Memory**: Large alphabet sizes or many window lengths in WEASEL can lead to very sparse, high-dimensional feature matrices. `WEASEL` uses `scipy.sparse.hstack` to manage these efficiently [sktime/classification/dictionary_based/_weasel.py:13-13]().

Sources: [sktime/classification/dictionary_based/_boss.py:132-145](), [sktime/classification/dictionary_based/_tde.py:150-165](), [sktime/classification/dictionary_based/_weasel.py:123-136](), [sktime/classification/dictionary_based/_cboss.py:132-147]()

---

# Page: Distance-based Classifiers

# Distance-based Classifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_contrib/_plot_path.py](_contrib/_plot_path.py)
- [_contrib/distance_refactor.py](_contrib/distance_refactor.py)
- [examples/other/distances.ipynb](examples/other/distances.ipynb)
- [sktime/base/_panel/knn.py](sktime/base/_panel/knn.py)
- [sktime/classification/deep_learning/lstmfcn/_lstmfcn_tf.py](sktime/classification/deep_learning/lstmfcn/_lstmfcn_tf.py)
- [sktime/classification/deep_learning/macnn/_macnn_tf.py](sktime/classification/deep_learning/macnn/_macnn_tf.py)
- [sktime/classification/deep_learning/mlp/_mlp_tf.py](sktime/classification/deep_learning/mlp/_mlp_tf.py)
- [sktime/classification/deep_learning/tapnet/_tapnet_tf.py](sktime/classification/deep_learning/tapnet/_tapnet_tf.py)
- [sktime/classification/distance_based/_time_series_neighbors_tslearn.py](sktime/classification/distance_based/_time_series_neighbors_tslearn.py)
- [sktime/classification/distance_based/tests/test_time_series_neighbors.py](sktime/classification/distance_based/tests/test_time_series_neighbors.py)
- [sktime/dists_kernels/_numba_distances/__init__.py](sktime/dists_kernels/_numba_distances/__init__.py)
- [sktime/dists_kernels/_numba_distances/_distance.py](sktime/dists_kernels/_numba_distances/_distance.py)
- [sktime/dists_kernels/base/adapters/__init__.py](sktime/dists_kernels/base/adapters/__init__.py)
- [sktime/dists_kernels/base/adapters/_sklearn.py](sktime/dists_kernels/base/adapters/_sklearn.py)
- [sktime/networks/tapnet/_tapnet_tf.py](sktime/networks/tapnet/_tapnet_tf.py)
- [sktime/regression/deep_learning/lstmfcn/_lstmfcn_tf.py](sktime/regression/deep_learning/lstmfcn/_lstmfcn_tf.py)
- [sktime/regression/deep_learning/tapnet/_tapnet_tf.py](sktime/regression/deep_learning/tapnet/_tapnet_tf.py)
- [sktime/regression/distance_based/_time_series_neighbors.py](sktime/regression/distance_based/_time_series_neighbors.py)

</details>





This page documents the distance-based classifiers in sktime, which are time series classifiers that use various distance/similarity measures to compare time series for classification. Unlike traditional classifiers that work with fixed-dimensional feature vectors, distance-based classifiers can directly work with time series data, effectively capturing the temporal dynamics of the data. For information about dictionary-based classifiers, see [Dictionary-based Classifiers](#4.2).

## Overview

Distance-based classifiers in sktime use time series distance measures to assess similarity between time series sequences. These classifiers are particularly useful for time series classification tasks where the temporal patterns and shapes of the sequences are important.

The distance-based classifiers in sktime include:

1.  **KNeighborsTimeSeriesClassifier**: A k-nearest neighbors classifier adapted for time series data.
2.  **ElasticEnsemble**: An ensemble of 1-NN classifiers using different elastic distance measures.
3.  **ProximityForest**: A decision tree forest that uses distance measures to partition the data.
4.  **ShapeDTW**: A classifier that extracts shape features and uses DTW distance for classification.
5.  **KNeighborsTimeSeriesClassifierTslearn**: An adapter for `tslearn`'s K-nearest neighbors time series classifier.

### Class Hierarchy

The following diagram illustrates the inheritance structure of the primary distance-based classifiers within the `sktime` classification framework.

```mermaid
classDiagram
    class BaseClassifier {
        <<interface>>
        +fit(X, y)
        +predict(X)
        +predict_proba(X)
    }
    
    class _BaseKnnTimeSeriesEstimator {
        <<abstract>>
        +_knn_cls
        +_dist_adapt
        +knn_estimator_
    }
    
    class KNeighborsTimeSeriesClassifier {
        +n_neighbors: int
        +distance: str|callable
        +distance_params: dict
        +algorithm: str
    }
    
    class ElasticEnsemble {
        +distance_measures: list
        +estimators_: list
        +train_accs_by_classifier: ndarray
    }
    
    class ProximityForest {
        +n_estimators: int
        +max_depth: int
        +distance_measures: list
    }
    
    class ShapeDTW {
        +n_neighbors: int
        +subsequence_length: int
        +shape_descriptor_function: str
    }

    class _TslearnAdapter {
        <<abstract>>
        +_estimator_attr
        +_get_tslearn_class()
    }

    class KNeighborsTimeSeriesClassifierTslearn {
        +n_neighbors: int
        +metric: str
        +metric_params: dict
    }

    BaseClassifier <|-- KNeighborsTimeSeriesClassifier
    _BaseKnnTimeSeriesEstimator <|-- KNeighborsTimeSeriesClassifier
    BaseClassifier <|-- ElasticEnsemble
    BaseClassifier <|-- ProximityForest
    BaseClassifier <|-- ShapeDTW
    BaseClassifier <|-- KNeighborsTimeSeriesClassifierTslearn
    _TslearnAdapter <|-- KNeighborsTimeSeriesClassifierTslearn
```

Sources: 
- [sktime/classification/distance_based/_time_series_neighbors.py:9-10]()
- [sktime/classification/distance_based/_elastic_ensemble.py:31-31]()
- [sktime/classification/distance_based/_proximity_forest.py:654-654]()
- [sktime/classification/distance_based/_shape_dtw.py:30-30]()
- [sktime/classification/distance_based/_time_series_neighbors_tslearn.py:7-7]()
- [sktime/base/adapters/_tslearn.py:3-3]()

## Core Architecture

Distance-based classifiers in sktime are built on the `BaseClassifier` interface and integrate with various distance measures. The core of these classifiers is the `KNeighborsTimeSeriesClassifier`, which adapts scikit-learn's KNN implementation to work with time series data and custom distance measures.

```mermaid
flowchart TD
    subgraph "Data Flow in KNeighborsTimeSeriesClassifier"
        InputX["Input X (Panel)"] --> DistCheck{"Distance Type?"}
        DistCheck -- "String (e.g., 'dtw')" --> NumbaDist["sktime.dists_kernels._numba_distances"]
        DistCheck -- "sktime Pairwise Transformer" --> PairwiseTrans["sktime.dists_kernels.BasePairwiseTransformerPanel"]
        DistCheck -- "Callable" --> UserFunc["User Defined Callable"]
        
        NumbaDist & PairwiseTrans & UserFunc --> DistAdapt["_SklearnDistanceAdapter"]
        DistAdapt --> SklearnKNN["sklearn.neighbors.KNeighborsClassifier"]
        SklearnKNN --> Output["Predictions / Proba"]
    end

    subgraph "ElasticEnsemble Logic"
        EE_Fit["_fit(X, y)"] --> Deriv["DerivativeSlopeTransformer"]
        Deriv --> MeasureLoop["Loop over distance_measures"]
        MeasureLoop --> CV["Cross-validation for params"]
        CV --> BestKNN["Optimized KNeighborsTimeSeriesClassifier"]
        BestKNN --> Weights["Calculate train_accs_by_classifier"]
    end
```

Sources:
- [sktime/base/_panel/knn.py:94-101]()
- [sktime/base/_panel/knn.py:107-116]()
- [sktime/dists_kernels/base/adapters/_sklearn.py:1-1]()
- [sktime/classification/distance_based/_elastic_ensemble.py:145-195]()

## Supported Distance Measures

sktime implements various time series distance measures that can be used with distance-based classifiers. These are often provided as string identifiers that map to Numba-optimized implementations or can be custom `sktime` pairwise transformers or callables.

| Distance Measure | Description | File Reference |
|:-----------------|:------------|:---------------|
| `euclidean` | Standard point-to-point distance | [sktime/dists_kernels/_numba_distances/_distance.py:10-10]() |
| `dtw` | Dynamic Time Warping | [sktime/dists_kernels/_numba_distances/_distance.py:10-10]() |
| `ddtw` | Derivative DTW | [sktime/dists_kernels/_numba_distances/_distance.py:10-10]() |
| `wdtw` | Weighted DTW | [sktime/dists_kernels/_numba_distances/_distance.py:10-10]() |
| `wddtw` | Weighted Derivative DTW | [sktime/dists_kernels/_numba_distances/_distance.py:10-10]() |
| `lcss` | Longest Common Subsequence | [sktime/dists_kernels/_numba_distances/_distance.py:10-10]() |
| `msm` | Move-Split-Merge | [sktime/dists_kernels/_numba_distances/_distance.py:10-10]() |
| `erp` | Edit distance with Real Penalty | [sktime/dists_kernels/_numba_distances/_distance.py:10-10]() |
| `twe` | Time Warp Edit distance | [sktime/dists_kernels/_numba_distances/_distance.py:10-10]()

Sources:
- [sktime/base/_panel/knn.py:39-44]()
- [sktime/dists_kernels/_numba_distances/__init__.py:1-1]()
- [sktime/dists_kernels/_numba_distances/_distance.py:10-10]()

## Main Implementations

### KNeighborsTimeSeriesClassifier

The `KNeighborsTimeSeriesClassifier` [sktime/classification/distance_based/_time_series_neighbors.py:9-10]() is a direct wrap of `sklearn.neighbors.KNeighborsClassifier` but handles time series specificities. It inherits from `_BaseKnnTimeSeriesEstimator` [sktime/base/_panel/knn.py:21-21]() which provides the core logic for handling time series distances.

*   **Algorithm Options**: The `algorithm` parameter [sktime/base/_panel/knn.py:28-28]() controls how neighbors are searched:
    *   `brute`: Precomputes the distance matrix. This is handled by `_fit_precomp` [sktime/base/_panel/knn.py:118-137]().
    *   `brute_incr`: Passes distance to sklearn incrementally for memory efficiency. This is handled by `_fit_dist` [sktime/base/_panel/knn.py:107-116]().
    *   `ball_tree`: Uses a ball tree for search. This is also handled by `_fit_dist` [sktime/base/_panel/knn.py:107-116]().
*   **Distance Specification**: The `distance` parameter [sktime/base/_panel/knn.py:29-29]() can be a string (referencing Numba-optimized distances), an `sktime` pairwise transformer (e.g., `DistFromAligner` [sktime/classification/distance_based/tests/test_time_series_neighbors.py:103-103]()), or a callable.
*   **`kneighbors` method**: This method [sktime/base/_panel/knn.py:139-178]() returns the distances and indices of the k-nearest neighbors, similar to scikit-learn's API.

Sources:
- [sktime/classification/distance_based/_time_series_neighbors.py:9-10]()
- [sktime/base/_panel/knn.py:21-21]()
- [sktime/base/_panel/knn.py:28-29]()
- [sktime/base/_panel/knn.py:107-116]()
- [sktime/base/_panel/knn.py:118-137]()
- [sktime/base/_panel/knn.py:139-178]()
- [sktime/classification/distance_based/tests/test_time_series_neighbors.py:103-103]()

### ElasticEnsemble

The `ElasticEnsemble` is an ensemble of 1-NN classifiers using different elastic distance measures.

*   **Fit Process**: It performs a grid search or randomized search over parameter values for each distance measure, evaluating them with LOOCV. [sktime/classification/distance_based/_elastic_ensemble.py:39-41]()
*   **Derivative Handling**: For `ddtw` and `wddtw`, it pre-transforms data using `DerivativeSlopeTransformer` to increase efficiency. [sktime/classification/distance_based/_elastic_ensemble.py:168-171]()
*   **Prediction**: Predictions are made by combining the results of constituent classifiers, often weighted by their training accuracy. [sktime/classification/distance_based/_elastic_ensemble.py:445-471]()

Sources:
- [sktime/classification/distance_based/_elastic_ensemble.py:31-135]()

### ProximityForest

`ProximityForest` is a distance-based forest ensemble where each node is a `ProximityStump`.

*   **ProximityStump**: Partitions data by picking random exemplar instances and a random distance measure. [sktime/classification/distance_based/_proximity_forest.py:3-6]()
*   **Splitting**: It uses Gini gain to evaluate splits based on distances to chosen exemplars. [sktime/classification/distance_based/_proximity_forest.py:208-224]()

Sources:
- [sktime/classification/distance_based/_proximity_forest.py:654-1430]()

### ShapeDTW

`ShapeDTW` works by extracting local subsequences and transforming them via shape descriptors before applying DTW.

*   **Shape Descriptors**: Supports `raw`, `paa`, `dwt`, `slope`, `derivative`, and `hog1d`. [sktime/classification/distance_based/_shape_dtw.py:50-81]()
*   **Compound Descriptors**: Can combine two descriptors with a weighting factor tuned via cross-validation. [sktime/classification/distance_based/_shape_dtw.py:83-94]()

Sources:
- [sktime/classification/distance_based/_shape_dtw.py:30-167]()

### KNeighborsTimeSeriesClassifierTslearn

The `KNeighborsTimeSeriesClassifierTslearn` [sktime/classification/distance_based/_time_series_neighbors_tslearn.py:7-7]() is an adapter for the `tslearn.neighbors.KNeighborsTimeSeriesClassifier`. It inherits from `_TslearnAdapter` [sktime/base/adapters/_tslearn.py:3-3]() to seamlessly integrate `tslearn`'s implementation into `sktime`.

*   **Metric Parameter**: It uses a `metric` parameter [sktime/classification/distance_based/_time_series_neighbors_tslearn.py:29-30]() to specify the distance measure, supporting `dtw`, `softdtw`, `ctw`, `euclidean`, `sqeuclidean`, `cityblock`, and `sax`.
*   **`_get_tslearn_class`**: This method [sktime/classification/distance_based/_time_series_neighbors_tslearn.py:102-109]() is responsible for importing and returning the `tslearn` class.

Sources:
- [sktime/classification/distance_based/_time_series_neighbors_tslearn.py:7-7]()
- [sktime/classification/distance_based/_time_series_neighbors_tslearn.py:29-30]()
- [sktime/classification/distance_based/_time_series_neighbors_tslearn.py:102-109]()
- [sktime/base/adapters/_tslearn.py:3-3]()

## Usage Patterns

### Basic Classification
```python
from sktime.classification.distance_based import KNeighborsTimeSeriesClassifier
from sktime.datasets import load_unit_test

X_train, y_train = load_unit_test(split="train", return_X_y=True)
clf = KNeighborsTimeSeriesClassifier(distance="dtw", distance_params={"window": 0.1})
clf.fit(X_train, y_train)
y_pred = clf.predict(X_test)
```

### Advanced Distance Specification
`KNeighborsTimeSeriesClassifier` allows passing `sktime` pairwise transformers as distances, enabling support for unequal length or multivariate series if the transformer supports it. For example, using `DistFromAligner` with `AlignerDTW` for unequal length data:
```python
from sktime.classification.distance_based import KNeighborsTimeSeriesClassifier
from sktime.alignment.dtw_python import AlignerDTW
from sktime.dists_kernels.compose_from_align import DistFromAligner
from sktime.utils._testing.hierarchical import _make_hierarchical
import numpy as np

X = _make_hierarchical((3,), min_timepoints=5, max_timepoints=10, random_state=0)
y = np.array([0, 1, 1])

dtw_dist = DistFromAligner(AlignerDTW())
clf = KNeighborsTimeSeriesClassifier(distance=dtw_dist)
clf.fit(X, y)
```

Sources:
- [sktime/classification/distance_based/_time_series_neighbors.py:132-140]()
- [sktime/classification/distance_based/tests/test_time_series_neighbors.py:53-67]()
- [sktime/classification/distance_based/tests/test_time_series_neighbors.py:95-105]()

---

# Page: Interval, Shapelet and Hybrid Classifiers

# Interval, Shapelet and Hybrid Classifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/classification/early_classification/_teaser.py](sktime/classification/early_classification/_teaser.py)
- [sktime/classification/hybrid/__init__.py](sktime/classification/hybrid/__init__.py)
- [sktime/classification/hybrid/_hivecote_v1.py](sktime/classification/hybrid/_hivecote_v1.py)
- [sktime/classification/hybrid/_hivecote_v2.py](sktime/classification/hybrid/_hivecote_v2.py)
- [sktime/classification/hybrid/tests/__init__.py](sktime/classification/hybrid/tests/__init__.py)
- [sktime/classification/interval_based/__init__.py](sktime/classification/interval_based/__init__.py)
- [sktime/classification/interval_based/_cif.py](sktime/classification/interval_based/_cif.py)
- [sktime/classification/interval_based/_drcif.py](sktime/classification/interval_based/_drcif.py)
- [sktime/classification/interval_based/_rise.py](sktime/classification/interval_based/_rise.py)
- [sktime/classification/interval_based/_stsf.py](sktime/classification/interval_based/_stsf.py)
- [sktime/classification/kernel_based/_arsenal.py](sktime/classification/kernel_based/_arsenal.py)
- [sktime/classification/kernel_based/_rocket_classifier.py](sktime/classification/kernel_based/_rocket_classifier.py)
- [sktime/classification/sklearn/_continuous_interval_tree.py](sktime/classification/sklearn/_continuous_interval_tree.py)
- [sktime/classification/sklearn/_rotation_forest.py](sktime/classification/sklearn/_rotation_forest.py)
- [sktime/classification/sklearn/tests/test_all_classifiers.py](sktime/classification/sklearn/tests/test_all_classifiers.py)
- [sktime/classification/sklearn/tests/test_continuous_interval_tree.py](sktime/classification/sklearn/tests/test_continuous_interval_tree.py)
- [sktime/classification/sklearn/tests/test_rotation_forest.py](sktime/classification/sklearn/tests/test_rotation_forest.py)
- [sktime/datasets/forecasting/m5_competition.py](sktime/datasets/forecasting/m5_competition.py)
- [sktime/forecasting/arps_dca.py](sktime/forecasting/arps_dca.py)
- [sktime/forecasting/tests/test_arps_dca.py](sktime/forecasting/tests/test_arps_dca.py)
- [sktime/forecasting/trend/_util.py](sktime/forecasting/trend/_util.py)
- [sktime/forecasting/trend/tests/test_trend.py](sktime/forecasting/trend/tests/test_trend.py)
- [sktime/transformations/bkfilter.py](sktime/transformations/bkfilter.py)
- [sktime/transformations/clear_sky.py](sktime/transformations/clear_sky.py)
- [sktime/transformations/dummies.py](sktime/transformations/dummies.py)
- [sktime/transformations/fourier.py](sktime/transformations/fourier.py)
- [sktime/transformations/summarize/_extract.py](sktime/transformations/summarize/_extract.py)
- [sktime/transformations/tests/test_dummies.py](sktime/transformations/tests/test_dummies.py)
- [sktime/transformations/tests/test_fourier.py](sktime/transformations/tests/test_fourier.py)

</details>



## Purpose and Scope

This page documents interval-based and shapelet-based classification approaches in `sktime`. These methods represent two distinct paradigms for time series classification:

- **Interval-based classifiers** extract features (e.g., mean, standard deviation, slope) from random intervals of the time series and use these features to build tree-based ensembles. Key implementations include `TimeSeriesForestClassifier`, `RandomIntervalSpectralEnsemble` (RISE), `DrCIF`, `SupervisedTimeSeriesForest` (STSF), and `CanonicalIntervalForest` (CIF).
- **Shapelet-based classifiers** identify discriminative subsequences (shapelets) and use distances to these shapelets as features for classification. The primary implementation is `ShapeletTransformClassifier`.
- **Hybrid classifiers** combine multiple classification approaches, such as `HIVECOTEV1`.

This page also covers `RotationForest` and `ContinuousIntervalTree` which are used as base estimators in some `sktime` classifiers.

For dictionary-based classifiers (BOSS, TDE, WEASEL), see section 4.2. For distance-based classifiers (KNN with elastic measures), see section 4.3.

---

## Classification Paradigm Overview

The following diagram illustrates how interval and shapelet-based methods differ in their approach to time series classification:

### Logic Flow: Interval vs Shapelet
```mermaid
graph TB
    subgraph "Input Data"
        TS["Time Series<br/>shape: [n_instances, n_dims, series_length]"]
    end
    
    subgraph "Interval-Based Approach"
        INT_SAMPLE["Sample Random Intervals<br/>sqrt(series_length) per tree"]
        INT_FEAT["Extract Features<br/>mean, std, slope per interval"]
        INT_TREE["Decision Tree Classifier<br/>sklearn DecisionTreeClassifier"]
        INT_ENS["Ensemble via Averaging<br/>Probability estimates"]
    end
    
    subgraph "Shapelet-Based Approach"
        SHAPE_SAMPLE["Sample Candidate Shapelets<br/>n_shapelet_samples candidates"]
        SHAPE_SELECT["Select Best Shapelets<br/>Information gain filtering"]
        SHAPE_TRANS["Transform to Distances<br/>Distance to each shapelet"]
        SHAPE_CLF["Train Classifier<br/>Default: RotationForest"]
    end
    
    TS --> INT_SAMPLE
    INT_SAMPLE --> INT_FEAT
    INT_FEAT --> INT_TREE
    INT_TREE --> INT_ENS
    
    TS --> SHAPE_SAMPLE
    SHAPE_SAMPLE --> SHAPE_SELECT
    SHAPE_SELECT --> SHAPE_TRANS
    SHAPE_TRANS --> SHAPE_CLF
```
**Sources:** [sktime/classification/interval_based/_tsf.py:22-38](), [sktime/classification/shapelet_based/_stc.py:21-27]()

| Characteristic | Interval-Based | Shapelet-Based |
|----------------|----------------|----------------|
| Feature Type | Statistical summaries of intervals | Distances to discriminative subsequences |
| Primary Method | `TimeSeriesForestClassifier` | `ShapeletTransformClassifier` |
| Base Learner | Decision trees | Configurable (default: `RotationForest`) |
| Ensemble Strategy | Forest of trees on random intervals | Single transform + classifier |
| Computational Cost | Low to moderate | Moderate to high (shapelet search) |
| Interpretability | Feature importance per time point | Discriminative subsequences identified |

---

## Interval-Based Classification

### TimeSeriesForestClassifier Architecture

The `TimeSeriesForestClassifier` builds an ensemble of decision trees where each tree is trained on features extracted from random intervals of the time series.

### Entity Map: TimeSeriesForest Components
```mermaid
graph TB
    subgraph "TimeSeriesForestClassifier [sktime/classification/interval_based/_tsf.py]"
        TSF["TimeSeriesForestClassifier"]
        
        subgraph "Base Classes"
            BTF["BaseTimeSeriesForest<br/>[sktime/base/_panel/forest/_tsf.py]"]
            FC["sklearn.ensemble.ForestClassifier"]
            BC["BaseClassifier<br/>[sktime/classification/base.py]"]
        end
        
        subgraph "Internal Logic"
            DT["_base_estimator:<br/>DecisionTreeClassifier"]
            TRANS["_transform()<br/>Extracts mean, std, slope"]
            FI["feature_importances_"]
        end
    end
    
    TSF -- inherits --> BTF
    TSF -- inherits --> FC
    TSF -- inherits --> BC
    BTF -- uses --> DT
    BTF -- calls --> TRANS
    TSF -- computes --> FI
```
**Sources:** [sktime/classification/interval_based/_tsf.py:19-21](), [sktime/classification/interval_based/_tsf.py:102-103](), [sktime/base/_panel/forest/_tsf.py:15-15]()

### Feature Extraction Process

For each decision tree in the ensemble, the following transformation is applied:

1. **Interval Sampling**: Sample `sqrt(series_length)` random intervals with length ≥ `min_interval` [sktime/classification/interval_based/_tsf.py:28-28]().
2. **Feature Computation**: For each interval, compute:
   - **mean**: Average value over the interval.
   - **std**: Standard deviation over the interval.
   - **slope**: Linear regression slope over the interval [sktime/classification/interval_based/_tsf.py:29-29]().
3. **Concatenation**: Create feature vector of length `3 × num_intervals`.
4. **Tree Training**: Train a `DecisionTreeClassifier` (defaulting to `entropy` criterion) on the feature vector [sktime/classification/interval_based/_tsf.py:103-103]().

The `feature_importances_` attribute provides temporal importance, showing how much each time point of the input dataset contributed to predictions across the three feature types [sktime/classification/interval_based/_tsf.py:74-77]().

### Other Interval Algorithms

- **RISE (Random Interval Spectral Ensemble)**: `RandomIntervalSpectralEnsemble` [sktime/classification/interval_based/_rise.py:127-127]() extracts spectral features (Power Spectrum, Autocorrelation) from intervals. It uses `n_estimators` decision trees, each trained on features derived from a randomly selected interval. The features are computed using `_transform` [sktime/classification/interval_based/_rise.py:18-37]() which calculates ACF and Power Spectrum.
- **DrCIF (Diverse Representation Canonical Interval Forest)**: `DrCIF` [sktime/classification/interval_based/_drcif.py:27-27]() is an extension of CIF that uses multiple representations (base series, periodogram, differences) and extracts Catch22 features from randomly selected intervals. It builds an ensemble of `n_estimators` trees, each using `n_intervals` intervals per representation and subsampling `att_subsample_size` Catch22 features [sktime/classification/interval_based/_drcif.py:47-54](). The base estimator can be a `DecisionTreeClassifier` or `ContinuousIntervalTree` [sktime/classification/interval_based/_drcif.py:62-71]().
- **STSF (Supervised Time Series Forest)**: `SupervisedTimeSeriesForest` [sktime/classification/interval_based/_stsf.py:23-23]() builds an ensemble of decision trees based on intervals selected through a supervised process. It extracts summary features (mean, median, std, slope, iqr, min, max) from intervals across three representations (base, periodogram, differences) [sktime/classification/interval_based/_stsf.py:30-34]().
- **CIF (Canonical Interval Forest)**: `CanonicalIntervalForest` [sktime/classification/interval_based/_cif.py:24-24]() is an interval-based forest that uses Catch22 features on randomly selected intervals. For each tree, it samples `n_intervals` of random position and length, subsamples `att_subsample_size` Catch22 features, and randomly selects a dimension for each interval [sktime/classification/interval_based/_cif.py:30-37](). It can use `DecisionTreeClassifier` or `ContinuousIntervalTree` as its base estimator [sktime/classification/interval_based/_cif.py:54-62]().

---

## Shapelet-Based Classification

### ShapeletTransformClassifier Architecture

The `ShapeletTransformClassifier` is a two-stage pipeline that first transforms time series into a shapelet distance representation, then applies a classifier.

### Entity Map: Shapelet Pipeline
```mermaid
graph TB
    subgraph "ShapeletTransformClassifier [sktime/classification/shapelet_based/_stc.py]"
        STC["ShapeletTransformClassifier"]
        
        subgraph "Stage 1: Transform"
            RST["RandomShapeletTransform<br/>[sktime/transformations/shapelet_transform.py]"]
            CAND["n_shapelet_samples"]
            FILTER["max_shapelets"]
        end
        
        subgraph "Stage 2: Classification"
            RF["RotationForest<br/>[sktime/classification/sklearn/_rotation_forest.py]"]
            EST["estimator (Configurable)"]
        end
    end
    
    STC -- uses --> RST
    RST -- samples --> CAND
    RST -- filters --> FILTER
    STC -- defaults to --> RF
    STC -- accepts --> EST
```
**Sources:** [sktime/classification/shapelet_based/_stc.py:20-27](), [sktime/classification/shapelet_based/_stc.py:146-159]()

### Shapelet Discovery and Selection

Shapelets are discriminative subsequences. The process involves:

1. **Candidate Generation**: Random sampling of subsequences from training data [sktime/classification/shapelet_based/_stc.py:24-25]().
2. **Quality Assessment**: Information gain is computed for each candidate to measure its ability to distinguish classes [sktime/classification/shapelet_based/_stc.py:35-36]().
3. **Selection**: The best `max_shapelets` are kept. If `None`, it defaults to `min(10 * n_instances_, 1000)` [sktime/classification/shapelet_based/_stc.py:37-40]().
4. **Transform**: For each series, the minimum distance to each selected shapelet is calculated, creating a new feature space [sktime/classification/shapelet_based/_stc.py:24-26]().

### Time Contracting

The classifier supports time contracts to limit training time. If `time_limit_in_minutes` is set, the time is allocated between the transform and the estimator [sktime/classification/shapelet_based/_stc.py:51-55]().

```python
# Time allocation logic for contracting
if self.time_limit_in_minutes > 0:
    third = self.time_limit_in_minutes / 3
    self._classifier_limit_in_minutes = third
    self._transform_limit_in_minutes = (third * 2) / 5 * 4
```
**Sources:** [sktime/classification/shapelet_based/_stc.py:211-219]()

### MrSQM (Multivariate Random Shapelet Quality Measure)

`MrSQMClassifier` is another shapelet-based classifier that extends the shapelet concept to multivariate time series. It uses a random shapelet transform and a `RotationForest` classifier.

---

## Hybrid Classifiers

### HIVE-COTE (Hierarchical Vote Collective of Transformation-based Ensembles)

`HIVECOTEV1` [sktime/classification/hybrid/_hivecote_v1.py:26-26]() is a hybrid ensemble classifier that combines multiple classification approaches from different feature representations. It uses a weighted probabilistic ensemble controller (CAWPE) to combine predictions from:
- `ShapeletTransformClassifier` (STC)
- `TimeSeriesForestClassifier` (TSF)
- `RandomIntervalSpectralEnsemble` (RISE)
- `ContractableBOSS` (cBOSS)

The weights for each component are determined during fitting. For STC, it uses out-of-bag error estimates for weights, which is faster than cross-validation [sktime/classification/hybrid/_hivecote_v1.py:31-35]().

### Entity Map: HIVECOTEV1 Components
```mermaid
graph TD
    subgraph "HIVECOTEV1 [sktime/classification/hybrid/_hivecote_v1.py]"
        HC1["HIVECOTEV1"]
        
        subgraph "Component Classifiers"
            STC["ShapeletTransformClassifier<br/>(shapelet-based)"]
            TSF["TimeSeriesForestClassifier<br/>(interval-based)"]
            RISE["RandomIntervalSpectralEnsemble<br/>(interval-based)"]
            CBOSS["ContractableBOSS<br/>(dictionary-based)"]
        end
        
        HC1 -- combines --> STC
        HC1 -- combines --> TSF
        HC1 -- combines --> RISE
        HC1 -- combines --> CBOSS
        
        HC1 -- uses --> CAWPE["Weighted Probabilistic Ensemble (CAWPE)"]
    end
```
**Sources:** [sktime/classification/hybrid/_hivecote_v1.py:26-26](), [sktime/classification/hybrid/_hivecote_v1.py:18-22]()

---

## sklearn-side Classifiers

### RotationForest

`RotationForest` [sktime/classification/sklearn/_rotation_forest.py:24-24]() is a vector classifier that builds an ensemble of decision trees. Each tree is trained on random portions of the data transformed using PCA [sktime/classification/sklearn/_rotation_forest.py:30-32](). It is often used as a base classifier for transformation-based approaches like `ShapeletTransformClassifier`.

- **`n_estimators`**: Number of trees in the forest [sktime/classification/sklearn/_rotation_forest.py:36-36]().
- **`min_group`, `max_group`**: Define the size of attribute subsample groups for PCA [sktime/classification/sklearn/_rotation_forest.py:39-41]().
- **`remove_proportion`**: Proportion of cases to be removed per group [sktime/classification/sklearn/_rotation_forest.py:42-42]().
- **`base_estimator`**: Defaults to `DecisionTreeClassifier(criterion="entropy")` [sktime/classification/sklearn/_rotation_forest.py:45-46]().

### ContinuousIntervalTree (CIT)

`ContinuousIntervalTree` [sktime/classification/sklearn/_continuous_interval_tree.py:22-22]() is a decision tree classifier for continuous attributes, originally used in the Time Series Forest (TSF) algorithm. It uses an information gain-based splitting criterion with a margin gain metric for tie-breaking [sktime/classification/sklearn/_continuous_interval_tree.py:31-33](). It is implemented as a base classifier for interval-based classifiers like `CanonicalIntervalForest` and `DrCIF` [sktime/classification/sklearn/_continuous_interval_tree.py:35-36]().

- **`max_depth`**: Maximum depth of the tree [sktime/classification/sklearn/_continuous_interval_tree.py:34-35]().
- **`thresholds`**: Number of thresholds to split continuous attributes on at tree nodes [sktime/classification/sklearn/_continuous_interval_tree.py:36-36]().

---

## Technical Comparison

### Common Tag Structure

Classifiers in these families define their behavior via the `_tags` dictionary, which affects how they interact with the `sktime` framework.

| Tag | `TimeSeriesForestClassifier` | `ShapeletTransformClassifier` | `DrCIF` | `HIVECOTEV1` |
|-----|---------------------------|----------------------------|---------|--------------|
| `capability:multivariate` | False | True | True | True |
| `capability:predict_proba` | True | True | True | True |
| `capability:contractable` | False | True | True | True |
| `capability:train_estimate` | False | True | True | True |
| `classifier_type` | "interval" | "shapelet" | "interval" | "hybrid" |

**Sources:** [sktime/classification/interval_based/_tsf.py:105-117](), [sktime/classification/shapelet_based/_stc.py:129-144](), [sktime/classification/interval_based/_drcif.py:142-157](), [sktime/classification/hybrid/_hivecote_v1.py:95-110]()

### Data Flow in `fit`

1. **Validation**: All classifiers call `check_X_y` (or `_validate_data_version_safe` for sklearn-side estimators) to ensure data compatibility [sktime/classification/interval_based/_tsf.py:139-147](), [sktime/classification/shapelet_based/_stc.py:190-205](), [sktime/classification/interval_based/_drcif.py:190-198](), [sktime/classification/sklearn/_rotation_forest.py:168-175](), [sktime/classification/sklearn/_continuous_interval_tree.py:133-135]().
2. **Transformation**:
   - `TSF` uses `BaseTimeSeriesForest._fit` to sample intervals and build trees [sktime/classification/interval_based/_tsf.py:157-158]().
   - `STC` fits a `RandomShapeletTransform` and then applies it to the training data [sktime/classification/shapelet_based/_stc.py:221-248]().
   - `DrCIF` and `CIF` generate intervals and extract Catch22 features within their `_fit` method, then train base estimators [sktime/classification/interval_based/_drcif.py:190-198](), [sktime/classification/interval_based/_cif.py:178-186]().
   - `STSF` performs class-balanced bagging and supervised interval/feature sampling within its `_fit` method [sktime/classification/interval_based/_stsf.py:160-176]().
   - `HIVECOTEV1` fits its constituent classifiers (`STC`, `TSF`, `RISE`, `cBOSS`) sequentially [sktime/classification/hybrid/_hivecote_v1.py:188-200]().
3. **Storage**: `STC`, `DrCIF`, and `RotationForest` can optionally save the transformed training data in `transformed_data_` for use in probability estimation if `save_transformed_data` is `True` [sktime/classification/shapelet_based/_stc.py:250-251](), [sktime/classification/interval_based/_drcif.py:108-110](), [sktime/classification/sklearn/_rotation_forest.py:75-77]().

**Sources:** [sktime/classification/interval_based/_tsf.py:139-158](), [sktime/classification/shapelet_based/_stc.py:190-255](), [sktime/classification/interval_based/_drcif.py:190-198](), [sktime/classification/interval_based/_cif.py:178-186](), [sktime/classification/interval_based/_stsf.py:160-176](), [sktime/classification/hybrid/_hivecote_v1.py:188-200](), [sktime/classification/sklearn/_rotation_forest.py:168-175](), [sktime/classification/sklearn/_continuous_interval_tree.py:133-135]()

---

# Page: Deep Learning and Feature-based Classifiers

# Deep Learning and Feature-based Classifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/classification.rst](docs/source/api_reference/classification.rst)
- [docs/source/api_reference/regression.rst](docs/source/api_reference/regression.rst)
- [examples/forecasting/ltsf_linear_pretraining.ipynb](examples/forecasting/ltsf_linear_pretraining.ipynb)
- [sktime/classification/deep_learning/__init__.py](sktime/classification/deep_learning/__init__.py)
- [sktime/classification/deep_learning/base/_base_torch.py](sktime/classification/deep_learning/base/_base_torch.py)
- [sktime/classification/deep_learning/cntc/_cntc_torch.py](sktime/classification/deep_learning/cntc/_cntc_torch.py)
- [sktime/classification/deep_learning/convtimenet.py](sktime/classification/deep_learning/convtimenet.py)
- [sktime/classification/deep_learning/convtran/_convtran_torch.py](sktime/classification/deep_learning/convtran/_convtran_torch.py)
- [sktime/classification/deep_learning/fcn/_fcn_torch.py](sktime/classification/deep_learning/fcn/_fcn_torch.py)
- [sktime/classification/deep_learning/gru.py](sktime/classification/deep_learning/gru.py)
- [sktime/classification/deep_learning/inceptiontime/_inceptiontime_torch.py](sktime/classification/deep_learning/inceptiontime/_inceptiontime_torch.py)
- [sktime/classification/deep_learning/lstmfcn/_lstmfcn_torch.py](sktime/classification/deep_learning/lstmfcn/_lstmfcn_torch.py)
- [sktime/classification/deep_learning/macnn/_macnn_torch.py](sktime/classification/deep_learning/macnn/_macnn_torch.py)
- [sktime/classification/deep_learning/mcdcnn/__init__.py](sktime/classification/deep_learning/mcdcnn/__init__.py)
- [sktime/classification/deep_learning/mcdcnn/_mcdcnn_torch.py](sktime/classification/deep_learning/mcdcnn/_mcdcnn_torch.py)
- [sktime/classification/deep_learning/mlp/_mlp_torch.py](sktime/classification/deep_learning/mlp/_mlp_torch.py)
- [sktime/classification/deep_learning/resnet/__init__.py](sktime/classification/deep_learning/resnet/__init__.py)
- [sktime/classification/deep_learning/resnet/_resnet_tf.py](sktime/classification/deep_learning/resnet/_resnet_tf.py)
- [sktime/classification/deep_learning/resnet/_resnet_torch.py](sktime/classification/deep_learning/resnet/_resnet_torch.py)
- [sktime/classification/deep_learning/rnn/_rnn_tf.py](sktime/classification/deep_learning/rnn/_rnn_tf.py)
- [sktime/classification/deep_learning/rnn/_rnn_torch.py](sktime/classification/deep_learning/rnn/_rnn_torch.py)
- [sktime/classification/deep_learning/tapnet/_tapnet_torch.py](sktime/classification/deep_learning/tapnet/_tapnet_torch.py)
- [sktime/classification/feature_based/_catch22_classifier.py](sktime/classification/feature_based/_catch22_classifier.py)
- [sktime/classification/feature_based/_fresh_prince.py](sktime/classification/feature_based/_fresh_prince.py)
- [sktime/classification/feature_based/_matrix_profile_classifier.py](sktime/classification/feature_based/_matrix_profile_classifier.py)
- [sktime/classification/feature_based/_random_interval_classifier.py](sktime/classification/feature_based/_random_interval_classifier.py)
- [sktime/classification/feature_based/_summary_classifier.py](sktime/classification/feature_based/_summary_classifier.py)
- [sktime/classification/feature_based/_tsfresh_classifier.py](sktime/classification/feature_based/_tsfresh_classifier.py)
- [sktime/classification/feature_based/tests/__init__.py](sktime/classification/feature_based/tests/__init__.py)
- [sktime/classification/feature_based/tests/test_tsfresh_classifier.py](sktime/classification/feature_based/tests/test_tsfresh_classifier.py)
- [sktime/classification/foundation_models/__init__.py](sktime/classification/foundation_models/__init__.py)
- [sktime/classification/foundation_models/mantis.py](sktime/classification/foundation_models/mantis.py)
- [sktime/classification/foundation_models/momentfm.py](sktime/classification/foundation_models/momentfm.py)
- [sktime/classification/foundation_models/tspulse.py](sktime/classification/foundation_models/tspulse.py)
- [sktime/forecasting/cinn.py](sktime/forecasting/cinn.py)
- [sktime/forecasting/convtimenet.py](sktime/forecasting/convtimenet.py)
- [sktime/forecasting/momentfm.py](sktime/forecasting/momentfm.py)
- [sktime/forecasting/pykan.py](sktime/forecasting/pykan.py)
- [sktime/forecasting/rbf.py](sktime/forecasting/rbf.py)
- [sktime/forecasting/tests/test_momentfm.py](sktime/forecasting/tests/test_momentfm.py)
- [sktime/libs/momentfm/models/layers/embed.py](sktime/libs/momentfm/models/layers/embed.py)
- [sktime/libs/momentfm/models/moment.py](sktime/libs/momentfm/models/moment.py)
- [sktime/networks/__init__.py](sktime/networks/__init__.py)
- [sktime/networks/cnn/_cnn_tf.py](sktime/networks/cnn/_cnn_tf.py)
- [sktime/networks/cntc/_cntc_tf.py](sktime/networks/cntc/_cntc_tf.py)
- [sktime/networks/convtimenet/__init__.py](sktime/networks/convtimenet/__init__.py)
- [sktime/networks/convtimenet/_convtimenet.py](sktime/networks/convtimenet/_convtimenet.py)
- [sktime/networks/convtimenet/_convtimenet_backbone.py](sktime/networks/convtimenet/_convtimenet_backbone.py)
- [sktime/networks/convtimenet/_dlutils.py](sktime/networks/convtimenet/_dlutils.py)
- [sktime/networks/convtimenet/forecaster/__init__.py](sktime/networks/convtimenet/forecaster/__init__.py)
- [sktime/networks/convtimenet/forecaster/_convtimenet.py](sktime/networks/convtimenet/forecaster/_convtimenet.py)
- [sktime/networks/convtimenet/forecaster/_convtimenet_backbone.py](sktime/networks/convtimenet/forecaster/_convtimenet_backbone.py)
- [sktime/networks/convtimenet/forecaster/_patch_layers.py](sktime/networks/convtimenet/forecaster/_patch_layers.py)
- [sktime/networks/convtimenet/forecaster/_revin.py](sktime/networks/convtimenet/forecaster/_revin.py)
- [sktime/networks/inceptiontime/_inceptiontime_tf.py](sktime/networks/inceptiontime/_inceptiontime_tf.py)
- [sktime/networks/lstmfcn/_lstmfcn_tf.py](sktime/networks/lstmfcn/_lstmfcn_tf.py)
- [sktime/networks/macnn/_macnn_tf.py](sktime/networks/macnn/_macnn_tf.py)
- [sktime/networks/mcdcnn/__init__.py](sktime/networks/mcdcnn/__init__.py)
- [sktime/networks/mcdcnn/_mcdcnn_tf.py](sktime/networks/mcdcnn/_mcdcnn_tf.py)
- [sktime/networks/mcdcnn/_mcdcnn_torch.py](sktime/networks/mcdcnn/_mcdcnn_torch.py)
- [sktime/networks/mlp/_mlp_tf.py](sktime/networks/mlp/_mlp_tf.py)
- [sktime/networks/rbf.py](sktime/networks/rbf.py)
- [sktime/networks/resnet/__init__.py](sktime/networks/resnet/__init__.py)
- [sktime/networks/resnet/_resnet_tf.py](sktime/networks/resnet/_resnet_tf.py)
- [sktime/networks/resnet/_resnet_torch.py](sktime/networks/resnet/_resnet_torch.py)
- [sktime/networks/rnn/_rnn_tf.py](sktime/networks/rnn/_rnn_tf.py)
- [sktime/regression/deep_learning/__init__.py](sktime/regression/deep_learning/__init__.py)
- [sktime/regression/deep_learning/base/_base_torch.py](sktime/regression/deep_learning/base/_base_torch.py)
- [sktime/regression/deep_learning/fcn/_fcn_tf.py](sktime/regression/deep_learning/fcn/_fcn_tf.py)
- [sktime/regression/deep_learning/inceptiontime/_inceptiontime_tf.py](sktime/regression/deep_learning/inceptiontime/_inceptiontime_tf.py)
- [sktime/regression/deep_learning/inceptiontime/_inceptiontime_torch.py](sktime/regression/deep_learning/inceptiontime/_inceptiontime_torch.py)
- [sktime/regression/deep_learning/macnn/_macnn_tf.py](sktime/regression/deep_learning/macnn/_macnn_tf.py)
- [sktime/regression/deep_learning/mcdcnn/__init__.py](sktime/regression/deep_learning/mcdcnn/__init__.py)
- [sktime/regression/deep_learning/mcdcnn/_mcdcnn_torch.py](sktime/regression/deep_learning/mcdcnn/_mcdcnn_torch.py)
- [sktime/regression/deep_learning/resnet/_resnet_tf.py](sktime/regression/deep_learning/resnet/_resnet_tf.py)
- [sktime/regression/deep_learning/resnet/_resnet_torch.py](sktime/regression/deep_learning/resnet/_resnet_torch.py)
- [sktime/regression/deep_learning/rnn/_rnn_tf.py](sktime/regression/deep_learning/rnn/_rnn_tf.py)
- [sktime/regression/deep_learning/rnn/_rnn_torch.py](sktime/regression/deep_learning/rnn/_rnn_torch.py)
- [sktime/regression/deep_learning/tapnet/_tapnet_torch.py](sktime/regression/deep_learning/tapnet/_tapnet_torch.py)
- [sktime/regression/dummy/__init__.py](sktime/regression/dummy/__init__.py)
- [sktime/regression/dummy/_dummy.py](sktime/regression/dummy/_dummy.py)
- [sktime/regression/dummy/tests/__init__.py](sktime/regression/dummy/tests/__init__.py)
- [sktime/regression/dummy/tests/test_dummy.py](sktime/regression/dummy/tests/test_dummy.py)
- [sktime/tests/_test_vm.py](sktime/tests/_test_vm.py)

</details>



This section covers high-performance classification algorithms in `sktime` that leverage either deep neural network architectures or extensive feature extraction techniques. These classifiers are designed to handle complex temporal patterns by transforming raw time series into high-dimensional feature spaces or using learned representations.

## Deep Learning Classifiers

Deep learning classifiers in `sktime` are primarily located in `sktime.classification.deep_learning` and inherit from `BaseDeepClassifier` [docs/source/api_reference/classification.rst:274](). They support both Keras/TensorFlow and PyTorch backends. The PyTorch base class is `BaseDeepClassifierPytorch` [sktime/classification/deep_learning/base/_base_torch.py:52]().

### Shared Network Architectures
To promote code reuse, the underlying neural network topologies are separated from the classifier wrappers and stored in `sktime/networks/`. For example, the `FCNClassifier` utilizes the `FCNNetwork` class to define its layers [sktime/classification/deep_learning/fcn.py:10,124-129](). Similarly, `InceptionTimeClassifier` uses `InceptionTimeNetwork` [sktime/classification/deep_learning/inceptiontime/_inceptiontime_torch.py:10,124-129]().

### Key Implementations
*   **FCNClassifier**: A Fully Convolutional Network implementation. It transposes input data from `(n_instances, n_dimensions, series_length)` to Keras-friendly `(n_instances, series_length, n_dimensions)` during `_fit` [sktime/classification/deep_learning/fcn.py:195-197](). PyTorch versions are also available, such as `FCNClassifierTorch` [sktime/classification/deep_learning/fcn/_fcn_torch.py:10]().
*   **ResNetClassifier**: A deep Residual Network for time series classification [docs/source/api_reference/classification.rst:86](). PyTorch version: `ResNetClassifierTorch` [sktime/classification/deep_learning/resnet/_resnet_torch.py:10]().
*   **InceptionTimeClassifier**: An ensemble of deep Inception networks, often considered a state-of-the-art deep learner for TSC [docs/source/api_reference/classification.rst:76](). PyTorch version: `InceptionTimeClassifierTorch` [sktime/classification/deep_learning/inceptiontime/_inceptiontime_torch.py:10]().
*   **LSTMFCNClassifier**: Combines Long Short-Term Memory layers with a Fully Convolutional block [docs/source/api_reference/classification.rst:78](). PyTorch version: `LSTMFCNClassifierTorch` [sktime/classification/deep_learning/lstmfcn/_lstmfcn_torch.py:10]().
*   **MCDCNNClassifier**: A Multi-Channel Deep Convolutional Neural Network [docs/source/api_reference/classification.rst:84](). PyTorch version: `MCDCNNClassifierTorch` [sktime/classification/deep_learning/mcdcnn/_mcdcnn_torch.py:10]().
*   **ConvTimeNetClassifier**: A convolutional network for time series classification [docs/source/api_reference/classification.rst:68]().

### Deep Learning Data Flow
The following diagram illustrates how a deep learning classifier interacts with the network registry and the Keras/TensorFlow training loop. PyTorch-based classifiers follow a similar pattern, using `torch.nn.Module` backbones.

**Deep Learning Classifier Entity Map (TensorFlow/Keras)**
```mermaid
graph TD
    subgraph "sktime.classification.deep_learning"
        FCN_TF["FCNClassifier (TF)"]
        BaseDC_TF["BaseDeepClassifier (TF)"]
    end

    subgraph "sktime.networks"
        FCNN_TF["FCNNetwork (TF)"]
    end

    subgraph "TensorFlow/Keras Logic"
        Fit_TF["_fit(X, y)"]
        Build_TF["build_model(input_shape, n_classes)"]
        KModel["keras.models.Model"]
    end

    FCN_TF -- "inherits" --> BaseDC_TF
    FCN_TF -- "instantiates" --> FCNN_TF
    FCN_TF -- "calls" --> Fit_TF
    Fit_TF -- "calls" --> Build_TF
    Build_TF -- "uses" --> FCNN_TF
    Build_TF -- "returns" --> KModel
```
**Sources:** [sktime/classification/deep_learning/fcn.py:13-131](), [sktime/classification/deep_learning/base/_base.py](), [sktime/classification/deep_learning/fcn/_fcn_torch.py:10](), [sktime/classification/deep_learning/inceptiontime/_inceptiontime_torch.py:10](), [sktime/classification/deep_learning/resnet/_resnet_torch.py:10](), [sktime/classification/deep_learning/lstmfcn/_lstmfcn_torch.py:10](), [sktime/classification/deep_learning/mcdcnn/_mcdcnn_torch.py:10](), [sktime/classification/deep_learning/convtimenet.py:10]().

**Deep Learning Classifier Entity Map (PyTorch)**
```mermaid
graph TD
    subgraph "sktime.classification.deep_learning"
        FCN_PT["FCNClassifierTorch (PyTorch)"]
        BaseDC_PT["BaseDeepClassifierPytorch"]
    end

    subgraph "sktime.networks"
        FCNN_PT["FCNNetwork (PyTorch)"]
    end

    subgraph "PyTorch Logic"
        Fit_PT["_fit(X, y)"]
        Build_PT["build_model(input_shape, n_classes)"]
        PModel["torch.nn.Module"]
    end

    FCN_PT -- "inherits" --> BaseDC_PT
    FCN_PT -- "instantiates" --> FCNN_PT
    FCN_PT -- "calls" --> Fit_PT
    Fit_PT -- "calls" --> Build_PT
    Build_PT -- "uses" --> FCNN_PT
    Build_PT -- "returns" --> PModel
```
**Sources:** [sktime/classification/deep_learning/base/_base_torch.py:52](), [sktime/classification/deep_learning/fcn/_fcn_torch.py:10](), [sktime/networks/fcn/_fcn_torch.py]().

---

## Kernel-based Classifiers (ROCKET & Arsenal)

Kernel-based approaches in `sktime` focus on Random Convolutional Kernel Transforms (ROCKET).

### ROCKET and Arsenal
*   **RocketClassifier**: A wrapper around the ROCKET transformer and a linear ridge classifier [docs/source/api_reference/classification.rst:221]().
*   **Arsenal**: An ensemble of ROCKET transformers using `RidgeClassifierCV`. It provides probability estimates by weighting each base classifier based on its internal cross-validation accuracy [sktime/classification/kernel_based/_arsenal.py:30-35]().

**Arsenal Implementation Details:**
*   **Estimators**: It maintains a list of fitted estimators in `self.estimators_` [sktime/classification/kernel_based/_arsenal.py:159]().
*   **Transform types**: Supports `rocket`, `minirocket`, and `multirocket` via the `rocket_transform` parameter [sktime/classification/kernel_based/_arsenal.py:43-45]().
*   **Parallelization**: Uses `joblib` for parallel fitting and prediction [sktime/classification/kernel_based/_arsenal.py:117,191]().

**Sources:** [sktime/classification/kernel_based/_arsenal.py:29-128](), [docs/source/api_reference/classification.rst:220-221]().

---

## Feature-based Classifiers

Feature-based classifiers transform time series into tabular data by extracting statistical or structural features, which are then passed to a standard tabular classifier (usually from `sklearn`).

### TSFresh, Catch22, and FreshPRINCE
*   **TSFreshClassifier**: Uses the `tsfresh` library to extract a massive number of features, followed by feature selection [docs/source/api_reference/classification.rst:180](). The `_fit` method initializes either `TSFreshRelevantFeatureExtractor` or `TSFreshFeatureExtractor` based on the `relevant_feature_extractor` parameter [sktime/classification/feature_based/_tsfresh_classifier.py:151-162]().
*   **Catch22Classifier**: Extracts 22 canonical time-series features (CATCH22) that are computationally efficient [docs/source/api_reference/classification.rst:174](). It internally uses `sktime.transformations.catch22.Catch22` and wraps an `sklearn` estimator, defaulting to `RandomForestClassifier` [sktime/classification/feature_based/_catch22_classifier.py:123-135]().
*   **FreshPRINCE**: A pipeline that combines `TSFresh` feature extraction with a `RotationForest` classifier [docs/source/api_reference/classification.rst:175](). It uses `TSFreshFeatureExtractor` with `default_fc_parameters="comprehensive"` and `RotationForest` as the base classifier [sktime/classification/feature_based/_fresh_prince.py:159-165]().

### DrCIF (Diverse Representation Canonical Interval Forest)
`DrCIF` is a sophisticated feature-based ensemble that extracts `Catch22` features and basic summary statistics from multiple representations:
1.  Base series
2.  Periodogram (frequency domain)
3.  First-order differences

It builds an ensemble of `ContinuousIntervalTree` or `DecisionTreeClassifier` models on these extracted features [sktime/classification/interval_based/_drcif.py:28-43]().

**Feature-based System Interaction**
```mermaid
graph LR
    X_Raw["Raw Time Series (3D numpy)"]
    
    subgraph "Feature Extraction Layer"
        C22["Catch22 Transform (sktime.transformations.catch22.Catch22)"]
        TSF["TSFresh Transform (sktime.transformations.tsfresh.TSFreshFeatureExtractor)"]
        Summary["Summary Stats (Mean, Std, etc)"]
    end
    
    subgraph "Classification Layer"
        RF["RotationForest (sktime.classification.sklearn.RotationForest)"]
        DTC["DecisionTreeClassifier (sklearn)"]
        CIT["ContinuousIntervalTree (sktime.classification.sklearn.ContinuousIntervalTree)"]
    end

    X_Raw --> C22
    X_Raw --> TSF
    
    C22 --> CIT
    TSF --> RF
    Summary --> DTC
    
    subgraph "sktime Classifiers"
        DrCIF["DrCIF (sktime.classification.interval_based.DrCIF)"]
        FreshP["FreshPRINCE (sktime.classification.feature_based.FreshPRINCE)"]
        TSFreshC["TSFreshClassifier (sktime.classification.feature_based.TSFreshClassifier)"]
        Catch22C["Catch22Classifier (sktime.classification.feature_based.Catch22Classifier)"]
    end
    
    DrCIF -.-> C22
    DrCIF -.-> CIT
    FreshP -.-> TSF
    FreshP -.-> RF
    TSFreshC -.-> TSF
    Catch22C -.-> C22
```
**Sources:** [sktime/classification/interval_based/_drcif.py:28-70](), [sktime/classification/feature_based/_fresh_prince.py:159-165](), [sktime/classification/feature_based/_tsfresh_classifier.py:151-162](), [sktime/classification/feature_based/_catch22_classifier.py:123-135](), [docs/source/api_reference/classification.rst:174-180]().

---

## Foundation Models

`sktime` also provides interfaces for foundation models, which are large pre-trained deep learning models adapted for time series tasks.

*   **MomentFMClassifier**: An interface for classification with the Moment Foundation Model. This model requires fine-tuning a classification head on user data and can handle time series with a sequence length of 512 or less [sktime/classification/foundation_models/momentfm.py:124-138](). It uses a caching mechanism (`_CachedMomentFMPipeline`) to avoid re-downloading large pretrained weights for identical configurations [sktime/classification/foundation_models/momentfm.py:59-60]().

**Sources:** [sktime/classification/foundation_models/momentfm.py:124-138](), [sktime/classification/foundation_models/momentfm.py:59-60]().

---

## Hybrid Ensembles: HIVE-COTE

The **Hierarchical Vote Collective of Transformation-based Ensembles (HIVE-COTE)** is the pinnacle of the classification module, combining multiple representations into a single ensemble.

### HIVE-COTE V1 (`HIVECOTEV1`)
Ensembles four classifiers using a weighted probabilistic structure (CAWPE) [sktime/classification/hybrid/_hivecote_v1.py:27-30]():
1.  `ShapeletTransformClassifier` (STC)
2.  `TimeSeriesForestClassifier` (TSF)
3.  `RandomIntervalSpectralEnsemble` (RISE)
4.  `ContractableBOSS` (cBOSS)

Weights are determined by the accuracy of each component on the training data, often using Out-of-Bag (OOB) estimates or cross-validation [sktime/classification/hybrid/_hivecote_v1.py:196-199]().

### HIVE-COTE V2 (`HIVECOTEV2`)
The successor to V1, utilizing more modern components like `DrCIF`, `Arsenal`, `STC`, and `TDE` to achieve state-of-the-art accuracy across the UCR archive [docs/source/api_reference/classification.rst:192]().

**Sources:** [sktime/classification/hybrid/_hivecote_v1.py:26-106](), [sktime/classification/hybrid/_hivecote_v2.py]().

---

## Summary Table of Key Algorithms

| Family | Classifier | Primary Mechanism | Dependencies |
| :--- | :--- | :--- | :--- |
| **Deep Learning** | `FCNClassifier` | 3-layer CNN without pooling | `tensorflow` |
| **Deep Learning** | `FCNClassifierTorch` | 3-layer CNN without pooling | `torch` |
| **Deep Learning** | `InceptionTimeClassifier` | Ensemble of Inception modules | `tensorflow` |
| **Deep Learning** | `InceptionTimeClassifierTorch` | Ensemble of Inception modules | `torch` |
| **Deep Learning** | `MCDCNNClassifier` | Multi-Channel Deep CNN | `tensorflow` |
| **Deep Learning** | `MCDCNNClassifierTorch` | Multi-Channel Deep CNN | `torch` |
| **Deep Learning** | `ConvTimeNetClassifier` | Convolutional Network | `tensorflow` |
| **Foundation Models** | `MomentFMClassifier` | Fine-tuned pre-trained transformer | `transformers`, `torch` |
| **Kernel-based** | `Arsenal` | Ensemble of `Rocket` + `RidgeCV` | `numba`, `joblib` |
| **Feature-based** | `Catch22Classifier` | 22 statistical features | `numba` |
| **Feature-based** | `TSFreshClassifier` | `tsfresh` feature extraction + `sklearn` estimator | `tsfresh` |
| **Feature-based** | `FreshPRINCE` | `tsfresh` comprehensive features + `RotationForest` | `tsfresh` |
| **Interval-based**| `DrCIF` | Catch22 on intervals + Periodogram | `numba`, `joblib` |
| **Hybrid** | `HIVECOTEV2` | Ensemble of DrCIF, STC, Arsenal, TDE | Multiple |

**Sources:** [docs/source/api_reference/classification.rst:58-237](), [sktime/classification/kernel_based/_arsenal.py:117-128](), [sktime/classification/interval_based/_drcif.py:145-157](), [sktime/classification/deep_learning/__init__.py:4-28](), [sktime/classification/foundation_models/__init__.py:4-6](), [sktime/classification/feature_based/__init__.py:4-12]().

---

# Page: Classifier Composition and Ensembles

# 4.6 Classifier Composition and Ensembles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/base/_panel/__init__.py](sktime/base/_panel/__init__.py)
- [sktime/base/_panel/forest/__init__.py](sktime/base/_panel/forest/__init__.py)
- [sktime/base/_panel/forest/_composable.py](sktime/base/_panel/forest/_composable.py)
- [sktime/base/_panel/forest/_tsf.py](sktime/base/_panel/forest/_tsf.py)
- [sktime/base/_panel/forest/tests/__init__.py](sktime/base/_panel/forest/tests/__init__.py)
- [sktime/base/_panel/forest/tests/test_feature_importances_.py](sktime/base/_panel/forest/tests/test_feature_importances_.py)
- [sktime/base/_panel/forest/tests/test_tsf.py](sktime/base/_panel/forest/tests/test_tsf.py)
- [sktime/classification/compose/__init__.py](sktime/classification/compose/__init__.py)
- [sktime/classification/compose/_column_ensemble.py](sktime/classification/compose/_column_ensemble.py)
- [sktime/classification/compose/_pipeline.py](sktime/classification/compose/_pipeline.py)
- [sktime/classification/compose/tests/test_pipeline.py](sktime/classification/compose/tests/test_pipeline.py)
- [sktime/classification/ensemble/__init__.py](sktime/classification/ensemble/__init__.py)
- [sktime/classification/ensemble/_bagging.py](sktime/classification/ensemble/_bagging.py)
- [sktime/classification/ensemble/_ctsf.py](sktime/classification/ensemble/_ctsf.py)
- [sktime/classification/ensemble/_weighted.py](sktime/classification/ensemble/_weighted.py)
- [sktime/param_est/compose/_pipeline.py](sktime/param_est/compose/_pipeline.py)
- [sktime/param_est/plugin/_forecaster.py](sktime/param_est/plugin/_forecaster.py)
- [sktime/param_est/plugin/_transformer.py](sktime/param_est/plugin/_transformer.py)
- [sktime/regression/compose/_ensemble.py](sktime/regression/compose/_ensemble.py)
- [sktime/regression/compose/_pipeline.py](sktime/regression/compose/_pipeline.py)
- [sktime/regression/interval_based/_tsf.py](sktime/regression/interval_based/_tsf.py)
- [sktime/regression/kernel_based/_rocket_regressor.py](sktime/regression/kernel_based/_rocket_regressor.py)
- [sktime/transformations/detrend/_detrend.py](sktime/transformations/detrend/_detrend.py)
- [sktime/transformations/detrend/tests/test_deseasonalise.py](sktime/transformations/detrend/tests/test_deseasonalise.py)
- [sktime/transformations/impute.py](sktime/transformations/impute.py)
- [sktime/transformations/supervised_intervals.py](sktime/transformations/supervised_intervals.py)

</details>



This page details how to combine multiple classifiers or integrate transformers into classification workflows within `sktime`. It covers classification pipelines, column ensembles for multivariate data, weighted and bagging ensembles, and how these components facilitate advanced classification tasks.

## Classifier Pipelines

The `ClassifierPipeline` [sktime/classification/compose/_pipeline.py:15-111]() allows chaining multiple `sktime` transformers with a final `sktime` classifier. This enables building complex classification workflows where data preprocessing steps are integrated seamlessly with the classification model.

### How it Works

A `ClassifierPipeline` takes a list of transformers and a classifier. During `fit(X, y)`:
1. Each transformer in the pipeline sequentially applies its `fit_transform` method. The output of one transformer becomes the input for the next.
2. The final transformed data is then passed to the classifier's `fit` method along with the target `y`.

During `predict(X)` or `predict_proba(X)`:
1. Each transformer applies its `transform` method sequentially.
2. The final transformed data is passed to the classifier's `predict` or `predict_proba` method.

The `ClassifierPipeline` also supports "magic multiplication" (`*`) for a more concise syntax to chain transformers and classifiers [sktime/classification/compose/_pipeline.py:49-58](). For example, `my_trafo1 * my_trafo2 * my_clf` creates a pipeline where `my_trafo1` is applied first, then `my_trafo2`, and finally `my_clf`.

### `ClassifierPipeline` Class

The core class is `ClassifierPipeline` [sktime/classification/compose/_pipeline.py:15](). It inherits from `_HeterogenousMetaEstimator` and `BaseClassifier`.

**Parameters:**
* `classifier`: An `sktime` classifier (inheriting from `BaseClassifier`) [sktime/classification/compose/_pipeline.py:60-62](). This is a blueprint estimator.
* `transformers`: A list of `sktime` transformers, or a list of `(str, transformer)` tuples [sktime/classification/compose/_pipeline.py:63-65](). These are also blueprint estimators.

**Attributes:**
* `classifier_`: A fitted clone of the input `classifier` [sktime/classification/compose/_pipeline.py:69-70]().
* `transformers_`: A list of `(str, transformer)` tuples, where each transformer is a fitted clone of the input transformers [sktime/classification/compose/_pipeline.py:71-75]().

**Example:**
```python
from sktime.transformations.pca import PCATransformer
from sktime.classification.distance_based import KNeighborsTimeSeriesClassifier
from sktime.datasets import load_unit_test
from sktime.classification.compose import ClassifierPipeline

X_train, y_train = load_unit_test(split="train")
X_test, y_test = load_unit_test(split="test")

pipeline = ClassifierPipeline(
    KNeighborsTimeSeriesClassifier(n_neighbors=5), [PCATransformer()]
)
pipeline.fit(X_train, y_train)
y_pred = pipeline.predict(X_test)
```
Sources:
- [sktime/classification/compose/_pipeline.py:15-111]()
- [sktime/classification/compose/_pipeline.py:49-58]()
- [sktime/classification/compose/_pipeline.py:60-62]()
- [sktime/classification/compose/_pipeline.py:63-65]()
- [sktime/classification/compose/_pipeline.py:69-70]()
- [sktime/classification/compose/_pipeline.py:71-75]()

### Classifier Pipeline Data Flow
```mermaid
graph TD
    A[Input X, y] --> B{Transformer 1.fit_transform(X, y)}
    B --> C{Transformer 2.fit_transform(Output of T1, y)}
    C --> D{...}
    D --> E{Transformer N.fit_transform(Output of TN-1, y)}
    E --> F{Classifier.fit(Output of TN, y)}
    F --> G[Fitted ClassifierPipeline]

    G --> H[New Input X_test]
    H --> I{Transformer 1.transform(X_test)}
    I --> J{Transformer 2.transform(Output of T1)}
    J --> K{...}
    K --> L{Transformer N.transform(Output of TN-1)}
    L --> M{Classifier.predict(Output of TN)}
    M --> N[Predictions]
```
Sources:
- [sktime/classification/compose/_pipeline.py:24-41]()

## Column Ensembles

The `ColumnEnsembleClassifier` [sktime/classification/compose/_column_ensemble.py:7]() is designed for multivariate time series classification. It builds classifiers on each dimension (column) of the input data independently and then combines their predictions.

### How it Works

`ColumnEnsembleClassifier` takes a list of estimators, each potentially assigned to specific columns.
During `fit(X, y)`:
1. It iterates through the specified estimators.
2. For each estimator, it extracts the relevant column(s) from `X`.
3. It fits a clone of the estimator to the extracted column data and `y`.
4. The `LabelEncoder` is used to transform `y` into numerical labels [sktime/classification/compose/_column_ensemble.py:161-163]().

During `predict_proba(X)`:
1. For each fitted estimator, it extracts the relevant column(s) from `X`.
2. It calls `predict_proba` on each estimator with its corresponding column data.
3. The probabilities from all estimators are averaged to produce the final probabilistic prediction [sktime/classification/compose/_column_ensemble.py:192-193]().

### `ColumnEnsembleClassifier` Class

The main class is `ColumnEnsembleClassifier` [sktime/classification/compose/_column_ensemble.py:7](). It inherits from `_HeterogenousMetaEstimator` and `BaseClassifier`.

**Parameters:**
* `estimators`: A list of tuples `(name, estimator, column)` where `name` is a string identifier, `estimator` is an `sktime` classifier, and `column` specifies which column(s) of `X` the estimator should operate on.
* `remainder`: Specifies how to handle columns not explicitly assigned to an estimator. Can be `"drop"` (default) or an estimator to apply to remaining columns [sktime/classification/compose/_column_ensemble.py:32-33]().
* `verbose`: Boolean, controls verbosity [sktime/classification/compose/_column_ensemble.py:32]().

**Attributes:**
* `estimators_`: A list of fitted `(name, estimator, column)` tuples after `fit` [sktime/classification/compose/_column_ensemble.py:171]().
* `le_`: A `LabelEncoder` fitted on the target `y` [sktime/classification/compose/_column_ensemble.py:161]().
* `classes_`: The unique class labels learned from `y` [sktime/classification/compose/_column_ensemble.py:162]().

**Example:**
```python
from sktime.classification.compose import ColumnEnsembleClassifier
from sktime.classification.distance_based import KNeighborsTimeSeriesClassifier
from sktime.datasets import load_basic_motions

X_train, y_train = load_basic_motions(split="train")
X_test, y_test = load_basic_motions(split="test")

# Create a ColumnEnsembleClassifier with two KNN classifiers, one for each column
clf = ColumnEnsembleClassifier(
    estimators=[
        ("knn_dim_0", KNeighborsTimeSeriesClassifier(n_neighbors=1), [0]),
        ("knn_dim_1", KNeighborsTimeSeriesClassifier(n_neighbors=1), [1]),
    ]
)
clf.fit(X_train, y_train)
y_pred = clf.predict(X_test)
```
Sources:
- [sktime/classification/compose/_column_ensemble.py:7]()
- [sktime/classification/compose/_column_ensemble.py:32-33]()
- [sktime/classification/compose/_column_ensemble.py:161-163]()
- [sktime/classification/compose/_column_ensemble.py:171]()
- [sktime/classification/compose/_column_ensemble.py:192-193]()

### Column Ensemble Classifier Data Flow
```mermaid
graph TD
    A[Input X (Multivariate), y] --> B{_validate_estimators, _validate_column_callables, _validate_remainder}
    B --> C[LabelEncoder.fit(y)]
    C --> D{Iterate (name, estimator, column) in estimators}
    D -- For each estimator --> E{Clone estimator}
    E --> F{Extract X_column from X}
    F --> G{estimator.fit(X_column, transformed_y)}
    G --> H[Store fitted estimator_i]
    H --> I{All estimators fitted}
    I --> J[Fitted ColumnEnsembleClassifier]

    J --> K[New Input X_test]
    K --> L{Iterate (name, estimator_, column) in estimators_}
    L -- For each estimator_ --> M{Extract X_column_test from X_test}
    M --> N{estimator_.predict_proba(X_column_test)}
    N --> O[Collect all probabilities]
    O --> P{Average probabilities}
    P --> Q[Final Probabilistic Predictions]
```
Sources:
- [sktime/classification/compose/_column_ensemble.py:157-180]()
- [sktime/classification/compose/_column_ensemble.py:182-193]()

## Weighted Ensembles

The `WeightedEnsembleClassifier` [sktime/classification/ensemble/_weighted.py:13]() combines predictions from multiple classifiers by assigning a weight to each. The weights can be fixed or learned during the `fit` process based on the empirical training loss of each classifier.

### How it Works

`WeightedEnsembleClassifier` takes a list of classifiers and a `weights` parameter.
During `fit(X, y)`:
1. It clones each input classifier.
2. If `weights` is a scalar (e.g., a float), it calculates the empirical training loss for each classifier using the specified `metric` and `metric_type` [sktime/classification/ensemble/_weighted.py:37-38](). The ensemble weight for each classifier is then set to its training score raised to the power of the `weights` scalar.
3. If `weights` is an iterable (list or dict), these pre-defined weights are used.
4. Each cloned classifier is fitted to the training data `(X, y)`.

During `predict_proba(X)`:
1. Each fitted classifier makes a probabilistic prediction.
2. These predictions are combined using a weighted average, where the weights are determined during the `fit` step [sktime/classification/ensemble/_weighted.py:20-21]().

### `WeightedEnsembleClassifier` Class

The main class is `WeightedEnsembleClassifier` [sktime/classification/ensemble/_weighted.py:13](). It inherits from `_HeterogenousMetaEstimator` and `BaseClassifier`.

**Parameters:**
* `classifiers`: A list of `sktime` classifiers or a dictionary mapping names to classifiers [sktime/classification/ensemble/_weighted.py:33-34]().
* `weights`: Can be `None` (uniform weights), a float (weights derived from training loss), or an iterable of floats/dictionary (pre-defined weights) [sktime/classification/ensemble/_weighted.py:35-39]().
* `cv`: Controls how empirical training loss is computed (in-sample or cross-validated out-of-sample) [sktime/classification/ensemble/_weighted.py:40-47]().
* `metric`: The `sklearn` metric used to compute training score if `weights` is a float (default: `accuracy_score`) [sktime/classification/ensemble/_weighted.py:51-52]().
* `metric_type`: "point" or "proba", specifying how the metric is applied [sktime/classification/ensemble/_weighted.py:53-56]().
* `random_state`: Seed for random number generation [sktime/classification/ensemble/_weighted.py:57-58]().

**Attributes:**
* `classifiers_`: A list of `(str, classifier)` tuples, where each classifier is a fitted clone of the input classifiers [sktime/classification/ensemble/_weighted.py:62-66]().
* `weights_`: A dictionary mapping classifier names to their assigned ensemble weights [sktime/classification/ensemble/_weighted.py:67-70]().

**Example:**
```python
from sktime.classification.ensemble import WeightedEnsembleClassifier
from sktime.classification.dummy import DummyClassifier
from sktime.classification.kernel_based import RocketClassifier
from sktime.datasets import load_unit_test

X_train, y_train = load_unit_test(split="train")
X_test, y_test = load_unit_test(split="test")

# Ensemble with weights learned from training accuracy
clf = WeightedEnsembleClassifier(
    [DummyClassifier(), RocketClassifier(num_kernels=100)],
    weights=2, # Weights derived from (accuracy)^2
)
clf.fit(X_train, y_train)
y_pred = clf.predict(X_test)
```
Sources:
- [sktime/classification/ensemble/_weighted.py:13]()
- [sktime/classification/ensemble/_weighted.py:20-21]()
- [sktime/classification/ensemble/_weighted.py:33-34]()
- [sktime/classification/ensemble/_weighted.py:35-39]()
- [sktime/classification/ensemble/_weighted.py:37-38]()
- [sktime/classification/ensemble/_weighted.py:40-47]()
- [sktime/classification/ensemble/_weighted.py:51-52]()
- [sktime/classification/ensemble/_weighted.py:53-56]()
- [sktime/classification/ensemble/_weighted.py:57-58]()
- [sktime/classification/ensemble/_weighted.py:62-66]()
- [sktime/classification/ensemble/_weighted.py:67-70]()

## Bagging Ensembles

The `BaggingClassifier` [sktime/classification/ensemble/_bagging.py:14]() implements a bagging (Bootstrap Aggregating) ensemble for time series classifiers. It trains multiple instances of a base classifier on different subsets of the training data, which are created by sampling instances and/or features with replacement.

### How it Works

`BaggingClassifier` takes a base `estimator` and parameters for controlling the bagging process.
During `fit(X, y)`:
1. It creates `n_estimators` clones of the base `estimator`.
2. For each clone, it generates a bootstrap sample of the training data `(X, y)`:
    * `n_samples` controls the number of instances sampled [sktime/classification/ensemble/_bagging.py:39-42]().
    * `n_features` controls the number of features/variables sampled [sktime/classification/ensemble/_bagging.py:43-47]().
    * `bootstrap` and `bootstrap_features` determine if sampling is with or without replacement for instances and features, respectively [sktime/classification/ensemble/_bagging.py:48-51]().
3. Each cloned estimator is then fitted to its respective bootstrap sample.

During `predict_proba(X)`:
1. Each fitted estimator makes a probabilistic prediction on `X`.
2. The final probabilistic prediction is the mean average of all individual predictions [sktime/classification/ensemble/_bagging.py:20](). For `predict`, this results in a majority vote.

A notable feature is that if `n_features=1`, `BaggingClassifier` can turn a univariate classifier into a multivariate one, as each base estimator will only see a single variable [sktime/classification/ensemble/_bagging.py:29-31]().

### `BaggingClassifier` Class

The main class is `BaggingClassifier` [sktime/classification/ensemble/_bagging.py:14](). It inherits from `BaseClassifier`.

**Parameters:**
* `estimator`: The base `sktime` classifier to be used in the ensemble [sktime/classification/ensemble/_bagging.py:35-36]().
* `n_estimators`: The number of estimators (clones) in the ensemble [sktime/classification/ensemble/_bagging.py:37-38]().
* `n_samples`: Number or fraction of instances to draw for each estimator [sktime/classification/ensemble/_bagging.py:39-42]().
* `n_features`: Number or fraction of features/variables to draw for each estimator [sktime/classification/ensemble/_bagging.py:43-47]().
* `bootstrap`: Whether to sample instances with replacement (default: `True`) [sktime/classification/ensemble/_bagging.py:48-49]().
* `bootstrap_features`: Whether to sample features with replacement (default: `False`) [sktime/classification/ensemble/_bagging.py:50-51]().
* `random_state`: Seed for random number generation [sktime/classification/ensemble/_bagging.py:52-56]().

**Attributes:**
* `estimators_`: A list of fitted `sktime` classifiers, which are clones of the input `estimator` [sktime/classification/ensemble/_bagging.py:60-61]().

**Example:**
```python
from sktime.classification.ensemble import BaggingClassifier
from sktime.classification.kernel_based import RocketClassifier
from sktime.datasets import load_unit_test

X_train, y_train = load_unit_test(split="train")
X_test, y_test = load_unit_test(split="test")

# Bagging ensemble of RocketClassifiers
clf = BaggingClassifier(
    RocketClassifier(num_kernels=100),
    n_estimators=10,
    n_samples=0.8, # Sample 80% of instances
    n_features=0.5, # Sample 50% of features
)
clf.fit(X_train, y_train)
y_pred = clf.predict(X_test)
```
Sources:
- [sktime/classification/ensemble/_bagging.py:14]()
- [sktime/classification/ensemble/_bagging.py:20]()
- [sktime/classification/ensemble/_bagging.py:29-31]()
- [sktime/classification/ensemble/_bagging.py:35-36]()
- [sktime/classification/ensemble/_bagging.py:37-38]()
- [sktime/classification/ensemble/_bagging.py:39-42]()
- [sktime/classification/ensemble/_bagging.py:43-47]()
- [sktime/classification/ensemble/_bagging.py:48-49]()
- [sktime/classification/ensemble/_bagging.py:50-51]()
- [sktime/classification/ensemble/_bagging.py:52-56]()
- [sktime/classification/ensemble/_bagging.py:60-61]()

### Bagging Classifier Data Flow
```mermaid
graph TD
    A[Input X, y] --> B{Initialize n_estimators clones of base estimator}
    B --> C{For each estimator clone:}
    C --> D{Generate bootstrap sample of instances (X_sample, y_sample)}
    D --> E{Generate bootstrap sample of features (X_feature_sample)}
    E --> F{estimator_clone.fit(X_feature_sample, y_sample)}
    F --> G[Store fitted estimator_clone]
    G --> H{All estimators fitted}
    H --> I[Fitted BaggingClassifier]

    I --> J[New Input X_test]
    J --> K{For each fitted estimator_clone:}
    K --> L{estimator_clone.predict_proba(X_test)}
    L --> M[Collect all probabilities]
    M --> N{Average probabilities}
    N --> O[Final Probabilistic Predictions]
```
Sources:
- [sktime/classification/ensemble/_bagging.py:121-174]()
- [sktime/classification/ensemble/_bagging.py:20]()

---

# Page: Transformations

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

# Page: BaseTransformer Interface

# BaseTransformer Interface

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



The `BaseTransformer` class is the fundamental base class for all transformations in `sktime`. It provides a unified interface for data transformations, including series-to-series, series-to-primitive (feature extraction), and panel-level operations. It manages data flow, type conversion via the `sktime` registry, and automatic vectorization of series-level operations to panel or hierarchical data.

## Core Lifecycle and Methods

The `BaseTransformer` interface follows the standard `fit`/`transform` paradigm. Developers implementing new transformers override private "inner" methods (prefixed with `_`), while users interact with the public interface.

### Public Interface
*   `fit(X, y=None)`: Fits the transformer to data. Returns `self`. [extension_templates/transformer.py:24]()
*   `transform(X, y=None)`: Transforms the input data `X` based on the fitted state. [extension_templates/transformer.py:25]()
*   `fit_transform(X, y=None)`: Efficiency wrapper that calls `fit` then `transform`.
*   `inverse_transform(X, y=None)`: Reverses the transformation if supported by the estimator. [extension_templates/transformer.py:28]()
*   `update(X, y=None)`: Updates the fitted state with new data without full retraining. [extension_templates/transformer.py:29]()

### Implementation Template
Concrete transformers must implement `_fit` and `_transform`. If the transformation does not require fitting (e.g., taking a log), the `fit_is_empty` tag should be set to `True`.

| Method | Role | Implementation Requirement |
| :--- | :--- | :--- |
| `_fit(self, X, y=None)` | Logic to learn parameters from `X`. | Mandatory (can be empty) |
| `_transform(self, X, y=None)` | Logic to apply transformation. | Mandatory |
| `_inverse_transform(self, X, y=None)` | Logic to reverse transformation. | Optional |
| `_get_fitted_params()` | Returns a dict of learned parameters. | Optional |

**Sources:** [extension_templates/transformer.py:23-34](), [extension_templates/transformer_simple.py:28-30]()

## Data Flow and Conversion

The `BaseTransformer` uses a sophisticated boilerplate to handle input validation and conversion. This ensures that the internal `_fit` and `_transform` methods receive data in the specific format (mtype) the developer expects.

### Data Flow Diagram: Natural Language to Code Entities
This diagram illustrates how a user request for transformation flows through the system entities.

```mermaid
graph TD
    User["User Application"] -- "X (pd.DataFrame)" --> Transform["BaseTransformer.transform()"]
    Transform -- "Check Tags" --> TagSystem["_tags (X_inner_mtype)"]
    TagSystem -- "Request Conversion" --> Converter["sktime.datatypes.convert_to"]
    Converter -- "Clean Data" --> InnerTransform["BaseTransformer._transform()"]
    InnerTransform -- "Result" --> Vectorizer["VectorizedDF (if Panel/Hierarchical)"]
    Vectorizer -- "Final Output" --> User
```
**Sources:** [sktime/transformations/tests/test_base.py:51-60](), [extension_templates/transformer.py:82-87]()

## Transformer-Specific Tags

Tags define the capabilities and behavioral contracts of a transformer. They are stored in the `_tags` dictionary attribute.

### Behavioral Scitype Tags
These tags define the mapping logic of the transformer:
*   `scitype:transform-input`: The expected input scitype (e.g., `"Series"`, `"Panel"`). [extension_templates/transformer.py:106-114]()
*   `scitype:transform-output`: The scitype produced (e.g., `"Series"`, `"Primitives"`, `"Panel"`). [extension_templates/transformer.py:115-116]()
*   `scitype:instancewise`: If `True`, the transformation of one instance does not depend on others (e.g., `FourierTransform` vs `StandardScaler` fitted on a Panel). [extension_templates/transformer.py:118-121]()
*   `scitype:transform-labels`: Defines the scitype of `y` if used (e.g., `"None"`, `"Primitives"`, `"Series"`). [extension_templates/transformer.py:123-126]()

### Internal Format Tags
*   `X_inner_mtype`: The machine type the `_fit`/`_transform` methods accept (e.g., `"pd.DataFrame"`, `"numpy3D"`). [extension_templates/transformer.py:134]()
*   `y_inner_mtype`: The machine type for labels `y`. [extension_templates/transformer.py:135]()
*   `fit_is_empty`: Set to `True` if `_fit` does not do anything. [sktime/transformations/tests/test_all_transformers.py:48]()
*   `capability:inverse_transform`: Boolean indicating if `inverse_transform` is implemented. [sktime/transformations/tests/test_all_transformers.py:41]()
*   `remember_data`: If `True`, the transformer stores `X` and `y` from `fit` for later use. If `fit_is_empty` is `True` and `remember_data` is `True`, an `AssertionError` is raised during testing, as `fit_is_empty` implies no data needs to be remembered. [sktime/transformations/tests/test_all_transformers.py:49-57]()

**Sources:** [extension_templates/transformer.py:93-144](), [sktime/transformations/tests/test_all_transformers.py:39-58]()

## Vectorization and Scitype Mapping

`BaseTransformer` automatically handles higher-order data types (Panel or Hierarchical) even if the transformer is only written for individual Series. This is controlled by the interaction between the input data's scitype and the `scitype:transform-input` tag.

### Scitype Mapping Logic
The expected output scitype is determined by the `TestAllTransformers` logic:

| Input Scitype | `scitype:transform-input` | `scitype:transform-output` | Result Scitype |
| :--- | :--- | :--- | :--- |
| `Series` | `Series` | `Series` | `Series` |
| `Panel` | `Series` | `Series` | `Panel` (Vectorized) |
| `Hierarchical` | `Series` | `Series` | `Hierarchical` (Vectorized) |
| `Series` | `Series` | `Primitives` | `Table` (Feature Extraction) |
| `Panel` | `Series` | `Primitives` | `Table` (1 row per instance) |
| `Hierarchical` | `Series` | `Primitives` | `Table` (1 row per instance) |
| `Series` | `Series` | `Panel` | `Panel` |
| `Panel` | `Series` | `Panel` | `Hierarchical` |
| `Hierarchical` | `Series` | `Panel` | `Hierarchical` |
| `Panel` | `Panel` | `Series` | `Series` or `Panel` or `Hierarchical` (depending on hierarchy depth) |

**Sources:** [sktime/transformations/tests/test_all_transformers.py:59-88](), [sktime/transformations/tests/test_base.py:139-151]()

## Testing and Scenarios

The `sktime` framework uses `TestScenario` classes to validate transformer implementations against various data formats and tag combinations.

### Scenario-Based Testing Flow
```mermaid
graph LR
    Scenario["TransformerTestScenario"] -- "provides" --> Data["X, y (args)"]
    Data --> Fit["BaseTransformer.fit(X, y)"]
    Fit --> Trans["BaseTransformer.transform(X)"]
    Trans --> Check["check_is_scitype(Xt)"]
    Check -- "Compare" --> Expected["_expected_trafo_output_scitype"]
```
**Sources:** [sktime/transformations/tests/test_all_transformers.py:89-114](), [sktime/utils/_testing/scenarios_transformers.py:48-62]()

### Key Test Classes
*   `TransformerFixtureGenerator`: Generates parameterized instances of all registered transformers for testing. [sktime/transformations/tests/test_all_transformers.py:15-34]()
*   `TestAllTransformers`: Contains the standard suite of tests, including scitype validation and inverse transform equivalence. [sktime/transformations/tests/test_all_transformers.py:36-163]()
*   `TransformerFitTransformSeriesUnivariate`: A standard scenario for testing univariate series transformations. [sktime/utils/_testing/scenarios_transformers.py:171-192]()
*   `TransformerPairwiseFixtureGenerator`: Generates fixtures for pairwise transformers (e.g., distance/kernel functions). [sktime/dists_kernels/tests/test_all_dist_kernels.py:10-24]()
*   `TestAllPairwiseTransformers`: Tests for pairwise transformers on tabular data. [sktime/dists_kernels/tests/test_all_dist_kernels.py:27-49]()
*   `TransformerPairwisePanelFixtureGenerator`: Generates fixtures for pairwise panel transformers. [sktime/dists_kernels/tests/test_all_dist_kernels.py:50-67]()
*   `TestAllPanelTransformers`: Tests for pairwise panel transformers, including symmetry checks. [sktime/dists_kernels/tests/test_all_dist_kernels.py:67-111]()
*   `TransformerPairwiseTransformSymm`: Scenario for symmetric pairwise transformations. [sktime/utils/_testing/scenarios_transformers_pairwise.py:41-57]()
*   `TransformerPairwiseTransformAsymm`: Scenario for asymmetric pairwise transformations. [sktime/utils/_testing/scenarios_transformers_pairwise.py:60-79]()
*   `TransformerPairwisePanelTransformSymm`: Scenario for symmetric pairwise panel transformations. [sktime/utils/_testing/scenarios_transformers_pairwise.py:118-136]()
*   `TransformerPairwisePanelTransformAsymm`: Scenario for asymmetric pairwise panel transformations. [sktime/utils/_testing/scenarios_transformers_pairwise.py:139-157]()

**Sources:** [sktime/transformations/tests/test_all_transformers.py:15-37](), [sktime/utils/_testing/scenarios_transformers.py:171-180](), [sktime/dists_kernels/tests/test_all_dist_kernels.py:10-111](), [sktime/utils/_testing/scenarios_transformers_pairwise.py:41-157]()

---

# Page: Transformation Composition

# Transformation Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/clustering/compose/__init__.py](sktime/clustering/compose/__init__.py)
- [sktime/clustering/compose/_as_transform.py](sktime/clustering/compose/_as_transform.py)
- [sktime/clustering/compose/tests/__init__.py](sktime/clustering/compose/tests/__init__.py)
- [sktime/registry/_scitype_coercion.py](sktime/registry/_scitype_coercion.py)
- [sktime/transformations/compose/__init__.py](sktime/transformations/compose/__init__.py)
- [sktime/transformations/compose/_arithmetic.py](sktime/transformations/compose/_arithmetic.py)
- [sktime/transformations/compose/_column.py](sktime/transformations/compose/_column.py)
- [sktime/transformations/compose/_common.py](sktime/transformations/compose/_common.py)
- [sktime/transformations/compose/_featureunion.py](sktime/transformations/compose/_featureunion.py)
- [sktime/transformations/compose/_fitintransform.py](sktime/transformations/compose/_fitintransform.py)
- [sktime/transformations/compose/_grouped.py](sktime/transformations/compose/_grouped.py)
- [sktime/transformations/compose/_id.py](sktime/transformations/compose/_id.py)
- [sktime/transformations/compose/_invert.py](sktime/transformations/compose/_invert.py)
- [sktime/transformations/compose/_ixtox.py](sktime/transformations/compose/_ixtox.py)
- [sktime/transformations/compose/_logger.py](sktime/transformations/compose/_logger.py)
- [sktime/transformations/compose/_multiplex.py](sktime/transformations/compose/_multiplex.py)
- [sktime/transformations/compose/_optional.py](sktime/transformations/compose/_optional.py)
- [sktime/transformations/compose/_pipeline.py](sktime/transformations/compose/_pipeline.py)
- [sktime/transformations/compose/_transformif.py](sktime/transformations/compose/_transformif.py)
- [sktime/transformations/compose/_ytox.py](sktime/transformations/compose/_ytox.py)
- [sktime/transformations/tests/test_compose.py](sktime/transformations/tests/test_compose.py)
- [sktime/utils/singleton.py](sktime/utils/singleton.py)
- [sktime/utils/tests/test_singleton.py](sktime/utils/tests/test_singleton.py)

</details>



Transformation composition in `sktime` allows users to build complex feature engineering and data processing workflows by combining individual transformers. The framework provides high-level compositors for sequential chaining, parallel concatenation, column-specific application, and conditional execution.

## Transformer Pipelines

The `TransformerPipeline` class is the primary tool for sequential composition. It chains multiple transformers where the output of one transformer becomes the input for the next.

### Data Flow and Implementation
In a pipeline of transformers $T_1, T_2, \dots, T_n$:
*   **Fit**: The pipeline calls `T1.fit_transform(X, y)`, then passes the result to $T_2$, and so on. Each step is fitted on the output of the previous step [sktime/transformations/compose/_pipeline.py:26-29]().
*   **Transform**: Data is passed through `T[i].transform` sequentially [sktime/transformations/compose/_pipeline.py:30-33]().
*   **Inverse Transform**: The pipeline executes `T[i].inverse_transform` in reverse order [sktime/transformations/compose/_pipeline.py:34-38]().
*   **Tags**: The pipeline dynamically infers its capabilities (e.g., handling missing values) based on the components. For instance, it can handle unequal length data if the first transformer supports it [sktime/transformations/tests/test_compose.py:151-165]().

### Dunder Method Composition
`sktime` supports the multiplication operator `*` as a shortcut for pipeline creation.
*   `pipe = T1 * T2` is equivalent to `TransformerPipeline([T1, T2])` [sktime/transformations/compose/_pipeline.py:56-60]().
*   The pipeline automatically coerces `scikit-learn` transformers using the `TabularToSeriesAdaptor` [sktime/registry/_scitype_coercion.py:8-16]().

**Pipeline Structure Diagram**
```mermaid
graph LR
    subgraph "TransformerPipeline (T1 * T2)"
        X["Input X"] --> T1["T1: BaseTransformer"]
        T1 -->|"fit_transform(X)"| T2["T2: BaseTransformer"]
        T2 -->|"transform(X_intermediate)"| Out["Output X_transformed"]
    end
    Sources: [sktime/transformations/compose/_pipeline.py:14-44](), [sktime/transformations/tests/test_compose.py:38-71]()
```

## FeatureUnion

`FeatureUnion` applies multiple transformers to the **same** input data in parallel and concatenates their outputs column-wise [sktime/transformations/compose/_featureunion.py:15-20]().

### Key Behaviors
*   **Concatenation**: It combines the results into a single `pandas.DataFrame`.
*   **Column Naming**: By default, it flattens the output index using the pattern `transformername__variablename` [sktime/transformations/compose/_featureunion.py:39-41]().
*   **Dunder Method**: The addition operator `+` can be used to create a `FeatureUnion`. For example, `union = T1 + T2` [sktime/transformations/tests/test_compose.py:76-98]().

**FeatureUnion Data Flow**
```mermaid
graph TD
    X["Input X"] --> T1["T1 (Transformer)"]
    X --> T2["T2 (Transformer)"]
    T1 --> Out1["Result 1"]
    T2 --> Out2["Result 2"]
    Out1 --> Cat["Concatenate (axis=1)"]
    Out2 --> Cat
    Cat --> Final["Combined DataFrame"]

    Sources: [sktime/transformations/compose/_featureunion.py:15-43](), [sktime/transformations/tests/test_compose.py:171-192]()
```

## Column-wise Transformation

The `ColumnEnsembleTransformer` (often referred to as a column transformer) allows different transformations to be applied to specific subsets of columns in a DataFrame [sktime/transformations/compose/_column.py:22-35]().

### Implementation Details
*   **Selection**: Columns can be selected by name (string), integer index, or boolean mask [sktime/transformations/compose/_column.py:42-50]().
*   **Remainder**: The `remainder` parameter determines what happens to columns not explicitly selected. Options include `"drop"`, `"passthrough"`, or applying a specific estimator [sktime/transformations/compose/_column.py:51-61]().
*   **Feature Names**: The `feature_names_out` parameter controls how the resulting columns are named (e.g., `"flat"`, `"multiindex"`, or `"original"`) [sktime/transformations/compose/_column.py:63-72]().

**Column Selection Logic**
```mermaid
graph TD
    X["Input DataFrame"] --> Split{"Column Selector"}
    Split -->|"Col 'A'"| TA["Transformer A"]
    Split -->|"Col 'B'"| TB["Transformer B"]
    Split -->|"Others"| R["Remainder (Drop/Pass)"]
    TA --> Join["Concatenator"]
    TB --> Join
    R --> Join
    Join --> Out["Final DataFrame"]

    Sources: [sktime/transformations/compose/_column.py:22-61]()
```

## Specialized Compositors

| Class | Purpose | Key Functionality |
| :--- | :--- | :--- |
| `MultiplexTransformer` | Model Selection | Wraps multiple transformers and uses `selected_transformer` to switch between them during tuning [sktime/transformations/compose/_multiplex.py:17](). |
| `TransformIf` | Conditional Logic | Fits an `if_estimator` and evaluates a condition on its fitted parameters to decide which transformer to execute [sktime/transformations/compose/_transformif.py:16-36](). |
| `YtoX` | Endogenous to Exogenous | Replaces or adds the target `y` into the feature set `X` [sktime/transformations/compose/_ytox.py:11-17](). |
| `IxToX` | Index to Features | Converts the time index or hierarchy levels into features in `X` [sktime/transformations/compose/_ixtox.py:14-24](). |
| `OptionalPassthrough` | Conditional Inclusion | Wraps a transformer and allows tuning whether to apply it or pass through the data unchanged via the `passthrough` parameter [sktime/transformations/compose/_optional.py:15-20](). |

### Multiplexing and Tuning
The `MultiplexTransformer` is specifically designed for use with `ForecastingGridSearchCV`. It allows the search process to iterate over different transformation strategies as if they were hyperparameters [sktime/transformations/tests/test_multiplexer.py:81-110](). It also supports the pipe `|` dunder for quick construction: `T1 | T2` [sktime/transformations/tests/test_multiplexer.py:125-133]().

### Conditional Execution
`TransformIf` is used for workflows like "deseasonalize only if a seasonality test is positive". It fits the `if_estimator`, checks a parameter (e.g., `sp != 1`), and then routes the data through either `then_trafo` or `else_trafo` [sktime/transformations/compose/_transformif.py:43-60]().

### YtoX and IxToX
`YtoX` is a transformer that takes the endogenous series `y` and makes it available as exogenous features `X`. This is useful for scenarios where `X` is derived from `y`, such as creating lagged versions of `y` to be used as predictors [sktime/transformations/compose/_ytox.py:11-17]().

`IxToX` transforms the time index or hierarchy levels of the input data into new features in `X`. This can be used to extract temporal features (e.g., year, month, day of week) or hierarchical identifiers directly from the index [sktime/transformations/compose/_ixtox.py:14-24]().

**YtoX and IxToX Data Flow**
```mermaid
graph LR
    subgraph "YtoX"
        Y_in["Input Y"] --> YtoX_T["YtoX Transformer"]
        X_in_opt["Optional Input X"] --> YtoX_T
        YtoX_T --> X_out_y["Output X (from Y)"]
    end

    subgraph "IxToX"
        X_in_ix["Input X (with index)"] --> IxToX_T["IxToX Transformer"]
        IxToX_T --> X_out_ix["Output X (from Index)"]
    end

    Sources: [sktime/transformations/compose/_ytox.py:11-17](), [sktime/transformations/compose/_ixtox.py:14-24]()
```

Sources: [sktime/transformations/compose/_multiplex.py:17](), [sktime/transformations/compose/_transformif.py:16-86](), [sktime/transformations/compose/_ytox.py:11-23](), [sktime/transformations/compose/_ixtox.py:14-36](), [sktime/transformations/compose/_optional.py:15-20]()

---

# Page: Hierarchical and Panel Transformations

# Hierarchical and Panel Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/utils.rst](docs/source/api_reference/utils.rst)
- [docs/source/related_software.rst](docs/source/related_software.rst)
- [examples/01b_forecasting_proba.ipynb](examples/01b_forecasting_proba.ipynb)
- [sktime/datatypes/_adapter/gluonts.py](sktime/datatypes/_adapter/gluonts.py)
- [sktime/datatypes/_adapter/tests/test_gluonts.py](sktime/datatypes/_adapter/tests/test_gluonts.py)
- [sktime/forecasting/compose/_grouped.py](sktime/forecasting/compose/_grouped.py)
- [sktime/forecasting/compose/_hierarchy_ensemble.py](sktime/forecasting/compose/_hierarchy_ensemble.py)
- [sktime/forecasting/compose/_transform_select_forecaster.py](sktime/forecasting/compose/_transform_select_forecaster.py)
- [sktime/forecasting/compose/tests/test_hierarchy_ensemble.py](sktime/forecasting/compose/tests/test_hierarchy_ensemble.py)
- [sktime/forecasting/online_learning/tests/test_online_learning.py](sktime/forecasting/online_learning/tests/test_online_learning.py)
- [sktime/forecasting/reconcile.py](sktime/forecasting/reconcile.py)
- [sktime/forecasting/tests/test_interval_wrappers.py](sktime/forecasting/tests/test_interval_wrappers.py)
- [sktime/forecasting/tests/test_reconcile.py](sktime/forecasting/tests/test_reconcile.py)
- [sktime/pipeline/__init__.py](sktime/pipeline/__init__.py)
- [sktime/pipeline/_make_pipeline.py](sktime/pipeline/_make_pipeline.py)
- [sktime/pipeline/_sklearn_to_sktime.py](sktime/pipeline/_sklearn_to_sktime.py)
- [sktime/transformations/hierarchical/aggregate.py](sktime/transformations/hierarchical/aggregate.py)
- [sktime/transformations/hierarchical/tests/test_aggregate.py](sktime/transformations/hierarchical/tests/test_aggregate.py)
- [sktime/transformations/tests/test_optionalpassthrough.py](sktime/transformations/tests/test_optionalpassthrough.py)
- [sktime/utils/_testing/hierarchical.py](sktime/utils/_testing/hierarchical.py)
- [sktime/utils/plotting.py](sktime/utils/plotting.py)
- [sktime/utils/tests/test_plotting.py](sktime/utils/tests/test_plotting.py)

</details>



This page documents the specialized transformations in `sktime` designed for hierarchical and panel data structures. These transformations handle operations that span across multiple time series instances or hierarchy levels, including data aggregation, reconciliation of forecasts, and structural modifications of multi-indexed data.

## Overview of Hierarchical Data in sktime

In `sktime`, hierarchical and panel data are represented using multi-indexed `pandas` objects (Series or DataFrames).
- **Panel Data**: Typically has two index levels: `[instance, time]`.
- **Hierarchical Data**: Has three or more index levels: `[level_0, level_1, ..., time]`.

Transformations in this category are defined to respect these structures, either by operating on each individual series (vectorization) or by performing computations across the hierarchy (e.g., summing children to parents).

Sources: `[sktime/transformations/hierarchical/aggregate.py:15-21]()`, `[sktime/forecasting/reconcile.py:15-24]()`.

## The Aggregator

The `Aggregator` class is a fundamental transformer used to generate aggregate levels from the "bottom" (most granular) level of a hierarchy. It adds rows to the data representing sums of lower-level nodes, identified by a special `__total` tag in the index.

### Key Implementation Details
- **Logic**: It traverses the multi-index from top to bottom, grouping by higher levels and the time index to calculate sums `[sktime/transformations/hierarchical/aggregate.py:129-153]()`.
- **Tags**: It uses `__total` as a reserved keyword to indicate an aggregated node in a specific hierarchy level `[sktime/transformations/hierarchical/aggregate.py:18-21]()`.
- **Inverse Transform**: It can remove aggregate levels to return data to its original "bottom-only" state `[sktime/transformations/hierarchical/aggregate.py:174-203]()`.

### Data Flow: Aggregation Process
The following diagram illustrates how `Aggregator` transforms a bottom-level multi-indexed DataFrame into a full hierarchy.

**Aggregator Data Flow**
```mermaid
graph TD
    A["Input: Bottom-Level DataFrame (pd.MultiIndex)"] --> B["Aggregator.transform()"]
    B --> C["Group by Hierarchy Levels"]
    C --> D["Sum across children for each level"]
    D --> E["Insert '__total' index labels"]
    E --> F["Concatenate Original + Aggregate Rows"]
    F --> G["Output: Full Hierarchical DataFrame"]
```
Sources: `[sktime/transformations/hierarchical/aggregate.py:15-53]()`, `[sktime/transformations/hierarchical/aggregate.py:99-172]()`.

## Hierarchical Reconciliation

Reconciliation is the process of adjusting forecasts across a hierarchy so they are "coherent" (i.e., the sum of child forecasts equals the parent forecast). This is primarily implemented in `ReconcilerForecaster`.

### ReconcilerForecaster
This class wraps a base forecaster and applies a reconciliation algorithm to its outputs.

| Method | Description | Implementation Class |
| :--- | :--- | :--- |
| `bu` | Bottom-up: Sums bottom-level forecasts to get totals. | `BottomUpReconciler` |
| `ols` | Ordinary Least Squares: Optimal combination of all levels. | `OptimalReconciler` |
| `mint_shrink` | MinT with Shrinkage: Uses covariance of residuals. | `OptimalReconciler` |
| `td_fcst` | Top-down: Disaggregates top-level forecast based on forecast proportions. | `TopdownReconciler` |

Sources: `[sktime/forecasting/reconcile.py:32-43]()`, `[sktime/forecasting/reconcile.py:140-152]()`.

### Reconciliation Logic Mapping
The following diagram bridges the high-level reconciliation concept to the internal class structures.

**Entity Mapping: Reconciliation Framework**
```mermaid
graph LR
    subgraph "Natural Language Space"
        R["Reconciliation Strategy"]
        BF["Base Forecasts"]
    end

    subgraph "Code Entity Space"
        RF["ReconcilerForecaster"]
        BUR["BottomUpReconciler"]
        OR["OptimalReconciler"]
        TDR["TopdownReconciler"]
        TAG["Aggregator"]
    end

    R --> RF
    RF --> BUR
    RF --> OR
    RF --> TDR
    BF --> TAG
```
Sources: `[sktime/forecasting/reconcile.py:15-83]()`, `[sktime/forecasting/reconcile.py:118-152]()`.

## Grouped Transformers

`sktime` provides forecasters that apply different strategies based on groups within hierarchical or panel data. These are not strictly "transformers" in the `BaseTransformer` sense, but they transform the forecasting process by grouping data.

### ForecastByLevel
The `ForecastByLevel` compositor applies clones of a base forecaster to different levels of aggregation or individual time series instances.
- **`groupby` parameter**: Controls how data is grouped:
    - `"local"`: Fits a forecaster per time series instance (lowest level).
    - `"global"`: Fits one forecaster on pooled data, ignoring hierarchy.
    - `"panel"`: Fits a forecaster per panel (second lowest non-time level).
- **Dynamic Tags**: Adjusts `y_inner_mtype` and `X_inner_mtype` tags based on the `groupby` strategy to ensure correct data handling for the inner forecaster `[sktime/forecasting/compose/_grouped.py:97-117]()`.

**ForecastByLevel Data Flow**
```mermaid
graph TD
    A[Input Hierarchical/Panel Data] --> FB[ForecastByLevel.fit()]
    FB -->|groupby="local"| C1[Split into individual series]
    FB -->|groupby="panel"| C2[Split into panels]
    FB -->|groupby="global"| C3[Pool all data]

    C1 --> D1[Clone Forecaster 1.fit()]
    C2 --> D2[Clone Forecaster 2.fit()]
    C3 --> D3[Clone Forecaster 3.fit()]

    D1 --> E1[Fitted Forecaster 1]
    D2 --> E2[Fitted Forecaster 2]
    D3 --> E3[Fitted Forecaster 3]

    E1 & E2 & E3 --> FP[ForecastByLevel.predict()]
    FP --> F[Concatenate Predictions]
    F --> G[Output Predictions]
```
Sources: `[sktime/forecasting/compose/_grouped.py:16-59]()`, `[sktime/forecasting/compose/_grouped.py:89-117]()`.

### GroupbyCategoryForecaster
This compositor allows selecting a forecaster based on a category derived from a series-to-primitives transformer. It's useful for applying different forecasting strategies to time series exhibiting different characteristics (e.g., smooth, erratic, intermittent).
- **`transformer`**: A `sktime` transformer that generates a categorical value for each series `[sktime/forecasting/compose/_grouped.py:160-162]()`.
- **`forecasters`**: A dictionary mapping categories to specific forecaster instances `[sktime/forecasting/compose/_grouped.py:160-162]()`.
- **Pooling**: Unlike `TransformSelectForecaster`, `GroupbyCategoryForecaster` passes *all* time series of a given category to the forecaster, enabling global models per category `[sktime/forecasting/compose/_grouped.py:160-162]()`.

Sources: `[sktime/forecasting/compose/_grouped.py:157-173]()`.

### HierarchyEnsembleForecaster
The `HierarchyEnsembleForecaster` allows applying different univariate forecasters to different levels of aggregation or specific hierarchical nodes.
- **`forecasters` parameter**: A list of tuples `(name, estimator, level/node)` specifying which forecaster to use for which level or node `[sktime/forecasting/compose/_hierarchy_ensemble.py:39-46]()`.
- **`by` parameter**: Determines whether forecasters are applied `"node"` or `"level"` `[sktime/forecasting/compose/_hierarchy_ensemble.py:47-52]()`.
- **`default` parameter**: An optional forecaster to apply to levels/nodes not explicitly mentioned `[sktime/forecasting/compose/_hierarchy_ensemble.py:54-56]()`.

Sources: `[sktime/forecasting/compose/_hierarchy_ensemble.py:17-56]()`.

## Probabilistic and Conformal Transformations

For hierarchical and panel data, `sktime` provides wrappers that add probabilistic capabilities (intervals and quantiles) to point forecasters.

### ConformalIntervals
Implements empirical and conformal prediction intervals by analyzing absolute residuals on a sliding window of the training set `[sktime/forecasting/conformal.py:23-44]()`.
- **Methods**: Supports `empirical`, `conformal`, and `conformal_bonferroni` `[sktime/forecasting/conformal.py:141-146]()`.
- **Data Flow**: During `fit`, it calculates a `residuals_matrix` by performing internal cross-validation on the training series `[sktime/forecasting/conformal.py:23-44]()`.

### EnbPIForecaster
The Ensemble Bootstrap Prediction Interval (EnbPI) forecaster uses bootstrapping to generate multiple versions of the time series, fits a forecaster to each, and aggregates results to form intervals `[sktime/forecasting/enbpi.py:18-58]()`.

**EnbPI Execution Flow**
```mermaid
sequenceDiagram
    participant E as EnbPIForecaster
    participant B as BootstrapTransformer
    participant F as BaseForecaster
    participant A as EnbPI Algorithm

    E->>B: transform(y)
    B-->>E: Bootstrap Samples + Indices
    loop For each sample
        E->>F: fit(sample)
        E->>F: predict()
    end
    E->>A: Aggregate Predictions + Residuals
    A-->>E: Point Forecast + Intervals
```
Sources: `[sktime/forecasting/enbpi.py:18-58]()`, `[sktime/forecasting/enbpi.py:130-170]()`.

## Utility and Support Functions

### Data Generation
The library provides utilities in `sktime/utils/_testing/hierarchical.py` to create mock data for testing hierarchical transformations:
- `_make_hierarchical`: Generates a multi-indexed DataFrame with configurable levels and timepoints `[sktime/utils/_testing/hierarchical.py:17-27]()`.
- `_bottom_hier_datagen`: Specifically creates bottom-level series using airline dataset patterns to test aggregation and reconciliation `[sktime/utils/_testing/hierarchical.py:100-137]()`.

### GluonTS Adapter
For interoperability with deep learning frameworks, `sktime` includes adapters to convert hierarchical `pandas` structures to GluonTS `ListDataset` formats.
- `convert_pandas_to_listDataset`: Iterates through levels (instances) and packages them into the dictionary format required by GluonTS `[sktime/datatypes/_adapter/gluonts.py:4-41]()`.

Sources: `[sktime/utils/_testing/hierarchical.py:1-137]()`, `[sktime/datatypes/_adapter/gluonts.py:4-107]()`.

---

# Page: Feature Extraction and Bootstrap Transformers

# Feature Extraction and Bootstrap Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/classification/early_classification/_teaser.py](sktime/classification/early_classification/_teaser.py)
- [sktime/classification/hybrid/_hivecote_v1.py](sktime/classification/hybrid/_hivecote_v1.py)
- [sktime/classification/hybrid/_hivecote_v2.py](sktime/classification/hybrid/_hivecote_v2.py)
- [sktime/classification/interval_based/_cif.py](sktime/classification/interval_based/_cif.py)
- [sktime/classification/interval_based/_drcif.py](sktime/classification/interval_based/_drcif.py)
- [sktime/classification/interval_based/_rise.py](sktime/classification/interval_based/_rise.py)
- [sktime/classification/interval_based/_stsf.py](sktime/classification/interval_based/_stsf.py)
- [sktime/classification/kernel_based/_arsenal.py](sktime/classification/kernel_based/_arsenal.py)
- [sktime/classification/kernel_based/_rocket_classifier.py](sktime/classification/kernel_based/_rocket_classifier.py)
- [sktime/classification/sklearn/_continuous_interval_tree.py](sktime/classification/sklearn/_continuous_interval_tree.py)
- [sktime/classification/sklearn/_rotation_forest.py](sktime/classification/sklearn/_rotation_forest.py)
- [sktime/classification/sklearn/tests/test_all_classifiers.py](sktime/classification/sklearn/tests/test_all_classifiers.py)
- [sktime/classification/sklearn/tests/test_continuous_interval_tree.py](sktime/classification/sklearn/tests/test_continuous_interval_tree.py)
- [sktime/classification/sklearn/tests/test_rotation_forest.py](sktime/classification/sklearn/tests/test_rotation_forest.py)
- [sktime/datasets/forecasting/m5_competition.py](sktime/datasets/forecasting/m5_competition.py)
- [sktime/forecasting/arps_dca.py](sktime/forecasting/arps_dca.py)
- [sktime/forecasting/tests/test_arps_dca.py](sktime/forecasting/tests/test_arps_dca.py)
- [sktime/forecasting/trend/_util.py](sktime/forecasting/trend/_util.py)
- [sktime/forecasting/trend/tests/test_trend.py](sktime/forecasting/trend/tests/test_trend.py)
- [sktime/transformations/bkfilter.py](sktime/transformations/bkfilter.py)
- [sktime/transformations/bootstrap/__init__.py](sktime/transformations/bootstrap/__init__.py)
- [sktime/transformations/bootstrap/_mbb.py](sktime/transformations/bootstrap/_mbb.py)
- [sktime/transformations/bootstrap/_repeat.py](sktime/transformations/bootstrap/_repeat.py)
- [sktime/transformations/bootstrap/_splitterboot.py](sktime/transformations/bootstrap/_splitterboot.py)
- [sktime/transformations/bootstrap/tests/__init__.py](sktime/transformations/bootstrap/tests/__init__.py)
- [sktime/transformations/bootstrap/tests/test_mbb.py](sktime/transformations/bootstrap/tests/test_mbb.py)
- [sktime/transformations/clear_sky.py](sktime/transformations/clear_sky.py)
- [sktime/transformations/dummies.py](sktime/transformations/dummies.py)
- [sktime/transformations/fourier.py](sktime/transformations/fourier.py)
- [sktime/transformations/summarize/_extract.py](sktime/transformations/summarize/_extract.py)
- [sktime/transformations/tests/test_dummies.py](sktime/transformations/tests/test_dummies.py)
- [sktime/transformations/tests/test_fourier.py](sktime/transformations/tests/test_fourier.py)

</details>



This page documents various feature extraction transformers and bootstrap transformers available in `sktime`. Feature extraction transformers convert time series data into a feature representation, often for use with standard machine learning algorithms. Bootstrap transformers generate synthetic time series data based on statistical properties of the input series, useful for tasks like generating prediction intervals or data augmentation.

## Feature Extraction Transformers

`sktime` provides several feature extraction transformers, including ROCKET-based, shapelet-based, signature-based, summarization (tsfresh), and dictionary-based (SFA) methods.

### ROCKET Transformers

ROCKET (RandOm Convolutional KErnel Transform) is a highly efficient and accurate feature extractor for time series classification. It applies a large number of random convolutional kernels to the input time series and extracts two features (positive and proportion of positive values) from each kernel's output. The transformed features can then be used with a linear classifier like `RidgeClassifierCV`.

The `RocketClassifier` [sktime/classification/kernel_based/_rocket_classifier.py:24-114]() is a pipeline classifier that internally uses a ROCKET transformer and a `RidgeClassifierCV` estimator.

#### ROCKET Variants

`sktime` implements several ROCKET variants:

*   **`Rocket`**: The original ROCKET transformer [sktime/transformations/rocket.py]().
*   **`MiniRocket`**: A faster variant of ROCKET with a fixed set of kernels [sktime/transformations/rocket.py]().
*   **`MultiRocket`**: An extension of MiniRocket for multivariate time series [sktime/transformations/rocket.py]().
*   **`MiniRocketMultivariate`**: A multivariate version of MiniRocket [sktime/transformations/rocket.py]().
*   **`MultiRocketMultivariate`**: A multivariate version of MultiRocket [sktime/transformations/rocket.py]().

The `RocketClassifier` [sktime/classification/kernel_based/_rocket_classifier.py:24-114]() allows selection of the ROCKET variant via the `rocket_transform` parameter [sktime/classification/kernel_based/_rocket_classifier.py:56-57]().

#### `RocketClassifier` Implementation Details

The `RocketClassifier` [sktime/classification/kernel_based/_rocket_classifier.py:24-114]() is a delegated classifier, meaning it constructs an internal `ClassifierPipeline` [sktime/classification/kernel_based/_rocket_classifier.py:79]() during `_fit` [sktime/classification/kernel_based/_rocket_classifier.py:190-265](). This pipeline typically consists of a ROCKET transformer, a `StandardScaler` (with `with_mean=False`), and a `RidgeClassifierCV`.

**Diagram: RocketClassifier Internal Structure**
```mermaid
graph TD
    A[RocketClassifier] --> B{_fit(X, y)}
    B --> C{Determine Rocket Transformer Type}
    C -- "rocket_transform='rocket'" --> D[Rocket()]
    C -- "rocket_transform='minirocket'" --> E[MiniRocket() or MiniRocketMultivariate()]
    C -- "rocket_transform='multirocket'" --> F[MultiRocket() or MultiRocketMultivariate()]
    D --> G[make_pipeline()]
    E --> G
    F --> G
    G --> H[StandardScaler(with_mean=False)]
    H --> I[RidgeClassifierCV(alphas)]
    I --> J[self.estimator_]
    J --> K{predict(X)}
    J --> L{predict_proba(X)}
```
Sources:
- [sktime/classification/kernel_based/_rocket_classifier.py:24-114]()
- [sktime/classification/kernel_based/_rocket_classifier.py:190-265]()

### Shapelet Transform

Shapelet transforms extract "shapelets" – short, discriminative subsequences – from time series data. These shapelets act as features, and their distances to the input series are used for classification or other tasks.

The `ShapeletTransformClassifier` [sktime/classification/shapelet_based/_stc.py]() (not fully shown in provided code, but referenced) is a classifier that uses shapelet transforms.

### Signature-based Transformers

Signature-based transformers leverage the mathematical concept of "signatures" of paths, which are infinite sequences of iterated integrals. These signatures provide a comprehensive and robust representation of time series data, capturing sequential and multi-dimensional interactions.

`sktime` includes `SignatureTransformer` [sktime/transformations/series/signature.py]() for this purpose.

### Summarize / TSFresh Transformers

These transformers extract a large number of statistical features from time series.

*   **`RandomIntervalFeatureExtractor`**: This transformer [sktime/transformations/summarize/_extract.py:201-548]() segments time series into random intervals and then extracts user-defined features (e.g., mean, median, std) from each interval.
    *   `n_intervals`: Controls the number of intervals, can be 'sqrt', 'log', 'random', or an integer/float [sktime/transformations/summarize/_extract.py:207-208]().
    *   `features`: A list of callable functions to apply as features [sktime/transformations/summarize/_extract.py:210]().
    *   `RandomIntervalFeatureExtractor`'s `_transform` method [sktime/transformations/summarize/_extract.py:260-309]() iterates through each series, generates random intervals, and applies the specified feature functions.

*   **`Catch22`**: This transformer [sktime/transformations/catch22.py]() extracts 22 time series features from the `catch22` library. These features are designed to be highly discriminative and cover various aspects of time series dynamics.
    *   Used in classifiers like `CanonicalIntervalForest` [sktime/classification/interval_based/_cif.py:21]() and `DrCIF` [sktime/classification/interval_based/_drcif.py:23]().

*   **`TSFreshFeatureExtractor`**: This transformer [sktime/transformations/series/tsfresh.py]() wraps the `tsfresh` library, allowing extraction of a vast array of features from time series data.

### Dictionary-based Transformers (SFA)

Dictionary-based methods transform time series into a sequence of discrete symbols, effectively creating a "word" representation. This allows the application of text-mining techniques to time series.

*   **`SFA` (Symbolic Fourier Approximation)**: This transformer [sktime/transformations/series/sfa.py]() transforms time series into a symbolic representation using a Discrete Fourier Transform (DFT) and then quantizing the coefficients.
    *   Used as a core component in dictionary-based classifiers like BOSS, cBOSS, TDE, and MUSE.

### Other Feature Extractors

*   **`DerivativeSlopeTransformer`**: Computes the derivative (slope) of a time series using `numpy.gradient` [sktime/transformations/summarize/_extract.py:123-181](). It supports multivariate data, calculating the derivative independently for each column [sktime/transformations/summarize/_extract.py:157-167]().
    *   The `_transform` method [sktime/transformations/summarize/_extract.py:183-186]() uses `np.gradient(X, axis=0)` to compute the derivative.

*   **`PlateauFinder`**: Identifies segments of a specified `value` (e.g., `np.nan`, `np.inf`) within a time series and returns their starting indices and lengths [sktime/transformations/summarize/_extract.py:16-52]().
    *   The `_transform` method [sktime/transformations/summarize/_extract.py:62-121]() iterates through series, identifies transitions of the target value, and calculates segment starts and lengths.

## Bootstrap Transformers

Bootstrap transformers generate synthetic time series data by resampling from the original series, preserving certain statistical properties. This is useful for estimating uncertainty, generating prediction intervals, or augmenting datasets.

### Moving Block Bootstrap (MBB)

The `MovingBlockBootstrapTransformer` [sktime/transformations/bootstrap/_mbb.py:15-143]() applies the Moving Block Bootstrapping (MBB) method to create a panel of synthetic time series. MBB resamples blocks of observations from the original series to generate new series that retain the autocorrelation structure.

**Diagram: STLBootstrapTransformer Data Flow**
```mermaid
graph TD
    A[Input Time Series X] --> B{BoxCoxTransformer}
    B --> C[Variance Stabilized Series]
    C --> D{STL Decomposition}
    D --> E[Seasonal Component]
    D --> F[Trend Component]
    D --> G[Residuals Component]
    G --> H{Moving Block Bootstrapping (MBB)}
    H --> I[Synthetic Residuals Series (n_series)]
    I --> J{Add to Seasonal + Trend}
    J --> K{Inverse Box-Cox Transform}
    K --> L[Panel of Synthetic Time Series]
    L --> M[Output: MultiIndex DataFrame]

    subgraph STLBootstrapTransformer
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
        L
    end
```
Sources:
- [sktime/transformations/bootstrap/_mbb.py:15-143]()

#### `STLBootstrapTransformer`

The `STLBootstrapTransformer` [sktime/transformations/bootstrap/_mbb.py:15-143]() is a specialized bootstrap transformer that combines Box-Cox transformation, STL decomposition, and MBB.

1.  **Box-Cox Transformation**: The input time series is first transformed using a `BoxCoxTransformer` [sktime/transformations/bootstrap/_mbb.py:20]() to stabilize variance [sktime/transformations/bootstrap/_mbb.py:22-23]().
2.  **STL Decomposition**: The transformed series is then decomposed into seasonal, trend, and residual components using `statsmodels.tsa.api.STL` [sktime/transformations/bootstrap/_mbb.py:24-25]().
3.  **Moving Block Bootstrapping**: Blocks are sampled from the residuals using MBB to create synthetic residuals [sktime/transformations/bootstrap/_mbb.py:26-28]().
4.  **Recomposition and Inverse Transform**: These bootstrapped residuals are added back to the seasonal and trend components, and an inverse Box-Cox transform is applied to generate the final panel of synthetic time series [sktime/transformations/bootstrap/_mbb.py:29-31]().

The output is a multi-index `pd.DataFrame` with `series_id` and `time_index` [sktime/transformations/bootstrap/_mbb.py:33-35]().

Parameters for `STLBootstrapTransformer` include:
*   `n_series`: Number of bootstrapped series to generate [sktime/transformations/bootstrap/_mbb.py:40]().
*   `sp`: Seasonal periodicity [sktime/transformations/bootstrap/_mbb.py:42]().
*   `block_length`: Length of blocks for MBB [sktime/transformations/bootstrap/_mbb.py:46]().
*   `sampling_replacement`: Whether MBB samples with replacement [sktime/transformations/bootstrap/_mbb.py:49]().
*   `lambda_bounds`, `lambda_method`: Parameters for the internal `BoxCoxTransformer` [sktime/transformations/bootstrap/_mbb.py:55-61]().
*   `seasonal`, `trend`, `low_pass`, `seasonal_deg`, `trend_deg`, `low_pass_deg`, `robust`, `seasonal_jump`, `trend_jump`, `low_pass_jump`, `inner_iter`, `outer_iter`: Parameters for the internal `statsmodels.tsa.seasonal.STL` decomposition [sktime/transformations/bootstrap/_mbb.py:64-117]().

### `tsbootstrap`

The `tsbootstrap` module [sktime/transformations/bootstrap/_splitterboot.py]() provides a flexible framework for time series bootstrapping, allowing various resampling strategies based on time series splitters.

### `RepeatSeriesTransformer`

The `RepeatSeriesTransformer` [sktime/transformations/bootstrap/_repeat.py]() simply repeats the input time series a specified number of times, creating a panel of identical series. This can be useful for simple data augmentation or testing.

Sources:
- [sktime/transformations/bootstrap/_mbb.py:15-143]()
- [sktime/transformations/bootstrap/_splitterboot.py]()
- [sktime/transformations/bootstrap/_repeat.py]()

---

# Page: Data Handling

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/datatypes/__init__.py](sktime/datatypes/__init__.py)
- [sktime/datatypes/_check.py](sktime/datatypes/_check.py)
- [sktime/datatypes/_convert.py](sktime/datatypes/_convert.py)
- [sktime/datatypes/_examples.py](sktime/datatypes/_examples.py)
- [sktime/datatypes/_registry.py](sktime/datatypes/_registry.py)
- [sktime/datatypes/tests/test_check.py](sktime/datatypes/tests/test_check.py)
- [sktime/datatypes/tests/test_convert.py](sktime/datatypes/tests/test_convert.py)
- [sktime/datatypes/tests/test_lookup.py](sktime/datatypes/tests/test_lookup.py)
- [sktime/datatypes/tests/test_vectorize.py](sktime/datatypes/tests/test_vectorize.py)

</details>



Data handling in sktime provides a unified abstraction layer for working with different time series data formats and structures. This system enables sktime estimators to accept multiple input formats (pandas DataFrames, numpy arrays, dask, polars, etc.) while internally operating on consistent representations. The data handling system comprises type checking, validation, conversion, and vectorization utilities that allow seamless interoperability between different data representations and enable broadcasting Series-level operations to Panel and Hierarchical data structures.

For detailed information on type checking and conversion functions, see [Type Checking and Conversion](#6.1). For vectorization of operations over collections of time series, see [Vectorization](#6.2). For dataset loading utilities, see [Dataset Loading and I/O](#6.3).

## Core Concepts: Scitypes and Mtypes

sktime distinguishes between **scitypes** (scientific types) and **mtypes** (machine types). Scitypes represent abstract data structures (Series, Panel, Hierarchical, Table), while mtypes represent concrete in-memory formats (pd.DataFrame, numpy3D, pd-multiindex, etc.).

**Scitypes:**
- `Series`: A single univariate or multivariate time series [sktime/datatypes/_series/_check.py:57-81]()
- `Panel`: A collection of time series (all with the same variables) [sktime/datatypes/_panel/_check.py:84-117]()
- `Hierarchical`: A nested collection of time series with hierarchical structure.
- `Table`: Tabular data without time dimension [sktime/datatypes/_table/_check.py:47-75]()

**Example mtypes for Panel scitype:**
- `df-list`: List of pandas DataFrames [sktime/datatypes/_panel/_check.py:87-117]()
- `numpy3D`: 3D numpy array (instances × variables × timepoints) [sktime/datatypes/_panel/_examples.py:57-69]()
- `pd-multiindex`: pandas DataFrame with MultiIndex (instance, timepoint) [sktime/datatypes/_panel/_examples.py:100-117]()
- `nested_univ`: pandas DataFrame with Series in cells [sktime/datatypes/_panel/_examples.py:119-142]()

Sources: [sktime/datatypes/_registry.py:1-50](), [sktime/datatypes/_check.py:1-37](), [sktime/datatypes/_panel/_check.py:84-152]()

## Data Type System Architecture

```mermaid
graph TB
    subgraph "User Input"
        INPUT["Various Formats<br/>pd.DataFrame, numpy, dask, polars"]
    end
    
    subgraph "Type Inference Layer"
        MTYPE["mtype()<br/>Infer concrete type"]
        SCITYPE["scitype()<br/>Infer abstract type"]
        CHECK_MTYPE["check_is_mtype()<br/>Validate format"]
        CHECK_SCITYPE["check_is_scitype()<br/>Validate scitype"]
    end
    
    subgraph "Conversion Layer"
        CONVERT["convert()<br/>from_type → to_type"]
        CONVERT_TO["convert_to()<br/>Auto-infer from_type"]
        CONVERT_DICT["convert_dict registry<br/>Conversion functions"]
    end
    
    subgraph "Validation Layer"
        CHECK_DICT["check_dict registry<br/>Validation functions"]
        METADATA["Metadata extraction<br/>is_univariate, n_instances, etc."]
    end
    
    subgraph "Vectorization Layer"
        VECDF["VectorizedDF<br/>Iterate Panel/Hierarchical"]
        VECITER["__iter__()<br/>Yield Series/Panel"]
        VECRECON["reconstruct()<br/>Rebuild collection"]
    end
    
    subgraph "Estimator Usage"
        ESTIMATOR["BaseEstimator<br/>_check_X, _convert_X"]
        FIT["fit() / predict()"]
    end
    
    INPUT --> MTYPE
    INPUT --> CHECK_MTYPE
    MTYPE --> CONVERT
    CHECK_MTYPE --> METADATA
    SCITYPE --> CHECK_SCITYPE
    
    CONVERT --> CONVERT_DICT
    CONVERT_TO --> MTYPE
    CONVERT_TO --> CONVERT_DICT
    
    CHECK_MTYPE --> CHECK_DICT
    CHECK_DICT --> METADATA
    
    CONVERT --> VECDF
    VECDF --> VECITER
    VECITER --> FIT
    VECRECON --> ESTIMATOR
    
    ESTIMATOR --> MTYPE
    ESTIMATOR --> CONVERT_TO
    ESTIMATOR --> VECDF
```

Sources: [sktime/datatypes/_check.py:1-80](), [sktime/datatypes/_convert.py:1-90](), [sktime/datatypes/_vectorize.py:1-109]()

## Type Checking and Validation System

The type checking system validates data against mtype specifications and extracts metadata. The core functions are implemented in `sktime.datatypes._check`:

**Key Functions:**
- `check_is_mtype(obj, mtype, scitype)` - Validates object against mtype specification [sktime/datatypes/_check.py:122-130]()
- `mtype(obj, as_scitype)` - Infers the mtype of an object [sktime/datatypes/_check.py:14-16]()
- `check_raise(obj, mtype)` - Validates or raises TypeError with detailed message [sktime/datatypes/_check.py:10-12]()

**Metadata Returned:**
- `is_univariate` - Whether data has single variable [sktime/datatypes/_series/_check.py:30-31]()
- `is_equally_spaced` - Whether time index is equally spaced [sktime/datatypes/_series/_check.py:31-32]()
- `is_equal_length` - Whether all series have same length (Panel/Hierarchical) [sktime/datatypes/_panel/_check.py:32-33]()
- `n_instances` - Number of instances (Panel/Hierarchical/Table) [sktime/datatypes/_table/_check.py:32-33]()
- `n_features` - Number of variables [sktime/datatypes/_series/_check.py:34-35]()
- `has_nans` - Whether data contains missing values [sktime/datatypes/_series/_check.py:33-34]()

Sources: [sktime/datatypes/_check.py:122-300](), [sktime/datatypes/_panel/_check.py:1-39](), [sktime/datatypes/_series/_check.py:1-36]()

## Check Registry and Validation

```mermaid
graph LR
    subgraph "Registry Generation"
        CLASSES["Mtype Classes<br/>SeriesPdDataFrame<br/>PanelDfList<br/>TablePdDataFrame"]
        GENERATE["generate_check_dict()<br/>Build registry"]
        CHECK_DICT["check_dict<br/>{(mtype, scitype): checker}"]
    end
    
    subgraph "Check Execution"
        REQUEST["check_is_mtype(obj, 'pd-multiindex', 'Panel')"]
        LOOKUP["Lookup in check_dict"]
        CHECKER["PanelPdMultiIndex._check()"]
        VALIDATE["Validate structure<br/>MultiIndex levels<br/>Column uniqueness<br/>Index monotonicity"]
        METADATA_OUT["Return (valid, msg, metadata)"]
    end
    
    CLASSES --> GENERATE
    GENERATE --> CHECK_DICT
    REQUEST --> LOOKUP
    LOOKUP --> CHECK_DICT
    CHECK_DICT --> CHECKER
    CHECKER --> VALIDATE
    VALIDATE --> METADATA_OUT
```

Each mtype has a corresponding check class that implements the `_check()` method. These classes are registered in `check_dict` and looked up at runtime via `get_check_dict()`.

Sources: [sktime/datatypes/_check.py:39-78](), [sktime/datatypes/_panel/_check.py:84-192](), [sktime/datatypes/_series/_check.py:57-146](), [sktime/datatypes/_table/_check.py:47-136]()

## Data Conversion System

The conversion system transforms objects between different mtypes while preserving semantic content. Conversions may be lossy (e.g., losing column names) or lossless.

**Key Functions:**
- `convert(obj, from_type, to_type, as_scitype)` - Explicit conversion [sktime/datatypes/_convert.py:89-120]().
- `convert_to(obj, to_type, as_scitype)` - Automatic from_type inference [sktime/datatypes/_convert.py:30-43]().
- `convert_identity(obj)` - Identity conversion with dtype coercion [sktime/datatypes/_series/_convert.py:58-61]().

**Conversion Registry:**
The `convert_dict` maps `(from_mtype, to_mtype, scitype)` triples to conversion functions [sktime/datatypes/_convert.py:81-86]().

```python
# Example entries for Series
convert_dict[("pd.Series", "pd.DataFrame", "Series")] = convert_UvS_to_MvS_as_Series
convert_dict[("pd.DataFrame", "pd.Series", "Series")] = convert_MvS_to_UvS_as_Series
```

Sources: [sktime/datatypes/_series/_convert.py:55-116](), [sktime/datatypes/_panel/_convert.py:43-81](), [sktime/datatypes/_convert.py:81-86]()

## Vectorization with VectorizedDF

`VectorizedDF` enables iteration over instances in Panel or Hierarchical data, allowing Series-level operations to be broadcast across collections. It manages the iteration and subsequent reconstruction of the data structure.

**Key Features:**
- `__iter__()` - Iterate over instances as specified scitype.
- `reconstruct(df_list)` - Rebuild collection from transformed instances.
- `get_time_index(X)` - Helper to extract time index across different mtypes [sktime/datatypes/_utilities.py:20-65]().
- `get_cutoff(obj)` - Get the latest time point of a series or panel [sktime/datatypes/_utilities.py:172-203]().

Sources: [sktime/datatypes/_vectorize.py:21-110](), [sktime/datatypes/_utilities.py:20-203]()

## Dataset Loading and I/O

sktime provides a robust module for loading built-in datasets and reading standard time series formats.

**Built-in Loaders:**
- `load_airline()`: Univariate forecasting dataset [sktime/datasets/_single_problem_loaders.py:92]().
- `load_UCR_UEA_dataset(name)`: Load from the UCR/UEA archive [sktime/datasets/_single_problem_loaders.py:67-142]().
- `load_fpp3(name)`: Load datasets from the FPP3 collection [sktime/datasets/_fpp3_loaders.py:73]().

**Format Readers:**
- `load_from_tsfile()`: Read `.ts` files [sktime/datasets/_readers_writers/ts.py:81]().
- `load_tsf_to_dataframe()`: Read `.tsf` files [sktime/datasets/_readers_writers/tsf.py:87]().
- `load_from_arff_to_dataframe()`: Read `.arff` files [sktime/datasets/_readers_writers/arff.py:75-76]().

**Dataset Metadata:**
The `BaseDataset` class and its children (e.g., `Airline`, `Longley`) provide structured access to dataset metadata and split loading [sktime/datasets/forecasting.py:129-140]().

Sources: [sktime/datasets/__init__.py:1-140](), [sktime/datasets/_single_problem_loaders.py:1-116](), [sktime/datasets/_data_io.py:1-146]()

## Summary of Data Utilities

| Utility | Module/Class | Purpose |
|---------|--------------|---------|
| **Type Checking** | `check_is_mtype` | Validates mtype/scitype compliance [sktime/datatypes/_check.py:122](). |
| **Conversion** | `convert_to` | Transforms data between mtypes [sktime/datatypes/_convert.py:89](). |
| **Vectorization** | `VectorizedDF` | Applies Series logic to Panel/Hierarchical data [sktime/datatypes/_vectorize.py:21](). |
| **Index Retrieval** | `get_time_index` | Extracts time index from various formats [sktime/datatypes/_utilities.py:20](). |
| **Cutoff Retrieval** | `get_cutoff` | Finds latest time point in a dataset [sktime/datatypes/_utilities.py:172](). |
| **Dataset Loading** | `load_UCR_UEA_dataset` | Downloads/loads standard archive data [sktime/datasets/_single_problem_loaders.py:67](). |

Sources: [sktime/datatypes/_check.py:122](), [sktime/datatypes/_utilities.py:20-172](), [sktime/datasets/_single_problem_loaders.py:67]()

---

# Page: Type Checking and Conversion

# Type Checking and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/datatypes/__init__.py](sktime/datatypes/__init__.py)
- [sktime/datatypes/_adapter/dask_to_pd.py](sktime/datatypes/_adapter/dask_to_pd.py)
- [sktime/datatypes/_adapter/tests/__init__.py](sktime/datatypes/_adapter/tests/__init__.py)
- [sktime/datatypes/_adapter/tests/test_dask_pd.py](sktime/datatypes/_adapter/tests/test_dask_pd.py)
- [sktime/datatypes/_check.py](sktime/datatypes/_check.py)
- [sktime/datatypes/_convert.py](sktime/datatypes/_convert.py)
- [sktime/datatypes/_examples.py](sktime/datatypes/_examples.py)
- [sktime/datatypes/_hierarchical/_check.py](sktime/datatypes/_hierarchical/_check.py)
- [sktime/datatypes/_hierarchical/_convert.py](sktime/datatypes/_hierarchical/_convert.py)
- [sktime/datatypes/_hierarchical/_examples.py](sktime/datatypes/_hierarchical/_examples.py)
- [sktime/datatypes/_panel/_check.py](sktime/datatypes/_panel/_check.py)
- [sktime/datatypes/_panel/_convert.py](sktime/datatypes/_panel/_convert.py)
- [sktime/datatypes/_panel/_examples.py](sktime/datatypes/_panel/_examples.py)
- [sktime/datatypes/_registry.py](sktime/datatypes/_registry.py)
- [sktime/datatypes/_series/_check.py](sktime/datatypes/_series/_check.py)
- [sktime/datatypes/_series/_convert.py](sktime/datatypes/_series/_convert.py)
- [sktime/datatypes/_series/_examples.py](sktime/datatypes/_series/_examples.py)
- [sktime/datatypes/_series_as_panel/__init__.py](sktime/datatypes/_series_as_panel/__init__.py)
- [sktime/datatypes/_series_as_panel/_convert.py](sktime/datatypes/_series_as_panel/_convert.py)
- [sktime/datatypes/_table/_check.py](sktime/datatypes/_table/_check.py)
- [sktime/datatypes/_table/_convert.py](sktime/datatypes/_table/_convert.py)
- [sktime/datatypes/_table/_examples.py](sktime/datatypes/_table/_examples.py)
- [sktime/datatypes/tests/test_check.py](sktime/datatypes/tests/test_check.py)
- [sktime/datatypes/tests/test_convert.py](sktime/datatypes/tests/test_convert.py)
- [sktime/datatypes/tests/test_convert_to.py](sktime/datatypes/tests/test_convert_to.py)
- [sktime/datatypes/tests/test_lookup.py](sktime/datatypes/tests/test_lookup.py)
- [sktime/datatypes/tests/test_series_to_panel_converters.py](sktime/datatypes/tests/test_series_to_panel_converters.py)
- [sktime/datatypes/tests/test_vectorize.py](sktime/datatypes/tests/test_vectorize.py)
- [sktime/utils/deep_equals/_deep_equals.py](sktime/utils/deep_equals/_deep_equals.py)
- [sktime/utils/deep_equals/tests/test_deep_equals.py](sktime/utils/deep_equals/tests/test_deep_equals.py)

</details>





## Purpose and Scope

This document describes sktime's type checking and conversion system, which validates data objects against mtype specifications and transforms objects between different machine representations (mtypes) while preserving their abstract semantic type (scitype).

**For conceptual background on scitypes and mtypes**, see [Data Types System](#2.2). **For applying type-checked data to Panel/Hierarchical estimators**, see [Vectorization](#6.2).

This page covers:
- Type checking functions that validate object compliance with mtype specifications.
- Type inference functions that identify the mtype of unknown objects.
- Conversion functions that transform objects between compatible mtypes.
- The registry system that links checking and conversion logic to mtype/scitype pairs.

---

## Core Type Checking Functions

The type checking system provides functions to validate objects against mtype specifications and infer their types. All functions are exported from `sktime.datatypes`.

### Function Overview

| Function | Purpose | Returns |
|----------|---------|---------|
| `check_is_mtype(obj, mtype, scitype)` | Check if obj conforms to specific mtype | `(bool, msg, metadata)` |
| `check_is_scitype(obj, scitype)` | Check if obj conforms to any mtype of scitype | `(bool, msg, metadata)` |
| `check_raise(obj, mtype, scitype)` | Like check_is_mtype but raises on failure | `True` or raises |
| `mtype(obj, as_scitype)` | Infer the mtype of an object | `str` (mtype name) |
| `scitype(obj)` | Infer the scitype of an object | `str` (scitype name) |

Sources: [sktime/datatypes/_check.py:20-24](), [sktime/datatypes/_check.py:122-299](), [sktime/datatypes/_check.py:302-351](), [sktime/datatypes/_check.py:353-439]()

### Type Checking Flow

```mermaid
graph TB
    subgraph "User Entry Points"
        A["check_is_mtype(obj, mtype, scitype)"]
        B["check_is_scitype(obj, scitype)"]
        C["mtype(obj, as_scitype)"]
        D["check_raise(obj, mtype)"]
    end
    
    subgraph "Registry Lookup"
        E["get_check_dict()"]
        F["generate_check_dict()"]
        G["generate_mtype_cls_list()"]
    end
    
    subgraph "Check Classes"
        H["SeriesPdDataFrame._check()"]
        I["PanelDfList._check()"]
        J["HierarchicalPdMultiIndex._check()"]
        K["TablePdDataFrame._check()"]
    end
    
    subgraph "Check Implementations"
        L["_check_pddataframe_series()"]
        M["_check_dflist_panel()"]
        N["_check_pdmultiindex_hier()"]
        O["_check_pddataframe_table()"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> A
    
    E --> F
    F --> G
    
    E --> H
    E --> I
    E --> J
    E --> K
    
    H --> L
    I --> M
    J --> N
    K --> O
    
    L --> P["Validate structure"]
    M --> P
    N --> P
    O --> P
    
    P --> Q["Return (valid, msg, metadata)"]
```

**Diagram: Type Checking Architecture**

Sources: [sktime/datatypes/_check.py:39-79](), [sktime/datatypes/_check.py:122-299](), [sktime/datatypes/_series/_check.py:124-145](), [sktime/datatypes/_panel/_check.py:168-192](), [sktime/datatypes/_table/_check.py:114-135]()

### check_is_mtype: Validating Specific Mtypes

The `check_is_mtype` function validates whether an object conforms to a specific mtype specification:

```python
valid, msg, metadata = check_is_mtype(
    obj,                    # object to check
    mtype="pd.DataFrame",   # mtype to validate against
    scitype="Series",       # scitype context (optional, inferred from mtype)
    return_metadata=True,   # whether to return metadata
    var_name="X"            # variable name for error messages
)
```

**Return values:**
- `valid`: `bool` - whether obj is valid for the mtype.
- `msg`: `str`, `list`, or `dict` - error message(s) if invalid, `None` otherwise. Type controlled by `msg_return_dict`.
- `metadata`: `dict` - metadata about the object if valid (only if `return_metadata` is not False).

**Metadata fields returned** (scitype-dependent):
- **Series**: `is_univariate`, `is_equally_spaced`, `is_empty`, `has_nans`, `n_features`, `feature_names`.
- **Panel**: `is_univariate`, `is_equally_spaced`, `is_equal_length`, `is_empty`, `is_one_series`, `has_nans`, `n_instances`, `n_features`, `feature_names`.
- **Hierarchical**: Adds `is_one_panel` and `n_panels` to Panel metadata.
- **Table**: `is_univariate`, `is_empty`, `has_nans`, `n_instances`, `n_features`, `feature_names`.

Sources: [sktime/datatypes/_check.py:122-299](), [sktime/datatypes/_series/_check.py:30-35](), [sktime/datatypes/_panel/_check.py:29-39](), [sktime/datatypes/_hierarchical/_check.py:29-41](), [sktime/datatypes/_table/_check.py:28-34]()

### mtype: Type Inference

The `mtype` function infers the mtype of an object by testing it against registered checkers:

```python
inferred_mtype = mtype(
    obj,                       # object to infer type of
    as_scitype="Series"        # scitype to consider (optional)
)
```

The function tests the object against all registered mtypes (optionally filtered by `as_scitype`) and returns the first matching mtype. If no match is found or multiple matches are found (ambiguous), it handles these via registry lookups.

**Ambiguous mtypes**: Some mtypes cannot be uniquely distinguished without context. The constant `AMBIGUOUS_MTYPES` in the registry lists these.

Sources: [sktime/datatypes/_check.py:353-439](), [sktime/datatypes/_registry.py:32]()

### Check Implementation Architecture

Each mtype has a dedicated checker class that inherits from scitype base classes:

```mermaid
graph TB
    subgraph "Base Classes"
        A["BaseDatatype"]
        B["ScitypeSeries"]
        C["ScitypePanel"]
        D["ScitypeHierarchical"]
        E["ScitypeTable"]
    end
    
    subgraph "Series Checkers"
        F["SeriesPdDataFrame"]
        G["SeriesPdSeries"]
        H["SeriesNp2D"]
    end
    
    subgraph "Panel Checkers"
        J["PanelDfList"]
        K["PanelNp3D"]
        L["PanelPdMultiindex"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    B --> G
    B --> H
    
    C --> J
    C --> K
    C --> L
    
    F --> N["_check_pddataframe_series()"]
    J --> O["_check_dflist_panel()"]
    L --> Q["_check_pdmultiindex_panel()"]
```

**Diagram: Checker Class Hierarchy**

Each checker class defines:
- `_tags`: Metadata dictionary with `scitype`, `name` (mtype), `python_dependencies`, and capability tags (e.g., `capability:multivariate`).
- `_check(obj, return_metadata, var_name)`: Validation method that calls the underlying `_check_...` function.

Sources: [sktime/datatypes/_series/_check.py:57-122](), [sktime/datatypes/_panel/_check.py:84-166](), [sktime/datatypes/_table/_check.py:47-112]()

---

## Conversion System

The conversion system transforms objects between different mtypes while preserving their semantic content (scitype).

### Core Conversion Functions

| Function | Key Feature | Typical Use Case |
|----------|-------------|------------------|
| `convert(obj, from_type, to_type, as_scitype)` | Explicit source type | When caller knows current mtype |
| `convert_to(obj, to_type, as_scitype)` | Auto-infers source type | Most common: convert to preferred format |

Both functions support:
- **Multiple target types**: Pass `to_type` as list, converts to first compatible mtype of the same scitype.
- **Lossy conversion tracking**: Optional `store` dict preserves information lost in conversion (e.g., pandas indices).
- **Store behavior modes**: `"reset"`, `"freeze"`, `"update"` control how conversion metadata is handled.

Sources: [sktime/datatypes/_convert.py:89-192](), [sktime/datatypes/_convert.py:195-267]()

### Conversion Flow Diagram

```mermaid
graph TB
    A["convert_to(obj, to_type, as_scitype)"]
    B["mtype(obj, as_scitype)"]
    C["Infer from_type"]
    
    D["convert(obj, from_type, to_type, as_scitype)"]
    E["_get_first_mtype_of_same_scitype()"]
    F["Check if conversion needed"]
    
    G["Lookup in convert_dict"]
    H["convert_dict[(from, to, scitype)]"]
    
    I["Execute converter function"]
    J["Update store (if provided)"]
    K["Return converted object"]
    
    A --> B
    B --> C
    C --> D
    
    D --> E
    E --> F
    F -->|"from_type == to_type"| K
    F -->|"conversion needed"| G
    
    G --> H
    H --> I
    I --> J
    J --> K
```

**Diagram: Conversion Process Flow**

Sources: [sktime/datatypes/_convert.py:89-192](), [sktime/datatypes/_convert.py:195-267]()

### Lossy Conversions and the Store Mechanism

Some conversions lose information (e.g., column names when converting to numpy array). The `store` parameter enables recovery:

```python
store = {}  # Create storage dictionary

# Forward conversion (lossy)
X_numpy = convert_to(X_df, to_type="np.ndarray", store=store)
# store now contains: {"columns": [...], "index": [...]}

# Backward conversion (recovers metadata)
X_df_recovered = convert_to(X_numpy, to_type="pd.DataFrame", store=store)
```

**Store behavior modes**:
- `"reset"`: Clear store, then populate with new conversion metadata.
- `"update"`: Add new metadata to existing store (default when store is empty).
- `"freeze"`: Read from store but don't modify it (uses a deepcopy).

Sources: [sktime/datatypes/_convert.py:111-117](), [sktime/datatypes/_convert.py:172-184](), [sktime/datatypes/_series/_convert.py:119-129]()

---

## Conversion Registry Architecture

The conversion system uses a registry pattern with per-scitype modules defining conversion logic.

### Registry Structure

```mermaid
graph TB
    subgraph "Central Registry"
        A["convert_dict in _convert.py"]
    end
    
    subgraph "Series Conversions"
        B["convert_dict_Series"]
        C["pd.Series <--> pd.DataFrame"]
        D["pd.DataFrame <--> np.ndarray"]
        E["pd.DataFrame <--> xr.DataArray"]
        F["pd.DataFrame <--> dask_series"]
        G["pd.DataFrame <--> pl.DataFrame"]
        H["pd.DataFrame <--> gluonts_ListDataset_series"]
        I["pd.DataFrame <--> gluonts_PandasDataset_series"]
    end
    
    subgraph "Panel Conversions"
        J["convert_dict_Panel"]
        K["numpy3D <--> numpyflat"]
        L["pd-multiindex <--> df-list"]
        M["pd-multiindex <--> dask_panel"]
        N["pd-multiindex <--> polars_panel"]
        O["pd-multiindex <--> gluonts_ListDataset_panel"]
        P["pd-multiindex <--> gluonts_PandasDataset_panel"]
    end

    subgraph "Hierarchical Conversions"
        Q["convert_dict_Hierarchical"]
        R["pd_multiindex_hier <--> df-list"]
    end

    subgraph "Table Conversions"
        S["convert_dict_Table"]
        T["pd.DataFrame <--> np.ndarray"]
        U["pd.DataFrame <--> pl.DataFrame"]
    end
    
    A --> B
    A --> J
    A --> Q
    A --> S
    
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I

    J --> K
    J --> L
    J --> M
    J --> N
    J --> O
    J --> P

    Q --> R

    S --> T
    S --> U
```

**Diagram: Conversion Registry Organization**

Sources: [sktime/datatypes/_convert.py:81-86](), [sktime/datatypes/_series/_convert.py:55-203](), [sktime/datatypes/_panel/_convert.py:62-198](), [sktime/datatypes/_hierarchical/_convert.py:55-90](), [sktime/datatypes/_table/_convert.py:55-100]()

### Converter Function Signature

All converter functions follow a standard signature:

```python
def converter_function(obj, store=None):
    # Conversion logic here
    return converted_obj
```

Converters are registered in `convert_dict` with key `(from_type, to_type, scitype)`:

```python
convert_dict[("pd.Series", "pd.DataFrame", "Series")] = convert_UvS_to_MvS_as_Series
```

Sources: [sktime/datatypes/_series/_convert.py:69-90](), [sktime/datatypes/_panel/_convert.py:12-27]()

---

## Key Conversion Patterns by Scitype

### Series Conversions

Common Series mtype conversions:

| From | To | Converter Function | Notes |
|------|----|--------------------|-------|
| `pd.Series` | `pd.DataFrame` | `convert_UvS_to_MvS_as_Series` | Wraps Series in DataFrame |
| `pd.DataFrame` | `pd.Series` | `convert_MvS_to_UvS_as_Series` | Extracts single column |
| `pd.DataFrame` | `np.ndarray` | `convert_MvS_to_np_as_Series` | Lossy: stores columns/index |
| `np.ndarray` | `pd.DataFrame` | `convert_np_to_MvS_as_Series` | Recovers columns/index from store |
| `xr.DataArray` | `pd.DataFrame` | `convert_xrdataarray_to_Mvs_as_Series` | Converts Xarray DataArray to pandas DataFrame |
| `dask_series` | `pd.DataFrame` | `convert_dask_to_pd` | Converts Dask DataFrame to pandas DataFrame |
| `pl.DataFrame` | `pd.DataFrame` | `convert_polars_to_pandas` | Converts Polars DataFrame to pandas DataFrame |
| `gluonts_ListDataset_series` | `pd.DataFrame` | `convert_gluonts_list_to_pd` | Converts GluonTS ListDataset to pandas DataFrame |
| `gluonts_PandasDataset_series` | `pd.DataFrame` | `convert_gluonts_pandas_to_pd` | Converts GluonTS PandasDataset to pandas DataFrame |

Sources: [sktime/datatypes/_series/_convert.py:69-177](), [sktime/datatypes/_series/_convert.py:206-224](), [sktime/datatypes/_adapter/dask_to_pd.py:10-20](), [sktime/datatypes/_adapter/polars.py:10-20](), [sktime/datatypes/_adapter/gluonts.py:10-20]()

### Panel Conversions

Panel mtypes handle collections of time series:

| From | To | Key Operations |
|------|----|--------------------|
| `numpy3D` | `numpyflat` | Reshape (n_instances, n_columns, n_timepoints) to (n_instances, n_cols*n_time) |
| `nested_univ` | `np.ndarray` | Convert nested cells to tabular 2D array |
| `pd-multiindex` | `dask_panel` | Converts pandas MultiIndex DataFrame to Dask DataFrame |
| `pd-multiindex` | `polars_panel` | Converts pandas MultiIndex DataFrame to Polars DataFrame |
| `pd-multiindex` | `gluonts_ListDataset_panel` | Converts pandas MultiIndex DataFrame to GluonTS ListDataset |
| `pd-multiindex` | `gluonts_PandasDataset_panel` | Converts pandas MultiIndex DataFrame to GluonTS PandasDataset |

Sources: [sktime/datatypes/_panel/_convert.py:173-201](), [sktime/datatypes/_panel/_examples.py:145-157](), [sktime/datatypes/_panel/_examples.py:160-172](), [sktime/datatypes/_panel/_examples.py:175-187](), [sktime/datatypes/_panel/_examples.py:190-209]()

### Hierarchical Conversions

Hierarchical mtypes handle nested collections of time series:

| From | To | Key Operations |
|------|----|--------------------|
| `pd_multiindex_hier` | `df-list` | Converts hierarchical pandas MultiIndex DataFrame to a list of pandas DataFrames |

Sources: [sktime/datatypes/_hierarchical/_convert.py:55-90]()

### Table Conversions

Table mtypes handle tabular data:

| From | To | Key Operations |
|------|----|--------------------|
| `pd.DataFrame` | `np.ndarray` | Converts pandas DataFrame to NumPy array |
| `np.ndarray` | `pd.DataFrame` | Converts NumPy array to pandas DataFrame |
| `pd.DataFrame` | `pl.DataFrame` | Converts pandas DataFrame to Polars DataFrame |
| `pl.DataFrame` | `pd.DataFrame` | Converts Polars DataFrame to pandas DataFrame |

Sources: [sktime/datatypes/_table/_convert.py:55-100]()

---

## Adapters for External Libraries

`sktime` provides adapters to seamlessly integrate with external time series libraries and data structures like Dask, GluonTS, and Polars. These adapters are implemented as part of the conversion system.

### Dask Adapters

Dask adapters allow `sktime` to work with Dask DataFrames, enabling out-of-memory and parallel computations.

- **`dask_series`**: Represents a single time series as a Dask DataFrame.
- **`dask_panel`**: Represents a panel of time series as a Dask DataFrame.

The conversion functions handle the transformation between pandas and Dask data structures. For example, `convert_pandas_to_dask` in [sktime/datatypes/_adapter/dask_to_pd.py:10-20]() converts a pandas DataFrame to a Dask DataFrame.

Sources: [sktime/datatypes/_series/_convert.py:49](), [sktime/datatypes/_panel/_convert.py:50](), [sktime/datatypes/_panel/_examples.py:145-157](), [sktime/datatypes/_adapter/dask_to_pd.py:10-20]()

### GluonTS Adapters

GluonTS adapters facilitate interoperability with the GluonTS library, which focuses on probabilistic time series forecasting.

- **`gluonts_ListDataset_series`**: Represents a single time series as a GluonTS `ListDataset`.
- **`gluonts_PandasDataset_series`**: Represents a single time series as a GluonTS `PandasDataset`.
- **`gluonts_ListDataset_panel`**: Represents a panel of time series as a GluonTS `ListDataset`.
- **`gluonts_PandasDataset_panel`**: Represents a panel of time series as a GluonTS `PandasDataset`.

Conversion functions like `convert_pandas_to_listDataset` and `convert_pandas_multiindex_to_pandasDataset` handle the transformations.

Sources: [sktime/datatypes/_series/_convert.py:51-52](), [sktime/datatypes/_panel/_convert.py:51-52](), [sktime/datatypes/_panel/_examples.py:175-187](), [sktime/datatypes/_panel/_examples.py:190-209]()

### Polars Adapters

Polars adapters enable `sktime` to leverage Polars DataFrames, known for their high performance and memory efficiency.

- **`pl.DataFrame`**: Represents a single time series or tabular data as a Polars DataFrame.
- **`polars_panel`**: Represents a panel of time series as a Polars DataFrame.

The `convert_pandas_to_polars` function handles the conversion from pandas to Polars.

Sources: [sktime/datatypes/_series/_convert.py:50](), [sktime/datatypes/_panel/_convert.py:53](), [sktime/datatypes/_panel/_examples.py:160-172](), [sktime/datatypes/_adapter/polars.py:10-20]()

---

## Utilities

### Time Index and Cutoff Handling

The system provides utilities to extract temporal information consistently across mtypes:

- `get_time_index(X)`: Retrieves the pandas Index representing time points for Series, Panel, or Hierarchical data.
- `get_cutoff(obj)`: Retrieves the latest time point (cutoff) of a data container.

Sources: [sktime/datatypes/_utilities.py:20-64](), [sktime/datatypes/_utilities.py:172-205]()

---

## Implementation Reference

### Key Functions

**Check System**:
- `check_is_mtype`: [sktime/datatypes/_check.py:122-299]()
- `mtype`: [sktime/datatypes/_check.py:353-439]()
- `check_raise`: [sktime/datatypes/_check.py:302-351]()

**Conversion System**:
- `convert`: [sktime/datatypes/_convert.py:89-192]()
- `convert_to`: [sktime/datatypes/_convert.py:195-267]()

**Utilities**:
- `get_time_index`: [sktime/datatypes/_utilities.py:20-64]()
- `get_cutoff`: [sktime/datatypes/_utilities.py:172-205]()
- `_get_cutoff_from_index`: [sktime/datatypes/_utilities.py:107-170]()

### Registry Lookups
- `mtype_to_scitype`: [sktime/datatypes/_registry.py:35]()
- `SCITYPE_LIST`: [sktime/datatypes/_registry.py:33]()

Sources: [sktime/datatypes/_check.py:1-439](), [sktime/datatypes/_convert.py:1-267](), [sktime/datatypes/_utilities.py:1-205]()

---

# Page: Vectorization

# Vectorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/benchmarking/_benchmarking_dataclasses.py](sktime/benchmarking/_benchmarking_dataclasses.py)
- [sktime/benchmarking/_utils.py](sktime/benchmarking/_utils.py)
- [sktime/benchmarking/classification.py](sktime/benchmarking/classification.py)
- [sktime/benchmarking/forecasting.py](sktime/benchmarking/forecasting.py)
- [sktime/benchmarking/tests/test_classification.py](sktime/benchmarking/tests/test_classification.py)
- [sktime/benchmarking/tests/test_forecasting.py](sktime/benchmarking/tests/test_forecasting.py)
- [sktime/datatypes/_utilities.py](sktime/datatypes/_utilities.py)
- [sktime/datatypes/_vectorize.py](sktime/datatypes/_vectorize.py)
- [sktime/datatypes/tests/test_panel_converters.py](sktime/datatypes/tests/test_panel_converters.py)
- [sktime/datatypes/tests/test_utils.py](sktime/datatypes/tests/test_utils.py)
- [sktime/detection/tests/test_plotting.py](sktime/detection/tests/test_plotting.py)
- [sktime/forecasting/base/tests/test_base.py](sktime/forecasting/base/tests/test_base.py)
- [sktime/forecasting/model_evaluation/_functions.py](sktime/forecasting/model_evaluation/_functions.py)
- [sktime/forecasting/model_evaluation/tests/test_evaluate.py](sktime/forecasting/model_evaluation/tests/test_evaluate.py)
- [sktime/forecasting/model_selection/tests/test_tune.py](sktime/forecasting/model_selection/tests/test_tune.py)
- [sktime/forecasting/tests/test_exp_smoothing.py](sktime/forecasting/tests/test_exp_smoothing.py)
- [sktime/forecasting/tests/test_naive.py](sktime/forecasting/tests/test_naive.py)
- [sktime/forecasting/tests/test_theta.py](sktime/forecasting/tests/test_theta.py)
- [sktime/transformations/tests/test_bkfilter.py](sktime/transformations/tests/test_bkfilter.py)
- [sktime/transformations/tests/test_cffilter.py](sktime/transformations/tests/test_cffilter.py)
- [sktime/transformations/tests/test_hpfilter.py](sktime/transformations/tests/test_hpfilter.py)
- [sktime/utils/parallel.py](sktime/utils/parallel.py)
- [sktime/utils/tests/test_parallel.py](sktime/utils/tests/test_parallel.py)

</details>



## Purpose and Scope

This page documents the vectorization system in sktime, which enables applying Series-based estimators to Panel and Hierarchical data through automatic iteration and reconstruction. The core component is the `VectorizedDF` class, which provides a unified interface for iterating over collections of time series and reconstructing results.

For information about data type checking and conversion, see [Type Checking and Conversion (6.1)](). For the broader data handling infrastructure, see [Data Handling (6)]().

---

## Overview

The `VectorizedDF` class solves a fundamental problem in sktime: many estimators are designed to work with single time series (`Series` scitype), but users often have collections of series (`Panel` scitype) or hierarchically organized series (`Hierarchical` scitype). Rather than requiring every estimator to implement collection handling, sktime provides automatic vectorization through `VectorizedDF`.

### Key Capabilities

| Capability | Description |
|------------|-------------|
| **Iteration** | Iterate over individual Series within Panel/Hierarchical data. |
| **Column Iteration** | Optionally iterate over columns (variables) as well as instances. |
| **Format Preservation** | Convert input to internal format, then reconstruct to original format. |
| **Flexible Granularity** | Iterate at Series or Panel level for Hierarchical data. |
| **Parallel Compatibility** | Works with parallelization backends via `parallelize()`. |

Sources: [sktime/datatypes/_vectorize.py:1-110]()

---

## Architecture

### Class Structure

```mermaid
graph TB
    subgraph "Input Data"
        PANEL["Panel Data<br/>(pd-multiindex, df-list, numpy3D, etc.)"]
        HIER["Hierarchical Data<br/>(pd_multiindex_hier)"]
    end
    
    subgraph "VectorizedDF Core"
        INIT["VectorizedDF.__init__()<br/>Initialize with data and options"]
        CONVERT["VectorizedDF._coerce_to_df()<br/>Convert to pandas MultiIndex"]
        INDICES["VectorizedDF._init_iter_indices()<br/>Compute iteration indices"]
        
        INIT --> CONVERT
        CONVERT --> INDICES
    end
    
    subgraph "Iteration Interface"
        ITER["VectorizedDF.__iter__()<br/>Iterate over instances"]
        ITEMS["VectorizedDF.items()<br/>Return (row_idx, col_idx, data) tuples"]
        GETITEM["VectorizedDF.__getitem__(i)<br/>Get i-th element"]
        LEN["VectorizedDF.__len__()<br/>Number of instances"]
        
        INDICES --> ITER
        INDICES --> ITEMS
        ITEMS --> GETITEM
        INDICES --> LEN
    end
    
    subgraph "Reconstruction"
        RECONSTRUCT["VectorizedDF.reconstruct(df_list)<br/>Rebuild original format"]
        CONVERT_BACK["convert_to()<br/>Convert back to original mtype"]
        
        RECONSTRUCT --> CONVERT_BACK
    end
    
    PANEL --> INIT
    HIER --> INIT
    
    ITER --> RECONSTRUCT
    ITEMS --> RECONSTRUCT
```

**VectorizedDF Architecture**

The `VectorizedDF` class follows a three-phase pattern: initialization with format conversion, iteration over standardized data, and reconstruction to original format.

Sources: [sktime/datatypes/_vectorize.py:21-202]()

---

## Initialization and Configuration

### Constructor Parameters

The `VectorizedDF.__init__()` method accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `X` | Panel/Hierarchical | Required | Input data container to vectorize. |
| `y` | Any | `None` | Placeholder, not currently used. |
| `iterate_as` | str | `"Series"` | Scitype to iterate as: `"Series"`, `"Panel"`, or `"Hierarchical"`. |
| `is_scitype` | str | `"Panel"` | Scitype of X: `"Panel"`, `"Hierarchical"`, or `None` (inferred). |
| `iterate_cols` | bool | `False` | Whether to iterate over columns in addition to instances. |
| `remember_data` | bool | `True` | Whether to store converted data internally. |

### Internal Conversion Process

```mermaid
graph LR
    subgraph "Input Formats"
        DF_LIST["df-list"]
        NUMPY3D["numpy3D"]
        PD_MI["pd-multiindex"]
        PD_HIER["pd_multiindex_hier"]
    end
    
    subgraph "Conversion Logic"
        COERCE["VectorizedDF._coerce_to_df()<br/>Standardize to MultiIndex"]
        CONV_TO["convert_to()<br/>Utility call"]
    end
    
    subgraph "Internal State"
        X_MI["X_multiindex<br/>(pandas MultiIndex DataFrame)"]
        X_MI_INDEX["X_mi_index<br/>(MultiIndex)"]
        X_MI_COLS["X_mi_columns<br/>(Column names)"]
        STORE["converter_store<br/>(Metadata for lossy conversions)"]
    end
    
    DF_LIST --> COERCE
    NUMPY3D --> COERCE
    PD_MI --> COERCE
    PD_HIER --> COERCE
    
    COERCE --> CONV_TO
    CONV_TO --> X_MI
    X_MI --> X_MI_INDEX
    X_MI --> X_MI_COLS
    CONV_TO --> STORE
```

**Format Conversion Pipeline**

All input formats are converted to a pandas DataFrame with MultiIndex structure for uniform iteration via `_coerce_to_df`.

Sources: [sktime/datatypes/_vectorize.py:63-109](), [sktime/datatypes/_vectorize.py:131-158]()

---

## Iteration Patterns

### Basic Iteration

The `VectorizedDF` class provides multiple iteration interfaces:

```mermaid
graph TB
    subgraph "Iteration Methods"
        ITER["VectorizedDF.__iter__()<br/>Returns instance data only"]
        ITEMS["VectorizedDF.items()<br/>Returns (row_idx, col_idx, instance)"]
        AS_LIST["VectorizedDF.as_list()<br/>Collect all instances to list"]
    end
    
    subgraph "Iteration Logic"
        CHECK_SELF["Is iterate_as same as scitype?"]
        GROUP_BY["groupby(level=iter_levels)<br/>Group by instance/panel levels"]
        ITER_COLS["Iterate columns if iterate_cols=True"]
    end
    
    subgraph "Output"
        SINGLE_INSTANCE["Single Series/Panel<br/>per iteration"]
    end
    
    ITER --> CHECK_SELF
    ITEMS --> CHECK_SELF
    CHECK_SELF -->|"Yes"| SINGLE_INSTANCE
    CHECK_SELF -->|"No"| GROUP_BY
    GROUP_BY --> ITER_COLS
    ITER_COLS --> SINGLE_INSTANCE
    AS_LIST --> ITER
```

**Iteration Flow**

The iteration logic adapts based on whether the data is being iterated at the same granularity level or a finer level.

### Iteration Granularity

The `iterate_as` parameter controls iteration granularity:

| Data Scitype | `iterate_as="Series"` | `iterate_as="Panel"` |
|--------------|----------------------|---------------------|
| **Panel** | Iterate over individual Series within the Panel. | Return entire Panel (no sub-division). |
| **Hierarchical** | Iterate over individual Series within all Panels. | Iterate over Panels within the hierarchy. |

### Items Interface

The `items()` method returns tuples of `(row_index, col_index, instance)`:

- `row_index`: Instance or panel identifier (or `None` if not sub-setting).
- `col_index`: Column name (or `None` if `iterate_cols=False`).
- `instance`: The actual data as pandas DataFrame.

This interface is useful when you need to track which instance is being processed.

Sources: [sktime/datatypes/_vectorize.py:207-283](), [sktime/datatypes/_vectorize.py:284-304]()

---

## Reconstruction

### Reconstruction Pipeline

After applying operations to iterated instances, `reconstruct()` rebuilds the data in the original format:

```mermaid
graph TB
    subgraph "Input"
        DF_LIST_IN["df_list<br/>Iterable of transformed DataFrames"]
    end
    
    subgraph "Reconstruction Process"
        COERCE_DF["Coerce each element to DataFrame"]
        
        CHECK_COLS["Check if column iteration was used"]
        
        REINDEX_ROWS["Reindex rows using iter_indices"]
        CONCAT_ROWS["Concatenate by rows with MultiIndex keys"]
        
        HANDLE_COLS["Handle column structure<br/>(none/flat/multiindex)"]
        
        OVERWRITE_INDEX["Overwrite index if requested"]
    end
    
    subgraph "Output Conversion"
        CHECK_CONVERT["convert_back=True?"]
        CONVERT_TO_ORIG["convert_to()<br/>Using converter_store"]
        RETURN_MI["Return MultiIndex DataFrame"]
    end
    
    DF_LIST_IN --> COERCE_DF
    COERCE_DF --> CHECK_COLS
    
    CHECK_COLS -->|"iterate_cols=False"| CONCAT_ROWS
    CHECK_COLS -->|"iterate_cols=True"| HANDLE_COLS
    HANDLE_COLS --> CONCAT_ROWS
    
    CONCAT_ROWS --> REINDEX_ROWS
    REINDEX_ROWS --> OVERWRITE_INDEX
    
    OVERWRITE_INDEX --> CHECK_CONVERT
    CHECK_CONVERT -->|"Yes"| CONVERT_TO_ORIG
    CHECK_CONVERT -->|"No"| RETURN_MI
```

**Reconstruction Flow**

The reconstruction process handles column structure, row ordering, and optional conversion back to the original mtype.

### Reconstruction Parameters

The `reconstruct()` method accepts:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `df_list` | iterable | Required | Transformed instances from iteration. |
| `convert_back` | bool | `False` | Whether to convert to original mtype. |
| `overwrite_index` | bool | `True` | Whether to restore original index. |
| `col_multiindex` | str | `"none"` | Column handling: `"none"`, `"flat"`, or `"multiindex"`. |

### Column Multiindex Handling

When `iterate_cols=True`, the `col_multiindex` parameter controls how column names are structured:

- `"none"`: Simple concatenation (enforces `"flat"` if names would collide).
- `"flat"`: Creates flat names like `"var__colname"`.
- `"multiindex"`: Creates a pandas MultiIndex for columns.

Sources: [sktime/datatypes/_vectorize.py:332-530]()

---

## Integration with Estimators

### Automatic Vectorization in BaseForecaster

The `BaseForecaster` class automatically uses `VectorizedDF` when a Series-only forecaster receives Panel or Hierarchical data. This is tested in `test_vectorization_series_to_panel` where a Series-only forecaster handles Panel data through internal vectorization.

```mermaid
graph TB
    subgraph "User Code"
        USER["forecaster.fit(y_panel, X_panel)"]
    end
    
    subgraph "BaseForecaster._fit()"
        CHECK_VECTORIZE["Check if vectorization needed<br/>y is Panel/Hierarchical AND<br/>forecaster scitype:y is univariate"]
        
        CREATE_VEC["VectorizedDF(y, iterate_as='Series')"]
        CREATE_VEC_X["VectorizedDF(X) if X is not None"]
        
        ITERATE["Iterate and fit each Series"]
        
        RECONSTRUCT["Reconstruct predictions using<br/>VectorizedDF.reconstruct()"]
    end
    
    subgraph "Series Forecaster"
        FIT_SERIES["_fit(y_series, X_series)<br/>Implemented by subclass"]
    end
    
    USER --> CHECK_VECTORIZE
    CHECK_VECTORIZE -->|"Yes"| CREATE_VEC
    CREATE_VEC --> CREATE_VEC_X
    CREATE_VEC_X --> ITERATE
    
    CHECK_VECTORIZE -->|"No"| FIT_SERIES
    
    ITERATE --> FIT_SERIES
    FIT_SERIES --> RECONSTRUCT
```

**Forecaster Vectorization Flow**

BaseForecaster detects when vectorization is needed and applies it transparently.

### Parallelization Integration

`VectorizedDF` works with the `parallelize()` function for distributed computation. `parallelize()` abstracts backends like `joblib`, `dask`, or `ray`.

```mermaid
graph LR
    subgraph "Vectorization"
        VEC["VectorizedDF(X)"]
        ENUM["enumerate(vec)"]
    end
    
    subgraph "Parallel Execution"
        PARA["parallelize(fun, iter=enumerate(vec),<br/>backend='dask')"]
    end
    
    subgraph "Backends"
        LOKY["loky/multiprocessing"]
        DASK["dask"]
        RAY["ray"]
    end
    
    subgraph "Reconstruction"
        RECON["VectorizedDF.reconstruct(results)"]
    end
    
    VEC --> ENUM
    ENUM --> PARA
    
    PARA --> LOKY
    PARA --> DASK
    PARA --> RAY
    
    LOKY --> RECON
    DASK --> RECON
    RAY --> RECON
```

**Parallelization with VectorizedDF**

The iterator can be passed to `parallelize()` to process instances in parallel across different backends.

Sources: [sktime/forecasting/base/tests/test_base.py:36-88](), [sktime/utils/parallel.py:20-89]()

---

## Usage in Model Evaluation

The `evaluate()` function uses `VectorizedDF` internally when evaluating forecasters on Panel/Hierarchical data. The `_evaluate_window` function is a key entry point for parallelized evaluation of windows.

### Evaluation Workflow

```mermaid
graph TB
    subgraph "Input"
        Y_PANEL["y (Panel/Hierarchical)"]
        FORECASTER["forecaster (Series-only)"]
        CV["cv (Cross-validation splitter)"]
    end
    
    subgraph "Evaluation Setup"
        EVAL["evaluate()"]
        PARA_EVAL["parallelize(_evaluate_window)"]
    end
    
    subgraph "Per-Split Processing"
        EVAL_WINDOW["_evaluate_window(split)<br/>Fit and predict on split"]
        
        DETECT_PANEL["Is y_train Panel/Hierarchical?"]
        
        VECTORIZE["BaseForecaster vectorizes<br/>using VectorizedDF"]
        
        FIT_PREDICT["forecaster.fit().predict()"]
    end
    
    subgraph "Result Aggregation"
        CONCAT["pd.concat(results)<br/>Combine all split results"]
    end
    
    Y_PANEL --> EVAL
    EVAL --> PARA_EVAL
    PARA_EVAL --> EVAL_WINDOW
    
    EVAL_WINDOW --> DETECT_PANEL
    DETECT_PANEL -->|"Yes"| VECTORIZE
    VECTORIZE --> FIT_PREDICT
    DETECT_PANEL -->|"No"| FIT_PREDICT
    
    FIT_PREDICT --> CONCAT
```

**Evaluation with Vectorization**

The `evaluate()` function automatically handles vectorization when needed for Panel/Hierarchical data by delegating to the forecaster's internal vectorization.

Sources: [sktime/forecasting/model_evaluation/_functions.py:153-189](), [sktime/forecasting/model_evaluation/_functions.py:33-43]()

---

## Performance Considerations

### Memory Management

The `remember_data` parameter controls memory usage:

| Setting | Behavior | Use Case |
|---------|----------|----------|
| `remember_data=True` | Stores `X`, `X_multiindex`. | Multiple iterations or reconstruction needed. |
| `remember_data=False` | Only stores indices and metadata. | Single-pass iteration, memory-constrained. |

### Parallelization Strategy

For parallel execution with Panel/Hierarchical data:

1. **Backend Selection**: Use `"dask"`, `"ray"`, or `"loky"` for best compatibility.
2. **Iterator Pattern**: Pass `enumerate(VectorizedDF(X))` to `parallelize()`.
3. **Reconstruction**: Call `reconstruct()` after collecting parallel results.

### Index Frequency Handling

The `_enforce_index_freq()` helper function [sktime/datatypes/_vectorize.py:533-587]() ensures frequency attributes are preserved during iteration, which is critical for time series operations that depend on frequency information.

Sources: [sktime/datatypes/_vectorize.py:63-109](), [sktime/utils/parallel.py:20-89]()

---

## Testing and Validation

### Test Coverage

The vectorization system is tested through multiple test suites:

| Test File | Focus Area |
|-----------|------------|
| [sktime/datatypes/tests/test_vectorize.py]() | Core `VectorizedDF` functionality, constructor validation, and reconstruction. |
| [sktime/forecasting/base/tests/test_base.py:36-144]() | Integration with forecasters for Panel and Hierarchical data. |
| [sktime/forecasting/model_evaluation/tests/test_evaluate.py:170-190]() | Evaluation with cross-validation and parallel backends. |

### Validation Properties

Tests verify that:
1. **Format Preservation**: Reconstruction produces correct mtype.
2. **Metadata Preservation**: Row/column names and index structure maintained.
3. **Instance Count**: Correct number of iterations.
4. **Ordering Preservation**: Instances maintain correct order.

Sources: [sktime/datatypes/tests/test_vectorize.py:1-340](), [sktime/forecasting/base/tests/test_base.py:36-372]()

---

## Common Patterns

### Pattern 1: Apply Series Operation to Panel

```python
# Pseudocode pattern
vec = VectorizedDF(X_panel, iterate_as="Series")
results = [some_series_operation(x) for x in vec]
X_transformed = vec.reconstruct(results, convert_back=True)
```

### Pattern 2: Column-wise Operations

```python
# Pseudocode pattern
vec = VectorizedDF(X, iterate_as="Series", iterate_cols=True)
results = []
for row_idx, col_idx, series in vec.items():
    transformed = transform(series, column=col_idx)
    results.append(transformed)
X_result = vec.reconstruct(results, col_multiindex="flat")
```

### Pattern 3: Parallel Processing

```python
# Pseudocode pattern
vec = VectorizedDF(X_panel)
from sktime.utils.parallel import parallelize

def process(x, meta):
    return some_operation(x)

results = parallelize(
    fun=process,
    iter=vec,
    backend="dask",
    backend_params={"n_jobs": -1}
)
X_result = vec.reconstruct(results, convert_back=True)
```

Sources: [sktime/datatypes/_vectorize.py:332-530](), [sktime/utils/parallel.py:20-89]()

---

# Page: Dataset Loading and I/O

# Dataset Loading and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/datasets.rst](docs/source/api_reference/datasets.rst)
- [sktime/datasets/__init__.py](sktime/datasets/__init__.py)
- [sktime/datasets/_data_io.py](sktime/datasets/_data_io.py)
- [sktime/datasets/_fpp3_loaders.py](sktime/datasets/_fpp3_loaders.py)
- [sktime/datasets/_readers_writers/__init__.py](sktime/datasets/_readers_writers/__init__.py)
- [sktime/datasets/_readers_writers/arff.py](sktime/datasets/_readers_writers/arff.py)
- [sktime/datasets/_readers_writers/long.py](sktime/datasets/_readers_writers/long.py)
- [sktime/datasets/_readers_writers/ts.py](sktime/datasets/_readers_writers/ts.py)
- [sktime/datasets/_readers_writers/tsf.py](sktime/datasets/_readers_writers/tsf.py)
- [sktime/datasets/_readers_writers/tsv.py](sktime/datasets/_readers_writers/tsv.py)
- [sktime/datasets/_readers_writers/utils.py](sktime/datasets/_readers_writers/utils.py)
- [sktime/datasets/_single_problem_loaders.py](sktime/datasets/_single_problem_loaders.py)
- [sktime/datasets/tests/test_data_io.py](sktime/datasets/tests/test_data_io.py)
- [sktime/datasets/tests/test_datadownload.py](sktime/datasets/tests/test_datadownload.py)
- [sktime/datasets/tests/test_readers_writers.py](sktime/datasets/tests/test_readers_writers.py)
- [sktime/datasets/tests/test_single_problem_loaders.py](sktime/datasets/tests/test_single_problem_loaders.py)
- [sktime/utils/strtobool.py](sktime/utils/strtobool.py)

</details>



The `sktime.datasets` module provides a unified interface for accessing built-in datasets, downloading from external repositories (UCR/UEA, Monash, FPP3), and reading/writing time series specific file formats like `.ts`, `.tsf`, and `.arff`.

## Overview and Architecture

The dataset infrastructure is designed to handle different time series `scitypes` (Series, Panel, Hierarchical) and provide them in various `mtypes` (e.g., `pd-multiindex`, `numpy3D`, `nested_univ`) [sktime/datasets/_single_problem_loaders.py:99-113]().

The following diagram illustrates the data flow from raw files or remote repositories into `sktime` data containers:

### Data Flow and Entity Mapping
```mermaid
graph TD
    subgraph "External Repositories"
        UCR["timeseriesclassification.com (.ts)"]
        Monash["forecastingdata.org (.tsf)"]
        FPP3["CRAN (R .rda files)"]
    end

    subgraph "sktime Loaders"
        UCR_L["load_UCR_UEA_dataset"]
        MON_L["load_forecastingdata"]
        FPP_L["load_fpp3"]
    end

    subgraph "I/O Layer"
        TS_R["load_from_tsfile"]
        TSF_R["load_tsf_to_dataframe"]
        ARFF_R["load_from_arff_to_dataframe"]
    end

    subgraph "Internal Processing"
        CONV["sktime.datatypes.convert"]
        DOWN["DatasetDownloader"]
    end

    UCR --> DOWN
    DOWN --> UCR_L
    UCR_L --> TS_R
    Monash --> MON_L
    MON_L --> TSF_R
    FPP3 --> FPP_L
    
    TS_R --> CONV
    TSF_R --> CONV
    
    CONV --> Result["pd.DataFrame / np.ndarray"]
```
**Sources:** [sktime/datasets/_data_io.py:17-21](), [sktime/datasets/_single_problem_loaders.py:67-74](), [sktime/datasets/_fpp3_loaders.py:8-10]().

## Built-in and Single-Problem Loaders

`sktime` includes a variety of "baked-in" datasets for testing and demonstration. These are accessed via specific functions that wrap the underlying I/O logic.

### Classification and Regression Loaders
These loaders typically return `X` (features) and `y` (target). They support a `return_type` parameter to specify the desired `mtype` [sktime/datasets/_single_problem_loaders.py:99-113]().

| Function | Task | Dimensions | Length |
| :--- | :--- | :--- | :--- |
| `load_airline` | Forecasting | Univariate | 144 |
| `load_arrow_head` | Classification | Univariate | 251 |
| `load_basic_motions` | Classification | Multivariate | 100 |
| `load_tecator` | Regression | Univariate | 100 |

**Sources:** [sktime/datasets/_single_problem_loaders.py:20-43](), [sktime/datasets/_single_problem_loaders.py:145-178]().

### Repository Loaders
For large-scale benchmarking, `sktime` provides interfaces to major archives:
*   **UCR/UEA Archive:** `load_UCR_UEA_dataset` downloads and caches datasets from the Time Series Classification archive [sktime/datasets/_single_problem_loaders.py:67-74]().
*   **Monash Forecasting:** `load_forecastingdata` accesses the Monash Time Series Forecasting Repository [sktime/datasets/__init__.py:36]().
*   **FPP3:** `load_fpp3` loads datasets from the "Forecasting: Principles and Practice" (3rd ed) book, converting R `.rda` files to `sktime` formats [sktime/datasets/_fpp3_loaders.py:8-10]().

## File Format Readers and Writers

The library implements custom parsers for time-series specific formats to ensure metadata (like frequency or class labels) is preserved.

### The .ts Format
The `.ts` format is the primary format for classification/regression. It stores metadata in a header (tags starting with `@`) followed by `@data` [sktime/datasets/_readers_writers/ts.py:67-74]().

*   **Reader:** `load_from_tsfile_to_dataframe` [sktime/datasets/_readers_writers/ts.py:32-38]().
*   **Writers:** `write_dataframe_to_tsfile`, `write_ndarray_to_tsfile`, and `write_panel_to_tsfile` [sktime/datasets/_readers_writers/ts.py:8-10]().

### The .tsf Format
Used primarily for forecasting, `.tsf` files support hierarchical data and missing values.
*   **Reader:** `load_tsf_to_dataframe` parses the file and can return a `pd_multiindex_hier` format [sktime/datasets/_readers_writers/tsf.py:112-117]().
*   **Conversion:** The internal `_convert_tsf_to_hierarchical` function handles the transformation of nested series into a flattened MultiIndex DataFrame [sktime/datasets/_readers_writers/tsf.py:16-21]().

### ARFF and Other Formats
*   **ARFF:** `load_from_arff_to_dataframe` and `write_tabular_transformation_to_arff` [sktime/datasets/_readers_writers/arff.py]().
*   **Long Format:** `load_from_long_to_dataframe` for sparse/long-format data [sktime/datasets/_readers_writers/long.py]().

### Implementation Details: I/O Logic
```mermaid
classDiagram
    class DatasetDownloader {
        +hf_repo_name: str
        +fallback_urls: list
        +download(download_path)
    }
    class TSReader {
        +load_from_tsfile_to_dataframe()
        +metadata_started: bool
        +data_started: bool
    }
    class TSFReader {
        +load_tsf_to_dataframe()
        +_convert_tsf_to_hierarchical()
    }

    DatasetDownloader ..> TSReader : "fetches files for"
    TSReader ..> ResultConverter : "outputs to"
    TSFReader ..> ResultConverter : "outputs to"

    class ResultConverter {
        +convert_to(mtype)
        +MTYPE_REGISTER
    }
```
**Sources:** [sktime/datasets/_dataset_downloader.py:59](), [sktime/datasets/_readers_writers/ts.py:32](), [sktime/datasets/_readers_writers/tsf.py:112](), [sktime/datasets/_data_io.py:20]().

## Dataset Management and Caching

`sktime` manages a local cache for downloaded datasets.
*   **Location:** Defaults to `sktime/datasets/data/` or a user-specified `extract_path` [sktime/datasets/_data_io.py:55-58]().
*   **Availability:** `_list_available_datasets` scans the directory for valid `.ts` (TRAIN/TEST pairs) or `.tsf` files [sktime/datasets/_data_io.py:31-40]().
*   **Downloading:** `_cache_dataset` uses `DatasetDownloader` to attempt downloads from primary mirrors (e.g., Hugging Face) or fallback URLs [sktime/datasets/_data_io.py:73-121]().

**Sources:** [sktime/datasets/_data_io.py:31-70](), [sktime/datasets/_data_io.py:73-123]().

## FPP3 Dataset Collection

The `load_fpp3` utility is a specialized loader for datasets from the R ecosystem. It requires the `rdata` soft dependency [sktime/datasets/tests/test_datadownload.py:129-132]().

1.  **Download:** It fetches `.tar.gz` archives from CRAN [sktime/datasets/_fpp3_loaders.py:82-96]().
2.  **Extraction:** Decompresses to a temporary folder and locates `.rda` files [sktime/datasets/_fpp3_loaders.py:100-111]().
3.  **Parsing:** Uses custom constructors (e.g., `_yearmonth_constructor`) to map R's `tsibble` time types to Python `datetime` or `Period` objects [sktime/datasets/_fpp3_loaders.py:114-128]().
4.  **Mtype Mapping:** `_dataset_to_mtype` performs final reshaping into Series or Hierarchical DataFrames [sktime/datasets/_fpp3_loaders.py:154-155]().

**Sources:** [sktime/datasets/_fpp3_loaders.py:73-155]().

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/benchmarking/tests/test_experiments.py](sktime/benchmarking/tests/test_experiments.py)
- [sktime/utils/estimators/_base.py](sktime/utils/estimators/_base.py)
- [sktime/utils/estimators/tests/test_base.py](sktime/utils/estimators/tests/test_base.py)
- [sktime/utils/sampling.py](sktime/utils/sampling.py)
- [sktime/utils/seasonality.py](sktime/utils/seasonality.py)
- [sktime/utils/sklearn/tests/test_sklearn_df_adapt.py](sktime/utils/sklearn/tests/test_sklearn_df_adapt.py)
- [sktime/utils/sklearn/tests/test_sklearn_typing.py](sktime/utils/sklearn/tests/test_sklearn_typing.py)
- [sktime/utils/tests/__init__.py](sktime/utils/tests/__init__.py)
- [sktime/utils/tests/test_sampling.py](sktime/utils/tests/test_sampling.py)
- [sktime/utils/tests/test_seasonal.py](sktime/utils/tests/test_seasonal.py)
- [sktime/utils/tests/test_utils_time_series.py](sktime/utils/tests/test_utils_time_series.py)
- [sktime/utils/validation/tests/__init__.py](sktime/utils/validation/tests/__init__.py)
- [sktime/utils/validation/tests/test_check_window_length.py](sktime/utils/validation/tests/test_check_window_length.py)
- [sktime/utils/validation/tests/test_forecasting.py](sktime/utils/validation/tests/test_forecasting.py)

</details>



This page documents supporting utilities in sktime that provide essential infrastructure for parallelization, time handling, and data consistency. These utilities are used extensively throughout the library to enable efficient computation, flexible time series specification, and automatic broadcasting of operations across data structures.

For details on parallelization and backend configuration, see [Parallelization](#7.1). For details on forecasting horizons and datetime utilities, see [ForecastingHorizon](#7.2). For plotting and validation utilities, see [Plotting and Validation Utilities](#7.3). For soft dependency management, see [Soft Dependency Management](#7.4). For serialization and MLflow integration, see [Serialization and MLflow Integration](#7.5).

---

## Parallelization Infrastructure

The `parallelize()` function in [sktime/utils/parallel.py:20-89]() provides a unified interface for executing loops with different parallelization backends. This abstraction allows sktime to support multiple parallel computing frameworks without requiring changes to calling code.

### Parallelization Architecture

```mermaid
graph TB
    subgraph "Calling Code"
        EVALUATE["evaluate()<br/>model_evaluation/_functions.py"]
        VECDF["VectorizedDF.reconstruct()<br/>datatypes/_vectorize.py"]
    end

    subgraph "Parallelization Layer"
        PARALLELIZE["parallelize(fun, iter, meta)<br/>utils/parallel.py:20"]
        BACKEND_DICT["backend_dict<br/>Maps backend name to type"]
        PARA_DICT["para_dict<br/>Maps type to implementation"]
    end

    subgraph "Backend Implementations"
        NONE["_parallelize_none<br/>Sequential execution"]
        JOBLIB["_parallelize_joblib<br/>joblib.Parallel"]
        DASK["_parallelize_dask<br/>dask.compute"]
        RAY["_parallelize_ray<br/>ray.remote"]
    end

    subgraph "Backend Types"
        NONE_TYPE["'none'"]
        JOBLIB_TYPE["'joblib'<br/>loky, multiprocessing, threading"]
        DASK_TYPE["'dask'"]
        RAY_TYPE["'ray'"]
    end

    EVALUATE --> PARALLELIZE
    VECDF --> PARALLELIZE

    PARALLELIZE --> BACKEND_DICT
    BACKEND_DICT --> PARA_DICT

    PARA_DICT --> NONE
    PARA_DICT --> JOBLIB
    PARA_DICT --> DASK
    PARA_DICT --> RAY

    NONE_TYPE -.-> NONE
    JOBLIB_TYPE -.-> JOBLIB
    DASK_TYPE -.-> DASK
    RAY_TYPE -.-> RAY
```

**Sources:** [sktime/utils/parallel.py:20-111](), [sktime/forecasting/model_evaluation/_functions.py:20-21]()

### Usage in Model Evaluation

The `evaluate()` function uses `parallelize()` to accelerate cross-validation by distributing window-wise evaluations across available resources.

```mermaid
graph LR
    subgraph "evaluate() workflow"
        SPLITS["CV splits<br/>y_train, y_test per fold"]
        EVAL_WIN["_evaluate_window()<br/>Fit & score one fold"]
        PARALLELIZE["parallelize()"]
        RESULTS["Aggregated results<br/>pd.DataFrame"]
    end

    SPLITS --> PARALLELIZE
    PARALLELIZE --> EVAL_WIN
    EVAL_WIN --> RESULTS
```

Each parallel task executes `_evaluate_window()` [sktime/forecasting/model_evaluation/_functions.py:193-215](), which handles fitting the forecaster and calculating scores for a specific temporal split.

**Sources:** [sktime/forecasting/model_evaluation/_functions.py:193-215](), [sktime/utils/parallel.py:20-89]()

For details, see [Parallelization](#7.1).

---

## ForecastingHorizon

The `ForecastingHorizon` class provides a flexible representation of prediction time points with automatic conversion between relative and absolute representations. It is a core utility for the forecasting module, ensuring that prediction indices match the temporal structure of the input data.

| Type | Example | Description |
|------|---------|-------------|
| **Relative** | `[1, 2, 3]` | Steps ahead from the cutoff (last seen data point). |
| **Absolute** | `pd.DatetimeIndex` | Specific timestamps or periods in the future. |

The utility `_select_fh_from_y` [sktime/forecasting/model_evaluation/_functions.py:167-179]() demonstrates how horizons are extracted from series indices, handling both standard and hierarchical indices.

**Sources:** [sktime/forecasting/model_evaluation/_functions.py:167-179](), [sktime/forecasting/model_evaluation/_functions.py:19-19]()

For details, see [ForecastingHorizon](#7.2).

---

## Plotting and Validation Utilities

sktime provides specialized plotting functions and rigorous validation helpers to ensure data consistency across the pipeline.

### Plotting Utilities
Functions like `plot_series` [sktime/utils/plotting.py:14-181]() and `plot_interval` [sktime/utils/plotting.py:183-200]() allow for standardized visualization of time series data and forecast uncertainty (prediction intervals). These utilities handle conversion of various sktime-compatible data types to matplotlib-friendly formats.

### Validation Helpers
Validation utilities ensure that inputs meet the requirements of time series algorithms. Key functions include:
- `check_y` and `check_X` [sktime/utils/validation/forecasting.py:78-152](): Validate forecasting target and exogenous variables.
- `check_series` [sktime/utils/validation/series.py:73-170](): Central validator for time series mtypes.
- `check_cv` [sktime/utils/validation/forecasting.py:155-177](): Validates cross-validation splitters.
- `autocorrelation_seasonality_test` [sktime/utils/seasonality.py:18-66]() performs a seasonality test used in the M4 competition.
- `_pivot_sp` [sktime/utils/seasonality.py:69-168]() and `_unpivot_sp` [sktime/utils/seasonality.py:181-203]() are used for pivoting and unpivoting time series data based on seasonality.

**Sources:** [sktime/utils/plotting.py:14-200](), [sktime/utils/validation/forecasting.py:78-177](), [sktime/utils/validation/series.py:73-170](), [sktime/utils/seasonality.py:18-66](), [sktime/utils/seasonality.py:69-168](), [sktime/utils/seasonality.py:181-203]()

For details, see [Plotting and Validation Utilities](#7.3).

---

## VectorizedDF

The `VectorizedDF` class [sktime/datatypes/_vectorize.py:21-59]() is a wrapper that enables easy iteration and vectorization over instances in Panel or Hierarchical data formats. It allows estimators designed for a single `Series` to be applied automatically to collections of series.

### Vectorization Workflow
1. **Coercion**: Inputs are converted to a standard pandas MultiIndex format via `_coerce_to_df` [sktime/datatypes/_vectorize.py:131-152]().
2. **Iteration**: The utility identifies iteration indices (rows/columns) [sktime/datatypes/_vectorize.py:159-183]().
3. **Reconstruction**: After individual series are processed, `reconstruct()` [sktime/datatypes/_vectorize.py:56-58]() assembles them back into the original scitype (Panel or Hierarchical).

**Sources:** [sktime/datatypes/_vectorize.py:21-183](), [sktime/forecasting/base/tests/test_base.py:43-145]()

---

## Soft Dependency Management

sktime uses a robust system to manage optional dependencies, ensuring the core library remains lightweight while supporting a vast ecosystem of external models.

- **Checking**: `_check_soft_dependencies` is used throughout the codebase to verify if required packages are installed before executing dependent code [sktime/utils/plotting.py:77-83]().
- **Tags**: Estimators use the `python_dependencies` tag to declare requirements.
- **Diagnostics**: The `show_versions` utility (referenced in [sktime/utils/plotting.py]()) helps in debugging environment issues by listing installed versions of key dependencies.

**Sources:** [sktime/utils/plotting.py:77-83](), [sktime/forecasting/model_evaluation/_functions.py:15-15]()

For details, see [Soft Dependency Management](#7.4).

---

## Serialization and MLflow Integration

sktime provides utilities for saving and loading estimators, as well as integration with MLflow for model management.

- **Estimator Save/Load**: The library includes mechanisms for serializing and deserializing estimators, allowing trained models to be persisted and reused.
- **`deep_equals`**: The `deep_equals` utility [sktime/utils/deep_equals.py]() is used for comprehensive comparison of sktime objects, ensuring that saved and loaded models are identical.
- **MLflow Integration**: The `mlflow_sktime` model flavor provides a standardized way to log, load, and deploy sktime models within the MLflow ecosystem.

For details, see [Serialization and MLflow Integration](#7.5).

---

# Page: Parallelization

# Parallelization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/benchmarking/_benchmarking_dataclasses.py](sktime/benchmarking/_benchmarking_dataclasses.py)
- [sktime/benchmarking/_utils.py](sktime/benchmarking/_utils.py)
- [sktime/benchmarking/classification.py](sktime/benchmarking/classification.py)
- [sktime/benchmarking/forecasting.py](sktime/benchmarking/forecasting.py)
- [sktime/benchmarking/tests/test_classification.py](sktime/benchmarking/tests/test_classification.py)
- [sktime/benchmarking/tests/test_forecasting.py](sktime/benchmarking/tests/test_forecasting.py)
- [sktime/datatypes/_vectorize.py](sktime/datatypes/_vectorize.py)
- [sktime/forecasting/model_evaluation/_functions.py](sktime/forecasting/model_evaluation/_functions.py)
- [sktime/forecasting/model_evaluation/tests/test_evaluate.py](sktime/forecasting/model_evaluation/tests/test_evaluate.py)
- [sktime/forecasting/model_selection/tests/test_tune.py](sktime/forecasting/model_selection/tests/test_tune.py)
- [sktime/utils/parallel.py](sktime/utils/parallel.py)
- [sktime/utils/tests/test_parallel.py](sktime/utils/tests/test_parallel.py)

</details>



## Purpose and Scope

This document covers sktime's parallelization infrastructure, which provides a unified interface for executing computations across multiple backends including `joblib`, `dask`, and `ray`. The parallelization system enables accelerated execution of tasks such as forecasting evaluation, cross-validation, and vectorized estimator operations.

For information about data vectorization and iteration over Panel/Hierarchical data, see [Vectorization](#6.2). For model evaluation workflows that utilize parallelization, see [Model Evaluation and Tuning](#3.5).

---

## Architecture Overview

The parallelization system follows a **backend dispatch pattern** where a single `parallelize()` function routes execution to backend-specific implementations based on user configuration. This abstraction allows users to switch between sequential execution, local multiprocessing, and distributed computing frameworks without changing application code.

### High-Level Flow

```mermaid
graph TB
    User["User Code<br/>calls parallelize()"]
    Dispatch["parallelize()<br/>sktime.utils.parallel"]
    Dict["backend_dict<br/>sktime.utils.parallel"]
    ParaDict["para_dict<br/>sktime.utils.parallel"]
    
    None["_parallelize_none()<br/>Sequential list comprehension"]
    Joblib["_parallelize_joblib()<br/>joblib.Parallel"]
    Dask["_parallelize_dask()<br/>dask.compute / dask.delayed"]
    Ray["_parallelize_ray()<br/>ray.remote / ray.get"]
    
    User --> Dispatch
    Dispatch --> Dict
    Dict --> ParaDict
    
    ParaDict --> None
    ParaDict --> Joblib
    ParaDict --> Dask
    ParaDict --> Ray
    
    None --> Results["Returns list<br/>of results"]
    Joblib --> Results
    Dask --> Results
    Ray --> Results
```

**Diagram: Parallelization Backend Dispatch Flow**

Sources: [sktime/utils/parallel.py:20-89](), [sktime/utils/parallel.py:92-102]()

---

## Core Components

### The `parallelize()` Function

The `parallelize()` function is the main entry point for all parallelization operations in sktime. It executes a callable `fun` over elements of an iterable `iter`, optionally passing metadata to each invocation.

**Function Signature:**
```python
parallelize(fun, iter, meta=None, backend=None, backend_params=None)
```

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `fun` | callable | Function with signature `fun(x, meta=meta)` to execute in parallel [sktime/utils/parallel.py:30-31]() |
| `iter` | iterable | Elements to iterate over, passed as first argument to `fun` [sktime/utils/parallel.py:33-35]() |
| `meta` | dict | Optional metadata passed to each `fun` invocation [sktime/utils/parallel.py:37-38]() |
| `backend` | str | Backend identifier: `"None"`, `"loky"`, `"multiprocessing"`, `"threading"`, `"joblib"`, `"dask"`, `"dask_lazy"`, `"ray"` [sktime/utils/parallel.py:41-48]() |
| `backend_params` | dict | Backend-specific configuration parameters [sktime/utils/parallel.py:50-51]() |

**Return Value:**
- List of results from executing `fun(x, meta=meta)` for each `x` in `iter`, in iteration order [sktime/utils/parallel.py:23-24]().
- For `backend="dask_lazy"`, returns list of `dask.delayed` objects instead of computed results [sktime/utils/parallel.py:47-48]().

Sources: [sktime/utils/parallel.py:20-89]()

---

### Backend Dictionary Mapping

The system uses two dictionaries to map backend strings to implementations:

```mermaid
graph LR
    subgraph "Backend String → Type (backend_dict)"
        None1["'None'"] --> none["'none'"]
        Loky["'loky'"] --> joblib1["'joblib'"]
        Multi["'multiprocessing'"] --> joblib2["'joblib'"]
        Thread["'threading'"] --> joblib3["'joblib'"]
        JoblibStr["'joblib'"] --> joblib4["'joblib'"]
        Dask["'dask'"] --> dask1["'dask'"]
        DaskLazy["'dask_lazy'"] --> dask2["'dask'"]
        RayStr["'ray'"] --> ray["'ray'"]
    end
    
    subgraph "Type → Implementation (para_dict)"
        none --> NoneFunc["_parallelize_none"]
        joblib1 --> JoblibFunc["_parallelize_joblib"]
        joblib2 --> JoblibFunc
        joblib3 --> JoblibFunc
        joblib4 --> JoblibFunc
        dask1 --> DaskFunc["_parallelize_dask"]
        dask2 --> DaskFunc
        ray --> RayFunc["_parallelize_ray"]
    end
```

**Diagram: Backend String Resolution**

The `backend_dict` normalizes backend strings to backend types, then `para_dict` maps types to implementation functions.

Sources: [sktime/utils/parallel.py:92-102]()

---

## Backend Implementations

### Sequential Backend (`_parallelize_none`)

The simplest backend executes tasks sequentially using list comprehension. This is the default when no parallelization is needed or available.

**Implementation:**
```python
def _parallelize_none(fun, iter, meta, backend, backend_params):
    ret = [fun(x, meta=meta) for x in iter]
    return ret
```

Sources: [sktime/utils/parallel.py:105-111]()

---

### Joblib Backend (`_parallelize_joblib`)

Supports `joblib.Parallel` for shared-memory parallelization with three first-party backends: `"loky"`, `"multiprocessing"`, and `"threading"`.

**Key Features:**
- Defaults to `n_jobs=-1` (use all available cores) [sktime/utils/parallel.py:143-144]().
- Supports custom third-party joblib backends via `backend="joblib"` with `backend_params={"backend": "custom_backend"}` [sktime/utils/parallel.py:122-135]().
- Uses `joblib.delayed` for evaluation [sktime/utils/parallel.py:146]().

Sources: [sktime/utils/parallel.py:114-150]()

---

### Dask Backend (`_parallelize_dask`)

Integrates with Dask for distributed computing across multiple machines or lazy evaluation patterns.

**Key Features:**
- Returns computed results for `backend="dask"` via `compute(*lazy, **backend_params)` [sktime/utils/parallel.py:158-159]().
- Returns `dask.delayed` objects for `backend="dask_lazy"` (deferred execution) [sktime/utils/parallel.py:160-161]().

Sources: [sktime/utils/parallel.py:153-164]()

---

### Ray Backend (`_parallelize_ray`)

Integrates with Ray for distributed computing with fault tolerance and resource management.

**Implementation Details:**
- Uses `@ray.remote` decorator for task distribution [sktime/utils/parallel.py:184]().
- Maintains result ordering via dictionary mapping and `ray.get()` on finished references [sktime/utils/parallel.py:207-217]().
- Uses `ray.wait()` for optimized retrieval of completed tasks [sktime/utils/parallel.py:210-213]().
- `backend_params` for Ray can include `ray_remote_args` (for `ray.init`), `shutdown_ray`, `logger_name`, and `mute_warnings` [sktime/utils/parallel.py:69-74]().

Sources: [sktime/utils/parallel.py:167-220](), [sktime/utils/parallel.py:69-74]()

---

## Usage Patterns

### Model Evaluation

The `evaluate()` function uses parallelization for cross-validation when `strategy="refit"`. Sequential strategies (`"update"`, `"no-update_params"`) cannot be parallelized due to state dependencies.

```mermaid
graph TB
    Evaluate["evaluate()<br/>sktime.forecasting.model_evaluation"]
    Check["Check strategy"]
    
    Sequential["Sequential execution<br/>(update/no-update_params)"]
    Parallel["Parallel execution<br/>(refit strategy)"]
    
    Loop["for x in enumerate(yx_splits)"]
    ParallelizeCall["parallelize()<br/>fun=_evaluate_window"]
    
    Results["Concatenate results<br/>pd.DataFrame"]
    
    Evaluate --> Check
    Check -->|"strategy in<br/>['update', 'no-update_params']"| Sequential
    Check -->|"strategy == 'refit'"| Parallel
    
    Sequential --> Loop
    Parallel --> ParallelizeCall
    
    Loop --> Results
    ParallelizeCall --> Results
```

**Diagram: Parallelization in evaluate() Function**

Sources: [sktime/forecasting/model_evaluation/_functions.py:798-824]()

---

### Vectorized Estimator Operations

The `VectorizedDF` class uses parallelization to fit estimators across Panel/Hierarchical data slices via the `vectorize_est()` method.

```mermaid
graph TB
    VectorizeEst["VectorizedDF.vectorize_est()<br/>sktime.datatypes._vectorize"]
    PrepArgs["Prepare arguments<br/>broadcast VectorizedDF"]
    BuildCallable["_make_vectorization_callable()<br/>Wrap estimator method"]
    
    ParallelCall["parallelize()<br/>over instances"]
    
    Sequential["backend=None"]
    DaskLazy["backend='dask_lazy'"]
    Others["other backends"]
    
    ReconstructDF["Reconstruct pd.DataFrame<br/>from results"]
    ReconstructDask["Return delayed objects<br/>in pd.DataFrame"]
    
    VectorizeEst --> PrepArgs
    PrepArgs --> BuildCallable
    BuildCallable --> ParallelCall
    
    ParallelCall --> Sequential
    ParallelCall --> DaskLazy
    ParallelCall --> Others
    
    Sequential --> ReconstructDF
    Others --> ReconstructDF
    DaskLazy --> ReconstructDask
```

**Diagram: Parallelization in VectorizedDF.vectorize_est()**

Sources: [sktime/datatypes/_vectorize.py:454-684](), [sktime/datatypes/_vectorize.py:18-18]()

---

## Integration with Configuration System

Parallelization backends can be configured at the estimator level using sktime's configuration system, which is verified in tests using `BACKENDS` fixtures [sktime/forecasting/model_evaluation/tests/test_evaluate.py:78]().

**Configuration Keys:**

| Key | Equivalent Parameter | Description |
|-----|---------------------|-------------|
| `backend:parallel` | `backend` | Backend string identifier |
| `backend:parallel:params` | `backend_params` | Backend-specific parameters |

Sources: [sktime/benchmarking/forecasting.py:49-91](), [sktime/benchmarking/classification.py:32-75]()

---

## Testing Infrastructure

### Test Fixtures

The `_get_parallel_test_fixtures()` function generates parameter combinations for testing backends:

```python
from sktime.utils.parallel import _get_parallel_test_fixtures

# Get fixtures with estimator naming convention
fixtures_estimator = _get_parallel_test_fixtures("estimator")

# Get fixtures with config naming convention
fixtures_config = _get_parallel_test_fixtures("config")
```

Sources: [sktime/utils/parallel.py:229-290](), [sktime/forecasting/model_evaluation/tests/test_evaluate.py:66-66]()

---

## Error Handling

### Backend Validation

The system validates backend availability. For instance, `dask` or `ray` usage triggers soft dependency checks [sktime/utils/parallel.py:169-172]().

### Joblib Backend Specification

When using `backend="joblib"` for custom backends, the backend must be explicitly specified in `backend_params` or a `ValueError` is raised [sktime/utils/parallel.py:122-135]().

Sources: [sktime/utils/parallel.py:114-150](), [sktime/forecasting/model_evaluation/_functions.py:702-713]()

---

# Page: ForecastingHorizon

# ForecastingHorizon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/classification/early_classification/_probability_threshold.py](sktime/classification/early_classification/_probability_threshold.py)
- [sktime/forecasting/base/_fh.py](sktime/forecasting/base/_fh.py)
- [sktime/forecasting/base/tests/test_fh.py](sktime/forecasting/base/tests/test_fh.py)
- [sktime/forecasting/model_selection/__init__.py](sktime/forecasting/model_selection/__init__.py)
- [sktime/utils/datetime.py](sktime/utils/datetime.py)
- [sktime/utils/deep_equals/__init__.py](sktime/utils/deep_equals/__init__.py)
- [sktime/utils/tests/test_datetime.py](sktime/utils/tests/test_datetime.py)
- [sktime/utils/tests/test_warnings.py](sktime/utils/tests/test_warnings.py)
- [sktime/utils/warnings.py](sktime/utils/warnings.py)

</details>



The `ForecastingHorizon` class provides a unified interface for specifying prediction horizons in time series forecasting. It handles the distinction between relative horizons (steps ahead from cutoff) and absolute horizons (specific time points), manages type conversions, and ensures compatibility with various pandas index types.

**Scope**: This document covers the `ForecastingHorizon` class implementation, its type system, conversion methods, and integration with forecasters. For information about forecasting pipelines that use `ForecastingHorizon`, see [Forecasting Pipelines](#3.2). For model evaluation using forecasting horizons, see [Model Evaluation and Tuning](#3.5).

---

## Core Concepts

### Relative vs Absolute Horizons

The `ForecastingHorizon` class distinguishes between two fundamental representations:

- **Relative horizon**: Represents steps ahead from the end of training data (cutoff point). Examples: `[1, 2, 3]` means 1, 2, and 3 steps ahead.
- **Absolute horizon**: Represents specific time points. Examples: `[pd.Period('2020-01'), pd.Period('2020-02')]`.

This distinction is critical for forecasting workflows where predictions may need to be expressed in either form depending on context.

**Type System Diagram**

```mermaid
graph TB
    subgraph "Input Types"
        INT["int<br/>Single step"]
        RANGE["range<br/>Range of steps"]
        LIST["list<br/>List of steps"]
        ARRAY["np.ndarray<br/>Array of steps"]
        PDINDEX["pd.Index subtypes<br/>Int64Index, PeriodIndex,<br/>DatetimeIndex, TimedeltaIndex"]
        TIMEDELTA["pd.Timedelta / pd.DateOffset<br/>Single duration"]
    end
    
    subgraph "ForecastingHorizon Internal"
        FH["ForecastingHorizon<br/>_values: pd.Index<br/>_is_relative: bool<br/>_freq: pd.offset"]
    end
    
    subgraph "Valid Relative Types"
        REL_INT["pd.Index (integer)<br/>pd.TimedeltaIndex"]
    end
    
    subgraph "Valid Absolute Types"
        ABS_DATETIME["pd.DatetimeIndex<br/>pd.PeriodIndex<br/>pd.Index (integer)"]
    end
    
    INT --> FH
    RANGE --> FH
    LIST --> FH
    ARRAY --> FH
    PDINDEX --> FH
    TIMEDELTA --> FH
    
    FH --> REL_INT
    FH --> ABS_DATETIME
```

Sources: [sktime/forecasting/base/_fh.py:75-149](), [sktime/forecasting/base/_fh.py:200-325]()

### Supported Index Types

The class internally validates and converts inputs to pandas Index types according to these rules:

| Input Type | Converted To | Use Case | is_relative Default |
|------------|--------------|----------|-------------------|
| `int` | `pd.Index([int], dtype=int)` | Single step ahead | `True` |
| `range` | `pd.Index(range)` | Sequence of steps | `True` |
| `list[int]` | `pd.Index(list, dtype=int)` | Multiple specific steps | `True` |
| `np.ndarray[int]` | `pd.Index(array, dtype=int)` | Array of steps | `True` |
| `pd.Timedelta` | `pd.Index([Timedelta])` | Single duration | `True` |
| `list[Timedelta]` | `pd.TimedeltaIndex` | Multiple durations | `True` |
| `pd.DatetimeIndex` | `pd.DatetimeIndex` | Absolute timestamps | `False` |
| `pd.PeriodIndex` | `pd.PeriodIndex` | Absolute periods | `False` |

Sources: [sktime/forecasting/base/_fh.py:75-149](), [sktime/forecasting/base/tests/test_fh.py:58-125]()

---

## Class Structure and Key Methods

### ForecastingHorizon Class Architecture

```mermaid
graph TB
    subgraph "Initialization"
        INIT["ForecastingHorizon.__init__<br/>values, is_relative, freq"]
        CHECK_VALUES["_check_values<br/>Validate and convert inputs"]
        CHECK_FREQ["_check_freq<br/>Extract frequency info"]
    end
    
    subgraph "Core Attributes"
        VALUES["_values: pd.Index<br/>Sorted validated values"]
        IS_REL["_is_relative: bool<br/>Horizon type flag"]
        FREQ["_freq: pd.offset<br/>Frequency information"]
    end
    
    subgraph "Conversion Methods"
        TO_REL["to_relative(cutoff)<br/>Convert to relative horizon"]
        TO_ABS["to_absolute(cutoff)<br/>Convert to absolute horizon"]
        TO_ABS_IDX["to_absolute_index(cutoff)<br/>Return pd.Index"]
        TO_ABS_INT["to_absolute_int(start, cutoff)<br/>Zero-based integers"]
        TO_INDEXER["to_indexer(cutoff)<br/>Array indexer"]
    end
    
    subgraph "Output Methods"
        TO_PANDAS["to_pandas()<br/>Return wrapped pd.Index"]
        TO_NUMPY["to_numpy()<br/>Return numpy array"]
        GET_IDX["get_expected_pred_idx<br/>Construct prediction index"]
    end
    
    subgraph "Filtering Methods"
        TO_IN["to_in_sample(cutoff)<br/>Filter in-sample values"]
        TO_OUT["to_out_of_sample(cutoff)<br/>Filter OOS values"]
        IS_ALL_IN["is_all_in_sample(cutoff)<br/>Check if purely in-sample"]
        IS_ALL_OUT["is_all_out_of_sample(cutoff)<br/>Check if purely OOS"]
    end
    
    subgraph "Delegated Methods"
        DELEGATE["__len__, __getitem__<br/>__add__, __sub__, etc.<br/>min, max<br/>(Delegated to pd.Index)"]
    end
    
    INIT --> CHECK_VALUES
    INIT --> CHECK_FREQ
    CHECK_VALUES --> VALUES
    INIT --> IS_REL
    CHECK_FREQ --> FREQ
    
    VALUES --> TO_REL
    VALUES --> TO_ABS
    VALUES --> TO_PANDAS
    VALUES --> DELEGATE
    
    TO_REL --> TO_ABS
    TO_ABS --> TO_ABS_IDX
    TO_ABS_IDX --> TO_ABS_INT
    
    IS_REL --> TO_IN
    IS_REL --> TO_OUT
```

Sources: [sktime/forecasting/base/_fh.py:200-836](), [sktime/forecasting/base/_fh.py:35-59]()

### Constructor and Properties

**Constructor Signature**: [sktime/forecasting/base/_fh.py:276-325]()
```python
ForecastingHorizon(values=None, is_relative=None, freq=None)
```

**Parameters**:
- `values`: Integer, list, array, or pandas Index specifying horizon values.
- `is_relative`: Boolean flag (if `None`, inferred from value types).
- `freq`: Frequency string or pandas offset (optional, for datetime operations).

**Key Properties**:
- `is_relative`: Boolean indicating if horizon is relative to cutoff [sktime/forecasting/base/_fh.py:354-368]().
- `freq`: Frequency string extracted from wrapped index or provided frequency [sktime/forecasting/base/_fh.py:381-422]().

Sources: [sktime/forecasting/base/_fh.py:276-422]()

---

## Type Conversions and Validation

### Input Validation Flow

```mermaid
graph TB
    INPUT["User Input<br/>values, is_relative, freq"]
    
    CHECK_VAL["_check_values(values)"]
    
    subgraph "Value Validation"
        IS_VALID_TYPE{"Valid Index Type?"}
        IS_INT{"int or range?"}
        IS_TIMEDELTA{"Timedelta or<br/>DateOffset?"}
        IS_ARRAY{"Array-like?"}
        CONVERT["Convert to pd.Index"]
        CHECK_DUP{"Duplicates?"}
        SORT["Sort values"]
    end
    
    subgraph "Type Inference"
        INFER_REL{"is_relative<br/>provided?"}
        CHECK_TYPE{"Check value<br/>types"}
        SET_REL["Set _is_relative<br/>based on types"]
    end
    
    subgraph "Frequency Handling"
        HAS_FREQ{"freq in values<br/>or provided?"}
        EXTRACT_FREQ["_check_freq<br/>Extract frequency"]
        SET_FREQ["Set _freq attribute"]
    end
    
    VALID["Valid ForecastingHorizon"]
    ERROR["Raise TypeError<br/>or ValueError"]
    
    INPUT --> CHECK_VAL
    CHECK_VAL --> IS_VALID_TYPE
    
    IS_VALID_TYPE -->|Yes| CHECK_DUP
    IS_VALID_TYPE -->|No| IS_INT
    IS_INT -->|Yes| CONVERT
    IS_INT -->|No| IS_TIMEDELTA
    IS_TIMEDELTA -->|Yes| CONVERT
    IS_TIMEDELTA -->|No| IS_ARRAY
    IS_ARRAY -->|Yes| CONVERT
    IS_ARRAY -->|No| ERROR
    
    CONVERT --> CHECK_DUP
    CHECK_DUP -->|No duplicates| SORT
    CHECK_DUP -->|Has duplicates| ERROR
    
    SORT --> INFER_REL
    INFER_REL -->|Yes| HAS_FREQ
    INFER_REL -->|No| CHECK_TYPE
    CHECK_TYPE --> SET_REL
    SET_REL --> HAS_FREQ
    
    HAS_FREQ -->|Yes| EXTRACT_FREQ
    HAS_FREQ -->|No| VALID
    EXTRACT_FREQ --> SET_FREQ
    SET_FREQ --> VALID
```

Sources: [sktime/forecasting/base/_fh.py:75-149](), [sktime/forecasting/base/_fh.py:288-325](), [sktime/forecasting/base/_fh.py:156-178]()

### Conversion Between Relative and Absolute

The core functionality of `ForecastingHorizon` is seamless conversion between relative and absolute representations:

**Key Conversion Methods**:

1. **`to_relative(cutoff)`**: Converts absolute horizon to relative [sktime/forecasting/base/_fh.py:455-484]().
   - Requires cutoff point (last training time point).
   - Returns new `ForecastingHorizon` with `is_relative=True`.
   - Computes steps by subtracting cutoff from absolute values.

2. **`to_absolute(cutoff)`**: Converts relative horizon to absolute [sktime/forecasting/base/_fh.py:486-514]().
   - Requires cutoff point.
   - Returns new `ForecastingHorizon` with `is_relative=False`.
   - Computes absolute times by adding steps to cutoff.

3. **`to_absolute_index(cutoff)`**: Returns absolute values as pandas Index [sktime/forecasting/base/_fh.py:516-539]().
   - Convenience method wrapping `to_absolute().to_pandas()`.

4. **`to_absolute_int(start, cutoff)`**: Returns zero-based integer positions [sktime/forecasting/base/_fh.py:541-564]().
   - Converts to absolute, then to integer positions relative to `start`.

**Conversion Implementation Diagram**:

```mermaid
graph LR
    subgraph "Relative Horizon"
        REL_FH["ForecastingHorizon<br/>values: [1, 2, 3]<br/>is_relative: True"]
        REL_IDX["pd.Index([1, 2, 3])<br/>dtype: int"]
    end
    
    subgraph "Conversion Operations"
        TO_ABS["to_absolute(cutoff)<br/>Add steps to cutoff"]
        TO_REL["to_relative(cutoff)<br/>Subtract cutoff"]
        CACHED["_to_absolute_cached<br/>_to_relative_cached<br/>(LRU cached via _HashIndex)"]
    end
    
    subgraph "Absolute Horizon"
        ABS_FH["ForecastingHorizon<br/>values: [2020-01, 2020-02, 2020-03]<br/>is_relative: False"]
        ABS_IDX["pd.PeriodIndex<br/>or pd.DatetimeIndex"]
    end
    
    REL_FH --> REL_IDX
    REL_IDX --> TO_ABS
    TO_ABS --> ABS_IDX
    ABS_IDX --> ABS_FH
    
    ABS_FH --> ABS_IDX
    ABS_IDX --> TO_REL
    TO_REL --> REL_IDX
    REL_IDX --> REL_FH
    
    TO_ABS -.->|Uses| CACHED
    TO_REL -.->|Uses| CACHED
```

Sources: [sktime/forecasting/base/_fh.py:455-514](), [sktime/forecasting/base/_fh.py:848-913]()

---

## Frequency Management

### Frequency Inference and Validation

The `ForecastingHorizon` class manages frequency information to enable accurate datetime arithmetic:

**Frequency Extraction Logic**:

```mermaid
graph TB
    FREQ_INPUT["freq parameter or<br/>cutoff with freq"]
    
    CHECK_FREQ["_check_freq(obj)"]
    
    subgraph "Frequency Extraction"
        IS_OFFSET{"Is pd.offsets.BaseOffset?"}
        HAS_CUTOFF{"Has cutoff<br/>attribute?"}
        IS_PERIOD{"Is pd.Period<br/>or pd.Index?"}
        IS_STRING{"Is string or None?"}
        EXTRACT["_extract_freq_from_cutoff<br/>from object"]
        TO_OFFSET["_to_offset_compat(string)"]
    end
    
    subgraph "Frequency Validation"
        EXISTING{"Existing _freq?"}
        COMPARE{"Frequencies<br/>equal?"}
        UPDATE["Update _freq"]
        ERROR["Raise ValueError"]
    end
    
    DONE["_freq set"]
    
    FREQ_INPUT --> CHECK_FREQ
    CHECK_FREQ --> IS_OFFSET
    
    IS_OFFSET -->|Yes| DONE
    IS_OFFSET -->|No| HAS_CUTOFF
    HAS_CUTOFF -->|Yes| EXTRACT
    HAS_CUTOFF -->|No| IS_PERIOD
    IS_PERIOD -->|Yes| EXTRACT
    IS_PERIOD -->|No| IS_STRING
    IS_STRING -->|Yes| TO_OFFSET
    IS_STRING -->|No| DONE
    
    EXTRACT --> DONE
    TO_OFFSET --> DONE
```

Sources: [sktime/forecasting/base/_fh.py:156-178](), [sktime/forecasting/base/_fh.py:180-194](), [sktime/forecasting/base/_fh.py:381-422]()

### Frequency in Conversions

Frequency information is critical for datetime-based conversions:

- **Integer to timedelta**: Uses frequency to convert relative integer steps to time durations.
- **Duration coercion**: Converts `pd.Timedelta` or `pd.DateOffset` to integer steps via `_coerce_duration_to_int` [sktime/utils/datetime.py:19-61]().

The frequency handling integrates with utility functions in `sktime.utils.datetime`:
- `_get_intervals_count_and_unit(freq)`: Extracts count and unit from frequency string [sktime/utils/datetime.py:82-95]().
- `_shift(x, by, return_index)`: Shifts time points by frequency-aware steps [sktime/utils/datetime.py:200-207]().

Sources: [sktime/utils/datetime.py:19-207]()

---

## Integration with Forecasters

### Usage in BaseForecaster

The `ForecastingHorizon` is tightly integrated with the forecasting interface:

**Forecaster-ForecastingHorizon Interaction**:

```mermaid
graph TB
    subgraph "User Code"
        USER["forecaster.predict(fh)"]
        FH_INPUT["fh: int, list, array,<br/>ForecastingHorizon, or None"]
    end
    
    subgraph "BaseForecaster"
        FIT["fit(y, X, fh)"]
        PREDICT["predict(fh, X)"]
        CHECK_FH["_check_fh(fh)<br/>Coerce to ForecastingHorizon"]
        SET_FH["self.fh = fh_converted"]
        UPDATE_CUTOFF["self.cutoff = y.index[-1]"]
    end
    
    subgraph "ForecastingHorizon Usage"
        TO_ABS["fh.to_absolute(cutoff)<br/>Get absolute time points"]
        GET_IDX["fh.get_expected_pred_idx(y)<br/>Construct prediction index"]
        IS_RELATIVE["fh.is_relative<br/>Check horizon type"]
    end
    
    subgraph "Output"
        Y_PRED["y_pred: pd.Series/DataFrame<br/>Index from get_expected_pred_idx"]
    end
    
    USER --> FH_INPUT
    FH_INPUT --> PREDICT
    PREDICT --> CHECK_FH
    CHECK_FH --> SET_FH
    FIT --> UPDATE_CUTOFF
    
    PREDICT --> TO_ABS
    PREDICT --> GET_IDX
    TO_ABS --> GET_IDX
    
    GET_IDX --> Y_PRED
```

Sources: [sktime/forecasting/base/_fh.py:749-829]()

### Prediction Index Construction

The `get_expected_pred_idx` method constructs the expected index for prediction outputs [sktime/forecasting/base/_fh.py:749-829]().

**Hierarchical Index Construction**:

```mermaid
graph TB
    INPUT["y: Hierarchical data<br/>MultiIndex with time at level -1"]
    
    CHECK_CUTOFF{"cutoff<br/>provided?"}
    GET_CUTOFF["get_cutoff(y)<br/>Extract from data"]
    USE_CUTOFF["Use provided cutoff"]
    
    GET_INST["y_inst_idx = index.droplevel(-1).unique()<br/>Get instance indices"]
    
    TO_ABS["fh_idx = to_absolute_index(cutoff)<br/>Get time indices"]
    
    SORT_CHECK{"sort_by_time?"}
    
    COMBINE_TIME["fh_list = [(x, y) for y in fh_idx<br/>for x in y_inst_idx]<br/>Sort by time first"]
    
    COMBINE_INST["fh_list = [(x, y) for x in y_inst_idx<br/>for y in fh_idx]<br/>Sort by instance first"]
    
    BUILD_MI["pd.MultiIndex(fh_list)<br/>Build multi-index"]
    
    SET_NAMES["Set index names<br/>from y.index.names"]
    
    RETURN["Return MultiIndex"]
    
    INPUT --> CHECK_CUTOFF
    CHECK_CUTOFF -->|No| GET_CUTOFF
    CHECK_CUTOFF -->|Yes| USE_CUTOFF
    GET_CUTOFF --> GET_INST
    USE_CUTOFF --> GET_INST
    
    GET_INST --> TO_ABS
    TO_ABS --> SORT_CHECK
    
    SORT_CHECK -->|Yes| COMBINE_TIME
    SORT_CHECK -->|No| COMBINE_INST
    
    COMBINE_TIME --> BUILD_MI
    COMBINE_INST --> BUILD_MI
    
    BUILD_MI --> SET_NAMES
    SET_NAMES --> RETURN
```

Sources: [sktime/forecasting/base/_fh.py:749-829]()

---

## Advanced Features

### Method Delegation

The `ForecastingHorizon` class delegates many pandas Index methods to its internal `_values` attribute via the `_delegator` helper [sktime/forecasting/base/_fh.py:62-72]().

**Delegated Methods**: [sktime/forecasting/base/_fh.py:35-59]()
- Arithmetic: `__add__`, `__sub__`, `__mul__`, `__div__`, etc.
- Comparison: `__eq__`, `__ne__`, `__lt__`, `__le__`, `__gt__`, `__ge__`.
- Indexing: `__getitem__`, `__len__`.
- Aggregation: `min`, `max`.

Sources: [sktime/forecasting/base/_fh.py:35-73]()

### Caching for Performance

The conversion methods use LRU caching to improve performance when repeatedly converting between relative and absolute representations:

- **Implementation**: Uses `_HashIndex` wrapper to make pandas Index hashable for `@lru_cache` [sktime/forecasting/base/_fh.py:838-847]().
- **Functions**: `_to_absolute_cached` and `_to_relative_cached` [sktime/forecasting/base/_fh.py:848-913]().

Sources: [sktime/forecasting/base/_fh.py:838-913]()

### In-Sample vs Out-of-Sample Filtering

The class provides methods to filter horizon values based on their position relative to the cutoff:

1. **`to_in_sample(cutoff)`**: Returns values ≤ cutoff [sktime/forecasting/base/_fh.py:566-586]().
2. **`to_out_of_sample(cutoff)`**: Returns values > cutoff [sktime/forecasting/base/_fh.py:588-608]().
3. **`is_all_in_sample(cutoff)`**: Boolean check [sktime/forecasting/base/_fh.py:610-625]().
4. **`is_all_out_of_sample(cutoff)`**: Boolean check [sktime/forecasting/base/_fh.py:627-643]().

Sources: [sktime/forecasting/base/_fh.py:566-643]()

### Contiguity Checking

The `_is_contiguous` method checks if horizon values form a contiguous sequence [sktime/forecasting/base/_fh.py:677-748](). It handles:
- **Integer indices**: Checks if all integers between min and max exist.
- **TimedeltaIndex**: Infers minimum step size.
- **PeriodIndex**: Converts to integer ordinals.
- **DatetimeIndex**: Requires frequency information.

Sources: [sktime/forecasting/base/_fh.py:677-748]()

---

## Example Usage Patterns

### Basic Construction and Conversion

```python
# Create relative horizon
fh = ForecastingHorizon([1, 2, 3])
assert fh.is_relative == True

# Convert to absolute (requires cutoff)
cutoff = pd.Period('2020-12', 'M')
fh_abs = fh.to_absolute(cutoff)
# Result: ForecastingHorizon([2021-01, 2021-02, 2021-03], is_relative=False)
```

### Usage in Forecasting Pipeline

The `ForecastingHorizon` is often passed into the `predict` call of a pipeline, where it is used to construct the output series index [sktime/forecasting/base/_fh.py:749-760]().

### Frequency Specification

```python
# Explicit frequency for datetime conversions
fh = ForecastingHorizon([1, 2, 3], freq='M')
```

Sources: [sktime/forecasting/base/tests/test_fh.py:434-442](), [sktime/forecasting/base/tests/test_fh.py:625-635]()

---

## Testing and Validation

The `ForecastingHorizon` class includes comprehensive tests in `sktime/forecasting/base/tests/test_fh.py`:

- **Type validation**: Ensures invalid types raise `TypeError` [sktime/forecasting/base/_fh.py:131-144]().
- **Duplicate detection**: Ensures duplicate values raise `ValueError` [sktime/forecasting/base/_fh.py:147-150]().
- **Conversion accuracy**: Validates round-trip conversions preserve values [sktime/forecasting/base/tests/test_fh.py:449-483]().
- **Frequency handling**: Tests various frequency strings and anchored frequencies [sktime/forecasting/base/tests/test_fh.py:410-427]().

Sources: [sktime/forecasting/base/tests/test_fh.py:1-856]()

---

# Page: Plotting and Validation Utilities

# Plotting and Validation Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/utils.rst](docs/source/api_reference/utils.rst)
- [examples/01b_forecasting_proba.ipynb](examples/01b_forecasting_proba.ipynb)
- [sktime/benchmarking/tests/test_experiments.py](sktime/benchmarking/tests/test_experiments.py)
- [sktime/forecasting/base/_sktime.py](sktime/forecasting/base/_sktime.py)
- [sktime/forecasting/online_learning/tests/test_online_learning.py](sktime/forecasting/online_learning/tests/test_online_learning.py)
- [sktime/forecasting/tests/_config.py](sktime/forecasting/tests/_config.py)
- [sktime/pipeline/__init__.py](sktime/pipeline/__init__.py)
- [sktime/pipeline/_make_pipeline.py](sktime/pipeline/_make_pipeline.py)
- [sktime/pipeline/_sklearn_to_sktime.py](sktime/pipeline/_sklearn_to_sktime.py)
- [sktime/transformations/hierarchical/aggregate.py](sktime/transformations/hierarchical/aggregate.py)
- [sktime/transformations/hierarchical/tests/test_aggregate.py](sktime/transformations/hierarchical/tests/test_aggregate.py)
- [sktime/utils/_testing/hierarchical.py](sktime/utils/_testing/hierarchical.py)
- [sktime/utils/estimators/_base.py](sktime/utils/estimators/_base.py)
- [sktime/utils/estimators/tests/test_base.py](sktime/utils/estimators/tests/test_base.py)
- [sktime/utils/plotting.py](sktime/utils/plotting.py)
- [sktime/utils/sampling.py](sktime/utils/sampling.py)
- [sktime/utils/seasonality.py](sktime/utils/seasonality.py)
- [sktime/utils/sklearn/tests/test_sklearn_df_adapt.py](sktime/utils/sklearn/tests/test_sklearn_df_adapt.py)
- [sktime/utils/sklearn/tests/test_sklearn_typing.py](sktime/utils/sklearn/tests/test_sklearn_typing.py)
- [sktime/utils/tests/__init__.py](sktime/utils/tests/__init__.py)
- [sktime/utils/tests/test_plotting.py](sktime/utils/tests/test_plotting.py)
- [sktime/utils/tests/test_sampling.py](sktime/utils/tests/test_sampling.py)
- [sktime/utils/tests/test_seasonal.py](sktime/utils/tests/test_seasonal.py)
- [sktime/utils/tests/test_utils_time_series.py](sktime/utils/tests/test_utils_time_series.py)
- [sktime/utils/validation/__init__.py](sktime/utils/validation/__init__.py)
- [sktime/utils/validation/forecasting.py](sktime/utils/validation/forecasting.py)
- [sktime/utils/validation/series.py](sktime/utils/validation/series.py)
- [sktime/utils/validation/tests/__init__.py](sktime/utils/validation/tests/__init__.py)
- [sktime/utils/validation/tests/test_check_window_length.py](sktime/utils/validation/tests/test_check_window_length.py)
- [sktime/utils/validation/tests/test_forecasting.py](sktime/utils/validation/tests/test_forecasting.py)

</details>



This page documents `sktime`'s utilities for visualizing time series data and validating inputs related to forecasting and series manipulation. These utilities ensure that data structures conform to the expected `sktime` formats (mtypes/scitypes) and provide standard ways to inspect series, correlations, and prediction intervals.

## Plotting Utilities

The plotting module provides high-level functions built on `matplotlib` and `seaborn` to visualize time series data, specifically tailored for forecasting workflows.

### Series Visualization (`plot_series`)
The `plot_series` function is the primary utility for visualizing one or multiple time series on a single plot [sktime/utils/plotting.py:14-24](). It handles the conversion of various `sktime` compatible formats into a standard visualization format and automatically manages time indices, including `PeriodIndex` conversion to `Timestamp` for compatibility with `matplotlib` [sktime/utils/plotting.py:135-139]().

Key capabilities include:
*   **Comparison**: Plotting multiple series with distinct labels, markers, and colors [sktime/utils/plotting.py:149-156]().
*   **Prediction Intervals**: Overlaying uncertainty bounds generated by `predict_interval()` [sktime/utils/plotting.py:54-56](). The `plot_interval` helper function is used internally for this purpose [sktime/utils/plotting.py:183-193]().
*   **Index Handling**: Validating index consistency across multiple series to ensure they can be meaningfully compared on the same x-axis [sktime/utils/plotting.py:126-127]().

### Correlation and Lag Plots
Beyond simple series plotting, `sktime` provides specialized statistical plots:
*   `plot_correlations`: Visualizes ACF (Autocorrelation Function) and PACF (Partial Autocorrelation Function) [sktime/utils/plotting.py:5-5]().
*   `plot_lags`: Visualizes the relationship between a series and its lagged versions [sktime/utils/plotting.py:5-5]().
*   `plot_windows`: Visualizes temporal splitting strategies (e.g., sliding or expanding windows) [sktime/utils/plotting.py:5-5]().
*   `plot_calibration`: Plots calibration curves for probabilistic forecasts [sktime/utils/plotting.py:5-5]().

### Logic Flow: Plotting a Series with Intervals
The following diagram illustrates the data flow when calling `plot_series` with a prediction interval.

**Diagram: Plotting Logic Flow**
```mermaid
graph TD
    subgraph "Input Space"
        Y["series (pd.Series/pd.DataFrame)"]
        PI["pred_interval (pd.DataFrame)"]
    end

    subgraph "sktime.utils.plotting"
        PS["plot_series()"]
        PIN["plot_interval()"]
        CVT["convert_to('pd.Series')"]
    end

    subgraph "sktime.utils.validation"
        CY["check_y()"]
        CI["check_interval_df()"]
    end

    Y --> PS
    PS --> CY
    CY --> CVT
    PI --> PS
    PS --> CI
    CI --> PIN
    PIN --> AX["matplotlib.Axes"]
```
Sources: [sktime/utils/plotting.py:14-181](), [sktime/utils/validation/forecasting.py:118-152]()

---

## Validation Helpers

Validation utilities are categorized into general series validation and forecasting-specific input validation. They serve as the "gatekeepers" for estimators, ensuring that data passed to `fit` or `predict` meets the required contract.

### Series Validation
The `check_series` function in `sktime/utils/validation/series.py` is the core validator for the `Series` scitype [sktime/utils/validation/series.py:73-83]().

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Univariate Check** | Ensures the input has only one variable (column). | [sktime/utils/validation/series.py:43-56]() |
| **Multivariate Check** | Ensures the input has two or more variables. | [sktime/utils/validation/series.py:58-71]() |
| **Index Validation** | Validates that the index is one of `VALID_INDEX_TYPES` (Range, Period, Datetime, or Timedelta). | [sktime/utils/validation/series.py:18-22]() |
| **Type Coercion** | Validates that data is in `VALID_DATA_TYPES` (pd.DataFrame, pd.Series, or np.ndarray). | [sktime/utils/validation/series.py:17-17]() |

### Forecasting Input Validation
Forecasting-specific validators ensure that target series (`y`), exogenous variables (`X`), and horizons (`fh`) are compatible.

*   `check_y`: Validates the target series, enforcing univariate constraints [sktime/utils/validation/forecasting.py:118-152]().
*   `check_X`: Validates exogenous features, typically allowing multivariate data but enforcing index alignment with `y` [sktime/utils/validation/forecasting.py:78-115]().
*   `check_y_X`: A wrapper that validates both and ensures their time indices are equal [sktime/utils/validation/forecasting.py:37-75]().
*   `check_fh`: Coerces various inputs (int, list, array) into a `ForecastingHorizon` object [sktime/utils/validation/forecasting.py:259-261]().
*   `check_cv`: Validates cross-validation generators, ensuring they are instances of `BaseSplitter` [sktime/utils/validation/forecasting.py:155-177]().
*   `check_sp`: Validates seasonal periodicity parameters [sktime/utils/validation/forecasting.py:231-252]().

### Window and Step Length Validation
These helpers validate parameters used in sliding windows or temporal splitting:
*   `check_window_length`: Handles integers (absolute points), floats (fractions of series length), and timedeltas [sktime/utils/validation/__init__.py:151-206]().
*   `check_step_length`: Ensures the stride of a window is a positive integer, timedelta, or `pd.DateOffset` [sktime/utils/validation/forecasting.py:179-229]().

### Seasonality Detection
The `autocorrelation_seasonality_test` function provides a utility to programmatically determine if a time series exhibits seasonality based on its autocorrelation function [sktime/utils/seasonality.py:18-67](). This test is similar to the one used in the M4 competition.

### Multiindex Handling
The `Aggregator` transformer [sktime/transformations/hierarchical/aggregate.py:15-173]() and related utilities like `_pivot_sp` and `_unpivot_sp` [sktime/utils/seasonality.py:69-203]() are used to prepare and manipulate hierarchical time series data, often involving multi-index DataFrames. These functions are crucial for tasks like creating aggregate levels from bottom-level series or transforming series for seasonal analysis.

### System Association: Validation Entities
The following diagram maps natural language requirements to specific code entities within the validation subsystem.

**Diagram: Validation Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Requirements"
        Req1["'Must be a single time series'"]
        Req2["'Indices of y and X must match'"]
        Req3["'Window must be 5 days or 10 points'"]
        Req4["'Horizon must be relative'"]
        Req5["'Input must be seasonal with period 12'"]
        Req6["'Input must be a valid cross-validator'"]
    end

    subgraph "Code Entity Space"
        check_y["check_y() in sktime.utils.validation.forecasting"]
        check_y_X["check_y_X() in sktime.utils.validation.forecasting"]
        check_wl["check_window_length() in sktime.utils.validation"]
        check_fh["check_fh() in sktime.utils.validation.forecasting"]
        check_sp["check_sp() in sktime.utils.validation.forecasting"]
        autocorr_test["autocorrelation_seasonality_test() in sktime.utils.seasonality"]
        check_cv["check_cv() in sktime.utils.validation.forecasting"]
    end

    Req1 -.-> check_y
    Req2 -.-> check_y_X
    Req3 -.-> check_wl
    Req4 -.-> check_fh
    Req5 -.-> check_sp
    Req5 -.-> autocorr_test
    Req6 -.-> check_cv
```
Sources: [sktime/utils/validation/forecasting.py:37-152](), [sktime/utils/validation/__init__.py:151-206](), [sktime/utils/seasonality.py:18-67](), [sktime/utils/validation/forecasting.py:155-177]()

---

## Technical Implementation Details

### Dependency Management
Plotting functions utilize "soft dependencies." They check for the presence of `matplotlib` and `seaborn` at runtime using `_check_soft_dependencies` to avoid forcing these heavy libraries on users who only need the core framework [sktime/utils/plotting.py:77-82]().

### Index Consistency
A critical part of validation is `check_consistent_index_type`. It prevents errors during plotting or computation when multiple series have incompatible index types (e.g., mixing `pd.DatetimeIndex` with `pd.RangeIndex`) [sktime/utils/validation/series.py:9-10]().

### Parameterized Testing
Plotting utilities are tested against a variety of input types (pd.Series, pd.DataFrame) and invalid inputs to ensure robust error handling [sktime/utils/tests/test_plotting.py:35-44](). The test suite verifies that `plot_series` correctly returns `matplotlib` Figure and Axis objects [sktime/utils/tests/test_plotting.py:185-188]().

Sources: [sktime/utils/plotting.py:77-82](), [sktime/utils/validation/series.py:1-22](), [sktime/utils/tests/test_plotting.py:1-188]()

---

# Page: Soft Dependency Management

# Soft Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_classifiers_weekly.yml](.github/workflows/test_classifiers_weekly.yml)
- [.github/workflows/test_forecasters_weekly.yml](.github/workflows/test_forecasters_weekly.yml)
- [.github/workflows/test_transformers_weekly.yml](.github/workflows/test_transformers_weekly.yml)
- [sktime/tests/test_softdeps.py](sktime/tests/test_softdeps.py)
- [sktime/transformations/bootstrap/_tsbootstrap.py](sktime/transformations/bootstrap/_tsbootstrap.py)
- [sktime/utils/_maint/_show_versions.py](sktime/utils/_maint/_show_versions.py)
- [sktime/utils/_maint/tests/__init__.py](sktime/utils/_maint/tests/__init__.py)
- [sktime/utils/_maint/tests/test_show_versions.py](sktime/utils/_maint/tests/test_show_versions.py)
- [sktime/utils/_testing/tests/test_check_imports.py](sktime/utils/_testing/tests/test_check_imports.py)
- [sktime/utils/dependencies/__init__.py](sktime/utils/dependencies/__init__.py)
- [sktime/utils/dependencies/_dependencies.py](sktime/utils/dependencies/_dependencies.py)
- [sktime/utils/dependencies/_placeholder.py](sktime/utils/dependencies/_placeholder.py)
- [sktime/utils/dependencies/tests/__init__.py](sktime/utils/dependencies/tests/__init__.py)
- [sktime/utils/dependencies/tests/test_dependencies.py](sktime/utils/dependencies/tests/test_dependencies.py)
- [sktime/utils/dependencies/tests/test_safe_import.py](sktime/utils/dependencies/tests/test_safe_import.py)

</details>



The `sktime` library is designed as a unified framework that interfaces with many specialized external libraries (e.g., `statsmodels`, `tensorflow`, `pmdarima`). To keep the base installation lightweight, these external packages are managed as **soft dependencies**. This means they are not required to install `sktime`, but are required to use specific estimators or features.

## Core Mechanisms

`sktime` uses a combination of metadata tags, utility functions, and safe import patterns to ensure that users receive clear instructions when a required package is missing, rather than generic `ModuleNotFoundError` exceptions.

### 1. The `python_dependencies` Tag
The primary way `sktime` tracks requirements is through the `python_dependencies` tag within the `_tags` dictionary of an estimator class [sktime/transformations/bootstrap/_tsbootstrap.py:43-47]().

- **Single Dependency**: `"python_dependencies": "tsfresh"`
- **Versioned Dependency**: `"python_dependencies": "pandas>=1.1.0"`
- **Alternative Dependencies**: `["u8darts>=0.29", "darts>=0.29"]` indicates that either package satisfies the requirement.

### 2. Dependency Checking Utilities
The logic for verifying these dependencies resides in `sktime/utils/dependencies/_dependencies.py`. While many core functions are imported from `skbase`, `sktime` provides specialized wrappers:

| Function | Purpose |
| :--- | :--- |
| `_check_soft_dependencies` | Checks if one or multiple packages (and optionally versions) are installed [sktime/utils/dependencies/_dependencies.py:9-10](). |
| `_check_dl_dependencies` | Specific check for `tensorflow`, providing a tailored error message for deep learning [sktime/utils/dependencies/_dependencies.py:22-57](). |
| `_check_mlflow_dependencies` | Validates `mlflow` or `mlflow-skinny` presence [sktime/utils/dependencies/_dependencies.py:60-96](). |
| `_check_estimator_deps` | Checks all dependencies defined in an estimator's tags [sktime/utils/dependencies/__init__.py:5-6]().
| `_get_lowest_compatible_python_version` | Determines the lowest Python version compatible with both `sktime` and a given estimator based on their `Requires-Python` metadata and `python_version` tag [sktime/utils/dependencies/_dependencies.py:99-137]().

### Dependency Validation Flow
The following diagram illustrates how `sktime` validates dependencies during estimator lifecycle events (like instantiation or testing).

**Estimator Dependency Validation Flow**
```mermaid
graph TD
    A["Estimator Instance/Class"] --> B["_check_estimator_deps(cls)"]
    B --> C{"Get 'python_dependencies' tag"}
    C -->|Found| D["_check_soft_dependencies(deps)"]
    C -->|Not Found| E["Return True"]
    D --> F{Check Environment via importlib}
    F -->|Missing| G["_raise_at_severity(msg, severity)"]
    F -->|Present| H["Check Version (PEP 440)"]
    H -->|Match| I["Return True"]
    H -->|Mismatch| G
    G -->|'error'| J["Raise ModuleNotFoundError"]
    G -->|'warning'| K["Raise Warning & Return False"]
    G -->|'none'| L["Return False"]
```
Sources: [sktime/utils/dependencies/_dependencies.py:9-10](), [sktime/utils/dependencies/_dependencies.py:10-11](), [sktime/utils/dependencies/_placeholder.py:53-61]()

---

## Safe Imports and Placeholders

To prevent `ModuleNotFoundError` during the initial discovery of estimators (e.g., when calling `all_estimators`), `sktime` avoids top-level imports of soft dependencies.

### Safe Import Pattern
The `_safe_import` utility is used to attempt an import and return a mock object if the module is missing, preventing the entire script from crashing [sktime/utils/dependencies/__init__.py:9](), [sktime/utils/dependencies/tests/test_safe_import.py:7-18]().

### Placeholder Records
The `_placeholder_record` decorator allows `sktime` to define an estimator that "points" to an external package. If the dependency is installed, the placeholder is replaced by the actual class; otherwise, it remains a placeholder for documentation and registry purposes [sktime/utils/dependencies/_placeholder.py:9-38]().

**Placeholder Resolution Logic**
```mermaid
graph LR
    subgraph "sktime.registry"
        Placeholder["@_placeholder_record(module_name='external_lib')\nclass ExternalAdapter"]
    end

    subgraph "Dependency Check"
        Check["_check_soft_dependencies('external_lib')"]
    end

    Placeholder --> Check
    Check -- "True" --> RealObj["Import 'ExternalAdapter' from 'external_lib'"]
    Check -- "False" --> KeepPlaceholder["Keep Placeholder class for Registry"]

    RealObj --> Final["Final Class in Registry"]
    KeepPlaceholder --> Final
```
Sources: [sktime/utils/dependencies/_placeholder.py:40-80](), [sktime/utils/dependencies/__init__.py:18]()

---

## Diagnostic Utilities

### `show_versions`
For debugging environment issues, `sktime` provides `show_versions`. This utility prints the OS, Python version, and the installed versions of a predefined list of key dependencies (`DEFAULT_DEPS_TO_SHOW`) [sktime/utils/_maint/_show_versions.py:31-54]().

It uses `_get_deps_info` to query the environment for specific package versions using `importlib.distributions` [sktime/utils/_maint/_show_versions.py:57-93]().

**Key Diagnostic Fields:**
- `python`: System Python version [sktime/utils/_maint/_show_versions.py:19-27]().
- `sktime`: Current installed version.
- `scikit-learn`, `pandas`, `numpy`: Core dependencies.
- `tensorflow`, `pmdarima`, `statsmodels`: Common soft dependencies.

Sources: [sktime/utils/_maint/_show_versions.py:96-120](), [sktime/utils/_maint/tests/test_show_versions.py:21-38]()

---

## Testing Soft Dependencies

`sktime` includes a comprehensive test suite in `sktime/tests/test_softdeps.py` to ensure that:
1. Modules do not trigger `ModuleNotFoundError` on import if dependencies are missing [sktime/tests/test_softdeps.py:100-130]().
2. Error messages regarding missing dependencies are user-friendly and consistent [sktime/tests/test_softdeps.py:81-96]().
3. Estimators correctly report their requirements via tags.

### Isolation Testing
The `test_module_softdeps` function walks through the `sktime` package and attempts to import every module. If an import fails, it checks if the failure is due to a known soft dependency. If a module fails due to an undeclared dependency, the test fails to ensure strict isolation [sktime/tests/test_softdeps.py:100-130]().

Weekly CI workflows for forecasters, classifiers, and transformers also leverage soft dependency management. They dynamically collect all estimators of a specific type, determine their lowest compatible Python version using `_get_lowest_compatible_python_version`, and then install the necessary soft dependencies before running targeted tests [test_forecasters_weekly.yml:37-47](), [test_classifiers_weekly.yml:36-46](), [test_transformers_weekly.yml:37-47](). This ensures that estimators with soft dependencies are tested in environments where those dependencies are correctly installed.

Sources: [sktime/tests/test_softdeps.py:27-36](), [sktime/tests/test_softdeps.py:76-79](), [sktime/utils/dependencies/_dependencies.py:99-137](), [test_forecasters_weekly.yml:37-47](), [test_classifiers_weekly.yml:36-46](), [test_transformers_weekly.yml:37-47]()

---

# Page: Serialization and MLflow Integration

# 7.5. Serialization and MLflow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [sktime/datatypes/_series_as_panel/__init__.py](sktime/datatypes/_series_as_panel/__init__.py)
- [sktime/datatypes/_series_as_panel/_convert.py](sktime/datatypes/_series_as_panel/_convert.py)
- [sktime/datatypes/tests/test_convert_to.py](sktime/datatypes/tests/test_convert_to.py)
- [sktime/datatypes/tests/test_series_to_panel_converters.py](sktime/datatypes/tests/test_series_to_panel_converters.py)
- [sktime/forecasting/base/adapters/_neuralforecast.py](sktime/forecasting/base/adapters/_neuralforecast.py)
- [sktime/forecasting/base/adapters/_pytorchforecasting.py](sktime/forecasting/base/adapters/_pytorchforecasting.py)
- [sktime/forecasting/neuralforecast.py](sktime/forecasting/neuralforecast.py)
- [sktime/forecasting/pytorchforecasting.py](sktime/forecasting/pytorchforecasting.py)
- [sktime/forecasting/tests/test_neuralforecast.py](sktime/forecasting/tests/test_neuralforecast.py)
- [sktime/forecasting/tests/test_pytorchforecasting.py](sktime/forecasting/tests/test_pytorchforecasting.py)
- [sktime/utils/deep_equals/_deep_equals.py](sktime/utils/deep_equals/_deep_equals.py)
- [sktime/utils/deep_equals/tests/test_deep_equals.py](sktime/utils/deep_equals/tests/test_deep_equals.py)
- [sktime/utils/mlflow_sktime.py](sktime/utils/mlflow_sktime.py)
- [sktime/utils/tests/test_mlflow_sktime_model_export.py](sktime/utils/tests/test_mlflow_sktime_model_export.py)

</details>



This page details how `sktime` estimators can be saved and loaded, how to perform deep equality comparisons between `sktime` objects, and the integration with MLflow for model export and deployment.

## Estimator Serialization

`sktime` estimators can be serialized (saved) to disk and deserialized (loaded) back into memory. This functionality is crucial for persisting trained models for later use, deployment, or sharing. The core serialization mechanism relies on Python's `pickle` module, with `cloudpickle` as an alternative for more complex objects.

The `sktime.base._serialize` module provides the underlying `save` and `load` functions. While these are internal, the `mlflow_sktime` module leverages them for MLflow integration.

### Saving Estimators

When saving an estimator, the entire state of the fitted model, including its parameters and learned attributes, is captured.

**Implementation Details:**
The `mlflow_sktime.save_model` function [sktime/utils/mlflow_sktime.py:123-134]() is the primary entry point for saving `sktime` models within an MLflow context. It supports two serialization formats: `pickle` and `cloudpickle`.

- `pickle`: The default Python serialization module.
- `cloudpickle`: An extended version of `pickle` that can serialize more complex Python objects, including lambda functions and nested classes, which might be present in some `sktime` estimators or their dependencies.

The choice of serialization format can be specified via the `serialization_format` argument [sktime/utils/mlflow_sktime.py:133]().

**Example:**
```python
from sktime.forecasting.arima import AutoARIMA
from sktime.datasets import load_airline
from sktime.utils import mlflow_sktime
import tempfile
import os

# Load data and fit a model
y = load_airline()
forecaster = AutoARIMA(sp=12, d=0, max_p=2, max_q=2, suppress_warnings=True)
forecaster.fit(y, fh=[1, 2, 3])

# Create a temporary directory to save the model
with tempfile.TemporaryDirectory() as tmpdir:
    model_path = os.path.join(tmpdir, "auto_arima_model")
    mlflow_sktime.save_model(
        sktime_model=forecaster,
        path=model_path,
        serialization_format="cloudpickle" # or "pickle"
    )
    print(f"Model saved to: {model_path}")
```

### Loading Estimators

Loading an estimator involves reconstructing the object from its serialized state.

**Implementation Details:**
The `mlflow_sktime.load_model` function [sktime/utils/mlflow_sktime.py:123-134]() is used to load `sktime` models saved via MLflow. Internally, it uses `sktime.base._serialize.load` [sktime/utils/mlflow_sktime.py:53]() to perform the deserialization.

**Example:**
```python
from sktime.utils import mlflow_sktime
import tempfile
import os

# Assuming 'model_path' contains a previously saved sktime model
# For demonstration, we'll re-save and then load
from sktime.forecasting.arima import AutoARIMA
from sktime.datasets import load_airline

y = load_airline()
forecaster = AutoARIMA(sp=12, d=0, max_p=2, max_q=2, suppress_warnings=True)
forecaster.fit(y, fh=[1, 2, 3])

with tempfile.TemporaryDirectory() as tmpdir:
    model_path = os.path.join(tmpdir, "auto_arima_model")
    mlflow_sktime.save_model(sktime_model=forecaster, path=model_path)

    # Load the model
    loaded_forecaster = mlflow_sktime.load_model(model_uri=model_path)
    print(f"Model loaded from: {model_path}")

    # Verify predictions
    original_predictions = forecaster.predict()
    loaded_predictions = loaded_forecaster.predict()
    import numpy as np
    np.testing.assert_array_equal(original_predictions, loaded_predictions)
```

Sources:
- [sktime/utils/mlflow_sktime.py:123-134]()
- [sktime/utils/mlflow_sktime.py:53]()
- [sktime/utils/tests/test_mlflow_sktime_model_export.py:149-166]()

## Deep Equality Comparison

The `sktime.utils.deep_equals.deep_equals` utility provides a robust way to compare two Python objects for equality in value, even if they contain complex nested structures like pandas DataFrames, numpy arrays, or custom `sktime` objects like `ForecastingHorizon`. This is particularly useful in testing and validation scenarios where exact equivalence of object states is required.

### `deep_equals` Function

The `deep_equals` function [sktime/utils/deep_equals/_deep_equals.py:20-79]() extends the `skbase` deep equality comparison with `sktime`-specific plugins.

**Parameters:**
- `x`, `y`: The two objects to compare.
- `return_msg`: If `True`, returns an informative message detailing the first point of inequality.
- `plugins`: A list of additional custom comparison functions to use. `sktime` provides several default plugins.

**Return Value:**
- `is_equal`: A boolean indicating whether the objects are equal.
- `msg`: (Optional, if `return_msg=True`) A string explaining why the objects are not equal.

**Key Features:**
- **Type-aware comparison:** Differentiates between types (e.g., `bool` vs. `numpy.bool`).
- **Recursive comparison:** Handles nested lists, tuples, and dictionaries.
- **Pandas/NumPy support:** Compares `pd.Series`, `pd.DataFrame`, and `np.ndarray` values, dtypes, and indices.
- **`sktime`-specific plugins:** Includes plugins for `ForecastingHorizon` [sktime/utils/deep_equals/_deep_equals.py:82-118](), `csr_matrix` [sktime/utils/deep_equals/_deep_equals.py:121-152](), `dask.dataframe` [sktime/utils/deep_equals/_deep_equals.py:155-194](), and `gluonts.dataset.pandas.PandasDataset` [sktime/utils/deep_equals/_deep_equals.py:197-202]().

**Example:**
```python
from sktime.utils.deep_equals import deep_equals
from sktime.forecasting.base import ForecastingHorizon
import pandas as pd
import numpy as np

# Example 1: Simple objects
assert deep_equals(1, 1)
assert not deep_equals(1, 2)

# Example 2: Pandas Series
s1 = pd.Series([1, 2, 3])
s2 = pd.Series([1, 2, 3])
s3 = pd.Series([1, 2, 4])
assert deep_equals(s1, s2)
assert not deep_equals(s1, s3)

# Example 3: ForecastingHorizon
fh1 = ForecastingHorizon([1, 2, 3], is_relative=True)
fh2 = ForecastingHorizon([1, 2, 3], is_relative=True)
fh3 = ForecastingHorizon([1, 2, 4], is_relative=True)
assert deep_equals(fh1, fh2)
assert not deep_equals(fh1, fh3)

# Example 4: With return_msg
is_equal, msg = deep_equals(s1, s3, return_msg=True)
print(f"Are s1 and s3 equal? {is_equal}. Reason: {msg}")
```

**Deep Equals Plugin Architecture**

```mermaid
graph TD
    A[deep_equals(x, y)] --> B{Check x type};
    B -- "Is x a ForecastingHorizon?" --> C[Call _fh_equals_plugin];
    B -- "Is x a csr_matrix?" --> D[Call _csr_matrix_equals_plugin];
    B -- "Is x a dask.dataframe?" --> E[Call _dask_dataframe_equals_plugin];
    B -- "Is x a gluonts.dataset.pandas.PandasDataset?" --> F[Call _gluonts_PandasDataset_equals_plugin];
    B -- "Other types" --> G[skbase.utils.deep_equals._deep_equals.deep_equals];

    C --> H{Return is_equal, msg};
    D --> H;
    E --> H;
    F --> H;
    G --> H;

    subgraph sktime.utils.deep_equals._deep_equals
        C; D; E; F;
    end
    subgraph skbase.utils.deep_equals._deep_equals
        G;
    end
```
**Diagram: `deep_equals` Plugin Flow**

Sources:
- [sktime/utils/deep_equals/_deep_equals.py:20-79]()
- [sktime/utils/deep_equals/_deep_equals.py:82-118]()
- [sktime/utils/deep_equals/_deep_equals.py:121-152]()
- [sktime/utils/deep_equals/_deep_equals.py:155-194]()
- [sktime/utils/deep_equals/_deep_equals.py:197-202]()
- [sktime/datatypes/tests/test_convert_to.py:10-11]()

## MLflow Integration

`sktime` provides a custom MLflow flavor (`mlflow_sktime`) to enable seamless tracking, logging, and deployment of `sktime` models. This integration allows users to leverage MLflow's capabilities for experiment management, model versioning, and serving.

### `mlflow_sktime` Flavor

The `mlflow_sktime` module [sktime/utils/mlflow_sktime.py:1-35]() defines a custom MLflow flavor for `sktime` forecasters. This flavor supports:

- **Native `sktime` format:** Serializes the model using `pickle` or `cloudpickle` for direct loading back into `sktime`.
- **`mlflow.pyfunc` flavor:** Provides a generic Python function interface for deployment, allowing `sktime` models to be used with MLflow's serving tools.

### Key Functions

#### `get_default_pip_requirements` and `get_default_conda_env`

These functions [sktime/utils/mlflow_sktime.py:88-120]() help in generating the necessary environment configurations for MLflow models, ensuring that all required dependencies (like `sktime` itself) are included.

#### `save_model`

The `save_model` function [sktime/utils/mlflow_sktime.py:123-134]() saves a `sktime` model to a specified local path. It handles the serialization of the `sktime` model and creates the MLflow model directory structure, including the `MLmodel` file and environment configurations.

**Parameters:**
- `sktime_model`: The fitted `sktime` estimator object.
- `path`: Local path to save the model.
- `conda_env`, `pip_requirements`, `extra_pip_requirements`: Environment configuration.
- `serialization_format`: "pickle" or "cloudpickle".
- `signature`, `input_example`: For defining the model's input/output schema.
- `mlflow_model`: Optional `mlflow.models.Model` object to extend.

#### `log_model`

The `log_model` function [sktime/utils/mlflow_sktime.py:700-780]() logs a `sktime` model to the MLflow tracking server. This is the primary way to track models within MLflow experiments. It wraps `save_model` and uploads the model artifacts to the configured MLflow artifact store.

**Parameters:**
- Similar to `save_model`, but also includes `artifact_path` for logging.

#### `load_model`

The `load_model` function [sktime/utils/mlflow_sktime.py:700-780]() loads a `sktime` model from an MLflow model URI. This URI can point to a local path, an artifact store location, or a registered model.

### `pyfunc` Flavor Details

The `pyfunc` flavor of `mlflow_sktime` models allows for flexible prediction methods. The behavior of `pyfunc.predict()` is configured via the `pyfunc_predict_conf` attribute of the `sktime_model` object [sktime/utils/mlflow_sktime.py:20-34](). This attribute is a dictionary that specifies which `sktime` prediction methods (`predict`, `predict_interval`, `predict_proba`, `predict_quantiles`, `predict_var`) should be called and with what parameters.

**Configuration Options:**
- `Dict[str, dict]`: Specifies method names as keys and their parameters as dictionaries.
  Example: `{"predict_method": {"predict": {}, "predict_interval": {"coverage": [0.1, 0.9]}}}`
- `Dict[str, list]`: Specifies method names as a list, using default parameters.
  Example: `{"predict_method": ["predict", "predict_interval"]}`

If `pyfunc_predict_conf` is not defined, `pyfunc.predict()` defaults to calling the `predict()` method.

**Example of `pyfunc` usage:**
```python
from sktime.forecasting.arima import AutoARIMA
from sktime.datasets import load_airline
from sktime.utils import mlflow_sktime
import mlflow
import tempfile
import os

# Load data and fit a model
y = load_airline()
forecaster = AutoARIMA(sp=12, d=0, max_p=2, max_q=2, suppress_warnings=True)
forecaster.fit(y, fh=[1, 2, 3])

# Configure pyfunc prediction behavior
forecaster.pyfunc_predict_conf = {
    "predict_method": [
        "predict",
        "predict_interval",
        "predict_quantiles",
    ]
}

with mlflow.start_run() as run:
    # Log the model
    mlflow_sktime.log_model(
        sktime_model=forecaster,
        artifact_path="auto_arima_model",
        serialization_format="cloudpickle"
    )
    model_uri = f"runs:/{run.info.run_id}/auto_arima_model"

# Load the model as a pyfunc
loaded_pyfunc = mlflow.pyfunc.load_model(model_uri=model_uri)

# Prepare dummy input for prediction (X is required even if empty)
# For univariate forecasting without exogenous variables, an empty DataFrame is passed.
dummy_X = pd.DataFrame(index=forecaster.fh.to_absolute_index(forecaster.cutoff))

# Make predictions using the pyfunc interface
predictions = loaded_pyfunc.predict(dummy_X)
print(predictions)
```

### MLflow Integration Diagram

```mermaid
graph TD
    A[sktime Estimator (Fitted)] --> B{mlflow_sktime.save_model()};
    B --> C[MLflow Model Directory];
    C --> D[MLmodel File];
    C --> E[sktime_model.pkl (Native Flavor)];
    C --> F[conda.yaml / requirements.txt (Environment)];
    C --> G[PythonModel.py (Pyfunc Flavor)];

    B --> H{mlflow_sktime.log_model()};
    H --> I[MLflow Tracking Server];
    I --> J[Artifact Store];

    K[MLflow Model URI] --> L{mlflow_sktime.load_model()};
    L --> A_prime[sktime Estimator (Loaded)];

    K --> M{mlflow.pyfunc.load_model()};
    M --> N[Pyfunc Model];
    N --> O[N.predict(X_input)];
    O --> P[Prediction Output (DataFrame)];

    subgraph "Serialization"
        B; C; D; E; F; G;
    end

    subgraph "Tracking"
        H; I; J;
    end

    subgraph "Deserialization & Deployment"
        L; A_prime; M; N; O; P;
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style A_prime fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: `sktime` MLflow Integration Workflow**

Sources:
- [sktime/utils/mlflow_sktime.py:1-35]()
- [sktime/utils/mlflow_sktime.py:88-120]()
- [sktime/utils/mlflow_sktime.py:123-134]()
- [sktime/utils/mlflow_sktime.py:700-780]()
- [sktime/utils/mlflow_sktime.py:20-34]()
- [sktime/utils/tests/test_mlflow_sktime_model_export.py:176-201]()
- [.gitignore:179]() (for `mlruns` directory)

---

# Page: Additional Learning Tasks

# Additional Learning Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/base/_base_panel.py](sktime/base/_base_panel.py)
- [sktime/classification/base.py](sktime/classification/base.py)
- [sktime/classification/early_classification/base.py](sktime/classification/early_classification/base.py)
- [sktime/classification/tests/test_all_classifiers.py](sktime/classification/tests/test_all_classifiers.py)
- [sktime/classification/tests/test_base.py](sktime/classification/tests/test_base.py)
- [sktime/forecasting/tests/test_categorical.py](sktime/forecasting/tests/test_categorical.py)
- [sktime/param_est/base.py](sktime/param_est/base.py)
- [sktime/regression/base.py](sktime/regression/base.py)
- [sktime/regression/tests/test_all_regressors.py](sktime/regression/tests/test_all_regressors.py)
- [sktime/transformations/tests/test_categorical_in_composite.py](sktime/transformations/tests/test_categorical_in_composite.py)
- [sktime/utils/_testing/scenarios_param_est.py](sktime/utils/_testing/scenarios_param_est.py)
- [sktime/utils/sklearn/_metrics.py](sktime/utils/sklearn/_metrics.py)

</details>



This page provides a high-level overview of `sktime`'s learning tasks beyond the primary domains of forecasting and classification. The framework provides a unified interface for regression, clustering, detection, alignment, and parameter estimation, ensuring that users can switch between these tasks using the same consistent API patterns.

## Overview of Tasks

`sktime` extends the `fit`/`predict` paradigm to several specialized time series tasks. Each task is defined by a base class that inherits from `BaseEstimator` and often a mixin like `BasePanelMixin` [sktime/base/_base_panel.py:21-27]() for handling collections of series.

### System Architecture: Task Interfaces

The following diagram illustrates how the various "Additional Tasks" are structured within the `sktime` hierarchy, bridging the conceptual learning tasks to their core base classes.

**Diagram: Learning Task Class Hierarchy**
```mermaid
graph TD
    subgraph "skbase"
        BaseObject["BaseObject"]
    end

    subgraph "sktime.base"
        BaseEstimator["BaseEstimator"]
        BasePanelMixin["BasePanelMixin"]
    end

    BaseObject --> BaseEstimator
    BaseEstimator --> BasePanelMixin
    BaseEstimator --> BaseDetector["BaseDetector (detection)"]
    BaseEstimator --> BaseClusterer["BaseClusterer (clustering)"]
    BaseEstimator --> BaseParamFitter["BaseParamFitter (param_est)"]

    BasePanelMixin --> BaseRegressor["BaseRegressor (regression)"]
    BasePanelMixin --> BaseClassifier["BaseClassifier (classification)"]

    style BaseRegressor stroke-dasharray: 5 5
    style BaseClusterer stroke-dasharray: 5 5
    style BaseDetector stroke-dasharray: 5 5
```
**Sources:** [sktime/classification/base.py:35-35](), [sktime/regression/base.py:35-35](), [sktime/clustering/base.py:18-18](), [sktime/detection/base/_base.py:35-35](), [sktime/param_est/base.py:48-48]().

---

## Time Series Regression (8.1)
Time series regression involves predicting a continuous target variable $y$ from time series input $X$. Unlike forecasting, where $y$ is a future value of the series, regression in `sktime` typically refers to "Panel Regression" where each instance in a collection of series maps to a scalar or vector target.

*   **Core Interface:** `BaseRegressor` [sktime/regression/base.py:35-47](). This class defines the `fit(X, y)` and `predict(X)` methods for regression tasks.
*   **Key Methods:** `fit(self, X, y)` [sktime/regression/base.py:175-184]() and `predict(self, X)` [sktime/regression/base.py:186-190]().
*   **Algorithms:** Includes distance-based regressors, interval-based methods, and deep learning architectures. Regressors can also handle multioutput targets by vectorizing the problem if they don't natively support it [sktime/regression/tests/test_all_regressors.py:90-114]().

For details, see [Time Series Regression](#8.1).

## Clustering (8.2)
Clustering partitions a collection of time series into groups based on similarity. `sktime` provides a unified interface for clustering that supports time-series-specific distance measures like Dynamic Time Warping (DTW).

*   **Core Interface:** `BaseClusterer` [sktime/clustering/base.py:18-25]().
*   **Key Methods:** `fit(X)` and `predict(X)` to return cluster assignments [sktime/clustering/base.py:110-160]().
*   **Algorithms:** Implementations include `TimeSeriesKMeans`, `TimeSeriesKMedoids`, and `TimeSeriesDBSCAN` [sktime/clustering/dbscan.py:13-17]().

For details, see [Clustering](#8.2).

## Detection (8.3)
Detection tasks involve identifying specific events or structural changes within a time series. `sktime` categorizes these into three main tasks via the `task` tag [sktime/detection/base/_base.py:40-49]():
1.  **Anomaly Detection:** Finding outliers or unusual observations.
2.  **Change Point Detection:** Identifying points where statistical properties change.
3.  **Segmentation:** Dividing a series into discrete, homogeneous chunks.

*   **Core Interface:** `BaseDetector` [sktime/detection/base/_base.py:35-65]().
*   **Key Methods:** `fit(X, y)`, `predict(X)`, and `update(X)` for stream-based detection [sktime/detection/base/_base.py:7-11]().

For details, see [Detection](#8.3).

## Distances, Kernels, and Alignment (8.4)
This module provides the mathematical foundations for many other tasks. It includes pairwise transformers that calculate distance/kernel matrices between time series and aligners that find the optimal mapping between time points.

*   **Pairwise Transformers:** Interfaces like `BasePairwiseTransformerPanel` [sktime/dists_kernels/compose_tab_to_panel.py:20-20]() for computing $N \times M$ distance matrices.
*   **Alignment:** The `BaseAligner` interface for finding warping paths between series, such as `AlignerDtwNumba` [sktime/alignment/dtw_numba.py:11-21]().

For details, see [Distances, Kernels, and Alignment](#8.4).

## Parameter Estimation (8.5)
Parameter estimation focuses on fitting statistical models to a series to extract properties (e.g., mean, variance, seasonality) rather than predicting future values. These are often used as components in larger pipelines.

*   **Core Interface:** `BaseParamFitter` [sktime/param_est/base.py:48-64](). This class defines the `fit(X, y=None)` and `get_fitted_params()` methods.
*   **Plugin Pattern:** Parameter fitters can be "plugged into" forecasters or transformers using the `*` dunder operator, resulting in objects like `PluginParamsForecaster` and `PluginParamsTransformer` [sktime/param_est/base.py:110-142](). This allows for dynamic parameter estimation within larger `sktime` pipelines.

For details, see [Parameter Estimation](#8.5).

---

### Task Metadata and Capabilities
All estimators in these tasks use the `sktime` tag system to communicate their requirements and capabilities to the user and the framework.

**Table: Common Tags across Additional Tasks**
| Tag | Purpose | Example Values |
| :--- | :--- | :--- |
| `X_inner_mtype` | Internal data format preferred by `_fit`/`_predict` | `"numpy3D"`, `"pd.DataFrame"` |
| `capability:multivariate` | Whether the estimator handles multiple variables | `True`, `False` |
| `capability:unequal_length` | Support for series with different numbers of time points | `True`, `False` |
| `object_type` | The scitype of the estimator | `"regressor"`, `"clusterer"`, `"detector"`, `"param_est"` |
| `capability:missing_values` | Whether the estimator can handle missing data | `True`, `False` |
| `capability:categorical_in_X` | Whether the estimator can handle categorical features in `X` | `True`, `False` |

**Sources:** [sktime/classification/base.py:51-71](), [sktime/regression/base.py:49-64](), [sktime/clustering/base.py:27-41](), [sktime/detection/base/_base.py:67-88](), [sktime/param_est/base.py:67-83](), [sktime/forecasting/tests/test_categorical.py:33-36]().

---

# Page: Time Series Regression

# Time Series Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/classification.rst](docs/source/api_reference/classification.rst)
- [docs/source/api_reference/regression.rst](docs/source/api_reference/regression.rst)
- [sktime/base/_panel/__init__.py](sktime/base/_panel/__init__.py)
- [sktime/base/_panel/_tune.py](sktime/base/_panel/_tune.py)
- [sktime/base/_panel/forest/__init__.py](sktime/base/_panel/forest/__init__.py)
- [sktime/base/_panel/forest/_composable.py](sktime/base/_panel/forest/_composable.py)
- [sktime/base/_panel/forest/_tsf.py](sktime/base/_panel/forest/_tsf.py)
- [sktime/base/_panel/forest/tests/__init__.py](sktime/base/_panel/forest/tests/__init__.py)
- [sktime/base/_panel/forest/tests/test_feature_importances_.py](sktime/base/_panel/forest/tests/test_feature_importances_.py)
- [sktime/base/_panel/forest/tests/test_tsf.py](sktime/base/_panel/forest/tests/test_tsf.py)
- [sktime/base/_panel/tests/__init__.py](sktime/base/_panel/tests/__init__.py)
- [sktime/base/_panel/tests/test_tune.py](sktime/base/_panel/tests/test_tune.py)
- [sktime/classification/compose/tests/test_pipeline.py](sktime/classification/compose/tests/test_pipeline.py)
- [sktime/classification/deep_learning/__init__.py](sktime/classification/deep_learning/__init__.py)
- [sktime/classification/deep_learning/resnet/__init__.py](sktime/classification/deep_learning/resnet/__init__.py)
- [sktime/classification/deep_learning/resnet/_resnet_tf.py](sktime/classification/deep_learning/resnet/_resnet_tf.py)
- [sktime/classification/ensemble/__init__.py](sktime/classification/ensemble/__init__.py)
- [sktime/classification/ensemble/_bagging.py](sktime/classification/ensemble/_bagging.py)
- [sktime/classification/model_selection/_tune.py](sktime/classification/model_selection/_tune.py)
- [sktime/classification/model_selection/tests/__init__.py](sktime/classification/model_selection/tests/__init__.py)
- [sktime/classification/model_selection/tests/test_tune.py](sktime/classification/model_selection/tests/test_tune.py)
- [sktime/forecasting/model_selection/_gridsearch.py](sktime/forecasting/model_selection/_gridsearch.py)
- [sktime/networks/__init__.py](sktime/networks/__init__.py)
- [sktime/networks/resnet/__init__.py](sktime/networks/resnet/__init__.py)
- [sktime/networks/resnet/_resnet_torch.py](sktime/networks/resnet/_resnet_torch.py)
- [sktime/regression/deep_learning/__init__.py](sktime/regression/deep_learning/__init__.py)
- [sktime/regression/deep_learning/resnet/_resnet_tf.py](sktime/regression/deep_learning/resnet/_resnet_tf.py)
- [sktime/regression/deep_learning/resnet/_resnet_torch.py](sktime/regression/deep_learning/resnet/_resnet_torch.py)
- [sktime/regression/interval_based/_tsf.py](sktime/regression/interval_based/_tsf.py)
- [sktime/regression/model_selection/_tune.py](sktime/regression/model_selection/_tune.py)
- [sktime/regression/model_selection/tests/test_tune.py](sktime/regression/model_selection/tests/test_tune.py)
- [sktime/utils/sklearn/_model_selection.py](sktime/utils/sklearn/_model_selection.py)

</details>



Time series regression (TSR) in `sktime` involves predicting a continuous target variable $y$ from time series input data $X$. Unlike forecasting, which predicts future values of a series, regression in this context maps an entire time series (or panel of series) to a scalar or vector value. This task is analogous to time series classification, but with a continuous target.

## BaseRegressor Interface

The `BaseRegressor` class is the abstract base for all time series regressors in `sktime`. It inherits from `BasePanelMixin` and `BaseEstimator`, providing a unified interface for fitting and prediction.

### Key Methods and Lifecycle
*   `fit(X, y)`: Fits the regressor to training data. $X$ is a collection of time series (Panel), and $y$ is a continuous target [sktime/regression/base.py:175-188]().
*   `predict(X)`: Predicts continuous values for the provided time series panel [sktime/regression/base.py:284-290]().
*   `get_params()` / `set_params()`: Manage hyper-parameters [sktime/regression/base.py:11-12]().
*   `check_is_fitted()`: Utility to verify the model state before prediction [sktime/regression/base.py:17-17]().

### Data Flow and Internal Logic
The `BaseRegressor` handles data conversion and capability checks (e.g., checking for missing values or multivariate support) before calling the internal `_fit` and `_predict` methods implemented by subclasses.

| Feature | Description |
| :--- | :--- |
| **Input X** | Supports various `Panel` mtypes (numpy3D, pd-multiindex, etc.) [sktime/regression/base.py:190-200](). |
| **Target y** | Typically a 1D numpy array or pandas Series of continuous values [sktime/regression/base.py:52-52](). |
| **Vectorization** | Automatically handles applying a series-to-scalar regressor to multi-output targets if the `capability:multioutput` tag is False [sktime/regression/base.py:54-54](). |

**Data Flow Diagram**

Title: Time Series Regressor Data Flow
```mermaid
graph TD
    subgraph "Input Space"
        X["X (Panel Data)"]
        Y["y (Continuous Target)"]
    end

    subgraph "BaseRegressor Interface"
        fit["fit(X, y)"]
        check["_check_capabilities(X)"]
        conv["convert_to(X_inner_mtype)"]
        ifit["_fit(X, y)"]
    end

    subgraph "Concrete Implementation"
        sub_fit["_fit(X, y)"]
        sub_pred["_predict(X)"]
    end

    X --> fit
    Y --> fit
    fit --> check
    check --> conv
    conv --> ifit
    ifit --> sub_fit
    
    sub_pred --> pred_out["y_pred"]
```
Sources: [sktime/regression/base.py:35-103](), [sktime/regression/base.py:175-230](), [sktime/regression/base.py:284-310]()

---

## Regression Algorithms

`sktime` provides several families of regression algorithms specialized for temporal data.

### Distance-based Regressors
These models use time series distance measures (like DTW) to find similarities between instances.
*   `KNeighborsTimeSeriesRegressor`: Implements k-nearest neighbors using time-series specific distance metrics [docs/source/api_reference/regression.rst:94-94]().

### Interval-based Regressors
Interval-based methods extract features from random intervals of the time series to build ensembles.
*   `TimeSeriesForestRegressor`: An ensemble of decision trees built on summary statistics (mean, std, slope) of random intervals [sktime/regression/interval_based/_tsf.py:21-37](). It inherits from `BaseTimeSeriesForest` and `ForestRegressor` [sktime/regression/interval_based/_tsf.py:21-21]().

### Deep Learning Regressors
`sktime` provides a wide array of deep learning architectures, often utilizing `Keras` or `PyTorch` via `BaseDeepRegressor`.
*   **CNNRegressor**: Simple convolutional neural network [sktime/regression/deep_learning/__init__.py:4-5]().
*   **CNTCRegressor**: Convolutional Neural Network with Time Convolution [sktime/regression/deep_learning/__init__.py:6-7]().
*   **FCNRegressor**: Fully Convolutional Network architecture adapted for regression [sktime/regression/deep_learning/__init__.py:8-9]().
*   **InceptionTimeRegressor**: Uses inception modules for temporal feature extraction [sktime/regression/deep_learning/__init__.py:10-11]().
*   **LSTMFCNRegressor**: Combines LSTM and FCN for sequence modeling [sktime/regression/deep_learning/__init__.py:12-12]().
*   **MACNNRegressor**: Multi-scale Attention Convolutional Neural Network [sktime/regression/deep_learning/__init__.py:13-14]().
*   **MCDCNNRegressor**: Multi-Channel Deep Convolutional Neural Network [sktime/regression/deep_learning/__init__.py:15-16]().
*   **MLPRegressor**: Multi-Layer Perceptron [sktime/regression/deep_learning/__init__.py:17-18]().
*   **ResNetRegressor**: Residual Network architecture for deep time series regression [sktime/regression/deep_learning/__init__.py:19-20]().
*   **SimpleRNNRegressor**: Simple Recurrent Neural Network [sktime/regression/deep_learning/__init__.py:21-22]().
*   **TapNetRegressor**: Temporal Attentive Pooling Network [sktime/regression/deep_learning/__init__.py:23-24]().

### Kernel-based Regressors
*   `RocketRegressor`: Uses the ROCKET (RandOm Convolutional KErnel Transform) approach to generate features for a linear regressor [docs/source/api_reference/regression.rst:131-131]().

Sources: [docs/source/api_reference/regression.rst:54-128](), [sktime/regression/interval_based/_tsf.py:11-37](), [sktime/regression/deep_learning/__init__.py:4-24]()

---

## Composition and Pipelines

`sktime` supports building complex regression workflows through composition tools.

### RegressorPipeline
The `RegressorPipeline` allows chaining a sequence of transformers with a final regressor. This is facilitated by the `*` operator (dunder `__rmul__`), which concatenates a `BaseTransformer` with a `BaseRegressor` [sktime/regression/compose/_pipeline.py:131-171]() (similar to `ClassifierPipeline` [sktime/classification/compose/tests/test_pipeline.py:33-39]()).

### MultiplexRegressor
`MultiplexRegressor` allows switching between multiple regressors, useful for model selection and hyper-parameter tuning [docs/source/api_reference/regression.rst:30-31]().

### Ensembles
The `ComposableTimeSeriesForestRegressor` [docs/source/api_reference/regression.rst:52-52]() is an example of an ensemble regressor. While `sktime` does not currently have a direct `BaggingRegressor` equivalent to `BaggingClassifier` [sktime/classification/ensemble/_bagging.py:14-14](), ensemble methods can often be constructed using pipelines or custom meta-estimators.

**Architecture Mapping: Composition to Code**

Title: Regression Composition Mapping
```mermaid
graph LR
    subgraph "Natural Language"
        Pipe["Regression Pipeline"]
        ModelSelect["Model Selection"]
        Ensemble["Ensemble"]
    end

    subgraph "Code Entity Space"
        direction TB
        RP["RegressorPipeline (sktime.regression.compose)"]
        MP["MultiplexRegressor (sktime.regression.compose)"]
        TSF["TimeSeriesForestRegressor (sktime.regression.interval_based)"]
        TSRGS["TSRGridSearchCV (sktime.regression.model_selection)"]
        CTSFR["ComposableTimeSeriesForestRegressor (sktime.regression.compose)"]
    end

    Pipe -.-> RP
    ModelSelect -.-> TSRGS
    ModelSelect -.-> MP
    Ensemble -.-> TSF
    Ensemble -.-> CTSFR
```
Sources: [docs/source/api_reference/regression.rst:22-52](), [sktime/regression/compose/_pipeline.py:131-171](), [sktime/classification/ensemble/_bagging.py:14-14]()

---

## Model Selection and Tuning

`sktime` provides tools for hyperparameter tuning of regressors.

### TSRGridSearchCV
`TSRGridSearchCV` performs an exhaustive search over specified parameter values for a regressor [sktime/regression/model_selection/_tune.py:18-18](). It optimizes hyperparameters using `sktime`'s native backtesting capabilities, evaluating each parameter combination on identical cross-validation folds [sktime/regression/model_selection/_tune.py:21-26]().

Key parameters include:
*   `estimator`: The `sktime` regressor to tune [sktime/regression/model_selection/_tune.py:36-37]().
*   `param_grid`: A dictionary or list of dictionaries defining the parameter search space [sktime/regression/model_selection/_tune.py:39-44]().
*   `scoring`: The metric used to evaluate model performance (e.g., "r2", "neg_mean_squared_error") [sktime/regression/model_selection/_tune.py:46-57]().
*   `cv`: The cross-validation splitting strategy [sktime/regression/model_selection/_tune.py:84-97]().
*   `refit`: Whether to refit the `best_estimator_` on the entire dataset after tuning [sktime/regression/model_selection/_tune.py:67-83]().
*   `tune_by_variable`: If `True`, tunes parameters separately for each time series variable in multivariate data [sktime/regression/model_selection/_tune.py:124-131]().

Sources: [sktime/regression/model_selection/_tune.py:18-140](), [docs/source/api_reference/regression.rst:34-42]()

---

## Tag System for Regressors

Regressors use a metadata tag system to communicate their capabilities to the framework. These tags are defined in the `_tags` class attribute [sktime/regression/base.py:49-64]().

| Tag | Default | Purpose |
| :--- | :--- | :--- |
| `capability:multivariate` | `False` | Can the regressor handle multiple variables per time point? |
| `capability:missing_values` | `False` | Can the regressor handle `NaN` values in $X$? |
| `capability:unequal_length` | `False` | Can the regressor handle series of different lengths? |
| `X_inner_mtype` | `numpy3D` | The preferred internal format for the data in `_fit`/`_predict`. |
| `y_inner_mtype` | `numpy1D` | The preferred internal format for the target variable. |

Sources: [sktime/regression/base.py:49-64](), [sktime/regression/interval_based/_tsf.py:82-101]()

---

## Technical Implementation Details

### Internal Fitting Process
When `fit(X, y)` is called, the following steps occur:
1.  **Dependency Check**: `_check_estimator_deps(self)` ensures soft dependencies are met [sktime/regression/base.py:101-101]().
2.  **Reset**: The estimator state is cleared [sktime/regression/base.py:213-213]().
3.  **Input Validation**: `_check_regressor_input` validates $X$ and $y$ and retrieves metadata [sktime/regression/base.py:215-215]().
4.  **Capability Check**: Verifies if the estimator can handle the input data properties (e.g., multivariate) [sktime/regression/base.py:216-216]().
5.  **Data Conversion**: Converts $X$ and $y$ to the mtypes specified in `X_inner_mtype` and `y_inner_mtype` [sktime/regression/base.py:221-224]().
6.  **Internal Fit**: Calls `_fit(X, y)` which contains the algorithm-specific logic [sktime/regression/base.py:227-227]().

### Deep Learning Base
Deep learning regressors often inherit from `BaseDeepRegressor` [docs/source/api_reference/regression.rst:147-147](). They typically implement a `build_model` method to construct the neural network architecture before training starts in `_fit`. For example, the `FCNRegressor`'s `_fit` method would call `_build_model` to create the network [sktime/classification/deep_learning/fcn.py:133-180]() (Note: `FCNRegressor` logic follows the same pattern as `FCNClassifier`). The actual network architectures are defined in `sktime.networks` [sktime/networks/__init__.py:1-4]().

Sources: [sktime/regression/base.py:175-230](), [sktime/regression/interval_based/_tsf.py:123-132](), [sktime/classification/deep_learning/fcn.py:13-131](), [sktime/networks/__init__.py:1-4]()

---

# Page: Clustering

# Clustering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/clustering.rst](docs/source/api_reference/clustering.rst)
- [sktime/classification/tests/test_sklearn_compatibility.py](sktime/classification/tests/test_sklearn_compatibility.py)
- [sktime/clustering/__init__.py](sktime/clustering/__init__.py)
- [sktime/clustering/agglomerative.py](sktime/clustering/agglomerative.py)
- [sktime/clustering/base.py](sktime/clustering/base.py)
- [sktime/clustering/dbscan.py](sktime/clustering/dbscan.py)
- [sktime/clustering/k_means/__init__.py](sktime/clustering/k_means/__init__.py)
- [sktime/clustering/k_means/_k_means.py](sktime/clustering/k_means/_k_means.py)
- [sktime/clustering/k_means/_k_means_tslearn.py](sktime/clustering/k_means/_k_means_tslearn.py)
- [sktime/clustering/k_medoids.py](sktime/clustering/k_medoids.py)
- [sktime/clustering/k_shapes.py](sktime/clustering/k_shapes.py)
- [sktime/clustering/kernel_k_means.py](sktime/clustering/kernel_k_means.py)
- [sktime/clustering/metrics/__init__.py](sktime/clustering/metrics/__init__.py)
- [sktime/clustering/metrics/averaging/__init__.py](sktime/clustering/metrics/averaging/__init__.py)
- [sktime/clustering/metrics/averaging/_averaging.py](sktime/clustering/metrics/averaging/_averaging.py)
- [sktime/clustering/metrics/averaging/_dba.py](sktime/clustering/metrics/averaging/_dba.py)
- [sktime/clustering/metrics/medoids.py](sktime/clustering/metrics/medoids.py)
- [sktime/clustering/partitioning/__init__.py](sktime/clustering/partitioning/__init__.py)
- [sktime/clustering/partitioning/_lloyds.py](sktime/clustering/partitioning/_lloyds.py)
- [sktime/clustering/tests/test_agglomerative.py](sktime/clustering/tests/test_agglomerative.py)
- [sktime/clustering/tests/test_k_means.py](sktime/clustering/tests/test_k_means.py)
- [sktime/clustering/tests/test_k_medoids.py](sktime/clustering/tests/test_k_medoids.py)
- [sktime/clustering/tests/test_lloyds.py](sktime/clustering/tests/test_lloyds.py)
- [sktime/clustering/utils/plotting/_plot_partitions.py](sktime/clustering/utils/plotting/_plot_partitions.py)
- [sktime/dists_kernels/algebra.py](sktime/dists_kernels/algebra.py)
- [sktime/dists_kernels/compose.py](sktime/dists_kernels/compose.py)
- [sktime/dists_kernels/dtw/_dtw_sktime.py](sktime/dists_kernels/dtw/_dtw_sktime.py)
- [sktime/dists_kernels/edit_dist.py](sktime/dists_kernels/edit_dist.py)
- [sktime/dists_kernels/tests/test_dist_kernels_dunders.py](sktime/dists_kernels/tests/test_dist_kernels_dunders.py)
- [sktime/transformations/pca.py](sktime/transformations/pca.py)

</details>





The `sktime` clustering module provides a unified interface for time series clustering, extending the standard `fit`/`predict` paradigm to handle temporal data structures. It supports various algorithmic families including partitioning (Lloyd's-style), density-based, and kernel-based methods, specifically optimized for time series distances like Dynamic Time Warping (DTW).

## BaseClusterer Interface

All clusterers in `sktime` inherit from `BaseClusterer`, which provides a consistent API for fitting models to time series data and predicting cluster assignments.

### Key Methods and Lifecycle
- `fit(X, y=None)`: Transitions the estimator from an un-fitted to a fitted state. `X` can be a variety of Panel mtypes (e.g., `pd-multiindex`, `numpy3D`) [sktime/clustering/base.py:120-145]().
- `predict(X)`: Assigns each time series in `X` to a cluster index based on the fitted model [sktime/clustering/base.py:160-185]().
- `_fit(X, y)` / `_predict(X)`: Internal methods implemented by concrete subclasses to house the core algorithmic logic [sktime/clustering/base.py:250-300]().

### BaseClusterer Data Flow
The following diagram illustrates the transition from raw time series data to cluster labels via the `BaseClusterer` interface.

**Diagram: Clusterer Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputData["Time Series Panel"]
        ClusterModel["Clustering Algorithm"]
        Labels["Cluster Assignments"]
    end

    subgraph "Code Entity Space"
        X_train["X: Panel (numpy3D/pd-multiindex)"]
        FitMethod["BaseClusterer.fit()"]
        PredictMethod["BaseClusterer.predict()"]
        InternalFit["ConcreteClusterer._fit()"]
        Labels_Attr["self.labels_"]
        Y_pred["y_pred: np.ndarray"]
    end

    X_train --> FitMethod
    FitMethod --> InternalFit
    InternalFit --> Labels_Attr
    X_train --> PredictMethod
    Labels_Attr -.-> PredictMethod
    PredictMethod --> Y_pred
```
Sources: [sktime/clustering/base.py:120-300]()

## Partitioning Algorithms

Partitioning methods in `sktime` are largely centered around the Lloyd's algorithm framework, implemented in the `BaseTimeSeriesLloyds` class [sktime/clustering/partitioning/_lloyds.py:156-157]().

### K-Means and K-Medoids
- **TimeSeriesKMeans**: Implements the standard k-means logic for time series. It uses an averaging method (like `mean` or `dba`) to update cluster centers [sktime/clustering/k_means/_k_means.py:15-30]().
- **TimeSeriesKMedoids**: A variant where cluster centers must be actual instances from the dataset. It uses the `medoids` function to find the most central element in a cluster based on a distance matrix [sktime/clustering/k_medoids.py:14-15](), [sktime/clustering/k_medoids.py:143-175]().

### Initialization Strategies
Lloyd's-style algorithms support multiple initialization methods:
- `forgy`: Randomly selects `n_clusters` instances from the dataset as initial centers [sktime/clustering/partitioning/_lloyds.py:16-36]().
- `random`: Randomly assigns every point to a cluster and computes initial centers as the average of these assignments [sktime/clustering/partitioning/_lloyds.py:39-70]().
- `kmeans++`: Selects centers greedily by sampling points with probability proportional to their squared distance from the nearest existing center [sktime/clustering/partitioning/_lloyds.py:73-153]().

### K-Shapes
`TimeSeriesKShapes` is a specialized partitioning algorithm that uses a shape-based distance (SBD) and a specific centroid computation method to maintain the "shape" of the series regardless of scaling or shifting [sktime/clustering/k_shapes.py:18-40]().

Sources: [sktime/clustering/k_medoids.py:14-175](), [sktime/clustering/partitioning/_lloyds.py:16-157](), [sktime/clustering/k_shapes.py:18-40]()

## Density-Based and Kernel Methods

### TimeSeriesDBSCAN
`TimeSeriesDBSCAN` provides an interface to `sklearn.cluster.DBSCAN` while allowing the use of `sktime` distance metrics [sktime/clustering/dbscan.py:13-16]().
- **Distance Support**: It accepts strings for numba-accelerated distances (e.g., 'dtw', 'euclidean'), `sktime` pairwise transformers, or custom callables [sktime/clustering/dbscan.py:34-54]().
- **Tag Management**: The class dynamically clones tags from the provided distance transformer to ensure capabilities like `multivariate` or `unequal_length` are correctly reported [sktime/clustering/dbscan.py:151-158]().

### TimeSeriesKernelKMeans
This class acts as an adapter to `tslearn.clustering.KernelKMeans` [sktime/clustering/kernel_k_means.py:10-13](). It uses the Global Alignment Kernel (GAK) or other pairwise kernels to perform k-means in a high-dimensional feature space [sktime/clustering/kernel_k_means.py:20-35]().

Sources: [sktime/clustering/dbscan.py:13-158](), [sktime/clustering/kernel_k_means.py:10-107]()

## Hierarchical Clustering

### TimeSeriesAgglomerativeClustering
`TimeSeriesAgglomerativeClustering` wraps `sklearn.cluster.AgglomerativeClustering` to enable hierarchical clustering with time series distances. It supports various linkage criteria and distance metrics, similar to `TimeSeriesDBSCAN`.

Sources: [sktime/clustering/agglomerative.py:1-10]() (not shown in full, but implied by `docs/source/api_reference/clustering.rst:75`)

## Averaging and Medoid Methods

Updating cluster centers in time series clustering requires specialized averaging techniques to handle temporal alignment.

| Method | Class/Function | Description |
| :--- | :--- | :--- |
| **Arithmetic Mean** | `mean_average` | Standard element-wise mean across the time axis. Requires equal length series [sktime/clustering/metrics/averaging/_averaging.py:12-27](). |
| **DBA** | `dba` | DTW Barycenter Averaging. Iteratively refines a center by minimizing the DTW distance to all cluster members [sktime/clustering/metrics/averaging/_dba.py:10-30](). |
| **Medoid** | `medoids` | Identifies the existing instance in a cluster that has the minimum total distance to all other instances [sktime/clustering/metrics/medoids.py:10-25](). |

**Diagram: Center Update Logic**
```mermaid
graph LR
    subgraph "BaseTimeSeriesLloyds._fit"
        Assignment["assignment_indexes"]
        ComputeCenters["_compute_new_cluster_centers"]
    end

    subgraph "Averaging Logic"
        KMeans["TimeSeriesKMeans"] --> MeanAvg["mean_average()"]
        KMeans --> DBA["dba()"]
        KMedoids["TimeSeriesKMedoids"] --> MedoidFunc["medoids()"]
    end

    Assignment --> ComputeCenters
    ComputeCenters --> KMeans
    ComputeCenters --> KMedoids
```
Sources: [sktime/clustering/partitioning/_lloyds.py:11-13](), [sktime/clustering/metrics/averaging/_averaging.py:12-58](), [sktime/clustering/k_medoids.py:143-175]()

## Distance and Kernel Integration

Clustering performance depends heavily on the distance measure. `sktime` provides a flexible system for integrating distances via `sktime.dists_kernels`.

### Pairwise Transformers
Clusterers often utilize `BasePairwiseTransformerPanel` to compute distance matrices.
- **ScipyDist**: Interface to `scipy.spatial.distance.cdist` for standard vector distances [sktime/dists_kernels/scipy_dist.py:16-53]().
- **AggrDist**: Composes a tabular distance into a panel distance by aggregating entries (e.g., mean distance between all time points) [sktime/dists_kernels/compose_tab_to_panel.py:20-42]().
- **Numba Distances**: High-performance implementations of DTW, DDTW, and WDTW found in `sktime.dists_kernels._numba_distances` [sktime/dists_kernels/dtw/_dtw_sktime.py:1-10]() (not shown in full, but implied by `sktime/dists_kernels/dtw/_dtw_sktime.py`).
- **EditDist**: Provides interfaces to various edit distances like LCSS, EDR, ERP, and TWE, which are suitable for time series with varying lengths or noise [sktime/dists_kernels/edit_dist.py:12-13]().

### Distance Composition
The `sktime.dists_kernels.algebra.CombinedDistance` class allows combining multiple pairwise transformers using arithmetic operations (e.g., addition, multiplication, mean) [sktime/dists_kernels/algebra.py:13-26](). This enables creating complex distance measures by combining simpler ones.

Sources: [sktime/dists_kernels/scipy_dist.py:16-53](), [sktime/dists_kernels/compose_tab_to_panel.py:20-42](), [sktime/dists_kernels/dtw/_dtw_sktime.py:1-10](), [sktime/dists_kernels/edit_dist.py:12-13](), [sktime/dists_kernels/algebra.py:13-26]()

---

# Page: Detection

# Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/detection.rst](docs/source/api_reference/detection.rst)
- [examples/07_detection_anomaly_changepoints.ipynb](examples/07_detection_anomaly_changepoints.ipynb)
- [extension_templates/detection.py](extension_templates/detection.py)
- [sktime/detection/adapters/__init__.py](sktime/detection/adapters/__init__.py)
- [sktime/detection/adapters/_pyod.py](sktime/detection/adapters/_pyod.py)
- [sktime/detection/base/_base.py](sktime/detection/base/_base.py)
- [sktime/detection/base/tests/__init__.py](sktime/detection/base/tests/__init__.py)
- [sktime/detection/base/tests/test_base.py](sktime/detection/base/tests/test_base.py)
- [sktime/detection/bs.py](sktime/detection/bs.py)
- [sktime/detection/clasp.py](sktime/detection/clasp.py)
- [sktime/detection/clust.py](sktime/detection/clust.py)
- [sktime/detection/compose/__init__.py](sktime/detection/compose/__init__.py)
- [sktime/detection/compose/_as_transform.py](sktime/detection/compose/_as_transform.py)
- [sktime/detection/compose/_pipeline.py](sktime/detection/compose/_pipeline.py)
- [sktime/detection/eagglo.py](sktime/detection/eagglo.py)
- [sktime/detection/hampel.py](sktime/detection/hampel.py)
- [sktime/detection/hmm.py](sktime/detection/hmm.py)
- [sktime/detection/lof.py](sktime/detection/lof.py)
- [sktime/detection/momentfm.py](sktime/detection/momentfm.py)
- [sktime/detection/stray.py](sktime/detection/stray.py)
- [sktime/detection/tests/test_base.py](sktime/detection/tests/test_base.py)
- [sktime/detection/tests/test_bs.py](sktime/detection/tests/test_bs.py)
- [sktime/detection/tests/test_clasp.py](sktime/detection/tests/test_clasp.py)
- [sktime/detection/tests/test_datagen.py](sktime/detection/tests/test_datagen.py)
- [sktime/detection/tests/test_eagglo.py](sktime/detection/tests/test_eagglo.py)
- [sktime/detection/tests/test_ggs.py](sktime/detection/tests/test_ggs.py)
- [sktime/detection/tests/test_hmm.py](sktime/detection/tests/test_hmm.py)
- [sktime/detection/tests/test_hmm_learn.py](sktime/detection/tests/test_hmm_learn.py)
- [sktime/detection/tests/test_igts.py](sktime/detection/tests/test_igts.py)
- [sktime/detection/tests/test_lof.py](sktime/detection/tests/test_lof.py)
- [sktime/detection/tests/test_stray.py](sktime/detection/tests/test_stray.py)
- [sktime/detection/tspulse.py](sktime/detection/tspulse.py)
- [sktime/detection/wclust.py](sktime/detection/wclust.py)
- [sktime/utils/_testing/__init__.py](sktime/utils/_testing/__init__.py)
- [sktime/utils/_testing/scenarios_detection.py](sktime/utils/_testing/scenarios_detection.py)
- [sktime/utils/_testing/scenarios_getter.py](sktime/utils/_testing/scenarios_getter.py)

</details>



The `sktime.detection` module provides a unified interface for identifying patterns, anomalies, and structural changes in time series data. It supports three primary tasks: **Anomaly Detection**, **Changepoint Detection**, and **Segmentation** [sktime/detection/base/_base.py:40-50]().

## BaseDetector Interface

All detection algorithms in `sktime` inherit from `BaseDetector`, which extends the `BaseEstimator` framework to support both batch and stream-based detection [sktime/detection/base/_base.py:35-36]().

### Key Detection Tasks
The behavior and output of a detector are defined by the `task` tag [sktime/detection/base/_base.py:78]():

| Task | Description |
| :--- | :--- |
| `anomaly_detection` | Identifies points or sequences that differ significantly from "normal" properties [sktime/detection/base/_base.py:48-49](). |
| `change_point_detection` | Finds points where the statistical properties of the series change significantly [sktime/detection/base/_base.py:46-47](). |
| `segmentation` | Divides the series into discrete chunks based on specific criteria [sktime/detection/base/_base.py:43-45]().

### Core Methods
The interface follows the standard `fit-predict` paradigm with extensions for annotation [sktime/detection/base/_base.py:7-11]():

*   `fit(X, y=None)`: Fits the detector to training data. `y` is used for supervised or semi-supervised learning [sktime/detection/base/_base.py:142-152]().
*   `predict(X)`: Returns detections for the input series `X`. The output format depends on the `task` tag (e.g., indices for anomalies, intervals for segments) [sktime/detection/base/_base.py:224-231]().
*   `update(X, y=None)`: Updates the model state with new data without full refitting [sktime/detection/base/_base.py:10]().
*   `update_predict(X, y=None)`: Efficiently performs an update followed by a prediction on a stream [sktime/detection/base/_base.py:11]().

### Data Flow and Transformation
`BaseDetector` includes utility methods to convert between different detection representations, such as sparse indices and dense boolean masks [sktime/detection/base/_base.py:19-20]().

**Diagram: Detection Data Flow**
```mermaid
graph TD
    X["Input Time Series (X)"] --> Fit["fit(X, y)"]
    Fit --> State["Fitted Model (attributes_)"]
    X --> Predict["predict(X)"]
    State --> Predict
    Predict --> Sparse["Sparse Detections (ilocs)"]
    Sparse --> S2D["sparse_to_dense()"]
    S2D --> Dense["Dense Mask (pd.Series)"]
    
    subgraph "Internal Conversion Utilities"
        S2D
        D2S["dense_to_sparse()"]
        CP2S["change_points_to_segments()"]
    end
```
Sources: [sktime/detection/base/_base.py:142-183](), [sktime/detection/tests/test_base.py:50-123]()

---

## Algorithm Families

### 1. Segmentation
Segmentation algorithms partition a time series into regimes.

*   **ClaSPSegmentation**: Implements the Classification Score Profile (ClaSPS) algorithm for unsupervised segmentation [sktime/detection/clasp.py:177-180](). It can automatically determine window sizes using dominant FFT frequencies [sktime/detection/clasp.py:28-63]().
*   **GreedyGaussianSegmentation (GGS)**: A greedy approach for segmenting multivariate Gaussian processes [docs/source/api_reference/detection.rst:207-213]().
*   **InformationGainSegmentation (IGTS)**: Segments based on information gain [docs/source/api_reference/detection.rst:223-229]().
*   **HMM-based**: Segmentation using Hidden Markov Models (Gaussian, GMM, Poisson) via `hmm_learn` [docs/source/api_reference/detection.rst:191-238]().
*   **BinarySegmentation (BS)**: A recursive binary segmentation algorithm [docs/source/api_reference/detection.rst:248-254]().
*   **EAgglo**: An agglomerative segmentation algorithm [docs/source/api_reference/detection.rst:183-190]().
*   **STRAY**: A segmentation algorithm [docs/source/api_reference/detection.rst:239-245]().

### 2. Anomaly Detection
Detectors optimized for identifying outliers.

*   **SubLOF**: A windowed version of the Local Outlier Factor (LOF) algorithm. It fits LOF models to sliding windows of the time series [sktime/detection/lof.py:15-28]().
*   **HampelDetector**: Uses the Hampel filter (median absolute deviation) to identify outliers [docs/source/api_reference/detection.rst:78-84]().
*   **PyODDetector**: An adapter that allows using any outlier detection model from the `PyOD` library within the `sktime` framework [sktime/detection/adapters/_pyod.py:16-24]().
*   **Foundation Models**: Includes `MomentFMAnomalyDetector` and `TSPulseAnomalyDetector` [docs/source/api_reference/detection.rst:91-105]().
*   **ThresholdDetector**: A simple detector that identifies anomalies based on a threshold [docs/source/api_reference/detection.rst:130-137]().
*   **StatThresholdAnomaliser**: Identifies anomalous segments based on statistical thresholds [docs/source/api_reference/detection.rst:149-152]().

### 3. Changepoint Detection
Detectors specifically looking for structural breaks.

*   **PELT**: Pruned Exact Linear Time algorithm for optimal changepoint detection [docs/source/api_reference/detection.rst:46]().
*   **Binary Segmentation**: Includes `BinarySegmentation` and `SeededBinarySegmentation` [docs/source/api_reference/detection.rst:47-253]().
*   **CROPS**: Cost-optimized search for changepoints [docs/source/api_reference/detection.rst:44]().
*   **MovingWindow**: Detects changepoints using a moving window approach [docs/source/api_reference/detection.rst:45]().
*   **CircularBinarySegmentation**: A circular binary segmentation algorithm [docs/source/api_reference/detection.rst:150-151]().

---

## Composition and Pipelines

The `DetectorPipeline` class allows combining transformers with a final detector. This is often used for preprocessing (e.g., detrending, scaling) before running detection [sktime/detection/compose/_pipeline.py:8-15]().

### Pipeline Implementation
Pipelines can be constructed using the `*` operator, where the left operand is a transformer and the right is a detector [sktime/detection/base/_base.py:110-136]().

**Diagram: DetectorPipeline Structure**
```mermaid
graph LR
    subgraph "DetectorPipeline [sktime/detection/compose/_pipeline.py]"
        T1["BaseTransformer (e.g. Detrender)"] --> T2["BaseTransformer (e.g. Scaler)"]
        T2 --> D1["BaseDetector (e.g. SubLOF)"]
    end
    Input["Input X"] --> T1
    D1 --> Output["Detections (y)"]
```
Sources: [sktime/detection/compose/_pipeline.py:8-43](), [sktime/detection/base/_base.py:110-140]()

---

## Reduction Strategies

`sktime` provides "Adapters" and "Segmenters" that reduce detection tasks to other learning tasks.

| Class | Reduction Strategy | Source |
| :--- | :--- | :--- |
| `ClusterSegmenter` | Segments series by applying `sklearn` clustering to raw time points. | [sktime/detection/clust.py:17-27]() |
| `WindowSegmenter` | Applies clustering to sliding windows (overlapping or non-overlapping) to identify regimes. | [sktime/detection/wclust.py:144-167]() |
| `DetectorAsTransformer` | Wraps a detector to behave like a transformer, outputting detection scores or labels as a new series. | [sktime/detection/compose/_as_transform.py]() |

**Diagram: Reduction to Clustering**
```mermaid
graph TD
    X["Input X (Series)"] --> WS["WindowSegmenter [sktime/detection/wclust.py]"]
    WS --> Win["_window_timeseries()"]
    Win --> Clust["BaseClusterer.predict()"]
    Clust --> Aggr["_aggregate_labels()"]
    Aggr --> Y["Segment Labels"]
```
Sources: [sktime/detection/wclust.py:41-141](), [sktime/detection/clust.py:81-114]()

## Technical Implementation Details

### Tag System
Detectors use specific tags to communicate capabilities to the framework [sktime/detection/base/_base.py:67-88]():
*   `learning_type`: "unsupervised", "supervised", or "semi_supervised".
*   `task`: The detection sub-task.
*   `capability:update`: Boolean indicating if `update` is implemented.
*   `X_inner_mtype`: Preferred internal data format (e.g., "pd.DataFrame").

### Data Validation
Inputs are validated using `check_series` and `check_is_scitype` to ensure compatibility with the requested `X_inner_mtype` [sktime/detection/base/_base.py:30-32]().

Sources:
- [sktime/detection/base/_base.py]()
- [sktime/detection/compose/_pipeline.py]()
- [sktime/detection/lof.py]()
- [sktime/detection/wclust.py]()
- [sktime/detection/clust.py]()
- [docs/source/api_reference/detection.rst]()
- [sktime/detection/clasp.py]()

---

# Page: Distances, Kernels, and Alignment

# Distances, Kernels, and Alignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)
- [build_tools/check_backticks.py](build_tools/check_backticks.py)
- [docs/source/api_reference/dists_kernels.rst](docs/source/api_reference/dists_kernels.rst)
- [sktime/alignment/base.py](sktime/alignment/base.py)
- [sktime/alignment/dtaidist.py](sktime/alignment/dtaidist.py)
- [sktime/alignment/dtw_numba.py](sktime/alignment/dtw_numba.py)
- [sktime/alignment/edit_numba.py](sktime/alignment/edit_numba.py)
- [sktime/alignment/lucky.py](sktime/alignment/lucky.py)
- [sktime/alignment/naive.py](sktime/alignment/naive.py)
- [sktime/benchmarking/tests/__init__.py](sktime/benchmarking/tests/__init__.py)
- [sktime/clustering/tests/metrics/test_dba.py](sktime/clustering/tests/metrics/test_dba.py)
- [sktime/clustering/tests/metrics/test_medoids.py](sktime/clustering/tests/metrics/test_medoids.py)
- [sktime/dists_kernels/__init__.py](sktime/dists_kernels/__init__.py)
- [sktime/dists_kernels/base/adapters/_tslearn.py](sktime/dists_kernels/base/adapters/_tslearn.py)
- [sktime/dists_kernels/compose_tab_to_panel.py](sktime/dists_kernels/compose_tab_to_panel.py)
- [sktime/dists_kernels/ctw.py](sktime/dists_kernels/ctw.py)
- [sktime/dists_kernels/dtw/__init__.py](sktime/dists_kernels/dtw/__init__.py)
- [sktime/dists_kernels/dtw/_dtw_dtaidist.py](sktime/dists_kernels/dtw/_dtw_dtaidist.py)
- [sktime/dists_kernels/dtw/_dtw_python.py](sktime/dists_kernels/dtw/_dtw_python.py)
- [sktime/dists_kernels/dtw/_dtw_tslearn.py](sktime/dists_kernels/dtw/_dtw_tslearn.py)
- [sktime/dists_kernels/gak.py](sktime/dists_kernels/gak.py)
- [sktime/dists_kernels/lcss.py](sktime/dists_kernels/lcss.py)
- [sktime/dists_kernels/scipy_dist.py](sktime/dists_kernels/scipy_dist.py)
- [sktime/dists_kernels/signature_kernel.py](sktime/dists_kernels/signature_kernel.py)
- [sktime/dists_kernels/tests/__init__.py](sktime/dists_kernels/tests/__init__.py)
- [sktime/dists_kernels/tests/test_compose_tab_to_panel.py](sktime/dists_kernels/tests/test_compose_tab_to_panel.py)
- [sktime/dists_kernels/tests/test_scipy_dist.py](sktime/dists_kernels/tests/test_scipy_dist.py)
- [sktime/networks/base.py](sktime/networks/base.py)
- [sktime/performance_metrics/base/_base.py](sktime/performance_metrics/base/_base.py)
- [sktime/tests/__init__.py](sktime/tests/__init__.py)

</details>



The `sktime` library provides a unified framework for computing distances and kernels between time series (Panel data) and tabular data. It also includes an alignment interface for unsupervised sequence alignment, which can be used to derive distance measures or to synchronize multiple time series.

## Overview of Pairwise Transformers

In `sktime`, distances and kernels are treated as **Pairwise Transformers**. These estimators implement a common interface for computing a matrix of values between two collections of data [docs/source/api_reference/dists_kernels.rst:6-9]().

### Base Classes and Interface
*   **`BasePairwiseTransformer`**: The base class for distances/kernels between tabular vectors or data frame rows [sktime/dists_kernels/base.py:241]().
*   **`BasePairwiseTransformerPanel`**: The base class for distances/kernels between time series instances (Panel data) [sktime/dists_kernels/base.py:213]().

The primary method for these estimators is `transform(X, X2=None)`, which returns a 2D `numpy.ndarray` of shape `(n_instances_X, n_instances_X2)` [sktime/dists_kernels/compose_tab_to_panel.py:94-115]().

### Mapping Natural Language to Code Entities

The following diagram illustrates how high-level distance concepts map to specific classes and modules within the `sktime` architecture.

**Distance and Kernel Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        DTW["Dynamic Time Warping"]
        ED["Edit Distances"]
        AGGR["Aggregated Tabular Distance"]
        COMB["Arithmetic Combinations"]
        SCIPY["Scipy Distances"]
        GAK["Global Alignment Kernel"]
        SIGNATURE["Signature Kernel"]
    end

    subgraph "Code Entity Space (sktime.dists_kernels)"
        DtwDist["DtwDist"]
        EditDist["EditDist"]
        AggrDist["AggrDist"]
        CombinedDistance["CombinedDistance"]
        ScipyDist["ScipyDist"]
        GAKernel["GAKernel"]
        SignatureKernel["SignatureKernel"]
    end

    DTW --> DtwDist
    ED --> EditDist
    AGGR --> AggrDist
    COMB --> CombinedDistance
    SCIPY --> ScipyDist
    GAK --> GAKernel
    SIGNATURE --> SignatureKernel

    DtwDist --- dtw_file["sktime/dists_kernels/dtw/__init__.py"]
    EditDist --- edit_file["sktime/dists_kernels/edit_dist.py"]
    AggrDist --- tab_file["sktime/dists_kernels/compose_tab_to_panel.py"]
    CombinedDistance --- alg_file["sktime/dists_kernels/algebra.py"]
    ScipyDist --- scipy_file["sktime/dists_kernels/scipy_dist.py"]
    GAKernel --- gak_file["sktime/dists_kernels/gak.py"]
    SignatureKernel --- signature_file["sktime/dists_kernels/signature_kernel.py"]
```
Sources: [docs/source/api_reference/dists_kernels.rst:106-168](), [sktime/dists_kernels/algebra.py:13-14](), [sktime/dists_kernels/compose_tab_to_panel.py:20-21](), [sktime/dists_kernels/scipy_dist.py:15-16](), [sktime/dists_kernels/gak.py:11-12](), [sktime/dists_kernels/signature_kernel.py:12-13]()

---

## Time Series Distances and Kernels

`sktime` provides several families of time series distances, ranging from classic elastic measures to compositional wrappers.

### Elastic Distances
These distances allow for non-linear alignment of time series to account for phase shifts and varying speeds.
*   **DTW Family**: Includes `DtwDist` (native), `DtwPythonDist`, and wrappers for external libraries like `tslearn` (`DtwDistTslearn`, `SoftDtwDistTslearn`, `CtwDistTslearn`) and `dtaidist` (`DtwDtaidistUniv`, `DtwDtaidistMultiv`) [docs/source/api_reference/dists_kernels.rst:106-129](). `LuckyDtwDist` is also available [docs/source/api_reference/dists_kernels.rst:131-137]().
*   **Edit Distances**: `EditDist` implements measures like ERP (Edit Distance with Real Penalty) and MSM (Move-Split-Merge) [sktime/dists_kernels/edit_dist.py:11]().
*   **LCSS**: Longest Common Subsequence is available via `LcssTslearn` [docs/source/api_reference/dists_kernels.rst:161-167]().

### Composition and Algebra
Distances can be combined or transformed using meta-estimators:
*   **`CombinedDistance`**: Allows arithmetic operations (sum, product, mean) on multiple distance matrices via dunder methods like `+` or `*` [sktime/dists_kernels/algebra.py:13-54]().
*   **`AggrDist`**: Creates a panel distance by aggregating a tabular distance (e.g., `ScipyDist`) applied to all pairs of time points [sktime/dists_kernels/compose_tab_to_panel.py:20-42]().
*   **`FlatDist`**: Flattens time series into vectors and applies a tabular distance [sktime/dists_kernels/compose_tab_to_panel.py:165-170]().
*   **`PwTrafoPanelPipeline`**: Chains a series-to-series transformer with a pairwise distance [docs/source/api_reference/dists_kernels.rst:32-38]().
*   **`IndepDist`**: Applies a pairwise transformer independently to each variable of a multivariate time series [docs/source/api_reference/dists_kernels.rst:49-55]().
*   **`KernelFromDist`** and **`DistFromKernel`**: Convert between distance and kernel representations [docs/source/api_reference/dists_kernels.rst:75-81]().

### Time Series Kernels
`sktime` also provides specific kernel implementations for time series:
*   **`GAKernel`**: Global Alignment Kernel [docs/source/api_reference/dists_kernels.rst:189-195]().
*   **`SignatureKernel`**: Signature kernels from Kiraly et al, 2016 [docs/source/api_reference/dists_kernels.rst:197-203]().

### Tabular Distances
For tabular data, `ScipyDist` provides an interface to `scipy.spatial.distance.cdist`, supporting various metrics like Euclidean, Minkowski, Chebyshev, etc. [sktime/dists_kernels/scipy_dist.py:15-20](). It handles column alignment and variable weighting [sktime/dists_kernels/scipy_dist.py:35-48]().

### Numba-Accelerated Implementations
For high performance, `sktime` includes standalone `numba` distance functions in `sktime.distance` module. These are not wrapped in the `sktime` `BaseObject` interface, allowing their use within other `numba` compiled functions for end-to-end compilation [docs/source/api_reference/dists_kernels.rst:19-21]().

Sources: [docs/source/api_reference/dists_kernels.rst:19-21](), [sktime/dists_kernels/algebra.py:77-85](), [sktime/dists_kernels/compose_tab_to_panel.py:116-147](), [sktime/dists_kernels/scipy_dist.py:15-20](), [sktime/dists_kernels/scipy_dist.py:35-48](), [docs/source/api_reference/dists_kernels.rst:106-129](), [docs/source/api_reference/dists_kernels.rst:131-137](), [sktime/dists_kernels/edit_dist.py:11](), [docs/source/api_reference/dists_kernels.rst:161-167](), [docs/source/api_reference/dists_kernels.rst:49-55](), [docs/source/api_reference/dists_kernels.rst:75-81](), [docs/source/api_reference/dists_kernels.rst:189-195](), [docs/source/api_reference/dists_kernels.rst:197-203]()

---

## Alignment Interface

The alignment module focuses on finding the optimal mapping between sequences. Unlike distances which return a scalar, aligners return the warping path or aligned series.

### BaseAligner Interface
All aligners inherit from `BaseAligner` [sktime/alignment/base.py:37](). Key methods include:
*   `fit(X)`: Computes the alignment for a collection of series [sktime/alignment/base.py:74]().
*   `get_alignment()`: Returns a `pd.DataFrame` containing the `iloc` indices of the alignment [sktime/alignment/base.py:152]().
*   `get_alignment_loc()`: Returns a `pd.DataFrame` containing the `loc` indices of the alignment [sktime/alignment/base.py:191]().
*   `get_aligned()`: Returns the actual time series data transformed according to the alignment [sktime/alignment/base.py:12]().
*   `get_distance()`: Returns the overall distance associated with the alignment [sktime/alignment/base.py:13]().
*   `get_distance_matrix()`: Returns the distance matrix for multiple alignments [sktime/alignment/base.py:14]().

### Data Flow in Alignment
The following diagram describes the data flow from raw series to an alignment object.

**Alignment Data Flow**
```mermaid
graph LR
    X["X (Panel/df-list)"] --> fit["BaseAligner.fit(X)"]
    fit --> _fit["_fit(X_inner)"]
    _fit --> state["Fitted Aligner State (_)"]
    state --> get_align_iloc["get_alignment()"]
    get_align_iloc --> df_iloc_out["pd.DataFrame (iloc indices)"]
    state --> get_align_loc["get_alignment_loc()"]
    get_align_loc --> df_loc_out["pd.DataFrame (loc indices)"]
    state --> get_aligned_series["get_aligned()"]
    get_aligned_series --> series_out["list of pd.DataFrame (aligned series)"]
    state --> get_dist["get_distance()"]
    get_dist --> float_out["float (Distance)"]
    state --> get_dist_matrix["get_distance_matrix()"]
    get_dist_matrix --> matrix_out["np.ndarray (Distance Matrix)"]
```
Sources: [sktime/alignment/base.py:8-24](), [sktime/alignment/base.py:115-131](), [sktime/alignment/base.py:152-169](), [sktime/alignment/base.py:191-208](), [sktime/alignment/base.py:230-247](), [sktime/alignment/base.py:269-286]()

### Concrete Aligners
*   **`AlignerDtwNumba`**: Efficient DTW alignment for equal-length series, supporting weighted (WDTW) and derivative (DDTW) variants [sktime/alignment/dtw_numba.py:11-25](). It uses `numba` for performance [sktime/alignment/dtw_numba.py:21-22]().
*   **`DistFromAligner`**: A bridge estimator that converts any `BaseAligner` into a `BasePairwiseTransformerPanel` [docs/source/api_reference/dists_kernels.rst:65-71]().
*   **`AlignerDtaidist`**: An aligner using the `dtaidist` library for DTW [sktime/alignment/dtaidist.py:11-12]().
*   **`AlignerEditNumba`**: Numba-accelerated edit distance aligner [sktime/alignment/edit_numba.py:11-12]().
*   **`AlignerLucky`**: An aligner for LuckyDTW [sktime/alignment/lucky.py:11-12]().
*   **`AlignerNaive`**: A naive aligner for testing purposes [sktime/alignment/naive.py:11-12]().

Sources: [sktime/alignment/dtw_numba.py:63-71](), [sktime/alignment/base.py:40-48](), [sktime/alignment/dtaidist.py:11-12](), [sktime/alignment/edit_numba.py:11-12](), [sktime/alignment/lucky.py:11-12](), [sktime/alignment/naive.py:11-12]()

---

## Technical Implementation Details

### Tag System
Distances and aligners use the `sktime` tag system to communicate capabilities:
*   `capability:unequal_length`: Whether the distance can handle series of different lengths [sktime/alignment/base.py:45]().
*   `capability:multiple-alignment`: Whether the aligner can align more than two sequences [sktime/alignment/base.py:42]().
*   `capability:distance`: Whether the aligner computes/returns an overall distance [sktime/alignment/base.py:43]().
*   `capability:distance-matrix`: Whether the aligner computes/returns a distance matrix [sktime/alignment/base.py:44]().
*   `symmetric`: Whether $d(x, y) = d(y, x)$, used to optimize computations by only calculating the upper triangle of the distance matrix [sktime/dists_kernels/compose_tab_to_panel.py:87-89]().
*   `X_inner_mtype`: The mtype of `X` expected by the `_fit` method [sktime/alignment/base.py:47]().

### Integration with Clustering
Pairwise transformers are core components of distance-based clustering. For example, `TimeSeriesDBSCAN` accepts a `distance` parameter that can be a string (mapping to numba distances) or a `BasePairwiseTransformerPanel` instance [sktime/clustering/dbscan.py:13-32]().

| Feature | AggrDist | DtwDist | AlignerDtwNumba | ScipyDist |
| :--- | :--- | :--- | :--- | :--- |
| **Input Type** | Tabular Dist | Panel | Panel | Tabular |
| **Unequal Length** | No | Yes | No | N/A |
| **Numba Accelerated** | No | Optional | Yes | No |
| **Output** | Distance Matrix | Distance Matrix | Alignment Path/Dist | Distance Matrix |

Sources: [sktime/clustering/dbscan.py:151-157](), [sktime/dists_kernels/algebra.py:91-94](), [sktime/dists_kernels/compose_tab_to_panel.py:128-136](), [sktime/alignment/base.py:42-47](), [sktime/dists_kernels/scipy_dist.py:56-58]()

---

# Page: Parameter Estimation

# Parameter Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/alignment.rst](docs/source/api_reference/alignment.rst)
- [docs/source/api_reference/param_est.rst](docs/source/api_reference/param_est.rst)
- [sktime/classification/compose/__init__.py](sktime/classification/compose/__init__.py)
- [sktime/classification/compose/_pipeline.py](sktime/classification/compose/_pipeline.py)
- [sktime/classification/ensemble/_ctsf.py](sktime/classification/ensemble/_ctsf.py)
- [sktime/classification/ensemble/_weighted.py](sktime/classification/ensemble/_weighted.py)
- [sktime/param_est/compose/_func_fitter.py](sktime/param_est/compose/_func_fitter.py)
- [sktime/param_est/compose/_pipeline.py](sktime/param_est/compose/_pipeline.py)
- [sktime/param_est/plugin/_forecaster.py](sktime/param_est/plugin/_forecaster.py)
- [sktime/param_est/plugin/_transformer.py](sktime/param_est/plugin/_transformer.py)
- [sktime/param_est/stationarity/__init__.py](sktime/param_est/stationarity/__init__.py)
- [sktime/param_est/stationarity/_adf_arch.py](sktime/param_est/stationarity/_adf_arch.py)
- [sktime/param_est/stationarity/_dfgls.py](sktime/param_est/stationarity/_dfgls.py)
- [sktime/param_est/stationarity/_kpss_arch.py](sktime/param_est/stationarity/_kpss_arch.py)
- [sktime/param_est/stationarity/_phillips_perron.py](sktime/param_est/stationarity/_phillips_perron.py)
- [sktime/param_est/stationarity/_statsmodels.py](sktime/param_est/stationarity/_statsmodels.py)
- [sktime/param_est/stationarity/_variance_ratio.py](sktime/param_est/stationarity/_variance_ratio.py)
- [sktime/param_est/stationarity/_zivot_andrews.py](sktime/param_est/stationarity/_zivot_andrews.py)
- [sktime/regression/compose/_ensemble.py](sktime/regression/compose/_ensemble.py)
- [sktime/regression/compose/_pipeline.py](sktime/regression/compose/_pipeline.py)
- [sktime/regression/kernel_based/_rocket_regressor.py](sktime/regression/kernel_based/_rocket_regressor.py)
- [sktime/transformations/detrend/_detrend.py](sktime/transformations/detrend/_detrend.py)
- [sktime/transformations/detrend/tests/test_deseasonalise.py](sktime/transformations/detrend/tests/test_deseasonalise.py)
- [sktime/transformations/impute.py](sktime/transformations/impute.py)
- [sktime/transformations/supervised_intervals.py](sktime/transformations/supervised_intervals.py)

</details>



The `sktime.param_est` module provides a unified interface for estimators that extract statistical properties or structural parameters from time series data [docs/source/api_reference/param_est.rst:7-10](). Unlike forecasters or classifiers, these estimators do not produce predictions or labels for new data; instead, they populate fitted attributes (ending in `_`) that describe the input series, such as stationarity status, seasonal periods, or optimal lag orders [sktime/param_est/base.py:1-20]().

## BaseParamFitter Interface

All parameter estimators inherit from `BaseParamFitter` [sktime/param_est/base.py:14-14](). This base class establishes a standard lifecycle:

1.  **`fit(X, y=None)`**: The primary entry point. It handles data conversion based on the estimator's `X_inner_mtype` tag and calls the private `_fit(X)` method [sktime/param_est/stationarity/_statsmodels.py:95-98]().
2.  **`update(X)`**: Allows updating the fitted parameters with new data without necessarily refitting from scratch [sktime/param_est/tests/test_all_param_est.py:43-45]().
3.  **`get_fitted_params()`**: Returns a dictionary of the estimated parameters [sktime/param_est/tests/test_all_param_est.py:30-35]().

### Parameter Estimation Lifecycle
The following diagram illustrates the flow from raw data to the retrieval of estimated parameters.

Title: Parameter Fitter Data Flow
```mermaid
graph TD
    subgraph "Input Space"
        X["Time Series (X)"]
        Y["Exogenous (y)"]
    end

    subgraph "BaseParamFitter (Code Entity)"
        FIT["fit(X, y)"]
        CONV["_check_X / _convert_X"]
        PRIV_FIT["_fit(X)"]
        ATTR["Set attributes_"]
    end

    subgraph "Result Space"
        GFP["get_fitted_params()"]
        DICT["Parameter Dict"]
    end

    X --> FIT
    Y --> FIT
    FIT --> CONV
    CONV --> PRIV_FIT
    PRIV_FIT --> ATTR
    ATTR -.-> GFP
    GFP --> DICT
```
Sources: [sktime/param_est/base.py:14-30](), [sktime/param_est/stationarity/_statsmodels.py:95-127](), [sktime/param_est/tests/test_all_param_est.py:30-42]()

---

## Stationarity Testing

Stationarity estimators provide a boolean `stationary_` attribute along with test statistics and p-values. sktime provides wrappers for both `statsmodels` and `arch` implementations [sktime/param_est/stationarity/__init__.py:1-14]().

| Class | Source Library | Test Description |
| :--- | :--- | :--- |
| `StationarityADF` | `statsmodels` | Augmented Dickey-Fuller unit root test [sktime/param_est/stationarity/_statsmodels.py:13-17](). |
| `StationarityKPSS` | `statsmodels` | Kwiatkowski-Phillips-Schmidt-Shin test for trend stationarity [sktime/param_est/stationarity/_statsmodels.py:160-165](). |
| `StationarityADFArch` | `arch` | ADF test with additional lag selection options [sktime/param_est/stationarity/_adf_arch.py:17-25](). |
| `StationarityDFGLS` | `arch` | Dickey-Fuller GLS Unit Root Test [sktime/param_est/stationarity/_dfgls.py:17-22](). |
| `StationarityPhillipsPerron` | `arch` | Phillips-Perron test for unit roots [sktime/param_est/stationarity/_phillips_perron.py:17-22](). |
| `StationarityKPSSArch` | `arch` | KPSS test for stationarity [sktime/param_est/stationarity/_kpss_arch.py:17-22](). |
| `StationarityZivotAndrews` | `arch` | Zivot-Andrews unit root test with structural breaks [sktime/param_est/stationarity/_zivot_andrews.py:17-22](). |
| `StationarityVarianceRatio` | `statsmodels` | Variance Ratio Test for random walk hypothesis [sktime/param_est/stationarity/_variance_ratio.py:17-22](). |
| `BreakvarHeteroskedasticityTest` | `statsmodels` | Test for heteroskedasticity in time series with structural breaks [sktime/param_est/stationarity/_sm_breakvar.py:17-22](). |

Sources: [sktime/param_est/stationarity/_statsmodels.py:13-165](), [sktime/param_est/stationarity/_adf_arch.py:17-25](), [sktime/param_est/stationarity/_dfgls.py:17-22](), [sktime/param_est/stationarity/_phillips_perron.py:17-22](), [sktime/param_est/stationarity/_kpss_arch.py:17-22](), [sktime/param_est/stationarity/_zivot_andrews.py:17-22](), [sktime/param_est/stationarity/_variance_ratio.py:17-22](), [sktime/param_est/stationarity/_sm_breakvar.py:17-22](), [sktime/param_est/stationarity/__init__.py:1-14]()

---

## Lag Selection and Autocorrelation

These estimators help identify the temporal structure of the data, often used to configure autoregressive models or check for white noise residuals [docs/source/api_reference/param_est.rst:94-105]().

*   **`ARLagOrderSelector`**: Selects the optimal lag order for AR models using Information Criteria like AIC, BIC, or HQIC [sktime/param_est/lag/_arlag.py:17-35](). It wraps `statsmodels.tsa.ar_model.ar_select_order` [sktime/param_est/lag/_arlag.py:153-155]().
*   **`AcorrLjungbox`**: Performs the Ljung-Box test for autocorrelation at specified lags [sktime/param_est/lag/_acorrljungbox.py:12-18](). It populates `lb_statistic_` and `lb_pvalue_` [sktime/param_est/lag/_acorrljungbox.py:34-41]().

Sources: [sktime/param_est/lag/_arlag.py:17-170](), [sktime/param_est/lag/_acorrljungbox.py:12-83](), [docs/source/api_reference/param_est.rst:94-105]()

---

## Cointegration and Multivariate Estimation

For multivariate time series, parameter estimators detect long-term relationships between variables [docs/source/api_reference/param_est.rst:117-127]().

*   **`JohansenCointegration`**: Determines the cointegration rank for Vector Error Correction Models (VECM) [sktime/param_est/cointegration/_johansen.py:14-25]().
    *   **Inputs**: Requires multivariate data (at least 2 variables) [sktime/param_est/cointegration/_johansen.py:122-123]().
    *   **Logic**: Uses trace statistics and eigenvalues to identify if non-stationary series are stationary "together" [sktime/param_est/cointegration/_johansen.py:27-33]().
    *   **Implementation**: Interfaces with `statsmodels.tsa.vector_ar.vecm.coint_johansen` [sktime/param_est/cointegration/_johansen.py:178-180]().

### Multivariate Parameter Selection
Title: Johansen Cointegration Mapping
```mermaid
graph LR
    subgraph "Input (pd.DataFrame)"
        DF["Endogenous Variables"]
    end

    subgraph "JohansenCointegration (Class)"
        SM["statsmodels.tsa.vector_ar.vecm.coint_johansen"]
        CVT["cvt_ (Trace Critical Values)"]
        LR1["lr1_ (Trace Statistic)"]
    end

    subgraph "Application"
        RANK["coint_rank"]
        VECM["VECM Forecaster"]
    end

    DF --> SM
    SM --> CVT
    SM --> LR1
    CVT --> RANK
    LR1 --> RANK
    RANK --> VECM
```
Sources: [sktime/param_est/cointegration/_johansen.py:14-80](), [sktime/param_est/cointegration/_johansen.py:178-180](), [docs/source/api_reference/param_est.rst:117-127]()

---

## Seasonality Detection

Seasonality estimators identify the seasonal period of a time series.

*   **`SeasonalityACF`**: Estimates seasonality based on the autocorrelation function (ACF) [sktime/param_est/seasonality/_acf.py:17-22]().
*   **`SeasonalityACFqstat`**: Estimates seasonality using the ACF and Ljung-Box Q-statistic [sktime/param_est/seasonality/_acf_qstat.py:17-22]().
*   **`SeasonalityPeriodogram`**: Estimates seasonality using periodogram analysis [sktime/param_est/seasonality/_periodogram.py:17-22]().

These estimators are particularly useful when combined with `PluginParamsForecaster` to automatically determine the `sp` (seasonal period) parameter for seasonal forecasters.

Sources: [docs/source/api_reference/param_est.rst:65-74](), [sktime/param_est/seasonality/_acf.py:17-22](), [sktime/param_est/seasonality/_acf_qstat.py:17-22](), [sktime/param_est/seasonality/_periodogram.py:17-22]()

---

## Composition and Utilities

sktime provides meta-estimators to integrate parameter estimation into larger workflows [docs/source/api_reference/param_est.rst:25-50]().

### Functional and Plugin Estimators
*   **`FunctionParamFitter`**: Wraps an arbitrary callable into the `BaseParamFitter` interface. The result of the function is assigned to a user-defined parameter name [sktime/param_est/compose/_func_fitter.py:11-25]().
*   **`ParamFitterPipeline`**: Chains multiple `BaseParamFitter` instances sequentially. The output of one parameter fitter can be used as input for the next, or the final fitted parameters are collected [sktime/param_est/compose/_pipeline.py:15-20]().
*   **`PluginParamsForecaster`**: A composition tool that first runs a `param_est` and then "plugs" the resulting fitted parameters into a forecaster's constructor or `set_params` before calling `fit` [sktime/param_est/plugin/_forecaster.py:38-55](). This is frequently used for "Auto-Seasonal" forecasters where the seasonal period is estimated from the data before forecasting.
*   **`PluginParamsTransformer`**: Similar to `PluginParamsForecaster`, but plugs parameters into a `BaseTransformer` [sktime/param_est/plugin/_transformer.py:38-55]().

### Naive and Fixed Parameters
*   **`FixedParams`**: Simply sets parameters to fixed values provided during initialization, allowing them to be treated as "estimated" in pipelines [sktime/param_est/fixed/_fixed.py:11-16]().

### Plugin Composition Example
The `PluginParamsForecaster` allows for dynamic parameter selection.

Title: PluginParamsForecaster Workflow
```mermaid
graph TD
    subgraph "Input Data"
        Y_in["y (Time Series)"]
        X_in["X (Exogenous)"]
        FH_in["fh (Forecasting Horizon)"]
    end

    subgraph "PluginParamsForecaster (Code Entity)"
        PPF_FIT["fit(y, X, fh)"]
        PE_CLONE["param_est_.clone()"]
        PE_FIT["param_est_.fit(y, X, fh)"]
        PE_GET_PARAMS["param_est_.get_fitted_params()"]
        RESOLVE_MAP["_resolve_param_map()"]
        FC_CLONE["forecaster_.clone()"]
        FC_SET_PARAMS["forecaster_.set_params()"]
        FC_FIT["forecaster_.fit(y, X, fh)"]
    end

    subgraph "Output"
        FITTED_FC["forecaster_ (Fitted)"]
    end

    Y_in --> PPF_FIT
    X_in --> PPF_FIT
    FH_in --> PPF_FIT

    PPF_FIT --> PE_CLONE
    PE_CLONE --> PE_FIT
    PE_FIT --> PE_GET_PARAMS
    PE_GET_PARAMS --> RESOLVE_MAP
    RESOLVE_MAP --> FC_SET_PARAMS
    FC_SET_PARAMS --> FC_CLONE
    FC_CLONE --> FC_FIT
    FC_FIT --> FITTED_FC
```
Sources: [sktime/param_est/compose/_func_fitter.py:11-101](), [sktime/param_est/compose/_pipeline.py:15-20](), [sktime/param_est/plugin/_forecaster.py:38-55](), [sktime/param_est/plugin/_forecaster.py:147-157](), [sktime/param_est/plugin/_transformer.py:38-55](), [sktime/param_est/fixed/_fixed.py:11-16](), [docs/source/api_reference/param_est.rst:25-60]()

---

# Page: Registry and Catalogues

# Registry and Catalogues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/_nopytest_tests.py](sktime/_nopytest_tests.py)
- [sktime/registry/__init__.py](sktime/registry/__init__.py)
- [sktime/registry/_base_classes.py](sktime/registry/_base_classes.py)
- [sktime/registry/_config.py](sktime/registry/_config.py)
- [sktime/registry/_craft.py](sktime/registry/_craft.py)
- [sktime/registry/_lookup.py](sktime/registry/_lookup.py)
- [sktime/registry/_lookup_sklearn.py](sktime/registry/_lookup_sklearn.py)
- [sktime/registry/_scitype.py](sktime/registry/_scitype.py)
- [sktime/registry/tests/test_craft.py](sktime/registry/tests/test_craft.py)
- [sktime/registry/tests/test_lookup.py](sktime/registry/tests/test_lookup.py)
- [sktime/registry/tests/test_scitype.py](sktime/registry/tests/test_scitype.py)
- [sktime/registry/tests/test_tags.py](sktime/registry/tests/test_tags.py)
- [sktime/utils/sklearn/__init__.py](sktime/utils/sklearn/__init__.py)
- [sktime/utils/sklearn/_adapt_df.py](sktime/utils/sklearn/_adapt_df.py)
- [sktime/utils/sklearn/_scitype.py](sktime/utils/sklearn/_scitype.py)
- [sktime/utils/sklearn/tests/__init__.py](sktime/utils/sklearn/tests/__init__.py)

</details>



The `sktime` registry and catalogue systems provide the infrastructure for object discovery, metadata management, and curated collections. The registry allows users and developers to programmatically list, filter, and inspect estimators based on their capabilities (tags) and interfaces (scitypes). The catalogue system builds upon this to organize collections of estimators and datasets, primarily for benchmarking and comparative evaluation.

## Estimator Registry

The registry is the central hub for discovering estimators and their metadata. It is built on three pillars: `scitype` (the interface type), `tags` (the capability metadata), and the `all_estimators` lookup utility.

### Scitype System
Every object in `sktime` is associated with a "scientific type" or `scitype`. This string identifier (e.g., `"forecaster"`, `"classifier"`, `"transformer"`) defines the unified interface the object adheres to [sktime/registry/_scitype.py:34-43](). The `scitype` utility function determines these types by inspecting the `object_type` tag or the class inheritance hierarchy [sktime/registry/_scitype.py:115-121]().

### Lookup and Discovery
The `all_estimators` function is the primary entry point for object discovery. It allows filtering by scitype and by specific tag values, such as finding all forecasters that can handle missing values [sktime/registry/_lookup.py:34-42](). The `all_tags` function can be used to retrieve all available tags for a given estimator type [sktime/registry/_lookup.py:8-10]().

### Registry Entities and Code Mapping

The following diagram maps the conceptual registry components to their implementation in the codebase.

#### Registry Discovery Flow
```mermaid
graph TD
    UserQuery["User Query"] -- "estimator_types='forecaster'" --> AllEstimators["all_estimators()"]
    UserQuery -- "filter_tags={'capability:missing_values': True}" --> AllEstimators
    AllEstimators --> GetBaseClassLookup["get_base_class_lookup()"]
    GetBaseClassLookup --> BASE_CLASS_REGISTER["BASE_CLASS_REGISTER (sktime.registry._base_classes)"]
    AllEstimators --> ESTIMATOR_TAG_REGISTER["ESTIMATOR_TAG_REGISTER (sktime.registry._tags)"]
    BASE_CLASS_REGISTER -- "Provides base classes for scitypes" --> AllEstimators
    AllEstimators -- "Crawls modules for classes" --> Results["List of (Name, Class)"]
```
Sources: [sktime/registry/_lookup.py:34-42](), [sktime/registry/_scitype.py:34-53](), [sktime/registry/_base_classes.py:1-26](), [sktime/registry/_tags.py:32]()

For details on tag definitions and scitype inference, see [Estimator Registry](#9.1).

---

## Catalogues and Benchmarking

The Catalogue system provides a framework for organizing curated collections of `sktime` objects. While the registry is an automated index of all available code, a `BaseCatalogue` is a manually or programmatically curated subset used for specific tasks like benchmarking or domain-specific applications.

### The BaseCatalogue Interface
A catalogue organizes entries into categories such as `dataset`, `forecaster`, `metric`, and `cv_splitter`.
*   **`_get()`**: Private method that returns a dictionary mapping categories to lists of specifications.
*   **`get(as_object=True)`**: Public method that resolves string specifications into live objects using the `craft` utility.

### Deserialization with Craft
The `craft` utility is essential for catalogues, allowing objects to be instantiated from string specifications (e.g., `"NaiveForecaster(strategy='last')"`) without explicit imports [sktime/registry/_craft.py:55-62](). It can also infer and retrieve necessary Python dependencies for a given specification using `deps()` [sktime/registry/_craft.py:8-9](), and generate import statements using `imports()` [sktime/registry/_craft.py:9](). The `craft` function supports both simple expressions and longer code blocks, with an optional `safe` mode to restrict execution to propositional expressions [sktime/registry/_craft.py:80-131]().

### Catalogue Architecture

This diagram shows how the Catalogue system bridges high-level collections to the underlying registry and instantiation logic.

#### Catalogue Resolution Logic
```mermaid
graph LR
    subgraph "Catalogue Space"
        BaseCatalogue["BaseCatalogue"] --> GetPrivate["_get()"]
        GetPrivate --> SpecsDict["Dict of Specifications (Strings/Dicts)"]
    end

    subgraph "Registry & Instantiation Space"
        Craft["craft(spec) (sktime.registry._craft)"]
        AllEstimators["all_estimators() (sktime.registry._lookup)"]
        AllSklearnEstimators["_all_sklearn_estimators() (sktime.registry._lookup_sklearn)"]
    end

    SpecsDict -- "Specification String" --> Craft
    Craft -- "Resolves class names" --> AllEstimators
    Craft -- "Resolves class names" --> AllSklearnEstimators
    Craft -- "Evaluates expression" --> InstantiatedObject["Instantiated Estimator/Object"]
```
Sources: [sktime/registry/_craft.py:55-62](), [sktime/registry/_craft.py:173-175](), [sktime/registry/_lookup.py:34]()

For details on creating custom catalogues and running benchmarks, see [Catalogues and Benchmarking](#9.2).

---

## Related Pages
- [Tag System](#2.3) — Deep dive into the metadata used by the registry.
- [Testing Framework](#2.4) — How `all_estimators` powers the contract testing suite.
- [Extension Templates](#11.4) — How to register new scitypes and tags.

Sources: [sktime/registry/__init__.py:1-43](), [docs/source/api_reference.rst:40-44]()

---

# Page: Estimator Registry

# Estimator Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/_nopytest_tests.py](sktime/_nopytest_tests.py)
- [sktime/classification/all/__init__.py](sktime/classification/all/__init__.py)
- [sktime/classification/distance_based/__init__.py](sktime/classification/distance_based/__init__.py)
- [sktime/classification/dummy/_dummy.py](sktime/classification/dummy/_dummy.py)
- [sktime/classification/kernel_based/__init__.py](sktime/classification/kernel_based/__init__.py)
- [sktime/classification/kernel_based/_svc.py](sktime/classification/kernel_based/_svc.py)
- [sktime/classification/kernel_based/tests/__init__.py](sktime/classification/kernel_based/tests/__init__.py)
- [sktime/classification/shapelet_based/__init__.py](sktime/classification/shapelet_based/__init__.py)
- [sktime/classification/shapelet_based/_mrseql.py](sktime/classification/shapelet_based/_mrseql.py)
- [sktime/classification/shapelet_based/_mrsqm.py](sktime/classification/shapelet_based/_mrsqm.py)
- [sktime/detection/all/__init__.py](sktime/detection/all/__init__.py)
- [sktime/forecasting/all/__init__.py](sktime/forecasting/all/__init__.py)
- [sktime/performance_metrics/_annotation/__init__.py](sktime/performance_metrics/_annotation/__init__.py)
- [sktime/performance_metrics/_annotation/metrics.py](sktime/performance_metrics/_annotation/metrics.py)
- [sktime/performance_metrics/all/__init__.py](sktime/performance_metrics/all/__init__.py)
- [sktime/performance_metrics/tests/test_annotation_metrics.py](sktime/performance_metrics/tests/test_annotation_metrics.py)
- [sktime/performance_metrics/tests/test_segmentation_metrics.py](sktime/performance_metrics/tests/test_segmentation_metrics.py)
- [sktime/registry/__init__.py](sktime/registry/__init__.py)
- [sktime/registry/_base_classes.py](sktime/registry/_base_classes.py)
- [sktime/registry/_config.py](sktime/registry/_config.py)
- [sktime/registry/_craft.py](sktime/registry/_craft.py)
- [sktime/registry/_lookup.py](sktime/registry/_lookup.py)
- [sktime/registry/_lookup_sklearn.py](sktime/registry/_lookup_sklearn.py)
- [sktime/registry/_scitype.py](sktime/registry/_scitype.py)
- [sktime/registry/tests/test_craft.py](sktime/registry/tests/test_craft.py)
- [sktime/registry/tests/test_lookup.py](sktime/registry/tests/test_lookup.py)
- [sktime/registry/tests/test_scitype.py](sktime/registry/tests/test_scitype.py)
- [sktime/registry/tests/test_tags.py](sktime/registry/tests/test_tags.py)
- [sktime/regression/all/__init__.py](sktime/regression/all/__init__.py)
- [sktime/regression/interval_based/__init__.py](sktime/regression/interval_based/__init__.py)
- [sktime/transformations/all/__init__.py](sktime/transformations/all/__init__.py)
- [sktime/utils/sklearn/__init__.py](sktime/utils/sklearn/__init__.py)
- [sktime/utils/sklearn/_adapt_df.py](sktime/utils/sklearn/_adapt_df.py)
- [sktime/utils/sklearn/_scitype.py](sktime/utils/sklearn/_scitype.py)
- [sktime/utils/sklearn/tests/__init__.py](sktime/utils/sklearn/tests/__init__.py)

</details>



The Estimator Registry is the central discovery and metadata system in `sktime`. It provides a unified interface for looking up, filtering, and instantiating objects based on their **scitype** (scientific type) and **tags** (capabilities and requirements). This system powers the automated testing framework, documentation generation, and user-facing discovery tools.

## Core Lookup: `all_estimators()`

The primary entry point for discovery is the `all_estimators` function defined in [sktime/registry/_lookup.py:35-43](). It allows users and internal systems to crawl the `sktime` codebase for classes that inherit from `BaseObject` or `BaseEstimator`.

### Discovery Mechanism
The function utilizes `skbase.lookup.all_objects` to crawl the package, excluding specific modules like `tests`, `setup`, and `contrib` [sktime/registry/_lookup.py:32](). It filters results based on:
1.  **Scitype**: e.g., 'forecaster', 'classifier', 'transformer' [sktime/registry/_lookup.py:54-60]().
2.  **Tags**: Key-value pairs describing capabilities, such as `capability:missing_values` [sktime/registry/_lookup.py:73-100]().
3.  **Exclusions**: Specific estimator names to omit [sktime/registry/_lookup.py:103-104]().

### Data Flow for Discovery
The following diagram illustrates how `all_estimators` interacts with the registry components to return filtered results.

**Estimator Discovery Data Flow**
```mermaid
graph TD
    User["User/System Call"] -- "all_estimators(estimator_types, filter_tags)" --> AE["all_estimators()"]
    AE --> SC["_check_estimator_types()"]
    SC --> BCR["get_base_class_register()"]
    AE --> AL["skbase.lookup.all_objects()"]
    AL -- "Crawls Filesystem" --> FS["sktime/"]
    FS -- "Found Classes" --> AE
    AE -- "Filters by Tags" --> TR["ESTIMATOR_TAG_REGISTER"]
    AE -- "Returns List/DataFrame" --> Output["Filtered Estimators"]
```
Sources: [sktime/registry/_lookup.py:35-160](), [sktime/registry/_base_classes.py:1-26]()

## Scitype System and Inference

A **scitype** defines a unified interface for a family of objects (e.g., all forecasters adhere to the `BaseForecaster` API) [sktime/registry/_scitype.py:40-43]().

### Scitype Registration
Scitypes are registered in `sktime/registry/_base_classes.py` by defining classes that inherit from `_BaseScitypeOfObject` [sktime/registry/_base_classes.py:35-44](). Each registration provides:
*   `scitype_name`: The unique identifier string [sktime/registry/_base_classes.py:9-10]().
*   `get_base_class()`: Should return the base class corresponding to the scitype [sktime/registry/_base_classes.py:19-20]().
*   `get_test_class()`: Should return the test class for the scitype [sktime/registry/_base_classes.py:21-23]().

### Scitype Inference
The `scitype()` function determines the type of an object or class using a three-pass logic [sktime/registry/_scitype.py:115-121]():
1.  **Tag Check**: Looks for the `object_type` tag on the object [sktime/registry/_scitype.py:135-141]().
2.  **Scikit-learn Check**: If the object is from `sklearn`, it maps `sklearn` mixins (e.g., `ClassifierMixin`) to `sktime` scitypes [sktime/registry/_scitype.py:146-150](), [sktime/utils/sklearn/_scitype.py:73-78]().
3.  **Inheritance Check**: Checks if the object is a subclass/instance of registered base classes [sktime/registry/_scitype.py:155-160]().

**Scitype Inheritance and Mapping**
```mermaid
classDiagram
    class BaseObject {
        +get_class_tag()
        +get_tag()
    }
    class _BaseScitypeOfObject {
        <<interface>>
        +get_base_class()
        +get_test_class()
    }
    class forecaster {
        +scitype_name: "forecaster"
    }
    class classifier {
        +scitype_name: "classifier"
    }
    
    _BaseScitypeOfObject <|-- forecaster
    _BaseScitypeOfObject <|-- classifier
    forecaster ..> BaseForecaster : "maps to"
    classifier ..> BaseClassifier : "maps to"
    BaseObject <|-- BaseForecaster
    BaseObject <|-- BaseClassifier
```
Sources: [sktime/registry/_base_classes.py:35-110](), [sktime/registry/_scitype.py:34-114]()

### Scitype Coercion
The `coerce_scitype` function (imported from [sktime/registry/_scitype_coercion.py]()) is used to convert an object from one scitype to another, if a valid conversion path exists. This is crucial for interoperability between different types of estimators or for adapting estimators to different data structures. For example, a tabular regressor might be coerced into a time series regressor.

Sources: [sktime/registry/__init__.py:14]()

## The Tag System

Tags are metadata attached to classes or instances to describe their properties. The `ESTIMATOR_TAG_REGISTER` contains the master list of valid tags [sktime/registry/_tags.py:31]().

| Tag Key | Purpose | Example Value |
| :--- | :--- | :--- |
| `object_type` | Defines the scitype(s) of the object | `"forecaster"` |
| `python_dependencies` | Lists soft dependencies required | `["statsmodels", "pmdarima"]` |
| `capability:missing_values` | Indicates if the estimator handles NaNs | `True` |
| `X-y-must-have-same-index` | Requirement for input data alignment | `True` |

Tags are used by `all_estimators` to perform fine-grained filtering [sktime/registry/_lookup.py:73-100]().

Sources: [sktime/registry/__init__.py:16-18](), [sktime/registry/_lookup.py:160-162]()

## Crafting and Deserialization

The `craft` module provides utilities to reconstruct objects from string specifications, effectively acting as a deserializer [sktime/registry/_craft.py:10-18]().

*   **`craft(spec, safe=False)`**: Reconstructs an estimator from a string like `"NaiveForecaster(sp=12)"` or complex dunder compositions like `"Deseasonalizer() * NaiveForecaster()"` [sktime/registry/_craft.py:55-132](). The `safe` parameter [sktime/registry/_craft.py:127-132]() restricts the allowed expressions to prevent arbitrary code execution, which is important for security when deserializing untrusted input.
*   **`deps(spec)`**: Analyzes a string specification and returns all PEP 440 compatible dependencies required to run that specific model [sktime/registry/_craft.py:157-187]().
*   **`imports(spec)`**: Generates the necessary python import statements for the estimators found in the string [sktime/registry/_craft.py:11-12]().

**Crafting Process**
```mermaid
graph TD
    A[Specification String] --> B{Parse AST};
    B -- "safe=True" --> C{Validate AST for Safety};
    C -- "Unsafe" --> D[Raise ValueError];
    C -- "Safe" --> E[Resolve Namespaces];
    B -- "safe=False" --> E;
    E -- "sktime/sklearn estimators" --> F[all_estimators() / _all_sklearn_estimators()];
    F --> G[Dynamic Execution];
    G --> H[Instantiated Object];
    H -- "str(obj)" --> A;
```
Sources: [sktime/registry/_craft.py:55-190](), [sktime/registry/_lookup.py:35-43](), [sktime/registry/_lookup_sklearn.py:1-2]()

## Registry Applications

### Automated Testing
The testing framework uses `get_test_classes_for_obj(obj)` to dynamically determine which test suites to run against a given estimator. If an object is a `forecaster`, it will automatically be subjected to `TestAllForecasters` and `TestAllObjects`.

### Documentation Generation
The `sktime` documentation system uses the registry to generate "Estimator Search" tables and API reference pages. It pulls `short_descr` and `scitype_name` directly from the registered scitype classes [sktime/registry/_base_classes.py:38-44]().

### Soft Dependency Management
The registry tracks `python_dependencies` via tags. Functions like `deps()` allow the system to check if the environment is capable of running a specific model before attempting instantiation [sktime/registry/_craft.py:157-187]().

Sources: [sktime/registry/_base_classes.py:1-26](), [sktime/registry/_craft.py:188-210]()

---

# Page: Catalogues and Benchmarking

# Catalogues and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/benchmarking.rst](docs/source/api_reference/benchmarking.rst)
- [extension_templates/catalogue.py](extension_templates/catalogue.py)
- [sktime/benchmarking/__init__.py](sktime/benchmarking/__init__.py)
- [sktime/benchmarking/_storage_handlers.py](sktime/benchmarking/_storage_handlers.py)
- [sktime/benchmarking/analysis/__init__.py](sktime/benchmarking/analysis/__init__.py)
- [sktime/benchmarking/analysis/_base.py](sktime/benchmarking/analysis/_base.py)
- [sktime/benchmarking/base.py](sktime/benchmarking/base.py)
- [sktime/benchmarking/benchmarks.py](sktime/benchmarking/benchmarks.py)
- [sktime/benchmarking/data.py](sktime/benchmarking/data.py)
- [sktime/benchmarking/evaluation.py](sktime/benchmarking/evaluation.py)
- [sktime/benchmarking/experiments.py](sktime/benchmarking/experiments.py)
- [sktime/benchmarking/metrics.py](sktime/benchmarking/metrics.py)
- [sktime/benchmarking/orchestration.py](sktime/benchmarking/orchestration.py)
- [sktime/benchmarking/results.py](sktime/benchmarking/results.py)
- [sktime/benchmarking/strategies.py](sktime/benchmarking/strategies.py)
- [sktime/benchmarking/tasks.py](sktime/benchmarking/tasks.py)
- [sktime/benchmarking/tests/test_add_methods.py](sktime/benchmarking/tests/test_add_methods.py)
- [sktime/benchmarking/tests/test_fault_tolerance.py](sktime/benchmarking/tests/test_fault_tolerance.py)
- [sktime/benchmarking/tests/test_incremental_store.py](sktime/benchmarking/tests/test_incremental_store.py)
- [sktime/benchmarking/tests/test_orchestration.py](sktime/benchmarking/tests/test_orchestration.py)
- [sktime/benchmarking/tests/test_storage_handlers.py](sktime/benchmarking/tests/test_storage_handlers.py)
- [sktime/benchmarking/tests/test_v1_deprecation.py](sktime/benchmarking/tests/test_v1_deprecation.py)
- [sktime/catalogues/base/_base.py](sktime/catalogues/base/_base.py)
- [sktime/catalogues/classification/dummy/_dummy_classification.py](sktime/catalogues/classification/dummy/_dummy_classification.py)
- [sktime/catalogues/forecasting/__init__.py](sktime/catalogues/forecasting/__init__.py)
- [sktime/catalogues/forecasting/dummy/_dummy_forecasting.py](sktime/catalogues/forecasting/dummy/_dummy_forecasting.py)
- [sktime/catalogues/tests/test_all_catalogues.py](sktime/catalogues/tests/test_all_catalogues.py)
- [sktime/catalogues/tests/test_base.py](sktime/catalogues/tests/test_base.py)
- [sktime/catalogues/tests/test_dummy_catalogues_benchmarking.py](sktime/catalogues/tests/test_dummy_catalogues_benchmarking.py)

</details>



The `sktime` benchmarking framework provides a structured system for evaluating estimators across multiple datasets, metrics, and splitting strategies. It is supported by the `BaseCatalogue` system, which organizes collections of estimators and datasets to facilitate large-scale experimentation.

## 1. The Catalogue System

The `BaseCatalogue` class provides a unified interface for managing collections of `sktime` objects. Catalogues are used to group related estimators or datasets (e.g., "all baseline forecasters" or "standard classification datasets") for use in benchmarking tasks.

### BaseCatalogue Interface
A catalogue serves as a registry for specific `scitypes`. Key methods include:
* `get_catalog`: Returns the full collection of objects.
* `get_tags`: Returns metadata about the catalogue itself.

### System Architecture: Catalogues
The following diagram shows how `BaseCatalogue` interacts with specific task-based catalogues.

**Catalogue Entity Map**
```mermaid
graph TD
    subgraph "Code Entity Space"
        BC["BaseCatalogue [sktime/catalogues/base/_base.py]"]
        DFC["DummyForecastingCatalogue [sktime/catalogues/forecasting/dummy/_dummy_forecasting.py]"]
        DCC["DummyClassificationCatalogue [sktime/catalogues/classification/dummy/_dummy_classification.py]"]
        
        BC <|-- DFC
        BC <|-- DCC
    end

    subgraph "Registry Space"
        SCT["_SCTYPE_TO_COLLECTION [sktime/benchmarking/benchmarks.py:27-31]"]
        DS_SCT["_DATASET_SCITYPES [sktime/benchmarking/benchmarks.py:21]"]
    end

    BC --> SCT
    DS_SCT --> SCT
```
Sources: [sktime/catalogues/base/_base.py:1-50](), [sktime/benchmarking/benchmarks.py:21-31]()

---

## 2. Benchmarking Framework

The benchmarking framework is built around the `BaseBenchmark` class, with specialized implementations for different learning tasks like `ForecastingBenchmark` and `ClassificationBenchmark`.

### Core Components
1.  **Tasks**: Defined via `add_task`, these encapsulate a dataset loader, a cross-validation splitter, and a list of scorers [sktime/benchmarking/benchmarks.py:805]().
2.  **Estimators**: Added via `add_estimator`, these are the models being evaluated [sktime/benchmarking/benchmarks.py:805]().
3.  **Orchestration**: The `Orchestrator` handles the execution loop, managing the fitting and prediction of every strategy across every fold of every dataset [sktime/benchmarking/orchestration.py:18-36]().
4.  **Results Persistence**: Handled by `BenchmarkResultsPersistence`, which manages atomic writes and crash-safe checkpoints in JSON, CSV, or Parquet formats [sktime/benchmarking/_results_persistence.py:1-50](), [sktime/benchmarking/_storage_handlers.py:59-87]().

### Data Flow: Benchmarking Execution
The following diagram illustrates the flow from task definition to result persistence.

**Benchmarking Data Flow**
```mermaid
sequenceDiagram
    participant B as ForecastingBenchmark
    participant O as Orchestrator
    participant E as evaluate()
    participant P as BenchmarkResultsPersistence
    
    B->>B: add_task(dataset_loader, cv_splitter, scorers)
    B->>B: add_estimator(forecaster)
    B->>O: run(path)
    O->>E: calls sktime.forecasting.model_evaluation.evaluate
    E->>E: fit/predict loop
    E-->>O: FoldResults
    O->>P: persist_result(ResultObject)
    P->>P: _atomic_write_path [sktime/benchmarking/_storage_handlers.py:44]
```
Sources: [sktime/benchmarking/forecasting.py:19-89](), [sktime/benchmarking/orchestration.py:113-135](), [sktime/benchmarking/_storage_handlers.py:44-57]()

### Benchmarking Classes
| Class | Role | File Reference |
| :--- | :--- | :--- |
| `ForecastingBenchmark` | Orchestrates forecasting experiments. | [sktime/benchmarking/forecasting.py:19]() |
| `ClassificationBenchmark` | Orchestrates classification experiments. | [sktime/benchmarking/classification.py:15]() |
| `ResultObject` | Dataclass container for a single task-model result. | [sktime/benchmarking/_benchmarking_dataclasses.py:130]() |
| `Orchestrator` | Iterates over tasks and strategies to execute runs. | [sktime/benchmarking/orchestration.py:18]() |

---

## 3. Evaluation and Statistical Analysis

Once benchmark results are collected, the `Evaluator` class provides tools for statistical comparison and visualization.

### Statistical Tests
The framework supports several statistical methods to compare estimator performance:
*   **Friedman Test**: Used to determine if there are significant differences between multiple strategies across datasets [sktime/benchmarking/analysis/_base.py:11-69]().
*   **Wilcoxon Signed-Rank Test**: For pairwise comparison of two strategies.
*   **T-Test**: Standard parametric test for performance differences [sktime/benchmarking/evaluation.py:187-200]().

### Critical Difference Diagrams
The `CriticalDifferenceDiagram` class generates Demsar-style diagrams. These diagrams visualize the average ranks of estimators and use Nemenyi post-hoc tests to identify "cliques" of estimators whose performance is not statistically different [sktime/benchmarking/analysis/_base.py:72-129]().

### Metrics and Result Handling
| Entity | Description | Reference |
| :--- | :--- | :--- |
| `Evaluator.rank()` | Calculates average ranks across datasets. | [sktime/benchmarking/evaluation.py:167-190]() |
| `Evaluator.evaluate()` | Computes mean and stderr for specified metrics. | [sktime/benchmarking/evaluation.py:68-140]() |
| `PairwiseMetric` | Computes metrics pairwise, with standard error. | [sktime/benchmarking/metrics.py:13-46]() |
| `AggregateMetric` | Computes aggregate metrics, with standard error using jackknife resampling. | [sktime/benchmarking/metrics.py:49-110]() |

Sources: [sktime/benchmarking/evaluation.py:18-40](), [sktime/benchmarking/analysis/_base.py:72-100](), [sktime/benchmarking/metrics.py:1-167]()

---

## 4. Persistence and Fault Tolerance

The benchmarking system is designed for long-running experiments that may be interrupted.

### Persistence Logic
*   **Incremental Storage**: Results are saved to a `.parts/` directory as they complete [sktime/benchmarking/benchmarks.py:176-180]().
*   **Atomic Writes**: To prevent file corruption, the system writes to a `.tmp` file before replacing the target file [sktime/benchmarking/_storage_handlers.py:28-41]().
*   **Storage Backends**: Supported via `JSONStorageHandler`, `CSVStorageHandler`, and `ParquetStorageHandler` [sktime/benchmarking/_storage_handlers.py:59-130]().

### Persistence Flow
**Result Persistence Architecture**
```mermaid
graph LR
    subgraph "Persistence Layer"
        RP["BenchmarkResultsPersistence [sktime/benchmarking/_results_persistence.py]"]
        IS["IncrementalStore [sktime/benchmarking/_incremental_store.py]"]
        SH["BaseStorageHandler [sktime/benchmarking/_storage_handlers.py]"]
    end

    RP --> IS
    RP --> SH
    IS -->|Writes| PARTS[".parts/ folder"]
    SH -->|Writes| FINAL["results.json / .csv / .parquet"]
```
Sources: [sktime/benchmarking/_results_persistence.py:1-30](), [sktime/benchmarking/_storage_handlers.py:1-15](), [sktime/benchmarking/benchmarks.py:182-190]()

---

# Page: Splitting

# Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/split.rst](docs/source/api_reference/split.rst)
- [sktime/split/__init__.py](sktime/split/__init__.py)
- [sktime/split/compose/__init__.py](sktime/split/compose/__init__.py)
- [sktime/split/compose/_repeat.py](sktime/split/compose/_repeat.py)
- [sktime/split/compose/_sync_to_longest.py](sktime/split/compose/_sync_to_longest.py)
- [sktime/split/tests/test_sync_to_longest.py](sktime/split/tests/test_sync_to_longest.py)

</details>



The `sktime.split` module provides a comprehensive suite of algorithms for temporal and instance-based data splitting [docs/source/api_reference/split.rst:7-7](). These utilities are essential for time series cross-validation, model evaluation (backtesting), and hyperparameter tuning.

Unlike standard cross-validation in `scikit-learn`, `sktime` splitters respect the temporal ordering of data to prevent leakage from the future into the past.

### High-Level Architecture

The splitting framework is built on a unified interface where every splitter inherits from `BaseSplitter`. Splitters are categorized primarily by their `split_type` tag:
- **Temporal Splitters**: Split a single or multiple time series by temporal order (tag `"split_type"="temporal"`) [docs/source/api_reference/split.rst:40-42]().
- **Instance Splitters**: Split panels or hierarchical series by the instance identifier, keeping entire series together in train or test sets (tag `"split_type"="instance"`) [docs/source/api_reference/split.rst:91-94]().

#### Splitter Interface Mapping
The following diagram maps natural language splitting concepts to the primary code entities within the `sktime.split` module.

**Concept to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Cross Validation Strategy"]
        B["Train/Test Split"]
        C["Sliding Window"]
        D["Expanding Window"]
        E["Repeating Splits"]
        F["Synchronizing Panel Splits"]
    end

    subgraph "Code Entity Space"
        A1["BaseSplitter"]
        B1["temporal_train_test_split"]
        C1["SlidingWindowSplitter"]
        D1["ExpandingWindowSplitter"]
        E1["Repeat"]
        F1["SyncToLongest"]
        G1["_split() / _split_loc()"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    F --> F1
    A1 -. "defines interface" .-> G1
    B1 -. "utility function" .-> A1
    E1 -. "composes" .-> A1
    F1 -. "composes" .-> A1
```
Sources: [sktime/split/base/_base.py](), [sktime/split/temporal_train_test_split.py:20-27](), [sktime/split/slidingwindow.py:25-25](), [sktime/split/expandingwindow.py](), [sktime/split/compose/_repeat.py:11-12](), [sktime/split/compose/_sync_to_longest.py:18-19]()

---

## Splitter Interface and Base Classes
All splitters follow the `BaseSplitter` interface, which provides standardized methods for generating indices. The core logic is implemented in private methods `_split` (for positional `iloc` indices) and `_split_loc` (for label-based `loc` indices) [sktime/split/base/_base.py]().

Key methods include:
- `split(y)`: Generates pairs of `(train_indices, test_indices)` as numpy arrays [sktime/split/base/_base.py]().
- `split_series(y)`: Generates pairs of `(y_train, y_test)` as data containers [sktime/split/base/_base.py]().
- `get_n_splits(y)`: Returns the number of folds for a given series [sktime/split/base/_base.py]().

The `temporal_train_test_split` function [sktime/split/temporal_train_test_split.py:35-38]() provides a quick utility for splitting a single time series into training and test folds.

For a deep dive into the base class logic and utility functions like `temporal_train_test_split`, see **[Splitter Interface and Base Classes](#10.1)**.

Sources: [sktime/split/base/_base.py](), [sktime/split/temporal_train_test_split.py:35-38]()

---

## Splitter Implementations
`sktime` includes a wide variety of concrete implementations to handle different temporal validation scenarios.

### Window-Based Splitters
These splitters use windows defined by a `window_length` and a `step_length`.
- **SlidingWindowSplitter**: Moves a fixed-length training window across the series [sktime/split/slidingwindow.py]().
- **ExpandingWindowSplitter**: Starts with an initial window and expands the training set in each fold [sktime/split/expandingwindow.py]().
- **ExpandingSlidingWindowSplitter**: Combines aspects of both expanding and sliding windows [sktime/split/expandingslidingwindow.py]().

### Cutoff and Greedy Splitters
- **CutoffSplitter**: Splits data at user-defined manual cutoff points [sktime/split/cutoff.py]().
- **CutoffFhSplitter**: A variant of `CutoffSplitter` that also considers the forecasting horizon [sktime/split/cutoff.py]().
- **ExpandingGreedySplitter**: Successively cuts test folds off the end of the series based on a `test_size` [sktime/split/expandinggreedy.py]().
- **ExpandingCutoffSplitter**: Combines expanding windows with a specific starting cutoff point [sktime/split/expandingcutoff.py]().
- **SlidingGreedySplitter**: Similar to `ExpandingGreedySplitter` but with a sliding window [sktime/split/slidinggreedy.py]().

### Specialized Splitters
- **SameLocSplitter**: Replicates the `loc` (label-based) indices from a template series onto a new series [sktime/split/sameloc.py:18-23]().
- **SingleWindowSplitter**: Generates a single split based on a fixed window length [sktime/split/singlewindow.py]().
- **InstanceSplitter**: Splits Panel or Hierarchical data by the instance index, ensuring entire series are in either train or test sets [sktime/split/instance.py]().
- **ForecastingHorizonSplitter**: Splits based on a given forecasting horizon [sktime/split/fh.py]().
- **TestPlusTrainSplitter**: Creates a test set that includes both the test and train regions of another splitter [sktime/split/testplustrain.py]().

### Composition Splitters
The `sktime.split.compose` module provides splitters that combine other splitters to create more complex strategies [sktime/split/compose/__init__.py:1-1]().
- **Repeat**: Repeats the splits generated by an inner splitter a specified number of times, either element-wise or sequence-wise [sktime/split/compose/_repeat.py:11-12]().
- **SyncToLongest**: Wraps a temporal splitter to make it work with unequal-length panels, synchronizing cutoffs to the longest series [sktime/split/compose/_sync_to_longest.py:18-19]().

For detailed parameters and behavior of each implementation, see **[Splitter Implementations](#10.2)**.

#### Backtesting Logic Flow
The following diagram illustrates how a splitter interacts with data containers to produce folds for model evaluation.

**Backtesting Data Flow**
```mermaid
flowchart LR
    Data["y (pd.Series / pd.DataFrame)"] --> Splitter["BaseSplitter Implementation"]
    Splitter -- "split_series(y)" --> Fold1["Fold 1: (y_train, y_test)"]
    Splitter -- "split_series(y)" --> FoldN["Fold N: (y_train, y_test)"]
    
    Fold1 --> Eval["evaluate() / backtest"]
    FoldN --> Eval
```
Sources: [sktime/split/base/_base.py](), [docs/source/api_reference/split.rst:24-26](), [sktime/split/temporal_train_test_split.py:128-128]()

---

## Summary Table of Key Entities

| Entity | Type | Purpose |
| :--- | :--- | :--- |
| `BaseSplitter` | Base Class | Foundation for all splitting strategies in sktime. |
| `temporal_train_test_split` | Function | Quick utility for a single temporal split of `y` and `X`. |
| `SlidingWindowSplitter` | Class | Fixed-length training window that "slides" forward. |
| `ExpandingWindowSplitter` | Class | Training window that grows with each fold. |
| `SameLocSplitter` | Class | Compositional splitter to align splits across different series. |
| `InstanceSplitter` | Class | Splits Panel/Hierarchical data by instance ID rather than time. |
| `Repeat` | Class | Repeats the splits of an inner splitter. |
| `SyncToLongest` | Class | Adapts temporal splitters for unequal-length panels by synchronizing to the longest series. |

Sources: [sktime/split/__init__.py:3-21](), [sktime/split/temporal_train_test_split.py:35-38](), [sktime/split/sameloc.py:18-23](), [docs/source/api_reference/split.rst:91-94](), [sktime/split/compose/_repeat.py:11-12](), [sktime/split/compose/_sync_to_longest.py:18-19]()

---

# Page: Splitter Interface and Base Classes

# Splitter Interface and Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/split/base/_base_splitter.py](sktime/split/base/_base_splitter.py)
- [sktime/split/base/_base_windowsplitter.py](sktime/split/base/_base_windowsplitter.py)
- [sktime/split/base/_common.py](sktime/split/base/_common.py)
- [sktime/split/cutoff.py](sktime/split/cutoff.py)
- [sktime/split/expandinggreedy.py](sktime/split/expandinggreedy.py)
- [sktime/split/expandingwindow.py](sktime/split/expandingwindow.py)
- [sktime/split/sameloc.py](sktime/split/sameloc.py)
- [sktime/split/singlewindow.py](sktime/split/singlewindow.py)
- [sktime/split/slidinggreedy.py](sktime/split/slidinggreedy.py)
- [sktime/split/slidingwindow.py](sktime/split/slidingwindow.py)
- [sktime/split/temporal_train_test_split.py](sktime/split/temporal_train_test_split.py)
- [sktime/split/testplustrain.py](sktime/split/testplustrain.py)
- [sktime/split/tests/test_cutoff.py](sktime/split/tests/test_cutoff.py)
- [sktime/split/tests/test_expandinggreedy.py](sktime/split/tests/test_expandinggreedy.py)
- [sktime/split/tests/test_expandingwindow.py](sktime/split/tests/test_expandingwindow.py)
- [sktime/split/tests/test_sameloc.py](sktime/split/tests/test_sameloc.py)
- [sktime/split/tests/test_singlewindow.py](sktime/split/tests/test_singlewindow.py)
- [sktime/split/tests/test_slidinggreedy.py](sktime/split/tests/test_slidinggreedy.py)
- [sktime/split/tests/test_slidingwindow.py](sktime/split/tests/test_slidingwindow.py)
- [sktime/split/tests/test_split.py](sktime/split/tests/test_split.py)
- [sktime/split/tests/test_temporaltraintest.py](sktime/split/tests/test_temporaltraintest.py)
- [sktime/split/tests/test_testplustrain.py](sktime/split/tests/test_testplustrain.py)

</details>



The `sktime.split` module provides a unified framework for temporal and instance-based data splitting. Unlike standard cross-validation tools, `sktime` splitters are designed to handle the temporal dependencies inherent in time series data, supporting integer-based, time-delta, and date-offset windows.

## Overview of BaseSplitter

The `BaseSplitter` class is the foundational abstract base for all splitting strategies in `sktime`. It provides a consistent interface for generating train and test indices from various time series formats, including Series, Panel, and Hierarchical data [sktime/split/base/_base_splitter.py:17-40]().

### Key Parameters
*   `fh`: The forecasting horizon, which determines the length and position of the test split [sktime/split/base/_base_splitter.py:61-70]().

### The Split Pattern
The interface distinguishes between index-based splitting (`split`) and data-container splitting (`split_series`):

1.  **`split(y)`**: Generates `iloc` (integer position) references for train and test sets [sktime/split/base/_base_splitter.py:111-128]().
2.  **`_split(y)`**: A private method containing the core logic for `iloc` splitting, called by `split` [sktime/split/base/_base_splitter.py:141-160]().
3.  **`split_loc(y)`**: Generates `loc` (label-based) references [sktime/split/base/_base_splitter.py:162-179]().
4.  **`_split_loc(y)`**: A private method containing the core logic for `loc` splitting, called by `split_loc` [sktime/split/base/_base_splitter.py:181-190]().
5.  **`split_series(y)`**: A convenience generator that yields the actual data objects (e.g., `pd.Series` or `pd.DataFrame`) instead of just indices [sktime/split/base/_base_splitter.py:234-255]().

**Sources:** [sktime/split/base/_base_splitter.py:17-70](), [sktime/split/base/_base_splitter.py:111-255]()

## Implementation Architecture

The splitter framework follows a template pattern where the public `split` method handles data coercion and broadcasting, while the private `_split` or `_split_loc` methods contain the core logic implemented by subclasses.

### Data Flow and Internal Methods
When `split(y)` is called, the following sequence occurs:
1.  Input `y` is coerced to a `pd.Index` via `_coerce_to_index` [sktime/split/base/_base_splitter.py:129]().
2.  If `y` is Hierarchical and the splitter does not natively support it (tag `split_hierarchical=False`), the splitter uses `_split_vectorized` to broadcast the split across instances [sktime/split/base/_base_splitter.py:131-136]().
3.  The core logic is executed in `_split` (for `iloc`) or `_split_loc` (for `loc`) [sktime/split/base/_base_splitter.py:138-139]().

### System Entity Map: Splitter Interface
This diagram maps the natural language requirements of time series splitting to the specific code entities in the base class.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Temporal Split Requirement"]
        B["Hierarchical Broadcasting"]
        C["Integer vs Label Indexing"]
        D["Data Object Output"]
    end

    subgraph "Code Entity Space (sktime/split/base/_base_splitter.py)"
        BaseSplitter["BaseSplitter (Class)"]
        Split["split() (Public Method)"]
        SplitLoc["split_loc() (Public Method)"]
        SplitSeries["split_series() (Public Method)"]
        InternalSplit["_split() (Private Method)"]
        InternalSplitLoc["_split_loc() (Private Method)"]
        Vectorized["_split_vectorized() (Utility)"]
        Coerce["_coerce_to_index() (Utility)"]
    end

    A --> BaseSplitter
    B --> Vectorized
    C --> Split
    C --> SplitLoc
    D --> SplitSeries

    Split --> Coerce
    Split --> InternalSplit
    SplitLoc --> Coerce
    SplitLoc --> InternalSplitLoc
    SplitSeries --> Coerce
    SplitSeries --> InternalSplit
    SplitSeries --> InternalSplitLoc
```
**Sources:** [sktime/split/base/_base_splitter.py:17-255]()

## Temporal Train-Test Split Utility

The `temporal_train_test_split` function is a high-level utility for creating a single train/test split. It is designed to be a temporal-aware alternative to `sklearn.model_selection.train_test_split` [sktime/split/temporal_train_test_split.py:19-43]().

### Functional Logic
*   **Endogenous Data (`y`)**: Always split according to `test_size`, `train_size`, or `fh` [sktime/split/temporal_train_test_split.py:46-48]().
*   **Exogenous Data (`X`)**: If provided, `X` is split at the exact same indices as `y` using a `SameLocSplitter` [sktime/split/temporal_train_test_split.py:135-138]().
*   **Anchoring**: The `anchor` parameter ("start" or "end") determines where the cut occurs if the requested sizes do not encompass the full series [sktime/split/temporal_train_test_split.py:69-74]().

### Splitter Delegation
The function delegates to specialized internal splitters depending on the input:
1.  If `fh` is provided, it uses `ForecastingHorizonSplitter` [sktime/split/temporal_train_test_split.py:113-119]().
2.  Otherwise, it uses `TemporalTrainTestSplitter` [sktime/split/temporal_train_test_split.py:122-125]().

**Sources:** [sktime/split/temporal_train_test_split.py:19-140]()

## Core Splitter Classes and Relationships

The following diagram illustrates the relationship between the base classes and the utility functions, highlighting the data flow for both univariate and hierarchical data.

```mermaid
graph TD
    BaseObject["BaseObject (sktime/base.py)"]
    BaseSplitter["BaseSplitter (sktime/split/base/_base_splitter.py)"]
    BaseWindowSplitter["BaseWindowSplitter (sktime/split/base/_base_windowsplitter.py)"]
    
    TTTSplitter["TemporalTrainTestSplitter (sktime/split/temporal_train_test_split.py)"]
    FHSplitter["ForecastingHorizonSplitter (sktime/split/fh.py)"]
    SlidingWS["SlidingWindowSplitter (sktime/split/slidingwindow.py)"]
    CutoffS["CutoffSplitter (sktime/split/cutoff.py)"]
    ExpandingGS["ExpandingGreedySplitter (sktime/split/expandinggreedy.py)"]
    SlidingGS["SlidingGreedySplitter (sktime/split/slidinggreedy.py)"]
    TestPlusTrainS["TestPlusTrainSplitter (sktime/split/testplustrain.py)"]
    SameLocS["SameLocSplitter (sktime/split/sameloc.py)"]
    
    Utility["temporal_train_test_split() (Function)"]

    BaseObject --|> BaseSplitter
    BaseSplitter --|> TTTSplitter
    BaseSplitter --|> FHSplitter
    BaseSplitter --|> BaseWindowSplitter
    BaseSplitter --|> CutoffS
    BaseSplitter --|> ExpandingGS
    BaseSplitter --|> SlidingGS
    BaseSplitter --|> TestPlusTrainS
    BaseSplitter --|> SameLocS

    BaseWindowSplitter --|> SlidingWS
    
    Utility -- "Uses" --> TTTSplitter
    Utility -- "Uses" --> FHSplitter
    Utility -- "Uses" --> SameLocS

    subgraph "Data Input"
        Y["y (Series/Panel/Hierarchical)"]
        X["X (Series/Panel/Hierarchical)"]
    end
    
    Y --> Utility
    X --> Utility
    Utility --> Result["(y_train, y_test, X_train, X_test)"]
```
**Sources:** [sktime/split/base/_base_splitter.py:17-18](), [sktime/split/temporal_train_test_split.py:143-144](), [sktime/split/base/_base_windowsplitter.py:88-90](), [sktime/split/cutoff.py:103-104](), [sktime/split/expandinggreedy.py:19-20](), [sktime/split/slidinggreedy.py:18-19](), [sktime/split/testplustrain.py:13-14](), [sktime/split/sameloc.py:16-17](), [sktime/split/temporal_train_test_split.py:19-140]()

## Common Splitter Utilities

| Utility | Purpose | File Path |
| :--- | :--- | :--- |
| `temporal_train_test_split` | Standard utility for single temporal splits of `y` and `X`. | [sktime/split/temporal_train_test_split.py:19-26]() |
| `SameLocSplitter` | Ensures two different datasets (e.g., `y` and `X`) are split at identical time locations. | [sktime/split/sameloc.py:16-23]() |
| `_coerce_to_index` | Internal helper to extract `pd.Index` from various sktime-compatible containers. | [sktime/split/base/_base_splitter.py:465-470]() |
| `_split_vectorized` | Handles broadcasting a splitter across multiple instances in Panel/Hierarchical data. | [sktime/split/base/_base_splitter.py:330-340]() |

**Sources:** [sktime/split/temporal_train_test_split.py:19-140](), [sktime/split/sameloc.py:16-23](), [sktime/split/base/_base_splitter.py:330-470]()

---

# Page: Splitter Implementations

# Splitter Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_reference/split.rst](docs/source/api_reference/split.rst)
- [sktime/split/__init__.py](sktime/split/__init__.py)
- [sktime/split/base/_base_splitter.py](sktime/split/base/_base_splitter.py)
- [sktime/split/base/_base_windowsplitter.py](sktime/split/base/_base_windowsplitter.py)
- [sktime/split/base/_common.py](sktime/split/base/_common.py)
- [sktime/split/compose/__init__.py](sktime/split/compose/__init__.py)
- [sktime/split/compose/_repeat.py](sktime/split/compose/_repeat.py)
- [sktime/split/compose/_sync_to_longest.py](sktime/split/compose/_sync_to_longest.py)
- [sktime/split/cutoff.py](sktime/split/cutoff.py)
- [sktime/split/expandingcutoff.py](sktime/split/expandingcutoff.py)
- [sktime/split/expandinggreedy.py](sktime/split/expandinggreedy.py)
- [sktime/split/expandingwindow.py](sktime/split/expandingwindow.py)
- [sktime/split/fh.py](sktime/split/fh.py)
- [sktime/split/instance.py](sktime/split/instance.py)
- [sktime/split/sameloc.py](sktime/split/sameloc.py)
- [sktime/split/singlewindow.py](sktime/split/singlewindow.py)
- [sktime/split/slidinggreedy.py](sktime/split/slidinggreedy.py)
- [sktime/split/slidingwindow.py](sktime/split/slidingwindow.py)
- [sktime/split/temporal_train_test_split.py](sktime/split/temporal_train_test_split.py)
- [sktime/split/testplustrain.py](sktime/split/testplustrain.py)
- [sktime/split/tests/test_expandingcutoff.py](sktime/split/tests/test_expandingcutoff.py)
- [sktime/split/tests/test_fh.py](sktime/split/tests/test_fh.py)
- [sktime/split/tests/test_slidinggreedy.py](sktime/split/tests/test_slidinggreedy.py)
- [sktime/split/tests/test_sync_to_longest.py](sktime/split/tests/test_sync_to_longest.py)
- [sktime/split/tests/test_testplustrain.py](sktime/split/tests/test_testplustrain.py)

</details>



This page documents the concrete splitter implementations in `sktime`. Splitters are responsible for generating training and testing indices for temporal cross-validation, adhering to the `BaseSplitter` interface.

## Overview of Splitter Classes

`sktime` provides a variety of splitters to handle different temporal validation strategies, ranging from simple single-window splits to complex hierarchical greedy strategies.

| Class | Primary Purpose | Key Parameters |
| :--- | :--- | :--- |
| `SlidingWindowSplitter` | Constant window size that moves forward. | `window_length`, `fh`, `step_length` |
| `ExpandingWindowSplitter` | Training window starts at origin and grows. | `fh`, `step_length`, `initial_window` |
| `SingleWindowSplitter` | Single split at a specific point in time. | `fh`, `window_length` |
| `CutoffSplitter` | Splits at user-defined manual cutoff points. | `cutoffs`, `fh`, `window_length` |
| `ExpandingCutoffSplitter` | Combination of expanding window and manual start. | `cutoff`, `fh`, `step_length` |
| `ExpandingGreedySplitter` | Cuts test folds off the end of the series. | `test_size`, `folds`, `step_length` |
| `SlidingGreedySplitter` | Sliding window with fixed test sizes from the end. | `train_size`, `test_size`, `folds` |
| `InstanceSplitter` | Applies an `sklearn` splitter to instances. | `cv` (sklearn splitter) |
| `SameLocSplitter` | Ensures all instances share the same loc indices. | `splitter` (inner splitter) |
| `TestPlusTrainSplitter` | Modifies a splitter to include train set in test set. | `cv` (inner splitter) |
| `ForecastingHorizonSplitter` | Single split based on a forecasting horizon. | `fh` |
| `TemporalTrainTestSplitter` | Single train/test split based on sizes. | `test_size`, `train_size`, `anchor` |

### Splitter Logic Flow

The following diagram illustrates how concrete splitters interact with the data and the base class logic.

**Splitter Execution and Data Flow**
```mermaid
graph TD
    A["User Call: splitter.split(y)"] --> B["BaseSplitter.split(y)"]
    B --> C["_coerce_to_index(y)"]
    C --> D{{"Is y MultiIndex and split_hierarchical tag is False?"}}
    D -- Yes --> E["_split_vectorized(y_index)"]
    D -- No --> F["Concrete._split(y_index)"]
    E --> G["Yield (train_iloc, test_iloc)"]
    F --> G
    
    subgraph "Concrete Logic Examples"
    F -.-> SW["SlidingWindowSplitter: Fixed size window moves by step_length"]
    F -.-> EG["ExpandingGreedySplitter: Reverse indexing from end of series"]
    F -.-> CO["CutoffSplitter: Uses provided explicit cutoff list"]
    F -.-> FH["ForecastingHorizonSplitter: Uses fh to define test set"]
    end
```
Sources: [sktime/split/base/_base_splitter.py:111-139](), [sktime/split/expandinggreedy.py:87-110](), [sktime/split/cutoff.py:170-185](), [sktime/split/fh.py:71-92]()

---

## Window-Based Splitters

### SlidingWindowSplitter
The `SlidingWindowSplitter` uses a fixed-size window that "slides" forward in time. It is defined by a `window_length` and a `step_length`. If `start_with_window` is `True`, the first training window will be of size `initial_window` if specified, otherwise `window_length` [sktime/split/slidingwindow.py:95-109](). The test window is determined by the `fh` relative to the end of the training window [sktime/split/slidingwindow.py:30-38]().

Sources: [sktime/split/slidingwindow.py:15-110]()

### ExpandingWindowSplitter
The `ExpandingWindowSplitter` fixes the start of the training window at the beginning of the series and expands the end of the window forward by `step_length` in each iteration. The training window grows with each split.

Sources: [sktime/split/expandingwindow.py]()

### SingleWindowSplitter
The `SingleWindowSplitter` generates exactly one split. It is effectively a `SlidingWindowSplitter` with logic restricted to a single fold, often used for simple train-test splits where the window length and forecast horizon are fixed. It takes `window_length` to define the training window and `fh` for the test window [sktime/split/singlewindow.py:20-22]().

Sources: [sktime/split/singlewindow.py:15-100]()

---

## Greedy Splitters

Greedy splitters are designed to prioritize the end of the time series, often working backwards to ensure the most recent data is included in test folds.

### ExpandingGreedySplitter
This splitter defines a `test_size` and a number of `folds`. It calculates indices starting from the end of the series. If the data contains multiple instances, `test_size` is applied per instance [sktime/split/expandinggreedy.py:21-32]().

*   **Implementation**: It uses a `reverse_idx` (calculated as `groups.transform("size") - groups.cumcount() - 1` for MultiIndex) to identify steps relative to the end [sktime/split/expandinggreedy.py:91-95]().
*   **Hierarchical Support**: It sets the tag `split_hierarchical: True` [sktime/split/expandinggreedy.py:64]().

Sources: [sktime/split/expandinggreedy.py:19-163]()

### SlidingGreedySplitter
Combines sliding window logic with greedy end-of-series prioritization. It takes both `train_size` and `test_size`. If no `step_length` is provided, it defaults to `test_size`, making test sets adjacent and disjoint [sktime/split/slidinggreedy.py:19-30]().

Sources: [sktime/split/slidinggreedy.py]()

---

## Cutoff-Based Splitters

### CutoffSplitter
The `CutoffSplitter` requires an explicit list of `cutoffs`. For each cutoff, it generates a training window (determined by `window_length`) and a test window (determined by `fh`) [sktime/split/cutoff.py:130-137](). It performs checks to ensure `cutoffs`, `fh`, and `window_length` are compatible with the input series `y` [sktime/split/cutoff.py:170-178]().

Sources: [sktime/split/cutoff.py:103-186]()

### ExpandingCutoffSplitter
The `ExpandingCutoffSplitter` combines manual cutoff initialization with expanding window logic. It starts at a specific `cutoff` point and expands the training set incrementally until the end of the series is reached [sktime/split/expandingcutoff.py:38-49]().

*   **Logic**: In `get_cutoffs`, it finds the first cutoff index and then appends further cutoffs by adding `step_length` until the end of the series is reached [sktime/split/expandingcutoff.py:186-193]().

Sources: [sktime/split/expandingcutoff.py:37-229]()

---

## Specialized Splitters

### ForecastingHorizonSplitter
This splitter creates a single train/test split based on a provided `ForecastingHorizon` (`fh`). It handles both relative and absolute forecasting horizons. The training set consists of all time points strictly before the first point in `fh`, and the test set consists of the points defined by `fh` [sktime/split/fh.py:20-36]().

Sources: [sktime/split/fh.py:12-112]()

### TemporalTrainTestSplitter
The `TemporalTrainTestSplitter` creates a single train/test split based on `test_size` and `train_size` parameters, which can be fractions or absolute numbers of indices. The split is based on contiguous blocks of `iloc` positions. It supports an `anchor` parameter ("start" or "end") to determine how the split is positioned if `train_size` and `test_size` do not cover the entire series [sktime/split/temporal_train_test_split.py:143-164](). The utility function `temporal_train_test_split` uses this splitter internally [sktime/split/temporal_train_test_split.py:123-125]().

Sources: [sktime/split/temporal_train_test_split.py:143-307]()

### InstanceSplitter
The `InstanceSplitter` adapts standard `scikit-learn` splitters (like `KFold` or `ShuffleSplit`) to work on the instance level of a Panel or Hierarchical time series. It identifies unique instances using `y.droplevel(-1).unique()` and applies the sklearn splitter to these instances [sktime/split/instance.py:59-65]().

Sources: [sktime/split/instance.py]()

### SameLocSplitter
The `SameLocSplitter` replicates `loc` indices from another splitter (`cv`) applied to a `y_template` series. This is useful for ensuring consistent `loc`-based indexing across multiple time series, especially when dealing with Panel or Hierarchical data where the exact time points need to be preserved across splits [sktime/split/sameloc.py:19-35](). It delegates `_split_loc` directly to the wrapped `cv` splitter [sktime/split/sameloc.py:118]().

Sources: [sktime/split/sameloc.py:16-191]()

### TestPlusTrainSplitter
The `TestPlusTrainSplitter` is a composition splitter that modifies an inner splitter (`cv`). For each split generated by `cv`, the `TestPlusTrainSplitter`'s train set is identical to `cv`'s train set, but its test set is the union of `cv`'s train and test sets [sktime/split/testplustrain.py:16-22](). This can be useful for scenarios where the model needs to be evaluated on data it has already seen, in addition to unseen data.

Sources: [sktime/split/testplustrain.py:16-174]()

## Composition Splitters

The `sktime.split.compose` module provides splitters that combine or modify the behavior of other splitters.

### SyncToLongest
This splitter is used to synchronize splits across multiple series, particularly in hierarchical or panel data. It ensures that all series are split according to the longest series' split points.

Sources: [sktime/split/compose/_sync_to_longest.py]()

### Repeat
The `Repeat` splitter repeats an inner splitter `n` times. This is useful for generating multiple sets of splits for robust evaluation, such as in repeated cross-validation.

Sources: [sktime/split/compose/_repeat.py]()

## Mapping Logic to Entities

This diagram bridges the conceptual "Splitting Strategy" to the specific classes and utility functions used in the implementation.

**Splitting Strategy to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
    Direction["End-of-series Priority"]
    Manual["Manual Time Points"]
    External["Sklearn Compatibility"]
    SingleSplit["Single Train/Test Split"]
    Composition["Combine/Modify Splitters"]
    end

    subgraph "Code Entity Space"
    Direction --> EGS["ExpandingGreedySplitter (sktime/split/expandinggreedy.py)"]
    Direction --> SGS["SlidingGreedySplitter (sktime/split/slidinggreedy.py)"]
    Manual --> CS["CutoffSplitter (sktime/split/cutoff.py)"]
    Manual --> ECS["ExpandingCutoffSplitter (sktime/split/expandingcutoff.py)"]
    External --> IS["InstanceSplitter (sktime/split/instance.py)"]
    SingleSplit --> FH["ForecastingHorizonSplitter (sktime/split/fh.py)"]
    SingleSplit --> TTS["TemporalTrainTestSplitter (sktime/split/temporal_train_test_split.py)"]
    Composition --> TPT["TestPlusTrainSplitter (sktime/split/testplustrain.py)"]
    Composition --> SL["SameLocSplitter (sktime/split/sameloc.py)"]
    Composition --> STL["SyncToLongest (sktime/split/compose/_sync_to_longest.py)"]
    Composition --> R["Repeat (sktime/split/compose/_repeat.py)"]
    end
    
    IS -- uses --> AS["apply_split() (sktime/utils/multiindex.py)"]
```
Sources: [sktime/split/instance.py:16-19](), [sktime/split/expandinggreedy.py:7-9](), [sktime/split/expandingcutoff.py:7-9](), [sktime/split/fh.py:7-9](), [sktime/split/temporal_train_test_split.py:7-8](), [sktime/split/testplustrain.py:7-8](), [sktime/split/sameloc.py:7-9](), [sktime/split/compose/_sync_to_longest.py](), [sktime/split/compose/_repeat.py]()

## Multi-Index Utilities for Splitters

Splitters frequently rely on `sktime/utils/multiindex.py` to handle Panel and Hierarchical data:

1.  **`apply_split(y, iloc_ix)`**: Applies `iloc` indices to the first level (instance level) of a MultiIndex. This is heavily used by `InstanceSplitter` to convert instance-level splits back into global indices [sktime/utils/multiindex.py:89-129]().
2.  **`is_hierarchical(multiindex)`**: Validates if a MultiIndex is strictly hierarchical, ensuring child values correspond to exactly one parent [sktime/utils/multiindex.py:170-210]().
3.  **`flatten_multiindex(idx)`**: Converts a MultiIndex into a flat index by joining levels with `__`, often used for formatting output labels [sktime/utils/multiindex.py:27-39]().

Sources: [sktime/utils/multiindex.py:27-210](), [sktime/split/instance.py:66-67]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/website_docs_release.yml](.github/workflows/website_docs_release.yml)
- [docs/source/developer_guide.rst](docs/source/developer_guide.rst)
- [docs/source/developer_guide/coding_standards.rst](docs/source/developer_guide/coding_standards.rst)
- [docs/source/developer_guide/continuous_integration.rst](docs/source/developer_guide/continuous_integration.rst)
- [docs/source/developer_guide/dependencies.rst](docs/source/developer_guide/dependencies.rst)
- [docs/source/developer_guide/git_workflow.rst](docs/source/developer_guide/git_workflow.rst)
- [docs/source/developer_guide/release.rst](docs/source/developer_guide/release.rst)
- [docs/source/events/gsoc_2022.md](docs/source/events/gsoc_2022.md)
- [docs/source/get_involved/code_of_conduct.rst](docs/source/get_involved/code_of_conduct.rst)
- [docs/source/get_involved/contributing.rst](docs/source/get_involved/contributing.rst)
- [docs/source/get_involved/governance.rst](docs/source/get_involved/governance.rst)
- [docs/source/get_involved/meetups.rst](docs/source/get_involved/meetups.rst)
- [docs/source/get_involved/mentoring.rst](docs/source/get_involved/mentoring.rst)
- [sktime/alignment/dtw_python.py](sktime/alignment/dtw_python.py)

</details>



This guide provides technical information for contributors developing sktime's core codebase. It covers development environment setup, testing infrastructure, code quality standards, and the contribution workflow.

For detailed procedures, see the following child pages:
- [Contributing](#11.1) — Detailed contribution process, code standards, and community governance.
- [CI/CD Pipeline](#11.2) — GitHub Actions workflows, matrix testing, and release automation.
- [Documentation System](#11.3) — Sphinx setup, theme, and automated estimator overview generation.
- [Extension Templates](#11.4) — Technical requirements and templates for creating new estimators.

## Development Environment Setup

### Installation for Development

sktime uses a `dev` dependency set that includes all tools needed for local development. Contributors should install the package in "editable" mode:

```bash
pip install -e ".[dev]"
```

The `dev` dependency set is defined in `pyproject.toml` and includes tools like `pre-commit`, `pytest`, and `ruff` [pyproject.toml:211-220](). For contributors on Unix-based systems, a `Makefile` is provided to simplify common tasks [Makefile:1-111]().

**Key Makefile Commands:**
- `make install`: Installs sktime in editable mode [Makefile:23-24]().
- `make test`: Runs unit tests using `pytest` [Makefile:26-31]().
- `make lint`: Clean and check code quality (via pre-commit/ruff).
- `make docs`: Builds the documentation locally [Makefile:101-102]().

**Sources:** [pyproject.toml:211-220](), [Makefile:1-111](), [docs/source/developer_guide/continuous_integration.rst:49-55]()

## Contribution Workflow

The sktime project follows a fork-and-PR model on GitHub. 

### Git Workflow Diagram

```mermaid
graph TB
    "User_Fork[Fork: user/sktime]" -- "git clone" --> "Local_Repo[Local Repository]"
    "Local_Repo" -- "git checkout -b feature" --> "Branch[Feature Branch]"
    
    subgraph "Local Iteration"
        "Edit[Edit Code]" --> "Lint[pre-commit/ruff]"
        "Lint" --> "Test[pytest locally]"
    end
    
    "Branch" --> "Edit"
    "Test" -- "git push" --> "User_Fork"
    "User_Fork" -- "Pull Request" --> "Main_Repo[Upstream: sktime/sktime]"
    
    subgraph "Verification"
        "GHA[GitHub Actions CI]" --> "Review[Code Review]"
    end
    
    "Main_Repo" --> "GHA"
    "Review" -- "Merge" --> "Main_Repo"
```

**Sources:** [docs/source/developer_guide/git_workflow.rst:6-132](), [docs/source/get_involved/contributing.rst:1-149]()

### Community Roles
sktime is a consensus-based project with defined roles:
- **Contributors**: Anyone who contributes in concrete ways, not limited to code [docs/source/get_involved/governance.rst:78-85]().
- **Algorithm Maintainers**: Contributors who have contributed an algorithm (estimator class) and have voting rights regarding their specific algorithm [docs/source/get_involved/governance.rst:92-135]().
- **Core Developers**: Members with direct write access, issue/PR management, and voting rights [docs/source/get_involved/governance.rst:63-65]().
- **CoC Committee Members**: Responsible for Code of Conduct maintenance, investigation, and enforcement [docs/source/get_involved/governance.rst:66-68]().
- **CC Members (Community Council)**: Handle conflict resolution, technical leadership, and project management [docs/source/get_involved/governance.rst:69-71]().

For details on roles, rights, responsibilities, and appointment processes, see the [Governance documentation](docs/source/get_involved/governance.rst) [docs/source/get_involved/governance.rst:44-75](). The project also has a [Code of Conduct](docs/source/get_involved/code_of_conduct.rst) that all participants are expected to follow [docs/source/get_involved/code_of_conduct.rst:1-134]().

**Sources:** [docs/source/get_involved/governance.rst:44-75](), [docs/source/get_involved/governance.rst:78-85](), [docs/source/get_involved/governance.rst:92-135](), [docs/source/get_involved/code_of_conduct.rst:1-134]()

## Testing Framework

### Test Architecture

sktime uses `pytest` for its testing infrastructure. The framework is designed to automatically test all estimators against a suite of "contract" tests to ensure API compliance.

```mermaid
graph TD
    "Pytest[pytest]" --> "TestAllEstimators[sktime/tests/test_all_estimators.py]"
    "TestAllEstimators" --> "BaseFixtureGenerator[sktime.utils._testing.test_fixtures.BaseFixtureGenerator]"
    "BaseFixtureGenerator" --> "EstimatorChecks[sktime.utils._testing.estimator_checks.check_estimator]"
    
    subgraph "Logic Discovery"
        "BaseFixtureGenerator" -- "calls" --> "AllEstimators[sktime.registry.all_estimators]"
        "BaseFixtureGenerator" -- "retrieves" --> "GetTestParams[sktime.utils._testing.test_params.get_test_params]"
    end
    
    subgraph "Validation"
        "EstimatorChecks" -- "checks" --> "FitPredictContract[fit/predict contract]"
        "EstimatorChecks" -- "validates" --> "Tags[tag metadata]"
        "EstimatorChecks" -- "verifies" --> "SoftDependencies[Soft Dependencies]"
    end
```

**Key Testing Utilities:**
- `check_estimator`: A utility to run all contract tests on a specific estimator instance or class [docs/source/developer_guide/continuous_integration.rst:96-101]().
- `test_all_estimators`: The primary entry point for the automated test suite [sktime/tests/test_all_estimators.py:1-221]().
- Doctests: Examples embedded in docstrings are also run as part of the test suite [docs/source/developer_guide/continuous_integration.rst:126-149]().

**Sources:** [sktime/tests/test_all_estimators.py:1-221](), [docs/source/developer_guide/continuous_integration.rst:105-119](), [sktime/utils/_testing/estimator_checks.py:22-69](), [docs/source/developer_guide/continuous_integration.rst:126-149]()

## Code Quality and Dependencies

### Linting and Formatting
sktime enforces strict coding standards via `ruff` and `pre-commit` [pyproject.toml:370-399](). 
- **Pre-commit Hooks**: Automated checks for whitespace, YAML validity, and large files, configured in `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-39]().
- **Ruff**: Handles linting (rules like `F`, `E`, `W`, `I`, `D`) and formatting, with configurations in `pyproject.toml` [pyproject.toml:379-399]().
- **Numpydoc**: Enforces the NumPy docstring standard [docs/source/developer_guide/coding_standards.rst:26-26]().

For local setup, `pre-commit` can be installed via `pip install -e .[dev]` and then activated with `pre-commit install` in the repository root [docs/source/developer_guide/coding_standards.rst:69-79]().

**Sources:** [docs/source/developer_guide/dependencies.rst:1-123](), [pyproject.toml:370-399](), [.pre-commit-config.yaml:1-39](), [docs/source/developer_guide/coding_standards.rst:26-26](), [docs/source/developer_guide/coding_standards.rst:69-79]()

### Soft Dependency Management
sktime aims to keep core dependencies minimal. External libraries (e.g., `pmdarima`, `prophet`) are treated as **soft dependencies** [docs/source/developer_guide/dependencies.rst:12-18]().
- Soft dependencies should generally be imported inside methods (like `_fit`) rather than at the module level to ensure they are only loaded when needed [docs/source/developer_guide/dependencies.rst:38-42]().
- Estimators using soft dependencies must populate the `python_dependencies` tag with PEP 440 compliant specifiers [docs/source/developer_guide/dependencies.rst:48-50]().
- The `tests:vm` tag should be set to `True` for estimators with soft dependencies to ensure they are tested in an environment with all dependencies installed [docs/source/developer_guide/dependencies.rst:53-55]().
- When module-level access is unavoidable, the `_safe_import` utility can be used, which returns a mock object if the dependency is not present [docs/source/developer_guide/dependencies.rst:94-113](). The `_check_soft_dependencies` utility can also be used for conditional checks [sktime/alignment/dtw_python.py:138-145]().

**Sources:** [docs/source/developer_guide/dependencies.rst:1-123](), [pyproject.toml:370-399](), [.pre-commit-config.yaml:1-39](), [sktime/alignment/dtw_python.py:138-145]()

## Extending sktime

To add a new learning task or estimator, developers must follow the interface contracts defined in base classes.

| Task | Base Class | Key Methods to Implement |
|------|------------|--------------------------|
| Forecasting | `BaseForecaster` | `_fit`, `_predict` |
| Classification | `BaseClassifier` | `_fit`, `_predict`, `_predict_proba` |
| Transformation | `BaseTransformer` | `_fit`, `_transform` |
| Alignment | `BaseAligner` | `_fit`, `_get_alignment` |

For a step-by-step guide on implementing these, see [Extension Templates](#11.4).

**Sources:** [sktime/alignment/dtw_python.py:15-107](), [sktime/utils/_testing/estimator_checks.py:22-69]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/doc_improvement.md](.github/ISSUE_TEMPLATE/doc_improvement.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/website_docs_release.yml](.github/workflows/website_docs_release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)
- [docs/source/developer_guide.rst](docs/source/developer_guide.rst)
- [docs/source/developer_guide/coding_standards.rst](docs/source/developer_guide/coding_standards.rst)
- [docs/source/developer_guide/continuous_integration.rst](docs/source/developer_guide/continuous_integration.rst)
- [docs/source/developer_guide/dependencies.rst](docs/source/developer_guide/dependencies.rst)
- [docs/source/developer_guide/deprecation.rst](docs/source/developer_guide/deprecation.rst)
- [docs/source/developer_guide/git_workflow.rst](docs/source/developer_guide/git_workflow.rst)
- [docs/source/developer_guide/release.rst](docs/source/developer_guide/release.rst)
- [docs/source/events/gsoc_2022.md](docs/source/events/gsoc_2022.md)
- [docs/source/get_involved/code_of_conduct.rst](docs/source/get_involved/code_of_conduct.rst)
- [docs/source/get_involved/contributing.rst](docs/source/get_involved/contributing.rst)
- [docs/source/get_involved/governance.rst](docs/source/get_involved/governance.rst)
- [docs/source/get_involved/meetups.rst](docs/source/get_involved/meetups.rst)
- [docs/source/get_involved/mentoring.rst](docs/source/get_involved/mentoring.rst)
- [docs/source/user_guide/introduction.rst](docs/source/user_guide/introduction.rst)
- [sktime/alignment/dtw_python.py](sktime/alignment/dtw_python.py)
- [sktime/benchmarking/tests/__init__.py](sktime/benchmarking/tests/__init__.py)
- [sktime/clustering/tests/metrics/test_dba.py](sktime/clustering/tests/metrics/test_dba.py)
- [sktime/clustering/tests/metrics/test_medoids.py](sktime/clustering/tests/metrics/test_medoids.py)
- [sktime/datatypes/_series/_mtypes.py](sktime/datatypes/_series/_mtypes.py)
- [sktime/dists_kernels/__init__.py](sktime/dists_kernels/__init__.py)
- [sktime/dists_kernels/compose_tab_to_panel.py](sktime/dists_kernels/compose_tab_to_panel.py)
- [sktime/dists_kernels/scipy_dist.py](sktime/dists_kernels/scipy_dist.py)
- [sktime/dists_kernels/tests/__init__.py](sktime/dists_kernels/tests/__init__.py)
- [sktime/dists_kernels/tests/test_compose_tab_to_panel.py](sktime/dists_kernels/tests/test_compose_tab_to_panel.py)
- [sktime/dists_kernels/tests/test_scipy_dist.py](sktime/dists_kernels/tests/test_scipy_dist.py)
- [sktime/tests/__init__.py](sktime/tests/__init__.py)

</details>



## Purpose and Scope

This document explains how to contribute to sktime, including setting up your development environment, following code standards, submitting pull requests, and understanding the community governance structure. sktime is a consensus-based community project that actively supports new and underrepresented contributors [docs/source/get_involved/governance.rst:6-12]().

---

## Community Governance and Roles

sktime operates under a consensus-based governance model with clearly defined roles and responsibilities [docs/source/get_involved/governance.rst:9-11]().

### Governance Structure

```mermaid
graph TB
    subgraph "Decision Making"
        CC["Community Council (CC)<br/>Conflict resolution & Leadership"]
        CCO["CC Observers<br/>Input on CC decisions"]
        CORE["Core Developers<br/>Write access & Management"]
    end
    
    subgraph "Algorithm Maintenance"
        MAINTAINERS["Algorithm Maintainers<br/>Voting rights for specific code"]
        ESTIMATORS["Estimator Classes<br/>'maintainers' tag"]
    end
    
    subgraph "Code of Conduct"
        COC["CoC Committee<br/>Investigation & Enforcement"]
    end
    
    CC --> CORE
    CC --> COC
    CORE --> MAINTAINERS
    ESTIMATORS --> MAINTAINERS
```

**Sources:** [docs/source/get_involved/governance.rst:44-75](), [docs/source/get_involved/governance.rst:92-136]()

### Key Roles

| Role | Rights/Responsibilities | Appointment Process |
|------|-------------------------|---------------------|
| **Contributors** | Concrete contributions (code, docs, etc.) | Any concrete contribution [docs/source/get_involved/governance.rst:78-84]() |
| **Algorithm Maintainers** | Veto/voting rights on specific estimator code | Auto-appointed upon contribution [docs/source/get_involved/governance.rst:92-106]() |
| **Core Developers** | Write access, PR management, veto rights | 2/3 majority vote by existing Core Devs [docs/source/get_involved/governance.rst:63-65]() |
| **CoC Committee** | Investigation and enforcement of CoC | 2/3 Core Dev majority + simple CoC majority [docs/source/get_involved/governance.rst:66-68]() |
| **Community Council** | Strategic leadership, conflict resolution | 2/3 Core Dev majority + simple CC majority [docs/source/get_involved/governance.rst:69-71]() |

**Sources:** [docs/source/get_involved/governance.rst:51-75]()

---

## Development Environment Setup

### Installation for Development

Local testing and development require an editable installation with developer dependencies [docs/source/developer_guide/continuous_integration.rst:39-44]().

```mermaid
graph LR
    FORK["Fork Repository"] --> CLONE["Clone Fork"]
    CLONE --> INSTALL["Editable Install<br/>pip install -e '.[dev]'"]
    INSTALL --> PRECOMMIT["Setup pre-commit<br/>pre-commit install"]
    PRECOMMIT --> READY["Ready to Develop"]
    
    subgraph "Dependency Types [docs/source/developer_guide/dependencies.rst:9-18]"
        CORE["Core: Always installed<br/>(e.g., pandas)"]
        SOFT["Soft: Module-specific<br/>(e.g., pmdarima)"]
        DEV["Developer: For contributors<br/>(e.g., pytest)"]
    end
```

**Installation Steps:**
1. **Fork and Clone:** Use the GitHub UI to fork, then clone locally [docs/source/developer_guide/git_workflow.rst:37-51]().
2. **Link Upstream:** `git remote add upstream https://github.com/sktime/sktime.git` [docs/source/developer_guide/git_workflow.rst:58-61]().
3. **Install Dependencies:** `pip install -e ".[dev]"` installs tools like `pytest` and `pre-commit` [docs/source/developer_guide/continuous_integration.rst:49-51]().
4. **Initialize Hooks:** `pre-commit install` ensures code quality checks run before every commit [docs/source/developer_guide/continuous_integration.rst:83-88]().

**Sources:** [docs/source/developer_guide/git_workflow.rst:34-72](), [docs/source/developer_guide/continuous_integration.rst:36-91](), [docs/source/developer_guide/dependencies.rst:9-18]()

---

## Contribution Workflow

### Pull Request (PR) Workflow

sktime follows a standard feature-branch workflow. Contributors should never work directly on the `main` branch [docs/source/developer_guide/git_workflow.rst:104-106]().

```mermaid
graph TB
    SYNC["Sync with Upstream<br/>git fetch upstream<br/>git checkout main<br/>git merge upstream/main"]
    BRANCH["Create Branch<br/>git checkout -b feature"]
    CODE["Develop & Commit<br/>git add <files><br/>git commit"]
    TEST["Local Testing<br/>check_estimator / pytest"]
    PUSH["Push to Origin<br/>git push --set-upstream origin my-feature-branch"]
    PR["Open Pull Request<br/>Follow Template"]
    
    subgraph "PR Requirements [.github/PULL_REQUEST_TEMPLATE.md]"
        CHECKLIST["- Title tag (ENH, BUG, etc.)<br/>- Add to CONTRIBUTORS.md<br/>- API reference update<br/>- Usage examples"]
    end
    
    SYNC --> BRANCH
    BRANCH --> CODE
    CODE --> TEST
    TEST --> PUSH
    PUSH --> PR
    PR --> CHECKLIST
```

**PR Guidelines:**
- **Titles:** Must start with `[ENH]`, `[MNT]`, `[DOC]`, or `[BUG]` [.github/PULL_REQUEST_TEMPLATE.md:58]().
- **Drafts:** Open PRs early as drafts for feedback [docs/source/developer_guide/git_workflow.rst:130-136]().
- **Merge, Don't Rebase:** Use `git merge main` to update your branch; `rebase` is strongly discouraged as it rewrites history [docs/source/developer_guide/git_workflow.rst:168-171]().

**Sources:** [docs/source/developer_guide/git_workflow.rst:84-173](), [.github/PULL_REQUEST_TEMPLATE.md:47-65]()

---

## Code and Quality Standards

### Soft Dependency Management
sktime aims to minimize core dependencies. Most external libraries are "soft" dependencies [docs/source/developer_guide/dependencies.rst:21-22]().

- **Isolation:** Soft dependencies must be imported inside methods (e.g., `_fit`, `_predict`) or `__post_init__`, never at module root [docs/source/developer_guide/dependencies.rst:40-47]().
- **Tags:** Estimators using soft dependencies must set the `python_dependencies` tag [docs/source/developer_guide/dependencies.rst:48-50]().
- **Safe Imports:** If a module-level import is unavoidable (e.g., for inheritance), use the `_safe_import` utility [docs/source/developer_guide/dependencies.rst:93-105]().

**Example of tag usage:**
```python
_tags = {
    "python_dependencies": "dtw-python",
    "tests:vm": True,
}
```
[sktime/alignment/dtw_python.py:91-107]()

**Sources:** [docs/source/developer_guide/dependencies.rst:23-122](), [sktime/alignment/dtw_python.py:91-107]()

### Code Quality (Linting)
sktime uses `pre-commit` to enforce standards. This includes `ruff` for formatting and linting [docs/source/developer_guide/continuous_integration.rst:79-89]().

---

## Testing Framework

### Local Testing Options
1. **check_estimator:** Use this for localized testing of a single estimator [docs/source/developer_guide/continuous_integration.rst:96-101]().
2. **pytest:** Run the full suite or specific files [docs/source/developer_guide/continuous_integration.rst:105-119]().
3. **Docker:** Execute tests in a containerized environment using `make dockertest` [docs/source/developer_guide/continuous_integration.rst:160-183]().

### Doctests
Docstring examples are tested via `pytest`. For a single estimator, use `check_estimator` with the `test_doctest_examples` name [docs/source/developer_guide/continuous_integration.rst:127-135]().

**Sources:** [docs/source/developer_guide/continuous_integration.rst:93-156]()

---

## Deprecation Policy

sktime follows semantic versioning (`<major>.<minor>.<patch>`) and aims for stability. Breaking changes to public interfaces are always accompanied by deprecation warnings for at least one full MINOR release cycle [docs/source/developer_guide/deprecation.rst:49-59]().

```mermaid
graph TD
    A[Developer proposes change/removal of X] --> B{Current version v0.9.3};
    B --> C[Introduce DeprecationWarning for X<br/>Target removal in v0.11.0];
    C --> D[Create PR with warning & TODO comments<br/>e.g., `TODO: remove in v0.11.0`];
    D --> E{PR merged before v0.10.0?};
    E -- Yes --> F[v0.10.0 released with warning];
    E -- No (merged after v0.10.0) --> G[Update warning: Target removal in v0.12.0];
    F --> H[v0.11.0 released (warning still active)];
    G --> H;
    H --> I[Release Manager prepares PR to remove X];
    I --> J[v0.12.0 released: X removed];
```

**Deprecation Process:**
- **Developer Actions:**
    - Raise `DeprecationWarning` (or `FutureWarning`) with clear instructions and timelines [docs/source/developer_guide/deprecation.rst:90-95]().
    - Update docstrings to reflect deprecation [docs/source/developer_guide/deprecation.rst:96-97]().
    - Add `TODO` comments in code for the release manager, detailing actions and target version [docs/source/developer_guide/deprecation.rst:98-103]().
- **Release Manager Actions:**
    - Summarize scheduled and actioned deprecations in the changelog [docs/source/developer_guide/deprecation.rst:108-111]().
    - Carry out removals based on `TODO` comments during MINOR or MAJOR releases [docs/source/developer_guide/deprecation.rst:112-116]().

**Sources:** [docs/source/developer_guide/deprecation.rst:1-135]()

---

## Code of Conduct

sktime is dedicated to a harassment-free experience. The Code of Conduct (CoC) applies to all project spaces, including GitHub and Discord [docs/source/get_involved/code_of_conduct.rst:12-17]().

- **Reporting:** Incidents can be reported to the CoC Committee or Dr. Franz Király at `sktime.toolbox@gmail.com` [docs/source/get_involved/code_of_conduct.rst:56-61]().
- **Expected Behavior:** Be respectful, use inclusive language, and respect privacy [docs/source/get_involved/code_of_conduct.rst:100-132]().

**Sources:** [docs/source/get_involved/code_of_conduct.rst:1-132](), [.github/ISSUE_TEMPLATE/config.yml:5-7]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codecov.yml](.codecov.yml)
- [.gitattributes](.gitattributes)
- [.github/actions/test-base/action.yml](.github/actions/test-base/action.yml)
- [.github/actions/test-component/action.yml](.github/actions/test-component/action.yml)
- [.github/schema/schema_contributorsrc.json](.github/schema/schema_contributorsrc.json)
- [.github/scripts/install_osx_dependencies.sh](.github/scripts/install_osx_dependencies.sh)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/contributors_checks.yml](.github/workflows/contributors_checks.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/test_all.yml](.github/workflows/test_all.yml)
- [.github/workflows/test_base.yml](.github/workflows/test_base.yml)
- [.github/workflows/test_datasets.yml](.github/workflows/test_datasets.yml)
- [.github/workflows/test_est.yml](.github/workflows/test_est.yml)
- [.github/workflows/test_est_r.yml](.github/workflows/test_est_r.yml)
- [.github/workflows/update_contributors.yml](.github/workflows/update_contributors.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [build_tools/changelog.py](build_tools/changelog.py)
- [build_tools/check_install_from_test_pypi.sh](build_tools/check_install_from_test_pypi.sh)
- [build_tools/make_release.py](build_tools/make_release.py)
- [docs/source/installation.rst](docs/source/installation.rst)
- [setup.cfg](setup.cfg)
- [sktime/datasets/data/ACSF1/ACSF1_TEST.ts](sktime/datasets/data/ACSF1/ACSF1_TEST.ts)
- [sktime/datasets/data/ACSF1/ACSF1_TRAIN.ts](sktime/datasets/data/ACSF1/ACSF1_TRAIN.ts)
- [sktime/datasets/data/UnitTest/UnitTest_Tsf_Loader.tsf](sktime/datasets/data/UnitTest/UnitTest_Tsf_Loader.tsf)
- [sktime/datasets/setup.py](sktime/datasets/setup.py)
- [sktime/forecasting/pyfable_arima.py](sktime/forecasting/pyfable_arima.py)
- [sktime/forecasting/tests/test_pyfable_arima.py](sktime/forecasting/tests/test_pyfable_arima.py)

</details>



This document describes sktime's continuous integration and continuous deployment (CI/CD) infrastructure, which automates testing, quality assurance, and package distribution. The pipeline is implemented using GitHub Actions workflows that ensure code quality, run comprehensive tests across multiple environments, and handle automated releases to PyPI.

For information about the testing framework itself, see [Testing Framework](#2.4). For details about contributing to sktime, see [Contributing](#11.1).

## Overview and Architecture

The CI/CD pipeline consists of multiple interconnected GitHub Actions workflows that handle different aspects of the development lifecycle. The system is designed with modularity and efficiency in mind, using change detection to run only necessary tests and employing the `uv` package manager for high-speed dependency resolution and caching [.github/workflows/test.yml:26-29]().

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["push to main"]
        PR["pull_request to main"]
        Release["release published"]
        Schedule["weekly/monthly schedule"]
        WorkflowDispatch["workflow_dispatch (manual)"]
    end
    
    subgraph "Entry Point Workflows"
        TestMain[".github/workflows/test.yml"]
        Wheels[".github/workflows/wheels.yml"]
        TestAll[".github/workflows/test_all.yml"]
        UpdateContributors[".github/workflows/update_contributors.yml"]
        CodeQL[".github/workflows/codeql.yml"]
        TestDatasets[".github/workflows/test_datasets.yml"]
    end
    
    subgraph "Modular Test Workflows"
        TestBase[".github/workflows/test_base.yml"]
        TestEst[".github/workflows/test_est.yml"]
        TestEstR[".github/workflows/test_est_r.yml"]
    end
    
    subgraph "Reusable Actions"
        TestComponentAction[".github/actions/test-component"]
        TestBaseAction[".github/actions/test-base"]
    end
    
    Push --> TestMain
    PR --> TestMain
    Release --> Wheels
    Schedule --> TestAll
    Schedule --> TestDatasets
    Schedule --> UpdateContributors
    Schedule --> CodeQL
    WorkflowDispatch --> TestAll
    WorkflowDispatch --> TestDatasets
    WorkflowDispatch --> UpdateContributors
    WorkflowDispatch --> CodeQL

    TestMain --> TestBase
    TestMain --> TestEst
    TestMain --> TestEstR
    TestAll --> TestComponentAction
    TestAll --> TestBaseAction
    TestBase --> TestBaseAction
```

Sources: [.github/workflows/test.yml:1-13](), [.github/workflows/wheels.yml:1-5](), [.github/workflows/test_all.yml:1-6](), [.github/workflows/test_datasets.yml:1-6](), [.github/workflows/update_contributors.yml:1-6](), [.github/workflows/codeql.yml:1-9]()

## Workflow Triggers and Entry Points

### Main Testing Workflow
The primary workflow `test.yml` is triggered on every push or pull request targeting the `main` branch [.github/workflows/test.yml:3-9](). It includes concurrency control to cancel in-progress runs when new commits are pushed to the same reference [.github/workflows/test.yml:11-13]().

### Release Pipeline
The wheels building and PyPI publishing workflow is triggered exclusively on GitHub releases [.github/workflows/wheels.yml:3-5](). It validates that the release tag matches the version defined in `pyproject.toml` before proceeding [.github/workflows/wheels.yml:19-32]().

### Scheduled Testing
Comprehensive testing runs on a schedule to detect regressions from external dependency updates:
*   **Weekly Full Test**: `test_all.yml` runs every Sunday at midnight UTC [.github/workflows/test_all.yml:3-4]().
*   **Monthly Dataset Test**: `test_datasets.yml` runs on the 1st of every month to verify internal data integrity and external download links [.github/workflows/test_datasets.yml:3-4]().
*   **Weekly CodeQL Analysis**: `codeql.yml` runs every Monday at 12:59 UTC to perform static code analysis [.github/workflows/codeql.yml:8-9]().
*   **Weekly Contributors Update**: `update_contributors.yml` runs every Saturday at midnight UTC to update the `CONTRIBUTORS.md` file [.github/workflows/update_contributors.yml:3-5]().

Sources: [.github/workflows/test.yml:1-13](), [.github/workflows/wheels.yml:1-5](), [.github/workflows/test_all.yml:1-6](), [.github/workflows/test_datasets.yml:1-6](), [.github/workflows/update_contributors.yml:1-6](), [.github/workflows/codeql.yml:1-9]()

## Code Quality Gate

All workflows begin with code quality enforcement through the `code-quality` job. This job uses `uv` to install `pre-commit` and runs it against only the files changed in the current PR/Push [.github/workflows/test.yml:36-63]().

The quality gate includes:
*   **Pre-commit Hooks**: Formatting (Ruff), YAML validation, and large file checks [.pre-commit-config.yaml:1-39]().
*   **Init File Check**: Executes `build_tools/fail_on_missing_init_files.sh` to ensure all subdirectories are valid Python packages [.github/workflows/test.yml:64-67]().

Sources: [.github/workflows/test.yml:19-68](), [.pre-commit-config.yaml:1-39]()

## Change Detection and Selective Testing

The pipeline employs sophisticated change detection to optimize test execution by running only relevant tests based on modified files.

### Logic Flow for Selective Testing

```mermaid
graph TD
    A[Pull Request / Push] --> B{Files Changed?};

    subgraph "Path-based Filtering"
        B -- "sktime/base/** or pyproject.toml" --> C[Call .github/workflows/test_base.yml];
        B -- "examples/ or sktime/ or pyproject.toml" --> D[Run Notebook Examples];
        B -- "sktime/<component>/** or pyproject.toml" --> E[Call .github/workflows/test_est.yml];
        B -- "sktime/<component>/** or pyproject.toml (R-related)" --> F[Call .github/workflows/test_est_r.yml];
    end

    subgraph "Class-level Change Detection"
        G[detect-changed-classes job] --> H{_get_all_changed_classes()};
        H -- "returns list of changed classes" --> I[test-vm job (matrix testing)];
    end

    C --> J[Run tests for base estimators];
    D --> K[Execute example notebooks];
    E --> L[Run tests for specific sktime components];
    F --> M[Run R-related estimator tests];
    I --> N[Run tests for VM-specific estimators];

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```

### Path-based Filtering
Workflows like `test_base.yml` use `dorny/paths-filter@v3` to determine if changes in specific directories (e.g., `sktime/base/**` or `pyproject.toml`) warrant running their respective jobs [.github/workflows/test_base.yml:14-20](). Similarly, `detect-notebooks-change` checks for modifications in `examples/`, `sktime/`, or `pyproject.toml` to decide if notebook examples should be run [.github/workflows/test.yml:86-94]().

### Class-level Change Detection
For estimators requiring their own Virtual Machine (VM) due to heavy dependencies or resource usage, the pipeline detects modified classes using `_get_all_changed_classes()` in `sktime.tests.test_switch` [.github/workflows/test.yml:188-198](). This function identifies classes that have been changed in the current pull request or push.

The `run_test_for_class` function (not directly shown in the provided files but part of the `sktime.tests.test_switch` module) evaluates several conditions to decide if a test should run:
1.  **Soft Dependencies**: Checks if required libraries are present.
2.  **Module Changes**: Detects if the module containing the class or its parents changed.
3.  **Framework Changes**: Forces tests if core modules like `datatypes` or `utils` are modified.
4.  **Requirement Changes**: Triggers tests if `pyproject.toml` dependencies are updated.

Sources: [sktime/tests/test_switch.py:17-158](), [.github/workflows/test.yml:154-208](), [.github/workflows/test_base.yml:14-20]()

## Testing Matrix and Environments

### Dimensions
The pipeline tests across a matrix of environments to ensure broad compatibility:
*   **Python Versions**: 3.10, 3.11, 3.12, 3.13, and experimental 3.14 [.github/workflows/test_all.yml:34-38](), [.github/workflows/test_datasets.yml:15-19]().
*   **Operating Systems**: `macos-latest`, `ubuntu-latest`, `ubuntu-22.04-arm`, and `windows-latest` [.github/workflows/test_all.yml:39-43](), [.github/workflows/test_datasets.yml:20-23]().

### Specialized Test Jobs
| Job Name | File | Purpose |
| :--- | :--- | :--- |
| `test_base` | `.github/workflows/test_all.yml` | Tests core framework functionality (BaseObject, etc.) across the matrix [.github/workflows/test_all.yml:28-55](). |
| `test_module` | `.github/workflows/test_all.yml` | Tests specific sktime components (forecasting, classification, etc.) across the matrix [.github/workflows/test_all.yml:56-93](). |
| `test-vm` | `.github/workflows/test_all.yml` | Runs tests for estimators requiring isolated environments, using a matrix of detected changed classes and Python/OS versions [.github/workflows/test_all.yml:203-240](). |
| `test_internal_data` | `.github/workflows/test_datasets.yml` | Validates built-in dataset loaders without external downloads [.github/workflows/test_datasets.yml:8-58](). |
| `test_external_data` | `.github/workflows/test_datasets.yml` | Tests dataset loaders that require external data downloads [.github/workflows/test_datasets.yml:60-104](). |
| `run-notebook-examples` | `.github/workflows/test.yml` | Executes example notebooks to ensure they run without errors [.github/workflows/test.yml:96-124](). |
| `run-blogpost-examples` | `.github/workflows/test.yml` | Executes blog post notebooks to ensure they run without errors [.github/workflows/test.yml:126-153](). |

Sources: [.github/workflows/test_all.yml:28-240](), [.github/workflows/test_datasets.yml:8-104](), [.github/workflows/test.yml:96-153]()

## Build and Deployment Pipeline

The release pipeline handles package building, validation, and distribution to PyPI.

### Build and Publish Flow

```mermaid
graph TD
    A[Release Published Trigger] --> B{check_tag job};
    B -- "Verifies tag matches pyproject.toml version" --> C[build_wheels job];
    C -- "Installs uv, build" --> D[uv build --wheel --sdist --out-dir wheelhouse];
    D -- "Uploads wheelhouse/* as artifact" --> E[upload_wheels job];
    E -- "Downloads wheels artifact" --> F[pypa/gh-action-pypi-publish];
    F --> G[Publish to PyPI];

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
```

### Wheel Production
The `build_wheels` job uses `uv` to install the `build` package and then executes `uv build --wheel --sdist --out-dir wheelhouse` to create both source distributions (`sdist`) and binary wheels [.github/workflows/wheels.yml:51-54](). These are stored as GitHub artifacts before being uploaded to PyPI [.github/workflows/wheels.yml:58-62]().

### Security and Distribution
Release publishing uses OpenID Connect (OIDC) via the `id-token: write` permission, allowing the workflow to securely authenticate with PyPI without long-lived secrets [.github/workflows/wheels.yml:69-70](). The package is distributed using the `pypa/gh-action-pypi-publish` action [.github/workflows/wheels.yml:78-82]().

Sources: [.github/workflows/wheels.yml:7-82]()

## Developer Tools

The repository includes a `Makefile` to simplify local execution of the CI tasks [.Makefile:1-13]().

| Command | Action |
| :--- | :--- |
| `make install` | Installs sktime in editable mode into the active Python environment [.Makefile:23-24](). |
| `make test` | Runs unit tests using `pytest` with default options, including `--matrixdesign True` and `--only_changed_modules True` from `setup.cfg` [.Makefile:26-31](), [setup.cfg:13-14](). |
| `make full_test` | Runs all unit tests, overriding `pytest` defaults to test all modules (`--only_changed_modules False`) [.Makefile:33-38](). |
| `make test_without_datasets` | Runs unit tests, ignoring the `sktime/datasets` module [.Makefile:40-45](). |
| `make test_check_suite` | Runs only estimator contract tests (TestAll classes) [.Makefile:47-52](). |
| `make test_softdeps` | Runs unit tests specifically to check soft dependency handling in estimators, focusing on `sktime.registry` and `sktime.utils.tests` [.Makefile:54-61](). |
| `make test_softdeps_full` | Runs all non-suite unit tests without soft dependencies or downloading datasets [.Makefile:63-69](). |
| `make test_mlflow` | Runs tests related to MLflow integration [.Makefile:71-76](). |
| `make clean` | Removes build artifacts, temporary test files, and Python cache directories [.Makefile:79-91](). |
| `make dist` | Creates Python source distribution and wheel files using `setup.py` [.Makefile:93-94](). |
| `make build` | Creates source distribution and wheel files using `python -m build` [.Makefile:96-97](). |
| `make docs` | Builds Sphinx documentation locally by calling `make html` in the `docs` directory [.Makefile:101-102](). |
| `make nb` | Cleans, sets up a virtual environment, installs dependencies, and runs example notebooks [.Makefile:104-108](). |
| `make dockertest` | Builds a Docker image and runs `make full_test` inside it, using a specified Python version [.Makefile:110-112](). |

Sources: [Makefile:1-111](), [setup.cfg:13-14]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [docs/source/_static/js/dynamic_table.js](docs/source/_static/js/dynamic_table.js)
- [docs/source/about.rst](docs/source/about.rst)
- [docs/source/about/artwork.rst](docs/source/about/artwork.rst)
- [docs/source/about/showcase.rst](docs/source/about/showcase.rst)
- [docs/source/api_reference.rst](docs/source/api_reference.rst)
- [docs/source/api_reference/data_format.rst](docs/source/api_reference/data_format.rst)
- [docs/source/api_reference/estimator_types.rst](docs/source/api_reference/estimator_types.rst)
- [docs/source/api_reference/file_specifications/model_serialization.rst](docs/source/api_reference/file_specifications/model_serialization.rst)
- [docs/source/api_reference/file_specifications/ts.rst](docs/source/api_reference/file_specifications/ts.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/contributing/enhancement_proposals.rst](docs/source/contributing/enhancement_proposals.rst)
- [docs/source/contributing/reporting_bugs.rst](docs/source/contributing/reporting_bugs.rst)
- [docs/source/contributing/reviewer_guide.rst](docs/source/contributing/reviewer_guide.rst)
- [docs/source/developer_guide/documentation.rst](docs/source/developer_guide/documentation.rst)
- [docs/source/developers.rst](docs/source/developers.rst)
- [docs/source/estimator_overview.md](docs/source/estimator_overview.md)
- [docs/source/get_involved.rst](docs/source/get_involved.rst)
- [docs/source/get_started.rst](docs/source/get_started.rst)
- [docs/source/glossary.rst](docs/source/glossary.rst)
- [docs/source/images/sktime-favicon.ico](docs/source/images/sktime-favicon.ico)
- [docs/source/images/sktime-logo-no-text.jpg](docs/source/images/sktime-logo-no-text.jpg)
- [docs/source/images/sktime-logo-text-horizontal.png](docs/source/images/sktime-logo-text-horizontal.png)
- [docs/source/images/sktime-logo.jpg](docs/source/images/sktime-logo.jpg)
- [docs/source/images/sktime-logo.png](docs/source/images/sktime-logo.png)
- [docs/source/images/sktime-logo.svg](docs/source/images/sktime-logo.svg)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/roadmap.rst](docs/source/roadmap.rst)
- [docs/source/roadmap_2021.rst](docs/source/roadmap_2021.rst)
- [docs/source/tutorials.rst](docs/source/tutorials.rst)
- [docs/source/users.rst](docs/source/users.rst)

</details>



This page documents sktime's Sphinx-based documentation system, including configuration, extensions, dynamic content generation, and the build process. For information on how to write documentation content and docstrings, see [Contributing](#11.1). For information on the CI/CD workflows that build and deploy documentation, see [CI/CD Pipeline](#11.2).

## Purpose and Scope

The documentation system serves multiple purposes:
- **API Reference**: Auto-generated documentation from docstrings.
- **User Guides**: Hand-written tutorials and examples.
- **Notebook Examples**: Executable Jupyter notebooks integrated into the site.
- **Estimator Overview**: Dynamically generated searchable table of all estimators.

The system is built on Sphinx with custom extensions and dynamic content generation hooks. Documentation is hosted on Read the Docs and built automatically for pull requests and releases.

## Documentation Build Flow

```mermaid
graph TB
    RST["RST Files<br/>(index.rst, installation.rst)"]
    MD["Markdown Files<br/>(citation.md)"]
    NOTEBOOKS["Jupyter Notebooks<br/>(examples/*.ipynb)"]
    DOCSTRINGS["Python Docstrings<br/>(estimator classes)"]
    
    CONF["conf.py<br/>Sphinx Configuration"]
    
    SPHINX["Sphinx Build System"]
    
    AUTODOC["sphinx.ext.autodoc<br/>Extract docstrings"]
    AUTOSUMMARY["sphinx.ext.autosummary<br/>Generate API pages"]
    NUMPYDOC["numpydoc<br/>Parse NumPy format"]
    NBSPHINX["nbsphinx<br/>Render notebooks"]
    MYST["myst_parser<br/>Parse Markdown"]
    LINKCODE["sphinx.ext.linkcode<br/>Link to GitHub"]
    
    HOOKS["Custom Hooks<br/>_make_estimator_overview<br/>_process_in_page_toc"]
    
    THEME["pydata_sphinx_theme<br/>HTML rendering"]
    
    HTML["HTML Output<br/>_build/html/"]
    
    RST --> SPHINX
    MD --> SPHINX
    NOTEBOOKS --> SPHINX
    DOCSTRINGS --> SPHINX
    
    CONF --> SPHINX
    
    SPHINX --> AUTODOC
    SPHINX --> AUTOSUMMARY
    SPHINX --> NUMPYDOC
    SPHINX --> NBSPHINX
    SPHINX --> MYST
    SPHINX --> LINKCODE
    
    SPHINX --> HOOKS
    HOOKS --> HTML
    
    AUTODOC --> THEME
    AUTOSUMMARY --> THEME
    NUMPYDOC --> THEME
    NBSPHINX --> THEME
    MYST --> THEME
    
    THEME --> HTML
```
Sources: [docs/source/conf.py:1-60]()

## Sphinx Configuration

### Core Settings

The main configuration file `docs/source/conf.py` defines fundamental settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `project` | "sktime" | Project name [docs/source/conf.py:26]() |
| `master_doc` | "index" | Main documentation file [docs/source/conf.py:85]() |
| `language` | "en" | Documentation language [docs/source/conf.py:92]() |
| `source_suffix` | {".rst": "restructuredtext", ".md": "markdown"} | Supported file types [docs/source/conf.py:79-82]() |
| `html_theme` | "pydata_sphinx_theme" | Theme selection [docs/source/conf.py:198]() |
| `templates_path` | ["_templates"] | Custom template location [docs/source/conf.py:75]() |

Sources: [docs/source/conf.py:24-198]()

### Version Handling

Version strings are dynamically generated and adjusted for different build contexts to ensure that links to source code and notebooks point to the correct GitHub branch:

```python
CURRENT_VERSION = f"v{sktime.__version__}"

if ON_READTHEDOCS:
    READTHEDOCS_VERSION = os.environ.get("READTHEDOCS_VERSION")
    if READTHEDOCS_VERSION == "latest":
        CURRENT_VERSION = "main"
```
Sources: [docs/source/conf.py:31-39]()

## Sphinx Extensions

### Extension Overview

The documentation system relies on several core extensions for processing Python code and rich content:

```mermaid
graph LR
    subgraph "Docstring Processing"
        AUTODOC["sphinx.ext.autodoc"]
        AUTOSUMMARY["sphinx.ext.autosummary"]
        NUMPYDOC["numpydoc"]
    end
    
    subgraph "Content Processing"
        NBSPHINX["nbsphinx"]
        MYST["myst_parser"]
        DOCTEST["sphinx.ext.doctest"]
    end
    
    subgraph "Cross-Referencing"
        INTERSPHINX["sphinx.ext.intersphinx"]
        LINKCODE["sphinx.ext.linkcode"]
        AUTOSECTIONLABEL["sphinx.ext.autosectionlabel"]
        ISSUES["sphinx_issues"]
    end
```
Sources: [docs/source/conf.py:45-59]()

### Extension Configuration

| Extension | Purpose | Key Configuration |
|-----------|---------|-------------------|
| `sphinx.ext.autodoc` | Extract API docs | `autodoc_default_options` includes members and inherited-members [docs/source/conf.py:126-130]() |
| `sphinx.ext.autosummary` | Generate API summary | `autosummary_generate = True` [docs/source/conf.py:120]() |
| `numpydoc` | Parse NumPy format | `numpydoc_show_class_members = True` [docs/source/conf.py:110]() |
| `sphinx.ext.linkcode` | Link to GitHub | Custom `linkcode_resolve()` function [docs/source/conf.py:157]() |
| `nbsphinx` | Render notebooks | Thumbnail mapping in `nbsphinx_thumbnails` [docs/source/conf.py:67-69]() |
| `myst_parser` | Parse Markdown | `myst_enable_extensions = ["colon_fence"]` [docs/source/conf.py:62]() |
| `sphinx_issues` | Link to GitHub issues | `issues_github_path = "sktime/sktime"` [docs/source/conf.py:154]() |

Sources: [docs/source/conf.py:45-154]()

### linkcode_resolve Function

The `linkcode_resolve()` function generates GitHub source links for documented objects using the `inspect` module to find source files and line ranges.

```mermaid
graph TB
    INPUT["linkcode_resolve(domain, info)"]
    CHECK{"domain == 'py'?"}
    
    FIND["find_source()"]
    INSPECT["inspect.getsourcefile(obj)<br/>inspect.getsourcelines(obj)"]
    
    CONSTRUCT["Construct GitHub URL:<br/>blob/{CURRENT_VERSION}/{filename}#L{start}-L{end}"]
    
    RETURN["Return URL"]
    
    INPUT --> CHECK
    CHECK -->|Yes| FIND
    FIND --> INSPECT
    INSPECT --> CONSTRUCT
    CONSTRUCT --> RETURN
```
Sources: [docs/source/conf.py:157-191]()

## API Documentation System

### Docstring Requirements

sktime uses the `numpydoc` extension and follows the NumPy docstring format [docs/source/developer_guide/documentation.rst:24-25](). Public code artifacts must include the following sections:
1. Summary
2. Extended Summary (including links to `:term:`)
3. Parameters
4. Attributes (for classes)
5. Returns/Yields
6. Examples (executable snippets)

Sources: [docs/source/developer_guide/documentation.rst:54-66](), [docs/source/developer_guide/documentation.rst:80-90]()

### Extension Templates

For developers adding new estimators, sktime provides extension templates in the `extension_templates/` directory. These templates guide the implementation of private methods like `_fit` and `_predict`, while the public interface (e.g., `fit`, `predict`) remains in the base classes to avoid boilerplate.

Sources: [docs/source/glossary.rst:78-99]()

## Dynamic Content Generation

### Estimator Overview Table

The `_make_estimator_overview` function is a custom hook connected to the Sphinx `builder-inited` event. It uses the `all_estimators` registry utility to discover all classes and extract metadata (tags, authors, dependencies) to build a searchable HTML table and a JSON database for client-side filtering.

Sources: [docs/source/conf.py:318-579](), [docs/source/conf.py:621]()

### In-Page TOC Processing

The `_process_in_page_toc` function is connected to the `build-finished` event. It uses `BeautifulSoup` to post-process the generated HTML, specifically cleaning up the right-hand sidebar TOC by removing class name prefixes from method names (e.g., changing "NaiveForecaster.fit" to "fit") [docs/source/conf.py:585-605]().

Sources: [docs/source/conf.py:585-622]()

## Documentation Structure

The documentation is organized into several key entry points defined in the main `toctree` of `docs/source/index.rst`:

| Section | Link Reference | Purpose |
|---------|----------------|---------|
| Get Started | `:ref:get_started` | Quickstart snippets for forecasting, classification, etc. [docs/source/get_started.rst:69-148]() |
| Users | `:ref:users` | Detailed user guides and tutorials |
| Installation | `:ref:installation` | Instructions for pip and conda [docs/source/get_started.rst:9-18]() |
| Estimator Overview | `:ref:estimator_overview` | Searchable registry of all estimators [docs/source/index.rst:121]() |
| API Reference | `:ref:api_reference` | Auto-generated module documentation [docs/source/index.rst:139]() |
| Developers | `:ref:developers` | Extension templates and implementation guides |

Sources: [docs/source/index.rst:39-198](), [docs/source/get_started.rst:1-148](), [docs/source/users.rst:1-11]()

## Intersphinx and Soft Dependencies

The system uses `intersphinx_mapping` to link to external documentation for core dependencies like `numpy`, `pandas`, and `scikit-learn` [docs/source/conf.py:658-667]().

For managing documentation of estimators with optional dependencies, sktime uses the `_check_soft_dependencies` utility. This ensures that if a developer runs local tests or documentation builds, they are alerted to missing optional packages required for specific modules.

Sources: [docs/source/conf.py:658-667]()

---

# Page: Extension Templates

# Extension Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/developer_guide/add_estimators.rst](docs/source/developer_guide/add_estimators.rst)
- [examples/03_transformers.ipynb](examples/03_transformers.ipynb)
- [examples/03a_transformers_cheat_sheet.ipynb](examples/03a_transformers_cheat_sheet.ipynb)
- [examples/03b_forecasting_transformers_pipelines_tuning.ipynb](examples/03b_forecasting_transformers_pipelines_tuning.ipynb)
- [extension_templates/alignment.py](extension_templates/alignment.py)
- [extension_templates/classification.py](extension_templates/classification.py)
- [extension_templates/clustering.py](extension_templates/clustering.py)
- [extension_templates/dist_kern_panel.py](extension_templates/dist_kern_panel.py)
- [extension_templates/dist_kern_tab.py](extension_templates/dist_kern_tab.py)
- [extension_templates/early_classification.py](extension_templates/early_classification.py)
- [extension_templates/forecasting.py](extension_templates/forecasting.py)
- [extension_templates/forecasting_simple.py](extension_templates/forecasting_simple.py)
- [extension_templates/forecasting_supersimple.py](extension_templates/forecasting_supersimple.py)
- [extension_templates/param_est.py](extension_templates/param_est.py)
- [extension_templates/split.py](extension_templates/split.py)
- [extension_templates/transformer.py](extension_templates/transformer.py)
- [extension_templates/transformer_simple.py](extension_templates/transformer_simple.py)
- [extension_templates/transformer_supersimple.py](extension_templates/transformer_supersimple.py)
- [sktime/datatypes/tests/test_convert_bugfixes.py](sktime/datatypes/tests/test_convert_bugfixes.py)
- [sktime/utils/estimator_checks.py](sktime/utils/estimator_checks.py)
- [sktime/utils/estimators/__init__.py](sktime/utils/estimators/__init__.py)
- [sktime/utils/estimators/_forecasters.py](sktime/utils/estimators/_forecasters.py)
- [sktime/utils/estimators/dispatch.py](sktime/utils/estimators/dispatch.py)
- [sktime/utils/estimators/tests/test_forecasters.py](sktime/utils/estimators/tests/test_forecasters.py)
- [sktime/utils/tests/test_check_estimator.py](sktime/utils/tests/test_check_estimator.py)

</details>





## Purpose and Scope

This page provides a guide for developers creating new estimators in `sktime`. It covers the required class structure, mandatory methods, tag specifications, testing requirements, and development best practices for extending `sktime` with custom algorithms using the provided extension templates.

Extension templates are "fill-in" coding templates designed for quick implementation. They are not concrete classes to import, but rather blueprints to be copied and completed.

Sources: [extension_templates/forecasting.py:2-12](), [docs/source/developer_guide/add_estimators.rst:54-58]()

---

## Estimator Type Overview

All `sktime` estimators inherit from `BaseEstimator` (or `BaseObject` for non-fittable objects) and are categorized by scientific type (scitype). The scitype determines which base class to inherit from and which methods must be implemented.

**Core Estimator Scitypes and Templates:**

| Scitype | Base Class | Mandatory Methods | Template File |
|---------|------------|-------------------|---------------|
| `forecaster` | `BaseForecaster` | `_fit`, `_predict` | `extension_templates/forecasting.py` |
| `transformer` | `BaseTransformer` | `_fit`, `_transform` | `extension_templates/transformer.py` |
| `classifier` | `BaseClassifier` | `_fit`, `_predict` | `extension_templates/classification.py` |
| `clusterer` | `BaseClusterer` | `_fit` | `extension_templates/clustering.py` |
| `pairwise-dist` | `BasePairwiseTransformer` | `_transform` | `extension_templates/dist_kern_tab.py` |
| `pairwise-dist-panel` | `BasePairwiseTransformerPanel` | `_transform` | `extension_templates/dist_kern_panel.py` |
| `aligner` | `BaseAligner` | `_fit`, `_get_alignment` | `extension_templates/alignment.py` |

Sources: [extension_templates/forecasting.py:24-30](), [extension_templates/transformer.py:23-25](), [extension_templates/classification.py:22-24](), [extension_templates/clustering.py:22-23](), [extension_templates/dist_kern_tab.py:17-18](), [extension_templates/dist_kern_panel.py:17-18](), [extension_templates/alignment.py:23-24]()

---

## Base Class Hierarchy

The following diagram bridges the "Natural Language Space" of estimator types to the "Code Entity Space" of the `sktime` class hierarchy.

**Estimator Inheritance Structure**
```mermaid
graph TB
    BaseObject["BaseObject<br/>(sktime.base._base)"]
    BaseEstimator["BaseEstimator<br/>(sktime.base._base)"]
    
    BaseForecaster["BaseForecaster<br/>(sktime.forecasting.base)"]
    BaseTransformer["BaseTransformer<br/>(sktime.transformations.base)"]
    BaseClassifier["BaseClassifier<br/>(sktime.classification.base)"]
    BaseClusterer["BaseClusterer<br/>(sktime.clustering)"]
    BasePairwiseTransformer["BasePairwiseTransformer<br/>(sktime.dists_kernels)"]
    BasePairwiseTransformerPanel["BasePairwiseTransformerPanel<br/>(sktime.dists_kernels)"]
    BaseAligner["BaseAligner<br/>(sktime.alignment.base)"]
    
    MyForecaster["MyForecaster<br/>(extension_templates/forecasting.py)"]
    MyTransformer["MyTransformer<br/>(extension_templates/transformer.py)"]
    MyClassifier["MyTimeSeriesClassifier<br/>(extension_templates/classification.py)"]
    MyClusterer["MyClusterer<br/>(extension_templates/clustering.py)"]
    MyTrafoPw["MyTrafoPw<br/>(extension_templates/dist_kern_tab.py)"]
    MyTrafoPwPanel["MyTrafoPwPanel<br/>(extension_templates/dist_kern_panel.py)"]
    MyAligner["MyAligner<br/>(extension_templates/alignment.py)"]
    
    BaseObject --> BaseEstimator
    BaseEstimator --> BaseForecaster
    BaseEstimator --> BaseTransformer
    BaseEstimator --> BaseClassifier
    BaseEstimator --> BaseClusterer
    BaseEstimator --> BasePairwiseTransformer
    BaseEstimator --> BasePairwiseTransformerPanel
    BaseEstimator --> BaseAligner
    
    BaseForecaster --> MyForecaster
    BaseTransformer --> MyTransformer
    BaseClassifier --> MyClassifier
    BaseClusterer --> MyClusterer
    BasePairwiseTransformer --> MyTrafoPw
    BasePairwiseTransformerPanel --> MyTrafoPwPanel
    BaseAligner --> MyAligner
```
Sources: [extension_templates/forecasting.py:49-59](), [extension_templates/transformer.py:45-55](), [extension_templates/classification.py:45-55](), [extension_templates/clustering.py:43-53](), [extension_templates/dist_kern_tab.py:26-36](), [extension_templates/dist_kern_panel.py:26-36](), [extension_templates/alignment.py:44-54]()

---

## Creating a New Estimator

### Implementation Workflow

1.  **Identify the scitype**: Determine if the algorithm is a forecaster, classifier, transformer, etc. [docs/source/developer_guide/add_estimators.rst:16-17]()
2.  **Copy the template**: Copy the relevant file from the `extension_templates/` directory to your local project. [docs/source/developer_guide/add_estimators.rst:82]()
3.  **Complete TODOs**: Work through all `todo` comments in the template, which cover naming, parameters, tags, and method logic. [extension_templates/forecasting.py:11-12]()
4.  **Verify Conformance**: Use the `check_estimator` utility to ensure the new class adheres to the `sktime` interface. [sktime/utils/estimator_checks.py:7-15]()

### Mandatory Methods and Signatures

#### Forecasters
- **`_fit(self, y, X=None, fh=None)`**: Fit the model to training data. `y` is the target series, `X` is exogenous data. [extension_templates/forecasting.py:25]()
- **`_predict(self, fh=None, X=None)`**: Generate forecasts for the horizon `fh`. [extension_templates/forecasting.py:26]()

#### Transformers
- **`_fit(self, X, y=None)`**: Learn parameters from data. [extension_templates/transformer.py:24]()
- **`_transform(self, X, y=None)`**: Apply transformation logic. [extension_templates/transformer.py:25]()

#### Classifiers
- **`_fit(self, X, y)`**: Fit to panel data `X` and labels `y`. [extension_templates/classification.py:23]()
- **`_predict(self, X)`**: Predict class labels for panel data `X`. [extension_templates/classification.py:24]()

#### Clusterers
- **`_fit(self, X)`**: Fit to panel data `X`. [extension_templates/clustering.py:23]()

#### Pairwise Distance/Kernel (Tabular)
- **`_transform(self, X, X2=None)`**: Compute distance/kernel matrix between samples in `X` and `X2`. [extension_templates/dist_kern_tab.py:18]()

#### Pairwise Distance/Kernel (Panel)
- **`_transform(self, X, X2=None)`**: Compute distance/kernel matrix between time series in `X` and `X2`. [extension_templates/dist_kern_panel.py:18]()

#### Aligners
- **`_fit(self, X, Z)`**: Fit the aligner to two time series `X` and `Z`. [extension_templates/alignment.py:23]()
- **`_get_alignment(self)`**: Retrieve the computed alignment path. [extension_templates/alignment.py:24]()

### Parameter Management
Constructor parameters must be stored as instance attributes without modification. Validation or derived initialization should occur in `__post_init__` or `_fit`. [extension_templates/forecasting_simple.py:138-140](), [extension_templates/dist_kern_tab.py:116-136]()

Sources: [extension_templates/forecasting.py:24-27](), [extension_templates/transformer.py:23-26](), [extension_templates/classification.py:22-25](), [extension_templates/clustering.py:22-23](), [extension_templates/dist_kern_tab.py:17-18](), [extension_templates/dist_kern_panel.py:17-18](), [extension_templates/alignment.py:23-24](), [docs/source/developer_guide/add_estimators.rst:107-113]()

---

## Tag Specification

Tags define estimator capabilities and requirements. They are declared in the `_tags` class attribute.

| Tag Category | Key Tags | Examples |
|--------------|----------|----------|
| **Capabilities** | `capability:multivariate`, `capability:missing_values`, `capability:exogenous` | `True`, `False` |
| **Inner Types** | `y_inner_mtype`, `X_inner_mtype` | `"pd.Series"`, `"pd.DataFrame"`, `"numpy3D"` |
| **Requirements** | `requires-fh-in-fit`, `python_dependencies` | `True`, `["numba>0.53"]` |
| **Metadata** | `authors`, `maintainers` | `["fkiraly"]` |

**Dynamic Tag Setting**: If tags depend on constructor parameters, use the `__dynamic_tags__` method to override class-level tags at the instance level. [extension_templates/classification.py:141-144]()

Sources: [extension_templates/forecasting.py:83-145](), [extension_templates/classification.py:73-110](), [extension_templates/transformer.py:93-146](), [extension_templates/dist_kern_tab.py:99-114](), [extension_templates/dist_kern_panel.py:99-114](), [extension_templates/alignment.py:123-138]()

---

## Testing Requirements

Every estimator must provide test parameters via the `get_test_params` class method. This allows the automated testing framework to instantiate the estimator and run interface conformance checks.

**Test Data Flow**
```mermaid
graph LR
    subgraph "Testing Framework"
        check_est["check_estimator(YourClass)"]
        test_suite["Universal API Tests<br/>(TestAllObjects, TestAllForecasters, etc.)"]
    end
    
    subgraph "Your Estimator"
        get_params["get_test_params()"]
        _fit_method["_fit(...)"]
        _predict_method["_predict(...)"]
        _transform_method["_transform(...)"]
        _get_alignment_method["_get_alignment(...)"]
    end
    
    check_est --> get_params
    get_params --> |"Returns list of dicts"| check_est
    check_est --> |"Instantiates"| test_suite
    test_suite --> |"Calls relevant inner methods"| _fit_method
    test_suite --> |"Calls relevant inner methods"| _predict_method
    test_suite --> |"Calls relevant inner methods"| _transform_method
    test_suite --> |"Calls relevant inner methods"| _get_alignment_method
```

### Using `check_estimator`
Developers should run `check_estimator` locally to validate their implementation. It runs all tests from the unified API conformance suites applying to the specific estimator scitype. [sktime/utils/estimator_checks.py:7-33]()

```python
from sktime.utils.estimator_checks import check_estimator
from your_module import YourCustomEstimator

# Run all tests for the class
results = check_estimator(YourCustomEstimator)
```

Sources: [sktime/utils/estimator_checks.py:7-15](), [extension_templates/forecasting.py:38-39](), [docs/source/developer_guide/add_estimators.rst:102-103]()

---

## Best Practices

1.  **Do not write to reserved variables**: Avoid overwriting internal state variables like `is_fitted`, `_is_fitted`, `_X`, `_y`, or `cutoff`. [extension_templates/forecasting.py:13-15]()
2.  **Soft Dependencies**: Import optional packages only inside methods (not at the top of the file) and list them in the `python_dependencies` tag. [extension_templates/forecasting.py:53-55]()
3.  **Side Effects**: Methods should avoid side effects on input arguments like `y` or `X`. [extension_templates/forecasting_simple.py:160]()
4.  **Constructor Logic**: Keep `__init__` minimal. Use `__post_init__` for parameter validation but avoid heavy compute or memory allocation there; these belong in `_fit`. [extension_templates/forecasting_simple.py:142-144]()
5.  **Private Method Prefix**: When adding custom private methods not defined in the template, prefix them with `_custom` to avoid collisions with future `BaseEstimator` updates. [extension_templates/forecasting.py:16-17]()

Sources: [extension_templates/forecasting.py:13-17](), [extension_templates/forecasting_simple.py:142-144](), [docs/source/developer_guide/add_estimators.rst:107-111]()

---

# Page: Glossary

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