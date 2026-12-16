<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/graphiti · page 7 Database Integration · fetched 2026-11-13 -->

# Database Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphiti_core/driver/driver.py](graphiti_core/driver/driver.py)
- [graphiti_core/driver/falkordb/operations/graph_ops.py](graphiti_core/driver/falkordb/operations/graph_ops.py)
- [graphiti_core/driver/falkordb/operations/search_ops.py](graphiti_core/driver/falkordb/operations/search_ops.py)
- [graphiti_core/driver/falkordb_driver.py](graphiti_core/driver/falkordb_driver.py)
- [graphiti_core/driver/kuzu/operations/graph_ops.py](graphiti_core/driver/kuzu/operations/graph_ops.py)
- [graphiti_core/driver/neo4j/operations/graph_ops.py](graphiti_core/driver/neo4j/operations/graph_ops.py)
- [graphiti_core/driver/neo4j_driver.py](graphiti_core/driver/neo4j_driver.py)
- [graphiti_core/driver/neptune/operations/graph_ops.py](graphiti_core/driver/neptune/operations/graph_ops.py)
- [graphiti_core/driver/operations/graph_ops.py](graphiti_core/driver/operations/graph_ops.py)
- [graphiti_core/helpers.py](graphiti_core/helpers.py)
- [tests/driver/test_falkordb_driver.py](tests/driver/test_falkordb_driver.py)
- [tests/utils/maintenance/test_remove_communities.py](tests/utils/maintenance/test_remove_communities.py)
- [tests/utils/search/test_search_security.py](tests/utils/search/test_search_security.py)

</details>



This document covers Graphiti's database abstraction layer, which enables support for multiple graph database backends through a unified interface. The system currently supports Neo4j, FalkorDB, Kuzu, and Amazon Neptune, allowing users to choose the database that best fits their deployment requirements.

For details on specific provider implementations and connection handling, see [Graph Database Drivers](#7.1). For index creation and optimization, see [Index and Constraint Management](#7.2). For database-specific query syntax adaptations, see [Provider-Specific Query Generation](#7.3).

## GraphDriver Architecture

Graphiti abstracts database operations through the `GraphDriver` base class defined in [graphiti_core/driver/driver.py:90-211](). This abstraction enables the same application code to work seamlessly across different graph database providers by inheriting from `QueryExecutor` [graphiti_core/driver/driver.py:90-90]().

### Core Driver Interface

The `GraphDriver` abstract base class defines the contract that all database implementations must fulfill:

**Key Abstract Methods:**
- `execute_query(cypher_query_, **kwargs)` - Execute a query and return results [graphiti_core/driver/driver.py:101-103]().
- `session(database)` - Create a database session for executing queries [graphiti_core/driver/driver.py:105-107]().
- `build_indices_and_constraints(delete_existing)` - Initialize database schema [graphiti_core/driver/driver.py:127-129]().
- `close()` - Clean up database connections [graphiti_core/driver/driver.py:109-111]().

**Key Properties:**
- `provider: GraphProvider` - Enum identifying the database type (NEO4J, FALKORDB, KUZU, NEPTUNE) [graphiti_core/driver/driver.py:91-91]().
- `_database: str` - Default database/graph name [graphiti_core/driver/driver.py:95-95]().
- `default_group_id: str` - Provider-specific default group identifier [graphiti_core/driver/driver.py:96-96]().
- `fulltext_syntax: str` - Provider-specific fulltext query prefix (e.g., `@` for FalkorDB) [graphiti_core/driver/driver.py:92-94]().

Sources: [graphiti_core/driver/driver.py:59-143]()

### GraphProvider Enum

The `GraphProvider` enum defines the supported database backends [graphiti_core/driver/driver.py:59-64]():

```python
class GraphProvider(Enum):
    NEO4J = 'neo4j'
    FALKORDB = 'falkordb'
    KUZU = 'kuzu'
    NEPTUNE = 'neptune'
```

Each provider has different characteristics and default configurations:

| Provider | Protocol | Deployment | Fulltext Syntax | Default Group ID |
|----------|----------|------------|-----------------|------------------|
| Neo4j | Bolt | Managed/Self-hosted | ` ` (none) | `''` [graphiti_core/driver/neo4j_driver.py:63-63]() |
| FalkorDB | Redis | Self-hosted | `@` [graphiti_core/driver/falkordb_driver.py:130-130]() | `'_'` [graphiti_core/driver/falkordb_driver.py:129-129]() |
| Kuzu | Embedded | In-process | ` ` (none) | `''` [graphiti_core/helpers.py:75-76]() |
| Neptune | AWS-managed | Cloud | ` ` (none) | `''` [graphiti_core/helpers.py:75-76]() |

Sources: [graphiti_core/driver/driver.py:59-64](), [graphiti_core/driver/falkordb_driver.py:127-130](), [graphiti_core/driver/neo4j_driver.py:61-63](), [graphiti_core/helpers.py:68-77]()

### Operations Interface Pattern

Graphiti organizes database operations into specialized operation classes. This pattern separates query logic from the driver implementation, with each driver instantiating its specific version of these operations.

**GraphDriver Operations Architecture**

```mermaid
graph TB
    subgraph "GraphDriver_Interface"
        GD["GraphDriver"]
        GD -->|"entity_node_ops"| ENO["EntityNodeOperations"]
        GD -->|"episode_node_ops"| EPO["EpisodeNodeOperations"]
        GD -->|"community_node_ops"| CNO["CommunityNodeOperations"]
        GD -->|"search_ops"| SO["SearchOperations"]
    end
    
    subgraph "Neo4j_Implementation"
        N4J["Neo4jDriver"]
        N4J -->|"instantiates"| N_ENO["Neo4jEntityNodeOperations"]
        N4J -->|"instantiates"| N_EPO["Neo4jEpisodeNodeOperations"]
        N4J -->|"instantiates"| N_SO["Neo4jSearchOperations"]
    end
    
    subgraph "FalkorDB_Implementation"
        FDB["FalkorDriver"]
        FDB -->|"instantiates"| F_ENO["FalkorEntityNodeOperations"]
        FDB -->|"instantiates"| F_EPO["FalkorEpisodeNodeOperations"]
        FDB -->|"instantiates"| F_SO["FalkorSearchOperations"]
    end

    N4J -.->|"implements"| GD
    FDB -.->|"implements"| GD
```

Sources: [graphiti_core/driver/driver.py:168-210](), [graphiti_core/driver/neo4j_driver.py:79-90](), [graphiti_core/driver/falkordb_driver.py:165-175]()

## Supported Database Providers

### Neo4jDriver

The `Neo4jDriver` class provides integration with Neo4j through the official `AsyncGraphDatabase` driver using the Bolt protocol [graphiti_core/driver/neo4j_driver.py:73-76]().

**Connection Parameters:**
- `uri: str` - Neo4j connection URI (e.g., `bolt://localhost:7687`).
- `user: str | None` - Authentication username.
- `password: str | None` - Authentication password.
- `database: str` - Target database name (default: `'neo4j'`).

Sources: [graphiti_core/driver/neo4j_driver.py:61-77]()

### FalkorDriver

The `FalkorDriver` class integrates with FalkorDB, a Redis-based graph database. It supports asynchronous query execution via the `falkordb` client [graphiti_core/driver/falkordb_driver.py:27-29]().

**Connection Parameters:**
- `host: str`, `port: int` - Connection details for the Redis/FalkorDB instance [graphiti_core/driver/falkordb_driver.py:163-163]().
- `falkor_db: FalkorDB | None` - Existing `FalkorDB` instance to use instead of creating a new one [graphiti_core/driver/falkordb_driver.py:159-163]().
- `database: str` - The name of the graph to connect to (default: `'default_db'`) [graphiti_core/driver/falkordb_driver.py:141-141]().

Sources: [graphiti_core/driver/falkordb_driver.py:127-164]()

### NeptuneDriver

The `NeptuneDriver` enables integration with AWS Neptune and Amazon OpenSearch Serverless (AOSS) for hybrid search capabilities. It utilizes a `SearchOperations` implementation specialized for Neptune's environment [graphiti_core/driver/neptune/operations/graph_ops.py:39-41]().

Sources: [graphiti_core/driver/neptune/operations/graph_ops.py:39-41]()

## Session and Transaction Management

### GraphDriverSession

The `GraphDriverSession` abstract base class defines session lifecycle management [graphiti_core/driver/driver.py:66-66](). Sessions represent a connection context for executing queries.

**Session Lifecycle and Code Entities**

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Driver as "GraphDriver"
    participant Session as "GraphDriverSession"
    participant Tx as "Transaction"
    
    App->>Driver: "session(database='graphiti')"
    Driver->>Session: "create session"
    
    App->>Driver: "transaction()"
    Driver->>Session: "open session"
    Session->>Tx: "create _SessionTransaction"
    Tx-->>App: "yield tx"
    
    App->>Tx: "run(cypher, params)"
    Tx->>Session: "run()"
    
    App->>App: "exit context"
    Tx->>Session: "close()"
```

Sources: [graphiti_core/driver/driver.py:66-88](), [graphiti_core/driver/driver.py:146-167]()

### Transaction Support

Graphiti provides transaction support through the `transaction()` async context manager [graphiti_core/driver/driver.py:146-147](). Capabilities vary significantly by provider:

1.  **Neo4j**: Provides true ACID transaction support with `begin_transaction()`, `commit()`, and `rollback()` semantics using `_Neo4jTransaction` [graphiti_core/driver/neo4j_driver.py:149-159]().
2.  **FalkorDB/Kuzu**: Use a fallback where queries execute immediately against the session [graphiti_core/driver/driver.py:162-166]().

Sources: [graphiti_core/driver/driver.py:146-167](), [graphiti_core/driver/neo4j_driver.py:149-159]()

## Index and Constraint Management

All drivers implement `build_indices_and_constraints()` to initialize database schema on startup. Drivers like `Neo4jDriver` schedule this task in the event loop during initialization [graphiti_core/driver/neo4j_driver.py:93-98]().

**Key Index Names:**
- `ENTITY_INDEX_NAME`: Default index for entity nodes [graphiti_core/driver/driver.py:53-53]().
- `EPISODE_INDEX_NAME`: Default index for episodic nodes [graphiti_core/driver/driver.py:54-54]().
- `COMMUNITY_INDEX_NAME`: Default index for community nodes [graphiti_core/driver/driver.py:55-55]().
- `ENTITY_EDGE_INDEX_NAME`: Default index for entity edges [graphiti_core/driver/driver.py:56-56]().

Sources: [graphiti_core/driver/driver.py:53-56](), [graphiti_core/driver/neo4j_driver.py:91-101](), [graphiti_core/driver/falkordb_driver.py:127-168]()

## Provider-Specific Query Generation

Graphiti generates Cypher queries tailored to the specific dialect of the target database. This includes handling provider-specific syntax for fulltext search and parameter normalization.

| Feature | Neo4j | FalkorDB |
|----------|----------|------------|
| **Fulltext Syntax** | Standard Cypher | `@` RedisSearch syntax [graphiti_core/driver/falkordb_driver.py:130-130]() |
| **Parameter Handling** | Standard `execute_query` [graphiti_core/driver/neo4j_driver.py:160-174]() | `_strip_nul_bytes` and ISO strings [graphiti_core/driver/falkordb_driver.py:111-122]() |
| **Maintenance** | Parallel execution via `semaphore_gather` [graphiti_core/driver/neo4j/operations/graph_ops.py:67-67]() | Sequential execution [graphiti_core/driver/falkordb/operations/graph_ops.py:68-70]() |

Sources: [graphiti_core/driver/falkordb_driver.py:78-125](), [graphiti_core/driver/neo4j_driver.py:160-174](), [graphiti_core/helpers.py:79-113](), [graphiti_core/driver/falkordb/operations/graph_ops.py:68-70]()

---

