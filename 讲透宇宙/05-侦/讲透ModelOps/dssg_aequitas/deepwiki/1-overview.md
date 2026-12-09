<!-- source: DeepWiki mcp.deepwiki.com · repo dssg/aequitas · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_images/aequitas_logo.svg](docs/_images/aequitas_logo.svg)
- [docs/_images/diagram.svg](docs/_images/diagram.svg)
- [docs/_images/disparity_chart.svg](docs/_images/disparity_chart.svg)
- [docs/_images/pareto_example.png](docs/_images/pareto_example.png)
- [docs/_images/summary_chart.svg](docs/_images/summary_chart.svg)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [src/aequitas/__init__.py](src/aequitas/__init__.py)
- [src/aequitas/version.py](src/aequitas/version.py)

</details>



This document provides a comprehensive overview of the aequitas codebase, a bias auditing and Fair ML toolkit designed for data scientists, machine learning researchers, and policymakers. Aequitas enables systematic bias detection in machine learning models and provides methods for bias mitigation through Fair ML techniques in binary classification settings.

For specific implementation details of bias detection algorithms, see [Core Bias Detection System](#2). For user interface guides, see [User Interfaces](#3). For bias mitigation techniques, see [Fair ML Methods and Experiments](#4).

## System Purpose and Architecture

Aequitas is built around a core mathematical pipeline that transforms model predictions and sensitive attributes into fairness assessments. The system supports three primary use cases: bias auditing of existing models, experimentation with Fair ML methods, and systematic evaluation of fairness-accuracy trade-offs.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        WebApp["Flask Web Application"]
        CLI["aequitas-report CLI"]
        PythonAPI["Python API (Audit class)"]
    end
    
    subgraph "Core Processing Pipeline"
        Preprocessing["preprocess_input_df"]
        Group["Group.get_crosstabs"]
        Bias["Bias calculation methods"]
        Fairness["Fairness evaluation"]
    end
    
    subgraph "Fair ML Methods"
        PreprocessingMethods["LabelFlipping, PrevalenceSampling"]
        InprocessingMethods["FairGBM, Fairlearn"]
        PostprocessingMethods["GroupThreshold, BalancedGroupThreshold"]
    end
    
    subgraph "Output Generation"
        Plotting["Altair-based visualization"]
        Reports["Markdown/HTML/PDF reports"]
    end
    
    subgraph "Data Management"
        Datasets["COMPAS, FolkTables, BankAccountFraud"]
        Experiments["Optuna-based optimization"]
    end
    
    WebApp --> Preprocessing
    CLI --> Preprocessing
    PythonAPI --> Preprocessing
    
    Preprocessing --> Group
    Group --> Bias
    Bias --> Fairness
    
    Fairness --> Plotting
    Fairness --> Reports
    
    Experiments --> PreprocessingMethods
    Experiments --> InprocessingMethods
    Experiments --> PostprocessingMethods
    
    PreprocessingMethods --> Group
    InprocessingMethods --> Group
    PostprocessingMethods --> Group
```

Sources: [setup.py:40-82](), [src/aequitas/__init__.py:1-5](), [README.md:9-11]()

## Core Components

### Bias Detection Pipeline

The mathematical core of aequitas follows a three-stage pipeline implemented through key classes:

```mermaid
flowchart LR
    subgraph "Input Processing"
        DataFrame["pandas DataFrame"]
        InputValidation["preprocess_input_df"]
    end
    
    subgraph "Group Analysis"
        GroupClass["Group class"]
        GetCrosstabs["get_crosstabs()"]
        ConfusionMatrix["Confusion matrices by group"]
    end
    
    subgraph "Bias Calculation"
        BiasClass["Bias class"]
        DisparityMethods["get_disparity_min_metric()<br/>get_disparity_major_group()<br/>get_disparity_predefined_groups()"]
    end
    
    subgraph "Fairness Evaluation"
        FairnessClass["Fairness class"]
        FairnessMethods["get_group_value_fairness()<br/>get_group_attribute_fairness()<br/>get_overall_fairness()"]
    end
    
    DataFrame --> InputValidation
    InputValidation --> GroupClass
    GroupClass --> GetCrosstabs
    GetCrosstabs --> ConfusionMatrix
    ConfusionMatrix --> BiasClass
    BiasClass --> DisparityMethods
    DisparityMethods --> FairnessClass
    FairnessClass --> FairnessMethods
```

This pipeline processes datasets containing model predictions (`score`), true labels (`label_value`), and sensitive attributes to generate comprehensive fairness assessments. Each stage produces structured outputs that feed into visualization and reporting systems.

Sources: [README.md:55-67](), [README.md:222-251]()

### User Interface Architecture

Aequitas provides three distinct interfaces that converge on the same core processing engine:

```mermaid
graph TD
    subgraph "Web Interface"
        FlaskApp["Flask web application"]
        UploadPage["File upload interface"]
        ConfigPage["Fairness configuration"]
        ResultsPage["Interactive visualizations"]
    end
    
    subgraph "Command Line"
        AequitasReport["aequitas-report command"]
        CLIArgs["--input, --config, --output-folder"]
        BatchProcessing["Automated report generation"]
    end
    
    subgraph "Python API"
        AuditClass["Audit(df)"]
        DirectMethods["audit.summary_plot(), audit.disparity_plot()"]
        ClassBasedAPI["Group(), Bias(), Fairness()"]
    end
    
    subgraph "Configuration System"
        YAMLConfig["YAML configuration files"]
        ConfigParams["ref_groups_method, fairness_threshold, fairness_measures"]
    end
    
    subgraph "Shared Processing"
        CoreEngine["Core Fairness Engine"]
        OutputGeneration["Plots and Reports"]
    end
    
    FlaskApp --> CoreEngine
    AequitasReport --> CoreEngine
    AuditClass --> CoreEngine
    
    YAMLConfig --> ConfigPage
    YAMLConfig --> CLIArgs
    YAMLConfig --> CoreEngine
    
    CoreEngine --> OutputGeneration
```

Sources: [setup.py:77-81](), [README.md:68-85]()

## Fair ML Methods Framework

The Fair ML component provides bias mitigation techniques organized by intervention stage:

```mermaid
graph TB
    subgraph "Preprocessing Methods"
        LabelFlipping["LabelFlipping"]
        PrevalenceSampling["PrevalenceSampling"] 
        CorrelationSuppression["CorrelationSuppression"]
        FeatureImportanceSuppression["FeatureImportanceSuppression"]
        DataRepairer["DataRepairer"]
        Massaging["Massaging"]
    end
    
    subgraph "Inprocessing Methods"
        FairGBM["FairGBM"]
        FairlearnClassifier["FairlearnClassifier"]
    end
    
    subgraph "Postprocessing Methods"
        GroupThreshold["GroupThreshold"]
        BalancedGroupThreshold["BalancedGroupThreshold"]
    end
    
    subgraph "Experiment Framework"
        DefaultExperiment["DefaultExperiment"]
        CustomExperiment["Experiment"]
        OptunaOptimizer["Optuna optimization"]
        ParetoAnalysis["Pareto front analysis"]
    end
    
    subgraph "Built-in Datasets"
        COMPAS["COMPAS dataset"]
        FolkTables["FolkTables variants"]
        BankAccountFraud["BankAccountFraud"]
    end
    
    DefaultExperiment --> LabelFlipping
    DefaultExperiment --> FairGBM
    DefaultExperiment --> GroupThreshold
    
    CustomExperiment --> OptunaOptimizer
    OptunaOptimizer --> ParetoAnalysis
    
    COMPAS --> DefaultExperiment
    FolkTables --> DefaultExperiment
    BankAccountFraud --> DefaultExperiment
```

Sources: [README.md:87-104](), [README.md:153-218]()

## Key Workflows

### Bias Auditing Workflow

For bias detection, users provide a pandas DataFrame with required columns (`label`, `score`, sensitive attributes) and receive comprehensive fairness assessments:

1. **Data Preprocessing**: Validation and type conversion via `preprocess_input_df`
2. **Group Analysis**: Confusion matrix generation through `Group.get_crosstabs`
3. **Disparity Calculation**: Multiple reference group methods in `Bias` class
4. **Fairness Assessment**: Pass/fail determinations using configurable thresholds
5. **Visualization**: Interactive charts via `audit.summary_plot()` and `audit.disparity_plot()`

### Fair ML Experimentation Workflow

For bias mitigation experiments, the system supports systematic evaluation of fairness interventions:

1. **Dataset Configuration**: Built-in datasets or custom data preparation
2. **Method Selection**: Preprocessing, inprocessing, or postprocessing techniques
3. **Hyperparameter Optimization**: Optuna-based search with fairness-accuracy objectives
4. **Pareto Analysis**: Trade-off visualization between fairness and performance metrics
5. **Artifact Management**: Model persistence and result tracking

Sources: [README.md:92-104](), [README.md:110-141]()

## Technical Foundation

The codebase is structured as a Python package with optional web and CLI components. Core dependencies include pandas for data manipulation, Altair for visualization, and Optuna for hyperparameter optimization. The system supports Python 3.7-3.11 and provides extensible interfaces for custom fairness methods.

Entry points are defined for command-line access via `aequitas-report`, while the Python API centers around the `Audit` class for programmatic access. Configuration is managed through YAML files that specify fairness thresholds, reference group methods, and evaluation metrics.

Sources: [setup.py:12-82](), [src/aequitas/version.py:1-2]()

---

