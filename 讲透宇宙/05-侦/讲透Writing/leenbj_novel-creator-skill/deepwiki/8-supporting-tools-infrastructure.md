<!-- source: DeepWiki mcp.deepwiki.com · repo leenbj/novel-creator-skill · page 8 Supporting Tools & Infrastructure · fetched 2026-11-12 -->

# Supporting Tools & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/rag-consistency-design.md
- scripts/benchmark_novel_flow.py
- scripts/common.py

</details>



This section provides an overview of the auxiliary scripts, configuration modules, and performance utilities that support the core writing and orchestration engines. These tools ensure the system remains performant at scale, provide deep research capabilities for various genres, and offer benchmarking tools to measure the quality and reliability of the novel generation process.

## Research Agent

The Research Agent is responsible for populating the `02_knowledge_base/` directory with structured information required for world-building and plot consistency. It maps specific genres (e.g., History, Sci-Fi, Urban, Xianxia) to relevant research dimensions and generates search keywords to fill gaps in the current knowledge base.

For details on genre mapping and search keyword generation, see [Research Agent](#8.1).

**Sources:**
- `scripts/research_agent.py`
- `references/rag-consistency-design.md:32-32`

## Common Utilities, Config & Performance

The infrastructure layer provides shared logic for file I/O, configuration management, and performance optimization. 

*   **Common Utilities (`common.py`):** Centralizes file operations like `read_text` [scripts/common.py:39-55](), `write_text` [scripts/common.py:58-76](), and JSON handling [scripts/common.py:83-144](). It also includes specialized novel utilities such as `chapter_no_from_name` [scripts/common.py:239-252]() and `slugify` [scripts/common.py:151-163]().
*   **Config Module (`config.py`):** Manages system-wide settings including `QualityConfig` and `RetrievalConfig`.
*   **Performance Module (`performance.py`):** Implements tokenization with n-gram caching and parallelized index building to handle million-word projects efficiently.

For details on shared helpers and performance tuning, see [Common Utilities, Config & Performance](#8.2).

**Sources:**
- `scripts/common.py:1-292`

## Benchmarking & Novel Analyzer

To maintain a high standard of output, the system includes tools for automated evaluation and post-hoc analysis.

*   **Benchmark Tool:** The `benchmark_novel_flow.py` script executes multi-round evaluations of the `continue-write` command [scripts/benchmark_novel_flow.py:82-88](). It tracks critical metrics such as `gate_pass_rate`, `avg_runtime_ms`, and `ok_rate` [scripts/benchmark_novel_flow.py:102-113]().
*   **Novel Analyzer:** A post-processing tool that generates `novel-analyzer.json` and `.md` reports, providing a bird's-eye view of plot density, character appearances, and pacing across the entire manuscript.

For details on metric tracking and analysis reports, see [Benchmarking & Novel Analyzer](#8.3).

**Sources:**
- `scripts/benchmark_novel_flow.py:1-128`

## System Integration: Infrastructure to Code

The following diagram illustrates how the infrastructure modules support the high-level commands and the underlying file system.

### Infrastructure Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Commands)"
        C1["/继续写 (continue-write)"]
        C2["/一键开书 (one-click)"]
    end

    subgraph "Code Entity Space (Infrastructure)"
        B1["benchmark_novel_flow.py"]
        U1["common.py"]
        R1["plot_rag_retriever.py"]
        S1["story_index.json"]
    end

    subgraph "Storage (File System)"
        D1["00_memory/"]
        D2["02_knowledge_base/"]
    end

    C1 -->|Uses| R1
    C1 -->|Metrics tracked by| B1
    R1 -->|Updates| S1
    S1 -->|Stored in| D1
    U1 -->|Provides I/O for| C2
    C2 -->|Initializes| D2
```
**Sources:**
- `scripts/benchmark_novel_flow.py:16-16`
- `scripts/common.py:30-36`
- `references/rag-consistency-design.md:28-32`

### Performance & Retrieval Flow
```mermaid
graph LR
    subgraph "Processing Layer"
        T1["Tokenizer (performance.py)"]
        R2["plot_rag_retriever.py"]
    end

    subgraph "Data Structures"
        M1["entity_chapter_map.json"]
        M2["chapter_meta/*.meta.json"]
    end

    subgraph "Metrics"
        B2["eval_baseline.json"]
    end

    R2 -->|Refers to| M1
    R2 -->|Refers to| M2
    T1 -->|Optimizes| R2
    R2 -->|Performance logged in| B2
```
**Sources:**
- `references/rag-consistency-design.md:28-32`
- `scripts/benchmark_novel_flow.py:115-117`

## Child Pages
- [Research Agent](#8.1)
- [Common Utilities, Config & Performance](#8.2)
- [Benchmarking & Novel Analyzer](#8.3)

---

