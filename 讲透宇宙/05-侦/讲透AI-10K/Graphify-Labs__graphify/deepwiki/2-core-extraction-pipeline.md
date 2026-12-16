<!-- source: DeepWiki mcp.deepwiki.com · repo Graphify-Labs/graphify · page 2 Core Extraction Pipeline · fetched 2026-11-19 -->

# Core Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/build.py](graphify/build.py)
- [graphify/cli.py](graphify/cli.py)
- [graphify/extract.py](graphify/extract.py)
- [graphify/extractors/engine.py](graphify/extractors/engine.py)
- [graphify/serve.py](graphify/serve.py)
- [graphify/validate.py](graphify/validate.py)
- [tests/bench_query_scoring.py](tests/bench_query_scoring.py)
- [tests/test_build.py](tests/test_build.py)
- [tests/test_build_merge_hyperedges_and_prune.py](tests/test_build_merge_hyperedges_and_prune.py)
- [tests/test_explain_cli.py](tests/test_explain_cli.py)
- [tests/test_explain_same_file_tie.py](tests/test_explain_same_file_tie.py)
- [tests/test_extract.py](tests/test_extract.py)
- [tests/test_languages.py](tests/test_languages.py)
- [tests/test_lookup_exit_codes.py](tests/test_lookup_exit_codes.py)
- [tests/test_path_cli.py](tests/test_path_cli.py)
- [tests/test_serve.py](tests/test_serve.py)
- [tests/test_validate.py](tests/test_validate.py)

</details>



The **Core Extraction Pipeline** orchestrates the transformation of heterogeneous source files, codebases, documents, and assets into a unified, queryable knowledge graph. This parent page provides a high-level overview of the multi-stage pipeline sequence (`detect` → `extract` → `build` → `cluster` → `analyze` → `report` → `export`). For deep technical details, refer to the respective child pages linked below.

Sources: [graphify/extract.py:1-30](), [graphify/build.py:1-23]()

## Pipeline Flow Overview

The pipeline executes sequentially, passing structured JSON fragments and `networkx` graph objects between modules.

### Pipeline Flow Diagram
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        FileSystem["FileSystem_or_URLs"]
        FileSystem --> DetectMod["detect.py:detect"]
    end

    subgraph "CodeEntitySpace"
        DetectMod -- "Discovered_Files_List" --> ExtractMod["extract.py:extract"]
        ExtractMod -- "Fragments_of_Nodes_and_Edges" --> BuildMod["build.py:build_from_json"]
        BuildMod -- "Assembled_MultiDiGraph" --> ClusterMod["cluster.py:cluster"]
    end

    subgraph "OutputSpace"
        ClusterMod -- "Enriched_Knowledge_Graph" --> ReportMod["report.py:generate"]
        ReportMod --> Artifacts["graph.json_or_graph.html"]
    end

    style FileSystem stroke-dasharray: 5 5
    style Artifacts stroke-dasharray: 5 5
```
Sources: [graphify/extract.py:1-30](), [graphify/build.py:1-50]()

---

## 2.1 File Detection & Classification

The pipeline initiates by discovering and categorizing repository files, filtering sensitive credentials via `graphify/security.py:redact_secrets()`, and managing incremental tracking caches via `manifest.json`.

For a comprehensive breakdown of `.graphifyignore` handling, office conversion, and Google Workspace ingestion, see [File Detection & Classification](#2.1).

Sources: [graphify/extract.py:20-22](), [graphify/security.py:1-18]()

---

## 2.2 Structural AST Extraction

Source files are parsed deterministically by `graphify/extract.py` using [tree-sitter](https://tree-sitter.github.io/tree-sitter/) across 36+ programming languages [tests/test_languages.py:1-13](). It extracts precise AST nodes (`LanguageConfig`, `_DISPATCH`) and relational edges like `contains`, `method`, `inherits`, `imports`, and `calls` [tests/test_extract.py:10-74]().

For detailed language coverage and cross-file resolution workflows, see [Structural AST Extraction](#2.2).

Sources: [graphify/extract.py:1-170](), [tests/test_languages.py:1-13](), [tests/test_extract.py:10-74]()

### 2.2.1 Language-Specific Extraction Details

Per-language extractors handle specialized syntax across the `graphify/extractors/` package, verified by test suites under `tests/fixtures/`. 

For details on individual language schemas, see [Language-Specific Extraction Details](#2.2.1).

Sources: [tests/test_languages.py:1-194]()

### 2.2.2 Symbol Resolution & Dispatch Inference

Handles cross-file symbol resolution, interface/protocol dispatch inference (such as Go interface dispatch and C# interface resolution), and phantom edge prevention [graphify/extract.py:23-34]().

For details, see [Symbol Resolution & Dispatch Inference](#2.2.2).

Sources: [graphify/extract.py:23-34](), [graphify/extractors/resolution.py:1-170]()

---

## 2.3 Semantic LLM Extraction

Non-code assets, Markdown notes, research papers, and media transcripts are parsed using `graphify/llm.py`. This stage invokes multi-backend LLM adapters with adaptive bisection and retry logic to extract conceptual knowledge graph fragments.

For details on prompt injection defenses, vision models, and community labeling, see [Semantic LLM Extraction](#2.3).

Sources: [graphify/extract.py:1-30]()

---

## 2.4 Graph Assembly & Validation

`graphify/build.py` aggregates structural and semantic fragments into a unified `networkx` graph. It executes node and edge deduplication [tests/test_build.py:11-36](), ghost merging, ID normalization [graphify/build.py:33-36](), and shrink-guard safety checks (`_lost_saved_semantic_nodes`) [graphify/build.py:69-94](). Schema correctness is enforced via `graphify/validate.py` [graphify/build.py:36]().

For details on incremental `build_merge` and hyperedge preservation, see [Graph Assembly & Validation](#2.4).

Sources: [graphify/build.py:1-150](), [tests/test_build.py:1-50](), [graphify/validate.py:1-25]()

---

## 2.5 Community Detection & Graph Analysis

Once assembled, `cluster.py` applies Leiden and Louvain partitioning algorithms to identify functional clusters [tests/test_build.py:62-84](). Subsequent analysis in `analyze.py` identifies high-connectivity "God Nodes" and surprising cross-domain connections.

For details, see [Community Detection & Graph Analysis](#2.5).

Sources: [tests/test_build.py:62-84](), [graphify/serve.py:114-121]()

---

## System Entity Mapping Diagram

The following diagram bridges the natural language ingestion space to concrete codebase implementation entities across the pipeline stages:

### Pipeline Entity Mapping Diagram
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawCorpus["Raw_Files_and_Corpus"]
    end

    subgraph "PipelineStages"
        PipelineDetect["File_Detection"]
        PipelineExtract["Structural_Extraction"]
        PipelineLLM["Semantic_LLM_Extraction"]
        PipelineBuild["Graph_Assembly"]
        PipelineCluster["Community_Detection"]
        PipelineExport["Reporting_and_Export"]
    end

    subgraph "CodeImplementation"
        DetectFunc["detect.py:detect"]
        ExtractFunc["extract.py:extract"]
        LLMFunc["llm.py:dispatch"]
        BuildFunc["build.py:build_from_json"]
        ClusterFunc["cluster.py:cluster"]
        AnalyzeFunc["analyze.py:god_nodes"]
        ReportFunc["report.py:generate"]
    end

    RawCorpus --> PipelineDetect
    PipelineDetect --> DetectFunc
    PipelineExtract --> ExtractFunc
    PipelineLLM --> LLMFunc
    PipelineBuild --> BuildFunc
    PipelineCluster --> ClusterFunc
    PipelineCluster --> AnalyzeFunc
    PipelineExport --> ReportFunc
```
Sources: [graphify/extract.py:1-30](), [graphify/build.py:1-50]()

---

## Extraction Confidence Schema

Graphify tags all edges with confidence tiers to preserve auditability:

| Tag          | Description                                                                                 | Code Source                          |
|--------------|---------------------------------------------------------------------------------------------|------------------------------------|
| `EXTRACTED`  | Directly parsed from source AST or explicit document content.                               | `extract.py`, AST extractors [tests/test_extract.py:67-74]() |
| `INFERRED`   | Added via cross-file type resolution or heuristic graph inference.                          | `build.py`, resolution modules [tests/test_build.py:108-112]() |
| `AMBIGUOUS`  | Potential or overlapping relationships flagged for reviewer attention.                      | Advanced resolution logic [tests/test_build.py:113-117]() |

Sources: [graphify/extract.py:1-163](), [graphify/build.py:36-117](), [tests/test_extract.py:67-74](), [tests/test_build.py:108-117]()

---

