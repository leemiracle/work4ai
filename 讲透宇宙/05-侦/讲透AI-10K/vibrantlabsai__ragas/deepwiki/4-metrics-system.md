<!-- source: DeepWiki mcp.deepwiki.com · repo vibrantlabsai/ragas · page 4 Metrics System · fetched 2026-11-19 -->

# Metrics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ragas/evaluation.py](src/ragas/evaluation.py)
- [src/ragas/metrics/__init__.py](src/ragas/metrics/__init__.py)
- [src/ragas/metrics/_answer_correctness.py](src/ragas/metrics/_answer_correctness.py)
- [src/ragas/metrics/_answer_relevance.py](src/ragas/metrics/_answer_relevance.py)
- [src/ragas/metrics/_answer_similarity.py](src/ragas/metrics/_answer_similarity.py)
- [src/ragas/metrics/_context_entities_recall.py](src/ragas/metrics/_context_entities_recall.py)
- [src/ragas/metrics/_context_precision.py](src/ragas/metrics/_context_precision.py)
- [src/ragas/metrics/_context_recall.py](src/ragas/metrics/_context_recall.py)
- [src/ragas/metrics/_faithfulness.py](src/ragas/metrics/_faithfulness.py)
- [src/ragas/metrics/_summarization.py](src/ragas/metrics/_summarization.py)
- [src/ragas/metrics/base.py](src/ragas/metrics/base.py)
- [src/ragas/utils.py](src/ragas/utils.py)
- [tests/benchmarks/benchmark_eval.py](tests/benchmarks/benchmark_eval.py)

</details>



This page provides an overview of the Ragas metrics architecture: the base class hierarchy, the available built-in metrics, and the lifecycle of a metric from instantiation through scoring. It covers the code in `src/ragas/metrics/`.

For details on how metrics are invoked by the evaluation pipeline (the `evaluate()` function), see [Core Evaluation System](#2). For creating custom metrics using decorators, see [Creating Custom Metrics](#4.5). For the full reference of built-in metric classes, see [Metrics API](#12.2).

---

## Architecture Overview

Every metric in Ragas inherits from the abstract `Metric` base class defined in [src/ragas/metrics/base.py](). Metrics are further specialized by two orthogonal dimensions:

- **Resource mixins** — whether the metric requires an LLM (`MetricWithLLM`), embeddings (`MetricWithEmbeddings`), or neither.
- **Turn type interfaces** — whether the metric scores single-turn samples (`SingleTurnMetric`), multi-turn conversations (`MultiTurnMetric`), or neither.

Concrete metric classes combine these via multiple inheritance.

**Class hierarchy of `src/ragas/metrics/base.py`**

```mermaid
classDiagram
    class Metric {
        +name: str
        +_required_columns: Dict
        +required_columns: property
        +init(run_config) void
        +get_required_columns() Dict
    }

    class MetricWithLLM {
        +llm: Optional[BaseRagasLLM]
        +output_type: Optional[MetricOutputType]
        +init(run_config) void
        +train(path, ...) void
    }

    class MetricWithEmbeddings {
        +embeddings: Optional[...]
        +init(run_config) void
    }

    class SingleTurnMetric {
        +single_turn_score(sample, callbacks) float
        +single_turn_ascore(sample, callbacks) float
        +_single_turn_ascore(sample, callbacks)* float
    }

    class MultiTurnMetric {
        +multi_turn_score(sample, callbacks) float
        +multi_turn_ascore(sample, callbacks) float
        +_multi_turn_ascore(sample, callbacks)* float
    }

    class SimpleBaseMetric {
        +name: str
        +allowed_values: AllowedValuesType
        +score(**kwargs) MetricResult
        +ascore(**kwargs) MetricResult
        +batch_score(inputs) List[MetricResult]
        +abatch_score(inputs) List[MetricResult]
    }

    class SimpleLLMMetric {
        +prompt: Optional[Prompt]
        +score(**kwargs) MetricResult
        +ascore(**kwargs) MetricResult
        +save(path) void
    }

    Metric <|-- MetricWithLLM
    Metric <|-- MetricWithEmbeddings
    Metric <|-- SingleTurnMetric
    Metric <|-- MultiTurnMetric
    SimpleBaseMetric <|-- SimpleLLMMetric
```

Sources: [src/ragas/metrics/base.py:74-155](), [src/ragas/metrics/base.py:378-638](), [src/ragas/metrics/base.py:688-933]()

---

## Key Enumerations

Two enumerations defined in [src/ragas/metrics/base.py]() govern how a metric is categorized and validated.

| Enum | Values | Purpose |
|---|---|---|
| `MetricType` | `SINGLE_TURN`, `MULTI_TURN` | Keys in `_required_columns` dict |
| `MetricOutputType` | `BINARY`, `DISCRETE`, `CONTINUOUS`, `RANKING` | Drives loss selection during training |

The `_required_columns` field on each metric maps `MetricType` values to the set of column names that must be present in a sample. Valid column names are: `user_input`, `retrieved_contexts`, `reference_contexts`, `response`, `reference`, `rubric`. Columns can be marked with `:optional` or `:ignored` suffixes.

Sources: [src/ragas/metrics/base.py:41-72](), [src/ragas/metrics/base.py:88-119]()

---

## Metric Lifecycle

**Metric lifecycle from construction to score**

```mermaid
sequenceDiagram
    participant User
    participant "evaluate()" as Eval
    participant Metric
    participant LLM
    participant PydanticPrompt

    User->>Metric: "instantiate (e.g. Faithfulness())"
    User->>Eval: "evaluate(dataset, metrics=[metric])"
    Eval->>Metric: "metric.llm = llm (if not set)"
    Eval->>Metric: "metric.init(run_config)"
    Eval->>Metric: "metric.single_turn_ascore(sample, callbacks)"
    Metric->>Metric: "_only_required_columns_single_turn(sample)"
    Metric->>Metric: "_single_turn_ascore(sample, callbacks)"
    Metric->>PydanticPrompt: "prompt.generate(data, llm, callbacks)"
    PydanticPrompt->>LLM: "structured generation"
    LLM-->>PydanticPrompt: "Pydantic output model"
    PydanticPrompt-->>Metric: "typed result"
    Metric-->>Eval: "float score"
    Eval-->>User: "EvaluationResult"
```

Sources: [src/ragas/evaluation.py:164-210](), [src/ragas/metrics/base.py:392-513]()

### Step 1 — Instantiation

Metrics are dataclasses. Instantiation sets defaults for `llm`, `embeddings`, and prompt objects.

```python
faithfulness = Faithfulness()  # llm=None by default
```

The `name` field defaults to the snake_case version of the class name via `camel_to_snake()` if not explicitly set.

### Step 2 — LLM/Embedding Injection

When `evaluate()` is called, it iterates over metrics. For any `MetricWithLLM` where `metric.llm is None`, it assigns the evaluation-level LLM. Same for `MetricWithEmbeddings`. This happens in [src/ragas/evaluation.py:170-194]().

### Step 3 — `init(run_config)`

Each metric's `init()` is called before scoring begins. For `MetricWithLLM`, this validates `self.llm is not None` and calls `llm.set_run_config(run_config)`. For `MetricWithEmbeddings`, it validates embeddings are present.

### Step 4 — Scoring

The `evaluate()` function calls either `single_turn_ascore()` or `multi_turn_ascore()` depending on the dataset sample type. These public methods:

1. Strip the sample down to only its required columns via `_only_required_columns_single_turn()`.
2. Create a callback group for tracing.
3. Delegate to the abstract `_single_turn_ascore()` / `_multi_turn_ascore()` with a timeout via `asyncio.wait_for()`.

Concrete metrics implement the private `_single_turn_ascore()` or `_multi_turn_ascore()` method.

Sources: [src/ragas/metrics/base.py:392-638]()

---

## Built-in Metrics Catalog

**Mapping of built-in metrics to their base classes and required columns**

```mermaid
graph LR
    subgraph "MetricWithLLM + SingleTurnMetric"
        Faithfulness["Faithfulness\n_faithfulness.py"]
        LLMContextPrecisionWithReference["LLMContextPrecisionWithReference\n_context_precision.py"]
        LLMContextPrecisionWithoutReference["LLMContextPrecisionWithoutReference\n_context_precision.py"]
        LLMContextRecall["LLMContextRecall\n_context_recall.py"]
        ContextEntityRecall["ContextEntityRecall\n_context_entities_recall.py"]
        SummarizationScore["SummarizationScore\n_summarization.py"]
    end

    subgraph "MetricWithLLM + MetricWithEmbeddings + SingleTurnMetric"
        AnswerCorrectness["AnswerCorrectness\n_answer_correctness.py"]
        ResponseRelevancy["ResponseRelevancy\n_answer_relevance.py"]
    end

    subgraph "MetricWithEmbeddings + SingleTurnMetric"
        SemanticSimilarity["SemanticSimilarity\n_answer_similarity.py"]
    end

    subgraph "SingleTurnMetric only"
        NonLLMContextPrecisionWithReference["NonLLMContextPrecisionWithReference\n_context_precision.py"]
        NonLLMContextRecall["NonLLMContextRecall\n_context_recall.py"]
        IDBasedContextPrecision["IDBasedContextPrecision\n_context_precision.py"]
        IDBasedContextRecall["IDBasedContextRecall\n_context_recall.py"]
    end
```

Sources: [src/ragas/metrics/__init__.py]()

The table below summarizes the standard RAG metrics, their required input columns, and their output types.

| Class | Default Name | Required Columns | Output Type |
|---|---|---|---|
| `Faithfulness` | `faithfulness` | `user_input`, `response`, `retrieved_contexts` | `CONTINUOUS` |
| `LLMContextPrecisionWithReference` | `llm_context_precision_with_reference` | `user_input`, `retrieved_contexts`, `reference` | `CONTINUOUS` |
| `LLMContextPrecisionWithoutReference` | `llm_context_precision_without_reference` | `user_input`, `response`, `retrieved_contexts` | `CONTINUOUS` |
| `LLMContextRecall` | `context_recall` | `user_input`, `retrieved_contexts`, `reference` | `CONTINUOUS` |
| `ResponseRelevancy` | `answer_relevancy` | `user_input`, `response` | `CONTINUOUS` |
| `AnswerCorrectness` | `answer_correctness` | `user_input`, `response`, `reference` | `CONTINUOUS` |
| `SemanticSimilarity` | `semantic_similarity` | `reference`, `response` | `CONTINUOUS` |
| `NonLLMContextPrecisionWithReference` | `non_llm_context_precision_with_reference` | `retrieved_contexts`, `reference_contexts` | — |
| `NonLLMContextRecall` | `non_llm_context_recall` | `retrieved_contexts`, `reference_contexts` | `CONTINUOUS` |
| `IDBasedContextPrecision` | `id_based_context_precision` | `retrieved_context_ids`, `reference_context_ids` | `CONTINUOUS` |
| `IDBasedContextRecall` | `id_based_context_recall` | `retrieved_context_ids`, `reference_context_ids` | `CONTINUOUS` |
| `ContextEntityRecall` | `context_entity_recall` | `reference`, `retrieved_contexts` | `CONTINUOUS` |
| `SummarizationScore` | `summary_score` | `reference_contexts`, `response` | `CONTINUOUS` |

Sources: [src/ragas/metrics/_faithfulness.py:133-148](), [src/ragas/metrics/_context_precision.py:81-105](), [src/ragas/metrics/_context_recall.py:87-113](), [src/ragas/metrics/_answer_relevance.py:63-93](), [src/ragas/metrics/_answer_correctness.py:140-172](), [src/ragas/metrics/_answer_similarity.py:25-51]()

### Aliases and Legacy Names

Several convenience aliases are defined at module level:

| Alias | Points to |
|---|---|
| `context_precision` | `ContextPrecision()` (subclass of `LLMContextPrecisionWithReference`) |
| `context_recall` | `ContextRecall()` (subclass of `LLMContextRecall`) |
| `faithfulness` | `Faithfulness()` |
| `answer_relevancy` | `AnswerRelevancy()` (subclass of `ResponseRelevancy`) |
| `answer_correctness` | `AnswerCorrectness()` |
| `answer_similarity` | `AnswerSimilarity()` (subclass of `SemanticSimilarity`) |

These module-level instances are pre-constructed with `llm=None` and receive their LLM at evaluation time.

Sources: [src/ragas/metrics/_faithfulness.py:276](), [src/ragas/metrics/_context_precision.py:330-331](), [src/ragas/metrics/_context_recall.py:285](), [src/ragas/metrics/_answer_relevance.py:154](), [src/ragas/metrics/_answer_correctness.py:272]()

---

## How Metrics Use Prompts

LLM-based metrics (those inheriting `MetricWithLLM`) store one or more `PydanticPrompt` instances as dataclass fields. Calling the prompt's `generate()` method sends a structured request to the LLM and deserializes the output into a typed Pydantic model. This is the core scoring mechanism.

**Example: `Faithfulness` prompt fields and flow**

```mermaid
flowchart TD
    FaithfulnessClass["Faithfulness\n(MetricWithLLM, SingleTurnMetric)"]
    StatementGeneratorPrompt["statement_generator_prompt\n:StatementGeneratorPrompt"]
    NLIStatementPrompt["nli_statements_prompt\n:NLIStatementPrompt"]
    LLM["self.llm\n(BaseRagasLLM)"]

    FaithfulnessClass -->|"_create_statements()"| StatementGeneratorPrompt
    FaithfulnessClass -->|"_create_verdicts()"| NLIStatementPrompt
    StatementGeneratorPrompt -->|"generate(data, llm)"| LLM
    NLIStatementPrompt -->|"generate(data, llm)"| LLM
    LLM -->|"StatementGeneratorOutput"| StatementGeneratorPrompt
    LLM -->|"NLIStatementOutput"| NLIStatementPrompt
    NLIStatementPrompt -->|"_compute_score()"| FaithfulnessClass
```

Sources: [src/ragas/metrics/_faithfulness.py:133-214]()

`AnswerCorrectness` combines an LLM-based factuality check (using `CorrectnessClassifier` prompt) with an embeddings-based semantic similarity check from `AnswerSimilarity`. The final score is a weighted average: `np.average([f1_score, similarity_score], weights=self.weights)`, where `weights` defaults to `[0.75, 0.25]`.

Sources: [src/ragas/metrics/_answer_correctness.py:140-269]()

---

## Simple Metrics (V2 API)

Alongside the `Metric`/`SingleTurnMetric` hierarchy, Ragas provides a second, simpler hierarchy via `SimpleBaseMetric` and `SimpleLLMMetric`. These are used with the decorator-based API (`discrete_metric`, `numeric_metric`, `ranking_metric`) and return `MetricResult` objects rather than raw floats.

| Class | Purpose |
|---|---|
| `SimpleBaseMetric` | Abstract base with `score()`, `ascore()`, `batch_score()`, `abatch_score()` |
| `SimpleLLMMetric` | Extends `SimpleBaseMetric`; takes a `prompt` string or `Prompt` object; includes `save()` / `load()` |
| `DiscreteMetric` | Concrete; backed by `discrete_metric` decorator |
| `NumericMetric` | Concrete; backed by `numeric_metric` decorator |
| `RankingMetric` | Concrete; backed by `ranking_metric` decorator |

The public API for both metric families is exported from `ragas.metrics.__init__`.

Sources: [src/ragas/metrics/base.py:688-933](), [src/ragas/metrics/__init__.py:85-123]()

---

## Module Organization

```mermaid
graph TD
    ragas_metrics["ragas.metrics\n__init__.py"]

    subgraph "Base infrastructure"
        base["ragas.metrics.base\nMetric, MetricWithLLM, MetricWithEmbeddings\nSingleTurnMetric, MultiTurnMetric\nSimpleBaseMetric, SimpleLLMMetric"]
        result["ragas.metrics.result\nMetricResult"]
        validators["ragas.metrics.validators\nAllowedValuesType"]
    end

    subgraph "Decorator-based simple metrics"
        discrete["ragas.metrics.discrete\nDiscreteMetric, discrete_metric"]
        numeric["ragas.metrics.numeric\nNumericMetric, numeric_metric"]
        ranking["ragas.metrics.ranking\nRankingMetric, ranking_metric"]
    end

    subgraph "Built-in concrete metrics"
        faith["ragas.metrics._faithfulness\nFaithfulness"]
        cp["ragas.metrics._context_precision\nLLMContextPrecisionWithReference\nNonLLMContextPrecisionWithReference\nIDBasedContextPrecision"]
        cr["ragas.metrics._context_recall\nLLMContextRecall, NonLLMContextRecall\nIDBasedContextRecall"]
        ar["ragas.metrics._answer_relevance\nResponseRelevancy, AnswerRelevancy"]
        ac["ragas.metrics._answer_correctness\nAnswerCorrectness"]
        as_["ragas.metrics._answer_similarity\nSemanticSimilarity, AnswerSimilarity"]
        collections["ragas.metrics.collections\n(modern V2 implementations)"]
    end

    ragas_metrics --> base
    ragas_metrics --> result
    ragas_metrics --> discrete
    ragas_metrics --> numeric
    ragas_metrics --> ranking
    ragas_metrics -.->|"deprecated __getattr__"| faith
    ragas_metrics -.->|"deprecated __getattr__"| cp
    ragas_metrics -.->|"deprecated __getattr__"| cr
    ragas_metrics -.->|"deprecated __getattr__"| ar
    ragas_metrics -.->|"deprecated __getattr__"| ac
    ragas_metrics -.->|"deprecated __getattr__"| as_
```

Specific metric classes and their pre-built instances (e.g., `faithfulness`, `context_precision`) should be imported from `ragas.metrics.collections` in new code. Importing them directly from `ragas.metrics` is deprecated and will emit a `DeprecationWarning`. The `ragas.metrics` namespace still re-exports them via `__getattr__` for backward compatibility.

Sources: [src/ragas/metrics/__init__.py:125-199]()

---

## Ensembling

The `Ensember` class (accessible as the module-level singleton `ensembler`) combines multiple LLM outputs for the same input (when `n > 1` calls are made). It uses majority voting over discrete verdicts. This is used in `LLMContextPrecisionWithReference` and `LLMContextRecall` to aggregate repeated prompt generations.

Sources: [src/ragas/metrics/base.py:641-685](), [src/ragas/metrics/_context_precision.py:148-168](), [src/ragas/metrics/_context_recall.py:131-155]()

---

## Metric Training

`MetricWithLLM` provides a `train()` method that optimizes prompts using annotated data loaded from a JSON file. It supports two optimization modes:

| Config type | Effect |
|---|---|
| `InstructionConfig` | Calls `_optimize_instruction()`, which uses an optimizer to rewrite the prompt instruction and replaces it in-place |
| `DemonstrationConfig` | Calls `_optimize_demonstration()`, which converts annotations into few-shot examples and wraps prompts in `FewShotPydanticPrompt` |

Both modes require the metric to have an `llm` assigned before calling `train()`.

Sources: [src/ragas/metrics/base.py:307-376]()

---

