<!-- source: DeepWiki mcp.deepwiki.com · repo xerj-org/xerj · page 1 XERJ Overview · fetched 2026-11-19 -->

# XERJ Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/FAST_BUILDS.md](docs/FAST_BUILDS.md)
- [docs/WHY_XERJ.md](docs/WHY_XERJ.md)
- [docs/XERJ_VS_LUCENE.md](docs/XERJ_VS_LUCENE.md)
- [engine/Cargo.lock](engine/Cargo.lock)
- [engine/Cargo.toml](engine/Cargo.toml)
- [engine/README.md](engine/README.md)
- [engine/crates/xerj-autoindex/Cargo.toml](engine/crates/xerj-autoindex/Cargo.toml)
- [engine/crates/xerj-autoindex/src/extract/code.rs](engine/crates/xerj-autoindex/src/extract/code.rs)
- [engine/crates/xerj-autoindex/src/reconcile_plan.rs](engine/crates/xerj-autoindex/src/reconcile_plan.rs)
- [engine/crates/xerj-common/src/lib.rs](engine/crates/xerj-common/src/lib.rs)
- [engine/crates/xerj-engine/Cargo.toml](engine/crates/xerj-engine/Cargo.toml)
- [engine/crates/xerj-engine/tests/docs_capability_lists.rs](engine/crates/xerj-engine/tests/docs_capability_lists.rs)
- [engine/crates/xerj-engine/tests/product_experience.rs](engine/crates/xerj-engine/tests/product_experience.rs)
- [landing/for-agents.html](landing/for-agents.html)
- [landing/index.html](landing/index.html)
- [landing/llms-full.txt](landing/llms-full.txt)
- [landing/llms.txt](landing/llms.txt)
- [scripts/verify-release.sh](scripts/verify-release.sh)
- [xerj-ux/test/brain-map-pipeline.test.mjs](xerj-ux/test/brain-map-pipeline.test.mjs)

</details>



XERJ is an AI-native search engine and retrieval integration hub written in Rust. It provides a single-binary solution that replaces the traditional stack of search engines, vector databases, embedding services, and agent memory stores [landing/llms.txt:3-3](). Designed for high-performance retrieval with zero configuration, XERJ exposes an Elasticsearch 8.x-compatible REST API as a transport layer while providing first-class primitives for AI agents, such as hybrid retrieval and namespaced long-term memory [landing/llms-full.txt:3-12]().

## Design Thesis

XERJ is built on the premise that AI agents require a different retrieval architecture than traditional keyword search engines. Its design focuses on:

*   **Zero-Config Onboarding:** The `autoindex` command automatically sniffs, samples, and indexes mixed-format folders (PDF, Code, SQL, etc.) into typed indices without manual schema definition [landing/llms.txt:3-3]().
*   **AI-Native Primitives:** Server-side hybrid fusion (BM25 + kNN), namespaced memory for agents, and built-in embedders (Lexical by default, Neural optional) [landing/llms-full.txt:21-35]().
*   **Operational Simplicity:** A single ~36MB static binary with no JVM dependency, sub-second cold starts, and embedded storage [ROADMAP.md:29-29](), [landing/llms-full.txt:32-32]().
*   **Wire Compatibility:** Adoption of the Elasticsearch 8.13 wire protocol as a "zero-migration" bridge for existing tools and libraries [landing/llms-full.txt:63-64]().

## Key Capabilities

| Capability | Description |
| :--- | :--- |
| **Full-Text Search** | BM25 scoring with 50+ supported query types [ROADMAP.md:19-19](). |
| **Vector Search** | HNSW-served kNN for dense vectors with exact rescoring [ROADMAP.md:23-23](). |
| **Hybrid Retrieval** | Combined BM25 and kNN using RRF or Linear fusion [ROADMAP.md:24-24](). |
| **Auto-Indexing** | Tree-sitter AST extraction for 34 languages and support for 13 format families [ROADMAP.md:25-25](). |
| **Agent Memory** | Namespaced `/_memory` API for persistent long-term storage and recall [ROADMAP.md:26-26](). |
| **Audit & Security** | Tamper-evident hash-chained audit logs and API-key-based RBAC [AGENTS.md:55-56](). |

## System Architecture

The XERJ codebase is structured as a workspace of specialized crates, coordinated by the `xerj-engine` integration hub [engine/Cargo.toml:1-20]().

### Code Entity Mapping: Integration Flow
This diagram maps the high-level system concepts to the specific Rust crates and structs that implement them.

```mermaid
graph TD
    subgraph "API Layer"
        xerj_api["xerj-api crate"]
        es_compat_rs["es_compat.rs"]
        native_rs["native.rs"]
        memory_api_rs["memory_api.rs"]
        xerj_api -- "ES-compatible REST" --> es_compat_rs
        xerj_api -- "Native REST" --> native_rs
        xerj_api -- "Agent Memory API" --> memory_api_rs
    end

    subgraph "Core Engine"
        xerj_engine["xerj-engine crate"]
        engine_struct["Engine struct"]
        index_struct["Index struct"]
        xerj_engine --> engine_struct
        engine_struct --> index_struct
    end

    subgraph "Subsystems"
        xerj_query["xerj-query crate"]
        query_node_ast["QueryNode AST"]
        xerj_storage["xerj-storage crate"]
        index_store["IndexStore"]
        xerj_fts["xerj-fts crate"]
        fts_memtable["FtsMemtable"]
        xerj_vector["xerj-vector crate"]
        hnsw_graph["HNSW Graph"]
        xerj_ai["xerj-ai crate"]
        embedder_registry["Embedder Registry"]

        xerj_query --> query_node_ast
        xerj_storage --> index_store
        xerj_fts --> fts_memtable
        xerj_vector --> hnsw_graph
        xerj_ai --> embedder_registry
    end

    es_compat_rs -- "JSON Request" --> engine_struct
    native_rs -- "Native Request" --> engine_struct
    memory_api_rs -- "Memory Operations" --> engine_struct

    engine_struct -- "Query Processing" --> xerj_query
    engine_struct -- "Data Storage" --> xerj_storage
    engine_struct -- "Full-Text Indexing" --> xerj_fts
    engine_struct -- "Vector Indexing" --> xerj_vector
    engine_struct -- "Embedding" --> xerj_ai
```
**Sources:** [engine/Cargo.toml:9-19](), [landing/llms-full.txt:16-16](), [landing/llms-full.txt:21-35]().

### Ingest and Search Paths
The relationship between the major subsystems during document ingest and retrieval.

```mermaid
graph LR
    subgraph "Ingest Path"
        ClientIngest[Client] -- "POST /_bulk" --> XerjApiIngest[xerj-api]
        XerjApiIngest -- "Documents" --> XerjEngineIngest[xerj-engine]
        XerjEngineIngest -- "WAL Write" --> XerjStorageIngest[xerj-storage]
        XerjEngineIngest -- "In-Memory FTS" --> XerjFtsIngest[xerj-fts]
        XerjEngineIngest -- "Vector Graph Update" --> XerjVectorIngest[xerj-vector]
        XerjEngineIngest -- "Embed (if configured)" --> XerjAiIngest[xerj-ai]
    end

    subgraph "Search Path"
        ClientSearch[Client] -- "POST /_search" --> XerjApiSearch[xerj-api]
        XerjApiSearch -- "ES JSON Query" --> XerjQuerySearch[xerj-query]
        XerjQuerySearch -- "QueryNode AST" --> XerjEngineSearch[xerj-engine]
        XerjEngineSearch -- "FTS Scan" --> XerjFtsSearch[xerj-fts]
        XerjEngineSearch -- "HNSW/Brute-force kNN" --> XerjVectorSearch[xerj-vector]
        XerjEngineSearch -- "Columnar/DocValues" --> XerjStorageSearch[xerj-storage]
        XerjEngineSearch -- "Hybrid Fusion (RRF/Linear)" --> XerjApiSearch
    end
```
**Sources:** [docs/ARCHITECTURE.md](), [ROADMAP.md:16-29](), [landing/llms-full.txt:21-35]().

## Navigation

For deeper exploration of the system, refer to the following child pages:

*   **[Architecture Overview](#1.1)**: Bird's-eye view of the crate layout, the search/ingest paths, and crate relationships.
*   **[Getting Started](#1.2)**: Installation, binary usage, and the first `autoindex` workflow.
*   **[Configuration Reference](#1.3)**: Detailed guide to the TOML configuration system, including `ResourceGovernor` settings.

**Sources:**
* [landing/llms.txt:3-3]()
* [landing/llms-full.txt:3-12, 21-35, 63-64]()
* [ROADMAP.md:19-29]()
* [engine/Cargo.toml:1-20]()
* [AGENTS.md:55-56]()

---

