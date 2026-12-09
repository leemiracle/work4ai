# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/faq.rst](docs/faq.rst)
- [docs/quickstart.rst](docs/quickstart.rst)
- [examples/plot_grid_search_census.py](examples/plot_grid_search_census.py)
- [examples/plot_make_derived_metric.py](examples/plot_make_derived_metric.py)
- [examples/plot_new_metrics.py](examples/plot_new_metrics.py)
- [examples/plot_quickstart.py](examples/plot_quickstart.py)
- [examples/plot_quickstart_counts.py](examples/plot_quickstart_counts.py)
- [fairlearn/__init__.py](fairlearn/__init__.py)
- [fairlearn/metrics/__init__.py](fairlearn/metrics/__init__.py)
- [test/unit/metrics/test_make_derived_metric.py](test/unit/metrics/test_make_derived_metric.py)

</details>



This page provides an introduction to the Fairlearn library, its purpose, core components, and its approach to fairness assessment and mitigation in machine learning. Fairlearn offers tools to evaluate and address fairness-related issues in ML models.

Sources: [fairlearn/__init__.py:1-32](), [docs/quickstart.rst:38-49]()

## What is Fairlearn?

Fairlearn is a Python library designed for analyzing and mitigating disparity in machine learning models. The library primarily focuses on group fairness metrics, which measure how models perform across different demographic groups defined by sensitive attributes such as race, gender, age, or other protected characteristics.

Fairlearn helps address two main types of fairness-related harms:

- **Allocation harms**: When AI systems unfairly extend or withhold opportunities, resources, or information (e.g., lending, hiring, school admissions)
- **Quality-of-service harms**: When a system works better for some groups than others

Sources: [fairlearn/__init__.py:4](), [docs/faq.rst:102-111]()

## Core Components

Fairlearn has two primary components:

1. **Metrics** for assessing which groups are negatively impacted by a model, and for comparing multiple models across various fairness and accuracy metrics.

2. **Algorithms** for mitigating unfairness using different fairness definitions and techniques.

```mermaid
graph TD
    subgraph "Fairlearn Library"
        Metrics --> MetricFrame["MetricFrame"]
        Metrics --> FairnessMetrics["Fairness Metrics"]
        Metrics --> DerivedMetrics["make_derived_metric"]
        
        Algorithms --> Preprocessing["Preprocessing"]
        Algorithms --> InProcessing["In-processing/Reductions"]
        Algorithms --> PostProcessing["Post-processing"]
        Algorithms --> Adversarial["Adversarial"]
        
        Preprocessing --> CorrelationRemover["CorrelationRemover"]
        
        InProcessing --> ExponentiatedGradient["ExponentiatedGradient"]
        InProcessing --> GridSearch["GridSearch"]
        InProcessing --> Constraints["Fairness Constraints"]
        
        Constraints --> DemographicParity["DemographicParity"]
        Constraints --> EqualizedOdds["EqualizedOdds"]
        Constraints --> FalsePositiveRateParity["FalsePositiveRateParity"]
        Constraints --> TruePositiveRateParity["TruePositiveRateParity"]
        Constraints --> BoundedGroupLoss["BoundedGroupLoss"]
        
        PostProcessing --> ThresholdOptimizer["ThresholdOptimizer"]
        
        Adversarial --> AdversarialClassifier["AdversarialFairnessClassifier"]
        Adversarial --> AdversarialRegressor["AdversarialFairnessRegressor"]
        
        Datasets["Datasets"] --> FetchAdult["fetch_adult"]
        Datasets --> FetchBoston["fetch_boston"]
        Datasets --> FetchDiabetes["fetch_diabetes_hospital"]
        Datasets --> FetchACSIncome["fetch_acs_income"]
    end
```

Sources: [docs/quickstart.rst:41-48](), [fairlearn/metrics/__init__.py:4-22]()

## Fairness Assessment with MetricFrame

The central component for fairness assessment in Fairlearn is the `MetricFrame` class. It allows evaluation of multiple metrics across different demographic groups.

```mermaid
flowchart TD
    Input["Input Data:
    y_true, y_pred, sensitive_features"] --> MetricFrame["MetricFrame"]
    
    MetricFrame --> Overall["overall metrics"]
    MetricFrame --> ByGroup["by_group metrics"]
    
    ByGroup --> Aggregations["Aggregation Methods"]
    Aggregations --> GroupMin["group_min()"]
    Aggregations --> GroupMax["group_max()"]
    Aggregations --> Difference["difference()"]
    Aggregations --> Ratio["ratio()"]
    
    MetricFrame --> Visualization["Visualization"]
    Visualization --> PlotByGroup["plot by_group"]
    Visualization --> PlotComparison["plot_model_comparison"]
```

`MetricFrame` takes the following inputs:
- Metric function(s) to evaluate
- True labels (`y_true`)
- Model predictions (`y_pred`)
- Sensitive features defining demographic groups

It provides aggregation methods to quantify disparities between groups:
- `group_min()` and `group_max()`: Find the minimum/maximum metric value across groups
- `difference()`: Calculate disparity as the difference between groups
- `ratio()`: Calculate disparity as the ratio between groups

Sources: [examples/plot_new_metrics.py:222-246](), [examples/plot_quickstart.py:45-63](), [fairlearn/metrics/__init__.py:16-22]()

## Mitigation Approaches

Fairlearn provides various algorithms to mitigate identified fairness issues:

```mermaid
flowchart TD
    subgraph "Mitigation Approaches"
        Pre["Pre-processing"] --> CorrelationRemover["CorrelationRemover
        Removes correlation between features and
        sensitive attributes"]
        
        In["In-processing/Reductions"] --> EG["ExponentiatedGradient"]
        In --> GS["GridSearch"]
        EG & GS --> Constraints["Fairness Constraints:
        - DemographicParity
        - EqualizedOdds
        - TruePositiveRateParity
        - FalsePositiveRateParity
        - BoundedGroupLoss"]
        
        Post["Post-processing"] --> ThresholdOpt["ThresholdOptimizer
        Adjusts prediction thresholds
        to satisfy fairness constraints"]
        
        Adv["Adversarial"] --> AdvClassifier["AdversarialFairnessClassifier"]
        Adv --> AdvRegressor["AdversarialFairnessRegressor"]
    end
```

1. **Pre-processing**: Modify the input data to remove bias before model training
   - `CorrelationRemover`: Removes correlation between features and sensitive attributes

2. **In-processing/Reductions**: Incorporate fairness constraints during model training
   - `ExponentiatedGradient`: Optimizes for fairness constraints using a gradient-based approach
   - `GridSearch`: Explores various model configurations to find a fair model
   - Both use fairness constraints like `DemographicParity` and `EqualizedOdds`

3. **Post-processing**: Adjust model predictions to satisfy fairness constraints
   - `ThresholdOptimizer`: Adjusts classification thresholds for different groups

4. **Adversarial**: Uses adversarial learning techniques for fair models
   - `AdversarialFairnessClassifier` and `AdversarialFairnessRegressor`

Sources: [docs/quickstart.rst:201-214](), [examples/plot_grid_search_census.py:137-147]()

## Typical Fairlearn Workflow

A standard workflow when using Fairlearn follows these steps:

```mermaid
flowchart LR
    Data["Prepare Data"] --> Train["Train Initial Model"]
    Train --> Assess["Assess Fairness with MetricFrame"]
    Assess --> Decision{"Is the model fair?"}
    Decision -->|Yes| Deploy["Deploy Model"]
    Decision -->|No| Mitigate["Apply Mitigation Algorithm"]
    Mitigate --> Retrain["Retrain/Adjust Model"]
    Retrain --> Reassess["Reassess Fairness"]
    Reassess --> Deployment["Deploy if Satisfactory"]
```

1. **Prepare data**: Load your dataset and identify sensitive features (demographic attributes)
2. **Train an initial model**: Create a baseline model without fairness considerations
3. **Assess fairness**: Use `MetricFrame` to evaluate performance across different demographic groups
4. **Mitigate if necessary**: If unfairness is detected, apply one of Fairlearn's mitigation algorithms
5. **Reassess and iterate**: Evaluate the new model for both accuracy and fairness

Sources: [examples/plot_grid_search_census.py:91-244](), [docs/quickstart.rst:122-187]()

## Example Use Case

The following table shows a simplified example of how Fairlearn might be used to assess fairness in a loan approval system:

| Step | Action | Code Example |
|------|--------|--------------|
| 1 | Import libraries | `from fairlearn.metrics import MetricFrame, false_negative_rate` |
| 2 | Load data | `data = fetch_diabetes_hospital(as_frame=True)` |
| 3 | Train model | `classifier = DecisionTreeClassifier().fit(X_train, y_train)` |
| 4 | Get predictions | `y_pred = classifier.predict(X_test)` |
| 5 | Assess fairness | `mf = MetricFrame(metrics=false_negative_rate, y_true=y_test, y_pred=y_pred, sensitive_features=A_test['race'])` |
| 6 | Review metrics | `print(mf.by_group)` (examine differences across racial groups) |
| 7 | If needed, mitigate | `mitigator = ExponentiatedGradient(estimator, constraint=EqualizedOdds())` |
| 8 | Retrain with mitigation | `mitigator.fit(X_train, y_train, sensitive_features=A_train)` |
| 9 | Get fair predictions | `y_pred_fair = mitigator.predict(X_test)` |

Sources: [docs/quickstart.rst:134-238](), [examples/plot_quickstart.py:28-63]()

## Installation

Fairlearn can be installed using pip:

```
pip install fairlearn
```

It's also available via conda:

```
conda install -c conda-forge fairlearn
```

For more detailed installation instructions and compatibility requirements, see the [Installation and Setup](#2) page.

Sources: [docs/quickstart.rst:6-27]()

## Related Documentation

For more details on specific components or advanced usage, see these related pages:
- [Installation and Setup](#2) - Detailed installation instructions
- [Core Components](#3) - Overview of all major components
- [Fairness Assessment with MetricFrame](#3.1) - In-depth guide to using MetricFrame
- [Fairness Mitigation Approaches](#3.2) - Detailed explanations of mitigation algorithms
- [Datasets](#4) - Information about built-in datasets for testing
- [Development and Contribution](#5) - Guide for developers

Sources: [docs/quickstart.rst:250-255](), [docs/faq.rst:1-196]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairlearn/__init__.py](fairlearn/__init__.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [test_othermlpackages/adversarial_fairness.py](test_othermlpackages/adversarial_fairness.py)
- [test_othermlpackages/conda-lightgbm.yaml](test_othermlpackages/conda-lightgbm.yaml)
- [test_othermlpackages/conda-pytorch.yaml](test_othermlpackages/conda-pytorch.yaml)
- [test_othermlpackages/conda-tensorflow.yaml](test_othermlpackages/conda-tensorflow.yaml)
- [test_othermlpackages/conda-xgboost.yaml](test_othermlpackages/conda-xgboost.yaml)
- [test_othermlpackages/package_test_common.py](test_othermlpackages/package_test_common.py)
- [test_othermlpackages/test_pytorch.py](test_othermlpackages/test_pytorch.py)
- [test_othermlpackages/test_tensorflow.py](test_othermlpackages/test_tensorflow.py)
- [test_othermlpackages/test_xgboost.py](test_othermlpackages/test_xgboost.py)

</details>



This document provides detailed instructions for installing the Fairlearn library and setting up your environment to work with its various components. It covers basic installation using pip, advanced setup with optional ML framework integrations, and environment configuration using conda.

For information about using Fairlearn's core components after installation, see [Core Components](#3).

## 1. Basic Installation

Fairlearn can be installed using pip, the Python package installer. The basic installation includes the core functionality for fairness assessment and basic mitigation strategies.

```bash
pip install fairlearn
```

### 1.1 Core Dependencies

Fairlearn has the following core dependencies, as specified in the requirements file:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| narwhals | >=1.14.0 | Data handling utilities |
| numpy | >=1.24.4 | Numerical operations |
| pandas | >=2.0.3 | Data manipulation and analysis |
| scikit-learn | >=1.2.1 | ML algorithms and metrics |
| scipy | >=1.9.3 | Scientific computing |

These dependencies enable the core fairness assessment and mitigation functionality of Fairlearn.

Sources: [requirements.txt:1-5]()

### 1.2 Current Version

The current development version is 0.13.0.dev0 as defined in the `__init__.py` file.

Sources: [fairlearn/__init__.py:13-14]()

## 2. Installation for Extended Functionality

Fairlearn integrates with various ML frameworks to provide enhanced functionality. Different components of Fairlearn can leverage these external ML frameworks to expand their capabilities.

### 2.1 Fairlearn Components and ML Framework Dependencies

```mermaid
graph TD
    A["fairlearn Package"] --> B["Assessment"]
    A --> C["Mitigation"]
    A --> D["Datasets"]
    
    B --> B1["metrics.MetricFrame"]
    
    C --> C1["reductions"]
    C --> C2["postprocessing.ThresholdOptimizer"]
    C --> C3["adversarial.AdversarialFairnessClassifier"]
    C --> C4["preprocessing.CorrelationRemover"]
    
    C1 --> C1a["ExponentiatedGradient"]
    C1 --> C1b["GridSearch"]
    
    C3 --> C3a["TensorFlow Backend"]
    C3 --> C3b["PyTorch Backend"]
    
    C1 -.-> E1["scikit-learn Estimators"]
    C1 -.-> E2["XGBoost Estimators"]
    C1 -.-> E3["LightGBM Estimators"]
    C1 -.-> E4["PyTorch Models via skorch"]
    C1 -.-> E5["TensorFlow Models"]
    
    C3a -.-> F1["tensorflow"]
    C3a -.-> F2["keras"]
    
    C3b -.-> F3["torch"]
    C3b -.-> F4["skorch"]
```

The diagram above shows which Fairlearn components can use different ML frameworks. The dashed lines represent optional dependencies that enable extended functionality.

Sources: [fairlearn/__init__.py:4-32](), [test_othermlpackages/test_tensorflow.py:4-62](), [test_othermlpackages/test_pytorch.py:1-120](), [test_othermlpackages/test_xgboost.py:1-31]()

### 2.2 TensorFlow Integration

To use Fairlearn with TensorFlow, especially for `AdversarialFairnessClassifier` with TensorFlow backend:

```bash
pip install tensorflow keras
```

Or using conda:

```bash
conda env create -f test_othermlpackages/conda-tensorflow.yaml
conda activate fairlearn-tensorflow
```

The conda environment includes:
- Python >=3.10
- TensorFlow
- Keras

Example usage:
```python
from fairlearn.adversarial import AdversarialFairnessClassifier

# Create a model with TensorFlow backend
model = AdversarialFairnessClassifier(
    backend="tensorflow",
    predictor_model=[50, "relu"],
    adversary_model=[3, "relu"],
    random_state=123
)
```

Sources: [test_othermlpackages/conda-tensorflow.yaml:1-11](), [test_othermlpackages/test_tensorflow.py:4-62]()

### 2.3 PyTorch Integration

To use Fairlearn with PyTorch, especially for `AdversarialFairnessClassifier` with PyTorch backend:

```bash
pip install torch skorch
```

Or using conda:

```bash
conda env create -f test_othermlpackages/conda-pytorch.yaml
conda activate fairlearn-pytorch
```

The conda environment includes:
- Python <3.13 (due to PyTorch compatibility)
- PyTorch (CPU version)
- skorch (scikit-learn compatible PyTorch wrapper)

Example usage:
```python
from fairlearn.adversarial import AdversarialFairnessClassifier

# Create a model with PyTorch backend
model = AdversarialFairnessClassifier(
    backend="torch",
    predictor_model=[50, "relu"],
    adversary_model=[3, "relu"],
    random_state=123
)
```

Note: The conda environment for PyTorch doesn't include CUDA by default. If you need GPU support, follow the instructions on PyTorch's website.

Sources: [test_othermlpackages/conda-pytorch.yaml:1-18](), [test_othermlpackages/test_pytorch.py:1-120]()

### 2.4 XGBoost Integration

To use Fairlearn's reduction approaches with XGBoost estimators:

```bash
pip install xgboost>=1.7.0 pandas
```

Or using conda:

```bash
conda env create -f test_othermlpackages/conda-xgboost.yaml
conda activate fairlearn-xgboost
```

Example usage:
```python
import xgboost as xgb
from fairlearn.reductions import ExponentiatedGradient, DemographicParity

# Create an XGBoost estimator
estimator = xgb.XGBClassifier()

# Use it with a Fairlearn reduction approach
mitigator = ExponentiatedGradient(estimator, constraints=DemographicParity())
```

Note: XGBoost might not be available for Windows on conda-forge.

Sources: [test_othermlpackages/conda-xgboost.yaml:1-15](), [test_othermlpackages/test_xgboost.py:1-31]()

### 2.5 LightGBM Integration

To use Fairlearn's reduction approaches with LightGBM estimators:

```bash
pip install lightgbm scikit-learn<1.4
```

Or using conda:

```bash
conda env create -f test_othermlpackages/conda-lightgbm.yaml
conda activate fairlearn-lightgbm
```

Example usage:
```python
import lightgbm as lgb
from fairlearn.reductions import ExponentiatedGradient, DemographicParity

# Create a LightGBM estimator
estimator = lgb.LGBMClassifier()

# Use it with a Fairlearn reduction approach
mitigator = ExponentiatedGradient(estimator, constraints=DemographicParity())
```

Sources: [test_othermlpackages/conda-lightgbm.yaml:1-13]()

## 3. Installation and Setup Process

```mermaid
flowchart TD
    A["Start Installation"] --> B{"Choose Installation Path"}
    B --> C["Basic Installation (Core Components)"]
    B --> D["Extended Functionality"]
    
    C --> C1["pip install fairlearn"]
    C1 --> C2{"Import Core Modules"}
    C2 --> C2a["from fairlearn.metrics import MetricFrame"]
    C2 --> C2b["from fairlearn.reductions import ExponentiatedGradient"]
    C2 --> C2c["from fairlearn.postprocessing import ThresholdOptimizer"]
    
    D --> D1{"Choose ML Framework for Integration"}
    
    D1 --> D2["TensorFlow (AdversarialFairness)"]
    D1 --> D3["PyTorch (AdversarialFairness)"]
    D1 --> D4["XGBoost (Reductions)"]
    D1 --> D5["LightGBM (Reductions)"]
    
    D2 --> D2a["conda env create -f test_othermlpackages/conda-tensorflow.yaml"]
    D2a --> D2b["from fairlearn.adversarial import AdversarialFairnessClassifier"]
    D2b --> D2c["model = AdversarialFairnessClassifier(backend='tensorflow')"]
    
    D3 --> D3a["conda env create -f test_othermlpackages/conda-pytorch.yaml"]
    D3a --> D3b["from fairlearn.adversarial import AdversarialFairnessClassifier"]
    D3b --> D3c["model = AdversarialFairnessClassifier(backend='torch')"]
    
    D4 --> D4a["conda env create -f test_othermlpackages/conda-xgboost.yaml"]
    D4a --> D4b["import xgboost as xgb"]
    D4b --> D4c["estimator = xgb.XGBClassifier()"]
    D4c --> D4d["mitigator = ExponentiatedGradient(estimator)"]
    
    D5 --> D5a["conda env create -f test_othermlpackages/conda-lightgbm.yaml"]
    D5a --> D5b["import lightgbm as lgb"]
    D5b --> D5c["estimator = lgb.LGBMClassifier()"]
    D5c --> D5d["mitigator = ExponentiatedGradient(estimator)"]
```

Sources: [test_othermlpackages/package_test_common.py:1-177](), [test_othermlpackages/adversarial_fairness.py:1-203]()

## 4. Verification of Installation

To verify that Fairlearn is installed correctly, run:

```python
import fairlearn
print(fairlearn.__version__)
```

### 4.1 Verifying ML Framework Integration

To verify the integration with a specific ML framework, you can run the appropriate test case:

#### TensorFlow Integration Test

```python
import tensorflow as tf
from fairlearn.adversarial import AdversarialFairnessClassifier

# Create a simple model
model = AdversarialFairnessClassifier(
    backend="tensorflow",
    predictor_model=[10, "relu"],
    adversary_model=[3, "relu"],
    random_state=123
)

# If this executes without errors, TensorFlow integration is working
```

#### PyTorch Integration Test

```python
import torch
from fairlearn.adversarial import AdversarialFairnessClassifier

# Create a simple model
model = AdversarialFairnessClassifier(
    backend="torch",
    predictor_model=[10, "relu"],
    adversary_model=[3, "relu"],
    random_state=123
)

# If this executes without errors, PyTorch integration is working
```

#### XGBoost Integration Test

```python
import xgboost as xgb
from fairlearn.reductions import ExponentiatedGradient, DemographicParity

# Create an XGBoost estimator
estimator = xgb.XGBClassifier()

# Create a mitigator using the estimator
mitigator = ExponentiatedGradient(estimator, constraints=DemographicParity())

# If this executes without errors, XGBoost integration is working
```

#### LightGBM Integration Test

```python
import lightgbm as lgb
from fairlearn.reductions import ExponentiatedGradient, DemographicParity

# Create a LightGBM estimator
estimator = lgb.LGBMClassifier()

# Create a mitigator using the estimator
mitigator = ExponentiatedGradient(estimator, constraints=DemographicParity())

# If this executes without errors, LightGBM integration is working
```

## 5. Logging Configuration

Fairlearn provides optional logging capabilities that can be enabled by setting the `FAIRLEARN_LOGS` environment variable:

```python
import os
os.environ["FAIRLEARN_LOGS"] = "path/to/log/file.log"
import fairlearn
```

This creates a log file at the specified path, which can be useful for debugging or tracking the library's operations.

Sources: [fairlearn/__init__.py:16-32]()

## 6. Python Version Compatibility

Based on the `pyproject.toml` configuration, Fairlearn is compatible with:
- Python 3.8
- Python 3.9
- Python 3.10
- Python 3.11

Sources: [pyproject.toml:3]()

## 7. Troubleshooting

### 7.1 Common Installation Issues

- **PyTorch and Python compatibility**: Ensure you're using Python <3.13 as noted in the `conda-pytorch.yaml` file.
- **XGBoost on Windows**: XGBoost might not be available through conda-forge for Windows. Consider installing it through pip instead.
- **TensorFlow warnings**: You might see deprecation warnings related to message containers when using TensorFlow. These can generally be ignored.

### 7.2 Dependency Conflicts

If you experience dependency conflicts, consider using separate conda environments for different ML framework integrations, as demonstrated by the provided conda YAML files in the repository.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/faq.rst](docs/faq.rst)
- [docs/quickstart.rst](docs/quickstart.rst)
- [examples/plot_grid_search_census.py](examples/plot_grid_search_census.py)
- [examples/plot_make_derived_metric.py](examples/plot_make_derived_metric.py)
- [examples/plot_new_metrics.py](examples/plot_new_metrics.py)
- [examples/plot_quickstart.py](examples/plot_quickstart.py)
- [examples/plot_quickstart_counts.py](examples/plot_quickstart_counts.py)
- [fairlearn/adversarial/_adversarial_mitigation.py](fairlearn/adversarial/_adversarial_mitigation.py)
- [fairlearn/adversarial/_constants.py](fairlearn/adversarial/_constants.py)
- [fairlearn/adversarial/_preprocessor.py](fairlearn/adversarial/_preprocessor.py)
- [fairlearn/adversarial/_pytorch_engine.py](fairlearn/adversarial/_pytorch_engine.py)
- [fairlearn/adversarial/_tensorflow_engine.py](fairlearn/adversarial/_tensorflow_engine.py)
- [fairlearn/metrics/__init__.py](fairlearn/metrics/__init__.py)
- [fairlearn/postprocessing/_interpolated_thresholder.py](fairlearn/postprocessing/_interpolated_thresholder.py)
- [fairlearn/postprocessing/_threshold_optimizer.py](fairlearn/postprocessing/_threshold_optimizer.py)
- [fairlearn/reductions/_exponentiated_gradient/_lagrangian.py](fairlearn/reductions/_exponentiated_gradient/_lagrangian.py)
- [fairlearn/reductions/_exponentiated_gradient/exponentiated_gradient.py](fairlearn/reductions/_exponentiated_gradient/exponentiated_gradient.py)
- [fairlearn/reductions/_grid_search/grid_search.py](fairlearn/reductions/_grid_search/grid_search.py)
- [fairlearn/reductions/_moments/bounded_group_loss.py](fairlearn/reductions/_moments/bounded_group_loss.py)
- [fairlearn/reductions/_moments/error_rate.py](fairlearn/reductions/_moments/error_rate.py)
- [fairlearn/reductions/_moments/moment.py](fairlearn/reductions/_moments/moment.py)
- [fairlearn/reductions/_moments/utility_parity.py](fairlearn/reductions/_moments/utility_parity.py)
- [fairlearn/utils/_common.py](fairlearn/utils/_common.py)
- [test/unit/adversarial/helper.py](test/unit/adversarial/helper.py)
- [test/unit/adversarial/test_adversarial_mitigation.py](test/unit/adversarial/test_adversarial_mitigation.py)
- [test/unit/adversarial/test_preprocessing.py](test/unit/adversarial/test_preprocessing.py)
- [test/unit/metrics/test_make_derived_metric.py](test/unit/metrics/test_make_derived_metric.py)

</details>



This page provides a technical overview of the core components in the Fairlearn library. It covers the main building blocks, their relationships, and how they work together to assess and mitigate fairness issues in machine learning models.

## Overview of Fairlearn Architecture

Fairlearn is organized into four major components:

1. **Assessment** - Tools for measuring fairness metrics
2. **Mitigation** - Algorithms for reducing unfairness 
3. **Datasets** - Standard datasets for fairness research
4. **Preprocessing** - Tools for data transformation to address fairness concerns

The following diagram illustrates these core components and their relationships:

```mermaid
graph TD
    A["Fairlearn Library"] --> B["Assessment"]
    A --> C["Mitigation"]
    A --> D["Datasets"]
    A --> E["Preprocessing"]
    
    B --> B1["metrics"]
    B1 --> B1a["MetricFrame"]
    B1 --> B1b["Fairness Metrics"]
    B1 --> B1c["make_derived_metric"]
    
    C --> C1["reductions"]
    C --> C2["postprocessing"]
    C --> C3["adversarial"]
    
    C1 --> C1a["ExponentiatedGradient"]
    C1 --> C1b["GridSearch"]
    C1 --> C1c["Moment Constraints"]
    
    C2 --> C2a["ThresholdOptimizer"]
    
    C3 --> C3a["AdversarialFairnessClassifier"]
    C3 --> C3b["AdversarialFairnessRegressor"]
    
    E --> E1["CorrelationRemover"]
```

Sources:
- [fairlearn/metrics/__init__.py]()
- [fairlearn/reductions/_exponentiated_gradient/exponentiated_gradient.py]()
- [fairlearn/postprocessing/_threshold_optimizer.py]()
- [fairlearn/adversarial/_adversarial_mitigation.py]()
- [docs/quickstart.rst]()

## Assessment Framework

### MetricFrame

The `MetricFrame` class is the central component of Fairlearn's assessment framework, allowing for disaggregated evaluation of metrics across different demographic groups defined by sensitive features.

```mermaid
graph TD
    A["Input Data"] --> |"y_true, y_pred, sensitive_features"| B["MetricFrame"]
    
    B --> C["overall()"]
    B --> D["by_group()"]
    
    D --> E["Disaggregated Metrics"]
    E --> E1["group_min()"]
    E --> E2["group_max()"]
    E --> E3["difference()"]
    E --> E4["ratio()"]
    
    C --> F["Overall Metrics"]
    
    E --> G["Fairness Analysis"]
    F --> G
    
    G --> H["Visualization"]
    H --> H1["plot_metric_frame()"]
    H --> H2["plot_model_comparison()"]
```

MetricFrame takes true values, predicted values, and sensitive features as input. It calculates metrics both overall and disaggregated by group, which can be analyzed using operations like minimum, maximum, difference, and ratio. Results can be visualized using built-in plotting functions.

Sources:
- [fairlearn/metrics/__init__.py]()
- [examples/plot_quickstart.py]()
- [examples/plot_new_metrics.py]()
- [examples/plot_make_derived_metric.py]()

### Built-in Metrics

Fairlearn provides several fairness-specific metrics:

| Metric Category | Available Metrics |
|-----------------|-------------------|
| Base Metrics | `selection_rate`, `true_positive_rate`, `false_positive_rate`, `true_negative_rate`, `false_negative_rate`, `count`, `mean_prediction` |
| Fairness Metrics | `demographic_parity_difference`, `demographic_parity_ratio`, `equalized_odds_difference`, `equalized_odds_ratio`, `equal_opportunity_difference`, `equal_opportunity_ratio` |
| Derived Metrics | `selection_rate_group_min`, `selection_rate_group_max`, `selection_rate_difference`, etc. |

Sources:
- [fairlearn/metrics/__init__.py]()

## Mitigation Algorithms

Fairlearn offers different approaches to mitigate unfairness:

```mermaid
graph TD
    A["Fairness Constraints"] --> B["Mitigation Approaches"]
    
    B --> C["Reductions"]
    C --> C1["ExponentiatedGradient"]
    C --> C2["GridSearch"]
    C --> C3["Constraints/Moments"]
    C3 --> C3a["DemographicParity"]
    C3 --> C3b["EqualizedOdds"]
    C3 --> C3c["TruePositiveRateParity"]
    C3 --> C3d["FalsePositiveRateParity"]
    C3 --> C3e["ErrorRateParity"]
    C3 --> C3f["BoundedGroupLoss"]
    
    B --> D["Postprocessing"]
    D --> D1["ThresholdOptimizer"]
    
    B --> E["Adversarial"]
    E --> E1["AdversarialFairnessClassifier"]
    E --> E2["AdversarialFairnessRegressor"]
    
    B --> F["Preprocessing"]
    F --> F1["CorrelationRemover"]
```

Sources:
- [fairlearn/reductions/_exponentiated_gradient/exponentiated_gradient.py]()
- [fairlearn/reductions/_grid_search/grid_search.py]()
- [fairlearn/reductions/_moments/utility_parity.py]()
- [fairlearn/reductions/_moments/error_rate.py]()
- [fairlearn/reductions/_moments/bounded_group_loss.py]()
- [fairlearn/postprocessing/_threshold_optimizer.py]()
- [fairlearn/adversarial/_adversarial_mitigation.py]()

### Reductions Approach

The reductions approach transforms fairness constraints into a sequence of cost-sensitive classification or regression problems.

#### ExponentiatedGradient

The `ExponentiatedGradient` algorithm implements a fairness-aware approach based on the exponentiated gradient reduction method.

Key features:
- Takes an estimator, fairness constraint, and allowed constraint violation (epsilon)
- Iteratively adjusts the training weights to optimize for both accuracy and fairness
- Produces a randomized classifier with improved fairness characteristics

```python
from fairlearn.reductions import ExponentiatedGradient, DemographicParity
mitigator = ExponentiatedGradient(
    estimator=classifier,
    constraints=DemographicParity(),
    eps=0.01
)
mitigator.fit(X, y, sensitive_features=A)
```

Sources:
- [fairlearn/reductions/_exponentiated_gradient/exponentiated_gradient.py:31-283]()
- [fairlearn/reductions/_exponentiated_gradient/_lagrangian.py:37-284]()

#### GridSearch

The `GridSearch` algorithm performs a grid search across different fairness constraints.

Key features:
- Evaluates predictor performance at different constraint levels
- Transforms fairness constraints into cost-sensitive classification problems
- Uses a weighted sum of error rate and constraint violation to select the best model

Sources:
- [fairlearn/reductions/_grid_search/grid_search.py:23-254]()
- [examples/plot_grid_search_census.py]()

### Fairness Constraints (Moments)

The fairness constraints in Fairlearn are implemented as "moments" that can be used with the reduction algorithms.

#### Hierarchy of Moment Classes

```mermaid
graph TD
    A["Moment"] --> B["ClassificationMoment"]
    A --> C["LossMoment"]
    
    B --> D["UtilityParity"]
    D --> D1["DemographicParity"]
    D --> D2["EqualizedOdds"]
    D --> D3["TruePositiveRateParity"]
    D --> D4["FalsePositiveRateParity"]
    D --> D5["ErrorRateParity"]
    
    C --> E["ConditionalLossMoment"]
    E --> E1["MeanLoss"]
    E --> E2["BoundedGroupLoss"]
```

Sources:
- [fairlearn/reductions/_moments/moment.py:18-126]()
- [fairlearn/reductions/_moments/utility_parity.py:38-537]()
- [fairlearn/reductions/_moments/error_rate.py:20-136]()
- [fairlearn/reductions/_moments/bounded_group_loss.py:15-192]()

### Postprocessing

The `ThresholdOptimizer` applies group-specific thresholds to improve fairness in binary classification tasks.

Key features:
- Based on the Hardt et al. (2016) paper on equality of opportunity
- Postprocesses predictions from any classifier by adjusting thresholds
- Supports different fairness constraints: demographic parity, equalized odds, etc.
- Works with binary classification problems

```python
from fairlearn.postprocessing import ThresholdOptimizer
postprocessor = ThresholdOptimizer(
    estimator=classifier,
    constraints="demographic_parity",
    objective="accuracy_score"
)
postprocessor.fit(X, y, sensitive_features=A)
```

Sources:
- [fairlearn/postprocessing/_threshold_optimizer.py:108-617]()
- [fairlearn/postprocessing/_interpolated_thresholder.py:21-179]()

### Adversarial Debiasing

The adversarial approach uses neural networks to debias predictions through an adversarial training process.

```mermaid
graph LR
    A["Input Data"] --> B["Predictor Model"]
    B --> C["Predictions"]
    C --> D["Adversary Model"]
    D --> E["Predicted Sensitive Features"]
    
    F["True Sensitive Features"] --> |"Compare"| E
    G["True Labels"] --> |"Compare"| C
    
    H["Backpropagation"] --> D
    H --> |"Modified Gradients"| B
```

Components:
- `AdversarialFairnessClassifier`: For binary or multi-class classification
- `AdversarialFairnessRegressor`: For regression tasks
- Support for PyTorch and TensorFlow backends

Sources:
- [fairlearn/adversarial/_adversarial_mitigation.py:43-628]()
- [fairlearn/adversarial/_preprocessor.py:14-125]()
- [fairlearn/adversarial/_pytorch_engine.py:11-73]()
- [fairlearn/adversarial/_tensorflow_engine.py:13-47]()
- [test/unit/adversarial/test_adversarial_mitigation.py]()

## Typical Workflow

The typical workflow for using Fairlearn involves:

```mermaid
flowchart TD
    A["Input Data: X, y, sensitive_features"] --> B["Fairness Assessment"]
    B --> B1["MetricFrame"]
    B1 --> B2["Calculate Metrics"]
    B2 --> B3{"Fairness Issue?"}
    
    B3 -- "Yes" --> C["Choose Mitigation Approach"]
    B3 -- "No" --> E["Deploy Model"]
    
    C --> C1["Pre-processing: CorrelationRemover"]
    C --> C2["In-processing: ExponentialGradient or GridSearch"]
    C --> C3["Post-processing: ThresholdOptimizer"]
    C --> C4["Adversarial: AdversarialFairnessClassifier/Regressor"]
    
    C1 --> D["Train New Model"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> B
```

Sources:
- [docs/quickstart.rst:53-246]()
- [docs/faq.rst:76-84]()
- [examples/plot_grid_search_census.py]()

## Implementation Details

### Scikit-learn Compatibility

Fairlearn is designed to be compatible with scikit-learn:

- All estimators implement the scikit-learn API (`fit`/`predict` methods)
- Assessment tools work with scikit-learn metrics
- Mitigation algorithms can wrap scikit-learn estimators

Sources:
- [fairlearn/reductions/_exponentiated_gradient/exponentiated_gradient.py:31-45]()
- [fairlearn/postprocessing/_threshold_optimizer.py:108-121]()
- [fairlearn/adversarial/_adversarial_mitigation.py:43-211]()

### Error Handling and Edge Cases

Fairlearn includes robust error handling for:

- Input validation
- Checks for appropriate data types
- Validation of fairness constraint parameters
- Handling of edge cases (e.g., single-valued predictions)

Sources:
- [fairlearn/utils/_common.py:5-50]()
- [fairlearn/reductions/_exponentiated_gradient/exponentiated_gradient.py:124-137]()
- [fairlearn/postprocessing/_threshold_optimizer.py:255-286]()

## Constraints and Limitations

- Some mitigation techniques currently only support binary classification
- Different constraint types are suitable for different problem scenarios
- There may be trade-offs between fairness and model performance
- Adversarial methods require PyTorch or TensorFlow

Sources:
- [docs/faq.rst:69-84]()
- [docs/faq.rst:135-164]()

This overview describes the main components of Fairlearn. For more detailed information about specific components, refer to the related wiki pages on [Fairness Assessment with MetricFrame](#3.1) and [Fairness Mitigation Approaches](#3.2).

---

# Page: Fairness Assessment with MetricFrame

# Fairness Assessment with MetricFrame

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/faq.rst](docs/faq.rst)
- [docs/quickstart.rst](docs/quickstart.rst)
- [docs/refs.bib](docs/refs.bib)
- [docs/user_guide/assessment/perform_fairness_assessment.rst](docs/user_guide/assessment/perform_fairness_assessment.rst)
- [docs/user_guide/fairness_in_machine_learning.rst](docs/user_guide/fairness_in_machine_learning.rst)
- [docs/user_guide/further_resources.rst](docs/user_guide/further_resources.rst)
- [examples/plot_grid_search_census.py](examples/plot_grid_search_census.py)
- [examples/plot_intersectional_bias.py](examples/plot_intersectional_bias.py)
- [examples/plot_make_derived_metric.py](examples/plot_make_derived_metric.py)
- [examples/plot_new_metrics.py](examples/plot_new_metrics.py)
- [examples/plot_plotting_metrics_with_error.py](examples/plot_plotting_metrics_with_error.py)
- [examples/plot_quickstart.py](examples/plot_quickstart.py)
- [examples/plot_quickstart_counts.py](examples/plot_quickstart_counts.py)
- [fairlearn/experimental/enable_metric_frame_plotting.py](fairlearn/experimental/enable_metric_frame_plotting.py)
- [fairlearn/metrics/_annotated_metric_function.py](fairlearn/metrics/_annotated_metric_function.py)
- [fairlearn/metrics/_bootstrap.py](fairlearn/metrics/_bootstrap.py)
- [fairlearn/metrics/_disaggregated_result.py](fairlearn/metrics/_disaggregated_result.py)
- [fairlearn/metrics/_group_feature.py](fairlearn/metrics/_group_feature.py)
- [fairlearn/metrics/_make_derived_metric.py](fairlearn/metrics/_make_derived_metric.py)
- [fairlearn/metrics/_metric_frame.py](fairlearn/metrics/_metric_frame.py)
- [fairlearn/metrics/_plot_model_comparison.py](fairlearn/metrics/_plot_model_comparison.py)
- [fairlearn/metrics/_plotter.py](fairlearn/metrics/_plotter.py)
- [test/unit/metrics/test_bootstrap.py](test/unit/metrics/test_bootstrap.py)
- [test/unit/metrics/test_make_derived_metric.py](test/unit/metrics/test_make_derived_metric.py)
- [test/unit/metrics/test_metricframe_bootstrap.py](test/unit/metrics/test_metricframe_bootstrap.py)
- [test/unit/metrics/test_plot_metricframe.py](test/unit/metrics/test_plot_metricframe.py)
- [test/unit/metrics/test_plot_model_comparison.py](test/unit/metrics/test_plot_model_comparison.py)

</details>



This document explains how to use the `MetricFrame` class in Fairlearn to evaluate metrics across different demographic groups for fairness assessment. The `MetricFrame` is the core component for quantitative fairness assessment in Fairlearn, allowing you to analyze disparities in model performance across sensitive feature groups. For information on fairness mitigation approaches, see [Fairness Mitigation Approaches](#3.2).

## Overview

The `MetricFrame` class provides a structured way to analyze how model performance varies across different demographic groups defined by sensitive features. It allows you to:

1. Evaluate metrics on the entire dataset and on each subgroup
2. Compare metric values across groups to identify disparities
3. Apply aggregation functions to quantify disparities
4. Calculate confidence intervals through bootstrapping

```mermaid
flowchart LR
    A["Input Data:<br>y_true, y_pred, sensitive_features"] --> B["MetricFrame"]
    B --> C["Overall Metrics<br>(entire dataset)"]
    B --> D["Disaggregated Metrics<br>(by group)"]
    D --> E["Disparity Metrics<br>difference(), ratio(),<br>group_min(), group_max()"]
    B --> F["Visualization<br>plot_metric_frame()"]
```

Sources: [fairlearn/metrics/_metric_frame.py:50-223](), [docs/quickstart.rst:123-164]()

## Key Concepts

### Sensitive Features and Groups

Sensitive features are categorical attributes that define demographic groups for which we want to measure and compare metric values. Examples include sex, race, or age groups.

```mermaid
graph TD
    A["Dataset"] --> B["MetricFrame"]
    C["Sensitive Features<br>(e.g., sex, race)"] --> B
    D["Metrics<br>(e.g., accuracy, selection_rate)"] --> B
    B --> E["by_group<br>Metrics by Group"]
    E --> F["female: 0.75<br>male: 0.85"]
    E --> G["Black: 0.70<br>White: 0.82<br>Asian: 0.78"]
```

Sources: [fairlearn/metrics/_metric_frame.py:107-113](), [docs/user_guide/assessment/perform_fairness_assessment.rst:117-133]()

### Disparity Metrics

Fairlearn provides several methods to quantify disparities across groups:

- **Difference**: Maximum absolute difference between groups or between groups and overall
- **Ratio**: Minimum ratio between groups or between groups and overall (always ≤ 1)
- **Group Min/Max**: Minimum/maximum metric values across groups

```mermaid
flowchart TD
    A["MetricFrame"] --> B["by_group"]
    A --> C["overall"]
    B --> D["Disaggregated Metrics"]
    D --> E["group_min()/group_max()"]
    D --> F["difference()"]
    D --> G["ratio()"]
    F --> H["between_groups:<br>max_group - min_group"]
    F --> I["to_overall:<br>max|group - overall|"]
    G --> J["between_groups:<br>min_group / max_group"]
    G --> K["to_overall:<br>min(group/overall, overall/group)"]
```

Sources: [fairlearn/metrics/_metric_frame.py:739-868](), [fairlearn/metrics/_disaggregated_result.py:159-291]()

## Using MetricFrame

### Basic Creation and Usage

Creating a `MetricFrame` requires:
- One or more metrics (callable or dictionary of callables)
- True values (`y_true`)
- Predicted values (`y_pred`)
- Sensitive features

```python
from fairlearn.metrics import MetricFrame, selection_rate
from sklearn.metrics import accuracy_score

metrics = {
    "accuracy": accuracy_score,
    "selection_rate": selection_rate
}

mf = MetricFrame(
    metrics=metrics,
    y_true=y_test,
    y_pred=y_pred,
    sensitive_features=sensitive_features
)

# Access overall metrics
print(mf.overall)

# Access metrics by group
print(mf.by_group)

# Quantify disparities
print(mf.difference())
print(mf.ratio())
print(mf.group_min())
print(mf.group_max())
```

Sources: [fairlearn/metrics/_metric_frame.py:225-267](), [docs/quickstart.rst:132-156]()

### Internal Structure

The `MetricFrame` class uses several supporting classes:

```mermaid
classDiagram
    class MetricFrame {
        -_result_cache: dict
        -_sf_names: list
        -_cf_names: list
        -_user_supplied_callable: bool
        -_ci_quantiles: list
        -_n_boot: int
        +overall
        +by_group
        +overall_ci
        +by_group_ci
        +sensitive_levels
        +control_levels
        +group_min()
        +group_max()
        +difference()
        +ratio()
    }
    
    class DisaggregatedResult {
        -_overall
        -_by_group
        +overall
        +by_group
        +apply_grouping()
        +difference()
        +ratio()
        +create()
    }
    
    class AnnotatedMetricFunction {
        -func
        -name
        -postional_argument_names
        -kw_argument_mapping
        +__call__()
    }
    
    class GroupFeature {
        -classes_
        -raw_feature_
        -name_
    }
    
    MetricFrame --> DisaggregatedResult : uses
    MetricFrame --> AnnotatedMetricFunction : wraps metrics
    MetricFrame --> GroupFeature : processes features
```

Sources: [fairlearn/metrics/_metric_frame.py:50-868](), [fairlearn/metrics/_disaggregated_result.py:1-391](), [fairlearn/metrics/_annotated_metric_function.py:1-109](), [fairlearn/metrics/_group_feature.py:1-65]()

## Bootstrapping for Confidence Intervals

`MetricFrame` supports bootstrapping to estimate confidence intervals for metrics:

```mermaid
flowchart TD
    A["MetricFrame<br>with n_boot, ci_quantiles"] --> B["Bootstrap Samples"]
    B --> C["overall_ci"]
    B --> D["by_group_ci"]
    B --> E["group_min_ci"]
    B --> F["group_max_ci"]
    B --> G["difference_ci"]
    B --> H["ratio_ci"]
```

To enable bootstrapping, specify `n_boot` and `ci_quantiles` when creating a `MetricFrame`:

```python
mf = MetricFrame(
    metrics=metrics,
    y_true=y_test,
    y_pred=y_pred,
    sensitive_features=sensitive_features,
    n_boot=100,               # Number of bootstrap samples
    ci_quantiles=[0.025, 0.5, 0.975]  # 95% confidence interval with median
)

# Access confidence intervals
print(mf.overall_ci)          # List of overall values at each quantile
print(mf.by_group_ci)         # List of by_group values at each quantile
print(mf.difference_ci())     # List of difference values at each quantile
```

Sources: [fairlearn/metrics/_metric_frame.py:233-312](), [fairlearn/metrics/_metric_frame.py:392-452](), [fairlearn/metrics/_bootstrap.py:22-379]()

## Visualizing Metrics

Fairlearn provides visualization capabilities to help understand metric disparities:

```mermaid
flowchart TD
    A["MetricFrame"] --> B["plot_metric_frame()"]
    B --> C["Visualize by_group metrics"]
    B --> D["Include confidence intervals"]
    B --> E["Multiple visualization types<br>(bars, points, etc.)"]
```

Example of plotting:

```python
from fairlearn.experimental.enable_metric_frame_plotting import plot_metric_frame

# Plot metrics by group
plot_metric_frame(
    metric_frame=mf,
    kind="bar",       # or "point", "line", etc.
    subplots=True,
    layout=[2, 2],
    legend=False,
    figsize=[12, 8]
)

# Plot with confidence intervals
plot_metric_frame(
    metric_frame=mf_with_ci,
    kind="bar",
    metrics=["accuracy", "selection_rate"],
    conf_intervals=["accuracy_ci", "selection_rate_ci"],
    subplots=True
)
```

Sources: [fairlearn/metrics/_plotter.py:117-288](), [examples/plot_quickstart.py:46-105](), [examples/plot_plotting_metrics_with_error.py:229-280]()

## Intersectional Analysis with Control Features

`MetricFrame` supports intersectional analysis through control features:

```mermaid
flowchart TD
    A["Dataset"] --> B["MetricFrame"]
    C["Sensitive Features<br>(e.g., sex)"] --> B
    D["Control Features<br>(e.g., race)"] --> B
    E["Metrics"] --> B
    B --> F["Metrics by intersection<br>of sensitive and control features"]
    F --> G["female, White: 0.80<br>female, Black: 0.65<br>male, White: 0.85<br>male, Black: 0.70"]
```

When analyzing with control features:
- `overall` contains metrics for each control group
- `by_group` contains metrics for each intersection of sensitive and control groups
- Disparity metrics are computed within each control group

```python
mf = MetricFrame(
    metrics=metrics,
    y_true=y_test,
    y_pred=y_pred,
    sensitive_features=sex,
    control_features=race
)

# Access metrics by control group
print(mf.overall)

# Access metrics by intersection of sensitive and control groups
print(mf.by_group)

# Get names of control features
print(mf.control_levels)

# Get names of sensitive features
print(mf.sensitive_levels)
```

Sources: [fairlearn/metrics/_metric_frame.py:114-128](), [examples/plot_new_metrics.py:261-292]()

## Creating Derived Metrics

For use with hyperparameter tuning or other algorithms that expect scalar metrics, Fairlearn provides the `make_derived_metric` function:

```mermaid
flowchart LR
    A["Base Metric<br>(e.g., accuracy_score)"] --> B["make_derived_metric()"]
    B --> C["Derived Metric Function"]
    C --> D["Scalar value that quantifies<br>disparity or aggregation"]
    E["transform options:<br>difference, ratio,<br>group_min, group_max"] --> B
```

```python
from fairlearn.metrics import make_derived_metric

# Create a metric that returns the minimum accuracy across groups
accuracy_group_min = make_derived_metric(
    metric=accuracy_score,
    transform="group_min"
)

# Use the derived metric
score = accuracy_group_min(
    y_true=y_test,
    y_pred=y_pred,
    sensitive_features=sensitive_features
)
```

Sources: [fairlearn/metrics/_make_derived_metric.py:95-154](), [examples/plot_make_derived_metric.py:42-92]()

## Model Comparison

Fairlearn also provides tools to compare multiple models in terms of performance and fairness metrics:

```mermaid
flowchart TD
    A["Multiple Models"] --> B["plot_model_comparison()"]
    C["Performance Metric<br>(e.g., accuracy_score)"] --> B
    D["Fairness Metric<br>(e.g., selection_rate_difference)"] --> B
    B --> E["Scatter plot showing<br>performance-fairness trade-offs"]
```

```python
from fairlearn.metrics import plot_model_comparison, selection_rate_difference

plot_model_comparison(
    x_axis_metric=accuracy_score,
    y_axis_metric=selection_rate_difference,
    y_true=y_test,
    y_preds={
        "model1": model1_predictions,
        "model2": model2_predictions,
        "model3": model3_predictions
    },
    sensitive_features=sensitive_features,
    point_labels=True
)
```

Sources: [fairlearn/metrics/_plot_model_comparison.py:22-139](), [examples/plot_grid_search_census.py:254-266]()

## Conclusion

The `MetricFrame` class is a powerful tool for fairness assessment, enabling detailed analysis of how model performance varies across different demographic groups. By using `MetricFrame`, you can:

1. Evaluate metrics across different subgroups
2. Quantify disparities using various aggregation methods
3. Calculate confidence intervals through bootstrapping
4. Visualize metrics and their disparities
5. Conduct intersectional analyses with control features
6. Create derived metrics for use with other algorithms

For a deeper understanding of fairness in machine learning, see [Fairness in Machine Learning](#3.2).

---

# Page: Fairness Mitigation Approaches

# Fairness Mitigation Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/assessment/common_fairness_metrics.rst](docs/user_guide/assessment/common_fairness_metrics.rst)
- [docs/user_guide/datasets/acs_income.rst](docs/user_guide/datasets/acs_income.rst)
- [docs/user_guide/datasets/adult_data.rst](docs/user_guide/datasets/adult_data.rst)
- [docs/user_guide/datasets/boston_housing_data.rst](docs/user_guide/datasets/boston_housing_data.rst)
- [docs/user_guide/mitigation/adversarial.rst](docs/user_guide/mitigation/adversarial.rst)
- [docs/user_guide/mitigation/postprocessing.rst](docs/user_guide/mitigation/postprocessing.rst)
- [docs/user_guide/mitigation/reductions.rst](docs/user_guide/mitigation/reductions.rst)
- [fairlearn/reductions/__init__.py](fairlearn/reductions/__init__.py)
- [fairlearn/reductions/_moments/__init__.py](fairlearn/reductions/_moments/__init__.py)
- [test/unit/reductions/exponentiated_gradient/test_exponentiatedgradient_arguments.py](test/unit/reductions/exponentiated_gradient/test_exponentiatedgradient_arguments.py)
- [test/unit/reductions/exponentiated_gradient/test_exponentiatedgradient_smoke.py](test/unit/reductions/exponentiated_gradient/test_exponentiatedgradient_smoke.py)
- [test/unit/reductions/exponentiated_gradient/test_lagrangian.py](test/unit/reductions/exponentiated_gradient/test_lagrangian.py)

</details>



## Purpose and Scope

This page provides an overview of the different fairness mitigation approaches available in the Fairlearn library. These approaches help address bias and discrimination in machine learning models. For more detailed information about fairness assessment, see [Fairness Assessment with MetricFrame](#3.1).

The Fairlearn library offers four main approaches to mitigate unfairness:
1. **Reductions** - Constrain a model to satisfy fairness criteria during training
2. **Postprocessing** - Adjust a trained model's predictions to satisfy fairness criteria
3. **Adversarial** - Use neural networks to enforce fairness through adversarial training
4. **Preprocessing** - Transform input data to reduce correlations with sensitive features

Each approach makes different trade-offs between fairness, accuracy, and implementation complexity.

Sources:
[fairlearn/reductions/__init__.py:4-9]()
[docs/user_guide/mitigation/reductions.rst:1-23]()
[docs/user_guide/mitigation/postprocessing.rst:1-11]()
[docs/user_guide/mitigation/adversarial.rst:8-22]()

## High-Level Comparison of Approaches

```mermaid
flowchart TD
    A["Input Data: X, y, sensitive_features"] --> B["Choose Mitigation Approach"]
    
    B --> C["Preprocessing"]
    B --> D["Reductions"]
    B --> E["Postprocessing"]
    B --> F["Adversarial"]
    
    C --> C1["CorrelationRemover"]
    C1 --> G["Train Model on Transformed Data"]
    
    D --> D1["ExponentiatedGradient"]
    D --> D2["GridSearch"]
    D1 --> H["Model with Fairness Constraints"]
    D2 --> H
    
    E --> E1["ThresholdOptimizer"]
    E1 --> I["Adjusted Predictions"]
    
    F --> F1["AdversarialFairnessClassifier/\nAdversarialFairnessRegressor"]
    F1 --> J["Fairness-Aware Neural Network"]
    
    G --> K["Evaluate and Deploy"]
    H --> K
    I --> K
    J --> K
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style K fill:#f5f5f5,stroke:#333,stroke-width:1px
```

This diagram shows the four main fairness mitigation approaches in Fairlearn and how they fit into the machine learning workflow. The approach you choose depends on various factors including when you want to apply fairness constraints (before, during, or after training), whether sensitive features are available at prediction time, and the type of fairness metric you want to optimize for.

Sources:
[fairlearn/reductions/__init__.py:1-49]()
[docs/user_guide/mitigation/reductions.rst:8-32]()
[docs/user_guide/mitigation/postprocessing.rst:8-28]()
[docs/user_guide/mitigation/adversarial.rst:14-52]()

## Comparison Table of Mitigation Approaches

| Approach | Implementation | Access to Sensitive Features at Prediction Time | Fairness Guarantee | Model Compatibility |
|----------|---------------|------------------------------------------------|-------------------|---------------------|
| **Reductions** | ExponentiatedGradient, GridSearch | No | Approximate | Any model with sample_weight support |
| **Postprocessing** | ThresholdOptimizer | Yes | Exact | Any model with score/probability outputs |
| **Adversarial** | AdversarialFairnessClassifier, AdversarialFairnessRegressor | No | Approximate | Neural Networks |
| **Preprocessing** | CorrelationRemover | No | Approximate | Any model |

Sources:
[docs/user_guide/mitigation/reductions.rst:24-52]()
[docs/user_guide/mitigation/postprocessing.rst:16-28]()
[docs/user_guide/mitigation/adversarial.rst:14-34]()

## Reductions Approach

The reductions approach transforms fairness-constrained learning problems into a sequence of unconstrained learning problems. It uses traditional machine learning algorithms as a "black box" optimizer, allowing users to leverage existing ML infrastructure.

```mermaid
graph LR
    A["Input: X, y, sensitive_features"] --> B["Fairness Constraints"]
    A --> C["Base Estimator"]
    B --> D["Reduction Algorithm"]
    C --> D
    D --> E["Fair Model"]
    
    B --> B1["ClassificationMoment"]
    B1 --> B2["DemographicParity"]
    B1 --> B3["EqualizedOdds"]
    B1 --> B4["TruePositiveRateParity"]
    B1 --> B5["FalsePositiveRateParity"]
    B1 --> B6["ErrorRateParity"]
    
    B --> B7["LossMoment"]
    B7 --> B8["BoundedGroupLoss"]
    
    D --> D1["ExponentiatedGradient"]
    D --> D2["GridSearch"]
```

### How Reductions Work

The reductions approach iteratively:
1. Assigns different weights to samples in the training data
2. Trains the base estimator on the weighted data
3. Evaluates fairness constraints
4. Adjusts the weights to improve fairness
5. Repeats until fairness constraints are satisfied (within tolerance)

The algorithm generates a collection of models and combines them to produce a randomized classifier that approximately satisfies the fairness constraints.

### Available Algorithms

1. **ExponentiatedGradient**: An iterative algorithm that uses the exponential mechanism to update weights. It's generally more efficient than GridSearch for complex constraints.

2. **GridSearch**: A simpler algorithm that searches over a grid of Lagrange multipliers. It can be more effective for simpler constraints.

Example usage:

```python
from fairlearn.reductions import ExponentiatedGradient, DemographicParity
from sklearn.linear_model import LogisticRegression

constraint = DemographicParity(difference_bound=0.01)
mitigator = ExponentiatedGradient(LogisticRegression(), constraint)
mitigator.fit(X_train, y_train, sensitive_features=A_train)
y_pred = mitigator.predict(X_test)
```

Sources:
[fairlearn/reductions/__init__.py:4-49]()
[docs/user_guide/mitigation/reductions.rst:8-46]()
[test/unit/reductions/exponentiated_gradient/test_exponentiatedgradient_smoke.py:36-186]()
[test/unit/reductions/exponentiated_gradient/test_exponentiatedgradient_arguments.py:36-89]()

### Fairness Constraints (Moments)

The reductions approach supports various fairness constraints, represented as "moments" in the code:

#### Classification Constraints:

1. **DemographicParity**: Ensures that the selection rate is the same across all groups.
   ```
   P[h(X) = 1 | A = a] = P[h(X) = 1] for all a
   ```

2. **EqualizedOdds**: Ensures that both true positive rates and false positive rates are the same across all groups.
   ```
   P[h(X) = 1 | A = a, Y = y] = P[h(X) = 1 | Y = y] for all a, y
   ```

3. **TruePositiveRateParity**: Ensures that true positive rates are the same across all groups.
   ```
   P[h(X) = 1 | A = a, Y = 1] = P[h(X) = 1 | Y = 1] for all a
   ```

4. **FalsePositiveRateParity**: Ensures that false positive rates are the same across all groups.
   ```
   P[h(X) = 1 | A = a, Y = 0] = P[h(X) = 1 | Y = 0] for all a
   ```

5. **ErrorRateParity**: Ensures that error rates are the same across all groups.
   ```
   P[h(X) ≠ Y | A = a] = P[h(X) ≠ Y] for all a
   ```

#### Regression Constraints:

1. **BoundedGroupLoss**: Ensures that the loss of each group stays below a specified threshold.
   ```
   E[loss(Y, h(X)) | A = a] ≤ ζ for all a
   ```

Sources:
[fairlearn/reductions/_moments/__init__.py:1-41]()
[docs/user_guide/mitigation/reductions.rst:54-103]()
[docs/user_guide/mitigation/reductions.rst:143-172]()
[docs/user_guide/mitigation/reductions.rst:243-265]()
[docs/user_guide/mitigation/reductions.rst:322-336]()
[docs/user_guide/mitigation/reductions.rst:417-436]()
[docs/user_guide/mitigation/reductions.rst:572-580]()

## Postprocessing Approach

The postprocessing approach modifies the predictions of an already trained model to satisfy fairness constraints. Unlike the reductions approach, it requires access to sensitive features at prediction time.

```mermaid
graph TD
    A["Input: X, y, sensitive_features"] --> B["Train Base Model"]
    B --> C["Base Model Predictions"]
    C --> D["ThresholdOptimizer"]
    A --> D
    D --> E["Adjusted Predictions"]
    
    D --> D1["Find Optimal Thresholds"]
    D1 --> D2["Apply Group-Specific Thresholds"]
    
    D1 --> F1["demographic_parity"]
    D1 --> F2["equalized_odds"]
    D1 --> F3["true_positive_rate_parity"]
    D1 --> F4["false_positive_rate_parity"]
```

### ThresholdOptimizer

The main implementation of postprocessing in Fairlearn is the `ThresholdOptimizer`. It works by:

1. Training a base model that produces scores/probabilities
2. Finding optimal thresholds for each sensitive feature group to satisfy fairness constraints
3. Using these group-specific thresholds to produce binary predictions

ThresholdOptimizer has several key properties:
- It guarantees exact fairness (no remaining disparity)
- It requires sensitive features during prediction
- It creates group-specific thresholds that can involve randomization

Example usage:

```python
from fairlearn.postprocessing import ThresholdOptimizer
from sklearn.linear_model import LogisticRegression

estimator = LogisticRegression()
threshold_optimizer = ThresholdOptimizer(
    estimator=estimator,
    constraints="true_positive_rate_parity",
    objective="balanced_accuracy_score"
)
threshold_optimizer.fit(X_train, y_train, sensitive_features=A_train)
y_pred = threshold_optimizer.predict(X_test, sensitive_features=A_test)
```

### Supported Fairness Criteria and Objectives

ThresholdOptimizer supports various combinations of fairness criteria and objectives:

| Fairness Criteria | Available Objectives |
|-------------------|---------------------|
| `equalized_odds` | `accuracy_score`, `balanced_accuracy_score` |
| `demographic_parity`, `true_positive_rate_parity`, `false_positive_rate_parity`, `true_negative_rate_parity`, `false_negative_rate_parity` | `selection_rate`, `true_positive_rate`, `true_negative_rate`, `accuracy_score`, `balanced_accuracy_score` |

Sources:
[docs/user_guide/mitigation/postprocessing.rst:1-197]()
[docs/user_guide/mitigation/postprocessing.rst:201-222]()

## Adversarial Approach

The adversarial approach uses neural networks to achieve fairness through adversarial training. It works by training two competing neural networks: a predictor network that learns to predict the target variable, and an adversary network that tries to predict the sensitive attribute from the predictor's output.

```mermaid
graph TD
    A["Input: X, y, sensitive_features"] --> B["Predictor Network"]
    B --> C["Predictions/Scores"]
    C --> D["Adversary Network"]
    y --> D
    D --> E["Predicted sensitive_features"]
    
    F["Training Process"] --> G["Update Adversary"]
    F --> H["Update Predictor"]
    G --> D
    H --> B
    
    I["AdversarialFairnessClassifier/\nAdversarialFairnessRegressor"] --> B
    I --> D
    I --> F
    
    J["Fairness Constraints"] --> K["demographic_parity"]
    J --> L["equalized_odds"]
    J --> I
```

### How Adversarial Mitigation Works

The adversarial approach works by:

1. Training the predictor network to solve the main task (classification or regression)
2. Training the adversary network to predict sensitive features from the predictor's outputs
3. Updating the predictor network to not only minimize task loss but also to minimize the adversary's ability to predict sensitive features

This creates a mini-max game where the predictor tries to be accurate while making it impossible for the adversary to detect bias.

### Implementation Components

1. **AdversarialFairnessClassifier**: For classification tasks
2. **AdversarialFairnessRegressor**: For regression tasks

Both implementations can use either PyTorch or TensorFlow as the backend.

Example usage:

```python
import tensorflow as tf
from fairlearn.adversarial import AdversarialFairnessClassifier

predictor_model = tf.keras.Sequential([
    tf.keras.layers.Dense(50, activation='relu'),
    tf.keras.layers.Dense(1)
])
adversary_model = tf.keras.Sequential([
    tf.keras.layers.Dense(3, activation='relu'),
    tf.keras.layers.Dense(1)
])

mitigator = AdversarialFairnessClassifier(
    predictor_model=predictor_model,
    adversary_model=adversary_model
)
mitigator.fit(X_train, y_train, sensitive_features=A_train)
y_pred = mitigator.predict(X_test)
```

Sources:
[docs/user_guide/mitigation/adversarial.rst:8-34]()
[docs/user_guide/mitigation/adversarial.rst:57-117]()
[docs/user_guide/mitigation/adversarial.rst:175-195]()

## Preprocessing Approach: CorrelationRemover

The preprocessing approach transforms the input data to remove correlations with sensitive features before model training. In Fairlearn, this is implemented through the `CorrelationRemover` class.

```mermaid
graph LR
    A["Input: X, sensitive_features"] --> B["CorrelationRemover"]
    B --> C["Transformed Data"]
    C --> D["Train Any Model"]
    D --> E["Model without Sensitive Feature Correlations"]
    
    B --> F["1. Standardize Features"]
    F --> G["2. Compute Correlation Matrix"]
    G --> H["3. Remove Correlations"]
    H --> I["4. Rescale Features"]
    I --> C
```

### How CorrelationRemover Works

The `CorrelationRemover` works by:

1. Computing correlations between features and sensitive attributes
2. Projecting features onto a subspace where they have minimal correlation with sensitive attributes
3. Returning the transformed feature set that can be used with any machine learning model

This approach is model-agnostic and doesn't require sensitive features at prediction time.

Example usage:

```python
from fairlearn.preprocessing import CorrelationRemover
from sklearn.linear_model import LogisticRegression

# Transform the data
transformer = CorrelationRemover(sensitive_feature_names=['gender', 'race'])
X_train_transformed = transformer.fit_transform(X_train)

# Train a model on transformed data
model = LogisticRegression()
model.fit(X_train_transformed, y_train)
X_test_transformed = transformer.transform(X_test)
y_pred = model.predict(X_test_transformed)
```

Sources: 
[docs/common_fairness_metrics.rst:414-416]()

## Choosing the Right Approach

When selecting a fairness mitigation approach, consider:

1. **Sensitive feature availability**: 
   - If sensitive features are available at prediction time, ThresholdOptimizer may be appropriate
   - If not, consider Reductions, Adversarial, or Preprocessing approaches

2. **Fairness requirements**:
   - For exact fairness guarantees, use ThresholdOptimizer
   - For approximate fairness with better performance, use Reductions or Adversarial approaches

3. **Model compatibility**:
   - Reductions works with any model that supports sample weights
   - Preprocessing works with any model
   - Adversarial requires neural networks
   - ThresholdOptimizer works with any model that outputs scores/probabilities

4. **Performance-fairness trade-off**:
   - ThresholdOptimizer often has the largest impact on performance
   - Preprocessing generally has the least impact on performance
   - Reductions and Adversarial approaches offer more control over the trade-off

```mermaid
graph TD
    A["Start"] --> B{"Sensitive features available\nat prediction time?"}
    B -->|Yes| C["Consider ThresholdOptimizer\nfor exact fairness guarantees"]
    B -->|No| D{"Model type?"}
    
    D -->|"Neural Networks"| E["Consider Adversarial Approach"]
    D -->|"Any model"| F{"Preferred trade-off?"}
    
    F -->|"Controllable\nperformance-fairness\ntrade-off"| G["Consider Reductions Approach"]
    F -->|"Minimal performance\nimpact"| H["Consider Preprocessing\n(CorrelationRemover)"]
    
    C --> I["Evaluate and Compare Results"]
    E --> I
    G --> I
    H --> I
```

Typically, comparing multiple approaches on your specific dataset is recommended to determine which one provides the best balance between fairness and performance for your particular use case.

Sources:
[docs/user_guide/mitigation/reductions.rst:15-23]()
[docs/user_guide/mitigation/postprocessing.rst:25-28]()
[docs/user_guide/mitigation/adversarial.rst:175-195]()
[docs/common_fairness_metrics.rst:414-416]()

---

# Page: Reductions Approach

# Reductions Approach

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairlearn/reductions/__init__.py](fairlearn/reductions/__init__.py)
- [fairlearn/reductions/_exponentiated_gradient/_lagrangian.py](fairlearn/reductions/_exponentiated_gradient/_lagrangian.py)
- [fairlearn/reductions/_exponentiated_gradient/exponentiated_gradient.py](fairlearn/reductions/_exponentiated_gradient/exponentiated_gradient.py)
- [fairlearn/reductions/_grid_search/grid_search.py](fairlearn/reductions/_grid_search/grid_search.py)
- [fairlearn/reductions/_moments/__init__.py](fairlearn/reductions/_moments/__init__.py)
- [fairlearn/reductions/_moments/bounded_group_loss.py](fairlearn/reductions/_moments/bounded_group_loss.py)
- [fairlearn/reductions/_moments/error_rate.py](fairlearn/reductions/_moments/error_rate.py)
- [fairlearn/reductions/_moments/moment.py](fairlearn/reductions/_moments/moment.py)
- [fairlearn/reductions/_moments/utility_parity.py](fairlearn/reductions/_moments/utility_parity.py)
- [test/unit/reductions/exponentiated_gradient/test_exponentiatedgradient_arguments.py](test/unit/reductions/exponentiated_gradient/test_exponentiatedgradient_arguments.py)
- [test/unit/reductions/exponentiated_gradient/test_exponentiatedgradient_smoke.py](test/unit/reductions/exponentiated_gradient/test_exponentiatedgradient_smoke.py)
- [test/unit/reductions/exponentiated_gradient/test_lagrangian.py](test/unit/reductions/exponentiated_gradient/test_lagrangian.py)
- [test/unit/reductions/grid_search/test_grid_search_arguments.py](test/unit/reductions/grid_search/test_grid_search_arguments.py)
- [test/unit/reductions/grid_search/test_grid_search_demographicparity.py](test/unit/reductions/grid_search/test_grid_search_demographicparity.py)
- [test/unit/reductions/grid_search/test_grid_search_regression.py](test/unit/reductions/grid_search/test_grid_search_regression.py)

</details>



This page documents the reductions approach for fairness mitigation in Fairlearn. The reductions approach transforms fairness constraints into a sequence of cost-sensitive classification problems, which can then be solved using standard machine learning algorithms. For information about other mitigation approaches, see [Fairness Mitigation Approaches](#3.2).

## What is the Reductions Approach?

The reductions approach casts disparity constraints as Lagrange multipliers, which cause the reweighting and relabelling of the input data. This *reduces* the fairness-constrained learning problem back to standard machine learning training. The approach is based on research described in Agarwal et al. (2018).

There are two main algorithms implementing this approach in Fairlearn:
1. `ExponentiatedGradient`: An iterative algorithm that repeatedly trains models with differently weighted data
2. `GridSearch`: A more direct approach that trains models across a grid of Lagrange multipliers

Both algorithms aim to satisfy fairness constraints while minimizing prediction error.

Sources: [fairlearn/reductions/__init__.py:3-9]()

## Architecture Overview

The reductions approach has three main components:

1. **Fairness constraints (moments)**: Mathematical formulations of fairness criteria
2. **Algorithms**: Methods that solve the constrained optimization problem
3. **Base estimator**: Any standard machine learning model that will be wrapped by the reduction algorithm

```mermaid
flowchart TB
    subgraph "Reductions Framework"
        A["Base ML Estimator
        (e.g., LogisticRegression)"] --> B["Reduction Algorithm
        (ExponentiatedGradient or GridSearch)"]
        C["Fairness Constraint (Moment)
        (e.g., DemographicParity)"] --> B
        B --> D["Fair Predictor"]
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
```

The workflow is:
1. Define a fairness constraint as a moment object
2. Instantiate a reduction algorithm with this constraint and a base estimator
3. Train the algorithm on your data
4. Use the resulting fair predictor for making predictions

Sources: [fairlearn/reductions/_exponentiated_gradient/exponentiated_gradient.py:31-43](), [fairlearn/reductions/_grid_search/grid_search.py:23-73]()

## Fairness Constraints (Moments)

Fairness constraints in the reductions approach are represented by "moments" - objects that define specific fairness criteria that the model should satisfy.

### Moment Hierarchy

```mermaid
classDiagram
    class Moment {
        +load_data()
        +gamma()
        +bound()
        +project_lambda()
        +signed_weights()
        +default_objective()
    }
    class ClassificationMoment {
        +_moment_type()
    }
    class LossMoment {
        +_moment_type()
        +reduction_loss
    }
    class UtilityParity {
        +index: MultiIndex
        +eps: float
        +ratio: float
    }
    class ErrorRate {
        +fp_cost: float
        +fn_cost: float
    }
    class DemographicParity {
        +short_name: str
    }
    class EqualizedOdds {
        +short_name: str
    }
    class TruePositiveRateParity {
        +short_name: str
    }
    class FalsePositiveRateParity {
        +short_name: str
    }
    class ErrorRateParity {
        +short_name: str
    }
    class BoundedGroupLoss {
        +upper_bound: float
    }
    class ConditionalLossMoment {
        +upper_bound: float
        +no_groups: bool
    }
    class MeanLoss
    
    Moment <|-- ClassificationMoment
    Moment <|-- LossMoment
    ClassificationMoment <|-- UtilityParity
    ClassificationMoment <|-- ErrorRate
    UtilityParity <|-- DemographicParity
    UtilityParity <|-- EqualizedOdds
    UtilityParity <|-- TruePositiveRateParity
    UtilityParity <|-- FalsePositiveRateParity
    UtilityParity <|-- ErrorRateParity
    LossMoment <|-- ConditionalLossMoment
    ConditionalLossMoment <|-- BoundedGroupLoss
    ConditionalLossMoment <|-- MeanLoss
```

Sources: [fairlearn/reductions/_moments/moment.py:18-126](), [fairlearn/reductions/_moments/utility_parity.py:38-537](), [fairlearn/reductions/_moments/error_rate.py:20-136](), [fairlearn/reductions/_moments/bounded_group_loss.py:15-137]()

### Common Fairness Constraints

| Constraint | Description | Use Case |
|------------|-------------|----------|
| DemographicParity | Ensures predictions are independent of the sensitive feature | When we want equal outcomes across groups |
| EqualizedOdds | Ensures equal true and false positive rates across groups | When we want to balance different types of errors |
| TruePositiveRateParity | Ensures equal true positive rates (equal opportunity) | When we want to focus on equal chances for positive predictions |
| FalsePositiveRateParity | Ensures equal false positive rates | When we want to focus on equal error rates for negative cases |
| ErrorRateParity | Ensures equal error rates across groups | When we want equal accuracy across groups |
| BoundedGroupLoss | Constrains the worst-case loss by group | For regression problems |

Sources: [fairlearn/reductions/_moments/utility_parity.py:288-537](), [fairlearn/reductions/_moments/bounded_group_loss.py:129-137]()

## Reduction Algorithms

### ExponentiatedGradient

The `ExponentiatedGradient` algorithm iteratively searches for a randomized classifier that satisfies the specified fairness constraints while minimizing the error rate. It uses the exponential gradient descent algorithm described in Agarwal et al. (2018).

```mermaid
flowchart TD
    A["Initialize λ vector (Lagrange multipliers)"] --> B["For t = 1 to max_iter"]
    B --> C["Compute weights based on λ"]
    C --> D["Train classifier h_t using weighted data"]
    D --> E["Update distribution Q over classifiers"]
    E --> F["Evaluate constraint violations γ"]
    F --> G["Update λ using exponential gradient update"]
    G --> H["Check for convergence"]
    H -- "Converged" --> I["Return randomized classifier"]
    H -- "Not converged" --> B
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
    style I fill:#f9f9f9,stroke:#333
```

The key parameters of ExponentiatedGradient are:
- `estimator`: The base ML algorithm
- `constraints`: The fairness constraints to enforce
- `eps`: Allowed fairness constraint violation
- `max_iter`: Maximum number of iterations
- `nu`: Convergence threshold
- `eta0`: Initial learning rate

The output of `ExponentiatedGradient` is a randomized classifier that makes predictions by randomly selecting from a set of classifiers according to weights learned during training.

Sources: [fairlearn/reductions/_exponentiated_gradient/exponentiated_gradient.py:31-360](), [fairlearn/reductions/_exponentiated_gradient/_lagrangian.py:37-284]()

### GridSearch

The `GridSearch` algorithm performs a grid search over a range of Lagrange multipliers to find a model that balances accuracy and fairness. It trains multiple models with different weights derived from Lagrange multipliers and selects the best one.

```mermaid
flowchart TD
    A["Generate grid of λ vectors (Lagrange multipliers)"] --> B["For each λ vector in grid"]
    B --> C["Compute sample weights based on λ"]
    C --> D["Train classifier h_λ using weighted data"]
    D --> E["Evaluate classifier h_λ"]
    E --> B
    B --> F["Select best classifier based on tradeoff between error and constraint violation"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

The key parameters of GridSearch are:
- `estimator`: The base ML algorithm
- `constraints`: The fairness constraints to enforce
- `selection_rule`: How to select the best model (currently only "tradeoff_optimization")
- `constraint_weight`: Weight of constraint violation in model selection
- `grid_size`: Number of Lagrange multipliers to generate
- `grid_limit`: Upper bound on the Lagrange multipliers

The output of `GridSearch` is a single classifier that best satisfies the specified tradeoff between accuracy and fairness.

Sources: [fairlearn/reductions/_grid_search/grid_search.py:23-254]()

## Code Components Map

The following diagram maps the code structure of the reductions approach:

```mermaid
flowchart TB
    subgraph "fairlearn.reductions"
        subgraph "Algorithms"
            EG["ExponentiatedGradient"]
            GS["GridSearch"]
        end
        
        subgraph "Moments (Fairness Constraints)"
            subgraph "Base Moments"
                M["Moment"]
                CM["ClassificationMoment"]
                LM["LossMoment"]
            end
            
            subgraph "Classification Moments"
                UP["UtilityParity"]
                DP["DemographicParity"]
                EO["EqualizedOdds"]
                TPR["TruePositiveRateParity"]
                FPR["FalsePositiveRateParity"]
                ERP["ErrorRateParity"]
                ER["ErrorRate"]
            end
            
            subgraph "Regression Moments"
                CLM["ConditionalLossMoment"]
                BGL["BoundedGroupLoss"]
                ML["MeanLoss"]
            end
            
            subgraph "Loss Functions"
                SL["SquareLoss"]
                AL["AbsoluteLoss"]
                ZOL["ZeroOneLoss"]
            end
        end
        
        subgraph "Internal Components"
            L["_Lagrangian"]
            GG["_GridGenerator"]
        end
    end
    
    M --> CM
    M --> LM
    CM --> UP
    CM --> ER
    UP --> DP
    UP --> EO
    UP --> TPR
    UP --> FPR
    UP --> ERP
    LM --> CLM
    CLM --> BGL
    CLM --> ML
    AL --> ZOL
    
    EG --> L
    GS --> GG
    
    style EG fill:#f9f9f9,stroke:#333
    style GS fill:#f9f9f9,stroke:#333
    style M fill:#f9f9f9,stroke:#333
    style CM fill:#f9f9f9,stroke:#333
    style LM fill:#f9f9f9,stroke:#333
    style UP fill:#f9f9f9,stroke:#333
    style DP fill:#f9f9f9,stroke:#333
    style EO fill:#f9f9f9,stroke:#333
    style TPR fill:#f9f9f9,stroke:#333
    style FPR fill:#f9f9f9,stroke:#333
    style ERP fill:#f9f9f9,stroke:#333
    style ER fill:#f9f9f9,stroke:#333
    style CLM fill:#f9f9f9,stroke:#333
    style BGL fill:#f9f9f9,stroke:#333
    style ML fill:#f9f9f9,stroke:#333
    style SL fill:#f9f9f9,stroke:#333
    style AL fill:#f9f9f9,stroke:#333
    style ZOL fill:#f9f9f9,stroke:#333
    style L fill:#f9f9f9,stroke:#333
    style GG fill:#f9f9f9,stroke:#333
```

Sources: [fairlearn/reductions/__init__.py:10-49](), [fairlearn/reductions/_moments/__init__.py:4-41]()

## Usage Examples

### Using ExponentiatedGradient with Demographic Parity

```python
from fairlearn.reductions import ExponentiatedGradient, DemographicParity
from sklearn.linear_model import LogisticRegression

# Create the fairness constraint
constraint = DemographicParity()

# Create the mitigator
mitigator = ExponentiatedGradient(
    LogisticRegression(solver='liblinear'),
    constraints=constraint,
    eps=0.01,
    max_iter=50
)

# Train the mitigator
mitigator.fit(X, y, sensitive_features=A)

# Make predictions
y_pred = mitigator.predict(X_test)
```

In this example:
1. We create a `DemographicParity` constraint
2. We instantiate `ExponentiatedGradient` with a logistic regression base estimator
3. We train the mitigator with our data, including sensitive features
4. We use the resulting fair model to make predictions

Sources: [fairlearn/reductions/_exponentiated_gradient/exponentiated_gradient.py:124-283]()

### Using GridSearch with Equalized Odds

```python
from fairlearn.reductions import GridSearch, EqualizedOdds
from sklearn.ensemble import RandomForestClassifier

# Create the fairness constraint
constraint = EqualizedOdds()

# Create the mitigator
mitigator = GridSearch(
    RandomForestClassifier(),
    constraints=constraint,
    grid_size=20,
    constraint_weight=0.5
)

# Train the mitigator
mitigator.fit(X, y, sensitive_features=A)

# Make predictions
y_pred = mitigator.predict(X_test)
```

In this example:
1. We create an `EqualizedOdds` constraint
2. We instantiate `GridSearch` with a random forest base estimator
3. We specify that we want to use 20 grid points and an equal weighting between error and constraint violation
4. We train the mitigator with our data
5. We use the resulting fair model to make predictions

Sources: [fairlearn/reductions/_grid_search/grid_search.py:111-226]()

## How the Algorithms Work

### Detailed Workflow of ExponentiatedGradient

1. **Initialization**:
   - Initialize Lagrange multipliers λ
   - Set learning rate η

2. **Iterative process**:
   - For each iteration t:
     1. Calculate sample weights based on current λ
     2. If classification problem, relabel data based on sign of weights
     3. Train base estimator on weighted (and possibly relabeled) data
     4. Add new predictor to ensemble
     5. Evaluate constraint violation γ
     6. Update λ using exponential gradient: λ ← λ * exp(η * (γ - bound))
     7. Check for convergence based on duality gap

3. **Output**:
   - A randomized predictor that selects from trained base models with learned probabilities

The core of the algorithm is in the `_Lagrangian` class which handles the optimization process.

Sources: [fairlearn/reductions/_exponentiated_gradient/exponentiated_gradient.py:124-283](), [fairlearn/reductions/_exponentiated_gradient/_lagrangian.py:37-284]()

### Detailed Workflow of GridSearch

1. **Grid generation**:
   - Generate a grid of Lagrange multipliers λ

2. **Training process**:
   - For each λ in the grid:
     1. Calculate signed weights based on λ
     2. If classification problem, relabel data based on sign of weights
     3. Train base estimator on weighted (and possibly relabeled) data
     4. Evaluate objective and constraint violations

3. **Model selection**:
   - Select the best model based on a weighted combination of error and constraint violation:
     - score = objective_weight * error + constraint_weight * max_constraint_violation

4. **Output**:
   - A single predictor that best satisfies the tradeoff between accuracy and fairness

Sources: [fairlearn/reductions/_grid_search/grid_search.py:111-226]()

## Comparison of ExponentiatedGradient and GridSearch

| Aspect | ExponentiatedGradient | GridSearch |
|--------|------------------------|------------|
| **Approach** | Iterative optimization | Exhaustive search |
| **Output** | Randomized classifier | Single classifier |
| **Optimality** | Can get arbitrarily close to optimal solution | Limited by grid resolution |
| **Computation** | Can be more efficient for high-dimensional problems | Exponential complexity with constraint dimensions |
| **Parameters** | Requires tuning convergence parameters | Requires setting grid size and bounds |
| **Use case** | When high precision is needed | When a simple, deterministic model is preferred |

Sources: [fairlearn/reductions/_exponentiated_gradient/exponentiated_gradient.py:31-99](), [fairlearn/reductions/_grid_search/grid_search.py:23-76]()

## References

Agarwal, A., Beygelzimer, A., Dudík, M., Langford, J., & Wallach, H. (2018). A Reductions Approach to Fair Classification. International Conference on Machine Learning (ICML).

---

# Page: Postprocessing with ThresholdOptimizer

# Postprocessing with ThresholdOptimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairlearn/postprocessing/_interpolated_thresholder.py](fairlearn/postprocessing/_interpolated_thresholder.py)
- [fairlearn/postprocessing/_threshold_optimizer.py](fairlearn/postprocessing/_threshold_optimizer.py)
- [fairlearn/show_versions.py](fairlearn/show_versions.py)
- [fairlearn/utils/_common.py](fairlearn/utils/_common.py)
- [fairlearn/utils/_input_validation.py](fairlearn/utils/_input_validation.py)
- [test/install/test_no_matplotlib.py](test/install/test_no_matplotlib.py)
- [test/unit/input_convertors.py](test/unit/input_convertors.py)
- [test/unit/postprocessing/conftest.py](test/unit/postprocessing/conftest.py)
- [test/unit/postprocessing/test_plots.py](test/unit/postprocessing/test_plots.py)
- [test/unit/postprocessing/test_smoke.py](test/unit/postprocessing/test_smoke.py)
- [test/unit/postprocessing/test_threshold_optimization.py](test/unit/postprocessing/test_threshold_optimization.py)
- [test/unit/test_show_versions.py](test/unit/test_show_versions.py)
- [test/unit/utils/test_input_manipulations.py](test/unit/utils/test_input_manipulations.py)
- [test/unit/utils/test_utils.py](test/unit/utils/test_utils.py)

</details>



## Purpose and Overview

ThresholdOptimizer is a post-processing fairness mitigation technique in Fairlearn that applies group-specific thresholds to classifier predictions. It optimizes model performance objectives (like accuracy) while enforcing fairness constraints across different demographic groups. This approach is based on the algorithm proposed by Hardt, Price, and Srebro in their paper "Equality of Opportunity in Supervised Learning".

Post-processing techniques like ThresholdOptimizer have the advantage of being model-agnostic - they work with any classifier without modifying its training process. For preprocessing approaches, see [Preprocessing with CorrelationRemover](#3.2.4), and for in-processing techniques, see [Reductions Approach](#3.2.1).

Sources: [fairlearn/postprocessing/_threshold_optimizer.py:4-9](), [fairlearn/postprocessing/_threshold_optimizer.py:107-116]()

## Algorithm Overview

```mermaid
flowchart TD
    A["Base Classifier<br>Predictions"] --> B["ThresholdOptimizer"]
    S["Sensitive Features"] --> B
    L["True Labels"] --> B
    
    subgraph ThresholdOptimizer
    B --> C["Group Data by<br>Sensitive Feature"]
    C --> D1["Simple Constraints Path"]
    C --> D2["Equalized Odds Path"]
    
    D1 --> E1["Calculate Tradeoff<br>Curves Per Group"]
    D2 --> E2["Calculate ROC<br>Curves Per Group"]
    
    E1 --> F1["Find Optimal<br>Threshold Per Group"]
    E2 --> F2["Find Overlapping<br>ROC Region"]
    F2 --> F3["Find Optimal Point<br>in Overlapping Region"]
    
    F1 --> G["Create InterpolatedThresholder"]
    F3 --> G
    end
    
    G --> H["Fair Predictions"]
```

Sources: [fairlearn/postprocessing/_threshold_optimizer.py:381-489](), [fairlearn/postprocessing/_threshold_optimizer.py:491-616]()

ThresholdOptimizer works in two main phases:

1. **Fitting Phase**: Analyzes the base classifier's predictions across different demographic groups and learns optimal thresholds for each group.

2. **Prediction Phase**: Applies the learned group-specific thresholds to new predictions from the base classifier.

The algorithm has two different optimization paths depending on the fairness constraint:
- For simple constraints (demographic parity, selection rate parity, etc.): optimizes tradeoff curves for each group
- For equalized odds: finds the overlapping region of ROC curves across groups

Sources: [fairlearn/postprocessing/_threshold_optimizer.py:255-331]()

## Supported Fairness Constraints

ThresholdOptimizer supports the following fairness constraints:

| Constraint | Description | Metric Matched Across Groups |
|------------|-------------|------------------------------|
| `demographic_parity` or `selection_rate_parity` | Match selection rate across groups | Fraction of positive predictions |
| `false_positive_rate_parity` | Match false positive rates | False positive rate |
| `false_negative_rate_parity` | Match false negative rates | False negative rate |
| `true_positive_rate_parity` | Match true positive rates | True positive rate |
| `true_negative_rate_parity` | Match true negative rates | True negative rate |
| `equalized_odds` | Match both true positive and false positive rates | Both TPR and FPR |

Sources: [fairlearn/postprocessing/_threshold_optimizer.py:56-78](), [fairlearn/postprocessing/_threshold_optimizer.py:124-136]()

## Usage Example

Here's a basic example of how to use ThresholdOptimizer:

```python
from fairlearn.postprocessing import ThresholdOptimizer
from sklearn.linear_model import LogisticRegression

# Train an unconstrained classifier
unconstrained_model = LogisticRegression()
unconstrained_model.fit(X_train, y_train)

# Apply ThresholdOptimizer with demographic parity constraint
threshold_optimizer = ThresholdOptimizer(
    estimator=unconstrained_model,
    constraints="demographic_parity",
    objective="accuracy_score",
    prefit=True,
    predict_method='predict_proba'
)

# Fit the threshold optimizer
threshold_optimizer.fit(X_train, y_train, sensitive_features=sensitive_features_train)

# Make fair predictions
fair_predictions = threshold_optimizer.predict(X_test, sensitive_features=sensitive_features_test)
```

Sources: [fairlearn/postprocessing/_threshold_optimizer.py:202-219]()

## Internal Implementation

```mermaid
classDiagram
    class ThresholdOptimizer {
        +estimator
        +constraints
        +objective
        +grid_size
        +flip
        +prefit
        +predict_method
        +fit(X, y, sensitive_features)
        +predict(X, sensitive_features)
        -_pmf_predict(X, sensitive_features)
        -_threshold_optimization_for_simple_constraints()
        -_threshold_optimization_for_equalized_odds()
    }
    
    class InterpolatedThresholder {
        +estimator
        +interpolation_dict
        +prefit
        +predict_method
        +fit(X, y)
        +predict(X, sensitive_features)
        -_pmf_predict(X, sensitive_features)
    }
    
    ThresholdOptimizer --> InterpolatedThresholder : creates
    ThresholdOptimizer --> "BaseEstimator" : wraps
```

Sources: [fairlearn/postprocessing/_threshold_optimizer.py:108-246](), [fairlearn/postprocessing/_interpolated_thresholder.py:21-179]()

The ThresholdOptimizer is implemented as a scikit-learn compatible meta-estimator that wraps around a base classifier. The key components are:

1. **ThresholdOptimizer**: The main class that implements constraint-specific optimization algorithms.
2. **InterpolatedThresholder**: A helper class that applies the learned thresholds during prediction.

The optimization process depends on the constraint:

### Simple Constraints Workflow

For constraints like demographic parity, selection rate parity, and various rate parities:

1. Group data by sensitive feature values
2. For each group, calculate a tradeoff curve between the constraint metric and the objective
3. Find the point on each curve that maximizes the overall objective while satisfying the constraint
4. Create an InterpolatedThresholder that applies the appropriate thresholds for each group

Sources: [fairlearn/postprocessing/_threshold_optimizer.py:381-489]()

### Equalized Odds Workflow

For the equalized odds constraint:

1. Group data by sensitive feature values
2. For each group, calculate an ROC curve (true positive rate vs. false positive rate)
3. Find the overlapping region of all ROC curves
4. Identify the point in the overlapping region that maximizes the objective
5. Create an InterpolatedThresholder that applies the appropriate thresholds and adjustments

Sources: [fairlearn/postprocessing/_threshold_optimizer.py:491-616]()

## Prediction Process

```mermaid
sequenceDiagram
    participant User
    participant TO as ThresholdOptimizer
    participant IT as InterpolatedThresholder
    participant Base as BaseEstimator
    
    User->>TO: predict(X, sensitive_features)
    TO->>IT: predict(X, sensitive_features)
    IT->>Base: get_soft_predictions(X)
    Base-->>IT: soft_predictions
    
    loop For each instance
        IT->>IT: Determine sensitive feature group
        IT->>IT: Apply group-specific threshold
        alt Simple constraint
            IT->>IT: Apply p0*operation0 + p1*operation1
        else Equalized odds
            IT->>IT: Apply p_ignore*prediction_constant + (1-p_ignore)*(p0*operation0 + p1*operation1)
        end
    end
    
    IT-->>TO: Thresholded predictions
    TO-->>User: Fair predictions (0 or 1)
```

Sources: [fairlearn/postprocessing/_threshold_optimizer.py:333-357](), [fairlearn/postprocessing/_interpolated_thresholder.py:154-179]()

During prediction:

1. ThresholdOptimizer gets soft predictions from the base classifier
2. For each instance, it identifies the sensitive feature value
3. It applies the group-specific thresholding operation based on the interpolation dictionary
4. For equalized odds, it may also apply a randomized operation with probability p_ignore
5. The final predictions are binary (0 or 1)

## Key Parameters

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `estimator` | Base estimator to be post-processed | scikit-learn compatible estimator | None |
| `constraints` | Fairness constraint to enforce | String | "demographic_parity" |
| `objective` | Performance objective to optimize | String | "accuracy_score" |
| `grid_size` | Number of points for constraint metric discretization | Integer | 1000 |
| `flip` | Whether to allow flipping decisions | Boolean | False |
| `prefit` | Whether to avoid refitting the estimator | Boolean | False |
| `predict_method` | Method used to get output values from estimator | String | "auto" |

Sources: [fairlearn/postprocessing/_threshold_optimizer.py:222-253]()

Not all combinations of constraints and objectives are valid. The available objectives depend on the selected constraint:

- All simple constraints support: `accuracy_score`, `balanced_accuracy_score`, `selection_rate`, `true_positive_rate`, `true_negative_rate`
- Equalized odds only supports: `accuracy_score`, `balanced_accuracy_score`

Sources: [fairlearn/postprocessing/_threshold_optimizer.py:73-88](), [fairlearn/postprocessing/_threshold_optimizer.py:96-105]()

## Implementation Details

ThresholdOptimizer makes several implementation choices worth noting:

1. **Curve Calculation**: 
   - For simple constraints, it calculates tradeoff curves for each sensitive feature group
   - For equalized odds, it calculates ROC curves and finds their overlap

2. **Probability Mass Function**:
   - The `_pmf_predict` method returns probabilities for predicting 0 or 1
   - The public `predict` method converts these probabilities to binary predictions

3. **Interpolation**:
   - Each sensitive feature value has its own interpolation dictionary
   - For equalized odds, this includes `p_ignore` which determines when to use a constant prediction

Sources: [fairlearn/postprocessing/_threshold_optimizer.py:359-375](), [fairlearn/postprocessing/_interpolated_thresholder.py:106-152]()

## Limitations and Considerations

1. **Binary Classification Only**: ThresholdOptimizer only works for binary classification problems (0/1 labels).

2. **Single Sensitive Feature**: When multiple sensitive features are provided, they are compressed into a single column using a string concatenation approach.

3. **Information Loss**: Like other post-processing methods, ThresholdOptimizer may discard useful information from the base classifier.

4. **Runtime Performance**: The algorithm requires calculating separate thresholds for each unique value of the sensitive feature, which may be computationally expensive for high-cardinality features.

5. **Training-Test Gap**: If the distribution of sensitive features differs between training and testing data, the performance of ThresholdOptimizer may degrade.

Sources: [fairlearn/postprocessing/_threshold_optimizer.py:619-707](), [fairlearn/utils/_input_validation.py:135-171]()

## Implementation in the Codebase

The ThresholdOptimizer implementation spans several files:

1. `fairlearn/postprocessing/_threshold_optimizer.py` - Main implementation
2. `fairlearn/postprocessing/_interpolated_thresholder.py` - Class for applying thresholds
3. `fairlearn/utils/_input_validation.py` - Validation of inputs
4. `fairlearn/utils/_common.py` - Utility functions

The core algorithm is implemented in two methods:
- `_threshold_optimization_for_simple_constraints` for demographic parity and similar constraints
- `_threshold_optimization_for_equalized_odds` for equalized odds constraint

Sources: [fairlearn/postprocessing/_threshold_optimizer.py:381-489](), [fairlearn/postprocessing/_threshold_optimizer.py:491-616]()

---

# Page: Adversarial Approach

# Adversarial Approach

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairlearn/adversarial/_adversarial_mitigation.py](fairlearn/adversarial/_adversarial_mitigation.py)
- [fairlearn/adversarial/_constants.py](fairlearn/adversarial/_constants.py)
- [fairlearn/adversarial/_preprocessor.py](fairlearn/adversarial/_preprocessor.py)
- [fairlearn/adversarial/_pytorch_engine.py](fairlearn/adversarial/_pytorch_engine.py)
- [fairlearn/adversarial/_tensorflow_engine.py](fairlearn/adversarial/_tensorflow_engine.py)
- [test/unit/adversarial/helper.py](test/unit/adversarial/helper.py)
- [test/unit/adversarial/test_adversarial_mitigation.py](test/unit/adversarial/test_adversarial_mitigation.py)
- [test/unit/adversarial/test_preprocessing.py](test/unit/adversarial/test_preprocessing.py)

</details>



This page documents the adversarial debiasing approach in Fairlearn, which enables training machine learning models while mitigating unfairness through adversarial techniques. Fairlearn's adversarial approach implements the supervised learning method proposed in "Mitigating Unwanted Biases with Adversarial Learning" (Zhang et al., 2018).

## Overview

The adversarial approach uses neural networks and adversarial training to mitigate bias while maintaining predictive performance. It consists of two models: a predictor model that aims to predict the target variable, and an adversary model that tries to predict sensitive attributes from the predictor's output. By setting these models in opposition, the training procedure encourages the predictor to make fair predictions that don't reveal sensitive attributes.

```mermaid
flowchart TB
    subgraph "Adversarial Debiasing System"
        X["Features"] --> PredictorModel["Predictor Model"]
        PredictorModel --> Y_hat["Predicted Output"]
        Y_hat --> AdversaryModel["Adversary Model"]
        AdversaryModel --> SF_hat["Predicted Sensitive Features"]
        Y["Actual Labels"] --> PredictorLoss["Predictor Loss"]
        Y_hat --> PredictorLoss
        SF["Sensitive Features"] --> AdversaryLoss["Adversary Loss"]
        SF_hat --> AdversaryLoss
        PredictorLoss --> GradientAdjustment["Gradient Adjustment"]
        AdversaryLoss --> GradientAdjustment
        GradientAdjustment --> PredictorUpdate["Update Predictor"]
        AdversaryLoss --> AdversaryUpdate["Update Adversary"]
    end
```

Sources: [fairlearn/adversarial/_adversarial_mitigation.py:43-841]()

## System Architecture

Fairlearn's adversarial approach consists of multiple interrelated components:

```mermaid
classDiagram
    class _AdversarialFairness {
        +backend: str|BackendEngine
        +predictor_model
        +adversary_model
        +constraints: str
        +fit(X, y, sensitive_features)
        +predict(X)
        -_validate_backend()
        -_set_predictor_function()
    }
    
    class AdversarialFairnessClassifier {
        +predict_proba(X)
    }
    
    class AdversarialFairnessRegressor {
    }
    
    class BackendEngine {
        +train_step(X, Y, Z)
        +evaluate(X)
        +get_optimizer(optimizer, model)
        +get_loss(dist_type)
        +get_model(list_nodes)
    }
    
    class PytorchEngine {
        +train_step(X, Y, Z)
        +evaluate(X)
    }
    
    class TensorflowEngine {
        +train_step(X, Y, Z)
        +evaluate(X)
    }
    
    class FloatTransformer {
        +transformer: str|TransformerMixin
        +fit(X, y)
        +transform(X)
        +inverse_transform(y)
    }
    
    _AdversarialFairness <|-- AdversarialFairnessClassifier
    _AdversarialFairness <|-- AdversarialFairnessRegressor
    _AdversarialFairness --> BackendEngine: uses
    BackendEngine <|-- PytorchEngine
    BackendEngine <|-- TensorflowEngine
    _AdversarialFairness --> FloatTransformer: uses for preprocessing
```

Sources: 
- [fairlearn/adversarial/_adversarial_mitigation.py:43-211]()
- [fairlearn/adversarial/_adversarial_mitigation.py:843-881]()
- [fairlearn/adversarial/_pytorch_engine.py:11-229]()
- [fairlearn/adversarial/_tensorflow_engine.py:13-174]()
- [fairlearn/adversarial/_preprocessor.py:14-124]()

The architecture consists of:

1. **Base Estimator**: `_AdversarialFairness` implements the core algorithm for the adversarial debiasing approach.

2. **Specialized Estimators**:
   - `AdversarialFairnessClassifier`: For classification tasks
   - `AdversarialFairnessRegressor`: For regression tasks

3. **Backend Engines**: Implementing framework-specific operations
   - `PytorchEngine`: Handles PyTorch-specific operations
   - `TensorflowEngine`: Handles TensorFlow-specific operations

4. **Data Preprocessing**: `FloatTransformer` preprocesses features and sensitive attributes to a format suitable for neural networks.

Sources: [fairlearn/adversarial/_adversarial_mitigation.py:43-211](), [fairlearn/adversarial/_adversarial_mitigation.py:843-881]()

## How Adversarial Debiasing Works

The adversarial approach trains two neural networks simultaneously with competing objectives:

```mermaid
sequenceDiagram
    participant P as Predictor
    participant A as Adversary
    
    Note over P,A: Step 1: Train predictor to predict y
    P->>P: Calculate predictor loss LP
    P->>P: Compute gradients dW_LP
    
    Note over P,A: Step 2: Train adversary to predict sensitive features
    P->>A: Pass predicted y_hat
    A->>A: Calculate adversary loss LA
    A->>A: Compute gradients dU_LA
    A->>P: Compute gradients dW_LA for predictor
    
    Note over P,A: Step 3: Update predictor with adjusted gradients
    P->>P: Project dW_LA to dW_LP
    P->>P: Adjust predictor gradients using alpha
    P->>P: Update predictor parameters
    
    Note over P,A: Step 4: Update adversary with its gradients
    A->>A: Update adversary parameters
```

Sources: [fairlearn/adversarial/_pytorch_engine.py:72-118](), [fairlearn/adversarial/_tensorflow_engine.py:46-91]()

### Algorithm Details

1. The predictor model produces predictions `Y_hat` based on input features `X`.
   
2. The predictor is trained with a loss function appropriate for the task (binary cross-entropy for binary classification, categorical cross-entropy for multi-class, or mean squared error for regression).

3. The adversary model tries to predict sensitive features `A` from `Y_hat` (and also `Y` for equalized odds).

4. The adversary is trained with a loss function appropriate for the sensitive features.

5. The predictor's gradient is adjusted to balance between minimizing prediction error and preventing the adversary from predicting sensitive attributes.

The key parameter `alpha` controls the trade-off between task performance and fairness. Higher values prioritize fairness, while lower values prioritize task performance.

Sources: [fairlearn/adversarial/_adversarial_mitigation.py:43-96](), [fairlearn/adversarial/_adversarial_mitigation.py:155-160]()

### Fairness Constraints

The system supports two fairness constraints:

1. **Demographic Parity**: The adversary only receives the predictor's output. This encourages the predictor to make predictions independent of sensitive attributes.

2. **Equalized Odds**: The adversary receives both the predictor's output and the true labels. This encourages the predictor to have similar error rates across sensitive attribute groups.

The constraint is selected via the `constraints` parameter:

```python
# For demographic parity
mitigator = AdversarialFairnessClassifier(constraints="demographic_parity")

# For equalized odds
mitigator = AdversarialFairnessClassifier(constraints="equalized_odds")
```

Sources: [fairlearn/adversarial/_adversarial_mitigation.py:282-291]()

## Backend System

Fairlearn's adversarial approach supports two neural network frameworks: PyTorch and TensorFlow. The backend system provides an abstraction layer that allows using either framework with the same API.

```mermaid
graph TD
    subgraph "Adversarial System"
        AF["_AdversarialFairness"]
        AFC["AdversarialFairnessClassifier"]
        AFR["AdversarialFairnessRegressor"]
        
        AF --> AFC
        AF --> AFR
    end
    
    subgraph "Backend System"
        BE["BackendEngine"]
        PE["PytorchEngine"]
        TE["TensorflowEngine"]
        
        BE --> PE
        BE --> TE
    end
    
    AF --> BE
    
    subgraph "Neural Networks"
        PM["Predictor Model"]
        AM["Adversary Model"]
    end
    
    PE --> PM
    PE --> AM
    TE --> PM
    TE --> AM
```

Sources: 
- [fairlearn/adversarial/_adversarial_mitigation.py:716-796]()
- [fairlearn/adversarial/_pytorch_engine.py:11-229]()
- [fairlearn/adversarial/_tensorflow_engine.py:13-174]()

### Backend Selection

The backend can be automatically inferred from the provided models or explicitly specified:

```python
# Auto detect backend (default)
mitigator = AdversarialFairnessClassifier(backend="auto")

# Use PyTorch
mitigator = AdversarialFairnessClassifier(backend="torch")

# Use TensorFlow
mitigator = AdversarialFairnessClassifier(backend="tensorflow")
```

The backend system handles:

1. **Model Creation**: Converting model specifications to actual neural network models
2. **Optimization**: Setting up and using the appropriate optimizers
3. **Loss Functions**: Creating and applying appropriate loss functions
4. **Training Steps**: Implementing the adversarial training algorithm
5. **Prediction**: Handling model evaluation

Sources: [fairlearn/adversarial/_adversarial_mitigation.py:716-796]()

## Using Adversarial Fairness Estimators

### Basic Usage

```python
from fairlearn.adversarial import AdversarialFairnessClassifier

# Create a classifier with default settings
clf = AdversarialFairnessClassifier(
    constraints="demographic_parity",
    alpha=1.0
)

# Train the model
clf.fit(X_train, y_train, sensitive_features=sensitive_features_train)

# Make predictions
y_pred = clf.predict(X_test)
```

### Neural Network Models

Models can be specified in several ways:

1. **List Format**: A simple list where integers represent layer sizes and strings represent activation functions:

```python
# A network with two hidden layers (10 and 5 nodes) and ReLU activations
clf = AdversarialFairnessClassifier(
    predictor_model=[10, "ReLU", 5, "ReLU"],
    adversary_model=[5, "ReLU"]
)
```

2. **Framework-Specific Models**: Directly provide PyTorch or TensorFlow models:

```python
# PyTorch example
import torch.nn as nn

class PredictorNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(input_dim, 10),
            nn.ReLU(),
            nn.Linear(10, 1),
            nn.Sigmoid()
        )
    
    def forward(self, x):
        return self.layers(x)

clf = AdversarialFairnessClassifier(
    predictor_model=PredictorNet(),
    adversary_model=[5, "ReLU"]
)
```

Sources: [fairlearn/adversarial/_adversarial_mitigation.py:97-116](), [fairlearn/adversarial/_adversarial_mitigation.py:844-939](), [test/unit/adversarial/test_adversarial_mitigation.py:31-56]()

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `backend` | Framework to use: "auto", "torch", or "tensorflow" | "auto" |
| `predictor_model` | Neural network model for prediction | `[]` (no hidden layers) |
| `adversary_model` | Neural network model for adversary | `[]` (no hidden layers) |
| `constraints` | Fairness constraint: "demographic_parity" or "equalized_odds" | "demographic_parity" |
| `alpha` | Trade-off parameter (higher values prioritize fairness) | 1.0 |
| `learning_rate` | Learning rate for optimization | 0.001 |
| `epochs` | Number of training epochs | 1 |
| `batch_size` | Batch size for training | 32 |
| `shuffle` | Whether to shuffle data before each epoch | False |
| `warm_start` | Whether to reuse the trained model for further training | False |

Sources: [fairlearn/adversarial/_adversarial_mitigation.py:212-238](), [fairlearn/adversarial/_adversarial_mitigation.py:88-210]()

## Data Preprocessing

The adversarial approach automatically preprocesses data using the `FloatTransformer` class:

```mermaid
flowchart LR
    subgraph "Data Preprocessing"
        Input["Input Data"]
        
        subgraph "Type Detection"
            YType["Target Type Detection"]
            SFType["Sensitive Feature Type Detection"]
        end
        
        subgraph "Transformation"
            Binary["Binary Data: OneHotEncoder"]
            Multiclass["Multiclass Data: OneHotEncoder"]
            Continuous["Continuous Data: No Change"]
        end
        
        Output["Transformed Data (2D float arrays)"]
        
        Input --> YType
        Input --> SFType
        YType --> Binary
        YType --> Multiclass
        YType --> Continuous
        SFType --> Binary
        SFType --> Multiclass
        SFType --> Continuous
        Binary --> Output
        Multiclass --> Output
        Continuous --> Output
    end
```

Sources: [fairlearn/adversarial/_preprocessor.py:14-124](), [test/unit/adversarial/test_preprocessing.py:64-72]()

The `FloatTransformer` handles:

1. **Automatic Type Detection**: Determines if data is binary, multiclass, or continuous
2. **One-Hot Encoding**: Applies one-hot encoding to categorical data
3. **Output Normalization**: Ensures all outputs are 2D float arrays suitable for neural networks
4. **Inverse Transformation**: Converts predictions back to the original format

This preprocessing system allows the adversarial approach to handle various types of features and sensitive attributes without manual preprocessing.

Sources: [fairlearn/adversarial/_preprocessor.py:36-48](), [fairlearn/adversarial/_preprocessor.py:79-102]()

## Optimizing Models for Fairness

The optimization process in the adversarial approach involves:

```mermaid
flowchart TB
    subgraph "Adversarial Training Loop"
        Initialization["Initialize Models & Optimizers"]
        ForEpoch["For each epoch"]
        ForBatch["For each batch"]
        
        subgraph "Forward Pass"
            PredictorForward["Predictor Forward Pass"]
            PredictorLoss["Calculate Predictor Loss LP"]
            AdversaryForward["Adversary Forward Pass"]
            AdversaryLoss["Calculate Adversary Loss LA"]
        end
        
        subgraph "Gradient Calculation"
            PredictorGradient["Calculate dW_LP"]
            AdversaryGradient["Calculate dW_LA"]
            ProjectGradient["Project dW_LA onto dW_LP"]
            AdjustGradient["Adjust Gradient: dW_LP - proj - alpha * dW_LA"]
        end
        
        subgraph "Update Step"
            UpdatePredictor["Update Predictor Weights"]
            UpdateAdversary["Update Adversary Weights"]
        end
        
        Initialization --> ForEpoch
        ForEpoch --> ForBatch
        ForBatch --> PredictorForward
        PredictorForward --> PredictorLoss
        PredictorLoss --> PredictorGradient
        PredictorGradient --> AdversaryForward
        AdversaryForward --> AdversaryLoss
        AdversaryLoss --> AdversaryGradient
        AdversaryGradient --> ProjectGradient
        ProjectGradient --> AdjustGradient
        AdjustGradient --> UpdatePredictor
        AdversaryGradient --> UpdateAdversary
        UpdatePredictor --> ForBatch
        UpdateAdversary --> ForBatch
    end
```

Sources: 
- [fairlearn/adversarial/_adversarial_mitigation.py:399-527]()
- [fairlearn/adversarial/_pytorch_engine.py:72-118]()
- [fairlearn/adversarial/_tensorflow_engine.py:46-91]()

The key part of the optimization is the gradient adjustment, which:

1. Calculates predictor loss gradients (`dW_LP`)
2. Calculates adversary loss gradients with respect to predictor parameters (`dW_LA`)
3. Projects `dW_LA` onto `dW_LP` to find the component in the same direction
4. Removes the projection and adds a weighted component of `dW_LA` controlled by `alpha`

The modified gradient update helps the predictor become simultaneously good at predicting the target variable while making it harder for the adversary to predict sensitive attributes.

Sources: [fairlearn/adversarial/_pytorch_engine.py:107-113](), [fairlearn/adversarial/_tensorflow_engine.py:76-82]()

## Summary

Fairlearn's adversarial approach provides a powerful technique for training fair models using neural networks. It:

1. Uses adversarial training to mitigate biases in model predictions
2. Supports both PyTorch and TensorFlow as backend frameworks
3. Handles classification and regression tasks
4. Implements both demographic parity and equalized odds fairness constraints
5. Provides flexibility in model specification and training parameters

This approach is most suitable when neural networks are the preferred model choice and when fine-grained control over the fairness-performance trade-off is desired.

For other fairness mitigation approaches in Fairlearn, see [Reductions Approach](#3.2.1), [Postprocessing with ThresholdOptimizer](#3.2.2), and [Preprocessing with CorrelationRemover](#3.2.4).

---

# Page: Preprocessing with CorrelationRemover

# Preprocessing with CorrelationRemover

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/installation_and_version_guide/v0.13.0.rst](docs/user_guide/installation_and_version_guide/v0.13.0.rst)
- [fairlearn/preprocessing/_correlation_remover.py](fairlearn/preprocessing/_correlation_remover.py)
- [test/conftest.py](test/conftest.py)
- [test/unit/preprocessing/linear_dep_remover/test_sklearn_compat.py](test/unit/preprocessing/linear_dep_remover/test_sklearn_compat.py)

</details>



## Purpose and Overview

This document explains how to use the `CorrelationRemover` class, a preprocessing transformer in Fairlearn that reduces correlations between sensitive features and other features in your dataset. This preprocessing approach can be used before training a machine learning model to mitigate bias by removing linear associations between protected attributes and other features.

For information about other mitigation approaches, see the general [Fairness Mitigation Approaches](#3.2).

Sources: [fairlearn/preprocessing/_correlation_remover.py:14-85]()

## What is Correlation Remover?

`CorrelationRemover` is a scikit-learn compatible transformer that filters out correlations between sensitive features and other features in a dataset while retaining as much information as possible. It applies linear transformations to the non-sensitive features to remove their correlation with the sensitive ones.

This preprocessing technique can be an important first step in fairness mitigation, particularly when you want to ensure that your model doesn't implicitly use protected attributes through correlated proxy variables.

### Where CorrelationRemover Fits in the Fairlearn Ecosystem

```mermaid
flowchart TD
    A["Input Data (X, y, sensitive_features)"] --> B["Preprocessing"]
    B --> C["CorrelationRemover"]
    C --> D["Transformed Data (X')"]
    D --> E["Model Training"]
    E --> F["Fairness Assessment"]
    F --> G["Additional Mitigation"]
    G --> E
    
    style A fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
```

Sources: [fairlearn/preprocessing/_correlation_remover.py:14-85]()

## How CorrelationRemover Works

The `CorrelationRemover` uses linear regression to find and remove correlations between sensitive features and other features in your dataset. The process works as follows:

```mermaid
flowchart LR
    A["Input Dataset"] --> B["Split Features"]
    B --> C["Sensitive Features"]
    B --> D["Non-sensitive Features"]
    C --> E["Center Sensitive Features"]
    E --> F["Least Squares Regression"]
    D --> F
    F --> G["Compute Residuals"]
    G --> H["Alpha Blending"]
    H --> I["Transformed Features"]
    
    style A fill:#f9f9f9,stroke:#333
    style I fill:#f9f9f9,stroke:#333
```

1. **Split Features**: The dataset is split into sensitive and non-sensitive features
2. **Center Sensitive Features**: Sensitive features are centered by subtracting their means
3. **Least Squares Regression**: For each non-sensitive feature, calculate optimal weights that predict it from the sensitive features
4. **Compute Residuals**: Subtract the sensitive feature projections from the non-sensitive features
5. **Alpha Blending**: Apply the alpha parameter to control how much correlation is removed

Sources: [fairlearn/preprocessing/_correlation_remover.py:92-95](), [fairlearn/preprocessing/_correlation_remover.py:126-151]()

## Mathematical Background

The correlation removal process can be described mathematically. Assuming we have:

- Original dataset **X**
- Sensitive features **S**
- Non-sensitive features **Z**

The goal is to remove correlations between **S** and **Z**.

For each non-sensitive feature **z_j**, we compute optimal weights **w_j*** that minimize:

```
min_w || z_j - (S - 1_n × s̄ᵀ) w ||²
```

Where **s̄** is the mean of the sensitive features and **1_n** is an all-ones vector.

The transformed non-sensitive features **Z*** are computed as:

```
Z* = Z - (S - 1_n × s̄ᵀ) W*
```

The final transformation applies the alpha parameter for control:

```
X_transformed = α × X_filtered + (1-α) × X_original
```

Sources: [fairlearn/preprocessing/_correlation_remover.py:34-77]()

## Usage Examples

### Basic Usage with NumPy Arrays

```python
from fairlearn.preprocessing import CorrelationRemover
import numpy as np

# Example data with 3 features, first column is sensitive
X = np.array([
    [0, 1, 2],
    [1, 2, 3],
    [0, 1, 3],
    [1, 3, 4]
])

# Create and fit the transformer
transformer = CorrelationRemover(sensitive_feature_ids=[0])
transformer.fit(X)

# Transform the data
X_transformed = transformer.fit_transform(X)
```

### Usage with Pandas DataFrames

```python
from fairlearn.preprocessing import CorrelationRemover
import pandas as pd

# Example data with sensitive feature 'gender'
data = {
    'gender': [0, 1, 0, 1],
    'income': [50000, 60000, 45000, 70000],
    'education': [12, 16, 10, 17]
}
X = pd.DataFrame(data)

# Remove correlation with the 'gender' column
transformer = CorrelationRemover(sensitive_feature_ids=['gender'])
X_transformed = transformer.fit_transform(X)
```

### Controlling Correlation Removal with Alpha

```python
# Complete correlation removal (default)
remover_full = CorrelationRemover(sensitive_feature_ids=[0], alpha=1.0)

# Partial correlation removal (50%)
remover_partial = CorrelationRemover(sensitive_feature_ids=[0], alpha=0.5)

# No correlation removal
remover_none = CorrelationRemover(sensitive_feature_ids=[0], alpha=0.0)
```

Sources: [test/unit/preprocessing/linear_dep_remover/test_sklearn_compat.py:25-43](), [test/unit/preprocessing/linear_dep_remover/test_sklearn_compat.py:46-53](), [test/unit/preprocessing/linear_dep_remover/test_sklearn_compat.py:56-68]()

## API Details

### CorrelationRemover

```mermaid
classDiagram
    class CorrelationRemover {
        +sensitive_feature_ids: Iterable
        +alpha: float
        +fit(X, y=None)
        +transform(X)
        -_split_X(X)
        -_create_lookup(X)
        -_check_sensitive_features_in_X(X)
    }
    class BaseEstimator {
        +get_params()
        +set_params()
    }
    class TransformerMixin {
        +fit_transform(X, y=None)
    }
    BaseEstimator <|-- CorrelationRemover
    TransformerMixin <|-- CorrelationRemover
```

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `sensitive_feature_ids` | list | List of columns to filter out correlation with. Can be integers (for numpy arrays) or strings (for pandas DataFrames). |
| `alpha` | float | Parameter to control how much to filter. 1.0 (default) means filter out all correlation, 0.0 means don't apply any filtering. |

### Methods

| Method | Description |
|--------|-------------|
| `fit(X, y=None)` | Learns the projection required to make the dataset uncorrelated with sensitive columns. |
| `transform(X)` | Transforms X by applying the correlation remover. |
| `fit_transform(X, y=None)` | Convenience method that performs fit followed by transform. |

Sources: [fairlearn/preprocessing/_correlation_remover.py:87-90](), [fairlearn/preprocessing/_correlation_remover.py:110-135](), [fairlearn/preprocessing/_correlation_remover.py:137-153]()

## Implementation Details

### Data Format Support

The `CorrelationRemover` supports:

- NumPy arrays
- Pandas DataFrames
- Other DataFrame-like objects (Polars, PyArrow) through Narwhals library

The implementation determines the feature format using the Narwhals library, which allows for working with different types of dataframes in a consistent way.

Sources: [fairlearn/preprocessing/_correlation_remover.py:98-108](), [docs/user_guide/installation_and_version_guide/v0.13.0.rst:15]()

### Error Handling

The `CorrelationRemover` performs validation to ensure:

- The provided sensitive feature IDs exist in the input data
- The number of features is consistent between fit and transform calls

When errors are detected, descriptive error messages are provided to guide troubleshooting.

Sources: [fairlearn/preprocessing/_correlation_remover.py:155-171](), [test/unit/preprocessing/linear_dep_remover/test_sklearn_compat.py:86-129]()

## Limitations and Considerations

### Statistical Limitations

It's important to understand that removing linear correlation does not necessarily remove all statistical dependence between variables. `CorrelationRemover` only addresses linear relationships between features and may not capture complex non-linear relationships.

The implementation notes specify that this approach is most appropriate as a preprocessing step for (generalized) linear models, where linear relationships between features are most relevant.

### Performance Considerations

The correlation removal process involves solving a least squares regression problem for each non-sensitive feature. For datasets with a large number of features, this can be computationally intensive. The implementation uses NumPy's `lstsq` function which provides efficient computation.

Sources: [fairlearn/preprocessing/_correlation_remover.py:79-81](), [fairlearn/preprocessing/_correlation_remover.py:132]()

## Related Components

For more comprehensive fairness mitigation, consider combining `CorrelationRemover` with other techniques:

- [Reductions Approach](#3.2.1) - For in-processing mitigation
- [Postprocessing with ThresholdOptimizer](#3.2.2) - For post-processing approaches
- [Adversarial Approach](#3.2.3) - For more complex in-processing mitigation

Sources: [fairlearn/preprocessing/_correlation_remover.py:14-85]()

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/datasets/diabetes_hospital_data.rst](docs/user_guide/datasets/diabetes_hospital_data.rst)
- [docs/user_guide/datasets/index.rst](docs/user_guide/datasets/index.rst)
- [docs/user_guide/installation_and_version_guide/v0.5.0.rst](docs/user_guide/installation_and_version_guide/v0.5.0.rst)
- [docs/user_guide/installation_and_version_guide/v0.7.0.rst](docs/user_guide/installation_and_version_guide/v0.7.0.rst)
- [fairlearn/datasets/__init__.py](fairlearn/datasets/__init__.py)
- [fairlearn/datasets/_constants.py](fairlearn/datasets/_constants.py)
- [fairlearn/datasets/_fetch_acs_income.py](fairlearn/datasets/_fetch_acs_income.py)
- [fairlearn/datasets/_fetch_adult.py](fairlearn/datasets/_fetch_adult.py)
- [fairlearn/datasets/_fetch_bank_marketing.py](fairlearn/datasets/_fetch_bank_marketing.py)
- [fairlearn/datasets/_fetch_boston.py](fairlearn/datasets/_fetch_boston.py)
- [fairlearn/datasets/_fetch_credit_card.py](fairlearn/datasets/_fetch_credit_card.py)
- [fairlearn/datasets/_fetch_diabetes_hospital.py](fairlearn/datasets/_fetch_diabetes_hospital.py)
- [fairlearn/utils/_compatibility.py](fairlearn/utils/_compatibility.py)
- [test/unit/datasets/__init__.py](test/unit/datasets/__init__.py)
- [test/unit/datasets/test_datasets.py](test/unit/datasets/test_datasets.py)
- [test/unit/test_random_state.py](test/unit/test_random_state.py)

</details>



## Purpose and Scope

This document describes the datasets module in Fairlearn, which provides standardized access to common benchmark datasets used for fairness research and algorithmic fairness evaluation. The module offers datasets with known fairness concerns to help evaluate and compare different fairness metrics and mitigation techniques.

The datasets module serves as a foundation for testing fairness algorithms with real-world data that exhibits various demographic attributes and potential biases.

## Dataset Module Architecture

The dataset module provides a collection of functions to fetch datasets from public repositories. Each function downloads the dataset if necessary and returns it in a consistent format.

```mermaid
flowchart TD
    A["fairlearn.datasets"] --> B["fetch_adult()"]
    A --> C["fetch_bank_marketing()"]
    A --> D["fetch_boston()"]
    A --> E["fetch_acs_income()"]
    A --> F["fetch_credit_card()"]
    A --> G["fetch_diabetes_hospital()"]
    
    B & C & D & E & F & G --> H["sklearn.datasets.fetch_openml()"]
    
    H --> I["_DOWNLOAD_DIRECTORY_NAME<br/>~/.fairlearn-data"]
```

Sources: [fairlearn/datasets/__init__.py:1-23](), [fairlearn/datasets/_constants.py:1-6]()

## Common API Pattern

All dataset fetch functions follow a consistent API pattern inspired by scikit-learn's `fetch_openml`. This ensures a uniform interface for accessing different datasets.

```python
def fetch_dataset(*, cache=True, data_home=None, as_frame=True, return_X_y=False, **kwargs):
    # Download and process the dataset
    # Return sklearn.utils.Bunch object or (data, target) tuple
```

### Common Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cache` | bool | `True` | Whether to cache downloaded datasets |
| `data_home` | str | `~/.fairlearn-data` | Custom download and cache folder |
| `as_frame` | bool | `True` | Return data as pandas DataFrame/Series |
| `return_X_y` | bool | `False` | Return (X, y) tuple instead of a Bunch object |

### Return Value

By default, each function returns a scikit-learn `Bunch` object with these attributes:

- `data`: Feature values (DataFrame or ndarray)
- `target`: Target values (Series or ndarray)
- `feature_names`: List of feature names
- `DESCR`: Dataset description
- `categories`: Mapping of categorical features to values (if applicable)
- `frame`: DataFrame with data and target (if `as_frame=True`)

If `return_X_y=True`, functions return a tuple of `(data, target)`.

Sources: [fairlearn/datasets/_fetch_adult.py:12-111](), [fairlearn/datasets/_fetch_boston.py:14-141]()

## Available Datasets

### Dataset Overview

| Dataset | Samples | Features | Task | Key Sensitive Features | Main Citation |
|---------|---------|----------|------|------------------------|---------------|
| Adult | 48,842 | 14 | Binary Classification | Gender, Race, Age | Kohavi & Becker, 1996 |
| Bank Marketing | 45,211 | 16 | Binary Classification | Age, Marital Status | Moro et al., 2014 |
| Boston Housing | 506 | 13 | Regression | Race (B column) | Harrison & Rubinfeld, 1978 |
| ACS Income | 1,664,500 | 10 | Regression/Classification | Sex, Race | Ding et al., 2021 |
| Credit Card Default | 30,000 | 23 | Binary Classification | Various demographic attributes | Yeh & Lien, 2009 |
| Diabetes Hospital | 101,766 | 24 | Binary Classification | Race, Gender, Age, Insurance | Strack et al., 2014 |

### Adult Dataset

The UCI Adult dataset is used for predicting whether a person makes over $50,000 a year.

- **Function**: `fetch_adult()`
- **Samples**: 48,842
- **Features**: 14 (numeric, categorical)
- **Target**: Binary (>50K, <=50K)
- **Fairness concerns**: Contains sensitive attributes like gender, race, and age

```python
from fairlearn.datasets import fetch_adult
adult_data = fetch_adult()
```

Sources: [fairlearn/datasets/_fetch_adult.py:1-112]()

### Bank Marketing Dataset

The UCI Bank Marketing dataset predicts if a client will subscribe to a term deposit based on marketing campaign information.

- **Function**: `fetch_bank_marketing()`
- **Samples**: 45,211
- **Features**: 16 (numeric, categorical)
- **Target**: Binary ('yes', 'no')
- **Fairness concerns**: Contains demographic information like age and marital status

```python
from fairlearn.datasets import fetch_bank_marketing
bank_data = fetch_bank_marketing()
```

Sources: [fairlearn/datasets/_fetch_bank_marketing.py:1-105]()

### Boston Housing Dataset

The Boston Housing dataset predicts median house values with known fairness issues relating to race.

- **Function**: `fetch_boston()`
- **Samples**: 506
- **Features**: 13 (numeric)
- **Target**: Continuous (median value in $1000's)
- **Fairness concerns**: Contains a column `B` derived from the proportion of Black people in a neighborhood
- **Note**: By default, the function raises a `DataFairnessWarning` to alert users to the fairness issues

```python
from fairlearn.datasets import fetch_boston
# With warning about fairness issues
boston_data = fetch_boston()
# Suppress the warning
boston_data_no_warn = fetch_boston(warn=False)
```

Sources: [fairlearn/datasets/_fetch_boston.py:1-142]()

### ACS Income Dataset

The ACS Income dataset from American Community Survey data predicts income levels.

- **Function**: `fetch_acs_income()`
- **Samples**: 1,664,500
- **Features**: 10 (numeric, categorical)
- **Target**: Annual income (can be thresholded for binary classification)
- **Fairness concerns**: Contains demographic attributes including sex and race
- **Unique feature**: Can filter data by US states

```python
from fairlearn.datasets import fetch_acs_income
# All states
acs_data = fetch_acs_income()
# Only California and New York
acs_ca_ny = fetch_acs_income(states=["CA", "NY"])
```

Sources: [fairlearn/datasets/_fetch_acs_income.py:1-209]()

### Credit Card Default Dataset

The 'Default of Credit Card clients' dataset predicts credit card defaults.

- **Function**: `fetch_credit_card()`
- **Samples**: 30,000
- **Features**: 23 (real)
- **Target**: Binary (default: 1, non-default: 0)
- **Fairness concerns**: Contains attributes that could lead to biased lending decisions

```python
from fairlearn.datasets import fetch_credit_card
credit_data = fetch_credit_card()
```

Sources: [fairlearn/datasets/_fetch_credit_card.py:1-94]()

### Diabetes Hospital Dataset

The preprocessed Diabetes 130-Hospitals dataset predicts patient readmission within 30 days.

- **Function**: `fetch_diabetes_hospital()`
- **Samples**: 101,766
- **Features**: 24 (numeric, categorical, string)
- **Target**: Binary (readmitted within 30 days: True/False)
- **Fairness concerns**: Contains sensitive attributes like race, gender, age, and insurance status
- **Note**: Currently requires `as_frame=True` due to OpenML dataset issues

```python
from fairlearn.datasets import fetch_diabetes_hospital
diabetes_data = fetch_diabetes_hospital()
```

Sources: [fairlearn/datasets/_fetch_diabetes_hospital.py:1-110](), [test/unit/datasets/test_datasets.py:70-76]()

## Fairness Concerns in Datasets

The following diagram maps datasets to their sensitive attributes and potential fairness concerns:

```mermaid
graph TD
    A["Fairlearn Datasets"] --> B["Adult Dataset"]
    A --> C["Bank Marketing Dataset"]
    A --> D["Boston Housing Dataset"]
    A --> E["ACS Income Dataset"]
    A --> F["Credit Card Default Dataset"]
    A --> G["Diabetes Hospital Dataset"]
    
    B --> B1["Sensitive Attributes: Gender, Race, Age"]
    C --> C1["Demographic Information: Age, Marital Status"]
    D --> D1["Race-Related Features: B column (proportion of Black people)"]
    E --> E1["Demographic Information: Sex, Race, Age"]
    F --> F1["Potential Demographic Bias"]
    G --> G1["Sensitive Attributes: Race, Gender, Age, Insurance"]
    
    B1 & C1 & D1 & E1 & F1 & G1 --> H1["Demographic Parity Concerns"]
    B1 & E1 & G1 --> H2["Equalized Odds Concerns"]
    D1 --> H3["Historical Bias Concerns"]
    F1 & G1 --> H4["Group Fairness Concerns"]
```

Sources: [fairlearn/datasets/_fetch_boston.py:36-40](), [docs/user_guide/datasets/diabetes_hospital_data.rst:48-52]()

## Integration with Fairlearn Components

The datasets module is designed to work seamlessly with other Fairlearn components, particularly the metrics and mitigation algorithms.

```mermaid
flowchart TD
    A["fairlearn.datasets"] --> B["fetch_datasets()"]
    
    B --> C["Dataset"]
    
    C --> D["fairlearn.metrics.MetricFrame"]
    C --> E["fairlearn.reductions"]
    C --> F["fairlearn.postprocessing"]
    
    D --> D1["Fairness Assessment"]
    E --> E1["In-processing Mitigation"]
    F --> F1["Post-processing Mitigation"]
    
    D1 --> G["Identified Fairness Issues"]
    
    G --> E1
    G --> F1
    
    E1 & F1 --> H["Mitigated Model"]
    
    H --> D1
```

This diagram illustrates the typical workflow:
1. Fetch a dataset using the `fairlearn.datasets` module
2. Assess fairness using `MetricFrame` from `fairlearn.metrics`
3. If fairness issues are identified, apply mitigation techniques from `fairlearn.reductions` or `fairlearn.postprocessing`
4. Re-evaluate the mitigated model to verify improvements

Sources: [test/unit/test_random_state.py:13-66]()

## Implementation Details

The dataset functions in Fairlearn are implemented as thin wrappers around scikit-learn's `fetch_openml` function. Each function specifies a particular dataset ID on OpenML and handles any dataset-specific parameters or transformations.

For example, the `fetch_acs_income` function supports filtering by state codes [fairlearn/datasets/_fetch_acs_income.py:154-169](), while `fetch_boston` adds a warning about fairness issues [fairlearn/datasets/_fetch_boston.py:126-128]().

All datasets are downloaded to a common location defined by `_DOWNLOAD_DIRECTORY_NAME` in [fairlearn/datasets/_constants.py:5](), which defaults to `~/.fairlearn-data`.

Sources: [fairlearn/datasets/_constants.py:1-6](), [fairlearn/datasets/_fetch_adult.py:104-111]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.rst](README.rst)
- [docs/README.md](docs/README.md)
- [docs/_static/css/hide_links.css](docs/_static/css/hide_links.css)
- [docs/about/maintainers.rst](docs/about/maintainers.rst)
- [docs/conf.py](docs/conf.py)
- [docs/contributor_guide/contributing_documentation.rst](docs/contributor_guide/contributing_documentation.rst)
- [docs/contributor_guide/development_process.rst](docs/contributor_guide/development_process.rst)
- [docs/contributor_guide/release.rst](docs/contributor_guide/release.rst)
- [docs/templates/edit-example-link.html](docs/templates/edit-example-link.html)
- [docs/user_guide/installation_and_version_guide/installation_guide.rst](docs/user_guide/installation_and_version_guide/installation_guide.rst)
- [requirements-dev.txt](requirements-dev.txt)
- [scripts/_utils.py](scripts/_utils.py)
- [scripts/build_wheels.py](scripts/build_wheels.py)
- [scripts/generate_maintainers_table.py](scripts/generate_maintainers_table.py)
- [scripts/process_readme.py](scripts/process_readme.py)
- [scripts/set-variable-from-file.ps1](scripts/set-variable-from-file.ps1)
- [setup.py](setup.py)

</details>



This page provides comprehensive guidance for developers who want to contribute to the Fairlearn project. It covers the development environment setup, contribution workflow, documentation, testing, and continuous integration processes. For information about the documentation system specifically, see [Documentation System](#5.1). For details about CI/CD workflows, see [CI/CD Workflows](#5.2).

## Development Philosophy and Process

Fairlearn follows the GitHub flow model for development. All contributions are made through pull requests to the `main` branch. The project emphasizes code quality through automated testing, comprehensive documentation, and adherence to coding standards.

**Development Workflow**

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Fork"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Submit Pull Request"]
    F --> G["Automated Tests Run"]
    G --> H["Code Review"]
    H --> I["Address Feedback"]
    I --> J["Merge to main"]
```

Sources: [docs/contributor_guide/development_process.rst:6-32]()

## Setting Up the Development Environment

### Installation Instructions

To set up your development environment:

1. Fork the repository and clone it locally:
   ```bash
   git clone git@github.com:YourLogin/fairlearn.git
   cd fairlearn
   ```

2. (Optional but recommended) Create a virtual environment:
   ```bash
   conda create --name fairlearn python=3.12
   conda activate fairlearn
   ```

3. Install in editable mode:
   ```bash
   pip install -e .
   ```

4. Install development dependencies and run tests:
   ```bash
   python ./scripts/install_requirements.py --pinned False
   python -m pytest -s ./test/unit
   ```

Sources: [docs/contributor_guide/development_process.rst:34-92]()

### Dependency Management

Fairlearn uses two main requirements files:

1. `requirements.txt` - Core package dependencies consumed by `setup.py`
2. `requirements-dev.txt` - Development dependencies (testing, linting, documentation)

The helper script `scripts/install_requirements.py` can install both sets of dependencies.

```mermaid
flowchart TD
    A["requirements.txt"] --> B["setup.py"]
    B --> C["Fairlearn Package"]
    D["requirements-dev.txt"] --> E["Development Environment"]
    E --> F["Testing Tools"]
    E --> G["Documentation Tools"]
    E --> H["Linting Tools"]
```

Sources: [requirements-dev.txt:1-45](), [docs/contributor_guide/development_process.rst:93-113](), [setup.py:12-15]()

## Contributing Pull Requests

### Finding Issues to Work On

Look for issues labeled:
- "help wanted" - Issues needing external contributors
- "good first issue" - Suitable for first-time contributors
- "easy" - Requires moderate effort and experience

### Contributing Process

```mermaid
flowchart TD
    A["Find Issue"] --> B["Fork Repository"]
    B --> C["Clone Fork"]
    C --> D["Set Up Environment"]
    D --> E["Add upstream remote"]
    E --> F["Create Branch"]
    F --> G["Implement Solution"]
    G --> H["Write Tests"]
    H --> I["Update Documentation"]
    I --> J["Run Tests Locally"]
    J --> K["Push Changes"]
    K --> L["Open Pull Request"]
```

1. Add the upstream remote to keep your fork in sync:
   ```bash
   git remote add upstream git@github.com:fairlearn/fairlearn.git
   ```

2. (Optional) Install pre-commit hooks to ensure code quality:
   ```bash
   pip install pre-commit
   pre-commit install
   ```

3. Create a branch, implement your changes, and submit a pull request.

4. Fill out the pull request template with all required information.

Sources: [docs/contributor_guide/development_process.rst:114-207]()

## Testing

### Running Tests Locally

Tests should be added for all new code paths or features in the `test` directory. To run tests locally:

```bash
python -m pytest test/unit
```

### Understanding CI Test Failures

Pull requests trigger automated tests through:
- Azure DevOps
- GitHub Actions
- CircleCI

To investigate failures, check the logs in the "Checks" tab of your pull request. To run the same tests locally, find the corresponding pipeline definition in the `devops` directory.

Sources: [docs/contributor_guide/development_process.rst:209-225]()

## Documentation Conventions

Documentation should follow these guidelines:

1. Docstrings should follow the [numpydoc format](https://numpydoc.readthedocs.io/en/latest/format.html)
2. Code changes should include updates to relevant documentation
3. Changes to APIs should be documented in the version guide

```mermaid
flowchart TD
    A["Documentation"] --> B["Code Docstrings"]
    A --> C["User Guides"]
    A --> D["API Reference"]
    A --> E["Example Notebooks"]
    
    B --> B1["numpydoc Format"]
    
    C --> C1["Installation"]
    C --> C2["User Guide"]
    C --> C3["Contributor Guide"]
    
    D --> D1["Auto-generated from Docstrings"]
    
    E --> E1["Tutorials"]
    E --> E2["How-to Examples"]
```

Sources: [docs/contributor_guide/contributing_documentation.rst:1-121](), [docs/contributor_guide/development_process.rst:18-32]()

## Building and Testing Documentation

To build the documentation website locally:

```bash
python -m sphinx -v -b html -n -j auto docs docs/_build/html
```

Or use the shortcut:

```bash
make doc
```

You can then view the generated HTML files in your browser:

```bash
# Replace 'start' with 'open' for MacOS or 'xdg-open' for Linux
start docs/_build/html/index.html
```

Sources: [docs/contributor_guide/contributing_documentation.rst:32-89]()

## Release Process

The release process involves these key steps:

```mermaid
flowchart TD
    A["Update Maintainers List"] --> B["Update Version Notes"]
    B --> C["Create Release Branch"]
    C --> D["Update Version in __init__.py"]
    D --> E["Run Release Wheel Workflow"]
    E --> F["Place Annotated Tag"]
    F --> G["Push Tag to GitHub"]
    G --> H["Draft GitHub Release"]
    H --> I["Update Version on main Branch"]
```

1. Ensure maintainers list is current by running:
   ```bash
   python scripts/generate_maintainers_table.py
   ```

2. Check and update version guide documentation

3. For non-patch releases, create a release branch:
   ```bash
   git checkout -b release/v<x.y>.X
   git push -u origin release/v<x.y>.X
   ```

4. Update version in `__init__.py` to `x.y.z`

5. Run the Release Wheel workflow on GitHub

6. Tag the release:
   ```bash
   git tag -a v<x.y.z> -m "v<x.y.z> release"
   git push origin v<x.y.z>
   ```

7. Draft a new release on GitHub

8. Update version on `main` branch to prepare for next development cycle

Sources: [docs/contributor_guide/release.rst:1-86]()

## Project Maintainers

The Fairlearn project is maintained by a dedicated team of contributors. The current maintainers are:

- Adrin Jalali
- Hilde Weerts
- Michael Madaio
- Miro Dudik
- Richard Edgar
- Roman Lutz
- Allie Saizan
- Tamara Atanasoska
- Tahar Allouche

You can find the most up-to-date list of maintainers in the [scripts/generate_maintainers_table.py:13-23]() file or by viewing the [maintainers page](https://fairlearn.org/main/about/index.html).

Sources: [scripts/generate_maintainers_table.py:13-23](), [docs/about/maintainers.rst:1-45]()

## Important Files and Directories

| File/Directory | Purpose |
|----------------|---------|
| `requirements.txt` | Core package dependencies |
| `requirements-dev.txt` | Development dependencies |
| `setup.py` | Package installation configuration |
| `docs/` | Documentation source files |
| `devops/` | CI pipeline definitions |
| `test/` | Test suite |
| `scripts/` | Utility scripts for development |
| `.github/workflows/` | GitHub Actions configuration |

Sources: [.gitignore:1-131](), [setup.py:1-43](), [requirements-dev.txt:1-45]()

## Getting Help

If you encounter issues during development:

- Submit questions on [Stack Overflow with tag "fairlearn"](https://stackoverflow.com/questions/tagged/fairlearn)
- Join the [Discord community](https://discord.gg/R22yCfgsRn) and use the `#development` channel
- For documentation build issues, mention `@fairlearn/fairlearn-maintainers` in your pull request

Sources: [README.rst:111-121](), [docs/contributor_guide/contributing_documentation.rst:91-96]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/versions.json](docs/_static/versions.json)
- [docs/conf.py](docs/conf.py)
- [docs/contributor_guide/contributing_documentation.rst](docs/contributor_guide/contributing_documentation.rst)
- [docs/contributor_guide/development_process.rst](docs/contributor_guide/development_process.rst)
- [docs/contributor_guide/release.rst](docs/contributor_guide/release.rst)
- [docs/static_landing_page/css/landing_page_style.css](docs/static_landing_page/css/landing_page_style.css)
- [docs/static_landing_page/images/Nav_LightMode_Default.svg](docs/static_landing_page/images/Nav_LightMode_Default.svg)
- [docs/static_landing_page/images/Nav_LightMode_Hover.svg](docs/static_landing_page/images/Nav_LightMode_Hover.svg)
- [docs/static_landing_page/index.html](docs/static_landing_page/index.html)
- [docs/static_landing_page/js/landing_page.js](docs/static_landing_page/js/landing_page.js)
- [docs/user_guide/installation_and_version_guide/installation_guide.rst](docs/user_guide/installation_and_version_guide/installation_guide.rst)
- [requirements-dev.txt](requirements-dev.txt)

</details>



This page describes the structure, tools, and processes used to build and maintain the Fairlearn documentation. The documentation system encompasses both user-facing documentation (like user guides and API references) and the mechanisms for building and deploying this content to make it accessible to users. For information on the CI/CD workflows that build and deploy the documentation, see [CI/CD Workflows](#5.2).

## Overview

Fairlearn uses a comprehensive documentation system built on Sphinx to provide users with information about the library, its features, and how to use them. The documentation includes user guides, API references, example notebooks, and a static landing page.

```mermaid
flowchart TD
    A["Fairlearn Documentation System"] --> B["Content"]
    A --> C["Build Tools"]
    A --> D["Deployment"]
    
    B --> B1["User Guide (.rst)"]
    B --> B2["API Reference (Docstrings)"]
    B --> B3["Example Notebooks (.py)"]
    B --> B4["Static Landing Page (.html)"]
    
    C --> C1["Sphinx"]
    C --> C2["sphinx-gallery"]
    C --> C3["Other Extensions"]
    
    D --> D1["CircleCI (build-doc)"]
    D --> D2["Version Management"]
    D --> D3["fairlearn.org"]
    
    C1 --> C1a["conf.py Configuration"]
    C2 --> C2b["Example Generation"]
    
    D2 --> D2a["versions.json"]
    D2 --> D2b["Version Switcher"]
```

Sources: [docs/conf.py:1-376](), [docs/contributor_guide/contributing_documentation.rst:1-121]()

## Documentation Structure

The documentation is primarily organized in the `docs` directory with the following structure:

```mermaid
flowchart TD
    A["docs/"] --> B["api_reference/"]
    A --> C["auto_examples/"]
    A --> D["contributor_guide/"]
    A --> E["user_guide/"]
    A --> F["static_landing_page/"]
    A --> G["_static/"]
    A --> H["conf.py"]
    
    B --> B1["Contains .rst files for API documentation"]
    C --> C1["Auto-generated from example notebooks"]
    D --> D1["Contributing guidelines"]
    E --> E1["Usage information and concepts"]
    F --> F1["Main landing page (index.html)"]
    G --> G1["Static assets (CSS, images, etc.)"]
    H --> H1["Sphinx configuration"]
    
    F1 --> F1a["HTML/CSS/JS files"]
    F1 --> F1b["Version-aware links"]
    
    G1 --> G1a["versions.json"]
```

The documentation consists of:

1. **User Guide**: Conceptual explanations and usage instructions in `.rst` files
2. **API Reference**: Generated from docstrings in the source code
3. **Example Notebooks**: Jupyter notebooks converted to HTML pages by sphinx-gallery
4. **Static Landing Page**: Custom HTML landing page with links to versioned documentation
5. **Contributor Guide**: Instructions for contributing to Fairlearn

Sources: [docs/contributor_guide/contributing_documentation.rst:13-30]()

## Documentation Technology Stack

Fairlearn's documentation uses several technologies to build and present content:

| Component | Technology | Purpose |
|-----------|------------|---------|
| Markup Language | reStructuredText (ReST) | Main format for documentation files |
| Generator | Sphinx | Processes ReST files into HTML |
| API Docs | Numpydoc | Extracts and formats docstrings |
| Code Examples | sphinx-gallery | Converts examples to interactive documentation |
| Theme | pydata-sphinx-theme | Styling and layout for docs |
| Interactive Examples | JupyterLite | In-browser notebook experience |
| Diagrams | Matplotlib | Visualization support |
| Math Rendering | MathJax | Renders mathematical expressions |
| Versioning | Custom JavaScript | Version switcher in UI |

The complete list of extensions is defined in the `extensions` list in the Sphinx configuration file.

Sources: [docs/conf.py:55-71](), [requirements-dev.txt:28-44]()

## Building Documentation Locally

To build the documentation locally, follow these steps:

1. Install the development requirements:

```bash
pip install -e .
python ./scripts/install_requirements.py
```

2. You may need to install pandoc separately: [https://pandoc.org/installing.html](https://pandoc.org/installing.html)

3. Build the documentation:

```bash
python -m sphinx -v -b html -n -j auto docs docs/_build/html
```

Or use the shortcut:

```bash
make doc
```

4. View the built documentation:

```bash
# Replace 'start' with 'open' for MacOS or 'xdg-open' for Linux
start docs/_build/html/index.html
```

This process generates HTML files that can be viewed in any web browser.

Sources: [docs/contributor_guide/contributing_documentation.rst:32-89]()

## Documentation Content Types and Their Sources

```mermaid
flowchart LR
    A["Documentation Sources"] --> B["Static Content (.rst files)"]
    A --> C["Code Documentation"]
    A --> D["Example Notebooks"]
    A --> E["Static Landing Page"]
    
    B --> B1["User Guide"]
    B --> B2["Contributor Guide"]
    B --> B3["FAQ"]
    
    C --> C1["Docstrings (NumPy format)"]
    C --> C2["API Reference Pages"]
    
    D --> D1[".py files with docstrings"]
    D --> D2["sphinx-gallery"]
    D2 --> D3["HTML + Interactive Notebooks"]
    
    E --> E1["HTML/CSS/JS"]
    E --> E2["Version-aware Links"]
    
    C1 --> C2
```

The documentation content comes from several sources:

1. **Static Content**: Manually written `.rst` files in the `docs` directory
2. **API Reference**: Generated from docstrings in the source code following the NumPy docstring format
3. **Example Notebooks**: Python files with docstrings that sphinx-gallery converts to both HTML and interactive notebooks
4. **Static Landing Page**: Custom HTML, CSS, and JavaScript files in the `docs/static_landing_page` directory

Sources: [docs/contributor_guide/contributing_documentation.rst:13-30](), [docs/conf.py:349-366]()

## Sphinx Configuration and Extensions

The documentation system is configured in the `docs/conf.py` file, which sets up:

1. **Project Information**: Name, copyright, version
2. **Extensions**: Added functionality for documentation generation
3. **Theme Configuration**: Layout, navigation, and appearance settings
4. **Intersphinx Mapping**: Links to external documentation
5. **Custom Functions**: For linking to source code and notebook modifications

Notable extensions include:

- `sphinx.ext.autodoc` and `sphinx.ext.autosummary`: Automatically generate API documentation
- `sphinx_gallery`: Generate documentation from example scripts
- `numpydoc`: Process NumPy-style docstrings
- `jupyterlite_sphinx`: Create interactive notebooks
- `sphinx_issues`: GitHub issue linking

Sources: [docs/conf.py:36-71](), [docs/conf.py:84-171]()

## Theme and Appearance

Fairlearn uses the `pydata_sphinx_theme` with custom configuration:

```mermaid
flowchart TD
    A["Theme Configuration"] --> B["Logo and Branding"]
    A --> C["Navigation Elements"]
    A --> D["External Links"]
    A --> E["Version Switcher"]
    
    B --> B1["Light/Dark Mode Logos"]
    B --> B2["Favicon"]
    
    C --> C1["Navbar Structure"]
    C --> C2["Sidebar Components"]
    
    D --> D1["GitHub"]
    D --> D2["LinkedIn"]
    D --> D3["StackOverflow"]
    D --> D4["Discord"]
    
    E --> E1["versions.json"]
    E --> E2["Version Matching Logic"]
```

The theme is configured with:

1. **Responsive Design**: Adapts to different screen sizes
2. **Version Switcher**: Allows users to switch between documentation versions
3. **Light/Dark Mode**: Supports both light and dark color schemes
4. **Social Links**: Direct links to community resources
5. **Custom CSS**: Additional styling in `_static/css/custom.css`

Sources: [docs/conf.py:119-171](), [docs/static_landing_page/css/landing_page_style.css:1-579]()

## Documentation Versioning

Fairlearn maintains documentation for multiple versions of the library. This is implemented through:

1. **Version JSON Configuration**: `_static/versions.json` containing version information
2. **Version Switcher UI**: Part of the theme configuration
3. **Landing Page Version Links**: JavaScript in the static landing page updates links to point to the correct version

```mermaid
flowchart TD
    A["Version Management"] --> B["versions.json"]
    A --> C["Theme Configuration"]
    A --> D["Landing Page JS"]
    
    B --> B1["Version List"]
    B --> B2["URLs for Each Version"]
    
    C --> C1["Version Switcher Config"]
    C --> C2["Version Matching"]
    
    D --> D1["setLinks() Function"]
    D --> D2["Dynamic URL Generation"]
    
    B1 --> E["Release Process"]
    D1 --> E
    
    E --> E1["Update versions.json"]
    E --> E2["Update landing_page.js"]
```

The versioning system handles:

1. **Stable Version**: The current stable release
2. **Development Version**: The latest development code
3. **Previous Versions**: Access to documentation for older releases
4. **Version Display**: Clear indication of which version is being viewed

When a new version is released, both `versions.json` and `landing_page.js` need to be updated.

Sources: [docs/_static/versions.json:1-38](), [docs/static_landing_page/js/landing_page.js:176-203](), [docs/contributor_guide/release.rst:72-79]()

## Static Landing Page

The static landing page serves as the main entry point for the Fairlearn documentation at fairlearn.org. It's separate from the Sphinx-generated content and contains:

1. **Navigation**: Links to different documentation sections
2. **Introduction**: Overview of Fairlearn
3. **Installation**: Quick installation instructions
4. **Resources**: Links to guides and references
5. **Community**: Ways to connect with the Fairlearn community

The landing page uses JavaScript to dynamically update links to point to the latest stable version of the documentation.

Sources: [docs/static_landing_page/index.html:1-319](), [docs/static_landing_page/js/landing_page.js:176-203]()

## Documentation Build and Deployment Process

```mermaid
flowchart TD
    A["Documentation Changes"] --> B["Local Development"]
    A --> C["Pull Request"]
    
    B --> B1["Build Locally"]
    B --> B2["Preview in Browser"]
    
    C --> D["CI Build"]
    
    D --> D1["CircleCI build-doc Job"]
    D --> D2["CircleCI build-doctest Job"]
    
    D1 --> E["Merge to main"]
    D2 --> E
    
    E --> F["CircleCI deploy-doc Job"]
    
    F --> F1["Deploy to fairlearn.org"]
    
    F1 --> G1["Main Branch → main/"]
    F1 --> G2["Release Branch → vX.Y/"]
```

Documentation is built and deployed through:

1. **Local Development**: Developers build and test documentation locally
2. **CI Builds**: Every pull request triggers documentation builds in CircleCI
3. **Deployment**: When changes are merged to main, documentation is automatically deployed
4. **Release Process**: Special process for versioned documentation during releases

Sources: [docs/contributor_guide/development_process.rst:13-25](), [docs/contributor_guide/release.rst:1-85]()

## Contributing to Documentation

Contributors can improve the documentation by:

1. **Updating Existing Content**: Editing `.rst` files or docstrings
2. **Adding New Content**: Creating new guides or examples
3. **Improving API Documentation**: Enhancing docstrings in the source code
4. **Fixing Issues**: Addressing documentation bugs or unclear content

When contributing:

1. Follow the NumPy docstring format for code documentation
2. Build and test documentation locally before submitting
3. Add entries to the version guide for significant changes
4. For citations, use the sphinxcontrib-bibtex extension with the `refs.bib` file

Sources: [docs/contributor_guide/contributing_documentation.rst:32-117](), [docs/contributor_guide/development_process.rst:19-31]()

## Citations and References

The documentation system supports academic citations using `sphinxcontrib-bibtex`. Citations are:

1. Sourced from the `docs/refs.bib` BibTeX file
2. Added to content using the `:footcite:` role
3. Listed at the end of a document using the `.. footbibliography::` directive

This feature is only available in versions after 0.7.

Sources: [docs/conf.py:370-375](), [docs/contributor_guide/contributing_documentation.rst:98-120]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/push_doc.sh](.circleci/push_doc.sh)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release-wheel.yml](.github/workflows/release-wheel.yml)
- [.github/workflows/test-all-deps.yml](.github/workflows/test-all-deps.yml)
- [.github/workflows/test-minimal-deps.yml](.github/workflows/test-minimal-deps.yml)
- [.github/workflows/test-other-ml.yml](.github/workflows/test-other-ml.yml)
- [docs/README.md](docs/README.md)
- [scripts/_utils.py](scripts/_utils.py)
- [scripts/build_wheels.py](scripts/build_wheels.py)
- [scripts/process_readme.py](scripts/process_readme.py)
- [scripts/set-variable-from-file.ps1](scripts/set-variable-from-file.ps1)

</details>



This page documents the continuous integration and continuous deployment (CI/CD) workflows used in the Fairlearn repository. It describes the automated processes that build, test, validate, and deploy the Fairlearn library code and documentation.

## Overview of CI/CD Systems

Fairlearn uses two primary CI/CD systems:
1. **GitHub Actions** - For code testing, linting, and package releases
2. **CircleCI** - For documentation building and deployment

These systems work together to ensure code quality, maintain compatibility across environments, and provide up-to-date documentation.

```mermaid
flowchart TD
    subgraph "CI/CD Systems"
        GH["GitHub Actions"]
        CC["CircleCI"]
    end
    
    subgraph "GitHub Actions Workflows"
        BT["build-test.yml"]
        NT["nightly.yml"]
        RW["release-wheel.yml"]
    end
    
    subgraph "CircleCI Jobs"
        BD["build-doc"]
        BDT["build-doctest"]
        DD["deploy-doc"]
    end
    
    GH --> BT
    GH --> NT
    GH --> RW
    
    CC --> BD
    CC --> BDT
    CC --> DD
    
    BD --> DD
    
    BT --> RW
```

Sources: [.github/workflows/build-test.yml](), [.github/workflows/nightly.yml](), [.github/workflows/release-wheel.yml](), [.circleci/config.yml]()

## GitHub Actions Workflows

GitHub Actions handles the core testing and release processes for Fairlearn.

### Build and Test Workflow

The `build-test.yml` workflow is triggered on:
- Push to the main branch
- Pull requests to main or release branches
- Manual dispatch

```mermaid
flowchart TD
    subgraph "build-test.yml"
        direction LR
        TR["Trigger"]
        
        subgraph "Jobs"
            AD["all-deps"]
            MD["minimal-deps"]
            OM["other-ml"]
            LT["linting"]
        end
        
        subgraph "Reusable Workflows"
            TAD["test-all-deps.yml"]
            TMD["test-minimal-deps.yml"]
            TOM["test-other-ml.yml"]
            LW["linting.yml"]
        end
        
        TR --> AD & MD & OM & LT
        
        AD --> TAD
        MD --> TMD
        OM --> TOM
        LT --> LW
    end
    
    subgraph "Matrix Testing"
        OS["OS: Ubuntu, Windows, macOS"]
        PY["Python: 3.9, 3.10, 3.11, 3.12"]
        ML["ML Packages: lightgbm, xgboost, tensorflow, pytorch"]
    end
    
    TAD --> OS
    TAD --> PY
    TMD --> OS
    TMD --> PY
    TOM --> ML
```

Sources: [.github/workflows/build-test.yml](), [.github/workflows/test-all-deps.yml](), [.github/workflows/test-minimal-deps.yml](), [.github/workflows/test-other-ml.yml]()

### Nightly Testing Workflow

The `nightly.yml` workflow runs daily to test against the latest dependencies:

```mermaid
flowchart TD
    subgraph "nightly.yml"
        direction LR
        TR["Trigger: Daily at 8:00 UTC"]
        
        subgraph "Jobs"
            AD["all-deps"]
            MD["minimal-deps"]
            OM["other-ml"]
            LT["linting"]
        end
        
        TR --> AD & MD & OM & LT
    end
    
    subgraph "Matrix Configuration"
        OS["OS: Ubuntu, Windows, macOS"]
        PY["Python: 3.9-3.13"]
        RP["Requirements: Pinned & Unpinned"]
        ML["ML Packages: lightgbm, xgboost, tensorflow, pytorch"]
    end
    
    AD --> OS & PY & RP
    MD --> OS & PY
    OM --> ML
```

Sources: [.github/workflows/nightly.yml]()

### Release Workflow

The `release-wheel.yml` workflow is responsible for building, testing, and publishing releases to PyPI:

```mermaid
flowchart TD
    TR["Trigger: Manual workflow_dispatch"]
    
    subgraph "release-wheel.yml Jobs"
        BW["build-wheel"]
        TW["test-wheel"]
        RW["release-wheel"]
    end
    
    subgraph "build-wheel Stages"
        CW["Checkout Code"]
        SP["Setup Python 3.10"]
        IP["Install Dependencies"]
        BS["Build Wheel (build_wheels.py)"]
        UA["Upload Artifact"]
    end
    
    subgraph "test-wheel Matrix"
        OS["OS: Ubuntu, Windows, macOS"]
        PY["Python: 3.9-3.12"]
        IT["Install from wheel"]
        RT["Run tests"]
    end
    
    subgraph "release-wheel Steps"
        DA["Download Artifacts"]
        PP["Publish to PyPI"]
    end
    
    TR --> BW
    BW --> TW
    TW --> RW
    
    BW --> CW --> SP --> IP --> BS --> UA
    
    TW --> OS & PY --> IT --> RT
    
    RW --> DA --> PP
```

Sources: [.github/workflows/release-wheel.yml](), [scripts/build_wheels.py]()

## CircleCI Documentation Workflow

CircleCI is used specifically for documentation-related tasks, as it allows viewing artifacts from fork PRs, which is crucial for documentation review.

```mermaid
flowchart TD
    subgraph "CircleCI Config"
        direction LR
        JOB1["build-doc"]
        JOB2["build-doctest"]
        JOB3["deploy-doc"]
        
        JOB1 --> JOB3
    end
    
    subgraph "build-doc Steps"
        CO1["Checkout Code"]
        RC1["Restore Cache"]
        ID1["Install Dependencies"]
        BD["Build Documentation (make doc)"]
        CP["Copy Static Pages"]
        SA["Store Artifacts"]
        PW["Persist Workspace"]
    end
    
    subgraph "build-doctest Steps"
        CO2["Checkout Code"]
        RC2["Restore Cache"]
        ID2["Install Dependencies"]
        DT["Run Doctests (sphinx -b doctest)"]
    end
    
    subgraph "deploy-doc Steps"
        CO3["Checkout Code"]
        AK["Add SSH Keys"]
        AW["Attach Workspace"]
        PD["Push to fairlearn.github.io (push_doc.sh)"]
    end
    
    JOB1 --> CO1 --> RC1 --> ID1 --> BD --> CP --> SA --> PW
    JOB2 --> CO2 --> RC2 --> ID2 --> DT
    JOB3 --> CO3 --> AK --> AW --> PD
```

Sources: [.circleci/config.yml](), [.circleci/push_doc.sh]()

## Documentation Deployment Process

The documentation deployment process has special handling to maintain different versions:

```mermaid
flowchart TD
    subgraph "push_doc.sh Logic"
        CO["Clone fairlearn.github.io"]
        CB["Determine Target Directory"]
        CP["Copy Generated HTML"]
        
        subgraph "Branch Handling"
            MB["main branch → main/ directory"]
            RB["release branches → vX.Y/ directories"]
        end
        
        subgraph "Main Branch Extra Steps"
            UL["Update Landing Page"]
            UC["Update CNAME"]
            UP["Update Static Assets"]
        end
        
        CO --> CB
        CB --> MB & RB
        MB & RB --> CP
        MB --> UL --> UC --> UP
    end
```

Sources: [.circleci/push_doc.sh]()

## Supporting Build Scripts

Several specialized Python scripts support the CI/CD workflows:

| Script | Purpose |
|--------|---------|
| `scripts/build_wheels.py` | Builds distribution packages for PyPI release |
| `scripts/process_readme.py` | Processes README.rst for PyPI compatibility |
| `scripts/_utils.py` | Provides utility functions for build scripts |

Sources: [scripts/build_wheels.py](), [scripts/process_readme.py](), [scripts/_utils.py]()

## Code Coverage Tracking

Both GitHub Actions and CircleCI workflows include steps to report code coverage:

```mermaid
flowchart LR
    subgraph "Test Workflows"
        TAD["test-all-deps.yml"]
        TMD["test-minimal-deps.yml"]
        TOM["test-other-ml.yml"]
    end
    
    subgraph "Coverage Process"
        RT["Run Tests with Coverage"]
        GX["Generate XML Report"]
        UC["Upload to Codecov"]
        
        subgraph "Conditions"
            CP["Python Version == CodeCovPython"]
            CA["Commit Age < 48 hours"]
        end
    end
    
    TAD & TMD & TOM --> RT --> GX
    GX --> CP & CA --> UC
```

Sources: [.github/workflows/test-all-deps.yml:52-60](), [.github/workflows/test-minimal-deps.yml:42-51](), [.github/workflows/test-other-ml.yml:60-69]()

## Workflow Matrix Configuration

The test workflows run against a matrix of configurations to ensure broad compatibility:

| Workflow | Operating Systems | Python Versions | ML Packages | Requirements |
|----------|-------------------|-----------------|-------------|--------------|
| build-test | Ubuntu, Windows, macOS | 3.9, 3.10, 3.11, 3.12 | lightgbm, xgboost, tensorflow, pytorch | unpinned |
| nightly | Ubuntu, Windows, macOS | 3.9, 3.10, 3.11, 3.12, 3.13 | lightgbm, xgboost, tensorflow, pytorch | pinned & unpinned |
| release-wheel | Ubuntu, Windows, macOS | 3.9, 3.10, 3.11, 3.12 | N/A | N/A |

Sources: [.github/workflows/build-test.yml:21-27](), [.github/workflows/nightly.yml:9-33](), [.github/workflows/release-wheel.yml:39-45]()