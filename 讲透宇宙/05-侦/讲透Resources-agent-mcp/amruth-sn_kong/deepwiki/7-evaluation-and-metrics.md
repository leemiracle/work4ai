<!-- source: DeepWiki mcp.deepwiki.com · repo amruth-sn/kong · page 7 Evaluation and Metrics · fetched 2026-11-16 -->

# Evaluation and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/__main__.py](kong/__main__.py)
- [kong/evals/__init__.py](kong/evals/__init__.py)
- [kong/evals/harness.py](kong/evals/harness.py)
- [kong/evals/metrics.py](kong/evals/metrics.py)
- [tests/test_evals.py](tests/test_evals.py)

</details>



This document describes Kong's evaluation framework for assessing analysis quality against ground truth source code. The evaluation system compares Kong's analysis output (`analysis.json`) with original C source code to compute accuracy metrics for function names and type signatures.

For detailed information on specific metrics algorithms and matching logic, see [Evaluation Framework](#7.1). For guidance on interpreting results and confidence levels, see [Interpreting Results](#7.2).

## Purpose and Scope

Kong's evaluation system serves two primary purposes:

1. **Quality Assessment**: Quantitatively measure how accurately Kong reverse engineers stripped binaries by comparing its output against known-good source code.
2. **Regression Testing**: Track improvements or regressions in analysis quality across different versions of Kong or changes to prompts and models.

The evaluation framework consists of a CLI command (`kong eval`), ground truth extraction from C source files via `extract_ground_truth` [kong/evals/harness.py:40-52](), a greedy function matching algorithm `match_functions` [kong/evals/metrics.py:187-218](), and two core metrics: symbol accuracy and type accuracy.

**Sources**: [kong/__main__.py:276-305](), [kong/evals/harness.py:1-106]()

## Evaluation Pipeline Architecture

The evaluation pipeline processes Kong's analysis output and ground truth source code through several stages to produce a scored report.

```mermaid
flowchart TD
    Input1["analysis.json<br/>(Kong output)"]
    Input2["source.c<br/>(Ground truth)"]
    
    LoadAnalysis["load_analysis()<br/>kong/evals/harness.py:55"]
    ExtractTruth["extract_ground_truth()<br/>kong/evals/harness.py:40"]
    
    PredList["Predicted Functions<br/>list[dict]"]
    TruthList["Ground Truth Functions<br/>list[dict]"]
    
    MatchFunc["match_functions()<br/>kong/evals/metrics.py:187<br/>Greedy best-match pairing"]
    
    Matches["Matched Pairs<br/>list[tuple[pred, truth, score]]"]
    
    ScoreSymbol["symbol_accuracy()<br/>kong/evals/metrics.py:71"]
    ScoreType["type_accuracy()<br/>kong/evals/metrics.py:151"]
    
    Scorecard["Scorecard<br/>- symbol_accuracy<br/>- type_accuracy<br/>- per_function details<br/>- llm_calls, cost, duration"]
    
    Display["CLI Output<br/>Summary + Per-Function Scores"]
    
    Input1 --> LoadAnalysis
    Input2 --> ExtractTruth
    
    LoadAnalysis --> PredList
    ExtractTruth --> TruthList
    
    PredList --> MatchFunc
    TruthList --> MatchFunc
    
    MatchFunc --> Matches
    
    Matches --> ScoreSymbol
    Matches --> ScoreType
    
    ScoreSymbol --> Scorecard
    ScoreType --> Scorecard
    
    Scorecard --> Display
```

**Pipeline Flow**:

| Stage | Input | Output | Purpose |
|-------|-------|--------|---------|
| Load Analysis | `analysis.json` | `list[dict]` with predicted names/signatures | Parse Kong's analysis results via `load_analysis` [kong/evals/harness.py:55-59]() |
| Extract Truth | `source.c` | `list[dict]` with actual names/signatures | Parse ground truth functions via `extract_ground_truth` [kong/evals/harness.py:40-52]() |
| Match Functions | Predicted + Truth lists | Paired tuples | Align predicted functions to truth via `match_functions` [kong/evals/metrics.py:187-218]() |
| Score Symbols | Matched pairs | Per-function symbol scores | Measure name accuracy via `symbol_accuracy` [kong/evals/metrics.py:71-106]() |
| Score Types | Matched pairs | Per-function type scores | Measure signature accuracy via `type_accuracy` [kong/evals/metrics.py:151-184]() |
| Aggregate | All scores + metadata | `Scorecard` | Compute averages and collect stats in `score` [kong/evals/harness.py:61-105]() |

**Sources**: [kong/evals/harness.py:61-105](), [kong/evals/metrics.py:187-218](), [kong/__main__.py:276-305]()

## Evaluation Command

The `kong eval` command provides the CLI interface to the evaluation system. It is implemented within the main CLI group [kong/__main__.py:129-150]().

### Command Syntax

```bash
kong eval <analysis.json> <source.c>
```

### Arguments

- `analysis_json`: Path to Kong's analysis output file (JSON format).
- `source_file`: Path to ground truth C source code.

### Output Format

The command produces a structured report containing averages and per-function details. The match indicator logic classifies results based on `symbol_accuracy`:
- **OK**: Symbol accuracy ≥ 0.8.
- **~~**: Symbol accuracy > 0 but < 0.8.
- **NO**: Symbol accuracy = 0 (no match).

**Sources**: [kong/__main__.py:276-305](), [kong/evals/harness.py:61-105]()

## Ground Truth Extraction

Kong extracts ground truth function signatures from C source files using regex-based parsing defined by `_FUNC_PATTERN` [kong/evals/harness.py:31-37]().

### Extraction Process

```mermaid
flowchart LR
    Source["C Source File"]
    Pattern["_FUNC_PATTERN<br/>Regex Matcher<br/>kong/evals/harness.py:31"]
    
    Matches["Function Matches"]
    
    Extract["Extract Components:<br/>- Return type<br/>- Function name<br/>- Parameters"]
    
    Truth["GroundTruth<br/>functions: list[dict]"]
    
    Source --> Pattern
    Pattern --> Matches
    Matches --> Extract
    Extract --> Truth
```

### Pattern Matching

The extraction uses a multi-line regex pattern [kong/evals/harness.py:31-37] that captures:
- Optional `static` keyword.
- Return type (including pointers).
- Function name.
- Parameter string.

### Supported Constructs

| Construct | Example | Extracted Components |
|-----------|---------|----------------------|
| Basic function | `int add(int a, int b) {` | `name: "add"`, `signature: "int add(int a, int b)"` |
| Static function | `static void helper(void) {` | `name: "helper"`, `signature: "void helper(void)"` |
| Pointer return | `char *strdup(const char *s) {` | `name: "strdup"`, `signature: "char * strdup(const char * s)"` |

**Sources**: [kong/evals/harness.py:31-52](), [tests/test_evals.py:186-224]()

## Function Matching Algorithm

Kong uses a greedy best-match algorithm in `match_functions` [kong/evals/metrics.py:187-218]() to pair predicted functions with ground truth functions based on `symbol_accuracy`.

### Matching Strategy

```mermaid
flowchart TD
    Predicted["Predicted Functions<br/>N items"]
    Truth["Truth Functions<br/>M items"]
    
    CartesianPairs["Generate All Pairs<br/>N × M pairs"]
    
    ComputeScores["Compute symbol_accuracy<br/>for each pair"]
    
    ScoredPairs["Scored Pairs<br/>list[(pred_idx, truth_idx, score)]"]
    
    SortDesc["Sort by score<br/>(descending)"]
    
    GreedyMatch["Greedy Selection<br/>Skip if pred or truth already matched<br/>Skip if score = 0"]
    
    MatchedPairs["Final Matches<br/>list[(pred, truth, score)]"]
    
    UnmatchedPred["Unmatched Predictions<br/>paired with None"]
    
    Predicted --> CartesianPairs
    Truth --> CartesianPairs
    
    CartesianPairs --> ComputeScores
    ComputeScores --> ScoredPairs
    ScoredPairs --> SortDesc
    SortDesc --> GreedyMatch
    GreedyMatch --> MatchedPairs
    GreedyMatch --> UnmatchedPred
```

### Algorithm Properties

- **Greedy Assignment**: Pairs are sorted by score descending [kong/evals/metrics.py:201]().
- **No Reuse**: Each truth index is tracked in `used_truth_indices` to ensure one-to-one matching [kong/evals/metrics.py:192-210]().
- **Zero-Score Filtering**: Matches are only made if `sc > 0.0` [kong/evals/metrics.py:207]().
- **Unmatched Handling**: Predictions without a valid truth match are paired with `None` [kong/evals/metrics.py:216]().

**Sources**: [kong/evals/metrics.py:187-218](), [tests/test_evals.py:267-294]()

## Scoring Metrics

Kong computes two primary accuracy metrics: symbol accuracy and type accuracy.

### Symbol Accuracy

Symbol accuracy [kong/evals/metrics.py:71-106]() measures semantic similarity between names using tokenization and synonym expansion.

#### Normalization Pipeline

The `_normalize_name` function [kong/evals/metrics.py:43-51]() performs:
1. Underscore replacement.
2. camelCase/PascalCase splitting via regex.
3. Lowercasing.
4. Noise word removal (e.g., "of", "the", "and") [kong/evals/metrics.py:27]().

#### Synonym Handling

Kong uses `_SYNONYM_GROUPS` [kong/evals/metrics.py:8-20]() to recognize equivalent terms like `search`/`find` or `buffer`/`buf`. The `_synonym_recall` function [kong/evals/metrics.py:60-68]() calculates the fraction of truth tokens covered by the prediction (exact or synonym).

#### Scoring Tiers

| Condition | Score |
|-----------|-------|
| Exact string match | `1.0` |
| Same token set, different order | `0.9` |
| All truth tokens present (superset) | `0.8` |
| Partial overlap | `recall * 0.7` |
| No overlap | `0.0` |

**Sources**: [kong/evals/metrics.py:8-106](), [tests/test_evals.py:29-97]()

### Type Accuracy

Type accuracy [kong/evals/metrics.py:151-184]() scores predicted signatures against ground truth, resolving Ghidra-specific types via `_TYPE_ALIASES` [kong/evals/metrics.py:29-40]().

#### Type Normalization

The `_normalize_type` function [kong/evals/metrics.py:109-121]():
- Strips qualifiers (`const`, `unsigned`, `signed`).
- Resolves aliases (e.g., `undefined4` → `int`, `byte` → `char`).
- Preserves pointer stars.

#### Scoring Components

Type accuracy is a weighted sum [kong/evals/metrics.py:166-184]():
1. **Return Type Match**: `0.4` if normalized return types match.
2. **Param Count Match**: `0.3` if number of parameters is identical.
3. **Param Type Match**: Up to `0.3` based on the ratio of matching parameter types.

**Sources**: [kong/evals/metrics.py:109-184](), [tests/test_evals.py:99-184]()

## Scorecard Data Structure

The `Scorecard` dataclass [kong/evals/harness.py:19-28]() aggregates all metrics and metadata for a binary analysis.

| Field | Description |
|-------|-------------|
| `binary` | Name of the binary analyzed |
| `symbol_accuracy` | Average symbol score across matched functions |
| `type_accuracy` | Average type score across matched functions |
| `llm_calls` | Total number of LLM interactions [kong/evals/harness.py:102]() |
| `duration_seconds` | Wall-clock time for analysis [kong/evals/harness.py:103]() |
| `cost_usd` | Estimated cost of LLM usage [kong/evals/harness.py:104]() |

**Sources**: [kong/evals/harness.py:19-28](), [kong/evals/harness.py:61-105]()

---

