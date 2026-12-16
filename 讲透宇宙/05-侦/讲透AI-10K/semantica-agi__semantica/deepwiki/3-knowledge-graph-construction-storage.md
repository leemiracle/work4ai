<!-- source: DeepWiki mcp.deepwiki.com · repo semantica-agi/semantica · page 3 Knowledge Graph Construction & Storage · fetched 2026-11-19 -->

# Knowledge Graph Construction & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/context/context_graph.py](semantica/context/context_graph.py)
- [semantica/kg/_graph_view.py](semantica/kg/_graph_view.py)
- [semantica/kg/centrality_calculator.py](semantica/kg/centrality_calculator.py)
- [semantica/kg/community_detector.py](semantica/kg/community_detector.py)
- [semantica/kg/node_embeddings.py](semantica/kg/node_embeddings.py)
- [tests/context/test_causal_chain_active_view.py](tests/context/test_causal_chain_active_view.py)
- [tests/context/test_context_graph_causal_chain_scaling.py](tests/context/test_context_graph_causal_chain_scaling.py)
- [tests/context/test_trace_decision_active_view.py](tests/context/test_trace_decision_active_view.py)
- [tests/kg/test_context_graph_edge_type_index.py](tests/kg/test_context_graph_edge_type_index.py)

</details>



The **Knowledge Graph (KG) Construction & Storage** layer is the structural core of Semantica. It transforms raw, extracted entities and relationships into a unified, queryable, and multi-dimensional graph. This layer manages the transition from unstructured data fragments to a formal **Knowledge Graph**, supporting bi-temporal versioning, semantic deduplication, and high-performance storage backends.

---

### System Topology: From Extraction to Graph

The following diagrams illustrate how extracted entities from the semantic extraction modules are processed by `GraphBuilder` [semantica/kg/graph_builder.py:30-89]() and persisted into various storage backends, bridging Natural Language Space to Code Entity Space.

#### Knowledge Graph Assembly Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SourceText"]
    end

    subgraph "Code Entity Space: semantica.kg"
        B["NERExtractor"]
        C["GraphBuilder"]
        D["EntityResolver"]
        E["KnowledgeGraph"]
    end

    subgraph "Storage Space: semantica.graph_store"
        F["GraphStore"]
        G["VectorStore"]
        H["TripletStore"]
    end

    A --> B
    B -- "extract()" --> C
    C <--> D
    C -- "build()" --> E
    E -- "persistence" --> F
    E -- "embeddings" --> G
    E -- "RDF export" --> H
```

This flow shows entities extracted from raw source text by the NER extractor. The `GraphBuilder` consumes these extractions, optionally resolves duplicate entities via the `EntityResolver`, and produces an in-memory `KnowledgeGraph` [semantica/kg/__init__.py:122-145](). This graph can then be persisted to multiple backend stores such as property graph databases, vector similarity stores, or RDF triplestores for semantic querying.

Sources: [semantica/kg/graph_builder.py:30-89](), [semantica/kg/__init__.py:122-145]()

#### Storage Provider Architecture

```mermaid
graph LR
    subgraph "Code Entity Space: semantica.graph_store"
        GS["GraphStore"]
    end

    subgraph "Concrete Implementations"
        NJ["Neo4jStore"]
        FB["FalkorDBStore"]
        AGE["ApacheAgeStore"]
        NP["AmazonNeptuneStore"]
    end

    GS --> NJ
    GS --> FB
    GS --> AGE
    GS --> NP
```

The `GraphStore` facade offers a unified interface to various database backends for labeled property graph storage and querying, abstracting over vendor-specific APIs.

Sources: [semantica/kg/__init__.py:108-133]()

---

## 3.1 Knowledge Graph Module (`semantica.kg`)

The `semantica.kg` module provides core logic for knowledge graph assembly, temporal reasoning, and advanced graph analytics. Key components include `GraphBuilder` for constructing graphs from diverse inputs, `EntityResolver` for deduplication, and graph analytics engines such as `CentralityCalculator` [semantica/kg/centrality_calculator.py:65-86](), `CommunityDetector` [semantica/kg/community_detector.py:71-92](), and `NodeEmbedder` [semantica/kg/node_embeddings.py:63-92]().

For details, see [Knowledge Graph Module (semantica.kg)](#3.1).

Sources: [semantica/kg/__init__.py:72-86](), [semantica/kg/centrality_calculator.py:65-86](), [semantica/kg/community_detector.py:71-92](), [semantica/kg/node_embeddings.py:63-92]()

---

## 3.2 Temporal Knowledge Graphs

Semantica supports bi-temporal graphs that capture factual temporal validity alongside system recording timelines [semantica/kg/__init__.py:43-50](). It incorporates Allen Interval Algebra through `TemporalReasoningEngine` and time-travel capabilities via `TemporalGraphQuery` and `TemporalVersionManager` [docs/reference/reasoning.md:25-39]().

For details, see [Temporal Knowledge Graphs](#3.2).

Sources: [semantica/kg/__init__.py:43-50](), [docs/reference/reasoning.md:25-39]()

---

## 3.3 Graph Store Backends (`semantica.graph_store`)

Persistence for labeled property graphs (LPG) is handled by the `GraphStore` facade and concrete backend drivers for databases such as Neo4j, FalkorDB, Apache AGE, and Amazon Neptune, utilizing parameterized Cypher query generation to ensure security and performance.

For details, see [Graph Store Backends (semantica.graph_store)](#3.3).

Sources: [docs/reference/graph_store.md:7-27]()

---

## 3.4 Vector Store & Embeddings (`semantica.vector_store / semantica.embeddings`)

To facilitate semantic retrieval and GraphRAG operations, Semantica provides node embedding generators (such as `NodeEmbedder` [semantica/kg/node_embeddings.py:63-92]()) and vector store integrations supporting hybrid search, RRF fusion, and metadata filtering.

For details, see [Vector Store & Embeddings (semantica.vector_store / semantica.embeddings)](#3.4).

Sources: [semantica/kg/__init__.py:132-132](), [semantica/kg/node_embeddings.py:63-92]()

---

## 3.5 Triplet Store & SPARQL (`semantica.triplet_store`)

RDF-based graphs are managed via the `TripletStore` module and a SPARQL 1.1 `QueryEngine`. This subsystem supports major RDF backends (Jena, RDF4J, Blazegraph, Oxigraph, Anzo), robust injection defenses, CONSTRUCT templates, and Named Graphs.

For details, see [Triplet Store & SPARQL (semantica.triplet_store)](#3.5).

Sources: [docs/reference/reasoning.md:23-23]()

---

## 3.6 Deduplication & Conflict Resolution

To maintain data integrity across multiple ingestion channels, Semantica features components like `DuplicateDetector`, `SimilarityCalculator`, `EntityMerger`, and `ConflictDetector/Resolver` to reconcile conflicting property values and merge duplicate entities [semantica/kg/__init__.py:35-41]().

For details, see [Deduplication & Conflict Resolution](#3.6).

Sources: [semantica/kg/__init__.py:35-41]()

---

### Comparison of Storage Strategies

| Feature             | Graph Store (LPG)              | Triplet Store (RDF)          | Vector Store                 |
|---------------------|-------------------------------|-----------------------------|-----------------------------|
| **Primary Use**      | Complex Relationships          | Semantic Standards           | Similarity Search            |
| **Query Language**   | Cypher                        | SPARQL                      | Vector Distance / ANN Search |
| **Schema**           | Flexible / Labeled            | Formal Ontologies            | Metadata Filters            |
| **Interoperability** | LPGExporter                   | RDFExporter                 | VectorExporter              |

Sources: [docs/reference/export.md:20-28]()

---

This page serves as the high-level overview of Semantica's graph construction and storage architecture. Detailed technical descriptions, API references, and algorithmic implementations are available on the following linked child pages:

- [Knowledge Graph Module (semantica.kg)](#3.1)
- [Temporal Knowledge Graphs](#3.2)
- [Graph Store Backends (semantica.graph_store)](#3.3)
- [Vector Store & Embeddings (semantica.vector_store / semantica.embeddings)](#3.4)
- [Triplet Store & SPARQL (semantica.triplet_store)](#3.5)
- [Deduplication & Conflict Resolution](#3.6)

---

