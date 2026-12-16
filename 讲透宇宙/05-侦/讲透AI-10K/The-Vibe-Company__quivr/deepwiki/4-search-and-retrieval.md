<!-- source: DeepWiki mcp.deepwiki.com · repo The-Vibe-Company/quivr · page 4 Search and Retrieval · fetched 2026-11-19 -->

# Search and Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/plugins/write-a-retrieval-plugin.mdx](docs-site/plugins/write-a-retrieval-plugin.mdx)
- [docs-site/run-quivr/search-profiles.mdx](docs-site/run-quivr/search-profiles.mdx)
- [internal/adapters/postgres/embeddings_test.go](internal/adapters/postgres/embeddings_test.go)
- [internal/content/embeddings.go](internal/content/embeddings.go)
- [internal/processing/enrichment.go](internal/processing/enrichment.go)
- [internal/processing/enrichment_test.go](internal/processing/enrichment_test.go)
- [internal/processing/fill_test.go](internal/processing/fill_test.go)
- [internal/processing/plugin.go](internal/processing/plugin.go)
- [internal/processing/processing.go](internal/processing/processing.go)
- [internal/retrieval/retrieval.go](internal/retrieval/retrieval.go)
- [internal/transport/httpapi/search.go](internal/transport/httpapi/search.go)
- [plugins/jev-rerank/README.md](plugins/jev-rerank/README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the search and retrieval subsystem in Quivr, encompassing lexical, semantic, and hybrid search strategies, retrieval profiles, faceting, projection rebuilds, and vector indexing adapters. Quivr decouples content ingestion and normalization from search execution, routing queries across generational projections backed by Weaviate and PostgreSQL stores `[internal/retrieval/retrieval.go:1-3]()`, `[internal/transport/httpapi/search.go:78-78]()`.

As a parent page, this document outlines the high-level architecture and sub-topic relationships. For detailed implementation mechanics, refer to the child pages:
- **4.1** [Search Execution and Facets](#4.1) — httpapi search/facets handlers, retrieval plugin invocation, candidate hydration, and profiles.
- **4.2** [Projection Rebuilds and Route Cutover](#4.2) — Rebuilder worker, RebuildStore/OperationStore, validation ledgers, and atomic activation.
- **4.3** [Weaviate Vector Index Adapter](#4.3) — internal/adapters/weaviate projection writes, item mapping, quantization, and purge limits.

---

## 1. Search and Retrieval Architecture Overview

The retrieval subsystem handles user queries by resolving corpus routing, invoking configured retrieval plugins (`core.retrieve`, `jev.rerank`), querying underlying vector and lexical indexes, and hydrating candidates with canonical metadata `[internal/retrieval/retrieval.go:1-3]`, `[internal/transport/httpapi/search.go:78-83]()`.

### Search Pipeline Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserSearchQuery"] --> B["ProfileResolutionAndRouting"]
        B --> C["CandidateRetrievalAndFusion"]
        C --> D["HydrationAndReranking"]
        D --> E["RankedSearchHitsAndFacets"]
    end
    subgraph "CodeEntitySpace"
        F["internal/transport/httpapi/search.go:search"] --> G["internal/retrieval/retrieval.go:Service"]
        G --> H["internal/transport/httpapi/search.go:QueryEncoder"]
        H --> I["internal/adapters/weaviate:Projection"]
        I --> J["internal/content/embeddings.go:VectorIndex"]
    end
    A -.-> F
    B -.-> G
    C -.-> I
    D -.-> H
    E -.-> J
```
Sources: `[internal/transport/httpapi/search.go:18-120]()`, `[internal/retrieval/retrieval.go:1-177]()`, `[internal/content/embeddings.go:1-71]()`

---

## 2. Core Sub-Topics and Child References

### 4.1 Search Execution and Facets

Search requests enter via HTTP API handlers (`[internal/transport/httpapi/search.go:18-18]()`), where request payloads are validated, rate-limited via active search concurrency constraints (`maxConcurrentSearches` bounded at 64), and dispatched to the retrieval service (`[internal/transport/httpapi/search.go:68-78]()`). Queries support multiple modes (lexical, vector, hybrid), search profiles (`default`, `deep`), and source/metadata filters (`[internal/retrieval/retrieval.go:76-103]()`). Retrieval plugins execute iterative rounds, fetching candidates, applying reciprocal rank fusion (RRF) or relative score fusion, and optionally re-ranking candidates using advanced models like Jev (`plugins/jev-rerank/README.md:1-81`).

For detailed implementation of search handlers, retrieval plugin invocation, candidate hydration, facet counting, and profiles, see [Search Execution and Facets](#4.1).

Sources: `[internal/transport/httpapi/search.go:1-155]()`, `[internal/retrieval/retrieval.go:1-177]()`, `[plugins/jev-rerank/README.md:1-80]()`

### 4.2 Projection Rebuilds and Route Cutover

Corpus generation projections organize searchable versions into immutable indices. When vector spaces, tokenization policies, or embedding models change, rebuilder workers execute background rebuild operations using `RebuildStore` and `OperationStore`. Candidates and checkpoints track indexing progress against validation ledgers before an atomic cutover swaps generation routing pointers inside `corpus_projection_routes`. Failed or conflicting projections are safely quarantined without disrupting live query traffic.

For deep technical details on the rebuilder worker, state checkpoints, validation ledgers, and atomic route activation, see [Projection Rebuilds and Route Cutover](#4.2).

Sources: `[internal/processing/processing.go:1-45]()`, `[internal/retrieval/retrieval.go:145-163]()`

### 4.3 Weaviate Vector Index Adapter

The vector index adapter (`internal/adapters/weaviate`) bridges Quivr's projection model with Weaviate's vector database. It manages projection writes, item mapping between Quivr segments and Weaviate objects, vector index configuration, rotational quantization settings (`rq-8`, `rq-1`, `none`), rescore limits, and purge paths `[internal/content/embeddings.go:49-87]()`.

For configuration specifics, projection write pipelines, index quantization tuning, and purge constraints, see [Weaviate Vector Index Adapter](#4.3).

Sources: `[internal/content/embeddings.go:49-87]()`, `[internal/retrieval/retrieval.go:157-163]()`

---

