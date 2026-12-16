<!-- source: DeepWiki mcp.deepwiki.com · repo cocoindex-io/cocoindex · page 7 Storage Backends and Export Targets · fetched 2026-11-19 -->

# Storage Backends and Export Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/connectors/lancedb.mdx](docs/src/content/docs/connectors/lancedb.mdx)
- [python/cocoindex/connectors/doris/_target.py](python/cocoindex/connectors/doris/_target.py)
- [python/cocoindex/connectors/lancedb/_target.py](python/cocoindex/connectors/lancedb/_target.py)
- [python/cocoindex/connectors/localfs/_target.py](python/cocoindex/connectors/localfs/_target.py)
- [python/cocoindex/connectors/postgres/_target.py](python/cocoindex/connectors/postgres/_target.py)
- [python/cocoindex/connectors/qdrant/_target.py](python/cocoindex/connectors/qdrant/_target.py)
- [python/cocoindex/connectors/sqlite/_target.py](python/cocoindex/connectors/sqlite/_target.py)
- [python/cocoindex/connectors/surrealdb/_target.py](python/cocoindex/connectors/surrealdb/_target.py)
- [python/tests/connectors/test_doris_target_ddl_swallow.py](python/tests/connectors/test_doris_target_ddl_swallow.py)
- [python/tests/connectors/test_lancedb_target.py](python/tests/connectors/test_lancedb_target.py)
- [python/tests/connectors/test_sqlite_target.py](python/tests/connectors/test_sqlite_target.py)

</details>



This page provides an overview of CocoIndex's storage backend and export target system. In CocoIndex, target connectors persist the final outputs of data transformation pipelines into external systems. These targets are fully declarative: you define the desired state (e.g., "this row or vector point should exist in this table or collection"), and CocoIndex automatically handles incremental synchronization, including upserts, deletions, schema creation, and schema evolution.

For details on the underlying reconciliation logic and state management, see [Incremental Processing and State Management](#8).

## Core Concepts and Reconciliation Architecture

CocoIndex target connectors operate on a two-level hierarchical model:
1. **Container Level**: Manages the lifecycle of the storage container itself, such as creating or dropping a database table, Qdrant collection, or local directory path [python/cocoindex/connectors/postgres/_target.py:4-7](), [python/cocoindex/connectors/lancedb/_target.py:4-7]().
2. **Record Level**: Manages individual records, rows, points, or file entries within that container through declarative upsert and delete operations [python/cocoindex/connectors/sqlite/_target.py:4-7](), [python/cocoindex/connectors/surrealdb/_target.py:4-7]().

The engine utilizes `statediff` and `target` modules to compare the user's `desired_state` against `prev_possible_records` preserved in the state store, emitting diff actions that are executed via a `TargetActionSink`.

**Target State Reconciliation Flow**
```mermaid
graph TD
    DS["DesiredState"]
    TS["TrackingState"]
    RH["TargetHandlerReconcile"]
    Sink["TargetActionSink"]
    Ext["ExternalBackend"]

    DS -->|"Inputs"| RH
    TS -->|"PreviousRecords"| RH
    RH -->|"TargetAction"| Sink
    Sink -->|"ExecuteOps"| Ext
```
Sources: [python/cocoindex/connectorkits/statediff.py:1-18](), [python/cocoindex/connectorkits/statediff.py:149-187]()

## Vector Databases

Vector databases store high-dimensional embedding vectors alongside metadata and are essential for semantic search, Retrieval-Augmented Generation (RAG), and similarity matching. CocoIndex supports several vector storage engines with native support for schema inference, vector indexes (such as HNSW, IVF-PQ, and `vec0`), and incremental synchronization.

For comprehensive details on specific backends, configuration options, and schema declarations, see [Vector Databases](#7.1).

Sources: [python/cocoindex/connectors/postgres/_target.py:1-7](), [python/cocoindex/connectors/lancedb/_target.py:1-7](), [python/cocoindex/connectors/sqlite/_target.py:1-9](), [python/cocoindex/connectors/qdrant/_target.py:1-7]()

## Graph Databases

Graph databases model data as nodes and relationships, enabling complex path traversals, multi-hop queries, and Knowledge Graph (KG) construction. CocoIndex's graph integration abstracts graph storage operations into unified Cypher-compatible layers or native record-level upsert handlers.

For details on Neo4j, FalkorDB, and SurrealDB targets, see [Graph Databases](#7.2).

Sources: [python/cocoindex/connectors/surrealdb/_target.py:1-13]()

## Relational and Other Targets

Relational databases, streaming platforms, and file systems handle structured rows, message distribution, and filesystem exports. These connectors manage structured schemas, bulk stream ingestion, and file tree synchronization.

For details on Apache Doris, BigQuery, Snowflake, Kafka, Iggy, and LocalFS targets, see [Relational and Other Targets](#7.3).

Sources: [python/cocoindex/connectors/doris/_target.py:1-19](), [python/cocoindex/connectors/localfs/_target.py:1-20]()

## System-Code Entity Bridge

The following diagrams bridge natural language concepts to concrete code entities within the CocoIndex codebase, detailing how container and record handlers are organized.

**Relational Target Code Hierarchy**
```mermaid
classDiagram
    class TargetHandler {
        +reconcile()
    }
    class _TableHandler {
        -ManagedConnection conn
        -TableSchema schema
        +reconcile()
    }
    class _RowHandler {
        -ManagedConnection conn
        -TableSchema schema
        +reconcile()
    }
    class TableSchema {
        +dict columns
        +list primary_key
        +from_class(cls)
    }

    TargetHandler <|-- _TableHandler : ContainerLevel
    _TableHandler ..> _RowHandler : CreatesChild
    TargetHandler <|-- _RowHandler : RecordLevel
    _RowHandler --> TableSchema : ValidatesTypes
```
Sources: [python/cocoindex/connectors/postgres/_target.py:1186-1215](), [python/cocoindex/connectors/sqlite/_target.py:1023-1052]()

**Qdrant Vector Target Architecture**
```mermaid
classDiagram
    class CollectionSchema {
        +QdrantVectorDef vectors
        +create(vectors)
    }
    class QdrantVectorDef {
        +VectorSchemaProvider schema
        +distance: Literal
    }
    class _CollectionHandler {
        -QdrantClient client
        +reconcile()
    }
    class _PointHandler {
        -QdrantClient client
        +reconcile()
    }

    _CollectionHandler ..> _PointHandler : ChildTarget
    _CollectionHandler --> CollectionSchema : DefinesSchema
    CollectionSchema --> QdrantVectorDef : ConfiguresVectors
```
Sources: [python/cocoindex/connectors/qdrant/_target.py:137-162](), [python/cocoindex/connectors/qdrant/_target.py:179-208]()

---

