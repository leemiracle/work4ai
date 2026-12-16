<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/stt-benchmark · page 5 Semantic WER Evaluation · fetched 2026-11-25 -->

# Semantic WER Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)

</details>



## Purpose and Scope

This page explains how the STT Benchmark system evaluates transcription accuracy using **Semantic WER** (Word Error Rate), a novel approach that measures only errors that would impact downstream LLM applications. Unlike traditional WER, which treats all word differences equally, Semantic WER uses Claude to determine whether differences actually change meaning.

This page covers the evaluation methodology, normalization process, Claude-based comparison, and result storage. For details on specific aspects:
- For understanding what counts as an error, see [What Semantic WER Measures](#5.1)
- For the Claude prompt and reasoning process, see [Claude-Based Evaluation](#5.2)
- For interpreting WER percentages, see [WER Quality Tiers](#5.3)

**Sources:** [README.md:129-144](), [docs/cli.md:319-366]()

---

## Why Semantic WER

Traditional WER calculates errors by counting character-level edit distance between reference and hypothesis text. This approach has fundamental problems for evaluating STT quality in conversational AI:

| Traditional WER Problem | Example | Semantic WER Solution |
|------------------------|---------|----------------------|
| Contractions count as multiple errors | "don't" vs "do not" = 2 errors | Ignored - semantically identical |
| Punctuation differences penalized | "Hello." vs "Hello" = 1 error | Ignored - no meaning change |
| Equivalent phrasings treated as wrong | "gonna" vs "going to" = 2 errors | Ignored - equivalent meaning |
| Singular/plural treated equally to hallucinations | "license" vs "licenses" = same as nonsense | Weighted by semantic impact |

For voice agents using LLMs, what matters is whether the transcription preserves enough meaning for the LLM to understand user intent. Semantic WER measures this directly by asking Claude: "Would this difference confuse an LLM agent?"

**Sources:** [README.md:129-144]()

---

## Semantic WER Evaluation Pipeline

```mermaid
graph TB
    subgraph Input["Input Data"]
        GT["Ground Truth<br/>(ground_truths table)"]
        HYP["STT Transcription<br/>(benchmark_results.transcription)"]
    end
    
    subgraph Normalization["Normalization Layer"]
        NormRef["normalize_text()<br/>Reference normalization"]
        NormHyp["normalize_text()<br/>Hypothesis normalization"]
        
        NormOut["Normalized texts stored<br/>for auditability"]
    end
    
    subgraph Claude["Claude 3.5 Sonnet Evaluation"]
        Prompt["Semantic comparison prompt<br/>with evaluation rules"]
        Analysis["Claude determines:<br/>- Meaningful differences<br/>- Error classification<br/>- Reasoning trace"]
    end
    
    subgraph Calculation["WER Calculation"]
        Errors["Count errors:<br/>- Substitutions<br/>- Deletions<br/>- Insertions"]
        Formula["WER = total_errors / reference_words"]
    end
    
    subgraph Storage["Result Storage"]
        Metrics["wer_metrics table:<br/>- sample_id<br/>- service_name<br/>- wer (percentage)<br/>- error counts<br/>- reference_words"]
        
        Traces["semantic_wer_traces table:<br/>- Claude reasoning<br/>- Normalized texts<br/>- Timestamp"]
    end
    
    GT --> NormRef
    HYP --> NormHyp
    
    NormRef --> NormOut
    NormHyp --> NormOut
    
    NormOut --> Prompt
    Prompt --> Analysis
    
    Analysis --> Errors
    Errors --> Formula
    
    Formula --> Metrics
    Analysis --> Traces
    
    style Metrics fill:#f9f9f9
    style Traces fill:#f9f9f9
```

**Semantic WER Evaluation Pipeline**

The evaluation process consists of four stages:

1. **Normalization**: Both ground truth and hypothesis text are normalized using consistent rules
2. **Claude Evaluation**: Normalized texts are sent to Claude with a semantic comparison prompt
3. **Error Classification**: Claude identifies substitutions, deletions, and insertions that matter semantically
4. **Storage**: WER percentage and full reasoning traces are persisted to the database

**Sources:** [README.md:129-144](), [docs/cli.md:352-366]()

---

## Text Normalization

Before semantic comparison, both reference (ground truth) and hypothesis (STT output) texts are normalized to ensure Claude focuses on meaningful differences. The normalization process standardizes formatting while preserving semantic content.

### Normalization Rules

```mermaid
graph LR
    Raw["Raw Text"]
    
    subgraph normalize["normalize_text() function"]
        Lower["Lowercase conversion"]
        Strip["Whitespace trimming"]
        Punct["Punctuation removal"]
        Contract["Contraction expansion"]
        Clean["Cleanup artifacts"]
    end
    
    Normalized["Normalized Text"]
    
    Raw --> Lower
    Lower --> Strip
    Strip --> Punct
    Punct --> Contract
    Contract --> Clean
    Clean --> Normalized
    
    style Normalized fill:#f9f9f9
```

**Text Normalization Pipeline**

The normalized versions are **stored in the database** alongside the original text for full auditability. This allows:
- Debugging WER calculations by inspecting exactly what Claude compared
- Re-running evaluations with different normalization rules without re-transcribing
- Provider verification by sharing the normalized texts used in calculations

**Sources:** [docs/cli.md:473-488](), [README.md:129-144]()

---

## Claude-Based Semantic Comparison

The heart of Semantic WER is the Claude 3.5 Sonnet evaluation. Claude receives the normalized reference and hypothesis texts along with a carefully designed prompt that defines semantic equivalence rules.

### Evaluation Flow

```mermaid
graph TB
    subgraph Inputs["Input to Claude"]
        NormRef["Normalized Reference:<br/>'hello i need to book a flight'"]
        NormHyp["Normalized Hypothesis:<br/>'hello i need to book a flight'"]
        Rules["Evaluation Rules:<br/>- Ignore contractions<br/>- Ignore filler words<br/>- Count semantic changes<br/>- Count hallucinations"]
    end
    
    subgraph Claude["Claude 3.5 Sonnet"]
        Reasoning["Step-by-step analysis:<br/>1. Identify differences<br/>2. Classify each difference<br/>3. Determine semantic impact"]
        
        Classification["Error Classification:<br/>- substitutions: 2<br/>- deletions: 1<br/>- insertions: 0<br/>- reasoning: '...'"]
    end
    
    subgraph Outputs["Outputs"]
        Metrics["WER Metrics:<br/>- total_errors = 3<br/>- reference_words = 7<br/>- wer = 42.86%"]
        
        Trace["Semantic Trace:<br/>- Full reasoning<br/>- Normalized texts<br/>- Error breakdown"]
    end
    
    NormRef --> Reasoning
    NormHyp --> Reasoning
    Rules --> Reasoning
    
    Reasoning --> Classification
    
    Classification --> Metrics
    Classification --> Trace
    
    style Claude fill:#f9f9f9
```

**Claude Semantic Comparison Flow**

### What Claude Ignores

These differences are **not counted as errors** because they don't impact LLM understanding:

| Category | Examples |
|----------|----------|
| **Punctuation** | "Hello." vs "Hello" |
| **Capitalization** | "hello" vs "Hello" |
| **Contractions** | "don't" → "do not", "I'm" → "I am" |
| **Filler words** | "um", "uh", "like", "you know" |
| **Number formats** | "3" → "three", "twenty" → "20" |
| **Singular/plural** | "license" → "licenses" (context-dependent) |
| **Equivalent phrasings** | "gonna" → "going to", "wanna" → "want to" |

### What Claude Counts

These differences **are counted as errors** because they change meaning:

| Category | Examples |
|----------|----------|
| **Semantic substitutions** | "book" → "cook" (changes verb meaning) |
| **Hallucinations** | Adding words that weren't spoken |
| **Missing critical words** | Dropping nouns, verbs that change intent |
| **Wrong names** | "John" → "Jane" |
| **Wrong numbers** | "three" → "five" (not format, actual value) |
| **Negations** | Missing or adding "not" |
| **Factual errors** | "Monday" → "Tuesday" |

**Sources:** [README.md:135-141](), [docs/cli.md:354-366]()

---

## Error Classification and WER Formula

Claude's evaluation produces three error counts that feed into the WER calculation:

### Error Types

```mermaid
graph LR
    subgraph Reference["Reference (Ground Truth)"]
        R1["'I need to book a flight'"]
    end
    
    subgraph Hypothesis["Hypothesis (STT Output)"]
        H1["'I need to cook the flight'"]
    end
    
    subgraph Errors["Error Classification"]
        Sub["Substitution:<br/>'book' → 'cook'<br/>(1 error)"]
        Del["Deletion:<br/>missing 'a'<br/>(1 error)"]
        Ins["Insertion:<br/>added 'the'<br/>(1 error)"]
    end
    
    subgraph Calc["WER Calculation"]
        Total["total_errors = 3"]
        Words["reference_words = 6"]
        WER["WER = 3/6 = 50.0%"]
    end
    
    R1 --> Sub
    H1 --> Sub
    R1 --> Del
    H1 --> Ins
    
    Sub --> Total
    Del --> Total
    Ins --> Total
    
    Total --> WER
    Words --> WER
```

**Error Classification Example**

### The WER Formula

```
WER = (substitutions + deletions + insertions) / reference_words
```

Where:
- `substitutions`: Words changed to different words
- `deletions`: Words missing from the hypothesis
- `insertions`: Extra words added in the hypothesis
- `reference_words`: Total words in the normalized reference text

**Important**: WER is calculated per sample, then aggregated across samples to produce service-level statistics (mean WER, pooled WER).

**Sources:** [README.md:129-144](), [docs/analysis.md:248-263]()

---

## Database Schema for WER Results

The evaluation results are stored in two tables: one for quantitative metrics, one for qualitative traces.

### wer_metrics Table

```mermaid
erDiagram
    wer_metrics {
        text sample_id PK
        text service_name PK
        text model_name "nullable"
        real wer "percentage (0.0 to 100.0)"
        integer substitutions
        integer deletions
        integer insertions
        integer reference_words
        text normalized_reference
        text normalized_hypothesis
        text created_at "ISO timestamp"
    }
    
    samples {
        text sample_id PK
        text audio_path
        real duration_seconds
    }
    
    benchmark_results {
        text sample_id FK
        text service_name FK
        text transcription
        real ttfb_seconds
    }
    
    ground_truths {
        text sample_id FK
        text transcription
        text original_text "AI-generated text"
    }
    
    wer_metrics ||--|| samples : "references"
    wer_metrics ||--|| benchmark_results : "evaluates"
    wer_metrics ||--|| ground_truths : "compares_to"
```

**WER Metrics Database Schema**

The `wer_metrics` table stores:
- **Composite primary key**: `(sample_id, service_name)` allows one WER calculation per service per sample
- **WER percentage**: Final calculated WER as a float (0.0 = perfect, 100.0 = completely wrong)
- **Error breakdown**: Individual counts of substitutions, deletions, insertions
- **Reference metadata**: Word count and normalized texts for verification
- **Timestamp**: When the calculation was performed

### semantic_wer_traces Table

```mermaid
erDiagram
    semantic_wer_traces {
        integer id PK
        text sample_id FK
        text service_name FK
        text model_name "nullable"
        text normalized_reference
        text normalized_hypothesis
        text reasoning "Claude full response"
        text claude_model "e.g., claude-3-5-sonnet"
        text created_at "ISO timestamp"
    }
    
    wer_metrics {
        text sample_id FK
        text service_name FK
    }
    
    semantic_wer_traces ||--|| wer_metrics : "explains"
```

**Semantic WER Traces Schema**

The `semantic_wer_traces` table stores:
- **Full Claude reasoning**: Complete response including step-by-step analysis
- **Input texts**: The exact normalized texts sent to Claude
- **Model information**: Which Claude model version performed the evaluation
- **Debugging data**: Used to understand why specific WER scores were calculated

This trace data is critical for:
- Debugging unexpected WER scores
- Improving the evaluation prompt
- Provider verification (showing exact reasoning for disputes)
- Auditing evaluation quality

**Sources:** [README.md:214-220](), [docs/cli.md:473-488]()

---

## Running WER Evaluation

### The `wer` Command

```mermaid
graph TB
    subgraph Input["Input Selection"]
        Services["--services<br/>Which services to evaluate"]
        Model["--model<br/>Filter by model name"]
        Force["--force-recalculate<br/>Delete existing metrics"]
        Test["--test<br/>Use test database"]
    end
    
    subgraph Query["Query Phase"]
        FindPairs["Query database for:<br/>(benchmark_results + ground_truths)<br/>WHERE no wer_metrics exists"]
        FilterExisting["Skip if metrics exist<br/>(unless --force)"]
    end
    
    subgraph Process["Processing Loop"]
        Batch["Process in batches"]
        Normalize["Normalize reference & hypothesis"]
        CallClaude["Call Claude API<br/>(semantic comparison)"]
        ParseResponse["Parse error counts<br/>from Claude response"]
        Calculate["Calculate WER percentage"]
    end
    
    subgraph Store["Storage Phase"]
        SaveMetrics["INSERT into wer_metrics<br/>(wer, errors, words)"]
        SaveTrace["INSERT into semantic_wer_traces<br/>(reasoning, normalized_texts)"]
    end
    
    Services --> FindPairs
    Model --> FindPairs
    Force --> FilterExisting
    Test --> FindPairs
    
    FindPairs --> FilterExisting
    FilterExisting --> Batch
    
    Batch --> Normalize
    Normalize --> CallClaude
    CallClaude --> ParseResponse
    ParseResponse --> Calculate
    
    Calculate --> SaveMetrics
    CallClaude --> SaveTrace
    
    style SaveMetrics fill:#f9f9f9
    style SaveTrace fill:#f9f9f9
```

**WER Command Execution Flow**

### Command Syntax

```bash
# Calculate for all services with results
uv run stt-benchmark wer

# Calculate for specific services
uv run stt-benchmark wer --services deepgram,openai

# Force recalculation (delete and recalculate)
uv run stt-benchmark wer --force-recalculate

# Calculate on test database
uv run stt-benchmark wer --test
```

### Command Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--services` | TEXT | all | Comma-separated service names or 'all' |
| `--model` | TEXT | - | Filter to specific model name |
| `--force-recalculate` | BOOL | False | Delete existing metrics and recalculate |
| `--test` | BOOL | False | Use `test_results.db` instead of `results.db` |

### Typical Runtimes

| Dataset Size | Approximate Time |
|--------------|------------------|
| 100 samples | 30-60 seconds |
| 500 samples | 2-5 minutes |
| 1000 samples | 5-10 minutes |

Runtime depends on:
- Claude API rate limits
- Text length (longer texts take longer to evaluate)
- Network latency

**Sources:** [docs/cli.md:319-366]()

---

## Skip-Existing Behavior

By default, the `wer` command **skips samples that already have WER metrics**. This allows incremental evaluation:

```bash
# Day 1: Calculate WER for 100 samples
uv run stt-benchmark wer --services deepgram

# Day 2: Add 100 more samples and run again
# Only new samples are evaluated
uv run stt-benchmark wer --services deepgram
```

To force recalculation (e.g., after updating ground truth):

```bash
# Delete existing metrics and recalculate
uv run stt-benchmark wer --services deepgram --force-recalculate
```

**Sources:** [docs/cli.md:333-350]()

---

## Use Cases for Force Recalculation

| Scenario | Command |
|----------|---------|
| Updated ground truth with corrections | `wer --force-recalculate` |
| Changed normalization logic | `wer --force-recalculate` |
| Improved Claude prompt | `wer --force-recalculate` |
| Provider disputes WER score | `wer --services <provider> --force-recalculate` |
| Testing different Claude models | `wer --force-recalculate` |

**Sources:** [docs/cli.md:617-628]()

---

## Understanding WER Results

### Result Aggregation

The system calculates both **per-sample WER** and **aggregated statistics**:

| Metric | Formula | When to Use |
|--------|---------|-------------|
| **Mean WER** | `avg(wer)` across samples | Quick comparison, but sensitive to outliers |
| **Pooled WER** | `sum(errors) / sum(reference_words)` | More stable, weights longer utterances more |
| **Median WER** | 50th percentile | Typical performance, ignores outliers |
| **Perfect %** | `count(wer == 0) / total` | Percentage of flawless transcriptions |

### Example Output

```bash
$ uv run stt-benchmark report

Service Comparison
┏━━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Service    ┃ Transcripts┃ Perfect ┃ WER Mean ┃ Pooled WER ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━┩
│ deepgram   │ 998/1000   │  76.5%  │   1.71%  │    1.62%   │
│ assemblyai │ 998/1000   │  66.8%  │   3.49%  │    3.02%   │
└────────────┴────────────┴─────────┴──────────┴────────────┘
```

**Sources:** [docs/cli.md:406-417](), [docs/analysis.md:248-263]()

---

## Quality Interpretation

For detailed interpretation of WER percentages, see [WER Quality Tiers](#5.3). Quick reference:

| WER Range | Quality | Suitable For |
|-----------|---------|--------------|
| < 3% | Excellent | Production voice agents |
| 3-5% | Good | Most applications |
| 5-10% | Fair | Non-critical use cases |
| > 10% | Poor | Needs improvement |

**Sources:** [docs/analysis.md:249-256](), [README.md:36-48]()

---

## Debugging WER Calculations

### Inspecting Semantic Traces

To understand why a specific sample received a particular WER score:

```sql
-- Query semantic traces for a sample
SELECT 
  service_name,
  wer,
  substitutions,
  deletions,
  insertions,
  reasoning
FROM wer_metrics
JOIN semantic_wer_traces USING (sample_id, service_name)
WHERE sample_id = 'f3464b75';
```

The `reasoning` field contains Claude's full analysis, including:
- Step-by-step comparison of normalized texts
- Explanation of which differences were ignored
- Justification for each error counted
- Overall assessment

### Viewing Worst Samples

```bash
# Show 10 samples with highest WER for deepgram
uv run stt-benchmark report --service deepgram --errors 10
```

This helps identify:
- Audio quality issues
- Accent or dialect handling problems
- Service-specific failure modes
- Potential ground truth errors

**Sources:** [docs/analysis.md:186-197](), [docs/cli.md:394-397]()

---

## Test vs Production Databases

The `--test` flag routes WER calculations to a separate database:

```bash
# Calculate WER on test data
uv run stt-benchmark wer --test

# View test results
uv run stt-benchmark report --test
```

**Important**: Test database does not automatically share ground truth with production. You must explicitly import ground truth to test database:

```bash
# Import ground truth to test database
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/<run_id>.jsonl \
  --test
```

This isolation prevents test experiments from corrupting production benchmarks.

**Sources:** [docs/cli.md:519-576]()

---

## Summary

Semantic WER evaluation provides accuracy metrics that reflect real-world LLM agent performance by:

1. **Normalizing** both reference and hypothesis to standard format
2. **Using Claude** to determine semantic equivalence rather than string matching
3. **Classifying errors** by semantic impact (not surface differences)
4. **Storing full traces** for transparency and debugging
5. **Aggregating metrics** across samples for service comparison

The system balances automation (Claude evaluation) with auditability (stored reasoning traces) to provide trustworthy accuracy measurements for voice agent applications.

For implementation details on specific aspects:
- Error classification rules: [What Semantic WER Measures](#5.1)
- Claude prompt design: [Claude-Based Evaluation](#5.2)
- Score interpretation: [WER Quality Tiers](#5.3)

**Sources:** [README.md:129-144](), [docs/cli.md:319-366](), [docs/analysis.md:125-153]()

---

