<!-- source: DeepWiki mcp.deepwiki.com · repo fairlearn/fairlearn · page 1 Overview · fetched 2026-11-28 -->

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

