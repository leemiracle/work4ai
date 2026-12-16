<!-- source: DeepWiki mcp.deepwiki.com · repo geldata/gel · page 1 Overview · fetched 2026-11-19 -->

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

