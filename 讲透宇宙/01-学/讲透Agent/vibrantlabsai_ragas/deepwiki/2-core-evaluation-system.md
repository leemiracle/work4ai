<!-- source: DeepWiki mcp.deepwiki.com · repo vibrantlabsai/ragas · page 2 Core Evaluation System · fetched 2026-11-13 -->

# Core Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ragas/evaluation.py](src/ragas/evaluation.py)
- [src/ragas/metrics/__init__.py](src/ragas/metrics/__init__.py)
- [src/ragas/metrics/base.py](src/ragas/metrics/base.py)
- [src/ragas/utils.py](src/ragas/utils.py)
- [tests/benchmarks/benchmark_eval.py](tests/benchmarks/benchmark_eval.py)

</details>



This page covers the top-level evaluation subsystem in Ragas: how `evaluate()` and `aevaluate()` accept a dataset and a list of metrics, orchestrate LLM and embedding initialization, dispatch scoring jobs concurrently, and aggregate results into an `EvaluationResult`.

Related pages:
- For the detailed mechanics of the `Executor` and async concurrency, see [Executor and Parallelization](#2.2).
- For `RunConfig` and retry behavior, see [Runtime Configuration](#2.3).
- For dataset column validation logic, see [Dataset Validation](#2.4).
- For metric base classes and scoring interfaces, see [Metric Base Classes](#4.1).
- For `EvaluationResult` and cost tracking, see [Evaluation Results and Cost Tracking](#3.4).

---

## Overview

The entry point to Ragas evaluation is the `evaluate()` function (and its async counterpart `aevaluate()`), both defined in [src/ragas/evaluation.py](). They are responsible for:

1. Normalizing the dataset into an `EvaluationDataset`
2. Validating that the dataset has the columns required by each metric
3. Auto-initializing LLMs and embedding models on metrics that need them
4. Submitting per-sample, per-metric scoring jobs to an `Executor`
5. Collecting scores into an `EvaluationResult`

> **Deprecation note:** As of the current codebase, both `evaluate()` and `aevaluate()` emit a `DeprecationWarning` directing users to the `@experiment` decorator. The underlying logic described here remains the authoritative implementation. [src/ragas/evaluation.py:447-453]()

---

## High-Level Data Flow

**Diagram: Evaluation pipeline — functions to code entities**

```mermaid
flowchart TD
    user["User calls evaluate() / aevaluate()"]
    remapCols["remap_column_names()"]
    convertV1["convert_v1_to_v2_dataset()"]
    fromList["EvaluationDataset.from_list()"]
    validateCols["validate_required_columns()"]
    validateMetrics["validate_supported_metrics()"]
    wrapLLM["LangchainLLMWrapper / llm_factory()"]
    wrapEmbed["LangchainEmbeddingsWrapper / embedding_factory()"]
    metricInit["metric.init(run_config)"]
    executor["Executor"]
    submitSingle["executor.submit(metric.single_turn_ascore, ...)"]
    submitMulti["executor.submit(metric.multi_turn_ascore, ...)"]
    aresults["executor.aresults()"]
    buildResult["EvaluationResult(scores, dataset, ...)"]

    user --> remapCols
    remapCols --> convertV1
    convertV1 --> fromList
    fromList --> validateCols
    validateCols --> validateMetrics
    validateMetrics --> wrapLLM
    wrapLLM --> wrapEmbed
    wrapEmbed --> metricInit
    metricInit --> executor
    executor --> submitSingle
    executor --> submitMulti
    submitSingle --> aresults
    submitMulti --> aresults
    aresults --> buildResult
```

Sources: [src/ragas/evaluation.py:112-345]()

---

## `evaluate()` vs `aevaluate()`

| Function | Location | Async? | Event loop strategy |
|---|---|---|---|
| `evaluate()` | [src/ragas/evaluation.py:349-484]() | No (sync wrapper) | Uses `nest_asyncio` by default; can opt out via `allow_nest_asyncio=False` |
| `aevaluate()` | [src/ragas/evaluation.py:59-345]() | Yes (core impl) | Caller is responsible for running the event loop |

`evaluate()` is a thin wrapper. It constructs an `_async_wrapper` coroutine that calls `aevaluate()`, then runs it synchronously via either `asyncio.run()` or `ragas.async_utils.run()` (which applies `nest_asyncio` for Jupyter notebook compatibility).

[src/ragas/evaluation.py:455-484]()

All business logic lives in `aevaluate()`. The sections below describe its stages.

---

## Stage 1: Dataset Normalization

If the caller passes a HuggingFace `Dataset` (instead of an `EvaluationDataset`), the pipeline:

1. Applies any `column_map` renames via `remap_column_names()`.
2. Converts v1 column names (`question`, `contexts`, `answer`, `ground_truth`) to v2 names (`user_input`, `retrieved_contexts`, `response`, `reference`) via `convert_v1_to_v2_dataset()`.
3. Wraps the result in an `EvaluationDataset` via `EvaluationDataset.from_list()`.

[src/ragas/evaluation.py:146-155]()

For details on `EvaluationDataset` structure, see [Dataset Structure](#3.1).

---

## Stage 2: Validation

Two validation functions are called after normalization:

- `validate_required_columns(dataset, metrics)` — checks that the dataset provides all columns each metric declares as required.
- `validate_supported_metrics(dataset, metrics)` — checks that the metric type (single-turn vs. multi-turn) is compatible with the dataset's sample type.

[src/ragas/evaluation.py:153-155]()

Both raise `ValueError` on failure. For full details, see [Dataset Validation](#2.4).

---

## Stage 3: LLM and Embedding Initialization

**Diagram: Metric initialization — class relationships**

```mermaid
flowchart LR
    MetricWithLLM["MetricWithLLM\n(metric.llm)"]
    MetricWithEmbeddings["MetricWithEmbeddings\n(metric.embeddings)"]
    llm_factory["llm_factory('gpt-4o-mini', client=OpenAI())"]
    embedding_factory["embedding_factory(provider, client)"]
    LangchainLLMWrapper["LangchainLLMWrapper"]
    LangchainEmbeddingsWrapper["LangchainEmbeddingsWrapper"]
    metricInit["metric.init(run_config)"]

    MetricWithLLM -->|"if llm is None"| llm_factory
    MetricWithLLM -->|"if LangchainLLM"| LangchainLLMWrapper
    MetricWithEmbeddings -->|"if embeddings is None"| embedding_factory
    MetricWithEmbeddings -->|"if LangchainEmbeddings"| LangchainEmbeddingsWrapper
    llm_factory --> metricInit
    embedding_factory --> metricInit
```

Sources: [src/ragas/evaluation.py:157-200]()

For each metric in the list:
- If the metric is a `MetricWithLLM` and its `llm` attribute is `None`, the pipeline assigns a shared LLM. If no LLM was passed by the caller, it creates a default `gpt-4o-mini` client using `llm_factory()`.
- If the metric is a `MetricWithEmbeddings` and its `embeddings` attribute is `None`, it infers the embedding provider from the LLM via `_infer_embedding_provider_from_llm()` and calls `embedding_factory()`.
- `metric.init(run_config)` is called unconditionally to propagate the `RunConfig` (timeouts, retry settings) into the LLM and embedding clients.

The system tracks which metrics had their `llm` or `embeddings` set automatically (via `llm_changed` and `embeddings_changed` index lists) so they can be reset to `None` in the `finally` block after evaluation completes. This prevents the shared LLM object from persisting on metric instances between calls.

[src/ragas/evaluation.py:163-200](), [src/ragas/evaluation.py:329-338]()

---

## Stage 4: Callback Setup

Before submitting any jobs, `aevaluate()` sets up two categories of callbacks:

| Callback | Class | Purpose |
|---|---|---|
| Always present | `RagasTracer` | Records per-row and per-metric traces into `ragas_traces` |
| Optional | `CostCallbackHandler` | Parses token usage from LLM responses if `token_usage_parser` was provided |

Both are stored in a `ragas_callbacks` dict and appended to the caller-supplied `callbacks` list (or `BaseCallbackManager`).

A top-level callback group named after `experiment_name` (or `"ragas evaluation"`) is opened with `new_group()`. For each row in the dataset, a child group named `"row {i}"` is opened. These groups form a tree that observability integrations can consume.

[src/ragas/evaluation.py:213-252]()

---

## Stage 5: Job Submission

`aevaluate()` iterates over the dataset samples and submits one scoring coroutine per (sample, metric) pair to the `Executor`.

```mermaid
flowchart TD
    dataset["EvaluationDataset"]
    sampleType{"sample_type?"}
    SingleTurnSample["SingleTurnSample"]
    MultiTurnSample["MultiTurnSample"]
    singleMetric["SingleTurnMetric.single_turn_ascore(sample, callbacks)"]
    multiMetric["MultiTurnMetric.multi_turn_ascore(sample, callbacks)"]
    executor["Executor.submit(coroutine, name, timeout)"]

    dataset --> sampleType
    sampleType -->|"== SingleTurnSample"| SingleTurnSample
    sampleType -->|"== MultiTurnSample"| MultiTurnSample
    SingleTurnSample --> singleMetric
    MultiTurnSample --> multiMetric
    singleMetric --> executor
    multiMetric --> executor
```

Sources: [src/ragas/evaluation.py:243-278]()

The dataset's sample type is determined once by `dataset.get_sample_type()`. Only metrics that implement the matching interface (`SingleTurnMetric` or `MultiTurnMetric`) are submitted for each sample. The `timeout` comes from `run_config.timeout`.

Jobs are named `"{metric.name}-{i}"` for progress tracking. For the `Executor` internals, see [Executor and Parallelization](#2.2).

---

## Stage 6: Result Collection and Aggregation

After all jobs are submitted, `aevaluate()` awaits `executor.aresults()`. Results are returned as a flat list ordered by `(sample_index * num_metrics + metric_index)`.

```python
# Conceptual mapping of flat results back to scores dicts
for i, _ in enumerate(dataset):
    s = {}
    for j, m in enumerate(metrics):
        s[key] = results[len(metrics) * i + j]
    scores.append(s)
```

[src/ragas/evaluation.py:292-304]()

Metrics implementing the `ModeMetric` protocol get a key formatted as `"{name}(mode={mode})"` instead of just `name`.

The final `EvaluationResult` is constructed with:
- `scores` — list of `{metric_name: score}` dicts, one per sample
- `dataset` — the original `EvaluationDataset`
- `binary_columns` — names of `AspectCritic` metrics (for binary display)
- `cost_cb` — the `CostCallbackHandler` instance if present
- `ragas_traces` — the `RagasTracer.traces` dict

[src/ragas/evaluation.py:315-328]()

For the `EvaluationResult` API, see [Evaluation Results and Cost Tracking](#3.4).

---

## Default Metrics

If `metrics=None`, `aevaluate()` falls back to four standard RAG metrics:

| Metric | Import |
|---|---|
| `answer_relevancy` | `ragas.metrics._answer_relevance` |
| `context_precision` | `ragas.metrics._context_precision` |
| `faithfulness` | `ragas.metrics._faithfulness` |
| `context_recall` | `ragas.metrics._context_recall` |

[src/ragas/evaluation.py:138-144]()

---

## `evaluate()` Function Signature

```
evaluate(
    dataset,                    # Dataset | EvaluationDataset
    metrics=None,               # list[Metric] | None
    llm=None,                   # BaseRagasLLM | LangchainLLM | None
    embeddings=None,            # BaseRagasEmbeddings | BaseRagasEmbedding | LangchainEmbeddings | None
    experiment_name=None,       # str | None
    callbacks=None,             # Callbacks | None
    run_config=None,            # RunConfig | None
    token_usage_parser=None,    # TokenUsageParser | None
    raise_exceptions=False,     # bool
    column_map=None,            # dict[str, str] | None
    show_progress=True,         # bool
    batch_size=None,            # int | None
    return_executor=False,      # bool — return Executor instead of blocking
    allow_nest_asyncio=True,    # bool — disable for production async apps
) -> EvaluationResult | Executor
```

[src/ragas/evaluation.py:349-368]()

The `return_executor=True` mode returns the `Executor` before any results are collected, allowing the caller to cancel execution via `executor.cancel()`. Results are still collected by calling `executor.results()` later.

---

## Metric Base Classes at a Glance

The metric class hierarchy determines which protocol each metric participates in during evaluation.

```mermaid
classDiagram
    class Metric {
        +name: str
        +required_columns: Dict
        +init(run_config) None
    }
    class MetricWithLLM {
        +llm: BaseRagasLLM
        +init(run_config) None
    }
    class MetricWithEmbeddings {
        +embeddings: BaseRagasEmbedding
        +init(run_config) None
    }
    class SingleTurnMetric {
        +single_turn_ascore(sample, callbacks) float
        +_single_turn_ascore(sample, callbacks) float
    }
    class MultiTurnMetric {
        +multi_turn_ascore(sample, callbacks) float
        +_multi_turn_ascore(sample, callbacks) float
    }
    class SimpleBaseMetric {
        +score(**kwargs) MetricResult
        +ascore(**kwargs) MetricResult
    }
    class SimpleLLMMetric {
        +prompt: Prompt
    }

    Metric <|-- MetricWithLLM
    Metric <|-- MetricWithEmbeddings
    Metric <|-- SingleTurnMetric
    Metric <|-- MultiTurnMetric
    SimpleBaseMetric <|-- SimpleLLMMetric
```

Sources: [src/ragas/metrics/base.py:74-638]()

- `Metric` — abstract root; declares `required_columns` and `init()`.
- `MetricWithLLM` — mixed in by metrics needing an LLM; holds the `llm` attribute.
- `MetricWithEmbeddings` — mixed in by metrics needing embeddings; holds the `embeddings` attribute.
- `SingleTurnMetric` / `MultiTurnMetric` — define the scoring interface. `aevaluate()` dispatches to `single_turn_ascore()` or `multi_turn_ascore()` based on the dataset's sample type.
- `SimpleBaseMetric` / `SimpleLLMMetric` — a separate hierarchy used by the decorator-based custom metric system; not dispatched through `aevaluate()` directly.

For the full metrics reference, see [Metric Base Classes](#4.1).

---

## Analytics Integration

`evaluate()` is decorated with `@track_was_completed` from `ragas._analytics`. This decorator fires an `EvaluationEvent` to the `AnalyticsBatcher` when the evaluation run completes. The batcher is also explicitly flushed in `aevaluate()`'s `finally` block.

[src/ragas/evaluation.py:348](), [src/ragas/evaluation.py:340-343]()

Analytics can be disabled by setting the environment variable `RAGAS_DO_NOT_TRACK=true`. See [Analytics and Usage Tracking](#9.4).

---

