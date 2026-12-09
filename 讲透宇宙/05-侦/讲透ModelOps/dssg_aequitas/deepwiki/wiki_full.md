# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [src/aequitas/__init__.py](src/aequitas/__init__.py)
- [src/aequitas/plot/commons/helpers.py](src/aequitas/plot/commons/helpers.py)
- [src/aequitas/version.py](src/aequitas/version.py)
- [uv.lock](uv.lock)

</details>



This page covers installing the aequitas bias and fairness audit toolkit, understanding its dependencies, and initial configuration. This includes basic pip installation, optional component installation (web interface, CLI tools), and development setup.

For information about using aequitas after installation, see the [Quick Start Guide](#1.2). For production deployment configuration, see [Deployment and Infrastructure](#8).

## System Requirements

Aequitas requires Python 3.8 or higher (up to Python 3.11). The package is distributed through PyPI and can be installed using standard Python package managers.

**Supported Python Versions:**
- Python 3.8, 3.9, 3.10, 3.11

## Installation Methods

### Basic Installation

Install the core aequitas package with essential bias detection capabilities:

```bash
pip install aequitas
```

This installs the core fairness audit functionality including the `Group`, `Bias`, and `Fairness` classes, basic plotting capabilities, and the Python API.

### Installation with Optional Components

Aequitas provides optional component groups for extended functionality:

```bash
# Install with web application support
pip install aequitas[webapp]

# Install with command-line interface support  
pip install aequitas[cli]

# Install with all optional components
pip install aequitas[webapp,cli]
```

**Sources:** [setup.py:58-61](), [pyproject.toml:28-39]()

## Package Structure and Entry Points

The installation creates several access points to aequitas functionality:

```mermaid
graph TB
    subgraph "Installation Artifacts"
        PyPIPackage["aequitas PyPI Package"]
        CorePackage["Core Package<br/>src/aequitas/"]
        CLIEntry["CLI Entry Point<br/>aequitas-report"]
    end
    
    subgraph "Import Structure"
        MainInit["__init__.py<br/>Audit class"]
        VersionModule["version.py<br/>__version__"]
        SubModules["Submodules<br/>group, bias, fairness, plot"]
    end
    
    subgraph "Command Line Access"
        CLICommand["aequitas-report command"]
        CLITarget["aequitas_cli.aequitas_audit:main"]
    end
    
    PyPIPackage --> CorePackage
    CorePackage --> MainInit
    CorePackage --> VersionModule  
    CorePackage --> SubModules
    
    CLIEntry --> CLICommand
    CLICommand --> CLITarget
```

**Sources:** [setup.py:77-81](), [src/aequitas/__init__.py:1-4]()

## Dependency Overview

Aequitas has three dependency categories managed through different installation extras:

| Category | Extra Flag | Key Dependencies | Purpose |
|----------|------------|------------------|---------|
| Core | (default) | pandas, numpy, scipy, matplotlib, altair | Data processing, statistical analysis, visualization |
| Web Application | `webapp` | flask, flask-bootstrap | Interactive web interface |
| Command Line | `cli` | sqlalchemy, tabulate, xhtml2pdf, ohio, markdown2 | Report generation, database connectivity |

### Core Dependencies Detail

```mermaid
graph TB
    subgraph "Data Processing Layer"
        Pandas["pandas>=2.0.3<br/>DataFrames"]
        Numpy["numpy>=1.24.4<br/>Numerical arrays"]
        Scipy["scipy>=1.10.1<br/>Statistical functions"]
    end
    
    subgraph "Visualization Layer"  
        Matplotlib["matplotlib>=3.7.5<br/>Base plotting"]
        Seaborn["seaborn>=0.13.2<br/>Statistical plots"]
        Altair["altair>=5.4.0<br/>Interactive charts"]
    end
    
    subgraph "Fair ML Layer"
        Optuna["optuna>=3.6.1<br/>Hyperparameter optimization"]
        AIF360["aif360>=0.6.1<br/>Fairness algorithms"]
        FairGBM["fairgbm>=0.9.14<br/>Fair gradient boosting"]
        Fairlearn["fairlearn>=0.10.0<br/>Fair ML methods"]
    end
    
    subgraph "Configuration Layer"
        PyYAML["pyyaml>=6.0.2<br/>Config files"]
        HydraCore["hydra-core>=1.3.2<br/>Config management"]
        Validators["validators>=0.33.0<br/>Input validation"]
    end
```

**Sources:** [pyproject.toml:7-26](), [uv.lock:16-35]()

## Development Installation

For development work on aequitas itself:

```bash
# Clone the repository
git clone https://github.com/dssg/aequitas
cd aequitas

# Install in development mode with all extras
pip install -e .[webapp,cli]

# Or using uv (if available)
uv sync --dev
```

Development dependencies include testing and code quality tools:
- `pytest>=8.3.2` - Testing framework
- `pytest-cov>=5.0.0` - Coverage reporting  
- `ruff>=0.6.2` - Code formatting and linting
- `ipykernel>=6.29.5` - Jupyter notebook support

**Sources:** [pyproject.toml:45-51](), [uv.lock:50-56]()

## Installation Verification

Verify your installation by importing the main components:

```python
# Test basic installation
import aequitas
print(aequitas.__version__)

# Test core functionality access
from aequitas import Audit
from aequitas.group import Group
from aequitas.bias import Bias
from aequitas.fairness import Fairness

# Test CLI installation (if installed with cli extra)
import subprocess
result = subprocess.run(['aequitas-report', '--help'], 
                       capture_output=True, text=True)
print("CLI available:" if result.returncode == 0 else "CLI not available")
```

## Configuration Management

Aequitas uses YAML configuration files for default settings. The configuration system is built on Hydra-Core for flexible parameter management:

```mermaid
graph LR
    subgraph "Configuration Sources"
        DefaultConfig["Default YAML configs"]
        UserConfig["User-provided configs"]
        CLIArgs["Command-line arguments"]
    end
    
    subgraph "Configuration Processing"
        HydraCore["hydra-core<br/>Config composition"]
        PyYAML["pyyaml<br/>YAML parsing"]
        Validators["validators<br/>Input validation"]
    end
    
    subgraph "Application Components"
        WebApp["Flask web application"]
        CLITool["aequitas-report CLI"]
        PythonAPI["Direct Python usage"]
    end
    
    DefaultConfig --> HydraCore
    UserConfig --> HydraCore  
    CLIArgs --> HydraCore
    
    HydraCore --> PyYAML
    HydraCore --> Validators
    
    PyYAML --> WebApp
    PyYAML --> CLITool
    Validators --> PythonAPI
```

The package installs with sensible defaults. Custom configuration is typically provided when using the CLI or web interface.

**Sources:** [pyproject.toml:19-21](), [setup.py:77-81]()

## Package Metadata and Versioning

The installation provides version information and package metadata:

- **Current Version:** Retrieved from [src/aequitas/version.py:1]()
- **Package Name:** `aequitas` 
- **License:** MIT
- **Python Support:** 3.8-3.11
- **Development Status:** Beta (Development Status :: 4 - Beta)

Version information is accessible programmatically:

```python
import aequitas
print(f"Aequitas version: {aequitas.__version__}")
```

**Sources:** [setup.py:17-18](), [setup.py:39-76](), [src/aequitas/version.py:1]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_images/aequitas_logo.svg](docs/_images/aequitas_logo.svg)
- [docs/_images/diagram.svg](docs/_images/diagram.svg)
- [docs/_images/disparity_chart.svg](docs/_images/disparity_chart.svg)
- [docs/_images/pareto_example.png](docs/_images/pareto_example.png)
- [docs/_images/summary_chart.svg](docs/_images/summary_chart.svg)

</details>



This guide provides a 30-second introduction to using aequitas for immediate bias detection and Fair ML experimentation. It covers the essential workflows to get you started with bias auditing and fairness-aware machine learning using the Python API.

For comprehensive installation instructions, see [Installation and Setup](#1.1). For detailed coverage of the core bias detection algorithms, see [Core Bias Detection System](#2). For information about the web interface and CLI tools, see [User Interfaces](#3).

## Basic Bias Auditing

The primary entry point for bias auditing is the `Audit` class, which implements the core Group→Bias→Fairness pipeline.

### Data Requirements

Your data must be a pandas DataFrame with this structure:

| Column | Description | Required |
|--------|-------------|----------|
| `label_value` | Ground truth labels (0/1) | Yes |
| `score` | Model predictions/scores | Yes |
| `sensitive_attribute` | Protected attribute(s) | Yes (≥1) |

```python
from aequitas import Audit

# Create audit object
audit = Audit(df)

# Generate summary visualization
audit.summary_plot(["tpr", "fpr", "pprev"])

# Generate disparity analysis for specific attribute
audit.disparity_plot(attribute="race", metrics=["fpr"])
```

### Core Audit Workflow

```mermaid
flowchart LR
    DataFrame["pandas.DataFrame"] --> Audit["Audit(df)"]
    Audit --> Group["Group.get_crosstabs()"]
    Group --> Bias["Bias.get_disparity_*()"]
    Bias --> Fairness["Fairness.get_*_fairness()"]
    Fairness --> SummaryPlot["audit.summary_plot()"]
    Fairness --> DisparityPlot["audit.disparity_plot()"]
```

Sources: [README.md:68-85](), [README.md:55-66]()

## Fair ML Experimentation

For systematic fairness research and bias mitigation, use the experiment framework:

```python
from aequitas.flow import DefaultExperiment

# Create experiment
experiment = DefaultExperiment.from_pandas(
    dataset, 
    target_feature="label", 
    sensitive_feature="race", 
    experiment_size="small"
)

# Run experiment
experiment.run()

# Visualize results
experiment.plot_pareto()
```

### Experiment Pipeline

```mermaid
flowchart TD
    Dataset["Dataset"] --> DefaultExperiment["DefaultExperiment.from_pandas()"]
    DefaultExperiment --> PreMethods["Preprocessing Methods"]
    DefaultExperiment --> InMethods["Inprocessing Methods"] 
    DefaultExperiment --> PostMethods["Postprocessing Methods"]
    
    PreMethods --> PrevalenceSampling["PrevalenceSampling"]
    PreMethods --> LabelFlipping["LabelFlipping"]
    
    InMethods --> FairGBM["FairGBM"]
    InMethods --> FairlearnClassifier["FairlearnClassifier"]
    
    PostMethods --> GroupThreshold["GroupThreshold"]
    PostMethods --> BalancedGroupThreshold["BalancedGroupThreshold"]
    
    PrevalenceSampling --> OptunaOptimizer["Optuna Optimizer"]
    FairGBM --> OptunaOptimizer
    GroupThreshold --> OptunaOptimizer
    
    OptunaOptimizer --> ParetoPlot["experiment.plot_pareto()"]
```

Sources: [README.md:89-104](), [README.md:153-218]()

## Method-Level Usage

For granular control, use individual Fair ML methods:

### Preprocessing Example
```python
from aequitas.flow.methods.preprocessing import PrevalenceSampling

sampler = PrevalenceSampling()
sampler.fit(dataset.train.X, dataset.train.y, dataset.train.s)
X_sample, y_sample, s_sample = sampler.transform(dataset.train.X, dataset.train.y, dataset.train.s)
```

### Inprocessing Example
```python
from aequitas.flow.methods.inprocessing import FairGBM

model = FairGBM()
model.fit(X_sample, y_sample, s_sample)
scores_test = model.predict_proba(dataset.test.X, dataset.test.y, dataset.test.s)
```

### Postprocessing Example
```python
from aequitas.flow.methods.postprocessing import BalancedGroupThreshold

threshold = BalancedGroupThreshold("top_pct", 0.1, "fpr")
threshold.fit(dataset.validation.X, scores_val, dataset.validation.y, dataset.validation.s)
corrected_scores = threshold.transform(dataset.test.X, scores_test, dataset.test.s)
```

Sources: [README.md:114-141]()

## Interface Options

Aequitas provides three ways to interact with the system:

```mermaid
graph TB
    subgraph Interfaces["User Interfaces"]
        PythonAPI["Python API<br/>from aequitas import Audit"]
        WebApp["Web Application<br/>Flask-based UI"]
        CLI["Command Line<br/>aequitas-report"]
    end
    
    subgraph Core["Core Engine"]
        Group["Group"]
        Bias["Bias"] 
        Fairness["Fairness"]
        Preprocessing["preprocess_input_df()"]
    end
    
    PythonAPI --> Preprocessing
    WebApp --> Preprocessing
    CLI --> Preprocessing
    
    Preprocessing --> Group
    Group --> Bias
    Bias --> Fairness
```

Sources: [README.md:68-72](), system architecture analysis

## Example Notebooks

The following Colab notebooks provide hands-on examples:

| Notebook | Purpose |
|----------|---------|
| [COMPAS Demo](https://colab.research.google.com/github/dssg/aequitas/blob/notebooks/compas_demo.ipynb) | Complete bias audit walkthrough |
| [Model Correction](https://colab.research.google.com/github/dssg/aequitas/blob/notebooks/aequitas_flow_model_audit_and_correct.ipynb) | Bias detection and correction |
| [Fair ML Experiment](https://colab.research.google.com/github/dssg/aequitas/blob/notebooks/aequitas_flow_experiment.ipynb) | Systematic fairness experimentation |
| [Adding Methods](https://colab.research.google.com/github/dssg/aequitas/blob/notebooks/aequitas_flow_add_method.ipynb) | Extending the toolkit |

Sources: [README.md:44-50]()

## Next Steps

- For production deployment, see [Deployment and Infrastructure](#8)
- For detailed metric explanations, see [Fairness Evaluation](#2.3)
- For custom dataset integration, see [Data Requirements and Custom Datasets](#5.2)
- For web interface usage, see [Web Application](#3.2)
- For batch processing, see [Command Line Interface](#3.3)

Sources: Table of contents structure, [README.md:253-257]()

---

# Page: Core Bias Detection System

# Core Bias Detection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aequitas/bias.py](src/aequitas/bias.py)
- [src/aequitas/fairness.py](src/aequitas/fairness.py)
- [src/aequitas/group.py](src/aequitas/group.py)
- [src/aequitas/preprocessing.py](src/aequitas/preprocessing.py)

</details>



This document covers the mathematical and algorithmic foundation of aequitas: the Group→Bias→Fairness pipeline that forms the heart of all bias analysis. This system takes raw model predictions and protected attribute data, calculates group-level statistics, computes bias disparities between groups, and evaluates fairness according to configurable thresholds.

For information about user interfaces that interact with this core system, see [User Interfaces](#3). For details about Fair ML methods and bias mitigation techniques, see [Fair ML Methods and Experiments](#4). For visualization of the outputs from this system, see [Visualization and Reporting](#6).

## Architecture Overview

The core bias detection system implements a three-stage pipeline where each stage transforms the data and passes results to the next stage. The system is designed around three main classes that correspond to the pipeline stages.

**Core Bias Detection Pipeline**

```mermaid
flowchart LR
    subgraph "Input"
        RawData["Raw Data<br/>• score<br/>• label_value<br/>• protected attributes"]
    end
    
    subgraph "Preprocessing Stage"
        PreprocessFunc["preprocess_input_df()"]
        ValidatedData["Validated Data<br/>• Required columns<br/>• Discretized attributes<br/>• Type conversions"]
    end
    
    subgraph "Group Analysis Stage"
        GroupClass["Group class"]
        GetCrosstabs["get_crosstabs()"]
        MetricsData["Group Metrics<br/>• Confusion matrices<br/>• TPR, FPR, etc.<br/>• Group sizes"]
    end
    
    subgraph "Bias Calculation Stage"
        BiasClass["Bias class"]
        DisparityMethods["get_disparity_*()"]
        DisparityData["Disparity Metrics<br/>• Bias ratios<br/>• Reference groups<br/>• Statistical significance"]
    end
    
    subgraph "Fairness Evaluation Stage"
        FairnessClass["Fairness class"]
        FairnessEval["get_group_value_fairness()"]
        FinalResults["Fairness Results<br/>• Pass/fail determinations<br/>• Parity measures<br/>• Overall fairness"]
    end
    
    RawData --> PreprocessFunc
    PreprocessFunc --> ValidatedData
    ValidatedData --> GetCrosstabs
    GetCrosstabs --> MetricsData
    MetricsData --> DisparityMethods
    DisparityMethods --> DisparityData
    DisparityData --> FairnessEval
    FairnessEval --> FinalResults
```

Sources: [src/aequitas/preprocessing.py:58-86](), [src/aequitas/group.py:277-395](), [src/aequitas/bias.py:44-178](), [src/aequitas/fairness.py:98-143]()

## Data Preprocessing Stage

The preprocessing stage validates input data and prepares it for group analysis. The `preprocess_input_df()` function handles data validation, type checking, and discretization of continuous variables.

**Data Preprocessing Components**

```mermaid
graph TB
    subgraph "Input Validation"
        CheckCols["check_required_cols()<br/>Validates required columns exist"]
        RequiredCols["Required columns:<br/>• score (always)<br/>• label_value (for supervised)<br/>• protected attributes"]
    end
    
    subgraph "Column Classification"
        GetAttrCols["get_attr_cols()<br/>Identifies protected attributes"]
        NonAttrCols["Non-attribute columns:<br/>• model_id, entity_id<br/>• score, label_value<br/>• rank_abs, rank_pct"]
        AttrCols["Attribute columns:<br/>All remaining columns"]
    end
    
    subgraph "Data Processing"
        Discretize["discretize()<br/>Converts continuous to categorical"]
        TypeConvert["Type conversion<br/>String/object dtype enforcement"]
    end
    
    CheckCols --> GetAttrCols
    RequiredCols --> CheckCols
    GetAttrCols --> NonAttrCols
    GetAttrCols --> AttrCols
    AttrCols --> Discretize
    Discretize --> TypeConvert
```

The system automatically identifies protected attributes by excluding known non-attribute columns defined in `non_attr_cols` [src/aequitas/preprocessing.py:75]() and discretizes any continuous attribute columns using quantile-based binning [src/aequitas/preprocessing.py:43]().

Sources: [src/aequitas/preprocessing.py:11-86]()

## Group Analysis Stage

The `Group` class calculates confusion matrices and bias metrics for each combination of protected attribute values and score thresholds. This stage forms the foundation for all subsequent bias analysis.

**Group Analysis Data Flow**

```mermaid
flowchart TD
    subgraph "Input Processing"
        InputDF["Input DataFrame<br/>score, label_value, attributes"]
        ThresholdCheck["Score threshold processing<br/>• Binary scores (no threshold)<br/>• rank_abs, rank_pct, score_val"]
    end
    
    subgraph "Core Calculation"
        GenMetrics["gen_metrics_df()<br/>For each attribute value:<br/>• Generate confusion matrix<br/>• Calculate all metrics"]
        ConfusionMatrix["Confusion Matrix Elements<br/>• TP, TN, FP, FN<br/>• Group sizes"]
    end
    
    subgraph "Metric Calculation"
        BaseMetrics["Base Metrics Calculation<br/>• TPR, FPR, TNR, FNR<br/>• Precision, NPV<br/>• PPR, PPREV<br/>• Accuracy"]
        GroupDF["Group Metrics DataFrame<br/>Rows: attribute_name, attribute_value<br/>Columns: all calculated metrics"]
    end
    
    InputDF --> ThresholdCheck
    ThresholdCheck --> GenMetrics
    GenMetrics --> ConfusionMatrix
    ConfusionMatrix --> BaseMetrics
    BaseMetrics --> GroupDF
```

The `get_crosstabs()` method [src/aequitas/group.py:277-395]() handles multiple score threshold types and generates comprehensive metrics. The `gen_metrics_df()` static method [src/aequitas/group.py:55-176]() performs the core confusion matrix calculations for each protected group.

| Metric | Formula | Description |
|--------|---------|-------------|
| `tpr` | TP / (TP + FN) | True Positive Rate (Sensitivity) |
| `fpr` | FP / (FP + TN) | False Positive Rate |
| `precision` | TP / (TP + FP) | Positive Predictive Value |
| `ppr` | (TP + FP) / k | Predicted Positive Rate |
| `pprev` | (TP + FP) / (TP + FP + TN + FN) | Predicted Prevalence |

Sources: [src/aequitas/group.py:55-395]()

## Bias Calculation Stage

The `Bias` class computes disparity ratios between protected groups using three different reference group selection methods. Each method implements a different approach to identifying which group serves as the baseline for comparison.

**Bias Calculation Methods**

```mermaid
graph LR
    subgraph "Reference Group Selection Methods"
        MinMetric["get_disparity_min_metric()<br/>Reference: group with minimum<br/>value for each metric"]
        MajorGroup["get_disparity_major_group()<br/>Reference: largest group<br/>by population size"]
        PredefinedGroups["get_disparity_predefined_groups()<br/>Reference: user-specified<br/>groups per attribute"]
    end
    
    subgraph "Disparity Calculation"
        DisparityFormula["Disparity = Group Metric / Reference Metric<br/>• Values > 1: group performs worse<br/>• Values < 1: group performs better<br/>• Capped at fill_divbyzero (default 10.0)"]
    end
    
    subgraph "Statistical Significance"
        SigTest["_get_statistical_significance()<br/>• Two-sample t-tests<br/>• Equal variance testing<br/>• P-value calculation"]
    end
    
    MinMetric --> DisparityFormula
    MajorGroup --> DisparityFormula  
    PredefinedGroups --> DisparityFormula
    DisparityFormula --> SigTest
```

Each disparity method produces columns with suffixes `_disparity`, `_ref_group_value`, and optionally `_significance` when statistical testing is enabled [src/aequitas/bias.py:44-178]().

**Statistical Significance Testing Process**

The bias calculation includes optional statistical significance testing that compares groups using appropriate statistical tests:

1. **Sample Extraction**: `_get_measure_sample()` converts DataFrame to binary samples for each group [src/aequitas/bias.py:455-471]()
2. **Variance Testing**: `_check_equal_variance()` determines whether to use equal or unequal variance t-tests [src/aequitas/bias.py:474-538]()  
3. **Significance Testing**: `_calculate_significance()` performs two-sample t-tests between each group and reference group [src/aequitas/bias.py:541-604]()

Sources: [src/aequitas/bias.py:13-801]()

## Fairness Evaluation Stage

The `Fairness` class applies configurable thresholds to disparity metrics to determine pass/fail fairness evaluations. The system implements hierarchical fairness measures that build from individual metrics to high-level determinations.

**Fairness Evaluation Hierarchy**

```mermaid
graph TB
    subgraph "Individual Fairness Measures"
        IndividualMeasures["Statistical Parity, Impact Parity<br/>FPR Parity, TPR Parity<br/>Precision Parity, etc.<br/><br/>fair_eval(tau) applied to each disparity"]
    end
    
    subgraph "Type-level Fairness"
        TypeI["TypeI Parity<br/>FDR Parity AND FPR Parity"]
        TypeII["TypeII Parity<br/>FOR Parity AND FNR Parity"] 
        EqualizedOdds["Equalized Odds<br/>FPR Parity AND TPR Parity"]
    end
    
    subgraph "High-level Fairness"
        Unsupervised["Unsupervised Fairness<br/>Statistical Parity AND Impact Parity"]
        Supervised["Supervised Fairness<br/>TypeI Parity AND TypeII Parity"]
        Overall["Overall Fairness<br/>Unsupervised AND Supervised"]
    end
    
    IndividualMeasures --> TypeI
    IndividualMeasures --> TypeII
    IndividualMeasures --> EqualizedOdds
    TypeI --> Supervised
    TypeII --> Supervised
    IndividualMeasures --> Unsupervised
    Unsupervised --> Overall
    Supervised --> Overall
```

The default fairness evaluation function implements the "80% rule" where disparity values between `tau` and `1/tau` are considered fair [src/aequitas/fairness.py:32-33](). The system supports three levels of fairness aggregation through `get_group_value_fairness()`, `get_group_attribute_fairness()`, and `get_overall_fairness()` [src/aequitas/fairness.py:98-223]().

Sources: [src/aequitas/fairness.py:11-234]()

## Data Transformations Through the Pipeline

The following table shows how data structures evolve through each stage of the core bias detection system:

| Stage | Input Structure | Output Structure | Key Transformations |
|-------|----------------|------------------|-------------------|
| **Preprocessing** | Raw predictions with attributes | Clean DataFrame + attribute list | Column validation, discretization, type conversion |
| **Group Analysis** | Clean DataFrame | Confusion matrix metrics by group | Groupby operations, metric calculations per protected group |
| **Bias Calculation** | Group metrics DataFrame | Metrics + disparity columns | Ratio calculations, reference group identification |
| **Fairness Evaluation** | Disparity DataFrame | Disparity + fairness boolean columns | Threshold application, hierarchical aggregation |

**Complete Data Flow with Column Evolution**

```mermaid
flowchart TD
    subgraph "Stage 1: Preprocessing"
        Input1["Columns: score, label_value,<br/>race, gender, age, income"]
        Output1["Columns: score, label_value,<br/>race, gender, age_binned"]
        Input1 --> Output1
    end
    
    subgraph "Stage 2: Group Analysis"  
        Input2["Same as Stage 1 output"]
        Output2["Columns: model_id, score_threshold,<br/>attribute_name, attribute_value,<br/>tpr, fpr, precision, ppr, etc."]
        Input2 --> Output2
    end
    
    subgraph "Stage 3: Bias Calculation"
        Input3["Same as Stage 2 output"]
        Output3["Previous columns plus:<br/>tpr_disparity, tpr_ref_group_value,<br/>fpr_disparity, fpr_ref_group_value, etc."]
        Input3 --> Output3
    end
    
    subgraph "Stage 4: Fairness Evaluation"
        Input4["Same as Stage 3 output"]
        Output4["Previous columns plus:<br/>Statistical Parity, FPR Parity,<br/>TypeI Parity, Supervised Fairness, etc."]
        Input4 --> Output4
    end
    
    Output1 --> Input2
    Output2 --> Input3  
    Output3 --> Input4
```

Sources: [src/aequitas/preprocessing.py:58-86](), [src/aequitas/group.py:277-395](), [src/aequitas/bias.py:44-178](), [src/aequitas/fairness.py:98-143]()

---

# Page: Group Analysis and Metrics

# Group Analysis and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_sources/config.ipynb.txt](docs/_sources/config.ipynb.txt)
- [docs/config.html](docs/config.html)
- [docs/searchindex.js](docs/searchindex.js)
- [docs/source/config.ipynb](docs/source/config.ipynb)
- [src/aequitas/bias.py](src/aequitas/bias.py)
- [src/aequitas/fairness.py](src/aequitas/fairness.py)
- [src/aequitas/group.py](src/aequitas/group.py)
- [src/aequitas/preprocessing.py](src/aequitas/preprocessing.py)

</details>



This section explains how aequitas calculates group-level statistics, confusion matrices, and base fairness metrics for different population segments defined by protected attributes. Group analysis forms the foundation of the bias detection pipeline, providing the mathematical basis for disparity calculations and fairness evaluations. For information about how these group metrics are used to calculate bias disparities, see [2.2](). For fairness threshold evaluation, see [2.3]().

## Overview

Group analysis in aequitas operates on the principle of calculating performance metrics separately for each value within each protected attribute (e.g., for gender: male, female; for race: Asian, African American, Caucasian). The system generates confusion matrices for each subgroup and derives standard classification metrics, enabling comparison across demographic groups.

```mermaid
flowchart TD
    InputData["Input DataFrame<br/>score, label_value, attributes"]
    
    subgraph PreprocessingPhase["Preprocessing Phase"]
        ValidateColumns["preprocess_input_df()<br/>Validate required columns"]
        IdentifyAttrs["get_attr_cols()<br/>Identify attribute columns"]
        HandleThresholds["Apply score_thresholds<br/>if scores not binary"]
    end
    
    subgraph GroupAnalysis["Group Analysis Core"]
        GenConfusion["gen_metrics_df()<br/>Generate confusion matrices<br/>per attribute group"]
        CalcMetrics["Calculate base metrics<br/>TPR, FPR, Precision, etc."]
        CreateCrosstabs["get_crosstabs()<br/>Combine results"]
    end
    
    OutputMetrics["Group Metrics DataFrame<br/>Ready for bias analysis"]
    
    InputData --> ValidateColumns
    ValidateColumns --> IdentifyAttrs
    IdentifyAttrs --> HandleThresholds
    HandleThresholds --> GenConfusion
    GenConfusion --> CalcMetrics
    CalcMetrics --> CreateCrosstabs
    CreateCrosstabs --> OutputMetrics
```

Sources: [src/aequitas/group.py:277-395](), [src/aequitas/preprocessing.py:58-85]()

## Core Group Class Architecture

The `Group` class serves as the primary interface for group-level metric calculation. It encapsulates the logic for handling different data formats, score thresholds, and metric generation.

```mermaid
classDiagram
    class Group {
        +all_group_metrics: tuple
        +absolute_metrics: list
        +get_crosstabs(df, score_thresholds, attr_cols, score_col, label_col)
        +get_multimodel_crosstabs(df, ...)
        +gen_metrics_df(df, attr_cols, score, label, score_threshold)
        +calculate_disparities(df, score_col, label_col, attr_cols, reference_groups)
        +list_absolute_metrics(df)
        -_check_model_id(df, method_table_name)
    }
    
    class BiasClass["Bias"] {
        +get_disparity_min_metric()
        +get_disparity_major_group()
        +get_disparity_predefined_groups()
    }
    
    class PreprocessingModule["preprocessing"] {
        +preprocess_input_df()
        +check_required_cols()
        +get_attr_cols()
        +discretize()
    }
    
    Group --> BiasClass: "provides group metrics to"
    PreprocessingModule --> Group: "prepares data for"
```

Sources: [src/aequitas/group.py:18-52](), [src/aequitas/bias.py:13-42]()

## Confusion Matrix Generation

The core of group analysis involves generating confusion matrices for each attribute value within each protected attribute. The `gen_metrics_df()` method implements this logic by grouping data and calculating true positives, false positives, true negatives, and false negatives for each subgroup.

| Confusion Matrix Element | Calculation | Description |
|-------------------------|-------------|-------------|
| True Positives (TP) | `grouped_data.get((attribute_value, 1, 1), 0)` | Correctly predicted positive cases |
| True Negatives (TN) | `grouped_data.get((attribute_value, 0, 0), 0)` | Correctly predicted negative cases |
| False Positives (FP) | `grouped_data.get((attribute_value, 1, 0), 0)` | Incorrectly predicted positive cases |
| False Negatives (FN) | `grouped_data.get((attribute_value, 0, 1), 0)` | Incorrectly predicted negative cases |

```mermaid
flowchart LR
    subgraph AttributeLoop["For Each Attribute"]
        subgraph ValueLoop["For Each Attribute Value"]
            GroupData["df.groupby([attribute, score, label])<br/>.size().to_dict()"]
            ExtractCM["Extract TP, TN, FP, FN<br/>from grouped dictionary"]
            CalcMetrics["Calculate derived metrics:<br/>TPR, FPR, Precision, etc."]
        end
    end
    
    GroupData --> ExtractCM
    ExtractCM --> CalcMetrics
```

Sources: [src/aequitas/group.py:134-175]()

## Calculated Metrics

The system calculates a comprehensive set of fairness-relevant metrics for each group. All metrics are derived from the confusion matrix using division operations with NaN handling for zero denominators.

| Metric | Formula | Code Reference |
|--------|---------|----------------|
| True Positive Rate (TPR) | `TP / (TP + FN)` | `divide(tp, fn + tp)` |
| False Positive Rate (FPR) | `FP / (FP + TN)` | `divide(fp, fp + tn)` |
| True Negative Rate (TNR) | `TN / (TN + FP)` | `divide(tn, fp + tn)` |
| False Negative Rate (FNR) | `FN / (FN + TP)` | `divide(fn, fn + tp)` |
| Precision | `TP / (TP + FP)` | `divide(tp, tp + fp)` |
| Negative Predictive Value (NPV) | `TN / (TN + FN)` | `divide(tn, fn + tn)` |
| False Discovery Rate (FDR) | `FP / (TP + FP)` | `divide(fp, tp + fp)` |
| False Omission Rate (FOR) | `FN / (TN + FN)` | `divide(fn, fn + tn)` |
| Positive Prediction Rate (PPR) | `PP / k` | `divide(pp, k)` |
| Positive Prevalence (PPREV) | `PP / (PP + PN)` | `divide(pp, pp + pn)` |

Sources: [src/aequitas/group.py:152-170](), [src/aequitas/group.py:36-49]()

## Score Threshold Handling

The system supports multiple threshold types for converting continuous scores to binary predictions. This flexibility allows evaluation of fairness across different decision thresholds.

```mermaid
flowchart TD
    InputScores["Input Scores<br/>(continuous or binary)"]
    
    CheckBinary{"Are scores<br/>already binary?"}
    
    BinaryPath["Use scores as-is<br/>score_threshold = 'binary 0/1'"]
    
    subgraph ThresholdTypes["Threshold Processing"]
        RankAbs["rank_abs:<br/>Top N predictions = 1<br/>df.index < value"]
        RankPct["rank_pct:<br/>Top X% predictions = 1<br/>df.index < value * df.shape[0]"]
        ScoreVal["score_val:<br/>Scores >= threshold = 1<br/>df[score_col] >= value"]
    end
    
    SortData["Sort by score descending<br/>df.sort_values(score_col, ascending=False)"]
    ApplyThreshold["Apply threshold logic<br/>Create binary column"]
    GenerateMetrics["gen_metrics_df()<br/>for each threshold"]
    
    InputScores --> CheckBinary
    CheckBinary -->|Yes| BinaryPath
    CheckBinary -->|No| SortData
    SortData --> ThresholdTypes
    ThresholdTypes --> ApplyThreshold
    ApplyThreshold --> GenerateMetrics
    BinaryPath --> GenerateMetrics
```

Sources: [src/aequitas/group.py:355-394]()

## Attribute Column Detection

The system automatically identifies protected attributes by excluding known non-attribute columns. This process ensures that demographic characteristics are properly isolated for fairness analysis.

```mermaid
flowchart LR
    AllColumns["All DataFrame Columns"]
    
    subgraph ExcludedColumns["Non-Attribute Columns"]
        SystemCols["'id', 'model_id', 'entity_id'"]
        ScoreCols["score_col (e.g., 'score')"]
        LabelCols["label_col (e.g., 'label_value')"]
    end
    
    AttributeColumns["Protected Attribute Columns<br/>e.g., 'race', 'gender', 'age_cat'"]
    
    ValidationStep["Validate columns exist<br/>and have correct data types"]
    
    AllColumns --> ExcludedColumns
    AllColumns --> AttributeColumns
    AttributeColumns --> ValidationStep
```

Sources: [src/aequitas/group.py:323-353](), [src/aequitas/preprocessing.py:22-31]()

## Integration with Bias Calculation

Group analysis outputs provide the foundation for disparity calculation in the bias detection pipeline. The `calculate_disparities()` method demonstrates this integration by passing group metrics to the `Bias` class.

```mermaid
sequenceDiagram
    participant Client
    participant Group
    participant Bias
    participant PreprocessingModule as "preprocessing"
    
    Client->>PreprocessingModule: preprocess_input_df(df)
    PreprocessingModule-->>Client: cleaned_df, attr_cols
    
    Client->>Group: get_crosstabs(df, score_col, label_col, attr_cols)
    Group->>Group: gen_metrics_df() for each threshold
    Group-->>Client: group_metrics_df
    
    Client->>Bias: get_disparity_predefined_groups(group_metrics_df)
    Bias-->>Client: disparity_metrics_df
```

Sources: [src/aequitas/group.py:413-463](), [src/aequitas/bias.py:316-452]()

---

# Page: Bias and Disparity Calculation

# Bias and Disparity Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aequitas/bias.py](src/aequitas/bias.py)
- [src/aequitas/fairness.py](src/aequitas/fairness.py)
- [src/aequitas/group.py](src/aequitas/group.py)
- [src/aequitas/preprocessing.py](src/aequitas/preprocessing.py)

</details>



This document covers the core bias and disparity calculation system in aequitas, which transforms group-level fairness metrics into relative disparity measurements between different population segments. The disparity calculation engine determines how much different groups deviate from a chosen reference group across various fairness metrics.

For information about calculating the underlying group metrics that feed into disparity calculations, see [Group Analysis and Metrics](#2.1). For information about how disparity values are evaluated for fairness determinations, see [Fairness Evaluation](#2.3).

## Overview

The bias calculation system takes group-level metrics (such as false positive rates, true positive rates, precision) and computes disparity ratios by comparing each group's metric values to a reference group. The core functionality is implemented in the `Bias` class, which provides three different strategies for selecting reference groups and includes optional statistical significance testing.

## Bias Calculation Pipeline

```mermaid
flowchart TD
    GroupMetrics["Group Metrics DataFrame<br/>(from Group.get_crosstabs)"]
    OriginalData["Original Dataset<br/>(for significance testing)"]
    
    RefGroupSelect["Reference Group Selection"]
    MinMetric["get_disparity_min_metric()<br/>Use group with minimum metric value"]
    MajorGroup["get_disparity_major_group()<br/>Use largest group by size"]
    PredefGroup["get_disparity_predefined_groups()<br/>Use user-specified groups"]
    
    DisparityCalc["Disparity Calculation<br/>metric_value / ref_group_value"]
    
    StatSig["Statistical Significance Testing<br/>(optional)"]
    VarianceTest["Equal Variance Check<br/>Levene/Bartlett tests"]
    TTest["T-Test Between Groups<br/>Independent samples"]
    
    OutputDF["Disparity DataFrame<br/>Original + _disparity + _ref_group_value columns"]
    
    GroupMetrics --> RefGroupSelect
    RefGroupSelect --> MinMetric
    RefGroupSelect --> MajorGroup
    RefGroupSelect --> PredefGroup
    
    MinMetric --> DisparityCalc
    MajorGroup --> DisparityCalc
    PredefGroup --> DisparityCalc
    
    DisparityCalc --> StatSig
    OriginalData --> StatSig
    StatSig --> VarianceTest
    VarianceTest --> TTest
    TTest --> OutputDF
    
    DisparityCalc --> OutputDF
```

**Bias Calculation Pipeline**
The system transforms group metrics into disparity ratios using one of three reference group selection strategies, with optional statistical significance testing.

Sources: [src/aequitas/bias.py:13-52](), [src/aequitas/bias.py:44-179](), [src/aequitas/bias.py:180-306](), [src/aequitas/bias.py:316-453]()

## Reference Group Selection Methods

The `Bias` class provides three distinct methods for selecting reference groups, each implementing a different strategy for determining the baseline against which other groups are compared.

### Minimum Metric Method

The `get_disparity_min_metric` method uses the group with the smallest value for each metric as the reference group. This approach identifies the "best performing" group for each specific metric.

```mermaid
flowchart LR
    InputDF["Input DataFrame<br/>with group metrics"]
    GroupBy["df.groupby(key_columns)[group_metric].idxmin()"]
    MinGroups["Reference Groups<br/>(minimum value per metric)"]
    Divide["Disparity = metric_value / min_value"]
    OutputDF["DataFrame with<br/>metric_disparity columns"]
    
    InputDF --> GroupBy
    GroupBy --> MinGroups
    MinGroups --> Divide
    Divide --> OutputDF
```

**Minimum Metric Reference Selection**
For each fairness metric, the group with the minimum value becomes the reference (denominator) for that metric's disparity calculations.

Sources: [src/aequitas/bias.py:44-179](), [src/aequitas/bias.py:91-134]()

### Major Group Method

The `get_disparity_major_group` method uses the largest group by population size within each attribute as the reference group for all metrics related to that attribute.

```mermaid
flowchart LR
    InputDF["Input DataFrame<br/>with group_size column"]
    MaxSize["df.groupby(key_columns)['group_size'].idxmax()"]
    MajorGroups["Reference Groups<br/>(largest by population)"]
    Divide["Disparity = metric_value / major_group_value"]
    OutputDF["DataFrame with<br/>metric_disparity columns"]
    
    InputDF --> MaxSize
    MaxSize --> MajorGroups
    MajorGroups --> Divide
    Divide --> OutputDF
```

**Major Group Reference Selection**
The group with the largest population size within each attribute becomes the reference group for all disparity calculations for that attribute.

Sources: [src/aequitas/bias.py:180-306](), [src/aequitas/bias.py:226-248]()

### Predefined Groups Method

The `get_disparity_predefined_groups` method allows users to explicitly specify which group should serve as the reference for each attribute through a reference groups dictionary.

| Parameter | Type | Description |
|-----------|------|-------------|
| `ref_groups_dict` | `dict` | Maps attribute names to attribute values: `{'race': 'White', 'gender': 'Male'}` |
| Key validation | Method | `_verify_ref_groups_dict_len()` checks dictionary completeness |
| Value validation | Method | `_verify_ref_group_loc()` ensures reference groups exist in data |

Sources: [src/aequitas/bias.py:316-453](), [src/aequitas/bias.py:363-385](), [src/aequitas/bias.py:308-315]()

## Statistical Significance Testing

All three disparity calculation methods support optional statistical significance testing through the `check_significance` parameter. The significance testing process determines whether observed disparities are statistically meaningful.

```mermaid
flowchart TD
    EnableSig["check_significance=True"]
    RefDict["assemble_ref_groups()<br/>Build reference dictionary"]
    
    CreateBinary["Create Binary Columns<br/>binary_fpr, binary_fnr, etc."]
    SampleExtract["_get_measure_sample()<br/>Extract samples by attribute group"]
    
    VarianceCheck["_check_equal_variance()<br/>Levene/Bartlett tests"]
    Normal["Normal Distribution?<br/>normaltest() > alpha"]
    Levene["Use Levene Test<br/>(non-parametric)"]
    Bartlett["Use Bartlett Test<br/>(parametric)"]
    
    TTestCalc["_calculate_significance()<br/>Independent samples t-test"]
    PValues["Add _significance columns<br/>to output DataFrame"]
    
    EnableSig --> RefDict
    RefDict --> CreateBinary
    CreateBinary --> SampleExtract
    SampleExtract --> VarianceCheck
    
    VarianceCheck --> Normal
    Normal -->|No| Levene
    Normal -->|Yes| Bartlett
    
    Levene --> TTestCalc
    Bartlett --> TTestCalc
    TTestCalc --> PValues
```

**Statistical Significance Testing Process**
The system converts metrics to binary samples, tests for equal variance, and performs t-tests to determine if group differences are statistically significant.

Sources: [src/aequitas/bias.py:606-772](), [src/aequitas/bias.py:540-604](), [src/aequitas/bias.py:473-538]()

### Significance Testing Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `alpha` | `5e-2` (0.05) | Statistical significance threshold |
| `mask_significance` | `True` | Convert p-values to True/False mask |
| `selected_significance` | `False` | Limit testing to specific metrics |

The significance testing creates binary versions of metrics (e.g., `binary_fpr`, `binary_tpr`) and uses scipy statistical tests to compare distributions between groups.

Sources: [src/aequitas/bias.py:658-672](), [src/aequitas/bias.py:710-772]()

## Integration with Group Analysis

The `Bias` class is typically used through the `Group.calculate_disparities` method, which provides a simplified interface for the complete group analysis to disparity calculation pipeline.

```python
# Example workflow in Group class
def calculate_disparities(self, df, score_col, label_col, attr_cols, reference_groups=None):
    # 1. Calculate group metrics
    cm_metrics, _ = self.get_crosstabs(df=df, score_col=score_col, label_col=label_col, attr_cols=attr_cols)
    
    # 2. Set default reference groups if not provided
    if not reference_groups:
        reference_groups = {attr: df[attr].mode().values[0] for attr in attr_cols}
    
    # 3. Calculate disparities using predefined groups method
    b = Bias()
    disparity_metrics = b.get_disparity_predefined_groups(cm_metrics, df, ref_groups_dict=reference_groups)
    
    return disparity_metrics
```

Sources: [src/aequitas/group.py:413-463](), [src/aequitas/group.py:446-461]()

## Output Format

All disparity calculation methods return DataFrames with the original group metrics plus additional columns:

| Column Pattern | Description | Example |
|---------------|-------------|---------|
| `{metric}_disparity` | Ratio of group metric to reference group | `fpr_disparity` |
| `{metric}_ref_group_value` | Reference group's attribute value | `fpr_ref_group_value` |
| `{metric}_significance` | P-value from statistical test (if enabled) | `fpr_significance` |

The system handles division by zero by capping disparity values at a configurable threshold (default: 10.0) and treats 0/0 cases as having disparity of 1.0 (no difference).

Sources: [src/aequitas/bias.py:37-40](), [src/aequitas/bias.py:134-135](), [src/aequitas/bias.py:247-253]()

## Utility Methods

The `Bias` class provides helper methods for inspecting calculated results:

| Method | Purpose |
|--------|---------|
| `list_disparities(df)` | View all `_disparity` columns in DataFrame |
| `list_significance(df)` | View all `_significance` columns in DataFrame |
| `list_absolute_metrics(df)` | View all absolute metric columns |

Sources: [src/aequitas/bias.py:774-801]()

---

# Page: Fairness Evaluation

# Fairness Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.doctrees/environment.pickle](docs/.doctrees/environment.pickle)
- [docs/.doctrees/index.doctree](docs/.doctrees/index.doctree)
- [docs/_modules/src/aequitas/fairness.html](docs/_modules/src/aequitas/fairness.html)
- [docs/_sources/index.rst.txt](docs/_sources/index.rst.txt)
- [docs/genindex.html](docs/genindex.html)
- [docs/index.html](docs/index.html)
- [docs/objects.inv](docs/objects.inv)
- [docs/source/index.rst](docs/source/index.rst)
- [src/aequitas/bias.py](src/aequitas/bias.py)
- [src/aequitas/fairness.py](src/aequitas/fairness.py)
- [src/aequitas/group.py](src/aequitas/group.py)
- [src/aequitas/preprocessing.py](src/aequitas/preprocessing.py)

</details>



This document explains how aequitas evaluates fairness by applying thresholds to disparity metrics, determining pass/fail outcomes for various fairness measures, and aggregating results across group values and attributes. This is the final stage of the core bias detection pipeline that transforms numerical disparities into actionable fairness determinations.

For information about calculating the underlying disparity metrics that feed into fairness evaluation, see [Bias and Disparity Calculation](#2.2). For information about the group-level metrics that serve as inputs to the disparity calculations, see [Group Analysis and Metrics](#2.1).

## Fairness Evaluation Architecture

The fairness evaluation system applies configurable thresholds to disparity metrics to make binary pass/fail determinations, then aggregates these results hierarchically from individual group values up to overall fairness assessments.

```mermaid
flowchart TD
    subgraph Input["Input: Disparity Metrics"]
        DisparityDF["Disparity DataFrame<br/>with *_disparity columns"]
    end
    
    subgraph FairnessClass["Fairness Class Processing"]
        FairInit["Fairness.__init__()<br/>• fair_eval lambda<br/>• tau threshold (0.8)<br/>• fair_measures_depend"]
        
        GroupValue["get_group_value_fairness()<br/>• Statistical Parity<br/>• FPR Parity<br/>• TPR Parity<br/>• etc."]
        
        GroupAttr["get_group_attribute_fairness()<br/>• Min fairness per attribute<br/>• TypeI Parity<br/>• TypeII Parity"]
        
        Overall["get_overall_fairness()<br/>• Supervised Fairness<br/>• Unsupervised Fairness<br/>• Overall Fairness"]
    end
    
    subgraph Output["Output: Fairness Determinations"]
        FinalDF["DataFrame with fairness columns<br/>True/False/NaN values"]
        OverallDict["Overall fairness dictionary"]
    end
    
    DisparityDF --> FairInit
    FairInit --> GroupValue
    GroupValue --> GroupAttr
    GroupAttr --> Overall
    GroupValue --> FinalDF
    Overall --> OverallDict
```

Sources: [src/aequitas/fairness.py:11-234]()

## Fairness Threshold and the 80% Rule

The core fairness evaluation uses a configurable threshold `tau` (default 0.8) to implement the "80% rule" for determining when disparity ratios indicate unfairness.

```mermaid
flowchart LR
    subgraph ThresholdLogic["Fairness Threshold Logic"]
        DisparityValue["Disparity Value<br/>(ratio)"]
        
        FairEval["fair_eval lambda<br/>tau <= x <= 1/tau"]
        
        subgraph Results["Fairness Determination"]
            Fair["True<br/>(Fair)"]
            Unfair["False<br/>(Unfair)"]
            Undefined["NaN<br/>(Undefined)"]
        end
    end
    
    DisparityValue --> FairEval
    FairEval --> Fair
    FairEval --> Unfair
    FairEval --> Undefined
    
    subgraph Example["Example with tau=0.8"]
        Ex1["0.8 <= ratio <= 1.25<br/>→ Fair"]
        Ex2["ratio < 0.8 or ratio > 1.25<br/>→ Unfair"]
        Ex3["ratio is NaN<br/>→ Undefined"]
    end
```

The `fair_eval` function implements the logic: `lambda tau: lambda x: np.nan if np.isnan(x) else (True if tau <= x <= 1/tau else False)`. With the default `tau=0.8`, a group is considered fairly treated if its disparity ratio falls between 0.8 and 1.25 (1/0.8).

Sources: [src/aequitas/fairness.py:32-39](), [src/aequitas/fairness.py:188-189]()

## Fairness Measures Hierarchy

Aequitas evaluates fairness through a three-level hierarchy: individual fairness measures, composite parity measures, and high-level fairness categories.

### Individual Fairness Measures

The `fair_measures_depend` dictionary maps fairness measure names to their corresponding disparity metrics:

| Fairness Measure | Disparity Metric | Description |
|-----------------|-----------------|-------------|
| Statistical Parity | `ppr_disparity` | Equal positive prediction rates |
| Impact Parity | `pprev_disparity` | Equal positive prediction prevalence |
| FDR Parity | `fdr_disparity` | Equal false discovery rates |
| FPR Parity | `fpr_disparity` | Equal false positive rates |
| FOR Parity | `for_disparity` | Equal false omission rates |
| FNR Parity | `fnr_disparity` | Equal false negative rates |
| TPR Parity | `tpr_disparity` | Equal true positive rates |
| TNR Parity | `tnr_disparity` | Equal true negative rates |
| NPV Parity | `npv_disparity` | Equal negative predictive values |
| Precision Parity | `precision_disparity` | Equal precision rates |

Sources: [src/aequitas/fairness.py:55-66]()

### Composite Parity Measures

The `type_parity_depend` dictionary defines higher-level fairness concepts combining multiple individual measures:

```mermaid
flowchart TD
    subgraph CompositeMeasures["Composite Parity Measures"]
        TypeI["TypeI Parity<br/>['FDR Parity', 'FPR Parity']"]
        TypeII["TypeII Parity<br/>['FOR Parity', 'FNR Parity']"]
        EqualizedOdds["Equalized Odds<br/>['FPR Parity', 'TPR Parity']"]
    end
    
    subgraph EvaluationLogic["high_level_pair_eval"]
        BothTrue["Both measures True → True"]
        AnyFalse["Any measure False → False"]
        BothNaN["Both measures NaN → NaN"]
    end
    
    TypeI --> EvaluationLogic
    TypeII --> EvaluationLogic
    EqualizedOdds --> EvaluationLogic
```

Sources: [src/aequitas/fairness.py:73-76](), [src/aequitas/fairness.py:201-203]()

### High-Level Fairness Categories

The `high_level_fairness_depend` dictionary defines the top-level fairness assessments:

- **Unsupervised Fairness**: Combines Statistical Parity and Impact Parity
- **Supervised Fairness**: Combines TypeI Parity and TypeII Parity

Sources: [src/aequitas/fairness.py:81-85]()

## Fairness Evaluation Process

The fairness evaluation proceeds through three main methods that build upon each other:

### Group Value Fairness

The `get_group_value_fairness()` method applies fairness thresholds to each disparity metric for every group value:

```mermaid
flowchart TD
    subgraph GroupValueProcess["get_group_value_fairness() Process"]
        InputDF["bias_df with disparity columns"]
        
        IndividualLoop["For each fair_measure in fair_measures_requested:<br/>Apply fair_eval(tau) to disparity column"]
        
        CompositeLoop["For each type_parity measure:<br/>Apply high_level_pair_eval to component measures"]
        
        HighLevelLoop["For each high_level_fairness measure:<br/>Apply high_level_pair_eval to component measures"]
        
        OutputDF["bias_df with added fairness columns<br/>(True/False/NaN values)"]
    end
    
    InputDF --> IndividualLoop
    IndividualLoop --> CompositeLoop
    CompositeLoop --> HighLevelLoop
    HighLevelLoop --> OutputDF
```

Sources: [src/aequitas/fairness.py:98-143]()

### Group Attribute Fairness

The `get_group_attribute_fairness()` method determines attribute-level fairness by finding the minimum (worst) fairness determination across all group values within each attribute:

```mermaid
flowchart TD
    subgraph AttributeProcess["get_group_attribute_fairness() Process"]
        GroupDF["group_value_df with fairness columns"]
        
        GroupBy["Group by ['model_id', 'score_threshold', 'attribute_name']"]
        
        MinLogic["For each fairness measure:<br/>Find minimum value (False < True < NaN)<br/>using idxmin() with null handling"]
        
        AttributeDF["Attribute-level fairness determinations"]
    end
    
    GroupDF --> GroupBy
    GroupBy --> MinLogic
    MinLogic --> AttributeDF
```

The method uses `_fill_groupby_attribute_fairness()` helper function to handle NaN values properly when determining the minimum fairness across group values.

Sources: [src/aequitas/fairness.py:170-196](), [src/aequitas/fairness.py:146-167]()

### Overall Fairness

The `get_overall_fairness()` method produces the final fairness determination by checking for any False values across all attributes:

```mermaid
flowchart TD
    subgraph OverallProcess["get_overall_fairness() Process"]
        AttrDF["group_attribute_df"]
        
        UnsupervisedCheck["Check 'Unsupervised Fairness' column<br/>False if any attribute is False"]
        
        SupervisedCheck["Check 'Supervised Fairness' column<br/>False if any attribute is False"]
        
        OverallLogic["Overall Fairness logic:<br/>False if any component is False<br/>True if all components are True<br/>Undefined otherwise"]
        
        ResultDict["{'Unsupervised Fairness': bool,<br/>'Supervised Fairness': bool,<br/>'Overall Fairness': bool|'Undefined'}"]
    end
    
    AttrDF --> UnsupervisedCheck
    AttrDF --> SupervisedCheck
    UnsupervisedCheck --> OverallLogic
    SupervisedCheck --> OverallLogic
    OverallLogic --> ResultDict
```

Sources: [src/aequitas/fairness.py:199-223]()

## Integration with Bias Detection Pipeline

The Fairness class integrates with the broader aequitas system through the Group→Bias→Fairness pipeline:

```mermaid
flowchart LR
    subgraph Integration["Pipeline Integration"]
        GroupMetrics["Group.get_crosstabs()<br/>Confusion matrix metrics"]
        
        BiasDisparities["Bias.get_disparity_*()<br/>Disparity calculations"]
        
        FairnessEval["Fairness.get_group_value_fairness()<br/>Threshold application"]
        
        AttributeAgg["Fairness.get_group_attribute_fairness()<br/>Attribute-level aggregation"]
        
        OverallAgg["Fairness.get_overall_fairness()<br/>Overall determination"]
    end
    
    GroupMetrics --> BiasDisparities
    BiasDisparities --> FairnessEval
    FairnessEval --> AttributeAgg
    AttributeAgg --> OverallAgg
```

The system supports different fairness measures based on available data through `get_fairness_measures_supported()`, which restricts to Statistical Parity and Impact Parity when label values are not available.

Sources: [src/aequitas/fairness.py:89-95](), [src/aequitas/group.py:9](), [src/aequitas/bias.py:1]()

## Usage and Configuration

The Fairness class can be customized through constructor parameters:

- `fair_eval`: Custom fairness evaluation function
- `tau`: Fairness threshold (default 0.8)
- `fair_measures_depend`: Custom fairness measure definitions
- `type_parity_depend`: Custom composite measure definitions  
- `high_level_fairness_depend`: Custom high-level fairness definitions

The `list_parities()` method provides visibility into all available fairness measures in a given dataframe.

Sources: [src/aequitas/fairness.py:14-29](), [src/aequitas/fairness.py:226-233]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_images/aequitas_logo.svg](docs/_images/aequitas_logo.svg)
- [docs/_images/diagram.svg](docs/_images/diagram.svg)
- [docs/_images/disparity_chart.svg](docs/_images/disparity_chart.svg)
- [docs/_images/pareto_example.png](docs/_images/pareto_example.png)
- [docs/_images/summary_chart.svg](docs/_images/summary_chart.svg)
- [docs/source/30_seconds_aequitas.ipynb](docs/source/30_seconds_aequitas.ipynb)
- [src/aequitas_cli/aequitas_audit.py](src/aequitas_cli/aequitas_audit.py)
- [src/aequitas_cli/utils/configs_loader.py](src/aequitas_cli/utils/configs_loader.py)
- [src/aequitas_cli/utils/report.py](src/aequitas_cli/utils/report.py)
- [src/aequitas_webapp/views.py](src/aequitas_webapp/views.py)

</details>



Aequitas provides three distinct user interfaces for conducting bias audits and fairness evaluations: a Python API for programmatic access, a web application for interactive use, and a command-line interface for batch processing. This document covers the architecture, implementation, and usage patterns of these interfaces.

For information about the core bias detection algorithms that these interfaces access, see [Core Bias Detection System](#2). For details about configuration options shared across interfaces, see [Configuration and Advanced Usage](#7).

## Interface Architecture Overview

The three user interfaces provide different access patterns to the same underlying bias detection engine, each optimized for specific use cases and user workflows.

### Interface Convergence Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        WebApp["Flask Web Application<br/>src/aequitas_webapp/views.py"]
        CLI["Command Line Interface<br/>aequitas-report"]
        PythonAPI["Python API<br/>from aequitas import Audit"]
    end
    
    subgraph "Core Processing Pipeline"
        Preprocessing["preprocess_input_df()<br/>src/aequitas/preprocessing.py"]
        Group["Group.get_crosstabs()<br/>src/aequitas/group.py"]
        Bias["Bias.get_disparity_*()<br/>src/aequitas/bias.py"]
        Fairness["Fairness.get_*_fairness()<br/>src/aequitas/fairness.py"]
    end
    
    subgraph "Configuration Layer"
        Configs["Configs Class<br/>src/aequitas_cli/utils/configs_loader.py"]
        YAMLConfig["YAML Configuration Files"]
    end
    
    subgraph "Output Generation"
        Reports["audit_report_markdown()<br/>src/aequitas_cli/utils/report.py"]
        Plotting["Plot Classes<br/>src/aequitas/plotting.py"]
    end
    
    WebApp --> Preprocessing
    CLI --> Preprocessing
    PythonAPI --> Group
    
    Preprocessing --> Group
    Group --> Bias
    Bias --> Fairness
    
    Fairness --> Reports
    Fairness --> Plotting
    
    CLI --> Configs
    WebApp --> Configs
    Configs --> YAMLConfig
```

**Sources:** [src/aequitas_webapp/views.py:46-182](), [src/aequitas_cli/aequitas_audit.py:93-175](), [README.md:69-71]()

### Interface Feature Comparison

| Feature | Python API | Web Application | Command Line |
|---------|-----------|-----------------|-------------|
| **Data Input** | DataFrame objects | CSV file upload | CSV files, database queries |
| **Configuration** | Direct parameters | Interactive forms | YAML configuration files |
| **Output** | Python objects | Interactive HTML reports | PDF/HTML reports, CSV files |
| **Batch Processing** | Programmatic loops | Single file processing | Multiple files, database tables |
| **Visualization** | Programmatic plotting | Embedded interactive charts | Static chart generation |
| **Deployment** | Local/notebook environments | Web server deployment | Server automation/cron jobs |

**Sources:** [src/aequitas_webapp/views.py:95-182](), [src/aequitas_cli/aequitas_audit.py:60-90](), [README.md:69-141]()

## Python API Interface

The Python API provides direct programmatic access to aequitas functionality through importable classes and functions. This interface is designed for integration into existing ML pipelines, Jupyter notebooks, and custom applications.

### Primary API Classes

```mermaid
graph TB
    subgraph "High-Level API"
        AuditClass["Audit Class<br/>from aequitas import Audit"]
    end
    
    subgraph "Component APIs"
        GroupClass["Group<br/>from aequitas.group import Group"]
        BiasClass["Bias<br/>from aequitas.bias import Bias"] 
        FairnessClass["Fairness<br/>from aequitas.fairness import Fairness"]
        PlotClass["Plot<br/>from aequitas.plotting import Plot"]
    end
    
    subgraph "Preprocessing"
        PreprocFunc["preprocess_input_df()<br/>from aequitas.preprocessing import preprocess_input_df"]
    end
    
    AuditClass --> GroupClass
    AuditClass --> BiasClass
    AuditClass --> FairnessClass
    AuditClass --> PlotClass
    
    GroupClass --> PreprocFunc
    BiasClass --> GroupClass
    FairnessClass --> BiasClass
    PlotClass --> FairnessClass
```

**Sources:** [README.md:69-77](), [src/aequitas/preprocessing.py](), [src/aequitas/group.py](), [src/aequitas/bias.py](), [src/aequitas/fairness.py]()

### Audit Class Workflow

The `Audit` class provides a simplified interface that orchestrates the complete bias analysis pipeline:

```mermaid
sequenceDiagram
    participant User
    participant Audit
    participant Group
    participant Bias  
    participant Fairness
    participant Plot
    
    User->>Audit: Audit(df)
    Audit->>Group: get_crosstabs(df)
    Group-->>Audit: groups_df
    Audit->>Bias: get_disparity_*()
    Bias-->>Audit: bias_df
    Audit->>Fairness: get_*_fairness()
    Fairness-->>Audit: fairness_results
    User->>Audit: summary_plot()
    Audit->>Plot: plot methods
    Plot-->>User: visualization
```

**Sources:** [README.md:69-77](), [src/aequitas_cli/aequitas_audit.py:105-175]()

### Component-Level API Usage

For advanced users requiring fine-grained control, individual components can be imported and used directly:

```python
# Direct component usage pattern
from aequitas.group import Group
from aequitas.bias import Bias  
from aequitas.fairness import Fairness

g = Group()
groups_df = g.get_crosstabs(df, attr_cols=['race', 'sex'])

b = Bias()  
bias_df = b.get_disparity_major_group(groups_df, df)

f = Fairness(tau=0.8)
fairness_df = f.get_group_value_fairness(bias_df)
```

**Sources:** [src/aequitas_cli/aequitas_audit.py:105-158]()

## Web Application Interface

The Flask-based web application provides an interactive interface for users to upload data, configure audits, and view results through a browser. The application implements a guided workflow from data upload to report generation.

### Web Application Route Architecture

```mermaid
graph TB
    subgraph "Flask Routes"
        HomeRoute["GET /<br/>home()"]
        UploadRoute["GET /upload.html<br/>upload()"]
        AuditFileRoute["POST /audit/<br/>upload_file()"]
        AuditSampleRoute["GET /audit/<name>/<br/>audit_sample()"]
        AuditConfigRoute["GET|POST /audit/<dirname>/<name>/<br/>audit_file()"]
        ReportRoute["GET /audit/<dirname>/<name>/report-<id>.html<br/>report()"]
    end
    
    subgraph "Core Processing"
        PreprocessCall["preprocess_input_df()"]
        AuditCall["audit()"]
        ReportGen["audit_report_markdown()"]
    end
    
    subgraph "Sample Data"
        SampleData["SAMPLE_DATA dict<br/>compas_for_aequitas.csv<br/>adult_rf_binary.csv"]
    end
    
    HomeRoute --> UploadRoute
    UploadRoute --> AuditFileRoute
    AuditFileRoute --> AuditConfigRoute
    AuditSampleRoute --> AuditConfigRoute
    AuditConfigRoute --> PreprocessCall
    PreprocessCall --> AuditCall
    AuditCall --> ReportGen
    ReportGen --> ReportRoute
    
    AuditSampleRoute --> SampleData
```

**Sources:** [src/aequitas_webapp/views.py:31-203]()

### Web Application Data Flow

```mermaid
sequenceDiagram
    participant User
    participant WebApp
    participant TempStorage
    participant AuditEngine
    participant ReportGen
    
    User->>WebApp: Upload CSV file
    WebApp->>TempStorage: Save to tempfile.mkdtemp()
    WebApp->>WebApp: preprocess_input_df()
    WebApp-->>User: Configuration form
    User->>WebApp: Submit audit parameters
    WebApp->>AuditEngine: audit(df, configs)
    AuditEngine-->>WebApp: (group_value_df, report)
    WebApp->>TempStorage: Save report to temp file
    WebApp->>ReportGen: render_template('report.html')
    ReportGen-->>User: HTML report display
```

**Sources:** [src/aequitas_webapp/views.py:46-198]()

### Sample Data and Configuration

The web application includes built-in sample datasets and implements fairness measure mapping:

```python
# Sample datasets available in web interface
SAMPLE_DATA = {
    'sample1': 'compas_for_aequitas.csv',
    'sample2': 'adult_rf_binary.csv', 
}

# Fairness measure mapping for UI
FAIR_MAP = {
    'Equal Parity': {'Statistical Parity'},
    'Proportional Parity': {'Impact Parity'},
    'False Positive Rate Parity': {'FPR Parity'},
    'False Negative Rate Parity': {'FNR Parity'},
    'False Discovery Rate Parity': {'FDR Parity'},
    'False Omission Rate Parity': {'FOR Parity'}
}
```

**Sources:** [src/aequitas_webapp/views.py:25-28](), [src/aequitas_webapp/views.py:85-94]()

## Command Line Interface

The `aequitas-report` command provides a batch processing interface designed for automated workflows, server deployments, and integration with existing data pipelines.

### CLI Command Structure

```mermaid
graph TB
    subgraph "CLI Entry Point"
        MainFunc["main()<br/>src/aequitas_cli/aequitas_audit.py:209"]
        ParseArgs["parse_args()<br/>src/aequitas_cli/aequitas_audit.py:60"]
    end
    
    subgraph "Configuration Loading"
        ConfigLoader["Configs.load_configs()<br/>src/aequitas_cli/utils/configs_loader.py:43"]
        YAMLFile["YAML Configuration File"]
    end
    
    subgraph "Data Input Sources"
        CSVInput["CSV File Input<br/>--input argument"]
        DBInput["Database Input<br/>config.db.input_query"]
    end
    
    subgraph "Processing Pipeline"
        RunFunc["run()<br/>src/aequitas_cli/aequitas_audit.py:178"]
        AuditFunc["audit()<br/>src/aequitas_cli/aequitas_audit.py:93"]
    end
    
    subgraph "Output Generation"
        CSVOutput["push_tocsv()"]
        DBOutput["push_todb()"]
        PDFOutput["push_topdf()"]
    end
    
    MainFunc --> ParseArgs
    MainFunc --> ConfigLoader
    ConfigLoader --> YAMLFile
    ParseArgs --> CSVInput
    ConfigLoader --> DBInput
    CSVInput --> RunFunc
    DBInput --> RunFunc
    RunFunc --> AuditFunc
    AuditFunc --> CSVOutput
    AuditFunc --> DBOutput  
    AuditFunc --> PDFOutput
```

**Sources:** [src/aequitas_cli/aequitas_audit.py:209-244]()

### CLI Arguments and Configuration

The CLI accepts the following primary arguments:

| Argument | Purpose | Default |
|----------|---------|---------|
| `--input` | Path to input CSV file | None (uses database) |
| `--config` | Path to YAML configuration file | `configs/configs.yaml` |
| `--output-folder` | Output directory for results | Current directory |
| `--create-tables` | Drop and recreate database tables | `False` |

**Sources:** [src/aequitas_cli/aequitas_audit.py:65-90]()

### Configuration File Structure

The CLI uses YAML configuration files managed by the `Configs` class:

```mermaid
graph TB
    subgraph "Configs Class Properties"
        RefGroupsMethod["ref_groups_method<br/>majority|predefined|min_metric"]
        FairnessThreshold["fairness_threshold<br/>float (default: 0.8)"]
        FairnessMeasures["fairness_measures<br/>list of measure names"]
        AttrCols["attr_cols<br/>list of attribute columns"]
        DBConfig["db<br/>database connection config"]
        RefGroups["ref_groups<br/>predefined reference groups"]
    end
    
    subgraph "Database Configuration"
        DBSchema["output_schema"]
        DBTable["output_table"] 
        InputQuery["input_query"]
        DBCreds["connection credentials"]
    end
    
    RefGroupsMethod --> RefGroups
    DBConfig --> DBSchema
    DBConfig --> DBTable
    DBConfig --> InputQuery
    DBConfig --> DBCreds
```

**Sources:** [src/aequitas_cli/utils/configs_loader.py:11-59]()

### CLI Processing Workflow

```mermaid
sequenceDiagram
    participant CLI
    participant ConfigLoader
    participant DataSource
    participant AuditEngine
    participant OutputWriter
    
    CLI->>ConfigLoader: load_configs(config_file)
    ConfigLoader-->>CLI: Configs object
    
    alt CSV Input
        CLI->>DataSource: get_csv_data(input_file)
    else Database Input  
        CLI->>DataSource: get_db_data(engine, query)
    end
    
    DataSource-->>CLI: DataFrame
    CLI->>AuditEngine: run(df, configs)
    AuditEngine-->>CLI: (group_value_df, report)
    
    alt CSV Output
        CLI->>OutputWriter: push_tocsv()
        CLI->>OutputWriter: push_topdf()
    else Database Output
        CLI->>OutputWriter: push_todb()
    end
```

**Sources:** [src/aequitas_cli/aequitas_audit.py:209-244]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aequitas/__init__.py](src/aequitas/__init__.py)
- [src/aequitas/bias.py](src/aequitas/bias.py)
- [src/aequitas/fairness.py](src/aequitas/fairness.py)
- [src/aequitas/group.py](src/aequitas/group.py)
- [src/aequitas/preprocessing.py](src/aequitas/preprocessing.py)
- [src/aequitas/version.py](src/aequitas/version.py)

</details>



This document covers the programmatic interface for using aequitas directly in Python code. The Python API provides direct access to the core bias detection and fairness evaluation engine through importable classes and functions.

For information about the web-based user interface, see [Web Application](#3.2). For command-line usage, see [Command Line Interface](#3.3). For details about the underlying mathematical concepts, see [Core Bias Detection System](#2).

## Main Entry Point

The primary interface for the Python API is the `Audit` class, which is exported from the main package:

```python
from aequitas import Audit
```

The `Audit` class provides a high-level interface that orchestrates the complete bias audit workflow, from data preprocessing through fairness evaluation.

**Sources:** [src/aequitas/__init__.py:1-4]()

## Core API Classes

The aequitas Python API is built around four main classes that implement the Group→Bias→Fairness pipeline:

```mermaid
classDiagram
    class Audit {
        +__init__(df, score_col, label_col)
        +get_bias()
        +get_fairness()
    }
    
    class Group {
        +get_crosstabs(df, score_thresholds, attr_cols)
        +get_multimodel_crosstabs(df, score_thresholds, attr_cols)
        +calculate_disparities(df, score_col, label_col, attr_cols)
        +plot_summary(disparities, metrics)
        +plot_disparity(disparities, attribute, metrics)
    }
    
    class Bias {
        +get_disparity_min_metric(df, original_df)
        +get_disparity_major_group(df, original_df)
        +get_disparity_predefined_groups(df, original_df, ref_groups_dict)
    }
    
    class Fairness {
        +get_group_value_fairness(bias_df, tau, fair_measures_requested)
        +get_group_attribute_fairness(group_value_df)
        +get_overall_fairness(group_attribute_df)
    }
    
    Audit --> Group : "uses"
    Audit --> Bias : "uses"
    Audit --> Fairness : "uses"
    Group --> Bias : "feeds data to"
    Bias --> Fairness : "feeds data to"
```

**Sources:** [src/aequitas/__init__.py:1-4](), [src/aequitas/group.py:18-53](), [src/aequitas/bias.py:13-43](), [src/aequitas/fairness.py:11-88]()

### Group Class

The `Group` class generates confusion matrices and calculates base metrics for different population segments. It serves as the first stage in the bias detection pipeline.

Key methods:
- `get_crosstabs()`: Creates univariate groups and calculates group metrics for a single model
- `get_multimodel_crosstabs()`: Handles multiple models in the same analysis
- `calculate_disparities()`: Combines group analysis with bias calculation
- Plotting methods: `plot_summary()`, `plot_disparity()`, `plot_absolute()`

The class supports different threshold types for binarizing continuous scores:

| Threshold Type | Key | Description |
|---|---|---|
| Absolute Ranking | `rank_abs` | Top k scores classified as positive |
| Percentage Ranking | `rank_pct` | Top X% classified as positive |
| Score Value | `score_val` | Scores above Y classified as positive |

**Sources:** [src/aequitas/group.py:18-527]()

### Bias Class

The `Bias` class calculates disparities between groups using different reference group selection methods:

```mermaid
flowchart TD
    GroupMetrics["Group Metrics<br/>(from Group.get_crosstabs)"] --> BiasCalc["Bias Calculation"]
    
    BiasCalc --> MinMetric["get_disparity_min_metric()<br/>Use group with minimum value"]
    BiasCalc --> MajorGroup["get_disparity_major_group()<br/>Use majority group"]
    BiasCalc --> PredefinedGroups["get_disparity_predefined_groups()<br/>Use specified reference groups"]
    
    MinMetric --> DisparityResults["Disparity Results<br/>+ Statistical Significance"]
    MajorGroup --> DisparityResults
    PredefinedGroups --> DisparityResults
```

All bias calculation methods support optional statistical significance testing through the `check_significance` parameter. The significance tests use appropriate statistical methods (t-tests, Levene tests, Bartlett tests) based on sample characteristics.

**Sources:** [src/aequitas/bias.py:13-798]()

### Fairness Class

The `Fairness` class evaluates whether disparities constitute unfairness based on configurable thresholds and fairness measures:

```mermaid
graph TB
    BiasDisparity["Bias Disparity Values"] --> GroupValueFairness["get_group_value_fairness()<br/>Apply fairness thresholds"]
    
    GroupValueFairness --> FairnessMeasures["Individual Fairness Measures<br/>• Statistical Parity<br/>• FPR Parity<br/>• TPR Parity<br/>• Precision Parity<br/>• etc."]
    
    FairnessMeasures --> TypeParities["Type-Level Parities<br/>• TypeI Parity (FDR + FPR)<br/>• TypeII Parity (FOR + FNR)<br/>• Equalized Odds (FPR + TPR)"]
    
    TypeParities --> GroupAttributeFairness["get_group_attribute_fairness()<br/>Aggregate by attribute"]
    
    GroupAttributeFairness --> HighLevelFairness["High-Level Fairness<br/>• Unsupervised Fairness<br/>• Supervised Fairness"]
    
    HighLevelFairness --> OverallFairness["get_overall_fairness()<br/>Overall determination"]
```

The fairness evaluation uses a configurable threshold (default τ = 0.8) where a disparity ratio is considered fair if it falls within the range [τ, 1/τ].

**Sources:** [src/aequitas/fairness.py:11-234]()

## Data Preprocessing

The `preprocessing` module provides utilities for preparing input data:

```python
from aequitas.preprocessing import preprocess_input_df
```

Key functions:

| Function | Purpose |
|---|---|
| `preprocess_input_df()` | Main preprocessing pipeline |
| `check_required_cols()` | Validates required columns exist |
| `get_attr_cols()` | Identifies attribute columns |
| `discretize()` | Converts continuous attributes to categorical |

The preprocessing automatically handles:
- Column validation
- Attribute detection (excludes non-attribute columns like `score`, `label_value`, `model_id`)
- Discretization of continuous attributes using quartile-based binning

**Sources:** [src/aequitas/preprocessing.py:11-86]()

## API Usage Patterns

### Basic Bias Audit Workflow

```mermaid
sequenceDiagram
    participant User
    participant Audit
    participant Group
    participant Bias
    participant Fairness
    
    User->>Audit: Audit(df, score_col, label_col)
    Audit->>Group: get_crosstabs()
    Group-->>Audit: confusion_matrix_metrics
    Audit->>Bias: get_disparity_*()
    Bias-->>Audit: disparity_metrics
    Audit->>Fairness: get_group_value_fairness()
    Fairness-->>Audit: fairness_determinations
    Audit-->>User: complete_audit_results
```

### Direct Class Usage

Users can also instantiate and use the core classes directly for more granular control:

1. **Group Analysis**: Use `Group.get_crosstabs()` to generate base metrics
2. **Bias Calculation**: Use one of the `Bias.get_disparity_*()` methods
3. **Fairness Evaluation**: Use `Fairness.get_group_value_fairness()` and related methods

### Required Data Format

Input DataFrames must contain:
- **score**: Model predictions (continuous or binary)
- **label_value**: Ground truth labels (binary: 0/1)
- **Protected attributes**: Categorical columns for bias analysis

Optional columns:
- **model_id**: For multi-model analysis
- **entity_id**: Entity identifiers
- **as_of_date**: Temporal information

**Sources:** [src/aequitas/preprocessing.py:58-86](), [src/aequitas/group.py:277-395]()

## Configuration and Customization

### Metrics Configuration

The `Group` class supports customizable metrics through the `input_group_metrics` parameter:

```python
Group(input_group_metrics=['ppr', 'fpr', 'tpr', 'precision'])
```

Available metrics include: `ppr`, `pprev`, `precision`, `fdr`, `for`, `fpr`, `fnr`, `tpr`, `tnr`, `npv`, `prev`, `accuracy`.

### Fairness Thresholds

The `Fairness` class accepts custom fairness evaluation functions and thresholds:

```python
Fairness(tau=0.8, fair_measures_depend={'Custom Parity': 'custom_disparity'})
```

### Reference Group Selection

The `Bias` class offers three reference group selection strategies that can be chosen based on the analysis context:

- **Minimum metric**: Most conservative, uses best-performing group as reference
- **Majority group**: Uses largest population group as reference  
- **Predefined groups**: Allows manual specification of reference groups per attribute

**Sources:** [src/aequitas/group.py:51-53](), [src/aequitas/fairness.py:14-88](), [src/aequitas/bias.py:44-452]()

---

# Page: Web Application

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docs/source/input_data.ipynb](docs/source/input_data.ipynb)
- [serve.py](serve.py)
- [src/aequitas_webapp/README.rst](src/aequitas_webapp/README.rst)
- [src/aequitas_webapp/static/css/jumbotron.css](src/aequitas_webapp/static/css/jumbotron.css)
- [src/aequitas_webapp/static/images/metrictree.png](src/aequitas_webapp/static/images/metrictree.png)
- [src/aequitas_webapp/static/output/.empty](src/aequitas_webapp/static/output/.empty)
- [src/aequitas_webapp/templates/audit.html](src/aequitas_webapp/templates/audit.html)
- [src/aequitas_webapp/templates/base.html](src/aequitas_webapp/templates/base.html)
- [src/aequitas_webapp/templates/home.html](src/aequitas_webapp/templates/home.html)
- [src/aequitas_webapp/templates/report.html](src/aequitas_webapp/templates/report.html)
- [src/aequitas_webapp/templates/upload.html](src/aequitas_webapp/templates/upload.html)

</details>



The Web Application provides an interactive, browser-based interface for conducting bias audits using aequitas. It allows users to upload data, configure audit parameters, and view comprehensive bias reports through a guided workflow. This document covers the Flask web application implementation, user interface components, and the complete audit workflow from data upload to report generation.

For programmatic access to aequitas functionality, see [Python API](#3.1). For batch processing and command-line usage, see [Command Line Interface](#3.3).

## Application Architecture

The aequitas web application is built as a Flask-based service that provides a multi-step guided interface for bias auditing. The application integrates with the core aequitas analysis engine to process uploaded data and generate interactive reports.

```mermaid
graph TB
    subgraph "Web Application Layer"
        FlaskApp["Flask Application<br/>aequitas_webapp"]
        Templates["HTML Templates<br/>Jinja2"]
        StaticFiles["Static Assets<br/>CSS, JS, Images"]
    end
    
    subgraph "User Interface Pages"
        HomePage["home.html<br/>Landing Page"]
        UploadPage["upload.html<br/>Data Upload"]
        AuditPage["audit.html<br/>Configuration"]
        ReportPage["report.html<br/>Results Display"]
    end
    
    subgraph "Core Integration"
        CoreEngine["Core Fairness Engine<br/>Group → Bias → Fairness"]
        DataProcessing["Data Preprocessing<br/>preprocess_input_df"]
        ReportGeneration["Report Generation<br/>HTML Output"]
    end
    
    subgraph "Data Sources"
        UserUpload["User CSV Upload"]
        SampleData["Sample Datasets<br/>COMPAS, Adult Income"]
    end
    
    FlaskApp --> Templates
    FlaskApp --> StaticFiles
    
    Templates --> HomePage
    Templates --> UploadPage
    Templates --> AuditPage
    Templates --> ReportPage
    
    UploadPage --> UserUpload
    UploadPage --> SampleData
    
    AuditPage --> CoreEngine
    CoreEngine --> DataProcessing
    CoreEngine --> ReportGeneration
    ReportGeneration --> ReportPage
```

Sources: [src/aequitas_webapp/templates/home.html:1-25](), [src/aequitas_webapp/templates/upload.html:1-91](), [src/aequitas_webapp/templates/audit.html:1-149](), [src/aequitas_webapp/templates/report.html:1-9](), [serve.py:1-19]()

## User Workflow and Navigation

The web application implements a four-step guided workflow for conducting bias audits. Users progress through data selection, configuration, and results viewing in a structured sequence.

```mermaid
flowchart LR
    Start([User Visits Site]) --> Home["home.html<br/>Introduction"]
    
    Home --> Upload["upload.html<br/>Data Selection"]
    
    subgraph "Data Options"
        SampleCOMPAS["COMPAS Dataset<br/>url_for('audit_sample', name='sample1')"]
        SampleAdult["Adult Income Dataset<br/>url_for('audit_sample', name='sample2')"]
        CustomUpload["Custom CSV Upload<br/>url_for('upload_file')"]
    end
    
    Upload --> SampleCOMPAS
    Upload --> SampleAdult
    Upload --> CustomUpload
    
    SampleCOMPAS --> Config
    SampleAdult --> Config
    CustomUpload --> Config
    
    Config["audit.html<br/>Configuration"] --> Report["report.html<br/>Results"]
    
    subgraph "Configuration Steps"
        RefGroups["Reference Group Method<br/>predefined/majority/min_metric"]
        Attributes["Protected Attributes<br/>group_variable1/group_variable2"]
        Metrics["Fairness Measures<br/>fairness_measures"]
        Threshold["Fairness Threshold<br/>fairness_pct"]
    end
    
    Config --> RefGroups
    Config --> Attributes
    Config --> Metrics
    Config --> Threshold
    
    Report --> BackToCustomize["Back to Customize"]
    Report --> HomeReturn["Return to Home"]
```

Sources: [src/aequitas_webapp/templates/home.html:22-23](), [src/aequitas_webapp/templates/upload.html:32-52](), [src/aequitas_webapp/templates/audit.html:47-147](), [src/aequitas_webapp/templates/base.html:71-77]()

## Page Components and Functionality

### Home Page (`home.html`)

The landing page introduces aequitas and provides navigation to begin an audit. It includes a prominent call-to-action button and links to example reports.

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| Page Title | "Bias and Fairness Audit Toolkit" | [src/aequitas_webapp/templates/home.html:2-4]() |
| Description | Overview of aequitas capabilities | [src/aequitas_webapp/templates/home.html:6-11]() |
| Example Link | Link to COMPAS example report | [src/aequitas_webapp/templates/home.html:18]() |
| Get Started Button | Primary navigation to upload page | [src/aequitas_webapp/templates/home.html:22]() |
| Process Flow Image | Visual workflow indicator | [src/aequitas_webapp/templates/home.html:14]() |

### Upload Page (`upload.html`)

The upload page allows users to select data sources and provides format specifications for custom uploads.

```mermaid
graph TB
    subgraph "Sample Datasets"
        COMPAS["COMPAS Recidivism<br/>audit_sample?name=sample1"]
        Adult["US Adult Income<br/>audit_sample?name=sample2"]
    end
    
    subgraph "Custom Upload"
        FileInput["File Input<br/>input[type=file]"]
        UploadForm["Upload Form<br/>method=post enctype=multipart/form-data"]
    end
    
    subgraph "Data Requirements"
        ScoreCol["score column<br/>Binary predictions (0/1)"]
        LabelCol["label_value column<br/>True outcomes (0/1)"]
        AttribCols["Attribute columns<br/>Protected characteristics"]
    end
    
    UploadForm --> FileInput
    FileInput --> Validation
    
    Validation --> ScoreCol
    Validation --> LabelCol
    Validation --> AttribCols
```

Sources: [src/aequitas_webapp/templates/upload.html:30-43](), [src/aequitas_webapp/templates/upload.html:49-52](), [src/aequitas_webapp/templates/upload.html:67-80]()

### Configuration Page (`audit.html`)

The audit configuration page implements a two-step interface for setting up bias analysis parameters. It uses JavaScript to manage the multi-step form progression.

| Configuration Step | Options | Form Elements |
|-------------------|---------|---------------|
| Reference Group Method | `predefined`, `majority`, `min_metric` | Radio buttons (`ref_groups_method`) |
| Protected Attributes | Dynamic based on data | Checkboxes (`group_variable1`, `group_variable2`) |
| Fairness Measures | Multiple fairness metrics | Checkboxes (`fairness_measures`) |
| Fairness Threshold | Disparity tolerance percentage | Text input (`fairness_pct`) |

The page uses jQuery to toggle between configuration sections:

```mermaid
sequenceDiagram
    participant User
    participant Page as "audit.html"
    participant JS as "jQuery Script"
    
    User->>Page: Load page
    Page->>JS: Document ready
    JS->>Page: Hide metrics section
    
    User->>Page: Configure groups
    User->>Page: Click "Next!"
    Page->>JS: Handle click event
    JS->>Page: Hide groups section
    JS->>Page: Show metrics section
    
    User->>Page: Configure metrics
    User->>Page: Click "Generate Report"
    Page->>Page: Submit form
```

Sources: [src/aequitas_webapp/templates/audit.html:6-17](), [src/aequitas_webapp/templates/audit.html:57-59](), [src/aequitas_webapp/templates/audit.html:120-122](), [src/aequitas_webapp/templates/audit.html:139]()

### Report Display (`report.html`)

The report page serves as a container for dynamically generated bias audit results. The actual report content is injected into the template through the `{{ content }}` variable.

```mermaid
graph LR
    AuditForm["Configuration Form<br/>audit.html"] --> ProcessData["Data Processing<br/>Core Engine"]
    ProcessData --> GenerateReport["Report Generation<br/>HTML Content"]
    GenerateReport --> ReportTemplate["report.html<br/>{{ content }}"]
    
    ReportTemplate --> Navigation["Navigation<br/>Back to Customize"]
```

Sources: [src/aequitas_webapp/templates/report.html:5](), [src/aequitas_webapp/templates/base.html:72]()

## Data Format Requirements

The web application expects CSV files with specific column formats. These requirements are documented on the upload page and validated during processing.

| Column Type | Column Name | Data Type | Description |
|-------------|-------------|-----------|-------------|
| Required | `score` | Binary (0/1) | Model predictions or decisions |
| Required | `label_value` | Binary (0/1) | True outcomes for validation |
| Required | Attribute columns | Categorical/Continuous | Protected characteristics to audit |

**Data Format Example:**
```
score,label_value,race,sex,age
0,1,African-American,Male,25
1,1,Caucasian,Male,37
```

**Reserved Column Names:**
- `id`, `model_id`, `entity_id`, `rank_abs`, `rank_pct`

Sources: [src/aequitas_webapp/templates/upload.html:67-80](), [docs/source/input_data.ipynb:21-38]()

## Template Structure and Base Layout

The application uses a common base template that provides consistent styling and navigation across all pages.

```mermaid
graph TB
    BaseTemplate["base.html<br/>Common Layout"]
    
    subgraph "Base Components"
        Header["Navigation Header<br/>Brand, Menu Items"]
        Content["Content Block<br/>{% block content %}"]
        Footer["Footer<br/>Copyright Info"]
        Assets["Static Assets<br/>Bootstrap, CSS, JS"]
    end
    
    subgraph "Page-Specific Blocks"
        Title["{% block title %}"]
        Description["{% block description %}"]
        Flow["{% block flow %}"]
        HeadExtensions["{% block head %}"]
    end
    
    BaseTemplate --> Header
    BaseTemplate --> Content
    BaseTemplate --> Footer
    BaseTemplate --> Assets
    
    BaseTemplate --> Title
    BaseTemplate --> Description
    BaseTemplate --> Flow
    BaseTemplate --> HeadExtensions
```

The base template includes:
- Bootstrap CSS framework for responsive design
- Google Analytics tracking
- Dynamic navigation based on current page context
- Standardized styling with Open Sans font

Sources: [src/aequitas_webapp/templates/base.html:28-58](), [src/aequitas_webapp/templates/base.html:68-86](), [src/aequitas_webapp/templates/base.html:107-110]()

## Deployment and Infrastructure

The web application is containerized using Docker and can be deployed in multiple environments.

### Local Development
```bash
python -m serve
# or
python serve.py
```

### Docker Deployment
The application includes a `Dockerfile` for containerized deployment:

```mermaid
graph LR
    Source["Source Code"] --> DockerBuild["docker build<br/>FROM python:3.6.6"]
    DockerBuild --> Install["pip install aequitas"]
    Install --> RunApp["python serve.py<br/>CMD"]
    
    subgraph "Container Configuration"
        WorkDir["/aequitas<br/>WORKDIR"]
        EntryPoint["python<br/>ENTRYPOINT"]
        Command["serve.py<br/>CMD"]
    end
```

### Production Deployment
The application is deployed at `http://aequitas.dssg.io` and supports:
- AWS Elastic Beanstalk deployment
- Environment variable configuration via `HOST` environment variable
- Persistent audit report hosting

Sources: [serve.py:14-18](), [Dockerfile:1-7](), [src/aequitas_webapp/README.rst:5-9]()

## Integration with Core System

The web application integrates with the core aequitas analysis engine through the same processing pipeline used by other interfaces. This ensures consistency across all user interfaces.

```mermaid
sequenceDiagram
    participant User
    participant WebApp as "Flask Web App"
    participant PreProc as "preprocess_input_df"
    participant Group as "Group Analysis"
    participant Bias as "Bias Calculation"
    participant Fairness as "Fairness Evaluation"
    participant Report as "Report Generation"
    
    User->>WebApp: Upload CSV data
    WebApp->>PreProc: Validate and clean data
    PreProc->>Group: Generate confusion matrices
    Group->>Bias: Calculate disparities
    Bias->>Fairness: Evaluate fairness metrics
    Fairness->>Report: Generate HTML report
    Report->>WebApp: Return formatted content
    WebApp->>User: Display report in browser
```

The web application maintains the same data flow as other aequitas interfaces while providing an accessible, guided user experience for non-technical users.

Sources: [docs/source/input_data.ipynb:21-26](), [src/aequitas_webapp/templates/upload.html:56-58]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/30_seconds_aequitas.ipynb](docs/source/30_seconds_aequitas.ipynb)
- [docs/source/CLI.ipynb](docs/source/CLI.ipynb)
- [docs/source/_static/CLI_input.jpg](docs/source/_static/CLI_input.jpg)
- [docs/source/_static/python_input.jpg](docs/source/_static/python_input.jpg)
- [docs/source/_static/webapp_input.jpg](docs/source/_static/webapp_input.jpg)
- [docs/source/metrics.ipynb](docs/source/metrics.ipynb)
- [src/aequitas_cli/aequitas_audit.py](src/aequitas_cli/aequitas_audit.py)
- [src/aequitas_cli/utils/configs_loader.py](src/aequitas_cli/utils/configs_loader.py)
- [src/aequitas_cli/utils/report.py](src/aequitas_cli/utils/report.py)
- [src/aequitas_webapp/views.py](src/aequitas_webapp/views.py)

</details>



This document covers the `aequitas-report` command line interface for conducting bias audits on machine learning model predictions. The CLI provides batch processing capabilities and programmatic access to aequitas' bias detection functionality without requiring Python programming knowledge.

For information about the Python API, see [Python API](#3.1). For the web application interface, see [Web Application](#3.2). For core bias detection concepts, see [Core Bias Detection System](#2).

## Overview

The aequitas CLI centers around the `aequitas-report` command, which processes input data through the complete bias audit pipeline and generates comprehensive bias reports. The CLI supports both CSV file inputs and database connections, with flexible configuration options for customizing audit parameters.

```mermaid
graph TB
    subgraph "CLI Entry Point"
        aequitas_report["aequitas-report command"]
    end
    
    subgraph "Input Sources"
        csv_input["CSV Files<br/>--input flag"]
        db_input["Database<br/>config YAML"]
    end
    
    subgraph "Configuration"
        yaml_config["YAML Config<br/>--config flag"]
        default_config["Default Settings<br/>Configs class"]
    end
    
    subgraph "Core Processing"
        audit_func["audit() function"]
        run_func["run() function"]
    end
    
    subgraph "Output Generation"
        csv_output["CSV Results<br/>push_tocsv()"]
        pdf_output["PDF Reports<br/>push_topdf()"]
        db_output["Database<br/>push_todb()"]
    end
    
    aequitas_report --> csv_input
    aequitas_report --> db_input
    aequitas_report --> yaml_config
    yaml_config --> default_config
    
    csv_input --> audit_func
    db_input --> audit_func
    default_config --> audit_func
    
    audit_func --> run_func
    run_func --> csv_output
    run_func --> pdf_output
    run_func --> db_output
```

Sources: [src/aequitas_cli/aequitas_audit.py:209-244](), [src/aequitas_cli/aequitas_audit.py:60-90]()

## Command Line Arguments

The `aequitas-report` command accepts the following arguments, parsed by the `parse_args()` function:

| Argument | Type | Description |
|----------|------|-------------|
| `--input` | String | Absolute filepath for input CSV dataset. If omitted, database configuration is required |
| `--config` | String | Absolute filepath for YAML configuration file. Defaults to configs/configs.yaml |
| `--output-folder` | String | Folder name to create for output files |
| `--create-tables` | Flag | Drop and recreate database tables (database mode only) |

```mermaid
graph LR
    subgraph "Command Structure"
        cmd["aequitas-report"]
        input_arg["--input <csv_path>"]
        config_arg["--config <yaml_path>"]
        output_arg["--output-folder <folder>"]
        tables_arg["--create-tables"]
    end
    
    cmd --> input_arg
    cmd --> config_arg
    cmd --> output_arg
    cmd --> tables_arg
    
    subgraph "Argument Processing"
        parse_args["parse_args()"]
        argparse["argparse.ArgumentParser"]
    end
    
    input_arg --> parse_args
    config_arg --> parse_args
    output_arg --> parse_args
    tables_arg --> parse_args
    
    parse_args --> argparse
```

Sources: [src/aequitas_cli/aequitas_audit.py:60-90]()

## Configuration System

Configuration is managed through the `Configs` class, which supports both YAML file loading and programmatic configuration. The configuration system provides default values for all bias audit parameters.

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `ref_groups_method` | 'majority' | Reference group selection method |
| `fairness_threshold` | 0.8 | Threshold for fairness determinations |
| `fairness_measures` | All supported | List of fairness metrics to evaluate |
| `attr_cols` | Auto-detected | Attribute columns for bias analysis |
| `score_thresholds` | Auto-calculated | Score thresholds for classification |

```mermaid
graph TB
    subgraph "Configuration Loading"
        yaml_file["YAML Config File"]
        configs_class["Configs class"]
        load_configs["load_configs() static method"]
    end
    
    subgraph "Configuration Parameters"
        ref_groups["ref_groups_method"]
        fairness_thresh["fairness_threshold"]
        measures["fairness_measures"]
        attrs["attr_cols"]
        thresholds["score_thresholds"]
    end
    
    subgraph "Default Values"
        original_measures["original_fairness_measures"]
        default_vals["__init__ defaults"]
    end
    
    yaml_file --> load_configs
    load_configs --> configs_class
    
    configs_class --> ref_groups
    configs_class --> fairness_thresh
    configs_class --> measures
    configs_class --> attrs
    configs_class --> thresholds
    
    original_measures --> default_vals
    default_vals --> configs_class
```

Sources: [src/aequitas_cli/utils/configs_loader.py:11-59](), [src/aequitas_cli/aequitas_audit.py:212]()

## Data Input and Output

The CLI supports two primary data input methods and multiple output formats:

### Input Methods

**CSV File Input**: Direct file processing using the `--input` argument
- Processed by `get_csv_data()` function
- Requires columns: `score`, `label_value`, and attribute columns
- Automatically preprocessed by `preprocess_input_df()`

**Database Input**: SQL query-based data loading
- Configured through YAML file database credentials
- Processed by `get_db_data()` function
- Uses `get_engine()` for database connection management

### Output Formats

| Format | Function | Description |
|--------|----------|-------------|
| CSV | `push_tocsv()` | Detailed bias metrics and group statistics |
| PDF | `push_topdf()` | Formatted bias report with markdown content |
| Database | `push_todb()` | Results stored in configured database tables |

```mermaid
graph LR
    subgraph "Input Processing"
        csv_file["CSV File"]
        database["Database"]
        get_csv["get_csv_data()"]
        get_db["get_db_data()"]
        preprocess["preprocess_input_df()"]
    end
    
    subgraph "Core Audit Pipeline"
        audit_main["audit() function"]
        run_main["run() function"]
    end
    
    subgraph "Output Generation"
        csv_out["CSV Output"]
        pdf_out["PDF Report"]
        db_out["Database Tables"]
        push_csv["push_tocsv()"]
        push_pdf["push_topdf()"]
        push_db["push_todb()"]
    end
    
    csv_file --> get_csv
    database --> get_db
    get_csv --> preprocess
    get_db --> preprocess
    
    preprocess --> audit_main
    audit_main --> run_main
    
    run_main --> push_csv
    run_main --> push_pdf
    run_main --> push_db
    
    push_csv --> csv_out
    push_pdf --> pdf_out
    push_db --> db_out
```

Sources: [src/aequitas_cli/aequitas_audit.py:14-20](), [src/aequitas_cli/aequitas_audit.py:235-239]()

## Core Audit Workflow

The CLI orchestrates the complete bias audit process through a series of function calls that integrate with aequitas' core components:

```mermaid
graph TB
    subgraph "CLI Main Flow"
        main_func["main()"]
        parse_args_func["parse_args()"]
        load_configs_func["Configs.load_configs()"]
    end
    
    subgraph "Data Loading"
        csv_path["CSV File Path"]
        db_query["Database Query"]
        get_csv_func["get_csv_data()"]
        get_db_func["get_db_data()"]
    end
    
    subgraph "Core Aequitas Pipeline"
        preprocess_func["preprocess_input_df()"]
        group_analysis["Group.get_crosstabs()"]
        bias_analysis["Bias.get_disparity_*()"]
        fairness_eval["Fairness.get_*_fairness()"]
    end
    
    subgraph "Report Generation"
        audit_report["audit_report_markdown()"]
        plotting["Plot.plot_*()"]
    end
    
    main_func --> parse_args_func
    main_func --> load_configs_func
    
    parse_args_func --> csv_path
    load_configs_func --> db_query
    
    csv_path --> get_csv_func
    db_query --> get_db_func
    
    get_csv_func --> preprocess_func
    get_db_func --> preprocess_func
    
    preprocess_func --> group_analysis
    group_analysis --> bias_analysis
    bias_analysis --> fairness_eval
    
    fairness_eval --> audit_report
    fairness_eval --> plotting
```

Sources: [src/aequitas_cli/aequitas_audit.py:93-175](), [src/aequitas_cli/aequitas_audit.py:209-244]()

## Integration with Core Components

The CLI serves as a wrapper around aequitas' core bias detection classes, instantiating and coordinating them through the audit pipeline:

```mermaid
graph TB
    subgraph "CLI Layer"
        aequitas_audit["aequitas_audit.py"]
        audit_func["audit() function"]
        run_func["run() function"]
    end
    
    subgraph "Core Components"
        group_class["Group() class"]
        bias_class["Bias() class"]
        fairness_class["Fairness() class"]
        plot_class["Plot() class"]
    end
    
    subgraph "Core Methods"
        get_crosstabs["get_crosstabs()"]
        get_disparity["get_disparity_*()"]
        get_fairness["get_*_fairness()"]
        plot_methods["plot_*() methods"]
    end
    
    subgraph "Report Generation"
        report_module["report.py"]
        audit_report_md["audit_report_markdown()"]
    end
    
    aequitas_audit --> audit_func
    audit_func --> run_func
    
    audit_func --> group_class
    audit_func --> bias_class
    audit_func --> fairness_class
    audit_func --> plot_class
    
    group_class --> get_crosstabs
    bias_class --> get_disparity
    fairness_class --> get_fairness
    plot_class --> plot_methods
    
    audit_func --> report_module
    report_module --> audit_report_md
```

Sources: [src/aequitas_cli/aequitas_audit.py:105-175](), [src/aequitas_cli/utils/report.py:644-779]()

## Usage Examples

### Basic CSV Analysis

```bash
aequitas-report --input compas_for_aequitas.csv
```

This command processes a CSV file using default configuration settings and generates bias reports in the same directory as the input file.

### Custom Configuration

```bash
aequitas-report --input data.csv --config custom_config.yaml --output-folder results
```

Uses a custom YAML configuration file and creates output files in a specified folder.

### Database Analysis

```bash
aequitas-report --config database_config.yaml --create-tables
```

Processes data from a database connection specified in the configuration file and recreates output tables.

Sources: [docs/source/30_seconds_aequitas.ipynb:75-77](), [docs/source/CLI.ipynb:21-23](), [docs/source/CLI.ipynb:60-62]()

---

# Page: Fair ML Methods and Experiments

# Fair ML Methods and Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_images/aequitas_logo.svg](docs/_images/aequitas_logo.svg)
- [docs/_images/diagram.svg](docs/_images/diagram.svg)
- [docs/_images/disparity_chart.svg](docs/_images/disparity_chart.svg)
- [docs/_images/pareto_example.png](docs/_images/pareto_example.png)
- [docs/_images/summary_chart.svg](docs/_images/summary_chart.svg)
- [src/aequitas/flow/__init__.py](src/aequitas/flow/__init__.py)
- [src/aequitas/flow/datasets/generic.py](src/aequitas/flow/datasets/generic.py)
- [src/aequitas/flow/experiment/default.py](src/aequitas/flow/experiment/default.py)
- [src/aequitas/flow/experiment/experiment.py](src/aequitas/flow/experiment/experiment.py)
- [src/aequitas/flow/optimization/__init__.py](src/aequitas/flow/optimization/__init__.py)

</details>



The Fair ML Methods and Experiments system provides a comprehensive framework for applying bias mitigation techniques to machine learning models and systematically evaluating their effectiveness. This system enables researchers and practitioners to experiment with different fairness interventions across the entire ML pipeline and analyze fairness-performance trade-offs through automated hyperparameter optimization.

For bias detection and auditing without applying mitigation methods, see [Core Bias Detection System](#2). For visualization of experimental results, see [Visualization and Reporting](#6).

## Experiment Framework Architecture

The experiment system is built around two main classes: `Experiment` for granular control and `DefaultExperiment` for simplified experimentation. Both coordinate datasets, Fair ML methods, and optimization to produce systematic fairness evaluations.

```mermaid
graph TB
    subgraph "User Interface Layer"
        DefaultExperiment["DefaultExperiment"]
        Experiment["Experiment"] 
        ConfigReader["ConfigReader"]
    end
    
    subgraph "Dataset Management"
        GenericDataset["GenericDataset"]
        Dataset["Dataset"]
    end
    
    subgraph "Optimization Engine"
        ObjectiveFunction["ObjectiveFunction"]
        OptunaTuner["OptunaTuner"]
        BaseSampler["BaseSampler"]
    end
    
    subgraph "Fair ML Methods"
        PreProcessing["PreProcessing"]
        InProcessing["InProcessing"] 
        PostProcessing["PostProcessing"]
        Threshold["Threshold"]
    end
    
    subgraph "Results Management"
        Result["Result"]
        PlotPareto["Plot"]
    end
    
    DefaultExperiment --> Experiment
    Experiment --> ConfigReader
    Experiment --> GenericDataset
    Experiment --> ObjectiveFunction
    
    ObjectiveFunction --> OptunaTuner
    ObjectiveFunction --> PreProcessing
    ObjectiveFunction --> InProcessing
    ObjectiveFunction --> PostProcessing
    ObjectiveFunction --> Threshold
    
    OptunaTuner --> BaseSampler
    ObjectiveFunction --> Result
    Experiment --> PlotPareto
```

**Experiment Framework Architecture**: Shows how the main experiment classes coordinate datasets, optimization, and Fair ML methods to produce systematic fairness evaluations.

Sources: [src/aequitas/flow/experiment/experiment.py:25-298](), [src/aequitas/flow/experiment/default.py:10-180](), [src/aequitas/flow/optimization/__init__.py:32-295]()

## Fair ML Methods Pipeline

The system supports three categories of bias mitigation methods that can be applied at different stages of the ML pipeline. Each method implements a common interface for fitting and transforming data or predictions.

```mermaid
graph LR
    subgraph "Input Data"
        RawData["X_train, y_train, s_train"]
    end
    
    subgraph "Preprocessing Stage"
        LabelFlipping["LabelFlipping"]
        PrevalenceSampling["PrevalenceSampling"] 
        CorrelationSuppression["CorrelationSuppression"]
        FeatureImportanceSuppression["FeatureImportanceSuppression"]
        DataRepairer["DataRepairer"]
        Massaging["Massaging"]
    end
    
    subgraph "Inprocessing Stage"
        FairGBM["FairGBM"]
        FairlearnClassifier["FairlearnClassifier"]
    end
    
    subgraph "Postprocessing Stage"
        GroupThreshold["GroupThreshold"]
        BalancedGroupThreshold["BalancedGroupThreshold"]
    end
    
    subgraph "Output"
        Predictions["Final Predictions"]
    end
    
    RawData --> LabelFlipping
    RawData --> PrevalenceSampling
    RawData --> CorrelationSuppression
    RawData --> FeatureImportanceSuppression
    RawData --> DataRepairer
    RawData --> Massaging
    
    LabelFlipping --> FairGBM
    PrevalenceSampling --> FairGBM
    CorrelationSuppression --> FairlearnClassifier
    FeatureImportanceSuppression --> FairlearnClassifier
    DataRepairer --> FairGBM
    Massaging --> FairlearnClassifier
    
    FairGBM --> GroupThreshold
    FairGBM --> BalancedGroupThreshold
    FairlearnClassifier --> GroupThreshold
    FairlearnClassifier --> BalancedGroupThreshold
    
    GroupThreshold --> Predictions
    BalancedGroupThreshold --> Predictions
```

**Fair ML Methods Pipeline**: Illustrates the three-stage pipeline where preprocessing methods transform data, inprocessing methods train fair models, and postprocessing methods adjust predictions.

Sources: [README.md:153-218](), [src/aequitas/flow/optimization/__init__.py:161-173]()

## Available Fair ML Methods

The system provides multiple methods for each stage of the ML pipeline, each targeting different types of bias and fairness constraints.

### Preprocessing Methods

| Method | Class | Description |
|--------|-------|-------------|
| **Data Repairer** | `DataRepairer` | Transforms feature distributions to be marginally independent of sensitive attributes |
| **Label Flipping** | `LabelFlipping` | Applies Fair Ordering-Based Noise Correction by flipping training labels |
| **Prevalence Sampling** | `PrevalenceSampling` | Controls balanced prevalence across groups through sampling |
| **Massaging** | `Massaging` | Flips selected labels to reduce prevalence disparity between groups |
| **Correlation Suppression** | `CorrelationSuppression` | Removes features highly correlated with sensitive attributes |
| **Feature Importance Suppression** | `FeatureImportanceSuppression` | Iteratively removes features most important for predicting sensitive attributes |

### Inprocessing Methods

| Method | Class | Description |
|--------|-------|-------------|
| **FairGBM** | `FairGBM` | LightGBM-based boosting with pre-defined fairness constraints |
| **Fairlearn Classifier** | `FairlearnClassifier` | Wrapper for Fairlearn's ExponentiatedGradient and GridSearch methods |

### Postprocessing Methods

| Method | Class | Description |
|--------|-------|-------------|
| **Group Threshold** | `GroupThreshold` | Adjusts thresholds per group to achieve fairness criteria |
| **Balanced Group Threshold** | `BalancedGroupThreshold` | Group-specific thresholds with global constraints |

Sources: [README.md:153-218]()

## Running Experiments

### DefaultExperiment Interface

The `DefaultExperiment` class provides a simplified interface for common experimental scenarios:

```python
from aequitas.flow import DefaultExperiment

experiment = DefaultExperiment.from_pandas(
    dataset, 
    target_feature="label", 
    sensitive_feature="attr", 
    experiment_size="small"
)
experiment.run()
experiment.plot_pareto()
```

The `experiment_size` parameter controls the number of trials:
- `test`: 1 model per method
- `small`: 10 models per method  
- `medium`: 50 models per method
- `large`: 100 models per method

Sources: [src/aequitas/flow/experiment/default.py:10-180](), [README.md:87-105]()

### Experiment Configuration

The `Experiment` class accepts detailed configuration through YAML files or dictionaries, specifying:

- **Datasets**: Data sources and splitting strategies
- **Methods**: Fair ML techniques and their hyperparameter spaces  
- **Optimization**: Sampler type, number of trials, parallel execution

```mermaid
graph TD
    subgraph "Configuration Structure"
        Config["experiment_config"]
        Datasets["datasets"]
        Methods["methods"]
        Optimization["optimization"]
    end
    
    subgraph "Dataset Config"
        DatasetClass["classpath: GenericDataset"]
        DatasetArgs["args: label_column, sensitive_column"]
        ThresholdConfig["threshold: type, value"]
    end
    
    subgraph "Methods Config"
        PreprocessingConfig["preprocessing"]
        InprocessingConfig["inprocessing"] 
        PostprocessingConfig["postprocessing"]
    end
    
    subgraph "Optimization Config"
        Sampler["sampler: TPESampler"]
        Trials["n_trials: 50"]
        Jobs["n_jobs: 1"]
    end
    
    Config --> Datasets
    Config --> Methods
    Config --> Optimization
    
    Datasets --> DatasetClass
    Datasets --> DatasetArgs
    Datasets --> ThresholdConfig
    
    Methods --> PreprocessingConfig
    Methods --> InprocessingConfig
    Methods --> PostprocessingConfig
    
    Optimization --> Sampler
    Optimization --> Trials
    Optimization --> Jobs
```

**Experiment Configuration Structure**: Shows the hierarchical configuration structure used by the Experiment class to specify datasets, methods, and optimization parameters.

Sources: [src/aequitas/flow/experiment/experiment.py:56-91](), [src/aequitas/flow/experiment/default.py:64-138]()

## Optimization and Evaluation

### ObjectiveFunction

The `ObjectiveFunction` class coordinates the training and evaluation of Fair ML pipelines. It implements the callable interface required by Optuna for hyperparameter optimization.

Key responsibilities:
- Samples hyperparameters using `suggest_callable_hyperparams`
- Constructs and trains preprocessing→inprocessing→postprocessing pipeline
- Evaluates on validation and test sets using `evaluate_performance` and `evaluate_fairness`
- Returns scalar metric for optimization

```mermaid
graph TB
    subgraph "ObjectiveFunction Workflow"
        Trial["trial: BaseTrial"]
        SampleHyperparams["suggest_callable_hyperparams"]
        ConstructPipeline["Construct Pipeline"]
        TrainPipeline["Train Pipeline"] 
        EvaluateModel["evaluate_model"]
        ReturnMetric["Return Scalar Metric"]
    end
    
    subgraph "Pipeline Components"
        PreprocessingMethod["preprocessing_method"]
        InprocessingMethod["inprocessing_method"] 
        PostprocessingMethod["postprocessing_method"]
        ThresholdMethod["threshold"]
    end
    
    subgraph "Evaluation Functions"
        EvaluatePerformance["evaluate_performance"]
        EvaluateFairness["evaluate_fairness"]
    end
    
    Trial --> SampleHyperparams
    SampleHyperparams --> ConstructPipeline
    ConstructPipeline --> PreprocessingMethod
    ConstructPipeline --> InprocessingMethod
    ConstructPipeline --> PostprocessingMethod
    ConstructPipeline --> ThresholdMethod
    
    ConstructPipeline --> TrainPipeline
    TrainPipeline --> EvaluateModel
    EvaluateModel --> EvaluatePerformance
    EvaluateModel --> EvaluateFairness
    EvaluateModel --> ReturnMetric
```

**ObjectiveFunction Workflow**: Details how each optimization trial constructs, trains, and evaluates a Fair ML pipeline to produce a scalar metric for Optuna.

Sources: [src/aequitas/flow/optimization/__init__.py:32-295]()

### Results and Artifacts

The system can save various artifacts during experimentation:

- **results**: Trial outcomes and metrics stored as `Result` objects
- **methods**: Serialized preprocessing, inprocessing, and postprocessing models
- **predictions**: Validation and test predictions as Parquet files
- **optimizer**: Optuna study state
- **transformed_datasets**: Preprocessed data

Results are organized hierarchically: `artifacts/{experiment_hash}/{dataset_name}/{method_name}/{trial_number}/`

Sources: [src/aequitas/flow/optimization/__init__.py:187-256](), [src/aequitas/flow/experiment/experiment.py:48-54]()

## Dataset Integration

### GenericDataset

The `GenericDataset` class provides flexible data loading and splitting capabilities for experiments:

```python
dataset = GenericDataset(
    label_column="target",
    sensitive_column="race", 
    categorical_columns=["education"],
    df=dataframe,  # or dataset_path="data.csv"
    split_type="random",  # or "column"
    split_values={"train": 0.7, "validation": 0.15, "test": 0.15}
)
```

The class supports:
- Loading from DataFrames, single files, or separate train/validation/test files
- Random or column-based splitting
- URL and local file path handling
- Parquet and CSV formats

Sources: [src/aequitas/flow/datasets/generic.py:19-204]()

## Integration with Core System

The Fair ML experiment system integrates with aequitas's core bias detection capabilities by using the same evaluation functions:

- `evaluate_performance`: Calculates standard ML metrics (accuracy, TPR, FPR, etc.)
- `evaluate_fairness`: Computes fairness metrics and disparities between groups

This ensures that experimental results use the same bias detection methodology as the core auditing system, providing consistent fairness assessments across both detection and mitigation workflows.

Sources: [src/aequitas/flow/optimization/__init__.py:257-262]()

---

# Page: Preprocessing Methods

# Preprocessing Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aequitas/flow/datasets/dataset.py](src/aequitas/flow/datasets/dataset.py)
- [src/aequitas/flow/methods/preprocessing/correlation_suppression.py](src/aequitas/flow/methods/preprocessing/correlation_suppression.py)
- [src/aequitas/flow/methods/preprocessing/data_repairer.py](src/aequitas/flow/methods/preprocessing/data_repairer.py)
- [src/aequitas/flow/methods/preprocessing/feature_importance_suppression.py](src/aequitas/flow/methods/preprocessing/feature_importance_suppression.py)
- [src/aequitas/flow/methods/preprocessing/identity.py](src/aequitas/flow/methods/preprocessing/identity.py)
- [src/aequitas/flow/methods/preprocessing/label_flipping.py](src/aequitas/flow/methods/preprocessing/label_flipping.py)
- [src/aequitas/flow/methods/preprocessing/massaging.py](src/aequitas/flow/methods/preprocessing/massaging.py)
- [src/aequitas/flow/methods/preprocessing/preprocessing.py](src/aequitas/flow/methods/preprocessing/preprocessing.py)
- [src/aequitas/flow/methods/preprocessing/prevalence_sample.py](src/aequitas/flow/methods/preprocessing/prevalence_sample.py)
- [src/aequitas/flow/utils/imports.py](src/aequitas/flow/utils/imports.py)

</details>



This document covers the preprocessing methods available in aequitas for bias mitigation at the data preparation stage. These methods transform training data to reduce bias before model training begins, implementing various fairness-through-preprocessing techniques.

For information about methods that modify model training itself, see [Inprocessing and Postprocessing Methods](#4.2). For the broader experimental framework that orchestrates these methods, see [Experiment Framework](#4.3).

## Architecture Overview

All preprocessing methods in aequitas inherit from the abstract `PreProcessing` base class, which enforces a consistent `fit`/`transform` interface pattern similar to scikit-learn transformers.

```mermaid
classDiagram
    class PreProcessing {
        <<abstract>>
        +fit(X, y, s) None
        +transform(X, y, s) tuple
        +_validate_dataset(X, y, s) None
        +used_in_inference bool
    }
    
    class LabelFlipping {
        +max_flip_rate float
        +fair_ordering bool
        +ordering_method str
        +_score_instances(X, y) Series
        +_label_flipping(y, s, scores) Series
    }
    
    class FeatureImportanceSuppression {
        +auc_threshold float
        +feature_importance_threshold float
        +remove_features list
    }
    
    class CorrelationSuppression {
        +correlation_threshold float
        +_correlation_ratio(cat, num) float
        +_cramerv(a, b) float
    }
    
    class PrevalenceSampling {
        +strategy str
        +alpha float
        +s_ref Any
        +calculate_sample_sizes(p, n, target, strategy, alpha) tuple
    }
    
    class DataRepairer {
        +repair_level float
        +definition int
        +_get_group_quantiles(X, s, column) dict
    }
    
    class Massaging {
        +classifier object
        +_rank(X, y, s) tuple
    }
    
    class Identity {
    }
    
    PreProcessing <|-- LabelFlipping
    PreProcessing <|-- FeatureImportanceSuppression
    PreProcessing <|-- CorrelationSuppression
    PreProcessing <|-- PrevalenceSampling
    PreProcessing <|-- DataRepairer
    PreProcessing <|-- Massaging
    PreProcessing <|-- Identity
```

**Sources:** [src/aequitas/flow/methods/preprocessing/preprocessing.py:7-64](), [src/aequitas/flow/methods/preprocessing/label_flipping.py:15-118](), [src/aequitas/flow/methods/preprocessing/feature_importance_suppression.py:12-52]()

### Base Class Interface

The `PreProcessing` abstract class defines the core contract that all preprocessing methods must implement:

| Method | Purpose | Returns |
|--------|---------|---------|
| `fit(X, y, s)` | Learn parameters from training data | None |
| `transform(X, y, s)` | Apply transformation to data | `(X_transformed, y_transformed, s_transformed)` |
| `_validate_dataset(X, y, s)` | Ensure `s` is categorical and not in `X` | None |

The `used_in_inference` attribute indicates whether the method needs to be applied during inference (e.g., feature removal methods) or only during training (e.g., label flipping methods).

**Sources:** [src/aequitas/flow/methods/preprocessing/preprocessing.py:8-63]()

## Label Modification Methods

These methods alter the target labels in the training data to reduce bias while preserving the feature space.

### LabelFlipping

The `LabelFlipping` class implements the Fair Ordering-Based Noise Correction method, which strategically flips a small fraction of training labels to reduce group disparities.

```mermaid
flowchart TB
    subgraph "LabelFlipping Workflow"
        A["fit(X, y, s)"] --> B["Train BaggingClassifier"]
        B --> C["Store ensemble"]
        
        D["transform(X, y, s)"] --> E["_score_instances()"]
        E --> F["Calculate ensemble margins or residuals"]
        F --> G["_label_flipping()"]
        G --> H["Fair ordering? Apply group-based constraints"]
        G --> I["Standard ordering? Flip top scores"]
        H --> J["Return (X, y_flipped, s)"]
        I --> J
    end
```

Key parameters:
- `max_flip_rate`: Maximum fraction of labels to flip (default 0.1)
- `fair_ordering`: Whether to consider group fairness when selecting labels to flip
- `ordering_method`: `"ensemble_margin"` or `"residuals"` for scoring instances
- `disparity_target`: Target disparity between groups (default 0.05)

The method uses a `BaggingClassifier` with configurable base estimators to score instances, then selectively flips labels either to equalize group prevalences (`fair_ordering=True`) or simply based on prediction confidence.

**Sources:** [src/aequitas/flow/methods/preprocessing/label_flipping.py:15-349]()

### Massaging

The `Massaging` class implements a simpler label flipping approach that promotes/demotes instances between groups to equalize prevalences.

The method identifies promotion candidates (negative labels in low-prevalence groups) and demotion candidates (positive labels in high-prevalence groups), then flips an calculated number of labels to balance group prevalences.

**Sources:** [src/aequitas/flow/methods/preprocessing/massaging.py:11-110]()

## Feature Suppression Methods

These methods remove features that are correlated with sensitive attributes, implementing fairness through unawareness.

### FeatureImportanceSuppression

Iteratively removes features that are most predictive of the sensitive attribute using a `RandomForestClassifier`.

```mermaid
flowchart TB
    subgraph "FeatureImportanceSuppression Process"
        A["fit(X, y, s)"] --> B["Train RandomForestClassifier on X → s"]
        B --> C["Calculate feature importances"]
        C --> D["AUC > threshold?"]
        D -->|Yes| E["Remove most important feature"]
        D -->|No| F["Stop removal"]
        E --> G["Feature importance > threshold?"]
        G -->|Yes| B
        G -->|No| F
        F --> H["Store remove_features list"]
        
        I["transform(X, y, s)"] --> J["X.drop(remove_features)"]
        J --> K["Return (X_transformed, y, s)"]
    end
```

Parameters:
- `auc_threshold`: AUC above which feature removal continues (default 0.5)
- `feature_importance_threshold`: Minimum importance for feature removal (default 0.1)
- `n_estimators`: Number of trees in random forest (default 10)

**Sources:** [src/aequitas/flow/methods/preprocessing/feature_importance_suppression.py:12-141]()

### CorrelationSuppression

Removes features with high correlation to the sensitive attribute using statistical measures appropriate for the data types.

The method calculates correlation using:
- **Cramér's V** for categorical-categorical relationships
- **Correlation ratio** for categorical-numerical relationships

```python
# Cramér's V calculation for categorical features
def _cramerv(self, a: np.ndarray, b: np.ndarray):
    contingency = pd.crosstab(index=[a], columns=[b])
    chi2 = chi2_contingency(contingency)[0]
    # ... bias correction and normalization
```

**Sources:** [src/aequitas/flow/methods/preprocessing/correlation_suppression.py:9-141]()

## Data Distribution Methods

### DataRepairer

Transforms feature distributions to make them more independent of the sensitive attribute by matching conditional distributions `P(X|s)` to the global distribution `P(X)`.

```mermaid
flowchart TB
    subgraph "DataRepairer Algorithm"
        A["fit(X, y, s)"] --> B["Calculate global quantiles P(X)"]
        B --> C["Calculate group quantiles P(X|s=g) for each group g"]
        C --> D["Store quantile mappings"]
        
        E["transform(X, y, s)"] --> F["For each feature and group"]
        F --> G["Map values to global quantile positions"]
        G --> H["Interpolate to global distribution"]
        H --> I["Apply repair_level blending"]
        I --> J["Return repaired data"]
    end
```

The `repair_level` parameter controls the transformation strength:
- `repair_level=0`: No transformation (original data)
- `repair_level=1`: Full transformation to global distribution
- `0 < repair_level < 1`: Blended transformation

**Sources:** [src/aequitas/flow/methods/preprocessing/data_repairer.py:9-191]()

## Sampling Methods

### PrevalenceSampling

Balances group prevalences through strategic under/oversampling rather than modifying features or labels.

```mermaid
flowchart TB
    subgraph "PrevalenceSampling Strategy"
        A["fit(X, y, s)"] --> B["Calculate current group prevalences"]
        B --> C["Determine reference prevalence"]
        C --> D["Calculate sampling rates for each group"]
        
        E["transform(X, y, s)"] --> F["strategy == 'undersample'?"]
        F -->|Yes| G["Remove samples to reach target prevalence"]
        F -->|No| H["Add bootstrap samples to reach target prevalence"]
        G --> I["Return balanced dataset"]
        H --> I
    end
```

Parameters:
- `strategy`: `"undersample"` or `"oversample"`
- `s_ref`: Reference group (`"global"` for dataset-wide prevalence)
- `alpha`: Controls prevalence adjustment strength (0=no change, 1=full equalization)

The method calculates exact sample sizes needed to achieve target prevalences using mathematical formulas that account for positive/negative class distributions within each group.

**Sources:** [src/aequitas/flow/methods/preprocessing/prevalence_sample.py:11-210]()

## Integration with Experiment Framework

Preprocessing methods integrate seamlessly with the experiment framework through the common `PreProcessing` interface:

```mermaid
flowchart LR
    subgraph "Experiment Pipeline"
        A["Dataset"] --> B["PreProcessing.fit()"]
        B --> C["PreProcessing.transform()"]
        C --> D["InProcessing Method"]
        D --> E["PostProcessing Method"]
        E --> F["Evaluation"]
    end
    
    subgraph "Available PreProcessing Methods"
        G["LabelFlipping"]
        H["FeatureImportanceSuppression"]
        I["CorrelationSuppression"]
        J["PrevalenceSampling"]
        K["DataRepairer"]
        L["Massaging"]
        M["Identity"]
    end
    
    G --> B
    H --> B
    I --> B
    J --> B
    K --> B
    L --> B
    M --> B
```

The `used_in_inference` attribute determines whether transformations must be applied during model inference:
- `True`: Feature suppression methods that modify the input space
- `False`: Label/sampling methods that only affect training data

**Sources:** [src/aequitas/flow/methods/preprocessing/preprocessing.py:7-64](), [src/aequitas/flow/methods/preprocessing/label_flipping.py:116](), [src/aequitas/flow/methods/preprocessing/feature_importance_suppression.py:45]()

---

# Page: Inprocessing and Postprocessing Methods

# Inprocessing and Postprocessing Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_images/aequitas_logo.svg](docs/_images/aequitas_logo.svg)
- [docs/_images/diagram.svg](docs/_images/diagram.svg)
- [docs/_images/disparity_chart.svg](docs/_images/disparity_chart.svg)
- [docs/_images/pareto_example.png](docs/_images/pareto_example.png)
- [docs/_images/summary_chart.svg](docs/_images/summary_chart.svg)
- [src/aequitas/flow/__init__.py](src/aequitas/flow/__init__.py)
- [src/aequitas/flow/datasets/generic.py](src/aequitas/flow/datasets/generic.py)
- [src/aequitas/flow/experiment/default.py](src/aequitas/flow/experiment/default.py)
- [src/aequitas/flow/experiment/experiment.py](src/aequitas/flow/experiment/experiment.py)
- [src/aequitas/flow/optimization/__init__.py](src/aequitas/flow/optimization/__init__.py)

</details>



This document covers bias mitigation techniques that operate during model training (inprocessing) and after model predictions (postprocessing) in the aequitas Fair ML pipeline. These methods work in conjunction with preprocessing methods to provide comprehensive bias mitigation capabilities.

For information about data preprocessing methods, see [Preprocessing Methods](#4.1). For details on setting up and running experiments with these methods, see [Experiment Framework](#4.3).

## Overview

Inprocessing and postprocessing methods form the core of aequitas' bias mitigation pipeline. Inprocessing methods modify the model training process to incorporate fairness constraints directly into the learning algorithm. Postprocessing methods adjust model outputs or decision thresholds after training to achieve fairness criteria without retraining the model.

## Method Pipeline Integration

The Fair ML methods in aequitas operate within a structured pipeline orchestrated by the `ObjectiveFunction` class. This pipeline ensures that preprocessing, inprocessing, and postprocessing methods work together seamlessly.

### Pipeline Flow

```mermaid
graph TD
    A["PreProcessing.fit()"] --> B["PreProcessing.transform()"]
    B --> C["InProcessing.fit()"]
    C --> D["InProcessing.predict_proba()"]
    D --> E{"PostProcessing fitted?"}
    E -->|No| F["PostProcessing.fit()"]
    E -->|Yes| G["PostProcessing.transform()"]
    F --> G
    G --> H{"Binary predictions?"}
    H -->|No| I["Threshold.fit()"]
    H -->|Yes| J["Final predictions"]
    I --> K["Threshold.transform()"]
    K --> J
```

**Sources:** [src/aequitas/flow/optimization/__init__.py:167-252]()

### ObjectiveFunction Integration

```mermaid
graph TB
    subgraph "ObjectiveFunction.__call__"
        A["preprocessing_method(**hyperparams)"]
        B["inprocessing_method(**hyperparams)"]
        C["postprocessing_method(**hyperparams)"]
        D["threshold"]
    end
    
    subgraph "Training Pipeline"
        E["preprocessing.fit(X_train, y_train, s_train)"]
        F["preprocessing.transform()"]
        G["inprocessing.fit(*preprocessing_output)"]
    end
    
    subgraph "Evaluation Pipeline"
        H["evaluate_model()"]
        I["X, y, s = preprocessing.transform()"]
        J["y_pred = inprocessing.predict_proba()"]
        K["postprocessing.fit() or transform()"]
        L["threshold.fit() or transform()"]
    end
    
    A --> E
    B --> G
    C --> K
    D --> L
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

**Sources:** [src/aequitas/flow/optimization/__init__.py:146-228](), [src/aequitas/flow/optimization/__init__.py:230-262]()

## Inprocessing Methods

Inprocessing methods modify the model training process to incorporate fairness constraints directly into the learning objective. Aequitas provides two main inprocessing approaches.

### FairGBM

`FairGBM` is a fairness-constrained gradient boosting method that extends LightGBM with explicit fairness constraints during training.

**Key characteristics:**
- Integrates fairness constraints into the boosting objective
- Supports multiple fairness metrics as constraints
- Maintains competitive predictive performance
- Built on the LightGBM framework

**Integration:**
```mermaid
graph LR
    A["InProcessing.fit()"] --> B["FairGBM training"]
    B --> C["fairness-constrained objective"]
    C --> D["trained FairGBM model"]
    D --> E["InProcessing.predict_proba()"]
```

**Sources:** [README.md:198-200](), [src/aequitas/flow/methods/inprocessing/fairgbm.py]()

### Fairlearn Classifier

The `FairlearnClassifier` provides an interface to fairness-aware algorithms from the Fairlearn library, including reduction-based approaches.

**Supported methods:**
- `ExponentiatedGradient`: Reduction approach using exponentiated gradient optimization
- `GridSearch`: Grid search over Lagrange multipliers for fairness constraints

**Key features:**
- Supports various base estimators
- Multiple fairness constraint types
- Integration with Fairlearn's constraint framework

**Sources:** [README.md:203-205](), [src/aequitas/flow/methods/inprocessing/fairlearn_classifier.py]()

## Postprocessing Methods

Postprocessing methods adjust model outputs or decision thresholds after training to achieve fairness criteria. These methods are particularly useful when retraining models is not feasible.

### Group Threshold

The `GroupThreshold` method adjusts decision thresholds independently for each group to achieve specific fairness criteria.

**Mechanism:**
- Computes group-specific thresholds
- Optimizes for target fairness metrics (e.g., equal FPR across groups)
- Maintains overall model performance

**Configuration parameters:**
- `threshold_type`: Method for threshold selection
- `threshold_value`: Target threshold or percentile
- `fairness_metric`: Metric to optimize (e.g., "fpr", "tpr")

```mermaid
graph TD
    A["model predictions"] --> B["GroupThreshold.fit()"]
    B --> C["compute group-specific thresholds"]
    C --> D["threshold_group_1"]
    C --> E["threshold_group_2"]
    C --> F["threshold_group_N"]
    
    G["new predictions"] --> H["GroupThreshold.transform()"]
    H --> I["apply group-specific thresholds"]
    I --> J["fair binary decisions"]
```

**Sources:** [README.md:209-211](), [src/aequitas/flow/methods/postprocessing/group_threshold.py]()

### Balanced Group Threshold

The `BalancedGroupThreshold` extends group-specific thresholding by incorporating global constraints alongside fairness objectives.

**Key features:**
- Achieves group fairness while satisfying global performance constraints
- Balances fairness and utility objectives
- Supports complex constraint scenarios

**Example use case:** Achieve demographic parity while maintaining a global false positive rate of 10%

**Optimization approach:**
- Solves constrained optimization problem
- Balances group-level fairness with system-level performance
- Provides Pareto-optimal solutions

```mermaid
graph TD
    A["model predictions"] --> B["BalancedGroupThreshold.fit()"]
    B --> C["define fairness objective"]
    B --> D["define global constraints"]
    C --> E["constrained optimization"]
    D --> E
    E --> F["optimal group thresholds"]
    
    G["new predictions"] --> H["BalancedGroupThreshold.transform()"]
    H --> I["apply balanced thresholds"]
    I --> J["fair + globally constrained decisions"]
```

**Sources:** [README.md:214-216](), [src/aequitas/flow/methods/postprocessing/balanced_group_threshold.py]()

## Experiment Integration

### Method Configuration

In the experiment framework, inprocessing and postprocessing methods are configured through YAML specifications or programmatic setup in `DefaultExperiment`.

```mermaid
graph TB
    subgraph "Experiment Configuration"
        A["methods config"]
        B["preprocessing"]
        C["inprocessing"] 
        D["postprocessing"]
    end
    
    subgraph "Method Instantiation"
        E["read_method_step()"]
        F["import_object(classpath)"]
        G["method_class(**hyperparams)"]
    end
    
    subgraph "Pipeline Execution"
        H["ObjectiveFunction"]
        I["OptunaTuner.optimize()"]
        J["hyperparameter search"]
    end
    
    A --> B
    A --> C
    A --> D
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

**Sources:** [src/aequitas/flow/experiment/experiment.py:137-146](), [src/aequitas/flow/experiment/experiment.py:206-218]()

### DefaultExperiment Usage

The `DefaultExperiment` class provides simplified access to inprocessing and postprocessing methods:

```mermaid
graph LR
    A["DefaultExperiment"] --> B["methods='all'"]
    B --> C["baseline_methods"]
    B --> D["inprocessing_methods"] 
    B --> E["postprocessing_methods"]
    
    F["methods=['inprocessing']"] --> D
    G["use_baseline=True"] --> C
```

**Method selection:**
- `methods="all"`: Includes both inprocessing and postprocessing
- `methods=["inprocessing"]`: Only inprocessing methods
- `use_baseline=True`: Includes identity/baseline methods

**Sources:** [src/aequitas/flow/experiment/default.py:98-117]()

### Hyperparameter Optimization

The optimization framework uses Optuna to search hyperparameter spaces for all method types simultaneously:

```mermaid
graph TD
    A["suggest_callable_hyperparams()"] --> B["sample hyperparameters"]
    B --> C["separate_configs()"]
    C --> D["inprocessing_hyperparams"]
    C --> E["postprocessing_hyperparams"]
    
    D --> F["inprocessing_method(**hyperparams)"]
    E --> G["postprocessing_method(**hyperparams)"]
    
    F --> H["training pipeline"]
    G --> H
    H --> I["evaluate fairness & performance"]
    I --> J["return objective value"]
```

**Sources:** [src/aequitas/flow/optimization/__init__.py:150-158](), [src/aequitas/flow/optimization/__init__.py:275-288]()

## Threshold Integration

Both inprocessing and postprocessing methods work with the `Threshold` component for final binary decision making:

```mermaid
graph LR
    A["continuous predictions"] --> B{"binary predictions?"}
    B -->|No| C["Threshold.fit()"]
    B -->|Yes| D["final decisions"]
    C --> E["Threshold.transform()"]
    E --> D
    
    F["threshold_type"] --> C
    G["threshold_value"] --> C
```

**Threshold types:**
- `"fixed"`: Fixed threshold value
- `"top_pct"`: Top percentile selection
- Other configurable threshold strategies

**Sources:** [src/aequitas/flow/optimization/__init__.py:249-252](), [src/aequitas/flow/methods/postprocessing/threshold.py]()

---

# Page: Experiment Framework

# Experiment Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_images/aequitas_logo.svg](docs/_images/aequitas_logo.svg)
- [docs/_images/diagram.svg](docs/_images/diagram.svg)
- [docs/_images/disparity_chart.svg](docs/_images/disparity_chart.svg)
- [docs/_images/pareto_example.png](docs/_images/pareto_example.png)
- [docs/_images/summary_chart.svg](docs/_images/summary_chart.svg)
- [src/aequitas/flow/__init__.py](src/aequitas/flow/__init__.py)
- [src/aequitas/flow/datasets/generic.py](src/aequitas/flow/datasets/generic.py)
- [src/aequitas/flow/experiment/default.py](src/aequitas/flow/experiment/default.py)
- [src/aequitas/flow/experiment/experiment.py](src/aequitas/flow/experiment/experiment.py)
- [src/aequitas/flow/optimization/__init__.py](src/aequitas/flow/optimization/__init__.py)

</details>



The Experiment Framework provides a systematic approach for conducting Fair ML research by orchestrating hyperparameter optimization across preprocessing, inprocessing, and postprocessing methods. This framework enables researchers to evaluate bias mitigation techniques through automated experimentation with configurable parameters and Pareto front analysis.

For information about individual Fair ML methods, see [Preprocessing Methods](#4.1) and [Inprocessing and Postprocessing Methods](#4.2). For details about bias detection and evaluation, see [Core Bias Detection System](#2).

## Architecture Overview

The experiment framework consists of three main components that work together to automate Fair ML experimentation:

```mermaid
graph TB
    subgraph "Entry Points"
        DefaultExperiment["DefaultExperiment<br/>Quick setup with presets"]
        Experiment["Experiment<br/>Granular configuration"]
    end
    
    subgraph "Core Orchestration"
        ConfigReader["ConfigReader<br/>YAML configuration parsing"]
        ObjectiveFunction["ObjectiveFunction<br/>ML pipeline execution"]
        OptunaTuner["OptunaTuner<br/>Hyperparameter optimization"]
    end
    
    subgraph "Method Pipeline"
        PreProcessing["PreProcessing<br/>Data transformation"]
        InProcessing["InProcessing<br/>Fair model training"]
        PostProcessing["PostProcessing<br/>Prediction adjustment"]
        Threshold["Threshold<br/>Binary classification"]
    end
    
    subgraph "Data Management"
        GenericDataset["GenericDataset<br/>Data loading and splitting"]
        Artifacts["Artifact Storage<br/>Models, predictions, results"]
    end
    
    subgraph "Analysis"
        ParetoPlot["Plot.visualize<br/>Pareto front analysis"]
        Results["Results DataFrame<br/>Performance metrics"]
    end
    
    DefaultExperiment --> Experiment
    Experiment --> ConfigReader
    Experiment --> OptunaTuner
    OptunaTuner --> ObjectiveFunction
    
    ObjectiveFunction --> PreProcessing
    ObjectiveFunction --> InProcessing
    ObjectiveFunction --> PostProcessing
    ObjectiveFunction --> Threshold
    ObjectiveFunction --> GenericDataset
    ObjectiveFunction --> Artifacts
    
    Experiment --> ParetoPlot
    ObjectiveFunction --> Results
```

**Sources:** [src/aequitas/flow/experiment/experiment.py:25-298](), [src/aequitas/flow/experiment/default.py:10-180](), [src/aequitas/flow/optimization/__init__.py:32-295]()

## Main Components

### Experiment Class

The `Experiment` class provides comprehensive control over Fair ML experimentation with full configuration flexibility:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `config_file` | YAML-based experiment specification | Methods, datasets, optimization parameters |
| `save_artifacts` | Artifact preservation control | Results, models, predictions, transformed datasets |
| `sampler` | Optuna sampling strategy | TPESampler, RandomSampler, GridSampler |
| `artifacts_folder` | Output directory management | Organized by experiment hash |

The class supports artifact types defined in `POSSIBLE_ARTIFACTS`: `"results"`, `"methods"`, `"predictions"`, `"optimizer"`, `"transformed_datasets"`.

**Sources:** [src/aequitas/flow/experiment/experiment.py:25-113]()

### DefaultExperiment Class

The `DefaultExperiment` class simplifies experiment setup through predefined configurations:

| Parameter | Options | Description |
|-----------|---------|-------------|
| `experiment_size` | `"test"`, `"small"`, `"medium"`, `"large"` | Number of trials per method (1, 10, 50, 100) |
| `methods` | `"all"`, `["preprocessing"]`, `["inprocessing"]` | Method categories to include |
| `use_baseline` | `True`, `False` | Include baseline identity methods |

**Sources:** [src/aequitas/flow/experiment/default.py:10-89]()

## Experiment Workflow

The experiment execution follows a systematic pipeline that coordinates multiple Fair ML methods:

```mermaid
flowchart TD
    subgraph "Configuration Phase"
        LoadConfig["experiment.run()<br/>Load YAML config"]
        ReadDatasets["_read_datasets()<br/>Load and split data"]
        GenerateHash["generate_hash()<br/>Create experiment ID"]
    end
    
    subgraph "Method Iteration"
        MethodLoop["For each method in config.methods"]
        InstantiateMethods["Import method classes<br/>PreProcessing, InProcessing, PostProcessing"]
        CreateObjective["ObjectiveFunction<br/>Pipeline coordinator"]
    end
    
    subgraph "Optimization Loop"
        OptunaTrial["OptunaTuner.optimize<br/>Hyperparameter sampling"]
        SuggestParams["suggest_callable_hyperparams<br/>Sample hyperparameters"]
        ExecutePipeline["ObjectiveFunction.__call__<br/>Execute ML pipeline"]
    end
    
    subgraph "Pipeline Execution"
        FitPreprocessing["preprocessing.fit(X_train, y_train, s_train)"]
        TransformData["preprocessing.transform()"]
        FitInprocessing["inprocessing.fit()"]
        PredictValidation["inprocessing.predict_proba(X_val)"]
        FitPostprocessing["postprocessing.fit(X_val, y_pred_val, y_val, s_val)"]
        TransformPredictions["postprocessing.transform()"]
        ApplyThreshold["threshold.transform()"]
        EvaluateMetrics["evaluate_performance(), evaluate_fairness()"]
    end
    
    subgraph "Output Generation"
        SaveArtifacts["Save models, predictions, results"]
        PlotPareto["plot_pareto()<br/>Visualize trade-offs"]
    end
    
    LoadConfig --> ReadDatasets
    ReadDatasets --> GenerateHash
    GenerateHash --> MethodLoop
    MethodLoop --> InstantiateMethods
    InstantiateMethods --> CreateObjective
    CreateObjective --> OptunaTrial
    OptunaTrial --> SuggestParams
    SuggestParams --> ExecutePipeline
    ExecutePipeline --> FitPreprocessing
    FitPreprocessing --> TransformData
    TransformData --> FitInprocessing
    FitInprocessing --> PredictValidation
    PredictValidation --> FitPostprocessing
    FitPostprocessing --> TransformPredictions
    TransformPredictions --> ApplyThreshold
    ApplyThreshold --> EvaluateMetrics
    EvaluateMetrics --> SaveArtifacts
    SaveArtifacts --> PlotPareto
```

**Sources:** [src/aequitas/flow/experiment/experiment.py:165-266](), [src/aequitas/flow/optimization/__init__.py:146-228]()

## Configuration System

### YAML Configuration Structure

Experiments are configured through YAML files with three main sections:

```yaml
datasets:
  - DatasetName:
      classpath: "aequitas.flow.datasets.GenericDataset"
      args:
        label_column: "label"
        sensitive_column: "sensitive_attr"
      threshold:
        type: "fixed"
        value: 0.5

methods:
  - MethodName:
      preprocessing:
        PreprocessingClass:
          classpath: "aequitas.flow.methods.preprocessing.PrevalenceSampling"
          args:
            target_prevalence: 0.5
      inprocessing:
        InprocessingClass:
          classpath: "aequitas.flow.methods.inprocessing.FairGBM"
          args:
            n_estimators: 100
      postprocessing:
        PostprocessingClass:
          classpath: "aequitas.flow.methods.postprocessing.GroupThreshold"

optimization:
  sampler: "TPESampler"
  sampler_args: {}
  n_trials: 50
  n_jobs: 1
```

**Sources:** [src/aequitas/flow/experiment/experiment.py:86-89](), [src/aequitas/flow/experiment/default.py:64-86]()

### DefaultExperiment Configuration Generation

The `DefaultExperiment._generate_config()` method automatically creates configurations based on simplified parameters:

| Method Category | Included Classes |
|----------------|------------------|
| `baseline_methods` | Identity transformations for comparison |
| `preprocessing_methods` | LabelFlipping, PrevalenceSampling, etc. |
| `inprocessing_methods` | FairGBM, Fairlearn classifiers |

**Sources:** [src/aequitas/flow/experiment/default.py:90-138]()

## Optimization Process

### ObjectiveFunction Execution

The `ObjectiveFunction` class coordinates the complete ML pipeline for each Optuna trial:

| Phase | Method | Purpose |
|-------|--------|---------|
| Hyperparameter Sampling | `suggest_callable_hyperparams()` | Sample parameters for all pipeline components |
| Pipeline Training | `preprocessing.fit()` → `inprocessing.fit()` | Train transformation and model |
| Validation Evaluation | `evaluate_model(X_val, y_val, s_val)` | Compute fairness and performance metrics |
| Test Evaluation | `evaluate_model(X_test, y_test, s_test)` | Optional final evaluation |
| Artifact Storage | Save models, predictions, results | Preserve trial artifacts |

The optimization objective can be a single metric or a weighted combination using the `alpha` parameter.

**Sources:** [src/aequitas/flow/optimization/__init__.py:146-228]()

### Hyperparameter Configuration Separation

The framework handles hyperparameters for multiple pipeline components through systematic prefixing:

```python
# Hyperparameters are prefixed by component index
# 0_ = preprocessing, 1_ = inprocessing, 2_ = postprocessing
configs = {
    "0_target_prevalence": 0.5,  # preprocessing
    "1_n_estimators": 100,       # inprocessing  
    "2_threshold_type": "fixed"  # postprocessing
}
```

**Sources:** [src/aequitas/flow/optimization/__init__.py:264-288]()

## Results and Analysis

### Results Data Structure

The `ObjectiveFunction` maintains experiment results through the `TrialResults` dataclass:

| Field | Type | Content |
|-------|------|---------|
| `id` | int | Trial identifier |
| `hyperparameters` | dict | Sampled hyperparameter values |
| `validation_results` | dict | Validation metrics (fairness + performance) |
| `test_results` | dict | Test metrics (optional) |
| `fit_time` | float | Training time in seconds |
| `algorithm` | str | Method identifier |

**Sources:** [src/aequitas/flow/optimization/__init__.py:19-30](), [src/aequitas/flow/optimization/__init__.py:36-46]()

### Pareto Front Visualization

The `plot_pareto()` method generates trade-off analysis between fairness and performance metrics:

```python
experiment.plot_pareto(
    dataset="Dataset",
    fairness_metric="Predictive Equality", 
    performance_metric="TPR",
    split="test"
)
```

The visualization identifies optimal trade-offs across all tested Fair ML methods.

**Sources:** [src/aequitas/flow/experiment/experiment.py:284-298]()

## Usage Patterns

### Quick Experimentation with DefaultExperiment

```python
from aequitas.flow import DefaultExperiment

experiment = DefaultExperiment.from_pandas(
    df=dataset,
    target_feature="label",
    sensitive_feature="attr", 
    experiment_size="small"
)
experiment.run()
experiment.plot_pareto()
```

### Custom Configuration with Experiment

```python
from aequitas.flow import Experiment

experiment = Experiment(
    config_file=Path("experiment_config.yaml"),
    save_artifacts=True,
    artifacts=("results", "methods", "predictions")
)
experiment.run()
```

**Sources:** [README.md:92-98](), [src/aequitas/flow/experiment/experiment.py:56-89]()

---

# Page: Data and Datasets

# Data and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aequitas/flow/datasets/baf.py](src/aequitas/flow/datasets/baf.py)
- [src/aequitas/flow/datasets/folktables.py](src/aequitas/flow/datasets/folktables.py)
- [src/aequitas_cli/configs_csv_example.yaml](src/aequitas_cli/configs_csv_example.yaml)
- [src/aequitas_cli/configs_database_example.yaml](src/aequitas_cli/configs_database_example.yaml)
- [src/aequitas_cli/utils/io.py](src/aequitas_cli/utils/io.py)
- [tests/flow/datasets/test_baf.py](tests/flow/datasets/test_baf.py)
- [tests/flow/datasets/test_folktables.py](tests/flow/datasets/test_folktables.py)
- [tests/flow/datasets/test_generic.py](tests/flow/datasets/test_generic.py)

</details>



This document covers the data infrastructure in aequitas, including data requirements, supported formats, built-in datasets, and the data loading pipeline. It explains how aequitas ingests data from various sources (CSV files, databases, built-in datasets) and transforms it into the standardized format required for bias analysis.

For detailed documentation of specific built-in datasets like COMPAS and FolkTables, see [Built-in Datasets](#5.1). For information about custom data requirements and formats, see [Data Requirements and Custom Datasets](#5.2).

## Data Requirements Overview

Aequitas requires datasets to contain three essential column types for bias analysis:

| Column Type | Purpose | Examples |
|-------------|---------|----------|
| **Score Column** | Model predictions or risk scores | `score`, `predicted_probability`, `risk_score` |
| **Label Column** | Ground truth labels | `label_value`, `actual_outcome`, `fraud_bool` |
| **Attribute Columns** | Protected attributes for bias analysis | `race`, `gender`, `age_group`, `customer_age_bin` |

The system performs bias analysis by comparing model performance across different groups defined by the attribute columns.

**Sources:** [src/aequitas_cli/configs_csv_example.yaml:29-30](), [src/aequitas_cli/configs_database_example.yaml:29-30]()

## Data Sources and Formats

### Data Source Architecture

```mermaid
graph TD
    subgraph "Data Sources"
        CSV["CSV Files<br/>(.csv)"]
        DB["Database<br/>(PostgreSQL)"]
        Parquet["Parquet Files<br/>(.parquet)"]
        BuiltIn["Built-in Datasets<br/>(FolkTables, BAF)"]
    end
    
    subgraph "Loading Functions"
        CSVLoader["get_csv_data()<br/>pandas.read_csv()"]
        DBLoader["get_db_data()<br/>pandas.DataFrame.pg_copy_from()"]
        ParquetLoader["pandas.read_parquet()"]
        DatasetLoader["Dataset.load_data()<br/>FolkTables/BAF classes"]
    end
    
    subgraph "Preprocessing"
        Validation["Data Validation<br/>• Required columns<br/>• Data types<br/>• Missing values"]
        Transform["Data Transform<br/>• Categorical encoding<br/>• Boolean conversion<br/>• Age binning"]
    end
    
    subgraph "Standardized Format"
        DataFrame["pandas.DataFrame<br/>• score column<br/>• label_value column<br/>• attribute columns"]
    end
    
    CSV --> CSVLoader
    DB --> DBLoader
    Parquet --> ParquetLoader
    BuiltIn --> DatasetLoader
    
    CSVLoader --> Validation
    DBLoader --> Validation
    ParquetLoader --> Validation
    DatasetLoader --> Transform
    
    Validation --> DataFrame
    Transform --> DataFrame
```

**Sources:** [src/aequitas_cli/utils/io.py:17-30](), [src/aequitas_cli/utils/io.py:33-45](), [src/aequitas/flow/datasets/folktables.py:222-236](), [src/aequitas/flow/datasets/baf.py:164-167]()

### Supported Data Formats

| Format | Loading Function | Use Case | Configuration |
|--------|------------------|----------|---------------|
| **CSV** | `get_csv_data()` | Simple file-based analysis | File path in CLI or config |
| **Database** | `get_db_data()` | Production data pipelines | Database credentials + SQL query |
| **Parquet** | `pd.read_parquet()` | Large datasets, built-in datasets | File path, better performance |

**Database Configuration Example:**
```yaml
db:
    db_credentials:
        host: your_host
        database: your_db
        user: your_user
        password: your_pass
        port: 5432
    input_query: "select id, score, label_value, attribute_1 from results.predictions..."
```

**Sources:** [src/aequitas_cli/configs_database_example.yaml:20-30](), [src/aequitas_cli/utils/io.py:104-125]()

## Dataset Class Architecture

### Built-in Dataset Class Hierarchy

```mermaid
classDiagram
    class Dataset {
        <<abstract>>
        +load_data()
        +create_splits()
        +data: DataFrame
        +train: DataFrame
        +validation: DataFrame
        +test: DataFrame
    }
    
    class FolkTables {
        +variant: str
        +label_column: str
        +sensitive_column: str
        +VARIANTS: ["ACSIncome", "ACSEmployment", ...]
        +LABEL_COLUMNS: dict
        +CATEGORICAL_COLUMNS: dict
        +BOOL_COLUMNS: dict
        +load_data()
        +create_splits()
        +_download_data()
    }
    
    class BankAccountFraud {
        +variant: str
        +label_column: str = "fraud_bool"
        +sensitive_column: str = "customer_age_bin"
        +VARIANTS: ["Base", "TypeI", "TypeII", ...]
        +CATEGORICAL_COLUMNS: list
        +load_data()
        +create_splits()
        +_download_data()
    }
    
    class GenericDataset {
        +label_column: str
        +sensitive_column: str
        +dataset_path: Path
        +df: DataFrame
        +split_type: str
        +load_data()
        +create_splits()
    }
    
    Dataset <|-- FolkTables
    Dataset <|-- BankAccountFraud
    Dataset <|-- GenericDataset
```

**Sources:** [src/aequitas/flow/datasets/folktables.py:94-132](), [src/aequitas/flow/datasets/baf.py:42-84](), [tests/flow/datasets/test_generic.py:24-31]()

### Dataset Configuration Parameters

Each dataset class supports flexible configuration for different use cases:

| Parameter | Purpose | FolkTables Example | BAF Example |
|-----------|---------|-------------------|-------------|
| `variant` | Dataset variant selection | `"ACSIncome"`, `"ACSEmployment"` | `"Base"`, `"TypeI"`, `"Sample"` |
| `split_type` | Data splitting method | `"predefined"`, `"random"` | `"month"`, `"random"` |
| `label_column` | Target variable | `"PINCP"` (income) | `"fraud_bool"` |
| `sensitive_column` | Bias analysis attribute | `"RAC1P"` (race), `"AGEP_bin"` (age) | `"customer_age_bin"`, `"housing_status"` |
| `path` | Data location | Local or URL path | Local or URL path |

**Sources:** [src/aequitas/flow/datasets/folktables.py:95-106](), [src/aequitas/flow/datasets/baf.py:71-83]()

## Data Loading and Preprocessing Pipeline

### Data Processing Flow

```mermaid
flowchart LR
    subgraph "Input Sources"
        Raw["Raw Data<br/>• CSV files<br/>• Database queries<br/>• Built-in datasets"]
    end
    
    subgraph "Loading Stage"
        LoadFunc["Loading Functions<br/>• get_csv_data()<br/>• get_db_data()<br/>• Dataset.load_data()"]
    end
    
    subgraph "Preprocessing Stage"
        TypeConv["Type Conversion<br/>• Categorical: astype('category')<br/>• Boolean: replace(2,0)<br/>• Age binning: >= age_cutoff"]
        
        Validation["Column Validation<br/>• Required columns present<br/>• Data type consistency<br/>• Missing value handling"]
    end
    
    subgraph "Split Creation"
        SplitLogic["Split Logic<br/>• Random: sample(frac=...)<br/>• Predefined: use indexes<br/>• Month-based: month.isin(...)"]
    end
    
    subgraph "Output Format"
        StandardDF["Standardized DataFrame<br/>• score column<br/>• label_value column<br/>• categorical attributes<br/>• train/validation/test splits"]
    end
    
    Raw --> LoadFunc
    LoadFunc --> TypeConv
    TypeConv --> Validation
    Validation --> SplitLogic
    SplitLogic --> StandardDF
```

**Sources:** [src/aequitas/flow/datasets/folktables.py:238-250](), [src/aequitas/flow/datasets/baf.py:168-175](), [src/aequitas/flow/datasets/folktables.py:255-271]()

### Data Type Processing Examples

The system automatically handles common data preprocessing tasks:

**Categorical Column Processing:**
```python
# FolkTables categorical columns
for col in CATEGORICAL_COLUMNS[self.variant]:
    self.data[col] = self.data[col].astype("category")
```

**Boolean Column Processing:**
```python
# Convert 2 -> 0 for boolean columns, keep as category for sensitive attributes
for col in BOOL_COLUMNS[self.variant]:
    self.data[col] = (
        self.data[col]
        .replace(2, 0)
        .astype("category" if col == self.sensitive_column else bool)
    )
```

**Age Binning:**
```python
# Create binary age groups for bias analysis
if self.sensitive_column == "AGEP_bin":
    self.data["AGEP_bin"] = self.data["AGEP"] >= self.age_cutoff
    self.data["AGEP_bin"] = self.data["AGEP_bin"].astype("category")
```

**Sources:** [src/aequitas/flow/datasets/folktables.py:238-250](), [src/aequitas/flow/datasets/baf.py:171-175]()

## Configuration for Different Data Sources

### CSV-based Configuration

CSV files are the simplest data source, requiring only file path specification:

```yaml
# Basic CSV configuration - no database section needed
score_thresholds:
    rank_abs: [150, 300]
    rank_pct: [0.01, 0.02, 0.05, 0.10]
ref_groups_method: "predefined"
fairness_threshold: 0.8
```

### Database-based Configuration

Database sources require connection credentials and SQL queries:

```yaml
db:
    db_credentials:
        host: your_host
        database: your_db
        user: your_user
        password: your_pass
        port: 5432
    input_query: "select id, score, label_value, attribute_1, attribute_2 from results.predictions..."
    output_schema: test_results
    output_table: aequitas_group
```

The `input_query` must return a table with the required columns: score, label_value, and attribute columns for bias analysis.

**Sources:** [src/aequitas_cli/configs_csv_example.yaml:1-17](), [src/aequitas_cli/configs_database_example.yaml:19-34]()

---

# Page: Built-in Datasets

# Built-in Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples/compas_demo.ipynb](docs/source/examples/compas_demo.ipynb)
- [src/aequitas/flow/datasets/baf.py](src/aequitas/flow/datasets/baf.py)
- [src/aequitas/flow/datasets/folktables.py](src/aequitas/flow/datasets/folktables.py)
- [src/aequitas/plotting.py](src/aequitas/plotting.py)
- [src/aequitas/squarify_flipped.py](src/aequitas/squarify_flipped.py)
- [tests/flow/datasets/test_baf.py](tests/flow/datasets/test_baf.py)
- [tests/flow/datasets/test_folktables.py](tests/flow/datasets/test_folktables.py)
- [tests/flow/datasets/test_generic.py](tests/flow/datasets/test_generic.py)

</details>



This document covers the pre-configured datasets included with aequitas for bias and fairness analysis. These datasets provide ready-to-use examples for testing bias detection methods and demonstrating fairness evaluation workflows.

For information about using custom datasets, see [Data Requirements and Custom Datasets](#5.2). For guidance on the experiment framework that uses these datasets, see [Experiment Framework](#4.3).

## Overview

Aequitas includes three categories of built-in datasets:

1. **FolkTables** - US Census American Community Survey data variants for income, employment, and demographic analysis
2. **BankAccountFraud** - Synthetic financial fraud detection datasets with temporal splits  
3. **COMPAS** - Criminal justice risk assessment data used in the famous ProPublica bias analysis
4. **Generic** - Framework for loading custom datasets with standardized interfaces

```mermaid
graph TB
    subgraph "Dataset Sources"
        Census["US Census ACS Data"]
        Synthetic["Synthetic Financial Data"] 
        RealWorld["COMPAS Criminal Justice Data"]
        Custom["Custom User Data"]
    end
    
    subgraph "Dataset Classes"
        FolkTables["FolkTables"]
        BAF["BankAccountFraud"] 
        Generic["GenericDataset"]
        CompasExample["COMPAS Example"]
    end
    
    subgraph "Key Features"
        AutoDownload["Automatic Download"]
        PreSplits["Predefined Splits"]
        Variants["Multiple Variants"]
        StandardAPI["Standard API"]
    end
    
    Census --> FolkTables
    Synthetic --> BAF
    RealWorld --> CompasExample
    Custom --> Generic
    
    FolkTables --> AutoDownload
    FolkTables --> PreSplits
    FolkTables --> Variants
    
    BAF --> AutoDownload
    BAF --> PreSplits  
    BAF --> Variants
    
    Generic --> StandardAPI
    CompasExample --> StandardAPI
```

**Sources:** [src/aequitas/flow/datasets/folktables.py:12-19](), [src/aequitas/flow/datasets/baf.py:12](), [docs/source/examples/compas_demo.ipynb:166]()

## FolkTables Datasets

The `FolkTables` class provides access to US Census American Community Survey data with multiple prediction tasks and sensitive attributes.

### Available Variants

```mermaid
graph LR
    subgraph "FolkTables Variants"
        ACSIncome["ACSIncome<br/>Income Prediction"]
        ACSEmployment["ACSEmployment<br/>Employment Status"] 
        ACSMobility["ACSMobility<br/>Geographic Mobility"]
        ACSPublicCoverage["ACSPublicCoverage<br/>Public Health Coverage"]
        ACSTravelTime["ACSTravelTime<br/>Commute Time"]
        ACSSample["ACS_sample<br/>Sample Dataset"]
    end
    
    subgraph "Label Columns"
        PINCP["PINCP - Income"]
        ESR["ESR - Employment Status"]
        MIG["MIG - Migration"]
        PUBCOV["PUBCOV - Public Coverage"]
        JWMNP["JWMNP - Travel Time"]
    end
    
    ACSIncome --> PINCP
    ACSSample --> PINCP
    ACSEmployment --> ESR
    ACSMobility --> MIG
    ACSPublicCoverage --> PUBCOV
    ACSTravelTime --> JWMNP
```

**Sources:** [src/aequitas/flow/datasets/folktables.py:12-19](), [src/aequitas/flow/datasets/folktables.py:21-28]()

### Key Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `variant` | str | Required | Dataset variant name from `VARIANTS` |
| `split_type` | str | "predefined" | Split method: "predefined" or "random" |
| `sensitive_column` | str | "RAC1P" | Protected attribute column |
| `label_column` | str | Auto-detected | Target prediction column |
| `path` | Path | Auto-download | Local storage path |
| `age_cutoff` | int | 50 | Binary age threshold for "AGEP_bin" |

**Sources:** [src/aequitas/flow/datasets/folktables.py:95-106](), [src/aequitas/flow/datasets/folktables.py:163-182]()

### Usage Example

```python
from aequitas.flow.datasets.folktables import FolkTables

# Load ACS Income dataset with race as sensitive attribute
dataset = FolkTables(
    variant="ACSIncome",
    sensitive_column="RAC1P",  # Race 
    split_type="predefined"
)

dataset.load_data()
dataset.create_splits()

# Access splits
train_data = dataset.train
test_data = dataset.test
validation_data = dataset.validation
```

**Sources:** [src/aequitas/flow/datasets/folktables.py:209-254](), [src/aequitas/flow/datasets/folktables.py:255-271]()

## BankAccountFraud Datasets

The `BankAccountFraud` class provides synthetic financial fraud detection data with temporal characteristics and multiple bias scenarios.

### Dataset Architecture

```mermaid
graph TB
    subgraph "BAF Variants"
        Base["Base<br/>Original Dataset"]
        TypeI["TypeI<br/>Age Bias"]
        TypeII["TypeII<br/>Gender Bias"] 
        TypeIII["TypeIII<br/>State Bias"]
        TypeIV["TypeIV<br/>Multiple Bias"]
        TypeV["TypeV<br/>Intersectional Bias"]
        Sample["Sample<br/>Small Test Dataset"]
    end
    
    subgraph "Temporal Splits"
        Month0["Month 0-5<br/>Training"]
        Month6["Month 6<br/>Validation"] 
        Month7["Month 7<br/>Testing"]
    end
    
    subgraph "Key Features"
        FraudBool["fraud_bool - Label"]
        CustomerAge["customer_age_bin - Sensitive"]
        Features["payment_type, employment_status,<br/>housing_status, device_os"]
    end
    
    Base --> Month0
    TypeI --> Month6
    Sample --> Month7
    
    Month0 --> FraudBool
    Month6 --> CustomerAge
    Month7 --> Features
```

**Sources:** [src/aequitas/flow/datasets/baf.py:12](), [src/aequitas/flow/datasets/baf.py:29-33](), [src/aequitas/flow/datasets/baf.py:14-20]()

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `variant` | str | Required | One of Base, TypeI-V, Sample |
| `split_type` | str | "month" | "month" or "random" splitting |
| `splits` | dict | Month-based | Train/validation/test month assignments |
| `sensitive_column` | str | "customer_age_bin" | Protected attribute |
| `label_column` | str | "fraud_bool" | Binary fraud indicator |
| `age_cutoff` | int | 50 | Age threshold for binary grouping |

**Sources:** [src/aequitas/flow/datasets/baf.py:71-83](), [src/aequitas/flow/datasets/baf.py:86-95]()

### Loading and Splitting

```python
from aequitas.flow.datasets.baf import BankAccountFraud

# Load TypeI dataset with month-based splits
dataset = BankAccountFraud(
    variant="TypeI",
    split_type="month",
    splits={
        "train": (0, 1, 2, 3, 4, 5),
        "validation": (6,),
        "test": (7,)
    }
)

dataset.load_data() 
dataset.create_splits()
```

**Sources:** [src/aequitas/flow/datasets/baf.py:154-203](), [src/aequitas/flow/datasets/baf.py:177-203]()

## COMPAS Dataset

The COMPAS dataset represents the criminal justice risk assessment data analyzed in the famous ProPublica investigation into algorithmic bias.

### Dataset Structure

```mermaid
graph LR
    subgraph "COMPAS Data Schema"
        EntityID["entity_id"]
        Score["score<br/>Risk Score 0-1"]
        LabelValue["label_value<br/>Recidivism 0/1"]
        Race["race<br/>African-American, Caucasian, etc"]
        Sex["sex<br/>Male/Female"] 
        AgeCat["age_cat<br/>Age Categories"]
    end
    
    subgraph "Analysis Focus"
        RiskPrediction["Risk Score Distribution"]
        RecidivismOutcome["Actual Recidivism"]
        BiasAssessment["Racial Bias Analysis"]
    end
    
    Score --> RiskPrediction
    LabelValue --> RecidivismOutcome
    Race --> BiasAssessment
    Sex --> BiasAssessment
    AgeCat --> BiasAssessment
```

**Sources:** [docs/source/examples/compas_demo.ipynb:166](), [docs/source/examples/compas_demo.ipynb:93-157]()

### Key Characteristics

- **Binary Prediction**: COMPAS scores converted to 0 (low risk) vs 1 (medium/high risk)
- **Protected Attributes**: Race, sex, age categories available for bias analysis
- **Ground Truth**: Two-year recidivism outcomes for accuracy assessment
- **Sample Size**: 7,214 records from Broward County, FL

The dataset is accessed directly via CSV loading:

```python
import pandas as pd
df = pd.read_csv("path/to/compas_for_aequitas.csv")
```

**Sources:** [docs/source/examples/compas_demo.ipynb:166](), [docs/source/examples/compas_demo.ipynb:191-193]()

## Dataset Download and Storage

### Automatic Download System

```mermaid
graph TB
    subgraph "Download Process"
        CheckLocal["Check Local Path"]
        DownloadNeeded{"Download Needed?"}
        GitHubRepo["GitHub Repository<br/>dssg/aequitas/datasets"]
        LocalStorage["Local Storage<br/>~/.aequitas/datasets"]
        LoadData["Load into DataFrame"]
    end
    
    CheckLocal --> DownloadNeeded
    DownloadNeeded -->|Yes| GitHubRepo
    DownloadNeeded -->|No| LoadData
    GitHubRepo --> LocalStorage
    LocalStorage --> LoadData
```

Both `FolkTables` and `BankAccountFraud` automatically download from the aequitas GitHub repository when data is not found locally.

**Default URLs:**
- FolkTables: `https://raw.githubusercontent.com/dssg/aequitas/master/datasets/FolkTables/`
- BankAccountFraud: `https://raw.githubusercontent.com/dssg/aequitas/master/datasets/BankAccountFraud/`

**Sources:** [src/aequitas/flow/datasets/folktables.py:89-91](), [src/aequitas/flow/datasets/baf.py:37-39](), [src/aequitas/flow/datasets/folktables.py:281-293](), [src/aequitas/flow/datasets/baf.py:209-221]()

### File Format Support

| Format | Extension | FolkTables | BankAccountFraud | Generic |
|--------|-----------|------------|------------------|---------|
| Parquet | `.parquet` | ✓ (default) | ✓ (default) | ✓ |
| CSV | `.csv` | ✓ | ✓ | ✓ |

**Sources:** [src/aequitas/flow/datasets/folktables.py:222-236](), [src/aequitas/flow/datasets/baf.py:164-167]()

## Column Categorization and Types

### FolkTables Column Types

| Column Type | Examples | Processing |
|-------------|----------|------------|
| Categorical | `COW`, `MAR`, `OCCP`, `RAC1P` | `.astype("category")` |
| Boolean | `SEX`, `DIS`, `NATIVITY` | Convert 2→0, cast to bool/category |
| Numeric | `AGEP`, `SCHL`, `WKHP` | No special processing |

**Sources:** [src/aequitas/flow/datasets/folktables.py:32-63](), [src/aequitas/flow/datasets/folktables.py:238-250]()

### BankAccountFraud Column Types

| Column Type | Examples | Purpose |
|-------------|----------|---------|
| Categorical | `payment_type`, `employment_status`, `housing_status` | Demographic features |
| Label | `fraud_bool` | Binary fraud indicator |
| Sensitive | `customer_age_bin` | Protected attribute |
| Temporal | `month` | Time-based splitting |

**Sources:** [src/aequitas/flow/datasets/baf.py:14-20](), [src/aequitas/flow/datasets/baf.py:168-175]()

## Split Strategies

### Predefined vs Random Splits

```mermaid
graph LR
    subgraph "Split Types"
        Predefined["Predefined<br/>Fixed train/val/test"]
        Random["Random<br/>Proportional sampling"]
        Temporal["Temporal<br/>Month-based"]
        Column["Column-based<br/>Attribute values"]
    end
    
    subgraph "Use Cases"
        Reproducible["Reproducible Research"]
        TimeAware["Time-aware Evaluation"] 
        CustomLogic["Custom Split Logic"]
        Balanced["Balanced Sampling"]
    end
    
    Predefined --> Reproducible
    Random --> Balanced
    Temporal --> TimeAware
    Column --> CustomLogic
```

**Sources:** [src/aequitas/flow/datasets/folktables.py:82-84](), [src/aequitas/flow/datasets/baf.py:26]()

### Validation Logic

All dataset classes implement split validation to ensure:
- Required keys (`train`, `validation`, `test`) are present
- Proportions sum to ≤ 1.0 for random splits  
- No overlapping values for categorical splits
- Valid month ranges for temporal splits

**Sources:** [src/aequitas/flow/datasets/folktables.py:185-208](), [src/aequitas/flow/datasets/baf.py:126-152]()

---

# Page: Data Requirements and Custom Datasets

# Data Requirements and Custom Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aequitas/flow/__init__.py](src/aequitas/flow/__init__.py)
- [src/aequitas/flow/datasets/generic.py](src/aequitas/flow/datasets/generic.py)
- [src/aequitas/flow/experiment/default.py](src/aequitas/flow/experiment/default.py)
- [src/aequitas/flow/experiment/experiment.py](src/aequitas/flow/experiment/experiment.py)
- [src/aequitas/flow/optimization/__init__.py](src/aequitas/flow/optimization/__init__.py)
- [src/aequitas_cli/configs_csv_example.yaml](src/aequitas_cli/configs_csv_example.yaml)
- [src/aequitas_cli/configs_database_example.yaml](src/aequitas_cli/configs_database_example.yaml)
- [src/aequitas_cli/utils/io.py](src/aequitas_cli/utils/io.py)

</details>



This page explains the data format requirements for aequitas and how to work with custom datasets. Aequitas supports multiple data input methods including CSV files, database connections, and programmatic dataset objects. For information about built-in datasets like COMPAS and FolkTables, see [Built-in Datasets](#5.1). For visualization of bias analysis results, see [Visualization and Reporting](#6).

## Data Input Pathways

Aequitas provides three primary methods for inputting data, each with specific column requirements and configuration options:

```mermaid
flowchart TD
    subgraph "Data Sources"
        CSV["CSV Files"]
        DB[("Database\n(PostgreSQL)")]
        DataFrame["pandas.DataFrame"]
    end
    
    subgraph "Input Methods"
        CLITool["aequitas-report CLI\nsrc/aequitas_cli/"]
        WebApp["Web Application\nFlask Interface"]
        GenericDataset["GenericDataset\nsrc/aequitas/flow/datasets/generic.py"]
    end
    
    subgraph "Processing Functions"
        get_csv_data["get_csv_data()\nsrc/aequitas_cli/utils/io.py:33-45"]
        get_db_data["get_db_data()\nsrc/aequitas_cli/utils/io.py:17-30"]
        load_data["GenericDataset.load_data()\nsrc/aequitas/flow/datasets/generic.py:152-176"]
    end
    
    subgraph "Core Requirements"
        RequiredCols["Required Columns:\n• score\n• label_value\n• attribute columns"]
    end
    
    CSV --> CLITool
    CSV --> WebApp
    DB --> CLITool
    DataFrame --> GenericDataset
    
    CLITool --> get_csv_data
    CLITool --> get_db_data
    GenericDataset --> load_data
    
    get_csv_data --> RequiredCols
    get_db_data --> RequiredCols
    load_data --> RequiredCols
```

Sources: [src/aequitas_cli/utils/io.py:17-45](), [src/aequitas/flow/datasets/generic.py:152-176](), [src/aequitas_cli/configs_csv_example.yaml:1-18](), [src/aequitas_cli/configs_database_example.yaml:19-35]()

## Required Column Specifications

All aequitas data inputs must contain specific columns with precise naming conventions:

| Column Type | Column Name | Description | Data Type | Example Values |
|-------------|-------------|-------------|-----------|----------------|
| **Score** | `score` | Model prediction scores or probabilities | float | 0.1, 0.85, 0.923 |
| **Label** | `label_value` | Ground truth binary labels | int | 0, 1 |
| **Attributes** | user-defined | Protected attributes for bias analysis | varies | "Male", "Female", "<0.30", ">=0.30" |

```mermaid
graph LR
    subgraph "Column Mapping to Code Entities"
        score["score column"] --> preprocess_input_df["preprocess_input_df()\nvalidation"]
        label_value["label_value column"] --> Group_get_crosstabs["Group.get_crosstabs()\nconfusion matrices"]
        attributes["attribute_* columns"] --> Bias_calculation["Bias.get_disparity_*\ndisparity calculation"]
    end
    
    subgraph "Configuration Sources"
        yaml_config["YAML configs\nsrc/aequitas_cli/configs_*.yaml"]
        generic_args["GenericDataset args\nlabel_column, sensitive_column"]
    end
    
    yaml_config --> score
    yaml_config --> label_value
    yaml_config --> attributes
    
    generic_args --> score
    generic_args --> label_value
    generic_args --> attributes
```

Sources: [src/aequitas_cli/configs_database_example.yaml:29-30](), [src/aequitas/flow/datasets/generic.py:22-24](), [src/aequitas_cli/configs_csv_example.yaml:1-18]()

## CSV Data Format

For CSV input via the CLI tool, use the `get_csv_data` function which loads data with `pandas.read_csv`:

### Basic CSV Structure
```csv
score,label_value,race,gender,age_group
0.85,1,White,Male,25-34
0.23,0,Black,Female,35-44
0.67,1,Hispanic,Male,18-24
```

### CSV Processing Configuration
The CLI tool uses YAML configuration files to specify how CSV data should be processed:

```yaml
# Score thresholds for binary classification
score_thresholds:
    rank_abs: [150, 300]
    rank_pct: [0.01, 0.02, 0.05, 0.10]

# Reference group selection method
ref_groups_method: "predefined"

# Predefined reference groups
ref_groups:
  "race": "White"
  "gender": "Male"

# Fairness evaluation parameters
fairness_threshold: 0.8
fairness_measures: ["FPR Parity", "FNR Parity"]
```

Sources: [src/aequitas_cli/utils/io.py:33-45](), [src/aequitas_cli/configs_csv_example.yaml:1-18]()

## Database Connections

For database input, aequitas supports PostgreSQL connections via SQLAlchemy with the `ohio.ext.pandas` extension for efficient data transfer:

### Database Configuration
Database connections are configured in YAML files with credentials and SQL queries:

```yaml
db:
    db_credentials:
        host: your_host
        database: your_db
        user: your_user
        password: your_pass
        port: 5432
    
    # Query must return score, label_value, and attribute columns
    input_query: "select id, score, label_value, attribute_1, attribute_2 from results.predictions left join ..."
    
    # Optional output configuration
    output_schema: test_results
    output_table: aequitas_group
```

### Database Query Requirements
The `input_query` must return a table with the required column structure as enforced by the `get_db_data` function:

```mermaid
sequenceDiagram
    participant Config as "YAML Config"
    participant Engine as "SQLAlchemy Engine"
    participant DB as "PostgreSQL Database"
    participant DataFrame as "pandas.DataFrame"
    
    Config->>Engine: get_engine(configs)
    Engine->>DB: input_query execution
    DB->>DataFrame: pd.DataFrame.pg_copy_from()
    
    Note over DataFrame: Must contain:<br/>score, label_value,<br/>attribute columns
```

Sources: [src/aequitas_cli/utils/io.py:17-30](), [src/aequitas_cli/utils/io.py:104-125](), [src/aequitas_cli/configs_database_example.yaml:19-35]()

## Custom Datasets with GenericDataset

For Fair ML experiments and programmatic access, use the `GenericDataset` class which provides flexible data handling with train/validation/test splits:

### GenericDataset Initialization
```python
from aequitas.flow.datasets.generic import GenericDataset

# From pandas DataFrame
dataset = GenericDataset(
    label_column="target",           # Maps to label_value
    sensitive_column="protected_attr", # Maps to bias analysis attribute
    df=your_dataframe,
    categorical_columns=["category1", "category2"]
)

# From file path
dataset = GenericDataset(
    label_column="target",
    sensitive_column="protected_attr",
    dataset_path="path/to/data.csv"
)
```

### Data Splitting Configuration
The `GenericDataset` class supports multiple splitting strategies:

```mermaid
graph TD
    subgraph "Split Types"
        random_split["split_type='random'\nProportional splits"]
        column_split["split_type='column'\nValue-based splits"]
    end
    
    subgraph "Split Configuration"
        split_values["split_values dict\ntrain: 0.7\nvalidation: 0.15\ntest: 0.15"]
        split_column["split_column\nColumn name for splits"]
    end
    
    subgraph "Validation Methods"
        validate_splits["_validate_splits()\nsrc/aequitas/flow/datasets/generic.py:114-150"]
        create_splits["create_splits()\nsrc/aequitas/flow/datasets/generic.py:178-203"]
    end
    
    random_split --> split_values
    column_split --> split_column
    
    split_values --> validate_splits
    split_column --> validate_splits
    
    validate_splits --> create_splits
```

### File Format Support
The `GenericDataset` class supports multiple file formats through the `extension` parameter:

- **Parquet**: `extension="parquet"` (default) - uses `pd.read_parquet`
- **CSV**: `extension="csv"` - uses `pd.read_csv`

Sources: [src/aequitas/flow/datasets/generic.py:19-35](), [src/aequitas/flow/datasets/generic.py:114-150](), [src/aequitas/flow/datasets/generic.py:178-203]()

## Data Loading and Validation Pipeline

The data loading process varies by input method but follows consistent validation patterns:

```mermaid
flowchart TD
    subgraph "Data Loading Methods"
        load_csv["CSV Loading\nget_csv_data()"]
        load_db["Database Loading\nget_db_data()"]
        load_generic["GenericDataset Loading\nload_data()"]
    end
    
    subgraph "Validation Steps"
        path_validation["Path/URL Validation\nurl() or Path.exists()"]
        column_validation["Column Validation\nRequired columns present"]
        split_validation["Split Validation\n_validate_splits()"]
        data_types["Data Type Validation\nscore: float\nlabel_value: int"]
    end
    
    subgraph "Error Handling"
        IOError["IOError\nFile not found"]
        SQLAlchemyError["SQLAlchemyError\nDatabase connection"]
        ValueError["ValueError\nInvalid configuration"]
    end
    
    load_csv --> column_validation
    load_db --> column_validation
    load_generic --> path_validation
    
    path_validation --> split_validation
    column_validation --> data_types
    split_validation --> data_types
    
    load_csv --> IOError
    load_db --> SQLAlchemyError
    load_generic --> ValueError
```

### Validation Rules

1. **Path Validation**: Files must exist or be valid URLs [src/aequitas/flow/datasets/generic.py:82-102]()
2. **Split Validation**: Split proportions must sum to ≤ 1.0 for random splits [src/aequitas/flow/datasets/generic.py:126-134]()
3. **Column Validation**: Split columns must exist in dataset [src/aequitas/flow/datasets/generic.py:144-150]()
4. **Database Validation**: Queries must return required columns [src/aequitas_cli/configs_database_example.yaml:29-30]()

Sources: [src/aequitas_cli/utils/io.py:33-45](), [src/aequitas_cli/utils/io.py:17-30](), [src/aequitas/flow/datasets/generic.py:82-102](), [src/aequitas/flow/datasets/generic.py:114-150]()

## Integration with Experiment Framework

Custom datasets integrate with the Fair ML experiment system through the `Experiment.read_dataset` method:

```mermaid
graph LR
    subgraph "Experiment Integration"
        config_dataset["Dataset Config\nYAML or dict"]
        read_dataset["Experiment.read_dataset()\nsrc/aequitas/flow/experiment/experiment.py:121-134"]
        dataset_object["Dataset Object\nGenericDataset instance"]
    end
    
    subgraph "Data Splits"
        train_split["train: {X, y, s}"]
        val_split["validation: {X, y, s}"]
        test_split["test: {X, y, s}"]
    end
    
    config_dataset --> read_dataset
    read_dataset --> dataset_object
    
    dataset_object --> train_split
    dataset_object --> val_split
    dataset_object --> test_split
```

The experiment framework expects datasets to provide X (features), y (labels), and s (sensitive attributes) for each split, which maps to the column requirements outlined above.

Sources: [src/aequitas/flow/experiment/experiment.py:121-134](), [src/aequitas/flow/experiment/experiment.py:147-163](), [src/aequitas/flow/experiment/default.py:64-79]()

---

# Page: Visualization and Reporting

# Visualization and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples/compas_demo.ipynb](docs/source/examples/compas_demo.ipynb)
- [src/aequitas/plot/bubble_concatenation_chart.py](src/aequitas/plot/bubble_concatenation_chart.py)
- [src/aequitas/plot/bubble_disparity_chart.py](src/aequitas/plot/bubble_disparity_chart.py)
- [src/aequitas/plot/bubble_metric_chart.py](src/aequitas/plot/bubble_metric_chart.py)
- [src/aequitas/plot/commons/legend.py](src/aequitas/plot/commons/legend.py)
- [src/aequitas/plot/commons/scales.py](src/aequitas/plot/commons/scales.py)
- [src/aequitas/plot/commons/style/classes.py](src/aequitas/plot/commons/style/classes.py)
- [src/aequitas/plot/commons/style/sizes.py](src/aequitas/plot/commons/style/sizes.py)
- [src/aequitas/plot/commons/style/text.py](src/aequitas/plot/commons/style/text.py)
- [src/aequitas/plot/summary_chart.py](src/aequitas/plot/summary_chart.py)
- [src/aequitas/plot/xy_metrics_chart.py](src/aequitas/plot/xy_metrics_chart.py)
- [src/aequitas/plotting.py](src/aequitas/plotting.py)
- [src/aequitas/squarify_flipped.py](src/aequitas/squarify_flipped.py)
- [viz_testing_notebook.ipynb](viz_testing_notebook.ipynb)

</details>



This document covers aequitas' visualization and reporting capabilities, which transform bias analysis results into interactive charts and comprehensive reports. The visualization system provides multiple chart types for exploring fairness metrics, disparities, and group comparisons through both matplotlib-based legacy plotting and modern Altair-based interactive visualizations.

For information about the core bias detection pipeline that generates the data visualized here, see [Core Bias Detection System](#2). For details about data requirements and input formats, see [Data and Datasets](#5).

## Architecture Overview

The visualization system operates as the output layer of aequitas' bias detection pipeline, consuming results from the Group→Bias→Fairness analysis chain and producing interactive charts and reports.

```mermaid
graph TB
    subgraph "Core Analysis Pipeline"
        GroupAnalysis["Group Analysis<br/>get_crosstabs()"]
        BiasAnalysis["Bias Analysis<br/>get_disparity_*()"]
        FairnessAnalysis["Fairness Analysis<br/>get_fairness()"]
    end
    
    subgraph "Visualization Layer"
        PlotClass["Plot Class<br/>plotting.py"]
        AltairCharts["Altair Charts<br/>plot/"]
        LegacyPlots["Legacy Matplotlib<br/>plotting.py methods"]
    end
    
    subgraph "Chart Types"
        SummaryChart["Summary Chart<br/>summary_chart.py"]
        BubbleCharts["Bubble Charts<br/>bubble_*_chart.py"]
        TreeMaps["TreeMaps<br/>squarify_flipped.py"]
        ScatterPlots["XY Scatter<br/>xy_metrics_chart.py"]
    end
    
    subgraph "Output Formats"
        InteractiveHTML["Interactive HTML"]
        StaticImages["Static Images"]
        Reports["Bias Reports"]
    end
    
    GroupAnalysis --> BiasAnalysis
    BiasAnalysis --> FairnessAnalysis
    
    FairnessAnalysis --> PlotClass
    BiasAnalysis --> PlotClass
    GroupAnalysis --> PlotClass
    
    PlotClass --> AltairCharts
    PlotClass --> LegacyPlots
    
    AltairCharts --> SummaryChart
    AltairCharts --> BubbleCharts
    AltairCharts --> ScatterPlots
    LegacyPlots --> TreeMaps
    
    SummaryChart --> InteractiveHTML
    BubbleCharts --> InteractiveHTML
    TreeMaps --> StaticImages
    ScatterPlots --> InteractiveHTML
    
    PlotClass --> Reports
```

**Sources:** [src/aequitas/plotting.py:91-148](), [src/aequitas/plot/summary_chart.py:1-28](), [docs/source/examples/compas_demo.ipynb:50-60]()

## Core Plotting Components

The visualization system centers around the `Plot` class, which provides both legacy matplotlib-based plotting and integration with the modern Altair-based chart system.

### Plot Class Architecture

```mermaid
graph TB
    subgraph "Plot Class Structure"
        PlotInit["Plot.__init__()<br/>default_absolute_metrics<br/>default_disparities"]
        
        subgraph "Legacy Matplotlib Methods"
            PlotGroupMetric["plot_group_metric()"]
            PlotFairnessGroup["plot_fairness_group()"]
            PlotDisparity["plot_disparity()"]
            MultiModelMethods["multimodel_plot_*()"]
        end
        
        subgraph "Helper Methods"
            AssembleRefGroups["assemble_ref_groups()"]
            LocateRefIndices["_locate_ref_group_indices()"]
            GenerateAxes["generate_axes()"]
            IterateSubplots["iterate_subplots()"]
        end
        
        subgraph "Styling Utilities"
            ColorMapping["_metric_parity_mapping"]
            SignificanceMapping["_significance_disparity_mapping"]
            BrightnessUtils["_check_brightness()<br/>_brightness_threshold()"]
            ColormapUtils["_truncate_colormap()"]
        end
    end
    
    PlotInit --> PlotGroupMetric
    PlotInit --> PlotFairnessGroup
    PlotInit --> PlotDisparity
    PlotInit --> MultiModelMethods
    
    AssembleRefGroups --> PlotGroupMetric
    LocateRefIndices --> PlotDisparity
    GenerateAxes --> MultiModelMethods
    IterateSubplots --> MultiModelMethods
    
    ColorMapping --> PlotFairnessGroup
    SignificanceMapping --> PlotDisparity
    BrightnessUtils --> PlotDisparity
    ColormapUtils --> PlotDisparity
```

**Sources:** [src/aequitas/plotting.py:90-148](), [src/aequitas/plotting.py:277-305](), [src/aequitas/plotting.py:140-148]()

### Default Metrics and Configuration

The `Plot` class defines standard metric sets for consistent visualization:

| Metric Set | Metrics | Purpose |
|------------|---------|---------|
| `default_absolute_metrics` | `('pprev', 'ppr', 'fdr', 'for', 'fpr', 'fnr')` | Group-level absolute values |
| `default_disparities` | `('pprev_disparity', 'ppr_disparity', 'fdr_disparity', 'for_disparity', 'fpr_disparity', 'fnr_disparity')` | Relative disparity measurements |

**Sources:** [src/aequitas/plotting.py:97-101]()

## Chart Types and Implementations

The visualization system provides multiple chart types, each optimized for different aspects of bias analysis.

### Altair-Based Interactive Charts

```mermaid
graph TB
    subgraph "Modern Altair Charts"
        SummaryChartComp["Summary Chart<br/>summary_chart.py"]
        BubbleDisparity["Bubble Disparity Chart<br/>bubble_disparity_chart.py"]
        BubbleMetric["Bubble Metric Chart<br/>bubble_metric_chart.py"]
        BubbleConcat["Concatenated Bubbles<br/>bubble_concatenation_chart.py"]
        XYMetrics["XY Metrics Chart<br/>xy_metrics_chart.py"]
    end
    
    subgraph "Common Infrastructure"
        Helpers["commons/helpers.py<br/>no_axis(), transform_ratio()"]
        Scales["commons/scales.py<br/>get_color_scale(), get_shape_scale()"]
        Legend["commons/legend.py<br/>draw_legend()"]
        Tooltips["commons/tooltips.py<br/>get_tooltip_text_*()"]
        Styling["commons/style/<br/>classes.py, sizes.py, text.py"]
    end
    
    subgraph "Public API Functions"
        PlotSummary["plot.summary()"]
        PlotDisparity["plot.disparity()"]
        PlotAbsolute["plot.absolute()"]
        PlotScatter["plot.scatter()"]
        PlotDisparityAbsolute["plot.disparity_absolute()"]
    end
    
    SummaryChartComp --> PlotSummary
    BubbleDisparity --> PlotDisparity
    BubbleMetric --> PlotAbsolute
    XYMetrics --> PlotScatter
    BubbleConcat --> PlotDisparityAbsolute
    
    Helpers --> SummaryChartComp
    Helpers --> BubbleDisparity
    Helpers --> BubbleMetric
    Helpers --> XYMetrics
    
    Scales --> BubbleDisparity
    Scales --> BubbleMetric
    Scales --> XYMetrics
    
    Legend --> BubbleConcat
    Legend --> BubbleDisparity
    
    Tooltips --> SummaryChartComp
    Tooltips --> BubbleDisparity
    Tooltips --> BubbleMetric
    
    Styling --> SummaryChartComp
    Styling --> BubbleDisparity
    Styling --> BubbleMetric
    Styling --> XYMetrics
```

**Sources:** [src/aequitas/plot/summary_chart.py:1-28](), [src/aequitas/plot/bubble_disparity_chart.py:1-32](), [src/aequitas/plot/commons/helpers.py:1-10]()

### Chart Type Specifications

| Chart Type | File | Purpose | Key Features |
|------------|------|---------|--------------|
| Summary Chart | `summary_chart.py` | Multi-attribute overview | Parity results, population bars, group circles |
| Bubble Disparity | `bubble_disparity_chart.py` | Disparity visualization | Scaled disparities, threshold bands, reference rules |
| Bubble Metric | `bubble_metric_chart.py` | Absolute metric values | Metric ranges, threshold visualization |
| XY Scatter | `xy_metrics_chart.py` | Two-metric comparison | Correlation analysis, threshold regions |
| Concatenated | `bubble_concatenation_chart.py` | Side-by-side comparison | Combined disparity and absolute views |

**Sources:** [src/aequitas/plot/summary_chart.py:34-78](), [src/aequitas/plot/bubble_disparity_chart.py:40-80](), [src/aequitas/plot/xy_metrics_chart.py:25-41]()

### Legacy Matplotlib TreeMaps

The system includes specialized treemap functionality for multi-model comparisons using a modified squarify algorithm:

```mermaid
graph LR
    subgraph "TreeMap Implementation"
        SquarifyFlipped["squarify_flipped.py"]
        NormalizeSizes["normalize_sizes()"]
        SquarifyAlgo["squarify() algorithm"]
        LayoutFunctions["layoutrow(), layoutcol()"]
        PlotRects["squarify_plot_rects()"]
    end
    
    subgraph "Plot Integration"
        MultiModelPlot["multimodel_plot_disparity()"]
        PlotDisparity["plot_disparity()"]
        TreemapCalls["plot_disparity() calls"]
    end
    
    NormalizeSizes --> SquarifyAlgo
    LayoutFunctions --> SquarifyAlgo
    SquarifyAlgo --> PlotRects
    
    MultiModelPlot --> TreemapCalls
    PlotDisparity --> TreemapCalls
    TreemapCalls --> SquarifyFlipped
```

**Sources:** [src/aequitas/squarify_flipped.py:17-32](), [src/aequitas/squarify_flipped.py:184-220](), [src/aequitas/plotting.py:506-541]()

## Styling and Configuration System

The visualization system uses a hierarchical styling configuration that enables consistent appearance across all chart types.

### Style Architecture

```mermaid
graph TB
    subgraph "Style Configuration"
        StyleClasses["style/classes.py<br/>Title, Bubble, Axis, Legend"]
        StyleColors["style/color.py<br/>Color palettes, themes"]
        StyleText["style/text.py<br/>FONT, font sizes, weights"]
        StyleSizes["style/sizes.py<br/>Chart dimensions, padding"]
    end
    
    subgraph "Style Classes"
        Bubble["Bubble<br/>opacity, color_faded, center_size"]
        Title["Title<br/>font_size, font_weight, font_color"]
        Axis["Axis<br/>title_color, label_font_size, grid_color"]
        Legend["Legend<br/>margin, font_color, symbol_size"]
        ThresholdRule["Threshold_Rule<br/>stroke, opacity, stroke_width"]
        ParityResult["Parity_Result<br/>font_size, color_palette"]
    end
    
    StyleClasses --> Bubble
    StyleClasses --> Title
    StyleClasses --> Axis
    StyleClasses --> Legend
    StyleClasses --> ThresholdRule
    StyleClasses --> ParityResult
    
    StyleColors --> ParityResult
    StyleText --> Title
    StyleSizes --> Bubble
```

**Sources:** [src/aequitas/plot/commons/style/classes.py:1-118](), [src/aequitas/plot/commons/style/text.py:1-11](), [src/aequitas/plot/commons/style/sizes.py:1-52]()

### Color and Theme System

The styling system defines consistent color schemes and accessibility modes:

| Style Element | Configuration | Location |
|---------------|---------------|----------|
| Font | `FONT = "Roboto, Arial, sans-serif"` | `style/text.py` |
| Color Palettes | `CATEGORICAL_COLOR_PALETTE`, `PARITY_RESULT_PALETTE` | `style/color.py` |
| Accessibility | `accessibility_mode` parameter | Chart functions |
| Threshold Colors | `Threshold_Rule.stroke_accessible` | `style/classes.py` |

**Sources:** [src/aequitas/plot/commons/style/text.py:1-11](), [src/aequitas/plot/commons/style/classes.py:53-89]()

## Report Generation

The system supports comprehensive bias report generation through integration with the core analysis pipeline:

### Report Integration Flow

```mermaid
graph TB
    subgraph "Report Generation Pipeline"
        AnalysisResults["Group/Bias/Fairness Tables"]
        PlotGeneration["Plot Generation<br/>Various chart types"]
        ReportAssembly["Report Assembly<br/>Markdown/HTML/PDF"]
    end
    
    subgraph "Report Components"
        ExecutiveSummary["Executive Summary"]
        MetricTables["Metric Tables"]
        VisualizationCharts["Interactive Charts"]
        StatisticalTests["Statistical Significance"]
        Recommendations["Fairness Recommendations"]
    end
    
    subgraph "Output Formats"
        MarkdownReport["Markdown (.md)"]
        HTMLReport["HTML (.html)"]
        PDFReport["PDF (.pdf)"]
        InteractiveNotebook["Jupyter Notebook"]
    end
    
    AnalysisResults --> PlotGeneration
    PlotGeneration --> ReportAssembly
    
    ReportAssembly --> ExecutiveSummary
    ReportAssembly --> MetricTables
    ReportAssembly --> VisualizationCharts
    ReportAssembly --> StatisticalTests
    ReportAssembly --> Recommendations
    
    ExecutiveSummary --> MarkdownReport
    MetricTables --> HTMLReport
    VisualizationCharts --> PDFReport
    StatisticalTests --> InteractiveNotebook
```

**Sources:** [docs/source/examples/compas_demo.ipynb:1-60](), [viz_testing_notebook.ipynb:145-230]()

### Example Usage Patterns

The visualization system integrates seamlessly with the analysis workflow:

```python
# Core analysis pipeline
g = Group()
xtab, _ = g.get_crosstabs(df, attr_cols=["race", "sex", "age_cat"])

b = Bias()
disparity_df = b.get_disparity_predefined_groups(
    xtab, 
    original_df=df,
    ref_groups_dict={"race": "Caucasian", "sex": "Male"}
)

# Visualization generation
plot.summary(disparity_df, attributes_list=["race", "sex"], metrics_list=["fpr", "fdr"])
plot.disparity(disparity_df, ["fpr", "fdr"], "race")
plot.absolute(disparity_df, ["fpr", "fdr"], "race")
```

**Sources:** [viz_testing_notebook.ipynb:77-183](), [docs/source/examples/compas_demo.ipynb:50-55]()

---

# Page: Plot Types and Visualization

# Plot Types and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples/compas_demo.ipynb](docs/source/examples/compas_demo.ipynb)
- [src/aequitas/plot/bubble_concatenation_chart.py](src/aequitas/plot/bubble_concatenation_chart.py)
- [src/aequitas/plot/bubble_disparity_chart.py](src/aequitas/plot/bubble_disparity_chart.py)
- [src/aequitas/plot/bubble_metric_chart.py](src/aequitas/plot/bubble_metric_chart.py)
- [src/aequitas/plot/commons/legend.py](src/aequitas/plot/commons/legend.py)
- [src/aequitas/plot/commons/scales.py](src/aequitas/plot/commons/scales.py)
- [src/aequitas/plot/commons/style/classes.py](src/aequitas/plot/commons/style/classes.py)
- [src/aequitas/plot/commons/style/sizes.py](src/aequitas/plot/commons/style/sizes.py)
- [src/aequitas/plot/commons/style/text.py](src/aequitas/plot/commons/style/text.py)
- [src/aequitas/plot/summary_chart.py](src/aequitas/plot/summary_chart.py)
- [src/aequitas/plot/xy_metrics_chart.py](src/aequitas/plot/xy_metrics_chart.py)
- [src/aequitas/plotting.py](src/aequitas/plotting.py)
- [src/aequitas/squarify_flipped.py](src/aequitas/squarify_flipped.py)
- [viz_testing_notebook.ipynb](viz_testing_notebook.ipynb)

</details>



This page covers aequitas' comprehensive visualization capabilities for displaying bias audit results. The toolkit provides multiple chart types and two distinct plotting systems to help users understand fairness metrics, disparities, and group-level performance across different population segments.

For information about generating bias reports that combine multiple visualizations, see [Bias Report Generation](#6.2). For details about the underlying bias calculations that feed these visualizations, see [Bias and Disparity Calculation](#2.2).

## Overview of Plotting Architecture

Aequitas provides two complementary visualization systems that transform bias analysis results into interactive and static charts:

```mermaid
graph TB
    subgraph "Data Pipeline"
        GroupData["Group Analysis Results<br/>(from Group.get_crosstabs)"]
        BiasData["Bias Analysis Results<br/>(from Bias.get_disparity)"]
        FairnessData["Fairness Results<br/>(from Fairness.get_fairness)"]
    end
    
    subgraph "Visualization Systems"
        MatplotlibSystem["Matplotlib System<br/>(src/aequitas/plotting.py)"]
        AltairSystem["Altair System<br/>(src/aequitas/plot/)"]
    end
    
    subgraph "Matplotlib Chart Types"
        PlotGroupMetric["plot_group_metric()"]
        PlotFairnessGroup["plot_fairness_group()"]
        PlotDisparityTreemap["plot_disparity_treemap()"]
        MultimodelPlots["multimodel_plot_*()"]
    end
    
    subgraph "Altair Chart Types" 
        SummaryChart["plot_summary_chart()"]
        DisparityBubble["plot_disparity_bubble_chart()"]
        MetricBubble["plot_metric_bubble_chart()"]
        ScatterChart["plot_xy_metrics_chart()"]
        ConcatenatedChart["plot_concatenated_bubble_charts()"]
    end
    
    GroupData --> MatplotlibSystem
    BiasData --> MatplotlibSystem
    FairnessData --> MatplotlibSystem
    
    BiasData --> AltairSystem
    FairnessData --> AltairSystem
    
    MatplotlibSystem --> PlotGroupMetric
    MatplotlibSystem --> PlotFairnessGroup
    MatplotlibSystem --> PlotDisparityTreemap
    MatplotlibSystem --> MultimodelPlots
    
    AltairSystem --> SummaryChart
    AltairSystem --> DisparityBubble
    AltairSystem --> MetricBubble
    AltairSystem --> ScatterChart
    AltairSystem --> ConcatenatedChart
```

**Sources:** [src/aequitas/plotting.py:91-147](), [src/aequitas/plot/summary_chart.py:1-28](), [src/aequitas/plot/bubble_disparity_chart.py:1-32]()

## Matplotlib-Based Plotting System

The legacy plotting system uses matplotlib and provides comprehensive functionality through the `Plot` class. This system excels at creating publication-ready static visualizations and supports multi-model comparisons.

### Plot Class Interface

```mermaid
graph TB
    subgraph "Plot Class Methods"
        PlotClass["Plot(key_metrics, key_disparities)"]
        
        GroupMethods["Group Metric Methods"]
        DisparityMethods["Disparity Visualization Methods"]
        FairnessMethods["Fairness Assessment Methods"]
        MultiModelMethods["Multi-Model Comparison Methods"]
    end
    
    subgraph "Group Metrics"
        plot_group_metric["plot_group_metric(group_table, group_metric)"]
        multimodel_plot_group_metric["multimodel_plot_group_metric()"]
    end
    
    subgraph "Disparity Visualization"
        plot_disparity_treemap["plot_disparity_treemap(disparity_table)"]
        multimodel_plot_disparity["multimodel_plot_disparity()"]
    end
    
    subgraph "Fairness Assessment"
        plot_fairness_group["plot_fairness_group(fairness_table)"]
        multimodel_plot_fairness_group["multimodel_plot_fairness_group()"]
    end
    
    PlotClass --> GroupMethods
    PlotClass --> DisparityMethods
    PlotClass --> FairnessMethods
    PlotClass --> MultiModelMethods
    
    GroupMethods --> plot_group_metric
    GroupMethods --> multimodel_plot_group_metric
    
    DisparityMethods --> plot_disparity_treemap
    DisparityMethods --> multimodel_plot_disparity
    
    FairnessMethods --> plot_fairness_group
    FairnessMethods --> multimodel_plot_fairness_group
```

**Sources:** [src/aequitas/plotting.py:91-147](), [src/aequitas/plotting.py:309-398](), [src/aequitas/plotting.py:506-575]()

### Treemap Visualizations

The matplotlib system includes sophisticated treemap functionality for displaying bias disparities, implemented using a customized squarify algorithm:

| Component | File | Purpose |
|-----------|------|---------|
| `squarify_flipped` | [src/aequitas/squarify_flipped.py]() | Treemap layout algorithm adapted for bias visualization |
| `plot_disparity_treemap` | [src/aequitas/plotting.py:576-695]() | Creates treemap charts showing disparities as colored rectangles |
| `multimodel_plot_disparity` | [src/aequitas/plotting.py:506-575]() | Compares multiple models using treemap layouts |

**Sources:** [src/aequitas/plotting.py:576-695](), [src/aequitas/squarify_flipped.py:1-364]()

## Altair-Based Interactive Plotting System

The modern plotting system uses Altair to create interactive, web-ready visualizations with sophisticated styling and interactivity. This system is organized around specific chart types with shared components.

### Chart Type Architecture

```mermaid
graph TB
    subgraph "Altair Chart Modules"
        SummaryModule["summary_chart.py"]
        DisparityBubbleModule["bubble_disparity_chart.py"] 
        MetricBubbleModule["bubble_metric_chart.py"]
        ConcatenationModule["bubble_concatenation_chart.py"]
        XYModule["xy_metrics_chart.py"]
    end
    
    subgraph "Shared Components"
        StyleClasses["style/classes.py<br/>Bubble, Title, Axis, etc."]
        StyleSizes["style/sizes.py<br/>Chart dimensions"]
        StyleText["style/text.py<br/>Font specifications"]
        Helpers["helpers.py<br/>Utility functions"]
        Scales["scales.py<br/>Color and size mappings"]
        Legend["legend.py<br/>Interactive legends"]
        Tooltips["tooltips.py<br/>Tooltip formatting"]
    end
    
    subgraph "Chart Functions"
        plot_summary_chart["plot_summary_chart()"]
        plot_disparity_bubble_chart["plot_disparity_bubble_chart()"]
        plot_metric_bubble_chart["plot_metric_bubble_chart()"]
        plot_concatenated_bubble_charts["plot_concatenated_bubble_charts()"]
        plot_xy_metrics_chart["plot_xy_metrics_chart()"]
    end
    
    SummaryModule --> plot_summary_chart
    DisparityBubbleModule --> plot_disparity_bubble_chart
    MetricBubbleModule --> plot_metric_bubble_chart
    ConcatenationModule --> plot_concatenated_bubble_charts
    XYModule --> plot_xy_metrics_chart
    
    StyleClasses --> SummaryModule
    StyleClasses --> DisparityBubbleModule
    StyleClasses --> MetricBubbleModule
    
    Scales --> DisparityBubbleModule
    Scales --> MetricBubbleModule
    Legend --> ConcatenationModule
    Tooltips --> DisparityBubbleModule
```

**Sources:** [src/aequitas/plot/summary_chart.py:1-28](), [src/aequitas/plot/commons/style/classes.py:1-118](), [src/aequitas/plot/commons/scales.py:1-79]()

## Chart Types and Use Cases

### Summary Charts

Summary charts provide a high-level overview of fairness across multiple attributes and metrics simultaneously. They display parity test results as a grid with interactive group circles.

```mermaid
graph LR
    BiasData["Bias Analysis Results"]
    SummaryFunction["__draw_parity_result_text()"]
    GroupCircles["__draw_group_circles()"]
    PopulationBar["__draw_population_bar()"]
    
    subgraph "Summary Chart Components"
        ParityGrid["Parity Test Grid<br/>(Pass/Fail/Reference)"]
        CircleViz["Group Circle Visualization<br/>(Position by disparity)"]
        PopViz["Population Bar<br/>(Aggregate by parity result)"]
    end
    
    BiasData --> SummaryFunction
    BiasData --> GroupCircles  
    BiasData --> PopulationBar
    
    SummaryFunction --> ParityGrid
    GroupCircles --> CircleViz
    PopulationBar --> PopViz
```

**Sources:** [src/aequitas/plot/summary_chart.py:187-226](), [src/aequitas/plot/summary_chart.py:265-309](), [src/aequitas/plot/summary_chart.py:229-262]()

### Disparity Bubble Charts

Disparity bubble charts visualize relative disparities between groups and a reference group, showing how many times larger or smaller each group's metric values are.

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Bubble Position | [src/aequitas/plot/bubble_disparity_chart.py:439-513]() | X-axis represents disparity magnitude |
| Bubble Size | [src/aequitas/plot/commons/scales.py:70-78]() | Represents group size in population |
| Color Coding | [src/aequitas/plot/commons/scales.py:14-35]() | Distinguishes between groups |
| Threshold Visualization | [src/aequitas/plot/bubble_disparity_chart.py:395-436]() | Shows fairness threshold boundaries |

**Sources:** [src/aequitas/plot/bubble_disparity_chart.py:40-79](), [src/aequitas/plot/bubble_disparity_chart.py:245-264]()

### Metric Bubble Charts

Metric bubble charts display absolute values of bias metrics on a 0-1 scale, allowing direct comparison of metric values across groups.

**Sources:** [src/aequitas/plot/bubble_metric_chart.py:37-53](), [src/aequitas/plot/bubble_metric_chart.py:334-413]()

### Concatenated Charts

Concatenated charts combine disparity and absolute metric visualizations side-by-side for comprehensive analysis.

**Sources:** [src/aequitas/plot/bubble_concatenation_chart.py:56-190](), [src/aequitas/plot/bubble_concatenation_chart.py:21-30]()

### XY Scatter Plots

Scatter plots enable comparison of two metrics simultaneously, useful for understanding metric relationships and trade-offs.

**Sources:** [src/aequitas/plot/xy_metrics_chart.py:25-40](), [src/aequitas/plot/xy_metrics_chart.py:246-287]()

## Styling and Configuration System

The Altair plotting system uses a comprehensive styling framework that ensures consistent visual presentation across all chart types:

```mermaid
graph TB
    subgraph "Style Configuration"
        TextStyles["text.py<br/>FONT, FONT_SIZE_*"]
        ColorStyles["color.py<br/>Color palettes"]
        SizeStyles["sizes.py<br/>Chart dimensions"]
        ClassStyles["classes.py<br/>Visual element styles"]
    end
    
    subgraph "Style Classes"
        Bubble["Bubble<br/>(opacity, cursor, sizing)"]
        Title["Title<br/>(font_size, font_weight)"]
        Annotation["Annotation<br/>(font_color, line_spacing)"]
        Axis["Axis<br/>(grid_color, label_font_size)"]
        Legend["Legend<br/>(symbol_size, margins)"]
    end
    
    subgraph "Chart Size Classes"
        SummaryChart["Summary_Chart<br/>(line_height, column_width)"]
        DisparityChart["Disparity_Chart<br/>(min_width, padding)"]
        MetricChart["Metric_Chart<br/>(line_height, padding)"]
        XYChart["XY_Chart<br/>(full_side, min_side)"]
    end
    
    ClassStyles --> Bubble
    ClassStyles --> Title
    ClassStyles --> Annotation
    ClassStyles --> Axis
    ClassStyles --> Legend
    
    SizeStyles --> SummaryChart
    SizeStyles --> DisparityChart
    SizeStyles --> MetricChart
    SizeStyles --> XYChart
```

**Sources:** [src/aequitas/plot/commons/style/classes.py:1-118](), [src/aequitas/plot/commons/style/sizes.py:1-52](), [src/aequitas/plot/commons/style/text.py:1-11]()

## Data Flow and Integration

The plotting systems integrate seamlessly with aequitas' bias analysis pipeline by consuming standardized data structures:

| Input Type | Expected Columns | Used By | Purpose |
|------------|------------------|---------|---------|
| Group Tables | `group_size`, `pprev`, `ppr`, `fdr`, `for`, `fpr`, `fnr` | Both systems | Base metrics for visualization |
| Disparity Tables | `*_disparity`, `*_ref_group_value` | Both systems | Relative disparities between groups |
| Fairness Tables | `*_Parity` columns | Both systems | Pass/fail fairness determinations |

The systems handle data validation, missing value warnings, and automatic reference group detection to ensure robust visualization generation.

**Sources:** [src/aequitas/plotting.py:20-87](), [src/aequitas/plot/commons/validators.py](), [src/aequitas/plot/commons/helpers.py]()

---

# Page: Bias Report Generation

# Bias Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/30_seconds_aequitas.ipynb](docs/source/30_seconds_aequitas.ipynb)
- [src/aequitas_cli/aequitas_audit.py](src/aequitas_cli/aequitas_audit.py)
- [src/aequitas_cli/utils/configs_loader.py](src/aequitas_cli/utils/configs_loader.py)
- [src/aequitas_cli/utils/report.py](src/aequitas_cli/utils/report.py)
- [src/aequitas_webapp/static/images/webapp_input.png](src/aequitas_webapp/static/images/webapp_input.png)
- [src/aequitas_webapp/templates/example.html](src/aequitas_webapp/templates/example.html)
- [src/aequitas_webapp/templates/example2.html](src/aequitas_webapp/templates/example2.html)
- [src/aequitas_webapp/views.py](src/aequitas_webapp/views.py)

</details>



This page documents how aequitas generates comprehensive bias audit reports from fairness analysis results. It covers the report generation pipeline, output formats, and the structure of bias reports produced by the system.

For information about the underlying bias detection calculations, see [Core Bias Detection System](#2). For details about visualization components, see [Plot Types and Visualization](#6.1).

## Report Generation Overview

Bias reports are the primary output mechanism for communicating fairness audit results to stakeholders. The system transforms numerical bias metrics into structured, interpretable documents that include executive summaries, detailed breakdowns by fairness measures and protected attributes, and contextual explanations.

The report generation process occurs after the core [Group → Bias → Fairness pipeline](#2) completes, taking the computed fairness evaluations and converting them into human-readable formats.

## Report Generation Pipeline

```mermaid
flowchart TD
    subgraph "Input Data"
        gvdf["group_value_df<br/>(Fairness Results)"]
        configs["Configs<br/>(Audit Parameters)"]
        fairness_measures["fairness_measures_depend<br/>(Metric Mappings)"]
        overall_fairness["overall_fairness<br/>(Summary Results)"]
    end
    
    subgraph "Report Generation Functions"
        audit_report_markdown["audit_report_markdown()<br/>Main orchestrator"]
        audit_description["audit_description()<br/>Audit metadata table"]
        audit_summary["audit_summary()<br/>Pass/fail summary table"]
        
        subgraph "Details Sections"
            get_false_text["get_false_text()<br/>Fairness measure details"]
            get_parity_group_report["get_parity_group_report()<br/>Attribute-level tables"]
            get_disparities_group_report["get_disparities_group_report()<br/>Disparity values"]
            get_group_group_report["get_group_group_report()<br/>Base metric values"]
        end
    end
    
    subgraph "Output Processing"
        markdown_content["Markdown Content<br/>Raw report text"]
        html_conversion["HTML Conversion<br/>Web display"]
        file_output["File Output<br/>PDF/HTML files"]
    end
    
    gvdf --> audit_report_markdown
    configs --> audit_report_markdown
    fairness_measures --> audit_report_markdown
    overall_fairness --> audit_report_markdown
    
    audit_report_markdown --> audit_description
    audit_report_markdown --> audit_summary
    audit_report_markdown --> get_false_text
    audit_report_markdown --> get_parity_group_report
    audit_report_markdown --> get_disparities_group_report
    audit_report_markdown --> get_group_group_report
    
    audit_description --> markdown_content
    audit_summary --> markdown_content
    get_false_text --> markdown_content
    get_parity_group_report --> markdown_content
    get_disparities_group_report --> markdown_content
    get_group_group_report --> markdown_content
    
    markdown_content --> html_conversion
    markdown_content --> file_output
```

**Report Generation Data Flow**

Sources: [src/aequitas_cli/utils/report.py:644-742](), [src/aequitas_cli/aequitas_audit.py:173-175]()

## Core Report Generation Function

The main entry point for report generation is `audit_report_markdown()`, which orchestrates the creation of all report sections:

```mermaid
flowchart TD
    subgraph "audit_report_markdown Function Flow"
        start["audit_report_markdown(configs, group_value_df, fairness_measures_depend, overall_fairness)"]
        
        header["Generate Report Header<br/>'# The Bias Report'"]
        description["audit_description()<br/>Audit metadata and parameters"]
        navigation["Generate Navigation Links<br/>Table of contents"]
        
        summary_section["audit_summary()<br/>Pass/fail results table"]
        
        subgraph "Fairness Measures Details"
            statistical_parity["Statistical Parity Section<br/>Equal representation analysis"]
            impact_parity["Impact Parity Section<br/>Proportional representation"]
            fpr_parity["FPR Parity Section<br/>False positive rate analysis"]
            fdr_parity["FDR Parity Section<br/>False discovery rate analysis"]
            fnr_parity["FNR Parity Section<br/>False negative rate analysis"]
            for_parity["FOR Parity Section<br/>False omission rate analysis"]
        end
        
        attribute_details["Attribute-level Tables<br/>Per-group breakdowns"]
        
        concat["Concatenate All Sections<br/>Final markdown string"]
    end
    
    start --> header
    header --> description
    description --> navigation
    navigation --> summary_section
    summary_section --> statistical_parity
    statistical_parity --> impact_parity
    impact_parity --> fpr_parity
    fpr_parity --> fdr_parity
    fdr_parity --> fnr_parity
    fnr_parity --> for_parity
    for_parity --> attribute_details
    attribute_details --> concat
```

**Main Report Generation Function Structure**

Sources: [src/aequitas_cli/utils/report.py:644-742]()

## Report Structure and Components

Bias reports follow a standardized structure with multiple interconnected sections:

| Section | Function | Purpose | Content Type |
|---------|----------|---------|--------------|
| **Report Header** | Manual string | Brand/title identification | Fixed text |
| **Audit Description** | `audit_description()` | Audit metadata and parameters | Configuration table |
| **Navigation** | Manual links | Report structure overview | Markdown links |
| **Summary** | `audit_summary()` | High-level pass/fail results | Status table |
| **Fairness Measures Details** | `get_false_text()` | Per-measure explanations | Analysis tables |
| **Attribute Breakdowns** | `get_parity_group_report()` | Group-level pass/fail | Comparison tables |
| **Disparity Values** | `get_disparities_group_report()` | Numerical bias metrics | Metric tables |
| **Base Metrics** | `get_group_group_report()` | Raw group statistics | Data tables |

### Audit Description Section

The audit description provides context about the analysis parameters:

```mermaid
flowchart LR
    subgraph "audit_description Function"
        inputs["Input Parameters:<br/>• configs.ref_groups_method<br/>• configs.fairness_threshold<br/>• configs.fair_measures_requested<br/>• group_value_df metadata"]
        
        processing["Generate Description Table:<br/>• Audit Date<br/>• Data Audited (row count)<br/>• Attributes Audited<br/>• Audit Goals<br/>• Reference Groups<br/>• Fairness Threshold"]
        
        output["Formatted Table<br/>Using tabulate library"]
    end
    
    inputs --> processing
    processing --> output
```

**Audit Description Table Generation**

Sources: [src/aequitas_cli/utils/report.py:583-642]()

### Summary Section Generation

The summary section provides a quick overview of audit results:

```mermaid
flowchart TD
    subgraph "audit_summary Function Logic"
        input_data["group_value_df<br/>(Fairness results per group)"]
        
        measure_check["For each fairness measure<br/>in configs.fair_measures_requested"]
        
        failure_check["Check for groups with<br/>measure == False"]
        
        passed["No failures found<br/>Status: 'Passed'<br/>Color: Green"]
        failed["Failures found<br/>Status: 'Failed'<br/>Color: Red"]
        
        table_gen["Generate results table<br/>with details links"]
        
        return_data["Return: (summary_table, measures_results_dict)"]
    end
    
    input_data --> measure_check
    measure_check --> failure_check
    failure_check --> passed
    failure_check --> failed
    passed --> table_gen
    failed --> table_gen
    table_gen --> return_data
```

**Summary Section Logic Flow**

Sources: [src/aequitas_cli/utils/report.py:533-581]()

## Fairness Measure Detail Generation

Each fairness measure gets a detailed section explaining what it measures and which groups failed:

```mermaid
flowchart TD
    subgraph "get_false_text Function"
        input_params["Parameters:<br/>• group_value_df<br/>• fairness_metric (e.g., 'Statistical Parity')<br/>• fairness_measures_depend"]
        
        filter_failures["Filter groups where<br/>fairness_metric == 'False'"]
        
        group_processing["For each failed group:<br/>• Extract disparity value<br/>• Extract reference group<br/>• Generate tooltip text<br/>• Format with disparity multiplier"]
        
        color_coding["Apply color coding:<br/>• Red for failures<br/>• Green for passes<br/>• Format with custom spans"]
        
        final_text["Concatenate into formatted<br/>explanatory text with tooltips"]
    end
    
    input_params --> filter_failures
    filter_failures --> group_processing
    group_processing --> color_coding
    color_coding --> final_text
```

**Fairness Measure Detail Text Generation**

Sources: [src/aequitas_cli/utils/report.py:374-427]()

## Integration with Web Application

The web application integrates report generation into the user workflow:

```mermaid
flowchart TD
    subgraph "Web Application Report Flow"
        upload["File Upload<br/>upload_file() route"]
        audit_process["audit() function call<br/>Returns (group_value_df, report)"]
        
        temp_storage["Write report to<br/>temporary file"]
        redirect["Redirect to report<br/>display route"]
        
        report_display["report() route<br/>Renders report.html template"]
        markup_conversion["Convert markdown to<br/>HTML using Markup()"]
        template_render["Render in web template<br/>with navigation"]
    end
    
    upload --> audit_process
    audit_process --> temp_storage
    temp_storage --> redirect
    redirect --> report_display
    report_display --> markup_conversion
    markup_conversion --> template_render
```

**Web Application Report Integration**

Sources: [src/aequitas_webapp/views.py:166-198]()

## Output Format Processing

Reports are generated as markdown and converted to various output formats:

### Markdown Processing Features

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Table Generation** | `tabulate()` library | Structured data display |
| **Color Coding** | Custom span tags (`##green##`, `##red##`) | Visual status indication |
| **Tooltips** | Custom markup (`##tooltip-start-title##`) | Contextual information |
| **Navigation Links** | Markdown anchor links | Report section jumping |
| **Line Breaks** | Custom markers (`##br##`) | Formatting control |

### Web Display Conversion

The web application converts markdown reports to HTML for browser display:

```python
# From views.py report() route
with open(report_path) as fd:
    report = fd.read()

return render_template(
    'report.html',
    content=Markup(report),  # Converts markdown to HTML
    go_back=url_for('audit_file', dirname=dirname, name=name),
)
```

Sources: [src/aequitas_webapp/views.py:191-198]()

## Report Content Examples

### Audit Description Table

The audit description section provides essential context:

```
| Column | Value |
|--------|-------|
| **Audit Date:** | 04 Jun 2018 |
| **Data Audited:** | 7214 rows |
| **Attributes Audited:** | race |
| **Audit Goal(s):** | False Positive Rate Parity, False Discovery Rate Parity, False Negative Rate Parity |
| **Reference Groups:** | Custom group - Caucasian selected as reference |
| **Fairness Threshold:** | 80%. Groups within 80%-125% of reference group pass |
```

### Summary Results Table

The summary section shows high-level pass/fail status:

```
| Fairness Measure | Status | Details |
|------------------|--------|---------|
| False Positive Rate Parity | **Failed** | [Details](#fpr-parity-section) |
| False Discovery Rate Parity | **Failed** | [Details](#fdr-parity-section) |
| False Negative Rate Parity | **Failed** | [Details](#fnr-parity-section) |
```

Sources: [src/aequitas_webapp/templates/example2.html:132-153]()

## Error Handling and Edge Cases

The report generation system handles several edge cases:

| Scenario | Handling | Implementation |
|----------|----------|----------------|
| **No Failed Groups** | Show "Passed" status with green formatting | [src/aequitas_cli/utils/report.py:418-419]() |
| **Missing Fairness Measures** | Skip sections for unavailable measures | [src/aequitas_cli/utils/report.py:668-688]() |
| **Empty Group Data** | Display "Undefined" status | [src/aequitas_cli/utils/report.py:486-487]() |
| **Reference Group Selection** | Handle different reference group methods | [src/aequitas_cli/utils/report.py:599-625]() |

The bias report generation system provides a comprehensive framework for translating complex fairness analysis results into accessible, actionable reports for stakeholders and decision-makers.

Sources: [src/aequitas_cli/utils/report.py:1-742](), [src/aequitas_webapp/views.py:166-198](), [src/aequitas_cli/aequitas_audit.py:173-175]()

---

# Page: Configuration and Advanced Usage

# Configuration and Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_sources/config.ipynb.txt](docs/_sources/config.ipynb.txt)
- [docs/config.html](docs/config.html)
- [docs/searchindex.js](docs/searchindex.js)
- [docs/source/config.ipynb](docs/source/config.ipynb)
- [src/aequitas_cli/configs_csv_example.yaml](src/aequitas_cli/configs_csv_example.yaml)
- [src/aequitas_cli/configs_database_example.yaml](src/aequitas_cli/configs_database_example.yaml)
- [src/aequitas_cli/utils/io.py](src/aequitas_cli/utils/io.py)

</details>



This document covers the comprehensive configuration system in aequitas, including YAML configuration files, database connectivity, advanced I/O options, and customization parameters. For basic usage patterns, see [Quick Start Guide](#1.2). For information about the core bias detection algorithms that these configurations control, see [Core Bias Detection System](#2).

## Configuration System Overview

Aequitas uses YAML configuration files to control all aspects of bias analysis, from data input/output to fairness evaluation parameters. The configuration system supports both CSV file-based workflows and direct database connectivity.

### Configuration File Structure

```mermaid
graph TB
    YAMLConfig["YAML Configuration File"]
    
    subgraph "Core Analysis Parameters"
        ScoreThresholds["score_thresholds<br/>rank_abs, rank_pct"]
        RefGroups["ref_groups_method<br/>majority, min_metric, predefined"]
        FairnessConfig["fairness_threshold<br/>fairness_measures"]
        AttrCols["attr_cols<br/>attribute columns"]
    end
    
    subgraph "Data Sources"
        CSVInput["CSV File Input<br/>via --input flag"]
        DBConfig["db.db_credentials<br/>host, database, user, password"]
        DBQuery["db.input_query<br/>SQL query"]
    end
    
    subgraph "Output Configuration"
        OutputSchema["db.output_schema"]
        OutputTable["db.output_table"]
        ProjectDesc["project_description<br/>title, goal"]
    end
    
    subgraph "Code Integration"
        GetEngine["get_engine()"]
        GetDbData["get_db_data()"]
        GetCsvData["get_csv_data()"]
        PushToDb["push_todb()"]
    end
    
    YAMLConfig --> ScoreThresholds
    YAMLConfig --> RefGroups
    YAMLConfig --> FairnessConfig
    YAMLConfig --> AttrCols
    YAMLConfig --> CSVInput
    YAMLConfig --> DBConfig
    YAMLConfig --> DBQuery
    YAMLConfig --> OutputSchema
    YAMLConfig --> OutputTable
    YAMLConfig --> ProjectDesc
    
    DBConfig --> GetEngine
    DBQuery --> GetDbData
    CSVInput --> GetCsvData
    OutputSchema --> PushToDb
    OutputTable --> PushToDb
```

Sources: [src/aequitas_cli/configs_database_example.yaml:1-35](), [src/aequitas_cli/configs_csv_example.yaml:1-18](), [src/aequitas_cli/utils/io.py:104-125]()

## Reference Group Configuration

Reference groups define the baseline for fairness comparisons. The `ref_groups_method` parameter controls how reference groups are selected.

| Method | Description | Configuration |
|--------|-------------|---------------|
| `majority` | Uses the largest group as reference | `ref_groups_method: "majority"` |
| `min_metric` | Uses group with minimum metric value as reference | `ref_groups_method: "min_metric"` |
| `predefined` | Uses manually specified groups as reference | `ref_groups_method: "predefined"` + `ref_groups` section |

### Predefined Reference Groups

When using `predefined` method, specify reference groups in the `ref_groups` section:

```yaml
ref_groups_method: "predefined"
ref_groups:
  "attribute_1": "<0.30"
  "gender": "male"
  "age_cat": "35-50"
```

Sources: [src/aequitas_cli/configs_database_example.yaml:6-12](), [src/aequitas_cli/configs_csv_example.yaml:6-12]()

## Score Threshold Configuration

Score thresholds determine how continuous scores are converted to binary classifications for fairness analysis.

### Threshold Types

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `rank_abs` | List of integers | Top N individuals classified as positive | `[150, 300]` |
| `rank_pct` | List of floats | Top N% classified as positive | `[0.01, 0.02, 0.05, 0.10]` |

```yaml
score_thresholds:
    rank_abs: [200]
    rank_pct: [0.01, 0.02, 0.05, 0.10]
```

**Note**: `rank_pct` values must be floats between 0 and 1.

Sources: [src/aequitas_cli/configs_database_example.yaml:1-5](), [src/aequitas_cli/configs_csv_example.yaml:1-5]()

## Fairness Measures and Thresholds

### Supported Fairness Measures

Aequitas supports six fairness measures that can be specified in the `fairness_measures` list:

- `"Statistical Parity"`
- `"Impact Parity"`
- `"FPR Parity"` (False Positive Rate)
- `"FDR Parity"` (False Discovery Rate)
- `"FNR Parity"` (False Negative Rate)
- `"FOR Parity"` (False Omission Rate)

### Fairness Threshold

The `fairness_threshold` parameter sets the minimum ratio for determining fairness. Values below this threshold are deemed unfair.

```yaml
fairness_threshold: 0.7
fairness_measures: ["Statistical Parity", "FOR Parity"]
```

Sources: [src/aequitas_cli/configs_database_example.yaml:13-17](), [src/aequitas_cli/configs_csv_example.yaml:13-17]()

## Database Connectivity

Aequitas supports direct database connections as an alternative to CSV file input, enabling integration with data pipelines and large-scale analysis workflows.

### Database Connection Flow

```mermaid
flowchart LR
    subgraph "Configuration"
        DBCreds["db_credentials<br/>host, database, user<br/>password, port"]
        InputQuery["input_query<br/>SQL SELECT statement"]
        OutputConfig["output_schema<br/>output_table"]
    end
    
    subgraph "Connection Process"
        GetEngine["get_engine(configs)"]
        CreateEngine["create_engine()<br/>PostgreSQL connection"]
        GetDbData["get_db_data(engine, query)"]
        PgCopyFrom["pd.DataFrame.pg_copy_from()"]
    end
    
    subgraph "Output Process"
        PushToDb["push_todb()"]
        PgCopyTo["pg_copy_to()<br/>schema.table"]
        SetIndex["set_index(['model_id', 'attribute_name'])"]
    end
    
    DBCreds --> GetEngine
    GetEngine --> CreateEngine
    InputQuery --> GetDbData
    CreateEngine --> GetDbData
    GetDbData --> PgCopyFrom
    
    OutputConfig --> PushToDb
    PushToDb --> SetIndex
    SetIndex --> PgCopyTo
```

Sources: [src/aequitas_cli/utils/io.py:17-30](), [src/aequitas_cli/utils/io.py:48-64](), [src/aequitas_cli/utils/io.py:104-125]()

### Database Configuration

```yaml
db:
    db_credentials:
        host: your_host
        database: your_db
        user: your_user
        password: your_pass
        port: 5432
    
    input_query: "select id, score, label_value, attribute_1, attribute_2 from results.predictions left join ..."
    
    output_schema: test_results
    output_table: aequitas_group
```

### Database Requirements

The `input_query` must return a table with required columns:
- `score`: Model prediction scores
- `label_value`: Ground truth labels  
- Attribute columns for bias analysis (e.g., `attribute_1`, `attribute_2`)

**Important**: Database functionality is not compatible with CSV input mode.

Sources: [src/aequitas_cli/configs_database_example.yaml:19-35]()

## Advanced I/O Configuration

### Output Generation Methods

Aequitas provides multiple output formats through specialized functions in the I/O utilities:

| Function | Purpose | Output Format |
|----------|---------|---------------|
| `push_tocsv()` | Save results to CSV | `{input_name}_aequitas_{timestamp}.csv` |
| `push_todb()` | Save to database table | PostgreSQL table with schema |
| `push_topdf()` | Generate PDF report | `{input_name}_aequitas_{timestamp}.pdf` |

### CSV Output Configuration

```mermaid
graph LR
    InputFile["input_file"]
    OutputDf["output_df"]
    
    subgraph "CSV Output Process"
        DateStr["datetime.now().strftime('%Y%m%d-%H%M%S')"]
        PathSplit["path.split(input_file)"]
        OutPath["ipath + input_name + '_aequitas_' + datestr + '.csv'"]
        ToCsv["to_csv(outpath, encoding='utf-8')"]
    end
    
    InputFile --> PathSplit
    PathSplit --> OutPath
    DateStr --> OutPath
    OutputDf --> ToCsv
    OutPath --> ToCsv
```

Sources: [src/aequitas_cli/utils/io.py:66-85]()

### PDF Report Generation

The `push_topdf()` function generates PDF bias reports using the `xhtml2pdf` library:

```mermaid
graph LR
    InputFile["input_file"]
    Report["report (HTML)"]
    
    subgraph "PDF Generation"
        DateStr["datetime timestamp"]
        OutPath["PDF file path"]
        OpenFile["open(outpath, 'w+b')"]
        PisaCreate["pisa.CreatePDF(report, dest)"]
    end
    
    InputFile --> OutPath
    DateStr --> OutPath
    Report --> PisaCreate
    OutPath --> OpenFile
    OpenFile --> PisaCreate
```

Sources: [src/aequitas_cli/utils/io.py:87-101]()

## Attribute Column Configuration

### Manual Attribute Selection

Override automatic attribute detection by specifying columns explicitly:

```yaml
attr_cols: ["zipcode_pct_black", "zipcode_median_income"]
```

This configuration works with the `get_attr_cols()` function in the preprocessing module to determine which columns to analyze for bias.

### Project Metadata

Include project information in generated reports:

```yaml
project_description:
    title: "Insert project title"
    goal: "Insert project goal."
```

Sources: [src/aequitas_cli/configs_database_example.yaml:19-35]()

## Configuration File Examples

### CSV-Based Analysis Configuration

```yaml
score_thresholds:
    rank_abs: [150, 300]
    rank_pct: [0.01, 0.02, 0.05, 0.10]

ref_groups_method: "predefined"
ref_groups:
  "attribute_1": "<0.30"

fairness_threshold: 0.8
fairness_measures: ["FPR Parity", "FNR Parity"]
```

### Database-Based Analysis Configuration

```yaml
score_thresholds:
    rank_abs: [200]
    rank_pct: [0.01, 0.02, 0.05, 0.10]

ref_groups_method: "majority"
fairness_threshold: 0.7
fairness_measures: ["Statistical Parity", "FOR Parity"]

db:
    db_credentials:
        host: your_host
        database: your_db
        user: your_user
        password: your_pass
        port: 5432
    
    input_query: "select id, score, label_value, attribute_1, attribute_2 from results.predictions left join ..."
    output_schema: test_results
    output_table: aequitas_group
```

Sources: [src/aequitas_cli/configs_csv_example.yaml:1-18](), [src/aequitas_cli/configs_database_example.yaml:1-35]()

---

# Page: Deployment and Infrastructure

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ebextensions/options.config](.ebextensions/options.config)
- [.elasticbeanstalk/config.yml](.elasticbeanstalk/config.yml)
- [.envrc.example](.envrc.example)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [docs/_sources/30_seconds_webapp.ipynb.txt](docs/_sources/30_seconds_webapp.ipynb.txt)
- [docs/source/30_seconds_webapp.ipynb](docs/source/30_seconds_webapp.ipynb)
- [manage.py](manage.py)
- [serve.py](serve.py)

</details>



This document covers the deployment and infrastructure components of aequitas, including containerization, cloud deployment options, local development setup, and project management tools. It focuses on production deployment strategies and the supporting infrastructure for running aequitas in different environments.

For information about configuration files and runtime settings, see [Configuration and Advanced Usage](#7). For details about the web application interface itself, see [Web Application](#3.2).

## Deployment Options Overview

Aequitas supports multiple deployment strategies to accommodate different use cases and environments:

```mermaid
graph TB
    subgraph "Development Environment"
        LocalDev["Local Development Server<br/>python -m serve"]
        ManageCLI["Management CLI<br/>manage.py"]
    end
    
    subgraph "Containerized Deployment"
        DockerBuild["Docker Build<br/>Dockerfile"]
        DockerContainer["aequitas-dev Container<br/>Port 5000"]
    end
    
    subgraph "Cloud Deployment"
        AWSElasticBeanstalk["AWS Elastic Beanstalk<br/>aequitas-pro environment"]
        EBConfig[".elasticbeanstalk/config.yml"]
        EBExtensions[".ebextensions/options.config"]
    end
    
    subgraph "Package Distribution"
        PyPIRelease["PyPI Package<br/>pip install aequitas"]
        ReleaseManagement["Release Management<br/>Versioning and Upload"]
    end
    
    LocalDev --> DockerContainer
    DockerBuild --> DockerContainer
    ManageCLI --> DockerBuild
    ManageCLI --> AWSElasticBeanstalk
    ManageCLI --> ReleaseManagement
    
    EBConfig --> AWSElasticBeanstalk
    EBExtensions --> AWSElasticBeanstalk
    
    ReleaseManagement --> PyPIRelease
```

**Sources:** [manage.py:1-203](), [serve.py:1-19](), [Dockerfile:1-7](), [.elasticbeanstalk/config.yml:1-18]()

## Local Development Setup

### Development Server

The primary method for local development uses the built-in Flask development server:

| Command | Purpose | Configuration |
|---------|---------|---------------|
| `python -m serve` | Start development server | Uses `serve.py` as entry point |
| `manage web dev` | Alternative development command | Wrapper around `python -m serve` |

The development server configuration is handled by the `serve.py` module:

```mermaid
flowchart LR
    ServeEntry["serve.py"] --> FlaskApp["aequitas_webapp.app"]
    ServeEntry --> ViewsModule["aequitas_webapp.views"]
    
    FlaskApp --> DevServer["Development Server<br/>host=os.getenv('HOST')<br/>default: 127.0.0.1:5000"]
    
    EnvVars["Environment Variables<br/>HOST=0.0.0.0"] -.-> DevServer
```

**Sources:** [serve.py:14-18](), [docs/source/30_seconds_webapp.ipynb:14]()

### Project Management CLI

The `manage.py` script provides comprehensive project management capabilities through the `Aequitas` command structure:

```mermaid
graph TB
    subgraph "Aequitas Management CLI"
        AequitasRoot["Aequitas<br/>LocalRoot"]
        
        Container["Container<br/>Docker management"]
        Web["Web<br/>Webapp management"]
        Release["Release<br/>Package management"]
    end
    
    subgraph "Container Commands"
        ContainerBuild["build<br/>Build Docker image"]
        ContainerCreate["create<br/>Create container"]
        ContainerStart["start<br/>Start container"]
        ContainerStop["stop<br/>Stop container"]
    end
    
    subgraph "Web Commands"
        WebDev["dev<br/>Development server"]
        WebEnv["env<br/>Environment management"]
    end
    
    subgraph "Release Commands"
        ReleaseBump["bump<br/>Version increment"]
        ReleaseBuild["build<br/>Build distribution"]
        ReleaseUpload["upload<br/>PyPI upload"]
    end
    
    AequitasRoot --> Container
    AequitasRoot --> Web
    AequitasRoot --> Release
    
    Container --> ContainerBuild
    Container --> ContainerCreate
    Container --> ContainerStart
    Container --> ContainerStop
    
    Web --> WebDev
    Web --> WebEnv
    
    Release --> ReleaseBump
    Release --> ReleaseBuild
    Release --> ReleaseUpload
```

**Sources:** [manage.py:25-203]()

## Docker Containerization

### Docker Configuration

The Docker setup uses a straightforward configuration optimized for the Python 3.6.6 runtime:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Base Image | `python:3.6.6` | Python runtime environment |
| Working Directory | `/aequitas` | Application root |
| Installation Method | `python setup.py install` | Package installation |
| Entry Point | `python serve.py` | Web application startup |
| Exposed Port | 5000 | HTTP service port |

### Container Management Commands

The management CLI provides Docker container lifecycle management:

```mermaid
sequenceDiagram
    participant User
    participant ManageCLI as "manage.py"
    participant Docker
    participant Container as "aequitas-dev"
    
    User->>ManageCLI: manage container build
    ManageCLI->>Docker: docker build -t aequitas
    Docker-->>ManageCLI: Image built
    
    User->>ManageCLI: manage container create
    ManageCLI->>Docker: docker create -p 5000:5000<br/>--name aequitas-dev
    Docker-->>Container: Container created
    
    User->>ManageCLI: manage container start
    ManageCLI->>Container: docker start aequitas-dev
    Container-->>User: Service available on port 5000
    
    User->>ManageCLI: manage container stop
    ManageCLI->>Container: docker stop aequitas-dev
```

**Sources:** [Dockerfile:1-7](), [manage.py:36-72]()

## AWS Elastic Beanstalk Deployment

### Environment Configuration

Aequitas is configured for deployment on AWS Elastic Beanstalk with the following settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| Application Name | `aequitas` | EB application identifier |
| Environment Name | `aequitas-pro` | Production environment |
| Platform | `Python 3.6` | Runtime platform |
| Region | `us-west-2` | AWS deployment region |
| WSGI Path | `serve.py` | Application entry point |

### Environment Settings

The EB deployment includes specific environment configurations:

```mermaid
graph LR
    subgraph "Elastic Beanstalk Configuration"
        AppEnv["Application Environment<br/>LC_ALL=en_US.UTF-8<br/>PYTHON_EGG_CACHE=/tmp/aequitas-pycache"]
        
        Command["Command Configuration<br/>Timeout=1200 seconds"]
        
        Python["Python Container<br/>WSGIPath=serve.py"]
        
        Static["Static Files<br/>/static/ → src/aequitas_webapp/static/"]
    end
    
    EBExtensions[".ebextensions/options.config"] --> AppEnv
    EBExtensions --> Command
    EBExtensions --> Python
    EBExtensions --> Static
```

**Sources:** [.ebextensions/options.config:1-11](), [.elasticbeanstalk/config.yml:1-18]()

### Deployment Management

The management CLI provides EB environment management through the `Web.Env` class:

```mermaid
graph TB
    subgraph "EB Environment Management"
        EnvCommands["Web.Env Commands"]
        
        Console["console<br/>eb console {env_name}"]
        Logs["logs<br/>eb logs {env_name}"]
        SSH["ssh<br/>eb ssh {env_name}"]
        Create["create<br/>eb create -nh -s {env_name}"]
        Deploy["deploy<br/>eb deploy -nh -l {version}"]
    end
    
    EnvCommands --> Console
    EnvCommands --> Logs
    EnvCommands --> SSH
    EnvCommands --> Create
    EnvCommands --> Deploy
    
    AWSProfile["AWS_EB_PROFILE<br/>Environment Variable"] -.-> EnvCommands
```

**Sources:** [manage.py:88-156](), [.envrc.example:9-10]()

## Package Distribution and Release Management

### Release Workflow

The release management system handles version bumping, package building, and PyPI distribution:

```mermaid
flowchart TD
    VersionBump["Release.bump<br/>bumpversion --message {message} {part}"]
    BuildDist["Release.build<br/>python setup.py sdist bdist_wheel"]
    UploadPyPI["Release.upload<br/>twine upload dist/aequitas-*"]
    
    VersionBump --> BuildDist
    BuildDist --> UploadPyPI
    
    BumpTypes["Version Parts<br/>• major<br/>• minor<br/>• patch"] --> VersionBump
    DistFiles["Distribution Files<br/>• Source distribution (sdist)<br/>• Wheel (bdist_wheel)"] --> UploadPyPI
```

### Release Commands

| Command | Function | Parameters |
|---------|----------|------------|
| `manage release bump {part}` | Increment version | `part`: major, minor, patch |
| `manage release build` | Build distributions | Creates sdist and wheel |
| `manage release upload` | Upload to PyPI | Optional version specification |

**Sources:** [manage.py:160-203]()

## Infrastructure Dependencies

### Required Tools and Services

The deployment infrastructure depends on several external tools and services:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| Docker | Containerization | Image: `aequitas`, Container: `aequitas-dev` |
| AWS CLI | Cloud deployment | Profile: configured via `AWS_EB_PROFILE` |
| Elastic Beanstalk CLI | EB management | Application: `aequitas` |
| Twine | PyPI upload | Package: `aequitas` |
| Bumpversion | Version management | Configured bump message template |

### Environment Variables

Critical environment variables for deployment:

```mermaid
graph LR
    subgraph "Development"
        HOST["HOST<br/>Development server bind address"]
    end
    
    subgraph "AWS Deployment"
        AWSProfile["AWS_EB_PROFILE<br/>AWS credentials profile"]
        LCAll["LC_ALL<br/>Locale setting"]
        PythonCache["PYTHON_EGG_CACHE<br/>Python cache directory"]
    end
    
    subgraph "Management"
        PATH["PATH<br/>Management tool access"]
    end
```

**Sources:** [serve.py:17](), [.ebextensions/options.config:3-4](), [.envrc.example:20]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples/compas_demo.ipynb](docs/source/examples/compas_demo.ipynb)
- [src/aequitas/plotting.py](src/aequitas/plotting.py)
- [src/aequitas/squarify_flipped.py](src/aequitas/squarify_flipped.py)

</details>



This page provides hands-on examples and step-by-step tutorials for using aequitas to conduct bias audits. The content demonstrates practical applications through real-world case studies and common use patterns, showing how to apply the core Group→Bias→Fairness pipeline to actual datasets.

For information about the theoretical foundations of bias metrics, see [Core Bias Detection System](#2). For detailed API reference, see [Python API](#3.1).

## Overview

The examples in this section follow a consistent three-step workflow using aequitas' core classes:

```mermaid
flowchart TD
    A["Raw Data\n(CSV/DataFrame)"] --> B["Group()\nCalculate group metrics"]
    B --> C["Bias()\nCompute disparities"]
    C --> D["Fairness()\nEvaluate fairness"]
    D --> E["Plot()\nVisualize results"]
    
    B --> F["Group metrics:\npprev, ppr, fdr, for, fpr, fnr"]
    C --> G["Disparity ratios:\nCompare groups"]
    D --> H["Parity determinations:\nPass/Fail assessments"]
    E --> I["Charts:\nBar plots, treemaps, summaries"]
```

## The COMPAS Case Study

The most comprehensive example in aequitas is the analysis of the COMPAS (Correctional Offender Management Profiling for Alternative Sanctions) dataset, which demonstrates bias detection in criminal risk assessment algorithms.

### Dataset Structure

The COMPAS dataset contains the following required columns for aequitas analysis:

| Column | Description | Example Values |
|--------|-------------|----------------|
| `entity_id` | Unique identifier | 1, 3, 4, 5, 6 |
| `score` | Prediction (0=low risk, 1=high/medium risk) | 0.0, 1.0 |
| `label_value` | Ground truth (0=no recidivism, 1=recidivism) | 0, 1 |
| `race` | Protected attribute | "African-American", "Caucasian", "Hispanic" |
| `sex` | Protected attribute | "Male", "Female" |
| `age_cat` | Protected attribute | "Less than 25", "25 - 45", "Greater than 45" |

### Complete Analysis Workflow

```python
# Step 1: Load and explore data
df = pd.read_csv("compas_for_aequitas.csv")

# Step 2: Generate group metrics
from aequitas.group import Group
g = Group()
xtab, _ = g.get_crosstabs(df)

# Step 3: Calculate bias disparities  
from aequitas.bias import Bias
b = Bias()
bdf = b.get_disparity_predefined_groups(xtab, 
    original_df=df, 
    ref_groups_dict={'race':'Caucasian', 'sex': 'Male', 'age_cat': 'Greater than 45'})

# Step 4: Determine fairness
from aequitas.fairness import Fairness
f = Fairness()
fdf = f.get_group_value_fairness(bdf)

# Step 5: Visualize results
from aequitas.plotting import Plot
p = Plot()
```

Sources: [docs/source/examples/compas_demo.ipynb:40-60](), [docs/source/examples/compas_demo.ipynb:415-425]()

## Step-by-Step Tutorial Patterns

### Pattern 1: Basic Bias Audit

```mermaid
flowchart LR
    A["DataFrame with\nscore, label_value,\nattribute columns"] --> B["Group.get_crosstabs()"]
    B --> C["Bias.get_disparity_predefined_groups()"]
    C --> D["Fairness.get_group_value_fairness()"]
    D --> E["Plot visualization methods"]
    
    B --> F["xtab: Cross-tabulation\nwith group metrics"]
    C --> G["bdf: Disparity ratios\nand reference groups"]
    D --> H["fdf: Fairness\ndeterminations"]
```

This pattern covers the most common use case where you have predictions, labels, and protected attributes.

### Pattern 2: Multi-Model Comparison

For comparing multiple models across the same bias metrics:

```python
# Assuming multiple models with different model_id values
models_to_compare = ['model_1', 'model_2', 'model_3']

# Use multimodel plotting methods
p.multimodel_plot_group_metric(group_table=xtab, 
                              group_metric='fpr', 
                              selected_models=models_to_compare)

p.multimodel_plot_fairness_disparity(fairness_table=fdf,
                                    group_metric='fpr',
                                    attribute_name='race',
                                    selected_models=models_to_compare)
```

### Pattern 3: Custom Reference Groups

```python
# Define custom reference groups for each attribute
custom_refs = {
    'race': 'Caucasian',
    'sex': 'Male', 
    'age_cat': 'Greater than 45'
}

bdf = b.get_disparity_predefined_groups(xtab, 
                                       original_df=df,
                                       ref_groups_dict=custom_refs)
```

Sources: [src/aequitas/plotting.py:309-398](), [docs/source/examples/compas_demo.ipynb:415-450]()

## Visualization Examples

### Core Plotting Classes and Methods

```mermaid
classDiagram
    class Plot {
        +default_absolute_metrics
        +default_disparities
        +plot_group_metric()
        +plot_fairness_group()
        +plot_disparity()
        +multimodel_plot_group_metric()
        +multimodel_plot_fairness_group()
        +multimodel_plot_disparity()
    }
    
    class VisualizationTypes {
        +Bar Charts: "Group metrics across attributes"
        +Treemaps: "Disparity comparisons"
        +Summary Charts: "Overall fairness status"
        +Multi-model: "Model comparison views"
    }
    
    Plot --> VisualizationTypes
```

### Available Visualization Methods

| Method | Purpose | Input Table | Output |
|--------|---------|-------------|--------|
| `plot_group_metric()` | Single metric across groups | Group table | Horizontal bar chart |
| `plot_fairness_group()` | Metric colored by parity status | Fairness table | Colored bar chart |
| `plot_disparity()` | Disparity treemap | Bias table | Treemap visualization |
| `multimodel_plot_*()` | Compare multiple models | Any table | Multi-subplot figure |

### Treemap Visualization Architecture

```mermaid
flowchart TD
    A["squarify_flipped.py"] --> B["normalize_sizes()"]
    A --> C["squarify()"]
    A --> D["squarify_plot_rects()"]
    
    B --> E["Normalize values to\ntreemap dimensions"]
    C --> F["Calculate rectangle\npositions and sizes"]
    D --> G["Render matplotlib\ntreemap with labels"]
    
    H["Plot.plot_disparity()"] --> A
    H --> I["Color mapping by\nfairness determination"]
    H --> J["Statistical significance\nasterisk annotations"]
```

Sources: [src/aequitas/plotting.py:605-641](), [src/aequitas/squarify_flipped.py:184-220](), [src/aequitas/squarify_flipped.py:259-363]()

## Common Use Case Patterns

### Data Preparation Requirements

Before using aequitas, ensure your data includes:

1. **Entity identifier**: Unique ID for each observation
2. **Prediction score**: Binary or continuous model output  
3. **Ground truth label**: Actual outcome (binary)
4. **Protected attributes**: One or more demographic/sensitive attributes

### Metric Selection Guidelines

| Metric Type | When to Use | Key Methods |
|-------------|-------------|-------------|
| **Statistical Parity** (`ppr`) | Equal positive prediction rates | Most common starting point |
| **Equalized Odds** (`fpr`, `fnr`) | Equal error rates across groups | Criminal justice applications |
| **Predictive Parity** (`precision`, `fdr`) | Equal precision across groups | Resource allocation scenarios |
| **Impact Parity** (`pprev`) | Equal base rates | Population-level fairness |

### Reference Group Selection Strategies

```python
# Strategy 1: Largest group
ref_groups = b.get_disparity_major_group(xtab, original_df=df)

# Strategy 2: Best-performing group  
ref_groups = b.get_disparity_min_metric(xtab, original_df=df)

# Strategy 3: Domain-specific choice
ref_groups = b.get_disparity_predefined_groups(xtab, 
    original_df=df, 
    ref_groups_dict={'race': 'Caucasian'})
```

### Interpretation Guidelines

Key questions the examples help answer:

1. **What biases exist?** - Compare group metrics across protected attributes
2. **How significant are disparities?** - Use disparity ratios and statistical tests
3. **Which groups are disadvantaged?** - Identify groups below parity thresholds
4. **Are models fair?** - Apply fairness criteria to make pass/fail determinations

Sources: [docs/source/examples/compas_demo.ipynb:408-425](), [docs/source/examples/compas_demo.ipynb:1-36]()

## Advanced Example Patterns

### Handling Missing Data and Edge Cases

The COMPAS example demonstrates handling:
- Missing group sizes that cause division by zero
- Groups too small for statistical significance
- Multiple protected attributes simultaneously

### Statistical Significance Integration

```python
# Enable significance testing
bdf_with_significance = b.get_disparity_predefined_groups(
    xtab, 
    original_df=df,
    ref_groups_dict=custom_refs,
    alpha=0.05,  # Significance level
    check_significance=True
)
```

### Custom Fairness Thresholds

```python
# Set custom fairness criteria
fdf = f.get_group_value_fairness(bdf, 
                                fairness_threshold=0.8,  # 80% of reference group
                                fairness_measures=['Statistical Parity', 'FPR Parity'])
```

Sources: [src/aequitas/plotting.py:510-540](), [docs/source/examples/compas_demo.ipynb:500-600]()

---

# Page: Development and Architecture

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