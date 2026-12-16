<!-- source: DeepWiki mcp.deepwiki.com · repo EverMind-AI/EverOS · page 4 Search and Retrieval · fetched 2026-11-13 -->

# Search and Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/core/observability/tracing/scores.py](src/everos/core/observability/tracing/scores.py)
- [src/everos/memory/search/manager.py](src/everos/memory/search/manager.py)
- [src/everos/service/search.py](src/everos/service/search.py)
- [tests/unit/test_core/test_observability/test_scores.py](tests/unit/test_core/test_observability/test_scores.py)
- [tests/unit/test_memory/test_search/test_manager.py](tests/unit/test_memory/test_search/test_manager.py)

</details>



The purpose of this page is to provide a high-level overview of the EverOS multi-modal retrieval architecture, including search methods (`vector`, `keyword`, `hybrid`, `agentic`, `llm_multiround`), the `SearchManager` as a read-only orchestrator, `owner_type` partitioning, tiered capability enforcement, and links to detailed child pages.

As a PARENT page, this document covers system-wide concepts and routing at a high level. For detailed implementations, see the child pages:
- **[Search Manager and Recall Strategies](#4.1)**
- **[Vector and BM25 Search Repositories](#4.2)**
- **[LLM Multi-Round Retrieval (Decider)](#4.3)**

Sources: [src/everos/memory/search/manager.py:1-26]()

---

## Retrieval Architecture Overview

The EverOS retrieval system bridges natural language queries and structured memory entities using a tiered capability model managed by the `SearchManager` [src/everos/memory/search/manager.py:155-179](). It acts as a read-only orchestrator routing queries across specialized recall strategies based on the `owner_type` (`user` vs `agent`) [src/everos/memory/search/manager.py:3-7]() and the selected `SearchMethod` [src/everos/memory/search/dto.py:31-37]().

### Tiered Capability Model
Search features degrade gracefully depending on available providers [src/everos/memory/search/manager.py:8-12]():
*   **Tier 1 (LLM only)**: Supports `KEYWORD` search via BM25/Tantivy full-text search.
*   **Tier 2 (+ Embedding)**: Adds `VECTOR` and `HYBRID` semantic search.
*   **Tier 3 (+ Rerank)**: Adds `AGENTIC` multi-round retrieval and `LLM_MULTIROUND` decider loops.

If an unsupported method is requested without its prerequisite provider, the system raises a configuration error or returns a capability unavailable status [src/everos/memory/search/manager.py:11-12]().

### Natural Language Space to Code Entity Space

The following diagram maps natural language search interfaces and routing concepts to their corresponding code entities in the codebase.

**Natural Language to Code Entity Mapping: Search Routing**
```mermaid
graph TD
    Query[""Natural Language Query /api/v2/memory/search""] --> SM[""SearchManager src/everos/memory/search/manager.py""]
    
    subgraph "Natural Language Space"
        Query --> M_KW[""Keyword Search""]
        Query --> M_VEC[""Vector ANN Search""]
        Query --> M_HYB[""Hybrid RRF Search""]
        Query --> M_AG[""Agentic Multi-Round Search""]
        Query --> M_LLM[""LLM Multi-Round Decider Search""]
    end

    subgraph "Code Entity Space"
        M_KW --> LDB_FTS[""LanceDB Full-Text Search Tantivy""]
        M_VEC --> LDB_ANN[""LanceDB Vector ANN lancedb_manager.py""]
        M_HYB --> HIER[""Hierarchy Fusion hierarchy.py""]
        M_AG --> AGENT[""Agentic Loop agentic.py""]
        M_LLM --> DECIDER[""RoundDecider llm_multiround.py""]
    end

    LDB_ANN --> RECALL[""Recaller Modules src/everos/memory/search/recall.py""]
    LDB_FTS --> RECALL
```
Sources: [src/everos/memory/search/manager.py:155-179](), [src/everos/memory/search/dto.py:31-37](), [src/everos/memory/search/manager.py:58-81]()

---

## Core Retrieval Strategies

EverOS supports multiple retrieval methods via the `SearchMethod` enum [src/everos/memory/search/dto.py:31-37]():

| Method | Capability Tier | Description & Behavior |
| :--- | :--- | :--- |
| **Keyword** | Tier 1 | Sparse keyword retrieval using BM25/Tantivy. Leaves atomic facts unscored [src/everos/memory/search/manager.py:20-23](). |
| **Vector** | Tier 2 | Dense embedding similarity search via vector ANN [src/everos/memory/search/manager.py:8-12](). |
| **Hybrid** | Tier 2 | Combined sparse and dense recall merged via Reciprocal Rank Fusion (RRF) and logistic regression calibration [src/everos/memory/search/manager.py:14-16](). |
| **Agentic** | Tier 3 | Iterative two-round retrieval loop leveraging cross-encoder reranking and LLM judgment [src/everos/memory/search/manager.py:17-18](). |
| **LLM Multiround** | Tier 3 | Multi-round decomposition and decider loop executing sub-queries through `RoundDecider` [src/everos/memory/search/manager.py:76-76](). |

For a complete deep dive into recall modules, scoring pipelines, and shaper implementations, see **[Search Manager and Recall Strategies](#4.1)** and **[LLM Multi-Round Retrieval (Decider)](#4.3)**.

Sources: [src/everos/memory/search/manager.py:8-18](), [src/everos/memory/search/dto.py:31-37](), [src/everos/memory/search/manager.py:76-76]()

---

## Data Partitioning and Scoring

### Owner Type Partitioning
`SearchManager` hard-partitions incoming queries by `owner_type` [src/everos/memory/search/manager.py:3-7]():
- **User Track**: Queries target `episodes` and optionally `profiles` (when `include_profile=true`). Atomic facts are nested within episodes exclusively during hybrid runs [src/everos/memory/search/manager.py:5-6, 20-23]().
- **Agent Track**: Queries target `agent_cases` and `agent_skills` using skill-shaped rerank passages [src/everos/memory/search/manager.py:6-7]().

### Recall Scoring and Observability
Retrieval scores are evaluated and pushed asynchronously to observability sinks (such as Langfuse) using `RecallScoreSink` [src/everos/core/observability/tracing/scores.py:79-81]():
- `recall_top_score_raw`: Uncalibrated scores for unbounded methods like `KEYWORD` and single-route `VECTOR` [src/everos/core/observability/tracing/scores.py:47-47]().
- `recall_top_score`: Calibrated `[0, 1]` scores for `HYBRID`, `AGENTIC`, and `LLM_MULTIROUND` methods [src/everos/core/observability/tracing/scores.py:46-46]().

Sources: [src/everos/memory/search/manager.py:3-7](), [src/everos/core/observability/tracing/scores.py:46-49]()

---

## Internal Retrieval Flow

The flow of a retrieval request from the API entrypoint down to storage execution involves service orchestration, manager coordination, and storage repository recall.

**Natural Language Space to Code Entity Mapping: Retrieval Execution Flow**
```mermaid
sequenceDiagram
    participant NL as ""Natural Language Interface API""
    participant SVC as ""Search Service src/everos/service/search.py""
    participant SM as ""SearchManager src/everos/memory/search/manager.py""
    participant REC as ""Recaller Modules src/everos/memory/search/recall.py""
    participant LDB as ""LanceDB Storage Index lancedb_manager.py""

    NL->>SVC: ""POST /api/v2/memory/search""
    SVC->>SM: ""SearchManager.search(SearchRequest)""
    
    Note over SM: ""Hard Partition owner_type & Pipeline Resolution""
    
    alt owner_type == 'user'
        SM->>REC: ""EpisodeRecaller / ProfileRecaller""
    else owner_type == 'agent'
        SM->>REC: ""AgentCaseRecaller / AgentSkillRecaller""
    end

    REC->>LDB: ""Execute ANN / Tantivy FTS Query""
    LDB-->>REC: ""Candidate Rows""
    REC-->>SM: ""Scored Items & Candidates""
    SM-->>SVC: ""SearchResponse DTO""
    SVC-->>NL: ""JSON Response Envelope""
```
Sources: [src/everos/memory/search/manager.py:155-179](), [src/everos/service/search.py:113-115]()

---

## Child Pages

- **[Search Manager and Recall Strategies](#4.1)** — Detailed exploration of `SearchManager`, owner type separation, recall modules, agentic loops, hierarchy fusion, and scoring.
- **[Vector and BM25 Search Repositories](#4.2)** — Technical reference for the LanceDB persistence layer, schema migrations, vector indexes, and Tantivy full-text search.
- **[LLM Multi-Round Retrieval (Decider)](#4.3)** — Reference for the `llm_multiround` search method, `DeciderSettings`, `RoundDecider` loop, sub-query generation, and retry policies.

Sources: [src/everos/memory/search/manager.py:1-26]()

---

