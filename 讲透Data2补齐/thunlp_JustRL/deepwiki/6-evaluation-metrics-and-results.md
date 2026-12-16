<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/JustRL · page 6 Evaluation Metrics and Results · fetched 2026-11-22 -->

# Evaluation Metrics and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/grade.py](evals/grade.py)

</details>



## Purpose and Scope

This document explains the evaluation metrics computed by the JustRL grading system and how to interpret the results. The grading pipeline processes generated solutions stored in JSONL files and computes seven key metrics that assess correctness, diversity, and output quality. For details on how solutions are generated, see [Generation Phase](#3.1). For information on the verification strategies used to determine correctness, see [Hybrid Verification System](#3.3).

**Sources**: [evals/grade.py:122-131](), [README.md:126-148]()

---

## Metrics Overview

The grading system computes seven metrics for each benchmark, organized into three categories:

| Category | Metric | Type | Purpose |
|----------|--------|------|---------|
| **Correctness** | `mean_score` | float [0,1] | Average correctness across all N generations per problem |
| | `best_score` | float [0,1] | Pass@N accuracy using the best generation per problem |
| **Quality** | `distinct_4gram` | float [0,1] | Response diversity measured by unique 4-gram ratio |
| | `solve_none` | int | Count of problems where all N generations failed |
| | `solve_all` | int | Count of problems where all N generations succeeded |
| **Format** | `avg_output_length` | float | Average token count per response |
| | `format_error_rollouts` | int | Count of responses missing `\boxed{}` answer markers |

All metrics are computed per benchmark and aggregated in `grading_results.json`, which contains a list of result objects with embedded hyperparameters.

**Sources**: [evals/grade.py:122-131](), [evals/grade.py:219-231]()

---

## Metrics Computation Pipeline

```mermaid
flowchart TD
    subgraph "Input: JSONL Files"
        JSONL["*.jsonl files<br/>example_id + responses + gt"]
    end
    
    subgraph "Phase 1: Verification (per response)"
        PARSE["Parse responses<br/>Extract boxed answers"]
        RULE["grade_answer_verl()<br/>Rule-based verification"]
        MODEL["CompassVerifier-3B<br/>Model-based verification<br/>(batch processed)"]
        SCORES["final_scores list<br/>Binary correctness per response"]
    end
    
    subgraph "Phase 2: Aggregation (per problem)"
        AVG["Compute avg_scores<br/>sum(scores[i:i+N]) / N"]
        BEST["Compute best<br/>max(scores[i:i+N])"]
        DIV["Compute get_diverse_score()<br/>distinct 4-grams / total 4-grams"]
    end
    
    subgraph "Phase 3: Final Metrics"
        MEAN["mean_score<br/>sum(avg_scores) / len(avg_scores)"]
        BESTN["best_score<br/>sum(best) / len(best)"]
        DISTINCT["distinct_4gram<br/>sum(diverse) / len(diverse)"]
        NONE["solve_none<br/>count(avg_score == 0)"]
        ALL["solve_all<br/>count(avg_score == 1)"]
        LEN["avg_output_length<br/>sum(lengths) / len(lengths)"]
        FMT["format_error_rollouts<br/>sum('boxed' not in response)"]
    end
    
    subgraph "Output"
        JSON["grading_results.json<br/>List of result dicts"]
    end
    
    JSONL --> PARSE
    PARSE --> RULE
    RULE -->|"score=True"| SCORES
    RULE -->|"score=False"| MODEL
    MODEL --> SCORES
    
    SCORES --> AVG
    SCORES --> BEST
    PARSE --> DIV
    
    AVG --> MEAN
    AVG --> NONE
    AVG --> ALL
    BEST --> BESTN
    DIV --> DISTINCT
    PARSE --> LEN
    PARSE --> FMT
    
    MEAN & BESTN & DISTINCT & NONE & ALL & LEN & FMT --> JSON
```

**Diagram: End-to-end metrics computation flow from JSONL files to final JSON output**

The pipeline operates in three phases:

1. **Verification Phase**: Each response is verified using [utils.grade_answer_verl()]() for rule-based checking, falling back to CompassVerifier-3B for model-based verification when rules are inconclusive. This produces a binary correctness score per response.

2. **Aggregation Phase**: Responses are grouped by problem (N responses per problem), and per-problem statistics are computed: average correctness, best-of-N correctness, and diversity scores.

3. **Final Metrics Phase**: Per-problem statistics are aggregated across all problems in the benchmark to produce the seven final metrics.

**Sources**: [evals/grade.py:148-238](), [evals/grade.py:77-92]()

---

## Correctness Metrics

### mean_score

**Definition**: The average correctness rate across all N generations for all problems.

**Calculation**:
```
avg_scores = [sum(final_scores[i:i+N]) / N for i in range(0, len(final_scores), N)]
mean_score = sum(avg_scores) / len(avg_scores)
```

**Interpretation**: Represents the expected correctness if you randomly sample one generation per problem. A `mean_score` of 0.52 means the model produces correct answers 52% of the time on average. This metric is sensitive to consistency—models that produce many correct solutions per problem will score higher than models that only occasionally get lucky.

**Code Reference**: [evals/grade.py:219](), [evals/grade.py:225]()

---

### best_score

**Definition**: The Pass@N accuracy, measuring the fraction of problems where at least one of N generations is correct.

**Calculation**:
```
best = [max(final_scores[i:i+N]) for i in range(0, len(final_scores), N)]
best_score = sum(best) / len(best)
```

**Interpretation**: Represents problem-solving capability when you can choose the best answer from N attempts. This is the primary metric reported in the README tables. A `best_score` of 0.69 with N=32 (written as "69.69 (@32)") means the model solved 69.69% of problems when generating 32 solutions per problem. Higher N increases `best_score` by providing more opportunities to find a correct solution.

**Code Reference**: [evals/grade.py:220](), [evals/grade.py:227]()

---

## Quality Metrics

### distinct_4gram

**Definition**: The diversity of generated responses, measured as the ratio of unique 4-grams to total 4-grams across all responses for a problem.

**Calculation**:
```python
def get_diverse_score(sequences, n=4):
    distinct_ngrams = set()
    total_ngrams = 0
    for seq in sequences:
        tokens = seq.split()
        for i in range(len(tokens) - n + 1):
            ngram = tuple(tokens[i:i + n])
            distinct_ngrams.add(ngram)
            total_ngrams += 1
    return len(distinct_ngrams) / total_ngrams if total_ngrams > 0 else 0

diverse = [get_diverse_score(responses_list) for problem in df]
distinct_4gram = sum(diverse) / len(diverse)
```

**Interpretation**: Measures how diverse the model's responses are. A score of 1.0 means every 4-gram is unique (maximum diversity), while scores near 0 indicate highly repetitive responses. Low diversity can signal mode collapse or memorization. Typical values range from 0.7-0.9 for healthy models.

**Code Reference**: [evals/grade.py:56-75](), [evals/grade.py:181](), [evals/grade.py:226]()

---

### solve_none and solve_all

**Definition**: 
- `solve_none`: Count of problems where all N generations failed (avg_score = 0)
- `solve_all`: Count of problems where all N generations succeeded (avg_score = 1)

**Calculation**:
```python
solve_none = sum(1 for avg_score in avg_scores if avg_score == 0)
solve_all = sum(1 for avg_score in avg_scores if avg_score == 1)
```

**Interpretation**: These metrics identify problem difficulty extremes:
- High `solve_none` indicates many problems are beyond the model's capability
- High `solve_all` indicates many problems are trivially easy for the model
- An ideal challenging benchmark has both values relatively low, with most problems in the middle range (some correct, some incorrect generations)

**Code Reference**: [evals/grade.py:222-223](), [evals/grade.py:228-229]()

---

## Format Metrics

### avg_output_length

**Definition**: The average token count per generated response, calculated using the model's tokenizer if available.

**Calculation**:
```python
response_lengths = [get_len(response) for response in responses_list]
avg_output_length = sum(response_lengths) / len(response_lengths)
```

**Note**: This metric requires `length_tokenizer` to be initialized. In the current implementation [evals/grade.py:51](), it is set to `None`, resulting in default values of 0. To enable length tracking, uncomment and configure the tokenizer.

**Interpretation**: Tracks output verbosity. Longer responses may indicate more detailed reasoning (desirable) or repetitive content (undesirable). Compare with `distinct_4gram` to distinguish these cases.

**Code Reference**: [evals/grade.py:51-54](), [evals/grade.py:159-162](), [evals/grade.py:230]()

---

### format_error_rollouts

**Definition**: Count of responses that do not contain the `\boxed{}` LaTeX command for marking final answers.

**Calculation**:
```python
not_formated = ["boxed" not in response for response in responses_list]
without_boxed += sum(not_formated)
format_error_rollouts = without_boxed
```

**Interpretation**: Measures format compliance. The evaluation system expects answers wrapped in `\boxed{}` for extraction. High values indicate the model fails to follow output formatting conventions, which can lead to verification failures even if the reasoning is correct. This is distinct from correctness—a response can have `format_error` but still be graded if the answer is extractable through other means.

**Code Reference**: [evals/grade.py:163-164](), [evals/grade.py:231]()

---

## Results Data Structure

```mermaid
graph TB
    subgraph "grading_results.json"
        ROOT["List of result objects<br/>(one per benchmark)"]
    end
    
    subgraph "Result Object Structure"
        HP["hyperparameters<br/>{task_name, temperature, top_p, n, max_tokens}"]
        MS["mean_score: float"]
        BS["best_score: float"]
        D4["distinct_4gram: float"]
        SN["solve_none: int"]
        SA["solve_all: int"]
        AL["avg_output_length: float"]
        FE["format_error_rollouts: int"]
    end
    
    subgraph "Hyperparameters Dict"
        TN["task_name<br/>e.g., 'aime24'"]
        TEMP["temperature<br/>e.g., '0.7'"]
        TOPP["top_p<br/>e.g., '0.9'"]
        N["n<br/>e.g., '32'"]
        MT["max_tokens<br/>e.g., '31744'"]
    end
    
    ROOT --> HP
    ROOT --> MS
    ROOT --> BS
    ROOT --> D4
    ROOT --> SN
    ROOT --> SA
    ROOT --> AL
    ROOT --> FE
    
    HP --> TN
    HP --> TEMP
    HP --> TOPP
    HP --> N
    HP --> MT
```

**Diagram: JSON output structure showing nested hyperparameters and metric fields**

Each entry in the results list corresponds to one benchmark evaluation, with hyperparameters parsed from the JSONL filename using the regex pattern:
```
_t{temperature}_p{top_p}_n{n}-MNT{max_tokens}.jsonl
```

**Sources**: [evals/grade.py:94-101](), [evals/grade.py:122-131](), [evals/grade.py:249-250]()

---

## Performance Results

### JustRL-DeepSeek-1.5B Results

The following table shows evaluation results for `JustRL-DeepSeek-1.5B`, trained from `DeepSeek-R1-Distill-Qwen-1.5B`. All metrics use `best_score` (Pass@N accuracy) with N specified in parentheses.

| Model | AIME24 (@32) | AIME25 (@32) | AMC23 (@32) | MATH-500 (@4) | Minerva (@4) | OlympiadBench (@4) | HMMT25 (@32) | BRUMO25 (@32) | CMIMC25 (@32) | Avg |
|-------|--------------|--------------|-------------|---------------|--------------|--------------------|--------------|--------------|--------------|----|
| DeepSeek-R1-Distill-1.5B | 29.90 | 22.40 | 63.82 | 84.90 | 34.65 | 45.95 | 13.44 | 30.94 | 12.89 | 37.65 |
| DeepScaleR-1.5B-Preview | 40.21 | 28.65 | 73.83 | 89.30 | 39.34 | 52.79 | 18.96 | 40.00 | 21.00 | 44.88 |
| ProRL-V2 | 51.87 | 35.73 | 88.75 | 92.00 | 49.03 | 67.84 | 19.38 | 47.29 | **25.86** | 53.08 |
| BroRL | **57.50** | 36.88 | / | **92.14** | 49.08 | 61.54 | / | / | / | / |
| **JustRL-DeepSeek-1.5B** | 52.60 | **38.75** | **91.02** | 91.65 | **51.47** | **67.99** | **21.98** | **52.71** | 25.63 | **54.87** |

**Key Observations**:
- **Average Performance**: JustRL achieves 54.87% average across 9 benchmarks, the highest among all models
- **Benchmark Coverage**: JustRL is the only model evaluated on all 9 benchmarks, enabling complete comparison
- **Consistent Improvements**: Exceeds base model (DeepSeek-R1-Distill-1.5B) by 17.22 percentage points on average
- **Competition Strength**: Particularly strong on recent competitions (BRUMO25: 52.71%, HMMT25: 21.98%)

**Sources**: [README.md:128-135]()

---

### JustRL-Nemotron-1.5B Results

The following table shows evaluation results for `JustRL-Nemotron-1.5B`, trained from `OpenMath-Nemotron-1.5B`:

| Model | AIME24 (@32) | AIME25 (@32) | AMC23 (@32) | MATH-500 (@4) | Minerva (@4) | OlympiadBench (@4) | HMMT25 (@32) | BRUMO25 (@32) | CMIMC25 (@32) | Avg |
|-------|--------------|--------------|-------------|---------------|--------------|--------------------|--------------|--------------|--------------|----|
| OpenMath-Nemotron-1.5B | 58.75 | 48.44 | 90.55 | 92.40 | 26.93 | 71.70 | 30.10 | 61.67 | 30.08 | 56.74 |
| QUESTA-Nemotron-1.5B | **71.56** | 62.08 | 93.44 | 92.95 | **32.08** | 72.28 | **40.94** | **67.50** | 41.48 | 63.81 |
| **JustRL-Nemotron-1.5B** | 69.69 | **62.92** | **96.02** | **94.15** | 30.24 | **76.59** | 40.63 | 66.88 | **41.72** | **64.32** |

**Key Observations**:
- **Average Performance**: JustRL achieves 64.32%, outperforming QUESTA's 63.81%
- **Strong Base**: Benefits from OpenMath-Nemotron-1.5B's strong initial performance (56.74%)
- **Competitive Across Benchmarks**: Leads on 5 of 9 benchmarks despite using simpler training recipe
- **AMC Dominance**: Achieves 96.02% on AMC23, highest score across all benchmarks and models

**Sources**: [README.md:141-145]()

---

## Interpreting Metrics: Correctness vs. Diversity Trade-offs

```mermaid
graph LR
    subgraph "Metric Relationships"
        MS["mean_score<br/>Average correctness"]
        BS["best_score<br/>Pass@N accuracy"]
        D4["distinct_4gram<br/>Response diversity"]
    end
    
    subgraph "Interpretation Patterns"
        P1["High mean_score + High best_score<br/>Consistent, reliable model"]
        P2["Low mean_score + High best_score<br/>Success through exploration"]
        P3["High mean_score + Low distinct_4gram<br/>Potential mode collapse"]
        P4["Low mean_score + High distinct_4gram<br/>Creative but inaccurate"]
    end
    
    MS --> P1
    BS --> P1
    MS --> P2
    BS --> P2
    MS --> P3
    D4 --> P3
    MS --> P4
    D4 --> P4
    
    P1 -.->|"Ideal scenario"| BEST["Best overall<br/>performance"]
    P2 -.->|"Acceptable with<br/>high N"| GOOD["Good for<br/>Pass@N tasks"]
    P3 -.->|"Warning sign"| CONCERN["Risk of<br/>memorization"]
    P4 -.->|"Needs improvement"| POOR["Training<br/>instability"]
```

**Diagram: Understanding metric combinations and their implications**

### Analyzing Metric Combinations

**High mean_score + High best_score** (e.g., 0.52 mean, 0.70 best):
- Indicates a consistent model that frequently produces correct answers
- The gap between mean and best is reasonable (0.18), showing some variance
- This is the ideal scenario for production use

**Low mean_score + High best_score** (e.g., 0.15 mean, 0.65 best):
- Model achieves correctness through exploration rather than consistency
- Large gap indicates high variance in response quality
- Requires large N to achieve good Pass@N performance
- Common in early training or with aggressive exploration parameters

**High mean_score + Low distinct_4gram** (e.g., 0.60 mean, 0.30 diversity):
- Warning sign of mode collapse or memorization
- Model produces repetitive, similar responses
- May indicate overfitting to training data patterns
- Diversity metrics below 0.7 warrant investigation

**Low mean_score + High distinct_4gram** (e.g., 0.20 mean, 0.90 diversity):
- Model explores solution space creatively but lacks accuracy
- May indicate training instability or excessive temperature
- Often seen when verification rewards are not well-calibrated

**Sources**: [evals/grade.py:219-231]()

---

## Computational Efficiency Considerations

The README emphasizes that JustRL's competitive performance comes with computational efficiency:

**JustRL-DeepSeek-1.5B**:
- Matches 50% of ProRL-V2's compute budget
- Uses single-stage training with fixed hyperparameters
- BroRL requires 4.9× more compute through 512 rollouts per example (vs. JustRL's typical 4-32)
- Achieves 54.87% average vs. ProRL-V2's 53.08%

**JustRL-Nemotron-1.5B**:
- Uses 2× less compute than QUESTA
- Achieves 64.32% vs. QUESTA's 63.81%
- No complex curriculum design required

This efficiency-performance trade-off is reflected in the evaluation metrics: JustRL uses N=32 for competition benchmarks and N=4 for standard benchmarks, while some baselines use N=64 or higher. The `hyperparameters.n` field in results tracks this configuration.

**Sources**: [README.md:137-147]()

---

## Metrics Summary Reference

```mermaid
graph TB
    subgraph "Primary Metrics (Report These)"
        BESTN["best_score<br/>Pass@N accuracy<br/>Main result metric"]
        MEANN["mean_score<br/>Average correctness<br/>Consistency indicator"]
    end
    
    subgraph "Secondary Metrics (Quality Checks)"
        DIVN["distinct_4gram<br/>Response diversity<br/>Should be > 0.7"]
        SOLVEA["solve_all<br/>Trivially easy problems<br/>Should be low"]
        SOLVEN["solve_none<br/>Impossible problems<br/>Should be low"]
    end
    
    subgraph "Diagnostic Metrics"
        FMTN["format_error_rollouts<br/>Missing boxed answers<br/>Format compliance"]
        LENN["avg_output_length<br/>Token count<br/>Verbosity tracking"]
    end
    
    BESTN -.->|"Primary"| REPORT["Report in<br/>result tables"]
    MEANN -.->|"Secondary"| REPORT
    
    DIVN -.->|"Validate"| CHECK["Quality<br/>assurance"]
    SOLVEA -.->|"Validate"| CHECK
    SOLVEN -.->|"Validate"| CHECK
    
    FMTN -.->|"Debug"| TROUBLE["Troubleshooting"]
    LENN -.->|"Debug"| TROUBLE
```

**Diagram: Metric hierarchy showing reporting priorities and use cases**

When reporting results:
1. **Always report**: `best_score` with N value (e.g., "69.69 (@32)")
2. **Include when available**: `mean_score` to show consistency
3. **Check during development**: `distinct_4gram` should remain > 0.7
4. **Use for debugging**: `format_error_rollouts` and problem-level statistics (`solve_none`, `solve_all`)

For details on how to access and interpret the output files containing these metrics, see [Output Files and Directory Structure](#9).

**Sources**: [evals/grade.py:122-131](), [README.md:126-148]()

---

