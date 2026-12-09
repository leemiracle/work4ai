<!-- source: DeepWiki mcp.deepwiki.com · repo hyperopt/hyperopt · page 4 Distributed and Parallel Execution · fetched 2026-11-28 -->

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

