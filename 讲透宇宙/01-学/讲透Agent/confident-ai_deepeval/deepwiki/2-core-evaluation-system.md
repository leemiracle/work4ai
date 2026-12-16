<!-- source: DeepWiki mcp.deepwiki.com · repo confident-ai/deepeval · page 2 Core Evaluation System · fetched 2026-11-13 -->

# Core Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/cli/inspect.py](deepeval/cli/inspect.py)
- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/__init__.py](deepeval/evaluate/__init__.py)
- [deepeval/evaluate/configs.py](deepeval/evaluate/configs.py)
- [deepeval/evaluate/console_report.py](deepeval/evaluate/console_report.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/inspect_prompt.py](deepeval/evaluate/inspect_prompt.py)
- [deepeval/evaluate/local_store.py](deepeval/evaluate/local_store.py)
- [deepeval/evaluate/types.py](deepeval/evaluate/types.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/inspect/__init__.py](deepeval/inspect/__init__.py)
- [deepeval/inspect/__main__.py](deepeval/inspect/__main__.py)
- [deepeval/inspect/app.py](deepeval/inspect/app.py)
- [deepeval/inspect/fixtures/test_run_sample.json](deepeval/inspect/fixtures/test_run_sample.json)
- [deepeval/inspect/loader.py](deepeval/inspect/loader.py)
- [deepeval/inspect/styles.tcss](deepeval/inspect/styles.tcss)
- [deepeval/inspect/widgets/_styling.py](deepeval/inspect/widgets/_styling.py)
- [deepeval/inspect/widgets/details.py](deepeval/inspect/widgets/details.py)
- [deepeval/inspect/widgets/span_tree.py](deepeval/inspect/widgets/span_tree.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/utils.py](deepeval/utils.py)
- [tests/test_core/test_evaluation/test_console_report.py](tests/test_core/test_evaluation/test_console_report.py)

</details>



## Purpose and Scope

The Core Evaluation System is the central orchestration layer of DeepEval that executes metrics against test cases, manages test run state, and persists results. It coordinates the evaluation lifecycle from initialization through metric execution to final result storage. This document covers the execution engine, test run management, and result persistence mechanisms.

For detailed information about test case structures and validation, see [Test Cases and Data Structures](#2.1). For metric execution specifics, see [Evaluation Execution](#2.2). For test run lifecycle management, see [Test Run Management](#2.3). For caching mechanisms, see [Caching System](#2.4).

---

## Architecture Overview

The evaluation system follows a layered architecture where entry points (CLI, API, direct function calls) feed into the execution engine, which coordinates metrics evaluation, manages test run state, and handles persistence.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["deepeval test run"]
        EvalFunc["evaluate()<br/>deepeval/evaluate/evaluate.py:157"]
        AssertFunc["assert_test()<br/>deepeval/evaluate/evaluate.py:66"]
    end
    
    subgraph "Execution Engine"
        ExecuteTC["execute_test_cases()<br/>deepeval/evaluate/execute.py"]
        AExecuteTC["a_execute_test_cases()<br/>deepeval/evaluate/execute.py"]
        ExecuteMetric["_execute_metric()<br/>deepeval/evaluate/execute.py"]
    end
    
    subgraph "Test Run Management"
        TRM["TestRunManager<br/>deepeval/test_run/test_run.py:435"]
        TR["TestRun<br/>deepeval/test_run/test_run.py:143"]
        CreateRun["create_test_run()"]
        UpdateRun["update_test_run()"]
        WrapUpRun["wrap_up_test_run()"]
    end
    
    subgraph "Caching Layer"
        CacheManager["TestRunCacheManager<br/>deepeval/test_run/cache.py:105"]
        CachedRun["CachedTestRun<br/>deepeval/test_run/cache.py:79"]
        CacheGet["get_cached_test_case()"]
        CachePut["cache_test_case()"]
    end
    
    subgraph "Persistence"
        TempFile["TEMP_FILE_PATH<br/>deepeval/test_run/test_run.py:59"]
        FinalFile["LATEST_TEST_RUN_FILE_PATH<br/>deepeval/test_run/test_run.py:60"]
        TempCache["TEMP_CACHE_FILE_NAME<br/>deepeval/test_run/cache.py:35"]
        PermanentCache["CACHE_FILE_NAME<br/>deepeval/test_run/cache.py:34"]
        ConfidentAPI["Api<br/>deepeval/confident/api.py"]
    end
    
    EvalFunc --> ExecuteTC
    EvalFunc --> AExecuteTC
    AssertFunc --> ExecuteTC
    AssertFunc --> AExecuteTC
    
    ExecuteTC --> TRM
    AExecuteTC --> TRM
    ExecuteTC --> ExecuteMetric
    
    TRM --> TR
    TRM --> CreateRun
    TRM --> UpdateRun
    TRM --> WrapUpRun
    
    CacheManager --> CachedRun
    CacheManager --> CacheGet
    CacheManager --> CachePut
    
    CreateRun --> TempFile
    UpdateRun --> TempFile
    WrapUpRun --> FinalFile
    WrapUpRun --> ConfidentAPI
    
    CachePut --> TempCache
    CachePut --> PermanentCache
```

**Sources**: [deepeval/evaluate/evaluate.py:66-212](), [deepeval/test_run/test_run.py:59-168](), [deepeval/test_run/test_run.py:435-941](), [deepeval/test_run/cache.py:34-105]()

---

## Execution Modes

DeepEval supports multiple execution modes to accommodate different use cases and performance requirements.

### Synchronous vs Asynchronous Execution

| Mode | Entry Function | Use Case | Concurrency |
|------|---------------|----------|-------------|
| Synchronous | `execute_test_cases()` | Sequential evaluation, debugging | Single-threaded |
| Asynchronous | `a_execute_test_cases()` | Parallel evaluation, production | Configurable via `AsyncConfig` |

The async mode uses `asyncio` to execute test cases in parallel, often utilized by `evaluate()` when `run_async` is enabled in `AsyncConfig` [deepeval/evaluate/evaluate.py:200-212]().

### Evaluation Types

**LLM Test Cases**: Evaluates single-turn interactions using `LLMTestCase` [deepeval/test_case/llm_test_case.py:202-230]().
- Entry: `evaluate()` with a list of `LLMTestCase` objects.
- Flow: Input → Metric execution → Result aggregation.

**Conversational Test Cases**: Evaluates multi-turn interactions using `ConversationalTestCase` [deepeval/test_case/conversational_test_case.py:173-195]().
- Entry: `evaluate()` with a list of `ConversationalTestCase` objects.
- Flow: Sequence of `Turn` objects → Metric execution on specific turns or full conversation.

**Sources**: [deepeval/evaluate/evaluate.py:157-182](), [deepeval/test_case/llm_test_case.py:202-230](), [deepeval/test_case/conversational_test_case.py:173-195]()

---

## Test Run Lifecycle

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Created: "create_test_run()"
    Created --> Executing: "execute_test_cases()"
    Executing --> Executing: "update_test_run()"
    Executing --> Finalizing: "All test cases complete"
    Finalizing --> Persisted: "wrap_up_test_run()"
    Persisted --> [*]
    
    note right of Created
        TestRun initialized
        Saved to TEMP_FILE_PATH
    end note
    
    note right of Executing
        For each test case:
        1. Check cache
        2. Execute metrics
        3. Update TestRun
        4. Save to disk
    end note
    
    note right of Finalizing
        1. Aggregate scores
        2. Calculate pass/fail counts
    end note
    
    note right of Persisted
        Saved to:
        - LATEST_TEST_RUN_FILE_PATH
        - Confident AI (if configured)
    end note
```

### Creation and Update

The `TestRunManager` manages the lifecycle. `create_test_run()` initializes the `TestRun` [deepeval/test_run/test_run.py:451-471](). During execution, `update_test_run()` is called after each test case to append results to the `test_cases` or `conversational_test_cases` lists [deepeval/test_run/test_run.py:538-589]().

### Finalization

The `wrap_up_test_run()` method aggregates final results, calculates `test_passed` and `test_failed` counts, and handles persistence to disk and the cloud [deepeval/test_run/test_run.py:787-941]().

**Sources**: [deepeval/test_run/test_run.py:435-941]()

---

## Result Aggregation and Storage

### In-Memory State Management

The `TestRun` object accumulates all evaluation data [deepeval/test_run/test_run.py:143-168]():

- `test_cases`: List of `LLMApiTestCase` [deepeval/test_run/api.py:9-52]().
- `conversational_test_cases`: List of `ConversationalApiTestCase` [deepeval/test_run/api.py:108-126]().
- `metrics_scores`: Aggregated metric statistics [deepeval/test_run/test_run.py:83-88]().
- `evaluation_cost`: Cumulative cost across all metrics [deepeval/test_run/test_run.py:166]().

### Persistence Strategy

DeepEval uses several files for storage in the `.deepeval` directory:

| File | Purpose |
|------|---------|
| `TEMP_FILE_PATH` | Stores intermediate results during a run [deepeval/test_run/test_run.py:59](). |
| `LATEST_TEST_RUN_FILE_PATH` | Stores the final summary of the most recent run [deepeval/test_run/test_run.py:60](). |
| `CACHE_FILE_NAME` | Stores cached metric results to avoid re-evaluation [deepeval/test_run/cache.py:34](). |

### Cloud Synchronization

If configured, `send_test_run()` pushes the completed `TestRun` to Confident AI using the `Api` class [deepeval/test_run/test_run.py:943-1055]().

**Sources**: [deepeval/test_run/test_run.py:59-168](), [deepeval/test_run/cache.py:34-40](), [deepeval/test_run/api.py:9-126]()

---

## Key Classes and Entry Points

### Evaluation Logic

| Entity | Role | Location |
|----------|---------|----------|
| `evaluate()` | Main entry point for running multiple test cases | [deepeval/evaluate/evaluate.py:157]() |
| `assert_test()` | Entry point for single test case assertions | [deepeval/evaluate/evaluate.py:66]() |
| `TestRunManager` | Orchestrates the creation and updating of test runs | [deepeval/test_run/test_run.py:435]() |
| `TestRun` | Pydantic model representing the evaluation state | [deepeval/test_run/test_run.py:143]() |
| `TestRunCacheManager` | Manages reading/writing metric results to cache | [deepeval/test_run/cache.py:105]() |

### Data Transfer Objects (API Space)

| Class | Description | Location |
|-------|-------------|----------|
| `LLMApiTestCase` | Serialized version of `LLMTestCase` for persistence | [deepeval/test_run/api.py:9]() |
| `ConversationalApiTestCase` | Serialized version of `ConversationalTestCase` | [deepeval/test_run/api.py:108]() |
| `MetricData` | Contains score, reason, and metadata for a metric | [deepeval/test_run/api.py:5]() |

**Sources**: [deepeval/evaluate/evaluate.py:66-212](), [deepeval/test_run/test_run.py:143-435](), [deepeval/test_run/api.py:5-108](), [deepeval/test_run/cache.py:105]()

---

