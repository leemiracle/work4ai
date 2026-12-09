<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 4 Core Components · fetched 2026-11-28 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/parameters.md](docs/en/get_started/parameters.md)
- [docs/zh/get_started/parameters.md](docs/zh/get_started/parameters.md)
- [evalscope/api/sandbox/__init__.py](evalscope/api/sandbox/__init__.py)
- [evalscope/arguments.py](evalscope/arguments.py)
- [evalscope/config.py](evalscope/config.py)
- [evalscope/constants.py](evalscope/constants.py)
- [evalscope/evaluator/evaluator.py](evalscope/evaluator/evaluator.py)
- [evalscope/evaluator/perf_collector.py](evalscope/evaluator/perf_collector.py)
- [evalscope/report/combinator.py](evalscope/report/combinator.py)
- [evalscope/run.py](evalscope/run.py)
- [evalscope/utils/doc_utils/translate_description.py](evalscope/utils/doc_utils/translate_description.py)
- [evalscope/utils/function_utils.py](evalscope/utils/function_utils.py)
- [evalscope/utils/tqdm_utils/progress_tracker.py](evalscope/utils/tqdm_utils/progress_tracker.py)
- [tests/agent/test_sandbox_service.py](tests/agent/test_sandbox_service.py)

</details>



This page provides an overview of the main components that drive evaluation execution in EvalScope. Each component plays a specific role in the evaluation pipeline, from parsing configuration to generating reports.

**Detailed documentation for each component:**
- **[TaskConfig and Configuration](#4.1)** — Comprehensive guide to TaskConfig dataclass, all configuration parameters, validation, and default initialization logic.
- **[DefaultEvaluator](#4.2)** — Main orchestrator class, evaluation lifecycle phases, parallel execution, and hook system.
- **[DataAdapter System](#4.3)** — Abstract DataAdapter interface, DefaultDataAdapter implementation, benchmark registration, and custom adapter creation.
- **[Data Loading Pipeline](#4.4)** — DataLoader hierarchy (Remote/Local/Dict), dataset loading strategies, caching, and sample preprocessing.
- **[Model Integration](#4.5)** — How models are loaded and invoked (local ModelScope/HF, OpenAI-compatible APIs, service endpoints).
- **[Cache Management](#4.6)** — Two-level caching system (predictions and reviews), cache directory structure, use-cache and rerun-review flags.
- **[LLM Judge System](#4.7)** — LLM-as-a-Judge for subjective evaluation, judge strategies (AUTO, LLM, RULE, LLM_RECALL), judge model configuration.
- **[Sandbox Execution](#4.8)** — Sandboxed code execution for code benchmarks, SandboxBackend implementations (Enclave/Volcengine), configuration.

## Core Component Architecture

The evaluation system is organized into several key components that work together to execute evaluations. The following diagram bridges the high-level system concepts with the actual code entities:

**System to Code Entity Mapping**

```mermaid
graph TB
    subgraph "Input & Config"
        CLI["evalscope eval"]
        API["run_task()"]
        Config["TaskConfig"]
        SConfig["SandboxTaskConfig"]
    end
    
    subgraph "Execution Orchestration"
        Evaluator["DefaultEvaluator"]
        Pool["_PoolContext"]
        Work["_WorkItem"]
        Tracker["ProgressTracker"]
    end
    
    subgraph "Benchmark & Logic"
        Adapter["DataAdapter"]
        Judge["LLMJudgeMixin"]
        Sandbox["SandboxMixin"]
        BatchRev["BatchReviewer"]
    end
    
    subgraph "Inference Layer"
        Model["Model"]
        LazyModel["LazyModel"]
        GenConfig["GenerateConfig"]
        Perf["PerfCollector"]
    end
    
    subgraph "Persistence & State"
        Cache["CacheManager"]
        Outputs["OutputsStructure"]
        TaskState["TaskState"]
    end

    CLI --> Config
    API --> Config
    Config --> SConfig
    Config --> Evaluator
    
    Evaluator --> Adapter
    Evaluator --> Model
    Evaluator --> Cache
    Evaluator --> BatchRev
    Evaluator --> Perf
    
    Evaluator -- "updates" --> Tracker
    Evaluator -- "creates" --> Pool
    Pool -- "contains" --> Work
    
    Adapter -- "uses" --> Judge
    Adapter -- "uses" --> Sandbox
    
    Model -- "produces" --> TaskState
    TaskState -- "saved by" --> Cache
    Cache -- "writes to" --> Outputs
```
**Sources:** [evalscope/run.py:19-48](), [evalscope/config.py:114-185](), [evalscope/evaluator/evaluator.py:89-146](), [evalscope/utils/tqdm_utils/progress_tracker.py:14-41]()

## Component Descriptions

### 1. TaskConfig: Central Configuration Object
`TaskConfig` is the central dataclass holding all evaluation parameters, from model IDs to dataset arguments. It supports initialization from CLI arguments or nested dictionaries. [evalscope/config.py:114-123]()

*   **Key Fields**: `model`, `datasets`, `eval_batch_size`, `use_cache`, and `generation_config`. [evalscope/config.py:116-179]()
*   **Sandbox Config**: Uses `SandboxTaskConfig` to manage code execution environments, including engine selection (Docker/Volcengine) and pool size. [evalscope/config.py:81-112]()
*   **Validation**: Uses Pydantic-style validation to ensure parameters like `eval_batch_size` or `limit` are correctly parsed. [evalscope/config.py:7-22]()

**See [TaskConfig and Configuration](#4.1)** for complete parameter reference.

### 2. DefaultEvaluator: Evaluation Orchestrator
The `DefaultEvaluator` coordinates the evaluation lifecycle. It handles loading datasets, flattening all subsets into a **single unified work pool** ([evalscope/evaluator/evaluator.py:148-158]()), and managing the thread pool for inference.

*   **Phase 1 (Collection)**: Gathers `_WorkItem` objects across all subsets via `_collect_work_items`. [evalscope/evaluator/evaluator.py:170-176]()
*   **Phase 2 (Execution)**: Processes the pool using `_run_pool` which invokes `run_in_threads_with_progress`. [evalscope/evaluator/evaluator.py:178-180]()
*   **Phase 3 (Aggregation)**: Aggregates scores per subset and generates the final `Report`. [evalscope/evaluator/evaluator.py:182-190]()
*   **Instrumentation**: Uses `PerfCollector` to gather latency and token usage metrics. [evalscope/evaluator/evaluator.py:145]()

**See [DefaultEvaluator](#4.2)** for details on the execution flow.

### 3. DataAdapter System
The `DataAdapter` defines how a specific benchmark's data is transformed into model prompts and how outputs are scored.
*   **Prompting**: Handles `few_shot_num`, `system_prompt`, and custom templates. [docs/en/get_started/parameters.md:103-107]()
*   **Scoring**: Provides methods to calculate metrics and aggregate results (e.g., `mean`, `pass@k`, `vote@k`). [docs/en/get_started/parameters.md:111]()

**See [DataAdapter System](#4.3)** for the adapter hierarchy.

### 4. Data Loading Pipeline
The system fetches and preprocesses data through a structured loading pipeline.
*   **Sources**: Supports ModelScope, HuggingFace, and local file paths. [evalscope/config.py:139-143]()
*   **Preprocessing**: Handles `limit` (integer count or float fraction), `shuffle`, and `repeats` logic. [evalscope/config.py:145-166]()

**See [Data Loading Pipeline](#4.4)** for details.

### 5. Model Integration Layer
EvalScope uses a `LazyModel` wrapper to defer actual model loading until the first inference call. [evalscope/run.py:141]()
*   **Local Models**: Inference via `llm_ckpt` (transformers) or `text2image` (diffusers). [evalscope/constants.py:77-79]()
*   **API Models**: Supports OpenAI-compatible endpoints, OpenAI Responses API, Anthropic, and LiteLLM. [evalscope/constants.py:82-85]()
*   **Generation**: Controlled by `generation_config`, supporting parameters like `temperature`, `max_tokens`, and `reasoning_effort`. [docs/en/get_started/parameters.md:41-72]()

**See [Model Integration](#4.5)** for model loading patterns.

### 6. Cache and Persistence
The system uses a robust caching mechanism managed by `CacheManager` and `BatchReviewer`.
*   **Predictions**: Saved as `TaskState` objects in the `predictions/` directory. [evalscope/evaluator/evaluator.py:52-54]()
*   **Reviews**: Saved as scores in the `reviews/` directory. [evalscope/evaluator/evaluator.py:131-142]()
*   **OutputsStructure**: Manages the filesystem hierarchy for logs, reports, and configs. [evalscope/run.py:74-89]()

**See [Cache Management](#4.6)** for cache management.

## Evaluation Sequence Flow

The following sequence diagram illustrates the interaction between core code entities during an evaluation run via `run_task`.

```mermaid
sequenceDiagram
    participant U as User
    participant R as run_task()
    participant C as TaskConfig
    participant E as DefaultEvaluator
    participant M as LazyModel
    participant A as DataAdapter
    participant CM as CacheManager
    participant PT as ProgressTracker

    U->>R: calls with config dict
    R->>C: parse_task_config()
    C-->>R: TaskConfig instance
    R->>PT: make_tracker(enabled, ...)
    R->>M: init LazyModel(task_config)
    R->>A: get_benchmark(dataset_name)
    R->>E: init DefaultEvaluator(benchmark, model, ...)
    
    E->>A: load_dataset()
    A-->>E: DatasetDict
    
    E->>CM: load cached results
    CM-->>E: context (_PoolContext)
    
    Note over E,M: Unified Pool Execution (_run_pool)
    E->>M: predict(sample)
    M-->>E: ModelOutput
    E->>PT: update(1)
    E->>CM: save TaskState (JSONL)
    
    E->>A: calculate_metrics(TaskState)
    A-->>E: SampleScore
    E->>CM: save SampleScore (JSONL)
    
    E->>A: aggregate_scores()
    A-->>E: Report
    E-->>R: res_dict
    R-->>U: Final Results
```
**Sources:** [evalscope/run.py:19-167](), [evalscope/evaluator/evaluator.py:147-195](), [evalscope/utils/tqdm_utils/progress_tracker.py:94-104]()

## Summary Table of Core Entities

| Code Entity | Purpose | File Path |
| :--- | :--- | :--- |
| `TaskConfig` | Central parameters & validation | [evalscope/config.py:114]() |
| `DefaultEvaluator` | Orchestrates inference and scoring | [evalscope/evaluator/evaluator.py:89]() |
| `LazyModel` | Manages deferred model initialization | [evalscope/run.py:141]() |
| `DataAdapter` | Benchmark-specific logic interface | [evalscope/evaluator/evaluator.py:28]() |
| `ProgressTracker` | File-backed progress reporting | [evalscope/utils/tqdm_utils/progress_tracker.py:14]() |
| `CacheManager` | Manages persistence of states/scores | [evalscope/evaluator/evaluator.py:17]() |

**Sources:** [evalscope/config.py:114](), [evalscope/evaluator/evaluator.py:89](), [evalscope/run.py:141](), [evalscope/utils/tqdm_utils/progress_tracker.py:14](), [evalscope/evaluator/evaluator.py:17-28]()

---

