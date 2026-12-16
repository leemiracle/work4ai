<!-- source: DeepWiki mcp.deepwiki.com · repo scikit-learn/scikit-learn · page 4 Machine Learning Algorithms · fetched 2026-11-19 -->

# Machine Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sklearn/ensemble/_bagging.py](sklearn/ensemble/_bagging.py)
- [sklearn/ensemble/_forest.py](sklearn/ensemble/_forest.py)
- [sklearn/ensemble/_gb.py](sklearn/ensemble/_gb.py)
- [sklearn/ensemble/_iforest.py](sklearn/ensemble/_iforest.py)
- [sklearn/ensemble/_weight_boosting.py](sklearn/ensemble/_weight_boosting.py)
- [sklearn/ensemble/tests/test_bagging.py](sklearn/ensemble/tests/test_bagging.py)
- [sklearn/ensemble/tests/test_base.py](sklearn/ensemble/tests/test_base.py)
- [sklearn/ensemble/tests/test_forest.py](sklearn/ensemble/tests/test_forest.py)
- [sklearn/ensemble/tests/test_gradient_boosting.py](sklearn/ensemble/tests/test_gradient_boosting.py)
- [sklearn/ensemble/tests/test_iforest.py](sklearn/ensemble/tests/test_iforest.py)
- [sklearn/ensemble/tests/test_weight_boosting.py](sklearn/ensemble/tests/test_weight_boosting.py)
- [sklearn/linear_model/_base.py](sklearn/linear_model/_base.py)
- [sklearn/linear_model/_cd_fast.pyx](sklearn/linear_model/_cd_fast.pyx)
- [sklearn/linear_model/_coordinate_descent.py](sklearn/linear_model/_coordinate_descent.py)
- [sklearn/linear_model/_ridge.py](sklearn/linear_model/_ridge.py)
- [sklearn/linear_model/tests/test_base.py](sklearn/linear_model/tests/test_base.py)
- [sklearn/linear_model/tests/test_coordinate_descent.py](sklearn/linear_model/tests/test_coordinate_descent.py)
- [sklearn/linear_model/tests/test_huber.py](sklearn/linear_model/tests/test_huber.py)
- [sklearn/linear_model/tests/test_perceptron.py](sklearn/linear_model/tests/test_perceptron.py)
- [sklearn/linear_model/tests/test_ridge.py](sklearn/linear_model/tests/test_ridge.py)
- [sklearn/linear_model/tests/test_sparse_coordinate_descent.py](sklearn/linear_model/tests/test_sparse_coordinate_descent.py)

</details>



This page provides an overview of the major machine learning algorithm families implemented in scikit-learn, focusing on their implementation architectures and key classes. Scikit-learn organizes algorithms into module-based families, each with specialized implementations optimized for different problem types and data characteristics.

## Algorithm Taxonomy and Organization

Scikit-learn's algorithms are organized into modules by algorithm family. The following diagram shows the primary families covered in this section and their locations in the codebase:

**Machine Learning Algorithm Families in Scikit-learn**

```mermaid
graph TD
    [Algorithms] --> [LinearModels]
    [Algorithms] --> [Ensemble]
    [Algorithms] --> [Tree]
    [Algorithms] --> [CrossDecomp]
    
    [LinearModels] --> [Ridge]
    [LinearModels] --> [Lasso]
    [LinearModels] --> [ElasticNet]
    [LinearModels] --> [SGD]
    
    [Tree] --> [DecisionTreeClassifier]
    [Tree] --> [DecisionTreeRegressor]
    [Tree] --> [ExtraTreeClassifier]
    
    [Ensemble] --> [RandomForestClassifier]
    [Ensemble] --> [GradientBoostingClassifier]
    [Ensemble] --> [HistGradientBoostingClassifier]
    [Ensemble] --> [AdaBoostClassifier]
    [Ensemble] --> [IsolationForest]
    
    [CrossDecomp] --> [PLSRegression]
    [CrossDecomp] --> [CCA]
```

Sources: [sklearn/linear_model/_coordinate_descent.py:727-878](), [sklearn/ensemble/_forest.py:84-90](), [sklearn/ensemble/_gb.py:8-17](), [sklearn/ensemble/_weight_boosting.py:53-56](), [sklearn/ensemble/_iforest.py:26-26]()

## Core Algorithm Families

Scikit-learn implements a comprehensive set of machine learning algorithms. Detailed documentation for each family is available in the respective child pages.

### Linear Models
Linear models include regression and classification algorithms where the prediction is a linear combination of the features. Key implementations include `Ridge`, `Lasso`, and `ElasticNet`, which utilize coordinate descent or various matrix solvers.
For details, see [Linear Models](#4.1).

Sources: [sklearn/linear_model/_coordinate_descent.py:727-750](), [sklearn/linear_model/_ridge.py:996-1020]()

### Tree-Based Models and Ensembles
This family includes single decision trees (`DecisionTreeClassifier`) and ensemble methods that combine multiple trees to improve robustness and accuracy. Key classes include `RandomForestClassifier`, `ExtraTreesClassifier`, and `AdaBoostClassifier`.
For details, see [Tree-Based Models and Ensembles](#4.2).

Sources: [sklearn/ensemble/_forest.py:182-220](), [sklearn/ensemble/_weight_boosting.py:59-90]()

### Histogram-based Gradient Boosting
A modern, high-performance implementation of gradient boosting that bins continuous features into discrete histograms. This approach significantly speeds up training on large datasets and natively supports missing values and categorical features.
For details, see [Histogram-based Gradient Boosting](#4.3).

Sources: [sklearn/ensemble/_gb.py:1-17]()

### Cross Decomposition (PLS)
Algorithms that find relations between two multivariate datasets. This includes `PLSRegression`, `PLSCanonical`, and `CCA`. These are particularly useful when the number of features is large and highly correlated.
For details, see [Cross Decomposition (PLS)](#4.4).

### Clustering Algorithms
Unsupervised learning algorithms that group similar samples together. Implementations include `KMeans`, `DBSCAN`, and `AgglomerativeClustering`.
For details, see [Clustering Algorithms](#4.5).

### Neighbors, SVMs, and Other Algorithms
Includes instance-based learning like `KNeighborsClassifier`, Support Vector Machines (`SVC`, `SVR`), and probabilistic models like `NaiveBayes`.
For details, see [Neighbors, SVMs, and Other Algorithms](#4.6).

### Dimensionality Reduction
Techniques for reducing the number of random variables under consideration, such as `PCA`, `NMF`, and `FastICA`.
For details, see [Dimensionality Reduction](#4.7).

## Implementation Architecture Patterns

Scikit-learn's algorithms follow consistent architectural patterns that enable code reuse and maintainability. The following diagram shows the common structure shared across algorithm families:

**Common Algorithm Implementation Pattern**

```mermaid
graph TB
    subgraph "Base Classes"
        [BaseEstimator]
        [TypeMixin]
        [MultiOutputMixin]
    end
    
    subgraph "Algorithm-Specific Base"
        [LinearModel]
        [BaseForest]
        [BaseWeightBoosting]
    end
    
    subgraph "Concrete Algorithms"
        [Ridge]
        [RandomForestClassifier]
        [AdaBoostClassifier]
    end
    
    subgraph "Core Operations"
        [Fit]
        [Predict]
        [ValidateData]
    end
    
    [BaseEstimator] --> [LinearModel]
    [BaseEstimator] --> [BaseForest]
    [BaseEstimator] --> [BaseWeightBoosting]
    
    [LinearModel] --> [Ridge]
    [BaseForest] --> [RandomForestClassifier]
    [BaseWeightBoosting] --> [AdaBoostClassifier]
    
    [Ridge] --> [Fit]
    [Fit] --> [ValidateData]
```

Sources: [sklearn/linear_model/_base.py:26-50](), [sklearn/ensemble/_forest.py:182-182](), [sklearn/ensemble/_weight_boosting.py:59-59](), [sklearn/linear_model/_ridge.py:1120-1150]()

### Linear Model Solvers
Linear models often dispatch to different solvers based on data characteristics. For example, `Ridge` regression can use Cholesky decomposition, Conjugate Gradient, or Stochastic Average Gradient (SAG).

| Solver | Function/Class | File Reference |
|--------|----------------|----------------|
| Cholesky | `_solve_cholesky` | [sklearn/linear_model/_ridge.py:215-215]() |
| LSQR | `_solve_lsqr` | [sklearn/linear_model/_ridge.py:159-159]() |
| Sparse CG | `_solve_sparse_cg` | [sklearn/linear_model/_ridge.py:86-86]() |
| Coordinate Descent | `enet_coordinate_descent` | [sklearn/linear_model/_cd_fast.pyx:174-174]() |

### Ensemble Construction
Ensembles like `BaseForest` parallelize tree building using `joblib`. The `fit` method orchestrates the creation of multiple base estimators (e.g., `DecisionTreeRegressor`) and aggregates their predictions.

Sources: [sklearn/ensemble/_forest.py:382-450](), [sklearn/ensemble/_weight_boosting.py:108-143]()

## Common Algorithm Interfaces

All scikit-learn algorithms follow a consistent estimator API. This is enforced through a validation framework that ensures every algorithm provides a standard set of methods and attributes.

**Estimator API Pattern**

```mermaid
graph TD
    subgraph "API Methods"
        [fit]
        [predict]
        [score]
    end
    
    subgraph "Internal Validation"
        [validate_data]
        [check_is_fitted]
        [check_sample_weight]
    end
    
    subgraph "Result Attributes"
        [coef_]
        [intercept_]
        [feature_names_in_]
    end
    
    [fit] --> [validate_data]
    [fit] --> [check_sample_weight]
    [fit] --> [Result Attributes]
    [predict] --> [check_is_fitted]
```

Sources: [sklearn/linear_model/_base.py:113-166](), [sklearn/ensemble/_forest.py:382-400](), [sklearn/linear_model/_ridge.py:1120-1160]()

### Shared Validation Pipeline
All algorithms use a common validation pipeline implemented through `validate_data()` which provides input type checking, finite value checking, and feature name tracking (`feature_names_in_`).

Sources: [sklearn/linear_model/_base.py:167-210](), [sklearn/ensemble/_forest.py:76-82]()

---

