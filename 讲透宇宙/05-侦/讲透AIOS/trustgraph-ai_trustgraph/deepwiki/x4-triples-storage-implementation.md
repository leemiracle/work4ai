<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · extra page Triples Storage Implementation · fetched 2026-11-16 -->

# Triples Storage Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tech-specs/cassandra-performance-refactor.md](docs/tech-specs/cassandra-performance-refactor.md)
- [docs/tech-specs/entity-centric-graph.md](docs/tech-specs/entity-centric-graph.md)
- [tests/integration/test_cassandra_config_end_to_end.py](tests/integration/test_cassandra_config_end_to_end.py)
- [tests/unit/test_direct/test_entity_centric_delete_pagination.py](tests/unit/test_direct/test_entity_centric_delete_pagination.py)
- [tests/unit/test_direct/test_entity_centric_kg.py](tests/unit/test_direct/test_entity_centric_kg.py)
- [tests/unit/test_query/test_triples_cassandra_query.py](tests/unit/test_query/test_triples_cassandra_query.py)
- [tests/unit/test_storage/test_cassandra_config_integration.py](tests/unit/test_storage/test_cassandra_config_integration.py)
- [tests/unit/test_storage/test_rows_cassandra_delete_pagination.py](tests/unit/test_storage/test_rows_cassandra_delete_pagination.py)
- [tests/unit/test_storage/test_triples_cassandra_storage.py](tests/unit/test_storage/test_triples_cassandra_storage.py)
- [trustgraph-cli/trustgraph/cli/query_graph.py](trustgraph-cli/trustgraph/cli/query_graph.py)
- [trustgraph-flow/trustgraph/direct/cassandra_kg.py](trustgraph-flow/trustgraph/direct/cassandra_kg.py)
- [trustgraph-flow/trustgraph/query/triples/cassandra/service.py](trustgraph-flow/trustgraph/query/triples/cassandra/service.py)
- [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py](trustgraph-flow/trustgraph/storage/triples/cassandra/write.py)

</details>



## Purpose and Scope

This page details the core implementation of the triples storage layer in TrustGraph. It focuses on the `TriplesStoreService` base class, the `store_triples` method, the entity-centric Cassandra knowledge graph (KG) model, and the use of idempotent MERGE-like semantics to ensure stable writes. This leaf page explains the abstract interface, the Cassandra-specific backend known as `EntityCentricKnowledgeGraph`, data modelling choices, and multi-tenancy mechanisms using workspaces and collections.

Sources:
[trustgraph-base/trustgraph/base/triples_store_service.py:22-63](),
[trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:168-191]()

---

## Architecture Overview

The triples storage implementation acts as the persistent backend for RDF-style triples (subject-predicate-object, optionally with graph context). It integrates with upstream extraction components and stores triples in a graph database backend. The architecture supports multiple backend implementations via subclassing the `TriplesStoreService`.

### Diagram: Natural Language Ingestion to Code Entity Space

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL["NaturalLanguageFact"]
    end

    subgraph "ExtractionServices"
        KEA["kg-extract-agent"]
        KED["kg-extract-definitions"]
        KER["kg-extract-relationships"]
        TLT["tg-load-turtle"]
    end

    subgraph "MessageBusSpace"
        MB["PulsarTopic: triples-input"]
    end

    subgraph "CodeEntitySpace"
        TSS["TriplesStoreService (trustgraph.base.triples_store_service)"]
        Proc["Processor (trustgraph.storage.triples.cassandra.write)"]
        ECKG["EntityCentricKnowledgeGraph (trustgraph.direct.cassandra_kg)"]
    end

    subgraph "DatabaseSpace"
        CS["CassandraDatabase"]
    end

    NL --> KEA
    KEA --> MB
    KED --> MB
    KER --> MB
    TLT --> MB
    MB --> TSS
    TSS -.implements.-> Proc
    Proc --> ECKG
    ECKG --> CS
```

Sources:  
[trustgraph-base/trustgraph/base/triples_store_service.py:22-94](),  
[trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:168-191]()

---

## TriplesStoreService Base Class

`TriplesStoreService` defines the abstract base processor interface for persisting triples into any graph backend.

### Key Details

| Aspect                         | Description                                                          |
|-------------------------------|----------------------------------------------------------------------|
| Base Class                    | Extends `FlowProcessor` to participate in Pulsar message flow        |
| ConsumerSpec                  | Consumes messages of schema `Triples` on input handler `on_message`  |
| Primary Method                | `store_triples(workspace, message)` to persist triples (abstract)    |
| Metrics                       | Tracks write duration, batch sizes, and error counts via Prometheus  |

When a triples message arrives on the input topic, `on_message` extracts the workspace from the flow context (enforcing multi-tenancy) and calls `store_triples()` implemented in the subclass to persist all triples in the batch.

### Diagram: Message Processing Flow

```mermaid
sequenceDiagram
    participant Pulsar as "Pulsar (triples-input topic)"
    participant TSS as "TriplesStoreService.on_message()"
    participant Impl as "Processor.store_triples()"
    participant KG as "EntityCentricKnowledgeGraph.async_insert()"
    participant DB as "Cassandra DB"

    Pulsar->>TSS: "Publish Triples message"
    TSS->>Impl: "store_triples(workspace, message)"
    Impl->>Impl: "_get_connection(workspace)"
    loop "For each triple"
      Impl->>KG: "async_insert(collection, s, p, o, g, otype, dtype, lang)"
      KG->>DB: "Execute async insert statements"
    end
    Impl-->>TSS: "Success"
    TSS-->>Pulsar: "Acknowledge message"
```

Sources:  
[trustgraph-base/trustgraph/base/triples_store_service.py:22-94](),  
[trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:168-191]()

---

## Core Storage Entities and Data Flow

### Term Types and Metadata

TrustGraph represents triple terms as dataclasses (`Term`). Each Term has a type:

| Term Type | Storage Code (`otype`) | Storage Handling                    |
|-----------|-----------------------|-----------------------------------|
| `IRI`     | `"u"`                 | Stored as IRI string               |
| `BLANK`   | `"u"`                 | Treated as URI, stored as string  |
| `LITERAL` | `"l"`                 | Stored with optional `dtype` & `lang` metadata |
| `TRIPLE`  | `"t"`                 | Serialized as JSON string (RDF-star/reification) |

This metadata guides how triples are written and queried, supporting detailed RDF literal annotations and nested triples.

The base service and Cassandra backend provide helper functions:

- `serialize_triple(triple)` recursively serializes nested triples to JSON strings for storage [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:24-54]().
- `get_term_value(term)` extracts the textual value or serialized triple [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:57-70]().
- `get_term_otype(term)` returns type code (`u`, `l`, `t`) [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:73-92]().
- `get_term_dtype(term)` and `get_term_lang(term)` extract literal datatype/language tags [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:95-110]().

Sources:  
[trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:24-110]()

### Entity-Centric Cassandra Model

TrustGraph uses an entity-centric storage model in Cassandra (`EntityCentricKnowledgeGraph`) focusing on indexing by subject, predicate, and object entities. Unlike older multi-table quad models, this model uses 2 main tables plus collection metadata:

- `quads_by_entity` — stores triples keyed by entity components for fast traversal [docs/tech-specs/entity-centric-graph.md:35-53]().
- `quads_by_collection` — stores triples grouped by collection for efficient iteration/deletion [docs/tech-specs/entity-centric-graph.md:65-81]().

### Diagram: Term to Storage Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLTriple["Natural Language Triple (S, P, O)"]
    end

    subgraph "CodeEntitySpace"
        Term["Term (trustgraph.schema)"]
        TermCalc["Functions: get_term_value(), get_term_otype()"]
        ECKG["EntityCentricKnowledgeGraph (trustgraph.direct.cassandra_kg)"]
    end

    subgraph "CassandraTables"
        QBE["quads_by_entity"]
        QBC["quads_by_collection"]
    end

    NLTriple --> Term
    Term --> TermCalc
    TermCalc --> ECKG
    ECKG -- "async_insert()" --> QBE
    ECKG -- "async_insert()" --> QBC
```

Sources:  
[trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:57-92](),  
[trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:182-191](),  
[trustgraph-flow/trustgraph/direct/cassandra_kg.py:25-106](),  
[docs/tech-specs/entity-centric-graph.md:35-81]()

---

## MERGE-based Idempotency

An essential feature of the triples storage implementation is idempotent writes to avoid data duplication during retries or repeated processing.

### Cassandra Specifics

Cassandra tables are designed with composite primary keys. Because Cassandra `INSERT` statements act as "upsert" (MERGE semantics), repeated inserts for the same quad overwrite the exact same row without generating duplicates.

Example schema definition in `EntityCentricKnowledgeGraph`:

```cql
CREATE TABLE quads_by_entity (
    collection text,
    entity text,
    role text,
    p text,
    otype text,
    s text,
    o text,
    d text,
    dtype text,
    lang text,
    PRIMARY KEY ((collection, entity), role, p, otype, s, o, d, dtype, lang)
);
```

Writes with identical primary keys overwrite previous entries, guaranteeing uniqueness and idempotent ingestion pipelines.

```python
await tg.async_insert(
    message.metadata.collection,
    s_val,
    p_val,
    o_val,
    g=g_val,
    otype=otype,
    dtype=dtype,
    lang=lang,
)
```

Sources:  
[trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:182-191](),  
[docs/tech-specs/entity-centric-graph.md:35-53]()

---

## Multi-Tenancy Implementation

TrustGraph supports multi-tenant deployment with strict data isolation by workspace and collection.

| Level              | Mechanism                          | Implementation Detail                           |
|--------------------|----------------------------------|------------------------------------------------|
| **Workspace**       | Separate Cassandra keyspaces      | Each workspace name maps to a Cassandra keyspace for isolation [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:148-166]() |
| **Collection**      | Partition or clustering keys      | Each triple stores its collection for grouping and selective operations [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:182-191]() |

### Diagram: Workspace Isolation Flow

```mermaid
graph LR
    subgraph "WorkspaceAKeyspace"
        Collection1A["Collection: default"]
        Collection2A["Collection: research"]
    end
    subgraph "WorkspaceBKeyspace"
        Collection1B["Collection: default"]
    end

    TSS["TriplesStoreService"] -->|_get_connection(workspace)| ConnA["Session: Workspace A"]
    TSS -->|_get_connection(workspace)| ConnB["Session: Workspace B"]
```

Sources:  
[trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:148-166](),  
[trustgraph-flow/trustgraph/query/triples/cassandra/service.py:183-201]()

---

## Implementation Details: Cassandra Backend (`triples-write-cassandra`)

The `Processor` class in `trustgraph.storage.triples.cassandra.write` implements the `TriplesStoreService` abstract base for Cassandra using the `EntityCentricKnowledgeGraph`.

### Key Components

| Function / Attribute | Description |
|---------------------|-------------|
| `serialize_triple(triple)` | Serializes nested Triples to JSON strings for storage [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:24-54]() |
| `get_term_value(term)`        | Extracts string or serialized value from Term [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:57-70]() |
| `get_term_otype(term)`        | Maps Term types to storage `otype` codes [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:73-92]() |
| `store_triples(workspace, message)` | Async iterates all triples, extracts metadata, calls `async_insert` on backend KG [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:168-191]() |
| `_get_connection(workspace)`  | Async safely creates or returns cached `EntityCentricKnowledgeGraph` instance keyed by workspace [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:148-166]() |

Sources:  
[trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:24-191]()

---

## Collection Lifecycle Management

`TriplesStoreService` implementations inherit from `CollectionConfigHandler` which listens for configuration push messages related to collections.

### Methods

| Method                      | Functionality                                   |
|-----------------------------|------------------------------------------------|
| `create_collection(workspace, collection, metadata)` | Ensures collections are initialized in Cassandra via `async_create_collection()` [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:193-209]() |
| `delete_collection(workspace, collection)`           | Removes all triples belonging to a collection via backend deletion method [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:210-220]() |
| `on_collection_config` (registered handler)           | Responds to config pushes to create/delete collections as needed [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:146-146]() |

Sources:  
[trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:146-220]()

---

## Triple Query Pattern Support

The triple query service supports flexible querying of triples over various combinations of subject (S), predicate (P), object (O), and graph (G).

### Functions in `trustgraph.query.triples.cassandra.service.Processor`:

| Function / Feature          | Description                                              |
|----------------------------|----------------------------------------------------------|
| `serialize_triple(triple)` | Matches query term serialization format with storage [trustgraph-flow/trustgraph/query/triples/cassandra/service.py:27-54]() |
| `deserialize_term(dict)`   | Parses JSON back into `Term` objects for response [trustgraph-flow/trustgraph/query/triples/cassandra/service.py:73-101]() |
| `create_term(value)`       | Heuristically creates terms from strings (distinguishes IRIs vs literals) [trustgraph-flow/trustgraph/query/triples/cassandra/service.py:103-152]() |
| `query_triples(workspace, request)` | Generic entry point invoking backend KG query [trustgraph-flow/trustgraph/query/triples/cassandra/service.py:203-215]() |

Sources:  
[trustgraph-flow/trustgraph/query/triples/cassandra/service.py:27-152]()

---

# References

- `TriplesStoreService` base: [trustgraph-base/trustgraph/base/triples_store_service.py:22-94]()  
- Cassandra triples write implementation: [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:113-211]()  
- Entity centric KG model: [trustgraph-flow/trustgraph/direct/cassandra_kg.py:25-106]()  
- Cassandra triples query service: [trustgraph-flow/trustgraph/query/triples/cassandra/service.py:1-152]()  
- Entity-centric tech spec: [docs/tech-specs/entity-centric-graph.md:1-81]()

---

