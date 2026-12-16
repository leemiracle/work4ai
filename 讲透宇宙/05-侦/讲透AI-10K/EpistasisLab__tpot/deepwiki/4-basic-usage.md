<!-- source: DeepWiki mcp.deepwiki.com · repo EpistasisLab/tpot · page 4 Basic Usage · fetched 2026-11-19 -->

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Tutorial/1_Using_TPOT.ipynb](Tutorial/1_Using_TPOT.ipynb)
- [Tutorial/2_Search_Spaces.ipynb](Tutorial/2_Search_Spaces.ipynb)
- [tpot/tests/test_estimators.py](tpot/tests/test_estimators.py)

</details>



This page provides a step-by-step guide for using TPOT (Tree-based Pipeline Optimization Tool) in typical machine learning workflows. It covers the essential tasks from creating a TPOT estimator to making predictions with the optimized pipeline. For specific information about classification tasks, see [Classification Tasks](#4.1), regression tasks, see [Regression Tasks](#4.2), and optimizing for multiple objectives, see [Multi-Objective Optimization](#4.3).

## Understanding TPOT Estimators

TPOT follows the scikit-learn API pattern, providing estimator classes that can be used similarly to any scikit-learn model. The main estimator classes are:

- `TPOTClassifier`: For classification tasks
- `TPOTRegressor`: For regression tasks
- `TPOTEstimator`: The base class that implements core functionality

```mermaid
graph TD
    User["User"] -->|"Uses"| TPOTInterface["TPOTClassifier/TPOTRegressor"]
    
    TPOTInterface -->|"Inherits from"| TPOTEstimator["TPOTEstimator"]
    
    TPOTEstimator -->|"Uses"| SearchSpace["search_space"]
    TPOTEstimator -->|"Uses"| Scorers["scorers (e.g., 'roc_auc_ovr')"] 
    TPOTEstimator -->|"Uses"| EvolAlgorithm["Genetic Algorithm"]
    TPOTEstimator -->|"Uses"| DaskParallel["Dask (n_jobs parameter)"]
    
    SearchSpace -->|"Options"| TemplateSpaces["Template Spaces:
    linear, linear-light,
    graph, graph-light, mdr"]
    
    TPOTEstimator -->|"After fit()"| FittedPipeline["fitted_pipeline_"]
    FittedPipeline -->|"Methods"| Predict["predict()/predict_proba()"]
```

Sources: [tpot/tests/test_estimators.py:61-73](), [Tutorial/1_Using_TPOT.ipynb:123-132]()

## Creating a TPOT Estimator

To get started with TPOT, you need to import the appropriate class and create an instance with the desired parameters:

```python
# Import TPOT
import tpot
from tpot import TPOTClassifier

# Create a classifier
classifier = TPOTClassifier(
    search_space="linear-light",  # Choose a pre-defined search space
    max_time_mins=60,             # Run for at most 60 minutes
    max_eval_time_mins=5,         # Spend no more than 5 min on any pipeline
    population_size=50,           # 50 individuals in the population
    generations=100,              # Run for up to 100 generations
    early_stop=10,                # Stop if no improvement for 10 generations
    cv=5,                         # 5-fold cross-validation
    n_jobs=4,                     # Use 4 parallel jobs
    verbose=2                     # Medium verbosity level
)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:123-132](), [tpot/tests/test_estimators.py:48-73]()

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `search_space` | Defines the pipeline structure and possible components. Can be a string ("linear", "graph", etc.) or a custom search space object. |
| `max_time_mins` | Maximum time (in minutes) TPOT will spend optimizing. Default: 60 |
| `population_size` | Number of individuals in each generation. Default: 100 |
| `generations` | Maximum number of generations to run. Default: None (unlimited) |
| `early_stop` | Number of generations with no improvement after which optimization will stop. Default: None |
| `cv` | Cross-validation strategy. Default: 5 |
| `n_jobs` | Number of parallel jobs to run. Default: 1 |
| `scorers` | Metrics used to evaluate pipelines. Can be a single string or list for multi-objective optimization. |
| `scorers_weights` | Weights for each scorer. Positive for maximization, negative for minimization. |

Sources: [Tutorial/1_Using_TPOT.ipynb:123-132](), [Tutorial/1_Using_TPOT.ipynb:332-338]()

## Training a TPOT Model

Training a TPOT model involves calling the `fit` method with your training data:

```python
# Prepare your data
import sklearn.datasets
import sklearn.model_selection

X, y = sklearn.datasets.load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, y_test = sklearn.model_selection.train_test_split(
    X, y, train_size=0.75, test_size=0.25, random_state=42
)

# Train the TPOT classifier
classifier.fit(X_train, y_train)
```

During training, TPOT will use genetic programming to search for the optimal pipeline that maximizes the performance according to your specified metrics.

```mermaid
flowchart TD
    User["User"] -->|"fit(X_train, y_train)"| InitGP["Initialize Genetic Programming"]
    
    subgraph "Evolutionary Optimization Process"
        InitGP --> InitPop["Create Initial Population of Pipelines"]
        InitPop --> EvalPop["Evaluate Pipelines with CV"]
        EvalPop --> Selection["Selection Based on Fitness"]
        Selection --> Mutation["Mutation of Pipeline Structure/Parameters"]
        Mutation --> Crossover["Crossover Between Pipelines"]
        Crossover --> NextGen["Create Next Generation"]
        NextGen --> |"Repeat until termination"| EvalPop
    end
    
    subgraph "Termination Criteria"
        TC1["max_time_mins reached"]
        TC2["generations completed"]
        TC3["early_stop criteria met"]
    end
    
    EvalPop --> TC1
    EvalPop --> TC2
    EvalPop --> TC3
    
    TC1 --> BestPip["Store Best Pipeline"]
    TC2 --> BestPip
    TC3 --> BestPip
    
    BestPip --> |"fitted_pipeline_"| FinalModel["Final Optimized Model"]
```

Sources: [Tutorial/1_Using_TPOT.ipynb:126-131](), [Tutorial/1_Using_TPOT.ipynb:332-338]()

### What to Expect During Training

1. **Runtime**: TPOT is designed to run for a significant amount of time to thoroughly explore the pipeline space. For complex datasets, this may take hours or even days.

2. **Progress Output**: If `verbose` is set above 0, TPOT will display progress information, showing the current generation and the performance of the best pipeline found so far.

3. **Parallelization**: TPOT uses Dask for parallel processing, which can significantly speed up the optimization process when `n_jobs` is set appropriately.

4. **Early Stopping**: If performance doesn't improve for the number of generations specified by `early_stop`, TPOT will terminate the optimization process early.

Sources: [Tutorial/1_Using_TPOT.ipynb:7-24]()

## Built-in Search Spaces

TPOT provides several pre-defined search spaces that you can use through the `search_space` parameter:

| Search Space | Description |
|--------------|-------------|
| `"linear"` | A linear pipeline with the structure: "Selector → (Transformers + Passthrough) → (Classifiers/Regressors + Passthrough) → Final Classifier/Regressor" |
| `"linear-light"` | Simplified linear pipeline with reduced set of faster-running estimators |
| `"graph"` | A pipeline in the shape of a directed acyclic graph, returns a GraphPipeline |
| `"graph-light"` | Simplified graph search space with reduced set of faster-running estimators |
| `"mdr"` | Specialized for genome-wide association studies (GWAS) |

Sources: [Tutorial/1_Using_TPOT.ipynb:202-216]()

## After Training: Using the Optimized Pipeline

### Accessing the Best Pipeline

After training, the optimized pipeline is stored in the `fitted_pipeline_` attribute:

```python
# Get the best pipeline
best_pipeline = classifier.fitted_pipeline_
print(best_pipeline)
```

### Making Predictions

You can use the trained TPOT model to make predictions, just like any scikit-learn estimator:

```python
# Make predictions
y_pred = classifier.predict(X_test)

# For classification, get probability estimates
y_pred_proba = classifier.predict_proba(X_test)

# Evaluate the performance
from sklearn.metrics import accuracy_score
print(f"Accuracy: {accuracy_score(y_test, y_pred)}")
```

### Exporting the Pipeline

TPOT allows you to export the optimized pipeline to a Python file that you can use without TPOT:

```python
# Export the pipeline to a Python file
classifier.export('tpot_pipeline.py')
```

Sources: [Tutorial/1_Using_TPOT.ipynb:578-582]()

## Best Practices

### Running TPOT in a Script

When running TPOT from a script (not a notebook), protect your code with an `if __name__ == "__main__":` block due to how TPOT handles parallelization with Dask:

```python
# my_analysis.py
import tpot
import sklearn.datasets
import sklearn.model_selection

if __name__ == "__main__":
    X, y = sklearn.datasets.load_breast_cancer(return_X_y=True)
    X_train, X_test, y_train, y_test = sklearn.model_selection.train_test_split(X, y)
    
    classifier = tpot.TPOTClassifier(max_time_mins=120, n_jobs=4)
    classifier.fit(X_train, y_train)
    
    print(f"Score: {classifier.score(X_test, y_test)}")
    classifier.export('breast_cancer_pipeline.py')
```

Sources: [README.md:147-161]()

### Multi-Objective Optimization

To balance performance and model complexity, you can use multi-objective optimization:

```python
import tpot
from tpot import TPOTClassifier
import tpot.objectives

# Create a classifier with multiple objectives
classifier = TPOTClassifier(
    search_space="linear",
    scorers=['roc_auc_ovr', tpot.objectives.complexity_scorer],
    scorers_weights=[1.0, -1.0],  # Maximize performance, minimize complexity
    n_jobs=4
)
```

For a detailed explanation of multi-objective optimization, see the [Multi-Objective Optimization](#4.3) page.

Sources: [Tutorial/1_Using_TPOT.ipynb:138-168](), [Tutorial/1_Using_TPOT.ipynb:189-196]()

### Custom Objective Functions

Avoid using global variables with custom objective functions. Instead, use `functools.partial`:

```python
from functools import partial

def custom_scorer(est, X, y, param_a=10):
    # Your scoring logic here
    return score

if __name__ == "__main__":
    X, y = load_data()
    final_scorer = partial(custom_scorer, X=X, y=y, param_a=5)
    
    classifier = TPOTClassifier(
        scorers=[final_scorer],
        scorers_weights=[1.0]
    )
    classifier.fit(X, y)
```

Sources: [README.md:179-187]()

### Termination Criteria

TPOT provides three ways to control when optimization stops:

| Parameter | Description |
|-----------|-------------|
| `max_time_mins` | Stops after this many minutes (default: 60) |
| `early_stop` | Stops if no improvement for this many generations |
| `generations` | Stops after this many generations |

Sources: [Tutorial/1_Using_TPOT.ipynb:332-338]()

## What to Expect from TPOT

1. **AutoML Is Not Instantaneous**: TPOT needs significant time to find good pipelines. Running for just a few minutes may not yield optimal results.

2. **Search Takes Time**: With default settings (100 generations, 100 population size), TPOT evaluates 10,000 pipeline configurations, which can take hours to days for larger datasets.

3. **Different Solutions for the Same Dataset**: Due to its stochastic nature, different TPOT runs may produce different pipeline recommendations, especially with limited time or complex datasets.

4. **Interactive Process**: TPOT provides ideas on how to solve a machine learning problem by exploring pipeline configurations you might not have considered.

Sources: [Tutorial/1_Using_TPOT.ipynb:7-24]()

---

