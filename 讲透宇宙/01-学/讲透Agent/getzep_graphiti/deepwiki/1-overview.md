<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/graphiti · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/quickstart/README.md](examples/quickstart/README.md)
- [graphiti_core/search/search_filters.py](graphiti_core/search/search_filters.py)
- [graphiti_core/utils/maintenance/dedup_helpers.py](graphiti_core/utils/maintenance/dedup_helpers.py)
- [images/arxiv-screenshot.png](images/arxiv-screenshot.png)
- [images/graphiti-graph-intro.gif](images/graphiti-graph-intro.gif)
- [pyproject.toml](pyproject.toml)
- [signatures/version1/cla.json](signatures/version1/cla.json)
- [uv.lock](uv.lock)

</details>



Graphiti is a Python framework for building and querying **temporal knowledge graphs** designed for AI agents operating in dynamic environments. Unlike static knowledge graphs, Graphiti tracks how facts change over time, maintains provenance to source data, and supports both prescribed and learned ontologies [README.md:41-44]().

## Purpose and Scope

Graphiti enables real-time construction and querying of knowledge graphs from unstructured data streams, referred to as "episodes." The framework continuously integrates new information, automatically extracting entities and relationships while handling contradictions through explicit bi-temporal time tracking [README.md:45-48]().

**Key Differentiators:**
- **vs. Traditional RAG**: Graphiti provides continuous incremental updates instead of batch processing and uses hybrid retrieval (semantic + keyword + graph traversal) instead of vector-only search [README.md:46-56]().
- **vs. GraphRAG**: Graphiti supports real-time ingestion instead of static document summarization and uses temporal edge invalidation for contradiction resolution [README.md:129-132]().

Sources: [README.md:41-56](), [README.md:124-132]()

## What is a Context Graph?

A **context graph** in Graphiti is a temporal graph where nodes represent entities and edges represent facts. Every fact has a validity window: when it became true and when it was superseded [README.md:67-73]().

### Bi-Temporal Model
Graphiti tracks temporal dimensions for every relationship to enable historical reasoning:
1. `created_at`: When the data was first ingested into the system [graphiti_core/nodes.py:51-59]().
2. `valid_at`: When the event or fact actually occurred in the real world [graphiti_core/search/search_filters.py:62-62]().
3. `invalid_at`: When a fact is superseded by newer information [graphiti_core/edges.py:31-39]().
4. `expired_at`: Internal system time for versioning and logical deletions [graphiti_core/search/search_filters.py:65-65]().

Sources: [README.md:65-74](), [graphiti_core/nodes.py:51-59](), [graphiti_core/edges.py:31-39](), [graphiti_core/search/search_filters.py:62-65]()

## System Architecture

Graphiti uses a multi-layered architecture to decouple the core logic from specific database and AI providers.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Interface Layer"
        CLI["Direct Python API<br/>(Graphiti Class)"]
        MCP["MCP Server<br/>(mcp_server/)"]
        REST["FastAPI REST Service<br/>(server/graph_service/)"]
    end

    subgraph "Core Orchestration"
        G_CORE["Graphiti Orchestrator<br/>graphiti_core/graphiti.py"]
        SEARCH_SYS["Search System<br/>graphiti_core/search/search.py"]
        DEDUP["Deduplication Helpers<br/>graphiti_core/utils/maintenance/dedup_helpers.py"]
    end

    subgraph "Provider Abstraction"
        DRIVER_ABC["GraphDriver ABC<br/>graphiti_core/driver/driver.py"]
        LLM_ABC["LLMClient ABC<br/>graphiti_core/llm_client.py"]
        EMB_ABC["EmbedderClient ABC<br/>graphiti_core/embedder/client.py"]
    end

    subgraph "Storage & AI Backends"
        DB_NEO["Neo4j / FalkorDB<br/>Neptune"]
        LLM_PROV["OpenAI / Anthropic<br/>Gemini / Groq"]
        EMB_PROV["Voyage / OpenAI<br/>SentenceTransformers"]
    end

    CLI --> G_CORE
    MCP --> G_CORE
    REST --> G_CORE

    G_CORE --> SEARCH_SYS
    G_CORE --> DEDUP

    G_CORE --> LLM_ABC
    G_CORE --> EMB_ABC
    
    G_CORE --> DRIVER_ABC
    DRIVER_ABC --> DB_NEO
    LLM_ABC --> LLM_PROV
    EMB_ABC --> EMB_PROV
```
Sources: [graphiti_core/graphiti.py:26-59](), [graphiti_core/driver/driver.py:23-29](), [AGENTS.md:4-4](), [README.md:107-116]()

## Key Features

### 1. Hybrid Retrieval System
The `Graphiti.search()` method [graphiti_core/graphiti.py:216-217]() combines multiple strategies:
- **Semantic Search**: Vector similarity on entity/edge embeddings [examples/quickstart/README.md:76-78]().
- **Keyword Search**: BM25 full-text search on names and summaries [examples/quickstart/README.md:8-8]().
- **Graph Traversal**: Distance-based reranking using the top search result's source node UUID [examples/quickstart/README.md:77-77]().
- **Reranking**: Supports recipes like `NODE_HYBRID_SEARCH_RRF` for direct node search [examples/quickstart/README.md:78-78]().

Sources: [examples/quickstart/README.md:76-78](), [graphiti_core/graphiti.py:216-217](), [graphiti_core/search/search_filters.py:86-104]()

### 2. Multi-Provider Plugin Architecture
Graphiti supports various backends through abstract base classes and optional dependencies [pyproject.toml:27-41]():
- **Databases**: `Neo4jDriver`, `FalkorDriver`, and `NeptuneDriver` [AGENTS.md:4-4]().
- **LLMs**: Support for OpenAI, Anthropic, Gemini, and Groq [pyproject.toml:28-30]().
- **Embedders**: Support for VoyageAI and SentenceTransformers [pyproject.toml:36-39]().

Sources: [pyproject.toml:27-41](), [AGENTS.md:4-4](), [graphiti_core/driver/driver.py:23-29]()

### 3. Deduplication and Resolution
Graphiti employs a sophisticated deduplication strategy to maintain graph integrity:
- **Exact and Fuzzy Matching**: Uses MinHash and Locality-Sensitive Hashing (LSH) for entity resolution [graphiti_core/utils/maintenance/dedup_helpers.py:192-198]().
- **Entropy Filtering**: Filters out low-entropy names to ensure reliable fuzzy matching [graphiti_core/utils/maintenance/dedup_helpers.py:79-85]().
- **Node Promotion**: Upgrades generic canonical nodes when a duplicate carries more specific labels [graphiti_core/utils/maintenance/dedup_helpers.py:170-189]().

Sources: [graphiti_core/utils/maintenance/dedup_helpers.py:79-85](), [graphiti_core/utils/maintenance/dedup_helpers.py:170-198]()

## Code Entity Space Mapping

This diagram maps high-level system components to specific code entities within the `graphiti_core` package.

```mermaid
graph TD
    subgraph "Core Client"
        G_CLASS["Graphiti<br/>graphiti_core/graphiti.py"]
    end

    subgraph "Data Models"
        ENT_NODE["EntityNode<br/>graphiti_core/nodes.py"]
        EP_NODE["EpisodicNode<br/>graphiti_core/nodes.py"]
        ENT_EDGE["EntityEdge<br/>graphiti_core/edges.py"]
    end

    subgraph "Database Layer"
        DRV_BASE["GraphDriver ABC<br/>graphiti_core/driver/driver.py"]
        NEO_DRV["Neo4jDriver<br/>graphiti_core/driver/neo4j_driver.py"]
        FAL_DRV["FalkorDriver<br/>graphiti_core/driver/falkordb_driver.py"]
    end

    subgraph "Search & Retrieval"
        S_FILT["SearchFilters<br/>graphiti_core/search/search_filters.py"]
        PROP_FILT["PropertyFilter<br/>graphiti_core/search/search_filters.py"]
        DATE_FILT["DateFilter<br/>graphiti_core/search/search_filters.py"]
    end

    G_CLASS -->|orchestrates| S_FILT
    G_CLASS -->|manages| ENT_NODE
    G_CLASS -->|manages| ENT_EDGE
    G_CLASS -->|initializes| DRV_BASE
    
    DRV_BASE <|-- NEO_DRV
    DRV_BASE <|-- FAL_DRV
    
    S_FILT -->|contains| PROP_FILT
    S_FILT -->|contains| DATE_FILT
```
Sources: [graphiti_core/graphiti.py:137-151](), [graphiti_core/nodes.py:51-59](), [graphiti_core/edges.py:31-39](), [graphiti_core/search/search_filters.py:55-67]()

## Summary of Components

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| **Core Client** | `Graphiti` [graphiti_core/graphiti.py:137]() | The primary interface for `add_episode`, `add_episode_bulk`, and `search`. |
| **Node Model** | `EntityNode` [graphiti_core/nodes.py:53]() | Represents entities with names, labels, and summaries [graphiti_core/nodes.py:58-59](). |
| **Edge Model** | `EntityEdge` [graphiti_core/edges.py:34]() | Represents facts with temporal validity (`valid_at`, `invalid_at`). |
| **Search Filter** | `SearchFilters` [graphiti_core/search/search_filters.py:55]() | Defines criteria for filtering graph data by labels, types, and temporal windows [graphiti_core/search/search_filters.py:56-67](). |
| **Deduplication** | `DedupCandidateIndexes` [graphiti_core/utils/maintenance/dedup_helpers.py:150]() | Precomputed lookup structures (exact, fuzzy, LSH) for entity resolution [graphiti_core/utils/maintenance/dedup_helpers.py:192-205](). |

Sources: [graphiti_core/graphiti.py:137-151](), [graphiti_core/nodes.py:51-59](), [graphiti_core/edges.py:31-39](), [graphiti_core/search/search_filters.py:55-67](), [graphiti_core/utils/maintenance/dedup_helpers.py:150-205]()

---

