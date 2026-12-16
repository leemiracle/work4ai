<!-- source: DeepWiki mcp.deepwiki.com · repo allthingsida/idasql · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)

</details>



This page guides you through the initial setup and deployment of IDASQL. It covers the three deployment modes (CLI, plugin, remote server), prerequisites, and basic verification steps. For detailed build instructions, see [Building from Source](#2.2). For your first queries and interactive sessions, see [Quick Start Guide](#2.3).

For AI agent configuration and usage, see [AI Agent](#5).

## Deployment Modes

IDASQL provides three ways to interact with IDA databases. Choose based on your workflow:

High-Level Component Interaction:
```mermaid
graph TB
    subgraph "User Choice"
        WORKFLOW["Which mode<br/>do I need?"]
    end
    
    subgraph "CLI Mode"
        CLI_BIN["idasql executable"]
        I64_FILES["Local .i64/.idb files"]
        CLI_USE["Standalone tool<br/>Scripts & automation<br/>No IDA GUI needed"]
    end
    
    subgraph "Plugin Mode"
        PLUGIN_DLL["idasql_plugin.dll/.so/.dylib"]
        IDA_PROCESS["IDA Pro process"]
        IDA_GUI["IDA GUI command line"]
        PLUGIN_USE["In-process queries<br/>Real-time analysis<br/>Full IDA API access"]
    end
    
    subgraph "Remote Mode"
        REMOTE_HTTP["HTTP/MCP Server"]
        REMOTE_CLI["idasql --http / --mcp"]
        CODING_AGENTS["Coding agents<br/>(Claude Code, Copilot)<br/>External scripts"]
    end
    
    WORKFLOW -->|"Batch processing<br/>No IDA GUI"| CLI_BIN
    WORKFLOW -->|"Interactive RE<br/>Inside IDA"| PLUGIN_DLL
    WORKFLOW -->|"AI Agent integration<br/>Remote access"| REMOTE_HTTP
    
    CLI_BIN --> I64_FILES
    CLI_BIN --> CLI_USE
    
    PLUGIN_DLL --> IDA_PROCESS
    IDA_PROCESS --> IDA_GUI
    PLUGIN_DLL --> PLUGIN_USE
    
    PLUGIN_DLL --> REMOTE_HTTP
    REMOTE_HTTP --> REMOTE_CLI
    REMOTE_HTTP --> CODING_AGENTS
```

**Sources:** [README.md:24-29](), [README.md:126-133]()

| Mode | Binary | Use Case | IDA Required | Network |
|------|--------|----------|--------------|---------|
| **CLI** | `idasql` / `idasql.exe` | Standalone queries, scripts, batch processing | No (uses `idalib` for `.i64`) | No |
| **IDA Plugin** | `idasql` (plugin target) | Interactive analysis inside IDA GUI | Yes (runs in IDA process) | No |
| **Remote Server** | Plugin/CLI HTTP/MCP | External tool integration, coding agents | Yes (headless or GUI) | Yes (localhost:8174) |

**Sources:** [README.md:24-29](), [README.md:107-113](), [CMakeLists.txt:39-43]()

## Installation Overview

IDASQL is built using CMake and requires the IDA SDK. It leverages `FetchContent` to manage its primary dependencies automatically.

Build Workflow:
```mermaid
graph LR
    subgraph "Prerequisites"
        CMAKE["CMake 3.20+"]
        COMPILER["C++20 Compiler<br/>MSVC/GCC/Clang"]
        IDASDK_ENV["IDASDK env var<br/>→ IDA SDK 9.0+"]
    end
    
    subgraph "Source Preparation"
        CLONE["git clone<br/>allthingsida/idasql"]
        IDA_CMAKE["FetchContent<br/>ida-cmake"]
    end
    
    subgraph "Build Targets"
        BUILD_CLI["add_subdirectory(src/cli)"]
        BUILD_PLUGIN["add_subdirectory(src/plugin)"]
        BUILD_EXAMPLES["add_subdirectory(examples)"]
    end
    
    subgraph "Output"
        CLI_OUT["bin/idasql"]
        PLUGIN_OUT["bin/idasql (plugin)"]
        LIB_OUT["lib/idasql (core)"]
    end
    
    CMAKE --> CLONE
    COMPILER --> CLONE
    IDASDK_ENV --> CLONE
    
    CLONE --> IDA_CMAKE
    IDA_CMAKE --> BUILD_CLI
    IDA_CMAKE --> BUILD_PLUGIN
    IDA_CMAKE --> BUILD_EXAMPLES
    
    BUILD_CLI --> CLI_OUT
    BUILD_PLUGIN --> PLUGIN_OUT
    BUILD_EXAMPLES --> LIB_OUT
```

**Sources:** [CMakeLists.txt:1-5](), [CMakeLists.txt:26-35](), [CMakeLists.txt:144-150]()

### Required Environment Setup

Before building, the environment must be configured so CMake can locate the IDA SDK via the `ida-cmake` bootstrap mechanism.

**Windows (PowerShell):**
```powershell
$env:IDASDK = "C:\path\to\idasdk90"
```

**Linux/macOS (Bash):**
```bash
export IDASDK=/path/to/idasdk90
```

The `find_package(idasdk REQUIRED)` call in the root `CMakeLists.txt` depends on this variable to resolve IDA's internal headers and libraries like `idalib`.

**Sources:** [CMakeLists.txt:33-35](), [CMakeLists.txt:39-43]()

### Dependency Resolution

IDASQL manages its own dependencies using `FetchContent`. You do not need to manually clone submodules for the core functionality.

1. **ida-cmake**: Bootstraps the IDA SDK integration [CMakeLists.txt:26-34]().
2. **libxsql**: The SQL virtual table framework [CMakeLists.txt:58-74]().
3. **fastmcpp**: (Optional) Provides MCP server support for AI agents [CMakeLists.txt:86-104]().
4. **cpp-httplib**: Integrated via `libxsql` for HTTP server capabilities [CMakeLists.txt:49-52]().

## Component Build Matrix

The build system produces several artifacts. The `IDASQL_WITH_MCP` option (ON by default) enables Model Context Protocol support.

| Component | Target | Dependencies | Purpose |
|-----------|--------|--------------|---------|
| **Core Library** | `idasql_core` | `idasdk`, `xsql` | Header-only logic and VTable definitions. |
| **CLI** | `idasql` | `idasdk::idalib`, `xsql` | Standalone execution and headless server. |
| **Plugin** | `idasql` | `idasdk::plugin`, `xsql` | Integration within the IDA Pro GUI. |
| **Examples** | Various | `idasql_core` | API usage demonstrations and integration tests. |

**Sources:** [CMakeLists.txt:39-43](), [CMakeLists.txt:84-86](), [CMakeLists.txt:147-150]()

## Quick Verification

After building or downloading a release, verify the installation:

### CLI Verification

Test the standalone tool by querying a local database:

```bash
idasql -s binary.i64 -q "SELECT name FROM funcs LIMIT 5"
```

**Sources:** [README.md:41-55]()

### Plugin Verification

1. Place the plugin binary in your IDA `plugins` directory.
2. Open IDA Pro.
3. In the command line at the bottom, switch the language to `idasql`.
4. Run: `.info` or `SELECT * FROM segments;`.

**Sources:** [README.md:27](), [README.md:104-108]()

### AI Agent Verification

If using Claude Code or a similar agent:
1. Start the HTTP server in IDA: `.http start`.
2. In your agent, run: `/idasql:connect http://127.0.0.1:8174`.

**Sources:** [README.md:107-122]()

## Core Architecture Components

The following diagram maps high-level concepts to the specific code entities that implement them.

Code Entity Mapping:
```mermaid
graph TB
    subgraph "Entry Points"
        CLI_MAIN["src/cli/main.cpp<br/>(CLI / Headless)"]
        PLUGIN_MOD["src/plugin/idasql_plugin.cpp<br/>(plugmod_t)"]
    end
    
    subgraph "Core Logic"
        SESSION["idasql::Session<br/>(src/lib/include/idasql/idasql_session.hpp)"]
        ENGINE["idasql::QueryEngine<br/>(src/lib/include/idasql/idasql_queryengine.hpp)"]
    end
    
    subgraph "Data Layer"
        VTABLES["VTableDef / CachedTableDef<br/>(src/lib/include/idasql/idasql_vtables.hpp)"]
        REGISTRY["CoreRegistry<br/>(src/lib/include/idasql/idasql_core_registry.hpp)"]
    end
    
    CLI_MAIN --> SESSION
    PLUGIN_MOD --> SESSION
    SESSION --> ENGINE
    ENGINE --> VTABLES
    VTABLES --> REGISTRY
```

**Sources:** [CMakeLists.txt:77-78](), [README.md:24-29]()

### Key Code Entities

| Entity | Location | Purpose |
|--------|----------|---------|
| `idasql::Session` | `src/lib/include/idasql/idasql_session.hpp` | High-level API for managing a database connection and executing queries. |
| `idasql::QueryEngine` | `src/lib/include/idasql/idasql_queryengine.hpp` | Internal engine that interfaces with SQLite and registers virtual tables. |
| `idasdk::idalib` | IDA SDK | Library used by the CLI to operate on `.i64` files without a GUI. |
| `xsql::xsql` | `libxsql` | The base framework for all SQL virtual tables in IDASQL. |

**Sources:** [CMakeLists.txt:39-43](), [CMakeLists.txt:58-74](), [CMakeLists.txt:77-78]()

## Next Steps

Now that you understand the deployment modes and have the prerequisites, proceed to:

- **[Prerequisites & Installation](#2.1)** - Detailed dependency installation for your platform.
- **[Building from Source](#2.2)** - Complete build instructions for all components.
- **[Quick Start Guide](#2.3)** - Run your first queries and explore the interactive mode.

For AI agent setup, see [Overview & Configuration](#5.1).

---

