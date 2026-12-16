<!-- source: DeepWiki mcp.deepwiki.com · repo allthingsida/idasql · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/logo.jpg](docs/logo.jpg)
- [prompts/idasql_agent.md](prompts/idasql_agent.md)

</details>



## Purpose and Scope

This page provides a high-level introduction to IDASQL, explaining its purpose, architecture, and core components. It describes what IDASQL is, how its components interact, and the three deployment modes available to users.

IDASQL is designed to give AI agents the ability to understand compiled binaries by providing a universal SQL interface to IDA Pro's analysis data. It eliminates the need for complex IDAPython scripting by exposing IDA's internal structures as live virtual tables.

**Sources:** [README.md:5-18](), [prompts/idasql_agent.md:1-21]()

## What is IDASQL

IDASQL is a SQL interface to IDA Pro databases that exposes binary analysis data as SQLite virtual tables. It allows users and AI agents to query function metadata, cross-references, strings, types, instructions, and decompilation using standard SQL syntax.

The system maps IDA's internal database format to *live* virtual tables. There is no separate exporting or indexing step; queries execute directly against IDA's database and changes (such as renaming functions or updating types) are reflected live.

The system provides three primary deployment modes:

| Mode | Description | Best For |
|------|-------------|----------|
| **Standalone CLI** | Command-line tool using `idalib` to open `.i64` files headlessly. | Batch processing, automation, CI/CD pipelines. |
| **IDA Plugin** | Native plugin that integrates into IDA Pro's GUI. | Interactive analysis, live collaboration with agents. |
| **Skill Workflow** | AI-driven analysis via coding agents (e.g., Claude Code). | Autonomous reasoning and binary understanding. |

**Sources:** [README.md:20-29](), [README.md:312-322](), [prompts/idasql_agent.md:137-172]()

## System Architecture

The following diagram shows the main components and their relationships, bridging the user intent to the underlying code entities:

```mermaid
graph TB
    subgraph UserInterface["User Interfaces (Code Entity Space)"]
        CLI["idasql CLI<br/>src/cli/main.cpp<br/>Standalone Binary"]
        Plugin["idasql_plugin<br/>src/plugin/plugin.cpp<br/>IDA Plugin DLL"]
        RemoteClient["idasql --remote<br/>libxsql::socket_client"]
    end
    
    subgraph CoreLib["Core Library (IDASQL Space)"]
        Session["idasql::Session<br/>src/lib/include/idasql/session.hpp<br/>Database Management"]
        VTables["Virtual Table Definitions<br/>src/lib/include/idasql/tables/"]
        CoreRegistry["CoreRegistry Domain<br/>Code, Symbols, Memory, Xrefs"]
    end
    
    subgraph AILayer["AI Agent System (Natural Language Space)"]
        AgentHandler["SessionHandler<br/>src/common/session_handler.hpp<br/>Agent Glue Layer"]
        Prompts["idasql_agent.md<br/>Embedded System Prompt"]
    end
    
    subgraph ExtDeps["External Dependencies"]
        libxsql["libxsql<br/>external/libxsql/<br/>VTable Engine & Socket"]
        libagents["libagents<br/>external/libagents/<br/>LLM Provider Abstraction"]
        IDASDK["IDA SDK 9.0+<br/>API Layer"]
    end
    
    subgraph Data["Data Sources"]
        IDB["IDA Database<br/>.i64 / .idb Files"]
        LLMs["LLM Providers<br/>Claude, Copilot, OpenAI"]
    end
    
    CLI --> Session
    CLI --> AgentHandler
    Plugin --> Session
    Plugin --> AgentHandler
    RemoteClient --> Plugin
    
    Session --> VTables
    VTables --> libxsql
    AgentHandler --> libagents
    AgentHandler --> Prompts
    
    libxsql --> IDASDK
    IDASDK --> IDB
    libagents --> LLMs
```

**Architecture Overview:**

The system follows a layered architecture with clear separation of concerns:

1.  **User Interface Layer**: Three entry points (CLI, Plugin, Remote) all utilizing the `idasql::Session` core.
2.  **Core Library Layer**: A header-only library providing the `idasql::Session` class and the 30+ virtual table definitions that interface with IDA.
3.  **AI Agent Layer**: An optional component (`SessionHandler`) that wraps the core with natural language capabilities, utilizing `libagents` for LLM communication.
4.  **External Dependencies**: `libxsql` provides the SQLite virtual table infrastructure, while `libagents` provides the abstraction for different AI providers.
5.  **Data Layer**: Live IDA databases and external LLM services.

**Sources:** [README.md:20-38](), [prompts/idasql_agent.md:137-150]()

## Core Components

### idasql::Session
The `idasql::Session` class is the primary interface for interacting with IDA databases. It manages SQLite database connections, registers the virtual tables, and executes queries.

**Location:** [src/lib/include/idasql/session.hpp]()

### Virtual Tables
IDASQL exposes 30+ virtual tables. Each table maps SQL operations to specific IDA SDK function calls.

| Table | Purpose | Code Reference |
|-------|---------|----------------|
| `funcs` | Function metadata (name, address, size) | [src/lib/include/idasql/tables/]() |
| `xrefs` | Cross-references (code and data) | [src/lib/include/idasql/tables/]() |
| `strings` | String literals found in the binary | [src/lib/include/idasql/tables/]() |
| `instructions` | Disassembly at instruction level | [src/lib/include/idasql/tables/]() |
| `pseudocode` | Hex-Rays decompiler output | [src/lib/include/idasql/tables/]() |
| `ctree` | Decompiler AST analysis | [src/lib/include/idasql/tables/]() |
| `welcome` | Database metadata (processor, MD5, paths) | [prompts/idasql_agent.md:128-133]() |

### SessionHandler
The `SessionHandler` class in [src/common/session_handler.hpp]() bridges the core library with the AI agent system. It handles natural language translation via the system prompt defined in [prompts/idasql_agent.md]().

**Sources:** [README.md:151-178](), [prompts/idasql_agent.md:43-98]()

## Component Interaction Flow

This diagram shows how user queries flow through the system, mapping natural language concepts to actual code entities:

```mermaid
sequenceDiagram
    participant User
    participant App as "CLI/Plugin<br/>src/cli/main.cpp<br/>src/plugin/plugin.cpp"
    participant Handler as "SessionHandler<br/>src/common/session_handler.hpp"
    participant Session as "idasql::Session<br/>src/lib/include/idasql/session.hpp"
    participant LLM as "libagents::provider<br/>external/libagents/"
    participant IDA as "IDA SDK<br/>decode_insn()<br/>get_func()"
    
    alt Natural Language Path
        User->>App: "Find all calls to 'memcpy'"
        App->>Handler: process_natural_language()
        Handler->>LLM: translate_to_sql(prompt)
        LLM-->>Handler: "SELECT * FROM xrefs WHERE to_ea = 'memcpy'"
        Handler->>Session: execute()
    else Direct SQL Path
        User->>App: "SELECT * FROM funcs LIMIT 5"
        App->>Session: execute()
    end
    
    Session->>IDA: Query Virtual Tables
    IDA-->>Session: Result Set
    
    alt Natural Language Path
        Session-->>Handler: Result Set
        Handler->>LLM: explain_results()
        LLM-->>Handler: "I found 3 calls to memcpy..."
        Handler-->>User: Final Explanation
    else Direct SQL Path
        Session-->>User: Formatted Table
    end
```

**Query Execution Path:**
1.  **Entry**: Input enters via `src/cli/main.cpp` or `src/plugin/plugin.cpp`.
2.  **Translation**: If using natural language, `SessionHandler` uses the `idasql_agent.md` prompt to guide an LLM via `libagents`.
3.  **Execution**: `idasql::Session` executes the SQL against a SQLite engine configured with IDASQL's virtual tables.
4.  **Retrieval**: Virtual tables call IDA SDK functions (e.g., `get_func_qty`, `decode_insn`) to fetch live data.
5.  **Return**: Data is returned as a standard result set or summarized by the AI agent.

**Sources:** [README.md:30-38](), [prompts/idasql_agent.md:24-41]()

## Deployment Modes

### Standalone CLI
The CLI tool operates headlessly using `idalib`. It is ideal for batch processing and scripting.

*   **Binary**: `idasql`
*   **Key Flags**: `-s` (source database), `-q` (query), `-i` (interactive REPL), `--http` (start server).
*   **Source**: [src/cli/main.cpp]()

### IDA Plugin
The plugin loads into the IDA Pro GUI, allowing users to issue SQL queries directly from the IDA command line.

*   **Binary**: `idasql_plugin64.dll/so/dylib`
*   **Features**: `execute_sync` threading model, GUI context awareness via `get_ui_context_json()`.
*   **Source**: [src/plugin/plugin.cpp]()

### Remote Server (HTTP/MCP)
IDASQL can act as a server, exposing IDA's database to external tools or AI agents via HTTP or the Model Context Protocol (MCP).

*   **HTTP Server**: Started via `.http start` in the plugin or `--http` in the CLI.
*   **MCP Server**: Started via `--mcp`, allowing seamless integration with agents like Claude Code.
*   **Source**: [src/common/session_handler.hpp]()

**Sources:** [README.md:24-29](), [README.md:100-123](), [prompts/idasql_agent.md:168-185]()

## Key Technologies

| Technology | Purpose |
|------------|---------|
| **SQLite3** | Core query engine for virtual tables. |
| **libxsql** | Framework for creating SQLite virtual tables and socket servers. |
| **libagents** | Abstraction layer for LLM providers (Claude, OpenAI, etc.). |
| **IDA SDK** | The underlying binary analysis engine. |
| **cpp-httplib** | Powers the HTTP/REST server interface. |
| **fastmcpp** | Implements the Model Context Protocol (MCP). |

**Sources:** [README.md:477-481](), [prompts/idasql_agent.md:143-148]()

---

