<!-- source: DeepWiki mcp.deepwiki.com · repo fairlearn/fairlearn · extra page Reductions Approach · fetched 2026-11-28 -->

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

