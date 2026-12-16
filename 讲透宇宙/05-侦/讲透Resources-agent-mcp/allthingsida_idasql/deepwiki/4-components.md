<!-- source: DeepWiki mcp.deepwiki.com · repo allthingsida/idasql · page 4 Components · fetched 2026-11-16 -->

# Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/common/idasql_commands.hpp](src/common/idasql_commands.hpp)
- [src/plugin/CMakeLists.txt](src/plugin/CMakeLists.txt)

</details>



This document provides an overview of the three main user-facing components in IDASQL: the standalone CLI tool, the IDA plugin, and the Remote Server (HTTP and MCP). Each component provides SQL access to IDA databases but targets different use cases and deployment scenarios. All three components share core infrastructure through `src/common/` and the header-only library in `src/lib/`.

For detailed documentation on each component, see [CLI Tool](#4.1), [IDA Plugin](#4.2), and [Remote Server](#4.3).

## Component Architecture

IDASQL provides three distinct execution modes, each implemented with specific capabilities and shared logic for handling dot-commands and server lifecycles [src/common/idasql_commands.hpp:22-54]().

```mermaid
graph TB
    subgraph "User-Facing Binaries"
        CLI["idasql CLI<br/>src/cli/<br/>Standalone executable"]
        PLUGIN["idasql_plugin<br/>src/plugin/<br/>IDA Pro plugin DLL/SO/DYLIB"]
    end
    
    subgraph "Shared Infrastructure src/common/"
        CMDS["idasql_commands.hpp<br/>Dot-command parser"]
        HTTP_SRV["http_server.hpp<br/>REST API implementation"]
        MCP_SRV["mcp_server.hpp<br/>Model Context Protocol"]
    end
    
    subgraph "Core Library src/lib/include/idasql/"
        IDASQL_LIB["idasql.hpp<br/>Header-only library<br/>Virtual table definitions"]
    end
    
    subgraph "External Dependencies"
        LIBXSQL["libxsql<br/>external/libxsql/<br/>SQLite virtual tables"]
        IDALIB["idalib<br/>Headless IDA Pro engine"]
    end
    
    subgraph "Runtime Context"
        STANDALONE["Standalone Process<br/>Opens .i64 via idalib"]
        IDA_PROC["IDA Pro Process<br/>Active database UI"]
    end
    
    CLI --> CMDS
    CLI --> HTTP_SRV
    CLI --> IDALIB
    
    PLUGIN --> CMDS
    PLUGIN --> HTTP_SRV
    PLUGIN --> MCP_SRV
    
    CMDS --> IDASQL_LIB
    IDASQL_LIB --> LIBXSQL
    
    CLI --> STANDALONE
    PLUGIN --> IDA_PROC
```

**Sources:** [src/common/idasql_commands.hpp:9-12](), [src/plugin/CMakeLists.txt:5-8](), [README.md:20-28]()

## The Three Components

### 1. CLI Tool (`idasql`)

The CLI tool is a standalone executable that operates on `.i64` and `.idb` files. It uses `idalib` to provide a headless IDA environment, meaning it does not require the IDA Pro GUI to be running. It supports:

- **Single query mode**: Execute one SQL statement and exit [README.md:41-43]().
- **Interactive REPL**: A full shell with tab completion and dot-commands [src/common/idasql_commands.hpp:117-148]().
- **Server Mode**: Can act as a standalone HTTP or MCP server for a specific database file.

For details, see [CLI Tool](#4.1).

**Sources:** [README.md:26](), [src/common/idasql_commands.hpp:9-12]()

### 2. IDA Plugin (`idasql_plugin`)

The plugin integrates directly into IDA Pro's user interface. It allows users to switch the IDA command line (CLI) to `idasql` mode, executing queries directly against the live database currently open in the editor [README.md:27](). It is implemented as a `plugmod_t` and manages its own lifecycle within the IDA process [src/plugin/CMakeLists.txt:5-8]().

For details, see [IDA Plugin](#4.2).

**Sources:** [README.md:102-108](), [src/plugin/CMakeLists.txt:33-39]()

### 3. Remote Server

IDASQL can expose the IDA database to external tools (like AI agents or web dashboards) through two protocols:

- **HTTP REST Server**: Provides a JSON API for executing queries [src/plugin/CMakeLists.txt:79-85]().
- **MCP Server**: Implements the Model Context Protocol, allowing AI agents like Claude Code to use IDASQL as a "tool" or "skill" [src/plugin/CMakeLists.txt:60-76]().

Servers can be started from within the IDA Plugin using commands like `.http start` or `.mcp start` [src/common/idasql_commands.hpp:124-138]().

For details, see [Remote Server](#4.3).

**Sources:** [README.md:107-113](), [src/common/idasql_commands.hpp:166-188]()

## Shared Command Infrastructure

Both the CLI and the Plugin use a shared dot-command parser defined in `idasql_commands.hpp`. This ensures that administrative tasks are consistent across all interfaces.

| Command | Description | Component Availability |
| :--- | :--- | :--- |
| `.tables` | List all available virtual tables | CLI, Plugin |
| `.schema` | Show the `CREATE TABLE` statement for a table | CLI, Plugin |
| `.http start` | Start the HTTP REST server | CLI, Plugin |
| `.mcp start` | Start the Model Context Protocol server | CLI, Plugin |
| `.pin` | Configure autostart settings for servers | CLI, Plugin |

**Sources:** [src/common/idasql_commands.hpp:103-144]()

## Component Feature Matrix

| Feature | CLI Standalone | IDA Plugin |
| :--- | :---: | :---: |
| **Process Context** | Independent (`idalib`) | Inside `ida64.exe` |
| **GUI Access** | No | Yes |
| **Write Access** | Yes | Yes |
| **HTTP Server** | Yes | Yes |
| **MCP Server** | Yes | Yes |
| **Multiple DBs** | One per process | One (active) |
| **Dot Commands** | Yes | Yes |

**Sources:** [README.md:24-28](), [src/common/idasql_commands.hpp:45-54]()

## Deployment Models

IDASQL is designed to bridge the gap between "Natural Language Space" (AI agents) and "Code Entity Space" (IDA Pro database).

```mermaid
sequenceDiagram
    participant Agent as AI Agent (Claude/Copilot)
    participant Srv as Remote Server (HTTP/MCP)
    participant Core as IDASQL Core (libxsql)
    participant IDA as IDA Database (Netnodes/B-Tree)
    
    Note over Agent, IDA: Natural Language to Code Entity Bridge
    
    Agent->>Srv: POST /query "SELECT * FROM funcs WHERE name LIKE 'main%'"
    Srv->>Core: xsql_step()
    Core->>IDA: get_func(ea) / get_func_name()
    IDA-->>Core: Raw Binary Data/Structs
    Core-->>Srv: SQLite Result Set (Rows/Cols)
    Srv-->>Agent: JSON Response
    Note over Agent: Agent reasons about "main" function
```

**Sources:** [README.md:30-38](), [src/common/idasql_commands.hpp:177-185]()

---

