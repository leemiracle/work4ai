<!-- source: DeepWiki mcp.deepwiki.com · repo geldata/gel · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/common/traceback.py](edb/common/traceback.py)
- [edb/server/args.py](edb/server/args.py)
- [edb/server/cluster.py](edb/server/cluster.py)
- [edb/server/compiler/compiler.py](edb/server/compiler/compiler.py)
- [edb/server/compiler/dbstate.py](edb/server/compiler/dbstate.py)
- [edb/server/compiler/ddl.py](edb/server/compiler/ddl.py)
- [edb/server/dbview/dbview.pxd](edb/server/dbview/dbview.pxd)
- [edb/server/dbview/dbview.pyx](edb/server/dbview/dbview.pyx)
- [edb/server/instdata.py](edb/server/instdata.py)
- [edb/server/main.py](edb/server/main.py)
- [edb/server/multitenant.py](edb/server/multitenant.py)
- [edb/server/pgcluster.py](edb/server/pgcluster.py)
- [edb/server/pgcon/pgcon.pxd](edb/server/pgcon/pgcon.pxd)
- [edb/server/pgcon/pgcon.pyx](edb/server/pgcon/pgcon.pyx)
- [edb/server/protocol/binary.pxd](edb/server/protocol/binary.pxd)
- [edb/server/protocol/binary.pyx](edb/server/protocol/binary.pyx)
- [edb/server/protocol/execute.pyx](edb/server/protocol/execute.pyx)
- [edb/server/protocol/frontend.pxd](edb/server/protocol/frontend.pxd)
- [edb/server/protocol/frontend.pyx](edb/server/protocol/frontend.pyx)
- [edb/server/protocol/pg_ext.pxd](edb/server/protocol/pg_ext.pxd)
- [edb/server/protocol/pg_ext.pyx](edb/server/protocol/pg_ext.pyx)
- [edb/server/protocol/protocol.pxd](edb/server/protocol/protocol.pxd)
- [edb/server/protocol/protocol.pyx](edb/server/protocol/protocol.pyx)
- [edb/server/server.py](edb/server/server.py)
- [edb/server/tenant.py](edb/server/tenant.py)
- [edb/testbase/server.py](edb/testbase/server.py)
- [edb/tools/test/__init__.py](edb/tools/test/__init__.py)
- [edb/tools/test/decorators.py](edb/tools/test/decorators.py)
- [edb/tools/test/loader.py](edb/tools/test/loader.py)
- [edb/tools/test/mproc_fixes.py](edb/tools/test/mproc_fixes.py)
- [edb/tools/test/results.py](edb/tools/test/results.py)
- [edb/tools/test/runner.py](edb/tools/test/runner.py)
- [tests/test_server_auth.py](tests/test_server_auth.py)
- [tests/test_server_ops.py](tests/test_server_ops.py)
- [tests/test_server_proto.py](tests/test_server_proto.py)

</details>



This document provides a high-level overview of EdgeDB's architecture, detailing how its core components work together to form a complete database system. EdgeDB is built on top of PostgreSQL but provides its own query language (EdgeQL), type system, and client interfaces.

For deployment-specific information, see [Server Operations](#7), and for details about the query processing pipeline, see [Query Processing Pipeline](#2.2).

## High-Level Architecture Overview

EdgeDB combines multiple subsystems to create a complete database platform. At a high level, the architecture can be divided into these major components:

```mermaid
flowchart TD
    Client[Client Applications]
    
    subgraph "EdgeDB Server"
        EdgeDBServer[Server Core]
        CompilerPool[Compiler Pool]
        SchemaSystem[Schema System]
        ProtocolHandlers[Protocol Handlers]
        EdgeQL[EdgeQL Engine]
        GraphQL[GraphQL API]
        SQL[SQL Interface]
    end
    
    subgraph "Storage & Backend"
        PG[PostgreSQL]
    end
    
    Client --> ProtocolHandlers
    ProtocolHandlers --> EdgeDBServer
    EdgeDBServer --> CompilerPool
    EdgeDBServer --> SchemaSystem
    CompilerPool --> EdgeQL
    CompilerPool --> GraphQL
    CompilerPool --> SQL
    EdgeQL --> PG
    GraphQL --> PG
    SQL --> PG
    SchemaSystem --> PG
```

The **Server Core** is the central component that manages clients, connections, and the data pipeline. It initializes the system, orchestrates query execution, and manages PostgreSQL connections.

The **Protocol Handlers** manage client communications, supporting binary, HTTP, and PostgreSQL protocols. They handle authentication, deserialization of requests, and serialization of responses.

The **Compiler Pool** processes queries, transforming EdgeQL, GraphQL, or SQL into the PostgreSQL dialect. It uses a multi-stage compilation process with an intermediate representation.

The **Schema System** manages the database structure, including types, links, properties, and constraints, and converts these high-level constructs into PostgreSQL-compatible schemas.

Sources: [edb/server/server.py:104-175](edb/server/server.py:104-175), [edb/server/compiler/compiler.py:1-180](edb/server/compiler/compiler.py:1-180), [edb/server/main.py:150-257](edb/server/main.py:150-257)

## Server Components in Detail

The server implementation is divided into several key components that work together to handle client requests, compile queries, and interact with the PostgreSQL backend.

```mermaid
classDiagram
    class BaseServer {
        -_compiler_pool
        -_servers
        -_binary_conns
        -_pgext_conns
        -_std_schema
        -_refl_schema
        +init()
        +get_compiler_pool()
        +introspect_user_schema()
    }
    
    class EdgeConnection {
        -_dbview
        -_con_status
        +do_handshake()
        +auth()
        +_execute_script()
    }
    
    class CompilerPool {
        +compile()
        +compile_in_tx()
    }
    
    class PGConnection {
        -connection
        -buffer
        -prep_stmts
        +parse_execute_script()
        +execute()
    }
    
    class DatabaseConnectionView {
        -dbview
        -active_tx
        +execute()
        +compile_edgeql()
    }
    
    class Tenant {
        -_dbindex
        -_pgaddr
        +new_dbview()
        +with_pgcon()
    }
    
    BaseServer --> CompilerPool : manages
    BaseServer --> EdgeConnection : handles
    EdgeConnection --> DatabaseConnectionView : uses
    DatabaseConnectionView --> PGConnection : uses
    BaseServer --> Tenant : contains
    Tenant --> PGConnection : manages
```

### Server Core

The `BaseServer` class ([edb/server/server.py:104-144](edb/server/server.py:104-144)) is the foundation of the EdgeDB server. It manages:
- Server configuration and settings
- Client connections management
- Schema and type system handling
- Compiler pool initialization
- System queries and introspection

The server supports multiple types of client connections:
- Binary protocol connections (EdgeDB native protocol)
- PostgreSQL protocol extension connections
- HTTP protocol connections

Sources: [edb/server/server.py:104-720](edb/server/server.py:104-720), [edb/server/main.py:191-293](edb/server/main.py:191-293)

### Connection Handling

The server manages different types of connections through specialized handlers:

1. **Binary Protocol**: Implemented in `EdgeConnection` ([edb/server/protocol/binary.pyx:125-290](edb/server/protocol/binary.pyx:125-290))
   - Handles native EdgeDB protocol
   - Manages authentication and session state
   - Processes EdgeQL queries

2. **PostgreSQL Protocol Extension**: Implemented in the `pg_ext` module
   - Provides PostgreSQL wire protocol compatibility
   - Enables using PostgreSQL clients with EdgeDB

3. **HTTP Protocol**: Handles HTTP and GraphQL requests
   - Exposes system endpoints
   - Provides GraphQL API access

Each connection type has its own authentication methods and session management.

Sources: [edb/server/protocol/binary.pyx:125-321](edb/server/protocol/binary.pyx:125-321), [edb/server/protocol/protocol.pyx:1-120](edb/server/protocol/protocol.pyx:1-120), [edb/server/protocol/pg_ext.pyx:1-50](edb/server/protocol/pg_ext.pyx:1-50)

### Multi-Tenant Architecture

EdgeDB supports multi-tenant deployments, where a single server instance can host multiple isolated database environments:

```mermaid
flowchart TD
    Server[Server Instance]
    Tenant1[Tenant 1]
    Tenant2[Tenant 2]
    DB1A[Database A]
    DB1B[Database B]
    DB2A[Database A]
    DB2B[Database B]
    
    Server --> Tenant1
    Server --> Tenant2
    Tenant1 --> DB1A
    Tenant1 --> DB1B
    Tenant2 --> DB2A
    Tenant2 --> DB2B
```

The `Tenant` class ([edb/server/tenant.py:96-107](edb/server/tenant.py:96-107)) manages:
- Database index and views
- Connection pools to PostgreSQL
- Authentication and authorization
- Backend high availability and failover

Each tenant has an associated PostgreSQL cluster and can maintain multiple databases, each with its own schema.

Sources: [edb/server/tenant.py:96-180](edb/server/tenant.py:96-180), [edb/server/multitenant.py:1-50](edb/server/multitenant.py:1-50)

## Query Compilation and Execution Pipeline

When a client sends a query to EdgeDB, it goes through a multi-stage pipeline before execution:

```mermaid
flowchart LR
    Query[EdgeQL Query]
    Parse[Parser]
    Compile[Compiler]
    IR[Intermediate Representation]
    PgSQL[PostgreSQL Generator]
    Execute[Executor]
    Result[Query Result]
    
    Query --> Parse
    Parse --> Compile
    Compile --> IR
    IR --> PgSQL
    PgSQL --> Execute
    Execute --> Result
```

### Compiler Infrastructure

The compiler system is responsible for translating EdgeQL queries into executable PostgreSQL SQL:

```mermaid
classDiagram
    class Compiler {
        +state: CompilerState
        +compile()
        +compile_in_tx()
    }
    
    class CompilerState {
        +std_schema
        +refl_schema
        +schema_class_layout
        +backend_runtime_params
    }
    
    class CompileContext {
        +compiler_state
        +state
        +output_format
        +expected_cardinality_one
    }
    
    class QueryUnitGroup {
        +units: list
        +cache_state
    }
    
    Compiler --> CompilerState
    Compiler ..> CompileContext : creates
    CompileContext ..> QueryUnitGroup : produces
```

The compilation process includes:
1. Parsing EdgeQL into an Abstract Syntax Tree (AST)
2. Compiling the AST into an Intermediate Representation (IR)
3. Generating PostgreSQL SQL from the IR
4. Creating a query unit that can be executed against PostgreSQL

The `Compiler` class ([edb/server/compiler/compiler.py:424-439](edb/server/compiler/compiler.py:424-439)) manages this process, maintaining a state with the standard schema and reflection schema.

Sources: [edb/server/compiler/compiler.py:395-450](edb/server/compiler/compiler.py:395-450), [edb/server/compiler/compiler.py:615-692](edb/server/compiler/compiler.py:615-692)

### Query Execution

After compilation, query execution happens through the database connection system:

```mermaid
sequenceDiagram
    participant Client
    participant EdgeConn as EdgeConnection
    participant DBView as DatabaseConnectionView
    participant PgConn as PGConnection
    participant Postgres
    
    Client->>EdgeConn: submit query
    EdgeConn->>DBView: compile_edgeql(query)
    DBView->>Compiler: compile(query)
    Compiler-->>DBView: compiled query
    DBView->>PgConn: execute(compiled_query)
    PgConn->>Postgres: send SQL
    Postgres-->>PgConn: return results
    PgConn-->>DBView: processed results
    DBView-->>EdgeConn: serialized results
    EdgeConn-->>Client: query response
```

The `DatabaseConnectionView` ([edb/server/dbview/dbview.pyx:1055-1075](edb/server/dbview/dbview.pyx:1055-1075)) acts as an intermediary between client connections and the PostgreSQL backend. It provides:
- Query compilation and caching
- Transaction management
- Statement execution
- Result processing and serialization

Sources: [edb/server/dbview/dbview.pyx:1055-1200](edb/server/dbview/dbview.pyx:1055-1200), [edb/server/protocol/execute.pyx:65-90](edb/server/protocol/execute.pyx:65-90), [edb/server/pgcon/pgcon.pyx:121-144](edb/server/pgcon/pgcon.pyx:121-144)

## PostgreSQL Integration

EdgeDB uses PostgreSQL as its storage engine but adds several layers on top to provide higher-level abstractions:

```mermaid
flowchart TD
    subgraph EdgeDB
        Schema["EdgeDB Schema System"]
        EdgeQL["EdgeQL Engine"]
        Types["EdgeDB Type System"]
    end
    
    subgraph PostgreSQL
        PGSchema["PostgreSQL Schema"]
        PGQueries["SQL Queries"]
        PGTypes["PostgreSQL Types"]
    end
    
    Schema --> PGSchema
    EdgeQL --> PGQueries
    Types --> PGTypes
```

### PostgreSQL Cluster Management

The system uses two approaches for PostgreSQL integration:
1. **Local cluster**: For standalone deployments, EdgeDB can manage its own PostgreSQL instance
2. **Remote cluster**: For cloud or managed deployments, EdgeDB can connect to an existing PostgreSQL instance

The `BaseCluster` class and its implementations handle cluster configuration, startup, and management.

Sources: [edb/server/cluster.py:53-110](edb/server/cluster.py:53-110), [edb/server/pgcluster.py:72-130](edb/server/pgcluster.py:72-130)

### PostgreSQL Connection Management

The `PGConnection` class ([edb/server/pgcon/pgcon.pyx:121-144](edb/server/pgcon/pgcon.pyx:121-144)) manages connections to PostgreSQL, providing:
- Connection pooling and reuse
- Statement preparation and caching
- Transaction management
- Query execution and result processing

The connection system is optimized for EdgeDB's query patterns, using prepared statements and connection reuse to improve performance.

Sources: [edb/server/pgcon/pgcon.pyx:121-216](edb/server/pgcon/pgcon.pyx:121-216), [edb/server/pgcon/pgcon.pyx:343-450](edb/server/pgcon/pgcon.pyx:343-450)

## Server Initialization and Startup

The EdgeDB server initialization and startup process is managed by the `main.py` module, which:
1. Parses command-line arguments
2. Sets up logging
3. Initializes the PostgreSQL cluster
4. Bootstraps the EdgeDB schema if needed
5. Starts the server and begins accepting connections

```mermaid
flowchart TD
    CLI[Parse CLI Arguments]
    Logging[Setup Logging]
    PGCluster[Initialize PG Cluster]
    Bootstrap[Bootstrap Schema]
    Compiler[Create Compiler]
    Server[Start Server]
    
    CLI --> Logging
    Logging --> PGCluster
    PGCluster --> Bootstrap
    Bootstrap --> Compiler
    Compiler --> Server
```

The bootstrap process ensures that:
- The PostgreSQL database is properly initialized
- The standard EdgeDB schema is loaded
- System configurations are applied
- The server is ready to accept client connections

Sources: [edb/server/main.py:458-550](edb/server/main.py:458-550), [edb/server/main.py:634-742](edb/server/main.py:634-742)

## Testing and Development Infrastructure

EdgeDB includes a comprehensive testing infrastructure for ensuring correctness and reliability:

```mermaid
flowchart TD
    Tests[Test Cases]
    Runner[Test Runner]
    Cluster[Test Cluster]
    Server[EdgeDB Server]
    
    Tests --> Runner
    Runner --> Cluster
    Cluster --> Server
```

The testing system supports:
- Unit tests for components
- Integration tests for the full system
- Protocol tests for client interfaces
- Performance and benchmarking tests

The test framework uses a specialized cluster implementation that can be easily created and destroyed for test isolation.

Sources: [edb/testbase/server.py:783-836](edb/testbase/server.py:783-836), [edb/tools/test/runner.py:132-181](edb/tools/test/runner.py:132-181)

## High-Availability and Multi-Instance Support

EdgeDB supports high-availability configurations and multi-instance deployments:

```mermaid
flowchart TD
    Client[Client Applications]
    
    subgraph "EdgeDB Cluster"
        Instance1[Primary Instance]
        Instance2[Replica 1]
        Instance3[Replica 2]
    end
    
    Client --> Instance1
    Client -.-> Instance2
    Client -.-> Instance3
    
    Instance1 --> Instance2
    Instance1 --> Instance3
```

The system includes:
- Replication management
- Failover handling
- Connection pooling
- Load balancing

High-availability features require proper PostgreSQL configuration for replication and failover.

Sources: [edb/server/tenant.py:515-600](edb/server/tenant.py:515-600), [edb/server/pgcluster.py:300-400](edb/server/pgcluster.py:300-400)

## Summary

EdgeDB's architecture is designed around a layered approach that builds on PostgreSQL's strengths while providing higher-level abstractions. The key components are:

1. **Server Core**: Manages client connections, query processing, and system operations
2. **Compiler System**: Transforms EdgeQL queries into executable PostgreSQL statements
3. **Protocol Handlers**: Support multiple client protocols and interfaces
4. **Database View System**: Provides transaction management and data access
5. **PostgreSQL Integration**: Leverages PostgreSQL for data storage and querying

This architecture allows EdgeDB to combine the reliability and performance of PostgreSQL with a more developer-friendly interface and data model.

Sources: [edb/server/server.py:100-170](edb/server/server.py:100-170), [edb/server/compiler/compiler.py:395-450](edb/server/compiler/compiler.py:395-450), [edb/server/dbview/dbview.pyx:140-190](edb/server/dbview/dbview.pyx:140-190)

---

