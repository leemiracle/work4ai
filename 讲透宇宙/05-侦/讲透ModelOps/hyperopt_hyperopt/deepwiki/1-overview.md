<!-- source: DeepWiki mcp.deepwiki.com · repo hyperopt/hyperopt · page 1 Overview · fetched 2026-11-28 -->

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

