<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 3 System Architecture · fetched 2026-11-28 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/benchmarks/trivia_qa.md](docs/en/benchmarks/trivia_qa.md)
- [docs/en/get_started/parameters.md](docs/en/get_started/parameters.md)
- [docs/zh/benchmarks/trivia_qa.md](docs/zh/benchmarks/trivia_qa.md)
- [docs/zh/get_started/parameters.md](docs/zh/get_started/parameters.md)
- [evalscope/api/benchmark/adapters/default_data_adapter.py](evalscope/api/benchmark/adapters/default_data_adapter.py)
- [evalscope/api/benchmark/benchmark.py](evalscope/api/benchmark/benchmark.py)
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



This document describes the overall architecture of EvalScope, explaining how the major components interact to orchestrate model evaluation tasks. The architecture follows a three-layer design pattern that separates user input, core evaluation logic, and output generation.

For detailed information about specific components, refer to:
- Configuration parameters: [docs/en/get_started/parameters.md:1-118]()
- Core component details: [evalscope/evaluator/evaluator.py:1-146]()
- Python API usage: [evalscope/run.py:1-45]()

## Overview

EvalScope employs a **three-layer architecture** that cleanly separates concerns:

1. **Input Layer**: Accepts configuration from CLI, Python API, or configuration files.
2. **Core Execution Layer**: Orchestrates evaluation through adapters, models, and metrics.
3. **Output Layer**: Generates reports, visualizations, and cached results.

The system is designed around a central configuration object (`TaskConfig`) that flows through all components, enabling features like resumable evaluations and result caching.

```mermaid
graph TB
    subgraph InputLayer["Input Layer"]
        CLI["evalscope eval<br/>(evalscope/arguments.py)"]
        PythonAPI["run_task()<br/>(evalscope/run.py)"]
        ConfigFile["YAML/JSON<br/>Config Files"]
    end
    
    subgraph CoreLayer["Core Execution Layer"]
        TaskConfig["TaskConfig<br/>(evalscope/config.py)"]
        Evaluator["DefaultEvaluator<br/>(evalscope/evaluator/evaluator.py)"]
        DataAdapter["DataAdapter<br/>(evalscope/api/benchmark/benchmark.py)"]
        Model["LazyModel / ModelAPI<br/>(evalscope/api/model/)"]
        CacheManager["CacheManager<br/>(evalscope/api/evaluator/cache.py)"]
    end
    
    subgraph OutputLayer["Output Layer"]
        Reports["Report<br/>(evalscope/report/)"]
        Cache["predictions/<br/>reviews/"]
        Visualizers["evalscope app<br/>(evalscope/service/)"]
    end
    
    CLI --> TaskConfig
    PythonAPI --> TaskConfig
    ConfigFile --> TaskConfig
    
    TaskConfig --> Evaluator
    Evaluator --> DataAdapter
    Evaluator --> Model
    Evaluator --> CacheManager
    
    Evaluator --> Reports
    CacheManager --> Cache
    Reports --> Visualizers
```

**Three-Layer Architecture Overview**

Sources: [evalscope/config.py:114-211](), [evalscope/evaluator/evaluator.py:89-146](), [evalscope/run.py:19-48]()

## Central Configuration: TaskConfig

The `TaskConfig` class serves as the single source of truth for all evaluation parameters. It is initialized early in the execution pipeline and passed to all components that require configuration data.

| Configuration Category | Key Parameters | Description |
|----------------------|----------------|-------------|
| **Model** | `model`, `model_id`, `model_args` | Model identification and loading parameters [evalscope/config.py:116-123]() |
| **Datasets** | `datasets`, `dataset_args`, `dataset_dir` | Dataset selection and loading configuration [evalscope/config.py:133-144]() |
| **Generation** | `generation_config` | Model inference parameters (temperature, max_tokens, etc.) [evalscope/config.py:149-150]() |
| **Evaluation** | `eval_type`, `eval_backend`, `eval_batch_size` | Evaluation strategy and parallelism [evalscope/config.py:153-174]() |
| **Caching** | `use_cache`, `rerun_review`, `work_dir` | Result persistence and reuse [evalscope/config.py:177-188]() |
| **Agent** | `agent_config` | Native or external agent evaluation mode [evalscope/config.py:29-32]() |
| **Sandbox** | `sandbox` | `SandboxTaskConfig` for isolated code execution [evalscope/config.py:81-111]() |

The `TaskConfig` object is typically parsed from user input via `parse_task_config` [evalscope/config.py:25]() and validated using Pydantic fields.

Sources: [evalscope/config.py:114-250](), [evalscope/arguments.py:43-112]()

## Evaluation Orchestration: DefaultEvaluator

The `DefaultEvaluator` implements the core evaluation loop. It handles the complete pipeline from loading datasets to generating reports.

```mermaid
graph TB
    subgraph EvaluatorComponents["DefaultEvaluator Components"]
        Evaluator["DefaultEvaluator<br/>(evalscope/evaluator/evaluator.py:89)"]
        
        Benchmark["benchmark: DataAdapter"]
        Model["model: Model"]
        Outputs["outputs: OutputsStructure"]
        TaskCfg["task_config: TaskConfig"]
        Cache["cache_manager: CacheManager"]
        Reviewer["batch_reviewer: BatchReviewer"]
        
        Evaluator --> Benchmark
        Evaluator --> Model
        Evaluator --> Outputs
        Evaluator --> TaskCfg
        Evaluator --> Cache
        Evaluator --> Reviewer
    end
    
    subgraph ExecutionFlow["Evaluation Lifecycle"]
        Eval["eval()<br/>(evalscope/evaluator/evaluator.py:147)"]
        CollectItems["_collect_work_items()<br/>(evalscope/evaluator/evaluator.py:204)"]
        RunPool["_run_pool()<br/>(evalscope/evaluator/evaluator.py:255)"]
        AggScores["_aggregate_scores()<br/>(evalscope/evaluator/evaluator.py:313)"]
        
        Eval --> CollectItems
        CollectItems --> RunPool
        RunPool --> AggScores
    end
```

**Evaluator Component Structure**

### Evaluation Pipeline Phases

The evaluation process in `DefaultEvaluator.eval()` follows these steps:

**Phase 1: Dataset Loading**
- `self.benchmark.load_dataset()` retrieves the data [evalscope/evaluator/evaluator.py:161]().
- Subsets are identified and logged [evalscope/evaluator/evaluator.py:167-168]().

**Phase 2: Unified Work Pool Construction**
- `_collect_work_items()` flattens all subsets into a single pool of `_WorkItem` objects [evalscope/evaluator/evaluator.py:171]().
- This phase checks the `CacheManager` to skip already processed samples [evalscope/evaluator/evaluator.py:131-135]().

**Phase 3: Execution (`_run_pool`)**
- Uses `run_in_threads_with_progress` to execute predictions and reviews in parallel [evalscope/evaluator/evaluator.py:24]().
- The number of concurrent threads is controlled by `eval_batch_size` [evalscope/config.py:168-174]().
- For each item, it performs prediction and metric calculation [evalscope/evaluator/evaluator.py:179]().

**Phase 4: Score Aggregation and Reporting**
- Aggregates sample-level scores into subset-level metrics [evalscope/evaluator/evaluator.py:183]().
- Generates a final `Report` and writes it to the output directory [evalscope/evaluator/evaluator.py:185-186]().

Sources: [evalscope/evaluator/evaluator.py:89-196](), [evalscope/evaluator/evaluator.py:204-350]()

## Dataset Loading and Processing Pipeline

The dataset system uses a hierarchical loader pattern to support various sources (ModelScope, HuggingFace, local files).

```mermaid
graph TB
    subgraph LoaderLayer["DataLoader Hierarchy"]
        DataLoader["DataLoader<br/>(evalscope/api/dataset/loader.py)"]
        RemoteLoader["RemoteDataLoader<br/>(evalscope/api/dataset/loader.py)"]
        LocalLoader["LocalDataLoader<br/>(evalscope/api/dataset/loader.py)"]
        
        DataLoader -.-> RemoteLoader
        DataLoader -.-> LocalLoader
    end
    
    subgraph DataSources["Data Sources"]
        MS["ModelScope Hub"]
        HF["HuggingFace Hub"]
        JSONL["Local .jsonl"]
        CSV["Local .csv"]
        
        MS --> RemoteLoader
        HF --> RemoteLoader
        JSONL --> LocalLoader
        CSV --> LocalLoader
    end
    
    subgraph Output["Dataset Output"]
        MemoryDataset["DatasetDict<br/>(evalscope/api/dataset/dataset.py)"]
        RemoteLoader --> MemoryDataset
        LocalLoader --> MemoryDataset
    end
```

**Dataset Loading Architecture**

### Key Data Components
- **DataLoader**: Abstract base defining the `load()` interface [evalscope/api/dataset/loader.py]().
- **RemoteDataLoader**: Handles downloading from hubs and disk caching [evalscope/api/dataset/loader.py]().
- **LocalDataLoader**: Parses local files (JSONL, CSV, TSV) [evalscope/api/dataset/loader.py]().
- **DataAdapter**: Bridges the raw dataset records to the `Sample` format. The `DefaultDataAdapter` provides a standard pipeline for prompt formatting and few-shot loading [evalscope/api/benchmark/adapters/default_data_adapter.py:22-44]().

Sources: [evalscope/api/benchmark/adapters/default_data_adapter.py:51-121](), [evalscope/api/benchmark/benchmark.py:77-80]()

## Model Integration Layer

EvalScope abstracts model interaction via the `Model` and `ModelAPI` classes, managed through a `LazyModel` wrapper to delay resource allocation.

| Component | Role | File Path |
|-----------|------|-----------|
| `LazyModel` | Defers model loading until the first inference call. | [evalscope/run.py:141]() |
| `ModelAPI` | Handles OpenAI-compatible, Anthropic, and LiteLLM services. | [evalscope/api/model/model.py]() |
| `GenerateConfig` | Unified dataclass for sampling parameters (temperature, max_tokens, etc.). | [evalscope/api/model/generate_config.py]() |
| `ModelTask` | Defines the task type (e.g., `TEXT_GENERATION`, `IMAGE_GENERATION`). | [evalscope/constants.py:122-125]() |

### Inference Data Flow
1. `DefaultEvaluator` calls model prediction through the `DataAdapter.run_inference()` [evalscope/api/benchmark/benchmark.py:81]().
2. The model applies the `chat_template` if it's a local checkpoint [evalscope/config.py:129-130]().
3. Requests are sent to the backend (Transformers, OpenAI API, etc.).
4. Performance metrics (TTFT, latency, token usage) are collected by `PerfCollector` [evalscope/evaluator/evaluator.py:145]().

Sources: [evalscope/run.py:130-153](), [evalscope/evaluator/evaluator.py:107-146]()

## Output and Cache Structure

EvalScope uses a structured directory for all outputs, managed by the `OutputsStructure` class.

```
outputs/{timestamp}/
├── configs/
│   └── task_config.yaml              # Saved TaskConfig [evalscope/run.py:160]()
├── logs/
│   └── eval_log.log                  # Execution logs [evalscope/run.py:34]()
├── predictions/
│   └── {model_id}/
│       └── {benchmark}.jsonl         # Inference results [evalscope/evaluator/evaluator.py:79]()
├── reviews/
│   └── {model_id}/
│       └── {benchmark}.jsonl         # Metric scores [evalscope/evaluator/evaluator.py:138]()
└── reports/
    └── {model_id}/
        └── {benchmark}.json          # Detailed metrics [evalscope/report/combinator.py:39-56]()
```

### Cache Logic
- **`use_cache`**: If set, the `work_dir` is pointed to the specified directory to resume tasks [evalscope/run.py:68-70]().
- **`rerun_review`**: If true, the system reuses predictions but forces re-scoring [evalscope/config.py:181-184]().

Sources: [evalscope/run.py:63-89](), [evalscope/config.py:177-188](), [evalscope/evaluator/evaluator.py:131-142]()

## Backend System Architecture

EvalScope supports multiple pluggable backends. The `Native` backend is the default, but others can be selected via `eval_backend`.

| Backend | Manager Class | Description |
|---------|---------------|-------------|
| **Native** | `DefaultEvaluator` | Built-in logic for LLM, VLM, and Code tasks [evalscope/run.py:39](). |
| **OpenCompass** | `OpenCompassBackendManager` | Integration with OpenCompass framework [evalscope/run.py:115](). |
| **VLMEvalKit** | `VLMEvalKitBackendManager` | Integration with VLMEvalKit for vision-language models [evalscope/run.py:119](). |
| **RAGEval** | `RAGEvalBackendManager` | Evaluation for RAG pipelines and MTEB [evalscope/run.py:123](). |

Backend selection is handled by `get_backend_manager_class` in the runtime layer [evalscope/run.py:111-127]().

Sources: [evalscope/run.py:92-127](), [evalscope/constants.py:96-101]()

---

