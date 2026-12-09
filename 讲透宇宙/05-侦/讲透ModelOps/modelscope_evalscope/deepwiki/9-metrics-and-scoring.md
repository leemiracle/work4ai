<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 9 Metrics and Scoring · fetched 2026-11-28 -->

# Metrics and Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/aigc/t2i.md](docs/en/user_guides/aigc/t2i.md)
- [docs/zh/user_guides/aigc/t2i.md](docs/zh/user_guides/aigc/t2i.md)
- [evalscope/api/benchmark/adapters/text2image_adapter.py](evalscope/api/benchmark/adapters/text2image_adapter.py)
- [evalscope/api/metric/__init__.py](evalscope/api/metric/__init__.py)
- [evalscope/api/metric/metric.py](evalscope/api/metric/metric.py)
- [evalscope/benchmarks/text2image/evalmuse_adapter.py](evalscope/benchmarks/text2image/evalmuse_adapter.py)
- [evalscope/benchmarks/text2image/general_t2i_adapter.py](evalscope/benchmarks/text2image/general_t2i_adapter.py)
- [evalscope/benchmarks/tool_bench/utils.py](evalscope/benchmarks/tool_bench/utils.py)
- [evalscope/metrics/__init__.py](evalscope/metrics/__init__.py)
- [requirements/aigc.txt](requirements/aigc.txt)

</details>



This page describes the metrics and scoring system in EvalScope, which is responsible for calculating evaluation metrics, aggregating scores across samples, and generating final benchmark results. The system provides a flexible framework for computing both rule-based metrics (BLEU, Rouge, Accuracy) and specialized metrics for multimodal tasks like text-to-image generation.

For information about specific built-in metrics and their usage, see [Built-in Metrics](#9.1). For details on how scores are aggregated across samples, see [Score Aggregation](#9.2). For information about LLM-based evaluation, see [LLM Judge System](#4.7).

---

## Overview

The metrics and scoring system operates through a pipeline that transforms model outputs into quantitative evaluation results:

1.  **Prediction Filtering**: Model outputs are filtered and processed through `filter_prediction()` and `extract_answer()` [evalscope/api/benchmark/adapters/default_data_adapter.py:472-508]().
2.  **Metric Calculation**: Individual sample scores are computed via `match_score()` or `batch_match_score()` [evalscope/api/benchmark/adapters/default_data_adapter.py:510-555]().
3.  **Score Aggregation**: Sample scores are aggregated into summary statistics via `aggregate_scores()` [evalscope/api/benchmark/adapters/default_data_adapter.py:687-709]().
4.  **Report Generation**: Aggregated scores are formatted into evaluation reports.

The system is designed to be extensible, allowing benchmarks to define custom metrics, extraction logic, and aggregation strategies.

Sources: [evalscope/api/benchmark/adapters/default_data_adapter.py:458-710]()

---

## Metric Calculation Pipeline

The following diagram shows the complete flow from model output to aggregated scores, associating the logical steps with the specific code entities responsible for them.

### Data Flow: From Prediction to AggScore

```mermaid
flowchart TB
    subgraph "Input Layer"
        TaskState["TaskState<br/>(model output)"]
    end
    
    subgraph "Prediction Processing"
        FilterEnsemble["FilterEnsemble<br/>filter_prediction()"]
        ExtractAnswer["extract_answer()<br/>(custom logic)"]
    end
    
    subgraph "Scoring Strategy"
        JudgeStrategy{"JudgeStrategy"}
        UseLLMJudge{"use_llm_judge"}
    end
    
    subgraph "Metric Calculation (Code Space)"
        MatchScore["match_score()<br/>(Rule-based)"]
        LLMMatchScore["llm_match_score()<br/>(LLMJudge class)"]
        MaybeLLMMatch["maybe_llm_match_score()<br/>(LLM_RECALL strategy)"]
        BatchMatchScore["batch_match_score()<br/>(Vectorized)"]
        T2IMatch["Text2ImageAdapter.match_score()<br/>(Vision Metrics)"]
    end
    
    subgraph "Score Objects (Data Space)"
        ScoreObj["Score class<br/>{metric: value}"]
        SampleScoreObj["SampleScore class<br/>(per sample)"]
    end
    
    subgraph "Aggregation Layer"
        AggregateScores["aggregate_scores()"]
        Aggregator["Aggregator registry<br/>(mean, pass@k, vote@k)"]
        AggScoreObj["AggScore class<br/>(final statistics)"]
    end
    
    TaskState --> FilterEnsemble
    FilterEnsemble --> ExtractAnswer
    ExtractAnswer --> JudgeStrategy
    
    JudgeStrategy -->|"LLM_RECALL"| MaybeLLMMatch
    JudgeStrategy -->|"LLM"| LLMMatchScore
    JudgeStrategy -->|"RULE / AUTO"| UseLLMJudge
    JudgeStrategy -->|"TEXT2IMAGE"| T2IMatch
    
    UseLLMJudge -->|"True"| LLMMatchScore
    UseLLMJudge -->|"False"| MatchScore
    
    MaybeLLMMatch --> ScoreObj
    LLMMatchScore --> ScoreObj
    MatchScore --> ScoreObj
    T2IMatch --> ScoreObj
    
    ScoreObj --> SampleScoreObj
    SampleScoreObj --> BatchMatchScore
    BatchMatchScore --> AggregateScores
    AggregateScores --> Aggregator
    Aggregator --> AggScoreObj
```

Sources: [evalscope/api/benchmark/adapters/default_data_adapter.py:558-709](), [evalscope/api/benchmark/adapters/text2image_adapter.py:132-182](), [evalscope/api/metric/scorer.py:1-3]()

---

## Score Data Structures

The scoring system uses primary data structures defined in `evalscope.api.metric.scorer` to represent results at different levels [evalscope/api/metric/__init__.py:2-2]():

### Score Object
The `Score` object represents the evaluation result for a single sample, containing individual metric values and metadata [evalscope/api/metric/scorer.py:2-2]().

```python
# Represents the core result of match_score()
Score(
    extracted_prediction=str,     # Processed prediction (or image path)
    prediction=str,                # Original raw prediction
    value=Dict[str, float],        # Metric name -> score value (e.g. {"acc": 1.0})
    metadata=Dict[str, Any],       # Additional info
    main_score_name=str            # Primary metric for this benchmark
)
```

### SampleScore Object
`SampleScore` wraps a `Score` with sample identification information for tracking during the evaluation lifecycle [evalscope/api/metric/scorer.py:2-2]().

### AggScore Object
`AggScore` represents aggregated statistics across multiple samples (e.g., mean accuracy) [evalscope/api/metric/scorer.py:2-2]().

Sources: [evalscope/api/metric/scorer.py:1-3](), [evalscope/api/benchmark/adapters/text2image_adapter.py:144-147]()

---

## Metric Registry and Hierarchy

EvalScope uses a registry system to decouple metric implementation from benchmark configuration. Metrics are registered and retrieved by name.

### Metric Hierarchy

```mermaid
flowchart TD
    Metric["Metric (Abstract Base)"]
    SingletonMetric["SingletonMetric"]
    T2IMetric["T2IMetric"]
    
    Metric --> SingletonMetric
    SingletonMetric --> T2IMetric
    
    subgraph "Specialized Implementations"
        ExactMatch["ExactMatch"]
        CLIPScore["CLIPScore"]
        VQAScore["VQAScore"]
        FGA_BLIP2Score["FGA_BLIP2Score"]
    end
    
    SingletonMetric --> ExactMatch
    T2IMetric --> CLIPScore
    T2IMetric --> VQAScore
    T2IMetric --> FGA_BLIP2Score
```

**Common Registered Metrics:**
*   **NLP Metrics**: `ExactMatch`, `bleu`, `rouge` [evalscope/metrics/__init__.py:16-39]().
*   **Math Metrics**: `math_equal`, `extract_answer` for specialized math checks [evalscope/metrics/__init__.py:45-49]().
*   **Vision Metrics (AIGC)**: `VQAScore`, `CLIPScore`, `PickScore`, `FGA_BLIP2Score`, `ssim`, `psnr`, `lpips` [docs/en/user_guides/aigc/t2i.md:14-26]().

Sources: [evalscope/api/metric/metric.py:10-72](), [evalscope/metrics/__init__.py:16-55](), [docs/en/user_guides/aigc/t2i.md:14-26]()

---

## Specialized Evaluation Adapters

### Text-to-Image (T2I) Scoring
The `Text2ImageAdapter` overrides `match_score` to handle image generation metrics. It saves generated images to disk and calculates metrics like `PickScore` or `CLIPScore` using the generated image path and the original prompt [evalscope/api/benchmark/adapters/text2image_adapter.py:132-182](). For AIGC metrics requiring a reference image (like `ssim`, `psnr`, or `lpips`), the adapter resolves the reference path via `_resolve_reference_image` [evalscope/api/benchmark/adapters/text2image_adapter.py:162-164]().

### ToolBench Scoring
Tool evaluation requires multi-dimensional metrics calculated in `calculate_metrics()` [evalscope/benchmarks/tool_bench/utils.py:134-202]():
*   `Act.EM`: Action Exact Match [evalscope/benchmarks/tool_bench/utils.py:196]().
*   `HalluRate`: Hallucination Rate for invalid tool calls [evalscope/benchmarks/tool_bench/utils.py:198]().
*   `Easy_F1` / `Hard_F1`: Parameter matching accuracy for action inputs [evalscope/benchmarks/tool_bench/utils.py:200-201]().

Sources: [evalscope/api/benchmark/adapters/text2image_adapter.py:132-182](), [evalscope/benchmarks/tool_bench/utils.py:134-202]()

---

## Score Aggregation Strategies

Aggregation transforms a list of `SampleScore` objects into `AggScore` summaries via the `Aggregator` interface [evalscope/api/metric/scorer.py:2-2]().

*   **Mean**: Simple average of scores [evalscope/metrics/__init__.py:26-26]().
*   **ClippedMean**: Mean calculation with outliers clipped [evalscope/metrics/__init__.py:27-27]().
*   **Pass@k / Vote@k**: Probability-based aggregation for code or reasoning benchmarks [evalscope/metrics/__init__.py:28-30]().
*   **Fine-grained Aggregation**: Used in `EvalMuseAdapter` to aggregate scores by category (e.g., activity, object, location) extracted from metric names [evalscope/benchmarks/text2image/evalmuse_adapter.py:95-108]().

For details on mathematical implementations, see [Score Aggregation](#9.2).

Sources: [evalscope/metrics/__init__.py:25-31](), [evalscope/benchmarks/text2image/evalmuse_adapter.py:95-108]()

---

## Key Methods Summary

| Method | Location | Purpose |
|---|---|---|
| `filter_prediction()` | [evalscope/api/benchmark/adapters/default_data_adapter.py:472]() | Apply filters to raw model output |
| `extract_answer()` | [evalscope/api/benchmark/adapters/default_data_adapter.py:494]() | Extract final answer from filtered prediction |
| `match_score()` | [evalscope/api/benchmark/adapters/default_data_adapter.py:510]() | Calculate rule-based metrics for one sample |
| `batch_calculate_metrics()` | [evalscope/api/benchmark/adapters/default_data_adapter.py:653]() | Complete metric calculation for batch |
| `aggregate_scores()` | [evalscope/api/benchmark/adapters/default_data_adapter.py:687]() | Aggregate sample scores into summary statistics |
| `register_metric()` | [evalscope/api/registry.py:8]() | Register a new metric class |

Sources: [evalscope/api/benchmark/adapters/default_data_adapter.py:458-710](), [evalscope/api/registry.py:8-8]()

---

