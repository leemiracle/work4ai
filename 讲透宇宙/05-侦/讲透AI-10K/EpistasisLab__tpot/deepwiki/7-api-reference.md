<!-- source: DeepWiki mcp.deepwiki.com · repo EpistasisLab/tpot · page 7 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Tutorial/1_Using_TPOT.ipynb](Tutorial/1_Using_TPOT.ipynb)
- [Tutorial/2_Search_Spaces.ipynb](Tutorial/2_Search_Spaces.ipynb)
- [tpot/tests/test_estimators.py](tpot/tests/test_estimators.py)

</details>



This document provides comprehensive information about TPOT's Application Programming Interface (API). It covers the core estimator classes, search spaces, pipelines, scoring mechanisms, and optimization parameters. For basic usage guides, see [Basic Usage](#4).

## Core Estimator Classes

TPOT provides three main estimator classes that follow the scikit-learn estimator interface pattern:

```mermaid
classDiagram
    class TPOTEstimator {
        +search_space
        +population_size
        +generations
        +scorers
        +scorers_weights
        +other_objective_functions
        +other_objective_functions_weights
        +early_stop
        +cv
        +n_jobs
        +max_time_mins
        +max_eval_time_mins
        +random_state
        +verbose
        +fit(X, y)
        +predict(X)
        +score(X, y)
        +export_pipeline()
    }
    
    class TPOTClassifier {
        +classification = True
        +predict_proba(X)
    }
    
    class TPOTRegressor {
        +classification = False
    }
    
    TPOTEstimator <|-- TPOTClassifier
    TPOTEstimator <|-- TPOTRegressor
```

Sources: [tpot/tests/test_estimators.py:47-143]()

### TPOTEstimator

The base estimator class that handles the optimization of machine learning pipelines.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| search_space | str or SearchSpace | "linear" | The search space to use. Can be a string ("linear", "graph", "linear-light", "graph-light", "mdr") or a custom SearchSpace object. |
| population_size | int | 100 | Number of individuals in each generation. |
| generations | int | None | Number of generations to run. If None, will use early stopping or max_time_mins. |
| scorers | list or str | "accuracy" | The scoring function(s) to use. Can be a string, a scorer object, or a list. |
| scorers_weights | list | [1.0] | List of floats indicating the relative weights of each scorer. |
| classification | bool | True | Whether to use classification or regression. |
| cv | int or cross-validator | 5 | Cross-validation strategy. |
| n_jobs | int | 1 | Number of parallel jobs to run. |
| max_time_mins | float | 60.0 | Maximum number of minutes to run. |
| max_eval_time_mins | float | 5.0 | Maximum time in minutes for evaluating a single pipeline. |
| random_state | int | None | Random number seed. |
| early_stop | int | None | Number of generations without improvement after which optimization stops. |
| verbose | int | 0 | Verbosity level (0-5). |
| other_objective_functions | list | [] | Additional objective functions to evaluate pipelines. |
| other_objective_functions_weights | list | [] | Weights for additional objective functions. |
| objective_function_names | list | None | Custom names for objective functions in results. |
| bigger_is_better | bool | True | Whether higher scores are better. |
| preprocessing | bool | False | Whether to preprocess the data before optimization. |
| successive_halving | bool | False | Whether to use successive halving for pipeline evaluation. |
| successive_halving_min_resource | float | 0.125 | Minimum fraction of data to use in successive halving. |
| successive_halving_eta | int | 3 | Reduction factor for successive halving. |

#### Methods

| Method | Description |
|--------|-------------|
| fit(X, y) | Fits a pipeline on the data. |
| predict(X) | Uses the optimized pipeline to predict on new data. |
| score(X, y) | Calculates score on new data using the fitted pipeline. |
| export_pipeline() | Returns the optimized pipeline as a string. |

Sources: [tpot/tests/test_estimators.py:47-143](), [Tutorial/1_Using_TPOT.ipynb:92-132]()

### TPOTClassifier

A specialized version of TPOTEstimator for classification tasks.

#### Additional Methods

| Method | Description |
|--------|-------------|
| predict_proba(X) | Produces probability estimates for classes. |

Sources: [tpot/tests/test_estimators.py:75-77](), [Tutorial/1_Using_TPOT.ipynb:53-71]()

### TPOTRegressor

A specialized version of TPOTEstimator for regression tasks.

Sources: [tpot/tests/test_estimators.py:79-81](), [Tutorial/1_Using_TPOT.ipynb:80-88]()

## Search Space API

TPOT uses a hierarchical system of search spaces to define the machine learning pipelines that can be explored during optimization.

```mermaid
graph TD
    subgraph "Search Space Hierarchy"
        ConfigSpace["ConfigurationSpace"] -->|Used by| EstimatorNode["EstimatorNode"]
        EstimatorNode -->|Component in| PipelineSearchSpaces["Pipeline Search Spaces"]
        
        PipelineSearchSpaces -->|Types| ChoicePipeline["ChoicePipeline"]
        PipelineSearchSpaces -->|Types| SequentialPipeline["SequentialPipeline"]
        PipelineSearchSpaces -->|Types| GraphSearchPipeline["GraphSearchPipeline"]
        PipelineSearchSpaces -->|Types| DynamicLinearPipeline["DynamicLinearPipeline"]
        PipelineSearchSpaces -->|Types| UnionPipeline["UnionPipeline"]
        PipelineSearchSpaces -->|Types| DynamicUnionPipeline["DynamicUnionPipeline"]
        PipelineSearchSpaces -->|Types| TreePipeline["TreePipeline"]
        PipelineSearchSpaces -->|Types| WrapperPipeline["WrapperPipeline"]
        
        ConfigSpace -->|Contains| HyperparameterRanges["Hyperparameter Ranges"]
        HyperparameterRanges -->|Types| Integer["Integer"]
        HyperparameterRanges -->|Types| Float["Float"]
        HyperparameterRanges -->|Types| Categorical["Categorical"]
    end
```

Sources: [Tutorial/2_Search_Spaces.ipynb:16-64](), [Tutorial/2_Search_Spaces.ipynb:968-1004]()

### ConfigurationSpace

The foundational component for defining hyperparameter search spaces, using the ConfigSpace package.

```python
from ConfigSpace import ConfigurationSpace, Integer, Float, Categorical

# Example configuration space for RandomForest
rf_configspace = ConfigurationSpace(
    space = {
        'n_estimators': 128,
        'max_features': (0.01, 1),
        'criterion': ['gini', 'entropy'],
        'min_samples_split': (2, 20),
        'min_samples_leaf': (1, 20),
        'bootstrap': [True, False],
    }
)
```

Sources: [Tutorial/2_Search_Spaces.ipynb:30-97]()

### Node Search Spaces

| Search Space | Description |
|--------------|-------------|
| EstimatorNode | Defines a search space for a single scikit-learn estimator with configurable hyperparameters. |
| GeneticFeatureSelectorNode | Uses evolutionary algorithms to select the best features. |
| FSSNode | Feature Set Selector Node that selects from predefined subsets of features. |

Sources: [Tutorial/2_Search_Spaces.ipynb:978-983]()

### Pipeline Search Spaces

| Search Space | Description |
|--------------|-------------|
| ChoicePipeline | Selects one search space from a list of options. |
| SequentialPipeline | Creates a fixed-length pipeline with each step from a corresponding search space. |
| DynamicLinearPipeline | Creates a variable-length linear pipeline from a single search space. |
| UnionPipeline | Combines multiple estimators using scikit-learn's FeatureUnion. |
| DynamicUnionPipeline | Creates a variable-size FeatureUnion from a single search space. |
| TreePipeline | Generates a tree-structured pipeline similar to the original TPOT. |
| GraphSearchPipeline | Creates a directed acyclic graph of components. |
| WrapperPipeline | Wraps a scikit-learn estimator with meta-estimators like BaggingClassifier. |

Sources: [Tutorial/2_Search_Spaces.ipynb:988-1003]()

## Template Search Spaces

TPOT provides predefined template search spaces for common pipeline configurations.

```mermaid
graph TD
    subgraph "Template Search Spaces"
        TemplateSearchSpaces["get_template_search_spaces()"] -->|Options| Linear["linear"]
        TemplateSearchSpaces -->|Options| LinearLight["linear-light"]
        TemplateSearchSpaces -->|Options| Graph["graph"]
        TemplateSearchSpaces -->|Options| GraphLight["graph-light"]
        TemplateSearchSpaces -->|Options| MDR["mdr"]
        
        Linear -->|Structure| LinearStruct["Selector -> (Transformer+Passthrough) -> (Classifier/Regressor+Passthrough) -> Final Estimator"]
        LinearLight -->|Structure| LinearLightStruct["Selector -> (Transformer+Passthrough) -> Final Estimator"]
        Graph -->|Structure| GraphStruct["Directed Acyclic Graph Pipeline"]
        GraphLight -->|Structure| GraphLightStruct["Simplified DAG Pipeline"]
        MDR -->|Structure| MDRStruct["Feature Selection + Multifactor Dimensionality Reduction"]
    end
```

Sources: [Tutorial/1_Using_TPOT.ipynb:203-217]()

### Template Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| search_space | str | "linear" | Which template to use ("linear", "linear-light", "graph", "graph-light", "mdr"). |
| classification | bool | True | Whether to use classification or regression components. |
| inner_predictors | bool | None | Whether to include inner classifiers/regressors. Defaults to False for "light" templates, True otherwise. |
| cross_val_predict_cv | int | None | Number of folds for cross_val_predict. Defaults to 0 for "light" templates, 5 otherwise. |
| get_search_space_params | dict | {} | Additional parameters to pass to get_search_space. |

Sources: [Tutorial/1_Using_TPOT.ipynb:280-304]()

## Scoring and Objective Functions API

TPOT supports both standard scoring functions and custom objective functions for evaluating pipelines.

```mermaid
graph TD
    subgraph "Evaluation System"
        TPOTEstimator -->|Parameters| Scorers["scorers"]
        TPOTEstimator -->|Parameters| ScorersWeights["scorers_weights"]
        TPOTEstimator -->|Parameters| OtherObjectives["other_objective_functions"]
        TPOTEstimator -->|Parameters| OtherObjectivesWeights["other_objective_functions_weights"]
        
        Scorers -->|Evaluates| FittedEstimator["Fitted Estimator"]
        OtherObjectives -->|Evaluates| UnfittedEstimator["Unfitted Estimator"]
        
        FittedEstimator -->|Combined with| ScorersWeights
        UnfittedEstimator -->|Combined with| OtherObjectivesWeights
        
        ScorersWeights -->|Contributes to| FinalFitness["Final Fitness Score"]
        OtherObjectivesWeights -->|Contributes to| FinalFitness
    end
```

Sources: [Tutorial/1_Using_TPOT.ipynb:138-182]()

### Scorers

Functions that evaluate fitted estimators during cross-validation.

| Function | Description |
|----------|-------------|
| Standard scikit-learn scorers | Any scorer from sklearn.metrics.get_scorer() |
| tpot.objectives.complexity_scorer | Estimates the number of learned parameters in the pipeline |

Sources: [Tutorial/1_Using_TPOT.ipynb:172-174]()

### Other Objective Functions

Functions that evaluate entire pipelines outside of cross-validation.

| Function | Description |
|----------|-------------|
| tpot.objectives.average_path_length | Computes average shortest path from nodes to root estimator |
| tpot.objectives.number_of_leaves_objective | Calculates number of leaf nodes in a GraphPipeline |
| tpot.objectives.number_of_nodes_objective | Counts total nodes in a pipeline |

Sources: [Tutorial/1_Using_TPOT.ipynb:176-182]()

### Multi-Objective Optimization

To use multiple objectives, provide lists of functions and weights:

```python
# Example with two scorers
est = tpot.TPOTClassifier(
    scorers=['roc_auc_ovr', tpot.objectives.complexity_scorer],
    scorers_weights=[1, -1],
    # other parameters...
)

# Example with scorer and additional objective
est = tpot.TPOTClassifier(
    scorers=['roc_auc_ovr'],
    scorers_weights=[1],
    other_objective_functions=[tpot.objectives.number_of_leaves_objective],
    other_objective_functions_weights=[-1],
    # other parameters...
)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:150-162]()

## Optimization Parameters API

TPOT uses genetic programming for pipeline optimization, controllable through various parameters.

```mermaid
graph TD
    subgraph "Optimization Process"
        Init["Initialize Population"] -->|Size controlled by| PopSize["population_size"]
        Init -->|Random seed| RandomState["random_state"]
        
        Init --> Evaluate["Evaluate Pipelines"]
        Evaluate -->|Cross validation| CV["cv"]
        Evaluate -->|Parallelization| NJobs["n_jobs"]
        Evaluate -->|Time limit per pipeline| MaxEvalTime["max_eval_time_mins"]
        
        Evaluate --> Select["Selection"]
        Select -->|No improvement for n generations| EarlyStop["early_stop"]
        
        Select --> Evolve["Evolve (Mutation/Crossover)"]
        Evolve --> NextGen["Next Generation"]
        
        NextGen -->|Repeat for n generations| Evaluate
        NextGen -->|Or until time limit| MaxTime["max_time_mins"]
        
        Evaluate -->|Optional| SH["successive_halving"]
        SH -->|Efficiency parameters| SHParams["min_resource, eta"]
    end
```

Sources: [Tutorial/1_Using_TPOT.ipynb:329-342]()

### Termination Conditions

TPOT will stop optimization when any of these conditions are met:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| max_time_mins | float | 60.0 | Maximum runtime in minutes. |
| early_stop | int | None | Stop if no improvement for this many generations. |
| generations | int | None | Maximum number of generations to run. |

Sources: [Tutorial/1_Using_TPOT.ipynb:329-338]()

### Successive Halving

An optional technique to efficiently evaluate pipelines:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| successive_halving | bool | False | Whether to use successive halving. |
| successive_halving_min_resource | float | 0.125 | Minimum fraction of data to use. |
| successive_halving_eta | int | 3 | Reduction factor between rounds. |

### Parallelization

TPOT uses Dask for parallel processing:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| n_jobs | int | 1 | Number of parallel jobs. |
| use_dask | bool | True | Whether to use Dask for parallelization. |
| dask_client | Client | None | Optional custom Dask client. |

Sources: [Tutorial/1_Using_TPOT.ipynb:345-348]()

## Best Practices

### Script Protection

When running TPOT from a Python script, always protect your code with `if __name__ == "__main__":` to avoid issues with Dask parallelization:

```python
# my_analysis.py
import tpot

if __name__ == "__main__":
    X, y = load_my_data()
    est = tpot.TPOTClassifier()
    est.fit(X, y)
    # rest of analysis
```

Sources: [README.md:147-161]()

### Custom Objective Functions

When designing custom objective functions, avoid global variables and use partial functions or lambdas with default arguments:

```python
# Good practice
from functools import partial

def foo_scorer(est, X, y):
    return my_scorer(est, X, y)

if __name__=='__main__':
    X = [[1,2],[4,5]]
    y = [0,1]
    final_scorer = partial(foo_scorer, X=X, y=y)
```

Sources: [README.md:177-188]()

### Preprocessing

When using `preprocessing=True`, TPOT will:
1. Impute missing values
2. One-hot encode categorical features
3. Standardize the data

Note that preprocessing is currently applied to the entire training set before CV splitting.

Sources: [README.md:215-215]()

---

