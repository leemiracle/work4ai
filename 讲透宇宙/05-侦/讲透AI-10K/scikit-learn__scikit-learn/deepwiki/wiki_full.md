# Page: Overview

# Overview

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
- [build_tools/generate_authors_table.py](build_tools/generate_authors_table.py)
- [build_tools/update_environments_and_lock_files.py](build_tools/update_environments_and_lock_files.py)
- [doc/Makefile](doc/Makefile)
- [doc/about.rst](doc/about.rst)
- [doc/communication_team.rst](doc/communication_team.rst)
- [doc/communication_team_emeritus.rst](doc/communication_team_emeritus.rst)
- [doc/conf.py](doc/conf.py)
- [doc/contributor_experience_team.rst](doc/contributor_experience_team.rst)
- [doc/data_interoperability.rst](doc/data_interoperability.rst)
- [doc/developers/contributing.rst](doc/developers/contributing.rst)
- [doc/developers/develop.rst](doc/developers/develop.rst)
- [doc/developers/maintainer.rst.template](doc/developers/maintainer.rst.template)
- [doc/developers/tips.rst](doc/developers/tips.rst)
- [doc/documentation_team.rst](doc/documentation_team.rst)
- [doc/faq.rst](doc/faq.rst)
- [doc/glossary.rst](doc/glossary.rst)
- [doc/governance.rst](doc/governance.rst)
- [doc/install.rst](doc/install.rst)
- [doc/maintainers.rst](doc/maintainers.rst)
- [doc/maintainers_emeritus.rst](doc/maintainers_emeritus.rst)
- [doc/modules/df_output_transform.rst](doc/modules/df_output_transform.rst)
- [doc/templates/index.html](doc/templates/index.html)
- [doc/whats_new.rst](doc/whats_new.rst)
- [doc/whats_new/_contributors.rst](doc/whats_new/_contributors.rst)
- [doc/whats_new/v1.10.rst](doc/whats_new/v1.10.rst)
- [doc/whats_new/v1.9.rst](doc/whats_new/v1.9.rst)
- [examples/release_highlights/plot_release_highlights_1_0_0.py](examples/release_highlights/plot_release_highlights_1_0_0.py)
- [examples/release_highlights/plot_release_highlights_1_1_0.py](examples/release_highlights/plot_release_highlights_1_1_0.py)
- [maint_tools/bump-dependencies-versions.py](maint_tools/bump-dependencies-versions.py)
- [maint_tools/whats_missing.sh](maint_tools/whats_missing.sh)
- [pyproject.toml](pyproject.toml)
- [sklearn/__init__.py](sklearn/__init__.py)
- [sklearn/_min_dependencies.py](sklearn/_min_dependencies.py)

</details>



## Purpose and Scope

Scikit-learn is a comprehensive machine learning library for Python that provides a unified API for supervised and unsupervised learning algorithms, data preprocessing, model evaluation, and hyperparameter tuning. Built on top of NumPy, SciPy, and matplotlib [README.rst:49-50](), it follows a strictly defined architectural pattern to ensure that over 150 different estimators can interoperate seamlessly in complex pipelines.

**Scope:** This page provides a high-level architectural overview. For detailed technical specifications, refer to the following child pages:
- **Repository Structure**: Overview of the directory layout and major packages. For details, see [Repository Structure](#1.1).
- **Core Foundation**: Deep dive into `BaseEstimator`, mixins, and validation. For details, see [Core Foundation & API Design](#2).
- **Data Processing**: Feature engineering and pipeline composition. For details, see [Data Processing & Feature Engineering](#3).
- **Algorithms**: Implementation details of linear models, trees, and more. For details, see [Machine Learning Algorithms](#4).
- **Evaluation**: Metrics, cross-validation, and hyperparameter search. For details, see [Model Evaluation & Selection](#5).
- **Infrastructure**: Build systems, CI/CD, and testing. For details, see [Development Infrastructure](#7).

**Sources:** [README.rst:49-50](), [doc/templates/index.html:28-31]()

---

## Design Philosophy

The scikit-learn design philosophy prioritizes consistency, inspection, and non-proliferation of classes.

### Consistent API via Base Classes
All estimators share a common interface pattern defined by `BaseEstimator` [sklearn/base.py:44-457](). This class provides standard implementations for parameter management via `get_params` and `set_params`, which are essential for hyperparameter search tools like `GridSearchCV` [sklearn/model_selection/_search.py:1047-1395]().

### Type-Based Behavior via Mixins
The library uses mixins to inject functionality and signal estimator types [sklearn/base.py:571-1104]():
- **`ClassifierMixin`**: Adds `score()` using accuracy [sklearn/base.py:696-776]().
- **`RegressorMixin`**: Adds `score()` using $R^2$ [sklearn/base.py:778-846]().
- **`TransformerMixin`**: Adds `fit_transform()` logic [sklearn/base.py:938-1035]().

### Data Validation
Input data is validated early using centralized utilities to ensure compatibility with underlying C/Cython extensions [sklearn/utils/validation.py:733-1193]().

**Sources:** [sklearn/base.py:44-1104](), [doc/developers/develop.rst:85-158](), [sklearn/utils/validation.py:733-1193]()

---

## System Architecture

The following diagram illustrates the relationship between the core API layer and the specialized algorithm subsystems.

```mermaid
graph TB
    subgraph "Core API Layer"
        BaseEstimator["BaseEstimator<br/>sklearn/base.py"]
        Validation["Validation Logic<br/>sklearn/utils/validation.py"]
        Mixins["Type Mixins<br/>Classifier/Regressor/Transformer"]
    end
    
    subgraph "Data Processing Subsystem"
        Preprocessing["sklearn.preprocessing"]
        Pipeline["sklearn.pipeline.Pipeline"]
        Compose["sklearn.compose.ColumnTransformer"]
    end
    
    subgraph "Algorithm Subsystems"
        Linear["sklearn.linear_model"]
        Ensemble["sklearn.ensemble"]
        Cluster["sklearn.cluster"]
        Decomp["sklearn.decomposition"]
    end
    
    subgraph "Evaluation Subsystem"
        Metrics["sklearn.metrics"]
        ModelSelection["sklearn.model_selection"]
    end

    BaseEstimator --> Mixins
    BaseEstimator --> Linear
    BaseEstimator --> Ensemble
    Validation --> Preprocessing
    Preprocessing --> Pipeline
    Linear --> Metrics
    Ensemble --> Metrics
    Metrics --> ModelSelection
    Pipeline --> ModelSelection

    style BaseEstimator fill:#f9f9f9,stroke:#333,stroke-width:3px
```

**Diagram: High-Level Subsystem Interaction**

**Sources:** [sklearn/base.py](), [sklearn/pipeline.py](), [sklearn/model_selection/_validation.py](), [doc/developers/develop.rst:42-84]()

---

## Core Estimator Architecture

The estimator is the fundamental unit of scikit-learn. The architecture enforces a strict separation between model parameters (passed in `__init__`) and learned attributes (set in `fit`).

```mermaid
graph TB
    subgraph "Code Entities"
        Base["BaseEstimator<br/>sklearn/base.py"]
        CMix["ClassifierMixin<br/>sklearn/base.py"]
        TMix["TransformerMixin<br/>sklearn/base.py"]
        ValData["validate_data()<br/>sklearn/utils/validation.py"]
    end

    subgraph "Implementation Example: LogisticRegression"
        LR["LogisticRegression<br/>sklearn/linear_model/_logistic.py"]
        LR_Fit["fit(X, y)"]
        LR_Predict["predict(X)"]
    end

    Base --> LR
    CMix --> LR
    LR --> LR_Fit
    LR --> LR_Predict
    LR_Fit -. calls .-> ValData

    subgraph "Natural Language Concepts"
        LearnedAttr["Learned Attributes<br/>(e.g., coef_)"]
        HyperParam["Hyperparameters<br/>(e.g., C, penalty)"]
    end

    HyperParam -- passed to -- Base
    LR_Fit -- produces -- LearnedAttr
```

**Diagram: Estimator Entity Mapping**

**Sources:** [sklearn/base.py:44-1104](), [doc/developers/develop.rst:85-174](), [sklearn/utils/validation.py:610-730]()

---

## Development & Build Infrastructure

Scikit-learn utilizes a modern build and CI infrastructure to support its high-performance components.

- **Build System**: Uses `meson-python` and `Cython` to compile performance-critical code [pyproject.toml:100-110]().
- **CI/CD**: Managed via GitHub Actions and CircleCI, covering multiple platforms (Linux, macOS, Windows) and hardware architectures [README.rst:6-16](), [.circleci/config.yml:1-129]().
- **Dependency Management**: Minimum versions are strictly tracked in `sklearn/_min_dependencies.py` [sklearn/_min_dependencies.py:1-62]().
- **Documentation**: Built using Sphinx, `numpydoc`, and `sphinx-gallery` to generate the website and example galleries [doc/conf.py:56-78]().

**Sources:** [pyproject.toml:100-110](), [sklearn/_min_dependencies.py:1-62](), [doc/conf.py:56-78](), [build_tools/update_environments_and_lock_files.py:60-84]()

---

## Module Organization Summary

| Package | Purpose | Primary Page |
| :--- | :--- | :--- |
| `sklearn.base` | Foundation of the estimator API | [BaseEstimator and Core Interfaces](#2.1) |
| `sklearn.preprocessing` | Feature scaling and encoding | [Data Preprocessing & Scaling](#3.1) |
| `sklearn.pipeline` | Composition of multi-step workflows | [Pipelines & Composition](#3.4) |
| `sklearn.linear_model` | Linear algorithms (Lasso, Ridge, etc.) | [Linear Models](#4.1) |
| `sklearn.ensemble` | Tree-based ensembles and boosting | [Tree-Based Models and Ensembles](#4.2) |
| `sklearn.model_selection` | Cross-validation and tuning | [Cross-Validation](#5.2) |
| `sklearn.metrics` | Performance evaluation metrics | [Metrics & Scoring](#5.1) |
| `sklearn.utils` | Shared developer utilities | [Data Validation System](#2.2) |

**Sources:** [doc/developers/develop.rst:22-84](), [sklearn/_min_dependencies.py:22-62]()

---

# Page: Repository Structure

# Repository Structure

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
- [doc/common_pitfalls.rst](doc/common_pitfalls.rst)
- [doc/computing/computational_performance.rst](doc/computing/computational_performance.rst)
- [doc/computing/scaling_strategies.rst](doc/computing/scaling_strategies.rst)
- [doc/conf.py](doc/conf.py)
- [doc/datasets/loading_other_datasets.rst](doc/datasets/loading_other_datasets.rst)
- [doc/developers/contributing.rst](doc/developers/contributing.rst)
- [doc/developers/develop.rst](doc/developers/develop.rst)
- [doc/developers/maintainer.rst.template](doc/developers/maintainer.rst.template)
- [doc/developers/tips.rst](doc/developers/tips.rst)
- [doc/install.rst](doc/install.rst)
- [doc/model_persistence.rst](doc/model_persistence.rst)
- [doc/model_selection.rst](doc/model_selection.rst)
- [doc/modules/feature_extraction.rst](doc/modules/feature_extraction.rst)
- [doc/modules/multiclass.rst](doc/modules/multiclass.rst)
- [doc/related_projects.rst](doc/related_projects.rst)
- [doc/roadmap.rst](doc/roadmap.rst)
- [doc/user_guide.rst](doc/user_guide.rst)
- [doc/whats_new.rst](doc/whats_new.rst)
- [doc/whats_new/_contributors.rst](doc/whats_new/_contributors.rst)
- [doc/whats_new/older_versions.rst](doc/whats_new/older_versions.rst)
- [doc/whats_new/v1.10.rst](doc/whats_new/v1.10.rst)
- [doc/whats_new/v1.9.rst](doc/whats_new/v1.9.rst)
- [examples/model_selection/plot_tuned_decision_threshold.py](examples/model_selection/plot_tuned_decision_threshold.py)
- [maint_tools/bump-dependencies-versions.py](maint_tools/bump-dependencies-versions.py)
- [maint_tools/whats_missing.sh](maint_tools/whats_missing.sh)
- [pyproject.toml](pyproject.toml)
- [sklearn/__init__.py](sklearn/__init__.py)
- [sklearn/_min_dependencies.py](sklearn/_min_dependencies.py)
- [sklearn/exceptions.py](sklearn/exceptions.py)

</details>



This page documents the physical organization of the scikit-learn repository located at `https://github.com/scikit-learn/scikit-learn`. It covers the directory layout, main modules, and file organization patterns used throughout the codebase.

For core API design patterns and `BaseEstimator` architecture, see page 2.1. For CI/CD pipeline details, see page 7.3. For dependency management and lock files, see page 7.1 and 7.2.

## Repository Root Structure

The scikit-learn repository follows a standard Python project layout with clearly separated concerns:

**Repository Root Directory Tree**

```mermaid
graph TD
    Root["/"]
    
    sklearn["sklearn/<br/>Main Python package"]
    doc["doc/<br/>Sphinx documentation"]
    examples["examples/<br/>Gallery examples"]
    build_tools["build_tools/<br/>CI/CD scripts and configs"]
    maint_tools["maint_tools/<br/>Maintenance scripts"]
    benchmarks["benchmarks/<br/>Performance benchmarks"]
    asv_benchmarks["asv_benchmarks/<br/>ASV benchmark suite"]
    
    pyproject["pyproject.toml<br/>Project metadata & config"]
    readme["README.rst<br/>Project README"]
    makefile["Makefile<br/>Build shortcuts"]
    license["COPYING<br/>BSD-3-Clause license"]
    
    Root --> sklearn
    Root --> doc
    Root --> examples
    Root --> build_tools
    Root --> maint_tools
    Root --> benchmarks
    Root --> asv_benchmarks
    Root --> pyproject
    Root --> readme
    Root --> makefile
    Root --> license
```

**Sources:** [README.rst:115-125](), [doc/developers/contributing.rst:735-745]()

### Key Root-Level Files

| File/Directory | Purpose | Key Contents |
|----------------|---------|--------------|
| `pyproject.toml` | PEP 518 project configuration | `[project]` metadata, `[build-system]` using `meson-python`, `[tool.pytest]`, `[tool.ruff]`, `[tool.mypy]` configs |
| `README.rst` | Project overview and quickstart | Installation instructions, badges, links to documentation |
| `COPYING` | BSD-3-Clause license | Full license text |
| `Makefile` | Build convenience commands | `make dev` (editable install via meson), `make clean` (remove build artifacts) |
| `sklearn/_min_dependencies.py` | Centralized version constraints | `dependent_packages` dict with min versions for all dependencies |
| `.github/` | GitHub-specific files | Actions workflows (`wheels.yml`), issue templates, `CODEOWNERS` |
| `.circleci/config.yml` | CircleCI configuration | Documentation build job definitions |
| `azure-pipelines.yml` | Azure Pipelines CI | Test matrix, platform configurations |

**Sources:** [pyproject.toml:1-15](), [README.rst:1-214](), [doc/Makefile:1-28](), [sklearn/_min_dependencies.py:1-75]()

## The sklearn/ Package Structure

The `sklearn/` directory contains the main Python package. Each subdirectory is a submodule implementing specific machine learning functionality or infrastructure.

**sklearn/ Package Organization**

```mermaid
graph TD
    sklearn["sklearn/"]
    
    subgraph "Core Infrastructure"
        init["__init__.py<br/>Package entry point"]
        base["base.py<br/>BaseEstimator & mixins"]
        exceptions["exceptions.py<br/>Custom exceptions"]
        utils["utils/<br/>Validation & utilities"]
        _build_utils["_build_utils/<br/>Compilation helpers"]
        _min_dependencies["_min_dependencies.py<br/>Version constraints"]
    end
    
    subgraph "ML Algorithm Modules"
        linear_model["linear_model/<br/>Linear models"]
        ensemble["ensemble/<br/>Ensemble methods"]
        tree["tree/<br/>Decision trees"]
        svm["svm/<br/>Support vector machines"]
        cluster["cluster/<br/>Clustering algorithms"]
        neighbors["neighbors/<br/>Nearest neighbors"]
        naive_bayes["naive_bayes/<br/>Naive Bayes"]
        neural_network["neural_network/<br/>Neural networks"]
        gaussian_process["gaussian_process/<br/>Gaussian processes"]
    end
    
    subgraph "Data Processing"
        preprocessing["preprocessing/<br/>Scalers & encoders"]
        feature_extraction["feature_extraction/<br/>Text & image features"]
        feature_selection["feature_selection/<br/>Feature selection"]
        impute["impute/<br/>Missing value imputation"]
        decomposition["decomposition/<br/>Matrix decomposition"]
    end
    
    subgraph "Model Evaluation"
        model_selection["model_selection/<br/>CV & search"]
        metrics["metrics/<br/>Scoring functions"]
    end
    
    subgraph "Composition & Pipelines"
        pipeline["pipeline.py<br/>Pipeline class"]
        compose["compose/<br/>ColumnTransformer"]
    end
    
    sklearn --> init
    sklearn --> base
    sklearn --> exceptions
    sklearn --> utils
    sklearn --> _build_utils
    sklearn --> _min_dependencies
    
    sklearn --> linear_model
    sklearn --> ensemble
    sklearn --> tree
    sklearn --> svm
    sklearn --> cluster
    sklearn --> neighbors
    sklearn --> naive_bayes
    sklearn --> neural_network
    sklearn --> gaussian_process
    
    sklearn --> preprocessing
    sklearn --> feature_extraction
    sklearn --> feature_selection
    sklearn --> impute
    sklearn --> decomposition
    
    sklearn --> model_selection
    sklearn --> metrics
    
    sklearn --> pipeline
    sklearn --> compose
```

**Sources:** [doc/developers/contributing.rst:735-745](), [pyproject.toml:362-511]()

### Module Categories

The sklearn package organizes 150+ estimators into functional categories:

| Category | Modules | Core Classes/Functions | Key Implementation Files |
|----------|---------|------------------------|--------------------------|
| **Core Infrastructure** | `base`, `utils`, `exceptions` | `BaseEstimator`, `ClassifierMixin`, `RegressorMixin`, `TransformerMixin`, `clone()`, `check_array()`, `validate_data()` | `sklearn/base.py` [doc/developers/develop.rst:97-98](), `sklearn/utils/validation.py` |
| **Supervised Learning** | `linear_model`, `ensemble`, `tree`, `svm`, `neighbors` | `LogisticRegression` [doc/developers/develop.rst:27-28](), `Ridge`, `RandomForestClassifier` [doc/developers/develop.rst:28](), `GradientBoostingClassifier`, `DecisionTreeClassifier`, `SVC`, `KNeighborsClassifier` | `sklearn/linear_model/_logistic.py`, `sklearn/ensemble/_forest.py`, `sklearn/tree/_classes.py` |
| **Unsupervised Learning** | `cluster`, `decomposition`, `mixture` | `KMeans`, `DBSCAN`, `PCA`, `NMF`, `GaussianMixture` | `sklearn/cluster/_kmeans.py`, `sklearn/decomposition/_pca.py` |
| **Data Preprocessing** | `preprocessing`, `feature_extraction`, `feature_selection`, `impute` | `StandardScaler`, `MinMaxScaler`, `OneHotEncoder`, `OrdinalEncoder`, `SelectKBest`, `SimpleImputer`, `KNNImputer` | `sklearn/preprocessing/_data.py`, `sklearn/preprocessing/_encoders.py` |
| **Model Selection** | `model_selection`, `metrics` | `GridSearchCV` [doc/developers/develop.rst:30](), `RandomizedSearchCV`, `cross_validate()`, `cross_val_score()`, `accuracy_score()`, `roc_auc_score()` | `sklearn/model_selection/_search.py`, `sklearn/model_selection/_validation.py`, `sklearn/metrics/_classification.py` |
| **Pipelines & Composition** | `pipeline`, `compose` | `Pipeline` [doc/developers/develop.rst:29](), `ColumnTransformer`, `FeatureUnion`, `make_pipeline()` | `sklearn/pipeline.py`, `sklearn/compose/_column_transformer.py` |

**Sources:** [sklearn/base.py:156-509](), [sklearn/utils/validation.py:1-1200](), [sklearn/linear_model/_logistic.py:1-2500](), [sklearn/ensemble/_forest.py:1-2000](), [doc/developers/develop.rst:27-30]()

### Module Structure Pattern

Each algorithm module follows a consistent internal structure with public classes in `__init__.py` and private implementation in underscore-prefixed files:

```
sklearn/<module>/
├── __init__.py               # Public API exports (e.g., from ._forest import RandomForestClassifier)
├── _<algorithm>.py           # Pure Python implementation (private)
├── _<algorithm>.pyx          # Cython-optimized code for performance-critical sections
├── tests/
│   ├── test_<algorithm>.py   # Algorithm-specific unit tests
│   └── test_common.py        # May import common test patterns
└── _<helpers>.py             # Internal utility functions
```

**Example: `sklearn/ensemble/`**

```
sklearn/ensemble/
├── __init__.py                    # Exports RandomForestClassifier, GradientBoostingClassifier, etc.
├── _forest.py                     # BaseForest, RandomForestClassifier, RandomForestRegressor
├── _gb.py                         # BaseGradientBoosting, GradientBoostingClassifier
├── _hist_gradient_boosting/
│   ├── gradient_boosting.py       # HistGradientBoostingClassifier, HistGradientBoostingRegressor
│   ├── binning.pyx                # _BinMapper class, Cython-optimized binning
│   ├── splitting.pyx              # Splitter classes, Cython-optimized tree splitting
│   └── histogram.pyx              # HistogramBuilder, gradient histogram computations
└── tests/
    ├── test_forest.py             # Tests for RandomForest and ExtraTrees
    ├── test_gradient_boosting.py  # Tests for classic GradientBoosting
    └── test_hist_gradient_boosting.py  # Tests for histogram-based GB
```

**Sources:** [sklearn/ensemble/__init__.py:1-50](), [sklearn/ensemble/_forest.py:1-100](), [doc/developers/contributing.rst:395-410]()

## Testing Infrastructure

Tests are colocated with the code they test, following the pattern `sklearn/<module>/tests/`.

**Testing Directory Structure**

```mermaid
graph TD
    sklearn["sklearn/"]
    
    subgraph "Module Tests"
        linear_tests["linear_model/tests/<br/>test_*.py files"]
        ensemble_tests["ensemble/tests/<br/>test_*.py files"]
        preprocessing_tests["preprocessing/tests/<br/>test_*.py files"]
    end
    
    subgraph "Common Tests"
        test_common["tests/test_common.py<br/>Estimator API compliance"]
        test_public["tests/test_public_functions.py<br/>Parameter validation"]
        test_docstrings["tests/test_docstrings.py<br/>Docstring validation"]
    end
    
    sklearn --> linear_tests
    sklearn --> ensemble_tests
    sklearn --> preprocessing_tests
    sklearn --> test_common
    sklearn --> test_public
    sklearn --> test_docstrings
```

**Sources:** [doc/developers/contributing.rst:436-450](), [doc/developers/tips.rst:50-94]()

### Key Test Files

| Test File | Purpose | Key Functions/Classes | Scope |
|-----------|---------|----------------------|-------|
| `sklearn/tests/test_common.py` | Runs `parametrize_with_checks()` on all estimators from `all_estimators()` | `test_estimators()`, `test_pandas_column_name_consistency()`, `test_transformers_get_feature_names_out()` | API compliance for 150+ public estimators |
| `sklearn/utils/estimator_checks.py` | Defines estimator validation checks | `check_estimator()`, `parametrize_with_checks()`, `estimator_checks_generator()`, `_yield_all_checks()` | Core checking logic used by test_common.py |
| `sklearn/utils/tests/test_estimator_checks.py` | Tests the checking infrastructure itself | Tests for `check_estimator()`, validation of edge cases | Validates the test framework |
| `sklearn/<module>/tests/test_<name>.py` | Module-specific unit tests | Algorithm-specific test functions | Individual algorithms and classes |

**Sources:** [sklearn/tests/test_common.py:1-402](), [sklearn/utils/estimator_checks.py:1-2000](), [sklearn/utils/tests/test_estimator_checks.py:1-1500]()

## Documentation Structure

The documentation is built with Sphinx and organized in the `doc/` directory.

**Documentation Directory Layout**

```mermaid
graph TD
    doc["doc/"]
    
    subgraph "User Documentation"
        modules["modules/<br/>User guide RST files"]
        auto_examples["auto_examples/<br/>Generated from examples/"]
        api_reference["api_reference.py<br/>API docs generator"]
        install["install.rst"]
        tutorial["tutorial/"]
    end
    
    subgraph "Developer Documentation"
        developers["developers/<br/>Contributor guides"]
        contributing["developers/contributing.rst"]
        advanced_install["developers/advanced_installation.rst"]
        maintainer["developers/maintainer.rst"]
    end
    
    subgraph "Release Information"
        whats_new["whats_new/<br/>Release notes"]
        whats_new_v18["whats_new/v1.8.rst"]
        upcoming_changes["whats_new/upcoming_changes/<br/>Towncrier fragments"]
    end
    
    subgraph "Build Configuration"
        conf["conf.py<br/>Sphinx config"]
        logos["logos/<br/>Brand assets"]
        templates["templates/<br/>HTML templates"]
    end
    
    doc --> modules
    doc --> auto_examples
    doc --> api_reference
    doc --> install
    doc --> tutorial
    
    doc --> developers
    doc --> contributing
    doc --> advanced_install
    doc --> maintainer
    
    doc --> whats_new
    doc --> whats_new_v18
    doc --> upcoming_changes
    
    doc --> conf
    doc --> logos
    doc --> templates
```

**Sources:** [doc/developers/contributing.rst:725-752](), [doc/install.rst:1-400](), [doc/developers/tips.rst:1-377]()

### Documentation Components

| Directory/File | Content | Generated By | Key Files |
|----------------|---------|--------------|-----------|
| `doc/modules/` | User guide RST files for each module | Hand-written | `doc/modules/multiclass.rst`, `doc/modules/feature_extraction.rst` |
| `doc/auto_examples/` | Rendered example gallery with plots and notebooks | `sphinx-gallery` processes `examples/plot_*.py` | Generated HTML and Jupyter notebooks |
| `doc/api_reference.py` | Python script defining API doc structure | Parsed by Sphinx `autosummary` | Organizes estimators by category |
| `doc/whats_new/` | Release notes by version | `towncrier` processes `upcoming_changes/*.rst` fragments | `doc/whats_new/v1.9.rst`, `doc/whats_new/v1.10.rst`, etc. |
| `doc/developers/` | Contributing and development documentation | Hand-written RST | `doc/developers/contributing.rst`, `doc/developers/develop.rst`, `doc/developers/maintainer.rst.template` |
| `doc/conf.py` | Sphinx configuration | Python config file | Extensions: `sphinx.ext.autodoc`, `sphinx.ext.autosummary`, `sphinx_gallery.gen_gallery` |

**Sources:** [doc/developers/contributing.rst:415-425](), [doc/install.rst:1-50](), [doc/whats_new/v1.9.rst:1-100](), [doc/whats_new/v1.10.rst:1-100](), [doc/modules/multiclass.rst:1-100](), [doc/modules/feature_extraction.rst:1-100](), [doc/developers/maintainer.rst.template:1-100]()

## Build and CI Infrastructure

The `build_tools/` directory contains scripts and configuration files for continuous integration and environment management.

**build_tools/ Structure**

```mermaid
graph TD
    build_tools["build_tools/"]
    
    subgraph "CI Platform Configs"
        azure["azure/<br/>Azure Pipelines configs"]
        circle["circle/<br/>CircleCI configs"]
        github["github/<br/>GitHub Actions configs"]
    end
    
    subgraph "Environment Management"
        update_env["update_environments_and_lock_files.py<br/>Generates env files"]
        env_files["azure/*, circle/*<br/>environment.yml files"]
        lock_files["azure/*, circle/*<br/>.lock files"]
    end
    
    subgraph "Build Scripts"
        install_sh["azure/install.sh<br/>Linux/macOS install"]
        install_cmd["azure/install.cmd<br/>Windows install"]
        test_script["azure/test_script.sh<br/>Test runner"]
        shared["shared.sh<br/>Common functions"]
    end
    
    subgraph "Utilities"
        update_tracking["github/update_tracking_issue.py"]
        check_wheels["github/check_wheels.py"]
    end
    
    build_tools --> azure
    build_tools --> circle
    build_tools --> github
    build_tools --> update_env
    build_tools --> env_files
    build_tools --> lock_files
    build_tools --> install_sh
    build_tools --> install_cmd
    build_tools --> test_script
    build_tools --> shared
    build_tools --> update_tracking
    build_tools --> check_wheels
```

**Sources:** [doc/developers/contributing.rst:596-623](), [build_tools/circle/doc_min_dependencies_environment.yml:1-43](), [build_tools/update_environments_and_lock_files.py:106-213]()

### Environment Files and Lock File System

The build tools directory contains 27+ environment specifications for different CI configurations, platforms, and Python versions:

| File Pattern | Purpose | Example Files | Lock System |
|--------------|---------|---------------|-------------|
| `build_tools/azure/*.yml` | Conda environment specs for Azure Pipelines | `pylatest_conda_forge_mkl_linux-64_environment.yml`, `pymin_conda_forge_openblas_min_dependencies_environment.yml` | Used across Linux, Windows, macOS |
| `build_tools/circle/*.yml` | Conda environment specs for CircleCI docs build | `doc_min_dependencies_environment.yml` [build_tools/circle/doc_min_dependencies_environment.yml:1-43](), `doc_environment.yml` [build_tools/circle/doc_environment.yml:1-43]() | Minimum dependency versions |
| `build_tools/*/*.lock` | Conda-lock files with exact pinned versions | `pylatest_conda_forge_mkl_linux-64_conda.lock` | Generated by `conda-lock`, ensures reproducible builds |
| `build_tools/*/*requirements.txt` | Pip requirements with pinned versions | `doc_requirements.txt` | For pip-only environments |

The `build_tools/update_environments_and_lock_files.py` script regenerates all environment files from `sklearn/_min_dependencies.py` constraints:

```bash
python build_tools/update_environments_and_lock_files.py
```

**Sources:** [doc/developers/contributing.rst:556-584](), [build_tools/update_environments_and_lock_files.py:1-449](), [sklearn/_min_dependencies.py:10-57]()

### Environment Configuration Examples

The system generates multiple environment configurations for different platforms and use cases:

| Environment | Platform | Purpose | Key Constraints |
|-------------|----------|---------|-----------------|
| `pylatest_conda_forge_mkl_linux-64` | Linux | Main CI testing | Latest versions, MKL BLAS |
| `pymin_conda_forge_openblas_min_dependencies` | Linux | Minimum version testing | All minimum versions |
| `doc_min_dependencies` | Linux | Documentation builds | Minimum doc dependencies |
| `pylatest_pip_scipy_dev` | Linux | Development testing | Development versions |

**Sources:** [build_tools/circle/doc_min_dependencies_environment.yml:1-43](), [build_tools/update_environments_and_lock_files.py:106-213]()

## Examples Directory

The `examples/` directory contains runnable Python scripts that demonstrate scikit-learn usage. These are executed by `sphinx-gallery` to generate the documentation's example gallery.

**examples/ Organization**

```
examples/
├── classification/
│   └── plot_*.py        # Classification examples
├── regression/
│   └── plot_*.py        # Regression examples
├── cluster/
│   └── plot_*.py        # Clustering examples
├── model_selection/
│   └── plot_*.py        # Cross-validation, search examples
├── preprocessing/
│   └── plot_*.py        # Data preprocessing examples
└── README.txt           # Gallery overview
```

Each example file follows the naming convention `plot_*.py` and includes:
- Narrative text as comments for `sphinx-gallery` to render
- Executable code demonstrating functionality
- Inline plots and outputs

**Sources:** [doc/developers/contributing.rst:746-750]()

## Configuration Files

Key configuration files at the repository root define project behavior and tool settings.

**Root Configuration Files**

```mermaid
graph TD
    configs["Root Configuration Files"]
    
    subgraph "Project Definition"
        pyproject["pyproject.toml<br/>[project], [build-system], [tool.*]"]
        min_deps["sklearn/_min_dependencies.py<br/>Version constraints"]
    end
    
    subgraph "CI/CD Configuration"
        azure_pipelines["azure-pipelines.yml<br/>Azure CI config"]
        circleci[".circleci/config.yml<br/>CircleCI config"]
        github_workflows[".github/workflows/*.yml<br/>GitHub Actions"]
    end
    
    subgraph "Code Quality"
        precommit[".pre-commit-config.yaml<br/>Git hooks config"]
        ruff_config["pyproject.toml [tool.ruff]<br/>Linter rules"]
        mypy_config["pyproject.toml [tool.mypy]<br/>Type checking"]
    end
    
    subgraph "Development Tools"
        makefile["Makefile<br/>Build shortcuts"]
        gitignore[".gitignore<br/>Git exclusions"]
        gitattributes[".gitattributes<br/>Git attributes"]
    end
    
    configs --> pyproject
    configs --> min_deps
    configs --> azure_pipelines
    configs --> circleci
    configs --> github_workflows
    configs --> precommit
    configs --> ruff_config
    configs --> mypy_config
    configs --> makefile
    configs --> gitignore
    configs --> gitattributes
```

**Sources:** [pyproject.toml:1-512](), [sklearn/_min_dependencies.py:1-75](), [doc/Makefile:1-28]()

### pyproject.toml Sections

The `pyproject.toml` file serves as the central PEP 518/621 configuration:

| Section | Purpose | Key Settings | Line Reference |
|---------|---------|--------------|----------------|
| `[project]` | Project metadata per PEP 621 | `name = "scikit-learn"`, `requires-python = ">=3.11"`, `dependencies = [...]` | [pyproject.toml:1-16]() |
| `[build-system]` | Build backend (PEP 517/518) | `build-backend = "mesonpy"`, `requires = ["meson-python", "Cython", "numpy"]` | [pyproject.toml:100-110]() |
| `[tool.pytest.ini_options]` | pytest configuration | `testpaths = "sklearn"`, `doctest_optionflags = "NORMALIZE_WHITESPACE ELLIPSIS"`, `addopts = "--color=yes"` | [pyproject.toml:112-119]() |
| `[tool.ruff]` | Ruff linter/formatter | `line-length = 88`, `extend-select = ["E501", "W", "I", "CPY001", "PGH", "RUF", "TID252"]`, per-file ignores | [pyproject.toml:134-192]() |
| `[tool.ruff.lint.flake8-tidy-imports]` | Import sorting | `ban-relative-imports = "all"` | [pyproject.toml:197-198]() |
| `[tool.mypy]` | Static type checker | `ignore_missing_imports = true`, `allow_redefinition = true` | [pyproject.toml:221-223]() |
| `[tool.cython-lint]` | Cython linter | `ignore = ["E501", "E731", "E741", "E721", "F841"]` | [pyproject.toml:230-234]() |

**Sources:** [pyproject.toml:1-16](), [pyproject.toml:100-110](), [pyproject.toml:112-119](), [pyproject.toml:134-192](), [pyproject.toml:197-198](), [pyproject.toml:221-223](), [pyproject.toml:230-234]()

## Dependency Management System

Scikit-learn implements a sophisticated dependency management system that centralizes version constraints and automates environment generation for different use cases.

### Centralized Version Management

The `sklearn/_min_dependencies.py` module defines the `dependent_packages` dictionary as the single source of truth for all version constraints:

```mermaid
graph TD
    MinDeps["sklearn/_min_dependencies.py<br/>dependent_packages dict"]
    
    subgraph "Version Categories"
        Core["Core dependencies<br/>numpy, scipy, joblib"]
        Build["Build dependencies<br/>cython, meson-python"]
        Testing["Testing dependencies<br/>pytest, mypy, ruff"]
        Docs["Documentation dependencies<br/>sphinx, numpydoc"]
        Optional["Optional dependencies<br/>matplotlib, pandas"]
    end
    
    subgraph "Usage Tags"
        InstallTag["install"]
        BuildTag["build"]
        TestTag["tests"]
        DocsTag["docs"]
        ExamplesTag["examples"]
    end
    
    MinDeps --> Core
    MinDeps --> Build
    MinDeps --> Testing
    MinDeps --> Docs
    MinDeps --> Optional
    
    Core --> InstallTag
    Build --> BuildTag
    Testing --> TestTag
    Docs --> DocsTag
    Optional --> ExamplesTag
```

**Sources:** [sklearn/_min_dependencies.py:10-57]()

### Automated Environment Generation

The `build_tools/update_environments_and_lock_files.py` script reads `dependent_packages` from `sklearn/_min_dependencies.py` and generates all environment files for CI configurations:

```python
# Key function in update_environments_and_lock_files.py
def get_package_with_constraint(package_name, build_metadata, uses):
    """
    Returns package specification with version constraint based on metadata.
    
    Parameters:
    - package_name: Package name from dependent_packages
    - build_metadata: Dict with 'platform', 'conda_forge', 'requirements'
    - uses: 'install', 'tests', 'docs', etc.
    """
```

This script generates configurations for:
- Azure Pipelines: Linux (x64, aarch64), Windows (x64), macOS (x64, arm64)
- CircleCI: Documentation builds with minimum dependencies
- Special builds: scipy-dev, free-threaded Python, Pyodide

```mermaid
graph TD
    UpdateScript["update_environments_and_lock_files.py"]
    BuildMetadata["build_metadata_list<br/>Environment specifications"]
    
    subgraph "Environment Types"
        CondaEnvs["Conda environments<br/>environment.yml files"]
        PipReqs["Pip requirements<br/>requirements.txt files"]
        LockFiles["Lock files<br/>Pinned versions"]
    end
    
    subgraph "Build Configurations"
        MainCI["main-ci<br/>Primary testing"]
        DocBuilds["docs<br/>Documentation builds"]
        MinDeps["min-deps<br/>Minimum versions"]
        SpecialBuilds["Special builds<br/>free-threaded, scipy-dev"]
    end
    
    UpdateScript --> BuildMetadata
    BuildMetadata --> CondaEnvs
    BuildMetadata --> PipReqs
    BuildMetadata --> LockFiles
    
    CondaEnvs --> MainCI
    CondaEnvs --> DocBuilds
    CondaEnvs --> MinDeps
    CondaEnvs --> SpecialBuilds
```

**Sources:** [build_tools/update_environments_and_lock_files.py:1-449](), [sklearn/_min_dependencies.py:10-57]()

### Environment Configuration Examples

The system generates multiple environment configurations for different platforms and use cases:

| Environment | Platform | Purpose | Key Constraints |
|-------------|----------|---------|-----------------|
| `pylatest_conda_forge_mkl_linux-64` | Linux | Main CI testing | Latest versions, MKL BLAS |
| `pymin_conda_forge_openblas_min_dependencies` | Linux | Minimum version testing | All minimum versions |
| `doc_min_dependencies` | Linux | Documentation builds | Minimum doc dependencies |
| `pylatest_pip_scipy_dev` | Linux | Development testing | Development versions |

**Sources:** [build_tools/circle/doc_min_dependencies_environment.yml:1-43](), [build_tools/update_environments_and_lock_files.py:106-213]()

## Development Tools and Quality Assurance

The project integrates multiple development tools through configuration in `pyproject.toml` and `.pre-commit-config.yaml`.

### Code Quality Tools

```mermaid
graph TD
    PreCommit[".pre-commit-config.yaml<br/>Git hooks"]
    
    subgraph "Linting and Formatting"
        Ruff["ruff<br/>Python linting & formatting"]
        CythonLint["cython-lint<br/>Cython code quality"]
        Prettier["prettier<br/>SCSS/JS formatting"]
    end
    
    subgraph "Type Checking"
        Mypy["mypy<br/>Static type analysis"]
    end
    
    subgraph "Basic Checks"
        PreCommitHooks["pre-commit-hooks<br/>YAML, EOF, whitespace"]
    end
    
    PreCommit --> Ruff
    PreCommit --> CythonLint
    PreCommit --> Prettier
    PreCommit --> Mypy
    PreCommit --> PreCommitHooks
```

**Sources:** [.pre-commit-config.yaml:1-34](), [pyproject.toml:134-192]()

### Tool Configuration Highlights

| Tool | Configuration | Purpose | File Reference |
|------|---------------|---------|----------------|
| **Ruff** | `line-length = 88`, rules: `E`, `W`, `F`, `I`, `CPY001`, `PGH`, `RUF` | Python linting and formatting, checks copyright headers | `[tool.ruff]` in [pyproject.toml:134-192]() |
| **MyPy** | `ignore_missing_imports = true`, `allow_redefinition = true` | Static type checking for type hints | `[tool.mypy]` in [pyproject.toml:221-223]() |
| **Pytest** | `testpaths = "sklearn"`, `doctest_optionflags = "NORMALIZE_WHITESPACE ELLIPSIS"`, `--import-mode=importlib` | Test execution with doctest support | `[tool.pytest.ini_options]` in [pyproject.toml:112-119]() |
| **Towncrier** | `directory = "doc/whats_new/upcoming_changes/"`, fragment types: `MajorFeature`, `Feature`, `Fix`, `API`, etc. | Automated changelog generation from RST fragments | `[tool.towncrier]` in [doc/conf.py:326-330]() |
| **Cython-lint** | Pre-commit hook for `.pyx` files | Linting Cython code | `.pre-commit-config.yaml` |

**Sources:** [pyproject.toml:134-192](), [pyproject.toml:221-223](), [pyproject.toml:112-119](), [doc/conf.py:326-330]()

### Release Management

The project uses `towncrier` for automated changelog generation, with changes categorized by type and module:

| Change Type | Description |
|-------------|-------------|
| `MajorFeature` | Significant new functionality |
| `Feature` | New features |
| `Enhancement` | Improvements to existing features |
| `Fix` | Bug fixes |
| `API` | API changes |
| `Efficiency` | Performance improvements |

**Sources:** [doc/conf.py:326-330]()

## Version and Release Information

The package version is defined in `sklearn/__init__.py` following PEP 440 conventions. The current development version is `1.8.dev0`, indicating active development toward version 1.8.

Release notes are managed through the `doc/whats_new/` directory structure, with automated generation via `towncrier` for upcoming releases.

**Sources:** [sklearn/__init__.py:45](), [doc/whats_new/older_versions.rst:1-35]()

---

# Page: Core Foundation & API Design

# Core Foundation & API Design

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
- [doc/developers/contributing.rst](doc/developers/contributing.rst)
- [doc/developers/develop.rst](doc/developers/develop.rst)
- [doc/developers/maintainer.rst.template](doc/developers/maintainer.rst.template)
- [doc/developers/tips.rst](doc/developers/tips.rst)
- [doc/install.rst](doc/install.rst)
- [doc/whats_new/_contributors.rst](doc/whats_new/_contributors.rst)
- [doc/whats_new/v1.3.rst](doc/whats_new/v1.3.rst)
- [maint_tools/bump-dependencies-versions.py](maint_tools/bump-dependencies-versions.py)
- [pyproject.toml](pyproject.toml)
- [sklearn/_min_dependencies.py](sklearn/_min_dependencies.py)
- [sklearn/base.py](sklearn/base.py)
- [sklearn/tests/test_base.py](sklearn/tests/test_base.py)
- [sklearn/utils/_tags.py](sklearn/utils/_tags.py)
- [sklearn/utils/tests/test_tags.py](sklearn/utils/tests/test_tags.py)

</details>



## Purpose and Scope

This document describes scikit-learn's foundational API design that all estimators must follow. It covers the `BaseEstimator` class and its core protocols, mixin classes that define estimator types, the tag system for declaring capabilities, and the validation framework that ensures API compliance. 

For specific validation utilities (data validation, array checking), see [Data Validation System](#2.2). For parameter constraint validation, see [Parameter Validation System](#2.4). For detailed testing of estimator compliance, see [Estimator Validation and Testing](#2.3).

---

## BaseEstimator: The Foundation Class

All scikit-learn estimators inherit from `BaseEstimator`, which provides the fundamental API that enables interoperability with meta-estimators like `Pipeline` and `GridSearchCV`. The class implements essential protocols for parameter management, cloning, serialization, and capability declaration.

**Core Design Principle**: Estimator `__init__` methods must only store parameters as attributes without performing any logic or validation. All computation happens in `fit()`.

### BaseEstimator Class Diagram

```mermaid
classDiagram
    class BaseEstimator {
        +get_params(deep=True) dict
        +set_params(**params) self
        +__sklearn_clone__() BaseEstimator
        +__sklearn_tags__() Tags
        +_validate_params() None
        +__getstate__() dict
        +__setstate__(state) None
        +__repr__() str
        -_get_param_names() list
        -_get_params_html() ParamsDict
    }
    
    class ClassifierMixin {
        +score(X, y, sample_weight) float
        +__sklearn_tags__() Tags
    }
    
    class RegressorMixin {
        +score(X, y, sample_weight) float
        +__sklearn_tags__() Tags
    }
    
    class TransformerMixin {
        +fit_transform(X, y) array
        +__sklearn_tags__() Tags
    }
    
    class ClusterMixin {
        +fit_predict(X, y) array
        +__sklearn_tags__() Tags
    }
    
    BaseEstimator <|-- ClassifierMixin
    BaseEstimator <|-- RegressorMixin
    BaseEstimator <|-- TransformerMixin
    BaseEstimator <|-- ClusterMixin
    
    note for BaseEstimator "Defined in sklearn/base.py:165-497\nProvides parameter introspection,\ncloning, and validation"
```

**Sources**: [sklearn/base.py:165-497]()

---

## Parameter Management: get_params and set_params

The `get_params()` and `set_params()` methods enable parameter introspection and modification, which is critical for hyperparameter tuning with `GridSearchCV` and meta-estimators.

### Parameter Management Flow

```mermaid
graph TB
    Init["__init__(param1=1, param2=2)"]
    Store["Store params as attributes<br/>self.param1 = param1<br/>self.param2 = param2"]
    GetParams["get_params(deep=True)"]
    Introspect["Introspect __init__ signature<br/>via _get_param_names()"]
    CollectShallow["Collect shallow params<br/>{'param1': 1, 'param2': 2}"]
    CollectDeep["Recursively collect<br/>nested estimator params<br/>{'param1__subparam': value}"]
    SetParams["set_params(**params)"]
    Validate["Validate param names<br/>against get_params()"]
    UpdateShallow["Update shallow params<br/>setattr(self, key, value)"]
    UpdateNested["Recursively update<br/>nested estimator params<br/>via nested.set_params()"]
    
    Init --> Store
    GetParams --> Introspect
    Introspect --> CollectShallow
    CollectShallow --> CollectDeep
    SetParams --> Validate
    Validate --> UpdateShallow
    Validate --> UpdateNested
    
    note1["Deep=True enables nested<br/>parameter access with<br/>double underscore notation:<br/>'estimator__C'"]
    note2["Used by GridSearchCV to<br/>set parameters during<br/>hyperparameter search"]
    
    CollectDeep -.-> note1
    SetParams -.-> note2
```

**Key Implementation Details**:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `_get_param_names()` | Extract parameter names from `__init__` signature | [sklearn/base.py:210-238]() |
| `get_params(deep=True)` | Return dict of parameter name → value mappings | [sklearn/base.py:240-262]() |
| `set_params(**params)` | Set estimator parameters, supporting nested notation | [sklearn/base.py:338-380]() |

**Nested Parameter Convention**: For meta-estimators containing sub-estimators, use double underscore (`__`) to access nested parameters: `"estimator__C"` accesses `estimator.C`.

**Sources**: [sklearn/base.py:210-380](), [doc/developers/develop.rst:353-412]()

---

## Cloning Protocol

The `clone()` function creates a new unfitted estimator with the same parameters but without fitted attributes. This is essential for cross-validation and hyperparameter search where the same estimator configuration must be fitted multiple times on different data.

### Clone Implementation Flow

```mermaid
graph TB
    CloneCall["clone(estimator)"]
    CheckProtocol["Check for<br/>__sklearn_clone__<br/>method"]
    CustomClone["Call estimator.<br/>__sklearn_clone__()"]
    DefaultClone["_clone_parametrized(estimator)"]
    GetParams["estimator.get_params(deep=False)"]
    CloneParams["Recursively clone<br/>nested estimators"]
    Constructor["klass(**new_params)"]
    CopyMetadata["Copy _metadata_request<br/>and _sklearn_output_config"]
    ValidateClone["Verify params match<br/>via get_params()"]
    ReturnClone["Return unfitted clone"]
    
    CloneCall --> CheckProtocol
    CheckProtocol -->|exists| CustomClone
    CheckProtocol -->|missing| DefaultClone
    DefaultClone --> GetParams
    GetParams --> CloneParams
    CloneParams --> Constructor
    Constructor --> CopyMetadata
    CopyMetadata --> ValidateClone
    ValidateClone --> ReturnClone
    CustomClone --> ReturnClone
    
    note1["Custom protocol allows<br/>special behavior like<br/>FrozenEstimator returning self"]
    note2["Only constructor params<br/>are cloned, not fitted<br/>attributes ending in _"]
    
    CustomClone -.-> note1
    GetParams -.-> note2
```

**Clone Function Signature**:
```python
def clone(estimator, *, safe=True)
```

**Custom Clone Protocol**: Estimators can implement `__sklearn_clone__()` to customize cloning behavior. For example, `FrozenEstimator` returns `self` to preserve fitted state [sklearn/base.py:95-97]().

**Sources**: [sklearn/base.py:46-162](), [sklearn/tests/test_base.py:131-245]()

---

## Tags System: Capability Declaration

The tags system allows estimators to declare their capabilities, constraints, and expected behavior through the `__sklearn_tags__()` method. Tags replace the older `_more_tags()` pattern and provide structured metadata.

### Tags Hierarchy

```mermaid
classDiagram
    class Tags {
        +estimator_type: str | None
        +target_tags: TargetTags
        +transformer_tags: TransformerTags | None
        +classifier_tags: ClassifierTags | None
        +regressor_tags: RegressorTags | None
        +input_tags: InputTags
        +array_api_support: bool
        +no_validation: bool
        +non_deterministic: bool
        +requires_fit: bool
        +_skip_test: bool
    }
    
    class TargetTags {
        +required: bool
        +one_d_labels: bool
        +two_d_labels: bool
        +positive_only: bool
        +multi_output: bool
        +single_output: bool
    }
    
    class InputTags {
        +one_d_array: bool
        +two_d_array: bool
        +three_d_array: bool
        +sparse: bool
        +categorical: bool
        +string: bool
        +dict: bool
        +positive_only: bool
        +allow_nan: bool
        +pairwise: bool
    }
    
    class TransformerTags {
        +preserves_dtype: list
    }
    
    class ClassifierTags {
        +poor_score: bool
        +multi_class: bool
        +multi_label: bool
    }
    
    class RegressorTags {
        +poor_score: bool
        +multi_label: bool
    }
    
    Tags *-- TargetTags
    Tags *-- InputTags
    Tags o-- TransformerTags
    Tags o-- ClassifierTags
    Tags o-- RegressorTags
    
    note for Tags "Base tags defined in<br/>BaseEstimator.__sklearn_tags__()<br/>at sklearn/base.py:475-482"
```

**Tag Override Pattern**:
```python
def __sklearn_tags__(self):
    tags = super().__sklearn_tags__()
    tags.input_tags.allow_nan = True
    return tags
```

**Common Tags**:

| Tag | Purpose | Default |
|-----|---------|---------|
| `estimator_type` | Type: "classifier", "regressor", "transformer", "clusterer" | `None` |
| `target_tags.required` | Whether `fit(X, y)` requires `y` | `False` |
| `input_tags.allow_nan` | Can handle NaN values in input | `False` |
| `input_tags.sparse` | Can handle sparse matrices | Inferred |
| `array_api_support` | Supports Array API backends | `False` |

**Sources**: [sklearn/base.py:475-482](), [sklearn/utils/_tags.py:28-100]()

---

## Mixin Classes: Defining Estimator Types

Mixins provide default implementations for type-specific behavior. They set appropriate tags and implement default `score()` methods.

### Mixin Responsibilities

```mermaid
graph LR
    subgraph "ClassifierMixin"
        CM_Tags["Sets estimator_type='classifier'<br/>Sets target_tags.required=True"]
        CM_Score["score() uses accuracy_score"]
    end
    
    subgraph "RegressorMixin"
        RM_Tags["Sets estimator_type='regressor'<br/>Sets target_tags.required=True"]
        RM_Score["score() uses r2_score"]
    end
    
    subgraph "TransformerMixin"
        TM_Tags["Sets estimator_type='transformer'"]
        TM_FitTransform["fit_transform() calls<br/>fit().transform()"]
    end
    
    subgraph "ClusterMixin"
        CLM_Tags["Sets estimator_type='clusterer'"]
        CLM_FitPredict["fit_predict() calls<br/>fit().predict()"]
    end
    
    BaseEstimator --> ClassifierMixin
    BaseEstimator --> RegressorMixin
    BaseEstimator --> TransformerMixin
    BaseEstimator --> ClusterMixin
```

**Mixin Inheritance Order**: Always place mixins on the left and `BaseEstimator` on the right for correct Method Resolution Order (MRO):

```python
class MyClassifier(ClassifierMixin, BaseEstimator):  # CORRECT
    ...
```

**Mixin Implementations**:

| Mixin | Location | Key Methods |
|-------|----------|-------------|
| `ClassifierMixin` | [sklearn/base.py:499-567]() | `score()` → `accuracy_score` |
| `RegressorMixin` | [sklearn/base.py:569-649]() | `score()` → `r2_score` |
| `TransformerMixin` | [sklearn/base.py:651-807]() | `fit_transform()`, `set_output()` |
| `ClusterMixin` | [sklearn/base.py:871-957]() | `fit_predict()` |

**Sources**: [sklearn/base.py:499-967](), [doc/developers/develop.rst:434-459]()

---

## Parameter Validation: _validate_params

The `_validate_params()` method validates constructor parameters against constraints defined in `_parameter_constraints`. This separates validation logic from `__init__`, allowing the same validation to work with `set_params()`.

### Parameter Validation Architecture

```mermaid
graph TB
    Constructor["__init__(param1, param2)<br/>Stores params only,<br/>no validation"]
    Fit["fit(X, y)"]
    ValidateParams["_validate_params()"]
    Constraints["_parameter_constraints<br/>class attribute"]
    CheckType["Check parameter types<br/>via validate_parameter_constraints"]
    CheckValues["Check parameter values<br/>against Interval, StrOptions"]
    RaiseError["Raise InvalidParameterError<br/>with helpful message"]
    ProceedFit["Proceed with fitting"]
    
    Constructor --> Fit
    Fit --> ValidateParams
    ValidateParams --> Constraints
    Constraints --> CheckType
    CheckType --> CheckValues
    CheckValues -->|valid| ProceedFit
    CheckValues -->|invalid| RaiseError
    
    note1["Constraints defined<br/>per-estimator as:<br/>_parameter_constraints = {<br/>  'param': [Interval(...)]<br/>}"]
    note2["Called automatically<br/>in fit() before<br/>any computation"]
    
    Constraints -.-> note1
    ValidateParams -.-> note2
```

**Example Parameter Constraints**:
```python
class MyEstimator(BaseEstimator):
    _parameter_constraints = {
        "alpha": [Interval(numbers.Real, 0, None, closed="left")],
        "solver": [StrOptions({"lbfgs", "saga"})],
    }
```

For detailed information on constraint types and the validation system, see [Parameter Validation System](#2.4).

**Sources**: [sklearn/base.py:484-496](), [sklearn/utils/_param_validation.py:25-80]()

---

## Estimator Validation Framework

The validation framework ensures estimators comply with scikit-learn's API through automated testing. It consists of `check_estimator()` and `parametrize_with_checks()`.

### Validation Framework Architecture

```mermaid
graph TB
    subgraph "Public API"
        CheckEstimator["check_estimator(estimator)<br/>Run all checks,<br/>return results"]
        Parametrize["parametrize_with_checks(estimators)<br/>pytest decorator"]
    end
    
    subgraph "Core Generator"
        Generator["estimator_checks_generator(estimator)<br/>Yield (estimator, check) pairs"]
        YieldAPI["_yield_api_checks(estimator)"]
        YieldLegacy["_yield_all_checks(estimator)"]
    end
    
    CheckEstimator --> Generator
    Parametrize --> Generator
    Generator --> YieldAPI
    Generator --> YieldLegacy
```

**Usage Patterns**:

**Direct Validation**:
```python
from sklearn.utils.estimator_checks import check_estimator
check_estimator(MyEstimator())
```

For details, see [Estimator Validation and Testing](#2.3).

**Sources**: [sklearn/utils/estimator_checks.py:513-917](), [sklearn/tests/test_base.py:131-245]()

---

## Universal Attributes

Certain attributes are set automatically across all estimators for consistency.

### Standard Fitted Attributes

| Attribute | Type | Purpose | Set By |
|-----------|------|---------|--------|
| `n_features_in_` | int | Number of features seen during `fit` | `validate_data()` |
| `feature_names_in_` | ndarray | Feature names if input was DataFrame | `validate_data()` |

**Fitted Attribute Convention**: All attributes learned from data must end with a single underscore (`_`). This distinguishes them from constructor parameters.

**Sources**: [doc/developers/develop.rst:237-252](), [sklearn/utils/validation.py:40-43]()

---

## Integration with Meta-Estimators

The BaseEstimator protocol enables seamless integration with meta-estimators:

### Meta-Estimator Integration Points

```mermaid
graph LR
    subgraph "Pipeline"
        P_Clone["clone() each step"]
        P_GetParams["get_params(deep=True)<br/>for nested access"]
        P_SetParams["set_params()<br/>with __ notation"]
    end
    
    subgraph "GridSearchCV"
        G_Clone["clone() base estimator"]
        G_SetParams["set_params()<br/>for each param combo"]
        G_Score["score()<br/>for evaluation"]
    end
    
    BaseEstimator --> P_Clone
    BaseEstimator --> G_Clone
```

**Key Integration Points**:
1. `clone()` for creating independent copies
2. `get_params(deep=True)` for nested parameter access
3. `set_params()` for hyperparameter tuning
4. `fit()` returns `self` for method chaining

**Sources**: [sklearn/base.py:46-162](), [doc/developers/develop.rst:25-31]()

---

# Page: BaseEstimator and Core Interfaces

# BaseEstimator and Core Interfaces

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
- [doc/developers/contributing.rst](doc/developers/contributing.rst)
- [doc/developers/develop.rst](doc/developers/develop.rst)
- [doc/developers/maintainer.rst.template](doc/developers/maintainer.rst.template)
- [doc/developers/tips.rst](doc/developers/tips.rst)
- [doc/install.rst](doc/install.rst)
- [doc/whats_new/_contributors.rst](doc/whats_new/_contributors.rst)
- [doc/whats_new/v1.3.rst](doc/whats_new/v1.3.rst)
- [maint_tools/bump-dependencies-versions.py](maint_tools/bump-dependencies-versions.py)
- [pyproject.toml](pyproject.toml)
- [sklearn/_min_dependencies.py](sklearn/_min_dependencies.py)
- [sklearn/base.py](sklearn/base.py)
- [sklearn/tests/test_base.py](sklearn/tests/test_base.py)
- [sklearn/utils/_tags.py](sklearn/utils/_tags.py)
- [sklearn/utils/metaestimators.py](sklearn/utils/metaestimators.py)
- [sklearn/utils/tests/test_metaestimators.py](sklearn/utils/tests/test_metaestimators.py)
- [sklearn/utils/tests/test_tags.py](sklearn/utils/tests/test_tags.py)

</details>



This document covers the foundational `BaseEstimator` class, core interface mixins, and the estimator validation framework that ensures API consistency across all scikit-learn estimators. For information about data validation and input checking, see [Data Validation System](#2.2). For details about API parameter validation and testing utilities, see [Estimator Validation and Testing](#2.3).

## Purpose and Scope

The `BaseEstimator` class serves as the foundation for all scikit-learn estimators, providing essential functionality for parameter management, object representation, cloning, and metadata handling. The core interface mixins (`ClassifierMixin`, `RegressorMixin`, `TransformerMixin`, etc.) define specialized APIs for different types of machine learning tasks. The estimator validation framework ensures that all estimators conform to scikit-learn's API conventions through comprehensive automated testing.

## BaseEstimator: The Foundation Class

### Class Structure and Inheritance

`BaseEstimator` is defined in [sklearn/base.py:165]() and serves as the root class for all estimators in scikit-learn. The class definition is:

```python
class BaseEstimator(ReprHTMLMixin, _HTMLDocumentationLinkMixin, _MetadataRequester)
```

**Inheritance Hierarchy and Mixin System**

```mermaid
graph TB
    BaseEstimator["BaseEstimator<br/>sklearn/base.py:165"]
    
    BaseEstimator -.inherits.-> ReprHTMLMixin["ReprHTMLMixin<br/>sklearn/utils/_repr_html/base.py"]
    BaseEstimator -.inherits.-> HTMLDocMixin["_HTMLDocumentationLinkMixin<br/>sklearn/utils/_repr_html/base.py"]
    BaseEstimator -.inherits.-> MetadataRequester["_MetadataRequester<br/>sklearn/utils/_metadata_requests.py"]
    
    ClassifierMixin["ClassifierMixin<br/>sklearn/base.py:649"]
    RegressorMixin["RegressorMixin<br/>sklearn/base.py:792"]
    TransformerMixin["TransformerMixin<br/>sklearn/base.py:875"]
    ClusterMixin["ClusterMixin<br/>sklearn/base.py:840"]
    OutlierMixin["OutlierMixin<br/>sklearn/base.py:860"]
    
    LogisticRegression["LogisticRegression<br/>sklearn/linear_model"]
    LogisticRegression -.inherits.-> ClassifierMixin
    LogisticRegression -.inherits.-> BaseEstimator
    
    StandardScaler["StandardScaler<br/>sklearn/preprocessing"]
    StandardScaler -.inherits.-> TransformerMixin
    StandardScaler -.inherits.-> BaseEstimator
    
    Pipeline["Pipeline<br/>sklearn/pipeline.py"]
    Pipeline -.inherits.-> BaseEstimator
```

**Implementation Constraints**:
- All parameters must be specified in `__init__` as explicit keyword arguments [sklearn/base.py:182-184]().
- `__init__` should contain no logic; validation is postponed until `fit` or via the parameter validation system [doc/developers/develop.rst:132-154]().
- Every keyword argument in `__init__` must correspond to an attribute on the instance [doc/developers/develop.rst:126-129]().

Sources: [sklearn/base.py:165-198](), [sklearn/base.py:649-789](), [sklearn/base.py:792-838](), [sklearn/base.py:840-858](), [sklearn/base.py:860-873](), [sklearn/base.py:875-1109](), [doc/developers/develop.rst:100-154]()

### Core Parameter Management

The `BaseEstimator` class provides the fundamental parameter management system that enables hyperparameter optimization and model serialization.

**Parameter Management Methods**

| Method | Location | Purpose | Key Features |
|--------|----------|---------|--------------|
| `get_params(deep=True)` | [sklearn/base.py:212-240]() | Retrieve estimator parameters | Supports nested parameter access with `__` syntax for meta-estimators [sklearn/base.py:231](). |
| `set_params(**params)` | [sklearn/base.py:242-305]() | Set estimator parameters | Validates parameter names, enables hyperparameter tuning [sklearn/base.py:255-265](). |
| `_get_param_names()` | [sklearn/base.py:179-210]() | Extract parameter names from `__init__` | Uses `inspect.signature` to discover valid parameters [sklearn/base.py:195](). |

**Parameter Access Flow**

```mermaid
graph TB
    init["__init__(param1, param2, ...)"]
    init --> signature["inspect.signature(__init__)"]
    
    signature --> _get_param_names["_get_param_names()<br/>base.py:179"]
    _get_param_names --> param_list["['param1', 'param2', ...]"]
    
    get_params["get_params(deep=True)<br/>base.py:212"]
    get_params --> check_deep{"deep==True?"}
    check_deep -->|Yes| recurse["Recursively get params<br/>from sub-estimators"]
    check_deep -->|No| shallow["Return shallow params"]
    recurse --> params_dict["{'param1': value1,<br/>'sub_est__param': value2}"]
    shallow --> params_dict
    
    set_params["set_params(**params)<br/>base.py:242"]
    set_params --> parse_nested{"Parse '__' separators"}
    parse_nested --> set_nested["setattr on sub-estimator"]
    parse_nested --> set_direct["setattr on self"]
```

Sources: [sklearn/base.py:179-210](), [sklearn/base.py:212-240](), [sklearn/base.py:242-305]()

### Cloning and Serialization

The cloning mechanism ensures that estimators can be safely copied for cross-validation without sharing fitted state or data references.

**Clone Function and Protocol**

The main entry point is the `clone(estimator, safe=True)` function at [sklearn/base.py:46-97]().

```mermaid
graph TB
    clone["clone(estimator, safe=True)<br/>base.py:46"]
    clone --> check_protocol{"hasattr(estimator,<br/>'__sklearn_clone__')?"}
    
    check_protocol -->|Yes| custom["estimator.__sklearn_clone__()"]
    check_protocol -->|No| default["_clone_parametrized(estimator)<br/>base.py:100"]
    
    default --> type_check{"type(estimator)?"}
    type_check -->|dict/list/set| clone_container["Clone each element"]
    type_check -->|estimator| clone_est["Clone estimator"]
    
    clone_est --> get_params["get_params(deep=False)"]
    get_params --> new_klass["klass(**new_params)<br/>Create new instance"]
    
    new_klass --> copy_meta["Copy _metadata_request"]
    copy_meta --> verify["Verify params match<br/>RuntimeError if not"]
```

**Serialization and Versioning**:
`BaseEstimator` implements `__getstate__` [sklearn/base.py:370-394]() and `__setstate__` [sklearn/base.py:412-436](). During unpickling, it issues an `InconsistentVersionWarning` if the version of scikit-learn used to pickle the object differs from the current version [sklearn/base.py:421-427]().

Sources: [sklearn/base.py:46-162](), [sklearn/base.py:370-436]()

## Core Interface Mixins

Mixins define specialized APIs for different types of machine learning tasks.

### ClassifierMixin
Located at [sklearn/base.py:649-789](), it provides the standard interface for classification.
- **`score(X, y, sample_weight=None)`**: Uses `accuracy_score` from `sklearn.metrics` [sklearn/base.py:668-713]().
- **Tags**: Defines `requires_y=True` [sklearn/base.py:787]().

### RegressorMixin
Located at [sklearn/base.py:792-838](), it defines the interface for regression.
- **`score(X, y, sample_weight=None)`**: Uses `r2_score` from `sklearn.metrics` [sklearn/base.py:811-835]().
- **Tags**: Defines `requires_y=True` [sklearn/base.py:837]().

### TransformerMixin
Located at [sklearn/base.py:875-1109](), it provides the interface for data transformation.
- **`fit_transform(X, y=None, **fit_params)`**: Default implementation calls `fit(X, y).transform(X)` [sklearn/base.py:925-950]().
- **`set_output(*, transform=None)`**: Configures the output container (e.g., pandas DataFrame) [sklearn/base.py:1147-1197]().

Sources: [sklearn/base.py:649-1109](), [sklearn/base.py:1147-1197]()

## The Tag System

The tag system allows estimators to declare their capabilities (e.g., handling of NaNs, sparse data support) through structured metadata.

**Tag Structure**:
Estimators define tags via the `__sklearn_tags__` method [sklearn/base.py:438-644](). This returns a `Tags` object containing:
- **`input_tags`**: `allow_nan`, `sparse`, `pairwise`, etc. [sklearn/utils/_tags.py:108-146]().
- **`target_tags`**: `required`, `multi_output`, etc. [sklearn/utils/_tags.py:150-176]().
- **`classifier_tags`** / **`regressor_tags`**: Task-specific metadata [sklearn/utils/_tags.py:180-218]().

**Example Implementation**:
```python
def __sklearn_tags__(self):
    tags = super().__sklearn_tags__()
    tags.input_tags.allow_nan = True
    return tags
```
[sklearn/tests/test_base.py:64-67]()

Sources: [sklearn/base.py:438-644](), [sklearn/utils/_tags.py:108-218](), [sklearn/tests/test_base.py:64-67]()

---

# Page: Data Validation System

# Data Validation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/whats_new/v1.1.rst](doc/whats_new/v1.1.rst)
- [doc/whats_new/v1.2.rst](doc/whats_new/v1.2.rst)
- [sklearn/cluster/_hierarchical_fast.pyx](sklearn/cluster/_hierarchical_fast.pyx)
- [sklearn/feature_extraction/_hashing_fast.pyx](sklearn/feature_extraction/_hashing_fast.pyx)
- [sklearn/utils/_typedefs.pxd](sklearn/utils/_typedefs.pxd)
- [sklearn/utils/_typedefs.pyx](sklearn/utils/_typedefs.pyx)
- [sklearn/utils/_vector_sentinel.pxd](sklearn/utils/_vector_sentinel.pxd)
- [sklearn/utils/_vector_sentinel.pyx](sklearn/utils/_vector_sentinel.pyx)
- [sklearn/utils/sparsefuncs.py](sklearn/utils/sparsefuncs.py)
- [sklearn/utils/sparsefuncs_fast.pyx](sklearn/utils/sparsefuncs_fast.pyx)
- [sklearn/utils/tests/test_sparsefuncs.py](sklearn/utils/tests/test_sparsefuncs.py)
- [sklearn/utils/tests/test_typedefs.py](sklearn/utils/tests/test_typedefs.py)
- [sklearn/utils/tests/test_validation.py](sklearn/utils/tests/test_validation.py)
- [sklearn/utils/validation.py](sklearn/utils/validation.py)

</details>



## Purpose and Scope

This document describes scikit-learn's data validation system, which ensures input data integrity and consistency across all estimators. The validation system provides utilities to check array shapes, data types, finiteness, and other properties before algorithms process the data.

For parameter validation (validating constructor and method parameters), see [Parameter Validation System](#2.4). For testing estimator compliance with scikit-learn's API, see [Estimator Validation and Testing](#2.3). For the base estimator interface that uses these validation utilities, see [BaseEstimator and Core Interfaces](#2.1).

## Core Validation Architecture

The data validation system is organized around three primary layers: low-level finiteness checking, array validation and conversion, and high-level estimator validation helpers.

Title: Data Validation Flow
```mermaid
graph TD
    UserData["User Input Data<br/>(arrays, DataFrames, sparse matrices)"]
    
    EstimatorFit["Estimator.fit(X, y)"]
    
    subgraph "High-Level Validation"
        ValidateData["validate_data()<br/>[validation.py:91]"]
        CheckXY["check_X_y()<br/>[validation.py:33]"]
    end
    
    subgraph "Mid-Level Array Validation"
        CheckArray["check_array()<br/>[validation.py:31]"]
        CheckConsistent["check_consistent_length()<br/>[validation.py:83]"]
        EnsureSparse["_ensure_sparse_format()"]
    end
    
    subgraph "Low-Level Finiteness Checks"
        AssertFinite["assert_all_finite()<br/>[validation.py:189]"]
        AssertAllFinitePriv["_assert_all_finite()<br/>[validation.py:107]"]
        AssertElementWise["_assert_all_finite_element_wise()<br/>[validation.py:147]"]
        CyIsFinite["cy_isfinite()<br/>[isfinite.py]"]
    end
    
    subgraph "Metadata Tracking"
        SetNFeatures["Set n_features_in_"]
        SetFeatureNames["Set feature_names_in_"]
    end
    
    UserData --> EstimatorFit
    EstimatorFit --> ValidateData
    EstimatorFit --> CheckXY
    
    ValidateData --> CheckArray
    CheckXY --> CheckArray
    CheckXY --> CheckConsistent
    
    CheckArray --> EnsureSparse
    CheckArray --> AssertFinite
    
    AssertFinite --> AssertAllFinitePriv
    AssertAllFinitePriv --> AssertElementWise
    AssertElementWise --> CyIsFinite
    
    ValidateData --> SetNFeatures
    ValidateData --> SetFeatureNames
```
**Sources:** [sklearn/utils/validation.py:1-92](), [sklearn/utils/validation.py:107-228]()

## Primary Validation Functions

### check_array

The `check_array` function is the workhorse of the validation system, performing comprehensive validation and conversion of array-like inputs.

**Key Responsibilities:**
- Convert various input types (lists, DataFrames, sparse matrices) to NumPy arrays or sparse matrices.
- Validate and enforce data types (e.g., `FLOAT_DTYPES` [sklearn/utils/validation.py:41]()).
- Check for finite values (NaN, infinity) using `assert_all_finite`.
- Ensure proper array shape and dimensions (e.g., `ensure_2d`).
- Handle sparse matrix format conversions (CSR, CSC, etc.).

**Common Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `accept_sparse` | bool, str, list | Controls sparse matrix acceptance and format. |
| `dtype` | str, type, list | Enforces or converts to specific data type. |
| `order` | {'C', 'F'} | Memory layout (C-contiguous or Fortran). |
| `copy` | bool | Whether to force a copy of input data. |
| `ensure_all_finite` | bool, 'allow-nan' | Finiteness checking behavior. |
| `ensure_2d` | bool | Require 2D array. |

**Sources:** [sklearn/utils/validation.py:31-92](), [sklearn/utils/validation.py:1110-1268]()

### assert_all_finite

The `assert_all_finite` function validates that arrays contain only finite values, with optimized implementations for performance.

Title: Finiteness Validation Logic
```mermaid
graph LR
    Input["Input Array X"]
    
    CheckConfig["Check assume_finite<br/>config setting"]
    
    FastCheck["Fast O(n) check:<br/>xp.isfinite(xp.sum(X))"]
    
    SlowCheck["Detailed check:<br/>cy_isfinite() or<br/>xp.isinf/isnan"]
    
    ReturnOK["Return<br/>(validation passed)"]
    
    RaiseError["Raise ValueError<br/>with detailed message"]
    
    Input --> CheckConfig
    CheckConfig -->|"assume_finite=True"| ReturnOK
    CheckConfig -->|"assume_finite=False"| FastCheck
    
    FastCheck -->|"Sum is finite"| ReturnOK
    FastCheck -->|"Sum not finite"| SlowCheck
    
    SlowCheck -->|"All finite"| ReturnOK
    SlowCheck -->|"Has NaN/inf"| RaiseError
```

**Performance Optimizations:**
1. **First-pass check** [sklearn/utils/validation.py:132-135](): Uses `xp.isfinite(xp.sum(X))` for O(n) time detection.
2. **Cython implementation** [sklearn/utils/validation.py:151-157](): Fast element-wise checking for float32/float64 contiguous arrays using `cy_isfinite`.
3. **Dtype-aware tolerances**: Validation of matrices (like Gram matrices) uses tolerances sensitive to the data type [doc/whats_new/v1.1.rst:105-106]().

**Sources:** [sklearn/utils/validation.py:107-186](), [sklearn/utils/validation.py:189-228]()

### validate_data

The `validate_data` function is the primary validation entry point for estimators, combining array validation with metadata tracking.

Title: validate_data Execution Flow
```mermaid
graph TD
    EstimatorFit["estimator.fit(X, y)"]
    
    ValidateData["validate_data()"]
    
    CheckReset["reset=True?<br/>(first fit call)"]
    
    ResetAttrs["Clear fitted attributes:<br/>n_features_in_,<br/>feature_names_in_"]
    
    CallCheckArray["call check_array(X)"]
    
    StoreNFeatures["Store n_features_in_<br/>= X.shape[1]"]
    
    ExtractNames["Extract feature_names_in_<br/>(from DataFrame columns)"]
    
    ValidateNFeatures["Validate n_features matches<br/>if already fitted"]
    
    ReturnX["Return validated X"]
    
    EstimatorFit --> ValidateData
    ValidateData --> CheckReset
    
    CheckReset -->|"Yes"| ResetAttrs
    CheckReset -->|"No"| ValidateNFeatures
    
    ResetAttrs --> CallCheckArray
    ValidateNFeatures --> CallCheckArray
    
    CallCheckArray --> StoreNFeatures
    StoreNFeatures --> ExtractNames
    ExtractNames --> ReturnX
```

**Metadata Tracked:**
- `n_features_in_`: Number of features seen during `fit`.
- `feature_names_in_`: Feature names extracted via `_check_feature_names_in` [sklearn/utils/validation.py:68]().

**Sources:** [sklearn/utils/validation.py:91-92](), [sklearn/utils/validation.py:662-880]()

## Finiteness Checking Implementation

The finiteness checking system has multiple implementation paths optimized for different data types and configurations.

### Checking Strategy

Title: Assert All Finite Implementation
```mermaid
graph TD
    Start["_assert_all_finite(X)"]
    
    ConfigCheck["Check global config:<br/>assume_finite?"]
    
    ObjectCheck["dtype == object?"]
    
    ObjectNaN["Check with<br/>_object_dtype_isnan()"]
    
    FloatCheck["Is float/complex dtype?"]
    
    Return["Return<br/>(validation passed)"]
    
    FastSum["First pass:<br/>isfinite(sum(X))"]
    
    ElementWise["_assert_all_finite_element_wise()"]
    
    UseCython["Use cy_isfinite?<br/>(float32/64, contiguous)"]
    
    CythonCheck["cy_isfinite(X.ravel())"]
    
    ArrayAPICheck["xp.isinf(X)<br/>xp.isnan(X)"]
    
    ProcessResult["Check results<br/>and raise if needed"]
    
    Start --> ConfigCheck
    ConfigCheck -->|"True"| Return
    ConfigCheck -->|"False"| ObjectCheck
    
    ObjectCheck -->|"Yes & !allow_nan"| ObjectNaN
    ObjectCheck -->|"No"| FloatCheck
    
    ObjectNaN --> Return
    
    FloatCheck -->|"No"| Return
    FloatCheck -->|"Yes"| FastSum
    
    FastSum -->|"isfinite"| Return
    FastSum -->|"not finite"| ElementWise
    
    ElementWise --> UseCython
    
    UseCython -->|"Yes"| CythonCheck
    UseCython -->|"No"| ArrayAPICheck
    
    CythonCheck --> ProcessResult
    ArrayAPICheck --> ProcessResult
    
    ProcessResult --> Return
```

**Sources:** [sklearn/utils/validation.py:107-186]()

### Error Messages

The validation system provides informative error messages with context-specific guidance:

**For NaN values in input X** [sklearn/utils/validation.py:169-185]():
```
Input contains NaN.
{estimator_name} does not accept missing values encoded as NaN natively. 
For supervised learning, you might want to consider 
sklearn.ensemble.HistGradientBoostingClassifier and Regressor...
```

**For infinity values** [sklearn/utils/validation.py:165-166]():
```
Input contains infinity or a value too large for {msg_dtype!r}.
```

**Sources:** [sklearn/utils/validation.py:147-186]()

## Data Type Conversion

The validation system handles various input types and converts them to standardized formats.

### Supported Input Types

| Input Type | Handling | Key Functions |
|------------|----------|---------------|
| NumPy array | Direct validation, possible copy/conversion | `check_array` |
| pandas DataFrame | Extract values, store column names | `_check_feature_names_in` |
| scipy sparse matrix | Format conversion (CSR, CSC, etc.) | `_ensure_sparse_format` |
| Array API arrays | Namespace detection and handling | `get_namespace` |
| Python lists | Convert to NumPy array | `np.asarray` |

**Sources:** [sklearn/utils/validation.py:112-117](), [sklearn/utils/validation.py:990-1268]()

### Sparse Matrix Format Handling

The system supports CSR and CSC formats primarily, with specialized utilities in `sparsefuncs.py` and `sparsefuncs_fast.pyx` for efficient operations like scaling and mean/variance computation.

- `inplace_csr_column_scale`: Scales CSR columns in-place [sklearn/utils/sparsefuncs.py:42-81]().
- `mean_variance_axis`: Computes statistics for CSR/CSC matrices [sklearn/utils/sparsefuncs.py:101-177]().
- `csr_mean_variance_axis0`: Fast Cython implementation for CSR axis 0 [sklearn/utils/sparsefuncs_fast.pyx:51-93]().

**Sources:** [sklearn/utils/sparsefuncs.py:1-177](), [sklearn/utils/sparsefuncs_fast.pyx:1-182]()

## Helper Validation Functions

### Dimension and Shape Validation

| Function | Purpose | Location |
|----------|---------|----------|
| `_num_samples` | Get number of samples from array-like | [sklearn/utils/validation.py:80]() |
| `_num_features` | Get number of features from array-like | [sklearn/utils/validation.py:79]() |
| `check_consistent_length` | Verify all arrays have same first dimension | [sklearn/utils/validation.py:83]() |
| `column_or_1d` | Ensure 1D array or single column | [sklearn/utils/validation.py:89]() |

### Sample Weight Validation

| Function | Purpose | Location |
|----------|---------|----------|
| `_check_sample_weight` | Validate and convert sample weights | [sklearn/utils/validation.py:73]() |
| `check_non_negative` | Ensure non-negative values | [sklearn/utils/validation.py:86]() |

**Sources:** [sklearn/utils/validation.py:73-92]()

## Configuration and Global Settings

The validation system respects global scikit-learn configuration, specifically `assume_finite` [sklearn/utils/validation.py:114-115]():

```python
if _get_config()["assume_finite"]:
    return
```

This allows users to disable expensive finiteness checks when data is known to be finite via `config_context`.

**Sources:** [sklearn/utils/validation.py:114-115]()

## Performance Optimizations

### Optimization Strategy

1. **Early exit**: Check global config first [sklearn/utils/validation.py:114]().
2. **Fast path**: O(n) sum-based check before element-wise [sklearn/utils/validation.py:133-135]().
3. **Cython fast path**: Use compiled code for contiguous float arrays in `cy_isfinite` [sklearn/utils/validation.py:151-157]().
4. **Precision-aware tolerance**: Uses dtype-aware tolerances for Gram matrix validation [doc/whats_new/v1.1.rst:105-106]().

**Sources:** [sklearn/utils/validation.py:107-186](), [doc/whats_new/v1.1.rst:105-106]()

## Testing and Quality Assurance

The validation system is extensively tested in `sklearn/utils/tests/test_validation.py`.

**Key Tests:**
- `test_check_array_ensure_all_finite_valid`: Tests finiteness logic [sklearn/utils/tests/test_validation.py:212-222]().
- `test_as_float_array`: Tests conversion to float types [sklearn/utils/tests/test_validation.py:113-155]().
- `test_ordering`: Verifies memory layout enforcement (C vs F order) [sklearn/utils/tests/test_validation.py:193-210]().

**Sources:** [sklearn/utils/tests/test_validation.py:113-222]()

---

# Page: Estimator Validation and Testing

# Estimator Validation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_glmnet.py](benchmarks/bench_glmnet.py)
- [benchmarks/bench_plot_omp_lars.py](benchmarks/bench_plot_omp_lars.py)
- [benchmarks/bench_sgd_regression.py](benchmarks/bench_sgd_regression.py)
- [doc/modules/clustering.rst](doc/modules/clustering.rst)
- [doc/sphinxext/allow_nan_estimators.py](doc/sphinxext/allow_nan_estimators.py)
- [examples/linear_model/plot_omp.py](examples/linear_model/plot_omp.py)
- [sklearn/datasets/_samples_generator.py](sklearn/datasets/_samples_generator.py)
- [sklearn/datasets/_svmlight_format_fast.pyx](sklearn/datasets/_svmlight_format_fast.pyx)
- [sklearn/datasets/_svmlight_format_io.py](sklearn/datasets/_svmlight_format_io.py)
- [sklearn/datasets/tests/test_lfw.py](sklearn/datasets/tests/test_lfw.py)
- [sklearn/datasets/tests/test_samples_generator.py](sklearn/datasets/tests/test_samples_generator.py)
- [sklearn/datasets/tests/test_svmlight_format.py](sklearn/datasets/tests/test_svmlight_format.py)
- [sklearn/metrics/cluster/__init__.py](sklearn/metrics/cluster/__init__.py)
- [sklearn/metrics/cluster/_supervised.py](sklearn/metrics/cluster/_supervised.py)
- [sklearn/metrics/cluster/_unsupervised.py](sklearn/metrics/cluster/_unsupervised.py)
- [sklearn/metrics/cluster/tests/test_common.py](sklearn/metrics/cluster/tests/test_common.py)
- [sklearn/metrics/cluster/tests/test_supervised.py](sklearn/metrics/cluster/tests/test_supervised.py)
- [sklearn/metrics/cluster/tests/test_unsupervised.py](sklearn/metrics/cluster/tests/test_unsupervised.py)
- [sklearn/tests/test_common.py](sklearn/tests/test_common.py)
- [sklearn/tests/test_docstring_parameters.py](sklearn/tests/test_docstring_parameters.py)
- [sklearn/tests/test_docstrings.py](sklearn/tests/test_docstrings.py)
- [sklearn/tests/test_public_functions.py](sklearn/tests/test_public_functions.py)
- [sklearn/utils/__init__.py](sklearn/utils/__init__.py)
- [sklearn/utils/_test_common/instance_generator.py](sklearn/utils/_test_common/instance_generator.py)
- [sklearn/utils/_testing.py](sklearn/utils/_testing.py)
- [sklearn/utils/estimator_checks.py](sklearn/utils/estimator_checks.py)
- [sklearn/utils/tests/test_estimator_checks.py](sklearn/utils/tests/test_estimator_checks.py)
- [sklearn/utils/tests/test_testing.py](sklearn/utils/tests/test_testing.py)

</details>



This page documents scikit-learn's estimator validation framework, which ensures that all estimators comply with the scikit-learn API conventions. The system provides comprehensive checks to validate estimator behavior, from basic API compliance to specific requirements for classifiers, regressors, and transformers.

For information about the core API that estimators must implement, see [BaseEstimator and Core Interfaces](#2.1). For details on data validation utilities used by estimators, see [Data Validation System](#2.2). For parameter validation, see [Parameter Validation System](#2.4).

## Overview

The estimator validation system in `sklearn.utils.estimator_checks` provides ~300 individual checks organized into categories. These checks validate everything from basic API compliance (e.g., `get_params`, `set_params`, `fit` returns self) to estimator-specific behaviors (e.g., classifiers store `classes_` attribute, transformers preserve sample count).

The validation framework serves three primary use cases:
1. **Internal Testing**: All ~200 scikit-learn estimators are validated in CI via [sklearn/tests/test_common.py:114-123]().
2. **Third-Party Development**: External libraries can validate their estimators using the same checks.
3. **Custom Estimators**: Developers implementing custom estimators can ensure scikit-learn compatibility.

## Main Entry Points

### check_estimator Function

The `check_estimator` function is the primary programmatic interface for validating estimators. It runs all applicable checks and returns detailed results.

```mermaid
graph TD
    User["User Code"] --> CheckEst["check_estimator(estimator)"]
    CheckEst --> EstGen["estimator_checks_generator()"]
    EstGen --> YieldAll["_yield_all_checks()"]
    
    YieldAll --> APIChecks["_yield_api_checks()"]
    YieldAll --> LegacyChecks["_yield_checks()"]
    YieldAll --> TypeChecks["Type-Specific Checks"]
    
    TypeChecks --> ClassifierChecks["_yield_classifier_checks()"]
    TypeChecks --> RegressorChecks["_yield_regressor_checks()"]
    TypeChecks --> TransformerChecks["_yield_transformer_checks()"]
    TypeChecks --> ClusteringChecks["_yield_clustering_checks()"]
    TypeChecks --> OutlierChecks["_yield_outliers_checks()"]
    
    APIChecks --> Execute["Execute Checks"]
    LegacyChecks --> Execute
    ClassifierChecks --> Execute
    RegressorChecks --> Execute
    TransformerChecks --> Execute
    ClusteringChecks --> Execute
    OutlierChecks --> Execute
    
    Execute --> Results["test_results list"]
    Results --> User
```

**Function Signature**: [sklearn/utils/estimator_checks.py:702-710]()

```python
def check_estimator(
    estimator=None,
    *,
    legacy: bool = True,
    expected_failed_checks: dict[str, str] | None = None,
    on_skip: Literal["warn"] | None = "warn",
    on_fail: Literal["raise", "warn"] | None = "raise",
    callback: Callable | None = None,
)
```

**Parameters**:
- `legacy`: Whether to include legacy checks (default `True`).
- `expected_failed_checks`: Dictionary of `{check_name: reason}` for checks expected to fail.
- `on_skip`: Controls behavior when check is skipped (`"warn"` or `None`).
- `on_fail`: Controls behavior on failure (`"raise"`, `"warn"`, or `None`).
- `callback`: Optional function called after each check with results.

**Returns**: List of dictionaries with keys: `estimator`, `check_name`, `exception`, `status`, `expected_to_fail`, `expected_to_fail_reason`.

**Usage Example**:
```python
from sklearn.utils.estimator_checks import check_estimator
from sklearn.tree import DecisionTreeClassifier
check_estimator(DecisionTreeClassifier())  # passes
```

Sources: [sklearn/utils/estimator_checks.py:692-917](), [sklearn/utils/estimator_checks.py:702-710]()

### parametrize_with_checks Decorator

For pytest-based testing, `parametrize_with_checks` provides a decorator that automatically generates test parameters for each check.

```mermaid
graph LR
    Decorator["@parametrize_with_checks(estimators)"]
    Decorator --> GenChecks["_checks_generator()"]
    GenChecks --> EstCheckGen["estimator_checks_generator()"]
    EstCheckGen --> Params["pytest.mark.parametrize()"]
    Params --> TestFunc["test_sklearn_compatible_estimator(estimator, check)"]
    TestFunc --> CheckExec["check(estimator)"]
```

**Function Signature**: [sklearn/utils/estimator_checks.py:582-689]()

**Usage Example** (from [sklearn/tests/test_common.py:114-123]()):
```python
@parametrize_with_checks(
    list(_tested_estimators()), expected_failed_checks=_get_expected_failed_checks
)
def test_estimators(estimator, check, request):
    # Common tests for estimator instances
    with ignore_warnings(
        category=(FutureWarning, ConvergenceWarning, UserWarning, LinAlgWarning)
    ):
        check(estimator)
```

**Features**:
- Automatically marks expected failures as `xfail` using pytest markers.
- Supports `xfail_strict` parameter to control whether passing xfail tests cause failures.
- Uses `_get_check_estimator_ids` for readable test names [sklearn/utils/_test_common/instance_generator.py:35]().

Sources: [sklearn/utils/estimator_checks.py:582-689](), [sklearn/tests/test_common.py:114-123](), [sklearn/utils/_test_common/instance_generator.py:35]()

### estimator_checks_generator Function

The `estimator_checks_generator` function is the core generator that yields `(estimator, check)` tuples. It's used internally by both `check_estimator` and `parametrize_with_checks`.

**Function Signature**: [sklearn/utils/estimator_checks.py:513-580]()

```python
def estimator_checks_generator(
    estimator,
    *,
    legacy: bool = True,
    expected_failed_checks: dict[str, str] | None = None,
    mark: Literal["xfail", "skip", None] = None,
    xfail_strict: bool | None = None,
)
```

**Workflow**:
1. First yields `check_estimator_cloneable` to ensure cloning works [sklearn/utils/estimator_checks.py:568]().
2. Calls `_yield_all_checks` to get check functions based on estimator type [sklearn/utils/estimator_checks.py:569]().
3. For each check, calls `_yield_instances_for_check` to generate test instances [sklearn/utils/estimator_checks.py:571]().
4. Optionally marks checks as xfail/skip using `_maybe_mark` [sklearn/utils/estimator_checks.py:572-579]().

Sources: [sklearn/utils/estimator_checks.py:513-580](), [sklearn/utils/estimator_checks.py:568-571]()

## Check Organization and Categories

### Check Generator Hierarchy

```mermaid
graph TD
    YieldAll["_yield_all_checks(estimator, legacy)"]
    
    YieldAll --> APIChecks["_yield_api_checks(estimator)<br/>~13 checks"]
    YieldAll --> Legacy{"legacy=True?"}
    
    Legacy -->|Yes| GenChecks["_yield_checks(estimator)<br/>General checks"]
    Legacy -->|Yes| TypeCheck{"Estimator Type?"}
    
    TypeCheck -->|"is_classifier()"| ClassChecks["_yield_classifier_checks()<br/>~15 checks"]
    TypeCheck -->|"is_regressor()"| RegChecks["_yield_regressor_checks()<br/>~10 checks"]
    TypeCheck -->|"hasattr('transform')"| TransChecks["_yield_transformer_checks()<br/>~6 checks"]
    TypeCheck -->|"ClusterMixin"| ClustChecks["_yield_clustering_checks()<br/>~4 checks"]
    TypeCheck -->|"is_outlier_detector()"| OutlierChecks["_yield_outliers_checks()<br/>~4 checks"]
    
    Legacy -->|Yes| FinalChecks["Additional checks:<br/>- check_parameters_default_constructible<br/>- check_methods_sample_order_invariance<br/>- check_methods_subset_invariance<br/>- check_fit2d_1sample/1feature<br/>- check_get_params_invariance<br/>- etc."]
```

### API Checks (Mandatory)

API checks validate that estimators follow fundamental scikit-learn conventions. These checks always run regardless of the `legacy` parameter. Defined in [sklearn/utils/estimator_checks.py:126-156]():

| Check Function | Purpose |
|----------------|---------|
| `check_estimator_cloneable` | Verifies estimator can be cloned via `clone()` |
| `check_estimator_tags_renamed` | Ensures deprecated `_get_tags()` not used |
| `check_valid_tag_types` | Validates tag types match expected structure |
| `check_estimator_repr` | Tests `__repr__` doesn't error |
| `check_no_attributes_set_in_init` | Ensures `__init__` doesn't set fitted attributes |
| `check_fit_score_takes_y` | Validates `y` parameter handling |
| `check_estimators_overwrite_params` | Checks constructor params not modified |
| `check_dont_overwrite_parameters` | Similar param overwrite check |
| `check_estimators_fit_returns_self` | Ensures `fit()` returns `self` |
| `check_readonly_memmap_input` | Tests handling of read-only memory-mapped arrays |
| `check_estimators_unfitted` | Validates `NotFittedError` raised when appropriate |
| `check_do_not_raise_errors_in_init_or_set_params` | Tests `__init__` and `set_params` don't raise |
| `check_n_features_in_after_fitting` | Verifies `n_features_in_` set during fit |
| `check_mixin_order` | Validates mixin inheritance order (MRO) |
| `check_positive_only_tag_during_fit` | Tests `positive_only` tag enforcement |

Sources: [sklearn/utils/estimator_checks.py:126-156]()

### Classifier-Specific Checks

Defined in [sklearn/utils/estimator_checks.py:216-251]():

```mermaid
graph TD
    Classifier["ClassifierMixin Estimator"]
    Classifier --> RaiseMissing["_raise_for_missing_tags()<br/>Validates classifier_tags set"]
    Classifier --> DataCheck["check_classifier_data_not_an_array<br/>Tests non-array input handling"]
    Classifier --> OneLabel["check_classifiers_one_label<br/>Single label training"]
    Classifier --> OneLabelWeight["check_classifiers_one_label_sample_weights<br/>Single label with weights"]
    Classifier --> Classes["check_classifiers_classes<br/>Validates classes_ attribute"]
    Classifier --> PartialFit["check_estimators_partial_fit_n_features<br/>Partial fit feature count"]
    Classifier --> Train["check_classifiers_train<br/>Basic training test"]
    Classifier --> RegTarget["check_classifiers_regression_target<br/>Rejects continuous targets"]
    
    Tags{"tags.classifier_tags.multi_label?"}
    Classifier --> Tags
    Tags -->|True| MLChecks["Multilabel checks:<br/>- representation_invariance<br/>- predict format<br/>- predict_proba format<br/>- decision_function format"]
    
    ClassWeight{"'class_weight' in params?"}
    Classifier --> ClassWeight
    ClassWeight -->|True| CWCheck["check_class_weight_classifiers<br/>Validates class weighting"]
```

Key classifier checks include:
- **`check_classifiers_classes`**: Ensures `classes_` attribute exists and matches unique labels [sklearn/utils/estimator_checks.py:228]().
- **`check_classifiers_train`**: Validates basic fit/predict workflow [sklearn/utils/estimator_checks.py:230]().
- **`check_classifiers_regression_target`**: Confirms classifier rejects continuous targets [sklearn/utils/estimator_checks.py:231]().
- **`check_decision_proba_consistency`**: Tests `predict_proba` is monotonic transformation of `decision_function` [sklearn/utils/estimator_checks.py:245]().

Sources: [sklearn/utils/estimator_checks.py:216-251]()

### Regressor-Specific Checks

Defined in [sklearn/utils/estimator_checks.py:253-275]():

| Check Function | Purpose |
|----------------|---------|
| `check_regressors_train` | Basic fit/predict workflow |
| `check_regressor_data_not_an_array` | Non-array input handling |
| `check_estimators_partial_fit_n_features` | Partial fit validation |
| `check_regressor_multioutput` | Multi-output target support |
| `check_regressors_no_decision_function` | Ensures no `decision_function` |
| `check_supervised_y_2d` | Validates 2D target handling |
| `check_supervised_y_no_nan` | Ensures NaN targets rejected |
| `check_regressors_int` | Tests integer input handling |

Sources: [sklearn/utils/estimator_checks.py:253-275]()

### Transformer-Specific Checks

Defined in [sklearn/utils/estimator_checks.py:277-306]():

```mermaid
graph LR
    Transformer["TransformerMixin Estimator"]
    Transformer --> DataCheck["check_transformer_data_not_an_array"]
    Transformer --> General["check_transformer_general"]
    
    PreservesDtype{"tags.transformer_tags.preserves_dtype?"}
    Transformer --> PreservesDtype
    PreservesDtype -->|True| DtypeCheck["check_transformer_preserve_dtypes"]
    
    RequiresFit{"tags.requires_fit?"}
    Transformer --> RequiresFit
    RequiresFit -->|True| FittedCheck["check_transformers_unfitted"]
    RequiresFit -->|False| StatelessCheck["check_transformers_unfitted_stateless"]
```

Key transformer checks:
- **`check_transformer_general`**: Validates transform output shape matches input sample count [sklearn/utils/estimator_checks.py:281]().
- **`check_transformer_preserve_dtypes`**: If `preserves_dtype=True`, ensures dtype preserved [sklearn/utils/estimator_checks.py:285]().
- **`check_transformers_unfitted`**: Validates `NotFittedError` raised appropriately [sklearn/utils/estimator_checks.py:288]().

Sources: [sklearn/utils/estimator_checks.py:277-306]()

## Array API Checks

For estimators supporting the Array API standard, additional checks validate multi-backend compatibility:

```mermaid
graph TD
    ArrayAPI["tags.array_api_support=True"]
    ArrayAPI --> YieldArrayChecks["_yield_array_api_checks()"]
    
    YieldArrayChecks --> Combos["yield_namespace_device_dtype_combinations()"]
    Combos --> NumPy["NumPy arrays"]
    Combos --> CuPy["CuPy arrays<br/>(GPU)"]
    Combos --> PyTorch["PyTorch tensors"]
    
    NumPy --> CheckArrayAPI["check_array_api_input()"]
    CuPy --> CheckArrayAPI
    PyTorch --> CheckArrayAPI
    
    CheckArrayAPI --> FitPredict["Fit and predict<br/>with backend arrays"]
    FitPredict --> ValidateResults["Validate consistent results<br/>across backends"]
```

The `check_array_api_input` check converts test data to specified array backend (NumPy/CuPy/PyTorch) and validates consistent results [sklearn/utils/estimator_checks.py:207-212]().

Sources: [sklearn/utils/estimator_checks.py:207-212](), [sklearn/utils/estimator_checks.py:70-72]()

## Sample Weight Checks

Estimators supporting `sample_weight` undergo specialized validation:

```mermaid
graph TD
    HasSW["has_fit_parameter(estimator, 'sample_weight')"]
    HasSW -->|True| SWSeries["check_sample_weights_pandas_series"]
    HasSW -->|True| SWNotArray["check_sample_weights_not_an_array"]
    HasSW -->|True| SWList["check_sample_weights_list"]
    
    NotPairwise{"not tags.input_tags.pairwise?"}
    HasSW --> NotPairwise
    NotPairwise -->|True| SWShape["check_sample_weights_shape"]
    NotPairwise -->|True| SWNotOverwrite["check_sample_weights_not_overwritten"]
    NotPairwise -->|True| SWEquivDense["check_sample_weight_equivalence_on_dense_data"]
```

Key sample weight checks [sklearn/utils/estimator_checks.py:163-175]():

| Check | Purpose |
|-------|---------|
| `check_sample_weights_pandas_series` | Validates pandas Series handling |
| `check_sample_weights_not_an_array` | Tests list-like sample weights |
| `check_sample_weights_list` | Tests Python list sample weights |
| `check_sample_weights_shape` | Validates shape matching |
| `check_sample_weights_not_overwritten` | Ensures no in-place modification |
| `check_sample_weight_equivalence_on_dense_data` | Tests weighted vs repeated samples equivalence |

Sources: [sklearn/utils/estimator_checks.py:163-175]()

## Metadata and Docstring Validation

Beyond behavioral checks, the library validates metadata compliance and documentation consistency.

### Docstring Parameter Validation
The `check_docstring_parameters` utility ensures that function signatures match their docstring descriptions [sklearn/utils/_testing.py:26](). This is used to test all public modules in CI [sklearn/tests/test_docstring_parameters.py:76-161]().

### numpydoc Compliance
A dedicated test suite `test_docstrings.py` uses `numpydoc` to validate that all estimator and function docstrings follow the standard format [sklearn/tests/test_docstrings.py:170-186]().

### Parameter Constraints
Public functions and estimators using `_parameter_constraints` are validated to ensure they raise `InvalidParameterError` for incorrect inputs [sklearn/tests/test_public_functions.py:39-130]().

Sources: [sklearn/utils/_testing.py:26](), [sklearn/tests/test_docstring_parameters.py:76-161](), [sklearn/tests/test_docstrings.py:170-186](), [sklearn/tests/test_public_functions.py:39-130]()

## Common Test Infrastructure

The file `sklearn/tests/test_common.py` serves as the central hub for running the validation suite against all built-in estimators.

```mermaid
graph TD
    AllEst["all_estimators()"] --> TestedEst["_tested_estimators()"]
    TestedEst --> ParamChecks["@parametrize_with_checks"]
    ParamChecks --> TestEstFunc["test_estimators(estimator, check)"]
    TestEstFunc --> IgnoreWarn["ignore_warnings()"]
    IgnoreWarn --> RunCheck["check(estimator)"]
```

**Tested Estimators**: Instances are generated with small datasets to ensure quick execution [sklearn/utils/_test_common/instance_generator.py:197]().

Sources: [sklearn/tests/test_common.py:113-122](), [sklearn/utils/_test_common/instance_generator.py:197]()

---

# Page: Parameter Validation System

# Parameter Validation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_glmnet.py](benchmarks/bench_glmnet.py)
- [benchmarks/bench_plot_omp_lars.py](benchmarks/bench_plot_omp_lars.py)
- [benchmarks/bench_sgd_regression.py](benchmarks/bench_sgd_regression.py)
- [examples/linear_model/plot_omp.py](examples/linear_model/plot_omp.py)
- [sklearn/datasets/_samples_generator.py](sklearn/datasets/_samples_generator.py)
- [sklearn/datasets/_svmlight_format_fast.pyx](sklearn/datasets/_svmlight_format_fast.pyx)
- [sklearn/datasets/_svmlight_format_io.py](sklearn/datasets/_svmlight_format_io.py)
- [sklearn/datasets/tests/test_lfw.py](sklearn/datasets/tests/test_lfw.py)
- [sklearn/datasets/tests/test_samples_generator.py](sklearn/datasets/tests/test_samples_generator.py)
- [sklearn/datasets/tests/test_svmlight_format.py](sklearn/datasets/tests/test_svmlight_format.py)
- [sklearn/feature_extraction/_dict_vectorizer.py](sklearn/feature_extraction/_dict_vectorizer.py)
- [sklearn/feature_extraction/_hash.py](sklearn/feature_extraction/_hash.py)
- [sklearn/feature_extraction/image.py](sklearn/feature_extraction/image.py)
- [sklearn/feature_extraction/tests/test_dict_vectorizer.py](sklearn/feature_extraction/tests/test_dict_vectorizer.py)
- [sklearn/feature_extraction/tests/test_feature_hasher.py](sklearn/feature_extraction/tests/test_feature_hasher.py)
- [sklearn/feature_extraction/tests/test_image.py](sklearn/feature_extraction/tests/test_image.py)
- [sklearn/feature_extraction/tests/test_text.py](sklearn/feature_extraction/tests/test_text.py)
- [sklearn/feature_extraction/text.py](sklearn/feature_extraction/text.py)
- [sklearn/tests/test_public_functions.py](sklearn/tests/test_public_functions.py)
- [sklearn/utils/_param_validation.py](sklearn/utils/_param_validation.py)
- [sklearn/utils/tests/test_param_validation.py](sklearn/utils/tests/test_param_validation.py)

</details>



## Purpose and Scope

The Parameter Validation System provides a declarative framework for validating function and method parameters in scikit-learn. It enforces type constraints, value ranges, and other parameter requirements through the `@validate_params` decorator and `_fit_context`, ensuring that invalid parameters are caught early with informative error messages.

This document covers parameter validation for public functions and estimator methods. For validation of input data arrays (X, y), see [Data Validation System (2.2)](). For testing estimator compliance, see [Estimator Validation and Testing (2.3)]().

---

## System Architecture

The system bridges the gap between natural language parameter descriptions in docstrings and the code entities that enforce them.

### Bridging Natural Language to Code Entities

The following diagram maps high-level validation concepts to their specific implementations in the `sklearn.utils._param_validation` module.

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL_Range["'Positive integer'"]
        NL_Enum["'One of {dense, sparse}'"]
        NL_Type["'A boolean flag'"]
        NL_Missing["'Accepts NaN or None'"]
    end

    subgraph "Code Entities (sklearn.utils._param_validation)"
        CE_Interval["Interval(type=Integral, left=1, ...)"]
        CE_StrOptions["StrOptions({'dense', 'sparse'})"]
        CE_Boolean["'boolean' (string alias)"]
        CE_Missing["MissingValues()"]
        CE_MakeConstraint["make_constraint()"]
    end

    NL_Range -.-> CE_Interval
    NL_Enum -.-> CE_StrOptions
    NL_Type -.-> CE_Boolean
    NL_Missing -.-> CE_Missing
    CE_Interval --> CE_MakeConstraint
    CE_StrOptions --> CE_MakeConstraint
    CE_Missing --> CE_MakeConstraint
```
**Sources:** [sklearn/utils/_param_validation.py:28-60](), [sklearn/utils/_param_validation.py:104-147]()

### System Data Flow

```mermaid
graph TB
    subgraph "Public API Layer"
        Function["Public Function<br/>(e.g., make_classification)"]
        Method["Estimator Method<br/>(e.g., fit, transform)"]
    end
    
    subgraph "Validation Decorators"
        ValidateParams["@validate_params decorator"]
        FitContext["@_fit_context decorator"]
    end
    
    subgraph "Constraint Specifications"
        ConstraintDict["_skl_parameter_constraints<br/>or _parameter_constraints dict"]
    end
    
    subgraph "Validation Process"
        VPC["validate_parameter_constraints()"]
        MakeConstraint["make_constraint()"]
        Satisfied{"is_satisfied_by?"}
        InvalidError["Raise InvalidParameterError"]
    end
    
    Function --> ValidateParams
    Method --> FitContext
    ValidateParams --> ConstraintDict
    FitContext --> ConstraintDict
    
    ConstraintDict --> VPC
    VPC --> MakeConstraint
    MakeConstraint --> Satisfied
    Satisfied -->|No| InvalidError
```
**Sources:** [sklearn/utils/_param_validation.py:150-186](), [sklearn/utils/_param_validation.py:28-102](), [sklearn/datasets/_samples_generator.py:46-67]()

---

## Core Components

### The @validate_params Decorator

The `@validate_params` decorator is the primary mechanism for parameter validation in functions. It accepts a dictionary mapping parameter names to lists of allowed constraint types.

| Parameter | Role |
|-----------|------|
| `parameter_constraints` | A dict of `param_name: list of constraints`. |
| `prefer_skip_nested_validation` | Boolean. If `True`, inner calls to validated functions will skip validation to avoid redundancy. |

**Sources:** [sklearn/utils/_param_validation.py:150-179](), [sklearn/datasets/_samples_generator.py:46-66]()

### Estimator Validation via _fit_context

For estimators, parameters are typically set in `__init__` but validated during `fit`. The `_fit_context` decorator triggers `self._validate_params()` before executing the method body.

**Sources:** [sklearn/utils/tests/test_param_validation.py:62-72](), [sklearn/feature_extraction/text.py:23-24]()

---

## Constraint Types

The system uses specific classes and string aliases to define constraints. `make_constraint` [sklearn/utils/_param_validation.py:104]() converts these into `_Constraint` objects.

### Numeric Constraints: Interval

The `Interval` constraint validates numeric parameters within specified ranges.

| Attribute | Type | Description |
|-----------|------|-------------|
| `type` | `Integral` or `Real` | The expected numeric type. |
| `left` | Number or `None` | Lower bound. |
| `right` | Number or `None` | Upper bound. |
| `closed` | `both`, `left`, `right`, `neither` | Whether bounds are inclusive. |

**Example:** `Interval(Integral, 1, None, closed="left")` validates integers ≥ 1.

**Sources:** [sklearn/utils/_param_validation.py:39-40](), [sklearn/utils/tests/test_param_validation.py:75-93]()

### String and Option Constraints

| Class | Purpose | Example |
|-------|---------|---------|
| `StrOptions` | Set of valid strings. | `StrOptions({"dict", "pair", "string"})` |
| `Options` | Set of values of a given type. | `Options(Real, {-0.5, 0.5, np.inf})` |
| `HasMethods` | Object must implement specific methods. | `HasMethods(["read"])` |

**Sources:** [sklearn/utils/_param_validation.py:46-47](), [sklearn/utils/_param_validation.py:53](), [sklearn/datasets/_svmlight_format_io.py:38-55]()

### Validation Aliases (String Literals)

| Alias | Implementation Class | Validates |
|-------|----------------------|-----------|
| `"array-like"` | `_ArrayLikes` | NumPy arrays, lists, DataFrames. |
| `"sparse matrix"` | `_SparseMatrices` | SciPy sparse matrices. |
| `"boolean"` | `_Booleans` | `bool` or `np.bool_`. |
| `"random_state"` | `_RandomStates` | `int`, `RandomState`, or `None`. |
| `"verbose"` | `_VerboseHelper` | `int` or `bool`. |

**Sources:** [sklearn/utils/_param_validation.py:117-146](), [sklearn/utils/tests/test_param_validation.py:20-31]()

---

## Usage Patterns

### Function Validation (e.g., Synthetic Generators)

Functions use the decorator directly. In `make_classification`, every parameter is strictly typed:

```python
@validate_params(
    {
        "n_samples": [Interval(Integral, 1, None, closed="left")],
        "flip_y": [Interval(Real, 0, 1, closed="both")],
        "weights": ["array-like", None],
        "random_state": ["random_state"],
    },
    prefer_skip_nested_validation=True,
)
def make_classification(...):
```
**Sources:** [sklearn/datasets/_samples_generator.py:46-66]()

### Estimator Validation (e.g., Feature Extractors)

Estimators define `_parameter_constraints` as a class attribute. Validation is deferred to `fit` via `@_fit_context`.

```python
class FeatureHasher(TransformerMixin, BaseEstimator):
    _parameter_constraints: dict = {
        "n_features": [Interval(Integral, 1, np.iinfo(np.int32).max, closed="both")],
        "input_type": [StrOptions({"dict", "pair", "string"})],
    }

    @_fit_context(prefer_skip_nested_validation=True)
    def fit(self, X=None, y=None):
        return self
```
**Sources:** [sklearn/feature_extraction/_hash.py:111-132]()

---

## Testing Infrastructure

The system includes automated tests to ensure that all public functions have valid constraints and raise informative `InvalidParameterError` messages.

### Test Data Flow for Public Functions

```mermaid
graph TD
    subgraph "Test Runner (test_public_functions.py)"
        GetInfo["_get_func_info()"]
        CheckVal["_check_function_param_validation()"]
    end
    
    subgraph "Generator Utilities"
        GenValid["generate_valid_param()"]
        GenInvalid["generate_invalid_param_val()"]
    end
    
    GetInfo -->|Signature & Constraints| CheckVal
    CheckVal --> GenValid
    CheckVal --> GenInvalid
    GenInvalid -->|Call Function| Raised{Error Raised?}
    Raised -->|InvalidParameterError| Pass[Test Pass]
    Raised -->|Other/None| Fail[Test Fail]
```
**Sources:** [sklearn/tests/test_public_functions.py:16-130]()

### Validation Invariants
1. **No Mixed Intervals:** A single parameter cannot mix `Integral` and `Real` intervals (use `RealNotInt` if necessary). [sklearn/tests/test_public_functions.py:77-89]()
2. **Signature Matching:** Every parameter in the function signature must have a corresponding entry in `_parameter_constraints`. [sklearn/tests/test_public_functions.py:56-65]()
3. **Disjoint Constraints:** Constraints should be disjoint to ensure that generating an invalid value for one doesn't accidentally satisfy another. [sklearn/tests/test_public_functions.py:120-125]()

**Sources:** [sklearn/tests/test_public_functions.py:39-130](), [sklearn/utils/tests/test_param_validation.py:32-35]()

---

# Page: HTML Representation and Estimator Display

# HTML Representation and Estimator Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/whats_new/upcoming_changes/metadata-routing/34224.fix.rst](doc/whats_new/upcoming_changes/metadata-routing/34224.fix.rst)
- [doc/whats_new/upcoming_changes/sklearn.pipeline/34263.fix.rst](doc/whats_new/upcoming_changes/sklearn.pipeline/34263.fix.rst)
- [doc/whats_new/upcoming_changes/sklearn.utils/34362.fix.rst](doc/whats_new/upcoming_changes/sklearn.utils/34362.fix.rst)
- [doc/whats_new/upcoming_changes/sklearn.utils/34429.fix.rst](doc/whats_new/upcoming_changes/sklearn.utils/34429.fix.rst)
- [examples/calibration/plot_calibration_curve.py](examples/calibration/plot_calibration_curve.py)
- [examples/calibration/plot_compare_calibration.py](examples/calibration/plot_compare_calibration.py)
- [examples/decomposition/plot_kernel_pca.py](examples/decomposition/plot_kernel_pca.py)
- [examples/preprocessing/plot_scaling_importance.py](examples/preprocessing/plot_scaling_importance.py)
- [sklearn/compose/_target.py](sklearn/compose/_target.py)
- [sklearn/compose/tests/test_target.py](sklearn/compose/tests/test_target.py)
- [sklearn/linear_model/tests/test_common.py](sklearn/linear_model/tests/test_common.py)
- [sklearn/utils/_pprint.py](sklearn/utils/_pprint.py)
- [sklearn/utils/_repr_html/common.py](sklearn/utils/_repr_html/common.py)
- [sklearn/utils/_repr_html/features.css](sklearn/utils/_repr_html/features.css)
- [sklearn/utils/_repr_html/features.py](sklearn/utils/_repr_html/features.py)
- [sklearn/utils/_repr_html/fitted_attributes.py](sklearn/utils/_repr_html/fitted_attributes.py)
- [sklearn/utils/_repr_html/params.css](sklearn/utils/_repr_html/params.css)
- [sklearn/utils/_repr_html/params.py](sklearn/utils/_repr_html/params.py)
- [sklearn/utils/_repr_html/tests/test_attributes.py](sklearn/utils/_repr_html/tests/test_attributes.py)
- [sklearn/utils/_repr_html/tests/test_estimator.py](sklearn/utils/_repr_html/tests/test_estimator.py)
- [sklearn/utils/_repr_html/tests/test_features.py](sklearn/utils/_repr_html/tests/test_features.py)
- [sklearn/utils/_repr_html/tests/test_js.py](sklearn/utils/_repr_html/tests/test_js.py)
- [sklearn/utils/_repr_html/tests/test_params.py](sklearn/utils/_repr_html/tests/test_params.py)
- [sklearn/utils/tests/test_pprint.py](sklearn/utils/tests/test_pprint.py)

</details>



Scikit-learn provides a rich HTML representation for estimators, primarily used in Jupyter notebooks and other interactive environments. This system allows for visual inspection of complex pipelines, parameter configurations, and fitted attributes through an interactive, collapsible diagram.

## Overview and Configuration

The HTML representation is the default display mode for scikit-learn estimators in interactive environments. This behavior is controlled via the global configuration system.

*   **Activation**: The display mode is toggled using `set_config(display='diagram')` (default) or `set_config(display='text')` for the legacy string representation [sklearn/utils/_pprint.py:72-73]().
*   **Integration**: The system integrates with the Python `__repr__` and `_repr_mimebundle_` protocols. When `display='diagram'`, scikit-learn generates HTML via `estimator_html_repr` [sklearn/utils/_repr_html/estimator.py:18]().

### Data Flow: Estimator to HTML

The following diagram illustrates how an estimator instance is transformed into an interactive HTML component.

**Estimator Representation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User views Estimator in Notebook"]
    end

    subgraph "Code Entity Space"
        Estimator["BaseEstimator Instance"]
        Config["set_config(display='diagram')"]
        ReprFunc["estimator_html_repr()"]
        VisualBlock["_VisualBlock Class"]
        HTML["Final HTML/CSS Output"]

        Estimator -->|Triggered by Notebook| ReprFunc
        Config -.->|Influences| ReprFunc
        ReprFunc -->|Recursively Builds| VisualBlock
        VisualBlock -->|Templates + CSS| HTML
    end

    User -->|Interacts with| HTML
```
Sources: [sklearn/utils/_repr_html/estimator.py:18](), [sklearn/utils/_pprint.py:72-73](), [sklearn/utils/_repr_html/estimator.py:21]()

---

## Core Components: _VisualBlock

The `_VisualBlock` class is the central data structure used to represent the hierarchical structure of estimators (especially meta-estimators like `Pipeline` or `ColumnTransformer`).

*   **Role**: It acts as an intermediate representation that describes the "kind" of block (serial, parallel, or single), the label, and the children estimators [sklearn/utils/_repr_html/estimator.py:21]().
*   **Types**:
    *   `serial`: Used for `Pipeline` where estimators are executed sequentially.
    *   `parallel`: Used for `FeatureUnion` or `ColumnTransformer` where estimators operate on data simultaneously.
    *   `single`: Used for individual estimators.

### Visual Block Structure
```mermaid
classDiagram
    class _VisualBlock {
        +kind: str
        +estimators: list
        +names: list
        +name_details: list
        +dash_wrapped: bool
    }
    _VisualBlock --> _VisualBlock : children (recursive)
```
Sources: [sklearn/utils/_repr_html/estimator.py:21](), [sklearn/compose/_target.py:21]()

---

## Parameter Display

The system provides a detailed view of estimator parameters, distinguishing between default values and those explicitly set by the user.

*   **ParamsDict**: A wrapper around the estimator's parameters that handles the generation of HTML tables [sklearn/utils/_repr_html/params.py:97-121]().
*   **_read_params**: This function categorizes parameters. "User-set" parameters (those differing from the `__init__` default) are highlighted in the UI [sklearn/utils/_repr_html/params.py:15-28]().
*   **Documentation Linking**: If available, parameter names are rendered as links to the online scikit-learn documentation using `generate_link_to_param_doc` [sklearn/utils/_repr_html/params.py:77-81]().
*   **Safety**: Values are escaped using `html.escape` and truncated via `reprlib` to prevent XSS and ensure the UI remains performant with large parameter objects [sklearn/utils/_repr_html/params.py:19-24]().

| Feature | Implementation |
| :--- | :--- |
| **User-set Highlight** | CSS class `.user-set` applied to non-default rows [sklearn/utils/_repr_html/params.css:52-55]() |
| **Value Truncation** | `reprlib.Repr` with `maxstring=50` [sklearn/utils/_repr_html/params.py:20-23]() |
| **Copy Button** | SVG button with `onclick="copyToClipboard"` [sklearn/utils/_repr_html/params.py:53-60]() |

Sources: [sklearn/utils/_repr_html/params.py:15-130](), [sklearn/utils/_repr_html/params.css:1-161]()

---

## Fitted Attribute and Feature Display

When an estimator is fitted, the HTML representation expands to include information about the training process and the resulting model state.

### Feature Names
The `_features_html` function generates a collapsible list of input or output feature names [sklearn/utils/_repr_html/features.py:9]().
*   **Limit**: To maintain performance, only the first 100 features are displayed by default (`_MAX_DISPLAY_FEATURES`) [sklearn/utils/_repr_html/features.py:6-18]().
*   **Detection**: The system attempts to retrieve feature names using `get_feature_names_out` or by inspecting attributes like `feature_names_in_` [sklearn/utils/_repr_html/tests/test_features.py:151-155]().

### Fitted Attributes
Attributes ending in an underscore (e.g., `coef_`, `intercept_`) are detected and displayed in a dedicated section.
*   **Detection**: The system checks for the presence of fitted attributes to determine if the "fitted" CSS class should be applied to the estimator block [sklearn/utils/_repr_html/tests/test_features.py:29-34]().

Sources: [sklearn/utils/_repr_html/features.py:1-77](), [sklearn/utils/_repr_html/tests/test_features.py:1-225]()

---

## Pretty Printing (Text Mode)

When `display='text'`, the `_EstimatorPrettyPrinter` class (extending `pprint.PrettyPrinter`) handles the string representation [sklearn/utils/_pprint.py:117]().

*   **Changed Parameters Only**: Controlled by `print_changed_only` in global config. If `True`, only parameters that differ from defaults are included in the string [sklearn/utils/_pprint.py:91-114]().
*   **Compact Dicts**: Unlike standard `pprint`, this implementation forces compact rendering for dictionaries to keep estimator strings readable [sklearn/utils/_pprint.py:123-125]().

Sources: [sklearn/utils/_pprint.py:1-160](), [sklearn/utils/tests/test_pprint.py:243-254]()

---

# Page: Data Processing & Feature Engineering

# Data Processing & Feature Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/modules/preprocessing.rst](doc/modules/preprocessing.rst)
- [doc/whats_new/v0.24.rst](doc/whats_new/v0.24.rst)
- [doc/whats_new/v1.0.rst](doc/whats_new/v1.0.rst)
- [sklearn/preprocessing/_data.py](sklearn/preprocessing/_data.py)
- [sklearn/preprocessing/_encoders.py](sklearn/preprocessing/_encoders.py)
- [sklearn/preprocessing/tests/test_data.py](sklearn/preprocessing/tests/test_data.py)
- [sklearn/preprocessing/tests/test_encoders.py](sklearn/preprocessing/tests/test_encoders.py)
- [sklearn/utils/extmath.py](sklearn/utils/extmath.py)
- [sklearn/utils/fixes.py](sklearn/utils/fixes.py)
- [sklearn/utils/tests/test_extmath.py](sklearn/utils/tests/test_extmath.py)
- [sklearn/utils/tests/test_fixes.py](sklearn/utils/tests/test_fixes.py)

</details>



This page provides an overview of scikit-learn's preprocessing and feature engineering capabilities. The `sklearn.preprocessing` module provides transformers that convert raw data into representations suitable for machine learning algorithms.

## Overview

The preprocessing system is organized into several subsystems:

- **Data Preprocessing & Scaling** (see page [Data Preprocessing & Scaling](#3.1)): Standardization, normalization, and scaling transformers for numerical features.
- **Categorical Feature Encoding** (see page [Categorical Feature Encoding](#3.2)): Encoders for converting categorical variables to numerical representations.
- **Kernel Approximation** (see page [Kernel Approximation](#3.3)): Non-linear feature mapping via random basis functions.
- **Pipelines & Composition** (see page [Pipelines & Composition](#3.4)): Tools for combining transformers into preprocessing workflows.
- **Feature Extraction** (see page [Feature Extraction](#3.5)): Converting text or dictionary data into numerical feature vectors.
- **Feature Selection** (see page [Feature Selection](#3.6)): Reducing dimensionality by selecting the most informative features.

All preprocessing transformers follow the standard estimator API with `fit()`, `transform()`, and `fit_transform()` methods, inheriting from `BaseEstimator` and `TransformerMixin` [sklearn/preprocessing/_data.py:12-18]().

## Architecture Overview

### Transformer Class Hierarchy

**Transformer Class Hierarchy**

```mermaid
graph TB
    BaseEstimator["BaseEstimator<br/>sklearn.base"]
    TransformerMixin["TransformerMixin<br/>sklearn.base"]
    OneToOneFeatureMixin["OneToOneFeatureMixin<br/>sklearn.base"]
    ClassNamePrefixFeaturesOutMixin["ClassNamePrefixFeaturesOutMixin<br/>sklearn.base"]
    
    subgraph "Scaling Transformers"
        StandardScaler["StandardScaler<br/>sklearn.preprocessing._data"]
        MinMaxScaler["MinMaxScaler<br/>sklearn.preprocessing._data"]
        MaxAbsScaler["MaxAbsScaler<br/>sklearn.preprocessing._data"]
        RobustScaler["RobustScaler<br/>sklearn.preprocessing._data"]
    end
    
    subgraph "Encoding Transformers"
        BaseEncoder["_BaseEncoder<br/>sklearn.preprocessing._encoders"]
        OneHotEncoder["OneHotEncoder<br/>sklearn.preprocessing._encoders"]
        OrdinalEncoder["OrdinalEncoder<br/>sklearn.preprocessing._encoders"]
    end
    
    subgraph "Mathematical Utilities"
        Binarizer["Binarizer<br/>sklearn.preprocessing._data"]
        Normalizer["Normalizer<br/>sklearn.preprocessing._data"]
    end
    
    BaseEstimator --> StandardScaler
    TransformerMixin --> StandardScaler
    OneToOneFeatureMixin --> StandardScaler
    
    BaseEstimator --> MinMaxScaler
    TransformerMixin --> MinMaxScaler
    OneToOneFeatureMixin --> MinMaxScaler
    
    BaseEstimator --> BaseEncoder
    TransformerMixin --> BaseEncoder
    BaseEncoder --> OneHotEncoder
    BaseEncoder --> OrdinalEncoder
    
    BaseEstimator --> Normalizer
    TransformerMixin --> Normalizer
    ClassNamePrefixFeaturesOutMixin --> Normalizer
```

Sources: [sklearn/preprocessing/_data.py:12-18](), [sklearn/preprocessing/_data.py:61-70](), [sklearn/preprocessing/_encoders.py:11-16](), [sklearn/preprocessing/_encoders.py:33]()

### Module Organization

The preprocessing functionality is organized across multiple files in `sklearn/preprocessing/`:

| File | Primary Classes | Purpose |
|------|----------------|---------|
| `_data.py` | `StandardScaler`, `MinMaxScaler`, `MaxAbsScaler`, `RobustScaler`, `Normalizer`, `Binarizer` | Numerical feature scaling and normalization [sklearn/preprocessing/_data.py:60-80]() |
| `_encoders.py` | `OneHotEncoder`, `OrdinalEncoder`, `_BaseEncoder` | Categorical feature encoding [sklearn/preprocessing/_encoders.py:30-33]() |
| `_discretization.py` | `KBinsDiscretizer` | Continuous feature binning |
| `_polynomial.py` | `PolynomialFeatures`, `SplineTransformer` | Polynomial and spline feature generation |

## Preprocessing Workflow

**Typical Preprocessing Pipeline**

```mermaid
graph LR
    RawData["Raw Data<br/>X: array-like"]
    
    subgraph "Input Validation"
        CheckArray["check_array()<br/>sklearn.utils.validation"]
        ValidateData["validate_data()<br/>sklearn.utils.validation"]
    end
    
    subgraph "Numerical Processing"
        Scale["StandardScaler.fit_transform()"]
        ScaleFunc["scale() utility"]
    end
    
    subgraph "Categorical Processing"
        BaseFit["_BaseEncoder._fit()"]
        Encode["OneHotEncoder.transform()"]
    end
    
    subgraph "Output"
        Transformed["X_transformed<br/>ndarray or sparse matrix"]
        FeatureNames["get_feature_names_out()"]
    end
    
    RawData --> CheckArray
    CheckArray --> ValidateData
    ValidateData --> Scale
    ValidateData --> BaseFit
    
    Scale --> Transformed
    BaseFit --> Encode
    Encode --> Transformed
    
    Scale --> FeatureNames
    Encode --> FeatureNames
```

Sources: [sklearn/preprocessing/_data.py:146-208](), [sklearn/preprocessing/_encoders.py:77-185](), [sklearn/utils/validation.py:50-56]()

## Component Overview

### Data Scaling

Scalers transform numerical features to standard ranges or distributions. Common scalers include:

- **`StandardScaler`**: Standardizes features by removing mean and scaling to unit variance. It uses `_incremental_mean_and_var` for efficient computation [sklearn/preprocessing/_data.py:39](). Supports sparse matrices when `with_mean=False` [sklearn/preprocessing/_data.py:189-194]().
- **`MinMaxScaler`**: Scales features to a specified range (default [0, 1]). It leverages `min_max_axis` for sparse data [sklearn/preprocessing/_data.py:44]().
- **`MaxAbsScaler`**: Scales by maximum absolute value to range [-1, 1]. Designed for sparse data preservation [sklearn/preprocessing/_data.py:63]().
- **`RobustScaler`**: Uses median and interquartile ranges, making it robust to outliers [sklearn/preprocessing/_data.py:69]().

For detailed documentation, see page [Data Preprocessing & Scaling](#3.1).

Sources: [sklearn/preprocessing/_data.py:60-80](), [doc/modules/preprocessing.rst:23-110]()

### Categorical Encoding

Encoders convert categorical features to numerical representations:

- **`OneHotEncoder`**: Creates binary columns for each category. It inherits from `_BaseEncoder` [sklearn/preprocessing/_encoders.py:33]() and supports `handle_unknown='ignore'` to handle unseen categories during transform [sklearn/preprocessing/tests/test_encoders.py:65-71]().
- **`OrdinalEncoder`**: Maps categories to integer ordinals. It validates strategies via `handle_unknown` [doc/whats_new/v0.24.rst:123-126]().

The `_BaseEncoder` provides shared logic for category discovery via `_unique` and `_get_counts` [sklearn/preprocessing/_encoders.py:18]().

For detailed documentation, see page [Categorical Feature Encoding](#3.2).

Sources: [sklearn/preprocessing/_encoders.py:30-33](), [doc/modules/preprocessing.rst:412-420]()

## Key Implementation Patterns

### Sparse Data Handling

Many transformers support sparse matrices to avoid memory exhaustion:

**Sparse Processing Logic**

```mermaid
graph TD
    Input["Input X<br/>sparse matrix"]
    
    subgraph "sklearn.utils.sparsefuncs"
        MeanVar["mean_variance_axis()<br/>Compute stats"]
        InplaceScale["inplace_column_scale()<br/>Scale columns"]
        RowNorm["inplace_csr_row_normalize_l2()"]
    end
    
    Input --> MeanVar
    MeanVar --> InplaceScale
    InplaceScale --> Output["Transformed Sparse X"]
```

Key sparse utilities used in `_data.py`:
- `mean_variance_axis()`: Computes mean and variance along an axis [sklearn/preprocessing/_data.py:43]().
- `inplace_column_scale()`: Scales columns of a sparse matrix in-place [sklearn/preprocessing/_data.py:42]().
- `safe_sparse_dot()`: Handles dot products between sparse and dense operands [sklearn/utils/extmath.py:166-194]().

Sources: [sklearn/preprocessing/_data.py:38-49](), [sklearn/utils/extmath.py:60-85]()

### Input Validation and Feature Names

Transformers use consistent validation patterns to ensure data integrity:

- **`validate_data`**: The primary method for input validation in estimators [sklearn/preprocessing/_data.py:55]().
- **`get_feature_names_out`**: All transformers implement this to track feature transformations through pipelines [sklearn/preprocessing/tests/test_encoders.py:126-157]().

Sources: [sklearn/preprocessing/_encoders.py:24-28](), [sklearn/preprocessing/_data.py:50-56]()

---

# Page: Data Preprocessing & Scaling

# Data Preprocessing & Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sklearn/cluster/_hierarchical_fast.pyx](sklearn/cluster/_hierarchical_fast.pyx)
- [sklearn/feature_extraction/_hashing_fast.pyx](sklearn/feature_extraction/_hashing_fast.pyx)
- [sklearn/preprocessing/_data.py](sklearn/preprocessing/_data.py)
- [sklearn/preprocessing/tests/test_data.py](sklearn/preprocessing/tests/test_data.py)
- [sklearn/utils/_typedefs.pxd](sklearn/utils/_typedefs.pxd)
- [sklearn/utils/_typedefs.pyx](sklearn/utils/_typedefs.pyx)
- [sklearn/utils/_vector_sentinel.pxd](sklearn/utils/_vector_sentinel.pxd)
- [sklearn/utils/_vector_sentinel.pyx](sklearn/utils/_vector_sentinel.pyx)
- [sklearn/utils/extmath.py](sklearn/utils/extmath.py)
- [sklearn/utils/fixes.py](sklearn/utils/fixes.py)
- [sklearn/utils/sparsefuncs.py](sklearn/utils/sparsefuncs.py)
- [sklearn/utils/sparsefuncs_fast.pyx](sklearn/utils/sparsefuncs_fast.pyx)
- [sklearn/utils/tests/test_extmath.py](sklearn/utils/tests/test_extmath.py)
- [sklearn/utils/tests/test_fixes.py](sklearn/utils/tests/test_fixes.py)
- [sklearn/utils/tests/test_sparsefuncs.py](sklearn/utils/tests/test_sparsefuncs.py)
- [sklearn/utils/tests/test_typedefs.py](sklearn/utils/tests/test_typedefs.py)

</details>



This page documents the data preprocessing and scaling transformers in scikit-learn, which standardize and normalize features before feeding them to machine learning models. These transformers apply various scaling techniques to ensure features are on comparable scales, improving model convergence and performance.

**Scope**: This page covers scaling and normalization transformers (`StandardScaler`, `MinMaxScaler`, `RobustScaler`, etc.) and related utilities. For categorical encoding, see [Categorical Feature Encoding](#3.2). For composition of transformers, see [Pipelines & Composition](#3.4).

## Overview

The preprocessing module provides transformers that scale, center, normalize, and transform features. All transformers inherit from `BaseEstimator` and `TransformerMixin`, following scikit-learn's standard estimator API with `fit()`, `transform()`, and often `fit_transform()` methods.

### System Architecture to Code Entity Mapping

This diagram maps high-level scaling concepts to the specific Python classes and Mixins implemented in the codebase.

```mermaid
graph TB
    subgraph "Base Classes & Mixins"
        BaseEst["BaseEstimator<br/>(sklearn.base)"]
        TransMixin["TransformerMixin<br/>(sklearn.base)"]
        OneToOne["OneToOneFeatureMixin<br/>(sklearn.base)"]
        Callback["CallbackSupportMixin<br/>(sklearn.callback)"]
    end
    
    subgraph "Scaling Transformers [sklearn/preprocessing/_data.py]"
        StandardScaler["StandardScaler<br/>Centers to mean=0, std=1"]
        MinMaxScaler["MinMaxScaler<br/>Scales to [min, max] range"]
        MaxAbsScaler["MaxAbsScaler<br/>Scales by max absolute value"]
        RobustScaler["RobustScaler<br/>Uses median and IQR"]
    end
    
    subgraph "Normalization & Transform [sklearn/preprocessing/_data.py]"
        Normalizer["Normalizer<br/>Normalizes samples to unit norm"]
        Binarizer["Binarizer<br/>Thresholds to binary values"]
        QuantileTransformer["QuantileTransformer<br/>Maps to quantile distribution"]
        PowerTransformer["PowerTransformer<br/>Yeo-Johnson or Box-Cox"]
    end
    
    BaseEst --> StandardScaler
    BaseEst --> MinMaxScaler
    BaseEst --> MaxAbsScaler
    BaseEst --> RobustScaler
    BaseEst --> Normalizer
    
    TransMixin --> StandardScaler
    TransMixin --> MinMaxScaler
    TransMixin --> MaxAbsScaler
    
    OneToOne --> StandardScaler
    OneToOne --> MinMaxScaler
    OneToOne --> MaxAbsScaler
    
    Callback --> StandardScaler
    Callback --> MinMaxScaler
```

**Sources**: [sklearn/preprocessing/_data.py:12-37](), [sklearn/preprocessing/_data.py:60-80]()

## StandardScaler

`StandardScaler` standardizes features by removing the mean and scaling to unit variance. The standardization formula is: `z = (x - u) / s`, where `u` is the mean and `s` is the standard deviation.

### Implementation Details

`StandardScaler` implements `OneToOneFeatureMixin` and `TransformerMixin` [sklearn/preprocessing/_data.py:741-746](). It relies on `_incremental_mean_and_var` for its core statistical computations to support both batch and incremental fitting [sklearn/preprocessing/_data.py:996-1010]().

**Key Attributes**:
- `mean_`: ndarray of shape (n_features,) - Per feature mean [sklearn/preprocessing/_data.py:843-844]()
- `var_`: ndarray of shape (n_features,) - Per feature variance [sklearn/preprocessing/_data.py:846-847]()
- `scale_`: ndarray of shape (n_features,) - Per feature standard deviation (sqrt of var_) [sklearn/preprocessing/_data.py:850-851]()
- `n_samples_seen_`: int or ndarray - Number of samples processed [sklearn/preprocessing/_data.py:839-841]()

### Incremental Learning with partial_fit

`StandardScaler` supports incremental learning through `partial_fit()`, which updates statistics without requiring all data in memory. This is critical for large datasets.

```mermaid
graph TB
    subgraph "Data Flow in partial_fit()"
        Input["Input Batch X"]
        Validate["validate_data(X, ...)<br/>(sklearn.utils.validation)"]
        
        subgraph "Stat Update [sklearn.utils.extmath]"
            IncrMeanVar["_incremental_mean_and_var()<br/>Update mean_, var_, n_samples_seen_"]
        end
        
        Finalize["_handle_zeros_in_scale()<br/>Compute scale_ = sqrt(var_)"]
    end
    
    Input --> Validate
    Validate --> IncrMeanVar
    IncrMeanVar --> Finalize
```

The algorithm uses Chan-Golub-LeVeque's algorithm for numerically stable variance computation, implemented in `_incremental_mean_and_var` [sklearn/utils/extmath.py:1003-1040]().

**Sources**: [sklearn/preprocessing/_data.py:927-1063](), [sklearn/utils/extmath.py:1003-1040]()

### Handling Constant Features

`StandardScaler` detects near-constant features to avoid division by zero using `_is_constant_feature` [sklearn/preprocessing/_data.py:83-98](). It sets their scale to 1.0 via `_handle_zeros_in_scale` [sklearn/preprocessing/_data.py:101-133]().

| Condition | Logic in `_is_constant_feature` | Action |
|-----------|---------------------------------|--------|
| Near-zero variance | `var <= n_samples * eps * var + (n_samples * mean * eps)**2` | Scale set to 1.0 |
| Standard Case | `var > upper_bound` | Scale = `sqrt(var)` |

**Sources**: [sklearn/preprocessing/_data.py:82-133]()

## MinMaxScaler

`MinMaxScaler` scales features to a given range (default [0, 1]). It is sensitive to outliers as it uses the absolute minimum and maximum values.

### Implementation

**Key Attributes**:
- `data_min_`: ndarray - Per feature minimum [sklearn/preprocessing/_data.py:408-409]()
- `data_max_`: ndarray - Per feature maximum [sklearn/preprocessing/_data.py:411-412]()
- `scale_`: ndarray - Per feature relative scaling factor [sklearn/preprocessing/_data.py:417-418]()
- `min_`: ndarray - Per feature adjustment for minimum [sklearn/preprocessing/_data.py:420-421]()

**Clipping Behavior**:
When `clip=True`, transformed values are restricted to `feature_range` using `xp.clip` [sklearn/preprocessing/_data.py:569-575]().

**Sources**: [sklearn/preprocessing/_data.py:304-621]()

## MaxAbsScaler

`MaxAbsScaler` scales each feature by its maximum absolute value. It is designed to preserve sparsity in the data as it does not shift or center the features [sklearn/preprocessing/_data.py:1164-1175]().

**Key Features**:
- Preserves zero entries in sparse matrices [sklearn/preprocessing/_data.py:1189-1191]().
- Scales data to the range [-1, 1].
- Attributes: `max_abs_` and `scale_` [sklearn/preprocessing/_data.py:1238-1243]().

**Sources**: [sklearn/preprocessing/_data.py:1159-1347]()

## RobustScaler

`RobustScaler` removes the median and scales the data according to the quantile range (defaults to IQR: 25th and 75th percentiles) [sklearn/preprocessing/_data.py:1354-1365]().

**Attributes**:
- `center_`: ndarray - Per feature median [sklearn/preprocessing/_data.py:1437-1438]().
- `scale_`: ndarray - Per feature (scaled) quantile range [sklearn/preprocessing/_data.py:1440-1441]().

**Sources**: [sklearn/preprocessing/_data.py:1349-1604]()

## Handling Sparse Data

Handling sparse data is a core technical requirement for scikit-learn preprocessing. Most scalers implement specific logic to handle `scipy.sparse` formats (CSR/CSC) without densifying them.

### Sparse Operation Mapping

The following diagram bridges the "Sparse Scaling" concept to the low-level Cython and utility functions used for implementation.

```mermaid
graph LR
    subgraph "Sparse Data Interface"
        X["X (CSR/CSC Matrix)"]
    end
    
    subgraph "Mean/Var Computation [sklearn/utils/sparsefuncs.py]"
        MVA["mean_variance_axis()"]
        IMVA["incr_mean_variance_axis()"]
    end
    
    subgraph "Cython Kernels [sklearn/utils/sparsefuncs_fast.pyx]"
        CSR_MV["_csr_mean_variance_axis0"]
        CSC_MV["_csc_mean_variance_axis0"]
    end
    
    X --> MVA
    MVA --> CSR_MV
    MVA --> CSC_MV
    IMVA --> CSR_MV
```

**Implementation Details**:
- `StandardScaler`: Refuses to center sparse matrices (`with_mean=True`) to avoid memory exhaustion [sklearn/preprocessing/_data.py:189-192]().
- `mean_variance_axis`: Dispatches to Cython-optimized `_csr_mean_var_axis0` or `_csc_mean_var_axis0` [sklearn/utils/sparsefuncs.py:157-174]().
- `inplace_column_scale`: Efficiently scales CSR data by modifying `X.data` in-place using `X.indices` [sklearn/utils/sparsefuncs.py:42-80]().

**Sources**: [sklearn/utils/sparsefuncs.py:101-177](), [sklearn/utils/sparsefuncs_fast.pyx:51-183](), [sklearn/preprocessing/_data.py:189-205]()

## Array API Support

Preprocessing transformers use the Array API to support non-NumPy backends like PyTorch and CuPy.

**Key Integration Points**:
- `get_namespace(X)`: Used to retrieve the library namespace (e.g., `numpy`, `torch`) [sklearn/preprocessing/_data.py:27-31]().
- `_max_precision_float_dtype`: Ensures high-precision accumulators are used for statistics [sklearn/preprocessing/_data.py:94]().
- `supported_float_dtypes`: Filters input to valid floating-point types for the specific device [sklearn/preprocessing/_data.py:30]().

**Sources**: [sklearn/preprocessing/_data.py:22-31](), [sklearn/utils/_array_api.py:15-30]()

## Summary of Standalone Functions

| Concept | Class | Standalone Function | Source |
|---------|-------|---------------------|--------|
| Standardization | `StandardScaler` | `scale()` | [sklearn/preprocessing/_data.py:146]() |
| Min-Max Scaling | `MinMaxScaler` | `minmax_scale()` | [sklearn/preprocessing/_data.py:623]() |
| Max-Abs Scaling | `MaxAbsScaler` | `maxabs_scale()` | [sklearn/preprocessing/_data.py:1123]() |
| Robust Scaling | `RobustScaler` | `robust_scale()` | [sklearn/preprocessing/_data.py:1607]() |
| Normalization | `Normalizer` | `normalize()` | [sklearn/preprocessing/_data.py:1924]() |

**Sources**: [sklearn/preprocessing/_data.py:60-80]()

---

# Page: Categorical Feature Encoding

# Categorical Feature Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/images/target_encoder_cross_validation.svg](doc/images/target_encoder_cross_validation.svg)
- [doc/modules/preprocessing.rst](doc/modules/preprocessing.rst)
- [doc/whats_new/upcoming_changes/sklearn.preprocessing/34392.efficiency.rst](doc/whats_new/upcoming_changes/sklearn.preprocessing/34392.efficiency.rst)
- [doc/whats_new/v0.24.rst](doc/whats_new/v0.24.rst)
- [doc/whats_new/v1.0.rst](doc/whats_new/v1.0.rst)
- [examples/ensemble/plot_gradient_boosting_categorical.py](examples/ensemble/plot_gradient_boosting_categorical.py)
- [examples/preprocessing/plot_target_encoder.py](examples/preprocessing/plot_target_encoder.py)
- [examples/preprocessing/plot_target_encoder_cross_val.py](examples/preprocessing/plot_target_encoder_cross_val.py)
- [examples/release_highlights/plot_release_highlights_1_3_0.py](examples/release_highlights/plot_release_highlights_1_3_0.py)
- [sklearn/naive_bayes.py](sklearn/naive_bayes.py)
- [sklearn/preprocessing/_discretization.py](sklearn/preprocessing/_discretization.py)
- [sklearn/preprocessing/_encoders.py](sklearn/preprocessing/_encoders.py)
- [sklearn/preprocessing/_label.py](sklearn/preprocessing/_label.py)
- [sklearn/preprocessing/_target_encoder.py](sklearn/preprocessing/_target_encoder.py)
- [sklearn/preprocessing/_target_encoder_fast.pyx](sklearn/preprocessing/_target_encoder_fast.pyx)
- [sklearn/preprocessing/tests/test_discretization.py](sklearn/preprocessing/tests/test_discretization.py)
- [sklearn/preprocessing/tests/test_encoders.py](sklearn/preprocessing/tests/test_encoders.py)
- [sklearn/preprocessing/tests/test_label.py](sklearn/preprocessing/tests/test_label.py)
- [sklearn/preprocessing/tests/test_target_encoder.py](sklearn/preprocessing/tests/test_target_encoder.py)
- [sklearn/tests/test_naive_bayes.py](sklearn/tests/test_naive_bayes.py)
- [sklearn/utils/_encode.py](sklearn/utils/_encode.py)
- [sklearn/utils/class_weight.py](sklearn/utils/class_weight.py)
- [sklearn/utils/multiclass.py](sklearn/utils/multiclass.py)
- [sklearn/utils/tests/test_class_weight.py](sklearn/utils/tests/test_class_weight.py)
- [sklearn/utils/tests/test_multiclass.py](sklearn/utils/tests/test_multiclass.py)

</details>



## Purpose and Scope

This page documents scikit-learn's categorical feature encoding systems, which transform categorical variables into numerical representations suitable for machine learning algorithms. The core encoders—`OneHotEncoder`, `OrdinalEncoder`, and `TargetEncoder`—are implemented in the `sklearn.preprocessing` module and inherit from a common `_BaseEncoder` base class.

For general data preprocessing and scaling of numerical features, see [Data Preprocessing & Scaling](3.1). For pipeline composition that uses these encoders, see [Pipelines & Composition](3.4).

---

## Encoder Architecture Overview

The categorical encoding system in scikit-learn follows a hierarchical class structure where all encoders inherit from `_BaseEncoder`, which provides shared functionality for category management, validation, and transformation.

### Encoder Class Hierarchy

```mermaid
graph TB
    BaseEstimator["BaseEstimator<br/>sklearn.base"]
    TransformerMixin["TransformerMixin<br/>sklearn.base"]
    OneToOneFeatureMixin["OneToOneFeatureMixin<br/>sklearn.base"]
    
    _BaseEncoder["_BaseEncoder<br/>preprocessing._encoders"]
    
    OneHotEncoder["OneHotEncoder<br/>preprocessing._encoders"]
    OrdinalEncoder["OrdinalEncoder<br/>preprocessing._encoders"]
    TargetEncoder["TargetEncoder<br/>preprocessing._target_encoder"]
    
    BaseEstimator --> _BaseEncoder
    TransformerMixin --> _BaseEncoder
    
    _BaseEncoder --> OneHotEncoder
    _BaseEncoder --> OrdinalEncoder
    _BaseEncoder --> TargetEncoder
    
    OneToOneFeatureMixin --> TargetEncoder
```

**Sources:** [sklearn/preprocessing/_encoders.py:33-75](), [sklearn/preprocessing/_target_encoder.py:24]()

### Core Components Summary

| Component | File Location | Primary Responsibility |
|-----------|--------------|------------------------|
| `_BaseEncoder` | `sklearn/preprocessing/_encoders.py:33-471` | Base class providing category detection, validation, and infrequent category handling |
| `OneHotEncoder` | `sklearn/preprocessing/_encoders.py:473-1220` | Creates binary columns for each category (one-hot encoding) |
| `OrdinalEncoder` | `sklearn/preprocessing/_encoders.py:1223-1555` | Maps categories to integer values (ordinal encoding) |
| `TargetEncoder` | `sklearn/preprocessing/_target_encoder.py:24-441` | Encodes categories based on target variable statistics |

**Sources:** [sklearn/preprocessing/_encoders.py:30-33](), [sklearn/preprocessing/_target_encoder.py:24]()

---

## _BaseEncoder: Common Functionality

`_BaseEncoder` implements the shared logic used by all categorical encoders. It handles category discovery, validation of input data, and management of infrequent categories.

### Key Methods and Attributes

```mermaid
graph LR
    subgraph "_BaseEncoder Core Methods"
        _check_X["_check_X()<br/>Validate input and extract features"]
        _fit["_fit()<br/>Discover categories from training data"]
        _transform["_transform()<br/>Convert categories to integer codes"]
        _fit_infrequent["_fit_infrequent_category_mapping()<br/>Identify infrequent categories"]
        _map_infrequent["_map_infrequent_categories()<br/>Group infrequent into single category"]
    end
    
    subgraph "Fitted Attributes"
        categories_["categories_<br/>List of unique categories per feature"]
        infrequent_indices["_infrequent_indices<br/>Indices of infrequent categories"]
        default_to_infrequent["_default_to_infrequent_mappings<br/>Mapping arrays for grouping"]
    end
    
    _fit --> categories_
    _fit --> _fit_infrequent
    _fit_infrequent --> infrequent_indices
    _fit_infrequent --> default_to_infrequent
    _transform --> _map_infrequent
```

**Sources:** [sklearn/preprocessing/_encoders.py:33-471]()

### Category Discovery Process

The `_fit()` method orchestrates category discovery for each feature:

1. **Validation**: Calls `_check_X()` to validate input and extract features column-by-column [sklearn/preprocessing/_encoders.py:40-75]()
2. **Category Detection**: For each feature, uses `_unique()` utility to find unique values [sklearn/preprocessing/_encoders.py:107]()
3. **Category Storage**: Stores discovered categories in `categories_` list [sklearn/preprocessing/_encoders.py:172]()
4. **Infrequent Handling**: If enabled, identifies and maps infrequent categories [sklearn/preprocessing/_encoders.py:186-191]()

**Data Type Handling**:
- **Object dtype**: Categories preserved as-is, sorted if possible [sklearn/preprocessing/_encoders.py:106-112]()
- **Numeric dtype**: Categories must be sorted; validation enforces this [sklearn/preprocessing/_encoders.py:151-159]()
- **String dtype**: Converted to object dtype to avoid truncation [sklearn/preprocessing/_encoders.py:114-121]()

**Sources:** [sklearn/preprocessing/_encoders.py:77-191]()

### Transformation Pipeline

```mermaid
graph TD
    Input["Input X<br/>Raw categorical data"]
    
    _check_X["_check_X()<br/>Validate and extract columns"]
    
    _transform_call["_transform()<br/>Main transformation method"]
    
    subgraph "Per-Feature Processing"
        check_unknown["_check_unknown()<br/>Identify unknown categories"]
        encode["_encode()<br/>Map to integer codes"]
        X_int["X_int array<br/>Integer-encoded data"]
        X_mask["X_mask array<br/>Valid value indicators"]
    end
    
    _map_infrequent["_map_infrequent_categories()<br/>Group infrequent categories"]
    
    Output["Output<br/>Encoded X_int and X_mask"]
    
    Input --> _check_X
    _check_X --> _transform_call
    _transform_call --> check_unknown
    check_unknown --> encode
    encode --> X_int
    encode --> X_mask
    X_int --> _map_infrequent
    X_mask --> _map_infrequent
    _map_infrequent --> Output
```

**Sources:** [sklearn/preprocessing/_encoders.py:193-264]()

---

## OneHotEncoder

`OneHotEncoder` converts categorical features into a binary matrix representation where each category becomes a separate binary feature. This is the most common encoding for nominal (unordered) categorical variables.

### Encoding Scheme

For a feature with categories `[cat1, cat2, cat3]`, each sample is encoded as:
- `cat1` → `[1, 0, 0]`
- `cat2` → `[0, 1, 0]`
- `cat3` → `[0, 0, 1]`

### Key Parameters and Behaviors

| Parameter | Values | Description |
|-----------|--------|-------------|
| `sparse_output` | `True`/`False` | Return sparse CSR matrix (default) or dense array [sklearn/preprocessing/_encoders.py:546-551]() |
| `drop` | `None`, `'first'`, `'if_binary'`, array | Drop one category per feature to avoid collinearity [sklearn/preprocessing/_encoders.py:513-544]() |
| `handle_unknown` | `'error'`, `'ignore'`, `'infrequent_if_exist'`, `'warn'` | Strategy for unknown categories during transform [sklearn/preprocessing/_encoders.py:556-585]() |
| `min_frequency` | int or float | Minimum frequency for category to not be infrequent [sklearn/preprocessing/_encoders.py:587-598]() |
| `max_categories` | int | Maximum categories per feature (rest marked infrequent) [sklearn/preprocessing/_encoders.py:600-616]() |

**Sources:** [sklearn/preprocessing/_encoders.py:473-650]()

### Transform Implementation

```mermaid
graph TD
    fit_transform["fit_transform(X, y)"]
    
    subgraph "Fit Phase"
        base_fit["_BaseEncoder._fit()<br/>Discover categories"]
        compute_drop["_compute_drop_idx()<br/>Determine columns to drop"]
        drop_idx_["Store drop_idx_ attribute"]
    end
    
    subgraph "Transform Phase"
        base_transform["_BaseEncoder._transform()<br/>Get integer codes"]
        X_int["X_int: Integer encoded<br/>X_mask: Valid indicators"]
        
        create_matrix["_transform_new()<br/>Create one-hot matrix"]
        
        subgraph "Matrix Creation"
            determine_shape["Calculate output shape<br/>n_samples x n_features_out"]
            allocate["Allocate sparse/dense matrix"]
            fill["Fill with 1s at encoded positions"]
            handle_drop["Zero out dropped columns"]
            handle_unknown["Zero out unknown values"]
        end
    end
    
    Output["Sparse CSR or dense array"]
    
    fit_transform --> base_fit
    base_fit --> compute_drop
    compute_drop --> drop_idx_
    drop_idx_ --> base_transform
    base_transform --> X_int
    X_int --> create_matrix
    create_matrix --> determine_shape
    determine_shape --> allocate
    allocate --> fill
    fill --> handle_drop
    handle_drop --> handle_unknown
    handle_unknown --> Output
```

**Sources:** [sklearn/preprocessing/_encoders.py:754-916]()

### Drop Parameter Logic

The `drop` parameter prevents perfect multicollinearity in linear models by removing one category column:

1. **`drop='first'`**: Removes the first category for each feature [sklearn/preprocessing/_encoders.py:1093-1098]()
2. **`drop='if_binary'`**: Only drops first category if feature has exactly 2 categories [sklearn/preprocessing/_encoders.py:1099-1111]()
3. **`drop=array`**: Drops specified categories per feature [sklearn/preprocessing/_encoders.py:1112-1157]()

The drop indices are computed in `_compute_drop_idx()` and stored in `drop_idx_` attribute [sklearn/preprocessing/_encoders.py:1050-1168]().

**Sources:** [sklearn/preprocessing/_encoders.py:1050-1168]()

---

## OrdinalEncoder

`OrdinalEncoder` maps each category to an integer value. Unlike `OneHotEncoder`, it creates a single column per feature. This is suitable for ordinal (ordered) categorical variables or as preprocessing for tree-based models.

### Encoding Scheme

For a feature with categories `[low, medium, high]`:
- `low` → `0`
- `medium` → `1`  
- `high` → `2`

### Key Parameters

| Parameter | Values | Description |
|-----------|--------|-------------|
| `handle_unknown` | `'error'`, `'use_encoded_value'` | Strategy for unknown categories [sklearn/preprocessing/_encoders.py:1320-1333]() |
| `unknown_value` | int or np.nan | Value to use for unknown categories when `handle_unknown='use_encoded_value'` [sklearn/preprocessing/_encoders.py:1335-1339]() |
| `encoded_missing_value` | int or np.nan | Value to encode missing values (NaN, None) [sklearn/preprocessing/_encoders.py:1341-1346]() |

**Sources:** [sklearn/preprocessing/_encoders.py:1223-1370]()

### Transform Process

The transform is simpler than `OneHotEncoder` since it directly returns the integer-encoded matrix:

```mermaid
graph LR
    Input["Input X"]
    base_transform["_BaseEncoder._transform()<br/>Get X_int, X_mask"]
    handle_missing["Replace missing values<br/>with encoded_missing_value"]
    handle_unknown_vals["Replace unknown values<br/>with unknown_value"]
    Output["X_int array"]
    
    Input --> base_transform
    base_transform --> handle_missing
    handle_missing --> handle_unknown_vals
    handle_unknown_vals --> Output
```

**Sources:** [sklearn/preprocessing/_encoders.py:1451-1511]()

The key logic occurs in the `transform()` method:
1. Call `_BaseEncoder._transform()` to get integer codes [sklearn/preprocessing/_encoders.py:1477]()
2. Handle missing values by replacing them with `encoded_missing_value` [sklearn/preprocessing/_encoders.py:1481-1495]()
3. Handle unknown values if `handle_unknown='use_encoded_value'` [sklearn/preprocessing/_encoders.py:1497-1508]()

**Sources:** [sklearn/preprocessing/_encoders.py:1451-1511]()

---

## TargetEncoder

`TargetEncoder` is a supervised encoding method that replaces categories with statistics derived from the target variable. It uses a shrinkage technique to prevent overfitting and employs cross-fitting during training to avoid target leakage.

### Encoding Strategy

Each category is encoded as a weighted average of:
- The mean target value for samples in that category (category-specific mean)
- The overall mean target value (global mean)

The weight is controlled by the `smooth` parameter, which can be set manually or computed automatically using empirical Bayes [sklearn/preprocessing/_target_encoder.py:91-95]().

### Cross-Fitting to Prevent Overfitting

```mermaid
graph TB
    subgraph "Training Data Split (K-Fold)"
        Fold1["Fold 1"]
        Fold2["Fold 2"]
        Fold3["Fold 3"]
        Fold4["Fold 4"]
        Fold5["Fold 5"]
    end
    
    subgraph "Iteration 1: Encode Fold 1"
        Train1["Train on Folds 2-5<br/>Learn category means"]
        Encode1["Encode Fold 1<br/>Using learned means"]
    end
    
    subgraph "Iteration 2: Encode Fold 2"
        Train2["Train on Folds 1,3-5<br/>Learn category means"]
        Encode2["Encode Fold 2<br/>Using learned means"]
    end
    
    subgraph "Result"
        Combined["Combined encoded data<br/>No target leakage per fold"]
    end
    
    Fold1 --> Encode1
    Fold2 -.-> Train1
    Fold3 -.-> Train1
    Fold4 -.-> Train1
    Fold5 -.-> Train1
    Train1 --> Encode1
    
    Fold2 --> Encode2
    Fold1 -.-> Train2
    Fold3 -.-> Train2
    Fold4 -.-> Train2
    Fold5 -.-> Train2
    Train2 --> Encode2
    
    Encode1 --> Combined
    Encode2 --> Combined
```

**Important**: `fit(X, y).transform(X)` ≠ `fit_transform(X, y)` due to cross-fitting [sklearn/preprocessing/_target_encoder.py:52-54]().

**Sources:** [sklearn/preprocessing/_target_encoder.py:245-324](), [examples/preprocessing/plot_target_encoder_cross_val.py:1-195]()

### Target Types and Encoding Methods

| Target Type | Detection | Encoding Method |
|-------------|-----------|-----------------|
| `continuous` | Real-valued targets | Mean of target per category [sklearn/preprocessing/_target_encoder.py:282-283]() |
| `binary` | Two unique classes | Mean of binary target (probability) [sklearn/preprocessing/_target_encoder.py:282-283]() |
| `multiclass` | 3+ unique classes | Creates n_features × n_classes outputs, one per class using one-vs-all [sklearn/preprocessing/_target_encoder.py:302-308]() |

**Sources:** [sklearn/preprocessing/_target_encoder.py:70-89]()

### Smoothing Computation

The encoder supports two smoothing strategies:

**Manual Smoothing** (`smooth=float`):
```
encoded_value = (sum(y_in_category) + smooth * y_global) / (count_in_category + smooth)
```
Implementation: [sklearn/preprocessing/_target_encoder_fast.pyx:20-77]()

**Automatic Smoothing** (`smooth='auto'`):
Uses empirical Bayes to compute optimal lambda:
```
lambda = variance_category * n_category / (variance_category * n_category + variance_within_category)
encoded_value = lambda * mean_category + (1 - lambda) * mean_global
```
Implementation: [sklearn/preprocessing/_target_encoder_fast.pyx:80-167]()

**Sources:** [sklearn/preprocessing/_target_encoder.py:91-95](), [sklearn/preprocessing/_target_encoder_fast.pyx:1-168]()

### Fit and Transform Workflow

```mermaid
graph TD
    subgraph "fit_transform with Cross-Fitting"
        FT_Start["fit_transform(X, y)"]
        FT_FitAll["_fit_encodings_all()<br/>Learn categories on all data"]
        FT_CV["Create KFold or StratifiedKFold"]
        
        FT_Loop["For each CV fold"]
        FT_Train["Fit encodings on train fold"]
        FT_Encode["Encode test fold samples"]
        
        FT_Output["Return encoded X<br/>with cross-fitting"]
    end
    
    subgraph "fit + transform without Cross-Fitting"
        F_Start["fit(X, y)"]
        F_Fit["_fit_encodings_all()<br/>Learn encodings on all data"]
        F_Store["Store in encodings_ attribute"]
        
        T_Start["transform(X_test)"]
        T_Transform["_transform_X_ordinal()<br/>Use stored encodings_"]
        T_Output["Return encoded X_test<br/>Unknown → global mean"]
    end
    
    FT_Start --> FT_FitAll
    FT_FitAll --> FT_CV
    FT_CV --> FT_Loop
    FT_Loop --> FT_Train
    FT_Train --> FT_Encode
    FT_Encode --> FT_Loop
    FT_Loop --> FT_Output
    
    F_Start --> F_Fit
    F_Fit --> F_Store
    T_Start --> T_Transform
    F_Store -.used by.-> T_Transform
    T_Transform --> T_Output
```

**Sources:** [sklearn/preprocessing/_target_encoder.py:217-324]()

---

## Handling Unknown Categories

All encoders support different strategies for handling categories that appear during transform but were not seen during fit.

### Unknown Handling Strategies

```mermaid
graph TD
    Unknown["Unknown Category Encountered<br/>During Transform"]
    
    CheckStrategy{"handle_unknown<br/>parameter"}
    
    Error["handle_unknown='error'<br/>Raise ValueError"]
    Ignore["handle_unknown='ignore'<br/>Set all columns to 0"]
    Infrequent["handle_unknown='infrequent_if_exist'<br/>Map to infrequent category"]
    Warn["handle_unknown='warn'<br/>Issue warning + map to infrequent"]
    UseEncoded["handle_unknown='use_encoded_value'<br/>(OrdinalEncoder only)<br/>Use unknown_value"]
    
    Unknown --> CheckStrategy
    CheckStrategy -->|"error"| Error
    CheckStrategy -->|"ignore"| Ignore
    CheckStrategy -->|"infrequent_if_exist"| Infrequent
    CheckStrategy -->|"warn"| Warn
    CheckStrategy -->|"use_encoded_value"| UseEncoded
```

**Sources:** [sklearn/preprocessing/_encoders.py:214-261]()

### Implementation Details

The unknown category detection occurs in `_BaseEncoder._transform()`:

1. **Detection**: `_check_unknown()` compares values against `categories_[i]` [sklearn/preprocessing/_encoders.py:212]()
2. **Masking**: Invalid values marked in `X_mask` array [sklearn/preprocessing/_encoders.py:227]()
3. **Temporary Mapping**: Unknown values temporarily mapped to first category [sklearn/preprocessing/_encoders.py:243]()
4. **Final Handling**: Strategy applied based on `handle_unknown` parameter [sklearn/preprocessing/_encoders.py:214-261]()

For `OneHotEncoder`:
- `'ignore'` and `'infrequent_if_exist'` result in all-zero rows for unknown categories [sklearn/preprocessing/_encoders.py:817-835]()

For `OrdinalEncoder`:  
- `'use_encoded_value'` replaces unknown with `unknown_value` parameter [sklearn/preprocessing/_encoders.py:1497-1508]()

**Sources:** [sklearn/preprocessing/_encoders.py:193-264](), [sklearn/preprocessing/_encoders.py:817-835](), [sklearn/preprocessing/_encoders.py:1497-1508]()

---

## Infrequent Category Support

Encoders can automatically group rare categories into a single "infrequent" category to reduce dimensionality and prevent overfitting on rare values.

### Infrequent Category Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `min_frequency` | int or float | Minimum count (int) or proportion (float) for a category to be considered frequent [sklearn/preprocessing/_encoders.py:587-598]() |
| `max_categories` | int | Maximum number of categories per feature (includes the infrequent category) [sklearn/preprocessing/_encoders.py:600-616]() |

### Identification Logic

The infrequent category identification occurs in `_identify_infrequent()` [sklearn/preprocessing/_encoders.py:287-330]():

1. **Count-based thresholding**: If `min_frequency` is int, categories with count < threshold are infrequent
2. **Proportion-based thresholding**: If `min_frequency` is float, categories with proportion < threshold are infrequent  
3. **Top-K selection**: If `max_categories` is set, keep only the K-1 most frequent categories (plus infrequent)

```mermaid
graph TD
    Start["_fit_infrequent_category_mapping()"]
    
    CountCats["Count samples per category<br/>using _get_counts()"]
    
    CheckMinFreq{"min_frequency<br/>specified?"}
    
    ApplyMinFreq["Mark categories below threshold<br/>as infrequent"]
    
    CheckMaxCat{"max_categories<br/>specified?"}
    
    SelectTopK["Keep top max_categories-1<br/>most frequent categories"]
    
    CreateMapping["Create mapping array<br/>_default_to_infrequent_mappings"]
    
    StoreIndices["Store infrequent indices<br/>_infrequent_indices"]
    
    Start --> CountCats
    CountCats --> CheckMinFreq
    CheckMinFreq -->|Yes| ApplyMinFreq
    CheckMinFreq -->|No| CheckMaxCat
    ApplyMinFreq --> CheckMaxCat
    CheckMaxCat -->|Yes| SelectTopK
    CheckMaxCat -->|No| CreateMapping
    SelectTopK --> CreateMapping
    CreateMapping --> StoreIndices
```

**Sources:** [sklearn/preprocessing/_encoders.py:332-412]()

### Mapping Process

After infrequent categories are identified, they are mapped to a single integer code:

1. **Create Mapping Array**: For each feature, create `_default_to_infrequent_mappings[i]` array [sklearn/preprocessing/_encoders.py:385-412]()
2. **Frequent Categories**: Mapped to `[0, 1, ..., n_frequent-1]` [sklearn/preprocessing/_encoders.py:410]()
3. **Infrequent Categories**: All mapped to `n_frequent` (last position) [sklearn/preprocessing/_encoders.py:407]()

The mapping is applied during transform in `_map_infrequent_categories()` [sklearn/preprocessing/_encoders.py:414-464]().

**Sources:** [sklearn/preprocessing/_encoders.py:332-464]()

---

## Low-Level Encoding Utilities

The `sklearn.utils._encode` module provides low-level functions used by all encoders to handle categorical data processing.

### Utility Function Overview

```mermaid
graph LR
    subgraph "Core Functions"
        _unique["_unique()<br/>Find unique values<br/>with NaN support"]
        _encode["_encode()<br/>Map categories to integers"]
        _check_unknown["_check_unknown()<br/>Detect unseen categories"]
        _get_counts["_get_counts()<br/>Count occurrences"]
    end
    
    subgraph "Helper Functions"
        _unique_np["_unique_np()<br/>NumPy implementation"]
        _unique_python["_unique_python()<br/>Python object implementation"]
        _map_to_integer["_map_to_integer()<br/>Dict-based mapping"]
        _nandict["_nandict<br/>Dict with NaN key support"]
    end
    
    _unique --> _unique_np
    _unique --> _unique_python
    _encode --> _map_to_integer
    _map_to_integer --> _nandict
```

**Sources:** [sklearn/utils/_encode.py:1-291]()

### Function Specifications

**`_unique(values, return_inverse=False, return_counts=False)`** [sklearn/utils/_encode.py:14-52]()
- Returns sorted unique values with optional inverse indices and counts
- Handles NaN values correctly (consolidated to single NaN at end)
- Dispatches to NumPy or Python implementation based on dtype

**`_encode(values, uniques, check_unknown=True)`** [sklearn/utils/_encode.py:197-237]()
- Maps values to integer indices [0, n_uniques-1]
- For object dtype, uses dict-based mapping
- For numeric dtype, uses `searchsorted()` (requires sorted uniques)

**`_check_unknown(values, known_values, return_mask=False)`** [sklearn/utils/_encode.py:240-291]()
- Identifies values not present in `known_values`
- Optionally returns boolean mask of valid values
- Handles NaN and None as special cases in object arrays

**`_get_counts(values, uniques)`** [sklearn/utils/_encode.py:293-325]()
- Counts occurrences of each unique value
- Used for infrequent category detection

**Sources:** [sklearn/utils/_encode.py:1-325]()

### NaN and None Handling

The utilities implement special logic for missing values:

1. **NaN Consolidation**: Multiple NaN representations (np.nan, float('nan')) are treated as a single category [sklearn/utils/_encode.py:73-81]()
2. **None Handling**: None values in object arrays are preserved as distinct from NaN [sklearn/utils/_encode.py:100-107]()
3. **Position**: Missing values always appear last in the unique array [sklearn/utils/_encode.py:73-81]()

**Sources:** [sklearn/utils/_encode.py:55-92](), [sklearn/utils/_encode.py:110-145]()

---

## Integration with Pipelines

Categorical encoders are typically used as part of preprocessing pipelines. The `ColumnTransformer` is particularly useful for applying different encoders to different columns.

### Example Workflow

```mermaid
graph LR
    RawData["Raw DataFrame<br/>Mixed numeric/categorical"]
    
    subgraph "ColumnTransformer"
        NumericPipe["Numeric Features<br/>→ StandardScaler"]
        LowCardCat["Low Cardinality Categorical<br/>→ OneHotEncoder"]
        HighCardCat["High Cardinality Categorical<br/>→ TargetEncoder"]
    end
    
    CombinedFeatures["Combined Feature Matrix"]
    
    Model["Downstream Estimator<br/>(e.g., LogisticRegression)"]
    
    RawData --> NumericPipe
    RawData --> LowCardCat
    RawData --> HighCardCat
    NumericPipe --> CombinedFeatures
    LowCardCat --> CombinedFeatures
    HighCardCat --> CombinedFeatures
    CombinedFeatures --> Model
```

**Sources:** [examples/preprocessing/plot_target_encoder.py:106-162]()

This architecture enables mixed encoding strategies where different categorical features use different encoding schemes based on their cardinality and relationship with the target variable [examples/preprocessing/plot_target_encoder.py:134-162]().

**Sources:** [sklearn/preprocessing/_encoders.py:1-1555](), [sklearn/preprocessing/_target_encoder.py:1-441](), [sklearn/utils/_encode.py:1-325]()

---

# Page: Kernel Approximation

# Kernel Approximation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/modules/kernel_approximation.rst](doc/modules/kernel_approximation.rst)
- [doc/modules/neural_networks_supervised.rst](doc/modules/neural_networks_supervised.rst)
- [doc/modules/sgd.rst](doc/modules/sgd.rst)
- [sklearn/kernel_approximation.py](sklearn/kernel_approximation.py)
- [sklearn/neural_network/_base.py](sklearn/neural_network/_base.py)
- [sklearn/neural_network/_multilayer_perceptron.py](sklearn/neural_network/_multilayer_perceptron.py)
- [sklearn/neural_network/_rbm.py](sklearn/neural_network/_rbm.py)
- [sklearn/neural_network/tests/test_base.py](sklearn/neural_network/tests/test_base.py)
- [sklearn/neural_network/tests/test_mlp.py](sklearn/neural_network/tests/test_mlp.py)
- [sklearn/neural_network/tests/test_rbm.py](sklearn/neural_network/tests/test_rbm.py)
- [sklearn/tests/test_kernel_approximation.py](sklearn/tests/test_kernel_approximation.py)

</details>



## Purpose and Scope

This document describes scikit-learn's kernel approximation methods, which enable kernel-based algorithms to scale to large datasets by approximating kernel feature maps with lower-dimensional explicit representations. These methods transform input data into a feature space where linear methods can approximate the behavior of kernel methods, avoiding the computational cost of computing and storing full kernel matrices.

For information about data preprocessing and scaling, see [Data Preprocessing & Scaling](#3.1). For categorical feature encoding, see [Categorical Feature Encoding](#3.2). For composing transformations into pipelines, see [Pipelines & Composition](#3.4).

**Sources:** [sklearn/kernel_approximation.py:1-50]()

## System Overview

Kernel approximation methods provide explicit feature maps that approximate kernel functions. Instead of computing `K(x, y)` directly (which requires $O(n_{samples}^2)$ operations), these methods compute $\phi(x)$ and $\phi(y)$ such that $\langle\phi(x), \phi(y)\rangle \approx K(x, y)$, reducing kernel method complexity from $O(n_{samples}^2)$ to $O(n_{samples} \cdot n_{components})$ [doc/modules/kernel_approximation.rst:41-45]().

### Mapping Natural Language to Code Entities

The following diagram maps the mathematical concepts described in the documentation to the specific Python classes implemented in `sklearn/kernel_approximation.py`.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        RFF["Random Fourier Features"]
        TS["Tensor Sketch"]
        LowRank["Low-rank Approximation"]
        ChiHist["Histogram Kernels"]
    end

    subgraph "Code Entity Space (sklearn/kernel_approximation.py)"
        RBFSampler["RBFSampler"]
        PCS["PolynomialCountSketch"]
        Nystroem["Nystroem"]
        AC2S["AdditiveChi2Sampler"]
        SC2S["SkewedChi2Sampler"]
    end

    RFF --- RBFSampler
    TS --- PCS
    LowRank --- Nystroem
    ChiHist --- AC2S
    ChiHist --- SC2S
```

**Sources:** [sklearn/kernel_approximation.py:40-42](), [sklearn/kernel_approximation.py:248-251](), [sklearn/kernel_approximation.py:421-423](), [sklearn/kernel_approximation.py:581-583](), [sklearn/kernel_approximation.py:761-763]()

## Random Fourier Features (RBFSampler)

### RBFSampler Architecture

`RBFSampler` implements "Random Kitchen Sinks" to approximate the RBF (Gaussian) kernel $K(x, y) = \exp(-\gamma||x - y||^2)$ [doc/modules/kernel_approximation.rst:105-107](). The approximation is based on Bochner's theorem: a shift-invariant kernel can be represented as the Fourier transform of a non-negative measure.

```mermaid
graph TB
    subgraph "fit(X) Phase [sklearn/kernel_approximation.py]"
        ValidateX["validate_data(self, X)"]
        CheckGamma["gamma='scale'?<br/>1/(n_features * X.var())"]
        SampleWeights["random_weights_<br/>~ N(0, 2γ)"]
        SampleOffsets["random_offset_<br/>~ U(0, 2π)"]
    end
    
    subgraph "transform(X) Phase [sklearn/kernel_approximation.py]"
        ValidateXT["validate_data(self, X, reset=False)"]
        Project["projection = safe_sparse_dot(X, self.random_weights_)"]
        AddOffset["projection += self.random_offset_"]
        Cosine["np.cos(projection, out=projection)"]
        Scale["projection *= sqrt(2/n_components)"]
    end
    
    ValidateX --> CheckGamma
    CheckGamma --> SampleWeights
    SampleWeights --> SampleOffsets
    
    ValidateXT --> Project
    Project --> AddOffset
    AddOffset --> Cosine
    Cosine --> Scale
```

**Sources:** [sklearn/kernel_approximation.py:345-412](), [doc/modules/kernel_approximation.rst:105-135]()

### Key Implementation Details

| Attribute | Type | Description |
|-----------|------|-------------|
| `random_weights_` | ndarray | Random projection directions sampled from the Fourier transform of the RBF kernel [sklearn/kernel_approximation.py:284-287]() |
| `random_offset_` | ndarray | Random offsets in $[0, 2\pi]$ for the cosine transformation [sklearn/kernel_approximation.py:289-290]() |

The implementation matches input precision (float32/float64) to optimize memory and speed:
[sklearn/kernel_approximation.py:382-387]()

**Sources:** [sklearn/kernel_approximation.py:282-300](), [sklearn/kernel_approximation.py:382-387]()

## Polynomial Kernel Approximation (PolynomialCountSketch)

### Tensor Sketch via FFT

`PolynomialCountSketch` approximates $K(X, Y) = (\gamma \langle X, Y \rangle + coef0)^{degree}$ [sklearn/kernel_approximation.py:48-49](). It uses Tensor Sketch, which computes a Count Sketch of the outer product of a vector with itself using Fast Fourier Transforms (FFT) [sklearn/kernel_approximation.py:50-52]().

```mermaid
graph TB
    subgraph "Fit Logic [sklearn/kernel_approximation.py:148-182]"
        VH["indexHash_: Random indices [0, n_components)"]
        BH["bitHash_: Random {-1, 1}"]
    end
    
    subgraph "Transform Logic [sklearn/kernel_approximation.py:184-240]"
        ScaleX["X_gamma = sqrt(gamma) * X"]
        AddCoef["If coef0 != 0:<br/>Append sqrt(coef0) feature"]
        Sketch["Compute Count Sketch per degree"]
        FFT["fft(sketches, axis=2)"]
        Prod["np.prod(fft_sketches, axis=1)"]
        IFFT["real(ifft(prod))"]
    end

    VH --> BH
    BH -.-> Sketch
    ScaleX --> AddCoef
    AddCoef --> Sketch
    Sketch --> FFT
    FFT --> Prod
    Prod --> IFFT
```

**Sources:** [sklearn/kernel_approximation.py:40-245](), [sklearn/tests/test_kernel_approximation.py:52-76]()

## Additive Chi-Squared Kernel Approximation

### AdditiveChi2Sampler

This sampler provides an explicit feature map for the additive chi-squared kernel: $k(x, y) = \sum_i \frac{2x_iy_i}{x_i+y_i}$ [doc/modules/kernel_approximation.rst:163-165](). It is commonly used in computer vision for histogram data.

The transformation generates $2 \cdot sample\_steps - 1$ features for each input feature [doc/modules/kernel_approximation.rst:183-185]().
[sklearn/kernel_approximation.py:690-713]()

**Sources:** [sklearn/kernel_approximation.py:581-758](), [doc/modules/kernel_approximation.rst:156-185]()

### SkewedChi2Sampler

`SkewedChi2Sampler` approximates a "skewed chi-squared" kernel defined on the group $(-c, +\infty)$ [sklearn/tests/test_kernel_approximation.py:176-179](). It uses random Fourier features where weights are sampled from the secant hyperbolic distribution [sklearn/kernel_approximation.py:421-435]().

**Sources:** [sklearn/kernel_approximation.py:421-578](), [sklearn/tests/test_kernel_approximation.py:172-202]()

## Nystroem Method

The `Nystroem` class implements a general method for reduced rank approximations of kernels by subsampling rows/columns of the data [doc/modules/kernel_approximation.rst:38-40]().

### Data Flow in Nystroem

```mermaid
graph TD
    subgraph "fit(X) [sklearn/kernel_approximation.py:864-904]"
        Basis["Sample m indices<br/>components_ = X[indices]"]
        Kmm["K_mm = pairwise_kernels(components_)"]
        SVD["U, S, V = svd(K_mm)"]
        Norm["normalization_ = U / sqrt(S)"]
    end

    subgraph "transform(X) [sklearn/kernel_approximation.py:906-932]"
        Knm["K_nm = pairwise_kernels(X, components_)"]
        Out["X_new = Knm @ normalization_"]
    end

    Basis --> Kmm
    Kmm --> SVD
    SVD --> Norm
    Norm -.-> Out
    Knm --> Out
```

**Sources:** [sklearn/kernel_approximation.py:761-932](), [doc/modules/kernel_approximation.rst:36-89]()

## Common API Patterns

### Estimator Integration

All approximation methods inherit from `BaseEstimator` and `TransformerMixin`, ensuring compatibility with `Pipeline` and `GridSearchCV`.

| Class | Base Classes | Sparse Support |
|-------|--------------|----------------|
| `RBFSampler` | `TransformerMixin`, `BaseEstimator` | Yes (CSR) [sklearn/kernel_approximation.py:414-418]() |
| `Nystroem` | `TransformerMixin`, `BaseEstimator` | Yes (CSR) [sklearn/kernel_approximation.py:928-932]() |
| `PolynomialCountSketch` | `TransformerMixin`, `BaseEstimator` | Yes (CSC) [sklearn/kernel_approximation.py:242-245]() |

**Sources:** [sklearn/kernel_approximation.py:40-42](), [sklearn/kernel_approximation.py:248-250](), [sklearn/kernel_approximation.py:761-763]()

### Parameter Validation

Validation is handled via `_parameter_constraints`. For example, in `PolynomialCountSketch`:
[sklearn/kernel_approximation.py:130-136]()

```python
_parameter_constraints: dict = {
    "gamma": [Interval(Real, 0, None, closed="left")],
    "degree": [Interval(Integral, 1, None, closed="left")],
    "coef0": [Interval(Real, None, None, closed="neither")],
    "n_components": [Interval(Integral, 1, None, closed="left")],
    "random_state": ["random_state"],
}
```

**Sources:** [sklearn/kernel_approximation.py:130-136](), [sklearn/kernel_approximation.py:331-338](), [sklearn/kernel_approximation.py:496-500]()

### Integration with Linear Models

The primary use case for these samplers is to enable non-linear learning with efficient linear solvers like `SGDClassifier` [doc/modules/kernel_approximation.rst:20-23]().

```python
from sklearn.kernel_approximation import RBFSampler
from sklearn.linear_model import SGDClassifier

rbf_feature = RBFSampler(gamma=1, random_state=1)
X_features = rbf_feature.fit_transform(X)
clf = SGDClassifier(max_iter=5)
clf.fit(X_features, y)
```
[doc/modules/kernel_approximation.rst:110-120]()

**Sources:** [doc/modules/kernel_approximation.rst:1-120](), [sklearn/tests/test_kernel_approximation.py:60-69]()

---

# Page: Pipelines & Composition

# Pipelines & Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/modules/compose.rst](doc/modules/compose.rst)
- [doc/whats_new/upcoming_changes/metadata-routing/34224.fix.rst](doc/whats_new/upcoming_changes/metadata-routing/34224.fix.rst)
- [examples/applications/plot_cyclical_feature_engineering.py](examples/applications/plot_cyclical_feature_engineering.py)
- [examples/applications/plot_digits_denoising.py](examples/applications/plot_digits_denoising.py)
- [examples/compose/plot_column_transformer_mixed_types.py](examples/compose/plot_column_transformer_mixed_types.py)
- [examples/linear_model/plot_lasso_lars_ic.py](examples/linear_model/plot_lasso_lars_ic.py)
- [examples/linear_model/plot_lasso_model_selection.py](examples/linear_model/plot_lasso_model_selection.py)
- [examples/miscellaneous/plot_pipeline_display.py](examples/miscellaneous/plot_pipeline_display.py)
- [sklearn/_build_utils/version.py](sklearn/_build_utils/version.py)
- [sklearn/compose/_column_transformer.py](sklearn/compose/_column_transformer.py)
- [sklearn/compose/_target.py](sklearn/compose/_target.py)
- [sklearn/compose/tests/test_column_transformer.py](sklearn/compose/tests/test_column_transformer.py)
- [sklearn/compose/tests/test_target.py](sklearn/compose/tests/test_target.py)
- [sklearn/pipeline.py](sklearn/pipeline.py)
- [sklearn/preprocessing/_function_transformer.py](sklearn/preprocessing/_function_transformer.py)
- [sklearn/preprocessing/tests/test_function_transformer.py](sklearn/preprocessing/tests/test_function_transformer.py)
- [sklearn/tests/test_pipeline.py](sklearn/tests/test_pipeline.py)
- [sklearn/utils/_repr_html/fitted_attributes.py](sklearn/utils/_repr_html/fitted_attributes.py)
- [sklearn/utils/_repr_html/tests/test_attributes.py](sklearn/utils/_repr_html/tests/test_attributes.py)
- [sklearn/utils/_repr_html/tests/test_estimator.py](sklearn/utils/_repr_html/tests/test_estimator.py)
- [sklearn/utils/_set_output.py](sklearn/utils/_set_output.py)
- [sklearn/utils/tests/test_set_output.py](sklearn/utils/tests/test_set_output.py)

</details>



## Purpose and Scope

This document covers scikit-learn's composition tools for building complex machine learning workflows by chaining and combining multiple estimators. The primary classes documented here are `Pipeline`, `ColumnTransformer`, `FeatureUnion`, and `TransformedTargetRegressor`, along with their helper factory functions.

For information about the base estimator API and parameter management that composition classes build upon, see [BaseEstimator and Core Interfaces](). For information about using composition with hyperparameter search, see [Hyperparameter Search]() and [Cross-Validation]().

## Overview

Composition in scikit-learn refers to combining multiple estimators (transformers, predictors, or other estimators) into a single estimator that coordinates their execution. This serves three main purposes:

1. **Convenience**: Apply multiple transformations and a final predictor with a single `fit` and `predict` call.
2. **Safety**: Prevent data leakage in cross-validation by ensuring transformers are only fit on training data [doc/modules/compose.rst:45-49]().
3. **Parameter optimization**: Enable joint hyperparameter tuning across all steps using grid search [doc/modules/compose.rst:42-44]().

The composition tools fall into three patterns:
- **Sequential**: `Pipeline` chains estimators in sequence.
- **Parallel**: `FeatureUnion` applies transformers in parallel and concatenates results.
- **Heterogeneous**: `ColumnTransformer` applies different transformers to different columns.

```mermaid
graph TB
    subgraph "Sequential Composition"
        P1["Pipeline"] --> P2["Step 1: Transformer"]
        P2 --> P3["Step 2: Transformer"]
        P3 --> P4["Step 3: Estimator"]
    end
    
    subgraph "Parallel Composition"
        F1["FeatureUnion"] --> F2["Transformer A"]
        F1 --> F3["Transformer B"]
        F2 --> F4["Concatenate"]
        F3 --> F4
    end
    
    subgraph "Column-wise Composition"
        C1["ColumnTransformer"] --> C2["Transformer for cols 0,1"]
        C1 --> C3["Transformer for cols 2,3"]
        C1 --> C4["Remainder handler"]
        C2 --> C5["Concatenate"]
        C3 --> C5
        C4 --> C5
    end
```

Sources: [sklearn/pipeline.py:91-206](), [sklearn/compose/_column_transformer.py:67-289](), [doc/modules/compose.rst:1-26]()

## Pipeline: Sequential Composition

### Core Implementation

The `Pipeline` class chains estimators sequentially, where all steps except the last must be transformers (implementing `fit` and `transform`), and the last step can be any estimator [sklearn/pipeline.py:101-103]().

**Class Definition and Key Attributes:**

```mermaid
classDiagram
    class Pipeline {
        +list steps
        +str/object memory
        +bool verbose
        +list transform_input
        +Bunch named_steps
        +fit(X, y, **params)
        +transform(X, **params)
        +predict(X, **params)
        +fit_transform(X, y, **params)
        +fit_predict(X, y, **params)
        +get_params(deep)
        +set_params(**kwargs)
    }
    
    class _BaseComposition {
        +_validate_names(names)
        +_get_params(attr, deep)
        +_set_params(attr, **kwargs)
    }
    
    Pipeline --|> _BaseComposition
    
    class TransformerMixin {
        +fit_transform(X, y, **params)
    }
    
    Pipeline --|> TransformerMixin
```

Sources: [sklearn/pipeline.py:91-206](), [sklearn/utils/metaestimators.py]()

**Pipeline Construction:**

The `steps` parameter is a list of `(name, estimator)` tuples [sklearn/pipeline.py:126-130]():

```python
# Direct construction
Pipeline(steps=[('scaler', StandardScaler()), ('svc', SVC())])

# Using make_pipeline - auto-generates names
make_pipeline(StandardScaler(), SVC())
# Results in Pipeline(steps=[('standardscaler', StandardScaler()), ('svc', SVC())])
```

Sources: [sklearn/pipeline.py:216-220](), [sklearn/pipeline.py:1176-1245]()

### Parameter Routing with `__` Syntax

Parameters can be passed to specific pipeline steps using the `stepname__parameter` syntax [sklearn/pipeline.py:107-112]().

```mermaid
graph LR
    A["User calls<br/>pipe.fit(X, y,<br/>step1__param1=value1,<br/>step2__param2=value2)"]
    B["_check_method_params"]
    C["process_routing<br/>(if metadata routing enabled)"]
    D["Routed params<br/>per step"]
    E["step1.fit(X, y, param1=value1)"]
    F["step2.fit(X_transformed, y, param2=value2)"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
```

Sources: [sklearn/pipeline.py:404-431](), [sklearn/pipeline.py:268-288]()

**Key Implementation:**
- [sklearn/pipeline.py:404-431]() - `_check_method_params` splits parameters by `__` separator.
- [sklearn/pipeline.py:249-266]() - `get_params` aggregates parameters from all steps.
- [sklearn/pipeline.py:268-288]() - `set_params` forwards parameters to nested estimators.

### Memory Caching

The `memory` parameter enables caching of fitted transformers using the `joblib.Memory` interface [sklearn/pipeline.py:151-161]().

| Parameter | Type | Behavior |
|-----------|------|----------|
| `None` | default | No caching performed. |
| `str` | path | Path to the caching directory. |
| `joblib.Memory` | object | Uses provided joblib.Memory instance. |

**Implementation Details:**
- Caching triggers a clone of transformers before fitting [sklearn/pipeline.py:155-156]().
- The last step is never cached, even if it is a transformer [sklearn/pipeline.py:152-153]().
- `check_memory` utility validates the memory object [sklearn/pipeline.py:515]().

Sources: [sklearn/pipeline.py:512-560](), [doc/modules/compose.rst:199-271]()

### Transform Input Feature

The `transform_input` parameter enables transforming metadata (like validation sets) through the pipeline steps before passing it to the consumer [sklearn/pipeline.py:132-138]().

```mermaid
sequenceDiagram
    participant User
    participant Pipeline
    participant Step1
    participant Step2
    participant Step3
    
    User->>Pipeline: fit(X, y, val_X=X_val, val_y=y_val)
    Note over Pipeline: transform_input=['val_X']
    Pipeline->>Step1: fit(X, y)
    Pipeline->>Step1: transform(val_X)
    Note over Pipeline: Cache transformed val_X via _cached_transform
    Pipeline->>Step2: fit(X_t1, y, val_X=val_X_t1)
    Pipeline->>Step2: transform(X_t1)
    Pipeline->>Step3: fit(X_t2, y, val_X=val_X_t2)
```

By default, `X_val` is transformed [sklearn/pipeline.py:141-142](). The function `_cached_transform` handles the caching of these intermediate transformed values [sklearn/pipeline.py:53-90]().

Sources: [sklearn/pipeline.py:130-142](), [sklearn/pipeline.py:433-508](), [sklearn/pipeline.py:51-88]()

### Feature Name Propagation

Pipelines support `get_feature_names_out()` to track feature names through transformations [sklearn/pipeline.py:350-374]().

```python
# Feature names flow through pipeline
pipe = Pipeline([
    ('select', SelectKBest(k=2)),
    ('clf', LogisticRegression())
])
pipe.fit(X, y)
pipe[:-1].get_feature_names_out()  # Get names after selection
```

Sources: [sklearn/pipeline.py:350-374](), [doc/modules/compose.rst:125-151]()

## ColumnTransformer: Heterogeneous Data

### Architecture

`ColumnTransformer` applies different transformers to different subsets of columns and concatenates the results [sklearn/compose/_column_transformer.py:65-72]().

```mermaid
graph TB
    Input["Input Data<br/>X with N columns"]
    
    subgraph "Column Selection & Routing"
        CS["_validate_column_callables<br/>Resolve column specs"]
        TI["_transformer_to_input_indices<br/>Map transformer → column indices"]
        Rem["_validate_remainder<br/>Handle unspecified columns"]
    end
    
    subgraph "Parallel Transformation"
        T1["Transformer 1<br/>on columns [0, 1]"]
        T2["Transformer 2<br/>on column 'category'"]
        T3["Transformer 3<br/>on slice(3, 5)"]
        TR["Remainder Transformer<br/>on remaining columns"]
    end
    
    subgraph "Concatenation"
        Check["_validate_output<br/>Ensure all 2D"]
        Dense["Dense: hstack"]
        Sparse["Sparse: hstack<br/>if density > sparse_threshold"]
    end
    
    Output["Concatenated Output"]
    
    Input --> CS
    CS --> TI
    TI --> Rem
    
    Rem --> T1
    Rem --> T2
    Rem --> T3
    Rem --> TR
    
    T1 --> Check
    T2 --> Check
    T3 --> Check
    TR --> Check
    
    Check --> Dense
    Check --> Sparse
    
    Dense --> Output
    Sparse --> Output
```

Sources: [sklearn/compose/_column_transformer.py:67-289](), [sklearn/compose/_column_transformer.py:529-579]()

### Column Selection Methods

The `columns` parameter in each transformer tuple supports multiple selection methods [sklearn/compose/_column_transformer.py:92-101]():

| Method | Example | Input Types | Notes |
|--------|---------|-------------|-------|
| Integer index | `0` or `[0, 2]` | Arrays, DataFrames | Positional indexing |
| String names | `'city'` | DataFrames | Column name indexing |
| Slice | `slice(0, 3)` | Arrays, DataFrames | Range selection |
| Boolean mask | `[True, False]` | Arrays, DataFrames | Boolean indexing |
| Callable | `lambda X: [0, 1]` | Any | Dynamic selection at fit time |
| `make_column_selector` | `make_column_selector(dtype_include=np.number)` | DataFrames | Select by dtype or pattern |

Sources: [sklearn/compose/_column_transformer.py:95-104](), [sklearn/compose/_column_transformer.py:529-548]()

### Remainder Handling

The `remainder` parameter controls what happens to columns not specified in any transformer [sklearn/compose/_column_transformer.py:103-118]():

| Value | Behavior |
|-------|----------|
| `'drop'` (default) | Drop unspecified columns. |
| `'passthrough'` | Pass through unchanged. |
| Estimator | Apply estimator to remaining columns. |

Sources: [sklearn/compose/_column_transformer.py:106-120](), [sklearn/compose/_column_transformer.py:550-579]()

### Feature Name Propagation

`ColumnTransformer.get_feature_names_out()` generates feature names from all transformers [sklearn/compose/_column_transformer.py:606-712]().

**With `verbose_feature_names_out=True` (default):**
Prefixed with transformer name: `transformer1__feature1`.

**Custom formatting:**
- String template: `"{feature_name}__{transformer_name}"` [sklearn/compose/_column_transformer.py:157]().
- Callable: `verbose_feature_names_out=lambda t, f: f"{t}_{f}"` [sklearn/compose/_column_transformer.py:150-154]().

Sources: [sklearn/compose/_column_transformer.py:144-166](), [sklearn/compose/_column_transformer.py:606-712]()

### Sparse Output Handling

The `sparse_threshold` parameter (default 0.3) determines if the output is stacked as a sparse matrix based on overall density [sklearn/compose/_column_transformer.py:119-123]().

Sources: [sklearn/compose/_column_transformer.py:122-128](), [sklearn/compose/_column_transformer.py:749-804]()

## FeatureUnion: Parallel Composition

`FeatureUnion` applies multiple transformers in parallel and concatenates their outputs horizontally [sklearn/pipeline.py:996-1002]().

```mermaid
graph LR
    subgraph Input
        X["X (n_samples, n_features)"]
    end
    
    subgraph "FeatureUnion: Parallel Processing"
        T1["Transformer 1<br/>All features → k1 features"]
        T2["Transformer 2<br/>All features → k2 features"]
        T3["Transformer 3<br/>All features → k3 features"]
    end
    
    subgraph Output
        Concat["Concatenate<br/>(n_samples, k1+k2+k3)"]
    end
    
    X --> T1
    X --> T2
    X --> T3
    
    T1 --> Concat
    T2 --> Concat
    T3 --> Concat
```

Sources: [sklearn/pipeline.py:996-1100](), [doc/modules/compose.rst:358-420]()

## TransformedTargetRegressor

`TransformedTargetRegressor` transforms the target variable `y` before fitting a regressor [sklearn/compose/_target.py:28-35]().

```mermaid
sequenceDiagram
    participant User
    participant TTR as TransformedTargetRegressor
    participant Trans as Transformer
    participant Reg as Regressor
    
    Note over User,Reg: Training Phase
    User->>TTR: fit(X, y)
    TTR->>Trans: fit(y)
    TTR->>Trans: transform(y)
    Trans-->>TTR: y_transformed
    TTR->>Reg: fit(X, y_transformed)
    
    Note over User,Reg: Prediction Phase
    User->>TTR: predict(X)
    TTR->>Reg: predict(X)
    Reg-->>TTR: y_pred_transformed
    TTR->>Trans: inverse_transform(y_pred_transformed)
    Trans-->>TTR: y_pred_original
    TTR-->>User: y_pred_original
```

Sources: [sklearn/compose/_target.py:28-52](), [doc/modules/compose.rst:277-356]()

## Utility Subsystems

### Set Output API

The `_SetOutputMixin` and related utilities in `sklearn/utils/_set_output.py` manage how transformers return data containers (NumPy, Pandas, or Polars) [sklearn/utils/_set_output.py:255-266]().

**Container Adapters:**
- `PandasAdapter`: Handles `pd.DataFrame` and `pd.Series` [sklearn/utils/_set_output.py:104-143]().
- `PolarsAdapter`: Handles `pl.DataFrame` [sklearn/utils/_set_output.py:145-181]().

Sources: [sklearn/utils/_set_output.py:104-208](), [sklearn/pipeline.py:222-247]()

### FrozenEstimator

A `FrozenEstimator` is a wrapper that prevents an estimator from being fit [sklearn/base.py](). This is useful in pipelines where specific steps should remain static while others are trained.

### FunctionTransformer

`FunctionTransformer` wraps arbitrary callables into the scikit-learn transformer API [sklearn/preprocessing/_function_transformer.py:30-40]().

Sources: [sklearn/preprocessing/_function_transformer.py:30-153]()

## Factory Functions Summary

| Function | Creates | Auto-names |
|----------|---------|------------|
| `make_pipeline` | `Pipeline` | Yes, lowercase class name [sklearn/pipeline.py:1176](). |
| `make_union` | `FeatureUnion` | Yes, lowercase class name [sklearn/pipeline.py:1247](). |
| `make_column_transformer` | `ColumnTransformer` | Yes, lowercase class name [sklearn/compose/_column_transformer.py:1405](). |

Sources: [sklearn/pipeline.py:1176-1309](), [sklearn/compose/_column_transformer.py:1405-1514]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sklearn/feature_extraction/_dict_vectorizer.py](sklearn/feature_extraction/_dict_vectorizer.py)
- [sklearn/feature_extraction/_hash.py](sklearn/feature_extraction/_hash.py)
- [sklearn/feature_extraction/image.py](sklearn/feature_extraction/image.py)
- [sklearn/feature_extraction/tests/test_dict_vectorizer.py](sklearn/feature_extraction/tests/test_dict_vectorizer.py)
- [sklearn/feature_extraction/tests/test_feature_hasher.py](sklearn/feature_extraction/tests/test_feature_hasher.py)
- [sklearn/feature_extraction/tests/test_image.py](sklearn/feature_extraction/tests/test_image.py)
- [sklearn/feature_extraction/tests/test_text.py](sklearn/feature_extraction/tests/test_text.py)
- [sklearn/feature_extraction/text.py](sklearn/feature_extraction/text.py)
- [sklearn/utils/_param_validation.py](sklearn/utils/_param_validation.py)
- [sklearn/utils/tests/test_param_validation.py](sklearn/utils/tests/test_param_validation.py)

</details>



The `sklearn.feature_extraction` module provides utilities to extract features from "raw" data, such as text and images, into a format compatible with machine learning algorithms (typically NumPy arrays or SciPy sparse matrices). Unlike preprocessing, which operates on already numerical features, feature extraction transforms non-numerical data into numerical feature vectors.

## 1. Text Feature Extraction

Text feature extraction involves converting a collection of text documents into numerical feature vectors. This process typically includes tokenization, counting occurrences, and normalization.

### 1.1. Vectorizer Architecture

The text vectorizers (`CountVectorizer`, `TfidfVectorizer`, and `HashingVectorizer`) share a common logic for processing text, implemented primarily in the `_VectorizerMixin` [sklearn/feature_extraction/text.py:211-212]().

#### Data Flow: Natural Language to Feature Space
The following diagram illustrates how raw text is transformed into a sparse matrix through the internal `_analyze` pipeline [sklearn/feature_extraction/text.py:78-122]().

**Text Processing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Document (str/bytes)"]
    end

    subgraph "Code Entity Space: _VectorizerMixin"
        B["decode()"]
        C["_preprocess()"]
        D["tokenizer()"]
        E["_word_ngrams() / _char_ngrams()"]
    end

    subgraph "Numerical Space"
        F["Token Counts / Hashes"]
        G["Sparse Matrix (CSR/COO)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G

    style B fill:none,stroke-width:2px
    style C fill:none,stroke-width:2px
    style D fill:none,stroke-width:2px
    style E fill:none,stroke-width:2px
```
**Sources:** [sklearn/feature_extraction/text.py:78-122](), [sklearn/feature_extraction/text.py:211-255]()

### 1.2. Key Classes

| Class | Description | Implementation Details |
| :--- | :--- | :--- |
| `CountVectorizer` | Converts text to a matrix of token counts. | Uses a `vocabulary_` dict to map tokens to indices [sklearn/feature_extraction/text.py:1083-1084](). |
| `HashingVectorizer` | Converts text to a matrix of token occurrences using the "hashing trick". | Stateless; uses `Murmurhash3` to determine column indices [sklearn/feature_extraction/_hash.py:21-27](). |
| `TfidfTransformer` | Transforms a count matrix to a normalized tf-idf representation. | Implements `tf-idf` weighting and L2 normalization [sklearn/feature_extraction/text.py:1603-1605](). |
| `TfidfVectorizer` | Equivalent to `CountVectorizer` followed by `TfidfTransformer`. | Inherits from `CountVectorizer` [sklearn/feature_extraction/text.py:2065-2066](). |

**Sources:** [sklearn/feature_extraction/text.py:1083-1084](), [sklearn/feature_extraction/text.py:1603-1605](), [sklearn/feature_extraction/text.py:2065-2066](), [sklearn/feature_extraction/_hash.py:21-27]()

## 2. DictVectorizer and FeatureHasher

These transformers are used for converting mappings (dictionaries) of feature names to values into vectors.

### 2.1. DictVectorizer
`DictVectorizer` implements a "one-of-K" or "one-hot" coding for categorical features represented as string values in a dictionary [sklearn/feature_extraction/_dict_vectorizer.py:24-28]().

*   **Logic**: If a feature value is a string, it creates a new feature for every unique string value (e.g., `city=London`, `city=Paris`). Numerical values are kept as-is [sklearn/feature_extraction/_dict_vectorizer.py:166-171]().
*   **Fit**: Learns the `vocabulary_` and `feature_names_` [sklearn/feature_extraction/_dict_vectorizer.py:142-161]().

### 2.2. FeatureHasher
`FeatureHasher` is a high-speed, low-memory alternative to `DictVectorizer` that uses the Murmurhash3 hash function [sklearn/feature_extraction/_hash.py:21-27]().

*   **Stateless**: It does not store a vocabulary, making it suitable for large-scale or streaming data [sklearn/feature_extraction/_hash.py:80-81]().
*   **Collision Handling**: Uses `alternate_sign=True` to ensure that the expected value of the inner product is preserved even in the presence of hash collisions [sklearn/feature_extraction/_hash.py:65-68]().

**Sources:** [sklearn/feature_extraction/_dict_vectorizer.py:17-47](), [sklearn/feature_extraction/_hash.py:21-43]()

## 3. Image Feature Extraction

The `sklearn.feature_extraction.image` module provides functions to extract patches from images and build connectivity graphs.

### 3.1. Patch Extraction
`extract_patches_2d` and the `PatchExtractor` class allow for slicing a 2D image into smaller patches [sklearn/feature_extraction/image.py:298-305]().

*   **Implementation**: Uses `numpy.lib.stride_tricks.as_strided` for efficient patch extraction without duplicating memory where possible [sklearn/feature_extraction/image.py:10](), [sklearn/feature_extraction/image.py:348-350]().
*   **Reconstruction**: `reconstruct_from_patches_2d` aggregates patches back into a single image by averaging overlapping areas [sklearn/feature_extraction/image.py:465-470]().

### 3.2. Image Connectivity Graphs
Functions like `img_to_graph` and `grid_to_graph` create adjacency matrices representing the connectivity of pixels [sklearn/feature_extraction/image.py:152-154]().

**Image to Graph Logic**
```mermaid
graph LR
    subgraph "Input"
        IMG["Image Array (H, W)"]
        MASK["Mask (Optional)"]
    end

    subgraph "Code: _to_graph"
        E["_make_edges_3d"]
        G["_compute_gradient_3d"]
        M["_mask_edges_weights"]
    end

    subgraph "Output"
        S["Sparse Adjacency Matrix"]
    end

    IMG --> G
    MASK --> M
    E --> G
    G --> S
```
**Sources:** [sklearn/feature_extraction/image.py:96-140](), [sklearn/feature_extraction/image.py:152-154](), [sklearn/feature_extraction/image.py:298-305]()

## 4. Implementation Details: Parameter Validation

All feature extraction estimators use the scikit-learn parameter validation system via `_parameter_constraints` and the `_fit_context` decorator to ensure input types are correct before processing [sklearn/feature_extraction/text.py:23-30]().

Example constraints for `HashingVectorizer`:
*   `n_features`: Must be an `Interval` of type `Integral` [sklearn/feature_extraction/_hash.py:112]().
*   `input_type`: Must be one of `{'dict', 'pair', 'string'}` using `StrOptions` [sklearn/feature_extraction/_hash.py:113]().

**Sources:** [sklearn/feature_extraction/text.py:23-30](), [sklearn/feature_extraction/_hash.py:111-116](), [sklearn/utils/_param_validation.py:150-185]()

---

# Page: Feature Selection

# Feature Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/codespell_ignore_words.txt](build_tools/codespell_ignore_words.txt)
- [build_tools/wheels/LICENSE_windows.txt](build_tools/wheels/LICENSE_windows.txt)
- [doc/modules/learning_curve.rst](doc/modules/learning_curve.rst)
- [examples/feature_selection/plot_rfe_with_cross_validation.py](examples/feature_selection/plot_rfe_with_cross_validation.py)
- [examples/miscellaneous/plot_kernel_ridge_regression.py](examples/miscellaneous/plot_kernel_ridge_regression.py)
- [sklearn/feature_selection/_base.py](sklearn/feature_selection/_base.py)
- [sklearn/feature_selection/_from_model.py](sklearn/feature_selection/_from_model.py)
- [sklearn/feature_selection/_mutual_info.py](sklearn/feature_selection/_mutual_info.py)
- [sklearn/feature_selection/_rfe.py](sklearn/feature_selection/_rfe.py)
- [sklearn/feature_selection/_sequential.py](sklearn/feature_selection/_sequential.py)
- [sklearn/feature_selection/_univariate_selection.py](sklearn/feature_selection/_univariate_selection.py)
- [sklearn/feature_selection/_variance_threshold.py](sklearn/feature_selection/_variance_threshold.py)
- [sklearn/feature_selection/tests/test_base.py](sklearn/feature_selection/tests/test_base.py)
- [sklearn/feature_selection/tests/test_chi2.py](sklearn/feature_selection/tests/test_chi2.py)
- [sklearn/feature_selection/tests/test_feature_select.py](sklearn/feature_selection/tests/test_feature_select.py)
- [sklearn/feature_selection/tests/test_from_model.py](sklearn/feature_selection/tests/test_from_model.py)
- [sklearn/feature_selection/tests/test_mutual_info.py](sklearn/feature_selection/tests/test_mutual_info.py)
- [sklearn/feature_selection/tests/test_rfe.py](sklearn/feature_selection/tests/test_rfe.py)
- [sklearn/feature_selection/tests/test_sequential.py](sklearn/feature_selection/tests/test_sequential.py)
- [sklearn/feature_selection/tests/test_variance_threshold.py](sklearn/feature_selection/tests/test_variance_threshold.py)
- [sklearn/model_selection/__init__.py](sklearn/model_selection/__init__.py)
- [sklearn/model_selection/_plot.py](sklearn/model_selection/_plot.py)
- [sklearn/model_selection/tests/test_plot.py](sklearn/model_selection/tests/test_plot.py)

</details>



Feature selection is a critical preprocessing step in scikit-learn used to reduce the dimensionality of input data. This is achieved by either selecting a subset of the most relevant features or by removing irrelevant and redundant features. The library provides several strategies: univariate selection based on statistical tests, model-based selection using feature importance weights, recursive elimination, and greedy sequential selection.

## Core Architecture and Base Mixin

All feature selectors in scikit-learn inherit from `SelectorMixin` [sklearn/feature_selection/_base.py:27](). This mixin provides a consistent API for transforming data by implementing `transform`, `inverse_transform`, and `get_support` methods.

### Feature Selection Data Flow

The following diagram illustrates how data flows through a generic selector, moving from the initial dataset to a reduced feature space.

**Diagram: Feature Selection Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Dataset (X)"]
        Criteria["Selection Criteria"]
        Output["Reduced Dataset (X_r)"]
    end

    subgraph "Code Entity Space"
        X_data["X (array-like)"]
        Fit["SelectorMixin.fit(X, y)"]
        Mask["_get_support_mask()"]
        Transform["SelectorMixin.transform(X)"]
        Indexing["_safe_indexing(X, mask, axis=1)"]
    end

    Input --> X_data
    X_data --> Fit
    Criteria --> Fit
    Fit --> Mask
    Mask --> Transform
    X_data --> Transform
    Transform --> Indexing
    Indexing --> Output
```
Sources: [sklearn/feature_selection/_base.py:27-136]()

## Univariate Feature Selection

Univariate feature selection works by selecting the best features based on univariate statistical tests. It is implemented through classes like `SelectKBest` and `SelectPercentile` [sklearn/feature_selection/_univariate_selection.py]().

### Statistical Scoring Functions
The selection is driven by scoring functions that return a score and a p-value for each feature:
*   **`f_classif`**: Computes the ANOVA F-value for classification tasks [sklearn/feature_selection/_univariate_selection.py:125]().
*   **`chi2`**: Computes chi-squared stats for non-negative features in classification [sklearn/feature_selection/_univariate_selection.py:200]().
*   **`mutual_info_classif` / `mutual_info_regression`**: Estimates mutual information for a discrete or continuous target [sklearn/feature_selection/_mutual_info.py:213]().

### Implementation Details
`SelectKBest` selects the $k$ features with the highest scores. The internal logic handles `NaN` values by converting them to the smallest possible value for the dtype to ensure they are ranked last [sklearn/feature_selection/_univariate_selection.py:22-31]().

Sources: [sklearn/feature_selection/_univariate_selection.py:125-200](), [sklearn/feature_selection/_mutual_info.py:156-213]()

## Model-Based Selection (SelectFromModel)

`SelectFromModel` is a meta-transformer that selects features based on importance weights provided by an underlying estimator [sklearn/feature_selection/_from_model.py:95]().

### Importance Thresholding
The selector looks for `feature_importances_` or `coef_` attributes on the fitted estimator [sklearn/feature_selection/_from_model.py:108](). Features are kept if their absolute importance is greater than a specified `threshold`.
*   **Automatic Thresholds**: If `threshold=None`, the class uses "mean" or $1e-5$ if the model uses L1 regularization (e.g., Lasso) [sklearn/feature_selection/_from_model.py:29-61]().
*   **Max Features**: The `max_features` parameter can limit the total number of selected features regardless of the threshold [sklearn/feature_selection/_from_model.py:133]().

Sources: [sklearn/feature_selection/_from_model.py:29-133]()

## Recursive Feature Elimination (RFE)

RFE selects features by recursively considering smaller and smaller sets of features [sklearn/feature_selection/_rfe.py:74]().

### The RFE Algorithm
1.  Train the initial estimator on all features.
2.  Retrieve feature importance (via `importance_getter`) [sklearn/feature_selection/_rfe.py:114]().
3.  Prune the `step` least important features [sklearn/feature_selection/_rfe.py:105]().
4.  Repeat until `n_features_to_select` is reached [sklearn/feature_selection/_rfe.py:96]().

### RFECV
`RFECV` extends RFE by performing cross-validation to find the optimal number of features [sklearn/feature_selection/_rfe.py:657](). It computes `cv_results_` containing scores for every subset of features tested [sklearn/feature_selection/_rfe.py:801]().

**Diagram: RFE vs RFECV Logic**
```mermaid
graph TD
    subgraph "RFE Loop (sklearn.feature_selection._rfe.RFE)"
        RFE_Fit["RFE.fit(X, y)"]
        Est_Fit["estimator.fit(X_subset, y)"]
        Get_Imp["_get_feature_importances()"]
        Prune["Prune 'step' features"]
        RFE_Fit --> Est_Fit
        Est_Fit --> Get_Imp
        Get_Imp --> Prune
        Prune -- "Loop until target size" --> Est_Fit
    end

    subgraph "RFECV Wrapper (sklearn.feature_selection._rfe.RFECV)"
        CV_Split["check_cv(X, y)"]
        Parallel_Fit["_rfe_single_fit()"]
        Agg["Aggregate scores across folds"]
        CV_Split --> Parallel_Fit
        Parallel_Fit --> Agg
    end
```
Sources: [sklearn/feature_selection/_rfe.py:45-71](), [sklearn/feature_selection/_rfe.py:74-130](), [sklearn/feature_selection/_rfe.py:657-810]()

## Sequential Feature Selection (SFS)

`SequentialFeatureSelector` (SFS) is a greedy algorithm that adds or removes features based on the cross-validation score of an estimator [sklearn/feature_selection/_sequential.py:34](). Unlike RFE, SFS does not require the estimator to expose `coef_` or `feature_importances_`.

### Selection Directions
*   **Forward Selection**: Starts with zero features and greedily adds the feature that maximizes the CV score [sklearn/feature_selection/_sequential.py:37]().
*   **Backward Selection**: Starts with all features and greedily removes the feature that results in the highest CV score (or smallest decrease) [sklearn/feature_selection/_sequential.py:38]().

### Stopping Criteria
The process stops when `n_features_to_select` is reached or when the improvement in score is less than `tol` (if `n_features_to_select="auto"`) [sklearn/feature_selection/_sequential.py:53-81]().

Sources: [sklearn/feature_selection/_sequential.py:34-81](), [sklearn/feature_selection/_sequential.py:169-181]()

## Comparison Summary

| Method | Estimator Required? | Importance Weights Required? | Greedy? | Search Direction |
| :--- | :--- | :--- | :--- | :--- |
| **Univariate** | No | No (Statistical test) | No | N/A |
| **SelectFromModel** | Yes | Yes | No | One-shot thresholding |
| **RFE** | Yes | Yes | Yes | Backward (Recursive) |
| **SFS** | Yes | No | Yes | Forward or Backward |

Sources: [sklearn/feature_selection/_base.py](), [sklearn/feature_selection/_from_model.py](), [sklearn/feature_selection/_rfe.py](), [sklearn/feature_selection/_sequential.py]()

---

# Page: Machine Learning Algorithms

# Machine Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sklearn/ensemble/_bagging.py](sklearn/ensemble/_bagging.py)
- [sklearn/ensemble/_forest.py](sklearn/ensemble/_forest.py)
- [sklearn/ensemble/_gb.py](sklearn/ensemble/_gb.py)
- [sklearn/ensemble/_iforest.py](sklearn/ensemble/_iforest.py)
- [sklearn/ensemble/_weight_boosting.py](sklearn/ensemble/_weight_boosting.py)
- [sklearn/ensemble/tests/test_bagging.py](sklearn/ensemble/tests/test_bagging.py)
- [sklearn/ensemble/tests/test_base.py](sklearn/ensemble/tests/test_base.py)
- [sklearn/ensemble/tests/test_forest.py](sklearn/ensemble/tests/test_forest.py)
- [sklearn/ensemble/tests/test_gradient_boosting.py](sklearn/ensemble/tests/test_gradient_boosting.py)
- [sklearn/ensemble/tests/test_iforest.py](sklearn/ensemble/tests/test_iforest.py)
- [sklearn/ensemble/tests/test_weight_boosting.py](sklearn/ensemble/tests/test_weight_boosting.py)
- [sklearn/linear_model/_base.py](sklearn/linear_model/_base.py)
- [sklearn/linear_model/_cd_fast.pyx](sklearn/linear_model/_cd_fast.pyx)
- [sklearn/linear_model/_coordinate_descent.py](sklearn/linear_model/_coordinate_descent.py)
- [sklearn/linear_model/_ridge.py](sklearn/linear_model/_ridge.py)
- [sklearn/linear_model/tests/test_base.py](sklearn/linear_model/tests/test_base.py)
- [sklearn/linear_model/tests/test_coordinate_descent.py](sklearn/linear_model/tests/test_coordinate_descent.py)
- [sklearn/linear_model/tests/test_huber.py](sklearn/linear_model/tests/test_huber.py)
- [sklearn/linear_model/tests/test_perceptron.py](sklearn/linear_model/tests/test_perceptron.py)
- [sklearn/linear_model/tests/test_ridge.py](sklearn/linear_model/tests/test_ridge.py)
- [sklearn/linear_model/tests/test_sparse_coordinate_descent.py](sklearn/linear_model/tests/test_sparse_coordinate_descent.py)

</details>



This page provides an overview of the major machine learning algorithm families implemented in scikit-learn, focusing on their implementation architectures and key classes. Scikit-learn organizes algorithms into module-based families, each with specialized implementations optimized for different problem types and data characteristics.

## Algorithm Taxonomy and Organization

Scikit-learn's algorithms are organized into modules by algorithm family. The following diagram shows the primary families covered in this section and their locations in the codebase:

**Machine Learning Algorithm Families in Scikit-learn**

```mermaid
graph TD
    [Algorithms] --> [LinearModels]
    [Algorithms] --> [Ensemble]
    [Algorithms] --> [Tree]
    [Algorithms] --> [CrossDecomp]
    
    [LinearModels] --> [Ridge]
    [LinearModels] --> [Lasso]
    [LinearModels] --> [ElasticNet]
    [LinearModels] --> [SGD]
    
    [Tree] --> [DecisionTreeClassifier]
    [Tree] --> [DecisionTreeRegressor]
    [Tree] --> [ExtraTreeClassifier]
    
    [Ensemble] --> [RandomForestClassifier]
    [Ensemble] --> [GradientBoostingClassifier]
    [Ensemble] --> [HistGradientBoostingClassifier]
    [Ensemble] --> [AdaBoostClassifier]
    [Ensemble] --> [IsolationForest]
    
    [CrossDecomp] --> [PLSRegression]
    [CrossDecomp] --> [CCA]
```

Sources: [sklearn/linear_model/_coordinate_descent.py:727-878](), [sklearn/ensemble/_forest.py:84-90](), [sklearn/ensemble/_gb.py:8-17](), [sklearn/ensemble/_weight_boosting.py:53-56](), [sklearn/ensemble/_iforest.py:26-26]()

## Core Algorithm Families

Scikit-learn implements a comprehensive set of machine learning algorithms. Detailed documentation for each family is available in the respective child pages.

### Linear Models
Linear models include regression and classification algorithms where the prediction is a linear combination of the features. Key implementations include `Ridge`, `Lasso`, and `ElasticNet`, which utilize coordinate descent or various matrix solvers.
For details, see [Linear Models](#4.1).

Sources: [sklearn/linear_model/_coordinate_descent.py:727-750](), [sklearn/linear_model/_ridge.py:996-1020]()

### Tree-Based Models and Ensembles
This family includes single decision trees (`DecisionTreeClassifier`) and ensemble methods that combine multiple trees to improve robustness and accuracy. Key classes include `RandomForestClassifier`, `ExtraTreesClassifier`, and `AdaBoostClassifier`.
For details, see [Tree-Based Models and Ensembles](#4.2).

Sources: [sklearn/ensemble/_forest.py:182-220](), [sklearn/ensemble/_weight_boosting.py:59-90]()

### Histogram-based Gradient Boosting
A modern, high-performance implementation of gradient boosting that bins continuous features into discrete histograms. This approach significantly speeds up training on large datasets and natively supports missing values and categorical features.
For details, see [Histogram-based Gradient Boosting](#4.3).

Sources: [sklearn/ensemble/_gb.py:1-17]()

### Cross Decomposition (PLS)
Algorithms that find relations between two multivariate datasets. This includes `PLSRegression`, `PLSCanonical`, and `CCA`. These are particularly useful when the number of features is large and highly correlated.
For details, see [Cross Decomposition (PLS)](#4.4).

### Clustering Algorithms
Unsupervised learning algorithms that group similar samples together. Implementations include `KMeans`, `DBSCAN`, and `AgglomerativeClustering`.
For details, see [Clustering Algorithms](#4.5).

### Neighbors, SVMs, and Other Algorithms
Includes instance-based learning like `KNeighborsClassifier`, Support Vector Machines (`SVC`, `SVR`), and probabilistic models like `NaiveBayes`.
For details, see [Neighbors, SVMs, and Other Algorithms](#4.6).

### Dimensionality Reduction
Techniques for reducing the number of random variables under consideration, such as `PCA`, `NMF`, and `FastICA`.
For details, see [Dimensionality Reduction](#4.7).

## Implementation Architecture Patterns

Scikit-learn's algorithms follow consistent architectural patterns that enable code reuse and maintainability. The following diagram shows the common structure shared across algorithm families:

**Common Algorithm Implementation Pattern**

```mermaid
graph TB
    subgraph "Base Classes"
        [BaseEstimator]
        [TypeMixin]
        [MultiOutputMixin]
    end
    
    subgraph "Algorithm-Specific Base"
        [LinearModel]
        [BaseForest]
        [BaseWeightBoosting]
    end
    
    subgraph "Concrete Algorithms"
        [Ridge]
        [RandomForestClassifier]
        [AdaBoostClassifier]
    end
    
    subgraph "Core Operations"
        [Fit]
        [Predict]
        [ValidateData]
    end
    
    [BaseEstimator] --> [LinearModel]
    [BaseEstimator] --> [BaseForest]
    [BaseEstimator] --> [BaseWeightBoosting]
    
    [LinearModel] --> [Ridge]
    [BaseForest] --> [RandomForestClassifier]
    [BaseWeightBoosting] --> [AdaBoostClassifier]
    
    [Ridge] --> [Fit]
    [Fit] --> [ValidateData]
```

Sources: [sklearn/linear_model/_base.py:26-50](), [sklearn/ensemble/_forest.py:182-182](), [sklearn/ensemble/_weight_boosting.py:59-59](), [sklearn/linear_model/_ridge.py:1120-1150]()

### Linear Model Solvers
Linear models often dispatch to different solvers based on data characteristics. For example, `Ridge` regression can use Cholesky decomposition, Conjugate Gradient, or Stochastic Average Gradient (SAG).

| Solver | Function/Class | File Reference |
|--------|----------------|----------------|
| Cholesky | `_solve_cholesky` | [sklearn/linear_model/_ridge.py:215-215]() |
| LSQR | `_solve_lsqr` | [sklearn/linear_model/_ridge.py:159-159]() |
| Sparse CG | `_solve_sparse_cg` | [sklearn/linear_model/_ridge.py:86-86]() |
| Coordinate Descent | `enet_coordinate_descent` | [sklearn/linear_model/_cd_fast.pyx:174-174]() |

### Ensemble Construction
Ensembles like `BaseForest` parallelize tree building using `joblib`. The `fit` method orchestrates the creation of multiple base estimators (e.g., `DecisionTreeRegressor`) and aggregates their predictions.

Sources: [sklearn/ensemble/_forest.py:382-450](), [sklearn/ensemble/_weight_boosting.py:108-143]()

## Common Algorithm Interfaces

All scikit-learn algorithms follow a consistent estimator API. This is enforced through a validation framework that ensures every algorithm provides a standard set of methods and attributes.

**Estimator API Pattern**

```mermaid
graph TD
    subgraph "API Methods"
        [fit]
        [predict]
        [score]
    end
    
    subgraph "Internal Validation"
        [validate_data]
        [check_is_fitted]
        [check_sample_weight]
    end
    
    subgraph "Result Attributes"
        [coef_]
        [intercept_]
        [feature_names_in_]
    end
    
    [fit] --> [validate_data]
    [fit] --> [check_sample_weight]
    [fit] --> [Result Attributes]
    [predict] --> [check_is_fitted]
```

Sources: [sklearn/linear_model/_base.py:113-166](), [sklearn/ensemble/_forest.py:382-400](), [sklearn/linear_model/_ridge.py:1120-1160]()

### Shared Validation Pipeline
All algorithms use a common validation pipeline implemented through `validate_data()` which provides input type checking, finite value checking, and feature name tracking (`feature_names_in_`).

Sources: [sklearn/linear_model/_base.py:167-210](), [sklearn/ensemble/_forest.py:76-82]()

---

# Page: Linear Models

# Linear Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/modules/linear_model.rst](doc/modules/linear_model.rst)
- [doc/whats_new/upcoming_changes/sklearn.linear_model/34157.efficiency.rst](doc/whats_new/upcoming_changes/sklearn.linear_model/34157.efficiency.rst)
- [sklearn/impute/tests/test_base.py](sklearn/impute/tests/test_base.py)
- [sklearn/linear_model/_base.py](sklearn/linear_model/_base.py)
- [sklearn/linear_model/_bayes.py](sklearn/linear_model/_bayes.py)
- [sklearn/linear_model/_cd_fast.pyx](sklearn/linear_model/_cd_fast.pyx)
- [sklearn/linear_model/_coordinate_descent.py](sklearn/linear_model/_coordinate_descent.py)
- [sklearn/linear_model/_glm/_newton_solver.py](sklearn/linear_model/_glm/_newton_solver.py)
- [sklearn/linear_model/_glm/glm.py](sklearn/linear_model/_glm/glm.py)
- [sklearn/linear_model/_glm/tests/test_glm.py](sklearn/linear_model/_glm/tests/test_glm.py)
- [sklearn/linear_model/_glm/tests/test_newton_solver.py](sklearn/linear_model/_glm/tests/test_newton_solver.py)
- [sklearn/linear_model/_huber.py](sklearn/linear_model/_huber.py)
- [sklearn/linear_model/_least_angle.py](sklearn/linear_model/_least_angle.py)
- [sklearn/linear_model/_linear_loss.py](sklearn/linear_model/_linear_loss.py)
- [sklearn/linear_model/_logistic.py](sklearn/linear_model/_logistic.py)
- [sklearn/linear_model/_omp.py](sklearn/linear_model/_omp.py)
- [sklearn/linear_model/_passive_aggressive.py](sklearn/linear_model/_passive_aggressive.py)
- [sklearn/linear_model/_perceptron.py](sklearn/linear_model/_perceptron.py)
- [sklearn/linear_model/_ridge.py](sklearn/linear_model/_ridge.py)
- [sklearn/linear_model/_sag.py](sklearn/linear_model/_sag.py)
- [sklearn/linear_model/_sag_fast.pyx.tp](sklearn/linear_model/_sag_fast.pyx.tp)
- [sklearn/linear_model/_sgd_fast.pyx.tp](sklearn/linear_model/_sgd_fast.pyx.tp)
- [sklearn/linear_model/_stochastic_gradient.py](sklearn/linear_model/_stochastic_gradient.py)
- [sklearn/linear_model/_theil_sen.py](sklearn/linear_model/_theil_sen.py)
- [sklearn/linear_model/tests/test_base.py](sklearn/linear_model/tests/test_base.py)
- [sklearn/linear_model/tests/test_bayes.py](sklearn/linear_model/tests/test_bayes.py)
- [sklearn/linear_model/tests/test_coordinate_descent.py](sklearn/linear_model/tests/test_coordinate_descent.py)
- [sklearn/linear_model/tests/test_huber.py](sklearn/linear_model/tests/test_huber.py)
- [sklearn/linear_model/tests/test_least_angle.py](sklearn/linear_model/tests/test_least_angle.py)
- [sklearn/linear_model/tests/test_logistic.py](sklearn/linear_model/tests/test_logistic.py)
- [sklearn/linear_model/tests/test_omp.py](sklearn/linear_model/tests/test_omp.py)
- [sklearn/linear_model/tests/test_passive_aggressive.py](sklearn/linear_model/tests/test_passive_aggressive.py)
- [sklearn/linear_model/tests/test_perceptron.py](sklearn/linear_model/tests/test_perceptron.py)
- [sklearn/linear_model/tests/test_ridge.py](sklearn/linear_model/tests/test_ridge.py)
- [sklearn/linear_model/tests/test_sag.py](sklearn/linear_model/tests/test_sag.py)
- [sklearn/linear_model/tests/test_sgd.py](sklearn/linear_model/tests/test_sgd.py)
- [sklearn/linear_model/tests/test_sparse_coordinate_descent.py](sklearn/linear_model/tests/test_sparse_coordinate_descent.py)
- [sklearn/linear_model/tests/test_theil_sen.py](sklearn/linear_model/tests/test_theil_sen.py)
- [sklearn/multioutput.py](sklearn/multioutput.py)
- [sklearn/tests/test_multioutput.py](sklearn/tests/test_multioutput.py)
- [sklearn/utils/_seq_dataset.pxd.tp](sklearn/utils/_seq_dataset.pxd.tp)
- [sklearn/utils/_seq_dataset.pyx.tp](sklearn/utils/_seq_dataset.pyx.tp)
- [sklearn/utils/_weight_vector.pxd.tp](sklearn/utils/_weight_vector.pxd.tp)
- [sklearn/utils/_weight_vector.pyx.tp](sklearn/utils/_weight_vector.pyx.tp)

</details>



This page documents the linear regression models in scikit-learn, including ordinary least squares, regularized variants (Ridge, Lasso, ElasticNet), and Bayesian approaches. It covers the base architecture, optimization algorithms (coordinate descent, various solvers), regularization paths, and cross-validated model selection.

For preprocessing and feature engineering before applying linear models, see [Data Processing & Feature Engineering](#3). For model evaluation and hyperparameter tuning, see [Model Evaluation & Selection](#5).

## Overview

Linear models in scikit-learn fit coefficients `w` (and optionally an intercept) to minimize a loss function with optional regularization:

```
Loss = DataFit(y, X @ w) + Regularization(w)
```

The main model families include:
- **LinearRegression**: Ordinary least squares (no regularization)
- **Ridge**: L2 regularization (`alpha * ||w||_2^2`)
- **Lasso**: L1 regularization (`alpha * ||w||_1`)
- **ElasticNet**: Combined L1 + L2 regularization
- **BayesianRidge/ARDRegression**: Bayesian approaches with automatic relevance determination
- **LogisticRegression**: Classification using logistic loss
- **SGDClassifier/Regressor**: Linear models optimized via Stochastic Gradient Descent

Sources: [sklearn/linear_model/_base.py:280-331](), [sklearn/linear_model/_coordinate_descent.py:758-921](), [sklearn/linear_model/_ridge.py:887-1551](), [sklearn/linear_model/_logistic.py:1153-1245]()

## Base Architecture

### Class Hierarchy

```mermaid
graph TB
    BaseEstimator["BaseEstimator<br/>get_params, set_params"]
    LinearModel["LinearModel<br/>_base.py:280-331"]
    RegressorMixin["RegressorMixin<br/>score with r2"]
    ClassifierMixin["ClassifierMixin<br/>score with accuracy"]
    MultiOutputMixin["MultiOutputMixin<br/>multi-target support"]
    SparseCoefMixin["SparseCoefMixin<br/>sparsify, densify<br/>_base.py:412-467"]
    
    LinearRegression["LinearRegression<br/>_base.py:470-649"]
    Ridge["Ridge<br/>_ridge.py:1153-1413"]
    Lasso["Lasso<br/>_coordinate_descent.py:1583-1754"]
    ElasticNet["ElasticNet<br/>_coordinate_descent.py:758-1219"]
    LogisticRegression["LogisticRegression<br/>_logistic.py:1153-1245"]
    SGDClassifier["SGDClassifier<br/>_stochastic_gradient.py:1010-1200"]
    
    BaseEstimator --> LinearModel
    LinearModel --> LinearRegression
    RegressorMixin --> LinearRegression
    MultiOutputMixin --> LinearRegression
    
    LinearModel --> Ridge
    RegressorMixin --> Ridge
    MultiOutputMixin --> Ridge
    
    LinearModel --> ElasticNet
    RegressorMixin --> ElasticNet
    MultiOutputMixin --> ElasticNet
    SparseCoefMixin --> ElasticNet
    
    LinearModel --> Lasso
    RegressorMixin --> Lasso
    SparseCoefMixin --> Lasso

    BaseEstimator --> LogisticRegression
    ClassifierMixin --> LogisticRegression
    LinearClassifierMixin --> LogisticRegression
    
    style LinearModel fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ElasticNet fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Ridge fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Linear Model Class Hierarchy**

The `LinearModel` base class provides common functionality like `predict(X)` and `_set_intercept`. `SparseCoefMixin` allows models like `Lasso` and `SGDClassifier` to convert their `coef_` to a sparse representation to save memory when sparsity is high [sklearn/linear_model/_base.py:412-467]().

Sources: [sklearn/linear_model/_base.py:280-331](), [sklearn/linear_model/_base.py:412-467](), [sklearn/linear_model/_logistic.py:1153-1245]()

## Data Preprocessing

### The _preprocess_data Function

All linear models use `_preprocess_data()` to handle centering and sample weights:

```mermaid
graph LR
    Input["X, y, sample_weight<br/>fit_intercept flag"]
    Validate["check_array / validate_data<br/>check dtypes, sparsity"]
    Center["Center data<br/>if fit_intercept=True"]
    Rescale["Rescale by sqrt(sample_weight)<br/>if provided"]
    Output["X_out, y_out<br/>X_offset, y_offset<br/>X_scale, sample_weight_sqrt"]
    
    Input --> Validate
    Validate --> Center
    Center --> Rescale
    Rescale --> Output
    
    DenseCenter["Dense: X -= X_offset<br/>inplace centering"]
    SparseCenter["Sparse: X unchanged<br/>store X_offset for later"]
    
    Center --> DenseCenter
    Center --> SparseCenter
```

**Diagram: Data Preprocessing Pipeline**

Key behaviors:
- **Dense data with `fit_intercept=True`**: X is centered inplace (if `copy=True`), y is always centered [sklearn/linear_model/_base.py:193-199]().
- **Sparse data with `fit_intercept=True`**: X is NOT centered to preserve sparsity; instead, `X_offset` is computed via `mean_variance_axis` and stored for the solver [sklearn/linear_model/_base.py:190-191]().
- **Sample weights**: Both X and y are rescaled by `sqrt(sample_weight)` [sklearn/linear_model/_base.py:211-216]().

Sources: [sklearn/linear_model/_base.py:111-216](), [sklearn/linear_model/_base.py:219-277]()

## LinearRegression (Ordinary Least Squares)

`LinearRegression` solves: `min_w ||Xw - y||_2^2` [doc/modules/linear_model.rst:34]().

### Solver Selection

| Condition | Solver | Implementation |
|-----------|--------|----------------|
| Default | SVD | `scipy.linalg.lstsq` |
| `positive=True` | NNLS | `scipy.optimize.nnls` |

Sources: [sklearn/linear_model/_base.py:470-649]()

## Ridge Regression (L2 Regularization)

Ridge regression adds an L2 penalty: `min_w ||Xw - y||_2^2 + alpha * ||w||_2^2` [doc/modules/linear_model.rst:106]().

### Ridge Solvers

```mermaid
graph TB
    Start["Ridge.fit X, y, alpha"]
    CheckSolver["Check solver parameter"]
    
    SVD["solver='svd'<br/>_solve_svd<br/>w = V @ diag(s/(s^2+alpha)) @ U.T @ y"]
    Cholesky["solver='cholesky'<br/>_solve_cholesky<br/>w = (X.T @ X + alpha*I)^-1 @ X.T @ y"]
    SparseCG["solver='sparse_cg'<br/>_solve_sparse_cg<br/>Conjugate gradient"]
    LSQR["solver='lsqr'<br/>_solve_lsqr<br/>scipy.sparse.linalg.lsqr"]
    SAG["solver='sag'/'saga'<br/>sag_solver<br/>Stochastic Average Gradient"]
    LBFGS["solver='lbfgs'<br/>_solve_lbfgs<br/>scipy.optimize.minimize L-BFGS-B"]
    
    Auto["solver='auto'<br/>resolve_solver"]
    ChooseAuto["positive? -> lbfgs<br/>sparse? -> sparse_cg<br/>else -> cholesky"]
    
    Start --> CheckSolver
    CheckSolver --> SVD
    CheckSolver --> Cholesky
    CheckSolver --> SparseCG
    CheckSolver --> LSQR
    CheckSolver --> SAG
    CheckSolver --> LBFGS
    CheckSolver --> Auto
    Auto --> ChooseAuto
```

**Diagram: Ridge Solver Selection**

`RidgeCV` efficiently computes leave-one-out cross-validation using the hat matrix trick, avoiding full refits [sklearn/linear_model/_ridge.py:1579-2203]().

Sources: [sklearn/linear_model/_ridge.py:216-235](), [sklearn/linear_model/_ridge.py:312-380](), [sklearn/linear_model/_ridge.py:612-838](), [doc/modules/linear_model.rst:132-148]()

## Lasso and ElasticNet (L1 Regularization)

Lasso (`alpha * ||w||_1`) and ElasticNet (combined L1/L2) are optimized using **Coordinate Descent** [sklearn/linear_model/_coordinate_descent.py:758-921]().

### Coordinate Descent Algorithm

```mermaid
graph TB
    Init["Initialize w, R = y - X @ w"]
    CheckGap["Compute duality gap<br/>gap_enet"]
    Converged{"gap <= tol?"}
    
    Screening["Gap safe screening<br/>Exclude features unlikely to be active"]
    
    LoopStart["For each active feature j"]
    ComputeUpdate["tmp = X[:,j].T @ (R + w[j]*X[:,j])"]
    SoftThreshold["w[j] = sign(tmp) * max(|tmp| - alpha, 0) / (norm2_cols_X[j] + beta)"]
    UpdateResidual["R -= (w[j] - w_j_old) * X[:,j]"]
    LoopEnd["Next feature"]
    
    Init --> CheckGap
    CheckGap --> Converged
    Converged -->|No| Screening
    Screening --> LoopStart
    LoopStart --> ComputeUpdate
    ComputeUpdate --> SoftThreshold
    SoftThreshold --> UpdateResidual
    UpdateResidual --> LoopEnd
    LoopEnd --> CheckGap
    Converged -->|Yes| Return["Return w"]
```

**Diagram: Coordinate Descent for Lasso/ElasticNet**

**Gap Safe Screening**: Features are pruned if their correlation with residuals is too low to ever become non-zero, significantly speeding up the path for large `alpha` [sklearn/linear_model/_cd_fast.pyx:187-197]().

Sources: [sklearn/linear_model/_coordinate_descent.py:758-1219](), [sklearn/linear_model/_cd_fast.pyx:158-396]()

## Logistic Regression

`LogisticRegression` implements regularized logistic regression for classification [sklearn/linear_model/_logistic.py:1153-1245]().

### Solvers and Penalties

| Solver | Penalties | Characteristics |
|--------|-----------|-----------------|
| `lbfgs` | L2, None | Default. Robust for dense data. |
| `liblinear` | L1, L2 | Good for small datasets. High overhead for multiclass. |
| `newton-cg` | L2, None | Handles multiclass (multinomial) loss. |
| `sag` / `saga` | L1, L2, ElasticNet | Stochastic. Fast for large datasets. `saga` supports L1. |
| `newton-cholesky` | L2, None | Very fast for `n_samples >> n_features`. |

Sources: [sklearn/linear_model/_logistic.py:88-112](), [sklearn/linear_model/_logistic.py:1153-1245]()

## Stochastic Gradient Descent (SGD)

`SGDClassifier` and `SGDRegressor` provide a unified interface for linear models optimized via SGD [sklearn/linear_model/_stochastic_gradient.py:4-6]().

### Loss Functions
- **Classification**: `hinge` (Linear SVM), `log_loss` (Logistic Regression), `modified_huber`, `squared_hinge`, `perceptron`.
- **Regression**: `squared_error`, `huber`, `epsilon_insensitive`, `squared_epsilon_insensitive`.

Sources: [sklearn/linear_model/_stochastic_gradient.py:1010-1200](), [sklearn/linear_model/_stochastic_gradient.py:1515-1610]()

## Bayesian Models

- **BayesianRidge**: Fits a ridge regression where `alpha` and `lambda` are estimated from the data [sklearn/linear_model/_bayes.py:26-435]().
- **ARDRegression**: Automatic Relevance Determination. Similar to Bayesian Ridge but uses a separate `lambda_i` for each feature, leading to sparser weights [sklearn/linear_model/_bayes.py:438-867]().

Sources: [sklearn/linear_model/_bayes.py:26-867]()

## Multi-Task Variants

Models like `MultiTaskLasso` and `MultiTaskElasticNet` use a mixed L21 norm (`||W||_21`) to ensure that the same features are selected across multiple regression tasks [sklearn/linear_model/_coordinate_descent.py:2157-2374]().

Sources: [sklearn/linear_model/_coordinate_descent.py:2157-2547](), [sklearn/linear_model/_cd_fast.pyx:932-1184]()

---

# Page: Tree-Based Models and Ensembles

# Tree-Based Models and Ensembles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/computing/parallelism.rst](doc/computing/parallelism.rst)
- [doc/conftest.py](doc/conftest.py)
- [doc/modules/tree.rst](doc/modules/tree.rst)
- [sklearn/conftest.py](sklearn/conftest.py)
- [sklearn/ensemble/_bagging.py](sklearn/ensemble/_bagging.py)
- [sklearn/ensemble/_base.py](sklearn/ensemble/_base.py)
- [sklearn/ensemble/_forest.py](sklearn/ensemble/_forest.py)
- [sklearn/ensemble/_gb.py](sklearn/ensemble/_gb.py)
- [sklearn/ensemble/_iforest.py](sklearn/ensemble/_iforest.py)
- [sklearn/ensemble/_stacking.py](sklearn/ensemble/_stacking.py)
- [sklearn/ensemble/_voting.py](sklearn/ensemble/_voting.py)
- [sklearn/ensemble/_weight_boosting.py](sklearn/ensemble/_weight_boosting.py)
- [sklearn/ensemble/tests/test_bagging.py](sklearn/ensemble/tests/test_bagging.py)
- [sklearn/ensemble/tests/test_base.py](sklearn/ensemble/tests/test_base.py)
- [sklearn/ensemble/tests/test_forest.py](sklearn/ensemble/tests/test_forest.py)
- [sklearn/ensemble/tests/test_gradient_boosting.py](sklearn/ensemble/tests/test_gradient_boosting.py)
- [sklearn/ensemble/tests/test_iforest.py](sklearn/ensemble/tests/test_iforest.py)
- [sklearn/ensemble/tests/test_stacking.py](sklearn/ensemble/tests/test_stacking.py)
- [sklearn/ensemble/tests/test_voting.py](sklearn/ensemble/tests/test_voting.py)
- [sklearn/ensemble/tests/test_weight_boosting.py](sklearn/ensemble/tests/test_weight_boosting.py)
- [sklearn/tree/_classes.py](sklearn/tree/_classes.py)
- [sklearn/tree/_criterion.pxd](sklearn/tree/_criterion.pxd)
- [sklearn/tree/_criterion.pyx](sklearn/tree/_criterion.pyx)
- [sklearn/tree/_export.py](sklearn/tree/_export.py)
- [sklearn/tree/_partitioner.pxd](sklearn/tree/_partitioner.pxd)
- [sklearn/tree/_partitioner.pyx](sklearn/tree/_partitioner.pyx)
- [sklearn/tree/_splitter.pxd](sklearn/tree/_splitter.pxd)
- [sklearn/tree/_splitter.pyx](sklearn/tree/_splitter.pyx)
- [sklearn/tree/_tree.pxd](sklearn/tree/_tree.pxd)
- [sklearn/tree/_tree.pyx](sklearn/tree/_tree.pyx)
- [sklearn/tree/_utils.pxd](sklearn/tree/_utils.pxd)
- [sklearn/tree/_utils.pyx](sklearn/tree/_utils.pyx)
- [sklearn/tree/tests/test_export.py](sklearn/tree/tests/test_export.py)
- [sklearn/tree/tests/test_split.py](sklearn/tree/tests/test_split.py)
- [sklearn/tree/tests/test_tree.py](sklearn/tree/tests/test_tree.py)

</details>



## Purpose and Scope

This page documents the tree-based machine learning algorithms in scikit-learn, including individual decision trees and ensemble methods that combine multiple trees. The coverage includes:

- **Decision Trees**: Classification and regression trees (`DecisionTreeClassifier`, `DecisionTreeRegressor`, and their extra-randomized variants)
- **Forest Ensembles**: Random forests, extra trees, and their parallel training infrastructure
- **Gradient Boosting**: Classic gradient boosting with sequential tree fitting (for histogram-based gradient boosting, see [4.3]())
- **Adaptive Boosting**: AdaBoost for classification and regression
- **Bagging**: Bootstrap aggregating with various base estimators
- **Isolation Forest**: Anomaly detection using tree-based isolation
- **Voting and Stacking**: Heterogeneous ensembles combining different estimator types

---

## Architecture Overview

### Class Hierarchy

The tree-based estimators in scikit-learn follow a hierarchical design with base classes providing shared functionality and concrete classes implementing specific algorithms.

```mermaid
graph TB
    BaseEstimator["BaseEstimator<br/>sklearn.base"]
    
    subgraph Decision_Trees
        BaseDecisionTree["BaseDecisionTree<br/>sklearn.tree._classes"]
        DecisionTreeClassifier["DecisionTreeClassifier"]
        DecisionTreeRegressor["DecisionTreeRegressor"]
        ExtraTreeClassifier["ExtraTreeClassifier"]
        ExtraTreeRegressor["ExtraTreeRegressor"]
    end
    
    subgraph Ensemble_Base_Classes
        BaseEnsemble["BaseEnsemble<br/>sklearn.ensemble._base"]
        BaseForest["BaseForest<br/>sklearn.ensemble._forest"]
        BaseGradientBoosting["BaseGradientBoosting<br/>sklearn.ensemble._gb"]
        BaseWeightBoosting["BaseWeightBoosting<br/>sklearn.ensemble._weight_boosting"]
        BaseBagging["BaseBagging<br/>sklearn.ensemble._bagging"]
        BaseHeterogeneousEnsemble["_BaseHeterogeneousEnsemble<br/>sklearn.ensemble._base"]
    end
    
    subgraph Forest_Estimators
        ForestClassifier["ForestClassifier<br/>Abstract base for forests"]
        ForestRegressor["ForestRegressor<br/>Abstract base for forests"]
        RandomForestClassifier["RandomForestClassifier"]
        RandomForestRegressor["RandomForestRegressor"]
        ExtraTreesClassifier["ExtraTreesClassifier"]
        ExtraTreesRegressor["ExtraTreesRegressor"]
    end
    
    subgraph Boosting_Estimators
        GradientBoostingClassifier["GradientBoostingClassifier"]
        GradientBoostingRegressor["GradientBoostingRegressor"]
        AdaBoostClassifier["AdaBoostClassifier"]
        AdaBoostRegressor["AdaBoostRegressor"]
    end
    
    subgraph Composite_Ensembles
        VotingClassifier["VotingClassifier"]
        VotingRegressor["VotingRegressor"]
        StackingClassifier["StackingClassifier"]
        StackingRegressor["StackingRegressor"]
    end
    
    BaseEstimator --> BaseDecisionTree
    BaseEstimator --> BaseEnsemble
    
    BaseDecisionTree --> DecisionTreeClassifier
    BaseDecisionTree --> DecisionTreeRegressor
    BaseDecisionTree --> ExtraTreeClassifier
    BaseDecisionTree --> ExtraTreeRegressor
    
    BaseEnsemble --> BaseForest
    BaseEnsemble --> BaseGradientBoosting
    BaseEnsemble --> BaseWeightBoosting
    BaseEnsemble --> BaseBagging
    BaseEnsemble --> BaseHeterogeneousEnsemble
    
    BaseForest --> ForestClassifier
    BaseForest --> ForestRegressor
    
    ForestClassifier --> RandomForestClassifier
    ForestClassifier --> ExtraTreesClassifier
    ForestRegressor --> RandomForestRegressor
    ForestRegressor --> ExtraTreesRegressor
    
    BaseGradientBoosting --> GradientBoostingClassifier
    BaseGradientBoosting --> GradientBoostingRegressor
    
    BaseWeightBoosting --> AdaBoostClassifier
    BaseWeightBoosting --> AdaBoostRegressor
    
    BaseHeterogeneousEnsemble --> StackingClassifier
    BaseHeterogeneousEnsemble --> StackingRegressor
    BaseHeterogeneousEnsemble --> VotingClassifier
    BaseHeterogeneousEnsemble --> VotingRegressor
```

**Sources:** [sklearn/tree/_classes.py:95-65]() [sklearn/ensemble/_forest.py:182-90]() [sklearn/ensemble/_gb.py:8-17]() [sklearn/ensemble/_weight_boosting.py:59-56]() [sklearn/ensemble/_stacking.py:50-51]() [sklearn/ensemble/_voting.py:48-49]()

---

## Decision Trees

### BaseDecisionTree Architecture

The `BaseDecisionTree` class in `sklearn.tree._classes` provides the foundation for all decision tree variants. It implements the core tree-building logic, parameter validation, and prediction methods.

#### Core Components and Data Flow

The following diagram maps the high-level fitting process to the specific internal classes and Cython extensions responsible for tree construction.

```mermaid
graph LR
    subgraph "Python_API"
        fit["BaseDecisionTree.fit()"]
        validate["validate_data()"]
    end
    
    subgraph "Cython_Engine"
        Builder["TreeBuilder<br/>DepthFirstTreeBuilder<br/>BestFirstTreeBuilder"]
        Splitter["Splitter<br/>BestSplitter<br/>RandomSplitter"]
        Criterion["Criterion<br/>Gini, Entropy, MSE"]
        Tree["Tree<br/>Internal Storage"]
    end
    
    fit --> validate
    validate --> Builder
    Builder --> Splitter
    Splitter --> Criterion
    Splitter --> Tree
    Builder --> Tree
```

**Sources:** [sklearn/tree/_classes.py:95-170]() [sklearn/tree/_tree.pyx:92-146]() [sklearn/tree/_splitter.pyx:53-58]() [sklearn/tree/_criterion.pyx:7-19]()

#### Tree Building Process

The tree building process involves several key steps:

| Step | Method/Class | Purpose | Code Location |
|------|--------------|---------|---------------|
| **Data Validation** | `validate_data()` | Validates input arrays, handles sparse matrices | [sklearn/tree/_classes.py:255-268]() |
| **Criterion Selection** | `CRITERIA_CLF`, `CRITERIA_REG` | Maps criterion names to classes | [sklearn/tree/_classes.py:72-81]() |
| **Splitter Selection** | `DENSE_SPLITTERS`, `SPARSE_SPLITTERS` | Maps splitter names to classes | [sklearn/tree/_classes.py:83-88]() |
| **Tree Construction** | `DepthFirstTreeBuilder` | Grows the tree structure depth-first | [sklearn/tree/_tree.pyx:146-167]() |
| **Pruning** | `ccp_pruning_path` | Computes cost-complexity pruning path | [sklearn/tree/_tree.pyx:37-38]() |

**Sources:** [sklearn/tree/_classes.py:72-268]() [sklearn/tree/_tree.pyx:32-167]()

#### Splitting Criteria

Decision trees use different criteria to measure split quality:

**Classification Criteria**:
- **`gini`**: `_criterion.Gini` [sklearn/tree/_classes.py:73-73]()
- **`log_loss`** / **`entropy`**: `_criterion.Entropy` [sklearn/tree/_classes.py:74-75]()

**Regression Criteria**:
- **`squared_error`**: `_criterion.MSE` [sklearn/tree/_classes.py:78-78]()
- **`absolute_error`**: `_criterion.MAE` [sklearn/tree/_classes.py:79-79]()
- **`poisson`**: `_criterion.Poisson` [sklearn/tree/_classes.py:80-80]()

---

## Forest-Based Ensembles

### BaseForest Architecture

The `BaseForest` class handles parallel tree fitting, bootstrap sampling, and out-of-bag (OOB) score computation.

#### Parallel Tree Building

The `_parallel_build_trees` function handles individual tree fitting within parallel jobs.

```mermaid
graph TB
    subgraph "Forest_Fitting_Logic"
        fit["BaseForest.fit()"]
        Parallel["Parallel(n_jobs)"]
        BuildTree["_parallel_build_trees"]
    end
    
    subgraph "Tree_Data_Preparation"
        Bootstrap["_generate_sample_indices"]
        Weights["compute_sample_weight"]
    end
    
    fit --> Parallel
    Parallel --> BuildTree
    BuildTree --> Bootstrap
    Bootstrap --> Weights
    Weights --> TreeFit["tree._fit()"]
```

**Sources:** [sklearn/ensemble/_forest.py:327-540]() [sklearn/ensemble/_forest.py:132-179]()

#### Bootstrap Sampling

Forest methods use bootstrap sampling to create diverse training sets for each tree:

- **Sample Generation**: `_generate_sample_indices` creates random indices with replacement [sklearn/ensemble/_forest.py:95-113]().
- **OOB Sample Generation**: `_generate_unsampled_indices` identifies samples not used in a specific tree's training [sklearn/ensemble/_forest.py:116-129]().
- **Sample Weight Adjustment**: Bootstrap is simulated by passing sample counts as weights to the underlying tree's `fit` method [sklearn/ensemble/_forest.py:155-161]().

---

## Gradient Boosting

Gradient boosting builds an additive model stage-wise, fitting regression trees to the negative gradient of a loss function.

### Loss Functions and Gradients

The module utilizes specialized loss classes from `sklearn._loss.loss` to compute gradients and constants for each stage.

| Loss Name | Class | Purpose |
|-----------|-------|---------|
| `log_loss` | `HalfBinomialLoss` / `HalfMultinomialLoss` | Classification [sklearn/ensemble/_gb.py:34-35]() |
| `exponential` | `ExponentialLoss` | AdaBoost-style classification [sklearn/ensemble/_gb.py:33-33]() |
| `squared_error` | `HalfSquaredError` | Standard regression [sklearn/ensemble/_gb.py:36-36]() |
| `huber` | `HuberLoss` | Robust regression [sklearn/ensemble/_gb.py:37-37]() |

**Sources:** [sklearn/ensemble/_gb.py:30-39]()

### Terminal Region Updates

The `_update_terminal_regions` function performs a line search step to update leaf values. For non-squared error losses (like `HalfBinomialLoss`), it performs a single Newton-Raphson step [sklearn/ensemble/_gb.py:187-191]().

**Newton-Raphson Step Implementation**:
- **Numerator**: Sum of weighted negative gradients in the leaf [sklearn/ensemble/_gb.py:195-195]().
- **Denominator**: Sum of weighted Hessians (approximated based on the specific loss) [sklearn/ensemble/_gb.py:206-210]().

---

## Adaptive Boosting (AdaBoost)

AdaBoost reweights samples based on the error of the previous weak learner.

### AdaBoost Algorithm Flow

1. **Initialization**: All sample weights are set to `1 / n_samples` [sklearn/ensemble/_weight_boosting.py:144-144]().
2. **Iteration**:
    - Fit a weak learner (usually a `DecisionTreeClassifier` with `max_depth=1`) [sklearn/ensemble/_weight_boosting.py:167-169]().
    - Compute the weighted error of the learner.
    - Calculate the learner's weight (`alpha`) based on the error [sklearn/ensemble/_weight_boosting.py:551-563]().
    - Update sample weights: increase weights for misclassified samples, decrease for correctly classified ones [sklearn/ensemble/_weight_boosting.py:571-580]().

**Sources:** [sklearn/ensemble/_weight_boosting.py:108-202]() [sklearn/ensemble/_weight_boosting.py:524-580]()

---

## Composite Ensembles

### Voting and Stacking

These ensembles combine multiple heterogeneous estimators.

#### Voting Architecture
`VotingClassifier` and `VotingRegressor` aggregate predictions via:
- **Hard Voting**: Majority rule on predicted labels [sklearn/ensemble/_voting.py:213-214]().
- **Soft Voting**: Weighted average of predicted probabilities [sklearn/ensemble/_voting.py:339-343]().

#### Stacking Architecture
`StackingClassifier` and `StackingRegressor` use a "final estimator" to learn how to best combine the predictions of base estimators.
- **Cross-validation**: Uses `cross_val_predict` to generate "meta-features" for the final estimator to avoid overfitting [sklearn/ensemble/_stacking.py:25-25]().
- **Passthrough**: Optionally includes the original training data `X` in the meta-features [sklearn/ensemble/_stacking.py:134-135]().

**Sources:** [sklearn/ensemble/_voting.py:194-214]() [sklearn/ensemble/_stacking.py:50-139]()

---

## Performance and Parallelization

### Parallel Execution Patterns

The ensemble module extensively uses `sklearn.utils.parallel.Parallel` and `delayed` for concurrent execution.

```mermaid
graph TB
    subgraph "Parallel_Task_Distribution"
        fit_call["Estimator.fit()"]
        Parallel_Obj["Parallel(n_jobs=self.n_jobs)"]
    end
    
    subgraph "Worker_Tasks"
        Task_Forest["_parallel_build_trees"]
        Task_Voting["_fit_single_estimator"]
        Task_Stacking["_fit_single_estimator"]
    end
    
    fit_call --> Parallel_Obj
    Parallel_Obj --> Task_Forest
    Parallel_Obj --> Task_Voting
    Parallel_Obj --> Task_Stacking
```

**Key Parallel Implementations**:
- **Forests**: Parallelize building of individual trees [sklearn/ensemble/_forest.py:480-505]().
- **Voting**: Parallelize fitting of heterogeneous base estimators [sklearn/ensemble/_voting.py:99-110]().
- **Stacking**: Parallelize fitting of base estimators and cross-validation [sklearn/ensemble/_stacking.py:216-224]().

**Sources:** [sklearn/ensemble/_forest.py:480-505]() [sklearn/ensemble/_voting.py:99-110]() [sklearn/ensemble/_stacking.py:216-224]()

---

# Page: Histogram-based Gradient Boosting

# Histogram-based Gradient Boosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/modules/ensemble.rst](doc/modules/ensemble.rst)
- [doc/whats_new/upcoming_changes/sklearn.ensemble/34194.efficiency.rst](doc/whats_new/upcoming_changes/sklearn.ensemble/34194.efficiency.rst)
- [doc/whats_new/v0.22.rst](doc/whats_new/v0.22.rst)
- [doc/whats_new/v0.23.rst](doc/whats_new/v0.23.rst)
- [sklearn/_loss/__init__.py](sklearn/_loss/__init__.py)
- [sklearn/_loss/_loss.pxd](sklearn/_loss/_loss.pxd)
- [sklearn/_loss/_loss.pyx.tp](sklearn/_loss/_loss.pyx.tp)
- [sklearn/_loss/link.py](sklearn/_loss/link.py)
- [sklearn/_loss/loss.py](sklearn/_loss/loss.py)
- [sklearn/_loss/tests/test_link.py](sklearn/_loss/tests/test_link.py)
- [sklearn/_loss/tests/test_loss.py](sklearn/_loss/tests/test_loss.py)
- [sklearn/ensemble/_hist_gradient_boosting/_binning.pyx](sklearn/ensemble/_hist_gradient_boosting/_binning.pyx)
- [sklearn/ensemble/_hist_gradient_boosting/_gradient_boosting.pyx](sklearn/ensemble/_hist_gradient_boosting/_gradient_boosting.pyx)
- [sklearn/ensemble/_hist_gradient_boosting/_predictor.pyx](sklearn/ensemble/_hist_gradient_boosting/_predictor.pyx)
- [sklearn/ensemble/_hist_gradient_boosting/common.pxd](sklearn/ensemble/_hist_gradient_boosting/common.pxd)
- [sklearn/ensemble/_hist_gradient_boosting/common.pyx](sklearn/ensemble/_hist_gradient_boosting/common.pyx)
- [sklearn/ensemble/_hist_gradient_boosting/gradient_boosting.py](sklearn/ensemble/_hist_gradient_boosting/gradient_boosting.py)
- [sklearn/ensemble/_hist_gradient_boosting/grower.py](sklearn/ensemble/_hist_gradient_boosting/grower.py)
- [sklearn/ensemble/_hist_gradient_boosting/histogram.pyx](sklearn/ensemble/_hist_gradient_boosting/histogram.pyx)
- [sklearn/ensemble/_hist_gradient_boosting/predictor.py](sklearn/ensemble/_hist_gradient_boosting/predictor.py)
- [sklearn/ensemble/_hist_gradient_boosting/splitting.pyx](sklearn/ensemble/_hist_gradient_boosting/splitting.pyx)
- [sklearn/ensemble/_hist_gradient_boosting/tests/test_gradient_boosting.py](sklearn/ensemble/_hist_gradient_boosting/tests/test_gradient_boosting.py)
- [sklearn/ensemble/_hist_gradient_boosting/tests/test_grower.py](sklearn/ensemble/_hist_gradient_boosting/tests/test_grower.py)
- [sklearn/ensemble/_hist_gradient_boosting/tests/test_histogram.py](sklearn/ensemble/_hist_gradient_boosting/tests/test_histogram.py)
- [sklearn/ensemble/_hist_gradient_boosting/tests/test_predictor.py](sklearn/ensemble/_hist_gradient_boosting/tests/test_predictor.py)
- [sklearn/ensemble/_hist_gradient_boosting/tests/test_splitting.py](sklearn/ensemble/_hist_gradient_boosting/tests/test_splitting.py)

</details>



## Purpose and Scope

This document describes the histogram-based gradient boosting implementation in scikit-learn, which provides fast gradient-boosted decision trees optimized for large datasets. The implementation includes `HistGradientBoostingClassifier` and `HistGradientBoostingRegressor`, which can be orders of magnitude faster than traditional gradient boosting methods when the number of samples exceeds tens of thousands.

For traditional gradient boosting methods, see page [4.2](). For general ensemble method concepts, see page [4]().

This page covers:
- Core architecture and estimator classes
- Binning strategy and data preprocessing
- Native categorical feature support
- Advanced features (missing values, monotonic constraints, interaction constraints)
- Early stopping mechanism
- Performance optimizations

Sources: [doc/modules/ensemble.rst:50-73](), [sklearn/ensemble/_hist_gradient_boosting/gradient_boosting.py:1-57]()

---

## Architecture Overview

The histogram-based gradient boosting system consists of several coordinated components organized in a modular structure within the `sklearn.ensemble._hist_gradient_boosting` module.

### System Component Map
The following diagram bridges the natural language concepts to the specific code entities and files responsible for them.

Title: Component Mapping
```mermaid
graph TB
    subgraph "Public API [sklearn.ensemble]"
        HGBC["HistGradientBoostingClassifier<br/>gradient_boosting.py:958"]
        HGBR["HistGradientBoostingRegressor<br/>gradient_boosting.py:1160"]
    end
    
    subgraph "Base Implementation [sklearn.ensemble._hist_gradient_boosting]"
        BaseHGB["BaseHistGradientBoosting<br/>gradient_boosting.py:143"]
    end
    
    subgraph "Data Preprocessing"
        BinMapper["_BinMapper<br/>binning.py:35"]
        OrdinalEnc["OrdinalEncoder<br/>sklearn.preprocessing:41"]
    end
    
    subgraph "Tree Building [sklearn.ensemble._hist_gradient_boosting]"
        TreeGrower["TreeGrower<br/>grower.py:147"]
        TreePredictor["TreePredictor<br/>predictor.py:34"]
        UpdateRaw["_update_raw_predictions<br/>_gradient_boosting.pyx:32"]
        Splitter["Splitter<br/>splitting.pyx:114"]
        HistBuilder["HistogramBuilder<br/>histogram.pyx:44"]
    end
    
    subgraph "Loss Functions [sklearn._loss]"
        BaseLoss["BaseLoss<br/>loss.py:77"]
        HalfBinom["HalfBinomialLoss<br/>loss.py:23"]
        HalfMulti["HalfMultinomialLoss<br/>loss.py:20"]
    end
    
    HGBC --> BaseHGB
    HGBR --> BaseHGB
    
    BaseHGB --> BinMapper
    BaseHGB --> TreeGrower
    BaseHGB --> BaseLoss
    
    TreeGrower --> Splitter
    TreeGrower --> HistBuilder
    TreeGrower --> TreePredictor
    
    BaseLoss --> HalfBinom
    BaseLoss --> HalfMulti
```

Sources: [sklearn/ensemble/_hist_gradient_boosting/gradient_boosting.py:1-106](), [doc/modules/ensemble.rst:52-76](), [sklearn/ensemble/_hist_gradient_boosting/grower.py:147](), [sklearn/ensemble/_hist_gradient_boosting/splitting.pyx:114]()

---

## Core Estimators

### BaseHistGradientBoosting

The `BaseHistGradientBoosting` class serves as the abstract base class for both classifier and regressor implementations. It defines the common parameter interface and core fitting logic.

| Parameter | Type | Description |
|-----------|------|-------------|
| `loss` | BaseLoss | Loss function to optimize |
| `learning_rate` | float | Shrinkage parameter (default: 0.1) |
| `max_iter` | int | Number of boosting iterations |
| `max_leaf_nodes` | int | Maximum number of leaves per tree |
| `max_depth` | int | Maximum depth of each tree |
| `min_samples_leaf` | int | Minimum samples required at a leaf node |
| `l2_regularization` | float | L2 regularization parameter |
| `max_bins` | int | Maximum number of bins (default: 255) |
| `categorical_features` | array-like, str | Categorical feature specification |
| `monotonic_cst` | array-like, dict | Monotonic constraints |
| `interaction_cst` | list, str | Interaction constraints |
| `early_stopping` | bool, str | Enable early stopping |
| `validation_fraction` | float | Fraction for validation set |

Sources: [sklearn/ensemble/_hist_gradient_boosting/gradient_boosting.py:143-176]()

### HistGradientBoostingClassifier

Specialized for classification tasks with support for binary and multiclass problems. It utilizes `HalfBinomialLoss` for binary and `HalfMultinomialLoss` for multiclass problems [sklearn/ensemble/_hist_gradient_boosting/gradient_boosting.py:18-20]().

**Classification Loss Functions**
- `'log_loss'` (default): Binary log loss for binary classification, multinomial log loss for multiclass.

Sources: [sklearn/ensemble/_hist_gradient_boosting/gradient_boosting.py:958-1157](), [doc/modules/ensemble.rst:110-115]()

### HistGradientBoostingRegressor

Specialized for regression tasks with multiple loss function options including squared error, absolute error, Poisson, Gamma, and Quantile (Pinball) losses [sklearn/ensemble/_hist_gradient_boosting/gradient_boosting.py:58-65]().

Sources: [sklearn/ensemble/_hist_gradient_boosting/gradient_boosting.py:1160-1379](), [doc/modules/ensemble.rst:101-108]()

---

## Binning Strategy

The binning process is central to the histogram-based approach. Continuous features are discretized into integer-valued bins, reducing computation by limiting split points.

### _BinMapper
The `_BinMapper` discretizes data into integer bins. The maximum number of bins is controlled by `max_bins`, typically 255, with an additional bin reserved for missing values [doc/modules/ensemble.rst:68-71]().

**Binning Workflow**
1. **Quantile Computation**: Compute quantiles to define bin thresholds.
2. **Threshold Storage**: Store split points in `bin_thresholds_`.
3. **Mapping**: Map continuous values to bin indices [0, max_bins - 1].
4. **Missing Values**: Map `NaN` to the special `missing_values_bin_idx` [sklearn/ensemble/_hist_gradient_boosting/splitting.pyx:170]().

Sources: [sklearn/ensemble/_hist_gradient_boosting/binning.py](), [doc/modules/ensemble.rst:68-71](), [sklearn/ensemble/_hist_gradient_boosting/splitting.pyx:129-132]()

---

## Categorical Feature Support

Native support for categorical features avoids one-hot encoding. Categories are mapped to integers and handled efficiently during tree splitting.

### Categorical Splitting Logic
Title: Categorical Split Data Flow
```mermaid
graph LR
    Input["Categorical Feature"] --> Enc["OrdinalEncoder<br/>gradient_boosting.py:41"]
    Enc --> Binned["Binned Data<br/>uint8"]
    Binned --> Splitter["Splitter.find_best_categorical_split<br/>splitting.pyx"]
    Splitter --> Sort["Sort categories by<br/>sum_grad / sum_hess"]
    Sort --> Partition["Bitset Partitioning<br/>left_cat_bitset"]
```

The algorithm sorts categories by their gradient/hessian statistics and finds an optimal split point, reducing complexity from $2^K$ to $O(K \log K)$ [doc/modules/ensemble.rst:305-320]().

Sources: [sklearn/ensemble/_hist_gradient_boosting/gradient_boosting.py:242-354](), [doc/modules/ensemble.rst:256-320](), [sklearn/ensemble/_hist_gradient_boosting/splitting.pyx:49-51]()

---

## Tree Growing Process

The `TreeGrower` builds trees in a best-first fashion based on the gradients and hessians of the training data [sklearn/ensemble/_hist_gradient_boosting/grower.py:4-5]().

### Split Finding and Gain
Splits are evaluated by calculating the gain:
$Gain = \frac{G_L^2}{H_L + \lambda} + \frac{G_R^2}{H_R + \lambda} - \frac{(G_L + G_R)^2}{H_L + H_R + \lambda}$
where $G$ is the sum of gradients, $H$ is the sum of hessians, and $\lambda$ is `l2_regularization` [doc/modules/ensemble.rst:124-164]().

### Interaction Constraints
Interaction constraints restrict which features can appear in the same branch of a tree.
- **Specification**: `interaction_cst` accepts lists of feature indices [sklearn/ensemble/_hist_gradient_boosting/gradient_boosting.py:156-161]().
- **Implementation**: During split finding, `TreeGrower` restricts `allowed_features` for children based on the current split feature and the constraint sets [sklearn/ensemble/_hist_gradient_boosting/grower.py:75-80]().

Sources: [sklearn/ensemble/_hist_gradient_boosting/grower.py:147-180](), [doc/modules/ensemble.rst:385-425](), [sklearn/ensemble/_hist_gradient_boosting/splitting.pyx:158-161]()

---

## Early Stopping

Early stopping halts training when the validation score stops improving.

### Logic
- **Automatic Activation**: Enabled by default if `n_samples > 10000` [sklearn/ensemble/_hist_gradient_boosting/tests/test_gradient_boosting.py:192-201]().
- **Validation**: Uses a `validation_fraction` of the data to monitor performance [sklearn/ensemble/_hist_gradient_boosting/gradient_boosting.py:163-167]().
- **Criterion**: Stops if the score does not improve by `tol` for `n_iter_no_change` iterations [sklearn/ensemble/_hist_gradient_boosting/gradient_boosting.py:162-168]().

Sources: [sklearn/ensemble/_hist_gradient_boosting/gradient_boosting.py:216-221](), [sklearn/ensemble/_hist_gradient_boosting/tests/test_gradient_boosting.py:99-134]()

---

## Optimization Techniques

### Histogram Construction
The `HistogramBuilder` computes histograms by scanning binned data. A key optimization is **subtraction**: the histogram of a child node is computed by subtracting the sibling's histogram from the parent's, which is faster than scanning all samples [sklearn/ensemble/_hist_gradient_boosting/histogram.pyx:51-53]().

### Parallelism
The implementation uses OpenMP to parallelize:
- **Histogram building**: Parallelized over features [sklearn/ensemble/_hist_gradient_boosting/histogram.pyx:170-172]().
- **Split finding**: Parallelized over features [sklearn/ensemble/_hist_gradient_boosting/splitting.pyx:163]().
- **Prediction**: Parallelized over samples [sklearn/ensemble/_hist_gradient_boosting/_predictor.pyx:29-30]().

Sources: [sklearn/ensemble/_hist_gradient_boosting/histogram.pyx:44-172](), [sklearn/ensemble/_hist_gradient_boosting/_predictor.pyx:29-35](), [doc/modules/ensemble.rst:427-445]()

---

# Page: Cross Decomposition (PLS)

# Cross Decomposition (PLS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sklearn/covariance/__init__.py](sklearn/covariance/__init__.py)
- [sklearn/cross_decomposition/__init__.py](sklearn/cross_decomposition/__init__.py)
- [sklearn/cross_decomposition/_pls.py](sklearn/cross_decomposition/_pls.py)
- [sklearn/cross_decomposition/tests/test_pls.py](sklearn/cross_decomposition/tests/test_pls.py)
- [sklearn/manifold/__init__.py](sklearn/manifold/__init__.py)

</details>



## Purpose and Scope

This document describes the cross decomposition module in scikit-learn, which implements Partial Least Squares (PLS) algorithms for finding linear relationships between two data matrices $X$ and $Y$. These algorithms perform simultaneous dimensionality reduction and regression by finding latent components that maximize covariance between predictor and response variables.

The module provides four main estimators: `PLSRegression`, `PLSCanonical`, `CCA` (Canonical Correlation Analysis), and `PLSSVD`. For general linear models, see [Linear Models](#4.1). For other dimensionality reduction techniques, refer to the decomposition module.

**Sources:** [sklearn/cross_decomposition/_pls.py:1-30]()

---

## Module Architecture

The cross decomposition module is organized around a base class `_PLS` that implements the core NIPALS algorithm, with concrete subclasses providing specific configurations for different use cases.

### Class Hierarchy and Relationship

```mermaid
graph TB
    BaseEstimator["BaseEstimator<br/>sklearn/base.py"]
    TransformerMixin["TransformerMixin<br/>sklearn/base.py"]
    RegressorMixin["RegressorMixin<br/>sklearn/base.py"]
    MultiOutputMixin["MultiOutputMixin<br/>sklearn/base.py"]
    
    _PLS["_PLS<br/>(Base Class)<br/>sklearn/cross_decomposition/_pls.py:155-505"]
    
    PLSRegression["PLSRegression<br/>PLS1/PLS2<br/>deflation_mode='regression'<br/>mode='A'"]
    PLSCanonical["PLSCanonical<br/>Canonical PLS<br/>deflation_mode='canonical'<br/>mode='A'"]
    CCA["CCA<br/>Canonical Correlation Analysis<br/>deflation_mode='canonical'<br/>mode='B'"]
    
    PLSSVD["PLSSVD<br/>(Independent Implementation)<br/>sklearn/cross_decomposition/_pls.py:903-1063"]
    
    BaseEstimator --> _PLS
    TransformerMixin --> _PLS
    RegressorMixin --> _PLS
    MultiOutputMixin --> _PLS
    
    _PLS --> PLSRegression
    _PLS --> PLSCanonical
    _PLS --> CCA
    
    BaseEstimator --> PLSSVD
    TransformerMixin --> PLSSVD
```

**Sources:** [sklearn/cross_decomposition/_pls.py:155-162](), [sklearn/cross_decomposition/_pls.py:507-658](), [sklearn/cross_decomposition/_pls.py:660-791](), [sklearn/cross_decomposition/_pls.py:793-901](), [sklearn/cross_decomposition/_pls.py:903-1063]()

---

## Core Estimators

### PLSRegression

`PLSRegression` is the most commonly used PLS algorithm, also known as PLS1 (single target) or PLS2 (multiple targets). It uses regression-mode deflation where both $X$ and $Y$ are deflated using the $X$-scores.

**Key Configuration:**
- `deflation_mode='regression'` - Deflates $Y$ on $X$-scores [sklearn/cross_decomposition/_pls.py:586]()
- `mode='A'` - Standard covariance-based mode [sklearn/cross_decomposition/_pls.py:587]()
- `algorithm='nipals'` - Power iteration method [sklearn/cross_decomposition/_pls.py:588]()

**Fitted Attributes:**
- `x_weights_` - Left singular vectors of cross-covariance matrices [sklearn/cross_decomposition/_pls.py:272]()
- `y_weights_` - Right singular vectors [sklearn/cross_decomposition/_pls.py:273]()
- `x_loadings_`, `y_loadings_` - Loadings for reconstruction [sklearn/cross_decomposition/_pls.py:274-275]()
- `x_scores_`, `y_scores_` - Transformed training data [sklearn/cross_decomposition/_pls.py:591-592]()
- `coef_` - Linear model coefficients [sklearn/cross_decomposition/_pls.py:281]()
- `intercept_` - Model intercepts [sklearn/cross_decomposition/_pls.py:282]()

**Sources:** [sklearn/cross_decomposition/_pls.py:507-658]()

### PLSCanonical

`PLSCanonical` implements canonical PLS where both $X$ and $Y$ scores are normalized, resulting in orthogonal scores. This is useful for finding maximal correlation between latent variables.

**Key Configuration:**
- `deflation_mode='canonical'` - Deflates both $X$ and $Y$ on their respective scores [sklearn/cross_decomposition/_pls.py:738]()
- `mode='A'` - Covariance-based [sklearn/cross_decomposition/_pls.py:739]()

**Sources:** [sklearn/cross_decomposition/_pls.py:660-791](), [sklearn/cross_decomposition/tests/test_pls.py:27-65]()

### CCA (Canonical Correlation Analysis)

`CCA` implements Mode B PLS, which uses pseudo-inverses in the weight computation. This is equivalent to classical Canonical Correlation Analysis.

**Key Configuration:**
- `deflation_mode='canonical'` [sklearn/cross_decomposition/_pls.py:868]()
- `mode='B'` - Uses `pinv(X)` and `pinv(Y)` in weight computation [sklearn/cross_decomposition/_pls.py:869]()

**Stability Note:** Mode B requires inverting $(n\_features \times n\_features)$ matrices, making it unstable when $n\_features > n\_samples$. [sklearn/cross_decomposition/_pls.py:73-76]()

**Sources:** [sklearn/cross_decomposition/_pls.py:793-901]()

### PLSSVD

`PLSSVD` provides a simpler, non-iterative approach that directly computes the SVD of the cross-covariance matrix $X'Y$. Unlike the other estimators, it only performs transformation and does not support prediction.

**Key Features:**
- Direct SVD computation: `U, s, Vt = svd(X.T @ y)` [sklearn/cross_decomposition/_pls.py:1003]()
- Transform only (no `predict` method) [sklearn/cross_decomposition/_pls.py:903-906]()

**Sources:** [sklearn/cross_decomposition/_pls.py:903-1063]()

---

## Algorithm Implementation

### Core Fitting Process (NIPALS)

The `_PLS.fit()` method implements the NIPALS (Nonlinear Iterative Partial Least Squares) algorithm through sequential deflation:

```mermaid
graph TD
    Start["fit(X, y)<br/>sklearn/cross_decomposition/_pls.py:206"]
    Validate["validate_data()<br/>sklearn/utils/validation.py"]
    Center["_center_scale_xy()<br/>sklearn/cross_decomposition/_pls.py:119"]
    
    InitArrays["Initialize arrays:<br/>x_weights_, y_weights_<br/>x_loadings_, y_loadings_"]
    
    LoopStart["For k in range(n_components)<br/>sklearn/cross_decomposition/_pls.py:287"]
    
    GetVectors["_get_first_singular_vectors_power_method()<br/>sklearn/cross_decomposition/_pls.py:50"]
    
    FlipSigns["_svd_flip_1d()<br/>sklearn/cross_decomposition/_pls.py:145"]
    
    ComputeScores["Compute scores:<br/>x_scores = X @ x_weights<br/>y_scores = y @ y_weights"]
    
    ComputeLoadings["Compute loadings:<br/>x_loadings = x_scores' @ X"]
    
    Deflate["Deflate matrices:<br/>X -= outer(x_scores, x_loadings)<br/>sklearn/cross_decomposition/_pls.py:331"]
    
    StoreResults["Store weights, loadings, scores"]
    
    LoopEnd{"More components?"}
    
    ComputeRotations["Compute x_rotations_ and y_rotations_<br/>sklearn/cross_decomposition/_pls.py:354"]
    
    ComputeCoef["Compute coef_<br/>sklearn/cross_decomposition/_pls.py:363"]
    
    Start --> Validate
    Validate --> Center
    Center --> InitArrays
    InitArrays --> LoopStart
    LoopStart --> GetVectors
    GetVectors --> FlipSigns
    FlipSigns --> ComputeScores
    ComputeScores --> ComputeLoadings
    ComputeLoadings --> Deflate
    Deflate --> StoreResults
    StoreResults --> LoopEnd
    LoopEnd -->|Yes| GetVectors
    LoopEnd -->|No| ComputeRotations
    ComputeRotations --> ComputeCoef
```

**Sources:** [sklearn/cross_decomposition/_pls.py:205-366]()

### Power Method for Singular Vectors

The function `_get_first_singular_vectors_power_method()` computes the first left and right singular vectors of $X'Y$ using power iteration:

```mermaid
graph TD
    Start["_get_first_singular_vectors_power_method()<br/>sklearn/cross_decomposition/_pls.py:50"]
    
    InitYScore["Initialize y_score:<br/>First non-zero column of y"]
    
    Precompute{"mode == 'B'?"}
    ComputePinv["_pinv2_old()<br/>sklearn/cross_decomposition/_pls.py:32"]
    
    IterStart["For i in range(max_iter)"]
    
    XWeights{"Compute x_weights"}
    XWeightsModeB["x_weights = X_pinv @ y_score"]
    XWeightsModeA["x_weights = X.T @ y_score / ||y_score||²"]
    
    Normalize["Normalize x_weights"]
    
    CheckConv{"||x_weights - x_weights_old|| < tol?"}
    
    Converged["Return x_weights, y_weights, n_iter"]
    
    Start --> InitYScore
    InitYScore --> Precompute
    Precompute -->|Yes| ComputePinv
    ComputePinv --> IterStart
    Precompute -->|No| IterStart
    IterStart --> XWeights
    XWeights -->|mode B| XWeightsModeB
    XWeights -->|mode A| XWeightsModeA
    XWeightsModeB --> Normalize
    XWeightsModeA --> Normalize
    Normalize --> CheckConv
    CheckConv -->|Yes| Converged
```

**Sources:** [sklearn/cross_decomposition/_pls.py:50-107]()

---

## Deflation Modes and Prediction

### Deflation Strategies

The choice of deflation mode determines how residual matrices are computed:

| Mode | X Deflation | y Deflation | Use Case |
|------|-------------|-------------|----------|
| `'regression'` | `X -= x_scores @ x_loadings'` | `y -= x_scores @ y_loadings'` | `PLSRegression` [sklearn/cross_decomposition/_pls.py:334]() |
| `'canonical'` | `X -= x_scores @ x_loadings'` | `y -= y_scores @ y_loadings'` | `PLSCanonical`, `CCA` [sklearn/cross_decomposition/_pls.py:338]() |

### Transform and Prediction

- **Transform:** Centers and scales $X$, then applies `x_rotations_` to project into latent space. [sklearn/cross_decomposition/_pls.py:368-406]()
- **Predict:** Uses the linear model `coef_` and `intercept_` derived from the decomposition. [sklearn/cross_decomposition/_pls.py:451-478]()

**Sources:** [sklearn/cross_decomposition/_pls.py:368-478]()

---

## Data Preprocessing

### Centering and Scaling

The function `_center_scale_xy()` handles data normalization by subtracting the mean and optionally dividing by the standard deviation (using `ddof=1`). [sklearn/cross_decomposition/_pls.py:119-142]()

**Sources:** [sklearn/cross_decomposition/_pls.py:119-142]()

---

## Parameter Validation and Constraints

The `_PLS` class defines constraints using the declarative system:

- `n_components`: Minimum 1. [sklearn/cross_decomposition/_pls.py:173]()
- `deflation_mode`: "regression" or "canonical". [sklearn/cross_decomposition/_pls.py:175]()
- `mode`: "A" or "B". [sklearn/cross_decomposition/_pls.py:176]()
- `algorithm`: "svd" or "nipals". [sklearn/cross_decomposition/_pls.py:177]()

**Sources:** [sklearn/cross_decomposition/_pls.py:172-181]()

---

## Fitted Attributes and Their Relationships

| Attribute | Shape | Description |
|-----------|-------|-------------|
| `x_weights_` | (n_features, n_components) | Left singular vectors [sklearn/cross_decomposition/_pls.py:272]() |
| `y_weights_` | (n_targets, n_components) | Right singular vectors [sklearn/cross_decomposition/_pls.py:273]() |
| `x_loadings_` | (n_features, n_components) | Regression of X on scores [sklearn/cross_decomposition/_pls.py:274]() |
| `y_loadings_` | (n_targets, n_components) | Regression of y on scores [sklearn/cross_decomposition/_pls.py:275]() |
| `x_rotations_` | (n_features, n_components) | Projection matrix for X [sklearn/cross_decomposition/_pls.py:278]() |
| `coef_` | (n_targets, n_features) | Regression coefficients [sklearn/cross_decomposition/_pls.py:281]() |

**Sources:** [sklearn/cross_decomposition/_pls.py:272-365]()

---

## Comparison Table: PLS Variants

| Feature | PLSRegression | PLSCanonical | CCA | PLSSVD |
|---------|---------------|--------------|-----|--------|
| **Deflation** | regression | canonical | canonical | N/A |
| **Mode** | A | A | B | N/A |
| **Orthogonal Scores** | No | Yes | Yes | N/A |
| **Prediction** | Yes | Yes | Yes | No |

**Sources:** [sklearn/cross_decomposition/_pls.py:507-1063]()

---

## Testing and Validation

The module includes tests validating results against R packages like `plspm` and `mixOmics`. [sklearn/cross_decomposition/tests/test_pls.py:69-70]()

**Key Tests:**
- `test_pls_canonical_basics`: Verifies orthogonality of weights and scores. [sklearn/cross_decomposition/tests/test_pls.py:27-65]()
- `test_sanity_check_pls_regression`: Compares coefficients against known R package outputs. [sklearn/cross_decomposition/tests/test_pls.py:67-128]()
- `test_sanity_check_pls_canonical`: Compares canonical weights against R outputs. [sklearn/cross_decomposition/tests/test_pls.py:180-238]()

**Sources:** [sklearn/cross_decomposition/tests/test_pls.py:1-679]()

---

## Implementation Notes

### Sign Flip Consistency

The function `_svd_flip_1d()` ensures deterministic signs by flipping vectors based on the sign of the element with the largest absolute value in $u$. [sklearn/cross_decomposition/_pls.py:145-152]()

### Handling Constant Columns

If the residual of $Y$ becomes constant during iteration, the power method raises a `StopIteration`, which is caught in `fit()` to issue a warning and stop early. [sklearn/cross_decomposition/_pls.py:63-65](), [sklearn/cross_decomposition/_pls.py:305-309]()

**Sources:** [sklearn/cross_decomposition/_pls.py:63-309]()

---

# Page: Clustering Algorithms

# Clustering Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/whats_new/upcoming_changes/sklearn.metrics/1140.efficiency.rst](doc/whats_new/upcoming_changes/sklearn.metrics/1140.efficiency.rst)
- [doc/whats_new/upcoming_changes/sklearn.mixture/1140.efficiency.rst](doc/whats_new/upcoming_changes/sklearn.mixture/1140.efficiency.rst)
- [doc/whats_new/upcoming_changes/sklearn.neighbors/1140.efficiency.rst](doc/whats_new/upcoming_changes/sklearn.neighbors/1140.efficiency.rst)
- [examples/cluster/plot_birch_vs_minibatchkmeans.py](examples/cluster/plot_birch_vs_minibatchkmeans.py)
- [examples/cluster/plot_cluster_comparison.py](examples/cluster/plot_cluster_comparison.py)
- [examples/cluster/plot_hdbscan.py](examples/cluster/plot_hdbscan.py)
- [sklearn/cluster/__init__.py](sklearn/cluster/__init__.py)
- [sklearn/cluster/_affinity_propagation.py](sklearn/cluster/_affinity_propagation.py)
- [sklearn/cluster/_agglomerative.py](sklearn/cluster/_agglomerative.py)
- [sklearn/cluster/_bicluster.py](sklearn/cluster/_bicluster.py)
- [sklearn/cluster/_birch.py](sklearn/cluster/_birch.py)
- [sklearn/cluster/_bisect_k_means.py](sklearn/cluster/_bisect_k_means.py)
- [sklearn/cluster/_dbscan.py](sklearn/cluster/_dbscan.py)
- [sklearn/cluster/_hdbscan/_linkage.pyx](sklearn/cluster/_hdbscan/_linkage.pyx)
- [sklearn/cluster/_hdbscan/_reachability.pyx](sklearn/cluster/_hdbscan/_reachability.pyx)
- [sklearn/cluster/_hdbscan/_tree.pyx](sklearn/cluster/_hdbscan/_tree.pyx)
- [sklearn/cluster/_hdbscan/hdbscan.py](sklearn/cluster/_hdbscan/hdbscan.py)
- [sklearn/cluster/_k_means_common.pxd](sklearn/cluster/_k_means_common.pxd)
- [sklearn/cluster/_k_means_common.pyx](sklearn/cluster/_k_means_common.pyx)
- [sklearn/cluster/_k_means_elkan.pyx](sklearn/cluster/_k_means_elkan.pyx)
- [sklearn/cluster/_k_means_lloyd.pyx](sklearn/cluster/_k_means_lloyd.pyx)
- [sklearn/cluster/_k_means_minibatch.pyx](sklearn/cluster/_k_means_minibatch.pyx)
- [sklearn/cluster/_kmeans.py](sklearn/cluster/_kmeans.py)
- [sklearn/cluster/_mean_shift.py](sklearn/cluster/_mean_shift.py)
- [sklearn/cluster/_optics.py](sklearn/cluster/_optics.py)
- [sklearn/cluster/_spectral.py](sklearn/cluster/_spectral.py)
- [sklearn/cluster/tests/test_affinity_propagation.py](sklearn/cluster/tests/test_affinity_propagation.py)
- [sklearn/cluster/tests/test_bicluster.py](sklearn/cluster/tests/test_bicluster.py)
- [sklearn/cluster/tests/test_birch.py](sklearn/cluster/tests/test_birch.py)
- [sklearn/cluster/tests/test_bisect_k_means.py](sklearn/cluster/tests/test_bisect_k_means.py)
- [sklearn/cluster/tests/test_dbscan.py](sklearn/cluster/tests/test_dbscan.py)
- [sklearn/cluster/tests/test_hdbscan.py](sklearn/cluster/tests/test_hdbscan.py)
- [sklearn/cluster/tests/test_hierarchical.py](sklearn/cluster/tests/test_hierarchical.py)
- [sklearn/cluster/tests/test_k_means.py](sklearn/cluster/tests/test_k_means.py)
- [sklearn/cluster/tests/test_mean_shift.py](sklearn/cluster/tests/test_mean_shift.py)
- [sklearn/cluster/tests/test_optics.py](sklearn/cluster/tests/test_optics.py)
- [sklearn/cluster/tests/test_spectral.py](sklearn/cluster/tests/test_spectral.py)
- [sklearn/decomposition/__init__.py](sklearn/decomposition/__init__.py)
- [sklearn/feature_extraction/__init__.py](sklearn/feature_extraction/__init__.py)
- [sklearn/inspection/__init__.py](sklearn/inspection/__init__.py)
- [sklearn/manifold/_spectral_embedding.py](sklearn/manifold/_spectral_embedding.py)
- [sklearn/manifold/tests/test_spectral_embedding.py](sklearn/manifold/tests/test_spectral_embedding.py)
- [sklearn/mixture/_base.py](sklearn/mixture/_base.py)
- [sklearn/mixture/_bayesian_mixture.py](sklearn/mixture/_bayesian_mixture.py)
- [sklearn/mixture/_gaussian_mixture.py](sklearn/mixture/_gaussian_mixture.py)
- [sklearn/mixture/tests/test_bayesian_mixture.py](sklearn/mixture/tests/test_bayesian_mixture.py)
- [sklearn/mixture/tests/test_gaussian_mixture.py](sklearn/mixture/tests/test_gaussian_mixture.py)

</details>



The `sklearn.cluster` module implements a variety of unsupervised clustering algorithms for grouping unlabeled data. These algorithms range from centroid-based methods like K-Means to density-based methods like DBSCAN and hierarchical approaches. Each estimator follows the standard scikit-learn API, implementing `fit` to compute cluster memberships and storing results in the `labels_` attribute.

## Architecture and Core Components

Clustering in scikit-learn is built upon `ClusterMixin` and `BaseEstimator` [sklearn/cluster/_kmeans.py:13-16](). Centroid-based models often also inherit from `TransformerMixin` to allow for data projection into the cluster-distance space [sklearn/cluster/_kmeans.py:17]().

### Data Flow and Initialization
Most clustering algorithms begin by validating input data using `validate_data` or `check_array` [sklearn/cluster/_kmeans.py:56, 150](). For iterative methods like K-Means, the `kmeans_plusplus` function provides a smart seeding heuristic to speed up convergence [sklearn/cluster/_kmeans.py:74-82]().

### Algorithm Overview Diagram
The following diagram maps the high-level clustering concepts to their specific class implementations within the codebase.

**Clustering Algorithm Taxonomy**
```mermaid
graph TD
    subgraph "sklearn.cluster"
        A["ClusterMixin"] --> B["KMeans"]
        A --> C["MiniBatchKMeans"]
        A --> D["DBSCAN"]
        A --> E["AgglomerativeClustering"]
        A --> F["OPTICS"]
        A --> G["SpectralClustering"]
        A --> H["Birch"]
        A --> I["AffinityPropagation"]
        A --> J["MeanShift"]
    end

    subgraph "sklearn.mixture"
        K["BaseMixture"] --> L["GaussianMixture"]
    end

    B -.-> B_impl["_kmeans.py"]
    D -.-> D_impl["_dbscan.py"]
    E -.-> E_impl["_agglomerative.py"]
    L -.-> L_impl["_gaussian_mixture.py"]
```
Sources: [sklearn/cluster/_kmeans.py:13-19](), [sklearn/cluster/_dbscan.py:14](), [sklearn/cluster/_agglomerative.py:18-23](), [sklearn/mixture/_gaussian_mixture.py:11]()

---

## Centroid-Based Clustering

### KMeans
The `KMeans` estimator implements the Lloyd's and Elkan's algorithms. It minimizes the inertia, defined as the within-cluster sum-of-squares [sklearn/cluster/_kmeans.py:1-40]().

*   **Lloyd's Algorithm**: The default iterative approach.
*   **Elkan's Algorithm**: Uses the triangle inequality to accelerate the search by avoiding unnecessary distance computations [sklearn/cluster/_kmeans.py:26-31]().
*   **Implementation**: Heavy lifting is performed in Cython for performance, with specific wrappers for dense and sparse data [sklearn/cluster/_kmeans.py:32-35]().

### MiniBatchKMeans
A variant of `KMeans` that uses mini-batches to reduce computation time, making it suitable for large datasets. It updates cluster centers using a convex combination of the previous center and the new samples [sklearn/cluster/_kmeans.py:36-39]().

### BisectingKMeans
A hierarchical version of K-Means that starts with one cluster and iteratively splits clusters until the desired number is reached [sklearn/cluster/_bisect_k_means.py]().

**KMeans Execution Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant K as KMeans.fit()
    participant I as kmeans_plusplus
    participant L as lloyd_iter_chunked

    U->>K: fit(X)
    K->>K: _validate_data(X)
    K->>I: _kmeans_plusplus(X, n_clusters)
    I-->>K: initial_centers
    loop Convergence
        K->>L: _lloyd_iter_chunked_dense/sparse
        L-->>K: updated_centers, inertia
    end
    K-->>U: self.labels_, self.cluster_centers_
```
Sources: [sklearn/cluster/_kmeans.py:74-177](), [sklearn/cluster/_kmeans.py:32-35](), [sklearn/cluster/tests/test_k_means.py:74-80]()

---

## Hierarchical and Connectivity-Based Clustering

### AgglomerativeClustering
This algorithm performs a hierarchical clustering using a bottom-up approach. It supports various linkage criteria: `ward`, `complete`, `average`, and `single` [sklearn/cluster/_agglomerative.py:190-205]().

*   **Connectivity Matrix**: Users can provide a connectivity matrix (often a k-Nearest Neighbors graph) to restrict merges to adjacent samples [sklearn/cluster/_agglomerative.py:49-51]().
*   **Implementation**: Uses `ward_tree` for Ward's method and `linkage_tree` for others [sklearn/cluster/_agglomerative.py:194, 224]().

### Birch
Designed for very large datasets, `Birch` builds a Tree structure (CF Tree) where each node contains Clustering Feature (CF) subclusters [sklearn/cluster/_birch.py:109-155](). It compresses data into these subclusters, which are then clustered using `AgglomerativeClustering` [sklearn/cluster/_birch.py:19]().

---

## Density-Based Clustering

### DBSCAN
Density-Based Spatial Clustering of Applications with Noise (DBSCAN) identifies core samples in high-density regions and expands clusters from them [sklearn/cluster/_dbscan.py:49-53]().

*   **Core Samples**: Points with at least `min_samples` within a radius `eps` [sklearn/cluster/_dbscan.py:63-73]().
*   **Implementation**: Uses `dbscan_inner` (Cython) for the core label propagation [sklearn/cluster/_dbscan.py:15]().

### OPTICS
Ordering Points To Identify the Clustering Structure (OPTICS) is similar to DBSCAN but addresses the problem of detecting clusters in data of varying density [sklearn/cluster/_optics.py:34-44](). It produces a reachability plot used to extract clusters via the 'xi' or 'dbscan' methods [sklearn/cluster/_optics.py:109-112]().

### HDBSCAN
An extension of DBSCAN that converts it into a hierarchical algorithm and then extracts a flat clustering based on cluster stability [sklearn/cluster/_hdbscan/hdbscan.py]().

---

## Graph and Affinity Clustering

### SpectralClustering
`SpectralClustering` performs a low-dimensional embedding of the affinity matrix between samples, followed by clustering (usually KMeans) in the low-dimensional space [sklearn/cluster/_spectral.py:1-20]().

*   **Affinity**: Can be computed via RBF kernels, nearest neighbors, or provided as a precomputed matrix [sklearn/cluster/_spectral.py:16-17]().
*   **Embedding**: Computed via `spectral_embedding` which solves the eigenvalue problem for the Graph Laplacian [sklearn/manifold/_spectral_embedding.py:162-171]().

### AffinityPropagation
This algorithm creates clusters by sending messages between pairs of samples until convergence. Unlike KMeans, it does not require the number of clusters to be specified [sklearn/cluster/_affinity_propagation.py:34-45](). It identifies "exemplars" that represent each cluster [sklearn/cluster/_affinity_propagation.py:135-138]().

---

## Probabilistic Clustering

### GaussianMixture
While located in `sklearn.mixture`, `GaussianMixture` models (GMM) are frequently used for clustering. They assume data is generated from a mixture of several Gaussian distributions with unknown parameters [sklearn/mixture/_gaussian_mixture.py:1-5]().

*   **EM Algorithm**: Parameters are estimated using the Expectation-Maximization (EM) algorithm.
*   **Covariance Types**: Supports `full`, `tied`, `diag`, and `spherical` covariance structures [sklearn/mixture/_gaussian_mixture.py:113-135]().
*   **Implementation**: Uses `BaseMixture` as a foundation for both GMM and Bayesian Gaussian Mixture [sklearn/mixture/_base.py]().

**GMM Implementation Components**
```mermaid
classDiagram
    class BaseMixture {
        +fit(X)
        +predict(X)
        #_m_step(X, resp)
        #_e_step(X)
    }
    class GaussianMixture {
        +weights_
        +means_
        +covariances_
        #_estimate_log_prob(X)
    }
    BaseMixture <|-- GaussianMixture
    GaussianMixture ..> _estimate_gaussian_covariances_full : calls
    GaussianMixture ..> _check_weights : validates
```
Sources: [sklearn/mixture/_gaussian_mixture.py:11, 27, 168](), [sklearn/mixture/_base.py]()

---

## Summary Table of Clustering Algorithms

| Algorithm | Class | Key Parameters | Scalability |
| :--- | :--- | :--- | :--- |
| **K-Means** | `KMeans` | `n_clusters`, `init` | Very large `n_samples` |
| **Mini-Batch K-Means** | `MiniBatchKMeans` | `batch_size` | Extremely large `n_samples` |
| **DBSCAN** | `DBSCAN` | `eps`, `min_samples` | Large `n_samples`, medium `n_clusters` |
| **OPTICS** | `OPTICS` | `min_samples`, `xi` | Very large `n_samples` |
| **Agglomerative** | `AgglomerativeClustering` | `n_clusters`, `linkage` | Large `n_samples` (with connectivity) |
| **Spectral** | `SpectralClustering` | `n_clusters`, `affinity` | Medium `n_samples` |
| **Birch** | `Birch` | `threshold`, `branching_factor` | Large `n_samples` |
| **GMM** | `GaussianMixture` | `n_components`, `covariance_type` | Not for very large `n_samples` |

Sources: [sklearn/cluster/_kmeans.py:1-40](), [sklearn/cluster/_dbscan.py:49-76](), [sklearn/cluster/_agglomerative.py:190-205](), [sklearn/cluster/_birch.py:109-122](), [sklearn/mixture/_gaussian_mixture.py:113-135]()

---

# Page: Neighbors, SVMs, and Other Algorithms

# Neighbors, SVMs, and Other Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cuda-label-remover.yml](.github/workflows/cuda-label-remover.yml)
- [doc/modules/gaussian_process.rst](doc/modules/gaussian_process.rst)
- [doc/modules/kernel_approximation.rst](doc/modules/kernel_approximation.rst)
- [doc/modules/manifold.rst](doc/modules/manifold.rst)
- [doc/modules/naive_bayes.rst](doc/modules/naive_bayes.rst)
- [doc/modules/neighbors.rst](doc/modules/neighbors.rst)
- [doc/modules/neural_networks_supervised.rst](doc/modules/neural_networks_supervised.rst)
- [doc/modules/sgd.rst](doc/modules/sgd.rst)
- [doc/modules/svm.rst](doc/modules/svm.rst)
- [doc/whats_new/upcoming_changes/sklearn.neighbors/34122.feature.rst](doc/whats_new/upcoming_changes/sklearn.neighbors/34122.feature.rst)
- [doc/whats_new/upcoming_changes/sklearn.neighbors/34187.efficiency.rst](doc/whats_new/upcoming_changes/sklearn.neighbors/34187.efficiency.rst)
- [examples/gaussian_process/plot_gpr_noisy.py](examples/gaussian_process/plot_gpr_noisy.py)
- [examples/gaussian_process/plot_gpr_prior_posterior.py](examples/gaussian_process/plot_gpr_prior_posterior.py)
- [examples/linear_model/plot_logistic_path.py](examples/linear_model/plot_logistic_path.py)
- [examples/manifold/plot_compare_methods.py](examples/manifold/plot_compare_methods.py)
- [examples/manifold/plot_lle_digits.py](examples/manifold/plot_lle_digits.py)
- [examples/manifold/plot_manifold_sphere.py](examples/manifold/plot_manifold_sphere.py)
- [examples/manifold/plot_mds.py](examples/manifold/plot_mds.py)
- [examples/manifold/plot_swissroll.py](examples/manifold/plot_swissroll.py)
- [examples/manifold/plot_t_sne_perplexity.py](examples/manifold/plot_t_sne_perplexity.py)
- [sklearn/_config.py](sklearn/_config.py)
- [sklearn/discriminant_analysis.py](sklearn/discriminant_analysis.py)
- [sklearn/gaussian_process/_gpc.py](sklearn/gaussian_process/_gpc.py)
- [sklearn/gaussian_process/_gpr.py](sklearn/gaussian_process/_gpr.py)
- [sklearn/gaussian_process/kernels.py](sklearn/gaussian_process/kernels.py)
- [sklearn/gaussian_process/tests/test_gpc.py](sklearn/gaussian_process/tests/test_gpc.py)
- [sklearn/gaussian_process/tests/test_gpr.py](sklearn/gaussian_process/tests/test_gpr.py)
- [sklearn/gaussian_process/tests/test_kernels.py](sklearn/gaussian_process/tests/test_kernels.py)
- [sklearn/kernel_ridge.py](sklearn/kernel_ridge.py)
- [sklearn/linear_model/_ransac.py](sklearn/linear_model/_ransac.py)
- [sklearn/linear_model/tests/test_ransac.py](sklearn/linear_model/tests/test_ransac.py)
- [sklearn/manifold/_isomap.py](sklearn/manifold/_isomap.py)
- [sklearn/manifold/_locally_linear.py](sklearn/manifold/_locally_linear.py)
- [sklearn/manifold/_mds.py](sklearn/manifold/_mds.py)
- [sklearn/manifold/_t_sne.py](sklearn/manifold/_t_sne.py)
- [sklearn/manifold/tests/test_isomap.py](sklearn/manifold/tests/test_isomap.py)
- [sklearn/manifold/tests/test_locally_linear.py](sklearn/manifold/tests/test_locally_linear.py)
- [sklearn/manifold/tests/test_mds.py](sklearn/manifold/tests/test_mds.py)
- [sklearn/manifold/tests/test_t_sne.py](sklearn/manifold/tests/test_t_sne.py)
- [sklearn/naive_bayes.py](sklearn/naive_bayes.py)
- [sklearn/neighbors/_base.py](sklearn/neighbors/_base.py)
- [sklearn/neighbors/_binary_tree.pxi.tp](sklearn/neighbors/_binary_tree.pxi.tp)
- [sklearn/neighbors/_classification.py](sklearn/neighbors/_classification.py)
- [sklearn/neighbors/_graph.py](sklearn/neighbors/_graph.py)
- [sklearn/neighbors/_lof.py](sklearn/neighbors/_lof.py)
- [sklearn/neighbors/_nca.py](sklearn/neighbors/_nca.py)
- [sklearn/neighbors/_nearest_centroid.py](sklearn/neighbors/_nearest_centroid.py)
- [sklearn/neighbors/_regression.py](sklearn/neighbors/_regression.py)
- [sklearn/neighbors/_unsupervised.py](sklearn/neighbors/_unsupervised.py)
- [sklearn/neighbors/tests/test_ball_tree.py](sklearn/neighbors/tests/test_ball_tree.py)
- [sklearn/neighbors/tests/test_kd_tree.py](sklearn/neighbors/tests/test_kd_tree.py)
- [sklearn/neighbors/tests/test_lof.py](sklearn/neighbors/tests/test_lof.py)
- [sklearn/neighbors/tests/test_nca.py](sklearn/neighbors/tests/test_nca.py)
- [sklearn/neighbors/tests/test_nearest_centroid.py](sklearn/neighbors/tests/test_nearest_centroid.py)
- [sklearn/neighbors/tests/test_neighbors.py](sklearn/neighbors/tests/test_neighbors.py)
- [sklearn/neighbors/tests/test_neighbors_pipeline.py](sklearn/neighbors/tests/test_neighbors_pipeline.py)
- [sklearn/neighbors/tests/test_neighbors_tree.py](sklearn/neighbors/tests/test_neighbors_tree.py)
- [sklearn/neural_network/_base.py](sklearn/neural_network/_base.py)
- [sklearn/neural_network/_multilayer_perceptron.py](sklearn/neural_network/_multilayer_perceptron.py)
- [sklearn/neural_network/_rbm.py](sklearn/neural_network/_rbm.py)
- [sklearn/neural_network/tests/test_base.py](sklearn/neural_network/tests/test_base.py)
- [sklearn/neural_network/tests/test_mlp.py](sklearn/neural_network/tests/test_mlp.py)
- [sklearn/neural_network/tests/test_rbm.py](sklearn/neural_network/tests/test_rbm.py)
- [sklearn/preprocessing/_label.py](sklearn/preprocessing/_label.py)
- [sklearn/preprocessing/tests/test_label.py](sklearn/preprocessing/tests/test_label.py)
- [sklearn/svm/_base.py](sklearn/svm/_base.py)
- [sklearn/svm/_bounds.py](sklearn/svm/_bounds.py)
- [sklearn/svm/_classes.py](sklearn/svm/_classes.py)
- [sklearn/svm/tests/test_bounds.py](sklearn/svm/tests/test_bounds.py)
- [sklearn/svm/tests/test_sparse.py](sklearn/svm/tests/test_sparse.py)
- [sklearn/svm/tests/test_svm.py](sklearn/svm/tests/test_svm.py)
- [sklearn/tests/test_config.py](sklearn/tests/test_config.py)
- [sklearn/tests/test_discriminant_analysis.py](sklearn/tests/test_discriminant_analysis.py)
- [sklearn/tests/test_naive_bayes.py](sklearn/tests/test_naive_bayes.py)
- [sklearn/utils/_encode.py](sklearn/utils/_encode.py)
- [sklearn/utils/_sorting.pxd](sklearn/utils/_sorting.pxd)
- [sklearn/utils/_sorting.pyx](sklearn/utils/_sorting.pyx)
- [sklearn/utils/class_weight.py](sklearn/utils/class_weight.py)
- [sklearn/utils/graph.py](sklearn/utils/graph.py)
- [sklearn/utils/multiclass.py](sklearn/utils/multiclass.py)
- [sklearn/utils/tests/test_class_weight.py](sklearn/utils/tests/test_class_weight.py)
- [sklearn/utils/tests/test_graph.py](sklearn/utils/tests/test_graph.py)
- [sklearn/utils/tests/test_multiclass.py](sklearn/utils/tests/test_multiclass.py)
- [sklearn/utils/tests/test_shortest_path.py](sklearn/utils/tests/test_shortest_path.py)
- [sklearn/utils/tests/test_sorting.py](sklearn/utils/tests/test_sorting.py)

</details>



This section documents a diverse set of supervised and unsupervised learning algorithms in `scikit-learn`, ranging from instance-based methods (Neighbors) and kernel-based machines (SVMs) to probabilistic models (Naive Bayes, Gaussian Processes) and Neural Networks.

## 1. Nearest Neighbors Algorithms

The `sklearn.neighbors` module implements both unsupervised and supervised neighbors-based learning methods. Unsupervised nearest neighbors is the foundation for many other algorithms, including manifold learning and clustering.

### Core Implementation and Search Strategies
Nearest neighbor search is implemented via three main strategies: `brute`, `kd_tree`, and `ball_tree` [sklearn/neighbors/_base.py:83](). The `NearestNeighbors` class serves as the core engine for these searches.

| Strategy | Class/Utility | Description |
| :--- | :--- | :--- |
| **Brute Force** | `ArgKmin` / `RadiusNeighbors` | Uses the `PairwiseDistancesReduction` engine for efficient computation [sklearn/neighbors/_base.py:20](). |
| **K-D Tree** | `KDTree` | Fast for low-dimensional data ($D < 20$) [sklearn/neighbors/_base.py:23](). |
| **Ball Tree** | `BallTree` | Handles higher dimensions better than K-D trees by using hyper-spheres [sklearn/neighbors/_base.py:22](). |

### Supervised Neighbors
Supervised neighbors methods inherit from `KNeighborsMixin` or `RadiusNeighborsMixin` [sklearn/neighbors/_base.py:38]().
*   **Classification**: `KNeighborsClassifier` and `RadiusNeighborsClassifier`.
*   **Regression**: `KNeighborsRegressor` and `RadiusNeighborsRegressor`.
*   **NCA**: `NeighborhoodComponentsAnalysis` (NCA) learns a linear transformation to maximize the leave-one-out classification accuracy [sklearn/neighbors/_nca.py]().

### Anomaly Detection: Local Outlier Factor (LOF)
`LocalOutlierFactor` measures the local density deviation of a given data point with respect to its neighbors [sklearn/neighbors/_lof.py](). It can be used for outlier detection (unsupervised) or novelty detection (semi-supervised).

### Data Flow: Neighbors Search
```mermaid
graph TD
    subgraph "sklearn.neighbors"
        NN["NearestNeighbors.fit(X)"] --> Fit["Build Index (BallTree/KDTree)"]
        Query["kneighbors(X_query)"] --> DistEngine["PairwiseDistancesReduction"]
        DistEngine --> Results["Distances & Indices"]
    end
    
    subgraph "Code Entities"
        Fit -.-> BT["_ball_tree.BallTree"]
        Fit -.-> KDT["_kd_tree.KDTree"]
        DistEngine -.-> AK["ArgKmin (Cython)"]
    end
```
**Sources:** [sklearn/neighbors/_base.py:1-65](), [sklearn/neighbors/_unsupervised.py]().

---

## 2. Support Vector Machines (SVMs)

`scikit-learn` provides SVM implementations wrapping the `libsvm` and `liblinear` C++ libraries.

### LibSVM-based Estimators
Classes like `SVC`, `SVR`, `NuSVC`, and `NuSVR` inherit from `BaseLibSVM` [sklearn/svm/_base.py:86](). They support various kernels: `linear`, `poly`, `rbf`, `sigmoid`, and `precomputed` [sklearn/svm/_base.py:95-98]().

*   **SVC**: C-Support Vector Classification.
*   **NuSVC**: Similar to SVC but uses a parameter $\nu$ to control the number of support vectors [sklearn/svm/_base.py:45]().
*   **OneClassSVM**: Unsupervised outlier detection [sklearn/svm/_classes.py:33]().

### LibLinear-based Estimators
`LinearSVC` and `LinearSVR` are implemented using `liblinear`. They are optimized for the linear kernel and scale better to large datasets ($N > 10,000$) [sklearn/svm/_classes.py:47-50]().
*   `LinearSVC` supports `l1` and `l2` penalties and `hinge` or `squared_hinge` losses [sklearn/svm/_classes.py:63-72]().
*   It allows solving the optimization in the `primal` or `dual` space, controlled by the `dual` parameter [sklearn/svm/_classes.py:74]().

### Entity Map: SVM Subsystem
```mermaid
graph LR
    subgraph "User API"
        SVC["SVC"]
        LSVC["LinearSVC"]
    end

    subgraph "Base Classes"
        BSVM["BaseLibSVM"]
        LLIN["LinearClassifierMixin"]
    end

    subgraph "C-Wrappers"
        LIBSVM["_libsvm.fit"]
        LIBLIN["_liblinear.train"]
    end

    SVC --> BSVM
    LSVC --> LLIN
    BSVM --> LIBSVM
    LLIN --> LIBLIN
```
**Sources:** [sklearn/svm/_base.py:86-116](), [sklearn/svm/_classes.py:44-85]().

---

## 3. Naive Bayes

Naive Bayes estimators implement supervised learning based on Bayes' theorem with the "naive" assumption of conditional independence between features.

*   **GaussianNB**: Implements the Gaussian Naive Bayes algorithm for classification. It can perform online updates via `partial_fit` [sklearn/naive_bayes.py:162-166]().
*   **MultinomialNB**: For multinomially distributed data (e.g., text word counts) [sklearn/naive_bayes.py:44]().
*   **BernoulliNB**: For multivariate Bernoulli distributions (binary/boolean features) [sklearn/naive_bayes.py:40]().
*   **ComplementNB**: Designed to correct the "severe assumptions" made by standard MultinomialNB, particularly for imbalanced datasets [sklearn/naive_bayes.py:42]().

**Sources:** [sklearn/naive_bayes.py:1-45]().

---

## 4. Gaussian Processes (GP)

Gaussian Processes are a generic supervised learning method designed to solve regression and probabilistic classification problems.

*   **GaussianProcessRegressor**: Implements GP regression (GPR) [sklearn/gaussian_process/_gpr.py:32](). It computes the Cholesky decomposition of the kernel matrix $K$ during `fit` [sklearn/gaussian_process/_gpr.py:154]().
*   **GaussianProcessClassifier**: Implements GP classification (GPC) using Laplace approximation [sklearn/gaussian_process/_gpc.py]().
*   **Kernels**: The `sklearn.gaussian_process.kernels` module provides building blocks like `RBF`, `Matern`, `WhiteKernel`, and `ExpSineSquared` [sklearn/gaussian_process/kernels.py]().

**Sources:** [sklearn/gaussian_process/_gpr.py:32-160]().

---

## 5. Neural Networks

`scikit-learn` implements Multi-layer Perceptron (MLP) models and Bernoulli Restricted Boltzmann Machines (RBM).

### Multi-layer Perceptron (MLP)
`MLPClassifier` and `MLPRegressor` inherit from `BaseMultilayerPerceptron` [sklearn/neural_network/_multilayer_perceptron.py:58]().
*   **Solvers**: Supports `lbfgs`, `sgd`, and `adam` [sklearn/neural_network/_multilayer_perceptron.py:73]().
*   **Activations**: Supports `identity`, `logistic`, `tanh`, and `relu` [sklearn/neural_network/_multilayer_perceptron.py:72]().
*   **Forward Pass**: The `_forward_pass` method iterates through layers, applying weights (`coefs_`) and biases (`intercepts_`) followed by activation functions [sklearn/neural_network/_multilayer_perceptron.py:164-187]().

### Restricted Boltzmann Machines (RBM)
`BernoulliRBM` implements a supervised or unsupervised feature extractor using a graphical model [sklearn/neural_network/_rbm.py]().

**Sources:** [sklearn/neural_network/_multilayer_perceptron.py:58-187]().

---

## 6. Manifold Learning

Manifold learning is an approach to non-linear dimensionality reduction.

| Algorithm | Class | Key Functionality |
| :--- | :--- | :--- |
| **t-SNE** | `TSNE` | Visualizes high-dimensional data by converting similarities to joint probabilities [sklearn/manifold/_t_sne.py:488](). |
| **Isomap** | `Isomap` | Seeks a lower-dimensional embedding that maintains geodesic distances between all points [sklearn/manifold/_isomap.py](). |
| **LLE** | `LocallyLinearEmbedding` | Seeks a lower-dimensional projection of the data which preserves distances within local neighborhoods [sklearn/manifold/_locally_linear.py](). |
| **MDS** | `MDS` | Multidimensional Scaling [sklearn/manifold/_mds.py](). |

### t-SNE Data Flow
1.  Compute pairwise distances in high-dimensional space.
2.  Compute joint probabilities $P$ using `_joint_probabilities` or `_joint_probabilities_nn` [sklearn/manifold/_t_sne.py:38, 71]().
3.  Minimize the Kullback-Leibler (KL) divergence between $P$ and the low-dimensional probabilities $Q$ using gradient descent [sklearn/manifold/_t_sne.py:128]().

**Sources:** [sklearn/manifold/_t_sne.py:38-202]().

---

# Page: Dimensionality Reduction

# Dimensionality Reduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/modules/decomposition.rst](doc/modules/decomposition.rst)
- [doc/modules/random_projection.rst](doc/modules/random_projection.rst)
- [doc/whats_new/upcoming_changes/array-api/33573.feature.rst](doc/whats_new/upcoming_changes/array-api/33573.feature.rst)
- [examples/decomposition/plot_faces_decomposition.py](examples/decomposition/plot_faces_decomposition.py)
- [sklearn/cluster/_feature_agglomeration.py](sklearn/cluster/_feature_agglomeration.py)
- [sklearn/cluster/tests/test_feature_agglomeration.py](sklearn/cluster/tests/test_feature_agglomeration.py)
- [sklearn/covariance/_elliptic_envelope.py](sklearn/covariance/_elliptic_envelope.py)
- [sklearn/covariance/_empirical_covariance.py](sklearn/covariance/_empirical_covariance.py)
- [sklearn/covariance/_graph_lasso.py](sklearn/covariance/_graph_lasso.py)
- [sklearn/covariance/_robust_covariance.py](sklearn/covariance/_robust_covariance.py)
- [sklearn/covariance/_shrunk_covariance.py](sklearn/covariance/_shrunk_covariance.py)
- [sklearn/covariance/tests/test_covariance.py](sklearn/covariance/tests/test_covariance.py)
- [sklearn/covariance/tests/test_graphical_lasso.py](sklearn/covariance/tests/test_graphical_lasso.py)
- [sklearn/covariance/tests/test_robust_covariance.py](sklearn/covariance/tests/test_robust_covariance.py)
- [sklearn/decomposition/_base.py](sklearn/decomposition/_base.py)
- [sklearn/decomposition/_dict_learning.py](sklearn/decomposition/_dict_learning.py)
- [sklearn/decomposition/_factor_analysis.py](sklearn/decomposition/_factor_analysis.py)
- [sklearn/decomposition/_fastica.py](sklearn/decomposition/_fastica.py)
- [sklearn/decomposition/_incremental_pca.py](sklearn/decomposition/_incremental_pca.py)
- [sklearn/decomposition/_kernel_pca.py](sklearn/decomposition/_kernel_pca.py)
- [sklearn/decomposition/_lda.py](sklearn/decomposition/_lda.py)
- [sklearn/decomposition/_nmf.py](sklearn/decomposition/_nmf.py)
- [sklearn/decomposition/_online_lda_fast.pyx](sklearn/decomposition/_online_lda_fast.pyx)
- [sklearn/decomposition/_pca.py](sklearn/decomposition/_pca.py)
- [sklearn/decomposition/_sparse_pca.py](sklearn/decomposition/_sparse_pca.py)
- [sklearn/decomposition/_truncated_svd.py](sklearn/decomposition/_truncated_svd.py)
- [sklearn/decomposition/tests/test_dict_learning.py](sklearn/decomposition/tests/test_dict_learning.py)
- [sklearn/decomposition/tests/test_fastica.py](sklearn/decomposition/tests/test_fastica.py)
- [sklearn/decomposition/tests/test_incremental_pca.py](sklearn/decomposition/tests/test_incremental_pca.py)
- [sklearn/decomposition/tests/test_kernel_pca.py](sklearn/decomposition/tests/test_kernel_pca.py)
- [sklearn/decomposition/tests/test_nmf.py](sklearn/decomposition/tests/test_nmf.py)
- [sklearn/decomposition/tests/test_online_lda.py](sklearn/decomposition/tests/test_online_lda.py)
- [sklearn/decomposition/tests/test_pca.py](sklearn/decomposition/tests/test_pca.py)
- [sklearn/decomposition/tests/test_sparse_pca.py](sklearn/decomposition/tests/test_sparse_pca.py)
- [sklearn/decomposition/tests/test_truncated_svd.py](sklearn/decomposition/tests/test_truncated_svd.py)
- [sklearn/dummy.py](sklearn/dummy.py)
- [sklearn/random_projection.py](sklearn/random_projection.py)
- [sklearn/tests/test_dummy.py](sklearn/tests/test_dummy.py)
- [sklearn/tests/test_random_projection.py](sklearn/tests/test_random_projection.py)

</details>



Dimensionality reduction involves transforming data from a high-dimensional space into a low-dimensional space such that the low-dimensional representation retains some meaningful properties of the original data. In scikit-learn, these techniques are primarily implemented as transformers within the `sklearn.decomposition` and `sklearn.random_projection` modules.

## 1. Principal Component Analysis (PCA)

PCA is a linear dimensionality reduction technique that uses Singular Value Decomposition (SVD) to project data to a lower dimensional space while maximizing explained variance `[sklearn/decomposition/_pca.py:113-122]()`.

### Data Flow and Solvers
The `PCA` class supports multiple solvers selected via the `svd_solver` parameter `[sklearn/decomposition/_pca.py:175-176]()`:
*   **full**: Runs exact full SVD via LAPACK `[sklearn/decomposition/_pca.py:120]()`.
*   **arpack**: Uses `scipy.sparse.linalg.svds` for truncated SVD, suitable for sparse data `[sklearn/decomposition/_pca.py:124-126]()`.
*   **randomized**: Implements the Halko et al. method for efficient approximation on large datasets `[sklearn/decomposition/_pca.py:120-122]()`.
*   **covariance_eigh**: Used when $n_{samples} \gg n_{features}$ by computing the eigendecomposition of the covariance matrix `[sklearn/decomposition/_pca.py:179-181]()`.

### PCA Internal Logic
```mermaid
graph TD
    subgraph "sklearn.decomposition._pca.PCA"
        fit["fit(X)"] --> validate["validate_data(X)"]
        validate --> dispatch{"Select svd_solver"}
        dispatch -- "full" --> lapack["_fit_full(X)"]
        dispatch -- "arpack" --> arpack_solve["_fit_arpack(X)"]
        dispatch -- "randomized" --> rand_svd["_randomized_svd(...)"]
        dispatch -- "covariance_eigh" --> eigh["_fit_covariance_eigh(X)"]
        
        lapack --> components["Set components_, explained_variance_"]
        arpack_solve --> components
        rand_svd --> components
        eigh --> components
    end
```
**Sources:** `[sklearn/decomposition/_pca.py:113-200]()`, `[sklearn/decomposition/_base.py:1-50]()`

## 2. Specialized PCA Variants

### Incremental PCA
`IncrementalPCA` allows for out-of-core PCA by processing data in minibatches using the `partial_fit` method `[doc/modules/decomposition.rst:69-75]()`. It stores estimates of component and noise variances incrementally to update the model without keeping all samples in memory `[doc/modules/decomposition.rst:81-84]()`.

### Kernel PCA
`KernelPCA` performs non-linear dimensionality reduction using kernels (e.g., RBF, polynomial) `[sklearn/decomposition/_kernel_pca.py:32-37]()`. It computes the kernel matrix and performs eigenvalue decomposition using `scipy.linalg.eigh` or `scipy.sparse.linalg.eigsh` `[sklearn/decomposition/_kernel_pca.py:38-42]()`.

### Sparse PCA
`SparsePCA` and `MiniBatchSparsePCA` find a set of sparse components that best reconstruct the data, controlled by an L1 penalty on the components `[sklearn/decomposition/_sparse_pca.py:1-20]()`.

## 3. Matrix Factorization Methods

### Non-negative Matrix Factorization (NMF)
NMF decomposes a non-negative matrix $X$ into two non-negative matrices $W$ and $H$ `[sklearn/decomposition/_nmf.py:1-20]()`. It minimizes the beta-divergence between $X$ and $WH$ `[sklearn/decomposition/_nmf.py:78-104]()`.

| Feature | Description |
| :--- | :--- |
| **Objective** | $\frac{1}{2} ||X - WH||_{Fro}^2$ (default) `[sklearn/decomposition/_nmf.py:114-123]()` |
| **Solvers** | Coordinate Descent ('cd') or Multiplicative Update ('mu') `[sklearn/decomposition/_nmf.py:1000-1010]()` |
| **Initialization** | 'nndsvd', 'nndsvda', 'nndsvdar', or 'random' `[sklearn/decomposition/_nmf.py:214-230]()` |

### Dictionary Learning
`DictionaryLearning` finds a sparse representation of the input data as a linear combination of atoms from a learned dictionary `[sklearn/decomposition/_dict_learning.py:1-20]()`. The process alternates between:
1.  **Sparse Coding**: Finding the best sparse codes $U$ for a fixed dictionary $V$ `[sklearn/decomposition/_dict_learning.py:36-49]()`.
2.  **Dictionary Update**: Updating the dictionary $V$ for fixed codes $U$ `[sklearn/decomposition/_dict_learning.py:650-660]()`.

**Sources:** `[sklearn/decomposition/_nmf.py:1-200]()`, `[sklearn/decomposition/_dict_learning.py:1-100]()`

## 4. Latent Dirichlet Allocation (LDA)
`LatentDirichletAllocation` is a generative probabilistic model for collections of discrete data such as text corpora `[sklearn/decomposition/_lda.py:1-20]()`. It uses online variational Bayes for estimation, which is efficient for large datasets `[sklearn/decomposition/_lda.py:500-520]()`.

## 5. Random Projections
The `sklearn.random_projection` module implements computationally efficient dimensionality reduction based on the Johnson-Lindenstrauss lemma `[sklearn/random_projection.py:1-23]()`.

### Implementation Entities
*   **GaussianRandomProjection**: Uses a dense matrix where components are drawn from $N(0, 1/n_{components})$ `[sklearn/random_projection.py:50]()`, `[sklearn/random_projection.py:169-175]()`.
*   **SparseRandomProjection**: Uses a sparse random matrix, which is more memory-efficient and faster for transformations `[sklearn/random_projection.py:51]()`, `[sklearn/random_projection.py:400-420]()`.
*   **johnson_lindenstrauss_min_dim**: A utility to calculate the minimum number of components required to preserve pairwise distances within a tolerance `eps` `[sklearn/random_projection.py:63-92]()`.

### Projection Flow
```mermaid
graph LR
    subgraph "Random Projection Pipeline"
        X["Input X (n_samples, n_features)"] --> Fit["fit(X)"]
        Fit --> JL["johnson_lindenstrauss_min_dim(n_samples, eps)"]
        JL --> Gen["_gaussian_random_matrix OR _sparse_random_matrix"]
        Gen --> Comp["Attribute: components_"]
        X --> Trans["transform(X)"]
        Comp --> Trans
        Trans --> Y["Output Y (n_samples, n_components)"]
    end
    
    subgraph "Code Entities"
        GenEntity["_gaussian_random_matrix"]
        SparseEntity["_sparse_random_matrix"]
        SafeDot["safe_sparse_dot"]
    end
    
    Gen -.-> GenEntity
    Trans -.-> SafeDot
```
**Sources:** `[sklearn/random_projection.py:1-150]()`, `[sklearn/random_projection.py:300-450]()`

## 6. Truncated SVD and ICA

### Truncated SVD
`TruncatedSVD` (also known as Latent Semantic Analysis in NLP) performs SVD on sparse matrices without centering the data `[sklearn/decomposition/_truncated_svd.py:1-30]()`. This makes it suitable for TF-IDF matrices where centering would destroy sparsity.

### FastICA
`FastICA` implements Independent Component Analysis to separate a multivariate signal into additive subcomponents that are maximally independent `[sklearn/decomposition/_fastica.py:1-6]()`.
*   **Algorithms**: Supports 'parallel' and 'deflation' modes `[sklearn/decomposition/_fastica.py:212-213]()`.
*   **Functions**: Uses neg-entropy approximations like `logcosh`, `exp`, and `cube` `[sklearn/decomposition/_fastica.py:228-232]()`.

**Sources:** `[sklearn/decomposition/_truncated_svd.py:1-50]()`, `[sklearn/decomposition/_fastica.py:1-100]()`

---

# Page: Model Evaluation & Selection

# Model Evaluation & Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/modules/cross_validation.rst](doc/modules/cross_validation.rst)
- [doc/modules/grid_search.rst](doc/modules/grid_search.rst)
- [doc/modules/model_evaluation.rst](doc/modules/model_evaluation.rst)
- [doc/visualizations.rst](doc/visualizations.rst)
- [doc/whats_new/upcoming_changes/sklearn.model_selection/34250.api.rst](doc/whats_new/upcoming_changes/sklearn.model_selection/34250.api.rst)
- [doc/whats_new/v1.5.rst](doc/whats_new/v1.5.rst)
- [sklearn/metrics/__init__.py](sklearn/metrics/__init__.py)
- [sklearn/metrics/_classification.py](sklearn/metrics/_classification.py)
- [sklearn/metrics/_ranking.py](sklearn/metrics/_ranking.py)
- [sklearn/metrics/_scorer.py](sklearn/metrics/_scorer.py)
- [sklearn/metrics/tests/test_classification.py](sklearn/metrics/tests/test_classification.py)
- [sklearn/metrics/tests/test_ranking.py](sklearn/metrics/tests/test_ranking.py)
- [sklearn/metrics/tests/test_score_objects.py](sklearn/metrics/tests/test_score_objects.py)
- [sklearn/model_selection/_search.py](sklearn/model_selection/_search.py)
- [sklearn/model_selection/_search_successive_halving.py](sklearn/model_selection/_search_successive_halving.py)
- [sklearn/model_selection/_split.py](sklearn/model_selection/_split.py)
- [sklearn/model_selection/_validation.py](sklearn/model_selection/_validation.py)
- [sklearn/model_selection/tests/test_search.py](sklearn/model_selection/tests/test_search.py)
- [sklearn/model_selection/tests/test_split.py](sklearn/model_selection/tests/test_split.py)
- [sklearn/model_selection/tests/test_successive_halving.py](sklearn/model_selection/tests/test_successive_halving.py)
- [sklearn/model_selection/tests/test_validation.py](sklearn/model_selection/tests/test_validation.py)

</details>



## Purpose and Scope

This document covers the systems in scikit-learn for evaluating model performance and selecting optimal hyperparameters. The model evaluation & selection subsystem provides tools for:

1.  **Scoring models** using predefined or custom metrics.
2.  **Cross-validation** to estimate generalization performance.
3.  **Hyperparameter search** via grid search, randomized search, or successive halving.

For detailed information about individual metrics and their implementations, see [Metrics & Scoring](#5.1). For cross-validation strategies and splitters, see [Cross-Validation](#5.2). For hyperparameter tuning, see [Hyperparameter Search](#5.3). For pairwise metrics, see [Pairwise Metrics and Distance Computation](#5.4). For model interpretation tools, see [Model Inspection](#5.5).

---

## Overview Architecture

The model evaluation & selection system consists of interconnected subsystems that work together to provide a complete workflow from model training to hyperparameter optimization.

### System Architecture

```mermaid
graph TB
    subgraph "User Interface"
        CrossValScore["cross_val_score()"]
        CrossValidate["cross_validate()"]
        GridSearchCV["GridSearchCV"]
        RandomSearchCV["RandomizedSearchCV"]
    end
    
    subgraph "Scoring System"
        CheckScoring["check_scoring()"]
        MakeScorer["make_scorer()"]
        BaseScorer["_BaseScorer"]
        MultimetricScorer["_MultimetricScorer"]
        ScorersRegistry["get_scorer_names()"]
    end
    
    subgraph "Cross-Validation Engine"
        FitAndScore["_fit_and_score()"]
        CheckCV["check_cv()"]
        ProcessRouting["process_routing()"]
    end
    
    subgraph "CV Splitters"
        KFold["KFold"]
        StratifiedKFold["StratifiedKFold"]
        GroupKFold["GroupKFold"]
        ShuffleSplit["ShuffleSplit"]
    end
    
    subgraph "Hyperparameter Tools"
        ParameterGrid["ParameterGrid"]
        ParameterSampler["ParameterSampler"]
        BaseSearchCV["BaseSearchCV"]
    end
    
    CrossValScore --> CheckScoring
    CrossValidate --> CheckScoring
    CrossValidate --> CheckCV
    CrossValidate --> FitAndScore
    
    GridSearchCV --> BaseSearchCV
    RandomSearchCV --> BaseSearchCV
    BaseSearchCV --> CheckScoring
    BaseSearchCV --> CheckCV
    BaseSearchCV --> FitAndScore
    
    CheckScoring --> ScorersRegistry
    CheckScoring --> BaseScorer
    CheckScoring --> MultimetricScorer
    MakeScorer --> BaseScorer
    
    CheckCV --> KFold
    CheckCV --> StratifiedKFold
    CheckCV --> GroupKFold
    
    GridSearchCV --> ParameterGrid
    RandomSearchCV --> ParameterSampler
    
    FitAndScore --> ProcessRouting
```

Sources: [sklearn/model_selection/_validation.py:101-117](), [sklearn/model_selection/_search.py:440-485](), [sklearn/metrics/_scorer.py:115-132](), [sklearn/model_selection/_split.py:38-56]()

---

## Scoring System Architecture

The scoring system normalizes the interface for evaluating model performance. All scorers follow the convention that **higher values are better** [sklearn/metrics/_classification.py:1-8]().

### Scoring Components

```mermaid
graph TB
    subgraph "User API"
        StringNames["String names<br/>'accuracy', 'roc_auc', etc"]
        CustomCallable["Custom callable<br/>scorer(estimator, X, y)"]
        MakeScorerCall["make_scorer(metric_func,<br/>greater_is_better,<br/>response_method)"]
    end
    
    subgraph "Normalization Layer"
        CheckScoring["check_scoring(estimator,<br/>scoring, raise_exc)"]
        CheckMultimetric["_check_multimetric_scoring()"]
    end
    
    subgraph "Scorer Objects"
        BaseScorer["_BaseScorer<br/>response_method handling"]
        MultimetricScorerClass["_MultimetricScorer<br/>Efficient caching"]
    end
    
    subgraph "Registry"
        ScorersDict["get_scorer_names()"]
    end
    
    subgraph "Metric Functions"
        AccuracyScore["accuracy_score()"]
        RocAucScore["roc_auc_score()"]
        LogLoss["log_loss()"]
        R2Score["r2_score()"]
    end
    
    StringNames --> CheckScoring
    CustomCallable --> CheckScoring
    MakeScorerCall --> BaseScorer
    
    CheckScoring --> ScorersDict
    CheckScoring --> CheckMultimetric
    CheckMultimetric --> MultimetricScorerClass
    
    BaseScorer --> AccuracyScore
    BaseScorer --> RocAucScore
    BaseScorer --> LogLoss
    BaseScorer --> R2Score
```

Sources: [sklearn/metrics/_scorer.py:260-395](), [sklearn/metrics/_scorer.py:115-185](), [sklearn/metrics/_classification.py:1-8]()

### Key Classes and Functions

| Component | Location | Purpose |
| :--- | :--- | :--- |
| `check_scoring()` | [sklearn/metrics/_scorer.py:260-395]() | Normalizes scoring parameter to a scorer object. |
| `make_scorer()` | [sklearn/metrics/_scorer.py:652-807]() | Creates a custom scorer from a metric function. |
| `_BaseScorer` | [sklearn/metrics/_scorer.py:169-258]() | Internal base for scorers that handle `response_method`. |
| `_MultimetricScorer` | [sklearn/metrics/_scorer.py:115-185]() | Evaluates multiple metrics efficiently using prediction caching. |
| `get_scorer_names()` | [sklearn/metrics/_scorer.py:39]() | Returns the list of all available predefined scorers. |

### Scorer Response Methods

The scoring system handles different prediction methods (probabilities, decision scores, or hard labels) via `response_method` [sklearn/metrics/_scorer.py:169-228]().

```mermaid
graph LR
    Estimator["Estimator"]
    
    subgraph "Response Priority"
        ResponseMethod["response_method list<br/>e.g., ['decision_function',<br/>'predict_proba', 'predict']"]
    end
    
    subgraph "Estimator Methods"
        DecisionFunction["decision_function()"]
        PredictProba["predict_proba()"]
        Predict["predict()"]
    end
    
    subgraph "Output"
        Predictions["Predictions/Scores"]
    end
    
    ResponseMethod --> DecisionFunction
    ResponseMethod --> PredictProba
    ResponseMethod --> Predict
    
    DecisionFunction --> Predictions
    PredictProba --> Predictions
    Predict --> Predictions
    
    Estimator --> DecisionFunction
    Estimator --> PredictProba
    Estimator --> Predict
```

Sources: [sklearn/metrics/_scorer.py:92-104](), [sklearn/utils/_response.py:77-105]()

---

## Cross-Validation Framework

The cross-validation framework evaluates models by splitting data, training on subsets, and computing scores on held-out data [sklearn/model_selection/_validation.py:1-4]().

### Cross-Validation Components

```mermaid
graph TB
    subgraph "Entry Points"
        CVScore["cross_val_score(estimator,<br/>X, y, cv, scoring)"]
        CVValidate["cross_validate(estimator,<br/>X, y, cv, scoring,<br/>return_train_score)"]
        CVPredict["cross_val_predict(estimator,<br/>X, y, cv, method)"]
    end
    
    subgraph "Validation Layer"
        CheckCV["check_cv(cv, y, classifier)"]
        IndexableCheck["indexable(X, y, groups)"]
    end
    
    subgraph "Core Engine"
        FitAndScore["_fit_and_score(estimator,<br/>X, y, scorer, train,<br/>test, parameters,<br/>fit_params)"]
    end
    
    subgraph "Parallel Execution"
        ParallelObj["Parallel(n_jobs,<br/>pre_dispatch)"]
        DelayedCall["delayed(_fit_and_score)"]
    end
    
    CVScore --> CheckCV
    CVValidate --> CheckCV
    CVValidate --> IndexableCheck
    CVValidate --> ParallelObj
    
    ParallelObj --> DelayedCall
    DelayedCall --> FitAndScore
```

Sources: [sklearn/model_selection/_validation.py:101-424](), [sklearn/model_selection/_validation.py:667-915]()

### The _fit_and_score Function

The `_fit_and_score()` function is the internal workhorse for cross-validation. It handles a single fold: splitting data, fitting the model, and computing scores [sklearn/model_selection/_validation.py:667-915]().

### CV Splitter Hierarchy

| Category | Splitters | Purpose |
| :--- | :--- | :--- |
| **Basic** | `KFold`, `ShuffleSplit` | General purpose i.i.d. data splitting. |
| **Stratified** | `StratifiedKFold`, `StratifiedShuffleSplit` | Preserves class proportions in folds. |
| **Grouped** | `GroupKFold`, `GroupShuffleSplit` | Ensures same group isn't in both train and test. |
| **Leave-P** | `LeaveOneOut`, `LeavePOut`, `LeaveOneGroupOut` | Exhaustive or high-fold count splitting. |

Sources: [sklearn/model_selection/_split.py:38-56](), [sklearn/model_selection/_split.py:171-215]()

---

## Hyperparameter Search

The hyperparameter search system automates finding optimal model parameters through systematic exploration [sklearn/model_selection/_search.py:1-4]().

### Search Architecture

```mermaid
graph TB
    subgraph "Search Classes"
        GridSearchCV["GridSearchCV(estimator,<br/>param_grid, scoring,<br/>cv, refit)"]
        RandomizedSearchCV["RandomizedSearchCV(estimator,<br/>param_distributions,<br/>n_iter, scoring, cv)"]
    end
    
    subgraph "Base Implementation"
        BaseSearchCV["BaseSearchCV<br/>score(), predict()<br/>best_estimator_<br/>cv_results_"]
    end
    
    subgraph "Parameter Generation"
        ParameterGrid["ParameterGrid(param_grid)"]
        ParameterSampler["ParameterSampler(param_distributions,<br/>n_iter)"]
    end
    
    GridSearchCV --> BaseSearchCV
    RandomizedSearchCV --> BaseSearchCV
    
    GridSearchCV --> ParameterGrid
    RandomizedSearchCV --> ParameterSampler
```

Sources: [sklearn/model_selection/_search.py:67-151](), [sklearn/model_selection/_search.py:220-354]()

### Successive Halving
Scikit-learn also provides `HalvingGridSearchCV` and `HalvingRandomSearchCV` for more efficient searches by iteratively discarding poorly performing candidates on small data subsets [sklearn/model_selection/_search_successive_halving.py]().

---

## Metadata Routing

Scikit-learn supports a metadata routing system to pass parameters like `sample_weight` or `groups` through meta-estimators and validation functions [sklearn/model_selection/_validation.py:42-48]().

**Routing Mechanism:**
- `MetadataRouter` and `process_routing` manage parameter forwarding [sklearn/model_selection/_validation.py:47]().
- Consumers must request metadata via `set_{method}_request` methods [sklearn/model_selection/_split.py:114]().

---

## Error Handling and Performance

### Parallel Execution
Parallelization is handled via `joblib`. The `n_jobs` parameter determines the number of concurrent processes, and `pre_dispatch` controls memory consumption by limiting the number of tasks sent to workers [sklearn/model_selection/_validation.py:186-191]().

### Error Handling
The `error_score` parameter in cross-validation and search classes allows the system to catch fit failures and return a specified value (like `np.nan`) instead of crashing the entire process [sklearn/model_selection/_validation.py:116]().

Sources: [sklearn/model_selection/_validation.py:101-117](), [sklearn/model_selection/_search.py:854-967]()

---

# Page: Metrics & Scoring

# Metrics & Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/modules/array_api.rst](doc/modules/array_api.rst)
- [doc/modules/clustering.rst](doc/modules/clustering.rst)
- [doc/modules/model_evaluation.rst](doc/modules/model_evaluation.rst)
- [doc/visualizations.rst](doc/visualizations.rst)
- [doc/whats_new/upcoming_changes/sklearn.metrics/34443.api.rst](doc/whats_new/upcoming_changes/sklearn.metrics/34443.api.rst)
- [doc/whats_new/v1.6.rst](doc/whats_new/v1.6.rst)
- [examples/model_selection/plot_det.py](examples/model_selection/plot_det.py)
- [examples/model_selection/plot_precision_recall.py](examples/model_selection/plot_precision_recall.py)
- [sklearn/metrics/__init__.py](sklearn/metrics/__init__.py)
- [sklearn/metrics/_classification.py](sklearn/metrics/_classification.py)
- [sklearn/metrics/_plot/confusion_matrix.py](sklearn/metrics/_plot/confusion_matrix.py)
- [sklearn/metrics/_plot/det_curve.py](sklearn/metrics/_plot/det_curve.py)
- [sklearn/metrics/_plot/precision_recall_curve.py](sklearn/metrics/_plot/precision_recall_curve.py)
- [sklearn/metrics/_plot/roc_curve.py](sklearn/metrics/_plot/roc_curve.py)
- [sklearn/metrics/_plot/tests/test_common_curve_display.py](sklearn/metrics/_plot/tests/test_common_curve_display.py)
- [sklearn/metrics/_plot/tests/test_confusion_matrix_display.py](sklearn/metrics/_plot/tests/test_confusion_matrix_display.py)
- [sklearn/metrics/_plot/tests/test_det_curve_display.py](sklearn/metrics/_plot/tests/test_det_curve_display.py)
- [sklearn/metrics/_plot/tests/test_precision_recall_display.py](sklearn/metrics/_plot/tests/test_precision_recall_display.py)
- [sklearn/metrics/_plot/tests/test_roc_curve_display.py](sklearn/metrics/_plot/tests/test_roc_curve_display.py)
- [sklearn/metrics/_ranking.py](sklearn/metrics/_ranking.py)
- [sklearn/metrics/_regression.py](sklearn/metrics/_regression.py)
- [sklearn/metrics/_scorer.py](sklearn/metrics/_scorer.py)
- [sklearn/metrics/cluster/__init__.py](sklearn/metrics/cluster/__init__.py)
- [sklearn/metrics/cluster/_supervised.py](sklearn/metrics/cluster/_supervised.py)
- [sklearn/metrics/cluster/_unsupervised.py](sklearn/metrics/cluster/_unsupervised.py)
- [sklearn/metrics/cluster/tests/test_common.py](sklearn/metrics/cluster/tests/test_common.py)
- [sklearn/metrics/cluster/tests/test_supervised.py](sklearn/metrics/cluster/tests/test_supervised.py)
- [sklearn/metrics/cluster/tests/test_unsupervised.py](sklearn/metrics/cluster/tests/test_unsupervised.py)
- [sklearn/metrics/tests/test_classification.py](sklearn/metrics/tests/test_classification.py)
- [sklearn/metrics/tests/test_common.py](sklearn/metrics/tests/test_common.py)
- [sklearn/metrics/tests/test_ranking.py](sklearn/metrics/tests/test_ranking.py)
- [sklearn/metrics/tests/test_regression.py](sklearn/metrics/tests/test_regression.py)
- [sklearn/metrics/tests/test_score_objects.py](sklearn/metrics/tests/test_score_objects.py)
- [sklearn/tests/test_docstrings.py](sklearn/tests/test_docstrings.py)
- [sklearn/utils/__init__.py](sklearn/utils/__init__.py)
- [sklearn/utils/_array_api.py](sklearn/utils/_array_api.py)
- [sklearn/utils/_plotting.py](sklearn/utils/_plotting.py)
- [sklearn/utils/tests/test_array_api.py](sklearn/utils/tests/test_array_api.py)
- [sklearn/utils/tests/test_plotting.py](sklearn/utils/tests/test_plotting.py)

</details>



The Metrics & Scoring system provides performance evaluation capabilities for machine learning models through a comprehensive collection of metric functions and a flexible scoring API. This system enables quantitative assessment of model quality across classification, regression, clustering, and ranking tasks, and integrates seamlessly with model selection tools like cross-validation and hyperparameter search.

## Architecture Overview

The metrics and scoring system is organized into several key components that work together to provide comprehensive model evaluation capabilities:

Title: Metrics System Data Flow
```mermaid
flowchart TD
    subgraph "Core Metric Categories"
        ClassificationMetrics["Classification Metrics<br/>accuracy_score, f1_score<br/>precision_score, recall_score"]
        RegressionMetrics["Regression Metrics<br/>mean_squared_error, r2_score<br/>mean_absolute_error"]
        RankingMetrics["Ranking Metrics<br/>roc_auc_score, average_precision_score<br/>ndcg_score"]
        ClusterMetrics["Clustering Metrics<br/>adjusted_rand_score, silhouette_score<br/>mutual_info_score"]
    end
    
    subgraph "Scoring API [sklearn/metrics/_scorer.py]"
        make_scorer["make_scorer<br/>Creates scorer objects<br/>from metric functions"]
        get_scorer["get_scorer<br/>Retrieves predefined<br/>scorer objects"]
        _Scorer["_Scorer<br/>Scorer object<br/>implementation"]
        _MultimetricScorer["_MultimetricScorer<br/>Multiple metrics<br/>evaluation"]
    end
    
    subgraph "Model Selection Integration"
        GridSearchCV["GridSearchCV<br/>cross_val_score<br/>validation_curve"]
        EstimatorScore["Estimator.score()<br/>Default scoring<br/>methods"]
    end
    
    ClassificationMetrics --> make_scorer
    RegressionMetrics --> make_scorer
    RankingMetrics --> make_scorer
    ClusterMetrics --> make_scorer
    
    make_scorer --> _Scorer
    get_scorer --> _Scorer
    _Scorer --> _MultimetricScorer
    
    _Scorer --> GridSearchCV
    _MultimetricScorer --> GridSearchCV
    EstimatorScore --> GridSearchCV
```

Sources: [sklearn/metrics/__init__.py:7-63](), [sklearn/metrics/_scorer.py:1-100](), [doc/modules/model_evaluation.rst:9-92]()

## Classification Metrics

Classification metrics evaluate the performance of models that predict discrete class labels. The core validation logic is handled by `_check_targets`, which ensures that `y_true` and `y_pred` belong to the same classification task (binary, multiclass, or multilabel-indicator) [sklearn/metrics/_classification.py:73-192]().

| Metric Function | Purpose | Implementation Details |
|-----------------|---------|------------------------|
| `accuracy_score` | Overall correctness | Supports `normalize` and `sample_weight` [sklearn/metrics/_classification.py:195-248]() |
| `confusion_matrix` | Detailed prediction breakdown | Computes matrix $C$ where $C_{i,j}$ is observations in group $i$ predicted as $j$ [sklearn/metrics/_classification.py:251-360]() |
| `precision_recall_fscore_support` | Comprehensive summary | Computes precision, recall, F-measure, and support for each class [sklearn/metrics/_classification.py:1484-1718]() |
| `f1_score` | Harmonic mean of precision/recall | Uses `precision_recall_fscore_support` with `beta=1.0` [sklearn/metrics/_classification.py:1085-1158]() |
| `log_loss` | Logarithmic loss | Cross-entropy loss for probability estimates [sklearn/metrics/_classification.py:2550-2720]() |

Title: Classification Target Validation and Data Flow
```mermaid
flowchart LR
    Y_True["y_true (labels)"] --> Check["_check_targets()"]
    Y_Pred["y_pred (predictions)"] --> Check
    
    Check --> Type{"Target Type?"}
    
    Type -- "binary" --> BinScore["accuracy_score<br/>precision_score<br/>recall_score"]
    Type -- "multiclass" --> MultiScore["balanced_accuracy_score<br/>f1_score(average='macro')"]
    Type -- "multilabel-indicator" --> LabelScore["hamming_loss<br/>jaccard_score"]
    
    BinScore --> Result["Metric Scalar Value"]
    MultiScore --> Result
    LabelScore --> Result
```

Sources: [sklearn/metrics/_classification.py:73-192](), [sklearn/metrics/tests/test_common.py:172-205]()

## Regression Metrics

Regression metrics assess the quality of continuous value predictions. Input validation is performed by `_check_reg_targets`, which handles single-output and multi-output regression tasks [sklearn/metrics/_regression.py:60-168]().

| Metric Function | Functional | Consistent Scoring Function |
|-----------------|------------|-----------------------------|
| `mean_squared_error` | Mean | Squared error (L2) [sklearn/metrics/_regression.py:408-518]() |
| `mean_absolute_error` | Median | Absolute error (L1) [sklearn/metrics/_regression.py:254-323]() |
| `mean_pinball_loss` | Quantile | Pinball loss [sklearn/metrics/_regression.py:1138-1240]() |
| `mean_tweedie_deviance` | Mean | Deviance based on Tweedie power [sklearn/metrics/_regression.py:848-944]() |
| `r2_score` | Explained Variance | Coefficient of determination [sklearn/metrics/_regression.py:688-845]() |

Sources: [sklearn/metrics/_regression.py:60-168](), [doc/modules/model_evaluation.rst:77-92]()

## Ranking Metrics

Ranking metrics evaluate predicted scores or probabilities. These functions typically take `y_score` (continuous values) instead of `y_pred` (labels) [sklearn/metrics/_ranking.py:1-8]().

*   **AUC (Area Under Curve):** General function for computing area using the trapezoidal rule [sklearn/metrics/_ranking.py:53-115]().
*   **ROC AUC Score:** Specifically for the Receiver Operating Characteristic curve. Supports binary, multiclass (OVR/OVO), and multilabel formats [sklearn/metrics/_ranking.py:504-645]().
*   **Average Precision:** Summarizes a precision-recall curve as the weighted mean of precisions [sklearn/metrics/_ranking.py:128-210]().

Sources: [sklearn/metrics/_ranking.py:53-645](), [sklearn/metrics/tests/test_common.py:135-144]()

## Clustering Metrics

Clustering metrics are divided into supervised (requiring ground truth labels) and unsupervised (evaluating cluster properties).

*   **Supervised:** `contingency_matrix` builds the class-cluster mapping [sklearn/metrics/cluster/_supervised.py:106-182](). Metrics like `adjusted_rand_score` and `mutual_info_score` use this matrix.
*   **Unsupervised:** `silhouette_score` and `calinski_harabasz_score` evaluate cluster separation and compactness [sklearn/metrics/cluster/_unsupervised.py]().

Sources: [sklearn/metrics/cluster/_supervised.py:34-182](), [doc/modules/clustering.rst:1-100]()

## Scoring API & make_scorer

The scoring API provides a high-level interface for model selection. It maps string identifiers (e.g., `"accuracy"`, `"neg_mean_squared_error"`) to scorer objects via `get_scorer` [sklearn/metrics/_scorer.py:850-950]().

### make_scorer
This factory function converts a metric function into a scorer object. Key parameters include:
*   `greater_is_better`: If False, the scorer negates the metric value (useful for losses) [sklearn/metrics/_scorer.py:700-715]().
*   `response_method`: Specifies which estimator method to call (`"predict"`, `"predict_proba"`, `"decision_function"`) [sklearn/metrics/_scorer.py:724-735]().

### _MultimetricScorer
Used when multiple metrics are requested in `cross_validate` or `GridSearchCV`. It efficiently caches predictions to avoid redundant estimator calls [sklearn/metrics/_scorer.py:100-200]().

Sources: [sklearn/metrics/_scorer.py:700-800](), [sklearn/metrics/_scorer.py:850-950]()

## Array API Support

Scikit-learn metrics have experimental support for Array API compliant inputs (e.g., PyTorch tensors, CuPy arrays) when `array_api_dispatch=True` is set in the global configuration [doc/modules/array_api.rst:62-90]().

Functions like `mean_absolute_error`, `mean_squared_error`, and `f1_score` use `get_namespace` and `move_to` utilities to perform computations in the input's native namespace (e.g., on GPU) [sklearn/metrics/_classification.py:125-131](), [sklearn/metrics/_regression.py:119-124]().

Sources: [sklearn/utils/_array_api.py:163-189](), [doc/modules/array_api.rst:103-150](), [doc/whats_new/v1.6.rst:103-200]()

## Visualizations

Scikit-learn provides `Display` classes for visual performance evaluation:
*   `ConfusionMatrixDisplay`: Visualizes the `confusion_matrix` [sklearn/metrics/_plot/confusion_matrix.py]().
*   `RocCurveDisplay`: Plots the ROC curve using `roc_curve` [sklearn/metrics/_plot/roc_curve.py]().
*   `PrecisionRecallDisplay`: Plots the PR curve [sklearn/metrics/_plot/precision_recall_curve.py]().

Sources: [sklearn/metrics/_plot/roc_curve.py:1-50](), [doc/whats_new/v1.6.rst:90-95]()

---

# Page: Cross-Validation

# Cross-Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/modules/cross_validation.rst](doc/modules/cross_validation.rst)
- [doc/modules/grid_search.rst](doc/modules/grid_search.rst)
- [doc/whats_new/upcoming_changes/sklearn.model_selection/34250.api.rst](doc/whats_new/upcoming_changes/sklearn.model_selection/34250.api.rst)
- [doc/whats_new/v1.5.rst](doc/whats_new/v1.5.rst)
- [sklearn/model_selection/_search.py](sklearn/model_selection/_search.py)
- [sklearn/model_selection/_search_successive_halving.py](sklearn/model_selection/_search_successive_halving.py)
- [sklearn/model_selection/_split.py](sklearn/model_selection/_split.py)
- [sklearn/model_selection/_validation.py](sklearn/model_selection/_validation.py)
- [sklearn/model_selection/tests/test_search.py](sklearn/model_selection/tests/test_search.py)
- [sklearn/model_selection/tests/test_split.py](sklearn/model_selection/tests/test_split.py)
- [sklearn/model_selection/tests/test_successive_halving.py](sklearn/model_selection/tests/test_successive_halving.py)
- [sklearn/model_selection/tests/test_validation.py](sklearn/model_selection/tests/test_validation.py)

</details>



## Purpose and Scope

This document covers scikit-learn's cross-validation infrastructure for evaluating model performance on held-out data. It explains the main cross-validation functions (`cross_validate`, `cross_val_score`, `cross_val_predict`), the various data splitting strategies (CV splitters), and the execution mechanisms including parallelization and error handling.

For hyperparameter search using cross-validation (GridSearchCV, RandomizedSearchCV), see [Hyperparameter Search](#5.3). For scoring metrics used in cross-validation, see [Metrics & Scoring](#5.1).

---

## Overview

Cross-validation provides a systematic way to evaluate model performance by splitting data into multiple train/test sets. The system has three main layers:

```mermaid
graph TB
    subgraph "User Interface Functions"
        cross_validate["cross_validate()<br/>Multi-metric evaluation<br/>Returns detailed results"]
        cross_val_score["cross_val_score()<br/>Single metric evaluation<br/>Returns score array"]
        cross_val_predict["cross_val_predict()<br/>Returns predictions<br/>for each test sample"]
    end
    
    subgraph "Data Splitting"
        check_cv["check_cv()<br/>CV splitter factory"]
        KFold["KFold<br/>Equal-sized folds"]
        StratifiedKFold["StratifiedKFold<br/>Preserves class distribution"]
        GroupKFold["GroupKFold<br/>Non-overlapping groups"]
        ShuffleSplit["ShuffleSplit<br/>Random permutations"]
        TimeSeriesSplit["TimeSeriesSplit<br/>Temporal ordering"]
    end
    
    subgraph "Execution Layer"
        _fit_and_score["_fit_and_score()<br/>Clone → Fit → Score<br/>Error handling"]
        Parallel["joblib.Parallel<br/>Distributed execution"]
        MetadataRouter["MetadataRouter<br/>Route params to<br/>splitter/estimator/scorer"]
    end
    
    subgraph "Scoring"
        check_scoring["check_scoring()<br/>Scorer validation"]
        MultimetricScorer["_MultimetricScorer<br/>Multiple metrics"]
        scorer_functions["Scorer functions<br/>from sklearn.metrics"]
    end
    
    cross_validate --> check_cv
    cross_val_score --> cross_validate
    cross_val_predict --> check_cv
    
    check_cv --> KFold
    check_cv --> StratifiedKFold
    check_cv --> GroupKFold
    check_cv --> ShuffleSplit
    check_cv --> TimeSeriesSplit
    
    cross_validate --> MetadataRouter
    cross_validate --> Parallel
    Parallel --> _fit_and_score
    
    cross_validate --> check_scoring
    check_scoring --> MultimetricScorer
    check_scoring --> scorer_functions
    
    _fit_and_score --> scorer_functions
```

**Sources:** [sklearn/model_selection/_validation.py:1-60](), [sklearn/model_selection/_split.py:1-58]()

---

## Core Cross-Validation Functions

### cross_validate

The primary cross-validation function that supports multiple metrics, detailed timing information, and optional estimator/indices return.

```mermaid
graph LR
    Input["User Input<br/>estimator, X, y<br/>scoring, cv, params"]
    
    Input --> validate["Parameter Validation<br/>@validate_params decorator"]
    validate --> check_cv_call["check_cv(cv, y, classifier)"]
    validate --> check_scoring_call["check_scoring(estimator, scoring)"]
    
    check_cv_call --> splitter["CV Splitter<br/>(KFold/StratifiedKFold/etc)"]
    check_scoring_call --> scorers["Scorer(s)<br/>Single or _MultimetricScorer"]
    
    splitter --> routing["Metadata Routing<br/>process_routing()"]
    scorers --> routing
    
    routing --> parallel["joblib.Parallel<br/>n_jobs, pre_dispatch"]
    
    parallel --> fit_score1["_fit_and_score(clone(est), X, y,<br/>train1, test1, scorer)"]
    parallel --> fit_score2["_fit_and_score(clone(est), X, y,<br/>train2, test2, scorer)"]
    parallel --> fit_scoreN["_fit_and_score(clone(est), X, y,<br/>trainN, testN, scorer)"]
    
    fit_score1 --> aggregate["_aggregate_score_dicts()"]
    fit_score2 --> aggregate
    fit_scoreN --> aggregate
    
    aggregate --> results["Results Dict<br/>test_score, fit_time,<br/>score_time, train_score,<br/>estimator, indices"]
```

**Key parameters:**
- `estimator`: The model to evaluate (must have `fit` method) [sklearn/model_selection/_validation.py:124-125]()
- `X`, `y`: Training data and target [sklearn/model_selection/_validation.py:127-132]()
- `scoring`: String, callable, list/tuple/dict of metrics, or None (uses estimator's default) [sklearn/model_selection/_validation.py:146-164]()
- `cv`: Integer (number of folds), CV splitter instance, or None (default 5-fold) [sklearn/model_selection/_validation.py:166-184]()
- `n_jobs`: Number of parallel jobs (None=1, -1=all processors) [sklearn/model_selection/_validation.py:186-191]()
- `params`: Dictionary of parameters to pass to fit/scorer/splitter (for metadata routing) [sklearn/model_selection/_validation.py:196-201]()
- `return_train_score`: Whether to compute scores on training sets (default False) [sklearn/model_selection/_validation.py:113]()
- `return_estimator`: Whether to return fitted estimators (default False) [sklearn/model_selection/_validation.py:114]()
- `return_indices`: Whether to return train/test indices (default False) [sklearn/model_selection/_validation.py:115]()
- `error_score`: Value to assign if fitting fails (default np.nan, or 'raise') [sklearn/model_selection/_validation.py:116]()

**Return value:** Dictionary with keys such as `test_score`, `fit_time`, and `score_time` [sklearn/model_selection/_validation.py:404-424]().

**Sources:** [sklearn/model_selection/_validation.py:75-424]()

### cross_val_score

A simplified interface that returns only test scores as an array. Internally calls `cross_validate` with a single metric.

```mermaid
graph LR
    user_call["cross_val_score(estimator, X, y,<br/>scoring='accuracy', cv=5)"]
    
    user_call --> check_scoring["check_scoring(estimator, scoring)<br/>Ensure single metric"]
    
    check_scoring --> cross_validate_call["cross_validate(estimator, X, y,<br/>scoring={'score': scorer},<br/>cv=cv, ...)"]
    
    cross_validate_call --> extract["cv_results['test_score']"]
    
    extract --> return["return array([0.95, 0.97, ...])<br/>Shape: (n_splits,)"]
```

**Sources:** [sklearn/model_selection/_validation.py:493-664]()

### cross_val_predict

Returns predictions for each sample when it was in the test set. Used for visualization and model blending, not for evaluating generalization performance.

```mermaid
graph TB
    Input["cross_val_predict(estimator, X, y,<br/>cv, method='predict')"]
    
    Input --> check_method["Check method:<br/>predict, predict_proba,<br/>predict_log_proba,<br/>decision_function"]
    
    check_method --> check_cv_split["check_cv(cv, y)"]
    
    check_cv_split --> parallel["Parallel execution<br/>over CV splits"]
    
    parallel --> fit1["Fold 1: fit(X[train])<br/>method(X[test])"]
    parallel --> fit2["Fold 2: fit(X[train])<br/>method(X[test])"]
    parallel --> fitN["Fold N: fit(X[train])<br/>method(X[test])"]
    
    fit1 --> check_consistent["Check consistent<br/>prediction dimensions"]
    fit2 --> check_consistent
    fitN --> check_consistent
    
    check_consistent --> concatenate["Concatenate predictions<br/>in original order"]
    
    concatenate --> output["Return predictions<br/>Shape: (n_samples, ...)"]
```

**Important:** `cross_val_predict` is NOT an appropriate measure of generalization error. Use `cross_val_score` or `cross_validate` for that purpose [sklearn/model_selection/_validation.py:1003-1005]().

**Sources:** [sklearn/model_selection/_validation.py:974-1126]()

---

## Cross-Validation Splitters

Splitters generate train/test indices for each fold. All inherit from `BaseCrossValidator` [sklearn/model_selection/_split.py:104]() and implement the `split(X, y, groups)` method [sklearn/model_selection/_split.py:116]().

### Splitter Hierarchy

```mermaid
graph TB
    BaseCrossValidator["BaseCrossValidator<br/>Base class<br/>split(X, y, groups)"]
    
    BaseCrossValidator --> BaseKFold["_BaseKFold<br/>n_splits, shuffle, random_state"]
    BaseCrossValidator --> LeaveOneOut["LeaveOneOut<br/>n_samples folds"]
    BaseCrossValidator --> LeavePOut["LeavePOut<br/>C(n_samples, p) folds"]
    BaseCrossValidator --> ShuffleSplit["ShuffleSplit<br/>Random permutations"]
    BaseCrossValidator --> TimeSeriesSplit["TimeSeriesSplit<br/>Temporal ordering"]
    BaseCrossValidator --> PredefinedSplit["PredefinedSplit<br/>User-defined folds"]
    
    BaseKFold --> KFold["KFold<br/>Equal-sized folds<br/>No groups support"]
    BaseKFold --> StratifiedKFold["StratifiedKFold<br/>Preserves class<br/>distribution"]
    BaseKFold --> GroupKFold["GroupKFold<br/>Non-overlapping<br/>groups"]
    BaseKFold --> StratifiedGroupKFold["StratifiedGroupKFold<br/>Stratified + grouped"]
    
    ShuffleSplit --> StratifiedShuffleSplit["StratifiedShuffleSplit<br/>Stratified random"]
    ShuffleSplit --> GroupShuffleSplit["GroupShuffleSplit<br/>Grouped random"]
```

**Sources:** [sklearn/model_selection/_split.py:105-170]()

### check_cv Function

The `check_cv` function acts as a factory that selects an appropriate splitter based on context [sklearn/model_selection/_split.py:2547]():

```mermaid
graph TB
    check_cv["check_cv(cv, y, classifier)"]
    
    check_cv --> is_none{cv is None?}
    check_cv --> is_int{cv is int?}
    check_cv --> is_splitter{cv is splitter?}
    
    is_none -->|Yes| classifier_check{classifier=True?}
    classifier_check -->|Yes| stratified_default["StratifiedKFold(5)"]
    classifier_check -->|No| kfold_default["KFold(5)"]
    
    is_int -->|Yes| classifier_check2{classifier=True?}
    classifier_check2 -->|Yes| stratified_n["StratifiedKFold(n_splits=cv)"]
    classifier_check2 -->|No| kfold_n["KFold(n_splits=cv)"]
    
    is_splitter -->|Yes| validate["Validate and<br/>return cv"]
    
    stratified_default --> return_cv["Return CV splitter"]
    kfold_default --> return_cv
    stratified_n --> return_cv
    kfold_n --> return_cv
    validate --> return_cv
```

**Sources:** [sklearn/model_selection/_split.py:2547-2680]()

---

## Execution Flow: _fit_and_score

The workhorse function that fits an estimator on a train set and evaluates it on a test set.

```mermaid
graph TB
    input["_fit_and_score(estimator, X, y,<br/>scorer, train, test,<br/>parameters, fit_params, score_params,<br/>return_train_score, error_score)"]
    
    input --> setup["Setup:<br/>- Convert train/test to device arrays<br/>- Check error_score validity<br/>- Adjust fit_params indices<br/>- Set parameters on estimator"]
    
    setup --> split["_safe_split(estimator, X, y, train)<br/>_safe_split(estimator, X, y, test, train)"]
    
    split --> fit_try["try:<br/>estimator.fit(X_train, y_train,<br/>**fit_params)"]
    
    fit_try --> fit_success{Fit succeeded?}
    
    fit_success -->|No| handle_error["Error handling:<br/>- Record traceback<br/>- Set scores to error_score<br/>- Record fit_time"]
    
    fit_success -->|Yes| score_test["_score(estimator, X_test, y_test,<br/>scorer, score_params_test)"]
    
    score_test --> check_train{return_train_score?}
    
    check_train -->|Yes| score_train["_score(estimator, X_train, y_train,<br/>scorer, score_params_train)"]
    check_train -->|No| skip_train["train_scores = None"]
    
    score_train --> build_result["Build result dict:<br/>- test_scores<br/>- train_scores (optional)<br/>- fit_time, score_time<br/>- estimator (optional)<br/>- parameters (optional)<br/>- fit_error"]
    skip_train --> build_result
    handle_error --> build_result
    
    build_result --> return["return result"]
```

**Key implementation details:**

1. **Cloning:** Each fold uses a cloned estimator to ensure independence [sklearn/model_selection/_validation.py:378]().
2. **Indexing:** `_safe_split` handles safe indexing for both dense and sparse arrays [sklearn/model_selection/_validation.py:794-795]().
3. **Timing:** Measures fit time and score time separately [sklearn/model_selection/_validation.py:821-827]().
4. **Error handling:** Can either raise errors or return `error_score` value [sklearn/model_selection/_validation.py:829-850]().

**Sources:** [sklearn/model_selection/_validation.py:667-901]()

---

## Successive Halving Cross-Validation

Scikit-learn provides experimental successive halving search classes: `HalvingGridSearchCV` and `HalvingRandomSearchCV` [sklearn/model_selection/_search_successive_halving.py:22]().

In version 1.5, these classes expose the cross-validation results of the last halving iteration in `cv_results_`, while the full history is available in `all_cv_results_` [doc/whats_new/upcoming_changes/sklearn.model_selection/34250.api.rst:1-5]().

```mermaid
graph TB
    subgraph "Successive Halving Logic"
        SH_Fit["BaseSuccessiveHalving.fit()"]
        Iteration["Iteration Loop<br/>(Halving candidates)"]
        Subsample["_SubsampleMetaSplitter<br/>Reduces data size per fold"]
        TopK["_top_k()<br/>Selects best candidates"]
    end

    SH_Fit --> Iteration
    Iteration --> Subsample
    Iteration --> TopK
    TopK --> Iteration
    Iteration --> Final["cv_results_ (Last Iteration)<br/>all_cv_results_ (Full History)"]
```

**Sources:** [sklearn/model_selection/_search_successive_halving.py:25-91](), [doc/whats_new/upcoming_changes/sklearn.model_selection/34250.api.rst:1-7]()

---

## Parallelization

Cross-validation leverages `joblib.Parallel` for efficient parallel execution [sklearn/model_selection/_validation.py:372]():

```mermaid
graph TB
    cv_folds["CV Folds:<br/>[(train1, test1),<br/> (train2, test2),<br/> ...,<br/> (trainK, testK)]"]
    
    cv_folds --> parallel["joblib.Parallel(<br/>n_jobs=n_jobs,<br/>verbose=verbose,<br/>pre_dispatch=pre_dispatch)"]
    
    parallel --> dispatch{pre_dispatch<br/>control}
    
    dispatch --> create_tasks["Create K tasks:<br/>delayed(_fit_and_score)(<br/>  clone(estimator),<br/>  X, y, scorer,<br/>  train_i, test_i, ...)"]
    
    create_tasks --> workers["Workers (processes/threads):<br/>Worker 1, Worker 2, ..., Worker N<br/>(N = n_jobs)"]
    
    workers --> execute1["Execute _fit_and_score<br/>for fold 1"]
    workers --> execute2["Execute _fit_and_score<br/>for fold 2"]
    workers --> executeK["Execute _fit_and_score<br/>for fold K"]
    
    execute1 --> collect["Collect results:<br/>List of result dicts"]
    execute2 --> collect
    executeK --> collect
    
    collect --> aggregate["_aggregate_score_dicts(results)"]
    
    aggregate --> final["Return aggregated results"]
```

**Key points:**
- Each worker gets a cloned estimator [sklearn/model_selection/_validation.py:378]().
- `pre_dispatch` controls how many tasks are queued to manage memory [sklearn/model_selection/_validation.py:202-205]().

**Sources:** [sklearn/model_selection/_validation.py:372-391]()

---

## Key Classes and Functions Reference

| Entity | Location | Purpose |
|--------|----------|---------|
| `cross_validate` | [sklearn/model_selection/_validation.py:101-424]() | Main CV function with full control |
| `cross_val_score` | [sklearn/model_selection/_validation.py:509-664]() | Simplified single-metric CV |
| `cross_val_predict` | [sklearn/model_selection/_validation.py:998+]() | Get predictions for each sample |
| `_fit_and_score` | [sklearn/model_selection/_validation.py:667-901]() | Internal fit and scoring function |
| `BaseCrossValidator` | [sklearn/model_selection/_split.py:105-170]() | Base class for all CV splitters |
| `KFold` | [sklearn/model_selection/_split.py:438-532]() | K-fold cross-validator |
| `StratifiedKFold` | [sklearn/model_selection/_split.py:834-985]() | Stratified K-fold |
| `GroupKFold` | [sklearn/model_selection/_split.py:534-686]() | Group-aware K-fold |
| `check_cv` | [sklearn/model_selection/_split.py:2547-2680]() | CV splitter factory function |
| `HalvingGridSearchCV` | [sklearn/model_selection/_search_successive_halving.py:22]() | Successive halving with grid search |

---

# Page: Hyperparameter Search

# Hyperparameter Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/modules/classification_threshold.rst](doc/modules/classification_threshold.rst)
- [doc/modules/cross_validation.rst](doc/modules/cross_validation.rst)
- [doc/modules/grid_search.rst](doc/modules/grid_search.rst)
- [doc/whats_new/upcoming_changes/sklearn.model_selection/34250.api.rst](doc/whats_new/upcoming_changes/sklearn.model_selection/34250.api.rst)
- [doc/whats_new/v1.5.rst](doc/whats_new/v1.5.rst)
- [examples/frozen/README.txt](examples/frozen/README.txt)
- [examples/model_selection/plot_cost_sensitive_learning.py](examples/model_selection/plot_cost_sensitive_learning.py)
- [examples/release_highlights/plot_release_highlights_1_6_0.py](examples/release_highlights/plot_release_highlights_1_6_0.py)
- [sklearn/model_selection/_classification_threshold.py](sklearn/model_selection/_classification_threshold.py)
- [sklearn/model_selection/_search.py](sklearn/model_selection/_search.py)
- [sklearn/model_selection/_search_successive_halving.py](sklearn/model_selection/_search_successive_halving.py)
- [sklearn/model_selection/_split.py](sklearn/model_selection/_split.py)
- [sklearn/model_selection/_validation.py](sklearn/model_selection/_validation.py)
- [sklearn/model_selection/tests/test_classification_threshold.py](sklearn/model_selection/tests/test_classification_threshold.py)
- [sklearn/model_selection/tests/test_search.py](sklearn/model_selection/tests/test_search.py)
- [sklearn/model_selection/tests/test_split.py](sklearn/model_selection/tests/test_split.py)
- [sklearn/model_selection/tests/test_successive_halving.py](sklearn/model_selection/tests/test_successive_halving.py)
- [sklearn/model_selection/tests/test_validation.py](sklearn/model_selection/tests/test_validation.py)

</details>



**Purpose**: This document describes scikit-learn's hyperparameter search system, which optimizes estimator parameters through systematic evaluation over parameter spaces using cross-validation. The primary implementations are `GridSearchCV` (exhaustive search) and `RandomizedSearchCV` (sampling-based search), alongside advanced strategies like Successive Halving.

**Scope**: Covers parameter generation (`ParameterGrid`, `ParameterSampler`), search execution, parallel evaluation, scoring, and result aggregation. For cross-validation strategies, see [Cross-Validation](#5.2). For scoring functions, see [Metrics & Scoring](#5.1).

---

## System Architecture

The hyperparameter search system consists of three main layers: parameter generation, search execution, and evaluation infrastructure.

**Search Execution Flow**

```mermaid
graph TB
    subgraph User_Interface["User Interface"]
        GridSearchCV["GridSearchCV<br/>Exhaustive grid search"]
        RandomizedSearchCV["RandomizedSearchCV<br/>Sampling-based search"]
        HalvingGridSearchCV["HalvingGridSearchCV<br/>Successive halving"]
    end
    
    subgraph Parameter_Generation["Parameter Generation"]
        ParameterGrid["ParameterGrid<br/>Cartesian product iterator"]
        ParameterSampler["ParameterSampler<br/>Distribution sampler"]
    end
    
    subgraph Search_Base["Search Base Classes"]
        BaseSearchCV["BaseSearchCV<br/>Abstract base with fit/predict"]
        BaseSuccessiveHalving["BaseSuccessiveHalving<br/>Iterative resource allocation"]
        evaluate_candidates["evaluate_candidates()<br/>Parallel evaluation callback"]
    end
    
    subgraph Execution_Layer["Execution Layer"]
        Parallel["sklearn.utils.parallel.Parallel<br/>Distributed execution"]
        _fit_and_score["_fit_and_score()<br/>Clone → Fit → Score"]
        MetadataRouter["MetadataRouter<br/>Parameter routing"]
    end
    
    subgraph CV_Layer["Cross-Validation Layer"]
        CVSplitter["CV Splitter<br/>KFold/StratifiedKFold/etc"]
        cross_validate["cross_validate()<br/>Single estimator CV"]
    end
    
    subgraph Results["Results & Selection"]
        cv_results_["cv_results_<br/>Dict with all metrics"]
        best_estimator_["best_estimator_<br/>Refitted on full data"]
        best_params_["best_params_<br/>Optimal parameters"]
    end
    
    GridSearchCV --> BaseSearchCV
    RandomizedSearchCV --> BaseSearchCV
    HalvingGridSearchCV --> BaseSuccessiveHalving
    BaseSuccessiveHalving --> BaseSearchCV
    
    GridSearchCV --> ParameterGrid
    RandomizedSearchCV --> ParameterSampler
    
    BaseSearchCV --> _run_search["_run_search()"]
    _run_search --> evaluate_candidates
    
    evaluate_candidates --> Parallel
    Parallel --> _fit_and_score
    
    _fit_and_score --> CVSplitter
    _fit_and_score --> MetadataRouter
    
    evaluate_candidates --> cv_results_
    BaseSearchCV --> best_estimator_
    BaseSearchCV --> best_params_
```

**Sources**: [sklearn/model_selection/_search.py:440-802](), [sklearn/model_selection/_search_successive_halving.py:91-153](), [sklearn/model_selection/_validation.py:101-117]()

---

## Core Components

### BaseSearchCV
`BaseSearchCV` is the abstract base class that defines the common interface and implements shared functionality for all search estimators. It inherits from `MetaEstimatorMixin` and `BaseEstimator` [sklearn/model_selection/_search.py:440-442]().

**Key Methods**:
- `fit(X, y, **params)`: Main entry point that validates inputs, runs the search strategy, and handles refitting [sklearn/model_selection/_search.py:900-1100]().
- `_run_search(evaluate_candidates)`: Abstract method implemented by subclasses to define the search strategy [sklearn/model_selection/_search.py:743-801]().
- `evaluate_candidates(candidate_params)`: A closure created within `fit` that manages the parallel execution of `_fit_and_score` across candidates and folds [sklearn/model_selection/_search.py:1001-1049]().

**Sources**: [sklearn/model_selection/_search.py:440-1100]()

### Successive Halving
Successive halving is an iterative selection process where all candidates are evaluated with a small amount of resources in the first iteration. Only a subset of candidates (the best ones) are kept for the next iteration, which is allocated more resources [sklearn/model_selection/_search_successive_halving.py:91-97]().

| Class | Resource Types | Selection Strategy |
|-------|----------------|--------------------|
| `HalvingGridSearchCV` | `n_samples`, `n_estimators`, etc. | Exhaustive grid in first iteration |
| `HalvingRandomSearchCV` | `n_samples`, `n_estimators`, etc. | Random sampling in first iteration |

**Key Parameters**:
- `factor`: The reduction factor. Only `1/factor` candidates are kept for the next iteration [sklearn/model_selection/_search_successive_halving.py:150]().
- `min_resources`: The amount of resources allocated at the first iteration [sklearn/model_selection/_search_successive_halving.py:151]().
- `resource`: The parameter name that varies across iterations (e.g., `'n_samples'`) [sklearn/model_selection/_search_successive_halving.py:149]().

**Sources**: [sklearn/model_selection/_search_successive_halving.py:91-153](), [doc/modules/grid_search.rst:37-40]()

---

## Parameter Generation

### ParameterGrid
Generates all possible parameter combinations from a grid specification. It supports dictionary inputs or lists of dictionaries [sklearn/model_selection/_search.py:114-121]().

**Implementation Details**:
- **Sorted Keys**: Dictionary keys are sorted before using `itertools.product` to ensure deterministic iteration [sklearn/model_selection/_search.py:164-165]().
- **Validation**: Ensures all values in the grid are sequences or numpy arrays [sklearn/model_selection/_search.py:136-144]().

### ParameterSampler
Samples parameter combinations from distributions or lists. If all parameters are lists, it can sample without replacement [sklearn/model_selection/_search.py:220-225]().

**Code Logic**:
- `_is_all_lists()`: Checks if the input contains only discrete lists [sklearn/model_selection/_search.py:347-354]().
- `__iter__()`: If all lists, uses `ParameterGrid` and `sample_without_replacement`. Otherwise, it loops `n_iter` times and calls `rvs()` on distributions [sklearn/model_selection/_search.py:312-345]().

**Sources**: [sklearn/model_selection/_search.py:70-354]()

---

## Execution Infrastructure

### _fit_and_score
This function evaluates a single parameter combination on a single cross-validation split. It is designed to be called in parallel by `joblib.Parallel` [sklearn/model_selection/_validation.py:667-670]().

**Data Flow in _fit_and_score**

```mermaid
graph LR
    subgraph Setup
        Clone["clone(estimator)"]
        SetParams["estimator.set_params()"]
    end
    
    subgraph Train
        Fit["estimator.fit(X_train, y_train)"]
        FitTime["Record fit_time"]
    end
    
    subgraph Score
        _score["_score(estimator, X_test, y_test)"]
        ScoreTime["Record score_time"]
    end
    
    Clone --> SetParams
    SetParams --> Fit
    Fit --> FitTime
    FitTime --> _score
    _score --> ScoreTime
```

**Implementation Highlights**:
- **Cloning**: The estimator is cloned before setting parameters to avoid side effects in parallel jobs [sklearn/model_selection/_validation.py:816]().
- **Timing**: Uses `time.time()` to measure execution duration for both fitting and scoring [sklearn/model_selection/_validation.py:854-858]().
- **Error Handling**: If `error_score` is not `'raise'`, it catches `FitFailedWarning` and assigns the `error_score` to the result [sklearn/model_selection/_validation.py:835-850]().

**Sources**: [sklearn/model_selection/_validation.py:667-902]()

---

## Result Structures

### cv_results_
A dictionary mapping string keys to numpy arrays or masked arrays. It provides a tabular view of the search results [sklearn/model_selection/_search.py:1050-1055]().

| Key Pattern | Description |
|-------------|-------------|
| `split[I]_test_score` | Score on the test set of the I-th fold |
| `mean_test_score` | Average score across all folds |
| `std_test_score` | Standard deviation across folds |
| `rank_test_score` | Rank of the candidate (1 is best) |
| `param_[NAME]` | Value of parameter NAME for each candidate |

**Aggregation Logic**:
1. Results from `Parallel` are gathered as a list of dicts.
2. `_aggregate_score_dicts` converts this into a dict of lists [sklearn/model_selection/_validation.py:1180-1220]().
3. `_normalize_score_results` handles multi-metric formatting [sklearn/model_selection/_validation.py:1223-1240]().

**Sources**: [sklearn/model_selection/_search.py:1050-1150](), [sklearn/model_selection/_validation.py:1180-1240]()

### Refit Logic
If `refit=True`, the estimator is retrained on the entire dataset using the best parameters found during cross-validation [sklearn/model_selection/_search.py:1100-1105]().

- **Best Index**: Determined by `_select_best_index` based on `mean_test_score` [sklearn/model_selection/_search.py:824-850]().
- **Refit Callable**: Users can provide a function `refit(cv_results_)` that returns the index of the candidate to refit [sklearn/model_selection/_search.py:840-841]().

**Sources**: [sklearn/model_selection/_search.py:824-850](), [sklearn/model_selection/_search.py:1100-1120]()

---

## Performance Strategies

### Parallelism
Search estimators use `joblib` for parallel execution over (candidate, fold) pairs. The `n_jobs` parameter controls the number of workers [sklearn/model_selection/_search.py:950-955]().

### Pre-dispatch
The `pre_dispatch` parameter limits the number of tasks sent to workers at once. This prevents memory issues when the data is large, as it avoids cloning the dataset too many times in the parent process [sklearn/model_selection/_search.py:960-980]().

### Metadata Routing
The system supports routing metadata (like `groups` or `sample_weight`) to the `fit`, `split`, and `score` methods using the `MetadataRouter` [sklearn/model_selection/_search.py:900-1000]().

**Sources**: [sklearn/model_selection/_search.py:900-1000](), [sklearn/utils/metadata_routing.py:1-100]()

---

# Page: Pairwise Metrics and Distance Computation

# Pairwise Metrics and Distance Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/whats_new/v0.13.rst](doc/whats_new/v0.13.rst)
- [doc/whats_new/v0.14.rst](doc/whats_new/v0.14.rst)
- [doc/whats_new/v0.18.rst](doc/whats_new/v0.18.rst)
- [doc/whats_new/v0.20.rst](doc/whats_new/v0.20.rst)
- [doc/whats_new/v0.21.rst](doc/whats_new/v0.21.rst)
- [sklearn/metrics/_dist_metrics.pxd.tp](sklearn/metrics/_dist_metrics.pxd.tp)
- [sklearn/metrics/_dist_metrics.pyx.tp](sklearn/metrics/_dist_metrics.pyx.tp)
- [sklearn/metrics/_pairwise_distances_reduction/__init__.py](sklearn/metrics/_pairwise_distances_reduction/__init__.py)
- [sklearn/metrics/_pairwise_distances_reduction/_argkmin.pxd.tp](sklearn/metrics/_pairwise_distances_reduction/_argkmin.pxd.tp)
- [sklearn/metrics/_pairwise_distances_reduction/_argkmin.pyx.tp](sklearn/metrics/_pairwise_distances_reduction/_argkmin.pyx.tp)
- [sklearn/metrics/_pairwise_distances_reduction/_argkmin_classmode.pyx.tp](sklearn/metrics/_pairwise_distances_reduction/_argkmin_classmode.pyx.tp)
- [sklearn/metrics/_pairwise_distances_reduction/_base.pxd.tp](sklearn/metrics/_pairwise_distances_reduction/_base.pxd.tp)
- [sklearn/metrics/_pairwise_distances_reduction/_base.pyx.tp](sklearn/metrics/_pairwise_distances_reduction/_base.pyx.tp)
- [sklearn/metrics/_pairwise_distances_reduction/_classmode.pxd](sklearn/metrics/_pairwise_distances_reduction/_classmode.pxd)
- [sklearn/metrics/_pairwise_distances_reduction/_datasets_pair.pxd.tp](sklearn/metrics/_pairwise_distances_reduction/_datasets_pair.pxd.tp)
- [sklearn/metrics/_pairwise_distances_reduction/_datasets_pair.pyx.tp](sklearn/metrics/_pairwise_distances_reduction/_datasets_pair.pyx.tp)
- [sklearn/metrics/_pairwise_distances_reduction/_dispatcher.py](sklearn/metrics/_pairwise_distances_reduction/_dispatcher.py)
- [sklearn/metrics/_pairwise_distances_reduction/_middle_term_computer.pxd.tp](sklearn/metrics/_pairwise_distances_reduction/_middle_term_computer.pxd.tp)
- [sklearn/metrics/_pairwise_distances_reduction/_middle_term_computer.pyx.tp](sklearn/metrics/_pairwise_distances_reduction/_middle_term_computer.pyx.tp)
- [sklearn/metrics/_pairwise_distances_reduction/_radius_neighbors.pxd.tp](sklearn/metrics/_pairwise_distances_reduction/_radius_neighbors.pxd.tp)
- [sklearn/metrics/_pairwise_distances_reduction/_radius_neighbors.pyx.tp](sklearn/metrics/_pairwise_distances_reduction/_radius_neighbors.pyx.tp)
- [sklearn/metrics/pairwise.py](sklearn/metrics/pairwise.py)
- [sklearn/metrics/tests/test_dist_metrics.py](sklearn/metrics/tests/test_dist_metrics.py)
- [sklearn/metrics/tests/test_pairwise.py](sklearn/metrics/tests/test_pairwise.py)
- [sklearn/metrics/tests/test_pairwise_distances_reduction.py](sklearn/metrics/tests/test_pairwise_distances_reduction.py)

</details>



This page documents the architecture and implementation of pairwise distance and kernel computations in scikit-learn. The system is designed to provide high-performance implementations of common metrics (Euclidean, Manhattan, Cosine) while supporting both dense and sparse data formats across multiple precision levels (`float32` and `float64`).

## Core Entry Points

The primary user-facing functions are `pairwise_distances` and `pairwise_kernels`. These act as dispatchers that select the most efficient implementation based on the input data type and the requested metric.

- **`pairwise_distances`**: Computes the distance matrix between row vectors of $X$ and $Y$. If $Y$ is not provided, it computes distances between rows of $X$ [sklearn/metrics/pairwise.py:1803-1808]().
- **`pairwise_kernels`**: Computes the kernel (affinity) matrix between $X$ and $Y$. It supports various kernels like RBF, polynomial, and sigmoid [sklearn/metrics/pairwise.py:2287-2292]().

### Input Validation
All pairwise functions rely on `check_pairwise_arrays` to ensure input consistency. This utility ensures that $X$ and $Y$ have the same number of features and handles the logic for setting $Y=X$ if $Y$ is `None` [sklearn/metrics/pairwise.py:85-108]().

### Data Flow for Pairwise Computations

The following diagram illustrates how a call to `pairwise_distances` is dispatched through the system.

**Pairwise Distance Dispatch Flow**
```mermaid
graph TD
    subgraph "Public API"
        PD["pairwise_distances(X, Y, metric)"]
    end

    subgraph "Validation & Dispatch"
        CPA["check_pairwise_arrays"]
        MET["Metric Dispatcher"]
    end

    subgraph "Implementations"
        DM["DistanceMetric Class"]
        ED["euclidean_distances"]
        CD["cosine_distances"]
        GEN["Generic scipy/custom metric"]
    end

    PD --> CPA
    CPA --> MET
    MET -- "metric='euclidean'" --> ED
    MET -- "metric='cosine'" --> CD
    MET -- "other string/class" --> DM
    MET -- "callable" --> GEN
```
Sources: [sklearn/metrics/pairwise.py:1803-1950](), [sklearn/metrics/pairwise.py:85-168]()

---

## DistanceMetric Classes

The `DistanceMetric` class hierarchy provides a uniform Cython interface for fast distance computations. It supports a wide range of metrics categorized by the type of vector space (real-valued, integer, boolean, or user-defined) [sklearn/metrics/_dist_metrics.pyx.tp:76-140]().

### Hierarchy and Precision
The system uses template-generated Cython code to support both `float64` and `float32`.
- `DistanceMetric64`: Base class for 64-bit float computations [sklearn/metrics/_dist_metrics.pxd.tp:62-113]().
- `DistanceMetric32`: Base class for 32-bit float computations [sklearn/metrics/_dist_metrics.pxd.tp:62-113]().

### Key Methods
- `pairwise(X, Y)`: Computes the full distance matrix [sklearn/metrics/_dist_metrics.pyx.tp:96]().
- `dist(x1, x2, size)`: Computes the distance between two pointers to vectors [sklearn/metrics/_dist_metrics.pxd.tp:74-79]().
- `rdist(x1, x2, size)`: Computes the "reduced distance" (e.g., squared Euclidean) which is computationally cheaper for comparisons [sklearn/metrics/_dist_metrics.pxd.tp:81-86]().

Sources: [sklearn/metrics/_dist_metrics.pyx.tp:76-165](), [sklearn/metrics/_dist_metrics.pxd.tp:19-152]()

---

## Pairwise Distances Reduction Engine

For algorithms like K-Nearest Neighbors or Radius Neighbors, computing the full $N \times M$ distance matrix is often unnecessary and memory-intensive. The "Reduction Engine" computes distances in chunks and reduces them on-the-fly (e.g., keeping only the top $k$ smallest values).

### Architecture of the Reduction Engine

The engine is built around the `BaseDistancesReductionDispatcher`, which handles parallelization strategies and chunking.

**Reduction Engine Code Entity Map**
```mermaid
graph LR
    subgraph "Python Dispatchers"
        ArgKmin["ArgKmin (Dispatcher)"]
        RN["RadiusNeighbors (Dispatcher)"]
    end

    subgraph "Cython Backends (float64/float32)"
        AK64["ArgKmin64"]
        AK32["ArgKmin32"]
        RN64["RadiusNeighbors64"]
        RN32["RadiusNeighbors32"]
    end

    subgraph "Optimized Middle Term"
        MTC["MiddleTermComputer"]
        DDM["DenseDenseMiddleTermComputer"]
        SSM["SparseSparseMiddleTermComputer"]
    end

    ArgKmin --> AK64 & AK32
    RN --> RN64 & RN32
    AK64 & AK32 -- "Euclidean optimization" --> MTC
    MTC --> DDM & SSM
```
Sources: [sklearn/metrics/_pairwise_distances_reduction/_dispatcher.py:58-170](), [sklearn/metrics/_pairwise_distances_reduction/_argkmin.pyx.tp:31-101](), [sklearn/metrics/_pairwise_distances_reduction/_middle_term_computer.pyx.tp:97-198]()

### Specialized Euclidean Optimization
For Euclidean distances, the engine uses the decomposition:
$\|x - y\|^2 = \|x\|^2 - 2x \cdot y^T + \|y\|^2$

The `MiddleTermComputer` class specializes the computation of the $-2x \cdot y^T$ term using BLAS `GEMM` for dense data, which provides significant speedups over the generic row-by-row distance computation [sklearn/metrics/_pairwise_distances_reduction/_middle_term_computer.pyx.tp:97-113]().

### Parallelization Strategies
The engine supports two parallelization strategies defined in `BaseDistancesReduction`:
1. `parallel_on_X`: Parallelizes over the rows of the query matrix $X$. This is the default when $X$ has enough samples to saturate threads [sklearn/metrics/_pairwise_distances_reduction/_base.pyx.tp:187-193]().
2. `parallel_on_Y`: Parallelizes over the rows of the database matrix $Y$. This involves thread-local reduction (e.g., local heaps) and a final merge step [sklearn/metrics/_pairwise_distances_reduction/_base.pyx.tp:195-200]().

### Summary of Key Reduction Classes

| Class | Purpose | Key File |
| :--- | :--- | :--- |
| `ArgKmin` | Computes the $k$ smallest distances and their indices. | [sklearn/metrics/_pairwise_distances_reduction/_argkmin.pyx.tp:31]() |
| `RadiusNeighbors` | Computes all neighbors within a given radius. | [sklearn/metrics/_pairwise_distances_reduction/_radius_neighbors.pyx.tp:52]() |
| `DatasetsPair` | Abstraction for pairs of datasets (Dense/Dense, Sparse/Sparse, etc.). | [sklearn/metrics/_pairwise_distances_reduction/_datasets_pair.pyx.tp:22]() |
| `MiddleTermComputer` | Optimized Euclidean distance middle-term calculation. | [sklearn/metrics/_pairwise_distances_reduction/_middle_term_computer.pyx.tp:97]() |

Sources: [sklearn/metrics/_pairwise_distances_reduction/_dispatcher.py:170-213](), [sklearn/metrics/_pairwise_distances_reduction/_base.pyx.tp:123-205](), [sklearn/metrics/_pairwise_distances_reduction/_argkmin.pyx.tp:31-101]()

---

# Page: Model Inspection

# Model Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/images/permuted_non_predictive_feature.png](doc/images/permuted_non_predictive_feature.png)
- [doc/images/permuted_predictive_feature.png](doc/images/permuted_predictive_feature.png)
- [doc/modules/partial_dependence.rst](doc/modules/partial_dependence.rst)
- [doc/modules/permutation_importance.rst](doc/modules/permutation_importance.rst)
- [doc/whats_new/upcoming_changes/array-api/33906.feature.rst](doc/whats_new/upcoming_changes/array-api/33906.feature.rst)
- [examples/classification/plot_classification_probability.py](examples/classification/plot_classification_probability.py)
- [examples/ensemble/plot_forest_importances.py](examples/ensemble/plot_forest_importances.py)
- [examples/ensemble/plot_gradient_boosting_regression.py](examples/ensemble/plot_gradient_boosting_regression.py)
- [examples/ensemble/plot_monotonic_constraints.py](examples/ensemble/plot_monotonic_constraints.py)
- [examples/inspection/plot_partial_dependence.py](examples/inspection/plot_partial_dependence.py)
- [examples/inspection/plot_permutation_importance.py](examples/inspection/plot_permutation_importance.py)
- [examples/inspection/plot_permutation_importance_multicollinear.py](examples/inspection/plot_permutation_importance_multicollinear.py)
- [examples/release_highlights/plot_release_highlights_0_22_0.py](examples/release_highlights/plot_release_highlights_0_22_0.py)
- [examples/release_highlights/plot_release_highlights_0_23_0.py](examples/release_highlights/plot_release_highlights_0_23_0.py)
- [examples/release_highlights/plot_release_highlights_0_24_0.py](examples/release_highlights/plot_release_highlights_0_24_0.py)
- [examples/release_highlights/plot_release_highlights_1_2_0.py](examples/release_highlights/plot_release_highlights_1_2_0.py)
- [sklearn/ensemble/_hist_gradient_boosting/tests/test_monotonic_constraints.py](sklearn/ensemble/_hist_gradient_boosting/tests/test_monotonic_constraints.py)
- [sklearn/inspection/_partial_dependence.py](sklearn/inspection/_partial_dependence.py)
- [sklearn/inspection/_permutation_importance.py](sklearn/inspection/_permutation_importance.py)
- [sklearn/inspection/_plot/decision_boundary.py](sklearn/inspection/_plot/decision_boundary.py)
- [sklearn/inspection/_plot/partial_dependence.py](sklearn/inspection/_plot/partial_dependence.py)
- [sklearn/inspection/_plot/tests/test_boundary_decision_display.py](sklearn/inspection/_plot/tests/test_boundary_decision_display.py)
- [sklearn/inspection/_plot/tests/test_plot_partial_dependence.py](sklearn/inspection/_plot/tests/test_plot_partial_dependence.py)
- [sklearn/inspection/tests/test_partial_dependence.py](sklearn/inspection/tests/test_partial_dependence.py)
- [sklearn/inspection/tests/test_pd_utils.py](sklearn/inspection/tests/test_pd_utils.py)
- [sklearn/inspection/tests/test_permutation_importance.py](sklearn/inspection/tests/test_permutation_importance.py)
- [sklearn/utils/_indexing.py](sklearn/utils/_indexing.py)
- [sklearn/utils/_optional_dependencies.py](sklearn/utils/_optional_dependencies.py)
- [sklearn/utils/_response.py](sklearn/utils/_response.py)
- [sklearn/utils/tests/test_indexing.py](sklearn/utils/tests/test_indexing.py)
- [sklearn/utils/tests/test_response.py](sklearn/utils/tests/test_response.py)

</details>



The `sklearn.inspection` module provides tools to help understand and interpret the behavior of fitted estimators. These tools include Partial Dependence Plots (PDP), Individual Conditional Expectation (ICE) curves, Permutation Feature Importance, and Decision Boundary visualizations.

## Partial Dependence and ICE Plots

Partial dependence plots (PDP) show the marginal effect of one or two features on the predicted outcome of a machine learning model. Individual Conditional Expectation (ICE) plots visualize the dependence of the prediction on a feature for each sample separately.

### Core Implementation
The primary functional entry point is `partial_dependence` defined in `sklearn/inspection/_partial_dependence.py`. It supports two main methods for calculation:
1.  **Brute Force (`method='brute'`)**: Computes the average prediction by replacing feature values in the dataset with values from a grid and averaging the results [sklearn/inspection/_partial_dependence.py:321-331]().
2.  **Recursion (`method='recursion'`)**: An optimized approach for tree-based models (e.g., `GradientBoostingClassifier`, `RandomForestRegressor`) that traverses the tree structure without creating a new dataset [sklearn/inspection/_partial_dependence.py:163-174]().

### Data Flow for Partial Dependence
The following diagram illustrates how data flows from a fitted estimator and input data into the partial dependence calculation and subsequent visualization.

**Partial Dependence Calculation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputData["Input Features (X)"]
        TargetFeat["Features of Interest"]
        Interpret["Interpretation (PDP/ICE)"]
    end

    subgraph "Code Entity Space (sklearn.inspection)"
        X_val["X (array-like)"] --> GridGen["_grid_from_X()"]
        GridGen --> Grid["grid_values"]
        
        subgraph "Computation Engines"
            Brute["_partial_dependence_brute()"]
            Recur["_partial_dependence_recursion()"]
        end
        
        Grid --> Brute
        Grid --> Recur
        
        Estimator["fitted_estimator"] --> Brute
        Estimator --> Recur
        
        Brute --> Bunch["Bunch (average, individual)"]
        Recur --> Bunch
        
        Bunch --> Display["PartialDependenceDisplay"]
        Display --> Matplotlib["matplotlib.Axes"]
    end

    TargetFeat --> GridGen
    InputData --> X_val
    Bunch --> Interpret
```
Sources: [sklearn/inspection/_partial_dependence.py:43-87](), [sklearn/inspection/_partial_dependence.py:321-331](), [sklearn/inspection/_plot/partial_dependence.py:22-124]()

### Grid Generation
The grid used for evaluation is generated by `_grid_from_X`. It uses percentiles (defaulting to 5th and 95th) or unique values for categorical features to determine the range of evaluation [sklearn/inspection/_partial_dependence.py:43-160]().

## Permutation Importance

Permutation importance is a model-agnostic method to evaluate feature importance by measuring the decrease in a model score when a single feature value is randomly shuffled [sklearn/inspection/_permutation_importance.py:150-159]().

### Algorithm Logic
1.  Calculate a baseline score (using a `scorer`) on the provided dataset `X` and `y` [sklearn/inspection/_permutation_importance.py:236-242]().
2.  For each feature:
    -   Permute the feature column `n_repeats` times.
    -   Calculate the score on the permuted data [sklearn/inspection/_permutation_importance.py:67-75]().
    -   Importance is defined as `baseline_score - permuted_score` [sklearn/inspection/_permutation_importance.py:106-111]().

### Implementation Details
-   **Parallelism**: Uses `joblib` via `Parallel` and `delayed` to compute importances for different features concurrently [sklearn/inspection/_permutation_importance.py:244-257]().
-   **Memory Efficiency**: To handle large datasets, `max_samples` can be used to compute importance on a subset of the data [sklearn/inspection/_permutation_importance.py:51-57]().

**Permutation Importance Process**
```mermaid
sequenceDiagram
    participant User
    participant PI as permutation_importance()
    participant Calc as _calculate_permutation_scores()
    participant Scorer as sklearn.metrics.check_scoring

    User->>PI: estimator, X, y, scoring
    PI->>Scorer: Get baseline score
    loop For each feature in X
        PI->>Calc: Dispatch to Parallel workers
        loop n_repeats
            Calc->>Calc: X.copy() and shuffle(column_i)
            Calc->>Scorer: Compute permuted score
        end
        Calc-->>PI: Return array of scores
    end
    PI->>PI: _create_importances_bunch()
    PI-->>User: Bunch(importances_mean, importances_std)
```
Sources: [sklearn/inspection/_permutation_importance.py:31-82](), [sklearn/inspection/_permutation_importance.py:138-202]()

## Decision Boundary Display

`DecisionBoundaryDisplay` provides a way to visualize the decision boundaries of classifiers, regressors, or clusterers in a 2D projected space.

### Key Classes and Functions
-   `DecisionBoundaryDisplay`: The main class that stores the grid and response values [sklearn/inspection/_plot/decision_boundary.py:151-205]().
-   `from_estimator`: A class method that handles the logic of creating a grid (via `np.meshgrid`), calling the estimator's prediction method, and plotting the results [sklearn/inspection/_plot/decision_boundary.py:270-340]().

### Response Methods
The utility `_check_boundary_response_method` determines which estimator method to call (e.g., `predict`, `predict_proba`, or `decision_function`). For regressors, it defaults to `predict`, while for classifiers, it attempts to use `decision_function` or `predict_proba` before falling back to `predict` [sklearn/inspection/_plot/decision_boundary.py:26-57]().

**Boundary Visualization Logic**
```mermaid
graph LR
    subgraph "Input Space"
        X_2d["X (2 features)"]
        Est["Fitted Estimator"]
    end

    subgraph "Grid Generation"
        Mesh["np.meshgrid(xx0, xx1)"]
    end

    subgraph "Response Extraction"
        RespUtil["_get_response_values()"]
        Pred["predict / predict_proba"]
    end

    subgraph "Plotting"
        Contour["ax.contourf() / ax.pcolormesh()"]
    end

    X_2d --> Mesh
    Mesh --> RespUtil
    Est --> RespUtil
    RespUtil --> Pred
    Pred --> Contour
```
Sources: [sklearn/inspection/_plot/decision_boundary.py:270-350](), [sklearn/utils/_response.py:119-125]()

## Summary of Inspection Tools

| Tool | Implementation | Use Case |
| :--- | :--- | :--- |
| **Partial Dependence** | `partial_dependence` | Visualizing global feature effects (average). |
| **ICE Plots** | `PartialDependenceDisplay(kind='individual')` | Visualizing local feature effects (per-sample). |
| **Permutation Importance** | `permutation_importance` | Model-agnostic feature ranking. |
| **Decision Boundary** | `DecisionBoundaryDisplay` | 2D visualization of model predictions. |

Sources: [sklearn/inspection/_partial_dependence.py:39](), [sklearn/inspection/_permutation_importance.py:138](), [sklearn/inspection/_plot/decision_boundary.py:151](), [sklearn/inspection/_plot/partial_dependence.py:22]()

---

# Page: Utility Subsystems

# Utility Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sklearn/naive_bayes.py](sklearn/naive_bayes.py)
- [sklearn/preprocessing/_data.py](sklearn/preprocessing/_data.py)
- [sklearn/preprocessing/_label.py](sklearn/preprocessing/_label.py)
- [sklearn/preprocessing/tests/test_data.py](sklearn/preprocessing/tests/test_data.py)
- [sklearn/preprocessing/tests/test_label.py](sklearn/preprocessing/tests/test_label.py)
- [sklearn/tests/test_naive_bayes.py](sklearn/tests/test_naive_bayes.py)
- [sklearn/utils/_encode.py](sklearn/utils/_encode.py)
- [sklearn/utils/class_weight.py](sklearn/utils/class_weight.py)
- [sklearn/utils/extmath.py](sklearn/utils/extmath.py)
- [sklearn/utils/fixes.py](sklearn/utils/fixes.py)
- [sklearn/utils/multiclass.py](sklearn/utils/multiclass.py)
- [sklearn/utils/tests/test_class_weight.py](sklearn/utils/tests/test_class_weight.py)
- [sklearn/utils/tests/test_extmath.py](sklearn/utils/tests/test_extmath.py)
- [sklearn/utils/tests/test_fixes.py](sklearn/utils/tests/test_fixes.py)
- [sklearn/utils/tests/test_multiclass.py](sklearn/utils/tests/test_multiclass.py)

</details>



## Purpose and Scope

Utility subsystems in scikit-learn provide the foundational mathematical, encoding, and testing infrastructure that supports the entire library. Unlike the high-level estimator API, these subsystems consist of low-level functions and classes designed for numerical stability, high performance, and consistent internal behavior across different data types (dense, sparse, and Array API compliant).

**Scope Coverage:**
- **Mathematical Utilities**: Optimized linear algebra, incremental statistics, and numerical stability helpers.
- **Encoding Utilities**: Low-level categorical data handling and unique value identification.
- **Testing Utilities**: Infrastructure for verifying estimator contract compliance and numerical correctness.

**Related Pages:**
- For high-level data transformation, see [Data Preprocessing & Scaling](#3.1).
- For the validation system used by these utilities, see [Data Validation System](#2.2).
- For advanced metadata handling, see [Metadata Routing](#8.1).

---

## Subsystem Architecture

The utility subsystems bridge the gap between raw numerical libraries (NumPy, SciPy) and the scikit-learn Estimator API.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Math["Mathematical Operations"]
        Encode["Data Encoding"]
        Test["Quality Assurance"]
    end

    subgraph "Code Entity Space"
        Math --> ExtMath["sklearn.utils.extmath"]
        Math --> SparseFuncs["sklearn.utils.sparsefuncs"]
        Encode --> Encoders["sklearn.utils._encode"]
        Encode --> LabelProc["sklearn.preprocessing._label"]
        Test --> Testing["sklearn.utils._testing"]
        Test --> Fixes["sklearn.utils.fixes"]
    end

    subgraph "Key Code Entities"
        ExtMath --> SD["safe_sparse_dot"]
        ExtMath --> RN["row_norms"]
        Encoders --> EU["_unique"]
        Encoders --> EC["_encode"]
        Testing --> AA["assert_allclose"]
        Fixes["sklearn.utils.fixes"] --> CSR["CSR_CONTAINERS"]
    end
```
Sources: [sklearn/utils/extmath.py:1-30](), [sklearn/utils/_encode.py:1-20](), [sklearn/utils/fixes.py:1-40]()

---

## Mathematical Utilities

The `extmath` and `sparsefuncs` modules provide optimized mathematical routines. These are essential for handling the "scipy-sparse vs dense" duality and ensuring numerical stability in algorithms like Naive Bayes or PCA.

### Core Mathematical Routines

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `safe_sparse_dot` | Dot product for any matrix mix | Handles sparse @ sparse, sparse @ dense, and N-D arrays [sklearn/utils/extmath.py:166-230]() |
| `row_norms` | Row-wise Euclidean norms | Supports sparse CSR/CSC and avoids large temporaries [sklearn/utils/extmath.py:60-95]() |
| `_incremental_mean_and_var` | Online statistics update | Implements Chan, Golub, and LeVeque algorithm for stability [sklearn/preprocessing/_data.py:83-98]() |
| `_handle_zeros_in_scale` | Numerical safety | Sets near-zero scales to 1.0 to prevent division by zero [sklearn/preprocessing/_data.py:101-133]() |

**Mathematical Dispatch Flow:**

```mermaid
graph LR
    A["Input Array (X, Y)"] --> B{"Is Sparse?"}
    B -- "Yes" --> C["sparse_matmul_to_dense() or @"]
    B -- "No" --> D["xp.tensordot() or @"]
    C --> E["Result"]
    D --> E
    E --> F{"Array API?"}
    F -- "Yes" --> G["Namespace-aware result"]
    F -- "No" --> H["NumPy/SciPy result"]
```
Sources: [sklearn/utils/extmath.py:166-230](), [sklearn/preprocessing/_data.py:101-133]()

For details on numerical stability and optimized linear algebra, see [Mathematical Utilities](#6.1).

---

## Encoding and Label Utilities

Categorical data requires specialized handling to identify unique classes and map them to integers. This logic is centralized in `_encode.py` and leveraged by `LabelEncoder` and `OneHotEncoder`.

### Low-Level Encoding Entities

- `_unique(values)`: A high-performance alternative to `np.unique` that handles object-dtype arrays and missing values consistently [sklearn/utils/_encode.py:1-50]().
- `_encode(values, uniques)`: Maps values to their integer indices based on a pre-computed set of unique values [sklearn/preprocessing/_label.py:123-143]().
- `LabelEncoder`: A transformer for encoding target labels ($y$) into normalized integer indices [sklearn/preprocessing/_label.py:39-87]().

Sources: [sklearn/utils/_encode.py:1-50](), [sklearn/preprocessing/_label.py:39-143]()

For details on categorical handling and missing value encoding, see [Encoding Utilities](#6.2).

---

## Testing and Compatibility Infrastructure

Scikit-learn maintains a rigorous testing subsystem to ensure cross-platform compatibility and API consistency.

### Compatibility Layer (`fixes.py`)
This module provides backports and wrappers for different versions of NumPy and SciPy. For example, it defines `CSR_CONTAINERS` to handle both `scipy.sparse.csr_matrix` and the newer `scipy.sparse.csr_array` [sklearn/utils/fixes.py:30-36]().

### Testing Helpers (`_testing.py`)
Commonly used assertions and decorators:
- `assert_allclose`: A robust version of NumPy's `assert_allclose` that supports sparse matrices [sklearn/utils/_testing.py:1-100]().
- `ignore_warnings`: A decorator to suppress specific warnings during test execution [sklearn/utils/_testing.py:101-150]().
- `_convert_container`: Utility to transform data between formats (list, ndarray, sparse, pandas) for comprehensive test coverage [sklearn/preprocessing/tests/test_data.py:49-59]().

```mermaid
graph TB
    subgraph "Testing Flow"
        TC["_convert_container"] --> EA["Estimator.fit(X)"]
        EA --> AC["assert_allclose(X_orig, X_inv)"]
        AC --> IW["ignore_warnings(category=UserWarning)"]
    end
```
Sources: [sklearn/utils/fixes.py:30-80](), [sklearn/preprocessing/tests/test_data.py:49-59]()

For details on the testing infrastructure and common check patterns, see [Testing Utilities](#6.3).

---

## Integration in Estimators

Utility subsystems are rarely called by users but are ubiquitous in the internal implementation of estimators.

**Example: Gaussian Naive Bayes (`GaussianNB`)**
1. Uses `_check_sample_weight` from `validation.py` to process weights [sklearn/naive_bayes.py:33-37]().
2. Uses `_update_mean_variance` (internally calling incremental math) for `partial_fit` [sklearn/naive_bayes.py:162-208]().
3. Uses `safe_sparse_dot` for efficient likelihood computation [sklearn/naive_bayes.py:29]().

Sources: [sklearn/naive_bayes.py:29-208](), [sklearn/preprocessing/_data.py:83-98]()

---

# Page: Mathematical Utilities

# Mathematical Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/whats_new/upcoming_changes/array-api/34412.enhancement.rst](doc/whats_new/upcoming_changes/array-api/34412.enhancement.rst)
- [doc/whats_new/upcoming_changes/sklearn.linear_model/34412.fix.rst](doc/whats_new/upcoming_changes/sklearn.linear_model/34412.fix.rst)
- [sklearn/preprocessing/_data.py](sklearn/preprocessing/_data.py)
- [sklearn/preprocessing/tests/test_data.py](sklearn/preprocessing/tests/test_data.py)
- [sklearn/utils/extmath.py](sklearn/utils/extmath.py)
- [sklearn/utils/fixes.py](sklearn/utils/fixes.py)
- [sklearn/utils/optimize.py](sklearn/utils/optimize.py)
- [sklearn/utils/tests/test_extmath.py](sklearn/utils/tests/test_extmath.py)
- [sklearn/utils/tests/test_fixes.py](sklearn/utils/tests/test_fixes.py)
- [sklearn/utils/tests/test_optimize.py](sklearn/utils/tests/test_optimize.py)

</details>



## Purpose and Scope

The Mathematical Utilities module (`sklearn.utils.extmath`) provides numerically stable, efficient implementations of common mathematical operations needed throughout scikit-learn. These utilities handle sparse matrices, ensure numerical precision, and support the Array API specification. The module focuses on operations that require careful numerical handling, particularly for large-scale or ill-conditioned problems.

For data validation utilities, see [Data Validation System](). For encoding-specific utilities, see [Encoding Utilities](). For array API abstraction details, see [Array API Support]().

---

## Architecture Overview

The mathematical utilities are organized into functional groups that serve different stages of the machine learning pipeline, from preprocessing to model optimization.

Title: extmath Module Organization and Data Flow
```mermaid
graph TB
    subgraph "sklearn.utils.extmath Module"
        CoreOps["Core Operations<br/>squared_norm, row_norms<br/>safe_sparse_dot, density"]
        RandomLA["Randomized Linear Algebra<br/>randomized_svd<br/>randomized_range_finder<br/>_randomized_eigsh"]
        IncrStats["Incremental Statistics<br/>_incremental_mean_and_var<br/>_safe_accumulator_op"]
        Utilities["Utility Functions<br/>svd_flip, softmax<br/>cartesian, weighted_mode<br/>_deterministic_vector_sign_flip"]
        NumStability["Numerical Stability<br/>_handle_zeros_in_scale<br/>_is_constant_feature<br/>fast_logdet"]
    end
    
    subgraph "Consumers"
        Scalers["Scalers<br/>StandardScaler<br/>MinMaxScaler<br/>RobustScaler"]
        Decomposition["Decomposition<br/>PCA, TruncatedSVD<br/>NMF, FastICA"]
        LinearModels["Linear Models<br/>Ridge, Lasso<br/>LogisticRegression"]
        Clustering["Clustering<br/>KMeans, DBSCAN<br/>SpectralClustering"]
    end
    
    subgraph "Array API Support"
        ArrayAPI["get_namespace<br/>get_namespace_and_device<br/>_max_precision_float_dtype"]
    end
    
    CoreOps --> Scalers
    CoreOps --> Clustering
    RandomLA --> Decomposition
    IncrStats --> Scalers
    IncrStats --> Clustering
    NumStability --> Scalers
    Utilities --> Decomposition
    
    ArrayAPI --> CoreOps
    ArrayAPI --> RandomLA
    ArrayAPI --> IncrStats
```

**Sources:** [sklearn/utils/extmath.py:1-48](), [sklearn/preprocessing/_data.py:81-135]()

---

## Core Mathematical Operations

### Norm Calculations

The module provides efficient norm computations that handle both dense and sparse matrices without creating large intermediate arrays.

#### row_norms Function
[sklearn/utils/extmath.py:60-96]()

Title: row_norms Execution Logic
```mermaid
graph LR
    Input["Input X<br/>dense or sparse"]
    CheckSparse{"sparse.issparse(X)?"}
    SparsePath["X.tocsr()<br/>csr_row_norms(X)<br/>Fast Cython implementation"]
    DensePath["Array API path<br/>einsum or multiply+sum"]
    Squared{"squared=True?"}
    Output["Output norms"]
    
    Input --> CheckSparse
    CheckSparse -->|Yes| SparsePath
    CheckSparse -->|No| DensePath
    SparsePath --> Squared
    DensePath --> Squared
    Squared -->|No| sqrt["sqrt(norms)"]
    Squared -->|Yes| Output
    sqrt --> Output
```

**Implementation Details:**
- **Dense matrices**: Uses `np.einsum("ij,ij->i", X, X)` for NumPy to avoid large temporary copies [sklearn/utils/extmath.py:89-90](), or `xp.sum(xp.multiply(X, X), axis=1)` for generic Array API namespaces [sklearn/utils/extmath.py:92]().
- **Sparse matrices**: Converts to CSR and delegates to `csr_row_norms()` from the Cython `sparsefuncs_fast` module [sklearn/utils/extmath.py:81-82]().
- **Returns**: Array of shape `(n_samples,)` containing row-wise (squared) Euclidean norms.

**Sources:** [sklearn/utils/extmath.py:60-96](), [sklearn/utils/sparsefuncs_fast.py:28]()

#### squared_norm Function
[sklearn/utils/extmath.py:32-58]()

Computes the squared Euclidean or Frobenius norm. It is implemented as a call to `xp.tensordot(x, x, axes=x.ndim)` which is generally faster than computing `norm(x) ** 2` as it avoids the square root step [sklearn/utils/extmath.py:57]().

---

### Sparse-Aware Dot Product

#### safe_sparse_dot Function
[sklearn/utils/extmath.py:166-237]()

Title: safe_sparse_dot Routing logic
```mermaid
graph TB
    Input["safe_sparse_dot(a, b,<br/>dense_output=False)"]
    CheckDim{"a.ndim > 2 or<br/>b.ndim > 2?"}
    NDLogic["N-dimensional handling<br/>- Sparse: reshape & compute<br/>- Dense: xp.tensordot"]
    Check2D{"dense_output=True<br/>AND both sparse<br/>2D float32/64?"}
    FastPath["sparse_matmul_to_dense()<br/>Optimized C implementation"]
    StandardPath["Standard a @ b"]
    ToArray["result.toarray()"]
    Return["Return result"]
    
    Input --> CheckDim
    CheckDim -->|Yes| NDLogic
    CheckDim -->|No| Check2D
    NDLogic --> Return
    Check2D -->|Yes| FastPath
    Check2D -->|No| StandardPath
    FastPath --> Return
    StandardPath --> Return
    StandardPath -.-> ToArray
```

**Key Features:**
- **Optimized Path**: Uses `sparse_matmul_to_dense(a, b)` when `dense_output=True` and both inputs are CSR/CSC matrices of float type [sklearn/utils/extmath.py:218-227]().
- **High-Dimensional Support**: Correctly handles dot products where one operand is 3D+ by reshaping and rolling axes [sklearn/utils/extmath.py:196-216]().
- **Array API Compliance**: Uses `xp.tensordot` for dense N-dimensional operations [sklearn/utils/extmath.py:215]().

**Sources:** [sklearn/utils/extmath.py:166-237]()

---

## Optimization Utilities

### Newton-CG Solver
[sklearn/utils/optimize.py:1-420]()

Scikit-learn implements its own Newton Conjugate Gradient solver (`_newton_cg`) to optimize performance for expensive function evaluations, such as in Logistic Regression [sklearn/utils/optimize.py:7-10]().

**Key Enhancements:**
- **Consolidated Calls**: Unlike SciPy, it uses a single function call to retrieve the function value, gradient, and Hessian-vector product callable [sklearn/utils/optimize.py:4-6]().
- **Line Search Robustness**: Implements `_line_search_wolfe12` which falls back from Wolfe1 to Wolfe2 and handles relative loss differences near machine precision [sklearn/utils/optimize.py:98-215]().
- **Numerical Stability**: Detects negative curvature during inner CG iterations and stops to avoid instability [sklearn/utils/optimize.py:348-360]().

**Sources:** [sklearn/utils/optimize.py:12-420](), [doc/whats_new/upcoming_changes/sklearn.linear_model/34412.fix.rst:1-6]()

---

## Incremental Statistics

### _incremental_mean_and_var Function
[sklearn/utils/extmath.py:1114-1261]()

Implements Youngs and Cramer's algorithm for online computation of mean and variance, critical for `StandardScaler.partial_fit`.

Title: Incremental Statistics Update Logic
```mermaid
graph TB
    Input["Current batch X<br/>Last mean, var, count"]
    ComputeNew["Compute new batch stats:<br/>new_sum = sum(X * weights)<br/>new_count = sum(weights * ~isnan)"]
    UpdateCount["updated_count =<br/>last_count + new_count"]
    UpdateMean["updated_mean =<br/>(last_sum + new_sum) / updated_count"]
    CheckVar{"Compute variance?"}
    Combine["Combine variances:<br/>updated_var = (last_var * last_count<br/>+ new_var + correction_term)<br/>/ updated_count"]
    Return["Return (mean, var, count)"]
    
    Input --> ComputeNew
    ComputeNew --> UpdateCount
    UpdateCount --> UpdateMean
    UpdateMean --> CheckVar
    CheckVar -->|Yes| Combine
    Combine --> Return
    CheckVar -->|No| Return
```

**Numerical Precision:**
- Uses `_safe_accumulator_op` to perform sums in `_max_precision_float_dtype` (usually float64) to prevent precision loss over many batches [sklearn/utils/extmath.py:1186-1189]().
- Handles NaNs by computing statistics only on valid entries and tracking counts per feature [sklearn/utils/extmath.py:1114-1120]().

**Sources:** [sklearn/utils/extmath.py:1114-1261](), [sklearn/preprocessing/_data.py:39-45]()

---

## Numerical Stability Patterns

### Constant Feature Detection
[sklearn/preprocessing/_data.py:83-98]()

The `_is_constant_feature` utility detects features that are indistinguishable from a constant. It uses theoretical error bounds of the "2-pass algorithm" for variance computation based on machine epsilon [sklearn/preprocessing/_data.py:92-97]().

### Zero-Scale Handling
[sklearn/preprocessing/_data.py:101-133]()

`_handle_zeros_in_scale` prevents division-by-zero errors in scalers. If a feature's scale is near machine precision (`scale < 10 * eps`), it is set to 1.0 to preserve the feature without scaling [sklearn/preprocessing/_data.py:127-132]().

### Precision Accumulators
[sklearn/utils/extmath.py:1059-1112]()

`_safe_accumulator_op` ensures that operations like `np.sum` or `np.mean` use the highest available floating-point precision for the current device (e.g., upcasting float32 to float64 on CPU) to minimize rounding errors [sklearn/utils/extmath.py:1088-1094]().

**Sources:** [sklearn/preprocessing/_data.py:83-133](), [sklearn/utils/extmath.py:1059-1112]()

---

## Function Reference Table

| Function | Module | Purpose |
| :--- | :--- | :--- |
| `row_norms` | `extmath` | Efficient row-wise Euclidean norms for dense/sparse data. |
| `safe_sparse_dot` | `extmath` | Matrix multiplication that correctly dispatches sparse inputs. |
| `randomized_svd` | `extmath` | Fast truncated SVD using randomization. |
| `_newton_cg` | `optimize` | Optimized Newton-CG solver with robust line search. |
| `_incremental_mean_and_var` | `extmath` | Online update for mean and variance statistics. |
| `softmax` | `extmath` | Numerically stable softmax implementation. |
| `svd_flip` | `extmath` | Resolves sign ambiguity in SVD for deterministic output. |
| `_handle_zeros_in_scale` | `preprocessing._data` | Guards against zero-division in scaling operations. |

**Sources:** [sklearn/utils/extmath.py:1-1261](), [sklearn/utils/optimize.py:12-420](), [sklearn/preprocessing/_data.py:99-135]()

---

# Page: Encoding Utilities

# Encoding Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sklearn/naive_bayes.py](sklearn/naive_bayes.py)
- [sklearn/preprocessing/_label.py](sklearn/preprocessing/_label.py)
- [sklearn/preprocessing/tests/test_label.py](sklearn/preprocessing/tests/test_label.py)
- [sklearn/tests/test_naive_bayes.py](sklearn/tests/test_naive_bayes.py)
- [sklearn/utils/_encode.py](sklearn/utils/_encode.py)
- [sklearn/utils/class_weight.py](sklearn/utils/class_weight.py)
- [sklearn/utils/multiclass.py](sklearn/utils/multiclass.py)
- [sklearn/utils/tests/test_class_weight.py](sklearn/utils/tests/test_class_weight.py)
- [sklearn/utils/tests/test_multiclass.py](sklearn/utils/tests/test_multiclass.py)

</details>



## Purpose and Scope

This page documents the low-level encoding utility functions located in [sklearn/utils/_encode.py](). These functions provide the foundational operations for categorical feature encoding, including finding unique values, encoding categories to integers, checking for unknown categories, and handling missing values (NaN, None). These utilities are used internally by categorical encoders and multiclass target utilities.

For information about high-level encoder classes, see [Categorical Feature Encoding](#3.2). For target-specific binarization, see [Categorical Feature Encoding](#3.2).

---

## System Overview

The encoding utilities provide dtype-agnostic functions for processing categorical data. They handle both numerical arrays (via Array API/NumPy operations) and object arrays (via pure Python methods), with special support for missing values across different representations (`np.nan`, `float('nan')`, `None`).

**Core Functions:**

| Function | Purpose | Return Values |
|----------|---------|---------------|
| `_unique()` | Find unique values in an array | unique values, optionally inverse indices and counts |
| `_encode()` | Map values to integer indices [0, n_unique-1] | integer-encoded array |
| `_check_unknown()` | Identify values not in known set | list of unknown values, optionally validity mask |
| `_get_counts()` | Count occurrences of each unique value | array of counts matching unique values |

Sources: [sklearn/utils/_encode.py:15-53](), [sklearn/utils/_encode.py:206-238](), [sklearn/utils/_encode.py:240-291](), [sklearn/utils/_encode.py:293-332]()

---

## Function Architecture

```mermaid
graph TB
    subgraph "Public API (sklearn.utils._encode)"
        unique["_unique(values, return_inverse, return_counts)"]
        encode["_encode(values, uniques, check_unknown)"]
        check["_check_unknown(values, known_values, return_mask)"]
        counts["_get_counts(values, uniques)"]
    end
    
    subgraph "Dtype Dispatch"
        unique_np["_unique_np()"]
        unique_py["_unique_python()"]
        map_int["_map_to_integer()"]
    end
    
    subgraph "Missing Value Support"
        extract["_extract_missing()"]
        missing_vals["MissingValues(nan, none)"]
        nandict["_nandict"]
    end
    
    subgraph "Array API / Backend"
        xp_unique["xp.unique_all()"]
        xp_search["xp.searchsorted()"]
        xp_isin["xpx.isin()"]
    end
    
    unique -->|"dtype == object"| unique_py
    unique -->|"numeric dtype"| unique_np
    unique_py --> extract
    unique_py --> map_int
    unique_np --> xp_unique
    
    encode -->|"non-numeric"| map_int
    encode -->|"numeric"| xp_search
    encode --> check
    
    check -->|"non-numeric"| extract
    check -->|"numeric"| xp_isin
    
    map_int --> nandict
    extract --> missing_vals
    
    counts --> nandict
```

**Diagram: Encoding Utility Function Architecture**

The system uses dtype-based dispatch to select optimized implementations. Object dtype uses pure Python methods with special missing value handling, while numeric dtypes leverage Array API operations.

Sources: [sklearn/utils/_encode.py:15-195](), [sklearn/utils/_encode.py:206-238](), [sklearn/utils/_encode.py:240-291]()

---

## Core Functions

### _unique()

The `_unique()` function finds unique values with optional inverse mapping and counts. It automatically dispatches to the appropriate implementation based on dtype.

**Signature:**
```python
_unique(values, *, return_inverse=False, return_counts=False)
```

**Behavior:**
- **Object dtype**: Uses `_unique_python()` with sorted output and special missing value handling [sklearn/utils/_encode.py:180-203]().
- **Numeric dtypes**: Uses `_unique_np()` with Array API operations [sklearn/utils/_encode.py:56-92]().
- **NaN Deduplication**: Handles NaN values specially to avoid duplicates, as standard `np.unique` treats each NaN instance as distinct [sklearn/utils/_encode.py:72-82]().

Sources: [sklearn/utils/_encode.py:15-53](), [sklearn/utils/_encode.py:56-92](), [sklearn/utils/_encode.py:180-203]()

### _encode()

The `_encode()` function maps categorical values to integer indices [0, n_unique-1] based on their position in a provided unique values array.

**Signature:**
```python
_encode(values, *, uniques, check_unknown=True)
```

**Implementation Details:**
- **Object dtype**: Uses `_map_to_integer()` which utilizes a `_nandict` for O(1) lookup including NaN support [sklearn/utils/_encode.py:173-177]().
- **Numeric dtype**: Uses `searchsorted()` for efficient encoding (requires sorted uniques) [sklearn/utils/_encode.py:226-237]().
- **Validation**: Optional unknown value checking via `_check_unknown()` [sklearn/utils/_encode.py:220-224]().

Sources: [sklearn/utils/_encode.py:206-238]()

### _check_unknown()

The `_check_unknown()` function identifies values in an input array that are not present in a known values set.

**Signature:**
```python
_check_unknown(values, known_values, return_mask=False)
```

**Behavior:**
- **Object dtype**: Uses set operations with special missing value extraction [sklearn/utils/_encode.py:261-291]().
- **Numeric dtype**: Uses Array API `xpx.isin()` operation [sklearn/utils/_encode.py:251-259]().
- **Missing Value Handling**: Separately tracks NaN and None. A value is considered known if it matches any form of missing value present in `known_values`.

Sources: [sklearn/utils/_encode.py:240-291]()

---

## Missing Value Handling

The encoding utilities provide comprehensive support for missing values across different representations. This is critical for categorical encoders which must handle `NaN`, `None`, and `float('nan')` consistently.

```mermaid
graph TB
    subgraph "Detection (sklearn.utils._encode._extract_missing)"
        values["Input values set"]
        check_missing["is_scalar_nan(value) or value is None"]
        extract["_extract_missing()"]
    end
    
    subgraph "Representation (sklearn.utils._encode.MissingValues)"
        missing_tuple["MissingValues(nan=bool, none=bool)"]
        to_list["to_list() -> [None, np.nan]"]
    end
    
    subgraph "Lookup Support (sklearn.utils._encode._nandict)"
        nandict["_nandict with nan_value"]
        lookup["__missing__() with NaN support"]
    end
    
    values --> check_missing
    check_missing --> extract
    extract --> missing_tuple
    missing_tuple --> to_list
    to_list -->|"Always at end"| append["Append to sorted uniques"]
    
    missing_tuple -.utilized by.-> nandict
    nandict --> lookup
```

**Diagram: Missing Value Processing Pipeline**

Sources: [sklearn/utils/_encode.py:95-154](), [sklearn/utils/_encode.py:157-171]()

### MissingValues NamedTuple

The `MissingValues` class tracks which types of missing values are present in data:

```python
class MissingValues(NamedTuple):
    nan: bool   # True if np.nan or float('nan') present
    none: bool  # True if None present
```

**Key Method**: `to_list()` returns missing values with `None` always first (if present), followed by `np.nan`. This ensures consistent ordering across different platforms.

Sources: [sklearn/utils/_encode.py:95-111]()

### _nandict Class

A dictionary subclass that supports `NaN` as a key. Since `float('nan') != float('nan')`, standard Python dicts cannot reliably retrieve values stored under a NaN key.

**Implementation**:
- Stores the value for NaN keys in a special `nan_value` attribute during `__init__` [sklearn/utils/_encode.py:160-165]().
- Overrides `__missing__()` to check if the missing key `is_scalar_nan` and returns `nan_value` if it exists [sklearn/utils/_encode.py:167-171]().

Sources: [sklearn/utils/_encode.py:157-171]()

---

## Integration in Estimators

These utilities are primarily consumed by the preprocessing encoders and multiclass target handlers.

### Usage in LabelEncoder

`LabelEncoder` uses these utilities to normalize target labels to integers [0, n_classes-1].

1. **Fitting**: Calls `_unique(y)` to determine the `classes_` [sklearn/preprocessing/_label.py:103]().
2. **Fit-Transform**: Calls `_unique(y, return_inverse=True)` to simultaneously find classes and encode the input [sklearn/preprocessing/_label.py:120]().
3. **Transform**: Calls `_encode(y, uniques=self.classes_)` to map new labels to fitted indices [sklearn/preprocessing/_label.py:143]().

Sources: [sklearn/preprocessing/_label.py:89-143]()

### Usage in Multiclass Utilities

The `unique_labels` function uses `attach_unique` (which wraps `cached_unique`) to extract ordered labels from multiple target arrays.

```python
# Extract unique labels across multiple arrays
ys = attach_unique(*ys, return_tuple=True)
# ...
unique_ys = xp.concat([_unique_labels(y, xp=xp) for y in ys])
return xp.unique_values(unique_ys)
```

Sources: [sklearn/utils/multiclass.py:77-128]()

---

## Performance and Array API Support

### Array API Integration

The utilities support the Array API standard for backend agnosticism, allowing operations on NumPy, CuPy, or PyTorch arrays.

**Key Dispatching Logic**:
- `get_namespace(values)` is used to retrieve the appropriate array module (`xp`) [sklearn/utils/_encode.py:59]().
- Uses `xp.unique_all()`, `xp.unique_inverse()`, and `xp.unique_counts()` for efficient array-based unique operations [sklearn/utils/_encode.py:63-70]().
- Utilizes `xpx.isin()` for membership checks in `_check_unknown` [sklearn/utils/_encode.py:258]().

Sources: [sklearn/utils/_encode.py:11](), [sklearn/utils/_encode.py:59-70](), [sklearn/utils/_encode.py:258]()

### Time Complexity

| Function | Object Dtype (Python) | Numeric Dtype (Array API) |
|----------|-----------------------|---------------------------|
| `_unique()` | $O(N \log N)$ (due to sort) | $O(N \log N)$ |
| `_encode()` | $O(N)$ (dict lookup) | $O(N \log M)$ (binary search) |
| `_check_unknown()` | $O(N + M)$ (set ops) | $O(N \log M)$ (isin) |

*N = number of samples, M = number of unique categories.*

Sources: [sklearn/utils/_encode.py:15-332]()

---

# Page: Testing Utilities

# Testing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/modules/clustering.rst](doc/modules/clustering.rst)
- [doc/sphinxext/allow_nan_estimators.py](doc/sphinxext/allow_nan_estimators.py)
- [sklearn/metrics/cluster/__init__.py](sklearn/metrics/cluster/__init__.py)
- [sklearn/metrics/cluster/_supervised.py](sklearn/metrics/cluster/_supervised.py)
- [sklearn/metrics/cluster/_unsupervised.py](sklearn/metrics/cluster/_unsupervised.py)
- [sklearn/metrics/cluster/tests/test_common.py](sklearn/metrics/cluster/tests/test_common.py)
- [sklearn/metrics/cluster/tests/test_supervised.py](sklearn/metrics/cluster/tests/test_supervised.py)
- [sklearn/metrics/cluster/tests/test_unsupervised.py](sklearn/metrics/cluster/tests/test_unsupervised.py)
- [sklearn/tests/test_common.py](sklearn/tests/test_common.py)
- [sklearn/tests/test_docstring_parameters.py](sklearn/tests/test_docstring_parameters.py)
- [sklearn/tests/test_docstrings.py](sklearn/tests/test_docstrings.py)
- [sklearn/utils/__init__.py](sklearn/utils/__init__.py)
- [sklearn/utils/_test_common/instance_generator.py](sklearn/utils/_test_common/instance_generator.py)
- [sklearn/utils/_testing.py](sklearn/utils/_testing.py)
- [sklearn/utils/estimator_checks.py](sklearn/utils/estimator_checks.py)
- [sklearn/utils/tests/test_estimator_checks.py](sklearn/utils/tests/test_estimator_checks.py)
- [sklearn/utils/tests/test_testing.py](sklearn/utils/tests/test_testing.py)

</details>



This page documents the testing helper functions and utilities provided in `sklearn/utils/_testing.py`. These utilities support scikit-learn's comprehensive test suite by providing specialized assertion methods, warning management, data container conversion, docstring validation, and other testing infrastructure.

For information about estimator validation and common tests, see [Estimator Validation and Testing](2.3). For information about the CI/CD infrastructure that uses these utilities, see [Testing Infrastructure](7.4).

## Overview

The testing utilities module provides several categories of functionality:

| Category | Key Functions | Purpose |
|----------|---------------|---------|
| Warning Management | `ignore_warnings`, `_IgnoreWarnings` | Suppress warnings in tests |
| Assertion Utilities | `assert_allclose`, `assert_allclose_dense_sparse` | Numerically-aware assertions |
| Container Conversion | `_convert_container` | Convert data to various formats for testing |
| Docstring Validation | `check_docstring_parameters`, `assert_docstring_consistency` | Validate API documentation |
| Data Management | `TempMemmap`, `create_memmap_backed_data` | Create temporary test data |
| Script Execution | `assert_run_python_script_without_output` | Test code in subprocess |
| Pytest Markers | `skip_if_32bit`, `fails_if_unstable_openblas` | Conditional test execution |

Sources: [sklearn/utils/_testing.py:1-66]()

## Testing Utilities Architecture

```mermaid
graph TB
    subgraph "Public API"
        ignore_warnings["ignore_warnings<br/>Context manager/decorator"]
        assert_allclose["assert_allclose<br/>Dtype-aware comparison"]
        check_docstring["check_docstring_parameters<br/>Validate docstrings"]
        convert_container["_convert_container<br/>Format conversion"]
        assert_run["assert_run_python_script_without_output<br/>Subprocess testing"]
    end
    
    subgraph "Internal Classes"
        IgnoreWarnings["_IgnoreWarnings<br/>Warning suppression implementation"]
        TempMemmap["TempMemmap<br/>Context manager for memmap"]
    end
    
    subgraph "Helper Functions"
        get_args["_get_args<br/>Extract function parameters"]
        get_func_name["_get_func_name<br/>Build full function name"]
        check_consistency["_check_consistency_items<br/>Compare docstrings"]
        get_diff_msg["_get_diff_msg<br/>Generate diff output"]
    end
    
    subgraph "Pytest Integration"
        skip_markers["Pytest Skip Markers<br/>skip_if_32bit, skip_if_no_numpydoc"]
        xfail_markers["Pytest Xfail Markers<br/>fails_if_unstable_openblas"]
    end
    
    ignore_warnings --> IgnoreWarnings
    check_docstring --> get_args
    check_docstring --> get_func_name
    
    check_consistency --> get_diff_msg
    
    assert_allclose -.uses.-> numpy_testing["numpy.testing.assert_allclose"]
    convert_container -.converts.-> formats["list, tuple, array, sparse,<br/>dataframe, series, pyarrow, polars"]
```

Sources: [sklearn/utils/_testing.py:57-66](), [sklearn/utils/_testing.py:70-242](), [sklearn/utils/_testing.py:479-623](), [sklearn/utils/_testing.py:964-1267]()

## Warning Management

### `ignore_warnings`

The `ignore_warnings` function can be used as both a context manager and a decorator to suppress warnings during test execution. This is essential for testing code paths that intentionally trigger deprecation warnings or other expected warnings.

**Functionality:**
- **Context Manager**: Temporarily suppresses warnings within a `with` block [sklearn/utils/_testing.py:157-166]().
- **Decorator**: Suppresses warnings for an entire function [sklearn/utils/_testing.py:137-146]().
- **Category Filtering**: Can target specific warning categories (e.g., `DeprecationWarning`, `UserWarning`) [sklearn/utils/_testing.py:130-135]().

```mermaid
graph LR
    subgraph "Usage Patterns"
        context["with ignore_warnings():"]
        decorator["@ignore_warnings"]
        category["ignore_warnings(category=DeprecationWarning)"]
    end
    
    subgraph "Implementation"
        check["Check if obj is callable"]
        wrapper["Return _IgnoreWarnings wrapper"]
        apply["Apply warning filters"]
    end
    
    context --> wrapper
    decorator --> wrapper
    category --> wrapper
    
    wrapper --> apply
    
    subgraph "Warning System"
        simplefilter["warnings.simplefilter('ignore')"]
        filters["Save/restore filters"]
        module["warnings module"]
    end
    
    apply --> simplefilter
    apply --> filters
    simplefilter --> module
```

**Key Implementation Details:**
- The `_IgnoreWarnings` class [sklearn/utils/_testing.py:117-172]() implements the actual warning suppression logic.
- It saves the current warning filters on entry and restores them on exit [sklearn/utils/_testing.py:161-171]().
- Uses `warnings.simplefilter("ignore", self.category)` to suppress specific categories [sklearn/utils/_testing.py:164-164]().
- Validates that the first argument is not mistakenly a warning class instead of a callable [sklearn/utils/_testing.py:101-110]().

Sources: [sklearn/utils/_testing.py:70-172](), [sklearn/utils/tests/test_testing.py:68-196]()

## Assertion Utilities

### `assert_allclose`

A dtype-aware variant of `numpy.testing.assert_allclose` that automatically adjusts relative tolerance based on the input data types [sklearn/utils/_testing.py:174-242]().

**Key Features:**
- Automatically sets `rtol=1e-4` for `float32` inputs [sklearn/utils/_testing.py:180-181]().
- Uses `rtol=1e-7` for other dtypes (typically `float64`) [sklearn/utils/_testing.py:181-182]().
- Maintains `atol=0.0` by default [sklearn/utils/_testing.py:199-199]().

Sources: [sklearn/utils/_testing.py:174-242](), [sklearn/utils/tests/test_testing.py:16-16]()

### `assert_allclose_dense_sparse`

Specialized assertion for comparing sparse and dense matrices with the same interface [sklearn/utils/_testing.py:244-283]().

**Functionality:**
- Compares two sparse matrices by checking indices, indptr, and data arrays separately [sklearn/utils/_testing.py:265-281]().
- Compares two dense arrays using `assert_allclose` [sklearn/utils/_testing.py:263-263]().
- Raises `ValueError` if attempting to compare sparse and dense mixed types [sklearn/utils/_testing.py:255-259]().

Sources: [sklearn/utils/_testing.py:244-283](), [sklearn/utils/tests/test_testing.py:49-66]()

## Container Conversion System

### `_convert_container`

The `_convert_container` function is a utility for converting data between different container formats, enabling comprehensive testing across all supported input types [sklearn/utils/_testing.py:964-1267]().

```mermaid
graph TB
    input["Input: array-like data"]
    
    subgraph "Container Types"
        list_type["list"]
        tuple_type["tuple"]
        array_type["numpy.ndarray"]
        sparse_types["scipy.sparse matrices<br/>csr, csc"]
        pandas_types["pandas<br/>DataFrame, Series, Index"]
        pyarrow_types["pyarrow<br/>Table, Array"]
        polars_types["polars<br/>DataFrame, Series"]
        slice_type["slice"]
    end
    
    subgraph "Options"
        dtype_opt["dtype specification"]
        columns_opt["column names"]
        categorical_opt["categorical features"]
    end
    
    input --> list_type
    input --> tuple_type
    input --> array_type
    input --> sparse_types
    input --> pandas_types
    input --> pyarrow_types
    input --> polars_types
    input --> slice_type
    
    dtype_opt -.applies to.-> array_type
    dtype_opt -.applies to.-> sparse_types
    dtype_opt -.applies to.-> pandas_types
    
    columns_opt -.applies to.-> pandas_types
    columns_opt -.applies to.-> pyarrow_types
    columns_opt -.applies to.-> polars_types
    
    categorical_opt -.applies to.-> pandas_types
    categorical_opt -.applies to.-> pyarrow_types
    categorical_opt -.applies to.-> polars_types
```

**Supported Formats:**
- Basic Python: `list`, `tuple`, `slice` [sklearn/utils/_testing.py:1016-1024]().
- NumPy: `array` (ndarray) [sklearn/utils/_testing.py:1026-1027]().
- SciPy: `sparse`, `sparse_csr`, `sparse_csc`, `sparse_csr_array`, `sparse_csc_array` [sklearn/utils/_testing.py:1029-1065]().
- Pandas: `dataframe`, `series`, `index` [sklearn/utils/_testing.py:1067-1153]().
- PyArrow: `pyarrow`, `pyarrow_array` [sklearn/utils/_testing.py:1155-1215]().
- Polars: `polars`, `polars_series` [sklearn/utils/_testing.py:1217-1264]().

Sources: [sklearn/utils/_testing.py:964-1267](), [sklearn/utils/tests/test_testing.py:13-13]()

## Docstring Validation

### `check_docstring_parameters`

This function validates that a function's docstring parameters match its actual signature [sklearn/utils/_testing.py:479-623]().

```mermaid
graph TB
    func["Function to validate"]
    
    subgraph "Extraction"
        get_signature["Get function signature<br/>_get_args()"]
        parse_doc["Parse docstring<br/>numpydoc.docscrape"]
    end
    
    subgraph "Validation"
        compare["Compare parameter lists"]
        check_format["Check parameter format<br/>(name: type)"]
        check_order["Check parameter order"]
        check_count["Check parameter count"]
    end
    
    subgraph "Results"
        empty["Return empty list<br/>(valid)"]
        errors["Return error messages<br/>(invalid)"]
    end
    
    func --> get_signature
    func --> parse_doc
    
    get_signature --> compare
    parse_doc --> compare
    
    compare --> check_format
    compare --> check_order
    compare --> check_count
    
    check_format --> empty
    check_format --> errors
    check_order --> errors
    check_count --> errors
```

**Validation Checks:**
1. **Parameter Presence**: All signature parameters documented [sklearn/utils/_testing.py:587-593]().
2. **Parameter Order**: Docstring parameters in same order as signature [sklearn/utils/_testing.py:614-619]().
3. **Parameter Format**: Proper format `name : type` [sklearn/utils/_testing.py:569-585]().

Sources: [sklearn/utils/_testing.py:479-623](), [sklearn/tests/test_docstring_parameters.py:24-28]()

### `assert_docstring_consistency`

This function checks consistency of docstrings across multiple related objects [sklearn/utils/_testing.py:761-899](). It normalizes whitespace and compares descriptions and type specifications [sklearn/utils/_testing.py:844-862]().

Sources: [sklearn/utils/_testing.py:761-899](), [sklearn/utils/tests/test_testing.py:18-18]()

## Data Management for Testing

### `TempMemmap` Context Manager

Creates temporary memory-mapped arrays for testing [sklearn/utils/_testing.py:383-403](). It uses `joblib.dump` to serialize the array and `joblib.load` with `mmap_mode` to read it back [sklearn/utils/_testing.py:397-400]().

Sources: [sklearn/utils/_testing.py:383-403](), [sklearn/utils/tests/test_testing.py:12-12]()

### `create_memmap_backed_data`

Function variant for creating memory-mapped data without a context manager [sklearn/utils/_testing.py:405-421]().

Sources: [sklearn/utils/_testing.py:405-421](), [sklearn/utils/tests/test_testing.py:21-21]()

## Script Execution Testing

### `assert_run_python_script_without_output`

Executes Python code in a subprocess and validates that it produces no output [sklearn/utils/_testing.py:902-961](). It uses `check_output` with `stderr=STDOUT` to capture all streams [sklearn/utils/_testing.py:950-952]().

Sources: [sklearn/utils/_testing.py:902-961](), [sklearn/utils/tests/test_testing.py:19-19]()

## Pytest Integration

### Conditional Test Markers

The module provides markers for conditional test execution:

| Marker | Purpose | Condition |
|--------|---------|-----------|
| `skip_if_32bit` | Skip on 32-bit platforms | `_IS_32BIT` [sklearn/utils/_testing.py:311-314]() |
| `fails_if_unstable_openblas` | Xfail for unstable OpenBLAS | `_in_unstable_openblas_configuration()` [sklearn/utils/_testing.py:348-352]() |
| `skip_if_no_parallel` | Skip without parallel execution | `not joblib.parallel.mp` [sklearn/utils/_testing.py:317-320]() |

Sources: [sklearn/utils/_testing.py:311-360]()

### Helper Functions

**`set_random_state`**: Sets the `random_state` attribute on an estimator if it exists [sklearn/utils/_testing.py:286-299]().

**`_get_args`**: Extracts function arguments from a signature, handling special cases like `*args` and `**kwargs` [sklearn/utils/_testing.py:448-476]().

Sources: [sklearn/utils/_testing.py:286-299](), [sklearn/utils/_testing.py:427-476]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/bot-lint-comment.yml](.github/workflows/bot-lint-comment.yml)
- [.github/workflows/check-changelog.yml](.github/workflows/check-changelog.yml)
- [.github/workflows/check-sdist.yml](.github/workflows/check-sdist.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/cuda-ci.yml](.github/workflows/cuda-ci.yml)
- [.github/workflows/emscripten.yml](.github/workflows/emscripten.yml)
- [.github/workflows/labeler-title-regex.yml](.github/workflows/labeler-title-regex.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/publish_pypi.yml](.github/workflows/publish_pypi.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [.github/workflows/update-lock-files.yml](.github/workflows/update-lock-files.yml)
- [.github/workflows/update_tracking_issue.yml](.github/workflows/update_tracking_issue.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.rst](README.rst)
- [build_tools/circle/build_doc.sh](build_tools/circle/build_doc.sh)
- [build_tools/circle/doc_environment.yml](build_tools/circle/doc_environment.yml)
- [build_tools/circle/doc_min_dependencies_environment.yml](build_tools/circle/doc_min_dependencies_environment.yml)
- [build_tools/update_environments_and_lock_files.py](build_tools/update_environments_and_lock_files.py)
- [doc/Makefile](doc/Makefile)
- [doc/conf.py](doc/conf.py)
- [doc/developers/contributing.rst](doc/developers/contributing.rst)
- [doc/developers/develop.rst](doc/developers/develop.rst)
- [doc/developers/maintainer.rst.template](doc/developers/maintainer.rst.template)
- [doc/developers/tips.rst](doc/developers/tips.rst)
- [doc/install.rst](doc/install.rst)
- [doc/whats_new/_contributors.rst](doc/whats_new/_contributors.rst)
- [maint_tools/bump-dependencies-versions.py](maint_tools/bump-dependencies-versions.py)
- [pyproject.toml](pyproject.toml)
- [sklearn/_min_dependencies.py](sklearn/_min_dependencies.py)

</details>



This page provides an overview of the development infrastructure that supports building, testing, and maintaining scikit-learn. It covers the build system architecture, dependency management with lock files, the CI/CD pipeline (GitHub Actions and Azure Pipelines), and the development workflow tools that ensure code quality and reproducibility.

For specific development setup instructions, see the Contributing guide [doc/developers/contributing.rst](). For details about the build system configuration, see [pyproject.toml]() and [meson.build]() files throughout the codebase.

---

## Overview of Infrastructure Components

The development infrastructure consists of several interconnected systems that work together to support development, testing, and release processes.

```mermaid
graph TB
    subgraph "Developer Environment"
        Fork["Forked Repository"]
        LocalBuild["Local Build<br/>meson-python, Cython"]
        PreCommit["pre-commit hooks<br/>ruff, mypy"]
    end
    
    subgraph "Dependency Management"
        MinDeps["sklearn/_min_dependencies.py"]
        LockFiles["Lock Files<br/>build_tools/github/*.lock"]
        UpdateScript["update_environments_and_lock_files.py"]
    end
    
    subgraph "Build System"
        PyProject["pyproject.toml"]
        Meson["meson.build files"]
        Cython["*.pyx Cython sources"]
        Compilers["C/C++ Compilers<br/>gcc, clang, MSVC"]
    end
    
    subgraph "CI/CD Pipeline"
        GHA["GitHub Actions<br/>unit-tests.yml, wheels.yml"]
        AzurePipelines["azure-pipelines.yml"]
        LintScript["build_tools/linting.sh"]
        TestScript["build_tools/github/test_script.sh"]
    end
    
    subgraph "Testing Framework"
        Pytest["pytest"]
        PytestXdist["pytest-xdist<br/>parallel execution"]
        Coverage["coverage.py / pytest-cov"]
        CheckEstimator["check_estimator tests"]
    end
    
    Fork --> LocalBuild
    LocalBuild --> PreCommit
    
    MinDeps --> UpdateScript
    UpdateScript --> LockFiles
    
    PyProject --> Meson
    Meson --> Cython
    Cython --> Compilers
    
    PreCommit -.push.-> GHA
    GHA --> LintScript
    GHA --> TestScript
    TestScript --> Pytest
    Pytest --> PytestXdist
    Pytest --> Coverage
    Pytest --> CheckEstimator
```

**Sources:** [doc/developers/contributing.rst:1-150](), [pyproject.toml:100-120](), [sklearn/_min_dependencies.py:1-62]()

---

## Build System Architecture

The build system uses `meson-python` as the build backend, replacing legacy setups. Cython is used to compile performance-critical code to C extensions.

### Build Configuration

```mermaid
graph LR
    subgraph "Build Configuration Files"
        PyProject["pyproject.toml<br/>[build-system]"]
        MesonBuild["meson.build<br/>root and subdirectories"]
    end
    
    subgraph "Build Process"
        MesonPython["mesonpy<br/>build backend"]
        Ninja["ninja<br/>build executor"]
    end
    
    subgraph "Compilation"
        CythonComp["Cython compiler<br/>.pyx → .c"]
        CCompiler["C/C++ compiler<br/>.c → .so/.dll"]
    end
    
    subgraph "Output"
        WheelFile["*.whl wheel file"]
        EditableInstall["editable install<br/>pip install -e ."]
    end
    
    PyProject --> MesonPython
    MesonPython --> Ninja
    Ninja --> CythonComp
    CythonComp --> CCompiler
    Ninja --> WheelFile
    Ninja --> EditableInstall
```

**Key Build Files:**
- **[pyproject.toml:100-110]()**: Defines build system requirements (`meson-python`, `Cython`, `numpy`, `scipy`).
- **[sklearn/_min_dependencies.py:10-30]()**: Centralized source of truth for minimum versions of build and runtime dependencies.

For details, see [Build Environments](#7.2).

**Sources:** [pyproject.toml:100-110](), [sklearn/_min_dependencies.py:1-62]()

---

## Dependency Management and Lock Files

Scikit-learn maintains precise dependency configurations using lock files to ensure reproducible builds across platforms (linux-64, win-64, osx-64, linux-aarch64) and numerical backends (MKL, OpenBLAS).

### Lock File System

The `build_tools/update_environments_and_lock_files.py` script generates lock files based on constraints defined in `sklearn/_min_dependencies.py` and `default_package_constraints` [build_tools/update_environments_and_lock_files.py:88-98]().

**Lock File Examples:**
- `build_tools/github/pylatest_conda_forge_mkl_linux-64_conda.lock`: Latest dependencies with Intel MKL.
- `build_tools/github/pymin_conda_forge_openblas_min_dependencies_linux-64_conda.lock`: Testing against minimum supported versions.

For details, see [Installation and Dependency Management](#7.1).

**Sources:** [build_tools/update_environments_and_lock_files.py:1-100](), [sklearn/_min_dependencies.py:22-62]()

---

## CI/CD Pipeline

The CI/CD infrastructure is split between **GitHub Actions** (for unit tests, linting, and wheels) and **Azure Pipelines**.

### GitHub Actions Workflow

The `unit-tests.yml` workflow manages the primary test matrix across Linux, macOS, and Windows [ .github/workflows/unit-tests.yml:113-190]().

- **Linting**: Runs `ruff`, `mypy`, and `cython-lint` via `build_tools/linting.sh` [ .github/workflows/unit-tests.yml:26-42]().
- **Wheel Building**: Nightly and release builds for multiple Python versions (3.11 to 3.14) and architectures (x86_64, aarch64, arm64) [ .github/workflows/wheels.yml:46-173]().
- **Commit Markers**: CI behavior can be controlled via commit messages, such as `[all random seeds]` to run tests with exhaustive seeding [ .github/workflows/unit-tests.yml:72-108]().

For details, see [CI/CD Pipeline](#7.3).

**Sources:** [ .github/workflows/unit-tests.yml:1-150](), [ .github/workflows/wheels.yml:1-173]()

---

## Testing Infrastructure

The testing system uses `pytest` with parallel execution via `pytest-xdist`.

### Test Execution Flow

```mermaid
graph TB
    subgraph "Test Configuration"
        PytestIni["pyproject.toml<br/>[tool.pytest.ini_options]"]
        TestEnv["Environment Variables<br/>SKLEARN_SEED"]
    end
    
    subgraph "Test Runner"
        Pytest["pytest"]
        PytestXdist["pytest-xdist"]
    end
    
    subgraph "Test Types"
        UnitTests["Unit Tests<br/>sklearn/*/tests/"]
        CommonTests["Common Tests<br/>check_estimator"]
        DocTests["Doctests<br/>--doctest-modules"]
    end
    
    PytestIni --> Pytest
    Pytest --> UnitTests
    Pytest --> CommonTests
    Pytest --> DocTests
```

**Key Features:**
- **API Compliance**: `check_estimator` validates that estimators follow scikit-learn conventions [doc/developers/develop.rst:88-100]().
- **Global Seeding**: Controlled via `SKLEARN_SEED` environment variable [README.rst:148-150]().
- **Parallel Safety**: Certain fixtures are marked as `thread_unsafe_fixtures` to prevent race conditions during parallel execution [pyproject.toml:120-125]().

For details, see [Testing Infrastructure](#7.4).

**Sources:** [pyproject.toml:112-132](), [README.rst:140-150]()

---

## Documentation System

The documentation is built using **Sphinx** and **sphinx-gallery**.

- **Sphinx Extensions**: Uses `numpydoc` for docstring formatting and `sphinx-gallery` for generating the example gallery [doc/conf.py:56-78]().
- **Build Logic**: `build_tools/circle/build_doc.sh` determines if a full build or "quick" build (skipping examples) is needed based on changed files and commit markers like `[doc quick]` [build_tools/circle/build_doc.sh:46-70]().

For details, see [Documentation System](#7.6).

**Sources:** [doc/conf.py:1-100](), [build_tools/circle/build_doc.sh:1-100]()

---

## Development Workflow

The project follows a standard GitHub fork-and-pull-request model with strict quality requirements.

- **Pre-commit Hooks**: Enforce linting (ruff) and type checking (mypy) locally before submission [pyproject.toml:134-160]().
- **Code Review**: All PRs require manual review by maintainers; AI-generated PRs are explicitly discouraged [doc/developers/contributing.rst:10-23]().

For details, see [Development Workflow & Contributing](#7.5).

**Sources:** [doc/developers/contributing.rst:1-85](), [pyproject.toml:134-160]()

---

# Page: Installation and Dependency Management

# Installation and Dependency Management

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
- [build_tools/github/debian_32bit_lock.txt](build_tools/github/debian_32bit_lock.txt)
- [build_tools/github/pylatest_conda_forge_mkl_linux-64_conda.lock](build_tools/github/pylatest_conda_forge_mkl_linux-64_conda.lock)
- [build_tools/github/pylatest_conda_forge_mkl_no_openmp_osx-64_conda.lock](build_tools/github/pylatest_conda_forge_mkl_no_openmp_osx-64_conda.lock)
- [build_tools/github/pylatest_conda_forge_osx-arm64_conda.lock](build_tools/github/pylatest_conda_forge_osx-arm64_conda.lock)
- [build_tools/github/pylatest_pip_openblas_pandas_linux-64_conda.lock](build_tools/github/pylatest_pip_openblas_pandas_linux-64_conda.lock)
- [build_tools/github/pymin_conda_forge_openblas_min_dependencies_linux-64_conda.lock](build_tools/github/pymin_conda_forge_openblas_min_dependencies_linux-64_conda.lock)
- [build_tools/github/pymin_conda_forge_openblas_ubuntu_2204_linux-64_conda.lock](build_tools/github/pymin_conda_forge_openblas_ubuntu_2204_linux-64_conda.lock)
- [build_tools/github/pymin_conda_forge_openblas_win-64_conda.lock](build_tools/github/pymin_conda_forge_openblas_win-64_conda.lock)
- [build_tools/update_environments_and_lock_files.py](build_tools/update_environments_and_lock_files.py)
- [doc/Makefile](doc/Makefile)
- [doc/conf.py](doc/conf.py)
- [doc/developers/contributing.rst](doc/developers/contributing.rst)
- [doc/developers/develop.rst](doc/developers/develop.rst)
- [doc/developers/maintainer.rst.template](doc/developers/maintainer.rst.template)
- [doc/developers/tips.rst](doc/developers/tips.rst)
- [doc/install.rst](doc/install.rst)
- [doc/whats_new/_contributors.rst](doc/whats_new/_contributors.rst)
- [maint_tools/bump-dependencies-versions.py](maint_tools/bump-dependencies-versions.py)
- [pyproject.toml](pyproject.toml)
- [sklearn/_min_dependencies.py](sklearn/_min_dependencies.py)

</details>



## Purpose and Scope

This document describes scikit-learn's installation and dependency management system, including how dependencies are specified, how environments are locked for reproducibility, and the various installation methods available. This covers both user installation via package managers and developer builds from source.

For information about the build process and CI/CD infrastructure, see [CI/CD Pipeline](). For general contributing workflow, see [Development Workflow & Contributing]().

---

## Dependency Specification Architecture

Scikit-learn uses a centralized dependency specification system where minimum versions are defined in a single authoritative source and then propagated to various configuration files.

### Natural Language to Code Entity Mapping: Dependency Management
The following diagram maps high-level dependency concepts to the specific code entities and files that implement them.

```mermaid
graph TB
    subgraph "Authoritative Sources"
        MinDeps["sklearn/_min_dependencies.py<br/>NUMPY_MIN_VERSION<br/>SCIPY_MIN_VERSION<br/>dependent_packages dict"]
        PyProject["pyproject.toml<br/>[project.dependencies]<br/>[build-system.requires]<br/>[project.optional-dependencies]"]
    end
    
    subgraph "Generated Artifacts"
        CondaEnv["Conda Environment Files<br/>build_tools/**/environment.yml"]
        PipReq["Pip Requirements Files<br/>build_tools/**/*requirements.txt"]
        UpdateScript["build_tools/update_environments_and_lock_files.py<br/>build_metadata_list"]
        CondaLock["Conda Lock Files<br/>build_tools/**/*.lock<br/>Exact package versions"]
        PipLock["Pip Lock Files<br/>build_tools/**/*_lock.txt<br/>Exact package versions"]
    end
    
    subgraph "Consumption"
        CIScripts["CI Installation Scripts<br/>build_doc.sh / linting.sh"]
        UserInstall["User Installation<br/>pip install / conda install"]
        DevBuild["Developer Build<br/>pip install -e ."]
    end
    
    MinDeps --> UpdateScript
    PyProject --> UpdateScript
    UpdateScript --> CondaEnv
    UpdateScript --> PipReq
    CondaEnv --> CondaLock
    PipReq --> PipLock
    CondaLock --> CIScripts
    PipLock --> CIScripts
    PyProject --> UserInstall
    PyProject --> DevBuild
```
**Sources:** [sklearn/_min_dependencies.py:1-62](), [pyproject.toml:1-110](), [build_tools/update_environments_and_lock_files.py:1-105](), [doc/developers/contributing.rst:112-137]()

### Core Dependency Definitions

All minimum dependency versions are centrally defined in `sklearn/_min_dependencies.py`:

| Dependency | Minimum Version | Tags |
|------------|----------------|------|
| `numpy` | 1.24.1 | build, install |
| `scipy` | 1.10.0 | build, install |
| `joblib` | 1.4.0 | install |
| `narwhals` | 2.0.1 | install |
| `threadpoolctl` | 3.5.0 | install |
| `cython` | 3.1.2 | build |
| `meson-python` | 0.17.1 | build |

The `dependent_packages` dictionary in [sklearn/_min_dependencies.py:22-62]() contains structured metadata with version specifications and comma-separated tags indicating where each dependency is used (build, install, tests, docs, examples, benchmark).

**Sources:** [sklearn/_min_dependencies.py:10-16](), [sklearn/_min_dependencies.py:22-62]()

### Project Configuration

The `pyproject.toml` file defines dependencies for pip-based installation and the build backend:

**Runtime Dependencies** ([pyproject.toml:9-15]()):
- `numpy` >= 1.24.1
- `scipy` >= 1.10.0  
- `joblib` >= 1.4.0
- `narwhals` >= 2.0.1
- `threadpoolctl` >= 3.5.0

**Build System Requirements** ([pyproject.toml:100-110]()):
- `build-backend` = "mesonpy"
- `meson-python` >= 0.17.1
- `cython` >= 3.1.2, < 3.2.6
- `numpy` >= 2 (for build time)
- `scipy` >= 1.10.0

**Optional Dependencies** ([pyproject.toml:46-98]()):
- `tests`: `pytest` (>= 7.1.2), `ruff`, `mypy`, `pandas`, `polars`, `pyarrow`, etc.
- `docs`: `sphinx` (>= 7.3.7), `matplotlib`, `scikit-image`, `plotly`, `pydata-sphinx-theme`, etc.
- `examples`: `matplotlib`, `pandas`, `seaborn`, `pooch`, `plotly`.
- `benchmark`: `matplotlib`, `pandas`, `memory_profiler`.

**Sources:** [pyproject.toml:9-98](), [README.rst:33-45](), [README.rst:68-76]()

---

## Environment Lock File System

Scikit-learn uses lock files to ensure reproducible environments across development, testing, and CI systems. Lock files pin exact versions of all dependencies and their transitive dependencies.

### Lock File Generation Workflow
This diagram illustrates the flow from dependency definition to the final locked environment used in CI/CD.

```mermaid
graph LR
    subgraph "Metadata"
        MinDeps["sklearn/_min_dependencies.py"]
        BuildMeta["build_tools/update_environments_and_lock_files.py<br/>build_metadata_list"]
    end
    
    subgraph "Lock File Artifacts"
        CondaLock["Conda Lock Files<br/>.lock<br/>@EXPLICIT format"]
        PipLock["Pip Lock Files<br/>_lock.txt<br/>Pinned versions"]
    end
    
    subgraph "Target Environments"
        PyLatest["pylatest_conda_forge_mkl_linux-64"]
        PyMin["pymin_conda_forge_openblas_min_dependencies"]
        DocBuild["doc_linux-64"]
        CudaBuild["pylatest_conda_forge_cuda_array-api"]
    end
    
    MinDeps --> BuildMeta
    BuildMeta --> CondaLock
    BuildMeta --> PipLock
    
    CondaLock --> PyLatest
    CondaLock --> PyMin
    CondaLock --> DocBuild
    CondaLock --> CudaBuild
```
**Sources:** [build_tools/update_environments_and_lock_files.py:105-214](), [.circleci/config.yml:24-63](), [doc/developers/contributing.rst:595-610]()

### Lock File Generation

Lock files are generated and updated using the `build_tools/update_environments_and_lock_files.py` script. This script handles:

1. **Scheduled Updates**: Making sure the latest versions of dependencies are used in CI via `.github/workflows/update-lock-files.yml` [build_tools/update_environments_and_lock_files.py:8-12]().
2. **Dependency Bumping**: Updating CI environments when minimum dependencies are bumped in `sklearn/_min_dependencies.py` [build_tools/update_environments_and_lock_files.py:13-15]().
3. **Regression Pinning**: Adding constraints to `default_package_constraints` to pin packages known to introduce regressions (e.g., `pytest-cov <= 6.3.0`) [build_tools/update_environments_and_lock_files.py:16-19](), [build_tools/update_environments_and_lock_files.py:88-98]().

The script supports build selection via regex using the `--select-build` argument [build_tools/update_environments_and_lock_files.py:34-37]().

**Sources:** [build_tools/update_environments_and_lock_files.py:1-100]()

---

## Installation Methods

### Standard User Installation

Users are encouraged to install official releases via standard package managers.

**Via pip**:
```bash
pip install -U scikit-learn
```

**Via conda**:
```bash
conda install -c conda-forge scikit-learn
```

**Sources:** [README.rst:89-96](), [doc/install.rst:78-81](), [doc/install.rst:117-119]()

### Developer Installation from Source

Building from source is required for contributors to enable editable installs.

1. **Environment Setup**: Create an isolated environment (venv or conda).
2. **Dependencies**: Install build-time requirements defined in `pyproject.toml` [build-system].
3. **Build Command**:
```bash
pip install -e . --no-build-isolation
```
The `--no-build-isolation` flag is critical when build dependencies (like `numpy` and `cython`) are already present in the environment [build_tools/circle/build_doc.sh:198-198]().

**Sources:** [doc/install.rst:24-27](), [doc/developers/contributing.rst:277-331](), [build_tools/circle/build_doc.sh:198-198]()

### Nightly Builds

Nightly builds allow users to test features merged into the `main` branch before an official release.

```bash
pip install --pre --extra-index https://pypi.anaconda.org/scientific-python-nightly-wheels/simple scikit-learn
```

**Sources:** [doc/install.rst:19-22](), [README.rst:15-16]()

---

## Build System and Platform Considerations

Scikit-learn uses `meson-python` (Meson) as the build backend [pyproject.toml:101-101]().

### Compiler Requirements
- **Windows**: Requires 64-bit Python 3 and potentially Build Tools for Visual Studio [doc/install.rst:68-70]().
- **macOS**: Requires Python 3 (e.g., via Homebrew) [doc/install.rst:106-108]().
- **Linux**: Usually has Python 3 installed; requires `python3-dev` and `python3-pip` for source builds [doc/install.rst:145-154]().

### Hardware and Acceleration
- **OpenMP**: Used for parallel execution in many algorithms.
- **BLAS/LAPACK**: Support for various backends including MKL, OpenBLAS, and ATLAS. The build script `update_environments_and_lock_files.py` configures specific builds for these (e.g., `pylatest_conda_forge_mkl_linux-64`) [build_tools/update_environments_and_lock_files.py:128-148]().
- **GPU Support**: Experimental support for array-api and CUDA is managed through specific environments like `pylatest_conda_forge_cuda_array-api_linux-64` which includes `cupy` and `pytorch-gpu` [build_tools/update_environments_and_lock_files.py:106-126]().

**Sources:** [doc/install.rst:182-195](), [build_tools/update_environments_and_lock_files.py:106-184](), [pyproject.toml:100-110]()

---

## CI Environment Management

Scikit-learn's CI (Azure Pipelines, GitHub Actions, CircleCI) relies heavily on the generated lock files to ensure stability.

### CircleCI Documentation Build
The documentation build on CircleCI uses specific lock files:
- `doc_linux-64_conda.lock` for standard doc builds [.circleci/config.yml:63-63]().
- `doc_min_dependencies_linux-64_conda.lock` for testing docs with minimum supported versions [.circleci/config.yml:24-24]().

The `build_doc.sh` script handles the environment creation using `create_conda_environment_from_lock_file` [build_tools/circle/build_doc.sh:179-179]().

### Linting Environment
Linting is performed in a dedicated job using `build_tools/github/lint_lock.txt` [.circleci/config.yml:12-12]().

**Sources:** [.circleci/config.yml:4-97](), [build_tools/circle/build_doc.sh:170-180]()

---

# Page: Build Environments

# Build Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/circle/doc_linux-64_conda.lock](build_tools/circle/doc_linux-64_conda.lock)
- [build_tools/circle/doc_min_dependencies_linux-64_conda.lock](build_tools/circle/doc_min_dependencies_linux-64_conda.lock)
- [build_tools/github/create_gpu_environment.sh](build_tools/github/create_gpu_environment.sh)
- [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_conda.lock](build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_conda.lock)
- [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_environment.yml](build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_environment.yml)
- [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_virtual_package_spec.yml](build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_virtual_package_spec.yml)
- [build_tools/github/pylatest_conda_forge_mkl_linux-64_environment.yml](build_tools/github/pylatest_conda_forge_mkl_linux-64_environment.yml)
- [build_tools/github/pylatest_conda_forge_mkl_no_openmp_environment.yml](build_tools/github/pylatest_conda_forge_mkl_no_openmp_environment.yml)
- [build_tools/github/pylatest_free_threaded_linux-64_conda.lock](build_tools/github/pylatest_free_threaded_linux-64_conda.lock)
- [build_tools/github/pylatest_pip_openblas_pandas_environment.yml](build_tools/github/pylatest_pip_openblas_pandas_environment.yml)
- [build_tools/github/pylatest_pip_scipy_dev_linux-64_conda.lock](build_tools/github/pylatest_pip_scipy_dev_linux-64_conda.lock)
- [build_tools/github/pymin_conda_forge_arm_linux-aarch64_conda.lock](build_tools/github/pymin_conda_forge_arm_linux-aarch64_conda.lock)

</details>



## Purpose and Scope

This document describes scikit-learn's build environment management system, which provides reproducible, platform-specific dependency configurations for development, testing, and documentation builds. Build environments ensure consistent behavior across different CI platforms, local development setups, and Python/dependency version combinations.

For information about the CI/CD pipeline that uses these environments, see [CI/CD Pipeline](#7.3). For details about dependency version requirements, see [Installation and Dependency Management](#7.1).

## Overview

Scikit-learn maintains over 27 distinct build environment configurations to test across various dimensions:
- **Package managers**: Conda and pip.
- **Platforms**: Linux (x86_64, aarch64, 32-bit), macOS (x86_64, arm64), and Windows.
- **BLAS/LAPACK Backends**: MKL, OpenBLAS, and ATLAS.
- **Python versions**: Minimum supported (currently 3.11) through latest experimental releases (3.14 free-threaded).
- **Array API support**: Specialized environments for testing compatibility with CuPy, PyTorch, and Polars.

Each environment is defined by:
1. **Environment files** (`.yml` for conda, `.txt` for pip): Specify high-level dependency constraints.
2. **Lock files** (`.lock` for conda, `_lock.txt` for pip): Pin exact package versions with URLs and SHA256 hashes for cryptographic verification.

Sources: [build_tools/update_environments_and_lock_files.py:1-38](), [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_environment.yml:1-36]()

## Environment Specification System

### Build Metadata Structure

All environment configurations are defined in the `build_metadata_list` within the update script. This centralizes the logic for generating 27+ variations.

```mermaid
graph TB
    subgraph "Build Metadata Registry"
        Meta1["pylatest_conda_forge_mkl_linux-64"]
        Meta2["pymin_conda_forge_arm_linux-aarch64"]
        Meta3["pylatest_free_threaded_linux-64"]
        Meta4["doc_linux-64"]
    end
    
    subgraph "Configuration Entities"
        Name["name: Identifier"]
        Type["type: conda | pip"]
        Tag["tag: CI marker (main-ci, cuda, etc.)"]
        Folder["folder: Output directory"]
        Platform["platform: linux-64 | win-64 | osx-64 | linux-aarch64"]
        Channels["channels: conda-forge | rapidsai"]
        CondaDeps["conda_dependencies: List[str]"]
        PipDeps["pip_dependencies: List[str]"]
        Constraints["package_constraints: Dict[str, str]"]
    end
    
    Meta1 --> Name
    Meta1 --> Type
    Meta1 --> Platform
    Meta1 --> Constraints
    
    Meta2 --> Platform
    Meta2 --> CondaDeps
    
    Meta3 --> Tag
    Meta3 --> Name
```

Each environment configuration includes specific fields that dictate how the `Jinja2` templates are rendered:

| Field | Description | Example |
|-------|-------------|---------|
| `name` | Unique identifier for the environment | `"pylatest_conda_forge_cuda_array-api_linux-64"` |
| `type` | Package manager | `"conda"` |
| `tag` | CI pipeline marker | `"cuda"`, `"main-ci"`, `"free-threaded"` |
| `platform` | Target architecture | `"linux-aarch64"`, `"linux-64"`, `"win-64"` |
| `conda_dependencies` | Packages from Conda channels | `["cupy", "pytorch-gpu", "polars"]` |
| `package_constraints` | Version rules | `{"python": "3.13", "cython": "!=3.2.6"}` |

Sources: [build_tools/update_environments_and_lock_files.py:100-468](), [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_environment.yml:1-36]()

### Common Dependencies

Shared dependency lists ensure that core requirements like `numpy`, `scipy`, and `cython` are consistent across environments.

Sources: [build_tools/update_environments_and_lock_files.py:60-84]()

### Environment Matrix Examples

Key configurations currently in the codebase:

| Environment Name | Purpose | Platform | Backend | Python |
|-----------------|---------|----------|------|--------|
| `pylatest_conda_forge_cuda_array-api_linux-64` | GPU/Array API testing | linux-64 | MKL | Latest |
| `pymin_conda_forge_arm_linux-aarch64` | ARM architecture testing | linux-aarch64 | OpenBLAS | 3.11 |
| `pylatest_free_threaded_linux-64` | Experimental GIL-less testing | linux-64 | OpenBLAS | 3.14t |
| `doc_linux-64` | Documentation build environment | linux-64 | MKL | 3.14 |

Sources: [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_conda.lock:1-5](), [build_tools/github/pymin_conda_forge_arm_linux-aarch64_conda.lock:1-5](), [build_tools/github/pylatest_free_threaded_linux-64_conda.lock:1-5]()

## Lock File Structure

### Explicit Platform Locks

Scikit-learn uses `@EXPLICIT` Conda lock files. These files bypass the Conda solver during CI runs by providing direct download URLs for every package in the dependency tree.

```mermaid
graph LR
    subgraph "Conda Lock File Entity"
        Header["# platform: linux-64<br/># input_hash: fbb281..."]
        Explicit["@EXPLICIT marker"]
        Pkg1["https://.../cuda-version-12.9...conda#hash"]
        Pkg2["https://.../mkl-include-2026.0.0...conda#hash"]
        Pkg3["https://.../python_abi-3.14...conda#hash"]
    end
    
    Header --> Explicit
    Explicit --> Pkg1
    Explicit --> Pkg2
    Explicit --> Pkg3
```

This structure guarantees that the exact same binary is used across all CI runs until the lock file is explicitly updated.

Sources: [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_conda.lock:1-30](), [build_tools/circle/doc_linux-64_conda.lock:1-25]()

### Platform Variations

- **linux-64**: Uses standard x86_64 binaries. Includes configurations for MKL and OpenBLAS. [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_conda.lock:2]()
- **linux-aarch64**: Specifically for ARM64 runners. Note the use of `libgomp` and `libgcc-ng` specific to the aarch64 architecture. [build_tools/github/pymin_conda_forge_arm_linux-aarch64_conda.lock:2-10]()
- **win-64 / osx-64**: (Referenced in metadata) Target Windows and Intel macOS respectively.

## Specialized Configurations

### GPU and Array API Environment

The `pylatest_conda_forge_cuda_array-api_linux-64` environment is one of the most complex, integrating NVIDIA CUDA tools with the scikit-learn build.

- **Virtual Packages**: Versions are pinned based on the physical hardware of the CI runner (e.g., `__cuda: "12.8"`). [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_virtual_package_spec.yml:8-10]()
- **Backend Libraries**: Includes `cupy`, `pytorch-gpu`, and `cuvs`. [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_environment.yml:29-33]()
- **CUDA Toolchain**: Explicitly locks `cuda-nvcc-dev`, `cuda-cudart`, and `cuda-version-12.9`. [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_conda.lock:5-22]()

### Free-Threaded Python

The `pylatest_free_threaded` environment tests scikit-learn against the experimental Python 3.14 "no-GIL" build.
- **ABI**: Uses `python_abi-3.14-8_cp314t`. [build_tools/github/pylatest_free_threaded_linux-64_conda.lock:5]()
- **Packages**: Specifically installs `python-freethreading`. [build_tools/github/pylatest_free_threaded_linux-64_conda.lock:54]()

## Dependency Management and Versioning

### Minimum Dependencies

The core version constraints are maintained in `sklearn/_min_dependencies.py`. The update script imports these constants to generate the `pymin` (minimum version) environments.

Key minimums:
- `NUMPY_MIN_VERSION = "1.24.1"`
- `SCIPY_MIN_VERSION = "1.10.0"`
- `CYTHON_MIN_VERSION = "3.1.2"`

Sources: [sklearn/_min_dependencies.py:1-27]()

### Version Testing Strategy

Scikit-learn employs a dual-testing strategy:
1. **Minimum Testing**: `pymin_*` environments ensure compatibility with the oldest supported versions of dependencies. [build_tools/circle/doc_min_dependencies_linux-64_conda.lock:1-11]()
2. **Latest Testing**: `pylatest_*` environments ensure compatibility with the most recent releases and development versions (e.g., `scipy-dev`). [build_tools/github/pylatest_pip_scipy_dev_linux-64_conda.lock:1-5]()

## Implementation Flow: Environment Creation

The following diagram illustrates how a CI runner (like GitHub Actions) instantiates a build environment from the repository's configuration files.

```mermaid
sequenceDiagram
    participant Runner as CI Runner (e.g. GitHub)
    participant Script as create_gpu_environment.sh
    participant Conda as Conda/Miniforge
    participant Lock as pylatest_..._conda.lock

    Runner->>Script: Execute script
    Script->>Conda: Install Miniforge3-$(uname)-$(uname -m).sh
    Script->>Conda: conda activate base
    Script->>Lock: Read explicit URLs and hashes
    Conda->>Conda: create_conda_environment_from_lock_file
    Conda->>Runner: Environment 'sklearn' ready
```

Sources: [build_tools/github/create_gpu_environment.sh:6-28](), [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_conda.lock:1-5]()

## Update Workflow

Lock files must be updated periodically to incorporate security patches and new dependency releases.

1. **Automated Updates**: A GitHub Action runs `build_tools/update_environments_and_lock_files.py` weekly.
2. **Manual Updates**: Required when `sklearn/_min_dependencies.py` is modified.
3. **Conflict Resolution**: If a PR merge results in lock file conflicts, the `update_environments_and_lock_files.py` script should be re-run locally to regenerate the files.

Sources: [build_tools/update_environments_and_lock_files.py:1-38](), [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_environment.yml:1-3]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.binder/postBuild](.binder/postBuild)
- [.binder/requirements.txt](.binder/requirements.txt)
- [.binder/runtime.txt](.binder/runtime.txt)
- [.github/workflows/bot-lint-comment.yml](.github/workflows/bot-lint-comment.yml)
- [.github/workflows/check-changelog.yml](.github/workflows/check-changelog.yml)
- [.github/workflows/check-sdist.yml](.github/workflows/check-sdist.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/cuda-ci.yml](.github/workflows/cuda-ci.yml)
- [.github/workflows/emscripten.yml](.github/workflows/emscripten.yml)
- [.github/workflows/labeler-title-regex.yml](.github/workflows/labeler-title-regex.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/publish_pypi.yml](.github/workflows/publish_pypi.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [.github/workflows/update-lock-files.yml](.github/workflows/update-lock-files.yml)
- [.github/workflows/update_tracking_issue.yml](.github/workflows/update_tracking_issue.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [build_tools/github/build_minimal_windows_image.sh](build_tools/github/build_minimal_windows_image.sh)
- [build_tools/github/build_source.sh](build_tools/github/build_source.sh)
- [build_tools/github/check_build_trigger.sh](build_tools/github/check_build_trigger.sh)
- [build_tools/github/check_wheels.py](build_tools/github/check_wheels.py)
- [build_tools/github/repair_windows_wheels.sh](build_tools/github/repair_windows_wheels.sh)
- [build_tools/github/test_source.sh](build_tools/github/test_source.sh)
- [build_tools/github/test_windows_wheels.sh](build_tools/github/test_windows_wheels.sh)
- [build_tools/github/upload_anaconda.sh](build_tools/github/upload_anaconda.sh)
- [build_tools/github/vendor.py](build_tools/github/vendor.py)
- [build_tools/wheels/build_wheels.sh](build_tools/wheels/build_wheels.sh)

</details>



## Purpose and Scope

This document describes scikit-learn's Continuous Integration (CI) and Continuous Delivery (CD) infrastructure, which automatically tests code changes, builds documentation, and creates distribution packages. The CI/CD pipeline is primarily hosted on GitHub Actions, with specific jobs for linting, unit testing across a massive matrix of environments, documentation building, and wheel distribution.

For information about the build environment specifications and dependency management, see [Build Environments](7.2). For details about the testing framework itself, see [Testing Infrastructure](7.4). For the overall development workflow, see [Development Workflow & Contributing](7.5).

## CI/CD Architecture Overview

The scikit-learn CI/CD pipeline is integrated into the GitHub ecosystem, utilizing GitHub Actions for the majority of automation tasks.

```mermaid
graph TB
    subgraph "Code Changes"
        PR["Pull Request<br/>or Push to Branch"]
        CommitMsg["Commit Message<br/>with Markers"]
        Labels["GitHub Labels<br/>(e.g., 'CUDA CI')"]
    end
    
    subgraph "GitHub Actions: Unit Tests"
        GHALint["Job: lint<br/>(ruff, mypy, cython-lint)"]
        GHAMsg["Job: retrieve-commit-message"]
        GHATests["Job: unit-tests<br/>(Matrix: 20+ configs)"]
        GHACuda["Job: CUDA GPU<br/>(triggered by label)"]
    end
    
    subgraph "GitHub Actions: Delivery"
        GHAWheels["Workflow: Wheel builder<br/>(CIBW, nightly/release)"]
        GHAPublish["Workflow: Publish to PyPI<br/>(manual dispatch)"]
        GHALock["Workflow: Update lock files<br/>(scheduled)"]
    end
    
    subgraph "Outputs"
        TestResults["Test Results<br/>(JUnit XML)"]
        Coverage["Coverage Collection"]
        Artifacts["Wheels &<br/>Source Dist"]
    end
    
    PR --> GHALint
    PR --> GHAMsg
    Labels --> GHACuda
    CommitMsg --> GHAMsg
    
    GHAMsg --> GHATests
    GHALint --> GHATests
    GHATests --> TestResults
    GHATests --> Coverage
    
    GHAWheels --> Artifacts
    GHAPublish --> Artifacts
    GHALock --> PR
```

**Sources:** [.github/workflows/unit-tests.yml:1-113](), [.github/workflows/wheels.yml:1-46](), [.github/workflows/cuda-ci.yml:1-12]()

## CI Platforms and Responsibilities

### GitHub Actions (Unit Tests)

The `unit-tests.yml` workflow is the primary engine for verifying code correctness across platforms.

**Key Responsibilities:**
- **Linting:** Runs `ruff`, `mypy`, and `cython-lint` via `build_tools/linting.sh` [.github/workflows/unit-tests.yml:26-42]().
- **Matrix Testing:** Executes a matrix of environments including Linux (x86_64, ARM64), macOS (Intel, ARM64), and Windows [.github/workflows/unit-tests.yml:121-200]().
- **Dependency Variation:** Tests against minimum supported versions, latest versions, and specific BLAS backends (MKL, OpenBLAS, ATLAS) [.github/workflows/unit-tests.yml:128-185]().
- **Special Builds:** Includes configurations for `SCIPY_ARRAY_API=1`, `free-threaded` Python 3.13, and `pyodide` (WASM) [.github/workflows/unit-tests.yml:134-168]().

**Sources:** [.github/workflows/unit-tests.yml:113-200](), [.github/workflows/emscripten.yml:1-30]()

### GitHub Actions (Wheel Builder)

The `wheels.yml` workflow manages the creation of binary distributions using `cibuildwheel`.

**Capabilities:**
- **Platform Coverage:** Builds for Windows (AMD64, ARM64), Linux (x86_64, aarch64), and macOS (x86_64, arm64) [.github/workflows/wheels.yml:60-172]().
- **Python Support:** Builds for Python 3.11 through 3.14 (including experimental free-threaded `3.14t`) [.github/workflows/wheels.yml:64-171]().
- **Validation:** Uses `build_minimal_windows_image.sh` to verify that Windows wheels do not have hidden runtime dependencies by testing inside a clean Docker container [build_tools/github/build_minimal_windows_image.sh:12-42]().

**Sources:** [.github/workflows/wheels.yml:46-210](), [build_tools/github/build_minimal_windows_image.sh:1-50]()

## Commit Message Markers and Selection

The CI pipeline parses commit messages to modify execution behavior dynamically.

### Selected Test Execution
The `retrieve-selected-tests` job in `unit-tests.yml` allows developers to run specific tests with all random seeds by including a special block in the commit message [.github/workflows/unit-tests.yml:72-88]().

**Commit Message Format:**
```text
<title> [all random seeds]
test_name_1
test_name_2
```
This sets `SKLEARN_TESTS_GLOBAL_RANDOM_SEED="all"` for the specified tests [.github/workflows/unit-tests.yml:95-107]().

### Build Triggers
Workflows like `wheels.yml` and `emscripten.yml` use `check_build_trigger.sh` to determine if a full build is necessary for a PR, often looking for markers like `[cd build]` or `[pyodide]` [.github/workflows/wheels.yml:43](), [.github/workflows/emscripten.yml:52-57]().

**Sources:** [.github/workflows/unit-tests.yml:89-112](), [build_tools/github/check_build_trigger.sh:1-10]()

## Environment Management and Lock Files

The pipeline relies on a centralized system to ensure reproducible test environments.

```mermaid
graph TB
    subgraph "Input Space (Code)"
        UpdateScript["build_tools/update_environments_and_lock_files.py"]
        Metadata["build_metadata_list<br/>(Job Definitions)"]
    end

    subgraph "Process Space (Execution)"
        Workflow["Workflow: Update lock files"]
        CondaLock["conda-lock solver"]
    end

    subgraph "Output Space (Lock Files)"
        CondaFiles["build_tools/github/*.lock<br/>(Conda environments)"]
        PipFiles["build_tools/github/*_lock.txt<br/>(Pip environments)"]
    end

    UpdateScript --> Workflow
    Metadata --> UpdateScript
    Workflow --> CondaLock
    CondaLock --> CondaFiles
    CondaLock --> PipFiles
```

### Automated Updates
The `update-lock-files.yml` workflow runs weekly (Monday 05:00 UTC) to refresh all CI environment pins [.github/workflows/update-lock-files.yml:1-9](). It targets specific tags such as `main-ci`, `scipy-dev`, `free-threaded`, and `cuda` [.github/workflows/update-lock-files.yml:22-33]().

**Sources:** [.github/workflows/update-lock-files.yml:12-61](), [build_tools/update_environments_and_lock_files.py:1-100]()

## GPU and Specialized Testing

### CUDA CI
Specialized GPU tests are triggered by labeling a Pull Request with `CUDA CI` [.github/workflows/cuda-ci.yml:5-14]().
1. **Build:** A manylinux wheel is built [.github/workflows/cuda-ci.yml:20-27]().
2. **Test:** The wheel is installed on a runner with a GPU (group `cuda-gpu-runner-group`) [.github/workflows/cuda-ci.yml:33-41]().
3. **Execution:** Tests filtered by `-k 'cuda or cupy'` are run with `SCIPY_ARRAY_API=1` [.github/workflows/cuda-ci.yml:72]().

### Emscripten / Pyodide
Nightly and manual builds target WebAssembly (WASM). The `build_wasm_wheel` job uses `cibuildwheel` with the `pyodide` platform [.github/workflows/emscripten.yml:59-78]().

**Sources:** [.github/workflows/cuda-ci.yml:33-82](), [.github/workflows/emscripten.yml:1-58]()

## Distribution and Release Pipeline

### PyPI Publishing
The `publish_pypi.yml` workflow handles the final stage of delivery.
1. **Fetch:** Downloads wheels and source distributions from the `scikit-learn-wheels-staging` Anaconda repository [.github/workflows/publish_pypi.yml:28-37]().
2. **Verify:** Runs `check_wheels.py` to ensure the correct number of artifacts are present [.github/workflows/publish_pypi.yml:38-40]().
3. **Upload:** Uses `pypa/gh-action-pypi-publish` with Trusted Publishing (OIDC tokens) to push to TestPyPI or PyPI [.github/workflows/publish_pypi.yml:41-48]().

### Nightly Uploads
Development wheels are uploaded to `scientific-python-nightly-wheels` on Anaconda.org via `upload_anaconda.sh` [.github/workflows/emscripten.yml:102-107](), [build_tools/github/upload_anaconda.sh:6-13]().

**Sources:** [.github/workflows/publish_pypi.yml:1-49](), [build_tools/github/upload_anaconda.sh:1-22]()

## Integration with Issue Tracker

The CI/CD pipeline includes several workflows to automate repository maintenance:
- **Labeler:** Automatically labels PRs based on the title regex (e.g., prefixing `MAINT` or `ENH`) [.github/workflows/labeler-title-regex.yml:1-27]().
- **Changelog Check:** Uses `towncrier` to ensure PRs modifying test files include a changelog entry, unless the `No Changelog Needed` label is applied [.github/workflows/check-changelog.yml:5-37]().
- **Tracking Issue:** Updates a central tracking issue for CI failures to maintain visibility of flaky tests [.github/workflows/update_tracking_issue.yml:1-10]().

**Sources:** [.github/workflows/labeler-title-regex.yml:1-30](), [.github/workflows/check-changelog.yml:1-52]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_glmnet.py](benchmarks/bench_glmnet.py)
- [benchmarks/bench_plot_omp_lars.py](benchmarks/bench_plot_omp_lars.py)
- [benchmarks/bench_sgd_regression.py](benchmarks/bench_sgd_regression.py)
- [doc/computing/parallelism.rst](doc/computing/parallelism.rst)
- [doc/conftest.py](doc/conftest.py)
- [doc/sphinxext/allow_nan_estimators.py](doc/sphinxext/allow_nan_estimators.py)
- [examples/linear_model/plot_omp.py](examples/linear_model/plot_omp.py)
- [sklearn/conftest.py](sklearn/conftest.py)
- [sklearn/datasets/_samples_generator.py](sklearn/datasets/_samples_generator.py)
- [sklearn/datasets/_svmlight_format_fast.pyx](sklearn/datasets/_svmlight_format_fast.pyx)
- [sklearn/datasets/_svmlight_format_io.py](sklearn/datasets/_svmlight_format_io.py)
- [sklearn/datasets/tests/test_lfw.py](sklearn/datasets/tests/test_lfw.py)
- [sklearn/datasets/tests/test_samples_generator.py](sklearn/datasets/tests/test_samples_generator.py)
- [sklearn/datasets/tests/test_svmlight_format.py](sklearn/datasets/tests/test_svmlight_format.py)
- [sklearn/tests/test_common.py](sklearn/tests/test_common.py)
- [sklearn/tests/test_docstring_parameters.py](sklearn/tests/test_docstring_parameters.py)
- [sklearn/tests/test_public_functions.py](sklearn/tests/test_public_functions.py)
- [sklearn/tree/_export.py](sklearn/tree/_export.py)
- [sklearn/tree/tests/test_export.py](sklearn/tree/tests/test_export.py)
- [sklearn/utils/_test_common/instance_generator.py](sklearn/utils/_test_common/instance_generator.py)
- [sklearn/utils/_testing.py](sklearn/utils/_testing.py)
- [sklearn/utils/estimator_checks.py](sklearn/utils/estimator_checks.py)
- [sklearn/utils/tests/test_estimator_checks.py](sklearn/utils/tests/test_estimator_checks.py)
- [sklearn/utils/tests/test_testing.py](sklearn/utils/tests/test_testing.py)

</details>



## Purpose and Scope

This document describes scikit-learn's testing infrastructure, which ensures that all estimators comply with the scikit-learn API and maintain consistent behavior. The infrastructure includes automated checks for API compliance, docstring validation, parameter validation tests, and various testing utilities.

For information about the CI/CD pipeline that runs these tests, see [CI/CD Pipeline](#7.3). For parameter validation implementation, see [Parameter Validation System](#2.4). For estimator validation during runtime, see [Estimator Validation and Testing](#2.3).

---

## Overview of Testing Infrastructure

The testing infrastructure consists of four main components:

1.  **Common estimator tests** - Automated tests that run on all estimators to verify API compliance.
2.  **Docstring validation** - Tests that ensure documentation follows `numpydoc` standards and matches the code signature.
3.  **Parameter validation tests** - Automated generation of valid and invalid parameters to test the `_parameter_constraints` system.
4.  **Testing utilities** - Helper functions and fixtures for writing robust, platform-independent tests.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Test Entry Points"
        TestCommon["test_common.py<br/>test_estimators()"]
        TestDocstrings["test_docstring_parameters.py<br/>test_docstring_parameters()"]
        TestPublicFunc["test_public_functions.py<br/>_check_function_param_validation()"]
    end
    
    subgraph "Core Infrastructure"
        EstimatorChecks["estimator_checks.py<br/>check_estimator()<br/>parametrize_with_checks()"]
        ChecksGenerator["_yield_all_checks()"]
        InstanceGen["instance_generator.py<br/>_tested_estimators()"]
    end
    
    subgraph "Check Categories"
        APIChecks["API Checks<br/>check_estimator_cloneable<br/>check_fit_score_takes_y"]
        DataChecks["Data Checks<br/>check_estimators_dtypes<br/>check_estimators_nan_inf"]
        TypeChecks["Type-Specific Checks<br/>_yield_classifier_checks<br/>_yield_regressor_checks"]
    end
    
    subgraph "Validation & Utilities"
        NumpyDoc["numpydoc.docscrape<br/>Docstring parsing"]
        TestingUtils["_testing.py<br/>ignore_warnings()<br/>assert_allclose()"]
        ParamVal["_param_validation.py<br/>generate_invalid_param_val()"]
    end
    
    TestCommon --> EstimatorChecks
    TestCommon --> InstanceGen
    EstimatorChecks --> ChecksGenerator
    ChecksGenerator --> APIChecks
    ChecksGenerator --> DataChecks
    ChecksGenerator --> TypeChecks
    
    TestDocstrings --> NumpyDoc
    TestPublicFunc --> ParamVal
    
    TestCommon --> TestingUtils
    APIChecks --> TestingUtils
```

**Sources:** [sklearn/tests/test_common.py:1-60](), [sklearn/utils/estimator_checks.py:1-110](), [sklearn/tests/test_docstring_parameters.py:76-165]()

---

## Common Estimator Tests

### Test Entry Point

The main entry point for common estimator tests is `test_estimators` in `test_common.py`. It uses the `parametrize_with_checks` decorator to discover and run all relevant checks on all estimators found via `all_estimators`.

```mermaid
graph LR
    AllEst["all_estimators()<br/>Discovery"] --> TestedEst["_tested_estimators()<br/>Filters instances"]
    TestedEst --> ParamWithChecks["@parametrize_with_checks<br/>Pytest generator"]
    
    ParamWithChecks --> TestEst["test_estimators(estimator, check)"]
    
    ExpFail["_get_expected_failed_checks()<br/>XFail mapping"] --> ParamWithChecks
    
    TestEst --> Ignore["ignore_warnings()<br/>Convergence/Future warnings"]
    Ignore --> Exec["check(estimator)<br/>Run specific check"]
```

**Key Components:**

| Component | File | Purpose |
|-----------|------|---------|
| `test_estimators` | [sklearn/tests/test_common.py:116-121]() | Main test function executing checks on instances. |
| `parametrize_with_checks` | [sklearn/utils/estimator_checks.py:58-59]() | Pytest decorator generating (estimator, check) pairs. |
| `_tested_estimators` | [sklearn/utils/_test_common/instance_generator.py:37-39]() | Yields configured estimator instances for testing. |
| `_get_expected_failed_checks` | [sklearn/utils/_test_common/instance_generator.py:44-45]() | Returns a dictionary of checks expected to fail per estimator. |

**Sources:** [sklearn/tests/test_common.py:112-123](), [sklearn/utils/estimator_checks.py:126-215]()

---

## Types of Checks

### API Compliance Checks (`_yield_api_checks`)

These checks verify the fundamental scikit-learn API contract:

*   **`check_no_attributes_set_in_init`**: Ensures `__init__` only performs simple assignment and does not fit data [sklearn/utils/estimator_checks.py:144]().
*   **`check_estimators_fit_returns_self`**: Validates that the `fit` method returns the estimator instance [sklearn/utils/estimator_checks.py:148]().
*   **`check_estimators_unfitted`**: Verifies that methods like `predict` or `transform` raise `NotFittedError` before fitting [sklearn/utils/estimator_checks.py:151]().
*   **`check_n_features_in_after_fitting`**: Checks that the `n_features_in_` attribute is correctly set after fitting [sklearn/utils/estimator_checks.py:153]().

### Data Handling Checks (`_yield_checks`)

These checks verify robust handling of various data formats:

*   **`check_estimators_nan_inf`**: Ensures informative error messages when input contains `NaN` or `infinity` (unless the estimator explicitly allows them via tags) [sklearn/utils/estimator_checks.py:189]().
*   **`check_estimator_sparse_matrix`**: Validates support for `scipy.sparse` matrices if the estimator claims sparse support [sklearn/utils/estimator_checks.py:200]().
*   **`check_estimators_pickle`**: Ensures estimators can be serialized and maintain state after unpickling [sklearn/utils/estimator_checks.py:204]().
*   **`_yield_array_api_checks`**: Tests compatibility with the Array API (e.g., CuPy, PyTorch) for dispatch-enabled estimators [sklearn/utils/estimator_checks.py:207]().

### Type-Specific Checks

Specific generators exist for different estimator categories:
*   **Classifiers**: `_yield_classifier_checks` (e.g., multiclass support, probability consistency) [sklearn/utils/estimator_checks.py:216]().
*   **Regressors**: `_yield_regressor_checks` (e.g., handling of integer targets) [sklearn/utils/estimator_checks.py:255]().
*   **Transformers**: `_yield_transformer_checks` (e.g., `get_feature_names_out` consistency) [sklearn/utils/estimator_checks.py:277]().

**Sources:** [sklearn/utils/estimator_checks.py:126-300]()

---

## Docstring Validation

The `test_docstring_parameters` test ensures that the `Parameters` and `Attributes` sections of docstrings match the actual code implementation.

```mermaid
graph TB
    subgraph "Docstring Discovery"
        PublicMods["PUBLIC_MODULES<br/>Walk sklearn package"]
        GetCls["inspect.getmembers(module, isclass)"]
        GetFunc["inspect.getmembers(module, isfunction)"]
    end
    
    subgraph "Validation Logic"
        DocScrape["numpydoc.docscrape.ClassDoc"]
        CheckParams["check_docstring_parameters(func, doc)"]
        MatchSig["inspect.signature(func)"]
    end
    
    PublicMods --> GetCls & GetFunc
    GetCls --> DocScrape
    DocScrape --> CheckParams
    MatchSig --> CheckParams
    CheckParams --> Error["AssertionError if mismatch"]
```

**Implementation Details:**
*   **Exclusions**: Private methods (starting with `_`), abstract classes, and deprecated entities are skipped [sklearn/tests/test_docstring_parameters.py:102-114]().
*   **Method Handling**: Specifically checks `__init__`, `fit`, `predict`, and other standard methods for parameter consistency [sklearn/tests/test_docstring_parameters.py:117-142]().
*   **`y=None` Pattern**: For methods where `y` is `None` by default (like `fit` in transformers), the validation logic allows the docstring to omit or describe it as optional [sklearn/tests/test_docstring_parameters.py:137-140]().

**Sources:** [sklearn/tests/test_docstring_parameters.py:76-165](), [sklearn/utils/_testing.py:26]()

---

## Parameter Validation Infrastructure

The testing infrastructure includes a system to automatically verify the `_parameter_constraints` defined in estimators and public functions.

### Function Parameter Validation (`test_public_functions.py`)

This suite iterates over `PARAM_VALIDATION_FUNCTION_LIST` to ensure that every parameter has a constraint and that invalid inputs trigger `InvalidParameterError`.

```mermaid
graph LR
    FuncList["PARAM_VALIDATION_FUNCTION_LIST"] --> FuncInfo["_get_func_info()<br/>Extract signature"]
    FuncInfo --> ValidGen["generate_valid_param()<br/>Create baseline call"]
    ValidGen --> InvalidGen["generate_invalid_param_val()<br/>Create bad input"]
    
    InvalidGen --> TestCall["func(**bad_params)"]
    TestCall --> AssertErr["pytest.raises(InvalidParameterError)"]
```

**Key Utilities:**
*   **`generate_valid_param`**: Uses constraints to create a value that should pass validation [sklearn/tests/test_public_functions.py:51]().
*   **`generate_invalid_param_val`**: Creates a value that specifically violates a given constraint (e.g., a float for an `Integral` interval) [sklearn/tests/test_public_functions.py:113]().

**Sources:** [sklearn/tests/test_public_functions.py:39-130](), [sklearn/utils/_param_validation.py:10-13]()

---

## Testing Utilities (`sklearn.utils._testing`)

Scikit-learn provides specialized utilities to handle common testing patterns:

| Utility | Purpose | Source |
|---------|---------|--------|
| `ignore_warnings` | Decorator/Context manager to suppress specific warning categories without affecting global state. | [sklearn/utils/_testing.py:73-114]() |
| `assert_allclose` | A dtype-aware wrapper around `numpy.testing.assert_allclose` that adjusts tolerances based on `float32` vs `float64`. | [sklearn/utils/_testing.py:174-219]() |
| `set_random_state` | Recursively sets the `random_state` attribute of an estimator and all its sub-estimators. | [sklearn/utils/_testing.py:107]() |
| `create_memmap_backed_data` | Utility to create memory-mapped arrays for testing out-of-core or read-only data handling. | [sklearn/utils/_testing.py:104]() |
| `_convert_container` | Converts data between `numpy`, `pandas`, `list`, and various sparse formats for testing container-agnostic code. | [sklearn/utils/tests/test_testing.py:13]() |

**Sources:** [sklearn/utils/_testing.py:1-70](), [sklearn/utils/tests/test_testing.py:1-46]()

---

## ASV Benchmarks

Benchmarks are located in the `benchmarks/` directory and use Airspeed Velocity (ASV) to track performance regressions.

*   **Execution**: Benchmarks are run separately from the main test suite to avoid slowing down CI.
*   **Scope**: Covers common operations like `fit` and `predict` for core algorithms (e.g., SGD, OMP, GLMNet) [benchmarks/bench_sgd_regression.py:1](), [benchmarks/bench_plot_omp_lars.py:1]().

**Sources:** [benchmarks/bench_sgd_regression.py:1-10](), [benchmarks/bench_plot_omp_lars.py:1-10]()

---

## Instance Generation and Customization

Estimators are not tested with default parameters if they are too slow. The `INIT_PARAMS` dictionary in `instance_generator.py` provides optimized settings for the test suite.

*   **Speed Optimization**: Iterative algorithms (e.g., `SGDClassifier`, `KMeans`) are often set with `max_iter=5` or `n_estimators=5` to ensure the common tests complete quickly [sklearn/utils/_test_common/instance_generator.py:198-210]().
*   **Dataset Variety**: `_yield_instances_for_check` generates multiple instances if an estimator has significantly different modes of operation (e.g., `DummyClassifier` with different strategies) [sklearn/utils/_test_common/instance_generator.py:217]().

**Sources:** [sklearn/utils/_test_common/instance_generator.py:195-232]()

---

# Page: Development Workflow & Contributing

# Development Workflow & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/doc_improvement.yml](.github/ISSUE_TEMPLATE/doc_improvement.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.rst](README.rst)
- [build_tools/circle/build_doc.sh](build_tools/circle/build_doc.sh)
- [build_tools/circle/doc_environment.yml](build_tools/circle/doc_environment.yml)
- [build_tools/circle/doc_min_dependencies_environment.yml](build_tools/circle/doc_min_dependencies_environment.yml)
- [build_tools/get_comment.py](build_tools/get_comment.py)
- [build_tools/linting.sh](build_tools/linting.sh)
- [build_tools/update_environments_and_lock_files.py](build_tools/update_environments_and_lock_files.py)
- [doc/Makefile](doc/Makefile)
- [doc/conf.py](doc/conf.py)
- [doc/developers/bug_triaging.rst](doc/developers/bug_triaging.rst)
- [doc/developers/contributing.rst](doc/developers/contributing.rst)
- [doc/developers/develop.rst](doc/developers/develop.rst)
- [doc/developers/development_setup.rst](doc/developers/development_setup.rst)
- [doc/developers/maintainer.rst.template](doc/developers/maintainer.rst.template)
- [doc/developers/misc_info.rst](doc/developers/misc_info.rst)
- [doc/developers/tips.rst](doc/developers/tips.rst)
- [doc/install.rst](doc/install.rst)
- [doc/support.rst](doc/support.rst)
- [doc/whats_new/_contributors.rst](doc/whats_new/_contributors.rst)
- [maint_tools/bump-dependencies-versions.py](maint_tools/bump-dependencies-versions.py)
- [pyproject.toml](pyproject.toml)
- [sklearn/_min_dependencies.py](sklearn/_min_dependencies.py)

</details>



## Purpose and Scope

This page documents the step-by-step workflow for contributing code and documentation to scikit-learn, from initial setup through pull request submission. It covers the complete development cycle including environment setup, local development practices, pre-commit hooks, and the pull request process.

For information about:
- Dependency specifications and version policies, see [Installation and Dependency Management](#7.1)
- Build environment configuration and lock files, see [Build Environments](#7.2)
- CI/CD pipeline details and job configurations, see [CI/CD Pipeline](#7.3)
- Testing framework and validation system, see [Testing Infrastructure](#7.4)
- Documentation build system, see [Documentation System](#7.6)

---

## Overview: Complete Development Lifecycle

```mermaid
graph TB
    Fork["Fork scikit-learn/scikit-learn<br/>on GitHub"]
    Clone["git clone<br/>your fork locally"]
    Setup["conda/pip install<br/>dependencies"]
    Editable["pip install --editable .<br/>Build with meson-python"]
    PreCommit["pre-commit install<br/>Setup hooks"]
    
    Branch["git checkout -b<br/>my_feature"]
    Code["Edit .py/.pyx files<br/>Develop changes"]
    Test["pytest<br/>Run relevant tests"]
    Add["git add<br/>Stage changes"]
    Commit["git commit<br/>Triggers pre-commit"]
    
    PreCommitCheck{"pre-commit<br/>passes?"}
    Fix["Fix linting issues<br/>Re-stage"]
    Push["git push origin<br/>my_feature"]
    
    PR["Create Pull Request<br/>on GitHub"]
    CICheck["CI runs tests<br/>Azure/Circle/Actions"]
    Review["Code review<br/>by maintainers"]
    Merge["Squash and merge"]
    
    Fork --> Clone
    Clone --> Setup
    Setup --> Editable
    Editable --> PreCommit
    PreCommit --> Branch
    
    Branch --> Code
    Code --> Test
    Test --> Add
    Add --> Commit
    Commit --> PreCommitCheck
    PreCommitCheck -->|No| Fix
    Fix --> Add
    PreCommitCheck -->|Yes| Push
    
    Push --> PR
    PR --> CICheck
    CICheck --> Review
    Review --> Merge
    
    style Fork fill:#e1f5ff
    style PreCommit fill:#ffe1e1
    style Commit fill:#ffe1e1
    style PR fill:#e1ffe1
```

**Sources:** [doc/developers/contributing.rst:236-350]()

---

## Development Environment Setup

### Forking and Cloning Repository

The contribution process begins by creating a personal fork on GitHub and cloning it locally.

```mermaid
graph LR
    Upstream["scikit-learn/scikit-learn<br/>(upstream repository)"]
    Fork["YourLogin/scikit-learn<br/>(your fork on GitHub)"]
    Local["Local clone<br/>on your machine"]
    
    Upstream -->|"1. Click 'Fork' button"| Fork
    Fork -->|"2. git clone"| Local
    Local -->|"3. git remote add upstream"| Upstream
    
    style Upstream fill:#e1f5ff
    style Fork fill:#fff5e1
    style Local fill:#e1ffe1
```

**Key commands:**

```bash
# Clone your fork
git clone https://github.com/YourLogin/scikit-learn.git
cd scikit-learn

# Add upstream remote for synchronization
git remote add upstream https://github.com/scikit-learn/scikit-learn.git

# Verify remotes
git remote -v
```

The `upstream` remote allows pulling the latest changes from the main repository to keep your fork synchronized.

**Sources:** [doc/developers/contributing.rst:236-266](), [README.rst:119-130]()

---

### Installing Dependencies

Dependencies are managed in `sklearn/_min_dependencies.py` and categorized by tags like `build`, `install`, `tests`, and `docs`.

| Package Category | Examples | Purpose |
|-----------------|----------|---------|
| **Build tools** | `meson-python`, `ninja`, `cython` | Compile Cython extensions [sklearn/_min_dependencies.py:28-29]() |
| **Core deps** | `numpy`, `scipy`, `joblib`, `threadpoolctl` | Runtime dependencies [sklearn/_min_dependencies.py:23-27]() |
| **Testing** | `pytest`, `pytest-cov`, `ruff`, `mypy` | Run test suite and linting [sklearn/_min_dependencies.py:36-42]() |
| **Documentation**| `sphinx`, `numpydoc`, `sphinx-gallery` | Build documentation [sklearn/_min_dependencies.py:46-49]() |

**Automated Environment Updates:**
The script `build_tools/update_environments_and_lock_files.py` is used to generate CI environment files and lock files from these definitions. It handles both `conda` environment.yml and `pip` requirements.txt files [build_tools/update_environments_and_lock_files.py:1-38]().

**Sources:** [sklearn/_min_dependencies.py:22-62](), [pyproject.toml:46-97](), [build_tools/update_environments_and_lock_files.py:60-85]()

---

### Editable Installation with meson-python

Scikit-learn uses `meson-python` as its build backend [pyproject.toml:101](). An editable installation allows code changes to take effect without reinstalling.

```bash
pip install --editable . --verbose --no-build-isolation \
  --config-settings=compile-args="-j 3"
```

**Installation flags explained:**

| Flag | Purpose |
|------|---------|
| `--editable` | Install in editable mode (imports rebuild as needed) |
| `--verbose` | Show detailed build output |
| `--no-build-isolation` | Use current environment packages (faster) |
| `--config-settings=compile-args="-j 3"` | Parallel compilation (e.g., for CI) [build_tools/circle/build_doc.sh:198]() |

**Sources:** [pyproject.toml:100-110](), [build_tools/circle/build_doc.sh:198]()

---

## Pre-commit Hook System

### Installation and Configuration

Pre-commit hooks automatically validate code before each commit. The configuration is defined in [.pre-commit-config.yaml]().

```mermaid
graph TB
    GitCommit["git commit"]
    PreCommitTrigger["Pre-commit hooks<br/>triggered automatically"]
    
    RuffCheck["ruff-check<br/>Linting rules"]
    RuffFormat["ruff-format<br/>Code formatting"]
    MypyCheck["mypy<br/>Type checking"]
    CythonLint["cython-lint<br/>Ban relative imports"]
    TrailingWS["trailing-whitespace"]
    EndOfFile["end-of-file-fixer"]
    
    Success{"All checks<br/>pass?"}
    CommitComplete["Commit created"]
    CommitAbort["Commit aborted<br/>Fix issues and retry"]
    
    GitCommit --> PreCommitTrigger
    PreCommitTrigger --> RuffCheck
    PreCommitTrigger --> RuffFormat
    PreCommitTrigger --> MypyCheck
    PreCommitTrigger --> CythonLint
    PreCommitTrigger --> TrailingWS
    PreCommitTrigger --> EndOfFile
    
    RuffCheck --> Success
    RuffFormat --> Success
    MypyCheck --> Success
    CythonLint --> Success
    TrailingWS --> Success
    EndOfFile --> Success
    
    Success -->|Yes| CommitComplete
    Success -->|No| CommitAbort
    
    style PreCommitTrigger fill:#ffe1e1
    style CommitAbort fill:#ffcccc
```

**Sources:** [.pre-commit-config.yaml:1-50]()

---

### Ruff and Linting Configuration

Ruff is the primary linter and formatter, configured in [pyproject.toml:134-220]().

- **Line length**: 88 characters [pyproject.toml:135]()
- **Copyright headers**: Enforced via `CPY001`. Notice regex: `\#\ Authors:\ The\ scikit\-learn\ developers\\\r?\\\n\#\ SPDX\-License\-Identifier:\ BSD\-3\-Clause` [pyproject.toml:195]()
- **Import sorting**: Enforces absolute imports via `TID252` (ban-relative-imports) [pyproject.toml:198]()
- **Exclusions**: `sklearn/externals`, `build`, `doc/_build`, and generated example folders are ignored [pyproject.toml:136-151]()

**Sources:** [pyproject.toml:134-220](), [.pre-commit-config.yaml:9-16]()

---

## Development Workflow

### Branch Management

Always work in feature branches. The `main` branch should be kept synchronized with `upstream/main`.

**Standard workflow commands:**

```bash
# Synchronize main with upstream
git checkout main
git fetch upstream
git merge upstream/main

# Create feature branch
git checkout -b my_feature

# Make changes, stage, and commit
git add modified_files
git commit  # Pre-commit hooks run here
```

**Sources:** [doc/developers/contributing.rst:279-324]()

---

### Resolving Lock File Conflicts

Lock files (e.g., `build_tools/github/lint_lock.txt`) are auto-generated. During a merge conflict:

1. Accept the version from `upstream/main` for all lock files.
2. Run the update script to regenerate them correctly.

```bash
python build_tools/update_environments_and_lock_files.py
```

**Sources:** [build_tools/update_environments_and_lock_files.py:1-38]()

---

## Pull Request Process

### Creating a Pull Request

After pushing your feature branch, create a PR targeting `main`. PRs should include a descriptive title as it becomes the squash-merge commit message.

**CI Commit Markers:**
Markers in the latest commit message control CI behavior:

| Marker | Action | Source |
|--------|--------|--------|
| `[doc skip]` | Skip documentation build | [build_tools/circle/build_doc.sh:58]() |
| `[doc quick]` | Build docs without plotting examples | [build_tools/circle/build_doc.sh:63]() |
| `[doc build]` | Force full documentation build | [build_tools/circle/build_doc.sh:68]() |

**Sources:** [build_tools/circle/build_doc.sh:46-77]()

---

### Automated Contributions Policy

Scikit-learn is **selective** regarding new features and has strict rules for AI-generated content.

- **Human Judgment**: Opening a PR requires contextual understanding and familiarity with project goals [doc/developers/contributing.rst:10-12]().
- **AI Tools**: Do not generate PRs using AI unless you have manually reviewed all changes and can explain the rationale [doc/developers/contributing.rst:13-18]().
- **Shallow PRs**: Exploratory or automated PRs without evaluation create unnecessary work for maintainers and will not be accepted [doc/developers/contributing.rst:19-20]().

**Sources:** [doc/developers/contributing.rst:7-23](), [doc/developers/contributing.rst:151-171]()

---

## Local Testing Strategies

### Targeted Test Execution

Use `pytest` to validate changes. The configuration in `pyproject.toml` sets the test path to `sklearn` and disables warnings by default [pyproject.toml:112-119]().

```bash
# Run tests for a specific module
pytest sklearn/linear_model/tests/test_logistic.py

# Run tests matching a keyword
pytest -k "LogisticRegression"

# Run doctests in a specific file
pytest --doctest-modules sklearn/linear_model/_logistic.py
```

**Sources:** [pyproject.toml:112-132](), [README.rst:140-144]()

### CI/CD Workflow Integration

The CI pipeline consists of several stages defined in `.circleci/config.yml`:
1. **lint**: Runs `build_tools/linting.sh` using dependencies from `build_tools/github/lint_lock.txt` [.circleci/config.yml:4-16]().
2. **doc**: Builds documentation. Fails if warnings are generated (`SKLEARN_WARNINGS_AS_ERRORS: '1'`) [.circleci/config.yml:55-66]().
3. **deploy**: Pushes documentation to the website if on the `main` branch [.circleci/config.yml:98-114]().

**Sources:** [.circleci/config.yml:1-129](), [build_tools/circle/build_doc.sh:137-157]()

---

### Key File Locations

| Purpose | File Path |
|---------|-----------|
| **Min Dependencies** | [sklearn/_min_dependencies.py]() |
| **Build Configuration** | [pyproject.toml]() |
| **Pre-commit Hooks** | [.pre-commit-config.yaml]() |
| **CI Configuration** | [.circleci/config.yml]() |
| **Doc Build Script** | [build_tools/circle/build_doc.sh]() |
| **Environment Updater**| [build_tools/update_environments_and_lock_files.py]() |

**Sources:** Multiple files as listed in table.

---

# Page: Documentation System

# Documentation System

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
- [doc/api_reference.py](doc/api_reference.py)
- [doc/conf.py](doc/conf.py)
- [doc/developers/contributing.rst](doc/developers/contributing.rst)
- [doc/developers/cython.rst](doc/developers/cython.rst)
- [doc/developers/develop.rst](doc/developers/develop.rst)
- [doc/developers/index.rst](doc/developers/index.rst)
- [doc/developers/maintainer.rst.template](doc/developers/maintainer.rst.template)
- [doc/developers/performance.rst](doc/developers/performance.rst)
- [doc/developers/tips.rst](doc/developers/tips.rst)
- [doc/install.rst](doc/install.rst)
- [doc/whats_new/_contributors.rst](doc/whats_new/_contributors.rst)
- [maint_tools/bump-dependencies-versions.py](maint_tools/bump-dependencies-versions.py)
- [pyproject.toml](pyproject.toml)
- [sklearn/__check_build/__init__.py](sklearn/__check_build/__init__.py)
- [sklearn/_build_utils/__init__.py](sklearn/_build_utils/__init__.py)
- [sklearn/_min_dependencies.py](sklearn/_min_dependencies.py)
- [sklearn/utils/_fast_dict.pxd](sklearn/utils/_fast_dict.pxd)
- [sklearn/utils/_fast_dict.pyx](sklearn/utils/_fast_dict.pyx)
- [sklearn/utils/_openmp_helpers.pxd](sklearn/utils/_openmp_helpers.pxd)
- [sklearn/utils/_openmp_helpers.pyx](sklearn/utils/_openmp_helpers.pyx)
- [sklearn/utils/arrayfuncs.pyx](sklearn/utils/arrayfuncs.pyx)
- [sklearn/utils/murmurhash.pxd](sklearn/utils/murmurhash.pxd)
- [sklearn/utils/murmurhash.pyx](sklearn/utils/murmurhash.pyx)
- [sklearn/utils/tests/test_arrayfuncs.py](sklearn/utils/tests/test_arrayfuncs.py)
- [sklearn/utils/tests/test_fast_dict.py](sklearn/utils/tests/test_fast_dict.py)
- [sklearn/utils/tests/test_murmurhash.py](sklearn/utils/tests/test_murmurhash.py)

</details>



This document describes scikit-learn's documentation build system, which generates the project's website, API reference, user guides, and example galleries. The system uses Sphinx as its foundation, integrating specialized extensions to transform source code, reStructuredText (RST) files, and executable Python examples into interactive documentation.

## Overview and Architecture

Scikit-learn's documentation system is built around **Sphinx** with extensions that process docstrings, executable scripts, and static guides. A critical component is the **docstring validation system** that enforces standards across all public APIs. The system produces HTML documentation, example galleries, and interactive Jupyter notebooks.

### Documentation System Architecture

```mermaid
graph TB
    subgraph "Source Content"
        RST["RST Files<br/>doc/*.rst"]
        Docstrings["Python Docstrings<br/>sklearn/**/*.py"]
        Examples["Example Scripts<br/>examples/**/*.py"]
        API["API Reference Config<br/>doc/api_reference.py"]
    end
    
    subgraph "Validation Layer"
        TestDocstrings["test_docstrings.py<br/>numpydoc validation"]
        TestParams["test_docstring_parameters.py<br/>Parameter consistency"]
        CheckFunc["check_docstring_parameters<br/>sklearn/utils/_testing.py"]
    end
    
    subgraph "Build System"
        SphinxConf["doc/conf.py<br/>Sphinx configuration"]
        SphinxGallery["sphinx-gallery<br/>Example generation"]
        Autodoc["sphinx.ext.autodoc<br/>API docs from code"]
        NumpyDoc["numpydoc<br/>NumPy-style parsing"]
    end
    
    subgraph "Output Formats"
        HTML["HTML Documentation<br/>doc/_build/html/"]
        Notebooks["Jupyter Notebooks<br/>.ipynb files"]
        Downloads["Downloadable Examples<br/>Python scripts"]
    end
    
    Docstrings --> TestDocstrings
    Docstrings --> TestParams
    TestDocstrings --> CheckFunc
    TestParams --> CheckFunc
    
    RST --> SphinxConf
    Docstrings --> Autodoc
    Examples --> SphinxGallery
    API --> Autodoc
    
    Autodoc --> NumpyDoc
    NumpyDoc --> HTML
    SphinxConf --> HTML
    SphinxGallery --> HTML
    SphinxGallery --> Notebooks
    SphinxGallery --> Downloads
```

Sources: `[doc/conf.py:56-78]()`, `[sklearn/utils/_testing.py:479-624]()`, `[doc/developers/contributing.rst:727-753]()`

## Docstring Standards and Validation

Scikit-learn enforces strict docstring standards using the `numpydoc` format. All public APIs are automatically validated through the test suite to ensure consistency between code signatures and documentation.

### Validation System Components

```mermaid
graph TB
    subgraph "Test Infrastructure"
        TestDocstrings["test_docstrings.py<br/>pytest test module"]
        TestParams["test_docstring_parameters.py<br/>Parameter validation"]
        AllEstimators["all_estimators()<br/>Discovery function"]
        AllFunctions["all_functions()<br/>Public functions"]
    end
    
    subgraph "Validation Logic"
        CheckParams["check_docstring_parameters()<br/>sklearn/utils/_testing.py"]
        GetArgs["_get_args()<br/>Extract function signature"]
        NumpyValidate["numpydoc.validate.validate()<br/>External validator"]
    end
    
    subgraph "Validation Checks"
        ParamMatch["Parameter name matching<br/>Signature vs docstring"]
        TypeSpec["Type specification format<br/>e.g. 'param : type'"]
        Sections["Required sections<br/>Parameters, Returns"]
    end
    
    TestDocstrings --> CheckParams
    TestParams --> CheckParams
    CheckParams --> GetArgs
    CheckParams --> NumpyValidate
    NumpyValidate --> ParamMatch
    NumpyValidate --> TypeSpec
    NumpyValidate --> Sections
```

Sources: `[sklearn/utils/_testing.py:479-624]()`, `[doc/conf.py:59-62]()`

### Docstring Format Requirements

The documentation build configuration in `doc/conf.py` specifies how `numpydoc` handles class members and inherited methods:
- `numpydoc_show_class_members` is set to `False` to delegate member display to custom sidebar overrides `[doc/conf.py:112-114]()`.
- The system supports `plot::` directives for examples containing matplotlib imports `[doc/conf.py:99-102]()`.

**Ignored Error Codes** (via `sklearn/utils/_testing.py` logic):
- `RT02`: First line of Returns can contain object name.
- `GL01`: Summary line can be on the same line as opening quotes.
- `PR02`: Properties may have undocumented parameters.

Sources: `[doc/conf.py:99-117]()`, `[sklearn/utils/_testing.py:479-500]()`

## Documentation Dependencies

The documentation system requires specific package versions defined in `pyproject.toml` and `sklearn/_min_dependencies.py`.

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| `sphinx` | 7.3.7 | Core documentation engine `[sklearn/_min_dependencies.py:46]()` |
| `sphinx-gallery` | 0.17.1 | Example gallery generation `[sklearn/_min_dependencies.py:48]()` |
| `numpydoc` | 1.2.0 | NumPy docstring parsing `[sklearn/_min_dependencies.py:49]()` |
| `pydata-sphinx-theme` | 0.15.3 | HTML theme `[sklearn/_min_dependencies.py:57]()` |
| `sphinx-copybutton` | 0.5.2 | Copy button for code blocks `[sklearn/_min_dependencies.py:47]()` |
| `sphinx-design` | 0.6.0 | Design elements (tabs, dropdowns) `[sklearn/_min_dependencies.py:56]()` |

Sources: `[pyproject.toml:52-73]()`, `[sklearn/_min_dependencies.py:22-62]()`

## Build System and Automation

### CI Documentation Build Logic

The build process for documentation is managed by `build_tools/circle/build_doc.sh`. It uses commit message markers to determine the build depth:

- **Markers**:
    - `[doc skip]`: Skips the documentation build `[build_tools/circle/build_doc.sh:58-62]()`.
    - `[doc quick]`: Performs a build without executing example plots (`html-noplot`) `[build_tools/circle/build_doc.sh:63-67]()`.
    - `[doc build]`: Forces a full build even if not on the main branch `[build_tools/circle/build_doc.sh:68-72]()`.

- **Incremental Logic**:
    The script `build_doc.sh` detects modified example files (e.g., `examples/plot_*.py`) and passes an `EXAMPLES_PATTERN` to Sphinx to rebuild only the affected sections `[build_tools/circle/build_doc.sh:86-135]()`.

Sources: `[build_tools/circle/build_doc.sh:5-157]()`, `[doc/conf.py:176-182]()`

### Sphinx Configuration

The main configuration file `doc/conf.py` manages:
- **Extensions**: Includes `sphinx.ext.autodoc`, `sphinx_gallery.gen_gallery`, and custom extensions like `allow_nan_estimators` `[doc/conf.py:56-78]()`.
- **Plotting**: Configures matplotlib output formats to `png` and includes source links `[doc/conf.py:103-109]()`.
- **Version Management**: Uses `sklearn.externals._packaging.version` to parse and display the current version `[doc/conf.py:153-163]()`.

Sources: `[doc/conf.py:56-163]()`

## Example Gallery System

The `sphinx-gallery` extension converts scripts in `examples/` into rich HTML pages.

### Example Processing Flow

```mermaid
graph LR
    subgraph "Input"
        Script["examples/plot_*.py"]
    end
    
    subgraph "Processing (sphinx-gallery)"
        Execute["Execute Python Code"]
        Capture["Capture Stdout/Stderr"]
        SavePlots["Save Matplotlib Figures"]
        GenerateNB["Generate .ipynb"]
    end
    
    subgraph "Output"
        HTML["Gallery HTML Page"]
        Thumb["Thumbnail Image"]
        NBLink["Download Notebook"]
    end
    
    Script --> Execute
    Execute --> Capture
    Execute --> SavePlots
    SavePlots --> Thumb
    Capture --> HTML
    SavePlots --> HTML
    Execute --> GenerateNB
    GenerateNB --> NBLink
```

The configuration in `doc/conf.py` integrates Plotly for interactive renderings if available `[doc/conf.py:41-50]()`.

Sources: `[doc/conf.py:33-50]()`, `[build_tools/circle/build_doc.sh:86-135]()`

## Documentation Testing

Documentation is tested via three primary methods:
1. **Docstring Validation**: `sklearn/tests/test_docstrings.py` and `sklearn/tests/test_docstring_parameters.py` ensure `numpydoc` compliance `[sklearn/_min_dependencies.py:49]()`.
2. **Doctests**: Integrated into the `pytest` suite via `doctest_optionflags` in `pyproject.toml` `[pyproject.toml:112-114]()`.
3. **Link Checking**: CI workflows (e.g., CircleCI) verify external links and build integrity `[build_tools/circle/build_doc.sh:242-283]()`.

Sources: `[pyproject.toml:112-114]()`, `[build_tools/circle/build_doc.sh:242-283]()`, `[sklearn/_min_dependencies.py:49]()`

---

# Page: Advanced Features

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

# Page: Metadata Routing

# Metadata Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/metadata_routing.rst](doc/metadata_routing.rst)
- [doc/whats_new/v1.4.rst](doc/whats_new/v1.4.rst)
- [examples/miscellaneous/plot_metadata_routing.py](examples/miscellaneous/plot_metadata_routing.py)
- [sklearn/tests/metadata_routing_common.py](sklearn/tests/metadata_routing_common.py)
- [sklearn/tests/test_metadata_routing.py](sklearn/tests/test_metadata_routing.py)
- [sklearn/tests/test_metaestimators_metadata_routing.py](sklearn/tests/test_metaestimators_metadata_routing.py)
- [sklearn/utils/_metadata_requests.py](sklearn/utils/_metadata_requests.py)

</details>



This document covers scikit-learn's metadata routing system, which enables explicit control over how metadata (such as `sample_weight`, `groups`, and custom parameters) flows through meta-estimators and pipelines to their underlying components.

For information about the core estimator framework and validation, see [BaseEstimator and Core Interfaces](#2.1). For pipeline composition without metadata routing details, see [Pipelines & Composition](#3.4).

## Purpose and Architecture

The metadata routing system addresses the challenge of passing metadata through complex estimator hierarchies. Before this system, there was no standardized way to pass metadata like `sample_weight` through a `Pipeline` to individual estimators, or through `GridSearchCV` to both the estimator and scorer.

The system is experimental and must be enabled explicitly via `sklearn.set_config(enable_metadata_routing=True)` [doc/metadata_routing.rst:12-17]().

### Conceptual Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User wants to pass weights"]
        Task["Task: Weighted Cross-Validation"]
    end

    subgraph "Code Entity Space"
        User --> Config["set_config(enable_metadata_routing=True)"]
        Config --> Scorer["make_scorer(score_func).set_score_request(sample_weight=True)"]
        Scorer --> Estimator["LogisticRegression().set_fit_request(sample_weight=True)"]
        Estimator --> CV["cross_validate(estimator, X, y, params={'sample_weight': weights})"]
        
        CV --> Router["MetadataRouter (Internal)"]
        Router --> Process["process_routing()"]
        Process --> Final["Sub-estimator.fit(..., sample_weight=weights)"]
    end
```

The system distinguishes between two types of objects:
- **Routers**: Objects that forward metadata to other objects (meta-estimators like `Pipeline`, or functions like `cross_validate`) [examples/miscellaneous/plot_metadata_routing.py:13-17]().
- **Consumers**: Objects that accept and use metadata in their methods (simple estimators, scorers, splitters) [examples/miscellaneous/plot_metadata_routing.py:19-21]().

Sources: [sklearn/utils/_metadata_requests.py:1-19](), [doc/metadata_routing.rst:25-52](), [examples/miscellaneous/plot_metadata_routing.py:8-25]()

## Core Components

### MetadataRequest and MethodMetadataRequest

The `MetadataRequest` class represents what metadata a consumer needs for each of its methods. Each method's requirements are stored in a `MethodMetadataRequest` object [sklearn/utils/_metadata_requests.py:25-32]().

Request values (aliases) can be:
- `True`: Metadata is requested and will be consumed [sklearn/utils/_metadata_requests.py:40-41]().
- `False`: Metadata is explicitly not requested [sklearn/utils/_metadata_requests.py:41]().
- `None`: Error if metadata is passed (default behavior to ensure explicit user intent) [sklearn/utils/_metadata_requests.py:41]().
- `str`: An alias for the metadata (e.g., `"my_sample_weight"`) [sklearn/utils/_metadata_requests.py:40]().

Sources: [sklearn/utils/_metadata_requests.py:28-46](), [sklearn/utils/_metadata_requests.py:310-340]()

### MetadataRouter and MethodMapping

The `MetadataRouter` coordinates metadata routing for meta-estimators. It stores routing information using `MethodMapping` objects that define which meta-estimator methods (callers) call which sub-object methods (callees) [sklearn/utils/_metadata_requests.py:49-55]().

```mermaid
graph TB
    subgraph "MetadataRouter Structure"
        Router["MetadataRouter (owner=Pipeline)"]
        Router --> SelfReq["add_self_request()"]
        Router --> Mapping["RouterMappingPair"]
        
        Mapping --> MM["MethodMapping"]
        MM --> Pair1["MethodPair(caller='fit', callee='fit')"]
        MM --> Pair2["MethodPair(caller='fit', callee='transform')"]
        
        Mapping --> Sub["MetadataRequest (for Transformer)"]
    end
```

Sources: [sklearn/utils/_metadata_requests.py:49-66](), [sklearn/utils/_metadata_requests.py:81-89]()

### Request Management System

The `_MetadataRequester` mixin provides the infrastructure for all estimators to manage metadata requests through dynamically generated `set_{method}_request` methods (e.g., `set_fit_request`) [sklearn/utils/_metadata_requests.py:90-96](). `BaseEstimator` inherits from this mixin [sklearn/utils/_metadata_requests.py:93]().

Sources: [sklearn/utils/_metadata_requests.py:90-96](), [examples/miscellaneous/plot_metadata_routing.py:112-119]()

## Routing Process

The metadata routing process involves several coordinated steps when a meta-estimator method is called with metadata.

```mermaid
sequenceDiagram
    participant User
    participant MetaEstimator
    participant ProcessRouting as process_routing()
    participant SubEstimator

    User->>MetaEstimator: fit(X, y, sample_weight=weights)
    MetaEstimator->>ProcessRouting: process_routing(self, 'fit', sample_weight=weights)
    Note over ProcessRouting: 1. get_metadata_routing() from self
    Note over ProcessRouting: 2. Validate metadata against requests
    Note over ProcessRouting: 3. Map caller('fit') to callee('fit')
    ProcessRouting-->>MetaEstimator: Bunch(sub_est=Bunch(fit={'sample_weight': weights}))
    MetaEstimator->>SubEstimator: fit(X, y, **routed_params.sub_est.fit)
```

### Key Functions

| Function | File Reference | Purpose |
|----------|----------------|---------|
| `process_routing` | [sklearn/utils/metadata_routing.py:414]() | Main entry point to perform validation and return routed parameters. |
| `get_routing_for_object` | [sklearn/utils/metadata_routing.py:377]() | Retrieves the `MetadataRouter` or `MetadataRequest` for any object. |
| `_routing_enabled` | [sklearn/utils/_metadata_requests.py:160]() | Checks `enable_metadata_routing` in global config. |

Sources: [sklearn/utils/_metadata_requests.py:12-19](), [sklearn/utils/metadata_routing.py:414-514]()

## Implementation Patterns

### Simple Consumer Implementation

For a simple estimator that consumes metadata, inheritance from `BaseEstimator` is sufficient. The user then enables the request:

```python
# [examples/miscellaneous/plot_metadata_routing.py:98-108]
class ExampleClassifier(ClassifierMixin, BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        # Implementation...
        return self

# User sets request:
est = ExampleClassifier().set_fit_request(sample_weight=True)
```

### Meta-estimator Router Implementation

Meta-estimators must override `get_metadata_routing` and call `process_routing` in their methods:

```python
# [examples/miscellaneous/plot_metadata_routing.py:179-212]
class MetaClassifier(MetaEstimatorMixin, ClassifierMixin, BaseEstimator):
    def get_metadata_routing(self):
        router = MetadataRouter(owner=self).add(
            estimator=self.estimator,
            method_mapping=MethodMapping().add(caller="fit", callee="fit")
        )
        return router

    def fit(self, X, y, **fit_params):
        params = process_routing(self, "fit", **fit_params)
        self.estimator_ = clone(self.estimator).fit(X, y, **params.estimator.fit)
        return self
```

Sources: [examples/miscellaneous/plot_metadata_routing.py:179-212](), [sklearn/tests/test_metadata_routing.py:65-121]()

## Supported Methods

The routing system supports a fixed list of methods defined in `SIMPLE_METHODS` and `COMPOSITE_METHODS` [sklearn/utils/_metadata_requests.py:116-137]().

| Method Category | Methods |
|-----------------|---------|
| **Simple** | `fit`, `partial_fit`, `predict`, `predict_proba`, `predict_log_proba`, `decision_function`, `score`, `split`, `transform`, `inverse_transform` |
| **Composite** | `fit_transform` (routes to `fit` + `transform`), `fit_predict` (routes to `fit` + `predict`) |

Sources: [sklearn/utils/_metadata_requests.py:116-137]()

## Meta-estimator Support Status

Many core meta-estimators have been updated to support metadata routing:

- **Model Selection**: `GridSearchCV`, `RandomizedSearchCV`, `cross_validate`, `TunedThresholdClassifierCV` [sklearn/tests/test_metaestimators_metadata_routing.py:152-228]().
- **Pipelines**: `Pipeline` [sklearn/tests/test_metaestimators_metadata_routing.py:63]().
- **Ensembles**: `BaggingClassifier`, `VotingClassifier`, `StackingClassifier` [sklearn/tests/test_metaestimators_metadata_routing.py:12-17]().
- **Wrappers**: `CalibratedClassifierCV`, `MultiOutputRegressor`, `MultiOutputClassifier` [sklearn/tests/test_metaestimators_metadata_routing.py:9-62]().

### Recent Fixes (v1.4)
- Fixed routing in `ColumnTransformer` when nested inside other meta-estimators [doc/whats_new/v1.4.rst:44-46]().
- Fixed `MultiOutputRegressor` to work with estimators that consume no metadata when routing is enabled [doc/whats_new/v1.4.rst:52-55]().

Sources: [sklearn/tests/test_metaestimators_metadata_routing.py:93-250](), [doc/whats_new/v1.4.rst:41-55]()

## Error Handling

### UnsetMetadataPassedError
This error is raised when metadata is passed to a meta-estimator, but the sub-components have not explicitly requested it (i.e., their request value is `None`) [sklearn/exceptions.py](). This forces users to be explicit about where data like `sample_weight` should go [doc/metadata_routing.rst:109-115]().

Sources: [sklearn/utils/_metadata_requests.py:108-109](), [doc/metadata_routing.rst:109-115](), [sklearn/tests/test_metadata_routing.py:18-19]()

---

# Page: Array API Support

# Array API Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/github/create_gpu_environment.sh](build_tools/github/create_gpu_environment.sh)
- [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_conda.lock](build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_conda.lock)
- [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_environment.yml](build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_environment.yml)
- [build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_virtual_package_spec.yml](build_tools/github/pylatest_conda_forge_cuda_array-api_linux-64_virtual_package_spec.yml)
- [doc/modules/array_api.rst](doc/modules/array_api.rst)
- [doc/whats_new/v1.6.rst](doc/whats_new/v1.6.rst)
- [sklearn/metrics/_regression.py](sklearn/metrics/_regression.py)
- [sklearn/metrics/tests/test_common.py](sklearn/metrics/tests/test_common.py)
- [sklearn/metrics/tests/test_regression.py](sklearn/metrics/tests/test_regression.py)
- [sklearn/utils/_array_api.py](sklearn/utils/_array_api.py)
- [sklearn/utils/tests/test_array_api.py](sklearn/utils/tests/test_array_api.py)

</details>



## Purpose and Scope

This page documents scikit-learn's experimental support for the [Array API standard](https://data-apis.org/array-api/latest/), which enables interoperability with various array libraries beyond NumPy, including PyTorch, CuPy, and array-api-strict. The Array API support allows scikit-learn estimators and functions to accept array inputs from different libraries and perform computations using the corresponding namespace operations, enabling GPU acceleration and cross-library compatibility.

For information about general estimator validation and the base API, see [BaseEstimator and Core Interfaces](#2.1). For metadata routing through pipelines, see [Metadata Routing](#8.1).

## Overview

Array API support is controlled by the `array_api_dispatch` configuration flag and requires the environment variable `SCIPY_ARRAY_API=1` to be set before importing scipy and scikit-learn. When enabled, scikit-learn automatically detects the array namespace and dispatches operations to the appropriate backend library.

```mermaid
graph TB
    User["User Code"]
    Config["array_api_dispatch config"]
    Input["Array Input<br/>(NumPy/PyTorch/CuPy)"]
    
    User --> Config
    User --> Input
    
    Config --> GetNS["get_namespace()<br/>get_namespace_and_device()"]
    Input --> GetNS
    
    GetNS --> Detect{Detect<br/>Namespace}
    
    Detect -->|NumPy| NPCompat["np_compat<br/>(array_api_compat wrapper)"]
    Detect -->|PyTorch| TorchNS["torch namespace"]
    Detect -->|CuPy| CupyNS["cupy namespace"]
    Detect -->|array-api-strict| StrictNS["array_api_strict namespace"]
    
    NPCompat --> Operations["Array Operations"]
    TorchNS --> Operations
    CupyNS --> Operations
    StrictNS --> Operations
    
    Operations --> Result["Result in<br/>Same Namespace"]
```

**Diagram: Array API Dispatch Flow**

Sources: [sklearn/utils/_array_api.py:163-203](), [doc/modules/array_api.rst:59-94]()

## Core Components

### Namespace Detection

The namespace detection system identifies which array library an input belongs to and returns the appropriate operations module. This is the foundation of Array API support.

```mermaid
graph TB
    subgraph "Namespace Detection Functions"
        GetNS["get_namespace(*arrays, xp=None)"]
        GetNSD["get_namespace_and_device(*arrays)"]
        IsNumpy["_is_numpy_namespace(xp)"]
    end
    
    subgraph "Return Values"
        GetNS --> XP["xp: array namespace"]
        GetNS --> IsAPI["is_array_api: bool"]
        GetNSD --> XP2["xp: array namespace"]
        GetNSD --> IsAPI2["is_array_api: bool"]
        GetNSD --> Device["device: device identifier"]
    end
    
    subgraph "Namespace Wrappers"
        NPCompat["np_compat<br/>(NumPy wrapper)"]
        ArrayAPICompat["array_api_compat"]
        XPX["xpx<br/>(array_api_extra)"]
    end
    
    GetNS --> ArrayAPICompat
    ArrayAPICompat --> NPCompat
    GetNS --> XPX
```

**Diagram: Namespace Detection Architecture**

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_namespace()` | Detect array namespace from inputs | `(xp, is_array_api_compliant)` |
| `get_namespace_and_device()` | Detect namespace and device | `(xp, is_array_api_compliant, device)` |
| `_is_numpy_namespace()` | Check if namespace is NumPy | `bool` |
| `array_device()` | Extract device from array(s) | `device identifier` |
| `supported_float_dtypes()` | Get supported float dtypes for namespace | `tuple of dtype strings` |

Sources: [sklearn/utils/_array_api.py:190-246](), [sklearn/utils/_array_api.py:249-283](), [sklearn/utils/_array_api.py:321-344]()

### Array API Compatibility Layer

The compatibility layer provides wrapper functions that work consistently across different array libraries. These functions handle namespace-specific differences and provide a uniform interface.

```mermaid
graph LR
    subgraph "Wrapper Functions in _array_api"
        Average["_average()"]
        Bincount["_bincount()"]
        CountNonzero["_count_nonzero()"]
        ConvertToNumpy["_convert_to_numpy()"]
        FindFloatDtype["_find_matching_floating_dtype()"]
        MaxPrecision["_max_precision_float_dtype()"]
        Median["_median()"]
        Nanmean["_nanmean()"]
        Nansum["_nansum()"]
        Union1d["_union1d()"]
    end
    
    subgraph "Usage in Modules"
        Metrics["sklearn.metrics<br/>(classification, regression)"]
        Preprocessing["sklearn.preprocessing<br/>(scalers, encoders)"]
        Extmath["sklearn.utils.extmath"]
    end
    
    Average --> Metrics
    Average --> Preprocessing
    Bincount --> Metrics
    CountNonzero --> Metrics
    ConvertToNumpy --> Metrics
    FindFloatDtype --> Preprocessing
    Median --> Metrics
    Nanmean --> Preprocessing
```

**Diagram: Array API Wrapper Functions**

Key wrapper functions:

| Function | Purpose | File Location |
|----------|---------|---------------|
| `_average()` | Weighted average supporting Array API | [sklearn/utils/_array_api.py:648-708]() |
| `_bincount()` | Bincount operation across namespaces | [sklearn/utils/_array_api.py:710-768]() |
| `_count_nonzero()` | Count non-zero elements with sample weights | [sklearn/utils/_array_api.py:771-820]() |
| `_convert_to_numpy()` | Convert Array API array to NumPy | [sklearn/utils/_array_api.py:1234-1259]() |
| `_find_matching_floating_dtype()` | Find common floating point dtype | [sklearn/utils/_array_api.py:457-539]() |
| `_union1d()` | Union of two 1D arrays | [sklearn/utils/_array_api.py:975-1005]() |

Sources: [sklearn/utils/_array_api.py:648-1259]()

### Configuration System

Array API support is controlled through scikit-learn's configuration context system.

```python
# Enable Array API dispatch globally
from sklearn import set_config
set_config(array_api_dispatch=True)

# Enable in a context manager
from sklearn import config_context
with config_context(array_api_dispatch=True):
    # Array API operations here
    pass
```

The configuration is checked via `get_config()["array_api_dispatch"]` at runtime to determine whether to use Array API dispatching.

Sources: [doc/modules/array_api.rst:59-79](), [sklearn/utils/_array_api.py:163-170]()

## Supported Components

### Metrics

Classification, regression, and ranking metrics have been updated to support Array API inputs. The metrics use namespace detection and wrapper functions to work across different array libraries.

```mermaid
graph TB
    subgraph "Classification Metrics"
        Accuracy["accuracy_score()"]
        ConfusionMatrix["confusion_matrix()"]
        F1Score["f1_score()"]
        Precision["precision_score()"]
        Recall["recall_score()"]
    end
    
    subgraph "Regression Metrics"
        MAE["mean_absolute_error()"]
        MSE["mean_squared_error()"]
        MAPE["mean_absolute_percentage_error()"]
        MaxError["max_error()"]
        TweedieDeviance["mean_tweedie_deviance()"]
    end
    
    subgraph "Ranking Metrics"
        ROCAUC["roc_auc_score()"]
        AvgPrecision["average_precision_score()"]
    end
    
    subgraph "Core Validation"
        CheckTargets["_check_targets()"]
        CheckRegTargets["_check_reg_targets()"]
        ValidateProb["_validate_multiclass_probabilistic_prediction()"]
    end
    
    Accuracy --> CheckTargets
    ConfusionMatrix --> CheckTargets
    F1Score --> CheckTargets
    
    MAE --> CheckRegTargets
    MSE --> CheckRegTargets
    MAPE --> CheckRegTargets
    
    CheckTargets --> GetNS["get_namespace()"]
    CheckRegTargets --> GetNS
```

**Diagram: Array API Support in Metrics**

Array API-compatible classification metrics:
- `accuracy_score()` - [sklearn/metrics/tests/test_common.py:173]()
- `confusion_matrix()` - [sklearn/metrics/tests/test_common.py:177]()
- `f1_score()` - [doc/whats_new/v1.6.rst:118-120]()

Array API-compatible regression metrics:
- `mean_absolute_error()` - [sklearn/metrics/_regression.py:224-306](), [doc/whats_new/v1.6.rst:125-128]()
- `mean_squared_error()` - uses `_check_reg_targets_with_floating_dtype()` at [sklearn/metrics/_regression.py:171-213](), [doc/whats_new/v1.6.rst:145-147]()
- `mean_absolute_percentage_error()` - [doc/whats_new/v1.6.rst:176-179]()
- `mean_tweedie_deviance()` - [doc/whats_new/v1.6.rst:129-132]()
- `max_error()` - [doc/whats_new/v1.6.rst:157-159]()

Sources: [sklearn/metrics/_regression.py:60-213](), [doc/whats_new/v1.6.rst:103-209]()

### Preprocessing

Several preprocessing transformers support Array API inputs when `array_api_dispatch=True`.

```mermaid
graph TB
    subgraph "Array API Compatible Transformers"
        MinMax["MinMaxScaler"]
        Standard["StandardScaler"]
        MaxAbs["MaxAbsScaler"]
        Normalizer["Normalizer"]
        Binarizer["Binarizer"]
        LabelEncoder["LabelEncoder"]
    end
    
    subgraph "Implementation Pattern"
        GetNS["get_namespace(X)"]
        ValidateData["validate_data(dtype=supported_float_dtypes(xp))"]
        Transform["Transform using xp operations"]
        Device["Maintain device location"]
    end
    
    MinMax --> GetNS
    Standard --> GetNS
    GetNS --> ValidateData
    ValidateData --> Transform
    Transform --> Device
    
    MinMax -.tags.-> ArrayAPITag["__sklearn_tags__()<br/>array_api_support = True"]
```

**Diagram: Array API Support in Preprocessing**

| Transformer | Array API Support | Source/Release Note |
|-------------|-------------------|---------------------|
| `LabelEncoder` | ✓ | [doc/whats_new/v1.6.rst:122-124]() |
| `StandardScaler` | ✓ | [doc/modules/array_api.rst:167]() |
| `MinMaxScaler` | ✓ | [doc/modules/array_api.rst:166]() |
| `MaxAbsScaler` | ✓ | [doc/modules/array_api.rst:165]() |

The preprocessing transformers follow a consistent pattern:

1. **Detect namespace**: Use `get_namespace(X)` to identify the array library.
2. **Validate with proper dtype**: Call `validate_data()` with `dtype=supported_float_dtypes(xp)`.
3. **Perform operations**: Use namespace-specific operations (e.g., `xp.asarray()`, `xp.clip()`).
4. **Preserve device**: Ensure output arrays stay on the same device as input.

Sources: [doc/modules/array_api.rst:161-170](), [doc/whats_new/v1.6.rst:122-203]()

### Estimators

A select set of estimators support Array API inputs, primarily those implemented in pure Python/NumPy without Cython dependencies.

```mermaid
graph LR
    subgraph "Supported Estimators"
        PCA["decomposition.PCA<br/>(svd_solver='full'/'covariance_eigh'/'randomized')"]
        Ridge["linear_model.Ridge<br/>(solver='svd')"]
        RidgeCV["linear_model.RidgeCV<br/>(solver='svd')"]
        LDA["discriminant_analysis.LinearDiscriminantAnalysis<br/>(solver='svd')"]
        GaussianMixture["mixture.GaussianMixture"]
    end
    
    subgraph "Meta-Estimators"
        GridSearchCV["model_selection.GridSearchCV"]
        RandomSearchCV["model_selection.RandomizedSearchCV"]
        HalvingGrid["model_selection.HalvingGridSearchCV"]
        HalvingRandom["model_selection.HalvingRandomSearchCV"]
    end
    
    subgraph "Requirements"
        BaseSupport["Base estimator<br/>supports Array API"]
        Dispatch["array_api_dispatch=True"]
    end
    
    GridSearchCV --> BaseSupport
    RandomSearchCV --> BaseSupport
    BaseSupport --> Dispatch
```

**Diagram: Array API Compatible Estimators**

Array API support requirements for estimators:
- Must declare `array_api_support = True` in `__sklearn_tags__()`.
- Must use namespace-aware operations internally.
- Should preserve input device and namespace in fitted attributes.

Meta-estimator support:
- `GridSearchCV`, `RandomizedSearchCV`, `HalvingGridSearchCV`, `HalvingRandomSearchCV` support Array API when the base estimator does.
- [doc/whats_new/v1.6.rst:111-117]()

Sources: [doc/modules/array_api.rst:158-180](), [doc/whats_new/v1.6.rst:111-117]()

## Implementation Patterns

### Namespace-Aware Functions

Functions that support Array API follow a consistent implementation pattern:

```mermaid
graph TD
    Start["Function Entry"]
    GetNS["xp, device = get_namespace_and_device(*arrays)"]
    CheckArray["check_array(dtype=supported_float_dtypes(xp))"]
    Operations["Use xp.* operations"]
    ConvertResult["Return result in same namespace"]
    
    Start --> GetNS
    GetNS --> CheckArray
    CheckArray --> Operations
    Operations --> ConvertResult
    
    subgraph "Example: _average()"
        AvgInput["_average(a, weights=None, xp=None)"]
        AvgGetNS["xp, _ = get_namespace(a, weights, xp=xp)"]
        AvgSum["sum_a = xp.sum(a * weights, axis=axis)"]
        AvgResult["return sum_a / sum_weights"]
    end
    
    ConvertResult -.example.-> AvgInput
```

**Diagram: Namespace-Aware Implementation Pattern**

Key implementation steps:

1. **Namespace Detection**: Use `get_namespace()` or `get_namespace_and_device()` at function entry.
   ```python
   xp, _, device = get_namespace_and_device(X, y)
   ```

2. **Dtype Selection**: Use `_find_matching_floating_dtype()` or `supported_float_dtypes()`.
   ```python
   dtype = _find_matching_floating_dtype(X, y, sample_weight, xp=xp)
   ```

3. **Array Operations**: Use namespace-specific operations.
   ```python
   mean = xp.sum(X, axis=0) / X.shape[0]
   ```

4. **Device Preservation**: Ensure output stays on same device.
   ```python
   result = xp.asarray(result, device=device)
   ```

Sources: [sklearn/utils/_array_api.py:648-708](), [sklearn/metrics/_regression.py:60-168]()

### Validation and Conversion

The validation system has been extended to support Array API inputs through namespace-aware validation functions.

```mermaid
graph TB
    subgraph "Validation Functions"
        ValidateData["validate_data()"]
        CheckArray["check_array()"]
        CheckConsistent["check_consistent_length()"]
    end
    
    subgraph "Array API Extensions"
        SupportedDtypes["supported_float_dtypes(xp, device)"]
        FindFloatDtype["_find_matching_floating_dtype()"]
        ConvertToNumpy["_convert_to_numpy()"]
    end
    
    subgraph "Usage Pattern"
        Estimator["Estimator.fit()"]
        GetNS["get_namespace(X)"]
        Validate["validate_data(dtype=supported_float_dtypes(xp))"]
        Compute["Compute using xp"]
    end
    
    ValidateData --> SupportedDtypes
    CheckArray --> SupportedDtypes
    
    Estimator --> GetNS
    GetNS --> Validate
    Validate --> Compute
```

**Diagram: Array API Validation Flow**

Validation utilities:

| Utility | Purpose | Array API Support |
|---------|---------|-------------------|
| `validate_data()` | Validate estimator inputs | ✓ via `dtype` parameter |
| `check_array()` | Validate single array | ✓ via `dtype` parameter |
| `_check_reg_targets()` | Validate regression inputs | ✓ via `xp` and `device` parameters |
| `supported_float_dtypes()` | Get valid float dtypes for namespace | Array API specific |

Sources: [sklearn/utils/_array_api.py:362-455](), [sklearn/metrics/_regression.py:60-168]()

### Testing Infrastructure

The testing infrastructure provides utilities for testing Array API support across different backends.

```mermaid
graph TB
    subgraph "Test Utilities"
        YieldNS["yield_namespace_device_dtype_combinations()"]
        MixedNS["yield_mixed_namespace_input_permutations()"]
        ArrayAPIForTests["_array_api_for_tests(namespace, device)"]
        ConvertToNumpy["_convert_to_numpy(array, xp)"]
    end
    
    subgraph "Test Parameters"
        Namespaces["Namespaces:<br/>numpy, array_api_strict<br/>cupy, torch, dpnp"]
        Devices["Devices:<br/>cpu, cuda, mps, xpu, gpu"]
        Dtypes["Dtypes:<br/>float32, float64"]
    end
    
    subgraph "Test Execution"
        Parametrize["@pytest.mark.parametrize"]
        ConfigContext["config_context(array_api_dispatch=True)"]
        AssertAllclose["assert_allclose()"]
    end
    
    YieldNS --> Namespaces
    YieldNS --> Devices
    YieldNS --> Dtypes
    
    Parametrize --> YieldNS
    ConfigContext --> ArrayAPIForTests
```

**Diagram: Array API Testing Infrastructure**

Test utilities:

| Function | Purpose | Location |
|----------|---------|----------|
| `yield_namespaces()` | Iterate over supported namespaces | [sklearn/utils/_array_api.py:37-68]() |
| `yield_namespace_device_dtype_combinations()` | Generate test parameter combinations | [sklearn/utils/_array_api.py:69-119]() |
| `yield_mixed_namespace_input_permutations()` | Test mixed namespace/device inputs | [sklearn/utils/_array_api.py:120-161]() |
| `_array_api_for_tests()` | Get array module for testing | [sklearn/utils/tests/test_array_api.py:49]() |

Sources: [sklearn/utils/_array_api.py:37-161](), [sklearn/utils/tests/test_array_api.py:58-167]()

## Device and Precision Support

### Device Management

Array API support includes device tracking to ensure computations stay on the appropriate device (CPU, CUDA, MPS, etc.).

```mermaid
graph LR
    subgraph "Device Detection"
        DeviceFunc["array_device(array)"]
        GetNSD["get_namespace_and_device()"]
    end
    
    subgraph "Device Types"
        CPU["cpu / 'CPU_DEVICE'"]
        CUDA["cuda / 'cuda:0'"]
        MPS["mps"]
        XPU["xpu"]
    end
    
    subgraph "Device Preservation"
        AsArray["xp.asarray(data, device=device_)"]
        Operations["Operations stay on device"]
        Result["Result on same device"]
    end
    
    DeviceFunc --> CPU
    DeviceFunc --> CUDA
    DeviceFunc --> MPS
    DeviceFunc --> XPU
    
    GetNSD --> AsArray
    AsArray --> Operations
    Operations --> Result
```

**Diagram: Device Management in Array API**

Device-specific considerations:

| Platform | Device Identifiers | Source |
|----------|-------------------|--------|
| PyTorch | `"cpu"`, `"cuda"`, `"mps"`, `"xpu"` | [sklearn/utils/_array_api.py:99-102]() |
| dpnp | `"cpu"`, `"gpu"` | [sklearn/utils/_array_api.py:108]() |
| array-api-strict | `"CPU_DEVICE"`, `"device1"` | [sklearn/utils/_array_api.py:114-115]() |

Sources: [sklearn/utils/_array_api.py:285-318](), [doc/modules/array_api.rst:42-56]()

### Precision Handling

The system includes utilities for determining appropriate floating point precision across namespaces.

```mermaid
graph TB
    FindFloat["_find_matching_floating_dtype(*arrays, xp=None)"]
    MaxPrecision["_max_precision_float_dtype(xp, device)"]
    SupportedDtypes["supported_float_dtypes(xp, device)"]
    
    FindFloat --> GetNS["get_namespace(*arrays)"]
    GetNS --> MaxPrecision
    MaxPrecision --> Result["Selected dtype"]
    
    SupportedDtypes --> DeviceCheck{Check Device}
    DeviceCheck -->|MPS| Float32["('float32',)"]
    DeviceCheck -->|Other| Float32Float64["('float32', 'float64')"]
```

**Diagram: Floating Point Precision Management**

Key functions:

| Function | Purpose | Returns |
|----------|---------|---------|
| `_find_matching_floating_dtype()` | Find common floating dtype for inputs | dtype string |
| `_max_precision_float_dtype()` | Get maximum precision for namespace/device | dtype string |
| `supported_float_dtypes()` | Get all supported float dtypes | tuple of dtype strings |
| `_atol_for_type()` | Get appropriate tolerance for dtype | float |

Sources: [sklearn/utils/_array_api.py:362-539](), [sklearn/utils/_array_api.py:542-577]()

## Conversion and Interoperability

### Converting Between Namespaces

The system provides utilities for converting between different array namespaces, particularly for operations that require NumPy.

```mermaid
graph TB
    subgraph "Conversion Functions"
        ConvertToNumpy["_convert_to_numpy(array, xp)"]
        EstimatorConvert["_estimator_with_converted_arrays(estimator, converter)"]
        MoveEstimator["move_estimator_to(estimator, xp, device)"]
    end
    
    subgraph "Use Cases"
        SciPy["SciPy operations"]
        Legacy["Legacy code paths"]
        CPU["CPU-only operations"]
    end
    
    subgraph "Example Flow"
        ArrayAPI["Array API array"]
        ToNumpy["Convert to NumPy"]
        Operation["NumPy/SciPy operation"]
        BackToAPI["Convert back to original namespace"]
    end
    
    ConvertToNumpy --> ToNumpy
    ArrayAPI --> ToNumpy
    ToNumpy --> Operation
    Operation --> BackToAPI
```

**Diagram: Array Namespace Conversion**

Conversion patterns:

1. **Temporary NumPy conversion** for SciPy operations:
   ```python
   y_true_np = _convert_to_numpy(y_true, xp=xp)
   # perform scipy operations...
   ```
   Example: [sklearn/utils/tests/test_array_api.py:18-31]()

2. **Moving Estimators**:
   The `move_estimator_to` utility transfers an estimator's array attributes to a different namespace and device.
   ```python
   lda_np = move_estimator_to(lda, np, device="cpu")
   ```
   Example: [doc/modules/array_api.rst:143-150]()

Sources: [sklearn/utils/_array_api.py:1234-1259](), [sklearn/utils/_array_api.py:1262-1322](), [doc/modules/array_api.rst:137-150]()

### Common Operations

Array API compatible functions that work across namespaces.

| Function | Purpose | Source |
|----------|---------|--------|
| `_average()` | Weighted average | [sklearn/utils/_array_api.py:648]() |
| `_median()` | Median calculation | [sklearn/utils/_array_api.py:822]() |
| `_bincount()` | Bincount operation | [sklearn/utils/_array_api.py:710]() |
| `_count_nonzero()` | Count non-zero elements | [sklearn/utils/_array_api.py:771]() |
| `_nanmean()` | Mean ignoring NaN | [sklearn/utils/_array_api.py:851]() |

Sources: [sklearn/utils/_array_api.py:648-910]()

---

# Page: Callback Framework

# Callback Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/metadata_routing.rst](doc/metadata_routing.rst)
- [doc/modules/classification_threshold.rst](doc/modules/classification_threshold.rst)
- [doc/whats_new/v1.4.rst](doc/whats_new/v1.4.rst)
- [examples/frozen/README.txt](examples/frozen/README.txt)
- [examples/miscellaneous/plot_metadata_routing.py](examples/miscellaneous/plot_metadata_routing.py)
- [examples/model_selection/plot_cost_sensitive_learning.py](examples/model_selection/plot_cost_sensitive_learning.py)
- [examples/release_highlights/plot_release_highlights_1_6_0.py](examples/release_highlights/plot_release_highlights_1_6_0.py)
- [sklearn/model_selection/_classification_threshold.py](sklearn/model_selection/_classification_threshold.py)
- [sklearn/model_selection/tests/test_classification_threshold.py](sklearn/model_selection/tests/test_classification_threshold.py)
- [sklearn/tests/metadata_routing_common.py](sklearn/tests/metadata_routing_common.py)
- [sklearn/tests/test_metadata_routing.py](sklearn/tests/test_metadata_routing.py)
- [sklearn/tests/test_metaestimators_metadata_routing.py](sklearn/tests/test_metaestimators_metadata_routing.py)
- [sklearn/utils/_metadata_requests.py](sklearn/utils/_metadata_requests.py)

</details>



The Callback Framework in scikit-learn provides a structured mechanism for monitoring and interacting with the training process of estimators. It is designed to allow users and developers to hook into the `fit` (and `partial_fit`) loops to perform tasks such as progress reporting, performance monitoring, and early stopping without polluting the core algorithm implementation.

The framework is built upon the **Metadata Routing** system, allowing metadata to be passed from meta-estimators down to callbacks.

## Core Protocols

The framework defines two primary protocols for callbacks, ensuring a consistent interface for interaction with estimators.

### FitCallback
The `FitCallback` protocol defines the hooks available during the lifecycle of a `fit` call.
- `on_fit_start(ctx)`: Called at the beginning of the `fit` method.
- `on_iter_end(ctx)`: Called at the end of each iteration in iterative algorithms.
- `on_fit_end(ctx)`: Called after the training process completes.

### AutoPropagatedCallback
This protocol is used for callbacks that should be automatically passed down from a meta-estimator (like `GridSearchCV` or `Pipeline`) to the underlying base estimator.

## System Architecture

The framework relies on a mixin and a decorator to enable callback support in estimators.

### CallbackSupportMixin
Estimators that wish to support callbacks must inherit from `CallbackSupportMixin`. This mixin provides the necessary infrastructure to handle callback registration and metadata routing integration [sklearn/utils/_metadata_requests.py:90-96]().

### with_callbacks Decorator
The `fit` method of an estimator is wrapped with the `with_callbacks` decorator. This decorator manages the `CallbackContext` and ensures that the appropriate callback hooks are triggered at the correct stages of execution.

### CallbackContext
The `CallbackContext` object is passed to every callback hook. It serves as a container for:
- The estimator instance being fitted.
- Current iteration information.
- Metadata passed during the `fit` call (e.g., `sample_weight`).
- A shared dictionary for communication between callbacks or between the estimator and callbacks.

## Metadata Routing Integration

Callbacks are treated as consumers in the metadata routing system. To pass metadata to a callback, the user must explicitly request it using the routing API [doc/metadata_routing.rst:42-49]().

### Data Flow for Callbacks
The following diagram illustrates how metadata and execution flow from a Meta-Estimator through the Callback Framework to a sub-estimator.

**Diagram: Callback Execution and Metadata Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User sets requests"]
        FitCall["Start Training"]
    end

    subgraph "Code Entity Space"
        Router["MetadataRouter"]
        Proc["process_routing()"]
        Ctx["CallbackContext"]
        Decorator["@with_callbacks"]
        CB["FitCallback"]
        Est["BaseEstimator"]
    end

    User --> Router
    FitCall --> Decorator
    Decorator --> Proc
    Proc --> Ctx
    Ctx --> CB
    CB -- "on_fit_start" --> Est
    Est -- "iteration loop" --> CB
    CB -- "on_iter_end" --> Est
    Est -- "complete" --> CB
    CB -- "on_fit_end" --> Est
```
Sources: [sklearn/utils/_metadata_requests.py:12-25](), [doc/metadata_routing.rst:25-52](), [sklearn/utils/metadata_routing.py:46-53]()

## Built-in Callbacks

Scikit-learn provides several standard callbacks for common monitoring tasks.

### ProgressBar
The `ProgressBar` callback integrates with libraries like `tqdm` to provide a visual representation of the training progress, especially useful for iterative solvers or meta-estimators with many candidates.

### ScoringMonitor
The `ScoringMonitor` computes specified metrics at the end of each iteration. This allows for real-time tracking of validation scores and can be used to trigger early stopping if performance plateaus.

## Implementation Details

### Callback Routing Logic
When a meta-estimator (e.g., `Pipeline`) encounters a callback, it uses the `MetadataRouter` to determine if the callback should be "self-consumed" or passed to a sub-estimator [sklearn/utils/_metadata_requests.py:49-66]().

**Diagram: Entity Association Map**
```mermaid
classDiagram
    class BaseEstimator {
        +get_metadata_routing()
    }
    class CallbackSupportMixin {
        +callbacks
    }
    class MetadataRouter {
        +add()
        +add_self_request()
    }
    class FitCallback {
        <<interface>>
        +on_fit_start(ctx)
        +on_iter_end(ctx)
        +on_fit_end(ctx)
    }
    class CallbackContext {
        +estimator
        +metadata
        +shared_state
    }

    BaseEstimator <|-- CallbackSupportMixin
    CallbackSupportMixin --> FitCallback : manages
    FitCallback ..> CallbackContext : consumes
    MetadataRouter --> BaseEstimator : routes for
```
Sources: [sklearn/utils/_metadata_requests.py:20-45](), [sklearn/utils/metadata_routing.py:46-53](), [sklearn/tests/metadata_routing_common.py:23-27]()

## Custom Callback Implementation

To implement a custom callback, a developer should:
1. Inherit from `FitCallback`.
2. Implement the desired hooks (`on_iter_end`, etc.).
3. If the callback requires metadata (like `sample_weight`), use `set_{method}_request` to declare the dependency [doc/metadata_routing.rst:42-49]().

Example structure:
```python
class MyCustomMonitor(FitCallback):
    def on_iter_end(self, ctx):
        # Access the estimator via ctx.estimator
        # Access iteration count via ctx.iteration
        pass
```

Sources:
- `sklearn/utils/_metadata_requests.py`: Core routing and mixin logic.
- `sklearn/utils/metadata_routing.py`: Implementation of `MetadataRouter` and `process_routing`.
- `doc/metadata_routing.rst`: Documentation on how metadata is requested and passed.
- `sklearn/tests/metadata_routing_common.py`: Test utilities demonstrating callback-like behavior in consuming estimators.

---

# Page: Imputation, Calibration, and Specialized Estimators

# Imputation, Calibration, and Specialized Estimators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_isotonic.py](benchmarks/bench_isotonic.py)
- [doc/developers/minimal_reproducer.rst](doc/developers/minimal_reproducer.rst)
- [doc/institutional_support.rst](doc/institutional_support.rst)
- [doc/modules/calibration.rst](doc/modules/calibration.rst)
- [doc/modules/feature_selection.rst](doc/modules/feature_selection.rst)
- [doc/modules/impute.rst](doc/modules/impute.rst)
- [doc/whats_new/upcoming_changes/sklearn.calibration/33856.feature.rst](doc/whats_new/upcoming_changes/sklearn.calibration/33856.feature.rst)
- [examples/cluster/plot_face_compress.py](examples/cluster/plot_face_compress.py)
- [examples/covariance/plot_mahalanobis_distances.py](examples/covariance/plot_mahalanobis_distances.py)
- [examples/decomposition/plot_image_denoising.py](examples/decomposition/plot_image_denoising.py)
- [examples/impute/plot_iterative_imputer_variants_comparison.py](examples/impute/plot_iterative_imputer_variants_comparison.py)
- [examples/impute/plot_missing_values.py](examples/impute/plot_missing_values.py)
- [sklearn/calibration.py](sklearn/calibration.py)
- [sklearn/experimental/enable_iterative_imputer.py](sklearn/experimental/enable_iterative_imputer.py)
- [sklearn/experimental/tests/test_enable_iterative_imputer.py](sklearn/experimental/tests/test_enable_iterative_imputer.py)
- [sklearn/impute/__init__.py](sklearn/impute/__init__.py)
- [sklearn/impute/_base.py](sklearn/impute/_base.py)
- [sklearn/impute/_iterative.py](sklearn/impute/_iterative.py)
- [sklearn/impute/_knn.py](sklearn/impute/_knn.py)
- [sklearn/impute/tests/test_common.py](sklearn/impute/tests/test_common.py)
- [sklearn/impute/tests/test_impute.py](sklearn/impute/tests/test_impute.py)
- [sklearn/impute/tests/test_knn.py](sklearn/impute/tests/test_knn.py)
- [sklearn/isotonic.py](sklearn/isotonic.py)
- [sklearn/multiclass.py](sklearn/multiclass.py)
- [sklearn/semi_supervised/_label_propagation.py](sklearn/semi_supervised/_label_propagation.py)
- [sklearn/semi_supervised/_self_training.py](sklearn/semi_supervised/_self_training.py)
- [sklearn/semi_supervised/tests/test_label_propagation.py](sklearn/semi_supervised/tests/test_label_propagation.py)
- [sklearn/semi_supervised/tests/test_self_training.py](sklearn/semi_supervised/tests/test_self_training.py)
- [sklearn/tests/test_calibration.py](sklearn/tests/test_calibration.py)
- [sklearn/tests/test_isotonic.py](sklearn/tests/test_isotonic.py)
- [sklearn/tests/test_multiclass.py](sklearn/tests/test_multiclass.py)

</details>



This section documents the technical implementation of missing value handling, probability calibration, isotonic regression, and specialized meta-estimators for multiclass and semi-supervised learning tasks. These components extend scikit-learn's core capabilities to handle imperfect data and complex label structures.

## 1. Missing Value Imputation

Imputation strategies in scikit-learn are implemented as transformers that inherit from `_BaseImputer` [sklearn/impute/_base.py:95-170](). This base class provides common infrastructure for adding missing value indicators via `MissingIndicator` [sklearn/impute/_base.py:114-123]().

### Imputation Strategies and Data Flow

| Imputer | Strategy Type | Mechanism |
| :--- | :--- | :--- |
| `SimpleImputer` | Univariate | Replaces missing values with a descriptive statistic (mean, median, mode) or constant [sklearn/impute/_base.py:171-200](). |
| `IterativeImputer` | Multivariate | Models each feature with missing values as a function of other features in a round-robin fashion [sklearn/impute/_iterative.py:58-80](). |
| `KNNImputer` | Multivariate | Imputes missing values using the weighted or unweighted mean of the `n_neighbors` nearest samples [sklearn/impute/_knn.py:24-31](). |

### IterativeImputer Implementation Detail
The `IterativeImputer` treats imputation as a regression problem. At each iteration, it fits an estimator (defaulting to `BayesianRidge`) on known values to predict the missing ones [sklearn/impute/_iterative.py:83-100]().

```mermaid
graph TD
    X_in["Input Data X with NaNs"] --> Init["Initial Imputation (SimpleImputer)"]
    Init --> Loop["Round-Robin Loop (max_iter)"]
    subgraph "Per Feature j with missing values"
        Loop --> Model["Fit Estimator: X[, j] ~ X[, neighbors]"]
        Model --> Predict["Predict missing X[, j]"]
        Predict --> Update["Update X with new values"]
    end
    Update --> Conv{"Converged or Max Iter?"}
    Conv -- No --> Loop
    Conv -- Yes --> X_out["Imputed Data"]
    
    style Model stroke-dasharray: 5 5
```
**Sources:** [sklearn/impute/_iterative.py:58-106](), [sklearn/impute/_base.py:171-210]()

## 2. Probability Calibration

`CalibratedClassifierCV` is used to map the output of a classifier (decision function or raw probabilities) to well-calibrated probabilities that represent actual confidence levels [sklearn/calibration.py:74-98]().

### Calibration Methods
1.  **Sigmoid (Platt's Method):** Fits a logistic regression model `P(y=1|f) = 1 / (1 + exp(Af + B))` [sklearn/calibration.py:117-118]().
2.  **Isotonic:** Fits a non-parametric isotonic regression. It is more flexible than sigmoid but prone to overfitting on small datasets [sklearn/calibration.py:119-121]().
3.  **Temperature Scaling:** Optimizes a single scalar `T` to scale logits: `softmax(logits/T)` [sklearn/calibration.py:127-129]().

### Calibration Architecture
```mermaid
graph LR
    subgraph "Entity Mapping"
        CC["CalibratedClassifierCV"] -- "manages" --> CE["_CalibratedClassifier"]
        CE -- "contains" --> BASE["Base Estimator (e.g., LinearSVC)"]
        CE -- "contains" --> CAL["Calibrator (e.g., IsotonicRegression)"]
    end

    Input["X, y"] --> CV["Cross-Validation Splitter"]
    CV --> FitBase["Fit Base Estimator (Train Fold)"]
    FitBase --> GetScores["Get Scores (Test Fold)"]
    GetScores --> FitCal["Fit Calibrator (Scores, y_test)"]
    FitCal --> Final["Ensemble of Calibrated Classifiers"]
```
**Sources:** [sklearn/calibration.py:74-140](), [sklearn/calibration.py:340-380]()

## 3. Specialized Estimators

### Isotonic Regression
The `IsotonicRegression` class fits a free-form, non-decreasing line to 1D data [sklearn/isotonic.py:181-201](). It uses the Pair Adjacent Violators Algorithm (PAVA) via `isotonic_regression` [sklearn/isotonic.py:110-154]().

### Multiclass and Multioutput Strategies
When a base estimator does not natively support multiclass or multilabel data, scikit-learn provides meta-estimators:
*   **`OneVsRestClassifier`**: Fits one regressor or binary classifier per class [sklearn/multiclass.py:202-218]().
*   **`OneVsOneClassifier`**: Fits one classifier per pair of classes [sklearn/multiclass.py:534-550]().
*   **`OutputCodeClassifier`**: Uses error-correcting output codes to map classes to a Euclidean space [sklearn/multiclass.py:776-790]().

### Semi-Supervised Learning
Implemented in `sklearn.semi_supervised`, these models leverage unlabeled data (marked with label `-1`):
*   **`LabelPropagation`**: Uses a similarity graph to spread labels from labeled to unlabeled nodes [sklearn/semi_supervised/_label_propagation.py:35-53]().
*   **`SelfTrainingClassifier`**: An iterative wrapper that assigns labels to unlabeled samples with high-confidence predictions [sklearn/semi_supervised/_self_training.py:24-45]().

## 4. FrozenEstimator
The `FrozenEstimator` is a utility that wraps a fitted estimator, preventing it from being re-fitted when passed to meta-estimators like `CalibratedClassifierCV` [sklearn/calibration.py:29-30](), [sklearn/calibration.py:90-93](). This is critical when you want to calibrate a model on a validation set without modifying the original model parameters.

### Code Entity Relationship Diagram
This diagram shows how the calibration system interacts with specialized estimators and the freezing mechanism.

```mermaid
classDiagram
    class CalibratedClassifierCV {
        +estimator
        +method: str
        +cv
        +fit(X, y)
        +predict_proba(X)
    }
    class FrozenEstimator {
        +estimator
        +fit(X, y) -- "does nothing"
    }
    class IsotonicRegression {
        +increasing: bool
        +fit(X, y)
        +transform(X)
    }
    class OneVsRestClassifier {
        +estimators_ : list
        +fit(X, y)
    }

    CalibratedClassifierCV --> FrozenEstimator : "wraps fitted model"
    CalibratedClassifierCV --> IsotonicRegression : "uses as calibrator"
    OneVsRestClassifier ..> CalibratedClassifierCV : "can be base estimator"
```
**Sources:** [sklearn/calibration.py:74-130](), [sklearn/isotonic.py:181-210](), [sklearn/multiclass.py:202-220]()

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_glmnet.py](benchmarks/bench_glmnet.py)
- [benchmarks/bench_plot_omp_lars.py](benchmarks/bench_plot_omp_lars.py)
- [benchmarks/bench_sgd_regression.py](benchmarks/bench_sgd_regression.py)
- [examples/linear_model/plot_omp.py](examples/linear_model/plot_omp.py)
- [sklearn/datasets/_base.py](sklearn/datasets/_base.py)
- [sklearn/datasets/_california_housing.py](sklearn/datasets/_california_housing.py)
- [sklearn/datasets/_covtype.py](sklearn/datasets/_covtype.py)
- [sklearn/datasets/_kddcup99.py](sklearn/datasets/_kddcup99.py)
- [sklearn/datasets/_lfw.py](sklearn/datasets/_lfw.py)
- [sklearn/datasets/_olivetti_faces.py](sklearn/datasets/_olivetti_faces.py)
- [sklearn/datasets/_rcv1.py](sklearn/datasets/_rcv1.py)
- [sklearn/datasets/_samples_generator.py](sklearn/datasets/_samples_generator.py)
- [sklearn/datasets/_species_distributions.py](sklearn/datasets/_species_distributions.py)
- [sklearn/datasets/_svmlight_format_fast.pyx](sklearn/datasets/_svmlight_format_fast.pyx)
- [sklearn/datasets/_svmlight_format_io.py](sklearn/datasets/_svmlight_format_io.py)
- [sklearn/datasets/_twenty_newsgroups.py](sklearn/datasets/_twenty_newsgroups.py)
- [sklearn/datasets/descr/california_housing.rst](sklearn/datasets/descr/california_housing.rst)
- [sklearn/datasets/tests/test_base.py](sklearn/datasets/tests/test_base.py)
- [sklearn/datasets/tests/test_common.py](sklearn/datasets/tests/test_common.py)
- [sklearn/datasets/tests/test_lfw.py](sklearn/datasets/tests/test_lfw.py)
- [sklearn/datasets/tests/test_samples_generator.py](sklearn/datasets/tests/test_samples_generator.py)
- [sklearn/datasets/tests/test_svmlight_format.py](sklearn/datasets/tests/test_svmlight_format.py)
- [sklearn/tests/test_public_functions.py](sklearn/tests/test_public_functions.py)

</details>



The `sklearn.datasets` package provides utilities to load, fetch, and generate datasets for machine learning tasks. It serves as a unified interface for accessing common "toy" datasets, downloading large-scale real-world datasets, and creating synthetic data for algorithm benchmarking.

### Core Data Structure: The Bunch Object
Most dataset loaders in scikit-learn return a `Bunch` object, which is a dictionary-like container that exposes its keys as attributes [sklearn/utils/_bunch.py:1-20](). Common attributes include:
*   `data`: The feature matrix (typically a 2D NumPy array or SciPy sparse matrix).
*   `target`: The regression or classification target.
*   `feature_names`: The names of the input features.
*   `target_names`: The names of target classes (for classification).
*   `DESCR`: A full description of the dataset in RST format.
*   `frame`: A pandas DataFrame containing both data and target (present if `as_frame=True` is passed to the loader) [sklearn/datasets/_base.py:113-128]().

### Data Management Infrastructure
Scikit-learn manages downloaded datasets through a local caching system. By default, data is stored in `~/scikit_learn_data`, but this can be overridden via the `SCIKIT_LEARN_DATA` environment variable or the `data_home` parameter [sklearn/datasets/_base.py:48-86]().

| Function | Purpose |
| :--- | :--- |
| `get_data_home()` | Returns the path to the scikit-learn data directory [sklearn/datasets/_base.py:48](). |
| `clear_data_home()` | Deletes the content of the data home cache [sklearn/datasets/_base.py:95](). |
| `_fetch_remote()` | Internal utility to download files with checksum validation [sklearn/datasets/_base.py:36](). |

---

### Dataset Categories

#### 1. Built-in and Real-world Datasets
These include small "toy" datasets distributed with the library (e.g., Iris, Digits) and loaders for larger datasets that are downloaded on demand (e.g., California Housing, 20 Newsgroups, LFW).

**Key Entities:**
*   **Toy Loaders**: `load_iris`, `load_digits`, `load_wine`, `load_breast_cancer` [sklearn/datasets/_base.py:483, 580, 715, 804]().
*   **Real-world Fetchers**: `fetch_20newsgroups` [sklearn/datasets/_twenty_newsgroups.py:177](), `fetch_california_housing` [sklearn/datasets/_california_housing.py:67](), `fetch_lfw_people` [sklearn/datasets/_lfw.py:208]().

For details, see [Built-in and Real-world Datasets](#9.1).

#### 2. Synthetic Data Generation
Scikit-learn provides generators to create controlled synthetic datasets with specific statistical properties, such as linear separability, clusters, or sparse signals.

**Key Entities:**
*   **Classification**: `make_classification` [sklearn/datasets/_samples_generator.py:67](), `make_blobs` [sklearn/datasets/_samples_generator.py:875]().
*   **Regression**: `make_regression` [sklearn/datasets/_samples_generator.py:569]().
*   **Manifold/Structured**: `make_moons` [sklearn/datasets/_samples_generator.py:795](), `make_s_curve` [sklearn/datasets/_samples_generator.py:1162]().

For details, see [Synthetic Data Generation and I/O](#9.2).

#### 3. File I/O and External Formats
Utilities for loading data from specific formats like `svmlight` / `libsvm` or raw text files organized by directory.

**Key Entities:**
*   `load_svmlight_file`: Loads sparse data in the svmlight format [sklearn/datasets/_svmlight_format_io.py:56]().
*   `load_files`: Loads text files where subfolder names serve as category labels [sklearn/datasets/_base.py:145]().
*   `fetch_openml`: Fetches datasets from the OpenML repository.

For details, see [Synthetic Data Generation and I/O](#9.2).

---

### Dataset Architecture Overview

The following diagram illustrates the relationship between the high-level API and the underlying file management and generation logic.

**Dataset Subsystem Architecture**
```mermaid
graph TD
    subgraph "Public API (sklearn.datasets)"
        "load_*"["load_toy_datasets"]
        "fetch_*"["fetch_real_world_datasets"]
        "make_*"["make_synthetic_samples"]
    end

    subgraph "Internal Infrastructure"
        "Bunch"["Bunch Object (sklearn.utils.Bunch)"]
        "BaseIO"["Base IO (sklearn.datasets._base)"]
        "Remote"["Remote Metadata (RemoteFileMetadata)"]
        "SampleGen"["Sample Generator (sklearn.datasets._samples_generator)"]
    end

    "load_*" --> "BaseIO"
    "fetch_*" --> "Remote"
    "Remote" --> "BaseIO"
    "make_*" --> "SampleGen"
    "BaseIO" --> "Bunch"
    "SampleGen" --> "Bunch"

    subgraph "Storage"
        "DataHome"["get_data_home() / ~/scikit_learn_data"]
    end

    "BaseIO" <--> "DataHome"
```
**Sources:** [sklearn/datasets/_base.py:35-42](), [sklearn/utils/_bunch.py:1-20](), [sklearn/datasets/_samples_generator.py:1-30]()

### Parameter Validation for Datasets
Dataset functions utilize scikit-learn's internal `validate_params` decorator to ensure input integrity, such as checking `n_samples` intervals or `subset` string options.

**Validation Logic Mapping**
```mermaid
graph LR
    subgraph "Natural Language Constraints"
        "C1"["n_samples must be >= 1"]
        "C2"["subset must be 'train', 'test', or 'all'"]
    end

    subgraph "Code Entity Space"
        "VF"["@validate_params (sklearn.utils._param_validation)"]
        "I1"["Interval(Integral, 1, None)"]
        "S1"["StrOptions({'train', 'test', 'all'})"]
    end

    "C1" -.-> "I1"
    "C2" -.-> "S1"
    "I1" --> "VF"
    "S1" --> "VF"
    "VF" -- "Decorates" --> "fetch_20newsgroups"
    "VF" -- "Decorates" --> "make_classification"
```
**Sources:** [sklearn/datasets/_twenty_newsgroups.py:162-176](), [sklearn/datasets/_samples_generator.py:46-66](), [sklearn/tests/test_public_functions.py:144-182]()

---
**Sources:**
- [sklearn/datasets/_base.py:1-200]()
- [sklearn/datasets/_samples_generator.py:1-100]()
- [sklearn/datasets/_twenty_newsgroups.py:1-100]()
- [sklearn/datasets/_california_housing.py:1-100]()
- [sklearn/datasets/_svmlight_format_io.py:1-100]()

---

# Page: Built-in and Real-world Datasets

# Built-in and Real-world Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sklearn/datasets/_base.py](sklearn/datasets/_base.py)
- [sklearn/datasets/_california_housing.py](sklearn/datasets/_california_housing.py)
- [sklearn/datasets/_covtype.py](sklearn/datasets/_covtype.py)
- [sklearn/datasets/_kddcup99.py](sklearn/datasets/_kddcup99.py)
- [sklearn/datasets/_lfw.py](sklearn/datasets/_lfw.py)
- [sklearn/datasets/_olivetti_faces.py](sklearn/datasets/_olivetti_faces.py)
- [sklearn/datasets/_rcv1.py](sklearn/datasets/_rcv1.py)
- [sklearn/datasets/_species_distributions.py](sklearn/datasets/_species_distributions.py)
- [sklearn/datasets/_twenty_newsgroups.py](sklearn/datasets/_twenty_newsgroups.py)
- [sklearn/datasets/descr/california_housing.rst](sklearn/datasets/descr/california_housing.rst)
- [sklearn/datasets/tests/test_base.py](sklearn/datasets/tests/test_base.py)
- [sklearn/datasets/tests/test_common.py](sklearn/datasets/tests/test_common.py)

</details>



The `sklearn.datasets` module provides a comprehensive set of tools for loading and fetching datasets. These range from small "toy" datasets used for quick algorithm testing to large "real-world" datasets used for benchmarking and research. The module handles local caching, remote downloading via the `fetch_*` API, and data transformation into scikit-learn compatible formats like `Bunch` objects or pandas DataFrames.

## Dataset Loading Infrastructure

The scikit-learn dataset system is built around a centralized caching mechanism and a consistent return object called a `Bunch`.

### Data Home and Caching
Scikit-learn stores downloaded datasets in a local directory to avoid redundant network requests.
- **`get_data_home`**: Returns the path to the scikit-learn data directory. By default, this is `~/scikit_learn_data`, but it can be overridden by the `SCIKIT_LEARN_DATA` environment variable [sklearn/datasets/_base.py:48-86]().
- **`clear_data_home`**: Utility to delete the entire cache content [sklearn/datasets/_base.py:95-110]().
- **`RemoteFileMetadata`**: A `namedtuple` used to define remote assets, including their `filename`, `url`, and `checksum` for integrity verification [sklearn/datasets/_base.py:39-40]().

### Data Return Format: The Bunch Object
Most loaders return a `Bunch` object, which is a dictionary-like container that exposes its keys as attributes [sklearn/datasets/_base.py:31](). Common attributes include:
- `data`: The feature matrix (typically a NumPy array or SciPy sparse matrix).
- `target`: The target values (labels or regression values).
- `DESCR`: A string containing the full description of the dataset.
- `feature_names`: Names of the input features.
- `frame`: A pandas DataFrame containing both `data` and `target` (only if `as_frame=True`) [sklearn/datasets/_base.py:113-128]().

### Mapping Natural Language to Code Entities (Data Flow)

The following diagram illustrates how a user's request for a dataset (e.g., California Housing) flows through the internal utility functions to the local filesystem or remote servers.

**Dataset Fetching Architecture**
```mermaid
graph TD
    User["User Code"] -- "fetch_california_housing()" --> API["sklearn.datasets.fetch_california_housing"]
    API -- "get_data_home()" --> Home["Data Home Path"]
    API -- "_pkl_filepath()" --> CachePath["Local .pkz Path"]
    
    CachePath -- "exists?" --> Check{Cache Exists?}
    Check -- "No" --> Remote["_fetch_remote()"]
    Remote -- "RemoteFileMetadata" --> Download["urllib.request.urlretrieve"]
    Download -- "verify checksum" --> Extract["tarfile.open / np.loadtxt"]
    Extract -- "joblib.dump()" --> CachePath
    
    Check -- "Yes" --> Load["joblib.load()"]
    Load --> Bunch["sklearn.utils.Bunch"]
    Extract --> Bunch
    Bunch --> User
```
Sources: [sklearn/datasets/_california_housing.py:67-166](), [sklearn/datasets/_base.py:48-86](), [sklearn/datasets/_base.py:39-40]()

---

## Toy Datasets

Toy datasets are embedded within the scikit-learn package and do not require downloading. They are typically loaded via `load_*` functions.

| Function | Dataset | Samples | Features | Target |
| :--- | :--- | :--- | :--- | :--- |
| `load_iris` | Iris plants | 150 | 4 | Classification (3 classes) |
| `load_digits` | Optical recognition of handwritten digits | 1797 | 64 | Classification (10 classes) |
| `load_wine` | Wine recognition | 178 | 13 | Classification (3 classes) |
| `load_breast_cancer` | Wisconsin Diagnostic Breast Cancer | 569 | 30 | Classification (2 classes) |
| `load_diabetes` | Diabetes progression | 442 | 10 | Regression |

These loaders often use internal helpers like `load_csv_data` [sklearn/datasets/_base.py:37]().

---

## Real-world Datasets

Real-world datasets are larger and are downloaded upon first request using `fetch_*` functions.

### California Housing
A regression dataset derived from the 1990 U.S. census.
- **Implementation**: It downloads a `.tgz` archive, extracts `cal_housing.data`, and processes it into 8 features (e.g., `MedInc`, `HouseAge`, `AveRooms`) [sklearn/datasets/_california_housing.py:182-206]().
- **Scaling**: The target variable (median house value) is scaled by 100,000 [sklearn/datasets/_california_housing.py:220]().

### 20 Newsgroups
A text classification dataset consisting of ~18,000 newsgroup posts across 20 topics.
- **Logic**: It uses `load_files` internally to traverse a directory structure where subfolders represent categories [sklearn/datasets/_twenty_newsgroups.py:91-94]().
- **Preprocessing**: Includes specialized functions like `strip_newsgroup_header`, `strip_newsgroup_quoting`, and `strip_newsgroup_footer` to clean raw text [sklearn/datasets/_twenty_newsgroups.py:103-160]().

### Labeled Faces in the Wild (LFW)
A dataset of JPEG images of famous people.
- **Image Loading**: Uses the `PIL` (Pillow) library to decode images and convert them into NumPy arrays [sklearn/datasets/_lfw.py:133-143]().
- **Slicing/Resizing**: Supports `slice_` and `resize` parameters to crop or scale faces during loading [sklearn/datasets/_lfw.py:148-159]().

### RCV1 (Reuters Corpus Volume I)
A large, multi-label sparse dataset for text categorization.
- **Data Format**: Loaded as a SciPy CSR matrix due to high dimensionality (47,236 features) [sklearn/datasets/_rcv1.py:170-174]().
- **Splitting**: Follows the official LYRL2004 chronological split into `train` and `test` subsets [sklearn/datasets/_rcv1.py:129-133]().

### KDDCup99
The dataset used for the The Third International Knowledge Discovery and Data Mining Tools Competition.
- **Anomaly Detection**: Frequently used for intrusion detection tasks.
- **Subsets**: Supports specific subsets like `SA`, `SF`, `http`, and `smtp` [sklearn/datasets/_kddcup99.py:99-100]().

---

## Internal Fetching Logic

The `fetch_*` functions rely on a common set of private utilities in `sklearn.datasets._base` to handle the networking and decompression lifecycle.

**Code Entity Relationship: Fetcher Internals**
```mermaid
graph LR
    subgraph "Public API"
        F_COV["fetch_covtype"]
        F_LFW["fetch_lfw_people"]
        F_RCV["fetch_rcv1"]
    end

    subgraph "Internal Utilities (_base.py)"
        FR["_fetch_remote"]
        GDH["get_data_home"]
        LCD["load_csv_data"]
        PKL["_pkl_filepath"]
    end

    subgraph "External Dependencies"
        URL["urllib.request"]
        JOB["joblib"]
    end

    F_COV --> GDH
    F_COV --> FR
    FR --> URL
    F_COV --> JOB
    F_RCV --> PKL
    F_LFW --> GDH
```
Sources: [sklearn/datasets/_covtype.py:186-203](), [sklearn/datasets/_rcv1.py:95-105](), [sklearn/datasets/_base.py:48-86]()

### Key Functions and Parameters

- **`as_frame`**: Many loaders support an `as_frame` parameter. If `True`, the data is converted to a pandas DataFrame using `_convert_data_dataframe` [sklearn/datasets/_base.py:113-128]().
- **`return_X_y`**: If `True`, the loader returns a simple `(data, target)` tuple instead of a `Bunch` object [sklearn/datasets/tests/test_common.py:55-60]().
- **`n_retries` & `delay`**: Modern fetchers (v1.5+) include retry logic for handling intermittent HTTP errors during download [sklearn/datasets/_base.py:42-47]().

Sources:
- `sklearn/datasets/_base.py`: [sklearn/datasets/_base.py:1-128]()
- `sklearn/datasets/_california_housing.py`: [sklearn/datasets/_california_housing.py:67-222]()
- `sklearn/datasets/_twenty_newsgroups.py`: [sklearn/datasets/_twenty_newsgroups.py:71-191]()
- `sklearn/datasets/_lfw.py`: [sklearn/datasets/_lfw.py:82-200]()
- `sklearn/datasets/_rcv1.py`: [sklearn/datasets/_rcv1.py:95-180]()
- `sklearn/datasets/_kddcup99.py`: [sklearn/datasets/_kddcup99.py:69-175]()

---

# Page: Synthetic Data Generation and I/O

# Synthetic Data Generation and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_glmnet.py](benchmarks/bench_glmnet.py)
- [benchmarks/bench_plot_omp_lars.py](benchmarks/bench_plot_omp_lars.py)
- [benchmarks/bench_sgd_regression.py](benchmarks/bench_sgd_regression.py)
- [doc/whats_new/upcoming_changes/sklearn.datasets/34262.fix.rst](doc/whats_new/upcoming_changes/sklearn.datasets/34262.fix.rst)
- [examples/linear_model/plot_omp.py](examples/linear_model/plot_omp.py)
- [sklearn/datasets/_arff_parser.py](sklearn/datasets/_arff_parser.py)
- [sklearn/datasets/_openml.py](sklearn/datasets/_openml.py)
- [sklearn/datasets/_samples_generator.py](sklearn/datasets/_samples_generator.py)
- [sklearn/datasets/_svmlight_format_fast.pyx](sklearn/datasets/_svmlight_format_fast.pyx)
- [sklearn/datasets/_svmlight_format_io.py](sklearn/datasets/_svmlight_format_io.py)
- [sklearn/datasets/tests/test_lfw.py](sklearn/datasets/tests/test_lfw.py)
- [sklearn/datasets/tests/test_openml.py](sklearn/datasets/tests/test_openml.py)
- [sklearn/datasets/tests/test_samples_generator.py](sklearn/datasets/tests/test_samples_generator.py)
- [sklearn/datasets/tests/test_svmlight_format.py](sklearn/datasets/tests/test_svmlight_format.py)
- [sklearn/tests/test_public_functions.py](sklearn/tests/test_public_functions.py)

</details>



This page documents scikit-learn's utilities for creating controlled synthetic datasets and performing specialized I/O operations, including SVMLight/LibSVM format handling and the OpenML dataset interface. These tools are critical for benchmarking algorithms and loading industry-standard sparse data formats.

## 1. Synthetic Data Generation

Scikit-learn provides a suite of functions in `sklearn.datasets._samples_generator.py` to create synthetic datasets with controlled statistical properties such as noise, redundancy, and feature interdependence.

### 1.1 Classification and Regression Generators

The primary generators for supervised learning tasks are `make_classification` and `make_regression`.

*   **`make_classification`**: Creates clusters of points normally distributed around vertices of an $n$-dimensional hypercube [sklearn/datasets/_samples_generator.py:86-92](). It allows for:
    *   **Informative features**: The core signal dimension [sklearn/datasets/_samples_generator.py:116-123]().
    *   **Redundant features**: Linear combinations of informative features [sklearn/datasets/_samples_generator.py:125-127]().
    *   **Repeated features**: Random duplicates of informative/redundant features [sklearn/datasets/_samples_generator.py:129-131]().
    *   **Label Noise**: Controlled via `flip_y`, which randomly reassigns labels [sklearn/datasets/_samples_generator.py:148-152]().

*   **`make_regression`**: Produces a random regression problem by generating a ground truth linear model and adding Gaussian noise [sklearn/datasets/_samples_generator.py:565-570]().

### 1.2 Specialized Generators

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `make_blobs` | Isotropic Gaussian blobs for clustering. | Generates centers and assigns samples to them based on standard deviation [sklearn/datasets/_samples_generator.py:870-875](). |
| `make_multilabel_classification` | Multilabel dataset generation. | Uses a process of generating document/topic distributions to assign multiple labels [sklearn/datasets/_samples_generator.py:361-370](). |
| `make_sparse_coded_signal` | Signal for sparse recovery/dictionary learning. | Generates $y = Xw$ where $w$ is sparse [sklearn/datasets/_samples_generator.py:1223-1230](). |

### Data Flow: Synthetic Generation
The following diagram illustrates the internal composition of features during classification data generation.

```mermaid
graph TD
    subgraph "make_classification Entity Space"
        Gen["make_classification (sklearn/datasets/_samples_generator.py)"]
        HC["_generate_hypercube"]
        SWR["sample_without_replacement (sklearn/utils/random.py)"]
        Shuffle["util_shuffle (sklearn/utils/action.py)"]
    end

    Gen --> HC
    HC --> SWR
    
    subgraph "Feature Composition"
        F1["n_informative"]
        F2["n_redundant (Linear Combos)"]
        F3["n_repeated (Duplicates)"]
        F4["n_useless (Random Noise)"]
    end

    Gen --> F1
    F1 --> F2
    F1 & F2 --> F3
    Gen --> F4
    F1 & F2 & F3 & F4 --> Shuffle --> Result["Bunch(X, y)"]
```
**Sources:** [sklearn/datasets/_samples_generator.py:67-185](), [sklearn/datasets/_samples_generator.py:30-43]().

---

## 2. SVMLight / LibSVM I/O

Scikit-learn implements high-performance loaders and dumpers for the SVMLight format, which is a text-based representation optimized for sparse data (only non-zero features are stored).

### 2.1 Implementation Architecture
The I/O logic is split between a Python wrapper providing validation (`_svmlight_format_io.py`) and a Cython core for performance (`_svmlight_format_fast.pyx`).

*   **`load_svmlight_file`**: Parses the file into a `scipy.sparse.csr_matrix`. It supports multi-label targets (comma-separated) and query IDs (used in Learning to Rank) [sklearn/datasets/_svmlight_format_io.py:56-92]().
*   **`dump_svmlight_file`**: Writes `X` and `y` to the SVMLight format. It handles both dense and sparse inputs efficiently by using specialized Cython loops [sklearn/datasets/_svmlight_format_fast.pyx:180-205]().

### Association: Python to Cython Entities
```mermaid
graph LR
    subgraph "Python API (sklearn/datasets/_svmlight_format_io.py)"
        API_L["load_svmlight_file"]
        API_D["dump_svmlight_file"]
    end

    subgraph "Cython Engine (sklearn/datasets/_svmlight_format_fast.pyx)"
        CY_L["_load_svmlight_file"]
        CY_D["_dump_svmlight_file"]
        CY_GRS["get_sparse_row_string"]
        CY_GDS["get_dense_row_string"]
    end

    API_L -- calls --> CY_L
    API_D -- calls --> CY_D
    CY_D -- "if X.is_sparse" --> CY_GRS
    CY_D -- "if X.is_dense" --> CY_GDS
```
**Sources:** [sklearn/datasets/_svmlight_format_io.py:24-27](), [sklearn/datasets/_svmlight_format_fast.pyx:18-20](), [sklearn/datasets/_svmlight_format_fast.pyx:180-189]().

---

## 3. OpenML Dataset Fetcher

The `fetch_openml` function provides an interface to the OpenML repository, primarily using the ARFF (Attribute-Relation File Format) standard.

### 3.1 Fetching Mechanism
The fetcher implements a robust networked data flow:
1.  **URL Discovery**: Queries the OpenML API to find data IDs and metadata [sklearn/datasets/_openml.py:37-40]().
2.  **Caching**: Downloads are cached locally in the `scikit_learn_data` directory as `.gz` files [sklearn/datasets/_openml.py:46-48]().
3.  **Corruption Recovery**: If a cached file is corrupted, the system automatically unlinks the local file and retries the download [sklearn/datasets/_openml.py:63-74]().
4.  **Parsing**: ARFF files are parsed using either `liac-arff` (for sparse data) or `pandas` (for high-performance dense data loading) [sklearn/datasets/_arff_parser.py:108-121]().

### 3.2 Key Classes and Functions
*   **`_open_openml_url`**: Handles the low-level HTTP requests, retries, and Gzip stream management [sklearn/datasets/_openml.py:146-174]().
*   **`_liac_arff_parser`**: Specifically handles `COO` (Coordinate) format for sparse OpenML datasets [sklearn/datasets/_arff_parser.py:170-176]().
*   **`_retry_on_network_error`**: A decorator that manages retries for transient network issues, excluding specific OpenML error codes like 412 [sklearn/datasets/_openml.py:107-128]().

**Sources:** [sklearn/datasets/_openml.py:27-35](), [sklearn/datasets/_arff_parser.py:1-20](), [doc/whats_new/upcoming_changes/sklearn.datasets/34262.fix.rst:1-3]().

## 4. Parameter Validation
All synthetic generators and I/O functions use the `validate_params` decorator to enforce input constraints. These constraints are defined in the `_parameter_constraints` dictionary for each function, specifying allowed types (e.g., `Integral`, `Interval`, `StrOptions`) [sklearn/datasets/_samples_generator.py:46-66](), [sklearn/datasets/_svmlight_format_io.py:38-55]().

**Sources:** [sklearn/tests/test_public_functions.py:39-65]().

---

# Page: Glossary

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