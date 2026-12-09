<!-- source: DeepWiki mcp.deepwiki.com · repo interpretml/interpret · page 6 Benchmarking System · fetched 2026-11-28 -->

# Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/benchmarks/ebm-benchmark.ipynb](docs/benchmarks/ebm-benchmark.ipynb)
- [python/powerlift/powerlift/bench/benchmark.py](python/powerlift/powerlift/bench/benchmark.py)
- [python/powerlift/powerlift/bench/experiment.py](python/powerlift/powerlift/bench/experiment.py)
- [python/powerlift/powerlift/bench/store.py](python/powerlift/powerlift/bench/store.py)
- [python/powerlift/powerlift/db/__init__.py](python/powerlift/powerlift/db/__init__.py)
- [python/powerlift/powerlift/db/schema.py](python/powerlift/powerlift/db/schema.py)
- [python/powerlift/powerlift/executors/azure_ci.py](python/powerlift/powerlift/executors/azure_ci.py)
- [python/powerlift/powerlift/executors/base.py](python/powerlift/powerlift/executors/base.py)
- [python/powerlift/powerlift/executors/docker.py](python/powerlift/powerlift/executors/docker.py)
- [python/powerlift/powerlift/executors/localmachine.py](python/powerlift/powerlift/executors/localmachine.py)
- [python/powerlift/powerlift/measures/task_measures.py](python/powerlift/powerlift/measures/task_measures.py)
- [python/powerlift/powerlift/run/__main__.py](python/powerlift/powerlift/run/__main__.py)

</details>



## Purpose and Scope

The InterpretML Benchmarking System provides a comprehensive framework for evaluating and comparing the performance of machine learning models across datasets. This system focuses on empirical assessment, enabling quantitative comparison between different interpretable models (like EBM) and traditional ML algorithms (like XGBoost, LightGBM, Random Forests).

The benchmarking system handles dataset management, trial execution, result tracking, and performance analysis, with support for both local and distributed execution environments.

Sources:
- [python/powerlift/powerlift/bench/benchmark.py:19-242]()
- [docs/benchmarks/ebm-benchmark.ipynb:1-55]()

## Architecture Overview

### Benchmarking System Architecture

```mermaid
flowchart TD
    subgraph "Benchmarking System Components"
        direction TB
        
        benchmark["Benchmark\nMain orchestration class"]
        store["Store\nDatabase access layer"]
        experiment["Experiment\nDefines trial configuration"]
        task["Task\nDataset wrapper"]
        trial["Trial\nSingle model evaluation"]
        
        subgraph "Executors"
            direction TB
            localMachine["LocalMachine\nRuns locally"]
            docker["InsecureDocker\nRuns in Docker"]
            aci["AzureContainerInstance\nRuns in Azure"]
        end
        
        benchmark --> store
        benchmark --> experiment
        experiment --> task
        experiment --> trial
        benchmark --> localMachine
        benchmark --> docker
        benchmark --> aci
        trial --> store
    end
```

Sources:
- [python/powerlift/powerlift/bench/benchmark.py:19-242]()
- [python/powerlift/powerlift/bench/experiment.py:16-159]()
- [python/powerlift/powerlift/executors/base.py:1-84]()

### Data Flow

```mermaid
flowchart LR
    subgraph "Benchmark Execution Flow"
        direction LR
        
        start["Benchmark Creation"] --> config["Configure Trial Generator"]
        config --> taskSelection["Task Selection"]
        taskSelection --> trialGeneration["Trial Generation"]
        trialGeneration --> execution["Parallel Execution"]
        execution --> results["Result Collection"]
        results --> analysis["Analysis and Visualization"]
        
        subgraph "Per-Trial Processing"
            direction TB
            trialStart["Trial Start"] --> dataPrep["Data Preparation"]
            dataPrep --> modelFit["Model Fitting"]
            modelFit --> evaluation["Evaluation"]
            evaluation --> metrics["Metrics Logging"]
        end
        
        trialGeneration -.-> trialStart
        metrics -.-> results
    end
```

Sources:
- [python/powerlift/powerlift/bench/benchmark.py:48-159]()
- [docs/benchmarks/ebm-benchmark.ipynb:108-210]()
- [docs/benchmarks/ebm-benchmark.ipynb:219-574]()

## Core Components

### Benchmark Class

The `Benchmark` class serves as the primary orchestrator for designing and executing benchmarks. It connects all components and provides interfaces for running trials and collecting results.

```python
benchmark = Benchmark(store, name="experiment_name")
benchmark.run(trial_run_fn, trial_gen_fn, timeout=3600, n_replicates=5)
results = benchmark.results()
```

Key methods:
- `run()`: Executes the benchmark with specified trial functions
- `status()`: Retrieves the current status of all trials 
- `results()`: Collects all measurements from completed trials
- `wait_until_complete()`: Blocks until all trials finish

Sources:
- [python/powerlift/powerlift/bench/benchmark.py:19-242]()

### Store

The `Store` class provides database access for persisting experiment configurations, trials, and results. It supports both SQLite and PostgreSQL backends.

```mermaid
flowchart TD
    subgraph "Store Database Operations"
        createExperiment["create_experiment()"]
        createTrials["create_trials()"]
        pickTrial["pick_trial()"]
        addMeasure["add_measure()"]
        getResults["get_results()"]
        
        createExperiment --> createTrials
        createTrials --> pickTrial
        pickTrial --> addMeasure
        addMeasure --> getResults
    end
```

Sources:
- [python/powerlift/powerlift/bench/store.py:105-898]()

### Task and Trial

- **Task**: Represents a machine learning problem and associated dataset, with metadata about features and target
- **Trial**: Represents a single evaluation of a specific model on a specific task

```python
# Task properties
task.name        # Dataset name
task.problem     # "binary", "multiclass", or "regression"
task.n_samples   # Number of instances
task.n_features  # Number of features
task.meta        # Additional metadata dictionary

# Trial methods
trial.log("metric_name", value)  # Log a measurement
```

Sources:
- [python/powerlift/powerlift/bench/experiment.py:40-159]()

## Execution Environments

The benchmarking system supports multiple execution environments through different executor implementations:

### Execution Options

| Executor | Description | Key Features |
|----------|-------------|--------------|
| `LocalMachine` | Runs trials on the local machine using multiprocessing | Simple setup, uses local CPU cores |
| `InsecureDocker` | Runs trials in Docker containers on the local machine | Isolation, reproducible environment |
| `AzureContainerInstance` | Runs trials in Azure Container Instances | Scalable, cloud-based execution |

```mermaid
flowchart TD
    subgraph "Executor Hierarchy"
        direction TB
        
        executor["Executor\nBase abstract class"]
        localMachine["LocalMachine\nLocal execution"]
        docker["InsecureDocker\nLocal Docker-based"]
        aci["AzureContainerInstance\nCloud execution"]
        
        executor --> localMachine
        executor --> docker
        executor --> aci
        
        subgraph "Key Methods"
            direction LR
            submit["submit()\nStart execution"]
            join["join()\nWait for completion"]
            cancel["cancel()\nStop execution"]
        end
    end
```

Sources:
- [python/powerlift/powerlift/executors/base.py:11-51]()
- [python/powerlift/powerlift/executors/localmachine.py:14-115]()
- [python/powerlift/powerlift/executors/docker.py:37-101]()
- [python/powerlift/powerlift/executors/azure_ci.py:15-147]()

## Database Schema

The benchmarking system uses a relational database schema to store experiments, tasks, trials, and measurements.

```mermaid
erDiagram
    Experiment ||--o{ Wheel : contains
    Experiment ||--o{ Trial : has
    Trial }o--|| Task : runs_on
    Trial ||--o{ MeasureOutcome : produces
    
    Experiment {
        int id
        string name
        string description
        text script
        text trial_fn
    }
    
    Wheel {
        int experiment_id
        string name
        binary embedded
    }
    
    Task {
        int id
        string name
        string problem
        string origin
        int n_samples
        int n_features
        int n_classes
        binary x
        binary y
    }
    
    Trial {
        int id
        int experiment_id
        int task_id
        string method
        int replicate_num
        text meta
        datetime start_time
        datetime end_time
    }
    
    MeasureOutcome {
        int id
        int trial_id
        string name
        int type
        int seq_num
        text val
    }
```

Sources:
- [python/powerlift/powerlift/db/schema.py:31-168]()

## Usage Example

### Creating and Running a Benchmark

Below is a typical workflow for creating and running a benchmark:

```python
# 1. Create a store (database connection)
store = Store("sqlite:///benchmark.db")

# 2. Define trial generator function
def trial_gen_fn(task):
    # Return list of models to evaluate on this task
    return [
        "ebm",         # Explainable Boosting Machine
        "xgb",         # XGBoost
        "lgbm",        # LightGBM
        "rf_sk",       # Random Forest
        "elastic"      # Elastic Net
    ]

# 3. Define trial runner function
def trial_run_fn(trial):
    # Load data
    X, y = trial.task.data()
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y)
    
    # Train model based on trial.method
    if trial.method == "ebm":
        model = ExplainableBoostingClassifier()
    elif trial.method == "xgb":
        model = XGBClassifier()
    # ... other models
    
    # Fit and evaluate
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    
    # Log metrics
    accuracy = accuracy_score(y_test, predictions)
    trial.log("accuracy", accuracy)
    trial.log("fit_time", fit_time)

# 4. Create and run benchmark
benchmark = Benchmark(store, name="model_comparison")
benchmark.run(
    trial_run_fn=trial_run_fn,
    trial_gen_fn=trial_gen_fn,
    timeout=3600,
    n_replicates=5
)
benchmark.wait_until_complete()

# 5. Analyze results
results = benchmark.results()
```

Sources:
- [docs/benchmarks/ebm-benchmark.ipynb:108-210]()
- [docs/benchmarks/ebm-benchmark.ipynb:219-574]()

### Analyzing Results

The benchmark results are returned as a pandas DataFrame with the following structure:

| task | method | replicate_num | name | seq_num | type | num_val | str_val | json_val |
|------|--------|---------------|------|---------|------|---------|---------|----------|
| adult | ebm | 0 | accuracy | 0 | NUMBER | 0.8765 | null | null |
| adult | ebm | 0 | fit_time | 0 | NUMBER | 2.45 | null | null |
| adult | xgb | 0 | accuracy | 0 | NUMBER | 0.8831 | null | null |
| adult | xgb | 0 | fit_time | 0 | NUMBER | 3.21 | null | null |

You can then pivot this data and create comparison charts:

```python
# Pivot to get accuracy by model and task
accuracy_df = results[results["name"] == "accuracy"].pivot_table(
    values="num_val", 
    index="task", 
    columns="method",
    aggfunc="mean"  # Average across replicates
)

# Display results
accuracy_df.sort_values("ebm", ascending=False)
```

Sources:
- [python/powerlift/powerlift/bench/benchmark.py:192-220]()

## Extending the Benchmarking System

### Adding New Models

To benchmark a new model, simply add it to your trial generator function and handle it in your trial runner:

```python
def trial_gen_fn(task):
    return [
        "ebm",
        "xgb",
        "my_new_model"  # Add your model here
    ]

def trial_run_fn(trial):
    if trial.method == "my_new_model":
        # Initialize and evaluate your model
        model = MyNewModel()
        # ...rest of your evaluation code
```

### Adding New Datasets

The benchmarking system supports multiple dataset sources, which can be extended by implementing a custom dataset loader:

```python
# Example of adding a custom dataset
from powerlift.bench.store import SupervisedDataset

# Load your data
X = pd.read_csv("my_data.csv")
y = X.pop("target")

# Create metadata
meta = {
    "name": "my_dataset",
    "problem": "binary",  # or "multiclass" or "regression"
    "origin": "custom",
    # ...other metadata
}

# Create a supervised dataset
dataset = SupervisedDataset(X, y, meta)

# Add to store
store.create_task_with_data(dataset, exist_ok=True)
```

Sources:
- [python/powerlift/powerlift/bench/store.py:899-945]()

## Conclusion

The InterpretML Benchmarking System provides a robust framework for comparing machine learning models across different datasets. By standardizing the evaluation process, it enables fair comparisons between interpretable models like EBM and traditional black-box models.

The system's flexibility allows for local testing during development and distributed execution for large-scale benchmarks, making it suitable for both research and production evaluations.

---

