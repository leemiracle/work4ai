<!-- source: DeepWiki mcp.deepwiki.com · repo fairlearn/fairlearn · page 3 Core Components · fetched 2026-11-28 -->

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

