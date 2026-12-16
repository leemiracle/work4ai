<!-- source: DeepWiki mcp.deepwiki.com · repo manticoresoftware/manticoresearch · page 7 Extended Features · fetched 2026-11-19 -->

# Extended Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deps.txt](deps.txt)
- [dist/build_dockers/cross/external_toolchain/Dockerfile](dist/build_dockers/cross/external_toolchain/Dockerfile)
- [dist/build_dockers/cross/external_toolchain/entry_point.sh](dist/build_dockers/cross/external_toolchain/entry_point.sh)
- [dist/build_dockers/cross/sysroots/packages_focal.txt](dist/build_dockers/cross/sysroots/packages_focal.txt)
- [src/netfetch.cpp](src/netfetch.cpp)
- [src/netfetch.h](src/netfetch.h)
- [src/searchdbuddy.cpp](src/searchdbuddy.cpp)
- [src/searchdbuddy.h](src/searchdbuddy.h)
- [src/searchdhttp.h](src/searchdhttp.h)
- [test/clt-tests/buddy-plugins/test-enable-disable-buddy-plugin.rec](test/clt-tests/buddy-plugins/test-enable-disable-buddy-plugin.rec)
- [test/clt-tests/buddy-plugins/test-facet-with-option-fuzzy.rec](test/clt-tests/buddy-plugins/test-facet-with-option-fuzzy.rec)
- [test/clt-tests/buddy-plugins/test-fuzzy-search-dist-table.rec](test/clt-tests/buddy-plugins/test-fuzzy-search-dist-table.rec)
- [test/clt-tests/buddy-plugins/test-fuzzy-search.rec](test/clt-tests/buddy-plugins/test-fuzzy-search.rec)
- [test/clt-tests/buddy-plugins/test-fuzzy-trailing-semicolon.rec](test/clt-tests/buddy-plugins/test-fuzzy-trailing-semicolon.rec)
- [test/clt-tests/bugs/fuzzy-preserve-distance-exact-words.rec](test/clt-tests/bugs/fuzzy-preserve-distance-exact-words.rec)

</details>



## Purpose and Scope

This document covers advanced search capabilities and extensions in Manticore Search that go beyond core full-text indexing and retrieval. These features include the "Buddy" plugin architecture for extending SQL functionality, fuzzy matching and autocomplete, vector-based K-Nearest Neighbors (KNN) search, hybrid search combining text and vectors, and conversational AI capabilities.

For information about core indexing and storage, see [Index Types and Structure](#4.1). For query processing fundamentals, see [Query Execution Pipeline](#3.2). For ranking algorithms, see [Ranking and Sorting](#3.3).

---

## Buddy Plugin System

The Buddy plugin system is a sidecar architecture where a secondary process (the "Buddy" daemon) handles specialized tasks that are better suited for high-level implementation or require external dependencies. It communicates with the main `searchd` process via an internal HTTP protocol.

### Architecture and Lifecycle

The `searchd` daemon manages the lifecycle of the Buddy process, including starting, monitoring, and restarting it if it fails. The communication is handled using asynchronous pipes and a dedicated IO context.

```mermaid
graph TB
    subgraph "searchd Process Space"
        S_START["BuddyStart()"] -- "spawn" --> G_BUDDY["g_pBuddy (boost::process::child)"]
        S_TASK["Buddy Loop Task"] -- "monitor" --> G_BUDDY
        S_PIPE["g_pPipe (async_pipe)"] -- "read stderr/stdout" --> S_LOG["DaemonLogBuddyLine()"]
    end

    subgraph "Code Entities"
        CS_BUDDY["searchdbuddy.cpp"]
        CS_HTTP["searchdhttp.cpp"]
        CS_COMPAT["searchdhttp.h"]
    end

    G_BUDDY -- "Logs" --> S_PIPE
    S_LOG -- "sphInfo" --> LOG_FILE["searchd.log"]
```

**Sources**: [src/searchdbuddy.cpp:43-62](), [src/searchdbuddy.cpp:186-196](), [src/searchdbuddy.h:18-22]()

### Buddy Query Routing

When `searchd` receives a query (SQL or HTTP), it determines if the request should be handled by the core engine or forwarded to Buddy. This is common for commands like `CALL AUTOCOMPLETE`, `CALL SUGGEST`, or backup operations.

| Function | Role |
|----------|------|
| `IsBuddyQuery()` | Checks if a query's options or endpoint target Buddy. |
| `ProcessHttpQueryBuddy()` | Forwards HTTP requests to the Buddy URL (`g_sUrlBuddy`). |
| `ProcessSqlQueryBuddy()` | Forwards SQL-wrapped requests to the Buddy daemon. |

**Sources**: [src/searchdbuddy.cpp:45-46](), [src/searchdbuddy.h:21-26](), [src/searchdhttp.h:33-34]()

### Available Plugins

Buddy functionality is modularized into plugins, managed as external dependencies.

*   **Fuzzy/Autocomplete**: Logic for `CALL AUTOCOMPLETE` and `CALL SUGGEST`.
*   **Backup**: Integration with `manticore-backup` tool.
*   **Conversational**: Logic for `CALL CHAT`.
*   **Sharding**: Logic for distributing data across clusters.

**Sources**: [deps.txt:1-6]()

For details, see [Buddy Plugin System](#7.1).

---

## Fuzzy Search and Autocomplete

Fuzzy search allows for approximate matching (handling typos), while Autocomplete provides real-time suggestions. These features leverage the Buddy system to process dictionary-based expansions.

### Mechanics
Fuzzy matching typically requires the index to have `min_infix_len` or `min_prefix_len` enabled to allow for substring expansion. In SQL, this is often triggered by the `OPTION fuzzy=1` flag.

*   **Fuzzy Search**: Implemented by expanding query terms into a set of similar terms based on Levenshtein distance.
*   **Autocomplete**: Uses `CALL AUTOCOMPLETE()` to find completions for a given prefix within an index.

**Sources**: [test/clt-tests/buddy-plugins/test-fuzzy-search.rec:12-25](), [test/clt-tests/buddy-plugins/test-fuzzy-search.rec:38-39](), [test/clt-tests/bugs/fuzzy-preserve-distance-exact-words.rec:1-3]()

For details, see [Fuzzy Search and Autocomplete](#7.2).

---

## K-Nearest Neighbors (KNN) Search

KNN search enables vector similarity queries. Manticore Search supports storing high-dimensional vectors and performing efficient searches using HNSW (Hierarchical Navigable Small World) graphs.

### Vector Configuration
Vectors are stored in attributes defined in the schema. The system uses specialized libraries to handle the underlying vector storage and distance calculations.

```mermaid
graph LR
    subgraph "Natural Language Space"
        USER_Q["'Find similar documents'"]
    end

    subgraph "Code Entity Space"
        KNN_SET["KnnSearchSettings_t"]
        MCL_EMB["MCL Embeddings Integration"]
        KNN_LIB["knnlib.cpp / knnmisc.cpp"]
    end

    USER_Q --> MCL_EMB
    MCL_EMB -- "Vector" --> KNN_SET
    KNN_SET --> KNN_LIB
```

**Sources**: [deps.txt:3](), [src/searchdbuddy.h:18-26]()

For details, see [K-Nearest Neighbors (KNN) Search](#7.3).

---

## Hybrid Search and Joining

Hybrid search combines the strengths of traditional BM25 full-text search with KNN vector search. Results are typically merged using Reciprocal Rank Fusion (RRF) to provide a unified ranking.

### Hybrid Pipeline
*   **RRF Scoring**: Combines different search signals into a single score.
*   **Joins**: Support for `INNER JOIN` and `LEFT JOIN` between tables, managed by `joinsorter.cpp`.

**Sources**: [src/searchdhttp.h:128-132](), [test/clt-tests/buddy-plugins/test-facet-with-option-fuzzy.rec:8-13]()

For details, see [Hybrid Search and Joining](#7.4).

---

## Conversational Search (AI/LLM)

Manticore Search integrates with Large Language Models (LLMs) to provide conversational search capabilities through the `CALL CHAT` command.

### Conversational Flow
1.  **Context Retrieval**: Uses KNN to find relevant documents (RAG).
2.  **LLM Interaction**: Sends the query and retrieved context to an LLM provider.
3.  **History Management**: Maintains conversation state for multi-turn interactions.

For details, see [Conversational Search (AI/LLM)](#7.5).

---

## Full-Text Search Operators and Features

The core of Manticore's power lies in its sophisticated full-text query language, supporting boolean logic, proximity, and field-specific overrides.

### Operators Table
| Operator | Description | Subsystem |
|----------|-------------|-----------|
| `&`, `\|`, `!` | AND, OR, NOT boolean logic | `sphinxquery/` |
| `"..."~N` | Proximity search (within N words) | `tokenizer/` |
| `@field` | Field-level search | `CSphSchema` |
| `NEAR/N` | Proximity operator | `sphinxquery/` |

**Sources**: [test/clt-tests/buddy-plugins/test-fuzzy-search.rec:38](), [test/clt-tests/buddy-plugins/test-fuzzy-search.rec:65-71]()

For details, see [Full-Text Search Operators and Features](#7.6).

---

## Integrations

Manticore Search provides compatibility layers to integrate with existing ecosystems, most notably the Elasticsearch-compatible HTTP API.

### Elasticsearch Compatibility
The `HttpHandler_c` and `HttpCompatBaseHandler_c` classes in `searchdhttp.h` facilitate the translation of Elasticsearch-style JSON requests into internal Manticore operations.

*   **Bulk API**: Supports `_bulk` endpoints in NDJSON format.
*   **External Tools**: Compatible with Grafana, Kibana, and DBeaver.
*   **Data Ingestion**: Integrates with Kafka, Logstash, and Filebeat.

**Sources**: [src/searchdhttp.h:138-148](), [src/searchdhttp.h:166-170](), [src/searchdhttp.h:131-132]()

For details, see [Integrations](#7.7).

---

