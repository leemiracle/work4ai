<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/lm-evaluation-harness · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/new_tasks.yml](.github/workflows/new_tasks.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [docs/interface.md](docs/interface.md)
- [docs/model_guide.md](docs/model_guide.md)
- [docs/new_task_guide.md](docs/new_task_guide.md)
- [docs/task_guide.md](docs/task_guide.md)
- [examples/visualize-zeno.ipynb](examples/visualize-zeno.ipynb)
- [lm_eval/__init__.py](lm_eval/__init__.py)
- [lm_eval/__main__.py](lm_eval/__main__.py)
- [lm_eval/api/__init__.py](lm_eval/api/__init__.py)
- [lm_eval/api/metrics.py](lm_eval/api/metrics.py)
- [lm_eval/api/registry.py](lm_eval/api/registry.py)
- [lm_eval/api/task.py](lm_eval/api/task.py)
- [lm_eval/evaluator.py](lm_eval/evaluator.py)
- [lm_eval/evaluator_utils.py](lm_eval/evaluator_utils.py)
- [lm_eval/loggers/evaluation_tracker.py](lm_eval/loggers/evaluation_tracker.py)
- [lm_eval/loggers/utils.py](lm_eval/loggers/utils.py)
- [lm_eval/models/__init__.py](lm_eval/models/__init__.py)
- [lm_eval/models/dummy.py](lm_eval/models/dummy.py)
- [lm_eval/tasks/__init__.py](lm_eval/tasks/__init__.py)
- [lm_eval/utils.py](lm_eval/utils.py)
- [pyproject.toml](pyproject.toml)
- [scripts/zeno_visualize.py](scripts/zeno_visualize.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/models/test_huggingface.py](tests/models/test_huggingface.py)
- [tests/models/test_vllm.py](tests/models/test_vllm.py)
- [tests/scripts/test_zeno_visualize.py](tests/scripts/test_zeno_visualize.py)
- [tests/test_evaluator.py](tests/test_evaluator.py)
- [tests/test_evaluator_utils.py](tests/test_evaluator_utils.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/test_serialization.py](tests/test_serialization.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/utils.py](tests/utils.py)

</details>



## Purpose and Scope

This documentation describes the **lm-evaluation-harness**, a unified framework for evaluating language models across diverse tasks and model backends [README.md:41-44](). The framework provides standardized benchmarking infrastructure supporting over 200 evaluation tasks and 25+ model backends [README.md:8-10](), enabling reproducible and comparable evaluation of language models [README.md:54]().

This Overview page introduces the high-level architecture and core components of the system. For specific implementation details, refer to the following child pages:
- Main features including task catalogs and backends: [Key Features](#1.1)
- Installation instructions and dependency management: [Installation & Setup](#1.2)
- Command-line usage patterns and subcommands: [Command-Line Interface](#1.3)  
- Programmatic API usage with `simple_evaluate()`: [Python API](#1.4)

Sources: [README.md:1-56](), [lm_eval/tasks/__init__.py:1-7]()

---

## What is lm-evaluation-harness?

The lm-evaluation-harness is a Python framework that evaluates language models by coordinating task loading, model inference, metric calculation, and result logging [README.md:41-57](). The workflow spans several key phases:

1. **Loading evaluation tasks** from YAML configurations or Python classes via `TaskManager` [README._cli:1-10](), [lm_eval/tasks/manager.py]().
2. **Instantiating language models** via a registry supporting HuggingFace (`HFLM`), vLLM (`VLLM`), SGLang, and various API backends [lm_eval/models/__init__.py:25-63]().
3. **Generating requests** (`loglikelihood`, `generate_until`, etc.) from task-specific prompts [lm_eval/api/task.py:51-56]().
4. **Executing model inference** with automatic batching, caching (`CachingLM`), and multi-GPU support [lm_eval/evaluator.py:55-155]().
5. **Computing metrics** and statistical aggregations with bootstrapped confidence intervals [lm_eval/api/metrics.py:22-190]().
6. **Logging results** to JSON, Weights & Biases, HuggingFace Hub, or custom evaluation trackers [lm_eval/loggers/evaluation_tracker.py]().

The framework serves as the backend for HuggingFace's Open LLM Leaderboard and is utilized across hundreds of academic papers and industry organizations [README.md:57]().

Sources: [README.md:41-58](), [lm_eval/evaluator.py:55-160](), [pyproject.toml:52-106]()

---

## System Architecture

The following diagram bridges natural language concepts to code entities, showing how user interfaces, orchestration, model integration, and task definitions interact within the codebase:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLIUser["CLI Evaluation Request"]
        APIUser["Python API Integration"]
    end

    subgraph "CodeEntitySpace"
        CLI["HarnessCLI<br/>lm_eval._cli.HarnessCLI<br/>lm_eval.__main__.cli_evaluate()"]
        Evaluator["Evaluator Module<br/>lm_eval.evaluator.simple_evaluate()"]
        TaskManager["TaskManager<br/>lm_eval.tasks.manager.TaskManager"]
        ModelRegistry["Model Registry<br/>lm_eval.api.registry.model_registry"]
        HFLM["Hugging Face Model<br/>lm_eval.models.huggingface.HFLM"]
        VLLM["vLLM Model<br/>lm_eval.models.vllm_causallms.VLLM"]
        ConfigTask["ConfigurableTask<br/>lm_eval.api.task.ConfigurableTask"]
        Metrics["Metrics Registry<br/>lm_eval.api.metrics"]
    end

    CLIUser --> CLI
    APIUser --> Evaluator
    CLI --> Evaluator
    Evaluator --> TaskManager
    Evaluator --> ModelRegistry
    ModelRegistry --> HFLM
    ModelRegistry --> VLLM
    TaskManager --> ConfigTask
    Evaluator --> Metrics

    style CLI fill:#f9f9f9
    style Evaluator fill:#f9f9f9
    style TaskManager fill:#f9f9f9
    style ModelRegistry fill:#f9f9f9
```

**Architecture Layers:**

| Layer | Purpose | Key Modules |
|-------|---------|-------------|
| **User Interfaces** | Entry points for CLI and Python execution | [lm_eval/__main__.py:5-10](), [lm_eval/evaluator.py:55-87]() |
| **Core Orchestration** | Coordinates evaluation workflow and request dispatch | [lm_eval/evaluator.py:88-160](), [lm_eval/tasks/manager.py]() |
| **Model Integration** | Loads and wraps LM backends via lazy registry | [lm_eval/models/__init__.py:25-62](), [lm_eval/api/registry.py:62-71]() |
| **Task Definition** | Discovers and configures YAML and Python tasks | [lm_eval/tasks/manager.py](), [lm_eval/api/task.py:64-118]() |
| **Processing Infrastructure** | Handles filtering, metrics, and caching | [lm_eval/api/metrics.py:22-190](), [lm_eval/api/registry.py:63-66]() |

Sources: [lm_eval/evaluator.py:55-160](), [lm_eval/tasks/__init__.py:16-30](), [lm_eval/api/registry.py:58-89](), [README.md:41-56](), [lm_eval/models/__init__.py:25-62]()

---

## Core Components

### Evaluator Module

The **`lm_eval.evaluator`** module provides the primary orchestration logic for running evaluations [lm_eval/evaluator.py:1-87]():

- **`simple_evaluate()`** ([lm_eval/evaluator.py:55-87]()): High-level entry point that initializes model instances, loads requested tasks, runs evaluation loops, computes metrics, and aggregates results.
- **`evaluate()`**: Lower-level programmatic function accepting pre-initialized model and task objects.

Sources: [lm_eval/evaluator.py:55-160]()

### TaskManager

The **`TaskManager`** class ([lm_eval/tasks/manager.py]()) is responsible for task discovery, loading, and dependency resolution:

- **`load_task_or_group()`**: Discovers and constructs task or group hierarchies from YAML configuration files or custom Python task classes [README.md:8-10](), [lm_eval/tasks/__init__.py:136-177]().
- **`task_index`**: Maintains a registry of available YAML task paths [lm_eval/tasks/__init__.py:104]().

Sources: [lm_eval/tasks/__init__.py:16-30](), [lm_eval/tasks/manager.py]()

### Model Registry and Backends

The **`lm_eval.api.registry`** module implements a plugin architecture for model backends, metrics, filters, and aggregations [README.md:8](), [lm_eval/api/registry.py:1-80]():

- **`model_registry`** ([lm_eval/api/registry.py:62]()): Maps string aliases (e.g., `"hf"`, `"vllm"`, `"sglang"`) to model classes via lazy loading mappings defined in `MODEL_MAPPING` [lm_eval/models/__init__.py:25-63]().
- **`register_model`**: Decorator used to register new backend implementations [lm_eval/models/__init__.py:21]().

Sources: [lm_eval/api/registry.py:62-78](), [lm_eval/models/__init__.py:25-83]()

---

## Evaluation Flow

The following diagram illustrates the lifecycle of an evaluation run, mapping conceptual evaluation stages to concrete code functions and classes:

```mermaid
sequenceDiagram
    participant User as "User / CLI"
    participant Eval as "Evaluator<br/>lm_eval.evaluator.simple_evaluate()"
    participant TM as "TaskManager<br/>lm_eval.tasks.manager.TaskManager"
    participant Task as "Task Instance<br/>lm_eval.api.task.ConfigurableTask"
    participant Model as "LM Backend<br/>lm_eval.api.model.LM"
    participant Metric as "Metrics Registry<br/>lm_eval.api.metrics"

    User->>Eval: simple_evaluate(model="hf", tasks="hellaswag")
    Eval->>Model: get_model("hf") -> HFLM
    Eval->>TM: load_task_or_group(["hellaswag"])
    TM->>Task: Instantiate ConfigurableTask from YAML
    Eval->>Task: build_all_requests()
    Task-->>Eval: List[Instance]
    Eval->>Model: generate_until() / loglikelihood()
    Model-->>Eval: Raw model outputs
    Eval->>Task: process_results(doc, resps)
    Task->>Metric: Compute metric (acc_fn, etc)
    Metric-->>Eval: Aggregated task results
    Eval-->>User: EvalResults object
```

**Key Execution Phases:**

1. **Initialization**: Models and tasks are instantiated via their respective registries [lm_eval/api/registry.py](), [lm_eval/models/__init__.py]().
2. **Request Construction**: Tasks generate `Instance` objects containing prompts and request types [tests/test_tasks.py:144-147]().
3. **Inference**: Backends execute batched requests across available hardware [lm_eval/evaluator.py:55-160]().
4. **Scoring & Aggregation**: Post-processing filters, per-sample metrics, and statistical aggregations are computed [lm_eval/api/metrics.py:22-190]().

Sources: [lm_eval/evaluator.py:55-160](), [lm_eval/api/task.py:64-210](), [lm_eval/api/metrics.py:22-190]()

---

## Sub-Topics and Child Pages

For comprehensive technical documentation on each subsystem, please visit the respective child pages:

- **Key Features**: Detailed breakdown of 200+ tasks, 25+ model backends, extensibility models, and reproducibility guidelines. See [Key Features](#1.1).
- **Installation & Setup**: Complete guide to package installation, virtual environments, optional dependency extras (`[hf]`, `[vllm]`, `[api]`, etc.), and environment setup [README.md:59-97](), [pyproject.toml:52-106](). See [Installation & Setup](#1.2).
- **Command-Line Interface**: Documentation for `lm-eval` subcommands (`run`, `ls`, `validate`), argument parsing, and configuration precedence [README.md:8-9](). See [Command-Line Interface](#1.3).
- **Python API**: Programmatic reference for `simple_evaluate()` and `evaluate()` functions [README.md:107](), [lm_eval/evaluator.py:55-160](). See [Python API](#1.4).

Sources: [README.md:8-10](), [pyproject.toml:52-106](), [lm_eval/evaluator.py:55-160]()

---

