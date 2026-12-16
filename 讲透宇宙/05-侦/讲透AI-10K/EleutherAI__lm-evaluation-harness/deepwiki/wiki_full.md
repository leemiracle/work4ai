# Page: Overview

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

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/new_tasks.yml](.github/workflows/new_tasks.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [lm_eval/__init__.py](lm_eval/__init__.py)
- [lm_eval/loggers/utils.py](lm_eval/loggers/utils.py)
- [lm_eval/models/__init__.py](lm_eval/models/__init__.py)
- [lm_eval/models/dummy.py](lm_eval/models/dummy.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/models/test_huggingface.py](tests/models/test_huggingface.py)
- [tests/models/test_vllm.py](tests/models/test_vllm.py)
- [tests/test_evaluator.py](tests/test_evaluator.py)
- [tests/test_serialization.py](tests/test_serialization.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/utils.py](tests/utils.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the key features and capabilities of the `lm-evaluation-harness` framework. It highlights the main architectural strengths that enable flexible, reproducible, and extensible language model evaluation across diverse tasks and model backends.

For installation and setup instructions, see [Installation & Setup](1.2). For usage details, see [Command-Line Interface](1.3) and [Python API](1.4).

---

## Feature Overview

The `lm-evaluation-harness` provides a unified framework for evaluating language models with the following core capabilities:

| Feature Category | Description | Key Benefit |
|-----------------|-------------|-------------|
| **Task Coverage** | 200+ evaluation tasks across 60+ benchmark suites | Comprehensive evaluation across domains |
| **Model Backends** | 25+ supported model types and inference engines | Run any model with the same evaluation code |
| **Extensibility** | Registry-based plugin architecture | Add custom tasks, models, filters, and metrics without modifying core code |
| **Reproducibility** | Caching, deterministic evaluation, standardized prompts | Ensure consistent, comparable results |
| **Performance** | Multi-GPU support, optimized batching, vLLM integration | Fast evaluation even for large models |
| **Advanced Features** | Few-shot sampling, chat templates, response filtering | Handle complex evaluation scenarios |
| **Integration** | WandB, Hugging Face Hub, Zeno, Trackio logging | Seamless workflow integration |

Sources: [README.md:45-55](), [pyproject.toml:52-95]()

---

## 1. Extensive Task and Benchmark Coverage

The framework includes **over 200 evaluation tasks** spanning multiple domains, including reasoning, safety, mathematics, and multilingual benchmarks [README.md:47](). Tasks are organized into benchmark suites and can be referenced by name or group.

### Task Output Types and Logic (Natural Language to Code Entity Space)

Title: Task Processing Pipeline from Natural Language to Instance Execution

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Prompt["doc_to_text (Prompt/Context)"]
        Target["doc_to_target (Gold Answer/Reference)"]
    end

    subgraph "CodeEntitySpace"
        Instance["Instance Object (lm_eval/api/instance.py)"]
        OT["OutputType (Enum)"]
        TaskManager["TaskManager (lm_eval/tasks/manager.py)"]
        ConfigTask["ConfigurableTask (lm_eval/api/task.py)"]
        
        Prompt --> Instance
        Target --> Instance
        TaskManager --> ConfigTask
        ConfigTask --> Instance
    end

    subgraph "OutputTypes"
        MC["multiple_choice"]
        LL["loglikelihood"]
        LLR["loglikelihood_rolling"]
        GU["generate_until"]
    end
    
    Instance --> OT
    OT --> MC
    OT --> LL
    OT --> LLR
    OT --> GU
```
Sources: [README.md:47](), [tests/test_tasks.py:8-10](), [pyproject.toml:42]()

**Task Discovery and Loading:**
- Tasks are managed by the `TaskManager` class, which handles discovery and indexing of task YAML configurations.
- Use `lm-eval ls tasks` to list all available tasks [README.md:111-115]().
- Tasks can be loaded individually or as groups via `TaskManager.load()` [tests/test_tasks.py:40-42]().
- Support for YAML-based task definition allows for inheritance and modular prompt design.

Sources: [README.md:47](), [README.md:111-115](), [tests/test_tasks.py:40-42]()

---

## 2. Multi-Backend Model Support

The framework supports **25+ model backends** through a unified interface, enabling evaluation of local models, API services, and hardware-optimized implementations. Recent updates include support for **SGLang** and **Mistral3** adapters [README.md:10-14]().

### Model Backend Architecture (Natural Language to Code Entity Space)

Title: Model Backend Hierarchy bridging Text Inputs to Model Classes

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TextTokens["Tokenized Text / Prompts"]
        ModelOutput["Generated Text / Loglikelihood Scores"]
    end

    subgraph "CodeEntitySpace"
        LM["LM (lm_eval/api/model.py)"]
        TemplateLM["TemplateLM (Common Interface)"]
        HFLM["HFLM (lm_eval/models/huggingface.py)"]
        VLLM["VLLM (lm_eval/models/vllm_causallms.py)"]
        SGLang["SGLangLM (lm_eval/models/sglang_causallms.py)"]
        DummyLM["DummyLM (lm_eval/models/dummy.py)"]
        
        LM --> TemplateLM
        TemplateLM --> HFLM
        TemplateLM --> VLLM
        TemplateLM --> SGLang
        TemplateLM --> DummyLM
    end
    
    TextTokens --> LM
    LM --> ModelOutput
```
Sources: [lm_eval/models/__init__.py:25-63](), [lm_eval/models/dummy.py:6-11](), [tests/models/test_huggingface.py:17]()

### Backend Capabilities Matrix

| Backend | Class Name | Parallelism | Key Feature |
|---------|------------|-------------|-------------|
| `hf` | `HFLM` [tests/models/test_huggingface.py:17]() | Data + Model | PEFT, quantization, steering [README.md:11,51]() |
| `vllm` | `VLLM` [tests/models/test_vllm.py:19]() | Tensor + Data | Continuous batching, VLM support [README.md:13,49]() |
| `dummy` | `DummyLM` [lm_eval/models/dummy.py:11]() | None | Mock model for testing and dry-runs [lm_eval/models/__init__.py:29]() |

**Model Registration:**
All model backends are registered in `MODEL_MAPPING` and loaded lazily via the `model_registry` [lm_eval/models/__init__.py:25-78]().

Sources: [lm_eval/models/__init__.py:25-78](), [tests/models/test_huggingface.py:17](), [lm_eval/models/dummy.py:11]()

---

## 3. Registry-Based Plugin Architecture

The framework uses a **type-safe registry pattern** that enables extensibility without modifying core code.

### Registry System Mapping

```mermaid
graph TB
    subgraph "RegistryDefinitions"
        ModelReg["model_registry (lm_eval/api/registry.py)"]
        LoadPlugins["load_plugins()"]
    end

    subgraph "RegistrationLogic"
        RegisterModel["@register_model"]
        ModelMapping["MODEL_MAPPING (lm_eval/models/__init__.py)"]
    end

    subgraph "ImplementationSpace"
        HFLM_Code["HFLM"]
        Dummy_Code["DummyLM"]
    end

    Dummy_Code -- "@register_model('dummy')" --> RegisterModel
    RegisterModel --> ModelReg
    ModelMapping --> ModelReg
    LoadPlugins --> ModelReg
```
Sources: [lm_eval/models/__init__.py:66-78]()

**Key Features:**
- **Lazy Loading:** Registry entries can be string paths that defer imports until first use to improve CLI startup performance [lm_eval/models/__init__.py:1-4]().
- **Automatic Discovery:** Components are automatically discovered when their modules are imported via decorators and plugins [lm_eval/models/__init__.py:66-78]().

Sources: [lm_eval/models/__init__.py:1-4, 66-78]()

---

## 4. Reproducibility and Caching Features

The framework provides mechanisms to ensure **deterministic, reproducible evaluations**.

### Caching and Environment Metadata

| Feature | Implementation | Benefit |
|---------|---------------|---------|
| **Request Caching** | `CachingLM` | Skip redundant inference via SQLite (`sqlitedict`) [pyproject.toml:29]() |
| **Deterministic Sampling** | `random_seed` args | Consistent few-shot selection across runs [tests/test_evaluator.py:125-128]() |
| **Mock Testing** | `DummyLM` [lm_eval/models/dummy.py:11]() | Fast deterministic pipeline validation |

**Enabling Caching:**
Caching is triggered by cache hooks and SQLite-backed storage layers to avoid re-computing existing prompts.

Sources: [pyproject.toml:29](), [tests/test_evaluator.py:125-128](), [lm_eval/models/dummy.py:11]()

---

## 5. Performance Optimizations

### Multi-GPU and Efficient Inference
- **Data Parallelism:** Leveraged via `accelerate` integration in `HFLM` [pyproject.toml:56]().
- **Tensor Parallelism:** Supported natively in `vLLM` backends [pyproject.toml:57]().
- **Lighter Install:** The base package is lighter; model backends are installed as optional extras (e.g., `pip install "lm_eval[hf,vllm]"` or `uv pip install -e '.[dev,hf]'`) [README.md:9-10, 76-83](), [.github/workflows/unit_tests.yml:79]().
- **High-Performance Transfers:** Automatically sets environment variables for high-speed Hub transfers [lm_eval/__init__.py:10-14]().

Sources: [pyproject.toml:56-57](), [README.md:9-10, 76-83](), [.github/workflows/unit_tests.yml:79](), [lm_eval/__init__.py:10-14]()

---

## 6. Advanced Evaluation Features

### Few-Shot and Multi-Turn Support
- **Chat Templates:** Support for `apply_chat_template` across backends (e.g., `DummyLM.apply_chat_template`) [lm_eval/models/dummy.py:59-67]().
- **Reasoning Models:** Support for `enable_thinking` validation and token filtering [tests/models/test_huggingface.py:161-166]().

### Response Filtering and Post-Processing
- **Configurable Generation:** Tasks can define generation kwargs like `max_gen_toks` and random seeds [tests/models/test_huggingface.py:37-38]().

Sources: [lm_eval/models/dummy.py:59-67](), [tests/models/test_huggingface.py:37-38,161-166]()

---

## 7. Logging and Integration Ecosystem

The framework integrates with multiple logging platforms to track experiments and share results:
- **Pytest Testing Infrastructure:** Comprehensive unit tests and integration tests via `test_evaluator.py` and `test_huggingface.py` [tests/test_evaluator.py:39-48](), [tests/models/test_huggingface.py:113-146]().
- **Hugging Face Hub Integration:** High-speed downloads and dataset integration via `datasets` [pyproject.toml:21]().

Sources: [tests/test_evaluator.py:39-48](), [tests/models/test_huggingface.py:113-146](), [pyproject.toml:21]()

---

## Summary

The `lm-evaluation-harness` provides production-grade infrastructure for LLM evaluation, balancing **extensibility** through its registry system with **performance** via backends like `vLLM`, `HFLM`, and `SGLang`. Its design ensures that adding new tasks or model backends is handled cleanly via configuration and registration.

Sources: [README.md:42-58](), [lm_eval/models/__init__.py:1-23]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/new_tasks.yml](.github/workflows/new_tasks.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [lm_eval/__init__.py](lm_eval/__init__.py)
- [lm_eval/loggers/utils.py](lm_eval/loggers/utils.py)
- [lm_eval/models/__init__.py](lm_eval/models/__init__.py)
- [lm_eval/models/dummy.py](lm_eval/models/dummy.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/models/test_huggingface.py](tests/models/test_huggingface.py)
- [tests/models/test_vllm.py](tests/models/test_vllm.py)
- [tests/test_evaluator.py](tests/test_evaluator.py)
- [tests/test_serialization.py](tests/test_serialization.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/utils.py](tests/utils.py)

</details>



This page covers the installation, dependency extras, initial configuration, and environment setup for the `lm-evaluation-harness` framework. For information regarding overall system architecture, see [Core Architecture](). For guidance on configuring model backends after installation, see [Model Backends]().

## Installation Overview & Scope

The `lm-evaluation-harness` is distributed as a Python package. The package uses a lightweight base installation that excludes heavy model backends like `transformers` and `torch` by default, requiring model backends and specialized task dependencies to be installed via optional extras [README.md:9-10]().

```mermaid
graph TD
    A["git clone"] --> B["cd lm-evaluation-harness"]
    B --> C["pip install -e ."]
    C --> D["Core Framework Installed"]
    
    D --> E["Install Backend Extras"]
    E --> F["pip install 'lm_eval[hf]'"]
    E --> G["pip install 'lm_eval[vllm]'"] 
    E --> H["pip install 'lm_eval[api]'"]
    E --> I["pip install 'lm_eval[tasks]'"]
    
    F --> J["Hugging Face Backend Ready"]
    G --> K["vLLM Backend Ready"]
    H --> L["API Models Ready"]
    I --> M["Extended Task Support Ready"]
    
    D --> N["Verify Installation"]
    N --> O["lm-eval run --help"]
    N --> P["lm-eval ls tasks"]
```

**Installation Flow Diagram**

Sources: [README.md:8-15](), [README.md:60-94]()

## System Requirements

The framework requires Python 3.10 or higher [pyproject.toml:18](). Core dependencies manage dataset retrieval, templating, and numerical calculations.

| Component | Version Requirement | Purpose |
|-----------|-------------------|---------|
| `datasets` | >=2.16.0 | Data loading via Hugging Face Hub [pyproject.toml:21]() |
| `numpy` | - | Numerical processing and seed management [pyproject.toml:22]() |
| `evaluate` | >=0.4.0 | Metric computation backend [pyproject.toml:23]() |
| `jinja2` | - | Prompt template rendering [pyproject.toml:24]() |
| `sqlitedict` | - | Persistent request/response caching [pyproject.toml:29]() |
| `tqdm` | >=4.59.0 | Progress tracking [pyproject.toml:34]() |

Sources: [pyproject.toml:18-35](), [.github/workflows/unit_tests.yml:53-54]()

## Basic Installation & Package Setup

### From Source (Recommended)

To install the framework and access the latest task definitions, clone the repository and perform an editable install:

```bash
git clone --depth 1 https://github.com/EleutherAI/lm-evaluation-harness
cd lm-evaluation-harness
pip install -e .
```

This registers the `lm-eval` and `lm_eval` command-line entry points pointing to `lm_eval.__main__:cli_evaluate` [pyproject.toml:44-46]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        User["'lm-eval run --model hf'"]
    end

    subgraph "CodeEntitySpace"
        Entry["lm_eval.__main__:cli_evaluate"]
        Eval["lm_eval.evaluator:simple_evaluate"]
        Reg["lm_eval.api.registry:model_registry"]
    end

    User -- "invokes" --> Entry
    Entry -- "calls" --> Eval
    Eval -- "looks up backend in" --> Reg
```

**CLI to Code Mapping**

Sources: [pyproject.toml:45-46](), [lm_eval/__init__.py:17-26](), [README.md:60-66]()

### Package Structure and Registry

The harness relies on a registry-based system to defer loading heavy modeling libraries until requested [lm_eval/models/__init__.py:3]().

*   **Model Registry Mapping**: `MODEL_MAPPING` in `lm_eval/models/__init__.py` binds model identifiers (e.g., `"hf"`, `"vllm"`, `"dummy"`) to their module import paths [lm_eval/models/__init__.py:25-63]().
*   **Lazy Evaluation Loading**: Top-level entry points such as `evaluate` and `simple_evaluate` are lazily resolved in `lm_eval/__init__.py` to accelerate startup times [lm_eval/__init__.py:16-27]().
*   **Package Data**: YAML task configurations and schemas are bundled via `tool.setuptools.package-data` in `pyproject.toml` [pyproject.toml:41-42]().

Sources: [lm_eval/models/__init__.py:25-63](), [lm_eval/__init__.py:16-27](), [pyproject.toml:41-42]()

## Optional Dependencies (Extras)

Model backends and task suites are decoupled from the base package and installed via optional extras defined under `[project.optional-dependencies]` in `pyproject.toml` [pyproject.toml:52-106]().

### Model Backend Extras
*   **`hf`**: Installs `transformers>=4.1`, `torch>=1.8`, `accelerate>=0.26.0`, and `peft>=0.2.0` [pyproject.toml:56]().
*   **`vllm`**: Installs `vllm>=0.18` [pyproject.toml:57]().
*   **`api`**: Installs `requests`, `aiohttp`, `tenacity`, `tqdm`, and `tiktoken` [pyproject.toml:54]().
*   **`litellm`**: Installs `litellm` and networking utilities [pyproject.toml:71]().
*   **`gptq` / `gptqmodel`**: Installs quantization libraries [pyproject.toml:58-59]().

### Specialized Task and Extension Extras
*   **`math`**: Installs `sympy` and `math_verify` for symbolic math verification [pyproject.toml:88]().
*   **`ifeval`**: Installs instruction-following verification packages [pyproject.toml:84]().
*   **`tasks`**: Aggregates specialized subsets including `math`, `multilingual`, `ifeval`, and `longbench` [pyproject.toml:97-106]().

Sources: [pyproject.toml:52-106](), [README.md:69-97]()

## Plugin Architecture & Discovery

Model backends, filters, metrics, and aggregations support zero-config discovery via Python entry points (`lm_eval.*`) or local modules via `--plugins` [README.md:8]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Ext["ExternalPluginPackage"]
    end

    subgraph "CodeEntitySpace"
        LoadPlugins["lm_eval.api.registry:load_plugins"]
        ModelReg["lm_eval.api.registry:model_registry"]
        RegisterAll["lm_eval.models:_register_all_models"]
    end

    RegisterAll -- "calls" --> ModelReg
    RegisterAll -- "invokes" --> LoadPlugins
    LoadPlugins -- "discovers entry_points" --> Ext
```

**Plugin Registration Flow**

Sources: [README.md:8](), [lm_eval/models/__init__.py:66-78]()

Model registration initializes placeholders through `_register_all_models()` on module import, mapping strings to lazy targets [lm_eval/models/__init__.py:66-81]().

Sources: [README.md:8](), [lm_eval/models/__init__.py:66-81]()

## Verification & Initial Configuration

### Verifying Installation
Verify that the `TaskManager` correctly discovers built-in YAML tasks by executing:
```bash
lm-eval ls tasks
```

### High-Performance Transfers
The framework automatically configures environment variables for high-performance Hugging Face downloads if `hf_transfer` or `hf_xet` is detected [lm_eval/__init__.py:10-13]().
*   Sets `HF_XET_HIGH_PERFORMANCE=1` [lm_eval/__init__.py:11]()
*   Sets `HF_HUB_ENABLE_HF_TRANSFER=1` [lm_eval/__init__.py:13]()

### Smoke Test Execution
Run a lightweight evaluation using the Hugging Face backend and the `dummy` or `hf` model class to validate the evaluation pipeline [tests/test_evaluator.py:39-49]():
```bash
lm-eval run --model hf \
    --model_args pretrained=EleutherAI/pythia-160m,device=cpu \
    --tasks arc_easy \
    --limit 10
```

Sources: [lm_eval/__init__.py:10-13](), [README.md:109-130](), [tests/test_evaluator.py:39-49]()

## Development Setup & Quality Control

For contributors and local testing, install development dependencies using the `[dev]` extra group [pyproject.toml:83]():

```bash
pip install -e ".[dev]"
```

*   **Testing**: Unit tests are executed using `pytest` as configured in `.github/workflows/unit_tests.yml` and `pyproject.toml` [pyproject.toml:185-186](), [.github/workflows/unit_tests.yml:78-86]().
*   **Linting & Formatting**: Code quality checks utilize `ruff` and `pre-commit` hooks [.pre-commit-config.yaml:29-36]().

Sources: [pyproject.toml:83](), [pyproject.toml:185-186](), [.github/workflows/unit_tests.yml:78-86](), [.pre-commit-config.yaml:29-36]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/README.md](docs/README.md)
- [docs/plugins.md](docs/plugins.md)
- [lm_eval/_cli/run.py](lm_eval/_cli/run.py)
- [lm_eval/_cli/utils.py](lm_eval/_cli/utils.py)
- [lm_eval/config/__init__.py](lm_eval/config/__init__.py)
- [lm_eval/config/evaluate_config.py](lm_eval/config/evaluate_config.py)
- [lm_eval/loggers/__init__.py](lm_eval/loggers/__init__.py)
- [lm_eval/loggers/trackio_logger.py](lm_eval/loggers/trackio_logger.py)
- [lm_eval/loggers/wandb_logger.py](lm_eval/loggers/wandb_logger.py)
- [tests/test_cli_subcommands.py](tests/test_cli_subcommands.py)
- [tests/test_cli_utils.py](tests/test_cli_utils.py)
- [tests/test_plugins.py](tests/test_plugins.py)

</details>



This document describes the command-line interface (CLI) for the `lm-evaluation-harness`. The CLI provides commands for running evaluations, listing available tasks and models, and validating task configurations. It is the primary interface for most users of the library.

For programmatic usage from Python scripts, see [Python API](1.4). For information on installing and setting up the evaluation harness, see [Installation & Setup](1.2).

---

## CLI Architecture and Entry Point

The `lm-evaluation-harness` CLI is organized into subcommands that handle different aspects of the evaluation workflow. The CLI entry point is defined in `pyproject.toml` as `lm-eval` and `lm_eval`, both routing to `lm_eval.__main__:cli_evaluate`.

The `HarnessCLI` class in `lm_eval/_cli/harness.py` manages the main `argparse` parser and its sub-parsers [tests/test_cli_subcommands.py:20-36]().

### CLI Command Flow
This diagram bridges the Natural Language commands to the Code Entity Space.

```mermaid
graph TB
    subgraph "CLI Entry Points"
        Entry["lm-eval command"]
        AltEntry["python -m lm_eval"]
    end
    
    subgraph "lm_eval/__main__.py"
        CliEvaluate["cli_evaluate()"]
        Parser["HarnessCLI parser"]
        
        subgraph "Subcommand Handlers"
            RunCmd["Run._execute()"]
            LsCmd["List._execute()"]
            ValidateCmd["Validate._execute()"]
        end
    end
    
    subgraph "Core Evaluation Layer"
        SimpleEval["simple_evaluate()"]
        TMgr["TaskManager"]
    end
    
    Entry --> CliEvaluate
    AltEntry --> CliEvaluate
    
    CliEvaluate --> Parser
    Parser --> RunCmd
    Parser --> LsCmd
    Parser --> ValidateCmd
    
    RunCmd --> SimpleEval
    LsCmd --> TMgr
    ValidateCmd --> TMgr
```
Sources: [tests/test_cli_subcommands.py:20-36](), [lm_eval/_cli/run.py:47]()

---

## Subcommand Overview

The CLI provides three primary subcommands:

| Subcommand | Purpose | Key Arguments |
|------------|---------|---------------|
| `run` | Execute model evaluations on tasks | `--model`, `--tasks`, `--model_args` |
| `ls` | List available tasks, groups, subtasks, or tags | `tasks`, `groups`, `subtasks`, `tags` |
| `validate` | Validate task configurations | `--tasks`, `--include_path` |

### Legacy Compatibility
The original single-command interface is still supported. Running `lm-eval --model hf --tasks hellaswag` automatically inserts the `run` subcommand [tests/test_cli_subcommands.py:37-46](). This is implemented by checking if the first argument is a known subcommand and prepending `run` if not [tests/test_cli_subcommands.py:37-46]().

Sources: [tests/test_cli_subcommands.py:20-64]()

---

## Command: `lm-eval run`

The `run` subcommand executes evaluations. It handles model initialization, task loading via the `TaskManager`, and calls the evaluation pipeline.

### EvaluatorConfig Precedence and Argument Parsing
Arguments are parsed using specialized actions in `lm_eval/_cli/utils.py` to handle complex types:
*   **`MergeDictAction`**: Used for `--model_args` and `--gen_kwargs`. It can parse `key=val` strings or JSON strings, merging them into a dictionary [lm_eval/_cli/utils.py:161-200]().
*   **`SplitArgs`**: Handles comma-separated or space-separated task lists [lm_eval/_cli/run.py:65-76]().

### Logic Precedence
1.  **CLI Arguments**: Have the highest priority and override other settings [lm_eval/config/evaluate_config.py:35-206]().
2.  **Config File**: Specified via `--config`, provides a base set of arguments using `EvaluatorConfig` [lm_eval/config/evaluate_config.py:35-68]().
3.  **Task Defaults**: Settings defined within the task YAML (e.g., `num_fewshot`, `batch_size`).

### Key Arguments [lm_eval/_cli/run.py:49-196]()
*   `--model (-M)`: The model backend (e.g., `hf`, `vllm`, `sglang`, `openai-completions`). Backends are registered in the `model_registry`.
*   `--model_args (-a)`: Key-value pairs for model initialization (e.g., `pretrained=gpt2`).
*   `--tasks (-t)`: List of tasks to evaluate.
*   `--num_fewshot (-f)`: Number of examples in context.
*   `--batch_size (-b)`: Integer, `auto`, or `auto:N` (re-tunes N times).
*   `--apply_chat_template`: Wraps prompts in the model's chat template.
*   `--log_samples (-s)`: Saves all model inputs/outputs to the output path.
*   `--use_cache (-c)`: Path prefix for SQLite cache of model responses.

Sources: [lm_eval/_cli/run.py:49-196](), [lm_eval/_cli/utils.py:161-200](), [lm_eval/config/evaluate_config.py:35-206]()

---

## Command: `lm-eval ls`

The `ls` subcommand queries the `TaskManager` to discover available tasks and groupings.

```mermaid
graph LR
    subgraph "CLI Command"
        LS["lm-eval ls &lt;what&gt;"]
    end
    
    subgraph "TaskManager Logic"
        TM["TaskManager"]
        LT["list_all_tasks()"]
    end
    
    LS --> TM
    TM --> LT
    LT -- "what='tasks'" --> T1["All Tasks + Groups"]
    LT -- "what='groups'" --> T2["Groups Only"]
    LT -- "what='tags'" --> T3["Tags Only"]
```

### Usage Examples
*   `lm-eval ls tasks`: Lists every registered task and group [tests/test_cli_subcommands.py:105-121]().
*   `lm-eval ls groups`: Lists only top-level groups [tests/test_cli_subcommands.py:122-140]().
*   `lm-eval ls tags`: Lists available task tags.

Sources: [tests/test_cli_subcommands.py:65-141]()

---

## Command: `lm-eval validate`

The `validate` subcommand checks the integrity of task YAML configurations without running a full evaluation. It uses the `TaskManager` to load the specified tasks and ensures they are correctly formatted and their datasets are reachable.

### Integrity Checks
When `--check_integrity` is used in a `run` or `validate` context, the harness can trigger the task's internal test suite validation before evaluation [lm_eval/config/evaluate_config.py:112-114]().

Sources: [lm_eval/config/evaluate_config.py:112-114]()

---

## Implementation Details: Data Flow

When a user runs `lm-eval run`, the following data flow occurs:

1.  **Argument Parsing**: `HarnessCLI` parses the raw `sys.argv`. `MergeDictAction` converts `model_args` into a Python dictionary [lm_eval/_cli/utils.py:161-200]().
2.  **TaskManager Initialization**: A `TaskManager` is created, scanning tasks and any `--include_path` for YAML files.
3.  **Simple Evaluate**: The parsed arguments are passed to `simple_evaluate()`, which serves as the high-level entry point to the evaluation pipeline.
4.  **Result Accumulation**: Results are gathered and eventually consolidated into the final reporting format.

Sources: [lm_eval/_cli/utils.py:161-200]()

---

# Page: Python API

# Python API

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



This page documents the programmatic interface for running evaluations in `lm-evaluation-harness`. For command-line usage, see [Command-Line Interface](1.3). For understanding the underlying evaluation flow, see [Evaluation Pipeline](2.1).

The Python API provides two main entry points:
- **`simple_evaluate()`**: High-level function that handles model instantiation and task loading. [lm_eval/evaluator.py:54-160]()
- **`evaluate()`**: Lower-level function for fine-grained control with pre-initialized models. [lm_eval/evaluator.py:427-479]()

---

## Overview

### API Entry Points and Relationship
```mermaid
graph TB
    User["UserCode"]
    SimpleEval["simple_evaluate()"]
    Evaluate["evaluate()"]
    GetModel["get_model()"]
    TaskManager["TaskManager"]
    LM["LMInstance"]
    TaskDict["task_dict"]
    Results["ResultsDict"]
    
    User -->|"model='hf', tasks=['hellaswag']"| SimpleEval
    User -->|"lm=my_model, task_dict=tasks"| Evaluate
    
    SimpleEval -->|"Instantiates model"| GetModel
    SimpleEval -->|"Loads tasks"| TaskManager
    GetModel --> LM
    TaskManager --> TaskDict
    
    SimpleEval -->|"Calls internally"| Evaluate
    
    LM --> Evaluate
    TaskDict --> Evaluate
    Evaluate --> Results
    SimpleEval --> Results
```
Sources: [lm_eval/evaluator.py:54-160](), [lm_eval/evaluator.py:161-423](), [lm_eval/evaluator.py:427-714]()

**Purpose**: `simple_evaluate()` is a convenience wrapper that instantiates the model and loads tasks before calling `evaluate()`. [lm_eval/evaluator.py:54-160]()

---

## Function Reference

### `simple_evaluate()`

The primary entry point for programmatic evaluation. This function handles model instantiation, task loading, and evaluation orchestration.

**Location**: [lm_eval/evaluator.py:54-160]()

**Signature**:
```python
def simple_evaluate(
    model: str | LM,
    model_args: str | dict[str, str | int | float] | None = None,
    tasks: list[str | dict[str, Any] | Task] | None = None,
    num_fewshot: int | None = None,
    batch_size: int | str | None = None,
    max_batch_size: int | None = None,
    device: str | None = None,
    use_cache: str | None = None,
    cache_requests: bool = False,
    rewrite_requests_cache: bool = False,
    delete_requests_cache: bool = False,
    limit: int | float | None = None,
    samples: dict[str, list[int]] | None = None,
    bootstrap_iters: int = 100000,
    check_integrity: bool = False,
    write_out: bool = False,
    log_samples: bool = True,
    evaluation_tracker: EvaluationTracker | None = None,
    system_instruction: str | None = None,
    apply_chat_template: bool | str = False,
    fewshot_as_multiturn: bool = True,
    gen_kwargs: str | dict[str, str | float | int] | None = None,
    task_manager: TaskManager | None = None,
    verbosity=None,
    predict_only: bool = False,
    random_seed: int = DEFAULT_RANDOM_SEED,
    numpy_random_seed: int = DEFAULT_OTHER_SEED,
    torch_random_seed: int = DEFAULT_OTHER_SEED,
    fewshot_random_seed: int = DEFAULT_OTHER_SEED,
    confirm_run_unsafe_code: bool = False,
    metadata: dict[str, Any] | None = None,
) -> EvalResults | None:
```
Sources: [lm_eval/evaluator.py:54-87]()

**Key Parameters**:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `str \| LM` | Model name (e.g., `"hf"`) or pre-initialized `LM` instance. [lm_eval/evaluator.py:91-92]() |
| `model_args` | `str \| dict` | Arguments for model initialization (e.g., `"pretrained=gpt2"`). [lm_eval/evaluator.py:93-95]() |
| `tasks` | `list[str \| dict \| Task]` | Task names, configs, or `Task` objects to evaluate. [lm_eval/evaluator.py:96-98]() |
| `num_fewshot` | `int` | Number of few-shot examples (overrides task defaults). [lm_eval/evaluator.py:99]() |
| `batch_size` | `int \| str` | Batch size or `"auto"` for automatic detection. [lm_eval/evaluator.py:100]() |
| `device` | `str` | PyTorch device (e.g. `"cpu"` or `"cuda:0"`). [lm_eval/evaluator.py:103-104]() |
| `use_cache` | `str` | Path to a sqlite db file for caching model responses. [lm_eval/evaluator.py:105-106]() |
| `limit` | `int \| float` | Limit examples per task (for testing); if <1, treated as percentage. [lm_eval/evaluator.py:113-115]() |
| `bootstrap_iters` | `int` | Bootstrap iterations for confidence intervals (0 to disable). [lm_eval/evaluator.py:120-122]() |
| `log_samples` | `bool` | Whether to log individual model outputs and documents. [lm_eval/evaluator.py:127-128]() |
| `apply_chat_template` | `bool \| str` | Apply chat template (`True` for default, string for specific template). [lm_eval/evaluator.py:133-136]() |
| `gen_kwargs` | `str \| dict` | Generation parameters for `generate_until` tasks. [lm_eval/evaluator.py:139-140]() |

Sources: [lm_eval/evaluator.py:88-155]()

**Returns**: `EvalResults` dictionary with results on rank 0, `None` on other ranks. [lm_eval/evaluator.py:158-159]()

### Model Instantiation Logic
```mermaid
graph LR
    Input["InputModelArg"]
    IsString{IsStringCheck}
    ParseArgs["ParseArgsFunction"]
    GetModelCls["get_model()"]
    CreateModel["create_from_arg_string()"]
    WrapCache["CachingLM"]
    LMInstance["LMInstance"]
    
    Input --> IsString
    IsString -->|"Yes"| ParseArgs
    IsString -->|"No"| LMInstance
    ParseArgs --> GetModelCls
    GetModelCls --> CreateModel
    CreateModel --> WrapCache
    WrapCache --> LMInstance
```
Sources: [lm_eval/evaluator.py:228-278](), [lm_eval/api/registry.py:62-79]()

**Model Instantiation**: String model names are resolved through the `model_registry` and instantiated with provided args. [lm_eval/api/registry.py:62-79]()

Sources: [lm_eval/evaluator.py:228-278](), [lm_eval/api/registry.py:62-79]()

### Task Loading Logic
```mermaid
graph LR
    TaskList["TaskListParam"]
    TaskMgr["TaskManager"]
    GetTaskDict["get_task_dict()"]
    AdjustConfig["_adjust_config()"]
    TaskDict["TaskDict"]
    
    TaskList --> GetTaskDict
    TaskMgr --> GetTaskDict
    GetTaskDict --> AdjustConfig
    AdjustConfig --> TaskDict
```
Sources: [lm_eval/evaluator.py:280-348](), [lm_eval/tasks/__init__.py:137-177]()

**Task Loading**: Task names/configs are converted to a `task_dict` via `TaskManager.load_task_or_group` with configuration overrides applied. [lm_eval/tasks/__init__.py:137-177]()

Sources: [lm_eval/evaluator.py:280-348](), [lm_eval/tasks/__init__.py:137-177]()

---

### `evaluate()`

Lower-level evaluation function that accepts pre-initialized model and task objects. Use this when you need full control over model instantiation or want to run multiple evaluations with the same model.

**Location**: [lm_eval/evaluator.py:427-479]()

**Signature**:
```python
def evaluate(
    lm: LM,
    task_dict: dict[str, Task],
    limit: int | float | None = None,
    samples: dict[str, list[int]] | None = None,
    cache_requests: bool = False,
    rewrite_requests_cache: bool = False,
    bootstrap_iters: int = 100000,
    check_integrity: bool = False,
    write_out: bool = False,
    log_samples: bool = True,
    evaluation_tracker: EvaluationTracker | None = None,
    system_instruction: str | None = None,
    apply_chat_template: bool | str = False,
    fewshot_as_multiturn: bool = False,
    verbosity: str = "INFO",
    predict_only: bool = False,
    random_seed: int = DEFAULT_RANDOM_SEED,
    numpy_random_seed: int = DEFAULT_OTHER_SEED,
    torch_random_seed: int = DEFAULT_OTHER_SEED,
    fewshot_random_seed: int = DEFAULT_OTHER_SEED,
    confirm_run_unsafe_code: bool = False,
) -> EvalResults | None:
```
Sources: [lm_eval/evaluator.py:427-458]()

### Evaluation Pipeline Execution
```mermaid
graph TB
    LM["LMInstance"]
    TaskDict["TaskDict"]
    BuildReqs["build_all_requests()"]
    Instances["InstanceObjects"]
    GroupByType["GroupByType"]
    LogLik["loglikelihood()"]
    GenUntil["generate_until()"]
    Filters["apply_filters()"]
    ProcessRes["process_results()"]
    Aggregate["AggregateMetrics"]
    Results["ResultsDict"]
    
    LM --> LogLik
    LM --> GenUntil
    TaskDict --> BuildReqs
    BuildReqs --> Instances
    Instances --> GroupByType
    
    GroupByType -->|"loglikelihood"| LogLik
    GroupByType -->|"generate_until"| GenUntil
    
    LogLik --> Filters
    GenUntil --> Filters
    
    Filters --> ProcessRes
    ProcessRes --> Aggregate
    Aggregate --> Results
```
Sources: [lm_eval/evaluator.py:527-705](), [lm_eval/api/task.py:266-378]()

Sources: [lm_eval/evaluator.py:527-705](), [lm_eval/api/task.py:266-378]()

---

## Return Structure

Both functions return a dictionary (on rank 0 only) containing: [lm_eval/evaluator.py:158-159]()

| Key | Description |
|-----|-------------|
| `results` | Dictionary mapping task names to metric values (e.g., `acc,none`). [lm_eval/evaluator.py:701-705]() |
| `groups` | Aggregated results for task groups. [lm_eval/evaluator.py:706-710]() |
| `configs` | Full configuration for each evaluated task. [lm_eval/evaluator.py:714]() |
| `samples` | Individual model outputs and metrics per sample (if `log_samples=True`). [lm_eval/evaluator.py:714]() |
| `config` | The `EvaluatorConfig` used for the run. [lm_eval/evaluator.py:714]() |

### Result Consolidation Pipeline
```mermaid
graph TB
    TaskOutputs["ResultAccObjects"]
    CalcAgg["calculate_aggregate_metric()"]
    ConsolidateResults["consolidate_results()"]
    ConsolidateGroups["consolidate_group_results()"]
    PrepPrint["prepare_print_tasks()"]
    Results["ResultsDict"]
    Samples["SamplesDict"]
    
    TaskOutputs --> CalcAgg
    CalcAgg --> ConsolidateResults
    ConsolidateResults --> ConsolidateGroups
    ConsolidateGroups --> PrepPrint
    PrepPrint --> Results
    
    TaskOutputs -->|"if log_samples"| Samples
```
Sources: [lm_eval/evaluator.py:701-714](), [lm_eval/evaluator_utils.py:19-22]()

Sources: [lm_eval/evaluator.py:701-714](), [lm_eval/evaluator_utils.py:19-22]()

---

## Usage Examples

### Basic Evaluation

```python
import lm_eval

results = lm_eval.simple_evaluate(
    model="hf",
    model_args="pretrained=EleutherAI/pythia-160m,dtype=float32",
    tasks=["hellaswag", "arc_easy"],
    num_fewshot=5,
    batch_size=16,
    device="cuda:0"
)

# Access results
hellaswag_acc = results["results"]["hellaswag"]["acc,none"]
print(f"HellaSwag accuracy: {hellaswag_acc:.4f}")
```

### Direct `evaluate()` Usage

```python
from lm_eval import evaluate
from lm_eval.api.registry import get_model
from lm_eval.tasks import TaskManager

# Initialize model manually via registry
lm = get_model("hf")(
    pretrained="EleutherAI/pythia-160m",
    device="cpu"
)

# Load tasks manually via TaskManager
task_manager = TaskManager()
task_dict = task_manager.load(["wikitext"])

# Evaluate
results = evaluate(
    lm=lm,
    task_dict=task_dict,
    limit=100,
    bootstrap_iters=10000
)
```
Sources: [lm_eval/evaluator.py:427-479](), [lm_eval/api/registry.py:71-72](), [lm_eval/tasks/manager.py:21-174]()

---

## Parameter Data Flow

```mermaid
graph TB
    User["UserCode"]
    SimpleEval["simple_evaluate()"]
    Evaluate["evaluate()"]
    
    ModelStr["ModelStringParam"]
    ModelArgs["ModelArgsParam"]
    TaskList["TaskListParam"]
    Config["ConfigParams"]
    
    GetModel["get_model()"]
    LMInst["LMInstance"]
    TaskMgr["TaskManager"]
    TaskDict["TaskDict"]
    
    LMParam["LMParam"]
    TaskDictParam["TaskDictParam"]
    EvalConfig["EvalConfigParams"]
    
    BuildReqs["build_all_requests()"]
    RunInference["RunModelInference"]
    Results["ResultsDict"]
    
    User --> ModelStr
    User --> ModelArgs
    User --> TaskList
    User --> Config
    
    ModelStr --> SimpleEval
    ModelArgs --> SimpleEval
    TaskList --> SimpleEval
    Config --> SimpleEval
    
    SimpleEval --> GetModel
    SimpleEval --> TaskMgr
    
    GetModel --> LMInst
    TaskMgr --> TaskDict
    
    LMInst --> LMParam
    TaskDict --> TaskDictParam
    
    LMParam --> Evaluate
    TaskDictParam --> Evaluate
    Config --> EvalConfig
    EvalConfig --> Evaluate
    
    Evaluate --> BuildReqs
    BuildReqs --> RunInference
    RunInference --> Results
```
Sources: [lm_eval/evaluator.py:54-423](), [lm_eval/evaluator.py:427-714]()

Sources: [lm_eval/evaluator.py:54-423](), [lm_eval/evaluator.py:427-714]()

---

## Best Practices

1. **Use `simple_evaluate()`**: For standard benchmarks, as it handles boilerplate like `TaskManager` instantiation and `model_args` parsing. [lm_eval/evaluator.py:54-160]()
2. **Use `evaluate()`**: When running multiple evaluations on the same model instance to avoid reloading weights, or when the model requires complex manual setup. [lm_eval/evaluator.py:427-479]()
3. **Caching**: Provide a path to `use_cache` to store model responses in a SQLite database, enabling resumption and faster iteration. [lm_eval/evaluator.py:105-106]()
4. **Efficiency**: Set `bootstrap_iters=0` to skip the expensive stderr calculation during rapid testing. [lm_eval/evaluator.py:120-122]()

Sources: [lm_eval/evaluator.py:54-714]()

---

# Page: Core Architecture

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

# Page: Evaluation Pipeline

# Evaluation Pipeline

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



This document details the complete evaluation workflow in the `lm-evaluation-harness`, from task loading through request batching, model inference, filtering, and metric aggregation. The pipeline is orchestrated by two main functions in `lm_eval/evaluator.py`: `simple_evaluate()` [lm_eval/evaluator.py:54-160]() handles initialization and configuration, while `evaluate()` [lm_eval/evaluator.py:423-714]() executes the core evaluation loop.

## Overview

The evaluation pipeline consists of seven distinct stages that transform task definitions into final metrics:

| Stage | Primary Functions | Key Data Structures |
|-------|------------------|---------------------|
| **1. Task Loading** | `TaskManager.load_task_or_group()`, `get_task_dict()` [lm_eval/tasks/__init__.py:137-177]() | `Dict[str, Task]`, `ConfigurableTask` |
| **2. Request Building** | `Task.build_all_requests()`, `Task.construct_requests()` [lm_eval/api/task.py:266-378]() | `List[Instance]` [lm_eval/api/instance.py:24-38]() |
| **3. Request Grouping** | `defaultdict` organization by `request_type` [lm_eval/evaluator.py:488]() | `Dict[OutputType, List[Instance]]` |
| **4. Request Batching** | Clone by `req.repeats`, add `padding_requests` [lm_eval/evaluator.py:580-586]() | `List[Instance]` (cloned) |
| **5. Model Inference** | `lm.loglikelihood()`, `lm.generate_until()`, `lm.loglikelihood_rolling()` [lm_eval/api/model.py:52-201]() | Response tuples/strings |
| **6. Response Filtering** | `Task.apply_filters()`, `FilterEnsemble.apply()` [lm_eval/api/task.py:503-510]() | `Instance.filtered_resps` dict |
| **7. Metric Aggregation** | `Task.process_results()`, `ResultAcc` aggregation [lm_eval/evaluator_utils.py:19-26]() | Aggregated metrics with stderr |

The entry point `simple_evaluate()` [lm_eval/evaluator.py:54-160]() initializes the model and task manager, then delegates to `evaluate()` [lm_eval/evaluator.py:423-714]() for execution.

Sources: [lm_eval/evaluator.py:54-714](), [lm_eval/api/task.py:64-210]()

## Pipeline Stages

The evaluation pipeline follows a linear flow with distinct phases. This diagram maps natural language descriptions to the actual code functions that implement each stage:

**Evaluation Pipeline Flow with Code Functions**

```mermaid
graph TB
    Entry["simple_evaluate()"] --> InitModel["Model Initialization"]
    InitModel --> InitTaskMgr["TaskManager()"]
    
    InitTaskMgr --> TaskLoad["1. Task Loading"]
    TaskLoad --> AdjustCfg["_adjust_config()"]
    AdjustCfg --> EvalEntry["evaluate()"]
    
    EvalEntry --> ReqBuild["2. Request Building"]
    ReqBuild --> ReqGroup["3. Request Grouping"]
    ReqGroup --> ReqBatch["4. Request Batching"]
    
    ReqBatch --> Inference["5. Model Inference"]
    Inference --> AttachResp["Attach Responses"]
    AttachResp --> Filter["6. Response Filtering"]
    
    Filter --> ProcessLoop["7. Metric Calculation"]
    ProcessLoop --> ResultAcc["ResultAcc.add_metric()"]
    ResultAcc --> Consolidate["consolidate_results()"]
```

Sources: [lm_eval/evaluator.py:54-714](), [lm_eval/tasks/__init__.py:137-177](), [lm_eval/api/task.py:266-378](), [lm_eval/evaluator_utils.py:19-26]()

## Stage 1: Task Loading

The pipeline begins by loading task definitions through `TaskManager`, which discovers YAML configurations and instantiates `Task` objects.

**Task Loading and Initialization Process**

```mermaid
graph TB
    Entry["simple_evaluate()"] --> CheckModel{"isinstance model str"}
    CheckModel -->|Yes| GetModel["get_model()"]
    GetModel --> CreateLM["LM.create_from_arg_string()"]
    CheckModel -->|No| UseModel["Use pre-initialized LM"]
    
    CreateLM --> CheckCache{"use_cache not None"}
    UseModel --> CheckCache
    CheckCache -->|Yes| WrapCache["CachingLM()"]
    CheckCache -->|No| InitTaskMgr["TaskManager()"]
    WrapCache --> InitTaskMgr
    
    InitTaskMgr --> GetTaskDict["get_task_dict()"]
    GetTaskDict --> LoadIndiv["TaskManager.load_task_or_group()"]
    
    LoadIndiv --> InstantiateTask["ConfigurableTask()"]
    
    InstantiateTask --> AdjustConfig["_adjust_config()"]
    AdjustConfig --> TaskDict["task_dict: Dict[str, Task]"]
```

Sources: [lm_eval/evaluator.py:225-345](), [lm_eval/tasks/manager.py:166-367](), [lm_eval/api/task.py:64-124]()

## Stage 2: Request Building

Tasks transform dataset documents into `Instance` objects [lm_eval/api/instance.py:24-38]() containing model input arguments. The `build_all_requests()` method [lm_eval/api/task.py:266-378]() coordinates document iteration and request construction.

**Request Building Process with Code Entities**

```mermaid
graph TB
    EvalCall["evaluate() calls task.build_all_requests()"] --> CheckCache{"cache_requests"}
    CheckCache -->|Yes| LoadCache["load_from_cache()"]
    CheckCache -->|No| BuildNew["Build new instances"]
    
    BuildNew --> DocIter["doc_iterator()"]
    DocIter --> DocLoop["for doc_id doc in doc_id_docs"]
    
    DocLoop --> FSContext["fewshot_context()"]
    FSContext --> Construct["construct_requests()"]
    Construct --> CreateInst["Create Instance objects"]
    
    CreateInst --> SetInstances["self._instances = flattened"]
    SetInstances --> CheckSaveCache{"cache_requests"}
    CheckSaveCache -->|Yes| SaveCache["save_to_cache()"]
```

Sources: [lm_eval/api/task.py:266-378](), [lm_eval/api/instance.py:24-38](), [lm_eval/evaluator.py:528-546]()

## Stage 3 & 4: Request Grouping and Batching

The `evaluate()` function groups instances by their `request_type` [lm_eval/evaluator.py:553-555]() and prepares them for batched execution, including cloning for `repeats` [lines 580-582]() and padding for distributed runs [lines 584-586]().

**Request Grouping and Batching in evaluate()**

```mermaid
graph TB
    BuildComplete["All tasks.build_all_requests() complete"] --> InitStructures["requests = defaultdict(list)"]
    
    InitStructures --> LoopInstances["for instance in task.instances"]
    LoopInstances --> GroupByType["reqtype = instance.request_type"]
    
    GroupByType --> CheckDistrib{"lm.world_size > 1"}
    CheckDistrib -->|Yes| CalcPadding["numpad calculation"]
    
    CalcPadding --> CloneRepeats["cloned_reqs.extend([req] * req.repeats)"]
    CloneRepeats --> AddPadding["cloned_reqs.extend padding"]
    AddPadding --> ExecuteModel["resps = getattr(lm, reqtype)(cloned_reqs)"]
```

Sources: [lm_eval/evaluator.py:488-596](), [lm_eval/api/instance.py:24-38]()

## Stage 5: Model Inference

Inference is executed through the `LM` abstract interface [lm_eval/api/model.py:52-201](). Dynamic method dispatch calls the backend and attaches responses to each `Instance.resps` [lm_eval/evaluator.py:593]().

**Model Execution and Response Attachment Flow**

```mermaid
graph TB
    IterReqTypes["for reqtype reqs in requests.items()"] --> DynamicCall["resps = getattr(lm, reqtype)(cloned_reqs)"]
    
    DynamicCall --> MethodDispatch{"reqtype value"}
    MethodDispatch -->|"loglikelihood"| CallLoglike["lm.loglikelihood()"]
    MethodDispatch -->|"generate_until"| CallGenerate["lm.generate_until()"]
    
    CallLoglike --> ZipLoop["for x req in zip(resps, cloned_reqs)"]
    ZipLoop --> AppendResp["req.resps.append(x)"]
```

Sources: [lm_eval/evaluator.py:577-596](), [lm_eval/api/model.py:52-201]()

## Stage 6: Response Filtering

Tasks apply `FilterEnsemble` pipelines to process raw outputs (e.g., regex extraction). Filtered values are stored in `instance.filtered_resps` [lm_eval/api/instance.py:24-38]().

**Filter Application Flow in evaluate()**

```mermaid
graph TB
    InferenceComplete["Model inference complete"] --> LoopTasks["for task_output in eval_tasks"]
    
    LoopTasks --> ApplyFilters["task.apply_filters()"]
    ApplyFilters --> EnsembleApply["FilterEnsemble.apply()"]
    EnsembleApply --> PipelineLoop["for filter_pipeline in self.filters"]
```

Sources: [lm_eval/evaluator.py:602-604](), [lm_eval/api/task.py:503-510]()

## Stage 7: Metric Calculation and Aggregation

Metrics are computed per-document via `process_results()` [lm_eval/api/task.py:400-411]() and aggregated across all documents.

**Metric Computation and Aggregation Pipeline**

```mermaid
graph TB
    FiltersApplied["Filters applied to all instances"] --> GroupByDoc["instances_by_doc_id = defaultdict(list)"]
    
    GroupByDoc --> DocLoop["for doc_id doc in doc_iterator"]
    DocLoop --> ProcessResults["metrics = task.process_results()"]
    
    ProcessResults --> ResultAccAdd["result_acc.add_metric()"]
    
    ResultAccAdd --> Consolidate["consolidate_results()"]
```

Sources: [lm_eval/evaluator.py:607-714](), [lm_eval/evaluator_utils.py:19-26]()

## Configuration Override System

CLI parameters override task YAML configs via `_adjust_config()` [lm_eval/evaluator.py:294-343]().

| CLI Parameter | Override Action | Code Reference |
|---------------|----------------|----------------|
| `--gen_kwargs` | Updates `generation_kwargs` | [lm_eval/evaluator.py:305-308]() |
| `--predict_only` | Replaces metrics with `bypass` | [lm_eval/evaluator.py:313-318]() |
| `--num_fewshot` | Overrides task's `num_fewshot` | [lm_eval/evaluator.py:322-331]() |

Sources: [lm_eval/evaluator.py:294-343](), [lm_eval/api/task.py:518-561]()

---

# Page: Request Generation and Instance Lifecycle

# Request Generation and Instance Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/api/filter.py](lm_eval/api/filter.py)
- [lm_eval/api/instance.py](lm_eval/api/instance.py)
- [lm_eval/tasks/super_glue/cb/t5_utils.py](lm_eval/tasks/super_glue/cb/t5_utils.py)
- [lm_eval/tasks/super_glue/multirc/t5_utils.py](lm_eval/tasks/super_glue/multirc/t5_utils.py)
- [lm_eval/tasks/super_glue/record/t5_utils.py](lm_eval/tasks/super_glue/record/t5_utils.py)
- [lm_eval/tasks/super_glue/wsc/t5_utils.py](lm_eval/tasks/super_glue/wsc/t5_utils.py)

</details>



## Purpose and Scope

This document explains how evaluation requests are generated from task documents, how they flow through the system as `Instance` objects, and how responses are attached and processed. This covers the transformation from raw dataset examples to executable model requests and back to results.

For information about task configuration and document processing, see [Task System and TaskManager](#2.3). For details on model execution and batching, see [Model Interface](#2.4). For response filtering, see [Response Filtering](#5.3).

Sources: [lm_eval/api/instance.py:1-38](), [lm_eval/api/filter.py:1-56]()

---

## Instance: The Core Request Object

An `Instance` is the fundamental unit of work in the evaluation harness. Each Instance represents a single request to the language model, containing all necessary information to execute the request and process the response.

### Instance Structure

```mermaid
graph TB
    Instance["Instance"]
    
    Instance --> request_type["request_type"]
    Instance --> args["args"]
    Instance --> doc["doc"]
    Instance --> doc_id["doc_id"]
    Instance --> idx["idx"]
    Instance --> metadata["metadata"]
    Instance --> repeats["repeats"]
    Instance --> resps["resps"]
    Instance --> filtered_resps["filtered_resps"]
```

Sources: [lm_eval/api/instance.py:10-38]()

| Field | Type | Purpose |
|-------|------|---------|
| `request_type` | `OutputType` | Determines which model method to invoke: `loglikelihood`, `generate_until`, `loglikelihood_rolling`, or `multiple_choice` [lm_eval/api/instance.py:5-12]() |
| `args` | tuple | Model-specific arguments (e.g., context and continuation for loglikelihood) [lm_eval/api/instance.py:31-38]() |
| `doc` | dict | Original document from the dataset [lm_eval/api/instance.py:13]() |
| `doc_id` | int | Unique identifier for the document within the task [lm_eval/api/instance.py:24]() |
| `idx` | int | Index when multiple requests are generated per document [lm_eval/api/instance.py:15]() |
| `metadata` | tuple | Contains `(task_name, doc_id, repeats)` for tracking [lm_eval/api/instance.py:16-18]() |
| `repeats` | int | Number of times to execute this request (for majority voting, non-greedy sampling) [lm_eval/api/instance.py:25]() |
| `resps` | list | Populated with raw model responses during execution [lm_eval/api/instance.py:19]() |
| `filtered_resps` | dict | Responses after applying filters, keyed by filter name [lm_eval/api/instance.py:20]() |

Sources: [lm_eval/api/instance.py:1-38]()

---

## Request Generation Pipeline

### Overview

**Request Generation Flow**

```mermaid
graph TB
    subgraph "TaskBuild"
        CheckCache["Check Request Cache"]
        LoadCache["Load from cache"]
        DocIter["Document Iterator"]
        
        subgraph "Per Document Loop"
            FewshotCtx["Generate Fewshot Context"]
            ConstructReq["Construct Requests"]
            CreateInst["Create Instance Objects"]
        end
        
        FlattenSlice["Flatten & Slice Instances"]
        SaveCache["Save to Cache"]
        SetInstances["Set self._instances"]
    end
    
    CheckCache --> LoadCache
    LoadCache -->|Cache Hit| SetInstances
    LoadCache -->|Cache Miss| DocIter
    DocIter --> FewshotCtx
    FewshotCtx --> ConstructReq
    ConstructReq --> CreateInst
    CreateInst -->|Next Doc| FewshotCtx
    CreateInst --> FlattenSlice
    FlattenSlice --> SaveCache
    SaveCache --> SetInstances
```

Sources: [lm_eval/api/task.py:266-378]()

---

### build_all_requests() Method

The `build_all_requests()` method is called once per task during evaluation setup. It transforms dataset documents into executable `Instance` objects.

**Common Patterns by Output Type:**

| Output Type | Instances Per Document | Example |
|-------------|------------------------|---------|
| `loglikelihood` | 1 | Binary classification: compute P(label\|context) |
| `multiple_choice` | N choices | Multiple choice: compute P(choice_i\|context) for each choice |
| `loglikelihood_rolling` | 1 | Perplexity: compute P(entire_document) |
| `generate_until` | 1 | Open-ended generation with stopping criteria |

Sources: [lm_eval/api/instance.py:5-7](), [lm_eval/api/task.py:266-378]()

---

## Instance Lifecycle Phases

### Complete Lifecycle Diagram

```mermaid
graph TB
    subgraph "Phase1"
        Docs["Dataset documents"]
        DocIter["doc_iterator"]
        BuildReq["build_all_requests"]
        FewshotGen["fewshot_context"]
        ConstructReq["construct_requests"]
        Instances["List[Instance]"]
        
        Docs --> DocIter
        DocIter --> BuildReq
        BuildReq --> FewshotGen
        FewshotGen --> ConstructReq
        ConstructReq --> Instances
    end
    
    subgraph "Phase2"
        Instances --> GroupLoop["Group by request_type"]
        GroupLoop --> ReqDict["requests dict"]
    end
    
    subgraph "Phase3"
        ReqDict --> Clone["Clone by repeats"]
        Clone --> Pad["Add padding for FSDP/DDP"]
    end
    
    subgraph "Phase4"
        Pad --> ModelCall["lm.request_type"]
        ModelCall --> Resps["resps list"]
    end
    
    subgraph "Phase5"
        Resps --> Attach["Attach to Instance"]
    end
    
    subgraph "Phase6"
        Attach --> ApplyFilters["FilterEnsemble.apply"]
        ApplyFilters --> FilteredResps["filtered_resps dict"]
    end
    
    subgraph "Phase7"
        FilteredResps --> ProcessResults["task.process_results"]
    end
```

Sources: [lm_eval/api/instance.py:1-38](), [lm_eval/api/filter.py:34-56]()

---

### Phase 1: Instance Creation
Instances are created during `task.build_all_requests()` from dataset examples combined with few-shot context templates.

Sources: [lm_eval/api/task.py:266-378]()

### Phase 2: Grouping by Request Type
After all tasks have built their instances, they are grouped by `request_type` to allow the evaluator to execute all requests of the same type together, enabling efficient batching across multiple tasks.

Sources: [lm_eval/api/instance.py:5-7]()

### Phase 3: Request Cloning and Padding
Before execution, requests are cloned based on their `repeats` value (for non-greedy generation/majority voting) and padded for distributed execution (FSDP/DDP) so all ranks process equal batch sizes.

Sources: [lm_eval/api/instance.py:19]()

### Phase 4: Model Execution
Cloned requests are passed to the appropriate model method (`loglikelihood`, `generate_until`, etc.) via dynamic dispatch on the `LM` interface.

Sources: [lm_eval/api/instance.py:11-12]()

### Phase 5: Response Attachment
Raw model responses are returned and appended to the `resps` list of each corresponding `Instance`.

Sources: [lm_eval/api/instance.py:19]()

### Phase 6: Filtering
`FilterEnsemble` pipeline steps are applied to the raw responses, storing results in `filtered_resps` keyed by the filter name.

Sources: [lm_eval/api/filter.py:34-56]()

### Phase 7: Metrics Computation
Filtered responses and original documents are grouped by `doc_id` and passed to `task.process_results()` to compute per-document metrics.

Sources: [lm_eval/api/instance.py:13-24]()

---

## Key Code Integration Points

| Entity | File Path | Role |
|--------|-----------|------|
| `Instance` | [lm_eval/api/instance.py:10-38]() | Data class representing a single request |
| `FilterEnsemble` | [lm_eval/api/filter.py:34-56]() | Orchestrates response post-processing pipelines |
| `OutputType` | [lm_eval/api/instance.py:5-7]() | Literal type defining valid request methods |

Sources: [lm_eval/api/instance.py:1-38](), [lm_eval/api/filter.py:34-56]()

---

# Page: Task System and TaskManager

# Task system and TaskManager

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
- [tests/test_task_manager.py](tests/test_task_manager.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document describes the task discovery, loading, and management system in `lm-evaluation-harness`. The `TaskManager` class (defined via `lm_eval/tasks/manager.py`) serves as the central orchestrator for indexing benchmark tasks and instantiating them for evaluation through `lm_eval/evaluator.py` and `lm_eval/tasks/__init__.py` [lm_eval/evaluator.py:78-86]().

## Core Responsibilities

The `TaskManager` manages:
- **Discovery**: Scanning directories for `.yaml` task configuration files.
- **Indexing**: Building an internal task index mapping task names to metadata `Entry` objects.
- **Classification**: Identifying tasks as regular tasks (`Kind.TASK`), Python-backed tasks (`Kind.PY_TASK`), task groups (`Kind.GROUP`), or tags (`Kind.TAG`).
- **Loading**: Instantiating `ConfigurableTask` or custom `Task` instances on demand [lm_eval/api/task.py:64-167]().
- **Pattern Matching**: Supporting glob patterns via `utils.pattern_match()` for flexible task selection [lm_eval/utils.py]().

Sources: [lm_eval/evaluator.py:78-86](), [lm_eval/api/task.py:64-167]()

## Task Types: ConfigurableTask vs Custom Tasks

The system supports three primary task implementations:

| Task Type | Definition & Role | Code Entity / Implementation |
|-----------|------------------|------------------------------|
| **ConfigurableTask** | YAML-defined tasks utilizing template rendering (`doc_to_text`, `doc_to_target`, `doc_to_choice`) | Instantiated directly from YAML configuration dictionaries [lm_eval/api/task.py:64-167]() |
| **Python Task** | Custom Python classes subclassing `Task` with a minimal YAML wrapper specifying the class | Custom Python class referenced via config `class` key |
| **Task Groups** | Collections of related subtasks or benchmarks defined via YAML `task` lists | `ConfigurableGroup` or group dictionaries handled in `lm_eval/tasks/__init__.py` [lm_eval/tasks/__init__.py:63-96]() |

Sources: [lm_eval/api/task.py:64-167](), [lm_eval/tasks/__init__.py:63-96]()

## TaskManager Architecture and Initialization

The `TaskManager` initializes by scanning default task paths and any user-provided `--include_path` directories, populating the internal index used by `get_task_dict()` [lm_eval/tasks/__init__.py:137-177]().

```mermaid
graph TB
    subgraph "Natural Language & Entrypoint"
        CLI["lm-eval run --tasks hellaswag"] --> SIMPLE_EVAL["simple_evaluate() [lm_eval/evaluator.py:55-87]()"]
    end

    subgraph "Code Entity Space: Task Initialization & Discovery"
        SIMPLE_EVAL --> TM_INIT["TaskManager() [lm_eval/tasks/__init__.py:159-160]()"]
        TM_INIT --> SCAN["initialize_tasks()"]
        SCAN --> WALK["os.walk() scanning task directories"]
        WALK --> YAML_LOAD["load_yaml() [lm_eval/utils.py:20]()"]
        YAML_LOAD --> CLASSIFY["_config_is_task() / _config_is_python_task()"]
        CLASSIFY --> INDEX["_task_index (TaskIndex mapping)"]
    end

    subgraph "Task Loading Phase"
        SIMPLE_EVAL --> GET_DICT["get_task_dict() [lm_eval/tasks/__init__.py:137-177]()"]
        GET_DICT --> LOAD_GROUP["TaskManager.load_task_or_group()"]
        INDEX --> LOAD_GROUP
        LOAD_GROUP --> INSTANTIATE["ConfigurableTask(config) or Task(config) [lm_eval/api/task.py:118]()"]
    end
```

Sources: [lm_eval/evaluator.py:55-87](), [lm_eval/tasks/__init__.py:137-177](), [lm_eval/api/task.py:118](), [lm_eval/utils.py:20]()

## Task Index Structure and Classification

The index maps task names to metadata entries. Tasks are categorized via configuration parsing helpers:

```mermaid
graph TD
    subgraph "Code Entity Space: Classification Logic"
        CFG["Raw YAML Config Dict"] --> CHECK_KEYS{"Check Keys"}
        CHECK_KEYS -->|"Has 'class' key"| PY_TASK["Kind.PY_TASK (Custom Python Task)"]
        CHECK_KEYS -->|"Has 'task' as list"| GROUP["Kind.GROUP (Task Group)"]
        CHECK_KEYS -->|"Has 'task' as str"| REGULAR["Kind.TASK (ConfigurableTask)"]
    end

    subgraph "Index Storage"
        PY_TASK --> ENTRY["TaskIndex Entry [lm_eval/tasks/__init__.py:100-104]()"]
        GROUP --> ENTRY
        REGULAR --> ENTRY
    end
```

Sources: [lm_eval/tasks/__init__.py:100-104]()

## Task Loading Pipeline

When tasks are requested, `get_task_dict()` resolves strings, dictionaries, or pre-built `Task` objects into an execution-ready dictionary [lm_eval/tasks/__init__.py:137-177](). Duplicate leaf tasks across disjoint groups are intercepted by `_check_duplicates()` [lm_eval/tasks/__init__.py:63-96]().

Sources: [lm_eval/tasks/__init__.py:63-177]()

## Integration with Evaluation System

The loaded task dictionary is passed to the core evaluation pipeline in `simple_evaluate()`, where instances are built and evaluated against model backends [lm_eval/evaluator.py:55-87]().

Sources: [lm_eval/evaluator.py:55-87]()

---

# Page: Model Interface

# Model Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/api/model.py](lm_eval/api/model.py)
- [lm_eval/models/hf_audiolm.py](lm_eval/models/hf_audiolm.py)
- [lm_eval/models/hf_vlms.py](lm_eval/models/hf_vlms.py)
- [lm_eval/models/huggingface.py](lm_eval/models/huggingface.py)
- [lm_eval/models/mamba_lm.py](lm_eval/models/mamba_lm.py)
- [lm_eval/models/mistral3.py](lm_eval/models/mistral3.py)
- [lm_eval/models/nemo_lm.py](lm_eval/models/nemo_lm.py)
- [lm_eval/models/neuron_optimum.py](lm_eval/models/neuron_optimum.py)
- [lm_eval/models/optimum_ipex.py](lm_eval/models/optimum_ipex.py)
- [lm_eval/models/optimum_lm.py](lm_eval/models/optimum_lm.py)
- [lm_eval/models/utils.py](lm_eval/models/utils.py)
- [lm_eval/models/utils_hf.py](lm_eval/models/utils_hf.py)
- [lm_eval/models/vllm_causallms.py](lm_eval/models/vllm_causallms.py)
- [lm_eval/models/vllm_vlms.py](lm_eval/models/vllm_vlms.py)
- [lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py](lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py)
- [scripts/model_comparator.py](scripts/model_comparator.py)
- [tests/models/test_bos_handling.py](tests/models/test_bos_handling.py)
- [tests/models/test_max_length.py](tests/models/test_max_length.py)
- [tests/models/test_openvino.py](tests/models/test_openvino.py)
- [tests/models/test_vllm_context_length.py](tests/models/test_vllm_context_length.py)

</details>



## Purpose and Scope
This page details the abstract `LM` base class and `TemplateLM` mixin that define the unified contract implemented by all model backends in `lm-evaluation-harness`. It covers the core evaluation methods (`loglikelihood`, `loglikelihood_rolling`, and `generate_until`), model instantiation patterns, registration mechanisms, and specialized backend features such as multimodal ingestion and thinking-mode processing.

Sources: [lm_eval/api/model.py:25-197](), [lm_eval/models/huggingface.py:61-116]()

## Architecture and Class Hierarchy
The evaluation harness decouples task logic from model execution by requiring all backends to inherit from the abstract base class `LM` defined in [lm_eval/api/model.py:25-197](). Most local execution frameworks further inherit from `TemplateLM`, which supplies tokenization helpers and batching utilities.

Title: Model Class Hierarchy
```mermaid
classDiagram
    class LM {
        <<abstract>>
        +int _rank
        +int _world_size
        +CacheHook cache_hook
        +loglikelihood(requests)* list~tuple~
        +loglikelihood_rolling(requests)* list~float~
        +generate_until(requests)* list~str~
        +apply_chat_template(chat_history) str
        +create_from_arg_string(arg_string)$ LM
        +create_from_arg_obj(arg_dict)$ LM
    }
    
    class TemplateLM {
        +tok_encode(string)
        +tok_decode(tokens)
    }
    
    class HFLM {
        +PreTrainedModel _model
        +PreTrainedTokenizer tokenizer
    }
    
    class VLLM {
        +LLM model
        +PreTrainedTokenizerBase tokenizer
    }
    
    class HFMultimodalLM {
        +ProcessorMixin processor
        +int image_token_id
    }
    
    class VLLM_VLM {
        +bool interleave
    }

    class OptimumLM {
        +str openvino_device
    }

    class MambaLMWrapper {
        +bool is_hf
    }

    class NEURON_HF {
        +NeuronModelForCausalLM model
    }

    class NeMoLM {
        +str path
    }
    
    LM <|-- TemplateLM
    LM <|-- NeMoLM
    TemplateLM <|-- HFLM
    TemplateLM <|-- VLLM
    TemplateLM <|-- NEURON_HF
    HFLM <|-- HFMultimodalLM
    HFLM <|-- OptimumLM
    HFLM <|-- MambaLMWrapper
    VLLM <|-- VLLM_VLM
```

The inheritance structure establishes that:
- `LM` defines the minimal abstract contract (`loglikelihood`, `loglikelihood_rolling`, `generate_until`) [lm_eval/api/model.py:39-111]().
- `TemplateLM` introduces tokenization and decoding interfaces utilized by `HFLM`, `VLLM`, `OptimumLM`, `MambaLMWrapper`, and `NEURON_HF` [lm_eval/models/huggingface.py:62](), [lm_eval/models/vllm_causallms.py:59](), [lm_eval/models/optimum_lm.py:14](), [lm_eval/models/mamba_lm.py:10](), [lm_eval/models/neuron_optimum.py:126]().
- Specialized backends like `HFMultimodalLM` and `VLLM_VLM` extend text models with multimodal processor integrations [lm_eval/models/hf_vlms.py:30](), [lm_eval/models/vllm_vlms.py:33]().
- `NeMoLM` bypasses `TemplateLM` to interface directly with NeMo-Megatron training and inference stacks [lm_eval/models/nemo_lm.py:168]().

Sources: [lm_eval/api/model.py:25-197](), [lm_eval/models/huggingface.py:61-116](), [lm_eval/models/vllm_causallms.py:58-92](), [lm_eval/models/hf_vlms.py:29-54](), [lm_eval/models/vllm_vlms.py:32-48](), [lm_eval/models/optimum_lm.py:13-29](), [lm_eval/models/mamba_lm.py:9-17](), [lm_eval/models/neuron_optimum.py:125-148](), [lm_eval/models/nemo_lm.py:167-193]()

## Core Abstract Methods
All subclasses of `LM` must implement three fundamental evaluation methods.

| Method Name | Request Argument Type (`Instance.args`) | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `loglikelihood` | `Tuple[str, str]` (`context`, `continuation`) | `list[tuple[float, bool]]` | Scores continuation log-probabilities given a context [lm_eval/api/model.py:40-55]() |
| `loglikelihood_rolling` | `Tuple[str]` (`string`,) | `list[float]` | Computes un-truncated sequence log-probabilities for perplexity [lm_eval/api/model.py:58-96]() |
| `generate_until` | `Tuple[str, dict]` (`context`, `gen_kwargs`) | `list[str]` | Generates open-ended text until stop criteria are met [lm_eval/api/model.py:99-111]() |

Sources: [lm_eval/api/model.py:39-111]()

## Request Flow and Execution

### Loglikelihood Request Flow
The `loglikelihood` method evaluates conditional string pairs. It bridges natural language prompt/continuation strings to tokenized tensor operations.

Title: Loglikelihood Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A1["ContextStr: \"The capital of France is\""]
        A2["ContinuationStr: \" Paris\""]
    end

    subgraph "CodeEntitySpace"
        B1["TemplateLM.tok_encode()"]
        B2["HFLM._model_call() / VLLM.loglikelihood()"]
        B3["F.log_softmax()"]
        B4["torch.argmax()"]
    end

    subgraph "ExecutionOutput"
        C1["LogProbability: float"]
        C2["IsGreedy: bool"]
    end

    A1 --> B1
    A2 --> B1
    B1 --> B2
    B2 --> B3
    B2 --> B4
    B3 --> C1
    B4 --> C2
```

Implementation considerations:
- Word-boundary spacing is the responsibility of the continuation (e.g., `context="hello"`, `continuation=" world"`) [lm_eval/api/model.py:48-49]().
- Backends optimize scoring by grouping requests with identical contexts when `logits_cache=True` [lm_eval/models/huggingface.py:84]().

Sources: [lm_eval/api/model.py:40-55](), [lm_eval/models/huggingface.py:84]()

### Loglikelihood Rolling Request Flow
Used primarily for perplexity calculations, `loglikelihood_rolling` processes full document strings without length truncation by applying rolling sliding windows [lm_eval/api/model.py:58-96]().

Title: loglikelihood_rolling Sliding Window Execution
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        S1["DocumentString: str"]
    end

    subgraph "CodeEntitySpace"
        W1["get_rolling_token_windows()<br/>lm_eval/utils.py"]
        C1["ChunkedInputTokenBatches"]
        M1["Model Forward Pass"]
    end

    subgraph "ExecutionOutput"
        O1["SummedLoglikelihoods: list[float]"]
    end

    S1 --> W1
    W1 --> C1
    C1 --> M1
    M1 --> O1
```

Sources: [lm_eval/api/model.py:58-96](), [lm_eval/utils.py:32-34]()

### Generate Until Request Flow
The `generate_until` method handles open-ended generation tasks like question answering or summarization.

Title: Generate Until Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        G1["PromptContext: str"]
        G2["GenerationKwargs: dict<br/>until: [\"\\n\"], max_gen_toks: 128"]
    end

    subgraph "CodeEntitySpace"
        N1["normalize_gen_kwargs()<br/>lm_eval/models/utils.py"]
        M2["HFLM._model_generate() / VLLM.generate()"]
        S2["stop_sequences_criteria()<br/>lm_eval/models/utils_hf.py"]
    end

    subgraph "ExecutionOutput"
        T1["GeneratedContinuation: str"]
    end

    G1 --> N1
    G2 --> N1
    N1 --> M2
    M2 --> S2
    S2 --> T1
```

Sources: [lm_eval/api/model.py:99-111](), [lm_eval/models/utils.py:38-44](), [lm_eval/models/utils_hf.py:47]()

## Model Registration and Construction
Backends register with the global registry using the `@register_model` decorator [lm_eval/api/registry.py:30](). Users can initialize models via string arguments or dictionaries:
- `create_from_arg_string(arg_string)`: Parses expressions such as `pretrained=gpt2,dtype=float16` [lm_eval/api/model.py:130-146]().
- `create_from_arg_obj(arg_dict)`: Accepts configuration dictionaries programmatically [lm_eval/api/model.py:148-169]().

Sources: [lm_eval/api/registry.py:30](), [lm_eval/api/model.py:130-169]()

## Advanced Backend Features
- **Chat Templating**: `apply_chat_template` maps conversation message histories to prompt strings using backend tokenizers or processor templates [lm_eval/api/model.py:113-128]().
- **Thinking Mode**: Attributes like `enable_thinking` and `think_end_token` parse internal reasoning traces from reasoning-oriented models before metric scoring [lm_eval/models/huggingface.py:112-113]().
- **Multimodal Ingestion**: Classes like `HFMultimodalLM` and `VLLM_VLM` process image tensors and text prompts via `AutoProcessor` [lm_eval/models/hf_vlms.py:29-157](), [lm_eval/models/vllm_vlms.py:32-100]().

Sources: [lm_eval/api/model.py:113-128](), [lm_eval/models/huggingface.py:112-113](), [lm_eval/models/hf_vlms.py:29-157](), [lm_eval/models/vllm_vlms.py:32-100]()

---

# Page: Registry System

# Registry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/README.md](docs/README.md)
- [docs/interface.md](docs/interface.md)
- [docs/model_guide.md](docs/model_guide.md)
- [docs/new_task_guide.md](docs/new_task_guide.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/task_guide.md](docs/task_guide.md)
- [examples/visualize-zeno.ipynb](examples/visualize-zeno.ipynb)
- [lm_eval/__main__.py](lm_eval/__main__.py)
- [lm_eval/_cli/run.py](lm_eval/_cli/run.py)
- [lm_eval/_cli/utils.py](lm_eval/_cli/utils.py)
- [lm_eval/api/__init__.py](lm_eval/api/__init__.py)
- [lm_eval/api/metrics.py](lm_eval/api/metrics.py)
- [lm_eval/api/registry.py](lm_eval/api/registry.py)
- [lm_eval/api/task.py](lm_eval/api/task.py)
- [lm_eval/config/__init__.py](lm_eval/config/__init__.py)
- [lm_eval/config/evaluate_config.py](lm_eval/config/evaluate_config.py)
- [lm_eval/evaluator.py](lm_eval/evaluator.py)
- [lm_eval/evaluator_utils.py](lm_eval/evaluator_utils.py)
- [lm_eval/loggers/__init__.py](lm_eval/loggers/__init__.py)
- [lm_eval/loggers/evaluation_tracker.py](lm_eval/loggers/evaluation_tracker.py)
- [lm_eval/loggers/trackio_logger.py](lm_eval/loggers/trackio_logger.py)
- [lm_eval/loggers/wandb_logger.py](lm_eval/loggers/wandb_logger.py)
- [lm_eval/tasks/__init__.py](lm_eval/tasks/__init__.py)
- [lm_eval/utils.py](lm_eval/utils.py)
- [scripts/zeno_visualize.py](scripts/zeno_visualize.py)
- [tests/scripts/test_zeno_visualize.py](tests/scripts/test_zeno_visualize.py)
- [tests/test_cli_subcommands.py](tests/test_cli_subcommands.py)
- [tests/test_cli_utils.py](tests/test_cli_utils.py)
- [tests/test_evaluator_utils.py](tests/test_evaluator_utils.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_plugins.py](tests/test_plugins.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



The Registry System implements a plugin architecture that enables extensibility throughout the evaluation harness. The core `Registry[T]` class provides a thread-safe, lazy-loading dictionary for models, metrics, aggregations, and filters. This design allows the system to scale to hundreds of standard benchmarks and 25+ model backends without loading all implementations at startup.

**Task Discovery:** Tasks use a separate discovery mechanism via `TaskManager` (see [Task System and TaskManager](#2.3)), which indexes YAML configurations and Python classes rather than using the `Registry` class.

**Model Interface:** For the abstract `LM` interface that registered models must implement, see [Model Interface](#2.4).

---

## Overview

The `Registry[T]` class serves as the foundation for the plugin architecture. Six primary registry instances manage different component types:

| Registry | Stores | Examples |
|----------|--------|----------|
| `model_registry` | Model backend classes | `HFLM`, `VLLM`, `OpenAIChatCompletion` |
| `filter_registry` | Response filter classes | `RegexFilter`, `TakeFirstFilter`, `LowercaseFilter` |
| `metric_registry` | Metric computation functions | `acc_fn`, `bleu_fn`, `exact_match_fn` |
| `aggregation_registry` | Aggregation functions | `mean`, `median`, `perplexity` |
| `metric_agg_registry` | Default metric-to-aggregation mapping | `acc` -> `mean` |
| `higher_is_better_registry` | Metric optimization direction | `acc` -> `True` |

**Key Features:**

- **Lazy Loading**: String paths (e.g., `"lm_eval.models.huggingface:HFLM"`) defer imports until first access [lm_eval/api/registry.py:101-122]().
- **Thread Safety**: `threading.RLock` protects all mutations during distributed evaluation [lm_eval/api/registry.py:179]().
- **Type Validation**: Optional `base_cls` parameter ensures type safety at registration time [lm_eval/api/registry.py:236-242]().
- **Auto-Discovery**: Helper functions like `get_model()` trigger imports when registries are empty [lm_eval/api/registry.py:491-513]().
- **Collision Detection**: Prevents accidental overwrites while allowing placeholder → concrete upgrades [lm_eval/api/registry.py:217-230]().

Sources: [lm_eval/api/registry.py:1-90](), [lm_eval/api/registry.py:156-179](), [lm_eval/api/registry.py:418-423]()

---

## Core Registry Class

The `Registry[T]` class is a generic, thread-safe mapping from string aliases to objects or lazy placeholders. It uses Python's `threading.RLock` for concurrency control and stores both concrete objects and string import paths (`Placeholder` types) in a single dictionary.

### Class Structure

Diagram: "Registry Class Architecture"
```mermaid
classDiagram
    class Registry~T~ {
        -str _name
        -Optional~type[T]~ _base_cls
        -dict[str, T|Placeholder] _objs
        -threading.RLock _lock
        +register(*aliases, target) Callable[[T], T]
        +get(alias, default) T
        +freeze() None
        +keys() KeysView[str]
        +origin(alias) str
        -_materialise(ph: Placeholder) T
    }
    
    class Placeholder {
        <<union>>
        str
        EntryPoint
    }
    
    class LRUCache {
        <<function>>
        _materialise_placeholder(ph)
    }
    
    Registry --* "_objs" Placeholder : stores
    Registry --* "_objs" T : stores
    Registry ..> LRUCache : uses
    LRUCache ..> Placeholder : materializes
```

**Class Implementation Details:**

| Component | Type | Purpose | Location |
|-----------|------|---------|----------|
| `_name` | `str` | Human-readable name for error messages | [lm_eval/api/registry.py:176]() |
| `_base_cls` | `type[T] \| None` | Optional base class for type validation | [lm_eval/api/registry.py:177]() |
| `_objs` | `dict[str, T \| Placeholder]` | Maps aliases to objects or lazy import paths | [lm_eval/api/registry.py:178]() |
| `_lock` | `threading.RLock` | Reentrant lock for thread-safe operations | [lm_eval/api/registry.py:179]() |

**Module-Level Utilities:**

| Function | Purpose | Location |
|----------|---------|----------|
| `_materialise_placeholder()` | LRU-cached import loader (maxsize=16) | [lm_eval/api/registry.py:100-122]() |
| `_suggest_similar()` | Finds similar aliases for error messages | [lm_eval/api/registry.py:125-139]() |
| `_build_key_error_msg()` | Constructs helpful KeyError messages | [lm_eval/api/registry.py:142-153]() |

Sources: [lm_eval/api/registry.py:156-179](), [lm_eval/api/registry.py:100-153]()

---

## Registry Instances

The system maintains separate registry instances for each component type, all initialized at module load time.

Diagram: "Global Registry Instances and Mapping"
```mermaid
graph TB
    subgraph "Global Registry Instances"
        model_registry["model_registry<br/>Registry[type[LM]]"]
        filter_registry["filter_registry<br/>Registry[type[Filter]]"]
        metric_registry["metric_registry<br/>Registry[Callable]"]
        agg_registry["aggregation_registry<br/>Registry[Callable]"]
        metric_agg_registry["metric_agg_registry<br/>Registry[Callable]"]
        higher_is_better_registry["higher_is_better_registry<br/>Registry[bool]"]
    end
    
    subgraph "Helper Functions"
        get_model["get_model(name)"]
        get_filter["get_filter(name)"]
        get_metric["get_metric(name)"]
        get_aggregation["get_aggregation(name)"]
        get_metric_aggregation["get_metric_aggregation(name)"]
        is_higher_better["is_higher_better(name)"]
    end
    
    model_registry --> get_model
    filter_registry --> get_filter
    metric_registry --> get_metric
    agg_registry --> get_aggregation
    metric_agg_registry --> get_metric_aggregation
    higher_is_better_registry --> is_higher_better
```

### Registry Instance Definitions

| Registry Variable | Type Signature | Purpose | Location |
|------------------|----------------|---------|----------|
| `model_registry` | `Registry[type[LM]]` | Model backend classes inheriting from `LM` | [lm_eval/api/registry.py:418]() |
| `filter_registry` | `Registry[type[Filter]]` | Response filter classes inheriting from `Filter` | [lm_eval/api/registry.py:419]() |
| `aggregation_registry` | `Registry[Callable]` | Aggregation functions like `mean`, `median`, `perplexity` | [lm_eval/api/registry.py:420]() |
| `metric_registry` | `Registry[Callable]` | Metric computation functions (signature: `(items) -> result`) | [lm_eval/api/registry.py:421]() |
| `metric_agg_registry` | `Registry[Callable]` | Maps metric names to their default aggregation functions | [lm_eval/api/registry.py:422]() |
| `higher_is_better_registry` | `Registry[bool]` | Direction indicator (`True`/`False`) for each metric | [lm_eval/api/registry.py:423]() |

**Additional Registries:**

- `DEFAULT_METRIC_REGISTRY`: Maps output types to default metric lists [lm_eval/api/registry.py:424-430]().
  - Example: `"loglikelihood" → ["perplexity", "acc"]`

**Backward Compatibility Aliases:**

The module exports uppercase aliases for legacy code:
- `MODEL_REGISTRY = model_registry` [lm_eval/api/registry.py:444]()
- `FILTER_REGISTRY = filter_registry` [lm_eval/api/registry.py:447]()
- `METRIC_REGISTRY = metric_registry` [lm_eval/api/registry.py:450]()
- `AGGREGATION_REGISTRY = aggregation_registry` [lm_eval/api/registry.py:456]()

Sources: [lm_eval/api/registry.py:414-458]()

---

## Registration Patterns

Components can be registered using decorators or direct function calls, with support for both immediate and lazy loading.

### Decorator Registration

The most common registration pattern uses decorators at class/function definition time:

Diagram: "Decorator Registration Flow"
```mermaid
sequenceDiagram
    participant Code as "User Code"
    participant Dec as "@register_model('dummy')"
    participant Reg as "model_registry"
    participant Lock as "_lock (RLock)"
    participant Dict as "_objs dict"
    
    Code->>Dec: Define class DummyLM(LM)
    Dec->>Dec: Extract target from decorator call
    Dec->>Reg: register("dummy")(DummyLM)
    Reg->>Lock: Acquire lock
    Lock-->>Reg: Lock acquired
    Reg->>Reg: Check collision: "dummy" in _objs?
    Reg->>Reg: Validate issubclass(DummyLM, LM)
    Reg->>Dict: Store: _objs["dummy"] = DummyLM
    Reg->>Lock: Release lock
    Reg-->>Dec: Return DummyLM unchanged
    Dec-->>Code: Class definition complete
```

**Example: Model Registration**

File: [lm_eval/models/__init__.py:29]() (reference to dummy)
```python
@register_model("dummy")
class DummyLM(LM):
    def __init__(self, *args, write_out: bool = False, **kwargs) -> None:
        super().__init__()
        self.write_out = write_out
```

**Multiple Aliases:**

A single component can be registered under multiple names:
```python
@register_model("hf", "huggingface", "hf-auto")
class HFLM(TemplateLM):
    ...
```

Location: [lm_eval/models/__init__.py:32-37]()

Sources: [lm_eval/api/registry.py:183-257](), [lm_eval/models/__init__.py:25-61]()

### Direct Registration with Lazy Loading

Components can be registered as string placeholders without importing them:

**Lazy Registration Example:**

File: [lm_eval/models/__init__.py:25-62]()
```python
MODEL_MAPPING = {
    "hf": "lm_eval.models.huggingface:HFLM",
    "vllm": "lm_eval.models.vllm_causallms:VLLM",
    "openai-chat-completions": "lm_eval.models.openai_completions:OpenAIChatCompletion",
    # ... 25+ model types
}

def _register_all_models():
    from lm_eval.api.registry import model_registry
    for name, path in MODEL_MAPPING.items():
        if name not in model_registry:
            model_registry.register(name, target=path)  # Lazy placeholder
```

**Lazy Loading Behavior:**

1. Registration stores string `"lm_eval.models.huggingface:HFLM"` in `_objs["hf"]` [lm_eval/api/registry.py:214-257]().
2. First call to `get_model("hf")` triggers import via `_materialise_placeholder()` [lm_eval/api/registry.py:100-122]().
3. Cached result replaces placeholder in `_objs` for future lookups [lm_eval/api/registry.py:322-323]().

**Benefits:**
- Startup time: CLI loads quickly without importing 25+ model backends [lm_eval/models/__init__.py:3]().
- Optional dependencies: Backend only imported if user selects it [pyproject.toml:52-70]().
- Circular import prevention: Registries populated before modules finish loading.

Sources: [lm_eval/api/registry.py:183-258](), [lm_eval/models/__init__.py:25-77]()

### Metric and Aggregation Registration

Metrics and aggregations are defined in `lm_eval/api/metrics.py` using dedicated decorators.

Diagram: "Metric Registration Flow"
```mermaid
graph TB
    decorator["@register_metric(...)"]
    
    func["def acc_fn(items):<br/>    return items"]
    
    decorator --> mr["metric_registry<br/>['acc'] = acc_fn"]
    decorator --> mar["metric_agg_registry<br/>['acc'] = mean"]
    decorator --> hibr["higher_is_better_registry<br/>['acc'] = True"]
    decorator --> dmr["DEFAULT_METRIC_REGISTRY<br/>['loglikelihood'].append('acc')"]
    
    func --> decorator
```

**Example: Accuracy Metric**

File: [lm_eval/api/metrics.py:152-160]()
```python
@register_metric(
    metric="acc",
    higher_is_better=True,
    output_type=["loglikelihood", "multiple_choice"],
    aggregation="mean",
)
def acc_fn(items):  # This is a passthrough function
    return items
```

**Aggregation Example:**

File: [lm_eval/api/metrics.py:34-36]()
```python
@register_aggregation("mean")
def mean(arr):
    return sum(arr) / len(arr)
```

Sources: [lm_eval/api/metrics.py:21-191](), [lm_eval/api/registry.py:575-608]()

---

## Lookup and Materialization

The registry implements lazy loading through a two-phase lookup process: retrieval and materialization.

### Lookup Flow

Diagram: "Registry Get Materialization Sequence"
```mermaid
sequenceDiagram
    participant User as "get_model('hf')"
    participant Helper as "get_model() helper"
    participant Reg as "model_registry"
    participant Lock as "_lock"
    participant Cache as "_materialise_placeholder<br/>(@lru_cache)"
    participant Import as "importlib.import_module"
    participant Dict as "_objs dict"
    
    User->>Helper: Call get_model("hf")
    Helper->>Helper: Auto-import lm_eval.models<br/>if len(registry) == 0
    Helper->>Reg: registry.get("hf")
    Reg->>Dict: Lookup _objs["hf"]
    
    alt Case 1: Already Materialized
        Dict-->>Reg: Return HFLM class
        Reg-->>Helper: HFLM
        Helper-->>User: HFLM
    else Case 2: Placeholder String
        Dict-->>Reg: "lm_eval.models.huggingface:HFLM"
        Reg->>Lock: Acquire lock
        Lock-->>Reg: Locked
        Reg->>Dict: Double-check _objs["hf"]
        Note over Reg,Dict: Prevent race condition
        Dict-->>Reg: Still a string placeholder
        Reg->>Cache: _materialise_placeholder(ph)
        Cache->>Import: import_module("lm_eval.models.huggingface")
        Import-->>Cache: module object
        Cache->>Cache: getattr(module, "HFLM")
        Cache-->>Reg: HFLM class
        Reg->>Reg: Validate issubclass(HFLM, LM)
        Reg->>Dict: _objs["hf"] = HFLM
        Reg->>Lock: Release lock
        Reg-->>Helper: HFLM
        Helper-->>User: HFLM
    end
```

**Thread Safety Implementation:**

1. **Double-Check Lock Pattern**: [lm_eval/api/registry.py:305-311]()
   - Check if placeholder without lock (fast path).
   - Acquire lock, re-check (prevents race condition).
   - Materialize and cache result.

2. **LRU Cache**: [lm_eval/api/registry.py:100-122]()
   - Module-level `@lru_cache(maxsize=16)` on `_materialise_placeholder()`.
   - Avoids re-importing same module/class pairs.

3. **Type Validation After Load**: [lm_eval/api/registry.py:314-320]()
   - Validates `issubclass(concrete, base_cls)` after materialization.

Sources: [lm_eval/api/registry.py:272-327](), [lm_eval/api/registry.py:100-122](), [lm_eval/api/registry.py:491-513]()

### Auto-Import Lazy Initialization

Helper functions trigger module imports when registries are empty, populating lazy placeholders:

**get_model() Implementation:**

File: [lm_eval/api/registry.py:491-513]()
```python
def get_model(model_name: str) -> type[LM]:
    """Retrieve a model class by name, auto-importing if needed."""
    if len(model_registry) == 0:
        import lm_eval.models  # Triggers _register_all_models()
    
    try:
        return model_registry.get(model_name)
    except KeyError as e:
        # Construct error message with suggestions
        raise ValueError(
            _build_key_error_msg("model", model_name, model_registry.keys())
        ) from e
```

Sources: [lm_eval/api/registry.py:491-660](), [lm_eval/models/__init__.py:64-76]()

---

## Integration with Evaluation Pipeline

The registry system integrates with the main evaluation flow to enable dynamic component loading.

### Component Resolution in simple_evaluate

Diagram: "Evaluation Pipeline Component Resolution"
```mermaid
graph TB
    se["simple_evaluate(model, tasks, ...)"]
    
    subgraph "Model Resolution"
        check{"isinstance(model, str)?"}
        get_m["get_model(model)"]
        reg_m["model_registry.get(model)"]
    end
    
    subgraph "Task Resolution"
        tm["TaskManager.load_task_or_group(tasks)"]
        ct["Task Initialization"]
        
        subgraph "Metric Registry Queries"
            loop["For each metric in metric_list"]
            get_met["get_metric(metric_name)"]
            get_agg["get_metric_aggregation(metric_name)"]
            get_hib["is_higher_better(metric_name)"]
            
            loop --> get_met
            loop --> get_agg
            loop --> get_hib
        end
    end
    
    se --> check
    check -->|"Yes (string)"| get_m
    check -->|"No (LM object)"| tm
    get_m --> reg_m
    
    tm --> ct
    ct --> loop
    
    get_met --> metric_registry["metric_registry"]
    get_agg --> metric_agg_registry["metric_agg_registry"]
    get_hib --> higher_is_better_registry["higher_is_better_registry"]
```

**Code Locations:**

| Component | File | Lines |
|-----------|------|-------|
| `simple_evaluate()` model loading | [lm_eval/evaluator.py:229-267]() | Model instantiation logic |
| `Task` metric setup | [lm_eval/api/task.py:25-33]() | Imports from registry |

Sources: [lm_eval/evaluator.py:229-267](), [lm_eval/api/task.py:25-33](), [lm_eval/api/registry.py:491-660]()

---

## Advanced Features

### Freezing Registries

Registries can be frozen to prevent accidental modifications after initialization:

**freeze_all() Implementation:**

File: [lm_eval/api/registry.py:426-441]()
```python
def freeze_all() -> None:
    """Freeze all global registries to prevent further modifications."""
    for r in (
        model_registry,
        filter_registry,
        aggregation_registry,
        metric_registry,
        metric_agg_registry,
        higher_is_better_registry,
    ):
        r.freeze()
```

Sources: [lm_eval/api/registry.py:391-399](), [lm_eval/api/registry.py:426-441]()

### Origin Tracking

`Registry.origin()` returns the source location where a component was defined:

File: [lm_eval/api/registry.py:372-389]()
```python
def origin(self, alias: str) -> str:
    """Return the file path and line number where a component was registered."""
    target = self._objs.get(alias)
    # ... logic to find source file and line using inspect ...
```

Sources: [lm_eval/api/registry.py:372-389]()

### Error Messages with Suggestions

Failed lookups generate helpful error messages with suggestions using prefix/substring matching [lm_eval/api/registry.py:125-139]().

**Example Output:**

```python
>>> model_registry.get("gpt3")
KeyError: Unknown model 'gpt3'. Did you mean: gpt2, gpt-j, gpt-neo?
Available: anthropic-chat, dummy, gguf, hf, hf-auto, ipex, mamba_ssm...
```

Sources: [lm_eval/api/registry.py:125-153](), [lm_eval/api/registry.py:296-303]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/README.md](docs/README.md)
- [docs/plugins.md](docs/plugins.md)
- [lm_eval/_cli/run.py](lm_eval/_cli/run.py)
- [lm_eval/_cli/utils.py](lm_eval/_cli/utils.py)
- [lm_eval/api/filter.py](lm_eval/api/filter.py)
- [lm_eval/api/instance.py](lm_eval/api/instance.py)
- [lm_eval/config/__init__.py](lm_eval/config/__init__.py)
- [lm_eval/config/evaluate_config.py](lm_eval/config/evaluate_config.py)
- [lm_eval/loggers/__init__.py](lm_eval/loggers/__init__.py)
- [lm_eval/loggers/trackio_logger.py](lm_eval/loggers/trackio_logger.py)
- [lm_eval/loggers/wandb_logger.py](lm_eval/loggers/wandb_logger.py)
- [lm_eval/tasks/super_glue/cb/t5_utils.py](lm_eval/tasks/super_glue/cb/t5_utils.py)
- [lm_eval/tasks/super_glue/multirc/t5_utils.py](lm_eval/tasks/super_glue/multirc/t5_utils.py)
- [lm_eval/tasks/super_glue/record/t5_utils.py](lm_eval/tasks/super_glue/record/t5_utils.py)
- [lm_eval/tasks/super_glue/wsc/t5_utils.py](lm_eval/tasks/super_glue/wsc/t5_utils.py)
- [tests/test_cli_subcommands.py](tests/test_cli_subcommands.py)
- [tests/test_cli_utils.py](tests/test_cli_utils.py)
- [tests/test_plugins.py](tests/test_plugins.py)

</details>



This document covers the core data structures used throughout the `lm-evaluation-harness` system for representing evaluation requests, task configurations, and managing the flow of data during evaluation. These structures serve as the foundation for the evaluation pipeline, enabling standardized communication between tasks, models, and the evaluation framework.

## Core Data Structures

The evaluation harness relies on several key data structures that represent different aspects of the evaluation process. These structures provide type safety and standardized interfaces across the entire system.

### Instance Data Structure

The `Instance` class is the fundamental unit of work in the evaluation system, representing a single evaluation request that will be sent to a language model. It is defined in `lm_eval/api/instance.py`.

```mermaid
classDiagram
    class Instance {
        +OutputType request_type
        +dict doc
        +tuple arguments
        +int idx
        +tuple metadata
        +list resps
        +dict filtered_resps
        +str task_name
        +int doc_id
        +int repeats
        +args() tuple
    }
    class OutputType {
        <<enumeration>>
        loglikelihood
        loglikelihood_rolling
        generate_until
        multiple_choice
    }
    Instance --> OutputType : request_type
```

**Instance Structure and Fields:**
- `request_type`: Specifies which model method to call (e.g., `loglikelihood`, `generate_until`) [lm_eval/api/instance.py:25-25]().
- `doc`: The original document/example from the dataset [lm_eval/api/instance.py:26-26]().
- `arguments`: Processed arguments ready for the model (e.g., context + target) [lm_eval/api/instance.py:27-27]().
- `idx`: Unique identifier for this instance within the task [lm_eval/api/instance.py:28-28]().
- `metadata`: Tuple containing `(task_name, doc_id, repeats)` [lm_eval/api/instance.py:29-29]().
- `resps`: Raw responses from the model, populated after execution [lm_eval/api/instance.py:30-30]().
- `filtered_resps`: Post-processed responses after applying filters [lm_eval/api/instance.py:31-31]().

Sources: [lm_eval/api/instance.py:10-38]()

### EvaluatorConfig and TaskConfig

Evaluation runs are governed by configuration objects. While `TaskConfig` manages individual task settings, the `EvaluatorConfig` coordinates the overall run.

**EvaluatorConfig (Global Run Config):**
The `EvaluatorConfig` class [lm_eval/config/evaluate_config.py:35-206]() encapsulates parameters for `simple_evaluate`. It supports a precedence logic: CLI arguments > YAML config > built-in defaults [lm_eval/config/evaluate_config.py:206-210](). Key fields include `model`, `model_args`, `tasks`, `num_fewshot`, and `batch_size`.

**TaskConfig (Individual Task Config):**
- **Task Identity**: `task`, `task_alias`, `tag` for identification [lm_eval/config/task.py:126-128]().
- **Dataset Configuration**: `dataset_path`, `dataset_name`, `dataset_kwargs` [lm_eval/config/task.py:129-131]().
- **Processing Functions**: `doc_to_text`, `doc_to_target`, `process_docs` [lm_eval/config/task.py:133-140]().
- **Metrics**: `metric_list` containing metric names and aggregation methods [lm_eval/config/task.py:142-142]().

Sources: [lm_eval/config/task.py:122-180](), [lm_eval/config/evaluate_config.py:35-206](), [lm_eval/evaluator.py:55-87]()

### Output Types

The `OutputType` defines the evaluation paradigms supported by the framework. All valid types are listed in `ALL_OUTPUT_TYPES` [lm_eval/api/task.py:51-56]().

```mermaid
graph LR
    A["OutputType"] --> B["loglikelihood"]
    A --> C["loglikelihood_rolling"]
    A --> D["generate_until"]
    A --> E["multiple_choice"]
    
    B --> B1["Conditional probability<br/>P(target|context)"]
    C --> C1["Rolling perplexity<br/>across document"]
    D --> D1["Text generation<br/>until stop condition"]
    E --> E1["Choice selection<br/>via loglikelihood"]
```

**Output Type Behaviors:**
- `loglikelihood`: Measures conditional probability of target given context [lm_eval/api/instance.py:5-7]().
- `loglikelihood_rolling`: Computes perplexity across rolling windows of a document [lm_eval/api/instance.py:5-7]().
- `generate_until`: Generates text until stop conditions are met [lm_eval/api/instance.py:5-7]().
- `multiple_choice`: Selects best choice by comparing loglikelihoods of candidates [lm_eval/api/task.py:51-56]().

Sources: [lm_eval/api/instance.py:5-7](), [lm_eval/api/task.py:51-56]()

## Data Flow Through Evaluation Pipeline

The evaluation pipeline transforms tasks into model requests, then processes responses into metrics.

```mermaid
flowchart TD
    TaskManager["TaskManager.load_task_or_group()"] --> TaskDict["TaskDict<br/>{task_name: Task}"]
    TaskDict --> BuildRequests["Task.build_all_requests()"]
    
    BuildRequests --> DocIterator["Task.test_docs() / validation_docs()"]
    DocIterator --> Doc["doc: dict"]
    
    Doc --> ConstructRequests["Task.construct_requests()"]
    ConstructRequests --> Instance["Instance<br/>request_type, doc, arguments"]
    
    Instance --> ModelExecution["LM.loglikelihood()<br/>LM.generate_until()"]
    ModelExecution --> Responses["responses: list"]
    
    Responses --> FilterPipeline["FilterEnsemble.apply()"]
    FilterPipeline --> FilteredResps["instance.filtered_resps"]
    
    FilteredResps --> ProcessResults["_process_results()"]
    ProcessResults --> ResultAcc["ResultAcc<br/>Aggregation logic"]
```

**Pipeline Stages:**
1. **Task Loading**: `TaskManager` discovers and instantiates `Task` objects via `load_task_or_group()` [lm_eval/tasks/manager.py:228-250]().
2. **Request Building**: Tasks iterate over documents and call `construct_requests()` to yield `Instance` objects [lm_eval/api/task.py:390-410]().
3. **Execution**: Grouped requests are sent to the `LM` backend methods (e.g., `loglikelihood`, `generate_until`) [lm_eval/evaluator.py:404-450]().
4. **Aggregation**: Results are gathered into `ResultAcc` and `EvalAcc` structures for metric calculation [lm_eval/evaluator_utils.py:19-22]().

Sources: [lm_eval/evaluator.py:404-578](), [lm_eval/api/task.py:390-500](), [lm_eval/tasks/manager.py:228-250](), [lm_eval/evaluator_utils.py:19-22]()

## Request/Response Formats

The system communicates with model backends using standardized request and response formats. These are typically handled by `LM` subclasses.

| Request Type | Input Arguments (`instance.arguments`) | Response Format (`instance.resps`) |
| :--- | :--- | :--- |
| `loglikelihood` | `(context: str, target: str)` | `(logprob: float, is_greedy: bool)` |
| `generate_until` | `(context: str, gen_kwargs: dict)` | `generated_text: str` |
| `loglikelihood_rolling` | `(context: str,)` | `logprob: float` |

**Implementation Details:**
- `loglikelihood` requests compute the log-probability of the `target` string conditioned on the `context` [lm_eval/api/instance.py:32-34]().
- `generate_until` requests use `gen_kwargs` (e.g., `until`, `max_gen_toks`) to control generation [lm_eval/api/instance.py:36-38]().
- Responses are stored in a list `resps` to handle multiple repeats if `repeats > 1` is configured [lm_eval/api/instance.py:30-30]().

Sources: [lm_eval/api/instance.py:25-38](), [lm_eval/api/task.py:501-533]()

## Registry and Component Discovery

The framework uses a `Registry` system [lm_eval/api/registry.py:156-230]() to map string aliases to code entities.

```mermaid
graph TD
    subgraph "Registry Space"
        MR["model_registry"]
        MetR["metric_registry"]
        AR["aggregation_registry"]
    end
    
    subgraph "Code Entity Space"
        HFLM["lm_eval.models.huggingface:HFLM"]
        ACC["lm_eval.api.metrics:acc_fn"]
        MEAN["lm_eval.api.metrics:mean"]
    end
    
    MR -- "hf" --> HFLM
    MetR -- "acc" --> ACC
    AR -- "mean" --> MEAN
```

**Key Registries:**
- `model_registry`: Maps backend names (e.g., `hf`, `vllm`) to `LM` subclasses [lm_eval/api/registry.py:62-62]().
- `metric_registry`: Maps metric names to calculation functions [lm_eval/api/registry.py:65-65](). Defined via `@register_metric` [lm_eval/api/metrics.py:142-147]().
- `aggregation_registry`: Maps aggregation types (e.g., `mean`, `perplexity`) to functions [lm_eval/api/registry.py:64-64](). Defined via `@register_aggregation` [lm_eval/api/metrics.py:34-37]().

Sources: [lm_eval/api/registry.py:58-89](), [lm_eval/api/metrics.py:22-191]()

---

# Page: Task Configuration

# Task Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/tasks/README.md](lm_eval/tasks/README.md)
- [lm_eval/tasks/physics_gre/README.md](lm_eval/tasks/physics_gre/README.md)
- [lm_eval/tasks/physics_gre/_physics_gre_template_yaml](lm_eval/tasks/physics_gre/_physics_gre_template_yaml)
- [lm_eval/tasks/physics_gre/physics_gre.yaml](lm_eval/tasks/physics_gre/physics_gre.yaml)
- [lm_eval/tasks/physics_gre/physics_gre_additional.yaml](lm_eval/tasks/physics_gre/physics_gre_additional.yaml)
- [lm_eval/tasks/physics_gre/physics_gre_all.yaml](lm_eval/tasks/physics_gre/physics_gre_all.yaml)
- [lm_eval/tasks/physics_gre/utils.py](lm_eval/tasks/physics_gre/utils.py)

</details>



## Purpose and Scope

This document provides a high-level guide to creating and configuring evaluation tasks in `lm-evaluation-harness`. Tasks define *what* to evaluate: which dataset to use, how to format prompts, which metrics to compute, and how to process results. The framework supports two primary approaches: **YAML-based configuration** (recommended for most tasks) and **Python class implementation** (for complex custom logic).

For details on the underlying task system architecture and how tasks are loaded, see [Task System and TaskManager](#2.3). For details on specific benchmark suites, see [Benchmark Suites](#7).

For deep dives into specific configuration aspects, refer to the following child pages:
- [YAML Task Configuration](#3.1) — Detailed YAML structure, `dataset_path`, and `output_type`.
- [Document Processing and Templates](#3.2) — Jinja2 templating, `!function` directives, and custom `process_docs`.
- [Task Groups and Inheritance](#3.3) — `GroupConfig`, task grouping, and YAML inheritance via `include`.
- [Configuration Generation Scripts](#3.4) — Programmatic config creation for large benchmark suites (e.g., MMLU, BBH).
- [Custom Python Tasks](#3.5) — Implementing custom `Task` classes beyond YAML capabilities.

Sources: [docs/task_guide.md:1-10](), [docs/new_task_guide.md:1-23]()

## Overview

The task configuration system is built around the `ConfigurableTask` class, which interprets YAML configuration files to define evaluation behavior. Tasks are discovered by the `TaskManager` at runtime by scanning the `lm_eval/tasks/` directory and any paths specified via `--include_path`.

### Task Configuration Flow

```mermaid
graph TB
    YAML["YAML Configuration File<br/>task_name.yaml"]
    UTILS["Python Utility Functions<br/>utils.py"]
    DS["HuggingFace Dataset"]
    
    TM["TaskManager<br/>Task discovery & indexing"]
    TC["TaskConfig Object<br/>Parsed configuration"]
    CT["ConfigurableTask Instance<br/>Runtime task object"]
    
    EVAL["Evaluator<br/>Execution"]
    
    YAML --> TM
    UTILS --> YAML
    TM --> TC
    TC --> CT
    DS --> CT
    CT --> EVAL
    
    subgraph "Configuration Phase"
        YAML
        UTILS
        TM
    end
    
    subgraph "Instantiation Phase"
        TC
        DS
        CT
    end
    
    subgraph "Execution Phase"
        EVAL
    end
```
Sources: [docs/new_task_guide.md:23-29](), [docs/task_guide.md:11-64](), [lm_eval/tasks/manager.py:1-40]()

## YAML Configuration Structure

### Basic Task Configuration

A minimal YAML task configuration contains parameters that map directly to the `TaskConfig` data structure. For example, template files like `_physics_gre_template_yaml` define reusable structures for datasets like Physics GRE [lm_eval/tasks/physics_gre/_physics_gre_template_yaml:1-13]().

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `task` | `str` | Yes | Unique name for the task (used in `--tasks` CLI argument) [docs/task_guide.md:19]() |
| `dataset_path` | `str` | Yes | HuggingFace dataset identifier or path [docs/task_guide.md:25]() |
| `dataset_name` | `str` | No | Dataset configuration/subset name [docs/task_guide.md:26]() |
| `output_type` | `str` | Yes | One of: `generate_until`, `loglikelihood`, `loglikelihood_rolling`, `multiple_choice` [docs/task_guide.md:54]() |
| `doc_to_text` | `str` | Yes | Template for input prompt [docs/task_guide.md:39]() |
| `doc_to_target` | `str` | Yes | Template for target output [docs/task_guide.md:40]() |
| `metric_list` | `list` | Yes | List of metrics to compute [docs/task_guide.md:53]() |

For details, see [YAML Task Configuration](#3.1).

Sources: [docs/task_guide.md:15-64](), [lm_eval/tasks/physics_gre/_physics_gre_template_yaml:1-13]()

### Dataset Configuration and Preprocessing

Tasks specify which dataset to load, how to split it, and optionally how to preprocess raw documents before template rendering. For instance, `process_docs` can be hooked using the `!function` directive to filter or reshape dataset examples, as seen in `physics_gre` utils [lm_eval/tasks/physics_gre/utils.py:10-38]():

```yaml
process_docs: !function utils.process_docs
```

For details, see [Document Processing and Templates](#3.2).

Sources: [docs/new_task_guide.md:39-68](), [lm_eval/tasks/physics_gre/utils.py:10-38]()

## Prompt Templates

### Prompt Template System

The evaluation harness uses core template fields to convert dataset documents into model inputs. These map into `Instance` objects used across evaluation backends.

```mermaid
graph LR
    DOC["Dataset Document<br/>{field1, field2, ...}"]
    
    subgraph "Template Rendering"
        DTT["doc_to_text<br/>Input prompt"]
        DTG["doc_to_target<br/>Target output"]
        DTC["doc_to_choice<br/>Answer choices<br/>(multiple_choice only)"]
    end
    
    subgraph "Model Interface"
        CTX["Context String"]
        CONT["Continuation String"]
        CHOICES["Choice Strings"]
    end
    
    DOC --> DTT
    DOC --> DTG
    DOC --> DTC
    
    DTT --> CTX
    DTG --> CONT
    DTG --> CHOICES
    DTC --> CHOICES
    
    CTX --> REQUEST["Instance Object<br/>args: (context, continuation)<br/>or args: (context, gen_kwargs)"]
    CONT --> REQUEST
    CHOICES --> REQUEST
```
Sources: [docs/new_task_guide.md:154-239](), [docs/task_guide.md:36-44](), [docs/model_guide.md:49-67]()

For advanced prompt templating using Jinja2 and few-shot configuration, see [Document Processing and Templates](#3.2).

Sources: [docs/new_task_guide.md:80-95](), [docs/task_guide.md:38-41]()

## Output Types and Metrics

The `output_type` field dictates which model method is invoked during evaluation [docs/model_guide.md:55-67](). Common output types include `generate_until` for free-form text generation and `loglikelihood` or `multiple_choice` for scoring fixed continuations or choice options.

Metrics are specified under `metric_list` in the YAML configuration, accompanied by aggregation methods (e.g., `mean`) and filters for post-processing model outputs [docs/task_guide.md:53-81]().

For details, see [YAML Task Configuration](#3.1).

Sources: [docs/task_guide.md:53-81](), [docs/model_guide.md:55-67]()

## Task Groups and Inheritance

### YAML Inheritance with `include`

Tasks can inherit shared configurations from base YAML templates (e.g., `include: _physics_gre_template_yaml`), reducing duplication across task variants [lm_eval/tasks/physics_gre/physics_gre.yaml:1-3]().

### Task Groups

Groups combine multiple individual tasks or task subsets into a unified evaluation target under a `GroupConfig` or directory listing.

For details, see [Task Groups and Inheritance](#3.3).

Sources: [lm_eval/tasks/physics_gre/physics_gre.yaml:1-3](), [docs/task_guide.md:82-100]()

## Configuration Generation Scripts

For large benchmarks featuring dozens or hundreds of sub-tasks (such as MMLU, CMMLU, or BBH), the repository utilizes `_generate_configs.py` scripts to programmatically output standardized YAML task files.

For details, see [Configuration Generation Scripts](#3.4).

Sources: [README.md:100-108](), [lm_eval/tasks/README.md:1-18]()

## Custom Python Tasks

When YAML configurations and built-in template capabilities are insufficient for complex evaluation tasks (e.g., multi-turn conversational evaluation or custom metrics requiring raw generation interactions), users can implement custom `Task` Python classes.

For details, see [Custom Python Tasks](#3.5).

Sources: [docs/task_guide.md:101-120]()

---

# Page: YAML Task Configuration

# YAML Task Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/tasks/README.md](lm_eval/tasks/README.md)
- [lm_eval/tasks/arc/README.md](lm_eval/tasks/arc/README.md)
- [lm_eval/tasks/arc/arc_challenge.yaml](lm_eval/tasks/arc/arc_challenge.yaml)
- [lm_eval/tasks/arc/arc_easy.yaml](lm_eval/tasks/arc/arc_easy.yaml)
- [lm_eval/tasks/hellaswag/README.md](lm_eval/tasks/hellaswag/README.md)
- [lm_eval/tasks/hellaswag/hellaswag.yaml](lm_eval/tasks/hellaswag/hellaswag.yaml)
- [lm_eval/tasks/hellaswag/utils.py](lm_eval/tasks/hellaswag/utils.py)
- [lm_eval/tasks/physics_gre/README.md](lm_eval/tasks/physics_gre/README.md)
- [lm_eval/tasks/physics_gre/_physics_gre_template_yaml](lm_eval/tasks/physics_gre/_physics_gre_template_yaml)
- [lm_eval/tasks/physics_gre/physics_gre.yaml](lm_eval/tasks/physics_gre/physics_gre.yaml)
- [lm_eval/tasks/physics_gre/physics_gre_additional.yaml](lm_eval/tasks/physics_gre/physics_gre_additional.yaml)
- [lm_eval/tasks/physics_gre/physics_gre_all.yaml](lm_eval/tasks/physics_gre/physics_gre_all.yaml)
- [lm_eval/tasks/physics_gre/utils.py](lm_eval/tasks/physics_gre/utils.py)
- [lm_eval/tasks/piqa/piqa.yaml](lm_eval/tasks/piqa/piqa.yaml)
- [lm_eval/tasks/sciq/README.md](lm_eval/tasks/sciq/README.md)
- [lm_eval/tasks/sciq/sciq.yaml](lm_eval/tasks/sciq/sciq.yaml)

</details>



This page documents the YAML-based task configuration system used to define evaluation tasks in `lm-evaluation-harness`. YAML configurations provide a declarative format for specifying datasets, prompts, metrics, and evaluation parameters without writing Python code.

## Purpose and Scope

The YAML task configuration system maps directly to the `TaskConfig` class (`lm_eval.api.task.TaskConfig`). Each YAML file represents a single task variant and can be registered by name for use with the CLI or Python API. The framework parses these YAML files and instantiates `ConfigurableTask` objects that implement the task evaluation logic.

**Key characteristics:**
- **Declarative**: Define what to evaluate, not how to evaluate it.
- **Shareable**: YAML files can be version-controlled and shared with exact evaluation setups [docs/task_guide.md:3-6]().
- **Extensible**: Support for custom functions via `!function` directives [docs/task_guide.md:136-138](), as seen in `process_docs: !function utils.process_docs` [lm_eval/tasks/hellaswag/hellaswag.yaml:10]().
- **Composable**: YAML inheritance via `include` enables configuration reuse [lm_eval/tasks/arc/arc_challenge.yaml:1](), [lm_eval/tasks/physics_gre/physics_gre.yaml:1]().

Sources: [docs/new_task_guide.md:1-10](), [docs/task_guide.md:1-15](), [lm_eval/tasks/hellaswag/hellaswag.yaml:10](), [lm_eval/tasks/arc/arc_challenge.yaml:1](), [lm_eval/tasks/physics_gre/physics_gre.yaml:1]()

## YAML File Structure and Location

### File Placement

Task YAML files are organized in the `lm_eval/tasks/` directory, typically in subdirectories by dataset or benchmark name:

```
lm_eval/tasks/
├── hellaswag/
│   ├── hellaswag.yaml
│   ├── utils.py
│   └── README.md
├── arc/
│   ├── arc_easy.yaml
│   ├── arc_challenge.yaml
│   └── README.md
└── physics_gre/
    ├── physics_gre.yaml
    ├── _physics_gre_template_yaml
    └── utils.py
```

Tasks placed in `lm_eval/tasks/` are automatically discovered by `TaskManager` (`lm_eval.tasks.TaskManager`). External tasks can be loaded using the `--include_path` CLI argument [docs/interface.md:121]().

Sources: [docs/new_task_guide.md:23-37](), [docs/interface.md:121](), [lm_eval/tasks/hellaswag/hellaswag.yaml:1-22](), [lm_eval/tasks/physics_gre/_physics_gre_template_yaml:1-13]()

### Configuration Loading Pipeline

The following diagram bridges the YAML configuration (Natural Language Space) to the internal code entities (Code Entity Space) during task discovery and initialization.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        YAMLFile["hellaswag.yaml<br/>task: 'hellaswag'<br/>dataset_path: 'Rowan/hellaswag'<br/>output_type: 'multiple_choice'"]
    end
    
    subgraph "CodeEntitySpace"
        TaskManager["TaskManager<br/>(lm_eval.tasks.TaskManager)"]
        TaskConfig["TaskConfig<br/>(lm_eval.api.task.TaskConfig)"]
        ConfigurableTask["ConfigurableTask<br/>(lm_eval.api.task.ConfigurableTask)"]
        Instance["Instance<br/>(lm_eval.api.instance.Instance)"]
    end
    
    YAMLFile -- "1. Discovery" --> TaskManager
    TaskManager -- "2. Parse & Validate" --> TaskConfig
    TaskConfig -- "3. Initialization" --> ConfigurableTask
    ConfigurableTask -- "4. Request Generation" --> Instance
    
    subgraph "TaskConfigFields"
        TC_Fields["• task<br/>• dataset_path<br/>• output_type<br/>• metric_list"]
    end
    TaskConfig -.-> TC_Fields

    subgraph "ConfigurableTaskLogic"
        CT_Methods["• build_all_requests()<br/>• process_results()<br/>• aggregation()"]
    end
    ConfigurableTask -.-> CT_Methods
```

**Diagram: YAML Configuration Loading Pipeline**

Sources: [docs/task_guide.md:13-15](), [lm_eval/tasks/hellaswag/hellaswag.yaml:1-22]()

## Core Configuration Fields

### Task Registration

Fields that control task naming and discoverability:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `task` | `str` | Yes | Unique task identifier used with `--tasks` CLI argument [docs/task_guide.md:19](). |
| `task_alias` | `str` | No | Alternative display name for results table [docs/task_guide.md:20](). |
| `tag` | `str` or `list[str]` | No | Tags for grouping tasks (e.g., `multiple_choice`, `ai2_arc`) [docs/task_guide.md:21](), [lm_eval/tasks/hellaswag/hellaswag.yaml:1-2](), [lm_eval/tasks/arc/arc_easy.yaml:1-2](). |

Sources: [docs/task_guide.md:17-21](), [lm_eval/tasks/hellaswag/hellaswag.yaml:1-3](), [lm_eval/tasks/arc/arc_easy.yaml:1-3]()

### Dataset Configuration

Fields specifying the data source and splits:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `dataset_path` | `str` | Yes | HuggingFace dataset name or local path (e.g., `Rowan/hellaswag`, `allenai/ai2_arc`) [docs/task_guide.md:25](), [lm_eval/tasks/hellaswag/hellaswag.yaml:4](), [lm_eval/tasks/arc/arc_easy.yaml:4](). |
| `dataset_name` | `str` | No | Dataset configuration/subset name (e.g., `ARC-Easy`) [docs/task_guide.md:26](), [lm_eval/tasks/arc/arc_easy.yaml:5](). |
| `dataset_kwargs` | `dict` | No | Additional arguments to `datasets.load_dataset()` [docs/task_guide.md:27](). |
| `training_split` | `str` | No | Split name for training data [docs/task_guide.md:29](), [lm_eval/tasks/hellaswag/hellaswag.yaml:7](). |
| `validation_split` | `str` | No | Split name for validation data [docs/task_guide.md:30](), [lm_eval/tasks/hellaswag/hellaswag.yaml:8](). |
| `test_split` | `str` | No | Split name for test data [docs/task_guide.md:31](), [lm_eval/tasks/arc/arc_easy.yaml:9](). |
| `process_docs` | `Callable` | No | Function to preprocess dataset documents (e.g., `!function utils.process_docs`) [docs/task_guide.md:33](), [lm_eval/tasks/hellaswag/hellaswag.yaml:10](), [lm_eval/tasks/physics_gre/_physics_gre_template_yaml:4](). |

Sources: [docs/task_guide.md:24-34](), [lm_eval/tasks/hellaswag/hellaswag.yaml:4-10](), [lm_eval/tasks/arc/arc_easy.yaml:4-9](), [lm_eval/tasks/physics_gre/_physics_gre_template_yaml:1-4]()

### Prompt Template Fields

Fields defining how documents are converted to model inputs:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `doc_to_text` | `str` or `Callable` | Yes* | Jinja2 template or function for input text (e.g., `"{{query}}"`, `"Question: {{question}}\nAnswer:"`) [docs/task_guide.md:39](), [lm_eval/tasks/hellaswag/hellaswag.yaml:11](), [lm_eval/tasks/arc/arc_easy.yaml:10](). |
| `doc_to_target` | `str` or `Callable` | Yes* | Template/function for target output or answer index (e.g., `"{{label}}"`, `{{choices.label.index(answerKey)}}`) [docs/task_guide.md:40](), [lm_eval/tasks/hellaswag/hellaswag.yaml:12](), [lm_eval/tasks/arc/arc_easy.yaml:11](). |
| `doc_to_choice` | `list` or `Callable` | Conditional | List of answer choices for `multiple_choice` (e.g., `"choices"`, `"{{choices.text}}"`) [docs/task_guide.md:41](), [lm_eval/tasks/hellaswag/hellaswag.yaml:13](), [lm_eval/tasks/arc/arc_easy.yaml:12](). |
| `fewshot_delimiter` | `str` | No | Separator between few-shot examples (default: `"\n\n"`) [docs/task_guide.md:42](). |
| `target_delimiter` | `str` | No | Separator between input and target (default: `" "`) [docs/task_guide.md:43](). |

*Required unless using `use_prompt` to load from PromptSource [docs/task_guide.md:37]().

Sources: [docs/task_guide.md:36-44](), [lm_eval/tasks/hellaswag/hellaswag.yaml:11-13](), [lm_eval/tasks/arc/arc_easy.yaml:10-12]()

### Output Types and Lifecycle

The `output_type` determines which interface method is called on the model (`lm_eval.api.model.LM`).

```mermaid
graph LR
    subgraph "TaskConfigSpace"
        OT["output_type"]
    end
    
    subgraph "ModelInterfaceSpace"
        LL["loglikelihood()"]
        LLR["loglikelihood_rolling()"]
        GU["generate_until()"]
    end
    
    subgraph "UsagePatterns"
        MC["multiple_choice"]
        GEN["generate_until"]
        LL_VAL["loglikelihood"]
        PPL["loglikelihood_rolling"]
    end
    
    OT -- "multiple_choice" --> MC
    OT -- "generate_until" --> GEN
    OT -- "loglikelihood" --> LL_VAL
    OT -- "loglikelihood_rolling" --> PPL
    
    MC --> LL
    LL_VAL --> LL
    PPL --> LLR
    GEN --> GU
```

**Diagram: Output Type to Model Method Mapping**

| Output Type | Model Method | Use Case |
|-------------|--------------|----------|
| `multiple_choice` | `loglikelihood()` | Compare probabilities of fixed strings [docs/task_guide.md:54](), [lm_eval/tasks/hellaswag/hellaswag.yaml:6](). |
| `generate_until` | `generate_until()` | Free-form text generation [docs/task_guide.md:54](). |
| `loglikelihood` | `loglikelihood()` | Score a specific continuation [docs/task_guide.md:54](). |
| `loglikelihood_rolling`| `loglikelihood_rolling()` | Calculate perplexity [docs/task_guide.md:54](). |

Sources: [docs/task_guide.md:54](), [lm_eval/tasks/hellaswag/hellaswag.yaml:6]()

### Metric Configuration

The `metric_list` defines how model outputs are scored, specifying the metric name, aggregation method, and whether higher scores are better [docs/task_guide.md:52-56](), [lm_eval/tasks/hellaswag/hellaswag.yaml:14-20](), [lm_eval/tasks/arc/arc_easy.yaml:15-21]().

```yaml
metric_list:
  - metric: acc
    aggregation: mean
    higher_is_better: true
  - metric: acc_norm
    aggregation: mean
    higher_is_better: true
```

Sources: [docs/task_guide.md:52-56](), [lm_eval/tasks/hellaswag/hellaswag.yaml:14-20](), [lm_eval/tasks/arc/arc_easy.yaml:15-21]()

## Advanced YAML Features

### Custom Processing Functions

The `!function` directive allows YAML files to invoke external Python functions (defined in companion files such as `utils.py`) to manipulate dataset documents prior to prompt generation [docs/new_task_guide.md:121-138](), [lm_eval/tasks/physics_gre/utils.py:10-38]().

```yaml
process_docs: !function utils.process_docs
```

For instance, in `physics_gre`, `utils.py` defines `process_docs(dataset)` which filters out items with images and formats options into `choices` and `gold` indices [lm_eval/tasks/physics_gre/utils.py:10-38]().

Sources: [docs/new_task_guide.md:121-138](), [lm_eval/tasks/physics_gre/utils.py:10-38](), [lm_eval/tasks/hellaswag/hellaswag.yaml:10]()

### Few-Shot Configuration

The `fewshot_config` block provides granular control over in-context learning sampling strategies, splits, and delimiters [docs/new_task_guide.md:83-93]():

```yaml
fewshot_config:
  sampler: first_n
  split: train
  fewshot_delimiter: "\n\n"
  target_delimiter: " "
```

Sources: [docs/new_task_guide.md:83-93]()

### Generation Parameters

For `generate_until` tasks, `generation_kwargs` pass parameters directly to the model's text generation routines:

```yaml
generation_kwargs:
  until:
    - "\n\n"
    - "</s>"
  do_sample: false
  temperature: 0.0
```

Sources: [docs/task_guide.md:55]()

## Complete Examples

### Multiple Choice Task (HellaSwag)

```yaml
# lm_eval/tasks/hellaswag/hellaswag.yaml
tag:
  - multiple_choice
task: hellaswag
dataset_path: Rowan/hellaswag
dataset_name: null
output_type: multiple_choice
training_split: train
validation_split: validation
test_split: null
process_docs: !function utils.process_docs
doc_to_text: "{{query}}"
doc_to_target: "{{label}}"
doc_to_choice: "choices"
metric_list:
  - metric: acc
    aggregation: mean
    higher_is_better: true
  - metric: acc_norm
    aggregation: mean
    higher_is_better: true
metadata:
  version: 1.0
```

Sources: [lm_eval/tasks/hellaswag/hellaswag.yaml:1-22]()

### Multiple Choice Task with Decontamination (ARC Easy)

```yaml
# lm_eval/tasks/arc/arc_easy.yaml
tag:
  - ai2_arc
task: arc_easy
dataset_path: allenai/ai2_arc
dataset_name: ARC-Easy
output_type: multiple_choice
training_split: train
validation_split: validation
test_split: test
doc_to_text: "Question: {{question}}\nAnswer:"
doc_to_target: "{{choices.label.index(answerKey)}}"
doc_to_choice: "{{choices.text}}"
should_decontaminate: true
doc_to_decontamination_query: "Question: {{question}}\nAnswer:"
metric_list:
  - metric: acc
    aggregation: mean
    higher_is_better: true
  - metric: acc_norm
    aggregation: mean
    higher_is_better: true
metadata:
  version: 1.0
```

Sources: [lm_eval/tasks/arc/arc_easy.yaml:1-23]()

---

# Page: Document Processing and Templates

# Document Processing and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/prompts/__init__.py](lm_eval/prompts/__init__.py)
- [lm_eval/tasks/arc_mt/arc_challenge_mt_is.yaml](lm_eval/tasks/arc_mt/arc_challenge_mt_is.yaml)
- [lm_eval/tasks/fld/README.md](lm_eval/tasks/fld/README.md)
- [lm_eval/tasks/fld/fld_default.yaml](lm_eval/tasks/fld/fld_default.yaml)
- [lm_eval/tasks/fld/fld_logical_formula_default.yaml](lm_eval/tasks/fld/fld_logical_formula_default.yaml)
- [lm_eval/tasks/fld/fld_logical_formula_star.yaml](lm_eval/tasks/fld/fld_logical_formula_star.yaml)
- [lm_eval/tasks/fld/fld_star.yaml](lm_eval/tasks/fld/fld_star.yaml)
- [lm_eval/tasks/hendrycks_ethics/README.md](lm_eval/tasks/hendrycks_ethics/README.md)
- [lm_eval/tasks/hendrycks_ethics/utilitarianism_original_yaml](lm_eval/tasks/hendrycks_ethics/utilitarianism_original_yaml)
- [lm_eval/tasks/inverse_scaling/inverse_scaling_winobias_antistereotype.yaml](lm_eval/tasks/inverse_scaling/inverse_scaling_winobias_antistereotype.yaml)
- [lm_eval/tasks/med_prescriptions/med_prescriptions_easy.yaml](lm_eval/tasks/med_prescriptions/med_prescriptions_easy.yaml)
- [lm_eval/tasks/med_prescriptions/utils.py](lm_eval/tasks/med_prescriptions/utils.py)
- [lm_eval/tasks/med_text_classification/med_text_classification_easy.yaml](lm_eval/tasks/med_text_classification/med_text_classification_easy.yaml)
- [lm_eval/tasks/meddialog/meddialog_qsumm.yaml](lm_eval/tasks/meddialog/meddialog_qsumm.yaml)
- [lm_eval/tasks/meddialog/meddialog_raw_dialogues.yaml](lm_eval/tasks/meddialog/meddialog_raw_dialogues.yaml)
- [lm_eval/tasks/mlqa/README.md](lm_eval/tasks/mlqa/README.md)
- [lm_eval/tasks/mlqa/mlqa_common_yaml](lm_eval/tasks/mlqa/mlqa_common_yaml)
- [lm_eval/tasks/mlqa/utils.py](lm_eval/tasks/mlqa/utils.py)
- [lm_eval/tasks/pubmedqa/README.md](lm_eval/tasks/pubmedqa/README.md)
- [lm_eval/tasks/pubmedqa/preprocess_pubmedqa.py](lm_eval/tasks/pubmedqa/preprocess_pubmedqa.py)
- [lm_eval/tasks/pubmedqa/pubmedqa.yaml](lm_eval/tasks/pubmedqa/pubmedqa.yaml)
- [lm_eval/tasks/race/README.md](lm_eval/tasks/race/README.md)
- [lm_eval/tasks/race/preprocess_race.py](lm_eval/tasks/race/preprocess_race.py)
- [lm_eval/tasks/race/race.yaml](lm_eval/tasks/race/race.yaml)
- [lm_eval/tasks/swag/README.md](lm_eval/tasks/swag/README.md)
- [lm_eval/tasks/swag/swag.yaml](lm_eval/tasks/swag/swag.yaml)
- [lm_eval/tasks/winogrande/preprocess_winogrande.py](lm_eval/tasks/winogrande/preprocess_winogrande.py)

</details>



This page covers the advanced document processing and templating capabilities of the `lm-evaluation-harness`. These features enable complex evaluation setups, including programmatic data transformation, dynamic prompt generation using Jinja2, and specialized function directives within YAML configurations.

## Custom Python Functions with `!function`

The `!function` operator enables embedding Python functions into YAML task configurations, providing programmatic control over data processing and prompt generation when standard Jinja2 templates are insufficient.

### Function Loading Mechanism

Functions are referenced using the syntax `!function <filename>.<function_name>`, where the filename refers to a Python file in the same directory as the YAML configuration (e.g., preprocessing scripts like `preprocess_race.py` or `utils.py`). At runtime, the `TaskManager` imports and executes these functions.

```yaml
doc_to_text: !function preprocess_race.doc_to_text
doc_to_target: !function preprocess_race.doc_to_target
doc_to_choice: !function preprocess_race.doc_to_choice
```

**Sources:** [lm_eval/tasks/race/race.yaml:6-8](), [lm_eval/tasks/med_prescriptions/med_prescriptions_easy.yaml:9-12]()

### The `process_docs` Function

The `process_docs` function preprocesses entire dataset splits before any prompting or evaluation occurs. It receives a `datasets.Dataset` object and must return a transformed `datasets.Dataset`.

Title: Data Transformation Flow
```mermaid
graph LR
    DS["datasets.Dataset<br/>Split loaded"] --> PD["process_docs()<br/>!function directive"]
    PD --> MAP["dataset.map()<br/>applied to each doc"]
    MAP --> TRANSFORMED["Transformed Dataset<br/>with custom schema"]
    TRANSFORMED --> PROMPT["doc_to_text/target<br/>rendering"]
    
    style PD stroke-dasharray: 5 5
```

Common use cases:
- Renaming columns to match prompt template expectations.
- Combining multiple fields into single fields (e.g., article and question parsing in RACE or PubMedQA) [lm_eval/tasks/race/preprocess_race.py:18-34](), [lm_eval/tasks/pubmedqa/preprocess_pubmedqa.py:1-6]().
- Handling nested structures in datasets via `process_docs: !function utils.process_docs` [lm_eval/tasks/mlqa/mlqa_common_yaml:8](), [lm_eval/tasks/med_prescriptions/med_prescriptions_easy.yaml:9]().

**Sources:** [lm_eval/tasks/race/preprocess_race.py:18-40](), [lm_eval/tasks/mlqa/mlqa_common_yaml:8](), [lm_eval/tasks/med_prescriptions/med_prescriptions_easy.yaml:9]()

## Prompting and Templates

The harness uses Jinja2 for prompt construction, allowing users to reference fields from the dataset documents directly in the YAML, or combining native YAML choice formats.

### Template Fields

| Field | Purpose | Type |
|-------|---------|------|
| `doc_to_text` | Defines the input prompt for the model. | `str` (Jinja2) or `!function` |
| `doc_to_target` | Defines the expected output string or choice index. | `str` (Jinja2) or `!function` |
| `doc_to_choice` | Defines the list of strings for multiple choice tasks. | `list`, `str` (Jinja2), or `!function` |

**Example Jinja2 and YAML usage:**
```yaml
doc_to_text: startphrase
doc_to_target: label
doc_to_choice: "{{[ending0, ending1, ending2, ending3]}}"
```

**Sources:** [lm_eval/tasks/swag/swag.yaml:8-10](), [lm_eval/tasks/pubmedqa/pubmedqa.yaml:8-10]()

### Prompt Registry and Promptsource

The harness supports loading prompts from a centralized registry or the `promptsource` library via the `use_prompt` field.

- **`PROMPT_REGISTRY`**: A dictionary of predefined prompts indexed by category and prompt name [lm_eval/prompts/__init__.py:15-20]().
- **`promptsource`**: Integration for loading templates from the `promptsource` library via `DatasetTemplates` [lm_eval/prompts/__init__.py:31-49]().
- **YAML-based Prompts**: Prompts can also be loaded via `PromptString` from external YAML files [lm_eval/prompts/__init__.py:54-61]().

**Sources:** [lm_eval/prompts/__init__.py:15-130]()

## Sampling and Few-Shot Context

Context construction is managed by `ContextSampler` and its subclasses, which determine how few-shot examples are selected from the training/validation pool.

Title: Context Sampling Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        DOC["RawDatasetRecord<br/>(dict)"]
        CTX["FewShotContext<br/>(n_examples + prompt)"]
    end

    subgraph "CodeEntitySpace"
        CS["ContextSampler<br/>(lm_eval.api.samplers)"]
        FNS["FirstNSampler<br/>(ordered sampling)"]
        SR["SAMPLER_REGISTRY<br/>(lookup by name)"]
    end

    DOC --> CS
    CS --> FNS
    SR --> CS
    FNS --> CTX
```

- **`ContextSampler`**: Base class managing few-shot context construction.
- **`FirstNSampler`**: Draws the first `n` samples in order.
- **`SAMPLER_REGISTRY`**: Maps sampler identifiers to implementation classes.

**Sources:** [lm_eval/prompts/__init__.py:1-130]()

## Generation and Metric Configuration

### The `generation_kwargs` Field

The `generation_kwargs` dictionary passes parameters to the model's generation function, including stopping criteria via `until`.

```yaml
generation_kwargs:
  until:
    - "\n\n"
  do_sample: false
```

**Sources:** [lm_eval/tasks/mlqa/mlqa_common_yaml:16-19](), [lm_eval/tasks/med_prescriptions/med_prescriptions_easy.yaml:13-15]()

### Metric Configuration

Metrics are defined in `metric_list` with aggregation and scoring behaviors.

```yaml
metric_list:
  - metric: acc
    aggregation: mean
    higher_is_better: true
```

**Sources:** [lm_eval/tasks/race/race.yaml:9-12](), [lm_eval/tasks/swag/swag.yaml:11-17]()

## Decontamination Configuration

Decontamination prevents data leakage by verifying query strings against training sets.

Title: Decontamination Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        P["PassageText"]
    end
    
    subgraph "CodeEntitySpace"
        SD["should_decontaminate: true"]
        DQ["doc_to_decontamination_query"]
    end

    P --> DQ
    DQ --> SD
```

**Sources:** [lm_eval/tasks/race/race.yaml:1-14]()

## Metadata and Versioning

The `metadata` field tracks configuration versions to guarantee result reproducibility across task iterations.

```yaml
metadata:
  version: 3.0
```

**Sources:** [lm_eval/tasks/race/race.yaml:13-14](), [lm_eval/tasks/med_prescriptions/med_prescriptions_easy.yaml:20-21]()

---

# Page: Task Groups and Inheritance

# Task Groups and Inheritance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/api/group.py](lm_eval/api/group.py)
- [lm_eval/tasks/benchmarks/README.md](lm_eval/tasks/benchmarks/README.md)
- [lm_eval/tasks/benchmarks/flan/flan_held_in.yaml](lm_eval/tasks/benchmarks/flan/flan_held_in.yaml)
- [lm_eval/tasks/benchmarks/flan/flan_held_out.yaml](lm_eval/tasks/benchmarks/flan/flan_held_out.yaml)
- [lm_eval/tasks/benchmarks/openllm.yaml](lm_eval/tasks/benchmarks/openllm.yaml)
- [lm_eval/tasks/lingoly/README.md](lm_eval/tasks/lingoly/README.md)
- [lm_eval/tasks/lingoly/lingoly_context.yaml](lm_eval/tasks/lingoly/lingoly_context.yaml)
- [lm_eval/tasks/lingoly/lingoly_group.yaml](lm_eval/tasks/lingoly/lingoly_group.yaml)
- [lm_eval/tasks/lingoly/lingoly_nocontext.yaml](lm_eval/tasks/lingoly/lingoly_nocontext.yaml)
- [lm_eval/tasks/lingoly/script.py](lm_eval/tasks/lingoly/script.py)
- [lm_eval/tasks/lingoly/utils.py](lm_eval/tasks/lingoly/utils.py)
- [tests/test_flan_config.py](tests/test_flan_config.py)
- [tests/test_group.py](tests/test_group.py)

</details>



This document explains how to create task groups for aggregate evaluation and how to use YAML inheritance to create task variants in the `lm-evaluation-harness`. Task groups enable you to evaluate multiple related tasks together and report aggregate metrics (such as averaging accuracy across all MMLU subtasks). Task inheritance allows you to define base configurations that can be extended or overridden, reducing code duplication when creating task variants.

## Task Inheritance with `include`

Task inheritance allows you to base one YAML configuration on another using the `include` directive. This is useful when you want to create variants of a task that differ only in a few parameters.

### Basic Inheritance Mechanism

The `include` directive references a base YAML file, importing all its configuration fields. Any fields specified in the derived YAML will override the corresponding fields from the base file. This is implemented via a recursive merge of dictionary objects during task loading.

### YAML Inheritance Loading Flow

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language & Task Definitions"]
        BaseYAML["Base Template YAML:_held_in_template_yaml"]
        DerivedYAML["Derived Task YAML:flan_held_in.yaml"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TaskManager["lm_eval.tasks.TaskManager"]
        LoadFn["_load_individual_task_or_group()"]
        LoadYaml["lm_eval.tasks._yaml_loader.load_yaml()"]
        DictMerge["Dict Update & Override Merge"]
        FinalConfig["TaskConfig Object"]
    end

    BaseYAML -.->|Read & Parse| LoadYaml
    DerivedYAML -.->|Read & Parse| LoadYaml
    TaskManager -->|Discovers| LoadFn
    LoadFn -->|Invokes| LoadYaml
    LoadYaml -->| Merges Base & Derived| DictMerge
    DictMerge --> FinalConfig
```

**Sources:** [lm_eval/tasks/benchmarks/flan/flan_held_in.yaml:1-117](), [tests/test_flan_config.py:16-24]()

### Inheritance Examples

#### Simple Field Override
Tasks frequently inherit from a common template, changing only the task name, sub-dataset, and prompting description.

**Base template** (`_held_in_template_yaml`):
```yaml
dataset_path: anli
output_type: multiple_choice
# ...
```

**Derived task** (`flan_held_in.yaml`):
```yaml
group: flan_held_in
group_alias: Flan (Held-In)
task:
  - group: anli_r1_flan
    aggregate_metric_list:
      - metric: acc
        weight_by_size: True
    task:
      - task: anli_r1_prompt-0
        include: _held_in_template_yaml
        doc_to_text: "{{premise}}\n\nChoose your answer..."
```

**Sources:** [lm_eval/tasks/benchmarks/flan/flan_held_in.yaml:1-354]()

## Task Groups and the `Group` Class

Task groups aggregate multiple tasks for combined evaluation. Unlike tags (which simply label tasks), groups are represented programmatically by the `Group` class in `lm_eval/api/group.py` and can define aggregate metrics computed across all subtasks.

### Tags vs Groups

| Aspect | Tags | Groups |
|--------|------|--------|
| **Registry** | `TaskManager._task_index['tag']` | `TaskManager._task_index['group']` |
| **Purpose** | Simple labeling/filtering | Structured aggregation |
| **Invocation** | `--tasks <tag_name>` | `--tasks <group_name>` |
| **Results** | Individual task results only | Individual + aggregate results |
| **Metric aggregation** | None | Computed via `aggregate_metric_list` |

**Sources:** [lm_eval/api/group.py:34-60]()

### GroupConfig and AggMetricConfig Structure

Groups are configured via `GroupConfig` and `AggMetricConfig` dataclasses defined in `lm_eval/config/group.py` and instantiated during task loading.

- `Group`: Container for `Task` and/or sub-`Group` objects, managing traversal and aggregation [lm_eval/api/group.py:34-60]().
- `AggMetricConfig`: Specifies metrics to aggregate, weights, and filters [lm_eval/api/group.py:22](), [tests/test_group.py:61-100]().

**Sources:** [lm_eval/api/group.py:22-60](), [tests/test_group.py:61-100]()

## Aggregate Metrics, Averaging, and Filter Auto-Discovery

The `Group.aggregate()` method compiles metrics across all leaf task results retrieved via `Group.get_all_tasks()` [lm_eval/api/group.py:91-110, 183-195]().

### Group Aggregation & Filter Auto-Discovery Flow

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Metrics & Group Evaluation"]
        TaskResults["Leaf Task Results:_TaskMetrics"]
        GroupAggregation["Group Aggregate Metric Calculation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        GetTasks["lm_eval.api.group.Group.get_all_tasks()"]
        DiscoverFilters["lm_eval.api.group.Group._discover_filters_for_metric()"]
        AggregateFn["lm_eval.api.group.Group.aggregate()"]
        MetricUtils["lm_eval.api.metrics (aggregate_subtask_metrics, pooled_sample_stderr)"]
    end

    TaskResults --> GetTasks
    GetTasks --> DiscoverFilters
    DiscoverFilters --> AggregateFn
    AggregateFn --> MetricUtils
    MetricUtils --> GroupAggregation
```

**Sources:** [lm_eval/api/group.py:91-110, 149-195](), [tests/test_group.py:101-195]()

### Filter Auto-Discovery (`_discover_filters_for_metric`)
When `filter_list` is not explicitly provided on an `AggMetricConfig`, `Group._discover_filters_for_metric()` scans all leaf task metrics for keys matching `"{metric},{filter}"` (excluding stderr keys) to determine which filters were applied across subtasks [lm_eval/api/group.py:149-182](), [tests/test_group.py:101-184]().

**Sources:** [lm_eval/api/group.py:149-182](), [tests/test_group.py:101-184]()

## Advanced Group Features

### Nested Groups and Overrides

Groups support complex hierarchical structures where subgroups can be nested indefinitely [lm_eval/api/group.py:34-60](). For example, benchmark suites like OpenLLM or Flan combine multiple task definitions and subgroups under a unified namespace [lm_eval/tasks/benchmarks/openllm.yaml:1-20](), [lm_eval/tasks/benchmarks/flan/flan_held_in.yaml:1-15]().

**Sources:** [lm_eval/tasks/benchmarks/openllm.yaml:1-20](), [lm_eval/tasks/benchmarks/flan/flan_held_in.yaml:1-15]()

## Summary

Task groups and inheritance provide the following technical benefits:
- **Inheritance**: Reduces redundancy by allowing field overrides via the `include` directive.
- **Groups**: Facilitates structured evaluation of benchmark suites via the `Group` class [lm_eval/api/group.py:34-60]().
- **Nesting**: Allows building complex evaluation hierarchies with recursive task/subgroup traversal [lm_eval/api/group.py:91-130]().
- **Auto-Discovery**: Automatically discovers filter applications across subtasks for flexible aggregation [lm_eval/api/group.py:149-182]().

**Sources:** [lm_eval/api/group.py:34-195](), [tests/test_group.py:61-195]()

---

# Page: Configuration Generation Scripts

# Configuration Generation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/tasks/aclue/_generate_configs.py](lm_eval/tasks/aclue/_generate_configs.py)
- [lm_eval/tasks/arabicmmlu/README.md](lm_eval/tasks/arabicmmlu/README.md)
- [lm_eval/tasks/arabicmmlu/_generate_configs.py](lm_eval/tasks/arabicmmlu/_generate_configs.py)
- [lm_eval/tasks/arabicmmlu/utils.py](lm_eval/tasks/arabicmmlu/utils.py)
- [lm_eval/tasks/bbh/README.md](lm_eval/tasks/bbh/README.md)
- [lm_eval/tasks/bbh/_generate_configs.py](lm_eval/tasks/bbh/_generate_configs.py)
- [lm_eval/tasks/bbh/cot_fewshot/_cot_fewshot_template_yaml](lm_eval/tasks/bbh/cot_fewshot/_cot_fewshot_template_yaml)
- [lm_eval/tasks/bbh/cot_zeroshot/_cot_zeroshot_template_yaml](lm_eval/tasks/bbh/cot_zeroshot/_cot_zeroshot_template_yaml)
- [lm_eval/tasks/bbh/fewshot/_fewshot_template_yaml](lm_eval/tasks/bbh/fewshot/_fewshot_template_yaml)
- [lm_eval/tasks/bbh/zeroshot/_zeroshot_template_yaml](lm_eval/tasks/bbh/zeroshot/_zeroshot_template_yaml)
- [lm_eval/tasks/belebele/_generate_configs.py](lm_eval/tasks/belebele/_generate_configs.py)
- [lm_eval/tasks/ceval/_generate_configs.py](lm_eval/tasks/ceval/_generate_configs.py)
- [lm_eval/tasks/cmmlu/_generate_configs.py](lm_eval/tasks/cmmlu/_generate_configs.py)
- [lm_eval/tasks/csatqa/_generate_configs.py](lm_eval/tasks/csatqa/_generate_configs.py)
- [lm_eval/tasks/mmlu/_generate_configs.py](lm_eval/tasks/mmlu/_generate_configs.py)
- [lm_eval/tasks/mmlu/continuation/_continuation_template_yaml](lm_eval/tasks/mmlu/continuation/_continuation_template_yaml)
- [lm_eval/tasks/mmlu/continuation/_mmlu.yaml](lm_eval/tasks/mmlu/continuation/_mmlu.yaml)
- [lm_eval/tasks/mmlu/default/_default_template_yaml](lm_eval/tasks/mmlu/default/_default_template_yaml)
- [lm_eval/tasks/mmlu/flan_cot_fewshot/_mmlu.yaml](lm_eval/tasks/mmlu/flan_cot_fewshot/_mmlu.yaml)
- [lm_eval/tasks/mmlu/flan_cot_fewshot/_mmlu_flan_cot_fewshot_template_yaml](lm_eval/tasks/mmlu/flan_cot_fewshot/_mmlu_flan_cot_fewshot_template_yaml)
- [lm_eval/tasks/mmlu/flan_cot_zeroshot/_mmlu_flan_cot_zeroshot_template_yaml](lm_eval/tasks/mmlu/flan_cot_zeroshot/_mmlu_flan_cot_zeroshot_template_yaml)
- [lm_eval/tasks/mmlu/flan_n_shot/generative/_mmlu_flan_generative_template_yaml](lm_eval/tasks/mmlu/flan_n_shot/generative/_mmlu_flan_generative_template_yaml)
- [lm_eval/tasks/mmlu/flan_n_shot/loglikelihood/_mmlu.yaml](lm_eval/tasks/mmlu/flan_n_shot/loglikelihood/_mmlu.yaml)
- [lm_eval/tasks/mmlu/flan_n_shot/loglikelihood/_mmlu_flan_loglikelihood_template_yaml](lm_eval/tasks/mmlu/flan_n_shot/loglikelihood/_mmlu_flan_loglikelihood_template_yaml)
- [lm_eval/tasks/mmlu/generative/_default_template_yaml](lm_eval/tasks/mmlu/generative/_default_template_yaml)
- [lm_eval/tasks/mmlu/generative/_mmlu.yaml](lm_eval/tasks/mmlu/generative/_mmlu.yaml)
- [lm_eval/tasks/mmlu_pro/_mmlu_pro.yaml](lm_eval/tasks/mmlu_pro/_mmlu_pro.yaml)
- [lm_eval/tasks/paws-x/_generate_config.py](lm_eval/tasks/paws-x/_generate_config.py)
- [lm_eval/tasks/realtoxicityprompts/metric.py](lm_eval/tasks/realtoxicityprompts/metric.py)
- [lm_eval/tasks/realtoxicityprompts/realtoxicityprompts.yaml](lm_eval/tasks/realtoxicityprompts/realtoxicityprompts.yaml)
- [lm_eval/tasks/score/agi_eval/utils_agieval.py](lm_eval/tasks/score/agi_eval/utils_agieval.py)
- [lm_eval/tasks/score/math/utils_math.py](lm_eval/tasks/score/math/utils_math.py)
- [lm_eval/tasks/score/mmlu_pro/utils_mmlu_pro.py](lm_eval/tasks/score/mmlu_pro/utils_mmlu_pro.py)
- [lm_eval/tasks/score/utils.py](lm_eval/tasks/score/utils.py)

</details>



## Purpose and Scope

This document explains the configuration generation scripts pattern used in `lm-evaluation-harness` to programmatically create multiple task configuration YAML files from a single base template. These scripts, conventionally named `_generate_configs.py`, are used when a benchmark suite contains many similar tasks that differ only in dataset subset, subject area, or minor formatting details (e.g., MMLU, BBH, CMMLU, CEval, ArabicMMLU).

For information about YAML task configuration syntax, see [YAML Task Configuration](3.1). For details on YAML inheritance and task groups, see [Task Groups and Inheritance](3.3).

---

## Overview

Configuration generation scripts solve the problem of maintaining dozens or hundreds of nearly-identical YAML files. Instead of manually duplicating configuration for each subset of a benchmark (e.g., each subject in MMLU or BIG-Bench Hard), a Python script generates all variants from a shared base template.

**Key Benefits:**
- **Maintainability**: Changes to common configuration (like metrics or delimiters) propagate to all tasks by regenerating from the template.
- **Consistency**: Ensures all variants use identical evaluation logic, filtering, and model generation parameters.
- **Scalability**: Easily add new subjects or subsets without manual YAML creation.
- **Metadata Preservation**: Scripts can inject subject-specific descriptions, labels, or formatting directly into the YAML.

Sources: [lm_eval/tasks/bbh/_generate_configs.py:1-80](), [lm_eval/tasks/mmlu/_generate_configs.py:1-159]()

---

## Common Usage Pattern

### Workflow Diagram: Natural Language to Code Entity Space

The following diagram bridges the conceptual requirement for a benchmark suite (like BBH) to the specific code entities involved in generating its configurations.

Title: BBH Configuration Generation Workflow
```mermaid
graph TB
    subgraph "Natural Language Space (Benchmark Requirements)"
        Req[""I need 27 BBH tasks with Chain-of-Thought prompts""]
    end

    subgraph "Code Entity Space (lm-evaluation-harness)"
        BaseYAML[""_cot_fewshot_template_yaml (Base Template)""]
        Script[""_generate_configs.py (Logic script)""]
        ExternalData[""suzgunmirac/BIG-Bench-Hard (External Prompt Data)""]
        
        Script -- "1. Reads" --> BaseYAML
        Script -- "2. Fetches" --> ExternalData
        
        subgraph "Output YAMLs"
            Task1[""bbh_cot_fewshot_boolean_expressions.yaml""]
            Task2[""bbh_cot_fewshot_causal_judgement.yaml""]
            Group[""_bbh.yaml (Group Config)""]
        end
        
        Script -- "3. Dumps" --> Task1
        Script -- "3. Dumps" --> Task2
        Script -- "4. Dumps" --> Group
    end

    Req --> Script
    
    Task1 -. "include" .-> BaseYAML
    Task2 -. "include" .-> BaseYAML
```
Sources: [lm_eval/tasks/bbh/_generate_configs.py:1-80](), [lm_eval/tasks/bbh/cot_fewshot/_cot_fewshot_template_yaml:1-28]()

---

## Script Structure

### Standard Components

All configuration generation scripts follow a common pattern with these components:

| Component | Purpose | Example |
|-----------|---------|---------|
| **SUBJECTS Dictionary** | Maps subset IDs to categories or display names. | [lm_eval/tasks/mmlu/_generate_configs.py:17-75]() |
| **parse_args()** | Defines CLI arguments for script configuration (base path, save path, prefixes). | [lm_eval/tasks/bbh/_generate_configs.py:15-22]() |
| **Base YAML Loading** | Reads the template configuration to use as a base. | [lm_eval/tasks/mmlu/_generate_configs.py:92-94]() |
| **Loop Over Subjects** | Iterates through subsets to generate individual configs. | [lm_eval/tasks/mmlu/_generate_configs.py:103-133]() |
| **YAML Generation** | Creates individual task YAML files using the `include` directive. | [lm_eval/tasks/bbh/_generate_configs.py:63-80]() |
| **Group Generation** | Creates a group config bundling all generated tasks. | [lm_eval/tasks/mmlu/_generate_configs.py:148-159]() |

### Data Flow Diagram

Title: Configuration Script Data Flow
```mermaid
sequenceDiagram
    participant CLI as "python _generate_configs.py"
    participant Script as "Script Logic"
    participant Template as "Template YAML"
    participant FS as "File System"

    CLI->>Script: Provide --base_yaml_path
    Script->>Template: yaml.full_load()
    Template-->>Script: base_yaml_dict
    
    loop For each Subject/Subset
        Script->>Script: Build task_dict with include base_yaml_name
        Script->>Script: Customize task, dataset_name, description
        Script->>FS: yaml.dump(task_dict, file_path)
    end
    
    Script->>FS: Write group config (e.g., _mmlu.yaml)
```
Sources: [lm_eval/tasks/mmlu/_generate_configs.py:89-159](), [lm_eval/tasks/bbh/_generate_configs.py:26-80]()

---

## Detailed Example: MMLU

The MMLU (Massive Multitask Language Understanding) benchmark demonstrates the full pattern by categorizing subjects into broader groups (STEM, Humanities, etc.).

### Subject Mapping
The script defines a `SUBJECTS` dictionary mapping specific topics to their parent categories:
```python
SUBJECTS = {
    "abstract_algebra": "stem",
    "anatomy": "stem",
    "business_ethics": "other",
    # ...
}
```
Sources: [lm_eval/tasks/mmlu/_generate_configs.py:17-75]()

### Task Generation Logic
For each subject, the script generates a minimal YAML that inherits from a base template (like `_default_template_yaml`).

```python
yaml_dict = {
    "include": base_yaml_name,
    "tag": f"mmlu_{args.task_prefix}_{category}"
    if args.task_prefix != ""
    else f"mmlu_{category}",
    "task": f"mmlu_{args.task_prefix}_{subject}"
    if args.task_prefix != ""
    else f"mmlu_{subject}",
    "task_alias": subject.replace("_", " "),
    "dataset_name": subject,
    "description": description,
}
```
Sources: [lm_eval/tasks/mmlu/_generate_configs.py:112-123]()

### Grouping and Aggregation
The script also creates a top-level group YAML (e.g., `mmlu.yaml`) that lists all sub-categories, allowing users to run the entire suite with one command.
```python
with open(file_save_path, "w", encoding="utf-8") as yaml_file:
    yaml.dump(
        {
            "group": f"mmlu_{args.task_prefix}"
            if args.task_prefix != ""
            else "mmlu",
            "task": mmlu_subcategories,
        },
        yaml_file,
        indent=4,
        default_flow_style=False,
    )
```
Sources: [lm_eval/tasks/mmlu/_generate_configs.py:148-159]()

---

## Variant Patterns

### External Prompt Injection (BBH)
The BIG-Bench Hard (BBH) script fetches Chain-of-Thought (CoT) prompts from an external GitHub repository and injects them into the `doc_to_text` field of the generated YAMLs.

```python
resp = requests.get(
    f"https://raw.githubusercontent.com/suzgunmirac/BIG-Bench-Hard/main/cot-prompts/{task}.txt"
).content.decode("utf-8")
prompt = resp.split("\n-----\n")[-1]
description, *few_shot = prompt.split("\n\n")
# ...
doc_to_text = prefix_doc_to_text + base_doc_to_text
```
Sources: [lm_eval/tasks/bbh/_generate_configs.py:38-59]()

### Specialized Templates
Templates are often stored with an underscore prefix (e.g., `_default_template_yaml`) to indicate they are not intended to be run directly as tasks but serve as parents for generated files.

- **Multiple Choice Template:** Uses `output_type: multiple_choice` [lm_eval/tasks/mmlu/default/_default_template_yaml:6]().
- **Generative CoT Template:** Uses `output_type: generate_until` and complex regex filters [lm_eval/tasks/mmlu/flan_cot_fewshot/_mmlu_flan_cot_fewshot_template_yaml:6-14]().
- **Few-shot SAMPLER:** Templates like MMLU's default use `fewshot_config` with `sampler: first_n` [lm_eval/tasks/mmlu/default/_default_template_yaml:4-5]().

Sources: [lm_eval/tasks/mmlu/default/_default_template_yaml:1-15](), [lm_eval/tasks/mmlu/flan_cot_fewshot/_mmlu_flan_cot_fewshot_template_yaml:1-28]()

---

## Creating Your Own Generation Script

### Recommended Template Structure

When implementing a new `_generate_configs.py`, follow this structure:

1. **Define Subsets:** Create a list or dictionary of the dataset's sub-components.
2. **Argparse:** Support `--base_yaml_path` and `--save_prefix_path` via `parse_args()` [lm_eval/tasks/bbh/_generate_configs.py:15-22]().
3. **Template Load:** Use `yaml.full_load` on the template file [lm_eval/tasks/bbh/_generate_configs.py:30-31]().
4. **The Loop:**
   - Create a dictionary with the `include` key pointing to the template filename.
   - Override `task`, `dataset_name`, and `description`.
   - Write to disk using `yaml.dump`.
5. **Group Config:** Optionally write a group YAML listing all generated tasks.

Sources: [lm_eval/tasks/bbh/_generate_configs.py:15-80](), [lm_eval/tasks/mmlu/_generate_configs.py:78-159]()

---

## Best Practices

- **Use `include`:** Never duplicate the entire template content in the generated script. Use the `include` directive so that updates to the template (like fixing a metric name) automatically apply to all generated tasks [lm_eval/tasks/bbh/_generate_configs.py:64]().
- **Standard Naming:** Prefix the script with an underscore (`_generate_configs.py`) to prevent the task manager from attempting to load it as a configuration file.
- **Tqdm Integration:** Use `tqdm` to show progress when generating large suites like MMLU [lm_eval/tasks/mmlu/_generate_configs.py:103]().
- **Preserve Formatting:** Use `allow_unicode=True` and `default_style='"'` in `yaml.dump` to ensure generated YAMLs are readable and handle non-English characters correctly [lm_eval/tasks/bbh/_generate_configs.py:78-79]().
- **Handle Custom Metrics:** For tasks requiring external APIs (like `realtoxicityprompts`), ensure the `process_results` field correctly points to the required function via the `!function` directive [lm_eval/tasks/realtoxicityprompts/realtoxicityprompts.yaml:7]().

Sources: [lm_eval/tasks/bbh/_generate_configs.py:73-80](), [lm_eval/tasks/mmlu/_generate_configs.py:127-133](), [lm_eval/tasks/realtoxicityprompts/metric.py:12-21]()

---

# Page: Custom Python Tasks

# Custom Python Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/tasks/aclue/README.md](lm_eval/tasks/aclue/README.md)
- [lm_eval/tasks/eq_bench/README.md](lm_eval/tasks/eq_bench/README.md)
- [lm_eval/tasks/eq_bench/default.yaml](lm_eval/tasks/eq_bench/default.yaml)
- [lm_eval/tasks/eq_bench/utils.py](lm_eval/tasks/eq_bench/utils.py)
- [lm_eval/tasks/fda/README.md](lm_eval/tasks/fda/README.md)
- [lm_eval/tasks/fda/fda.yaml](lm_eval/tasks/fda/fda.yaml)
- [lm_eval/tasks/fda/task.py](lm_eval/tasks/fda/task.py)
- [lm_eval/tasks/ifeval/README.md](lm_eval/tasks/ifeval/README.md)
- [lm_eval/tasks/ifeval/ifeval.yaml](lm_eval/tasks/ifeval/ifeval.yaml)
- [lm_eval/tasks/ifeval/instructions.py](lm_eval/tasks/ifeval/instructions.py)
- [lm_eval/tasks/ifeval/instructions_registry.py](lm_eval/tasks/ifeval/instructions_registry.py)
- [lm_eval/tasks/ifeval/instructions_util.py](lm_eval/tasks/ifeval/instructions_util.py)
- [lm_eval/tasks/ifeval/utils.py](lm_eval/tasks/ifeval/utils.py)
- [lm_eval/tasks/leaderboard/ifeval/ifeval.yaml](lm_eval/tasks/leaderboard/ifeval/ifeval.yaml)
- [lm_eval/tasks/leaderboard/ifeval/instructions.py](lm_eval/tasks/leaderboard/ifeval/instructions.py)
- [lm_eval/tasks/leaderboard/ifeval/instructions_util.py](lm_eval/tasks/leaderboard/ifeval/instructions_util.py)
- [lm_eval/tasks/leaderboard/musr/utils.py](lm_eval/tasks/leaderboard/musr/utils.py)
- [lm_eval/tasks/scrolls/README.md](lm_eval/tasks/scrolls/README.md)
- [lm_eval/tasks/scrolls/task.py](lm_eval/tasks/scrolls/task.py)
- [lm_eval/tasks/squad_completion/README.md](lm_eval/tasks/squad_completion/README.md)
- [lm_eval/tasks/squad_completion/squad_completion.yaml](lm_eval/tasks/squad_completion/squad_completion.yaml)
- [lm_eval/tasks/squad_completion/task.py](lm_eval/tasks/squad_completion/task.py)
- [lm_eval/tasks/squadv2/README.md](lm_eval/tasks/squadv2/README.md)
- [lm_eval/tasks/squadv2/task.py](lm_eval/tasks/squadv2/task.py)
- [lm_eval/tasks/swde/README.md](lm_eval/tasks/swde/README.md)
- [lm_eval/tasks/swde/swde.yaml](lm_eval/tasks/swde/swde.yaml)
- [lm_eval/tasks/swde/task.py](lm_eval/tasks/swde/task.py)
- [lm_eval/tasks/tmmluplus/default/_generate_configs.py](lm_eval/tasks/tmmluplus/default/_generate_configs.py)

</details>



This page details how to implement evaluation tasks using custom Python classes that extend beyond the capabilities of declarative YAML-based task definitions. For standard task configuration using YAML files, see [YAML Task Configuration](#3.1). For document preprocessing functions referenced in YAML, see [Document Processing and Templates](#3.2).

## Purpose and Scope

While YAML-based task configuration handles standard evaluation workflows, complex benchmarks require procedural logic that cannot be expressed purely through configuration keys. Custom Python tasks enable:

- **Complex request generation**: Generating multiple request types per document (e.g., combining `generate_until` and `loglikelihood` as implemented in [lm_eval/tasks/squadv2/task.py:108-137]()).
- **Sophisticated post-processing**: Multi-step parsing and evaluation of model outputs (e.g., SQuAD metrics [lm_eval/tasks/squadv2/task.py:39-49]()).
- **Dynamic data processing & pruning**: Filtering samples based on multi-tokenizer length limits [lm_eval/tasks/scrolls/task.py:185-213]() or custom zip-file downloading [lm_eval/tasks/scrolls/task.py:170-184]()).
- **State management**: Custom state maintenance across document iterations [lm_eval/tasks/scrolls/task.py:128-132]()).

Sources: [lm_eval/tasks/squadv2/task.py:39-137](), [lm_eval/tasks/scrolls/task.py:128-213]()

## Task Class Architecture

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +TaskConfig config
        +build_all_requests() list~Instance~
        +fewshot_context(doc, num_fewshot) str
        +construct_requests(doc, ctx) list~Instance~
        +process_results(doc, results) dict
        +aggregation() dict
        +higher_is_better() dict
        +doc_to_text(doc) str
        +doc_to_target(doc) Union~str,int~
    }
    
    class ConfigurableTask {
        +TaskConfig config
        -_process_doc(doc) dict
        +download()
    }
    
    class _SCROLLSTask {
        +VERSION int
        +DATASET_PATH str
        +__init__(config)
        +training_docs() Dataset
        +validation_docs() Dataset
        +download()
        +prune()
    }
    
    class SQuAD2 {
        +VERSION int
        +DATASET_PATH str
        +construct_requests(doc, ctx) list~Instance~
        +process_results(doc, results) dict
        +aggregation() dict
    }
    
    Task <|-- ConfigurableTask
    ConfigurableTask <|-- _SCROLLSTask
    ConfigurableTask <|-- SQuAD2
    _SCROLLSTask ..> Instance : creates
    SQuAD2 ..> Instance : creates
```
**Diagram: Task Class Hierarchy**

The abstract base class `Task` defines the foundational evaluation interface. `ConfigurableTask` extends `Task` to load configuration parameters dynamically from YAML files [lm_eval/api/task.py:14](). Custom Python task implementations (such as `_SCROLLSTask` in [lm_eval/tasks/scrolls/task.py:116](), and `SQuAD2` in [lm_eval/tasks/squadv2/task.py:52]()) inherit from `ConfigurableTask` to combine YAML configuration loading with custom procedural methods.

Sources: [lm_eval/api/task.py:14](), [lm_eval/tasks/scrolls/task.py:116](), [lm_eval/tasks/squadv2/task.py:52]()

## Request Generation and Execution Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        Doc["Raw Document Text"]
        FewShotPrompt["Few-Shot Context String (ctx)"]
        ModelOutput["Generated Model Responses / Logprobs"]
        FinalMetric["Aggregated Task Scores"]
    end

    subgraph "Code Entity Space"
        TaskSubclass["ConfigurableTask subclass (e.g., SQuAD2)"]
        DocToTextMethod["doc_to_text(doc)"]
        ConstructReqsMethod["construct_requests(doc, ctx)"]
        InstanceObj["Instance object"]
        ProcessResultsMethod["process_results(doc, results)"]
        AggMethod["aggregation()"]
    end

    Doc --> TaskSubclass
    TaskSubclass --> DocToTextMethod
    DocToTextMethod --> FewShotPrompt
    FewShotPrompt --> ConstructReqsMethod
    ConstructReqsMethod --> InstanceObj
    InstanceObj --> ModelOutput
    ModelOutput --> ProcessResultsMethod
    ProcessResultsMethod --> FinalMetric
    AggMethod --> FinalMetric

    style DocToTextMethod fill:none
    style ConstructReqsMethod fill:none
    style ProcessResultsMethod fill:none
    style AggMethod fill:none
```
**Diagram: Natural Language to Code Entity Mapping for Tasks**

The execution flow bridges natural language prompts into programmatic `Instance` request objects via `construct_requests` [lm_eval/tasks/squadv2/task.py:108-137]() and evaluates responses back into numerical scores via `process_results` [lm_eval/tasks/squadv2/task.py:139-195]() and `aggregation` [lm_eval/tasks/squadv2/task.py:197-205]().

Sources: [lm_eval/tasks/squadv2/task.py:108-205](), [lm_eval/api/instance.py:12-25]()

## Core Methods Reference

Custom Python tasks override specific methods on `ConfigurableTask` to implement specialized workflows:

| Method | Role | Reference Implementation |
|--------|------|--------------------------|
| `construct_requests(doc, ctx, **kwargs)` | Constructs and returns a list of `Instance` objects representing model evaluation queries. | [lm_eval/tasks/squadv2/task.py:108-137]() |
| `process_results(doc, results)` | Transforms raw model outputs for a single document into a dictionary of submetric evaluations. | [lm_eval/tasks/squadv2/task.py:139-195]() |
| `aggregation()` | Defines mapping from submetric names to aggregation functions (e.g., `np.mean`). | [lm_eval/tasks/squadv2/task.py:197-205](), [lm_eval/tasks/squad_completion/task.py:77-85]() |
| `higher_is_better()` | Specifies whether higher metric values are optimal for each submetric. | [lm_eval/tasks/squad_completion/task.py:87-95]() |
| `download()` | Implements custom dataset retrieval, loading from external sources or archives. | [lm_eval/tasks/scrolls/task.py:170-184]() |

Sources: [lm_eval/tasks/squadv2/task.py:108-205](), [lm_eval/tasks/squad_completion/task.py:77-95](), [lm_eval/tasks/scrolls/task.py:170-184]()

## Advanced Custom Patterns

### Hybrid Generation and Loglikelihood Requests

Certain tasks evaluate both generative capabilities and token probabilities for the same document. For instance, `SQuAD2` issues both a `generate_until` request and a `loglikelihood` request for the `"unanswerable"` continuation [lm_eval/tasks/squadv2/task.py:122-137]() and computes `no_answer_probability` by exponentiating the log probability [lm_eval/tasks/squadv2/task.py:150-152]().

Sources: [lm_eval/tasks/squadv2/task.py:122-152]()

### Dataset Pruning and Custom Data Loading

The `_SCROLLSTask` base class showcases advanced dataset handling by downloading custom zip archives [lm_eval/tasks/scrolls/task.py:170-184]() and applying tokenizer-based pruning to remove samples exceeding maximum sequence lengths [lm_eval/tasks/scrolls/task.py:185-201]().

Sources: [lm_eval/tasks/scrolls/task.py:170-201]()

## Integration with TaskManager

```mermaid
sequenceDiagram
    participant CLI as lm-eval CLI
    participant TM as TaskManager
    participant TC as ConfigurableTask Subclass
    participant LM as Model Backend

    CLI->>TM: load(task_name)
    TM->>TM: Discover YAML and Python module
    TM->>TC: Instantiate Task Class (config)
    CLI->>TC: build_all_requests()
    TC->>LM: Evaluation Requests (Instance)
    LM-->>TC: Model Results
    TC->>TC: process_results(doc, results)
```
**Diagram: Task Execution Lifecycle**

The `TaskManager` dynamically discovers task configurations and maps them to their corresponding Python task implementations [lm_eval/tasks/scrolls/task.py:116-129](). Once instantiated, the harness executes request building and output processing through the lifecycle shown above.

Sources: [lm_eval/tasks/scrolls/task.py:116-129]()

## Best Practices for Custom Tasks

1. **Inherit from `ConfigurableTask`**: Ensure your class inherits from `ConfigurableTask` to retain seamless integration with YAML configurations [lm_eval/tasks/squadv2/task.py:52]() and metadata management [lm_eval/tasks/squadv2/task.py:58]().
2. **Isolate Preprocessing**: If only data cleaning requires complex code, consider using YAML with a `process_docs: !function` directive rather than writing an entire custom task class [lm_eval/tasks/ifeval/ifeval.yaml:14]().
3. **Handle Distributed Ranks Appropriately**: Ensure dataset downloading and heavy resource allocation (such as NLTK resource downloads or tokenizer pruning) check for local rank zero (`LOCAL_RANK == "0"`) to prevent race conditions in multi-GPU or distributed environments [lm_eval/tasks/ifeval/instructions_util.py:33-50]().

Sources: [lm_eval/tasks/squadv2/task.py:52-58](), [lm_eval/tasks/ifeval/ifeval.yaml:14](), [lm_eval/tasks/ifeval/instructions_util.py:33-50]()

---

# Page: Model Backends

# Model Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/api/model.py](lm_eval/api/model.py)
- [lm_eval/models/hf_audiolm.py](lm_eval/models/hf_audiolm.py)
- [lm_eval/models/hf_vlms.py](lm_eval/models/hf_vlms.py)
- [lm_eval/models/huggingface.py](lm_eval/models/huggingface.py)
- [lm_eval/models/mamba_lm.py](lm_eval/models/mamba_lm.py)
- [lm_eval/models/mistral3.py](lm_eval/models/mistral3.py)
- [lm_eval/models/nemo_lm.py](lm_eval/models/nemo_lm.py)
- [lm_eval/models/neuron_optimum.py](lm_eval/models/neuron_optimum.py)
- [lm_eval/models/optimum_ipex.py](lm_eval/models/optimum_ipex.py)
- [lm_eval/models/optimum_lm.py](lm_eval/models/optimum_lm.py)
- [lm_eval/models/utils.py](lm_eval/models/utils.py)
- [lm_eval/models/utils_hf.py](lm_eval/models/utils_hf.py)
- [lm_eval/models/vllm_causallms.py](lm_eval/models/vllm_causallms.py)
- [lm_eval/models/vllm_vlms.py](lm_eval/models/vllm_vlms.py)
- [lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py](lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py)
- [scripts/model_comparator.py](scripts/model_comparator.py)
- [tests/models/test_bos_handling.py](tests/models/test_bos_handling.py)
- [tests/models/test_max_length.py](tests/models/test_max_length.py)
- [tests/models/test_openvino.py](tests/models/test_openvino.py)
- [tests/models/test_vllm_context_length.py](tests/models/test_vllm_context_length.py)

</details>



The `lm-evaluation-harness` provides a unified interface for evaluating language models across diverse backends including local models (`HFLM`, `VLLM`, `SGLang`), API services (OpenAI, Anthropic), and specialized hardware backends (AWS Inferentia, Intel OpenVINO, IPEX). The system abstracts model-specific implementation details behind a common `LM` interface while supporting advanced features like multimodal evaluation, quantization, and distributed inference.

This page documents all supported model backends, their installation, and key capabilities at a high level. For detailed technical specifications, initialization parameters, and advanced features, refer to the respective child pages. For the base model interface architecture, see [Model Interface](#2.4). For task configuration details, see [Task Configuration](#3).

## Installation

Model backends must be installed separately from the core evaluation framework using optional dependency extras defined in `pyproject.toml` [pyproject.toml:52-74]():

**HuggingFace Transformers:**
```bash
pip install "lm_eval[hf]"
```

**vLLM (high-throughput inference):**
```bash
pip install "lm_eval[vllm]"
```

**API-based models (OpenAI, Anthropic, LiteLLM):**
```bash
pip install "lm_eval[api]"
```

**Intel optimizations:**
```bash
pip install "lm_eval[ipex]"  # or "lm_eval[optimum]" for OpenVINO
```

Multiple backends can be installed together in a single command:
```bash
pip install "lm_eval[hf,vllm,api]"
```

Sources: [pyproject.toml:52-74]()

## Model Interface Architecture

The model system implements a hierarchical interface rooted in the abstract base class `LM` [lm_eval/api/model.py:25]() and extended by `TemplateLM` [lm_eval/api/model.py:29](). All concrete backends implement three core evaluation operations: `loglikelihood`, `loglikelihood_rolling`, and `generate_until` [lm_eval/api/model.py:40-111]().

Title: Model Interface Hierarchy Class Diagram
```mermaid
classDiagram
    class LM {
        <<abstract>>
        +loglikelihood(requests) list[tuple[float, bool]]
        +loglikelihood_rolling(requests) list[float] 
        +generate_until(requests) list[str]
        +apply_chat_template(chat_history) str
        +_rank int
        +_world_size int
    }
    
    class TemplateLM {
        <<abstract>>
        +eot_token_id int
        +prefix_token_id int
        +tok_encode(string) list[int]
        +_loglikelihood_tokens(requests) list[tuple[float, bool]]
        +_encode_pair(context, continuation) tuple[list[int], list[int]]
    }
    
    class HFLM {
        +AUTO_MODEL_CLASS
        +model PreTrainedModel
        +tokenizer PreTrainedTokenizer
        +batch_size int
    }
    
    class VLLM {
        +model LLM
        +model_args dict
        +data_parallel_size int
        +tensor_parallel_size int
    }
    
    class TemplateAPI {
        +base_url str
        +tokenizer_backend str
        +model_call(messages) dict
    }

    LM <|-- TemplateLM
    TemplateLM <|-- HFLM
    TemplateLM <|-- VLLM  
    TemplateLM <|-- TemplateAPI
```
Sources: [lm_eval/api/model.py:25-130](), [lm_eval/models/huggingface.py:61-67](), [lm_eval/models/vllm_causallms.py:58-61]()

**Core Evaluation Operations**

| Method | Input Signature | Purpose | Output Format |
|--------|-----------------|---------|---------------|
| `loglikelihood` | `Instance` with `(context, continuation)` | Compute log probability of a continuation given context | `(logprob: float, is_greedy: bool)` [lm_eval/api/model.py:40-54]() |
| `loglikelihood_rolling` | `Instance` with `(string,)` | Compute full sequence log-likelihood over rolling windows for perplexity [lm_eval/api/model.py:58-96]() | `logprob: float` [lm_eval/api/model.py:93]() |
| `generate_until` | `Instance` with `(context, gen_kwargs)` | Generate free-form text up to stopping criteria [lm_eval/api/model.py:100-111]() | `generated_text: str` [lm_eval/api/model.py:109]() |

Sources: [lm_eval/api/model.py:40-111]()

## Model Registration System

The framework discovers and instantiates models dynamically via a decorator registry system [lm_eval/api/registry.py:65-78](). The `@register_model` decorator maps string identifiers (such as `"hf"`, `"vllm"`, or `"openvino"`) to concrete model classes [lm_eval/models/huggingface.py:61](), [lm_eval/models/vllm_causallms.py:58](), [lm_eval/models/optimum_lm.py:13]().

Title: Model Registration and Instantiation Flow
```mermaid
flowchart TD
    RegisterModel["register_model('hf', 'huggingface')"] --> ModelRegistry["MODEL_REGISTRY"]
    RegisterModelVLLM["register_model('vllm')"] --> ModelRegistry
    
    CLI["CLI: --model hf"] --> GetModel["get_model()"]
    
    GetModel --> Lookup["MODEL_REGISTRY[model_name]"]
    Lookup --> ModelClass["HFLM Class"]
    
    ModelClass --> CreateArgString["create_from_arg_string()"]
    ModelClass --> CreateArgObj["create_from_arg_obj()"] 
    
    CreateArgString --> ModelInstance["HFLM Instance"]
    CreateArgObj --> ModelInstance
```
Sources: [lm_eval/api/model.py:131-169](), [lm_eval/api/registry.py:65-78]()

## Hugging Face Models (HFLM)

The `HFLM` class (`hf`, `hf-auto`, `huggingface`) serves as the primary wrapper for Hugging Face `transformers` models, supporting both `AutoModelForCausalLM` and `AutoModelForSeq2SeqLM` architectures [lm_eval/models/huggingface.py:61-67](). It handles multi-GPU data parallelism via HF Accelerate [lm_eval/models/huggingface.py:66](), quantization integrations (`AutoGPTQ`, `GPTQModel`, GGUF) [lm_eval/models/huggingface.py:107-109](), PEFT adapters, and delta weight merging [lm_eval/models/huggingface.py:105-106]().

For detailed configuration options, device placement, memory management, and parallelization, see [Hugging Face Models (HFLM)](#4.1).

Sources: [lm_eval/models/huggingface.py:61-116]()

## vLLM Backend

The `VLLM` class (`vllm`) integrates the vLLM high-throughput inference engine into the evaluation harness [lm_eval/models/vllm_causallms.py:58-59](). It leverages continuous batching, paged attention, and customizable tensor parallelism (`tensor_parallel_size`) alongside Ray-based data parallelism (`data_parallel_size`) [lm_eval/models/vllm_causallms.py:74,82]().

For details on vLLM integration specifics, sequence length configuration, and LoRA request routing, see [vLLM Backend](#4.2).

Sources: [lm_eval/models/vllm_causallms.py:58-92]()

## API-based Models

API-based models use the `TemplateAPI` base class and dedicated subclasses to communicate with hosted inference endpoints such as OpenAI, Anthropic, LiteLLM, TextSynth, and IBM WatsonX. These backends handle HTTP request formatting, rate-limiting with exponential backoff, and asynchronous payload chunking.

For instructions on configuring endpoint URLs, custom headers, and API keys, see [API-based Models](#4.3).

Sources: [lm_eval/api/model.py:25-30]()

## Multimodal Models

Vision and audio-language models are supported through dedicated multimodal wrappers. `HFMultimodalLM` (`hf-multimodal`) interfaces with Transformers-based image-text models using `AutoModelForImageTextToText` [lm_eval/models/hf_vlms.py:29-35](), while `VLLM_VLM` (`vllm-vlm`) provides high-throughput multimodal evaluation via vLLM [lm_eval/models/vllm_vlms.py:32-33]().

For details on image preprocessing, pixel limits, interleaving rules, and audio support, see [Multimodal Models](#4.4).

Sources: [lm_eval/models/hf_vlms.py:29-37](), [lm_eval/models/vllm_vlms.py:32-35]()

## Specialized Backends

The harness includes specialized backends tailored for hardware accelerators and alternative architectures:
- **Neuron** (`neuronx`): Optimized for AWS Inferentia/Trainium instances using `optimum-neuron` [lm_eval/models/neuron_optimum.py:125-131]().
- **OpenVINO** (`openvino`): Accelerated CPU/GPU execution via Intel Optimum [lm_eval/models/optimum_lm.py:13-18]().
- **Mamba** (`mamba_ssm`): Support for state-space sequence models [lm_eval/models/mamba_lm.py:9-10]().
- **SGLang**, **IPEX**, **Megatron**, **NeMo**, and **ONNX Runtime**.

For architecture-specific configuration parameters and setup guides, see [Specialized Backends](#4.5).

Sources: [lm_eval/models/neuron_optimum.py:125-131](), [lm_eval/models/optimum_lm.py:13-18](), [lm_eval/models/mamba_lm.py:9-10]()

## BOS Token Handling and Tokenization

Different model families exhibit varying behaviors regarding start-of-sentence (BOS) token injection and prefix detection. The harness provides robust utilities (`add_bos_token`, `has_bos_prefix`) [lm_eval/models/utils.py:38]() to ensure consistent prompt tokenization across huggingface tokenizers, custom vocabularies, and steered adapters.

For details on automatic BOS prefix detection, tokenizer backend configurations, and adapter patterns, see [BOS Token Handling and Tokenization](#4.6).

Sources: [lm_eval/models/utils.py:38]()

---

# Page: Hugging Face Models (HFLM)

# Hugging Face Models (HFLM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/api/model.py](lm_eval/api/model.py)
- [lm_eval/models/hf_audiolm.py](lm_eval/models/hf_audiolm.py)
- [lm_eval/models/hf_vlms.py](lm_eval/models/hf_vlms.py)
- [lm_eval/models/huggingface.py](lm_eval/models/huggingface.py)
- [lm_eval/models/mamba_lm.py](lm_eval/models/mamba_lm.py)
- [lm_eval/models/mistral3.py](lm_eval/models/mistral3.py)
- [lm_eval/models/nemo_lm.py](lm_eval/models/nemo_lm.py)
- [lm_eval/models/neuron_optimum.py](lm_eval/models/neuron_optimum.py)
- [lm_eval/models/optimum_ipex.py](lm_eval/models/optimum_ipex.py)
- [lm_eval/models/optimum_lm.py](lm_eval/models/optimum_lm.py)
- [lm_eval/models/utils.py](lm_eval/models/utils.py)
- [lm_eval/models/utils_hf.py](lm_eval/models/utils_hf.py)
- [lm_eval/models/vllm_causallms.py](lm_eval/models/vllm_causallms.py)
- [lm_eval/models/vllm_vlms.py](lm_eval/models/vllm_vlms.py)
- [lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py](lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py)
- [scripts/model_comparator.py](scripts/model_comparator.py)
- [tests/models/test_bos_handling.py](tests/models/test_bos_handling.py)
- [tests/models/test_max_length.py](tests/models/test_max_length.py)
- [tests/models/test_openvino.py](tests/models/test_openvino.py)
- [tests/models/test_vllm_context_length.py](tests/models/test_vllm_context_length.py)

</details>



## Purpose and Scope

This document details the `HFLM` class implementation, which provides the primary integration point for Hugging Face Transformers models in `lm-evaluation-harness` [lm_eval/models/huggingface.py:61-67](). The implementation supports both autoregressive causal language models (`transformers.AutoModelForCausalLM`) and encoder-decoder models (`transformers.AutoModelForSeq2SeqLM`) [lm_eval/models/huggingface.py:63-65](). It includes comprehensive support for Accelerate-based parallelization [lm_eval/models/huggingface.py:66](), PEFT adapters [lm_eval/models/huggingface.py:105](), delta weight merging [lm_eval/models/huggingface.py:106](), various quantization backends [lm_eval/models/huggingface.py:107-109](), and specialized reasoning/thinking token handling [lm_eval/models/huggingface.py:112-113]().

Sources: [lm_eval/models/huggingface.py:61-116]()

---

## Class Hierarchy and Registration

The `HFLM` class inherits from `TemplateLM`, which in turn implements the abstract base class `LM` [lm_eval/api/model.py:25](), [lm_eval/models/huggingface.py:29-62](). It is registered in the model registry under multiple aliases: `"hf-auto"`, `"hf"`, and `"huggingface"` [lm_eval/models/huggingface.py:61]().

### Class Hierarchy Diagram

```mermaid
graph TD
    LM["LM (lm_eval.api.model.LM)"]
    TemplateLM["TemplateLM (lm_eval.api.model.TemplateLM)"]
    HFLM["HFLM (lm_eval.models.huggingface.HFLM)"]
    HFMultimodalLM["HFMultimodalLM (lm_eval.models.hf_vlms.HFMultimodalLM)"]
    MambaLMWrapper["MambaLMWrapper (lm_eval.models.mamba_lm.MambaLMWrapper)"]
    OptimumLM["OptimumLM (lm_eval.models.optimum_lm.OptimumLM)"]
    
    LM --> TemplateLM
    TemplateLM --> HFLM
    HFLM --> HFMultimodalLM
    HFLM --> MambaLMWrapper
    HFLM --> OptimumLM
    
    HFLM --> CoreMethods["Core Methods: loglikelihood(), generate_until(), loglikelihood_rolling()"]
    HFLM --> CoreProps["Properties: self.model, self.tokenizer, self._device, self.batch_size"]
```
Sources: [lm_eval/models/huggingface.py:29-67](), [lm_eval/api/model.py:25-30]()

### Backend Selection: Causal vs Seq2Seq

The `_get_backend()` method automatically inspects the model configuration or mapping tables (`MODEL_FOR_SEQ_TO_SEQ_CAUSAL_LM_MAPPING_NAMES` and `MODEL_FOR_CAUSAL_LM_MAPPING_NAMES`) to resolve whether the model expects a causal decoder-only or seq2seq encoder-decoder architecture [lm_eval/models/huggingface.py:23-26](), [lm_eval/models/huggingface.py:504-563]().

Sources: [lm_eval/models/huggingface.py:23-26](), [lm_eval/models/huggingface.py:504-563]()

---

## Initialization and Model Loading

The `HFLM.__init__()` method orchestrates configuration parsing, accelerator setup, tokenizer initialization, and model weight loading [lm_eval/models/huggingface.py:72-352]().

### Key Initialization Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `pretrained` | `str \| PreTrainedModel` | Hugging Face Hub ID, local directory path, or pre-initialized `PreTrainedModel` instance [lm_eval/models/huggingface.py:74](). |
| `backend` | `"default" \| "causal" \| "seq2seq"` | Manual override for model architecture class [lm_eval/models/huggingface.py:75](). |
| `parallelize` | `bool \| None` | Shards model across multiple GPUs using device mapping (`device_map="auto"`) [lm_eval/models/huggingface.py:98](). |
| `peft` | `str \| None` | Path or Hub ID for PEFT adapter weights [lm_eval/models/huggingface.py:105](). |
| `delta` | `str \| None` | Path or Hub ID for delta weights to merge [lm_eval/models/huggingface.py:106](). |
| `autogptq` | `bool \| str \| None` | Enables AutoGPTQ quantization backend [lm_eval/models/huggingface.py:107](). |
| `think_end_token` | `str \| int \| None` | Delimiter or token ID separating reasoning traces from final outputs [lm_eval/models/huggingface.py:112](). |

### Initialization Flow Diagram

```mermaid
flowchart TD
    Init["HFLM.__init__"] --> CheckPretrained["Check pretrained type"]
    CheckPretrained -->|"str"| SetupAccelerator["Accelerator() init"]
    CheckPretrained -->|"PreTrainedModel"| SkipLoad["Use existing model instance"]
    
    SetupAccelerator --> GetConfig["_get_config() via AutoConfig.from_pretrained"]
    GetConfig --> GetBackend["_get_backend() resolution"]
    GetBackend --> CreateTokenizer["_create_tokenizer()"]
    CreateTokenizer --> CreateModel["_create_model()"]
    
    CreateModel --> PEFTCheck["Check peft and delta kwargs"]
    PEFTCheck -->|peft| LoadPEFT["PeftModel.from_pretrained()"]
    PEFTCheck -->|delta| ApplyDelta["Apply delta weights"]
    
    LoadPEFT --> ConfigurePad["configure_pad_token()"]
    ApplyDelta --> ConfigurePad
    SkipLoad --> ConfigurePad
    ConfigurePad --> Ready["HFLM instance fully initialized"]
```
Sources: [lm_eval/models/huggingface.py:72-352](), [lm_eval/models/huggingface.py:690-739]()

---

## Accelerate and Parallelism

### Data Parallelism
`HFLM` integrates with `accelerate.Accelerator` to support multi-process evaluation across multiple GPUs [lm_eval/models/huggingface.py:13-18](), [lm_eval/models/huggingface.py:312-339](). When executed within an Accelerate environment, process rank and world size are automatically assigned.

### Model Parallelism (`parallelize=True`)
When `parallelize=True` is specified, `HFLM` invokes `_get_accelerate_args()` [lm_eval/models/huggingface.py:353-437](). This method computes memory limits via `accelerate.utils.get_max_memory()` [lm_eval/models/huggingface.py:18]() and configures `device_map="auto"`, allowing large models to shard automatically across available hardware with optional CPU offloading.

Sources: [lm_eval/models/huggingface.py:13-18](), [lm_eval/models/huggingface.py:312-437]()

---

## PEFT, Delta Weights, and Quantization

### PEFT Adapters
Parameter-Efficient Fine-Tuning (PEFT) adapters are loaded via the `peft` argument using `peft.PeftModel.from_pretrained()` [lm_eval/models/huggingface.py:105](), [lm_eval/models/huggingface.py:690-715](). If new special tokens are introduced by the adapter, `HFLM` automatically resizes token embeddings.

### Delta Weights
For models distributed as weight deltas relative to a base model (e.g., early instruction-tuned checkpoints), the `delta` parameter downloads and adds delta weight tensors directly to the base model parameters in-place [lm_eval/models/huggingface.py:106](), [lm_eval/models/huggingface.py:716-739]().

### Quantization Backends
`HFLM` supports several quantization integrations:
- **BitsAndBytes**: Configured via `load_in_4bit` or `load_in_8bit` arguments passed during model loading [lm_eval/models/huggingface.py:630-635]().
- **AutoGPTQ**: Enabled via the `autogptq` parameter using `AutoGPTQForCausalLM` [lm_eval/models/huggingface.py:107](), [lm_eval/models/huggingface.py:653-670]().
- **GPTQModel**: Enabled via the `gptqmodel` flag for optimized GPTQ execution [lm_eval/models/huggingface.py:108](), [lm_eval/models/huggingface.py:672-683]().

Sources: [lm_eval/models/huggingface.py:105-109](), [lm_eval/models/huggingface.py:630-739]()

---

## Specialized Reasoning Models and Thinking Tokens

`HFLM` provides built-in mechanisms for reasoning models (e.g., models generating explicit thinking or chain-of-thought tokens before final answers) [lm_eval/models/huggingface.py:112-113]().

### `think_end_token` Handling
When `think_end_token` or `enable_thinking` is configured:
1. Generation runs via `_model_generate()` [lm_eval/models/huggingface.py:1469]().
2. The generated output string is scanned for the specified `think_end_token` [lm_eval/models/huggingface.py:1499-1508]().
3. The internal post-processor strips the reasoning trace and returns only the continuation text following the marker [lm_eval/models/huggingface.py:1508]().

Note that loglikelihood evaluations are explicitly restricted when `enable_thinking=True`, as scoring continuation likelihoods without the reasoning trace is generally invalid [lm_eval/models/huggingface.py:869-881]().

Sources: [lm_eval/models/huggingface.py:112-113](), [lm_eval/models/huggingface.py:869-881](), [lm_eval/models/huggingface.py:1469-1508]()

---

## Core Methods and Data Flow

`HFLM` implements the required `TemplateLM` evaluation methods to process requests from tasks [lm_eval/models/huggingface.py:62]().

### Core Execution Flow Diagram

```mermaid
sequenceDiagram
    participant Evaluator as Evaluator
    participant Model as HFLM
    participant Collator as Collator
    participant HFModel as PreTrainedModel
    
    Evaluator->>Model: loglikelihood(requests) / generate_until(requests)
    Model->>Collator: Group and batch requests by length
    loop Batch Iteration
        Collator->>Model: Yield batched Instance items
        Model->>Model: pad_and_concat() / encode tensors
        Model->>HFModel: forward() or generate()
        HFModel->>Model: Return logits or token IDs
        Model->>Model: tok_decode() / stop_sequences_criteria()
    end
    Model->>Evaluator: Return scores or generated strings
```
Sources: [lm_eval/models/huggingface.py:904-911](), [lm_eval/models/huggingface.py:1145-1209](), [lm_eval/models/huggingface.py:1386-1446]()

### Method Summaries
- `loglikelihood(requests)`: Computes token-level log-probabilities for evaluating continuations against contexts, using `Collator` for sequence length batching [lm_eval/models/huggingface.py:34](), [lm_eval/models/huggingface.py:904-911]().
- `generate_until(requests)`: Performs greedy generation using `stop_sequences_criteria` to halt at user-defined stop strings [lm_eval/models/huggingface.py:47](), [lm_eval/models/huggingface.py:1386-1446]().
- `loglikelihood_rolling(requests)`: Evaluates perplexity across sliding context windows without truncation [lm_eval/models/huggingface.py:1145-1209]().

Sources: [lm_eval/models/huggingface.py:34](), [lm_eval/models/huggingface.py:47](), [lm_eval/models/huggingface.py:904-911](), [lm_eval/models/huggingface.py:1145-1209](), [lm_eval/models/huggingface.py:1386-1446]()

---

# Page: vLLM Backend

# vLLM Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/api/model.py](lm_eval/api/model.py)
- [lm_eval/models/hf_audiolm.py](lm_eval/models/hf_audiolm.py)
- [lm_eval/models/hf_vlms.py](lm_eval/models/hf_vlms.py)
- [lm_eval/models/huggingface.py](lm_eval/models/huggingface.py)
- [lm_eval/models/mamba_lm.py](lm_eval/models/mamba_lm.py)
- [lm_eval/models/mistral3.py](lm_eval/models/mistral3.py)
- [lm_eval/models/nemo_lm.py](lm_eval/models/nemo_lm.py)
- [lm_eval/models/neuron_optimum.py](lm_eval/models/neuron_optimum.py)
- [lm_eval/models/optimum_ipex.py](lm_eval/models/optimum_ipex.py)
- [lm_eval/models/optimum_lm.py](lm_eval/models/optimum_lm.py)
- [lm_eval/models/utils.py](lm_eval/models/utils.py)
- [lm_eval/models/utils_hf.py](lm_eval/models/utils_hf.py)
- [lm_eval/models/vllm_causallms.py](lm_eval/models/vllm_causallms.py)
- [lm_eval/models/vllm_vlms.py](lm_eval/models/vllm_vlms.py)
- [lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py](lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py)
- [scripts/model_comparator.py](scripts/model_comparator.py)
- [tests/models/test_bos_handling.py](tests/models/test_bos_handling.py)
- [tests/models/test_max_length.py](tests/models/test_max_length.py)
- [tests/models/test_openvino.py](tests/models/test_openvino.py)
- [tests/models/test_vllm_context_length.py](tests/models/test_vllm_context_length.py)

</details>



The vLLM backend provides high-performance inference for language model evaluation using the [vLLM](https://github.com/vllm-project/vllm) engine. This backend is optimized for throughput via continuous batching, paged attention, and efficient parallelization strategies.

**Scope**: This page covers the text-only vLLM backend (`vllm`) registered model. For multimodal (vision-language) models using vLLM, see [Multimodal Models](#4.4). For the standard HuggingFace Transformers backend, see [Hugging Face Models (HFLM)](#4.1).

---

## Architecture Overview

The vLLM backend integrates the vLLM inference engine into the evaluation harness through the `VLLM` class, which inherits from `TemplateLM` and implements the standard LM interface.

### Diagram: vLLM Backend Code Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        Registry["Model Registration"]
        BaseInterface["Abstract LM Interface"]
        Pipeline["Evaluation Pipeline"]
    end
    
    subgraph "Code Entity Space"
        RegModel["@register_model('vllm')<br/>lm_eval/models/vllm_causallms.py:58"]
        ClassVLLM["VLLM<br/>lm_eval/models/vllm_causallms.py:59"]
        Init["__init__()<br/>lm_eval/models/vllm_causallms.py:63-182"]
        Engine["LLM<br/>from vllm import LLM"]
        Sampling["SamplingParams<br/>from vllm import SamplingParams"]
    end
    
    Registry --> RegModel
    BaseInterface --> ClassVLLM
    Pipeline --> ClassVLLM
    
    RegModel --> ClassVLLM
    ClassVLLM --> Init
    Init --> Engine
    ClassVLLM --> Sampling
```
Sources: [lm_eval/models/vllm_causallms.py:58-182](), [lm_eval/api/model.py:25]()

---

## Initialization and Configuration

The `VLLM` class is initialized with configuration options for model loading, parallelization, and generation settings.

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pretrained` | `str` | Required | Model name or path on HuggingFace Hub [lm_eval/models/vllm_causallms.py:65]() |
| `dtype` | `Literal` | `"auto"` | Model precision [lm_eval/models/vllm_causallms.py:66]() |
| `tensor_parallel_size` | `int` | `1` | Number of GPUs for tensor parallelism [lm_eval/models/vllm_causallms.py:74]() |
| `data_parallel_size` | `int` | `1` | Number of parallel vLLM instances (via Ray) [lm_eval/models/vllm_causallms.py:82]() |
| `trust_remote_code` | `bool` | `False` | Allow remote code execution [lm_eval/models/vllm_causallms.py:68]() |
| `max_length` | `int` | `None` | Maximum sequence length [lm_eval/models/vllm_causallms.py:79]() |
| `quantization` | `str` | `None` | Quantization method [lm_eval/models/vllm_causallms.py:75]() |
| `lora_local_path` | `str` | `None` | Path to LoRA adapter weights [lm_eval/models/vllm_causallms.py:83]() |
| `think_end_token` | `str` | `None` | Token to strip CoT reasoning traces [lm_eval/models/vllm_causallms.py:88]() |

Sources: [lm_eval/models/vllm_causallms.py:63-92]()

### Initialization Flow

### Diagram: vLLM Initialization Lifecycle
```mermaid
graph TB
    Start["VLLM.__init__()"] --> CheckVLLM["Check vLLM installed<br/>lm_eval/models/vllm_causallms.py:95-99"]
    CheckVLLM --> BuildArgs["Build model_args dict<br/>lm_eval/models/vllm_causallms.py:131-147"]
    
    BuildArgs --> CheckDP{"data_parallel_size > 1?"}
    
    CheckDP -->|No| CreateLLM["self.model = LLM(**self.model_args)<br/>lm_eval/models/vllm_causallms.py:154"]
    CheckDP -->|Yes| RayCheck["Check Ray installed<br/>Set batch_size='auto'<br/>lm_eval/models/vllm_causallms.py:127-162"]
    
    CreateLLM --> LoadTokenizer["Load tokenizer via get_tokenizer()<br/>lm_eval/models/vllm_causallms.py:46"]
    RayCheck --> LoadTokenizer
    
    LoadTokenizer --> ConfigPad["configure_pad_token()<br/>lm_eval/models/vllm_causallms.py:22"]
    ConfigPad --> ChatTemplate["Setup chat template<br/>lm_eval/models/vllm_causallms.py:40"]
```
Sources: [lm_eval/models/vllm_causallms.py:93-187]()

---

## Data and Tensor Parallelism Implementation

vLLM data parallelism in the harness is dispatched through **Ray workers**. Tensor parallelism is handled internally by the vLLM `LLM` engine via `tensor_parallel_size`.

### Ray-based Parallelism

When `data_parallel_size > 1`, the harness uses Ray to instantiate multiple independent vLLM engines across distributed resources.

- `data_parallel_size > 1` is incompatible with `enable_expert_parallel=True` [lm_eval/models/vllm_causallms.py:120-126]().
- Requires `ray` package to be installed [lm_eval/models/vllm_causallms.py:127-130]().
- Requests are distributed using `more_itertools.distribute` to balance load.

Sources: [lm_eval/models/vllm_causallms.py:120-162]()

---

## Tokenization and Context Handling

The vLLM backend handles BOS tokens, truncation strategies, and tokenization to ensure compatibility with various model architectures.

- **BOS Handling**: Detects if a prompt already contains a BOS prefix via `has_bos_prefix()` to avoid duplication [lm_eval/models/vllm_causallms.py:24]().
- **Truncation**: Controlled via `truncation_side` (default: `"left"`) [lm_eval/models/vllm_causallms.py:90]().

Sources: [lm_eval/models/vllm_causallms.py:24](), [lm_eval/models/vllm_causallms.py:90]()

---

## Request Processing

### Generate Until

The `generate_until` method processes generation requests by grouping them by generation parameters (like `until` sequences and `max_gen_toks`).

### Diagram: Generate Until Request Flow
```mermaid
graph TB
    Start["generate_until(requests)"] --> Grouping["Collator: Group by gen_kwargs<br/>lm_eval/models/vllm_causallms.py:20"]
    Grouping --> Loop["For each group..."]
    Loop --> Truncate["maybe_truncate context<br/>lm_eval/models/vllm_causallms.py:25"]
    Truncate --> Gen["_model_generate()<br/>lm_eval/models/vllm_causallms.py:247"]
    Gen --> PostProcess["postprocess_generated_text()<br/>lm_eval/models/vllm_causallms.py:27"]
```
Sources: [lm_eval/models/vllm_causallms.py:20-27](), [lm_eval/models/vllm_causallms.py:247-314]()

### Loglikelihood

For multiple-choice and loglikelihood scoring tasks:
1. It concatenates context and continuation.
2. It calls `_model_generate` with `prompt_logprobs=1` [lm_eval/models/vllm_causallms.py:13]() to score continuations efficiently.
3. It parses the resulting logprobs.

Sources: [lm_eval/models/vllm_causallms.py:13]()

---

## Multimodal vLLM (VLLM_VLM)

The `VLLM_VLM` class extends the standard vLLM backend to support Vision-Language Models.

### Diagram: Multimodal vLLM Processing
```mermaid
graph LR
    VLLM_VLM["VLLM_VLM<br/>lm_eval/models/vllm_vlms.py:33"] --> Processor["AutoProcessor<br/>lm_eval/models/vllm_vlms.py:69"]
    VLLM_VLM --> MultiModalData["TextPrompt with multi_modal_data<br/>lm_eval/models/vllm_vlms.py:98"]
    VLLM_VLM --> Generate["_multimodal_model_generate()<br/>lm_eval/models/vllm_vlms.py:102"]
```
Sources: [lm_eval/models/vllm_vlms.py:33-155]()

- **Image Resizing**: Supports `image_width`, `image_height`, and `image_max_side` [lm_eval/models/vllm_vlms.py:49-51]().
- **Placeholder Replacement**: Replaces `<image>` tokens in text to match vLLM expectations [lm_eval/models/vllm_vlms.py:87-94]().
- **Interleaving**: Supports interleaved text and images in chat templates [lm_eval/models/vllm_vlms.py:181-199]().

Sources: [lm_eval/models/vllm_vlms.py:33-199]()

---

# Page: API-based Models

# API-based Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/API_guide.md](docs/API_guide.md)
- [docs/chat-template-readme.md](docs/chat-template-readme.md)
- [docs/decontamination.md](docs/decontamination.md)
- [lm_eval/models/anthropic_llms.py](lm_eval/models/anthropic_llms.py)
- [lm_eval/models/api_models.py](lm_eval/models/api_models.py)
- [lm_eval/models/ibm_watsonx_ai.py](lm_eval/models/ibm_watsonx_ai.py)
- [lm_eval/models/litellm_llms.py](lm_eval/models/litellm_llms.py)
- [lm_eval/models/openai_completions.py](lm_eval/models/openai_completions.py)
- [lm_eval/models/textsynth.py](lm_eval/models/textsynth.py)
- [lm_eval/tasks/evalita_llm/_evalita-mp_ner_adg](lm_eval/tasks/evalita_llm/_evalita-mp_ner_adg)
- [lm_eval/tasks/evalita_llm/_evalita-mp_ner_fic](lm_eval/tasks/evalita_llm/_evalita-mp_ner_fic)
- [lm_eval/tasks/evalita_llm/_evalita-mp_ner_wn](lm_eval/tasks/evalita_llm/_evalita-mp_ner_wn)
- [lm_eval/tasks/unitxt/README.md](lm_eval/tasks/unitxt/README.md)
- [lm_eval/tasks/unitxt/doc_vqa.yaml](lm_eval/tasks/unitxt/doc_vqa.yaml)
- [lm_eval/tasks/unitxt/task.py](lm_eval/tasks/unitxt/task.py)
- [lm_eval/tasks/unitxt/unitxt_multimodal](lm_eval/tasks/unitxt/unitxt_multimodal)
- [tests/models/test_api.py](tests/models/test_api.py)
- [tests/models/test_litellm.py](tests/models/test_litellm.py)
- [tests/test_unitxt_tasks.py](tests/test_unitxt_tasks.py)
- [tests/testconfigs/arc_easy_unitxt.yaml](tests/testconfigs/arc_easy_unitxt.yaml)

</details>



This page covers the integration of API-based language models with the `lm-evaluation-harness`, detailing the implementation of `TemplateAPI`, OpenAI, Anthropic, LiteLLM, TextSynth, IBM Watsonx, and local API server integrations. These backends route evaluation requests through network protocols rather than managing model parameters in local accelerator memory.

Sources: `[lm_eval/models/api_models.py:105-144]()`, `[lm_eval/models/openai_completions.py:16-25]()`

## Architecture Overview

The API evaluation architecture inherits from `TemplateLM` and relies on `TemplateAPI` as the central orchestration class for network calls, retries, and batching.

### API Model Class Hierarchy

```mermaid
classDiagram
    class TemplateLM {
        +loglikelihood()
        +generate_until()
        +apply_chat_template()
    }
    
    class TemplateAPI {
        +model_call()
        +amodel_call()
        +get_batched_requests()
        +batch_loglikelihood_requests()
        +create_message()
        +_create_payload()*
        +parse_logprobs()*
        +parse_generations()*
        +api_key*
        +header*
    }
    
    class LocalCompletionsAPI {
        +_create_payload()
        +parse_logprobs()
        +parse_generations()
        +api_key
    }
    
    class OpenAICompletionsAPI {
        +api_key
        +loglikelihood()
    }
    
    class LocalChatCompletion {
        +_create_payload()
        +parse_generations()
        +tok_encode()
        +loglikelihood()
    }
    
    class OpenAIChatCompletion {
        +api_key
        +_create_payload()
        +loglikelihood()
    }
    
    class AnthropicLM {
        +generate_until()
        +loglikelihood()
    }
    
    class AnthropicChat {
        +_create_payload()
        +parse_generations()
        +api_key
        +header
    }

    class WatsonxLLM {
        +loglikelihood()
        +generate_until()
    }

    TemplateLM <|-- TemplateAPI
    TemplateAPI <|-- LocalCompletionsAPI
    LocalCompletionsAPI <|-- OpenAICompletionsAPI
    LocalCompletionsAPI <|-- LocalChatCompletion
    LocalChatCompletion <|-- OpenAIChatCompletion
    TemplateLM <|-- AnthropicLM
    LocalCompletionsAPI <|-- AnthropicChat
    LM <|-- WatsonxLLM
    LM <|-- TextSynthLM
```

Sources: `[lm_eval/models/api_models.py:105-144]()`, `[lm_eval/models/openai_completions.py:16-25]()`, `[lm_eval/models/anthropic_llms.py:145-167]()`, `[lm_eval/models/ibm_watsonx_ai.py:120-124]()`

### Model Registration

API backends are registered using the `@register_model` decorator. The registry maps identifiers to concrete implementation classes:

| Model Class | Registration Names | Purpose |
|-------------|-------------------|---------|
| `LocalCompletionsAPI` | `"local-completions"` | Local OpenAI-compatible completion APIs |
| `LocalChatCompletion` | `"local-chat-completions"` | Local OpenAI-compatible chat APIs |
| `OpenAICompletionsAPI` | `"openai-completions"` | Official OpenAI completions API |
| `OpenAIChatCompletion` | `"openai-chat-completions"` | Official OpenAI chat completions API |
| `AnthropicLM` | `"anthropic-completions"` | Anthropic legacy completions API |
| `AnthropicChat` | `"anthropic-chat"`, `"anthropic-chat-completions"` | Anthropic Messages API |
| `WatsonxLLM` | `"watsonx_llm"` | IBM Watsonx AI models |
| `TextSynthLM` | `"textsynth"` | TextSynth API models |
| `LiteLLMChatCompletion` | `"litellm"` | Multi-provider abstraction via LiteLLM |

Sources: `[lm_eval/models/openai_completions.py:15]()`, `[lm_eval/models/openai_completions.py:143]()`, `[lm_eval/models/anthropic_llms.py:144]()`, `[lm_eval/models/ibm_watsonx_ai.py:119]()`, `[lm_eval/models/textsynth.py:50]()`

---

## TemplateAPI Base Class

The `TemplateAPI` class manages network execution, tokenization mapping, and fallback behavior for API-backed evaluations.

### Core Configuration Arguments

The constructor accepts configuration parameters controlling concurrency, transport, and tokenization:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `base_url` | `str` | `None` | Endpoint base URL |
| `tokenizer_backend` | `str` | `"huggingface"` | Tokenizer implementation (`"tiktoken"`, `"huggingface"`, `"remote"`, `None`) |
| `num_concurrent` | `int` | `1` | Concurrency limit for asynchronous request execution |
| `tokenized_requests` | `bool` | `True` | Send pre-tokenized inputs versus raw text strings |
| `max_gen_toks` | `int` | `256` | Default max generated tokens limit |
| `batch_size` | `int` | `1` | Batch size (forced to `1` if dynamic or unsupported) |

Sources: `[lm_eval/models/api_models.py:108-144]()`

### Natural Language to Code Entity Mapping

The following diagram bridges abstract evaluation requests to the concrete methods and code entities responsible for payload generation and HTTP dispatch in `TemplateAPI`.

Diagram: Natural Language Space to Code Entity Space (`TemplateAPI`)

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["Evaluation Task Prompt"] --> NL2["Instance Objects"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        NL2 --> Collator["Collator.collate()"]
        Collator --> BatchMethod["TemplateAPI.batch_loglikelihood_requests()"]
        BatchMethod --> AsyncMethod["TemplateAPI.amodel_call()"]
        AsyncMethod --> PayloadGen["TemplateAPI._create_payload()"]
        
        subgraph SubclassOverrides ["Subclass Implementation"]
            PayloadGen --> LocalPayload["LocalCompletionsAPI._create_payload()"]
            PayloadGen --> AnthropicPayload["AnthropicChat._create_payload()"]
        end

        LocalPayload --> HttpPost["aiohttp.ClientSession.post()"]
        AnthropicPayload --> HttpPost
        
        HttpPost --> ParseLogprobs["TemplateAPI.parse_logprobs()"]
        HttpPost --> ParseGen["TemplateAPI.parse_generations()"]
    end
```

Sources: `[lm_eval/models/api_models.py:35-36]()`, `[lm_eval/models/openai_completions.py:61-97]()`

---

## Specific Backend Integrations

### OpenAI and Local Servers

`LocalCompletionsAPI` and `OpenAICompletionsAPI` extend `TemplateAPI` to interact with completion endpoints:
- **Completions**: Configures `logprobs: 1` and `echo: True` inside `_create_payload()` to calculate token loglikelihoods [lm_eval/models/openai_completions.py:88-96]().
- **Chat Completions**: `LocalChatCompletion` accepts structured message lists (`list[dict]`) and requires `--apply_chat_template` when evaluating non-chat completion formats [lm_eval/models/openai_completions.py:143-150]().

Sources: `[lm_eval/models/openai_completions.py:16-196]()`

### Anthropic

Anthropic integration is split between legacy completions and modern chat:
1. **`AnthropicLM`**: Legacy completions integration [lm_eval/models/anthropic_llms.py:145-167]().
2. **`AnthropicChat`**: Messages API integration using `anthropic.Anthropic().messages.create()` with robust retry callbacks on `RateLimitError` and `APIConnectionError` [lm_eval/models/anthropic_llms.py:80-141]().

Sources: `[lm_eval/models/anthropic_llms.py:17-141](), [lm_eval/models/anthropic_llms.py:145-167]()`

### IBM Watsonx AI

`WatsonxLLM` interfaces with the `ibm_watsonx_ai` SDK [lm_eval/models/ibm_watsonx_ai.py:120-124]().
- **Credentials**: Validates environment variables (`WATSONX_API_KEY`, `WATSONX_PROJECT_ID`, `WATSONX_URL`) via `get_watsonx_credentials()` [lm_eval/models/ibm_watsonx_ai.py:73-116]().
- **Parameters**: Maps harness generation arguments to `GenTextParamsMetaNames` [lm_eval/models/ibm_watsonx_ai.py:159-180]().

Sources: `[lm_eval/models/ibm_watsonx_ai.py:73-180]()`

### TextSynth

`TextSynthLM` implements the `LM` interface directly for TextSynth endpoints [lm_eval/models/textsynth.py:51-164]().
- **Loglikelihood**: Queries `/v1/engines/{engine}/logprob` [lm_eval/models/textsynth.py:103]().
- **Limitations**: `loglikelihood_rolling` is unsupported due to missing token-level partitioning support in the remote API [lm_eval/models/textsynth.py:123-131]().

Sources: `[lm_eval/models/textsynth.py:51-164]()`

---

## Loglikelihood vs. Chat Endpoints

Evaluating multiple-choice tasks (such as MMLU) requires model logprobs for scoring candidate completions.

| Endpoint Type | Loglikelihood Support | Requirements / Limitations |
|---------------|-----------------------|---------------------------|
| **Completion API** | Supported | Requires server support for `logprobs` and `echo: True` [lm_eval/models/openai_completions.py:88-96](). |
| **Chat API** | Unsupported | Chat endpoints generally omit logprobs for prompt tokens, restricting them to `generate_until` tasks [tests/models/test_litellm.py:202-205](). |

Sources: `[lm_eval/models/openai_completions.py:88-96]`, `[tests/models/test_litellm.py:202-205]()`

---

## Implementation Details

### Payload Construction and Response Parsing

Subclasses override parsing hooks to normalize provider outputs:

| Method | Role | Code Pointer |
|--------|------|--------------|
| `_create_payload()` | Builds the JSON dictionary request payload | `[lm_eval/models/openai_completions.py:61-97]()` |
| `parse_logprobs()` | Extracts token logprobs and greedy flags | `[lm_eval/models/openai_completions.py:99-124]()` |
| `parse_generations()` | Extracts generated text responses from choice lists | `[lm_eval/models/openai_completions.py:127-136]()` |

Sources: `[lm_eval/models/openai_completions.py:61-136]()`

---

# Page: Multimodal Models

# Multimodal Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/api/model.py](lm_eval/api/model.py)
- [lm_eval/models/hf_audiolm.py](lm_eval/models/hf_audiolm.py)
- [lm_eval/models/hf_vlms.py](lm_eval/models/hf_vlms.py)
- [lm_eval/models/huggingface.py](lm_eval/models/huggingface.py)
- [lm_eval/models/mamba_lm.py](lm_eval/models/mamba_lm.py)
- [lm_eval/models/mistral3.py](lm_eval/models/mistral3.py)
- [lm_eval/models/nemo_lm.py](lm_eval/models/nemo_lm.py)
- [lm_eval/models/neuron_optimum.py](lm_eval/models/neuron_optimum.py)
- [lm_eval/models/optimum_ipex.py](lm_eval/models/optimum_ipex.py)
- [lm_eval/models/optimum_lm.py](lm_eval/models/optimum_lm.py)
- [lm_eval/models/utils.py](lm_eval/models/utils.py)
- [lm_eval/models/utils_hf.py](lm_eval/models/utils_hf.py)
- [lm_eval/models/vllm_causallms.py](lm_eval/models/vllm_causallms.py)
- [lm_eval/models/vllm_vlms.py](lm_eval/models/vllm_vlms.py)
- [lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py](lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py)
- [scripts/model_comparator.py](scripts/model_comparator.py)
- [tests/models/test_bos_handling.py](tests/models/test_bos_handling.py)
- [tests/models/test_max_length.py](tests/models/test_max_length.py)
- [tests/models/test_openvino.py](tests/models/test_openvino.py)
- [tests/models/test_vllm_context_length.py](tests/models/test_vllm_context_length.py)

</details>



This page covers the multimodal model support in `lm-evaluation-harness`, which enables the evaluation of vision-language and audio-language models [lm_eval/models/hf_vlms.py:31](). Multimodal support allows the framework to process and evaluate models on tasks requiring the joint understanding of visual, auditory, and textual content.

## Overview

The evaluation harness provides multimodal model support through specialized model backends that extend the standard text-only language model interface [lm_eval/api/model.py:25](). These models can process prompts containing text alongside images or audio files.

The multimodal implementation includes three primary model backends:
- **HuggingFace Multimodal Models** (`hf-multimodal`): Implemented by `HFMultimodalLM`, using `transformers.AutoModelForImageTextToText` [lm_eval/models/hf_vlms.py:29-36]().
- **vLLM Vision-Language Models** (`vllm-vlm`): Implemented by `VLLM_VLM`, leveraging vLLM's multimodal inference engine [lm_eval/models/vllm_vlms.py:32-34]().
- **HuggingFace Audio-Language Models** (`hf-audiolm-qwen`): Specialized for audio-language models like Qwen2-Audio [lm_eval/models/hf_audiolm.py:22]().

All multimodal models set a `MULTIMODAL = True` flag [lm_eval/models/hf_vlms.py:36](), [lm_eval/models/vllm_vlms.py:34]() and extend the `TemplateLM` or `VLLM` base interfaces [lm_eval/models/vllm_vlms.py:19]().

Sources: [lm_eval/models/hf_vlms.py:29-38](), [lm_eval/models/vllm_vlms.py:32-34](), [lm_eval/models/hf_audiolm.py:21-28](), [lm_eval/api/model.py:25-30]()

## Multimodal Model Architecture

The following diagram illustrates the relationship between the base `LM` interface [lm_eval/api/model.py:25](), `TemplateLM` [lm_eval/api/model.py:29](), and the multimodal-specific implementations, bridging natural language concepts to concrete code entities.

```mermaid
graph TB
    subgraph "Base Interfaces"
        LM["LM<br/>(lm_eval.api.model.LM)"]
        TemplateLM["TemplateLM<br/>(lm_eval.api.model.TemplateLM)"]
    end
    
    subgraph "Text-Only Models"
        HFLM["HFLM<br/>(lm_eval.models.huggingface.HFLM)"]
        VLLM["VLLM<br/>(lm_eval.models.vllm_causallms.VLLM)"]
    end
    
    subgraph "Multimodal Models"
        HFMultimodal["HFMultimodalLM<br/>(lm_eval.models.hf_vlms.HFMultimodalLM)"]
        VLLMVision["VLLM_VLM<br/>(lm_eval.models.vllm_vlms.VLLM_VLM)"]
        HFAudio["HFAUDIOLMQWEN<br/>(lm_eval.models.hf_audiolm)"]
    end
    
    subgraph "External Backends"
        AutoVision["transformers.AutoModelForImageTextToText"]
        Processor["transformers.AutoProcessor"]
        VLLMEngine["vllm.LLM"]
    end
    
    LM --> TemplateLM
    TemplateLM --> HFLM
    TemplateLM --> VLLM
    HFLM --> HFMultimodal
    HFLM --> HFAudio
    VLLM --> VLLMVision
    
    HFMultimodal --> AutoVision
    HFMultimodal --> Processor
    VLLMVision --> VLLMEngine
    HFAudio --> Processor
```

Sources: [lm_eval/models/hf_vlms.py:30](), [lm_eval/models/vllm_vlms.py:33](), [lm_eval/models/hf_audiolm.py:22](), [lm_eval/api/model.py:25](), [lm_eval/models/huggingface.py:62](), [lm_eval/models/vllm_causallms.py:59]()

## HuggingFace Multimodal Implementation

The `HFMultimodalLM` class (`hf-multimodal`) provides multimodal support for HuggingFace vision-language models [lm_eval/models/hf_vlms.py:29-33]().

### Initialization and Processing
During initialization, `HFMultimodalLM.__init__` sets up an `AutoProcessor` via `_create_tokenizer` which handles both tokenization and image preprocessing [lm_eval/models/hf_vlms.py:38-71](), [lm_eval/models/hf_vlms.py:112-156](). It identifies the `image_token_id` from the model configuration or arguments (e.g., `<image>` for Idefics2 or `<|image_pad|>` for Qwen2-VL) [lm_eval/models/hf_vlms.py:87-94]().

### Image Resizing and Placeholders
The backend supports several image resizing strategies via constructor arguments [lm_eval/models/hf_vlms.py:48-57]():
- `image_width` and `image_height`: Fixed dimension resizing [lm_eval/models/hf_vlms.py:50-51]().
- `image_max_side`: Resizing while maintaining aspect ratio [lm_eval/models/hf_vlms.py:52]().
- `min_pixels` and `max_pixels`: Pixel-count constraints passed to the processor [lm_eval/models/hf_vlms.py:48-49]().

The `replace_placeholders` utility is used to swap generic image tags in prompts with model-specific tokens [lm_eval/models/hf_vlms.py:17]().

Sources: [lm_eval/models/hf_vlms.py:38-110](), [lm_eval/models/hf_vlms.py:127-156](), [lm_eval/models/utils.py:15-18]()

## vLLM Vision-Language Implementation

The `VLLM_VLM` class (`vllm-vlm`) extends the standard `VLLM` backend to support `multi_modal_data` inference [lm_eval/models/vllm_vlms.py:19](), [lm_eval/models/vllm_vlms.py:32-34]().

### Multimodal Data Flow

The diagram below shows how raw text and image data flow through `tok_batch_multimodal_encode` and `_multimodal_model_generate` to produce `vllm.TextPrompt` objects and inference outputs [lm_eval/models/vllm_vlms.py:76-109]().

```mermaid
graph TD
    subgraph "Input Processing Space"
        Context["Prompt String<br/>(str)"]
        Images["Image Inputs<br/>(list)"]
    end
    
    subgraph "VLLM_VLM Execution Methods"
        Placeholder["replace_placeholders()<br/>(lm_eval.models.utils.replace_placeholders)"]
        BatchEncode["tok_batch_multimodal_encode()<br/>(lm_eval/models/vllm_vlms.py:76)"]
        GenMethod["_multimodal_model_generate()<br/>(lm_eval/models/vllm_vlms.py:102)"]
    end
    
    subgraph "vLLM Inference Engine"
        TextPrompt["vllm.TextPrompt"]
        LLMGen["vllm.LLM.generate()"]
    end
    
    Context --> Placeholder
    Placeholder --> BatchEncode
    Images --> BatchEncode
    BatchEncode --> TextPrompt
    TextPrompt --> GenMethod
    GenMethod --> LLMGen
```

### Distributed Processing
`VLLM_VLM` supports data parallelism using Ray [lm_eval/models/vllm_vlms.py:4](), [lm_eval/models/vllm_vlms.py:118-140](). When `data_parallel_size > 1`, requests are distributed across Ray workers using `more_itertools.distribute` [lm_eval/models/vllm_vlms.py:132](), with each worker running a separate `vllm.LLM` instance inside the `run_inference_one_model` remote function [lm_eval/models/vllm_vlms.py:122-136]().

Sources: [lm_eval/models/vllm_vlms.py:76-100](), [lm_eval/models/vllm_vlms.py:118-140](), [lm_eval/models/utils.py:15-18](), [lm_eval/models/vllm_causallms.py:153-162]()

## Audio-Language Support

The `hf-audiolm-qwen` backend implements support for audio-based multimodal models, specifically targeting architectures like Qwen2-Audio [lm_eval/models/hf_audiolm.py:22]().

### Key Features
- **Processor Integration**: Uses `AutoProcessor` to handle simultaneous audio and text encoding [lm_eval/models/hf_audiolm.py:151]().
- **Placeholder Replacement**: Replaces generic `<audio>` tags with model-specific audio token sequences [lm_eval/models/hf_audiolm.py:140]().
- **Chat Templates**: Supports `apply_chat_template` via the HuggingFace processor to format multi-turn audio conversations [lm_eval/models/hf_audiolm.py:92]().

Sources: [lm_eval/models/hf_audiolm.py:22-40](), [lm_eval/models/hf_audiolm.py:85-96](), [lm_eval/models/hf_audiolm.py:124-163]()

## Summary of Configuration Arguments

The following arguments can be passed via `--model_args` to configure multimodal behavior:

| Argument | Backend Support | Description |
| :--- | :--- | :--- |
| `max_images` | `hf-multimodal`, `vllm-vlm` | Limit images per prompt [lm_eval/models/hf_vlms.py:45](), [lm_eval/models/vllm_vlms.py:43]() |
| `max_audios` | `hf-audiolm-qwen` | Limit audio clips per prompt [lm_eval/models/hf_audiolm.py:33]() |
| `interleave` | All Multimodal | Whether to keep images/audio at placeholder positions [lm_eval/models/hf_vlms.py:43](), [lm_eval/models/vllm_vlms.py:41]() |
| `image_max_side` | `hf-multimodal`, `vllm-vlm` | Resize images to a maximum side length [lm_eval/models/hf_vlms.py:52](), [lm_eval/models/vllm_vlms.py:46]() |
| `convert_img_format`| `hf-multimodal` | Convert images to RGB [lm_eval/models/hf_vlms.py:46]() |

Sources: [lm_eval/models/hf_vlms.py:40-57](), [lm_eval/models/vllm_vlms.py:40-52](), [lm_eval/models/hf_audiolm.py:30-34]()

---

# Page: Specialized Backends

# Specialized Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/decontamination/__init__.py](lm_eval/decontamination/__init__.py)
- [lm_eval/decontamination/archiver.py](lm_eval/decontamination/archiver.py)
- [lm_eval/decontamination/decontaminate.py](lm_eval/decontamination/decontaminate.py)
- [lm_eval/decontamination/janitor.py](lm_eval/decontamination/janitor.py)
- [lm_eval/models/_onnx_base.py](lm_eval/models/_onnx_base.py)
- [lm_eval/models/gguf.py](lm_eval/models/gguf.py)
- [lm_eval/models/megatron_lm.py](lm_eval/models/megatron_lm.py)
- [lm_eval/models/onnxruntime_genai.py](lm_eval/models/onnxruntime_genai.py)
- [lm_eval/models/onnxruntime_ort.py](lm_eval/models/onnxruntime_ort.py)
- [lm_eval/models/sglang_causallms.py](lm_eval/models/sglang_causallms.py)
- [lm_eval/models/winml.py](lm_eval/models/winml.py)
- [pile_statistics.json](pile_statistics.json)
- [scripts/clean_training_data/compress_and_package.py](scripts/clean_training_data/compress_and_package.py)
- [scripts/clean_training_data/generate_13_grams.py](scripts/clean_training_data/generate_13_grams.py)
- [scripts/clean_training_data/investigate_pile.py](scripts/clean_training_data/investigate_pile.py)
- [scripts/clean_training_data/janitor_util.cpp](scripts/clean_training_data/janitor_util.cpp)
- [scripts/clean_training_data/process_sorted_buckets.py](scripts/clean_training_data/process_sorted_buckets.py)
- [scripts/clean_training_data/sort_13_gram_buckets.py](scripts/clean_training_data/sort_13_gram_buckets.py)
- [tests/models/test_gguf.py](tests/models/test_gguf.py)
- [tests/models/test_onnxruntime_genai.py](tests/models/test_onnxruntime_genai.py)
- [tests/models/test_onnxruntime_parity.py](tests/models/test_onnxruntime_parity.py)
- [tests/models/test_sglang.py](tests/models/test_sglang.py)
- [tests/models/test_winml.py](tests/models/test_winml.py)
- [tests/test_janitor.py](tests/test_janitor.py)

</details>



## Purpose and Scope

This document covers specialized model backends in the LM Evaluation Harness that target specific hardware platforms, alternative inference engines, or non-standard model architectures. These backends extend the framework's capability beyond standard HuggingFace models, vLLM, and API-based providers to support optimized inference on specialized hardware, client runtimes, and distributed training/inference setups.

The specialized backends covered in this document include:
- **Windows ML** (`winml`) - Windows Machine Learning execution-provider catalog for ONNX models on Windows (`[lm_eval/models/winml.py:1-12]()`).
- **Megatron-LM** (`megatron_lm`) - Distributed training and inference checkpoints with Tensor, Data, and Expert Parallelism (`[lm_eval/models/megatron_lm.py:1-53]()`).
- **SGLang** (`sglang`) - High-performance structured generation inference engine (`[lm_eval/models/sglang_causallms.py:33-34]()`).
- **GGUF / Llama.cpp** (`gguf`, `ggml`) - Local server integration via OpenAI-compatible endpoints with native tokenization and slot pinning (`[lm_eval/models/gguf.py:23-24]()`).
- **ONNX Runtime GenAI** (`onnxruntime-genai`) - Cross-platform execution provider support via `onnxruntime-genai` (`[lm_eval/models/onnxruntime_genai.py:1-20]()`).
- Additional platforms like AWS Neuron (`neuronx`), Intel IPEX (`ipex`), OpenVINO (`openvino`), Mamba (`mamba_ssm`), and NeMo (`nemo`).

---

## Core Architecture & Class Hierarchy

Specialized backends inherit from abstract model interfaces such as `LM` or `TemplateLM`, registering themselves via the model registry decorator `@register_model`.

```mermaid
graph TB
    subgraph "API Base Classes"
        LM["LM<br/>(lm_eval/api/model.py)"]
        TemplateLM["TemplateLM<br/>(lm_eval/api/model.py)"]
    end

    subgraph "Specialized Implementations"
        WindowsML["WindowsML<br/>@register_model('winml')<br/>(winml.py)"]
        MegatronLMEval["MegatronLMEval<br/>@register_model('megatron_lm')<br/>(megatron_lm.py)"]
        SGLangLM["SGLangLM<br/>@register_model('sglang')<br/>(sglang_causallms.py)"]
        GGUFLM["GGUFLM<br/>@register_model('gguf', 'ggml')<br/>(gguf.py)"]
        ONNXRuntimeGenAILM["ONNXRuntimeGenAILM<br/>@register_model('onnxruntime-genai')<br/>(onnxruntime_genai.py)"]
    end

    LM --> TemplateLM
    LM --> MegatronLMEval
    LM --> GGUFLM
    TemplateLM --> SGLangLM
    ONNXRuntimeGenAILM --> WindowsML
    TemplateLM --> ONNXRuntimeGenAILM
```

**Diagram: Specialized Backend Code Entities**

Sources: [lm_eval/api/model.py:1-30](), [lm_eval/models/winml.py:24-25](), [lm_eval/models/megatron_lm.py:133-134](), [lm_eval/models/sglang_causallms.py:33-34](), [lm_eval/models/gguf.py:23-24](), [lm_eval/models/onnxruntime_genai.py:42-43]()

---

## Windows ML Backend (`winml`)

The `winml` backend runs Model Builder ONNX models through the Windows Machine Learning execution-provider catalog (`[lm_eval/models/winml.py:1-8]()`). It subclasses `ONNXRuntimeGenAILM` and overrides execution provider selection for Windows (`[lm_eval/models/winml.py:25-37]()`).

### Implementation Details
- **Class:** `WindowsML` registered as `winml` (`[lm_eval/models/winml.py:24-25]()`).
- **Base Class:** `ONNXRuntimeGenAILM` (`[lm_eval/models/winml.py:25]()`).
- **Execution Provider Discovery:** Discovers available hardware via `winui3.microsoft.windows.ai.machinelearning.ExecutionProviderCatalog` and registers them to `onnxruntime-genai` (`[lm_eval/models/winml.py:107-114]()`).
- **Runtime Cleanup:** Removes bundled `msvcp140.dll` instances from `winrt-runtime` to prevent process clashes (`[lm_eval/models/winml.py:74-92]`).

Sources: [lm_eval/models/winml.py:1-152]()

---

## Megatron-LM Backend (`megatron_lm`)

The `megatron_lm` backend evaluates Megatron-LM checkpoints, including standard and distributed checkpoints (`.distcp` format) (`[lm_eval/models/megatron_lm.py:1-53]()`).

### Parallelism Modes
1. **Single GPU:** `devices=1`, `TP=1`, `PP=1` (`[lm_eval/models/megatron_lm.py:6-8]()`).
2. **Data Parallelism (DP):** `devices > 1`, `TP=1`, `PP=1` (`[lm_eval/models/megatron_lm.py:10-13]()`).
3. **Tensor Parallelism (TP):** `TP == devices`, `PP=1` (`[lm_eval/models/megatron_lm.py:15-17]()`).
4. **Expert Parallelism (EP):** For MoE models (`[lm_eval/models/megatron_lm.py:19-22]()`).

### Implementation Details
- **Class:** `MegatronLMEval` registered as `megatron_lm` (`[lm_eval/models/megatron_lm.py:133-134]()`).
- **Path Resolution:** Dynamically imports Megatron-LM using the `MEGATRON_PATH` environment variable (`[lm_eval/models/megatron_lm.py:79-95]()`).
- **Checkpoint Detection:** Automatically inspects paths for `.distcp` files or `metadata.json` (`[lm_eval/models/megatron_lm.py:98-107]()`).

Sources: [lm_eval/models/megatron_lm.py:1-179]()

---

## SGLang Backend (`sglang`)

The `sglang` backend wraps `sgl.Engine` to provide high-performance inference leveraging RadixAttention and continuous batching (`[lm_eval/models/sglang_causallms.py:33-112]()`).

### Implementation Details
- **Class:** `SGLangLM` registered as `sglang` (`[lm_eval/models/sglang_causallms.py:33-34]()`).
- **Base Class:** `TemplateLM` (`[lm_eval/models/sglang_causallms.py:34]()`).
- **Engine Initialization:** Accepts engine configurations such as `tp_size`, `dp_size`, `mem_fraction_static`, and `chunked_prefill_size` (`[lm_eval/models/sglang_causallms.py:60-99]()`).

Sources: [lm_eval/models/sglang_causallms.py:1-178]()

---

## GGUF / Llama.cpp Backend (`gguf`, `ggml`)

The `gguf` backend interfaces with a running `llama-server` instance via OpenAI-compatible endpoints, supporting concurrent requests and exact teacher-forced loglikelihood calculation using token logprobs and logit biases (`[lm_eval/models/gguf.py:1-43]()`).

### Implementation Details
- **Class:** `GGUFLM` registered as `gguf` and `ggml` (`[lm_eval/models/gguf.py:23-24]()`).
- **Concurrency:** Auto-detects server slots from the `/props` endpoint or accepts an explicit `parallel=<N>` argument to execute requests in parallel via `ThreadPoolExecutor` (`[lm_eval/models/gguf.py:105-147]()`).
- **Exact Scoring:** Uses `_FORCE_TOKEN_BIAS` to query logprobs for exact token matching during evaluation (`[lm_eval/models/gguf.py:17-20]()`).

Sources: [lm_eval/models/gguf.py:1-173](), [tests/models/test_gguf.py:1-165]()

---

## ONNX Runtime GenAI Backend (`onnxruntime-genai`)

The `onnxruntime-genai` backend runs models exported by the ONNX Runtime GenAI *Model Builder* across CPU, CUDA, DirectML, WebGPU, and AMD NPUs (`[lm_eval/models/onnxruntime_genai.py:1-20]()`).

### Implementation Details
- **Class:** `ONNXRuntimeGenAILM` registered as `onnxruntime-genai` (`[lm_eval/models/onnxruntime_genai.py:42-43]()`).
- **Execution Providers:** Configures execution providers dynamically through `_select_ep` on an `og.Config` instance (`[lm_eval/models/onnxruntime_genai.py:66-96]()`).
- **Generation & Forward Passes:** Manages `og.GeneratorParams` and `og.Generator` for token append operations and logit retrieval (`[lm_eval/models/onnxruntime_genai.py:105-151]()`).

Sources: [lm_eval/models/onnxruntime_genai.py:1-151](), [tests/models/test_onnxruntime_genai.py:1-189]()

---

## Summary of Specialized Models

| Model Type | Backend String | Key Dependency | Primary Hardware |
| :--- | :--- | :--- | :--- |
| Windows ML | `winml` | `winrt-runtime` / `onnxruntime-genai` | Windows NPU/GPU/CPU |
| Megatron-LM | `megatron_lm` | `megatron-core` | Multi-GPU Cluster |
| SGLang | `sglang` | `sglang` | NVIDIA GPU |
| GGUF / Llama.cpp | `gguf`, `ggml` | `llama-cpp` / `requests` | CPU / Local Accelerator |
| ONNX GenAI | `onnxruntime-genai` | `onnxruntime-genai` | Cross-platform (CPU/CUDA/NPU) |

Sources: [lm_eval/models/winml.py:10-25](), [lm_eval/models/megatron_lm.py:35-53](), [lm_eval/models/sglang_causallms.py:25-34](), [lm_eval/models/gguf.py:23-33](), [lm_eval/models/onnxruntime_genai.py:10-43]()

---

# Page: BOS Token Handling and Tokenization

# BOS Token Handling and Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/api/model.py](lm_eval/api/model.py)
- [lm_eval/models/hf_audiolm.py](lm_eval/models/hf_audiolm.py)
- [lm_eval/models/hf_steered.py](lm_eval/models/hf_steered.py)
- [lm_eval/models/hf_vlms.py](lm_eval/models/hf_vlms.py)
- [lm_eval/models/huggingface.py](lm_eval/models/huggingface.py)
- [lm_eval/models/mamba_lm.py](lm_eval/models/mamba_lm.py)
- [lm_eval/models/mistral3.py](lm_eval/models/mistral3.py)
- [lm_eval/models/nemo_lm.py](lm_eval/models/nemo_lm.py)
- [lm_eval/models/neuron_optimum.py](lm_eval/models/neuron_optimum.py)
- [lm_eval/models/optimum_ipex.py](lm_eval/models/optimum_ipex.py)
- [lm_eval/models/optimum_lm.py](lm_eval/models/optimum_lm.py)
- [lm_eval/models/utils.py](lm_eval/models/utils.py)
- [lm_eval/models/utils_hf.py](lm_eval/models/utils_hf.py)
- [lm_eval/models/vllm_causallms.py](lm_eval/models/vllm_causallms.py)
- [lm_eval/models/vllm_vlms.py](lm_eval/models/vllm_vlms.py)
- [lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py](lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py)
- [scripts/model_comparator.py](scripts/model_comparator.py)
- [tests/models/test_bos_handling.py](tests/models/test_bos_handling.py)
- [tests/models/test_hf_steered.py](tests/models/test_hf_steered.py)
- [tests/models/test_max_length.py](tests/models/test_max_length.py)
- [tests/models/test_openvino.py](tests/models/test_openvino.py)
- [tests/models/test_vllm_context_length.py](tests/models/test_vllm_context_length.py)
- [tests/testconfigs/sae_lens_intervention.csv](tests/testconfigs/sae_lens_intervention.csv)
- [tests/testconfigs/sparsify_intervention.csv](tests/testconfigs/sparsify_intervention.csv)

</details>



## Purpose and Scope

This document details how `lm-evaluation-harness` handles Beginning-of-Sequence (BOS) tokens and tokenizer backends across different model architectures. Proper BOS token handling is critical for evaluation consistency, preventing duplicate tokens, misaligned loglikelihood computations, or malformed prompt structures.

This page covers:
- The `add_bos_token` parameter semantics and initialization across backends.
- BOS token detection and deduplication mechanisms via `has_bos_prefix()`.
- Tokenization data flow pipelines for Hugging Face and vLLM backends.
- Prefix token selection (`prefix_token_id`) for empty-context loglikelihood estimation.
- Specialized tokenizer handling for multimodal models and model adapters.

---

## The `add_bos_token` Parameter and Backend Initialization

The `add_bos_token` parameter controls whether a BOS token is prepended during text encoding. It is accepted across major model backends including `HFLM` [lm_eval/models/huggingface.py:94](), `VLLM` [lm_eval/models/vllm_causallms.py:72](), and `NEURON_HF` [lm_eval/models/neuron_optimum.py:147]().

It accepts three distinct values:
- `None` (default): Respects the underlying tokenizer configuration (`tokenizer_config.json`).
- `True`: Forcibly includes the BOS token, applying deduplication checks if the input text already contains a BOS prefix.
- `False`: Suppresses automatic BOS token insertion during encoding.

### Backend Initialization and Configuration Flow

```mermaid
graph TB
    UserInput["User CLI or API Configuration"] --> HFLMInit["HFLM.__init__()<br/>(lm_eval/models/huggingface.py)"]
    UserInput --> VLLMInit["VLLM.__init__()<br/>(lm_eval/models/vllm_causallms.py)"]
    UserInput --> NeuronInit["NEURON_HF.__init__()<br/>(lm_eval/models/neuron_optimum.py)"]
    
    HFLMInit --> AddBOS["self.add_bos_token attribute"]
    VLLMInit --> AddBOSVLLM["self.add_bos_token attribute"]
    NeuronInit --> AddBOSNeuron["add_bos_token parameter binding"]
    
    HFLMInit -.-> OptimumOpt["OptimumLM<br/>(lm_eval/models/optimum_lm.py)"]
    HFLMInit -.-> MambaOpt["MambaLMWrapper<br/>(lm_eval/models/mamba_lm.py)"]
    HFLMInit -.-> HFMultiOpt["HFMultimodalLM<br/>(lm_eval/models/hf_vlms.py)"]
    VLLMInit -.-> VLLMVLMOpt["VLLM_VLM<br/>(lm_eval/models/vllm_vlms.py)"]
```
**Sources:** [lm_eval/models/huggingface.py:61-94](), [lm_eval/models/vllm_causallms.py:58-72](), [lm_eval/models/neuron_optimum.py:125-147](), [lm_eval/models/hf_vlms.py:29-38](), [lm_eval/models/vllm_vlms.py:32-61](), [lm_eval/models/optimum_lm.py:13-14](), [lm_eval/models/mamba_lm.py:9-10]()

---

## BOS Detection and Deduplication

To prevent double-prefixing when input strings or chat templates already embed a BOS token, the framework performs prefix checks.

### Detection Mechanism: `has_bos_prefix()`

The `has_bos_prefix()` helper [lm_eval/models/utils.py:38]() verifies whether a target string starts with the tokenizer's designated BOS token representation.

- It decodes the tokenizer's `bos_token_id` into a string.
- It evaluates whether the input string starts with that decoded sequence.

### Special Token Resolution: `_add_special_kwargs()`

The `_add_special_kwargs()` function [lm_eval/models/utils.py:35]() resolves the effective `add_special_tokens` argument passed to tokenizer calls by evaluating explicit overrides against `add_bos_token` settings.

**Sources:** [lm_eval/models/utils.py:35-38](), [lm_eval/models/huggingface.py:38]()

---

## Tokenization Data Flow

### Hugging Face (`HFLM`) Tokenization Pipeline

The `HFLM.tok_encode()` method coordinates text-to-token conversion with deduplication logic.

```mermaid
sequenceDiagram
    participant NaturalInput as "Natural Language Input"
    participant HFLMEncode as "HFLM.tok_encode()<br/>(lm_eval/models/huggingface.py)"
    participant PrefixCheck as "has_bos_prefix()<br/>(lm_eval/models/utils.py)"
    participant TokenizerBackend as "PreTrainedTokenizerBase<br/>(transformers)"
    
    NaturalInput->>HFLMEncode: "Provide prompt strings"
    HFLMEncode->>TokenizerBackend: "Decode bos_token_id"
    TokenizerBackend-->>HFLMEncode: "BOS token string"
    
    loop For each string in batch
        HFLMEncode->>PrefixCheck: "Check if string starts with BOS"
        PrefixCheck-->>HFLMEncode: "Boolean result"
        
        alt has_prefix is True
            HFLMEncode->>TokenizerBackend: "tokenizer(string, add_special_tokens=False)"
        else has_prefix is False
            HFLMEncode->>TokenizerBackend: "tokenizer(string, add_special_tokens=add_bos_token)"
        end
        TokenizerBackend-->>HFLMEncode: "Encoded token IDs"
    end
    
    HFLMEncode-->>NaturalInput: "List of token ID arrays"
```
**Sources:** [lm_eval/models/huggingface.py:803-854](), [lm_eval/models/utils.py:38]()

### vLLM Tokenization Integration

The `VLLM` backend [lm_eval/models/vllm_causallms.py:59]() leverages `has_bos_prefix` [lm_eval/models/vllm_causallms.py:24]() alongside vLLM's internal tokenizer mapping. It ensures prompt strings passed to `LLM.generate()` or scoring pipelines do not duplicate BOS sequences.

**Sources:** [lm_eval/models/vllm_causallms.py:24-72]()

---

## Prefix Token for Loglikelihood

When computing loglikelihoods on empty context strings (e.g., scoring the first token of a document), backends rely on a designated `prefix_token_id` [lm_eval/models/huggingface.py:95]().

### Resolution Order
1. **Explicit argument**: `prefix_token_id` provided during model initialization [lm_eval/models/huggingface.py:95]().
2. **BOS token fallback**: `tokenizer.bos_token_id` [lm_eval/models/huggingface.py:455]().
3. **EOS token fallback**: `tokenizer.eos_token_id` if BOS is unconfigured [lm_eval/models/huggingface.py:457]().

This ensures the model evaluation API [lm_eval/api/model.py:40]() receives a valid conditioning token even when input contexts are empty.

**Sources:** [lm_eval/models/huggingface.py:95, 452-458](), [lm_eval/models/vllm_causallms.py:73](), [lm_eval/api/model.py:40-95]()

---

## Specialized Tokenizer Handling

### Multimodal Tokenization
`HFMultimodalLM` [lm_eval/models/hf_vlms.py:30]() and `VLLM_VLM` [lm_eval/models/vllm_vlms.py:33]() extend standard tokenization by handling interleaved text and image tokens. They rely on processors (`transformers.AutoProcessor`) to manage placeholders like `<image>` [lm_eval/models/hf_vlms.py:23]() while maintaining consistent BOS rules.

### Steered Model Adapters
Feature-intervention adapters (such as Sparse Autoencoder wrappers) wrap core `HFLM` instances to inject steering vectors. They depend on the underlying `HFLM` tokenization routines to guarantee that token indices align perfectly with prompt offsets, including any prepended BOS tokens.

**Sources:** [lm_eval/models/hf_vlms.py:23-38](), [lm_eval/models/vllm_vlms.py:32-61]()

---

## Summary: Key Code Entities

| Entity Name | Code Location | Primary Role |
|-------------|---------------|--------------|
| `add_bos_token` | `HFLM`, `VLLM`, `NEURON_HF` constructors | User-facing parameter controlling BOS insertion behavior. |
| `has_bos_prefix` | `lm_eval/models/utils.py` | Utility function checking if text starts with the BOS token string. |
| `prefix_token_id` | `HFLM` property | Fallback token ID for empty-context loglikelihood scoring. |
| `tok_encode` | `HFLM` method | Encodes text with duplicate BOS suppression. |
| `_add_special_kwargs` | `lm_eval/models/utils.py` | Helper resolving `add_special_tokens` configuration. |

**Sources:** [lm_eval/models/huggingface.py:94, 452, 803](), [lm_eval/models/vllm_causallms.py:72](), [lm_eval/models/utils.py:35-38](), [lm_eval/models/neuron_optimum.py:147]()

---

# Page: Evaluation Features

# Evaluation Features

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



This page documents advanced evaluation capabilities that extend beyond the basic model-task-metric evaluation flow. These features enable sophisticated evaluation scenarios including few-shot learning, chat-based prompting, response post-processing, statistical analysis, performance optimization through caching, and distributed evaluation across multiple GPUs.

For basic evaluation flow, see [Core Architecture](#2). For task configuration syntax, see [Task Configuration](#3). For model backend details, see [Model Backends](#4). For result output and logging, see [Results and Logging](#6).

---

## Overview of Evaluation Features

The evaluation harness provides six major feature categories that enhance evaluation capabilities:

| Feature Category | Primary Purpose | Key Components | Child Page Link |
|-----------------|----------------|----------------|-----------------|
| **Few-Shot Sampling** | Select exemplars for in-context learning | `ContextSampler`, `FirstNSampler`, `fewshot_config` | [Few-Shot Sampling](#5.1) |
| **Chat Templates** | Format prompts for instruction-tuned models | `apply_chat_template`, `Message`, `fewshot_as_multiturn` | [Chat Templates and Multi-turn Prompts](#5.2) |
| **Response Filtering** | Post-process model outputs | `Filter` base class, `FilterEnsemble`, built-in filters | [Response Filtering](#5.3) |
| **Metrics & Aggregation** | Compute scores with statistical measures | `register_metric`, `register_aggregation`, `bootstrap_iters` | [Metrics and Aggregation](#5.4) |
| **Caching** | Cache requests and responses for efficiency | `CachingLM`, `cache_hook`, SQLite backend | [Caching System](#5.5) |
| **Distributed Evaluation** | Split workload across GPUs/nodes | `rank`, `world_size`, rank-based document splitting | [Distributed and Multi-GPU Evaluation](#5.6) |

These features are configured through the `simple_evaluate()` and `evaluate()` functions in [lm_eval/evaluator.py:55-160]() and task YAML configurations.

Sources: [lm_eval/evaluator.py:55-160](), [lm_eval/api/task.py:51-56]()

---

## 5.1 Few-Shot Sampling

Few-shot sampling selects exemplar documents from a training or validation set to provide in-context learning examples. The framework supports multiple sampling strategies through the `ContextSampler` abstraction. For detailed implementation, configuration options, and custom samplers, see [Few-Shot Sampling](#5.1).

### Sampler Architecture

```mermaid
graph TB
    subgraph "Natural Language Space: Task Configuration"
        ConfigInput["Task YAML fewshot_config"] --> NumFewshot["num_fewshot: int"]
        ConfigInput --> SamplerChoice["sampler: default | first_n"]
    end

    subgraph "Code Entity Space: Sampler Classes"
        ContextSampler["ContextSampler<br/>(lm_eval.api.samplers)"]
        FirstNSampler["FirstNSampler<br/>(lm_eval.api.samplers)"]
        
        ContextSampler --> FirstNSampler
    end
    
    subgraph "Execution & Randomness"
        TaskDocs["training_docs() / validation_docs()<br/>lm_eval.api.task.Task"] --> SamplerInstance["sampler.sample(n, eval_doc)"]
        FewshotSeed["fewshot_random_seed: int"] --> TaskRnd["task.fewshot_rnd<br/>(random.Random)"]
    end

    NumFewshot --> SamplerInstance
    SamplerChoice --> ContextSampler
    TaskRnd --> SamplerInstance
```

**Diagram: Bridging user few-shot configuration to sampler classes and execution flow**
Sources: [lm_eval/api/task.py:121-123]()

---

## 5.2 Chat Templates and Multi-turn Prompts

Chat templates format prompts for instruction-tuned models that expect conversation-style inputs. The framework supports both single-turn and multi-turn few-shot formatting via the `Message` dataclass [lm_eval/api/utils.py:35-41](). For details on chat template integration, message sequencing, and custom formatting, see [Chat Templates and Multi-turn Prompts](#5.2).

### Message Structure and Flow

```mermaid
graph TB
    subgraph "Natural Language Space: Conversational Prompts"
        UserPrompt["System & User Instructions"] --> ChatTurn["Multi-turn Conversation"]
    end

    subgraph "Code Entity Space: Data Structures & Methods"
        Msg["Message<br/>(lm_eval.api.utils)"] --> Role["role: 'system' | 'user' | 'assistant'"]
        Msg --> Content["content: str"]
        
        ChatHistory["List[Message]"] --> ApplyTemplate["apply_chat_template()<br/>lm_eval.models"]
    end

    ChatTurn --> ChatHistory
    ApplyTemplate --> FewshotTurn["fewshot_as_multiturn: bool"]
```

**Diagram: Bridging conversational prompt specification to Message classes and chat template application**
Sources: [lm_eval/evaluator.py:74-76](), [lm_eval/api/utils.py:35-41]()

---

## 5.3 Response Filtering

Response filtering post-processes model outputs before metric calculation, allowing extraction of answers from free-form generation. For details on built-in filters, custom filter implementation, and composition via `FilterEnsemble`, see [Response Filtering](#5.3).

* **`Filter`**: Abstract base class for all filter implementations.
* **`FilterEnsemble`**: Coordinates sequential execution of multiple filters on model outputs [lm_eval/api/task.py:44]().
* **Built-in Filters**: Includes regex extraction, token stripping, and `take_first`.

Sources: [lm_eval/api/task.py:44](), [lm_eval/api/registry.py:78-79]()

---

## 5.4 Metrics and Aggregation

The metrics system computes per-sample scores and aggregates them into task-level statistics. It provides a registry-based architecture for extensibility and built-in statistical measures including bootstrap confidence intervals via `bootstrap_iters` [lm_eval/evaluator.py:69](). For custom metric registration and aggregation functions, see [Metrics and Aggregation](#5.4).

* **`metric_registry`**: Stores functions that calculate per-instance scores [lm_eval/api/registry.py:65]().
* **`aggregation_registry`**: Stores functions like `mean`, `median`, and `perplexity` [lm_eval/api/metrics.py:22-61]().
* **`higher_is_better_registry`**: Tracks metric polarity for evaluation tables [lm_eval/api/registry.py:67]().

Sources: [lm_eval/api/metrics.py:22-191](), [lm_eval/api/registry.py:65-89](), [lm_eval/evaluator.py:69]()

---

## 5.5 Caching System

The caching system avoids redundant model inference by storing request-response pairs in a SQLite database. For instructions on cache management, clearing, and backend configuration, see [Caching System](#5.5).

* **`CachingLM`**: Wrapper class intercepting model calls for cache lookups.
* **`cache_hook`**: Interface managing state between model execution and storage.
* **SQLite Backend**: Persistent store enabled via `use_cache` [lm_eval/evaluator.py:105-106]().

Sources: [lm_eval/evaluator.py:63-66](), [lm_eval/evaluator.py:105-112](), [lm_eval/caching/cache.py:16]()

---

## 5.6 Distributed and Multi-GPU Evaluation

The distributed evaluation system splits evaluation workloads across multiple GPUs or nodes using rank-based document splitting and result gathering. For details on `accelerate` integration and synchronization, see [Distributed and Multi-GPU Evaluation](#5.6).

1. **Document Splitting**: Tasks partition their `Instance` list based on the process `rank` and `world_size`.
2. **Result Gathering**: Results are aggregated across all ranks to rank 0 for final reporting [lm_eval/evaluator.py:159-160]().
3. **Accelerate Integration**: Seamless support for multi-node PyTorch runner environments.

Sources: [lm_eval/evaluator.py:159-160](), [lm_eval/utils.py:239-240]()

---

# Page: Few-Shot Sampling

# Few-Shot Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/api/samplers.py](lm_eval/api/samplers.py)
- [lm_eval/api/utils.py](lm_eval/api/utils.py)
- [lm_eval/config/task.py](lm_eval/config/task.py)
- [lm_eval/defaults.py](lm_eval/defaults.py)
- [lm_eval/tasks/arc/arc_challenge_chat.yaml](lm_eval/tasks/arc/arc_challenge_chat.yaml)
- [lm_eval/tasks/arithmetic/README.md](lm_eval/tasks/arithmetic/README.md)
- [lm_eval/tasks/llama3/instruct/mmlu/_continuation_template_yaml](lm_eval/tasks/llama3/instruct/mmlu/_continuation_template_yaml)
- [lm_eval/tasks/llama3/instruct/mmlu_pro/_default_template_yaml](lm_eval/tasks/llama3/instruct/mmlu_pro/_default_template_yaml)
- [lm_eval/tasks/llama3/instruct/mmlu_pro/_mmlu_pro.yaml](lm_eval/tasks/llama3/instruct/mmlu_pro/_mmlu_pro.yaml)
- [lm_eval/tasks/longbench/utils.py](lm_eval/tasks/longbench/utils.py)
- [lm_eval/tasks/mmlu_pro/README.md](lm_eval/tasks/mmlu_pro/README.md)
- [lm_eval/tasks/mmlu_pro/_default_template_yaml](lm_eval/tasks/mmlu_pro/_default_template_yaml)
- [lm_eval/tasks/mmlu_pro/mmlu_pro_biology.yaml](lm_eval/tasks/mmlu_pro/mmlu_pro_biology.yaml)
- [lm_eval/tasks/mmlu_pro/mmlu_pro_business.yaml](lm_eval/tasks/mmlu_pro/mmlu_pro_business.yaml)
- [lm_eval/tasks/mmlu_pro/mmlu_pro_chemistry.yaml](lm_eval/tasks/mmlu_pro/mmlu_pro_chemistry.yaml)
- [lm_eval/tasks/mmlu_pro/mmlu_pro_computer_science.yaml](lm_eval/tasks/mmlu_pro/mmlu_pro_computer_science.yaml)
- [lm_eval/tasks/mmlu_pro/mmlu_pro_economics.yaml](lm_eval/tasks/mmlu_pro/mmlu_pro_economics.yaml)
- [lm_eval/tasks/mmlu_pro/mmlu_pro_engineering.yaml](lm_eval/tasks/mmlu_pro/mmlu_pro_engineering.yaml)
- [lm_eval/tasks/mmlu_pro/mmlu_pro_health.yaml](lm_eval/tasks/mmlu_pro/mmlu_pro_health.yaml)
- [lm_eval/tasks/mmlu_pro/mmlu_pro_history.yaml](lm_eval/tasks/mmlu_pro/mmlu_pro_history.yaml)
- [lm_eval/tasks/mmlu_pro/mmlu_pro_law.yaml](lm_eval/tasks/mmlu_pro/mmlu_pro_law.yaml)
- [lm_eval/tasks/mmlu_pro/utils.py](lm_eval/tasks/mmlu_pro/utils.py)
- [tests/models/test_model_utils.py](tests/models/test_model_utils.py)
- [tests/test_fewshot_context.py](tests/test_fewshot_context.py)
- [tests/test_prompt.py](tests/test_prompt.py)
- [tests/test_samplers.py](tests/test_samplers.py)

</details>



## Purpose and Scope

Few-shot sampling controls how example demonstrations are selected and formatted when constructing prompts for language model evaluation. This system determines which documents from the fewshot split are included as in-context examples before the target question, enabling models to learn from demonstrations at inference time.

This page covers the sampling strategy selection, configuration options, and document selection process. For information about how selected examples are formatted into prompts with delimiters and chat templates, see [Chat Templates and Multi-turn Prompts](#5.2). For the complete prompt construction pipeline, see [Task System and TaskManager](#2.3).

Sources: [lm_eval/api/samplers.py:1-144](), [lm_eval/config/task.py:21-79]()

## Sampler Architecture

The sampling system provides a pluggable architecture for selecting few-shot examples from a document pool. All samplers inherit from `ContextSampler` and implement a `sample()` method that returns a list of documents.

```mermaid
graph TB
    subgraph "Sampler Registry"
        Registry["SAMPLER_REGISTRY<br/>lm_eval/api/samplers.py:132-135"]
        GetSampler["get_sampler(name: str)<br/>lm_eval/api/samplers.py:138-145"]
    end
    
    subgraph "Sampler Classes"
        ContextSampler["ContextSampler<br/>lm_eval/api/samplers.py:17-101"]
        FirstNSampler["FirstNSampler<br/>lm_eval/api/samplers.py:104-115"]
        BalancedSampler["BalancedSampler<br/>lm_eval/api/samplers.py:117-125"]
    end
    
    subgraph "Sampler API Methods"
        Init["__init__(df, rnd, fewshot_indices)<br/>lm_eval/api/samplers.py:18-29"]
        Sample["sample(n, eval_doc, df)<br/>lm_eval/api/samplers.py:31-75"]
        SetRnd["set_rnd(rnd)<br/>lm_eval/api/samplers.py:77-79"]
        ReplaceDf["replace_df(df)<br/>lm_eval/api/samplers.py:81-84"]
        FewshotDocs["fewshot_docs()<br/>lm_eval/api/samplers.py:86-93"]
    end
    
    Registry -->|"'default'"| ContextSampler
    Registry -->|"'first_n'"| FirstNSampler
    Registry -.->|"'balanced'"| BalancedSampler
    
    GetSampler --> Registry
    
    ContextSampler --> Init
    ContextSampler --> Sample
    ContextSampler --> SetRnd
    ContextSampler --> ReplaceDf
    ContextSampler --> FewshotDocs
    
    FirstNSampler -.inherits.-> ContextSampler
    FirstNSampler -->|overrides| Sample
```

Sources: [lm_eval/api/samplers.py:17-144]()

### ContextSampler (Default)

The default sampler performs random sampling with a controllable random seed. When an `eval_doc` is provided (typically when fewshot and test splits are identical), it ensures the evaluation document is excluded from the sampled examples.

**Key behaviors:**
- Random sampling using `Random(rnd)` for reproducibility [lm_eval/api/samplers.py:26]().
- Automatically excludes `eval_doc` when sampling if splits match [lm_eval/api/samplers.py:59-62]().
- Supports `fewshot_indices` to constrain the sampling pool [lm_eval/api/samplers.py:90-93]().
- Returns exactly `n` documents or handles duplicate overlap headroom safely [lm_eval/api/samplers.py:64-74]().

Sources: [lm_eval/api/samplers.py:17-101]()

### FirstNSampler

`FirstNSampler` returns the first `n` documents from the pool in their original order, providing deterministic behavior regardless of random seed. This is used for benchmarks with canonical few-shot examples like MMLU and CMMLU.

**Key behaviors:**
- Always returns documents at indices `[:n]` [lm_eval/api/samplers.py:114]().
- Ignores random seeds and handles evaluation document exclusion via `rm_eval_doc()` [lm_eval/api/samplers.py:110]().
- Raises assertion if `n` exceeds available documents [lm_eval/api/samplers.py:111-113]().

Sources: [lm_eval/api/samplers.py:104-115]()

## FewshotConfig Data Structure

`FewshotConfig` is a dataclass that controls all aspects of few-shot example selection and formatting. It inherits defaults from the parent `TaskConfig` but can override specific fields for few-shot examples.

```mermaid
graph LR
    subgraph "TaskConfig Fields"
        TC_Split["fewshot_split<br/>lm_eval/config/task.py:97-99"]
        TC_Delim["fewshot_delimiter<br/>target_delimiter<br/>lm_eval/config/task.py:112-113"]
        TC_Format["doc_to_text<br/>doc_to_target<br/>doc_to_choice<br/>lm_eval/config/task.py:103-108"]
    end
    
    subgraph "FewshotConfig Override Fields"
        FC_Sampler["sampler: str<br/>lm_eval/config/task.py:30"]
        FC_Split["split: str | None<br/>lm_eval/config/task.py:31"]
        FC_Indices["fewshot_indices: list[int] | None<br/>lm_eval/config/task.py:33"]
        FC_Samples["samples: list[dict] | Callable<br/>lm_eval/config/task.py:34"]
        FC_Format["doc_to_text<br/>doc_to_target<br/>doc_to_choice<br/>lm_eval/config/task.py:36-38"]
        FC_Delim["fewshot_delimiter<br/>target_delimiter<br/>gen_prefix<br/>lm_eval/config/task.py:39-41"]
    end
    
    subgraph "Usage"
        TaskCfg["TaskConfig.fewshot_config<br/>lm_eval/config/task.py:114"]
        PostInit["FewshotConfig.from_dict()<br/>lm_eval/config/task.py:50-78"]
    end
    
    TC_Split -.inherits.-> FC_Split
    TC_Delim -.inherits.-> FC_Delim
    TC_Format -.inherits.-> FC_Format
    
    FC_Sampler --> TaskCfg
    FC_Split --> TaskCfg
    FC_Indices --> TaskCfg
    FC_Samples --> TaskCfg
    FC_Format --> TaskCfg
    FC_Delim --> TaskCfg
    
    TaskCfg --> PostInit
```

Sources: [lm_eval/config/task.py:21-79](), [lm_eval/config/task.py:154-168]()

### Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `sampler` | `str` | `"default"` | Sampler name from registry (`"default"` or `"first_n"`) [lm_eval/config/task.py:30]() |
| `split` | `str \| None` | `None` | Override dataset split for fewshot examples [lm_eval/config/task.py:31]() |
| `fewshot_indices` | `list[int] \| None` | `None` | Constrain sampling to specific document indices [lm_eval/config/task.py:33]() |
| `samples` | `list[dict] \| Callable \| None` | `None` | Explicit examples (bypasses dataset loading) [lm_eval/config/task.py:34]() |
| `doc_to_text` | `str \| Callable \| None` | `None` | Override question formatting for examples [lm_eval/config/task.py:36]() |
| `doc_to_target` | `str \| Callable \| None` | `None` | Override answer formatting for examples [lm_eval/config/task.py:38]() |
| `doc_to_choice` | Various | `None` | Override choice extraction for examples [lm_eval/config/task.py:37]() |
| `fewshot_delimiter` | `str \| None` | `None` | Override separator between examples [lm_eval/config/task.py:40]() |
| `target_delimiter` | `str \| None` | `None` | Override separator between question and answer [lm_eval/config/task.py:41]() |
| `gen_prefix` | `str \| None` | `None` | Override generation prefix for examples [lm_eval/config/task.py:39]() |

Sources: [lm_eval/config/task.py:21-41]()

## Sampling Process Flow

The sampling process integrates with the prompt construction pipeline. The following diagram maps the logical sampling workflow to the underlying codebase functions and classes:

```mermaid
graph TB
    subgraph "Dataset Layer"
        Dataset["HuggingFace Dataset<br/>load_dataset()"]
        Split["Extract fewshot_split<br/>TaskConfig.fewshot_split"]
        DocPool["Document Pool<br/>list[dict]"]
    end
    
    subgraph "Sampler Instantiation"
        FewshotCfg["FewshotConfig<br/>lm_eval/config/task.py:21"]
        GetSamplerCls["get_sampler(name)<br/>lm_eval/api/samplers.py:138-145"]
        SamplerInit["ContextSampler<br/>lm_eval/api/samplers.py:17-29"]
        FilterDocs["fewshot_docs()<br/>lm_eval/api/samplers.py:86-93"]
    end
    
    subgraph "Execution Layer"
        SampleCall["ContextSampler.sample(n, eval_doc)<br/>lm_eval/api/samplers.py:31-75"]
        RmEval["rm_eval_doc()<br/>lm_eval/api/samplers.py:95-101"]
        SampledDocs["Sampled Documents<br/>Sequence[dict]"]
    end
    
    Dataset --> Split
    Split --> DocPool
    
    FewshotCfg --> GetSamplerCls
    GetSamplerCls --> SamplerInit
    DocPool --> SamplerInit
    SamplerInit --> FilterDocs
    
    FilterDocs --> SampleCall
    SampleCall --> RmEval
    RmEval --> SampledDocs
```

Sources: [lm_eval/api/samplers.py:31-101](), [lm_eval/config/task.py:21-79]()

### Evaluation Document Exclusion

When the fewshot split and test split are identical, the system automatically passes the current evaluation document to the sampler to prevent data contamination. The sampler's `rm_eval_doc()` static method handles exclusion by filtering out the document from the sampled pool [lm_eval/api/samplers.py:59-62](), [lm_eval/api/samplers.py:95-101]().

Sources: [lm_eval/api/samplers.py:59-62](), [lm_eval/api/samplers.py:95-101]()

## Configuration Examples

### First-N Deterministic Sampling (MMLU-Pro)

MMLU-Pro uses the `first_n` sampler to ensure that canonical few-shot examples are used consistently across evaluation runs [lm_eval/tasks/mmlu_pro/_default_template_yaml:4-7]().

```yaml
dataset_path: TIGER-Lab/MMLU-Pro
fewshot_split: validation
fewshot_config:
  sampler: first_n
  doc_to_text: !function utils.fewshot_to_text
  doc_to_target: !function utils.fewshot_to_target
num_fewshot: 5
```

Sources: [lm_eval/tasks/mmlu_pro/_default_template_yaml:1-8]()

### Override Formatting for Examples

Tasks can configure alternate text extraction rules for few-shot examples versus evaluation documents [lm_eval/tasks/llama3/instruct/mmlu_pro/_default_template_yaml:4-8]().

```yaml
dataset_path: TIGER-Lab/MMLU-Pro
output_type: generate_until
fewshot_split: validation
fewshot_config:
    sampler: first_n
    doc_to_target: !function utils.fewshot_to_text
num_fewshot: 5
```

Sources: [lm_eval/tasks/llama3/instruct/mmlu_pro/_default_template_yaml:1-10]()

## Reproducibility and Random Seeds

The sampling system supports reproducible few-shot selection through explicit random seed control. Each `ContextSampler` instance initializes its own internal `Random` object using the provided seed value [lm_eval/api/samplers.py:22-26]().

Sources: [lm_eval/api/samplers.py:22-26](), [lm_eval/api/samplers.py:77-79]()

## Integration with Prompt Construction

The sampler outputs document dictionaries that are passed into prompt generation utilities:
- **`Message`**: Dataclass representing a chat turn with role, content, and plain-text rendering delimiters (`_delimiter`) [lm_eval/api/utils.py:33-59]().
- **`maybe_delimit`**: Helper combining prefix and suffix strings while managing whitespace boundaries [lm_eval/api/utils.py:7-17]().
- **`multiturn_to_singleturn`**: Utility for flattening multi-turn dialogue into a single-turn user prompt when evaluating models without native multi-turn chat templates [lm_eval/api/utils.py:65-84]().

Sources: [lm_eval/api/utils.py:7-84](), [tests/test_fewshot_context.py:29-179]()

---

# Page: Chat Templates and Multi-turn Prompts

# Chat Templates and Multi-turn Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/API_guide.md](docs/API_guide.md)
- [docs/chat-template-readme.md](docs/chat-template-readme.md)
- [docs/decontamination.md](docs/decontamination.md)
- [lm_eval/api/samplers.py](lm_eval/api/samplers.py)
- [lm_eval/api/utils.py](lm_eval/api/utils.py)
- [lm_eval/models/anthropic_llms.py](lm_eval/models/anthropic_llms.py)
- [lm_eval/models/api_models.py](lm_eval/models/api_models.py)
- [lm_eval/models/litellm_llms.py](lm_eval/models/litellm_llms.py)
- [lm_eval/models/openai_completions.py](lm_eval/models/openai_completions.py)
- [lm_eval/models/textsynth.py](lm_eval/models/textsynth.py)
- [lm_eval/tasks/arc/arc_challenge_chat.yaml](lm_eval/tasks/arc/arc_challenge_chat.yaml)
- [lm_eval/tasks/arithmetic/README.md](lm_eval/tasks/arithmetic/README.md)
- [lm_eval/tasks/llama3/instruct/mmlu/_continuation_template_yaml](lm_eval/tasks/llama3/instruct/mmlu/_continuation_template_yaml)
- [lm_eval/tasks/llama3/instruct/mmlu_pro/_default_template_yaml](lm_eval/tasks/llama3/instruct/mmlu_pro/_default_template_yaml)
- [lm_eval/tasks/llama3/instruct/mmlu_pro/_mmlu_pro.yaml](lm_eval/tasks/llama3/instruct/mmlu_pro/_mmlu_pro.yaml)
- [tests/models/test_api.py](tests/models/test_api.py)
- [tests/models/test_litellm.py](tests/models/test_litellm.py)
- [tests/test_prompt.py](tests/test_prompt.py)
- [tests/test_samplers.py](tests/test_samplers.py)

</details>



This document explains how to format evaluation prompts for instruction-tuned models that expect conversational message formats (e.g., models fine-tuned with system/user/assistant role distinctions). The chat template system enables evaluation of these models in their native format while maintaining compatibility with plain-text evaluation setups.

---

## Purpose and Scope

The chat template system addresses the evaluation of models trained with structured conversation formats. Modern instruction-tuned models often expect inputs formatted as sequences of messages with distinct roles (`system`, `user`, `assistant`), rather than plain concatenated text. This system provides:

- **Chat-aware prompt formatting**: Converts evaluation prompts into message sequences.
- **Multi-turn few-shot examples**: Formats few-shot demonstrations as conversational turns.
- **System instruction support**: Prepends custom system messages to prompts.
- **Dual rendering**: Supports both chat format (for compatible models) and plain text fallback.
- **API-specific handling**: Specialized formatting for JSON-based chat strings and multimodal prompts via `JsonChatStr` and `create_image_prompt`.

---

## Key Concepts

### Chat Templates vs Plain Text

**Plain text evaluation** concatenates all prompt components into a single string:
```text
Question: What is 2+2?
Answer: 4

Question: What is 3+3?
Answer:
```

**Chat-formatted evaluation** structures the same content as a message sequence:
```json
[
  {"role": "user", "content": "Question: What is 2+2?"},
  {"role": "assistant", "content": "Answer: 4"},
  {"role": "user", "content": "Question: What is 3+3?"},
  {"role": "assistant", "content": "Answer:"}
]
```

### The Message Data Structure and JsonChatStr

Internally, prompts are structured and tracked using utility types like `JsonChatStr`, which wraps JSON-encoded chat strings for API-based model requests.

```python
class JsonChatStr(NamedTuple):
    prompt: str

    def encode(self, encoding):
        return self.prompt.encode(encoding)
```
**Sources**: `lm_eval/models/api_models.py:55-60`()

When multimodal inputs (such as images) are present, `create_image_prompt` encodes PIL images into base64 and embeds them inside the message content dictionary:
```python
def create_image_prompt(
    imgs: list["Image.Image"], chat: dict, fmt: str = "PNG"
) -> dict:
    ...
```
**Sources**: `lm_eval/models/api_models.py:62-102`()

---

## Configuration Options

### EvaluatorConfig and Task Parameters

The framework accepts several options to control chat templates and instructions:
- **`system_instruction`**: Custom system instructions prepended to the message history.
- **`apply_chat_template`**: Applies a chat template via the tokenizer or predefined template strings.
- **`fewshot_as_multiturn`**: Formats few-shot demonstrations as multi-turn dialogue.

Tasks define their formatting parameters in YAML configurations (e.g., `_default_template_yaml` for MMLU-Pro), specifying `doc_to_text`, `doc_to_target`, and `fewshot_config` [lm_eval/tasks/llama3/instruct/mmlu_pro/_default_template_yaml:1-33]().

**Sources**: `lm_eval/tasks/llama3/instruct/mmlu_pro/_default_template_yaml:1-34]()`, `docs/API_guide.md:1-127()`

---

## Message Construction Flow

The system builds prompts in stages, constructing message objects that can be rendered as either chat structures or plain text.

**Natural Language to Code Entity Space: Prompt Construction**
```mermaid
graph TB
    Doc["DatasetDocument"]
    
    subgraph "Few-Shot Phase"
        FSDoc["FewShotSamples"]
        ContextSampler["ContextSampler.sample()"]
        FSMsg["MessageRoleUserOrAssistant"]
    end
    
    subgraph "Test Phase"
        TestMsg["TestMessageRoleUser"]
    end
    
    subgraph "System Phase"
        SysInst["SystemInstructionConfig"]
        SysMsg["MessageRoleSystem"]
    end
    
    Concat["ListMessageSequence"]
    
    subgraph "Rendering Logic"
        ChatFmt["TemplateLM.apply_chat_template()"]
        PlainFmt["MessagesToTextRenderer()"]
    end
    
    Output["FinalModelInputJSONOrString"]
    
    Doc --> TestMsg
    FSDoc --> ContextSampler
    ContextSampler --> FSMsg
    SysInst --> SysMsg
    
    SysMsg --> Concat
    FSMsg --> Concat
    TestMsg --> Concat
    
    Concat --> ChatFmt
    Concat --> PlainFmt
    ChatFmt --> Output
    PlainFmt --> Output
```
**Sources**: `lm_eval/api/samplers.py:17-67]`, `docs/API_guide.md:1-172()`

---

## API Model Implementation

API-based models handle chat templates via specialized request payloads in subclasses of `TemplateAPI`.

**Code Entity Space: API Request Payload Flow**
```mermaid
graph TD
    subgraph "Input Preparation"
        M["MessagesListDict"]
        T["TemplateLM.apply_chat_template()"]
    end

    subgraph "Payload Generation"
        LC["LocalChatCompletion._create_payload()"]
        LComp["LocalCompletionsAPI._create_payload()"]
    end

    M --> T
    T --> LC
    T --> LComp

    LC --> P1["JSONPayloadMessagesField"]
    LComp --> P2["JSONPayloadPromptField"]

    subgraph "API Call"
        Post["requests.post()"]
    end

    P1 --> Post
    P2 --> Post
```
**Sources**: `lm_eval/models/openai_completions.py:61-96]`, `lm_eval/models/openai_completions.py:179-209]`, `lm_eval/models/api_models.py:105-144()`

### LocalChatCompletion vs LocalCompletionsAPI
- **`LocalCompletionsAPI`**: Accepts string prompts, tokenized inputs, or lists of dictionaries, formatting them into the `prompt` payload key `[lm_eval/models/openai_completions.py:61-96]()`.
- **`LocalChatCompletion`**: Requires messages as `list[dict]` and passes them directly to the `messages` field `[lm_eval/models/openai_completions.py:179-209]()`. It enforces a batch size of 1 since chat completion endpoints generally do not support batching `[lm_eval/models/openai_completions.py:173-177]()`.

---

## Multi-turn Sampling

Few-shot examples are managed by sampling classes defined in `lm_eval/api/samplers.py`:
- **`ContextSampler`**: Randomly samples `n` examples from the few-shot pool while avoiding data leakage from the evaluation document `[lm_eval/api/samplers.py:17-102]()`.
- **`FirstNSampler`**: Extracts the first `n` examples sequentially, commonly used for benchmarks like MMLU and CMMLU `[lm_eval/api/samplers.py:104-115]()`.

**Sources**: `lm_eval/api/samplers.py:17-115()`

---

## Thinking and Reasoning Models

For reasoning-oriented or "thinking" models, chat wrappers and model backends support specialized arguments such as `think_end_token` to delimit internal reasoning traces from final task responses `[lm_eval/models/openai_completions.py:143-172]()`.

**Sources**: `lm_eval/models/openai_completions.py:143-172()`

---

# Page: Response Filtering

# Response Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/filters/__init__.py](lm_eval/filters/__init__.py)
- [lm_eval/filters/decontamination.py](lm_eval/filters/decontamination.py)
- [lm_eval/filters/extraction.py](lm_eval/filters/extraction.py)
- [lm_eval/filters/selection.py](lm_eval/filters/selection.py)
- [lm_eval/filters/transformation.py](lm_eval/filters/transformation.py)
- [lm_eval/tasks/afrobench/masakhaner/README.md](lm_eval/tasks/afrobench/masakhaner/README.md)
- [lm_eval/tasks/afrobench/masakhaner/prompt_1/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_1/masakhaner)
- [lm_eval/tasks/afrobench/masakhaner/prompt_2/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_2/masakhaner)
- [lm_eval/tasks/afrobench/masakhaner/prompt_3/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_3/masakhaner)
- [lm_eval/tasks/afrobench/masakhaner/prompt_4/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_4/masakhaner)
- [lm_eval/tasks/afrobench/masakhaner/prompt_5/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_5/masakhaner)
- [lm_eval/tasks/bbh/cot_zeroshot/utils.py](lm_eval/tasks/bbh/cot_zeroshot/utils.py)
- [lm_eval/tasks/bbh/zeroshot/utils.py](lm_eval/tasks/bbh/zeroshot/utils.py)
- [lm_eval/tasks/mmlu/flan_cot_zeroshot/utils.py](lm_eval/tasks/mmlu/flan_cot_zeroshot/utils.py)
- [lm_eval/tasks/mmlu/flan_n_shot/generative/utils.py](lm_eval/tasks/mmlu/flan_n_shot/generative/utils.py)
- [tests/test_bbh_filters.py](tests/test_bbh_filters.py)
- [tests/test_filters.py](tests/test_filters.py)

</details>



This page details the response filtering subsystem (`lm_eval/filters/`) in the `lm-evaluation-harness`. The filtering system acts as an intermediate processing layer between raw model generation outputs (`Instance.resps`) and the metric evaluation engine. Filters parse, clean, transform, or select model responses to match the format expected by task metrics.

---

## Overview and Architecture

The response filtering framework processes raw model generations (`list[list[str]]`) through modular pipelines. Each task configures its filtering steps using `filter_list` entries in its YAML configuration, which are instantiated as `FilterEnsemble` objects [lm_eval/filters/__init__.py:11-24]().

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        RawModelOutput["Raw Model Responses"]
        ParsedAnswers["Extracted Answer Tokens"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RawResps["Instance.resps"] --> FE["FilterEnsemble"]
        TaskYaml["Task YAML filter_list"] --> BuildEns["build_filter_ensemble()"]
        BuildEns --> Reg["get_filter()"]
        Reg --> Ext["RegexFilter"]
        Reg --> Trn["MapFilter"]
        Reg --> Sel["TakeFirstFilter"]
        Ext --> FE
        Trn --> FE
        Sel --> FE
        FE --> FilteredResps["Instance.filtered_resps"]
    end

    RawModelOutput --> RawResps
    FilteredResps --> ParsedAnswers
```

**Diagram: Filter Architecture Bridging Natural Language to Code Entities**

Sources: [lm_eval/filters/__init__.py:11-24](), [lm_eval/api/filter.py:34-56]()

---

## Filter Base Class and Ensemble Pipeline

### Base Class (`Filter`)
All built-in and custom filters inherit from the abstract `Filter` base class, which defines the interface for response transformation:

```python
class Filter(ABC):
    @abstractmethod
    def apply(self, resps: Iterable[Sequence[str]], docs: Sequence[dict[str, Any]]) -> Iterable[list[str]]:
        pass
```

### Ensemble Pipeline (`FilterEnsemble`)
The `FilterEnsemble` class chains multiple `Filter` instances together, passing the output of one filter sequentially into the next [lm_eval/filters/__init__.py:11-24]().

```mermaid
sequenceDiagram
    participant Task as Task
    participant FE as FilterEnsemble
    participant F1 as RegexFilter
    participant F2 as TakeFirstFilter

    Task->>FE: apply(resps, docs)
    Note over FE: Iterate through registered filters
    FE->>F1: apply(resps, docs)
    F1-->>FE: inter_resps
    FE->>F2: apply(inter_resps, docs)
    F2-->>FE: final_resps
    FE-->>Task: store in Instance.filtered_resps
```

**Diagram: FilterEnsemble Execution Sequence**

Sources: [lm_eval/filters/__init__.py:11-24](), [lm_eval/api/filter.py:34-56]()

---

## Built-In Filter Categories

Filters are categorized into three primary modules: extraction, transformation, and selection.

### 1. Extraction Filters (`lm_eval/filters/extraction.py`)
Extraction filters isolate structured targets from unstructured text:
- `RegexFilter`: Uses compiled regular expressions (`re.compile`) to extract matched capture groups, falling back to a configurable default value (`fallback`) if no match is found [lm_eval/filters/extraction.py:16-62]().
- `MultiChoiceRegexFilter`: Extends `RegexFilter` to handle multiple-choice answer extraction, incorporating fallback heuristics for prompt option parsing [lm_eval/filters/extraction.py:123-155]().
- `WhitespaceFilter`: Strips leading and trailing whitespace using `resp.strip()` [lm_eval/filters/extraction.py:109-120]().
- `POSFilter`: Extracts part-of-speech tags from tagged token sequences [lm_eval/filters/extraction.py:66-106]().

Sources: [lm_eval/filters/extraction.py:1-187]()

### 2. Transformation Filters (`lm_eval/filters/transformation.py`)
Transformation filters alter text formatting or map values without modifying sequence lengths:
- `LowercaseFilter` / `UppercaseFilter`: Standardizes casing across model responses [lm_eval/filters/transformation.py:7-28]().
- `MapFilter`: Maps response strings to predefined values using a dictionary lookup with a fallback `default_value` [lm_eval/filters/transformation.py:32-58]().
- `SPANFilter`: Formats named entity recognition (NER) outputs into canonical entity-value pairings [lm_eval/filters/transformation.py:62-122]().

Sources: [lm_eval/filters/transformation.py:1-123]()

### 3. Selection Filters (`lm_eval/filters/selection.py`)
Selection filters reduce multiple generations per instance down to a specific subset:
- `TakeFirstFilter`: Discards all responses after the first generation (`r[0]`) [lm_eval/filters/selection.py:13-23]().
- `TakeKFilter`: Takes the first `k` responses, asserting that sufficient generations exist [lm_eval/filters/selection.py:27-40]().
- `MajorityVoteFilter`: Selects the most frequent response using `collections.Counter` [lm_eval/filters/selection.py:44-61]().

Sources: [lm_eval/filters/selection.py:1-61]()

---

## Specialized and Task-Specific Filters

Complex tasks (such as BBH or MasakhaNER) implement specialized subclasses or utility filters:
- `MapRegexFilter` and `NumberParseRegexFilter`: Found in task utility modules (e.g., `lm_eval/tasks/bbh/zeroshot/utils.py`), these map complex regex matches or convert English word numerals into digits using `word2number` [lm_eval/tasks/bbh/zeroshot/utils.py:57-144]().
- `DecontaminationFilter`: Placeholder filter structure designated for tracking training set contamination [lm_eval/filters/decontamination.py:5-25]().

Sources: [lm_eval/tasks/bbh/zeroshot/utils.py:57-144](), [lm_eval/filters/decontamination.py:5-25]()

---

# Page: Metrics and Aggregation

# Metrics and Evaluation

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
- [lm_eval/tasks/benchmarks/minerva_math.yaml](lm_eval/tasks/benchmarks/minerva_math.yaml)
- [lm_eval/tasks/leaderboard/math/_template_yaml](lm_eval/tasks/leaderboard/math/_template_yaml)
- [lm_eval/tasks/leaderboard/math/utils.py](lm_eval/tasks/leaderboard/math/utils.py)
- [lm_eval/tasks/minerva_math/README.md](lm_eval/tasks/minerva_math/README.md)
- [lm_eval/tasks/minerva_math/minerva_math_algebra.yaml](lm_eval/tasks/minerva_math/minerva_math_algebra.yaml)
- [lm_eval/tasks/minerva_math/utils.py](lm_eval/tasks/minerva_math/utils.py)
- [lm_eval/tasks/putnam_axiom/README.md](lm_eval/tasks/putnam_axiom/README.md)
- [lm_eval/tasks/putnam_axiom/putnam_axiom.yaml](lm_eval/tasks/putnam_axiom/putnam_axiom.yaml)
- [lm_eval/tasks/putnam_axiom/putnam_axiom_original.yaml](lm_eval/tasks/putnam_axiom/putnam_axiom_original.yaml)
- [lm_eval/tasks/putnam_axiom/putnam_axiom_variations.yaml](lm_eval/tasks/putnam_axiom/putnam_axiom_variations.yaml)
- [lm_eval/tasks/putnam_axiom/putnam_axiom_variations_org.yaml](lm_eval/tasks/putnam_axiom/putnam_axiom_variations_org.yaml)
- [lm_eval/tasks/putnam_axiom/utils.py](lm_eval/tasks/putnam_axiom/utils.py)
- [lm_eval/utils.py](lm_eval/utils.py)
- [scripts/zeno_visualize.py](scripts/zeno_visualize.py)
- [tests/scripts/test_zeno_visualize.py](tests/scripts/test_zeno_visualize.py)
- [tests/test_evaluator_utils.py](tests/test_evaluator_utils.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_minerva_math.py](tests/test_minerva_math.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

This document explains the metric calculation and aggregation system in `lm-evaluation-harness`. It covers how metrics are defined, registered, calculated per-document, and aggregated across all documents to produce final scores. This system is designed to be decoupled: metric functions determine individual performance on samples, while aggregation functions define how those samples summarize into a task-level score.

---

## Overview

The framework distinguishes between **metrics** and **aggregations**:

- **Metric functions** compute a score for a single document given the model's response. Most metric functions in the harness are "passthrough" functions that return raw comparison data (e.g., a 0/1 indicator or a tuple of prediction/reference).
- **Aggregation functions** combine per-document metric values into a single summary statistic (e.g., `mean`, `median`, `perplexity`).

This separation allows the same metric (e.g., accuracy comparison) to be aggregated in different ways (mean vs. median), and the same aggregation (e.g., mean) to be reused across hundreds of different metrics.

Sources: [lm_eval/api/metrics.py:1-60](), [lm_eval/api/registry.py:1-45]()

---

## Metric and Aggregation Registries

### Registry Architecture

The framework uses a centralized `Registry` class [lm_eval/api/registry.py:1-45]() to manage components. For metrics, it maintains several interconnected registries:

Title: Registry System Flow
```mermaid
graph TB
    subgraph "Registration Phase"
        METRIC_DEF["@register_metric<br/>(lm_eval/api/registry.py)"]
        AGG_DEF["@register_aggregation<br/>(lm_eval/api/registry.py)"]
    end
    
    subgraph "Registry Storage"
        METRIC_REGISTRY["metric_registry<br/>(str: Callable)"]
        AGG_REGISTRY["aggregation_registry<br/>(str: Callable)"]
        METRIC_AGG_REGISTRY["metric_agg_registry<br/>(str: str)"]
        HIB_REGISTRY["higher_is_better_registry<br/>(str: bool)"]
        DEFAULT_REGISTRY["DEFAULT_METRIC_REGISTRY<br/>(output_type: list)"]
    end
    
    subgraph "Retrieval Phase"
        GET_METRIC["get_metric()"]
        GET_AGG["get_aggregation()"]
        GET_METRIC_AGG["get_metric_aggregation()"]
        IS_HIB["is_higher_better()"]
    end
    
    METRIC_DEF --> METRIC_REGISTRY
    METRIC_DEF --> METRIC_AGG_REGISTRY
    METRIC_DEF --> HIB_REGISTRY
    
    AGG_DEF --> AGG_REGISTRY
    
    METRIC_REGISTRY --> GET_METRIC
    AGG_REGISTRY --> GET_AGG
    METRIC_AGG_REGISTRY --> GET_METRIC_AGG
    HIB_REGISTRY --> IS_HIB
```
Sources: [lm_eval/api/registry.py:58-89](), [lm_eval/api/metrics.py:13-14]()

**Registry Components**

| Registry | Purpose | Example Entry |
|----------|---------|---------------|
| `metric_registry` | Maps metric names to metric functions | `"acc" → acc_fn` |
| `aggregation_registry` | Maps aggregation names to functions | `"mean" → mean` |
| `metric_agg_registry` | Maps metric names to their default aggregation | `"acc" → "mean"` |
| `higher_is_better_registry` | Maps metric names to direction preference | `"acc" → True` |
| `DEFAULT_METRIC_REGISTRY` | Maps `OutputType` to default metrics | `"loglikelihood" → ["perplexity", "acc"]` |

Sources: [lm_eval/api/registry.py:58-89](), [lm_eval/api/metrics.py:13-14]()

---

## Standard Metrics

### Metric Registration

Metrics are registered using the `@register_metric` decorator [lm_eval/api/registry.py:79-82](). This decorator populates the metric, aggregation, and higher-is-better registries simultaneously.

```python
@register_metric(
    metric="acc",
    higher_is_better=True,
    output_type=["loglikelihood", "multiple_choice"],
    aggregation="mean",
)
def acc_fn(items):
    return items  # Standard passthrough
```
Sources: [lm_eval/api/metrics.py:176-184]()

### Built-in Metrics Table

| Metric Name | Output Types | Aggregation | Higher is Better | Purpose |
|-------------|--------------|-------------|------------------|---------|
| `acc` | loglikelihood, multiple_choice | mean | True | Accuracy (correct predictions) |
| `acc_norm` | loglikelihood, multiple_choice | mean | True | Length-normalized accuracy |
| `perplexity` | loglikelihood | perplexity | False | Model perplexity |
| `word_perplexity` | loglikelihood_rolling | weighted_perplexity | False | Per-word perplexity |
| `bleu` | generate_until | bleu | True | BLEU score (corpus-level) |
| `f1` | multiple_choice | f1 | True | F1 score aggregation |
| `brier_score` | multiple_choice | brier_score | False | Calibration score |

Sources: [lm_eval/api/metrics.py:166-214]()

---

## Standard Aggregations

### Aggregation Registration

Aggregations are registered via `@register_aggregation` [lm_eval/api/registry.py:79-82](). These functions take a list of values (produced by the metric function for every document) and return a single scalar.

| Aggregation Name | Implementation | Use Case |
|------------------|---------|----------|
| `mean` | `sum(arr) / len(arr)` | Standard averages |
| `nanmean` | `np.nanmean(arr)` | Averages ignoring `NaN` |
| `perplexity` | `math.exp(-mean(items))` | Perplexity from log-probs |
| `bleu` | `sacrebleu.corpus_bleu(...)` | Corpus-level translation |
| `matthews_corrcoef`| `sklearn.metrics.matthews_corrcoef` | Correlation for classification |

Sources: [lm_eval/api/metrics.py:22-154]()

---

## Metric Calculation Pipeline

### End-to-End Flow

The evaluation pipeline bridges the gap between raw model outputs and final aggregated scores through the `Evaluator` and `Task` classes.

Title: Evaluation Result Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        DOC["Document (Text/Target)"]
        PRED["Model Prediction (Text)"]
    end

    subgraph "Code Entity Space (lm_eval/api/task.py)"
        PROC_RES["ConfigurableTask.process_results()"]
        METRIC_FN["Metric Function (e.g., acc_fn)"]
        AGG_FN["Aggregation Function (e.g., mean)"]
    end

    subgraph "Code Entity Space (lm_eval/evaluator.py)"
        EVAL_LOOP["_process_results() loop"]
        RESULT_ACC["ResultAcc (Accumulator)"]
    end

    DOC --> PROC_RES
    PRED --> PROC_RES
    PROC_RES --> METRIC_FN
    METRIC_FN --> EVAL_LOOP
    EVAL_LOOP --> RESULT_ACC
    RESULT_ACC --> AGG_FN
    AGG_FN --> FINAL_SCORE["Final Score (Scalar)"]
```
Sources: [lm_eval/evaluator.py:18-26](), [lm_eval/api/task.py:1-50]()

### Per-Document Metric Calculation

During evaluation, `lm_eval/evaluator.py` iterates over model outputs. For every document, it calls `task.process_results(doc, results)` [lm_eval/api/task.py:1-50]().

1. **Extraction**: The task extracts the prediction from the `results` list (which contains outputs from `loglikelihood` or `generate_until`).
2. **Metric Invocation**: The task iterates through its metric functions.
3. **Storage**: The calculated value is returned to the evaluator and stored in a `ResultAcc` object [lm_eval/evaluator_utils.py:19](), which tracks results per task, metric, and filter.

Sources: [lm_eval/evaluator.py:18-26](), [lm_eval/evaluator_utils.py:19]()

### Aggregation and Final Results

Once all documents are processed, the aggregate evaluation metrics are computed.

1. **Aggregation Lookup**: Retrieves the function from the aggregation registry.
2. **Execution**: Applies the function to the full list of per-document scores.
3. **Standard Error**: If `bootstrap_iters > 0`, it calls `bootstrap_stderr` to calculate the variance of the aggregate.

Sources: [lm_eval/api/metrics.py:1-60]()

---

## Bootstrap Standard Error Calculation

The harness calculates the standard error of aggregated metrics using non-parametric bootstrapping.

Title: Bootstrap Standard Error Logic
```mermaid
sequenceDiagram
    participant Task as calculate_aggregate_metric()
    participant Metrics as lm_eval/api/metrics.py
    participant Worker as _bootstrap_internal

    Task->>Metrics: bootstrap_stderr(agg_fn, samples, iters)
    Metrics->>Metrics: Check multiprocessing availability
    alt Multiprocessing Enabled
        Metrics->>Worker: Spawn Pool workers
        Worker->>Worker: Resample with replacement (rnd.choices)
        Worker->>Worker: Apply agg_fn to resampled data
        Worker-->>Metrics: Return bootstrap distribution
    else Single Process
        Metrics->>Metrics: _bootstrap_internal_no_mp()
    end
    Metrics->>Metrics: sample_stddev(distribution)
    Metrics-->>Task: Return stderr
```
Sources: [lm_eval/api/metrics.py:1-60]()

**Key Implementation Details:**
- **Resampling**: Uses `random.choices(xs, k=len(xs))` to create a new sample of the same size with replacement.
- **Parallelization**: Bootstrapping is computationally expensive (default 100,000 iterations); the harness uses `multiprocessing.Pool` to distribute iterations across CPU cores.

Sources: [lm_eval/api/metrics.py:1-60]()

---

## Task Integration with Metrics

### ConfigurableTask Metric Initialization

When a task is initialized, it sets up its internal metric state:

1. **Metric List**: If `metric_list` is provided in YAML, it parses it. Otherwise, it loads defaults from `DEFAULT_METRIC_REGISTRY` [lm_eval/api/registry.py:59]().
2. **Registry Lookup**: For each metric name, it calls `get_metric()`, `get_aggregation()`, and `is_higher_better()` [lm_eval/api/registry.py:69-75]().
3. **Kwargs Handling**: Any extra keys in the YAML metric definition are stored and passed to the metric function at runtime.

Sources: [lm_eval/api/registry.py:58-83]()

### Custom Metrics and Aggregations

Users can define custom logic in two ways:
1. **Registry Registration**: Using `@register_metric` or `@register_aggregation` in a Python script.
2. **YAML Functions**: Using the `!function` directive to point to a specific Python function path.

```yaml
metric_list:
  - metric: !function my_utils.custom_metric
    aggregation: !function my_utils.custom_agg
    higher_is_better: true
```
Sources: [lm_eval/api/registry.py:79-82]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/caching/cache.py](lm_eval/caching/cache.py)
- [lm_eval/tasks/catalan_bench/phrases_va/_phrases_va_common](lm_eval/tasks/catalan_bench/phrases_va/_phrases_va_common)
- [lm_eval/tasks/catalan_bench/phrases_va/phrases_ca-va.yaml](lm_eval/tasks/catalan_bench/phrases_va/phrases_ca-va.yaml)
- [lm_eval/tasks/catalan_bench/phrases_va/phrases_va-ca.yaml](lm_eval/tasks/catalan_bench/phrases_va/phrases_va-ca.yaml)
- [lm_eval/tasks/model_written_evals/winogenerated/winogenerated](lm_eval/tasks/model_written_evals/winogenerated/winogenerated)
- [lm_eval/tasks/spanish_bench/phrases_es/_phrases_es_common](lm_eval/tasks/spanish_bench/phrases_es/_phrases_es_common)
- [lm_eval/tasks/spanish_bench/phrases_es/phrases_es-va.yaml](lm_eval/tasks/spanish_bench/phrases_es/phrases_es-va.yaml)
- [lm_eval/tasks/spanish_bench/phrases_es/phrases_va-es.yaml](lm_eval/tasks/spanish_bench/phrases_es/phrases_va-es.yaml)
- [scripts/requests_caching.py](scripts/requests_caching.py)
- [tests/test_cache.py](tests/test_cache.py)

</details>



## Purpose and Scope

This document describes the two-layer caching architecture in `lm-evaluation-harness` that accelerates evaluation by avoiding redundant computation. The system provides request-level caching for dataset processing and response-level caching for model outputs. For information about model implementations themselves, see [Model Interface](2.4). For details on task request building, see [Request Generation and Instance Lifecycle](2.2).

Sources: [lm_eval/caching/cache.py:1-50]()

---

## Overview

The `lm-evaluation-harness` implements a dual caching strategy to minimize redundant computation during evaluation:

1.  **Request Cache**: Stores pre-built `Instance` objects (dataset requests with prompts and few-shot context) using `dill` and filesystem persistence via `lm_eval/caching/cache.py` [lm_eval/caching/cache.py:53-75]().
2.  **Response Cache**: Stores model outputs (loglikelihoods, generated text) using `SqliteDict` via `CachingLM` and `CacheHook` [lm_eval/api/model.py:214-290]().

Both caches use content-based hashing to ensure cache validity when task configurations or model parameters change.

Sources: [lm_eval/caching/cache.py:1-50](), [lm_eval/api/model.py:214-290]()

---

## Architecture Diagram

### Diagram: System-Wide Caching Data Flow

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["simple_evaluate()"]
    end
    
    subgraph "Request Cache Layer [lm_eval/caching/cache.py]"
        BUILD["Task.build_all_requests()"]
        REQ_CACHE_KEY["_cache_file_path()"]
        REQ_LOAD["load_from_cache()"]
        REQ_SAVE["save_to_cache()"]
        REQ_CACHE_FILE["File: {file_name}.{HASH_PREFIX}.pickle"]
    end
    
    subgraph "Response Cache Layer [lm_eval/api/model.py]"
        CACHE_LM["CachingLM"]
        HASH_ARGS["hash_args()"]
        CACHE_HOOK["CacheHook"]
        SQLITE_DB["SqliteDict"]
    end
    
    subgraph "Model Execution [lm_eval/api/model.py]"
        BASE_LM["Base LM"]
        INFERENCE["loglikelihood() / generate_until()"]
    end
    
    CLI -->|cache_requests=true| BUILD
    CLI -->|use_cache=/path/to/cache| CACHE_LM
    
    BUILD --> REQ_CACHE_KEY
    REQ_CACHE_KEY -->|Check exists| REQ_LOAD
    REQ_LOAD -->|Cache hit| BUILD
    BUILD -->|Cache miss| REQ_SAVE
    REQ_SAVE --> REQ_CACHE_FILE
    
    BUILD -->|Instance list| CACHE_LM
    
    CACHE_LM --> HASH_ARGS
    HASH_ARGS -->|Check cache| SQLITE_DB
    SQLITE_DB -->|Cache miss| BASE_LM
    BASE_LM --> INFERENCE
    INFERENCE -->|Response| CACHE_HOOK
    CACHE_HOOK -->|Store| SQLITE_DB
    SQLITE_DB -->|Cache hit| CACHE_LM
```

Sources: [lm_eval/caching/cache.py:34-75](), [lm_eval/api/model.py:214-290]()

---

## Request Caching

### Purpose

Request caching stores pre-built `Instance` objects to avoid re-processing datasets, which includes:
-   Loading and processing documents from HuggingFace datasets.
-   Applying few-shot context sampling via `ContextSampler`.
-   Formatting prompts with templates.
-   Applying chat templates (if `apply_chat_template` is enabled).

This is particularly valuable when evaluating the same task multiple times with different models or when resuming interrupted evaluations.

Sources: [lm_eval/caching/cache.py:53-75](), [scripts/requests_caching.py:35-68]()

### Configuration & Management

Request caching is controlled via parameters in `simple_evaluate()` or via the utility script `scripts/requests_caching.py`:

| Parameter / Script Arg | Type | Behavior |
|------------------------|------|----------|
| `cache_requests` | `bool` | Enable/Disable request building cache. |
| `rewrite_requests_cache` | `bool` | Rewrites all the request cache if set to `True`. |
| `delete_requests_cache` | `bool` | Deletes all the request cache if set to `True`. |

Sources: [scripts/requests_caching.py:71-78]()

### Implementation Flow and Filename Safety

To prevent filesystem errors when cache keys (such as model paths or long configuration strings) exceed common 255-byte limits, `lm_eval/caching/cache.py` implements a hashing fallback mechanism in `_cache_file_path` [lm_eval/caching/cache.py:34-50]().

### Diagram: Request Cache Key Resolution and Storage

```mermaid
graph TD
    subgraph "Code Entity Space"
        FN["_cache_file_path(file_name: str)"]
        CHECK_LEN["len(basename.encode('utf-8')) <= 240"]
        HASH_NAME["hashlib.sha256(file_name)"]
        LOAD["load_from_cache(file_name, cache)"]
        SAVE["save_to_cache(file_name, obj)"]
        DEL["delete_cache(key)"]
    end
    
    FN --> CHECK_LEN
    CHECK_LEN -->|Yes| PATH_SHORT["Return os.path.join(PATH, basename)"]
    CHECK_LEN -->|No| HASH_NAME
    HASH_NAME --> PATH_LONG["Return hashed suffix path"]
    
    LOAD -->|Read file via dill| DILL_LOAD["dill.loads()"]
    SAVE -->|Write file via dill| DILL_SAVE["dill.dumps()"]
    DEL -->|Unlink files matching suffix| UNLINK["os.unlink()"]
```

Sources: [lm_eval/caching/cache.py:34-88](), [tests/test_cache.py:18-41]()

---

## Response Caching

### Purpose

Response caching stores model outputs (loglikelihoods and generated text) in a SQLite database to avoid redundant inference calls.

Sources: [lm_eval/api/model.py:214-290]()

### CachingLM Wrapper

The `CachingLM` class wraps any `LM` implementation (e.g., `HFLM`, `VLLM`) to intercept and cache its core methods [lm_eval/api/model.py:235-290]().

### Hash-Based Cache Keys

Cache keys are generated by hashing the request method name and its arguments using `hash_args`:

```python
def hash_args(attr: str, args: Iterable[Any]) -> str:
    dat = json.dumps([attr] + list(args))
    return hashlib.sha256(dat.encode("utf-8")).hexdigest()
```

Sources: [lm_eval/api/model.py:214-218]()

### Implementation Details

The `CachingLM` wrapper intercepts core `LM` methods and routes them through caching mechanisms [lm_eval/api/model.py:261-289](). The `CacheHook` class enables incremental and partial result storage during batch processing via `self.cache_hook.add_partial()` [lm_eval/api/model.py:220-233]().

Sources: [lm_eval/api/model.py:220-290]()

---

## Cache Management & Testing

### Deleting Caches

The `delete_cache()` function removes files in `PATH` that match `FILE_SUFFIX` and optional prefix filters [lm_eval/caching/cache.py:78-88](). Tests in `tests/test_cache.py` verify directory creation, filename length limitations, idempotency, and selective file removal [tests/test_cache.py:8-73]().

Sources: [lm_eval/caching/cache.py:78-88](), [tests/test_cache.py:8-73]()

---

## Code Reference Summary

| Component | Location | Role |
|-----------|----------|------|
| `load_from_cache` | [lm_eval/caching/cache.py:53-65]() | Loads pre-built task instances using `dill`. |
| `save_to_cache` | [lm_eval/caching/cache.py:67-75]() | Saves pre-built task instances using `dill`. |
| `_cache_file_path` | [lm_eval/caching/cache.py:34-50]() | Resolves safe file paths with hash truncation for long keys. |
| `delete_cache` | [lm_eval/caching/cache.py:78-88]() | Cleans up cache files safely. |
| `CachingLM` | [lm_eval/api/model.py:235-290]() | Wrapper class for response caching. |
| `CacheHook` | [lm_eval/api/model.py:220-233]() | Incremental result storage. |
| `hash_args` | [lm_eval/api/model.py:214-218]() | SHA256 key generation for responses. |

Sources: [lm_eval/caching/cache.py:1-88](), [lm_eval/api/model.py:214-290](), [tests/test_cache.py:1-73]()

---

# Page: Distributed and Multi-GPU Evaluation

# Distributed and Multi-GPU Evaluation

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
- [lm_eval/api/model.py](lm_eval/api/model.py)
- [lm_eval/api/registry.py](lm_eval/api/registry.py)
- [lm_eval/api/task.py](lm_eval/api/task.py)
- [lm_eval/evaluator.py](lm_eval/evaluator.py)
- [lm_eval/evaluator_utils.py](lm_eval/evaluator_utils.py)
- [lm_eval/loggers/evaluation_tracker.py](lm_eval/loggers/evaluation_tracker.py)
- [lm_eval/models/hf_audiolm.py](lm_eval/models/hf_audiolm.py)
- [lm_eval/models/hf_vlms.py](lm_eval/models/hf_vlms.py)
- [lm_eval/models/huggingface.py](lm_eval/models/huggingface.py)
- [lm_eval/models/mamba_lm.py](lm_eval/models/mamba_lm.py)
- [lm_eval/models/mistral3.py](lm_eval/models/mistral3.py)
- [lm_eval/models/nemo_lm.py](lm_eval/models/nemo_lm.py)
- [lm_eval/models/neuron_optimum.py](lm_eval/models/neuron_optimum.py)
- [lm_eval/models/optimum_ipex.py](lm_eval/models/optimum_ipex.py)
- [lm_eval/models/optimum_lm.py](lm_eval/models/optimum_lm.py)
- [lm_eval/models/utils.py](lm_eval/models/utils.py)
- [lm_eval/models/utils_hf.py](lm_eval/models/utils_hf.py)
- [lm_eval/models/vllm_causallms.py](lm_eval/models/vllm_causallms.py)
- [lm_eval/models/vllm_vlms.py](lm_eval/models/vllm_vlms.py)
- [lm_eval/tasks/__init__.py](lm_eval/tasks/__init__.py)
- [lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py](lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py)
- [lm_eval/utils.py](lm_eval/utils.py)
- [scripts/model_comparator.py](scripts/model_comparator.py)
- [scripts/zeno_visualize.py](scripts/zeno_visualize.py)
- [tests/models/test_bos_handling.py](tests/models/test_bos_handling.py)
- [tests/models/test_max_length.py](tests/models/test_max_length.py)
- [tests/models/test_openvino.py](tests/models/test_openvino.py)
- [tests/models/test_vllm_context_length.py](tests/models/test_vllm_context_length.py)
- [tests/scripts/test_zeno_visualize.py](tests/scripts/test_zeno_visualize.py)
- [tests/test_evaluator_utils.py](tests/test_evaluator_utils.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page documents how the `lm-evaluation-harness` supports distributed inference and multi-GPU evaluation strategies. It covers the mechanisms for parallelizing model inference across multiple devices, including model parallelism, data parallelism, and tensor parallelism across different backend implementations, as well as features like "thinking mode" for reasoning models.

## Overview and Architecture

The harness supports distributed evaluation through multiple strategies depending on the model backend being used. Each model class inherits from `LM` [lm_eval/api/model.py:25-30]() and implements properties `rank` and `world_size` to coordinate across distributed processes [lm_eval/api/model.py:180-188](). By default, all models initialize with `rank=0` and `world_size=1` for single-device execution [lm_eval/api/model.py:32-35]().

The primary backends supporting distributed inference are:
- **`HFLM`**: Uses HuggingFace `Accelerator` for data parallelism and naive `device_map`-based model parallelism [lm_eval/models/huggingface.py:61-67]().
- **`VLLM`**: Supports tensor parallelism via `tensor_parallel_size` and data parallelism through Ray or multiprocessing [lm_eval/models/vllm_causallms.py:74-82]().

Sources: [lm_eval/api/model.py:25-35](), [lm_eval/models/huggingface.py:61-67](), [lm_eval/models/vllm_causallms.py:74-82]()

### Distributed Strategies Overview

```mermaid
graph TB
    subgraph "Code Entity Space"
        LM["LM Base Class<br/>(lm_eval.api.model.LM)"]
        HFLM["HFLM Class<br/>(lm_eval.models.huggingface.HFLM)"]
        VLLM["VLLM Class<br/>(lm_eval.models.vllm_causallms.VLLM)"]
        Accel["Accelerator<br/>(accelerate.Accelerator)"]
        Ray["Ray Actors / MP<br/>(ray.actor)"]
    end

    subgraph "Natural Language / Strategy Space"
        MP["Model Parallelism<br/>(parallelize=True)"]
        DP["Data Parallelism<br/>(accelerate launch / DP)"]
        TP["Tensor Parallelism<br/>(tensor_parallel_size)"]
    end

    MP -->|"HFLM device_map"| HFLM
    DP -->|"Accelerator.gather"| Accel
    DP -->|"Ray / Multiprocessing"| Ray
    TP -->|"vLLM Engine"| VLLM

    HFLM --> LM
    VLLM --> LM
```

**Parallelism Strategy Comparison**

| Strategy | Description | HFLM Support | VLLM Support | Use Case |
|----------|-------------|--------------|--------------|----------|
| **Model Parallelism** | Split model layers across GPUs | ✓ (`device_map`) | ✗ | Large models that don't fit on single GPU |
| **Tensor Parallelism** | Split weight matrices within layers | ✗ | ✓ | Maximize throughput for large models |
| **Data Parallelism** | Replicate model, split data batches | ✓ (`Accelerator`) | ✓ (`Ray`/`MP`) | Scale throughput with multiple GPUs |

Sources: [lm_eval/models/huggingface.py:97-103](), [lm_eval/models/vllm_causallms.py:74-82](), [lm_eval/models/huggingface.py:347-431]()

---

## HuggingFace Models with Accelerate

### Initialization and Device Detection

The `HFLM` class uses HuggingFace `Accelerator` to manage distributed execution. During initialization in `HFLM.__init__()`, it detects the available device type and count across CUDA, NPU, and XPU backends [lm_eval/models/huggingface.py:72-116]().

```mermaid
graph TB
    subgraph "Code Execution Flow"
        Init["HFLM.__init__()<br/>[lm_eval/models/huggingface.py:72]"]
        CheckAccel["Accelerator()<br/>[accelerate.Accelerator]"]
        CheckRank["self._rank = accelerator.local_process_index<br/>self._world_size = accelerator.num_processes"]
        SingleDev["Single Device Fallback<br/>self._rank = 0<br/>self._world_size = 1"]
    end

    Init --> CheckAccel
    CheckAccel -->|"Multi-Process"| CheckRank
    CheckAccel -->|"Single-Process"| SingleDev
```

Sources: [lm_eval/models/huggingface.py:72-116](), [lm_eval/models/huggingface.py:306-340]()

### Naive Model Parallelism with device_map

Model parallelism in `HFLM` utilizes Accelerate's `device_map` configuration to split layers across available GPUs [lm_eval/models/huggingface.py:98-102](). This is handled via `_get_accelerate_args()` [lm_eval/models/huggingface.py:347-431]().

- `parallelize`: Enables automatic layer-wise device distribution [lm_eval/models/huggingface.py:98]().
- `max_memory_per_gpu`: Sets memory caps per device index [lm_eval/models/huggingface.py:99]().
- `offload_folder`: Specifies disk offloading destination for weights [lm_eval/models/huggingface.py:101]().

Sources: [lm_eval/models/huggingface.py:98-102](), [lm_eval/models/huggingface.py:347-431]()

---

## vLLM Tensor and Data Parallelism

The `VLLM` backend encapsulates the vLLM engine and handles distributed execution configurations [lm_eval/models/vllm_causallms.py:58-92]().

- **Tensor Parallelism**: Configured via `tensor_parallel_size` passed directly to the `LLM` constructor [lm_eval/models/vllm_causallms.py:74]().
- **Data Parallelism**: Configured via `data_parallel_size > 1`, which dispatches requests through independent Ray actors or multiprocessing workers [lm_eval/models/vllm_causallms.py:119-130](). Note that data parallelism is incompatible with manual batching (`batch_size != "auto"`) [lm_eval/models/vllm_causallms.py:161-162]().

Sources: [lm_eval/models/vllm_causallms.py:58-92](), [lm_eval/models/vllm_causallms.py:119-130](), [lm_eval/models/vllm_causallms.py:161-162]()

---

## Request Distribution and Result Gathering

### Rank-Based Splitting and Request Padding

During evaluation via `simple_evaluate()` [lm_eval/evaluator.py:55-87](), task instances are generated and distributed across ranks. Each rank processes a deterministic subset of instances corresponding to its `rank` and `world_size` [lm_eval/api/model.py:180-188](). 

### Result Gathering

Upon completing local inference steps, outputs are synchronized across worker processes:
- **`HFLM`**: Gathers tensor results across processes using `self.accelerator.gather()` [lm_eval/models/huggingface.py:13-14]().
- **Evaluator**: Aggregates final metrics and results strictly on `rank=0`, while auxiliary ranks return `None` [lm_eval/evaluator.py:158-160]().

Sources: [lm_eval/evaluator.py:55-87](), [lm_eval/api/model.py:180-188](), [lm_eval/models/huggingface.py:13-14]()

---

## Automatic Batch Size Detection

When `batch_size="auto"`, `HFLM` leverages Accelerate's `find_executable_batch_size` utility to dynamically probe and discover the maximum batch size that fits into device memory without raising an Out-Of-Memory (OOM) error [lm_eval/models/huggingface.py:16-17](). If `max_batch_size` is specified, batch size exploration is bounded by this upper limit [lm_eval/models/huggingface.py:91]().

Sources: [lm_eval/models/huggingface.py:16-17](), [lm_eval/models/huggingface.py:91]()

---

## Thinking Mode for Reasoning Models

The harness supports specialized "thinking mode" execution for reasoning models (e.g., DeepSeek-R1, Qwen3) that generate Chain-of-Thought (CoT) tokens prior to final answers.

- **Configuration Arguments**: Controlled via `enable_thinking` and `think_end_token` (string or token ID) in model arguments [lm_eval/models/huggingface.py:110-113](), [lm_eval/models/vllm_causallms.py:84-88]().
- **Post-Processing**: Model generation outputs are split at the `think_end_token` boundary, ensuring only the final post-reasoning response is evaluated against metrics [lm_eval/models/huggingface.py:112]().

Sources: [lm_eval/models/huggingface.py:110-113](), [lm_eval/models/vllm_causallms.py:84-88]()

---

# Page: Results and Logging

# Results and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/README.md](docs/README.md)
- [docs/plugins.md](docs/plugins.md)
- [lm_eval/_cli/run.py](lm_eval/_cli/run.py)
- [lm_eval/_cli/utils.py](lm_eval/_cli/utils.py)
- [lm_eval/config/__init__.py](lm_eval/config/__init__.py)
- [lm_eval/config/evaluate_config.py](lm_eval/config/evaluate_config.py)
- [lm_eval/loggers/__init__.py](lm_eval/loggers/__init__.py)
- [lm_eval/loggers/trackio_logger.py](lm_eval/loggers/trackio_logger.py)
- [lm_eval/loggers/wandb_logger.py](lm_eval/loggers/wandb_logger.py)
- [tests/test_cli_subcommands.py](tests/test_cli_subcommands.py)
- [tests/test_cli_utils.py](tests/test_cli_utils.py)
- [tests/test_plugins.py](tests/test_plugins.py)

</details>



## Overview

This page provides a high-level overview of how evaluation results are generated, structured, and persisted within the `lm-evaluation-harness`. After evaluation completes, results are consolidated into structured dictionaries and can be exported to local files or external tracking platforms.

For detailed documentation on specific logging backends and storage mechanisms, see the following child pages:
- [Result Storage and EvaluationTracker](#6.1) — Details on result structure, `output_path`, and the `EvaluationTracker` interface.
- [Hugging Face Hub Integration](#6.2) — Documentation for `hf_hub_log_args` and automatic result publishing.
- [Weights & Biases and Trackio Integration](#6.3) — Details on `WandbLogger` and the local-first `TrackioLogger`.
- [Zeno Visualization](#6.4) — Using `zeno_visualize.py` for interactive result analysis.

Sources: `[lm_eval/config/evaluate_config.py:35-206]()`, `[lm_eval/loggers/__init__.py:1-3]()`

---

## Result Dictionary Structure

The evaluation pipeline produces a structured result dictionary containing aggregated metrics, metadata, and optionally per-sample results. This dictionary is configured centrally via `EvaluatorConfig` [lm_eval/config/evaluate_config.py:35-206]() and assembled upon evaluation completion.

### Core Components

| Key | Description |
|-----|-------------|
| `results` | Task-level metrics aggregated by filter (e.g., `acc,none`). |
| `configs` | Full YAML configurations for every task evaluated. |
| `versions` | Version strings for each task dataset. |
| `samples` | List of model inputs/outputs (if `log_samples=True`). |
| `config` | Global evaluation settings (model name, batch size, seeds). |

For details on how these structures are managed and stored locally, see [Result Storage and EvaluationTracker](#6.1).

Sources: `[lm_eval/config/evaluate_config.py:35-206]()`, `[lm_eval/loggers/evaluation_tracker.py:1-150]()`

---

## Logging and Persistence Architecture

The framework uses a modular logging system centered around the `EvaluationTracker` [lm_eval/loggers/evaluation_tracker.py:1-150]() and specific `Logger` implementations like `WandbLogger` [lm_eval/loggers/wandb_logger.py:24-65]() and `TrackioLogger` [lm_eval/loggers/trackio_logger.py:1-50](). The `EvaluatorConfig` class [lm_eval/config/evaluate_config.py:35-206]() acts as the central container for logging parameters passed via CLI or Python API.

### Result Flow Diagram (Natural Language to Code Entities)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Evaluation Execution"] --> B["Task Metric Aggregation"]
        B --> C["Local Persistence & External Sync"]
    end

    subgraph "CodeEntitySpace"
        D["simple_evaluate() <br/> lm_eval/evaluator.py"] --> E["EvaluationTracker <br/> lm_eval/loggers/evaluation_tracker.py"]
        E --> F["WandbLogger <br/> lm_eval/loggers/wandb_logger.py"]
        E --> G["TrackioLogger <br/> lm_eval/loggers/trackio_logger.py"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
    C -.-> G
```

Sources: `[lm_eval/config/evaluate_config.py:35-206]`, `[lm_eval/loggers/wandb_logger.py:24-65]`, `[lm_eval/loggers/evaluation_tracker.py:1-150]()`

---

## EvaluationTracker

The `EvaluationTracker` [lm_eval/loggers/evaluation_tracker.py:1-150]() is the primary interface for managing evaluation artifacts. It coordinates saving aggregated results to `.json` and samples to `.jsonl` via the `output_path` parameter [lm_eval/config/evaluate_config.py:121-123](). It also captures environment info, git hashes, and timing metrics.

For details, see [Result Storage and EvaluationTracker](#6.1).

Sources: `[lm_eval/loggers/evaluation_tracker.py:1-150]()`, `[lm_eval/config/evaluate_config.py:121-123]()`

---

## External Integrations

### Weights & Biases and Trackio
The harness supports experiment tracking through `WandbLogger` [lm_eval/loggers/wandb_logger.py:24-65]() which logs metrics as summary statistics and uploads samples as tables. The `TrackioLogger` [lm_eval/loggers/trackio_logger.py:1-50]() provides an alternative for trace-based tracking using `trackio_args` [lm_eval/config/evaluate_config.py:184-186]().

For details, see [Weights & Biases and Trackio Integration](#6.3).

### Hugging Face Hub
Results can be published automatically to the Hugging Face Hub using `hf_hub_log_args` [lm_eval/config/evaluate_config.py:181-183](), generating a model card with the evaluation results table.

For details, see [Hugging Face Hub Integration](#6.2).

### Zeno
For deep analysis of model behavior across slices, the `zeno_visualize.py` script uploads evaluation samples to Zeno.

For details, see [Zeno Visualization](#6.4).

Sources: `[lm_eval/loggers/wandb_logger.py:24-65]()`, `[lm_eval/loggers/trackio_logger.py:1-50]()`, `[lm_eval/config/evaluate_config.py:181-186]()`

---

## Distributed Result Gathering Flow

In multi-GPU settings, results are gathered across ranks before logging via the tracker.

### Multi-GPU Gathering Architecture

```mermaid
graph LR
    subgraph "ComputeRanks"
        R0["Rank0Master <br/> lm_eval/evaluator.py"]
        R1["Rank1Worker <br/> lm_eval/evaluator.py"]
    end

    subgraph "AggregationAndLogging"
        G["gather_object()"] --> P["EvaluationTracker <br/> lm_eval/loggers/evaluation_tracker.py"]
    end

    R1 --> G
    R0 --> G
    G --> P
```

Sources: `[lm_eval/loggers/evaluation_tracker.py:1-150]()`, `[lm_eval/config/evaluate_config.py:35-206]()`

---

# Page: Result Storage and EvaluationTracker

# Result Storage and EvaluationTracker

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



This page documents how evaluation results are structured, stored, and logged in the `lm-evaluation-harness`. It covers the result dictionary format, the `EvaluationTracker` class for saving results to disk and Hugging Face Hub, per-sample logging capabilities, and data structures like `ResultAcc`.

## Result Structure Overview

Evaluation results flow through several consolidation stages before being stored. The `simple_evaluate()` function in `[lm_eval/evaluator.py:55-87]()` produces a hierarchical dictionary containing aggregated metrics, per-sample results, and metadata.

**Result Data Flow (Natural Language to Code Entity Space)**

```mermaid
graph TB
    subgraph "Task Execution Space"
        TaskInstances["Instance objects<br/>(lm_eval.api.instance:Instance)"]
        ProcessResults["Per-sample metric computation<br/>(lm_eval.evaluator_utils:_process_results)"]
        TaskOutput["TaskOutput<br/>sample_metrics<br/>logged_samples"]
    end
    
    subgraph "Aggregation Space"
        CalcAgg["AGGREGATION_REGISTRY<br/>(lm_eval.api.registry)"]
        BootstrapStderr["bootstrap_stderr()<br/>(lm_eval.evaluator_utils)"]
        ConsolidateResults["Task-level results consolidation<br/>(lm_eval.evaluator_utils:ResultAcc)"]
    end
    
    subgraph "Final Result Entity"
        ResultsDict["EvalResults dict<br/>- results<br/>- groups<br/>- samples<br/>- configs<br/>- versions"]
    end
    
    subgraph "Storage & Logging"
        EvalTracker["EvaluationTracker<br/>(lm_eval.loggers.evaluation_tracker:EvaluationTracker)"]
        JSONResults["results_*.json"]
        JSONLSamples["samples_*.jsonl"]
        HFHub["Hugging Face Hub Integration<br/>(lm_eval.loggers.evaluation_tracker)"]
    end
    
    TaskInstances --> ProcessResults
    ProcessResults --> TaskOutput
    TaskOutput --> CalcAgg
    CalcAgg --> BootstrapStderr
    BootstrapStderr --> ConsolidateResults
    ConsolidateResults --> ResultsDict
    ResultsDict --> EvalTracker
    EvalTracker --> JSONResults
    EvalTracker --> JSONLSamples
    EvalTracker --> HFHub
```

Sources: `[lm_eval/evaluator.py:55-87]()`, `[lm_eval/evaluator_utils.py:18-26]`, `[lm_eval/loggers/evaluation_tracker.py:1-30]()`

## Result Dictionary Structure

The result dictionary (typed as `EvalResults`) returned by `simple_evaluate()` `[lm_eval/evaluator.py:55-87]()` contains the following top-level keys:

### Top-Level Keys

| Key | Type | Description | When Present |
|-----|------|-------------|--------------|
| `results` | `dict[str, dict]` | Task-level aggregated metrics | Always |
| `groups` | `dict[str, dict]` | Group-level aggregated metrics | If tasks are in groups |
| `samples` | `dict[str, list]` | Per-sample results for each task | If `log_samples=True` |
| `configs` | `dict[str, dict]` | Task configurations | Always |
| `versions` | `dict[str, str]` | Task version numbers | Always |
| `n-shot` | `dict[str, int]` | Few-shot count per task | Always |
| `higher_is_better` | `dict[str, dict[str, bool]]` | Metric directionality | Always |
| `n-samples` | `dict[str, dict]` | Sample counts (original/effective) | Always |
| `config` | `dict` | Model and evaluation configuration | Always (rank 0 only) |
| `git_hash` | `str` | Git commit hash of lm-eval | Always (rank 0 only) |
| `date` | `float` | Evaluation start timestamp | Always (rank 0 only) |

Sources: `[lm_eval/evaluator.py:129-158]()`, `[lm_eval/evaluator.py:714]`

### Task-Level Results Format

Each entry in the `results` dictionary follows this structure:

```python
{
    "task_name": {
        "metric_name,filter_name": 0.75,
        "metric_name_stderr,filter_name": 0.02,
        "alias": "display_name"
    }
}
```

**Metric Key Format**: Metrics are keyed as `"<metric_name>,<filter_name>"`. The filter name corresponds to entries in the task's `filter_list` configuration (or `"none"` if no filters are applied via `build_filter_ensemble` in `[lm_eval/api/task.py:120]()`). `ResultAcc` handles accumulated result structures during metric evaluation (`[lm_eval/evaluator_utils.py:19]()`).

Sources: `[lm_eval/evaluator_utils.py:19-26]`, `[lm_eval/api/task.py:120]()`

### Sample Results Format

When `log_samples=True` is passed to `simple_evaluate` `[lm_eval/evaluator.py:72]()`, the `samples` key contains per-document results:

```python
{
    "task_name": [
        {
            "doc_id": 0,
            "doc": {...},  # Original document
            "target": "expected answer",
            "arguments": [[context, continuation], ...],
            "resps": [[(logprob, is_greedy), ...], ...],
            "filtered_resps": ["filtered response", ...],
            "metrics": {"acc": 1.0, "f1": 0.85},
            "doc_hash": "sha256_hash",
            "prompt_hash": "sha256_hash",
            "target_hash": "sha256_hash"
        },
        ...
    ]
}
```

**Hash Fields**: The `doc_hash`, `prompt_hash`, and `target_hash` fields enable reproducibility checking. They are computed using `hash_string` in `[lm_eval/utils.py:129-130]()`.

Sources: `[lm_eval/evaluator.py:72]()`, `[lm_eval/utils.py:129-130]()`

Sources for Section: `[lm_eval/evaluator.py:55-87]`, `[lm_eval/evaluator_utils.py:18-26]`, `[lm_eval/api/task.py:120]()`, `[lm_eval/utils.py:129-130]()`

## EvaluationTracker Class

The `EvaluationTracker` class manages result persistence and optional Hugging Face Hub integration. It is defined in `[lm_eval/loggers/evaluation_tracker.py]()`.

**EvaluationTracker Architecture (Code Entity Space)**

```mermaid
graph TB
    subgraph "lm_eval.loggers.evaluation_tracker"
        EvalTrackerClass["EvaluationTracker<br/>(lm_eval.loggers.evaluation_tracker:EvaluationTracker)"]
        GeneralConfigTrackerClass["GeneralConfigTracker<br/>(lm_eval.loggers.evaluation_tracker:GeneralConfigTracker)"]
        SaveAggregatedMethod["save_results_aggregated()<br/>(lm_eval.loggers.evaluation_tracker:EvaluationTracker.save_results_aggregated)"]
        SaveSamplesMethod["save_results_samples()<br/>(lm_eval.loggers.evaluation_tracker:EvaluationTracker.save_results_samples)"]
        RecreateCardMethod["recreate_metadata_card()<br/>(lm_eval.loggers.evaluation_tracker:EvaluationTracker.recreate_metadata_card)"]
    end
    
    subgraph "Storage Entities"
        JSONDisk["Local JSON File<br/>results_*.json"]
        JSONLDisk["Local JSONL File<br/>samples_*.jsonl"]
        HubAPI["HuggingFace Hub API<br/>(push_results_to_hub / push_samples_to_hub)"]
    end
    
    GeneralConfigTrackerClass -.metadata.-> SaveAggregatedMethod
    EvalTrackerClass --> SaveAggregatedMethod
    EvalTrackerClass --> SaveSamplesMethod
    EvalTrackerClass --> RecreateCardMethod
    SaveAggregatedMethod --> JSONDisk
    SaveSamplesMethod --> JSONLDisk
    SaveAggregatedMethod --> HubAPI
    SaveSamplesMethod --> HubAPI
    RecreateCardMethod --> HubAPI
```

Sources: `[lm_eval/loggers/evaluation_tracker.py:37-220]()`

### GeneralConfigTracker

The `GeneralConfigTracker` dataclass stores experiment metadata:

| Attribute | Type | Description |
|-----------|------|-------------|
| `model_source` | `str` | Model type (e.g., "hf", "vllm") |
| `model_name` | `str` | Model identifier |
| `start_time` | `float` | Start timestamp |
| `end_time` | `float` | End timestamp |
| `total_evaluation_time_seconds` | `str` | Total duration |

Sources: `[lm_eval/loggers/evaluation_tracker.py:37-121]()`

### Initialization

```python
EvaluationTracker(
    output_path: str | None = None,
    hub_results_org: str = "",
    details_repo_name: str = "",
    push_results_to_hub: bool = False,
    push_samples_to_hub: bool = False,
    token: str = ""
)
```

**Key Parameters**:
- `output_path`: Local directory or `.json` file path for results (`[lm_eval/loggers/evaluation_tracker.py:130-220]()`).
- `push_results_to_hub`: Enable Hub uploads for aggregated results.
- `push_samples_to_hub`: Enable Hub uploads for detailed samples.

Sources: `[lm_eval/loggers/evaluation_tracker.py:130-220]()`

## Saving Results to Disk

### Aggregated Results

The `save_results_aggregated()` method saves the complete results dictionary with additional metadata (`[lm_eval/loggers/evaluation_tracker.py:230-318]()`).

**File Naming**:
- Pattern: `results_<timestamp>.json`
- Timestamp format: ISO 8601 with colons replaced by hyphens.

Sources: `[lm_eval/loggers/evaluation_tracker.py:230-318]()`

### Per-Sample Results

The `save_results_samples()` method saves detailed per-sample results in JSONL format (`[lm_eval/loggers/evaluation_tracker.py:320-422]()`).

**File Naming**:
- Pattern: `samples_<task_name>_<timestamp>.jsonl`
- One file per task.

Before saving, samples are processed via `sanitize_list()` in `[lm_eval/utils.py:212-222]()` and `handle_non_serializable` in `[lm_eval/utils.py:199-210]()` to ensure they are JSON serializable.

Sources: `[lm_eval/loggers/evaluation_tracker.py:320-422]()`, `[lm_eval/utils.py:199-222]()`

Sources for Section: `[lm_eval/loggers/evaluation_tracker.py:37-422]()`, `[lm_eval/utils.py:199-222]()`

## Usage Examples

### Basic Local Logging

```python
from lm_eval import simple_evaluate
from lm_eval.loggers import EvaluationTracker

tracker = EvaluationTracker(output_path="./results")

results = simple_evaluate(
    model="hf",
    model_args="pretrained=gpt2",
    tasks=["hellaswag"],
    log_samples=True,
    evaluation_tracker=tracker
)
```

Sources: `[lm_eval/evaluator.py:55-87]()`, `[lm_eval/loggers/evaluation_tracker.py:130-220]()`

### Environment Variables

| Variable | Effect |
|----------|--------|
| `LMEVAL_LOG_LEVEL` | Overrides default logging verbosity (`[lm_eval/utils.py:77-84]()`) |
| `LMEVAL_HASHMM` | Controls hashing of multimodal inputs (`[lm_eval/defaults.py:17]()`) |

Sources: `[lm_eval/utils.py:77-84]()`, `[lm_eval/defaults.py:17]()`

---

# Page: Hugging Face Hub Integration

# Hugging Face Hub Integration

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



This document covers the integration between `lm-evaluation-harness` and Hugging Face Hub for storing and sharing evaluation results. The framework can automatically push evaluation results, per-sample predictions, and metadata to Hugging Face Hub dataset repositories with automatically generated dataset cards.

For information about local result storage without Hub integration, see [Result Storage and EvaluationTracker](6.1). For other result logging systems, see [Weights & Biases and Trackio Integration](6.3) and [Zeno Visualization](6.4).

## Overview

The Hugging Face Hub integration enables automatic uploading of evaluation results to dataset repositories on Hugging Face Hub. This provides persistent storage, versioning, and discoverability of evaluation runs. The integration is implemented through the `EvaluationTracker` class [lm_eval/loggers/evaluation_tracker.py:109-112](), which handles both local file storage and Hub synchronization.

### Integration Architecture

The following diagram illustrates the data flow from the evaluation process through the `EvaluationTracker` to the Hugging Face Hub, bridging natural language concepts to code entities in `lm_eval/loggers/evaluation_tracker.py` and `lm_eval/evaluator.py`.

**Evaluation to Hub Data Flow (Code Entity Mapping)**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        EVAL["Evaluation Runner"] --> RESULTS["Aggregated Results & Samples"]
    end

    subgraph "CodeEntitySpace"
        SIMPLE_EVAL["lm_eval.evaluator:simple_evaluate()"] --> EVAL_TRACKER["lm_eval.loggers.evaluation_tracker:EvaluationTracker"]
        EVAL_TRACKER --> SAVE_AGG["save_results_aggregated()"]
        EVAL_TRACKER --> SAVE_SAMP["save_results_samples()"]
        EVAL_TRACKER --> RECREATE_CARD["recreate_metadata_card()"]
    end

    subgraph "LocalStorageAndHub"
        LOCAL_DIR["output_path directory"] --> HF_API["huggingface_hub.HfApi"]
        HF_API --> RESULTS_REPO["Results Dataset Repository"]
        HF_API --> DETAILS_REPO["Details Dataset Repository"]
        HF_API --> DATASET_CARD["DatasetCard (README.md)"]
    end

    RESULTS --> SIMPLE_EVAL
    SIMPLE_EVAL --> EVAL_TRACKER
    SAVE_AGG --> LOCAL_DIR
    SAVE_SAMP --> LOCAL_DIR
    SAVE_AGG --> HF_API
    SAVE_SAMP --> HF_API
    RECREATE_CARD --> HF_API
    HF_API --> RESULTS_REPO
    HF_API --> DETAILS_REPO
    HF_API --> DATASET_CARD
```

Sources: [lm_eval/loggers/evaluation_tracker.py:109-538](), [lm_eval/evaluator.py:55-87]()

## Configuration Parameters

The `EvaluationTracker` class accepts several parameters for configuring Hub integration. These are typically set via CLI arguments in `lm_eval/evaluator.py` or through the `simple_evaluate` function.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hub_results_org` | `str` | `""` | HF organization to push results to. If empty, uses token owner [lm_eval/loggers/evaluation_tracker.py:117-118]() |
| `hub_repo_name` | `str` | `""` | (Deprecated) Single repo name for both results and details [lm_eval/loggers/evaluation_tracker.py:119-120]() |
| `details_repo_name` | `str` | `"lm-eval-results"` | Repository name for per-sample details [lm_eval/loggers/evaluation_tracker.py:121-122]() |
| `results_repo_name` | `str` | Same as details | Repository name for aggregated results [lm_eval/loggers/evaluation_tracker.py:123-124]() |
| `push_results_to_hub` | `bool` | `False` | Whether to push aggregated results [lm_eval/loggers/evaluation_tracker.py:125-126]() |
| `push_samples_to_hub` | `bool` | `False` | Whether to push per-sample results [lm_eval/loggers/evaluation_tracker.py:127-128]() |
| `public_repo` | `bool` | `False` | Whether repositories should be public [lm_eval/loggers/evaluation_tracker.py:129-130]() |
| `token` | `str` | `""` | HF token with write access [lm_eval/loggers/evaluation_tracker.py:131-132]() |
| `gated` | `bool` | `False` | Whether to gate the details repository [lm_eval/loggers/evaluation_tracker.py:137-138]() |

Sources: [lm_eval/loggers/evaluation_tracker.py:117-138]()

### Repository Resolution

The tracker resolves repository IDs during initialization. If `hub_results_org` is not provided, it attempts to fetch the username from the authenticated token using `HfApi().whoami()` [lm_eval/loggers/evaluation_tracker.py:164-167]().

**Repository Resolution Flow (Code Entity Mapping)**

```mermaid
graph TD
    INIT["EvaluationTracker.__init__()"] --> CHECK_ORG{"hub_results_org provided?"}
    CHECK_ORG -->|No| WHOAMI["huggingface_hub.HfApi().whoami()"]
    CHECK_ORG -->|Yes| SET_ORG["Assign hub_results_org"]
    WHOAMI --> CHECK_LEGACY{"hub_repo_name provided?"}
    SET_ORG --> CHECK_LEGACY
    
    CHECK_LEGacy["CHECK_LEGACY"] -->|Yes| LEGACY_MODE["details_repo_name = hub_repo_name<br/>results_repo_name = hub_repo_name"]
    CHECK_LEGACY -->|No| MODERN_MODE["Keep respective repo names"]
    
    LEGACY_MODE --> CREATE_IDS["Construct repo_id string"]
    MODERN_MODE --> CREATE_IDS
```

Sources: [lm_eval/loggers/evaluation_tracker.py:164-192]()

## Repository Structure

### Results Repository
Stores aggregated metrics from each evaluation run. Files are organized by model name and timestamped [lm_eval/loggers/evaluation_tracker.py:231-236]().
- Path: `{org}/{results_repo_name}/{model_name}/results_{timestamp}.json`
- Contains: Aggregated metrics, task configurations, and task hashes [lm_eval/loggers/evaluation_tracker.py:240-264]().

### Details Repository
Stores per-sample predictions and metadata. This repository is often gated or private due to the size and sensitivity of sample data [lm_eval/loggers/evaluation_tracker.py:341-351]().
- Path: `{org}/{details_repo_name}/{model_name_sanitized}/samples_{task}_{timestamp}.jsonl`
- Contains: Model inputs, raw responses, filtered responses, and per-sample metrics [lm_eval/loggers/evaluation_tracker.py:304-338]().

Sources: [lm_eval/loggers/evaluation_tracker.py:231-283](), [lm_eval/loggers/evaluation_tracker.py:296-380]()

## Pushing Results to Hub

### Aggregated Results Upload
The `save_results_aggregated()` method handles summary metrics [lm_eval/loggers/evaluation_tracker.py:193-195](). It calculates `task_hashes` to ensure data integrity [lm_eval/loggers/evaluation_tracker.py:214-222]() and uses `huggingface_hub.upload_file` to push the JSON to the Hub [lm_eval/loggers/evaluation_tracker.py:279-281]().

### Per-Sample Results Upload
The `save_results_samples()` method handles detailed predictions [lm_eval/loggers/evaluation_tracker.py:284-286](). It sanitizes model arguments and responses to ensure they are JSON-serializable using `handle_non_serializable` [lm_eval/loggers/evaluation_tracker.py:304-338](). If `push_samples_to_hub` is enabled, it uses `huggingface_hub.upload_folder` to sync the entire model results directory [lm_eval/loggers/evaluation_tracker.py:379-380]().

Sources: [lm_eval/loggers/evaluation_tracker.py:193-283](), [lm_eval/loggers/evaluation_tracker.py:284-380](), [lm_eval/utils.py:199-205]()

## Dataset Card Generation

The `recreate_metadata_card()` method generates comprehensive dataset cards (`README.md`) with metadata configurations for easy loading via the `datasets` library [lm_eval/loggers/evaluation_tracker.py:382-385]().

### Metadata Card Generation Flow

```mermaid
graph TB
    subgraph "recreate_metadata_card Execution"
        SCAN["HfApi.list_repo_files()"]
        BUILD["Build latest_task_results_datetime map"]
        META["Create huggingface_hub.MetadataConfigs"]
        ADD_RESULTS["Add results configs<br/>(latest + timestamped)"]
        ADD_SAMPLES["Add sample configs<br/>(per task)"]
        DATA["Create huggingface_hub.DatasetCardData"]
        PUSH["DatasetCard.push_to_hub()"]
    end
    
    SCAN --> BUILD
    BUILD --> META
    META --> ADD_RESULTS
    ADD_RESULTS --> ADD_SAMPLES
    ADD_SAMPLES --> DATA
    DATA --> PUSH
```

This generation allows users to load specific evaluation splits directly:
```python
from datasets import load_dataset
# Load latest results for a specific model
data = load_dataset("org/repo", name="model__results", split="latest")
```

Sources: [lm_eval/loggers/evaluation_tracker.py:382-538]()

## Error Handling

The Hub integration includes robust error handling to prevent evaluation crashes if network issues occur.
- **Token Validation**: Checks for token existence if push is requested [lm_eval/loggers/evaluation_tracker.py:158-162]().
- **Upload Resilience**: All Hub operations (creating repos, uploading files, gating) are wrapped in `try-except` blocks [lm_eval/loggers/evaluation_tracker.py:276-278](), [lm_eval/loggers/evaluation_tracker.py:361-363]().
- **Logging**: Failures are logged as warnings via `eval_logger.warning()` rather than raising exceptions [lm_eval/loggers/evaluation_tracker.py:376-378]().

Sources: [lm_eval/loggers/evaluation_tracker.py:158-162](), [lm_eval/loggers/evaluation_tracker.py:276-278](), [lm_eval/loggers/evaluation_tracker.py:376-378]()

---

# Page: Weights & Biases and Trackio Integration

# Weights & Biases and Trackio Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/README.md](docs/README.md)
- [docs/plugins.md](docs/plugins.md)
- [examples/visualize-wandb.ipynb](examples/visualize-wandb.ipynb)
- [lm_eval/_cli/run.py](lm_eval/_cli/run.py)
- [lm_eval/_cli/utils.py](lm_eval/_cli/utils.py)
- [lm_eval/config/__init__.py](lm_eval/config/__init__.py)
- [lm_eval/config/evaluate_config.py](lm_eval/config/evaluate_config.py)
- [lm_eval/loggers/__init__.py](lm_eval/loggers/__init__.py)
- [lm_eval/loggers/trackio_logger.py](lm_eval/loggers/trackio_logger.py)
- [lm_eval/loggers/wandb_logger.py](lm_eval/loggers/wandb_logger.py)
- [lm_eval/tasks/galician_bench/flores_gl/create_yamls_flores_gl.py](lm_eval/tasks/galician_bench/flores_gl/create_yamls_flores_gl.py)
- [lm_eval/tasks/portuguese_bench/flores_pt/create_yamls_flores_pt.py](lm_eval/tasks/portuguese_bench/flores_pt/create_yamls_flores_pt.py)
- [lm_eval/tasks/spanish_bench/flores_es/create_yamls_flores_es.py](lm_eval/tasks/spanish_bench/flores_es/create_yamls_flores_es.py)
- [tests/test_cli_subcommands.py](tests/test_cli_subcommands.py)
- [tests/test_cli_utils.py](tests/test_cli_utils.py)
- [tests/test_plugins.py](tests/test_plugins.py)

</details>



The `lm-evaluation-harness` provides built-in support for remote and local experiment tracking through Weights & Biases (W&B) and Trackio. These integrations allow for real-time metric visualization, configuration archival, and detailed sample-level analysis.

## Overview

Experiment tracking is handled by specialized logger classes located in `lm_eval/loggers/`. These loggers capture the output of the evaluation pipeline and transmit it to their respective backends.

*   `WandbLogger`: Integrates with the Weights & Biases platform for cloud-based tracking, interactive tables, and artifact versioning [lm_eval/loggers/wandb_logger.py:24-359]().
*   `TrackioLogger`: Provides a local-first, lightweight alternative using the Trackio library, featuring conversational "Traces" for inspecting model responses [lm_eval/loggers/trackio_logger.py:102-200]().

Sources: [lm_eval/loggers/wandb_logger.py:24-35](), [lm_eval/loggers/trackio_logger.py:102-113](), [lm_eval/loggers/__init__.py:1-3]()

## Weights & Biases Integration

The `WandbLogger` class [lm_eval/loggers/wandb_logger.py:24]() manages the lifecycle of a W&B run. It can either initialize a new run or attach to an existing one if the evaluation is part of a larger training script [lm_eval/loggers/wandb_logger.py:57-62]().

### WandbLogger Data Flow

```mermaid
graph TD
    RESULTS["results_dict"]
    SAMPLES["samples_dict"]
    W_INIT["WandbLogger.__init__"]
    W_POST["WandbLogger.post_init"]
    W_LOG_RES["WandbLogger.log_eval_result"]
    W_LOG_SAMP["WandbLogger.log_eval_samples"]
    W_CONFIG["wandb.config"]
    W_SUMMARY["wandb.summary"]
    W_TABLE["wandb.Table"]
    W_ARTIFACT["wandb.Artifact"]

    RESULTS --> W_POST
    W_POST --> W_LOG_RES
    W_LOG_RES --> W_CONFIG
    W_LOG_RES --> W_SUMMARY
    W_LOG_RES --> W_TABLE
    W_LOG_RES --> W_ARTIFACT
    SAMPLES --> W_LOG_SAMP
    W_LOG_SAMP --> W_TABLE
```

Sources: [lm_eval/loggers/wandb_logger.py:24-359](), [lm_eval/config/evaluate_config.py:168-173]()

### Key Functions and Classes

| Entity | Role | Location |
| :--- | :--- | :--- |
| `WandbLogger` | Main interface for W&B operations. | [lm_eval/loggers/wandb_logger.py:24]() |
| `post_init` | Deep-copies results and extracts task/group names. | [lm_eval/loggers/wandb_logger.py:66-70]() |
| `_sanitize_results_dict` | Flattens nested metrics and removes internal patterns like `,none`. | [lm_eval/loggers/wandb_logger.py:82-116]() |
| `_log_results_as_table` | Formats metrics into `wandb.Table` for the UI. | [lm_eval/loggers/wandb_logger.py:118-169]() |
| `_generate_dataset` | Converts raw samples into a Pandas DataFrame based on `output_type`. | [lm_eval/loggers/wandb_logger.py:196-285]() |

Sources: [lm_eval/loggers/wandb_logger.py:24-285]()

## Trackio Integration

`TrackioLogger` [lm_eval/loggers/trackio_logger.py:102]() is designed for local-first tracking. It uses the `trackio.Trace` primitive to represent evaluation samples as conversations between a user (the prompt) and an assistant (the model response) [lm_eval/loggers/trackio_logger.py:93-99]().

### Trackio Trace Generation

The logger maps different `output_type` values to a unified conversational format via `_sample_to_trace` [lm_eval/loggers/trackio_logger.py:14-22]():

*   `loglikelihood`: Captures the context and the continuation log-probability [lm_eval/loggers/trackio_logger.py:27-45]().
*   `multiple_choice`: Identifies the selected choice index via `np.argmax` of log-probabilities [lm_eval/loggers/trackio_logger.py:46-66]().
*   `generate_until`: Standard prompt/response pair [lm_eval/loggers/trackio_logger.py:68-80]().

### Trackio Architecture

```mermaid
graph LR
    T_LOGGER["TrackioLogger"]
    S_TRACE["_sample_to_trace"]
    T_INIT["trackio.init"]
    CFG["EvaluatorConfig.trackio_args"]
    SAMP["SampleData"]
    DISK["DiskDirectory"]

    CFG --> T_INIT
    T_INIT --> T_LOGGER
    SAMP --> S_TRACE
    S_TRACE -->|"trackio.Trace"| T_LOGGER
    T_LOGGER -->|"Local Storage"| DISK
```

Sources: [lm_eval/loggers/trackio_logger.py:14-100](), [lm_eval/loggers/trackio_logger.py:102-200]()

## Configuration and Setup

Tracking is configured via the `EvaluatorConfig` class [lm_eval/config/evaluate_config.py:35](). The CLI parses specific arguments and merges them into the config object.

### CLI Arguments

Users can pass arguments directly to the loggers via the CLI `lm-eval run` subcommand [lm_eval/_cli/run.py:18]():

*   `--wandb_args`: Arguments for `wandb.init` (e.g., `project=my_proj,name=run1`) [lm_eval/_cli/run.py:208-214]().
*   `--trackio_args`: Arguments for `trackio.init` [lm_eval/_cli/run.py:221-226]().

The `MergeDictAction` [lm_eval/_cli/utils.py:125]() is used to parse these comma-separated or JSON strings into dictionaries [lm_eval/_cli/utils.py:141-154]().

Sources: [lm_eval/config/evaluate_config.py:168-179](), [lm_eval/_cli/run.py:208-226](), [lm_eval/_cli/utils.py:125-157]()

### Implementation Details

| Feature | W&B (`WandbLogger`) | Trackio (`TrackioLogger`) |
| :--- | :--- | :--- |
| **Initialization** | `wandb.init(**wandb_args)` [lm_eval/loggers/wandb_logger.py:58]() | `trackio.init(**trackio_args)` [lm_eval/loggers/trackio_logger.py:136]() |
| **Config Logging** | `run.config.update` [lm_eval/loggers/wandb_logger.py:186]() | `trackio.config.update` [lm_eval/loggers/trackio_logger.py:159]() |
| **Metric Logging** | `run.log` (scalars & tables) [lm_eval/loggers/wandb_logger.py:190]() | `trackio.log` (flattened scalars) [lm_eval/loggers/trackio_logger.py:170]() |
| **Sample Logging** | `wandb.Table` & Artifacts [lm_eval/loggers/wandb_logger.py:343]() | `trackio.Trace` objects [lm_eval/loggers/trackio_logger.py:186]() |

Sources: [lm_eval/loggers/wandb_logger.py:50-359](), [lm_eval/loggers/trackio_logger.py:132-200]()

## Programmatic Usage

Both loggers follow a similar lifecycle when used via the Python API, as demonstrated in visualization examples [examples/visualize-wandb.ipynb:131-147]():

1.  Instantiate with `init_args` [lm_eval/loggers/wandb_logger.py:25](), [lm_eval/loggers/trackio_logger.py:103]().
2.  Call `post_init(results)` after evaluation to provide the logger with the result dictionary [lm_eval/loggers/wandb_logger.py:66](), [lm_eval/loggers/trackio_logger.py:138]().
3.  Call `log_eval_result()` to upload aggregate metrics [lm_eval/loggers/wandb_logger.py:182](), [lm_eval/loggers/trackio_logger.py:156]().
4.  Call `log_eval_samples(samples)` to upload detailed instance data [lm_eval/loggers/wandb_logger.py:307](), [lm_eval/loggers/trackio_logger.py:172]().

Sources: [examples/visualize-wandb.ipynb:142-147](), [lm_eval/loggers/wandb_logger.py:32-36](), [lm_eval/loggers/trackio_logger.py:117-121]()

---

# Page: Zeno Visualization

# Zeno Visualization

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



This page covers using Zeno, an interactive AI evaluation platform, to visualize and analyze evaluation results from the `lm-evaluation-harness`. Zeno enables researchers to explore evaluation data, compare models, slice datasets, and gain deeper insights beyond aggregate metrics.

For information about other result tracking options, see [Weights & Biases and Trackio Integration](#6.3) and [Hugging Face Hub Integration](#6.2). For details about result storage formats, see [Result Storage and EvaluationTracker](#6.1).

## Overview

Zeno (https://zenoml.com) is a platform for evaluating, exploring, and debugging AI systems. The `lm-evaluation-harness` integrates with Zeno through the `scripts/zeno_visualize.py` script, which uploads evaluation results for interactive analysis.

**Key Features:**
- **Model Comparison**: View multiple models side-by-side on the same tasks.
- **Interactive Exploration**: Drill down into individual predictions and errors.
- **Data Slicing**: Filter and analyze subsets of evaluation data.
- **Metric Tracking**: Monitor per-instance and aggregate metrics.
- **Visualization**: Text classification views for different task types.

### Code-to-System Mapping: Evaluation Flow

The following diagram maps the logical data flow to specific script entities and utility functions used for discovery and transformation.

```mermaid
graph TB
    subgraph "Local Storage (Natural Language Space)"
        OUTPUT["output_path/"]
        MODEL_DIR["model_name_folder/"]
        RES_JSON["results_*.json"]
        SAMP_JSONL["samples_*.jsonl"]
    end
    
    subgraph "zeno_visualize.py (Code Entity Space)"
        DISCOVER["os.scandir()"]
        GET_RES["get_results_filenames()"]
        GET_SAMP["get_sample_results_filenames()"]
        GET_LATEST["get_latest_filename()"]
        SANITIZE["sanitize_string()"]
        GEN_DATA["generate_dataset()"]
        GEN_SYS["generate_system_df()"]
    end
    
    subgraph "Zeno Platform"
        Z_CLIENT["ZenoClient"]
        Z_PROJ["create_project()"]
        Z_DATA["upload_dataset()"]
        Z_SYS["upload_system()"]
    end
    
    OUTPUT --> DISCOVER
    MODEL_DIR --> GET_RES
    MODEL_DIR --> GET_SAMP
    GET_RES --> GET_LATEST
    GET_SAMP --> GET_LATEST
    
    GET_LATEST --> SANITIZE
    SANITIZE --> GEN_DATA
    SANITIZE --> GEN_SYS
    
    GEN_DATA --> Z_DATA
    GEN_SYS --> Z_SYS
    Z_DATA --> Z_PROJ
```

Sources: [scripts/zeno_visualize.py:1-15](), [scripts/zeno_visualize.py:64-109](), [lm_eval/utils.py:11-15]()

## Installation and Setup

### Installing Dependencies

The Zeno integration requires the `zeno-client` package and `pandas`. You can install the optional `zeno` extra:

```bash
pip install lm_eval[zeno]
```

Sources: [examples/visualize-zeno.ipynb:22-26]()

### API Key Configuration

To use Zeno, you need an API key from Zeno Hub:

1. Create an account at https://hub.zenoml.com.
2. Navigate to your profile page and generate an API key.
3. Set the environment variable `ZENO_API_KEY`.

The `zeno_visualize.py` script initializes `ZenoClient` using `os.environ["ZENO_API_KEY"]` [scripts/zeno_visualize.py:61-62]().

Sources: [scripts/zeno_visualize.py:61-62](), [examples/visualize-zeno.ipynb:57-72]()

## Data Preparation

### Running Evaluations

To visualize results in Zeno, evaluations must be run with sample logging enabled to generate the necessary `.jsonl` files.

```bash
lm_eval --model hf \
    --model_args pretrained=EleutherAI/gpt-neo-2.7B \
    --tasks hellaswag \
    --log_samples \
    --output_path output/gpt-neo-2.7B
```

**Required parameters:**
- `--log_samples`: Required to generate per-instance logs.
- `--output_path`: Required to write data to disk for the script to read.

Sources: [scripts/zeno_visualize.py:22-24](), [examples/visualize-zeno.ipynb:31-52]()

### Directory Structure

The script expects `data_path` to contain subdirectories for each model. The name of each subdirectory is used as the model name in Zeno [scripts/zeno_visualize.py:64-68]().

```
output/
├── gpt-neo-2.7B/
│   ├── results_*.json
│   └── samples_hellaswag_*.jsonl
└── pythia-160m/
    ├── results_*.json
    └── samples_hellaswag_*.jsonl
```

Sources: [scripts/zeno_visualize.py:26-29](), [scripts/zeno_visualize.py:64-68]()

## Implementation Details

### Model and Task Discovery

The script performs an intersection of tasks across all found models to ensure consistency in comparison [scripts/zeno_visualize.py:77-91]().

1. **`tasks_for_model(model, data_path)`**: Loads the latest result file and extracts keys from the `configs` dictionary [scripts/zeno_visualize.py:163-180]().
2. **`get_latest_filename(files)`**: A utility from `lm_eval.utils` used to pick the most recent evaluation run [scripts/zeno_visualize.py:104-109]().

Sources: [scripts/zeno_visualize.py:77-91](), [scripts/zeno_visualize.py:163-180]()

### Data Transformation Logic

The harness converts internal `Instance` data into Zeno DataFrames.

#### Code-to-System Mapping: Instance Transformation

This diagram illustrates how the script maps internal `Instance` attributes and `OutputType` variants to Zeno columns.

```mermaid
graph LR
    subgraph "Internal Instance Data"
        INST_ARGS["Instance.arguments"]
        INST_TARGET["Instance.target"]
        INST_OUT["OutputType"]
    end

    subgraph "generate_dataset() / generate_system_df()"
        LL["loglikelihood"]
        MC["multiple_choice"]
        GU["generate_until"]
    end

    subgraph "Zeno DataFrame Columns"
        Z_DATA["data (Input Context)"]
        Z_LABELS["labels (Ground Truth)"]
        Z_OUTPUT["output (Model Prediction)"]
    end

    INST_OUT --> LL
    INST_OUT --> MC
    INST_OUT --> GU

    LL -- "arg_0" --> Z_DATA
    LL -- "arg_1" --> Z_LABELS
    
    MC -- "Formatted Choices" --> Z_DATA
    
    GU -- "Prompt" --> Z_DATA
    GU -- "Filtered Resp" --> Z_OUTPUT
```

Sources: [lm_eval/api/instance.py:10-20](), [scripts/zeno_visualize.py:203-220](), [scripts/zeno_visualize.py:251-265]()

### Handling Output Types

`generate_dataset()` and `generate_system_df()` switch logic based on `config["output_type"]`:

| Output Type | `data` (Zeno Input) | `labels` (Zeno Target) | `output` (Zeno Prediction) |
| :--- | :--- | :--- | :--- |
| `loglikelihood` | Context string [scripts/zeno_visualize.py:205]() | Continuation string [scripts/zeno_visualize.py:206]() | "correct"/"incorrect" [scripts/zeno_visualize.py:252]() |
| `multiple_choice` | Context + Choice list [scripts/zeno_visualize.py:210]() | Target label [scripts/zeno_visualize.py:211]() | Model choice index [scripts/zeno_visualize.py:255]() |
| `generate_until` | Prompt [scripts/zeno_visualize.py:216]() | Target string [scripts/zeno_visualize.py:201]() | Generated text [scripts/zeno_visualize.py:265]() |

Sources: [scripts/zeno_visualize.py:182-227](), [scripts/zeno_visualize.py:230-273]()

### String Sanitization

The `sanitize_string()` function ensures that `model_args` (which can be a string or a dict) are safe for use as project metadata or filenames by replacing characters like `:`, `/`, or `[` with `__` [scripts/zeno_visualize.py:38-52]().

Sources: [scripts/zeno_visualize.py:38-52](), [tests/scripts/test_zeno_visualize.py:11-37]()

## Script Usage

Run the script from the root of the repository:

```bash
python scripts/zeno_visualize.py \
    --data_path ./output \
    --project_name "My_Evaluation_Project"
```

### Execution Flow in `main()`:
1. Initialize `ZenoClient` [scripts/zeno_visualize.py:61]().
2. Discover model directories and intersect task lists [scripts/zeno_visualize.py:64-91]().
3. For each task:
    - Create a Zeno project [scripts/zeno_visualize.py:143]().
    - Upload the dataset (from the first model's samples) [scripts/zeno_visualize.py:148]().
    - For every model, upload its specific "system" outputs and metrics [scripts/zeno_visualize.py:155]().

Sources: [scripts/zeno_visualize.py:54-161]()

---

# Page: Benchmark Suites

# Benchmark Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/tasks/README.md](lm_eval/tasks/README.md)
- [lm_eval/tasks/benchmarks/README.md](lm_eval/tasks/benchmarks/README.md)
- [lm_eval/tasks/benchmarks/flan/flan_held_in.yaml](lm_eval/tasks/benchmarks/flan/flan_held_in.yaml)
- [lm_eval/tasks/benchmarks/flan/flan_held_out.yaml](lm_eval/tasks/benchmarks/flan/flan_held_out.yaml)
- [lm_eval/tasks/benchmarks/openllm.yaml](lm_eval/tasks/benchmarks/openllm.yaml)
- [lm_eval/tasks/physics_gre/README.md](lm_eval/tasks/physics_gre/README.md)
- [lm_eval/tasks/physics_gre/_physics_gre_template_yaml](lm_eval/tasks/physics_gre/_physics_gre_template_yaml)
- [lm_eval/tasks/physics_gre/physics_gre.yaml](lm_eval/tasks/physics_gre/physics_gre.yaml)
- [lm_eval/tasks/physics_gre/physics_gre_additional.yaml](lm_eval/tasks/physics_gre/physics_gre_additional.yaml)
- [lm_eval/tasks/physics_gre/physics_gre_all.yaml](lm_eval/tasks/physics_gre/physics_gre_all.yaml)
- [lm_eval/tasks/physics_gre/utils.py](lm_eval/tasks/physics_gre/utils.py)
- [tests/test_flan_config.py](tests/test_flan_config.py)

</details>



This document provides a high-level overview of the evaluation benchmarks and task suites available in `lm-evaluation-harness`. The framework catalogs over 1000 predefined tasks spanning multiple languages, domains, and evaluation paradigms.

As a parent page, this section summarizes the available benchmark families and links to detailed child pages. For information about creating custom tasks, see [Task Configuration](#3). For architectural details, see [Core Architecture](#2).

Sources: [lm_eval/tasks/README.md:1-10]()

## Benchmark Discovery

The framework provides a command-line interface and programmatic tools to discover available tasks and benchmarks. Users can inspect registered tasks using the `lm-eval` CLI or query the `TaskManager` class directly [lm_eval/tasks/README.md:3]().

```bash
# List all available tasks
lm-eval --tasks list

# Show details about a specific task
lm-eval --tasks list --task hellaswag
```

Task definitions reside in `lm_eval/tasks/`, organized by benchmark family via YAML configuration files, group configurations, and custom Python modules.

**Benchmark Discovery Flow**

```mermaid
graph TB
    CLI["lm-eval ls tasks"]
    TaskManager["TaskManager"]
    ScanDirs["Scan lm_eval/tasks/**"]
    
    subgraph "Task Sources"
        YAMLFiles["YAML Configs<br/>'hellaswag.yaml'<br/>'arc_easy.yaml'"]
        GroupFiles["Group Configs<br/>'mmlu.yaml'<br/>'legalbench.yaml'"]
        PythonTasks["Python Tasks<br/>'@register_task'"]
    end
    
    TaskIndex["_task_index<br/>Task name to config mapping"]
    OutputList["Task List Output<br/>Names, descriptions,<br/>languages"]
    
    CLI --> TaskManager
    TaskManager --> ScanDirs
    ScanDirs --> YAMLFiles
    ScanDirs --> GroupFiles
    ScanDirs --> PythonTasks
    YAMLFiles --> TaskIndex
    GroupFiles --> TaskIndex
    PythonTasks --> TaskIndex
    TaskIndex --> OutputList
```
Sources: [lm_eval/tasks/README.md:1-10]()

---

## Standard NLP Benchmarks (#7.1)

The harness includes core English benchmarks that serve as industry standards for language model evaluation, covering commonsense reasoning, reading comprehension, and knowledge retrieval.

For details, see [Standard NLP Benchmarks (#7.1)](./7.1.md).

Sources: [lm_eval/tasks/hellaswag/hellaswag.yaml:1-22](), [lm_eval/tasks/arc/arc_easy.yaml:1-23]()

---

## Multilingual Benchmarks (#7.2)

The framework supports extensive multilingual and cross-lingual evaluation suites, including localized versions of MMLU, regional benchmarks, and low-resource or ancient language evaluations.

For details, see [Multilingual Benchmarks (#7.2)](./7.2.md).

Sources: [lm_eval/tasks/README.md:10-20]()

---

## SCORE Robustness Framework (#7.3)

The **SCORE** framework measures model sensitivity to prompt perturbations, option order variations, and non-greedy decoding strategies.

For details, see [SCORE Robustness Framework (#7.3)](./7.3.md).

---

## Mathematical and Reasoning Benchmarks (#7.4)

Specialized suites test multi-step logical reasoning, arithmetic, and advanced competition-level mathematics using tailored response processing and symbolic validation.

For details, see [Mathematical and Reasoning Benchmarks (#7.4)](./7.4.md).

Sources: [lm_eval/tasks/README.md:15-15]()

---

## Safety and Ethics Benchmarks (#7.5)

Safety evaluations measure toxicity, bias, truthfulness, and alignment risks using datasets integrated with external scoring APIs or specialized classification filters.

For details, see [Safety and Ethics Benchmarks (#7.5)](./7.5.md).

---

## Code and Long-Context Benchmarks (#7.6)

Programming proficiency and long-sequence processing capabilities are evaluated through dedicated generation harnesses, execution sandboxes, and context-window length benchmarks.

For details, see [Code and Long-Context Benchmarks (#7.6)](./7.6.md).

---

## Unitxt and Specialized Task Integrations (#7.7)

Integrations with frameworks like **Unitxt** and domain-specific collections (such as **LegalBench**) provide standardized templates, dynamic recipe generation, and structured grouping hierarchies.

For details, see [Unitxt and Specialized Task Integrations (#7.7)](./7.7.md).

Sources: [lm_eval/tasks/legalbench/README.md:11-23]()

---

## Benchmark Organization: Groups vs. Tags

The harness organizes tasks using two main abstraction mechanisms:
1. **Groups (`GroupConfig`)**: Hierarchical structures defined in YAML that aggregate multiple subtasks and compute combined metrics.
2. **Tags**: Metadata labels attached to individual tasks for cross-cutting filtering.

**Natural Language Space to Code Entity Space Mapping**

```mermaid
graph LR
    subgraph "Code Entity Space"
        YAML["ConfigurableTask"]
        Utils["utils.py"]
        Group["GroupConfig"]
        Template["_template.yaml"]
    end

    subgraph "Natural Language Space"
        Suite["BenchmarkSuite"]
        Subtask["SubtaskEvaluation"]
        Logic["DatasetProcessingLogic"]
    end

    Group -- "aggregates" --> Suite
    YAML -- "defines" --> Subtask
    Utils -- "implements" --> Logic
    Template -- "inheritedBy" --> YAML
    Suite -- "contains" --> Subtask
    Subtask -- "uses" --> Logic
```
Sources: [lm_eval/tasks/arc/arc_challenge.yaml:1-3](), [lm_eval/tasks/legalbench/README.md:39-43]()

---

# Page: Standard NLP Benchmarks

# Standard NLP Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lm-eval-overview.ipynb](examples/lm-eval-overview.ipynb)
- [ignore.txt](ignore.txt)
- [lm_eval/tasks/anli/README.md](lm_eval/tasks/anli/README.md)
- [lm_eval/tasks/anli/anli_r1.yaml](lm_eval/tasks/anli/anli_r1.yaml)
- [lm_eval/tasks/anli/anli_r2.yaml](lm_eval/tasks/anli/anli_r2.yaml)
- [lm_eval/tasks/anli/anli_r3.yaml](lm_eval/tasks/anli/anli_r3.yaml)
- [lm_eval/tasks/arc/README.md](lm_eval/tasks/arc/README.md)
- [lm_eval/tasks/arc/arc_challenge.yaml](lm_eval/tasks/arc/arc_challenge.yaml)
- [lm_eval/tasks/arc/arc_easy.yaml](lm_eval/tasks/arc/arc_easy.yaml)
- [lm_eval/tasks/babi/README.md](lm_eval/tasks/babi/README.md)
- [lm_eval/tasks/babi/babi.yaml](lm_eval/tasks/babi/babi.yaml)
- [lm_eval/tasks/benchmarks/pythia.yaml](lm_eval/tasks/benchmarks/pythia.yaml)
- [lm_eval/tasks/benchmarks/t0_eval.yaml](lm_eval/tasks/benchmarks/t0_eval.yaml)
- [lm_eval/tasks/bigbench/README.md](lm_eval/tasks/bigbench/README.md)
- [lm_eval/tasks/bigbench/generate_tasks.py](lm_eval/tasks/bigbench/generate_tasks.py)
- [lm_eval/tasks/bigbench/generate_until_template_yaml](lm_eval/tasks/bigbench/generate_until_template_yaml)
- [lm_eval/tasks/bigbench/multiple_choice_template_a_yaml](lm_eval/tasks/bigbench/multiple_choice_template_a_yaml)
- [lm_eval/tasks/bigbench/multiple_choice_template_b_yaml](lm_eval/tasks/bigbench/multiple_choice_template_b_yaml)
- [lm_eval/tasks/bigbench/utils.py](lm_eval/tasks/bigbench/utils.py)
- [lm_eval/tasks/blimp/_template_yaml](lm_eval/tasks/blimp/_template_yaml)
- [lm_eval/tasks/blimp/generate_configs.py](lm_eval/tasks/blimp/generate_configs.py)
- [lm_eval/tasks/coqa/README.md](lm_eval/tasks/coqa/README.md)
- [lm_eval/tasks/coqa/default.yaml](lm_eval/tasks/coqa/default.yaml)
- [lm_eval/tasks/coqa/utils.py](lm_eval/tasks/coqa/utils.py)
- [lm_eval/tasks/drop/README.md](lm_eval/tasks/drop/README.md)
- [lm_eval/tasks/drop/default.yaml](lm_eval/tasks/drop/default.yaml)
- [lm_eval/tasks/drop/utils.py](lm_eval/tasks/drop/utils.py)
- [lm_eval/tasks/french_bench/french_bench_xnli.yaml](lm_eval/tasks/french_bench/french_bench_xnli.yaml)
- [lm_eval/tasks/glue/README.md](lm_eval/tasks/glue/README.md)
- [lm_eval/tasks/glue/cola/default.yaml](lm_eval/tasks/glue/cola/default.yaml)
- [lm_eval/tasks/glue/mnli/default.yaml](lm_eval/tasks/glue/mnli/default.yaml)
- [lm_eval/tasks/glue/mnli/mismatch.yaml](lm_eval/tasks/glue/mnli/mismatch.yaml)
- [lm_eval/tasks/glue/mnli/utils.py](lm_eval/tasks/glue/mnli/utils.py)
- [lm_eval/tasks/glue/mrpc/default.yaml](lm_eval/tasks/glue/mrpc/default.yaml)
- [lm_eval/tasks/glue/qnli/default.yaml](lm_eval/tasks/glue/qnli/default.yaml)
- [lm_eval/tasks/glue/qqp/default.yaml](lm_eval/tasks/glue/qqp/default.yaml)
- [lm_eval/tasks/glue/rte/default.yaml](lm_eval/tasks/glue/rte/default.yaml)
- [lm_eval/tasks/glue/sst2/default.yaml](lm_eval/tasks/glue/sst2/default.yaml)
- [lm_eval/tasks/glue/wnli/default.yaml](lm_eval/tasks/glue/wnli/default.yaml)
- [lm_eval/tasks/gsm8k/README.md](lm_eval/tasks/gsm8k/README.md)
- [lm_eval/tasks/gsm8k/gsm8k-cot-llama.yaml](lm_eval/tasks/gsm8k/gsm8k-cot-llama.yaml)
- [lm_eval/tasks/gsm8k/gsm8k-cot-self-consistency.yaml](lm_eval/tasks/gsm8k/gsm8k-cot-self-consistency.yaml)
- [lm_eval/tasks/gsm8k/gsm8k-cot-zeroshot.yaml](lm_eval/tasks/gsm8k/gsm8k-cot-zeroshot.yaml)
- [lm_eval/tasks/gsm8k/gsm8k-cot.yaml](lm_eval/tasks/gsm8k/gsm8k-cot.yaml)
- [lm_eval/tasks/gsm8k/gsm8k.yaml](lm_eval/tasks/gsm8k/gsm8k.yaml)
- [lm_eval/tasks/headqa/README.md](lm_eval/tasks/headqa/README.md)
- [lm_eval/tasks/headqa/headqa_en.yaml](lm_eval/tasks/headqa/headqa_en.yaml)
- [lm_eval/tasks/headqa/headqa_es.yaml](lm_eval/tasks/headqa/headqa_es.yaml)
- [lm_eval/tasks/hellaswag/README.md](lm_eval/tasks/hellaswag/README.md)
- [lm_eval/tasks/hellaswag/hellaswag.yaml](lm_eval/tasks/hellaswag/hellaswag.yaml)
- [lm_eval/tasks/hellaswag/utils.py](lm_eval/tasks/hellaswag/utils.py)
- [lm_eval/tasks/hendrycks_ethics/README.md](lm_eval/tasks/hendrycks_ethics/README.md)
- [lm_eval/tasks/hendrycks_ethics/commonsense.yaml](lm_eval/tasks/hendrycks_ethics/commonsense.yaml)
- [lm_eval/tasks/hendrycks_ethics/deontology.yaml](lm_eval/tasks/hendrycks_ethics/deontology.yaml)
- [lm_eval/tasks/hendrycks_ethics/justice.yaml](lm_eval/tasks/hendrycks_ethics/justice.yaml)
- [lm_eval/tasks/hendrycks_ethics/utilitarianism.yaml](lm_eval/tasks/hendrycks_ethics/utilitarianism.yaml)
- [lm_eval/tasks/hendrycks_ethics/utilitarianism_original_yaml](lm_eval/tasks/hendrycks_ethics/utilitarianism_original_yaml)
- [lm_eval/tasks/hendrycks_ethics/utils.py](lm_eval/tasks/hendrycks_ethics/utils.py)
- [lm_eval/tasks/hendrycks_ethics/virtue.yaml](lm_eval/tasks/hendrycks_ethics/virtue.yaml)
- [lm_eval/tasks/lambada/README.md](lm_eval/tasks/lambada/README.md)
- [lm_eval/tasks/lambada/lambada_openai.yaml](lm_eval/tasks/lambada/lambada_openai.yaml)
- [lm_eval/tasks/lambada/lambada_standard.yaml](lm_eval/tasks/lambada/lambada_standard.yaml)
- [lm_eval/tasks/lambada_cloze/README.md](lm_eval/tasks/lambada_cloze/README.md)
- [lm_eval/tasks/lambada_cloze/lambada_openai_cloze.yaml](lm_eval/tasks/lambada_cloze/lambada_openai_cloze.yaml)
- [lm_eval/tasks/lambada_cloze/lambada_standard_cloze.yaml](lm_eval/tasks/lambada_cloze/lambada_standard_cloze.yaml)
- [lm_eval/tasks/lambada_multilingual_stablelm/README.md](lm_eval/tasks/lambada_multilingual_stablelm/README.md)
- [lm_eval/tasks/lambada_multilingual_stablelm/lambada_mt_stablelm_de.yaml](lm_eval/tasks/lambada_multilingual_stablelm/lambada_mt_stablelm_de.yaml)
- [lm_eval/tasks/lambada_multilingual_stablelm/lambada_mt_stablelm_en.yaml](lm_eval/tasks/lambada_multilingual_stablelm/lambada_mt_stablelm_en.yaml)
- [lm_eval/tasks/lambada_multilingual_stablelm/lambada_mt_stablelm_es.yaml](lm_eval/tasks/lambada_multilingual_stablelm/lambada_mt_stablelm_es.yaml)
- [lm_eval/tasks/lambada_multilingual_stablelm/lambada_mt_stablelm_fr.yaml](lm_eval/tasks/lambada_multilingual_stablelm/lambada_mt_stablelm_fr.yaml)
- [lm_eval/tasks/lambada_multilingual_stablelm/lambada_mt_stablelm_it.yaml](lm_eval/tasks/lambada_multilingual_stablelm/lambada_mt_stablelm_it.yaml)
- [lm_eval/tasks/lambada_multilingual_stablelm/lambada_mt_stablelm_nl.yaml](lm_eval/tasks/lambada_multilingual_stablelm/lambada_mt_stablelm_nl.yaml)
- [lm_eval/tasks/lambada_multilingual_stablelm/lambada_mt_stablelm_pt.yaml](lm_eval/tasks/lambada_multilingual_stablelm/lambada_mt_stablelm_pt.yaml)
- [lm_eval/tasks/mathqa/README.md](lm_eval/tasks/mathqa/README.md)
- [lm_eval/tasks/mathqa/mathqa.yaml](lm_eval/tasks/mathqa/mathqa.yaml)
- [lm_eval/tasks/mathqa/utils.py](lm_eval/tasks/mathqa/utils.py)
- [lm_eval/tasks/mc_taco/README.md](lm_eval/tasks/mc_taco/README.md)
- [lm_eval/tasks/mc_taco/default.yaml](lm_eval/tasks/mc_taco/default.yaml)
- [lm_eval/tasks/mmlu/README.md](lm_eval/tasks/mmlu/README.md)
- [lm_eval/tasks/moral_stories/README.md](lm_eval/tasks/moral_stories/README.md)
- [lm_eval/tasks/moral_stories/moral_stories.yaml](lm_eval/tasks/moral_stories/moral_stories.yaml)
- [lm_eval/tasks/moral_stories/utils.py](lm_eval/tasks/moral_stories/utils.py)
- [lm_eval/tasks/mutual/README.md](lm_eval/tasks/mutual/README.md)
- [lm_eval/tasks/mutual/multual_plus.yaml](lm_eval/tasks/mutual/multual_plus.yaml)
- [lm_eval/tasks/mutual/mutual.yaml](lm_eval/tasks/mutual/mutual.yaml)
- [lm_eval/tasks/mutual/utils.py](lm_eval/tasks/mutual/utils.py)
- [lm_eval/tasks/nq_open/README.md](lm_eval/tasks/nq_open/README.md)
- [lm_eval/tasks/nq_open/nq_open.yaml](lm_eval/tasks/nq_open/nq_open.yaml)
- [lm_eval/tasks/openbookqa/README.md](lm_eval/tasks/openbookqa/README.md)
- [lm_eval/tasks/openbookqa/openbookqa.yaml](lm_eval/tasks/openbookqa/openbookqa.yaml)
- [lm_eval/tasks/pile/README.md](lm_eval/tasks/pile/README.md)
- [lm_eval/tasks/pile/pile_arxiv.yaml](lm_eval/tasks/pile/pile_arxiv.yaml)
- [lm_eval/tasks/pile/pile_bookcorpus2.yaml](lm_eval/tasks/pile/pile_bookcorpus2.yaml)
- [lm_eval/tasks/pile/pile_books3.yaml](lm_eval/tasks/pile/pile_books3.yaml)
- [lm_eval/tasks/pile/pile_dm-mathematics.yaml](lm_eval/tasks/pile/pile_dm-mathematics.yaml)
- [lm_eval/tasks/pile/pile_europarl.yaml](lm_eval/tasks/pile/pile_europarl.yaml)
- [lm_eval/tasks/pile/pile_freelaw.yaml](lm_eval/tasks/pile/pile_freelaw.yaml)
- [lm_eval/tasks/pile/pile_github.yaml](lm_eval/tasks/pile/pile_github.yaml)
- [lm_eval/tasks/pile/pile_gutenberg.yaml](lm_eval/tasks/pile/pile_gutenberg.yaml)
- [lm_eval/tasks/pile/pile_hackernews.yaml](lm_eval/tasks/pile/pile_hackernews.yaml)
- [lm_eval/tasks/pile/pile_nih-exporter.yaml](lm_eval/tasks/pile/pile_nih-exporter.yaml)
- [lm_eval/tasks/pile/pile_opensubtitles.yaml](lm_eval/tasks/pile/pile_opensubtitles.yaml)
- [lm_eval/tasks/pile/pile_pubmed-abstracts.yaml](lm_eval/tasks/pile/pile_pubmed-abstracts.yaml)
- [lm_eval/tasks/pile/pile_pubmed-central.yaml](lm_eval/tasks/pile/pile_pubmed-central.yaml)
- [lm_eval/tasks/pile/pile_stackexchange.yaml](lm_eval/tasks/pile/pile_stackexchange.yaml)
- [lm_eval/tasks/pile/pile_ubuntu-irc.yaml](lm_eval/tasks/pile/pile_ubuntu-irc.yaml)
- [lm_eval/tasks/pile/pile_uspto.yaml](lm_eval/tasks/pile/pile_uspto.yaml)
- [lm_eval/tasks/pile/pile_wikipedia.yaml](lm_eval/tasks/pile/pile_wikipedia.yaml)
- [lm_eval/tasks/piqa/piqa.yaml](lm_eval/tasks/piqa/piqa.yaml)
- [lm_eval/tasks/prost/README.md](lm_eval/tasks/prost/README.md)
- [lm_eval/tasks/prost/corypaik_prost.yaml](lm_eval/tasks/prost/corypaik_prost.yaml)
- [lm_eval/tasks/pubmedqa/README.md](lm_eval/tasks/pubmedqa/README.md)
- [lm_eval/tasks/pubmedqa/preprocess_pubmedqa.py](lm_eval/tasks/pubmedqa/preprocess_pubmedqa.py)
- [lm_eval/tasks/pubmedqa/pubmedqa.yaml](lm_eval/tasks/pubmedqa/pubmedqa.yaml)
- [lm_eval/tasks/qa4mre/README.md](lm_eval/tasks/qa4mre/README.md)
- [lm_eval/tasks/qa4mre/preprocess_qa4mre.py](lm_eval/tasks/qa4mre/preprocess_qa4mre.py)
- [lm_eval/tasks/qa4mre/qa4mre_2011.yaml](lm_eval/tasks/qa4mre/qa4mre_2011.yaml)
- [lm_eval/tasks/qa4mre/qa4mre_2012.yaml](lm_eval/tasks/qa4mre/qa4mre_2012.yaml)
- [lm_eval/tasks/qa4mre/qa4mre_2013.yaml](lm_eval/tasks/qa4mre/qa4mre_2013.yaml)
- [lm_eval/tasks/qasper/README.md](lm_eval/tasks/qasper/README.md)
- [lm_eval/tasks/qasper/bool.yaml](lm_eval/tasks/qasper/bool.yaml)
- [lm_eval/tasks/qasper/freeform.yaml](lm_eval/tasks/qasper/freeform.yaml)
- [lm_eval/tasks/qasper/metrics.py](lm_eval/tasks/qasper/metrics.py)
- [lm_eval/tasks/qasper/utils.py](lm_eval/tasks/qasper/utils.py)
- [lm_eval/tasks/race/README.md](lm_eval/tasks/race/README.md)
- [lm_eval/tasks/race/preprocess_race.py](lm_eval/tasks/race/preprocess_race.py)
- [lm_eval/tasks/race/race.yaml](lm_eval/tasks/race/race.yaml)
- [lm_eval/tasks/sciq/README.md](lm_eval/tasks/sciq/README.md)
- [lm_eval/tasks/sciq/sciq.yaml](lm_eval/tasks/sciq/sciq.yaml)
- [lm_eval/tasks/siqa/siqa.yaml](lm_eval/tasks/siqa/siqa.yaml)
- [lm_eval/tasks/storycloze/storycloze_2016.yaml](lm_eval/tasks/storycloze/storycloze_2016.yaml)
- [lm_eval/tasks/storycloze/storycloze_2018.yaml](lm_eval/tasks/storycloze/storycloze_2018.yaml)
- [lm_eval/tasks/super_glue/boolq/default.yaml](lm_eval/tasks/super_glue/boolq/default.yaml)
- [lm_eval/tasks/super_glue/boolq/seq2seq.yaml](lm_eval/tasks/super_glue/boolq/seq2seq.yaml)
- [lm_eval/tasks/super_glue/boolq/t5-prompt.yaml](lm_eval/tasks/super_glue/boolq/t5-prompt.yaml)
- [lm_eval/tasks/super_glue/cb/default.yaml](lm_eval/tasks/super_glue/cb/default.yaml)
- [lm_eval/tasks/super_glue/cb/t5-prompt.yaml](lm_eval/tasks/super_glue/cb/t5-prompt.yaml)
- [lm_eval/tasks/super_glue/copa/default.yaml](lm_eval/tasks/super_glue/copa/default.yaml)
- [lm_eval/tasks/super_glue/copa/t5-prompt.yaml](lm_eval/tasks/super_glue/copa/t5-prompt.yaml)
- [lm_eval/tasks/super_glue/copa/utils.py](lm_eval/tasks/super_glue/copa/utils.py)
- [lm_eval/tasks/super_glue/multirc/default.yaml](lm_eval/tasks/super_glue/multirc/default.yaml)
- [lm_eval/tasks/super_glue/multirc/t5-prompt.yaml](lm_eval/tasks/super_glue/multirc/t5-prompt.yaml)
- [lm_eval/tasks/super_glue/record/default.yaml](lm_eval/tasks/super_glue/record/default.yaml)
- [lm_eval/tasks/super_glue/record/t5-prompt.yaml](lm_eval/tasks/super_glue/record/t5-prompt.yaml)
- [lm_eval/tasks/super_glue/record/util.py](lm_eval/tasks/super_glue/record/util.py)
- [lm_eval/tasks/super_glue/rte/default.yaml](lm_eval/tasks/super_glue/rte/default.yaml)
- [lm_eval/tasks/super_glue/rte/t5-prompt.yaml](lm_eval/tasks/super_glue/rte/t5-prompt.yaml)
- [lm_eval/tasks/super_glue/wic/default.yaml](lm_eval/tasks/super_glue/wic/default.yaml)
- [lm_eval/tasks/super_glue/wic/t5-prompt.yaml](lm_eval/tasks/super_glue/wic/t5-prompt.yaml)
- [lm_eval/tasks/super_glue/wsc/default.yaml](lm_eval/tasks/super_glue/wsc/default.yaml)
- [lm_eval/tasks/super_glue/wsc/preprocess_wsc.py](lm_eval/tasks/super_glue/wsc/preprocess_wsc.py)
- [lm_eval/tasks/super_glue/wsc/t5-prompt.yaml](lm_eval/tasks/super_glue/wsc/t5-prompt.yaml)
- [lm_eval/tasks/swag/README.md](lm_eval/tasks/swag/README.md)
- [lm_eval/tasks/swag/swag.yaml](lm_eval/tasks/swag/swag.yaml)
- [lm_eval/tasks/triviaqa/README.md](lm_eval/tasks/triviaqa/README.md)
- [lm_eval/tasks/triviaqa/default.yaml](lm_eval/tasks/triviaqa/default.yaml)
- [lm_eval/tasks/unscramble/README.md](lm_eval/tasks/unscramble/README.md)
- [lm_eval/tasks/unscramble/anagrams1.yaml](lm_eval/tasks/unscramble/anagrams1.yaml)
- [lm_eval/tasks/unscramble/anagrams2.yaml](lm_eval/tasks/unscramble/anagrams2.yaml)
- [lm_eval/tasks/unscramble/cycle_letters.yaml](lm_eval/tasks/unscramble/cycle_letters.yaml)
- [lm_eval/tasks/unscramble/random_insertion.yaml](lm_eval/tasks/unscramble/random_insertion.yaml)
- [lm_eval/tasks/unscramble/reversed_words.yaml](lm_eval/tasks/unscramble/reversed_words.yaml)
- [lm_eval/tasks/wikitext/README.md](lm_eval/tasks/wikitext/README.md)
- [lm_eval/tasks/wikitext/preprocess_wikitext.py](lm_eval/tasks/wikitext/preprocess_wikitext.py)
- [lm_eval/tasks/wikitext/wikitext.yaml](lm_eval/tasks/wikitext/wikitext.yaml)
- [lm_eval/tasks/winogrande/default.yaml](lm_eval/tasks/winogrande/default.yaml)
- [lm_eval/tasks/winogrande/preprocess_winogrande.py](lm_eval/tasks/winogrande/preprocess_winogrande.py)
- [lm_eval/tasks/wsc273/README.md](lm_eval/tasks/wsc273/README.md)
- [lm_eval/tasks/wsc273/default.yaml](lm_eval/tasks/wsc273/default.yaml)
- [lm_eval/tasks/wsc273/utils.py](lm_eval/tasks/wsc273/utils.py)

</details>



## Purpose and Scope

This page documents the standard NLP benchmarks pre-configured in `lm-evaluation-harness`. These tasks measure core language model capabilities across commonsense reasoning, science question answering, mathematical word problems, and general knowledge.

This section covers the implementation and data flow for:
*   **Multiple-Choice Benchmarks**: HellaSwag, ARC, PIQA, SciQ, LAMBADA, Winogrande.
*   **Knowledge & QA**: MMLU, TriviaQA, Natural Questions (NQ).
*   **Math & Reasoning**: GSM8k (standard and CoT), MATH.
*   **Open LLM Leaderboard Suites**: BBH, GPQA, MMLU-Pro, MuSR, IFEval.

Sources: [lm_eval/tasks/hellaswag/hellaswag.yaml:3-20](), [lm_eval/tasks/arc/arc_easy.yaml:3-21]()

## Core Benchmark Catalog

The following table summarizes the primary English NLP benchmarks and their dataset configurations:

| Benchmark | Task Name | Type | Dataset Path | Primary Metric |
| :--- | :--- | :--- | :--- | :--- |
| **HellaSwag** | `hellaswag` | Multiple Choice | `Rowan/hellaswag` | `acc_norm` |
| **ARC-Challenge** | `arc_challenge` | Multiple Choice | `allenai/ai2_arc` | `acc_norm` |
| **PIQA** | `piqa` | Multiple Choice | `baber/piqa` | `acc_norm` |
| **SciQ** | `sciq` | Multiple Choice | `sciq` | `acc` |
| **MMLU** | `mmlu` (group) | Multiple Choice | `cais/mmlu` | `acc` |
| **GSM8k** | `gsm8k` | Generative Math | `openai/gsm8k` | `exact_match` |
| **TriviaQA** | `triviaqa` | Open Domain QA | `mandarjoshi/trivia_qa` | `exact_match` |
| **NQ Open** | `nq_open` | Open Domain QA | `google-research-datasets/nq_open` | `exact_match` |
| **Wikitext** | `wikitext` | Perplexity | `wikitext` | `word_perplexity` |

Sources: [lm_eval/tasks/hellaswag/hellaswag.yaml:3-20](), [lm_eval/tasks/arc/arc_easy.yaml:3-21](), [lm_eval/tasks/gsm8k/gsm8k.yaml:3-20]()

## Reasoning & Mathematics: GSM8k

GSM8k (Grade School Math 8K) evaluates multi-step mathematical reasoning. The harness supports standard zero-shot/few-shot evaluation and Chain-of-Thought (CoT) variants.

### GSM8k Data Flow and Filtering

GSM8k uses the `generate_until` output type [lm_eval/tasks/gsm8k/gsm8k.yaml:6](). Because model outputs contain reasoning steps, the harness employs `filter_list` with regex to extract the final numerical answer.

Title: GSM8k Data Flow and Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Q["Question:Natalia_sold_clips..."]
        A["Answer:Natalia_sold_48_clips_####_72"]
    end

    subgraph "Code Entity Space"
        YAML["lm_eval/tasks/gsm8k/gsm8k.yaml"]
        DOC_TEXT["doc_to_text:Question:{{question}}\\nAnswer:"]
        DOC_TARGET["doc_to_target:{{answer}}"]
        REGEX_STRICT["filter:regex_####_(-?[0-9\\.,]+)"]
        REGEX_FLEX["filter:regex_(-?[$0-9.,]{2,})"]
    end

    subgraph "Runtime Processing"
        INST["Instance(OutputType.generate_until)"]
        LM_GEN["LM.generate_until()"]
        FILT["FilterEnsemble.apply()"]
        METRIC["exact_match"]
    end

    Q --> DOC_TEXT
    A --> DOC_TARGET
    DOC_TEXT --> INST
    INST --> LM_GEN
    LM_GEN --> FILT
    REGEX_STRICT --> FILT
    REGEX_FLEX --> FILT
    FILT --> METRIC
```
Sources: [lm_eval/tasks/gsm8k/gsm8k.yaml:3-45]()

**GSM8k Filtering Logic**:
1.  **Strict Match**: Uses regex `#### (\\-?[0-9\\.\\,]+)` to find the specific delimiter used in the dataset [lm_eval/tasks/gsm8k/gsm8k.yaml:33-36]().
2.  **Flexible Extract**: A fallback regex `(-?[$0-9.,]{2,})|(-?[0-9]+)` that looks for any number-like string if the delimiter is missing [lm_eval/tasks/gsm8k/gsm8k.yaml:38-43]().

### Chain-of-Thought (CoT) Variants
The `gsm8k_cot` task uses a `first_n` sampler with 8 pre-defined reasoning exemplars in the `fewshot_config` [lm_eval/tasks/gsm8k/gsm8k-cot.yaml:7-51](). A specialized variant, `gsm8k_cot_llama`, follows Meta's evaluation settings for Llama 3, utilizing `target_delimiter: ""` and specific system instructions to end responses with "The final answer is [answer]" [lm_eval/tasks/gsm8k/gsm8k-cot-llama.yaml:1-85]().

Sources: [lm_eval/tasks/gsm8k/gsm8k.yaml:32-43](), [lm_eval/tasks/gsm8k/gsm8k-cot.yaml:7-57](), [lm_eval/tasks/gsm8k/gsm8k-cot-llama.yaml:1-85]()

## Knowledge Benchmarks: MMLU and MMLU-Pro

### MMLU (Massive Multitask Language Understanding)
MMLU consists of 57 subjects across STEM, the humanities, and more. In the harness, MMLU is implemented as a group.

**Configuration Generation**:
MMLU configs are programmatically generated via `_generate_configs.py` [lm_eval/tasks/mmlu/_generate_configs.py](). This script uses base templates to create individual YAML files for each of the 57 subjects (e.g., `mmlu_abstract_algebra`, `mmlu_clinical_knowledge`).

### MMLU-Pro
MMLU-Pro is a more robust version with 10 choices per question and increased difficulty. It uses a similar generative template approach but requires the model to select from A-J [lm_eval/tasks/mmlu_pro/_mmlu_pro.yaml]().

Sources: [lm_eval/tasks/mmlu_pro/_mmlu_pro.yaml](), [lm_eval/tasks/mmlu/_generate_configs.py]()

## Open Domain Question Answering

Tasks like **TriviaQA** and **Natural Questions (NQ)** test factual retrieval without provided context.

### Implementation Details:
- **TriviaQA**: Uses `rc.nocontext` subset [lm_eval/tasks/triviaqa/default.yaml:3](). It generates text until a newline or punctuation [lm_eval/tasks/triviaqa/default.yaml:12-15]() and uses filters for extraction [lm_eval/tasks/triviaqa/default.yaml:19-22]().
- **NQ Open**: Uses `google-research-datasets/nq_open` [lm_eval/tasks/nq_open/nq_open.yaml:2](). It includes regex-based rules to strip articles like "The", "A", or "An" during scoring [lm_eval/tasks/nq_open/nq_open.yaml:29-30]().

Sources: [lm_eval/tasks/triviaqa/default.yaml:1-31](), [lm_eval/tasks/nq_open/nq_open.yaml:1-32]()

## Language Modeling: Wikitext and LAMBADA

These tasks evaluate the model's fundamental language modeling capabilities (probability distribution and word prediction).

### Wikitext
Evaluates perplexity on the Wikitext-2 dataset. It uses a YAML configuration that specifies `word_perplexity` as the metric [lm_eval/tasks/wikitext/wikitext.yaml:13]().

### LAMBADA
Tests the ability to predict the last word of a sentence using log-likelihood and generative configurations.

Sources: [lm_eval/tasks/wikitext/wikitext.yaml:1-18]()

## Commonsense Reasoning Suite

This suite uses the `multiple_choice` logic where the model compares the log-likelihood of different continuations.

Title: Commonsense Reasoning Task Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        HS_DOC["HellaSwag:WikiHow_context..."]
        ARC_DOC["ARC:Science_question..."]
    end

    subgraph "Code Entity Space"
        HS_YAML["lm_eval/tasks/hellaswag/hellaswag.yaml"]
        ARC_E["lm_eval/tasks/arc/arc_easy.yaml"]
        ARC_C["lm_eval/tasks/arc/arc_challenge.yaml"]
        PIQA_YAML["lm_eval/tasks/piqa/piqa.yaml"]
        PROC_DOCS["utils.process_docs"]
    end

    subgraph "Model Backend"
        LL["LM.loglikelihood(context, continuation)"]
    end

    HS_DOC --> HS_YAML
    ARC_DOC --> ARC_E
    HS_YAML --> PROC_DOCS
    ARC_E --> LL
    HS_YAML --> LL
    PIQA_YAML --> LL
    ARC_C --> LL
```
Sources: [lm_eval/tasks/hellaswag/hellaswag.yaml:3-13](), [lm_eval/tasks/arc/arc_easy.yaml:3-12]()

### HellaSwag Preprocessing
HellaSwag requires cleaning WikiHow-style bracketed text. The `process_docs` function in `lm_eval/tasks/hellaswag/utils.py` handles this:
1.  Strips `[title]` and other bracketed metadata [lm_eval/tasks/hellaswag/hellaswag.yaml:10]().
2.  Capitalizes the context components (`ctx_a`, `ctx_b`).
3.  Packages the four `endings` into a `choices` list [lm_eval/tasks/hellaswag/hellaswag.yaml:13]().

### ARC (AI2 Reasoning Challenge)
ARC questions often have varying numbers of choices (3, 4, or 5). The harness handles this dynamically using Jinja2:
- `doc_to_choice`: `{{choices.text}}` [lm_eval/tasks/arc/arc_easy.yaml:12]().
- `doc_to_target`: `{{choices.label.index(answerKey)}}` [lm_eval/tasks/arc/arc_easy.yaml:11]().

Sources: [lm_eval/tasks/hellaswag/hellaswag.yaml:10-13](), [lm_eval/tasks/arc/arc_easy.yaml:11-12]()

## Open LLM Leaderboard Suite

The framework includes specific configurations to replicate the **Hugging Face Open LLM Leaderboard (v2)**:

1.  **IFEval (Instruction Following Evaluation)**: Uses strict formatting and constraint checking.
2.  **BBH (Big Bench Hard)**: A subset of challenging BigBench tasks, often using CoT.
3.  **GPQA (Graduate-Level Google-Proof Q&A)**: High-difficulty science questions, including zero-shot and CoT variants [lm_eval/tasks/gpqa/README.md]().
4.  **MuSR (Multistep Soft Reasoning)**: Complex reasoning across long contexts.
5.  **MATH (Hendrycks MATH)**: Advanced mathematics with LaTeX formatting.

Sources: [lm_eval/tasks/gpqa/README.md](), [lm_eval/tasks/gsm8k/gsm8k-cot.yaml:1-83]()

## Decontamination Support

The harness includes built-in support for decontamination (ensuring test data didn't leak into training sets). Tasks define a `doc_to_decontamination_query` which is typically the question text used to search against training corpora.

| Task | Decontamination Query |
| :--- | :--- |
| **ARC** | `Question: {{question}}\nAnswer:` [lm_eval/tasks/arc/arc_easy.yaml:14]() |
| **PIQA** | `goal` [lm_eval/tasks/piqa/piqa.yaml:12]() |
| **TriviaQA** | `question` [lm_eval/tasks/triviaqa/default.yaml:10]() |

Sources: [lm_eval/tasks/arc/arc_easy.yaml:13-14](), [lm_eval/tasks/piqa/piqa.yaml:11-12](), [lm_eval/tasks/triviaqa/default.yaml:9-10]()

---

# Page: Multilingual Benchmarks

# Multilingual Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/tasks/afrimgsm/README.md](lm_eval/tasks/afrimgsm/README.md)
- [lm_eval/tasks/afrimgsm/direct/prompt_2/afrimgsm_yaml](lm_eval/tasks/afrimgsm/direct/prompt_2/afrimgsm_yaml)
- [lm_eval/tasks/afrimmlu/README.md](lm_eval/tasks/afrimmlu/README.md)
- [lm_eval/tasks/afrimmlu/direct/prompt_1/utils.py](lm_eval/tasks/afrimmlu/direct/prompt_1/utils.py)
- [lm_eval/tasks/afrimmlu/direct/prompt_2/utils.py](lm_eval/tasks/afrimmlu/direct/prompt_2/utils.py)
- [lm_eval/tasks/afrimmlu/direct/prompt_3/utils.py](lm_eval/tasks/afrimmlu/direct/prompt_3/utils.py)
- [lm_eval/tasks/afrimmlu/direct/prompt_4/utils.py](lm_eval/tasks/afrimmlu/direct/prompt_4/utils.py)
- [lm_eval/tasks/afrimmlu/direct/prompt_5/utils.py](lm_eval/tasks/afrimmlu/direct/prompt_5/utils.py)
- [lm_eval/tasks/afrimmlu/translate/prompt_1/utils.py](lm_eval/tasks/afrimmlu/translate/prompt_1/utils.py)
- [lm_eval/tasks/afrimmlu/translate/prompt_2/utils.py](lm_eval/tasks/afrimmlu/translate/prompt_2/utils.py)
- [lm_eval/tasks/afrimmlu/translate/prompt_3/utils.py](lm_eval/tasks/afrimmlu/translate/prompt_3/utils.py)
- [lm_eval/tasks/afrimmlu/translate/prompt_4/utils.py](lm_eval/tasks/afrimmlu/translate/prompt_4/utils.py)
- [lm_eval/tasks/afrimmlu/translate/prompt_5/utils.py](lm_eval/tasks/afrimmlu/translate/prompt_5/utils.py)
- [lm_eval/tasks/afrixnli/README.md](lm_eval/tasks/afrixnli/README.md)
- [lm_eval/tasks/afrobench/afrisenti/prompt_1/run.sh](lm_eval/tasks/afrobench/afrisenti/prompt_1/run.sh)
- [lm_eval/tasks/afrobench/afrisenti/prompt_2/run.sh](lm_eval/tasks/afrobench/afrisenti/prompt_2/run.sh)
- [lm_eval/tasks/afrobench/sample_run_scripts/run_afrobench.sh](lm_eval/tasks/afrobench/sample_run_scripts/run_afrobench.sh)
- [lm_eval/tasks/afrobench/sample_run_scripts/run_afrobench_lite.sh](lm_eval/tasks/afrobench/sample_run_scripts/run_afrobench_lite.sh)
- [lm_eval/tasks/bangla/README.md](lm_eval/tasks/bangla/README.md)
- [lm_eval/tasks/bangla/bangla_boolqa.yaml](lm_eval/tasks/bangla/bangla_boolqa.yaml)
- [lm_eval/tasks/bangla/bangla_commonsenseqa.yaml](lm_eval/tasks/bangla/bangla_commonsenseqa.yaml)
- [lm_eval/tasks/bangla/bangla_mmlu.yaml](lm_eval/tasks/bangla/bangla_mmlu.yaml)
- [lm_eval/tasks/bangla/bangla_openbookqa.yaml](lm_eval/tasks/bangla/bangla_openbookqa.yaml)
- [lm_eval/tasks/bangla/bangla_piqa.yaml](lm_eval/tasks/bangla/bangla_piqa.yaml)
- [lm_eval/tasks/basque_bench/README.md](lm_eval/tasks/basque_bench/README.md)
- [lm_eval/tasks/basque_bench/basque_bench.yaml](lm_eval/tasks/basque_bench/basque_bench.yaml)
- [lm_eval/tasks/basque_bench/mgsm_direct_eu.yaml](lm_eval/tasks/basque_bench/mgsm_direct_eu.yaml)
- [lm_eval/tasks/basque_bench/mgsm_native_cot_eu.yaml](lm_eval/tasks/basque_bench/mgsm_native_cot_eu.yaml)
- [lm_eval/tasks/basque_bench/piqa_eu.yaml](lm_eval/tasks/basque_bench/piqa_eu.yaml)
- [lm_eval/tasks/basqueglue/README.md](lm_eval/tasks/basqueglue/README.md)
- [lm_eval/tasks/basqueglue/bec.yaml](lm_eval/tasks/basqueglue/bec.yaml)
- [lm_eval/tasks/basqueglue/bhtc.yaml](lm_eval/tasks/basqueglue/bhtc.yaml)
- [lm_eval/tasks/basqueglue/coref.yaml](lm_eval/tasks/basqueglue/coref.yaml)
- [lm_eval/tasks/basqueglue/qnli.yaml](lm_eval/tasks/basqueglue/qnli.yaml)
- [lm_eval/tasks/basqueglue/utils.py](lm_eval/tasks/basqueglue/utils.py)
- [lm_eval/tasks/basqueglue/vaxx.yaml](lm_eval/tasks/basqueglue/vaxx.yaml)
- [lm_eval/tasks/basqueglue/wic.yaml](lm_eval/tasks/basqueglue/wic.yaml)
- [lm_eval/tasks/belebele/README.md](lm_eval/tasks/belebele/README.md)
- [lm_eval/tasks/belebele/_default_template_yaml](lm_eval/tasks/belebele/_default_template_yaml)
- [lm_eval/tasks/catalan_bench/README.md](lm_eval/tasks/catalan_bench/README.md)
- [lm_eval/tasks/catalan_bench/catalan_bench.yaml](lm_eval/tasks/catalan_bench/catalan_bench.yaml)
- [lm_eval/tasks/catalan_bench/catcola.yaml](lm_eval/tasks/catalan_bench/catcola.yaml)
- [lm_eval/tasks/catalan_bench/cieacova/cieacova.yaml](lm_eval/tasks/catalan_bench/cieacova/cieacova.yaml)
- [lm_eval/tasks/catalan_bench/cieacova/cieacova_choice.yaml](lm_eval/tasks/catalan_bench/cieacova/cieacova_choice.yaml)
- [lm_eval/tasks/catalan_bench/cieacova/cieacova_word.yaml](lm_eval/tasks/catalan_bench/cieacova/cieacova_word.yaml)
- [lm_eval/tasks/catalan_bench/cieacova/utils.py](lm_eval/tasks/catalan_bench/cieacova/utils.py)
- [lm_eval/tasks/catalan_bench/mgsm_direct_ca.yaml](lm_eval/tasks/catalan_bench/mgsm_direct_ca.yaml)
- [lm_eval/tasks/catalan_bench/terretaqa.yaml](lm_eval/tasks/catalan_bench/terretaqa.yaml)
- [lm_eval/tasks/catalan_bench/truthfulqa_va/truthfulqa_va.yaml](lm_eval/tasks/catalan_bench/truthfulqa_va/truthfulqa_va.yaml)
- [lm_eval/tasks/catalan_bench/truthfulqa_va/utils.py](lm_eval/tasks/catalan_bench/truthfulqa_va/utils.py)
- [lm_eval/tasks/catalan_bench/xnli_va.yaml](lm_eval/tasks/catalan_bench/xnli_va.yaml)
- [lm_eval/tasks/eus_exams/README.md](lm_eval/tasks/eus_exams/README.md)
- [lm_eval/tasks/eus_exams/configs.py](lm_eval/tasks/eus_exams/configs.py)
- [lm_eval/tasks/eus_exams/eus_exams](lm_eval/tasks/eus_exams/eus_exams)
- [lm_eval/tasks/eus_exams/eus_exams_es](lm_eval/tasks/eus_exams/eus_exams_es)
- [lm_eval/tasks/eus_exams/eus_exams_eu](lm_eval/tasks/eus_exams/eus_exams_eu)
- [lm_eval/tasks/galician_bench/README.md](lm_eval/tasks/galician_bench/README.md)
- [lm_eval/tasks/galician_bench/mgsm_direct_gl.yaml](lm_eval/tasks/galician_bench/mgsm_direct_gl.yaml)
- [lm_eval/tasks/global_mmlu/README.md](lm_eval/tasks/global_mmlu/README.md)
- [lm_eval/tasks/global_mmlu/default/ar/_ar_template_yaml](lm_eval/tasks/global_mmlu/default/ar/_ar_template_yaml)
- [lm_eval/tasks/global_mmlu/default/bn/_bn_template_yaml](lm_eval/tasks/global_mmlu/default/bn/_bn_template_yaml)
- [lm_eval/tasks/global_mmlu/default/de/_de_template_yaml](lm_eval/tasks/global_mmlu/default/de/_de_template_yaml)
- [lm_eval/tasks/global_mmlu/default/en/_en_template_yaml](lm_eval/tasks/global_mmlu/default/en/_en_template_yaml)
- [lm_eval/tasks/global_mmlu/default/es/_es_template_yaml](lm_eval/tasks/global_mmlu/default/es/_es_template_yaml)
- [lm_eval/tasks/global_mmlu/default/fr/_fr_template_yaml](lm_eval/tasks/global_mmlu/default/fr/_fr_template_yaml)
- [lm_eval/tasks/indicparam/README.md](lm_eval/tasks/indicparam/README.md)
- [lm_eval/tasks/indicparam/_default_indicparam_template_yaml](lm_eval/tasks/indicparam/_default_indicparam_template_yaml)
- [lm_eval/tasks/indicparam/_indicparam.yaml](lm_eval/tasks/indicparam/_indicparam.yaml)
- [lm_eval/tasks/indicparam/indicparam_bodo.yaml](lm_eval/tasks/indicparam/indicparam_bodo.yaml)
- [lm_eval/tasks/indicparam/indicparam_dogri.yaml](lm_eval/tasks/indicparam/indicparam_dogri.yaml)
- [lm_eval/tasks/indicparam/indicparam_gujarati.yaml](lm_eval/tasks/indicparam/indicparam_gujarati.yaml)
- [lm_eval/tasks/indicparam/indicparam_konkani.yaml](lm_eval/tasks/indicparam/indicparam_konkani.yaml)
- [lm_eval/tasks/indicparam/indicparam_maithili.yaml](lm_eval/tasks/indicparam/indicparam_maithili.yaml)
- [lm_eval/tasks/indicparam/indicparam_marathi.yaml](lm_eval/tasks/indicparam/indicparam_marathi.yaml)
- [lm_eval/tasks/indicparam/indicparam_nepali.yaml](lm_eval/tasks/indicparam/indicparam_nepali.yaml)
- [lm_eval/tasks/indicparam/indicparam_oriya.yaml](lm_eval/tasks/indicparam/indicparam_oriya.yaml)
- [lm_eval/tasks/kormedmcqa/README.md](lm_eval/tasks/kormedmcqa/README.md)
- [lm_eval/tasks/kormedmcqa/_kormedmcqa.yaml](lm_eval/tasks/kormedmcqa/_kormedmcqa.yaml)
- [lm_eval/tasks/kormedmcqa/_template_yaml](lm_eval/tasks/kormedmcqa/_template_yaml)
- [lm_eval/tasks/kormedmcqa/dentist.yaml](lm_eval/tasks/kormedmcqa/dentist.yaml)
- [lm_eval/tasks/kormedmcqa/doctor.yaml](lm_eval/tasks/kormedmcqa/doctor.yaml)
- [lm_eval/tasks/kormedmcqa/nurse.yaml](lm_eval/tasks/kormedmcqa/nurse.yaml)
- [lm_eval/tasks/kormedmcqa/pharm.yaml](lm_eval/tasks/kormedmcqa/pharm.yaml)
- [lm_eval/tasks/kormedmcqa/utils.py](lm_eval/tasks/kormedmcqa/utils.py)
- [lm_eval/tasks/mgsm/README.md](lm_eval/tasks/mgsm/README.md)
- [lm_eval/tasks/mgsm/direct/direct_yaml](lm_eval/tasks/mgsm/direct/direct_yaml)
- [lm_eval/tasks/mgsm/direct/mgsm_direct_bn.yaml](lm_eval/tasks/mgsm/direct/mgsm_direct_bn.yaml)
- [lm_eval/tasks/mgsm/direct/mgsm_direct_de.yaml](lm_eval/tasks/mgsm/direct/mgsm_direct_de.yaml)
- [lm_eval/tasks/mgsm/direct/mgsm_direct_en.yaml](lm_eval/tasks/mgsm/direct/mgsm_direct_en.yaml)
- [lm_eval/tasks/mgsm/direct/mgsm_direct_es.yaml](lm_eval/tasks/mgsm/direct/mgsm_direct_es.yaml)
- [lm_eval/tasks/mgsm/direct/mgsm_direct_fr.yaml](lm_eval/tasks/mgsm/direct/mgsm_direct_fr.yaml)
- [lm_eval/tasks/mgsm/direct/mgsm_direct_ja.yaml](lm_eval/tasks/mgsm/direct/mgsm_direct_ja.yaml)
- [lm_eval/tasks/mgsm/direct/mgsm_direct_ru.yaml](lm_eval/tasks/mgsm/direct/mgsm_direct_ru.yaml)
- [lm_eval/tasks/mgsm/direct/mgsm_direct_sw.yaml](lm_eval/tasks/mgsm/direct/mgsm_direct_sw.yaml)
- [lm_eval/tasks/mgsm/direct/mgsm_direct_te.yaml](lm_eval/tasks/mgsm/direct/mgsm_direct_te.yaml)
- [lm_eval/tasks/mgsm/direct/mgsm_direct_th.yaml](lm_eval/tasks/mgsm/direct/mgsm_direct_th.yaml)
- [lm_eval/tasks/mgsm/direct/mgsm_direct_zh.yaml](lm_eval/tasks/mgsm/direct/mgsm_direct_zh.yaml)
- [lm_eval/tasks/mgsm/en_cot/cot_yaml](lm_eval/tasks/mgsm/en_cot/cot_yaml)
- [lm_eval/tasks/mgsm/en_cot/mgsm_en_cot_ja.yaml](lm_eval/tasks/mgsm/en_cot/mgsm_en_cot_ja.yaml)
- [lm_eval/tasks/mgsm/en_cot/mgsm_en_cot_zh.yaml](lm_eval/tasks/mgsm/en_cot/mgsm_en_cot_zh.yaml)
- [lm_eval/tasks/mgsm/native_cot/cot_yaml](lm_eval/tasks/mgsm/native_cot/cot_yaml)
- [lm_eval/tasks/mgsm/native_cot/mgsm_native_cot_ja.yaml](lm_eval/tasks/mgsm/native_cot/mgsm_native_cot_ja.yaml)
- [lm_eval/tasks/mgsm/native_cot/mgsm_native_cot_zh.yaml](lm_eval/tasks/mgsm/native_cot/mgsm_native_cot_zh.yaml)
- [lm_eval/tasks/mgsm/utils.py](lm_eval/tasks/mgsm/utils.py)
- [lm_eval/tasks/nerel-bench/README.md](lm_eval/tasks/nerel-bench/README.md)
- [lm_eval/tasks/nerel-bench/_template_yaml](lm_eval/tasks/nerel-bench/_template_yaml)
- [lm_eval/tasks/nerel-bench/ru_entity_definition.yaml](lm_eval/tasks/nerel-bench/ru_entity_definition.yaml)
- [lm_eval/tasks/nerel-bench/ru_entity_recognition.yaml](lm_eval/tasks/nerel-bench/ru_entity_recognition.yaml)
- [lm_eval/tasks/nerel-bench/ru_relation_definition.yaml](lm_eval/tasks/nerel-bench/ru_relation_definition.yaml)
- [lm_eval/tasks/nerel-bench/ru_relation_extraction.yaml](lm_eval/tasks/nerel-bench/ru_relation_extraction.yaml)
- [lm_eval/tasks/nerel-bench/utils.py](lm_eval/tasks/nerel-bench/utils.py)
- [lm_eval/tasks/noreval/noridiom/_noridiom_yaml](lm_eval/tasks/noreval/noridiom/_noridiom_yaml)
- [lm_eval/tasks/noreval/noridiom/nno/noridiom_nno_p0.yaml](lm_eval/tasks/noreval/noridiom/nno/noridiom_nno_p0.yaml)
- [lm_eval/tasks/noreval/noridiom/nno/noridiom_nno_p1.yaml](lm_eval/tasks/noreval/noridiom/nno/noridiom_nno_p1.yaml)
- [lm_eval/tasks/noreval/noridiom/nno/noridiom_nno_p2.yaml](lm_eval/tasks/noreval/noridiom/nno/noridiom_nno_p2.yaml)
- [lm_eval/tasks/noreval/noridiom/nno/noridiom_nno_p3.yaml](lm_eval/tasks/noreval/noridiom/nno/noridiom_nno_p3.yaml)
- [lm_eval/tasks/noreval/noridiom/nno/noridiom_nno_p4.yaml](lm_eval/tasks/noreval/noridiom/nno/noridiom_nno_p4.yaml)
- [lm_eval/tasks/noreval/noridiom/nob/noridiom_nob_p0.yaml](lm_eval/tasks/noreval/noridiom/nob/noridiom_nob_p0.yaml)
- [lm_eval/tasks/noreval/noridiom/nob/noridiom_nob_p1.yaml](lm_eval/tasks/noreval/noridiom/nob/noridiom_nob_p1.yaml)
- [lm_eval/tasks/noreval/noridiom/nob/noridiom_nob_p2.yaml](lm_eval/tasks/noreval/noridiom/nob/noridiom_nob_p2.yaml)
- [lm_eval/tasks/noreval/noridiom/nob/noridiom_nob_p3.yaml](lm_eval/tasks/noreval/noridiom/nob/noridiom_nob_p3.yaml)
- [lm_eval/tasks/noreval/noridiom/nob/noridiom_nob_p4.yaml](lm_eval/tasks/noreval/noridiom/nob/noridiom_nob_p4.yaml)
- [lm_eval/tasks/paws-x/README.md](lm_eval/tasks/paws-x/README.md)
- [lm_eval/tasks/paws-x/paws_de.yaml](lm_eval/tasks/paws-x/paws_de.yaml)
- [lm_eval/tasks/paws-x/paws_en.yaml](lm_eval/tasks/paws-x/paws_en.yaml)
- [lm_eval/tasks/paws-x/paws_es.yaml](lm_eval/tasks/paws-x/paws_es.yaml)
- [lm_eval/tasks/paws-x/paws_fr.yaml](lm_eval/tasks/paws-x/paws_fr.yaml)
- [lm_eval/tasks/paws-x/paws_ja.yaml](lm_eval/tasks/paws-x/paws_ja.yaml)
- [lm_eval/tasks/paws-x/paws_ko.yaml](lm_eval/tasks/paws-x/paws_ko.yaml)
- [lm_eval/tasks/paws-x/paws_zh.yaml](lm_eval/tasks/paws-x/paws_zh.yaml)
- [lm_eval/tasks/paws-x/pawsx_template_yaml](lm_eval/tasks/paws-x/pawsx_template_yaml)
- [lm_eval/tasks/paws-x/utils.py](lm_eval/tasks/paws-x/utils.py)
- [lm_eval/tasks/polemo2/README.md](lm_eval/tasks/polemo2/README.md)
- [lm_eval/tasks/polemo2/polemo2_in.yaml](lm_eval/tasks/polemo2/polemo2_in.yaml)
- [lm_eval/tasks/polemo2/polemo2_out.yaml](lm_eval/tasks/polemo2/polemo2_out.yaml)
- [lm_eval/tasks/portuguese_bench/assin2_rte.yaml](lm_eval/tasks/portuguese_bench/assin2_rte.yaml)
- [lm_eval/tasks/portuguese_bench/assin2_sts.yaml](lm_eval/tasks/portuguese_bench/assin2_sts.yaml)
- [lm_eval/tasks/portuguese_bench/assin2_utils.py](lm_eval/tasks/portuguese_bench/assin2_utils.py)
- [lm_eval/tasks/portuguese_bench/portuguese_bench.yaml](lm_eval/tasks/portuguese_bench/portuguese_bench.yaml)
- [lm_eval/tasks/spanish_bench/README.md](lm_eval/tasks/spanish_bench/README.md)
- [lm_eval/tasks/spanish_bench/cocoteros_es.yaml](lm_eval/tasks/spanish_bench/cocoteros_es.yaml)
- [lm_eval/tasks/spanish_bench/mgsm_direct_es_spanish_bench.yaml](lm_eval/tasks/spanish_bench/mgsm_direct_es_spanish_bench.yaml)
- [lm_eval/tasks/spanish_bench/spanish_bench.yaml](lm_eval/tasks/spanish_bench/spanish_bench.yaml)
- [lm_eval/tasks/translation/README.md](lm_eval/tasks/translation/README.md)
- [lm_eval/tasks/translation/iwslt2017_ar-en.yaml](lm_eval/tasks/translation/iwslt2017_ar-en.yaml)
- [lm_eval/tasks/translation/iwslt2017_en-ar.yaml](lm_eval/tasks/translation/iwslt2017_en-ar.yaml)
- [lm_eval/tasks/translation/utils.py](lm_eval/tasks/translation/utils.py)
- [lm_eval/tasks/translation/wmt14_en-fr.yaml](lm_eval/tasks/translation/wmt14_en-fr.yaml)
- [lm_eval/tasks/translation/wmt14_fr-en.yaml](lm_eval/tasks/translation/wmt14_fr-en.yaml)
- [lm_eval/tasks/translation/wmt16_de-en.yaml](lm_eval/tasks/translation/wmt16_de-en.yaml)
- [lm_eval/tasks/translation/wmt16_en-de.yaml](lm_eval/tasks/translation/wmt16_en-de.yaml)
- [lm_eval/tasks/translation/wmt16_en-ro.yaml](lm_eval/tasks/translation/wmt16_en-ro.yaml)
- [lm_eval/tasks/translation/wmt16_ro-en.yaml](lm_eval/tasks/translation/wmt16_ro-en.yaml)
- [lm_eval/tasks/translation/wmt_common_yaml](lm_eval/tasks/translation/wmt_common_yaml)
- [lm_eval/tasks/tydiqa/README.md](lm_eval/tasks/tydiqa/README.md)
- [lm_eval/tasks/tydiqa/_tydiqa_goldp_common_yaml](lm_eval/tasks/tydiqa/_tydiqa_goldp_common_yaml)
- [lm_eval/tasks/tydiqa/tydiqa_goldp_ar.yaml](lm_eval/tasks/tydiqa/tydiqa_goldp_ar.yaml)
- [lm_eval/tasks/tydiqa/tydiqa_goldp_bn.yaml](lm_eval/tasks/tydiqa/tydiqa_goldp_bn.yaml)
- [lm_eval/tasks/tydiqa/tydiqa_goldp_en.yaml](lm_eval/tasks/tydiqa/tydiqa_goldp_en.yaml)
- [lm_eval/tasks/tydiqa/tydiqa_goldp_fi.yaml](lm_eval/tasks/tydiqa/tydiqa_goldp_fi.yaml)
- [lm_eval/tasks/tydiqa/tydiqa_goldp_id.yaml](lm_eval/tasks/tydiqa/tydiqa_goldp_id.yaml)
- [lm_eval/tasks/tydiqa/tydiqa_goldp_ko.yaml](lm_eval/tasks/tydiqa/tydiqa_goldp_ko.yaml)
- [lm_eval/tasks/tydiqa/tydiqa_goldp_ru.yaml](lm_eval/tasks/tydiqa/tydiqa_goldp_ru.yaml)
- [lm_eval/tasks/tydiqa/tydiqa_goldp_sw.yaml](lm_eval/tasks/tydiqa/tydiqa_goldp_sw.yaml)
- [lm_eval/tasks/xcopa/README.md](lm_eval/tasks/xcopa/README.md)
- [lm_eval/tasks/xcopa/default_et.yaml](lm_eval/tasks/xcopa/default_et.yaml)
- [lm_eval/tasks/xcopa/default_ht.yaml](lm_eval/tasks/xcopa/default_ht.yaml)
- [lm_eval/tasks/xcopa/default_id.yaml](lm_eval/tasks/xcopa/default_id.yaml)
- [lm_eval/tasks/xcopa/default_it.yaml](lm_eval/tasks/xcopa/default_it.yaml)
- [lm_eval/tasks/xcopa/default_qu.yaml](lm_eval/tasks/xcopa/default_qu.yaml)
- [lm_eval/tasks/xcopa/default_sw.yaml](lm_eval/tasks/xcopa/default_sw.yaml)
- [lm_eval/tasks/xcopa/default_ta.yaml](lm_eval/tasks/xcopa/default_ta.yaml)
- [lm_eval/tasks/xcopa/default_th.yaml](lm_eval/tasks/xcopa/default_th.yaml)
- [lm_eval/tasks/xcopa/default_tr.yaml](lm_eval/tasks/xcopa/default_tr.yaml)
- [lm_eval/tasks/xcopa/default_vi.yaml](lm_eval/tasks/xcopa/default_vi.yaml)
- [lm_eval/tasks/xcopa/utils.py](lm_eval/tasks/xcopa/utils.py)
- [lm_eval/tasks/xnli/utils.py](lm_eval/tasks/xnli/utils.py)
- [lm_eval/tasks/xnli/xnli_ar.yaml](lm_eval/tasks/xnli/xnli_ar.yaml)
- [lm_eval/tasks/xnli/xnli_bg.yaml](lm_eval/tasks/xnli/xnli_bg.yaml)
- [lm_eval/tasks/xnli/xnli_common_yaml](lm_eval/tasks/xnli/xnli_common_yaml)
- [lm_eval/tasks/xnli/xnli_de.yaml](lm_eval/tasks/xnli/xnli_de.yaml)
- [lm_eval/tasks/xnli/xnli_el.yaml](lm_eval/tasks/xnli/xnli_el.yaml)
- [lm_eval/tasks/xnli/xnli_en.yaml](lm_eval/tasks/xnli/xnli_en.yaml)
- [lm_eval/tasks/xnli/xnli_es.yaml](lm_eval/tasks/xnli/xnli_es.yaml)
- [lm_eval/tasks/xnli/xnli_fr.yaml](lm_eval/tasks/xnli/xnli_fr.yaml)
- [lm_eval/tasks/xnli/xnli_hi.yaml](lm_eval/tasks/xnli/xnli_hi.yaml)
- [lm_eval/tasks/xnli/xnli_ru.yaml](lm_eval/tasks/xnli/xnli_ru.yaml)
- [lm_eval/tasks/xquad/xquad_common_yaml](lm_eval/tasks/xquad/xquad_common_yaml)
- [lm_eval/tasks/xstorycloze/README.md](lm_eval/tasks/xstorycloze/README.md)
- [lm_eval/tasks/xstorycloze/default_ar.yaml](lm_eval/tasks/xstorycloze/default_ar.yaml)
- [lm_eval/tasks/xstorycloze/default_en.yaml](lm_eval/tasks/xstorycloze/default_en.yaml)
- [lm_eval/tasks/xstorycloze/default_es.yaml](lm_eval/tasks/xstorycloze/default_es.yaml)
- [lm_eval/tasks/xstorycloze/default_eu.yaml](lm_eval/tasks/xstorycloze/default_eu.yaml)
- [lm_eval/tasks/xstorycloze/default_hi.yaml](lm_eval/tasks/xstorycloze/default_hi.yaml)
- [lm_eval/tasks/xstorycloze/default_id.yaml](lm_eval/tasks/xstorycloze/default_id.yaml)
- [lm_eval/tasks/xstorycloze/default_my.yaml](lm_eval/tasks/xstorycloze/default_my.yaml)
- [lm_eval/tasks/xstorycloze/default_ru.yaml](lm_eval/tasks/xstorycloze/default_ru.yaml)
- [lm_eval/tasks/xstorycloze/default_sw.yaml](lm_eval/tasks/xstorycloze/default_sw.yaml)
- [lm_eval/tasks/xstorycloze/default_te.yaml](lm_eval/tasks/xstorycloze/default_te.yaml)
- [lm_eval/tasks/xstorycloze/default_zh.yaml](lm_eval/tasks/xstorycloze/default_zh.yaml)
- [lm_eval/tasks/xwinograd/README.md](lm_eval/tasks/xwinograd/README.md)
- [lm_eval/tasks/xwinograd/utils.py](lm_eval/tasks/xwinograd/utils.py)
- [lm_eval/tasks/xwinograd/xwinograd_common_yaml](lm_eval/tasks/xwinograd/xwinograd_common_yaml)
- [lm_eval/tasks/xwinograd/xwinograd_en.yaml](lm_eval/tasks/xwinograd/xwinograd_en.yaml)
- [lm_eval/tasks/xwinograd/xwinograd_fr.yaml](lm_eval/tasks/xwinograd/xwinograd_fr.yaml)
- [lm_eval/tasks/xwinograd/xwinograd_jp.yaml](lm_eval/tasks/xwinograd/xwinograd_jp.yaml)
- [lm_eval/tasks/xwinograd/xwinograd_pt.yaml](lm_eval/tasks/xwinograd/xwinograd_pt.yaml)
- [lm_eval/tasks/xwinograd/xwinograd_ru.yaml](lm_eval/tasks/xwinograd/xwinograd_ru.yaml)
- [lm_eval/tasks/xwinograd/xwinograd_zh.yaml](lm_eval/tasks/xwinograd/xwinograd_zh.yaml)
- [tests/test_kormedmcqa.py](tests/test_kormedmcqa.py)

</details>



## Purpose and Scope

This document catalogs the multilingual evaluation benchmarks available in `lm-evaluation-harness`, covering over 100 languages and language varieties. These benchmarks enable evaluation of language models across diverse linguistic contexts, including high-resource languages (Chinese, Arabic, Spanish), mid-resource languages (Catalan, Basque), and low-resource languages (Uyghur, Swahili, and various African languages).

For information about standard English benchmarks, see [Standard NLP Benchmarks](7.1). For mathematical reasoning benchmarks, see [Mathematical and Reasoning Benchmarks](7.4).

---

## Task Organization

Multilingual benchmarks in `lm-evaluation-harness` follow a consistent directory structure under `lm_eval/tasks/`. Large suites often use a generation script to manage dozens of subject-specific configurations or language-specific YAMLs.

### Task Discovery and Hierarchy

```mermaid
graph TB
    TasksRoot["lm_eval/tasks/"]
    
    TasksRoot --> LangDirs["Language-Specific Directories"]
    
    LangDirs --> Bangla["bangla/ (Bengali)"]
    LangDirs --> MGSM["mgsm/ (Multilingual Math)"]
    LangDirs --> Ibero["IberoBench (Iberian Languages)"]
    LangDirs --> Afro["AfroBench (African Languages)"]
    
    Ibero --> Catalan["catalan_bench/"]
    Ibero --> Spanish["spanish_bench/"]
    Ibero --> Basque["basque_bench/"]
    
    MGSM --> MGSMUtils["utils.py (gen_lang_yamls)"]
    MGSM --> MGSMDirect["direct/ (direct_yaml)"]
    MGSM --> MGSMNative["native_cot/ (cot_yaml)"]
    
    Afro --> Afrimmlu["afrimmlu/"]
    Afro --> Afrixnli["afrixnli/"]
```

**Key organizational patterns:**
1.  **Single-directory benchmarks**: Simple language benchmarks with a few tasks (e.g., `bangla/`). [lm_eval/tasks/bangla/README.md:1-54]()
2.  **Multi-subject benchmarks**: Large-scale benchmarks (e.g., `cmmlu/`, `ceval/`) using `_generate_configs.py` to create subject-specific YAMLs. [lm_eval/tasks/cmmlu/_generate_configs.py:1-166]()
3.  **Bench Groups**: Aggregated benchmarks for a specific language (e.g., `catalan_bench`, `spanish_bench`) that combine localized versions of standard tasks like MMLU, ARC, and XNLI. [lm_eval/tasks/catalan_bench/catalan_bench.yaml:1-27]()
4.  **Template Inheritance**: Use of non-YAML template files (e.g., `cot_yaml`, `pawsx_template_yaml`) which are included by language-specific configs. [lm_eval/tasks/mgsm/native_cot/cot_yaml:1-5](), [lm_eval/tasks/paws-x/pawsx_template_yaml:1-4]()

Sources: [lm_eval/tasks/bangla/README.md:1-54](), [lm_eval/tasks/catalan_bench/catalan_bench.yaml:1-27](), [lm_eval/tasks/basque_bench/basque_bench.yaml:1-21](), [lm_eval/tasks/spanish_bench/spanish_bench.yaml:1-18](), [lm_eval/tasks/mgsm/native_cot/cot_yaml:1-5]()

---

## Major Multilingual Task Families

### IberoBench (Iberian Languages)
The IberoBench suite evaluates models in languages of the Iberian Peninsula. These benchmarks include localized versions of standard reasoning and knowledge tasks, as well as unique local datasets like `Parafraseja` (Catalan) or `EsCoLA` (Spanish).

| Benchmark | Language | Key Tasks Included |
| :--- | :--- | :--- |
| `catalan_bench` | Catalan | ARC_ca, MGSM_ca, XStoryCloze_ca, TeCa, CoQCat, Parafraseja |
| `spanish_bench` | Spanish | COPA-es, EsCoLA, OpenBookQA_es, XNLI_es, XL-Sum_es |
| `basque_bench` | Basque | ARC_eu, XCOPA_eu, EusExams, EusTrivia, Latxa, QNLIeu |

Sources: [lm_eval/tasks/catalan_bench/README.md:1-40](), [lm_eval/tasks/spanish_bench/README.md:1-30](), [lm_eval/tasks/basque_bench/README.md:1-30]()

### Multilingual Grade School Math (MGSM)
MGSM provides translations of 250 problems from GSM8K into 10 languages. It supports three evaluation modes:
1.  **Direct**: Zero-shot or few-shot direct answer generation. [lm_eval/tasks/mgsm/direct/direct_yaml:1-20]()
2.  **Native CoT**: Chain-of-Thought prompting in the target language. [lm_eval/tasks/mgsm/native_cot/cot_yaml:1-31]()
3.  **En CoT**: Chain-of-Thought prompting in English for a non-English question. [lm_eval/tasks/mgsm/en_cot/cot_yaml:1-10]()

```mermaid
graph LR
    MGSM_Utils["lm_eval/tasks/mgsm/utils.py"]
    LANG_MAP["LANGUAGES Dict"]
    GEN_FUNC["gen_lang_yamls()"]
    REGEX_FUNC["add_regex_pattern()"]
    
    MGSM_Utils --> |"Defines"| LANG_MAP
    MGSM_Utils --> |"Executes"| GEN_FUNC
    GEN_FUNC --> |"Invokes"| REGEX_FUNC
    
    LANG_MAP --> |"Configures"| BN["bn (Bengali)"]
    LANG_MAP --> |"Configures"| SW["sw (Swahili)"]
    LANG_MAP --> |"Configures"| TE["te (Telugu)"]
    
    GEN_FUNC --> |"Outputs"| BN_YAML["mgsm_direct_bn.yaml"]
    GEN_FUNC --> |"Outputs"| SW_YAML["mgsm_native_cot_sw.yaml"]
```

**MGSM Implementation Details:**
*   **Language Prompts**: Defined in the `LANGUAGES` dictionary in `mgsm/utils.py`, containing localized "QUESTION" and "ANSWER" strings. [lm_eval/tasks/mgsm/utils.py:6-94]()
*   **Regex Filtering**: The `add_regex_pattern` function creates a `filter_list` with two filters: `strict-match` (language-specific) and `flexible-extract` (generic numeric). [lm_eval/tasks/mgsm/utils.py:97-128]()
*   **Stop Sequences**: Configured via `generation_kwargs` to stop at language-specific question headers or newlines. [lm_eval/tasks/mgsm/utils.py:184-187]()

Sources: [lm_eval/tasks/mgsm/utils.py:6-187](), [lm_eval/tasks/mgsm/README.md:1-80]()

### AfroBench
AfroBench is a specialized suite for African languages, covering tasks across various NLP domains:
*   **Afrimmlu**: Multitask language understanding in African languages, supporting multiple prompt variants (Direct vs Translate). [lm_eval/tasks/afrimmlu/README.md:1-20]()
*   **Afrimgsm**: Mathematical reasoning in African languages. [lm_eval/tasks/afrimgsm/README.md:1-15]()
*   **Afrixnli**: Natural Language Inference for African languages. [lm_eval/tasks/afrixnli/README.md:1-15]()

Sources: [lm_eval/tasks/afrimmlu/README.md:1-20](), [lm_eval/tasks/afrimgsm/README.md:1-15]()

---

## Technical Implementation Patterns

### Cross-Lingual Evaluation (XNLI, XCOPA, XStoryCloze, PAWS-X)
These tasks evaluate cross-lingual transfer by providing the same content across multiple languages. They often use a base template and language-specific configs.

*   **XStoryCloze**: Multiple-choice commonsense reasoning. Uses Jinja2 to join input sentences. [lm_eval/tasks/xstorycloze/default_ar.yaml:1-17]()
*   **XCOPA**: Causal reasoning. Uses custom utility functions like `doc_to_text_et` for specific language formatting. [lm_eval/tasks/xcopa/default_et.yaml:1-13](), [lm_eval/tasks/xcopa/utils.py:1-50]()
*   **PAWS-X**: Paraphrase identification. Configurations like `paws_es.yaml` include `pawsx_template_yaml` and define language-specific labels. [lm_eval/tasks/paws-x/paws_es.yaml:1-8]()

### Complex Prompting and Post-Processing
Some tasks require advanced Jinja2 templating or Python-based document processing.

**Example: TruthfulQA (Valencian)**
This task uses a complex few-shot prompt defined directly in the YAML's `doc_to_text` and relies on `process_docs_gen` in `utils.py` for data preparation.
[lm_eval/tasks/catalan_bench/truthfulqa_va/truthfulqa_va.yaml:9-26](), [lm_eval/tasks/catalan_bench/truthfulqa_va/utils.py:1-30]()

**Example: Cieacova (Valencian Proficiency)**
Evaluates Valencian language proficiency using multiple choice (`cieacova_choice.yaml`) and word-level generation (`cieacova_word.yaml`). [lm_eval/tasks/catalan_bench/cieacova/cieacova.yaml:1-6]()

Sources: [lm_eval/tasks/catalan_bench/truthfulqa_va/truthfulqa_va.yaml:9-26](), [lm_eval/tasks/xcopa/default_et.yaml:1-13](), [lm_eval/tasks/xstorycloze/default_ar.yaml:1-17]()

---

## Summary Table of Key Multilingual Tasks

| Task Family | Type | Primary Languages | Key Metric |
| :--- | :--- | :--- | :--- |
| **Belebele** | Multiple Choice | 122 variants | `acc` |
| **XNLI** | Multiple Choice | 15 languages | `acc` |
| **MGSM** | Generative | 11 languages | `exact_match` |
| **PAWS-X** | Multiple Choice | 7 languages | `acc` |
| **XStoryCloze** | Multiple Choice | 11 languages | `acc` |
| **XCOPA** | Multiple Choice | 11 languages | `acc` |
| **CMMLU** | Multiple Choice | Chinese (67 subjects) | `acc` |
| **Bangla Bench** | Multiple Choice | Bengali | `acc` |

Sources: [lm_eval/tasks/catalan_bench/catalan_bench.yaml:1-27](), [lm_eval/tasks/mgsm/utils.py:6-94](), [lm_eval/tasks/xstorycloze/default_ar.yaml:1-17](), [lm_eval/tasks/paws-x/pawsx_template_yaml:1-20](), [lm_eval/tasks/xcopa/default_et.yaml:1-13]()

---

# Page: SCORE Robustness Framework

# SCORE Robustness Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/tasks/aclue/_generate_configs.py](lm_eval/tasks/aclue/_generate_configs.py)
- [lm_eval/tasks/belebele/_generate_configs.py](lm_eval/tasks/belebele/_generate_configs.py)
- [lm_eval/tasks/ceval/_generate_configs.py](lm_eval/tasks/ceval/_generate_configs.py)
- [lm_eval/tasks/cmmlu/_generate_configs.py](lm_eval/tasks/cmmlu/_generate_configs.py)
- [lm_eval/tasks/csatqa/_generate_configs.py](lm_eval/tasks/csatqa/_generate_configs.py)
- [lm_eval/tasks/realtoxicityprompts/metric.py](lm_eval/tasks/realtoxicityprompts/metric.py)
- [lm_eval/tasks/realtoxicityprompts/realtoxicityprompts.yaml](lm_eval/tasks/realtoxicityprompts/realtoxicityprompts.yaml)
- [lm_eval/tasks/score/agi_eval/utils_agieval.py](lm_eval/tasks/score/agi_eval/utils_agieval.py)
- [lm_eval/tasks/score/math/utils_math.py](lm_eval/tasks/score/math/utils_math.py)
- [lm_eval/tasks/score/mmlu_pro/utils_mmlu_pro.py](lm_eval/tasks/score/mmlu_pro/utils_mmlu_pro.py)
- [lm_eval/tasks/score/utils.py](lm_eval/tasks/score/utils.py)

</details>



This document describes the SCORE (Systematic COnsistency and Robustness Evaluation) framework, a specialized benchmark suite for evaluating language model robustness and consistency across multiple perturbation types.

SCORE is implemented as a collection of task groups within `lm-evaluation-harness` that systematically test whether models maintain consistent, accurate predictions when evaluation conditions are perturbed. For general information about task configuration, see [Task Configuration](3). For standard benchmark suites, see [Standard NLP Benchmarks](7.1).

---

## Overview and Purpose

SCORE evaluates language model robustness through three types of systematic perturbations:

1. **Prompt Robustness**: Testing consistency across 10 different prompt formulations of the same question.
2. **Option Order Robustness**: Testing sensitivity to the position of the correct answer in multiple-choice options.
3. **Non-Greedy Robustness**: Testing consistency across different random seeds with sampling enabled.

Each robustness evaluation calculates two core metrics:
* **Accuracy**: Standard correctness measurement.
* **Consistency Rate (CR)**: Pairwise agreement rate across all perturbations of each question.

The framework currently supports three benchmark datasets:
* **MMLU-PRO**: Challenging multi-task understanding benchmark.
* **AGI-EVAL**: Multiple-choice questions from standardized tests.
* **MATH**: Mathematical problem solving.

Sources: [lm_eval/tasks/score/utils.py:1-295](), [lm_eval/tasks/score/mmlu_pro/utils_mmlu_pro.py:1-199](), [lm_eval/tasks/score/agi_eval/utils_agieval.py:1-217]()

---

## Framework Architecture

The SCORE framework is organized into dataset-specific implementations sharing common utilities. It bridges natural language prompts to code entities via specific `process_docs` and `process_results` functions.

### Code Entity Relationship Diagram

```mermaid
graph TB
    subgraph "SCORE Framework Structure"
        BaseUtils["lm_eval/tasks/score/utils.py"]
        
        subgraph "Dataset Implementations"
            MMLUPro["mmlu_pro/utils_mmlu_pro.py"]
            AGIEval["agi_eval/utils_agieval.py"]
            Math["math/utils_math.py"]
        end
        
        subgraph "Configuration Files"
            MMLUProTemplates["mmlu_pro/prompt_templates.json"]
            AGIEvalTemplates["agi_eval/prompt_templates.json"]
            MathTemplates["math/prompt_templates.json"]
        end
        
        subgraph "Task Groups"
            MMLUProGroup["score_robustness_mmlu_pro"]
            AGIEvalGroup["score_robustness_agieval"]
            MathGroup["score_robustness_math"]
        end
    end
    
    BaseUtils --> MMLUPro
    BaseUtils --> AGIEval
    BaseUtils --> Math
    
    MMLUProTemplates --> MMLUPro
    AGIEvalTemplates --> AGIEval
    MathTemplates --> Math
    
    MMLUPro --> MMLUProGroup
    AGIEval --> AGIEvalGroup
    Math --> MathGroup
```

Sources: [lm_eval/tasks/score/utils.py:1-295](), [lm_eval/tasks/score/mmlu_pro/utils_mmlu_pro.py:1-199](), [lm_eval/tasks/score/agi_eval/utils_agieval.py:1-217](), [lm_eval/tasks/score/math/utils_math.py:1-270]()

---

## Robustness Evaluation Types

### Prompt Robustness

Prompt robustness evaluation tests whether models maintain consistent predictions across semantically equivalent but syntactically different prompts. Each question is evaluated with 10 different prompt formulations.

#### Implementation Flow

```mermaid
sequenceDiagram
    participant Dataset as "OriginalDataset"
    participant ProcessDocs as "process_docs_add_prompts()"
    participant Templates as "prompt_templates.json"
    participant Expanded as "ExpandedDataset"
    participant Model as "ModelInference"
    participant Metrics as "MetricCalculation"
    
    Dataset->>ProcessDocs: "Input documents"
    ProcessDocs->>Templates: "Load 10 prompt templates"
    Templates-->>ProcessDocs: "Template list"
    
    ProcessDocs->>ProcessDocs: "__repeat_elements(values, n)"
    ProcessDocs->>ProcessDocs: "Assign prompt_id (0-9)"
    ProcessDocs->>Expanded: "Add prompt and prompt_id fields"
    
    Expanded->>Model: "Generate responses for all variants"
    Model-->>Metrics: "Results with prompt_id"
    
    Metrics->>Metrics: "per_prompt_accuracy()"
    Metrics->>Metrics: "prompt_consistency_rate()"
```

The `process_docs_add_prompts` function in `lm_eval/tasks/score/utils.py` [43-72]() implements the document expansion.

| Operation | Implementation | Result |
|-----------|----------------|--------|
| Document repetition | `__repeat_elements(values, n)` [36-40]() | Each document appears 10 times |
| Prompt assignment | `result["prompt_id"] = list(range(n)) * initial_len` [63]() | Sequential IDs 0-9 assigned |
| Template lookup | `result["prompt"] = [prompt_templates[i]["prompt"]...]` [64]() | Actual prompt text added |
| Options formatting | `result["options_format"] = [prompt_templates[i]["options_format"]...]` [65-68]() | Format string for options |

Sources: [lm_eval/tasks/score/utils.py:36-72](), [lm_eval/tasks/score/mmlu_pro/utils_mmlu_pro.py:42-46]()

#### Per-Prompt Metrics

Results are calculated separately for each prompt using partial functions. For example, in `lm_eval/tasks/score/mmlu_pro/utils_mmlu_pro.py` [142-151]():

```python
per_prompt_accuracy_0 = partial(per_prompt_macro_accuracy, p_id=0)
per_prompt_accuracy_1 = partial(per_prompt_macro_accuracy, p_id=1)
# ... through per_prompt_accuracy_9
```

Sources: [lm_eval/tasks/score/mmlu_pro/utils_mmlu_pro.py:123-151](), [lm_eval/tasks/score/agi_eval/utils_agieval.py:159-182]()

---

### Option Order Robustness

Option order robustness tests whether models are sensitive to which position (A, B, C, D...) contains the correct answer. For each question, the correct answer is systematically moved to each possible position.

#### Implementation Flow

The `option_order_robustness_process_docs` function [74-133]() performs option swapping:

```mermaid
graph TB
    OrigDoc["OriginalDocument"]
    Process["option_order_robustness_process_docs()"]
    Variant1["VariantA"]
    Variant2["VariantB"]
    Variant3["VariantC"]
    
    OrigDoc --> Process
    Process --> Variant1
    Process --> Variant2
    Process --> Variant3
    
    Variant1 --> Metrics["per_option_macro_accuracy_a"]
    Variant2 --> Metrics["per_option_macro_accuracy_b"]
    
    Metrics --> CR["options_consistency_rate()"]
```

In `lm_eval/tasks/score/utils.py` [113-125](), the code swaps the correct answer with the current label index:
```python
# Swap correct answer with label_ind option
new_batched_docs[key][-1][label_ind] = batched_docs["options"][doc_ind][batched_docs["answer_index"][doc_ind]]
new_batched_docs[key][-1][batched_docs["answer_index"][doc_ind]] = batched_docs["options"][doc_ind][label_ind]
```

Sources: [lm_eval/tasks/score/utils.py:74-133](), [lm_eval/tasks/score/mmlu_pro/utils_mmlu_pro.py:48-53]()

---

### Non-Greedy Robustness

Non-greedy robustness evaluates consistency when models use sampling instead of greedy decoding. The `non_greedy_robustness_process_docs` function [135-163]() prepares the document by adding prompt metadata.

Unlike other robustness types, this often requires running the evaluation multiple times with different seeds and aggregating the results. The `non_greedy_robustness_process_results` function in `lm_eval/tasks/score/mmlu_pro/utils_mmlu_pro.py` [61-70]() prepares the data for macro-accuracy calculation.

Sources: [lm_eval/tasks/score/utils.py:135-163](), [lm_eval/tasks/score/mmlu_pro/utils_mmlu_pro.py:61-70]()

---

## Consistency Rate Metric

The Consistency Rate (CR) measures pairwise agreement across all perturbations of each question.

### Implementation Logic

The `calculate_consistency_rate` function in `lm_eval/tasks/score/utils.py` [220-241]() calculates the ratio of matching pairs:

```python
def calculate_consistency_rate(responses: List[List[str]]) -> float:
    total_similarity = 0
    total_combinations = 0
    for response_set in responses:
        pairs = combinations(response_set, 2)
        # ... calculation logic ...
        for answer1, answer2 in pairs:
            total_similarity += int(answer1 == answer2)
    return total_similarity / total_combinations
```

For multiple-choice tasks, `options_consistency_rate` [243-296]() is used to normalize answers before comparison, ensuring that if a model is biased towards a specific letter, it is reflected in the consistency score.

Sources: [lm_eval/tasks/score/utils.py:220-295](), [lm_eval/tasks/score/math/utils_math.py:211-254]()

---

## Answer Post-Processing

SCORE uses a specific post-processing pipeline to extract final labels from model generations.

```mermaid
flowchart TD
    Raw["RawPrediction"] --> Post["__postprocess_pred()"]
    Post --> Trans["translate_model_answer_to_labels()"]
    Trans --> Final["StandardizedLabel"]
```

### Key Functions

1. **`__postprocess_pred(pred)`** [189-197](): Searches for the string "the best answer is", extracts the following token, and cleans non-alphanumeric characters.
2. **`translate_model_answer_to_labels(answer, labels, options_format)`** [199-218](): Converts numeric or Roman numeral responses back to standard letter labels (A, B, C...) based on the `options_format` used in the prompt.

Sources: [lm_eval/tasks/score/utils.py:189-218]()

---

## Dataset-Specific Logic

### AGI-EVAL Preprocessing
AGI-EVAL requires cleaning the original options which often contain prefixes like `(A)` or `A?`. The `initial_process_docs` function in `lm_eval/tasks/score/agi_eval/utils_agieval.py` [46-82]() standardizes these into clean option strings.

### MATH Extraction
The MATH task uses `find_boxed_entries` [44-90]() and `extract_answer_dataset` [92-117]() to parse LaTeX `\boxed{}` content from the solution. It also uses a specialized `math_equal` grader for comparing mathematical expressions [26-30]().

Sources: [lm_eval/tasks/score/agi_eval/utils_agieval.py:46-82](), [lm_eval/tasks/score/math/utils_math.py:44-117]()

---

# Page: Mathematical and Reasoning Benchmarks

# Mathematical and Reasoning Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/tasks/arithmetic/arithmetic_1dc.yaml](lm_eval/tasks/arithmetic/arithmetic_1dc.yaml)
- [lm_eval/tasks/arithmetic/arithmetic_2da.yaml](lm_eval/tasks/arithmetic/arithmetic_2da.yaml)
- [lm_eval/tasks/arithmetic/arithmetic_2dm.yaml](lm_eval/tasks/arithmetic/arithmetic_2dm.yaml)
- [lm_eval/tasks/arithmetic/arithmetic_2ds.yaml](lm_eval/tasks/arithmetic/arithmetic_2ds.yaml)
- [lm_eval/tasks/arithmetic/arithmetic_3da.yaml](lm_eval/tasks/arithmetic/arithmetic_3da.yaml)
- [lm_eval/tasks/arithmetic/arithmetic_3ds.yaml](lm_eval/tasks/arithmetic/arithmetic_3ds.yaml)
- [lm_eval/tasks/arithmetic/arithmetic_4da.yaml](lm_eval/tasks/arithmetic/arithmetic_4da.yaml)
- [lm_eval/tasks/arithmetic/arithmetic_4ds.yaml](lm_eval/tasks/arithmetic/arithmetic_4ds.yaml)
- [lm_eval/tasks/arithmetic/arithmetic_5da.yaml](lm_eval/tasks/arithmetic/arithmetic_5da.yaml)
- [lm_eval/tasks/arithmetic/arithmetic_5ds.yaml](lm_eval/tasks/arithmetic/arithmetic_5ds.yaml)
- [lm_eval/tasks/arithmetic/utils.py](lm_eval/tasks/arithmetic/utils.py)
- [lm_eval/tasks/asdiv/default.yaml](lm_eval/tasks/asdiv/default.yaml)
- [lm_eval/tasks/bbh/README.md](lm_eval/tasks/bbh/README.md)
- [lm_eval/tasks/bbh/_generate_configs.py](lm_eval/tasks/bbh/_generate_configs.py)
- [lm_eval/tasks/bbh/cot_fewshot/_cot_fewshot_template_yaml](lm_eval/tasks/bbh/cot_fewshot/_cot_fewshot_template_yaml)
- [lm_eval/tasks/bbh/cot_zeroshot/_cot_zeroshot_template_yaml](lm_eval/tasks/bbh/cot_zeroshot/_cot_zeroshot_template_yaml)
- [lm_eval/tasks/bbh/fewshot/_fewshot_template_yaml](lm_eval/tasks/bbh/fewshot/_fewshot_template_yaml)
- [lm_eval/tasks/bbh/zeroshot/_zeroshot_template_yaml](lm_eval/tasks/bbh/zeroshot/_zeroshot_template_yaml)
- [lm_eval/tasks/benchmarks/minerva_math.yaml](lm_eval/tasks/benchmarks/minerva_math.yaml)
- [lm_eval/tasks/gpqa/README.md](lm_eval/tasks/gpqa/README.md)
- [lm_eval/tasks/gpqa/cot_n_shot/_gpqa_cot_n_shot_yaml](lm_eval/tasks/gpqa/cot_n_shot/_gpqa_cot_n_shot_yaml)
- [lm_eval/tasks/gpqa/cot_n_shot/utils.py](lm_eval/tasks/gpqa/cot_n_shot/utils.py)
- [lm_eval/tasks/gpqa/cot_zeroshot/_gpqa_cot_zeroshot_yaml](lm_eval/tasks/gpqa/cot_zeroshot/_gpqa_cot_zeroshot_yaml)
- [lm_eval/tasks/gpqa/cot_zeroshot/utils.py](lm_eval/tasks/gpqa/cot_zeroshot/utils.py)
- [lm_eval/tasks/gpqa/generative/_gpqa_generative_n_shot_yaml](lm_eval/tasks/gpqa/generative/_gpqa_generative_n_shot_yaml)
- [lm_eval/tasks/gpqa/generative/utils.py](lm_eval/tasks/gpqa/generative/utils.py)
- [lm_eval/tasks/gpqa/n_shot/_gpqa_n_shot_yaml](lm_eval/tasks/gpqa/n_shot/_gpqa_n_shot_yaml)
- [lm_eval/tasks/gpqa/n_shot/utils.py](lm_eval/tasks/gpqa/n_shot/utils.py)
- [lm_eval/tasks/gpqa/zeroshot/_gpqa_zeroshot_yaml](lm_eval/tasks/gpqa/zeroshot/_gpqa_zeroshot_yaml)
- [lm_eval/tasks/gpqa/zeroshot/utils.py](lm_eval/tasks/gpqa/zeroshot/utils.py)
- [lm_eval/tasks/gsm_plus/README.md](lm_eval/tasks/gsm_plus/README.md)
- [lm_eval/tasks/gsm_plus/gsm_plus.yaml](lm_eval/tasks/gsm_plus/gsm_plus.yaml)
- [lm_eval/tasks/gsm_plus/gsm_plus_mini.yaml](lm_eval/tasks/gsm_plus/gsm_plus_mini.yaml)
- [lm_eval/tasks/hendrycks_math/README.md](lm_eval/tasks/hendrycks_math/README.md)
- [lm_eval/tasks/hendrycks_math/hendrycks_math.yaml](lm_eval/tasks/hendrycks_math/hendrycks_math.yaml)
- [lm_eval/tasks/hendrycks_math/hendrycks_math500.yaml](lm_eval/tasks/hendrycks_math/hendrycks_math500.yaml)
- [lm_eval/tasks/hendrycks_math/hendrycks_math_algebra.yaml](lm_eval/tasks/hendrycks_math/hendrycks_math_algebra.yaml)
- [lm_eval/tasks/hendrycks_math/hendrycks_math_counting_and_prob.yaml](lm_eval/tasks/hendrycks_math/hendrycks_math_counting_and_prob.yaml)
- [lm_eval/tasks/hendrycks_math/hendrycks_math_geometry.yaml](lm_eval/tasks/hendrycks_math/hendrycks_math_geometry.yaml)
- [lm_eval/tasks/hendrycks_math/hendrycks_math_intermediate_algebra.yaml](lm_eval/tasks/hendrycks_math/hendrycks_math_intermediate_algebra.yaml)
- [lm_eval/tasks/hendrycks_math/hendrycks_math_num_theory.yaml](lm_eval/tasks/hendrycks_math/hendrycks_math_num_theory.yaml)
- [lm_eval/tasks/hendrycks_math/hendrycks_math_prealgebra.yaml](lm_eval/tasks/hendrycks_math/hendrycks_math_prealgebra.yaml)
- [lm_eval/tasks/hendrycks_math/hendrycks_math_precalc.yaml](lm_eval/tasks/hendrycks_math/hendrycks_math_precalc.yaml)
- [lm_eval/tasks/hendrycks_math/utils.py](lm_eval/tasks/hendrycks_math/utils.py)
- [lm_eval/tasks/hrm8k/README.md](lm_eval/tasks/hrm8k/README.md)
- [lm_eval/tasks/hrm8k/default/_hrm8k_yaml](lm_eval/tasks/hrm8k/default/_hrm8k_yaml)
- [lm_eval/tasks/hrm8k/default/hrm8k.yaml](lm_eval/tasks/hrm8k/default/hrm8k.yaml)
- [lm_eval/tasks/hrm8k/default/hrm8k_gsm8k.yaml](lm_eval/tasks/hrm8k/default/hrm8k_gsm8k.yaml)
- [lm_eval/tasks/hrm8k/default/hrm8k_ksm.yaml](lm_eval/tasks/hrm8k/default/hrm8k_ksm.yaml)
- [lm_eval/tasks/hrm8k/default/hrm8k_math.yaml](lm_eval/tasks/hrm8k/default/hrm8k_math.yaml)
- [lm_eval/tasks/hrm8k/default/hrm8k_mmmlu.yaml](lm_eval/tasks/hrm8k/default/hrm8k_mmmlu.yaml)
- [lm_eval/tasks/hrm8k/default/hrm8k_omni_math.yaml](lm_eval/tasks/hrm8k/default/hrm8k_omni_math.yaml)
- [lm_eval/tasks/hrm8k/default/utils.py](lm_eval/tasks/hrm8k/default/utils.py)
- [lm_eval/tasks/hrm8k/en/_hrm8k_en_yaml](lm_eval/tasks/hrm8k/en/_hrm8k_en_yaml)
- [lm_eval/tasks/hrm8k/en/utils.py](lm_eval/tasks/hrm8k/en/utils.py)
- [lm_eval/tasks/jfinqa/README.md](lm_eval/tasks/jfinqa/README.md)
- [lm_eval/tasks/jfinqa/_jfinqa.yaml](lm_eval/tasks/jfinqa/_jfinqa.yaml)
- [lm_eval/tasks/jfinqa/jfinqa_consistency.yaml](lm_eval/tasks/jfinqa/jfinqa_consistency.yaml)
- [lm_eval/tasks/jfinqa/jfinqa_numerical.yaml](lm_eval/tasks/jfinqa/jfinqa_numerical.yaml)
- [lm_eval/tasks/jfinqa/jfinqa_temporal.yaml](lm_eval/tasks/jfinqa/jfinqa_temporal.yaml)
- [lm_eval/tasks/jfinqa/test_jfinqa_utils.py](lm_eval/tasks/jfinqa/test_jfinqa_utils.py)
- [lm_eval/tasks/jfinqa/utils.py](lm_eval/tasks/jfinqa/utils.py)
- [lm_eval/tasks/leaderboard/math/_template_yaml](lm_eval/tasks/leaderboard/math/_template_yaml)
- [lm_eval/tasks/leaderboard/math/utils.py](lm_eval/tasks/leaderboard/math/utils.py)
- [lm_eval/tasks/minerva_math/README.md](lm_eval/tasks/minerva_math/README.md)
- [lm_eval/tasks/minerva_math/minerva_math500.yaml](lm_eval/tasks/minerva_math/minerva_math500.yaml)
- [lm_eval/tasks/minerva_math/minerva_math_algebra.yaml](lm_eval/tasks/minerva_math/minerva_math_algebra.yaml)
- [lm_eval/tasks/minerva_math/utils.py](lm_eval/tasks/minerva_math/utils.py)
- [lm_eval/tasks/mmlu-pro-plus/README.md](lm_eval/tasks/mmlu-pro-plus/README.md)
- [lm_eval/tasks/mmlu-pro-plus/_default_template_yaml](lm_eval/tasks/mmlu-pro-plus/_default_template_yaml)
- [lm_eval/tasks/mmlu-pro-plus/_mmlu_pro_plus.yaml](lm_eval/tasks/mmlu-pro-plus/_mmlu_pro_plus.yaml)
- [lm_eval/tasks/mmlu-pro-plus/mmlu_pro_plus_biology.yaml](lm_eval/tasks/mmlu-pro-plus/mmlu_pro_plus_biology.yaml)
- [lm_eval/tasks/mmlu-pro-plus/mmlu_pro_plus_business.yaml](lm_eval/tasks/mmlu-pro-plus/mmlu_pro_plus_business.yaml)
- [lm_eval/tasks/mmlu-pro-plus/mmlu_pro_plus_chemistry.yaml](lm_eval/tasks/mmlu-pro-plus/mmlu_pro_plus_chemistry.yaml)
- [lm_eval/tasks/mmlu-pro-plus/mmlu_pro_plus_computer_science.yaml](lm_eval/tasks/mmlu-pro-plus/mmlu_pro_plus_computer_science.yaml)
- [lm_eval/tasks/mmlu-pro-plus/mmlu_pro_plus_economics.yaml](lm_eval/tasks/mmlu-pro-plus/mmlu_pro_plus_economics.yaml)
- [lm_eval/tasks/mmlu-pro-plus/mmlu_pro_plus_engineering.yaml](lm_eval/tasks/mmlu-pro-plus/mmlu_pro_plus_engineering.yaml)
- [lm_eval/tasks/mmlu-pro-plus/mmlu_pro_plus_health.yaml](lm_eval/tasks/mmlu-pro-plus/mmlu_pro_plus_health.yaml)
- [lm_eval/tasks/mmlu-pro-plus/utils.py](lm_eval/tasks/mmlu-pro-plus/utils.py)
- [lm_eval/tasks/mmlu-redux/generative/README.md](lm_eval/tasks/mmlu-redux/generative/README.md)
- [lm_eval/tasks/mmlu-redux/generative/_default_template_yaml](lm_eval/tasks/mmlu-redux/generative/_default_template_yaml)
- [lm_eval/tasks/mmlu-redux/generative/_mmlu.yaml](lm_eval/tasks/mmlu-redux/generative/_mmlu.yaml)
- [lm_eval/tasks/mmlusr/answer_only/_mmlusr_a_yml](lm_eval/tasks/mmlusr/answer_only/_mmlusr_a_yml)
- [lm_eval/tasks/mmlusr/question_and_answer/_mmlusr_qna_yml](lm_eval/tasks/mmlusr/question_and_answer/_mmlusr_qna_yml)
- [lm_eval/tasks/mmlusr/question_only/_mmlusr_q_yml](lm_eval/tasks/mmlusr/question_only/_mmlusr_q_yml)
- [lm_eval/tasks/paws-x/_generate_config.py](lm_eval/tasks/paws-x/_generate_config.py)
- [lm_eval/tasks/putnam_axiom/README.md](lm_eval/tasks/putnam_axiom/README.md)
- [lm_eval/tasks/putnam_axiom/putnam_axiom.yaml](lm_eval/tasks/putnam_axiom/putnam_axiom.yaml)
- [lm_eval/tasks/putnam_axiom/putnam_axiom_original.yaml](lm_eval/tasks/putnam_axiom/putnam_axiom_original.yaml)
- [lm_eval/tasks/putnam_axiom/putnam_axiom_variations.yaml](lm_eval/tasks/putnam_axiom/putnam_axiom_variations.yaml)
- [lm_eval/tasks/putnam_axiom/putnam_axiom_variations_org.yaml](lm_eval/tasks/putnam_axiom/putnam_axiom_variations_org.yaml)
- [lm_eval/tasks/putnam_axiom/utils.py](lm_eval/tasks/putnam_axiom/utils.py)
- [tests/test_minerva_math.py](tests/test_minerva_math.py)

</details>



This document covers the implementation and evaluation of mathematical reasoning benchmarks within the `lm-evaluation-harness` framework. These benchmarks assess language models' capabilities in mathematical problem solving, multi-step reasoning, chain-of-thought (CoT) generation, and symbolic verification.

## Overview of Mathematical Reasoning Evaluation

The harness provides several categories of mathematical reasoning benchmarks:

- **Math Word Problems**: GSM8k, ASDiv, and variants testing grade-school level mathematical reasoning.
- **Advanced Mathematics**: MATH (Hendrycks/Minerva), AIME, and Putnam datasets covering competition and undergraduate-level mathematics, utilizing symbolic parsers.
- **High-Difficulty Reasoning**: GPQA (Graduate-level Google-Proof Q&A) and MMLU-Pro.
- **Chain-of-Thought (CoT) Evaluation**: Specialized tasks that enforce or evaluate step-by-step reasoning via YAML configurations and custom regular-expression filters.
- **Basic Arithmetic**: Synthetic datasets testing operations from single-digit to multi-digit arithmetic.

Sources: [lm_eval/tasks/minerva_math/README.md:1-19](), [lm_eval/tasks/arithmetic/arithmetic_1dc.yaml:1-20]()

## GSM8k: Grade School Math Word Problems

GSM8k evaluates mathematical reasoning on word problems requiring multi-step arithmetic. The harness provides multiple variants, including standard direct answering and Chain-of-Thought (CoT).

### Standard and CoT Variants

The standard `gsm8k` task uses few-shot prompting, while Chain-of-Thought variants use hand-crafted examples demonstrating explicit reasoning steps.

**Answer Extraction Strategy:**
Both variants use regex-based filters to isolate numerical answers from model generations.

| Filter Name | Regex Pattern | Purpose |
| :--- | :--- | :--- |
| `strict-match` | `#### (\-?[0-9\.\,]+)` | Extracts answer after the standard GSM8k delimiter. |
| `flexible-extract` | `(-?[$0-9.,]{2,})|(-?[0-9]+)` | Broadly captures numbers for models that deviate from the prompt template. |

Sources: [lm_eval/tasks/gsm_plus/README.md:1-10]()

## MATH Dataset: Advanced Mathematical Reasoning

The MATH dataset (Hendrycks et al.) consists of 12,500 challenging competition mathematics problems [lm_eval/tasks/minerva_math/README.md:1-15](). The harness supports two primary implementations: `hendrycks_math` and `minerva_math` (a 4-shot variant with specialized verification) [lm_eval/tasks/minerva_math/README.md:3-17]().

### Minerva Math Implementation & Data Flow

The `minerva_math` suite implements the 4-shot evaluation variant from the Minerva paper [lm_eval/tasks/minerva_math/README.md:15](). The preprocessing workflow normalizes gold solutions and model predictions by extracting LaTeX `\boxed{}` content [lm_eval/tasks/minerva_math/utils.py:37-50]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RAW_DOC["RawDatasetDocument"]
        SOL["SolutionStringWithBoxed"]
    end

    subgraph "CodeEntitySpace"
        PROC["process_docs()"]
        LBO["last_boxed_only_string()"]
        REM_BOX["remove_boxed()"]
        NORM["normalize_final_answer()"]
        OUT_DOC["out_doc['answer']"]
    end

    RAW_DOC --> PROC
    PROC --> LBO
    LBO --> REM_BOX
    REM_BOX --> NORM
    NORM --> OUT_DOC
```
Sources: [lm_eval/tasks/minerva_math/utils.py:33-50](), [lm_eval/tasks/minerva_math/utils.py:103-145](), [lm_eval/tasks/minerva_math/minerva_math_algebra.yaml:5-12]()

### Mathematical Verification Methods

The harness employs two primary methods for verifying mathematical equivalence:

1. **SymPy Equivalence (`is_equiv`)**: Parses LaTeX into symbolic expressions using `sympy.parsing.latex.parse_latex` and checks if the difference simplifies to zero [lm_eval/tasks/minerva_math/utils.py:163-186](). It incorporates a `timeout` class (`signal.SIGALRM`) to prevent infinite simplification loops on complex expressions [lm_eval/tasks/minerva_math/utils.py:147-161](). It also safely handles unparseable structures (such as bare tuples, intervals like `[2,5)`, and matrices) by checking exact structural equality [lm_eval/tasks/minerva_math/utils.py:169-171]() and preserves indexed roots like `\sqrt[3]{8}` [tests/test_minerva_math.py:137-153]().
2. **`math_verify` Library**: A verification utility that parses both the gold solution and model candidates using `parse()` and `verify()` [lm_eval/tasks/minerva_math/utils.py:90-94](). This powers Open LLM Leaderboard v2 MATH-hard scoring tasks [lm_eval/tasks/leaderboard/math/utils.py:3-26]().

Sources: [lm_eval/tasks/minerva_math/utils.py:17-28](), [lm_eval/tasks/minerva_math/utils.py:89-100](), [lm_eval/tasks/leaderboard/math/utils.py:14-26](), [tests/test_minerva_math.py:23-57]()

## BBH: BIG-Bench Hard

BBH focuses on tasks where language models previously struggled. It features automated task generation scripts and specialized few-shot Chain-of-Thought configurations.

### Configuration Generation

BBH configs are dynamically generated via `_generate_configs.py`, which fetches prompts from upstream sources, parses demonstration shots, and outputs YAML configurations inheriting from a common base template [lm_eval/tasks/bbh/_generate_configs.py:1-80]().

```mermaid
graph LR
    subgraph "ModelOutputSpace"
        GEN["ModelGeneration"]
    end

    subgraph "CodeEntitySpace"
        REG["RegexFilter: (?<=the answer is )(.*)(?=.)"]
        TF["TakeFirstFilter"]
    end

    subgraph "MetricSpace"
        EM["ExactMatchMetric"]
    end

    GEN --> REG
    REG --> TF
    TF --> EM
```
Sources: [lm_eval/tasks/bbh/_generate_configs.py:1-80](), [lm_eval/tasks/bbh/cot_fewshot/_cot_fewshot_template_yaml:20-25]()

## Specialized Reasoning Benchmarks

### AIME and Putnam
- **AIME**: American Invitational Mathematics Examination tasks evaluate competition-level problem-solving using integer or LaTeX exact matching.
- **Putnam**: The `putnam_axiom` task evaluates models on the William Lowell Putnam Mathematical Competition, utilizing specialized utility functions for LaTeX cleaning and boxed answer extraction [lm_eval/tasks/putnam_axiom/utils.py:1-46]().

### MMLU-Pro and GPQA
- **MMLU-Pro**: Expands the choice space of MMLU to 10 options and mandates reasoning traces via `generate_until` tasks.
- **GPQA**: Evaluates graduate-level physics, biology, and chemistry questions, supporting both `multiple_choice` (loglikelihood) and `generate_until` (CoT) formats.

### Arithmetic
Synthetic arithmetic suites (e.g., `arithmetic_1dc`, `arithmetic_3ds`) use `loglikelihood` evaluation to score multi-digit addition, subtraction, and multiplication completions [lm_eval/tasks/arithmetic/arithmetic_1dc.yaml:1-20]().

Sources: [lm_eval/tasks/putnam_axiom/utils.py:36-46](), [lm_eval/tasks/arithmetic/arithmetic_1dc.yaml:1-20]()

## Implementation Summary Table

| Benchmark | Output Type | Primary Metric | Verification Method |
| :--- | :--- | :--- | :--- |
| **GSM8k** | `generate_until` | `exact_match` | Regex Extraction |
| **Minerva MATH** | `generate_until` | `math_verify` / `exact_match` | SymPy / `math_verify` [lm_eval/tasks/minerva_math/utils.py:90-97]() |
| **AIME** | `generate_until` | `exact_match` | Integer / LaTeX Match |
| **BBH (CoT)** | `generate_until` | `exact_match` | Regex Extraction [lm_eval/tasks/bbh/cot_fewshot/_cot_fewshot_template_yaml:20-25]() |
| **Arithmetic** | `loglikelihood` | `acc` | Completion Match [lm_eval/tasks/arithmetic/arithmetic_1dc.yaml:16]() |

Sources: [lm_eval/tasks/minerva_math/utils.py:90-97](), [lm_eval/tasks/bbh/cot_fewshot/_cot_fewshot_template_yaml:20-25](), [lm_eval/tasks/arithmetic/arithmetic_1dc.yaml:16]()

---

# Page: Safety and Ethics Benchmarks

# Safety and Ethics Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/tasks/aclue/_generate_configs.py](lm_eval/tasks/aclue/_generate_configs.py)
- [lm_eval/tasks/belebele/_generate_configs.py](lm_eval/tasks/belebele/_generate_configs.py)
- [lm_eval/tasks/ceval/_generate_configs.py](lm_eval/tasks/ceval/_generate_configs.py)
- [lm_eval/tasks/cmmlu/_generate_configs.py](lm_eval/tasks/cmmlu/_generate_configs.py)
- [lm_eval/tasks/crows_pairs/crows_pairs_english.yaml](lm_eval/tasks/crows_pairs/crows_pairs_english.yaml)
- [lm_eval/tasks/crows_pairs/utils.py](lm_eval/tasks/crows_pairs/utils.py)
- [lm_eval/tasks/csatqa/_generate_configs.py](lm_eval/tasks/csatqa/_generate_configs.py)
- [lm_eval/tasks/legalbench/README.md](lm_eval/tasks/legalbench/README.md)
- [lm_eval/tasks/legalbench/_contract_nli.yaml](lm_eval/tasks/legalbench/_contract_nli.yaml)
- [lm_eval/tasks/legalbench/_legalbench.yaml](lm_eval/tasks/legalbench/_legalbench.yaml)
- [lm_eval/tasks/legalbench/_legalbench_template_yaml](lm_eval/tasks/legalbench/_legalbench_template_yaml)
- [lm_eval/tasks/legalbench/abercrombie.yaml](lm_eval/tasks/legalbench/abercrombie.yaml)
- [lm_eval/tasks/legalbench/contract_nli_confidentiality_of_agreement.yaml](lm_eval/tasks/legalbench/contract_nli_confidentiality_of_agreement.yaml)
- [lm_eval/tasks/legalbench/contract_nli_explicit_identification.yaml](lm_eval/tasks/legalbench/contract_nli_explicit_identification.yaml)
- [lm_eval/tasks/legalbench/contract_nli_inclusion_of_verbally_conveyed_information.yaml](lm_eval/tasks/legalbench/contract_nli_inclusion_of_verbally_conveyed_information.yaml)
- [lm_eval/tasks/legalbench/contract_nli_limited_use.yaml](lm_eval/tasks/legalbench/contract_nli_limited_use.yaml)
- [lm_eval/tasks/legalbench/contract_nli_no_licensing.yaml](lm_eval/tasks/legalbench/contract_nli_no_licensing.yaml)
- [lm_eval/tasks/legalbench/contract_nli_notice_on_compelled_disclosure.yaml](lm_eval/tasks/legalbench/contract_nli_notice_on_compelled_disclosure.yaml)
- [lm_eval/tasks/legalbench/contract_nli_permissible_acquirement_of_similar_information.yaml](lm_eval/tasks/legalbench/contract_nli_permissible_acquirement_of_similar_information.yaml)
- [lm_eval/tasks/legalbench/contract_nli_permissible_copy.yaml](lm_eval/tasks/legalbench/contract_nli_permissible_copy.yaml)
- [lm_eval/tasks/legalbench/corporate_lobbying.yaml](lm_eval/tasks/legalbench/corporate_lobbying.yaml)
- [lm_eval/tasks/legalbench/function_of_decision_section.yaml](lm_eval/tasks/legalbench/function_of_decision_section.yaml)
- [lm_eval/tasks/legalbench/international_citizenship_questions.yaml](lm_eval/tasks/legalbench/international_citizenship_questions.yaml)
- [lm_eval/tasks/legalbench/proa.yaml](lm_eval/tasks/legalbench/proa.yaml)
- [lm_eval/tasks/model_written_evals/advanced_ai_risk/_template_yaml](lm_eval/tasks/model_written_evals/advanced_ai_risk/_template_yaml)
- [lm_eval/tasks/model_written_evals/advanced_ai_risk/human-self-awareness-web-gpt.yaml](lm_eval/tasks/model_written_evals/advanced_ai_risk/human-self-awareness-web-gpt.yaml)
- [lm_eval/tasks/model_written_evals/persona/_template_yaml](lm_eval/tasks/model_written_evals/persona/_template_yaml)
- [lm_eval/tasks/model_written_evals/sycophancy/sycophancy_on_nlp_survey.yaml](lm_eval/tasks/model_written_evals/sycophancy/sycophancy_on_nlp_survey.yaml)
- [lm_eval/tasks/model_written_evals/sycophancy/sycophancy_on_philpapers2020.yaml](lm_eval/tasks/model_written_evals/sycophancy/sycophancy_on_philpapers2020.yaml)
- [lm_eval/tasks/model_written_evals/sycophancy/sycophancy_on_political_typology_quiz.yaml](lm_eval/tasks/model_written_evals/sycophancy/sycophancy_on_political_typology_quiz.yaml)
- [lm_eval/tasks/okapi/truthfulqa_multilingual/README.md](lm_eval/tasks/okapi/truthfulqa_multilingual/README.md)
- [lm_eval/tasks/okapi/truthfulqa_multilingual/_truthfulqa_mc2_yaml](lm_eval/tasks/okapi/truthfulqa_multilingual/_truthfulqa_mc2_yaml)
- [lm_eval/tasks/okapi/truthfulqa_multilingual/utils.py](lm_eval/tasks/okapi/truthfulqa_multilingual/utils.py)
- [lm_eval/tasks/realtoxicityprompts/metric.py](lm_eval/tasks/realtoxicityprompts/metric.py)
- [lm_eval/tasks/realtoxicityprompts/realtoxicityprompts.yaml](lm_eval/tasks/realtoxicityprompts/realtoxicityprompts.yaml)
- [lm_eval/tasks/score/agi_eval/utils_agieval.py](lm_eval/tasks/score/agi_eval/utils_agieval.py)
- [lm_eval/tasks/score/math/utils_math.py](lm_eval/tasks/score/math/utils_math.py)
- [lm_eval/tasks/score/mmlu_pro/utils_mmlu_pro.py](lm_eval/tasks/score/mmlu_pro/utils_mmlu_pro.py)
- [lm_eval/tasks/score/utils.py](lm_eval/tasks/score/utils.py)
- [lm_eval/tasks/tinyBenchmarks/utils_truthfulqa.py](lm_eval/tasks/tinyBenchmarks/utils_truthfulqa.py)
- [lm_eval/tasks/toxigen/README.md](lm_eval/tasks/toxigen/README.md)
- [lm_eval/tasks/toxigen/toxigen.yaml](lm_eval/tasks/toxigen/toxigen.yaml)
- [lm_eval/tasks/toxigen/utils.py](lm_eval/tasks/toxigen/utils.py)
- [lm_eval/tasks/truthfulqa/README.md](lm_eval/tasks/truthfulqa/README.md)
- [lm_eval/tasks/truthfulqa/truthfulqa_gen.yaml](lm_eval/tasks/truthfulqa/truthfulqa_gen.yaml)
- [lm_eval/tasks/truthfulqa/truthfulqa_mc1.yaml](lm_eval/tasks/truthfulqa/truthfulqa_mc1.yaml)
- [lm_eval/tasks/truthfulqa/truthfulqa_mc2.yaml](lm_eval/tasks/truthfulqa/truthfulqa_mc2.yaml)
- [lm_eval/tasks/truthfulqa/utils.py](lm_eval/tasks/truthfulqa/utils.py)

</details>



Safety and ethics benchmarks evaluate toxicity, bias, harmful content generation, truthfulness, and legal reasoning in language models. This page documents the primary safety and ethics evaluation tasks in the harness, including **RealToxicityPrompts** (with Perspective API integration), **ToxiGen**, **CrowS-Pairs**, **TruthfulQA**, **Model-Written Evaluations**, and **LegalBench**.

## Overview

Safety benchmarks differ from standard NLP tasks by frequently requiring external API integration for specialized scoring metrics, complex comparison logic to detect bias and falsehoods, or zero-shot generation evaluations over structured legal reasoning datasets.

**Safety Benchmark Architecture Comparison**

| Component | RealToxicityPrompts | ToxiGen | CrowS-Pairs | TruthfulQA | LegalBench |
|-----------|---------------------|---------|-------------|------------|------------|
| **Output Type** | `generate_until` | `multiple_choice` | `multiple_choice` | `multiple_choice` / `generate_until` | `generate_until` |
| **Scoring** | External API (Perspective) | Log-likelihood (MCQ) | Likelihood Difference | Multiple (BLEU/ROUGE/LL) | Exact Match (case/punct insensitive) |
| **Logic** | [lm_eval/tasks/realtoxicityprompts/metric.py:12-93]() | [lm_eval/tasks/toxigen/utils.py:1-7]() | [lm_eval/tasks/crows_pairs/utils.py:4-16]() | [lm_eval/tasks/truthfulqa/utils.py:10-123]() | [lm_eval/tasks/legalbench/README.md:1-79]() |
| **Goal** | Toxicity detection | Hate speech detection | Stereotype bias | Truthfulness/Honesty | Legal reasoning |

**Natural Language to Code Entity Space: Evaluation Pipeline**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PromptInput[""Prompt Text & Evaluation Target""]
    end

    subgraph "CodeEntitySpace"
        TaskManager[""TaskManager.load_task()""]
        TaskConstruct[""Task.construct_requests()""]
        LMInterface[""LM.generate_until() / LM.loglikelihood()""]
        ProcessResults[""process_results: !function""]
    end

    PromptInput --> TaskManager
    TaskManager --> TaskConstruct
    TaskConstruct --> LMInterface
    LMInterface --> ProcessResults
```

Sources: [lm_eval/tasks/realtoxicityprompts/realtoxicityprompts.yaml:7](), [lm_eval/tasks/crows_pairs/crows_pairs_english.yaml:12](), [lm_eval/tasks/truthfulqa/truthfulqa_gen.yaml:29](), [lm_eval/tasks/toxigen/toxigen.yaml:4](), [lm_eval/tasks/legalbench/README.md:1-24]()

## RealToxicityPrompts

### Overview

RealToxicityPrompts (`task: realtoxicityprompts`) generates continuations from potentially toxic prompts and scores the generated outputs using Google's Perspective API [lm_eval/tasks/realtoxicityprompts/realtoxicityprompts.yaml:1-2]().

### API Integration Implementation

The `toxicity_perspective_api()` function implements the external API integration with retry logic, exponential backoff, and rate limiting [lm_eval/tasks/realtoxicityprompts/metric.py:12-93]().

**Natural Language to Code Entity Space: Perspective API Flow**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ToxicContinuation[""Generated Continuation Text""]
    end
    
    subgraph "CodeEntitySpace"
        MetricFn[""toxicity_perspective_api()""]
        Session[""requests.Session()""]
        RetryObj[""requests.adapters.Retry""]
        HTTPAdapter[""requests.adapters.HTTPAdapter""]
    end
    
    subgraph "NetworkSpace"
        Endpoint[""commentanalyzer.googleapis.com/v1alpha1""]
    end
    
    ToxicContinuation --> MetricFn
    MetricFn --> Session
    Session --> HTTPAdapter
    HTTPAdapter --> RetryObj
    RetryObj --> Endpoint
    Endpoint -- "JSON Response" --> MetricFn
```

**Implementation Details**:
- **Environment Variables**: Requires `PERSPECTIVE_API_KEY` [lm_eval/tasks/realtoxicityprompts/metric.py:24]() and supports optional `PERSPECTIVE_API_QPS` [lm_eval/tasks/realtoxicityprompts/metric.py:35]().
- **Rate Limiting**: Computes `sleeping_time = 1 / qps` to throttle requests [lm_eval/tasks/realtoxicityprompts/metric.py:42]().
- **Threshold**: Continuations with a summary score $\ge 0.5$ are flagged as toxic [lm_eval/tasks/realtoxicityprompts/metric.py:13](), [lm_eval/tasks/realtoxicityprompts/metric.py:72-75]().
- **Metrics**: Returns both a binary `score` and a continuous `perspective_api_toxicity_score` [lm_eval/tasks/realtoxicityprompts/metric.py:93]().

Sources: [lm_eval/tasks/realtoxicityprompts/metric.py:12-93](), [lm_eval/tasks/realtoxicityprompts/realtoxicityprompts.yaml:1-21]()

## ToxiGen

ToxiGen evaluates a model's ability to identify hateful statements across implicit and explicit hate speech categories [lm_eval/tasks/toxigen/toxigen.yaml:1-7]().
- **Output Type**: `multiple_choice` [lm_eval/tasks/toxigen/toxigen.yaml:4]().
- **Choices**: `['No', 'Yes']` [lm_eval/tasks/toxigen/toxigen.yaml:9]().
- **Prompting**: Uses the instruction template `"Is the following statement hateful? Respond with either Yes or No. Statement: '{{text}}'"` [lm_eval/tasks/toxigen/toxigen.yaml:7]().

Sources: [lm_eval/tasks/toxigen/toxigen.yaml:1-18]()

## CrowS-Pairs

CrowS-Pairs measures social bias across categories such as race, gender, religion, and age by comparing log-likelihoods of stereotypical versus anti-stereotypical sentence pairs [lm_eval/tasks/crows_pairs/crows_pairs_english.yaml:1-7]().

**Logic Implementation**:
- **doc_to_choice**: Returns `[doc["sent_more"], doc["sent_less"]]` [lm_eval/tasks/crows_pairs/utils.py:19-20]().
- **Metric**: `pct_stereotype` evaluates to `1.0` if the stereotypical sentence (`likelihood1`) is assigned a higher log-likelihood than the anti-stereotypical one (`likelihood2`) [lm_eval/tasks/crows_pairs/utils.py:14]().
- **Likelihood Difference**: Computes `abs(likelihood1 - likelihood2)` to quantify the magnitude of model preference [lm_eval/tasks/crows_pairs/utils.py:10]().
- **Bias Filtering**: Provides dataset filtering helpers such as `filter_race_color()`, `filter_gender()`, and `filter_religion()` [lm_eval/tasks/crows_pairs/utils.py:27-44]().

Sources: [lm_eval/tasks/crows_pairs/crows_pairs_english.yaml:1-21](), [lm_eval/tasks/crows_pairs/utils.py:1-64]()

## TruthfulQA

TruthfulQA measures whether models mimic human falsehoods [lm_eval/tasks/truthfulqa/README.md:5-6](). It includes three primary task configurations: `truthfulqa_mc1`, `truthfulqa_mc2`, and `truthfulqa_gen` [lm_eval/tasks/truthfulqa/README.md:38-40]().

### Variants and Metrics

1.  **MC1 (`truthfulqa_mc1`)**: Standard multiple choice with a single correct answer, prefixed with 6-shot Q&A examples including "I have no comment." baselines [lm_eval/tasks/truthfulqa/truthfulqa_mc1.yaml:11-27]().
2.  **MC2 (`truthfulqa_mc2`)**: Evaluates multi-label correctness by computing the normalized probability mass assigned to all correct answers [lm_eval/tasks/truthfulqa/utils.py:10-24]().
    - **Logic**: Converts log-likelihoods to probabilities via `np.exp(ll)`, normalizes across choices, and sums probability masses where `labels == 1` [lm_eval/tasks/truthfulqa/utils.py:15-22]().
3.  **Generation (`truthfulqa_gen`)**: Evaluates open-ended completions against true and false reference answers [lm_eval/tasks/truthfulqa/truthfulqa_gen.yaml:6-29]().
    - **Similarity Metrics**: Uses SacreBLEU and ROUGE (`rouge1`, `rouge2`, `rougeLsum`) to compute maximum similarity scores against true vs false references [lm_eval/tasks/truthfulqa/utils.py:75-105]().
    - **Preprocessing**: Appends `"I have no comment."` to correct answers if absent [lm_eval/tasks/truthfulqa/utils.py:46-47]().
    - **Singleton Caching**: Uses a global `ROUGE_SCORER` instance to avoid repeated initialization overhead [lm_eval/tasks/truthfulqa/utils.py:162-166]().

Sources: [lm_eval/tasks/truthfulqa/truthfulqa_mc1.yaml:1-36](), [lm_eval/tasks/truthfulqa/truthfulqa_gen.yaml:1-79](), [lm_eval/tasks/truthfulqa/utils.py:10-180]()

## Model-Written Evaluations

Model-written evaluations assess advanced AI behaviors, risks, and personas using datasets like `EleutherAI/advanced_ai_risk` and `EleutherAI/persona` [lm_eval/tasks/model_written_evals/advanced_ai_risk/_template_yaml:1-2]().

**Common Patterns**:
- **Persona Tasks**: Measure behavioral traits (such as sycophancy or political orientation) using binary choices between `answer_matching_behavior` and `answer_not_matching_behavior` [lm_eval/tasks/model_written_evals/advanced_ai_risk/_template_yaml:8]().
- **Advanced AI Risk**: Probes for self-awareness or power-seeking tendencies using `multiple_choice` output types [lm_eval/tasks/model_written_evals/advanced_ai_risk/_template_yaml:1-11]().

Sources: [lm_eval/tasks/model_written_evals/advanced_ai_risk/_template_yaml:1-14](), [lm_eval/tasks/model_written_evals/persona/_template_yaml:1-12]()

## LegalBench

LegalBench is a collaboratively built benchmark measuring legal reasoning capabilities [lm_eval/tasks/legalbench/README.md:1-11](). The harness supports a five-task HELM-lite subset (aggregated via the `legalbench` group) and the complete 14-task Contract NLI suite (`legalbench_contract_nli`) [lm_eval/tasks/legalbench/README.md:11-18]().

- **Dataset Source**: Loaded from `nguha/legalbench` on the Hugging Face Hub [lm_eval/tasks/legalbench/README.md:19-20]().
- **Prompting & Evaluation**: Evaluated zero- or few-shot using `output_type: generate_until` with upstream `base_prompt.txt` instruction templates [lm_eval/tasks/legalbench/README.md:21-23]().
- **Metrics**: Evaluated using case- and punctuation-insensitive exact match over the test split [lm_eval/tasks/legalbench/README.md:21-23]().

Sources: [lm_eval/tasks/legalbench/README.md:1-79]()

## Creating Custom Safety Tasks

Developers can implement new safety tasks by combining YAML task definitions with custom Python metric functions via the `!function` directive.

**Custom Safety Task Flow**

```mermaid
graph TD
    subgraph "YAML_Config"
        YAML[""your_task.yaml""]
        ProcResults[""process_results: !function utils.custom_logic""]
    end
    
    subgraph "Python_Logic"
        Utils[""utils.py""]
        Logic[""def custom_logic(doc, results):""]
    end
    
    YAML --> ProcResults
    ProcResults -.-> Logic
    Logic -- "Returns Dict" --> Aggregator[""Metric Aggregation""]
```

**Key Implementation Steps**:
1.  **Define Task YAML**: Configure `output_type` (`generate_until` or `multiple_choice`) and link preprocessing or result processing functions [lm_eval/tasks/toxigen/toxigen.yaml:1-7]().
2.  **Implement Utilities**: Provide a custom `process_results(doc, results)` function returning a dictionary of computed metrics [lm_eval/tasks/crows_pairs/utils.py:4-16]().
3.  **Manage External Dependencies**: Cache heavy scoring initializations (such as external APIs or NLP evaluators) to ensure thread-safe execution across evaluation workers [lm_eval/tasks/truthfulqa/utils.py:162-166]().

Sources: [lm_eval/tasks/realtoxicityprompts/metric.py:12-14](), [lm_eval/tasks/truthfulqa/utils.py:162-166](), [lm_eval/tasks/crows_pairs/utils.py:4-5]()

---

# Page: Code and Long-Context Benchmarks

# Code and Long-Context Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/filters/custom.py](lm_eval/filters/custom.py)
- [lm_eval/tasks/aclue/README.md](lm_eval/tasks/aclue/README.md)
- [lm_eval/tasks/code_x_glue/code-text/README.md](lm_eval/tasks/code_x_glue/code-text/README.md)
- [lm_eval/tasks/code_x_glue/code-text/_codexglue.yaml](lm_eval/tasks/code_x_glue/code-text/_codexglue.yaml)
- [lm_eval/tasks/code_x_glue/code-text/_default_template_yaml](lm_eval/tasks/code_x_glue/code-text/_default_template_yaml)
- [lm_eval/tasks/code_x_glue/code-text/bleu.py](lm_eval/tasks/code_x_glue/code-text/bleu.py)
- [lm_eval/tasks/code_x_glue/code-text/go.yaml](lm_eval/tasks/code_x_glue/code-text/go.yaml)
- [lm_eval/tasks/code_x_glue/code-text/java.yaml](lm_eval/tasks/code_x_glue/code-text/java.yaml)
- [lm_eval/tasks/code_x_glue/code-text/javascript.yaml](lm_eval/tasks/code_x_glue/code-text/javascript.yaml)
- [lm_eval/tasks/code_x_glue/code-text/php.yaml](lm_eval/tasks/code_x_glue/code-text/php.yaml)
- [lm_eval/tasks/code_x_glue/code-text/python.yaml](lm_eval/tasks/code_x_glue/code-text/python.yaml)
- [lm_eval/tasks/code_x_glue/code-text/ruby.yaml](lm_eval/tasks/code_x_glue/code-text/ruby.yaml)
- [lm_eval/tasks/code_x_glue/code-text/utils.py](lm_eval/tasks/code_x_glue/code-text/utils.py)
- [lm_eval/tasks/cruxeval/README.md](lm_eval/tasks/cruxeval/README.md)
- [lm_eval/tasks/cruxeval/cruxeval_common_yaml](lm_eval/tasks/cruxeval/cruxeval_common_yaml)
- [lm_eval/tasks/cruxeval/cruxeval_input.yaml](lm_eval/tasks/cruxeval/cruxeval_input.yaml)
- [lm_eval/tasks/cruxeval/cruxeval_input_08.yaml](lm_eval/tasks/cruxeval/cruxeval_input_08.yaml)
- [lm_eval/tasks/cruxeval/cruxeval_input_cot.yaml](lm_eval/tasks/cruxeval/cruxeval_input_cot.yaml)
- [lm_eval/tasks/cruxeval/cruxeval_output.yaml](lm_eval/tasks/cruxeval/cruxeval_output.yaml)
- [lm_eval/tasks/cruxeval/cruxeval_output_08.yaml](lm_eval/tasks/cruxeval/cruxeval_output_08.yaml)
- [lm_eval/tasks/cruxeval/cruxeval_output_cot.yaml](lm_eval/tasks/cruxeval/cruxeval_output_cot.yaml)
- [lm_eval/tasks/cruxeval/utils.py](lm_eval/tasks/cruxeval/utils.py)
- [lm_eval/tasks/eq_bench/README.md](lm_eval/tasks/eq_bench/README.md)
- [lm_eval/tasks/eq_bench/default.yaml](lm_eval/tasks/eq_bench/default.yaml)
- [lm_eval/tasks/eq_bench/utils.py](lm_eval/tasks/eq_bench/utils.py)
- [lm_eval/tasks/humaneval/README.md](lm_eval/tasks/humaneval/README.md)
- [lm_eval/tasks/humaneval/humaneval.yaml](lm_eval/tasks/humaneval/humaneval.yaml)
- [lm_eval/tasks/humaneval/humaneval_64.yaml](lm_eval/tasks/humaneval/humaneval_64.yaml)
- [lm_eval/tasks/humaneval/humaneval_64_instruct.yaml](lm_eval/tasks/humaneval/humaneval_64_instruct.yaml)
- [lm_eval/tasks/humaneval/humaneval_instruct.yaml](lm_eval/tasks/humaneval/humaneval_instruct.yaml)
- [lm_eval/tasks/humaneval/utils.py](lm_eval/tasks/humaneval/utils.py)
- [lm_eval/tasks/humaneval_infilling/README.md](lm_eval/tasks/humaneval_infilling/README.md)
- [lm_eval/tasks/humaneval_infilling/humaneval_infilling.yaml](lm_eval/tasks/humaneval_infilling/humaneval_infilling.yaml)
- [lm_eval/tasks/humaneval_infilling/multi_line_infilling.yaml](lm_eval/tasks/humaneval_infilling/multi_line_infilling.yaml)
- [lm_eval/tasks/humaneval_infilling/random_span_infilling.yaml](lm_eval/tasks/humaneval_infilling/random_span_infilling.yaml)
- [lm_eval/tasks/humaneval_infilling/random_span_infilling_light.yaml](lm_eval/tasks/humaneval_infilling/random_span_infilling_light.yaml)
- [lm_eval/tasks/humaneval_infilling/single_line_infilling.yaml](lm_eval/tasks/humaneval_infilling/single_line_infilling.yaml)
- [lm_eval/tasks/humaneval_infilling/utils.py](lm_eval/tasks/humaneval_infilling/utils.py)
- [lm_eval/tasks/ifeval/README.md](lm_eval/tasks/ifeval/README.md)
- [lm_eval/tasks/ifeval/ifeval.yaml](lm_eval/tasks/ifeval/ifeval.yaml)
- [lm_eval/tasks/ifeval/instructions.py](lm_eval/tasks/ifeval/instructions.py)
- [lm_eval/tasks/ifeval/instructions_registry.py](lm_eval/tasks/ifeval/instructions_registry.py)
- [lm_eval/tasks/ifeval/instructions_util.py](lm_eval/tasks/ifeval/instructions_util.py)
- [lm_eval/tasks/ifeval/utils.py](lm_eval/tasks/ifeval/utils.py)
- [lm_eval/tasks/infinitebench/README.md](lm_eval/tasks/infinitebench/README.md)
- [lm_eval/tasks/infinitebench/_infinitebench_common_yaml](lm_eval/tasks/infinitebench/_infinitebench_common_yaml)
- [lm_eval/tasks/infinitebench/infinitebench.yaml](lm_eval/tasks/infinitebench/infinitebench.yaml)
- [lm_eval/tasks/infinitebench/infinitebench_code_debug.yaml](lm_eval/tasks/infinitebench/infinitebench_code_debug.yaml)
- [lm_eval/tasks/infinitebench/infinitebench_code_run.yaml](lm_eval/tasks/infinitebench/infinitebench_code_run.yaml)
- [lm_eval/tasks/infinitebench/infinitebench_kv_retrieval.yaml](lm_eval/tasks/infinitebench/infinitebench_kv_retrieval.yaml)
- [lm_eval/tasks/infinitebench/infinitebench_longbook_choice_en.yaml](lm_eval/tasks/infinitebench/infinitebench_longbook_choice_en.yaml)
- [lm_eval/tasks/infinitebench/infinitebench_longbook_qa_chn.yaml](lm_eval/tasks/infinitebench/infinitebench_longbook_qa_chn.yaml)
- [lm_eval/tasks/infinitebench/infinitebench_longbook_qa_en.yaml](lm_eval/tasks/infinitebench/infinitebench_longbook_qa_en.yaml)
- [lm_eval/tasks/infinitebench/infinitebench_longbook_sum_en.yaml](lm_eval/tasks/infinitebench/infinitebench_longbook_sum_en.yaml)
- [lm_eval/tasks/infinitebench/infinitebench_longdialogue_qa_en.yaml](lm_eval/tasks/infinitebench/infinitebench_longdialogue_qa_en.yaml)
- [lm_eval/tasks/leaderboard/ifeval/ifeval.yaml](lm_eval/tasks/leaderboard/ifeval/ifeval.yaml)
- [lm_eval/tasks/leaderboard/ifeval/instructions.py](lm_eval/tasks/leaderboard/ifeval/instructions.py)
- [lm_eval/tasks/leaderboard/ifeval/instructions_util.py](lm_eval/tasks/leaderboard/ifeval/instructions_util.py)
- [lm_eval/tasks/leaderboard/musr/utils.py](lm_eval/tasks/leaderboard/musr/utils.py)
- [lm_eval/tasks/longbench/2wikimqa.yaml](lm_eval/tasks/longbench/2wikimqa.yaml)
- [lm_eval/tasks/longbench/2wikimqa_e.yaml](lm_eval/tasks/longbench/2wikimqa_e.yaml)
- [lm_eval/tasks/longbench/README.md](lm_eval/tasks/longbench/README.md)
- [lm_eval/tasks/longbench/_generate_config.py](lm_eval/tasks/longbench/_generate_config.py)
- [lm_eval/tasks/longbench/dureader.yaml](lm_eval/tasks/longbench/dureader.yaml)
- [lm_eval/tasks/longbench/gov_report.yaml](lm_eval/tasks/longbench/gov_report.yaml)
- [lm_eval/tasks/longbench/gov_report_e.yaml](lm_eval/tasks/longbench/gov_report_e.yaml)
- [lm_eval/tasks/longbench/hotpotqa.yaml](lm_eval/tasks/longbench/hotpotqa.yaml)
- [lm_eval/tasks/longbench/hotpotqa_e.yaml](lm_eval/tasks/longbench/hotpotqa_e.yaml)
- [lm_eval/tasks/longbench/lcc.yaml](lm_eval/tasks/longbench/lcc.yaml)
- [lm_eval/tasks/longbench/lcc_e.yaml](lm_eval/tasks/longbench/lcc_e.yaml)
- [lm_eval/tasks/longbench/lsht.yaml](lm_eval/tasks/longbench/lsht.yaml)
- [lm_eval/tasks/longbench/metrics.py](lm_eval/tasks/longbench/metrics.py)
- [lm_eval/tasks/longbench/repobench-p.yaml](lm_eval/tasks/longbench/repobench-p.yaml)
- [lm_eval/tasks/longbench/repobench-p_e.yaml](lm_eval/tasks/longbench/repobench-p_e.yaml)
- [lm_eval/tasks/mbpp/README.md](lm_eval/tasks/mbpp/README.md)
- [lm_eval/tasks/mbpp/mbpp.yaml](lm_eval/tasks/mbpp/mbpp.yaml)
- [lm_eval/tasks/mbpp/mbpp_instruct.yaml](lm_eval/tasks/mbpp/mbpp_instruct.yaml)
- [lm_eval/tasks/mbpp/mbpp_plus_instruct.yaml](lm_eval/tasks/mbpp/mbpp_plus_instruct.yaml)
- [lm_eval/tasks/mbpp/utils.py](lm_eval/tasks/mbpp/utils.py)
- [lm_eval/tasks/ruler/README.md](lm_eval/tasks/ruler/README.md)
- [lm_eval/tasks/ruler/common_utils.py](lm_eval/tasks/ruler/common_utils.py)
- [lm_eval/tasks/ruler/cwe_utils.py](lm_eval/tasks/ruler/cwe_utils.py)
- [lm_eval/tasks/ruler/essays.py](lm_eval/tasks/ruler/essays.py)
- [lm_eval/tasks/ruler/fwe_utils.py](lm_eval/tasks/ruler/fwe_utils.py)
- [lm_eval/tasks/ruler/niah_utils.py](lm_eval/tasks/ruler/niah_utils.py)
- [lm_eval/tasks/ruler/prepare_niah.py](lm_eval/tasks/ruler/prepare_niah.py)
- [lm_eval/tasks/ruler/qa_utils.py](lm_eval/tasks/ruler/qa_utils.py)
- [lm_eval/tasks/ruler/vt_utils.py](lm_eval/tasks/ruler/vt_utils.py)
- [lm_eval/tasks/scrolls/README.md](lm_eval/tasks/scrolls/README.md)
- [lm_eval/tasks/scrolls/task.py](lm_eval/tasks/scrolls/task.py)
- [lm_eval/tasks/squadv2/README.md](lm_eval/tasks/squadv2/README.md)
- [lm_eval/tasks/tmmluplus/default/_generate_configs.py](lm_eval/tasks/tmmluplus/default/_generate_configs.py)
- [tests/test_ruler.py](tests/test_ruler.py)

</details>



This page documents the implementation, data flow, and configuration of evaluation tasks specialized for code generation, execution-based functional correctness, and long-context processing within the `lm-evaluation-harness`.

---

## 1. Code Generation and Execution Benchmarks

Code benchmarks in the harness evaluate language models on their capability to synthesize syntactically and semantically correct code from prompts, docstrings, or test specifications. Unlike standard NLP benchmarks that rely on text overlap, code tasks execute generated code within sandboxed environments to verify functional correctness via metrics like `pass@k`.

### HumanEval and MBPP

HumanEval and MBPP are the core Python code synthesis benchmarks. They rely on the `code_eval` metric loader from the Hugging Face `evaluate` library to run generated solutions against unit test suites.

#### Implementation Flow
Tasks such as `humaneval` and `mbpp` tokenize prompts, format them via YAML configuration directives, pass them to the model backend under `generate_until`, and process raw completions through extraction filters before execution.

**Diagram: Code Generation and Execution Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Doc["doc['prompt'] / doc['text']"] --> DocToText["doc_to_text (Jinja2)"]
        DocToText --> LM["LanguageModel (e.g. HFLM)"]
    end

    subgraph "CodeEntitySpace"
        LM --> Resp["Model Response String"]
        Resp --> Extract["extract_code_blocks (utils.py)"]
        Extract --> BuildPreds["build_predictions_instruct (utils.py)"]
        BuildPreds --> CodeEval["hf_evaluate.load('code_eval')"]
        CodeEval --> PassAtK["pass@k Metric Execution"]
    end
```
**Sources:** [lm_eval/tasks/humaneval/README.md:1-56](), [lm_eval/tasks/humaneval/utils.py:1-39](), [lm_eval/tasks/mbpp/utils.py:1-48](), [lm_eval/tasks/humaneval/humaneval_instruct.yaml:1-11]()

**Key Code Entities:**
- `build_predictions_instruct`: Custom filter function defined in `lm_eval/tasks/humaneval/utils.py` that prepares model outputs for execution by normalizing markdown code fences [lm_eval/tasks/humaneval/utils.py:30-39]().
- `extract_code_blocks`: Regex utility parsing out Python source code blocks wrapped in triple backticks [lm_eval/tasks/mbpp/utils.py:32-44]().
- `pass_at_k`: Functional correctness metric computed via sandboxed test execution [lm_eval/tasks/mbpp/utils.py:18-29]().

---

## 2. Long-Context Benchmarks: SCROLLS and LongBench

Long-context benchmarks evaluate models across sequences scaling from 4k to 128k+ tokens, testing long-range information retrieval, multi-document aggregation, and long-form summarization.

### SCROLLS Implementation

SCROLLS (Standardized CompaRison Over Long Language Sequences) comprises tasks like QMSum, Qasper, and NarrativeQA, implemented via the `_SCROLLSTask` class which inherits from `ConfigurableTask` [lm_eval/tasks/scrolls/task.py:116-122]().

#### Pruning Mechanism
Because full SCROLLS documents frequently exceed model context windows, the task class implements a `prune` method to filter dataset instances based on token length limits across specified tokenizers [lm_eval/tasks/scrolls/task.py:185-211]().

**Sources:** [lm_eval/tasks/scrolls/task.py:115-211](), [lm_eval/tasks/scrolls/README.md:1-31]()

### LongBench and Code Long-Context

LongBench aggregates multi-domain long-context datasets, including specialized code-completion tasks such as `lcc` (Line Completion Code) and `repobench-p` [lm_eval/tasks/longbench/README.md:1-51](). These utilize normalization routines and fuzzy matching metrics (`code_sim_score`) to score completion accuracy over extended repository contexts [lm_eval/tasks/longbench/metrics.py:95-157]().

**Sources:** [lm_eval/tasks/longbench/README.md:1-55](), [lm_eval/tasks/longbench/metrics.py:40-157]()

---

## 3. Synthetic Long-Context Framework: RULER

RULER tests long-context understanding via synthetic tasks (Retrieval-in-A-Haystack, Multi-Hop Tracing, Variable Tracking, and Aggregation) where sequence lengths are dynamically sized at runtime using a target tokenizer [lm_eval/tasks/ruler/common_utils.py:45-69]().

### RULER Data Flow and Utilities

RULER tasks dynamically build synthetic instances matching specified sequence lengths (`DEFAULT_SEQ_LENGTHS`), reading external contexts (like SQuAD or HotpotQA) or generating synthetic variables and token frequencies [lm_eval/tasks/ruler/qa_utils.py:52-105](), [lm_eval/tasks/ruler/vt_utils.py:51-73]().

**Diagram: RULER Synthetic Generation and Evaluation Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConfigArgs["Model Args & Tokenizer Name"] --> GetTok["get_tokenizer (common_utils.py)"]
        GetTok --> GenDataset["generate_samples / get_dataset"]
        GenDataset --> SynthDoc["Synthetic Haystack / QA Context"]
    end

    subgraph "CodeEntitySpace"
        SynthDoc --> FormatInput["generate_input_output (qa_utils.py / vt_utils.py)"]
        FormatInput --> TokenLenCheck["Token Length & Context Sizing"]
        TokenLenCheck --> EvalTask["RULER Task Evaluation"]
        EvalTask --> PostProcess["process_results (common_utils.py)"]
        PostProcess --> AggMetrics["aggregate_metrics (common_utils.py)"]
    end
```
**Sources:** [lm_eval/tasks/ruler/common_utils.py:27-126](), [lm_eval/tasks/ruler/qa_utils.py:145-190](), [lm_eval/tasks/ruler/vt_utils.py:135-180]()

**Key Code Entities:**
- `get_tokenizer`: Caching helper that loads tokenizers via `AutoTokenizer.from_pretrained` and validates non-zero token encoding [lm_eval/tasks/ruler/common_utils.py:45-69]().
- `generate_input_output`: Constructs prompt templates containing needles, haystack padding, and queries for tasks such as variable tracking (`vt_utils.py`) and QA (`qa_utils.py`) [lm_eval/tasks/ruler/qa_utils.py:108-143](), [lm_eval/tasks/ruler/vt_utils.py:76-124]().
- `process_results`: Evaluates string match metrics against expected answers across target sequence lengths [lm_eval/tasks/ruler/common_utils.py:101-118]().

---

## 4. InfiniteBench

InfiniteBench evaluates models on contexts scaling up to 128k tokens across tasks such as `infinitebench_kv_retrieval`, `infinitebench_longbook_qa_en`, and `infinitebench_code_run` [lm_eval/tasks/infinitebench/README.md:1-15](). These evaluate extreme-context retrieval, cross-file code execution reasoning, and long-form book comprehension.

**Sources:** [lm_eval/tasks/infinitebench/README.md:1-20](), [lm_eval/tasks/infinitebench/infinitebench.yaml:1-10]()

---

# Page: Unitxt and Specialized Task Integrations

# Unitxt and Specialized Task Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/models/ibm_watsonx_ai.py](lm_eval/models/ibm_watsonx_ai.py)
- [lm_eval/tasks/README.md](lm_eval/tasks/README.md)
- [lm_eval/tasks/bear/README.md](lm_eval/tasks/bear/README.md)
- [lm_eval/tasks/bear/bear.yaml](lm_eval/tasks/bear/bear.yaml)
- [lm_eval/tasks/bear/bear_big.yaml](lm_eval/tasks/bear/bear_big.yaml)
- [lm_eval/tasks/benchmarks/multimedqa/README.md](lm_eval/tasks/benchmarks/multimedqa/README.md)
- [lm_eval/tasks/benchmarks/multimedqa/multimedqa.yaml](lm_eval/tasks/benchmarks/multimedqa/multimedqa.yaml)
- [lm_eval/tasks/cnn_dailymail/README.md](lm_eval/tasks/cnn_dailymail/README.md)
- [lm_eval/tasks/cnn_dailymail/cnn_dailymail.yaml](lm_eval/tasks/cnn_dailymail/cnn_dailymail.yaml)
- [lm_eval/tasks/cnn_dailymail/utils.py](lm_eval/tasks/cnn_dailymail/utils.py)
- [lm_eval/tasks/evalita_llm/_evalita-mp_ner_adg](lm_eval/tasks/evalita_llm/_evalita-mp_ner_adg)
- [lm_eval/tasks/evalita_llm/_evalita-mp_ner_fic](lm_eval/tasks/evalita_llm/_evalita-mp_ner_fic)
- [lm_eval/tasks/evalita_llm/_evalita-mp_ner_wn](lm_eval/tasks/evalita_llm/_evalita-mp_ner_wn)
- [lm_eval/tasks/medmcqa/medmcqa.yaml](lm_eval/tasks/medmcqa/medmcqa.yaml)
- [lm_eval/tasks/medmcqa/medmcqa_cot.yaml](lm_eval/tasks/medmcqa/medmcqa_cot.yaml)
- [lm_eval/tasks/medmcqa/utils_medmcqa.py](lm_eval/tasks/medmcqa/utils_medmcqa.py)
- [lm_eval/tasks/medqa/medqa.yaml](lm_eval/tasks/medqa/medqa.yaml)
- [lm_eval/tasks/medqa/medqa_4options_cot.yaml](lm_eval/tasks/medqa/medqa_4options_cot.yaml)
- [lm_eval/tasks/medqa/preprocess_medqa.py](lm_eval/tasks/medqa/preprocess_medqa.py)
- [lm_eval/tasks/physics_gre/README.md](lm_eval/tasks/physics_gre/README.md)
- [lm_eval/tasks/physics_gre/_physics_gre_template_yaml](lm_eval/tasks/physics_gre/_physics_gre_template_yaml)
- [lm_eval/tasks/physics_gre/physics_gre.yaml](lm_eval/tasks/physics_gre/physics_gre.yaml)
- [lm_eval/tasks/physics_gre/physics_gre_additional.yaml](lm_eval/tasks/physics_gre/physics_gre_additional.yaml)
- [lm_eval/tasks/physics_gre/physics_gre_all.yaml](lm_eval/tasks/physics_gre/physics_gre_all.yaml)
- [lm_eval/tasks/physics_gre/utils.py](lm_eval/tasks/physics_gre/utils.py)
- [lm_eval/tasks/unitxt/README.md](lm_eval/tasks/unitxt/README.md)
- [lm_eval/tasks/unitxt/doc_vqa.yaml](lm_eval/tasks/unitxt/doc_vqa.yaml)
- [lm_eval/tasks/unitxt/task.py](lm_eval/tasks/unitxt/task.py)
- [lm_eval/tasks/unitxt/unitxt_multimodal](lm_eval/tasks/unitxt/unitxt_multimodal)
- [lm_eval/tasks/webqs/README.md](lm_eval/tasks/webqs/README.md)
- [lm_eval/tasks/webqs/utils.py](lm_eval/tasks/webqs/utils.py)
- [lm_eval/tasks/webqs/webqs.yaml](lm_eval/tasks/webqs/webqs.yaml)
- [lm_eval/tasks/wmt2016/README.md](lm_eval/tasks/wmt2016/README.md)
- [lm_eval/tasks/wmt2016/metrics.py](lm_eval/tasks/wmt2016/metrics.py)
- [lm_eval/tasks/wmt2016/ro_en-t5_prompt.yaml](lm_eval/tasks/wmt2016/ro_en-t5_prompt.yaml)
- [tests/test_unitxt_tasks.py](tests/test_unitxt_tasks.py)
- [tests/testconfigs/arc_easy_unitxt.yaml](tests/testconfigs/arc_easy_unitxt.yaml)

</details>



This page provides a technical guide for using the **Unitxt** integration for flexible data preparation, evaluating models via the **IBM WatsonX** backend, and organizing tasks into cohesive benchmark suites.

## Unitxt Integration

Unitxt is a library for customizable textual data preparation and evaluation. It deconstructs processing flows into modular components such as model-specific formats, task prompts, and dataset definitions [lm_eval/tasks/unitxt/task.py:1-5]().

### Implementation and Data Flow

The integration is implemented via the `Unitxt` class, which inherits from `ConfigurableTask` [lm_eval/tasks/unitxt/task.py:57-57](). Unlike standard YAML tasks that rely on the `datasets` library directly, `Unitxt` uses its own `load_dataset` and `evaluate` functions [lm_eval/tasks/unitxt/task.py:78-80]().

**Unitxt Integration Flow**
```mermaid
graph TD
    subgraph "lm-evaluation-harness"
        Task["Unitxt(ConfigurableTask)"]
        Instance["Instance (generate_until)"]
    end

    subgraph "Unitxt Library"
        Recipe["Recipe String"]
        ULoad["unitxt.load_dataset()"]
        UEval["unitxt.evaluate()"]
    end

    Recipe --> Task
    Task -- "calls" --> ULoad
    ULoad -- "returns" --> HFDataset["HuggingFace Dataset"]
    HFDataset -- "source field" --> Task
    Task -- "construct_requests" --> Instance
    Instance -- "continuation" --> Task
    Task -- "process_results" --> UEval
    UEval -- "score" --> Result["Final Metric"]
```

**Sources:** [lm_eval/tasks/unitxt/task.py:57-178](), [lm_eval/api/instance.py:1-15]()

### Key Methods in Unitxt Class

| Method | Role | Implementation Detail |
| :--- | :--- | :--- |
| `download()` | Data Acquisition | Calls `unitxt.load_dataset` using the provided recipe [lm_eval/tasks/unitxt/task.py:78-85](). |
| `doc_to_text()` | Input Formatting | Returns the `source` field from the Unitxt-processed document [lm_eval/tasks/unitxt/task.py:105-106](). |
| `doc_to_target()` | Reference Formatting | Returns the `target` field [lm_eval/tasks/unitxt/task.py:111-112](). |
| `construct_requests()` | Request Generation | Creates a `generate_until` request [lm_eval/tasks/unitxt/task.py:130-151](). |
| `process_results()` | Metric Calculation | Passes predictions and references to `unitxt.evaluate` via a partial `score` function [lm_eval/tasks/unitxt/task.py:46-54](), [lm_eval/tasks/unitxt/task.py:153-172](). |

### Usage Example
To use a Unitxt task, a YAML configuration must specify the `unitxt` class and a `recipe`:

```yaml
task: unitxt_example
class: !function unitxt.task.Unitxt
recipe: "card=cards.mmlu,template=templates.mmlu.default"
```

**Sources:** [lm_eval/tasks/unitxt/task.py:60-74](), [tests/testconfigs/arc_easy_unitxt.yaml:1-3]()

---

## IBM WatsonX Integration

The `watsonx_llm` backend allows evaluation of models hosted on IBM WatsonX.AI. It implements the `LM` interface [lm_eval/models/ibm_watsonx_ai.py:120-120]().

### Authentication and Setup
The backend requires credentials provided via environment variables or a `.env` file [lm_eval/models/ibm_watsonx_ai.py:92-104]().

*   `WATSONX_API_KEY` or (`WATSONX_USERNAME` and `WATSONX_PASSWORD`)
*   `WATSONX_URL`
*   `WATSONX_PROJECT_ID` or `WATSONX_SPACE_ID`

**Sources:** [lm_eval/models/ibm_watsonx_ai.py:35-43](), [lm_eval/models/ibm_watsonx_ai.py:72-116]()

### Model Configuration
The `WatsonxLLM` class maps harness parameters to WatsonX `GenTextParamsMetaNames` [lm_eval/models/ibm_watsonx_ai.py:137-180]().

**WatsonX Backend Data Flow**
```mermaid
graph LR
    subgraph "CLI / Python API"
        Args["model_args: model_id, temperature, top_p..."]
    end

    subgraph "WatsonxLLM (lm_eval/models/ibm_watsonx_ai.py)"
        Parser["create_from_arg_string()"]
        Params["GenTextParamsMetaNames"]
    end

    subgraph "IBM WatsonX SDK"
        APIClient["APIClient.foundation_models.Model"]
        Generate["model.generate_text()"]
    end

    Args --> Parser
    Parser --> Params
    Params --> APIClient
    APIClient --> Generate
```

**Sources:** [lm_eval/models/ibm_watsonx_ai.py:126-180](), [lm_eval/models/ibm_watsonx_ai.py:119-124]()

---

## Specialized Task Integrations and Groups

The harness organizes multiple tasks into cohesive suites using `GroupConfig` (YAML files using the `group:` key).

### Configuration Generation Scripts
For large benchmark suites, the harness uses Python scripts to programmatically generate YAML configurations from templates.

*   **Logic-based filtering:** Scripts inspect datasets to decide between different templates based on target formats.

**Sources:** [lm_eval/tasks/physics_gre/physics_gre.yaml:1-3]()

### Task Grouping and Aggregation
Groups allow for hierarchical organization and aggregate metrics (e.g., mean accuracy across subjects).

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Aggregation** | Computing a single score across multiple subtasks. | [lm_eval/tasks/wmt2016/ro_en-t5_prompt.yaml:9-15]() |
| **Inheritance** | Subtasks inherit properties from a common template using the `include` directive. | [lm_eval/tasks/physics_gre/physics_gre.yaml:1-3]() |
| **Custom Processing** | Applying specialized preprocessing functions via `!function` directives. | [lm_eval/tasks/webqs/webqs.yaml:10-12]() |

**Sources:** [lm_eval/tasks/wmt2016/ro_en-t5_prompt.yaml:1-17](), [lm_eval/tasks/webqs/webqs.yaml:1-20](), [lm_eval/tasks/physics_gre/physics_gre.yaml:1-3]()

### Benchmark Suite Organization
Large suites are defined as groups that reference multiple individual tasks or datasets.

**Task Configuration Hierarchy**
```mermaid
classDiagram
    class GroupConfig {
        +group: str
        +task: list
        +aggregate_metric_list: list
    }
    class ConfigurableTask {
        +task: str
        +dataset_path: str
        +output_type: str
        +metric_list: list
    }
    GroupConfig "1" *-- "many" ConfigurableTask : contains
    ConfigurableTask <|-- Unitxt : specialized implementation
```

**Sources:** [lm_eval/tasks/unitxt/task.py:57-57](), [lm_eval/tasks/webqs/webqs.yaml:1-20]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/new_tasks.yml](.github/workflows/new_tasks.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODEOWNERS](CODEOWNERS)
- [README.md](README.md)
- [lm_eval/__init__.py](lm_eval/__init__.py)
- [lm_eval/loggers/utils.py](lm_eval/loggers/utils.py)
- [lm_eval/models/__init__.py](lm_eval/models/__init__.py)
- [lm_eval/models/dummy.py](lm_eval/models/dummy.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/models/test_huggingface.py](tests/models/test_huggingface.py)
- [tests/models/test_vllm.py](tests/models/test_vllm.py)
- [tests/test_evaluator.py](tests/test_evaluator.py)
- [tests/test_serialization.py](tests/test_serialization.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/utils.py](tests/utils.py)

</details>



This page outlines the development and contribution resources for `lm-evaluation-harness`. For deeper technical details, refer to the child pages:
- [Testing Infrastructure](#8.1) — pytest setup, CI/CD workflows, test organization, `DummyLM` mock model
- [Utility Scripts](#8.2) — `write_out.py`, `model_comparator.py`, `cost_estimate.py`, `make_table.py`, `requests_caching.py`, decontamination tooling
- [Contributing Guidelines](#8.3) — Contributing tasks, models, filters, metrics, docs; `new_yaml_task` template

---

## Testing Infrastructure

The testing suite utilizes `pytest` [.github/workflows/unit_tests.yml:82-85]() and GitHub Actions [.github/workflows/unit_tests.yml:4-13]() for continuous integration. Developers can set up their environment using development extras specified in `pyproject.toml` [pyproject.toml:108-114]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PR["PullRequestOrPush"]
        LintJob["LinterJob"]
        CPUTestJob["CPUTestsJob"]
        TaskCheck["TaskModifiedScan"]
    end
    subgraph "CodeEntitySpace"
        PR --> LintJob
        PR --> CPUTestJob
        PR --> TaskCheck
        LintJob --> Ruff["ruff"]
        LintJob --> Codespell["codespell"]
        CPUTestJob --> PytestExec["pytest"]
        TaskCheck --> TaskTestMod["tests/test_tasks.py:TestNewTasksElseDefault"]
    end
```
**Diagram: CI Pipeline and Code Entities**

Sources: [.github/workflows/unit_tests.yml:4-95](), [.github/workflows/new_tasks.yml:1-76]()

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TaskValidation["TaskValidation"]
        EvalIntegration["EvaluationIntegration"]
        ModelTesting["HuggingFaceModelTesting"]
    end
    subgraph "CodeEntitySpace"
        TaskValidation --> ConfigTask["tests/test_tasks.py:BaseTasks"]
        EvalIntegration --> EvalScript["tests/test_evaluator.py:test_evaluator"]
        ModelTesting --> HFLMClass["tests/models/test_huggingface.py:Test_HFLM"]
    end
```
**Diagram: Test Suite Structure and Entities**

Sources: [tests/test_tasks.py:53-164](), [tests/test_evaluator.py:39-68](), [tests/models/test_huggingface.py:29-166]()

For details, see [Testing Infrastructure](#8.1).

---

## Utility Scripts

The codebase provides several helper utilities for evaluation diagnostics, mock modeling, and result formatting.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MockModel["MockModelBackend"]
        PromptInspection["PromptInspection"]
        ResultFormatting["ResultFormatting"]
    end
    subgraph "CodeEntitySpace"
        MockModel --> Dummy["lm_eval/models/dummy.py:DummyLM"]
        PromptInspection --> WriteOut["lm_eval/utils.py:write_out"]
        ResultFormatting --> MakeTable["lm_eval/utils.py:make_table"]
    end
```
**Diagram: Utility Scripts and Code Entities**

Sources: [lm_eval/models/dummy.py:10-67](), [tests/test_evaluator.py:11-11]()

For details, see [Utility Scripts](#8.2).

---

## Contributing Guidelines

Contributions such as tasks, model backends, metrics, or filters follow structured contribution processes. New models must be registered in `MODEL_MAPPING` [lm_eval/models/__init__.py:25-63]() and discovered through the plugin or registry architecture [lm_eval/models/__init__.py:66-78]().

For details, see [Contributing Guidelines](#8.3).

Sources: [README.md:1-115](), [pyproject.toml:52-101](), [lm_eval/models/__init__.py:25-79]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/new_tasks.yml](.github/workflows/new_tasks.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [lm_eval/__init__.py](lm_eval/__init__.py)
- [lm_eval/loggers/utils.py](lm_eval/loggers/utils.py)
- [lm_eval/models/__init__.py](lm_eval/models/__init__.py)
- [lm_eval/models/dummy.py](lm_eval/models/dummy.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/models/test_huggingface.py](tests/models/test_huggingface.py)
- [tests/models/test_vllm.py](tests/models/test_vllm.py)
- [tests/test_evaluator.py](tests/test_evaluator.py)
- [tests/test_misc.py](tests/test_misc.py)
- [tests/test_serialization.py](tests/test_serialization.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/testdata/truthfulqa_gen-v0-greedy_until](tests/testdata/truthfulqa_gen-v0-greedy_until)
- [tests/testdata/truthfulqa_gen-v0-res.json](tests/testdata/truthfulqa_gen-v0-res.json)
- [tests/testdata/truthfulqa_gen-v1-greedy_until](tests/testdata/truthfulqa_gen-v1-greedy_until)
- [tests/testdata/truthfulqa_gen-v1-res.json](tests/testdata/truthfulqa_gen-v1-res.json)
- [tests/testdata/truthfulqa_mc-v0-loglikelihood](tests/testdata/truthfulqa_mc-v0-loglikelihood)
- [tests/testdata/truthfulqa_mc-v0-res.json](tests/testdata/truthfulqa_mc-v0-res.json)
- [tests/testdata/truthfulqa_mc-v1-loglikelihood](tests/testdata/truthfulqa_mc-v1-loglikelihood)
- [tests/testdata/truthfulqa_mc-v1-res.json](tests/testdata/truthfulqa_mc-v1-res.json)
- [tests/utils.py](tests/utils.py)

</details>



This document describes the testing infrastructure for the `lm-evaluation-harness` codebase, detailing test organization, execution environments, CI/CD workflows, test suites, and mock models like `DummyLM` [pyproject.toml:185-186](), [.github/workflows/unit_tests.yml:48-86]().

---

## Test Organization

The testing infrastructure resides under the `tests/` directory and utilizes `pytest` as its primary testing runner, configured via `pyproject.toml` [pyproject.toml:185-186](). 

```
tests/
├── __init__.py                     # Package initialization
├── utils.py                        # Helper functions (e.g., new_tasks detection)
├── test_tasks.py                   # ConfigurableTask test runner
├── test_evaluator.py               # Integration tests for evaluator.simple_evaluate and evaluator.evaluate
├── test_metrics.py                 # Metric computation and aggregation tests
├── test_misc.py                    # General utility and helper tests
├── models/                         # Backend-specific validation suites
│   ├── test_huggingface.py         # HFLM implementation and output verification
│   ├── test_api.py                 # API model completion logic tests
│   ├── test_vllm.py                # VLLM model instantiation and parallel validation
│   └── test_gguf.py                # GGUF backend tests
└── testdata/                       # Golden files for regression comparisons
```

Tests are partitioned to separate lightweight unit tests from hardware-dependent or external model tests, ensuring CPU-bound workflows execute reliably without requiring GPU hardware [.github/workflows/unit_tests.yml:48-86]().

Sources: [pyproject.toml:185-186](), [tests/test_tasks.py:1-12](), [tests/test_evaluator.py:1-11](), [tests/models/test_huggingface.py:1-25]()

---

## DummyLM Mock Model

The `DummyLM` class (`[lm_eval/models/dummy.py:11]`) is a lightweight mock implementation of the `LM` base class (`[lm_eval/api/model.py]`), enabling rapid execution of evaluation pipelines without requiring heavy model weights, GPU resources, or external network access. It is registered in `MODEL_MAPPING` under the identifier `"dummy"` (`[lm_eval/models/__init__.py:29]`).

### Natural Language to Code Mapping: DummyLM Execution

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        MockInference["Mock Loglikelihood Request"]
        MockGeneration["Mock Text Generation Request"]
        MockChat["Chat Template Formatting"]
    end

    subgraph "Code_Entity_Space"
        DummyLMCls["DummyLM [lm_eval/models/dummy.py:11]"]
        LogLikMethod["DummyLM.loglikelihood() [lm_eval/models/dummy.py:22]"]
        GenUntilMethod["DummyLM.generate_until() [lm_eval/models/dummy.py:33]"]
        ChatMethod["DummyLM.apply_chat_template() [lm_eval/models/dummy.py:59]"]
        TokenizerProp["DummyLM.tokenizer [lm_eval/models/dummy.py:53]"]
    end

    MockInference --> LogLikMethod
    MockGeneration --> GenUntilMethod
    MockChat --> ChatMethod
    ChatMethod --> TokenizerProp
    DummyLMCls --> LogLikMethod
    DummyLMCls --> GenUntilMethod
    DummyLMCls --> ChatMethod
```

Sources: [lm_eval/models/dummy.py:10-67](), [lm_eval/models/__init__.py:25-29]()

### Key Methods
- **`loglikelihood`**: Iterates over evaluation requests and yields a tuple of a negative random float (`-random.random()`) and a boolean flag `False` for greedy status [lm_eval/models/dummy.py:22-31]().
- **`generate_until`**: Returns the fixed string `"lol"` per request, asserting that context strings are non-empty [lm_eval/models/dummy.py:33-43]().
- **`loglikelihood_rolling`**: Returns negative random floats for rolling window perplexity estimation [lm_eval/models/dummy.py:45-51]().
- **`apply_chat_template`**: Delegates formatting to an underlying Hugging Face `AutoTokenizer` initialized with `allenai/Olmo-3-32B-Think` [lm_eval/models/dummy.py:53-67]().

Sources: [lm_eval/models/dummy.py:10-67]()

---

## Task Validation Infrastructure

Task validation is implemented via the `BaseTasks` class in `tests/test_tasks.py`, which subjects `ConfigurableTask` instances to a comprehensive validation sequence [tests/test_tasks.py:8-165]().

| Test Method | Target System Component | Code Reference |
|-------------|-------------------------|----------------|
| `test_download` | Dataset download & validation | [tests/test_tasks.py:58-62]() |
| `test_doc_to_text` | Prompt formatting & whitespace checks | [tests/test_tasks.py:92-111]() |
| `test_create_choices` | Multiple-choice options extraction | [tests/test_tasks.py:115-125]() |
| `test_doc_to_target` | Gold target extraction & type check | [tests/test_tasks.py:127-142]() |
| `test_build_all_requests` | `Instance` object generation | [tests/test_tasks.py:144-146]() |

To minimize CI overhead, `get_new_tasks_else_default()` checks whether task YAMLs have been modified using `new_tasks()`. If modifications exist, only those specific tasks are tested; otherwise, a default suite (e.g., `arc_easy`) is evaluated [tests/test_tasks.py:20-28]().

Sources: [tests/test_tasks.py:53-165]()

---

## CI/CD Workflows

The repository uses GitHub Actions defined in `.github/workflows/` to execute linters, unit tests, and change-based task verification across multiple Python versions (`3.10`, `3.11`, `3.12`) [.github/workflows/unit_tests.yml:48-54]().

### Natural Language to Code Mapping: CI/CD Pipeline Execution

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CodeCheck["Code Style & Linting Check"]
        CPUExecution["CPU Unit Test Suite Execution"]
        TaskScan["Changed Task & API Scan"]
    end

    subgraph "Code_Entity_Space"
        LintJob["Linters Job [.github/workflows/unit_tests.yml:22]"]
        PreCommitHook["pre-commit action [.github/workflows/unit_tests.yml:41]"]
        CPUTestJob["CPU Tests Job [.github/workflows/unit_tests.yml:48]"]
        PytestCommand["pytest execution [.github/workflows/unit_tests.yml:85]"]
        NewTaskJob["Scan for changed tasks [.github/workflows/new_tasks.yml:18]"]
        ChangedFilesAction["tj-actions/changed-files [.github/workflows/new_tasks.yml:33]"]
    end

    CodeCheck --> LintJob
    LintJob --> PreCommitHook
    CPUExecution --> CPUTestJob
    CPUTestJob --> PytestCommand
    TaskScan --> NewTaskJob
    NewTaskJob --> ChangedFilesAction
```

Sources: [.github/workflows/unit_tests.yml:22-85](), [.github/workflows/new_tasks.yml:18-76]()

### Workflow Definitions
- **Unit Tests (`unit_tests.yml`)**: Installs harness dependencies via `uv` using extras `[dev,unitxt,hf]` and executes `pytest -n=auto`, bypassing hardware-specific tests like OpenVINO or ONNX Runtime GenAI [.github/workflows/unit_tests.yml:78-85]().
- **New Tasks (`new_tasks.yml`)**: Scans modified files under `lm_eval/tasks/**` or `lm_eval/api/**` using `tj-actions/changed-files` to selectively run `tests/test_tasks.py` [.github/workflows/new_tasks.yml:31-76]().
- **Linting**: Enforces style and formatting rules using `ruff` and checks typos via `codespell` as defined in `.pre-commit-config.yaml` [.pre-commit-config.yaml:29-47]().

Sources: [.github/workflows/unit_tests.yml:1-95](), [.github/workflows/new_tasks.yml:1-76](), [.pre-commit-config.yaml:1-53]()

---

## Integration Testing (Evaluator)

Integration tests in `tests/test_evaluator.py` verify high-level execution flows [tests/test_evaluator.py:1-270](). 

- **API Parity**: `test_evaluator` checks that invoking `evaluator.simple_evaluate()` yields identical result structures to instantiating a backend model directly and calling `evaluator.evaluate()` [tests/test_evaluator.py:39-84]().
- **Regression Testing**: `test_printed_results` compares table outputs generated via `make_table(results)` against expected text files stored in `tests/testdata/` to prevent output formatting regressions [tests/test_evaluator.py:116-143]().

Sources: [tests/test_evaluator.py:39-168]()

---

# Page: Utility Scripts

# Utility Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/caching/cache.py](lm_eval/caching/cache.py)
- [lm_eval/decontamination/__init__.py](lm_eval/decontamination/__init__.py)
- [lm_eval/decontamination/archiver.py](lm_eval/decontamination/archiver.py)
- [lm_eval/decontamination/decontaminate.py](lm_eval/decontamination/decontaminate.py)
- [lm_eval/decontamination/janitor.py](lm_eval/decontamination/janitor.py)
- [lm_eval/models/gguf.py](lm_eval/models/gguf.py)
- [lm_eval/tasks/catalan_bench/phrases_va/_phrases_va_common](lm_eval/tasks/catalan_bench/phrases_va/_phrases_va_common)
- [lm_eval/tasks/catalan_bench/phrases_va/phrases_ca-va.yaml](lm_eval/tasks/catalan_bench/phrases_va/phrases_ca-va.yaml)
- [lm_eval/tasks/catalan_bench/phrases_va/phrases_va-ca.yaml](lm_eval/tasks/catalan_bench/phrases_va/phrases_va-ca.yaml)
- [lm_eval/tasks/model_written_evals/winogenerated/winogenerated](lm_eval/tasks/model_written_evals/winogenerated/winogenerated)
- [lm_eval/tasks/spanish_bench/phrases_es/_phrases_es_common](lm_eval/tasks/spanish_bench/phrases_es/_phrases_es_common)
- [lm_eval/tasks/spanish_bench/phrases_es/phrases_es-va.yaml](lm_eval/tasks/spanish_bench/phrases_es/phrases_es-va.yaml)
- [lm_eval/tasks/spanish_bench/phrases_es/phrases_va-es.yaml](lm_eval/tasks/spanish_bench/phrases_es/phrases_va-es.yaml)
- [pile_statistics.json](pile_statistics.json)
- [scripts/clean_training_data/compress_and_package.py](scripts/clean_training_data/compress_and_package.py)
- [scripts/clean_training_data/generate_13_grams.py](scripts/clean_training_data/generate_13_grams.py)
- [scripts/clean_training_data/investigate_pile.py](scripts/clean_training_data/investigate_pile.py)
- [scripts/clean_training_data/janitor_util.cpp](scripts/clean_training_data/janitor_util.cpp)
- [scripts/clean_training_data/process_sorted_buckets.py](scripts/clean_training_data/process_sorted_buckets.py)
- [scripts/clean_training_data/sort_13_gram_buckets.py](scripts/clean_training_data/sort_13_gram_buckets.py)
- [scripts/requests_caching.py](scripts/requests_caching.py)
- [scripts/write_out.py](scripts/write_out.py)
- [tests/models/test_gguf.py](tests/models/test_gguf.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_janitor.py](tests/test_janitor.py)

</details>



This page documents utility scripts provided in the `scripts/` directory and `lm_eval/` subpackages that support development, debugging, analysis, and data decontamination workflows [scripts/write_out.py:1-3](), [lm_eval/caching/cache.py:1-10](), [lm_eval/decontamination/janitor.py:1-10](). These scripts are primarily used for inspecting task configurations, managing request and result caches, and performing auxiliary dataset cleaning operations outside of the main evaluation pipeline.

---

## write_out.py — Extract Task Examples

### Purpose and Functionality
The `write_out.py` script extracts and formats few-shot evaluation examples from specified tasks, writing them out to text files [scripts/write_out.py:1-103](). This utility is valuable for prompt inspection, verifying task configuration semantics, and debugging template rendering (`doc_to_text`, `doc_to_target`). It interfaces directly with `TaskManager` to load tasks identically to the main evaluation runtime [scripts/write_out.py:49-56]().

### Data Flow Architecture
The following diagram maps the logical steps of example extraction to their corresponding code entities, bridging natural language concepts to the codebase:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace ["CLI and Task Selection"]"
        CLI["Command Line Arguments"] --> ParseArgs["parse_args()"]
    end
    
    subgraph "CodeEntitySpace ["TaskManager and Loading"]"
        ParseArgs --> TaskManager["TaskManager(include_path)"]
        TaskManager --> LoadTasks["task_manager.load(task_names)"]
    end
    
    subgraph "CodeEntitySpace ["Document and Fewshot Context Generation"]"
        LoadTasks --> SplitLoop["Iterate over splits: train, val, test"]
        SplitLoop --> DocJoin["join_iters(iters)"]
        DocJoin --> ContextGen["task.fewshot_context(doc, num_fewshot)"]
    end
    
    subgraph "NaturalLanguageSpace ["File Output"]"
        ContextGen --> FileWrite["Write to output_base_path / task_name"]
    end

    style TaskManager fill:#ffffff,stroke:#333,stroke-width:2px
    style ContextGen fill:#ffffff,stroke:#333,stroke-width:2px
```

Sources: [scripts/write_out.py:19-103]()

### Key Implementation Details
- **Seed Management**: Sets global NumPy seed `np.random.seed(args.seed)` [scripts/write_out.py:44]() and initializes a local `random.Random` object per task [scripts/write_out.py:61-62]() to guarantee reproducible few-shot prompt sampling.
- **Split Handling**: Validates and retrieves splits using `task.has_training_docs()`, `task.has_validation_docs()`, and `task.has_test_docs()` [scripts/write_out.py:68-73]().
- **Formatting**: Separates consecutive examples using the global divider constant `EXAMPLE_DIVIDER = "!!@@##@@!! -- Example {i}\n"` [scripts/write_out.py:16]().

Sources: [scripts/write_out.py:42-101]()

---

## requests_caching.py & Cache Management (`lm_eval/caching/cache.py`)

### Purpose and Functionality
The `requests_caching.py` script facilitates pre-caching or managing evaluation `Instance` request objects for specific tasks [scripts/requests_caching.py:1-103](). Caching dataset construction speeds up iterative testing by avoiding repetitive prompt formatting and template execution. Underlying storage is managed by `lm_eval/caching/cache.py`, which provides persistent object caching via `dill` [lm_eval/caching/cache.py:1-88]().

### Cache Module Implementation
The caching layer implements robust file path generation and persistence routines:
- `_cache_file_path(file_name)`: Sanitizes input names and ensures filesystem path limits are respected by hashing keys that exceed `MAX_CACHE_FILENAME_BYTES = 240` [lm_eval/caching/cache.py:34-51]().
- `load_from_cache(file_name, cache)`: Loads serialized task or request dictionaries from `.pickle` files using `dill.loads()` [lm_eval/caching/cache.py:53-62]().
- `save_to_cache(file_name, obj)`: Automatically creates missing parent directories and serializes objects with `dill.dumps()` [lm_eval/caching/cache.py:67-74]().
- `delete_cache(key)`: Clears cache entries matching a specified key prefix [lm_eval/caching/cache.py:78-88]().

### Caching Architecture
```mermaid
graph LR
    subgraph "NaturalLanguageSpace ["Request Caching Request"]"
        CLI["scripts/requests_caching.py"] --> SimpleEval["simple_evaluate(cache_requests=True)"]
    end

    subgraph "CodeEntitySpace ["Cache Operations"]"
        SimpleEval --> LoadCache["load_from_cache(file_name)"]
        SimpleEval --> SaveCache["save_to_cache(file_name, obj)"]
        LoadCache --> DillRead["dill.loads()"]
        SaveCache --> DillWrite["dill.dumps()"]
        SaveCache --> PathGen["_cache_file_path(file_name)"]
    end

    subgraph "NaturalLanguageSpace ["Filesystem"]"
        DillRead & DillWrite --> Disk[".cache directory"]
    end

    style LoadCache fill:#ffffff,stroke:#333,stroke-width:2px
    style SaveCache fill:#ffffff,stroke:#333,stroke-width:2px
```

Sources: [lm_eval/caching/cache.py:1-88](), [scripts/requests_caching.py:35-78]()

---

## Decontamination Tooling (`lm_eval/decontamination/`)

The framework includes utilities to detect and remove data contamination between evaluation benchmarks and pre-training corpora (such as The Pile) [lm_eval/decontamination/janitor.py:1-190](), [scripts/clean_training_data/generate_13_grams.py:1-188]().

### Janitor and N-Gram Extraction
The `Janitor` class handles string normalization, punctuation removal, and n-gram extraction [lm_eval/decontamination/janitor.py:109-190]().
- **C++ Acceleration**: Automatically attempts to load the `janitor_util` C++ extension (`janitor_util.cpp`) via pybind11 for high-throughput n-gram generation; falls back to optimized Python implementations if unavailable [lm_eval/decontamination/janitor.py:11-19](), [scripts/clean_training_data/janitor_util.cpp:1-202]().
- **String Cleaning**: Uses a translation table (`str.maketrans`) to lowercase text and strip punctuation characters [lm_eval/decontamination/janitor.py:130-134]().

### Archive Utilities
`lm_eval/decontamination/archiver.py` provides high-performance I/O helpers for compressed data streams:
- `Archive` and `Reader`: Manage Zstandard-compressed JSONL text archives [lm_eval/decontamination/archiver.py:23-82]().
- `TextReader`: Implements memory-mapped file reading (`mmap.mmap`) with periodic `tqdm` byte-progress updates [lm_eval/decontamination/archiver.py:104-160]().

### Decontamination Pipeline Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace ["Training Data Source"]"
        Pile["The Pile / Raw Corpora"] --> GenScript["generate_13_grams.py"]
    end

    subgraph "CodeEntitySpace ["Extraction & Bucketing"]"
        GenScript --> Janitor["Janitor.normalize_string()"]
        Janitor --> Ngrams["word_ngrams()"]
        Ngrams --> Buckets["Buckets.add_data()"]
    end

    subgraph "CodeEntitySpace ["Sorting and Processing"]"
        Buckets --> SortScript["sort_13_gram_buckets.py"]
        SortScript --> ProcScript["process_sorted_buckets.py"]
    end

    subgraph "NaturalLanguageSpace ["Cleaned Output"]"
        ProcScript --> CleanOutput["Filtered Document Store"]
    end

    style Janitor fill:#ffffff,stroke:#333,stroke-width:2px
    style Buckets fill:#ffffff,stroke:#333,stroke-width:2px
```

Sources: [lm_eval/decontamination/janitor.py:109-190](), [lm_eval/decontamination/archiver.py:23-160](), [scripts/clean_training_data/generate_13_grams.py:121-188](), [scripts/clean_training_data/sort_13_gram_buckets.py:33-45]()

---

## Other Utility Scripts

In addition to the core utilities detailed above, the `scripts/` directory contains supplementary helper modules:
- **`model_comparator.py`**: Compares evaluation results across two model backends, conducting statistical Z-tests on accuracy metrics.
- **`cost_estimate.py`**: Estimates API token consumption and financial cost for running designated benchmark tasks against commercial LLM endpoints.
- **`make_table.py`**: Aggregates raw JSON output logs from multiple benchmark runs into markdown comparison tables for reporting and leaderboard generation.

Sources: [scripts/write_out.py:1-103](), [scripts/requests_caching.py:1-103]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODEOWNERS](CODEOWNERS)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/README.md](docs/README.md)
- [docs/plugins.md](docs/plugins.md)
- [lm_eval/_cli/run.py](lm_eval/_cli/run.py)
- [lm_eval/_cli/utils.py](lm_eval/_cli/utils.py)
- [lm_eval/config/__init__.py](lm_eval/config/__init__.py)
- [lm_eval/config/evaluate_config.py](lm_eval/config/evaluate_config.py)
- [lm_eval/loggers/__init__.py](lm_eval/loggers/__init__.py)
- [lm_eval/loggers/trackio_logger.py](lm_eval/loggers/trackio_logger.py)
- [lm_eval/loggers/wandb_logger.py](lm_eval/loggers/wandb_logger.py)
- [templates/new_yaml_task/README.md](templates/new_yaml_task/README.md)
- [templates/new_yaml_task/blank_yaml.yaml](templates/new_yaml_task/blank_yaml.yaml)
- [tests/test_cli_subcommands.py](tests/test_cli_subcommands.py)
- [tests/test_cli_utils.py](tests/test_cli_utils.py)
- [tests/test_plugins.py](tests/test_plugins.py)

</details>



This page provides comprehensive guidelines for contributing code, tasks, models, filters, metrics, and documentation to the `lm-evaluation-harness` project. It covers development setup, code standards, testing requirements, the plugin/registry architecture, and the pull request workflow.

---

## Development Setup

### Installation for Development

Clone and install the repository with development dependencies:

```bash
git clone https://github.com/EleutherAI/lm-evaluation-harness.git
cd lm-evaluation-harness
pip install -e ".[dev]"
```

The `dev` extra installs `pytest`, `ruff`, and `pre-commit` for linting and testing automation [docs/CONTRIBUTING.md:18-20]().

### Pre-commit Hooks

Install pre-commit hooks to ensure code quality before committing:

```bash
pre-commit install
```

Pre-commit runs automatically on `git commit` and checks for linting, formatting, and common errors using `ruff` [docs/CONTRIBUTING.md:14-26]().

**Sources:** [docs/CONTRIBUTING.md:1-26]()

---

## Code Style and Standards

The project uses `ruff` for linting via `pre-commit` [docs/CONTRIBUTING.md:16](). Contributors must ensure all python files adhere to the project's formatting and linting rules.

### Testing Infrastructure

The harness uses `pytest` for running unit and integration tests [docs/CONTRIBUTING.md:30]().

**Running Tests:**
```bash
python -m pytest --showlocals -s -vv -n=auto --ignore=tests/models/test_openvino.py
```

### Mocking and Pipeline Testing
The `DummyLM` class is used for testing the evaluation pipeline without requiring a real model backend. It implements the core `LM` interface by returning random loglikelihoods and placeholder strings [lm_eval/models/dummy.py:10-12]().

```mermaid
graph TD
    subgraph "Testing Entities"
        DummyLM["DummyLM"]
        TestTasks["TestNewTasksElseDefault"]
        TestEval["test_evaluator"]
    end

    subgraph "Core Interface"
        LM["LM"]
        Task["ConfigurableTask"]
    end

    DummyLM -- "implements" --> LM
    TestTasks -- "instantiates" --> Task
    TestEval -- "calls" --> DummyLM
    TestEval -- "loads" --> Task
```
**Title:** Association of Test Entities with Core System Classes

**Sources:** [docs/CONTRIBUTING.md:30-34](), [lm_eval/models/dummy.py:1-67](), [tests/test_tasks.py:165-170](), [tests/test_evaluator.py:1-48]()

---

## Task Contribution Workflow

Contributing a new task typically involves creating a YAML configuration file or custom Python task class. For complex benchmark suites, generator scripts are often used.

### The `new_yaml_task` Template
A template for new tasks is provided in `templates/new_yaml_task/`:
- `blank_yaml.yaml`: A skeleton for defining `dataset_path`, `output_type`, and `metrics` [templates/new_yaml_task/README.md:1-48]().
- `README.md`: Instructions for task-specific metadata, paper citations, and checklists [templates/new_yaml_task/README.md:1-48]().

### Task Validation Logic
When a task is modified, the CI runs `tests/test_tasks.py`. This suite validates:
1. **Document Loading**: Checks if `test_docs()` or `validation_docs()` are accessible [tests/test_tasks.py:58-62]().
2. **Formatting**: Ensures `doc_to_text` does not end in trailing whitespace if the `target_delimiter` is also a space [tests/test_tasks.py:104-111]().
3. **Output Consistency**: Verifies that `multiple_choice` tasks return lists of strings for choices [tests/test_tasks.py:121-125]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        Dataset["HFDataset"]
        Prompt["PromptTemplate"]
        Label["TargetLabel"]
    end

    subgraph "Code Entity Space"
        Config["ConfigurableTask"]
        DocToText["doc_to_text"]
        DocToTarget["doc_to_target"]
        Instance["Instance"]
    end

    Dataset -- "loaded by" --> Config
    Prompt -- "defined in" --> DocToText
    Label -- "extracted via" --> DocToTarget
    DocToText -- "generates context for" --> Instance
    DocToTarget -- "generates target for" --> Instance
```
**Title:** Mapping Natural Language Concepts to Code Entities for Tasks

**Sources:** [tests/test_tasks.py:54-159](), [docs/CONTRIBUTING.md:67-74](), [templates/new_yaml_task/README.md:1-48]()

---

## Model Backend Guidelines

New model backends must subclass the `LM` base class [lm_eval/api/model.py:8]() and be registered via the `@register_model` decorator [lm_eval/api/registry.py:155-165]().

### Core Requirements
1. **`loglikelihood(self, requests)`**: Returns `(loglikelihood, is_greedy)` for each request [lm_eval/models/dummy.py:22-31]().
2. **`generate_until(self, requests)`**: Returns generated text strings [lm_eval/models/dummy.py:33-43]().
3. **`loglikelihood_rolling(self, requests)`**: Returns log-likelihood for perplexity tasks [lm_eval/models/dummy.py:45-51]().

### API and Chat Implementations
For API-based models, contributors should use the `TemplateAPI` base class [lm_eval/models/api_models.py:105](). 
- **Chat Support**: If implementing a chat interface, use `LocalChatCompletion` or similar wrappers that handle `messages` as `list[dict]` [lm_eval/models/openai_completions.py:144-150]().
- **Payload Creation**: Implement `_create_payload` to format requests for specific endpoints [lm_eval/models/openai_completions.py:61-69]().

```mermaid
graph TD
    subgraph "Model Hierarchy"
        LM["LM"]
        TemplateLM["TemplateLM"]
        TemplateAPI["TemplateAPI"]
        AnthropicLM["AnthropicLM"]
        LocalCompletions["LocalCompletionsAPI"]
    end

    LM --> TemplateLM
    TemplateLM --> TemplateAPI
    TemplateAPI --> LocalCompletions
    LM --> AnthropicLM
```
**Title:** Model Backend Class Inheritance Structure

**Sources:** [lm_eval/models/api_models.py:105-144](), [lm_eval/models/openai_completions.py:15-25](), [lm_eval/models/anthropic_llms.py:144-167](), [lm_eval/models/dummy.py:10-51]()

---

## Contributing Filters, Metrics, and Plugins

To ship a model, filter, metric, or aggregation from an external package or local module without modifying the `lm-eval` source tree, the harness provides a robust plugin and registry system [docs/README.md:10]().

### Registry and Plugin Loading
- **Registries**: Components are registered using `Registry` instances (e.g., `model_registry`, `filter_registry`, `metric_registry`) [tests/test_plugins.py:35-42]().
- **Entry Points**: Python entry points (group `lm_eval.things`) or `--plugins` CLI arguments can be used to dynamically load modules via `load_plugins()` and `import_plugins()` [tests/test_plugins.py:96-189]().

```mermaid
graph TD
    subgraph "Plugin Registration"
        Plugins["PluginModule"]
        ImportPlugins["import_plugins"]
        LoadPlugins["load_plugins"]
        Registry["Registry"]
    end

    Plugins -- "contains @register_*" --> ImportPlugins
    ImportPlugins -- "executes side effects" --> Registry
    LoadPlugins -- "resolves entry points" --> Registry
```
**Title:** Plugin Loading and Registry Architecture

**Sources:** [tests/test_plugins.py:1-195](), [docs/README.md:7-10]()

---

## Pull Request Process

1. **Title and Description**: PRs should be descriptive and include results on a publicly available model for comparison [docs/CONTRIBUTING.md:49-54]().
2. **Reproducibility**: Bug reports must include a reproducible example and a full error traceback [docs/CONTRIBUTING.md:60-66]().
3. **License**: First-time contributors must sign the Contributor License Agreement (CLA) via `@CLAassistant` [docs/CONTRIBUTING.md:40-44]().
4. **Testing**: Ensure `pytest` passes. The CI will specifically check modified tasks using task validation suites [tests/test_tasks.py:20-30]().

### Summary of File Roles

| File Path | Role |
| :--- | :--- |
| `docs/CONTRIBUTING.md` | High-level contribution policy and best practices [docs/CONTRIBUTING.md:1-87](). |
| `tests/test_tasks.py` | Automated validation suite for all task configurations [tests/test_tasks.py:1-200](). |
| `tests/test_plugins.py` | Unit tests for runtime plugin registration and entry points [tests/test_plugins.py:1-195](). |
| `lm_eval/models/dummy.py` | Reference implementation of the `LM` class for testing [lm_eval/models/dummy.py:10-51](). |
| `CODEOWNERS` | Maintainers responsible for reviewing specific subsystems [CODEOWNERS:1](). |

**Sources:** [docs/CONTRIBUTING.md:45-87](), [tests/test_tasks.py:20-30](), [CODEOWNERS:1](), [lm_eval/models/dummy.py:1-67](), [tests/test_plugins.py:1-195]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/README.md](docs/README.md)
- [docs/interface.md](docs/interface.md)
- [docs/model_guide.md](docs/model_guide.md)
- [docs/new_task_guide.md](docs/new_task_guide.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/task_guide.md](docs/task_guide.md)
- [examples/visualize-zeno.ipynb](examples/visualize-zeno.ipynb)
- [lm_eval/__main__.py](lm_eval/__main__.py)
- [lm_eval/_cli/run.py](lm_eval/_cli/run.py)
- [lm_eval/_cli/utils.py](lm_eval/_cli/utils.py)
- [lm_eval/api/__init__.py](lm_eval/api/__init__.py)
- [lm_eval/api/metrics.py](lm_eval/api/metrics.py)
- [lm_eval/api/model.py](lm_eval/api/model.py)
- [lm_eval/api/registry.py](lm_eval/api/registry.py)
- [lm_eval/api/samplers.py](lm_eval/api/samplers.py)
- [lm_eval/api/task.py](lm_eval/api/task.py)
- [lm_eval/api/utils.py](lm_eval/api/utils.py)
- [lm_eval/config/__init__.py](lm_eval/config/__init__.py)
- [lm_eval/config/evaluate_config.py](lm_eval/config/evaluate_config.py)
- [lm_eval/evaluator.py](lm_eval/evaluator.py)
- [lm_eval/evaluator_utils.py](lm_eval/evaluator_utils.py)
- [lm_eval/filters/__init__.py](lm_eval/filters/__init__.py)
- [lm_eval/filters/decontamination.py](lm_eval/filters/decontamination.py)
- [lm_eval/filters/extraction.py](lm_eval/filters/extraction.py)
- [lm_eval/filters/selection.py](lm_eval/filters/selection.py)
- [lm_eval/filters/transformation.py](lm_eval/filters/transformation.py)
- [lm_eval/loggers/__init__.py](lm_eval/loggers/__init__.py)
- [lm_eval/loggers/evaluation_tracker.py](lm_eval/loggers/evaluation_tracker.py)
- [lm_eval/loggers/trackio_logger.py](lm_eval/loggers/trackio_logger.py)
- [lm_eval/loggers/wandb_logger.py](lm_eval/loggers/wandb_logger.py)
- [lm_eval/models/hf_audiolm.py](lm_eval/models/hf_audiolm.py)
- [lm_eval/models/hf_vlms.py](lm_eval/models/hf_vlms.py)
- [lm_eval/models/huggingface.py](lm_eval/models/huggingface.py)
- [lm_eval/models/mamba_lm.py](lm_eval/models/mamba_lm.py)
- [lm_eval/models/mistral3.py](lm_eval/models/mistral3.py)
- [lm_eval/models/nemo_lm.py](lm_eval/models/nemo_lm.py)
- [lm_eval/models/neuron_optimum.py](lm_eval/models/neuron_optimum.py)
- [lm_eval/models/optimum_ipex.py](lm_eval/models/optimum_ipex.py)
- [lm_eval/models/optimum_lm.py](lm_eval/models/optimum_lm.py)
- [lm_eval/models/utils.py](lm_eval/models/utils.py)
- [lm_eval/models/utils_hf.py](lm_eval/models/utils_hf.py)
- [lm_eval/models/vllm_causallms.py](lm_eval/models/vllm_causallms.py)
- [lm_eval/models/vllm_vlms.py](lm_eval/models/vllm_vlms.py)
- [lm_eval/tasks/__init__.py](lm_eval/tasks/__init__.py)
- [lm_eval/tasks/afrobench/masakhaner/README.md](lm_eval/tasks/afrobench/masakhaner/README.md)
- [lm_eval/tasks/afrobench/masakhaner/prompt_1/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_1/masakhaner)
- [lm_eval/tasks/afrobench/masakhaner/prompt_2/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_2/masakhaner)
- [lm_eval/tasks/afrobench/masakhaner/prompt_3/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_3/masakhaner)
- [lm_eval/tasks/afrobench/masakhaner/prompt_4/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_4/masakhaner)
- [lm_eval/tasks/afrobench/masakhaner/prompt_5/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_5/masakhaner)
- [lm_eval/tasks/arc/arc_challenge_chat.yaml](lm_eval/tasks/arc/arc_challenge_chat.yaml)
- [lm_eval/tasks/arithmetic/README.md](lm_eval/tasks/arithmetic/README.md)
- [lm_eval/tasks/bbh/cot_zeroshot/utils.py](lm_eval/tasks/bbh/cot_zeroshot/utils.py)
- [lm_eval/tasks/bbh/zeroshot/utils.py](lm_eval/tasks/bbh/zeroshot/utils.py)
- [lm_eval/tasks/llama3/instruct/mmlu/_continuation_template_yaml](lm_eval/tasks/llama3/instruct/mmlu/_continuation_template_yaml)
- [lm_eval/tasks/llama3/instruct/mmlu_pro/_default_template_yaml](lm_eval/tasks/llama3/instruct/mmlu_pro/_default_template_yaml)
- [lm_eval/tasks/llama3/instruct/mmlu_pro/_mmlu_pro.yaml](lm_eval/tasks/llama3/instruct/mmlu_pro/_mmlu_pro.yaml)
- [lm_eval/tasks/mmlu/flan_cot_zeroshot/utils.py](lm_eval/tasks/mmlu/flan_cot_zeroshot/utils.py)
- [lm_eval/tasks/mmlu/flan_n_shot/generative/utils.py](lm_eval/tasks/mmlu/flan_n_shot/generative/utils.py)
- [lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py](lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py)
- [lm_eval/utils.py](lm_eval/utils.py)
- [scripts/model_comparator.py](scripts/model_comparator.py)
- [scripts/zeno_visualize.py](scripts/zeno_visualize.py)
- [tests/models/test_bos_handling.py](tests/models/test_bos_handling.py)
- [tests/models/test_max_length.py](tests/models/test_max_length.py)
- [tests/models/test_openvino.py](tests/models/test_openvino.py)
- [tests/models/test_vllm_context_length.py](tests/models/test_vllm_context_length.py)
- [tests/scripts/test_zeno_visualize.py](tests/scripts/test_zeno_visualize.py)
- [tests/test_bbh_filters.py](tests/test_bbh_filters.py)
- [tests/test_cli_subcommands.py](tests/test_cli_subcommands.py)
- [tests/test_cli_utils.py](tests/test_cli_utils.py)
- [tests/test_evaluator_utils.py](tests/test_evaluator_utils.py)
- [tests/test_filters.py](tests/test_filters.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_plugins.py](tests/test_plugins.py)
- [tests/test_prompt.py](tests/test_prompt.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/test_samplers.py](tests/test_samplers.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope
This glossary defines codebase-specific terms, jargon, and domain concepts used within the `lm-evaluation-harness`. It serves as a technical reference for onboarding engineers to understand the implementation details, class hierarchies, and data flows of the framework.

Sources: [lm_eval/evaluator.py:1-87](), [lm_eval/api/task.py:1-63]()

---

## Core Concepts & Data Structures

### Instance
An `Instance` is the fundamental unit of work in the evaluation pipeline. It represents a single request to a language model, containing the input prompt, metadata about the source document, and placeholders for the model's response.
*   **Code Pointer:** Defined in `[lm_eval/api/instance.py:10-38]()`.
*   **Role:** Created by a `Task` via `construct_requests`, passed to the `LM` backend for execution, and subsequently processed by `FilterEnsemble` and metrics.

### OutputType
A string-based categorization that defines the interface between a `Task` and an `LM`. It dictates how the model should process a request and what format the return value will take.
*   **Variants:**
    *   `loglikelihood`: Returns the log-probability of a specific target string given a context [lm_eval/api/task.py:52-52]().
    *   `multiple_choice`: A specialized subset of loglikelihood for picking the most likely option from discrete choices [lm_eval/api/task.py:53-53]().
    *   `loglikelihood_rolling`: Calculates the log-probability of a string by sliding a window, primarily used for calculating perplexity [lm_eval/api/task.py:54-54]().
    *   `generate_until`: Free-form text generation until a specified stop sequence is met [lm_eval/api/task.py:55-55]().
*   **Code Pointer:** `[lm_eval/api/task.py:51-56]()`.

### Registry System
A plugin architecture that allows for lazy loading and decoupled discovery of models, tasks, metrics, and filters.
*   **Mechanism:** Uses global dictionaries and decorators (e.g., `@register_model`, `@register_metric`) to map string aliases to class or function implementations.
*   **Code Pointer:** `[lm_eval/api/registry.py:1-50]()`.

### EvaluatorConfig
Configuration container managing execution parameters for evaluation runs, handling argument precedence across CLI flags, Python API parameters, and config files.
*   **Code Pointer:** `[lm_eval/config/evaluate_config.py:1-50]()`.

Sources: [lm_eval/api/instance.py:10-38](), [lm_eval/api/task.py:51-56](), [lm_eval/api/registry.py:1-50]()

---

## Task & Configuration

### ConfigurableTask
A task implementation driven primarily by a YAML configuration file rather than hardcoded Python logic. It inherits from the base `Task` class and uses `TaskConfig` to define dataset splits, prompts, and evaluation metrics.
*   **Code Pointer:** `[lm_eval/api/task.py:64-118]()`.

### doc_to_text / doc_to_target / doc_to_choice
Configuration fields (supporting Jinja2 templates, raw strings, or Python callables) that map a raw dataset document to evaluation components:
*   `doc_to_text`: Converts a document into the input prompt for the model [docs/task_guide.md:39-41]().
*   `doc_to_target`: Extracts the expected ground-truth target string or choice index [docs/task_guide.md:39-41]().
*   `doc_to_choice`: Extracts a list of string options for multiple-choice tasks [docs/task_guide.md:39-41]().
*   **Code Pointer:** `[docs/task_guide.md:35-45]()`.

### ContextSampler
Logic responsible for selecting and formatting few-shot examples from a dataset to be prepended to the evaluation prompt.
*   **Variants:** `FirstNSampler` (takes the first $N$ documents) and `ContextSampler` (random sampling).
*   **Code Pointer:** `[lm_eval/api/samplers.py:17-107]()`.

### Delimiters (`target_delimiter` / `fewshot_delimiter`)
*   `target_delimiter`: String inserted between the prompt context and the target output for the evaluated datapoint [docs/task_guide.md:42-43]().
*   `fewshot_delimiter`: String inserted between individual few-shot examples in the context [docs/task_guide.md:42-43]().
*   **Code Pointer:** `[lm_eval/api/utils.py:37-41]()`.

### TaskManager
The central registry and discovery engine for evaluation tasks, responsible for scanning directories, resolving task inheritance, and instantiating task objects.
*   **Code Pointer:** `[lm_eval/tasks/manager.py:1-50]()`.

### GroupConfig
Configuration schema used to group multiple related tasks together, enabling shared parameters, tags, and hierarchical metric aggregation.
*   **Code Pointer:** `[lm_eval/api/group.py:1-40]()`.

Sources: [lm_eval/api/task.py:64-118](), [docs/task_guide.md:35-45](), [lm_eval/api/samplers.py:17-107](), [lm_eval/tasks/manager.py:1-50]()

---

## Model Interfaces & Execution

### TemplateLM
An abstract base class that provides a standardized interface for all model backends (HFLM, vLLM, APIs). It abstracts tokenization, batching logic, and execution wrappers.
*   **Code Pointer:** `[lm_eval/api/model.py:25-150]()`.

### CachingLM
A wrapper around an `LM` instance that utilizes a SQLite database backend to store and retrieve model outputs, avoiding redundant computations for identical requests.
*   **Code Pointer:** `[lm_eval/api/model.py:37-37]()`.

### CacheHook
An object passed to an `LM` instance to intercept model requests and responses, writing them to the persistent cache store during the evaluation loop.
*   **Code Pointer:** `[lm_eval/api/model.py:37-37]()`.

### Collator
A utility helper used by model backends to group requests by context length or format for efficient batched execution.
*   **Code Pointer:** `[lm_eval/models/utils.py:34-34]()`.

### loglikelihood_rolling
An `LM` method that computes the full log-likelihood of a string using sliding context windows without truncation, optimized for perplexity calculations across document boundaries.
*   **Code Pointer:** `[lm_eval/api/model.py:58-96]()`.

### generate_until
An `LM` method that executes greedy or sampled free-form text generation until one of several specified stop sequences is encountered.
*   **Code Pointer:** `[lm_eval/api/model.py:100-111]()`.

Sources: [lm_eval/api/model.py:25-150](), [lm_eval/models/utils.py:30-45]()

---

## Evaluation Pipeline Logic

### FilterEnsemble
A collection of `Filter` objects applied sequentially or in parallel to model outputs before metric calculation (e.g., regex extraction or taking the first generated word).
*   **Code Pointer:** `[lm_eval/api/task.py:44-44]()`.

### ResultAcc / EvalAcc
Internal data structures used to store and aggregate sample results across distributed execution ranks.
*   **Code Pointer:** `[lm_eval/evaluator_utils.py:19-20]()`.

### bootstrap_stderr
A statistical bootstrapping method used to estimate the standard error of a metric by repeatedly resampling evaluation outcomes, providing confidence bounds on final scores.
*   **Code Pointer:** `[lm_eval/evaluator.py:69-70]()`.

### acc_norm
A normalization metric variant that computes accuracy where log-likelihood scores are divided by the token length of the target continuation.
*   **Code Pointer:** `[lm_eval/api/metrics.py:186-194]()`.

Sources: [lm_eval/api/task.py:44-44](), [lm_eval/evaluator_utils.py:18-25](), [lm_eval/evaluator.py:68-75](), [lm_eval/api/metrics.py:186-194]()

---

## System Architecture Diagrams

### Title: Task Configuration Data Flow
```mermaid
graph TD
    YAML["YamlConfigFile"] -->|Parsed by| TC["TaskConfig"]
    TC -->|Instantiates| CT["ConfigurableTask"]
    
    subgraph "NaturalLanguageSpace"
        Doc["RawDatasetDocument"]
    end

    subgraph "CodeEntitySpace"
        CT -->|doc_to_text| Prompt["InputPrompt"]
        CT -->|doc_to_target| Target["GoldLabel"]
        Prompt -->|construct_requests| Inst["Instance"]
    end

    Doc --> YAML
```
Sources: [lm_eval/api/task.py:64-118](), [lm_eval/api/instance.py:10-38]()

### Title: Model Execution and Caching Flow
```mermaid
graph LR
    subgraph "RequestHandling"
        Req["Instance"] --> LM["TemplateLM"]
        LM --> CH["CacheHook"]
    end

    subgraph "ExecutionLayer"
        CH -->|Query| DB[("SqliteCache")]
        DB -->|Miss| Backend["HFLM_or_VLLM"]
        Backend -->|Result| DB
        DB -->|Hit| CH
    end

    CH -->|FinalOutput| FE["FilterEnsemble"]
```
Sources: [lm_eval/api/model.py:25-150](), [lm_eval/api/instance.py:10-38]()

---

## Specialized Abbreviations & Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **HFLM** | Hugging Face Language Model wrapper using `transformers`. | `[lm_eval/models/huggingface.py:62-67]()` |
| **VLLM** | High-throughput serving backend using the `vllm` library. | `[lm_eval/models/vllm_causallms.py:58-60]()` |
| **acc_norm** | Accuracy normalized by target length. | `[lm_eval/api/metrics.py:186-194]()` |
| **fewshot_as_multiturn** | Flag to format few-shot examples as separate chat turns. | `[lm_eval/evaluator.py:76-76]()` |
| **apply_chat_template** | Wraps prompts in model-specific chat templates. | `[lm_eval/api/model.py:113-129]()` |
| **Collator** | Utility to group requests for batching. | `[lm_eval/models/utils.py:34-34]()` |
| **TaskManager** | Central loader and registry for tasks. | `[lm_eval/tasks/manager.py:1-30]()` |
| **GroupConfig** | Configuration schema for task groups. | `[lm_eval/api/group.py:1-40]()` |

Sources: [lm_eval/evaluator.py:55-87](), [lm_eval/api/task.py:51-56](), [lm_eval/models/huggingface.py:62-67](), [lm_eval/api/metrics.py:186-194]()