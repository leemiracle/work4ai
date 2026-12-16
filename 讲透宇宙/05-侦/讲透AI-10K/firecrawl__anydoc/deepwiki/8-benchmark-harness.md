<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/anydoc · page 8 Benchmark Harness · fetched 2026-11-19 -->

# Benchmark Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/README.md](bench/README.md)
- [bench/convert.py](bench/convert.py)
- [bench/package-lock.json](bench/package-lock.json)
- [bench/package.json](bench/package.json)
- [examples/convert.mjs](examples/convert.mjs)
- [examples/convert.rs](examples/convert.rs)

</details>



The `bench/` directory contains an automated evaluation suite designed to measure `anydoc` against industry-standard document-to-markdown converters across speed, deterministic structure counts, and semantic quality [bench/README.md:1-5](). This parent page provides a high-level overview of the benchmarking architecture, runner scripts, and report pipeline. 

For comprehensive implementation details, environment setups, and dependency configurations, see [Running Benchmarks](#8.1). For details on ground-truth rendering, automated metrics, and LLM-based judging, see [Quality Metrics and LLM Judging](#8.2).

## Overview of the Benchmark Architecture

The benchmark harness operates on a local corpus (`samples/`) containing office, text, and presentation documents, excluding PDFs which are handled separately [bench/README.md:4-8](). It benchmarks `anydoc` against a robust competitor set including `markitdown`, `pandoc`, `docling`, `unstructured`, `mammoth + turndown`, and `LibreOffice headless` [bench/README.md:14-19]().

The suite is driven by modular Python and Node.js runner scripts located in `bench/` that execute conversions, capture performance timings, compute heuristic metrics, leverage the Anthropic Batches API for LLM judging, and aggregate results into a final Markdown report [bench/README.md:41-46]().

### Benchmark Execution Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    S["SamplesCorpus" -->| "ReadDocuments" | C]
    end

    subgraph "CodeEntitySpace"
    C["bench/convert.py"] -->| "SpawnAnydocCLI" | E["examples/convert.rs"]
    C -->| "InvokePythonAPI" | MD["markitdown.MarkItDown"]
    C -->| "InvokePythonAPI" | DL["docling.document_converter.DocumentConverter"]
    C -->| "InvokeNodeScript" | JS["bench/js/mammoth_convert.js"]
    C -->| "HeadlessSubprocess" | LO["soffice --headless"]
    end

    subgraph "ArtifactSpace"
    E & MD & DL & JS & LO -->| "WriteMarkdown" | OUT["bench/out/"]
    end
```
Sources: [bench/README.md:41-49](), [bench/convert.py:43-210](), [examples/convert.rs:75-100]()

---

## Running Benchmarks

The runner scripts in `bench/convert.py` and `bench/js/mammoth_convert.js` handle execution across all competitor tools [bench/convert.py:1-210](), [bench/README.md:53-57](). Speed methodology utilizes warm-run timings, minimum execution latencies across iterations, and internal process measurements to exclude process spawn overhead for in-process library converters while preserving real-world process boundaries for CLI tools like `pandoc` and `LibreOffice` [bench/README.md:51-57]().

For detailed instructions on setting up Python virtual environments (`requirements.txt`, `requirements-heavy.txt`), Node.js dependencies (`package.json`), environment variables (`SOFFICE`, `PANDOC`), and the exact invocation flags for `bench/convert.py`, see [Running Benchmarks](#8.1).

Sources: [bench/README.md:23-57](), [bench/convert.py:1-210]()

---

## Quality Metrics and LLM Judging

To evaluate conversion fidelity beyond raw speed, the harness combines deterministic structural heuristics with semantic LLM evaluation [bench/README.md:58-69](). Deterministic metrics use regex-based structure counting (`bench/metrics.py`) and word-trigram containment to catch dropped content [bench/README.md:58-60](). Semantic evaluation utilizes ground-truth page rasterization (`bench/render_truth.py`) and pairwise blind judging via the Anthropic Message Batches API (`bench/judge.py`) [bench/README.md:61-69](). Finally, `bench/report.py` compiles timings, metrics, and judge verdicts into `bench/out/report.md` [bench/README.md:45-49]().

### Quality Assessment Pipeline
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    GT["GroundTruthRendering"] -->| "RasterizePages" | PJ["PairwiseJudging"]
    end

    subgraph "CodeEntitySpace"
    R["bench/render_truth.py"] -->| "PyMuPDF fitz" | M["bench/metrics.py"]
    J["bench/judge.py"] -->| "Anthropic Batches API" | B["out/batches.jsonl"]
    RP["bench/report.py"] -->| "AggregateTimings" | REP["out/report.md"]
    end

    subgraph "ArtifactSpace"
    M -->| "StructureCounts" | REP
    J -->| "VerdictJSONL" | REP
    end
```
Sources: [bench/metrics.py:1-40](), [bench/judge.py:1-100](), [bench/report.py:1-150](), [bench/render_truth.py:1-55]()

For deeper details on scoring dimensions, prompt structuring, cost controls, and report generation, see [Quality Metrics and LLM Judging](#8.2).

---

