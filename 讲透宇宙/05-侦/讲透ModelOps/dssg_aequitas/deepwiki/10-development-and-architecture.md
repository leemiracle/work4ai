<!-- source: DeepWiki mcp.deepwiki.com · repo dssg/aequitas · page 10 Development and Architecture · fetched 2026-11-28 -->

# Development and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.rst](AUTHORS.rst)
- [LICENSE](LICENSE)
- [examples/readme.rst](examples/readme.rst)
- [pyproject.toml](pyproject.toml)
- [src/aequitas/plot/commons/helpers.py](src/aequitas/plot/commons/helpers.py)
- [uv.lock](uv.lock)

</details>



This document provides technical guidance for developers working on or extending the aequitas codebase. It covers the internal system design, package structure, key architectural patterns, and contribution guidelines. For information about using aequitas as an end user, see [Quick Start Guide](#1.2). For details about the core bias detection algorithms, see [Core Bias Detection System](#2).

## System Overview

Aequitas is architected as a modular Python package with multiple user-facing interfaces and a shared core engine. The system follows a layered architecture where different interfaces (Python API, web application, CLI) converge on the same core fairness evaluation pipeline.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        PythonAPI["Python API<br/>aequitas.Audit"]
        WebApp["Flask Web App<br/>aequitas_webapp"]
        CLI["CLI Tool<br/>aequitas-report"]
    end
    
    subgraph "Core Processing Pipeline"
        DataPrep["Data Preprocessing<br/>preprocess_input_df"]
        GroupAnalysis["Group Analysis<br/>aequitas.Group"]
        BiasCalc["Bias Calculation<br/>aequitas.Bias"]
        FairnessEval["Fairness Evaluation<br/>aequitas.Fairness"]
    end
    
    subgraph "Fair ML Extensions"
        Experiments["Experiment Framework<br/>aequitas_ml.experiments"]
        PreMethods["Preprocessing Methods<br/>aequitas_ml.preprocessing"]
        InMethods["Inprocessing Methods<br/>aequitas_ml.inprocessing"]
        PostMethods["Postprocessing Methods<br/>aequitas_ml.postprocessing"]
    end
    
    subgraph "Output Generation"
        Plotting["Visualization<br/>aequitas.plot"]
        Reports["Report Generation<br/>audit_report_markdown"]
    end
    
    PythonAPI --> DataPrep
    WebApp --> DataPrep
    CLI --> DataPrep
    
    DataPrep --> GroupAnalysis
    GroupAnalysis --> BiasCalc
    BiasCalc --> FairnessEval
    
    FairnessEval --> Plotting
    FairnessEval --> Reports
    
    Experiments --> PreMethods
    Experiments --> InMethods
    Experiments --> PostMethods
```

Sources: [pyproject.toml:1-52](), [uv.lock:13-56]()

## Package Structure and Dependencies

### Core Dependencies Architecture

The package uses a layered dependency structure with core libraries and optional extras:

```mermaid
graph TB
    subgraph "Core Dependencies"
        pandas["pandas >= 2.0.3"]
        numpy["numpy >= 1.24.4"]
        scipy["scipy >= 1.10.1"]
        matplotlib["matplotlib >= 3.7.5"]
        altair["altair >= 5.4.0"]
    end
    
    subgraph "Fair ML Dependencies"
        optuna["optuna >= 3.6.1"]
        fairgbm["fairgbm >= 0.9.14"]
        fairlearn["fairlearn >= 0.10.0"]
        aif360["aif360 >= 0.6.1"]
        lightgbm["lightgbm >= 4.5.0"]
        hydra["hydra-core >= 1.3.2"]
    end
    
    subgraph "Optional Extensions"
        cli_deps["CLI Dependencies<br/>sqlalchemy, tabulate<br/>xhtml2pdf, markdown2"]
        webapp_deps["Web App Dependencies<br/>flask, flask-bootstrap"]
    end
    
    Core --> "aequitas.Group"
    Core --> "aequitas.Bias"
    Core --> "aequitas.Fairness"
    Fair_ML --> "aequitas_ml.experiments"
    Optional --> "aequitas-report CLI"
    Optional --> "Flask Web Interface"
```

Sources: [pyproject.toml:7-39](), [uv.lock:59-94]()

### Package Entry Points

The package defines multiple entry points for different usage patterns:

| Interface | Entry Point | Target Module |
|-----------|-------------|---------------|
| Python API | `import aequitas` | Direct module imports |
| CLI | `aequitas-report` | Command-line script |
| Web App | `python -m aequitas_webapp` | Flask application |

Sources: [pyproject.toml:28-39]()

## Core Component Architecture

### Data Flow Pipeline

The core aequitas processing follows a strict pipeline pattern:

```mermaid
flowchart LR
    subgraph "Input Validation"
        RawData["Raw DataFrame"]
        Validation["Column Validation<br/>score, label_value<br/>protected attributes"]
        CleanData["Validated DataFrame"]
    end
    
    subgraph "Group Analysis"
        ConfusionMatrix["Confusion Matrix<br/>Generation per Group"]
        BaseMetrics["Base Metrics<br/>TPR, FPR, PPV, etc."]
        GroupResults["Group-level Results"]
    end
    
    subgraph "Bias Calculation"
        ReferenceGroup["Reference Group<br/>Selection Strategy"]
        DisparityCalc["Disparity Calculation<br/>Ratios & Differences"]
        StatTests["Statistical Significance<br/>Testing"]
        BiasResults["Bias Analysis Results"]
    end
    
    subgraph "Fairness Evaluation"
        Thresholds["Fairness Thresholds<br/>Configuration"]
        FairnessTests["Pass/Fail<br/>Determinations"]
        OverallResults["Overall Fairness<br/>Assessment"]
    end
    
    RawData --> Validation
    Validation --> CleanData
    CleanData --> ConfusionMatrix
    ConfusionMatrix --> BaseMetrics
    BaseMetrics --> GroupResults
    GroupResults --> ReferenceGroup
    ReferenceGroup --> DisparityCalc
    DisparityCalc --> StatTests
    StatTests --> BiasResults
    BiasResults --> Thresholds
    Thresholds --> FairnessTests
    FairnessTests --> OverallResults
```

Sources: System architecture diagrams provided

### Key Class Relationships

```mermaid
classDiagram
    class Audit {
        +DataFrame df
        +dict config
        +preprocess_input_df()
        +get_crosstabs()
        +get_disparity_min_metric()
        +get_group_value_fairness()
    }
    
    class Group {
        +get_crosstabs()
        +list_absolute_metrics()
        +get_confusion_matrix()
    }
    
    class Bias {
        +get_disparity_min_metric()
        +get_disparity_major_group()
        +get_disparity_predefined_groups()
    }
    
    class Fairness {
        +get_group_value_fairness()
        +get_group_attribute_fairness()
        +get_overall_fairness()
    }
    
    class Plot {
        +summary()
        +disparity_bubble_chart()
        +pareto_plot()
    }
    
    Audit --> Group : uses
    Audit --> Bias : uses
    Audit --> Fairness : uses
    Audit --> Plot : generates
    Group --> Bias : provides input
    Bias --> Fairness : provides input
```

Sources: System architecture diagrams provided

## Extension Points for Developers

### Adding New Fairness Metrics

Developers can extend aequitas by adding new fairness metrics. The system supports metric extension through:

1. **Group-level metrics**: Add new confusion matrix-based calculations
2. **Bias metrics**: Add new disparity calculation methods  
3. **Fairness measures**: Add new threshold-based evaluations

### Fair ML Method Integration

The `aequitas_ml` package provides extension points for bias mitigation:

```mermaid
graph TB
    subgraph "Preprocessing Extensions"
        LabelFlipping["LabelFlipping<br/>Label modification"]
        PrevalenceSampling["PrevalenceSampling<br/>Dataset resampling"]
        FeatureSupp["Feature Suppression<br/>Attribute removal"]
    end
    
    subgraph "Inprocessing Extensions"
        FairGBM["FairGBM<br/>Constrained training"]
        FairlearnInteg["Fairlearn Integration<br/>Multiple algorithms"]
    end
    
    subgraph "Postprocessing Extensions"
        ThresholdOpt["Threshold Optimization<br/>Group-specific cutoffs"]
        BalancedThresh["Balanced Thresholds<br/>Multi-group optimization"]
    end
    
    subgraph "Experiment Framework"
        OptunaOpt["Optuna Optimization<br/>Hyperparameter tuning"]
        ParetoAnalysis["Pareto Analysis<br/>Trade-off visualization"]
    end
    
    Preprocessing --> OptunaOpt
    Inprocessing --> OptunaOpt
    Postprocessing --> OptunaOpt
    OptunaOpt --> ParetoAnalysis
```

Sources: System architecture diagrams provided

### Visualization Extensions

The plotting system uses Altair and provides helper functions for chart generation:

Key utilities in [src/aequitas/plot/commons/helpers.py:8-91]():
- `no_axis()`: Creates invisible axes for clean layouts
- `millify()`: Humanizes large numbers for display
- `transform_ratio()`: Transforms disparity ratios for visualization
- `get_chart_metadata()`: Generates chart export metadata

Sources: [src/aequitas/plot/commons/helpers.py:1-91]()

## Development Environment Setup

### Package Management

The project uses `uv` for dependency management with strict version locking:

```mermaid
flowchart LR
    subgraph "Development Tools"
        uv["uv package manager"]
        ruff["ruff linter/formatter"]
        pytest["pytest testing"]
        coverage["pytest-cov coverage"]
    end
    
    subgraph "Build System"
        hatch["hatchling build backend"]
        pyproject["pyproject.toml config"]
    end
    
    subgraph "Development Workflow"
        install["uv sync"]
        test["pytest --cov"]
        lint["ruff check"]
        format["ruff format"]
    end
    
    uv --> install
    pytest --> test
    ruff --> lint
    ruff --> format
    hatch --> pyproject
```

### Development Dependencies

Development tools are defined separately from runtime dependencies:

- **Linting**: `ruff >= 0.6.2` for code formatting and style checking
- **Testing**: `pytest >= 8.3.2` with `pytest-cov >= 5.0.0` for coverage
- **Development**: `ipykernel >= 6.29.5` for Jupyter notebook support

Sources: [pyproject.toml:46-51](), [uv.lock:50-56]()

## Contributing Guidelines

### Project Governance

The project is developed by the Center for Data Science and Public Policy at the University of Chicago with multiple contributors:

**Development Lead**: Center for Data Science and Public Policy, University of Chicago

**Key Contributors**:
- Pedro Saleiro
- Benedict Kuester  
- Abby Stevens
- Ari Anisfeld
- Loren Hinkson
- Jesse London
- Rayid Ghani

Sources: [AUTHORS.rst:1-20]()

### License

The project uses the MIT License, allowing broad usage and modification rights while requiring attribution.

Sources: [LICENSE:1-22]()

### Code Standards

1. **Python Version Support**: Python 3.8 through 3.11 (3.12+ support pending)
2. **Code Style**: Enforced via `ruff` linting and formatting
3. **Testing**: Required test coverage via `pytest`
4. **Documentation**: Comprehensive docstrings and examples required

Sources: [pyproject.toml:6]()

### Development Workflow

```mermaid
flowchart TB
    subgraph "Local Development"
        clone["git clone repository"]
        setup["uv sync --dev"]
        develop["Make changes"]
        test_local["pytest --cov"]
        lint_local["ruff check --fix"]
    end
    
    subgraph "Contribution Process"
        branch["Create feature branch"]
        commit["Commit changes"]
        push["Push to fork"]
        pr["Create Pull Request"]
    end
    
    subgraph "CI/CD Pipeline"
        test_ci["Automated testing"]
        lint_ci["Code quality checks"]
        coverage_ci["Coverage reporting"]
        review["Code review"]
    end
    
    clone --> setup
    setup --> develop
    develop --> test_local
    test_local --> lint_local
    lint_local --> branch
    branch --> commit
    commit --> push
    push --> pr
    pr --> test_ci
    test_ci --> lint_ci
    lint_ci --> coverage_ci
    coverage_ci --> review
```

Sources: [pyproject.toml:46-51]()