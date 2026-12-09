# Page: Overview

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [README.md](README.md)
- [deepchecks/utils/ipython.py](deepchecks/utils/ipython.py)
- [docs/source/_static/images/general/deepchecks-ci-checks.png](docs/source/_static/images/general/deepchecks-ci-checks.png)
- [docs/source/_static/images/general/join-our-slack-community.png](docs/source/_static/images/general/join-our-slack-community.png)
- [docs/source/_static/images/general/monitoring-app-ui.gif](docs/source/_static/images/general/monitoring-app-ui.gif)
- [docs/source/_static/images/general/pipeline_when_to_validate.svg](docs/source/_static/images/general/pipeline_when_to_validate.svg)
- [docs/source/_static/images/readme/deepchecks_continuous_validation_dark.png](docs/source/_static/images/readme/deepchecks_continuous_validation_dark.png)
- [docs/source/_static/images/readme/deepchecks_continuous_validation_light.png](docs/source/_static/images/readme/deepchecks_continuous_validation_light.png)
- [docs/source/_static/images/readme/model-evaluation-suite.gif](docs/source/_static/images/readme/model-evaluation-suite.gif)
- [tests/utils/test_ipython.py](tests/utils/test_ipython.py)

</details>



This page introduces the fundamental concepts that form the backbone of the Deepchecks library. Deepchecks is a validation framework for AI & ML models that enables testing, continuous integration, and monitoring of machine learning systems. This document covers the core architectural components and their relationships, explaining how they interact to provide validation capabilities.

For information about when to use Deepchecks in your workflow, see [When to Use Deepchecks](#1.2).

## Validation Framework Overview

At its core, Deepchecks is built around the concept of **Checks** and **Suites**, which operate on data and models through a **Context** object, producing **Results** that can be evaluated against **Conditions**.

### Check and Suite Framework

Checks are individual validation tests that examine specific aspects of data or models. Suites organize multiple checks into cohesive validation groups.

```mermaid
graph TD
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
```

#### Check Types

Deepchecks provides several types of checks, all inheriting from `BaseCheck`:

| Check Type | Purpose | Example |
|------------|---------|---------|
| `SingleDatasetCheck` | Validates properties of a single dataset | Feature distribution analysis |
| `TrainTestCheck` | Compares training and test datasets | Drift detection between datasets |
| `ModelOnlyCheck` | Examines model properties | Model error analysis |

Each check performs a specific validation and produces a `CheckResult` that contains the validation output, which may include metrics, visualizations, and other data.

Sources: [README.md:61-62](), [README.md:148-151]()

#### Suites

A `Suite` is a collection of checks that are executed together. It manages the execution of individual checks and combines their results into a `SuiteResult`. Deepchecks provides pre-built suites for common validation scenarios while also allowing you to create custom suites.

```mermaid
graph TD
    A["BaseSuite"] --> B["Check 1"]
    A --> C["Check 2"]
    A --> D["Check N"]
    
    B & C & D --> E["Run with Context"]
    
    E --> F["SuiteResult"]
    F --> G["CheckResult 1"]
    F --> H["CheckResult 2"] 
    F --> I["CheckResult N"]
    
    G & H & I --> J["Conditions"]
    
    J --> K["Pass/Fail Status"]
```

Sources: [README.md:142-154]()

### Context

The `Context` object serves as a container for datasets and models. It provides a unified interface through which checks can access and manipulate the data and models they need to validate. It handles task-specific operations like generating predictions and manages the relationship between datasets and models.

Each data type module (Tabular, Vision, NLP) has its specialized Context implementation that understands the specific properties and operations relevant to that data type.

### Execution Flow

The typical execution flow in Deepchecks follows this pattern:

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

This flow shows how a user typically interacts with Deepchecks, running a suite that executes checks using a context, which in turn accesses datasets and models to perform validations.

Sources: [README.md:147-152](), [deepchecks/utils/ipython.py:44-58]()

## Results and Visualization

### CheckResult and SuiteResult

The output of a check's execution is a `CheckResult` object, which contains:
- The computed metrics or validation results
- Visualizations (plots, tables)
- Value objects (like DataFrames)
- The check's pass/fail status (if conditions are applied)

The `SuiteResult` aggregates multiple `CheckResult` objects and provides methods to display or export them.

### Result Visualization

Deepchecks can visualize results in different environments:

- In Jupyter notebooks using `result.show()`
- As standalone HTML files with `result.save_as_html()`
- In a separate window with `result.show_in_window()`

The visualization system automatically detects the execution environment (notebook, terminal, headless) and adapts the display accordingly.

```mermaid
graph TD
    A["SuiteResult"] --> B["CheckResult 1"]
    A --> C["CheckResult 2"]
    A --> D["CheckResult N"]
    
    B & C & D --> E["Value"]
    B & C & D --> F["Display"]
    B & C & D --> G["Condition Results"]
    
    F --> H["Plotly Figures"]
    F --> I["Tables"]
    F --> J["Text"]
    
    K["Environment Detection"] --> L["Jupyter Notebook"]
    K --> M["Terminal"]
    K --> N["Headless"]
    
    L & M & N --> O["Appropriate Display Method"]
```

Sources: [deepchecks/utils/ipython.py:44-58](), [README.md:152-154](), [tests/utils/test_ipython.py:11-46]()

## Data Type Modules

Deepchecks provides specialized modules for different types of data, each with its own data containers, checks, and metrics.

```mermaid
graph TD
    A["Deepchecks Core"] --> B["Tabular Module"]
    A --> C["Vision Module"]
    A --> D["NLP Module"]
    
    B --> E["Dataset (Tabular)"]
    C --> F["VisionData"]
    D --> G["TextData"]
    
    E --> H["Tabular Checks"]
    F --> I["Vision Checks"]
    G --> J["NLP Checks"]
    
    H & I & J --> K["Data Integrity"]
    H & I & J --> L["Model Evaluation"]
    H & I & J --> M["Train/Test Validation"]
    
    H --> N["Feature Drift"]
    H --> O["Label Drift"]
    H --> P["Performance"]
    
    I --> Q["Object Detection"]
    I --> R["Image Properties"]
    I --> S["Classification"]
    
    J --> T["Text Properties"]
    J --> U["Embeddings"]
    J --> V["Token Analysis"]
```

### Tabular Module

The Tabular module is designed for structured, tabular data:
- Uses the `Dataset` class to represent tabular data
- Provides checks for validating tabular data integrity, model performance, and dataset comparisons
- Includes metrics for drift detection, feature importance analysis, etc.

### Vision Module

The Vision module handles image data and computer vision models:
- Uses the `VisionData` class for image datasets
- Supports object detection and classification tasks
- Includes checks for image properties, model evaluation, and dataset comparisons

### NLP Module

The NLP module works with text data and natural language processing models:
- Uses the `TextData` class for text datasets
- Supports text property extraction and embedding analysis
- Includes checks for text-specific validation tasks

Sources: [README.md:65-74]()

## Drift Detection

Drift detection is a core capability across all Deepchecks modules. It helps identify distribution shifts between datasets, which is crucial for monitoring model performance over time.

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
    
    K["Drift Checks"] --> L["Feature Drift"]
    K --> M["Label Drift"]
    K --> N["Prediction Drift"]
    K --> O["Text/Image Property Drift"]
```

The drift detection system supports both univariate methods (analyzing individual features) and multivariate methods (analyzing multiple features together). It's used in various checks across different modules to detect changes in data distributions.

Sources: [README.md:61-62](), [README.md:65-68]()

## Usage Pattern

The typical usage pattern for Deepchecks is:

1. **Create or load datasets** appropriate for your data type (tabular, vision, or NLP)
2. **Create or load a model** (optional, for model-related checks)
3. **Run a suite** on the datasets and model
4. **Analyze the results** through visualization or programmatically

```python
from deepchecks.tabular.suites import model_evaluation
suite = model_evaluation()
suite_result = suite.run(train_dataset=train_dataset, test_dataset=test_dataset, model=model)
suite_result.show()  # or suite_result.save_as_html()
```

This pattern is consistent across all data type modules, making Deepchecks easy to use in different contexts, from interactive exploration to automated CI/CD pipelines and production monitoring.

Sources: [README.md:147-152]()

## Environment Detection

Deepchecks automatically detects the execution environment to provide the appropriate display and interaction mechanisms:

- In Jupyter notebooks, it uses interactive HTML displays
- In terminal environments, it uses text-based output
- In headless environments, it can save outputs to files

This environment detection allows Deepchecks to adapt its behavior based on how it's being used, whether in interactive analysis or automated pipelines.

Sources: [deepchecks/utils/ipython.py:44-58](), [tests/utils/test_ipython.py:11-46]()

## Summary

Deepchecks provides a flexible, extensible framework for validating ML models and data. Its core concepts—Checks, Suites, Context, and Results—form a foundation that's specialized for different data types through the Tabular, Vision, and NLP modules. This architecture allows Deepchecks to support a wide range of validation tasks across the ML lifecycle, from development to production monitoring.

Sources: [README.md:30-36](), [README.md:61-74]()

---

# Page: When to Use Deepchecks

# When to Use Deepchecks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [deepchecks/nlp/utils/text_data_plot.py](deepchecks/nlp/utils/text_data_plot.py)
- [deepchecks/utils/plot.py](deepchecks/utils/plot.py)
- [docs/source/_static/images/general/deepchecks-ci-checks.png](docs/source/_static/images/general/deepchecks-ci-checks.png)
- [docs/source/_static/images/general/join-our-slack-community.png](docs/source/_static/images/general/join-our-slack-community.png)
- [docs/source/_static/images/general/monitoring-app-ui.gif](docs/source/_static/images/general/monitoring-app-ui.gif)
- [docs/source/_static/images/general/pipeline_when_to_validate.svg](docs/source/_static/images/general/pipeline_when_to_validate.svg)
- [docs/source/_static/images/readme/deepchecks_continuous_validation_dark.png](docs/source/_static/images/readme/deepchecks_continuous_validation_dark.png)
- [docs/source/_static/images/readme/deepchecks_continuous_validation_light.png](docs/source/_static/images/readme/deepchecks_continuous_validation_light.png)
- [docs/source/_static/images/readme/model-evaluation-suite.gif](docs/source/_static/images/readme/model-evaluation-suite.gif)
- [docs/source/general/concepts/when_should_you_use.rst](docs/source/general/concepts/when_should_you_use.rst)
- [docs/source/general/index.rst](docs/source/general/index.rst)
- [docs/source/general/usage/showing_results.rst](docs/source/general/usage/showing_results.rst)
- [docs/source/getting-started/welcome.rst](docs/source/getting-started/welcome.rst)
- [docs/source/nlp/index.rst](docs/source/nlp/index.rst)
- [docs/source/nlp/tutorials/quickstarts/plot_multi_label_classification.py](docs/source/nlp/tutorials/quickstarts/plot_multi_label_classification.py)
- [docs/source/nlp/tutorials/quickstarts/plot_text_classification.py](docs/source/nlp/tutorials/quickstarts/plot_text_classification.py)
- [docs/source/nlp/tutorials/quickstarts/plot_token_classification.py](docs/source/nlp/tutorials/quickstarts/plot_token_classification.py)
- [docs/source/nlp/usage_guides/text_data_object.rst](docs/source/nlp/usage_guides/text_data_object.rst)
- [docs/source/tabular/index.rst](docs/source/tabular/index.rst)
- [docs/source/vision/index.rst](docs/source/vision/index.rst)

</details>



Deepchecks is a holistic open-source solution for AI & ML validation needs, enabling you to thoroughly test your data and models throughout their lifecycle from research to production. This page explains the different scenarios where Deepchecks provides value and how to integrate it into your machine learning workflow. For information about core concepts in Deepchecks, see [Core Concepts](#1.1).

## ML Lifecycle Validation Points

Deepchecks provides comprehensive validation capabilities at critical points in your ML development process.

```mermaid
flowchart TD
    subgraph "ML Development Process"
        A["New Dataset"] --> B["Data Preparation"]
        B --> C["Train/Test Split"]
        C --> D["Model Training"]
        D --> E["Model Evaluation"]
        E --> F["Model Selection"]
        F --> G["Model Deployment"]
        G --> H["Production Monitoring"]
        H --> |"Data Drift/Issues"|B
    end
    
    subgraph "Deepchecks Components"
        DC1["Data Integrity Suite"]
        DC2["Train Test Validation Suite"]
        DC3["Model Evaluation Suite"]
        DC4["CI Integration"]
        DC5["Monitoring"]
    end
    
    A -.-> DC1
    C -.-> DC2
    E -.-> DC3
    F -.-> DC4
    H -.-> DC5
```

Sources: 
- docs/source/general/concepts/when_should_you_use.rst
- README.md

## Deepchecks Components Overview

Deepchecks consists of three main components that work together to provide continuous validation across your ML pipeline:

```mermaid
flowchart LR
    subgraph "Deepchecks Ecosystem"
        T["Deepchecks Testing"]
        C["CI & Testing Management"]
        M["Deepchecks Monitoring"]
    end
    
    subgraph "When to Use"
        W1["Development/Research Phase"]
        W2["Pre-Production Validation"]
        W3["Production Validation"]
    end
    
    T --> |"Used during"|W1
    C --> |"Used during"|W2
    M --> |"Used during"|W3
    
    subgraph "Core Components"
        CC1["Checks"]
        CC2["Suites"]
        CC3["Conditions"]
    end
    
    T --- CC1
    T --- CC2
    T --- CC3
```

Sources:
- README.md:30-74
- docs/source/getting-started/welcome.rst:73-82

## Specific Use Cases

### 1. New Dataset Validation

Use Deepchecks when you first obtain a dataset to identify potential issues before investing time in model development.

| When to Use | What to Use | What You'll Get |
|-------------|-------------|-----------------|
| You have a new dataset that you want to validate before using it for model development | `data_integrity` suite | Detection of duplicate samples, outliers, inconsistent data types, feature correlations, label issues |

Example workflow:
```python
# For tabular data
from deepchecks.tabular.suites import data_integrity
suite = data_integrity()
result = suite.run(dataset)
result.show()

# For NLP data
from deepchecks.nlp.suites import data_integrity
suite = data_integrity()
result = suite.run(text_data)
result.show()

# For vision data
from deepchecks.vision.suites import data_integrity
suite = data_integrity()
result = suite.run(vision_data)
result.show()
```

Sources:
- docs/source/general/concepts/when_should_you_use.rst:46-56
- docs/source/nlp/tutorials/quickstarts/plot_text_classification.py:130-134
- docs/source/nlp/tutorials/quickstarts/plot_multi_label_classification.py:112-116

### 2. Train-Test Split Validation

Use Deepchecks after splitting your data to ensure that your train and test sets are properly distributed and there's no data leakage.

| When to Use | What to Use | What You'll Get |
|-------------|-------------|-----------------|
| After creating train/test splits | `train_test_validation` suite | Detection of distribution drift, feature drift, label drift, potential data leakage |

Example workflow:
```python
from deepchecks.tabular.suites import train_test_validation
suite = train_test_validation()
result = suite.run(train_dataset, test_dataset)
result.show()
```

Sources:
- docs/source/general/concepts/when_should_you_use.rst:61-70
- docs/source/nlp/tutorials/quickstarts/plot_text_classification.py:187-190
- docs/source/nlp/tutorials/quickstarts/plot_multi_label_classification.py:151-157

### 3. Model Evaluation

Use Deepchecks after training a model to evaluate its performance and identify potential issues.

| When to Use | What to Use | What You'll Get |
|-------------|-------------|-----------------|
| After training a model | `model_evaluation` suite | Performance metrics, confusion matrix, model errors analysis, weak segments detection |

Example workflow:
```python
from deepchecks.tabular.suites import model_evaluation
suite = model_evaluation()
result = suite.run(train_dataset, test_dataset, model=model)
result.show()
```

Sources:
- docs/source/general/concepts/when_should_you_use.rst:74-81
- docs/source/nlp/tutorials/quickstarts/plot_text_classification.py:212-219
- docs/source/nlp/tutorials/quickstarts/plot_multi_label_classification.py:201-208

### 4. CI/CD Integration

Use Deepchecks within your CI/CD pipeline to automatically validate your models before deployment.

| When to Use | What to Use | What You'll Get |
|-------------|-------------|-----------------|
| Automating model validation in your CI/CD pipeline | Custom suites with conditions | Automatic pass/fail decisions based on your validation criteria |

Example workflow:
```python
from deepchecks.tabular.suites import full_suite
suite = full_suite()
# Add conditions to checks
for check in suite.checks:
    if hasattr(check, 'add_condition_drift_score_less_than'):
        check.add_condition_drift_score_less_than(0.1)

result = suite.run(train_dataset, test_dataset, model=model)
# If any check failed, this will raise an exception
result.raise_if_check_failed()
```

Sources:
- README.md:66-74
- docs/source/general/usage/ci_cd.rst

### 5. Production Monitoring

Use Deepchecks Monitoring to track your model's performance in production and detect drift or issues.

| When to Use | What to Use | What You'll Get |
|-------------|-------------|-----------------|
| After model deployment | Deepchecks Monitoring | Real-time monitoring of data drift, performance issues, automated alerts |

Example workflow:

Deploy the monitoring system:
```bash
pip install deepchecks-installer
deepchecks-installer install-monitoring
```

Then, use the monitoring API to send production data for analysis.

Sources:
- README.md:105-118
- docs/source/getting-started/welcome.rst:85-91

## Core Components Architecture

Understanding how Deepchecks is structured helps in deciding when and how to use it effectively.

```mermaid
flowchart TD
    subgraph "Check Execution Flow"
        U["User"]
        S["Suite"]
        C["Check"]
        CTX["Context"]
        D["Dataset"]
        M["Model"]
        
        U --> |"run(train_dataset, test_dataset, model)"|S
        S --> |"create(train_dataset, test_dataset, model)"|CTX
        
        subgraph "For each check in suite"
            S --> |"run(context)"|C
            C --> |"get datasets, model"|CTX
            CTX --> |"get features, labels"|D
            CTX --> |"predict"|M
            C --> |"compute metrics/validations"|C
            C --> |"return CheckResult"|S
        end
        
        S --> |"return SuiteResult"|U
        U --> |"show()/save_as_html()"|S
    end
```

Sources:
- High-Level Architecture provided in the diagrams

## Data Type-Specific Components

Deepchecks supports three main data types, each with specialized modules and checks.

```mermaid
flowchart TD
    subgraph "Core Framework"
        BC["BaseCheck"]
        BS["BaseSuite"]
        CR["CheckResult"]
        SR["SuiteResult"]
        CTX["Context"]
    end
    
    subgraph "Tabular Module"
        TD["Dataset"] --> |"contains"|TF["Features/Labels"]
        TC["Tabular Checks"] --> TDI["Data Integrity"]
        TC --> TME["Model Evaluation"]
        TC --> TTV["Train/Test Validation"]
    end
    
    subgraph "Vision Module"
        VD["VisionData"] --> |"contains"|VI["Images/Labels"]
        VC["Vision Checks"] --> VDI["Data Integrity"]
        VC --> VME["Model Evaluation"]
        VC --> VTV["Train/Test Validation"]
    end
    
    subgraph "NLP Module"
        ND["TextData"] --> |"contains"|NT["Text/Labels"]
        ND --> NP["Properties"]
        ND --> NE["Embeddings"]
        NC["NLP Checks"] --> NDI["Data Integrity"]
        NC --> NME["Model Evaluation"]
        NC --> NTV["Train/Test Validation"]
    end
    
    BC --> TC
    BC --> VC
    BC --> NC
    BS --> |"contains"|BC
    BC --> CR
    BS --> SR
```

Sources:
- High-Level Architecture provided in the diagrams
- docs/source/nlp/usage_guides/text_data_object.rst
- docs/source/nlp/tutorials/quickstarts/plot_text_classification.py
- docs/source/nlp/tutorials/quickstarts/plot_multi_label_classification.py
- docs/source/nlp/tutorials/quickstarts/plot_token_classification.py

## Integration Points

Deepchecks can be integrated at various points in your ML workflow.

| Phase | Integration Point | How to Use |
|-------|------------------|------------|
| Research | Jupyter Notebooks, Python Scripts | Import modules and run checks interactively |
| CI/CD | GitHub Actions, Jenkins, etc. | Add checks to pipeline with conditions |
| Production | Model Serving Infrastructure | Deploy monitoring and connect to production systems |

Sources:
- README.md:64-74
- docs/source/general/usage/ci_cd.rst
- docs/source/general/usage/showing_results.rst

## Choosing the Right Validation Suite

Depending on your current phase in the ML lifecycle, use the appropriate suite:

| Phase | Suite to Use | Example |
|-------|-------------|---------|
| New Dataset | `data_integrity()` | `deepchecks.tabular.suites.data_integrity().run(dataset)` |
| After Splitting | `train_test_validation()` | `deepchecks.tabular.suites.train_test_validation().run(train, test)` |
| After Training | `model_evaluation()` | `deepchecks.tabular.suites.model_evaluation().run(train, test, model)` |
| Complete Overview | `full_suite()` | `deepchecks.tabular.suites.full_suite().run(train, test, model)` |

For specialized needs, you can create custom suites by combining specific checks:

```python
from deepchecks.tabular.suites import Suite
from deepchecks.tabular.checks import WholeDatasetDrift, TrainTestLabelDrift

custom_suite = Suite(
    "Custom Drift Suite",
    WholeDatasetDrift(),
    TrainTestLabelDrift()
)
result = custom_suite.run(train_dataset, test_dataset)
```

Sources:
- docs/source/general/concepts/when_should_you_use.rst:21-33
- docs/source/nlp/index.rst
- docs/source/vision/index.rst
- docs/source/tabular/index.rst

## Summary

Deepchecks provides validation capabilities across the entire ML lifecycle:

1. **Initial Data Validation**: Use when you first acquire a dataset
2. **Train-Test Split Validation**: Use after splitting your data
3. **Model Evaluation**: Use after training your model
4. **CI/CD Integration**: Use to automate validation in your pipeline
5. **Production Monitoring**: Use to monitor deployed models

By incorporating Deepchecks at these key points, you can identify and address issues early, ensure high-quality models, and maintain reliable performance in production.

Sources:
- README.md
- docs/source/getting-started/welcome.rst
- docs/source/general/concepts/when_should_you_use.rst

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/core/check_result.py](deepchecks/core/check_result.py)
- [deepchecks/core/checks.py](deepchecks/core/checks.py)
- [deepchecks/core/condition.py](deepchecks/core/condition.py)
- [deepchecks/core/suite.py](deepchecks/core/suite.py)
- [deepchecks/utils/function.py](deepchecks/utils/function.py)
- [deepchecks/utils/ipython.py](deepchecks/utils/ipython.py)
- [deepchecks/utils/strings.py](deepchecks/utils/strings.py)
- [tests/base/check_suite_test.py](tests/base/check_suite_test.py)
- [tests/base/check_test.py](tests/base/check_test.py)
- [tests/base/utils.py](tests/base/utils.py)
- [tests/utils/test_functions.py](tests/utils/test_functions.py)
- [tests/utils/test_ipython.py](tests/utils/test_ipython.py)
- [tests/utils/test_string_utils.py](tests/utils/test_string_utils.py)

</details>



This page provides an overview of the Deepchecks library architecture, explaining its core components and relationships. It describes the high-level structure that enables data validation across different data types and model checking scenarios. For specific implementation details of checks and suites, see [Check and Suite Framework](#2.1), and for details on how results are displayed, see [Result Visualization System](#2.2).

## Core System Components

The Deepchecks architecture is built around several key components that work together to provide data validation capabilities:

```mermaid
graph TD
    subgraph "Core Components"
        A["BaseCheck"] --> B["CheckResult"]
        C["BaseSuite"] --> D["SuiteResult"]
        C --> A
        D --> B
        A --> E["Conditions"]
        B --> F["Display Components"]
        B --> E
    end
    
    subgraph "Data Interfaces"
        G["Context"] --> H["Datasets"]
        G --> I["Model"]
    end
    
    subgraph "Visualization"
        J["Serialization"] --> K["HTML/Widget"]
        J --> L["JSON"]
        J --> M["WandB"]
    end
    
    A --> G
    B --> J
    D --> J
```

Sources:
- [deepchecks/core/checks.py:59-302]()
- [deepchecks/core/check_result.py:62-103]()
- [deepchecks/core/suite.py:42-52]()

The architecture follows a modular design where:
1. **Checks** perform individual validations on data or models
2. **Suites** group related checks together for batch execution
3. **Results** store validation outcomes and can be displayed in various formats
4. **Conditions** define pass/fail criteria for check results

## Check Hierarchy

Deepchecks provides specialized check classes for different validation scenarios:

```mermaid
classDiagram
    BaseCheck <|-- SingleDatasetBaseCheck
    BaseCheck <|-- TrainTestBaseCheck
    BaseCheck <|-- ModelOnlyBaseCheck
    
    class BaseCheck {
        +run()*
        +add_condition()
        +conditions_decision()
        +clean_conditions()
        +params()
        +metadata()
    }
    
    class SingleDatasetBaseCheck {
        +run(dataset, **kwargs)*
    }
    
    class TrainTestBaseCheck {
        +run(train_dataset, test_dataset, **kwargs)*
    }
    
    class ModelOnlyBaseCheck {
        +run(model, **kwargs)*
    }
```

Sources:
- [deepchecks/core/checks.py:59-153]()
- [deepchecks/core/checks.py:268-301]()

The check hierarchy supports different validation scenarios:
- `SingleDatasetBaseCheck`: Validates a single dataset (train or test)
- `TrainTestBaseCheck`: Compares train and test datasets (e.g., for drift detection)
- `ModelOnlyBaseCheck`: Validates model properties without requiring datasets

## Result System

Results capture check and suite execution outcomes:

```mermaid
classDiagram
    BaseCheckResult <|-- CheckResult
    BaseCheckResult <|-- CheckFailure
    
    class BaseCheckResult {
        +check: BaseCheck
        +header: str
        +get_header()
        +get_metadata()
    }
    
    class CheckResult {
        +value: Any
        +display: List
        +conditions_results: List[ConditionResult]
        +have_conditions()
        +passed_conditions()
        +show()
        +to_widget()
        +to_json()
    }
    
    class CheckFailure {
        +exception: Exception
        +print_traceback()
    }
    
    class SuiteResult {
        +name: str
        +results: List[BaseCheckResult]
        +extra_info: List[str]
        +select_results()
        +passed()
        +get_not_passed_checks()
    }
```

Sources:
- [deepchecks/core/check_result.py:62-612]()
- [deepchecks/core/suite.py:52-526]()

The result system provides:
- `BaseCheckResult`: Common base for successful and failed checks
- `CheckResult`: Stores successful check results with values and conditions
- `CheckFailure`: Captures exceptions that occur during check execution
- `SuiteResult`: Aggregates multiple check results with filtering capabilities

## Execution Flow

The following diagram illustrates how these components interact during a typical validation workflow:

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

Sources:
- [deepchecks/core/suite.py:529-687]()
- [tests/base/check_suite_test.py:93-126]()

This execution flow shows:
1. User initiates validation by running a suite
2. Suite creates a context with datasets and model
3. Each check in the suite is executed with this context
4. Checks perform computations and return results
5. Results are aggregated into a suite result
6. User displays or saves the results

## Condition System

Conditions provide a way to evaluate check results against criteria:

```mermaid
classDiagram
    class Condition {
        +name: str
        +function: Callable
        +params: Dict
        +__call__() ConditionResult
    }
    
    class ConditionResult {
        +category: ConditionCategory
        +details: str
        +name: str
        +is_pass()
        +get_icon()
    }
    
    class ConditionCategory {
        <<enumeration>>
        PASS
        FAIL
        WARN
        ERROR
    }
    
    Condition --> ConditionResult: produces
    ConditionResult --> ConditionCategory: has
```

Sources:
- [deepchecks/core/condition.py:24-138]()
- [deepchecks/core/checks.py:75-91]()

The condition system allows:
- Defining pass/fail criteria for checks
- Adding multiple conditions to a single check
- Evaluating results against these conditions
- Categorizing results as PASS, FAIL, WARN, or ERROR

## Display and Serialization

Deepchecks provides multiple ways to display and export results:

```mermaid
graph TD
    subgraph "Result Objects"
        A["CheckResult"]
        B["SuiteResult"]
    end
    
    subgraph "Serialization"
        C["HTMLFormatter"]
        D["IPythonSerializer"]
        E["JsonSerializer"]
        F["WidgetSerializer"]
        G["WandbSerializer"]
    end
    
    subgraph "Output Formats"
        H["HTML"]
        I["Jupyter Widget"]
        J["JSON"]
        K["Weights & Biases"]
        L["Markdown"]
    end
    
    A --> C & D & E & F & G
    B --> C & D & E & F & G
    
    C --> H
    D --> I
    E --> J
    F --> I
    G --> K
    H --> L
```

Sources:
- [deepchecks/core/check_result.py:210-429]()
- [deepchecks/core/suite.py:166-432]()
- [deepchecks/utils/strings.py:114-165]()

The display system:
- Adapts to different environments (Jupyter, terminal)
- Provides interactive widgets in notebooks
- Supports exporting to various formats (HTML, JSON, W&B)
- Handles both successful checks and failures consistently

## Environment Detection and Adaptation

Deepchecks detects the execution environment to optimize the display of results:

```mermaid
graph TD
    A["Environment Detection"] --> B["is_notebook()"]
    A --> C["is_terminal_interactive_shell()"]
    A --> D["is_zmq_interactive_shell()"]
    A --> E["is_colab_env()"]
    A --> F["is_kaggle_env()"]
    A --> G["is_databricks_env()"]
    A --> H["is_sagemaker_env()"]
    
    B & C & D & E & F & G & H --> I["Display Adaptation"]
    
    I --> J["Widget Display"]
    I --> K["HTML Display"]
    I --> L["Terminal Display"]
    I --> M["Progress Tracking"]
    
    M --> N["HtmlProgressBar"]
    M --> O["tqdm_notebook"]
    M --> P["tqdm"]
```

Sources:
- [deepchecks/utils/ipython.py:44-105]()
- [deepchecks/utils/ipython.py:303-346]()

The environment detection system:
- Identifies the execution context (notebook, terminal, specific platforms)
- Adapts visualization and progress tracking to the environment
- Provides appropriate progress bars for different contexts
- Ensures consistent user experience across environments

## Error Handling and Graceful Degradation

Deepchecks handles failures gracefully to ensure that a single failing check doesn't interrupt the entire suite:

```mermaid
sequenceDiagram
    participant User
    participant Suite
    participant Check
    participant CheckResult
    participant CheckFailure
    
    User->>Suite: run(...)
    
    Suite->>Check: run(context)
    
    alt Successful execution
        Check-->>Suite: return CheckResult
    else Exception occurs
        Check-->>Suite: return CheckFailure
    end
    
    Suite-->>User: return SuiteResult
    
    User->>SuiteResult: get_not_ran_checks()
    User->>SuiteResult: passed(fail_if_check_not_run=False)
```

Sources:
- [deepchecks/core/check_result.py:449-604]()
- [deepchecks/core/suite.py:434-505]()

This approach ensures:
- Suite execution continues even if individual checks fail
- Failed checks are captured and reported
- Users can distinguish between passing, failing, and errored checks
- Suite results can be evaluated with or without considering failed checks

## Extension Points

The architecture provides several extension points:

1. **Custom Checks**: Create new checks by extending base check classes
2. **Custom Conditions**: Define custom validation criteria
3. **Custom Serializers**: Create new output formats
4. **Custom Suites**: Group checks in domain-specific collections

Sources:
- [deepchecks/core/checks.py:186-239]()
- [deepchecks/core/suite.py:604-687]()

## Configuration and Serialization

Checks and suites can be serialized to and from configuration:

```mermaid
graph TD
    A["BaseCheck"] --> B["config()"]
    B --> C["CheckConfig"]
    C --> D["from_config()"]
    D --> A
    
    E["BaseSuite"] --> F["config()"]
    F --> G["SuiteConfig"]
    G --> H["from_config()"]
    H --> E
    
    I["to_json()"] --> J["JSON String"]
    J --> K["from_json()"]
```

Sources:
- [deepchecks/core/checks.py:156-239]()
- [deepchecks/core/suite.py:604-672]()
- [tests/base/check_test.py:162-172]()

This configuration system enables:
- Saving and loading check configurations
- Sharing validation workflows
- Integration with CI/CD pipelines
- Versioning of checks and suites

## Summary

The Deepchecks architecture is designed around checks, suites, and results, with support for multiple data types and display formats. The system provides a flexible framework for data validation with comprehensive result visualization and environment adaptation capabilities.

---

# Page: Check and Suite Framework

# Check and Suite Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/core/check_result.py](deepchecks/core/check_result.py)
- [deepchecks/core/checks.py](deepchecks/core/checks.py)
- [deepchecks/core/condition.py](deepchecks/core/condition.py)
- [deepchecks/core/suite.py](deepchecks/core/suite.py)
- [deepchecks/utils/function.py](deepchecks/utils/function.py)
- [deepchecks/utils/ipython.py](deepchecks/utils/ipython.py)
- [deepchecks/utils/strings.py](deepchecks/utils/strings.py)
- [tests/base/check_suite_test.py](tests/base/check_suite_test.py)
- [tests/base/check_test.py](tests/base/check_test.py)
- [tests/base/utils.py](tests/base/utils.py)
- [tests/utils/test_functions.py](tests/utils/test_functions.py)
- [tests/utils/test_ipython.py](tests/utils/test_ipython.py)
- [tests/utils/test_string_utils.py](tests/utils/test_string_utils.py)

</details>



The Check and Suite Framework is the core foundation of Deepchecks that enables validation and testing of machine learning models and data. This document explains the architecture, components, and interaction patterns of this framework, which serves as the backbone for all validation functionality in Deepchecks.

## Core Concepts

The framework revolves around several key components:

- **Checks**: Individual validation units that perform specific tests
- **Conditions**: Validation criteria that determine check outcomes
- **Suites**: Collections of checks that can be executed together
- **Results**: Objects that represent check and suite execution outcomes

```mermaid
graph TD
    subgraph "Core Components"
        A["BaseCheck"] --> |"produces"| B["CheckResult"]
        B --> |"evaluated by"| C["Conditions"]
        D["BaseSuite"] --> |"contains"| E["Collection of Checks"]
        D --> |"produces"| F["SuiteResult"]
        F --> |"contains"| G["Collection of CheckResults"]
    end
```

Sources: [deepchecks/core/checks.py](deepchecks/core/checks.py), [deepchecks/core/check_result.py](deepchecks/core/check_result.py), [deepchecks/core/suite.py](deepchecks/core/suite.py)

## Check Classes Hierarchy

The framework uses a hierarchical class structure for checks, allowing specialization for different data scenarios.

```mermaid
classDiagram
    class BaseCheck {
        <<abstract>>
        +run() CheckResult
        +add_condition(name, condition_func, **params)
        +clean_conditions()
        +remove_condition(index)
        +conditions_decision(result) List~ConditionResult~
        +params(show_defaults) Dict
        +name() str
        +metadata() CheckMetadata
        +config() CheckConfig
    }
    
    class SingleDatasetBaseCheck {
        <<abstract>>
        +run(dataset, **kwargs) CheckResult
    }
    
    class TrainTestBaseCheck {
        <<abstract>>
        +run(train_dataset, test_dataset, **kwargs) CheckResult
    }
    
    class ModelOnlyBaseCheck {
        <<abstract>>
        +run(model, **kwargs) CheckResult
    }
    
    BaseCheck <|-- SingleDatasetBaseCheck
    BaseCheck <|-- TrainTestBaseCheck
    BaseCheck <|-- ModelOnlyBaseCheck
```

Sources: [deepchecks/core/checks.py:59-304](deepchecks/core/checks.py:59-304)

## Check Execution Flow

The typical flow when executing a check follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Check as Check (BaseCheck)
    participant Result as CheckResult
    participant Condition as Conditions
    
    User->>Check: Create check with parameters
    User->>Check: add_condition(name, condition_func)
    User->>Check: run(*args, **kwargs)
    activate Check
    Check->>Check: run_logic(...)
    Check->>Result: Create CheckResult(value, display)
    Check->>Result: process_conditions()
    Result->>Check: conditions_decision(result)
    Check->>Condition: Evaluate each condition
    Condition-->>Check: Return ConditionResult
    Check-->>Result: Assign conditions_results
    deactivate Check
    Result-->>User: Return result
    User->>Result: show() or to_widget()
```

Sources: [deepchecks/core/checks.py:75-91](deepchecks/core/checks.py:75-91), [deepchecks/core/check_result.py:156-158](deepchecks/core/check_result.py:156-158)

## BaseCheck

The `BaseCheck` class is the foundation of all checks in the system, providing core functionality for condition management, parameter handling, and serialization.

### Key Methods

- **run**: Abstract method that executes the check logic
- **add_condition**: Adds a validation criteria to the check
- **conditions_decision**: Evaluates conditions against check results
- **params**: Returns the check's parameters
- **config**: Returns serializable check configuration
- **from_config**: Class method to create check from configuration

### Conditions

Conditions are functions that evaluate check results and return a verdict (pass/fail/warn). Each condition has:

- A descriptive name
- A function that returns a `ConditionResult` or boolean
- Optional parameters

```python
# Example of adding a condition to a check
check.add_condition(
    name="Value should be above threshold",
    condition_func=lambda value: value > 0.7
)
```

Sources: [deepchecks/core/checks.py:93-109](deepchecks/core/checks.py:93-109), [deepchecks/core/condition.py:24-53](deepchecks/core/condition.py:24-53)

## Check Results

When a check executes, it produces a `CheckResult` object that encapsulates the check's findings:

```mermaid
classDiagram
    class BaseCheckResult {
        +check: BaseCheck
        +header: str
        +run_time: int
        +get_header() str
        +get_metadata() Dict
    }
    
    class CheckResult {
        +value: Any
        +display: List~TDisplayItem~
        +conditions_results: List~ConditionResult~
        +process_conditions()
        +have_conditions() bool
        +have_display() bool
        +passed_conditions() bool
        +priority int
        +show() HTMLFormatter
        +to_widget() Widget
        +to_json() str
    }
    
    class CheckFailure {
        +exception: Exception
        +print_traceback()
    }
    
    BaseCheckResult <|-- CheckResult
    BaseCheckResult <|-- CheckFailure
```

Key components of `CheckResult`:

- **value**: The computed result of the check
- **display**: Visualization items (text, tables, plots)
- **conditions_results**: Results of condition evaluations
- **display methods**: Various serialization and display options

Sources: [deepchecks/core/check_result.py:62-447](deepchecks/core/check_result.py:62-447)

## Condition System

The condition system enables validation criteria to be applied to check results:

```mermaid
classDiagram
    class Condition {
        +name: str
        +function: Callable
        +params: Dict
        +__call__() ConditionResult
    }
    
    class ConditionResult {
        +category: ConditionCategory
        +details: str
        +name: str
        +is_pass() bool
        +priority int
    }
    
    class ConditionCategory {
        <<enumeration>>
        PASS
        FAIL
        WARN
        ERROR
    }
    
    Condition --> ConditionResult: produces
    ConditionResult --> ConditionCategory: has
```

Condition categories determine the outcome of a condition:

- **PASS**: Condition is satisfied
- **FAIL**: Condition is not satisfied (critical issue)
- **WARN**: Condition is not satisfied (non-critical)
- **ERROR**: Error occurred during condition evaluation

Sources: [deepchecks/core/condition.py:24-138](deepchecks/core/condition.py:24-138)

## Suite Framework

Suites provide a way to organize and run multiple checks together:

```mermaid
classDiagram
    class BaseSuite {
        <<abstract>>
        +checks: OrderedDict~int, BaseCheck~
        +name: str
        +add(check) BaseSuite
        +remove(index) BaseSuite
        +supported_checks() Tuple
        +config() SuiteConfig
    }
    
    class SuiteResult {
        +name: str
        +results: List~BaseCheckResult~
        +extra_info: List~str~
        +select_results(idx, names) List~BaseCheckResult~
        +get_not_ran_checks() List~CheckFailure~
        +get_not_passed_checks() List~CheckResult~
        +passed() bool
        +show() HTMLFormatter
        +to_widget() Widget
        +to_json() str
    }
    
    BaseSuite ..> SuiteResult: produces
    BaseSuite o-- BaseCheck: contains
    SuiteResult o-- BaseCheckResult: contains
```

Key features of the Suite system:

- **Organized checks**: Group related checks into a single execution unit
- **Combined execution**: Run multiple checks with a single call
- **Aggregated results**: View and analyze all check results together
- **Result filtering**: Select subsets of results based on conditions or names

Sources: [deepchecks/core/suite.py:529-682](deepchecks/core/suite.py:529-682), [deepchecks/core/suite.py:52-527](deepchecks/core/suite.py:52-527)

## Suite Execution Flow

The execution flow when running a suite follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Suite as BaseSuite
    participant Checks as Multiple Checks
    participant SuiteRes as SuiteResult
    
    User->>Suite: Create suite with name
    User->>Suite: Add checks
    User->>Suite: run(*args, **kwargs)
    activate Suite
    
    loop For each check
        Suite->>Checks: run(*args, **kwargs)
        Checks-->>Suite: Return CheckResult or CheckFailure
    end
    
    Suite->>SuiteRes: Create SuiteResult(name, results)
    deactivate Suite
    SuiteRes-->>User: Return suite result
    User->>SuiteRes: show() or to_widget()
    User->>SuiteRes: get_not_passed_checks()
    User->>SuiteRes: passed()
```

Sources: [deepchecks/core/suite.py:529-682](deepchecks/core/suite.py:529-682), [tests/base/check_suite_test.py:35-146](tests/base/check_suite_test.py:35-146)

## Result Display and Serialization

Both `CheckResult` and `SuiteResult` provide various methods for displaying and serializing results:

```mermaid
graph TD
    subgraph "Display & Serialization"
        A["CheckResult/SuiteResult"] --> B["show()"]
        A --> C["save_as_html()"]
        A --> D["to_widget()"]
        A --> E["to_json()"]
        A --> F["to_wandb()"]
    end
    
    B --> G["IPython Display"]
    C --> H["HTML File"]
    D --> I["Widget Object"]
    E --> J["JSON String"]
    F --> K["Weights & Biases"]
```

Key display features include:

- **Interactive widgets**: Rich display in Jupyter notebooks
- **HTML export**: Save results as standalone HTML files
- **JSON serialization**: Export results as structured data
- **Integration**: Export to monitoring platforms like Weights & Biases

Sources: [deepchecks/core/check_result.py:224-446](deepchecks/core/check_result.py:224-446), [deepchecks/core/suite.py:181-433](deepchecks/core/suite.py:181-433)

## Environment Detection

The framework includes utilities for detecting the execution environment and adjusting display behavior accordingly:

- **Notebook detection**: Special handling for Jupyter/IPython environments
- **Progress tracking**: Environment-appropriate progress bars
- **Display adaptation**: Optimize display for different contexts

Sources: [deepchecks/utils/ipython.py:44-57](deepchecks/utils/ipython.py:44-57), [deepchecks/utils/ipython.py:303-346](deepchecks/utils/ipython.py:303-346)

## Usage Example

Here's a simplified example of how the framework is typically used:

1. Create check instances and add conditions
2. Group checks into a suite
3. Run the suite on datasets/model
4. Evaluate and display results

```python
# Create checks with conditions
check1 = DataIntegrityCheck().add_condition("No missing values", lambda x: x == 0)
check2 = ModelPerformanceCheck().add_condition("Accuracy above threshold", lambda x: x > 0.8)

# Create a suite and add checks
suite = Suite("Validation Suite", check1, check2)

# Run the suite
result = suite.run(train_dataset, test_dataset, model)

# Display results
result.show()

# Check if all conditions passed
passed = result.passed()
```

## Integration with Visualization System

The Check and Suite Framework integrates with the Result Visualization System (covered in [Result Visualization System](#2.2)) to provide rich, interactive displays of check and suite results.

## Summary

The Check and Suite Framework provides a flexible, extensible architecture for data and model validation in Deepchecks. Key benefits include:

- **Modular design**: Checks can be created, customized, and combined as needed
- **Condition-based validation**: Clear pass/fail criteria for automated validation
- **Suite organization**: Logical grouping of related checks
- **Rich visualization**: Comprehensive result display options
- **Serialization support**: Export results in various formats

This framework forms the foundation upon which the domain-specific modules (Tabular, Vision, NLP) build their specialized validation capabilities.

---

# Page: Result Visualization System

# Result Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/core/check_result.py](deepchecks/core/check_result.py)
- [deepchecks/core/checks.py](deepchecks/core/checks.py)
- [deepchecks/core/condition.py](deepchecks/core/condition.py)
- [deepchecks/core/display.py](deepchecks/core/display.py)
- [deepchecks/core/serialization/check_failure/widget.py](deepchecks/core/serialization/check_failure/widget.py)
- [deepchecks/core/serialization/check_result/widget.py](deepchecks/core/serialization/check_result/widget.py)
- [deepchecks/core/serialization/dataframe/widget.py](deepchecks/core/serialization/dataframe/widget.py)
- [deepchecks/core/serialization/suite_result/widget.py](deepchecks/core/serialization/suite_result/widget.py)
- [deepchecks/core/suite.py](deepchecks/core/suite.py)
- [deepchecks/ppscore.py](deepchecks/ppscore.py)
- [deepchecks/tabular/checks/data_integrity/mixed_nulls.py](deepchecks/tabular/checks/data_integrity/mixed_nulls.py)
- [deepchecks/utils/function.py](deepchecks/utils/function.py)
- [deepchecks/utils/strings.py](deepchecks/utils/strings.py)
- [tests/base/check_suite_test.py](tests/base/check_suite_test.py)
- [tests/base/check_test.py](tests/base/check_test.py)
- [tests/base/display_test.py](tests/base/display_test.py)
- [tests/base/utils.py](tests/base/utils.py)
- [tests/tabular/checks/integrity/mixed_nulls_test.py](tests/tabular/checks/integrity/mixed_nulls_test.py)
- [tests/tabular/checks/integrity/string_mismatch_test.py](tests/tabular/checks/integrity/string_mismatch_test.py)
- [tests/tabular/checks/train_test_validation/new_label_test.py](tests/tabular/checks/train_test_validation/new_label_test.py)
- [tests/utils/test_functions.py](tests/utils/test_functions.py)
- [tests/utils/test_string_utils.py](tests/utils/test_string_utils.py)

</details>



The Result Visualization System is a core component of Deepchecks that handles the serialization, formatting, and display of check and suite results. It enables users to view and interact with check outputs in various environments such as Jupyter notebooks, HTML files, and continuous integration systems. This page provides an in-depth technical overview of how results are visualized in Deepchecks.

For information about the Check and Suite Framework that generates these results, see [Check and Suite Framework](#2.1).

## Core Result Classes

The visualization system is built around three primary result classes:

```mermaid
classDiagram
    DisplayableResult <|-- CheckResult
    DisplayableResult <|-- CheckFailure
    DisplayableResult <|-- SuiteResult
    
    class DisplayableResult {
        <<abstract>>
        +widget_serializer: WidgetSerializer
        +ipython_serializer: IPythonSerializer
        +html_serializer: HtmlSerializer
        +show(as_widget, unique_id)
        +show_in_iframe(as_widget, unique_id)
        +show_in_window()
        +to_widget()
        +to_json()
        +to_wandb()
        +save_as_html(file)
    }
    
    class CheckResult {
        +value: Any
        +header: str
        +display: List[TDisplayItem]
        +conditions_results: List[ConditionResult]
        +priority: int
        +process_conditions()
        +have_conditions(): bool
        +have_display(): bool
        +passed_conditions(): bool
    }
    
    class CheckFailure {
        +check: BaseCheck
        +exception: Exception
        +header: str
        +print_traceback()
    }
    
    class SuiteResult {
        +name: str
        +results: List[BaseCheckResult]
        +extra_info: List[str]
        +results_with_conditions: Set[int]
        +results_without_conditions: Set[int]
        +results_with_display: Set[int]
        +results_without_display: Set[int]
        +failures: Set[int]
        +select_results(idx, names)
        +get_not_ran_checks()
        +get_not_passed_checks()
        +passed(fail_if_warning)
    }
```

Sources: [deepchecks/core/check_result.py:112-447](), [deepchecks/core/check_result.py:449-613](), [deepchecks/core/suite.py:52-527](), [deepchecks/core/display.py:40-236]()

### DisplayableResult

`DisplayableResult` is the abstract base class that provides the core display functionality. It defines methods for:

- Displaying results in various formats (`show()`, `to_widget()`, etc.)
- Saving results to HTML files (`save_as_html()`)
- Converting results to JSON (`to_json()`)
- Sending results to Weights & Biases (`to_wandb()`)

All result classes implement this interface to provide consistent display behavior.

### CheckResult

`CheckResult` represents the successful execution of a check. It contains:

- The check's computed value
- Optional display components (text, tables, plots)
- Condition evaluation results
- Methods to query condition status

### CheckFailure

`CheckFailure` represents a check that encountered an exception during execution. It contains:

- The original check that failed
- The exception that occurred
- Methods to display error information

### SuiteResult

`SuiteResult` contains a collection of check results from running a suite, with methods to:

- Filter and select results
- Determine overall suite status
- Display results in an organized way
- Save results to various formats

## Serialization Framework

The Deepchecks visualization system uses a specialized serialization framework to convert results into different output formats:

```mermaid
classDiagram
    Serializer <|-- WidgetSerializer
    Serializer <|-- HtmlSerializer
    Serializer <|-- IPythonSerializer
    Serializer <|-- JsonSerializer
    
    WidgetSerializer <|-- CheckResultWidgetSerializer
    WidgetSerializer <|-- CheckFailureWidgetSerializer
    WidgetSerializer <|-- SuiteResultWidgetSerializer
    WidgetSerializer <|-- DataFrameSerializer
    
    HtmlSerializer <|-- CheckResultHtmlSerializer
    HtmlSerializer <|-- CheckFailureHtmlSerializer
    HtmlSerializer <|-- SuiteResultHtmlSerializer
    
    IPythonSerializer <|-- CheckResultIPythonSerializer
    IPythonSerializer <|-- CheckFailureIPythonSerializer
    IPythonSerializer <|-- SuiteResultIPythonSerializer
    
    JsonSerializer <|-- CheckResultJsonSerializer
    JsonSerializer <|-- CheckFailureJsonSerializer
    JsonSerializer <|-- SuiteResultJsonSerializer
    
    class Serializer {
        <<abstract>>
        +value: T
        +serialize(): Any
    }
    
    class WidgetSerializer {
        <<abstract>>
        +serialize(): Widget
    }
    
    class HtmlSerializer {
        <<abstract>>
        +serialize(): str
    }
    
    class IPythonSerializer {
        <<abstract>>
        +serialize(): List[Any]
    }
    
    class JsonSerializer {
        <<abstract>>
        +serialize(): Dict
    }
```

Sources: [deepchecks/core/serialization/check_result/widget.py:28-273](), [deepchecks/core/serialization/check_failure/widget.py:22-81](), [deepchecks/core/serialization/suite_result/widget.py:36-318](), [deepchecks/core/serialization/dataframe/widget.py:28-51]()

Each result class has associated serializers that convert it to different formats:

1. **Widget Serializers**: Convert results to ipywidgets for interactive display in notebooks
2. **HTML Serializers**: Convert results to HTML for static display or file saving
3. **IPython Serializers**: Convert results to IPython display objects
4. **JSON Serializers**: Convert results to JSON for API responses or storage

## Display Mechanisms

The visualization system supports multiple display mechanisms to accommodate different environments:

```mermaid
flowchart TD
    A["CheckResult/SuiteResult"] --> B["show()"]
    B --> C{Environment?}
    C -->|"Jupyter" | D["display(widget)"]
    C -->|"Colab" | E["display_html(html, raw=True)"]
    C -->|"Kaggle/Databricks" | F["show_in_iframe()"]
    C -->|"Sphinx" | G["Return HTML formatter"]
    
    A --> H["save_as_html()"]
    H --> I["widget_to_html()"]
    I --> J["Create HTML file"]

    A --> K["to_widget()"]
    K --> L["Serialize to Widget"]
    
    A --> M["to_json()"]
    M --> N["jsonpickle.dumps()"]
```

Sources: [deepchecks/core/display.py:61-97](), [deepchecks/core/display.py:119-142](), [deepchecks/core/display.py:298-360](), [deepchecks/utils/strings.py:114-170](), [deepchecks/utils/strings.py:172-208]()

### Environment Detection

The system detects the environment (Jupyter, Colab, Kaggle, etc.) and adapts the display accordingly:

- **Jupyter notebooks**: Uses ipywidgets for interactive displays
- **Google Colab**: Uses HTML with appropriate JavaScript libraries
- **Kaggle/Databricks/SageMaker**: Uses iframes for display
- **Sphinx documentation**: Returns a special HTML formatter

### Output Formats

Multiple output formats are supported:

- **Interactive widgets**: For Jupyter notebooks, with collapsible sections and interactive plots
- **Static HTML**: For saving results to files or displaying in non-interactive environments
- **JSON**: For programmatic access and API responses
- **Weights & Biases integration**: For tracking results in ML experiments

## Display Pipeline

The process of visualizing a result follows a consistent pipeline:

```mermaid
sequenceDiagram
    participant User
    participant Result as CheckResult/SuiteResult
    participant DisplayableResult
    participant Serializer
    participant Environment as Environment Detection
    participant Display as Display Mechanism
    
    User->>Result: run() or display_check()
    Result->>DisplayableResult: show()
    DisplayableResult->>Environment: Detect environment
    Environment->>DisplayableResult: Return environment type
    
    alt Jupyter Environment
        DisplayableResult->>Serializer: widget_serializer.serialize()
        Serializer->>Display: Return Widget
        Display->>User: display(widget)
    else Colab Environment
        DisplayableResult->>Serializer: widget_serializer.serialize()
        Serializer->>Display: Return Widget
        Display->>DisplayableResult: widget_to_html_string()
        DisplayableResult->>User: display_html(html, raw=True)
    else Kaggle/Databricks/SageMaker Environment
        DisplayableResult->>DisplayableResult: show_in_iframe()
        DisplayableResult->>Serializer: serialize with iframe
        Serializer->>User: display_html(iframe, raw=True)
    else Other Environment
        DisplayableResult->>Serializer: ipython_serializer.serialize()
        Serializer->>User: display(*objects)
    end
```

Sources: [deepchecks/core/display.py:61-97](), [deepchecks/core/display.py:119-142](), [deepchecks/core/check_result.py:224-246](), [deepchecks/core/check_result.py:293-323](), [deepchecks/core/suite.py:181-209]()

## Widget Architecture

The widget display system is built on ipywidgets and follows a hierarchical structure:

```mermaid
flowchart TD
    A["SuiteResult"] --> B["Accordion"]
    B --> C["VBox"]
    C --> D["Summary HTML"]
    C --> E["Didn't Pass Section"]
    C --> F["Passed Section"]
    C --> G["Other Section"]
    C --> H["Didn't Run Section"]
    
    E --> I["DataTable HTML"]
    E --> J["Light Separator"]
    E --> K["CheckResult Widget"]
    
    K --> L["Header HTML"]
    K --> M["Summary HTML"]
    K --> N["Conditions Table HTML"]
    K --> O["Additional Output VBox"]
    
    O --> P["Plotly Figure"]
    O --> Q["DataFrame HTML"]
    O --> R["Text HTML"]
    O --> S["DisplayMap Tabs"]
```

Sources: [deepchecks/core/serialization/suite_result/widget.py:73-124](), [deepchecks/core/serialization/check_result/widget.py:45-91](), [deepchecks/core/serialization/check_result/widget.py:133-161](), [deepchecks/core/serialization/check_result/widget.py:247-273]()

### Widget Components

The main widget components include:

- **Headers**: HTML elements with check/suite titles and descriptions
- **Summaries**: Brief overviews of the result content
- **Condition Tables**: Tables showing condition results with icons and details
- **Additional Outputs**: Displays, plots, and tables from the check's display list
- **Tabs**: For organizing large amounts of content

## HTML Generation

For HTML output, the system uses a combination of custom templates and widget-to-HTML conversion:

```mermaid
flowchart TD
    A["save_as_html()"] --> B{Format?}
    
    B -->|"Widget" | C["widget_to_html()"]
    B -->|"HTML" | D["html_serializer.serialize()"]
    
    C --> E["create HTML output"]
    D --> E
    
    E --> F["Write to file"]
    
    G["widget_to_html()"] --> H["state = dependency_state()"]
    H --> I["data = embed_data()"]
    I --> J["Create HTML with templates"]
    J --> K["Add JS dependencies"]
    K --> E
```

Sources: [deepchecks/utils/strings.py:114-170](), [deepchecks/utils/strings.py:172-208](), [deepchecks/core/display.py:298-360](), [deepchecks/core/check_result.py:248-283](), [deepchecks/core/suite.py:233-265]()

HTML generation uses several key components:

1. **Templates**: Base HTML templates for results
2. **JavaScript Libraries**: Requirements for interactive elements
3. **Embedding**: Converting widgets to HTML representation
4. **Styling**: CSS for visual formatting

## Display Item Handling

The `CheckResult` class can contain various types of display items that are handled differently:

| Display Item Type | Handling in Widget | Handling in HTML |
|-------------------|-------------------|------------------|
| String | HTML widget | HTML element |
| DataFrame/Styler | HTML table | HTML table |
| Plotly Figure | Interactive plot | Interactive or static image |
| Callable | Call and convert result | Call and convert result |
| DisplayMap | Tab widget | HTML with tabs |

Sources: [deepchecks/core/serialization/check_result/widget.py:164-273](), [deepchecks/core/check_result.py:152-155]()

## TDisplayItem Type

The `TDisplayItem` type represents the variety of content that can be included in a check's display:

```mermaid
classDiagram
    TDisplayItem <|-- str
    TDisplayItem <|-- DataFrame
    TDisplayItem <|-- Styler
    TDisplayItem <|-- BaseFigure
    TDisplayItem <|-- Callable
    TDisplayItem <|-- DisplayMap
    
    class TDisplayItem {
        <<union>>
    }
    
    class DisplayMap {
        Dict[str, List[TDisplayItem]]
    }
```

Sources: [deepchecks/core/check_result.py:52-55](), [deepchecks/core/check_result.py:58-59]()

## Integration with External Systems

The Result Visualization System integrates with several external systems:

### Weights & Biases

Both `CheckResult` and `SuiteResult` can be exported to Weights & Biases using the `to_wandb()` method, which serializes the result data into a format suitable for W&B logging.

### CI/CD Systems

Suite results can be exported to markdown files for use in CI/CD systems using the `save_as_cml_markdown()` method, which creates a summary of conditions suitable for GitHub or GitLab.

### Standalone HTML Files

Results can be saved as standalone HTML files that can be viewed in any browser, with or without an internet connection, using the `save_as_html()` method.

## Extending the Visualization System

To add custom visualizations, developers can:

1. Create a custom check that returns a `CheckResult` with appropriate display items
2. Implement custom serializers by extending the base serializer classes
3. Register custom display handlers for new types of display content

The system is designed to be flexible and extensible, with a modular architecture that separates the serialization logic from the display mechanics.

## Common Utility Functions

Several utility functions are central to the Result Visualization System:

1. **`widget_to_html()`**: Converts a widget to HTML ([deepchecks/utils/strings.py:114-170]())
2. **`widget_to_html_string()`**: Similar to `widget_to_html()` but returns a string ([deepchecks/utils/strings.py:172-208]())
3. **`save_as_html()`**: Generic function to save any result as HTML ([deepchecks/core/display.py:298-360]())
4. **`display_in_gui()`**: Opens a result in a PyQt window ([deepchecks/core/display.py:260-282]())

These functions provide the foundation for converting complex result objects into user-friendly displays.

---

# Page: Environment Detection and Progress Tracking

# Environment Detection and Progress Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/utils/ipython.py](deepchecks/utils/ipython.py)
- [tests/utils/test_ipython.py](tests/utils/test_ipython.py)

</details>



This document explains how Deepchecks detects its execution environment and provides progress tracking functionality for long-running operations. These capabilities allow Deepchecks to adapt its behavior and presentation based on where it's running, ensuring optimal user experience across different platforms.

## Environment Detection

Deepchecks automatically detects various execution environments to optimize its behavior, particularly for visualization and user interaction. The system can identify whether it's running in a notebook, a headless environment, or specific platforms like Google Colab, Kaggle, Databricks, or AWS SageMaker.

```mermaid
flowchart TD
    A["Environment Detection"] --> B["Interactive Environments"]
    A --> C["Cloud Platforms"]
    A --> D["Special Environments"]
    
    B --> B1["is_notebook()"]
    B --> B2["is_terminal_interactive_shell()"]
    B --> B3["is_zmq_interactive_shell()"]
    
    C --> C1["is_colab_env()"]
    C --> C2["is_kaggle_env()"]
    C --> C3["is_databricks_env()"]
    C --> C4["is_sagemaker_env()"]
    
    D --> D1["is_headless()"]
    D --> D2["is_sphinx()"]
```

Sources: [deepchecks/utils/ipython.py:44-129]()

### Detection Methods

The environment detection system is implemented through a series of utility functions:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `is_notebook()` | Checks if code is running in a notebook environment | Uses IPython's `get_ipython()` to determine if shell has config attribute |
| `is_terminal_interactive_shell()` | Detects terminal-based IPython shells | Checks if shell is instance of `TerminalInteractiveShell` |
| `is_zmq_interactive_shell()` | Detects web-based interactive shells like Jupyter | Checks if shell is instance of `ZMQInteractiveShell` |
| `is_colab_env()` | Detects Google Colab | Checks for 'google.colab' in IPython string representation |
| `is_kaggle_env()` | Detects Kaggle | Checks for 'KAGGLE_KERNEL_RUN_TYPE' environment variable |
| `is_databricks_env()` | Detects Databricks | Checks for 'DATABRICKS_RUNTIME_VERSION' environment variable |
| `is_sagemaker_env()` | Detects AWS SageMaker | Checks for 'AWS_PATH' environment variable |
| `is_headless()` | Checks if GUI is supported | Attempts to create a Tkinter root window |
| `is_sphinx()` | Detects Sphinx gallery environment | Checks if plotly renderer is set to sphinx_gallery |

Sources: [deepchecks/utils/ipython.py:44-129]()

## Progress Tracking

Deepchecks provides a comprehensive progress tracking system that adapts to different environments. This system helps users understand the status of time-consuming operations like running multiple checks or processing large datasets.

```mermaid
classDiagram
    class create_progress_bar {
        +create(name, unit, total, iterable)
    }
    
    class HtmlProgressBar {
        -title: str
        -unit: str
        -iterable: Iterable
        -total: int
        -seconds_passed: int
        -metadata: Dict
        +__iter__()
        +refresh()
        +close()
        +set_postfix(data)
        +update_metadata(data)
    }
    
    class tqdm {
    }
    
    class DummyProgressBar {
        +pb: ProgressBar
        +__enter__()
        +__exit__()
    }
    
    class ProgressBarGroup {
        -register: List[ProgressBar]
        +create(name, unit, total, iterable)
        +create_dummy(name, unit)
        +__enter__()
        +__exit__()
    }
    
    create_progress_bar ..> HtmlProgressBar : creates if in notebook
    create_progress_bar ..> tqdm : creates if in terminal
    ProgressBarGroup o-- HtmlProgressBar : manages
    ProgressBarGroup o-- tqdm : manages
    ProgressBarGroup o-- DummyProgressBar : manages
    DummyProgressBar o-- HtmlProgressBar : contains
    DummyProgressBar o-- tqdm : contains
```

Sources: [deepchecks/utils/ipython.py:132-434]()

### Progress Bar Components

The progress tracking system consists of several key components:

1. **`create_progress_bar`**: A factory function that creates the appropriate progress bar type based on the execution environment
   - Returns `HtmlProgressBar` in notebook environments (detected via `is_zmq_interactive_shell()`)
   - Returns `tqdm.tqdm` in terminal environments

2. **`HtmlProgressBar`**: A custom progress bar implementation for notebook environments
   - Uses HTML `<progress>` element for visual representation
   - Provides metadata display, timing information, and completion percentage
   - Implements the iterator protocol to track progress through iteration

3. **`DummyProgressBar`**: A simplified progress bar for single-step operations
   - Creates a progress bar with a single step that completes immediately
   - Useful for providing visual consistency when some operations are very quick

4. **`ProgressBarGroup`**: A container for managing multiple progress bars
   - Ensures all progress bars close together when operations complete
   - Provides methods for creating both normal and dummy progress bars
   - Can be used as a context manager to automatically handle progress bar lifecycle

Sources: [deepchecks/utils/ipython.py:132-434]()

### Progress Tracking Workflow

The following sequence diagram illustrates how progress tracking is integrated into typical Deepchecks operations:

```mermaid
sequenceDiagram
    participant User
    participant Suite
    participant ProgressBarGroup
    participant Check
    participant ProgressBar

    User->>Suite: run suite
    Suite->>ProgressBarGroup: create new group
    
    ProgressBarGroup->>ProgressBarGroup: detect environment
    
    Suite->>ProgressBarGroup: create progress bar for suite
    ProgressBarGroup-->>Suite: return progress bar
    
    loop For each check
        Suite->>ProgressBarGroup: create progress bar for check
        ProgressBarGroup->>ProgressBarGroup: determine appropriate bar type
        alt Notebook environment
            ProgressBarGroup->>ProgressBar: create HTML progress bar
        else Terminal environment
            ProgressBarGroup->>ProgressBar: create tqdm progress bar
        end
        ProgressBarGroup-->>Suite: return progress bar
        Suite->>Check: run with progress bar
        Check->>ProgressBar: update progress during execution
        Check-->>Suite: return results
    end
    
    Suite->>ProgressBarGroup: exit context (closes all bars)
    Suite-->>User: return results
```

Sources: [deepchecks/utils/ipython.py:303-434]()

## Integration with Deepchecks Core

The environment detection and progress tracking systems integrate with the core Deepchecks functionality to provide a seamless user experience. When running checks and suites, the system automatically creates appropriate progress bars based on the execution environment.

### Environment-Specific Adaptations

Deepchecks adapts its behavior in several ways based on the detected environment:

1. **Visualization Selection**: Chooses the most appropriate visualization method for results
   - In notebooks: Uses interactive HTML/JavaScript visualizations
   - In terminal: Uses text-based representations
   - In headless environments: Relies on data structures without visualization

2. **Progress Tracking**: Selects the appropriate progress bar implementation
   - In notebooks: Uses `HtmlProgressBar` with rich styling
   - In terminal: Uses `tqdm` with ASCII formatting
   - Disabled based on verbosity settings

3. **Error Handling**: Adapts error reporting based on environment
   - In interactive environments: Provides rich error output
   - In non-interactive environments: Ensures errors are properly logged

Sources: [deepchecks/utils/ipython.py:303-346]()

## Usage Examples

### Creating Progress Bars

To create progress bars within Deepchecks code:

```python
# Creating a standard progress bar
progress_bar = create_progress_bar(
    name="Processing dataset",
    unit="samples",
    total=len(dataset)
)

# Using the progress bar in a loop
for item in progress_bar:
    # Process item
    process(item)
```

### Using Progress Bar Groups

For managing multiple progress bars together:

```python
# Create a progress bar group
with ProgressBarGroup() as pbg:
    # Create multiple progress bars
    suite_progress = pbg.create(
        name="Suite execution",
        unit="checks",
        total=len(checks)
    )
    
    # Create a dummy progress bar for a quick operation
    with pbg.create_dummy(name="Loading model"):
        model = load_model()
    
    # Use the main progress bar
    for check in suite_progress:
        run_check(check)
```

Sources: [deepchecks/utils/ipython.py:369-434]()

## Testing Environment Detection

The codebase includes tests for the environment detection and progress tracking systems, ensuring they behave correctly across different environments. These tests use mocking to simulate different environments without requiring actual environment changes.

Sources: [tests/utils/test_ipython.py:1-47]()

---

# Page: Tabular Module

# Tabular Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/checks.py](deepchecks/checks.py)
- [deepchecks/tabular/checks/__init__.py](deepchecks/tabular/checks/__init__.py)
- [deepchecks/tabular/checks/train_test_validation/__init__.py](deepchecks/tabular/checks/train_test_validation/__init__.py)
- [deepchecks/tabular/context.py](deepchecks/tabular/context.py)
- [deepchecks/tabular/dataset.py](deepchecks/tabular/dataset.py)
- [deepchecks/tabular/deprecation_warnings.py](deepchecks/tabular/deprecation_warnings.py)
- [deepchecks/tabular/metric_utils/scorers.py](deepchecks/tabular/metric_utils/scorers.py)
- [deepchecks/tabular/suites/default_suites.py](deepchecks/tabular/suites/default_suites.py)
- [deepchecks/tabular/utils/validation.py](deepchecks/tabular/utils/validation.py)
- [deepchecks/vision/deprecation_warnings.py](deepchecks/vision/deprecation_warnings.py)
- [docs/source/checks/tabular/train_test_validation/plot_multivariate_drift.py](docs/source/checks/tabular/train_test_validation/plot_multivariate_drift.py)
- [tests/base/dataset_test.py](tests/base/dataset_test.py)
- [tests/base/test_tabular_deprecation_warnings.py](tests/base/test_tabular_deprecation_warnings.py)
- [tests/examples_validation.py](tests/examples_validation.py)
- [tests/nlp/checks/model_evaluation/single_dataset_performance_test.py](tests/nlp/checks/model_evaluation/single_dataset_performance_test.py)
- [tests/tabular/conftest.py](tests/tabular/conftest.py)
- [tests/tabular/suites/test_suites.py](tests/tabular/suites/test_suites.py)
- [tests/tabular/test_dummy_model.py](tests/tabular/test_dummy_model.py)
- [tests/utils/metrics_test.py](tests/utils/metrics_test.py)
- [tests/vision/base/test_suite.py](tests/vision/base/test_suite.py)

</details>



The Tabular Module is a core component of Deepchecks, designed specifically for working with tabular data (data structured in rows and columns). It provides a comprehensive framework for validating both data quality and machine learning models that operate on tabular data.

This documentation covers the key components and architecture of the tabular module. For information about other data types, please refer to the [Vision Module](#4) or [NLP Module](#5).

## Architecture Overview

The Tabular Module is built around several key components that work together to provide data and model validation capabilities.

```mermaid
graph TD
    subgraph "Tabular Module Core Components"
        A["Dataset"] --> B["Context"]
        C["Checks"] --> D["Suites"]
        B --> C
        
        E["Metrics & Scorers"] --> C
        F["Task Types"] --> B
        G["Feature Importance"] --> B
    end
    
    subgraph "Check Categories"
        C --> H["Data Integrity Checks"]
        C --> I["Train-Test Validation Checks"]
        C --> J["Model Evaluation Checks"]
    end
    
    subgraph "External Components"
        K["ML Models"] --> B
        L["Pandas DataFrames"] --> A
    end
```

The module centers around the `Dataset` and `Context` classes that manage data and execution context respectively. Checks and Suites are the validation tools that analyze different aspects of data and models, using various metrics and scorers.

Sources: [deepchecks/tabular/dataset.py](https://github.com/deepchecks/deepchecks), [deepchecks/tabular/context.py](https://github.com/deepchecks/deepchecks), [deepchecks/tabular/suites/default_suites.py](https://github.com/deepchecks/deepchecks)

## Dataset Class

The `Dataset` class is a fundamental data container in the Tabular Module. It wraps pandas DataFrames and adds ML-specific metadata.

```mermaid
classDiagram
    class Dataset {
        +DataFrame data
        +List[Hashable] features
        +List[Hashable] cat_features
        +List[Hashable] numerical_features
        +Hashable label_name
        +Optional[TaskType] label_type
        +Optional[Hashable] index_name
        +Optional[Hashable] datetime_name
        +copy(new_data)
        +sample(n_samples)
        +train_test_split()
        +from_numpy()
        +cast_to_dataset()
    }
```

### Key Features

- **Data Wrapping**: Stores a pandas DataFrame with additional metadata
- **Feature Classification**: Manages lists of features, categorical features, and numerical features
- **Data Handling**: Provides methods for copying, sampling, and splitting data
- **Type Inference**: Can automatically infer categorical features and task type
- **Special Columns**: Supports designation of label, index, and datetime columns

### Initialization

The `Dataset` class can be initialized with a pandas DataFrame and various parameters to specify columns roles and types:

```python
Dataset(df, 
        label=None,  # Label column name or Series
        features=None,  # List of feature column names
        cat_features=None,  # List of categorical feature names
        index_name=None,  # Index column name
        datetime_name=None,  # Date/time column name
        label_type=None)  # Task type: 'binary', 'multiclass', or 'regression'
```

Sources: [deepchecks/tabular/dataset.py:39-442](https://github.com/deepchecks/deepchecks), [tests/base/dataset_test.py:25-79](https://github.com/deepchecks/deepchecks)

## Context Class

The `Context` class manages the execution environment for checks and suites. It holds datasets, models, and related properties, ensuring they're compatible and properly validated.

```mermaid
classDiagram
    class Context {
        +Dataset train
        +Dataset test
        +BasicModel model
        +TaskType task_type
        +List model_classes
        +List observed_classes
        +Series feature_importance
        +validate_model()
        +assert_classification_task()
        +assert_regression_task()
        +get_scorers()
        +get_single_scorer()
    }
    
    class _DummyModel {
        +DataFrame predictions
        +DataFrame probas
        +predict()
        +predict_proba()
    }
    
    Context --> _DummyModel: Creates if needed
```

### Key Responsibilities

- **Data Management**: Holds train and test datasets
- **Model Access**: Provides validated access to the model
- **Task Inference**: Determines task type (classification/regression)
- **Model Evaluation**: Provides scorers for model performance evaluation
- **Validation**: Ensures compatibility between datasets and models

### Dummy Model Support

The `Context` includes a `_DummyModel` class that enables working with pre-calculated predictions and probabilities instead of an actual model object.

Sources: [deepchecks/tabular/context.py:11-411](https://github.com/deepchecks/deepchecks), [tests/tabular/test_dummy_model.py:30-230](https://github.com/deepchecks/deepchecks)

## Checks and Suites

Checks and Suites are the primary validation tools in the Tabular Module.

### Check Categories

```mermaid
graph TD
    subgraph "Tabular Checks"
        A["BaseCheck"] --> B["SingleDatasetCheck"]
        A --> C["TrainTestCheck"]
        A --> D["ModelOnlyCheck"]
        
        B --> E["Data Integrity Checks"]
        C --> F["Train-Test Validation Checks"]
        D --> G["Model Evaluation Checks"]
        
        E --> E1["IsSingleValue"]
        E --> E2["MixedNulls"]
        E --> E3["DataDuplicates"]
        E --> E4["StringMismatch"]
        
        F --> F1["FeatureDrift"]
        F --> F2["LabelDrift"]
        F --> F3["MultivariateDrift"]
        F --> F4["NewLabelTrainTest"]
        
        G --> G1["TrainTestPerformance"]
        G --> G2["RocReport"]
        G --> G3["SimpleModelComparison"]
        G --> G4["WeakSegmentsPerformance"]
    end
```

### Default Suites

The Tabular Module provides several pre-built suites for common validation scenarios:

1. **Data Integrity Suite**: Detects integrity issues within a single dataset
2. **Train Test Validation Suite**: Validates the correctness of train-test split
3. **Model Evaluation Suite**: Evaluates model performance across metrics and segments
4. **Production Suite**: Combines critical checks for production models
5. **Full Suite**: Comprehensive validation with all default checks

Each suite can be customized by modifying its checks or conditions.

Sources: [deepchecks/tabular/suites/default_suites.py:13-431](https://github.com/deepchecks/deepchecks), [deepchecks/tabular/checks/__init__.py:12-86](https://github.com/deepchecks/deepchecks), [tests/tabular/suites/test_suites.py:11-225](https://github.com/deepchecks/deepchecks)

## Metrics and Scoring

The Tabular Module includes a comprehensive set of metrics and scorers for evaluating model performance.

```mermaid
classDiagram
    class DeepcheckScorer {
        +scorer
        +model_classes
        +observed_classes
        +name
        +run_on_data_and_label()
        +run_on_pred()
        +score_perfect()
        +validate_fitting()
    }
    
    class TaskType {
        <<enumeration>>
        BINARY
        MULTICLASS
        REGRESSION
    }
    
    DeepcheckScorer --> TaskType
```

### Scorer Types

The module provides default scorers for different task types:

| Task Type | Default Scorers |
|-----------|----------------|
| Binary Classification | Accuracy, Precision, Recall |
| Multiclass Classification | Accuracy, Precision - Macro Average, Recall - Macro Average |
| Regression | Neg RMSE, Neg MAE, R2 |

Additional scorers include:
- Per-class metrics (F1, Precision, Recall)
- Error rates (False Positive Rate, False Negative Rate)
- AUC and calibration metrics
- Regression error metrics

### Initialization and Usage

Scorers are typically initialized and used through the `Context` class:

```python
# Get default scorers for the current task
scorers = context.get_scorers()

# Get a specific scorer
scorer = context.get_single_scorer()

# Run scorer on model and dataset
score = scorer(model, dataset)
```

Sources: [deepchecks/tabular/metric_utils/scorers.py:11-487](https://github.com/deepchecks/deepchecks), [tests/utils/metrics_test.py:11-230](https://github.com/deepchecks/deepchecks)

## Data Flow and Execution

This diagram illustrates how data and models flow through the Tabular Module during check execution:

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
        Check->>Context: get datasets, model, task_type
        Context->>Dataset: get features, labels
        Context->>Model: predict/predict_proba
        Check->>Check: compute metrics
        Check-->>Suite: return CheckResult
    end
    
    Suite-->>User: return SuiteResult
```

Sources: [deepchecks/tabular/context.py:160-411](https://github.com/deepchecks/deepchecks), [tests/vision/base/test_suite.py:11-285](https://github.com/deepchecks/deepchecks)

## Task Type Detection

The Tabular Module automatically determines whether a dataset represents a binary classification, multiclass classification, or regression task.

Task type detection follows this hierarchy:
1. Use explicitly specified `label_type` if provided
2. Infer from `model_classes` if available
3. Analyze label values to determine task type

| Task Type | Detection Criteria |
|-----------|-------------------|
| Binary | Two unique classes |
| Multiclass | More than two distinct classes |
| Regression | Continuous numeric values |

Sources: [deepchecks/tabular/context.py:235-244](https://github.com/deepchecks/deepchecks), [deepchecks/tabular/dataset.py:486-494](https://github.com/deepchecks/deepchecks)

## Model Integration

The Tabular Module integrates with various ML model types:

- **Scikit-learn** models and compatible APIs
- **XGBoost**, **LightGBM**, and **CatBoost** models
- **Custom models** that implement predict/predict_proba methods
- **Pre-calculated predictions** through the `_DummyModel` interface

Models are validated to ensure:
1. They can predict on the provided datasets
2. Their output format is compatible with the task type
3. When used with probability-based metrics, they provide proper probabilities

Sources: [deepchecks/tabular/context.py:41-159](https://github.com/deepchecks/deepchecks), [deepchecks/tabular/utils/validation.py:11-128](https://github.com/deepchecks/deepchecks)

## Feature Importance

Feature importance plays a key role in several checks. The Tabular Module supports multiple methods for obtaining feature importance:

1. **User-provided** feature importance
2. **Model-based** feature importance (if the model has a feature_importances_ or coef_ attribute)
3. **Permutation-based** feature importance (calculated if other methods are unavailable)

Feature importance is used for:
- Identifying unused features
- Prioritizing features in drift detection
- Visualizing key features in check results

Sources: [deepchecks/tabular/context.py:319-352](https://github.com/deepchecks/deepchecks)

---

# Page: Tabular Dataset and Context

# Tabular Dataset and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/tabular/context.py](deepchecks/tabular/context.py)
- [deepchecks/tabular/dataset.py](deepchecks/tabular/dataset.py)
- [deepchecks/tabular/metric_utils/scorers.py](deepchecks/tabular/metric_utils/scorers.py)
- [deepchecks/tabular/utils/validation.py](deepchecks/tabular/utils/validation.py)
- [tests/base/dataset_test.py](tests/base/dataset_test.py)
- [tests/nlp/checks/model_evaluation/single_dataset_performance_test.py](tests/nlp/checks/model_evaluation/single_dataset_performance_test.py)
- [tests/tabular/conftest.py](tests/tabular/conftest.py)
- [tests/tabular/test_dummy_model.py](tests/tabular/test_dummy_model.py)
- [tests/utils/metrics_test.py](tests/utils/metrics_test.py)

</details>



This document describes the core tabular data handling components in the Deepchecks library: the `Dataset` class and the `Context` class. These classes form the foundation for all tabular data validation capabilities in Deepchecks, enabling seamless interaction with data and models during checks and test executions.

## Overview

The tabular module provides specialized components for working with structured tabular data. At its core, the `Dataset` class encapsulates data along with related metadata, while the `Context` class manages the complete validation environment, coordinating datasets, models, and associated metadata.

```mermaid
flowchart TB
    subgraph "Tabular Module Core Components"
        Dataset["Dataset
        Encapsulates data and metadata"]
        Context["Context
        Manages validation environment"]
        
        Dataset -->|"used by"| Context
        Context -->|"validates"| Model["Model
        ML model to validate"]
        Context -->|"calculates metrics"| Metrics["Metrics
        Performance evaluation"]
    end

    Checks["Checks
    Validation tests"] -->|"use"| Context
    Suites["Suites
    Collections of checks"] -->|"execute"| Checks
```

Sources:
- [deepchecks/tabular/dataset.py:12-35]()
- [deepchecks/tabular/context.py:12-39]()

## Dataset Class

The `Dataset` class wraps pandas DataFrames with ML-related metadata to facilitate validation tasks. It serves as the primary data container for Deepchecks tabular checks.

### Purpose

The primary purposes of the `Dataset` class are:

1. Maintain separation between features, labels, and metadata
2. Provide standardized access to data properties (categorical features, numerical features, etc.)
3. Enable consistent data handling across all checks
4. Facilitate data validation and transformation operations

```mermaid
classDiagram
    class Dataset {
        +DataFrame data
        +List features
        +List cat_features
        +Hashable label_name
        +Hashable index_name
        +Hashable datetime_name
        +TaskType label_type
        +String name
        +copy()
        +sample()
        +has_label()
        +select()
        +train_test_split()
    }
```

Sources:
- [deepchecks/tabular/dataset.py:39-45]()
- [deepchecks/tabular/dataset.py:94-108]()

### Initialization

The `Dataset` class can be initialized with a pandas DataFrame and optional parameters to specify features, labels, and other metadata:

```mermaid
flowchart LR
    A["Input Data"] --> B["Dataset Constructor"]
    B --> C["Dataset Object"]
    
    subgraph "Constructor Parameters"
        D["df: DataFrame"]
        E["label: column name/Series/DataFrame/ndarray"]
        F["features: column names"]
        G["cat_features: categorical columns"]
        H["index_name: index column"]
        I["datetime_name: datetime column"]
        J["label_type: task type"]
    end
    
    D & E & F & G & H & I & J --> B
```

Sources:
- [deepchecks/tabular/dataset.py:47-126]()
- [deepchecks/tabular/dataset.py:109-296]()

### Key Properties and Methods

#### Properties

| Property | Description |
| --- | --- |
| `data` | The underlying pandas DataFrame |
| `features` | List of feature column names |
| `cat_features` | List of categorical feature column names |
| `numerical_features` | List of numerical feature column names |
| `label_name` | Name of the label column |
| `label_col` | The label column as a pandas Series |
| `features_columns` | The feature columns as a pandas DataFrame |
| `datetime_col` | The datetime column as a pandas Series |
| `index_col` | The index column as a pandas Series |
| `n_samples` | Number of samples in the dataset |
| `label_type` | Type of the task (binary/multiclass/regression) |

#### Methods

| Method | Description |
| --- | --- |
| `copy(new_data)` | Create a copy of dataset with new data |
| `sample(n_samples, replace, random_state)` | Sample n rows from the dataset |
| `is_categorical(col_name)` | Check if column is categorical |
| `select(columns, ignore_columns)` | Filter dataset by columns |
| `train_test_split(train_size, test_size, ...)` | Split dataset into train and test sets |
| `drop_na_labels()` | Remove samples with missing labels |
| `cast_to_dataset(obj)` | Cast an object to a Dataset |

Sources:
- [deepchecks/tabular/dataset.py:410-412]() - `data` property
- [deepchecks/tabular/dataset.py:414-442]() - `copy` method
- [deepchecks/tabular/dataset.py:443-465]() - `sample` method
- [deepchecks/tabular/dataset.py:467-472]() - `drop_na_labels` method
- [deepchecks/tabular/dataset.py:581-595]() - `is_categorical` method
- [deepchecks/tabular/dataset.py:496-537]() - `train_test_split` method

### Static Factory Methods

The `Dataset` class provides static methods to create datasets from different data sources:

| Method | Description |
| --- | --- |
| `from_numpy(*args, columns, label_name, **kwargs)` | Create Dataset from numpy arrays |

Sources:
- [deepchecks/tabular/dataset.py:302-360]() - `from_numpy` method

### Dataset Validation and Inference

The `Dataset` class provides functionality to:

1. Infer categorical features from data
2. Validate data consistency
3. Handle missing values
4. Share metadata between datasets

Sources:
- [deepchecks/tabular/dataset.py:539-577]() - `_infer_categorical_features` method

## Context Class

The `Context` class coordinates the validation environment, managing datasets, model, and metadata. It serves as the central hub for running checks and suites.

### Purpose

The primary purposes of the `Context` class are:

1. Validate that datasets and model are compatible
2. Provide consistent access to datasets, model, and metadata
3. Handle task type inference
4. Calculate and provide feature importance
5. Create and validate scorers for model evaluation

```mermaid
classDiagram
    class Context {
        +Dataset train
        +Dataset test
        +BasicModel model
        +TaskType task_type
        +Series feature_importance
        +model_classes
        +observed_classes
        +get_scorers()
        +assert_classification_task()
        +assert_regression_task()
        +have_test()
    }
    
    Context --> Dataset : has train
    Context --> Dataset : has test
    Context --> BasicModel : has model
```

Sources:
- [deepchecks/tabular/context.py:160-174]()
- [deepchecks/tabular/context.py:175-274]()

### Initialization

The `Context` class is initialized with train/test datasets and model, along with optional parameters:

```mermaid
flowchart LR
    A["Input Data"] --> B["Context Constructor"]
    B --> C["Context Object"]
    
    subgraph "Constructor Parameters"
        D["train: Dataset/DataFrame"]
        E["test: Dataset/DataFrame"]
        F["model: ML model"]
        G["feature_importance: Series"]
        H["y_pred_train/test: ndarray"]
        I["y_proba_train/test: ndarray"]
        J["model_classes: List"]
    end
    
    D & E & F & G & H & I & J --> B
```

Sources:
- [deepchecks/tabular/context.py:175-274]()

### Dummy Model Support

The `Context` class supports creating a "dummy model" when only predictions are provided instead of a full model. This is implemented through the `_DummyModel` class:

```mermaid
classDiagram
    class _DummyModel {
        +DataFrame feature_df_list
        +DataFrame predictions
        +DataFrame proba
        +bool validate_data_on_predict
        +predict(data)
        +predict_proba(data)
    }
    Context --> _DummyModel : creates if needed
```

Sources:
- [deepchecks/tabular/context.py:41-159]()

### Key Properties and Methods

#### Properties

| Property | Description |
| --- | --- |
| `model` | The ML model (validated) |
| `model_classes` | Ordered list of possible label classes |
| `observed_classes` | Observed classes in train and test data |
| `model_name` | Name of the model |
| `task_type` | Type of ML task (binary/multiclass/regression) |
| `feature_importance` | Feature importance as a pandas Series |
| `feature_importance_type` | Type of feature importance calculated |

#### Methods

| Method | Description |
| --- | --- |
| `have_test()` | Check if test dataset is defined |
| `assert_classification_task()` | Assert task type is classification |
| `assert_regression_task()` | Assert task type is regression |
| `get_scorers(scorers, use_avg_defaults)` | Get initialized scorers |
| `get_single_scorer(scorer, use_avg_defaults)` | Get a single initialized scorer |

Sources:
- [deepchecks/tabular/context.py:278-352]() - Properties
- [deepchecks/tabular/context.py:353-411]() - Methods

## How Dataset and Context Work Together

The following diagram illustrates how the `Dataset` and `Context` classes interact during check execution:

```mermaid
sequenceDiagram
    participant User
    participant Check as Check/Suite
    participant Context
    participant Dataset
    participant Model
    participant Metrics

    User->>Check: run(train_dataset, test_dataset, model)
    Check->>Context: create(train_dataset, test_dataset, model)
    Context->>Dataset: validate datasets
    Context->>Model: validate model
    Context->>Context: infer task type
    
    Check->>Context: get data and properties
    Context->>Dataset: get features, labels
    Context->>Model: get predictions
    
    Check->>Context: get_scorers()
    Context->>Metrics: initialize scorers
    Metrics->>Context: return scorers
    
    Check->>Check: compute check-specific logic
    Check->>User: return CheckResult
```

Sources:
- [deepchecks/tabular/context.py:175-274]()
- [deepchecks/tabular/metric_utils/scorers.py:189-411]()

## Model and Data Validation

The Context class performs several validations to ensure that checks can run properly:

1. Dataset validation - ensuring train and test datasets are compatible
2. Model validation - ensuring the model can predict on the dataset
3. Task type inference - determining whether the problem is classification or regression
4. Classes inference - determining model classes for classification problems

### Task Type and Classes Inference

Context infers task type and model classes through a series of steps:

```mermaid
flowchart TD
    A["Start"] --> B{"Label type provided?"}
    B -->|"Yes"| C["Use provided label type"]
    B -->|"No"| D{"Model classes available?"}
    D -->|"Yes"| E["Infer from model classes count"]
    D -->|"No"| F["Get all labels from datasets and predictions"]
    F --> G["Infer task type from labels"]
    
    E & G --> H["Determine observed classes"]
    C --> I["Continue with context initialization"]
    H --> I
```

Sources:
- [deepchecks/tabular/context.py:232-244]()
- [deepchecks/tabular/context.py:290-308]()

## Performance Evaluation with Scorers

The Context class provides methods to get and initialize scorers for model evaluation. It uses the `DeepcheckScorer` class to wrap sklearn scorers with additional functionality:

```mermaid
classDiagram
    class DeepcheckScorer {
        +Any scorer
        +List model_classes
        +List observed_classes
        +String name
        +bool _is_proba_scorer
        +__call__(model, dataset)
        +run_on_data_and_label(model, data, label_col)
        +run_on_pred(y_true, y_pred, y_proba)
        +score_perfect(dataset)
        +validate_fitting(model, dataset)
    }
    
    Context --> DeepcheckScorer : creates
```

Sources:
- [deepchecks/tabular/metric_utils/scorers.py:189-411]()
- [deepchecks/tabular/context.py:367-411]()

## Common Patterns and Usage

The `Dataset` and `Context` classes are typically used together in the following pattern:

1. Create `Dataset` instances from pandas DataFrames
2. Pass datasets and model to a check or suite
3. Internally, a `Context` is created to manage the environment
4. Checks use the `Context` to access data and model in a standardized way

```python
# Example usage
from deepchecks.tabular import Dataset
from deepchecks.tabular.checks import SomeCheck

# Create datasets
train_ds = Dataset(train_df, label='target', cat_features=['cat1', 'cat2'])
test_ds = Dataset(test_df, label='target', cat_features=['cat1', 'cat2'])

# Run a check
check = SomeCheck()
result = check.run(train_dataset=train_ds, test_dataset=test_ds, model=model)
```

## Implementation Details

### Handling Different ML Frameworks

The `Context` class supports different ML frameworks by creating appropriate wrappers for model prediction:

```mermaid
flowchart TD
    A["Context with Datasets and Model"] --> B{"Model type"}
    B -->|"scikit-learn"| C["Use directly"]
    B -->|"static predictions only"| D["Create _DummyModel"]
    
    D --> E["Map input data to static predictions"]
    
    C & E --> F["Allow checks to use model.predict()"]
```

Sources:
- [deepchecks/tabular/context.py:41-159]()

### Task Type Inference and Model Classes

The `Context` class infers the task type and model classes through a hierarchical process:

1. Use provided `label_type` if available
2. Infer from model classes if available
3. Analyze the distribution of labels in the data

Sources:
- [deepchecks/tabular/context.py:232-244]()
- [deepchecks/tabular/context.py:290-308]()

### Feature Importance Calculation

The `Context` class can calculate feature importance for models that don't provide it natively:

```mermaid
flowchart TD
    A["Request feature_importance"] --> B{"Already calculated?"}
    B -->|"Yes"| C["Return cached value"]
    B -->|"No"| D{"Feature importance provided?"}
    D -->|"Yes"| E["Return provided value"]
    D -->|"No"| F{"Model has feature_importances_?"}
    F -->|"Yes"| G["Use model's feature importance"]
    F -->|"No"| H["Calculate permutation importance"]
    
    G & H & E --> I["Cache and return result"]
    C --> J["Return feature importance"]
    I --> J
```

Sources:
- [deepchecks/tabular/context.py:315-351]()

---

# Page: Tabular Checks and Suites

# Tabular Checks and Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/checks.py](deepchecks/checks.py)
- [deepchecks/core/check_utils/class_performance_utils.py](deepchecks/core/check_utils/class_performance_utils.py)
- [deepchecks/tabular/checks/__init__.py](deepchecks/tabular/checks/__init__.py)
- [deepchecks/tabular/checks/model_evaluation/multi_model_performance_report.py](deepchecks/tabular/checks/model_evaluation/multi_model_performance_report.py)
- [deepchecks/tabular/checks/model_evaluation/simple_model_comparison.py](deepchecks/tabular/checks/model_evaluation/simple_model_comparison.py)
- [deepchecks/tabular/checks/model_evaluation/single_dataset_performance.py](deepchecks/tabular/checks/model_evaluation/single_dataset_performance.py)
- [deepchecks/tabular/checks/model_evaluation/train_test_performance.py](deepchecks/tabular/checks/model_evaluation/train_test_performance.py)
- [deepchecks/tabular/checks/train_test_validation/__init__.py](deepchecks/tabular/checks/train_test_validation/__init__.py)
- [deepchecks/tabular/deprecation_warnings.py](deepchecks/tabular/deprecation_warnings.py)
- [deepchecks/tabular/metric_utils/__init__.py](deepchecks/tabular/metric_utils/__init__.py)
- [deepchecks/tabular/suites/default_suites.py](deepchecks/tabular/suites/default_suites.py)
- [deepchecks/vision/deprecation_warnings.py](deepchecks/vision/deprecation_warnings.py)
- [docs/source/checks/tabular/train_test_validation/plot_multivariate_drift.py](docs/source/checks/tabular/train_test_validation/plot_multivariate_drift.py)
- [tests/base/test_tabular_deprecation_warnings.py](tests/base/test_tabular_deprecation_warnings.py)
- [tests/examples_validation.py](tests/examples_validation.py)
- [tests/tabular/checks/model_evaluation/simple_model_comparison_test.py](tests/tabular/checks/model_evaluation/simple_model_comparison_test.py)
- [tests/tabular/checks/model_evaluation/single_dataset_performance_test.py](tests/tabular/checks/model_evaluation/single_dataset_performance_test.py)
- [tests/tabular/checks/model_evaluation/train_test_performance_test.py](tests/tabular/checks/model_evaluation/train_test_performance_test.py)
- [tests/tabular/suites/test_suites.py](tests/tabular/suites/test_suites.py)
- [tests/vision/base/test_suite.py](tests/vision/base/test_suite.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the tabular checks and suites in the Deepchecks library. Tabular checks are the foundational components for validating tabular data and models, helping users identify data quality issues, validate train-test splits, and evaluate model performance. Suites are organized collections of checks designed for specific validation scenarios.

For information about the Tabular Dataset and Context classes that these checks operate on, see [Tabular Dataset and Context](#3.1).

## Check Architecture

Deepchecks tabular checks follow a hierarchical structure with different types of checks designed for specific validation scenarios.

```mermaid
graph TD
    subgraph "Tabular Check Architecture"
        A["BaseCheck"] --> B["SingleDatasetCheck"]
        A --> C["TrainTestCheck"]
        A --> D["ModelOnlyCheck"]
        
        B --> B1["run(dataset, model)"]
        C --> C1["run(train_dataset, test_dataset, model)"]
        D --> D1["run(model)"]
        
        B1 & C1 & D1 --> E["CheckResult"]
        E --> F["Conditions"]
        F --> G["ConditionResult"]
    end
```

Sources:
- [deepchecks/tabular/checks/__init__.py:13-87]()
- [deepchecks/tabular/checks/model_evaluation/single_dataset_performance.py:35-60]()

### Check Types

Tabular checks are categorized into three main types:

1. **SingleDatasetCheck**: Validates a single dataset for integrity and quality issues.
2. **TrainTestCheck**: Compares train and test datasets to identify distribution shifts, leakage, and more.
3. **ModelOnlyCheck**: Evaluates models without requiring datasets.

## Types of Tabular Checks

Deepchecks organizes its tabular checks into three functional categories:

```mermaid
graph TD
    subgraph "Tabular Checks Categories"
        A["Tabular Checks"] --> B["Data Integrity"]
        A --> C["Train-Test Validation"]
        A --> D["Model Evaluation"]
        
        B --> B1["MixedNulls"]
        B --> B2["StringMismatch"]
        B --> B3["DataDuplicates"]
        B --> B4["ConflictingLabels"]
        B --> B5["OutlierSampleDetection"]
        
        C --> C1["FeatureDrift"]
        C --> C2["LabelDrift"]
        C --> C3["MultivariateDrift"]
        C --> C4["IndexTrainTestLeakage"]
        C --> C5["FeatureLabelCorrelationChange"]
        
        D --> D1["SimpleModelComparison"]
        D --> D2["ConfusionMatrixReport"]
        D --> D3["RocReport"]
        D --> D4["WeakSegmentsPerformance"]
        D --> D5["TrainTestPerformance"]
    end
```

Sources:
- [deepchecks/tabular/checks/__init__.py:13-87]()
- [deepchecks/tabular/checks/train_test_validation/__init__.py:1-50]()

### Data Integrity Checks

Data Integrity checks validate the quality and consistency of a single dataset, identifying issues like:
- Mixed null types
- String inconsistencies
- Duplicate records
- Conflicting labels (same features with different labels)
- Outliers
- Unexpected feature correlations

### Train-Test Validation Checks

These checks identify problems in the train-test split process, such as:
- Distribution shifts between train and test data
- Data leakage
- New categories or labels appearing only in test data
- Changes in feature-label relationships
- Index overlap or contamination

### Model Evaluation Checks

Model Evaluation checks assess model performance and behavior:
- Performance metrics across datasets
- Comparison against simple baseline models
- Identification of weak segments
- Calibration assessment
- Regression error analysis
- Feature importance and usage

## Tabular Suites

Suites in Deepchecks are collections of related checks designed for specific validation scenarios. The library provides several built-in suites:

```mermaid
graph TD
    subgraph "Tabular Suite Organization"
        A["Suite"] --> B["data_integrity()"]
        A --> C["train_test_validation()"]
        A --> D["model_evaluation()"]
        A --> E["production_suite()"]
        A --> F["full_suite()"]
        
        B --> B1["12 Data Integrity Checks"]
        C --> C1["12 Train-Test Validation Checks"]
        D --> D1["11 Model Evaluation Checks"]
        E --> E1["Selected Checks for Production"]
        F --> F2["Combines model_evaluation, train_test_validation, data_integrity"]
        
        G["Suite Execution"] --> H["run(train_dataset, test_dataset, model)"]
        H --> I["SuiteResult"]
        I --> J["Collection of CheckResults"]
    end
```

Sources:
- [deepchecks/tabular/suites/default_suites.py:11-473]()

### `data_integrity` Suite

This suite detects integrity issues within a single dataset:

```python
def data_integrity(columns=None, ignore_columns=None, n_top_columns=None, 
                   n_samples=None, random_state=42, n_to_show=5, **kwargs) -> Suite:
    # ... (implementation details)
    return Suite(
        'Data Integrity Suite',
        IsSingleValue(**kwargs).add_condition_not_single_value(),
        SpecialCharacters(**kwargs).add_condition_ratio_of_special_characters_less_or_equal(),
        MixedNulls(**kwargs).add_condition_different_nulls_less_equal_to(),
        # ... (10 more checks with default conditions)
    )
```

Source:
- [deepchecks/tabular/suites/default_suites.py:38-131]()

### `train_test_validation` Suite

This suite validates the correctness of train-test split:

```python
def train_test_validation(columns=None, ignore_columns=None, n_top_columns=None,
                          n_samples=None, random_state=42, n_to_show=5, **kwargs) -> Suite:
    # ... (implementation details)
    return Suite(
        'Train Test Validation Suite',
        DatasetsSizeComparison(**kwargs).add_condition_test_train_size_ratio_greater_than(),
        NewLabelTrainTest(**kwargs).add_condition_new_labels_number_less_or_equal(),
        # ... (10 more checks with default conditions)
    )
```

Source:
- [deepchecks/tabular/suites/default_suites.py:134-229]()

### `model_evaluation` Suite

This suite evaluates model performance across various dimensions:

```python
def model_evaluation(alternative_scorers=None, columns=None, ignore_columns=None,
                     n_top_columns=None, n_samples=None, random_state=42, n_to_show=5, **kwargs) -> Suite:
    # ... (implementation details)
    return Suite(
        'Model Evaluation Suite',
        TrainTestPerformance(**kwargs).add_condition_train_test_relative_degradation_less_than(),
        RocReport(**kwargs).add_condition_auc_greater_than(),
        # ... (9 more checks with default conditions)
    )
```

Source:
- [deepchecks/tabular/suites/default_suites.py:232-330]()

### `production_suite`

This suite is specifically designed for testing models in production:

```python
def production_suite(task_type=None, is_comparative=True, alternative_scorers=None,
                     columns=None, ignore_columns=None, n_top_columns=None,
                     n_samples=None, random_state=42, n_to_show=5, **kwargs) -> Suite:
    # ... (implementation details)
    # Dynamically builds a suite based on task_type and is_comparative
    checks = [WeakSegmentsPerformance(**kwargs), PercentOfNulls(**kwargs)]
    # ... (adds more checks based on parameters)
    return Suite('Production Suite', *checks)
```

Source:
- [deepchecks/tabular/suites/default_suites.py:333-462]()

### `full_suite`

This comprehensive suite combines all the other suites:

```python
def full_suite(**kwargs) -> Suite:
    """Create a suite that includes many of the implemented checks, for a quick overview of your model and data."""
    return Suite(
        'Full Suite',
        model_evaluation(**kwargs),
        train_test_validation(**kwargs),
        data_integrity(**kwargs),
    )
```

Source:
- [deepchecks/tabular/suites/default_suites.py:465-473]()

## Using Checks and Suites

### Check Execution Flow

When you run a check or suite, it follows this execution flow:

```mermaid
graph TD
    subgraph "Check and Suite Execution Flow"
        A["User"] --> B["suite.run(train_dataset, test_dataset, model)"]
        B --> C["Create Context"]
        C --> D["For each check"]
        D --> E["check.initialize_run(context)"]
        E --> F["Process data batches"]
        F --> G["check.compute(context)"]
        G --> H["CheckResult"]
        H --> I["Evaluate conditions"]
        I --> J["Add ConditionResults to CheckResult"]
        J --> K["Collect CheckResults into SuiteResult"]
        K --> L["Return SuiteResult to user"]
    end
```

Sources:
- [tests/vision/base/test_suite.py:26-62]()
- [tests/tabular/suites/test_suites.py:54-109]()

### Using Individual Checks

You can import and run individual checks directly:

```python
from deepchecks.tabular.checks import SimpleModelComparison

# Create and configure the check
check = SimpleModelComparison(strategy='most_frequent')

# Add conditions to the check
check.add_condition_gain_greater_than(0.3)

# Run the check
result = check.run(train_dataset=train_ds, test_dataset=test_ds, model=model)

# Display the results
result.show()
```

### Using Built-in Suites

To use a built-in suite:

```python
from deepchecks.tabular.suites import model_evaluation

# Create the suite with optional parameters
suite = model_evaluation(n_samples=10000)

# Run the suite
result = suite.run(train_dataset=train_ds, test_dataset=test_ds, model=model)

# Display the results
result.show()
```

## Key Checks in Detail

### SimpleModelComparison

This check compares your model's performance against a simple baseline model:

```python
class SimpleModelComparison(TrainTestCheck):
    """Compare given model score to simple model score (according to given model type).
    
    Parameters
    ----------
    strategy : str, default: 'most_frequent'
        Strategy to use to generate predictions ['stratified', 'uniform', 'most_frequent', 'tree']
    scorers: Union[Mapping[str, Union[str, Callable]], List[str]], default: None
        Metrics to use for comparison
    max_gain : float , default: 50
        Maximum value for gain calculation
    max_depth : int , default: 3
        Max depth of tree (only for 'tree' strategy)
    n_samples : int , default: 1_000_000
        Number of samples to use
    random_state : int , default: 42
        Random seed
    """
```

Source:
- [deepchecks/tabular/checks/model_evaluation/simple_model_comparison.py:48-138]()

### TrainTestPerformance

This check evaluates model performance on both train and test datasets:

```python
class TrainTestPerformance(TrainTestPerformanceAbstract, TrainTestCheck):
    """Summarize given model performance on the train and test datasets based on selected scorers.
    
    Parameters
    ----------
    scorers: Union[Mapping[str, Union[str, Callable]], List[str]], default: None
        Metrics to evaluate model performance
    n_samples : int , default: 1_000_000
        Number of samples to use
    random_state : int, default: 42
        Random seed
    """
```

Source:
- [deepchecks/tabular/checks/model_evaluation/train_test_performance.py:29-86]()

### SingleDatasetPerformance

This check evaluates model performance on a single dataset:

```python
class SingleDatasetPerformance(SingleDatasetCheck, ReduceMetricClassMixin):
    """Summarize given model performance on the train and test datasets based on selected scorers.
    
    Parameters
    ----------
    scorers: Union[Mapping[str, Union[str, Callable]], List[str]], default: None
        Metrics to evaluate model performance
    n_samples : int , default: 1_000_000
        Number of samples to use
    random_state : int, default: 42
        Random seed
    """
```

Source:
- [deepchecks/tabular/checks/model_evaluation/single_dataset_performance.py:35-60]()

## Adding Conditions to Checks

Most checks support adding conditions to validate specific aspects of the results:

```python
# Example: Add condition to SimpleModelComparison
check = SimpleModelComparison()
check.add_condition_gain_greater_than(min_allowed_gain=0.1)

# Example: Add condition to TrainTestPerformance
check = TrainTestPerformance()
check.add_condition_train_test_relative_degradation_less_than(0.1)
```

Common condition types include:
- Performance thresholds
- Drift thresholds
- Train-test degradation limits
- Model gain requirements (compared to baselines)

Sources:
- [deepchecks/tabular/checks/model_evaluation/simple_model_comparison.py:359-385]()
- [deepchecks/core/check_utils/class_performance_utils.py:28-140]()

## Customizing Suites

You can customize the built-in suites by adding, removing, or modifying checks:

```python
from deepchecks.tabular.suites import model_evaluation
from deepchecks.tabular.checks import SimpleModelComparison

# Create the suite
suite = model_evaluation()

# Add a customized check
suite.add_check(SimpleModelComparison(strategy='tree').add_condition_gain_greater_than(0.5))

# Remove a check
suite.remove_check('Confusion Matrix Report')

# Run the modified suite
result = suite.run(train_dataset=train_ds, test_dataset=test_ds, model=model)
```

Or create a completely custom suite:

```python
from deepchecks.tabular import Suite
from deepchecks.tabular.checks import SimpleModelComparison, RocReport

suite = Suite(
    'My Custom Suite',
    SimpleModelComparison().add_condition_gain_greater_than(0.5),
    RocReport().add_condition_auc_greater_than(0.7)
)
```

## Common Parameters

Most checks and suites accept these common parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `columns` | Columns to check | All except ignored |
| `ignore_columns` | Columns to ignore | None |
| `n_top_columns` | Number of top columns to show | Check-dependent |
| `n_samples` | Number of samples to use | 1,000,000 |
| `random_state` | Random seed | 42 |
| `n_to_show` | Number of top results to show | 5 |
| `scorers` | Metrics to use for evaluation | Task-dependent defaults |

Source:
- [deepchecks/tabular/suites/default_suites.py:79-94]()

## Running Suites on Single Datasets

You can run suites on a single dataset by specifying the `run_single_dataset` parameter:

```python
# Run only on train dataset
result = suite.run(train_dataset=train_ds, test_dataset=test_ds, model=model, run_single_dataset='Train')

# Run only on test dataset
result = suite.run(train_dataset=train_ds, test_dataset=test_ds, model=model, run_single_dataset='Test')
```

This is useful when you want to focus on validating a specific dataset.

Source:
- [tests/tabular/suites/test_suites.py:179-224]()

## Result Visualization

Check and suite results can be visualized or saved:

```python
# Show results in notebook/display
result.show()

# Save results as HTML
result.save_as_html('results.html')

# Access underlying data
check_result_value = result.results[0].value  # Pandas DataFrame
```

Sources:
- [deepchecks/tabular/checks/model_evaluation/simple_model_comparison.py:227-273]()
- [deepchecks/tabular/checks/model_evaluation/train_test_performance.py:110-122]()

---

# Page: Feature Importance and Analysis

# Feature Importance and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/tabular/checks/model_evaluation/unused_features.py](deepchecks/tabular/checks/model_evaluation/unused_features.py)
- [deepchecks/tabular/feature_importance.py](deepchecks/tabular/feature_importance.py)
- [deepchecks/tabular/utils/feature_importance.py](deepchecks/tabular/utils/feature_importance.py)
- [deepchecks/utils/array_math.py](deepchecks/utils/array_math.py)
- [deepchecks/utils/model.py](deepchecks/utils/model.py)
- [deepchecks/utils/validation.py](deepchecks/utils/validation.py)
- [docs/source/checks/tabular/model_evaluation/plot_unused_features.py](docs/source/checks/tabular/model_evaluation/plot_unused_features.py)
- [tests/base/feature_importance_utils_test.py](tests/base/feature_importance_utils_test.py)
- [tests/tabular/checks/model_evaluation/unused_features_test.py](tests/tabular/checks/model_evaluation/unused_features_test.py)
- [tests/utils/test_task_inference.py](tests/utils/test_task_inference.py)

</details>



## Purpose and Scope

This document explains how feature importance is calculated, validated, and utilized in Deepchecks. Feature importance is a crucial component used by many checks to understand model behavior, identify potential issues with the data, and provide insights about feature usage. 

For information about specific checks that utilize feature importance (like the Unused Features check), see [Tabular Checks and Suites](#3.2).

## Feature Importance System Architecture

The feature importance system in Deepchecks consists of several interconnected components:

```mermaid
graph TD
    A["Feature Importance System"] --> B["Calculation Components"]
    A --> C["Validation Components"]
    A --> D["Analysis Components"]
    A --> E["Utility Components"]
    
    B --> F["_calculate_feature_importance"]
    B --> G["_built_in_importance"]
    B --> H["_calc_permutation_importance"]
    
    C --> I["validate_feature_importance"]
    
    D --> J["UnusedFeatures Check"]
    
    E --> K["column_importance_sorter_dict"]
    E --> L["column_importance_sorter_df"]
```

Sources: [deepchecks/tabular/utils/feature_importance.py](), [deepchecks/tabular/feature_importance.py]()

## Feature Importance Calculation

The calculation of feature importance follows a fallback approach, trying different methods until a valid importance measure is found:

```mermaid
flowchart TD
    A["_calculate_feature_importance"] --> B{"force_permutation?"}
    
    B -->|"Yes"| C["Calculate permutation importance"]
    
    B -->|"No"| D{"Is model a Pipeline?"}
    D -->|"Yes"| F["Calculate permutation importance"]
    D -->|"No"| G["Try to get built-in importance"]
    
    G --> H{"Built-in importance\navailable?"}
    H -->|"Yes"| I["Use built-in importance"]
    H -->|"No"| J["Calculate permutation importance"]
    
    C --> K["Normalize and return"]
    F --> K
    I --> K
    J --> K
```

Sources: [deepchecks/tabular/utils/feature_importance.py:115-209]()

### Types of Feature Importance

Deepchecks supports three types of feature importance:

| Type | Source | Description |
|------|--------|-------------|
| `feature_importances_` | Ensemble models | Extracted from models like Random Forests that have this attribute |
| `coef_` | Linear models | Extracted from models like Linear/Logistic Regression that have this attribute |
| `permutation_importance` | Calculated by Deepchecks | Used when model doesn't have built-in importance or when forced |

### Built-in Feature Importance

For models with built-in feature importance, extraction is handled by `_built_in_importance`:

```mermaid
flowchart TD
    A["_built_in_importance"] --> B{"Has feature_importances_?"}
    
    B -->|"Yes"| C["Extract and normalize\nfeature_importances_"]
    B -->|"No"| D{"Has coef_?"}
    
    D -->|"Yes"| E["Extract and normalize\ncoef_"]
    D -->|"No"| F["Return None"]
    
    C --> G["Return importance\nand type"]
    E --> G
    F --> G
```

Sources: [deepchecks/tabular/utils/feature_importance.py:212-232]()

### Permutation Feature Importance

When models don't have built-in feature importance, Deepchecks calculates permutation importance:

```mermaid
flowchart TD
    A["_calc_permutation_importance"] --> B["Sample the dataset"]
    B --> C["Estimate calculation time"]
    
    C --> D{"Exceeds timeout?"}
    D -->|"Yes"| E["Raise DeepchecksTimeoutError"]
    D -->|"No"| F["For each feature"]
    
    F --> G["Shuffle feature values"]
    G --> H["Measure performance decrease"]
    H --> I["Calculate importance\nbased on decrease"]
    
    I --> J["Apply significance mask\nif requested"]
    J --> K["Normalize and return"]
```

This technique works by:
1. Sampling the dataset to manage computation time
2. For each feature, shuffling its values and measuring the decrease in model performance
3. The greater the performance decrease, the more important the feature

Sources: [deepchecks/tabular/utils/feature_importance.py:235-349]()

## Feature Importance Validation

Before using feature importance, Deepchecks validates it through the `validate_feature_importance` function:

```mermaid
flowchart TD
    A["validate_feature_importance"] --> B{"Is pandas Series?"}
    B -->|"No"| C["Raise error:\nMust be Series"]
    
    B -->|"Yes"| D{"Index matches\nfeature names?"}
    D -->|"No"| E["Raise error:\nIndex must match features"]
    
    D -->|"Yes"| F{"Contains null values?"}
    F -->|"Yes"| G["Raise error:\nNo null values allowed"]
    
    F -->|"No"| H{"Contains negative values?"}
    H -->|"Yes"| I["Raise error:\nNo negative values allowed"]
    
    H -->|"No"| J{"Sums to 1\n(within tolerance)?"}
    J -->|"No"| K["Warn and normalize"]
    J -->|"Yes"| L["Return validated\nimportance"]
    
    K --> L
```

The validation ensures that feature importance:
- Is a pandas Series with feature names as index
- Contains no null values
- Contains no negative values
- Sums to 1 (with normalization applied if needed)

Sources: [deepchecks/tabular/utils/feature_importance.py:442-456]()

## Public Interface for Feature Importance

Deepchecks provides a public function to calculate feature importance outside of checks and suites:

```python
from deepchecks.tabular.feature_importance import calculate_feature_importance

fi = calculate_feature_importance(
    model=model, 
    dataset=dataset,
    n_repeats=30,  # Number of times to permute a feature
    mask_high_variance_features=False,  # Mask features with high variance in permutation results
    n_samples=10_000,  # Number of samples to use for calculation
    force_permutation=False,  # Force permutation even if built-in importance exists
    random_state=42  # For reproducibility
)
```

This precalculated importance can be provided to checks to avoid recalculation:

```python
from deepchecks.tabular.checks import UnusedFeatures

result = UnusedFeatures().run(dataset, model=model, feature_importance=fi)
```

Sources: [deepchecks/tabular/feature_importance.py:28-122]()

## Feature Analysis: The UnusedFeatures Check

The `UnusedFeatures` check demonstrates how feature importance is used for analysis:

```mermaid
flowchart TD
    A["UnusedFeatures.run_logic"] --> B["Get feature importance from context"]
    B --> C["Calculate PCA-based feature variance"]
    
    C --> D["Create feature DataFrame with\nimportance and variance"]
    D --> E["Calculate ratio to average\nfor each feature"]
    
    E --> F["Find features below\nimportance threshold"]
    F --> G["Sort low-importance features\nby variance"]
    
    G --> H["Identify high/low variance\nunused features"]
    H --> I["Create visualization comparing\nimportance and variance"]
    
    I --> J["Return results:\n- Used features\n- Unused features (high variance)\n- Unused features (low variance)"]
```

This check:
1. Uses feature importance to identify features with low importance (below `feature_importance_threshold`)
2. Calculates feature variance using PCA decomposition
3. Identifies high-variance unused features (above `feature_variance_threshold`) that might contain information ignored by the model
4. Visualizes the comparison between important features and high-variance unused features

Sources: [deepchecks/tabular/checks/model_evaluation/unused_features.py]()

## Utilities for Feature Importance

Deepchecks includes utilities for working with feature importance:

1. `column_importance_sorter_dict`: Sorts a dictionary of columns by feature importance
2. `column_importance_sorter_df`: Sorts a DataFrame by feature importance

These utilities help prioritize features in visualizations and analysis based on their importance.

Example usage:
```python
# Sort columns in a DataFrame by feature importance
sorted_df = column_importance_sorter_df(df, dataset, feature_importance, n_top=10)
```

Sources: [deepchecks/tabular/utils/feature_importance.py:363-439]()

## Integration with Context

Feature importance is integrated into Deepchecks through the Context class:

```mermaid
flowchart TD
    A["Context"] --> B["Contains dataset, model,\nand task_type"]
    
    B --> C["feature_importance property"]
    C --> D{"Already calculated?"}
    
    D -->|"Yes"| E["Return cached value"]
    D -->|"No"| F["calculate_feature_importance_or_none"]
    
    F --> G["Cache result"]
    G --> E
```

Checks access feature importance through the Context:
```python
# In a check's run_logic method:
feature_importance = context.feature_importance
if feature_importance is None:
    raise DeepchecksValueError('Feature Importance is not available.')
```

This ensures feature importance is calculated only once per context.

Sources: [deepchecks/tabular/utils/feature_importance.py:43-112]()

## Performance Considerations

Calculating permutation feature importance can be time-consuming for large datasets or complex models. To address this, Deepchecks:

1. Provides a timeout parameter to limit calculation time
2. Samples the dataset (default: 10,000 samples)
3. Allows pre-calculating and providing feature importance to checks
4. Caches feature importance in the Context object

When the expected runtime exceeds the timeout, Deepchecks raises a `DeepchecksTimeoutError` instead of running the calculation.

Sources: [deepchecks/tabular/utils/feature_importance.py:314-325]()

---

# Page: Vision Module

# Vision Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/tabular/base_checks.py](deepchecks/tabular/base_checks.py)
- [deepchecks/tabular/model_base.py](deepchecks/tabular/model_base.py)
- [deepchecks/tabular/suite.py](deepchecks/tabular/suite.py)
- [deepchecks/vision/base_checks.py](deepchecks/vision/base_checks.py)
- [deepchecks/vision/context.py](deepchecks/vision/context.py)
- [deepchecks/vision/metrics_utils/detection_precision_recall.py](deepchecks/vision/metrics_utils/detection_precision_recall.py)
- [deepchecks/vision/suite.py](deepchecks/vision/suite.py)
- [deepchecks/vision/utils/vision_properties.py](deepchecks/vision/utils/vision_properties.py)
- [tests/vision/base/test_vision_data.py](tests/vision/base/test_vision_data.py)
- [tests/vision/utils_tests/metrics_test.py](tests/vision/utils_tests/metrics_test.py)

</details>



The Vision Module in Deepchecks provides a comprehensive framework for validating and testing computer vision models and datasets. This module extends the core Deepchecks functionality with specialized components tailored to handle image data, supporting classification, object detection, and semantic segmentation tasks.

## Purpose and Scope

The Vision Module is designed to help data scientists and ML engineers identify and diagnose issues in computer vision datasets and models through automated testing. It enables validation of data quality, model performance, distribution shifts, and more in visual data.

This document covers the architecture, key components, and workflows of the Vision Module. For information about tabular data validation, see [Tabular Module](#3). For text data validation, see [NLP Module](#5).

## Core Concepts

### Task Types

The Vision Module supports three primary computer vision tasks:

```mermaid
graph TD
    A["Vision Tasks"] --> B["Classification"]
    A --> C["Object Detection"]
    A --> D["Semantic Segmentation"]
    
    B --> B1["Single label per image"]
    C --> C1["Multiple bounding boxes with labels"]
    D --> D1["Pixel-level classification"]
```

Sources: [deepchecks/vision/context.py:68-70](), [tests/vision/base/test_vision_data.py:46-49]()

### Data Representation

The module uses the `VisionData` class as the primary container for vision datasets:

```mermaid
classDiagram
    class VisionData {
        batch_loader
        task_type: TaskType
        number_of_images_cached: int
        +init_cache()
        +update_cache()
        +get_observed_classes()
    }
    
    VisionData --> TaskType
    
    class TaskType {
        CLASSIFICATION
        OBJECT_DETECTION
        SEMANTIC_SEGMENTATION
    }
    
    class "Batch Loader" {
        loader
        +__iter__()
        +__next__()
    }
    
    VisionData --> "Batch Loader"
```

Sources: [tests/vision/base/test_vision_data.py:24-25](), [deepchecks/vision/context.py:68-70]()

## Architecture

The Vision Module follows a similar architecture to the core Deepchecks framework, with specialized components for vision tasks:

```mermaid
graph TD
    A["Vision Module"] --> B["VisionData"]
    A --> C["Context"]
    A --> D["Checks"]
    A --> E["Suite"]
    
    subgraph "Check Types"
        D --> F["SingleDatasetCheck"]
        D --> G["TrainTestCheck"]
        D --> H["ModelOnlyCheck"]
    end
    
    B --> I["Dataset Validation"]
    B --> J["Data Caching"]
    
    C --> K["Check Execution"]
    C --> L["Result Processing"]
    
    E --> M["Check Organization"]
    E --> N["Parallel Execution"]
```

Sources: [deepchecks/vision/base_checks.py:23-27](), [deepchecks/vision/context.py:25-35](), [deepchecks/vision/suite.py:30-33]()

### Context

The `Context` class serves as the execution environment for checks, providing access to datasets and managing check execution:

```mermaid
classDiagram
    class Context {
        train: VisionData
        test: VisionData
        task_type: TaskType
        random_state: int
        with_display: bool
        +have_test()
        +assert_task_type()
        +get_data_by_kind()
        +finalize_check_result()
    }
    
    Context --> VisionData : train
    Context --> VisionData : test
    Context --> TaskType
    
    class DatasetKind {
        TRAIN
        TEST
    }
    
    Context ..> DatasetKind : uses
```

Sources: [deepchecks/vision/context.py:11-129]()

## Check Framework

The Vision Module provides three types of checks for different validation scenarios:

### SingleDatasetCheck

Used for validating properties of a single dataset (either train or test), such as class distribution or image properties.

```python
class SingleDatasetCheck(SingleDatasetBaseCheck):
    context_type = Context
    
    def run(self, dataset: VisionData, random_state: int = 42, with_display: bool = True) -> CheckResult:
        # Implementation...
        
    def initialize_run(self, context: Context, dataset_kind: DatasetKind):
        # Optional initialization
        
    def update(self, context: Context, batch: Any, dataset_kind: DatasetKind):
        # Process batch data
        
    def compute(self, context: Context, dataset_kind: DatasetKind) -> CheckResult:
        # Compute final result
```

Sources: [deepchecks/vision/base_checks.py:30-73]()

### TrainTestCheck

Used for comparing properties between train and test datasets, such as distribution drift or label shifts.

```python
class TrainTestCheck(TrainTestBaseCheck):
    context_type = Context
    
    def run(self, train_dataset: VisionData, test_dataset: VisionData,
            random_state: int = 42, with_display: bool = True) -> CheckResult:
        # Implementation...
        
    def initialize_run(self, context: Context):
        # Optional initialization
        
    def update(self, context: Context, batch: Any, dataset_kind: DatasetKind):
        # Process batch data
        
    def compute(self, context: Context) -> CheckResult:
        # Compute final result
```

Sources: [deepchecks/vision/base_checks.py:75-132]()

### ModelOnlyCheck

Used for validating properties of a model without requiring datasets.

```python
class ModelOnlyCheck(ModelOnlyBaseCheck):
    context_type = Context
    
    def run(self, model, random_state: int = 42, with_display: bool = True) -> CheckResult:
        # Implementation...
        
    def initialize_run(self, context: Context):
        # Optional initialization
        
    def compute(self, context: Context) -> CheckResult:
        # Compute final result
```

Sources: [deepchecks/vision/base_checks.py:135-166]()

## Vision Suites

The `Suite` class organizes multiple checks into a coherent test suite, handling their execution and result aggregation:

```mermaid
classDiagram
    class Suite {
        checks: Dict
        name: str
        +run(train_dataset, test_dataset, random_state, with_display, max_samples, run_single_dataset)
        +supported_checks()
        -_update_loop()
    }
    
    Suite --> "many" Check : contains
    Suite --> Context : creates
    Suite --> SuiteResult : produces
    
    class SuiteResult {
        results: List[CheckResult]
        +show()
        +save_as_html()
    }
```

Sources: [deepchecks/vision/suite.py:33-176]()

The execution flow for a suite involves:

1. Creating a Context with the provided datasets
2. Initializing all checks
3. Processing batches of data for both train and test datasets
4. Computing final results for each check
5. Aggregating results into a SuiteResult

## Metrics and Evaluation

The Vision Module provides specialized metrics for different computer vision tasks:

### Object Detection Metrics

For object detection tasks, metrics include:

```mermaid
graph TD
    A["Object Detection Metrics"] --> B["Average Precision (AP)"]
    A --> C["Average Recall (AR)"]
    
    B --> D["AP@0.5 (Pascal VOC style)"]
    B --> E["AP@0.5:0.95 (COCO style)"]
    
    C --> F["AR@1 (top prediction)"]
    C --> G["AR@10 (top 10 predictions)"]
    C --> H["AR@100 (top 100 predictions)"]
    
    B --> I["Area-based metrics"]
    I --> J["AP small"]
    I --> K["AP medium"]
    I --> L["AP large"]
```

Sources: [deepchecks/vision/metrics_utils/detection_precision_recall.py:39-391]()

The `ObjectDetectionAveragePrecision` class calculates metrics following the COCO evaluation protocol:

```python
class ObjectDetectionAveragePrecision(AveragePrecisionRecall, ObjectDetectionMetricMixin):
    """Calculate average precision and recall for object detection.
    
    Parameters:
    - max_dets: Maximum number of detections per class
    - area_range: Slices for small/medium/large buckets
    - return_option: 'ap' for precision, 'ar' for recall, None for all
    """
```

Sources: [deepchecks/vision/metrics_utils/detection_precision_recall.py:380-391](), [tests/vision/utils_tests/metrics_test.py:48-106]()

### Semantic Segmentation Metrics

For semantic segmentation, the module includes:

- Mean Dice coefficient
- Mean IoU (Intersection over Union)
- Per-sample metrics

Sources: [tests/vision/utils_tests/metrics_test.py:108-136]()

## Data Processing and Validation

The `VisionData` class performs extensive validation to ensure images and labels are in the correct format for each task type:

- For classification: Validates image dimensions and label formats
- For object detection: Validates bounding box formats
- For semantic segmentation: Validates segmentation masks

The module automatically handles different input formats and performs appropriate transformations.

Sources: [tests/vision/base/test_vision_data.py:52-251]()

## Vision Properties System

The Vision Module includes a properties system for extracting features from images:

```mermaid
graph TD
    A["Vision Properties"] --> B["Images Properties"]
    A --> C["Labels Properties"]
    A --> D["Predictions Properties"]
    
    B --> E["Image attributes"]
    E --> E1["Brightness"]
    E --> E2["Contrast"]
    E --> E3["Sharpness"]
    
    C --> F["Label distributions"]
    D --> G["Prediction distributions"]
```

Sources: [deepchecks/vision/utils/vision_properties.py:11-108]()

## Integration and Workflow

The typical workflow for using the Vision Module:

```mermaid
sequenceDiagram
    participant User
    participant VisionData
    participant Suite
    participant Context
    participant Checks
    
    User->>VisionData: Create train_dataset
    User->>VisionData: Create test_dataset
    User->>Suite: Create suite with checks
    User->>Suite: Run suite
    
    Suite->>Context: Create context
    Context->>VisionData: Initialize caches
    
    loop For each batch in datasets
        Context->>VisionData: Process batch
        VisionData->>Checks: Update with batch data
    end
    
    Checks->>Suite: Compute results
    Suite->>User: Return SuiteResult
    User->>Suite: Display or save results
```

Sources: [deepchecks/vision/suite.py:42-134](), [deepchecks/vision/base_checks.py:36-59]()

## Comparison with Other Modules

While the Vision Module follows a similar architecture to the Tabular Module, there are some key differences:

| Feature | Vision Module | Tabular Module |
|---------|---------------|----------------|
| Data Container | `VisionData` wrapping batch loaders | `Dataset` wrapping DataFrames |
| Task Types | Classification, Object Detection, Semantic Segmentation | Classification, Regression |
| Batch Processing | Processes data in batches | Processes entire dataset at once |
| Metrics | Specialized vision metrics (AP, AR, IoU) | Statistical and ML metrics |
| Properties | Image-based properties | Feature-based properties |

Sources: [deepchecks/vision/base_checks.py:11-167](), [deepchecks/tabular/base_checks.py:11-169]()

## Conclusion

The Vision Module provides a comprehensive framework for validating computer vision datasets and models. By extending the core Deepchecks functionality with vision-specific components, it enables thorough testing and validation of image data and models across various computer vision tasks.

---

# Page: Vision Data and Context

# Vision Data and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/tabular/base_checks.py](deepchecks/tabular/base_checks.py)
- [deepchecks/tabular/model_base.py](deepchecks/tabular/model_base.py)
- [deepchecks/tabular/suite.py](deepchecks/tabular/suite.py)
- [deepchecks/vision/base_checks.py](deepchecks/vision/base_checks.py)
- [deepchecks/vision/context.py](deepchecks/vision/context.py)
- [deepchecks/vision/suite.py](deepchecks/vision/suite.py)
- [deepchecks/vision/utils/vision_properties.py](deepchecks/vision/utils/vision_properties.py)
- [tests/vision/base/test_vision_data.py](tests/vision/base/test_vision_data.py)

</details>



This document explains the core data structures in the Deepchecks Vision module: `VisionData` and `Context` classes. These classes are the foundation for working with computer vision datasets and models in Deepchecks, enabling validation of images, labels, and model predictions through checks and suites.

For information about Vision module checks, see [Vision Checks and Suites](#4.2). For image processing utilities used by these components, see [Image Processing Utilities](#4.3).

## Overview

The Vision module in Deepchecks provides tools for validating computer vision datasets and models. The two primary components that enable this functionality are:

1. **VisionData** - A wrapper class for vision datasets that standardizes data access and provides caching and validation capabilities.
2. **Context** - A container that holds train and test datasets, manages their compatibility, and facilitates check execution.

These components work together to enable the execution of various checks on vision data and models.

## VisionData Class

`VisionData` is the primary interface for working with vision datasets in Deepchecks. It works with various types of data loaders and standardizes their output format.

### Task Types

`VisionData` supports three main vision task types:

```mermaid
graph TD
    A["TaskType"] --> B["CLASSIFICATION"]
    A --> C["OBJECT_DETECTION"]
    A --> D["SEMANTIC_SEGMENTATION"]
```

Sources: [deepchecks/vision/vision_data.py:24](deepchecks/vision/vision_data.py:24), [tests/vision/base/test_vision_data.py:44-49]()

### Data Format Requirements

`VisionData` has specific requirements for data based on the task type:

| Task Type | Image Format | Label Format | Prediction Format |
|-----------|--------------|--------------|-------------------|
| Classification | 3D array (height, width, channels) with 1 or 3 channels | Single number indicating class | Numeric class ID or array of probabilities |
| Object Detection | 3D array | 2D array with format [class_id, x_min, y_min, width, height] | 2D array with format [x_min, y_min, width, height, confidence, class_id] |
| Semantic Segmentation | 3D array | 2D array matching image dimensions | 2D or 3D array matching image dimensions |

The system performs strict validation of data formats during initialization:

```mermaid
flowchart TD
    A["VisionData initialization"] --> B{"Valid batch format?"}
    B -->|No| C["Raise ValidationError"]
    B -->|Yes| D{"Valid image format?"}
    D -->|No| E["Raise ValidationError"]
    D -->|Yes| F{"Valid label format for task?"}
    F -->|No| G["Raise ValidationError"]
    F -->|Yes| H["Initialize VisionData"]
```

Sources: [tests/vision/base/test_vision_data.py:52-112](), [tests/vision/base/test_vision_data.py:159-201]()

### Caching Mechanism

`VisionData` implements a caching system that stores processed data to enable repeated access without recomputation:

```mermaid
sequenceDiagram
    participant Check
    participant VisionData
    participant BatchLoader
    
    Check->>VisionData: Iterate through data
    VisionData->>BatchLoader: Fetch batch
    BatchLoader-->>VisionData: Return batch
    VisionData->>VisionData: Cache data
    VisionData-->>Check: Provide data
    
    Check->>VisionData: Request cached data
    VisionData-->>Check: Return from cache
```

Sources: [tests/vision/base/test_vision_data.py:114-142](), [deepchecks/vision/base_checks.py:50-55]()

## Context Class

The `Context` class is the container that holds the train and test datasets (as `VisionData` objects) and provides a unified interface for checks to access and validate the data.

### Initialization and Structure

```mermaid
classDiagram
    class Context {
        +train: VisionData
        +test: VisionData
        +task_type: TaskType
        +random_state: int
        +with_display: bool
        +have_test(): bool
        +assert_task_type(TaskType): bool
        +get_data_by_kind(DatasetKind): VisionData
        +finalize_check_result(check_result, check, dataset_kind)
    }
    
    Context "1" --> "1..2" VisionData: contains
```

Sources: [deepchecks/vision/context.py:26-65]()

### Data Validation Flow

The Context class performs several validation steps during initialization:

```mermaid
flowchart TD
    A["Context initialization"] --> B{"At least one dataset provided?"}
    B -->|No| C["Raise DeepchecksValueError"]
    B -->|Yes| D{"Only test dataset?"}
    D -->|Yes| E["Raise DatasetValidationError"]
    D -->|No| F["Initialize train cache"]
    F --> G{"Test dataset provided?"}
    G -->|Yes| H["Validate compatibility"]
    H --> I["Initialize test cache"]
    G -->|No| J["Complete initialization"]
    I --> J
```

Sources: [deepchecks/vision/context.py:38-65]()

## Data Flow Through System

The vision module components interact in a structured way to process data and run checks:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A1["Create VisionData for train dataset"] --> B1["Create VisionData for test dataset"]
        B1 --> C1["Initialize Context with datasets"]
    end
    
    subgraph "Check Execution"
        D1["SingleDatasetCheck or TrainTestCheck"] --> E1["Run check on Context"]
        E1 --> F1["Process batches through Context"]
        F1 --> G1["Cache results in VisionData"]
        G1 --> H1["Compute final check result"]
    end
    
    subgraph "Suite Execution"
        I1["Initialize Suite"] --> J1["Create Context"]
        J1 --> K1["Run checks sequentially"]
        K1 --> L1["Collect results"]
    end
    
    C1 --> D1
    H1 --> I1
```

Sources: [deepchecks/vision/base_checks.py:30-166](), [deepchecks/vision/suite.py:42-176]()

## Check Types and Context Usage

The vision module defines three main types of checks that use the Context in different ways:

```mermaid
classDiagram
    class BaseCheck {
        <<abstract>>
    }
    
    class SingleDatasetCheck {
        +run(dataset: VisionData, random_state, with_display)
        +initialize_run(context, dataset_kind)
        +update(context, batch, dataset_kind)
        +compute(context, dataset_kind)
    }
    
    class TrainTestCheck {
        +run(train_dataset: VisionData, test_dataset: VisionData, random_state, with_display)
        +initialize_run(context)
        +update(context, batch, dataset_kind)
        +compute(context)
    }
    
    class ModelOnlyCheck {
        +run(model, random_state, with_display)
        +initialize_run(context)
        +compute(context)
    }
    
    BaseCheck <|-- SingleDatasetCheck
    BaseCheck <|-- TrainTestCheck
    BaseCheck <|-- ModelOnlyCheck
```

Sources: [deepchecks/vision/base_checks.py:30-166]()

## Batch Processing

Data processing in checks occurs in batches, with a specialized BatchWrapper that standardizes access to batch data:

```mermaid
sequenceDiagram
    participant Check
    participant Context
    participant VisionData
    participant BatchWrapper
    
    Check->>Context: Initialize run
    
    loop For each batch
        Context->>VisionData: Get next batch
        VisionData-->>Context: Return batch
        Context->>BatchWrapper: Wrap batch
        BatchWrapper-->>Context: Return standardized batch
        Context->>VisionData: Update cache with batch
        Context->>Check: Call update with batch
    end
    
    Check->>Check: Compute result
```

Sources: [deepchecks/vision/base_checks.py:49-55](), [deepchecks/vision/base_checks.py:101-115]()

## Example Usage Flow

Here's a high-level overview of how these components are typically used:

```mermaid
sequenceDiagram
    participant User
    participant VisionData
    participant Context
    participant Check
    participant BatchWrapper
    
    User->>VisionData: Create train_dataset
    User->>VisionData: Create test_dataset
    User->>Check: Create check
    
    User->>Check: run(train_dataset, test_dataset)
    Check->>Context: Create with datasets
    Context->>VisionData: Validate and prepare
    
    loop For each batch
        Check->>Context: Get next batch
        Context->>VisionData: Fetch batch
        VisionData-->>Context: Return batch
        Context->>BatchWrapper: Wrap batch
        Context->>Check: update(batch)
    end
    
    Check->>Check: compute()
    Check-->>User: Return CheckResult
```

Sources: [deepchecks/vision/base_checks.py:36-60](), [deepchecks/vision/base_checks.py:84-120]()

## Properties System

`VisionData` can also work with image, label, and prediction properties through the properties system:

```mermaid
flowchart TD
    A["PropertiesInputType"] --> B["IMAGES"]
    A --> C["PARTIAL_IMAGES"]
    A --> D["LABELS"]
    A --> E["PREDICTIONS"]
    
    F["calc_vision_properties()"] --> G["Extract properties from batch"]
    G --> H["Return property dictionary"]
    
    I["validate_properties()"] --> J["Check property definitions"]
    J --> K["Ensure required fields"]
    K --> L["Validate output types"]
```

Sources: [deepchecks/vision/utils/vision_properties.py:22-102]()

## Key Distinctions from Tabular Module

While the Vision module follows a similar structure to the Tabular module, there are important differences:

| Vision Module | Tabular Module | Key Differences |
|---------------|----------------|-----------------|
| VisionData | Dataset | VisionData handles image-specific formats and processing |
| Context | Context | Vision Context specialized for image data validation |
| Batch processing | Full dataset processing | Vision processes data in batches due to memory constraints |
| Caching | Less emphasis on caching | Vision has more extensive caching due to computation demands |

Sources: [deepchecks/vision/base_checks.py:30-166](), [deepchecks/tabular/base_checks.py:38-253]()

## Conclusion

The `VisionData` and `Context` classes form the foundation of the Deepchecks vision module, enabling standardized data handling, validation, and check execution for computer vision tasks. They handle the complexities of different vision task types, ensure data compatibility, and provide efficient processing through batching and caching mechanisms.

---

# Page: Object Detection Metrics

# Object Detection Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/vision/metrics_utils/detection_precision_recall.py](deepchecks/vision/metrics_utils/detection_precision_recall.py)
- [tests/vision/utils_tests/metrics_test.py](tests/vision/utils_tests/metrics_test.py)

</details>



This document describes the object detection metrics implemented in Deepchecks, focusing on precision and recall-based metrics used to evaluate object detection models. These metrics quantify how well a model detects and localizes objects in images.

For metrics related to general vision tasks, see [Vision Module](#4). For image processing utilities that support visualization of detection results, see [Image Processing Utilities](#4.3).

## 1. Core Concepts in Object Detection Evaluation

Object detection involves both localizing objects (providing bounding boxes) and classifying them. Evaluating such models requires metrics that account for both aspects.

### 1.1 Intersection over Union (IoU)

IoU is the fundamental measure of spatial overlap between a predicted bounding box and a ground truth box.

```mermaid
flowchart TD
    subgraph "IoU_Calculation"
        A["Ground Truth Box"] --- C["Intersection"]
        B["Predicted Box"] --- C
        C --- D["IoU = Intersection Area / Union Area"]
    end
```

Sources: [deepchecks/vision/metrics_utils/detection_precision_recall.py:172-172]()

### 1.2 Precision and Recall

In object detection, a prediction is considered a true positive if:
1. It has the correct class
2. Its IoU with a ground truth box exceeds a threshold (typically 0.5, but can vary)

```mermaid
flowchart LR
    A["Detections"] --> B["Match to Ground Truth"]
    B --> C["True Positives"]
    B --> D["False Positives"]
    E["Ground Truth"] --> F["Unmatched = False Negatives"]
    
    subgraph "Metrics"
        G["Precision = TP/(TP+FP)"]
        H["Recall = TP/(TP+FN)"]
    end
```

Sources: [deepchecks/vision/metrics_utils/detection_precision_recall.py:260-291]()

## 2. Average Precision (AP) Implementation

Deepchecks implements the COCO evaluation protocol for Average Precision, which averages precision across multiple recall levels and IoU thresholds.

```mermaid
classDiagram
    class AveragePrecisionRecall {
        +__init__(max_dets, area_range, return_option, average, iou_range)
        +reset()
        +update(output)
        +compute()
        -_group_detections(detected, ground_truth)
        -_evaluate_image(detections, ground_truths, ious)
        -_compute_ap_recall(scores, matched, n_positives)
        +filter_res(res, iou, area, max_dets)
        +get_classes_scores_at(res, iou, area, max_dets)
    }
    
    class ObjectDetectionMetricMixin {
        +calc_pairwise_ious()
        +group_class_detection_label()
        +get_confidences()
        +get_detection_areas()
        +get_labels_areas()
    }
    
    class ObjectDetectionAveragePrecision {
        +__init__(max_dets, area_range, return_option, average, iou_range)
    }
    
    AveragePrecisionRecall <|-- ObjectDetectionAveragePrecision
    ObjectDetectionMetricMixin <|-- ObjectDetectionAveragePrecision
```

Sources: [deepchecks/vision/metrics_utils/detection_precision_recall.py:39-392]()

### 2.1 Key Parameters

The `ObjectDetectionAveragePrecision` class supports several parameters to customize the evaluation:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_dets` | `(1, 10, 100)` | Maximum number of detections per class |
| `area_range` | `(32**2, 96**2)` | Thresholds for small/medium/large object areas |
| `return_option` | `'ap'` | What to return: `'ap'` (average precision), `'ar'` (average recall), or `None` (all) |
| `average` | `'none'` | How to average across classes: `'none'`, `'macro'`, or `'weighted'` |
| `iou_range` | `(0.5, 0.95, 10)` | Range of IoU thresholds to evaluate (min, max, number of points) |

Sources: [deepchecks/vision/metrics_utils/detection_precision_recall.py:56-76]()

### 2.2 Detailed Evaluation Process

The evaluation process follows these steps:

1. Group detections and ground truths by class
2. For each class and image:
   - Sort detections by confidence
   - Match detections to ground truths based on IoU
   - Calculate precision and recall
3. Compute average precision across different IoU thresholds
4. Aggregate results across classes based on the averaging method

```mermaid
flowchart TD
    A["Input: Predictions and Ground Truth"] --> B["Group by Class"]
    B --> C["Sort Detections by Confidence"]
    C --> D["Match Detections to Ground Truth"]
    D --> E["Calculate Precision-Recall Curve"]
    E --> F["Interpolate Precision at Recall Thresholds"]
    F --> G["Average Precision Across IoU Thresholds"]
    G --> H["Average Across Classes"]
    H --> I["Return Results"]

    subgraph "For Each IoU Threshold"
        D
        E
        F
    end

    subgraph "For Each Class"
        B
        C
        G
    end
```

Sources: [deepchecks/vision/metrics_utils/detection_precision_recall.py:186-232](), [deepchecks/vision/metrics_utils/detection_precision_recall.py:259-291]()

## 3. Using Object Detection Metrics

### 3.1 Basic Usage with Ignite

The metrics integrate with the PyTorch Ignite framework, making them easy to use in training or evaluation pipelines:

```python
from deepchecks.vision.metrics_utils.detection_precision_recall import ObjectDetectionAveragePrecision

# Initialize the metric
ap_metric = ObjectDetectionAveragePrecision()

# Attach to an Ignite engine
ap_metric.attach(engine, "average_precision")

# Or use directly with batch data
for batch in dataset:
    predictions = batch['predictions']
    ground_truth = batch['labels']
    ap_metric.update((predictions, ground_truth))

# Get the results
result = ap_metric.compute()
```

Sources: [tests/vision/utils_tests/metrics_test.py:48-53](), [tests/vision/utils_tests/metrics_test.py:63-69]()

### 3.2 Advanced Configuration Examples

Different averaging methods and parameters can significantly change evaluation results:

```python
# Default AP (per-class results)
ap = ObjectDetectionAveragePrecision()

# Macro-averaged AP (average across all classes with equal weights)
ap_macro = ObjectDetectionAveragePrecision(average='macro')

# Weighted-averaged AP (weights classes by their frequency)
ap_weighted = ObjectDetectionAveragePrecision(average='weighted')

# Custom IoU thresholds
ap_custom = ObjectDetectionAveragePrecision(iou_range=(0.4, 0.8, 5))

# Return average recall instead of precision
ar = ObjectDetectionAveragePrecision(return_option='ar')
```

Sources: [tests/vision/utils_tests/metrics_test.py:91-105]()

### 3.3 Filtering and Accessing Results

When using the return_option=None, the result contains detailed information that can be filtered and accessed:

```python
# Get raw results
metric = ObjectDetectionAveragePrecision(return_option=None)
metric.update((predictions, ground_truth))
res = metric.compute()[0]  # Contains 'precision' and 'recall' arrays

# Filter results
ap_50 = metric.get_classes_scores_at(res['precision'], iou=0.5, area='all', max_dets=100)
ap_75 = metric.get_classes_scores_at(res['precision'], iou=0.75, area='all', max_dets=100)
ap_small = metric.get_classes_scores_at(res['precision'], area='small', max_dets=100)
ap_medium = metric.get_classes_scores_at(res['precision'], area='medium', max_dets=100)
ap_large = metric.get_classes_scores_at(res['precision'], area='large', max_dets=100)

# Filter recall results
ar_1 = metric.get_classes_scores_at(res['recall'], area='all', max_dets=1)
ar_10 = metric.get_classes_scores_at(res['recall'], area='all', max_dets=10)
ar_100 = metric.get_classes_scores_at(res['recall'], area='all', max_dets=100)
```

Sources: [tests/vision/utils_tests/metrics_test.py:63-83]()

## 4. Integration with Deepchecks Vision Module

The object detection metrics are part of the broader Deepchecks vision validation framework and are used in various checks:

```mermaid
flowchart LR
    A["Object Detection Model"] --> B["Predictions"]
    C["Ground Truth"] --> D["VisionData"]
    B --> D
    D --> E["Vision Context"]
    E --> F["Object Detection Checks"]
    F --> G["Check Results"]

    subgraph "Metrics"
        H["ObjectDetectionAveragePrecision"]
        I["Other Metrics"]
    end

    F --> H
    H --> G
```

Sources: [deepchecks/vision/metrics_utils/detection_precision_recall.py:380-392]()

The metrics can be accessed either directly or through checks that compute various validation statistics for object detection models.

## 5. Technical Implementation Details

### 5.1 Match Determination

A critical aspect of object detection evaluation is determining which predicted boxes match which ground truth boxes:

```mermaid
flowchart TD
    A["For each detection"] --> B["Find best matching ground truth"]
    B --> C{">= IoU threshold?"}
    C -->|"Yes"| D["Match found"]
    C -->|"No"| E["No match (False Positive)"]
    D --> F["Mark ground truth as matched"]
    F --> G["Continue to next detection"]
    E --> G
```

The implementation uses a greedy matching approach, matching each detection to the ground truth with the highest IoU above the threshold.

Sources: [deepchecks/vision/metrics_utils/detection_precision_recall.py:234-257]()

### 5.2 Area-Based Filtering

Objects are categorized into small, medium, and large based on their pixel area:
- Small: < 32² pixels
- Medium: 32² to 96² pixels 
- Large: > 96² pixels

This allows separate evaluation for different object sizes, which is important as performance often varies with object size.

Sources: [deepchecks/vision/metrics_utils/detection_precision_recall.py:293-301]()

### 5.3 AP Calculation

Average Precision is calculated by:
1. Computing precision-recall curves
2. Making precision monotonically decreasing
3. Interpolating precision at specific recall thresholds
4. Averaging these precision values

This follows the COCO evaluation protocol and provides a comprehensive measure of model performance.

Sources: [deepchecks/vision/metrics_utils/detection_precision_recall.py:259-291]()

---

# Page: Image Processing Utilities

# Image Processing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/vision/utils/image_functions.py](deepchecks/vision/utils/image_functions.py)
- [docs/requirements.txt](docs/requirements.txt)
- [requirements/requirements.txt](requirements/requirements.txt)

</details>



## Purpose and Scope

This document explains the image processing utilities used in the Deepchecks Vision module for visualization and analysis. These utilities provide functionality for converting between image formats, drawing annotations on images (like bounding boxes and segmentation masks), creating thumbnails, and generating heatmap visualizations.

These utilities primarily support the visualization needs of various vision checks within the Deepchecks system, making it easier to understand and debug model behavior in computer vision tasks.

For information about Vision data containers and contexts, see [Vision Data and Context](#4.1). For object detection specific metrics, see [Object Detection Metrics](#4.2).

Sources: [deepchecks/vision/utils/image_functions.py:11-34]()

## Overview of Image Processing Functions

The image processing utilities consist of a collection of functions that work together to support visualization of computer vision data and model results. The diagram below illustrates the main categories of functions and their relationships:

```mermaid
graph TD
    subgraph "Image Processing Utilities"
        A["Format Conversion"] --> B["Visualization"]
        A --> C["Image Manipulation"]
        
        B --> D["draw_bboxes"]
        B --> E["draw_masks"]
        B --> F["draw_image"]
        
        C --> G["crop_image"]
        C --> H["prepare_thumbnail"]
        
        I["Heatmap Generation"] --> J["numpy_grayscale_to_heatmap_figure"]
        I --> K["apply_heatmap_image_properties"]
        
        L["Utility Functions"] --> M["get_font_with_size"]
        L --> N["random_color_dict"]
        
        A --> O["ensure_image"]
    end
```

Sources: [deepchecks/vision/utils/image_functions.py:32-34]()

## Image Format Handling

### ensure_image Function

The `ensure_image` function is a core utility that converts different image formats (NumPy arrays or PIL Images) into a consistent PIL Image format. This creates a standardized format for all other image processing functions to work with.

```mermaid
flowchart TD
    A["ensure_image Input"] --> B{"Input type?"}
    B -->|"PIL.Image.Image"| C["Return as is or copy"]
    B -->|"numpy.ndarray"| D{"Dimensionality?"}
    D -->|"3D (H,W,C)"| E["Convert to PIL Image"]
    D -->|"2D (H,W)"| F["Colorize grayscale"]
    D -->|"Other"| G["Raise ValueError"]
    B -->|"Other"| H["Raise TypeError"]
    E & F --> I["Return PIL Image"]
```

Key behaviors:
- Converts NumPy arrays to PIL Images
- Handles both RGB (3D) and grayscale (2D) arrays
- Optionally copies PIL Images to avoid modifying the original

Sources: [deepchecks/vision/utils/image_functions.py:71-105]()

## Visualization Functions

### Drawing Functions

The visualization functions provide capabilities to annotate images with labels, bounding boxes, and segmentation masks depending on the computer vision task.

#### draw_image

This function serves as the main entry point for creating a visualization of an image with its associated labels. It selects the appropriate drawing function based on the task type.

```mermaid
flowchart TD
    A["draw_image"] --> B{"Has label and\ndraw_label=True?"}
    B -->|"No"| C["Just resize image"]
    B -->|"Yes"| D{"Task Type?"}
    D -->|"OBJECT_DETECTION"| E["draw_bboxes"]
    D -->|"SEMANTIC_SEGMENTATION"| F["draw_masks"]
    E & F & C --> G["prepare_thumbnail"]
    G --> H["Return HTML image tag"]
```

Sources: [deepchecks/vision/utils/image_functions.py:37-68]()

#### draw_bboxes

The `draw_bboxes` function annotates images with bounding boxes for object detection tasks. It supports customization of border width and colors.

Key features:
- Draws rectangles around detected objects
- Adds class labels with appropriate font size
- Supports custom colors per class
- Handles different bounding box notation formats

Sources: [deepchecks/vision/utils/image_functions.py:108-167]()

#### draw_masks

The `draw_masks` function overlays segmentation masks onto images for semantic segmentation tasks. It supports:
- Transparency controls through the alpha parameter
- Custom colors per class
- Automatic random color selection if not specified

Sources: [deepchecks/vision/utils/image_functions.py:170-216]()

### Thumbnail Creation

#### prepare_thumbnail

This function creates HTML image tags containing thumbnails of the given images. It handles:
- Resizing images while maintaining aspect ratio
- Converting to JPEG format
- Optimizing for web display

The function generates an HTML `<img>` tag with the image embedded as a base64-encoded string.

Sources: [deepchecks/vision/utils/image_functions.py:240-281]()

## Heatmap Visualization

Two functions work together to provide heatmap visualization capabilities:

1. `numpy_grayscale_to_heatmap_figure`: Converts grayscale images to Plotly heatmap objects
2. `apply_heatmap_image_properties`: Applies appropriate axis properties to the heatmap figure

These functions are particularly useful for visualizing attention maps, feature activations, or other intensity-based representations.

Sources: [deepchecks/vision/utils/image_functions.py:284-298]()

## Utility Functions

### Image Manipulation

#### crop_image

This function extracts a rectangular region from an image, given the coordinates of the top-left corner and the width and height:

```python
# Example usage
cropped = crop_image(image, x=100, y=50, w=200, h=150)
```

The function handles edge cases where the specified region would exceed the image boundaries.

Sources: [deepchecks/vision/utils/image_functions.py:300-309]()

### Supporting Functions

#### get_font_with_size

This internal utility function dynamically selects an appropriate font size for text to be drawn on images, ensuring the text fits within a desired width. It uses a binary search approach to find the optimal font size.

Sources: [deepchecks/vision/utils/image_functions.py:219-237]()

#### random_color_dict

Creates a dictionary mapping class indices to random RGB color tuples, used for consistent color coding in visualization of multi-class data.

Sources: [deepchecks/vision/utils/image_functions.py:312-314]()

## Workflow: From Raw Images to Visualizations

This diagram illustrates the typical workflow for processing and visualizing images with annotations in Deepchecks:

```mermaid
sequenceDiagram
    participant User
    participant Check as "Vision Check"
    participant Draw as "Drawing Functions"
    participant Format as "Format Handling"
    
    User->>Check: Run check on vision data
    Check->>Draw: draw_image(image, label, task_type)
    alt Object Detection Task
        Draw->>Format: ensure_image(image)
        Format-->>Draw: PIL Image
        Draw->>Draw: draw_bboxes(image, bboxes)
    else Semantic Segmentation Task
        Draw->>Format: ensure_image(image)
        Format-->>Draw: PIL Image
        Draw->>Draw: draw_masks(image, masks)
    end
    Draw->>Draw: prepare_thumbnail(image, size)
    Draw-->>Check: HTML image tag
    Check-->>User: Display visualization in check result
```

This workflow demonstrates how the image processing utilities work together to convert raw image data into informative visualizations that help understand model behavior in computer vision tasks.

Sources: [deepchecks/vision/utils/image_functions.py:37-68](), [deepchecks/vision/utils/image_functions.py:240-281]()

## Dependencies

The image processing utilities rely on several external libraries:

- **PIL (Pillow)**: For image manipulation and drawing
- **NumPy**: For array operations
- **OpenCV (cv2)**: For specific image transformations
- **Plotly**: For heatmap visualizations

These dependencies are managed through the project's requirements files.

Sources: [deepchecks/vision/utils/image_functions.py:11-34](), [requirements/requirements.txt:1-36]()

## Integration with Vision Checks

The image processing utilities are primarily used by vision checks to visualize their results. For example:

- Object detection checks use `draw_bboxes` to show predicted and ground truth bounding boxes
- Segmentation checks use `draw_masks` to overlay predicted and ground truth masks
- Image property checks may use heatmap visualizations to highlight important regions

By providing these visualization capabilities, the utilities make check results more interpretable and actionable for users.

Sources: [deepchecks/vision/utils/image_functions.py:37-68]()

---

# Page: NLP Module

# NLP Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/nlp/context.py](deepchecks/nlp/context.py)
- [deepchecks/nlp/datasets/__init__.py](deepchecks/nlp/datasets/__init__.py)
- [deepchecks/nlp/datasets/classification/just_dance_comment_analysis.py](deepchecks/nlp/datasets/classification/just_dance_comment_analysis.py)
- [deepchecks/nlp/datasets/classification/tweet_emotion.py](deepchecks/nlp/datasets/classification/tweet_emotion.py)
- [deepchecks/nlp/datasets/token_classification/__init__.py](deepchecks/nlp/datasets/token_classification/__init__.py)
- [deepchecks/nlp/datasets/token_classification/scierc_ner.py](deepchecks/nlp/datasets/token_classification/scierc_ner.py)
- [deepchecks/nlp/input_validations.py](deepchecks/nlp/input_validations.py)
- [deepchecks/nlp/text_data.py](deepchecks/nlp/text_data.py)
- [deepchecks/nlp/utils/text_properties.py](deepchecks/nlp/utils/text_properties.py)
- [deepchecks/nlp/utils/text_properties_models.py](deepchecks/nlp/utils/text_properties_models.py)
- [deepchecks/tabular/checks/model_evaluation/boosting_overfit.py](deepchecks/tabular/checks/model_evaluation/boosting_overfit.py)
- [deepchecks/utils/builtin_datasets_utils.py](deepchecks/utils/builtin_datasets_utils.py)
- [deepchecks/utils/gpu_utils.py](deepchecks/utils/gpu_utils.py)
- [docs/source/checks/nlp/train_test_validation/plot_property_drift.py](docs/source/checks/nlp/train_test_validation/plot_property_drift.py)
- [docs/source/nlp/usage_guides/nlp_properties.rst](docs/source/nlp/usage_guides/nlp_properties.rst)
- [requirements/nlp-prop-requirements.txt](requirements/nlp-prop-requirements.txt)
- [tests/nlp/checks/data_integrity/under_annotated_segments_test.py](tests/nlp/checks/data_integrity/under_annotated_segments_test.py)
- [tests/nlp/checks/train_test_validation/property_drift_test.py](tests/nlp/checks/train_test_validation/property_drift_test.py)
- [tests/nlp/conftest.py](tests/nlp/conftest.py)
- [tests/nlp/test_datasets.py](tests/nlp/test_datasets.py)
- [tests/nlp/test_text_data.py](tests/nlp/test_text_data.py)
- [tests/nlp/utils/test_properties.py](tests/nlp/utils/test_properties.py)
- [tests/tabular/checks/model_evaluation/boosting_overfit_test.py](tests/tabular/checks/model_evaluation/boosting_overfit_test.py)

</details>



The Natural Language Processing (NLP) Module in Deepchecks provides functionality for validating and testing NLP datasets and models. It enables users to perform various checks on text data for different NLP tasks and model evaluation stages. This page covers the core components, architecture, and functionality of the NLP module.

For information on specific NLP checks and their usage, see [Data Integrity](5.3), [Train-Test Validation](5.2), and [Model Evaluation](1) pages.

## Module Architecture

```mermaid
graph TD
    subgraph "NLP Module Core Components"
        A["TextData"] --> B["Text Properties"]
        A --> C["Text Embeddings"]
        A --> D["Metadata"]
        
        E["NLP Context"] --> A
        E --> F["Model Interface"]
        
        G["TaskType"] --> A
        G --> E
    end
    
    subgraph "Check System"
        H["BaseCheck"] --> I["SingleDatasetCheck"]
        H --> J["TrainTestCheck"]
        I & J --> K["NLP Checks"]
        K --> L["PropertyDrift"]
        K --> M["UnderAnnotatedSegments"]
        K --> N["Other NLP Checks..."]
    end
    
    E --> K
```

The NLP module architecture consists of data container classes (`TextData`), processing utilities (properties, embeddings), and context management (`NLP Context`) that integrate with Deepchecks' check system.

Sources: [deepchecks/nlp/text_data.py](deepchecks/nlp/text_data.py), [deepchecks/nlp/context.py](deepchecks/nlp/context.py)

## TextData Class

The `TextData` class is the foundational data container for the NLP module, serving as the primary interface for storing and processing text data and related metadata.

```mermaid
classDiagram
    class TextData {
        +text : np.ndarray
        +label : Optional[TTextLabel]
        +task_type : TaskType
        +name : Optional[str]
        +_tokenized_text : Optional[Sequence[Sequence[str]]]
        +_properties : Optional[pd.DataFrame]
        +_embeddings : Optional[np.ndarray]
        +_metadata : Optional[pd.DataFrame]
        +calculate_builtin_properties()
        +calculate_builtin_embeddings()
        +set_properties()
        +set_embeddings()
        +set_metadata()
        +copy()
        +sample()
        +has_label()
    }
```

### Key Features

- **Multiple Task Support**: Supports both text classification (single-label and multi-label) and token classification tasks
- **Text Storage**: Stores raw text and optionally tokenized text for token classification
- **Properties System**: Integrates with the text properties system to calculate and store various text properties
- **Embeddings System**: Supports text embeddings for vector representations of text
- **Metadata Management**: Allows storing and utilizing metadata associated with text samples

### Initialization Examples

```python
# Text classification example
text_data = TextData(
    raw_text=['I think therefore I am', 'I am therefore I think'],
    label=['positive', 'neutral'],
    task_type='text_classification'
)

# Token classification example
text_data = TextData(
    tokenized_text=[['Mary', 'had', 'a', 'little', 'lamb'], 
                    ['Mary', 'lives', 'in', 'London']],
    label=[['B-PER', 'O', 'O', 'O', 'O'], 
           ['B-PER', 'O', 'O', 'B-GEO']],
    task_type='token_classification'
)
```

Sources: [deepchecks/nlp/text_data.py:39-180](deepchecks/nlp/text_data.py:39-180)

## Text Properties System

The Text Properties system extracts and manages measurable attributes from text data, enabling analysis and validation.

```mermaid
graph LR
    subgraph "Text Properties Flow"
        A["TextData"] --> B["calculate_builtin_properties()"]
        B --> C["Property Functions"]
        C --> D["Language Detection"]
        C --> E["Sentiment Analysis"]
        C --> F["Toxicity Classification"]
        C --> G["Text Statistics"]
        B --> H["Properties DataFrame"]
        H --> I["Use in Checks"]
    end
```

### Built-in Properties

The NLP module provides numerous built-in properties that can be calculated for text data:

| Property Name | Type | Description | Default | English Only |
|--------------|------|-------------|---------|---------------|
| Text Length | numeric | Number of characters in the text | Yes | No |
| Average Word Length | numeric | Average number of characters in a word | Yes | No |
| Max Word Length | numeric | Maximum number of characters in a word | Yes | No |
| % Special Characters | numeric | Percentage of special characters | Yes | No |
| % Punctuation | numeric | Percentage of punctuation characters | Yes | No |
| Language | categorical | Language of the text | Yes | No |
| Sentiment | numeric | Sentiment score from -1 (negative) to 1 (positive) | Yes | Yes |
| Subjectivity | numeric | Subjectivity score from 0 (objective) to 1 (subjective) | Yes | Yes |
| Toxicity | numeric | Toxicity measurement from 0 to 1 | Yes | Yes |
| Fluency | numeric | Fluency measurement from 0 to 1 | Yes | Yes |
| Formality | numeric | Formality measurement from 0 to 1 | Yes | Yes |
| Lexical Density | numeric | Ratio of unique words in text | Yes | No |
| Reading Ease | numeric | Flesch reading-ease score | Yes | Yes |
| Average Words Per Sentence | numeric | Average word count per sentence | Yes | No |

*And more non-default properties like URLs Count, Email Addresses Count, etc.*

### Usage Example

```python
# Calculate default properties
text_data.calculate_builtin_properties()

# Calculate specific properties
text_data.calculate_builtin_properties(
    include_properties=['Text Length', 'Language', 'Sentiment']
)

# Include long calculation properties (may take time)
text_data.calculate_builtin_properties(
    include_long_calculation_properties=True
)
```

Sources: [deepchecks/nlp/utils/text_properties.py:11-622](deepchecks/nlp/utils/text_properties.py:11-622), [deepchecks/nlp/text_data.py:411-486](deepchecks/nlp/text_data.py:411-486)

## Text Embeddings System

Text embeddings provide vector representations of text data that can be used for similarity calculations and advanced analysis.

### Built-in Embeddings

The NLP module supports calculating embeddings using:

1. **MiniLM** (default): Sentence transformers model that generates 384-dimensional embeddings
2. **OpenAI**: Ada model that generates embeddings (requires API key)

### Usage Example

```python
# Calculate embeddings using default model (miniLM)
text_data.calculate_builtin_embeddings()

# Calculate using OpenAI (requires API key)
text_data.calculate_builtin_embeddings(model='open_ai')

# Set custom embeddings
text_data.set_embeddings(my_custom_embeddings)
```

Sources: [deepchecks/nlp/text_data.py:298-343](deepchecks/nlp/text_data.py:298-343)

## NLP Context

The `Context` class manages the relationship between datasets, models, and checks, providing a unified interface for running checks on NLP data.

```mermaid
classDiagram
    class Context {
        +train_dataset : TextData
        +test_dataset : Optional[TextData]
        +model : Optional[model]
        +task_type : TaskType
        +model_classes : List
        +observed_classes : List
        +with_display : bool
        +random_state : int
        +assert_task_type()
        +get_scorers()
    }
    
    Context --> TextData : manages
    Context --> "TaskType" : validates
```

### Key Features

- **Dataset Management**: Manages train and test datasets
- **Model Integration**: Integrates with models for prediction and evaluation
- **Task Type Validation**: Ensures datasets and models are compatible
- **Scorers Provision**: Provides appropriate scoring metrics based on the task

### Context Creation Flow

```mermaid
flowchart TD
    A["Initialize Context"] --> B["Validate Datasets"]
    B --> C{"Both Train & Test?"}
    C -->|Yes| D["Validate Compatibility"]
    C -->|No| E["Single Dataset Mode"]
    D --> F["Infer Task Type"]
    E --> F
    F --> G["Create Context Object"]
    G --> H["Validate Model"]
    H --> I["Configure Scorers"]
```

Sources: [deepchecks/nlp/context.py:200-783](deepchecks/nlp/context.py:200-783)

## Task Types

The NLP module supports different task types through the `TaskType` enumeration:

1. **TEXT_CLASSIFICATION**: For single-label and multi-label text classification tasks
   - Single label: Each sample has one label
   - Multi-label: Each sample can have multiple labels

2. **TOKEN_CLASSIFICATION**: For tasks like Named Entity Recognition (NER)
   - Each token in the text has its own label
   - Uses formats like IOB tagging (Inside-Outside-Beginning)

3. **OTHER**: For custom or specialized task types

Task types determine input validation, appropriate metrics, and check behavior.

Sources: [deepchecks/nlp/input_validations.py:68-114](deepchecks/nlp/input_validations.py:68-114)

## Properties Models and Dependencies

The NLP module uses various models and libraries to calculate text properties:

```mermaid
graph TD
    subgraph "Property Calculation Models"
        A["TextBlob"] --> B["Sentiment & Subjectivity"]
        C["FastText"] --> D["Language Detection"]
        E["RoBERTa-Toxicity"] --> F["Toxicity"]
        G["Parrot-Fluency"] --> H["Fluency"]
        I["RoBERTa-Formality"] --> J["Formality"]
        K["NLTK"] --> L["Various Text Statistics"]
    end
```

### Model Caching and Performance

- Supports ONNX optimized models for GPU acceleration
- Provides model caching options to improve performance
- Implements batch processing for efficient property calculation
- Handles language-specific property calculations

Sources: [deepchecks/nlp/utils/text_properties_models.py:28-239](deepchecks/nlp/utils/text_properties_models.py:28-239)

## Check Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Check as NLP Check
    participant Context as NLP Context
    participant TextData
    participant Properties
    participant Model
    
    User->>Check: run(train_dataset, test_dataset, model)
    Check->>Context: initialize(train_dataset, test_dataset, model)
    Context->>TextData: validate
    alt Properties needed
        Check->>TextData: get_properties()
        opt Properties not yet calculated
            TextData->>Properties: calculate_builtin_properties()
        end
        TextData-->>Check: properties
    end
    
    alt Model evaluation needed
        Check->>Context: get_predictions()
        Context->>Model: predict(data)
        Model-->>Context: predictions
        Context-->>Check: predictions
    end
    
    Check->>Check: compute metrics/validations
    Check-->>User: return CheckResult
```

## Built-in Datasets

The NLP module includes several built-in datasets for experimentation and testing:

1. **Tweet Emotion**: Text classification dataset with emotion labels and metadata
2. **Just Dance Comment Analysis**: Multilabel classification for YouTube comments
3. **SciERC NER**: Token classification dataset for scientific named entities

These datasets include pre-calculated properties, embeddings, and model predictions.

Sources: [deepchecks/nlp/datasets/classification/tweet_emotion.py:11-269](deepchecks/nlp/datasets/classification/tweet_emotion.py:11-269)

## Key Checks

The NLP module provides various checks for validating NLP data and models:

### Data Integrity Checks

- **UnderAnnotatedPropertySegments**: Identifies segments with low annotation rates based on properties
- **UnderAnnotatedMetaDataSegments**: Identifies segments with low annotation rates based on metadata

### Train-Test Validation Checks

- **PropertyDrift**: Detects drift in text properties between train and test datasets
- **MetadataDrift**: Detects drift in metadata between train and test datasets

These checks help ensure data quality and identify potential issues in model training and evaluation.

Sources: [tests/nlp/checks/data_integrity/under_annotated_segments_test.py:11-179](tests/nlp/checks/data_integrity/under_annotated_segments_test.py:11-179), [tests/nlp/checks/train_test_validation/property_drift_test.py:11-194](tests/nlp/checks/train_test_validation/property_drift_test.py:11-194)

## Integration with Core Deepchecks

The NLP module integrates with the core Deepchecks framework through:

- Extending base check classes for NLP-specific functionality
- Leveraging the condition system for pass/fail criteria
- Using the common visualization system for results display
- Implementing the suite concept for running multiple checks

This integration provides a consistent user experience across different data domains.

Sources: [deepchecks/nlp/context.py:200-783](deepchecks/nlp/context.py:200-783)

---

# Page: Text Data and Context

# Text Data and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/nlp/context.py](deepchecks/nlp/context.py)
- [deepchecks/nlp/datasets/__init__.py](deepchecks/nlp/datasets/__init__.py)
- [deepchecks/nlp/datasets/classification/just_dance_comment_analysis.py](deepchecks/nlp/datasets/classification/just_dance_comment_analysis.py)
- [deepchecks/nlp/datasets/classification/tweet_emotion.py](deepchecks/nlp/datasets/classification/tweet_emotion.py)
- [deepchecks/nlp/datasets/token_classification/__init__.py](deepchecks/nlp/datasets/token_classification/__init__.py)
- [deepchecks/nlp/datasets/token_classification/scierc_ner.py](deepchecks/nlp/datasets/token_classification/scierc_ner.py)
- [deepchecks/nlp/input_validations.py](deepchecks/nlp/input_validations.py)
- [deepchecks/nlp/text_data.py](deepchecks/nlp/text_data.py)
- [deepchecks/nlp/utils/text_properties.py](deepchecks/nlp/utils/text_properties.py)
- [deepchecks/nlp/utils/text_properties_models.py](deepchecks/nlp/utils/text_properties_models.py)
- [deepchecks/tabular/checks/model_evaluation/boosting_overfit.py](deepchecks/tabular/checks/model_evaluation/boosting_overfit.py)
- [deepchecks/utils/builtin_datasets_utils.py](deepchecks/utils/builtin_datasets_utils.py)
- [deepchecks/utils/gpu_utils.py](deepchecks/utils/gpu_utils.py)
- [docs/source/checks/nlp/train_test_validation/plot_property_drift.py](docs/source/checks/nlp/train_test_validation/plot_property_drift.py)
- [docs/source/nlp/usage_guides/nlp_properties.rst](docs/source/nlp/usage_guides/nlp_properties.rst)
- [requirements/nlp-prop-requirements.txt](requirements/nlp-prop-requirements.txt)
- [tests/nlp/checks/data_integrity/under_annotated_segments_test.py](tests/nlp/checks/data_integrity/under_annotated_segments_test.py)
- [tests/nlp/checks/train_test_validation/property_drift_test.py](tests/nlp/checks/train_test_validation/property_drift_test.py)
- [tests/nlp/conftest.py](tests/nlp/conftest.py)
- [tests/nlp/test_datasets.py](tests/nlp/test_datasets.py)
- [tests/nlp/test_text_data.py](tests/nlp/test_text_data.py)
- [tests/nlp/utils/test_properties.py](tests/nlp/utils/test_properties.py)
- [tests/tabular/checks/model_evaluation/boosting_overfit_test.py](tests/tabular/checks/model_evaluation/boosting_overfit_test.py)

</details>



This document explains the core data handling components in Deepchecks' NLP module. It covers the `TextData` class which contains the raw text and its associated metadata, and the `Context` class which manages datasets and models for running checks. Understanding these components is essential for effectively working with the NLP module in Deepchecks. For information about text embeddings, see [Text Embeddings](#5.2).

## Key Components Overview

```mermaid
graph TD
    subgraph "Data Representation"
        A["TextData"] --- A1["Raw Text"]
        A --- A2["Labels"]
        A --- A3["Task Type"]
        A --- A4["Properties"]
        A --- A5["Metadata"]
        A --- A6["Embeddings"]
    end
    
    subgraph "Check Environment"
        B["Context"] --- B1["Train Dataset (TextData)"]
        B --- B2["Test Dataset (TextData)"]
        B --- B3["Model / Predictions"]
        B --- B4["Task Type"]
        B --- B5["Model Classes"]
    end
    
    C["Checks/Suites"] --> B
    B --> A
```

Sources:
- [deepchecks/nlp/text_data.py:39-121](deepchecks/nlp/text_data.py:39-121)
- [deepchecks/nlp/context.py:200-234](deepchecks/nlp/context.py:200-234)

## TextData Class

The `TextData` class is the fundamental data container for NLP in Deepchecks. It wraps together raw text data, labels, and optional metadata for analysis.

### Structure and Initialization

```mermaid
classDiagram
    class TextData {
        -_text: np.ndarray
        -_label: TTextLabel
        -_task_type: TaskType
        -_tokenized_text: Sequence[Sequence[str]]
        -_metadata: pd.DataFrame
        -_properties: pd.DataFrame
        -_embeddings: np.ndarray
        +__init__(raw_text, tokenized_text, label, task_type, name, metadata, properties, embeddings)
        +text() np.ndarray
        +label() TTextLabel
        +task_type() TaskType
        +has_label() bool
        +is_multi_label_classification() bool
        +metadata() pd.DataFrame
        +properties() pd.DataFrame
        +embeddings() np.ndarray
        +calculate_builtin_properties()
        +calculate_builtin_embeddings()
    }
```

The `TextData` class is initialized with these primary parameters:

```python
TextData(
    raw_text=None,                # Sequence[str] - raw text for each sample
    tokenized_text=None,          # Sequence[Sequence[str]] - tokenized text (for token_classification)
    label=None,                   # Optional labels
    task_type=None,               # 'text_classification' or 'token_classification'
    name=None,                    # Optional dataset name
    metadata=None,                # Optional pd.DataFrame with sample metadata
    properties=None,              # Optional pd.DataFrame with text properties
    embeddings=None               # Optional np.ndarray with text embeddings
)
```

Sources:
- [deepchecks/nlp/text_data.py:124-136](deepchecks/nlp/text_data.py:124-136)
- [deepchecks/nlp/text_data.py:40-121](deepchecks/nlp/text_data.py:40-121)

### Text Properties

Text properties are numerical or categorical features extracted from the text that make it easier to analyze distribution shifts and data quality issues. Properties include both simple metrics (like text length) and more complex features (like sentiment analysis and formality scores).

To calculate built-in properties for a `TextData` object:

```python
text_data.calculate_builtin_properties(
    include_properties=None,                          # List of properties to include (if None, uses defaults)
    ignore_properties=None,                           # List of properties to ignore
    include_long_calculation_properties=False,        # Whether to include properties that take longer to calculate
    ignore_non_english_samples_for_english_properties=True,  # Whether to skip non-English samples for English-only properties
    device=None,                                      # Device to use for calculation
    batch_size=16                                     # Batch size for calculation
)
```

Sources:
- [deepchecks/nlp/text_data.py:411-486](deepchecks/nlp/text_data.py:411-486)
- [deepchecks/nlp/utils/text_properties.py:669-736](deepchecks/nlp/utils/text_properties.py:669-736)

#### Available Properties

| Property Name | Default | Description | English Only |
|---------------|:-------:|-------------|:------------:|
| Text Length | ✓ | Number of characters in the text | No |
| Average Word Length | ✓ | Average number of characters in a word | No |
| Max Word Length | ✓ | Maximum number of characters in a word | No |
| % Special Characters | ✓ | Percentage of special characters | No |
| % Punctuation | ✓ | Percentage of punctuation characters | No |
| Language | ✓ | Detected language using fasttext | No |
| Sentiment | ✓ | Sentiment score from -1 to 1 | Yes |
| Subjectivity | ✓ | Subjectivity score from 0 to 1 | Yes |
| Toxicity | ✓ | Toxicity score from 0 to 1 | Yes |
| Fluency | ✓ | Fluency score from 0 to 1 | Yes |
| Formality | ✓ | Formality score from 0 to 1 | Yes |
| Lexical Density | ✓ | Ratio of unique words | No |
| Unique Noun Count | ✓ | Number of unique nouns | Yes |
| Reading Ease | ✓ | Flesch reading ease score | Yes |
| Average Words Per Sentence | ✓ | Average words per sentence | No |
| URLs Count |  | Count of URLs | No |
| Unique URLs Count |  | Count of unique URLs | No |
| Email Addresses Count |  | Count of email addresses | No |
| Unique Email Addresses Count |  | Count of unique email addresses | No |
| Unique Syllables Count |  | Count of unique syllables | Yes |
| Reading Time |  | Time in seconds to read | No |
| Sentences Count |  | Number of sentences | No |
| Average Syllable Length |  | Average syllables per sentence | Yes |

Note: Properties marked with English Only = Yes will have NaN values for non-English texts.

Sources:
- [deepchecks/nlp/utils/text_properties.py:539-569](deepchecks/nlp/utils/text_properties.py:539-569)
- [deepchecks/nlp/utils/text_properties.py:584-617](deepchecks/nlp/utils/text_properties.py:584-617)
- [docs/source/nlp/usage_guides/nlp_properties.rst:51-78](docs/source/nlp/usage_guides/nlp_properties.rst:51-78)

### Property Calculation Flow

```mermaid
flowchart TD
    A["TextData.calculate_builtin_properties()"] --> B["Select properties based on parameters"]
    B --> C["For each property"]
    C --> D{{"Is property batch-ready?<br>(e.g., Toxicity)"}}
    D -->|Yes| E["Process in batches"]
    D -->|No| F["Process one sample at a time"]
    E & F --> G["Store in properties DataFrame"]
    G --> H["Update categorical_properties list"]
```

Sources:
- [deepchecks/nlp/utils/text_properties.py:620-665](deepchecks/nlp/utils/text_properties.py:620-665)
- [deepchecks/nlp/utils/text_properties.py:736-782](deepchecks/nlp/utils/text_properties.py:736-782)

## Context Class

The `Context` class serves as a container for datasets and models in the Deepchecks NLP module. It validates inputs and provides a structured environment for running checks.

### Structure and Initialization

```mermaid
classDiagram
    class Context {
        -_train: TextData
        -_test: TextData
        -_model: Model
        -_task_type: TaskType
        -_model_classes: List
        -_observed_classes: List
        -_with_display: bool
        +__init__(train_dataset, test_dataset, with_display, train_pred, test_pred, train_proba, test_proba, model_classes)
        +train: TextData
        +test: TextData
        +model: Model
        +task_type: TaskType
        +model_classes: List
        +observed_classes: List
        +have_test(): bool
        +assert_task_type(*expected_types)
        +get_scorers(scorers)
        +common_datasets_properties: Dict
    }
```

The `Context` class is initialized with these parameters:

```python
Context(
    train_dataset=None,     # TextData for train dataset
    test_dataset=None,      # TextData for test dataset
    with_display=True,      # Whether to include display data in check results
    train_pred=None,        # Optional predictions for train dataset
    test_pred=None,         # Optional predictions for test dataset
    train_proba=None,       # Optional probabilities for train dataset
    test_proba=None,        # Optional probabilities for test dataset
    model_classes=None,     # Optional list of class names/values
    random_state=42         # Random seed for sampling
)
```

Sources:
- [deepchecks/nlp/context.py:227-239](deepchecks/nlp/context.py:227-239)
- [deepchecks/nlp/context.py:200-316](deepchecks/nlp/context.py:200-316)

### DummyModel for Predictions

When predictions or probabilities are passed directly instead of a model, the Context creates a `_DummyModel` internally:

```mermaid
classDiagram
    class _DummyModel {
        +predictions: Dict[str, Dict[int, TTextPred]]
        +proba: Dict[str, Dict[int, TTextProba]]
        +__init__(test, y_pred_test, y_proba_test, model_classes, train, y_pred_train, y_proba_train)
        +predict(data): TTextPred
        +predict_proba(data): TTextProba
    }
```

This allows checks to have a consistent interface whether working with actual models or pre-computed predictions.

Sources:
- [deepchecks/nlp/context.py:57-197](deepchecks/nlp/context.py:57-197)

### Context Creation and Validation Flow

```mermaid
flowchart TD
    A["Context(train_dataset, test_dataset, ...)"] --> B["Validate datasets exist"]
    B --> C["Cast to TextData if needed"]
    C --> D{"Both train and test?"}
    D -->|Yes| E["Validate compatibility"]
    D -->|No| F["Skip compatibility check"]
    E & F --> G["Infer task type"]
    G --> H["Infer observed and model labels"]
    H --> I{"Predictions or probabilities?"}
    I -->|Yes| J["Create _DummyModel"]
    I -->|No| K["Use None for model"]
    J & K --> L["Store datasets and model"]
```

Sources:
- [deepchecks/nlp/context.py:239-316](deepchecks/nlp/context.py:239-316)

## Using TextData and Context

### Creating TextData Objects

```python
from deepchecks.nlp import TextData

# For text classification
text_data = TextData(
    raw_text=['I love this product', 'This is terrible', 'Neutral opinion'],
    label=['positive', 'negative', 'neutral'],
    task_type='text_classification'
)

# For token classification
text_data = TextData(
    tokenized_text=[['I', 'live', 'in', 'New', 'York'], ['Visit', 'San', 'Francisco']],
    label=[['O', 'O', 'O', 'B-LOC', 'I-LOC'], ['O', 'B-LOC', 'I-LOC']],
    task_type='token_classification'
)
```

Sources:
- [tests/nlp/test_text_data.py:21-31](tests/nlp/test_text_data.py:21-31)
- [tests/nlp/test_text_data.py:155-161](tests/nlp/test_text_data.py:155-161)

### Calculating Properties

```python
# Calculate default properties
text_data.calculate_builtin_properties()

# Calculate specific properties
text_data.calculate_builtin_properties(
    include_properties=['Text Length', 'Sentiment', 'Language']
)

# Calculate everything except certain properties
text_data.calculate_builtin_properties(
    ignore_properties=['Toxicity', 'Fluency']
)

# Include properties that take longer to calculate
text_data.calculate_builtin_properties(
    include_long_calculation_properties=True
)
```

Sources:
- [tests/nlp/test_text_data.py:200-215](tests/nlp/test_text_data.py:200-215)
- [tests/nlp/utils/test_properties.py:358-380](tests/nlp/utils/test_properties.py:358-380)

### Creating a Context and Running Checks

```python
from deepchecks.nlp import Context
from deepchecks.nlp.checks import PropertyDrift

# Create Context with datasets
context = Context(train_dataset=train_data, test_dataset=test_data)

# Create Context with datasets and predictions
context = Context(
    train_dataset=train_data, 
    test_dataset=test_data,
    train_pred=train_predictions,
    test_pred=test_predictions
)

# Run a check directly with datasets
check = PropertyDrift()
result = check.run(train_dataset=train_data, test_dataset=test_data)

# Define a condition
check = PropertyDrift().add_condition_drift_score_less_than(0.1)
result = check.run(train_dataset=train_data, test_dataset=test_data)
```

Sources:
- [tests/nlp/checks/train_test_validation/property_drift_test.py:23-46](tests/nlp/checks/train_test_validation/property_drift_test.py:23-46)
- [docs/source/checks/nlp/train_test_validation/plot_property_drift.py:70-102](docs/source/checks/nlp/train_test_validation/plot_property_drift.py:70-102)

## Example Use Case: Property Drift Check

This example shows how the text data and context components enable drift detection in text properties.

```mermaid
flowchart LR
    A["Train TextData<br>with properties"] --> C["PropertyDrift check"]
    B["Test TextData<br>with properties"] --> C
    C --> D["Drift scores for each property"]
    D --> E["Visualization of drift distributions"]
    D --> F["Condition verification"]
```

1. The user creates two `TextData` objects for train and test datasets
2. Properties are calculated for each dataset
3. The `PropertyDrift` check compares these properties between datasets
4. The check returns drift scores for each property
5. Conditions can verify if drift is within acceptable thresholds

Sources:
- [tests/nlp/checks/train_test_validation/property_drift_test.py:1-194](tests/nlp/checks/train_test_validation/property_drift_test.py:1-194)
- [docs/source/checks/nlp/train_test_validation/plot_property_drift.py:58-102](docs/source/checks/nlp/train_test_validation/plot_property_drift.py:58-102)

## Implementation Details

### Input Validation

The system performs extensive validation to ensure data consistency:

1. Raw text and tokenized text validation:
   ```python
   validate_raw_text(raw_text)  # Ensures raw_text is a Sequence[str]
   validate_tokenized_text(tokenized_text)  # Ensures tokenized_text is a Sequence[Sequence[str]]
   ```

2. Label validation based on task type:
   ```python
   validate_modify_label(labels, task_type, expected_size, tokenized_text)
   ```

3. Length validation for metadata, properties, and embeddings:
   ```python
   validate_length_and_calculate_column_types(data_table, data_table_name, expected_size)
   validate_length_and_type_numpy_array(data, data_name, expected_size)
   ```

Sources:
- [deepchecks/nlp/input_validations.py:29-114](deepchecks/nlp/input_validations.py:29-114)
- [deepchecks/nlp/input_validations.py:124-178](deepchecks/nlp/input_validations.py:124-178)

### Property Calculation

For calculating properties, the system:

1. Selects which properties to calculate based on parameters
2. Uses different calculation methods for batch and non-batch properties
3. Handles language detection to properly process English-only properties
4. Manages model loading and caching for properties that use ML models

Sources:
- [deepchecks/nlp/utils/text_properties.py:620-665](deepchecks/nlp/utils/text_properties.py:620-665)
- [deepchecks/nlp/utils/text_properties.py:736-782](deepchecks/nlp/utils/text_properties.py:736-782)
- [deepchecks/nlp/utils/text_properties_models.py:99-186](deepchecks/nlp/utils/text_properties_models.py:99-186)

## Conclusion

The TextData and Context classes form the foundation of Deepchecks' NLP module. TextData encapsulates text samples with their associated metadata, properties, and embeddings, while Context manages datasets and models, providing a structured environment for running checks. Together, they enable comprehensive validation and analysis of NLP data and models.

This design separates data representation from validation logic, allowing each component to focus on its specific responsibilities:

1. TextData focuses on data representation and access
2. Context focuses on dataset validation and environment setup  
3. Checks focus on performing specific validations using the Context

Understanding these components is essential for effectively using the NLP module in Deepchecks, whether for running pre-defined checks or creating custom validation workflows.

---

# Page: Text Properties System

# Text Properties System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/nlp/text_data.py](deepchecks/nlp/text_data.py)
- [deepchecks/nlp/utils/text_properties.py](deepchecks/nlp/utils/text_properties.py)
- [deepchecks/nlp/utils/text_properties_models.py](deepchecks/nlp/utils/text_properties_models.py)
- [deepchecks/tabular/checks/model_evaluation/boosting_overfit.py](deepchecks/tabular/checks/model_evaluation/boosting_overfit.py)
- [deepchecks/utils/gpu_utils.py](deepchecks/utils/gpu_utils.py)
- [docs/source/checks/nlp/train_test_validation/plot_property_drift.py](docs/source/checks/nlp/train_test_validation/plot_property_drift.py)
- [docs/source/nlp/usage_guides/nlp_properties.rst](docs/source/nlp/usage_guides/nlp_properties.rst)
- [requirements/nlp-prop-requirements.txt](requirements/nlp-prop-requirements.txt)
- [tests/nlp/checks/data_integrity/under_annotated_segments_test.py](tests/nlp/checks/data_integrity/under_annotated_segments_test.py)
- [tests/nlp/checks/train_test_validation/property_drift_test.py](tests/nlp/checks/train_test_validation/property_drift_test.py)
- [tests/nlp/test_text_data.py](tests/nlp/test_text_data.py)
- [tests/nlp/utils/test_properties.py](tests/nlp/utils/test_properties.py)
- [tests/tabular/checks/model_evaluation/boosting_overfit_test.py](tests/tabular/checks/model_evaluation/boosting_overfit_test.py)

</details>



The Text Properties System is a component of the Deepchecks NLP module that extracts numerical and categorical features from text data. These text properties serve as quantifiable metrics for text analysis, validation checks, drift detection, and data segment performance analysis.

For information about embedding text for advanced analysis, see [Text Embeddings System](#5.3).

## System Architecture

The Text Properties System calculates and manages text properties through a layered architecture:

```mermaid
graph TD
    A["Raw Text Data"] --> B["TextData Object"]
    B -- "calculate_builtin_properties()" --> C["Property Calculation Layer"]
    C --> D["Property Selection"]
    D --> E["Model Loading"]
    E --> F["Batch Processing"]
    F --> G["Individual Property Calculation"]
    G --> H["Basic Property Functions"]
    G --> I["Model-Based Property Functions"]
    H --> J["Properties DataFrame"]
    I --> J
    J --> K["TextData with Properties"]
    K --> L["NLP Checks"]
```

Sources: [deepchecks/nlp/utils/text_properties.py:678-735](deepchecks/nlp/utils/text_properties.py:678-735), [deepchecks/nlp/text_data.py:411-486](deepchecks/nlp/text_data.py:411-486)

## Property Categories

The system organizes properties into several categories:

```mermaid
graph TD
    A["All Properties"] --> B["DEFAULT_PROPERTIES"]
    A --> C["ALL_PROPERTIES"]
    A --> D["LONG_RUN_PROPERTIES"]
    A --> E["BATCH_PROPERTIES"]
    A --> F["ENGLISH_ONLY_PROPERTIES"]
    A --> G["CMUDICT_PROPERTIES"]
    
    B --> H["Text Length, Average Word Length, etc."]
    C --> B
    C --> I["Additional Properties"]
    D --> J["Toxicity, Fluency, Formality, Unique Noun Count"]
    E --> K["Toxicity, Fluency, Formality"]
    F --> L["Sentiment, Subjectivity, Toxicity, etc."]
    G --> M["Reading Ease, Unique Syllables Count, Average Syllable Length"]
```

Sources: [deepchecks/nlp/utils/text_properties.py:539-583](deepchecks/nlp/utils/text_properties.py:539-583)

### Built-in Properties Table

The system provides a comprehensive set of text properties:

| Property Name | Default | Description | English Only | Long Run |
|---------------|:-------:|-------------|:------------:|:--------:|
| Text Length | ✓ | Number of characters in the text | ✗ | ✗ |
| Average Word Length | ✓ | Average number of characters in a word | ✗ | ✗ |
| Max Word Length | ✓ | Maximum number of characters in a word | ✗ | ✗ |
| % Special Characters | ✓ | Percentage of special characters | ✗ | ✗ |
| % Punctuation | ✓ | Percentage of punctuation characters | ✗ | ✗ |
| Language | ✓ | Language of the text | ✗ | ✓ |
| Sentiment | ✓ | Sentiment score (-1 to 1) | ✓ | ✗ |
| Subjectivity | ✓ | Subjectivity score (0 to 1) | ✓ | ✗ |
| Toxicity | ✓ | Toxicity score (0 to 1) | ✓ | ✓ |
| Fluency | ✓ | Fluency score (0 to 1) | ✓ | ✓ |
| Formality | ✓ | Formality score (0 to 1) | ✓ | ✓ |
| Lexical Density | ✓ | Ratio of unique words | ✓ | ✗ |
| Unique Noun Count | ✓ | Number of unique nouns | ✓ | ✓ |
| Reading Ease | ✓ | Flesch reading-ease score | ✓ | ✗ |
| Average Words Per Sentence | ✓ | Average words per sentence | ✗ | ✗ |
| URLs Count | ✗ | Number of URLs | ✗ | ✗ |
| Unique URLs Count | ✗ | Number of unique URLs | ✗ | ✗ |
| Email Addresses Count | ✗ | Number of email addresses | ✗ | ✗ |
| Unique Email Addresses Count | ✗ | Number of unique email addresses | ✗ | ✗ |
| Unique Syllables Count | ✗ | Number of unique syllables | ✓ | ✗ |
| Reading Time | ✗ | Time in seconds to read text | ✗ | ✗ |
| Sentences Count | ✗ | Number of sentences | ✗ | ✗ |
| Average Syllable Length | ✗ | Average syllables per sentence | ✓ | ✗ |

Sources: [deepchecks/nlp/utils/text_properties.py:539-569](deepchecks/nlp/utils/text_properties.py:539-569), [deepchecks/nlp/utils/text_properties.py:578-583](deepchecks/nlp/utils/text_properties.py:578-583)

## Property Calculation Flow

The property calculation process involves several steps:

```mermaid
sequenceDiagram
    participant User
    participant TextData
    participant calculate_builtin_properties
    participant Models
    
    User->>TextData: calculate_builtin_properties()
    TextData->>calculate_builtin_properties: Call with text samples
    calculate_builtin_properties->>calculate_builtin_properties: _select_properties()
    calculate_builtin_properties->>Models: Load necessary models
    
    activate calculate_builtin_properties
    loop For each batch of samples
        loop For each property
            alt Batch property
                calculate_builtin_properties->>calculate_builtin_properties: Calculate property in batch
            else Regular property
                calculate_builtin_properties->>calculate_builtin_properties: Calculate property for each sample
            end
        end
    end
    deactivate calculate_builtin_properties
    
    calculate_builtin_properties-->>TextData: Return properties dict and types
    TextData->>TextData: Convert to DataFrame and store
    TextData-->>User: Return
```

Sources: [deepchecks/nlp/utils/text_properties.py:668-735](deepchecks/nlp/utils/text_properties.py:668-735), [deepchecks/nlp/text_data.py:411-489](deepchecks/nlp/text_data.py:411-489)

## Implementation Details

### Property Calculation Functions

Each property has a dedicated calculation function in `text_properties.py`:

- Basic property functions like `text_length()`, `average_word_length()`, etc.
- Model-based property functions like `toxicity()`, `fluency()`, `formality()`, etc.
- Helper functions like `_sample_for_property()`, `_split_to_words_with_cache()`, etc.

Sources: [deepchecks/nlp/utils/text_properties.py:127-484](deepchecks/nlp/utils/text_properties.py:127-484)

### Model-Based Properties

Several properties use pre-trained models for calculation:

```mermaid
graph TD
    A["Model-Based Properties"] --> B["Language Detection"]
    A --> C["Sentiment/Subjectivity"]
    A --> D["Toxicity"]
    A --> E["Fluency"]
    A --> F["Formality"]
    
    B --> G["FastText Model"]
    B --> H["lid.176.bin"]
    
    C --> I["TextBlob"]
    
    D --> J["Transformer Models"]
    D --> K["Toxicity Model (SkolkovoInstitute/roberta_toxicity_classifier)"]
    D --> L["ONNX Version (Deepchecks/roberta_toxicity_classifier_onnx)"]
    
    E --> M["Fluency Model (prithivida/parrot_fluency_model)"]
    E --> N["ONNX Version (Deepchecks/parrot_fluency_model_onnx)"]
    
    F --> O["Formality Model (s-nlp/roberta-base-formality-ranker)"]
    F --> P["ONNX Version (Deepchecks/roberta_base_formality_ranker_onnx)"]
```

Sources: [deepchecks/nlp/utils/text_properties.py:256-339](deepchecks/nlp/utils/text_properties.py:256-339), [deepchecks/nlp/utils/text_properties_models.py:100-185](deepchecks/nlp/utils/text_properties_models.py:100-185)

### Batch Processing

Some properties can be calculated in batches for efficiency:

- The `predict_on_batch()` function handles batch processing for transformer-based properties
- The system handles chunking of long texts and aggregation of results

Sources: [deepchecks/nlp/utils/text_properties.py:213-253](deepchecks/nlp/utils/text_properties.py:213-253)

### Caching and Optimization

The system uses several caching mechanisms:

- `textblob_cache`, `words_cache`, and `sentences_cache` for caching intermediate results
- LRU caching for model loading functions
- Option to cache models in memory with `cache_models=True`

Sources: [deepchecks/nlp/utils/text_properties.py:46-49](deepchecks/nlp/utils/text_properties.py:46-49), [deepchecks/nlp/utils/text_properties_models.py:148-185](deepchecks/nlp/utils/text_properties_models.py:148-185)

## Integration with TextData

The `TextData` class provides an interface to the Text Properties System:

```mermaid
graph TD
    A["TextData Class"] --> B["_text: np.ndarray"]
    A --> C["_label: TTextLabel"]
    A --> D["_properties: pd.DataFrame"]
    A --> E["_cat_properties: List[str]"]
    
    A --> F["calculate_builtin_properties()"]
    A --> G["set_properties()"]
    A --> H["save_properties()"]
    A --> I["properties (property getter)"]
    A --> J["categorical_properties (property getter)"]
```

Sources: [deepchecks/nlp/text_data.py:411-540](deepchecks/nlp/text_data.py:411-540)

### TextData API

```python
# Calculate properties
text_data.calculate_builtin_properties(
    include_properties=None,              # List of specific properties to include
    ignore_properties=None,               # List of properties to ignore
    include_long_calculation_properties=False,  # Whether to include computationally intensive properties
    ignore_non_english_samples_for_english_properties=True,  # Skip non-English samples for English-only properties
    device=None,                          # Device for model computation (CPU/GPU)
    models_storage=None,                  # Directory to store models
    batch_size=16,                        # Batch size for batch processing
    cache_models=False,                   # Whether to cache models in memory
    use_onnx_models=True                  # Whether to use ONNX optimized models
)

# Set custom properties
text_data.set_properties(
    properties,                          # DataFrame of properties
    categorical_properties=None          # List of categorical property columns
)

# Save properties to file
text_data.save_properties('properties.csv')
```

Sources: [deepchecks/nlp/text_data.py:411-540](deepchecks/nlp/text_data.py:411-540)

## Property Usage in NLP Checks

Text properties are used by various NLP checks:

### PropertyDrift Check

Detects distribution shifts in text properties between train and test datasets:

```mermaid
graph TD
    A["PropertyDrift Check"] --> B["Calculate Property Drift"]
    B --> C["For each property"]
    C --> D["Calculate drift score"]
    D --> E["Determine drift method"]
    E --> F["Kolmogorov-Smirnov for numeric"]
    E --> G["Cramer's V for categorical"]
    D --> H["Return drift scores"]
```

Sources: [tests/nlp/checks/train_test_validation/property_drift_test.py:1-194](tests/nlp/checks/train_test_validation/property_drift_test.py:1-194)

### UnderAnnotatedPropertySegments Check

Identifies property segments with low annotation rates:

```mermaid
graph TD
    A["UnderAnnotatedPropertySegments"] --> B["Segment data by properties"]
    B --> C["Calculate annotation ratio for each segment"]
    C --> D["Identify segments with low annotation ratio"]
    D --> E["Return weak segments"]
```

Sources: [tests/nlp/checks/data_integrity/under_annotated_segments_test.py:1-180](tests/nlp/checks/data_integrity/under_annotated_segments_test.py:1-180)

## Performance Considerations

Several factors affect the performance of property calculation:

1. **Long-Running Properties**: Properties like Toxicity, Fluency, Formality, and Unique Noun Count take longer to calculate
2. **Batch Size**: Larger batch sizes can improve performance for transformer-based properties
3. **Device**: Using GPU with ONNX models can significantly speed up calculation
4. **Caching**: Caching models and intermediate results can reduce computation time for repeated calculations
5. **Sample Size**: Large datasets may require sampling or chunking for reasonable performance

Sources: [deepchecks/nlp/utils/text_properties.py:736-749](deepchecks/nlp/utils/text_properties.py:736-749)

## Usage Examples

### Basic Usage with TextData

```python
from deepchecks.nlp import TextData

# Initialize TextData
text_data = TextData(raw_text=["This is a sample text", "Another example"])

# Calculate default properties
text_data.calculate_builtin_properties()

# Access properties
properties_df = text_data.properties
```

### Calculating Specific Properties

```python
# Calculate specific properties
text_data.calculate_builtin_properties(
    include_properties=['Text Length', 'Sentiment', 'Toxicity'],
    include_long_calculation_properties=True,
    device='cuda' if torch.cuda.is_available() else 'cpu'
)
```

### Using Properties in Checks

```python
from deepchecks.nlp.checks import PropertyDrift

# Calculate properties for train and test
train_data.calculate_builtin_properties()
test_data.calculate_builtin_properties()

# Run PropertyDrift check
check = PropertyDrift().add_condition_drift_score_less_than()
result = check.run(train_data, test_data)
```

Sources: [docs/source/nlp/usage_guides/nlp_properties.rst:85-201](docs/source/nlp/usage_guides/nlp_properties.rst:85-201)

## Summary

The Text Properties System provides a comprehensive framework for extracting, managing, and analyzing text properties in the Deepchecks NLP module. It supports a wide range of properties, from basic text statistics to complex model-based features, and is designed to be efficient, extensible, and integrated with the rest of the NLP module.

For detailed information on using text properties in your validation workflow, see the [NLP Properties Guide](docs/source/nlp/usage_guides/nlp_properties.rst).

---

# Page: NLP Checks

# NLP Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/nlp/checks/data_integrity/under_annotated_segments.py](deepchecks/nlp/checks/data_integrity/under_annotated_segments.py)
- [deepchecks/nlp/checks/data_integrity/unknown_tokens.py](deepchecks/nlp/checks/data_integrity/unknown_tokens.py)
- [deepchecks/nlp/checks/model_evaluation/weak_segments_performance.py](deepchecks/nlp/checks/model_evaluation/weak_segments_performance.py)
- [deepchecks/nlp/utils/weak_segments.py](deepchecks/nlp/utils/weak_segments.py)
- [deepchecks/tabular/checks/model_evaluation/weak_segments_performance.py](deepchecks/tabular/checks/model_evaluation/weak_segments_performance.py)
- [deepchecks/utils/abstracts/weak_segment_abstract.py](deepchecks/utils/abstracts/weak_segment_abstract.py)
- [deepchecks/utils/dataframes.py](deepchecks/utils/dataframes.py)
- [deepchecks/vision/checks/model_evaluation/weak_segments_performance.py](deepchecks/vision/checks/model_evaluation/weak_segments_performance.py)
- [docs/source/checks/nlp/data_integrity/plot_conflicting_labels.py](docs/source/checks/nlp/data_integrity/plot_conflicting_labels.py)
- [docs/source/checks/nlp/data_integrity/plot_text_duplicates.py](docs/source/checks/nlp/data_integrity/plot_text_duplicates.py)
- [docs/source/checks/nlp/data_integrity/plot_under_annotated_metadata_segments.py](docs/source/checks/nlp/data_integrity/plot_under_annotated_metadata_segments.py)
- [docs/source/checks/nlp/data_integrity/plot_under_annotated_property_segments.py](docs/source/checks/nlp/data_integrity/plot_under_annotated_property_segments.py)
- [docs/source/checks/nlp/data_integrity/plot_unknown_tokens.py](docs/source/checks/nlp/data_integrity/plot_unknown_tokens.py)
- [docs/source/checks/nlp/model_evaluation/plot_metadata_segments_performance.py](docs/source/checks/nlp/model_evaluation/plot_metadata_segments_performance.py)
- [docs/source/checks/nlp/model_evaluation/plot_property_segments_performance.py](docs/source/checks/nlp/model_evaluation/plot_property_segments_performance.py)
- [docs/source/checks/nlp/train_test_validation/plot_train_test_sample_mix.py](docs/source/checks/nlp/train_test_validation/plot_train_test_sample_mix.py)
- [docs/source/checks/tabular/model_evaluation/plot_weak_segments_performance.py](docs/source/checks/tabular/model_evaluation/plot_weak_segments_performance.py)
- [requirements/vision-requirements.txt](requirements/vision-requirements.txt)
- [spelling-allowlist.txt](spelling-allowlist.txt)
- [tests/nlp/checks/data_integrity/unknown_tokens_test.py](tests/nlp/checks/data_integrity/unknown_tokens_test.py)
- [tests/nlp/checks/model_evaluation/weak_segment_performance_test.py](tests/nlp/checks/model_evaluation/weak_segment_performance_test.py)
- [tests/tabular/checks/model_evaluation/weak_segments_performance_test.py](tests/tabular/checks/model_evaluation/weak_segments_performance_test.py)
- [tests/vision/checks/model_evaluation/weak_segments_performance_test.py](tests/vision/checks/model_evaluation/weak_segments_performance_test.py)

</details>



This document provides technical documentation for the NLP Checks module within Deepchecks. These checks are specialized tools designed to validate and evaluate NLP models and datasets. For general information about checks and their role in the overall framework, see [Core Concepts](#1.1).

## Key Components

Deepchecks NLP checks are organized into three main categories:

1. **Model Evaluation Checks**: Identify weak segments in model performance using different criteria
2. **Data Integrity Checks**: Validate the quality and consistency of text data
3. **Train-Test Validation Checks**: Ensure proper separation between training and test datasets

### NLP Checks Architecture

```mermaid
graph TD
    subgraph "NLP Checks"
        ModelEval["Model Evaluation Checks"]
        DataInteg["Data Integrity Checks"]
        TrainTest["Train-Test Validation Checks"]
        
        ModelEval --> WeakMeta["MetadataSegmentsPerformance"]
        ModelEval --> WeakProp["PropertySegmentsPerformance"]
        
        DataInteg --> UnknownTokens["UnknownTokens"]
        DataInteg --> UnderAnnotMeta["UnderAnnotatedMetaDataSegments"]
        DataInteg --> UnderAnnotProp["UnderAnnotatedPropertySegments"]
        DataInteg --> TextDupl["TextDuplicates"]
        DataInteg --> ConflictLabels["ConflictingLabels"]
        
        TrainTest --> TrainTestMix["TrainTestSamplesMix"]
    end
```

Sources: [deepchecks/nlp/checks/model_evaluation/weak_segments_performance.py](), [deepchecks/nlp/checks/data_integrity/unknown_tokens.py](), [deepchecks/nlp/checks/data_integrity/under_annotated_segments.py]()

### Class Inheritance Structure

```mermaid
graph TD
    BaseCheck["BaseCheck"]
    SingleDatasetCheck["SingleDatasetCheck"]
    TrainTestCheck["TrainTestCheck"]
    
    BaseCheck --> SingleDatasetCheck
    BaseCheck --> TrainTestCheck
    
    WeakSegmentAbstract["WeakSegmentAbstract"]
    
    SingleDatasetCheck & WeakSegmentAbstract --> WeakSegAbsText["WeakSegmentsAbstractText"]
    
    WeakSegAbsText --> MetaSegPerf["MetadataSegmentsPerformance"]
    WeakSegAbsText --> PropSegPerf["PropertySegmentsPerformance"]
    
    SingleDatasetCheck --> UnknownTokens["UnknownTokens"]
    
    SingleDatasetCheck & WeakSegmentAbstract --> UnderAnnotSeg["UnderAnnotatedSegments"]
    
    UnderAnnotSeg --> UndAnnotMeta["UnderAnnotatedMetaDataSegments"]
    UnderAnnotSeg --> UndAnnotProp["UnderAnnotatedPropertySegments"]
    
    SingleDatasetCheck --> TextDupl["TextDuplicates"]
    SingleDatasetCheck --> ConflictLabels["ConflictingLabels"]
    
    TrainTestCheck --> TrainTestMix["TrainTestSamplesMix"]
```

Sources: [deepchecks/nlp/checks/model_evaluation/weak_segments_performance.py:33-135](), [deepchecks/utils/abstracts/weak_segment_abstract.py:35-421]()

## Model Evaluation Checks

### MetadataSegmentsPerformance and PropertySegmentsPerformance

These checks identify segments of data where the model performs poorly. They operate by:

1. Calculating per-sample scores using cross-entropy (for classification) or other metrics
2. Training tree-based models to predict error patterns
3. Identifying data segments with the worst performance
4. Visualizing these segments in an interactive heatmap

The two checks differ in what they use for segmentation:

- **MetadataSegmentsPerformance**: Uses metadata (external data related to text samples like user IDs or sources)
- **PropertySegmentsPerformance**: Uses text properties (features extracted from the text like length or language)

Both implement a condition to verify that the performance of the weakest segment is above a certain threshold relative to the average performance:

```python
check.add_condition_segments_relative_performance_greater_than(max_ratio_change=0.2)
```

| Check Parameter | Default | Description |
|-----------------|---------|-------------|
| `columns`/`properties` | None | Columns/properties to check, if none are given checks all except ignored ones |
| `n_top_columns`/`n_top_properties` | 10 | Number of columns/properties to use for segment search |
| `segment_minimum_size_ratio` | 0.05 | Minimum size ratio for segments (relative to dataset size) |
| `alternative_scorer` | None | Scorer to use as performance measure (function or sklearn scorer name) |
| `n_samples` | 5000 | Maximum number of samples to use |
| `multiple_segments_column`/`multiple_segments_per_property` | True/False | If True, allows same column/property in multiple segments |

Sources: [deepchecks/nlp/checks/model_evaluation/weak_segments_performance.py:137-211](), [deepchecks/nlp/checks/model_evaluation/weak_segments_performance.py:213-286]()

## Data Integrity Checks

### UnknownTokens

This check identifies text samples containing tokens that are not recognized by the tokenizer. It:

1. Tokenizes each text sample using the specified tokenizer
2. Identifies tokens that map to the tokenizer's "unknown token" ID
3. Calculates the ratio of unknown tokens in the dataset
4. Visualizes the most common unknown tokens in a pie chart

```python
check = UnknownTokens(tokenizer=my_tokenizer)
result = check.run(text_data)
result.value  # Contains unknown_word_ratio and details about unknown words
```

| Parameter | Default | Description |
|-----------|---------|-------------|
| `tokenizer` | bert-base-uncased | Tokenizer to use for tokenization |
| `group_singleton_words` | False | If True, group all words appearing once into "Other" |
| `n_most_common` | 5 | Number of most common unknown words to show |
| `n_samples` | 1,000,000 | Maximum number of samples to process |

The check provides a condition to ensure the ratio of unknown words is below a specified threshold:

```python
check.add_condition_ratio_of_unknown_words_less_or_equal(ratio=0.01)
```

Sources: [deepchecks/nlp/checks/data_integrity/unknown_tokens.py:37-128]()

### UnderAnnotatedSegments

These checks help identify segments of data with low annotation rates:

- **UnderAnnotatedMetaDataSegments**: Uses metadata for segmentation
- **UnderAnnotatedPropertySegments**: Uses text properties for segmentation

They work similarly to the weak segments checks but focus on finding segments where many samples lack labels rather than where the model performs poorly.

The checks provide a condition to enforce minimum annotation ratios:

```python
check.add_condition_segments_annotation_ratio_greater_than(threshold=0.7)
```

Sources: [deepchecks/nlp/checks/data_integrity/under_annotated_segments.py:39-347]()

## Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Check
    participant Context
    participant TextData
    participant Segment as WeakSegmentUtils
    
    User->>Check: run(text_data, probabilities)
    activate Check
    
    Check->>Context: create_context(text_data, probabilities)
    Context->>Context: validate_data
    
    Check->>Check: run_logic(context, dataset_kind)
    
    alt WeakSegmentsPerformance
        Check->>Segment: get_relevant_data_table(text_data, data_type)
        Segment-->>Check: features, cat_features
        
        Check->>Check: _target_encode_categorical_features_fill_na()
        Check->>Check: _weak_segments_search()
        Check->>Check: _create_heatmap_display()
    else UnknownTokens
        Check->>Check: find_unknown_words(samples, indices)
        Check->>Check: create_pie_chart()
    else UnderAnnotatedSegments
        Check->>Segment: get_relevant_data_table(text_data, data_type)
        Segment-->>Check: features, cat_features
        
        Check->>Check: _target_encode_categorical_features_fill_na()
        Check->>Check: _weak_segments_search()
        Check->>Check: _generate_scatter_plot_display()
    end
    
    Check-->>User: return CheckResult(value, display)
    deactivate Check
```

Sources: [deepchecks/nlp/checks/model_evaluation/weak_segments_performance.py:57-134](), [deepchecks/nlp/checks/data_integrity/unknown_tokens.py:100-134](), [deepchecks/nlp/checks/data_integrity/under_annotated_segments.py:60-105]()

## Common Components and Utility Functions

### WeakSegmentAbstract

The `WeakSegmentAbstract` class provides core functionality for finding weak segments that is shared by both model evaluation and data integrity checks:

- `_target_encode_categorical_features_fill_na`: Encodes categorical features and handles missing values
- `_weak_segments_search`: Uses tree-based models to find segments with low scores
- `_create_heatmap_display`: Creates visualizations of weak segments
- `add_condition_segments_relative_performance_greater_than`: Adds a condition to verify segment performance

Sources: [deepchecks/utils/abstracts/weak_segment_abstract.py:35-146](), [deepchecks/utils/abstracts/weak_segment_abstract.py:170-283]()

### Utility Functions for NLP Checks

- `get_relevant_data_table`: Extracts relevant metadata or properties from TextData objects
- `default_fill_na_per_column_type`: Handles missing values based on column type
- `calculate_neg_cross_entropy_per_sample`: Calculates per-sample cross-entropy loss

Sources: [deepchecks/nlp/utils/weak_segments.py:23-64](), [deepchecks/utils/dataframes.py:29-54]()

## Usage Examples

### Weak Segments Performance Check

```python
from deepchecks.nlp.checks import PropertySegmentsPerformance

# Create the check
check = PropertySegmentsPerformance(
    properties=['text_length', 'language'],
    segment_minimum_size_ratio=0.05,
    n_samples=5000
)

# Add a condition
check.add_condition_segments_relative_performance_greater_than(max_ratio_change=0.3)

# Run the check
result = check.run(text_data, probabilities=model_probabilities)

# Access the result
print(f"Average score: {result.value['avg_score']}")
print(f"Weakest segments: {result.value['weak_segments_list'].head()}")
```

### Unknown Tokens Check

```python
from deepchecks.nlp.checks import UnknownTokens
from transformers import AutoTokenizer

# Create the check with a custom tokenizer
tokenizer = AutoTokenizer.from_pretrained('bert-base-uncased')
check = UnknownTokens(tokenizer=tokenizer, n_most_common=10)

# Add a condition
check.add_condition_ratio_of_unknown_words_less_or_equal(ratio=0.01)

# Run the check
result = check.run(text_data)

# Access the result
unknown_ratio = result.value['unknown_word_ratio']
unknown_details = result.value['unknown_word_details']
```

Sources: [tests/nlp/checks/model_evaluation/weak_segment_performance_test.py:56-76](), [tests/nlp/checks/data_integrity/unknown_tokens_test.py:100-117]()

---

# Page: Core Utilities

# Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/tabular/checks/model_evaluation/train_test_prediction_drift.py](deepchecks/tabular/checks/model_evaluation/train_test_prediction_drift.py)
- [deepchecks/tabular/checks/train_test_validation/train_test_feature_drift.py](deepchecks/tabular/checks/train_test_validation/train_test_feature_drift.py)
- [deepchecks/tabular/checks/train_test_validation/train_test_label_drift.py](deepchecks/tabular/checks/train_test_validation/train_test_label_drift.py)
- [deepchecks/utils/distribution/drift.py](deepchecks/utils/distribution/drift.py)
- [deepchecks/utils/distribution/plot.py](deepchecks/utils/distribution/plot.py)
- [deepchecks/utils/metrics.py](deepchecks/utils/metrics.py)
- [deepchecks/vision/checks/model_evaluation/train_test_prediction_drift.py](deepchecks/vision/checks/model_evaluation/train_test_prediction_drift.py)
- [deepchecks/vision/checks/train_test_validation/image_property_drift.py](deepchecks/vision/checks/train_test_validation/image_property_drift.py)
- [deepchecks/vision/checks/train_test_validation/train_test_label_drift.py](deepchecks/vision/checks/train_test_validation/train_test_label_drift.py)
- [tests/utils/drift_test.py](tests/utils/drift_test.py)
- [tests/vision/checks/train_test_validation/image_property_drift_test.py](tests/vision/checks/train_test_validation/image_property_drift_test.py)

</details>



The Core Utilities module provides essential functions and tools used across all Deepchecks modules. These utilities support critical operations like distribution drift detection, statistical measurements, metric calculations, and visualization capabilities. This page documents the key utilities that form the foundation of Deepchecks' validation functionality.

## Overview

Deepchecks' core utilities provide consistent implementations of statistical measures and algorithms used throughout the library. These utilities are particularly focused on:

1. **Drift Detection** - Tools for measuring and visualizing distribution differences
2. **Metric Utilities** - Functions for working with and processing performance metrics

These utilities are designed to be module-agnostic and can be used with tabular, vision, or NLP data.

Sources: [deepchecks/utils/distribution/drift.py:11-32](), [deepchecks/utils/metrics.py:11-18]()

## Drift Detection Framework

Drift detection is a fundamental capability in Deepchecks used to identify distribution shifts between datasets. The drift detection framework provides methods for both categorical and numerical data types.

```mermaid
flowchart TB
    subgraph "Drift Detection Framework"
        A["calc_drift_and_plot()"] --> B["Drift Calculation"]
        A --> C["Visualization"]
        A --> D["Condition Creation"]
        
        B --> E["Categorical Methods"]
        B --> F["Numerical Methods"]
        
        E --> G["Cramer's V"]
        E --> H["PSI"]
        
        F --> I["Earth Mover's Distance"]
        F --> J["Kolmogorov-Smirnov"]
        
        C --> K["Distribution Plot"]
        C --> L["Traffic Light Bar"]
        
        D --> M["drift_condition()"]
    end
```

The framework handles all aspects of drift detection from calculation to visualization and condition checking.

Sources: [deepchecks/utils/distribution/drift.py:34-37](), [deepchecks/utils/distribution/drift.py:373-556]()

### Categorical Drift Methods

For categorical data, Deepchecks implements two primary methods:

1. **Cramer's V** - A measure of association based on the chi-squared statistic, normalized to [0,1] range
   - Values closer to 1 indicate stronger differences between distributions
   - Supports class balancing for highly imbalanced categories
   - Includes bias correction for more accurate results

2. **Population Stability Index (PSI)** - A measure of distribution differences commonly used in risk management
   - Higher values indicate greater drift
   - Applies minimum percentage thresholds to avoid divergence

Both methods include preprocessing to handle rare categories by binning them into an "Other" category if they fall below the minimum size ratio.

```mermaid
flowchart LR
    subgraph "Categorical Drift Methods"
        A["Input Distributions"] --> B["Preprocess Categories"]
        B --> C{"Method?"}
        C --> |"Cramer's V"| D["cramers_v()"]
        C --> |"PSI"| E["psi()"]
        
        D --> F["Chi-Square Test"]
        F --> G["Bias Correction"]
        G --> H["Normalized Score"]
        
        E --> I["Calculate Category Percentages"]
        I --> J["Apply Min Percentage"]
        J --> K["Sum of Weighted Log Ratios"]
        
        H --> L["Drift Score"]
        K --> L
    end
```

The categorical drift functions handle the preprocessing of categorical data and calculate appropriate drift scores based on the selected method.

Sources: [deepchecks/utils/distribution/drift.py:98-241]()

### Numerical Drift Methods

For numerical data, Deepchecks implements two primary methods:

1. **Earth Mover's Distance (EMD)** - Also known as Wasserstein distance, measures the minimum "cost" to transform one distribution into another
   - Normalized to [0,1] range for easier interpretation
   - Supports margin filtering to reduce the impact of outliers

2. **Kolmogorov-Smirnov (KS)** - Measures the maximum absolute difference between the cumulative distribution functions
   - Also normalized to [0,1] range
   - More sensitive to differences in the shape of distributions

```mermaid
flowchart LR
    subgraph "Numerical Drift Methods"
        A["Input Distributions"] --> B{"Method?"}
        
        B --> |"EMD"| C["earth_movers_distance()"]
        B --> |"KS"| D["kolmogorov_smirnov()"]
        
        C --> E["Apply Margin Filter"]
        E --> F["Scale Values"]
        F --> G["Calculate Wasserstein Distance"]
        
        D --> H["Sort Values"]
        H --> I["Calculate CDFs"]
        I --> J["Find Maximum Difference"]
        
        G --> K["Drift Score"]
        J --> K
    end
```

Both numerical methods provide standardized drift scores that can be used to detect and quantify distribution shifts.

Sources: [deepchecks/utils/distribution/drift.py:244-369]()

### Drift Calculation and Visualization

The `calc_drift_and_plot()` function serves as the main entry point for drift detection and visualization. It:

1. Takes train and test columns as input
2. Determines the appropriate drift method based on the column type
3. Calculates drift scores
4. Generates visualizations including a traffic light bar and distribution comparison

```mermaid
sequenceDiagram
    participant C as "Check"
    participant D as "calc_drift_and_plot()"
    participant M as "Drift Methods"
    participant V as "Visualization"
    
    C->>D: train_column, test_column, column_type
    
    alt column_type == 'categorical'
        D->>M: cramers_v() or psi()
    else column_type == 'numerical'
        D->>M: earth_movers_distance() or kolmogorov_smirnov()
    end
    
    M->>D: drift_score
    
    D->>V: drift_score_bar_traces()
    D->>V: feature_distribution_traces()
    
    V->>D: bar_traces, dist_traces
    D->>C: drift_score, method_name, figure
```

This function is used by various checks across all Deepchecks modules, providing a consistent approach to drift detection.

Sources: [deepchecks/utils/distribution/drift.py:373-556](), [deepchecks/utils/distribution/plot.py:62-123]()

### Drift Condition Creation

Deepchecks provides a utility for creating drift conditions that can be used in checks:

```python
drift_condition(max_allowed_categorical_score, max_allowed_numeric_score, subject_single, subject_multi)
```

This function returns a condition function that checks if drift scores are below specified thresholds.

The condition evaluates:
1. Whether categorical drift scores exceed `max_allowed_categorical_score`
2. Whether numerical drift scores exceed `max_allowed_numeric_score`
3. How many properties/features exceed these thresholds

The returned condition is used in checks like `ImagePropertyDrift`, `FeatureDrift`, etc.

Sources: [deepchecks/utils/distribution/drift.py:587-641](), [deepchecks/vision/checks/train_test_validation/image_property_drift.py:235-258]()

## Metric Utilities

Deepchecks includes several utility functions for working with metrics across different modules:

```mermaid
flowchart LR
    subgraph "Metric Utilities"
        A["get_gain()"] --> B["Calculate Relative Improvement"]
        
        C["get_scorer_name()"] --> D["Extract Readable Name"]
        
        E["averaging_mechanism()"] --> F{"Averaging Method?"}
        F --> |"binary"| G["Score for Positive Class"]
        F --> |"per_class"| H["Array of Class Scores"]
        F --> |"macro"| I["Mean of Class Scores"]
        F --> |"weighted"| J["Weighted Mean by Class Frequency"]
        
        K["is_label_none()"] --> L["Check if Label is NA/None"]
    end
```

### Key Metric Functions

1. **`get_gain(base_score, score, perfect_score, max_gain)`**
   - Calculates the relative improvement of a score compared to a baseline
   - Normalized to a range determined by `max_gain`

2. **`get_scorer_name(scorer)`**
   - Extracts a readable name from a scorer object
   - Handles different types of scorers (string, function, `_BaseScorer`)

3. **`averaging_mechanism(averaging_method, scores_per_class, weights)`**
   - Applies different averaging methods to class scores
   - Supports 'binary', 'per_class', 'macro', and 'weighted' methods

4. **`is_label_none(label)`**
   - Utility to check if a label is None/NA
   - Handles both scalar and array inputs

Sources: [deepchecks/utils/metrics.py:23-96]()

## Integration with Checks

The core utilities are used extensively throughout Deepchecks' checks across all modules. Here's how these utilities are integrated:

```mermaid
flowchart TD
    subgraph "Core Utilities"
        A["Drift Detection Utilities"]
        B["Metric Utilities"]
    end
    
    subgraph "Checks"
        C["Tabular Checks"]
        D["Vision Checks"]
        E["NLP Checks"]
    end
    
    A --> |"calc_drift_and_plot()"| C1["FeatureDrift"]
    A --> |"calc_drift_and_plot()"| C2["LabelDrift"]
    A --> |"calc_drift_and_plot()"| C3["PredictionDrift"]
    
    A --> |"calc_drift_and_plot()"| D1["ImagePropertyDrift"]
    A --> |"calc_drift_and_plot()"| D2["LabelDrift"]
    A --> |"calc_drift_and_plot()"| D3["PredictionDrift"]
    
    A --> |"calc_drift_and_plot()"| E1["TextPropertyDrift"]
    A --> |"calc_drift_and_plot()"| E2["LabelDrift"]
    A --> |"calc_drift_and_plot()"| E3["PredictionDrift"]
    
    B --> |"averaging_mechanism()"| C4["ModelPerformance"]
    B --> |"averaging_mechanism()"| D4["ModelPerformance"]
    B --> |"averaging_mechanism()"| E4["ModelPerformance"]
    
    C --> C1 & C2 & C3 & C4
    D --> D1 & D2 & D3 & D4
    E --> E1 & E2 & E3 & E4
```

This integration ensures consistent calculation and representation of drift and metrics across all Deepchecks modules.

Sources: [deepchecks/vision/checks/train_test_validation/image_property_drift.py:172-188](), [deepchecks/tabular/checks/train_test_validation/train_test_feature_drift.py:1-35](), [deepchecks/tabular/checks/train_test_validation/train_test_label_drift.py:1-30](), [deepchecks/tabular/checks/model_evaluation/train_test_prediction_drift.py:1-31]()

## Summary

The Core Utilities module provides essential functionality used across all Deepchecks modules. The drift detection utilities offer a comprehensive framework for identifying and quantifying distribution shifts between datasets, while the metric utilities provide tools for working with model performance metrics.

These utilities are designed to be:
- **Consistent** - Providing standardized implementations across modules
- **Flexible** - Supporting different data types and use cases
- **Extensible** - Easily integrated into new checks and modules

For more information about how these utilities are used in specific modules, see:
- [Tabular Module](#3)
- [Vision Module](#4)
- [NLP Module](#5)

---

# Page: Drift Detection

# Drift Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/tabular/checks/model_evaluation/train_test_prediction_drift.py](deepchecks/tabular/checks/model_evaluation/train_test_prediction_drift.py)
- [deepchecks/tabular/checks/train_test_validation/train_test_feature_drift.py](deepchecks/tabular/checks/train_test_validation/train_test_feature_drift.py)
- [deepchecks/tabular/checks/train_test_validation/train_test_label_drift.py](deepchecks/tabular/checks/train_test_validation/train_test_label_drift.py)
- [deepchecks/utils/distribution/drift.py](deepchecks/utils/distribution/drift.py)
- [deepchecks/utils/distribution/plot.py](deepchecks/utils/distribution/plot.py)
- [deepchecks/vision/checks/model_evaluation/train_test_prediction_drift.py](deepchecks/vision/checks/model_evaluation/train_test_prediction_drift.py)
- [deepchecks/vision/checks/train_test_validation/image_property_drift.py](deepchecks/vision/checks/train_test_validation/image_property_drift.py)
- [deepchecks/vision/checks/train_test_validation/train_test_label_drift.py](deepchecks/vision/checks/train_test_validation/train_test_label_drift.py)
- [tests/utils/drift_test.py](tests/utils/drift_test.py)
- [tests/vision/checks/train_test_validation/image_property_drift_test.py](tests/vision/checks/train_test_validation/image_property_drift_test.py)

</details>



## Purpose and Scope

This document details the drift detection system in Deepchecks, a core utility that identifies distribution shifts between datasets. Drift detection is fundamental for monitoring model performance in production and validating train-test splits. For information about specific implementations in tabular, vision, or NLP modules, see their respective documentation ([Tabular Module](#3), [Vision Module](#4), [NLP Module](#5)).

## What is Drift?

Data drift occurs when the statistical properties of data change over time or between different datasets. In machine learning, these distribution shifts can significantly impact model performance when the data a model encounters differs from what it was trained on.

### Types of Drift in Deepchecks

```mermaid
graph TD
  subgraph "Drift Detection System"
    A["Drift Detection"] --> B["Feature Drift"]
    A --> C["Label Drift"]
    A --> D["Prediction Drift"]
    A --> E["Property Drift"]
    
    B --> F["Compares feature distributions\nbetween datasets"]
    C --> G["Measures shift in target variable\ndistributions"]
    D --> H["Detects changes in model\nprediction distributions"]
    E --> I["For Vision/NLP: Identifies drift\nin domain-specific properties"]
  end
```

Sources: [deepchecks/utils/distribution/drift.py:11-36](deepchecks/utils/distribution/drift.py), [deepchecks/tabular/checks/train_test_validation/train_test_feature_drift.py:1-35](deepchecks/tabular/checks/train_test_validation/train_test_feature_drift.py), [deepchecks/tabular/checks/train_test_validation/train_test_label_drift.py:1-30](deepchecks/tabular/checks/train_test_validation/train_test_label_drift.py), [deepchecks/tabular/checks/model_evaluation/train_test_prediction_drift.py:1-31](deepchecks/tabular/checks/model_evaluation/train_test_prediction_drift.py)

## Drift Detection Methods

Deepchecks implements several statistical methods to quantify drift, selecting appropriate measures based on data type.

```mermaid
graph TD
    A["Drift Detection Methods"] --> B["Categorical Methods"]
    A --> C["Numerical Methods"]
    
    B --> D["Cramer's V"]
    B --> E["PSI (Population Stability Index)"]
    
    C --> F["Earth Mover's Distance (EMD)"]
    C --> G["Kolmogorov-Smirnov (KS)"]
    
    D --> H["Statistical measure based on\nchi-squared statistic"]
    E --> I["Measures distribution divergence\nwith logarithmic scaling"]
    
    F --> J["Measures distance needed to\ntransform one distribution into another"]
    G --> K["Maximum difference between\ncumulative distribution functions"]
```

Sources: [deepchecks/utils/distribution/drift.py:35-37](deepchecks/utils/distribution/drift.py), [deepchecks/utils/distribution/drift.py:98-242](deepchecks/utils/distribution/drift.py)

### Categorical Methods

#### Cramer's V

Cramer's V measures association between categorical variables, returning a value between 0 (no association) and 1 (perfect association). The implementation includes bias correction and supports class balancing for handling imbalanced distributions.

Key parameters:
- `balance_classes`: When `True`, equalizes the weight of each category, making the measure sensitive to proportional changes in rare categories
- `min_category_size_ratio`: Minimum relative size for categories; smaller ones are binned into "Other"
- `max_num_categories`: Limits the number of categories analyzed

Implementation: [deepchecks/utils/distribution/drift.py:98-172](deepchecks/utils/distribution/drift.py)

#### Population Stability Index (PSI)

PSI measures how much a distribution has shifted relative to an expected distribution. Higher values indicate larger drift, with values above 0.2 typically considered significant. PSI is calculated by summing `(expected_percentage - actual_percentage) * ln(expected_percentage / actual_percentage)` across all categories.

Implementation: [deepchecks/utils/distribution/drift.py:188-241](deepchecks/utils/distribution/drift.py)

Sources: [deepchecks/utils/distribution/drift.py:98-241](deepchecks/utils/distribution/drift.py)

### Numerical Methods

#### Earth Mover's Distance (EMD)

Also known as Wasserstein distance, EMD measures the minimum "work" required to transform one distribution into another. The distance is normalized to a [0,1] range by scaling input distributions.

Features:
- `margin_quantile_filter`: Removes extreme values that might disproportionately affect the calculation

Implementation: [deepchecks/utils/distribution/drift.py:322-370](deepchecks/utils/distribution/drift.py)

#### Kolmogorov-Smirnov (KS)

The KS statistic measures the maximum distance between the cumulative distribution functions of two samples. Values range from 0 (identical distributions) to 1 (completely different distributions).

Implementation: [deepchecks/utils/distribution/drift.py:244-319](deepchecks/utils/distribution/drift.py)

Sources: [deepchecks/utils/distribution/drift.py:244-370](deepchecks/utils/distribution/drift.py), [tests/utils/drift_test.py:18-231](tests/utils/drift_test.py)

## Drift Calculation Flow

```mermaid
flowchart TD
    A["Input Distributions\nTrain and Test"] --> B{"Data Type?"}
    B -->|"Categorical"| C["Preprocess Categories\n- Filter small categories\n- Handle missing values"]
    B -->|"Numerical"| D["Preprocess Numerical\n- Handle missing values\n- Apply quantile filter"]
    
    C --> E["Select Method\n- Cramer's V\n- PSI"]
    D --> F["Select Method\n- KS Test\n- Earth Mover's Distance"]
    
    E --> G["Calculate Drift Score"]
    F --> G
    
    G --> H["Generate Visualization\n- Drift score bar\n- Distribution plots"]
    
    H --> I["Return Result\n- Score\n- Method name\n- Visualization"]
```

Sources: [deepchecks/utils/distribution/drift.py:373-556](deepchecks/utils/distribution/drift.py)

## Drift Visualization

The drift detection system produces two types of visualizations:

1. **Drift Score Bar**: A color-coded horizontal bar representing the drift score magnitude (traffic light system)
2. **Distribution Comparison Plots**: Visual comparison of the two distributions:
   - Histogram/bar charts for categorical data
   - Density plots or histograms for numerical data, with markers for means and medians

```mermaid
graph TD
    A["Visualization Components"] --> B["Drift Score Bar"]
    A --> C["Distribution Comparison"]
    
    B --> D["Traffic Light Colors:\n- Green: 0-0.1\n- Yellow: 0.1-0.2\n- Orange: 0.2-0.3\n- Red: >0.3"]
    
    C --> E["Categorical Data"]
    C --> F["Numerical Data"]
    
    E --> G["Bar Charts comparing\ncategory frequencies"]
    
    F --> H["KDE Density Plot\nwith mean/median markers"]
    F --> I["Bar Charts\n(for few unique values)"]
```

Sources: [deepchecks/utils/distribution/drift.py:532-554](deepchecks/utils/distribution/drift.py), [deepchecks/utils/distribution/plot.py:62-373](deepchecks/utils/distribution/plot.py)

## Core Drift Detection Function

The central function for drift detection is `calc_drift_and_plot()`, which handles data preparation, method selection, score calculation, and visualization generation.

```mermaid
flowchart LR
    A["calc_drift_and_plot()"] --> B["Data Preparation"]
    B --> C["Method Selection"]
    C --> D["Score Calculation"]
    D --> E["Visualization"]
    E --> F["Return:\n- Score\n- Method\n- Plot"]
    
    subgraph "Key Parameters"
        P1["train_column/test_column"]
        P2["column_type"]
        P3["numerical_drift_method"]
        P4["categorical_drift_method"]
        P5["margin_quantile_filter"]
        P6["min_category_size_ratio"]
        P7["max_num_categories_for_drift"]
    end
```

Sources: [deepchecks/utils/distribution/drift.py:373-556](deepchecks/utils/distribution/drift.py)

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `numerical_drift_method` | Method for numerical columns: "EMD" or "KS" | "KS" |
| `categorical_drift_method` | Method for categorical columns: "cramers_v" or "PSI" | "cramers_v" |
| `margin_quantile_filter` | For EMD: removes extreme values (quantiles) | 0.025 |
| `min_category_size_ratio` | Minimum relative size for categories | 0.01 |
| `max_num_categories_for_drift` | Maximum number of categories before binning | None |
| `max_num_categories_for_display` | Maximum categories to show in visualization | 10 |
| `show_categories_by` | Sort logic for displayed categories | "largest_difference" |
| `balance_classes` | For Cramer's V: equalizes category weights | False |

Sources: [deepchecks/utils/distribution/drift.py:373-456](deepchecks/utils/distribution/drift.py)

## Drift Condition Framework

Deepchecks provides a condition framework to validate drift scores against thresholds. The `drift_condition()` function creates condition functions that can be added to checks.

```mermaid
flowchart TD
    A["drift_condition()"] --> B["Creates condition function"]
    B --> C["Condition function analyzes\ncheck results"]
    C --> D{"Any drift scores\nexceed threshold?"}
    D -->|"Yes"| E["FAIL with details about\nexceeding features"]
    D -->|"No"| F["PASS with highest\nscore details"]
```

Usage example:
```python
check.add_condition_drift_score_less_than(max_allowed_drift_score=0.2)
```

Sources: [deepchecks/utils/distribution/drift.py:587-641](deepchecks/utils/distribution/drift.py), [deepchecks/vision/checks/train_test_validation/image_property_drift.py:235-258](deepchecks/vision/checks/train_test_validation/image_property_drift.py)

## Integration with Checks

The drift detection system is used by multiple checks across different Deepchecks modules:

```mermaid
graph TD
    A["Drift Detection System"] --> B["Tabular Module"]
    A --> C["Vision Module"]
    A --> D["NLP Module"]
    
    B --> E["FeatureDrift"]
    B --> F["LabelDrift"]
    B --> G["PredictionDrift"]
    
    C --> H["ImagePropertyDrift"]
    C --> I["LabelDrift"]
    C --> J["PredictionDrift"]
    
    D --> K["TextPropertyDrift"]
    D --> L["LabelDrift"]
    D --> M["PredictionDrift"]
```

Example from `ImagePropertyDrift`:
```python
calc_drift_and_plot(
    train_column=df_train[property_name],
    test_column=df_test[property_name],
    value_name=property_name,
    column_type=single_property['output_type'],
    margin_quantile_filter=self.margin_quantile_filter,
    max_num_categories_for_drift=self.max_num_categories_for_drift,
    min_category_size_ratio=self.min_category_size_ratio,
    max_num_categories_for_display=self.max_num_categories_for_display,
    show_categories_by=self.show_categories_by,
    numerical_drift_method=self.numerical_drift_method,
    min_samples=self.min_samples,
    with_display=context.with_display,
    dataset_names=dataset_names
)
```

Sources: [deepchecks/vision/checks/train_test_validation/image_property_drift.py:166-187](deepchecks/vision/checks/train_test_validation/image_property_drift.py)

## Performance Considerations

1. **Sampling**: For large datasets, the drift calculation methods inherently handle different sample sizes by normalizing counts.

2. **Category Management**:
   - `min_category_size_ratio`: Small categories are merged to prevent them from dominating visualizations and calculations.
   - `max_num_categories_for_drift`: Limits categories to manage computation complexity.

3. **Extreme Value Management**:
   - `margin_quantile_filter`: Removes extreme values from numerical distributions that might disproportionately affect EMD calculations.

4. **Balance Classes**:
   - The `balance_classes` parameter for Cramer's V helps with imbalanced categorical data, making the metric sensitive to changes in smaller categories.

Sources: [deepchecks/utils/distribution/drift.py:40-95](deepchecks/utils/distribution/drift.py), [tests/utils/drift_test.py:117-177](tests/utils/drift_test.py)

## Summary

The drift detection system is a key component of Deepchecks, providing statistical methods to quantify distribution differences between datasets. It supports a variety of data types and use cases, with flexible visualization options and an extensible condition framework.

---

# Page: Metric Utilities

# Metric Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/utils/metrics.py](deepchecks/utils/metrics.py)

</details>



This document covers the utility functions provided by Deepchecks for metric calculations, manipulations, and representations. These utilities are core components used throughout the framework for performance evaluation, score calculations, and metric processing. For related information about drift detection metrics, see [Drift Detection](#6.1).

## Overview

The Metric Utilities module provides essential functions for working with metrics across various validation checks in Deepchecks. These utilities handle common operations like:

- Calculating relative gains between scores
- Extracting readable names from metric objects 
- Averaging scores across multiple classes
- Validating label values

These functions serve as the foundation for many performance-related operations throughout Deepchecks' tabular, vision, and NLP modules.

```mermaid
graph TD
    subgraph "Deepchecks Framework"
        A["Checks"] --> B["Metric Utilities"]
        C["Performance Evaluation"] --> B
        D["Results Display"] --> B
        
        B -->|"Score Processing"| E["get_gain()"]
        B -->|"Metric Identification"| F["get_scorer_name()"]
        B -->|"Multi-class Handling"| G["averaging_mechanism()"] 
        B -->|"Data Validation"| H["is_label_none()"]
    end
```

Sources: [deepchecks/utils/metrics.py:11-96]()

## Core Functions

The Metric Utilities module provides four primary functions, each serving a specific purpose in the metric calculation pipeline:

### get_gain()

The `get_gain()` function calculates a normalized improvement ratio between a base score and an improved score, relative to a perfect score.

```mermaid
graph LR
    A["base_score"] --> D["get_gain()"]
    B["score"] --> D
    C["perfect_score"] --> D
    E["max_gain"] --> D
    D --> F["normalized_gain"]
```

This function has several behaviors based on input values:
- If base_score equals perfect_score, it returns 0 (no possible improvement)
- If the score is worse than base_score, it returns a negative value (capped at -max_gain)
- If the score is better than base_score, it returns a positive value (capped at max_gain)
- Otherwise, it returns the ratio of actual improvement to potential improvement

Sources: [deepchecks/utils/metrics.py:23-38]()

### get_scorer_name()

The `get_scorer_name()` function extracts a human-readable name from different types of metric scorers:

```mermaid
graph LR
    subgraph "Input Types"
        A["String (e.g. 'f1_score')"] 
        B["Function (e.g. accuracy_score)"]
        C["Sklearn Scorer (e.g. make_scorer)"]
        D["Custom Scorer Object"]
    end
    
    A & B & C & D --> E["get_scorer_name()"]
    E --> F["Metric Name String"]
```

This function handles different input types:
- String names (removing '_per_class' suffix if present)
- Functions with `__name__` attribute
- sklearn `_BaseScorer` objects
- Other scorer objects (falls back to class name)

Sources: [deepchecks/utils/metrics.py:41-49]()

### averaging_mechanism()

The `averaging_mechanism()` function implements different strategies for averaging per-class metric scores:

```mermaid
graph TD
    A["scores_per_class"] --> E["averaging_mechanism()"]
    B["averaging_method"] --> E
    C["weights (optional)"] --> E
    
    E -->|"'binary'"| F["Score for Positive Class"]
    E -->|"'per_class'"| G["Array of Per-Class Scores"]
    E -->|"'macro'"| H["Mean of All Class Scores"]
    E -->|"'weighted'"| I["Weighted Mean of Scores"]
```

The function supports four averaging methods:
1. **binary**: Returns the score for the positive class (index 1), only for binary classification
2. **per_class**: Returns the array of scores for each class
3. **macro**: Returns the simple mean of scores across all classes
4. **weighted**: Returns a weighted mean based on provided weights

Sources: [deepchecks/utils/metrics.py:52-88]()

### is_label_none()

The `is_label_none()` function checks if a label value is None/null:

```mermaid
graph LR
    A["label"] --> B["is_label_none()"]
    B --> C["boolean result"]
```

This function handles:
- Single scalar labels
- Vector or array-like labels with potential null values

Sources: [deepchecks/utils/metrics.py:91-96]()

## Usage Patterns

The metric utilities are used extensively throughout Deepchecks for different purposes:

| Function | Common Usage | Example Context |
|----------|--------------|-----------------|
| `get_gain()` | Calculating relative improvement | Comparing model versions or data splits |
| `get_scorer_name()` | Extracting readable metric names | Displaying results in check outputs |
| `averaging_mechanism()` | Aggregating multi-class metrics | Performance evaluation in classification tasks |
| `is_label_none()` | Validating data integrity | Pre-processing checks on datasets |

### Metric Flow in Check Execution

The following diagram illustrates how metric utilities fit into the check execution process:

```mermaid
sequenceDiagram
    participant Check
    participant AvgMech as averaging_mechanism()
    participant GetGain as get_gain()
    participant GetName as get_scorer_name()
    participant Result as CheckResult
    
    Check->>Check: Calculate per-class scores
    Check->>AvgMech: Average scores
    AvgMech-->>Check: Return averaged score
    Check->>GetGain: Calculate normalized improvement
    GetGain-->>Check: Return gain value
    Check->>GetName: Get metric name for display
    GetName-->>Check: Return display name
    Check->>Result: Create result with metrics
    Note over Result: Display metric information in visualization
```

Sources: [deepchecks/utils/metrics.py:11-96]()

## Integration with Deepchecks Modules

The metric utilities are used across the various modules in Deepchecks:

### Tabular Module

In the tabular module, these utilities support classification and regression metrics, particularly for:
- Performance comparison between train and test datasets
- Per-class performance analysis
- Feature-based segmented performance evaluation

### Vision Module

In the vision module, these utilities support:
- Classification metrics for image analysis
- Object detection metrics like mAP (mean Average Precision)
- Per-class performance for multi-class image classification

### NLP Module

In the NLP module, these utilities support:
- Text classification metrics
- Token-level performance evaluation
- Segmented analysis of text properties

## API Reference

| Function | Parameters | Return Type | Description |
|----------|------------|-------------|-------------|
| `get_gain(base_score, score, perfect_score, max_gain)` | float, float, float, float | float | Calculates normalized gain between scores |
| `get_scorer_name(scorer)` | Union[str, callable, object] | str | Extracts name from a scorer object |
| `averaging_mechanism(averaging_method, scores_per_class, weights=None)` | str, array-like, array-like | Union[np.ndarray, float] | Averages per-class scores |
| `is_label_none(label)` | Any | bool | Checks if a label is None/null |

Sources: [deepchecks/utils/metrics.py:11-96]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/scripts/update_version.sh](.github/scripts/update_version.sh)
- [.github/workflows/benchmark-history.yml](.github/workflows/benchmark-history.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/conda_publish.yml](.github/workflows/conda_publish.yml)
- [.github/workflows/docs-generation.yml](.github/workflows/docs-generation.yml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/label-new-issue.yml](.github/workflows/label-new-issue.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/pr.yaml](.github/workflows/pr.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.licenserc_fix.yaml](.licenserc_fix.yaml)
- [DESCRIPTION.rst](DESCRIPTION.rst)
- [MANIFEST.in](MANIFEST.in)
- [VERSION](VERSION)
- [deepchecks/analytics/__init__.py](deepchecks/analytics/__init__.py)
- [docs/source/_static/switcher.json](docs/source/_static/switcher.json)
- [docs/source/general/usage/ci_cd.rst](docs/source/general/usage/ci_cd.rst)
- [makefile](makefile)
- [requirements/dev-nlp-requirements.txt](requirements/dev-nlp-requirements.txt)
- [requirements/dev-requirements.txt](requirements/dev-requirements.txt)
- [requirements/nlp-requirements.txt](requirements/nlp-requirements.txt)
- [setup.py](setup.py)

</details>



This page provides essential information for developers contributing to the Deepchecks project. It covers the development environment setup, build system, testing infrastructure, CI/CD pipelines, documentation procedures, and release process. For specific information about the architecture and components, see [Architecture](#2).

## Setting Up the Development Environment

Deepchecks supports Python 3.6 to 3.10 and uses a Makefile-based build system to standardize the development workflow.

### Prerequisites

- Python 3.6-3.10
- Git
- Make (for Unix-based systems) or equivalent for Windows

### Initial Setup

```bash
# Clone the repository
git clone https://github.com/deepchecks/deepchecks
cd deepchecks

# Create virtual environment and install dependencies
make env
make requirements
make dev-requirements

# For NLP module development
make dev-nlp-requirements

# Install in development mode
make develop
```

The `make env` command creates a virtual environment and the subsequent commands install the necessary dependencies for development, including testing tools and documentation generators.

Sources: [makefile:139-153](), [makefile:178-208](), [setup.py:18-20]()

### Key Make Commands

| Command | Description |
|---------|-------------|
| `make env` | Creates a Python virtual environment |
| `make requirements` | Installs main dependencies |
| `make dev-requirements` | Installs development dependencies |
| `make test` | Runs the test suite |
| `make validate` | Runs code style checks (pylint & docstring) |
| `make docs` | Builds documentation |
| `make clean` | Cleans build artifacts |
| `make trailing-spaces` | Removes trailing whitespaces from Python files |

Sources: [makefile:85-137](), [makefile:212-229](), [makefile:232-245]()

## Development Workflow

### Contribution Process Diagram

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Set Up Environment"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Validate Code Style"]
    F --> G["Build Documentation"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J["CI Checks Pass?"]
    J -->|Yes| K["Merge to Main"]
    J -->|No| D
    K --> L["Release Process"]
```

### Code Style and Validation

Deepchecks enforces code style through linting tools:

- **pylint**: For general code quality
- **pydocstyle**: For docstring validation
- **flake8**: For PEP 8 compliance

Run validation with:

```bash
make validate
```

This runs both code style checks (`pylint`) and docstring checks (`pydocstyle`).

Sources: [makefile:214-229](), [requirements/dev-requirements.txt:3-9](), [.github/workflows/lint.yml:1-68]()

## CI/CD Pipelines

Deepchecks uses GitHub Actions for continuous integration and delivery. The CI/CD system automates testing, validation, documentation building, and releases.

### CI/CD Architecture

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        A["Build Workflow"]
        B["Lint Workflow"]
        C["Documentation Workflow"]
        D["Release Workflow"]
    end
    
    E["Code Push/PR"] --> A & B & C
    F["Tag Push"] --> D
    
    A --> G["Test on Multiple Python Versions"]
    A --> H["Test on Windows"]
    A --> I["Test with Different scikit-learn Versions"]
    A --> J["Coverage Reporting"]
    
    B --> K["Code Style Checks"]
    B --> L["Docstring Checks"]
    B --> M["License Checks"]
    
    C --> N["Build Documentation"]
    C --> O["Validate Examples"]
    C --> P["Deploy Documentation"]
    
    D --> Q["Build Package"]
    D --> R["Publish to PyPI"]
    D --> S["Create GitHub Release"]
```

### Main CI Workflows

1. **Build Workflow** (`build.yml`): Runs on push to main and PRs
   - Runs tests on Python 3.8 and 3.9
   - Tests tabular module on Python 3.6
   - Tests on Windows
   - Tests with multiple scikit-learn versions
   - Reports code coverage

2. **Lint Workflow** (`lint.yml`): Checks code style
   - Runs pylint
   - Checks docstrings with pydocstyle
   - Verifies license headers

3. **Documentation Workflow** (`docs.yaml`): Builds and publishes docs
   - Builds Sphinx documentation
   - Validates examples
   - Deploys to GitHub Pages

4. **Release Workflow** (`release.yml`): Triggered on version tags
   - Builds distribution packages
   - Publishes to PyPI
   - Creates GitHub release

Sources: [.github/workflows/build.yml:11-178](), [.github/workflows/lint.yml:11-68](), [.github/workflows/docs.yaml:11-89](), [.github/workflows/release.yml:11-77]()

## Testing Infrastructure

### Test Organization

```mermaid
flowchart TD
    A["tests/"] --> B["tabular/"]
    A --> C["vision/"]
    A --> D["nlp/"]
    A --> E["base/"]
    A --> F["serialization/"]
    
    B --> G["checks/"]
    B --> H["suites/"]
    
    C --> I["checks/"]
    C --> J["gpu_tests/"]
    
    D --> K["checks/"]
    D --> L["properties/"]
    
    E --> M["checks/"]
    E --> N["context/"]
```

### Running Tests

Use the Makefile to run tests:

```bash
# Run all tests
make test

# Run specific test directory or file
make test args=tests/tabular

# Run with coverage
make coverage

# Run on Windows
make test-win

# Run tabular tests only
make test-tabular-only
```

The test infrastructure leverages pytest and includes fixtures for common test scenarios.

Sources: [makefile:232-276](), [requirements/dev-requirements.txt:11-19](), [.github/workflows/build.yml:27-40]()

## Documentation System

Deepchecks uses Sphinx for documentation, with support for API reference documentation, user guides, and examples.

### Documentation Build Process

```mermaid
sequenceDiagram
    participant Developer
    participant Makefile
    participant Sphinx
    participant GitHub
    
    Developer->>Makefile: make docs
    Makefile->>Sphinx: sphinx-build
    Sphinx->>Sphinx: Process RST Files
    Sphinx->>Sphinx: Generate API Docs
    Sphinx->>Sphinx: Build HTML
    Sphinx->>Makefile: Return HTML
    Makefile->>Developer: Show results
    
    Developer->>GitHub: Push changes
    GitHub->>GitHub Actions: Trigger docs workflow
    GitHub Actions->>Sphinx: Build docs
    Sphinx->>GitHub Pages: Deploy
```

### Building Documentation

```bash
# Build documentation
make docs

# Show documentation in browser
make show-docs

# Validate examples
make validate-examples
```

The documentation source files are in the `docs/source/` directory, with the main configuration in `docs/source/conf.py`.

Sources: [makefile:402-425](), [.github/workflows/docs.yaml:11-89](), [docs/source/_static/switcher.json:1-40]()

## Versioning and Packaging

Deepchecks follows semantic versioning. The version is stored in the `VERSION` file at the repository root.

### Release Process

```mermaid
flowchart TD
    A["Update VERSION File"] --> B["Create Git Tag"]
    B --> C["Push Tag to GitHub"]
    C --> D["GitHub Actions Release Workflow"]
    D --> E["Build Distribution"]
    E --> F["Publish to PyPI"]
    E --> G["Create GitHub Release"]
    F & G --> H["Update Documentation"]
```

### Building and Publishing Packages

```bash
# Build distribution packages
make dist

# Upload to PyPI
make upload

# Test upload to TestPyPI
make test-upload

# Full release process
make release
```

The package configuration is defined in `setup.py`, which reads dependencies from the `requirements/` directory.

Sources: [setup.py:11-170](), [VERSION:1](), [makefile:355-397](), [.github/workflows/release.yml:11-77]()

## License Compliance

Deepchecks is distributed under the GNU Affero General Public License (AGPL) version 3 or later. All contributions must comply with this license.

The license header is enforced on all source files using a license check workflow:

```bash
make license-check
```

This command verifies that all source files contain the appropriate license header.

Sources: [.licenserc_fix.yaml:1-46](), [.github/workflows/lint.yml:11-68]()

## Dependency Management

Dependencies are organized in multiple requirements files:

| File | Purpose |
|------|---------|
| `requirements/requirements.txt` | Core dependencies |
| `requirements/vision-requirements.txt` | Vision module dependencies |
| `requirements/nlp-requirements.txt` | NLP module dependencies |
| `requirements/nlp-prop-requirements.txt` | NLP properties dependencies |
| `requirements/dev-requirements.txt` | Development tools |
| `requirements/dev-nlp-requirements.txt` | NLP development tools |

The `setup.py` script reads these files to define the package requirements and extras.

Sources: [setup.py:79-117](), [requirements/dev-requirements.txt:1-57](), [requirements/nlp-requirements.txt:1-9](), [requirements/dev-nlp-requirements.txt:1-8]()

## Troubleshooting Common Issues

### Environment Setup Issues

- **Missing dependencies**: Ensure you've run both `make requirements` and `make dev-requirements`
- **Version conflicts**: Check Python version compatibility (3.6-3.10)
- **GPU support**: For vision tests with GPU, use `make vision-gpu-tests`

### Testing Issues

- **Test failures**: Make sure all dependencies are installed correctly
- **Environment detection**: Some tests may behave differently based on the environment

### Documentation Issues

- **Build errors**: Check for RST syntax errors in docstrings
- **Missing dependencies**: Ensure you've installed `doc-requirements`

---

# Page: CI/CD and Build System

# CI/CD and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark-history.yml](.github/workflows/benchmark-history.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/docs-generation.yml](.github/workflows/docs-generation.yml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/pr.yaml](.github/workflows/pr.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/source/general/usage/ci_cd.rst](docs/source/general/usage/ci_cd.rst)
- [makefile](makefile)
- [requirements/dev-nlp-requirements.txt](requirements/dev-nlp-requirements.txt)
- [requirements/dev-requirements.txt](requirements/dev-requirements.txt)
- [requirements/nlp-requirements.txt](requirements/nlp-requirements.txt)

</details>



This document covers the Continuous Integration/Continuous Deployment (CI/CD) and build system used in the Deepchecks repository. It explains how development, testing, and release processes are automated through GitHub Actions workflows and Makefile-based build commands. For information about testing infrastructure specifically, see [Testing Infrastructure](#7.2).

## Overview

Deepchecks uses a comprehensive build system managed through a Makefile and several GitHub Actions workflows to automate testing, linting, documentation building, and package releases. This infrastructure ensures code quality and consistent builds across different environments.

```mermaid
graph TD
    subgraph "CI/CD System Overview"
        A["GitHub Actions Workflows"] --> B["Testing"]
        A --> C["Linting"]
        A --> D["Documentation Generation"]
        A --> E["Package Release"]
        
        F["Makefile System"] --> G["Development Environment"]
        F --> H["Local Testing"]
        F --> I["Documentation Building"]
        F --> J["Package Building"]
        
        B --> K["Multiple Python Versions"]
        B --> L["Multiple OS Platforms"]
        B --> M["Multiple Scikit-learn Versions"]
        
        E --> N["PyPI Publishing"]
        E --> O["GitHub Release"]
        
        G --> P["Virtual Environment"]
        G --> Q["Dependencies Installation"]
    end
```

Sources: [.github/workflows/build.yml:1-196](), [makefile:1-489]()

## Build System (Makefile)

The build system is centered around a comprehensive Makefile that provides standardized commands for development, testing, building, and release tasks.

### Environment Setup

The Makefile provides commands to set up development environments with appropriate dependencies:

| Command | Description |
|---------|-------------|
| `make env` | Creates Python virtual environment |
| `make requirements` | Installs all dependencies (core, vision, NLP) |
| `make vision-requirements` | Installs core and vision dependencies only |
| `make dev-requirements` | Installs development tools (testing, linting) |
| `make doc-requirements` | Installs documentation dependencies |

Environment setup follows a dependency chain that ensures proper installation order:

```mermaid
graph TD
    A["make env"] --> B["Virtual Environment Creation"]
    B --> C["venv/bin/python"]
    
    D["make requirements"] --> A
    D --> E["vision-torch-tf-setup"]
    E --> F["Install Framework Dependencies"]
    F --> G["Install PyTorch/TensorFlow"]
    F --> H["Configure GPU if available"]
    
    D --> I["Install Core Requirements"]
    D --> J["Install Vision Requirements"]
    D --> K["Install NLP Requirements"]
    
    L["make dev-requirements"] --> A
    L --> M["Install Testing Tools"]
    M --> N["pytest, pylint, flake8"]
    
    O["make doc-requirements"] --> A
    O --> P["Install Documentation Tools"]
    P --> Q["sphinx, jupyter"]
```

Sources: [makefile:138-211]()

### Testing Commands

The Makefile provides several commands for executing tests:

| Command | Description |
|---------|-------------|
| `make test [args="..."]` | Run tests with optional pytest arguments |
| `make test-win` | Run tests on Windows platform |
| `make test-tabular-only` | Run only tabular module tests |
| `make coverage` | Generate test coverage report |
| `make coveralls` | Run coverage and submit to coveralls |

Sources: [makefile:232-283]()

### Build and Release Commands

The Makefile includes commands for package building and release:

| Command | Description |
|---------|-------------|
| `make dist` | Create distribution packages (sdist and wheel) |
| `make upload` | Upload packages to PyPI |
| `make test-upload` | Upload packages to TestPyPI |
| `make release` | Combined dist and upload |

These commands handle the packaging and distribution of the Deepchecks library.

Sources: [makefile:355-386]()

### Documentation Commands

Documentation generation is handled through these commands:

| Command | Description |
|---------|-------------|
| `make docs` | Build HTML documentation |
| `make validate-examples` | Validate example notebooks |
| `make show-docs` | Start local web server for docs |
| `make links-check` | Check for broken links |

Sources: [makefile:400-471]()

## GitHub Actions Workflows

The CI/CD pipeline is implemented through several GitHub Actions workflows that automate testing, building, and releasing processes.

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        A["build.yml"] --> B["Test on Multiple Python Versions"]
        A --> C["Test on Multiple OS"]
        A --> D["Test with Different Scikit-learn Versions"]
        A --> E["Coverage Reporting"]
        A --> F["Dependency License Check"]
        
        G["release.yml"] --> H["Package Building"]
        G --> I["PyPI Publishing"]
        G --> J["GitHub Release Creation"]
        
        K["docs.yaml"] --> L["Documentation Building"]
        K --> M["Example Validation"]
        K --> N["Documentation Publishing"]
        
        O["lint.yml"] --> P["Pylint Analysis"]
        O --> Q["Docstring Checking"]
        O --> R["Import Order Checking"]
        O --> S["License Header Checking"]
        
        T["pr.yaml"] --> U["PR Label Validation"]
    end
```

Sources: [.github/workflows/build.yml:1-196](), [.github/workflows/release.yml:1-77](), [.github/workflows/docs.yaml:1-89](), [.github/workflows/lint.yml:1-68](), [.github/workflows/pr.yaml:1-34]()

### Build Workflow

The primary workflow for testing and validating code changes.

**Triggers:**
- Push to `main` branch
- Pull requests to `main` or `nlp-base` branches

**Key Jobs:**
1. Tests on Python 3.8/3.9
2. Coverage reporting
3. Python 3.6 tabular tests
4. Windows platform tests
5. Multiple scikit-learn version compatibility
6. Dependency license compliance check

Sources: [.github/workflows/build.yml:13-17](), [.github/workflows/build.yml:27-121]()

### Release Workflow

Handles the process of creating and publishing releases.

**Triggers:**
- Tag push matching version pattern `[0-9]+.[0-9]+.[0-9]+`

**Key Steps:**
1. Build Python package
2. Publish to PyPI
3. Create GitHub release with artifacts

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub
    participant Actions as "GitHub Actions"
    participant PyPI
    
    Developer->>GitHub: Push version tag (v1.2.3)
    GitHub->>Actions: Trigger release.yml workflow
    
    Actions->>Actions: Setup Python 3.9
    Actions->>Actions: Run "make release version=$TAG"
    Note over Actions: Builds sdist and wheel packages
    
    Actions->>PyPI: Upload packages via Twine
    Actions->>GitHub: Create GitHub Release
    Actions->>GitHub: Attach built artifacts
    
    GitHub->>Developer: Notify release complete
```

Sources: [.github/workflows/release.yml:13-76]()

### Documentation Workflow

Builds and publishes the documentation.

**Triggers:**
- Push to `main` branch
- Pull requests to `main`, `nlp-base`, or version branches
- Manual trigger

**Key Steps:**
1. Build documentation using Sphinx
2. Validate examples
3. Upload documentation artifact
4. Publish to GitHub Pages (when not a PR)

Sources: [.github/workflows/docs.yaml:14-89]()

### Lint Workflow

Ensures code quality standards.

**Triggers:**
- Push to `main` branch
- Pull requests to `main` or `nlp-base` branches

**Jobs:**
1. `pylint`: Run Pylint and flake8
2. `docstring`: Check docstring style
3. `license-check`: Verify license headers

Sources: [.github/workflows/lint.yml:14-67]()

### PR Workflow

Enforces pull request standards.

**Triggers:**
- Opening, updating, or changing labels on pull requests

**Jobs:**
1. Validate that PRs have required labels
2. Validate that PRs don't have forbidden labels

Sources: [.github/workflows/pr.yaml:12-34]()

## Dependencies Management

The repository manages dependencies through several requirements files:

| File | Purpose |
|------|---------|
| `requirements.txt` | Core dependencies |
| `vision-requirements.txt` | Vision module dependencies |
| `nlp-requirements.txt` | NLP module dependencies |
| `dev-requirements.txt` | Development dependencies |
| `dev-nlp-requirements.txt` | NLP development dependencies |

These files are used by both the Makefile and GitHub Actions workflows to ensure consistent environments.

```mermaid
graph TD
    subgraph "Dependencies Structure"
        A["requirements/"] --> B["requirements.txt"]
        A --> C["vision-requirements.txt"]
        A --> D["nlp-requirements.txt"]
        A --> E["dev-requirements.txt"]
        A --> F["dev-nlp-requirements.txt"]
        
        G["make requirements"] --> B
        G --> C
        G --> D
        
        H["make dev-requirements"] --> E
        
        I["make dev-nlp-requirements"] --> F
        
        J["GitHub Actions Setup"] --> G
        J --> H
        J --> I
        
        K["Special Dependencies"] --> L["PyTorch/TensorFlow"]
        K --> M["scikit-learn Version Matrix"]
    end
```

Sources: [makefile:176-211](), [requirements/dev-requirements.txt:1-58](), [requirements/nlp-requirements.txt:1-9](), [requirements/dev-nlp-requirements.txt:1-8](), [.github/workflows/build.yml:92-120]()

## Environment Configuration

The CI/CD system is configured to test across multiple environments:

1. **Python Versions**:
   - Python 3.8 and 3.9 for primary tests
   - Python 3.6 for tabular module tests

2. **Operating Systems**:
   - Ubuntu 22.04 for Linux tests
   - Windows for Windows-specific tests

3. **Special Environment Variables**:
   - `DISABLE_DEEPCHECKS_ANONYMOUS_TELEMETRY`: Disables telemetry in CI
   - `FAIL_ON_DEEPCHECKS_DEPRECATION_WARNINGS`: Makes deprecation warnings errors
   - `WANDB_MODE=offline`: Runs wandb in offline mode for docs

Sources: [.github/workflows/build.yml:23-25](), [.github/workflows/build.yml:30-32](), [.github/workflows/build.yml:81-90](), [.github/workflows/docs.yaml:31-34]()

## Using Deepchecks in CI/CD

In addition to the CI/CD system for developing Deepchecks itself, the library is designed to be integrated into ML workflows for users. Deepchecks can be incorporated into CI/CD pipelines to validate data and models as part of an automated workflow.

### GitHub Actions Integration

Users can integrate Deepchecks into their own GitHub Actions workflows to validate ML models:

```yaml
name: Model Training and Validation
on:
  push:
    branches: [ main ]
jobs:
  build:
    runs-on: ubuntu-22.04
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: 3.8
      - name: Install dependencies
        run: pip install deepchecks
      - name: Validate Data
        run: python validate_data.py
      - name: Train Model
        run: python train_model.py
      - name: Validate Model
        run: python validate_model.py
```

### Airflow Integration

Deepchecks can also be integrated with Apache Airflow for more complex ML workflows:

```python
from airflow import DAG
from airflow.operators.python_operator import PythonOperator, ShortCircuitOperator

dag = DAG(
    'ml_model_validation',
    schedule_interval='@daily',
    start_date=datetime(2023, 1, 1)
)

validate_data = ShortCircuitOperator(
    task_id='validate_data',
    python_callable=run_data_validation,
    dag=dag
)

train_model = PythonOperator(
    task_id='train_model',
    python_callable=train_model_function,
    dag=dag
)

validate_model = ShortCircuitOperator(
    task_id='validate_model',
    python_callable=run_model_validation,
    dag=dag
)

validate_data >> train_model >> validate_model
```

Sources: [docs/source/general/usage/ci_cd.rst:100-144](), [docs/source/general/usage/ci_cd.rst:147-186]()

## Release Process

The release process is fully automated through the GitHub Actions workflows and Makefile commands:

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub
    participant GHActions as "GitHub Actions"
    participant PyPI
    
    Developer->>GitHub: Create and push version tag (v1.2.3)
    GitHub->>GHActions: Trigger release.yml workflow
    
    GHActions->>GHActions: Set up Python environment
    GHActions->>GHActions: Run "make release version=$TAG"
    Note over GHActions: make release:
      - Creates sdist & wheel
      - Uploads to PyPI
    
    GHActions->>PyPI: Upload packages via twine
    GHActions->>GitHub: Create GitHub Release
    GHActions->>GitHub: Attach package artifacts
    
    GitHub->>Developer: Release complete notification
```

Sources: [.github/workflows/release.yml:50-76](), [makefile:365-386]()

## Summary

The Deepchecks CI/CD and build system provides a comprehensive framework for ensuring code quality, testing across diverse environments, and automating the release process. The combination of a feature-rich Makefile and GitHub Actions workflows enables efficient development, testing, and distribution of the library.

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)

</details>



This document details the testing infrastructure of the Deepchecks library. It covers the pytest fixtures, test organization, and patterns used to ensure the reliability and quality of the codebase. For information about CI/CD pipelines and build processes, see [CI/CD and Build System](#7.1).

## Overview of Testing Framework

Deepchecks uses pytest as its primary testing framework. The testing infrastructure provides fixtures for creating datasets, models, and test environments that are reused across tests, ensuring consistency and reducing redundancy.

```mermaid
flowchart TD
    A["pytest Testing Framework"] --> B["Fixtures"]
    A --> C["Test Organization"]
    A --> D["Assertion Methods"]
    
    B --> E["Dataset Fixtures"]
    B --> F["Model Fixtures"]
    B --> G["Combined Dataset+Model Fixtures"]
    B --> H["Custom Check Fixtures"]
    B --> I["Utility Fixtures"]
    
    C --> J["Unit Tests"]
    C --> K["Integration Tests"]
    C --> L["Test Modules by Data Type"]
    
    L --> M["Tabular Tests"]
    L --> N["Vision Tests"]
    L --> O["NLP Tests"]
    L --> P["Core Tests"]
```

Sources: [tests/conftest.py:11-12]()

## Key Fixtures

The core of Deepchecks' testing infrastructure is a set of reusable pytest fixtures defined in `conftest.py`. These fixtures provide standardized datasets and models for consistent testing across the entire library.

### Dataset Fixtures

Dataset fixtures create instances of `Dataset` objects with common datasets used in machine learning, primarily:

- Iris dataset (classification)
- Diabetes dataset (regression)
- Lending Club dataset (real-world financial data)

Each dataset is available in different configurations (raw dataframes, Dataset objects, train/test splits).

```mermaid
classDiagram
    class "Dataset Fixtures" {
        +iris_clean(): DataFrame
        +iris(): DataFrame
        +iris_dataset(): Dataset
        +iris_labeled_dataset(): Dataset
        +iris_dataset_single_class(): Dataset
        +iris_split_dataset(): (Dataset, Dataset)
        +diabetes_df(): DataFrame
        +diabetes(): (Dataset, Dataset)
    }
    
    class "Custom Datasets" {
        +multi_index_dataframe(): DataFrame
    }
    
    "Dataset Fixtures" -- "Custom Datasets"
```

Sources: [tests/conftest.py:41-55](), [tests/conftest.py:58-70](), [tests/conftest.py:89-104](), [tests/conftest.py:118-120](), [tests/conftest.py:144-150](), [tests/conftest.py:154-159]()

### Model Fixtures

Model fixtures provide pre-trained machine learning models for testing model-based checks:

- AdaBoostClassifier
- RandomForestClassifier
- GradientBoostingRegressor
- Pipeline models with preprocessing steps

```mermaid
classDiagram
    class "Model Fixtures" {
        +diabetes_model(): GradientBoostingRegressor
        +iris_adaboost(): AdaBoostClassifier
        +iris_random_forest(): RandomForestClassifier
        +iris_random_forest_single_class(): RandomForestClassifier
    }
    
    class "Models" {
        <<interface>>
        +fit(X, y)
        +predict(X)
    }
    
    "Model Fixtures" ..> "Models" : creates
```

Sources: [tests/conftest.py:73-78](), [tests/conftest.py:108-114](), [tests/conftest.py:124-130](), [tests/conftest.py:134-141]()

### Combined Dataset and Model Fixtures

For testing checks that require both datasets and models, combined fixtures provide train/test datasets and a fitted model as a tuple:

```mermaid
flowchart TD
    A["Combined Fixtures"] --> B["diabetes_split_dataset_and_model"]
    A --> C["iris_split_dataset_and_model"]
    A --> D["iris_split_dataset_and_model_rf"]
    A --> E["lending_club_split_dataset_and_model"]
    A --> F["iris_split_dataset_and_model_single_feature"]
    
    subgraph "Return Type"
        G["(Dataset train, Dataset test, Model model)"]
    end
    
    B & C & D & E & F --> G
```

Sources: [tests/conftest.py:82-85](), [tests/conftest.py:163-168](), [tests/conftest.py:172-176](), [tests/conftest.py:180-188](), [tests/conftest.py:192-197]()

### Special Purpose Fixtures

Additional fixtures for specific testing needs:

- `set_numpy_seed`: For deterministic testing with random components
- `simple_custom_plt_check`: An example custom check with matplotlib visualization

Sources: [tests/conftest.py:35-38](), [tests/conftest.py:200-223]()

## Test Organization Pattern

Tests in Deepchecks are organized according to the following patterns:

1. **Module-specific tests**: Tests are grouped by module (core, tabular, vision, NLP)
2. **Check-specific tests**: Each check has its own test file or set of test functions
3. **Utility tests**: Tests for utility functions and helper classes

## Test Execution Flow

The following diagram illustrates how a typical test uses fixtures and asserts expectations:

```mermaid
sequenceDiagram
    participant Test as Test Function
    participant Fixture as pytest Fixture
    participant Check as Deepchecks Check
    participant Dataset as Dataset Object
    participant Model as ML Model
    
    Test->>Fixture: Request dataset and model fixtures
    Fixture->>Dataset: Create dataset(s)
    Fixture->>Model: Create and train model
    Fixture-->>Test: Return dataset(s) and model
    
    Test->>Check: Create check
    Test->>Check: Run check with dataset(s) and model
    Check->>Dataset: Access data features
    Check->>Model: Get predictions
    Check-->>Test: Return CheckResult
    
    Test->>Test: Assert conditions on CheckResult
```

## Example: Custom Check Fixture

The `simple_custom_plt_check` fixture demonstrates creating a custom check for testing. It defines a `DatasetSizeComparison` check that compares the sizes of train and test datasets:

```python
class DatasetSizeComparison(TrainTestCheck):
    """Check which compares the sizes of train and test datasets."""
    
    def run_logic(self, context: Context) -> CheckResult:
        # Get train and test sizes
        train_size = context.train.n_samples
        test_size = context.test.n_samples
        
        # Create result data
        sizes = {'Train': train_size, 'Test': test_size}
        sizes_df_for_display = pd.DataFrame(sizes, index=['Size'])
        
        # Define display function for visualization
        def graph_display():
            plt.bar(sizes.keys(), sizes.values(), color='green')
            plt.xlabel('Dataset')
            plt.ylabel('Size')
            plt.title('Datasets Size Comparison')
        
        return CheckResult(sizes, display=[sizes_df_for_display, graph_display])
```

Sources: [tests/conftest.py:200-223]()

## Fixture Scope Management

Pytest fixtures in Deepchecks use different scopes to optimize test execution:

| Fixture Scope | Purpose | Examples |
|---------------|---------|----------|
| `function` | Reset before each test | `set_numpy_seed` |
| `session` | Created once for test session | `iris_dataset`, `diabetes_model` |

The session scope is used for fixtures that are expensive to create (like loading datasets or training models) and don't change between tests, improving test execution speed.

Sources: [tests/conftest.py:35-36](), [tests/conftest.py:41-42]()

## Testing Best Practices

When working with Deepchecks' testing infrastructure:

1. **Use existing fixtures**: Leverage the pre-defined fixtures for datasets and models
2. **Scope appropriately**: Use the right fixture scope for performance
3. **Deterministic tests**: Use `set_numpy_seed` for tests with random components
4. **Test visualization elements**: Test both the data results and visual elements
5. **Test failures**: Ensure checks fail predictably when they should
6. **Parametrize tests**: Use pytest's parametrization for multiple test cases

## Specialized Testing Features

### Dataset Variants

The testing infrastructure provides multiple variants of the same dataset to support different testing scenarios:

- Raw dataframes (e.g., `iris()`)
- Deepchecks Dataset objects (e.g., `iris_dataset()`)
- Single-class variants (e.g., `iris_dataset_single_class()`)
- Train/test splits (e.g., `iris_split_dataset()`)

Sources: [tests/conftest.py:89-150]()

### Model Variants

Similarly, multiple model variants are available:

- Different algorithm types (RandomForest, AdaBoost, GradientBoosting)
- Models trained on subsets of data
- Models with preprocessing pipelines

Sources: [tests/conftest.py:108-141](), [tests/conftest.py:180-188]()

### Customizable Test Setup

The modular nature of the fixtures allows for highly customizable test setups, enabling testing of complex scenarios and edge cases that may occur in real-world usage of Deepchecks.

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/getting-started/index.rst](docs/source/getting-started/index.rst)
- [docs/source/index.rst](docs/source/index.rst)

</details>



This page explains the documentation system used in the Deepchecks project, focusing on how documentation is generated, structured, and maintained. For information about CI/CD and build processes, see [CI/CD and Build System](#7.1).

## Overview

Deepchecks uses [Sphinx](https://www.sphinx-doc.org/) as its documentation generation framework, with several extensions to enhance functionality. The documentation system generates comprehensive API references, guides, and examples from source code, docstrings, and dedicated tutorial files.

```mermaid
graph TD
    subgraph "Documentation System Components"
        A["Source Code + Docstrings"] --> B["Sphinx Documentation Generator"]
        C["Tutorial/Example Files"] --> B
        D["Configuration (conf.py)"] --> B
        E["reStructuredText (.rst) Files"] --> B
        F["Custom Templates"] --> B
        
        B --> G["HTML Documentation"]
        B --> H["API Reference"]
        B --> I["Gallery Examples"]
        
        J["GitHub Actions"] --> K["Documentation Deployment"]
        K --> L["docs.deepchecks.com"]
    end
```

Sources: [docs/source/conf.py:1-574]()

## Documentation Structure

The Deepchecks documentation is organized into several main sections, with a hierarchical structure that helps users navigate between general concepts, API references, and domain-specific modules.

```mermaid
graph TD
    A["Root (index.rst)"] --> B["Getting Started"]
    A --> C["General Concepts"]
    A --> D["Tabular Module"]
    A --> E["Vision Module"]
    A --> F["NLP Module"]
    A --> G["API Reference"]
    
    B --> B1["Welcome"]
    B --> B2["Installation"]
    
    C --> C1["Concepts"]
    C --> C2["Usage Guides"]
    C --> C3["Tutorials"]
    
    D --> D1["Checks Gallery"]
    D --> D2["Tutorials"]
    D --> D3["Usage Guides"]
    
    E --> E1["Checks Gallery"]
    E --> E2["Tutorials"]
    E --> E3["Usage Guides"]
    
    F --> F1["Checks Gallery"]
    F --> F2["Tutorials"]
    F --> F3["Usage Guides"]
    
    G --> G1["Core API"]
    G --> G2["Tabular API"]
    G --> G3["Vision API"]
    G --> G4["NLP API"]
```

Sources: [docs/source/index.rst:1-47](), [docs/source/getting-started/index.rst:1-11]()

## Documentation Generation System

The documentation system uses several Sphinx extensions to automate generation from source code and examples, ensuring documentation stays up-to-date with code changes.

```mermaid
flowchart TD
    subgraph "Source Inputs"
        A1["Python Source Code (.py)"]
        A2["Docstrings"]
        A3["Example Scripts"]
        A4["Tutorials/Notebooks"]
        A5["RST Files"]
    end
    
    subgraph "Sphinx Processing"
        B1["autodoc"] --> C1["API Reference Generation"]
        B2["autosummary"] --> C2["API Summary Tables"]
        B3["sphinx_gallery"] --> C3["Gallery Generation"]
        B4["sphinx.ext.linkcode"] --> C4["Source Code Links"]
        B5["numpydoc"] --> C5["Docstring Formatting"]
    end
    
    subgraph "Output"
        D1["HTML Documentation"]
        D2["Interactive Examples"]
        D3["API Reference"]
        D4["Linked Source Code"]
    end
    
    A1 & A2 --> B1 & B2 & B4 & B5
    A3 & A4 --> B3
    A5 --> Sphinx
    
    C1 & C2 & C3 & C4 & C5 --> Sphinx["Sphinx Builder"]
    Sphinx --> D1 & D2 & D3 & D4
```

Sources: [docs/source/conf.py:75-91]()

## Core Sphinx Extensions

The Deepchecks documentation relies on several key Sphinx extensions that handle different aspects of the documentation generation process:

| Extension | Purpose |
|-----------|---------|
| `sphinx_gallery` | Generates galleries from Python scripts/notebooks, especially for check examples |
| `numpydoc` | Formats NumPy-style docstrings |
| `sphinx.ext.autodoc` | Automatically extracts documentation from docstrings |
| `sphinx.ext.autosummary` | Creates summary tables of modules/classes/functions |
| `sphinx.ext.linkcode` | Links documentation to source code on GitHub |
| `sphinx_copybutton` | Adds copy button to code blocks |
| `sphinx.ext.autosectionlabel` | Enables referencing sections by their title |
| `sphinx_design` | Provides design components like cards and tabs |

Sources: [docs/source/conf.py:75-91]()

## Gallery System for Examples and Tutorials

The sphinx-gallery extension plays a critical role in generating interactive examples and tutorials from Python scripts. This allows code examples to serve dual purposes: as executable demonstrations and as documentation.

```mermaid
flowchart TD
    A["Python Example Scripts"] --> B["sphinx_gallery"]
    A --> C["Executed Examples"]
    C --> D["Generated Outputs"]
    D --> E["Plots/Visualizations"]
    D --> F["Results"]
    
    B --> G["HTML Galleries"]
    E & F --> G
    
    subgraph "Gallery Directories"
        H1["tabular/auto_checks/"]
        H2["vision/auto_checks/"]
        H3["nlp/auto_checks/"]
        H4["tabular/auto_tutorials/"]
        H5["vision/auto_tutorials/"]
        H6["nlp/auto_tutorials/"]
    end
    
    G --> H1 & H2 & H3 & H4 & H5 & H6
```

Sources: [docs/source/conf.py:145-198]()

## Auto API Reference Generation

Deepchecks uses Sphinx's autodoc and autosummary extensions to automatically generate API documentation from docstrings in the source code.

```mermaid
flowchart TD
    A["Python Source Code"] --> B["Docstrings"]
    B --> C["autodoc Extension"]
    C --> D["autosummary Extension"]
    D --> E["API Reference Pages"]
    
    subgraph "Custom Processing"
        F["linkcode_resolve()"] --> G["GitHub Source Links"]
        H["get_check_example_api_reference()"] --> I["Links to Check Examples"]
    end
    
    E --> J["Complete API Documentation"]
    G & I --> J
    
    K["snake_case_to_camel_case()"] --> L["Class Name Formatting"]
```

Sources: [docs/source/conf.py:388-421](), [docs/source/conf.py:511-542](), [docs/source/conf.py:557-558]()

## Theme and Customization

The documentation uses the PyData Sphinx Theme with custom styling and navigation elements:

| Feature | Implementation |
|---------|---------------|
| Theme base | pydata_sphinx_theme |
| Custom CSS | _static/css/custom.css |
| Logo | _static/images/general/deepchecks-testing-logo.svg |
| Favicon | _static/favicons/favicon.ico |
| Navigation depth | 3 levels |
| Version switcher | For switching between different documentation versions |
| External links | Links to Monitoring, CI documentation |
| Social links | GitHub, Slack, PyPI |

Sources: [docs/source/conf.py:429-490]()

## Documentation Deployment

The documentation is built and deployed using a CI/CD pipeline triggered by GitHub Actions:

```mermaid
flowchart TD
    A["Code Changes"] --> B["GitHub Actions"]
    B --> C["Documentation Workflow"]
    C --> D["Build Documentation"]
    D --> E["Deploy to docs.deepchecks.com"]
    
    subgraph "Version Management"
        F["VERSION File"] --> G["Version Detection"]
        H["Git Branch"] --> G
        G --> I["Version Switcher Configuration"]
    end
    
    I --> D
```

Sources: [docs/source/conf.py:34-35](), [docs/source/conf.py:46-56](), [docs/source/conf.py:464-468]()

## Intersphinx Integration

Deepchecks documentation links to external libraries' documentation using intersphinx, enabling seamless cross-references:

| External Documentation | URL |
|-----------------------|-----|
| Python | https://docs.python.org/3 |
| deepchecks-mon | https://docs.deepchecks.com/monitoring/stable |
| pandas | https://pandas.pydata.org/docs/ |
| numpy | https://numpy.org/doc/stable/ |
| pytorch | https://pytorch.org/docs/stable/ |
| tensorflow | https://www.tensorflow.org/api_docs/python |

Sources: [docs/source/conf.py:93-107]()

## Integration with GitHub

The documentation system integrates with GitHub for:

1. Linking documentation directly to source code
2. Providing report issue links for each page
3. Version management based on Git branches and tags

```mermaid
flowchart TD
    A["Documentation Pages"] --> B["linkcode_resolve()"]
    B --> C["GitHub Source Links"]
    
    D["get_report_issue_url()"] --> E["GitHub Issue Templates"]
    
    F["Page Context"] --> G["GitHub Metadata"]
    G --> H["Repository"]
    G --> I["Branch/Tag"]
    G --> J["User"]
```

Sources: [docs/source/conf.py:388-421](), [docs/source/conf.py:544-554]()

## How to Write Documentation

When writing documentation for Deepchecks:

1. **API Documentation**: Write docstrings in NumPy style in source code files
2. **Tutorials/Examples**: Create Python scripts in the appropriate examples directory
3. **General Documentation**: Create or edit reStructuredText (.rst) files in the docs/source directory
4. **Cross-References**: Use intersphinx to link to external documentation
5. **Linking to Source**: Source links are automatically generated

The documentation will be automatically built from these sources when changes are pushed to the repository.

Sources: [docs/source/conf.py:1-574]()

---

# Page: Versioning and Packaging

# Versioning and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/scripts/update_version.sh](.github/scripts/update_version.sh)
- [.github/workflows/conda_publish.yml](.github/workflows/conda_publish.yml)
- [.github/workflows/label-new-issue.yml](.github/workflows/label-new-issue.yml)
- [.licenserc_fix.yaml](.licenserc_fix.yaml)
- [DESCRIPTION.rst](DESCRIPTION.rst)
- [MANIFEST.in](MANIFEST.in)
- [VERSION](VERSION)
- [deepchecks/analytics/__init__.py](deepchecks/analytics/__init__.py)
- [docs/source/_static/switcher.json](docs/source/_static/switcher.json)
- [setup.py](setup.py)

</details>



This document explains the versioning strategy and packaging configuration used in the Deepchecks library. It covers how versions are defined, validated, and updated, as well as how the package is structured, built, and published to distribution channels.

## 1. Version Management

Deepchecks follows a standardized versioning strategy based on semantic versioning principles, with extensions to support development and pre-release versions.

### 1.1 Version Format

The version string format follows Python's versioning specification (PEP 440), which is compatible with but slightly different from strict semantic versioning.

```mermaid
graph TD
    subgraph "Version Format"
        A["Major.Minor.Patch[.devN]"]
        B["0.18.0.dev1"]
        C["Semantic Versioning"]
        D["Python Versioning (PEP 440)"]
        
        A -->|"Example"| B
        C -->|"Extended by"| D
        D -->|"Defines"| A
    end
```

Sources: [VERSION:1](), [setup.py:28-40]()

The version string is stored in a dedicated `VERSION` file at the root of the repository. The `setup.py` script validates this version using a regular expression that ensures it complies with Python's versioning scheme.

### 1.2 Version Validation

Deepchecks implements validation for version strings to ensure they follow the required format:

```mermaid
flowchart TD
    A["Read version from VERSION file"] --> B["Validate against version regex"]
    B --> C{"Is valid?"}
    C -->|"Yes"| D["Use version for package"]
    C -->|"No"| E["Raise RuntimeError"]
```

Sources: [setup.py:43-62]()

The validation is implemented in the `is_correct_version_string` function which uses a regular expression to check if the version string follows Python's versioning specification. The function also accepts "dev" as a special case.

### 1.3 Version Update Process

Version updates are tied to git tags. A GitHub workflow script is used to update the VERSION file based on the git tags:

```mermaid
flowchart LR
    A["Git Tag Release"] --> B["update_version.sh"]
    B -->|"git describe --tags > VERSION"| C["VERSION file"]
    C --> D["setup.py reads VERSION"]
    D --> E["Package with correct version"]
```

Sources: [.github/scripts/update_version.sh:1-13]()

## 2. Package Configuration

The Deepchecks package is configured through `setup.py`, which defines the package metadata, dependencies, and structure.

### 2.1 Package Structure

The package has a main module with several specialized submodules:

```mermaid
graph TD
    subgraph "Deepchecks Package Structure"
        A["deepchecks (main package)"]
        B["Core Module"]
        C["Tabular Module"]
        D["Vision Module"]
        E["NLP Module"]
        
        A --> B
        A --> C
        A --> D
        A --> E
    end
```

Sources: [setup.py:164-168]()

### 2.2 Dependency Management

Deepchecks employs a modular approach to dependencies, with different requirement files for different submodules:

```mermaid
flowchart TD
    A["setup.py"] --> B["Read requirements files"]
    B --> C["requirements/requirements.txt"]
    B --> D["requirements/vision-requirements.txt"]
    B --> E["requirements/nlp-requirements.txt"]
    B --> F["requirements/nlp-prop-requirements.txt"]
    
    C --> G["Main dependencies"]
    D --> H["Vision module extras"]
    E --> I["NLP module extras"]
    F --> J["NLP properties extras"]
    
    G & H & I & J --> K["Package setup with appropriate dependencies"]
```

Sources: [setup.py:79-117](), [MANIFEST.in:1-5]()

The `read_requirements` function processes these files and organizes the dependencies into main requirements and extra requirements (for optional features). The system also supports dependency links for packages that need to be fetched from specific locations.

### 2.3 Package Metadata

The package metadata is defined in `setup.py` and includes:

| Metadata Field | Value |
|---------------|-------|
| Name | deepchecks |
| Author | deepchecks |
| License | GNU Affero General Public License v3 or later (AGPLv3+) |
| Description | Package for validating your machine learning model and data |
| URL | https://github.com/deepchecks/deepchecks |
| Python Compatibility | 3.6, 3.7, 3.8, 3.9, 3.10 |

Sources: [setup.py:131-161](), [DESCRIPTION.rst:1-52]()

## 3. Distribution and Publishing

The Deepchecks package is published to both PyPI and Conda to provide multiple installation options for users.

### 3.1 Package Contents

The `MANIFEST.in` file specifies which additional files should be included in the package distribution:

```mermaid
graph TD
    subgraph "Package Contents"
        A["MANIFEST.in"] --> B["Requirements files"]
        A --> C["License file"]
        A --> D["VERSION file"]
        A --> E["README and DESCRIPTION"]
        A --> F["Resource files (static assets, fonts)"]
    end
```

Sources: [MANIFEST.in:1-13]()

### 3.2 PyPI Publishing

PyPI publishing is configured in `setup.py` with download URLs that are automatically derived from the version:

```python
download_url = "https://github.com/deepchecks/deepchecks/releases/download/{0}/deepchecks-{0}.tar.gz".format(VERSION)
```

Sources: [setup.py:154-155]()

### 3.3 Conda Publishing

Conda packages are published through a GitHub workflow that is triggered when a version tag is pushed:

```mermaid
flowchart TD
    A["Push version tag (e.g., 0.18.0)"] --> B["Trigger conda_publish.yml workflow"]
    B --> C["Set up conda environment"]
    C --> D["Run conda-package-publish-action"]
    D --> E["Publish to Anaconda Cloud"]
```

Sources: [.github/workflows/conda_publish.yml:11-34]()

The workflow uses the conda-recipe directory to build and publish the package to Anaconda Cloud.

## 4. Documentation Versioning

Deepchecks maintains documentation for multiple versions of the library, allowing users to find documentation that matches their installed version.

### 4.1 Documentation Version Management

The documentation system uses a version switcher to allow users to navigate between different documentation versions:

```mermaid
graph LR
    subgraph "Documentation Versions"
        A["switcher.json"] --> B["dev version"]
        A --> C["stable version (0.18)"]
        A --> D["historical versions (0.17, 0.14, etc.)"]
    end
```

Sources: [docs/source/_static/switcher.json:1-41]()

Each version is associated with a specific URL at docs.deepchecks.com, with separate paths for dev, stable, and specific version numbers.

## 5. License and Copyright

### 5.1 License Configuration

Deepchecks is distributed under the GNU Affero General Public License version 3 (AGPLv3+). The license configuration is managed in several files:

```mermaid
flowchart TD
    A["LICENSE file"] --> C["Defines the full license text"]
    B[".licenserc_fix.yaml"] --> D["Defines license headers for source files"]
    D --> E["Applied to all files except excluded paths"]
```

Sources: [.licenserc_fix.yaml:1-44](), [setup.py:4-9]()

The license headers are automatically added to source files, with specific exclusions for third-party code, documentation, and other non-source files.

## 6. Integration with CI/CD

The versioning and packaging system is integrated with the CI/CD pipelines to automate testing, building, and publishing.

```mermaid
flowchart TD
    A["Git Tag Push"] -->|"Triggers"| B["Version Update"]
    B --> C["Package Building"]
    C --> D["PyPI Publishing"]
    C --> E["Conda Publishing"]
    
    F["Code Changes"] -->|"Triggers"| G["CI Tests"]
    G -->|"If passing"| H["Ready for Release"]
    H -->|"Creates"| A
```

Sources: [.github/workflows/conda_publish.yml:11-34](), [setup.py:154-155]()

## 7. Analytics and Telemetry

Deepchecks includes a minimal analytics module that respects user privacy:

```mermaid
graph TD
    subgraph "Analytics Module"
        A["deepchecks.analytics"] --> B["Anonymous telemetry"]
        B -->|"No personal data or credentials collected"| C["Usage statistics only"]
    end
```

Sources: [deepchecks/analytics/__init__.py:11-15]()

The analytics module is designed to collect only anonymous usage data, with no credentials, personal information, or private data.

## 8. Code Ownership

The repository defines code ownership through the CODEOWNERS file, which specifies which teams are responsible for which parts of the codebase:

| Path | Owner |
|------|-------|
| requirements/ | @deepchecks/deepchecks-team |
| docs/ | @deepchecks/admin-team |
| deepchecks/core/ | @deepchecks/algo-team |
| tests/base | @deepchecks/algo-team |

Sources: [.github/CODEOWNERS:1-28]()

This ownership configuration helps ensure that the right teams review changes to the versioning and packaging components.