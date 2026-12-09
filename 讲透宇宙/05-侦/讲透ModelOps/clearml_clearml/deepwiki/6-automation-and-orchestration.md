<!-- source: DeepWiki mcp.deepwiki.com · repo clearml/clearml · page 6 Automation and Orchestration · fetched 2026-11-28 -->

# Automation and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/automation/__init__.py](clearml/automation/__init__.py)
- [clearml/automation/controller.py](clearml/automation/controller.py)
- [clearml/automation/hpbandster/bandster.py](clearml/automation/hpbandster/bandster.py)
- [clearml/automation/job.py](clearml/automation/job.py)
- [clearml/automation/optimization.py](clearml/automation/optimization.py)
- [clearml/automation/optuna/optuna.py](clearml/automation/optuna/optuna.py)
- [clearml/automation/parameters.py](clearml/automation/parameters.py)
- [clearml/automation/scheduler.py](clearml/automation/scheduler.py)
- [clearml/automation/trigger.py](clearml/automation/trigger.py)
- [clearml/backend_interface/task/populate.py](clearml/backend_interface/task/populate.py)
- [clearml/backend_interface/util.py](clearml/backend_interface/util.py)
- [clearml/binding/artifacts.py](clearml/binding/artifacts.py)
- [clearml/storage/hashing.py](clearml/storage/hashing.py)
- [clearml/utilities/hashing.py](clearml/utilities/hashing.py)
- [examples/scheduler/cron_example.py](examples/scheduler/cron_example.py)

</details>



ClearML's Automation and Orchestration capabilities provide a comprehensive framework for building, executing, and managing complex ML workflows. This page covers the core components that enable pipeline definition, task scheduling, hyperparameter optimization, and resource auto-scaling.

For information about Task management and execution, see [Task Management](#2).

## Overview of Automation Components

ClearML offers several automation components that work together to provide a complete MLOps automation solution:

```mermaid
graph TD
    subgraph "Pipelines"
        PC["PipelineController"] --> PCNode["PipelineController.Node"]
        PC --> PD["PipelineDecorator"]
    end
    
    subgraph "Scheduling"
        TS["TaskScheduler"] 
        TG["TriggerScheduler"]
    end
    
    subgraph "Optimization"
        HPO["HyperParameterOptimizer"] --> |uses| Obj["Objective"]
        HPO --> |strategies| GS["GridSearch"]
        HPO --> |strategies| RS["RandomSearch"]
        HPO --> |strategies| OO["OptimizerOptuna"]
        HPO --> |strategies| BOHB["OptimizerBOHB"]
        PAR["Parameters"] --> |types| UPR["UniformParameterRange"]
        PAR --> |types| DPR["DiscreteParameterRange"]
        PAR --> |types| UIPR["UniformIntegerParameterRange"]
        PAR --> |types| LUPR["LogUniformParameterRange"]
    end
    
    subgraph "Execution"
        CJ["ClearmlJob"]
        LCJ["LocalClearmlJob"]
    end
    
    subgraph "Scaling"
        AS["AutoScaler"] --> |uses| CD["CloudDriver"]
        CD --> |implementation| AWSD["AWSDriver"]
    end
    
    PC --> |executes via| CJ
    TS --> |executes via| CJ
    TG --> |executes via| CJ
    HPO --> |executes via| CJ
```

Sources: 
- [clearml/automation/__init__.py:1-29]()
- [clearml/automation/controller.py:43-124]()
- [clearml/automation/optimization.py:40-340]()
- [clearml/automation/job.py:25-106]()
- [clearml/automation/scheduler.py:21-104]()

## Pipeline Controller

The `PipelineController` is the centerpiece of ClearML's orchestration capabilities, allowing you to define, execute, and monitor complex DAG (Directed Acyclic Graph) workflows. It manages `Node` objects which represent individual steps in the pipeline [clearml/automation/controller.py:93-160]().

```mermaid
classDiagram
    class PipelineController {
        +__init__(name, project, ...)
        +set_default_execution_queue()
        +add_step(name, base_task_id, ...)
        +add_function_step(name, function, ...)
        +start()
        +stop()
        +wait()
    }
    
    class Node {
        +name: str
        +base_task_id: str
        +task_factory_func: Callable
        +queue: str
        +parents: list
        +parameters: dict
        +status: str
        +job: ClearmlJob
    }
    
    PipelineController *-- Node
    
    class ClearmlJob {
        +task: Task
        +launch(queue_name)
        +abort()
        +status()
        +wait()
    }
    
    Node --> ClearmlJob
```

Sources:
- [clearml/automation/controller.py:43-62]()
- [clearml/automation/controller.py:93-160]() 
- [clearml/automation/job.py:25-128]()

### Pipeline Execution Flow

The pipeline execution follows the dependency graph of nodes, where each node is typically cloned from a base task and enqueued for execution [clearml/automation/controller.py:44-49]().

```mermaid
graph TD
    subgraph "Pipeline Execution"
        A["Start Pipeline"] --> B["Initialize Controller"]
        B --> C["Define Pipeline Steps"]
        C --> D["Execute Pipeline"]
        D --> E["Monitor Execution"]
        E --> |Step Succeeded| F["Execute Dependent Steps"]
        E --> |Step Failed| G["Retry or Abort"]
        F --> E
        G --> E
        E --> |Pipeline Completed| H["End Pipeline"]
    end
```

Sources:
- [clearml/automation/controller.py:43-90]()

### Creating and Running a Pipeline

To create and run a pipeline, you define steps using `add_step` or `add_function_step`. Function steps utilize `CreateFromFunction` to automatically generate a Task from a Python function [clearml/automation/controller.py:77-77]().

For details, see [Pipelines](#6.1).

Sources:
- [clearml/automation/controller.py:43-160]()
- [clearml/backend_interface/task/populate.py:20-107]()

## Hyperparameter Optimization

ClearML provides a powerful framework for hyperparameter optimization through the `HyperParameterOptimizer` class, supporting various search strategies and objective definitions [clearml/automation/optimization.py:73-80]().

```mermaid
classDiagram
    class HyperParameterOptimizer {
        +__init__(base_task_id, hyper_parameters, objective_metric, ...)
        +start()
        +stop()
        +wait()
    }
    
    class SearchStrategy {
        +__init__(objective_metric)
    }
    
    class OptimizerOptuna {
        +objective(trial)
    }
    
    class OptimizerBOHB {
        +__init__(...)
    }
    
    HyperParameterOptimizer --> SearchStrategy
    SearchStrategy <|-- OptimizerOptuna
    SearchStrategy <|-- OptimizerBOHB
    
    class Objective {
        +__init__(title, series, order, extremum)
        +get_objective(task_id)
        +get_objective_sign()
    }
    
    HyperParameterOptimizer --> Objective
```

Sources:
- [clearml/automation/optimization.py:73-119]()
- [clearml/automation/optuna/optuna.py:128-163]()
- [clearml/automation/hpbandster/bandster.py:164-180]()

### Parameter Types

ClearML supports various parameter types for optimization, managed through the `Parameter` base class [clearml/automation/parameters.py:35-49]().

| Parameter Type | Description |
|----------------|-------------|
| `UniformParameterRange` | Continuous values in a range [clearml/automation/parameters.py:110-142]() |
| `DiscreteParameterRange` | Specific discrete values [clearml/automation/parameters.py:255-274]() |
| `UniformIntegerParameterRange` | Integer values in a range [clearml/automation/parameters.py:218-243]() |
| `LogUniformParameterRange` | Values sampled on a logarithmic scale [clearml/automation/parameters.py:169-206]() |

For details, see [Hyperparameter Optimization](#6.3).

Sources:
- [clearml/automation/parameters.py:35-274]()

## Task Scheduling

ClearML provides mechanisms for time-based and event-driven automation.

### Time-based Scheduling

The `TaskScheduler` allows you to schedule tasks using cron-like logic or recurring intervals [clearml/automation/scheduler.py:94-155]().

```mermaid
classDiagram
    class TaskScheduler {
        +add_task(name, base_task_id, queue, ...)
        +add_function(name, function, queue, ...)
    }
    
    class ScheduleJob {
        +recurring: bool
        +minute: float
        +hour: float
        +day: float
        +weekdays: list
    }
    
    TaskScheduler --> "many" ScheduleJob
```

Sources:
- [clearml/automation/scheduler.py:94-155]()
- [clearml/automation/__init__.py:11-11]()

### Event-based Scheduling

The `TriggerScheduler` allows tasks to be triggered based on events like model publication or dataset updates [clearml/automation/trigger.py:100-210]().

| Trigger Type | Description |
|--------------|-------------|
| `ModelTrigger` | Fires on model publish or archive [clearml/automation/trigger.py:100-108]() |
| `DatasetTrigger` | Fires on dataset completion or publish [clearml/automation/trigger.py:140-147]() |
| `TaskTrigger` | Fires on task status changes or metric thresholds [clearml/automation/trigger.py:198-210]() |

For details, see [Scheduling](#6.2).

Sources:
- [clearml/automation/trigger.py:16-210]()

## Auto Scaling

ClearML can automatically scale compute resources based on queue demand. The `AutoScaler` works with cloud drivers to provision and decommission workers [clearml/automation/job.py:77-92]().

For details, see [Auto Scaling](#6.4).

Sources:
- [clearml/automation/job.py:77-92]()
- [clearml/backend_interface/util.py:161-177]()

## Summary

ClearML's automation and orchestration suite enables the transformation of static experiments into dynamic, self-scaling production workflows. By combining `PipelineController` for DAGs, `HyperParameterOptimizer` for tuning, and `TaskScheduler`/`TriggerScheduler` for execution management, ClearML provides a unified interface for MLOps automation.

Sources:
- [clearml/automation/controller.py:43-49]()
- [clearml/automation/optimization.py:73-80]()
- [clearml/automation/scheduler.py:94-104]()

---

