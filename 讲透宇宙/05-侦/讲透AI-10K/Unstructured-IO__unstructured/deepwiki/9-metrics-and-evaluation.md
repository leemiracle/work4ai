<!-- source: DeepWiki mcp.deepwiki.com · repo Unstructured-IO/unstructured · page 9 Metrics and Evaluation · fetched 2026-11-19 -->

# Metrics and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example-docs/test_evaluate_files/gold_standard_table_structure/IRS-2023-Form-1095-A.pdf.json](example-docs/test_evaluate_files/gold_standard_table_structure/IRS-2023-Form-1095-A.pdf.json)
- [example-docs/test_evaluate_files/unstructured_output_table_structure/IRS-2023-Form-1095-A.pdf.json](example-docs/test_evaluate_files/unstructured_output_table_structure/IRS-2023-Form-1095-A.pdf.json)
- [test_unstructured/benchmarks/__init__.py](test_unstructured/benchmarks/__init__.py)
- [test_unstructured/benchmarks/test_benchmark_standardize_quotes.py](test_unstructured/benchmarks/test_benchmark_standardize_quotes.py)
- [test_unstructured/metrics/test_evaluate.py](test_unstructured/metrics/test_evaluate.py)
- [test_unstructured/metrics/test_table_alignment.py](test_unstructured/metrics/test_table_alignment.py)
- [test_unstructured/metrics/test_table_structure.py](test_unstructured/metrics/test_table_structure.py)
- [test_unstructured/metrics/test_text_extraction.py](test_unstructured/metrics/test_text_extraction.py)
- [test_unstructured_ingest/check-diff-evaluation-metrics.sh](test_unstructured_ingest/check-diff-evaluation-metrics.sh)
- [test_unstructured_ingest/evaluation-ingest-cp.sh](test_unstructured_ingest/evaluation-ingest-cp.sh)
- [test_unstructured_ingest/evaluation-metrics.sh](test_unstructured_ingest/evaluation-metrics.sh)
- [test_unstructured_ingest/metrics/element-type/aggregate-scores-element-type.tsv](test_unstructured_ingest/metrics/element-type/aggregate-scores-element-type.tsv)
- [test_unstructured_ingest/metrics/element-type/all-docs-element-type-frequency.tsv](test_unstructured_ingest/metrics/element-type/all-docs-element-type-frequency.tsv)
- [unstructured/metrics/evaluate.py](unstructured/metrics/evaluate.py)
- [unstructured/metrics/table/__init__.py](unstructured/metrics/table/__init__.py)
- [unstructured/metrics/table/table_alignment.py](unstructured/metrics/table/table_alignment.py)
- [unstructured/metrics/table/table_eval.py](unstructured/metrics/table/table_eval.py)
- [unstructured/metrics/table/table_extraction.py](unstructured/metrics/table/table_extraction.py)
- [unstructured/metrics/text_extraction.py](unstructured/metrics/text_extraction.py)
- [unstructured/metrics/utils.py](unstructured/metrics/utils.py)

</details>



The metrics and evaluation system provides quantitative assessment of document extraction quality. This system enables regression testing and performance tracking by comparing extraction outputs against ground truth datasets.

For detailed information about specific metric calculations, see [Text and Table Metrics](#9.2). For the complete evaluation framework architecture, see [Evaluation Framework](#9.1). For general testing infrastructure, see [Testing Infrastructure](#10).

---

## Purpose and Scope

The evaluation system calculates accuracy metrics for different aspects of document processing:

| Metric Type | Purpose | Key Metrics |
|------------|---------|-------------|
| **Text Extraction** | Character-level text accuracy | CCT accuracy, % missing text |
| **Element Type** | Element classification accuracy | Type frequency matching |
| **Table Structure** | Table detection and content | Detection F1, structure accuracy |
| **Object Detection** | Layout model performance | mAP, precision, recall, F1 |

The system follows a template method pattern where specialized calculators inherit from `BaseMetricsCalculator` and implement metric-specific logic while sharing common orchestration code.

---

## Evaluation Architecture Overview

### System Flow Diagram
The following diagram illustrates the relationship between the core evaluation classes and the CI/CD orchestration scripts.

```mermaid
graph TB
    subgraph "Calculator Hierarchy [evaluate.py]"
        BASE["BaseMetricsCalculator<br/>(Abstract Base)"]
        TEXT["TextExtractionMetricsCalculator"]
        ELEM["ElementTypeMetricsCalculator"]
        TABLE["TableStructureMetricsCalculator"]
        OD_BASE["ObjectDetectionMetricsCalculatorBase"]
        
        BASE --> TEXT
        BASE --> ELEM
        BASE --> TABLE
        BASE --> OD_BASE
    end
    
    subgraph "Input Sources"
        DOCS_DIR["documents_dir/<br/>Extraction outputs"]
        GT_DIR["ground_truths_dir/<br/>Gold standards"]
        S3["S3: utic-dev-tech-fixtures<br/>small-eval-*"]
    end
    
    subgraph "Processing Pipeline"
        DISCOVER["File Discovery<br/>__post_init__()"]
        EXECUTOR["Parallel Processing<br/>ProcessPoolExecutor"]
        PROCESS_DOC["_process_document()<br/>Per-file metrics"]
        GEN_DF["_generate_dataframes()<br/>Aggregate statistics"]
    end
    
    subgraph "CI Orchestration"
        EVAL_SCRIPT["evaluation-metrics.sh"]
        CHECK_DIFF["check-diff-evaluation-metrics.sh"]
        FIXTURES["test_unstructured_ingest/<br/>metrics/"]
    end
    
    S3 --> GT_DIR
    DOCS_DIR --> BASE
    GT_DIR --> BASE
    
    BASE --> DISCOVER
    DISCOVER --> EXECUTOR
    EXECUTOR --> PROCESS_DOC
    PROCESS_DOC --> GEN_DF
    
    EVAL_SCRIPT --> TEXT
    EVAL_SCRIPT --> ELEM
    EVAL_SCRIPT --> TABLE
    
    CHECK_DIFF --> FIXTURES
```
**Sources:** [unstructured/metrics/evaluate.py:64-204](), [test_unstructured_ingest/evaluation-metrics.sh:1-73]()

---

## BaseMetricsCalculator Template Pattern

The `BaseMetricsCalculator` class implements the template method pattern, providing common workflow orchestration while delegating metric-specific logic to subclasses.

### Class Hierarchy

```mermaid
classDiagram
    class BaseMetricsCalculator {
        <<abstract>>
        +documents_dir: Path
        +ground_truths_dir: Path
        -_document_paths: list[Path]
        -_ground_truth_paths: list[Path]
        +calculate(executor, export_dir, visualize_progress, display_agg_df)
        #_process_document(doc)* 
        #_generate_dataframes(rows)*
    }
    
    class TextExtractionMetricsCalculator {
        +default_tsv_name: "all-docs-cct.tsv"
        +_process_document(doc)
        +_get_ccts(doc)
    }
    
    class TableStructureMetricsCalculator {
        +default_tsv_name: "all-docs-table-structure-accuracy.tsv"
        +_process_document(doc)
    }
    
    BaseMetricsCalculator <|-- TextExtractionMetricsCalculator
    BaseMetricsCalculator <|-- TableStructureMetricsCalculator
    BaseMetricsCalculator <|-- ElementTypeMetricsCalculator
    BaseMetricsCalculator <|-- ObjectDetectionMetricsCalculatorBase
```
**Sources:** [unstructured/metrics/evaluate.py:64-204]()

### Workflow Execution
The `calculate()` method orchestrates the complete evaluation workflow:
1. **File Discovery** [unstructured/metrics/evaluate.py:75-90](): `__post_init__()` discovers all files in `documents_dir` and `ground_truths_dir`.
2. **Parallel Processing** [unstructured/metrics/evaluate.py:173-190](): `_process_all_documents()` uses `ProcessPoolExecutor` to process files in parallel.
3. **Safe Execution** [unstructured/metrics/evaluate.py:192-199](): `_try_process_document()` wraps per-document processing with error handling.
4. **Export** [unstructured/metrics/evaluate.py:153-158](): Results are written to TSV files using `_write_to_file()`.

---

## Specialized Metric Calculators

### TextExtractionMetricsCalculator
Evaluates character-level text extraction accuracy by comparing extracted text against ground truth using edit distance algorithms.

*   **Key Metrics**: `cct-accuracy` (Levenshtein based) and `cct-%missing` (Bag-of-words based).
*   **Logic**: Uses `calculate_accuracy` [unstructured/metrics/text_extraction.py:57-66]() and `calculate_percent_missing_text` [unstructured/metrics/text_extraction.py:160-170]().

For algorithm details, see [Text and Table Metrics](#9.2).

### ElementTypeMetricsCalculator
Evaluates element type classification accuracy by comparing the frequency distribution of element types.

*   **Key Metric**: `element-type-accuracy`.
*   **Logic**: Uses `get_element_type_frequency` and `calculate_element_type_percent_match` [unstructured/metrics/evaluate.py:19-22]().

### TableStructureMetricsCalculator
Evaluates table extraction quality across detection, structure, and content dimensions using the `TableEvalProcessor`.

*   **Key Metrics**: `table_level_acc`, `table_detection_f1`, and `composite_structure_acc` [unstructured/metrics/table/table_eval.py:40-61]().
*   **Logic**: Leverages `TableAlignment` [unstructured/metrics/table/table_alignment.py:9-11]() to match predicted tables to ground truth before calculating cell-level metrics.

---

## CI/CD Integration

The evaluation system integrates into CI/CD through shell scripts that orchestrate metric calculation and fixture comparison.

### evaluation-metrics.sh
Main orchestration script that downloads gold standards and runs metric calculations [test_unstructured_ingest/evaluation-metrics.sh:1-73](). It maps user inputs to specific `evaluate.py` commands like `measure-text-extraction-accuracy-command` [test_unstructured_ingest/evaluation-metrics.sh:15-24]().

### check-diff-evaluation-metrics.sh
Compares newly computed metrics against checked-in fixtures [test_unstructured_ingest/check-diff-evaluation-metrics.sh:1-75]().
*   If `OVERWRITE_FIXTURES` is set to `true`, it updates the checked-in TSV files in `test_unstructured_ingest/metrics/` [test_unstructured_ingest/check-diff-evaluation-metrics.sh:46-55]().
*   Otherwise, it performs a `diff` and fails the build if regressions are detected [test_unstructured_ingest/check-diff-evaluation-metrics.sh:56-74]().

---

## Utility Functions

The `unstructured/metrics/utils.py` module provides statistical aggregation and data preparation functions:
*   **Statistical Aggregation**: `_mean`, `_stdev`, and `_pstdev` for summarizing results across a corpus [unstructured/metrics/utils.py:178-217]().
*   **Data Prep**: `_prepare_output_cct` converts JSON or TXT files into a standardized string for text comparison [unstructured/metrics/utils.py:16-34]().
*   **Grouping**: `get_mean_grouping` allows for aggregating results by metadata fields like `doctype` or `connector` [unstructured/metrics/evaluate.py:509-536]().

**Sources:** [unstructured/metrics/utils.py:1-247](), [unstructured/metrics/evaluate.py:509-595]()

---

