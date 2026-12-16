<!-- source: DeepWiki mcp.deepwiki.com · repo xerj-org/xerj · page 4 Vector Search and AI Features · fetched 2026-11-19 -->

# Vector Search and AI Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/EXPERIMENTAL_ONNX.md](docs/EXPERIMENTAL_ONNX.md)
- [docs/recipes/semantic-search-rag.md](docs/recipes/semantic-search-rag.md)
- [engine/crates/xerj-ai/Cargo.toml](engine/crates/xerj-ai/Cargo.toml)
- [engine/crates/xerj-ai/src/embedder.rs](engine/crates/xerj-ai/src/embedder.rs)
- [engine/crates/xerj-ai/src/lib.rs](engine/crates/xerj-ai/src/lib.rs)
- [engine/crates/xerj-ai/src/neural.rs](engine/crates/xerj-ai/src/neural.rs)
- [engine/crates/xerj-ai/src/onnx.rs](engine/crates/xerj-ai/src/onnx.rs)
- [engine/crates/xerj-vector/examples/recall_probe.rs](engine/crates/xerj-vector/examples/recall_probe.rs)
- [engine/crates/xerj-vector/examples/storage_view_search_bench.rs](engine/crates/xerj-vector/examples/storage_view_search_bench.rs)
- [engine/crates/xerj-vector/src/hnsw.rs](engine/crates/xerj-vector/src/hnsw.rs)
- [engine/crates/xerj-vector/tests/fixtures/hnsw-v2-pre-storage-view.hex](engine/crates/xerj-vector/tests/fixtures/hnsw-v2-pre-storage-view.hex)
- [landing/docs/compression.html](landing/docs/compression.html)
- [landing/docs/config.html](landing/docs/config.html)
- [landing/docs/index.html](landing/docs/index.html)
- [landing/docs/operations.html](landing/docs/operations.html)
- [landing/docs/recipes/semantic-search-rag.html](landing/docs/recipes/semantic-search-rag.html)
- [landing/docs/storage.html](landing/docs/storage.html)
- [landing/docs/vectors.html](landing/docs/vectors.html)

</details>



XERJ is designed as an AI-native search engine, integrating dense-vector retrieval and neural processing directly into the core engine rather than as an optional plugin. It provides high-performance kNN search via HNSW, a flexible embedding subsystem supporting local and remote models, and specialized APIs for agentic memory and knowledge graphs.

## Core AI Architecture

The AI capabilities are distributed across three primary crates: `xerj-vector` for indexing, `xerj-ai` for embedding generation, and `xerj-engine` for hybrid retrieval and memory management.

### System-to-Code Mapping: AI Search Path
The following diagram illustrates how high-level AI features map to specific code entities during a search request.

```mermaid
graph TD
    subgraph "Query Entry (xerj-query)"
        A["QueryNode::Knn"] --> B["QueryNode::SemanticSearch"]
        B --> C["QueryNode::Hybrid"]
    end

    subgraph "Embedding Logic (xerj-ai)"
        D["Embedder Trait"]
        D1["Neural (BERT/Candle)"]
        D2["Lexical (Feature Hash)"]
        D3["Proxy (OpenAI API)"]
        D4["Onnx (Experimental)"]
        D --- D1
        D --- D2
        D --- D3
        D --- D4
    end

    subgraph "Vector Retrieval (xerj-vector)"
        E["HnswIndex"]
        F["SlabGraphStorage"]
        G["DistanceMetric"]
    end

    B -- "calls" --> D
    A -- "executes via" --> E
    E -- "reads from" --> F
    E -- "calculates" --> G
```
Sources: [engine/crates/xerj-ai/src/embedder.rs:1-25](), [engine/crates/xerj-vector/src/hnsw.rs:1-22](), [engine/crates/xerj-ai/src/lib.rs:1-19]()

## HNSW Vector Index
The `xerj-vector` crate implements a persisted **Hierarchical Navigable Small World (HNSW)** graph for approximate nearest neighbor (ANN) search.

*   **Configuration:** Uses `M=16` bidirectional connections and `ef_construction=200` by default [engine/crates/xerj-vector/src/hnsw.rs:124-127]().
*   **Memory Layout:** Employs a `SlabGraphStorage` rework (2026-07-12) that uses contiguous `Vec<f32>` slabs to avoid pointer chasing and lock contention during beam search [engine/crates/xerj-vector/src/hnsw.rs:15-22]().
*   **Quantization:** Supports **SQ8** (Scalar Quantization) for reduced memory footprint on large indices.
*   **Performance:** Measured recall@10 of 1.00 on standard benchmarks, outperforming ES 8.13.4 (0.937) in identical protocols.

For details on the graph structure, distance metrics, and on-disk format, see **[HNSW Vector Index](#4.1)**.

Sources: [engine/crates/xerj-vector/src/hnsw.rs:1-171](), [landing/docs/vectors.html:7]()

## Embedding Backends
The `Embedder` enum in `xerj-ai` provides a unified interface for four distinct backends, ensuring the engine's ingest and query paths remain backend-agnostic [engine/crates/xerj-ai/src/embedder.rs:3-5]().

| Backend | Implementation | Use Case |
| :--- | :--- | :--- |
| **Lexical** | Feature-hashing (384-d) | Zero-dependency, deterministic offline default [engine/crates/xerj-ai/src/embedder.rs:7-10](). |
| **Neural** | In-process BERT (Candle) | High-quality semantic search without external APIs [engine/crates/xerj-ai/src/neural.rs:1-18](). |
| **Proxy** | OpenAI-compatible HTTP | Integration with external providers (OpenAI, Anthropic, etc) [engine/crates/xerj-ai/src/embedder.rs:11-12](). |
| **ONNX** | Experimental Runtime | High-throughput local inference for MiniLM models [docs/EXPERIMENTAL_ONNX.md:1-18](). |

The `semantic_text` field type automatically triggers embedding on ingest and uses the configured backend for queries [landing/docs/recipes/semantic-search-rag.html:7](). The `embedding_execution_identity` ensures that the same embedding backend and model parameters are used for both indexing and querying to maintain vector space consistency [docs/EXPERIMENTAL_ONNX.md:146-154]().

For details on configuration and model lifecycle, see **[Embedding Backends](#4.2)**.

Sources: [engine/crates/xerj-ai/src/embedder.rs:1-25](), [engine/crates/xerj-ai/src/neural.rs:1-64](), [docs/EXPERIMENTAL_ONNX.md:1-20](), [landing/docs/recipes/semantic-search-rag.html:7](), [docs/EXPERIMENTAL_ONNX.md:146-154]()

## Agent Memory and Graph API
XERJ provides specialized endpoints for long-term agent memory and relational knowledge. Unlike transient in-memory stores, these are backed by standard XERJ indices, ensuring durability via the WAL [engine/crates/xerj-ai/src/lib.rs:15-19]().

### Memory/Graph Data Flow
This diagram shows how the Agent APIs interact with the underlying engine storage.

```mermaid
graph LR
    subgraph "API Layer (xerj-api)"
        M["/_memory/{ns}"]
        G["/_graph"]
    end

    subgraph "Logic (xerj-engine)"
        D["Semantic Dedup"]
        R["RRF Fusion"]
        E["Ego Expansion"]
    end

    subgraph "Storage (xerj-storage)"
        I[".xerj-memory-* Indices"]
        W["WAL (Write Ahead Log)"]
    end

    M --> D
    M --> R
    G --> E
    D --> I
    E --> I
    I --> W
```
Sources: [engine/crates/xerj-ai/src/lib.rs:15-19]()

*   **Memory API:** The `/_memory/{namespace}` API supports storing and recalling agent memories. It offers various retrieval methods including BM25, semantic, and vector search, along with semantic deduplication (with a `DEFAULT_DEDUP_THRESHOLD=0.95`) and recency-weighted blending for results.
*   **Graph API:** The `/_graph` API facilitates the "Second Brain" functionality, enabling operations like linking documents, expanding ego neighborhoods, and bi-temporal invalidation. It also includes a `detect` subsystem for identifying wikilinks, hrefs, markdown links, path citations, and sequences within text.

For details on the memory schema and graph traversal, see **[Agent Memory and Graph API](#4.3)**.

Sources: [engine/crates/xerj-ai/src/lib.rs:1-19]()

---

