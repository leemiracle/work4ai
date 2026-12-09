# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE.txt](RELEASE.txt)
- [hyperopt/__init__.py](hyperopt/__init__.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

Hyperopt is a Python library for distributed hyperparameter optimization. It provides tools to minimize scalar-valued functions over complex search spaces through various optimization algorithms. This overview introduces the library's purpose, core components, workflows, and execution models. For detailed information about specific components, please refer to their dedicated pages in this wiki.

## Introduction to Hyperopt

Hyperopt enables users to optimize hyperparameters for machine learning models and other complex algorithms. It automates the search process across various parameter spaces, focusing computational resources on promising regions to find optimal configurations efficiently.

```mermaid
graph TD
    subgraph "Hyperopt Core Functionality"
        A["Hyperparameter Optimization"] --> B["Search Space Definition"]
        A --> C["Optimization Algorithms"]
        A --> D["Trial Management"]
        A --> E["Distributed Execution"]
    end
    
    B --> B1["hp.uniform, hp.choice, etc."]
    C --> C1["TPE, Random, Annealing, ATPE"]
    D --> D1["Trials, MongoTrials, SparkTrials"]
    E --> E1["Serial, MongoDB, Spark"]
```

Sources: [hyperopt/__init__.py:1-41](), [setup.py:10-48]()

## Key Components

The library is organized around several core components that work together to provide a flexible optimization framework:

```mermaid
graph TD
    subgraph "Code Organization"
        fmin["fmin() - Main Optimization Function"] --> Domain["Domain - Search Space & Objective"]
        fmin --> Trials["Trials - Result Storage"]
        fmin --> Algorithms["Search Algorithms"]
        
        Domain --> hp["hp.* - Parameter Distributions"]
        hp --> pyll["Pyll - Expression System"]
        
        Algorithms --> tpe["tpe.suggest()"]
        Algorithms --> rand["rand.suggest()"]
        Algorithms --> anneal["anneal.suggest()"]
        Algorithms --> atpe["atpe.suggest()"]
        
        Trials --> Base["Base Trials (Serial)"]
        Trials --> Mongo["MongoTrials (Distributed)"]
        Trials --> Spark["SparkTrials (Parallel)"]
    end
```

Sources: [hyperopt/__init__.py:1-41]()

### Main Components

| Component | Purpose | Key Code Entities |
|-----------|---------|-------------------|
| Optimization Driver | Coordinates the optimization process | `fmin`, `FMinIter` |
| Search Space Definition | Defines the parameter space to search | `Domain`, `hp.*` functions |
| Trial Management | Stores and manages optimization history | `Trials`, `MongoTrials`, `SparkTrials` |
| Optimization Algorithms | Strategies for selecting new points to evaluate | `tpe.suggest`, `rand.suggest`, `anneal.suggest`, `atpe.suggest` |
| Expression System | Internal representation of search spaces | Pyll expression graphs |

Sources: [hyperopt/__init__.py:14-36]()

## Optimization Workflow

The typical workflow in Hyperopt involves defining a search space, choosing an optimization algorithm, and running the optimization process:

```mermaid
sequenceDiagram
    participant User
    participant fmin as "fmin()"
    participant Algo as "Algorithm (e.g., tpe.suggest)"
    participant Trials as "Trials"
    
    User->>fmin: Define objective function, search space, algorithm
    activate fmin
    
    loop Until max_evals or early stopping
        fmin->>Algo: Request next parameters to try
        Algo->>Trials: Query previous results
        Trials-->>Algo: Return history
        Algo-->>fmin: Suggest parameters
        
        fmin->>fmin: Evaluate objective function
        fmin->>Trials: Store result
    end
    
    fmin-->>User: Return best parameters
    deactivate fmin
```

Sources: [hyperopt/__init__.py:19-20]()

## Search Space Definition

Hyperopt provides a flexible system for defining hyperparameter search spaces using probability distributions from the `hp` module:

| Distribution | Use Case | Example |
|--------------|----------|---------|
| `hp.uniform` | Continuous uniform values | Learning rates |
| `hp.choice` | Categorical options | Activation functions |
| `hp.quniform` | Discrete values with uniform spacing | Layer counts |
| `hp.loguniform` | Values with log scaling | Regularization strengths |
| `hp.normal` | Normal distribution | Weights initialization |

For more details on search space definition, see [Search Space Definition](#2.1).

Sources: [hyperopt/__init__.py:26]()

## Optimization Algorithms

Hyperopt offers several algorithms for guiding the search process:

| Algorithm | Code Entity | Characteristics |
|-----------|-------------|-----------------|
| Random Search | `rand.suggest` | Simple baseline, good for exploration |
| Tree-structured Parzen Estimator (TPE) | `tpe.suggest` | Bayesian optimization, efficient for many dimensions |
| Simulated Annealing | `anneal.suggest` | Temperature-based convergence |
| Adaptive TPE | `atpe.suggest` | Self-tuning version of TPE |

For in-depth coverage of each algorithm, see [Optimization Algorithms](#3).

Sources: [hyperopt/__init__.py:32-36]()

## Execution Models

One of Hyperopt's strengths is its ability to scale from single-machine to distributed computing environments:

```mermaid
graph TD
    subgraph "Execution Models"
        Serial["Serial Execution<br>(Single Process)"] --> Base["Trials"]
        
        Distributed["Distributed Execution<br>(Multiple Machines)"] --> Mongo["MongoTrials"]
        Mongo --> MongoDB[("MongoDB<br>Job Queue")]
        MongoDB --> Worker1["Worker 1"]
        MongoDB --> Worker2["Worker 2"]
        MongoDB --> WorkerN["Worker N"]
        
        Parallel["Parallel Execution<br>(Single Machine)"] --> Spark["SparkTrials"]
        Spark --> SparkContext["Spark Context"]
        SparkContext --> Executor1["Executor 1"]
        SparkContext --> Executor2["Executor 2"]
        SparkContext --> ExecutorN["Executor N"]
    end
```

Sources: [hyperopt/__init__.py:39](), [setup.py:59-62]()

### Execution Options

| Execution Model | Code Entity | Use Case |
|-----------------|-------------|----------|
| Serial | `Trials` | Single-machine, sequential evaluation |
| MongoDB-based | `MongoTrials` | Distributed across multiple machines |
| Spark-based | `SparkTrials` | Parallel execution on a Spark cluster |

For more information on distributed and parallel execution, see [Distributed and Parallel Execution](#4).

Sources: [hyperopt/__init__.py:15-16](), [hyperopt/__init__.py:39]()

## Installation and Dependencies

Hyperopt can be installed with pip:

```
pip install hyperopt
```

Optional components can be installed with:

```
pip install hyperopt[SparkTrials]  # For Spark support
pip install hyperopt[MongoTrials]  # For MongoDB support
pip install hyperopt[ATPE]         # For Adaptive TPE algorithm
```

### Core Dependencies

| Dependency | Purpose |
|------------|---------|
| NumPy | Numerical operations |
| SciPy | Scientific computing |
| NetworkX | Graph manipulation for Pyll |
| tqdm | Progress bars |
| cloudpickle | Object serialization |

### Optional Dependencies

| Component | Dependencies |
|-----------|--------------|
| SparkTrials | pyspark, py4j |
| MongoTrials | pymongo |
| ATPE | lightgbm, scikit-learn |

Sources: [setup.py:50-62]()

## System Architecture

The following diagram shows how the major components of Hyperopt interact:

```mermaid
graph TD
    subgraph "Hyperopt System Architecture"
        User["User Code"] --> fmin["fmin()"]
        
        fmin --> Domain["Domain"]
        fmin --> Trials["Trials"]
        fmin --> Algo["Algorithm"]
        
        Domain --> Space["Search Space"]
        Domain --> Objective["Objective Function"]
        
        Space --> hp["hp.* Distributions"]
        hp --> pyll["Pyll Expressions"]
        
        Algo --> tpe["tpe.suggest()"]
        Algo --> rand["rand.suggest()"]
        Algo --> anneal["anneal.suggest()"]
        Algo --> atpe["atpe.suggest()"]
        
        Trials --> Results["Trial Results"]
        Trials --> Status["Trial Status"]
        
        Trials --> BaseTrials["Trials (Serial)"]
        Trials --> MongoTrials["MongoTrials (Distributed)"]
        Trials --> SparkTrials["SparkTrials (Parallel)"]
    end
```

Sources: [hyperopt/__init__.py:1-41]()

## Integration Capabilities

Hyperopt is designed to integrate with various machine learning frameworks and computing environments:

- **Machine Learning Libraries**: Compatible with scikit-learn, TensorFlow, PyTorch, and other ML frameworks
- **Distributed Computing**: MongoDB for distributed optimization across machines
- **Parallel Computing**: Apache Spark for parallel evaluation on clusters
- **Command Line Tools**: Includes utilities for command-line operation

For MongoDB-based distribution, a worker process can be started using the `hyperopt-mongo-worker` command-line tool.

Sources: [setup.py:14](), [setup.py:59-62]()

## Summary

Hyperopt provides a comprehensive framework for hyperparameter optimization with:

1. A flexible search space definition system
2. Multiple optimization algorithms with different strengths
3. Scalable execution from single-machine to distributed clusters
4. Integration capabilities with popular machine learning tools

The subsequent pages in this wiki will delve into specific components and provide detailed guidance on using Hyperopt effectively for various optimization scenarios.

---

# Page: Core Optimization Process

# Core Optimization Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/early_stop.py](hyperopt/early_stop.py)
- [hyperopt/fmin.py](hyperopt/fmin.py)
- [hyperopt/ipy.py](hyperopt/ipy.py)
- [hyperopt/rand.py](hyperopt/rand.py)
- [hyperopt/tests/test_base.py](hyperopt/tests/test_base.py)
- [hyperopt/vectorize.py](hyperopt/vectorize.py)

</details>



This document describes the central optimization workflow in Hyperopt, explaining how the library conducts hyperparameter optimization from initiation to completion. It covers the main optimization function (`fmin`), the search execution mechanism (`FMinIter`), and how trials are generated, evaluated, and tracked. For information about specific search algorithms, see [Optimization Algorithms](#3), and for details on search space definition, see [Search Space Definition](#2.1).

## Overview of the Optimization Process

Hyperopt's core optimization process revolves around efficiently exploring a hyperparameter search space to minimize an objective function. The system iteratively suggests parameter configurations, evaluates them, and uses the results to guide future suggestions until reaching a stopping condition (maximum evaluations, timeout, or early stopping criteria).

The optimization process follows these key steps:
1. Define the search space and objective function
2. Initialize the optimization environment
3. Generate trial parameter suggestions using a search algorithm
4. Evaluate the objective function with these parameters
5. Record results and update the trials database
6. Check stopping criteria and repeat if necessary
7. Return the best configuration found

Sources: [hyperopt/fmin.py:365-594]()

## The Optimization Flow

```mermaid
sequenceDiagram
    participant User
    participant fmin as "fmin()"
    participant FMinIter as "FMinIter"
    participant Algorithm as "Search Algorithm"
    participant Domain
    participant Trials
    
    User->>fmin: Call with fn, space, algo, trials
    fmin->>Domain: Create Domain(fn, space)
    fmin->>FMinIter: Create FMinIter(algo, domain, trials)
    fmin->>FMinIter: exhaust()
    
    loop Until max_evals or other stopping criteria
        FMinIter->>Algorithm: Request new trials
        Algorithm->>Trials: Query history
        Algorithm-->>FMinIter: Return new trial suggestions
        
        alt Asynchronous execution
            FMinIter->>Trials: Insert trial docs
            FMinIter->>FMinIter: block_until_done()
        else Synchronous execution
            FMinIter->>FMinIter: serial_evaluate()
        end
        
        FMinIter->>Domain: Evaluate objective function
        Domain-->>FMinIter: Return loss values
        
        FMinIter->>Trials: Update with results
        FMinIter->>FMinIter: Check stopping conditions
    end
    
    FMinIter-->>fmin: Return control
    fmin-->>User: Return best parameters
```

Diagram: Core Optimization Flow

Sources: [hyperopt/fmin.py:109-362](), [hyperopt/fmin.py:365-594]()

## The `fmin` Function - Main Entry Point

The `fmin` function is the primary interface for users to perform hyperparameter optimization. It coordinates the entire optimization process by setting up the required components and managing the workflow.

### Function Signature and Parameters

```python
def fmin(fn, space, algo=None, max_evals=None, timeout=None, loss_threshold=None, 
         trials=None, rstate=None, allow_trials_fmin=True, pass_expr_memo_ctrl=None,
         catch_eval_exceptions=False, verbose=True, return_argmin=True,
         points_to_evaluate=None, max_queue_len=1, show_progressbar=True,
         early_stop_fn=None, trials_save_file="")
```

Key parameters:
- `fn`: The objective function to minimize
- `space`: The hyperparameter search space
- `algo`: The search algorithm (defaults to TPE)
- `max_evals`: Maximum number of evaluations allowed
- `timeout`: Time limit in seconds
- `trials`: Storage for evaluation results
- `early_stop_fn`: Function to determine if optimization should terminate early

Sources: [hyperopt/fmin.py:365-501]()

### Internal Flow of `fmin`

1. **Parameter Initialization**: Sets default values for unspecified parameters
2. **Domain Creation**: Creates a `Domain` object encapsulating the objective function and search space
3. **FMinIter Creation**: Creates a `FMinIter` object to conduct the search
4. **Search Execution**: Calls `exhaust()` on the `FMinIter` to run the optimization
5. **Result Extraction**: Retrieves and returns the best parameters found

Sources: [hyperopt/fmin.py:502-594]()

## The `FMinIter` Class - Search Conductor

The `FMinIter` class is responsible for actually conducting the hyperparameter search. It manages the trial generation, evaluation, and result tracking.

```mermaid
classDiagram
    class FMinIter {
        +algo
        +domain
        +trials
        +max_evals
        +timeout
        +loss_threshold
        +asynchronous
        +early_stop_fn
        +serial_evaluate()
        +block_until_done()
        +run()
        +exhaust()
    }
    
    FMinIter -- Domain: uses
    FMinIter -- Trials: updates
    FMinIter -- "Search Algorithm": calls
```

Diagram: FMinIter Class Structure

Sources: [hyperopt/fmin.py:109-362]()

### Key Methods in `FMinIter`

1. **`run(N, block_until_done)`**: Runs the algorithm to generate N new trials, updates the trials object, and optionally waits for all jobs to complete
2. **`serial_evaluate()`**: Evaluates pending trials sequentially (used in synchronous mode)
3. **`block_until_done()`**: Waits for all running trials to complete (used in asynchronous mode)
4. **`exhaust()`**: Runs the optimization until reaching the maximum number of evaluations

Sources: [hyperopt/fmin.py:225-362]()

### Trial Generation and Evaluation Flow

```mermaid
flowchart TD
    A["FMinIter.run()"] --> B["Get new trial ids"]
    B --> C["Call search algo to suggest parameters"]
    C --> D["Insert new trials into trials object"]
    
    D --> E{"Asynchronous?"}
    E -->|Yes| F["Add to queue for workers"]
    E -->|No| G["FMinIter.serial_evaluate()"]
    
    G --> H["Update trial state to RUNNING"]
    H --> I["Evaluate objective function via domain"]
    I --> J["Update trial state to DONE or ERROR"]
    J --> K["Store result in trial"]
    
    F --> L["block_until_done()"]
    K --> M["Check early stopping"]
    L --> M
    
    M -->|Continue| A
    M -->|Stop| N["Return best parameters"]
```

Diagram: Trial Generation and Evaluation Flow

Sources: [hyperopt/fmin.py:165-195](), [hyperopt/fmin.py:225-337]()

## Synchronous vs. Asynchronous Execution

Hyperopt supports both synchronous and asynchronous execution modes, which determine how trials are evaluated.

### Synchronous Execution

In synchronous mode, trials are evaluated sequentially by the `serial_evaluate()` method. This is the default mode when using standard `Trials` objects.

Key characteristics:
- Trials are evaluated one after another
- Simple implementation, no external dependencies
- More predictable behavior and easier debugging
- Limited to resources of a single machine

Sources: [hyperopt/fmin.py:165-195]()

### Asynchronous Execution

In asynchronous mode, multiple trials can be evaluated concurrently. This mode is used with specialized `Trials` subclasses like `MongoTrials` or `SparkTrials`.

Key characteristics:
- Multiple trials can be evaluated in parallel
- Requires a mechanism for distributing work (MongoDB, Spark, etc.)
- Better utilization of available computing resources
- More complex setup and potential for race conditions

The mode is determined by the `asynchronous` attribute of the `Trials` object or can be explicitly specified when creating `FMinIter`.

Sources: [hyperopt/fmin.py:206-224](), [hyperopt/ipy.py:32-213]()

## Trial States and Management

Trials in Hyperopt progress through various states during the optimization process.

| State | Description |
|-------|-------------|
| `JOB_STATE_NEW` | Trial has been created but not yet started |
| `JOB_STATE_RUNNING` | Trial is currently being evaluated |
| `JOB_STATE_DONE` | Trial has completed successfully |
| `JOB_STATE_ERROR` | Trial evaluation resulted in an error |

The core optimization process manages these state transitions:
1. The algorithm suggests new trials (initially in `NEW` state)
2. Trials move to `RUNNING` state when evaluation begins
3. After evaluation, trials move to either `DONE` or `ERROR` state
4. The `trials` object maintains a record of all trials and their states

Sources: [hyperopt/fmin.py:165-195](), [hyperopt/tests/test_base.py:1-67]()

## Early Stopping and Optimization Control

Hyperopt provides several mechanisms to control and potentially stop the optimization process early:

1. **Maximum evaluations**: Simple limit on the number of function evaluations
2. **Timeout**: Time-based limit on the optimization process
3. **Loss threshold**: Stops when a loss below a specified threshold is achieved
4. **Custom early stopping function**: User-provided function to determine when to stop

The `early_stop_fn` parameter allows for custom stopping logic, such as stopping after a certain number of iterations without improvement.

```python
# Example of built-in early stopping function
early_stop_fn = no_progress_loss(iteration_stop_count=20, percent_increase=0.0)
```

Sources: [hyperopt/fmin.py:254-261](), [hyperopt/early_stop.py:6-46]()

## Integration with Search Algorithms

The core optimization process is algorithm-agnostic, allowing it to work with any search algorithm that implements the required interface.

```mermaid
flowchart LR
    subgraph "Core Process"
        fmin["fmin()"]
        FMinIter["FMinIter"]
    end
    
    subgraph "Search Algorithms"
        tpe["tpe.suggest()"]
        random["rand.suggest()"]
        anneal["anneal.suggest()"]
        atpe["atpe.suggest()"]
    end
    
    fmin --> FMinIter
    FMinIter --> tpe
    FMinIter --> random
    FMinIter --> anneal
    FMinIter --> atpe
```

Diagram: Algorithm Integration

The search algorithm must implement a `suggest` function with this signature:
```python
def suggest(new_ids, domain, trials, seed):
    # Generate new trials
    # Return trial documents
```

Algorithm implementations can be found in separate modules:
- Random search: `rand.suggest`
- TPE (Tree-of-Parzen-Estimators): `tpe.suggest`
- Simulated Annealing: `anneal.suggest`
- Adaptive TPE: `atpe.suggest`

The default algorithm is TPE if none is specified.

Sources: [hyperopt/rand.py:15-37](), [hyperopt/fmin.py:502-504]()

## Performance Considerations

The core optimization process includes several features to optimize performance:

1. **Progressive trial generation**: Generates trials in batches rather than all at once
2. **Queue length control**: The `max_queue_len` parameter limits the number of pending trials
3. **Result caching**: Keeps track of evaluated trials to avoid duplicate calculations
4. **Checkpointing**: The `trials_save_file` parameter enables saving and resuming optimization

These features help manage computational resources and enable efficient search, especially in distributed environments.

Sources: [hyperopt/fmin.py:225-337](), [hyperopt/fmin.py:298-300]()

## Technical Implementation Details

The core optimization process relies on several lower-level components:

1. **Pyll Expression System**: Used to represent and manipulate the search space
2. **Vectorization**: Enables efficient batch processing of trials
3. **Result Conversion**: Transforms raw evaluation results into the appropriate format
4. **Space Evaluation**: Converts hyperparameter assignments to concrete values

The `space_eval` function is particularly important for interpreting the results:

```python
def space_eval(space, hp_assignment):
    """Compute a point in a search space from a hyperparameter assignment."""
    # Implementation details
```

Sources: [hyperopt/fmin.py:597-615](), [hyperopt/vectorize.py:121-434]()

## Conclusion

The core optimization process in Hyperopt provides a flexible and efficient framework for hyperparameter optimization. It abstracts away many of the complexities of search space exploration, trial management, and result tracking, allowing users to focus on defining their objective function and search space. The modular design supports both simple use cases on a single machine and complex distributed optimization scenarios across clusters.

---

# Page: Search Space Definition

# Search Space Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/hp.py](hyperopt/hp.py)
- [hyperopt/plotting.py](hyperopt/plotting.py)
- [hyperopt/pyll_utils.py](hyperopt/pyll_utils.py)

</details>



## Purpose and Scope

This document explains how to define search spaces for hyperparameter optimization in Hyperopt. A search space specifies the parameters to optimize and their possible values. This page covers the available hyperparameter types, how to define simple and nested search spaces, and the underlying mechanisms that power the search space system.

For information about how trials are managed during optimization, see [Trials Management](#2.2). For details on optimization algorithms that search through these spaces, see [Optimization Algorithms](#3).

## Overview of Search Space Definition in Hyperopt

Search space definition is a core component of Hyperopt's optimization process. When using Hyperopt, you define a search space that specifies which hyperparameters to optimize and their possible values. The optimization algorithms then sample from this space according to their search strategies.

```mermaid
graph TD
    subgraph "User-Defined Search Space"
        A["Objective Function"]
        B["Search Space Definition\n(using hp.* functions)"]
    end
    
    subgraph "Hyperopt Internal Representation"
        C["Pyll Expression Graph"]
        D["Hyperopt_param Nodes"]
    end
    
    subgraph "Optimization Process"
        E["Search Algorithm\n(TPE, Random, etc.)"]
        F["Trials Database"]
        G["Parameter Sampling"]
    end
    
    B --> C
    C --> D
    D --> G
    G --> E
    E --> F
    F --> E
```

Sources: [hyperopt/pyll_utils.py:40-180](). [hyperopt/hp.py:1-21]()

## Hyperparameter Distribution Types

Hyperopt provides various distribution types for defining your search space. These are accessible through the `hp` module.

```mermaid
graph TD
    subgraph "Hyperparameter Types"
        subgraph "Categorical"
            choice["hp.choice()"]
            pchoice["hp.pchoice()"]
            randint["hp.randint()"]
        end
        
        subgraph "Continuous Uniform"
            uniform["hp.uniform()"]
            loguniform["hp.loguniform()"]
            uniformint["hp.uniformint()"]
        end
        
        subgraph "Quantized Uniform"
            quniform["hp.quniform()"]
            qloguniform["hp.qloguniform()"]
        end
        
        subgraph "Normal Distributions"
            normal["hp.normal()"]
            lognormal["hp.lognormal()"]
            qnormal["hp.qnormal()"]
            qlognormal["hp.qlognormal()"]
        end
    end
```

Sources: [hyperopt/hp.py:7-20](), [hyperopt/pyll_utils.py:57-126]()

### Distribution Functions Reference

Each hyperparameter function takes a string label as its first argument, followed by distribution-specific parameters:

| Function | Description | Parameters |
|----------|-------------|------------|
| `hp.choice(label, options)` | Returns one of the options | `options`: List of options to choose from |
| `hp.pchoice(label, p_options)` | Probabilistic choice | `p_options`: List of (probability, option) pairs |
| `hp.randint(label, upper)` | Random integer | `upper`: Upper bound of the interval (exclusive) |
| `hp.uniform(label, low, high)` | Uniformly distributed value | `low`, `high`: Bounds of the distribution |
| `hp.uniformint(label, low, high)` | Uniformly distributed integer | `low`, `high`: Bounds of the distribution |
| `hp.quniform(label, low, high, q)` | Quantized uniform, rounded to q precision | `low`, `high`: Bounds, `q`: Quantization factor |
| `hp.loguniform(label, low, high)` | Log-uniform distribution (exp(uniform(low, high))) | `low`, `high`: Log space bounds |
| `hp.qloguniform(label, low, high, q)` | Quantized log-uniform | `low`, `high`: Log space bounds, `q`: Quantization factor |
| `hp.normal(label, mu, sigma)` | Normal distribution | `mu`: Mean, `sigma`: Standard deviation |
| `hp.qnormal(label, mu, sigma, q)` | Quantized normal | `mu`: Mean, `sigma`: Standard deviation, `q`: Quantization factor |
| `hp.lognormal(label, mu, sigma)` | Log-normal distribution | `mu`, `sigma`: Mean and standard deviation in log space |
| `hp.qlognormal(label, mu, sigma, q)` | Quantized log-normal | `mu`, `sigma`: Parameters in log space, `q`: Quantization factor |

Sources: [hyperopt/pyll_utils.py:57-126]()

## Basic Usage

To define a search space in Hyperopt, import the `hp` module and use its functions to specify the parameters and their distributions.

```python
from hyperopt import hp

space = {
    'learning_rate': hp.loguniform('learning_rate', -5, 0),    # From exp(-5) to exp(0)
    'max_depth': hp.uniformint('max_depth', 1, 10),           # Integer from 1 to 9
    'activation': hp.choice('activation', ['relu', 'sigmoid', 'tanh'])
}
```

Each hyperparameter requires a unique string label (e.g., 'learning_rate') which Hyperopt uses to track and report results.

Sources: [hyperopt/hp.py:1-21]()

## Nested and Conditional Spaces

One of Hyperopt's powerful features is the ability to define conditional parameters that depend on other parameters.

```python
space = {
    'model_type': hp.choice('model_type', [
        {
            'type': 'linear',
            'C': hp.uniform('linear_C', 0, 10)
        },
        {
            'type': 'svm',
            'C': hp.uniform('svm_C', 0, 10),
            'kernel': hp.choice('svm_kernel', ['linear', 'rbf'])
        }
    ])
}
```

In this example, the parameters available depend on which model type is selected.

Sources: [hyperopt/pyll_utils.py:134-180](), [hyperopt/pyll_utils.py:57-66]()

## Under the Hood: How Search Spaces Work

Understanding how Hyperopt represents search spaces internally can help with creating more complex spaces.

```mermaid
graph LR
    subgraph "User API Layer"
        hp["hp.* Functions"]
    end
    
    subgraph "Intermediate Representation"
        hyperopt_param["hyperopt_param Node"]
        pyll["Pyll Expression System"]
    end
    
    subgraph "Optimization Layer"
        algo["Search Algorithm"]
        sampling["Parameter Sampling"]
    end
    
    hp --> hyperopt_param
    hyperopt_param --> pyll
    pyll --> sampling
    sampling --> algo
```

Each call to an `hp.*` function creates a `hyperopt_param` node in a Pyll expression graph, which wraps the actual distribution. The search algorithm interacts with this graph to generate and evaluate parameter values.

Sources: [hyperopt/pyll_utils.py:46-54](), [hyperopt/pyll_utils.py:156-208]()

### Search Space Representation

When you define a search space, Hyperopt:

1. Creates a Pyll expression graph for each parameter
2. Wraps each stochastic node with a `hyperopt_param` node
3. For conditional parameters, uses `switch` nodes to create decision logic
4. Tracks which parameters are active under which conditions

```mermaid
graph TD
    subgraph "hp.choice Example"
        choice_call["hp.choice('model', ['linear', 'svm'])"]
        hyperopt_param["hyperopt_param('model', randint(2))"]
        switch["switch(idx, 'linear', 'svm')"]
    end
    
    choice_call --> hyperopt_param
    hyperopt_param --> switch
```

Sources: [hyperopt/pyll_utils.py:57-66](), [hyperopt/pyll_utils.py:156-180]()

## Best Practices

### Parameter Naming

Use unique and descriptive labels for each hyperparameter. Hyperopt uses these labels to track and report results.

If you're creating nested spaces with conditional parameters, ensure each parameter has a unique label even across different branches:

```python
# Good - unique labels
space = hp.choice('model_type', [
    {'type': 'linear', 'C': hp.uniform('linear_C', 0, 10)},
    {'type': 'svm', 'C': hp.uniform('svm_C', 0, 10)}
])

# Bad - duplicate label 'C' could cause errors
space = hp.choice('model_type', [
    {'type': 'linear', 'C': hp.uniform('C', 0, 10)},
    {'type': 'svm', 'C': hp.uniform('C', 0, 10)}
])
```

Sources: [hyperopt/pyll_utils.py:168-172]()

### Distribution Selection

- Use `hp.uniform` for parameters where all values in a range are equally important
- Use `hp.loguniform` for scale parameters (learning rates, regularization) where orders of magnitude matter
- Use `hp.normal`/`hp.lognormal` when you have prior knowledge about parameter distribution
- Use quantized versions (`hp.quniform`, etc.) for parameters that need to be rounded or discretized
- Use `hp.choice` for categorical parameters or to create conditional spaces

### Search Space Size Considerations

Carefully consider the size of your search space. Very large spaces can be difficult to optimize effectively:

- Try to set reasonable bounds on continuous parameters
- Avoid unnecessary nesting or conditional parameters if they're not needed
- Consider starting with a smaller search space and expanding as needed

## Validation and Error Prevention

Hyperopt includes validation for parameter definitions:

1. Labels must be strings
2. Range distributions require that the low bound is less than the high bound
3. Duplicate labels will raise a `DuplicateLabel` exception

These validations help prevent common errors when defining search spaces.

Sources: [hyperopt/pyll_utils.py:8-38](), [hyperopt/pyll_utils.py:168-172]()

## Conclusion

Search space definition is a fundamental part of using Hyperopt. By understanding the available distributions and how to create nested and conditional spaces, you can effectively define complex hyperparameter spaces for your machine learning models.

For information on how to use these search spaces with optimization algorithms, see [Optimization Algorithms](#3). To understand how trial results are stored and analyzed, see [Trials Management](#2.2).

---

# Page: Trials Management

# Trials Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/tests/test_base.py](hyperopt/tests/test_base.py)
- [hyperopt/vectorize.py](hyperopt/vectorize.py)

</details>



This document explains how Hyperopt manages, stores, tracks, and analyzes trial results during the hyperparameter optimization process. The Trials system serves as the central record-keeping mechanism for tracking the progress and outcomes of optimization runs. For information about the overall optimization process, see [Core Optimization Process](#2).

## What are Trials?

In Hyperopt, a "trial" represents a single evaluation of the objective function with a specific set of hyperparameters. The `Trials` class manages collections of these evaluations, providing storage, retrieval, and analysis capabilities that are essential for the optimization process.

```mermaid
graph TD
    subgraph "Trials System Context"
        fmin["fmin()"]
        Trials["Trials Class"]
        Algo["Search Algorithm"]
        ObjFn["Objective Function"]
        
        fmin -->|"1. Requests suggestion"| Algo
        Algo -->|"2. Queries history"| Trials
        Algo -->|"3. Suggests parameters"| fmin
        fmin -->|"4. Evaluates with parameters"| ObjFn
        ObjFn -->|"5. Returns loss"| fmin
        fmin -->|"6. Stores result"| Trials
    end
```

Sources: [hyperopt/tests/test_base.py:136-221]()

## Trial Document Structure

Each trial is represented as a document with a specific structure. This document maintains all the information about a trial, including its parameters, results, and state.

```mermaid
classDiagram
    class TrialDocument {
        tid: int or str
        result: dict
        spec: dict
        misc: dict
        state: enum
        owner: str
        version: int
        book_time: datetime
        refresh_time: datetime
        exp_key: str
    }
    
    class ResultDict {
        status: str
        loss: float
        ...other optional fields...
    }
    
    class MiscDict {
        tid: int or str
        cmd: tuple
        idxs: dict
        vals: dict
    }
    
    TrialDocument -- ResultDict: contains
    TrialDocument -- MiscDict: contains
```

### Key Components of a Trial Document

| Field | Description | Required |
|-------|-------------|----------|
| `tid` | Trial ID, a unique identifier | Yes |
| `result` | Contains status (e.g., "ok") and possibly loss value | Yes |
| `spec` | Parameters used for this trial | Yes |
| `misc` | Contains mappings between parameter indices and values | Yes |
| `state` | Current state of the trial (e.g., NEW, DONE) | Yes |
| `owner` | Identifies who owns the trial (used for distributed execution) | Yes |
| `version` | Version number for the trial document | Yes |
| `book_time` | When the trial was started | Yes |
| `refresh_time` | When the trial was last updated | Yes |
| `exp_key` | Experiment key for grouping related trials | Yes |

The `misc` field is particularly important as it contains the `idxs` and `vals` dictionaries that map parameter names to their sampled values.

Sources: [hyperopt/tests/test_base.py:8-10](), [hyperopt/tests/test_base.py:46-66]()

## The Trials Class

The `Trials` class is the core data structure for managing trial documents. It provides methods for creating, storing, and retrieving trial information.

```mermaid
classDiagram
    class Trials {
        specs: list
        results: list
        miscs: list
        insert_trial_doc(doc)
        insert_trial_docs(docs)
        refresh()
        new_trial_docs(ids, specs, results, miscs)
        best_trial
    }
```

### Key Methods and Properties

| Method/Property | Description |
|----------------|-------------|
| `insert_trial_doc(doc)` | Inserts a single trial document |
| `insert_trial_docs(docs)` | Inserts multiple trial documents |
| `refresh()` | Updates the trials object with the latest data |
| `new_trial_docs(ids, specs, results, miscs)` | Creates new trial documents |
| `best_trial` | Property that returns the trial with the lowest loss value |

Sources: [hyperopt/tests/test_base.py:136-221]()

## Trial Lifecycle

The lifecycle of a trial in Hyperopt involves several stages, from creation to evaluation to analysis.

```mermaid
stateDiagram-v2
    [*] --> "JOB_STATE_NEW"
    "JOB_STATE_NEW" --> "JOB_STATE_DONE": Evaluation completed
    "JOB_STATE_NEW" --> "JOB_STATE_ERROR": Error occurred
    "JOB_STATE_DONE" --> [*]
    "JOB_STATE_ERROR" --> [*]
```

### Creating and Inserting Trials

Trials are typically created through the `new_trial_docs` method, which generates properly structured trial documents. These documents are then inserted into the trials object using `insert_trial_doc` or `insert_trial_docs`.

The insertion of a trial document doesn't immediately make it available in the trials object. The `refresh()` method must be called to update the internal lists (`specs`, `results`, `miscs`).

```python
# Create and insert trial docs
trials.insert_trial_docs(
    trials.new_trial_docs(
        ["id0", "id1"],
        [dict(a=1), dict(a=2)],
        [dict(status="new"), dict(status="new")],
        [
            dict(tid="id0", idxs={}, vals={}, cmd=None),
            dict(tid="id1", idxs={}, vals={}, cmd=None),
        ],
    )
)

# Refresh to make trials available
trials.refresh()
```

### Validating Trial Documents

Trial documents must contain certain keys to be considered valid. The `InvalidTrial` exception is raised if a required key is missing.

Required keys include all elements in `TRIAL_KEYS` for the root document and all elements in `TRIAL_MISC_KEYS` for the `misc` subdocument.

Sources: [hyperopt/tests/test_base.py:140-165]()

## Working with Trial Results

After trials have been evaluated, their results can be analyzed to guide further optimization.

### Finding the Best Trial

The `best_trial` property returns the trial with the lowest loss value. If no trials have valid losses (e.g., all are NaN), an `AllTrialsFailed` exception is raised.

```python
# Get the best trial
best = trials.best_trial

# Access the best trial's parameters
best_params = best['misc']['vals']
```

### Handling Failed Trials

Trials can fail for various reasons. A trial is considered failed if its result status is not "ok" or if its loss value is NaN. The `AllTrialsFailed` exception is raised when attempting to access `best_trial` if all trials have failed.

Sources: [hyperopt/tests/test_base.py:205-222]()

## Vectorized Trials Processing

For efficiency, Hyperopt includes mechanisms for vectorized processing of trials, which allows for batch operations on multiple trials simultaneously.

```mermaid
graph TD
    subgraph "Vectorized Trials"
        VH["VectorizeHelper"]
        idxs_map["idxs_map()"]
        idxs_take["idxs_take()"]
        
        VH -->|"builds"| idxs_map
        VH -->|"builds"| idxs_take
        idxs_map -->|"applies operations to multiple trials"| Results["Trial Results"]
        idxs_take -->|"extracts specific trial data"| Results
    end
```

The `VectorizeHelper` class converts expressions representing single trials into expressions for multiple trials. This is particularly useful for distributed and parallel execution environments.

Key functions in the vectorized processing system include:
- `idxs_map`: Applies a function across multiple trials
- `idxs_take`: Extracts values for specific trials from a larger set

Sources: [hyperopt/vectorize.py:99-108](), [hyperopt/vectorize.py:207-220]()

## Integration with Optimization Algorithms

The `Trials` object serves as the interface between the optimization algorithm and the history of evaluations. Search algorithms query the trials history to make intelligent decisions about what hyperparameters to try next.

```mermaid
sequenceDiagram
    participant F as fmin
    participant A as SearchAlgorithm
    participant T as Trials
    participant O as ObjectiveFunction
    
    F->>A: suggest(trials)
    A->>T: Query history
    A-->>F: Return new parameters
    F->>O: Evaluate function
    O-->>F: Return loss
    F->>T: Store result
    F->>F: Check stopping criteria
```

This feedback loop is central to Hyperopt's optimization process, with the `Trials` object serving as the persistent memory that allows the algorithm to learn from previous evaluations.

Sources: [hyperopt/tests/test_base.py:69-133]()

## SONification for MongoDB Storage

When using distributed execution with MongoDB, trial documents need to be converted to a format compatible with BSON (Binary JSON), which MongoDB uses for storage. The `SONify` function handles this conversion.

The function converts various data types including:
- NumPy arrays and scalars
- Python native types (int, float, list, etc.)
- Nested structures

This ensures that trial documents can be properly stored in and retrieved from MongoDB when using distributed execution.

Sources: [hyperopt/tests/test_base.py:224-253]()

## Summary

The Trials Management system in Hyperopt provides a comprehensive way to track, store, and analyze optimization trials. It serves as the historical record that search algorithms use to make intelligent decisions about hyperparameter selection. The system is designed to work with both local and distributed execution environments, providing flexibility for various use cases.

---

# Page: Optimization Algorithms

# Optimization Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/algobase.py](hyperopt/algobase.py)
- [hyperopt/anneal.py](hyperopt/anneal.py)
- [hyperopt/tests/unit/test_criteria.py](hyperopt/tests/unit/test_criteria.py)
- [hyperopt/tests/unit/test_domains.py](hyperopt/tests/unit/test_domains.py)
- [hyperopt/tests/unit/test_rdists.py](hyperopt/tests/unit/test_rdists.py)
- [hyperopt/tests/unit/test_tpe.py](hyperopt/tests/unit/test_tpe.py)
- [hyperopt/tpe.py](hyperopt/tpe.py)

</details>



This document provides a comprehensive overview of the optimization algorithms available in Hyperopt. These algorithms are responsible for intelligently exploring the search space to find optimal hyperparameter configurations. For information about how to define search spaces, see [Search Space Definition](#2.1), and for details on how trials are tracked, see [Trials Management](#2.2).

## Algorithm Selection Overview

Hyperopt provides several optimization algorithms with different characteristics, each making different trade-offs between exploration (trying new areas of the search space) and exploitation (refining promising areas). The algorithm is specified as an argument to `fmin`.

```python
from hyperopt import fmin, tpe, rand, anneal

# Using TPE algorithm (default)
fmin(fn, space, algo=tpe.suggest, max_evals=100)

# Using Random Search
fmin(fn, space, algo=rand.suggest, max_evals=100)

# Using Simulated Annealing
fmin(fn, space, algo=anneal.suggest, max_evals=100)
```

Sources: [hyperopt/tpe.py:829-956](), [hyperopt/anneal.py:386-392]()

## Algorithm Comparison

The following diagram shows the key characteristics of the different optimization algorithms in Hyperopt, positioned along the exploration-exploitation spectrum:

```mermaid
flowchart LR
    subgraph "Spectrum"
        direction LR
        expl["Exploration"]
        expl_exp["Exploration-Exploitation Balance"]
        expl ----> expl_exp
    end
    
    subgraph "Algorithms"
        randSearch["rand.suggest\nRandom Search"]
        annealing["anneal.suggest\nSimulated Annealing"]
        tpe["tpe.suggest\nTree-structured Parzen Estimator"]
        atpe["atpe.suggest\nAdaptive TPE"]
    end
    
    randSearch -..-> expl
    annealing -..-> expl_exp
    tpe -..-> expl_exp
    atpe -..-> expl_exp
    
    classDef default fill:white,stroke:black
    classDef spectrum fill:white,stroke:black,stroke-dasharray: 5 5
    class Spectrum spectrum
```

Sources: [hyperopt/tpe.py:2-23](), [hyperopt/anneal.py:1-11]()

### Algorithm Characteristics Comparison

| Algorithm | Type | Exploration-Exploitation Balance | Use Case | Key Parameters |
|-----------|------|----------------------------------|----------|----------------|
| Random Search | Non-adaptive | Highest exploration | Baseline comparison, initial evaluation | None |
| Simulated Annealing | Local search | Gradually shifts from exploration to exploitation | Smooth response surfaces | `avg_best_idx`, `shrink_coef` |
| TPE | Bayesian model-based | Adaptive balance based on observed values | General-purpose, works well for many problems | `gamma`, `prior_weight`, `n_EI_candidates` |
| Adaptive TPE | Bayesian meta-model | Self-tuning parameters | Complex problems requiring parameter adaptation | (Implementation-specific) |

Sources: [hyperopt/tpe.py:780-792](), [hyperopt/anneal.py:95-109]()

## Tree-structured Parzen Estimator (TPE)

The Tree-structured Parzen Estimator (TPE) is Hyperopt's default and most sophisticated algorithm. It is a Bayesian optimization approach that models the probability of good and bad outcomes to guide the search process.

### TPE Algorithm Flow

```mermaid
sequenceDiagram
    participant A as "TPE Algorithm"
    participant P as "Parzen Estimator Models"
    participant E as "Expected Improvement (EI)"
    participant T as "Trials Database"
    
    Note over A: tpe.suggest function called
    A->>T: Query historical trials
    alt Less than n_startup_jobs trials
        A->>A: Fall back to random search
    else More than n_startup_jobs trials
        A->>P: Split trials into good/bad using gamma threshold
        P->>P: Create density model l(x) for good trials
        P->>P: Create density model g(x) for bad trials
        A->>E: Generate n_EI_candidates random points
        E->>E: For each point, compute EI = l(x)/g(x)
        E->>A: Return point with highest EI
    end
    A->>T: Return best candidate
```

Sources: [hyperopt/tpe.py:829-956](), [hyperopt/tpe.py:307-364](), [hyperopt/tpe.py:393-458]()

### TPE Implementation Details

TPE builds probability models of the likelihood of good results (`l(x)`) and bad results (`g(x)`), and uses the ratio `l(x)/g(x)` as a proxy for expected improvement (EI). The key steps in the algorithm are:

1. **Split previous trials**: Divide past observations into "good" and "bad" groups based on their performance, using a threshold determined by the `gamma` parameter
2. **Build models**: Create Gaussian mixture models for both groups using the `adaptive_parzen_normal` function
3. **Generate and score candidates**: Sample multiple candidate points and score them using the ratio of likelihoods
4. **Return the best point**: Choose the candidate with the highest expected improvement score

Sources: [hyperopt/tpe.py:615-638](), [hyperopt/tpe.py:653-739]()

### Key TPE Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `gamma` | 0.25 | Determines the percentage of trials classified as "good" (used to set the threshold) |
| `prior_weight` | 1.0 | Controls the influence of the prior distribution in Parzen estimation |
| `n_EI_candidates` | 24 | Number of random candidates to evaluate for expected improvement |
| `n_startup_jobs` | 20 | Number of initial random trials before using TPE modeling |

Sources: [hyperopt/tpe.py:780-792]()

### TPE Data Flow

```mermaid
flowchart TD
    Trial["Trial Results"] --> Split["ap_split_trials\nSplit into good/bad"]
    Split --> Good["Good Trials (below gamma)"]
    Split --> Bad["Bad Trials (above gamma)"]
    
    Good --> GMM1["adaptive_parzen_normal\nGaussian Mixture Model"]
    Bad --> GMM2["adaptive_parzen_normal\nGaussian Mixture Model"]
    
    GMM1 --> L["l(x): Good Model"]
    GMM2 --> G["g(x): Bad Model"]
    
    Candidates["Random Candidates"] --> EI["Expected Improvement\nComputation (l(x)/g(x))"]
    L --> EI
    G --> EI
    
    EI --> BestPoint["Best Candidate"]
```

Sources: [hyperopt/tpe.py:615-638](), [hyperopt/tpe.py:393-458]()

## Simulated Annealing

Simulated Annealing is a simple but effective optimization algorithm that gradually narrows its search over time, similar to the physical process of annealing in metallurgy.

### Annealing Algorithm Behavior

```mermaid
flowchart LR
    Start["Initial Random\nSampling"] --> Select["Select Trial\nfrom Geometric\nDistribution"]
    Select --> Sample["Sample Around\nSelected Trial"]
    Sample --> Shrink["Shrink Sampling Width\nw = W/(1+T*shrink_coef)"]
    Shrink --> NextIter["Next Iteration"]
    NextIter --> Select
```

Sources: [hyperopt/anneal.py:37-93](), [hyperopt/anneal.py:130-139]()

### Annealing Implementation Details

The algorithm works by:

1. Selecting one of the previous best trials using a geometric distribution controlled by `avg_best_idx`
2. For each hyperparameter, sampling from a distribution centered around the value in the selected trial
3. Gradually reducing the sampling width as more trials are observed, controlled by `shrink_coef`
4. Using different sampling strategies for different types of hyperparameters (uniform, normal, categorical, etc.)

Sources: [hyperopt/anneal.py:173-383]()

### Key Annealing Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `avg_best_idx` | 2.0 | Controls the mean of the geometric distribution used to select which trial to explore around (lower values focus more on the best trials) |
| `shrink_coef` | 0.1 | Controls the rate at which the sampling neighborhood shrinks as more trials are executed (higher values cause faster focusing) |

Sources: [hyperopt/anneal.py:95-109]()

### Hyperparameter Adaptation in Annealing

For each type of hyperparameter, annealing uses a specific method to generate new values based on previous good trials:

```mermaid
flowchart TD
    ChooseTrial["Choose Trial Based on\navg_best_idx Parameter"] --> HyperType["Determine Hyperparameter Type"]
    
    HyperType --> Uniform["Uniform\nhp_uniform()"]
    HyperType --> Normal["Normal\nhp_normal()"]
    HyperType --> Cat["Categorical\nhp_categorical()"]
    HyperType --> Others["Other Types\n(lognormal, quniform, etc.)"]
    
    Uniform --> ShrinkU["Reduce Width Based on\nshrinking() Function"]
    Normal --> ShrinkN["Reduce Sigma Based on\nshrinking() Function"]
    Cat --> ShrinkC["Adjust Probabilities to\nPrefer Previous Values"]
    Others --> ShrinkO["Type-Specific\nShrinking Rules"]
    
    ShrinkU --> NewSample["Generate New Sample\nAround Previous Value"]
    ShrinkN --> NewSample
    ShrinkC --> NewSample
    ShrinkO --> NewSample
```

Sources: [hyperopt/anneal.py:173-383](), [hyperopt/anneal.py:219-272]()

## Algorithm Selection Guide

When choosing an optimization algorithm for your hyperparameter tuning problem, consider these guidelines:

| If you want... | Choose |
|----------------|--------|
| A simple baseline to compare other methods | Random Search |
| A general-purpose, powerful optimizer for most problems | TPE |
| To optimize a smooth function with a good exploitation phase | Simulated Annealing |
| An algorithm that automatically adjusts its own parameters | Adaptive TPE |
| To run very few evaluations (less than ~20) | Random Search |
| To handle high-dimensional search spaces | TPE |
| To run distributed optimization | Any, but TPE often works best |

Sources: [hyperopt/tpe.py:2-23](), [hyperopt/anneal.py:37-55]()

## Internals: Algorithm Architecture

Under the hood, all optimization algorithms in Hyperopt follow a similar architecture derived from the `SuggestAlgo` base class:

```mermaid
classDiagram
    class ExprEvaluator {
        +eval_nodes()
        +on_node()
        +set_in_memo()
    }
    
    class SuggestAlgo {
        +domain
        +trials
        +rng
        +__call__()
        +on_node_hyperparameter()
        +batch()
    }
    
    class AnnealingAlgo {
        +avg_best_idx
        +shrink_coef
        +shrinking()
        +choose_ltv()
        +hp_uniform()
        +hp_normal()
        +hp_categorical()
    }
    
    ExprEvaluator <|-- SuggestAlgo
    SuggestAlgo <|-- AnnealingAlgo
    
    note for SuggestAlgo "Main base class for all\noptimization algorithms"
    note for AnnealingAlgo "Implemented in anneal.py\nSimilar structure for TPE"
```

Sources: [hyperopt/algobase.py:17-217](), [hyperopt/algobase.py:211-255](), [hyperopt/anneal.py:37-93]()

The algorithm lifecycle follows these steps:

1. Initialization with the `domain`, `trials` history, and a random seed
2. When called, the algorithm evaluates the search space expression with custom handlers for hyperparameters
3. For each hyperparameter node, the algorithm calls its specialized function to generate a new value
4. The algorithm returns a complete set of hyperparameter values for a new trial

Sources: [hyperopt/algobase.py:211-255](), [hyperopt/anneal.py:386-392](), [hyperopt/tpe.py:829-956]()

## Advanced Usage and Extensions

Hyperopt's optimization algorithms can be extended or configured for advanced use cases:

### Custom Stopping Criteria

You can implement early stopping by using the `early_stop_fn` parameter in `fmin`:

```python
def my_stopping_criterion(trials):
    # Return True to stop, False to continue
    return len(trials) > 10 and trials.best_trial['result']['loss'] < 0.2

fmin(fn, space, algo=tpe.suggest, max_evals=100, early_stop_fn=my_stopping_criterion)
```

### Extending Algorithms

To create a custom optimization algorithm, you would typically:

1. Subclass `SuggestAlgo` from `hyperopt.algobase`
2. Implement the `on_node_hyperparameter` method to generate values for hyperparameters
3. Pass your algorithm's `suggest` function to `fmin`

Sources: [hyperopt/algobase.py:211-255]()

## Algorithm Performance Considerations

When using Hyperopt's optimization algorithms, keep these performance aspects in mind:

1. **Sample Efficiency**: TPE typically requires fewer function evaluations than Random Search or Simulated Annealing to find good results
2. **Computation Overhead**: TPE has more computational overhead per iteration than simpler algorithms
3. **Parallelism**: All algorithms support parallel and distributed evaluation of trials
4. **Warmup Phase**: TPE requires `n_startup_jobs` random trials before modeling begins
5. **Search Space**: The effectiveness of algorithms varies based on the structure and dimensionality of the search space

Sources: [hyperopt/tpe.py:780-792](), [hyperopt/tpe.py:829-901]()

---

# Page: Tree-structured Parzen Estimator (TPE)

# Tree-structured Parzen Estimator (TPE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/tests/unit/test_criteria.py](hyperopt/tests/unit/test_criteria.py)
- [hyperopt/tests/unit/test_domains.py](hyperopt/tests/unit/test_domains.py)
- [hyperopt/tests/unit/test_rdists.py](hyperopt/tests/unit/test_rdists.py)
- [hyperopt/tests/unit/test_tpe.py](hyperopt/tests/unit/test_tpe.py)
- [hyperopt/tpe.py](hyperopt/tpe.py)

</details>



## Introduction

The Tree-structured Parzen Estimator (TPE) is the primary Bayesian optimization algorithm in Hyperopt. It models the probability of hyperparameters conditional on their corresponding objective function values, enabling efficient exploration of complex hyperparameter spaces. TPE is more sample-efficient than random search and often outperforms other optimization methods when tuning non-trivial models with many hyperparameters.

For information about other optimization algorithms in Hyperopt, see [Optimization Algorithms](#3) and for comparison with other specific algorithms, see [Simulated Annealing](#3.3) and [Adaptive TPE](#3.2).

Sources: [hyperopt/tpe.py:1-4]()

## Algorithm Overview

TPE is a sequential model-based optimization (SMBO) algorithm that uses Bayesian optimization principles. Unlike Gaussian Process-based approaches that model P(y|x) directly (the probability of the loss given hyperparameters), TPE models P(x|y) (the probability of hyperparameters given the loss) and uses Bayes' rule to optimize the Expected Improvement (EI) acquisition function.

The key insight of TPE is to model P(x|y) using two separate density estimators:

1. l(x): A model of P(x|y < γ) - the density of hyperparameters that have led to "good" performance
2. g(x): A model of P(x|y ≥ γ) - the density of hyperparameters that have led to "poor" performance

Where γ is a quantile of the observed loss values (default is 15%).

The algorithm chooses hyperparameter values that maximize the ratio l(x)/g(x), which is proportional to the expected improvement.

```mermaid
flowchart TD
    subgraph "TPE Algorithm Core Concept"
        A["Historical Trials"] --> B["Split by Performance"]
        B --> C["Good Trials (y < γ)"]
        B --> D["Poor Trials (y ≥ γ)"]
        C --> E["Model l(x): P(x|y < γ)"]
        D --> F["Model g(x): P(x|y ≥ γ)"]
        E --> G["Choose x that maximizes l(x)/g(x)"]
        F --> G
        G --> H["Evaluate new trial"]
        H --> A
    end
```

Sources: [hyperopt/tpe.py:615-639](), [hyperopt/tpe.py:829-857]()

## Implementation Details

### Density Estimation

TPE uses kernel density estimation, specifically adaptive Parzen estimators, to model the probability distributions l(x) and g(x). The implementation supports different hyperparameter types (continuous, discrete, categorical) through specialized estimators.

```mermaid
classDiagram
    class suggest {
        Function that implements TPE algorithm
        Uses prior_weight, gamma, n_EI_candidates
        Returns next point to evaluate
    }
    
    class adaptive_parzen_normal {
        Creates Gaussian mixture model
        Takes observed values and prior parameters
        Returns weights, means, sigmas
    }
    
    class build_posterior {
        Clones posterior inference graph
        Replaces priors with posterior distributions
        Uses observations to adapt model
    }
    
    class ap_split_trials {
        Splits trials into good/bad based on loss
        Uses gamma threshold
        Returns below/above arrays
    }
    
    class adaptive_parzen_samplers {
        Dictionary mapping distribution types to sampler functions
        Includes uniform, normal, loguniform, categorical, etc.
    }
    
    suggest --> build_posterior
    build_posterior --> ap_split_trials
    build_posterior --> adaptive_parzen_samplers
    adaptive_parzen_samplers --> adaptive_parzen_normal
```

Sources: [hyperopt/tpe.py:309-367](), [hyperopt/tpe.py:393-459](), [hyperopt/tpe.py:615-639]()

### Handling Different Distribution Types

TPE supports a wide range of hyperparameter distributions through specialized adaptive Parzen samplers:

| Distribution Type | Sampler Function | Use Case |
|-------------------|------------------|----------|
| uniform | ap_uniform_sampler | Continuous parameters in a range |
| quniform | ap_quniform_sampler | Discrete parameters with uniform spacing |
| loguniform | ap_loguniform_sampler | Parameters spanning orders of magnitude |
| qloguniform | ap_qloguniform_sampler | Discrete parameters on a log scale |
| normal | ap_normal_sampler | Continuous parameters around a mean |
| qnormal | ap_qnormal_sampler | Discretized normally distributed parameters |
| lognormal | ap_loglognormal_sampler | Positive parameters with lognormal distribution |
| qlognormal | ap_qlognormal_sampler | Discretized lognormal parameters |
| randint | ap_randint_sampler | Integer parameters in a range |
| categorical | ap_categorical_sampler | Categorical choices |

Each sampler creates an appropriate probability model based on observed values and the prior distribution.

Sources: [hyperopt/tpe.py:476-607]()

### Gaussian Mixture Models

TPE extensively uses Gaussian Mixture Models (GMM) to represent complex probability distributions. These are implemented in specialized functions:

- `GMM1`: One-dimensional Gaussian Mixture Model 
- `LGMM1`: Mixture of Log-Normals for log-scale parameters

These models handle truncation (bounded parameters) and quantization (discrete parameters) appropriately.

Sources: [hyperopt/tpe.py:67-98](), [hyperopt/tpe.py:223-250]()

## Algorithm Workflow

The TPE algorithm follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant suggest as tpe.suggest
    participant build_post as build_posterior
    participant split as ap_split_trials
    participant samplers as adaptive_parzen_samplers
    
    User->>suggest: Call with domain, trials, rng
    
    opt Insufficient Trials
        suggest->>User: Fall back to random search
    end
    
    suggest->>build_post: Pass domain and observations
    build_post->>split: Split observations by loss
    split-->>build_post: Return good/bad trial data
    
    loop For each hyperparameter
        build_post->>samplers: Create distributions l(x) and g(x)
        samplers-->>build_post: Return distribution models
    end
    
    build_post->>build_post: Compare l(x)/g(x) ratios
    build_post-->>suggest: Return best candidates
    
    suggest->>suggest: Select hyperparameters with best EI
    suggest-->>User: Return new trial configuration
```

The key steps in the algorithm are:

1. Start by using random search for the first `n_startup_jobs` (default 20) trials
2. For each hyperparameter in the search space:
   - Split observed trials into "good" (below γ quantile) and "bad" (above γ quantile)
   - Fit l(x) model to "good" trials using adaptive Parzen estimator
   - Fit g(x) model to "bad" trials using adaptive Parzen estimator
3. Generate `n_EI_candidates` (default 24) random configurations
4. Score each candidate by the ratio l(x)/g(x)
5. Return the candidate with the highest score

Sources: [hyperopt/tpe.py:829-956](), [hyperopt/tpe.py:615-639]()

## Parameters and Configuration

The TPE algorithm behavior can be tuned with these key parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `gamma` | 0.25 | Quantile of observations to separate good (l(x)) from bad (g(x)) |
| `prior_weight` | 1.0 | Weight of prior vs. observations in density estimation |
| `n_startup_jobs` | 20 | Initial random trials before using TPE |
| `n_EI_candidates` | 24 | Number of random candidates to evaluate per iteration |
| `linear_forgetting` | 25 | Controls the weight of older trials (higher = more weight to recent trials) |

These parameters control the exploration-exploitation trade-off:

- Higher `gamma` means fewer points in l(x), leading to more exploration
- Higher `prior_weight` gives more influence to prior distributions, increasing exploration
- Higher `n_EI_candidates` provides more potential optima to choose from

Sources: [hyperopt/tpe.py:780-790](), [hyperopt/tpe.py:793-826](), [hyperopt/tpe.py:829-857]()

## Adaptive Parzen Estimators

TPE uses adaptive Parzen estimators to model probability distributions. These are kernel density estimators where each observation contributes a Gaussian kernel, with bandwidths automatically adjusted based on the data.

The core implementation is in the `adaptive_parzen_normal` function, which:

1. Takes a set of observed values, prior parameters, and linear forgetting factor
2. Computes adaptive kernel bandwidths based on the distances between points
3. Returns weights, means, and standard deviations for a Gaussian mixture

Key features include:

- Dynamic bandwidth selection based on point density
- Linear forgetting to prioritize recent observations
- Prior distributions to stabilize estimates with few observations
- Bounds on the minimum and maximum bandwidths

Sources: [hyperopt/tpe.py:393-459](), [hyperopt/tpe.py:373-386]()

## Expected Improvement Computation

TPE implicitly optimizes the Expected Improvement (EI) acquisition function by selecting points that maximize l(x)/g(x). This is mathematically equivalent to maximizing EI but computationally more efficient.

The implementation samples candidates from l(x) and selects the one with the highest ratio l(x)/g(x), which approximates:

$EI(x) \propto \frac{l(x)}{g(x)}$

This approach allows TPE to efficiently handle high-dimensional and complex search spaces without explicitly computing integrals.

Sources: [hyperopt/tpe.py:725-739](), [hyperopt/tpe.py:904-934]()

## Advantages and Limitations

### Advantages
- More efficient than random search, especially for high-dimensional spaces
- Adapts to the shape of the loss function
- Handles different types of hyperparameters (continuous, discrete, categorical)
- Works well with conditional spaces (where some parameters depend on others)
- Doesn't require derivatives of the objective function

### Limitations
- Requires more initial trials than some other methods
- May get stuck in local optima for very complex search spaces
- Less effective when the objective function is highly noisy
- Computationally more expensive than random search

## Usage Example

TPE is the default algorithm in Hyperopt. Here's how it's typically used:

```python
from hyperopt import fmin, tpe, hp, Trials

# Define a search space
space = {
    'x': hp.uniform('x', -5, 5),
    'y': hp.loguniform('y', np.log(0.01), np.log(1))
}

# Objective function
def objective(params):
    x, y = params['x'], params['y']
    return x**2 + y**2

# Run optimization with TPE
trials = Trials()
best = fmin(
    objective,
    space=space,
    algo=tpe.suggest,  # TPE algorithm
    max_evals=100,
    trials=trials
)
```

The main entry point to the TPE algorithm is the `suggest` function, which is passed to `fmin` as the `algo` parameter.

Sources: [hyperopt/tpe.py:829-956]()

## TPE in Hyperopt's Architecture

TPE is one of the key optimization algorithms in Hyperopt, integrated with the rest of the system as shown:

```mermaid
flowchart TD
    subgraph "Hyperopt System"
        fmin["fmin() - Main Optimization Driver"]
        domain["Domain - Search Space Definition"]
        trials["Trials - History Storage"]
        
        subgraph "Optimization Algorithms"
            tpe["tpe.suggest() - Tree-structured Parzen Estimator"]
            rand["rand.suggest() - Random Search"]
            anneal["anneal.suggest() - Simulated Annealing"]
        end
        
        subgraph "TPE Components"
            suggest["suggest() - Main TPE Algorithm"]
            build_posterior["build_posterior() - Creates Posterior Distributions"]
            adaptive_parzen["adaptive_parzen_normal() - Density Estimation"]
            ap_split["ap_split_trials() - Divides Good/Bad Trials"]
            samplers["adaptive_parzen_samplers - Specialized Estimators"]
        end
        
        fmin --> domain
        fmin --> trials
        fmin --> tpe
        
        tpe --> suggest
        suggest --> build_posterior
        build_posterior --> adaptive_parzen
        build_posterior --> ap_split
        build_posterior --> samplers
        samplers --> adaptive_parzen
    end
```

The TPE algorithm works closely with the Domain object (which defines the search space) and the Trials object (which stores evaluation history). It uses this information to build probabilistic models and suggest promising new hyperparameter configurations.

Sources: [hyperopt/tpe.py:793-826](), [hyperopt/tpe.py:829-956]()

## Summary

The Tree-structured Parzen Estimator (TPE) is a powerful Bayesian optimization algorithm that:

1. Models the probability of hyperparameters conditional on observed performance
2. Uses two separate density models for good and poor performing configurations
3. Efficiently approximates Expected Improvement to select new trials
4. Handles a wide variety of hyperparameter types and distributions
5. Adapts to the structure of the search space as more trials are evaluated

This makes it an efficient choice for complex hyperparameter optimization tasks, particularly when dealing with many parameters or expensive evaluations.

---

# Page: Adaptive TPE

# Adaptive TPE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyperopt/atpe.py](hyperopt/atpe.py)

</details>



## Purpose and Overview

Adaptive TPE (ATPE) is an advanced optimization algorithm in Hyperopt that extends the standard Tree-structured Parzen Estimator (TPE) by incorporating self-tuning capabilities. While the standard TPE algorithm uses fixed parameters, ATPE dynamically adjusts its parameters based on the optimization history using meta-learning techniques. For information about the standard TPE algorithm, see [Tree-structured Parzen Estimator (TPE)](#3.1).

ATPE is designed to provide better search efficiency by adapting its behavior to the specific characteristics of the optimization problem and the current state of the search process.

Sources: [hyperopt/atpe.py:1-6]()

## Architecture and Integration

ATPE integrates into the Hyperopt framework as one of the available search algorithms, alongside Random Search, standard TPE, and Simulated Annealing.

```mermaid
graph TD
    subgraph "Hyperopt Optimization Framework"
        fmin["fmin()"]
        trials["Trials object"]
        
        fmin --> trials
        fmin --> algos
    end
    
    subgraph "Search Algorithms" ["Search Algorithms"]
        algos["Algorithm Selection"]
        random["Random Search\nrand.suggest()"]
        tpe["TPE\ntpe.suggest()"]
        atpe["Adaptive TPE\natpe.suggest()"]
        anneal["Simulated Annealing\nanneal.suggest()"]
        
        algos --> random
        algos --> tpe
        algos --> atpe
        algos --> anneal
    end
    
    subgraph "ATPE Implementation" ["ATPE Implementation"]
        suggest["suggest() function"]
        optimizer["ATPEOptimizer class"]
        hyperparameter["Hyperparameter class"]
        models["Pre-trained ML Models"]
        
        suggest --> optimizer
        optimizer --> hyperparameter
        optimizer --> models
    end
    
    atpe --> suggest
```

Sources: [hyperopt/atpe.py:1582-1626]()

## Key Components

ATPE consists of three main components that work together to provide adaptive optimization:

```mermaid
graph TD
    subgraph "ATPE System" ["ATPE System"]
        suggest["suggest() function\nEntry point for Hyperopt"]
        
        subgraph "ATPEOptimizer" ["ATPEOptimizer"]
            optimizer["ATPEOptimizer class"]
            recommend["recommendNextParameters()"]
            stats["computeAllResultStatistics()"]
            convert["convertTrialsToResults()"]
            primary["computePrimarySecondary()"]
            
            optimizer --> recommend
            recommend --> stats
            recommend --> primary
            optimizer --> convert
        end
        
        subgraph "Hyperparameter" ["Hyperparameter"]
            hyperparameter["Hyperparameter class"]
            createSpace["createHyperoptSpace()"]
            flatValues["convertToFlatValues()"]
            hyperparameter --> createSpace
            hyperparameter --> flatValues
        end
        
        suggest --> optimizer
        optimizer --> hyperparameter
    end
```

Sources: [hyperopt/atpe.py:50-496](), [hyperopt/atpe.py:498-1580](), [hyperopt/atpe.py:1582-1626]()

### 1. Hyperparameter Class

The `Hyperparameter` class represents a hyperparameter in the search space and provides functionality for:

- Converting between Hyperopt's domain representation and a more structured configuration format
- Creating Hyperopt search spaces from configuration objects
- Converting between flat and structured parameter representations
- Calculating search space cardinality

Sources: [hyperopt/atpe.py:50-496]()

### 2. ATPEOptimizer Class

The core of the ATPE algorithm, responsible for:

- Loading and using pre-trained machine learning models to tune algorithm parameters
- Computing statistics on optimization progress
- Recommending optimal next parameter values
- Filtering results to focus the search
- Managing primary and secondary parameters

The class maintains the state of optimization and adapts its strategy based on observed results.

Sources: [hyperopt/atpe.py:498-1580]()

### 3. Suggest Function

The entry point function used by Hyperopt's optimization framework:

- Creates an `ATPEOptimizer` instance
- Converts between Hyperopt's trial representation and ATPE's internal format
- Returns parameter suggestions in the format expected by Hyperopt

Sources: [hyperopt/atpe.py:1582-1626]()

## Adaptive Parameter Tuning Mechanism

ATPE dynamically tunes its own parameters based on the optimization history using pre-trained machine learning models.

```mermaid
flowchart TB
    subgraph "ATPE Parameter Adaptation"
        statistics["Compute Statistics"]
        predict["Predict Optimal Parameters"]
        apply["Apply Parameter Bounds"]
        filter["Filter Results"]
        lockParams["Lock Secondary Parameters"]
        suggest["Generate Suggestion"]
        
        statistics --> predict
        predict --> apply
        apply --> filter
        filter --> lockParams
        lockParams --> suggest
    end
    
    subgraph "ATPE Parameters" ["ATPE Parameters"]
        gamma["gamma"]
        nEI["nEICandidates"]
        filtering["resultFilteringMode"]
        secondary["secondaryProbabilityMode"]
        locking["secondaryLockingMode"]
        cutoff["secondaryCutoff"]
    end
    
    predict --> ATPE Parameters
```

Sources: [hyperopt/atpe.py:656-699](), [hyperopt/atpe.py:704-722]()

### Key Adaptive Parameters

ATPE dynamically adjusts the following parameters:

| Parameter | Description | Range |
|-----------|-------------|-------|
| gamma | Trade-off between exploration and exploitation | 0.2 - 2.0 |
| nEICandidates | Number of candidates for expected improvement | 2 - 48 |
| resultFilteringMode | How to filter results ("age", "loss_rank", "none", "random") | Categorical |
| secondaryProbabilityMode | How to compute probability for secondary parameters | Categorical |
| secondaryLockingMode | How to lock secondary parameters | Categorical |
| secondaryCutoff | Threshold for determining primary vs. secondary parameters | -1.0 - 1.0 |

Sources: [hyperopt/atpe.py:501-531](), [hyperopt/atpe.py:915-953]()

### Statistics Collection

ATPE computes extensive statistics about the optimization progress, including:

- Loss distribution metrics (skewness, kurtosis, percentile ratios)
- Parameter-loss correlation metrics
- Recent and top-performing trial statistics

These statistics form the feature vector for the machine learning models that predict optimal algorithm parameters.

Sources: [hyperopt/atpe.py:1268-1511]()

### Primary and Secondary Parameters

ATPE divides parameters into:

1. **Primary Parameters**: Actively optimized in each iteration
2. **Secondary Parameters**: May be temporarily locked to specific values to focus the search

The division is based on the correlation between parameter values and loss, allowing ATPE to focus on more influential parameters.

Sources: [hyperopt/atpe.py:987-1074]()

### Result Filtering

ATPE can filter the history of trials before using them to inform the next suggestion, using several strategies:

- **Age-based**: Prioritize recent trials
- **Loss-rank**: Prioritize better-performing trials
- **Random**: Randomly select a subset of trials
- **None**: Use all trials

This filtering helps focus the search on the most relevant information.

Sources: [hyperopt/atpe.py:1171-1205]()

## Using ATPE in Hyperopt

ATPE can be used as a drop-in replacement for other Hyperopt algorithms:

```python
from hyperopt import fmin, atpe, hp, Trials

# Define your search space
space = hp.choice('a', [
    ('case 1', 1 + hp.lognormal('c1', 0, 1)),
    ('case 2', hp.uniform('c2', -10, 10))
])

# Define your objective function
def objective(args):
    case, val = args
    if case == 'case 1':
        return val
    else:
        return val ** 2

# Use ATPE algorithm
best = fmin(
    fn=objective,
    space=space,
    algo=atpe.suggest,  # Use ATPE instead of tpe.suggest
    max_evals=100,
    trials=Trials()
)
```

Note that ATPE requires additional dependencies (`lightgbm` and `scikit-learn`) which are not included by default with Hyperopt. These can be installed using:

```bash
pip install 'hyperopt[ATPE]'
```

Sources: [hyperopt/atpe.py:655-662](), [README.md:145-151](), [README.md:86-92]()

## Implementation Details

### Machine Learning Models

ATPE uses pre-trained LightGBM models to predict optimal algorithm parameters. These models:

1. Are loaded from the `hyperopt.atpe_models` module
2. Make predictions based on statistics computed from the optimization history
3. Are used in a cascading fashion, with each parameter prediction potentially influencing subsequent predictions

Sources: [hyperopt/atpe.py:655-699](), [hyperopt/atpe.py:761-818]()

### Initialization Phase

ATPE includes an initialization phase where it uses simple default parameters until enough data is collected. The length of this phase is adaptively determined based on the cardinality of the search space.

Sources: [hyperopt/atpe.py:723-747]()

### Parameter Correlation Analysis

ATPE analyzes the correlation between parameter values and objective function loss to:

1. Determine which parameters have stronger influence on the objective
2. Divide parameters into primary and secondary groups
3. Decide which parameters to lock temporarily

This analysis helps ATPE focus its efforts on the most promising dimensions of the search space.

Sources: [hyperopt/atpe.py:1012-1044]()

## Comparison with Standard TPE

ATPE extends the standard TPE algorithm by adding:

| Feature | Standard TPE | Adaptive TPE |
|---------|-------------|--------------|
| Algorithm Parameters | Fixed | Dynamically adjusted |
| Parameter Importance | Treated equally | Distinguished as primary/secondary |
| Result Filtering | None | Multiple strategies available |
| Prior Knowledge | None | Leverages meta-learning |
| Setup Requirements | Simpler | Requires additional ML libraries |

ATPE typically provides better performance, especially for complex problems with many hyperparameters, but requires additional dependencies and computational overhead.

Sources: [hyperopt/atpe.py:723-747](), [README.md:145-151]()

## Under the Hood: ATPE Workflow

The following diagram shows the detailed workflow of ATPE when suggesting a new parameter configuration:

```mermaid
sequenceDiagram
    participant Hyperopt as "Hyperopt fmin"
    participant Suggest as "atpe.suggest"
    participant Optimizer as "ATPEOptimizer"
    participant Models as "ML Models"
    participant TPE as "TPE Algorithm"
    
    Hyperopt->>Suggest: Call with new_ids, domain, trials
    Suggest->>Optimizer: Create ATPEOptimizer
    Suggest->>Optimizer: Convert trials to results
    
    Optimizer->>Optimizer: Compute statistics
    Optimizer->>Models: Feed statistics
    Models->>Optimizer: Predict ATPE parameters
    
    Optimizer->>Optimizer: Divide parameters (primary/secondary)
    Optimizer->>Optimizer: Apply result filtering
    Optimizer->>Optimizer: Lock secondary parameters
    
    Optimizer->>TPE: Call with modified parameters
    TPE->>Optimizer: Return suggestion
    
    Optimizer->>Suggest: Return parameters
    Suggest->>Hyperopt: Return new trial docs
```

Sources: [hyperopt/atpe.py:1582-1626](), [hyperopt/atpe.py:704-1222]()

## Performance Considerations

ATPE is more computationally intensive than standard TPE due to:

1. Statistics calculation for the entire optimization history
2. Machine learning model inference for parameter adaptation
3. Additional processing for parameter grouping and result filtering

However, this overhead is usually minimal compared to the evaluation time of typical objective functions, and the improved search efficiency often leads to better results with fewer evaluations.

Sources: [hyperopt/atpe.py:1268-1511](), [hyperopt/atpe.py:761-953]()

## Conclusion

Adaptive TPE represents an advanced optimization algorithm that builds upon the strengths of the standard TPE algorithm by adding self-tuning capabilities. It uses meta-learning to adjust its behavior based on the specific characteristics of the optimization problem, leading to more efficient hyperparameter searches. While it requires additional dependencies and has more computational overhead, these costs are typically outweighed by improved optimization performance, especially for complex search spaces.

---

# Page: Simulated Annealing

# Simulated Annealing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/algobase.py](hyperopt/algobase.py)
- [hyperopt/anneal.py](hyperopt/anneal.py)
- [hyperopt/tests/integration/__init__.py](hyperopt/tests/integration/__init__.py)
- [hyperopt/tests/unit/__init__.py](hyperopt/tests/unit/__init__.py)
- [hyperopt/tests/unit/test_anneal.py](hyperopt/tests/unit/test_anneal.py)

</details>



This document explains Hyperopt's implementation of the Simulated Annealing algorithm for hyperparameter optimization. Simulated Annealing is one of several optimization algorithms available in Hyperopt, alongside Random Search (see [Optimization Algorithms](#3)) and Tree-structured Parzen Estimator (see [Tree-structured Parzen Estimator (TPE)](#3.1)).

## 1. Algorithm Overview

Simulated Annealing in Hyperopt is a simple but effective variant of random search that leverages smoothness in the response surface. Unlike purely random sampling, annealing gradually focuses its sampling distribution around previously discovered good parameter values, balancing exploration and exploitation through a temperature-controlled approach.

The algorithm starts by sampling broadly from the prior distributions and progressively narrows its focus toward regions with better objective function values. This narrowing is controlled by an annealing coefficient that acts like a "temperature" in traditional simulated annealing.

```mermaid
flowchart TD
    subgraph "Simulated Annealing Process"
        A["Start with\nPrior Distribution"] --> B["Sample Broadly\nInitially"]
        B --> C["Evaluate Function\nat Sampled Points"]
        C --> D["Choose Previous\nGood Trial"]
        D --> E["Sample Near\nChosen Trial"]
        E --> F["Progressively\nNarrow Focus"]
        F --> G["Return Best\nParameters Found"]
        
        H["Temperature\n(Shrinking Coefficient)"] --> |"Controls"| F
    end
```

Sources: [hyperopt/anneal.py:2-11](), [hyperopt/anneal.py:37-93]()

## 2. Implementation Architecture

The Simulated Annealing algorithm is implemented in the `AnnealingAlgo` class which extends the base `SuggestAlgo` class. The implementation follows the standard pattern in Hyperopt where algorithms suggest new parameter values based on the history of previous trials.

```mermaid
classDiagram
    class SuggestAlgo {
        +__init__(domain, trials, seed)
        +__call__(new_id)
        +on_node(memo, node)
        +batch(new_ids)
    }
    
    class AnnealingAlgo {
        +__init__(domain, trials, seed, avg_best_idx, shrink_coef)
        +shrinking(label)
        +choose_ltv(label, size)
        +on_node_hyperparameter(memo, node, label)
        +hp_uniform(memo, node, label, tid, val, ...)
        +hp_normal(memo, node, label, tid, val)
        +hp_categorical(memo, node, label, tid, val)
        +other hyperparameter handlers...
    }
    
    SuggestAlgo <|-- AnnealingAlgo
    
    class suggest {
        +suggest(new_ids, domain, trials, seed, ...)
    }
    
    class suggest_batch {
        +suggest_batch(new_ids, domain, trials, seed, ...)
    }
    
    AnnealingAlgo --> suggest : "used by"
    AnnealingAlgo --> suggest_batch : "used by"
```

Sources: [hyperopt/anneal.py:37-384](), [hyperopt/algobase.py:211-256]()

## 3. Key Parameters

The `AnnealingAlgo` constructor accepts two important parameters that control its behavior:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `avg_best_idx` | 2.0 | Mean of geometric distribution used to select which trial to explore around. Lower values make the algorithm more likely to choose the very best trials, while higher values allow more exploration. |
| `shrink_coef` | 0.1 | Controls how quickly the algorithm narrows its search. Higher values cause faster narrowing around promising points. |

Sources: [hyperopt/anneal.py:95-109]()

## 4. Algorithm Mechanics

### 4.1 Selecting Previous Good Trials

The algorithm selects previous trials to use as reference points when suggesting new parameters. This selection is done in the `choose_ltv` method, which:

1. Samples an index from a geometric distribution (controlled by `avg_best_idx`)
2. Uses this index to select one of the previous trials, sorted by loss value
3. Returns the loss, trial ID, and parameter value for the selected trial

This geometric sampling tends to favor trials with better performance (lower loss values) while still allowing some exploration of less optimal regions.

Sources: [hyperopt/anneal.py:141-171]()

### 4.2 Progressive Narrowing (Annealing)

The algorithm's defining characteristic is how it progressively narrows the search distribution around promising areas. This is implemented in the `shrinking` method, which calculates a shrinking factor based on:

1. The current number of observations for a given hyperparameter
2. The shrinking coefficient (`shrink_coef`)

The formula used is: `1 / (1 + T * shrink_coef)` where T is the number of observations.

As more trials are evaluated, the shrinking factor decreases, causing the algorithm to sample in increasingly narrow regions around the best observed values.

```mermaid
graph LR
    subgraph "Simulated Annealing Shrinking Process"
        A["Initial Wide\nSampling"] --> B["Progressive\nNarrowing"]
        B --> C["Concentrated\nSampling"]
        
        D["shrink_coef = 0.1"] --> E["shrinking = 1/(1 + T*shrink_coef)"]
        E --> B
    end
```

Sources: [hyperopt/anneal.py:130-139](), [hyperopt/anneal.py:219-272]()

## 5. Hyperparameter Type Handling

The algorithm handles different types of hyperparameters (uniform, normal, categorical, etc.) through specialized handler methods:

### 5.1 Uniform Distributions

For uniform distributions (`hp.uniform`), the algorithm:
1. Takes the value from the selected previous trial as a midpoint
2. Creates a new sampling range centered on this midpoint
3. Narrows this range according to the shrinking factor
4. Ensures the range stays within the original bounds

Similar handling applies to variants like `loguniform`, `quniform`, and `qloguniform`.

Sources: [hyperopt/anneal.py:219-285]()

### 5.2 Normal Distributions

For normal distributions (`hp.normal`), the algorithm:
1. Uses the value from the selected previous trial as the mean
2. Reduces the standard deviation according to the shrinking factor
3. Samples from this narrower normal distribution

Similar handling applies to variants like `lognormal`, `qnormal`, and `qlognormal`.

Sources: [hyperopt/anneal.py:338-383]()

### 5.3 Categorical and Discrete Distributions

For categorical distributions (`hp.categorical`), the algorithm:
1. Calculates the frequency of each category in previous trials
2. Creates a probability distribution that blends these frequencies with the prior distribution
3. The blending is controlled by the shrinking factor

For randint, a similar approach modifies the probability mass function based on previous successful values.

Sources: [hyperopt/anneal.py:287-336]()

## 6. Integration with Hyperopt

Simulated Annealing is exposed through two main functions:

1. `suggest`: Used for sequential optimization, suggesting one trial at a time
2. `suggest_batch`: Used for batch suggestion of multiple trials

These functions provide the interface that `fmin` and other Hyperopt components use to interact with the annealing algorithm.

```mermaid
sequenceDiagram
    participant User
    participant fmin
    participant suggest as anneal.suggest
    participant AnnealingAlgo
    participant Trials
    
    User->>fmin: Call with algo=anneal.suggest
    fmin->>suggest: Call with new_id, domain, trials
    suggest->>AnnealingAlgo: Create with domain, trials, seed
    suggest->>AnnealingAlgo: Call with new_id
    AnnealingAlgo->>Trials: Query history
    AnnealingAlgo->>AnnealingAlgo: Apply annealing logic
    AnnealingAlgo-->>suggest: Return parameter suggestions
    suggest-->>fmin: Return trial document
    fmin-->>User: Return best result
```

Sources: [hyperopt/anneal.py:386-392]()

## 7. Usage Example

To use Simulated Annealing in Hyperopt, simply specify it as the algorithm when calling `fmin`:

```python
from hyperopt import fmin, tpe, hp, Trials, anneal

# Define objective function
def objective(params):
    x = params['x']
    y = params['y']
    return x**2 + y**2

# Define search space
space = {
    'x': hp.uniform('x', -10, 10),
    'y': hp.uniform('y', -10, 10),
}

# Create trials object
trials = Trials()

# Run optimization with Simulated Annealing
best = fmin(
    fn=objective,
    space=space,
    algo=anneal.suggest,
    max_evals=100,
    trials=trials
)

print(best)
```

To customize the annealing behavior, you can use `functools.partial`:

```python
import functools

# Customize annealing parameters
custom_annealing = functools.partial(
    anneal.suggest,
    avg_best_idx=1.0,  # More exploitation
    shrink_coef=0.2    # Faster narrowing
)

# Use the customized algorithm
best = fmin(
    fn=objective,
    space=space,
    algo=custom_annealing,
    max_evals=100,
    trials=trials
)
```

Sources: [hyperopt/tests/unit/test_anneal.py:1-92]()

## 8. Performance Characteristics

Simulated Annealing works best when:
- The objective function has some smoothness or continuity
- A balance between exploration and exploitation is needed
- The search space is moderately complex

Based on testing in Hyperopt, it performs well on smooth functions like quadratics but can struggle with functions that have strong local minima that act as distractors from the global optimum.

The algorithm provides a middle ground between the pure exploration of Random Search and the more sophisticated modeling of TPE, making it a good baseline algorithm when the performance characteristics of the objective function are unknown.

Sources: [hyperopt/tests/unit/test_anneal.py:34-92]()

## 9. Relationship to Other Algorithms

Simulated Annealing sits between Random Search and more sophisticated algorithms like TPE in Hyperopt's algorithm lineup:

```mermaid
graph LR
    subgraph "Hyperopt Optimization Algorithms"
        A["Random Search"] -->|"Increasing Sophistication"| B["Simulated Annealing"]
        B -->|"Increasing Sophistication"| C["Tree-structured Parzen Estimator (TPE)"]
        C -->|"Increasing Sophistication"| D["Adaptive TPE"]
    end
    
    subgraph "Exploration vs. Exploitation"
        E["High Exploration"] -->|"Balance Shift"| F["Temperature-controlled Balance"]
        F -->|"Balance Shift"| G["Model-based Balance"]
        G -->|"Balance Shift"| H["Adaptive Balance"]
    end
    
    A --- E
    B --- F
    C --- G  
    D --- H
```

Sources: [hyperopt/anneal.py:3-11]()

---

# Page: Distributed and Parallel Execution

# Distributed and Parallel Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [hyperopt/base.py](hyperopt/base.py)
- [hyperopt/early_stop.py](hyperopt/early_stop.py)
- [hyperopt/fmin.py](hyperopt/fmin.py)
- [hyperopt/ipy.py](hyperopt/ipy.py)
- [hyperopt/mongoexp.py](hyperopt/mongoexp.py)
- [hyperopt/rand.py](hyperopt/rand.py)
- [hyperopt/spark.py](hyperopt/spark.py)

</details>



This document explains how Hyperopt can be used to parallelize hyperparameter optimization across multiple CPU cores or distributed across multiple machines. Hyperopt provides several execution models for scaling beyond a single process, allowing you to leverage additional computational resources to significantly speed up your optimization workflow.

For information on defining search spaces, see [Search Space Definition](#2.1). For details on specific integration with MongoDB, see [MongoDB-based Distribution](#4.1), and for Spark integration see [Spark Integration](#4.2).

## Overview of Execution Models

Hyperopt supports four primary execution models, each offering different scaling characteristics and deployment requirements:

```mermaid
graph TD
    subgraph "Execution Models"
        Serial["Serial Execution <br> (Trials)"] --- Scaling
        Scaling --> Parallel["Parallel Execution"]
        Scaling --> Distributed["Distributed Execution"]
        
        Parallel --> SparkTrials["SparkTrials <br> (Spark Cluster)"]
        Parallel --> IPythonTrials["IPythonTrials <br> (IPython Parallel)"]
        Distributed --> MongoTrials["MongoTrials <br> (MongoDB)"]
    end
```

Sources: [hyperopt/mongoexp.py:661-711](), [hyperopt/spark.py:31-144](), [hyperopt/ipy.py:32-68]()

Each execution model extends the base `Trials` class in different ways:

| Execution Model | Class | Location | Key Features | 
|-----------------|-------|----------|--------------|
| Serial | `Trials` | `base.py` | Single process, in-memory storage |
| MongoDB-based | `MongoTrials` | `mongoexp.py` | Distributed workers, persistent storage |
| Spark | `SparkTrials` | `spark.py` | Parallel execution, Spark cluster integration |
| IPython | `IPythonTrials` | `ipy.py` | Multi-core utilization, IPython integration |

Sources: [hyperopt/base.py:242-630](), [hyperopt/mongoexp.py:661-711](), [hyperopt/spark.py:31-144](), [hyperopt/ipy.py:32-68]()

## Execution Flow in Hyperopt

Before examining each execution model, it's important to understand how Hyperopt's optimization process works with distributed or parallel execution:

```mermaid
sequenceDiagram
    participant User
    participant Trials as Trials Object
    participant fmin as FMinIter
    participant Algorithm as Search Algorithm
    participant Evaluator as Task Evaluator
    
    User->>fmin: Call fmin with fn, space, algo
    
    loop Until max_evals or stopping criteria
        fmin->>Algorithm: Generate new trial points
        Algorithm->>Trials: Query history
        Algorithm-->>fmin: Return suggested parameters
        
        alt Serial Execution
            fmin->>Evaluator: Evaluate directly
        else Distributed/Parallel Execution
            fmin->>Trials: Queue tasks for evaluation
            Note over Trials: Workers or executors<br>handle evaluations
            Evaluator-->>Trials: Return results asynchronously
        end
        
        Trials-->>fmin: Update with results
        fmin->>fmin: Check stopping criteria
    end
    
    fmin-->>User: Return best parameters
```

Sources: [hyperopt/fmin.py:109-363](), [hyperopt/base.py:629-688]()

## Serial Execution (Base Case)

The default execution model in Hyperopt uses the base `Trials` class and runs evaluations in a single process.

```python
from hyperopt import fmin, tpe, hp, Trials

# Define objective function and search space
def objective(params):
    x, y = params['x'], params['y']
    return x**2 + y**2

space = {
    'x': hp.uniform('x', -10, 10),
    'y': hp.uniform('y', -10, 10),
}

# Create a Trials object for tracking
trials = Trials()

# Run optimization
best = fmin(objective, space, algo=tpe.suggest, max_evals=100, trials=trials)
```

All trial evaluations occur sequentially in the same process. This is simple but limited by a single CPU core.

Sources: [hyperopt/fmin.py:165-194](), [hyperopt/base.py:242-630]()

## MongoDB-based Distribution

The MongoDB-based distribution model allows Hyperopt to distribute work across multiple machines or processes by using MongoDB as a centralized task queue and result store.

### Architecture

```mermaid
graph TD
    subgraph "MongoDB Distribution Architecture"
        Mongo[(MongoDB)] --> Jobs[("jobs collection")]
        Mongo --> FS[("fs collection (GridFS)")]
        Mongo --> Drivers[("drivers collection")]
        
        subgraph "Driver Process"
            MongoTrials["MongoTrials"] -- "1. inserts jobs" --> Jobs
            MongoTrials -- "4. reads results" --> Jobs
        end
        
        subgraph "Worker Processes"
            Worker1["MongoWorker 1"] -- "2. reserves jobs" --> Jobs
            Worker2["MongoWorker 2"] -- "2. reserves jobs" --> Jobs
            WorkerN["MongoWorker N"] -- "2. reserves jobs" --> Jobs
            
            Worker1 -- "3. evaluates and updates" --> Jobs
            Worker2 -- "3. evaluates and updates" --> Jobs
            WorkerN -- "3. evaluates and updates" --> Jobs
        end
    end
```

Sources: [hyperopt/mongoexp.py:1-137](), [hyperopt/mongoexp.py:661-711](), [hyperopt/mongoexp.py:998-1054]()

### How It Works

1. **Driver**: Runs the main optimization process using `MongoTrials` to manage job distribution
2. **MongoDB**: Acts as the central communication hub, storing job specifications and results
3. **Workers**: Multiple `MongoWorker` processes poll for new jobs, execute them, and write results back to MongoDB

This architecture enables scaling across multiple machines or processes while maintaining a persistent record of all trials.

### Usage Example

On the driver side:

```python
from hyperopt import fmin, tpe, hp, MongoTrials

# Connect to MongoDB and create a MongoTrials object
trials = MongoTrials('mongo://localhost:27017/hyperopt/jobs')

# Define objective function and search space
def objective(params):
    x, y = params['x'], params['y']
    return x**2 + y**2

space = {
    'x': hp.uniform('x', -10, 10),
    'y': hp.uniform('y', -10, 10),
}

# Run optimization (will distribute work to workers)
best = fmin(objective, space, algo=tpe.suggest, max_evals=100, trials=trials)
```

On each worker machine:

```bash
$ hyperopt-mongo-worker --mongo=localhost:27017/hyperopt --poll-interval=0.1 --workdir=/tmp
```

Sources: [hyperopt/mongoexp.py:661-711](), [hyperopt/mongoexp.py:998-1054]()

### Key Components

1. **MongoTrials**: Extends the base `Trials` class to communicate with MongoDB
2. **MongoJobs**: Handles low-level operations with the MongoDB collections
3. **MongoWorker**: Runs on worker machines/processes to execute jobs

Sources: [hyperopt/mongoexp.py:305-647](), [hyperopt/mongoexp.py:661-711](), [hyperopt/mongoexp.py:998-1054]()

## Spark Integration

The Apache Spark integration allows Hyperopt to parallelize trial evaluations across a Spark cluster, leveraging its distributed computing capabilities.

### Architecture

```mermaid
graph TD
    subgraph "Spark Execution Architecture"
        subgraph "Driver Process"
            SparkTrials["SparkTrials"] --> DispatcherThread["Dispatcher Thread"]
            SparkTrials -- "tracks results" --> InMemoryTrials["In-memory Trials"]
            DispatcherThread -- "submits trials" --> SparkContext["Spark Context"]
        end
        
        subgraph "Spark Cluster"
            SparkContext -- "schedules" --> Executor1["Executor 1"]
            SparkContext -- "schedules" --> Executor2["Executor 2"]
            SparkContext -- "schedules" --> ExecutorN["Executor N"]
            
            Executor1 -- "evaluates" --> Task1["Trial Evaluation"]
            Executor2 -- "evaluates" --> Task2["Trial Evaluation"]
            ExecutorN -- "evaluates" --> TaskN["Trial Evaluation"]
        end
        
        Task1 -- "returns results" --> SparkTrials
        Task2 -- "returns results" --> SparkTrials
        TaskN -- "returns results" --> SparkTrials
    end
```

Sources: [hyperopt/spark.py:31-144](), [hyperopt/spark.py:318-587]()

### How It Works

1. The `SparkTrials` object manages the optimization process
2. Trial evaluations are submitted as Spark jobs, with each trial running on a single executor
3. A dispatcher thread monitors running jobs and collects results
4. Results are stored in memory in the driver process

### Usage Example

```python
from hyperopt import fmin, tpe, hp, SparkTrials
from pyspark.sql import SparkSession

# Create a SparkSession (or use an existing one)
spark = SparkSession.builder.appName("HyperoptWithSpark").getOrCreate()

# Create a SparkTrials object with desired parallelism
trials = SparkTrials(parallelism=4, spark_session=spark)

# Define objective function and search space
def objective(params):
    x, y = params['x'], params['y']
    return x**2 + y**2

space = {
    'x': hp.uniform('x', -10, 10),
    'y': hp.uniform('y', -10, 10),
}

# Run optimization (will use Spark for parallel execution)
best = fmin(objective, space, algo=tpe.suggest, max_evals=100, trials=trials)
```

Sources: [hyperopt/spark.py:31-144](), [hyperopt/spark.py:222-316]()

### Key Features

1. **Parallelism Control**: Configure the maximum number of concurrent trials
2. **Timeout Support**: Set a maximum time for the optimization process
3. **Resource Profiles**: Specify resource requirements for trial execution tasks
4. **Early Stopping**: Support for stopping the optimization process early

Sources: [hyperopt/spark.py:64-146](), [hyperopt/early_stop.py:6-46]()

## IPython Parallel Execution

The IPython Parallel integration enables Hyperopt to distribute trial evaluations across multiple IPython engines, typically on a single machine with multiple cores or a small cluster.

### Architecture

```mermaid
graph TD
    subgraph "IPython Parallel Architecture"
        subgraph "Driver Process"
            IPythonTrials["IPythonTrials"] -- "submits tasks" --> IPythonClient["IPython Client"]
            IPythonTrials -- "tracks results" --> InMemoryTrials["In-memory Trials"]
        end
        
        subgraph "IPython Cluster"
            IPythonClient -- "schedules" --> Engine1["IPython Engine 1"]
            IPythonClient -- "schedules" --> Engine2["IPython Engine 2"]
            IPythonClient -- "schedules" --> EngineN["IPython Engine N"]
            
            Engine1 -- "evaluates" --> Task1["Trial Evaluation"]
            Engine2 -- "evaluates" --> Task2["Trial Evaluation"]
            EngineN -- "evaluates" --> TaskN["Trial Evaluation"]
        end
        
        Task1 -- "returns results" --> IPythonTrials
        Task2 -- "returns results" --> IPythonTrials
        TaskN -- "returns results" --> IPythonTrials
    end
```

Sources: [hyperopt/ipy.py:32-68](), [hyperopt/ipy.py:89-173]()

### How It Works

1. The `IPythonTrials` object connects to an IPython.parallel client
2. Each trial is submitted to an available IPython engine
3. Results are collected asynchronously as trials complete
4. All results are tracked in memory

### Usage Example

```python
from hyperopt import fmin, tpe, hp
from hyperopt.ipy import IPythonTrials
from IPython.parallel import Client

# Connect to IPython engines
client = Client()

# Create IPythonTrials object
trials = IPythonTrials(client)

# Define objective function and search space
def objective(params):
    x, y = params['x'], params['y']
    return x**2 + y**2

space = {
    'x': hp.uniform('x', -10, 10),
    'y': hp.uniform('y', -10, 10),
}

# Run optimization (will distribute across IPython engines)
best = fmin(objective, space, algo=tpe.suggest, max_evals=100, trials=trials)
```

Sources: [hyperopt/ipy.py:32-68](), [hyperopt/ipy.py:89-173]()

**Note**: According to the code comments, `IPythonTrials` is not as complete, stable, or well-tested as the other execution models.

Sources: [hyperopt/ipy.py:24-25]()

## Comparison of Execution Models

| Feature | Trials | MongoTrials | SparkTrials | IPythonTrials |
|---------|--------|-------------|-------------|---------------|
| **Scaling** | Single process | Multiple machines | Spark cluster | Multiple cores/nodes |
| **State Storage** | In-memory | MongoDB | In-memory | In-memory |
| **Fault Tolerance** | None | High (persistent storage) | Medium (Spark recovery) | Low |
| **Setup Complexity** | Low | High (MongoDB required) | Medium (Spark required) | Medium |
| **Best For** | Small experiments | Large-scale distributed | Data-intensive tasks | Multi-core utilization |
| **Trial Attachments** | Supported | Supported | Not supported | Limited support |
| **Early Stopping** | Supported | Supported | Supported | Not explicitly supported |

Sources: [hyperopt/base.py:242-630](), [hyperopt/mongoexp.py:661-711](), [hyperopt/spark.py:31-144](), [hyperopt/ipy.py:32-68](), [hyperopt/early_stop.py:6-46]()

## Shared Execution Concepts

Regardless of the execution model used, several concepts are common across all approaches:

### Asynchronicity

The distributed execution models (`MongoTrials`, `SparkTrials`, and `IPythonTrials`) all operate asynchronously, meaning that:

1. Trial suggestions and evaluations happen in parallel
2. The optimization algorithm can suggest new trials while others are still running
3. The system can adapt to different worker speeds and resource availability

```mermaid
sequenceDiagram
    participant Algorithm as Search Algorithm
    participant Trials as Trials Object
    participant Worker1 as Worker/Executor 1
    participant Worker2 as Worker/Executor 2
    
    Algorithm->>Trials: Suggest trial A
    Trials->>Worker1: Evaluate trial A
    Algorithm->>Trials: Suggest trial B
    Trials->>Worker2: Evaluate trial B
    Worker1-->>Trials: Result from trial A
    Algorithm->>Trials: Suggest trial C (using A's result)
    Worker2-->>Trials: Result from trial B
```

Sources: [hyperopt/fmin.py:207-246](), [hyperopt/base.py:286](), [hyperopt/mongoexp.py:681](), [hyperopt/spark.py:56]()

### Job States

All execution models use the same job state tracking system:

- `JOB_STATE_NEW`: Trial has been created but not started
- `JOB_STATE_RUNNING`: Trial is currently being evaluated
- `JOB_STATE_DONE`: Trial has completed successfully
- `JOB_STATE_ERROR`: Trial evaluation resulted in an error

Sources: [hyperopt/base.py:85-98]()

### Early Stopping

Hyperopt supports early stopping for optimization, which can be particularly useful in distributed settings to avoid wasting computation resources:

```python
from hyperopt import fmin, tpe, hp, SparkTrials
from hyperopt.early_stop import no_progress_loss

# Create trials object
trials = SparkTrials(parallelism=4)

# Define objective and space...

# Run with early stopping
best = fmin(
    objective, 
    space, 
    algo=tpe.suggest, 
    max_evals=100, 
    trials=trials,
    early_stop_fn=no_progress_loss(iteration_stop_count=10)
)
```

This example will stop the optimization if no progress is made after 10 iterations.

Sources: [hyperopt/early_stop.py:6-46](), [hyperopt/fmin.py:382-486]()

## Best Practices and Considerations

When using distributed or parallel execution in Hyperopt, consider the following:

1. **Resource Requirements**:
   - Ensure objective functions are properly serializable for distribution
   - Be mindful of memory requirements, especially for SparkTrials and IPythonTrials

2. **Timeout Settings**:
   - For long-running optimizations, use timeout parameters to prevent runaway jobs
   - In MongoTrials, set appropriate refresh intervals to detect stalled workers

3. **Error Handling**:
   - MongoTrials provides the most robust error recovery due to persistent storage
   - For SparkTrials, set appropriate error handling policies

4. **Scalability Considerations**:
   - MongoTrials: Can scale to hundreds of workers across many machines
   - SparkTrials: Efficiently utilizes available Spark resources
   - IPythonTrials: Best for single-machine multi-core scenarios

Sources: [hyperopt/mongoexp.py:661-711](), [hyperopt/spark.py:64-146](), [hyperopt/ipy.py:32-68]()

## Summary

Hyperopt provides flexible options for scaling hyperparameter optimization, from single-process execution to large-scale distributed computing. Choose the execution model that best fits your computational resources, scaling needs, and administrative constraints:

- Use the base `Trials` class for simple experiments on a single machine
- Use `MongoTrials` for persistent, fault-tolerant distributed execution across many machines
- Use `SparkTrials` when working with an existing Spark cluster
- Use `IPythonTrials` for multi-core utilization on a single machine or small cluster

Each approach extends the same core optimization algorithm while providing different execution characteristics, allowing you to efficiently utilize available computational resources for hyperparameter optimization.

Sources: [hyperopt/base.py:242-630](), [hyperopt/mongoexp.py:661-711](), [hyperopt/spark.py:31-144](), [hyperopt/ipy.py:32-68]()

---

# Page: MongoDB-based Distribution

# MongoDB-based Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/base.py](hyperopt/base.py)
- [hyperopt/mongoexp.py](hyperopt/mongoexp.py)

</details>



## Purpose and Scope

This page provides a detailed explanation of Hyperopt's MongoDB-based distributed execution system. It documents how to distribute hyperparameter optimization tasks across multiple machines or cores using MongoDB as a communication layer. 

MongoDB-based distribution allows Hyperopt to scale beyond a single machine by using a shared database to coordinate trial execution. For information about other parallelization methods like Spark integration, see [Spark Integration](#4.2).

## Architecture Overview

The MongoDB-based distribution system consists of three main components: a MongoDB server (used for communication and storage), a driver process (which suggests trials), and one or more worker processes (which execute trials). These components work together to parallelize the hyperparameter optimization process.

```mermaid
flowchart TD
    subgraph "MongoDB Server"
        DB[("MongoDB Database")]
        Jobs[("jobs Collection")]
        FS[("GridFS Collection")]
        Drivers[("drivers Collection")]
    end

    subgraph "Driver Process"
        Driver["hyperopt-mongo-search / fmin()"]
        MongoTrials["MongoTrials"]
    end

    subgraph "Worker Processes"
        Worker1["MongoWorker 1"]
        Worker2["MongoWorker 2"]
        WorkerN["MongoWorker N"]
    end

    Driver --> MongoTrials
    MongoTrials <--> Jobs
    MongoTrials <--> FS
    MongoTrials <--> Drivers
    
    Worker1 <--> Jobs
    Worker2 <--> Jobs
    WorkerN <--> Jobs
    
    Worker1 <--> FS
    Worker2 <--> FS
    WorkerN <--> FS
```

Sources: [hyperopt/mongoexp.py:1-91]()

## MongoDB Database Structure

The MongoDB database used for distribution contains the following collections:

1. **jobs**: Documents representing trials with their parameters, state, and results
2. **fs**: GridFS storage for large binary objects (pickled data)
3. **drivers**: Documents describing driver processes and their experiments
4. **job_ids**: Used for generating unique trial IDs

Each job document in the jobs collection has a standardized structure:

| Field | Description |
|-------|-------------|
| spec | Parameters for trial evaluation (from algorithm suggestion) |
| exp_key | Identifier for which experiment suggested this trial |
| cmd | Tuple specifying how to execute the evaluation |
| state | Job state: 0 (new), 1 (running), 2 (ok), 3 (fail) |
| owner | None for new jobs, (hostname, pid) for running jobs |
| book_time | Time when job was reserved |
| refresh_time | Last check-in time from the process running the job |
| result | Results returned by the evaluation function |
| error | Error information if the job failed |
| logs | Dictionary of log messages (info, warn, error) |

Sources: [hyperopt/mongoexp.py:15-41](), [hyperopt/mongoexp.py:305-318]()

## Core Classes

The MongoDB distribution system is implemented through four main classes:

```mermaid
classDiagram
    class Trials {
        <<base class>>
        +refresh()
        +insert_trial_docs()
        +fmin()
    }
    
    class MongoJobs {
        +jobs
        +gfs
        +db
        +insert()
        +refresh()
        +reserve()
        +update()
        +set_attachment()
        +get_attachment()
    }
    
    class MongoTrials {
        <<extends Trials>>
        +handle (MongoJobs)
        +refresh_tids()
        +delete_all()
        +attachments
    }
    
    class MongoWorker {
        +mj (MongoJobs)
        +exp_key
        +poll_interval
        +run_one()
    }
    
    class MongoCtrl {
        <<extends Ctrl>>
        +trials
        +current_trial
        +checkpoint()
        +attachments
    }
    
    Trials <|-- MongoTrials
    MongoTrials o-- MongoJobs : handle
    MongoWorker o-- MongoJobs : mj
    MongoCtrl o-- MongoTrials : trials
```

Sources: [hyperopt/mongoexp.py:305-468](), [hyperopt/mongoexp.py:661-995](), [hyperopt/mongoexp.py:998-1126](), [hyperopt/mongoexp.py:1128-1182]()

### MongoJobs

The `MongoJobs` class provides a low-level interface to the MongoDB job database. It handles operations such as:

- Inserting, updating, and deleting job documents
- Storing and retrieving file attachments using GridFS
- Reserving jobs for workers
- Querying job status information

Sources: [hyperopt/mongoexp.py:305-468]()

### MongoTrials

The `MongoTrials` class extends the base `Trials` class to use MongoDB as storage. It works with `fmin()` to:

- Track trial history in MongoDB
- Coordinate between distributed workers
- Provide persistence across multiple processes

Sources: [hyperopt/mongoexp.py:661-995](), [hyperopt/base.py:242-255]()

### MongoWorker

The `MongoWorker` class handles job execution on worker nodes:

- Polls the MongoDB database for available jobs
- Reserves and executes jobs
- Updates job status and results
- Handles logging and error reporting

Sources: [hyperopt/mongoexp.py:998-1126]()

### MongoCtrl

The `MongoCtrl` class provides a control interface for communication between worker processes and the MongoDB database during job execution:

- Allows logging messages to be stored in the database
- Provides a checkpoint mechanism to save intermediate results
- Manages file attachments for trials

Sources: [hyperopt/mongoexp.py:1128-1182]()

## Job Execution Workflow

The following diagram illustrates how jobs flow through the MongoDB-based distribution system:

```mermaid
sequenceDiagram
    participant Driver as Driver (fmin)
    participant MongoTrials
    participant MongoDB
    participant Worker as MongoWorker
    
    Driver->>MongoTrials: Create trials
    Driver->>MongoTrials: Call fmin()
    
    loop Until max_evals reached
        Driver->>MongoDB: Insert new job (state=0)
        Worker->>MongoDB: Poll for available job
        Worker->>MongoDB: Reserve job (state=0 → 1)
        MongoDB-->>Worker: Return job document
        
        Worker->>Worker: Execute objective function
        
        Worker->>MongoDB: Update with results (state=1 → 2)
        
        Driver->>MongoTrials: refresh()
        MongoTrials->>MongoDB: Query updated jobs
        MongoDB-->>MongoTrials: Return updated results
        MongoTrials-->>Driver: Updated trials
    end
```

Sources: [hyperopt/mongoexp.py:57-90](), [hyperopt/mongoexp.py:1029-1126]()

## Setting Up MongoDB Distribution

### Requirements

- MongoDB server installation (version 3.0+)
- PyMongo Python package
- Multiple machines or cores for parallel execution

### Starting the Components

The distribution system requires starting:

1. **MongoDB Server**: Must be accessible to all worker machines
2. **Driver Process**: Creates a `MongoTrials` object and calls `fmin()`
3. **Worker Processes**: Run `hyperopt-mongo-worker` on each node

Sources: [hyperopt/mongoexp.py:1327-1411]()

## Using MongoTrials

### Creating a MongoTrials Object

To use MongoDB-based distribution, create a `MongoTrials` object instead of the standard `Trials`:

```python
from hyperopt import fmin, tpe, hp, MongoTrials

# Format: mongo://[username:password@]hostname[:port]/database_name/collection_name
connection_string = "mongo://localhost:27017/hyperopt/jobs"
trials = MongoTrials(connection_string, exp_key="my_experiment")
```

The connection string format supports:
- Authentication with username/password
- SSH tunneling with `mongo+ssh://` protocol prefix
- Custom port specification

Sources: [hyperopt/mongoexp.py:185-246](), [hyperopt/mongoexp.py:683-700]()

### Running Optimization with MongoTrials

Once you have created a `MongoTrials` object, use it with `fmin()` as you would with a regular `Trials` object:

```python
best = fmin(
    fn=objective_function,
    space=search_space,
    algo=tpe.suggest,
    max_evals=100,
    trials=trials
)
```

The `fmin()` function will:
1. Create job documents in MongoDB
2. Wait for workers to complete them
3. Return the best result when finished

Sources: [hyperopt/base.py:629-688]()

## Starting Workers

Workers can be started using the command-line tool:

```bash
hyperopt-mongo-worker --mongo=localhost:27017/hyperopt --exp-key=my_experiment --poll-interval=5
```

Key worker options include:

| Option | Description |
|--------|-------------|
| --mongo | MongoDB connection string |
| --exp-key | Only process jobs with this experiment key |
| --poll-interval | How often to check for new jobs (seconds) |
| --workdir | Working directory for job execution |
| --max-jobs | Maximum number of jobs to process before exiting |
| --reserve-timeout | How long to wait for a job before timing out |

Workers will:
1. Poll the database for new jobs
2. Reserve and execute available jobs
3. Update the results in MongoDB

Sources: [hyperopt/mongoexp.py:1332-1403](), [hyperopt/mongoexp.py:1200-1246]()

## Job States and Error Handling

Jobs in the MongoDB system go through the following states:

```mermaid
stateDiagram-v2
    [*] --> JOB_STATE_NEW: Job Created
    JOB_STATE_NEW --> JOB_STATE_RUNNING: Worker Reserves
    JOB_STATE_RUNNING --> JOB_STATE_DONE: Success
    JOB_STATE_RUNNING --> JOB_STATE_ERROR: Exception
    JOB_STATE_ERROR --> [*]
    JOB_STATE_DONE --> [*]
```

When a job fails:
1. The error information is stored in the job document
2. Workers continue processing other jobs
3. The optimization process can continue despite some failed trials

Sources: [hyperopt/base.py:85-98](), [hyperopt/mongoexp.py:1104-1112]()

## File Attachments

The MongoDB system supports storing file attachments with trials:

- Large binary data can be stored using GridFS
- Attachments are accessible via `ctrl.attachments` in the objective function
- Results can include an "attachments" dictionary that will be automatically stored

This is useful for:
- Saving trained models
- Storing large evaluation metrics
- Preserving intermediate results

Sources: [hyperopt/mongoexp.py:577-658](), [hyperopt/mongoexp.py:1166-1172](), [hyperopt/mongoexp.py:1118-1123]()

## Performance Considerations

When using MongoDB-based distribution:

1. **Network Performance**: MongoDB should be on a fast network relative to workers
2. **Polling Interval**: Adjust based on job duration (shorter for quick jobs)
3. **Connection Pooling**: PyMongo handles connection pooling automatically
4. **Data Transfer**: Large results should use attachments to avoid document size limits
5. **Worker Count**: Start enough workers to utilize available resources but avoid overwhelming the MongoDB server

Sources: [hyperopt/mongoexp.py:997-1002](), [hyperopt/mongoexp.py:1038-1042]()

## Security Considerations

The MongoDB distribution system has several security aspects to consider:

1. **Authentication**: Connection strings support username/password authentication
2. **SSH Tunneling**: Use `mongo+ssh://` protocol for secure connections
3. **Experiment Keys**: Prevent workers from processing unrelated jobs
4. **File Security**: Attachments are stored in GridFS without encryption
5. **Network Security**: MongoDB should be properly secured if exposed to untrusted networks

Sources: [hyperopt/mongoexp.py:249-283](), [hyperopt/mongoexp.py:683-696]()

## Conclusion

MongoDB-based distribution provides a reliable way to scale Hyperopt across multiple machines. The system is built around the `MongoTrials` class, which extends the standard `Trials` interface to use MongoDB for storage and coordination. By starting worker processes on multiple machines, you can significantly speed up hyperparameter optimization tasks.

---

# Page: Spark Integration

# Spark Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [hyperopt/spark.py](hyperopt/spark.py)
- [hyperopt/tests/integration/test_spark.py](hyperopt/tests/integration/test_spark.py)
- [hyperopt/tests/unit/test_atpe_basic.py](hyperopt/tests/unit/test_atpe_basic.py)
- [hyperopt/tests/unit/test_fmin.py](hyperopt/tests/unit/test_fmin.py)
- [hyperopt/tests/unit/test_pchoice.py](hyperopt/tests/unit/test_pchoice.py)
- [hyperopt/tests/unit/test_randint.py](hyperopt/tests/unit/test_randint.py)
- [hyperopt/tests/unit/test_vectorize.py](hyperopt/tests/unit/test_vectorize.py)

</details>



This page documents Hyperopt's integration with Apache Spark, which enables distributed hyperparameter optimization on Spark clusters. The integration allows Hyperopt to parallelize trial evaluation across Spark executors, significantly speeding up the optimization process for computationally intensive tasks. For information on other parallel/distributed execution methods, see [Distributed and Parallel Execution](#4).

## Overview

The Spark integration in Hyperopt is implemented through the `SparkTrials` class, a specialized version of the `Trials` object that coordinates hyperparameter optimization tasks with a Spark cluster. This integration allows hyperparameter search workloads to be distributed across multiple worker nodes, leveraging Spark's parallel processing capabilities.

```mermaid
graph TD
    subgraph "Hyperopt with Spark Integration"
        A["fmin Function"] --> B["SparkTrials"]
        B --> C["Spark Context"]
        C --> D1["Spark Executor 1"]
        C --> D2["Spark Executor 2"]
        C --> D3["Spark Executor N"]
        D1 --> E1["Trial Evaluation"]
        D2 --> E2["Trial Evaluation"]
        D3 --> E3["Trial Evaluation"]
        E1 --> F1["Results"]
        E2 --> F2["Results"]
        E3 --> F3["Results"]
        F1 --> B
        F2 --> B
        F3 --> B
        B --> G["Best Parameters"]
        G --> A
    end
```

Sources: [hyperopt/spark.py:31-146](). [hyperopt/spark.py:222-316]().

## SparkTrials Class

The `SparkTrials` class extends Hyperopt's base `Trials` class to support distributed execution. Each trial (a specific set of hyperparameter values) is executed as a single Spark task on a worker machine, with multiple trials running in parallel.

### Key Characteristics

- **Asynchronous Execution**: Trials run asynchronously across the Spark cluster
- **Job Tracking**: Maintains trial state and results across distributed execution
- **Fault Tolerance**: Handles worker failures and task exceptions
- **Dynamic Job Management**: Can cancel running jobs when timeout conditions are met

### Class Definition

```mermaid
classDiagram
    class Trials {
        +trials
        +refresh()
        +count_by_state_unsynced()
    }
    class SparkTrials {
        +parallelism
        +timeout
        +loss_threshold
        +_spark_context
        +_resource_profile
        +_fmin_cancelled
        +_fmin_cancelled_reason
        +count_successful_trials()
        +count_failed_trials()
        +count_cancelled_trials()
        +count_total_trials()
        +fmin()
    }
    Trials <|-- SparkTrials
```

Sources: [hyperopt/spark.py:31-88](), [hyperopt/spark.py:147-220]().

## Execution Architecture

The execution of hyperparameter optimization with SparkTrials involves several components working together:

```mermaid
sequenceDiagram
    participant User
    participant fmin
    participant SparkTrials
    participant SparkFMinState
    participant SparkContext
    participant Executors

    User->>fmin: Call with fn, space, algo
    fmin->>SparkTrials: Create trials object
    SparkTrials->>SparkContext: Initialize Spark connection
    fmin->>SparkTrials: Run fmin with trials
    SparkTrials->>SparkFMinState: Create and launch dispatcher
    
    loop Until max_evals or timeout
        SparkFMinState->>SparkFMinState: Poll for new tasks
        SparkFMinState->>SparkContext: Submit trial as Spark job
        SparkContext->>Executors: Execute trial task
        Executors-->>SparkContext: Return trial result
        SparkContext-->>SparkFMinState: Collect result
        SparkFMinState-->>SparkTrials: Update trial status
        
        SparkFMinState->>SparkFMinState: Check early stopping/timeout
    end
    
    SparkTrials-->>fmin: Return best parameters
    fmin-->>User: Return result
```

Sources: [hyperopt/spark.py:318-413](), [hyperopt/spark.py:222-290]().

### Internal Components

The SparkTrials system consists of two main components:

1. **SparkTrials** - Manages the overall optimization process, tracking trials and interfacing with Hyperopt's `fmin`.

2. **_SparkFMinState** - Responsible for:
   - Managing threads that run concurrent Spark jobs
   - Dispatching trial tasks to the Spark cluster
   - Collecting and processing results
   - Implementing timeout and early stopping mechanisms

Sources: [hyperopt/spark.py:318-327](), [hyperopt/spark.py:371-413]().

## Trial Execution Flow

When a trial is executed in the Spark environment, it follows this flow:

```mermaid
flowchart TB
    A["New Trial"] --> B["Set trial state to RUNNING"]
    B --> C["Submit trial as Spark job"]
    C --> D["Execute on Spark executor"]
    D --> E{"Task successful?"}
    E -- "Yes" --> F["Record result\nState = DONE"]
    E -- "No" --> G["Record exception\nState = ERROR"]
    E -- "Cancelled" --> H["Record cancellation\nState = CANCEL"]
    F --> I["Return to search algorithm"]
    G --> I
    H --> I
```

Sources: [hyperopt/spark.py:374-416](), [hyperopt/spark.py:510-603]().

## Configuration Options

The `SparkTrials` constructor accepts several parameters to customize behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `parallelism` | int | Maximum number of parallel trials to run. If not specified, uses Spark's default parallelism. Capped at 128. |
| `timeout` | float | Maximum time (in seconds) for the optimization. If reached, running trials are cancelled. |
| `loss_threshold` | float | If a trial achieves a loss below this threshold, optimization stops. |
| `spark_session` | SparkSession | A SparkSession object. If None, will attempt to use an existing session or create a new one. |
| `resource_profile` | ResourceProfile | Optional Spark resource profile for specifying executor resources. |

Sources: [hyperopt/spark.py:64-91](), [hyperopt/spark.py:148-175]().

## Job Control Features

### Parallelism Management

SparkTrials carefully manages parallelism to ensure it doesn't overwhelm the Spark cluster:

- Respects user-specified parallelism limit
- Falls back to Spark's default parallelism if not specified
- Enforces a hard cap (128) on the maximum number of concurrent tasks
- Tracks running trials to ensure parallelism limits are not exceeded

Sources: [hyperopt/spark.py:148-175](), [hyperopt/spark.py:618-627]().

### Timeout Handling

SparkTrials supports timeouts for the optimization process:

```mermaid
graph TD
    A["Start Optimization"] --> B["Run trials in parallel"]
    B --> C{"Timeout reached?"}
    C -- "No" --> B
    C -- "Yes" --> D{"Spark supports\njob cancellation?"}
    D -- "Yes" --> E["Cancel all running jobs"]
    D -- "No" --> F["Wait for running jobs\nto complete"]
    E --> G["Mark running trials as CANCELLED"]
    F --> G
    G --> H["Return best result so far"]
```

Sources: [hyperopt/spark.py:423-483](), [hyperopt/spark.py:629-646]().

### Early Stopping

SparkTrials supports early stopping through:

1. Timeout-based stopping - Stops when a specified time limit is reached
2. Loss threshold stopping - Stops when a trial achieves loss below specified threshold
3. Custom early stopping functions - User-provided functions that can stop based on arbitrary criteria

Sources: [hyperopt/spark.py:423-457]().

## Job Cancellation Support

SparkTrials has built-in support for cancelling Spark jobs when needed:

- Uses Spark's job group mechanism to track and cancel related jobs
- Falls back gracefully when job cancellation is not supported by the Spark version
- Provides appropriate diagnostics when jobs are cancelled

This feature is particularly important for implementing timeout functionality and for allowing users to stop long-running optimization processes.

Sources: [hyperopt/spark.py:103-140](), [hyperopt/spark.py:629-646]().

## Usage Example

To use SparkTrials with Hyperopt, you replace the standard Trials object with SparkTrials in your `fmin` call:

```python
from hyperopt import fmin, tpe, hp, SparkTrials

# Define the objective function
def objective(params):
    x, y = params['x'], params['y']
    return x**2 + y**2

# Define the search space
space = {
    'x': hp.uniform('x', -10, 10),
    'y': hp.uniform('y', -10, 10)
}

# Create a SparkTrials object with desired parallelism
spark_trials = SparkTrials(parallelism=4)

# Run the optimization
best = fmin(
    fn=objective,
    space=space,
    algo=tpe.suggest,
    max_evals=100,
    trials=spark_trials
)
```

Sources: [hyperopt/tests/integration/test_spark.py:196-199](), [hyperopt/tests/integration/test_spark.py:317-336]().

## Error Handling

SparkTrials provides comprehensive error handling for various scenarios:

1. **Task Failures** - When a trial evaluation raises an exception, it's properly captured and recorded
2. **Worker Failures** - Resilient to executor failures through Spark's built-in fault tolerance
3. **Timeouts** - Ability to cancel running jobs if they exceed the allocated time
4. **Initialization Errors** - Validates that Spark is available and properly configured

Sources: [hyperopt/spark.py:383-416](), [hyperopt/spark.py:90-103]().

## Limitations and Considerations

When using SparkTrials, keep these points in mind:

1. **Resource Utilization**: Each trial runs as a complete Spark job, which may not be efficient for very short-running objective functions due to job scheduling overhead.

2. **Spark Version Compatibility**: Some features like job cancellation require specific Spark versions.

3. **Serialization**: Objective functions, search spaces, and results must be serializable to work with Spark.

4. **Attachments**: SparkTrials does not support trial attachments, as indicated by the exception raised in `trial_attachments`.

5. **PySpark Requirement**: SparkTrials explicitly checks that PySpark classes are available and raises an informative error if they're not.

Sources: [hyperopt/spark.py:90-140](), [hyperopt/spark.py:219-220]().

## Internal Thread Management

SparkTrials uses a multi-threaded approach to manage Spark jobs:

```mermaid
graph TD
    A["Main Thread"] --> B["Dispatcher Thread"]
    B --> C1["Task Thread 1"]
    B --> C2["Task Thread 2"]
    B --> C3["Task Thread N"]
    C1 --> D1["Spark Job 1"]
    C2 --> D2["Spark Job 2"]
    C3 --> D3["Spark Job N"]
    D1 --> E1["Trial Result 1"]
    D2 --> E2["Trial Result 2"]
    D3 --> E3["Trial Result N"]
```

- The dispatcher thread polls for new tasks and launches them
- Each task runs in its own thread and submits a Spark job
- Results are collected and recorded back in the SparkTrials object

This threading model allows SparkTrials to manage multiple concurrent Spark jobs while still providing centralized control through the dispatcher thread.

Sources: [hyperopt/spark.py:474-489](), [hyperopt/spark.py:510-617](), [hyperopt/spark.py:648-658]().

---

# Page: Random Distributions and Criteria

# Random Distributions and Criteria

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/criteria.py](hyperopt/criteria.py)
- [hyperopt/rdists.py](hyperopt/rdists.py)

</details>



## Purpose and Scope

This document explains the probability distributions and evaluation criteria used in Hyperopt for hyperparameter optimization. It covers custom distributions defined in Hyperopt that extend scipy.stats and the optimization criteria that guide the search algorithms in selecting promising hyperparameter configurations. For information about search space definition with these distributions, see [Search Space Definition](#2.1).

## Random Distributions

Hyperopt extends the standard distributions available in scipy.stats with additional distributions tailored for hyperparameter optimization. These distributions, defined in `rdists.py`, provide flexible ways to sample from different probability distributions, particularly for quantized parameters (parameters that can only take discrete values).

```mermaid
graph TD
    subgraph "Random Distributions in Hyperopt"
        subgraph "Continuous Distributions"
            loguniform["loguniform_gen
            Y = e^X where X ~ U(low, high)"]
            lognorm["lognorm_gen
            Extended scipy lognormal"]
        end
        
        subgraph "Quantized Distributions"
            quniform["quniform_gen
            Y = q * round(X / q) where X ~ U(low, high)"]
            qloguniform["qloguniform_gen
            Y = q * round(e^X / q) where X ~ U(low, high)"]
            qnormal["qnormal_gen
            Y = q * round(X / q) where X ~ N(mu, sigma)"]
            qlognormal["qlognormal_gen
            Y = q * round(e^X / q) where X ~ N(mu, sigma)"]
        end
    end
    
    loguniform --> qloguniform
    lognorm --> qlognormal
```

Sources: [hyperopt/rdists.py:13-277]()

### Continuous Distributions

#### loguniform Distribution

The `loguniform_gen` class implements a log-uniform distribution where Y = e^X and X ~ U(low, high). This distribution is useful for sampling values across several orders of magnitude, such as learning rates or regularization parameters.

```python
# Core methods in loguniform_gen
_rvs: Generates random samples from the distribution
_pdf: Computes the probability density function
_logpdf: Computes the log probability density function
_cdf: Computes the cumulative distribution function
```

Sources: [hyperopt/rdists.py:13-34]()

#### lognorm Distribution

The `lognorm_gen` class extends scipy's lognormal distribution to make it more convenient for use in Hyperopt's sampling framework. It provides a lognormal distribution parameterized directly by mu and sigma.

Sources: [hyperopt/rdists.py:35-54]()

### Quantized Distributions

Quantized distributions generate discrete values that are multiples of some quantum q. These are particularly useful for integer hyperparameters or parameters that must be discretized to certain steps.

#### quniform Distribution

The `quniform_gen` class implements a quantized uniform distribution where Y = q * round(X / q) and X ~ U(low, high). This is useful for integer hyperparameters with a uniform prior over a range.

```python
# Core methods in quniform_gen
pmf: Computes the probability mass function
logpmf: Computes the log probability mass function
rvs: Generates random samples from the distribution
```

Sources: [hyperopt/rdists.py:80-122]()

#### qloguniform Distribution

The `qloguniform_gen` class implements a quantized log-uniform distribution where Y = q * round(e^X / q) and X ~ U(low, high). This is useful for integer hyperparameters that range over several orders of magnitude.

Sources: [hyperopt/rdists.py:124-177]()

#### qnormal Distribution

The `qnormal_gen` class implements a quantized normal distribution where Y = q * round(X / q) and X ~ N(mu, sigma). This is useful when integer values should be centered around some mean value with decreasing probability further from the mean.

Sources: [hyperopt/rdists.py:180-221]()

#### qlognormal Distribution

The `qlognormal_gen` class implements a quantized log-normal distribution where Y = q * round(e^X / q) and X ~ N(mu, sigma). This is useful for integer hyperparameters that should be concentrated around a certain order of magnitude.

Sources: [hyperopt/rdists.py:224-266]()

### Implementation Details

Each distribution implements key methods required for both sampling and probability calculations:

- `rvs`: Random variate sampling - generates random values from the distribution
- `pmf`/`pdf`: Probability mass/density function - computes the probability at a given point
- `logpmf`/`logpdf`: Log probability - computes the log probability (numerically more stable)
- `cdf`: Cumulative distribution function - computes the probability of values less than or equal to a given value

## Optimization Criteria

Hyperopt uses several criteria to guide the search for optimal hyperparameters. These criteria, defined in `criteria.py`, help determine which points in the search space should be evaluated next.

```mermaid
graph TB
    subgraph "Optimization Criteria"
        subgraph "Expected Improvement (EI)"
            ei_emp["EI_empirical
            Calculates EI from samples"]
            ei_gauss_emp["EI_gaussian_empirical
            Empirical EI for Gaussian"]
            ei_gauss["EI_gaussian
            Analytical EI for Gaussian"]
            logei_gauss["logEI_gaussian
            Log of EI (prevents underflow)"]
        end
        
        subgraph "Upper Confidence Bound"
            ucb["UCB
            mean + zscore * sqrt(var)"]
        end
    end
    
    subgraph "Usage in Algorithms"
        tpe["TPE Algorithm"]
        rand["Random Search"]
        anneal["Simulated Annealing"]
    end
    
    ei_emp --> ei_gauss_emp
    ei_gauss_emp --> ei_gauss
    ei_gauss --> logei_gauss
    
    logei_gauss --> tpe
    ucb --> tpe
```

Sources: [hyperopt/criteria.py:1-97]()

### Expected Improvement (EI)

Expected Improvement is a key criterion in Bayesian optimization that measures the expected amount by which an evaluation will improve upon the current best observed value.

#### EI_empirical

The `EI_empirical` function calculates the expected improvement empirically from a set of samples. It measures the average improvement over a threshold.

```python
def EI_empirical(samples, thresh):
    improvement = np.maximum(samples - thresh, 0)
    return improvement.mean()
```

Sources: [hyperopt/criteria.py:8-14]()

#### EI_gaussian_empirical

The `EI_gaussian_empirical` function estimates the expected improvement of a Gaussian distribution empirically by generating random samples.

Sources: [hyperopt/criteria.py:17-22]()

#### EI_gaussian

The `EI_gaussian` function calculates the expected improvement of a Gaussian distribution analytically, which is more efficient than the empirical approach.

```python
def EI_gaussian(mean, var, thresh):
    sigma = np.sqrt(var)
    score = (mean - thresh) / sigma
    n = scipy.stats.norm
    return sigma * (score * n.cdf(score) + n.pdf(score))
```

Sources: [hyperopt/criteria.py:25-33]()

#### logEI_gaussian

The `logEI_gaussian` function calculates the logarithm of the expected improvement, which helps avoid numerical underflow in cases where the expected improvement is extremely small.

Sources: [hyperopt/criteria.py:36-83]()

### Upper Confidence Bound (UCB)

The Upper Confidence Bound criterion balances exploration and exploitation by favoring points with high predicted means or high uncertainty.

```python
def UCB(mean, var, zscore):
    return mean + np.sqrt(var) * zscore
```

The `zscore` parameter controls the trade-off between exploration (high uncertainty) and exploitation (high mean).

Sources: [hyperopt/criteria.py:86-93]()

## Integration with Search Algorithms

The distributions and criteria described in this document are integral components of Hyperopt's search algorithms. Here's how they fit together:

```mermaid
flowchart TD
    subgraph "Search Space Definition"
        hp["hp.* Functions"]
        rdists["Random Distributions
        loguniform, quniform, etc."]
    end
    
    subgraph "Search Algorithms"
        tpe["TPE Algorithm"]
        random["Random Search"]
        anneal["Simulated Annealing"]
    end
    
    subgraph "Optimization Criteria"
        ei["Expected Improvement"]
        ucb["Upper Confidence Bound"]
    end
    
    subgraph "Evaluation Process"
        suggest["Suggest Parameters"]
        evaluate["Evaluate Objective"]
        update["Update Model"]
    end
    
    hp --> rdists
    rdists --> suggest
    
    suggest --> evaluate
    evaluate --> update
    update --> suggest
    
    tpe --> suggest
    random --> suggest
    anneal --> suggest
    
    ei --> tpe
    ucb --> tpe
```

Sources: [hyperopt/rdists.py:13-277](), [hyperopt/criteria.py:1-97]()

### Usage Example

When defining a search space in Hyperopt, you use the probability distributions indirectly through the `hp.*` functions. The search algorithms then use these distributions together with optimization criteria to guide the search process.

| Distribution | hp Function | Usage Example |
|--------------|-------------|---------------|
| loguniform | hp.loguniform | `hp.loguniform('learning_rate', -5, 0)` |
| quniform | hp.quniform | `hp.quniform('num_layers', 1, 5, 1)` |
| qloguniform | hp.qloguniform | `hp.qloguniform('num_units', 3, 8, 1)` |
| qnormal | hp.qnormal | `hp.qnormal('dropout', 0.5, 0.1, 0.05)` |
| qlognormal | hp.qlognormal | `hp.qlognormal('num_units', 6, 1, 1)` |

## Technical Implementation Details

The random distribution classes in Hyperopt are designed to either extend or complement the distributions provided by scipy.stats. Some extend existing scipy.stats classes (like `lognorm_gen`), while others are implemented from scratch (like the quantized distributions).

For the quantized distributions, the implementation uses a probability mass function (PMF) that handles the discretization of the continuous distributions. A utility function `safe_int_cast` ensures that quantized values are correctly converted to integers.

Sources: [hyperopt/rdists.py:13-277]()

Similarly, the criteria functions are implemented with careful attention to numerical stability, particularly in the case of `logEI_gaussian`, which avoids underflow in cases where the threshold is far from the mean.

Sources: [hyperopt/criteria.py:1-97]()

## Summary

Hyperopt's random distributions and criteria form the foundation of its hyperparameter optimization capabilities. The custom distributions allow for flexible search space definitions, while the optimization criteria guide the search algorithms towards promising areas of the search space. Together, they enable Hyperopt to efficiently optimize hyperparameters for machine learning models.

---

# Page: Visualization and Analysis

# Visualization and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/hp.py](hyperopt/hp.py)
- [hyperopt/plotting.py](hyperopt/plotting.py)
- [hyperopt/pyll_utils.py](hyperopt/pyll_utils.py)

</details>



This document covers the visualization and analysis capabilities in Hyperopt, detailing the functions and utilities available for interpreting optimization results. These tools help you understand the performance of different hyperparameter configurations, analyze optimization progress, and visualize relationships between parameters and performance metrics.

## Overview of Visualization Components

Hyperopt provides several visualization functions to analyze optimization results. These functions work with the `Trials` object, which stores the history of optimization runs and their results.

```mermaid
flowchart TD
    subgraph "Data Source"
        trials["Trials Object"]
    end
    
    subgraph "Visualization Functions"
        plot_history["main_plot_history()"]
        plot_histogram["main_plot_histogram()"]
        plot_vars["main_plot_vars()"]
        plot_attachment["main_plot_1D_attachment()"]
    end
    
    subgraph "Visualization Output"
        loss_history["Loss vs. Time Plot"]
        histogram["Loss Histogram"]
        var_correlation["Parameter-Loss Relationships"]
        attachment_plot["Trial Attachment Visualization"]
    end
    
    trials -->|"provides data"| plot_history
    trials -->|"provides data"| plot_histogram
    trials -->|"provides data"| plot_vars
    trials -->|"provides data"| plot_attachment
    
    plot_history --> loss_history
    plot_histogram --> histogram
    plot_vars --> var_correlation
    plot_attachment --> attachment_plot
```

Sources: [hyperopt/plotting.py:30-56](), [hyperopt/plotting.py:59-80](), [hyperopt/plotting.py:83-167](), [hyperopt/plotting.py:170-251]()

## Loss History Visualization

The `main_plot_history` function visualizes the progression of loss values throughout the optimization process, allowing you to see how the optimization algorithm approaches better solutions over time.

### Function Signature and Usage

```python
main_plot_history(trials, do_show=True, status_colors=None, title="Loss History")
```

Key features:
- Plots loss values against the sequence of trials
- Color-codes points based on trial status (new, running, successful, failed)
- Shows a horizontal line indicating the average best error
- Customizable title

### Implementation Details

The function retrieves loss values and statuses from the `Trials` object, plots them as a scatter plot, and adds a horizontal line for the average best error. Different colors represent different trial statuses, providing a quick visual overview of successful vs. failed trials.

Sources: [hyperopt/plotting.py:30-56]()

## Loss Distribution Histogram

The `main_plot_histogram` function creates a histogram of loss values, helping you understand the distribution of performance across all trials.

### Function Signature and Usage

```python
main_plot_histogram(trials, do_show=True, title="Loss Histogram")
```

Key features:
- Creates a histogram showing the frequency of different loss values
- Helps identify common performance ranges
- Provides insights into the overall optimization landscape

Sources: [hyperopt/plotting.py:59-80]()

## Hyperparameter-Loss Relationship Visualization

The `main_plot_vars` function visualizes the relationship between individual hyperparameters and the resulting loss values, which is crucial for understanding the impact of each parameter on model performance.

### Function Signature and Usage

```python
main_plot_vars(
    trials,
    do_show=True,
    fontsize=10,
    colorize_best=None,
    columns=5,
    arrange_by_loss=False
)
```

Key features:
- Creates a subplot for each hyperparameter
- Plots parameter values against loss or trial index
- Can color-code points based on loss value
- Automatically handles log-distributed parameters
- Customizable layout with adjustable columns

### Data Flow in Hyperparameter Analysis

```mermaid
flowchart TD
    trials["Trials Object"] -->|"extract"| idxs_vals["Parameter IDs and Values"]
    trials -->|"extract"| losses["Loss Values"]
    
    idxs_vals -->|"for each parameter"| param_plots["Parameter Plots"]
    losses -->|"determine color"| color_coding["Color Coding"]
    
    color_coding --> param_plots
    param_plots -->|"arrange in grid"| final_plot["Final Visualization"]
```

Sources: [hyperopt/plotting.py:83-167]()

## Trial Attachment Visualization

The `main_plot_1D_attachment` function visualizes 1D data attachments stored with trials, which is useful for time series data or any sequential data generated during evaluation.

### Function Signature and Usage

```python
main_plot_1D_attachment(
    trials,
    attachment_name,
    do_show=True,
    colorize_by_loss=True,
    max_darkness=0.5,
    num_trails=None,
    preprocessing_fn=lambda x: x,
    line_width=0.1
)
```

Key features:
- Plots 1D data attachments from specified trials
- Can colorize lines based on loss values
- Supports preprocessing of data before plotting
- Option to select a subset of trials for clearer visualization
- Automatically adds a legend for small numbers of trials

Sources: [hyperopt/plotting.py:170-251]()

## Visualization Workflow

This diagram illustrates a typical workflow for analyzing Hyperopt optimization results:

```mermaid
flowchart TD
    run_opt["Run Optimization with fmin()"]
    --> collect_trials["Collect Trials Object"]
    
    collect_trials --> step1["1. Plot Loss History"]
    collect_trials --> step2["2. Plot Loss Histogram"]
    collect_trials --> step3["3. Analyze Parameter-Loss Relationships"]
    collect_trials --> step4["4. Visualize Trial Attachments (if any)"]
    
    step1 & step2 & step3 & step4 --> interpret["Interpret Results"]
    
    interpret --> decisions{{"Make Decisions"}}
    
    decisions -->|"Refine Search Space"| new_space["Adjust Search Space"]
    decisions -->|"Use Best Parameters"| deploy["Deploy Model"]
    
    new_space --> run_opt
```

## Customizing Visualizations

The visualization functions in Hyperopt are designed to work with matplotlib and can be customized in several ways:

1. All visualization functions have a `do_show` parameter that, when set to `False`, allows you to make further adjustments to the plot before displaying it.
2. The color scheme for trial statuses can be customized by providing a `status_colors` dictionary to `main_plot_history`.
3. For `main_plot_vars`, you can adjust the font size, number of columns, and coloring scheme.
4. The `main_plot_1D_attachment` function allows customization of line width, coloring, and preprocessing of the attachment data.

### Color Mapping for Trial Statuses

The default status colors are defined as:

```python
default_status_colors = {
    base.STATUS_NEW: "k",      # Black for new trials
    base.STATUS_RUNNING: "g",  # Green for running trials
    base.STATUS_OK: "b",       # Blue for successful trials
    base.STATUS_FAIL: "r",     # Red for failed trials
}
```

Sources: [hyperopt/plotting.py:22-27]()

## Integration with the Hyperopt Ecosystem

```mermaid
flowchart LR
    subgraph "Core Optimization"
        fmin["fmin()"]
        trials["Trials Object"]
        domain["Domain"]
        algo["Search Algorithm"]
    end
    
    subgraph "Visualization & Analysis"
        plot_history["main_plot_history()"]
        plot_histogram["main_plot_histogram()"]
        plot_vars["main_plot_vars()"]
        plot_attachment["main_plot_1D_attachment()"]
    end
    
    fmin -->|"generates"| trials
    trials -->|"provides data"| plot_history
    trials -->|"provides data"| plot_histogram
    trials -->|"provides data"| plot_vars
    trials -->|"provides data"| plot_attachment
    
    domain -->|"defines parameters"| fmin
    algo -->|"guides search"| fmin
```

Sources: [hyperopt/plotting.py:30-251]()

## Summary

Hyperopt provides a comprehensive set of visualization tools for analyzing optimization results:

1. **Loss History** - Track optimization progress over time
2. **Loss Histogram** - Understand the distribution of performance
3. **Parameter-Loss Relationships** - Identify influential parameters
4. **Attachment Visualization** - Visualize custom data from trials

These tools help you interpret optimization results, understand the behavior of different hyperparameters, and make informed decisions about further optimization or final parameter selection.

To learn more about the `Trials` object that provides data for these visualizations, see [Trials Management](#2.2).

---

# Page: Advanced: Pyll Expression System

# Advanced: Pyll Expression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/pyll/base.py](hyperopt/pyll/base.py)
- [hyperopt/pyll/stochastic.py](hyperopt/pyll/stochastic.py)
- [hyperopt/pyll/tests/test_base.py](hyperopt/pyll/tests/test_base.py)
- [hyperopt/pyll/tests/test_stochastic.py](hyperopt/pyll/tests/test_stochastic.py)

</details>



## Purpose and Scope

This document provides a technical deep dive into the Pyll (Python Lambda Lisp) expression system that powers Hyperopt. Pyll is a domain-specific language for defining complex, hierarchical hyperparameter search spaces and the computational graphs used by Hyperopt's optimization algorithms. 

If you're looking for information about defining search spaces for practical use, see [Search Space Definition](#2.1). This document focuses on the internal implementation and advanced usage of the Pyll system.

## What is Pyll?

Pyll is a domain-specific expression graph system designed to:

1. Represent hyperparameter search spaces as computational graphs
2. Enable lazy evaluation of expressions
3. Support stochastic (random) expressions for sampling from probability distributions
4. Allow manipulation of expression graphs for optimization purposes

The name "Pyll" stands for "Python Lambda Lisp" and reflects its Lisp-like approach to building expression trees.

Sources: [hyperopt/pyll/base.py:1-5]()

## Core Components

```mermaid
classDiagram
    class "Apply" {
        +name: string
        +pos_args: list
        +named_args: list
        +o_len: int
        +pure: bool
        +define_params: dict
        +eval()
        +inputs()
        +clone_from_inputs()
    }
    
    class "Literal" {
        +_obj: any
        +eval()
    }
    
    class "Lambda" {
        +name: string
        +params: list
        +expr: Apply
        +__call__()
    }
    
    class "SymbolTable" {
        +_impls: dict
        +define()
        +define_pure()
        +inject()
    }
    
    Literal --|> Apply
    Apply --o Apply: inputs
    Lambda --o Apply: expr
    SymbolTable --* "SymbolTableEntry": creates
```

**Diagram: Core Pyll Classes and Relationships**

Sources: [hyperopt/pyll/base.py:32-187](), [hyperopt/pyll/base.py:219-601]()

### Apply Nodes

The core building block of Pyll expressions is the `Apply` class, representing an application of a function to arguments. Each `Apply` node:

- Has a name (function to apply)
- Contains positional and named arguments (which are also `Apply` nodes)
- May have metadata about output length (`o_len`) and purity (`pure`)
- Forms part of a directed acyclic graph (DAG) of computations

Sources: [hyperopt/pyll/base.py:219-518]()

### Literals

A `Literal` is a special type of `Apply` node that simply wraps a Python value. It acts as a leaf node in the expression graph.

```python
# Example of a literal in the system
a = Literal(5)  # Represents the constant value 5
```

Sources: [hyperopt/pyll/base.py:528-577]()

### Lambdas

The `Lambda` class represents anonymous functions, similar to Python's lambdas but designed to work within the Pyll expression system.

```python
# Example of Lambda definition in Pyll
factorial = Lambda(
    "Fact",  # name
    [("x", p0)],  # parameters
    expr=scope.switch(p0 > 1, p0 * scope.apply("Fact", p0 - 1), 1)  # recursive definition
)
```

Sources: [hyperopt/pyll/base.py:580-601](), [hyperopt/pyll/tests/test_base.py:232-242]()

### Symbol Table

The `SymbolTable` serves as a registry for functions and operations that can be used in Pyll expressions. The global `scope` object is an instance of `SymbolTable` and provides the primary interface for building Pyll expressions.

Sources: [hyperopt/pyll/base.py:32-173](), [hyperopt/pyll/base.py:190]()

## Expression Graph System

```mermaid
graph TD
    subgraph "Pyll Expression Graph"
        A["Apply Node (Function)"] --> B["Apply Node (Argument 1)"]
        A --> C["Apply Node (Argument 2)"]
        B --> D["Literal (Value)"]
        C --> E["Apply Node (Nested)"]
        E --> F["Literal (Value)"]
    end
    
    subgraph "Graph Operations"
        G["as_apply()"] --> H["Convert Python objects to Apply nodes"]
        I["dfs()"] --> J["Depth-first search of graph"]
        K["toposort()"] --> L["Topological ordering of nodes"]
        M["clone()"] --> N["Copy expression graphs"]
        O["rec_eval()"] --> P["Evaluate expression graphs"]
    end
```

**Diagram: Pyll Expression Graph Structure and Operations**

Sources: [hyperopt/pyll/base.py:193-216](), [hyperopt/pyll/base.py:670-702](), [hyperopt/pyll/base.py:705-753](), [hyperopt/pyll/base.py:764-924]()

### Creating Expressions

Expressions are created through:

1. Direct instantiation of `Apply` or `Literal` objects
2. Using the `as_apply` function to convert Python objects
3. Using predefined functions in the `scope` object

```python
# Three ways to create the expression "a + b":
node1 = scope.add(scope.literal(3), scope.literal(4))  # Using scope
node2 = Apply("add", [Literal(3), Literal(4)], [])     # Direct instantiation
node3 = as_apply(3) + as_apply(4)                      # Operator overloading
```

Sources: [hyperopt/pyll/base.py:193-216](), [hyperopt/pyll/base.py:521-525]()

### Graph Traversal

Pyll provides functions for traversing and analyzing expression graphs:

- `dfs`: Performs depth-first search and returns nodes in post-order
- `toposort`: Returns nodes in topological order (dependencies first)

Sources: [hyperopt/pyll/base.py:670-702]()

### Expression Evaluation

The `rec_eval` function recursively evaluates an expression graph by:

1. Traversing the graph in dependency order
2. Evaluating each node using the appropriate function from the symbol table
3. Storing intermediate results in a memo dictionary to avoid redundant computation

This evaluation strategy allows for lazy, efficient execution of complex expressions.

Sources: [hyperopt/pyll/base.py:764-924]()

## Stochastic Functions

```mermaid
graph TB
    subgraph "Stochastic Functions"
        direction TB
        A["hp.uniform(low, high)"] --> B["scope.uniform"]
        C["hp.normal(mu, sigma)"] --> D["scope.normal"]
        E["hp.choice(options)"] --> F["scope.categorical/one_of"]
        G["hp.randint(upper)"] --> H["scope.randint"]
    end
    
    subgraph "Implementation"
        direction TB
        B --> I["@implicit_stochastic decorator"]
        D --> I
        F --> I
        H --> I
        I --> J["recursive_set_rng_kwarg()"]
        J --> K["sample()"]
    end
    
    subgraph "Evaluation"
        direction TB
        K --> L["Clone expression"]
        L --> M["Inject RNG"]
        M --> N["rec_eval()"]
    end
```

**Diagram: Stochastic Function System in Pyll**

Sources: [hyperopt/pyll/stochastic.py:20-190](), [hyperopt/pyll/stochastic.py:193-208]()

### Random Variables

Pyll includes a system for defining stochastic nodes that represent random variables:

- `uniform`, `normal`, `categorical`, etc. are functions that create stochastic nodes
- These nodes are marked with the `@implicit_stochastic` decorator
- When evaluated, they generate random values based on their parameters

Sources: [hyperopt/pyll/stochastic.py:30-156]()

### Random Number Generator Injection

The stochastic system works by:

1. Creating expression graphs with stochastic nodes
2. Prior to evaluation, injecting a random number generator (RNG) into all stochastic nodes
3. Evaluating the graph, which results in random values being generated

This approach allows deterministic reproducibility when the same RNG seed is used.

Sources: [hyperopt/pyll/stochastic.py:173-190](), [hyperopt/pyll/stochastic.py:193-208]()

### Sampling from Expressions

The `sample` function provides a convenient way to draw random samples from a stochastic Pyll expression:

```python
expr = scope.uniform(0, 1) + scope.normal(0, 1)
value = sample(expr, rng=np.random.default_rng(42))  # Reproducible random sample
```

Sources: [hyperopt/pyll/stochastic.py:193-208](), [hyperopt/pyll/tests/test_stochastic.py:43-69]()

## Expression Graph Manipulation

```mermaid
flowchart TB
    subgraph "Source Expression"
        A1["Add Node"] --> B1["Literal(3)"]
        A1 --> C1["Mul Node"]
        C1 --> D1["Literal(4)"]
        C1 --> E1["Literal(5)"]
    end
    
    subgraph "Graph Operations"
        F["clone()"] --> G["Create exact copy"]
        H["clone_merge()"] --> I["Copy with optimization"]
    end
    
    subgraph "Modified Expression"
        A2["Add Node"] --> B2["Literal(3)"]
        A2 --> C2["Mul Node"]
        C2 --> D2["Literal(4)"]
        C2 --> E2["Literal(5)"]
    end
    
    Source Expression --> Graph Operations
    Graph Operations --> Modified Expression
```

**Diagram: Expression Graph Manipulation**

Sources: [hyperopt/pyll/base.py:705-753]()

### Cloning Expressions

Pyll provides functions to create copies of expression graphs:

- `clone`: Creates an exact copy of an expression graph
- `clone_merge`: Creates an optimized copy, potentially merging identical subexpressions

These functions are essential for manipulating expressions safely without modifying the originals.

Sources: [hyperopt/pyll/base.py:705-753](), [hyperopt/pyll/tests/test_base.py:278-296]()

### Operator Overloading

Pyll's `Apply` class overloads Python operators to enable natural syntax for building expressions:

```python
a = as_apply(3)
b = as_apply(4)
expr = a + b * (a - b)  # Creates an expression tree
```

This makes building complex expressions more intuitive.

Sources: [hyperopt/pyll/base.py:447-515]()

## Integration with Hyperopt

```mermaid
graph TD
    subgraph "Hyperopt Core"
        A["fmin()"] --> B["Domain"]
        B --> C["Search Space"]
        C --> D["Pyll Expression System"]
    end
    
    subgraph "Search Algorithms"
        E["TPE"] --> F["Search Space Model"]
        F --> G["Sample New Points"]
        G --> D
    end
    
    subgraph "Pyll Applications"
        D --> H["Represent Search Spaces"]
        D --> I["Evaluate Objective Functions"]
        D --> J["Model Probability Distributions"]
    end
```

**Diagram: Pyll's Role in Hyperopt**

The Pyll expression system serves several critical roles in Hyperopt:

1. **Search Space Definition**: Hyperopt's `hp.*` functions create Pyll expressions that define the structure of the search space
2. **Stochastic Sampling**: Search algorithms use Pyll to sample from probability distributions
3. **Conditional Parameters**: Pyll's `switch` function enables conditional parameters in the search space
4. **Objective Function Transformation**: Pyll can be used to transform objective functions

Sources: [hyperopt/pyll/stochastic.py:30-156]()

## Performance Considerations

### Graph Optimization

Pyll includes mechanisms for optimizing expression graphs:

- `clone_merge`: Can combine identical subexpressions to reduce graph size
- Memoization during evaluation to avoid redundant computation
- Optional garbage collection during evaluation to free memory

Sources: [hyperopt/pyll/base.py:705-753](), [hyperopt/pyll/base.py:764-924]()

### Limitations

- Cyclic dependencies are not supported (`toposort` will raise an exception)
- Extremely large expression graphs may impact performance
- Default maximum program length is 100,000 nodes to prevent infinite loops

Sources: [hyperopt/pyll/base.py:21](), [hyperopt/pyll/base.py:788-794]()

## Advanced Usage Examples

### Defining Custom Functions

```python
# Register a new function in the symbol table
@scope.define_pure
def custom_function(a, b):
    return a * a + b * b

# Use it in expressions
expr = scope.custom_function(scope.uniform(0, 1), scope.normal(0, 1))
```

Sources: [hyperopt/pyll/base.py:113-145]()

### Recursive Functions

Pyll supports recursive function definitions, enabling complex algorithms:

```python
# Define factorial recursively
scope.define(
    Lambda(
        "Fact",
        [("x", p0)],
        expr=scope.switch(p0 > 1, p0 * scope.apply("Fact", p0 - 1), 1)
    )
)

# Use it
factorial_5 = scope.Fact(5)  # Expression that evaluates to 120
```

Sources: [hyperopt/pyll/tests/test_base.py:232-242]()

## Conclusion

The Pyll expression system is a powerful and flexible foundation for Hyperopt, enabling the representation of complex search spaces and supporting the stochastic operations needed for hyperparameter optimization. While most users will interact with Pyll indirectly through the more user-friendly `hp.*` functions, understanding the underlying expression system can be valuable for advanced usage scenarios and extending Hyperopt's capabilities.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/graph_viz.py](hyperopt/graph_viz.py)
- [hyperopt/main.py](hyperopt/main.py)

</details>



This document describes the command-line interface (CLI) provided by Hyperopt for running hyperparameter optimization from the terminal. The CLI allows users to execute hyperparameter searches, visualize results, and manage experiments without writing Python code.

For information about the core optimization process, see [Core Optimization Process](#2), and for distributed execution, see [Distributed and Parallel Execution](#4).

## Overview

Hyperopt provides a command-line interface through entry points defined in the `main.py` module. The CLI supports multiple commands, including running searches, generating visualizations, and managing experiment states through serialization.

```mermaid
graph TD
    subgraph "CLI Entry Points"
        CLI["Command Line Interface"]
        CLI --> Search["hyperopt-search"]
        CLI --> Plot["hyperopt-plot-history"]
        CLI --> Dryrun["hyperopt-dryrun"]
    end
    
    subgraph "Command Handlers"
        Search --> MainSearch["main_search()"]
        Plot --> PlotHistory["main_plot_history()"]
        Dryrun --> MainDryrun["main_dryrun()"]
    end
    
    subgraph "Core Components"
        MainSearch --> SerialExp["SerialExperiment"]
        SerialExp --> Bandit["Bandit (Search Space)"]
        SerialExp --> BanditAlgo["BanditAlgorithm (Search Algorithm)"]
    end
    
    subgraph "State Management"
        MainSearch --> LoadExp["Load Experiment"]
        MainSearch --> SaveExp["Save Experiment"]
    end
```

Sources: [hyperopt/main.py:107-135]()

## Command Structure

The Hyperopt CLI follows a command-subcommand structure where the first argument specifies which operation to perform. The main dispatcher function routes the command to the appropriate handler.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Entry Point"
    participant Dispatcher as "main() Dispatcher"
    participant Handler as "Command Handler"
    participant Core as "Hyperopt Core"
    
    User->>CLI: Invoke with command
    CLI->>Dispatcher: Forward command
    Dispatcher->>Dispatcher: Look up handler function
    Dispatcher->>Handler: Call handler with remaining args
    Handler->>Core: Initialize experiment
    Handler->>Core: Run experiment
    Core-->>Handler: Return results
    Handler-->>User: Save results/display output
```

Sources: [hyperopt/main.py:108-129]()

## Available Commands

### search

The `search` command is the primary CLI interface for running hyperparameter optimization. It requires a bandit (search space) and a bandit algorithm specification.

Example usage:
```
hyperopt-search my_bandit.json my_algorithm.json --steps 200 --save experiment.pkl
```

The command supports the following options:

| Option | Default | Description |
|--------|---------|-------------|
| `--load` | "" | Path to a pickled experiment to resume |
| `--save` | "experiment.pkl" | Path where to save the experiment after completion |
| `--steps` | 100 | Number of trials to run before exiting |
| `--workdir` | "~/.hyperopt.workdir" | Directory for temporary work files |
| `--bandit-argfile` | None | Path to a file with arguments for the bandit constructor |
| `--bandit-algo-argfile` | None | Path to a file with arguments for the algorithm constructor |

Sources: [hyperopt/main.py:29-106]()

### dryrun and plot_history

The CLI also supports `dryrun` and `plot_history` commands, which are referenced in the code but not fully documented in the provided file snippets.

- `dryrun`: Likely checks if an experiment can be run without actually executing trials
- `plot_history`: Visualizes the history of an optimization run

Sources: [hyperopt/main.py:116-117]()

## Command Processing Flow

When a command is executed, Hyperopt processes it through the following steps:

```mermaid
flowchart TD
    A["Parse Command Line Arguments"] --> B{"Command = search?"}
    B -->|Yes| C["Parse Bandit & Algorithm JSON"]
    B -->|No| D{"Command = dryrun/plot_history?"}
    D -->|Yes| E["Handle other commands"]
    D -->|No| F["Error: Unrecognized command"]
    
    C --> G{"Load option specified?"}
    G -->|Yes| H["Load existing experiment"]
    G -->|No| I["Create new experiment"]
    
    H --> J["Run experiment for specified steps"]
    I --> J
    
    J --> K{"Save option specified?"}
    K -->|Yes| L["Save experiment to file"]
    K -->|No| M["Exit without saving"]
    
    E --> N["Execute corresponding handler"]
```

Sources: [hyperopt/main.py:29-106]()

## JSON Specification Format

Hyperopt's CLI requires JSON specifications for the bandit (search space) and algorithm. These specifications are used to instantiate the corresponding Python objects.

For the bandit and algorithm specification, you can either:
1. Provide a JSON string directly that can be resolved to a Python object
2. Provide argument files with more complex configurations

### Argument File Format

The argument files should contain pickled dictionaries with the following structure:

```python
{
    'args': (arg1, arg2, ...),  # Tuple of positional arguments
    'kwargs': {                 # Dictionary of keyword arguments
        'param1': value1,
        'param2': value2,
        ...
    }
}
```

Sources: [hyperopt/main.py:62-79]()

## Visualization through Command Line

Hyperopt provides command-line tools for visualizing hyperparameter relationships using Graphviz's dot language. While not directly exposed as a CLI command in the provided code, the `dot_hyperparameters` function can be used to generate visualization specifications.

```mermaid
graph TD
    subgraph "Visualization Process"
        CLI["CLI Command"] --> ExportDot["Export .dot file"]
        ExportDot --> RunGraphviz["Run graphviz command\n(e.g., dot -Tpng file.dot > file.png)"]
        RunGraphviz --> ViewImage["View generated image"]
    end
    
    subgraph "Visualization Content"
        Space["Hyperparameter Space"] --> Nodes["Nodes"]
        Nodes --> Parameters["Parameters (rectangular)"]
        Nodes --> Conditions["Conditions (elliptical)"]
        Space --> Edges["Edges (dependency relationships)"]
    end
```

Example shell usage after generating a dot file:
```bash
dot -Tpng hyperparams.dot > hyperparams.png
```

Sources: [hyperopt/graph_viz.py:1-77]()

## Example Usage Workflow

A typical workflow for using Hyperopt's CLI might look like:

1. Define your search space and algorithm in JSON format or through argfiles
2. Run an initial search:
   ```bash
   hyperopt-search myspace.json tpe.json --steps 50 --save exp1.pkl
   ```
3. Resume the search with more steps:
   ```bash
   hyperopt-search myspace.json tpe.json --load exp1.pkl --steps 100 --save exp2.pkl
   ```
4. Visualize the results:
   ```bash
   hyperopt-plot-history exp2.pkl
   ```

Sources: [hyperopt/main.py:29-106]()

## Implementation Details

The CLI is implemented through the `main.py` module which provides:

1. `main_search()`: The handler for the search command that:
   - Parses command-line options
   - Loads an existing experiment or creates a new one
   - Runs the experiment for the specified number of steps
   - Optionally saves the experiment state

2. `main()`: The general dispatcher that:
   - Sets up logging
   - Maps command names to handler functions
   - Loads and executes the appropriate handler

3. Script entry point that calls `main()` with the appropriate command

The `SerialExperiment` class is used to manage the execution of trials in a sequential manner.

Sources: [hyperopt/main.py:15-134]()

## Limitations and Best Practices

- The CLI functionality appears less extensively documented than the Python API
- Command-line options are limited compared to the full capabilities of the Python API
- For complex hyperparameter spaces or algorithms, it's recommended to:
  1. Create the configuration in Python
  2. Pickle it to a file
  3. Reference it using the argfile options

For more advanced usage scenarios, consider using the Python API directly as described in [Core Optimization Process](#2).

Sources: [hyperopt/main.py:29-106]()

---

# Page: Utilities and Helper Functions

# Utilities and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/utils.py](hyperopt/utils.py)

</details>



This page documents the utility functions and helper tools available in Hyperopt that support the core optimization capabilities. These utilities handle common tasks like logging, file operations, data manipulation, and other cross-cutting concerns that make the library more robust and easier to use.

For information about the visualization tools, see [Visualization and Analysis](#6).

## Overview of Utility Categories

Hyperopt provides a set of utility functions organized in the `utils.py` module that handle various supporting tasks. These utilities can be grouped into several functional categories:

```mermaid
graph TD
    subgraph "Hyperopt Utilities"
        A["Logging & Identification"] 
        B["Import & Dynamic Loading"]
        C["Mathematical Utilities"]
        D["Object & Data Handling"]
        E["Time & Date Utilities"]
        F["File System Operations"]
    end

    A -->|"generates"| A1["Random IDs"]
    A -->|"manages"| A2["Logging Configuration"]
    
    B -->|"supports"| B1["Dynamic Module Imports"]
    B -->|"enables"| B2["JSON-based Function Calls"]
    
    C -->|"calculates"| C1["Probability Estimations"]
    C -->|"provides"| C2["Fast Array Operations"]
    
    D -->|"tracks"| D1["Object Versions"]
    D -->|"modifies"| D2["Expression Memos"]
    
    E -->|"generates"| E1["MongoDB-compatible Timestamps"]
    
    F -->|"manages"| F1["Directory Context"]
    F -->|"handles"| F2["Temporary Directories"]
    F -->|"parses"| F3["Path Operations"]
```

Sources: [hyperopt/utils.py:1-268]()

## Core Utility Functions

### Logging and Identification

Hyperopt uses a simple logging system and generates random IDs for various objects:

- `_get_random_id()`: Generates a random hexadecimal ID using UUID4
- `_get_logger()`: Sets up and configures a logger with the appropriate logging level

```python
# Example of how logging is configured
logger = _get_logger(__name__)  # Creates a logger for the current module
```

Sources: [hyperopt/utils.py:13-31]()

### Import and Dynamic Loading Utilities

These functions allow dynamic importing and loading of modules and objects:

```mermaid
flowchart TD
    A["json_call()"] -->|"Parses string"| B["json_lookup()"]
    B -->|"Splits into tokens"| C["load_tokens()"]
    C -->|"Imports modules"| D["import_tokens()"]
    D -->|"Uses exec()"| E["Python Import System"]
    
    A -->|"Creates object"| F["Class or Function"]
    F -->|"Returns instance"| G["Object Instance"]
    
    H["get_obj()"] -->|"Uses"| A
    H -->|"Can load args from"| I["Pickle/File"]
```

These utilities enable:
- Dynamic loading of modules and objects from string specifications
- Function calling using JSON strings as identifiers
- Loading and instantiating objects from serialized arguments

Sources: [hyperopt/utils.py:42-113]()

### Mathematical and Statistical Utilities

Hyperopt provides specialized mathematical functions for optimization tasks:

- `pmin_sampled()`: Estimates the probability that each Gaussian random variable is less than all others by sampling
- `fast_isin()`: Efficiently finds elements of one array that are present in another using binary search

```python
# pmin_sampled example usage
means = np.array([0.1, 0.2, 0.3])
variances = np.array([0.01, 0.01, 0.01])
probabilities = pmin_sampled(means, variances, n_samples=1000)
# Returns the probability each RV is the minimum
```

Sources: [hyperopt/utils.py:116-157]()

### Object and Data Handling

Functions for working with objects, arrays, and expressions:

- `get_most_recent_inds()`: Identifies the most recent version of objects based on their ID and version
- `use_obj_for_literal_in_memo()`: Replaces literal values in a Pyll expression with a given object in the evaluation memo

```python
# use_obj_for_literal_in_memo is often used to inject objects into expressions
# For example, to inject a control object:
memo = use_obj_for_literal_in_memo(search_space, ctrl, ctrl_token, memo={})
```

Sources: [hyperopt/utils.py:160-189]()

### Time and Date Utilities

Hyperopt includes time handling functions specifically designed for MongoDB compatibility:

- `coarse_utcnow()`: Returns current UTC time with millisecond precision, which aligns with MongoDB's timestamp storage precision

Sources: [hyperopt/utils.py:192-202]()

## File System Utilities

Hyperopt provides several context managers and utilities for managing directories and file paths:

```mermaid
graph TD
    subgraph "File System Utilities"
        A["working_dir()"] 
        B["temp_dir()"]
        C["path_split_all()"]
        D["get_closest_dir()"]
    end

    A -->|"Temporarily changes"| A1["Current Working Directory"]
    A -->|"Restores original"| A2["After Context Exit"]
    
    B -->|"Creates"| B1["Temporary Directory"]
    B -->|"Optionally cleans up"| B2["After Context Exit"]
    B -->|"Uses"| D
    
    C -->|"Splits"| C1["Path into Components"]
    
    D -->|"Finds"| D1["Closest Existing Directory"]
    D -->|"Returns"| D2["First Non-existing Component"]
```

These utilities help with:
- Temporarily changing the working directory using context managers
- Creating and cleaning up temporary directories
- Path manipulation and traversal operations
- Finding existing directories in a path hierarchy

### Example Usage of File System Utilities

```python
# Working directory context manager
with working_dir('/path/to/temp'):
    # Operations performed in this directory
    pass  # Original directory is restored after the block

# Temporary directory with automatic cleanup
with temp_dir('/tmp/hyperopt_work', erase_after=True):
    # Work in temporary directory
    pass  # Directory is deleted after the block if created by hyperopt
```

Sources: [hyperopt/utils.py:205-268]()

## Integration with Core Hyperopt Components

The utility functions are used throughout Hyperopt to support core functionality. Here's how some key utilities integrate with other components:

```mermaid
graph TD
    subgraph "Hyperopt Core Components"
        A["fmin()"] 
        B["Trials"]
        C["Search Algorithms"]
        D["Domain"]
    end
    
    subgraph "Utility Functions"
        U1["Dynamic Loading"]
        U2["Math/Stats Utilities"]
        U3["File Operations"]
        U4["Time Functions"]
        U5["Object Utilities"]
    end
    
    A -->|"Uses"| U1
    A -->|"Uses"| U5
    
    B -->|"Uses"| U4
    B -->|"Uses"| U5
    
    C -->|"Uses"| U2
    C -->|"Uses"| U5
    
    D -->|"Uses"| U1
    
    U3 -->|"Supports"| B
    U3 -->|"Supports"| A
```

Key integrations include:
- Dynamic loading utilities support configuring objective functions and domains
- Mathematical utilities assist search algorithms in evaluating and comparing options
- Time utilities ensure proper timestamp handling in Trials records
- File system utilities support temporary directories for trials execution
- Object utilities help with manipulating and tracking expressions and objects

Sources: [hyperopt/utils.py:1-268]()

## Pickler Support

Hyperopt attempts to use `cloudpickle` for enhanced pickling capabilities, falling back to standard `pickle` if not available:

```python
try:
    import cloudpickle as pickler
except Exception as e:
    logger.info(
        'Failed to load cloudpickle, try installing cloudpickle via "pip install cloudpickle" for enhanced pickling support.'
    )
    import pickle as pickler
```

The pickler is used in functions like `get_obj()` to deserialize arguments, which is particularly useful when working with complex or custom objects in hyperparameter optimization.

Sources: [hyperopt/utils.py:32-40]()

## Best Practices for Using Utilities

When working with Hyperopt utilities:

1. Install `cloudpickle` for better serialization support of complex objects
2. Use context managers (`working_dir`, `temp_dir`) to ensure proper cleanup of resources
3. Leverage the dynamic loading utilities when configuring search spaces programmatically
4. Use the mathematical utilities when implementing custom search algorithms

The utility functions are designed to be composable and to work together with the core components of Hyperopt, providing a foundation for the more complex operations performed by the optimization system.