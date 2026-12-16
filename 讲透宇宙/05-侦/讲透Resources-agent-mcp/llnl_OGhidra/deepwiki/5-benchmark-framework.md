<!-- source: DeepWiki mcp.deepwiki.com · repo llnl/OGhidra · page 5 Benchmark Framework · fetched 2026-11-16 -->

# Benchmark Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/README.md](benchmark/README.md)
- [benchmark/__init__.py](benchmark/__init__.py)
- [benchmark/metrics/__init__.py](benchmark/metrics/__init__.py)
- [benchmark/reports/__init__.py](benchmark/reports/__init__.py)
- [benchmark/runners/__init__.py](benchmark/runners/__init__.py)

</details>



The OGhidra Benchmark Framework is a research-oriented system designed to quantify how accurately an agentic AI can understand decompiled code. It operates by comparing AI-generated summaries of functions (derived from binary analysis in Ghidra) against "ground truth" summaries (derived directly from C/C++ source code) [benchmark/__init__.py:1-24]().

The framework addresses a core research question: *"Can an agentic AI, iteratively exploring a binary through Ghidra, achieve semantic understanding comparable to having the source code?"* [benchmark/README.md:126-131]().

## System Workflow

The benchmark follows a structured pipeline that bridges the gap between raw source code and binary analysis results.

Title: Benchmark Framework Workflow
```mermaid
graph TD
    subgraph "Source Space"
        A["C/C++ Source"] --> B["SourceParser"]
        B --> C["SummaryGenerator"]
        C --> D["Ground Truth Dataset"]
    end

    subgraph "Binary Space"
        E["Binary Executable"] --> F["GhidraMCP"]
        F --> G["OGhidraRunner"]
        D -.->|"Address Mapping"| G
    end

    subgraph "Evaluation Space"
        G --> H["SemanticEvaluator"]
        D --> H
        H --> I["ReportGenerator"]
    end

    [benchmark/ground_truth/source_parser.py] --> B
    [benchmark/ground_truth/summary_generator.py] --> C
    [benchmark/runners/oghidra_runner.py] --> G
    [benchmark/metrics/evaluator.py] --> H
    [benchmark/reports/report_generator.py] --> I
```
Sources: [benchmark/README.md:92-122](), [benchmark/runners/benchmark_runner.py:1-15]()

## Component Overview

The framework is divided into three primary subsystems, each handling a specific stage of the evaluation lifecycle.

### 1. Ground Truth Extraction
The extraction subsystem builds the reference dataset. It uses a `SourceParser` to extract function signatures and comments from C/C++ files, and a `SummaryGenerator` to create high-quality reference summaries from that source information [benchmark/README.md:65-68](). It also handles the critical task of mapping these source functions to their corresponding virtual addresses in the compiled binary via Ghidra [benchmark/README.md:107-108]().

For details, see [Ground Truth Extraction](#5.1).

### 2. Semantic Evaluation Metrics
The `SemanticEvaluator` orchestrates a multi-layered suite of metrics to compare generated summaries against reference summaries [benchmark/metrics/evaluator.py:15-16](). It combines traditional NLP metrics with modern embedding-based similarity to provide a holistic "Combined Score" [benchmark/README.md:21-30]().

| Metric | Role | File Reference |
| :--- | :--- | :--- |
| **BERTScore** | Contextual embedding similarity | [benchmark/metrics/bert_score.py]() |
| **SentenceBERT** | Fast cosine similarity | [benchmark/metrics/sentence_bert.py]() |
| **ROUGE-L** | Content coverage baseline | [benchmark/metrics/rouge.py]() |
| **LLM-as-Judge** | Qualitative quality assessment | [benchmark/metrics/llm_judge.py]() |

For details, see [Semantic Evaluation Metrics](#5.2).

### 3. Benchmark Runner and Reports
The `BenchmarkRunner` is the central orchestrator that executes the actual tests [benchmark/runners/benchmark_runner.py:9-10](). It utilizes the `OGhidraRunner` to drive the agentic loop through specific functions in the binary, collecting the AI's interpretations [benchmark/runners/oghidra_runner.py:10-15](). Once execution is complete, the `ReportGenerator` produces detailed statistical analysis in Markdown, HTML, CSV, and JSON formats [benchmark/reports/report_generator.py:8-12]().

For details, see [Benchmark Runner and Reports](#5.3).

## Data Flow: Source to Metrics

This diagram illustrates how code entities (functions) transition from the "Natural Language Space" of source comments to the "Code Entity Space" of binary addresses and finally into numerical scores.

Title: Entity Transformation Map
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        S_COMM["Source Comments"]
        REF_SUM["Reference Summary"]
    end

    subgraph "Code Entity Space"
        FUNC["FunctionNode"]
        ADDR["Binary Address"]
        DECOMP["Decompiled Code"]
    end

    subgraph "Metric Space"
        VEC["Embeddings"]
        SCORE["Combined Score"]
    end

    S_COMM -->|"SummaryGenerator"| REF_SUM
    FUNC -->|"SourceParser"| S_COMM
    FUNC -->|"Ghidra Mapping"| ADDR
    ADDR -->|"GhidraMCP"| DECOMP
    DECOMP -->|"OGhidraRunner"| GEN_SUM["Generated Summary"]
    
    REF_SUM -->|"SentenceBERT"| VEC
    GEN_SUM -->|"SentenceBERT"| VEC
    VEC -->|"Cosine Similarity"| SCORE
```
Sources: [benchmark/ground_truth/extractor.py:28-35](), [benchmark/metrics/__init__.py:8-12](), [benchmark/README.md:53-74]()

## CLI Usage
The framework provides a unified command-line interface via `benchmark.cli` for all major operations:
* `extract`: Build a ground truth dataset from a source repository [benchmark/README.md:35-40]().
* `run`: Execute the benchmark against a specific binary using OGhidra [benchmark/README.md:42-45]().
* `evaluate`: Perform a quick semantic comparison between two arbitrary text strings [benchmark/README.md:47-51]().

Sources: [benchmark/README.md:32-51](), [benchmark/cli.py]()

---

