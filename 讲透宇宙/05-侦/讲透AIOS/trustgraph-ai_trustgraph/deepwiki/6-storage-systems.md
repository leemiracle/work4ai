<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 6 Storage Systems · fetched 2026-11-16 -->

# Storage Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tech-specs/cassandra-performance-refactor.md](docs/tech-specs/cassandra-performance-refactor.md)
- [docs/tech-specs/entity-centric-graph.md](docs/tech-specs/entity-centric-graph.md)
- [tests/integration/test_cassandra_config_end_to_end.py](tests/integration/test_cassandra_config_end_to_end.py)
- [tests/unit/test_direct/test_entity_centric_kg.py](tests/unit/test_direct/test_entity_centric_kg.py)
- [tests/unit/test_query/test_triples_cassandra_query.py](tests/unit/test_query/test_triples_cassandra_query.py)
- [tests/unit/test_storage/test_cassandra_config_integration.py](tests/unit/test_storage/test_cassandra_config_integration.py)
- [tests/unit/test_storage/test_triples_cassandra_storage.py](tests/unit/test_storage/test_triples_cassandra_storage.py)
- [trustgraph-cli/trustgraph/cli/query_graph.py](trustgraph-cli/trustgraph/cli/query_graph.py)
- [trustgraph-flow/trustgraph/direct/cassandra_kg.py](trustgraph-flow/trustgraph/direct/cassandra_kg.py)
- [trustgraph-flow/trustgraph/query/triples/cassandra/service.py](trustgraph-flow/trustgraph/query/triples/cassandra/service.py)
- [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py](trustgraph-flow/trustgraph/storage/triples/cassandra/write.py)

</details>



This page provides a high-level overview of TrustGraph's multi-database storage architecture. TrustGraph integrates several heterogeneous storage systems optimized for different data types: vector embeddings, graph triples, objects (raw documents), and structured row data. It isolates data by workspace and collection to support multi-tenancy and scalable data management.

For detailed technical coverage of each storage subsystem, see the linked child pages:
- [Storage Architecture Overview](#6.1) — Explain the separation of vector, graph, document, and row storage, and how they work together
- [Graph Database Integration](#6.2) — Overview of graph database support for storing triples and relationships
- [Vector Database Integration](#6.3) — Overview of vector database support for embedding storage and similarity search across Qdrant, Pinecone, and Milvus
- [Object Storage](#6.4) — Explain the S3-compatible BlobStore (Garage/MinIO/Ceph RGW) for documents, multipart chunked uploads, and streaming reads
- [Collection Management Protocol](#6.5) — Detail create_collection, delete_collection operations, CollectionMetadata, and collection lifecycle across all storage backends
- [Keyword Index & Hybrid Search](#6.6) — Document the keyword index service (kw-index-fts5), KeywordIndexClient, and hybrid keyword+vector retrieval in Document RAG

---

## Storage Architecture Overview

TrustGraph separates data storage into four principal categories, each optimized with appropriate database choices and schema designs:

1. **Vector Databases**  
   These store dense vector embeddings for document chunks, graph entities, and rows to enable semantic similarity search. Supported backends include Qdrant, Pinecone, and Milvus. Each embedding space uses dedicated collections named by workspace, collection, and dimension size, initialized via `resolve_qdrant_config` or equivalent provider configuration helpers [trustgraph-base/trustgraph/base/cassandra_config.py:101-132]().  
   (For details, see [Vector Database Integration](#6.3))

2. **Graph Databases**  
   Knowledge graphs represent semantic triples (quads) of subject-predicate-object-graph. TrustGraph supports multiple graph database backends, including Neo4j, Memgraph, FalkorDB, and a Cassandra-based entity-centric graph store (`EntityCentricKnowledgeGraph` in [trustgraph-flow/trustgraph/direct/cassandra_kg.py:25-53]()). The graph backends implement `TriplesStoreService` extending TrustGraph's abstract storage interface.  
   (For details, see [Graph Database Integration](#6.2))

3. **Object Storage**  
   Raw documents and large blobs are stored through an S3-compatible BlobStore interface compatible with Garage, MinIO, or Ceph RGW. Document metadata and linkage use UUID object IDs tracked in Cassandra tables.  
   (For details, see [Object Storage](#6.4))

4. **Row Storage**  
   Structured tabular data, document metadata, and configuration data are hosted on Cassandra row stores with explicit partitioning by workspace and collection. Configuration options are standardized using `add_cassandra_args` and `resolve_cassandra_config` [trustgraph-base/trustgraph/base/cassandra_config.py:29-132]().  
   (For details, see [Storage Architecture Overview](#6.1))

### Storage Initialization and Configuration Bridge

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConfigReq[""UserConfigurationRequest""]
    end

    subgraph "CodeEntitySpace"
        GetDefaults[""get_cassandra_defaults()""]
        ResolveConfig[""resolve_cassandra_config()""]
        StoreProc[""Processor.__init__()""]
        EntityKG[""EntityCentricKnowledgeGraph""]
    end

    ConfigReq --> GetDefaults
    GetDefaults --> ResolveConfig
    ResolveConfig --> StoreProc
    StoreProc --> EntityKG
```

Sources: [trustgraph-flow/trustgraph/storage/knowledge/store.py:19-64](), [trustgraph-base/trustgraph/base/cassandra_config.py:13-132]()

---

## Graph Database Integration

TrustGraph supports multiple graph database backends by implementing the `TriplesStoreService` interface which exposes methods for storing and querying RDF-style quads (subject, predicate, object, graph).

### TriplesStoreService and Backend Implementations

- **Neo4j/Memgraph/FalkorDB** implement graph storage with Cypher `MERGE` statements for idempotent writes, creating necessary indexes to optimize lookups on nodes by `uri` and literals by `value` [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:42-187]().  
- **Cassandra Entity-Centric Knowledge Graph** replaces a traditional multi-table approach with a 2-table denormalized schema modeling quads by entities (`quads_by_entity`) and collections (`quads_by_collection`), supporting all query patterns efficiently with entity-centric partitions and role clustering [docs/tech-specs/entity-centric-graph.md:35-80]().

### Graph Storage and Query Bridge

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        StoreTriplesReq[""StoreTriplesRequest""]
        QueryTriplesReq[""TriplesQueryRequest""]
    end

    subgraph "CodeEntitySpace"
        WriteProc[""Processor (trustgraph/storage/triples/cassandra/write.py)""]
        QueryProc[""Processor (trustgraph/query/triples/cassandra/service.py)""]
        EntityKG[""EntityCentricKnowledgeGraph (trustgraph/direct/cassandra_kg.py)""]
    end

    StoreTriplesReq --> WriteProc
    QueryTriplesReq --> QueryProc
    WriteProc --> EntityKG
    QueryProc --> EntityKG
```

Sources: [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:113-192](), [trustgraph-flow/trustgraph/query/triples/cassandra/service.py:153-199](), [trustgraph-flow/trustgraph/direct/cassandra_kg.py:25-67]()

---

## Vector Database Integration

Vector embeddings storage underpins similarity search for documents, graph entities, and structured rows across backends like Qdrant, Pinecone, and Milvus.

### Backend Support and Collection Management

- **Qdrant:** Uses lazy collection creation and upserts with dimension verification. Configuration is resolved via `resolve_cassandra_config` and corresponding Qdrant helpers.
- **Pinecone:** Employs lazy index creation only upon the first event where the dimension is determined.
- **Milvus:** Managed through explicit collection creation and deletion handling.

For technical details, see [Vector Database Integration](#6.3).

Sources: [trustgraph-base/trustgraph/base/cassandra_config.py:101-132](), [trustgraph-flow/trustgraph/storage/knowledge/store.py:19-86]()

---

## Object Storage

TrustGraph leverages an S3-compatible BlobStore for raw document and asset storage, alongside Cassandra row stores for system configuration and document metadata.

- **Library Table Store:** Manages documents' lifecycle metadata, linking documents to object storage blobs via UUIDs in `object_id` fields.
- **Configuration Table Store:** Implements a key-value store for workspace-specific configuration with versioning.

For technical details, see [Object Storage](#6.4).

Sources: [trustgraph-base/trustgraph/base/cassandra_config.py:21-26](), [trustgraph-flow/trustgraph/storage/knowledge/store.py:17-18]()

---

## Collection Management Protocol & Keyword Index

TrustGraph manages collection lifecycles across all storage backends via standardized configuration operations, complemented by the `kw-index-fts5` keyword indexing service for hybrid search.

For technical details, see [Collection Management Protocol](#6.5) and [Keyword Index & Hybrid Search](#6.6).

Sources: [trustgraph-flow/trustgraph/storage/knowledge/store.py:19-86]()

---

# Links to Child Pages

- [Storage Architecture Overview](#6.1)
- [Graph Database Integration](#6.2)
- [Vector Database Integration](#6.3)
- [Object Storage](#6.4)
- [Collection Management Protocol](#6.5)
- [Keyword Index & Hybrid Search](#6.6)

---

# Sources

- [trustgraph-flow/trustgraph/storage/knowledge/store.py:1-87]()
- [trustgraph-base/trustgraph/base/cassandra_config.py:1-158]()
- [trustgraph-flow/trustgraph/direct/cassandra_kg.py:25-67]()
- [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:113-192]()
- [trustgraph-flow/trustgraph/query/triples/cassandra/service.py:153-199]()
- [docs/tech-specs/entity-centric-graph.md:35-80]()
- [tests/unit/test_base/test_cassandra_config.py:1-177]()

---

