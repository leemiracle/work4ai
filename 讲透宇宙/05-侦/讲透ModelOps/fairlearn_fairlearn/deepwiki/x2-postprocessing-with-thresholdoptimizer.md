<!-- source: DeepWiki mcp.deepwiki.com · repo fairlearn/fairlearn · extra page Postprocessing with ThresholdOptimizer · fetched 2026-11-28 -->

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

