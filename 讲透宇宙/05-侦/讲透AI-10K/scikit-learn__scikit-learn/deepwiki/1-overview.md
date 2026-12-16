<!-- source: DeepWiki mcp.deepwiki.com · repo scikit-learn/scikit-learn · page 1 Overview · fetched 2026-11-19 -->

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

