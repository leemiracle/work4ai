# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/patches/compute-versions.py](.github/scripts/patches/compute-versions.py)
- [.github/scripts/patches/create-databases.py](.github/scripts/patches/create-databases.py)
- [.github/scripts/patches/test-downgrade.py](.github/scripts/patches/test-downgrade.py)
- [.github/workflows.src/tests-ha.tpl.yml](.github/workflows.src/tests-ha.tpl.yml)
- [.github/workflows.src/tests-managed-pg.tpl.yml](.github/workflows.src/tests-managed-pg.tpl.yml)
- [.github/workflows.src/tests-patches.tpl.yml](.github/workflows.src/tests-patches.tpl.yml)
- [.github/workflows.src/tests-pg-versions.tpl.yml](.github/workflows.src/tests-pg-versions.tpl.yml)
- [.github/workflows.src/tests-reflection.targets.yml](.github/workflows.src/tests-reflection.targets.yml)
- [.github/workflows.src/tests-reflection.tpl.yml](.github/workflows.src/tests-reflection.tpl.yml)
- [.github/workflows.src/tests.inc.yml](.github/workflows.src/tests.inc.yml)
- [.github/workflows.src/tests.tpl.yml](.github/workflows.src/tests.tpl.yml)
- [.github/workflows/tests-ha.yml](.github/workflows/tests-ha.yml)
- [.github/workflows/tests-inplace.yml](.github/workflows/tests-inplace.yml)
- [.github/workflows/tests-managed-pg.yml](.github/workflows/tests-managed-pg.yml)
- [.github/workflows/tests-patches.yml](.github/workflows/tests-patches.yml)
- [.github/workflows/tests-pg-versions.yml](.github/workflows/tests-pg-versions.yml)
- [.github/workflows/tests-pool.yml](.github/workflows/tests-pool.yml)
- [.github/workflows/tests-reflection.yml](.github/workflows/tests-reflection.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [edb/buildmeta.py](edb/buildmeta.py)
- [edb/cli/__init__.py](edb/cli/__init__.py)
- [edb/common/traceback.py](edb/common/traceback.py)
- [edb/edgeql/compiler/config.py](edb/edgeql/compiler/config.py)
- [edb/ir/staeval.py](edb/ir/staeval.py)
- [edb/ir/statypes.py](edb/ir/statypes.py)
- [edb/lib/_testmode.edgeql](edb/lib/_testmode.edgeql)
- [edb/lib/cfg.edgeql](edb/lib/cfg.edgeql)
- [edb/lib/schema.edgeql](edb/lib/schema.edgeql)
- [edb/pgsql/common.py](edb/pgsql/common.py)
- [edb/pgsql/compiler/config.py](edb/pgsql/compiler/config.py)
- [edb/pgsql/metaschema.py](edb/pgsql/metaschema.py)
- [edb/pgsql/types.py](edb/pgsql/types.py)
- [edb/server/args.py](edb/server/args.py)
- [edb/server/bootstrap.py](edb/server/bootstrap.py)
- [edb/server/cluster.py](edb/server/cluster.py)
- [edb/server/config/__init__.py](edb/server/config/__init__.py)
- [edb/server/config/ops.py](edb/server/config/ops.py)
- [edb/server/config/spec.py](edb/server/config/spec.py)
- [edb/server/config/types.py](edb/server/config/types.py)
- [edb/server/defines.py](edb/server/defines.py)
- [edb/server/main.py](edb/server/main.py)
- [edb/server/pgcluster.py](edb/server/pgcluster.py)
- [edb/server/protocol/frontend.pxd](edb/server/protocol/frontend.pxd)
- [edb/server/protocol/frontend.pyx](edb/server/protocol/frontend.pyx)
- [edb/server/protocol/protocol.pxd](edb/server/protocol/protocol.pxd)
- [edb/server/protocol/protocol.pyx](edb/server/protocol/protocol.pyx)
- [edb/server/server.py](edb/server/server.py)
- [edb/testbase/server.py](edb/testbase/server.py)
- [edb/tools/test/__init__.py](edb/tools/test/__init__.py)
- [edb/tools/test/decorators.py](edb/tools/test/decorators.py)
- [edb/tools/test/loader.py](edb/tools/test/loader.py)
- [edb/tools/test/mproc_fixes.py](edb/tools/test/mproc_fixes.py)
- [edb/tools/test/results.py](edb/tools/test/results.py)
- [edb/tools/test/runner.py](edb/tools/test/runner.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/test_edgeql_datatypes.py](tests/test_edgeql_datatypes.py)
- [tests/test_edgeql_introspection.py](tests/test_edgeql_introspection.py)
- [tests/test_server_auth.py](tests/test_server_auth.py)
- [tests/test_server_config.py](tests/test_server_config.py)
- [tests/test_server_ops.py](tests/test_server_ops.py)

</details>



EdgeDB is a next-generation graph-relational database system that provides a high-level data model and query language built on top of PostgreSQL. This wiki documents the architecture and implementation of the EdgeDB (Gel) codebase, providing a guide for developers who want to understand or contribute to the project.

## System Architecture

EdgeDB follows a client-server architecture with a layered approach to query processing. The server integrates with PostgreSQL as its storage backend while providing its own data model, query language (EdgeQL), and type system.

### Core System Components

```mermaid
graph TD
    subgraph "Client Applications"
        Clients["Client Applications"]
    end

    subgraph "EdgeDB Server"
        Server["Server Core"]
        Protocol["Protocol Handler"]
        Compiler["Compiler System"]
        Schema["Schema System"]
        Auth["Authentication"]
    end

    subgraph "Storage Layer"
        PGDB["PostgreSQL Database"]
        MetaDB["Meta Schema"]
    end

    Clients --> Protocol
    Protocol --> Server
    Server --> Compiler
    Server --> Schema
    Server --> Auth
    Compiler --> PGDB
    Schema --> MetaDB
    MetaDB --> PGDB
```

The EdgeDB server has several key components:

1. **Server Core**: Manages the server lifecycle, connection handling, and request processing
2. **Protocol Handler**: Implements various protocols (binary, HTTP, GraphQL, PG extension)
3. **Compiler System**: Translates EdgeQL queries to PostgreSQL queries
4. **Schema System**: Manages the database schema and type system
5. **Authentication**: Handles user authentication and authorization

Sources: [edb/server/server.py:104-167]()), [edb/server/bootstrap.py:97-160](), [edb/server/main.py:191-290]()

### Query Processing Pipeline

```mermaid
flowchart LR
    subgraph "Client Interface"
        EdgeQL["EdgeQL Query"]
        GraphQL["GraphQL Query"]
        SQL["SQL Query"]
    end

    subgraph "Parsing & Compilation"
        Parser["EdgeQL Parser"]
        AST["Abstract Syntax Tree"]
        IRGen["IR Generation"]
        TypeCheck["Type Checking"]
        IR["Intermediate Representation"]
    end

    subgraph "PostgreSQL Generation"
        PgGen["PostgreSQL Generator"]
        PgSQL["PostgreSQL Query"]
    end

    subgraph "Execution"
        PgExec["PostgreSQL Execution"]
        Results["Query Results"]
    end

    EdgeQL --> Parser
    GraphQL --> Parser
    SQL --> Parser
    Parser --> AST
    AST --> IRGen
    IRGen --> TypeCheck
    TypeCheck --> IR
    IR --> PgGen
    PgGen --> PgSQL
    PgSQL --> PgExec
    PgExec --> Results
```

The query processing pipeline transforms EdgeQL, GraphQL, or SQL queries through a series of stages:

1. **Parsing**: Converting the query text into an abstract syntax tree (AST)
2. **IR Generation**: Transforming the AST into an intermediate representation (IR)
3. **Type Checking**: Validating types and inferring cardinality
4. **PostgreSQL Generation**: Converting the IR into PostgreSQL queries
5. **Execution**: Running the query against the PostgreSQL backend

Sources: [edb/server/server.py:500-600]()), [edb/server/compiler.py](), [edb/edgeql/compiler/__init__.py]()

## Core Subsystems

### Server Bootstrap and Initialization

EdgeDB server initialization follows these steps:

1. Parse command-line arguments
2. Initialize the PostgreSQL cluster
3. Bootstrap the database schema
4. Start the server and listen for connections

The server can operate in different modes depending on the deployment context:

- **Development mode**: Optimized for development workflows
- **Production mode**: Optimized for performance and security
- **Test mode**: Used during automated testing

Sources: [edb/server/main.py:191-257]()), [edb/server/bootstrap.py:75-120](), [edb/server/bootstrap.py:355-465]()

### Server Configuration

EdgeDB uses a hierarchical configuration system with different scopes:

```
Instance configuration
├── System-wide defaults
├── Configuration file settings
└── Command-line arguments
    └── Database configuration
        └── Session configuration
```

Configuration settings can be modified at different levels:

- **Instance-level**: Applied to the entire EdgeDB instance
- **Database-level**: Applied to a specific database
- **Session-level**: Applied to a specific user session

Sources: [edb/server/args.py:78-112]()), [edb/lib/cfg.edgeql:20-60](), [tests/test_server_config.py:32-130]()

### Type System and Schema

EdgeDB provides a rich type system that includes:

- **Scalar types**: Basic data types (str, int, float, etc.)
- **Object types**: User-defined entity types with properties and links
- **Abstract types**: Base types that cannot be instantiated
- **Composite types**: Types composed of other types (arrays, tuples)

The schema system manages type definitions, constraints, and relationships between types.

Sources: [edb/pgsql/metaschema.py:70-120]()), [edb/lib/schema.edgeql:70-120]()

### Backend Integration

EdgeDB integrates with PostgreSQL as its storage backend:

```mermaid
graph TD
    subgraph "EdgeDB Schema Objects"
        ObjectType["Object Types"]
        Links["Links"]
        Properties["Properties"]
        Constraints["Constraints"]
    end

    subgraph "PostgreSQL Mapping"
        PgTables["PostgreSQL Tables"]
        PgColumns["PostgreSQL Columns"]
        PgConstraints["PostgreSQL Constraints"]
        PgTypes["PostgreSQL Types"]
        PgFunctions["PostgreSQL Functions"]
    end

    ObjectType --> PgTables
    Links --> PgTables
    Links --> PgColumns
    Properties --> PgColumns
    Constraints --> PgConstraints
    ObjectType --> PgTypes
```

Each EdgeDB schema object maps to one or more PostgreSQL database objects. This mapping is managed by the schema compiler and delta system.

Sources: [edb/pgsql/metaschema.py:137-200]()), [edb/pgsql/types.py:20-100](), [edb/pgsql/common.py:20-50]()

## Build System and Development Tools

EdgeDB uses a sophisticated build system to:

1. Build and manage the PostgreSQL dependency
2. Compile Cython extensions
3. Build Rust components
4. Generate parser grammars
5. Package the server for distribution

The development workflow includes:

- Running tests
- Building documentation
- Generating code coverage reports
- CI/CD pipelines for continuous testing

Sources: [setup.py:90-290]()), [pyproject.toml:1-40](), [.github/workflows/tests.yml:15-70]()

## Components and Interactions

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| Server Core | Main server implementation | [edb/server/server.py](), [edb/server/main.py]() |
| Protocol Handlers | Interface with clients | [edb/server/protocol/]() |
| Schema System | Manage database schema | [edb/schema/]() |
| Compiler | Transform queries | [edb/edgeql/compiler/]() |
| PostgreSQL Integration | Interface with PostgreSQL | [edb/pgsql/]() |
| Build System | Build and package server | [setup.py](), [pyproject.toml]() |
| Test Framework | Test the system | [edb/testbase/](), [tests/]() |

## Conclusion

EdgeDB is a complex system that provides a high-level data model and query language while leveraging PostgreSQL's reliability and performance. The codebase is organized into modular components that handle different aspects of the database system, from parsing queries to executing them on the PostgreSQL backend.

For more detailed information about specific components, refer to the other pages in this wiki:
- For server architecture details, see [Server Architecture](#2.1)
- For query processing pipeline details, see [Query Processing Pipeline](#2.2)
- For schema system details, see [Schema System](#3)

Sources: [edb/buildmeta.py:20-60]()), [edb/server/defines.py:30-60]()

---

# Page: Architecture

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

# Page: Server Architecture

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/buildmeta.py](edb/buildmeta.py)
- [edb/common/traceback.py](edb/common/traceback.py)
- [edb/edgeql/compiler/config.py](edb/edgeql/compiler/config.py)
- [edb/ir/staeval.py](edb/ir/staeval.py)
- [edb/ir/statypes.py](edb/ir/statypes.py)
- [edb/lib/_testmode.edgeql](edb/lib/_testmode.edgeql)
- [edb/lib/cfg.edgeql](edb/lib/cfg.edgeql)
- [edb/lib/schema.edgeql](edb/lib/schema.edgeql)
- [edb/pgsql/common.py](edb/pgsql/common.py)
- [edb/pgsql/compiler/config.py](edb/pgsql/compiler/config.py)
- [edb/pgsql/metaschema.py](edb/pgsql/metaschema.py)
- [edb/pgsql/types.py](edb/pgsql/types.py)
- [edb/server/args.py](edb/server/args.py)
- [edb/server/bootstrap.py](edb/server/bootstrap.py)
- [edb/server/cluster.py](edb/server/cluster.py)
- [edb/server/compiler/ddl.py](edb/server/compiler/ddl.py)
- [edb/server/config/__init__.py](edb/server/config/__init__.py)
- [edb/server/config/ops.py](edb/server/config/ops.py)
- [edb/server/config/spec.py](edb/server/config/spec.py)
- [edb/server/config/types.py](edb/server/config/types.py)
- [edb/server/defines.py](edb/server/defines.py)
- [edb/server/instdata.py](edb/server/instdata.py)
- [edb/server/main.py](edb/server/main.py)
- [edb/server/multitenant.py](edb/server/multitenant.py)
- [edb/server/pgcluster.py](edb/server/pgcluster.py)
- [edb/server/protocol/frontend.pxd](edb/server/protocol/frontend.pxd)
- [edb/server/protocol/frontend.pyx](edb/server/protocol/frontend.pyx)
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
- [tests/test_edgeql_datatypes.py](tests/test_edgeql_datatypes.py)
- [tests/test_edgeql_introspection.py](tests/test_edgeql_introspection.py)
- [tests/test_server_auth.py](tests/test_server_auth.py)
- [tests/test_server_config.py](tests/test_server_config.py)
- [tests/test_server_ops.py](tests/test_server_ops.py)

</details>



This document describes the architecture of the EdgeDB server, focusing on its core components, initialization process, and request handling flow. For information about query processing specifically, see [Query Processing Pipeline](#2.2).

## Overview

EdgeDB is built on top of PostgreSQL and provides its own query language (EdgeQL), type system, and client interfaces. The server architecture is designed to handle multiple protocols, manage connections efficiently, and provide robust multi-tenant support.

```mermaid
graph TD
    subgraph "Client Layer"
        Client["Client Applications"]
        Client --> BinaryProtocol["Binary Protocol"]
        Client --> HTTPProtocol["HTTP Protocol"]
        Client --> PGProtocol["PostgreSQL Protocol"]
    end
    
    subgraph "Server Core"
        BinaryProtocol --> Server["BaseServer"]
        HTTPProtocol --> Server
        PGProtocol --> Server
        
        Server --> CompilerPool["Compiler Pool"]
        Server --> Tenant["Tenant"]
        
        Tenant --> DBIndex["Database Index"]
        Tenant --> AuthSystem["Authentication System"]
        Tenant --> ConfigSystem["Configuration System"]
    end
    
    subgraph "Storage Layer"
        Tenant --> PGCluster["PostgreSQL Cluster"]
        PGCluster --> SystemDB["System Database"]
        PGCluster --> TemplateDB["Template Database"]
        PGCluster --> UserDBs["User Databases"]
    end
```

Sources: [edb/server/server.py:1-116](). [edb/server/tenant.py:96-116](), [edb/server/pgcluster.py:1-74]()

## Core Components

### Server Component

The `BaseServer` class is the foundation of the EdgeDB server, responsible for:
- Managing client connections (binary, HTTP, PostgreSQL)
- Setting up and managing the compiler pool
- Handling TLS certificates and JWT signing keys
- Managing server-wide configuration

```mermaid
classDiagram
    class BaseServer {
        +_binary_conns: OrderedDict
        +_pgext_conns: dict
        +_compiler_pool: AbstractPool
        +_sys_queries: Mapping[str, bytes]
        +_sslctx: SSLContext
        +_jws_key: JWKSet
        +init()
        +start()
        +stop()
        +introspect_schema()
    }
    
    class Server {
        +_tenant: Tenant
        +serve_forever()
        +handle_binary_connection()
        +handle_http_connection()
        +handle_pgext_connection()
    }
    
    BaseServer <|-- Server
```

Sources: [edb/server/server.py:104-136](). [edb/server/server.py:137-178](), [edb/server/server.py:211-269]()

### Tenant Component

The `Tenant` class manages tenant-specific state and serves as the interface between the server and the PostgreSQL backend:
- Connection pool management
- Authentication and authorization
- Configuration management
- Database view management

```mermaid
classDiagram
    class Tenant {
        +_cluster: BaseCluster
        +_dbindex: DatabaseIndex
        +_pg_pool: Pool
        +_instance_name: str
        +_instance_data: Mapping
        +_readiness_state: ReadinessState
        +init_tenant()
        +create_database()
        +drop_database()
        +get_db_connection()
    }
    
    class DBView {
        +_schema: Schema
        +_reflection_cache: Cache
        +_db_config: Config
        +reuse_connection()
        +acquire_connection()
        +execute()
    }
    
    Tenant --> DBView: creates
```

Sources: [edb/server/tenant.py:96-127](). [edb/server/tenant.py:128-154]()

### PostgreSQL Cluster

EdgeDB uses PostgreSQL as its storage engine, managed through custom cluster management classes:
- `BaseCluster`: Abstract base class defining the interface
- `Cluster`: Implementation for local PostgreSQL instances
- `RemoteCluster`: Implementation for remote PostgreSQL instances

```mermaid
classDiagram
    class BaseCluster {
        +_listen_hosts: tuple
        +_listen_port: int
        +_pg_cluster: BaseCluster
        +init()
        +start()
        +stop()
        +get_connect_args()
    }
    
    class Cluster {
        +_data_dir: Path
        +_pg_config_path: Path
        +_pg_bin_dir: Path
        +_pg_ctl_path: Path
        +init_cluster()
        +start_server()
    }
    
    class RemoteCluster {
        +_backend_dsn: str
        +_instance_params: InstanceParams
        +_capabilities: BackendCapabilities
    }
    
    BaseCluster <|-- Cluster
    BaseCluster <|-- RemoteCluster
```

Sources: [edb/server/cluster.py:53-95](). [edb/server/pgcluster.py:90-183]()

## Server Initialization Process

The EdgeDB server initialization begins in `main.py` and follows these steps:

```mermaid
flowchart TD
    Start["Start Server"] --> GetArgs["Parse arguments"]
    GetArgs --> InitCluster["Initialize PostgreSQL cluster"]
    InitCluster --> Bootstrap["Bootstrap database schema"]
    Bootstrap --> InitTenant["Initialize tenant"]
    InitTenant --> InitCompiler["Initialize compiler pool"]
    InitCompiler --> LoadSchema["Load schema information"]
    LoadSchema --> SetupTLS["Setup TLS certificates"]
    SetupTLS --> SetupJWS["Setup JWS keys"]
    SetupJWS --> StartServer["Start server"]
    StartServer --> AcceptConnections["Accept client connections"]
```

Sources: [edb/server/main.py:458-507](). [edb/server/bootstrap.py:613-631](), [edb/server/main.py:191-269](), [edb/server/server.py:482-509]()

### Bootstrap Process

When EdgeDB first starts up, it bootstraps the database schema and creates necessary system objects:

1. Initialize the PostgreSQL cluster
2. Create the EdgeDB superuser and roles
3. Create the template database
4. Create the system database
5. Apply schema bootstrapping in the system database
6. Set up instance data storage

Sources: [edb/server/bootstrap.py:613-631](). [edb/server/bootstrap.py:302-340](), [edb/server/bootstrap.py:468-494]()

## Connection Handling

The server handles three main types of connections:

### Binary Protocol Connections

The native EdgeDB binary protocol is the primary interface for EdgeDB clients:

1. Client connects and authenticates
2. Server creates an `EdgeConnection` object to handle the connection
3. Requests are parsed and processed
4. Results are sent back to the client using the binary protocol

```mermaid
flowchart TD
    Connect["Client connects"] --> Handshake["Protocol handshake"]
    Handshake --> Auth["Authentication"]
    Auth --> ProcessMessages["Process client messages"]
    
    ProcessMessages --> ParseRequest["Parse request"]
    ParseRequest --> CompileQuery["Compile query"]
    CompileQuery --> ExecuteQuery["Execute query"]
    ExecuteQuery --> SerializeResult["Serialize result"]
    SerializeResult --> SendResponse["Send response"]
    SendResponse --> ProcessMessages
```

Sources: [edb/server/server.py:332-358](). [edb/server/protocol/protocol.pyx:55-65]()

### HTTP Protocol Connections

EdgeDB provides HTTP endpoints for GraphQL and RESTful access:

1. HTTP client connects
2. Request is parsed and routed based on endpoint
3. For query endpoints, the request is compiled and executed
4. Results are serialized as JSON and returned

Sources: [edb/server/protocol/protocol.pyx:1-65]()

### PostgreSQL Protocol Connections

For compatibility with PostgreSQL clients, EdgeDB implements the PostgreSQL wire protocol:

1. PostgreSQL client connects
2. Connection is handled by the PostgreSQL extension protocol
3. SQL queries are translated and executed
4. Results are returned in PostgreSQL format

Sources: [edb/server/server.py:402-401]()

## Compiler Infrastructure

The compiler translates EdgeQL queries into SQL queries that can be executed against PostgreSQL:

```mermaid
flowchart TD
    EdgeQLQuery["EdgeQL Query"] --> Parser["Parser"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> IRGenerator["IR Generator"]
    IRGenerator --> IR["Intermediate Representation"]
    IR --> SQLGenerator["SQL Generator"]
    SQLGenerator --> SQLQuery["SQL Query"]
    SQLQuery --> PostgreSQL["PostgreSQL"]
```

The compiler pool manages a collection of compiler workers that handle query compilation in parallel:

1. Server creates a compiler pool during initialization
2. Compilation requests are distributed across workers
3. Compilation results are cached to improve performance
4. SQL is executed against PostgreSQL

Sources: [edb/server/server.py:611-612](). [edb/server/server.py:591-608]()

## Multi-Tenant Architecture

EdgeDB supports running multiple tenants within a single server instance:

```mermaid
graph TD
    subgraph "EdgeDB Server"
        Server["BaseServer"]
        Server --> Tenant1["Tenant A"]
        Server --> Tenant2["Tenant B"]
        Server --> TenantN["Tenant N"]
    end
    
    subgraph "PostgreSQL Backend"
        PG["PostgreSQL Cluster"]
        PG --> SystemDBA["System DB (Tenant A)"]
        PG --> UserDBA["User DBs (Tenant A)"]
        PG --> SystemDBB["System DB (Tenant B)"]
        PG --> UserDBB["User DBs (Tenant B)"]
        PG --> SystemDBN["System DB (Tenant N)"]
        PG --> UserDBN["User DBs (Tenant N)"]
    end
    
    Tenant1 --> SystemDBA
    Tenant1 --> UserDBA
    Tenant2 --> SystemDBB
    Tenant2 --> UserDBB
    TenantN --> SystemDBN
    TenantN --> UserDBN
```

Each tenant has its own:
- Database namespace
- Role namespace
- Connection pool
- Configuration

Sources: [edb/server/tenant.py:96-127](). [edb/server/pgcluster.py:53-88]()

## Configuration System

EdgeDB has a sophisticated configuration system that manages settings at different levels:

- Instance-level configuration (applies to the entire server)
- Database-level configuration (applies to a specific database)
- Session-level configuration (applies to a specific client session)

Settings are defined in the type system and can be modified using the `CONFIGURE` command.

Sources: [edb/server/config/spec.py:1-16](). [edb/server/config/ops.py:1-21](), [edb/server/config/types.py:1-13]()

## Authentication and Security

EdgeDB supports multiple authentication methods:

- SCRAM (password-based authentication)
- JWT (token-based authentication)
- TLS certificates (mTLS authentication)

The server also provides TLS encryption for all connections.

Sources: [edb/server/args.py:124-142](). [edb/server/server.py:273-288]()

## Conclusion

The EdgeDB server architecture provides a robust and scalable platform for graph-relational databases built on PostgreSQL. Its modular design supports multiple protocols, efficient query compilation, and multi-tenant deployment.

Sources: [edb/server/main.py:458-507](). [edb/server/server.py:104-136](), [edb/server/tenant.py:96-127]()

---

# Page: Query Processing Pipeline

# Query Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/edgeql/compiler/__init__.py](edb/edgeql/compiler/__init__.py)
- [edb/edgeql/compiler/conflicts.py](edb/edgeql/compiler/conflicts.py)
- [edb/edgeql/compiler/context.py](edb/edgeql/compiler/context.py)
- [edb/edgeql/compiler/expr.py](edb/edgeql/compiler/expr.py)
- [edb/edgeql/compiler/func.py](edb/edgeql/compiler/func.py)
- [edb/edgeql/compiler/inference/cardinality.py](edb/edgeql/compiler/inference/cardinality.py)
- [edb/edgeql/compiler/polyres.py](edb/edgeql/compiler/polyres.py)
- [edb/edgeql/compiler/schemactx.py](edb/edgeql/compiler/schemactx.py)
- [edb/edgeql/compiler/setgen.py](edb/edgeql/compiler/setgen.py)
- [edb/edgeql/compiler/stmt.py](edb/edgeql/compiler/stmt.py)
- [edb/edgeql/compiler/stmtctx.py](edb/edgeql/compiler/stmtctx.py)
- [edb/edgeql/compiler/viewgen.py](edb/edgeql/compiler/viewgen.py)
- [edb/ir/ast.py](edb/ir/ast.py)
- [edb/ir/typeutils.py](edb/ir/typeutils.py)
- [edb/ir/utils.py](edb/ir/utils.py)
- [edb/pgsql/compiler/__init__.py](edb/pgsql/compiler/__init__.py)
- [edb/pgsql/compiler/clauses.py](edb/pgsql/compiler/clauses.py)
- [edb/pgsql/compiler/context.py](edb/pgsql/compiler/context.py)
- [edb/pgsql/compiler/dml.py](edb/pgsql/compiler/dml.py)
- [edb/pgsql/compiler/expr.py](edb/pgsql/compiler/expr.py)
- [edb/pgsql/compiler/pathctx.py](edb/pgsql/compiler/pathctx.py)
- [edb/pgsql/compiler/relctx.py](edb/pgsql/compiler/relctx.py)
- [edb/pgsql/compiler/relgen.py](edb/pgsql/compiler/relgen.py)
- [edb/pgsql/compiler/stmt.py](edb/pgsql/compiler/stmt.py)
- [edb/server/compiler/compiler.py](edb/server/compiler/compiler.py)
- [edb/server/compiler/dbstate.py](edb/server/compiler/dbstate.py)
- [edb/server/dbview/dbview.pxd](edb/server/dbview/dbview.pxd)
- [edb/server/dbview/dbview.pyx](edb/server/dbview/dbview.pyx)
- [edb/server/pgcon/pgcon.pxd](edb/server/pgcon/pgcon.pxd)
- [edb/server/pgcon/pgcon.pyx](edb/server/pgcon/pgcon.pyx)
- [edb/server/protocol/binary.pxd](edb/server/protocol/binary.pxd)
- [edb/server/protocol/binary.pyx](edb/server/protocol/binary.pyx)
- [edb/server/protocol/execute.pyx](edb/server/protocol/execute.pyx)
- [edb/server/protocol/pg_ext.pxd](edb/server/protocol/pg_ext.pxd)
- [edb/server/protocol/pg_ext.pyx](edb/server/protocol/pg_ext.pyx)
- [tests/schemas/cards_ir_inference.esdl](tests/schemas/cards_ir_inference.esdl)
- [tests/schemas/insert.esdl](tests/schemas/insert.esdl)
- [tests/test_edgeql_delete.py](tests/test_edgeql_delete.py)
- [tests/test_edgeql_expressions.py](tests/test_edgeql_expressions.py)
- [tests/test_edgeql_functions.py](tests/test_edgeql_functions.py)
- [tests/test_edgeql_insert.py](tests/test_edgeql_insert.py)
- [tests/test_edgeql_ir_card_inference.py](tests/test_edgeql_ir_card_inference.py)
- [tests/test_edgeql_scope.py](tests/test_edgeql_scope.py)
- [tests/test_edgeql_select.py](tests/test_edgeql_select.py)
- [tests/test_edgeql_syntax.py](tests/test_edgeql_syntax.py)
- [tests/test_edgeql_update.py](tests/test_edgeql_update.py)
- [tests/test_indexes.py](tests/test_indexes.py)
- [tests/test_server_proto.py](tests/test_server_proto.py)

</details>



This document describes the query processing pipeline in EdgeDB, which is responsible for transforming EdgeQL queries from text input to executable database operations. It outlines how queries flow through the different stages of parsing, compilation, optimization, and execution.

For information about PostgreSQL code generation specifically, see [PostgreSQL Code Generation](#5.3).

## Overview of the Pipeline

EdgeDB's query processing pipeline consists of several distinct phases that transform a raw query into an executed result. Each phase builds upon the output of the previous one, gradually refining the representation of the query.

```mermaid
flowchart TD
    subgraph "Client Interfaces"
        EdgeQL["EdgeQL Query"]
        GraphQL["GraphQL Query"]
        SQL["SQL Query"]
    end
    
    subgraph "Frontend Parsing"
        Parser["Query Parser"]
        AST["Abstract Syntax Tree"]
    end
    
    subgraph "Middle-End Compilation"
        IRGen["IR Generation"]
        TypeCheck["Type Checking"]
        Inference["Cardinality Inference"]
        IR["Intermediate Representation"]
    end
    
    subgraph "Backend Compilation"
        PgGen["PostgreSQL Generator"]
        PathCtx["Path Context"]
        PgSQL["PostgreSQL Query"]
    end
    
    subgraph "Execution"
        PgConn["PostgreSQL Connection"]
        Results["Query Results"]
        Serialization["Result Serialization"]
    end
    
    EdgeQL --> Parser
    GraphQL --> Translator["GraphQL Translator"]
    Translator --> Parser
    SQL --> SQLResolver["SQL Resolver"]
    
    Parser --> AST
    AST --> IRGen
    IRGen --> TypeCheck
    TypeCheck --> Inference
    Inference --> IR
    
    IR --> PgGen
    PgGen --> PathCtx
    PathCtx --> PgSQL
    
    PgSQL --> PgConn
    PgConn --> Results
    Results --> Serialization
    Serialization --> Response["Client Response"]
```

Sources: [edb/server/compiler/compiler.py:615-802](). [edb/edgeql/compiler/stmt.py:86-274](). [edb/pgsql/compiler/relgen.py:159-292]().

## Query Parsing and Frontend Compilation

The first phase of the pipeline involves converting the raw query text into an Abstract Syntax Tree (AST) and then transforming it into EdgeDB's Intermediate Representation (IR).

### Parsing

Parsing converts the raw EdgeQL syntax into an abstract syntax tree (AST) that represents the query structure. The parser handles different input languages, including:

- EdgeQL (the native query language)
- GraphQL (via a translator)
- SQL (via a resolver)

### IR Generation

The AST is then transformed into an Intermediate Representation (IR), which is a more structured form that captures the semantic meaning of the query. This phase includes:

1. Semantic validation
2. Name resolution
3. Type inference
4. Cardinality inference (determining if operations return one value or many)

```mermaid
flowchart TD
    subgraph "Query Compilation Process"
        Query["EdgeQL Query Text"]
        Parser["Parser"]
        AST["Abstract Syntax Tree"]
        IRGen["IR Generator"]
        TypeCheck["Type Checker"]
        CardInfer["Cardinality Inference"]
        IR["Intermediate Representation"]
    end

    Query --> Parser
    Parser --> AST
    AST --> IRGen
    IRGen --> TypeCheck
    TypeCheck --> CardInfer
    CardInfer --> IR

    subgraph "IR Components" 
        Set["irast.Set"]
        Expr["irast.Expr"]
        PathId["irast.PathId"]
        ScopeTree["irast.ScopeTreeNode"]
    end

    IR --> Set
    Set --> Expr
    Set --> PathId
    IR --> ScopeTree
```

Sources: [edb/ir/ast.py:65-100](). [edb/edgeql/compiler/inference/cardinality.py:20-25](). [edb/edgeql/compiler/stmtctx.py:20-38]().

## Key IR Structures

The Intermediate Representation (IR) is built around several key data structures:

### The `Set` Class

The most fundamental component of the IR is the `Set` class, which represents a query expression. Every expression in EdgeQL is encoded as a `Set` instance that contains:

- Expression type (via `typeref`)
- Symbolic identity (`path_id`)
- The specific expression node (`expr`)

```mermaid
classDiagram
    class irast_Set {
        +typeref: TypeRef
        +path_id: PathId
        +expr: Expr
    }
    
    class irast_TypeRef {
        +id: UUID
        +name_hint: str
        +material_type: TypeRef
        +is_scalar: bool
        +collection: str
    }
    
    class irast_PathId {
        +target: UUID
        +namespace: Namespace
    }
    
    class irast_Expr {
        <<Abstract>>
    }
    
    irast_Set --> irast_TypeRef
    irast_Set --> irast_PathId
    irast_Set --> irast_Expr
    
    irast_Expr <|-- irast_SelectStmt
    irast_Expr <|-- irast_FunctionCall
    irast_Expr <|-- irast_EmptySet
    irast_Expr <|-- irast_Pointer
```

Sources: [edb/ir/ast.py:32-63](). [edb/ir/ast.py:120-200](). [edb/edgeql/compiler/setgen.py:87-126]().

### Statement Types

The IR includes different statement types that represent various query operations:

1. `SelectStmt`: Represents SELECT queries
2. `GroupStmt`: Represents GROUP queries
3. `InsertStmt`, `UpdateStmt`, `DeleteStmt`: Represent DML operations

Each statement type has specific fields relevant to its operation.

## The Compilation Process

The compilation process involves several key components that work together to transform a query through different representations:

```mermaid
flowchart TB
    subgraph "Compilation Context"
        CompilerCtx["CompilerContext"]
        ContextLevel["ContextLevel"]
        ScopeTree["ScopeTreeNode"]
        PathScope["Path Scope Map"]
    end

    subgraph "Compilation Steps"
        Parse["Parse Query"]
        CompileAST["Compile AST"]
        GenIR["Generate IR"]
        TypeCheck["Type Check"]
        InferCard["Infer Cardinality"]
        GenPG["Generate PostgreSQL"]
    end

    Parse --> CompileAST
    CompileAST --> GenIR
    GenIR --> TypeCheck
    TypeCheck --> InferCard
    InferCard --> GenPG

    CompilerCtx --> GenIR
    ContextLevel --> GenIR
    ScopeTree --> GenIR
    PathScope --> GenIR
```

Sources: [edb/server/compiler/compiler.py:394-422](). [edb/edgeql/compiler/context.py:1-15](). [edb/edgeql/compiler/stmtctx.py:20-38]().

### The Compilation Context

The compilation process is guided by a context structure (`CompilerContext`/`ContextLevel`) that maintains state throughout compilation, including:

- Schema information
- Scope tree
- Path scopes
- Aliased views
- Compilation parameters

This context allows the compiler to maintain information about names, types, and scopes as it processes different parts of a query.

## Backend Compilation (PostgreSQL Generation)

Once the IR is fully constructed, it is transformed into PostgreSQL queries that can be executed by the underlying database engine.

### Path Context and Relations

A critical part of PostgreSQL generation is managing path contexts and relations. The `pathctx` and `relctx` modules handle how IR paths are mapped to SQL relations:

```mermaid
flowchart TD
    subgraph "IR to PostgreSQL Transformation"
        IR["IR Set"]
        GetRvar["get_set_rvar()"]
        Relation["PostgreSQL Relation"]
        Query["PostgreSQL Query"]
    end
    
    IR --> GetRvar
    GetRvar --> Relation
    Relation --> Query
    
    subgraph "Relation Types"
        RangeVar["PathRangeVar"]
        SelectStmt["SelectStmt"]
        CTE["CommonTableExpr"]
    end
    
    Relation --> RangeVar
    Relation --> SelectStmt
    Relation --> CTE
```

Sources: [edb/pgsql/compiler/relgen.py:159-265](). [edb/pgsql/compiler/pathctx.py:1-6](). [edb/pgsql/compiler/relctx.py:20-70]().

### The `get_set_rvar` Function

The `get_set_rvar` function in `relgen.py` is a central component in the PostgreSQL generation phase. It takes an IR Set and produces a PostgreSQL range variable that represents it. This function:

1. Checks if a relation for the set already exists
2. If not, creates a new subquery context
3. Processes the set based on its type (top-level query, subquery, etc.)
4. Handles special cases like optional sets and empty sets
5. Returns a relation variable that can be used in the final query

Sources: [edb/pgsql/compiler/relgen.py:159-265]().

## Query Execution

The final phase is executing the generated PostgreSQL queries and processing the results:

```mermaid
flowchart TD
    subgraph "Query Execution Flow"
        CompiledQuery["Compiled PostgreSQL Query"]
        PgConnection["PostgreSQL Connection"]
        RawResults["Raw Results"]
        Deserialization["Type Deserialization"]
        ResultSet["EdgeDB Result Set"]
    end
    
    CompiledQuery --> PgConnection
    PgConnection --> RawResults
    RawResults --> Deserialization
    Deserialization --> ResultSet
    
    subgraph "Execution Components"
        DbView["DatabaseConnectionView"]
        PgCon["PgConnection"]
        Protocol["BinaryProtocol Handler"]
    end
    
    DbView --> PgCon
    PgCon --> Protocol
```

Sources: [edb/server/protocol/execute.pyx:1-4](). [edb/server/pgcon/pgcon.pyx:1-17](). [edb/server/dbview/dbview.pyx:66-77]().

### Binary Protocol and Result Serialization

The execution results are serialized according to EdgeDB's binary protocol format and sent back to the client. The serialization process converts PostgreSQL data types to EdgeDB types and formats them according to the requested output format (binary, JSON, etc.).

## Handling Different Query Types

EdgeDB supports different types of queries, each with its own compilation path:

### SELECT Queries

The most common query type is SELECT, which is compiled using the `compile_SelectQuery` function. This function:

1. Processes the result clause, including any views or shapes
2. Processes WHERE, ORDER BY, OFFSET, and LIMIT clauses
3. Constructs an IR SelectStmt
4. Registers path scopes and appropriate context

Source: [edb/edgeql/compiler/stmt.py:99-162]().

### DML Operations (INSERT, UPDATE, DELETE)

DML operations have a special compilation process that:

1. Identifies the target object type
2. Creates a range CTE for UPDATE and DELETE operations
3. Generates appropriate modification CTEs for each concrete type
4. Constructs a unified output that combines the results

Source: [edb/pgsql/compiler/dml.py:83-246]().

## Error Handling and Diagnostics

The pipeline includes robust error handling at each stage:

1. Syntax errors during parsing
2. Type errors during compilation
3. Cardinality and constraint violations
4. Runtime errors during execution

Errors are propagated through the stack with appropriate context information to help users identify and fix issues.

## Conclusion

The query processing pipeline in EdgeDB is a sophisticated multi-stage process that transforms raw EdgeQL queries into executable PostgreSQL operations. By breaking down the compilation into distinct phases, EdgeDB achieves a balance between expressiveness, type safety, and performance.

The IR serves as a critical bridge between the high-level EdgeQL semantics and the low-level PostgreSQL execution, allowing for powerful type checking, optimizations, and translations that wouldn't be possible with a direct compilation approach.

---

# Page: Multi-Tenant Architecture

# Multi-Tenant Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/common/traceback.py](edb/common/traceback.py)
- [edb/server/args.py](edb/server/args.py)
- [edb/server/cluster.py](edb/server/cluster.py)
- [edb/server/compiler/ddl.py](edb/server/compiler/ddl.py)
- [edb/server/instdata.py](edb/server/instdata.py)
- [edb/server/main.py](edb/server/main.py)
- [edb/server/multitenant.py](edb/server/multitenant.py)
- [edb/server/pgcluster.py](edb/server/pgcluster.py)
- [edb/server/protocol/frontend.pxd](edb/server/protocol/frontend.pxd)
- [edb/server/protocol/frontend.pyx](edb/server/protocol/frontend.pyx)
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

</details>



This document describes EdgeDB's multi-tenant architecture, which allows a single EdgeDB server instance to host multiple isolated database environments (tenants). Each tenant operates as its own logical EdgeDB instance with separate databases, roles, and resources, while sharing the underlying server infrastructure. 

For information about general server architecture, see [Server Architecture](#2.1). For details on how query processing works, see [Query Processing Pipeline](#2.2).

## Overview

EdgeDB's multi-tenant architecture enables:

1. **Isolation**: Complete separation of data and schemas between tenants
2. **Resource sharing**: Efficient use of server resources across multiple tenants
3. **Simplified management**: Central administration of multiple EdgeDB instances
4. **Hostname-based routing**: Automatic tenant identification via hostname/SNI

### Architecture Diagram

```mermaid
graph TD
    BaseServer["BaseServer"] --> MultiTenantServer["MultiTenantServer"]
    
    MultiTenantServer --> TenantConfigs["Tenant Configs"]
    MultiTenantServer --> TenantMap["Tenant Map"]
    
    MultiTenantServer --> Tenant1["Tenant 1"]
    MultiTenantServer --> Tenant2["Tenant 2"]
    MultiTenantServer --> TenantN["Tenant N"]
    
    Tenant1 --> Pool1["PG Connection Pool"]
    Tenant2 --> Pool2["PG Connection Pool"]
    TenantN --> PoolN["PG Connection Pool"]
    
    Pool1 --> PG1["PostgreSQL Cluster"]
    Pool2 --> PG2["PostgreSQL Cluster"]
    PoolN --> PGN["PostgreSQL Cluster"]
    
    Client["Client"] --> HTTPProtocol["HTTP Protocol"]
    Client --> BinaryProtocol["Binary Protocol"]
    
    HTTPProtocol --> MultiTenantServer
    BinaryProtocol --> MultiTenantServer
```

Sources:
- [edb/server/multitenant.py:70-139](edb/server/multitenant.py:70-139)
- [edb/server/tenant.py:96-225](edb/server/tenant.py:96-225)
- [edb/server/server.py:104-139](edb/server/server.py:104-139)

## Core Components

### MultiTenantServer

The `MultiTenantServer` class extends `BaseServer` and serves as the central controller for multi-tenant functionality. It:

- Manages tenant lifecycle (creation, initialization, shutdown)
- Routes connections to the correct tenant based on hostname/SNI
- Loads tenant configurations from a configuration file
- Coordinates shared resources like the compiler pool

```python
# Configuration format (simplified)
{
  "instance-name": str,           # Tenant's instance name
  "backend-dsn": str,             # PostgreSQL connection string
  "max-backend-connections": int,  # Maximum PostgreSQL connections
  "tenant-id": str,               # Unique identifier for the tenant
  "backend-adaptive-ha": bool     # Whether to use adaptive HA
}
```

Sources:
- [edb/server/multitenant.py:70-139](edb/server/multitenant.py:70-139)
- [edb/server/multitenant.py:52-66](edb/server/multitenant.py:52-66)

### Tenant

The `Tenant` class represents a single tenant within the multi-tenant server. Each tenant:

- Has its own PostgreSQL connection pool
- Maintains its own database index
- Manages authentication and authorization
- Handles its own query compilation and execution
- Can have tenant-specific configuration

Sources:
- [edb/server/tenant.py:96-225](edb/server/tenant.py:96-225)
- [edb/server/tenant.py:149-262](edb/server/tenant.py:149-262)

## Connection Routing

The multi-tenant architecture leverages TLS Server Name Indication (SNI) to route connections to the appropriate tenant. This allows for hostname-based routing without requiring separate IP addresses or ports.

### Connection Flow Diagram

```mermaid
sequenceDiagram
    participant Client
    participant Protocol as "Protocol Handler"
    participant SNICallback as "SNI Callback"
    participant TenantMap as "Tenant Map"
    participant Tenant
    participant PGPool as "PG Connection Pool"
    
    Client->>Protocol: Connect with TLS/SNI
    Protocol->>SNICallback: Extract hostname from SNI
    SNICallback->>TenantMap: Look up tenant by hostname
    TenantMap-->>SNICallback: Return matching tenant
    SNICallback-->>Protocol: Assign tenant to connection
    
    Client->>Protocol: Send request
    Protocol->>Tenant: Forward request to tenant
    Tenant->>PGPool: Acquire database connection
    PGPool-->>Tenant: Return connection
    Tenant->>Protocol: Process request & return result
    Protocol->>Client: Send response
```

The routing process involves:

1. Extracting the hostname from the SNI during TLS handshake
2. Looking up the corresponding tenant in the tenant map
3. Associating the connection with the identified tenant
4. Routing all subsequent requests on that connection to the same tenant

Sources:
- [edb/server/server.py:893-895](edb/server/server.py:893-895)
- [edb/server/protocol/protocol.pyx:163-189](edb/server/protocol/protocol.pyx:163-189)

## Resource Management

One of the key benefits of the multi-tenant architecture is efficient resource management. The server carefully allocates and manages resources across tenants.

### Resource Allocation Diagram

```mermaid
graph TD
    MultiTenantServer["MultiTenantServer"] --> CompilerPool["Shared Compiler Pool"]
    
    MultiTenantServer --> Tenant1["Tenant 1"]
    MultiTenantServer --> Tenant2["Tenant 2"]
    
    Tenant1 --> T1ConnPool["Connection Pool"]
    Tenant2 --> T2ConnPool["Connection Pool"]
    
    T1ConnPool --> T1BackendHA["Adaptive HA Support"]
    T2ConnPool --> T2BackendHA["Adaptive HA Support"]
    
    T1ConnPool --> T1PG["PostgreSQL Cluster"]
    T2ConnPool --> T2PG["PostgreSQL Cluster"]
    
    T1ConnPool -. "max_connections" .-> Tenant1Config["max_backend_connections"]
    T2ConnPool -. "max_connections" .-> Tenant2Config["max_backend_connections"]
```

Key resource management features:

1. **Connection Pooling**: Each tenant maintains its own connection pool to its PostgreSQL backend, with configurable maximum connection limits.

2. **Compiler Pool**: The EdgeQL compiler can be shared across tenants to reduce memory usage, or dedicated per tenant for better isolation.

3. **Backend High Availability**: Each tenant can have adaptive high availability support that handles PostgreSQL failover transparently.

4. **Resource Limits**: Tenants can have independent limits on various resources:
   - Maximum PostgreSQL backend connections
   - HTTP client connection limits
   - Memory usage for query cache

Sources:
- [edb/server/tenant.py:193-207](edb/server/tenant.py:193-207)
- [edb/server/multitenant.py:522-533](edb/server/multitenant.py:522-533)

## Tenant Isolation

EdgeDB implements strong isolation between tenants to ensure security and performance predictability:

### Database Isolation

Each tenant can connect to its own PostgreSQL backend or to a separate database within a shared PostgreSQL cluster. In both cases, the data is completely isolated:

```mermaid
graph TD
    subgraph "EdgeDB Multi-Tenant Server"
        Tenant1["Tenant 1<br>instance_name=tenant1"]
        Tenant2["Tenant 2<br>instance_name=tenant2"]
    end
    
    subgraph "PostgreSQL (Option 1: Separate Clusters)"
        PG1["PostgreSQL Cluster 1"]
        PG2["PostgreSQL Cluster 2"]
    end
    
    subgraph "PostgreSQL (Option 2: Shared Cluster)"
        SharedPG["PostgreSQL Cluster"]
        DB1["Database: tenant1_*"]
        DB2["Database: tenant2_*"]
        SharedPG --> DB1
        SharedPG --> DB2
    end
    
    Tenant1 --> PG1
    Tenant2 --> PG2
    
    Tenant1 -.-> DB1
    Tenant2 -.-> DB2
```

EdgeDB uses naming conventions to prevent tenants from accessing each other's databases. The PostgreSQL database names include the tenant ID as a prefix.

Sources:
- [edb/server/pgcluster.py:116-147](edb/server/pgcluster.py:116-147) 
- [tests/test_server_ops.py:566-598](tests/test_server_ops.py:566-598)

### Authentication Isolation

Each tenant manages its own authentication independently:

- Separate role management
- Independent authentication methods (SCRAM, JWT, Password, Trust, etc.)
- Tenant-specific JWT allowlists and revocation lists

Sources:
- [edb/server/tenant.py:217-224](edb/server/tenant.py:217-224)
- [edb/server/tenant.py:229-262](edb/server/tenant.py:229-262)

## Hostname-Based Routing

In multi-tenant mode, EdgeDB uses TLS Server Name Indication (SNI) to route connections to the appropriate tenant. This allows each tenant to have its own hostname without requiring separate IP addresses or ports.

### SNI Routing Process

```mermaid
flowchart TD
    start["Client Connection"] --> hasTLS{"Is TLS?"}
    
    hasTLS -- Yes --> extractSNI["Extract SNI Hostname"]
    hasTLS -- No --> useFallback["Use Default Tenant"]
    
    extractSNI --> lookupTenant["Lookup Tenant by Hostname"]
    lookupTenant --> foundTenant{"Tenant Found?"}
    
    foundTenant -- Yes --> routeToTenant["Route to Specific Tenant"]
    foundTenant -- No --> useFallback
    
    routeToTenant --> handleRequest["Process Request"]
    useFallback --> handleRequest
```

The server stores a mapping from hostnames to tenants, and the TLS SNI callback function matches the incoming connection to the appropriate tenant.

Sources:
- [edb/server/server.py:893-900](edb/server/server.py:893-900)
- [edb/server/protocol/protocol.pyx:163-189](edb/server/protocol/protocol.pyx:163-189)

## Configuration

### Multi-Tenant Configuration File

Multi-tenant mode is enabled by specifying a configuration file via the `--multitenant-config-file` argument. This file defines all the tenants and their settings:

```toml
# Example multi-tenant config
[tenant.example1]
instance-name = "example1"
backend-dsn = "postgres:///dbname?host=/var/run/postgresql"
max-backend-connections = 100
tenant-id = "example1"

[tenant.example2]
instance-name = "example2"
backend-dsn = "postgres://postgres@postgres-server:5432/postgres"
max-backend-connections = 50
tenant-id = "example2"
backend-adaptive-ha = true
```

Each tenant can have its own:
- Instance name
- PostgreSQL backend connection
- Connection limits
- High availability settings
- Configuration files

Sources:
- [edb/server/multitenant.py:52-66](edb/server/multitenant.py:52-66)
- [edb/server/args.py:472-513](edb/server/args.py:472-513)

### Tenant-Specific Properties

Each tenant maintains its own:

1. **Database index**: Tracking all databases and schemas
2. **Connection pool**: Managing connections to the PostgreSQL backend
3. **Authentication configuration**: JWT keys, allowlists, etc.
4. **Instance settings**: Configuration values specific to this tenant

Sources:
- [edb/server/tenant.py:149-225](edb/server/tenant.py:149-225)

## Command-Line Interface

To start EdgeDB in multi-tenant mode, use the `--multitenant-config-file` argument:

```bash
edgedb-server --multitenant-config-file=/path/to/config.toml
```

Sources:
- [edb/server/main.py:471-474](edb/server/main.py:471-474)
- [edb/server/args.py:472-513](edb/server/args.py:472-513)

## Testing Multi-Tenant Mode

EdgeDB includes test cases specifically for multi-tenant functionality, demonstrating how multiple tenants can operate on a shared PostgreSQL backend:

```python
# Example test demonstrating tenant isolation
async def test_postgres_multitenant(self):
    async def test(pgdata_path, tenant):
        async with tb.start_edgedb_server(
            tenant_id=tenant,
            reset_auth=True,
            backend_dsn=f'postgres:///?user=postgres&host={pgdata_path}',
        ) as sd:
            con = await sd.connect()
            try:
                # Each tenant has its own databases and roles
                await con.execute(f'CREATE DATABASE {tenant}')
                await con.execute(f'CREATE SUPERUSER ROLE {tenant}')
                databases = await con.query('SELECT sys::Branch.name')
                self.assertEqual(set(databases), {'main', tenant})
                roles = await con.query('SELECT sys::Role.name')
                self.assertEqual(set(roles), {'admin', tenant})
            finally:
                await con.aclose()
```

Sources:
- [tests/test_server_ops.py:566-598](tests/test_server_ops.py:566-598)
- [edb/testbase/server.py:5110-5114](edb/testbase/server.py:5110-5114)

## Performance Considerations

The multi-tenant architecture introduces some overhead but provides significant benefits for hosting multiple EdgeDB instances:

1. **Memory Efficiency**: Shared compiler pool and server infrastructure reduce memory footprint compared to running multiple separate instances.

2. **Connection Pooling**: Each tenant maintains optimal connection pools to PostgreSQL backends, avoiding connection establishment overhead.

3. **Resource Allocation**: Backend connections and other resources can be allocated based on tenant priority and requirements.

4. **Tenant Metrics**: EdgeDB collects per-tenant metrics to help identify performance issues and resource usage patterns.

Sources:
- [edb/server/tenant.py:193-207](edb/server/tenant.py:193-207)
- [edb/server/server.py:334-341](edb/server/server.py:334-341)

## Limitations and Considerations

When using multi-tenant mode, be aware of these limitations:

1. **Shared Process**: All tenants run in the same server process, so issues affecting one tenant (like high CPU usage) could impact others.

2. **Configuration Constraints**: Some configuration options that would normally be set via `CONFIGURE INSTANCE` must be set in the config file in multi-tenant mode.

3. **TLS Requirement**: For proper hostname-based routing, clients should use TLS connections with SNI.

4. **PostgreSQL Requirements**: When sharing a PostgreSQL backend across tenants, ensure it has sufficient resources for all tenants.

Sources:
- [edb/server/args.py:472-513](edb/server/args.py:472-513)
- [tests/test_server_auth.py:47-49](tests/test_server_auth.py:47-49)

## Summary

EdgeDB's multi-tenant architecture provides a powerful way to host multiple isolated EdgeDB instances within a single server process. By leveraging TLS SNI for routing and maintaining strict tenant isolation, it offers an efficient and secure way to manage multiple database environments.

Key benefits include resource sharing, centralized management, and complete logical isolation between tenants while maintaining the full functionality of individual EdgeDB instances.

---

# Page: Schema System

# Schema System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/edgeql/ast.py](edb/edgeql/ast.py)
- [edb/edgeql/codegen.py](edb/edgeql/codegen.py)
- [edb/edgeql/declarative.py](edb/edgeql/declarative.py)
- [edb/edgeql/parser/grammar/commondl.py](edb/edgeql/parser/grammar/commondl.py)
- [edb/edgeql/parser/grammar/ddl.py](edb/edgeql/parser/grammar/ddl.py)
- [edb/edgeql/parser/grammar/expressions.py](edb/edgeql/parser/grammar/expressions.py)
- [edb/edgeql/parser/grammar/sdl.py](edb/edgeql/parser/grammar/sdl.py)
- [edb/edgeql/qltypes.py](edb/edgeql/qltypes.py)
- [edb/edgeql/tracer.py](edb/edgeql/tracer.py)
- [edb/pgsql/delta.py](edb/pgsql/delta.py)
- [edb/schema/constraints.py](edb/schema/constraints.py)
- [edb/schema/ddl.py](edb/schema/ddl.py)
- [edb/schema/delta.py](edb/schema/delta.py)
- [edb/schema/expraliases.py](edb/schema/expraliases.py)
- [edb/schema/functions.py](edb/schema/functions.py)
- [edb/schema/indexes.py](edb/schema/indexes.py)
- [edb/schema/inheriting.py](edb/schema/inheriting.py)
- [edb/schema/links.py](edb/schema/links.py)
- [edb/schema/objects.py](edb/schema/objects.py)
- [edb/schema/objtypes.py](edb/schema/objtypes.py)
- [edb/schema/ordering.py](edb/schema/ordering.py)
- [edb/schema/pointers.py](edb/schema/pointers.py)
- [edb/schema/referencing.py](edb/schema/referencing.py)
- [edb/schema/scalars.py](edb/schema/scalars.py)
- [edb/schema/schema.py](edb/schema/schema.py)
- [edb/schema/types.py](edb/schema/types.py)
- [edb/schema/utils.py](edb/schema/utils.py)
- [edb/testbase/lang.py](edb/testbase/lang.py)
- [tests/test_edgeql_data_migration.py](tests/test_edgeql_data_migration.py)
- [tests/test_edgeql_ddl.py](tests/test_edgeql_ddl.py)
- [tests/test_schema.py](tests/test_schema.py)
- [tests/test_schema_syntax.py](tests/test_schema_syntax.py)

</details>



The Schema System in EdgeDB is responsible for defining, managing, and evolving the database schema. It provides a comprehensive object-oriented model representing all schema elements, a delta system for tracking changes, and mechanisms for inheritance and type checking. This page covers the core architecture and components of the schema system.

For information about the Delta and Migration System specifically, see [Delta and Migration System](#3.2).

## Core Architecture

The Schema System's architecture is built around a rich object model with inheritance, field-based properties, and a comprehensive type system. The system is designed to support complex schema relationships while maintaining type safety and consistency.

```mermaid
graph TD
    subgraph "Schema Object Model"
        Object["Object (Base Class)"]
        SubObject["SubclassableObject"]
        InhObject["InheritingObject"]
        
        Object --> SubObject
        SubObject --> InhObject
        
        InhObject --> Type["Type"]
        Type --> ObjectType["ObjectType"]
        Type --> ScalarType["ScalarType"]
        
        InhObject --> Pointer["Pointer"]
        Pointer --> Link["Link"]
        Pointer --> Property["Property"]
        
        InhObject --> Constraint["Constraint"]
        InhObject --> Index["Index"]
        InhObject --> Function["Function"]
    end
    
    subgraph "Field System"
        Field["Field<T>"]
        SchemaField["SchemaField"]
        Field --> SchemaField
    end
    
    subgraph "Schema Management"
        Schema["Schema"]
        Schema --> |"stores"| Object
        Delta["Delta System"]
        Delta --> |"modifies"| Schema
    end
```

Sources:
- [edb/schema/objects.py:111-440](edb/schema/objects.py:111-440)
- [edb/schema/pointers.py:421-600](edb/schema/pointers.py:421-600)
- [edb/schema/types.py:84-320](edb/schema/types.py:84-320)

## Schema Objects

At the core of the Schema System is a hierarchical object model. All schema elements extend from the base `Object` class and gain additional capabilities through inheritance. The system uses a field-based approach to define object properties with rich metadata.

### Object Hierarchy

```mermaid
classDiagram
    Object <|-- QualifiedObject
    Object <|-- GlobalObject
    QualifiedObject <|-- InheritingObject
    InheritingObject <|-- Type
    Type <|-- ObjectType
    Type <|-- ScalarType
    InheritingObject <|-- Pointer
    Pointer <|-- Link
    Pointer <|-- Property
    InheritingObject <|-- Constraint
    InheritingObject <|-- Index
    InheritingObject <|-- Function
    
    class Object {
        +name: str
        +id: UUID
        +get_name()
        +get_id()
    }
    
    class QualifiedObject {
        +module_name: str
    }
    
    class InheritingObject {
        +bases: Set[Object]
        +ancestors: Set[Object]
        +get_bases()
        +get_ancestors()
    }
    
    class Type {
        +is_scalar()
        +is_object()
    }
    
    class ObjectType {
        +links: Set[Link]
        +properties: Set[Property]
        +constraints: Set[Constraint]
        +indexes: Set[Index]
    }
    
    class Pointer {
        +source: Type
        +target: Type
        +cardinality: Cardinality
        +required: bool
    }
```

Sources:
- [edb/schema/objects.py:111-140](edb/schema/objects.py:111-140)
- [edb/schema/types.py:84-320](edb/schema/types.py:84-320)
- [edb/schema/pointers.py:421-600](edb/schema/pointers.py:421-600)

### Fields System

Every schema object property is defined using the Field system, which provides:

- Type checking and validation
- Default values
- Inheritance semantics
- Comparison coefficients for object similarity
- Metadata for reflection

```mermaid
graph TD
    subgraph "Field Definition"
        Field["Field<T>"] --> SchemaField["SchemaField"]
    end
    
    subgraph "Field Attributes"
        SchemaField --> |"has"| Type["type: Type[T]"]
        SchemaField --> |"has"| Inheritable["inheritable: bool"]
        SchemaField --> |"has"| Default["default: Any"]
        SchemaField --> |"has"| CompCoef["compcoef: float"]
        SchemaField --> |"has"| MergeFn["merge_fn: Callable"]
    end
    
    subgraph "Field Usage"
        Object["Object"] --> |"contains"| SchemaField
        SchemaField --> |"stored in"| Schema["Schema"]
    end
```

Sources:
- [edb/schema/objects.py:268-402](edb/schema/objects.py:268-402)

## Type System

EdgeDB's type system is a fundamental component of the Schema System. It supports inheritance, polymorphism, and a variety of type kinds.

### Type Hierarchy

Types in EdgeDB are organized in a hierarchical structure:

| Type Category | Description | Examples |
|---------------|-------------|----------|
| Scalar Types | Primitive data types | `str`, `int64`, `float64`, `decimal`, `uuid`, `json` |
| Object Types | User-defined complex types | Custom entity types with properties and links |
| Collection Types | Container types | `array<T>`, `tuple<T1, T2>` |
| Range Types | Represent ranges | `range<T>` |

```mermaid
graph TD
    subgraph "Type System"
        Type["Type"] --> ScalarType["ScalarType"]
        Type --> ObjectType["ObjectType"]
        Type --> CollectionType["Collection"]
        
        CollectionType --> ArrayType["Array"]
        CollectionType --> TupleType["Tuple"]
        CollectionType --> RangeType["Range"]
        
        ScalarType --> PrimitiveTypes["Primitive Types (str, int64, etc.)"]
        ScalarType --> EnumType["Enum"]
    end
    
    subgraph "Type Features"
        Type --> |"supports"| Inheritance["Inheritance"]
        Type --> |"may have"| ExprAlias["Expression Alias"]
        ObjectType --> |"contains"| Pointers["Pointers (Links/Properties)"]
    end
```

Sources:
- [edb/schema/types.py:84-550](edb/schema/types.py:84-550)
- [edb/schema/scalars.py:1-100](edb/schema/scalars.py:1-100)

## Pointers

Pointers represent connections or attributes in EdgeDB's schema. They come in two primary forms:

1. **Links**: Connect object types to other object types
2. **Properties**: Connect object types to scalar types

```mermaid
graph TD
    subgraph "Pointer System"
        Pointer["Pointer"] --> Link["Link"]
        Pointer --> Property["Property"]
        
        Pointer --> |"has"| Source["source: Type"]
        Pointer --> |"has"| Target["target: Type"]
        Pointer --> |"has"| Cardinality["cardinality: One|Many"]
        Pointer --> |"has"| Required["required: bool"]
        Pointer --> |"may have"| Default["default: Expression"]
        Pointer --> |"may have"| Readonly["readonly: bool"]
    end
    
    subgraph "Link Features"
        Link --> |"may have"| OnTargetDelete["on_target_delete: Action"]
        Link --> |"may have"| LinkProperties["link_properties: Set[Property]"]
    end
```

Sources:
- [edb/schema/pointers.py:421-550](edb/schema/pointers.py:421-550)
- [edb/schema/links.py:53-130](edb/schema/links.py:53-130)
- [edb/schema/pointers.py:137-232](edb/schema/pointers.py:137-232)

### Pointer Attributes

Pointers have several key attributes that define their behavior:

| Attribute | Description | Applicable To |
|-----------|-------------|---------------|
| `required` | Whether the pointer must have a value | Links & Properties |
| `cardinality` | Whether the pointer is single-valued (One) or multi-valued (Many) | Links & Properties |
| `readonly` | Whether the pointer can be modified after creation | Links & Properties |
| `default` | Default value expression | Links & Properties |
| `on_target_delete` | Action to take when target is deleted | Links only |
| `on_source_delete` | Action to take when source is deleted | Links only |

Sources:
- [edb/schema/pointers.py:425-505](edb/schema/pointers.py:425-505)

## Constraints

Constraints define rules and validations that schema objects must adhere to. They can be applied to types, links, and properties.

```mermaid
graph TD
    subgraph "Constraint System"
        Constraint["Constraint"]
        Constraint --> |"has"| Subject["subject: Object"]
        Constraint --> |"has"| Expr["expr: Expression"]
        Constraint --> |"has"| ErrMessage["errmessage: str"]
        Constraint --> |"has"| Params["params: List[Parameter]"]
    end
    
    subgraph "Constraint Types"
        Constraint --> ExclusiveConstraint["exclusive"]
        Constraint --> LengthConstraint["max_len_value, min_len_value"]
        Constraint --> RegexConstraint["regexp"]
        Constraint --> OneOfConstraint["one_of"]
        Constraint --> ExpressionConstraint["expression"]
    end
    
    subgraph "Applications"
        ScalarType["ScalarType"] --> |"can have"| Constraint
        Property["Property"] --> |"can have"| Constraint
        Link["Link"] --> |"can have"| Constraint
        ObjectType["ObjectType"] --> |"can have"| Constraint
    end
```

Sources:
- [edb/schema/constraints.py:119-240](edb/schema/constraints.py:119-240)

## Indexes

Indexes improve query performance and can enforce uniqueness. They are defined with expressions that are evaluated for each object.

```mermaid
graph TD
    subgraph "Index System"
        Index["Index"]
        Index --> |"has"| Subject["subject: ObjectType"]
        Index --> |"has"| Expr["expr: Expression"]
        Index --> |"optional"| Kwargs["kwargs: Dict"]
    end
    
    subgraph "Index Types"
        Index --> BtreeIndex["default (btree)"]
        Index --> FTSIndex["full-text search"]
        Index --> GinIndex["gin"]
        Index --> GistIndex["gist"]
        Index --> BrinIndex["brin"]
    end
```

Sources:
- [edb/schema/indexes.py:89-230](edb/schema/indexes.py:89-230)

## Schema Definition

EdgeDB provides two ways to define schemas:

1. **Schema Definition Language (SDL)**: A declarative approach focused on structure
2. **Data Definition Language (DDL)**: An imperative approach focused on change operations

### SDL Example

SDL provides a way to define schema objects using a declarative syntax:

```edgeql
type User {
    required property name -> str;
    property email -> str {
        constraint exclusive;
    }
    multi link posts -> Post;
}

type Post {
    required property title -> str;
    required property content -> str;
    property created_at -> datetime {
        default := datetime_current();
    }
    link author -> User {
        on target delete delete source;
    }
}
```

The SDL parser converts this declarative syntax into a series of DDL commands that can be applied to the schema.

Sources:
- [edb/edgeql/declarative.py:20-75](edb/edgeql/declarative.py:20-75)
- [edb/edgeql/parser/grammar/sdl.py:1-100](edb/edgeql/parser/grammar/sdl.py:1-100)

### DDL Example

DDL provides a way to perform explicit schema changes:

```edgeql
CREATE TYPE User {
    CREATE REQUIRED PROPERTY name -> str;
    CREATE PROPERTY email -> str {
        CREATE CONSTRAINT exclusive;
    };
    CREATE MULTI LINK posts -> Post;
};

CREATE TYPE Post {
    CREATE REQUIRED PROPERTY title -> str;
    CREATE REQUIRED PROPERTY content -> str;
    CREATE PROPERTY created_at -> datetime {
        SET default := datetime_current();
    };
    CREATE LINK author -> User {
        ON TARGET DELETE DELETE SOURCE;
    };
};
```

Sources:
- [edb/edgeql/parser/grammar/ddl.py:1-100](edb/edgeql/parser/grammar/ddl.py:1-100)

## Schema Inheritance

One of the key features of EdgeDB's schema system is inheritance. Types, pointers, constraints, and other schema elements can inherit from parent objects.

```mermaid
graph TD
    subgraph "Inheritance System"
        InheritingObject["InheritingObject"]
        InheritingObject --> |"has"| Bases["bases: Set[Object]"]
        InheritingObject --> |"has"| Ancestors["ancestors: Set[Object]"]
        
        MergeBehavior["Field Merge Behavior"]
        InheritingObject --> |"uses"| MergeBehavior
    end
    
    subgraph "Inheritance Example"
        Person["Person (Type)"]
        Employee["Employee (Type)"]
        Manager["Manager (Type)"]
        
        Person --> |"base of"| Employee
        Employee --> |"base of"| Manager
        
        NameProp["name (Property)"]
        EmailProp["email (Property)"]
        RoleProp["role (Property)"]
        TeamProp["team (Property)"]
        
        Person --> |"has"| NameProp
        Person --> |"has"| EmailProp
        Employee --> |"has"| RoleProp
        Manager --> |"has"| TeamProp
        
        Manager --> |"inherits"| NameProp
        Manager --> |"inherits"| EmailProp
        Manager --> |"inherits"| RoleProp
    end
```

Sources:
- [edb/schema/inheriting.py:50-100](edb/schema/inheriting.py:50-100)
- [edb/schema/objects.py:139-148](edb/schema/objects.py:139-148)

### Field Inheritance

When a schema object inherits from one or more base objects, the behavior of field inheritance is determined by several factors:

1. Field's inheritable flag
2. Field's merge function
3. Explicit local value

```mermaid
graph TD
    subgraph "Field Inheritance Process"
        Start["Field Access"] --> IsExplicit{"Has explicit local value?"}
        IsExplicit -->|"Yes"| ReturnLocal["Return local value"]
        IsExplicit -->|"No"| IsInheritable{"Is field inheritable?"}
        IsInheritable -->|"No"| ReturnDefault["Return default value"]
        IsInheritable -->|"Yes"| HasBases{"Has bases?"}
        HasBases -->|"No"| ReturnDefault
        HasBases -->|"Yes"| MergeValues["Merge values from bases using merge_fn"]
        MergeValues --> ReturnMerged["Return merged value"]
    end
```

Sources:
- [edb/schema/inheriting.py:82-119](edb/schema/inheriting.py:82-119)

### Special Merge Functions

Different fields have specialized merge functions to handle inheritance properly:

| Field | Merge Behavior |
|-------|---------------|
| `required` | True if any parent is True |
| `cardinality` | Most restrictive wins |
| `readonly` | True if any parent is True |
| `target` | Must be compatible with all parents |
| `constraints` | Union of all parent constraints |

Sources:
- [edb/schema/pointers.py:82-232](edb/schema/pointers.py:82-232)

## Schema Delta System

The Schema Delta System is responsible for:

1. Representing schema changes
2. Applying changes to the schema
3. Validating changes
4. Supporting migration between schema states

```mermaid
graph TD
    subgraph "Delta System Components"
        DeltaRoot["DeltaRoot"]
        Command["Command (Base)"]
        ObjectCommand["ObjectCommand<T>"]
        CreateObject["CreateObject<T>"]
        AlterObject["AlterObject<T>"]
        DeleteObject["DeleteObject<T>"]
        
        Command --> ObjectCommand
        ObjectCommand --> CreateObject
        ObjectCommand --> AlterObject
        ObjectCommand --> DeleteObject
        
        DeltaRoot --> |"contains"| Command
    end
    
    subgraph "Schema Change Process"
        Start["Schema Change Request"] --> ParseDDL["Parse DDL"]
        ParseDDL --> CreateCommands["Create Delta Commands"]
        CreateCommands --> ValidateChanges["Validate Changes"]
        ValidateChanges --> OrderChanges["Linearize Commands"]
        OrderChanges --> ApplyChanges["Apply to Schema"]
    end
```

Sources:
- [edb/schema/delta.py:447-580](edb/schema/delta.py:447-580)
- [edb/schema/delta.py:20-100](edb/schema/delta.py:20-100)

### Command Types

The delta system uses a command hierarchy to represent different kinds of schema changes:

| Command Type | Description | Example |
|--------------|-------------|---------|
| `CreateObject` | Creates a new schema object | `CREATE TYPE User` |
| `AlterObject` | Modifies an existing object | `ALTER TYPE User ADD PROPERTY email -> str` |
| `DeleteObject` | Removes an object | `DROP TYPE User` |
| `RenameObject` | Changes an object's name | `ALTER TYPE User RENAME TO Customer` |
| `AlterObjectProperty` | Changes a property value | `ALTER TYPE User ALTER PROPERTY email SET REQUIRED` |

Sources:
- [edb/schema/delta.py:447-580](edb/schema/delta.py:447-580)

## Schema Storage and Representation

The schema is represented in memory as a collection of objects in the `Schema` class. This class provides methods to look up and modify schema objects.

```mermaid
graph TD
    subgraph "Schema Storage"
        Schema["Schema"] --> |"stores"| ObjectIndex["Object Index"]
        ObjectIndex --> |"contains"| Objects["Schema Objects"]
        
        Schema --> |"has"| GlobalIndex["Global Name Index"]
        Schema --> |"has"| NameIndex["Name Index"]
        Schema --> |"has"| TypeIndex["Type Index"]
        Schema --> |"has"| TypeInheritanceIndex["Type Inheritance Index"]
    end
    
    subgraph "Schema Operations"
        Get["get()"] --> |"uses"| GlobalIndex
        GetByID["get_by_id()"] --> |"uses"| ObjectIndex
        GetChildren["get_children()"] --> |"uses"| TypeInheritanceIndex
        GetReferrers["get_referrers()"] --> |"uses"| ReferrersIndex["Referrers Index"]
    end
```

The `Schema` object is immutable - modifications result in a new Schema instance.

Sources:
- [edb/schema/schema.py:19-100](edb/schema/schema.py:19-100)

## Conclusion

EdgeDB's Schema System provides a rich, object-oriented representation of database schemas with powerful features like inheritance, constraints, and indexes. The system is designed to be type-safe and support schema evolution through a comprehensive delta system.

The schema components work together to provide a high-level abstraction over the underlying PostgreSQL storage, enabling EdgeDB's advanced features while maintaining consistency and safety.

For more information about how schema changes are represented and applied over time, see the [Delta and Migration System](#3.2).

---

# Page: Schema Definition

# Schema Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/edgeql/ast.py](edb/edgeql/ast.py)
- [edb/edgeql/codegen.py](edb/edgeql/codegen.py)
- [edb/edgeql/declarative.py](edb/edgeql/declarative.py)
- [edb/edgeql/parser/grammar/commondl.py](edb/edgeql/parser/grammar/commondl.py)
- [edb/edgeql/parser/grammar/ddl.py](edb/edgeql/parser/grammar/ddl.py)
- [edb/edgeql/parser/grammar/expressions.py](edb/edgeql/parser/grammar/expressions.py)
- [edb/edgeql/parser/grammar/sdl.py](edb/edgeql/parser/grammar/sdl.py)
- [edb/edgeql/qltypes.py](edb/edgeql/qltypes.py)
- [edb/edgeql/tracer.py](edb/edgeql/tracer.py)
- [edb/pgsql/delta.py](edb/pgsql/delta.py)
- [edb/schema/constraints.py](edb/schema/constraints.py)
- [edb/schema/ddl.py](edb/schema/ddl.py)
- [edb/schema/delta.py](edb/schema/delta.py)
- [edb/schema/expraliases.py](edb/schema/expraliases.py)
- [edb/schema/functions.py](edb/schema/functions.py)
- [edb/schema/indexes.py](edb/schema/indexes.py)
- [edb/schema/inheriting.py](edb/schema/inheriting.py)
- [edb/schema/links.py](edb/schema/links.py)
- [edb/schema/objects.py](edb/schema/objects.py)
- [edb/schema/objtypes.py](edb/schema/objtypes.py)
- [edb/schema/ordering.py](edb/schema/ordering.py)
- [edb/schema/pointers.py](edb/schema/pointers.py)
- [edb/schema/referencing.py](edb/schema/referencing.py)
- [edb/schema/scalars.py](edb/schema/scalars.py)
- [edb/schema/schema.py](edb/schema/schema.py)
- [edb/schema/types.py](edb/schema/types.py)
- [edb/schema/utils.py](edb/schema/utils.py)
- [edb/testbase/lang.py](edb/testbase/lang.py)
- [tests/test_edgeql_data_migration.py](tests/test_edgeql_data_migration.py)
- [tests/test_edgeql_ddl.py](tests/test_edgeql_ddl.py)
- [tests/test_schema.py](tests/test_schema.py)
- [tests/test_schema_syntax.py](tests/test_schema_syntax.py)

</details>



This document provides an overview of how schemas are defined in EdgeDB, covering both the Schema Definition Language (SDL) and Data Definition Language (DDL) approaches. It explains how to create and structure object types, properties, links, and other schema components. For information about schema migrations and changes, see [Delta and Migration System](#3.2).

## Schema Object Hierarchy

EdgeDB's schema is built around a hierarchical structure of objects. Understanding this hierarchy is key to working with schema definitions effectively.

```mermaid
classDiagram
    Object <|-- QualifiedObject
    Object <|-- GlobalObject
    QualifiedObject <|-- InheritingObject
    InheritingObject <|-- Type
    Type <|-- ObjectType
    Type <|-- ScalarType
    InheritingObject <|-- Pointer
    Pointer <|-- Link
    Pointer <|-- Property
    InheritingObject <|-- Constraint
    InheritingObject <|-- Index
    
    class Object {
        +name
        +id
        +get_name()
        +get_id()
    }
    
    class QualifiedObject {
        +module_name
    }
    
    class InheritingObject {
        +bases
        +ancestors
        +get_bases()
        +get_ancestors()
    }
    
    class Type {
        +is_scalar()
        +is_object()
    }
    
    class ObjectType {
        +links
        +properties
        +constraints
        +indexes
    }
    
    class Pointer {
        +source
        +target
        +cardinality
        +required
    }
```

Sources: [edb/schema/objects.py:112-128](). [edb/schema/types.py:85-142](). [edb/schema/pointers.py:422-507]().

## Schema Definition Methods

EdgeDB provides two primary methods for defining schemas:

### Schema Definition Language (SDL)

SDL offers a declarative approach where you describe the entire schema structure. It's particularly useful for creating new schemas and for version control.

```sdl
module default {
  type User {
    required property name -> str;
    property email -> str {
      constraint exclusive;
    }
    multi link friends -> User;
  }
}
```

### Data Definition Language (DDL)

DDL consists of imperative commands that modify the schema incrementally. It's useful for making changes to an existing schema.

```edgeql
CREATE TYPE User {
  CREATE REQUIRED PROPERTY name -> str;
  CREATE PROPERTY email -> str {
    CREATE CONSTRAINT exclusive;
  };
  CREATE MULTI LINK friends -> User;
};
```

Sources: [edb/edgeql/declarative.py:20-74](). [tests/test_edgeql_ddl.py:35-52]().

## Object Types

Object types are the primary entities in your data model. They can contain properties, links, constraints, and indexes.

```mermaid
graph TD
    OT["ObjectType"] -->|contains| PR["Properties"]
    OT -->|contains| LN["Links"]
    OT -->|contains| CS["Constraints"]
    OT -->|contains| IX["Indexes"]
    OT -->|can extend| OT2["Other ObjectTypes"]
    
    subgraph "ObjectType Definition Components"
        PR
        LN
        CS
        IX
    end
```

### Defining Object Types

```sdl
# Basic object type
type Person {
  required property name -> str;
}

# Object type with inheritance
type Employee extending Person {
  property job_title -> str;
}
```

In DDL:

```edgeql
CREATE TYPE Person {
  CREATE REQUIRED PROPERTY name -> str;
};

CREATE TYPE Employee EXTENDING Person {
  CREATE PROPERTY job_title -> str;
};
```

Sources: [edb/schema/objtypes.py:28-52](). [tests/test_edgeql_ddl.py:39-49]().

## Properties and Links

Properties and links are both kinds of pointers in EdgeDB but serve different purposes:

- **Properties**: Connect objects to scalar values (strings, numbers, etc.)
- **Links**: Connect objects to other objects

```mermaid
graph TD
    OBJ["Object"] -->|property| STR["Scalar Types<br>(str, int64, etc.)"]
    OBJ -->|link| TRG["Target Object"]
    
    subgraph "Pointer Configuration"
        C["Cardinality:<br>Single (default)<br>Multi"]
        R["Required:<br>Optional (default)<br>Required"]
        A["Access Control:<br>Mutable (default)<br>Readonly"]
        CM["Computation:<br>Stored (default)<br>Computed (:= expr)"]
    end
```

### Pointer Configuration

Properties and links can be configured with various modifiers:

```sdl
type User {
  # Single required property
  required property username -> str;
  
  # Multi-valued property
  multi property nicknames -> str;
  
  # Property with default value
  property created_at -> datetime {
    default := datetime_current();
  }
  
  # Computed property
  property full_name := .first_name ++ ' ' ++ .last_name;
  
  # Readonly property
  readonly property immutable_id -> uuid;
  
  # Single optional link
  link best_friend -> User;
  
  # Multi-valued link
  multi link friends -> User;
  
  # Required link
  required link profile -> Profile;
}
```

Sources: [edb/schema/pointers.py:422-507](). [tests/test_edgeql_ddl.py:141-187](). [tests/test_edgeql_ddl.py:554-572]().

### Cardinality and Required Modifiers

Two key aspects of pointers are their cardinality and whether they're required:

1. **Cardinality**: 
   - **Single** (default): `property name -> str;`
   - **Multi**: `multi property names -> str;`

2. **Required/Optional**:
   - **Optional** (default): `property name -> str;`
   - **Required**: `required property name -> str;`

The system enforces these settings by validating data and ensuring required fields are present.

Sources: [edb/schema/pointers.py:190-232](). [tests/test_edgeql_ddl.py:52-101]().

## Scalar Types

Scalar types represent primitive values. EdgeDB provides built-in scalar types and allows you to define custom ones.

```sdl
# Custom scalar type with constraint
scalar type EmailString extending str {
  constraint regexp(r'.*@.*');
}

# Using the custom scalar type
type User {
  property email -> EmailString;
}
```

In DDL:

```edgeql
CREATE SCALAR TYPE EmailString EXTENDING str {
  CREATE CONSTRAINT regexp(r'.*@.*');
};

CREATE TYPE User {
  CREATE PROPERTY email -> EmailString;
};
```

Sources: [edb/schema/scalars.py:1-45](). [tests/test_schema.py:695-702]().

## Constraints

Constraints enforce rules on data to ensure validity and consistency.

```sdl
type User {
  # Integer constraints
  property age -> int64 {
    constraint min_value(0);
    constraint max_value(120);
  }
  
  # String constraints with custom error message
  property email -> str {
    constraint regexp(r'.*@.*') {
      errmessage := "Invalid email format";
    }
    constraint exclusive;
  }
}
```

In DDL:

```edgeql
CREATE TYPE User {
  CREATE PROPERTY age -> int64 {
    CREATE CONSTRAINT min_value(0);
    CREATE CONSTRAINT max_value(120);
  };
  
  CREATE PROPERTY email -> str {
    CREATE CONSTRAINT regexp(r'.*@.*') {
      SET errmessage := "Invalid email format";
    };
    CREATE CONSTRAINT exclusive;
  };
};
```

Sources: [edb/schema/constraints.py:119-171](). [tests/test_edgeql_ddl.py:545-561]().

## Advanced Schema Features

### Abstract Types

Abstract types serve as templates that cannot be instantiated directly:

```sdl
abstract type Named {
  required property name -> str;
}

type User extending Named {
  property email -> str;
}
```

Sources: [edb/schema/types.py:1020-1040](). [tests/test_schema_syntax.py:1022-1036]().

### Link Properties

Links can have their own properties:

```sdl
type Person {
  multi link friends -> Person {
    # Properties on the link itself
    property since -> datetime;
    property closeness -> int64;
  }
}
```

Sources: [edb/schema/links.py:42-64](). [tests/test_edgeql_ddl.py:503-517]().

### Indexes

Indexes improve query performance:

```sdl
type User {
  required property email -> str {
    constraint exclusive;
  }
  
  # Create an index on email
  index on (.email);
  
  # Expression index
  index on (str_lower(.email));
}
```

Sources: [edb/schema/indexes.py:62-116](). [tests/test_schema.py:706-713]().

### Annotations

Annotations provide metadata for schema elements:

```sdl
type User {
  property name -> str {
    annotation title := 'User Name';
    annotation description := 'The full name of the user';
  }
}
```

Sources: [edb/schema/objects.py:293-317](). [tests/test_edgeql_ddl.py:329-332]().

## SDL vs DDL: When to Use Each

1. **Use SDL when**:
   - Creating a new schema from scratch
   - Managing schema in version control
   - Making multiple related changes at once
   - Following a declarative paradigm

2. **Use DDL when**:
   - Making incremental changes to an existing schema
   - Working with migration scripts
   - Needing fine-grained control over schema changes
   - Following an imperative paradigm

The EdgeDB system internally translates SDL into a sequence of DDL operations when processing schema changes.

Sources: [edb/edgeql/declarative.py:20-33](). [edb/schema/delta.py:1-116]().

## Schema Reflection and Introspection

EdgeDB provides capabilities to inspect the existing schema through the `schema::` module:

```edgeql
# Get information about an object type
SELECT schema::ObjectType {
  name,
  properties: {
    name,
    required,
    cardinality
  },
  links: {
    name,
    required,
    cardinality
  }
}
FILTER .name = 'default::User';
```

Sources: [tests/test_edgeql_ddl.py:883-897](). [tests/test_schema.py:802-826]().

## Inheritance Behavior

When types extend other types, they inherit properties, links, and other attributes. EdgeDB handles inheritance with specific rules:

1. **Property and Link Inheritance**: All properties and links from parent types are inherited
2. **Constraint Inheritance**: Constraints are inherited and aggregated
3. **Override Rules**: Child types can override certain aspects of inherited elements
4. **Redefinition**: Child types can redefine properties and links with `overloaded` keyword

```sdl
type Person {
  required property name -> str;
}

type Employee extending Person {
  # Override with more specific constraints
  overloaded required property name -> str {
    constraint min_length(2);
  }
  
  property job_title -> str;
}
```

Sources: [edb/schema/inheriting.py:67-91](). [tests/test_schema.py:50-90]().

## Common Schema Definition Patterns

### One-to-Many Relationships

```sdl
type Author {
  required property name -> str;
  multi link books -> Book {
    # Using a reverse link to establish the relationship
    # from both directions
    annotation description := 'Books written by this author';
  }
}

type Book {
  required property title -> str;
  required link author -> Author;
}
```

### Many-to-Many Relationships

```sdl
type Student {
  required property name -> str;
  multi link classes -> Class;
}

type Class {
  required property name -> str;
  multi link students := .<classes[is Student];
}
```

### Computed Properties

```sdl
type Person {
  required property first_name -> str;
  required property last_name -> str;
  property full_name := .first_name ++ ' ' ++ .last_name;
}
```

Sources: [tests/test_edgeql_ddl.py:563-611](). [edb/schema/pointers.py:473-482]().

## Summary

Schema definition in EdgeDB provides a flexible, powerful system for modeling your data. By understanding the differences between SDL and DDL, as well as the various schema components and their configurations, you can create expressive and accurate data models for your applications.

The system supports both declarative (SDL) and imperative (DDL) approaches, giving you options for how to define and evolve your schema over time.

Sources: [edb/edgeql/declarative.py:20-74](). [edb/schema/delta.py:1-116](). [edb/schema/objects.py:112-405]().

---

# Page: Delta and Migration System

# Delta and Migration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/edgeql/declarative.py](edb/edgeql/declarative.py)
- [edb/edgeql/tracer.py](edb/edgeql/tracer.py)
- [edb/pgsql/delta.py](edb/pgsql/delta.py)
- [edb/schema/constraints.py](edb/schema/constraints.py)
- [edb/schema/delta.py](edb/schema/delta.py)
- [edb/schema/expraliases.py](edb/schema/expraliases.py)
- [edb/schema/functions.py](edb/schema/functions.py)
- [edb/schema/indexes.py](edb/schema/indexes.py)
- [edb/schema/inheriting.py](edb/schema/inheriting.py)
- [edb/schema/links.py](edb/schema/links.py)
- [edb/schema/objects.py](edb/schema/objects.py)
- [edb/schema/objtypes.py](edb/schema/objtypes.py)
- [edb/schema/ordering.py](edb/schema/ordering.py)
- [edb/schema/pointers.py](edb/schema/pointers.py)
- [edb/schema/referencing.py](edb/schema/referencing.py)
- [edb/schema/scalars.py](edb/schema/scalars.py)
- [edb/schema/types.py](edb/schema/types.py)
- [edb/schema/utils.py](edb/schema/utils.py)
- [tests/test_edgeql_data_migration.py](tests/test_edgeql_data_migration.py)
- [tests/test_edgeql_ddl.py](tests/test_edgeql_ddl.py)
- [tests/test_schema.py](tests/test_schema.py)

</details>



## Purpose and Scope

The Delta and Migration System forms the core infrastructure for representing and applying schema changes in EdgeDB. It provides a comprehensive framework for defining schema modifications, comparing schema states, generating migration commands, and seamlessly integrating with the PostgreSQL backend. This page covers the underlying mechanisms that power EdgeDB's schema evolution capabilities, including the delta representation system, migration workflow, data preservation strategies, and PostgreSQL integration.

For information about executing migrations using EdgeQL commands, see [Query Languages - EdgeQL](#4.1).

Sources: [edb/schema/delta.py:1-310](). 

## Delta System Architecture

The Delta System serves as the foundation for representing schema changes through a hierarchy of commands, each representing atomic schema modifications. These commands can be composed to form complex schema transformations while maintaining data integrity.

```mermaid
classDiagram
    class Command {
        +before_ops: list[Command]
        +ops: list[Command]
        +caused_ops: list[Command]
        +apply(schema, context)
        +apply_prerequisites()
        +apply_subcommands()
        +apply_caused()
    }
    
    class ObjectCommand {
        +classname: str
        +scls: Object
        +get_object()
        +create_object()
        +alter_object()
        +delete_object()
    }
    
    class CreateObject {
        +create_object()
    }
    
    class AlterObject {
        +alter_object()
    }
    
    class DeleteObject {
        +delete_object()
    }
    
    class DeltaRoot {
        +add(command)
        +apply(schema, context)
    }
    
    Command <|-- ObjectCommand
    Command <|-- CommandGroup
    Command <|-- Nop
    Command <|-- Query
    
    ObjectCommand <|-- CreateObject
    ObjectCommand <|-- AlterObject
    ObjectCommand <|-- DeleteObject
    
    Command <|-- DeltaRoot

    CreateObject <|-- CreateType
    CreateObject <|-- CreateLink
    CreateObject <|-- CreateProperty
    
    AlterObject <|-- AlterType
    AlterObject <|-- AlterLink
    AlterObject <|-- AlterProperty
    
    DeleteObject <|-- DeleteType
    DeleteObject <|-- DeleteLink
    DeleteObject <|-- DeleteProperty
```

Sources: [edb/schema/delta.py:327-448](), [edb/schema/delta.py:449-635]()

### Core Components

1. **Command**: Base class for all schema modification operations, with three critical lists:
   - `before_ops`: Prerequisites that must execute before this command
   - `ops`: Subcommands that form an integral part of this command
   - `caused_ops`: Commands triggered as side effects of this command

2. **ObjectCommand**: Base class for commands operating on schema objects, with specialized subclasses:
   - `CreateObject`: Creates new schema objects
   - `AlterObject`: Modifies existing schema objects
   - `DeleteObject`: Removes existing schema objects

3. **DeltaRoot**: Container for all commands constituting a schema change operation, serving as the entry point for applying changes.

Sources: [edb/schema/delta.py:447-526](), [edb/schema/delta.py:635-700]()

### Schema Diffing and Delta Generation

A critical function of the delta system is comparing object collections and generating appropriate transformation commands. This is handled by the `delta_objects` function:

```mermaid
graph TD
    OldSet["Old Object Set"] --> Compare["Compare Objects"]
    NewSet["New Object Set"] --> Compare
    Compare --> Similarities["Compute Similarities"]
    Similarities --> Delete["Objects to Delete"]
    Similarities --> Create["Objects to Create"]
    Similarities --> Alter["Objects to Alter"]
    Delete --> GenerateDelta["Generate Delta"]
    Create --> GenerateDelta
    Alter --> GenerateDelta
```

When comparing objects, the system:
1. Identifies objects that exist only in the old schema (candidates for deletion)
2. Identifies objects that exist only in the new schema (candidates for creation)
3. For objects existing in both schemas, computes a similarity score to determine whether to alter the object or to drop and recreate it

Sources: [edb/schema/delta.py:68-111](), [edb/schema/delta.py:112-171](), [edb/schema/delta.py:172-310]()

## Migration System

The migration system builds upon the delta system to provide a structured way to evolve schemas over time, with special emphasis on preserving data and offering interactive guidance.

### Migration Workflow

```mermaid
sequenceDiagram
    participant Client
    participant EdgeDB
    
    Client->>EdgeDB: START MIGRATION TO { schema }
    Note over EdgeDB: Create migration state
    EdgeDB-->>Client: OK
    
    loop Until migration complete
        Client->>EdgeDB: DESCRIBE CURRENT MIGRATION
        Note over EdgeDB: Generate proposals
        EdgeDB-->>Client: Proposed changes
        
        alt Accept Proposal
            Client->>EdgeDB: Execute proposed command
            Note over EdgeDB: Apply change
            EdgeDB-->>Client: OK
        else Reject Proposal
            Client->>EdgeDB: ALTER CURRENT MIGRATION REJECT PROPOSED
            Note over EdgeDB: Generate alternative proposal
            EdgeDB-->>Client: New proposed changes
        end
    end
    
    Client->>EdgeDB: COMMIT MIGRATION
    Note over EdgeDB: Finalize schema changes
    EdgeDB-->>Client: OK
```

This workflow involves:
1. Starting a migration with `START MIGRATION TO { ... }`
2. Iteratively describing the current migration with `DESCRIBE CURRENT MIGRATION`
3. Accepting or rejecting proposed changes
4. Committing the finalized migration with `COMMIT MIGRATION`

Sources: [tests/test_edgeql_data_migration.py:195-222](), [tests/test_edgeql_data_migration.py:87-176]()

### Interactive Migration

EdgeDB provides an interactive migration system where it proposes schema changes and the user can accept or reject them. When a proposal is rejected, the system generates alternative approaches, giving users control over migration strategies.

The `DESCRIBE CURRENT MIGRATION` command returns information about pending changes:

```json
{
  "confirmed": [
    "ALTER TYPE other::Test RENAME TO test::Test2;"
  ],
  "complete": false,
  "proposed": {
    "statements": [
      {
        "text": "ALTER TYPE test::Test RENAME TO other::Test3;"
      }
    ],
    "prompt": "did you rename object type 'test::Test' to 'other::Test3'?"
  }
}
```

Users can accept by executing the proposed command or reject with `ALTER CURRENT MIGRATION REJECT PROPOSED`, which triggers the generation of alternative proposals.

Sources: [tests/test_edgeql_data_migration.py:222-247](), [tests/test_edgeql_data_migration.py:377-435]()

### Data Preservation Strategies

The system employs several strategies to preserve data during schema changes:

1. **In-place Modifications**: Preference for altering existing objects rather than dropping and recreating them
2. **Similarity-Based Decisions**: Using object similarity scores to determine the most data-preserving approach
3. **Property Adaptations**: Carefully managing changes to property types and cardinality

Examples from the codebase show pattern recognition for common transformation scenarios:
- Renaming types rather than dropping and creating new ones
- Converting between single and multi properties while preserving data
- Managing cardinality changes (required vs. optional) with appropriate constraints

Sources: [edb/schema/pointers.py:183-232](), [tests/test_edgeql_data_migration.py:268-312]()

## PostgreSQL Integration

The schema commands must ultimately translate to changes in the underlying PostgreSQL database, handled through a system of command adapters.

```mermaid
graph TD
    SchemaCommand["Schema Command"] --> Adapter["Command Adapter"]
    Adapter --> GeneratePgOps["Generate PostgreSQL Operations"]
    GeneratePgOps --> ExecutePgOps["Execute PostgreSQL Operations"]
```

Sources: [edb/pgsql/delta.py:114-168](), [edb/pgsql/delta.py:169-202]()

### Command Adaptation

The `pgsql/delta.py` file implements adapter classes that transform schema commands into PostgreSQL operations:

1. **MetaCommand**: Base class for PostgreSQL-specific schema commands, maintains a collection of PostgreSQL operations (`pgops`)
2. **Command Adapters**: Classes like `CommandGroupAdapted`, `Query`, etc., that adapt schema commands to PostgreSQL operations
3. **SQL Generation**: The `generate` method produces PostgreSQL statements for schema changes

These adapters use the adapter pattern through the `adapts` parameter in their class definitions:

```python
class CommandGroupAdapted(MetaCommand, adapts=sd.CommandGroup):
    pass

class Nop(MetaCommand, adapts=sd.Nop):
    pass

class Query(MetaCommand, adapts=sd.Query):
    # Implementation
```

Sources: [edb/pgsql/delta.py:117-138](), [edb/pgsql/delta.py:139-168](), [edb/pgsql/delta.py:269-276]()

## Delta Application Process

When applying a delta to transform a schema, the system follows a structured process:

```mermaid
graph TD
    DeltaRoot["DeltaRoot"] --> LinearizeDelta["Linearize Delta\n(Order Commands)"]
    LinearizeDelta --> ApplyCommands["Apply Commands"]
    ApplyCommands --> ApplyPrerequisites["Apply Prerequisites"]
    ApplyPrerequisites --> ApplySubcommands["Apply Subcommands"]
    ApplySubcommands --> ApplyCaused["Apply Caused Operations"]
    ApplyCaused --> AdaptToPostgreSQL["Adapt to PostgreSQL"]
    AdaptToPostgreSQL --> GenerateSQL["Generate SQL"]
    GenerateSQL --> ExecuteSQL["Execute SQL"]
```

Sources: [edb/schema/ordering.py:63-75](), [edb/schema/delta.py:527-635](), [edb/pgsql/delta.py:164-202]()

### Command Ordering

Commands must be executed in an order that respects dependencies between schema objects. The `linearize_delta` function in `ordering.py` topologically sorts commands based on their dependencies:

```python
def linearize_delta(
    delta: sd.DeltaRoot,
    old_schema: Optional[s_schema.Schema] = None,
    new_schema: Optional[s_schema.Schema] = None,
    schema_object_ids: Optional[Mapping[tuple[str, str], uuid.UUID]] = None,
) -> sd.DeltaRoot:
    # Implementation
```

This ensures that, for example, a type is created before properties that reference it.

Sources: [edb/schema/ordering.py:63-75]()

### Command Application

Each command transforms the schema through its `apply` method:

```python
def apply(
    self,
    schema: s_schema.Schema,
    context: CommandContext,
) -> s_schema.Schema:
    # Implementation
```

The process is recursive, with each command potentially applying its prerequisites, subcommands, and caused operations.

Sources: [edb/schema/delta.py:279-310](), [edb/pgsql/delta.py:277-307]()

## Practical Considerations

The delta and migration system handles several practical considerations:

1. **Error Handling**: Clear error messages for schema conflicts
2. **Transaction Safety**: Ensuring schema changes are atomic
3. **Performance**: Optimizing command execution and PostgreSQL integration
4. **Compatibility**: Maintaining backward compatibility with existing data

Sources: [tests/test_edgeql_data_migration.py:183-222](), [tests/test_edgeql_ddl.py:34-88]()

The Delta and Migration System provides a robust foundation for EdgeDB's schema evolution capabilities, with careful attention to data preservation, user interaction, and integration with the underlying PostgreSQL database.

---

# Page: Constraints System

# Constraints System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/edgeql/declarative.py](edb/edgeql/declarative.py)
- [edb/edgeql/tracer.py](edb/edgeql/tracer.py)
- [edb/lib/std/50-constraints.edgeql](edb/lib/std/50-constraints.edgeql)
- [edb/pgsql/delta.py](edb/pgsql/delta.py)
- [edb/pgsql/schemamech.py](edb/pgsql/schemamech.py)
- [edb/schema/constraints.py](edb/schema/constraints.py)
- [edb/schema/delta.py](edb/schema/delta.py)
- [edb/schema/expraliases.py](edb/schema/expraliases.py)
- [edb/schema/functions.py](edb/schema/functions.py)
- [edb/schema/indexes.py](edb/schema/indexes.py)
- [edb/schema/inheriting.py](edb/schema/inheriting.py)
- [edb/schema/links.py](edb/schema/links.py)
- [edb/schema/objects.py](edb/schema/objects.py)
- [edb/schema/objtypes.py](edb/schema/objtypes.py)
- [edb/schema/ordering.py](edb/schema/ordering.py)
- [edb/schema/pointers.py](edb/schema/pointers.py)
- [edb/schema/referencing.py](edb/schema/referencing.py)
- [edb/schema/scalars.py](edb/schema/scalars.py)
- [edb/schema/types.py](edb/schema/types.py)
- [edb/schema/utils.py](edb/schema/utils.py)
- [tests/schemas/constraints.esdl](tests/schemas/constraints.esdl)
- [tests/schemas/constraints_migration/schema.esdl](tests/schemas/constraints_migration/schema.esdl)
- [tests/schemas/constraints_migration/updated_schema.esdl](tests/schemas/constraints_migration/updated_schema.esdl)
- [tests/test_constraints.py](tests/test_constraints.py)
- [tests/test_edgeql_data_migration.py](tests/test_edgeql_data_migration.py)
- [tests/test_edgeql_ddl.py](tests/test_edgeql_ddl.py)
- [tests/test_schema.py](tests/test_schema.py)

</details>



The EdgeDB Constraints System provides a way to define and enforce rules that limit the values stored in database objects. Constraints help maintain data integrity by ensuring that only valid data is stored. This document describes the architecture, components, and implementation details of EdgeDB's constraint system.

## Core Concepts

Constraints in EdgeDB are schema objects that can be attached to types, properties, and links. They define validation rules that must be satisfied for data to be accepted by the database. EdgeDB's constraint system is designed to be type-safe, inheritable, and extensible.

### Key Characteristics of EdgeDB Constraints

- **Declarative** - Constraints are defined as part of the schema
- **Inheritable** - Constraints can be inherited from parent types and pointers
- **Parameterizable** - Many constraints can be customized with parameters
- **Custom error messages** - Error messages can be customized for better user experience
- **Expression-based** - Constraints can use arbitrary EdgeQL expressions

## Constraint Architecture

The constraints system consists of several layers that work together to define and enforce data rules.

```mermaid
graph TD
    subgraph "Schema Layer"
        CD["Constraint Definition"]
        CE["Constraint Expression"]
        EM["Error Message"]
        CS["Constraint Subject"]
    end
    
    subgraph "Runtime Layer"
        CV["Constraint Validation"]
        EE["Expression Evaluation"]
    end
    
    subgraph "PostgreSQL Layer"
        PGCC["PostgreSQL Check Constraints"]
        PGUC["PostgreSQL Unique Constraints"]
        PGT["PostgreSQL Triggers"]
    end
    
    CD --> CS
    CD --> CE
    CD --> EM
    
    CE --> EE
    EE --> CV
    
    CV --> PGCC
    CV --> PGUC
    CV --> PGT
```

Sources: [edb/schema/constraints.py:115-182](). [edb/pgsql/schemamech.py:223-240](), [edb/pgsql/delta.py:223-243]()

### Constraint Class Hierarchy

Constraints in EdgeDB follow a class hierarchy that enables inheritance and specialization:

```mermaid
graph TD
    RO["ReferencedObject"]
    RIO["ReferencedInheritingObject"]
    CO["CallableObject"]
    C["Constraint"]
    
    RO --> RIO
    RIO --> C
    CO --> C
    
    AC["Abstract Constraint"]
    CC["Concrete Constraint"]
    
    C --> AC
    C --> CC
    
    SC["Standard Constraints"]
    UC["User-defined Constraints"]
    
    AC --> SC
    AC --> UC
    CC --> SC
    CC --> UC
```

Sources: [edb/schema/constraints.py:119-182](). [edb/schema/referencing.py:55-68]()

## Standard Library Constraints

EdgeDB provides a set of built-in constraints in the standard library (`std` module).

```mermaid
graph TD
    BC["std::constraint\n(Abstract Base)"]
    
    EX["std::expression"]
    MXL["std::max_length"]
    MNL["std::min_length"]
    MXV["std::max_value"]
    MNV["std::min_value"]
    EXC["std::exclusive"]
    OO["std::one_of"]
    RE["std::regexp"]
    
    BC --> EX
    BC --> MXL
    BC --> MNL
    BC --> MXV
    BC --> MNV
    BC --> EXC
    BC --> OO
    BC --> RE
```

Sources: [edb/lib/std/50-constraints.edgeql:1-134]()

### Common Standard Constraints

| Constraint | Purpose | Example |
|------------|---------|---------|
| `expression` | Generic expression constraint | `constraint expression on (.value > 0)` |
| `max_length` | Limits maximum string length | `constraint max_length(10)` |
| `min_length` | Enforces minimum string length | `constraint min_length(8)` |
| `max_value` | Limits maximum numeric value | `constraint max_value(100)` |
| `min_value` | Enforces minimum numeric value | `constraint min_value(0)` |
| `exclusive` | Ensures uniqueness | `constraint exclusive` |
| `one_of` | Limits to enumerated values | `constraint one_of('a', 'b', 'c')` |
| `regexp` | Validates against regex pattern | `constraint regexp(r'^[a-z]+$')` |

Sources: [edb/lib/std/50-constraints.edgeql:25-132](), [tests/test_constraints.py:58-132]()

## Constraint Implementation

### Schema Representation

In the schema, a constraint is represented by the `Constraint` class with the following key properties:

- `params`: Parameters for the constraint
- `expr`: The expression defining the constraint
- `subjectexpr`: Expression defining what the constraint applies to
- `finalexpr`: Final processed expression
- `except_expr`: Expression for cases where constraint should not apply
- `subject`: Object the constraint is attached to
- `errmessage`: Custom error message for violations
- `delegated`: Whether the constraint is delegated

Sources: [edb/schema/constraints.py:119-182]()

### Constraint Lifecycle

```mermaid
graph TD
    SDL["Schema Definition\n(SDL/DDL)"]
    SP["Schema Parsing"]
    CR["Constraint Representation\nin Schema"]
    CG["Constraint Generation\n(to PostgreSQL)"]
    CE["Constraint Enforcement\n(at runtime)"]
    CM["Schema Migration\n(Constraint Changes)"]
    
    SDL --> SP
    SP --> CR
    CR --> CG
    CG --> CE
    CM --> CR
    CM --> CG
```

Sources: [edb/edgeql/declarative.py:75-117](), [edb/pgsql/delta.py:223-243]()

### PostgreSQL Implementation

EdgeDB implements constraints through several PostgreSQL mechanisms:

1. **Check Constraints**: For simple scalar constraints
2. **Unique Constraints**: For exclusivity constraints
3. **Triggers**: For complex constraints that can't be expressed as check constraints

The function `table_constraint_requires_triggers` in `schemamech.py` determines if a constraint needs PostgreSQL triggers for enforcement.

Sources: [edb/pgsql/schemamech.py:223-240](), [edb/pgsql/delta.py:223-243]()

## Constraint Inheritance

Constraints can be inherited from parent types and pointers. The constraint inheritance system is designed to ensure that objects satisfy all constraints defined in their inheritance hierarchy.

```mermaid
graph TD
    PT["Parent Type"]
    DT["Derived Type"]
    
    PC["Parent Constraint"]
    DC["Derived Constraint"]
    
    PT --> DT
    PC --> DC
    PT --> PC
    DT --> DC
    
    AP["Abstract Pointer"]
    CP["Concrete Pointer"]
    
    APC["Abstract Pointer Constraint"]
    CPC["Concrete Pointer Constraint"]
    
    AP --> CP
    APC --> CPC
    AP --> APC
    CP --> CPC
```

Sources: [edb/schema/constraints.py:183-242](), [edb/schema/inheriting.py:67-117]()

### Constraint Origins

The concept of "constraint origins" is important for understanding constraint inheritance. For inherited constraints, the constraint origin is the original constraint that should perform validation. This is especially important for exclusive constraints, which need to validate uniqueness within the correct scope.

```python
def get_constraint_origins(self, schema: s_schema.Schema) -> list[Constraint]:
    """
    Origins of a constraint are the constraints that should actually perform
    validation on their subjects.
    """
    # ...implementation details...
```

Sources: [edb/schema/constraints.py:192-231]()

### Delegated Constraints

Constraints can be marked as "delegated", which affects how they're inherited. A delegated constraint defined on a parent type will be enforced separately for each child type, rather than across the entire inheritance hierarchy.

Sources: [edb/schema/constraints.py:164-170]()

## Adding Constraints to Schema Objects

### On Types

```
type User {
    # Type-level constraint
    constraint expression on (__subject__.name != '')
}
```

### On Properties

```
type User {
    required property email -> str {
        # Property-level constraint
        constraint regexp(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$');
        constraint exclusive;
    }
}
```

### On Links

```
type User {
    multi link friends -> User {
        # Link constraint
        constraint expression on (__subject__ != __source__)
    }
}
```

Sources: [tests/test_constraints.py:268-325](), [tests/schemas/constraints.esdl:150-200]()

## Abstract vs. Concrete Constraints

Constraints can be abstract or concrete:

- **Abstract constraints** define a reusable constraint pattern
- **Concrete constraints** are specific instances of constraints attached to schema objects

```
# Abstract constraint definition
abstract constraint min_value_constraint(min: int64) {
    using (__subject__ >= min);
    errmessage := f'Value must be at least {min}';
}

type Product {
    property price -> decimal {
        # Concrete constraint instance
        constraint min_value_constraint(0);
    }
}
```

Sources: [edb/schema/constraints.py:119-182](), [edb/lib/std/50-constraints.edgeql:25-132]()

## Constraint Error Messages

Custom error messages can be specified for constraints using the `errmessage` property. Error messages can include interpolation of constraint parameters:

```
abstract constraint min_length(len: int64) {
    using (len <= __subject__.__len__());
    errmessage := f'{__subject__} must be at least {len} characters long';
}
```

Sources: [edb/schema/constraints.py:172-178](), [edb/lib/std/50-constraints.edgeql:74-83]()

## Constraint Validation Process

1. When data is inserted or updated, EdgeDB identifies applicable constraints
2. For each constraint:
   - If the constraint is expression-based, the expression is evaluated
   - If the constraint is implemented via PostgreSQL check constraint or trigger, those mechanisms validate the data
3. If any constraint is violated, an error is raised with the appropriate message

Sources: [edb/pgsql/delta.py:223-243](), [edb/pgsql/schemamech.py:223-240]()

## Constraints in Schema Migrations

When the schema changes, constraint enforcement mechanisms may need to be updated:

1. For new constraints, appropriate PostgreSQL objects (triggers, check constraints) are created
2. For modified constraints, these objects are updated
3. For removed constraints, the enforcement objects are dropped

The `schedule_constraint_trigger_update` method in `delta.py` is used when constraint triggers need to be updated during schema migrations.

Sources: [edb/pgsql/delta.py:223-243](), [edb/schema/delta.py:101-152]()

## Summary

The EdgeDB Constraints System provides a robust way to enforce data integrity rules in the database. It features:

- A comprehensive set of built-in constraints in the standard library
- Support for custom, expression-based constraints
- Inheritance of constraints along type hierarchies
- Integration with the PostgreSQL backend for efficient enforcement
- Support for custom error messages
- Integration with the schema migration system

Understanding the constraints system is essential for designing schemas that maintain data integrity while providing helpful feedback to users when constraints are violated.

---

# Page: Query Languages

# Query Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/graphql/compiler.py](edb/graphql/compiler.py)
- [edb/graphql/extension.pyx](edb/graphql/extension.pyx)
- [edb/graphql/translator.py](edb/graphql/translator.py)
- [edb/graphql/types.py](edb/graphql/types.py)
- [edb/pgsql/ast.py](edb/pgsql/ast.py)
- [edb/pgsql/codegen.py](edb/pgsql/codegen.py)
- [edb/pgsql/parser/ast_builder.py](edb/pgsql/parser/ast_builder.py)
- [edb/pgsql/resolver/__init__.py](edb/pgsql/resolver/__init__.py)
- [edb/pgsql/resolver/command.py](edb/pgsql/resolver/command.py)
- [edb/pgsql/resolver/context.py](edb/pgsql/resolver/context.py)
- [edb/pgsql/resolver/dispatch.py](edb/pgsql/resolver/dispatch.py)
- [edb/pgsql/resolver/expr.py](edb/pgsql/resolver/expr.py)
- [edb/pgsql/resolver/range_var.py](edb/pgsql/resolver/range_var.py)
- [edb/pgsql/resolver/relation.py](edb/pgsql/resolver/relation.py)
- [edb/pgsql/resolver/static.py](edb/pgsql/resolver/static.py)
- [edb/server/compiler/sql.py](edb/server/compiler/sql.py)
- [edb/server/protocol/edgeql_ext.pyx](edb/server/protocol/edgeql_ext.pyx)
- [edb/server/protocol/execute.pyi](edb/server/protocol/execute.pyi)
- [edb/server/protocol/system_api.py](edb/server/protocol/system_api.py)
- [edb/testbase/http.py](edb/testbase/http.py)
- [tests/schemas/graphql.esdl](tests/schemas/graphql.esdl)
- [tests/schemas/graphql_other.esdl](tests/schemas/graphql_other.esdl)
- [tests/schemas/graphql_schema.esdl](tests/schemas/graphql_schema.esdl)
- [tests/schemas/graphql_schema_other.esdl](tests/schemas/graphql_schema_other.esdl)
- [tests/schemas/graphql_setup.edgeql](tests/schemas/graphql_setup.edgeql)
- [tests/schemas/movies.esdl](tests/schemas/movies.esdl)
- [tests/test_edgeql_expressions.py](tests/test_edgeql_expressions.py)
- [tests/test_edgeql_functions.py](tests/test_edgeql_functions.py)
- [tests/test_edgeql_select.py](tests/test_edgeql_select.py)
- [tests/test_edgeql_syntax.py](tests/test_edgeql_syntax.py)
- [tests/test_http_auth.py](tests/test_http_auth.py)
- [tests/test_http_edgeql.py](tests/test_http_edgeql.py)
- [tests/test_http_graphql_mutation.py](tests/test_http_graphql_mutation.py)
- [tests/test_http_graphql_query.py](tests/test_http_graphql_query.py)
- [tests/test_http_graphql_schema.py](tests/test_http_graphql_schema.py)
- [tests/test_http_notebook.py](tests/test_http_notebook.py)
- [tests/test_sql_dml.py](tests/test_sql_dml.py)
- [tests/test_sql_parse.py](tests/test_sql_parse.py)
- [tests/test_sql_query.py](tests/test_sql_query.py)

</details>



This page provides an overview of the query languages supported by EdgeDB. EdgeDB offers multiple interfaces for data access, each with its own syntax and capabilities. The primary query languages are EdgeQL (EdgeDB's native language), GraphQL, and SQL. This page discusses how these languages are implemented, how they relate to each other, and the key features of each.

For information about the EdgeQL language syntax details, see [EdgeQL Syntax and Expressions](#4.1.1). For information about the compiler infrastructure that processes these languages, see [Compiler Infrastructure](#5).

## Query Languages Overview

EdgeDB supports three primary query interfaces:

1. **EdgeQL** - The native query language of EdgeDB, designed specifically for working with the EdgeDB type system and data model.
2. **GraphQL** - A GraphQL interface that maps EdgeDB's schema to GraphQL types and translates GraphQL queries to EdgeQL.
3. **SQL** - A PostgreSQL-compatible SQL interface that allows querying EdgeDB using SQL syntax.

```mermaid
flowchart LR
    subgraph "Query Languages"
        EdgeQL["EdgeQL"]
        GraphQL["GraphQL"]
        SQL["SQL"]
    end
    
    subgraph "Processing Pipeline"
        Parser["Parser"]
        IRGen["IR Generation"]
        PgCompiler["PostgreSQL Compiler"]
    end
    
    EdgeQL --> Parser
    GraphQL --> Translator["GraphQL Translator"]
    Translator --> EdgeQL
    SQL --> SQLResolver["SQL Resolver"]
    SQLResolver --> PgCompiler
    
    Parser --> IRGen
    IRGen --> PgCompiler
    PgCompiler --> PGDB["PostgreSQL Database"]
```

Sources: 
- [edb/graphql/translator.py:184-309](edb/graphql/translator.py:184-309)
- [edb/pgsql/resolver/command.py:19-21](edb/pgsql/resolver/command.py:19-21)
- [edb/pgsql/resolver/expr.py:20-22](edb/pgsql/resolver/expr.py:20-22)

## EdgeQL

EdgeQL is the primary and native query language of EdgeDB. It's designed specifically for the EdgeDB object-relational data model and type system.

### Key Features

- **Path-based navigation**: Access nested properties using dot notation
- **Strong typing**: Rigid type system with explicit casting
- **Set-based operations**: Works with sets of values and objects
- **Comprehensive standard library**: Built-in functions for common operations
- **Composable queries**: Combine queries using WITH blocks

```mermaid
flowchart TD
    subgraph "EdgeQL Query Processing"
        EdgeQLQuery["EdgeQL Query"]
        EdgeQLParser["EdgeQL Parser"]
        AST["Abstract Syntax Tree"]
        IRGenerator["IR Generator"]
        TypeCheck["Type Checking"]
        Inference["Cardinality Inference"]
        IR["Intermediate Representation"]
        PgGen["PostgreSQL Generator"]
        PgSQL["PostgreSQL Query"]
    end
    
    EdgeQLQuery --> EdgeQLParser
    EdgeQLParser --> AST
    AST --> IRGenerator
    IRGenerator --> TypeCheck
    TypeCheck --> Inference
    Inference --> IR
    IR --> PgGen
    PgGen --> PgSQL
```

Sources:
- [tests/test_edgeql_expressions.py:19-118](tests/test_edgeql_expressions.py:19-118)
- [tests/test_edgeql_select.py:36-90](tests/test_edgeql_select.py:36-90)
- [tests/test_edgeql_syntax.py:44-105](tests/test_edgeql_syntax.py:44-105)

### EdgeQL Type System

EdgeQL has a rich type system that includes scalar types, object types, arrays, and tuples. The type system is fundamental to how queries are processed and validated.

#### Scalar Types

EdgeQL supports various scalar types:

| Category | Types |
| --- | --- |
| Numeric | int16, int32, int64, float32, float64, decimal, bigint |
| String | str |
| Boolean | bool |
| Date/Time | datetime, duration, cal::local_date, cal::local_time, cal::local_datetime |
| Other | uuid, json, bytes |

Sources:
- [tests/test_edgeql_expressions.py:47-163](tests/test_edgeql_expressions.py:47-163)
- [edb/graphql/types.py:237-263](edb/graphql/types.py:237-263)

## GraphQL Interface

EdgeDB provides a GraphQL interface that maps EdgeDB's schema to GraphQL types and translates GraphQL queries to EdgeQL for execution.

### Implementation Architecture

```mermaid
flowchart TD
    subgraph "GraphQL Processing"
        GraphQLQuery["GraphQL Query"]
        GQLParser["GraphQL Parser"]
        GQLTranslator["GraphQL Translator"]
        EdgeQLQuery["EdgeQL Query"]
        EdgeQLProcessor["EdgeQL Processor"]
        Results["Query Results"]
    end
    
    GraphQLQuery --> GQLParser
    GQLParser --> GQLTranslator
    GQLTranslator --> EdgeQLQuery
    EdgeQLQuery --> EdgeQLProcessor
    EdgeQLProcessor --> Results
```

Sources:
- [edb/graphql/translator.py:158-306](edb/graphql/translator.py:158-306)
- [tests/test_http_graphql_query.py:31-98](tests/test_http_graphql_query.py:31-98)

### Type Mapping

The GraphQL interface maps EdgeDB types to GraphQL types:

| EdgeDB Type | GraphQL Type |
| --- | --- |
| std::str | String |
| std::int16/int32 | Int |
| std::int64 | Int64 (custom scalar) |
| std::float32/float64 | Float |
| std::decimal | Decimal (custom scalar) |
| std::bool | Boolean |
| std::uuid | ID |
| std::json | JSON (custom scalar) |
| std::datetime | String |
| Object types | GraphQL object types |
| Links | GraphQL fields |

Sources:
- [edb/graphql/types.py:237-263](edb/graphql/types.py:237-263)
- [edb/graphql/types.py:267-276](edb/graphql/types.py:267-276)

### Query Translation Process

The GraphQL translator converts GraphQL queries to EdgeQL:

1. Parse the GraphQL query into an AST
2. Process operations and fragments
3. Translate fields and arguments to EdgeQL syntax
4. Handle filtering, ordering, and pagination
5. Execute the resulting EdgeQL query

Sources:
- [edb/graphql/translator.py:184-307](edb/graphql/translator.py:184-307)
- [tests/test_http_graphql_query.py:34-46](tests/test_http_graphql_query.py:34-46)

## SQL Interface

EdgeDB provides a PostgreSQL-compatible SQL interface that allows querying EdgeDB data using SQL syntax. This interface translates SQL queries to EdgeDB's internal format.

### SQL Resolver Architecture

```mermaid
flowchart TD
    subgraph "SQL Query Processing"
        SQLQuery["SQL Query"]
        SQLParser["SQL Parser"]
        SQLResolver["SQL Resolver"]
        PgAST["PostgreSQL AST"]
        ModifiedPgAST["Modified PG AST"]
        PgSQL["PostgreSQL Query"]
        Execution["Query Execution"]
    end
    
    SQLQuery --> SQLParser
    SQLParser --> PgAST
    PgAST --> SQLResolver
    SQLResolver --> ModifiedPgAST
    ModifiedPgAST --> PgSQL
    PgSQL --> Execution
```

Sources:
- [edb/pgsql/resolver/command.py:19-46](edb/pgsql/resolver/command.py:19-46)
- [edb/pgsql/resolver/expr.py:20-22](edb/pgsql/resolver/expr.py:20-22)
- [edb/pgsql/resolver/relation.py:19-35](edb/pgsql/resolver/relation.py:19-35)

### SQL Features

The SQL interface supports:

- **SELECT queries**: Query data with SQL syntax
- **Table and column references**: Access EdgeDB object types and properties
- **Joins**: Join multiple tables
- **WHERE clauses**: Filter data
- **Aggregations**: Use aggregate functions
- **Ordering and grouping**: ORDER BY and GROUP BY
- **DML statements**: INSERT, UPDATE, DELETE

Sources:
- [tests/test_sql_query.py:111-226](tests/test_sql_query.py:111-226)
- [tests/test_sql_dml.py:32-143](tests/test_sql_dml.py:32-143)

### SQL to EdgeDB Mapping

The SQL interface maps SQL constructs to EdgeDB concepts:

| SQL Construct | EdgeDB Concept |
| --- | --- |
| Table | Object Type |
| Column | Property |
| Foreign Key | Link |
| Row | Object |
| JOIN | Link traversal |

Sources:
- [edb/pgsql/resolver/relation.py:37-54](edb/pgsql/resolver/relation.py:37-54)
- [tests/test_sql_query.py:145-155](tests/test_sql_query.py:145-155)

## Query Processing Pipeline

All query languages in EdgeDB ultimately flow through a unified processing pipeline:

```mermaid
flowchart TD
    subgraph "Client Interfaces"
        EdgeQL["EdgeQL Query"]
        GraphQL["GraphQL Query"]
        SQL["SQL Query"]
    end
    
    subgraph "Query Processing"
        Parsing["Query Parsing"]
        Translation["Query Translation"]
        IR["Intermediate Representation"]
        PgGeneration["PostgreSQL Generation"]
        Execution["Query Execution"]
        Results["Result Serialization"]
    end
    
    EdgeQL --> Parsing
    GraphQL --> Translation
    Translation --> Parsing
    SQL --> Parsing
    
    Parsing --> IR
    IR --> PgGeneration
    PgGeneration --> Execution
    Execution --> Results
    Results --> Client["Client Response"]
```

Sources:
- [edb/graphql/translator.py:184-307](edb/graphql/translator.py:184-307)
- [edb/pgsql/codegen.py:37-82](edb/pgsql/codegen.py:37-82)
- [edb/pgsql/resolver/command.py:146-159](edb/pgsql/resolver/command.py:146-159)

## Inter-language Relationships

The three query languages are related in several ways:

1. **EdgeQL as the foundation**: Both GraphQL and SQL interfaces ultimately translate to EdgeQL or EdgeDB's internal representation.

2. **Shared compiler infrastructure**: All languages use components of the same compiler infrastructure, including type checking and code generation.

3. **Common data model**: All languages access the same underlying data model defined by EdgeDB schemas.

```mermaid
flowchart TD
    subgraph "Client Interfaces"
        EdgeQL["EdgeQL Client"]
        GraphQL["GraphQL Client"]
        SQL["SQL Client"]
    end
    
    subgraph "Language Processing"
        EdgeQLParser["EdgeQL Parser"]
        GraphQLTranslator["GraphQL Translator"]
        SQLResolver["SQL Resolver"]
    end
    
    subgraph "Common Compiler Infrastructure"
        IR["Intermediate Representation"]
        TypeChecker["Type Checker"]
        PgCompiler["PostgreSQL Compiler"]
    end
    
    subgraph "Storage"
        PGDB["PostgreSQL Database"]
    end
    
    EdgeQL --> EdgeQLParser
    GraphQL --> GraphQLTranslator
    GraphQLTranslator --> EdgeQLParser
    SQL --> SQLResolver
    
    EdgeQLParser --> IR
    SQLResolver --> PgCompiler
    
    IR --> TypeChecker
    TypeChecker --> PgCompiler
    PgCompiler --> PGDB
```

Sources:
- [edb/graphql/translator.py:260-306](edb/graphql/translator.py:260-306)
- [edb/pgsql/resolver/command.py:146-159](edb/pgsql/resolver/command.py:146-159)
- [edb/pgsql/resolver/static.py:19-22](edb/pgsql/resolver/static.py:19-22)

## Protocol Support

Each query language is accessible through different protocols:

| Query Language | Protocol Access |
| --- | --- |
| EdgeQL | Binary protocol, HTTP |
| GraphQL | HTTP/GraphQL |
| SQL | PostgreSQL wire protocol |

Sources:
- [edb/server/protocol/edgeql_ext.pyx:1-4](edb/server/protocol/edgeql_ext.pyx:1-4)
- [tests/test_http_edgeql.py:30-33](tests/test_http_edgeql.py:30-33)
- [tests/test_http_graphql_query.py:31-46](tests/test_http_graphql_query.py:31-46)
- [tests/test_sql_query.py:42-44](tests/test_sql_query.py:42-44)

This architecture allows EdgeDB to provide multiple access patterns to the same underlying data, accommodating different developer preferences and integration scenarios while maintaining the integrity and performance advantages of the EdgeDB type system.

---

# Page: EdgeQL

# EdgeQL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/edgeql/compiler/casts.py](edb/edgeql/compiler/casts.py)
- [edb/lib/cal.edgeql](edb/lib/cal.edgeql)
- [edb/lib/std/20-genericfuncs.edgeql](edb/lib/std/20-genericfuncs.edgeql)
- [edb/lib/std/25-booloperators.edgeql](edb/lib/std/25-booloperators.edgeql)
- [edb/lib/std/25-numoperators.edgeql](edb/lib/std/25-numoperators.edgeql)
- [edb/lib/std/30-arrayfuncs.edgeql](edb/lib/std/30-arrayfuncs.edgeql)
- [edb/lib/std/30-bytesfuncs.edgeql](edb/lib/std/30-bytesfuncs.edgeql)
- [edb/lib/std/30-datetimefuncs.edgeql](edb/lib/std/30-datetimefuncs.edgeql)
- [edb/lib/std/30-jsonfuncs.edgeql](edb/lib/std/30-jsonfuncs.edgeql)
- [edb/lib/std/30-strfuncs.edgeql](edb/lib/std/30-strfuncs.edgeql)
- [edb/lib/std/30-uuidfuncs.edgeql](edb/lib/std/30-uuidfuncs.edgeql)
- [edb/lib/std/31-rangefuncs.edgeql](edb/lib/std/31-rangefuncs.edgeql)
- [edb/lib/std/70-converters.edgeql](edb/lib/std/70-converters.edgeql)
- [edb/server/compiler/errormech.py](edb/server/compiler/errormech.py)
- [edb/server/pgcon/errors.py](edb/server/pgcon/errors.py)
- [tests/test_edgeql_calls.py](tests/test_edgeql_calls.py)
- [tests/test_edgeql_casts.py](tests/test_edgeql_casts.py)
- [tests/test_edgeql_expressions.py](tests/test_edgeql_expressions.py)
- [tests/test_edgeql_filter.py](tests/test_edgeql_filter.py)
- [tests/test_edgeql_functions.py](tests/test_edgeql_functions.py)
- [tests/test_edgeql_group.py](tests/test_edgeql_group.py)
- [tests/test_edgeql_json.py](tests/test_edgeql_json.py)
- [tests/test_edgeql_linkatoms.py](tests/test_edgeql_linkatoms.py)
- [tests/test_edgeql_linkprops.py](tests/test_edgeql_linkprops.py)
- [tests/test_edgeql_select.py](tests/test_edgeql_select.py)
- [tests/test_edgeql_syntax.py](tests/test_edgeql_syntax.py)

</details>



EdgeQL is the native query language for EdgeDB, providing a powerful type-safe way to interact with databases. This document covers the core concepts, syntax, and features of EdgeQL, including its expressions, operators, and fundamental constructs.

For information about the EdgeQL cast system, see [EdgeQL Cast System](#4.1.2). For details on GROUP operations and link properties, see [GROUP and Link Properties](#4.1.3).

## Overview

EdgeQL is a graph-oriented query language that combines the expressiveness of GraphQL with the robustness of traditional query languages like SQL. It features a rich type system, including scalar types, object types, arrays, tuples, and specialized types like ranges and JSON.

Unlike SQL's table-oriented approach, EdgeQL uses a path-based syntax to traverse links between objects, making it well-suited for complex object graphs.

```mermaid
graph TD
    subgraph "EdgeQL Query Processing"
        Query["EdgeQL Query"]
        Parser["EdgeQL Parser"]
        Compiler["EdgeQL Compiler"]
        IR["Intermediate Representation"]
        PgCompiler["PostgreSQL Compiler"]
        PgSQL["PostgreSQL Query"]
        Results["Query Results"]
    end

    Query --> Parser
    Parser --> Compiler
    Compiler --> IR
    IR --> PgCompiler
    PgCompiler --> PgSQL
    PgSQL --> Results
```

Sources: [tests/test_edgeql_expressions.py](), [tests/test_edgeql_select.py](), [tests/test_edgeql_syntax.py]()

## Syntax and Expressions

### Basic Syntax

EdgeQL statements typically begin with a keyword like `SELECT`, `INSERT`, `UPDATE`, or `DELETE`, followed by an expression. The basic form of a query is:

```
SELECT <expression>;
```

Statements can be terminated with a semicolon, which is required when executing multiple statements.

### Literals

EdgeQL supports various literal types:

| Type | Examples | Notes |
|------|----------|-------|
| Integer | `0`, `1`, `42`, `1_000` | Underscores for readability |
| Float | `3.14`, `2.5e-2`, `1e6` | Scientific notation supported |
| String | `'hello'`, `"world"` | Single or double quotes |
| Boolean | `true`, `false` | Case-insensitive |
| Bytes | `b'binary data'` | Prefixed with `b` |
| BigInt | `123n`, `1_000_000n` | Arbitrary precision, suffix `n` |
| Decimal | `1.23n`, `0.123456789n` | Arbitrary precision, suffix `n` |
| UUID | `uuid_generate_v1mc()` | Function call for generation |
| DateTime | `datetime_current()` | Function call for current time |

Sources: [tests/test_edgeql_expressions.py:134-368](), [tests/test_edgeql_syntax.py:141-542]()

### Operators

EdgeQL provides various operators for different data types:

#### Arithmetic Operators
- Addition: `+`
- Subtraction: `-`
- Multiplication: `*`
- Division: `/`
- Floor Division: `//`
- Modulo: `%`
- Power: `^`

#### Comparison Operators
- Equal: `=`
- Not Equal: `!=`
- Less Than: `<`
- Greater Than: `>`
- Less Than or Equal: `<=`
- Greater Than or Equal: `>=`
- Empty Set Equality: `?=`
- Empty Set Inequality: `?!=`

#### Logical Operators
- AND: `AND`
- OR: `OR`
- NOT: `NOT`

#### Membership Operators
- IN: `IN`
- NOT IN: `NOT IN`

#### String Operators
- String Concatenation: `++`
- LIKE: `LIKE`
- ILIKE: `ILIKE` (case-insensitive LIKE)
- NOT LIKE: `NOT LIKE`
- NOT ILIKE: `NOT ILIKE`

#### Type Operators
- Type Check: `IS`
- Type Exclusion: `IS NOT`

Sources: [tests/test_edgeql_expressions.py:303-525](), [tests/test_edgeql_syntax.py:544-744]()

```mermaid
graph TD
    subgraph "EdgeQL Expression Evaluation"
        Input["Input Expression"]
        Tokenize["Tokenization"]
        Parse["Parsing"]
        TypeCheck["Type Checking"]
        Evaluate["Evaluation"]
        Result["Result"]
    end

    Input --> Tokenize
    Tokenize --> Parse
    Parse --> TypeCheck
    TypeCheck --> Evaluate
    Evaluate --> Result
```

Sources: [tests/test_edgeql_expressions.py](), [edb/edgeql/compiler/casts.py]()

### Path Navigation

EdgeDB's object-oriented data model allows traversing links between objects using dot notation:

```
SELECT User.name;
SELECT User.friends.name;
```

This is one of the key features that distinguish EdgeQL from traditional SQL.

Sources: [tests/test_edgeql_select.py](), [tests/test_edgeql_linkprops.py]()

## Data Types and Type System

EdgeQL has a rich type system with both primitive and complex types.

### Scalar Types

| Type | Description | Example |
|------|-------------|---------|
| `str` | Text string | `'hello'` |
| `int16`, `int32`, `int64` | Integers of various sizes | `42` |
| `float32`, `float64` | Floating-point numbers | `3.14` |
| `decimal` | Arbitrary-precision decimal | `1.23n` |
| `bigint` | Arbitrary-precision integer | `123n` |
| `bool` | Boolean value | `true` |
| `bytes` | Binary data | `b'binary'` |
| `uuid` | Universally unique identifier | `uuid_generate_v4()` |
| `datetime` | Date and time with timezone | `datetime_current()` |
| `cal::local_datetime` | Date and time without timezone | `cal::to_local_datetime('2023-01-01T12:00:00')` |
| `cal::local_date` | Date without time | `cal::to_local_date('2023-01-01')` |
| `cal::local_time` | Time without date | `cal::to_local_time('12:00:00')` |
| `duration` | Time interval | `to_duration(hours:=1)` |
| `json` | JSON data | `to_json('{"key": "value"}')` |

### Collection Types

| Type | Description | Example |
|------|-------------|---------|
| `array<T>` | Array of type T | `[1, 2, 3]` |
| `tuple<T1, T2, ...>` | Tuple of various types | `(1, 'a')` |
| `range<T>` | Range of ordered values | `range(1, 10)` |
| `multirange<T>` | Multiple non-overlapping ranges | `multirange([range(1, 5), range(7, 10)])` |

### Type Casting

EdgeQL uses angle brackets for explicit type casting:

```
SELECT <int64>'42';
SELECT <str>42;
```

Type casting follows a specific set of rules regarding compatibility and potential data loss. The cast system handles conversions between various types, including scalar types, arrays, and complex objects.

Sources: [tests/test_edgeql_casts.py](), [edb/edgeql/compiler/casts.py]()

## Querying with EdgeQL

### SELECT Statements

The basic structure of a SELECT statement:

```
[WITH <with-items>]
SELECT <expression>
[FILTER <filter-condition>]
[ORDER BY <order-expressions>]
[OFFSET <offset>]
[LIMIT <limit>]
[GROUP BY <group-expressions>]
```

Examples:

```
# Simple select
SELECT User;

# Select with property shape
SELECT User {
    name,
    email,
    age
};

# Select with filtering
SELECT User FILTER .age > 18;

# Select with ordering
SELECT User ORDER BY .name ASC;

# Select with pagination
SELECT User OFFSET 10 LIMIT 5;
```

Sources: [tests/test_edgeql_select.py]()

### Computed Properties

EdgeQL allows defining computed properties within a query:

```
SELECT User {
    name,
    email,
    full_name := .first_name ++ ' ' ++ .last_name,
    is_adult := .age >= 18
};
```

Modifiers like `single`, `optional`, `required`, and `multi` can be used to specify cardinality:

```
SELECT Issue {
    number,
    required single owner := .assignee,
    multi tags := .related_tags.name
};
```

Sources: [tests/test_edgeql_select.py:66-682]()

### Filtering and Conditionals

The `FILTER` clause restricts the result set:

```
SELECT User FILTER .age > 21;
```

Conditional expressions with `IF`-`ELSE`:

```
SELECT User {
    name,
    age_group := 'Adult' IF .age >= 18 ELSE 'Minor'
};
```

Sources: [tests/test_edgeql_expressions.py:702-723](), [tests/test_edgeql_filter.py]()

### Aggregation Functions

EdgeQL provides standard aggregation functions:

| Function | Description | Example |
|----------|-------------|---------|
| `count()` | Count items | `SELECT count(User)` |
| `sum()` | Sum values | `SELECT sum(User.age)` |
| `avg()` | Average | `SELECT avg(User.age)` |
| `min()` | Minimum | `SELECT min(User.age)` |
| `max()` | Maximum | `SELECT max(User.age)` |
| `array_agg()` | Aggregate into array | `SELECT array_agg(User.name)` |

Sources: [tests/test_edgeql_functions.py:42-431](), [edb/lib/std/30-arrayfuncs.edgeql]()

```mermaid
graph TD
    subgraph "EdgeQL Query Execution Flow"
        Query["EdgeQL Query"]
        Parse["Parsing"]
        Validate["Validation"]
        
        subgraph "Optimization"
            TypeCheck["Type Checking"]
            CardinalityInference["Cardinality Inference"]
            QueryPlan["Query Plan Generation"]
        end
        
        CodeGen["PostgreSQL Code Generation"]
        Execute["Execution"]
        Format["Result Formatting"]
        Return["Result Returned"]
    end
    
    Query --> Parse
    Parse --> Validate
    Validate --> TypeCheck
    TypeCheck --> CardinalityInference
    CardinalityInference --> QueryPlan
    QueryPlan --> CodeGen
    CodeGen --> Execute
    Execute --> Format
    Format --> Return
```

Sources: [tests/test_edgeql_select.py](), [tests/test_edgeql_expressions.py]()

## Functions and Operators

EdgeQL includes a comprehensive standard library of functions and operators.

### String Functions

| Function | Description | Example |
|----------|-------------|---------|
| `len()` | String length | `SELECT len('hello')` |
| `contains()` | Contains substring | `SELECT contains('hello', 'll')` |
| `find()` | Find substring | `SELECT find('hello', 'll')` |
| `re_match()` | Regex match | `SELECT re_match('pattern', str)` |
| `re_test()` | Regex test | `SELECT re_test('pattern', str)` |
| `str_lower()` | Lowercase | `SELECT str_lower('Hello')` |
| `str_upper()` | Uppercase | `SELECT str_upper('hello')` |

Sources: [edb/lib/std/30-strfuncs.edgeql]()

### Numeric Functions

| Function | Description | Example |
|----------|-------------|---------|
| `abs()` | Absolute value | `SELECT abs(-42)` |
| `round()` | Round number | `SELECT round(3.14159, 2)` |
| `ceil()` | Ceiling | `SELECT ceil(3.14)` |
| `floor()` | Floor | `SELECT floor(3.14)` |
| `random()` | Random number | `SELECT random()` |

Sources: [edb/lib/std/25-numoperators.edgeql]()

### Date/Time Functions

| Function | Description | Example |
|----------|-------------|---------|
| `datetime_current()` | Current datetime | `SELECT datetime_current()` |
| `datetime_of_statement()` | Statement start time | `SELECT datetime_of_statement()` |
| `datetime_get()` | Get datetime component | `SELECT datetime_get(dt, 'year')` |
| `to_datetime()` | Create datetime | `SELECT to_datetime('2023-01-01T12:00:00Z')` |
| `to_duration()` | Create duration | `SELECT to_duration(hours:=1, minutes:=30)` |

Sources: [edb/lib/std/30-datetimefuncs.edgeql](), [edb/lib/cal.edgeql]()

### JSON Functions

| Function | Description | Example |
|----------|-------------|---------|
| `to_json()` | Convert to JSON | `SELECT to_json('{"key": "value"}')` |
| `json_get()` | Get JSON value by path | `SELECT json_get(json, 'key')` |
| `json_array_unpack()` | Unpack JSON array | `SELECT json_array_unpack(json)` |
| `json_object_unpack()` | Unpack JSON object | `SELECT json_object_unpack(json)` |
| `json_typeof()` | Get JSON value type | `SELECT json_typeof(json)` |

Sources: [edb/lib/std/30-jsonfuncs.edgeql](), [tests/test_edgeql_json.py]()

### Array Functions

| Function | Description | Example |
|----------|-------------|---------|
| `array_agg()` | Aggregate into array | `SELECT array_agg(User.name)` |
| `array_unpack()` | Unpack array elements | `SELECT array_unpack([1, 2, 3])` |
| `array_get()` | Get array element | `SELECT array_get([1, 2, 3], 0)` |
| `len()` | Array length | `SELECT len([1, 2, 3])` |
| `contains()` | Element in array | `SELECT contains([1, 2, 3], 2)` |

Sources: [edb/lib/std/30-arrayfuncs.edgeql](), [tests/test_edgeql_functions.py:90-431]()

### User-Defined Functions

EdgeQL allows defining custom functions:

```
CREATE FUNCTION add(a: int64, b: int64) -> int64 {
    USING (
        SELECT a + b
    );
};
```

Functions can have positional, variadic, and named-only parameters, with support for default values:

```
CREATE FUNCTION greeting(
    name: str,
    VARIADIC titles: str,
    NAMED ONLY prefix: str = 'Hello'
) -> str {
    USING (
        SELECT prefix ++ ' ' ++ name ++ ' ' ++ array_join(array_agg(titles), ', ')
    );
};
```

Sources: [tests/test_edgeql_calls.py]()

## Advanced Features

### Link Properties

EdgeQL supports properties on links between objects. These are accessed with the `@` symbol:

```
SELECT User {
    name,
    friends: {
        name,
        @friendship_year,
        @friendship_type
    }
};
```

Link properties allow attaching metadata to relationships between objects, a powerful feature for modeling complex domains.

Sources: [tests/test_edgeql_linkprops.py]()

### GROUP Operations

The GROUP statement allows grouping data and aggregating results:

```
SELECT (
    GROUP Issue BY .status
) {
    key: {status},
    count := count(.elements)
};
```

GROUP can be used with various grouping sets (CUBE, ROLLUP) for complex aggregations:

```
GROUP Card
USING nowners := count(.owners)
BY CUBE (.element, nowners)
```

Sources: [tests/test_edgeql_group.py]()

### Empty Sets and Optional Handling

EdgeQL has a consistent approach to handling empty sets:

- The `?=` and `?!=` operators check for equality considering empty sets
- The `??` coalescing operator provides default values for empty sets
- The `OPTIONAL` and `REQUIRED` type modifiers control cardinality

Sources: [tests/test_edgeql_expressions.py:634-682]()

### JSON Integration

EdgeQL has strong JSON support, allowing for seamless conversion between EdgeDB types and JSON:

```
SELECT <json>[1, 2, 3];
SELECT <array<int64>>to_json('[1, 2, 3]');
```

This makes it easy to interface with JSON-based APIs and systems.

Sources: [tests/test_edgeql_json.py](), [edb/lib/std/30-jsonfuncs.edgeql]()

## Conclusion

EdgeQL provides a powerful, type-safe query language for EdgeDB, combining the graph traversal capabilities of languages like GraphQL with the expressiveness and robustness of SQL. Its rich type system, functional approach, and support for complex data relationships make it well-suited for modern applications with complex data models.

---

# Page: EdgeQL Syntax and Expressions

# EdgeQL Syntax and Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [edb/edgeql-parser/Cargo.toml](edb/edgeql-parser/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-derive/Cargo.toml](edb/edgeql-parser/edgeql-parser-derive/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-python/Cargo.toml](edb/edgeql-parser/edgeql-parser-python/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-python/src/pynormalize.rs](edb/edgeql-parser/edgeql-parser-python/src/pynormalize.rs)
- [edb/edgeql-parser/src/hash.rs](edb/edgeql-parser/src/hash.rs)
- [edb/edgeql-parser/src/keywords.rs](edb/edgeql-parser/src/keywords.rs)
- [edb/edgeql-parser/src/lib.rs](edb/edgeql-parser/src/lib.rs)
- [edb/edgeql-parser/src/preparser.rs](edb/edgeql-parser/src/preparser.rs)
- [edb/edgeql-parser/src/schema_file.rs](edb/edgeql-parser/src/schema_file.rs)
- [edb/edgeql-parser/src/tokenizer.rs](edb/edgeql-parser/src/tokenizer.rs)
- [edb/edgeql-parser/tests/preparser.rs](edb/edgeql-parser/tests/preparser.rs)
- [edb/edgeql-parser/tests/tokenizer.rs](edb/edgeql-parser/tests/tokenizer.rs)
- [edb/edgeql/parser/grammar/keywords.py](edb/edgeql/parser/grammar/keywords.py)
- [edb/edgeql/parser/grammar/statements.py](edb/edgeql/parser/grammar/statements.py)
- [edb/graphql-rewrite/Cargo.toml](edb/graphql-rewrite/Cargo.toml)
- [edb/graphql-rewrite/src/lib.rs](edb/graphql-rewrite/src/lib.rs)
- [edb/server/compiler/status.py](edb/server/compiler/status.py)
- [tests/test_edgeql_expressions.py](tests/test_edgeql_expressions.py)
- [tests/test_edgeql_functions.py](tests/test_edgeql_functions.py)
- [tests/test_edgeql_select.py](tests/test_edgeql_select.py)
- [tests/test_edgeql_syntax.py](tests/test_edgeql_syntax.py)

</details>



This document provides a comprehensive guide to the syntax and expression system in EdgeQL, EdgeDB's primary query language. It covers the lexical structure, literals, operators, and expressions used in EdgeQL. For information about the EdgeQL cast system, see [EdgeQL Cast System](#4.1.2), and for information about GROUP operations and link properties, see [GROUP and Link Properties](#4.1.3).

## 1. Lexical Structure

EdgeQL's lexical structure defines how the language tokenizes input text into meaningful elements that can be parsed into expressions and statements.

### 1.1. Tokens

EdgeQL code is broken down into tokens by the tokenizer. The main token types include:

- **Keywords**: Reserved words with special meaning (e.g., `SELECT`, `INSERT`, `WITH`)
- **Identifiers**: Names of objects, properties, variables, etc.
- **Literals**: Constant values like numbers, strings, etc.
- **Operators**: Symbols that perform operations (+, -, *, /, etc.)
- **Punctuation**: Special characters that define structure (parentheses, braces, etc.)

```mermaid
graph TD
    subgraph "Token Types"
        A["Tokens"] --> B["Keywords"]
        A --> C["Identifiers"]
        A --> D["Literals"]
        A --> E["Operators"]
        A --> F["Punctuation"]
        
        B --> B1["Reserved"]
        B --> B2["Unreserved"]
        B --> B3["Future Reserved"]
        B --> B4["Partial Reserved"]
        
        D --> D1["Numeric Literals"]
        D --> D2["String Literals"]
        D --> D3["Boolean Literals"]
        D --> D4["Special Literals"]
        
        D1 --> D1a["Integer (1, 42)"]
        D1 --> D1b["Float (3.14, 1e10)"]
        D1 --> D1c["Decimal (1.5n)"]
        D1 --> D1d["BigInt (1000n)"]
    end
```

Sources: [edb/edgeql-parser/src/tokenizer.rs:1-167](). [edb/edgeql-parser/src/keywords.rs:1-151](), [tests/test_edgeql_syntax.py:46-50]().

### 1.2. Identifiers

Identifiers in EdgeQL are used to name objects, properties, variables, and other elements. They follow these rules:

- Can contain letters, numbers, and underscores
- Must start with a letter or underscore
- Cannot start with double underscores (`__`) 
- Reserved keywords can be used as identifiers when quoted with backticks

EdgeQL supports three types of identifiers:
- **Regular identifiers**: `name`, `user_id`, `_temp`
- **Quoted identifiers**: `` `select` ``, `` `with` `` (for reserved keywords)
- **Qualified identifiers**: `schema::Type`, `std::str`

Sources: [tests/test_edgeql_syntax.py:57-72](), [edb/edgeql-parser/src/tokenizer.rs:387-419]().

### 1.3. Keywords

EdgeQL's keywords are divided into several categories:

| Keyword Type | Description | Examples |
|--------------|-------------|----------|
| Reserved | Cannot be used as identifiers without backticks | `SELECT`, `INSERT`, `DELETE`, `WITH` |
| Unreserved | Can be used as identifiers | `ALIAS`, `ALL`, `ABSTRACT` |
| Future Reserved | Reserved for future use | `BEGIN`, `CASE`, `EXPLAIN` |
| Partial Reserved | Special meaning in specific contexts | `EXCEPT`, `INTERSECT`, `UNION` |

Sources: [edb/edgeql-parser/src/keywords.rs:3-240]().

### 1.4. Comments

EdgeQL supports single-line comments, which start with `#` and continue until the end of the line:

```
# This is a comment
SELECT 1 + 1;  # This is also a comment
```

Sources: [edb/edgeql-parser/src/preparser.rs:98-108](), [tests/test_edgeql_syntax.py:47-55]().

## 2. Literals and Constants

Literals are fixed values expressed directly in the code.

### 2.1. Numeric Literals

EdgeQL supports several numeric types:

| Type | Syntax | Examples | Notes |
|------|--------|----------|-------|
| Integer | `1`, `42`, `-10` | `1`, `9223372036854775807` | 64-bit signed integers |
| Float | `1.0`, `3.14`, `1e10` | `3.5432`, `3.5432e20` | 64-bit IEEE 754 binary floating-point |
| Decimal | `1.0n`, `3.14n` | `35400000000000.32n` | Arbitrary precision decimal |
| BigInt | `1n`, `42n` | `40000000000000000000000000n` | Arbitrary precision integer |

Numbers can include underscores for readability: `1_000_000`, `3.141_592`.

Sources: [tests/test_edgeql_expressions.py:46-150](), [tests/test_edgeql_syntax.py:141-149](), [tests/test_edgeql_syntax.py:177-202]().

### 2.2. String Literals

EdgeQL supports various string literal formats:

| Type | Syntax | Example | 
|------|--------|---------|
| Single-quoted | `'text'` | `'Hello, world!'` |
| Double-quoted | `"text"` | `"Hello, world!"` |
| Raw strings | `r'text'`, `r"text"` | `r'\n\d'` (doesn't interpret escapes) |
| Dollar-quoted | `$$text$$` | `$$Hello "world"!$$` |
| Named dollar-quoted | `$name$text$name$` | `$tag$Hello "world"!$tag$` |
| Byte strings | `b'text'`, `b"text"` | `b'Hello\x00'` |

Strings support escape sequences:
- `\n`, `\t`, `\r` - newline, tab, carriage return
- `\xHH` - hex byte
- `\uHHHH` - Unicode character
- `\UHHHHHHHH` - Unicode character

Sources: [tests/test_edgeql_syntax.py:151-170](), [tests/test_edgeql_syntax.py:203-309](), [edb/edgeql-parser/src/tokenizer.rs:386-522]().

### 2.3. Boolean Literals

EdgeQL has two boolean literals:
- `true` - represents the boolean value true
- `false` - represents the boolean value false

Boolean literals are case-insensitive, so `TRUE`, `True`, and `true` are equivalent.

Sources: [tests/test_edgeql_syntax.py:204-208](), [tests/test_edgeql_expressions.py:44-45]().

### 2.4. Special Constants

EdgeQL includes several special constants:

- **Empty sets**: `<type>{}` represents an empty set of a specific type, e.g., `<int64>{}`, `<str>{}`.
- **Parameters**: `$name` or `$0` represents a query parameter.
- **Optional parameters**: `<OPTIONAL type>$name` represents an optional parameter.
- **Required parameters**: `<REQUIRED type>$name` represents a required parameter.

Sources: [tests/test_edgeql_expressions.py:191-230](), [tests/test_edgeql_expressions.py:1031-1107]().

## 3. Operators

EdgeQL provides a rich set of operators for various operations.

### 3.1. Arithmetic Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `+` | Addition | `2 + 3` → `5` |
| `-` | Subtraction | `5 - 2` → `3` |
| `*` | Multiplication | `2 * 3` → `6` |
| `/` | Division | `6 / 2` → `3` |
| `//` | Floor division | `5 // 2` → `2` |
| `%` | Modulo | `5 % 2` → `1` |
| `^` | Power | `2 ^ 3` → `8` |

Sources: [tests/test_edgeql_expressions.py:303-347](), [tests/test_edgeql_expressions.py:411-465](), [tests/test_edgeql_syntax.py:605-624]().

### 3.2. String Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `++` | String concatenation | `'foo' ++ 'bar'` → `'foobar'` |
| `LIKE` | Pattern matching | `User.name LIKE 'A%'` |
| `ILIKE` | Case-insensitive pattern matching | `User.name ILIKE 'a%'` |

Sources: [tests/test_edgeql_expressions.py:558-564](), [tests/test_edgeql_select.py:793-927]().

### 3.3. Comparison Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `=` | Equal | `2 = 2` → `true` |
| `!=` | Not equal | `2 != 3` → `true` |
| `>` | Greater than | `3 > 2` → `true` |
| `<` | Less than | `2 < 3` → `true` |
| `>=` | Greater than or equal | `3 >= 3` → `true` |
| `<=` | Less than or equal | `2 <= 2` → `true` |
| `?=` | Equivalence (equals or both empty) | `<int64>{} ?= <int64>{}` → `true` |
| `?!=` | Non-equivalence | `1 ?!= <int64>{}` → `true` |

Sources: [tests/test_edgeql_expressions.py:428-456](), [tests/test_edgeql_expressions.py:642-681](), [tests/test_edgeql_syntax.py:626-637]().

### 3.4. Logical Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `AND` | Logical AND | `true AND false` → `false` |
| `OR` | Logical OR | `true OR false` → `true` |
| `NOT` | Logical NOT | `NOT false` → `true` |

Sources: [tests/test_edgeql_expressions.py:588-603](), [tests/test_edgeql_syntax.py:626-637]().

### 3.5. Membership and Type Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `IN` | Set membership | `1 IN {1, 2, 3}` → `true` |
| `NOT IN` | Set non-membership | `4 NOT IN {1, 2, 3}` → `true` |
| `IS` | Type check | `User IS SystemUser` → `true/false` |
| `IS NOT` | Negated type check | `User IS NOT SystemUser` → `true/false` |

Sources: [tests/test_edgeql_expressions.py:683-797](), [tests/test_edgeql_syntax.py:638-645]().

### 3.6. Operator Precedence

```mermaid
graph TB
    subgraph "Operator Precedence (Highest to Lowest)"
        A["1. Parentheses, brackets ()[]"]
        B["2. Path navigation (.)"]
        C["3. Cast operators &lt;type&gt;"]
        D["4. Unary operators (+, -, NOT)"]
        E["5. Exponentiation (^)"]
        F["6. Multiplicative operators (*, /, //, %)"]
        G["7. Additive operators (+, -)"]
        H["8. String concatenation (++)"]
        I["9. Comparison operators (=, !=, <, >, etc.)"]
        J["10. IS, IS NOT operators"]
        K["11. IN, NOT IN operators"]
        L["12. AND operator"]
        M["13. OR operator"]
        N["14. IF-THEN-ELSE expressions"]
        A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L --> M --> N
    end
```

Sources: [tests/test_edgeql_expressions.py:458-525](), [tests/test_edgeql_syntax.py:626-743]().

## 4. Expressions

EdgeQL expressions combine literals, operators, and identifiers to compute values.

### 4.1. Path Expressions

Path expressions navigate between objects using the dot (`.`) operator:

```
User.name         # Access the 'name' property of User
User.friends.name # Access the 'name' property of User's friends
```

For backlinks (accessing objects that link to the current object), use the `.<` operator:

```
User.<owner       # All objects that link to User via 'owner'
```

Sources: [tests/test_edgeql_select.py:37-64](), [tests/test_edgeql_syntax.py:169-194]().

### 4.2. Set Expressions

EdgeQL treats query results as sets. Set expressions include:

- **Set literals**: `{1, 2, 3}` or `{'a', 'b', 'c'}`
- **Empty sets**: `<int64>{}` or `<str>{}`
- **Array expressions**: `[1, 2, 3]`
- **Array indexing**: `array[index]`
- **Array slicing**: `array[start:end]`

Sources: [tests/test_edgeql_expressions.py:191-263](), [tests/test_edgeql_syntax.py:892-895]().

### 4.3. Conditional Expressions

Conditional expressions use the `IF-THEN-ELSE` construct:

```
SELECT 42 IF condition ELSE 24
```

This can be nested for multiple conditions:

```
SELECT 
    42 IF condition1 ELSE
    43 IF condition2 ELSE
    44
```

Sources: [tests/test_edgeql_expressions.py:702-744](), [tests/test_edgeql_syntax.py:702-726]().

### 4.4. Query Expressions

The main query expression is `SELECT`, which retrieves data:

```
SELECT User {
    name,
    email,
    age
}
FILTER User.age > 18
ORDER BY User.name
```

Other query expressions include:
- `INSERT` - Creates new data
- `UPDATE` - Modifies existing data
- `DELETE` - Removes data

Sources: [tests/test_edgeql_select.py:37-762](), [edb/server/compiler/status.py:177-197]().

### 4.5. Computed Expressions

EdgeQL allows computed properties in shape expressions:

```
SELECT User {
    name,
    email,
    full_year_age := .age + 1
}
```

Modifiers for computed expressions:
- `single` - Ensures property is a singleton
- `multi` - Ensures property is a set
- `required` - Ensures property is not empty

Sources: [tests/test_edgeql_select.py:66-639]().

## 5. Expression Processing Flow

The following diagram illustrates how EdgeQL expressions are processed from text to executable form:

```mermaid
flowchart TB
    subgraph "EdgeQL Expression Processing"
        Input["EdgeQL Query Text"] --> Tokenizer["Tokenizer"]
        Tokenizer --> Tokens["Token Stream"]
        Tokens --> Parser["Parser"]
        Parser --> AST["Abstract Syntax Tree"]
        AST --> Compiler["Compiler"]
        Compiler --> IR["Intermediate Representation"]
        IR --> PgSQL["PostgreSQL Query"]
    end
```

Sources: [edb/edgeql-parser/src/tokenizer.rs:173-311](), [edb/edgeql-parser/src/lib.rs:1-12]().

## 6. Statement Structure

EdgeQL statements follow a predictable structure and have clear termination rules.

### 6.1. Statement Termination

Statements in EdgeQL are terminated with a semicolon (`;`). Multiple statements can be separated by semicolons:

```
SELECT 1;
SELECT 2;
```

The semicolon can be omitted for the last statement in a block or script.

Sources: [tests/test_edgeql_syntax.py:81-99](), [edb/edgeql-parser/src/preparser.rs:1-30]().

### 6.2. Blocks and Scope

EdgeQL uses braces `{}` to define blocks and scopes:

```
WITH
    x := {1, 2, 3}
SELECT x;
```

Blocks can be nested to create complex expressions and control flow.

Sources: [edb/edgeql-parser/src/schema_file.rs:49-80](), [tests/test_edgeql_select.py:166-258]().

## Summary

EdgeQL's syntax and expression system provides a rich, flexible language for querying and manipulating data in EdgeDB. Its expression-oriented nature allows for concise, powerful queries that can handle complex data relationships.

---

# Page: EdgeQL Cast System

# EdgeQL Cast System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/edgeql/compiler/casts.py](edb/edgeql/compiler/casts.py)
- [edb/lib/cal.edgeql](edb/lib/cal.edgeql)
- [edb/lib/std/20-genericfuncs.edgeql](edb/lib/std/20-genericfuncs.edgeql)
- [edb/lib/std/25-booloperators.edgeql](edb/lib/std/25-booloperators.edgeql)
- [edb/lib/std/25-numoperators.edgeql](edb/lib/std/25-numoperators.edgeql)
- [edb/lib/std/30-arrayfuncs.edgeql](edb/lib/std/30-arrayfuncs.edgeql)
- [edb/lib/std/30-bytesfuncs.edgeql](edb/lib/std/30-bytesfuncs.edgeql)
- [edb/lib/std/30-datetimefuncs.edgeql](edb/lib/std/30-datetimefuncs.edgeql)
- [edb/lib/std/30-jsonfuncs.edgeql](edb/lib/std/30-jsonfuncs.edgeql)
- [edb/lib/std/30-strfuncs.edgeql](edb/lib/std/30-strfuncs.edgeql)
- [edb/lib/std/30-uuidfuncs.edgeql](edb/lib/std/30-uuidfuncs.edgeql)
- [edb/lib/std/31-rangefuncs.edgeql](edb/lib/std/31-rangefuncs.edgeql)
- [edb/lib/std/70-converters.edgeql](edb/lib/std/70-converters.edgeql)
- [edb/server/compiler/errormech.py](edb/server/compiler/errormech.py)
- [edb/server/pgcon/errors.py](edb/server/pgcon/errors.py)
- [tests/test_edgeql_calls.py](tests/test_edgeql_calls.py)
- [tests/test_edgeql_casts.py](tests/test_edgeql_casts.py)
- [tests/test_edgeql_json.py](tests/test_edgeql_json.py)

</details>



The EdgeQL Cast System is responsible for converting values between different types in EdgeDB. This document explains how type casting works in EdgeQL, including the architecture, various casting mechanisms, and implementation details. For information about the EdgeQL expression system in general, see [EdgeQL Syntax and Expressions](#4.1.1).

## Overview

EdgeDB's cast system enables conversion between compatible data types using the `<type>value` syntax. The cast system implements both explicit user-requested type conversions and implicit conversions needed during query processing.

Key characteristics of the EdgeQL cast system:

- Type safety: Prevents invalid conversions between incompatible types
- Symmetry: Many casts are symmetric (if X can be cast to Y, Y can often be cast to X)
- Lossless vs. lossy casts: Some conversions are lossless (preserve all information), while others may lose precision
- Special handling for composite types (arrays, tuples) and JSON

Sources: [edb/edgeql/compiler/casts.py:19-67](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:19-67)

## Cast System Architecture

The cast system is integrated into the EdgeQL compiler infrastructure and works alongside the query processing pipeline. When a cast expression is encountered, the compiler resolves the appropriate cast implementation based on the source and target types.

```mermaid
flowchart TD
    subgraph "EdgeQL Query"
        CastExpr["Cast Expression <target_type>expr"]
    end
    
    subgraph "Compiler"
        TypeCheck["Type Checker"]
        CastResolver["Cast Resolver"]
        IRGen["IR Generator"]
    end
    
    subgraph "Backend"
        PGCodeGen["PostgreSQL Code Generation"]
        SQLCast["SQL CAST"]
        SQLFunc["SQL Function Call"]
    end
    
    CastExpr --> TypeCheck
    TypeCheck --> CastResolver
    CastResolver -- "Find appropriate cast" --> IRGen
    IRGen -- "Generate IR with TypeCast node" --> PGCodeGen
    PGCodeGen --> SQLCast
    PGCodeGen --> SQLFunc
```

Sources: [edb/edgeql/compiler/casts.py:67-174](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:67-174)

## Types of Casts

### Inheritance Casts

When the source and target types have an inheritance relationship, EdgeDB can perform an inheritance cast. These casts are generally simpler and more efficient.

```mermaid
flowchart TD
    subgraph "Inheritance Cast Examples"
        int16["int16"] --> int32["int32"]
        int32 --> int64["int64"]
        float32["float32"] --> float64["float64"]
        array_int16["array<int16>"] --> array_int32["array<int32>"]
    end
```

The implementation uses the `_inheritance_cast_to_ir` function which generates an IR representation for the cast operation. These casts typically use direct SQL casting in the backend.

Sources: [edb/edgeql/compiler/casts.py:256-274](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:256-274), [edb/edgeql/compiler/casts.py:460-484](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:460-484)

### Explicit Casts

Explicit casts are explicitly defined conversions between types that aren't in an inheritance relationship. These are registered in the schema and found using polymorphic resolution.

```mermaid
flowchart TD
    subgraph "Explicit Cast Examples"
        str["str"] --> int64["int64"]
        int64 --> str
        str --> bool["bool"]
        bool --> str
        json["json"] --> array["array<anytype>"]
    end
```

Explicit casts use the `_compile_cast` function and require a matching `Cast` object in the schema.

Sources: [edb/edgeql/compiler/casts.py:408-430](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:408-430), [edb/edgeql/compiler/casts.py:593-637](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:593-637)

### Special Case Casts

Several special case casts have custom handling:

1. **JSON Casts** - JSON can be cast to and from various types with special handling
2. **Array Casts** - Require element-wise casting for each array element
3. **Tuple Casts** - Need to handle each tuple element separately
4. **Range/MultiRange Casts** - Special considerations for range types

```mermaid
flowchart TD
    subgraph "Special Casts"
        json["json"] --> tuple["tuple<...>"]
        json --> array["array<...>"]
        json --> range["range<...>"]
        array_a["array<typeA>"] --> array_b["array<typeB>"]
    end
```

Sources: [edb/edgeql/compiler/casts.py:175-255](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:175-255), [edb/edgeql/compiler/casts.py:275-372](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:275-372)

## Cast Resolution Process

When a cast is requested, the system follows these steps to resolve it:

1. Check for trivial cases (casting to the same type, empty sets)
2. Handle special cases (UUID to object types, array literals, etc.)
3. Check for inheritance relationship (supertype or subtype)
4. Look for explicit cast definitions
5. Generate appropriate IR for the cast

```mermaid
flowchart TD
    Start["Cast Request: <target>value"] --> SameType{"Same Type?"}
    SameType -- "Yes" --> NoOp["Return original value"]
    SameType -- "No" --> EmptySet{"Empty Set?"}
    EmptySet -- "Yes" --> EmptyTarget["New empty set of target type"]
    EmptySet -- "No" --> Special{"Special Case?"}
    Special -- "Yes" --> SpecialCast["Handle special case"]
    Special -- "No" --> Inheritance{"Inheritance Relationship?"}
    Inheritance -- "Yes" --> InheritanceCast["Inheritance cast"]
    Inheritance -- "No" --> ExplicitCast{"Explicit Cast Available?"}
    ExplicitCast -- "Yes" --> CompileCast["Compile explicit cast"]
    ExplicitCast -- "No" --> Error["Error: Cannot cast"]
```

The cast resolution process is primarily implemented in the `compile_cast` function, with support from helpers like `_find_cast` for finding explicit casts.

Sources: [edb/edgeql/compiler/casts.py:67-150](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:67-150), [edb/edgeql/compiler/casts.py:593-637](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:593-637)

## Cast Registry and Polymorphic Resolution

EdgeQL uses a polymorphic resolution system to find the appropriate cast when multiple options exist. This is similar to function overload resolution.

```mermaid
classDiagram
    class Cast {
        from_type: Type
        to_type: Type
        sql_function: Optional[str]
        sql_cast: bool
        sql_expr: bool
    }
    
    class CastCallableWrapper {
        cast: Cast
        has_inlined_defaults()
        get_params()
        get_return_type()
        get_return_typemod()
    }
    
    class ParameterDesc {
        num: int
        name: str
        type: Type
        typemod: TypeModifier
        kind: ParameterKind
    }
    
    Cast -- CastCallableWrapper
    CastCallableWrapper -- ParameterDesc
```

The `CastCallableWrapper` adapts casts to the function-like interface expected by the polymorphic resolution system, allowing cast resolution to reuse the function resolution machinery.

Sources: [edb/edgeql/compiler/casts.py:486-592](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:486-592)

## Cast Behavior and Semantics

### Idempotence

Casting a value to its own type is idempotent (has no effect):

```edgeql
SELECT <int64><int64>42 = 42;  # true
```

Sources: [tests/test_edgeql_casts.py:194-301](https://github.com/geldata/gel/blob/master/tests/test_edgeql_casts.py:194-301)

### Lossless vs. Lossy Casts

Some casts preserve all information, while others may lose precision:

| Source Type | Target Type | Lossless? | Notes |
|-------------|-------------|-----------|-------|
| `int16` | `int32` | Yes | Smaller integer to larger |
| `int64` | `int32` | No | Potential overflow |
| `float64` | `int64` | No | Loses fractional part |
| Any scalar | `str` | Yes | String representation |
| `str` | Any scalar | Conditional | Only if string follows required format |

Sources: [tests/test_edgeql_casts.py:30-48](https://github.com/geldata/gel/blob/master/tests/test_edgeql_casts.py:30-48)

### Special Case: JSON Casting

JSON casting has particularly complex rules due to the flexible nature of JSON:

1. Casting FROM JSON to other types:
   - Can cast to scalars if JSON value has appropriate type
   - Can cast to arrays and tuples with recursive casting of elements
   - NULL JSON value becomes empty set in target type

2. Casting TO JSON:
   - All scalar types can be represented in JSON
   - Composite types (arrays, tuples) become JSON arrays/objects
   - Objects can be cast to JSON with their full shape

```mermaid
flowchart TD
    subgraph "JSON Casting"
        json_to_scalar["json -> scalar"]
        json_to_array["json -> array<T>"]
        json_to_tuple["json -> tuple<T1, T2, ...>"]
        
        scalar_to_json["scalar -> json"]
        array_to_json["array<T> -> json"]
        tuple_to_json["tuple<T1, T2, ...> -> json"]
        object_to_json["object -> json"]
    end
    
    json_to_scalar --> ValidateType["Validate JSON type"]
    json_to_array --> ArrayConversion["Convert JSON array elements"]
    json_to_tuple --> ExtractFields["Extract JSON object fields"]
    
    scalar_to_json --> SimpleConversion["Simple JSON conversion"]
    array_to_json --> ConvertElements["Convert array elements to JSON"]
    tuple_to_json --> CreateJSONObject["Create JSON object"]
    object_to_json --> Serialize["Serialize object shape"]
```

Sources: [edb/edgeql/compiler/casts.py:275-347](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:275-347), [edb/lib/std/30-jsonfuncs.edgeql:289-473](https://github.com/geldata/gel/blob/master/edb/lib/std/30-jsonfuncs.edgeql:289-473), [tests/test_edgeql_json.py:38-147](https://github.com/geldata/gel/blob/master/tests/test_edgeql_json.py:38-147)

## Error Handling

The cast system includes detailed error handling to provide meaningful feedback when casts fail:

1. Incompatible types: When no cast exists between source and target types
2. Invalid values: When the value isn't valid for the target type
3. Out of range errors: When numeric values exceed the target type's range
4. Format errors: When string values don't match expected format

Error messages provide context about what went wrong and sometimes hints on how to fix the issue.

```mermaid
flowchart TD
    CastAttempt["Cast Attempt"] --> ValidCast{"Valid Cast?"}
    ValidCast -- "No" --> IncompatibleTypes["Error: Cannot cast between types"]
    ValidCast -- "Yes" --> ValidValue{"Valid Value?"}
    ValidValue -- "No" --> InvalidValue["Error: Invalid value for target type"]
    ValidValue -- "Yes" --> InRange{"In Range?"}
    InRange -- "No" --> RangeError["Error: Value out of range"]
    InRange -- "Yes" --> Success["Successful Cast"]
```

Sources: [edb/edgeql/compiler/casts.py:408-430](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:408-430), [edb/server/compiler/errormech.py:432-540](https://github.com/geldata/gel/blob/master/edb/server/compiler/errormech.py:432-540)

## Implementation Details

### IR Generation

Cast operations generate `TypeCast` nodes in the IR (Intermediate Representation):

```mermaid
classDiagram
    class TypeCast {
        expr: Set
        from_type: TypeRef
        to_type: TypeRef
        cardinality_mod: Optional[CardinalityModifier]
        cast_name: Optional[str]
        sql_function: Optional[str]
        sql_cast: bool
        sql_expr: bool
    }
```

This IR node is later compiled to SQL expressions, either as SQL CAST operations or function calls, depending on the cast definition.

Sources: [edb/edgeql/compiler/casts.py:431-459](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:431-459)

### Cast Registration in Schema

Casts are registered in the schema using `CREATE CAST` declarations. These definitions specify:

1. Source and target types
2. Implementation method (SQL function, SQL cast, or custom SQL expression)
3. Volatility (whether the cast gives the same result for the same input)
4. Additional properties like return value handling

For example, the cast from `array<anytype>` to `json` is defined in the standard library:

```edgeql
CREATE CAST FROM array<anytype> TO std::json {
    SET volatility := 'Stable';
    USING SQL FUNCTION 'to_jsonb';
};
```

Sources: [edb/lib/std/30-jsonfuncs.edgeql:289-304](https://github.com/geldata/gel/blob/master/edb/lib/std/30-jsonfuncs.edgeql:289-304)

## Conclusion

The EdgeQL Cast System provides a robust framework for type conversions in EdgeDB queries. It balances type safety with flexibility, offering explicit casting capabilities while preventing unsafe conversions. The system intelligently handles complex cases like JSON, arrays, and tuples, and provides clear error messages when casts cannot be performed.

Understanding the cast system is essential for writing effective EdgeQL queries, especially when working with heterogeneous data or when precise type control is required.

---

# Page: GROUP and Link Properties

# GROUP and Link Properties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_edgeql_filter.py](tests/test_edgeql_filter.py)
- [tests/test_edgeql_group.py](tests/test_edgeql_group.py)
- [tests/test_edgeql_linkatoms.py](tests/test_edgeql_linkatoms.py)
- [tests/test_edgeql_linkprops.py](tests/test_edgeql_linkprops.py)

</details>



This page documents two powerful features of EdgeQL: the GROUP operation and Link Properties. These features are essential for advanced data modeling and querying in EdgeDB.

## 1. Overview

EdgeDB provides the GROUP operation for organizing query results into groups based on specific criteria, similar to SQL's GROUP BY. Link Properties enable you to attach metadata to relationships between objects, enhancing the expressiveness of your data model.

## 2. GROUP Operation

The GROUP operation aggregates data based on specified grouping keys, allowing for efficient data analysis and summarization.

### 2.1 Basic Syntax

```
GROUP <set> BY <expression>
```

This syntax groups elements of a set by one or more expressions. The result of a GROUP operation has a consistent structure containing:

- `key` - Contains the grouping key values
- `elements` - Contains the grouped elements
- `grouping` - (For advanced grouping) Indicates which fields were used for grouping

```mermaid
flowchart TD
    subgraph "GROUP Operation Result Structure"
        G["GroupResult"]
        K["key"] --> G
        E["elements"] --> G
        GP["grouping?"] --> G
    end
```

Sources: [tests/test_edgeql_group.py:27-104]()

### 2.2 Basic Examples

#### Simple Grouping

```edgeql
GROUP cards::Card {name} BY .element
```

This groups cards by their element (e.g., Water, Fire, Earth, Air) and includes the card name in the result.

#### Using GROUP in a SELECT

```edgeql
SELECT (GROUP cards::Card {name} BY .element)
```

When used within a SELECT statement, the GROUP operation becomes an expression that can be further processed.

Sources: [tests/test_edgeql_group.py:45-103]()

### 2.3 Processing GROUP Results

The result of a GROUP operation can be processed to extract useful information:

```mermaid
flowchart LR
    subgraph "GROUP Results Processing Flow"
        G["GROUP Operation"] --> R["Result Set"]
        R --> S["SELECT Fields"]
        R --> F["Filter"]
        R --> A["Aggregation"]
        R --> O["Order"]
    end
```

#### Selecting Specific Values

```edgeql
SELECT (GROUP Card BY .element) {
    element := .key.element,
    cnt := count(.elements),
}
```

This extracts the element name and counts the number of cards in each group.

#### Filtering GROUP Results

```edgeql
SELECT (GROUP Card BY .element) {
    element := .key.element,
    cnt := count(.elements),
} FILTER .element != 'Water';
```

You can filter group results just like any other query result.

Sources: [tests/test_edgeql_group.py:173-221]()

### 2.4 FOR Loops with GROUP

GROUP results can be iterated over using FOR loops:

```edgeql
FOR g IN (GROUP Card BY .element) UNION (
    element := g.key.element,
    cnt := count(g.elements),
)
```

This pattern is useful for complex transformations of grouped data.

Sources: [tests/test_edgeql_group.py:223-268]()

### 2.5 Advanced Grouping

EdgeDB supports advanced grouping techniques similar to SQL's CUBE and ROLLUP operations.

#### Using CUBE

```edgeql
GROUP Card
USING nowners := count(.owners)
BY CUBE (.element, nowners)
```

This creates groups for all combinations of element and nowners, including partial groups where only one or neither key is specified.

```mermaid
flowchart TD
    subgraph "CUBE Grouping Structure"
        C["CUBE (.element, nowners)"]
        B["Both keys specified"] --> C
        E["Only .element specified"] --> C
        N["Only nowners specified"] --> C
        X["No keys specified (grand total)"] --> C
    end
```

Sources: [tests/test_edgeql_group.py:421-484]()

## 3. Link Properties

Link properties are attributes attached to links (relationships) between objects, providing metadata about the relationship itself.

### 3.1 Link Property Basics

In EdgeDB, links connect object types. Link properties allow you to add attributes to these connections.

```mermaid
flowchart LR
    subgraph "Link Property Concept"
        User["User"] -- "deck link" --> Card["Card"]
        Properties["@count\n@nickname\netc."] -.- "deck link"
    end
```

#### Accessing Link Properties

Link properties are accessed using the `@` symbol after the link name:

```edgeql
SELECT User {
    name,
    deck: {
        name,
        element,
        @count  # Link property
    }
}
```

Sources: [tests/test_edgeql_linkprops.py:37-204]()

### 3.2 Filtering with Link Properties

Link properties can be used in FILTER clauses:

```edgeql
SELECT User {
    name,
    deck: {
        name,
        element,
        @count
    } FILTER .cost = @count
}
```

This example selects only cards where the cost equals the @count link property.

Sources: [tests/test_edgeql_linkprops.py:206-260]()

### 3.3 Using Link Properties with Back-Links

You can access link properties through back-links (reverse traversal of links):

```edgeql
SELECT Card {
    name,
    element,
} FILTER .cost = .<deck[IS User]@count
```

This finds cards where the cost equals the @count property on the back-link from User.

```mermaid
flowchart TD
    subgraph "Back-Link Property Access"
        User["User"] -- "deck (@count)" --> Card["Card"]
        Card -. ".<deck[IS User]@count" .-> User
    end
```

Sources: [tests/test_edgeql_linkprops.py:419-433]()

### 3.4 Aggregating Link Properties

Link properties can be aggregated like regular properties:

```edgeql
SELECT sum(User.deck@count)
```

This calculates the sum of all @count values across all User-to-Card relationships.

Sources: [tests/test_edgeql_linkprops.py:904-923]()

### 3.5 Computed Link Properties

EdgeDB allows for computed link properties:

```edgeql
SELECT User {
    name,
    deck: {
        name, 
        @total_cost
    }
}
```

Where `@total_cost` might be a computed property defined in the schema.

Sources: [tests/test_edgeql_linkprops.py:982-1001]()

## 4. Combining GROUP and Link Properties

You can use link properties in GROUP operations for powerful querying capabilities:

```edgeql
GROUP User.deck BY @count
```

This groups cards in user decks by the @count link property.

```mermaid
flowchart TD
    subgraph "GROUP with Link Properties"
        G["GROUP User.deck BY @count"]
        R1["Group: @count=1"] --> G
        R2["Group: @count=2"] --> G
        R3["Group: @count=3"] --> G
        R4["Group: @count=4"] --> G
    end
```

### 4.1 Advanced Use Cases

#### Grouping and Analyzing Card Distribution

```edgeql
WITH MODULE cards
SELECT (GROUP Card BY .element) {
    element := .key.element,
    by_ownership := (
        GROUP .elements BY .<deck@count
    ) {
        count_in_deck := .key,
        num_cards := count(.elements)
    }
}
```

This query groups cards by element, then within each element group, further groups by the count in users' decks.

Sources: [tests/test_edgeql_group.py:174-221](), [tests/test_edgeql_linkprops.py:684-707]()

## 5. Link Properties vs. Scalar Links

EdgeDB differentiates between link properties and scalar links:

- **Link properties**: Metadata attached to links between objects (annotating relationships)
- **Scalar links**: Direct links to scalar values like strings or numbers (model attributes)

```mermaid
flowchart LR
    subgraph "Link Properties vs. Scalar Links"
        O1["Object"] -- "link with @property" --> O2["Object"]
        O3["Object"] -- "scalar_link" --> S["Scalar Value"]
    end
```

See [test_edgeql_linkatoms.py]() for examples of scalar links.

Sources: [tests/test_edgeql_linkatoms.py:34-87]()

## 6. Best Practices

1. **Clarity in GROUP operations**:
   - Use explicit naming with USING clauses for computed values
   - Consider readability when using complex grouping like CUBE

2. **Link property design**:
   - Use link properties for relationship metadata, not for object attributes
   - Prefer computed link properties for derived values

3. **Performance considerations**:
   - GROUP operations can be resource-intensive with large datasets
   - Be cautious with complex filters on link properties in large datasets

Sources: [tests/test_edgeql_group.py:163-172](), [tests/test_edgeql_linkprops.py:828-851]()

---

# Page: GraphQL Interface

# GraphQL Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/graphql/compiler.py](edb/graphql/compiler.py)
- [edb/graphql/extension.pyx](edb/graphql/extension.pyx)
- [edb/graphql/translator.py](edb/graphql/translator.py)
- [edb/graphql/types.py](edb/graphql/types.py)
- [edb/lib/__init__.py](edb/lib/__init__.py)
- [edb/server/protocol/edgeql_ext.pyx](edb/server/protocol/edgeql_ext.pyx)
- [edb/server/protocol/execute.pyi](edb/server/protocol/execute.pyi)
- [edb/server/protocol/system_api.py](edb/server/protocol/system_api.py)
- [edb/testbase/http.py](edb/testbase/http.py)
- [tests/schemas/graphql.esdl](tests/schemas/graphql.esdl)
- [tests/schemas/graphql_other.esdl](tests/schemas/graphql_other.esdl)
- [tests/schemas/graphql_schema.esdl](tests/schemas/graphql_schema.esdl)
- [tests/schemas/graphql_schema_other.esdl](tests/schemas/graphql_schema_other.esdl)
- [tests/schemas/graphql_setup.edgeql](tests/schemas/graphql_setup.edgeql)
- [tests/test_http_auth.py](tests/test_http_auth.py)
- [tests/test_http_edgeql.py](tests/test_http_edgeql.py)
- [tests/test_http_graphql_mutation.py](tests/test_http_graphql_mutation.py)
- [tests/test_http_graphql_query.py](tests/test_http_graphql_query.py)
- [tests/test_http_graphql_schema.py](tests/test_http_graphql_schema.py)
- [tests/test_http_notebook.py](tests/test_http_notebook.py)

</details>



The GraphQL Interface provides a translation layer between GraphQL queries and EdgeDB's native EdgeQL language. This interface allows clients to interact with EdgeDB databases using GraphQL syntax while leveraging EdgeDB's powerful type system and query capabilities. This page documents the architecture, type mapping system, and request handling flow of the GraphQL interface in EdgeDB.

## Architecture Overview

The GraphQL interface consists of several interrelated components that transform GraphQL queries into EdgeQL queries, execute them against EdgeDB, and format the results back as GraphQL responses.

```mermaid
graph TD
    subgraph "Client Side"
        Client["Client Application"]
    end
    
    subgraph "EdgeDB Server"
        HttpServer["HTTP Server"]
        GQLHandler["GraphQL Handler\nhandle_request()"]
        GQLParser["GraphQL Parser\ngraphql.parse_text()"]
        GQLTranslator["GraphQL Translator\ntranslator.translate_ast()"]
        EdgeQLExecutor["EdgeQL Executor\nexecute.parse_execute_json()"]
        
        GQLCoreSchema["GQLCoreSchema\nTypes Mapping"]
        EdgeDBSchema["EdgeDB Schema"]
    end
    
    subgraph "Database"
        PG["PostgreSQL"]
    end
    
    Client -->|"GraphQL Query"| HttpServer
    HttpServer -->|"Request"| GQLHandler
    GQLHandler -->|"Query String"| GQLParser
    GQLParser -->|"AST"| GQLTranslator
    GQLTranslator -->|"EdgeQL Query"| EdgeQLExecutor
    EdgeQLExecutor -->|"Execute"| PG
    PG -->|"Results"| EdgeQLExecutor
    EdgeQLExecutor -->|"JSON Data"| GQLHandler
    GQLHandler -->|"GraphQL Response"| HttpServer
    HttpServer -->|"JSON Response"| Client
    
    EdgeDBSchema -->|"Generate"| GQLCoreSchema
    GQLCoreSchema -->|"Type Information"| GQLTranslator
```

Sources: [edb/graphql/extension.pyx:77-204](edb/graphql/extension.pyx:77-204), [edb/graphql/translator.py:184-207](edb/graphql/translator.py:184-207), [edb/graphql/compiler.py:46-73](edb/graphql/compiler.py:46-73)

## Request Processing Flow

The following diagram illustrates how GraphQL requests are processed, from receiving the HTTP request to returning the response:

```mermaid
sequenceDiagram
    participant Client
    participant HttpHandler as "HTTP Handler"
    participant GQLHandler as "GraphQL Handler"
    participant GQLTranslator as "Translator"
    participant EdgeQLExecutor as "EdgeQL Executor"
    participant DB as "Database"
    
    Client->>+HttpHandler: POST /graphql {query, variables}
    HttpHandler->>+GQLHandler: handle_request()
    GQLHandler->>GQLHandler: Parse request body
    GQLHandler->>GQLHandler: Extract query, variables, operation_name
    
    GQLHandler->>+GQLTranslator: translate_ast(query, variables, operation_name)
    GQLTranslator->>GQLTranslator: Parse GraphQL query to AST
    GQLTranslator->>GQLTranslator: Convert AST to EdgeQL query
    GQLTranslator-->>-GQLHandler: TranspiledOperation
    
    GQLHandler->>+EdgeQLExecutor: parse_execute_json(edgeql_query)
    EdgeQLExecutor->>+DB: Execute query
    DB-->>-EdgeQLExecutor: Query result
    EdgeQLExecutor-->>-GQLHandler: JSON formatted results
    
    GQLHandler-->>-HttpHandler: Response data
    HttpHandler-->>-Client: JSON response {data: result}
```

Sources: [edb/graphql/extension.pyx:204-313](edb/graphql/extension.pyx:204-313), [edb/testbase/http.py:207-245](edb/testbase/http.py:207-245)

## HTTP Interface

The GraphQL interface is exposed via HTTP endpoints that accept both GET and POST requests:

| Method | Format | Description |
|--------|--------|-------------|
| POST | `{query: "...", variables: {...}, operationName: "..."}` | Preferred method for queries with JSON body |
| GET | `/graphql?query=...&variables=...&operationName=...` | Alternative method using URL parameters |

The HTTP handler parses the request, extracts the query, variables, and operation name, and passes them to the GraphQL processing pipeline.

Sources: [edb/graphql/extension.pyx:97-152](edb/graphql/extension.pyx:97-152), [edb/testbase/http.py:207-323](edb/testbase/http.py:207-323)

## Type System Mapping

One of the most complex aspects of the GraphQL interface is mapping EdgeDB's type system to GraphQL's type system. The `GQLCoreSchema` class is responsible for this mapping.

```mermaid
graph TD
    subgraph "EdgeDB Types"
        EDBObjectType["ObjectType"]
        EDBScalarType["ScalarType"]
        EDBArrayType["Array"]
        EDBEnumType["ScalarType(enum)"]
        EDBRangeType["Range/MultiRange"]
        EDBTupleType["Tuple"]
    end
    
    subgraph "GraphQL Types"
        GQLInterface["GraphQLInterfaceType"]
        GQLObject["GraphQLObjectType"]
        GQLScalar["GraphQLScalarType"]
        GQLEnum["GraphQLEnumType"]
        GQLList["GraphQLList"]
        GQLNonNull["GraphQLNonNull"]
        GQLJSON["GraphQLJSON"]
    end
    
    EDBObjectType -->|"_convert_edb_type"| GQLInterface
    EDBScalarType -->|"_convert_edb_type"| GQLScalar
    EDBEnumType -->|"_convert_edb_type"| GQLEnum
    EDBArrayType -->|"_convert_edb_type"| GQLList
    EDBRangeType -->|"_convert_edb_type"| GQLJSON
    EDBTupleType -->|"_convert_edb_type"| GQLJSON
    
    subgraph "Special Handling"
        RequiredProp["Required Property"]
        MultiLink["Multi Link"]
        AliasedType["Aliased Type"]
    end
    
    RequiredProp -->|"_wrap_output_type"| GQLNonNull
    MultiLink -->|"_wrap_output_type"| GQLList
    AliasedType -->|"Special Case"| GQLObject
```

Sources: [edb/graphql/types.py:315-519](edb/graphql/types.py:315-519), [edb/graphql/types.py:73-157](edb/graphql/types.py:73-157)

### Scalar Type Mappings

EdgeDB's scalar types are mapped to GraphQL scalar types as follows:

| EdgeDB Type | GraphQL Type |
|-------------|--------------|
| `std::str` | `String` |
| `std::int16` | `Int` |
| `std::int32` | `Int` |
| `std::int64` | `Int64` (custom scalar) |
| `std::float32` | `Float` |
| `std::float64` | `Float` |
| `std::decimal` | `Decimal` (custom scalar) |
| `std::bool` | `Boolean` |
| `std::uuid` | `ID` |
| `std::json` | `JSON` (custom scalar) |
| `std::datetime` | `String` |
| `std::duration` | `String` |
| Custom enum | GraphQL enum |

Sources: [edb/graphql/types.py:237-263](edb/graphql/types.py:237-263)

### Complex Type Handling

Some EdgeDB types don't have direct GraphQL equivalents and require special handling:

1. **Tuples and Ranges**: Represented as JSON scalars in GraphQL
2. **Arrays**: Converted to GraphQL lists
3. **Required properties**: Wrapped with GraphQL's `NonNull` type
4. **Multi-link properties**: Represented as GraphQL lists

Sources: [edb/graphql/types.py:464-479](edb/graphql/types.py:464-479), [edb/graphql/types.py:537-575](edb/graphql/types.py:537-575)

### Aliased Types and Inheritance

One of the challenges in the GraphQL implementation is handling aliased types. GraphQL doesn't perfectly match EdgeDB's inheritance model, especially for aliased types. The system makes specific design decisions to handle this mismatch:

- Aliased types in GraphQL lose some inheritance information
- They cannot access fields through the standard GraphQL fragment system
- When aliased types are reflected into GraphQL, they form their own separate branch in the type hierarchy

This limitation is described in detail in comments in the codebase and represents a fundamental impedance mismatch between GraphQL's type system and EdgeDB's more sophisticated type system.

Sources: [edb/graphql/types.py:73-157](edb/graphql/types.py:73-157)

## Query Features

The GraphQL interface supports various query features:

### Basic Queries

Simple queries for retrieving data follow the standard GraphQL syntax:

```graphql
query {
  User {
    name
    age
    groups {
      name
    }
  }
}
```

This is translated into EdgeQL and executed against the database.

Sources: [tests/test_http_graphql_query.py:164-184](tests/test_http_graphql_query.py:164-184)

### Filtering

The interface supports complex filtering operations:

```graphql
query {
  User(filter: {name: {eq: "John"}, age: {gt: 21}}) {
    name
    age
  }
}
```

Filters can be applied using comparison operators like `eq`, `gt`, `lt`, and logical operators like `and`, `or`, `not`.

Sources: [edb/graphql/types.py:747-815](edb/graphql/types.py:747-815), [tests/test_http_graphql_query.py:253-274](tests/test_http_graphql_query.py:253-274)

### Sorting

Data can be sorted using the `order` parameter:

```graphql
query {
  User(order: {name: {dir: ASC}}) {
    name
    age
  }
}
```

Sources: [tests/test_http_graphql_query.py:187-222](tests/test_http_graphql_query.py:187-222)

### Pagination

The interface supports cursor-based pagination:

```graphql
query {
  User(first: 10, after: "cursor") {
    name
    age
  }
}
```

Pagination is implemented using `first`, `last`, `before`, and `after` parameters that are translated into EdgeQL's `OFFSET` and `LIMIT` clauses.

Sources: [edb/graphql/translator.py:758-900](edb/graphql/translator.py:758-900)

## Mutation Features

The GraphQL interface supports CRUD operations through mutations:

### Insert Mutation

```graphql
mutation {
  insert_User(data: [{
    name: "John",
    age: 25,
    active: true
  }]) {
    id
    name
  }
}
```

Sources: [tests/test_http_graphql_mutation.py:87-130](tests/test_http_graphql_mutation.py:87-130)

### Update Mutation

```graphql
mutation {
  update_User(
    filter: {name: {eq: "John"}},
    data: {
      age: 26
    }
  ) {
    id
    name
    age
  }
}
```

Sources: [edb/graphql/types.py:924-1019](edb/graphql/types.py:924-1019)

### Delete Mutation

```graphql
mutation {
  delete_User(filter: {name: {eq: "John"}}) {
    id
    name
  }
}
```

Sources: [tests/test_http_graphql_mutation.py:132-157](tests/test_http_graphql_mutation.py:132-157)

## Translation Process

The translation from GraphQL to EdgeQL is handled by the `GraphQLTranslator` class. This process involves several steps:

1. **Parsing GraphQL**: The GraphQL query is parsed into an AST
2. **Operation Selection**: If multiple operations exist, the specified operation is selected
3. **Variable Processing**: Query variables are processed and validated
4. **AST Traversal**: The GraphQL AST is traversed and converted to EdgeQL constructs
5. **Query/Mutation Handling**: Different processing for queries vs. mutations
6. **Field Handling**: Each field in the GraphQL query is processed and added to the EdgeQL shape
7. **Filter/Order/Pagination Translation**: These parameters are converted to EdgeQL clauses

Sources: [edb/graphql/translator.py:185-308](edb/graphql/translator.py:185-308), [edb/graphql/translator.py:335-402](edb/graphql/translator.py:335-402)

## Error Handling

GraphQL errors are handled and returned in a standard format:

```json
{
  "errors": [
    {
      "message": "ErrorType: Error message",
      "locations": [{"line": 1, "column": 1}]
    }
  ]
}
```

Special error handling is implemented for:
- Syntax errors in GraphQL queries
- Type mismatches
- Missing required fields
- Invalid filters or parameters
- Database constraint violations

Sources: [edb/graphql/extension.pyx:314-366](edb/graphql/extension.pyx:314-366), [edb/testbase/http.py:300-323](edb/testbase/http.py:300-323)

## Schema Introspection

GraphQL's introspection system is fully supported, allowing clients to query the schema structure:

```graphql
query {
  __schema {
    types {
      name
      kind
      fields {
        name
      }
    }
  }
}
```

This is used by tools like GraphiQL to provide autocompletion and documentation.

Sources: [tests/test_http_graphql_schema.py:37-176](tests/test_http_graphql_schema.py:37-176)

## Implementation Limitations

There are some inherent limitations in the GraphQL interface:

1. **Aliased Types**: As mentioned, aliased types lose some inheritance information in GraphQL
2. **Complex EdgeDB Types**: Tuples and ranges are serialized to JSON, losing their structured nature
3. **GraphQL Constraints**: GraphQL has less expressive type constraints than EdgeDB

These limitations are the result of fundamental differences between GraphQL's type system and EdgeDB's more powerful type system.

Sources: [edb/graphql/types.py:73-157](edb/graphql/types.py:73-157)

## Summary

The GraphQL interface in EdgeDB provides a robust translation layer between GraphQL queries and EdgeDB's native EdgeQL. It handles the complexities of mapping between different type systems while preserving most of the power and flexibility of both GraphQL and EdgeDB. The implementation is designed to be performant, type-safe, and compatible with standard GraphQL clients.

---

# Page: SQL Interface

# SQL Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [MANIFEST.in](MANIFEST.in)
- [edb/cli/.gitignore](edb/cli/.gitignore)
- [edb/lib/ext/pg_trgm.edgeql](edb/lib/ext/pg_trgm.edgeql)
- [edb/pgsql/ast.py](edb/pgsql/ast.py)
- [edb/pgsql/codegen.py](edb/pgsql/codegen.py)
- [edb/pgsql/parser/ast_builder.py](edb/pgsql/parser/ast_builder.py)
- [edb/pgsql/resolver/__init__.py](edb/pgsql/resolver/__init__.py)
- [edb/pgsql/resolver/command.py](edb/pgsql/resolver/command.py)
- [edb/pgsql/resolver/context.py](edb/pgsql/resolver/context.py)
- [edb/pgsql/resolver/dispatch.py](edb/pgsql/resolver/dispatch.py)
- [edb/pgsql/resolver/expr.py](edb/pgsql/resolver/expr.py)
- [edb/pgsql/resolver/range_var.py](edb/pgsql/resolver/range_var.py)
- [edb/pgsql/resolver/relation.py](edb/pgsql/resolver/relation.py)
- [edb/pgsql/resolver/static.py](edb/pgsql/resolver/static.py)
- [edb/server/compiler/sql.py](edb/server/compiler/sql.py)
- [tests/schemas/movies.esdl](tests/schemas/movies.esdl)
- [tests/test_sql_dml.py](tests/test_sql_dml.py)
- [tests/test_sql_parse.py](tests/test_sql_parse.py)
- [tests/test_sql_query.py](tests/test_sql_query.py)

</details>



The SQL Interface in EdgeDB provides a compatibility layer that allows users to interact with EdgeDB using traditional SQL queries instead of EdgeQL. This documentation covers the architecture, query resolution process, and features of EdgeDB's SQL interface.

## Architecture

The SQL interface in EdgeDB translates standard SQL queries into operations that EdgeDB can execute. This involves parsing SQL, resolving it against EdgeDB's schema, and generating executable code for EdgeDB's underlying PostgreSQL instance.

```mermaid
flowchart TD
    subgraph "Client"
        SQL["SQL Query"]
    end

    subgraph "EdgeDB Server"
        Parser["SQL Parser"]
        Resolver["SQL Resolver"]
        CommandHandler["Command Handler"]
        Schema["EdgeDB Schema"]

        subgraph "PostgreSQL Backend"
            PgCompiler["PostgreSQL Compiler"]
            PgConnection["PostgreSQL Connection"]
        end
    end

    SQL --> Parser
    Parser --> |"pgast (Abstract Syntax Tree)"| Resolver
    Resolver --> |"Compiles to EdgeQL or<br/>Internal PostgreSQL"| CommandHandler
    Resolver <--> |"Schema Lookup"| Schema
    CommandHandler --> PgCompiler
    PgCompiler --> PgConnection
```

Sources: [edb/pgsql/resolver/__init__.py:57-95](), [edb/pgsql/codegen.py:37-102](), [edb/server/compiler/sql.py:68-145]()

The architecture consists of several key components:

1. **SQL Parser**: Parses SQL queries into an Abstract Syntax Tree (AST) using a modified version of PostgreSQL's parser (libpg_query)
2. **SQL Resolver**: Translates the SQL AST into either EdgeQL or internal PostgreSQL queries that can be executed
3. **Command Handler**: Manages the execution of resolved queries
4. **Schema Integration**: Provides schema information needed for proper resolution

## SQL Resolution Process

The resolution process takes a standard SQL query and transforms it into a form that can be executed by EdgeDB's PostgreSQL backend.

```mermaid
flowchart TD
    SQLInput["SQL Query Input"] --> Parser["SQL Parser\n(libpg_query)"]
    Parser --> |"pgast.Base"| StaticEval["Static Evaluation\nfn: eval() in static.py"]
    StaticEval --> |"pgast.Base"| Resolver["SQL Resolver\nfn: resolve() in __init__.py"]
    
    Resolver --> |"For DML"| DMLCompiler["DML Compiler\nfn: compile_dml() in command.py"]
    DMLCompiler --> |"Translates to EdgeQL"| EdgeQLCompiler["EdgeQL Compiler"]
    EdgeQLCompiler --> |"IR"| PgCodeGen["PostgreSQL Code Generator"]
    
    Resolver --> |"For Queries"| RelResolver["Relation Resolver\nfn: resolve_relation()"]
    RelResolver --> CodeGen["Code Generator\nfn: generate() in codegen.py"]
    
    CodeGen --> SQLOutput["Executable SQL"]
```

Sources: [edb/pgsql/resolver/__init__.py:57-95](), [edb/pgsql/resolver/command.py:146-302](), [edb/pgsql/resolver/relation.py:53-191](), [edb/pgsql/codegen.py:37-102]()

The resolution process involves these steps:

1. **Parsing**: The SQL query is converted into a PostgreSQL AST (pgast) using a modified PostgreSQL parser
2. **Static Evaluation**: Some expressions and functions are statically evaluated to enable compatibility
3. **Resolution**: The AST is traversed and transformed into executable form
   - For DML operations (INSERT, UPDATE, DELETE), the query may be translated to EdgeQL first
   - For queries, the resolver produces internal PostgreSQL code directly
4. **Code Generation**: The final executable SQL code is generated

## Query Types and Features

The SQL interface supports various SQL operations with varying levels of compatibility.

### SELECT Queries

SELECT queries are the most fundamental feature of the SQL interface. The system supports:

- Basic SELECT statements with projections
- FROM clauses with multiple tables
- JOIN operations (INNER, LEFT, RIGHT, FULL, CROSS)
- WHERE clauses with complex conditions
- GROUP BY and HAVING clauses
- ORDER BY, LIMIT, and OFFSET clauses
- Common Table Expressions (WITH)
- Subqueries and set operations (UNION, INTERSECT, EXCEPT)

Sources: [tests/test_sql_query.py:137-206](), [tests/test_sql_query.py:253-293]()

### Data Modification

The SQL interface supports standard DML operations:

| Operation | Support Level | Notes |
|-----------|---------------|-------|
| INSERT    | Full          | Supports VALUES, SELECT sources, RETURNING clause |
| UPDATE    | Full          | Supports complex WHERE conditions, RETURNING clause |
| DELETE    | Full          | Supports complex WHERE conditions, RETURNING clause |
| COPY      | Partial       | Basic functionality supported |

Sources: [tests/test_sql_dml.py:111-144](), [tests/test_sql_dml.py:471-539](), [tests/test_sql_dml.py:789-823]()

### Advanced Features

The SQL interface also supports several advanced SQL features:

- Window functions
- Recursive queries
- JSON operations
- Transactions (BEGIN, COMMIT, ROLLBACK)
- Session variables
- Various SQL functions and operators

Sources: [tests/test_sql_query.py:394-431](), [tests/test_sql_query.py:1089-1132]()

## SQL to PostgreSQL Resolution

When resolving SQL queries, the system performs several transformations to make them executable in EdgeDB's environment.

```mermaid
flowchart LR
    subgraph "SQL Query Resolution"
        direction TB
        ParseSQL["Parse SQL"]
        BuildAST["Build Abstract Syntax Tree"]
        ResolveNames["Resolve Names"]
        ResolveOperators["Resolve Operators"]
        GenerateCode["Generate Executable Code"]
    end

    subgraph "Name Resolution"
        direction TB
        LookupTable["Table Name\nLookup"]
        LookupColumn["Column Name\nLookup"]
        MapToSchema["Map to EdgeDB Schema"]
        ApplyPolicies["Apply Access Policies"]
    end
    
    ParseSQL --> BuildAST
    BuildAST --> ResolveNames
    ResolveNames --> ResolveOperators
    ResolveOperators --> GenerateCode
    
    ResolveNames --> LookupTable
    ResolveNames --> LookupColumn
    LookupTable --> MapToSchema
    LookupColumn --> MapToSchema
    MapToSchema --> ApplyPolicies
```

Sources: [edb/pgsql/resolver/relation.py:53-191](), [edb/pgsql/resolver/expr.py:59-144](), [edb/pgsql/resolver/range_var.py:40-115]()

Key aspects of the resolution process:

1. **Name Resolution**: Resolves table and column names against the EdgeDB schema
2. **Type Resolution**: Maps SQL types to EdgeDB types
3. **Expression Resolution**: Translates SQL expressions into EdgeDB-compatible forms
4. **Access Policy Application**: Applies EdgeDB access policies to SQL queries

## Data Modification Language (DML) Handling

DML statements require special handling in the SQL interface. The resolution process for DML operations differs from regular queries.

```mermaid
flowchart TD
    SQLInsert["SQL INSERT/UPDATE/DELETE"] --> ParseDML["Parse DML Statement"]
    ParseDML --> ExtractSubject["Extract Subject\n(Target Table)"]
    ExtractSubject --> MapToEdgeDB["Map to EdgeDB Type"]
    MapToEdgeDB --> TranslateToEdgeQL["Translate to EdgeQL DML"]
    TranslateToEdgeQL --> EdgeQLCompile["Compile EdgeQL"]
    EdgeQLCompile --> ExecutePG["Execute via PostgreSQL"]
    
    subgraph "For INSERT ON CONFLICT"
        ConflictClause["Resolve ON CONFLICT Clause"]
        ConflictToUpsert["Transform to EdgeQL UNLESS CONFLICT"]
    end
    
    ParseDML --> ConflictClause
    ConflictClause --> ConflictToUpsert
    ConflictToUpsert --> TranslateToEdgeQL
```

Sources: [edb/pgsql/resolver/command.py:146-607](), [tests/test_sql_dml.py:286-375]()

The DML handling process:

1. **Subject Identification**: Identifies the object type or link being modified
2. **Column Mapping**: Maps SQL columns to EdgeDB properties and links
3. **EdgeQL Translation**: Transforms the operation into equivalent EdgeQL
4. **Special Features**: Handles special cases like INSERT ON CONFLICT (upsert)

## Integration with EdgeDB Schema System

The SQL interface leverages EdgeDB's schema system to provide rich SQL capabilities.

| EdgeDB Type | SQL Table Representation | Notes |
|-------------|--------------------------|-------|
| Object Type | Table with properties    | Properties become columns |
| Link | Table with source/target | Multi-links create relationship tables |
| Property | Column | Type mapping applied |
| Computed Property | Expression | Compiled on-demand |
| Access Policy | WHERE filter | Applied automatically |

Sources: [edb/pgsql/resolver/relation.py:352-445](), [edb/pgsql/resolver/command.py:227-252]()

## Examples

### Basic SELECT Query

```sql
SELECT title FROM "Movie" ORDER BY title
```

This query is resolved to an internal form that respects EdgeDB's schema and access policies.

### INSERT with RETURNING

```sql
INSERT INTO "Document" (title) 
VALUES ('Meeting report')
RETURNING id, title
```

This gets transformed into an equivalent EdgeQL INSERT statement with shape selection.

### JOIN with Multiple Tables

```sql
SELECT m.title, p.first_name 
FROM "Movie" m
JOIN "Person" p ON m.director_id = p.id
```

The resolver maps the JOIN to appropriate EdgeDB schema relationships.

## Limitations

The SQL interface has some limitations to be aware of:

- Not all PostgreSQL functions are supported (for security reasons)
- Some PostgreSQL-specific features may behave differently
- Complex operations might be better expressed in EdgeQL
- Performance may differ from native EdgeQL for complex queries

Sources: [edb/pgsql/resolver/static.py:123-230]()

## Internal Implementation Details

The SQL interface is implemented primarily in Python with the following components:

- A PostgreSQL parser (libpg_query) for parsing SQL
- A resolver system that maps SQL to EdgeDB concepts
- A code generator that produces executable PostgreSQL code

The implementation uses single-dispatch functions extensively to handle different AST node types.

Sources: [edb/pgsql/resolver/dispatch.py:36-86](), [edb/pgsql/resolver/command.py:210-224]()

---

# Page: Compiler Infrastructure

# Compiler Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [edb/edgeql-parser/Cargo.toml](edb/edgeql-parser/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-derive/Cargo.toml](edb/edgeql-parser/edgeql-parser-derive/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-python/Cargo.toml](edb/edgeql-parser/edgeql-parser-python/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-python/src/pynormalize.rs](edb/edgeql-parser/edgeql-parser-python/src/pynormalize.rs)
- [edb/edgeql-parser/src/hash.rs](edb/edgeql-parser/src/hash.rs)
- [edb/edgeql-parser/src/keywords.rs](edb/edgeql-parser/src/keywords.rs)
- [edb/edgeql-parser/src/lib.rs](edb/edgeql-parser/src/lib.rs)
- [edb/edgeql-parser/src/preparser.rs](edb/edgeql-parser/src/preparser.rs)
- [edb/edgeql-parser/src/schema_file.rs](edb/edgeql-parser/src/schema_file.rs)
- [edb/edgeql-parser/src/tokenizer.rs](edb/edgeql-parser/src/tokenizer.rs)
- [edb/edgeql-parser/tests/preparser.rs](edb/edgeql-parser/tests/preparser.rs)
- [edb/edgeql-parser/tests/tokenizer.rs](edb/edgeql-parser/tests/tokenizer.rs)
- [edb/edgeql/compiler/__init__.py](edb/edgeql/compiler/__init__.py)
- [edb/edgeql/compiler/conflicts.py](edb/edgeql/compiler/conflicts.py)
- [edb/edgeql/compiler/context.py](edb/edgeql/compiler/context.py)
- [edb/edgeql/compiler/expr.py](edb/edgeql/compiler/expr.py)
- [edb/edgeql/compiler/func.py](edb/edgeql/compiler/func.py)
- [edb/edgeql/compiler/inference/cardinality.py](edb/edgeql/compiler/inference/cardinality.py)
- [edb/edgeql/compiler/polyres.py](edb/edgeql/compiler/polyres.py)
- [edb/edgeql/compiler/schemactx.py](edb/edgeql/compiler/schemactx.py)
- [edb/edgeql/compiler/setgen.py](edb/edgeql/compiler/setgen.py)
- [edb/edgeql/compiler/stmt.py](edb/edgeql/compiler/stmt.py)
- [edb/edgeql/compiler/stmtctx.py](edb/edgeql/compiler/stmtctx.py)
- [edb/edgeql/compiler/viewgen.py](edb/edgeql/compiler/viewgen.py)
- [edb/edgeql/parser/grammar/keywords.py](edb/edgeql/parser/grammar/keywords.py)
- [edb/edgeql/parser/grammar/statements.py](edb/edgeql/parser/grammar/statements.py)
- [edb/graphql-rewrite/Cargo.toml](edb/graphql-rewrite/Cargo.toml)
- [edb/graphql-rewrite/src/lib.rs](edb/graphql-rewrite/src/lib.rs)
- [edb/ir/ast.py](edb/ir/ast.py)
- [edb/ir/typeutils.py](edb/ir/typeutils.py)
- [edb/ir/utils.py](edb/ir/utils.py)
- [edb/pgsql/compiler/__init__.py](edb/pgsql/compiler/__init__.py)
- [edb/pgsql/compiler/clauses.py](edb/pgsql/compiler/clauses.py)
- [edb/pgsql/compiler/context.py](edb/pgsql/compiler/context.py)
- [edb/pgsql/compiler/dml.py](edb/pgsql/compiler/dml.py)
- [edb/pgsql/compiler/expr.py](edb/pgsql/compiler/expr.py)
- [edb/pgsql/compiler/pathctx.py](edb/pgsql/compiler/pathctx.py)
- [edb/pgsql/compiler/relctx.py](edb/pgsql/compiler/relctx.py)
- [edb/pgsql/compiler/relgen.py](edb/pgsql/compiler/relgen.py)
- [edb/pgsql/compiler/stmt.py](edb/pgsql/compiler/stmt.py)
- [edb/server/compiler/compiler.py](edb/server/compiler/compiler.py)
- [edb/server/compiler/dbstate.py](edb/server/compiler/dbstate.py)
- [edb/server/compiler/status.py](edb/server/compiler/status.py)
- [edb/server/dbview/dbview.pxd](edb/server/dbview/dbview.pxd)
- [edb/server/dbview/dbview.pyx](edb/server/dbview/dbview.pyx)
- [edb/server/pgcon/pgcon.pxd](edb/server/pgcon/pgcon.pxd)
- [edb/server/pgcon/pgcon.pyx](edb/server/pgcon/pgcon.pyx)
- [edb/server/protocol/binary.pxd](edb/server/protocol/binary.pxd)
- [edb/server/protocol/binary.pyx](edb/server/protocol/binary.pyx)
- [edb/server/protocol/execute.pyx](edb/server/protocol/execute.pyx)
- [edb/server/protocol/pg_ext.pxd](edb/server/protocol/pg_ext.pxd)
- [edb/server/protocol/pg_ext.pyx](edb/server/protocol/pg_ext.pyx)
- [tests/schemas/cards_ir_inference.esdl](tests/schemas/cards_ir_inference.esdl)
- [tests/schemas/insert.esdl](tests/schemas/insert.esdl)
- [tests/test_edgeql_delete.py](tests/test_edgeql_delete.py)
- [tests/test_edgeql_insert.py](tests/test_edgeql_insert.py)
- [tests/test_edgeql_ir_card_inference.py](tests/test_edgeql_ir_card_inference.py)
- [tests/test_edgeql_scope.py](tests/test_edgeql_scope.py)
- [tests/test_edgeql_update.py](tests/test_edgeql_update.py)
- [tests/test_indexes.py](tests/test_indexes.py)
- [tests/test_server_proto.py](tests/test_server_proto.py)

</details>



The Compiler Infrastructure in EdgeDB is responsible for transforming EdgeQL queries into executable PostgreSQL queries. This document provides an overview of the compiler's architecture, components, and the compilation process. For information about specific query languages (like EdgeQL), see [Query Languages](#4).

## Overview

EdgeDB's compiler infrastructure transforms EdgeQL (and other supported query languages) into PostgreSQL SQL commands through a multi-stage compilation process. The system uses an intermediate representation (IR) as a bridge between the high-level query languages and the SQL backend. 

```mermaid
flowchart TD
    subgraph "Query Input"
        EdgeQL["EdgeQL Query"]
        GraphQL["GraphQL Query"]
        SQL["SQL Query"]
    end
    
    subgraph "Frontend Compilation"
        Parser["Query Parser"]
        IRGen["IR Generation"]
        TypeCheck["Type Checking"]
        CardInfer["Cardinality Inference"]
    end
    
    subgraph "Backend Compilation"
        PgGen["PostgreSQL Generator"]
        DML["DML Handling"]
        PathCtx["Path Context"]
    end
    
    subgraph "Execution"
        PgSQL["PostgreSQL Query"]
        PgConn["PostgreSQL Connection"]
    end
    
    EdgeQL --> Parser
    GraphQL --> Parser
    SQL --> Parser
    
    Parser --> IRGen
    IRGen --> TypeCheck
    TypeCheck --> CardInfer
    CardInfer --> PgGen
    
    PgGen --> DML
    PgGen --> PathCtx
    DML --> PgSQL
    PathCtx --> PgSQL
    
    PgSQL --> PgConn
```

Sources: [edb/server/compiler/compiler.py:1-982](). [edb/edgeql/compiler/stmt.py:1-141](). [edb/pgsql/compiler/relgen.py:20-69]().

## Compiler Architecture

The compiler architecture consists of several key components organized in a pipeline:

```mermaid
classDiagram
    class Compiler {
        +state: CompilerState
        +compile(user_schema, global_schema, request)
        +compile_in_tx(state, txid, request)
        +compile_sql(user_schema, global_schema, source)
    }
    
    class CompilerState {
        +std_schema: FlatSchema
        +refl_schema: FlatSchema
        +backend_runtime_params: BackendRuntimeParams
        +config_spec: Spec
    }
    
    class CompileContext {
        +compiler_state: CompilerState
        +state: CompilerConnectionState
        +output_format: OutputFormat
        +expected_cardinality_one: bool
        +protocol_version: ProtocolVersion
    }
    
    class CompilerConnectionState {
        +user_schema: Schema
        +global_schema: Schema
        +modaliases: Map
        +session_config: Map
        +database_config: Map
    }
    
    class EdgeQLCompiler {
        +compile_ast_to_ir(tree, schema)
    }
    
    class PgSQLCompiler {
        +compile_ir_to_sql(ir_tree)
    }
    
    Compiler --> CompilerState
    Compiler --> CompileContext
    CompileContext --> CompilerConnectionState
    Compiler --> EdgeQLCompiler
    Compiler --> PgSQLCompiler
```

Sources: [edb/server/compiler/compiler.py:88-395](). [edb/server/compiler/compiler.py:394-605]().

### Core Components

1. **Compiler** (`edb/server/compiler/compiler.py`): The main entry point that coordinates the compilation process
   - Handles schema and state management
   - Coordinates between EdgeQL/IR and PostgreSQL layers
   - Provides caching and reuse of compiled queries

2. **IR System** (`edb/ir/ast.py`): The intermediate representation that bridges EdgeQL and PostgreSQL
   - Represents the semantic structure of the query
   - Tracks types, cardinality, and other metadata
   - Abstracts away language-specific details

3. **EdgeQL Compiler** (`edb/edgeql/compiler/`): Transforms EdgeQL to IR
   - Handles type inference
   - Performs cardinality analysis
   - Manages scoping rules and namespaces

4. **PostgreSQL Compiler** (`edb/pgsql/compiler/`): Transforms IR to SQL
   - Generates appropriate SQL expressions and relations
   - Handles PostgreSQL-specific optimizations
   - Manages efficient path mapping and joins

Sources: [edb/ir/ast.py:22-105](). [edb/edgeql/compiler/context.py:18-63](). [edb/edgeql/compiler/setgen.py:86-127]().

## Compilation Process

The compilation process follows these major steps:

### 1. Query Receipt and Parsing

When a client sends a query to EdgeDB, it's received by the server's protocol handler. The query is then parsed into an abstract syntax tree (AST).

```mermaid
sequenceDiagram
    participant Client
    participant EdgeConnection as "EdgeConnection (binary.pyx)"
    participant Compiler as "Compiler (compiler.py)"
    participant Parser as "EdgeQL Parser"
    
    Client->>EdgeConnection: Send query
    EdgeConnection->>Compiler: compile_serialized_request()
    Compiler->>Parser: Parse query
    Parser-->>Compiler: EdgeQL AST
```

Sources: [edb/server/protocol/binary.pyx:113-150](). [edb/server/compiler/compiler.py:224-289]().

### 2. EdgeQL to IR Compilation

The EdgeQL AST is compiled into an intermediate representation (IR), which is a structured representation of the query that includes typing and cardinality information.

```mermaid
flowchart TD
    AST["EdgeQL AST"] --> Initialize["Initialize context"]
    Initialize --> CompileStmt["Compile statement"]
    CompileStmt --> GenSet["Generate Sets"]
    GenSet --> TypeInfer["Type inference"]
    TypeInfer --> CardInfer["Cardinality inference"]
    CardInfer --> IR["IR Tree"]
    
    subgraph "Statement Compilation"
        CompileSelect["compile_SelectQuery()"]
        CompileInsert["compile_InsertQuery()"]
        CompileUpdate["compile_UpdateQuery()"]
        CompileDelete["compile_DeleteQuery()"]
    end
    
    CompileStmt --> CompileSelect
    CompileStmt --> CompileInsert
    CompileStmt --> CompileUpdate
    CompileStmt --> CompileDelete
```

Sources: [edb/edgeql/compiler/stmt.py:99-163](). [edb/edgeql/compiler/setgen.py:86-155](). [edb/edgeql/compiler/inference/cardinality.py:40-90]().

### 3. IR to PostgreSQL Compilation

The IR is then compiled into PostgreSQL SQL. This involves generating appropriate SQL relations, joins, and expressions that match the semantics of the original EdgeQL query.

```mermaid
flowchart TD
    IR["IR Tree"] --> InitCtx["Initialize SQL context"]
    InitCtx --> GenTop["Generate top-level query"]
    GenTop --> GenRels["Generate relations"]
    GenRels --> GenPaths["Generate paths"]
    GenPaths --> GenJoins["Generate joins"]
    GenJoins --> GenExprs["Generate expressions"]
    GenExprs --> SQL["SQL Query"]
    
    subgraph "Relation Generation"
        GetSetRvar["get_set_rvar()"]
        ProcessSet["process_set_as_*()"]
        GenDML["gen_dml_cte()"]
    end
    
    GenRels --> GetSetRvar
    GetSetRvar --> ProcessSet
    ProcessSet --> GenDML
```

Sources: [edb/pgsql/compiler/relgen.py:158-265](). [edb/pgsql/compiler/dml.py:82-180]().

### 4. Query Execution and Result Processing

The generated SQL is executed against PostgreSQL, and the results are processed and returned to the client.

```mermaid
sequenceDiagram
    participant CompCtx as "Compiler"
    participant PGCon as "PGConnection"
    participant PG as "PostgreSQL"
    participant Client
    
    CompCtx->>PGCon: Execute SQL
    PGCon->>PG: Send query
    PG-->>PGCon: Return results
    PGCon-->>CompCtx: Process results
    CompCtx-->>Client: Serialize & return
```

Sources: [edb/server/protocol/execute.pyx:1-50](). [edb/server/pgcon/pgcon.pyx:121-200]().

## Key Abstractions and Data Structures

### IR Set and Path IDs

Sets are the fundamental unit in EdgeDB's IR. A `Set` represents a collection of values, and each has a unique `PathId` that identifies it within a query.

```mermaid
classDiagram
    class Set {
        +path_id: PathId
        +typeref: TypeRef
        +expr: Expr
    }
    
    class PathId {
        +name_hint: str
        +target_type: TypeRef
        +is_objtype_path(): bool
    }
    
    class TypeRef {
        +id: UUID
        +name_hint: Name
        +is_scalar: bool
        +is_view: bool
    }
    
    Set --> PathId
    Set --> TypeRef
```

Sources: [edb/ir/ast.py:100-120](). [edb/ir/ast.py:120-200]().

### Compiler Context

The compiler context tracks the state of compilation, including schema information, aliases, and scope.

```mermaid
classDiagram
    class CompilerContext {
        +env: Environment
        +path_scope: ScopeTreeNode
        +anchors: Dict
        +view_sets: Dict
        +path_id_namespace: Namespace
    }
    
    class Environment {
        +schema: Schema
        +options: Options
        +aliases: Aliases
        +set_types: Dict
    }
    
    class ScopeTreeNode {
        +path_id: PathId
        +optional: bool
        +fenced: bool
        +children: List
    }
    
    CompilerContext --> Environment
    CompilerContext --> ScopeTreeNode
```

Sources: [edb/edgeql/compiler/context.py:63-120](). [edb/edgeql/compiler/stmtctx.py:74-110]().

### PostgreSQL Query Generation

The PostgreSQL compiler transforms IR into SQL by generating appropriate relations and joins.

```mermaid
classDiagram
    class SetRVar {
        +rvar: PathRangeVar
        +path_id: PathId
        +aspects: List[PathAspect]
    }
    
    class PathRangeVar {
        +relation: Relation
        +query: Query
        +alias: Alias
    }
    
    class OptionalRel {
        +scope_rel: SelectStmt
        +target_rel: SelectStmt
        +emptyrel: SelectStmt
        +unionrel: SelectStmt
    }
    
    SetRVar --> PathRangeVar
```

Sources: [edb/pgsql/compiler/relgen.py:71-105](). [edb/pgsql/compiler/relctx.py:61-139]().

## Key Compiler Modules

### Server Compiler

- **Compiler** (`edb/server/compiler/compiler.py`): Coordinates the compilation process
- **DBState** (`edb/server/compiler/dbstate.py`): Manages database state for compilation
- **Enums** (`edb/server/compiler/enums.py`): Defines enumerations used throughout the compiler

Sources: [edb/server/compiler/compiler.py:20-60]().

### EdgeQL Compiler

- **Statement Compiler** (`edb/edgeql/compiler/stmt.py`): Compiles different statement types
- **Expression Compiler** (`edb/edgeql/compiler/expr.py`): Compiles expressions
- **Set Generation** (`edb/edgeql/compiler/setgen.py`): Generates IR sets
- **View Generation** (`edb/edgeql/compiler/viewgen.py`): Handles shape expressions
- **Inference** (`edb/edgeql/compiler/inference/`): Type and cardinality inference

Sources: [edb/edgeql/compiler/stmt.py:20-45](). [edb/edgeql/compiler/setgen.py:20-40]().

### PostgreSQL Compiler

- **Relation Generation** (`edb/pgsql/compiler/relgen.py`): Generates SQL relations
- **Relation Context** (`edb/pgsql/compiler/relctx.py`): Manages relation context
- **Path Context** (`edb/pgsql/compiler/pathctx.py`): Manages path context
- **DML** (`edb/pgsql/compiler/dml.py`): Handles DML statements

Sources: [edb/pgsql/compiler/relgen.py:20-40](). [edb/pgsql/compiler/dml.py:20-40]().

### IR System

- **AST** (`edb/ir/ast.py`): Defines the IR classes
- **Type Utilities** (`edb/ir/typeutils.py`): Utilities for working with types
- **Utils** (`edb/ir/utils.py`): General IR utilities

Sources: [edb/ir/ast.py:19-40](). [edb/ir/typeutils.py:1-20]().

## Optimizations and Special Features

### Query Caching

EdgeDB uses advanced caching mechanisms to speed up query compilation and execution:

```mermaid
flowchart TD
    Query["EdgeQL Query"] --> Hash["Compute query hash"]
    Hash --> CacheCheck["Check query cache"]
    CacheCheck -- "Cache hit" --> CachedPlan["Use cached plan"]
    CacheCheck -- "Cache miss" --> Compile["Compile query"]
    Compile --> CacheStore["Store in cache"]
    CacheStore --> Plan["PostgreSQL plan"]
    CachedPlan --> Plan
    Plan --> Execute["Execute query"]
```

Sources: [edb/server/dbview/dbview.pyx:143-175](). [edb/server/compiler/compiler.py:224-240]().

### Cardinality Inference

The compiler performs sophisticated cardinality analysis to determine how many results a query will produce:

```mermaid
flowchart TD
    Set["IR Set"] --> InferBase["Infer base cardinality"]
    InferBase --> PropagateUp["Propagate up"]
    PropagateUp --> PropagateDown["Propagate down"]
    PropagateDown --> Finalize["Finalize cardinality"]
    
    subgraph "Cardinality Classes"
        AT_MOST_ONE["AT_MOST_ONE (0 or 1)"]
        ONE["ONE (exactly 1)"]
        AT_LEAST_ONE["AT_LEAST_ONE (1 or more)"]
        MANY["MANY (0 or more)"]
    end
```

Sources: [edb/edgeql/compiler/inference/cardinality.py:40-90](). [edb/edgeql/compiler/inference/cardinality.py:68-85]().

### SQL Statement Generation

For DML statements (INSERT, UPDATE, DELETE), the compiler generates sophisticated CTE-based SQL:

```mermaid
flowchart TD
    DMLStmt["DML IR Statement"] --> InitDML["Initialize DML statement"]
    InitDML --> GenDMLMap["Generate DML map for types"]
    GenDMLMap --> UnionDML["Union DML relations"]
    UnionDML --> WrapDML["Wrap final query"]
    
    subgraph "DML Generation"
        GenInsert["Generate INSERT"]
        GenUpdate["Generate UPDATE"]
        GenDelete["Generate DELETE"]
    end
    
    GenDMLMap --> GenInsert
    GenDMLMap --> GenUpdate
    GenDMLMap --> GenDelete
```

Sources: [edb/pgsql/compiler/dml.py:82-180](). [edb/pgsql/compiler/dml.py:240-360]().

## Conclusion

EdgeDB's compiler infrastructure transforms high-level EdgeQL queries into optimized PostgreSQL queries through a sophisticated compilation pipeline. The system uses an intermediate representation (IR) to bridge the semantic gap between EdgeQL and SQL, allowing for powerful optimizations and type safety. The compiler infrastructure is a key component that enables EdgeDB to provide its powerful and expressive query language while leveraging PostgreSQL's robust storage engine.

---

# Page: Parser System

# Parser System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [edb/edgeql-parser/Cargo.toml](edb/edgeql-parser/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-derive/Cargo.toml](edb/edgeql-parser/edgeql-parser-derive/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-python/Cargo.toml](edb/edgeql-parser/edgeql-parser-python/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-python/src/pynormalize.rs](edb/edgeql-parser/edgeql-parser-python/src/pynormalize.rs)
- [edb/edgeql-parser/src/hash.rs](edb/edgeql-parser/src/hash.rs)
- [edb/edgeql-parser/src/keywords.rs](edb/edgeql-parser/src/keywords.rs)
- [edb/edgeql-parser/src/lib.rs](edb/edgeql-parser/src/lib.rs)
- [edb/edgeql-parser/src/preparser.rs](edb/edgeql-parser/src/preparser.rs)
- [edb/edgeql-parser/src/schema_file.rs](edb/edgeql-parser/src/schema_file.rs)
- [edb/edgeql-parser/src/tokenizer.rs](edb/edgeql-parser/src/tokenizer.rs)
- [edb/edgeql-parser/tests/preparser.rs](edb/edgeql-parser/tests/preparser.rs)
- [edb/edgeql-parser/tests/tokenizer.rs](edb/edgeql-parser/tests/tokenizer.rs)
- [edb/edgeql/parser/grammar/keywords.py](edb/edgeql/parser/grammar/keywords.py)
- [edb/edgeql/parser/grammar/statements.py](edb/edgeql/parser/grammar/statements.py)
- [edb/graphql-rewrite/Cargo.toml](edb/graphql-rewrite/Cargo.toml)
- [edb/graphql-rewrite/src/lib.rs](edb/graphql-rewrite/src/lib.rs)
- [edb/server/compiler/status.py](edb/server/compiler/status.py)
- [tests/test_edgeql_expressions.py](tests/test_edgeql_expressions.py)
- [tests/test_edgeql_functions.py](tests/test_edgeql_functions.py)
- [tests/test_edgeql_select.py](tests/test_edgeql_select.py)
- [tests/test_edgeql_syntax.py](tests/test_edgeql_syntax.py)
- [tests/test_schema_syntax.py](tests/test_schema_syntax.py)

</details>



The Parser System is responsible for transforming EdgeQL queries from raw text into structured Abstract Syntax Trees (ASTs) that can be processed by the EdgeDB query execution engine. It serves as the first stage in the query processing pipeline, focusing on the lexical and syntactic analysis of EdgeQL code. For information about subsequent processing stages, see [Intermediate Representation (IR)](#5.2) and [PostgreSQL Code Generation](#5.3).

## Architecture Overview

The EdgeDB Parser System follows a multi-stage pipeline design, with components primarily implemented in Rust for performance, while providing Python bindings for integration with the rest of the EdgeDB system.

```mermaid
flowchart TD
    InputText["Raw EdgeQL Query"] --> Tokenizer["Tokenizer (Rust)"]
    Tokenizer --> TokenStream["Token Stream"]
    TokenStream --> PreParser["Pre-Parser (Rust)"]
    PreParser --> ValidatedTokens["Validated Tokens"]
    ValidatedTokens --> Parser["Parser (Python)"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> Validator["Validator"]
    Validator --> ValidatedAST["Validated AST"]
    ValidatedAST --> Normalizer["Normalizer"]
    Normalizer --> ProcessedAST["Processed AST"]
    ProcessedAST --> Compiler["Compiler Infrastructure"]
```

Sources: `edb/edgeql-parser/src/tokenizer.rs`, `edb/edgeql-parser/src/preparser.rs`, `edb/edgeql/parser/grammar/statements.py`, `edb/edgeql-parser/src/validation.rs`

## Tokenizer Component

The tokenizer is implemented in Rust and serves as the initial stage of query processing. It converts raw text into a stream of tokens, each with a type, value, and position information.

### Token Types

The tokenizer recognizes a diverse set of tokens defined in the `Kind` enum:

| Token Type | Examples | Description |
|------------|---------|-------------|
| Operators | `:=`, `+=`, `->`, `??`, `::` | Operators for assignment, arithmetic, comparison |
| Punctuation | `,`, `;`, `.`, `()`, `{}` | Structural elements |
| Keywords | `SELECT`, `UPDATE`, `WITH` | Language keywords with special meaning |
| Identifiers | `User`, `todo_list` | Names of variables, types, and objects |
| Literals | `"hello"`, `42`, `3.14` | String, integer, float, and other constant values |
| Special | `EOI`, `Parameter` | Special tokens like end-of-input |

Sources: `edb/edgeql-parser/src/tokenizer.rs:71-138`

### Tokenization Process

The tokenizer handles complex syntactic elements including:

- String literals with proper escaping
- Numeric literals (integers, floats, decimals, bigints)
- Backtick-quoted identifiers for reserved words
- Operators including multi-character ones (`:=`, `??`)
- Comments and whitespace
- String interpolation with nested expressions

```mermaid
flowchart TD
    Start["Start Tokenizing"] --> NextChar["Get Next Character"]
    NextChar --> IsEOF{"End of Input?"}
    IsEOF -->|"Yes"| EndToken["Return EOI Token"]
    IsEOF -->|"No"| IsWhitespace{"Is Whitespace?"}
    IsWhitespace -->|"Yes"| SkipWS["Skip Whitespace"] --> NextChar
    IsWhitespace -->|"No"| IsComment{"Is Comment?"}
    IsComment -->|"Yes"| SkipComment["Skip Comment"] --> NextChar
    IsComment -->|"No"| TokenStart["Determine Token Type"]
    
    TokenStart --> StringCase{"String Literal?"}
    StringCase -->|"Yes"| ReadString["Read String"] --> ReturnToken["Return Token"]
    
    StringCase -->|"No"| NumberCase{"Numeric?"}
    NumberCase -->|"Yes"| ReadNumber["Read Number"] --> ReturnToken
    
    NumberCase -->|"No"| IdentCase{"Identifier?"}
    IdentCase -->|"Yes"| ReadIdent["Read Identifier"] 
    ReadIdent --> IsKeyword{"Is Keyword?"}
    IsKeyword -->|"Yes"| ReturnKeyword["Return Keyword Token"]
    IsKeyword -->|"No"| ReturnIdent["Return Identifier Token"]
    
    IdentCase -->|"No"| OperatorCase{"Operator?"}
    OperatorCase -->|"Yes"| ReadOperator["Read Operator"] --> ReturnToken
    OperatorCase -->|"No"| OtherToken["Process Other Token"] --> ReturnToken
    
    ReturnToken --> UpdatePos["Update Position"] --> NextChar
    ReturnKeyword --> UpdatePos
    ReturnIdent --> UpdatePos
```

Sources: `edb/edgeql-parser/src/tokenizer.rs:173-331`, `edb/edgeql-parser/tests/tokenizer.rs`

## Keywords and Grammar

EdgeQL has a structured keyword system and grammar that define the language syntax.

### Keyword Categories

Keywords in EdgeQL are categorized into four types:

| Category | Description | Examples |
|----------|-------------|----------|
| Unreserved Keywords | Can be used as identifiers | `abstract`, `alias`, `first` |
| Partial Reserved | Reserved in specific contexts | `except`, `intersect`, `union` |
| Future Reserved | Reserved for future use | `match`, `window`, `begin` |
| Current Reserved | Cannot be used as identifiers | `select`, `insert`, `with` |

Sources: `edb/edgeql-parser/src/keywords.rs:3-208`, `edb/edgeql/parser/grammar/keywords.py`

### Grammar System

The EdgeQL grammar is defined using a recursive descent parser in Python, with grammar rules for:

- Data manipulation queries (SELECT, INSERT, UPDATE, DELETE)
- Schema definition language (CREATE, ALTER, DROP)
- Transaction control (START TRANSACTION, COMMIT, ROLLBACK)
- Session management
- Extensions and modules

```mermaid
graph TD
    subgraph "Grammar Components"
        Statements["Statements (statements.py)"]
        Expressions["Expressions (expressions.py)"]
        Precedence["Operator Precedence (precedence.py)"]
        Keywords["Keywords (keywords.py)"]
        Tokens["Token Definitions (tokens.py)"]
    end
    
    subgraph "Parser Components"
        Grammar["Grammar Parser"]
        ASTNodes["AST Node Classes"]
        Parser["EdgeQL Parser"]
    end
    
    Keywords --> Tokens
    Tokens --> Expressions
    Precedence --> Expressions
    Expressions --> Statements
    
    Statements --> Grammar
    Grammar --> ASTNodes
    ASTNodes --> Parser
```

Sources: `edb/edgeql/parser/grammar/statements.py`, `edb/edgeql/parser/grammar/keywords.py`, `tests/test_edgeql_syntax.py`

## Pre-parser Component

The pre-parser is a lightweight pass implemented in Rust that identifies statement boundaries and performs initial validation.

### Statement Separation

The pre-parser identifies complete statements by:
- Finding semicolons that terminate statements
- Tracking balanced brackets and parentheses
- Skipping semicolons inside string literals and comments
- Handling multi-line statements

This allows EdgeDB to correctly process multiple statements and provide proper error messages for unbalanced delimiters.

Sources: `edb/edgeql-parser/src/preparser.rs:11-139`, `edb/edgeql-parser/tests/preparser.rs`

### Continuation Support

The pre-parser supports parsing incomplete fragments, enabling:
- Incremental parsing for interactive shells
- Streaming inputs
- Partial query validation

It can return a continuation state that can be used to resume parsing when more input is available.

Sources: `edb/edgeql-parser/src/preparser.rs:3-8`, `edb/edgeql-parser/tests/preparser.rs`

## Python Integration

The parser system is primarily implemented in Rust for performance but provides comprehensive Python bindings for integration with EdgeDB's Python codebase.

### Integration Architecture

```mermaid
graph TD
    subgraph "Rust Components"
        Tokenizer["Tokenizer\n(tokenizer.rs)"]
        PreParser["Pre-Parser\n(preparser.rs)"]
        Validator["Validator\n(validation.rs)"]
        HashModule["Query Hash\n(hash.rs)"]
    end
    
    subgraph "Python Bindings"
        PyEdgeQL["Python EdgeQL Module"]
        PyTokenizer["Token Interface"]
        PyParser["Parser Interface"]
        PyNormalizer["Normalizer Interface"]
    end
    
    subgraph "EdgeDB Core"
        Compiler["Compiler Infrastructure"]
        QueryProcessor["Query Processor"]
        IRGenerator["IR Generator"]
    end
    
    Tokenizer --> PyTokenizer
    PreParser --> PyTokenizer
    Validator --> PyTokenizer
    HashModule --> PyNormalizer
    
    PyTokenizer --> PyEdgeQL
    PyParser --> PyEdgeQL
    PyNormalizer --> PyEdgeQL
    
    PyEdgeQL --> Compiler
    Compiler --> IRGenerator
    IRGenerator --> QueryProcessor
```

Sources: `edb/edgeql-parser/edgeql-parser-python/src/lib.rs`, `edb/edgeql-parser/edgeql-parser-python/src/pynormalize.rs`

### Query Normalization

The normalizer prepares queries for efficient execution by:
- Standardizing query representations
- Extracting parameters
- Creating query identifiers for caching
- Validating literal values

This enables EdgeDB to reuse compiled queries and efficiently handle parametrized queries.

Sources: `edb/edgeql-parser/edgeql-parser-python/src/pynormalize.rs:18-72`, `edb/edgeql-parser/edgeql-parser-python/Cargo.toml`

## Error Handling and Validation

The parser provides comprehensive error handling and validation to ensure queries are syntactically and semantically correct.

### Error Types and Reporting

The parser generates detailed error messages with:
- Precise position information (line and column)
- Descriptive error messages
- Suggestions for corrections
- Different error types for various issues (syntax errors, validation errors)

For example, when encountering an invalid escape sequence in a string literal, the parser reports the exact position and nature of the error.

Sources: `edb/edgeql-parser/src/tokenizer.rs:41-68`, `tests/test_edgeql_syntax.py`

### Validation Pipeline

After parsing, tokens and AST nodes undergo validation to ensure:
- Literals have valid values
- Identifiers follow naming rules
- Keywords are used correctly
- String interpolation is well-formed
- General syntax is correct

Sources: `edb/edgeql-parser/src/validation.rs`, `tests/test_edgeql_syntax.py`

## Schema File Validation

The parser system includes special handling for schema files, with enhanced validation for:
- Balanced brackets and parentheses
- Proper nesting of schema elements
- Module and declaration structure

This ensures that schema definitions are well-formed before being processed.

Sources: `edb/edgeql-parser/src/schema_file.rs`, `tests/test_schema_syntax.py`

## Integration with Query Processing Pipeline

The Parser System is the entry point for query processing in EdgeDB. The parsed AST is passed to the compiler infrastructure, which transforms it through intermediate representations and eventually into PostgreSQL queries.

For more details on subsequent stages, see [Intermediate Representation (IR)](#5.2) and [PostgreSQL Code Generation](#5.3).

Sources: `edb/server/compiler/status.py`, `tests/test_edgeql_expressions.py`, `tests/test_edgeql_select.py`

---

# Page: Intermediate Representation (IR)

# Intermediate Representation (IR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/edgeql/compiler/__init__.py](edb/edgeql/compiler/__init__.py)
- [edb/edgeql/compiler/conflicts.py](edb/edgeql/compiler/conflicts.py)
- [edb/edgeql/compiler/context.py](edb/edgeql/compiler/context.py)
- [edb/edgeql/compiler/expr.py](edb/edgeql/compiler/expr.py)
- [edb/edgeql/compiler/func.py](edb/edgeql/compiler/func.py)
- [edb/edgeql/compiler/inference/cardinality.py](edb/edgeql/compiler/inference/cardinality.py)
- [edb/edgeql/compiler/polyres.py](edb/edgeql/compiler/polyres.py)
- [edb/edgeql/compiler/schemactx.py](edb/edgeql/compiler/schemactx.py)
- [edb/edgeql/compiler/setgen.py](edb/edgeql/compiler/setgen.py)
- [edb/edgeql/compiler/stmt.py](edb/edgeql/compiler/stmt.py)
- [edb/edgeql/compiler/stmtctx.py](edb/edgeql/compiler/stmtctx.py)
- [edb/edgeql/compiler/viewgen.py](edb/edgeql/compiler/viewgen.py)
- [edb/ir/ast.py](edb/ir/ast.py)
- [edb/ir/typeutils.py](edb/ir/typeutils.py)
- [edb/ir/utils.py](edb/ir/utils.py)
- [edb/pgsql/compiler/__init__.py](edb/pgsql/compiler/__init__.py)
- [edb/pgsql/compiler/clauses.py](edb/pgsql/compiler/clauses.py)
- [edb/pgsql/compiler/context.py](edb/pgsql/compiler/context.py)
- [edb/pgsql/compiler/dml.py](edb/pgsql/compiler/dml.py)
- [edb/pgsql/compiler/expr.py](edb/pgsql/compiler/expr.py)
- [edb/pgsql/compiler/pathctx.py](edb/pgsql/compiler/pathctx.py)
- [edb/pgsql/compiler/relctx.py](edb/pgsql/compiler/relctx.py)
- [edb/pgsql/compiler/relgen.py](edb/pgsql/compiler/relgen.py)
- [edb/pgsql/compiler/stmt.py](edb/pgsql/compiler/stmt.py)
- [edb/tools/toy_eval_model.py](edb/tools/toy_eval_model.py)
- [tests/schemas/cards_ir_inference.esdl](tests/schemas/cards_ir_inference.esdl)
- [tests/schemas/insert.esdl](tests/schemas/insert.esdl)
- [tests/test_edgeql_delete.py](tests/test_edgeql_delete.py)
- [tests/test_edgeql_insert.py](tests/test_edgeql_insert.py)
- [tests/test_edgeql_ir_card_inference.py](tests/test_edgeql_ir_card_inference.py)
- [tests/test_edgeql_scope.py](tests/test_edgeql_scope.py)
- [tests/test_edgeql_update.py](tests/test_edgeql_update.py)
- [tests/test_eval_model.py](tests/test_eval_model.py)
- [tests/test_eval_model_group.py](tests/test_eval_model_group.py)
- [tests/test_indexes.py](tests/test_indexes.py)

</details>



The Intermediate Representation (IR) is a core component in EdgeDB's query processing pipeline that sits between the EdgeQL query language and the backend code generation (primarily PostgreSQL SQL). It provides a structured, typed representation of queries that has been processed through semantic analysis but not yet translated to a specific backend dialect. For information about how the IR is consumed to generate PostgreSQL code, see [PostgreSQL Code Generation](#5.3).

## Overview of IR in the Query Pipeline

The IR serves several critical roles in EdgeDB's architecture:

1. It decouples the frontend language (EdgeQL) from the backend implementation
2. It provides a common foundation for semantic analysis, including type and cardinality inference
3. It enables query optimization independent of the backend
4. It captures the complete semantic meaning of a query in a structured form

```mermaid
flowchart TD
    subgraph "Frontend"
        EdgeQL["EdgeQL Query"]
        EQLAST["EdgeQL AST"]
    end
    
    subgraph "Intermediate Layer"
        IR["IR Tree"]
        ScopeTree["Scope Tree"]
        TypeInfo["Type Information"]
        CardInfo["Cardinality Information"]
    end
    
    subgraph "Backend"
        PgSQLGen["PostgreSQL Generator"]
        PgSQL["PostgreSQL Query"]
    end
    
    EdgeQL --> EQLAST
    EQLAST --> IR
    IR <--> ScopeTree
    IR <--> TypeInfo
    IR <--> CardInfo
    IR --> PgSQLGen
    PgSQLGen --> PgSQL
```

Sources: [edb/ir/ast.py:20-63](). [edb/edgeql/compiler/__init__.py](), [edb/pgsql/compiler/__init__.py]()

## Core IR Components

### IR Set - The Central Structure

At the heart of EdgeDB's IR is the `Set` class, which represents a set of values with a common type. Almost every IR node is encapsulated as a `Set` instance, which contains metadata such as:

- `expr`: The specific expression node
- `typeref`: A reference to the type of the set
- `path_id`: A unique identifier for the path represented by this set
- `is_binding`: Whether this set represents a binding variable
- Cardinality information derived through inference

```mermaid
classDiagram
    class Set {
        +typeref: TypeRef
        +path_id: PathId
        +expr: Expr
        +is_binding: Optional[BindingKind]
        +is_schema_alias: bool
    }
    
    class Expr {
        <<abstract>>
    }
    
    class TypeRef {
        +id: UUID
        +name_hint: Name
        +material_type: Optional[TypeRef]
        +is_scalar: bool
        +is_view: bool
        +children: Optional[frozenset[TypeRef]]
    }
    
    class PathId {
        +namespace: Namespace
        +is_objtype_path(): bool
        +is_tuple_path(): bool
        +src_path(): Optional[PathId]
        +tgt_path(): PathId
    }
    
    Set --> Expr: contains
    Set --> TypeRef: refers to
    Set --> PathId: identified by
```

Sources: [edb/ir/ast.py:449-494](), [edb/ir/ast.py:120-202](), [edb/edgeql/compiler/setgen.py:87-127]()

### IR Expression Types

The IR has various expression types that represent different EdgeQL constructs:

```mermaid
classDiagram
    Expr <|-- Statement
    Expr <|-- Pointer
    Expr <|-- FunctionCall
    Expr <|-- TypeCast
    Expr <|-- OperatorCall
    Expr <|-- Tuple
    Expr <|-- Array
    Expr <|-- EmptySet
    Expr <|-- Constant
    Expr <|-- Parameter
    
    Statement <|-- SelectStmt
    Statement <|-- InsertStmt
    Statement <|-- UpdateStmt
    Statement <|-- DeleteStmt
    Statement <|-- GroupStmt
    
    class Statement {
        +result: Set
    }
    
    class SelectStmt {
        +where: Optional[Set]
        +orderby: Optional[list[SortExpr]]
        +offset: Optional[Set]
        +limit: Optional[Set]
    }
    
    class InsertStmt {
        +subject: Set
        +on_conflict: Optional[OnConflictClause]
    }
    
    class FunctionCall {
        +func_polymorphic: bool
        +args: list[CallArg]
        +typemod: TypeModifier
    }
    
    class Pointer {
        +source: Set
        +ptrref: BasePointerRef
        +direction: PointerDirection
        +expr: Optional[Expr]
    }
```

Sources: [edb/ir/ast.py:448-1840](), [edb/edgeql/compiler/stmt.py:100-162](), [edb/edgeql/compiler/expr.py:76-94]()

### Type References and Pointers

The IR uses `TypeRef` and `BasePointerRef` (with concrete implementations like `PointerRef`) to represent schema types and pointers (properties and links):

```mermaid
classDiagram
    class TypeRef {
        +id: UUID
        +name_hint: Name
        +material_type: Optional[TypeRef]
        +base_type: Optional[TypeRef]
        +children: Optional[frozenset[TypeRef]]
        +ancestors: Optional[frozenset[TypeRef]]
        +union: Optional[frozenset[TypeRef]]
        +is_scalar: bool
        +is_view: bool
        +is_abstract: bool
    }
    
    class BasePointerRef {
        <<abstract>>
        +name: QualName
        +out_source: TypeRef
        +out_target: TypeRef
        +out_cardinality: Cardinality
        +in_cardinality: Cardinality
        +is_computable: bool
        +has_properties: bool
    }
    
    class PointerRef {
        +id: UUID
    }
    
    class TypeIntersectionPointerRef {
        +optional: bool
        +is_empty: bool
        +is_subtype: bool
    }
    
    BasePointerRef <|-- PointerRef
    BasePointerRef <|-- TypeIntersectionPointerRef
    BasePointerRef <|-- TupleIndirectionPointerRef
```

Sources: [edb/ir/ast.py:120-202](), [edb/ir/ast.py:215-294](), [edb/ir/typeutils.py]()

## IR Generation Process

The transformation from EdgeQL AST to IR happens through a complex compilation process:

```mermaid
flowchart TD
    EQLAST["EdgeQL AST"] --> Dispatch["dispatch.compile()"]
    
    subgraph "Statement Types"
        SelectQ["qlast.SelectQuery"]
        InsertQ["qlast.InsertQuery"]
        UpdateQ["qlast.UpdateQuery"]
        DeleteQ["qlast.DeleteQuery"]
        ForQ["qlast.ForQuery"]
        GroupQ["qlast.GroupQuery"]
    end
    
    subgraph "Expression Types"
        Path["qlast.Path"]
        FuncCall["qlast.FunctionCall"]
        Op["qlast.OperatorCall"]
        Literal["qlast.Constant"]
        TypeCast["qlast.TypeCast"]
    end
    
    Dispatch --> SelectQ
    Dispatch --> InsertQ
    Dispatch --> UpdateQ
    Dispatch --> DeleteQ
    Dispatch --> ForQ
    Dispatch --> GroupQ
    
    Dispatch --> Path
    Dispatch --> FuncCall
    Dispatch --> Op
    Dispatch --> Literal
    Dispatch --> TypeCast
    
    SelectQ --> CompileSelect["compile_SelectQuery()"]
    InsertQ --> CompileInsert["compile_InsertQuery()"]
    Path --> CompilePath["compile_Path()"]
    FuncCall --> CompileFunc["compile_FunctionCall()"]
    
    CompileSelect --> InitStmt["init_stmt()"]
    CompileSelect --> CompileResult["compile_result_clause()"]
    CompileSelect --> FiniStmt["fini_stmt()"]
    
    CompilePath --> SetgenPath["setgen.compile_path()"]
    
    InitStmt --> IRStmt["irast.SelectStmt"]
    CompileResult --> IRSet["irast.Set"]
    FiniStmt --> FinalIR["Final IR"]
```

Sources: [edb/edgeql/compiler/stmt.py:100-162](), [edb/edgeql/compiler/setgen.py:310-767](), [edb/edgeql/compiler/dispatch.py]()

### Path Compilation

Path compilation is one of the most complex parts of IR generation:

```mermaid
flowchart TD
    PathExpr["qlast.Path"] --> CompilePath["compile_path()"]
    CompilePath --> ProcessFirstStep["Process first step"]
    ProcessFirstStep --> AnchorStep["Anchor/source step"]
    ProcessFirstStep --> TypeStep["Type reference"]
    
    AnchorStep --> PathTip["path_tip (initial Set)"]
    TypeStep --> PathTip
    
    PathTip --> ProcessRemainingSteps["Process remaining steps"]
    ProcessRemainingSteps --> PtrStep["Pointer step"]
    ProcessRemainingSteps --> TypeIntersection["Type intersection"]
    
    PtrStep --> ResolvePointer["resolve_ptr()"]
    ResolvePointer --> NewPointerSet["new pointer Set"]
    
    TypeIntersection --> ProcessIntersection["process_type_intersection()"]
    ProcessIntersection --> NewIntersectionSet["new intersection Set"]
    
    NewPointerSet --> FinalSet["Final path Set"]
    NewIntersectionSet --> FinalSet
```

Sources: [edb/edgeql/compiler/setgen.py:310-767](), [edb/edgeql/compiler/setgen.py:996-1102]()

## Path Identifiers and Scope Tree

The IR uses a combination of `PathId` objects and a scope tree to track the paths and their visibility in a query:

### PathId Structure

`PathId` uniquely identifies a path in the query and includes:
- A namespace (for handling correlated subqueries)
- Source and target path components
- Information about whether it represents an object type or tuple

```mermaid
flowchart TD
    PathId["PathId"]
    PathId --> Namespace["namespace: frozenset[str]"]
    PathId --> Steps["steps: tuple[PathStep, ...]"]
    
    Steps --> FirstStep["First PathStep (Source)"]
    Steps --> IntermediateSteps["Intermediate PathSteps"]
    Steps --> LastStep["Last PathStep (Target)"]
    
    PathStep["PathStep"]
    PathStep --> StepDir["direction: s_pointers.PointerDirection"]
    PathStep --> StepPtr["ptr_name: Optional[str]"]
    PathStep --> StepSource["source_ptr: bool"]
    PathStep --> StepTypeIntersection["type_intersection: Optional[TypeRef]"]
```

Sources: [edb/ir/pathid.py]()

### Scope Tree

The scope tree tracks which paths are visible at which points in a query:

```mermaid
flowchart TD
    ScopeTreeNode["ScopeTreeNode"]
    ScopeTreeNode --> Parent["parent: Optional[ScopeTreeNode]"]
    ScopeTreeNode --> Children["children: list[ScopeTreeNode]"]
    ScopeTreeNode --> PathIds["path_id_map: dict[PathId, PathId]"]
    ScopeTreeNode --> NamedChildren["named_children: dict[str, ScopeTreeNode]"]
    
    ScopeTreeNode --> FencedBool["fenced: bool"]
    ScopeTreeNode --> UnfenceBool["unfenced: bool"]
```

Sources: [edb/ir/scopetree.py]()

## Semantic Analysis in IR

After the initial IR is constructed, several analytical passes are performed:

### Type Inference

The IR includes a type system that tracks the types of all expressions. When a type isn't directly specified, type inference determines it based on context:

```mermaid
flowchart TD
    IR["Initial IR"] --> TypeInference["Type Inference"]
    TypeInference --> TypedIR["Typed IR"]
    
    TypeInference --> PolyRes["Polymorphic Resolution"]
    TypeInference --> TypeChecking["Type Checking"]
    TypeInference --> TypeCasting["Implicit Type Casting"]
    
    PolyRes --> FuncPolyRes["Function Polymorphism"]
    PolyRes --> OpPolyRes["Operator Polymorphism"]
    
    TypeChecking --> ComparisonTypeChk["Comparison Type Compatibility"]
    TypeChecking --> AssignmentTypeChk["Assignment Type Compatibility"]
```

Sources: [edb/edgeql/compiler/inference/cardinality.py](), [edb/edgeql/compiler/inference/types.py](), [edb/edgeql/compiler/polyres.py]()

### Cardinality Inference

Cardinality inference analyzes the IR to determine the cardinality of each set (one, at_most_one, many, or at_least_one):

```mermaid
flowchart TD
    TypedIR["Typed IR"] --> CardInference["Cardinality Inference"]
    CardInference --> CardinalityIR["IR with Cardinality"]
    
    CardInference --> StatementCard["Statement Cardinality"]
    CardInference --> ExprCard["Expression Cardinality"]
    CardInference --> OperationCard["Operation Cardinality"]
    
    StatementCard --> SelectCard["SELECT Cardinality"]
    StatementCard --> ForCard["FOR Cardinality"]
    StatementCard --> GroupCard["GROUP Cardinality"]
    
    ExprCard --> PathCard["Path Cardinality"]
    ExprCard --> FunctionCard["Function Call Cardinality"]
    ExprCard --> OperatorCard["Operator Call Cardinality"]
    
    OperationCard --> CartesianCard["Cartesian Product Cardinality"]
    OperationCard --> UnionCard["Union Cardinality"]
    OperationCard --> OptionalCard["Optional Cardinality"]
```

Sources: [edb/edgeql/compiler/inference/cardinality.py:20-173](), [edb/edgeql/compiler/inference/cardinality.py:226-1546]()

## Example IR for a Simple Query

To understand how EdgeQL becomes IR, consider a simple query:

```edgeql
SELECT User {
    name,
    owned_cards := (
        SELECT Card {
            name
        }
        FILTER Card.owner = User
    )
}
FILTER User.name = 'Alice'
```

This is transformed into an IR structure (simplified):

```mermaid
flowchart TD
    SelectStmt["SelectStmt"] --> ResultSet["Set(typeref=User)"]
    SelectStmt --> WhereSet["Set(typeref=bool)"]
    
    ResultSet --> ShapeEl1["ShapeElement(name)"]
    ResultSet --> ShapeEl2["ShapeElement(owned_cards)"]
    
    ShapeEl2 --> SubSelectStmt["SelectStmt"]
    SubSelectStmt --> SubResultSet["Set(typeref=Card)"]
    SubSelectStmt --> SubWhereSet["Set(typeref=bool)"]
    
    SubResultSet --> SubShapeEl["ShapeElement(name)"]
    
    WhereSet --> EqOp["OperatorCall(=)"]
    EqOp --> NamePath["Set(User.name)"]
    EqOp --> StrConst["Constant('Alice')"]
    
    SubWhereSet --> SubEqOp["OperatorCall(=)"]
    SubEqOp --> OwnerPath["Set(Card.owner)"]
    SubEqOp --> UserRef["Set(User)"]
```

Sources: [edb/edgeql/compiler/stmt.py:100-162](), [edb/edgeql/compiler/viewgen.py:126-174]()

## IR to PostgreSQL Compilation Process

Once the IR is fully constructed and analyzed, it's compiled to PostgreSQL queries through a sophisticated process in the PostgreSQL compiler:

```mermaid
flowchart TD
    IR["IR Tree"] --> RelGen["relgen.compile_ir_to_sql()"]
    RelGen --> PgAST["PostgreSQL AST"]
    PgAST --> SqlText["SQL Text"]
    
    RelGen --> GetSetRVar["get_set_rvar()"]
    GetSetRVar --> ProcessSet["_get_expr_set_rvar()"]
    
    ProcessSet --> ProcessPath["process_set_as_path()"]
    ProcessSet --> ProcessSelect["process_set_as_select()"]
    ProcessSet --> ProcessInsert["process_set_as_insert()"]
    ProcessSet --> ProcessUpdate["process_set_as_update()"]
    
    ProcessPath --> NewRelRVar["new_rel_rvar()"]
    ProcessPath --> NewRootRVar["new_root_rvar()"]
    
    ProcessSelect --> CompileSelect["compile_select_stmt()"]
    ProcessInsert --> CompileInsert["compile_insert_stmt()"]
    
    CompileSelect --> PgSelect["pgast.SelectStmt"]
    CompileInsert --> PgInsert["pgast.InsertStmt"]
```

Sources: [edb/pgsql/compiler/relgen.py:159-267](), [edb/pgsql/compiler/relgen.py:1103-1212](), [edb/pgsql/compiler/dml.py:83-180]()

## Path Context Management

One of the most complex aspects of IR to SQL compilation is path context management, which maps IR `PathId` objects to SQL range variables and expressions:

```mermaid
flowchart TD
    PathId["IR PathId"] --> PathCtx["pathctx module"]
    
    PathCtx --> GetPathVar["get_path_var()"]
    PathCtx --> GetPathRVar["get_path_rvar()"]
    PathCtx --> PutPathBond["put_path_bond()"]
    
    GetPathVar --> GetPathValue["get_path_value_var()"]
    GetPathVar --> GetPathIdentity["get_path_identity_var()"]
    GetPathVar --> GetPathOutput["get_path_output()"]
    
    PutPathBond --> UpdateScope["Update path scope"]
    
    GetPathValue --> SqlExpr["SQL Expression"]
    GetPathIdentity --> SqlExpr
    GetPathOutput --> SqlExpr
```

Sources: [edb/pgsql/compiler/pathctx.py](), [edb/pgsql/compiler/relctx.py:162-226]()

## Conclusion

EdgeDB's Intermediate Representation serves as the crucial layer between the high-level EdgeQL language and the backend PostgreSQL database. It captures the complete semantic meaning of queries in a structured way that enables sophisticated analysis and optimization. The IR's design allows EdgeDB to implement advanced features like type inference, cardinality tracking, and complex query transformations while maintaining a clean separation between the frontend language and backend implementation.

Sources: [edb/ir/ast.py](), [edb/edgeql/compiler/setgen.py](), [edb/pgsql/compiler/relgen.py]()

---

# Page: PostgreSQL Code Generation

# PostgreSQL Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [MANIFEST.in](MANIFEST.in)
- [edb/cli/.gitignore](edb/cli/.gitignore)
- [edb/edgeql/compiler/__init__.py](edb/edgeql/compiler/__init__.py)
- [edb/edgeql/compiler/conflicts.py](edb/edgeql/compiler/conflicts.py)
- [edb/edgeql/compiler/context.py](edb/edgeql/compiler/context.py)
- [edb/edgeql/compiler/expr.py](edb/edgeql/compiler/expr.py)
- [edb/edgeql/compiler/func.py](edb/edgeql/compiler/func.py)
- [edb/edgeql/compiler/inference/cardinality.py](edb/edgeql/compiler/inference/cardinality.py)
- [edb/edgeql/compiler/polyres.py](edb/edgeql/compiler/polyres.py)
- [edb/edgeql/compiler/schemactx.py](edb/edgeql/compiler/schemactx.py)
- [edb/edgeql/compiler/setgen.py](edb/edgeql/compiler/setgen.py)
- [edb/edgeql/compiler/stmt.py](edb/edgeql/compiler/stmt.py)
- [edb/edgeql/compiler/stmtctx.py](edb/edgeql/compiler/stmtctx.py)
- [edb/edgeql/compiler/viewgen.py](edb/edgeql/compiler/viewgen.py)
- [edb/ir/ast.py](edb/ir/ast.py)
- [edb/ir/typeutils.py](edb/ir/typeutils.py)
- [edb/ir/utils.py](edb/ir/utils.py)
- [edb/lib/ext/pg_trgm.edgeql](edb/lib/ext/pg_trgm.edgeql)
- [edb/pgsql/ast.py](edb/pgsql/ast.py)
- [edb/pgsql/codegen.py](edb/pgsql/codegen.py)
- [edb/pgsql/compiler/__init__.py](edb/pgsql/compiler/__init__.py)
- [edb/pgsql/compiler/clauses.py](edb/pgsql/compiler/clauses.py)
- [edb/pgsql/compiler/context.py](edb/pgsql/compiler/context.py)
- [edb/pgsql/compiler/dml.py](edb/pgsql/compiler/dml.py)
- [edb/pgsql/compiler/expr.py](edb/pgsql/compiler/expr.py)
- [edb/pgsql/compiler/pathctx.py](edb/pgsql/compiler/pathctx.py)
- [edb/pgsql/compiler/relctx.py](edb/pgsql/compiler/relctx.py)
- [edb/pgsql/compiler/relgen.py](edb/pgsql/compiler/relgen.py)
- [edb/pgsql/compiler/stmt.py](edb/pgsql/compiler/stmt.py)
- [edb/pgsql/parser/ast_builder.py](edb/pgsql/parser/ast_builder.py)
- [edb/pgsql/resolver/__init__.py](edb/pgsql/resolver/__init__.py)
- [edb/pgsql/resolver/command.py](edb/pgsql/resolver/command.py)
- [edb/pgsql/resolver/context.py](edb/pgsql/resolver/context.py)
- [edb/pgsql/resolver/dispatch.py](edb/pgsql/resolver/dispatch.py)
- [edb/pgsql/resolver/expr.py](edb/pgsql/resolver/expr.py)
- [edb/pgsql/resolver/range_var.py](edb/pgsql/resolver/range_var.py)
- [edb/pgsql/resolver/relation.py](edb/pgsql/resolver/relation.py)
- [edb/pgsql/resolver/static.py](edb/pgsql/resolver/static.py)
- [edb/server/compiler/sql.py](edb/server/compiler/sql.py)
- [tests/schemas/cards_ir_inference.esdl](tests/schemas/cards_ir_inference.esdl)
- [tests/schemas/insert.esdl](tests/schemas/insert.esdl)
- [tests/schemas/movies.esdl](tests/schemas/movies.esdl)
- [tests/test_edgeql_delete.py](tests/test_edgeql_delete.py)
- [tests/test_edgeql_insert.py](tests/test_edgeql_insert.py)
- [tests/test_edgeql_ir_card_inference.py](tests/test_edgeql_ir_card_inference.py)
- [tests/test_edgeql_scope.py](tests/test_edgeql_scope.py)
- [tests/test_edgeql_update.py](tests/test_edgeql_update.py)
- [tests/test_indexes.py](tests/test_indexes.py)
- [tests/test_sql_dml.py](tests/test_sql_dml.py)
- [tests/test_sql_parse.py](tests/test_sql_parse.py)
- [tests/test_sql_query.py](tests/test_sql_query.py)

</details>



This page documents the PostgreSQL code generation system in EdgeDB, which is responsible for translating EdgeDB's intermediate representation (IR) into executable PostgreSQL queries. The system is a key component in EdgeDB's query execution pipeline, sitting between the IR generation step (see [Intermediate Representation (IR)](#5.2)) and the actual execution of SQL in PostgreSQL.

## Overview

EdgeDB is built on top of PostgreSQL but provides its own data model and query language (EdgeQL). To execute EdgeQL queries, EdgeDB compiles them through multiple stages:

1. EdgeQL parsing into an abstract syntax tree (AST)
2. Compilation of AST into an intermediate representation (IR)
3. Generation of PostgreSQL queries from IR
4. Execution of these queries on a PostgreSQL backend

This document focuses on step 3: the conversion of EdgeDB's IR into executable PostgreSQL queries.

```mermaid
flowchart TD
    subgraph "EdgeQL Query Processing"
        EdgeQL["EdgeQL Query"] --> Parser["EdgeQL Parser"]
        Parser --> Compiler["EdgeQL Compiler"]
        Compiler --> IR["Intermediate Representation"]
        IR --> PgCompiler["PostgreSQL Compiler"]
        PgCompiler --> PgSQL["PostgreSQL Query"]
        PgSQL --> Executor["Query Executor"]
    end
    
    subgraph "PostgreSQL Code Generation"
        direction LR
        IR2["Intermediate\nRepresentation"] --> RelGen["relgen.py\nRelation Generator"]
        RelGen -->|"PathRangeVar"| RelCtx["relctx.py\nRelation Context"]
        RelGen -->|"DML"| DMLGen["dml.py\nDML Generator"]
        RelGen --> PathCtx["pathctx.py\nPath Context"]
        RelGen --> Output["output.py\nOutput Translation"]
        DMLGen --> PgAst["PostgreSQL AST"]
        RelCtx --> PgAst
        PathCtx --> PgAst
        Output --> PgAst
        PgAst --> Codegen["codegen.py\nSQL Generation"]
        Codegen --> SQL["SQL Text"]
    end
    
    IR ==> IR2
    SQL ==> PgSQL
```

Sources: [edb/pgsql/compiler/relgen.py:20-25](). [edb/pgsql/compiler/dml.py:20-31](). [edb/edgeql/compiler/stmt.py:20-21]()

## Core Components

### Path Range Variables (RVars)

Path Range Variables (RVars) are the fundamental abstraction used to represent relations in the PostgreSQL query generation process. They are wrappers around table references, subqueries, or CTEs and include additional metadata to track how they relate to the original EdgeDB data model.

The central function of the PostgreSQL code generation system is `get_set_rvar`, which translates an IR Set into a PostgreSQL PathRangeVar:

```mermaid
flowchart TD
    subgraph "IR to PostgreSQL Translation"
        IRSet["irast.Set"] --> GetSetRvar["get_set_rvar()"]
        GetSetRvar --> LookupRvar["_lookup_set_rvar()"]
        LookupRvar -->|"exists"| ExistingRvar["Return existing RVar"]
        LookupRvar -->|"not found"| CompileNew["Compile new relation"]
        
        CompileNew --> TopLevel{{"Is top level?"}}
        TopLevel -->|"yes"| ProcessTopLevel["_process_toplevel_query()"]
        TopLevel -->|"no"| ProcessRegular["Process in context"]

        ProcessRegular --> Optional{{"Is optional?"}}
        Optional -->|"yes"| PrepareOptional["prepare_optional_rel()"]
        Optional -->|"no"| CompileExpr["_get_expr_set_rvar()"]
        
        PrepareOptional --> CompileExpr
        CompileExpr --> Dispatcher["Type-based dispatch"]
        Dispatcher --> ProcessPath["process_set_as_path()"]
        Dispatcher --> ProcessRoot["process_set_as_root()"]
        Dispatcher --> ProcessEmpty["process_set_as_empty()"]
        Dispatcher --> ProcessPointer["process_set_as_pointer()"]
        Dispatcher --> OtherHandlers["...other handlers"]
        
        ProcessPath --> CreateRVar["Create PathRangeVar"]
        ProcessRoot --> CreateRVar
        ProcessEmpty --> CreateRVar
        ProcessPointer --> CreateRVar
        OtherHandlers --> CreateRVar
        
        CreateRVar --> FinalizeRVar["Finalize RVar"]
    end
```

Sources: [edb/pgsql/compiler/relgen.py:159-265](). [edb/pgsql/compiler/relgen.py:310-354]()

### PathID and Path Context

A PathID uniquely identifies a path in the EdgeDB query. The path context manages the relationship between PathIDs and their PostgreSQL representation. Key components:

- **PathID**: A symbolic identity for a path in the query
- **Path Aspects**: Different ways to represent a path (VALUE, SOURCE, IDENTITY)
- **Path Scope**: Tracks visibility of paths in different query scopes

The `pathctx` module provides functions to associate paths with RVars and extract values from RVars for the correct aspects of a path.

```mermaid
flowchart TD
    subgraph "Path Context Management"
        PathID["irast.PathId"] -->|"identify"| IrSet["irast.Set"]
        IrSet -->|"compile to"| PgRvar["pgast.PathRangeVar"]
        
        PgRvar --> ValueAspect["Path Aspect: VALUE"]
        PgRvar --> SourceAspect["Path Aspect: SOURCE"]
        PgRvar --> IdentityAspect["Path Aspect: IDENTITY"]
        
        ValueAspect -->|"put_path_value_var()"| PgQuery["PostgreSQL Query"]
        SourceAspect -->|"put_path_source_rvar()"| PgQuery
        IdentityAspect -->|"put_path_identity_var()"| PgQuery
        
        PgQuery -->|"get_path_value_var()"| ExtractValue["Extract value"]
        PgQuery -->|"get_path_source_rvar()"| ExtractSource["Extract source"]
        PgQuery -->|"get_path_identity_var()"| ExtractIdentity["Extract identity"]
    end
```

Sources: [edb/pgsql/compiler/pathctx.py:20-52](). [edb/pgsql/compiler/relctx.py:20-22]()

### DML Operations

For INSERT, UPDATE, and DELETE operations, the system generates more complex query structures using Common Table Expressions (CTEs). The key functions:

- `init_dml_stmt`: Prepares the query structure for a DML statement
- `gen_dml_cte`: Generates a CTE for a specific type in a DML statement
- `fini_dml_stmt`: Finalizes the DML statement with appropriate CTEs

```mermaid
flowchart TD
    subgraph "DML Query Generation"
        IRDml["irast.MutatingStmt"] --> InitDml["init_dml_stmt()"]
        InitDml --> RangeCte["Create range CTE\nfor UPDATE/DELETE"]
        InitDml --> TypeRefs["Get type references"]
        
        TypeRefs --> GenDmlCtes["gen_dml_cte() for each type"]
        GenDmlCtes --> InsertStmt["Generate INSERT stmt"]
        GenDmlCtes --> UpdateStmt["Generate UPDATE stmt"]
        GenDmlCtes --> DeleteStmt["Generate DELETE stmt"]
        
        InsertStmt --> DmlMap["DML CTEs Map"]
        UpdateStmt --> DmlMap
        DeleteStmt --> DmlMap
        
        DmlMap --> FiniDml["fini_dml_stmt()"]
        FiniDml --> GenUnion["gen_dml_union()"]
        GenUnion --> SetOverlays["Set relation overlays"]
        SetOverlays --> CompileOutput["Compile output"]
    end
```

Sources: [edb/pgsql/compiler/dml.py:83-179](). [edb/pgsql/compiler/dml.py:240-370]()

## Code Generation Process

The process of translating EdgeDB's IR into PostgreSQL queries involves several steps:

### 1. Initial Entry Point

The compiler enters the PostgreSQL code generation through the `generate_sql_statement` function, which creates initial query context and delegates to appropriate statement handlers (SELECT, INSERT, UPDATE, DELETE).

### 2. Statement-Level Processing

For each statement type, there are specialized handlers:

- **SELECT**: Calls `get_set_rvar` on the main result set
- **DML (INSERT/UPDATE/DELETE)**: Uses functions from `dml.py` to generate CTEs and manage the complexity of data manipulation

### 3. Set Processing

The heart of the compilation is the `get_set_rvar` function, which processes each IR Set:

```mermaid
flowchart TD
    subgraph "get_set_rvar Flow"
        direction TB
        Start["Start: get_set_rvar()"] --> FindExisting["Try to find existing RVar"]
        FindExisting --> Exists{{"Found?"}}
        
        Exists -->|"Yes"| ReturnExisting["Return existing RVar"]
        Exists -->|"No"| TopLevel{{"Is toplevel?"}}
        
        TopLevel -->|"Yes"| ProcessTopLevel["_process_toplevel_query()"]
        TopLevel -->|"No"| SetupScope["Set up compilation scope"]
        
        SetupScope --> Optional{{"Is set optional?"}}
        Optional -->|"Yes"| PrepareOptional["prepare_optional_rel()"]
        Optional -->|"No"| SkipOptional["Skip optional handling"]
        
        PrepareOptional --> CompileExpr["_get_expr_set_rvar()"]
        SkipOptional --> CompileExpr
        
        CompileExpr --> TypeDispatch["Dispatch based on expr type"]
        TypeDispatch --> PathHandler["process_set_as_path()"]
        TypeDispatch --> RootHandler["process_set_as_root()"]
        TypeDispatch --> OtherHandlers["...other handlers"]
        
        ProcessTopLevel --> ReturnTopLevel["Return top-level RVar"]
        PathHandler --> CreateRVar["Create and configure RVar"]
        RootHandler --> CreateRVar
        OtherHandlers --> CreateRVar
        
        CreateRVar --> OptWrapper{{"Was optional?"}}
        OptWrapper -->|"Yes"| FinalizeOpt["finalize_optional_rel()"]
        OptWrapper -->|"No"| SkipFinalizeOpt["Skip optional finalization"]
        
        FinalizeOpt --> IncludeRVars["_include_rvars()"]
        SkipFinalizeOpt --> IncludeRVars
        
        IncludeRVars --> End["Return final RVar"]
    end
```

Sources: [edb/pgsql/compiler/relgen.py:157-291](). [edb/pgsql/compiler/relgen.py:590-607]()

### 4. Relation Generation

For different types of IR expressions, different handlers are invoked:

- **Paths**: `process_set_as_path` generates SQL JOINs for links and properties
- **Root Types**: `process_set_as_root` creates references to base tables
- **Pointers**: `process_set_as_pointer` handles relationship traversal
- **Empty Sets**: `process_set_as_empty` creates empty relations
- **Functions and Operators**: Special handlers for function calls and operators

### 5. Query Assembly

The generated relation structures are assembled into a complete query with:

- **FROM clause**: Built from the RVars
- **WHERE clause**: Generated from filter conditions
- **GROUP BY, ORDER BY, LIMIT, OFFSET**: Added based on the IR
- **Output columns**: Set up according to the required path aspects

### 6. SQL Generation

Finally, the PostgreSQL AST is serialized to SQL text by the codegen module.

## DML Operation Specifics

### INSERT Statements

For INSERT operations, the system:
1. Creates a PathRangeVar for the target object type
2. Generates an INSERT statement with appropriate VALUES
3. Handles nested inserts through sub-queries or CTEs

```mermaid
sequenceDiagram
    participant EdgeQL as "EdgeQL INSERT"
    participant IR as "INSERT IR"
    participant DMLInit as "init_dml_stmt()"
    participant DMLGen as "gen_dml_cte()"
    participant PGInsert as "PostgreSQL INSERT"
    
    EdgeQL->>IR: Compile EdgeQL to IR
    IR->>DMLInit: Initialize DML statement
    DMLInit->>DMLGen: Generate INSERT CTE
    DMLGen->>PGInsert: Create INSERT statement
    PGInsert->>DMLGen: Return INSERT statement
    DMLGen->>DMLInit: Return CTE and RVar
    DMLInit->>IR: Return DML parts
    IR->>EdgeQL: Return result
```

Sources: [edb/pgsql/compiler/dml.py:253-269](). [edb/edgeql/compiler/stmt.py:450-463]()

### UPDATE Statements

For UPDATE operations, the system:
1. Creates a range CTE to identify rows to update
2. Generates an UPDATE statement for each concrete type
3. Sets up relation overlays to handle the updated rows

```mermaid
sequenceDiagram
    participant EdgeQL as "EdgeQL UPDATE"
    participant IR as "UPDATE IR"
    participant DMLInit as "init_dml_stmt()"
    participant RangeCTE as "get_dml_range()"
    participant DMLGen as "gen_dml_cte()"
    participant PGUpdate as "PostgreSQL UPDATE"
    
    EdgeQL->>IR: Compile EdgeQL to IR
    IR->>DMLInit: Initialize DML statement
    DMLInit->>RangeCTE: Create range CTE
    RangeCTE->>DMLInit: Return range CTE
    DMLInit->>DMLGen: Generate UPDATE CTE
    DMLGen->>PGUpdate: Create SELECT/UPDATE statement
    PGUpdate->>DMLGen: Return UPDATE statement
    DMLGen->>DMLInit: Return CTE and RVar
    DMLInit->>IR: Return DML parts
    IR->>EdgeQL: Return result
```

Sources: [edb/pgsql/compiler/dml.py:270-304](). [edb/edgeql/compiler/stmt.py:607-631]()

### DELETE Statements

For DELETE operations, the system:
1. Creates a range CTE to identify rows to delete
2. Generates a DELETE statement for each concrete type
3. Sets up relation overlays to handle the removed rows

```mermaid
sequenceDiagram
    participant EdgeQL as "EdgeQL DELETE"
    participant IR as "DELETE IR"
    participant DMLInit as "init_dml_stmt()"
    participant RangeCTE as "get_dml_range()"
    participant DMLGen as "gen_dml_cte()"
    participant PGDelete as "PostgreSQL DELETE"
    
    EdgeQL->>IR: Compile EdgeQL to IR
    IR->>DMLInit: Initialize DML statement
    DMLInit->>RangeCTE: Create range CTE
    RangeCTE->>DMLInit: Return range CTE
    DMLInit->>DMLGen: Generate DELETE CTE
    DMLGen->>PGDelete: Create DELETE statement
    PGDelete->>DMLGen: Return DELETE statement
    DMLGen->>DMLInit: Return CTE and RVar
    DMLInit->>IR: Return DML parts
    IR->>EdgeQL: Return result
```

Sources: [edb/pgsql/compiler/dml.py:294-304](). [edb/edgeql/compiler/stmt.py:722-745]()

## Handling Complex Queries

### Optional Sets

EdgeDB has the concept of optional paths, which must be handled specially in SQL generation. The system uses UNIONs with markers to implement optional path semantics.

```mermaid
flowchart TD
    subgraph "Optional Set Handling"
        direction TB
        Optional["Optional IR Set"] --> PrepareOpt["prepare_optional_rel()"]
        PrepareOpt --> Scope["Create scope relation"]
        PrepareOpt --> Target["Create target relation"]
        PrepareOpt --> Empty["Create empty relation"]
        
        Scope --> AddMarker1["Add marker = 1"]
        Empty --> AddMarker2["Add marker = 2"]
        
        AddMarker1 --> Union["UNION ALL"]
        AddMarker2 --> Union
        
        Union --> Window["Add window function\nfirst_value(marker) OVER ()"]
        Window --> Wrapper["Create wrapper query\nWHERE marker = first_value(marker)"]
        
        Wrapper --> FinalizeOpt["finalize_optional_rel()"]
    end
```

Sources: [edb/pgsql/compiler/relgen.py:590-740]()

### Type Intersection

EdgeDB allows filtering by type using the IS operator. This is implemented using PostgreSQL type joins or FILTER conditions.

```mermaid
flowchart TD
    subgraph "Type Intersection"
        TypeIntersect["Type Intersection IR"] --> Process["process_set_as_path_type_intersection()"]
        Process --> CheckEmpty{{"Is empty type?"}}
        
        CheckEmpty -->|"Yes"| EmptyRel["Create empty relation"]
        CheckEmpty -->|"No"| SourceVisible{{"Is source visible?"}}
        
        SourceVisible -->|"Yes"| DirectJoin["Create direct intersection join"]
        SourceVisible -->|"No"| SubQuery["Use source relation with type filter"]
        
        DirectJoin --> TypeRVar["Create type range var"]
        SubQuery --> TypeRVar
        
        TypeRVar --> IntersectionRVar["Create intersection range var"]
        IntersectionRVar --> FinalRVar["Create final result RVar"]
    end
```

Sources: [edb/pgsql/compiler/relgen.py:956-1071]()

## Optimization Techniques

The PostgreSQL code generator employs several optimization techniques:

1. **RVar Caching**: Avoids regenerating relations that have already been processed
2. **Path Bond**: Tracks dependencies between paths to optimize JOINs
3. **CTEs for Complex Subqueries**: Uses CTEs to ensure complex subqueries are evaluated only once
4. **Relation Overlays**: Uses overlays to handle DML operations without recomputing queries

These optimizations ensure that the generated SQL is efficient and avoids unnecessary computations.

Sources: [edb/pgsql/compiler/relgen.py:132-138](). [edb/pgsql/compiler/relctx.py:476-543]()

## Conclusion

The PostgreSQL code generation system in EdgeDB is a sophisticated component that bridges EdgeDB's high-level data model and query language with PostgreSQL's relational execution engine. By leveraging PostgreSQL's capabilities while providing a higher-level abstraction, EdgeDB offers a powerful database system with a modern interface.

Understanding this system is crucial for anyone working on EdgeDB's query compilation pipeline, performance optimization, or debugging complex query behaviors.

---

# Page: Backend Systems

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/auth/webauthn.rst](docs/reference/auth/webauthn.rst)
- [edb/buildmeta.py](edb/buildmeta.py)
- [edb/edgeql/compiler/config.py](edb/edgeql/compiler/config.py)
- [edb/ir/staeval.py](edb/ir/staeval.py)
- [edb/ir/statypes.py](edb/ir/statypes.py)
- [edb/lib/_testmode.edgeql](edb/lib/_testmode.edgeql)
- [edb/lib/cfg.edgeql](edb/lib/cfg.edgeql)
- [edb/lib/ext/auth.edgeql](edb/lib/ext/auth.edgeql)
- [edb/lib/schema.edgeql](edb/lib/schema.edgeql)
- [edb/pgsql/common.py](edb/pgsql/common.py)
- [edb/pgsql/compiler/config.py](edb/pgsql/compiler/config.py)
- [edb/pgsql/metaschema.py](edb/pgsql/metaschema.py)
- [edb/pgsql/types.py](edb/pgsql/types.py)
- [edb/protocol/messages.py](edb/protocol/messages.py)
- [edb/protocol/protocol.pyx](edb/protocol/protocol.pyx)
- [edb/server/bootstrap.py](edb/server/bootstrap.py)
- [edb/server/compiler/sertypes.py](edb/server/compiler/sertypes.py)
- [edb/server/config/__init__.py](edb/server/config/__init__.py)
- [edb/server/config/ops.py](edb/server/config/ops.py)
- [edb/server/config/spec.py](edb/server/config/spec.py)
- [edb/server/config/types.py](edb/server/config/types.py)
- [edb/server/defines.py](edb/server/defines.py)
- [edb/server/protocol/auth_ext/apple.py](edb/server/protocol/auth_ext/apple.py)
- [edb/server/protocol/auth_ext/azure.py](edb/server/protocol/auth_ext/azure.py)
- [edb/server/protocol/auth_ext/base.py](edb/server/protocol/auth_ext/base.py)
- [edb/server/protocol/auth_ext/config.py](edb/server/protocol/auth_ext/config.py)
- [edb/server/protocol/auth_ext/data.py](edb/server/protocol/auth_ext/data.py)
- [edb/server/protocol/auth_ext/email.py](edb/server/protocol/auth_ext/email.py)
- [edb/server/protocol/auth_ext/email_password.py](edb/server/protocol/auth_ext/email_password.py)
- [edb/server/protocol/auth_ext/errors.py](edb/server/protocol/auth_ext/errors.py)
- [edb/server/protocol/auth_ext/github.py](edb/server/protocol/auth_ext/github.py)
- [edb/server/protocol/auth_ext/google.py](edb/server/protocol/auth_ext/google.py)
- [edb/server/protocol/auth_ext/http.py](edb/server/protocol/auth_ext/http.py)
- [edb/server/protocol/auth_ext/local.py](edb/server/protocol/auth_ext/local.py)
- [edb/server/protocol/auth_ext/magic_link.py](edb/server/protocol/auth_ext/magic_link.py)
- [edb/server/protocol/auth_ext/oauth.py](edb/server/protocol/auth_ext/oauth.py)
- [edb/server/protocol/auth_ext/slack.py](edb/server/protocol/auth_ext/slack.py)
- [edb/server/protocol/auth_ext/util.py](edb/server/protocol/auth_ext/util.py)
- [edb/server/protocol/auth_ext/webauthn.py](edb/server/protocol/auth_ext/webauthn.py)
- [edb/server/protocol/auth_ext/webhook.py](edb/server/protocol/auth_ext/webhook.py)
- [edb/testbase/connection.py](edb/testbase/connection.py)
- [tests/test_edgeql_datatypes.py](tests/test_edgeql_datatypes.py)
- [tests/test_edgeql_introspection.py](tests/test_edgeql_introspection.py)
- [tests/test_edgeql_sys.py](tests/test_edgeql_sys.py)
- [tests/test_http_ext_auth.py](tests/test_http_ext_auth.py)
- [tests/test_protocol.py](tests/test_protocol.py)
- [tests/test_server_config.py](tests/test_server_config.py)

</details>



This document provides an overview of EdgeDB's backend infrastructure - the core components that power EdgeDB's functionality. EdgeDB is built on top of PostgreSQL, extending it with a rich type system, a powerful query language (EdgeQL), and additional features like schema management and authentication.

For detailed information about specific backend components, refer to the following pages:
- [Metadata Schema](#6.1) - Covers how EdgeDB stores and manages metadata in PostgreSQL
- [Authentication](#6.2) - Details EdgeDB's authentication mechanisms
- [Protocol and Serialization](#6.3) - Explains EdgeDB's client-server protocol and type serialization

## Core Database Architecture

EdgeDB uses PostgreSQL as its storage engine while providing a completely different data model and query language on top. The EdgeDB server communicates with PostgreSQL through a specialized adapter layer.

```mermaid
graph TD
    subgraph "Client Layer"
        Client["Client Application"]
        EdgeQLProtocol["EdgeDB Protocol"]
    end
    
    subgraph "EdgeDB Server"
        ServerInstance["Server Instance"]
        Tenant["Tenant"]
        DBView["Database View"]
        CompilerPool["Compiler Pool"]
        
        subgraph "Backend Systems"
            MetaSchema["Metadata Schema"]
            QueryCache["QueryCacheTable"]
            AuthConfig["Authentication"]
            ConfigSystem["Configuration"]
            TypeSerializer["Type System"]
        end
    end
    
    subgraph "PostgreSQL"
        PGCluster["PostgreSQL Cluster"]
        SystemDB["EDGEDB_SYSTEM_DB"]
        TemplateDB["EDGEDB_TEMPLATE_DB"]
        UserDBs["User Databases"]
    end
    
    Client --> EdgeQLProtocol
    EdgeQLProtocol --> ServerInstance
    ServerInstance --> Tenant
    Tenant --> DBView
    DBView --> CompilerPool
    
    DBView --> MetaSchema
    DBView --> QueryCache
    DBView --> AuthConfig
    DBView --> ConfigSystem
    DBView --> TypeSerializer
    
    MetaSchema --> PGCluster
    QueryCache --> PGCluster
    AuthConfig --> PGCluster
    ConfigSystem --> PGCluster
    TypeSerializer --> PGCluster
    
    PGCluster --> SystemDB
    PGCluster --> TemplateDB
    PGCluster --> UserDBs
```

The server architecture supports multiple tenants, with each tenant having access to one or more databases. The EdgeDB server manages connections to the PostgreSQL cluster, compiles EdgeQL queries to SQL, and handles serialization and deserialization of data.

Sources:
- [edb/server/bootstrap.py](edb/server/bootstrap.py)
- [edb/server/defines.py](edb/server/defines.py)
- [edb/buildmeta.py](edb/buildmeta.py)

## Bootstrap Process

EdgeDB server initialization follows a carefully orchestrated bootstrap process. This process includes detecting the cluster mode, creating necessary roles, setting up databases, and applying schema transformations.

```mermaid
sequenceDiagram
    participant BootstrapContext
    participant PGCluster as "PostgreSQL Cluster"
    participant SuperGroup as "EDGEDB_SUPERGROUP"
    participant SuperUser as "EDGEDB_SUPERUSER"
    participant TemplateDB as "EDGEDB_TEMPLATE_DB"
    participant SystemDB as "EDGEDB_SYSTEM_DB"
    
    BootstrapContext->>PGCluster: _get_cluster_mode()
    PGCluster-->>BootstrapContext: ClusterMode (pristine/regular/single_role/single_database)
    
    BootstrapContext->>PGCluster: _ensure_edgedb_supergroup()
    PGCluster-->>BootstrapContext: SuperGroup created
    
    BootstrapContext->>PGCluster: _ensure_edgedb_role(EDGEDB_SUPERUSER)
    PGCluster-->>BootstrapContext: SuperUser created
    
    BootstrapContext->>PGCluster: _create_edgedb_template_database()
    PGCluster-->>BootstrapContext: TemplateDB created
    
    BootstrapContext->>TemplateDB: _execute_ddl(schema)
    TemplateDB-->>BootstrapContext: Schema applied
    
    BootstrapContext->>SystemDB: _store_static_bin_cache()
    SystemDB-->>BootstrapContext: Cache stored
```

The bootstrap process handles different cluster modes:
- **ClusterMode.pristine**: A new PostgreSQL cluster with no EdgeDB instances
- **ClusterMode.regular**: An existing cluster with EdgeDB instances
- **ClusterMode.single_role**: A PostgreSQL cluster with a single role for all EdgeDB instances
- **ClusterMode.single_database**: A PostgreSQL database with EdgeDB running in a single database

Sources:
- [edb/server/bootstrap.py:355-465](edb/server/bootstrap.py:355-465)
- [edb/server/bootstrap.py:468-494](edb/server/bootstrap.py:468-494)
- [edb/server/bootstrap.py:231-244](edb/server/bootstrap.py:231-244)

## Metadata Schema

EdgeDB stores its metadata in PostgreSQL tables. This metadata includes type information, schema definitions, instance data, and query cache.

Key components of the metadata schema include:

1. **InstDataTable**: Stores instance-specific binary data in the `edgedbinstdata` schema, with columns for key, binary, text, and JSON data
2. **QueryCacheTable**: Stores cached query plans in the `edgedb._query_cache` table
3. **DBConfigTable**: Stores database configuration in the `edgedb._db_config` table
4. Custom domains that extend PostgreSQL types:
   - BigintDomain: For precise integer representation
   - ConfigMemoryDomain: For representing memory configuration values
   - TimestampTzDomain: Timestamp with timezone clamped to years 0001-9999
   - DurationDomain: For interval without months or years components

These tables and domains are created during bootstrap and are essential for EdgeDB's operation.

Sources:
- [edb/pgsql/metaschema.py:137-183](edb/pgsql/metaschema.py:137-183)
- [edb/pgsql/metaschema.py:186-236](edb/pgsql/metaschema.py:186-236)
- [edb/server/bootstrap.py:496-537](edb/server/bootstrap.py:496-537)

## Type System Implementation

EdgeDB has a rich type system that is mapped to PostgreSQL types. This mapping is a crucial part of how EdgeDB extends PostgreSQL's capabilities.

```mermaid
graph TD
    subgraph "EdgeDB Type System"
        ScalarType["Scalar Types (std::str, std::int64)"]
        ObjectType["Object Types"]
        CollectionType["Collection Types (arrays, tuples)"]
        RangeType["Range Types"]
    end
    
    subgraph "Type Serialization"
        Descriptors["Type Descriptors"]
        subgraph "DescriptorTag"
            ScalarTag["SCALAR = b'\x03'"]
            ObjectTag["OBJECT = b'\x0a'"]
            ArrayTag["ARRAY = b'\x06'"]
            TupleTag["TUPLE = b'\x04'"]
            RangeTag["RANGE = b'\x09'"]
        end
        TypeRef["Type References"]
    end
    
    subgraph "PostgreSQL Types"
        PGBaseTypes["Base Types (text, int8)"]
        PGDomains["Domain Types (edgedbt.bigint_t)"]
        PGRanges["Range Types (int4range, edgedb.datetime_range_t)"]
    end
    
    ScalarType --> Descriptors
    ObjectType --> Descriptors
    CollectionType --> Descriptors
    RangeType --> Descriptors
    
    Descriptors --> ScalarTag
    Descriptors --> ObjectTag
    Descriptors --> ArrayTag
    Descriptors --> TupleTag
    Descriptors --> RangeTag
    
    Descriptors --> TypeRef
    TypeRef --> PGBaseTypes
    TypeRef --> PGDomains
    TypeRef --> PGRanges
```

EdgeDB's type system is mapped to PostgreSQL types through a series of type mappings and custom domains. The type mapping is defined in `base_type_name_map` in the `types.py` file:

| EdgeDB Type | PostgreSQL Type |
|-------------|----------------|
| std::str | text |
| std::int64 | int8 |
| std::decimal | numeric |
| std::bigint | edgedbt.bigint_t |
| std::uuid | uuid |
| std::datetime | edgedbt.timestamptz_t |
| std::duration | edgedbt.duration_t |
| cfg::memory | edgedbt.memory_t |

The type system also includes serialization and deserialization capabilities for all EdgeDB types, allowing them to be stored in and retrieved from PostgreSQL.

Sources:
- [edb/pgsql/types.py:45-97](edb/pgsql/types.py:45-97)
- [edb/server/compiler/sertypes.py:91-105](edb/server/compiler/sertypes.py:91-105)
- [edb/server/compiler/sertypes.py:298-341](edb/server/compiler/sertypes.py:298-341)

## Configuration System

EdgeDB's configuration system manages server, database, and session configurations. It supports different scopes (instance, database, session) and operations (SET, INSERT, RESET).

```mermaid
graph TD
    subgraph "Configuration System Structure"
        ConfigTypes["Config Types"]
        ConfigScopes["Config Scopes"]
        ConfigOps["Config Operations"]
    end
    
    subgraph "Config Types"
        ScalarConfig["Scalar Configs (int, str, bool)"]
        CompositeConfig["Composite Configs (Port, Auth)"]
        SetConfig["Set Configs (ports, auth_methods)"]
    end
    
    subgraph "Config Objects"
        InstanceConfig["cfg::InstanceConfig"]
        DatabaseConfig["cfg::DatabaseConfig"]
        SessionConfig["cfg::Config (session)"]
        ExtensionConfig["cfg::ExtensionConfig"]
    end
    
    subgraph "Storage and Operations"
        DBConfigTable["_db_config Table"]
        JSONSerialization["JSON Serialization (ops.to_json)"]
        ConfigLookup["Config Lookup (config.lookup)"]
        OpCode["OpCode (CONFIG_SET, CONFIG_ADD, CONFIG_REM)"]
    end
    
    ConfigTypes --> ScalarConfig
    ConfigTypes --> CompositeConfig
    ConfigTypes --> SetConfig
    
    ConfigScopes --> InstanceConfig
    ConfigScopes --> DatabaseConfig
    ConfigScopes --> SessionConfig
    
    InstanceConfig --> ExtensionConfig
    DatabaseConfig --> ExtensionConfig
    
    ConfigOps --> OpCode
    InstanceConfig --> JSONSerialization
    DatabaseConfig --> JSONSerialization
    SessionConfig --> JSONSerialization
    JSONSerialization --> DBConfigTable
    ConfigLookup --> DBConfigTable
```

The configuration system supports various types of configurations:

1. **Scalar configs**: Simple values like integers, strings, booleans
2. **Composite configs**: Complex types like ports, auth methods
3. **Set configs**: Collections of values

Configuration is stored in the database and can be queried and modified using EdgeQL. The configuration system handles validation, serialization, and deserialization of configuration data.

Sources:
- [edb/lib/cfg.edgeql:171-230](edb/lib/cfg.edgeql:171-230)
- [edb/server/config/ops.py:20-102](edb/server/config/ops.py:20-102)
- [tests/test_server_config.py:132-197](tests/test_server_config.py:132-197)

## Authentication System

EdgeDB supports multiple authentication methods through its extensible authentication framework.

```mermaid
graph TD
    subgraph "Authentication System"
        Router["HTTP Auth Router"]
        JWT["JWT Handling (SigningKey)"]
        AuthConfig["ext::auth::AuthConfig"]
    end
    
    subgraph "Authentication Methods"
        OAuth["OAuth Providers"]
        EmailPass["Email/Password"]
        WebAuthn["WebAuthn"]
        MagicLink["Magic Link"]
    end
    
    subgraph "OAuth Providers"
        GitHub["GitHubOAuthProvider"]
        Google["GoogleOAuthProvider"]
        Azure["AzureOAuthProvider"]
        Apple["AppleOAuthProvider"]
        Slack["SlackOAuthProvider"]
        Discord["DiscordOAuthProvider"]
        OIDC["OpenIDConnectProvider"]
    end
    
    subgraph "Authentication Data Types"
        Identity["ext::auth::Identity"]
        LocalIdentity["ext::auth::LocalIdentity"]
        EmailFactor["ext::auth::EmailFactor"]
        EmailPasswordFactor["ext::auth::EmailPasswordFactor"]
        WebAuthnFactor["ext::auth::WebAuthnFactor"]
        MagicLinkFactor["ext::auth::MagicLinkFactor"]
    end
    
    Router --> OAuth
    Router --> EmailPass
    Router --> WebAuthn
    Router --> MagicLink
    
    OAuth --> GitHub
    OAuth --> Google
    OAuth --> Azure
    OAuth --> Apple
    OAuth --> Slack
    OAuth --> Discord
    OAuth --> OIDC
    
    OAuth --> Identity
    EmailPass --> EmailPasswordFactor
    WebAuthn --> WebAuthnFactor
    MagicLink --> MagicLinkFactor
    
    EmailPasswordFactor --> EmailFactor
    WebAuthnFactor --> EmailFactor
    MagicLinkFactor --> EmailFactor
    EmailFactor --> LocalIdentity
    LocalIdentity --> Identity
    
    Router --> JWT
    AuthConfig --> Router
```

The authentication system uses JWT tokens for session management and integrates with various identity providers. The system is implemented as an extension package (`ext::auth`) that can be configured through EdgeQL.

Each authentication method is implemented as a handler in the HTTP Auth Router, which processes requests to specific endpoints like `/ext/auth/token`, `/ext/auth/authenticate`, and provider-specific routes like `/ext/auth/callback` for OAuth.

Sources:
- [edb/server/protocol/auth_ext/http.py:75-241](edb/server/protocol/auth_ext/http.py:75-241)
- [edb/lib/ext/auth.edgeql:26-96](edb/lib/ext/auth.edgeql:26-96)
- [tests/test_http_ext_auth.py:247-398](tests/test_http_ext_auth.py:247-398)

## Query Cache

EdgeDB implements a query cache to improve performance by reusing compiled queries. The query cache is stored in PostgreSQL and managed by the EdgeDB server.

The `QueryCacheTable` in the `edgedb` schema stores:
1. A UUID key for the query
2. The schema version (for invalidation)
3. Input (the query parameters)
4. Output (the compiled query)
5. Eviction SQL to execute when removing the entry
6. Creation timestamp

When a query is executed, EdgeDB first checks if it exists in the query cache. If it does, and the schema version matches, the cached query plan is used. Otherwise, the query is compiled and the result is stored in the cache.

The cache implementation includes functions like `EvictQueryCacheFunction` and `ClearQueryCacheFunction` that handle cache invalidation when schema changes occur.

Sources:
- [edb/pgsql/metaschema.py:186-209](edb/pgsql/metaschema.py:186-209)
- [edb/pgsql/metaschema.py:212-235](edb/pgsql/metaschema.py:212-235)
- [edb/server/defines.py:61-65](edb/server/defines.py:61-65)

## Multi-Tenant Architecture

EdgeDB supports multi-tenant deployments, where multiple EdgeDB instances can run on a single PostgreSQL cluster. Each tenant has its own set of databases and configuration.

The multi-tenant architecture uses:
1. Tenant ID prefixes for database and role names
2. Tenant-specific schema storage
3. Isolation between tenants

When running in multi-tenant mode, EdgeDB prefixes database and role names with the tenant ID to ensure uniqueness and isolation. This is implemented in functions like `get_database_backend_name` and `get_database_frontend_name`.

The system supports capabilities detection to determine whether a backend supports multi-tenant functionality, and the `MULTITENANT_TENANT_DESTROY_TIMEOUT` constant defines how long the system will wait for a tenant to be gracefully shut down when removed.

Sources:
- [edb/buildmeta.py:592-596](edb/buildmeta.py:592-596)
- [edb/pgsql/metaschema.py:1169-1239](edb/pgsql/metaschema.py:1169-1239)
- [edb/server/defines.py:102-103](edb/server/defines.py:102-103)

## Backend Data Types

EdgeDB extends PostgreSQL's type system with its own specialized data types that provide better semantics and validation. These types are implemented as PostgreSQL domains and custom serialization/deserialization logic.

Key domain types include:

| Domain Type | PostgreSQL Base | Purpose |
|-------------|-----------------|---------|
| edgedbt.bigint_t | numeric | Enforces zero digits after decimal point |
| edgedbt.memory_t | int8 | Represents memory amounts with proper validation |
| edgedbt.timestamptz_t | timestamptz | Timestamps clamped to years 0001-9999 |
| edgedbt.timestamp_t | timestamp | Local timestamps with year constraints |
| edgedbt.date_t | date | Dates clamped to years 0001-9999 |
| edgedbt.duration_t | interval | Duration without months or years |
| edgedbt.relative_duration_t | interval | Interval with arbitrary components |

These domain types ensure that EdgeDB's type constraints are enforced at the PostgreSQL level, providing an extra layer of data integrity.

The system also includes range types for each scalar type, allowing for efficient implementation of EdgeDB's range operators and functions.

Sources:
- [edb/pgsql/metaschema.py:340-489](edb/pgsql/metaschema.py:340-489)
- [edb/pgsql/types.py:45-105](edb/pgsql/types.py:45-105)
- [tests/test_edgeql_datatypes.py:52-77](tests/test_edgeql_datatypes.py:52-77)

## Configuration Backend Integration

EdgeDB's configuration system is deeply integrated with the PostgreSQL backend. Configuration values can affect both EdgeDB behavior and PostgreSQL settings.

```mermaid
graph TD
    subgraph "EdgeDB Config System"
        EdgeDBConfig["EdgeDB Configs"]
        ConfigAnnotations["Config Annotations"]
        ConfigTypes["Config Types"]
    end
    
    subgraph "PostgreSQL Integration"
        PGSettings["PostgreSQL Settings"]
        DatabaseSet["ALTER DATABASE SET"]
        FunctionsAlterDB["AlterCurrentDatabaseSet* Functions"]
    end
    
    subgraph "Config Flow"
        ConfigOps["Config Operations"]
        JSONStorage["JSON Storage"]
        ConfigApplication["Config Application"]
    end
    
    EdgeDBConfig --> ConfigAnnotations
    ConfigAnnotations --> PGIntegration["backend_setting Annotation"]
    PGIntegration --> PGSettings
    
    ConfigOps --> JSONStorage
    JSONStorage --> ConfigApplication
    ConfigApplication --> FunctionsAlterDB
    FunctionsAlterDB --> DatabaseSet
    DatabaseSet --> PGSettings
    
    ConfigTypes --> ScalarConfig["Scalar (int, str, bool)"]
    ConfigTypes --> ObjectConfig["Object (Auth, Port)"] 
    ConfigTypes --> EnumConfig["Enum (TriggerTiming, AllowBareDDL)"]
```

Key aspects of configuration backend integration:

1. **PostgreSQL Setting Mapping**: The `cfg::backend_setting` annotation marks EdgeDB settings that should be propagated to PostgreSQL.

2. **Setting Application Functions**: Functions like `AlterCurrentDatabaseSetString` and `AlterCurrentDatabaseSetArray` handle applying EdgeDB configuration to PostgreSQL settings.

3. **Config Copying**: The `CopyDatabaseConfigs` function copies PostgreSQL configuration parameters from one database to another, used during database creation.

This integration allows EdgeDB settings to control PostgreSQL behavior while providing a more user-friendly interface through EdgeQL configuration commands.

Sources:
- [edb/pgsql/metaschema.py:816-863](edb/pgsql/metaschema.py:816-863)
- [edb/lib/cfg.edgeql:194-203](edb/lib/cfg.edgeql:194-203)
- [edb/server/config/ops.py:20-102](edb/server/config/ops.py:20-102)

## Conclusion

EdgeDB's backend systems provide a solid foundation for its powerful features. Built on PostgreSQL, EdgeDB extends the database with a rich type system, schema management, authentication, and configuration capabilities. The backend systems are designed to be modular, extensible, and performant, making EdgeDB a robust database solution.

---

# Page: Metadata Schema

# Metadata Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [MANIFEST.in](MANIFEST.in)
- [edb/buildmeta.py](edb/buildmeta.py)
- [edb/cli/.gitignore](edb/cli/.gitignore)
- [edb/edgeql/compiler/config.py](edb/edgeql/compiler/config.py)
- [edb/ir/staeval.py](edb/ir/staeval.py)
- [edb/ir/statypes.py](edb/ir/statypes.py)
- [edb/lib/_testmode.edgeql](edb/lib/_testmode.edgeql)
- [edb/lib/cfg.edgeql](edb/lib/cfg.edgeql)
- [edb/lib/ext/pg_trgm.edgeql](edb/lib/ext/pg_trgm.edgeql)
- [edb/lib/schema.edgeql](edb/lib/schema.edgeql)
- [edb/pgsql/common.py](edb/pgsql/common.py)
- [edb/pgsql/compiler/config.py](edb/pgsql/compiler/config.py)
- [edb/pgsql/metaschema.py](edb/pgsql/metaschema.py)
- [edb/pgsql/types.py](edb/pgsql/types.py)
- [edb/server/bootstrap.py](edb/server/bootstrap.py)
- [edb/server/config/__init__.py](edb/server/config/__init__.py)
- [edb/server/config/ops.py](edb/server/config/ops.py)
- [edb/server/config/spec.py](edb/server/config/spec.py)
- [edb/server/config/types.py](edb/server/config/types.py)
- [edb/server/defines.py](edb/server/defines.py)
- [tests/test_edgeql_datatypes.py](tests/test_edgeql_datatypes.py)
- [tests/test_edgeql_introspection.py](tests/test_edgeql_introspection.py)
- [tests/test_server_config.py](tests/test_server_config.py)

</details>



## Purpose and Scope

This document describes EdgeDB's metadata schema system, which is responsible for storing and managing EdgeDB's internal metadata in the underlying PostgreSQL database. The metadata schema provides the foundation for persisting EdgeDB's type system, configuration settings, query cache, and other system-level information. It acts as the bridge between EdgeDB's rich type system and PostgreSQL's storage capabilities.

Sources: [edb/pgsql/metaschema.py:19-23]()

## Overview

The metadata schema consists of specialized PostgreSQL schemas, tables, domains, and functions that together create the infrastructure needed to store EdgeDB's metadata. This infrastructure is separated from user data and is essential for EdgeDB's operation.

EdgeDB uses a versioned schema approach, with schema names incorporating the EdgeDB version and catalog version to facilitate upgrades and migrations.

**Metadata Schema Diagram**
```mermaid
graph TD
    subgraph "EdgeDB Metadata Schema"
        InstData["InstData Table\n(Core instance data)"]
        QueryCache["Query Cache Table\n(Compiled queries)"]
        DBConfig["DB Config Table\n(Database settings)"]
        
        Domains["Custom Domains\n- bigint_t\n- memory_t\n- timestamptz_t\n- duration_t\n..."]
        
        Functions["System Functions\n- Type conversions\n- Settings management\n- Cache operations"]
        
        RangeTypes["Range Types\n- datetime_range_t\n- float32_range_t\n..."]
    end
    
    subgraph "PostgreSQL Backend"
        PGSchema["PostgreSQL Schema\n(edgedbinstdata_VER)"]
        PGTables["PostgreSQL Tables"]
        PGTypes["PostgreSQL Types"]
        PGFunctions["PostgreSQL Functions"]
    end
    
    InstData --> PGTables
    QueryCache --> PGTables
    DBConfig --> PGTables
    Domains --> PGTypes
    Functions --> PGFunctions
    RangeTypes --> PGTypes
```

Sources: [edb/pgsql/metaschema.py:156-183](), [edb/pgsql/metaschema.py:186-201](), [edb/pgsql/metaschema.py:212-235]()

## Core Schema Components

### 1. Database Tables

The metadata schema defines several key tables that store different types of system data:

#### a. Instance Data Table (`InstDataTable`)

The core table for storing instance-wide metadata:

```mermaid
classDiagram
    class InstDataTable {
        +key: text (PK)
        +bin: bytea
        +text: text
        +json: jsonb
    }
```

This table is used to store:
- Backend instance parameters
- Cached schema information
- Standard library definitions
- Extension packages data
- Version information

#### b. Query Cache Table (`QueryCacheTable`)

Stores compiled query information for performance optimization:

```mermaid
classDiagram
    class QueryCacheTable {
        +key: uuid (PK)
        +schema_version: uuid
        +input: bytea
        +output: bytea
        +evict: text
        +creation_time: timestamptz
    }
```

#### c. Database Configuration Table (`DBConfigTable`)

Stores database-specific configuration settings:

```mermaid
classDiagram
    class DBConfigTable {
        +name: text (Unique)
        +value: jsonb
    }
```

Sources: [edb/pgsql/metaschema.py:137-151](), [edb/pgsql/metaschema.py:154-183](), [edb/pgsql/metaschema.py:186-209]()

### 2. Custom Domain Types

EdgeDB defines specialized PostgreSQL domains to enforce constraints on stored data and map EdgeDB types to PostgreSQL:

| EdgeDB Type | PostgreSQL Domain | Constraints |
|-------------|-------------------|-------------|
| `std::bigint` | `bigint_t` | Numeric with scale=0, not NaN |
| `cfg::memory` | `memory_t` | Int8, non-negative |
| `std::datetime` | `timestamptz_t` | Year between 1-9999 |
| `std::cal::local_datetime` | `timestamp_t` | Year between 1-9999 |
| `std::cal::local_date` | `date_t` | Year between 1-9999 |
| `std::duration` | `duration_t` | No months/years/days |
| `std::cal::relative_duration` | `relative_duration_t` | Can include all interval units |
| `std::cal::date_duration` | `date_duration_t` | No hours/minutes/seconds |

Sources: [edb/pgsql/metaschema.py:340-491](), [edb/pgsql/types.py:45-71]()

### 3. Range Types

EdgeDB defines range types for scalar types to support range operations:

```mermaid
graph TD
    subgraph "EdgeDB Range Types"
        F32Range["float32_range_t\n(float4)"]
        F64Range["float64_range_t\n(float8)"]
        DatetimeRange["datetime_range_t\n(timestamptz_t)"]
        LocalDTRange["local_datetime_range_t\n(timestamp_t)"]
    end
    
    subgraph "PostgreSQL Range Types"
        Int4Range["int4range"]
        Int8Range["int8range"]
        NumRange["numrange"]
        TstzRange["tstzrange"]
        TsRange["tsrange"]
        DateRange["daterange"]
    end
    
    F32Range --> |maps to| PGCustomRange["Custom PG Range Type"]
    F64Range --> |maps to| PGCustomRange
    DatetimeRange --> |maps to| PGCustomRange
    LocalDTRange --> |maps to| PGCustomRange
```

Sources: [edb/pgsql/metaschema.py:492-522](), [edb/pgsql/types.py:79-108]()

## Schema Versioning

EdgeDB's metadata schema is versioned to support upgrades and migrations. The versioning scheme includes:

1. **Catalog Version**: A timestamp-based version number (`EDGEDB_CATALOG_VERSION`) that is incremented when database layout or stdlib changes.
2. **Major Version**: The EdgeDB major version number.
3. **Schema Suffix**: Combines the major version and catalog version to create a unique schema identifier.

```mermaid
graph LR
    subgraph "Schema Versioning"
        CV["Catalog Version\n(e.g., 2025_04_08_19_20)"]
        MV["Major Version\n(e.g., 7)"]
        
        CV --> |combined| SchemaSuffix["Schema Suffix\n(e.g., _v7_78bfe3a4c)"]
        MV --> |combined| SchemaSuffix
        
        SchemaSuffix --> |used in| VSchema["Versioned Schema Name\n(e.g., edgedbinstdata_v7_78bfe3a4c)"]
    end
```

This versioning system allows multiple EdgeDB versions to coexist on the same PostgreSQL instance and facilitates in-place upgrades.

Sources: [edb/buildmeta.py:54-61](), [edb/pgsql/common.py:169-183]()

## System Functions

The metadata schema includes various functions for system operations:

### 1. Query Cache Management

- **EvictQueryCacheFunction**: Removes a specific query from the cache and executes any necessary cleanup SQL
- **ClearQueryCacheFunction**: Clears the entire query cache

### 2. Configuration Management

- **AlterCurrentDatabaseSetString**: Updates PostgreSQL configuration parameters for the current database
- **CopyDatabaseConfigs**: Copies database configurations from one database to another

### 3. Type Conversion Functions

- **StrToBigint**: Parses a string into an EdgeDB bigint type
- **StrToDecimal**: Parses a string into an EdgeDB decimal type
- **StrToConfigMemory**: Converts a string representation of memory (e.g., "1GiB") to a memory value
- **ConfigMemoryToStr**: Converts a memory value to a human-readable string

### 4. Trampoline View Management

- **CreateTrampolineViewFunction**: Creates or updates "trampoline views" that maintain compatibility across schema changes

Sources: [edb/pgsql/metaschema.py:212-337](), [edb/pgsql/metaschema.py:754-1035](), [edb/pgsql/metaschema.py:1146-1187]()

## Metadata Storage Model

The metadata schema stores various types of data essential for EdgeDB operation. Here's how some key metadata is organized:

**Metadata Storage Organization**
```mermaid
graph TD
    subgraph "InstData Table"
        InstDataKey["Key (text)"] --> InstDataContent["Content\n(bin, text, or json)"]
    end
    
    subgraph "Content Types"
        BackendParams["backend_instance_params"]
        StdLibCache["backend-stdlib.pickle"]
        SchemaCache["schema-cache"]
        VersionInfo["version-info"]
        NumPatches["num_patches"]
        Extensions["extension_packages"]
    end
    
    InstDataKey --> BackendParams
    InstDataKey --> StdLibCache
    InstDataKey --> SchemaCache
    InstDataKey --> VersionInfo
    InstDataKey --> NumPatches
    InstDataKey --> Extensions

    subgraph "DBConfig Table"
        DBConfigName["Name"] --> DBConfigValue["Value (jsonb)"]
    end
```

### Static Binary Cache

EdgeDB uses the instance data table to store cached binary data for performance. This includes:

1. **Standard Library Cache**: The compiled standard library is stored as a pickle
2. **Schema Cache**: Compiled schema information
3. **Backend Instance Parameters**: Configuration for the PostgreSQL backend

These caches are created during bootstrap and can be rebuilt when necessary.

Sources: [edb/server/bootstrap.py:489-553](), [edb/pgsql/metaschema.py:156-183]()

## Schema Creation and Bootstrapping

The metadata schema is created during the EdgeDB instance bootstrapping process:

```mermaid
sequenceDiagram
    participant Bootstrap
    participant PG as PostgreSQL
    participant MetaSchema
    
    Bootstrap->>PG: Create edgedbinstdata_VER schema
    Bootstrap->>PG: Create InstData table
    Bootstrap->>PG: Create custom domains (bigint_t, etc.)
    Bootstrap->>PG: Create range types
    Bootstrap->>PG: Create system functions
    Bootstrap->>PG: Create query cache table
    Bootstrap->>PG: Store system metadata
    Note over Bootstrap,PG: Setup complete
    
    Bootstrap->>MetaSchema: Store standard library cache
    Bootstrap->>MetaSchema: Store schema cache
    Bootstrap->>MetaSchema: Store backend parameters
```

During bootstrapping, EdgeDB determines the appropriate mode based on the existing environment:
- Pristine mode: Fresh installation
- Regular mode: Standard EdgeDB instance
- Single-role mode: Limited setup
- Single-database mode: Database-only setup

Sources: [edb/server/bootstrap.py:355-464](), [edb/server/bootstrap.py:98-291]()

## Query Cache System

The query cache system leverages the metadata schema to store and manage compiled queries:

```mermaid
flowchart TD
    subgraph "Query Cache System"
        Query["EdgeQL Query"] --> Compile["Compile to SQL"]
        Compile --> StoreCache["Store in _query_cache"]
        StoreCache --> CacheKey["UUID Cache Key"]
        
        CacheKey --> Lookup["Lookup in _query_cache"]
        Lookup --> CachedSQL["Cached SQL + Parameters"]
        
        SchemaChange["Schema Change"] --> Eviction["Cache Eviction"]
        Eviction --> EvictFunc["_evict_query_cache function"]
        EvictFunc --> CleanupSQL["Execute evict SQL"]
    end
```

The query cache table includes an `evict` column containing SQL statements that should be executed when a cached query is invalidated. This ensures proper cleanup of any resources or temporary structures created for the query.

Sources: [edb/pgsql/metaschema.py:186-209](), [edb/pgsql/metaschema.py:212-255]()

## Configuration Management

EdgeDB configuration settings are stored in the metadata schema and are managed through specialized functions and tables:

1. **DBConfigTable**: Stores database-level configuration settings as JSON
2. **AlterCurrentDatabaseSet functions**: Update PostgreSQL configuration parameters
3. **Configuration value types**: Special domains like `memory_t` for configuration values

The configuration system supports various types:
- Basic scalar types (int, string, boolean)
- Memory settings (using `cfg::memory` type)
- Enum settings
- Duration settings
- Complex structured settings

Configuration settings can have different scopes: instance-wide, database-specific, or session-specific.

Sources: [edb/pgsql/metaschema.py:137-151](), [edb/pgsql/metaschema.py:816-911](), [edb/server/config/spec.py:1-69]()

## Type Mapping System

The metadata schema provides a sophisticated type mapping system between EdgeDB types and PostgreSQL types:

| EdgeDB Type | PostgreSQL Type | Notes |
|-------------|----------------|-------|
| `std::str` | `text` | |
| `std::int64` | `int8` | |
| `std::int32` | `int4` | |
| `std::int16` | `int2` | |
| `std::decimal` | `numeric` | |
| `std::bigint` | `edgedbt.bigint_t` | Custom domain |
| `std::bool` | `bool` | |
| `std::float64` | `float8` | |
| `std::float32` | `float4` | |
| `std::uuid` | `uuid` | |
| `std::datetime` | `edgedbt.timestamptz_t` | Custom domain |
| `std::duration` | `edgedbt.duration_t` | Custom domain |
| `std::bytes` | `bytea` | |
| `std::json` | `jsonb` | |

This bidirectional mapping enables EdgeDB to properly store and retrieve its rich type system in PostgreSQL and maintain type safety.

Sources: [edb/pgsql/types.py:45-156]()

## Integration with PostgreSQL

EdgeDB's metadata schema integrates deeply with PostgreSQL:

1. **Schema Creation**: EdgeDB creates specialized PostgreSQL schemas, tables, types, and functions
2. **Type System**: EdgeDB types are mapped to PostgreSQL types via domains and type conversion functions
3. **Configuration**: EdgeDB configuration parameters can impact PostgreSQL settings
4. **Function Integration**: EdgeDB system functions call PostgreSQL built-in functions
5. **Query Integration**: Compiled EdgeDB queries are executed as PostgreSQL queries

This integration allows EdgeDB to leverage PostgreSQL's robust storage engine while providing its own rich type system and language features.

Sources: [edb/pgsql/metaschema.py:1146-1187](), [edb/pgsql/types.py:45-156](), [edb/pgsql/common.py:169-183]()

## Summary

EdgeDB's metadata schema provides the foundation for storing and managing EdgeDB's type system, configuration settings, and system data in PostgreSQL. Its key components include:

1. **Storage Tables**: InstData, QueryCache, and DBConfig tables
2. **Type System**: Custom domains and type mappings
3. **System Functions**: Query cache management, configuration, and utility functions
4. **Versioning**: Schema versioning to support upgrades and migrations

Together, these components create the infrastructure needed for EdgeDB to build its powerful type system and query language on top of PostgreSQL.

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/auth/webauthn.rst](docs/reference/auth/webauthn.rst)
- [edb/common/traceback.py](edb/common/traceback.py)
- [edb/lib/ext/auth.edgeql](edb/lib/ext/auth.edgeql)
- [edb/server/args.py](edb/server/args.py)
- [edb/server/cluster.py](edb/server/cluster.py)
- [edb/server/main.py](edb/server/main.py)
- [edb/server/pgcluster.py](edb/server/pgcluster.py)
- [edb/server/protocol/auth_ext/apple.py](edb/server/protocol/auth_ext/apple.py)
- [edb/server/protocol/auth_ext/azure.py](edb/server/protocol/auth_ext/azure.py)
- [edb/server/protocol/auth_ext/base.py](edb/server/protocol/auth_ext/base.py)
- [edb/server/protocol/auth_ext/config.py](edb/server/protocol/auth_ext/config.py)
- [edb/server/protocol/auth_ext/data.py](edb/server/protocol/auth_ext/data.py)
- [edb/server/protocol/auth_ext/email.py](edb/server/protocol/auth_ext/email.py)
- [edb/server/protocol/auth_ext/email_password.py](edb/server/protocol/auth_ext/email_password.py)
- [edb/server/protocol/auth_ext/errors.py](edb/server/protocol/auth_ext/errors.py)
- [edb/server/protocol/auth_ext/github.py](edb/server/protocol/auth_ext/github.py)
- [edb/server/protocol/auth_ext/google.py](edb/server/protocol/auth_ext/google.py)
- [edb/server/protocol/auth_ext/http.py](edb/server/protocol/auth_ext/http.py)
- [edb/server/protocol/auth_ext/local.py](edb/server/protocol/auth_ext/local.py)
- [edb/server/protocol/auth_ext/magic_link.py](edb/server/protocol/auth_ext/magic_link.py)
- [edb/server/protocol/auth_ext/oauth.py](edb/server/protocol/auth_ext/oauth.py)
- [edb/server/protocol/auth_ext/slack.py](edb/server/protocol/auth_ext/slack.py)
- [edb/server/protocol/auth_ext/util.py](edb/server/protocol/auth_ext/util.py)
- [edb/server/protocol/auth_ext/webauthn.py](edb/server/protocol/auth_ext/webauthn.py)
- [edb/server/protocol/auth_ext/webhook.py](edb/server/protocol/auth_ext/webhook.py)
- [edb/server/protocol/frontend.pxd](edb/server/protocol/frontend.pxd)
- [edb/server/protocol/frontend.pyx](edb/server/protocol/frontend.pyx)
- [edb/server/protocol/protocol.pxd](edb/server/protocol/protocol.pxd)
- [edb/server/protocol/protocol.pyx](edb/server/protocol/protocol.pyx)
- [edb/server/server.py](edb/server/server.py)
- [edb/testbase/server.py](edb/testbase/server.py)
- [edb/tools/test/__init__.py](edb/tools/test/__init__.py)
- [edb/tools/test/decorators.py](edb/tools/test/decorators.py)
- [edb/tools/test/loader.py](edb/tools/test/loader.py)
- [edb/tools/test/mproc_fixes.py](edb/tools/test/mproc_fixes.py)
- [edb/tools/test/results.py](edb/tools/test/results.py)
- [edb/tools/test/runner.py](edb/tools/test/runner.py)
- [tests/test_http_ext_auth.py](tests/test_http_ext_auth.py)
- [tests/test_server_auth.py](tests/test_server_auth.py)
- [tests/test_server_ops.py](tests/test_server_ops.py)

</details>



This document describes EdgeDB's authentication system, which validates the identity of clients connecting to the server. It covers both the core server authentication mechanisms and the extension-based auth features.

For information on server security configuration, see [Backend Systems](#6).

## Overview

The EdgeDB authentication system is divided into two main components:

1. **Core Authentication**: Native mechanisms built into the server, handling standard connection authentication.
2. **Extension Authentication**: Rich authentication features provided through the `ext::auth` extension package.

```mermaid
graph TD
    subgraph "Client Connection"
        Client["Client"] --> |"Connect"| Transport["Connection Transport"]
        Transport --> Binary["Binary Protocol"]
        Transport --> HTTP["HTTP Protocol"]
        Transport --> TCPPG["PostgreSQL Protocol"]
    end
    
    subgraph "Core Authentication"
        Binary --> CoreAuth["Authentication Handler"]
        HTTP --> CoreAuth
        TCPPG --> CoreAuth
        
        CoreAuth --> ScramAuth["SCRAM Authentication"]
        CoreAuth --> JWTAuth["JWT Authentication"]
        CoreAuth --> TrustAuth["Trust Authentication"]
        CoreAuth --> MTLSAuth["mTLS Authentication"]
        
        ScramAuth --> PasswordDB["Password Storage"]
        JWTAuth --> JWKSet["JWK Key Store"]
    end
    
    subgraph "Extension Authentication"
        HTTP --> ExtAuth["ext::auth Extension"]
        
        ExtAuth --> OAuth["OAuth Providers"]
        ExtAuth --> LocalAuth["Local Authentication"]
        
        OAuth --> GitHub["GitHub"]
        OAuth --> Google["Google"]
        OAuth --> Azure["Azure"]
        OAuth --> Apple["Apple"]
        OAuth --> Others["Others..."]
        
        LocalAuth --> EmailPassword["Email/Password"]
        LocalAuth --> WebAuthn["WebAuthn"]
        LocalAuth --> MagicLink["Magic Link"]
    end
```

Sources:
- [edb/server/server.py:242-252]()
- [edb/server/args.py:124-142]()
- [edb/lib/ext/auth.edgeql:26-185]()
- [edb/server/protocol/auth_ext/http.py:76-138]()

## Core Authentication Methods

EdgeDB supports several authentication methods that can be configured for different connection transports:

| Authentication Method | Description |
|---|---|
| Trust | No password check; client is trusted |
| SCRAM | Password-based authentication using SCRAM-SHA-256 |
| JWT | JSON Web Token-based authentication |
| Password | Basic password authentication |
| mTLS | Mutual TLS certificate authentication |

```mermaid
graph TD
    subgraph "Authentication Methods"
        AuthMethods["ServerAuthMethod"]
        AuthMethods --> Trust["Trust"]
        AuthMethods --> Scram["SCRAM"]
        AuthMethods --> JWT["JWT"]
        AuthMethods --> Password["Password"]
        AuthMethods --> mTLS["mTLS"]
    end
    
    subgraph "Connection Transports"
        Transports["ServerConnTransport"]
        Transports --> TCP["TCP (Binary)"]
        Transports --> TCPPG["TCP_PG (PostgreSQL)"]
        Transports --> HTTP["HTTP"]
        Transports --> SimpleHTTP["SIMPLE_HTTP"]
        Transports --> Metrics["HTTP_METRICS"]
        Transports --> Health["HTTP_HEALTH"]
    end
    
    subgraph "Default Configuration"
        Config["DEFAULT_AUTH_METHODS"]
        Config --> |"TCP"| DefaultTCP["SCRAM"]
        Config --> |"TCP_PG"| DefaultTCPPG["SCRAM"]
        Config --> |"HTTP"| DefaultHTTP["JWT"]
        Config --> |"SIMPLE_HTTP"| DefaultSimpleHTTP["Password, JWT"]
        Config --> |"HTTP_METRICS"| DefaultMetrics["Auto"]
        Config --> |"HTTP_HEALTH"| DefaultHealth["Auto"]
    end
```

Sources:
- [edb/server/args.py:124-142]()
- [edb/server/args.py:194-202]()

## Authentication Configuration

Authentication is configured through server settings controlled by the `ServerConfig` class. Key configuration areas include:

### Authentication Method Configuration

```python
# Default configuration mapping transports to auth methods
DEFAULT_AUTH_METHODS = ServerAuthMethods({
    ServerConnTransport.TCP: [ServerAuthMethod.Scram],
    ServerConnTransport.TCP_PG: [ServerAuthMethod.Scram],
    ServerConnTransport.HTTP: [ServerAuthMethod.JWT],
    ServerConnTransport.SIMPLE_HTTP: [
        ServerAuthMethod.Password, ServerAuthMethod.JWT],
    ServerConnTransport.HTTP_METRICS: [ServerAuthMethod.Auto],
    ServerConnTransport.HTTP_HEALTH: [ServerAuthMethod.Auto],
})
```

### Security Modes

```python
# Server security modes
class ServerSecurityMode(enum.StrEnum):
    Strict = "strict"
    InsecureDevMode = "insecure_dev_mode"

# Endpoint security modes
class ServerEndpointSecurityMode(enum.StrEnum):
    Tls = "tls"  # Require TLS
    Optional = "optional"  # Allow non-TLS connections
```

### TLS Certificate Configuration

```python
# TLS certificate modes
class ServerTlsCertMode(enum.StrEnum):
    RequireFile = "require_file"  # Use existing certificate
    SelfSigned = "generate_self_signed"  # Generate self-signed certificate

# JOSE key modes for JWT signing
class JOSEKeyMode(enum.StrEnum):
    RequireFile = "require_file"  # Use existing keys
    Generate = "generate"  # Generate new keys
```

Sources:
- [edb/server/args.py:79-84]()
- [edb/server/args.py:85-93]()
- [edb/server/args.py:92-95]()
- [edb/server/args.py:98-101]()
- [edb/server/args.py:194-202]()
- [edb/server/main.py:226-291]()

## Authentication Flow

### Binary Protocol Authentication

```mermaid
sequenceDiagram
    participant Client
    participant Server as "EdgeDB Server"
    participant Auth as "Authentication System"
    participant DB as "User Database"
    
    Client->>Server: Connect (TCP)
    Server->>Client: Authentication Request
    
    alt SCRAM Authentication
        Client->>Server: SCRAM Initial Response
        Server->>Auth: Verify SCRAM
        Auth->>DB: Get User Password
        DB->>Auth: Return Password Hash
        Auth->>Server: Generate Challenge
        Server->>Client: SCRAM Challenge
        Client->>Server: SCRAM Response
        Server->>Auth: Verify Response
        Auth->>Server: Authentication Result
    else JWT Authentication
        Client->>Server: JWT Token
        Server->>Auth: Verify JWT
        Auth->>Server: Token Validation Result
    else Trust Authentication
        Server->>Auth: Skip Authentication
    end
    
    alt Authentication Success
        Server->>Client: Authentication Success
    else Authentication Failure
        Server->>Client: Authentication Error
    end
```

Sources:
- [edb/server/protocol/frontend.pyx:39-566]()
- [edb/server/server.py:242-252]()

### HTTP Protocol Authentication

```mermaid
sequenceDiagram
    participant Client
    participant HttpProtocol as "HttpProtocol"
    participant Auth as "Authentication Handler"
    
    Client->>HttpProtocol: HTTP Request
    
    alt TLS Detection
        HttpProtocol->>HttpProtocol: Check TLS
        HttpProtocol->>Client: Upgrade to TLS
    end
    
    HttpProtocol->>HttpProtocol: Parse Request
    HttpProtocol->>Auth: Authenticate Request
    
    alt Basic Authentication
        Auth->>Auth: Parse Basic Auth Header
        Auth->>Auth: Verify Credentials
    else JWT Authentication
        Auth->>Auth: Parse JWT Token
        Auth->>Auth: Verify Signature
        Auth->>Auth: Validate Claims
    end
    
    Auth->>HttpProtocol: Authentication Result
    
    alt Authentication Success
        HttpProtocol->>Client: 200 OK with Data
    else Authentication Failure
        HttpProtocol->>Client: 401 Unauthorized
    end
```

Sources:
- [edb/server/protocol/protocol.pyx:97-627]()
- [edb/server/protocol/auth_helpers.pyx]() (not shown in file list but referenced)

## Extension Authentication (`ext::auth`)

The EdgeDB `ext::auth` extension provides a rich set of authentication options through HTTP endpoints, including OAuth providers and local authentication mechanisms.

### Identity Model

The extension defines a type system for authentication with the following key entities:

```mermaid
classDiagram
    class Identity {
        +issuer: str
        +subject: str
        +created_at: datetime
        +modified_at: datetime
    }
    
    class LocalIdentity {
        +subject: str
    }
    
    class Factor {
        +identity: LocalIdentity
    }
    
    class EmailFactor {
        +email: str
        +verified_at: datetime?
    }
    
    class EmailPasswordFactor {
        +password_hash: str
    }
    
    class MagicLinkFactor {
    }
    
    class WebAuthnFactor {
        +user_handle: bytes
        +credential_id: bytes
        +public_key: bytes
    }
    
    Identity <|-- LocalIdentity
    Factor <|-- EmailFactor
    EmailFactor <|-- EmailPasswordFactor
    EmailFactor <|-- MagicLinkFactor
    EmailFactor <|-- WebAuthnFactor
```

Sources:
- [edb/lib/ext/auth.edgeql:26-97]()
- [edb/server/protocol/auth_ext/data.py]()

### OAuth Providers

The extension supports multiple OAuth providers:

1. **GitHub**: Authentication through GitHub OAuth
2. **Google**: Authentication through Google's OpenID Connect
3. **Azure**: Microsoft Azure Active Directory
4. **Apple**: Sign in with Apple
5. **Discord**: Discord OAuth
6. **Slack**: Slack OAuth 
7. **Generic OpenID Connect**: Configurable OIDC provider support

Each provider is configured through a dedicated configuration object in EdgeDB:

```edgeql
CREATE TYPE ext::auth::OAuthProviderConfig extending ext::auth::ProviderConfig {
    CREATE REQUIRED PROPERTY client_id: std::str;
    CREATE REQUIRED PROPERTY secret: std::str;
    CREATE PROPERTY additional_scope: std::str;
}

CREATE TYPE ext::auth::GitHubOAuthProvider extending ext::auth::OAuthProviderConfig {
    ALTER PROPERTY name { SET default := 'builtin::oauth_github' };
}
```

Sources:
- [edb/lib/ext/auth.edgeql:150-210]()
- [edb/server/protocol/auth_ext/oauth.py:20-63]()
- [tests/test_http_ext_auth.py:47-231]()

### Local Authentication

#### Email/Password Authentication

Provides standard username/password authentication with email verification:

```mermaid
sequenceDiagram
    participant Client
    participant Router as "Auth Router"
    participant EmailPassword as "Email/Password Client"
    participant DB as "Database"
    
    Client->>Router: Register Request
    Router->>EmailPassword: Handle Registration
    EmailPassword->>DB: Create User
    EmailPassword->>Router: Verification Email
    Router->>Client: Registration Success
    
    Client->>Router: Authentication Request
    Router->>EmailPassword: Verify Credentials
    EmailPassword->>DB: Check Password Hash
    DB->>EmailPassword: Verification Result
    EmailPassword->>Router: Authentication Result
    Router->>Client: Set Auth Token
```

Sources:
- [edb/server/protocol/auth_ext/http.py:152-156]()
- [edb/server/protocol/auth_ext/email_password.py]() (not directly shown in file list)

#### WebAuthn Authentication

Supports biometric and hardware key authentication:

```mermaid
sequenceDiagram
    participant Client
    participant Router as "Auth Router"
    participant WebAuthn as "WebAuthn Client"
    participant DB as "Database"
    
    Client->>Router: Register Options Request
    Router->>WebAuthn: Generate Registration Options
    WebAuthn->>DB: Create Challenge
    WebAuthn->>Router: WebAuthn Options
    Router->>Client: Options Response
    
    Client->>Router: Register Request (with Credential)
    Router->>WebAuthn: Verify Registration
    WebAuthn->>DB: Store Credential
    WebAuthn->>Router: Registration Result
    Router->>Client: Registration Success
    
    Client->>Router: Authentication Options Request
    Router->>WebAuthn: Generate Authentication Options
    WebAuthn->>DB: Create Challenge
    WebAuthn->>Router: WebAuthn Options
    Router->>Client: Options Response
    
    Client->>Router: Authentication Request (with Assertion)
    Router->>WebAuthn: Verify Assertion
    WebAuthn->>DB: Validate Credential
    WebAuthn->>Router: Authentication Result
    Router->>Client: Set Auth Token
```

Sources:
- [edb/server/protocol/auth_ext/http.py:171-182]()
- [edb/server/protocol/auth_ext/webauthn.py:42-57]()

#### Magic Link Authentication

Email-based authentication with one-time login links:

```mermaid
sequenceDiagram
    participant Client
    participant Router as "Auth Router"
    participant MagicLink as "Magic Link Client"
    participant Email as "Email Service"
    participant DB as "Database"
    
    Client->>Router: Magic Link Request
    Router->>MagicLink: Generate Magic Link
    MagicLink->>DB: Store Token
    MagicLink->>Email: Send Email with Link
    Email->>Client: Email with Magic Link
    
    Client->>Router: Follow Magic Link
    Router->>MagicLink: Verify Token
    MagicLink->>DB: Validate Token
    DB->>MagicLink: Token Valid
    MagicLink->>Router: Authentication Result
    Router->>Client: Set Auth Token
```

Sources:
- [edb/server/protocol/auth_ext/http.py:163-168]()
- [edb/server/protocol/auth_ext/magic_link.py]()

### HTTP Authentication Routes

The extension authentication system is exposed through HTTP endpoints:

| Route | Description |
|---|---|
| `/authorize` | Initiate OAuth authentication flow |
| `/callback` | OAuth provider callback handling |
| `/token` | PKCE token exchange |
| `/register` | Email/password registration |
| `/authenticate` | Email/password authentication |
| `/verify` | Email verification |
| `/webauthn/register/options` | WebAuthn registration options |
| `/webauthn/register` | WebAuthn registration |
| `/webauthn/authenticate/options` | WebAuthn authentication options |
| `/webauthn/authenticate` | WebAuthn authentication |
| `/magic-link/email` | Request magic link |
| `/magic-link/authenticate` | Magic link authentication |

Sources:
- [edb/server/protocol/auth_ext/http.py:139-187]()
- [tests/test_http_ext_auth.py:427-576]()

## Security Configuration

EdgeDB provides various security settings for authentication:

### TLS Configuration

```python
# TLS certificate files
tls_cert_file: pathlib.Path
tls_key_file: pathlib.Path
tls_cert_mode: ServerTlsCertMode
tls_client_ca_file: Optional[pathlib.Path]
```

The server can generate self-signed certificates or use existing ones.

### JWT/JOSE Key Configuration

```python
# JOSE key files for JWT
jws_key_file: pathlib.Path
jose_key_mode: JOSEKeyMode
jwt_sub_allowlist_file: Optional[pathlib.Path]
jwt_revocation_list_file: Optional[pathlib.Path]
```

EdgeDB uses JOSE keys for JWT authentication, which can be generated or loaded from files.

### Endpoint Security

```python
# Security modes for endpoints
security: ServerSecurityMode
binary_endpoint_security: ServerEndpointSecurityMode
http_endpoint_security: ServerEndpointSecurityMode
```

Controls whether TLS is required or optional for different endpoints.

Sources:
- [edb/server/args.py:273-286]()
- [edb/server/main.py:278-287]()
- [edb/server/server.py:245-253]()

## Testing and Development

EdgeDB provides testing utilities for authentication:

```python
# Basic HTTP authentication in tests
async def test_server_auth_01(self):
    await self.con.query('''
        CREATE SUPERUSER ROLE foo {
            SET password := 'foo-pass';
        }
    ''')
    
    # Test with wrong password
    with self.assertRaisesRegex(
            edgedb.AuthenticationError,
            'authentication failed'):
        await self.connect(
            user='foo',
            password='wrong',
        )
    
    # Test with correct password
    conn = await self.connect(
        user='foo',
        password='foo-pass',
    )
    await conn.aclose()
```

Sources:
- [tests/test_server_auth.py:41-108]()
- [edb/testbase/server.py:383-394]()
- [tests/test_http_ext_auth.py:246-390]()

## Authentication Components Implementation

```mermaid
graph TD
    subgraph "Authentication System"
        ServerConfig["ServerConfig<br>(args.py)"] --> AuthMethod["ServerAuthMethod<br>(args.py)"]
        ServerConfig --> SecurityMode["ServerSecurityMode<br>(args.py)"]
        ServerConfig --> EndpointSec["ServerEndpointSecurityMode<br>(args.py)"]
        ServerConfig --> TLSConfig["ServerTlsCertMode<br>(args.py)"]
        
        BaseServer["BaseServer<br>(server.py)"] --> HttpProtocol["HttpProtocol<br>(protocol.pyx)"]
        BaseServer --> JWKSet["JWKSet<br>(auth.py)"]
        
        HttpProtocol --> AuthRouter["Router<br>(auth_ext/http.py)"]
        AuthRouter --> OAuthClient["Client<br>(auth_ext/oauth.py)"]
        AuthRouter --> WebAuthnClient["Client<br>(auth_ext/webauthn.py)"]
        AuthRouter --> MagicLinkClient["Client<br>(auth_ext/magic_link.py)"]
        AuthRouter --> EmailPasswordClient["Client<br>(auth_ext/email_password.py)"]
        
        FrontendConn["FrontendConnection<br>(frontend.pyx)"] --> SCRAM["SCRAM Authentication"]
    end
```

Sources:
- [edb/server/server.py:104-286]()
- [edb/server/args.py:226-294]()
- [edb/server/protocol/protocol.pyx:97-156]()
- [edb/server/protocol/auth_ext/http.py:76-96]()
- [edb/server/protocol/frontend.pyx:39-86]()

---

# Page: Protocol and Serialization

# Protocol and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/protocol/messages.py](edb/protocol/messages.py)
- [edb/protocol/protocol.pyx](edb/protocol/protocol.pyx)
- [edb/server/compiler/compiler.py](edb/server/compiler/compiler.py)
- [edb/server/compiler/dbstate.py](edb/server/compiler/dbstate.py)
- [edb/server/compiler/sertypes.py](edb/server/compiler/sertypes.py)
- [edb/server/dbview/dbview.pxd](edb/server/dbview/dbview.pxd)
- [edb/server/dbview/dbview.pyx](edb/server/dbview/dbview.pyx)
- [edb/server/pgcon/pgcon.pxd](edb/server/pgcon/pgcon.pxd)
- [edb/server/pgcon/pgcon.pyx](edb/server/pgcon/pgcon.pyx)
- [edb/server/protocol/binary.pxd](edb/server/protocol/binary.pxd)
- [edb/server/protocol/binary.pyx](edb/server/protocol/binary.pyx)
- [edb/server/protocol/execute.pyx](edb/server/protocol/execute.pyx)
- [edb/server/protocol/pg_ext.pxd](edb/server/protocol/pg_ext.pxd)
- [edb/server/protocol/pg_ext.pyx](edb/server/protocol/pg_ext.pyx)
- [edb/testbase/connection.py](edb/testbase/connection.py)
- [tests/test_edgeql_sys.py](tests/test_edgeql_sys.py)
- [tests/test_protocol.py](tests/test_protocol.py)
- [tests/test_server_proto.py](tests/test_server_proto.py)

</details>



The EdgeDB Protocol and Serialization system provides the foundation for communication between EdgeDB clients and the server. This page documents the binary protocol format, message flow, authentication mechanisms, and data serialization formats used by EdgeDB.

For information about query compilation and internal representation, see [Compiler Infrastructure](#5) and [Intermediate Representation (IR)](#5.2).

## Protocol Overview

EdgeDB uses a message-based binary protocol for client-server communication. The protocol is version-aware and negotiated during connection handshake to ensure compatibility between clients and servers.

The protocol supports multiple transports:
- Native binary protocol over TCP/IP
- HTTP transport (for EdgeDB-over-HTTP)

```mermaid
sequenceDiagram
    autonumber
    participant "Client" as c
    participant "Server" as s
    
    c->>s: ClientHandshake (protocol version, parameters)
    alt Protocol version mismatch
        s->>c: NegotiateProtocolVersion
    end
    s->>c: AuthenticationRequest
    c->>s: AuthenticationResponse
    alt Authentication fails
        s->>c: ErrorResponse
    end
    s->>c: Authentication OK
    s->>c: StateDescriptionMessage
    s->>c: ReadyForQuery
```

Sources: [edb/server/protocol/binary.pyx:211-320](), [edb/server/protocol/binary.pyx:321-382]()

## Binary Protocol Message Structure

All protocol messages begin with a single byte message type identifier, followed by a 4-byte length field, and then the message body. The length includes itself (4 bytes) but not the message type byte.

```mermaid
flowchart TD
    subgraph "EdgeDB Binary Protocol Message"
        direction LR
        MsgType["Message Type\n(1 byte)"] --> MsgLen["Message Length\n(4 bytes)"] --> MsgBody["Message Body\n(variable length)"]
    end
```

### Message Types

Key message types in the binary protocol include:

| Message Type | Byte | Direction | Purpose |
|--------------|------|-----------|---------|
| ClientHandshake | `V` | C → S | Initial client connection message |
| NegotiateProtocolVersion | `v` | S → C | Server requests protocol version change |
| Authentication | `R` | S → C | Authentication challenge |
| AuthenticationResponse | `p`,`r` | C → S | Client auth response |
| Execute | `O` | C → S | Execute query |
| CommandDataDescription | `T` | S → C | Query result type description |
| Data | `D` | S → C | Query result data |
| CommandComplete | `C` | S → C | Command completed successfully |
| ErrorResponse | `E` | S → C | Error occurred |
| StateDataDescription | `s` | S → C | Session state description |
| ReadyForQuery | `Z` | S → C | Server is ready for query |
| Sync | `S` | C → S | Synchronize connection |

Sources: [edb/server/protocol/binary.pyx:662-672](), [edb/server/protocol/binary.pyx:676-743](), [edb/protocol/messages.py:219-1000]()

## Connection Lifecycle

### Handshake and Authentication

The connection begins with a handshake where the client sends its preferred protocol version, and the server either accepts it or negotiates an alternative version. Following successful version negotiation, authentication begins.

```mermaid
stateDiagram-v2
    [*] --> NEW: Open connection
    NEW --> AUTHENTICATING: ClientHandshake
    AUTHENTICATING --> AUTHENTICATING: Authentication exchange
    AUTHENTICATING --> STARTED: Authentication successful
    STARTED --> STARTED: Query execution
    STARTED --> CLOSED: Close/Terminate
    NEW --> CLOSED: Auth failure
    AUTHENTICATING --> CLOSED: Auth failure
    CLOSED --> [*]
```

EdgeDB supports multiple authentication methods:

1. **SCRAM-SHA-256** - Password-based authentication
2. **JWT** - Token-based authentication 
3. **Trust** - No authentication (for local development)

Sources: [edb/server/protocol/binary.pyx:211-320](), [edb/server/protocol/auth_helpers.py]()

### Query Execution Flow

Once authenticated, clients can send query execution requests. The query execution process involves several components and message exchanges:

```mermaid
sequenceDiagram
    participant Client
    participant EdgeConnection as "EdgeConnection"
    participant DbView as "DatabaseConnectionView"
    participant Compiler
    participant PgConnection as "PG Connection"
    participant PgBackend as "PostgreSQL"

    Client->>EdgeConnection: Execute (query, parameters)
    EdgeConnection->>DbView: parse(query)
    
    alt Query in cache
        DbView-->>EdgeConnection: Return cached query
    else Query not cached
        DbView->>Compiler: Compile query
        Compiler->>DbView: Return CompiledQuery
        DbView->>DbView: Cache compiled query
    end
    
    EdgeConnection->>PgConnection: execute(compiled, args)
    PgConnection->>PgBackend: Execute SQL
    PgBackend-->>PgConnection: Results
    PgConnection-->>EdgeConnection: Results
    
    EdgeConnection->>Client: CommandDataDescription
    EdgeConnection->>Client: Data (if applicable)
    EdgeConnection->>Client: CommandComplete
    EdgeConnection->>Client: ReadyForQuery
```

Sources: [edb/server/protocol/binary.pyx:771-894](), [edb/server/protocol/execute.pyx:235-449]()

## Data Serialization

EdgeDB uses a binary format for data serialization that efficiently encodes both simple and complex data types.

### Type Descriptors

Type descriptors are used to communicate the structure of data being sent or received. These descriptors are sent once at the beginning of query execution in a `CommandDataDescription` message, and then referenced by ID in subsequent data messages.

```mermaid
classDiagram
    class DescriptorTag {
        <<enumeration>>
        SET = 0x00
        SHAPE = 0x01
        BASE_SCALAR = 0x02
        SCALAR = 0x03
        TUPLE = 0x04
        NAMEDTUPLE = 0x05
        ARRAY = 0x06
        ENUM = 0x07
        INPUT_SHAPE = 0x08
        RANGE = 0x09
        OBJECT = 0x0A
        COMPOUND = 0x0B
        MULTIRANGE = 0x0C
        SQL_ROW = 0x0D
    }
    
    class TypeDesc {
        tag: DescriptorTag
        id: UUID
        data: bytes
    }
    
    TypeDesc --> DescriptorTag
```

Each type descriptor contains:
- A tag identifying the type category
- A UUID that uniquely identifies the type
- Type-specific data defining its structure

Sources: [edb/server/compiler/sertypes.py:91-106](), [edb/server/compiler/sertypes.py:294-341]()

### Serialization Format

The serialization format is recursive and supports deeply nested structures. For complex types like objects and tuples, the format recursively references other type descriptors.

```mermaid
flowchart TD
    subgraph "Type Descriptor Example (for a shape)"
        td1["Tag = SHAPE"] --> td2["UUID"] --> td3["Element Count"]
        td3 --> td4["Element Descriptors..."]
    end
    
    subgraph "Element Descriptor"
        ed1["Name Length"] --> ed2["Name"] --> ed3["Flags"]
        ed3 --> ed4["Type Reference"]
        ed3 --> ed5["Cardinality"]
    end
```

Sources: [edb/server/compiler/sertypes.py:789-855]()

### Data Message Format

After the type descriptor is sent, data messages reference the type structure to efficiently encode the actual data:

```mermaid
flowchart TD
    subgraph "Data Message"
        dm1["Message Type ('D')"] --> dm2["Length"]
        dm2 --> dm3["Column Count"]
        dm3 --> dm4["Column Data..."]
    end
    
    subgraph "Column Data"
        cd1["Data Length"] --> cd2["Data (binary)"]
    end
```

Sources: [edb/server/protocol/binary.pyx:868-894]()

## State Serialization

EdgeDB maintains session state information such as module aliases, configuration parameters, and global values. This state is serialized and transmitted between client and server.

```mermaid
classDiagram
    class StateSerializer {
        type_id: UUID
        schema: Schema
        protocol_version: tuple
        serialize_state()
        deserialize_state()
    }
    
    class DatabaseConnectionView {
        _modaliases: Map
        _config: Map
        _globals: Map
        serialize_state()
        encode_state()
        decode_state()
    }
    
    DatabaseConnectionView --> StateSerializer: uses
```

Session state includes:
- Module aliases (e.g., `module aliases` or `WITH MODULE ...`)
- Session configuration parameters
- Global variable values

After each command, the server sends the updated session state in the `CommandComplete` message.

Sources: [edb/server/dbview/dbview.pyx:247-252](), [edb/server/compiler/sertypes.py:2083-2153]()

## Transaction Management

The protocol supports explicit and implicit transactions, with the transaction state tracked on both client and server sides.

```mermaid
stateDiagram-v2
    [*] --> NOT_IN_TRANSACTION: New Connection
    NOT_IN_TRANSACTION --> IN_TRANSACTION: START TRANSACTION
    NOT_IN_TRANSACTION --> IN_IMPLICIT_TRANSACTION: DML Statement
    IN_TRANSACTION --> IN_FAILED_TRANSACTION: Error
    IN_IMPLICIT_TRANSACTION --> IN_FAILED_TRANSACTION: Error
    IN_TRANSACTION --> NOT_IN_TRANSACTION: COMMIT
    IN_FAILED_TRANSACTION --> NOT_IN_TRANSACTION: ROLLBACK
    IN_IMPLICIT_TRANSACTION --> NOT_IN_TRANSACTION: Implicit Commit
```

Transaction state is encoded in the `ReadyForQuery` message after each command, allowing clients to track the current transaction state.

Sources: [edb/server/dbview/dbview.pyx:582-724](), [edb/server/protocol/binary.pyx:982-1037]()

## Error Handling

When errors occur during query execution, the server sends an `ErrorResponse` message with detailed error information. Clients are expected to handle these errors and take appropriate action.

Error responses contain:
- Error severity level
- Error code
- Error message
- Error details (position in query, hint, etc.)

```mermaid
sequenceDiagram
    Client->>Server: Execute (problematic query)
    Server->>Client: ErrorResponse
    Server->>Client: ReadyForQuery (with transaction state)
```

Sources: [edb/server/protocol/binary.pyx:1131-1179]()

## Binary Protocol and PostgreSQL Integration

EdgeDB uses PostgreSQL as its storage engine, and the EdgeDB binary protocol acts as an intermediary between EdgeDB clients and the PostgreSQL backend.

```mermaid
flowchart LR
    Client["EdgeDB Client"] <-->|"EdgeDB Binary Protocol"| EdgeDBServer["EdgeDB Server"]
    EdgeDBServer <-->|"PostgreSQL Protocol"| PostgreSQL["PostgreSQL"]
    
    subgraph "EdgeDB Server"
        direction TB
        EdgeConn["EdgeConnection\n(Binary Protocol Handler)"] --> DbView["DatabaseConnectionView"]
        DbView --> PgConn["PGConnection\n(PostgreSQL Protocol)"]
    end
```

The EdgeDB protocol provides a high-level, type-safe interface to the database, translating EdgeQL queries into PostgreSQL queries and transforming results back into the EdgeDB type system.

Sources: [edb/server/protocol/binary.pyx:125-200](), [edb/server/pgcon/pgcon.pyx:120-214]()

## Protocol Extensions

The protocol supports extensions for various features:

1. **Query caching** - Compiled queries can be cached to improve performance
2. **State synchronization** - Efficient session state updates
3. **Authentication mechanisms** - Support for different auth methods

This extensibility allows EdgeDB to evolve while maintaining backward compatibility.

Sources: [edb/server/protocol/binary.pyx:536-581](), [edb/server/dbview/dbview.pyx:511-567]()

---

# Page: Developer Tools and Operations

# Developer Tools and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/Makefile](.github/Makefile)
- [.github/scripts/patches/compute-versions.py](.github/scripts/patches/compute-versions.py)
- [.github/scripts/patches/create-databases.py](.github/scripts/patches/create-databases.py)
- [.github/scripts/patches/test-downgrade.py](.github/scripts/patches/test-downgrade.py)
- [.github/workflows.src/build.inc.yml](.github/workflows.src/build.inc.yml)
- [.github/workflows.src/build.targets.yml](.github/workflows.src/build.targets.yml)
- [.github/workflows.src/nightly.targets.yml](.github/workflows.src/nightly.targets.yml)
- [.github/workflows.src/nightly.tpl.yml](.github/workflows.src/nightly.tpl.yml)
- [.github/workflows.src/release.targets.yml](.github/workflows.src/release.targets.yml)
- [.github/workflows.src/release.tpl.yml](.github/workflows.src/release.tpl.yml)
- [.github/workflows.src/tests-ha.tpl.yml](.github/workflows.src/tests-ha.tpl.yml)
- [.github/workflows.src/tests-managed-pg.tpl.yml](.github/workflows.src/tests-managed-pg.tpl.yml)
- [.github/workflows.src/tests-patches.tpl.yml](.github/workflows.src/tests-patches.tpl.yml)
- [.github/workflows.src/tests-pg-versions.tpl.yml](.github/workflows.src/tests-pg-versions.tpl.yml)
- [.github/workflows.src/tests-reflection.targets.yml](.github/workflows.src/tests-reflection.targets.yml)
- [.github/workflows.src/tests-reflection.tpl.yml](.github/workflows.src/tests-reflection.tpl.yml)
- [.github/workflows.src/tests.inc.yml](.github/workflows.src/tests.inc.yml)
- [.github/workflows.src/tests.tpl.yml](.github/workflows.src/tests.tpl.yml)
- [.github/workflows/dryrun.yml](.github/workflows/dryrun.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [.github/workflows/tests-ha.yml](.github/workflows/tests-ha.yml)
- [.github/workflows/tests-inplace.yml](.github/workflows/tests-inplace.yml)
- [.github/workflows/tests-managed-pg.yml](.github/workflows/tests-managed-pg.yml)
- [.github/workflows/tests-patches.yml](.github/workflows/tests-patches.yml)
- [.github/workflows/tests-pg-versions.yml](.github/workflows/tests-pg-versions.yml)
- [.github/workflows/tests-pool.yml](.github/workflows/tests-pool.yml)
- [.github/workflows/tests-reflection.yml](.github/workflows/tests-reflection.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [edb/cli/__init__.py](edb/cli/__init__.py)
- [edb/common/retryloop.py](edb/common/retryloop.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/common/test_debug.py](tests/common/test_debug.py)

</details>



This document provides an overview of the developer tools, build system, and operational infrastructure used in EdgeDB development. It covers the build system architecture, CI/CD pipelines, testing frameworks, and operational procedures essential for contributing to and maintaining the EdgeDB codebase.

## Build System

EdgeDB uses a sophisticated build system that combines Python, Rust, C, and PostgreSQL components. The build system is designed to handle the complex interdependencies between these components and provide a consistent development experience.

### Architecture and Components

```mermaid
flowchart TD
    subgraph "Build System Components"
        setuppy["setup.py Main Build Orchestrator"]
        pyproj["pyproject.toml\nDependency Specs"]
        
        subgraph "Python Extensions"
            cython["Cython Extensions"]
            rust["Rust Extensions"]
        end
        
        subgraph "External Dependencies"
            postgres["PostgreSQL Builder"]
            pgvector["pgvector Extension"]
            edbss["edb_stat_statements"]
            libpgquery["libpg_query"]
            ui["EdgeDB Studio UI"]
        end
        
        subgraph "Build Commands"
            build_ext["build_ext"]
            build_rust["build_rust"]
            build_postgres["build_postgres"]
            build_parsers["build_parsers"]
            build_ui["build_ui"]
            build_libpg_query["build_libpg_query"]
            build_metadata["build_metadata"]
        end
    end
    
    setuppy --> pyproj
    setuppy --> build_ext
    setuppy --> build_rust
    setuppy --> build_postgres
    setuppy --> build_parsers
    setuppy --> build_ui
    setuppy --> build_libpg_query
    setuppy --> build_metadata
    
    build_ext --> cython
    build_rust --> rust
    build_postgres --> postgres
    build_postgres --> pgvector
    build_postgres --> edbss
    build_libpg_query --> libpgquery
    build_ui --> ui
```

Sources: [setup.py:17-181](). [pyproject.toml:1-50]()

### Build Process Customization

EdgeDB extends Python's setuptools with custom build commands to handle its complex build requirements. The main build orchestration is defined in `setup.py`, which includes specialized commands for building various components:

| Command | Purpose |
|---------|---------|
| `build` | Main build command that orchestrates the entire build process |
| `build_libpg_query` | Builds the PostgreSQL query parser library |
| `build_ext` | Builds Cython extensions |
| `build_rust` | Builds Rust extensions |
| `build_postgres` | Builds and configures PostgreSQL |
| `build_parsers` | Builds the EdgeQL parser |
| `build_ui` | Builds the EdgeDB Studio UI |
| `build_metadata` | Generates build metadata |
| `ci_helper` | Helper for CI operations |

Sources: [setup.py:523-694]()

### Building EdgeDB from Source

The build process involves multiple steps that need to be executed in the correct order:

1. Prepare the build environment with required dependencies
2. Build libpg_query
3. Build Rust extensions
4. Build Cython extensions
5. Build EdgeQL parsers
6. Build PostgreSQL with extensions
7. Build UI components
8. Generate metadata

Sources: [setup.py:200-313](), [setup.py:527-535]()

## CI/CD Pipelines

EdgeDB uses GitHub Actions for continuous integration and delivery. The CI/CD system automates building, testing, and releasing EdgeDB across multiple platforms and architectures.

### CI/CD Workflow Overview

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        pr["Pull Request or Push"]
        
        subgraph "Build and Test"
            build["Build Job"]
            cargotest["Cargo Tests"]
            pytest["Python Tests"]
            hatest["High Availability Tests"]
            pgtest["PostgreSQL Version Tests"]
        end
        
        subgraph "Release Workflows"
            nightly["Nightly Builds"]
            testing["Testing Releases"]
            release["Production Releases"]
        end
        
        subgraph "Target Platforms"
            debian["Debian\n(Buster, Bullseye, Bookworm)"]
            ubuntu["Ubuntu\n(Focal, Jammy, Noble)"]
            centos["CentOS 8"]
            rocky["Rocky Linux 9"]
            linux["Generic Linux\n(glibc and musl)"]
            macos["macOS\n(x86_64, aarch64)"]
        end
    end
    
    pr --> build
    build --> cargotest
    build --> pytest
    build --> hatest
    build --> pgtest
    
    pr --> nightly
    pr --> testing
    pr --> release
    
    nightly --> debian
    nightly --> ubuntu
    nightly --> centos
    nightly --> rocky
    nightly --> linux
    nightly --> macos
    
    testing --> debian
    testing --> ubuntu
    testing --> centos
    testing --> rocky
    testing --> linux
    testing --> macos
    
    release --> debian
    release --> ubuntu
    release --> centos
    release --> rocky
    release --> linux
    release --> macos
```

Sources: [.github/workflows/tests.yml:1-25](), [.github/workflows/nightly.yml:1-15](), [.github/workflows/release.yml:1-10]()

### Main Workflow Types

EdgeDB's CI/CD system consists of several workflow types for different purposes:

1. **Test Workflows**
   - Main test workflow runs on every PR and push to main branches
   - Specialized tests for high availability, PostgreSQL versions, etc.
   - Tests are sharded for faster execution

2. **Build Workflows**
   - Nightly builds for development versions
   - Release builds for stable versions
   - Testing builds for pre-release testing

3. **Platform-Specific Builds**
   - Builds for different Linux distributions and versions
   - Builds for different architectures (x86_64, aarch64)
   - Builds for macOS

Sources: [.github/workflows/tests.yml:15-386](), [.github/workflows/nightly.yml:12-603](), [.github/workflows/release.yml:7-638](), [.github/workflows.src/build.inc.yml:1-57]()

### Build Artifacts and Caching

The CI system uses extensive caching to speed up builds:

```mermaid
flowchart TB
    subgraph "Build Cache System"
        cache_key["Cache Keys Generation"]
        
        subgraph "Binary Caches"
            rust_cache["Rust Extensions Cache"]
            ext_cache["Cython Extensions Cache"]
            pg_cache["PostgreSQL Build Cache"]
            parser_cache["Parser Cache"]
            libpgquery_cache["libpg_query Cache"]
            bootstrap_cache["Bootstrap Cache"]
        end
        
        subgraph "Artifacts"
            packages["OS Packages"]
            installers["Installers"]
            binaries["Binary Archives"]
        end
    end
    
    cache_key --> rust_cache
    cache_key --> ext_cache
    cache_key --> pg_cache
    cache_key --> parser_cache
    cache_key --> libpgquery_cache
    cache_key --> bootstrap_cache
    
    rust_cache --> packages
    ext_cache --> packages
    pg_cache --> packages
    parser_cache --> packages
    libpgquery_cache --> packages
    bootstrap_cache --> packages
    
    packages --> installers
    packages --> binaries
```

Sources: [.github/workflows/tests.yml:73-101](), [.github/workflows/tests.yml:110-148]()

## Test Infrastructure

EdgeDB has a comprehensive test suite covering various aspects of the system, from unit tests to integration and system tests.

### Test Organization

The test infrastructure is organized into several categories:

1. **Rust Tests**
   - Tests for Rust components using Cargo's test framework

2. **Python Tests**
   - Unit tests for Python components
   - Integration tests for EdgeDB functionality
   - Tests are sharded for parallel execution

3. **Specialized Tests**
   - High Availability tests
   - PostgreSQL version compatibility tests
   - Managed PostgreSQL tests
   - In-place upgrade tests

Sources: [.github/workflows/tests.yml:313-386](), [.github/workflows/tests.yml:387-513](), [.github/workflows/tests-ha.yml:1-14](), [.github/workflows/tests-pg-versions.yml:1-14]()

### Test Execution Framework

```mermaid
flowchart TD
    subgraph "Test Execution"
        test_cmd["edb test\nMain Test Command"]
        
        subgraph "Test Types"
            unit["Unit Tests"]
            functional["Functional Tests"]
            integration["Integration Tests"]
            ha["High Availability Tests"]
        end
        
        subgraph "Test Configurations"
            sharding["Test Sharding"]
            parallel["Parallel Execution"]
            repeat["Test Repeats"]
            timing["Test Timing"]
        end
        
        subgraph "Test Reporting"
            results["Test Results"]
            logs["Test Logs"]
            coverage["Coverage Reports"]
        end
    end
    
    test_cmd --> unit
    test_cmd --> functional
    test_cmd --> integration
    test_cmd --> ha
    
    test_cmd --> sharding
    test_cmd --> parallel
    test_cmd --> repeat
    test_cmd --> timing
    
    unit --> results
    functional --> results
    integration --> results
    ha --> results
    
    results --> logs
    results --> coverage
```

Sources: [.github/workflows/tests.yml:96-102](), [.github/workflows/tests.yml:521-605]()

### Test Sharding and Optimization

EdgeDB uses test sharding to parallelize test execution and reduce the overall testing time. The main test workflow divides tests into 16 shards that run in parallel. The system also monitors test execution times to optimize shard allocation:

```
edb test --jobs 2 --verbose --shard ${SHARD}/16 \
  --running-times-log=results/running_times_${SHARD}.csv \
  --result-log=results/result_${SHARD}.json
```

Sources: [.github/workflows/tests.yml:99-101](), [.github/workflows.src/tests.tpl.yml:99-101]()

## Package Building and Distribution

EdgeDB uses a sophisticated package building system to create distribution packages for various platforms and architectures.

### Package Building Infrastructure

```mermaid
flowchart TD
    subgraph "Package Building"
        build_trigger["Build Trigger\n(Manual, Scheduled, Push)"]
        
        subgraph "Build Workflows"
            nightly_flow["Nightly Build Workflow"]
            testing_flow["Testing Build Workflow"]
            release_flow["Release Build Workflow"]
        end
        
        subgraph "Package Types"
            deb["Debian/Ubuntu Packages"]
            rpm["RPM Packages"]
            generic["Generic Linux Packages"]
            macos_pkg["macOS Packages"]
        end
        
        subgraph "Publishing"
            apt_repo["APT Repository"]
            yum_repo["YUM Repository"]
            generic_repo["Generic Package Repository"]
        end
    end
    
    build_trigger --> nightly_flow
    build_trigger --> testing_flow
    build_trigger --> release_flow
    
    nightly_flow --> deb
    nightly_flow --> rpm
    nightly_flow --> generic
    nightly_flow --> macos_pkg
    
    testing_flow --> deb
    testing_flow --> rpm
    testing_flow --> generic
    testing_flow --> macos_pkg
    
    release_flow --> deb
    release_flow --> rpm
    release_flow --> generic
    release_flow --> macos_pkg
    
    deb --> apt_repo
    rpm --> yum_repo
    generic --> generic_repo
    macos_pkg --> generic_repo
```

Sources: [.github/workflows/nightly.yml:1-15](), [.github/workflows/release.yml:1-10](), [.github/workflows/testing.yml:1-10]()

### Package Building Process

The package building process involves several steps:

1. **Preparation**: Check if the package needs to be built (for nightly builds)
2. **Building**: Build the package for the specific platform and architecture
3. **Testing**: Test the built package to ensure it works correctly
4. **Publishing**: Publish the package to the appropriate repository

For each platform and architecture combination, EdgeDB builds packages using specific Docker containers or virtual machines to ensure consistent build environments.

Sources: [.github/workflows/nightly.yml:13-603](), [.github/workflows/release.yml:8-638](), [.github/workflows.src/build.inc.yml:59-216]()

### Supported Platforms and Architectures

EdgeDB packages are built for a wide range of platforms and architectures:

| Platform | Versions | Architectures |
|----------|----------|---------------|
| Debian | Buster, Bullseye, Bookworm | x86_64, aarch64 |
| Ubuntu | Focal, Jammy, Noble | x86_64, aarch64 |
| CentOS/RHEL | 8 | x86_64, aarch64 |
| Rocky Linux | 9 | x86_64, aarch64 |
| Generic Linux | glibc, musl | x86_64, aarch64 |
| macOS | - | x86_64, aarch64 |

Sources: [.github/workflows.src/build.targets.yml:6-53](), [.github/workflows.src/nightly.targets.yml:6-53](), [.github/workflows.src/release.targets.yml:6-53]()

## Development Utilities

EdgeDB provides various utilities and tools to help developers work with the codebase more effectively.

### Build Configuration Tools

EdgeDB's build system includes several utilities for configuring and customizing the build process:

```mermaid
flowchart LR
    subgraph "Development Utilities"
        subgraph "Build Configuration"
            build_ext_mode["BUILD_EXT_MODE\nControls extension building"]
            edgedb_debug["EDGEDB_DEBUG\nEnables debug mode"]
            pg_config["EDGEDB_BUILD_PG_CONFIG\nCustom PostgreSQL config"]
        end
        
        subgraph "Debugging Tools"
            edb_cmd["edb CLI tool"]
            ci_helper["ci_helper\nCI debugging utility"]
        end
        
        subgraph "Testing Tools"
            test_cmd["edb test\nTest runner"]
            coverage["Coverage reporting"]
        end
    end
```

Sources: [setup.py:520-535](), [setup.py:595-694](), [pyproject.toml:224-239]()

### Development Environment Configuration

The project uses various configuration files to standardize the development environment:

1. **pyproject.toml**: Defines project dependencies, build requirements, and development tools configurations
2. **Black configuration**: Ensures consistent code formatting
3. **MyPy configuration**: Provides type checking settings
4. **Ruff configuration**: Configures linting rules
5. **Coverage configuration**: Sets up code coverage reporting

Sources: [pyproject.toml:117-269]()

The `pyproject.toml` file defines dev dependencies that are useful for development:

```
test = [
    'black~=24.2.0',
    'coverage~=7.4',
    'ruff==0.11.2',
    'asyncpg~=0.30.0',
    ...
]
```

Sources: [pyproject.toml:42-83]()

## Conclusion

EdgeDB's developer tools and operations infrastructure provide a robust foundation for developing, testing, and deploying the database system. The modular build system, comprehensive CI/CD pipelines, and extensive testing infrastructure ensure high quality and reliability while enabling developers to work effectively with the codebase.

For more information about specific subsystems, refer to the following pages:
- For build system internals, see [Build System](#7.1)
- For CI/CD pipelines, see [CI/CD Pipelines](#7.2)
- For test infrastructure, see [Test Infrastructure](#7.3)

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/patches/compute-versions.py](.github/scripts/patches/compute-versions.py)
- [.github/scripts/patches/create-databases.py](.github/scripts/patches/create-databases.py)
- [.github/scripts/patches/test-downgrade.py](.github/scripts/patches/test-downgrade.py)
- [.github/workflows.src/tests-ha.tpl.yml](.github/workflows.src/tests-ha.tpl.yml)
- [.github/workflows.src/tests-managed-pg.tpl.yml](.github/workflows.src/tests-managed-pg.tpl.yml)
- [.github/workflows.src/tests-patches.tpl.yml](.github/workflows.src/tests-patches.tpl.yml)
- [.github/workflows.src/tests-pg-versions.tpl.yml](.github/workflows.src/tests-pg-versions.tpl.yml)
- [.github/workflows.src/tests-reflection.targets.yml](.github/workflows.src/tests-reflection.targets.yml)
- [.github/workflows.src/tests-reflection.tpl.yml](.github/workflows.src/tests-reflection.tpl.yml)
- [.github/workflows.src/tests.inc.yml](.github/workflows.src/tests.inc.yml)
- [.github/workflows.src/tests.tpl.yml](.github/workflows.src/tests.tpl.yml)
- [.github/workflows/tests-ha.yml](.github/workflows/tests-ha.yml)
- [.github/workflows/tests-inplace.yml](.github/workflows/tests-inplace.yml)
- [.github/workflows/tests-managed-pg.yml](.github/workflows/tests-managed-pg.yml)
- [.github/workflows/tests-patches.yml](.github/workflows/tests-patches.yml)
- [.github/workflows/tests-pg-versions.yml](.github/workflows/tests-pg-versions.yml)
- [.github/workflows/tests-pool.yml](.github/workflows/tests-pool.yml)
- [.github/workflows/tests-reflection.yml](.github/workflows/tests-reflection.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [edb/cli/__init__.py](edb/cli/__init__.py)
- [edb/edgeql-parser/Cargo.toml](edb/edgeql-parser/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-derive/Cargo.toml](edb/edgeql-parser/edgeql-parser-derive/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-python/Cargo.toml](edb/edgeql-parser/edgeql-parser-python/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-python/src/pynormalize.rs](edb/edgeql-parser/edgeql-parser-python/src/pynormalize.rs)
- [edb/edgeql-parser/src/hash.rs](edb/edgeql-parser/src/hash.rs)
- [edb/edgeql-parser/src/keywords.rs](edb/edgeql-parser/src/keywords.rs)
- [edb/edgeql-parser/src/lib.rs](edb/edgeql-parser/src/lib.rs)
- [edb/edgeql-parser/src/preparser.rs](edb/edgeql-parser/src/preparser.rs)
- [edb/edgeql-parser/src/schema_file.rs](edb/edgeql-parser/src/schema_file.rs)
- [edb/edgeql-parser/src/tokenizer.rs](edb/edgeql-parser/src/tokenizer.rs)
- [edb/edgeql-parser/tests/preparser.rs](edb/edgeql-parser/tests/preparser.rs)
- [edb/edgeql-parser/tests/tokenizer.rs](edb/edgeql-parser/tests/tokenizer.rs)
- [edb/edgeql/parser/grammar/keywords.py](edb/edgeql/parser/grammar/keywords.py)
- [edb/edgeql/parser/grammar/statements.py](edb/edgeql/parser/grammar/statements.py)
- [edb/graphql-rewrite/Cargo.toml](edb/graphql-rewrite/Cargo.toml)
- [edb/graphql-rewrite/src/lib.rs](edb/graphql-rewrite/src/lib.rs)
- [edb/server/compiler/status.py](edb/server/compiler/status.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document explains EdgeDB's build system which is responsible for compiling and assembling all components necessary for the database system. The build system handles both the core components written in Python and the performance-critical components written in Rust and C, as well as the bundled PostgreSQL server.

## Overview

EdgeDB's build system is implemented primarily through Python's setuptools with extensive customizations. The system builds and assembles several interconnected components:

1. A customized PostgreSQL server
2. Rust extensions for performance-critical parts
3. Cython extensions for Python/C integration
4. Parsers for EdgeQL
5. UI components
6. Various dependencies like libpg_query and pgvector

The build process is managed by custom commands added to `setup.py`, which handles the complex dependencies between components.

```mermaid
flowchart TB
    subgraph "Build Commands"
        setup["setup.py"]
        
        build["build"]
        build_postgres["build_postgres"]
        build_ext["build_ext"]
        build_rust["build_rust"]
        build_parsers["build_parsers"]
        build_libpq["build_libpg_query"]
        build_ui["build_ui"]
        
        setup --> build
        build --> build_libpq
        build --> build_rust
        build --> build_ext
        build --> build_parsers
        build --> build_postgres
        build --> build_ui
    end
    
    subgraph "Built Components"
        pg["PostgreSQL"]
        cython["Cython Extensions"]
        rust["Rust Extensions"]
        parsers["EdgeQL Parsers"]
        ui["UI (Studio)"]
        libpq["libpg_query"]
        pgvector["pgvector"]
        edbss["edb_stat_statements"]
    end
    
    build_postgres --> pg
    build_postgres --> pgvector
    build_postgres --> edbss
    build_ext --> cython
    build_rust --> rust
    build_parsers --> parsers
    build_libpq --> libpq
    build_ui --> ui
```

Sources: [setup.py:133-534](), [pyproject.toml:97-111]()

## Core Build Commands

EdgeDB extends Python's setuptools with several custom commands to handle its complex build needs:

| Command | Purpose |
|---------|---------|
| `build` | Main build command that orchestrates all other commands |
| `build_metadata` | Generates build metadata for configuration |
| `build_ext` | Compiles Cython extensions |
| `build_rust` | Compiles Rust extensions |
| `build_postgres` | Builds PostgreSQL from source with custom patches |
| `build_parsers` | Builds and serializes parser grammar specs |
| `build_ui` | Builds the EdgeDB Studio UI |
| `build_libpg_query` | Builds the PostgreSQL query parser library |
| `ci_helper` | Helper for CI systems to generate cache keys |

These commands are defined as classes in `setup.py` that extend setuptools command classes.

Sources: [setup.py:523-722](), [setup.py:1010-1022]()

## Build Process Flow

When building EdgeDB from source, the components are built in a specific order to satisfy dependencies between them:

```mermaid
flowchart TD
    subgraph "Build Flow"
        direction LR
        start["Start Build"]
        deps["Install Dependencies"]
        libpq["Build libpg_query"]
        rust["Build Rust Extensions"]
        cython["Build Cython Extensions"]
        parsers["Build Parsers"]
        postgres["Build PostgreSQL"]
        stolon["Build Stolon"]
        pgvector["Build pgvector"]
        edbss["Build edb_stat_statements"]
        bootstrap["Bootstrap EdgeDB"]
        finish["Complete Build"]
        
        start --> deps
        deps --> libpq
        deps --> rust
        libpq --> cython
        rust --> parsers
        cython --> parsers
        parsers --> postgres
        postgres --> pgvector
        postgres --> edbss
        postgres --> stolon
        pgvector --> bootstrap
        edbss --> bootstrap
        stolon --> bootstrap
        bootstrap --> finish
    end
```

Sources: [.github/workflows/tests.yml:162-298](), [setup.py:200-305]()

## PostgreSQL Build Process

One of the most complex parts of EdgeDB's build system is compiling PostgreSQL from source with custom patches and extensions:

```mermaid
flowchart TB
    subgraph "PostgreSQL Build"
        config["Configure PostgreSQL"]
        make["Make PostgreSQL"]
        contrib["Make Contrib Modules"]
        install["Install PostgreSQL"]
        pgvector["Build pgvector"]
        edbss["Build edb_stat_statements"]
        
        config --> make
        make --> contrib
        contrib --> install
        install --> pgvector
        install --> edbss
    end
```

The PostgreSQL build process:
1. Configures PostgreSQL with custom options like UUID support
2. Compiles PostgreSQL core
3. Compiles contrib modules
4. Installs PostgreSQL to a local directory
5. Builds and installs extensions (pgvector, edb_stat_statements)

The build system maintains a stamp file to track the PostgreSQL source state, helping avoid rebuilding unnecessarily.

Sources: [setup.py:200-386](), [.github/workflows/tests.yml:250-262]()

## Rust Extensions

EdgeDB uses Rust for performance-critical components, particularly parsers:

```mermaid
flowchart TB
    subgraph "Rust Extensions Build"
        setuptools_rust["setuptools-rust"]
        cargo["Cargo Build System"]
        edgeql_parser["edgeql-parser"]
        edgeql_parser_python["edgeql-parser-python"]
        graphql_rewrite["graphql-rewrite"]
        server_rust["server/_rust_native"]
        
        setuptools_rust --> cargo
        cargo --> edgeql_parser
        cargo --> graphql_rewrite
        cargo --> server_rust
        edgeql_parser --> edgeql_parser_python
    end
```

The Rust extensions include:
- EdgeQL parser (`edgeql-parser`)
- Python bindings for the EdgeQL parser (`edgeql-parser-python`)
- GraphQL rewriting tools
- Server native extensions

Sources: [Cargo.toml:2-15](), [setup.py:960-999](), [.github/workflows/tests.yml:162-192]()

## Cython Extensions

Cython is used for performance-critical Python components that need C-level performance:

```mermaid
flowchart TB
    subgraph "Cython Extensions"
        build_ext["build_ext command"]
        protocol["edb.protocol.protocol"]
        pgproto["edb.server.pgproto"]
        dbview["edb.server.dbview"]
        binary["edb.server.protocol.binary"]
        pg_ext["edb.server.protocol.pg_ext"]
        other["... other extensions"]
        
        build_ext --> protocol
        build_ext --> pgproto
        build_ext --> dbview
        build_ext --> binary
        build_ext --> pg_ext
        build_ext --> other
    end
```

The Cython extensions include modules for protocol handling, PostgreSQL communication, database views, and other performance-sensitive components.

Sources: [setup.py:1023-1142](), [.github/workflows/tests.yml:202-223]()

## Parser Build Process

EdgeDB builds its parsers in a separate step using a combination of Python grammar definitions and the Rust parser framework:

```mermaid
flowchart LR
    subgraph "Parser Build"
        grammar["EdgeQL Grammar Definition"]
        load["parsing.load_parser_spec()"]
        convert["parsing.spec_to_json()"]
        rust_parser["edb._edgeql_parser"]
        save["rust_parser.save_spec()"]
        compiled["Compiled Parser"]
        
        grammar --> load
        load --> convert
        convert --> rust_parser
        rust_parser --> save
        save --> compiled
    end
```

The parser build process:
1. Loads grammar definitions from Python
2. Converts the grammar to a JSON specification
3. Uses the Rust parser to compile and serialize the grammar
4. Saves the compiled parser for runtime use

Sources: [setup.py:914-958](), [.github/workflows/tests.yml:230-248]()

## UI Build Process

EdgeDB includes a web UI (EdgeDB Studio) that is built from a separate repository:

```mermaid
flowchart TB
    subgraph "UI Build"
        git_clone["Clone edgedb-studio repo"]
        checkout["Checkout specific version"]
        yarn_install["yarn install"]
        yarn_build["yarn build"]
        copy["Copy to shared data directory"]
        
        git_clone --> checkout
        checkout --> yarn_install
        yarn_install --> yarn_build
        yarn_build --> copy
    end
```

The UI build process:
1. Clones the EdgeDB Studio repository
2. Checks out a specific version
3. Installs dependencies with yarn
4. Builds the UI
5. Copies the built UI to EdgeDB's shared data directory

Sources: [setup.py:831-913](), [setup.py:41-43]()

## Build Caching

The build system implements extensive caching to speed up repeated builds, especially in CI environments:

```mermaid
flowchart TB
    subgraph "Build Caching"
        hash["Calculate Component Hashes"]
        rust_cache["Rust Extensions Cache"]
        ext_cache["Cython Extensions Cache"]
        pg_cache["PostgreSQL Cache"]
        libpq_cache["libpg_query Cache"]
        parser_cache["Parser Cache"]
        bootstrap_cache["Bootstrap Cache"]
        
        hash --> rust_cache
        hash --> ext_cache
        hash --> pg_cache
        hash --> libpq_cache
        hash --> parser_cache
        hash --> bootstrap_cache
    end
```

For each component, the system:
1. Calculates a hash of relevant source files
2. Checks if a cached version exists with that hash
3. Either uses the cached version or builds from scratch
4. Stores successful builds in the cache

This is especially visible in the GitHub Actions workflows, which use the cache extensively.

Sources: [.github/workflows/tests.yml:74-92](), [.github/workflows/tests.yml:110-147]()

## Development vs. Production Builds

The build system has several configuration options that affect how components are built:

| Environment Variable | Purpose |
|---------------------|---------|
| `EDGEDB_DEBUG` | Enables debug builds with optimizations disabled |
| `BUILD_EXT_MODE` | Controls what extensions to build (`both`, `py-only`, `rust-only`, `skip`) |
| `EDGEDB_BUILD_PG_CONFIG` | Custom path to pg_config to use |
| `EDGEDB_BUILD_OPENSSL_CFLAGS` | Custom OpenSSL compile flags |
| `EDGEDB_BUILD_OPENSSL_LDFLAGS` | Custom OpenSSL link flags |

Debug builds:
- Set `EDGEDB_DEBUG=1`
- Have optimizations disabled
- Include additional debugging information

Sources: [setup.py:49-63](), [setup.py:257-265](), [setup.py:773-784]()

## CI/CD Integration

The build system integrates closely with CI/CD pipelines through special commands and caching:

```mermaid
flowchart TB
    subgraph "CI/CD Integration"
        ci_helper["ci_helper command"]
        build_cache["Cache Build Artifacts"]
        test_workflow["Test Workflow"]
        pg_workflow["PostgreSQL Versions Workflow"]
        ha_workflow["High Availability Workflow"]
        
        ci_helper --> build_cache
        build_cache --> test_workflow
        build_cache --> pg_workflow
        build_cache --> ha_workflow
    end
```

The `ci_helper` command helps CI systems by:
- Calculating cache keys for component hashes
- Providing build paths for sharing between jobs
- Generating metadata for test coordination

Sources: [setup.py:595-694](), [.github/workflows/tests.yml:73-102]()

## Build Dependencies

The build system requires several tools and dependencies:

| Dependency | Purpose |
|------------|---------|
| Python 3.12+ | Main build environment |
| Rust | For compiling Rust extensions |
| C compiler | For compiling C extensions |
| Cython | For compiling Python/C extensions |
| OpenSSL | For cryptographic functions |
| Protobuf-c | For protocol buffer support |
| uuid-dev | For UUID support |
| bison/flex | For PostgreSQL grammar parsing |
| Go | For Stolon components |

The build backend also depends on `parsing` and `gel` packages.

Sources: [pyproject.toml:97-106](), [.github/workflows/tests.yml:158-159]()

## Conclusion

EdgeDB's build system is a sophisticated setup that manages the compilation and assembly of multiple components written in different languages. It uses setuptools as a foundation but extends it significantly with custom commands and processes. The system handles complex dependency management, cross-language integration, and build optimizations to create the final EdgeDB product.

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/Makefile](.github/Makefile)
- [.github/scripts/patches/compute-versions.py](.github/scripts/patches/compute-versions.py)
- [.github/scripts/patches/create-databases.py](.github/scripts/patches/create-databases.py)
- [.github/scripts/patches/test-downgrade.py](.github/scripts/patches/test-downgrade.py)
- [.github/workflows.src/build.inc.yml](.github/workflows.src/build.inc.yml)
- [.github/workflows.src/build.targets.yml](.github/workflows.src/build.targets.yml)
- [.github/workflows.src/nightly.targets.yml](.github/workflows.src/nightly.targets.yml)
- [.github/workflows.src/nightly.tpl.yml](.github/workflows.src/nightly.tpl.yml)
- [.github/workflows.src/release.targets.yml](.github/workflows.src/release.targets.yml)
- [.github/workflows.src/release.tpl.yml](.github/workflows.src/release.tpl.yml)
- [.github/workflows.src/tests-ha.tpl.yml](.github/workflows.src/tests-ha.tpl.yml)
- [.github/workflows.src/tests-managed-pg.tpl.yml](.github/workflows.src/tests-managed-pg.tpl.yml)
- [.github/workflows.src/tests-patches.tpl.yml](.github/workflows.src/tests-patches.tpl.yml)
- [.github/workflows.src/tests-pg-versions.tpl.yml](.github/workflows.src/tests-pg-versions.tpl.yml)
- [.github/workflows.src/tests-reflection.targets.yml](.github/workflows.src/tests-reflection.targets.yml)
- [.github/workflows.src/tests-reflection.tpl.yml](.github/workflows.src/tests-reflection.tpl.yml)
- [.github/workflows.src/tests.inc.yml](.github/workflows.src/tests.inc.yml)
- [.github/workflows.src/tests.tpl.yml](.github/workflows.src/tests.tpl.yml)
- [.github/workflows/dryrun.yml](.github/workflows/dryrun.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [.github/workflows/tests-ha.yml](.github/workflows/tests-ha.yml)
- [.github/workflows/tests-inplace.yml](.github/workflows/tests-inplace.yml)
- [.github/workflows/tests-managed-pg.yml](.github/workflows/tests-managed-pg.yml)
- [.github/workflows/tests-patches.yml](.github/workflows/tests-patches.yml)
- [.github/workflows/tests-pg-versions.yml](.github/workflows/tests-pg-versions.yml)
- [.github/workflows/tests-pool.yml](.github/workflows/tests-pool.yml)
- [.github/workflows/tests-reflection.yml](.github/workflows/tests-reflection.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [edb/cli/__init__.py](edb/cli/__init__.py)
- [edb/common/retryloop.py](edb/common/retryloop.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipelines used in the EdgeDB project. It covers the workflow architecture, build processes, testing mechanisms, and release workflows. For information about the build system itself, see [Build System](#7.1).

## Overview

EdgeDB's CI/CD infrastructure uses GitHub Actions to orchestrate a complex set of build, test, and deployment workflows across multiple operating systems and architectures. The system supports:

- Automated testing on every commit
- Nightly builds for unstable releases
- Release builds for stable versions
- Cross-platform package generation
- Deployment to package repositories

### Diagram: CI/CD Pipeline Architecture

```mermaid
flowchart TB
    subgraph "CI Triggers"
        PR["Pull Request"]
        Push["Push to Branch"]
        Schedule["Scheduled Runs"]
        Manual["Manual Trigger"]
    end

    subgraph "Core Workflows"
        Tests["Tests Workflow"]
        Nightly["Nightly Builds"]
        Release["Release Builds"]
        Testing["Testing Builds"]
    end

    subgraph "Specialized Tests"
        PGVersions["PostgreSQL Version Tests"]
        HATests["High Availability Tests"]
        ManagedPG["Managed PostgreSQL Tests"]
        PatchTests["Patching Tests"]
    end

    subgraph "Build Outputs"
        LinuxPkgs["Linux Packages"]
        MacOSPkgs["macOS Packages"]
        ArchiveBuilds["Archive Builds"]
    end

    PR --> Tests
    Push --> Tests
    Schedule --> Tests
    Schedule --> Nightly
    Schedule --> PGVersions
    Schedule --> HATests
    Schedule --> ManagedPG
    Manual --> Release
    Manual --> Testing
    Manual --> Nightly
    Manual --> PGVersions
    Manual --> HATests
    Manual --> ManagedPG
    Manual --> PatchTests

    Tests --> |"Pass"| PatchTests
    
    Nightly --> LinuxPkgs
    Nightly --> MacOSPkgs
    Nightly --> ArchiveBuilds
    Release --> LinuxPkgs
    Release --> MacOSPkgs
    Release --> ArchiveBuilds
    Testing --> LinuxPkgs
    Testing --> MacOSPkgs
    Testing --> ArchiveBuilds
```

Sources: [.github/workflows/tests.yml:1-13](), [.github/workflows/nightly.yml:1-11](), [.github/workflows/release.yml:1-6](), [.github/workflows/testing.yml:1-6](), [.github/workflows/tests-pg-versions.yml:1-13](), [.github/workflows/tests-ha.yml:1-10](), [.github/workflows/tests-managed-pg.yml:1-11](), [.github/workflows/tests-patches.yml:1-13]()

## Workflow Generation System

EdgeDB uses a template-based workflow generation system to manage its GitHub Actions workflows. This system ensures consistency across different workflows and simplifies maintenance.

### Diagram: Workflow Generation System

```mermaid
flowchart LR
    subgraph "Template Sources"
        TplFiles["Template Files\n*.tpl.yml"]
        IncFiles["Include Files\n*.inc.yml"]
        TargetFiles["Target Files\n*.targets.yml"]
    end

    subgraph "Generation Process"
        Makefile["Makefile Rules"]
        RenderScript["render.py Script"]
    end

    subgraph "Generated Workflows"
        WorkflowFiles["GitHub Action\nWorkflow Files\n*.yml"]
    end

    TplFiles --> RenderScript
    IncFiles --> RenderScript
    TargetFiles --> RenderScript
    Makefile --> |"Invokes"| RenderScript
    RenderScript --> WorkflowFiles
```

Sources: [.github/Makefile:1-22](), [.github/workflows.src/nightly.tpl.yml:1-15](), [.github/workflows.src/build.inc.yml:1-58](), [.github/workflows.src/nightly.targets.yml:1-5]()

## Key Workflows

### Tests Workflow

The main test workflow runs on pull requests and pushes to specific branches. It:

1. Builds the EdgeDB codebase
2. Runs Rust tests
3. Runs Python tests, divided into 16 shards for parallelization
4. Uploads test results

```mermaid
flowchart TD
    subgraph "Build Job"
        Checkout["Checkout Code"]
        SetupPython["Setup Python"]
        ComputeCache["Compute Cache Keys"]
        BuildRust["Build Rust Extensions"]
        BuildCython["Build Cython Extensions"]
        BuildParsers["Build Parsers"]
        BuildPostgres["Build PostgreSQL"]
        BootstrapServer["Bootstrap EdgeDB Server"]
    end

    subgraph "Cargo Test Job"
        CargoSetup["Setup Rust Environment"]
        CargoTest["Run Cargo Tests"]
    end

    subgraph "Python Test Job"
        TestSetup["Setup Test Environment"]
        RunTests["Run Tests (16 Shards)"]
        UploadResults["Upload Test Results"]
    end

    Checkout --> SetupPython
    SetupPython --> ComputeCache
    ComputeCache --> BuildRust
    BuildRust --> BuildCython
    BuildCython --> BuildParsers
    BuildParsers --> BuildPostgres
    BuildPostgres --> BootstrapServer

    BuildRust --> CargoSetup
    CargoSetup --> CargoTest
    
    BootstrapServer --> TestSetup
    TestSetup --> RunTests
    RunTests --> UploadResults
```

Sources: [.github/workflows/tests.yml:15-543]()

### Nightly Builds Workflow

Runs daily or on manual trigger to create nightly packages:

1. Determines which platforms need rebuilding
2. Builds packages for each platform in parallel
3. Tests the packages
4. Publishes packages to repositories

```mermaid
flowchart TD
    subgraph "Preparation Job"
        DetermineSCM["Determine SCM Revision"]
        CheckExisting["Check Existing Packages"]
        SetOutputs["Set Build Matrix Outputs"]
    end

    subgraph "Build Jobs (Per Platform)"
        BuildPkg["Build Package"]
        UploadArtifact["Upload Artifact"]
    end

    subgraph "Test Jobs (Per Platform)"
        DownloadArtifact["Download Artifact"]
        TestPackage["Test Package"]
    end

    subgraph "Publish Jobs"
        CollectArtifacts["Collect Artifacts"]
        PublishToRepo["Publish to Repository"]
    end

    DetermineSCM --> CheckExisting
    CheckExisting --> SetOutputs
    SetOutputs --> BuildPkg
    BuildPkg --> UploadArtifact
    UploadArtifact --> DownloadArtifact
    DownloadArtifact --> TestPackage
    TestPackage --> CollectArtifacts
    CollectArtifacts --> PublishToRepo
```

Sources: [.github/workflows/nightly.yml:12-602](), [.github/workflows.src/build.inc.yml:59-216]()

### Release Workflow

Builds and publishes official release packages:

1. Builds packages for all supported platforms
2. Tests the packages
3. Publishes packages to repositories

The release workflow is similar to the nightly workflow but always builds all packages without checking for existing ones.

Sources: [.github/workflows/release.yml:8-640]()

## Build Platforms and Architectures

EdgeDB builds packages for multiple platforms and architectures:

| Platform Type | Operating Systems | Architectures |
|---------------|-------------------|---------------|
| Debian-based | Debian Buster, Bullseye, Bookworm | x86_64, aarch64 |
| | Ubuntu Focal, Jammy, Noble | x86_64, aarch64 |
| Red Hat-based | CentOS 8 | x86_64, aarch64 |
| | Rocky Linux 9 | x86_64, aarch64 |
| Generic Linux | Linux (glibc) | x86_64, aarch64 |
| | Linux (musl) | x86_64, aarch64 |
| macOS | macOS | x86_64, aarch64 |

Each platform/architecture combination has its own build job in the workflow, which runs on appropriate runners.

Sources: [.github/workflows.src/build.targets.yml:6-82](), [.github/workflows/nightly.yml:604-1054](), [.github/workflows/release.yml:16-638]()

## Package Building Process

### Diagram: Package Building Process

```mermaid
flowchart TD
    subgraph "Setup Phase"
        Checkout["Checkout Code"]
        SetupEnv["Setup Build Environment"]
    end

    subgraph "Build Phase"
        BuildExtensions["Build Extensions"]
        BuildPostgres["Build PostgreSQL"]
        BuildUI["Build EdgeDB UI"]
        BuildParsers["Build Parser"]
        ApplyOptimizations["Apply Optimizations"]
    end

    subgraph "Package Phase"
        CreatePackage["Create Package"]
        SignPackage["Sign Package"]
    end

    subgraph "Test Phase"
        InstallPackage["Install Package"]
        RunTests["Run Basic Tests"]
    end

    subgraph "Publish Phase"
        UploadPackage["Upload Package to Repository"]
        UpdateIndices["Update Repository Indices"]
    end

    Checkout --> SetupEnv
    SetupEnv --> BuildExtensions
    BuildExtensions --> BuildPostgres
    BuildPostgres --> BuildUI
    BuildUI --> BuildParsers
    BuildParsers --> ApplyOptimizations
    ApplyOptimizations --> CreatePackage
    CreatePackage --> SignPackage
    SignPackage --> InstallPackage
    InstallPackage --> RunTests
    RunTests --> UploadPackage
    UploadPackage --> UpdateIndices
```

Sources: [setup.py:595-613](), [.github/workflows/nightly.yml:612-690](), [.github/workflows/release.yml:22-147]()

## Specialized Test Workflows

### PostgreSQL Version Tests

Tests EdgeDB with different PostgreSQL versions to ensure compatibility:

```mermaid
flowchart TD
    subgraph "Build Job"
        BuildComponents["Build EdgeDB Components"]
    end

    subgraph "Test Matrix"
        PG14["PostgreSQL 14"]
        PG15["PostgreSQL 15"]
        PG16["PostgreSQL 16"]
        PG17["PostgreSQL 17"]
        PG17MT["PostgreSQL 17\nMulti-tenant"]
        PG17RC["PostgreSQL 17\nRemote Compiler"]
    end

    subgraph "Test Process"
        SetupService["Setup PostgreSQL Service"]
        RunEdgeDBTests["Run EdgeDB Tests"]
        CollectResults["Collect Results"]
    end

    BuildComponents --> PG14 & PG15 & PG16 & PG17 & PG17MT & PG17RC
    PG14 & PG15 & PG16 & PG17 & PG17MT & PG17RC --> SetupService
    SetupService --> RunEdgeDBTests
    RunEdgeDBTests --> CollectResults
```

Sources: [.github/workflows/tests-pg-versions.yml:301-331]()

### High Availability Tests

Tests EdgeDB's high availability features:

```mermaid
flowchart TD
    subgraph "Build Job"
        BuildEdgeDB["Build EdgeDB"]
    end

    subgraph "Test Job"
        SetupStolon["Setup Stolon"]
        ConfigureHA["Configure HA Cluster"]
        RunHATests["Run HA Tests"]
    end

    BuildEdgeDB --> SetupStolon
    SetupStolon --> ConfigureHA
    ConfigureHA --> RunHATests
```

Sources: [.github/workflows/tests-ha.yml:12-260]()

### Managed PostgreSQL Tests

Tests EdgeDB with cloud-managed PostgreSQL instances:

```mermaid
flowchart TD
    subgraph "Build Job"
        BuildComponents["Build EdgeDB Components"]
    end

    subgraph "Test Jobs"
        SetupAWS["Setup AWS Credentials"]
        SetupGCP["Setup GCP Credentials"]
        SetupAzure["Setup Azure Credentials"]
        DeployPG["Deploy Managed PostgreSQL"]
        RunTests["Run EdgeDB Tests"]
        CollectResults["Collect Results"]
        CleanupResources["Cleanup Cloud Resources"]
    end

    BuildComponents --> SetupAWS & SetupGCP & SetupAzure
    SetupAWS & SetupGCP & SetupAzure --> DeployPG
    DeployPG --> RunTests
    RunTests --> CollectResults
    CollectResults --> CleanupResources
```

Sources: [.github/workflows/tests-managed-pg.yml:12-458]()

## Caching Strategy

EdgeDB's CI/CD system uses extensive caching to speed up builds:

| Cache Type | Purpose | Cache Key Based On |
|------------|---------|-------------------|
| Rust extensions | Compiled Rust code | Hash of Rust source files |
| Cython extensions | Compiled Cython code | Hash of Cython source files |
| Parser | Compiled parsers | Hash of parser grammar files |
| PostgreSQL | Compiled PostgreSQL | PostgreSQL Git revision |
| libpg_query | Compiled libpg_query | libpg_query Git revision |
| Bootstrap | Bootstrap data | Hash of bootstrap source files |

This caching system dramatically reduces build times for workflows that don't modify specific components.

Sources: [.github/workflows/tests.yml:110-148](), [.github/workflows.src/tests.inc.yml:68-107]()

## CI Command Helpers

The CI/CD system includes specialized commands for CI operations, defined in `setup.py`:

```mermaid
classDiagram
    class ci_helper {
        +run(type)
        +create_hash_for_rust()
        +create_hash_for_ext()
        +create_hash_for_parsers()
        +get_postgres_revision()
        +get_bootstrap_hash()
        +get_build_paths()
    }
    
    class build_postgres {
        +run()
        +compile_postgres()
        +compile_pgvector()
    }
    
    class build_libpg_query {
        +run()
        +compile_libpg_query()
    }
    
    class build_ext {
        +run()
        +build_cython_extensions()
    }
    
    class build_rust {
        +run()
        +build_rust_extensions()
    }
    
    class build {
        +run()
        +orchestrate_build_steps()
    }
    
    build --> build_rust
    build --> build_ext
    build --> build_libpg_query
    build --> build_postgres
    ci_helper --> build
```

Sources: [setup.py:595-694](), [setup.py:738-754]()

## Release Process

The release process involves:

1. Manual trigger of the release workflow
2. Building packages for all supported platforms
3. Testing packages to ensure functionality
4. Publishing packages to appropriate repositories

For nightly builds, the process is similar but runs automatically on a schedule and only builds packages that don't exist for the current revision.

Sources: [.github/workflows/release.yml:1-8](), [.github/workflows/nightly.yml:1-12]()

## Workflow File Generation

EdgeDB uses Jinja2-based templates to generate workflow files:

```mermaid
flowchart LR
    subgraph "Source Files"
        TemplateFiles["Template Files\n*.tpl.yml"]
        IncludeFiles["Include Files\n*.inc.yml"]
        TargetFiles["Target Files\n*.targets.yml"]
    end
    
    subgraph "Build Process"
        Makefile["Makefile"]
        RenderPy["render.py"]
    end
    
    subgraph "Generated Files"
        WorkflowYml["Workflow YAML Files"]
    end
    
    TemplateFiles --> RenderPy
    IncludeFiles --> RenderPy
    TargetFiles --> RenderPy
    Makefile --> |"Invokes"| RenderPy
    RenderPy --> WorkflowYml
```

This templating system allows for:
- Reusing common workflow patterns
- Defining build targets in a centralized place
- Consistently generating workflows for different purposes

Sources: [.github/Makefile:1-22](), [.github/workflows.src/nightly.tpl.yml:1-15](), [.github/workflows.src/build.inc.yml:1-58]()

## Package Publishing Infrastructure

Once packages are built and tested, they are published to the appropriate repositories:

```mermaid
flowchart TD
    subgraph "Package Types"
        DebPkg["Debian Packages\n.deb"]
        RPMPkg["RPM Packages\n.rpm"]
        TarPkg["Tar Archives\n.tar.gz"]
    end
    
    subgraph "Publishing Targets"
        AptRepo["Apt Repository"]
        YumRepo["Yum Repository"]
        ArchiveRepo["Archive Repository"]
    end
    
    subgraph "Distribution Channels"
        NightlyChannel["Nightly Channel"]
        TestingChannel["Testing Channel"]
        StableChannel["Stable Channel"]
    end
    
    DebPkg --> AptRepo
    RPMPkg --> YumRepo
    TarPkg --> ArchiveRepo
    
    AptRepo --> NightlyChannel & TestingChannel & StableChannel
    YumRepo --> NightlyChannel & TestingChannel & StableChannel
    ArchiveRepo --> NightlyChannel & TestingChannel & StableChannel
```

Sources: [.github/workflows.src/nightly.targets.yml:1-5](), [.github/workflows.src/build.inc.yml:216-467]()

## Conclusion

EdgeDB's CI/CD pipelines demonstrate a comprehensive approach to automated testing, building, and deployment across multiple platforms and architectures. The system uses advanced templating, caching, and parallelization techniques to efficiently manage the build process. The specialized test workflows ensure compatibility with different PostgreSQL versions and deployment scenarios.

This infrastructure enables the EdgeDB team to maintain high quality standards while supporting a wide range of deployment targets and ensuring compatibility across different environments.

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/common/traceback.py](edb/common/traceback.py)
- [edb/server/args.py](edb/server/args.py)
- [edb/server/cluster.py](edb/server/cluster.py)
- [edb/server/main.py](edb/server/main.py)
- [edb/server/pgcluster.py](edb/server/pgcluster.py)
- [edb/server/protocol/frontend.pxd](edb/server/protocol/frontend.pxd)
- [edb/server/protocol/frontend.pyx](edb/server/protocol/frontend.pyx)
- [edb/server/protocol/protocol.pxd](edb/server/protocol/protocol.pxd)
- [edb/server/protocol/protocol.pyx](edb/server/protocol/protocol.pyx)
- [edb/server/server.py](edb/server/server.py)
- [edb/testbase/server.py](edb/testbase/server.py)
- [edb/tools/test/__init__.py](edb/tools/test/__init__.py)
- [edb/tools/test/decorators.py](edb/tools/test/decorators.py)
- [edb/tools/test/loader.py](edb/tools/test/loader.py)
- [edb/tools/test/mproc_fixes.py](edb/tools/test/mproc_fixes.py)
- [edb/tools/test/results.py](edb/tools/test/results.py)
- [edb/tools/test/runner.py](edb/tools/test/runner.py)
- [edb/tools/toy_eval_model.py](edb/tools/toy_eval_model.py)
- [tests/test_eval_model.py](tests/test_eval_model.py)
- [tests/test_eval_model_group.py](tests/test_eval_model_group.py)
- [tests/test_server_auth.py](tests/test_server_auth.py)
- [tests/test_server_ops.py](tests/test_server_ops.py)

</details>



This document explains the comprehensive testing infrastructure of EdgeDB. It covers the test framework architecture, test runner, base classes for tests, server management for testing, and specialized testing tools. For information about continuous integration and deployment pipelines, see [CI/CD Pipelines](#7.2).

## Test Framework Architecture

The EdgeDB test infrastructure is built on top of Python's `unittest` framework with significant extensions to handle the specific needs of testing a distributed database system. The framework enables both unit testing of individual components and integration testing of the complete system.

### Core Test Components

```mermaid
flowchart TB
    subgraph "Test Framework Components"
        TestCase["TestCase"]
        ClusterTestCase["ClusterTestCase"]
        ConnectedTestCase["ConnectedTestCase"]
        TestRunner["TestRunner"]
        ParallelTestSuite["ParallelTestSuite"]
        SequentialTestSuite["SequentialTestSuite"]
    end

    subgraph "Server Components"
        Server["ServerInstance"]
        Cluster["PgCluster"]
        DBView["DatabaseView"]
    end

    subgraph "Test Utilities"
        HTTP["HttpClient"]
        Decorators["Test Decorators"]
        ToyEval["ToyEvaluator"]
    end

    TestCase --> ClusterTestCase
    ClusterTestCase --> ConnectedTestCase
    
    TestRunner --> ParallelTestSuite
    TestRunner --> SequentialTestSuite
    
    ClusterTestCase --> Server
    Server --> Cluster
    ConnectedTestCase --> DBView
    
    ClusterTestCase --> HTTP
    TestCase --> Decorators
    ToyEval --> TestRunner
```

Sources: [edb/testbase/server.py:266-1152]()), [edb/tools/test/runner.py:306-458](), [edb/server/cluster.py:53-106]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Runner as TestRunner
    participant Worker as TestWorkerProcess
    participant TestCase
    participant Server as EdgeDBServer
    participant PG as PostgresCluster

    User->>Runner: edb test [options]
    Runner->>Runner: discover_tests()
    Runner->>Runner: filter_tests()
    
    alt Parallel Mode
        Runner->>Worker: create_worker_processes()
        Worker->>Worker: init_worker()
        Runner->>Worker: assign_tests()
        Worker->>TestCase: run_test()
    else Sequential Mode
        Runner->>TestCase: run_test()
    end
    
    TestCase->>Server: start_server()
    Server->>PG: ensure_cluster()
    PG->>PG: start()
    Server->>Server: bootstrap()
    
    TestCase->>Server: connect()
    TestCase->>TestCase: execute_test()
    TestCase->>Server: disconnect()
    
    alt Test Complete
        TestCase->>Server: stop_server()
        Server->>PG: stop()
    end
    
    Worker->>Runner: report_results()
    Runner->>User: display_results()
```

Sources: [edb/tools/test/__init__.py:57-140](), [edb/tools/test/runner.py:183-192](), [edb/testbase/server.py:612-673]()

## Base Test Classes

EdgeDB provides several base test classes that extend Python's `unittest.TestCase` with custom functionality for testing EdgeDB components.

### TestCase

The foundational class `TestCase` in [edb/testbase/server.py:266-414]() extends `unittest.TestCase` with:

- Asynchronous test execution support
- Failure annotation capabilities
- Retry mechanisms for handling potential transient failures
- Test cancellation support

Key methods include:

```python
# Annotate test failure with additional context
add_fail_notes(**kwargs)

# Context manager for safe setup/assertion blocks
@contextlib.contextmanager
annotate(**kwargs)

# Retry mechanisms for handling transient failures
@staticmethod
try_until_succeeds(*, ignore=None, ignore_regexp=None, delay=0.5, timeout=5)
```

### ClusterTestCase

The `ClusterTestCase` [edb/testbase/server.py:783-961]() builds on `TestCase` and adds:

- Automatic EdgeDB server instance creation for tests
- HTTP client for testing HTTP endpoints
- Server metrics and status verification
- Transaction isolation control

Key methods include:

```python
# Get connection parameters for the test server
get_connect_args(*, cluster=None, database=edgedb_defines.EDGEDB_SUPERUSER_DB)

# Create an HTTP connection to test the server's HTTP endpoints
@contextlib.contextmanager
http_con(server=None, keep_alive=True)

# Verify there are no background errors in the server
ensure_no_background_server_errors()
```

### ConnectedTestCase

The `ConnectedTestCase` [edb/testbase/server.py:973-1152]() extends `ClusterTestCase` and automatically:

- Establishes a database connection before each test
- Sets up and tears down transactions around tests
- Provides query execution and result verification

Key methods include:

```python
# Connect to the test database
@classmethod
async def connect(cls, *, cluster=None, database=edgedb_defines.EDGEDB_SUPERUSER_DB)

# Verify query results match expectations
async def assert_query_result(self, query, exp_result_json, ...)
```

Sources: [edb/testbase/server.py:266-414](), [edb/testbase/server.py:783-961](), [edb/testbase/server.py:973-1152]()

## Test Runner

The test runner is responsible for discovering, organizing, and executing tests, with support for parallel execution, test filtering, and customized reporting.

### Runner Architecture

The test runner is built around extended versions of Python's `unittest` components:

- `StreamingTestSuite`: Enhanced test suite for streaming test execution
- `ParallelTestSuite`: Test suite for parallel execution across multiple processes
- `SequentialTestSuite`: Test suite for sequential execution in a single process
- `ParallelTextTestResult`: Enhanced test result collector for parallel testing

```mermaid
classDiagram
    class TestRunner {
        +run(files, options)
        -setup_cluster()
        -discover_tests()
        -get_suite()
    }
    
    class ParallelTestSuite {
        +tests
        +server_conn
        +num_workers
        +run(result)
    }
    
    class SequentialTestSuite {
        +tests
        +server_conn
        +run(result)
    }
    
    class StreamingTestSuite {
        +run(test, result)
        +_run(test, result)
    }
    
    class WorkerProcess {
        +init_worker()
        +run_test(test)
        +shutdown_worker()
    }
    
    class ChannelingTestResult {
        +queue
        +startTest()
        +addSuccess()
        +addError()
    }
    
    TestRunner --> ParallelTestSuite : creates
    TestRunner --> SequentialTestSuite : creates
    ParallelTestSuite --> WorkerProcess : spawns
    WorkerProcess --> StreamingTestSuite : uses
    WorkerProcess --> ChannelingTestResult : reports to
```

Sources: [edb/tools/test/runner.py:132-181](), [edb/tools/test/runner.py:214-241](), [edb/tools/test/runner.py:306-421]()

### Parallel Test Execution

The test runner supports parallel execution through:

1. Creating a pool of worker processes
2. Distributing tests across workers
3. Using a `ChannelingTestResult` to collect results from all workers
4. Monitoring worker status and health

Key implementation points:

```python
# Worker initialization
def init_worker(status_queue, param_queue, result_queue, additional_init):
    # Set up environment for worker
    # Initialize test result reporting
    # Configure database connections

# Test execution in worker
def _run_test(workload):
    # Execute test or test suite
    # Report results through channel

# Monitor thread for collecting results
def monitor_thread(queue, result):
    # Process messages from worker processes
    # Update main process result object
```

Sources: [edb/tools/test/runner.py:87-129](), [edb/tools/test/runner.py:183-192](), [edb/tools/test/runner.py:280-293]()

### Test Discovery and Filtering

The test runner includes:

- **File-based discovery**: Finding test modules in specified files or directories
- **Pattern-based filtering**: Including or excluding tests based on regular expressions
- **Sharding**: Running a subset of tests based on shard specifications

Sources: [edb/tools/test/loader.py:27-79](), [edb/tools/test/__init__.py:116-140]()

## Server Management for Tests

A critical aspect of the test infrastructure is managing EdgeDB server instances for tests.

### Cluster Initialization

Tests that require a running EdgeDB server use the following components:

1. `BaseCluster` [edb/server/cluster.py:98-336](): Abstract base class for managing a database cluster
2. `Cluster` and related classes: Implementation for local PostgreSQL-backed clusters
3. `init_cluster` [edb/testbase/server.py:612-673](): Function to initialize a cluster for testing

The initialization process:

```mermaid
flowchart TD
    subgraph "Test Setup"
        InitCluster["init_cluster()"]
        TempCluster["TempCluster/TempClusterWithRemotePg"]
        Bootstrap["bootstrap.ensure_bootstrapped()"]
    end
    
    subgraph "PostgreSQL Management"
        PgCluster["pgcluster.Cluster/RemoteCluster"]
        EnsureInit["ensure_initialized()"]
        StartPg["cluster.start()"]
    end
    
    subgraph "EdgeDB Server Configuration"
        ConfigSettings["Compiler/Schema/Config"]
        InitServer["server initialization"]
    end
    
    InitCluster --> TempCluster
    TempCluster --> PgCluster
    PgCluster --> EnsureInit
    EnsureInit --> StartPg
    
    InitCluster --> Bootstrap
    Bootstrap --> ConfigSettings
    ConfigSettings --> InitServer
```

Sources: [edb/testbase/server.py:612-673](), [edb/server/cluster.py:98-336](), [edb/server/main.py:172-186]()

### Test Database Setup

For test isolation, the infrastructure supports:

1. **Temporary clusters**: Creating ephemeral database clusters for tests
2. **Database isolation**: Running tests in separate databases
3. **Transaction isolation**: Running tests within transactions that are rolled back

```python
# In ClusterTestCase setup
@classmethod
def setUpClass(cls):
    super().setUpClass()
    cls.cluster = _start_cluster(
        loop=cls.loop,
        cleanup_atexit=True,
        http_endpoint_security=edgedb_args.ServerEndpointSecurityMode.Optional,
    )
    
# In ConnectedTestCase setup
def setUp(self):
    if self.TRANSACTION_ISOLATION:
        self.xact = self.con.transaction()
        self.loop.run_until_complete(self.xact.start())

# In ConnectedTestCase teardown
def tearDown(self):
    try:
        if self.TRANSACTION_ISOLATION:
            self.loop.run_until_complete(self.xact.rollback())
            del self.xact
    finally:
        super().tearDown()
```

Sources: [edb/testbase/server.py:818-827](), [edb/testbase/server.py:1042-1076]()

## Specialized Testing Tools

EdgeDB provides specialized tools for testing specific aspects of the system.

### HTTP Testing Framework

The `TestCaseWithHttpClient` [edb/testbase/server.py:432-560]() class provides utilities for testing HTTP endpoints:

```python
# Create an HTTP connection to the test server
@classmethod
@contextlib.contextmanager
def http_con(cls, server, keep_alive=True)

# Send an HTTP request and read the response
@classmethod
def http_con_request(cls, http_con, params=None, *, prefix=None, headers=None)

# Send a JSON request and parse the response
@classmethod
def http_con_json_request(cls, http_con, params=None, *, body, path="")
```

Sources: [edb/testbase/server.py:432-560]()

### Toy EdgeQL Evaluator

The `toy_eval_model.py` [edb/tools/toy_eval_model.py:1-664]() module provides a simplified EdgeQL evaluator for testing query semantics without a full server:

```python
# Parse an EdgeQL query
def parse(query_str)

# Execute a query against the toy database
def go(query, db, singleton_cheating=False)

# Create a test database
def mk_db(data, schema_computables)
```

Sources: [edb/tools/toy_eval_model.py:1-664](), [tests/test_eval_model.py:37-49]()

### Test Decorators

The test infrastructure includes decorators [edb/tools/test/decorators.py:32-74]() for managing test behavior:

```python
# Mark a test as expected to fail
def xfail(reason, *, unless=False)

# Mark a test as expected to raise an error
def xerror(reason, *, unless=False)

# Mark a test as not implemented yet
def not_implemented(reason)

# Set a timeout for an async test
def async_timeout(timeout)
```

Sources: [edb/tools/test/decorators.py:32-74]()

## Writing Tests

### Basic Test Structure

A typical EdgeDB test follows this pattern:

```python
class TestFeature(tb.ConnectedTestCase):
    async def test_feature_works(self):
        # Execute queries against self.con
        result = await self.con.query('SELECT 1')
        
        # Verify results
        self.assertEqual(result, [1])
```

### Common Test Patterns

1. **Query result testing**:
   ```python
   await self.assert_query_result(
       'SELECT User { name, email }',
       [{'name': 'Alice', 'email': 'alice@example.com'}]
   )
   ```

2. **Transaction isolation**:
   ```python
   # For tests that should run in a transaction:
   class TestFeatureInTransaction(tb.ConnectedTestCase):
       TRANSACTION_ISOLATION = True
       
   # For tests that manage their own transactions:
   class TestManualTransactions(tb.ConnectedTestCase):
       TRANSACTION_ISOLATION = False
   ```

3. **HTTP endpoint testing**:
   ```python
   with self.http_con() as http_con:
       body, headers, status = self.http_con_request(
           http_con, path='/server/status/ready'
       )
       self.assertEqual(status, http.HTTPStatus.OK)
   ```

Sources: [tests/test_server_ops.py:54-72](), [tests/test_server_auth.py:50-97]()

## Test Execution

### Running Tests

The test runner is invoked through the EdgeDB CLI:

```bash
# Run all tests
edb test

# Run specific test files or directories
edb test tests/test_server_ops.py

# Run tests in parallel
edb test -j8

# Run tests with pattern matching
edb test -k test_feature
```

### Test Output Formats

The test runner supports multiple output formats:

1. **Simple**: Basic dots and letters indicating test status
2. **Stacked**: Progress bar with test counts and timings
3. **Verbose**: Full test names and results

```
simple:   ..F.....s....
stacked:  [====================] 123/123 passed (5 skipped)
verbose:  test_feature_works (tests.test_feature.TestFeature) ... ok
```

Sources: [edb/tools/test/__init__.py:57-140](), [edb/tools/test/runner.py:460-476]()

## Conclusion

EdgeDB's test infrastructure provides a comprehensive framework for testing all aspects of the database system, from individual components to full integration tests. By extending Python's unittest framework with custom functionality for database server management, parallel test execution, and specialized testing tools, it enables thorough testing of EdgeDB's complex distributed architecture.

---

# Page: Debugging Utilities

# Debugging Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/server/compiler/compiler.py](edb/server/compiler/compiler.py)
- [edb/server/compiler/dbstate.py](edb/server/compiler/dbstate.py)
- [edb/server/dbview/dbview.pxd](edb/server/dbview/dbview.pxd)
- [edb/server/dbview/dbview.pyx](edb/server/dbview/dbview.pyx)
- [edb/server/pgcon/pgcon.pxd](edb/server/pgcon/pgcon.pxd)
- [edb/server/pgcon/pgcon.pyx](edb/server/pgcon/pgcon.pyx)
- [edb/server/protocol/binary.pxd](edb/server/protocol/binary.pxd)
- [edb/server/protocol/binary.pyx](edb/server/protocol/binary.pyx)
- [edb/server/protocol/execute.pyx](edb/server/protocol/execute.pyx)
- [edb/server/protocol/pg_ext.pxd](edb/server/protocol/pg_ext.pxd)
- [edb/server/protocol/pg_ext.pyx](edb/server/protocol/pg_ext.pyx)
- [tests/common/test_debug.py](tests/common/test_debug.py)
- [tests/test_server_proto.py](tests/test_server_proto.py)

</details>



This page documents the debugging tools and utilities available in EdgeDB for development, troubleshooting, and diagnostic purposes. These tools are primarily intended for EdgeDB developers and advanced users who need to troubleshoot issues with the database server, understand internal behavior, or diagnose performance problems.

## Overview of Debugging Features

EdgeDB provides several debugging mechanisms, ranging from built-in debug flags to detailed logging facilities. These utilities help developers track the execution flow, diagnose issues, and understand the internal behavior of the system.

```mermaid
flowchart TD
    subgraph "Debugging Facilities"
        DebugFlags["Debug Flags System"]
        Logging["Logging System"]
        DevMode["Development Mode"]
        ProtocolDebug["Protocol Debugging"]
        CompilerDebug["Compiler Debugging"]
    end

    subgraph "Diagnostic Points"
        TransactionDiag["Transaction Diagnostics"]
        QueryTracking["Query Tracking"]
        CacheDiag["Cache Diagnostics"]
        ProtocolTracing["Protocol Tracing"]
    end

    DebugFlags --> QueryTracking
    DebugFlags --> CacheDiag
    DebugFlags --> CompilerDebug
    DevMode --> ProtocolTracing
    DevMode --> TransactionDiag
    Logging --> QueryTracking
    Logging --> TransactionDiag
    Logging --> ProtocolTracing
```

Sources: [edb/common/debug.py](), [edb/server/protocol/binary.pyx:144-146](), [edb/server/protocol/binary.pyx:191-188]()

## Debug Flags System

EdgeDB uses a system of debug flags that can be enabled to provide additional diagnostic information or modify system behavior for debugging purposes.

### Core Debug Flags

The following table lists the most commonly used debug flags:

| Flag | Purpose | Effect |
|------|---------|--------|
| `edgeql_compile` | Debug EdgeQL compilation | Enables detailed logging of EdgeQL compilation process |
| `disable_qcache` | Disable query cache | Forces recompilation of queries, bypassing the cache |
| `pgsql_debug` | Debug PostgreSQL interactions | Logs detailed information about interactions with PostgreSQL |
| `server_proto` | Debug server protocol | Traces protocol messages between client and server |
| `disable_normalization` | Disable query normalization | Bypasses the normalization process for EdgeQL queries |
| `edgeql_disable_normalization` | Disable EdgeQL normalization | Same as above but specific to EdgeQL |

### Using Debug Flags

Debug flags can be set through environment variables or when starting the EdgeDB server. For example:

```bash
EDGEDB_DEBUG_FLAGS=edgeql_compile,disable_qcache edgedb-server
```

In code, debug flags are checked to conditionally enable debugging behavior:

```python
if debug.flags.edgeql_compile:
    # Additional compilation diagnostics
```

Sources: [edb/server/compiler/compiler.py:145-146](), [tests/common/test_debug.py:27-31]()

## Connection and Protocol Debugging

EdgeDB provides tools for debugging the communication protocol between clients and the server.

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "EdgeDB Server" as S
    participant "Backend (PostgreSQL)" as P
    
    C->>S: Client Handshake
    Note over S: debug_print connection details
    S->>P: PostgreSQL connection
    Note over S: Trace protocol messages if server_proto flag enabled
    S->>C: Server Handshake
    
    C->>S: Execute Query
    Note over S: debug_print query details
    S->>P: Convert to SQL & Execute
    P->>S: Results
    S->>C: Formatted Results
```

### Protocol Tracing

When the `server_proto` debug flag is enabled, EdgeDB will log detailed information about protocol messages:

```python
def debug_print(self, *args):
    print(
        '::EDGEPROTO::',
        f'id:{self._id}',
        f'in_tx:{int(self._dbview.in_tx())}',
        f'tx_error:{int(self._dbview.in_tx_error())}',
        *args,
        file=sys.stderr,
    )
```

This allows developers to trace:
- Connection establishment
- Query execution flow
- Transaction states
- Error conditions

Sources: [edb/server/protocol/binary.pyx:168-188]()

### Development Mode Features

In development mode, EdgeDB exposes additional debugging information:

```python
# In dev mode we expose the backend postgres DSN
if self.server.in_dev_mode():
    params = self.tenant.get_pgaddr()
    params.update(database=self.tenant.get_pg_dbname(
        self.get_dbview().dbname
    ))
    params.clear_server_settings()
    self.write_status(b'pgdsn', params.to_dsn().encode())
```

This allows direct access to the underlying PostgreSQL database for debugging purposes.

Sources: [edb/server/protocol/binary.pyx:299-306]()

## Query Compilation Debugging

EdgeDB provides utilities for debugging the query compilation process, which is particularly useful when developing new query features or troubleshooting complex queries.

```mermaid
flowchart TD
    Query["EdgeQL Query"] --> Parser["Parser"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> IRGen["IR Generation"]
    
    subgraph "Compilation Debugging Points"
        direction LR
        DebugAST["AST Debug"]
        DebugIR["IR Debug"]
        DebugSQL["SQL Debug"]
    end
    
    Parser -.-> DebugAST
    IRGen -.-> DebugIR
    IRGen --> SQLGen["SQL Generation"]
    SQLGen -.-> DebugSQL
    SQLGen --> ExecSQL["Execute SQL"]
    
    class DebugAST,DebugIR,DebugSQL debugNode
    classDef debugNode stroke-dasharray: 5 5
```

### Query Parsing Tracing

When the `edgeql_compile` flag is enabled, EdgeDB will output detailed information about the query parsing process:

```python
def _tokenize(
    self,
    eql: bytes,
    lang: enums.InputLanguage,
) -> edgeql.Source:
    text = eql.decode('utf-8')
    if lang is LANG_EDGEQL:
        if debug.flags.edgeql_disable_normalization:
            return edgeql.Source.from_string(text)
        else:
            return edgeql.NormalizedSource.from_string(text)
    elif lang is LANG_SQL:
        if debug.flags.edgeql_disable_normalization:
            return pgparser.Source.from_string(text)
        else:
            return pgparser.NormalizedSource.from_string(text)
    else:
        raise errors.UnsupportedFeatureError(
            f"unsupported input language: {lang}")
```

The compilation process can be debugged by tracing:
- Source normalization
- AST generation
- Intermediate representation (IR)
- SQL generation

Sources: [edb/server/protocol/binary.pyx:465-483]()

### Query Cache Debugging

EdgeDB uses a query cache to improve performance. The cache can be disabled for debugging purposes with the `disable_qcache` flag:

```python
def __init__(self, server, tenant, **kwargs):
    # ...
    self.query_cache_enabled = not (debug.flags.disable_qcache or
                                   debug.flags.edgeql_compile)
    # ...
```

This forces recompilation of queries, which can be useful for isolating issues related to cached compilation.

Sources: [edb/server/protocol/binary.pyx:145-146]()

## Transaction Debugging

EdgeDB provides utilities for debugging transaction behavior, which is critical for understanding data consistency issues.

```mermaid
stateDiagram-v2
    [*] --> NoTx: Initial State
    NoTx --> InTx: START TRANSACTION
    InTx --> InTx: Query Execution
    InTx --> InTxError: Error Occurs
    InTxError --> NoTx: ROLLBACK
    InTx --> InTxSavepoint: SAVEPOINT
    InTxSavepoint --> InTx: Continue
    InTxSavepoint --> InTxSavepoint: Nested SAVEPOINT
    InTxSavepoint --> InTx: RELEASE SAVEPOINT
    InTxSavepoint --> InTxSavepoint: ROLLBACK TO SAVEPOINT
    InTx --> NoTx: COMMIT
    InTxError --> InTxError: Commands ignored until rollback
```

### Transaction State Tracking

The transaction state is tracked and can be observed for debugging:

```python
def debug_print(self, *args):
    if self._dbview is None:
        # This may happen before dbview is initialized
        print(
            '::EDGEPROTO::',
            f'id:{self._id}',
            f'in_tx:{0}',
            f'tx_error:{0}',
            *args,
            file=sys.stderr,
        )
    else:
        print(
            '::EDGEPROTO::',
            f'id:{self._id}',
            f'in_tx:{int(self._dbview.in_tx())}',
            f'tx_error:{int(self._dbview.in_tx_error())}',
            *args,
            file=sys.stderr,
        )
```

This shows:
- Current transaction state
- Error conditions in transactions
- Transaction isolation level
- Savepoint management

Sources: [edb/server/protocol/binary.pyx:168-188](), [edb/server/dbview/dbview.pyx:583-633]()

### Transaction Error Recovery

EdgeDB has mechanisms to handle and debug transaction errors:

```python
async def test_server_proto_exec_error_recover_01(self):
    for _ in range(2):
        with self.assertRaises(edgedb.DivisionByZeroError):
            await self.con.query('select 1 / 0;')

        with self.assertRaises(edgedb.DivisionByZeroError):
            await self.con.query('select 1 / 0;')
        self.assertEqual(self.con._get_last_status(), None)

        for _ in range(10):
            self.assertEqual(
                await self.con.query('select 1;'),
                edgedb.Set((1,)))
            self.assertEqual(self.con._get_last_status(), 'SELECT')
```

This test demonstrates how transaction errors are handled and how the system recovers from them.

Sources: [tests/test_server_proto.py:148-162]()

## Connection and Backend Debugging

EdgeDB provides tools for debugging connections to the underlying PostgreSQL backend, which is essential for understanding how EdgeDB translates EdgeQL to SQL and interacts with PostgreSQL.

```mermaid
flowchart TD
    Client["Client"] --> EdgeConn["EdgeConnection"]
    EdgeConn --> DBView["DatabaseConnectionView"]
    DBView --> PGConn["PGConnection"]
    PGConn --> PG["PostgreSQL"]
    
    subgraph "Debug Points"
        EdgeConnDebug["EdgeConnection.debug_print()"]
        PGConnDebug["PGConnection.debug_print()"]
        TxDebug["Transaction State Debug"]
        StateDebug["State Serialization Debug"]
    end
    
    EdgeConn -.-> EdgeConnDebug
    PGConn -.-> PGConnDebug
    DBView -.-> TxDebug
    DBView -.-> StateDebug
```

### Connection State Debugging

Connection state can be inspected using debug prints:

```python
def debug_print(self, *args):
    print(
        '::PGCONN::',
        hex(id(self)),
        f'pgpid: {self.backend_pid}',
        *args,
        file=sys.stderr,
    )
```

This shows:
- PostgreSQL backend connection ID
- Connection state
- Query execution status

Sources: [edb/server/pgcon/pgcon.pyx:227-234]()

### Session State Debugging

EdgeDB tracks session state across transactions, which can be observed for debugging:

```
# Session State Management
# ------------------------
# Due to the fact that backend sessions are not pinned to frontend
# sessions (EdgeQL, SQL, etc.) out of transactions, we need to sync
# the backend state with the frontend state before executing queries.
#
# For performance reasons, we try to avoid syncing the state by
# remembering the last state we've synced (last_state), and prefer
# backend connection with the same state as the frontend.
```

This includes:
- Module aliases
- Configuration settings
- Global variables
- Transaction isolation settings

Sources: [edb/server/pgcon/pgcon.pyx:168-212]()

## Testing and Debug Support

EdgeDB includes comprehensive test suites that demonstrate proper behavior and can be used as examples for debugging techniques.

```python
async def test_server_proto_parse_error_recover_01(self):
    for _ in range(2):
        with self.assertRaises(edgedb.EdgeQLSyntaxError):
            await self.con.query('select syntax error')

        with self.assertRaises(edgedb.EdgeQLSyntaxError):
            await self.con.query('select syntax error')

        with self.assertRaisesRegex(edgedb.EdgeQLSyntaxError,
                                    r"Missing '\)'"):
            await self.con.query('select (')

        with self.assertRaisesRegex(edgedb.EdgeQLSyntaxError,
                                    r"Missing '\)'"):
            await self.con.query_json('select (')

        for _ in range(10):
            self.assertEqual(
                await self.con.query('select 1;'),
                edgedb.Set((1,)))

        self.assertTrue(await self.is_testmode_on())
```

This test demonstrates how syntax errors are handled and how the system recovers from them.

Sources: [tests/test_server_proto.py:114-136]()

## Summary of Debug Utilities

EdgeDB provides a comprehensive set of debugging utilities that help developers understand and diagnose issues at various levels of the stack:

1. **Debug Flags System**: Controls diagnostic output and behavior
2. **Protocol Tracing**: Traces client-server communication
3. **Query Compilation Debugging**: Examines the compilation process
4. **Transaction Debugging**: Tracks transaction state and errors
5. **Connection Debugging**: Monitors connections to PostgreSQL 
6. **Development Mode**: Special features for development environments

These tools collectively provide a powerful set of capabilities for diagnosing and resolving issues within EdgeDB.

Sources: [edb/server/protocol/binary.pyx](), [edb/server/pgcon/pgcon.pyx](), [edb/server/dbview/dbview.pyx](), [edb/server/compiler/compiler.py]()