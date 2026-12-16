<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Bench · page 5 Output Artifacts and Reporting · fetched 2026-11-18 -->

# Output Artifacts and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [compute_scores.py](compute_scores.py)
- [judge.py](judge.py)

</details>



The Qwen-Image-Bench system generates several structured artifacts to facilitate both high-level performance tracking and low-level error analysis. These artifacts are produced by two primary entry points: `judge.py` (for active evaluation of new images) and `compute_scores.py` (for calculating metrics from pre-existing model responses).

The reporting structure follows the benchmark's three-level hierarchical taxonomy, ensuring that every fine-grained facet (L3) contributes to its parent sub-capability (L2) and primary dimension (L1).

## Artifact Workflow Overview

The following diagram illustrates how raw model outputs transition into the final Excel and JSON reports.

**Artifact Generation Flow**
```mermaid
graph TD
    subgraph "Inference Space (judge.py)"
        A["Q-Judger Model"] -- "Raw Text" --> B["_run_batch_inference"]
        B -- "extract_json_from_response" --> C["Parsed JSON Scores"]
    end

    subgraph "Persistence Space"
        C -- "save_output" --> D[".jsonl/.csv Judged File"]
        C -- "save_bench_scores" --> E["bench_scores.json"]
        C -- "save_bench_scores" --> F["bench_scores.xlsx"]
    end

    subgraph "Leaderboard Space (compute_scores.py)"
        G["Pre-generated JSONL"] -- "compute_all_scores" --> H["scores_detail.json"]
        H -- "save_results" --> I["scores_result.xlsx"]
    end

    style D stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
Sources: [judge.py:120-198](), [judge.py:246-276](), [compute_scores.py:191-209]()

## Judge Inference Artifacts (`judge.py`)

When running an evaluation on a new set of images, `judge.py` generates three distinct files named after the input file prefix.

### 1. Judged Data File (`<input>_judged.{jsonl,csv}`)
This file contains the original input fields (ID, prompt, image_path) augmented with the judge's findings.
*   **`judge_model_output`**: A combined JSON object containing the parsed scores for all L1 dimensions evaluated for that row.
*   **`<dim>_judge_output`**: The raw, unparsed text response from the Q-Judger for each specific dimension (e.g., `quality_judge_output`). This is critical for debugging why a specific score was assigned.

### 2. Aggregated Bench Scores (`bench_scores.json` & `.xlsx`)
These files provide the summarized performance across the entire dataset.
*   **JSON Format**: A machine-readable nested dictionary containing `total`, `level1`, and `level2` keys.
*   **Excel Format**: Designed for human review, featuring a `Level-1 Summary` sheet and individual sheets for each L1 dimension containing L2 breakdowns.

For details on the schema and column naming conventions, see **[judge.py Output Files](#5.1)**.

Sources: [judge.py:39-45](), [judge.py:100-106](), [judge.py:246-276]()

## Leaderboard Reporting Artifacts (`compute_scores.py`)

For large-scale comparisons across multiple models (such as reproducing the paper's leaderboard), `compute_scores.py` processes JSONL files containing responses from multiple models.

### 1. Leaderboard Result (`scores_result.xlsx`)
This workbook acts as the primary reporting tool for model comparison.
*   **Sorting**: Models are automatically sorted by their **Total** score [compute_scores.py:194-194]().
*   **Structure**: Includes a summary sheet for L1 dimensions and per-dimension sheets for L2 sub-capabilities.
*   **Naming**: If the English evaluation track is used, the file is suffixed with `_en` [compute_scores.py:196-196]().

### 2. Detailed Scores (`scores_detail.json`)
A comprehensive machine-readable export of every score calculated during the run, useful for integration into external visualization dashboards.

For details on sheet truncation and multi-language handling, see **[compute_scores.py Output Files](#5.2)**.

Sources: [compute_scores.py:191-210](), [compute_scores.py:137-137]()

## Data Mapping and Error Analysis

The relationship between code entities and the resulting Excel sheets is governed by the `DIM_OUTPUT_MAP` and `RESPONSE_PREFIX_TO_DIM` constants.

**Code Entity to Output Mapping**
```mermaid
classDiagram
    class DIM_OUTPUT_MAP {
        "Quality" : "quality_judge_output"
        "Aesthetics" : "aesthetics_judge_output"
        "Alignment" : "alignment_judge_output"
    }
    class ExcelSheets {
        "Level-1 Summary"
        "Quality"
        "Aesthetics"
        "Alignment"
    }
    class ScoreUtils {
        "compute_dimension_score()"
        "aggregate_total_score()"
    }

    DIM_OUTPUT_MAP --> ExcelSheets : "Defines Column Names"
    ScoreUtils --> ExcelSheets : "Calculates Cell Values"
```
Sources: [judge.py:39-45](), [compute_scores.py:24-30](), [score_utils.py:126-146]()

### Interpreting Scores
*   **0/60/100 Scale**: Raw model outputs (0, 1, 2) are mapped to 0, 60, and 100 respectively in the reports [score_utils.py:16-21]().
*   **N/A Handling**: If a dimension is marked "N/A" by the judge or is missing from the metadata, it is excluded from the average rather than being treated as a zero [score_utils.py:109-112]().
*   **Error Analysis**: Users should refer to the `<dim>_judge_output` columns in the judged JSONL to read the "Thinking" process of the Q-Judger when a score seems anomalous.

---

## Child Pages
*   **[judge.py Output Files](#5.1)**: Deep dive into raw inference results, JSON schemas, and handling batch failures.
*   **[compute_scores.py Output Files](#5.2)**: Detailed explanation of the leaderboard generation, Excel sheet structures, and cross-model comparison.

---

