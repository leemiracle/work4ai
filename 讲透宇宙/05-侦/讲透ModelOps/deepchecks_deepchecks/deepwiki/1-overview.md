<!-- source: DeepWiki mcp.deepwiki.com · repo deepchecks/deepchecks · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [README.md](README.md)
- [docs/source/_static/images/general/deepchecks-ci-checks.png](docs/source/_static/images/general/deepchecks-ci-checks.png)
- [docs/source/_static/images/general/join-our-slack-community.png](docs/source/_static/images/general/join-our-slack-community.png)
- [docs/source/_static/images/general/monitoring-app-ui.gif](docs/source/_static/images/general/monitoring-app-ui.gif)
- [docs/source/_static/images/general/pipeline_when_to_validate.svg](docs/source/_static/images/general/pipeline_when_to_validate.svg)
- [docs/source/_static/images/readme/deepchecks_continuous_validation_dark.png](docs/source/_static/images/readme/deepchecks_continuous_validation_dark.png)
- [docs/source/_static/images/readme/deepchecks_continuous_validation_light.png](docs/source/_static/images/readme/deepchecks_continuous_validation_light.png)
- [docs/source/_static/images/readme/model-evaluation-suite.gif](docs/source/_static/images/readme/model-evaluation-suite.gif)

</details>



Deepchecks is a comprehensive open-source framework for validating AI and ML models throughout their lifecycle. This page provides an introduction to the Deepchecks repository, its core components, architecture, and how these pieces fit together.

For specifics about CI/CD integration, see [CI/CD and Build System](#7.1), or for details about individual modules, refer to [Tabular Module](#3), [Vision Module](#4), or [NLP Module](#5).

## Core Concepts and Components

Deepchecks is built around a validation framework that enables thorough testing of data and models. At its core are these fundamental concepts:

```mermaid
graph TD
    subgraph "Core Components"
        A["BaseCheck"] --> B["SingleDatasetCheck"]
        A --> C["TrainTestCheck"]
        A --> D["ModelOnlyCheck"]
        
        E["BaseSuite"] --> F["Collection of Checks"]
        
        B & C & D --> G["CheckResult"]
        G --> H["Conditions"]
        G --> I["Display Components"]
        
        F --> J["SuiteResult"]
        J --> K["Collection of CheckResults"]
        
        L["Context"] --> M["Datasets"]
        L --> N["Model"]
        L --> O["Task Type"]
        
        B & C & D --> L
    end
```

- **Checks**: Individual validation tests that examine specific aspects of data or models
- **Suites**: Collections of checks that can be run together as a validation unit
- **Conditions**: Rules that can be added to checks to automatically interpret results
- **Context**: Container that holds datasets and models for checks to operate on

Sources: [README.md:14-379]()

### Check Types

Deepchecks provides three main types of checks:

1. **SingleDatasetCheck**: Validates properties of a single dataset
2. **TrainTestCheck**: Compares training and testing datasets for consistency
3. **ModelOnlyCheck**: Examines model properties without requiring a dataset

Each check produces a `CheckResult` that contains the validation outcome along with visualizations and metrics.

## System Architecture

Deepchecks follows a modular architecture with specialized components for different data types:

```mermaid
graph TD
    subgraph "Deepchecks System"
        A["deepchecks.base"] --> B1["BaseCheck"]
        A --> B2["BaseSuite"]
        A --> B3["BaseContext"]
        
        C["deepchecks.tabular"] --> C1["Dataset"]
        C --> C2["Context"]
        C --> C3["TabularCheck classes"]
        C --> C4["TabularSuite classes"]
        
        D["deepchecks.vision"] --> D1["VisionData"]
        D --> D2["VisionContext"]
        D --> D3["VisionCheck classes"]
        D --> D4["VisionSuite classes"]
        
        E["deepchecks.nlp"] --> E1["TextData"]
        E --> E2["NLPContext"]
        E --> E3["NLPCheck classes"]
        E --> E4["NLPSuite classes"]
        
        F["deepchecks.utils"] --> F1["DriftDetector"]
        F --> F2["ValidationUtils"]
        F --> F3["VisualizationUtils"]
    end
```

The repository is organized around:

1. **Base Module**: Contains abstract base classes that define the validation framework
2. **Data Type Modules**: Specialized implementations for tabular, vision, and NLP data
3. **Utility Modules**: Reusable components for drift detection, metrics calculation, and visualization

Sources: [README.md:58-74]()

## Data Module Structure

Each data module (Tabular, Vision, NLP) follows a similar structure:

```mermaid
graph TD
    subgraph "Data Module Structure"
        A["Data Container"] --> A1["Features/Labels"]
        A --> A2["Metadata"]
        
        B["Context"] --> B1["Datasets Reference"]
        B --> B2["Model Reference"]
        B --> B3["Task Type"]
        
        C["Check Classes"] --> C1["Data Integrity Checks"]
        C --> C2["Model Evaluation Checks"]
        C --> C3["Train/Test Validation Checks"]
        
        D["Suite Classes"] --> D1["Predefined Collections of Checks"]
        D --> D2["Data Integrity Suite"]
        D --> D3["Model Evaluation Suite"]
        D --> D4["Full Suite"]
    end
```

Each module includes:
- A specialized data container class (Dataset, VisionData, TextData)
- Module-specific check implementations
- Predefined suites for common validation scenarios
- Context implementation for that data type

Sources: [README.md:58-74]()

## Execution Flow

When running validations in Deepchecks, the execution follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Suite
    participant Check
    participant Context
    participant Dataset
    participant Model
    
    User->>Suite: run(train_dataset, test_dataset, model)
    Suite->>Context: create(train_dataset, test_dataset, model)
    
    loop For each check in suite
        Suite->>Check: run(context)
        Check->>Context: get datasets, model
        Context->>Dataset: get features, labels
        Context->>Model: predict
        Check->>Check: compute metrics/validations
        Check-->>Suite: return CheckResult
    end
    
    Suite-->>User: return SuiteResult
    User->>SuiteResult: show()/save_as_html()
```

1. The user creates and runs a suite with their datasets and model
2. The suite creates a context that wraps the datasets and model
3. Each check in the suite is executed using the context
4. Checks produce results that are collected by the suite
5. The suite returns a comprehensive result that can be displayed or saved

Sources: [README.md:124-156]()

## Usage Scenarios

Deepchecks can be used at various stages of the ML lifecycle:

1. **Research and Development**:
   - Validate data quality and integrity
   - Detect data distribution issues
   - Evaluate model performance
   - Find underperforming segments

2. **CI/CD Integration**:
   - Automate validation in ML pipelines
   - Create quality gates for model deployment
   - Ensure consistency between training and serving

3. **Production Monitoring**:
   - Track data drift over time
   - Monitor performance degradation
   - Detect anomalies in production data

Sources: [README.md:31-79]()

## Key Features

### Drift Detection

Deepchecks provides comprehensive drift detection capabilities:

```mermaid
graph TD
    A["Drift Detection"] --> B["Univariate Methods"]
    A --> C["Multivariate Methods"]
    
    B --> D["Categorical Variables"]
    B --> E["Numerical Variables"]
    
    D --> F["Cramer's V"]
    D --> G["PSI"]
    
    E --> H["KS Test"]
    E --> I["Earth Mover's Distance"]
    
    C --> J["Domain Classifier"]
    
    N["Feature Drift Check"] --> A
    O["Label Drift Check"] --> A
    P["Prediction Drift Check"] --> A
    Q["Text Properties Drift"] --> A
    R["Image Property Drift"] --> A
```

Drift detection can identify distribution shifts between:
- Training and testing datasets
- Different time periods in production data
- Different segments of your data

Sources: [README.md:188-201]()

### Basic Usage Example

Here's a simple example of using Deepchecks:

```python
from deepchecks.tabular.suites import model_evaluation
suite = model_evaluation()
suite_result = suite.run(train_dataset=train_dataset, test_dataset=test_dataset, model=model)
suite_result.save_as_html('model_evaluation_report.html')  # or use suite_result.show() in Jupyter
```

The output will be a comprehensive report that includes performance metrics, distribution analysis, weak segments, and more.

Sources: [README.md:136-153]()

## Installation

Deepchecks can be installed via pip:

```
pip install deepchecks -U
```

For specific data types, you can install the corresponding modules:
- For NLP: `pip install "deepchecks[nlp]"`
- For Computer Vision: `pip install "deepchecks[vision]"`

You can also install with conda: `conda install -c conda-forge deepchecks`

Sources: [README.md:89-102]()

## Open Source and Community

Deepchecks is an open-source project released under AGPL 3.0 license. The community actively contributes to the development with over 40 contributors.

For more detailed information about specific modules and their functionality, please refer to the dedicated wiki pages for each component.

Sources: [README.md:261-379](), [.all-contributorsrc:8-450]()

---

