<!-- source: DeepWiki mcp.deepwiki.com · repo EverMind-AI/EverOS · page 11 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [CHANGELOG.md](CHANGELOG.md)
- [QUICKSTART.md](QUICKSTART.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/reflection.md](docs/reflection.md)
- [docs/use-cases.md](docs/use-cases.md)
- [src/everos/config/default.toml](src/everos/config/default.toml)
- [src/everos/config/settings.py](src/everos/config/settings.py)

</details>



This page provides technical definitions and code-level references for the core concepts, data entities, and domain-specific terminology used in EverOS.

## Core Data Entities

The following entities form the backbone of the memory representation in EverOS, leveraging a three-piece storage stack: Markdown as the source of truth, SQLite for operational state, and LanceDB for the search index [README.md:60-63]().

### MemCell
The **MemCell** (Memory Cell) is the fundamental unit of storage for raw ingested data. It represents a "segment" of a conversation or stream that has been bounded by logical topic shifts or hard limits.
*   **Implementation:** Managed in the SQLite buffer via `MemCellRepository`.
*   **Data Flow:** Raw messages are accumulated in the `unprocessed_buffer` table until a boundary is detected. Once a boundary is hit, a `MemCell` is persisted to SQLite as a ledger entry before extraction [docs/how-memory-works.md:110-116]().

### Episode (Episodic Memory)
A narrative summary of a `MemCell`. It transforms raw logs into a human-readable and LLM-friendly story format, capturing the "what happened" of a specific interaction segment.
*   **Storage Strategy:** Daily-log append. Entries are stored in `episodes/episode-<YYYY-MM-DD>.md` [docs/how-memory-works.md:59-60]().
*   **Retrieval:** Handled by `EpisodeRecaller` using LanceDB for vector and BM25 search.

### AtomicFact
Discrete, high-precision factual units extracted from memory segments. These represent the most granular queryable knowledge units.
*   **Storage Strategy:** Daily-log append (hidden). Stored in `.atomic_facts/atomic_fact-<YYYY-MM-DD>.md` [docs/how-memory-works.md:61-62]().
*   **Data Structure:** Contains the fact string, a category, and a list of source episode IDs.

### AgentCase
A specialized memory type for agents that captures a complete "problem-solving trajectory." It includes the task intent, the approach taken, and the quality of the result.
*   **Extraction:** Analyzes the agent's reasoning chain and tool usage. Stored in `.cases/` [docs/how-memory-works.md:67-68]().

### AgentSkill
A distilled, reusable "capability" or "pattern" extracted from multiple `AgentCase` instances. Skills represent procedural memory and evolve over time.
*   **Storage Strategy:** Stored in `skills/skill_<name>/SKILL.md` [docs/how-memory-works.md:69-70]().

### Profile (User Profile)
A long-term representation of a user containing explicit facts and implicit behavioral patterns.
*   **Implementation:** Managed by `ProfileWriter` which performs an atomic overwrite of the profile markdown file `user.md` [docs/how-memory-works.md:58]().

### Foresight
Anticipatory memory units that capture predicted user needs or future tasks based on current context. Stored in `.foresights/foresight-<YYYY-MM-DD>.md` [docs/how-memory-works.md:64-65]().

### Knowledge Document & Topic
The components of the Knowledge Base subsystem. A **Knowledge Document** is an uploaded file (PDF/HTML/DOCX). A **Knowledge Topic** is an LLM-extracted section of that document.
*   **Hierarchy:** Three-tier structure: L0 Category, L1 Document, L2 Topic [docs/knowledge.md:30-37]().
*   **Storage:** Stored in the `knowledge/` directory of the memory root [docs/knowledge.md:55]().

Sources: [README.md:60-63](), [docs/how-memory-works.md:58-70](), [docs/how-memory-works.md:110-116](), [docs/knowledge.md:30-37](), [docs/knowledge.md:55]()

---

## Architectural Concepts

### Cascade Daemon
The subsystem responsible for keeping the derived search index (LanceDB or Milvus) in sync with the Markdown source of truth [README.md:58]().
*   **Quiesce:** `POST /api/v2/cascade/quiesce` drains the Markdown-to-index queue and stops the cascade subsystem until restart [CHANGELOG.md:37-40]().
*   **Startup Switches:** Can disable all cascade work or only the filesystem watcher for managed read-only workloads [CHANGELOG.md:40-41]().

### OME (Offline Memory Engine)
A background task scheduler isolated from the main request-response path. It handles long-running memory evolution tasks like reflection and clustering.
*   **Bounded Attempts:** One strategy attempt now has a 1,800-second default wall-clock timeout [CHANGELOG.md:43-44]().
*   **Hot-Reload:** `ome.toml` configuration changes hot-reload without requiring a server restart [docs/reflection.md:40]().

### Reflection
An OME strategy (`reflect_episodes`) for offline memory self-improvement. It implements a pipeline to consolidate fragmented episodes [docs/reflection.md:115-116]().
*   **Pipeline:** Select → Merge → Re-extract → Deprecate [docs/reflection.md:115-116]().
*   **Frequency:** Runs automatically every Monday at 02:00 by default, configurable via `cron` in `ome.toml` [docs/reflection.md:31-37]().

### Memory Root
The single directory holding all persisted memory for an EverOS instance. Data is partitioned by `<app_id>/<project_id>` [docs/how-memory-works.md:47-48]().
*   **Resolution:** The `resolve_root()` function determines the memory root path, prioritizing explicit arguments, then the `EVEROS_ROOT` environment variable, and finally `~/.everos` [src/everos/config/settings.py:43-60]().

### Tiered Capability Model
A graceful degradation model based on available providers.
*   **Tier 1 (LLM only):** Supports keyword search [QUICKSTART.md:11-12]().
*   **Tier 2 (LLM + Embedding):** Adds vector and hybrid search [QUICKSTART.md:11-12]().
*   **Tier 3 (LLM + Embedding + Rerank):** Adds agentic search [QUICKSTART.md:11-12]().

### Observability & Tracing
Native OpenTelemetry tracing support for monitoring memory operations.
*   **TracingLifespanProvider:** Initializes the OTel tracer provider and recall-score sink at startup.
*   **ObservabilitySettings:** Configuration block `[observability]` in `everos.toml`.

Sources: [README.md:58](), [CHANGELOG.md:37-44](), [docs/reflection.md:31-40](), [docs/reflection.md:115-116](), [docs/how-memory-works.md:47-48](), [src/everos/config/settings.py:43-60](), [QUICKSTART.md:11-12]()

---

## DeepSeek Harness (DSH) Plugin Terms

The EverOS DSH plugin integrates persistent memory into Cordis-based agent environments.

*   **defer_extraction:** An optimization that delays memory extraction until the session ends or a threshold is reached, reducing LLM overhead during active chat.
*   **fail-open:** A design principle where memory retrieval/capture errors do not crash the agent's main execution loop.
*   **Cordis profile:** The YAML configuration file defining agent identity and memory settings for the DSH plugin.
*   **DSH session:** A logical grouping of messages mapped to an EverOS `session_id`.
*   **recall injection:** The process of inserting retrieved memories into the agent's system prompt or context window.
*   **capture policy:** Rules defining which messages or trajectories are eligible for extraction into permanent memory.

Sources: [docs/use-cases.md:47-54]()

---

## Derived Index Backends

EverOS supports pluggable backends for its derived vector/BM25 index. Markdown remains the source of truth, so switching backends is a rebuild, not a migration [CHANGELOG.md:75-77]().

### LanceDB
The default embedded derived-index backend [src/everos/config/default.toml:55]().
*   **Read Consistency:** Configurable via `read_consistency_seconds` in `[lancedb]` settings [src/everos/config/default.toml:45-52]().
*   **Cosine Distance:** Vector search now uses cosine distance everywhere, including LanceDB [CHANGELOG.md:121-125]().

### Milvus
An optional remote derived-index backend [CHANGELOG.md:89]().
*   **Installation:** Requires `pip install everos[milvus]` [CHANGELOG.md:90]().
*   **Configuration:** Configured via the `[milvus]` section in `everos.toml`, specifying `uri`, `token`, `db_name`, `consistency_level`, and `collection_prefix` [CHANGELOG.md:95-103]().
*   **Remote Only:** Embedded Milvus Lite is not supported [CHANGELOG.md:109-112]().
*   **Startup Verification:** Verifies the physical collection field by field at startup to ensure schema agreement [CHANGELOG.md:116-120]().

Sources: [CHANGELOG.md:75-125](), [src/everos/config/default.toml:45-55]()

---

## Search Methods

EverOS provides several search methods, with availability depending on the configured tiered capabilities.

### keyword
A basic search method that uses BM25 full-text search on the derived index. Available in Tier 1 [QUICKSTART.md:197]().

### vector
Performs Approximate Nearest Neighbor (ANN) search using vector embeddings. Requires an `[embedding]` provider (Tier 2) [QUICKSTART.md:197]().

### hybrid
Combines BM25 keyword search and vector ANN search, typically using Reciprocal Rank Fusion (RRF) for result merging. Requires an `[embedding]` provider (Tier 2) [QUICKSTART.md:197]().

### agentic
An advanced search method that leverages a rerank model to improve relevance of hybrid search results. Requires an `[rerank]` provider (Tier 3) [QUICKSTART.md:197]().

### llm_multiround
An LLM-guided multi-round retrieval method for user memory [CHANGELOG.md:22-23]().
*   **Decider:** Uses a separately configurable LLM (`[decider]` section) to iteratively select core evidence and generate follow-up queries [CHANGELOG.md:28-29]().
*   **Loop Tuning:** Configurable parameters include `max_rounds`, `seed_topk`, `subq_topk`, `max_subqueries`, `rrf_k`, `no_new_core_patience`, `per_subquery_guarantee`, `retries`, `retry_backoff_seconds`, `core_overflow`, `full_text`, and `fallback_core` [src/everos/config/default.toml:98-110]().
*   **Degradation:** If the decider model is unavailable or fails, the retrieval loop falls back to a fixed top-ranked core [src/everos/config/default.toml:89-90]().

Sources: [CHANGELOG.md:22-29](), [src/everos/config/default.toml:98-110](), [src/everos/config/default.toml:89-90](), [QUICKSTART.md:197]()

---

## Technical Architecture Diagrams

### Memory Pipeline and Maintenance Hardening
This diagram bridges the Natural Language Space to Code Entities, highlighting the maintenance hardening.

Title: Memory Pipeline and Maintenance Hardening
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        M1["User Message"]
        MM["Multimodal Asset"]
    end

    subgraph "Entrypoint_Layer"
        API["POST /api/v2/memory/add"]
        OME_TRIGGER["POST /api/v2/ome/trigger"]
        CASCADE_QUIESCE["POST /api/v2/cascade/quiesce"]
    end

    subgraph "Service_Layer"
        MEM_SERVICE["MemorizeService"]
        MEMORY_SPAN["memory_span (Tracing)"]
        OME_ENGINE["OME Engine (engine_sem)"]
    end

    subgraph "Persistence_Layer"
        UNPROCESSED_BUFFER["UnprocessedBuffer (SQLite)"]
        MARKDOWN_WRITER["MarkdownWriter (sanitize_dirname)"]
        LANCEDB_STORE["LanceDB (VectorStoreBusyError)"]
        MILVUS_STORE["Milvus (Remote)"]
    end

    subgraph "Maintenance_Loops"
        OPTIMIZE_BEAT["Optimize Beat (Lock-free)"]
        PRUNE_BEAT["Prune Beat (Write-locked)"]
        HUSK_SWEEP["Husk Sweep (Dir Cleanup)"]
    end

    M1 & MM --> API
    API -- "Ingest" --> MEM_SERVICE
    MEM_SERVICE -- "Trace" --> MEMORY_SPAN
    MEMORY_SPAN -- "Write .md" --> MARKDOWN_WRITER
    MARKDOWN_WRITER -- "CascadeWorker" --> LANCEDB_STORE
    MARKDOWN_WRITER -- "CascadeWorker" --> MILVUS_STORE
    OME_TRIGGER -- "Dispatch" --> OME_ENGINE
    OME_ENGINE -- "Supervised Loop" --> LANCEDB_STORE
    OME_ENGINE -- "Supervised Loop" --> MILVUS_STORE
    LANCEDB_STORE --- OPTIMIZE_BEAT & PRUNE_BEAT & HUSK_SWEEP
    MILVUS_STORE --- OPTIMIZE_BEAT & PRUNE_BEAT
    CASCADE_QUIESCE -- "Stop Cascade" --> LANCEDB_STORE
    CASCADE_QUIESCE -- "Stop Cascade" --> MILVUS_STORE
```
Sources: [CHANGELOG.md:37-41](), [CHANGELOG.md:89-120]()

### Search Methods and Recall Scoring
This diagram shows how search methods map to capability tiers and how scores are reported.

Title: Search Methods and Recall Scoring
```mermaid
graph LR
    subgraph "Search_Methods"
        KEYWORD_SEARCH["SearchMethod.KEYWORD (Tier 1)"]
        VECTOR_SEARCH["SearchMethod.VECTOR (Tier 2)"]
        HYBRID_SEARCH["SearchMethod.HYBRID (Tier 2)"]
        AGENTIC_SEARCH["SearchMethod.AGENTIC (Tier 3)"]
        LLM_MULTIROUND["SearchMethod.LLM_MULTIROUND (Tier 3)"]
    end

    subgraph "Recall_Logic"
        SEARCH_MANAGER["SearchManager"]
        DECIDER_LLM["Decider LLM ([decider])"]
        RECALL_SCORE_SINK["RecallScoreSink (Async Queue)"]
    end

    subgraph "Metrics_Sink"
        RAW_SCORE["recall_top_score_raw (Uncalibrated)"]
        CALIBRATED_SCORE["recall_top_score (Calibrated)"]
        RECALL_HIT["recall_hit (Boolean)"]
    end

    KEYWORD_SEARCH & VECTOR_SEARCH & HYBRID_SEARCH & AGENTIC_SEARCH --> SEARCH_MANAGER
    LLM_MULTIROUND -- "Sub-queries" --> DECIDER_LLM
    DECIDER_LLM -- "Refined Candidates" --> SEARCH_MANAGER
    SEARCH_MANAGER -- "emit_recall_scores" --> RECALL_SCORE_SINK
    RECALL_SCORE_SINK -- "BM25/Cosine" --> RAW_SCORE
    RECALL_SCORE_SINK -- "LR/Cross-Encoder" --> CALIBRATED_SCORE
    RECALL_SCORE_SINK -- "Threshold Check" --> RECALL_HIT
```
Sources: [CHANGELOG.md:22-29](), [src/everos/config/default.toml:75-110]()

---

## Abbreviations and Domain Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **VectorStoreBusyError** | Raised when a LanceDB write-lock acquisition exceeds the deadline. | |
| **sanitize_dirname** | Shared helper to prevent path traversal (CWE-22) by stripping separators and normalization. | |
| **engine_sem** | The OME concurrency semaphore, released during strategy backoff sleeps to prevent starvation. | |
| **not_dispatched** | OME status indicating all strategy gates (e.g. `force: true`) rejected the trigger. | [CHANGELOG.md:39-45]() |
| **runs** | Field in `POST /api/v2/ome/trigger` response indicating dead-lettered strategy runs. | [CHANGELOG.md:42-45]() |
| **husk sweep** | Periodic cleanup of empty `_indices/<uuid>/` directories in LanceDB. | |
| **write-lock pool** | Mechanism to manage concurrent write access to LanceDB tables. | |
| **MAX_SKILLS_IN_PROMPT** | The limit for strong-consistency candidate sets in agent skill extraction. | |
| **SkillClusterUpdated** | Event signaling that an agent skill cluster has been updated, triggering re-indexing. | |
| **recall_top_score_raw** | Relevance score for uncalibrated methods (KEYWORD/VECTOR). | |
| **recall_top_score** | Calibrated [0, 1] score for HYBRID and AGENTIC methods. | |
| **recall_hit** | Boolean metric indicating if a search returned a relevant result above a threshold. | |
| **memory_span** | Decorator for tracing memory operations with OpenTelemetry. | |
| **capture_content** | Function to capture LLM prompt/response content for tracing. | |
| **traceparent** | HTTP header for propagating OpenTelemetry trace context. | |
| **CAPABILITY_UNAVAILABLE** | HTTP 503 error returned when a requested feature lacks a configured provider (e.g., LibreOffice for office docs). | |
| **SIGTERM budget exhaustion** | When a background loop exceeds its allowed number of failures and is terminated. | |
| **optimize/prune/rebuild beats** | Scheduled maintenance tasks for LanceDB/Milvus index. | |
| **LanceDB schema v2** | Updated LanceDB schema supporting nullable vectors for Tier 1 compatibility. | |
| **nullable vector** | A feature in LanceDB schema v2 allowing entries without an embedding vector. | |
| **cascade backfill** | CLI command to re-index existing Markdown files into the derived index. | |
| **CWE-22** | Common Weakness Enumeration for Path Traversal. Addressed by `sanitize_dirname`. | |
| **decider** | The LLM used in `llm_multiround` search to select core evidence and generate sub-queries. | [CHANGELOG.md:28-29]() |
| **milvus** | An optional remote derived-index backend. | [CHANGELOG.md:89]() |
| **quiesce** | The act of draining the cascade queue and stopping the cascade subsystem. | [CHANGELOG.md:37-40]() |

Sources: [CHANGELOG.md:28-45](), [CHANGELOG.md:89](), [CHANGELOG.md:37-40]()