<!-- source: DeepWiki mcp.deepwiki.com · repo allthingsida/idasql · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/lib/include/idasql/database.hpp](src/lib/include/idasql/database.hpp)

</details>



## Purpose and Scope

This document provides a comprehensive overview of IDASQL's internal architecture, design principles, and system organization. It covers the layered architecture, component interactions, data flow patterns, and integration mechanisms that enable SQL-based access to IDA Pro databases.

IDASQL is designed around a **three-tier API** that reflects IDA Pro's singleton nature while providing flexibility for different integration contexts.

For detailed information about specific subsystems, see:
- **[Core Library](#3.1)**: Explains the header-only structure, the `QueryEngine` and `Session` classes, and the CoreRegistry domain organization.
- **[Virtual Tables System](#3.2)**: Details how SQLite virtual tables expose IDA data using the `libxsql` integration and constraint pushdown patterns.
- **[External Dependencies](#3.3)**: Documents `libxsql`, `libagents`, `fastmcpp`, and `cpp-httplib` roles.

## Architectural Layers

IDASQL exposes IDA Pro's binary analysis capabilities through a SQL interface, with optional AI-powered natural language translation.

### Layer Structure

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Tool<br/>(src/cli/main.cpp)"]
        Plugin["IDA Plugin<br/>(src/plugin/plugin.cpp)"]
        Agent["AI Agent / MCP<br/>(src/remote/mcp_server.cpp)"]
    end
    
    subgraph "Session Management Layer"
        Session["idasql::Session<br/>(src/lib/include/idasql/database.hpp)"]
        QE["idasql::QueryEngine<br/>(Tier 1 API)"]
    end
    
    subgraph "SQL Engine Layer"
        SQLite["SQLite Engine"]
        VTableRegistry["xsql::Database<br/>(external/libxsql)"]
    end
    
    subgraph "Data Access Layer"
        VTables["Virtual Table Defs<br/>(src/lib/include/idasql/*.hpp)"]
        Patterns["CachedTableDef / GeneratorTableDef"]
    end
    
    subgraph "IDA SDK Layer"
        IDASDK["IDA SDK APIs<br/>(get_func, get_strlist_item, etc.)"]
    end
    
    CLI --> Session
    Plugin --> QE
    Agent --> QE
    
    Session --> QE
    QE --> VTableRegistry
    
    VTableRegistry --> SQLite
    SQLite --> VTables
    
    VTables --> IDASDK
```

**Sources**: [src/lib/include/idasql/database.hpp:11-29](), [README.md:20-38]()

## Component Organization

The system is organized into distinct tiers to handle IDA's lifecycle and query execution.

### The Three-Tier API
As defined in [src/lib/include/idasql/database.hpp:11-29](), the architecture follows these tiers:

| Tier | Component | Purpose | Context |
| :--- | :--- | :--- | :--- |
| **Tier 1** | `QueryEngine` | SQLite + Virtual Tables interface. | IDA already initialized (Plugins, MCP). |
| **Tier 2** | `Session` | IDA Lifecycle (Open/Close). | Standalone tools (CLI). |
| **Tier 3** | Free Functions | `query()`, `exec()`, `execute()`. | Quick one-liners using a global engine. |

**Sources**: [src/lib/include/idasql/database.hpp:13-26]()

## Query Execution Pipeline

The system processes queries through a pipeline that translates SQL operations into live IDA SDK API calls. There is no separate indexing step; queries run against the live IDB [README.md:20-22]().

### SQL Execution Path

```mermaid
sequenceDiagram
    participant App as "Application<br/>(CLI/Plugin)"
    participant QE as "idasql::QueryEngine"
    participant XSQL as "xsql::Database"
    participant VTab as "Virtual Table<br/>(e.g. funcs_table.hpp)"
    participant SDK as "IDA SDK"
    
    App->>QE: query("SELECT * FROM funcs")
    QE->>XSQL: execute(sql)
    XSQL->>VTab: xBestIndex() / xFilter()
    
    loop For each row
        VTab->>SDK: get_func_qty()
        SDK-->>VTab: count
        VTab->>SDK: getn_func(idx)
        SDK-->>VTab: func_t*
        VTab-->>XSQL: row data
    end
    
    XSQL-->>QE: QueryResult
    QE-->>App: results
```

**Sources**: [src/lib/include/idasql/database.hpp:150-167](), [README.md:20-22]()

## Integration Architecture

IDASQL provides multiple integration points, from local CLI to remote AI agents.

### Communication Protocols

| Integration Mode | Component | Protocol | Role |
| :--- | :--- | :--- | :--- |
| **Local CLI** | `idasql.exe` | Direct Linking | Headless analysis and scripting. |
| **IDA Plugin** | `idasql.dll` | IDA UI | Interactive SQL within the IDA GUI. |
| **Remote HTTP** | `cpp-httplib` | REST/JSON | External tool integration. |
| **AI/MCP** | `fastmcpp` | JSON-RPC | Connecting LLMs to IDA via Model Context Protocol. |

**Sources**: [README.md:24-28](), [README.md:100-122]()

## Design Principles

1.  **Live Access**: No indexing or exporting. Queries run against the live IDA database [README.md:13-14]().
2.  **Stateless Virtual Tables**: Virtual tables do not store data; they fetch it on demand from the IDA SDK [README.md:20-22]().
3.  **Singleton Awareness**: The architecture respects that only one IDA database can be open per process [src/lib/include/idasql/database.hpp:27-29]().
4.  **Agent-Agnostic**: SQL serves as the "universal language" for AI agents (Claude, GPT, etc.) to interact with binary data [README.md:11-12]().

**Sources**: [README.md:5-18](), [src/lib/include/idasql/database.hpp:8-29]()

---

