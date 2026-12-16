<!-- source: DeepWiki mcp.deepwiki.com · repo confident-ai/deepeval · page 3 Metrics System · fetched 2026-11-19 -->

# Metrics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/metrics/__init__.py](deepeval/metrics/__init__.py)
- [deepeval/metrics/base_metric.py](deepeval/metrics/base_metric.py)
- [deepeval/metrics/indicator.py](deepeval/metrics/indicator.py)
- [deepeval/metrics/multimodal_metrics/__init__.py](deepeval/metrics/multimodal_metrics/__init__.py)

</details>



## Purpose and Scope

The Metrics System is the core evaluation engine in DeepEval that provides a framework for measuring LLM application quality. This document covers the overall architecture, base metric abstractions, common execution patterns, and integration points. 

DeepEval supports a wide range of evaluation strategies, including LLM-as-a-judge (G-Eval), deterministic decision trees (DAG), classic NLP metrics, and specialized multimodal metrics. For specific metric implementations, see [Built-in Metric Implementations](#3.3). For custom metric creation, see [GEval and Custom Metrics](#3.2). For the complete catalog of available metrics, see [Metric Types and Base Classes](#3.1).

## System Architecture

The Metrics System provides a unified interface for evaluating LLM outputs across diverse criteria (accuracy, safety, relevance, etc.). All metrics inherit from base classes that enforce a common API while allowing for specialized behavior.

### Core Components

```mermaid
graph TB
    subgraph "Base_Classes"
        BaseMetric["BaseMetric<br/>(deepeval/metrics/base_metric.py)"]
        BaseConversational["BaseConversationalMetric<br/>(deepeval/metrics/base_metric.py)"]
        BaseArena["BaseArenaMetric<br/>(deepeval/metrics/base_metric.py)"]
    end
    
    subgraph "Custom_Metric_Frameworks"
        GEval["GEval<br/>(deepeval/metrics/g_eval/g_eval.py)"]
        DAGMetric["DAGMetric<br/>(deepeval/metrics/dag/dag.py)"]
        ConvGEval["ConversationalGEval<br/>(deepeval/metrics/conversational_g_eval/conversational_g_eval.py)"]
    end
    
    subgraph "Built-in_Metrics"
        RAGMetrics["RAG_Metrics<br/>AnswerRelevancyMetric<br/>FaithfulnessMetric<br/>ContextualPrecisionMetric"]
        SafetyMetrics["Safety_Metrics<br/>BiasMetric<br/>ToxicityMetric"]
        MultimodalMetrics["Multimodal_Metrics<br/>TextToImageMetric<br/>ImageEditingMetric"]
    end
    
    subgraph "Execution_Infrastructure"
        ProgressIndicator["metric_progress_indicator<br/>(deepeval/metrics/indicator.py)"]
        MeasureTask["measure_metric_task<br/>(deepeval/metrics/indicator.py)"]
    end
    
    BaseMetric --> GEval
    BaseMetric --> RAGMetrics
    BaseMetric --> SafetyMetrics
    BaseMetric --> MultimodalMetrics
    
    BaseConversational --> ConvGEval
    BaseConversational --> ConvMetrics
    
    GEval -.uses.-> ProgressIndicator
    RAGMetrics -.uses.-> ProgressIndicator
    MeasureTask -.executes.-> BaseMetric
```

**Sources:** [deepeval/metrics/base_metric.py:17-162](), [deepeval/metrics/__init__.py:1-67](), [deepeval/metrics/indicator.py:40-154]()

### Metric Class Hierarchy

The hierarchy is organized by the type of `TestCase` the metric is designed to evaluate, associating "Natural Language Space" concepts with "Code Entity Space" classes.

```mermaid
graph TB
    BaseMetric["BaseMetric<br/>(deepeval/metrics/base_metric.py)"]
    
    BaseMetric --> SingleTurn["LLMTestCase_Metrics"]
    BaseMetric --> Conversational["BaseConversationalMetric<br/>(ConversationalTestCase)"]
    BaseMetric --> Arena["BaseArenaMetric<br/>(ArenaTestCase)"]
    
    SingleTurn --> GEval["GEval<br/>(deepeval/metrics/g_eval/g_eval.py)"]
    SingleTurn --> AnswerRelevancy["AnswerRelevancyMetric<br/>(deepeval/metrics/answer_relevancy/answer_relevancy.py)"]
    SingleTurn --> Faithfulness["FaithfulnessMetric<br/>(deepeval/metrics/faithfulness/faithfulness.py)"]
    SingleTurn --> Hallucination["HallucinationMetric<br/>(deepeval/metrics/hallucination/hallucination.py)"]
    SingleTurn --> MCPMetric["MCPUseMetric<br/>(deepeval/metrics/mcp_use_metric/mcp_use_metric.py)"]
    
    Conversational --> KnowledgeRet["KnowledgeRetentionMetric<br/>(deepeval/metrics/knowledge_retention/knowledge_retention.py)"]
    Conversational --> ConvDAG["ConversationalDAGMetric<br/>(deepeval/metrics/conversational_dag/conversational_dag.py)"]
    
    Arena --> ArenaGEval["ArenaGEval<br/>(deepeval/metrics/arena_g_eval/arena_g_eval.py)"]
```

**Sources:** [deepeval/metrics/base_metric.py:17-121](), [deepeval/metrics/__init__.py:71-132](), [deepeval/metrics/multimodal_metrics/__init__.py:1-5]()

## Base Metric Interface

All metrics in DeepEval implement a standard interface defined by `BaseMetric` and its specialized variants. This ensures consistent behavior across the evaluation ecosystem.

### Required Interface Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `measure(test_case, ...)` | Synchronous metric evaluation | `float` (or `str` for Arena) |
| `a_measure(test_case, ...)` | Asynchronous metric evaluation | `float` (Coroutine) |
| `is_successful()` | Determine if metric passed threshold | `bool` |
| `__name__` | Display name for the metric | `str` property |

**Sources:** [deepeval/metrics/base_metric.py:43-59](), [deepeval/metrics/base_metric.py:92-112](), [deepeval/metrics/base_metric.py:139-155]()

### Common Metric Parameters

Every metric in DeepEval accepts a standard set of initialization parameters that control evaluation behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `threshold` | `float` | `0.5` | Minimum score for success (0-1 scale) |
| `model` | `DeepEvalBaseLLM` | `None` | LLM judge model instance |
| `include_reason` | `bool` | `False` | Generate explanation for score |
| `async_mode` | `bool` | `True` | Execute internal operations concurrently |
| `strict_mode` | `bool` | `False` | Binary scoring (0 or 1) instead of continuous |
| `verbose_mode` | `bool` | `True` | Print detailed logs during execution |

**Sources:** [deepeval/metrics/base_metric.py:19-35](), [deepeval/metrics/base_metric.py:69-84]()

### Metric State Attributes

After execution, metrics expose standard attributes defined in `BaseMetric`:

```python
# deepeval/metrics/base_metric.py:19-35
metric.score: float              # Computed score (0-1 range)
metric.reason: str               # Explanation of the score
metric.success: bool             # Whether score >= threshold
metric.evaluation_model: str     # Name of LLM judge used
metric.evaluation_cost: float    # Cost in USD
metric.verbose_logs: str         # Detailed execution logs for debugging
metric.error: Optional[str]      # Error message if execution failed
metric.skipped: bool             # True if params were missing and skip enabled
```

**Sources:** [deepeval/metrics/base_metric.py:19-35](), [deepeval/metrics/indicator.py:111-115]()

## Metric Execution Flow

### Execution Pipeline

Metrics are typically executed via the `measure_metrics_with_indicator` function which handles progress tracking and error management.

```mermaid
sequenceDiagram
    participant User
    participant Indicator["deepeval/metrics/indicator.py"]
    participant Metric["Metric_Instance"]
    participant Cache["deepeval/test_run/cache.py"]
    
    User->>Indicator: measure_metrics_with_indicator(metrics, test_case)
    Indicator->>Indicator: Create Progress UI
    
    loop for each metric
        Indicator->>Cache: get_metric_data(metric, cached_test_case)
        alt Cache Hit
            Cache-->>Indicator: metric_data
            Indicator->>Metric: Update state from cache
        else Cache Miss
            Indicator->>Metric: a_measure(test_case)
            Metric->>Metric: Perform LLM evaluation
            Metric-->>Indicator: Done
        end
    end
    
    Indicator-->>User: Results updated in metric objects
```

**Sources:** [deepeval/metrics/indicator.py:73-154](), [deepeval/metrics/indicator.py:157-200]()

## Key Metric Categories

### RAG Metrics
Specialized for Retrieval-Augmented Generation. These typically require `input`, `actual_output`, and `retrieval_context`.
- **Faithfulness**: Factual alignment between output and context.
- **Answer Relevancy**: Relevance of output to input.
- **Contextual Precision/Recall**: Retrieval quality metrics.

### Conversational Metrics
Evaluates multi-turn interactions using `ConversationalTestCase`.
- **Knowledge Retention**: Persistence of information across turns. [deepeval/metrics/knowledge_retention/knowledge_retention.py:27-38]()
- **Conversation Completeness**: Whether the dialogue achieved its goal. [deepeval/metrics/conversation_completeness/conversation_completeness.py:54-56]()

### Multimodal Metrics
Evaluates image-based outputs or edits.
- **TextToImageMetric**: Quality of generated images from prompts. [deepeval/metrics/multimodal_metrics/__init__.py:1]()
- **ImageEditingMetric**: Quality of image modifications. [deepeval/metrics/multimodal_metrics/__init__.py:2]()

### Agentic & Tool Metrics
- **ToolCorrectnessMetric**: Accuracy of tool calls. [deepeval/metrics/__init__.py:106]()
- **PlanAdherenceMetric**: Following a generated plan. [deepeval/metrics/__init__.py:115]()

## Child Pages

For more detailed technical documentation on specific parts of the metric system, see the following pages:

- **[Metric Types and Base Classes](#3.1)**: Deep dive into `BaseMetric`, `BaseConversationalMetric`, and the full registry of available metrics.
- **[GEval and Custom Metrics](#3.2)**: How to implement custom evaluation logic using G-Eval and DAG-based metrics.
- **[Built-in Metric Implementations](#3.3)**: Detailed implementation details for RAG, safety, agentic, and multimodal metrics.
- **[Metric Execution Pipeline](#3.4)**: Technical details on async execution, progress tracking, and the LLM-as-judge scoring pattern.

**Sources:** [deepeval/metrics/__init__.py:1-132](), [deepeval/metrics/base_metric.py:1-162](), [deepeval/metrics/indicator.py:1-200]()

---

