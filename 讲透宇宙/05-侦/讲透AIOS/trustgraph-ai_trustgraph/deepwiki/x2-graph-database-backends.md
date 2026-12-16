<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · extra page Graph Database Backends · fetched 2026-11-16 -->

# Graph Database Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tech-specs/neo4j-user-collection-isolation.md](docs/tech-specs/neo4j-user-collection-isolation.md)
- [tests/unit/test_direct/test_milvus_collection_naming.py](tests/unit/test_direct/test_milvus_collection_naming.py)
- [tests/unit/test_direct/test_milvus_user_collection_integration.py](tests/unit/test_direct/test_milvus_user_collection_integration.py)
- [tests/unit/test_storage/test_triples_falkordb_storage.py](tests/unit/test_storage/test_triples_falkordb_storage.py)
- [tests/unit/test_storage/test_triples_memgraph_storage.py](tests/unit/test_storage/test_triples_memgraph_storage.py)
- [tests/unit/test_storage/test_triples_neo4j_storage.py](tests/unit/test_storage/test_triples_neo4j_storage.py)
- [trustgraph-flow/trustgraph/query/triples/falkordb/service.py](trustgraph-flow/trustgraph/query/triples/falkordb/service.py)
- [trustgraph-flow/trustgraph/query/triples/memgraph/service.py](trustgraph-flow/trustgraph/query/triples/memgraph/service.py)
- [trustgraph-flow/trustgraph/query/triples/neo4j/service.py](trustgraph-flow/trustgraph/query/triples/neo4j/service.py)
- [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py](trustgraph-flow/trustgraph/storage/triples/falkordb/write.py)
- [trustgraph-flow/trustgraph/storage/triples/memgraph/write.py](trustgraph-flow/trustgraph/storage/triples/memgraph/write.py)
- [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py](trustgraph-flow/trustgraph/storage/triples/neo4j/write.py)

</details>





## Purpose and Scope

This document describes the graph database backend implementations employed by TrustGraph for storing and querying RDF triples. TrustGraph supports multiple pluggable graph backends to provide flexible and scalable storage options suitable for different deployment needs. Supported backends include:

- **Neo4j**: A widely used native graph database with strong transactional capabilities [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:3-13]().
- **Memgraph**: An in-memory, high-performance graph database compatible with Neo4j’s Bolt protocol [trustgraph-flow/trustgraph/storage/triples/memgraph/write.py:3-15]().
- **FalkorDB**: A Redis-based low-latency graph database offering rapid graph operations [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py:3-17]().
- **Cassandra**: A distributed wide-column store used with an entity-centric RDF quad schema optimized for scalable, partitioned storage [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:9-16]().

This page provides a comparative technical overview of their implementations, focusing on indexing strategies, collection/user isolation, data modeling approaches, and key functional behaviors.

Sources: [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:3-13](), [trustgraph-flow/trustgraph/storage/triples/memgraph/write.py:3-15](), [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py:3-17](), [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:9-16]()

---

## Backend Architecture Overview

All graph backends implement core base classes defining storage and query APIs:

- `TriplesStoreService`: Abstract interface for triple writes [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:13]()
- `TriplesQueryService`: Abstract interface for triple pattern queries [trustgraph-flow/trustgraph/query/triples/neo4j/service.py:14]()
- `CollectionConfigHandler`: Manages collection-level configuration and lifecycle events [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:13]()

The backends maintain isolation at the **Workspace** (tenant/user) and **Collection** (data subset) levels.

```mermaid
flowchart TB
    subgraph "CoreBaseClasses"
        B1["TriplesStoreService"]
        B2["TriplesQueryService"]
        B3["CollectionConfigHandler"]
    end
    
    subgraph "Neo4jBackend"
        NWrite["trustgraph.storage.triples.neo4j.write.Processor"]
        NQuery["trustgraph.query.triples.neo4j.service.Processor"]
        NDriver["neo4j.GraphDatabase.driver"]
    end
    
    subgraph "MemgraphBackend"
        MWrite["trustgraph.storage.triples.memgraph.write.Processor"]
        MQuery["trustgraph.query.triples.memgraph.service.Processor"]
        MDriver["neo4j.GraphDatabase.driver"]
    end
    
    subgraph "FalkorDBBackend"
        FWrite["trustgraph.storage.triples.falkordb.write.Processor"]
        FDriver["falkordb.FalkorDB.from_url"]
        FQuery["trustgraph.query.triples.falkordb.service.Processor"]
    end
    
    subgraph "CassandraBackend"
        CWrite["trustgraph.storage.triples.cassandra.write.Processor"]
        CQuery["trustgraph.query.triples.cassandra.service.Processor"]
        CKG["trustgraph.direct.cassandra_kg.EntityCentricKnowledgeGraph"]
    end
    
    B1 --> NWrite
    B1 --> MWrite
    B1 --> FWrite
    B1 --> CWrite
    
    B2 --> NQuery
    B2 --> MQuery
    B2 --> FQuery
    B2 --> CQuery
    
    B3 --> NWrite
    B3 --> MWrite
    B3 --> FWrite
    B3 --> CWrite
    
    NWrite --> NDriver
    MWrite --> MDriver
    FWrite --> FDriver
    CWrite --> CKG
```

*Diagram: Mapping Code Entities for Graph Backends*

Sources: [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:12-42](), [trustgraph-flow/trustgraph/query/triples/neo4j/service.py:10-38](), [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py:12-42](), [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:9-25]()

---

### Common Interface Methods

All backend `Processor` classes share core methods for managing triples and collections:

| Method                          | Description                                   |
|--------------------------------|-----------------------------------------------|
| `store_triples(workspace, message)`     | Store triples with workspace and collection context [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:165]() |
| `query_triples(workspace, query)`       | Query triples using SPO patterns [trustgraph-flow/trustgraph/query/triples/neo4j/service.py:66]() |
| `create_collection(workspace, collection)` | Initialize per-collection metadata or schema [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py:151]() |
| `delete_collection(workspace, collection)` | Delete per-collection data and metadata [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:148]() |

Sources: [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:42-193](), [trustgraph-flow/trustgraph/query/triples/neo4j/service.py:66-93](), [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py:151-191](), [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:148-221]()

---

## Neo4j Backend

Neo4j is a primary native graph store backend using the official `neo4j` Python driver [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:12](). It supports rich indexing and property-based multi-tenancy with workspace and collection properties applied to nodes and edges.

### Indexing Strategy

Neo4j creates several indexes, including compound indexes for efficient workspace and collection scoping and prefix-based filtering. These are constructed idempotently and exceptions during creation are caught and logged without interrupting startup [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:71-140]():

| Index Name                           | Target       | Properties                          | Notes                                      |
|------------------------------------|--------------|-----------------------------------|--------------------------------------------|
| `Node_uri`                         | `Node`       | `uri`                             | Unique node identifier                      |
| `Literal_value`                    | `Literal`    | `value`                           | Literal node value index                    |
| `Rel_uri`                         | `Rel`        | `uri`                             | Relationship URI index                      |
| `node_workspace_collection_uri`   | `Node`       | `workspace`, `collection`, `uri` | Compound index ensuring isolation and fast lookup |
| `literal_workspace_collection_value` | `Literal` | `workspace`, `collection`, `value` | As above, for literals                      |
| `rel_workspace`                   | `Rel`        | `workspace`                       | Partial relationship indexing               |
| `rel_collection`                  | `Rel`        | `collection`                     | Partial relationship indexing               |

### Write Implementation

The `Processor` class is responsible for writing triples as follows:

- **create_node(uri, workspace, collection)**: Cypher `MERGE` creates or matches `:Node` with `uri`, `workspace`, and `collection` properties [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:142-155]().
- **create_literal(value, workspace, collection)**: Similar `MERGE` for `:Literal` nodes with literal `value` [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:157-170]().
- **relate_node(src, uri, dest, workspace, collection)**: Creates relationships of type `Rel` with predicate `uri` linking two nodes, scoped by workspace and collection [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:172-187]().
- **relate_literal(src, uri, dest, workspace, collection)**: Creates relationships linking a node to a literal similarly [not shown fully but analogous].

Writes ensure idempotency through Cypher `MERGE` semantics, preventing duplicate nodes or edges. The processor listens to configuration changes for collections to trigger updates [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:42-70]().

Sources: [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:42-187]()

---

## Memgraph Backend

Memgraph is an in-memory graph database compatible with the Neo4j Bolt protocol, also using the `neo4j` Python driver for communication [trustgraph-flow/trustgraph/storage/triples/memgraph/write.py:12]().

### Indexing Strategy

Indexes on Memgraph are implemented more simply, mostly single-property indexes per label:

| Label       | Property     | Notes                           |
|-------------|--------------|--------------------------------|
| `:Node`     | `uri`        | Node URI                        |
| `:Node`     | `workspace`  | For tenant isolation           |
| `:Node`     | `collection` | For collection isolation       |
| `:Literal`  | `value`      | Literal value                  |
| `:Literal`  | `workspace`  | Tenant scope                   |
| `:Literal`  | `collection` | Collection scope               |

Index creation failures are ignored similarly to Neo4j, to support repeated initializations if the store is not yet fully available [trustgraph-flow/trustgraph/storage/triples/memgraph/write.py:71-153]().

### Write Implementation

The write processor employs the same Cypher `MERGE` semantic for idempotent node and relationship creation:

- `create_node`, `create_literal`, `relate_node`, and `relate_literal` accept workspace and collection parameters for multi-tenant isolation [trustgraph-flow/trustgraph/storage/triples/memgraph/write.py:155-195]().
- Uses `GraphDatabase.driver` to communicate with Memgraph over Bolt.

Isolation is simpler compared to Neo4j, relying on these property filters without compound indexes.

Sources: [trustgraph-flow/trustgraph/storage/triples/memgraph/write.py:43-195]()

---

## FalkorDB Backend

FalkorDB offers a Redis-backed graph solution accessible via the `falkordb` Python client [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py:12]().

### Collection Isolation and Metadata

Distinctively, FalkorDB explicitly manages collection isolation through dedicated `CollectionMetadata` nodes created per workspace+collection [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py:142-163]().

The `store_triples` method enforces that the collection exists before writing, raising errors if not found to prevent silent writes into missing collections [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py:165-175]().

### Write Implementation

- Nodes and literals are created using `MERGE` Cypher-like queries scoped by `uri` or `value` plus workspace and collection properties [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py:62-96]().
- Relationships are created similarly [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py:98-140]().

This approach ensures clear metadata and collection boundaries within FalkorDB's data model.

Sources: [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py:41-191]()

---

## Cassandra Backend

Cassandra is employed with an entity-centric quad store model, suitable for scalable distributed storage.

### Data Model and Indexing

The `EntityCentricKnowledgeGraph` class manages the data schema:

- `quads_by_entity`: Partitioned by `(collection, entity_id)` clustering by predicate and object for efficient entity-focused queries [trustgraph-flow/trustgraph/direct/cassandra_kg.py:25-41]().
- `quads_by_collection`: Partitioned by `collection` for bulk operations like iteration and deletion [trustgraph-flow/trustgraph/direct/cassandra_kg.py:42-55]().

This design supports scalable indexing and high-throughput inserts.

### Collection and Workspace Isolation

- Workspaces map directly to keyspaces in Cassandra, providing hardware-isolated multi-tenancy.
- Collections are logical subdivisions within the keyspace tables to separate datasets.

Sources: [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:9-16](), [trustgraph-flow/trustgraph/direct/cassandra_kg.py:25-55]()

---

## Query Implementation Comparison

All backends implement a `query_triples` method, accepting triple pattern queries `(s, p, o)` with optional nulls to represent wildcards, returning matching triples.

### Cypher-Based Backends (Neo4j / Memgraph / FalkorDB)

- Query logic issues Cypher queries that separately match node-to-literal and node-to-node relationships for comprehensive retrieval [trustgraph-flow/trustgraph/query/triples/neo4j/service.py:66-140](), [trustgraph-flow/trustgraph/query/triples/falkordb/service.py:61-161]().

- Patterns cover the full set: SPO, SP, SO, S, PO, P, O, and full wildcard.

- Queries respect workspace and collection properties to return isolated results (except Neo4j currently has a known isolation gap detailed below).

### Cassandra Querying

- Uses CQL queries over entity-centric tables for triple matching patterns.

Sources: [trustgraph-flow/trustgraph/query/triples/neo4j/service.py:66-140](), [trustgraph-flow/trustgraph/query/triples/falkordb/service.py:61-161]()

---

## User/Collection Isolation Details

### Neo4j Isolation Status and Challenges

Currently, Neo4j backend stores all triples in a single shared graph without enforced user/collection isolation, which presents a multi-tenancy security risk [docs/tech-specs/neo4j-user-collection-isolation.md:9-35]().

- Nodes and relationships have `workspace` and `collection` properties, but these are ignored in query filtering.
- This allows cross-collection queries, exposing data beyond boundaries.

**Proposed and partially implemented solution:**

- Add property-based filtering for `workspace` (user) and `collection` on nodes and relationships.
- Create compound indexes on these properties for query performance.
- Modify all queries and write operations to require and enforce these filters.

Migration would proceed with data updates and schema alterations as outlined in the technical spec document [docs/tech-specs/neo4j-user-collection-isolation.md:36-183]().

---

### Memgraph and FalkorDB Isolation

Memgraph similarly uses workspace and collection properties but with simpler single-property indexes. Isolation enforced via property filtering in queries, matching Neo4j's planned model.

FalkorDB goes further by introducing explicit collection metadata nodes per collection, and enforcing collection existence on writes to provide strict collection isolation.

---

### Cassandra Isolation Model

Cassandra’s approach leverages physical database isolation via separate keyspaces per workspace and per-collection tables or partitions. This provides strong isolation aligned with wide-column store best practices.

---

## Backend Feature Comparison

| Feature             | Neo4j                                         | Memgraph                                       | FalkorDB                                      | Cassandra                                |
|---------------------|----------------------------------------------|------------------------------------------------|-----------------------------------------------|------------------------------------------|
| **Driver**          | Official `neo4j` Python driver                | Official `neo4j` driver (compatible Bolt)      | `falkordb` Redis-based client                  | `cassandra-driver`                       |
| **Isolation Model** | Property-based (workspace, collection) but currently no enforced filters (security gap) | Property-based filtering with single-property indexes | Property-based plus explicit `CollectionMetadata` nodes | Keyspace-based isolation with partitions |
| **Indexing Type**   | Compound indexes on URI + workspace + collection | Single-property indexes per label/property     | Node labels with properties and collection metadata | Primary keys and clustering columns     |
| **Write Idempotency** | Cypher `MERGE` clauses for nodes and relationships | Cypher `MERGE` semantics                        | Cypher `MERGE` via FalkorDB query language    | Async insert/update via prepared queries |
| **Collection Management** | Logical grouping by properties on nodes and relationships | Same model                                     | Explicit collection metadata node with active verification | Separate keyspaces and table structures |
| **Default Host/Port** | `bolt://neo4j:7687`                          | `bolt://memgraph:7687`                         | `falkor://falkordb:6379`                       | Cassandra cluster endpoints              |

Sources: [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:12-147](), [trustgraph-flow/trustgraph/storage/triples/memgraph/write.py:12-160](), [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py:12-145](), [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py:9-16]()

---

# Additional Diagrams

### Diagram: Neo4j Backend Storage Method Flow

```mermaid
flowchart TD
    W["trustgraph.storage.triples.neo4j.write.Processor.store_triples"]
    CN["trustgraph.storage.triples.neo4j.write.Processor.create_node"]
    CL["trustgraph.storage.triples.neo4j.write.Processor.create_literal"]
    RN["trustgraph.storage.triples.neo4j.write.Processor.relate_node"]
    RL["trustgraph.storage.triples.neo4j.write.Processor.relate_literal"]
    Io["neo4j.GraphDatabase.driver"]
    
    W --> CN
    W --> CL
    W --> RN
    W --> RL
    CN --> Io
    CL --> Io
    RN --> Io
    RL --> Io
```

Sources: [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py:42-190]()

---

### Diagram: FalkorDB Collection Validation Flow

```mermaid
flowchart TD
    W["trustgraph.storage.triples.falkordb.write.Processor.store_triples"]
    CV["trustgraph.storage.triples.falkordb.write.Processor.collection_exists"]
    CreateCollection["trustgraph.storage.triples.falkordb.write.Processor.create_collection"]
    CN["trustgraph.storage.triples.falkordb.write.Processor.create_node"]
    CL["trustgraph.storage.triples.falkordb.write.Processor.create_literal"]
    RN["trustgraph.storage.triples.falkordb.write.Processor.relate_node"]
    RL["trustgraph.storage.triples.falkordb.write.Processor.relate_literal"]
    Io["falkordb.FalkorDB"]

    W --> CV
    CV -- "if_False" --> CreateCollection
    CV -- "if_True" --> CN
    CN --> RN
    CL --> RL
    CN --> Io
    CL --> Io
    RN --> Io
    RL --> Io
```

Sources: [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py:142-190]()

---

# References

- [trustgraph-flow/trustgraph/storage/triples/neo4j/write.py]()
- [trustgraph-flow/trustgraph/query/triples/neo4j/service.py]()
- [trustgraph-flow/trustgraph/storage/triples/memgraph/write.py]()
- [trustgraph-flow/trustgraph/query/triples/memgraph/service.py]()
- [trustgraph-flow/trustgraph/storage/triples/falkordb/write.py]()
- [trustgraph-flow/trustgraph/query/triples/falkordb/service.py]()
- [trustgraph-flow/trustgraph/storage/triples/cassandra/write.py]()
- [trustgraph-flow/trustgraph/query/triples/cassandra/service.py]()
- [trustgraph-flow/trustgraph/direct/cassandra_kg.py]()
- [docs/tech-specs/neo4j-user-collection-isolation.md]()

---

