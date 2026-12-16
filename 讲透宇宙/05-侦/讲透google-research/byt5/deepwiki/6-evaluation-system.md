<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/byt5 · page 6 Evaluation System · fetched 2026-11-24 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/metrics.py](byt5/metrics.py)
- [byt5/metrics_test.py](byt5/metrics_test.py)

</details>



## Purpose and Scope

This document provides an overview of the evaluation system used to assess ByT5 model performance on downstream tasks. The evaluation system consists of custom metric implementations for byte-level model evaluation and a comprehensive testing infrastructure to ensure metric correctness.

This page covers the overall evaluation architecture and how metrics integrate with the task registry. For detailed documentation of individual metric implementations, see [Metrics Implementation](#6.1). For information about metric validation and testing, see [Metrics Testing](#6.2). For information about how tasks use these metrics, see [Task Registry](#3.1).

**Sources:** [byt5/metrics.py:1-123](), [byt5/metrics_test.py:1-76]()

## Overview

The evaluation system provides three primary metrics optimized for character-level and byte-level text generation:

| Metric | Function | Use Case | Normalization |
|--------|----------|----------|---------------|
| **CER** | `cer()` | Grapheme-to-phoneme, morphological inflection | None |
| **BLEU-1** | `bleu1()` | Question answering (TweetQA) | Text normalization |
| **ROUGE** | `rouge()` | Summarization, question answering | Text normalization |

These metrics are registered with tasks in the task registry and are automatically computed during evaluation. The evaluation system is distinct from standard T5 metrics in that it provides byte-level and character-level evaluations suitable for tokenizer-free models.

**Sources:** [byt5/metrics.py:15-123]()

## System Architecture

The following diagram shows how the evaluation system integrates with the broader ByT5 architecture:

**Evaluation System Integration Architecture**

```mermaid
graph TB
    subgraph "Task Registration Layer"
        TaskRegistry["seqio.TaskRegistry"]
        Tasks["byt5/tasks.py<br/>Task definitions"]
        Sigmorphon["byt5/sigmorphon.py<br/>SIGMORPHON tasks"]
    end
    
    subgraph "Evaluation System"
        MetricsModule["byt5/metrics.py"]
        CER["cer()<br/>Character Error Rate"]
        BLEU1["bleu1()<br/>BLEU-1 with normalization"]
        ROUGE["rouge()<br/>ROUGE with normalization"]
        NormalizeText["_normalize_text()<br/>Text preprocessing"]
    end
    
    subgraph "Testing Infrastructure"
        MetricsTest["byt5/metrics_test.py"]
        CERTest["test_edit_distance()"]
        BLEU1Test["test_bleu1_full_match()<br/>test_bleu1_no_full_match()"]
        ROUGETest["test_rouge_full_match()<br/>test_rouge_no_match()"]
        NormTest["test_normalize_text()"]
    end
    
    subgraph "External Dependencies"
        NLTK["nltk.edit_distance<br/>nltk.translate.bleu_score"]
        T5Metrics["t5.evaluation.metrics.rouge"]
    end
    
    Tasks -->|"registers with<br/>metric_fns parameter"| TaskRegistry
    Sigmorphon -->|"registers with<br/>metric_fns parameter"| TaskRegistry
    
    TaskRegistry -->|"calls during evaluation"| MetricsModule
    
    MetricsModule --> CER
    MetricsModule --> BLEU1
    MetricsModule --> ROUGE
    
    BLEU1 --> NormalizeText
    ROUGE --> NormalizeText
    
    CER --> NLTK
    BLEU1 --> NLTK
    ROUGE --> T5Metrics
    
    MetricsTest --> CERTest
    MetricsTest --> BLEU1Test
    MetricsTest --> ROUGETest
    MetricsTest --> NormTest
    
    CERTest -.->|"validates"| CER
    BLEU1Test -.->|"validates"| BLEU1
    ROUGETest -.->|"validates"| ROUGE
    NormTest -.->|"validates"| NormalizeText
```

**Sources:** [byt5/metrics.py:1-123](), [byt5/metrics_test.py:1-76]()

## Metric Function Signatures

All evaluation metrics in the ByT5 system follow a consistent signature pattern:

**Metric Function Interface**

```mermaid
graph LR
    Input["targets: list[str]<br/>predictions: list[str]"]
    Function["Metric Function<br/>cer() / bleu1() / rouge()"]
    Output["dict[str, float]<br/>{'metric_name': value}"]
    
    Input --> Function
    Function --> Output
```

Each metric function accepts two arguments:
- `targets`: List of reference strings (ground truth)
- `predictions`: List of model-generated strings

Each function returns a dictionary with metric names as keys and scores as values. This allows multiple related metrics to be returned from a single function call (e.g., `rouge()` returns `rouge1`, `rouge2`, and `rougeLsum`).

**Sources:** [byt5/metrics.py:26-123]()

## Character Error Rate (CER)

The Character Error Rate metric is the primary evaluation metric for character-level generation tasks such as grapheme-to-phoneme conversion and morphological inflection.

### Computation Method

CER is calculated as:

```
CER = (Total Edit Distance) / (Total Target Characters)
```

Where edit distance is computed using the Levenshtein distance algorithm via `nltk.edit_distance()`. The metric aggregates across all examples in the evaluation set.

### Implementation Flow

**CER Calculation Flow**

```mermaid
flowchart TD
    Start["cer(targets, predictions)"]
    Init["Initialize:<br/>total_characters = 0<br/>total_edit_distance = 0"]
    Loop["For each target, prediction pair"]
    EditDist["Compute edit distance:<br/>nltk.edit_distance(target, prediction)"]
    Accumulate["Accumulate:<br/>total_edit_distance += distance<br/>total_characters += len(target)"]
    Check{"More pairs?"}
    Compute["CER = total_edit_distance / total_characters"]
    Return["Return {'cer': float(CER)}"]
    
    Start --> Init
    Init --> Loop
    Loop --> EditDist
    EditDist --> Accumulate
    Accumulate --> Check
    Check -->|"Yes"| Loop
    Check -->|"No"| Compute
    Compute --> Return
```

**Sources:** [byt5/metrics.py:26-56]()

## BLEU-1 with Normalization

The BLEU-1 metric is used specifically for the TweetQA task, with special text normalization adapted from the TweetQA paper.

### Normalization Pipeline

The `_normalize_text()` function performs the following transformations:

| Step | Operation | Example |
|------|-----------|---------|
| 1. Lowercase | Convert to lowercase | `"THIS"` → `"this"` |
| 2. Remove Punctuation | Strip all punctuation | `"string!"` → `"string"` |
| 3. Remove Articles | Remove "a", "an", "the" | `"a string"` → `"string"` |
| 4. Fix Whitespace | Collapse multiple spaces | `"this  is"` → `"this is"` |

**Text Normalization Process**

```mermaid
flowchart LR
    Input["Raw text:<br/>'THIS is a string!'"]
    Lower["Lowercase:<br/>'this is a string!'"]
    Punct["Remove punctuation:<br/>'this is a string'"]
    Articles["Remove articles:<br/>'this is string'"]
    Space["Fix whitespace:<br/>'this is string'"]
    Output["Normalized text"]
    
    Input --> Lower
    Lower --> Punct
    Punct --> Articles
    Articles --> Space
    Space --> Output
```

After normalization, BLEU-1 is computed using `nltk.translate.bleu_score.sentence_bleu()` with weights set to `(1, 0, 0, 0)` to count only unigrams.

**Sources:** [byt5/metrics.py:58-106]()

## ROUGE Metrics

The ROUGE metrics (`rouge1`, `rouge2`, `rougeLsum`) are used for summarization and some question-answering tasks. The implementation applies the same text normalization as BLEU-1, then delegates to T5's standard ROUGE implementation.

### Delegation to T5 Metrics

```mermaid
graph LR
    Input["targets, predictions"]
    Normalize["Apply _normalize_text()<br/>to all inputs"]
    T5Rouge["t5.evaluation.metrics.rouge()"]
    Output["{'rouge1': float,<br/>'rouge2': float,<br/>'rougeLsum': float}"]
    
    Input --> Normalize
    Normalize --> T5Rouge
    T5Rouge --> Output
```

The normalization ensures consistent evaluation by removing superficial differences (capitalization, punctuation, articles) that should not affect semantic equivalence.

**Sources:** [byt5/metrics.py:109-123]()

## Integration with Task Registry

Metrics are registered with tasks through the `metric_fns` parameter in task registration. The following table shows typical metric assignments:

| Task Type | Metric Function | Example Tasks |
|-----------|----------------|---------------|
| Grapheme-to-Phoneme | `[metrics.cer]` | SIGMORPHON G2P tasks |
| Morphological Inflection | `[metrics.cer]` | SIGMORPHON inflection tasks |
| Question Answering (TweetQA) | `[metrics.bleu1]` | TweetQA task |
| Summarization | `[metrics.rouge]` | XSum, CNN/DailyMail |
| Question Answering (Other) | `[t5_metrics.squad]` | SQuAD, XQuAD, MLQA |
| Natural Language Inference | `[t5_metrics.accuracy]` | XNLI, PAWS-X |

**Task-Metric Registration Pattern**

```mermaid
graph TB
    TaskDef["Task Definition in tasks.py"]
    MetricParam["metric_fns parameter"]
    MetricsList["List of metric functions"]
    CERFunc["metrics.cer"]
    BLEU1Func["metrics.bleu1"]
    ROUGEFunc["metrics.rouge"]
    T5Metrics["t5_metrics.accuracy<br/>t5_metrics.squad<br/>etc."]
    
    TaskDef --> MetricParam
    MetricParam --> MetricsList
    MetricsList --> CERFunc
    MetricsList --> BLEU1Func
    MetricsList --> ROUGEFunc
    MetricsList --> T5Metrics
    
    SeqIO["seqio.TaskRegistry.add()"]
    Evaluation["Automatic evaluation<br/>during training/fine-tuning"]
    
    MetricsList --> SeqIO
    SeqIO --> Evaluation
```

When a task is evaluated, the task registry automatically applies the registered metric functions to the model predictions and target outputs.

**Sources:** [byt5/metrics.py:1-123]()

## Testing Infrastructure

The evaluation system includes comprehensive unit tests to validate metric correctness. Each metric has dedicated test cases covering edge cases and normalization behavior.

### Test Coverage Matrix

| Metric | Test Functions | Coverage |
|--------|---------------|----------|
| **CER** | `test_edit_distance()` | Multi-example aggregation, edit distance calculation |
| **BLEU-1** | `test_bleu1_full_match()`<br/>`test_bleu1_no_full_match()` | Normalization effects, full matches, partial matches |
| **ROUGE** | `test_rouge_full_match()`<br/>`test_rouge_no_match()` | Normalization effects, full matches, empty predictions |
| **Normalization** | `test_normalize_text()` | Lowercase, punctuation removal, article removal, whitespace |

### Test Execution Flow

**Metrics Test Suite Architecture**

```mermaid
graph TB
    TestSuite["MetricsTest class<br/>(absltest.TestCase)"]
    
    subgraph "CER Tests"
        EditDistTest["test_edit_distance()"]
        EditDistLogic["Validates:<br/>7 edits / 10 chars = 0.7"]
    end
    
    subgraph "BLEU-1 Tests"
        FullMatch["test_bleu1_full_match()"]
        NoFullMatch["test_bleu1_no_full_match()"]
        BLEU1Logic["Validates:<br/>Normalization → 100.0<br/>Partial match → 75.0"]
    end
    
    subgraph "ROUGE Tests"
        RougeMatch["test_rouge_full_match()"]
        RougeNoMatch["test_rouge_no_match()"]
        RougeLogic["Validates:<br/>All metrics → 100<br/>Empty pred → 0.0"]
    end
    
    subgraph "Normalization Tests"
        NormTest["test_normalize_text()"]
        NormLogic["Validates:<br/>All transformations"]
    end
    
    TestSuite --> EditDistTest
    TestSuite --> FullMatch
    TestSuite --> NoFullMatch
    TestSuite --> RougeMatch
    TestSuite --> RougeNoMatch
    TestSuite --> NormTest
    
    EditDistTest --> EditDistLogic
    FullMatch --> BLEU1Logic
    NoFullMatch --> BLEU1Logic
    RougeMatch --> RougeLogic
    RougeNoMatch --> RougeLogic
    NormTest --> NormLogic
```

**Sources:** [byt5/metrics_test.py:1-76]()

## Execution Context

Metrics are executed in two primary contexts:

1. **During Training/Fine-tuning**: Metrics are computed on validation/test sets at evaluation steps specified by the training configuration
2. **Standalone Evaluation**: Metrics can be computed on saved predictions using the task registry evaluation infrastructure

The metrics are designed to handle batch evaluation efficiently, processing lists of predictions and targets rather than individual examples.

**Sources:** [byt5/metrics.py:1-123]()

## Summary

The ByT5 evaluation system provides three specialized metrics for byte-level model evaluation:

- **CER**: Character-level accuracy for generation tasks without normalization
- **BLEU-1**: Normalized unigram precision for question answering
- **ROUGE**: Normalized recall-oriented scoring for summarization

All metrics follow a consistent interface pattern and are integrated with the task registry through the `metric_fns` parameter. The testing infrastructure ensures metric correctness through comprehensive unit tests covering edge cases and normalization behavior.

For implementation details and code examples, see [Metrics Implementation](#6.1). For test case specifications, see [Metrics Testing](#6.2).

**Sources:** [byt5/metrics.py:1-123](), [byt5/metrics_test.py:1-76]()

---

