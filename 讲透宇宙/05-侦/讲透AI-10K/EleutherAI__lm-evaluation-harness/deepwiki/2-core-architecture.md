<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/lm-evaluation-harness · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/interface.md](docs/interface.md)
- [docs/model_guide.md](docs/model_guide.md)
- [docs/new_task_guide.md](docs/new_task_guide.md)
- [docs/task_guide.md](docs/task_guide.md)
- [examples/visualize-zeno.ipynb](examples/visualize-zeno.ipynb)
- [lm_eval/__main__.py](lm_eval/__main__.py)
- [lm_eval/api/__init__.py](lm_eval/api/__init__.py)
- [lm_eval/api/metrics.py](lm_eval/api/metrics.py)
- [lm_eval/api/registry.py](lm_eval/api/registry.py)
- [lm_eval/api/task.py](lm_eval/api/task.py)
- [lm_eval/evaluator.py](lm_eval/evaluator.py)
- [lm_eval/evaluator_utils.py](lm_eval/evaluator_utils.py)
- [lm_eval/loggers/evaluation_tracker.py](lm_eval/loggers/evaluation_tracker.py)
- [lm_eval/tasks/__init__.py](lm_eval/tasks/__init__.py)
- [lm_eval/utils.py](lm_eval/utils.py)
- [scripts/zeno_visualize.py](scripts/zeno_visualize.py)
- [tests/scripts/test_zeno_visualize.py](tests/scripts/test_zeno_visualize.py)
- [tests/test_evaluator_utils.py](tests/test_evaluator_utils.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page outlines the high-level architecture and component relationships of the `lm-evaluation-harness` codebase. The framework is designed with a layered structure that cleanly separates evaluation orchestration, task management, model execution interfaces, and plugin registries.

**Child Pages:**
- For the complete end-to-end evaluation flow, see [Evaluation Pipeline](#2.1)
- For how tasks generate `Instance` objects and batching details, see [Request Generation and Instance Lifecycle](#2.2)
- For task discovery, loading, and `TaskManager`, see [Task System and TaskManager](#2.3)
- For model abstractions (`LM` and `TemplateLM`), see [Model Interface](#2.4)
- For the plugin architecture and component registries, see [Registry System](#2.5)
- For data structures like `Instance` and `EvaluatorConfig`, see [Data Structures](#2.6)

## High-Level System Architecture

The codebase is structured into clear layers, routing execution from entry points (`HarnessCLI` or `simple_evaluate`) down to model backends and metrics processing.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["HarnessCLI.execute()<br/>_cli/harness.py"]
        API["simple_evaluate()<br/>evaluator.py:55-160"]
    end
    
    subgraph "Orchestration Layer"
        SimpleFn["simple_evaluate()<br/>evaluator.py"]
        EvalCore["evaluate()<br/>evaluator.py"]
    end
    
    subgraph "Task Management Layer"
        TaskMgr["TaskManager<br/>tasks/manager.py"]
        TaskDict["get_task_dict()<br/>tasks/__init__.py:137-178"]
        TaskObj["Task<br/>api/task.py:64-118"]
    end
    
    subgraph "Model Abstraction Layer"
        ModelReg["model_registry<br/>api/registry.py:60-85"]
        GetModel["get_model()<br/>api/registry.py:73"]
        LMBase["LM<br/>api/model.py"]
    end
    
    subgraph "Processing Layer"
        InstGen["build_all_requests()<br/>api/task.py"]
        Filters["apply_filters()<br/>filters/__init__.py"]
        ProcRes["process_results()<br/>api/task.py"]
        Agg["Aggregation Registry<br/>api/metrics.py:22-140"]
    end
    
    CLI --> SimpleFn
    API --> SimpleFn
    SimpleFn --> GetModel
    SimpleFn --> TaskDict
    SimpleFn --> EvalCore
    GetModel --> ModelReg
    ModelReg --> LMBase
    TaskDict --> TaskMgr
    TaskMgr --> TaskObj
    EvalCore --> InstGen
    InstGen --> LMBase
    LMBase --> Filters
    Filters --> ProcRes
    ProcRes --> Agg
```

Sources: [lm_eval/__main__.py:5-10](), [lm_eval/evaluator.py:55-160](), [lm_eval/tasks/__init__.py:137-177](), [lm_eval/api/task.py:64-118](), [lm_eval/api/registry.py:60-85](), [lm_eval/api/metrics.py:22-140]()

| Layer | Primary Components | Responsibility |
|-------|-------------------|----------------|
| Entry Points | `HarnessCLI`, `simple_evaluate()` | Parses arguments, sets up logging/seeds, and initiates runs |
| Orchestration | `evaluate()` in `evaluator.py` | Coordinates the end-to-end task execution loop |
| Task Management | `TaskManager`, `get_task_dict()` | Discovers, parses YAML configs, and loads task instances |
| Model Abstraction | `model_registry`, `LM` / `TemplateLM` | Provides a unified inference interface across different model backends |
| Processing | `build_all_requests()`, `apply_filters()` | Constructs prompts, executes queries, and calculates metrics |

Sources: [lm_eval/evaluator.py:55-160](), [lm_eval/tasks/__init__.py:137-177](), [lm_eval/api/registry.py:60-85]()

---

## 2.1 Evaluation Pipeline

The evaluation pipeline coordinates the transition from raw text inputs and dataset splits to final metrics and logged outputs. For details on the end-to-end execution flow, see [Evaluation Pipeline](#2.1).

Sources: [lm_eval/evaluator.py:55-160]()

---

## 2.2 Request Generation and Instance Lifecycle

Tasks translate raw documentation objects into `Instance` structures containing request types (`loglikelihood`, `generate_until`, `loglikelihood_rolling`). These instances flow through model inference and filtering. For details, see [Request Generation and Instance Lifecycle](#2.2).

Sources: [lm_eval/api/task.py:64-118]()

---

## 2.3 Task System and TaskManager

The `TaskManager` class handles task discovery, YAML configuration parsing, inheritance, and group handling. For details on `ConfigurableTask` versus custom Python tasks, see [Task System and TaskManager](#2.3).

Sources: [lm_eval/tasks/__init__.py:137-177]()

---

## 2.4 Model Interface

All model backends implement the `LM` or `TemplateLM` abstract base classes, ensuring consistent method signatures for batch generation and likelihood scoring. For details, see [Model Interface](#2.4).

Sources: [docs/model_guide.md:27-47]()

---

## 2.5 Registry System

```mermaid
graph TB
    subgraph "Registry Architecture"
        RegClass["Registry<br/>api/registry.py:156-230"]
        ModelReg["model_registry<br/>api/registry.py:60-85"]
        FilterReg["filter_registry<br/>api/registry.py:60-85"]
        MetricReg["metric_registry<br/>api/registry.py:60-85"]
        AggReg["aggregation_registry<br/>api/registry.py:60-85"]
    end
    
    subgraph "Implementations"
        HFLM["HFLM / VLLM<br/>models/"]
        Acc["acc_fn()<br/>api/metrics.py:176-184"]
        Mean["mean()<br/>api/metrics.py:34-37"]
    end

    RegClass --> ModelReg
    RegClass --> FilterReg
    RegClass --> MetricReg
    RegClass --> AggReg
    ModelReg --> HFLM
    MetricReg --> Acc
    AggReg --> Mean
```

Sources: [lm_eval/api/registry.py:60-85](), [lm_eval/api/metrics.py:22-184]()

The framework utilizes a centralized registry pattern (`Registry`) to support dynamic discovery and lazy loading of models, filters, metrics, and aggregation methods. External packages can register components using setuptools entry points or decorator functions. For details, see [Registry System](#2.5).

Sources: [lm_eval/api/registry.py:60-85]()

---

## 2.6 Data Structures

Key data structures like `Instance`, `OutputType`, and `TaskConfig` govern how payloads move through the execution harness. For details, see [Data Structures](#2.6).

Sources: [lm_eval/api/task.py:43-61]()

---

