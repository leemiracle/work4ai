# Page: Overview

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

# Page: Getting Started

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

# Page: Prerequisites & Installation

# Prerequisites & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [src/lib/src/entities_dbg.cpp](src/lib/src/entities_dbg.cpp)

</details>



This page documents the required dependencies, optional components, and initial installation steps for IDASQL. It covers the prerequisites needed before building the system and how the build system obtains external components.

For detailed build instructions and compilation steps, see [Building from Source](#2.2). For your first queries after installation, see [Quick Start Guide](#2.3).

## System Requirements

IDASQL is a cross-platform project that builds on Linux, macOS, and Windows. The following table summarizes the supported environments:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Operating System** | Linux, macOS, Windows | Tested on Ubuntu, macOS, and Windows 10+ |
| **CMake** | 3.20 or higher | Required for the build system [CMakeLists.txt:1]() |
| **C++ Compiler** | C++20 capable | GCC 10+, Clang 12+, MSVC 2019+ [CMakeLists.txt:4-5]() |
| **IDA SDK** | 9.0 or higher | Required for CLI and plugin components [CMakeLists.txt:22-23]() |
| **Git** | Any recent version | For cloning the repository and fetching dependencies |

**Sources:** [CMakeLists.txt:1-5](), [CMakeLists.txt:22-23]()

## Dependency Architecture

The following diagram shows the dependency hierarchy for IDASQL. Unlike previous versions, IDASQL now utilizes `FetchContent` for several key dependencies to simplify the setup process.

### Dependency Flow Diagram

```mermaid
graph TB
    subgraph "IDASQL Components"
        LIB["idasql Library<br/>(Header-Only)<br/>src/lib/include/"]
        CLI["idasql CLI<br/>src/cli/"]
        PLUGIN["idasql_plugin<br/>src/plugin/"]
        COMMON["Common Utilities<br/>src/common/"]
    end
    
    subgraph "External Dependencies (Fetched/Required)"
        IDA_CMAKE["ida-cmake<br/>(Fetched via Git)"]
        IDASDK["IDA SDK 9.0+<br/>(Local Installation)"]
        LIBXSQL["libxsql<br/>(Fetched via Git)"]
        FASTMCPP["fastmcpp<br/>(Fetched via Git)"]
    end
    
    subgraph "Build System"
        CMAKE["CMake 3.20+"]
        CPP20["C++20 Compiler"]
    end
    
    CLI --> LIB
    PLUGIN --> LIB
    LIB --> IDASDK
    LIB --> LIBXSQL
    
    PLUGIN --> FASTMCPP
    
    CMAKE --> IDA_CMAKE
    IDA_CMAKE --> IDASDK
    
    COMMON --> LIBXSQL
```

**Sources:** [CMakeLists.txt:25-35](), [CMakeLists.txt:58-74](), [CMakeLists.txt:84-104]()

## Core Dependencies

### IDA SDK 9.0+

The IDA SDK provides the binary analysis APIs that IDASQL exposes through SQL virtual tables. Both the CLI (which links against `idasdk::idalib` [CMakeLists.txt:39]()) and the plugin (which links against `idasdk::plugin` [CMakeLists.txt:39]()) require the SDK.

**Installation:**

1. Obtain the IDA SDK from Hex-Rays.
2. Extract it to a permanent location.
3. The build system uses `find_package(idasdk REQUIRED)` [CMakeLists.txt:35](). Ensure your environment is configured so CMake can find the SDK (typically by setting the `IDASDK` environment variable or providing the path to CMake).

The project bootstraps using `ida-cmake`, which is automatically fetched from GitHub during the configuration phase [CMakeLists.txt:26-34]().

**Sources:** [CMakeLists.txt:25-35](), [CMakeLists.txt:39-43]()

### CMake 3.20+

CMake manages the cross-platform build process. The project specifically requires version 3.20 or higher [CMakeLists.txt:1]().

**Installation:**

| Platform | Installation Method |
|----------|-------------------|
| **Linux** | `sudo apt install cmake` |
| **macOS** | `brew install cmake` |
| **Windows** | Download from [cmake.org](https://cmake.org/download/) or use `winget install Kitware.CMake` |

**Sources:** [CMakeLists.txt:1]()

### C++20 Compiler

The codebase requires C++20 language features, and `CMAKE_CXX_STANDARD_REQUIRED` is set to `ON` [CMakeLists.txt:4-5]().

**Recommended Compilers:**

| Platform | Compiler | Minimum Version |
|----------|----------|----------------|
| **Linux** | GCC | 10.0+ |
| **macOS** | Apple Clang | Xcode 13.0+ |
| **Windows** | MSVC | Visual Studio 2022 (v17) [CMakePresets.json:7]() |

**Sources:** [CMakeLists.txt:4-5](), [CMakePresets.json:7]()

## External Library Integration

IDASQL automates the acquisition of its primary library dependencies using CMake's `FetchContent` module.

### libxsql (Required)

`libxsql` provides the SQLite virtual table infrastructure. The build system attempts to find it in the following order [CMakeLists.txt:58-74]():
1. Checks if a `xsql::xsql` target already exists (parent project).
2. Looks for a sibling directory `../libxsql`.
3. Fetches `v1.0.10` directly from GitHub [CMakeLists.txt:70]().

**Sources:** [CMakeLists.txt:58-74]()

### fastmcpp (Optional - MCP Support)

`fastmcpp` provides Model Context Protocol (MCP) server support, allowing AI agents to interact with IDASQL. This is enabled by default via the `IDASQL_WITH_MCP` option [CMakeLists.txt:84]().

**Integration Details:**
* Fetched from GitHub if the target `fastmcpp_core` is not found [CMakeLists.txt:90-103]().
* Linked as a static library with Position Independent Code (PIC) enabled for plugin compatibility [CMakeLists.txt:110-114]().

**Sources:** [CMakeLists.txt:84-115]()

## Installation Flow

The following diagram illustrates the automated setup and configuration flow when you first run CMake.

### Installation Logic Space

```mermaid
flowchart TD
    START["git clone idasql"] --> CMAKE_INIT["cmake -B build"]
    
    subgraph "FetchContent Phase"
        FETCH_IDACMAKE["Fetch ida-cmake<br/>github.com/allthingsida/ida-cmake"]
        FETCH_XSQL["Fetch libxsql v1.0.10<br/>github.com/0xeb/libxsql"]
        FETCH_MCP["Fetch fastmcpp<br/>github.com/0xeb/fastmcpp"]
    end
    
    subgraph "Local Setup"
        FIND_SDK["find_package(idasdk)"]
        PARSE_VER["Parse idasql_version.hpp"]
    end
    
    CMAKE_INIT --> FETCH_IDACMAKE
    FETCH_IDACMAKE --> FIND_SDK
    FIND_SDK --> FETCH_XSQL
    FETCH_XSQL --> FETCH_MCP
    FETCH_MCP --> PARSE_VER
    PARSE_VER --> READY["Build Targets Ready"]
```

**Sources:** [CMakeLists.txt:26-35](), [CMakeLists.txt:68-73](), [CMakeLists.txt:99-103](), [CMakeLists.txt:121-132]()

## Quick Installation Script

### Linux / macOS
```bash
# 1. Clone the repository
git clone https://github.com/allthingsida/idasql.git
cd idasql

# 2. Set the IDA SDK path
export IDASDK=/path/to/idasdk

# 3. Configure (Dependencies will be fetched automatically)
cmake -B build -DCMAKE_BUILD_TYPE=Release
```

### Windows (PowerShell)
```powershell
# 1. Clone the repository
git clone https://github.com/allthingsida/idasql.git
cd idasql

# 2. Set the IDA SDK path
$env:IDASDK="C:\path\to\idasdk"

# 3. Configure using the Release preset
cmake --preset release
```

**Sources:** [CMakeLists.txt:26-103](), [CMakePresets.json:1-14](), [.github/workflows/build.yml:102-107]()

## Verification Checklist

Before proceeding to [Building from Source](#2.2), verify the following:

| Component | Verification |
|-----------|--------------|
| **IDA SDK** | Ensure `$IDASDK/src/cmake/bootstrap.cmake` exists [CMakeLists.txt:34](). |
| **Version** | Check that `src/common/idasql_version.hpp` contains valid MAJOR/MINOR/PATCH defines [CMakeLists.txt:121-131](). |
| **Submodules** | While most are fetched, ensure `git submodule update --init --recursive` is run if working with a full monorepo checkout [.github/workflows/build.yml:29](). |

**Sources:** [CMakeLists.txt:34](), [CMakeLists.txt:121-131](), [.github/workflows/build.yml:29]()

---

**Next Steps:**
- [Building from Source](#2.2) - Compile the CLI, plugin, and examples.
- [Quick Start Guide](#2.3) - Run your first SQL query against an IDA database.

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/cli/CMakeLists.txt](src/cli/CMakeLists.txt)
- [src/lib/CMakeLists.txt](src/lib/CMakeLists.txt)
- [src/lib/src/entities_dbg.cpp](src/lib/src/entities_dbg.cpp)

</details>



This document provides detailed instructions for building IDASQL from source using CMake. It covers building the CLI tool, IDA plugin, and example programs across different platforms (Windows, macOS, and Linux).

---

## Build System Overview

IDASQL uses a modern CMake-based build system that leverages `FetchContent` for dependency management and integrates with the IDA SDK via `ida-cmake`.

### Build Architecture

```mermaid
graph TB
    subgraph "Source Components"
        LIB["src/lib/<br/>libidasql (Static)"]
        CLI["src/cli/<br/>idasql CLI (Executable)"]
        PLUGIN["src/plugin/<br/>idasql Plugin (Shared)"]
        COMMON["src/common/<br/>Shared Headers/Code"]
    end
    
    subgraph "Root CMake Project"
        ROOT["CMakeLists.txt<br/>Root Configuration"]
        IDACMAKE["FetchContent: ida-cmake<br/>bootstrap.cmake"]
    end
    
    subgraph "External Dependencies"
        LIBXSQL["libxsql<br/>(GitHub/Sibling)"]
        FASTMCPP["fastmcpp<br/>(GitHub/MCP)"]
        IDASDK["idasdk::idalib<br/>idasdk::plugin"]
    end
    
    subgraph "Build Outputs"
        CLI_BIN["$IDABIN/idasql.exe<br/>(CLI Tool)"]
        PLUGIN_BIN["$IDABIN/plugins/idasql.*<br/>(IDA Plugin)"]
        LIB_BIN["build/lib/libidasql.a/.lib<br/>(Core Library)"]
    end
    
    ROOT --> IDACMAKE
    ROOT --> LIB
    LIB --> CLI
    LIB --> PLUGIN
    
    IDACMAKE --> IDASDK
    IDASDK --> CLI
    IDASDK --> PLUGIN
    
    LIBXSQL --> LIB
    FASTMCPP -.optional.-> CLI
    FASTMCPP -.optional.-> PLUGIN
    
    CLI --> CLI_BIN
    PLUGIN --> PLUGIN_BIN
    LIB --> LIB_BIN
```

**Sources:** [CMakeLists.txt:1-43](), [src/CMakeLists.txt:1-17](), [src/cli/CMakeLists.txt:5-26]()

The root `CMakeLists.txt` configures global settings and bootstraps the IDA SDK environment using `ida-cmake` [CMakeLists.txt:25-35](). Each component is then added as a subdirectory [CMakeLists.txt:144]().

---

## Build Targets

The project produces several key targets. Note that on Windows, the CLI and Plugin are placed directly into the IDA binary directory (`$IDABIN`) to ensure they can find `ida.dll` at runtime.

| Target | Description | Output Name | SDK Linkage |
| :--- | :--- | :--- | :--- |
| `idasql` | Core library implementing virtual tables and query logic. | `libidasql` | `idasdk::idalib` |
| `idasql_cli` | Standalone CLI for headless database analysis. | `idasql` | `idasdk::idalib` |
| `idasql_plugin` | IDA Pro GUI plugin. | `idasql` | `idasdk::plugin` |

**Sources:** [src/lib/CMakeLists.txt:3-48](), [src/cli/CMakeLists.txt:5-21](), [src/lib/CMakeLists.txt:74]()

---

## Dependency Management

IDASQL manages its dependencies through a hierarchical resolution strategy:

1.  **IDA SDK**: Required for all components. It is located via the `IDASDK` environment variable [CMakeLists.txt:35]().
2.  **libxsql**: The SQLite virtual table framework. It is resolved by checking if it's already a target, then looking for a sibling directory, and finally falling back to `FetchContent` from GitHub [CMakeLists.txt:58-74]().
3.  **fastmcpp**: (Optional) Provides Model Context Protocol (MCP) support for AI agents. Fetched via `FetchContent` if `IDASQL_WITH_MCP` is `ON` [CMakeLists.txt:86-103]().
4.  **cpp-httplib**: Provides the HTTP REST server for remote queries. Provided transitively by `libxsql` or fetched as a fallback [src/cli/CMakeLists.txt:82-93]().

### Dependency Data Flow

```mermaid
graph LR
    subgraph "External"
        SDK["IDA SDK<br/>(Headers/Libs)"]
        XSQL["libxsql<br/>(SQLite wrapper)"]
        MCP["fastmcpp<br/>(MCP Protocol)"]
    end

    subgraph "Core libidasql"
        DB["database.cpp"]
        VIRT["core_registry.cpp"]
    end

    subgraph "Consumers"
        CLI_APP["main.cpp<br/>(idasql CLI)"]
        PLUG_MOD["plugin.cpp<br/>(idasql Plugin)"]
    end

    SDK --> DB
    XSQL --> VIRT
    VIRT --> DB
    DB --> CLI_APP
    DB --> PLUG_MOD
    MCP -.optional.-> CLI_APP
    MCP -.optional.-> PLUG_MOD
```

**Sources:** [src/lib/CMakeLists.txt:1-10](), [src/cli/CMakeLists.txt:10-11](), [CMakeLists.txt:84-115]()

---

## Build Instructions

### Prerequisites

*   **CMake**: Version 3.20 or higher [CMakeLists.txt:1]().
*   **Compiler**: C++20 capable (MSVC 2022, GCC 11+, or Clang 13+) [CMakeLists.txt:4-5]().
*   **IDA SDK**: Set the `IDASDK` environment variable to your SDK path.

### Standard Build (All Platforms)

```bash
# Clone the repository
git clone https://github.com/allthingsida/idasql.git
cd idasql

# Initialize submodules (if any)
git submodule update --init --recursive

# Configure the build
# On Windows, use -G "Visual Studio 17 2022" or similar
cmake -B build -DCMAKE_BUILD_TYPE=Release -DIDASQL_BUILD_EXAMPLES=ON

# Build
cmake --build build --config Release
```

**Sources:** [.github/workflows/build.yml:34-38](), [CMakePresets.json:3-13]()

### Build Options

| Option | Default | Description |
| :--- | :--- | :--- |
| `IDASQL_WITH_MCP` | `ON` | Build with MCP server support (requires `fastmcpp`) [CMakeLists.txt:84](). |
| `IDASQL_BUILD_CLI` | `ON` | Build the standalone `idasql` command-line tool [src/CMakeLists.txt:7](). |
| `IDASQL_BUILD_PLUGIN` | `ON` | Build the IDA Pro GUI plugin [src/CMakeLists.txt:13](). |
| `IDASQL_BUILD_EXAMPLES` | `ON` | Build example programs (used as integration tests) [CMakeLists.txt:147](). |

---

## Platform-Specific Notes

### Windows

The build system configures the `VS_DEBUGGER_ENVIRONMENT` to include the IDA binary directory in the `PATH`, allowing you to debug the CLI directly from Visual Studio [src/cli/CMakeLists.txt:45-47]().

*   **UTF-8 Support**: A manifest is embedded into the CLI to enable UTF-8 console output on Windows 10 1903+ [src/cli/CMakeLists.txt:29-33]().
*   **Version Info**: The build automatically parses `src/common/idasql_version.hpp` to generate `VERSIONINFO` resources for `.exe` and `.dll` files [CMakeLists.txt:121-133]().

### Linux / macOS

On Unix-like systems, the build system sets the `INSTALL_RPATH` to allow the binaries to find the IDA shared libraries:

*   **macOS**: Uses `@executable_path/` [src/cli/CMakeLists.txt:52]().
*   **Linux**: Uses `$ORIGIN` [src/cli/CMakeLists.txt:57]().

---

## Integration Tests (Examples)

The `examples/` directory contains programs that use the `idasql` library API. These serve as both documentation and integration tests.

```bash
# After building with IDASQL_BUILD_EXAMPLES=ON
# Run an example (requires an IDA database)
./build/examples/simple_query /path/to/database.i64 "SELECT * FROM funcs"
```

**Sources:** [CMakeLists.txt:147-150](), [.github/workflows/build.yml:35]()

---

## Versioning Mechanism

The project's version is centrally defined in `src/common/idasql_version.hpp`. The CMake script parses this file to:
1.  Set the project version for `VERSIONINFO` resources [CMakeLists.txt:121-133]().
2.  Generate `ida-plugin.json` for the IDA plugin manifest [CMakeLists.txt:138-141]().

This ensures that the C++ code, the Windows file properties, and the IDA plugin manager all report the same version.

**Sources:** [CMakeLists.txt:121-141]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/example_basic.cpp](examples/example_basic.cpp)
- [src/cli/main.cpp](src/cli/main.cpp)

</details>



This page walks through your first interactions with IDASQL: running a single query from the command line, exploring databases interactively, and using the IDA plugin. By the end, you will understand how to open databases, execute SQL queries, and retrieve results using the C++ API and CLI tools.

For installation instructions, see [Prerequisites & Installation](2.1) and [Building from Source](2.2). For AI agent configuration, see [AI Agent](5). For comprehensive SQL reference, see [SQL Tables & Functions](8.1).

---

## Choosing Your Interface

IDASQL provides three ways to interact with IDA databases. Choose based on your workflow:

```mermaid
graph TB
    START["I want to query<br/>IDA databases"]
    
    Q1{"Is IDA Pro<br/>currently open?"}
    Q2{"Do I need<br/>a REPL?"}
    Q3{"External tool<br/>integration?"}
    
    CLI_SINGLE["CLI: Single Query<br/>idasql -s db.i64 -q 'SQL'"]
    CLI_INTERACTIVE["CLI: Interactive<br/>idasql -s db.i64 -i"]
    PLUGIN["IDA Plugin<br/>Built-in command line"]
    REMOTE["Remote Server<br/>idasql --http"]
    
    START --> Q1
    Q1 -->|"No"| Q2
    Q1 -->|"Yes"| PLUGIN
    Q2 -->|"No"| CLI_SINGLE
    Q2 -->|"Yes"| CLI_INTERACTIVE
    PLUGIN --> Q3
    Q3 -->|"Yes"| REMOTE
    Q3 -->|"No"| PLUGIN
    
    CLI_SINGLE -.->|"For scripts/pipelines"| CLI_SINGLE
    CLI_INTERACTIVE -.->|"For exploration"| CLI_INTERACTIVE
    PLUGIN -.->|"For in-IDA analysis"| PLUGIN
    REMOTE -.->|"For coding agents"| REMOTE
```

**Sources:** [README.md:24-29](), [src/cli/main.cpp:229-231](), [src/cli/main.cpp:58-59]()

---

## CLI: Single Query Mode

Run one-off queries against `.i64` or `.idb` files without opening the IDA GUI. Useful for automation, scripts, and quick lookups.

### Basic Syntax

```bash
idasql -s <database.i64> -q "<SQL query>"
```

### Example: Count Functions

```bash
idasql -s database.i64 -q "SELECT COUNT(*) FROM funcs"
```

**Expected Output:**
```
+----------+
| COUNT(*) |
+----------+
| 1247     |
+----------+
1 row(s)
```

### Example: List Top Functions

```bash
idasql -s database.i64 -q "SELECT name, size FROM funcs ORDER BY size DESC LIMIT 5"
```

**Expected Output:**
```
+-----------------+------+
| name            | size |
+-----------------+------+
| WinMain         | 4892 |
| ProcessMessages | 3104 |
| InitializeUI    | 2456 |
| HandleInput     | 1892 |
| ValidateConfig  | 1024 |
+-----------------+------+
5 row(s)
```

### Session Lifecycle

The CLI internally uses `idasql::Session` to manage database connections. On Windows, it utilizes `idalib.dll` which is delay-loaded.

```mermaid
sequenceDiagram
    participant CLI as "idasql CLI (main.cpp)"
    participant Session as "idasql::Session"
    participant IDALib as "idalib.dll / libida"
    participant DB as ".i64 Database"
    
    CLI->>IDALib: "init_library()"
    CLI->>Session: "Session::open(database_path)"
    Session->>IDALib: "open_database()"
    IDALib->>DB: "Load database"
    DB-->>IDALib: "Database loaded"
    IDALib-->>Session: "Database handle"
    Session-->>CLI: "true (success)"
    
    CLI->>Session: "Session::query(sql)"
    Session->>IDALib: "Execute via xsql virtual tables"
    IDALib-->>Session: "Result rows"
    Session-->>CLI: "QueryResult"
    
    CLI->>Session: "Session::close()"
    Session->>IDALib: "close_database()"
```

**Sources:** [src/cli/main.cpp:144-150](), [examples/example_basic.cpp:39-51](), [examples/example_basic.cpp:128-128]()

---

## CLI: Interactive Mode

Launch a REPL (Read-Eval-Print Loop) for exploratory analysis. Type SQL queries directly at the prompt.

### Starting Interactive Mode

```bash
idasql -s database.i64 -i
```

### Interactive Session Flow

Interactive mode uses a `TablePrinter` to format results and supports "dot commands" for metadata.

```mermaid
stateDiagram-v2
    [*] --> Init: "idasql -s db.i64 -i"
    Init --> Prompt: "Session::open()"
    Prompt --> ParseInput: "User enters command"
    ParseInput --> ExecuteSQL: "SQL query"
    ParseInput --> ExecuteMeta: ".command"
    ParseInput --> Quit: ".quit"
    
    ExecuteSQL --> DisplayResults: "Session::query()"
    DisplayResults --> TablePrinter: "add_row()"
    TablePrinter --> Prompt: "print()"
    
    ExecuteMeta --> ShowTables: ".tables"
    ExecuteMeta --> ShowSchema: ".schema <table>"
    ExecuteMeta --> ShowHelp: ".help"
    ShowTables --> Prompt
    ShowSchema --> Prompt
    ShowHelp --> Prompt
    
    Quit --> [*]: "Session::close()"
```

### Meta Commands

| Command | Description |
|---------|-------------|
| `.tables` | List all available virtual tables |
| `.schema <table>` | Show table schema/columns |
| `.help` | Display command reference |
| `.quit` or `.exit` | Close database and exit |
| `.http start` | Start the REST server for remote access |

**Sources:** [src/cli/main.cpp:71-129](), [README.md:107-108](), [src/cli/main.cpp:229-231]()

---

## IDA Plugin: In-Process Queries

The plugin integrates directly into IDA Pro, allowing SQL queries within the IDA GUI. It uses the same `Session` and `QueryEngine` APIs but runs within the main IDA thread using `execute_sync`.

### Accessing the Plugin

1. Open a database in IDA Pro.
2. Locate the command line interpreter at the bottom.
3. Select `idasql` from the dropdown.
4. Type queries directly into the prompt.

### Plugin Architecture

```mermaid
graph TB
    subgraph "IDA Pro Process"
        IDA_GUI["IDA GUI / Kernel"]
        PLUGIN["idasql_plugin (plugmod_t)"]
        SESSION["idasql::Session"]
        HTTP_SRV["idasql::IDAHTTPServer"]
    end
    
    subgraph "Core Logic"
        QE["idasql::QueryEngine"]
        VTABLES["xsql Virtual Tables"]
    end
    
    IDA_GUI --> PLUGIN
    PLUGIN --> SESSION
    SESSION --> QE
    QE --> VTABLES
    VTABLES --> IDA_GUI
    
    PLUGIN --> HTTP_SRV
    HTTP_SRV -.->|"Listen"| PORT["Port 8174"]
```

**Sources:** [README.md:100-122](), [src/cli/main.cpp:58-59]()

---

## Your First Queries (C++ API)

These examples demonstrate the `idasql::Session` API used in standalone tools.

### Example: Scalar Queries

For queries returning a single value, use `scalar()`. This is a convenience wrapper around `query()`.

```cpp
#include <idasql/database.hpp>

idasql::Session session;
if (session.open("sample.i64")) {
    // Get a single count
    std::string func_count = session.scalar("SELECT COUNT(*) FROM funcs");
    std::cout << "Total functions: " << func_count << "\n";
}
```

**Sources:** [examples/example_basic.cpp:45-62]()

### Example: Multi-Row Queries

For queries returning multiple rows, use `query()` which returns a `QueryResult` object.

```cpp
auto result = session.query(
    "SELECT printf('0x%08X', address) as addr, name, size "
    "FROM funcs ORDER BY size DESC LIMIT 5"
);

if (result.success) {
    // QueryResult supports range-based for loops
    for (const auto& row : result) {
        // row[0] is 'addr', row[1] is 'name', row[2] is 'size'
        std::cout << row[0] << "\t" << row[1] << "\t" << row[2] << "\n";
    }
    std::cout << "Rows returned: " << result.row_count() << "\n";
} else {
    std::cerr << "Error: " << result.error << "\n";
}
```

**Sources:** [examples/example_basic.cpp:73-92]()

---

## Query Result Structure

The `QueryResult` structure provides detailed information about the execution, including performance metrics and warnings (e.g., timeouts).

### Result Object Properties

| Member | Type | Description |
|--------|------|-------------|
| `success` | `bool` | True if the SQL was valid and executed. |
| `error` | `string` | Contains the error message if `success` is false. |
| `columns` | `vector<string>` | Names of the columns in the result set. |
| `rows` | `vector<Row>` | The actual data rows. |
| `timed_out` | `bool` | Indicates if the query hit the execution limit. |
| `elapsed_ms` | `long` | Time taken to execute the query. |

**Sources:** [src/cli/main.cpp:164-180](), [src/cli/main.cpp:212-226]()

### Handling Partial Results

If a query times out, it may still return partial results if `result.partial` is true.

```cpp
if (result.timed_out) {
    std::cout << "Warning: query timed out after " << result.elapsed_ms << " ms\n";
    if (result.partial) {
        std::cout << "Note: showing partial results.\n";
    }
}
```

**Sources:** [src/cli/main.cpp:212-226]()

---

## Next Steps

Now that you can execute basic queries:

- **Explore Tables**: Use `.tables` in the CLI to see all 30+ available tables.
- **Decompiler Integration**: Query the `pseudocode` or `ctree` tables to analyze Hex-Rays output.
- **Cross-References**: Join `funcs` with `xrefs` to build call graphs.
- **AI Integration**: Connect your session to an AI agent using the HTTP server.

**Sources:** [README.md:9-16](), [README.md:107-122]()

---

# Page: Architecture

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

# Page: Core Library

# Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/idasql_version.hpp](src/common/idasql_version.hpp)
- [src/lib/include/idasql/database.hpp](src/lib/include/idasql/database.hpp)
- [src/lib/include/idasql/fwd.hpp](src/lib/include/idasql/fwd.hpp)
- [src/lib/include/idasql/platform.hpp](src/lib/include/idasql/platform.hpp)
- [src/lib/include/idasql/platform_undef.hpp](src/lib/include/idasql/platform_undef.hpp)
- [src/lib/src/database.cpp](src/lib/src/database.cpp)
- [src/lib/src/functions.cpp](src/lib/src/functions.cpp)
- [src/lib/src/ida_headers.hpp](src/lib/src/ida_headers.hpp)
- [src/lib/src/metadata_welcome.cpp](src/lib/src/metadata_welcome.cpp)
- [src/lib/src/session.cpp](src/lib/src/session.cpp)

</details>



The core library is the heart of IDASQL, providing a structured C++ interface that bridges IDA Pro's binary analysis APIs with SQLite's virtual table mechanism. It is designed to handle IDA's singleton nature while providing a flexible, multi-tiered API for different integration scenarios (plugins, CLI tools, or headless scripts).

## Architecture Overview

IDASQL uses a three-tier API design to accommodate various execution environments. Because the IDA SDK is a singleton—meaning only one database can be open per process—the library manages global state while providing object-oriented wrappers.

### Three-Tier API Design

| Tier | Component | Description | Use Case |
| :--- | :--- | :--- | :--- |
| **Tier 1** | `QueryEngine` | Manages SQLite + Virtual Tables. Does **not** manage IDA lifecycle. | Plugins, IDAPython, or when IDA is already initialized. |
| **Tier 2** | `Session` | Manages IDA lifecycle (`open_database`/`close`) + `QueryEngine`. | Standalone tools like `idasql.exe` or headless analysis. |
| **Tier 3** | Free Functions | `idasql::query()`, `idasql::exec()`. | Quick one-liners using a lazily initialized global engine. |

**Sources:** [src/lib/include/idasql/database.hpp:11-29]()

### Core Components and Data Flow

The library integrates the IDA SDK with `libxsql` (a virtual table framework) and organizes IDA data into logical domains via a registry system.

```mermaid
graph TD
    subgraph "Application Layer"
        CLI["idasql CLI"]
        Plugin["IDA Plugin"]
        Scripts["User Scripts"]
    end

    subgraph "IDASQL Core Library [src/lib/]"
        Session["idasql::Session [Tier 2]"]
        QE["idasql::QueryEngine [Tier 1]"]
        Registry["CoreRegistry [Domain Organization]"]
        Functions["SQL Functions [sql_disasm, etc.]"]
    end

    subgraph "Virtual Table System"
        XSQL["libxsql::Database"]
        VTables["Virtual Tables [funcs, xrefs, strings...]"]
    end

    subgraph "IDA Pro / SDK"
        SDK["IDA SDK Singleton"]
        IDB[".i64 / .idb Database"]
    end

    CLI --> Session
    Plugin --> QE
    Scripts --> QE
    Session --> QE
    QE --> XSQL
    XSQL --> VTables
    VTables --> Registry
    Registry --> SDK
    SDK --> IDB
    Functions --> SDK
```

**Sources:** [src/lib/include/idasql/database.hpp:150-185](), [src/lib/src/database.cpp:36-75](), [src/lib/src/session.cpp:83-196]()

## Key Classes and Implementation

### QueryEngine (Tier 1)

The `QueryEngine` class is the primary interface for executing SQL. It initializes a `xsql::Database` instance and registers all IDA-specific virtual tables and scalar functions.

- **Initialization**: Upon construction, it calls `init()`, which triggers the registration of various domain registries (Core, Metadata, Extended, Types, etc.) [src/lib/src/database.cpp:36-38]().
- **Query Execution**: The `query()` method wraps the underlying `xsql` execution, handling `QueryResult` formatting and runtime `PRAGMA` settings [src/lib/src/database.cpp:42-75]().
- **Pragma Handling**: It intercepts `PRAGMA idasql.*` commands to configure runtime behavior like timeouts or IDAPython integration [src/lib/src/database.cpp:202-238]().

### Session (Tier 2)

The `Session` class extends the `QueryEngine` by managing the IDA database lifecycle. It is essential for standalone tools that need to open an `.idb` or `.i64` file from disk.

- **Database Opening**: The `open()` method handles complex logic for opening databases, including 32-bit to 64-bit (`.idb` to `.i64`) upgrade detection and freshness checks [src/lib/src/session.cpp:83-149]().
- **Auto-Analysis**: It calls `idasql_auto_wait()` to ensure IDA has finished initial analysis before queries are allowed [src/lib/src/session.cpp:161]().
- **String Extraction**: For new analysis, it automatically configures and builds the IDA string list (ASCII/UTF-16) so the `strings` table is populated [src/lib/src/session.cpp:174-184]().

**Sources:** [src/lib/include/idasql/database.hpp:150-213](), [src/lib/src/session.cpp:81-196]()

## Domain Organization (CoreRegistry)

IDASQL organizes IDA's vast API surface into logical domains. These are implemented as registries that define virtual tables and their corresponding data generators.

| Domain | Namespace | Implementation File | Tables / Features |
| :--- | :--- | :--- | :--- |
| **Core** | `core` | `core.hpp` | `funcs`, `instructions`, `bytes`, `segments`, `names` |
| **Metadata** | `metadata` | `metadata_welcome.cpp` | `welcome` (summary of IDB info), `idb_info` |
| **Extended** | `extended` | `entities_ext.hpp` | `xrefs`, `strings`, `imports`, `entries` |
| **Decompiler** | `decompiler` | `decompiler.hpp` | `pseudocode`, `ctree`, `ctree_lvars` |
| **Types** | `types` | `types.hpp` | `local_types`, `enums`, `structs` |

**Sources:** [src/lib/src/database.cpp:18-27](), [src/lib/src/metadata_welcome.cpp:96-121](), [src/lib/include/idasql/fwd.hpp:18-53]()

## SQL Function Integration

The library exposes IDA SDK capabilities as SQL scalar functions. This allows users to perform complex analysis directly within a `SELECT` statement.

### Disassembly Functions
The library provides several functions to retrieve disassembly listing lines:
- `disasm(address, [count])`: Returns one or more disassembly lines starting at an address [src/lib/src/functions.cpp:76-102]().
- `disasm_at(address, [context])`: Returns the disassembly line for a specific head, optionally including surrounding context lines [src/lib/src/functions.cpp:106-182]().
- `disasm_range(start, end)`: Returns all disassembly for a specific address range [src/lib/src/functions.cpp:185-200]().

### Metadata and Identity
The `welcome` table is a specialized "Cached Table" that provides a high-level summary of the database, including the processor, bitness, and file hashes (MD5/SHA256) [src/lib/src/metadata_welcome.cpp:37-92]().

```mermaid
graph LR
    subgraph "Natural Language / SQL Space"
        SQL["SELECT disasm(0x401000)"]
        Welcome["SELECT * FROM welcome"]
    end

    subgraph "Code Entity Space [src/lib/src/]"
        FuncSQL["functions::sql_disasm"]
        MetaDef["metadata::define_welcome"]
        SDKCall1["generate_disasm_line()"]
        SDKCall2["inf_get_procname()"]
    end

    SQL --> FuncSQL
    Welcome --> MetaDef
    FuncSQL --> SDKCall1
    MetaDef --> SDKCall2
```

**Sources:** [src/lib/src/functions.cpp:40-102](), [src/lib/src/metadata_welcome.cpp:96-121]()

## Platform and Compatibility

The core library includes a robust platform abstraction layer to handle differences between IDA SDK versions and operating systems.

- **macOS Typedef Fixups**: The `platform.hpp` header redirects `processor_t` and `token_t` (which conflict with Mach kernel headers) before including system headers, then `platform_undef.hpp` restores them for the IDA SDK [src/lib/include/idasql/platform.hpp:9-22]().
- **PCH (Precompiled Header)**: `ida_headers.hpp` serves as the centralized inclusion point for the entire library, ensuring consistent SDK and standard library ordering to prevent macro collisions (e.g., MSVC's `strtoull` vs. `nlohmann/json`) [src/lib/src/ida_headers.hpp:9-28]().
- **SDK Compatibility**: `ida_compat.hpp` provides shims for API changes across IDA versions, such as the `open_database` argument count [src/lib/src/session.cpp:21-27]().

**Sources:** [src/lib/include/idasql/platform.hpp:1-30](), [src/lib/include/idasql/platform_undef.hpp:1-21](), [src/lib/src/ida_headers.hpp:1-103]()

---

# Page: Virtual Tables System

# Virtual Tables System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/include/idasql/vtable.hpp](src/lib/include/idasql/vtable.hpp)
- [src/lib/include/idasql/vtable_policy.hpp](src/lib/include/idasql/vtable_policy.hpp)
- [src/lib/src/ida_compat.cpp](src/lib/src/ida_compat.cpp)
- [src/lib/src/ida_compat.hpp](src/lib/src/ida_compat.hpp)
- [src/lib/src/metadata.cpp](src/lib/src/metadata.cpp)
- [src/lib/src/metadata_welcome.hpp](src/lib/src/metadata_welcome.hpp)
- [src/lib/src/symbols_bookmarks.cpp](src/lib/src/symbols_bookmarks.cpp)
- [src/lib/src/types_bookmarks.cpp](src/lib/src/types_bookmarks.cpp)

</details>



The Virtual Tables System is the core data access layer that exposes IDA Pro's binary analysis data as SQL-queryable tables. This system uses SQLite's virtual table mechanism, implemented via the **libxsql** integration, to translate SQL operations into IDA SDK API calls without duplicating or indexing data.

## Architecture Overview

The Virtual Tables System operates as a three-layer architecture: SQL queries pass through SQLite's engine, which routes operations to virtual table definitions (`VTableDef`, `CachedTableDef`, or `GeneratorTableDef`) that invoke IDA SDK APIs to retrieve data from the open IDA database.

```mermaid
graph TB
    subgraph "SQL Query Layer"
        Query["SQL Query<br/>(SELECT, WHERE, JOIN)"]
        SQLite["SQLite Engine<br/>(sqlite3)"]
    end
    
    subgraph "Virtual Table Layer (libxsql)"
        VTableBuilder["xsql::VTableBuilder<br/>fluent API"]
        VTableDef["VTableDef<br/>Index-based"]
        CachedTableDef["CachedTableDef<br/>Row-based cache"]
        GeneratorTableDef["GeneratorTableDef<br/>Lazy streaming"]
        Registration["idasql::register_vtable()"]
    end
    
    subgraph "IDA SDK Adapter Layer"
        FuncsTable["funcs table<br/>(Index-based)"]
        BookmarksTable["bookmarks table<br/>(Cached-based)"]
        CtreeTable["ctree table<br/>(Generator-based)"]
        MetadataTable["db_info table<br/>(MetadataRegistry)"]
    end
    
    subgraph "IDA SDK API Layer"
        GetFuncQty["get_func_qty()"]
        BookmarksAPI["bookmarks_t::get()"]
        DirtreeAPI["dirtrees::collect_inode_paths()"]
        InfAPI["inf_get_min_ea()"]
    end
    
    Query --> SQLite
    SQLite --> VTableDef
    SQLite --> CachedTableDef
    SQLite --> GeneratorTableDef
    
    VTableBuilder --> VTableDef
    Registration --> SQLite
    
    VTableDef --> FuncsTable
    CachedTableDef --> BookmarksTable
    GeneratorTableDef --> CtreeTable
    CachedTableDef --> MetadataTable
    
    FuncsTable --> GetFuncQty
    BookmarksTable --> BookmarksAPI
    BookmarksTable --> DirtreeAPI
    MetadataTable --> InfAPI
```

**Sources:** [src/lib/include/idasql/vtable.hpp:9-39](), [src/lib/src/metadata.cpp:121-135](), [src/lib/src/symbols_bookmarks.cpp:77-100]()

## Table Patterns

IDASQL utilizes three primary patterns for exposing IDA data, each optimized for different SDK access methods.

### 1. Index-Based Tables (`VTableDef`)
Used for IDA data that supports O(1) or O(log N) indexed access (e.g., `getn_func`).
- **Mechanism**: SQLite requests row `i`; the table calls the SDK with index `i`.
- **Builder**: `idasql::table("name")`.

### 2. Cached Tables (`CachedTableDef<RowData>`)
Used for data that must be enumerated fully or requires complex joins between multiple IDA subsystems (e.g., Bookmarks + Dirtrees).
- **Mechanism**: The `cache_builder` lambda populates a `std::vector<RowData>`. The cache is typically query-scoped.
- **Builder**: `idasql::cached_table<RowData>("name")`.
- **Key Methods**:
    - `.cache_builder()`: Populates the internal vector [src/lib/src/symbols_bookmarks.cpp:81-82]().
    - `.row_populator()`: Used for `INSERT/UPDATE` to map SQL arguments to the struct [src/lib/src/symbols_bookmarks.cpp:83-98]().

### 3. Generator Tables (`GeneratorTableDef<RowData>`)
Used for expensive full scans that must be lazy or streaming (e.g., Ctree traversal).
- **Mechanism**: Uses a `Generator<RowData>` to yield rows one by one without materializing the full set in memory.
- **Builder**: `idasql::generator_table<RowData>("name")`.

**Sources:** [src/lib/include/idasql/vtable.hpp:14-40](), [src/lib/include/idasql/vtable.hpp:74-127]()

## Implementation Example: Bookmarks

The `bookmarks` table implementation ([src/lib/src/symbols_bookmarks.cpp]()) illustrates the `CachedTableDef` pattern combined with IDA's `dirtree` and `bookmarks_t` APIs.

```mermaid
classDiagram
    class BookmarkRow {
        +uint32_t index
        +ea_t ea
        +string desc
        +uint64_t inode
        +string folder_path
    }
    class CachedTableDef_BookmarkRow_ {
        +cache_builder()
        +row_populator()
        +column_text_rw()
        +deletable()
    }
    BookmarkRow --* CachedTableDef_BookmarkRow_ : manages
```

### Data Flow for Bookmarks
1. **Collection**: `collect_bookmark_rows` calls `bookmarks_t::size` and `bookmarks_t::get` [src/lib/src/symbols_bookmarks.cpp:36-43]().
2. **Overlay**: It merges folder information by calling `dirtrees::collect_inode_paths(DIRTREE_IDAPLACE_BOOKMARKS)` [src/lib/src/symbols_bookmarks.cpp:31]().
3. **Write Support**: The `.column_text_rw` for `description` calls `bookmarks_t_set_desc` and triggers `idasql_auto_wait()` to ensure analysis consistency [src/lib/src/symbols_bookmarks.cpp:110-121]().

**Sources:** [src/lib/src/symbols_bookmarks.cpp:23-65](), [src/lib/src/symbols_bookmarks.cpp:107-121](), [src/lib/src/ida_compat.hpp:71-76]()

## Constraint Pushdown and Policy

IDASQL leverages libxsql's constraint pushdown to optimize `WHERE` clauses. Instead of full scans, the engine passes constraints to the virtual table.

### Policy Configuration
The system supports global and per-table policies via `vtable_policy.hpp`:
- **Cache Policy**: `Off`, `Session`, or `Persistent` [src/lib/include/idasql/vtable_policy.hpp:37-41]().
- **Undo Policy**: `Off`, `PerRow`, or `PerStatement` (default) [src/lib/include/idasql/vtable_policy.hpp:43-47]().
- **Batch Operations**: Grouping multiple writes into a single IDA undo point [src/lib/include/idasql/vtable_policy.hpp:56]().

Policies can be set via SQL: `SELECT idasql_config('cache', 'off');` [src/lib/include/idasql/vtable_policy.hpp:124-167]().

**Sources:** [src/lib/include/idasql/vtable_policy.hpp:9-20](), [src/lib/include/idasql/vtable_policy.hpp:72-116]()

## Metadata Registry

The `MetadataRegistry` ([src/lib/src/metadata.cpp]()) handles tables that expose global IDA state rather than binary artifacts.

| Table | Source Function | Content |
|-------|-----------------|---------|
| `db_info` | `collect_db_info` | `min_ea`, `max_ea`, `processor`, `is_64bit` [src/lib/src/metadata.cpp:39-55]() |
| `ida_info` | `collect_ida_info` | `demnames`, `is_dll`, `show_auto` [src/lib/src/metadata.cpp:88-98]() |
| `welcome` | `define_welcome` | Summary of database statistics [src/lib/src/metadata_welcome.hpp:18-39]() |

**Sources:** [src/lib/src/metadata.cpp:21-56](), [src/lib/src/metadata.cpp:121-135]()

## Compatibility Shims

Virtual tables must operate across different IDA SDK versions. The system uses `ida_compat.hpp` to hide version-specific logic:
- **Auto-Analysis**: `idasql_auto_wait()` checks `is_auto_enabled()` before blocking, respecting user settings [src/lib/include/ida_compat.hpp:71-76]().
- **Runtime Detection**: `idasql_is_ida_library()` handles the change in `is_ida_library` arguments introduced in SDK 9.2 [src/lib/include/ida_compat.hpp:83-90]().
- **Linker Shims**: `idaplace_t__equals` is provided locally for IDA 9.0 runtimes that lack the export [src/lib/src/ida_compat.cpp:38-44]().

**Sources:** [src/lib/include/ida_compat.hpp:32-57](), [src/lib/src/ida_compat.cpp:11-19]()

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/lib/include/idasql/runtime_settings.hpp](src/lib/include/idasql/runtime_settings.hpp)
- [src/lib/include/idasql/string_utils.hpp](src/lib/include/idasql/string_utils.hpp)

</details>



This page documents the external dependencies required to build and run IDASQL. It covers both required dependencies (IDA SDK, libxsql) and optional components (fastmcpp, cpp-httplib), their purposes, integration mechanisms, and build system configuration.

## Overview

IDASQL leverages a modular dependency architecture, primarily relying on `FetchContent` and the `ida-cmake` framework for bootstrapping.

| Dependency | Type | Purpose | Integration |
|------------|------|---------|-------------|
| **IDA SDK** | Required | IDA Pro API access, database reading | `ida-cmake` bootstrap |
| **libxsql** | Required | SQLite virtual table framework, thin client | `FetchContent` / Sibling |
| **fastmcpp** | Optional | Model Context Protocol (MCP) server support | `FetchContent` |
| **cpp-httplib** | Required | HTTP REST server for remote queries | Bundled in `libxsql` |
| **ida-cmake** | Required | CMake build framework for IDA plugins | `FetchContent` |

Sources: [CMakeLists.txt:26-35](), [CMakeLists.txt:49-52](), [CMakeLists.txt:68-74](), [CMakeLists.txt:99-103]()

## Dependency Architecture

The following diagram illustrates how external entities bridge into the IDASQL code space.

**Dependency Integration Map**
```mermaid
graph TB
    subgraph "External Code Space"
        IDACMAKE["ida-cmake<br/>bootstrap.cmake"]
        LIBXSQL["libxsql<br/>xsql::xsql"]
        FASTMCPP["fastmcpp<br/>fastmcpp_core"]
        HTTPLIB["cpp-httplib<br/>(via libxsql)"]
    end
    
    subgraph "IDASQL Entity Space"
        CORE["Core Library<br/>src/lib/include/idasql/"]
        SESSION["Session<br/>src/common/session.hpp"]
        PLUGIN["Plugin Module<br/>src/plugin/"]
        CLI["CLI Tool<br/>src/cli/"]
    end
    
    IDACMAKE -->|Provides| IDASDK_TARGETS["idasdk::plugin<br/>idasdk::idalib"]
    IDASDK_TARGETS --> PLUGIN
    IDASDK_TARGETS --> CLI
    
    LIBXSQL -->|Base Class| VTAB_BASE["xsql::vtab_base"]
    VTAB_BASE -->|Inherited by| CORE
    
    HTTPLIB -->|Enables| THIN_CLIENT["XSQL_WITH_THINCLIENT"]
    THIN_CLIENT --> SESSION
    
    FASTMCPP -->|Implements| MCP_SERVER["MCPServer"]
    MCP_SERVER --> PLUGIN
    MCP_SERVER --> CLI
```

Sources: [CMakeLists.txt:34-43](), [CMakeLists.txt:49-52](), [CMakeLists.txt:84-115]()

## IDA SDK & ida-cmake

The IDA SDK is the primary dependency for binary analysis. IDASQL uses the `ida-cmake` project to bootstrap the build environment.

### Integration Mechanism
Unlike traditional methods that rely on a submodule for the build system, IDASQL fetches `ida-cmake` directly during the configuration phase [CMakeLists.txt:26-31](). It then includes `bootstrap.cmake` to locate the SDK via the `IDASDK` environment variable [CMakeLists.txt:34-35]().

### Global Targets
To ensure that all components (CLI, Plugin, Examples) can access IDA APIs, the following targets are made globally visible:
- `idasdk::plugin`: For the IDA GUI plugin.
- `idasdk::idalib`: For the headless CLI tool.
- `idasdk::loader` and `idasdk::procmod`.

Sources: [CMakeLists.txt:39-43]()

## libxsql

`libxsql` is the core engine that provides the SQLite virtual table abstraction and the remote communication protocol.

### Role in IDASQL
- **Virtual Table Framework**: Provides the `xsql::vtab_base` class used by all tables in `src/lib/include/idasql/tables/`.
- **Thin Client**: Enables the HTTP-based remote query execution. This is explicitly enabled in the build system via `XSQL_WITH_THINCLIENT` [CMakeLists.txt:49]().

### Resolution Logic
The build system follows a priority-based search for `libxsql`:
1. **Parent Project**: Checks if `xsql::xsql` target is already defined [CMakeLists.txt:58]().
2. **Sibling Directory**: Looks for `../libxsql` for local development [CMakeLists.txt:61-64]().
3. **FetchContent**: Downloads a specific version (e.g., `v1.0.10`) from GitHub [CMakeLists.txt:68-73]().

Sources: [CMakeLists.txt:49-74]()

## MCP Support (fastmcpp)

IDASQL supports the **Model Context Protocol (MCP)**, allowing AI agents (like Claude) to interact directly with IDA Pro.

### Implementation
- **Dependency**: Uses `fastmcpp`, a high-performance C++ implementation of MCP [CMakeLists.txt:84-87]().
- **Integration**: The `fastmcpp_core` static library is linked. On Linux, `POSITION_INDEPENDENT_CODE` (PIC) is enabled to allow linking into the IDASQL shared library plugin [CMakeLists.txt:112-114]().
- **Configuration**: To keep the footprint small, features like tests, examples, and internal curl fetching are disabled in `fastmcpp` [CMakeLists.txt:92-96]().

Sources: [CMakeLists.txt:84-115]()

## HTTP Server (cpp-httplib)

The remote server capability (allowing queries over HTTP) is provided by `cpp-httplib`, which is integrated through `libxsql`.

### Data Flow & Security
IDASQL uses plain HTTP for localhost communication between the AI agent/CLI and the IDA plugin. The build system explicitly disables OpenSSL support for `cpp-httplib` to prevent unnecessary external library requirements [CMakeLists.txt:51-52]().

**HTTP Request Flow**
```mermaid
sequenceDiagram
    participant Agent as "AI Agent / External Tool"
    participant HTTPLIB as "cpp-httplib (Server)"
    participant XSQL as "libxsql ThinClient"
    participant IDASQL as "IDASQL QueryEngine"

    Agent->>HTTPLIB: POST /query { "sql": "..." }
    HTTPLIB->>XSQL: Parse Request
    XSQL->>IDASQL: execute_query()
    IDASQL-->>XSQL: Result Set
    XSQL-->>HTTPLIB: JSON/Table Format
    HTTPLIB-->>Agent: HTTP 200 OK
```

Sources: [CMakeLists.txt:49-52](), [src/lib/include/idasql/runtime_settings.hpp:17-23]()

## Runtime Settings

IDASQL maintains an internal `RuntimeSettings` singleton that manages timeouts and limits for these external integrations.

- **Timeouts**: Managed by `query_timeout_ms_` and `queue_admission_timeout_ms_` [src/lib/include/idasql/runtime_settings.hpp:144-145]().
- **Concurrency**: `max_queue_` limits the number of pending requests for the HTTP/MCP servers [src/lib/include/idasql/runtime_settings.hpp:146]().

Sources: [src/lib/include/idasql/runtime_settings.hpp:25-150]()

---

# Page: Components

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

# Page: CLI Tool

# CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/CMakeLists.txt](src/cli/CMakeLists.txt)
- [src/cli/main.cpp](src/cli/main.cpp)
- [src/common/idasql_cli.hpp](src/common/idasql_cli.hpp)
- [src/common/session_handler.hpp](src/common/session_handler.hpp)
- [src/common/sql_script.hpp](src/common/sql_script.hpp)
- [src/common/welcome_query.cpp](src/common/welcome_query.cpp)
- [src/common/welcome_query.hpp](src/common/welcome_query.hpp)

</details>



## Purpose and Scope

The CLI Tool (`idasql`) is a standalone command-line executable that provides SQL-based access to IDA Pro databases. It serves as a versatile interface for interacting with IDA data, supporting multiple operation modes including single queries, script execution, an interactive REPL, and serving as a gateway for remote connections via HTTP or MCP (Model Context Protocol).

The tool is built using `idalib`, allowing it to operate headlessly and perform deep binary analysis without the IDA GUI. It acts as the primary entry point for automated workflows, CI/CD pipelines, and AI agent integrations.

**Sources:** [src/cli/main.cpp:1-51](), [src/cli/CMakeLists.txt:1-9]()

---

## Architecture and Implementation

The CLI is implemented in `src/cli/main.cpp` and links against the core `idasql` library and `xsql` engine. It utilizes `idalib` for standalone database access and `cpp-httplib` for its server capabilities.

### Data Flow and System Association

The following diagram maps high-level CLI functions to their internal code entities and data flow paths.

```mermaid
graph TD
    subgraph "User Interface Space"
        CLI_ARGS["Command Line Arguments"]
        REPL_IN["Interactive Input"]
        REMOTE_REQ["HTTP/MCP Requests"]
    end

    subgraph "Code Entity Space (src/cli/main.cpp)"
        MAIN["main()"]
        REPL_LOOP["repl_local()"]
        HTTP_SRV["idasql::IDAHTTPServer"]
        MCP_SRV["idasql::IDAMCPServer"]
        PRINTER["TablePrinter"]
    end

    subgraph "Logic & Data Space"
        EXEC["idasql::run_sql_script()"]
        DB_SESS["idasql::Database / Session"]
        IDALIB["idalib (IDA SDK)"]
    end

    CLI_ARGS --> MAIN
    REPL_IN --> REPL_LOOP
    REMOTE_REQ --> HTTP_SRV
    REMOTE_REQ --> MCP_SRV

    MAIN --> EXEC
    REPL_LOOP --> EXEC
    HTTP_SRV --> EXEC
    MCP_SRV --> EXEC

    EXEC --> DB_SESS
    DB_SESS --> IDALIB
    DB_SESS -.-> PRINTER
    PRINTER --> REPL_IN
```
**Diagram: CLI System Entity Mapping**

**Sources:** [src/cli/main.cpp:53-59](), [src/cli/main.cpp:71-129](), [src/common/sql_script.hpp:26-47]()

---

## Operation Modes

The CLI determines its behavior based on the provided command-line flags. It can operate as a client, a script processor, or a persistent server.

### 1. Standalone Query & Script Mode
In this mode, `idasql` opens a database, executes provided SQL, and terminates.
- **Single Query:** Uses `-q` to execute a string.
- **Script File:** Uses `-f` to execute a `.sql` file.
- **Implementation:** Both paths eventually call `idasql::run_sql_script` [src/common/sql_script.hpp:30-47](), which iterates through statements and dispatches them to the `Database::query` engine.

### 2. Interactive REPL
Launched with the `-i` flag, the REPL provides a persistent session.
- **Features:** Supports SQL and "dot commands" (e.g., `.tables`, `.schema`).
- **Orchestration:** Managed by `SessionHandler` [src/common/session_handler.hpp:31-112](), which routes input between meta-command handlers and the SQL executor.
- **Formatting:** Results are rendered via the `TablePrinter` struct [src/cli/main.cpp:71-129](), which calculates column widths dynamically for console display.

### 3. Server Modes (HTTP & MCP)
The CLI can act as a bridge for external tools:
- **HTTP Server:** Enabled via `--http`. It listens for REST API calls to `/query`.
- **MCP Server:** Enabled via `--mcp`. It implements the Model Context Protocol, allowing AI agents like Claude to call IDASQL as a tool.
- **Implementation:** The servers are instantiated as `g_repl_http_server` and `g_mcp_server` [src/cli/main.cpp:56-58]().

| Mode | Flag | Primary Class/Function |
| :--- | :--- | :--- |
| **Query** | `-q` | `run_sql_script` |
| **Script** | `-f` | `run_sql_script` |
| **REPL** | `-i` | `repl_local` / `SessionHandler` |
| **HTTP** | `--http` | `idasql::IDAHTTPServer` |
| **MCP** | `--mcp` | `idasql::IDAMCPServer` |

**Sources:** [src/cli/main.cpp:53-64](), [src/common/session_handler.hpp:72-93](), [src/cli/CMakeLists.txt:62-80]()

---

## Headless Operation via idalib

The CLI is built using `ida_add_idalib` [src/cli/CMakeLists.txt:5-9](), which links against IDA's headless library. This allows the tool to run on servers or in environments where no X11/GUI display is available.

### Execution Lifecycle
1. **Initialization:** The CLI parses arguments and identifies the target `.i64` or binary file.
2. **Database Loading:** `idalib` initializes the IDA engine and loads the database into memory.
3. **Query Execution:** The `xsql` virtual tables interact with the loaded database via IDA SDK APIs (e.g., `get_func_qty`, `get_segm_by_name`).
4. **Cleanup:** The CLI ensures `save_database()` [src/cli/main.cpp:151]() is called if modifications were made (via PRAGMAs or internal commands) before exiting.

```mermaid
sequenceDiagram
    participant User
    participant CLI as idasql CLI
    participant Lib as idalib
    participant Engine as QueryEngine
    
    User->>CLI: idasql -s input.i64 -q "SELECT..."
    CLI->>Lib: open_database("input.i64")
    Lib-->>CLI: Database Handle
    CLI->>Engine: execute_query(sql)
    Engine->>Lib: IDA SDK API Calls
    Lib-->>Engine: Raw Binary Data
    Engine-->>CLI: QueryResult
    CLI->>User: Tabular Output
```
**Diagram: Headless Execution Flow**

**Sources:** [src/cli/main.cpp:132-152](), [src/cli/CMakeLists.txt:19-26]()

---

## Command-Line Options Reference

| Option | Description | Source |
| :--- | :--- | :--- |
| `-s <file>` | Open a specific IDA database or binary file. | [src/cli/main.cpp:144]() |
| `-q <sql>` | Execute a single SQL query string. | [src/common/sql_script.hpp:30]() |
| `-f <file>` | Execute SQL statements from a file. | [src/common/sql_script.hpp:30]() |
| `-i` | Enter interactive REPL mode. | [src/common/session_handler.hpp:31]() |
| `--http` | Start the HTTP REST server. | [src/cli/main.cpp:37]() |
| `--mcp` | Start the Model Context Protocol server. | [src/cli/main.cpp:48]() |
| `--export` | Export the current database state to SQL. | [src/cli/main.cpp:38]() |

**Sources:** [src/cli/main.cpp:34-51](), [src/common/idasql_commands.hpp:1-20]()

---

# Page: IDA Plugin

# IDA Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/idasql_commands.hpp](src/common/idasql_commands.hpp)
- [src/common/plugin_control.hpp](src/common/plugin_control.hpp)
- [src/plugin/CMakeLists.txt](src/plugin/CMakeLists.txt)
- [src/plugin/main.cpp](src/plugin/main.cpp)

</details>



This document describes the IDA Pro plugin component of IDASQL, which provides an embedded SQL and AI agent interface within the IDA Pro graphical user interface. The plugin runs in-process with IDA and can query the currently-open database without requiring file paths or separate tool invocation.

For information about the standalone command-line interface, see [CLI Tool](4.1). For details on remote access protocols, see [Remote Server](4.3). For AI agent configuration and usage, see [AI Agent](5).

## Overview

The IDASQL plugin (`idasql_plugin`) integrates into IDA Pro as a command-line interpreter and background service provider. It provides:

- Direct SQL queries against the currently-open IDA database via the `idasql` CLI dropdown.
- Optional AI agent interface for natural language queries (MCP).
- Embedded HTTP and MCP servers for remote access from external tools like Claude Desktop or IDEs.
- Automatic lifecycle management of services via "Autostart Pins".
- Thread-safe execution of IDA API calls using the `execute_sync` model.

The plugin is hidden from the `Edit > Plugins` menu (`PLUGIN_HIDE`) and is primarily interacted with through the CLI panel at the bottom of the IDA window.

**Sources:** [src/plugin/main.cpp:9-16](), [src/plugin/main.cpp:150-154]()

## Architecture

```mermaid
graph TB
    subgraph "IDA Pro Process"
        IDAGUI["IDA GUI / CLI Panel"]
        IDAKernel["IDA Kernel (Main Thread)"]
        
        subgraph "idasql_plugin (plugmod_t)"
            Engine["idasql::QueryEngine"]
            CLI["idasql::IdasqlCLI"]
            HTTP["idasql::IDAHTTPServer"]
            MCP["idasql::IDAMCPServer"]
            
            Sync["execute_sync / batch_guard_t"]
        end
    end
    
    subgraph "External Access"
        CURL["HTTP Client (curl/browser)"]
        AGENT["AI Agent (Claude/MCP)"]
    end
    
    IDAGUI -- "User Input" --> CLI
    CLI -- "SQL" --> Engine
    Engine -- "IDA API Calls" --> Sync
    Sync -- "MFF_WRITE" --> IDAKernel
    
    CURL -- "REST API" --> HTTP
    AGENT -- "JSON-RPC" --> MCP
    
    HTTP -- "run_query_sync" --> Sync
    MCP -- "run_query_sync" --> Sync
```

**Diagram: IDA Plugin Architecture** - Shows how the `plugmod_t` lifecycle manages the query engine and various server components, routing all IDA-touching operations through a synchronization layer.

**Sources:** [src/plugin/main.cpp:150-165](), [src/plugin/main.cpp:166-186]()

## Lifecycle and Threading

### `plugmod_t` Lifecycle
The plugin implements the modern IDA SDK `plugmod_t` interface. Upon instantiation in the `idasql_plugmod_t` constructor, it initializes the `QueryEngine`, acquires the IDAPython runtime (if available), and starts the HTTP/MCP servers if autostart pins are detected in the database netnodes.

**Sources:** [src/plugin/main.cpp:150-154](), [src/plugin/main.cpp:210-225]()

### Synchronization Model
Because IDA Pro is largely single-threaded regarding database access, the plugin uses `execute_sync` to bridge calls from background threads (like the HTTP server) to the main IDA thread.

- **`query_request_t`**: A specialized `exec_request_t` that wraps a SQL query execution. [src/plugin/main.cpp:108-123]()
- **`batch_guard_t`**: An RAII structure used within the sync request to enable IDA's `batch` mode. This suppresses modal dialogs and message boxes during query execution, preventing external automated clients from hanging the UI. [src/plugin/main.cpp:102-106](), [src/plugin/main.cpp:119-119]()
- **`run_query_sync`**: A method in `idasql_plugmod_t` that uses a `std::mutex` to ensure only one query executes at a time across all interfaces (CLI, HTTP, MCP). [src/plugin/main.cpp:166-186]()

**Sources:** [src/plugin/main.cpp:102-123](), [src/plugin/main.cpp:166-186]()

## User Interface Integration

### Dot Command Interface
The plugin shares a common "dot command" parser with the CLI tool. This allows users to manage servers and configurations directly from the IDA CLI panel.

| Command | Action |
|---------|--------|
| `.tables` | List all available virtual tables. |
| `.schema <table>` | Show the CREATE TABLE statement for a specific table. |
| `.http [start/stop]` | Manage the embedded REST server. |
| `.mcp [start/stop]` | Manage the Model Context Protocol server for AI agents. |
| `.pin [set/clear]` | Configure services to start automatically when this specific IDB is opened. |

**Sources:** [src/common/idasql_commands.hpp:103-148](), [src/common/idasql_commands.hpp:152-192]()

### Autostart Pins
IDASQL uses IDA "netnodes" to store persistent configuration within the `.idb` or `.i64` file. The `.pin` command allows users to "pin" a server configuration (e.g., HTTP on port 13337) so that it launches automatically whenever that database is opened, without requiring manual intervention.

**Sources:** [src/common/idasql_commands.hpp:45-54](), [src/plugin/main.cpp:68-70]()

## Installation and Build

### Build Configuration
The plugin is built using the `ida_add_plugin` CMake macro provided by the `ida-cmake` framework.

- **Target Name**: `idasql` (outputs `idasql.dll`, `idasql.so`, or `idasql.dylib`). [src/plugin/CMakeLists.txt:10-11]()
- **Definitions**:
    - `USE_DANGEROUS_FUNCTIONS` and `USE_STANDARD_FILE_FUNCTIONS`: Required to prevent IDA's SDK from poisoning standard C++ library headers. [src/plugin/CMakeLists.txt:33-39]()
    - `IDASQL_HAS_MCP`: Enabled if the project is built with `IDASQL_WITH_MCP=ON`. [src/plugin/CMakeLists.txt:60-76]()

**Sources:** [src/plugin/CMakeLists.txt:5-11](), [src/plugin/CMakeLists.txt:33-39]()

### Installation
The build process generates an `ida-plugin.json` file containing versioning and metadata, which is co-located with the plugin binary for deployment.

**Sources:** [src/plugin/CMakeLists.txt:13-19]()

## Remote Access Components

### HTTP Server
The `IDAHTTPServer` provides a RESTful interface to execute SQL queries. It uses `cpp-httplib` and handles JSON serialization of results. Queries received via HTTP are routed through `run_query_sync` to ensure thread safety with the IDA GUI.

**Sources:** [src/plugin/main.cpp:164-164](), [src/plugin/CMakeLists.txt:79-89]()

### MCP Server
The `IDAMCPServer` implements the Model Context Protocol, allowing AI agents (like Claude) to discover the database schema as "tools" and execute queries to retrieve context. When a server starts, the plugin attempts to copy the connection payload to the system clipboard for easy configuration in agent clients.

**Sources:** [src/plugin/main.cpp:161-161](), [src/common/idasql_commands.hpp:172-185]()

---

# Page: Remote Server

# Remote Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/idasql.manifest](src/cli/idasql.manifest)
- [src/common/http_server.cpp](src/common/http_server.cpp)
- [src/common/http_server.hpp](src/common/http_server.hpp)
- [src/common/json_utils.hpp](src/common/json_utils.hpp)
- [src/common/mcp_server.cpp](src/common/mcp_server.cpp)
- [src/common/mcp_server.hpp](src/common/mcp_server.hpp)

</details>



## Purpose & Scope

The Remote Server is a dual-protocol interface that allows external tools, scripts, and AI agents to interact with IDA Pro databases over the network. It supports both a standard **HTTP REST API** and the **Model Context Protocol (MCP)**. These protocols enable seamless integration with modern development environments (like Cursor or VS Code) and AI agents (like Claude or GitHub Copilot) without requiring direct IDAPython knowledge.

The server can run within the IDA Pro process via the plugin or in a standalone headless mode via the CLI tool.

**Sources:** [src/common/http_server.hpp:11-21](), [src/common/mcp_server.hpp:11-21]()

---

## Architecture Overview

The Remote Server acts as a bridge between network requests and the IDASQL core engine. It manages request queuing, authentication, and result serialization.

### Server Component Structure

```mermaid
graph TB
    subgraph "IDASQL Server Process (Plugin or CLI)"
        HTTP["IDAHTTPServer<br/>(http_server.cpp)"]
        MCP["IDAMCPServer<br/>(mcp_server.cpp)"]
        
        subgraph "Request Management"
            QUEUE["Command Queue<br/>(MCPPendingCommand)"]
            EXEC["Statement Executor<br/>(HTTPStatementExecutor)"]
        end

        subgraph "Core Engine"
            QE["QueryEngine<br/>(src/common/query_engine.hpp)"]
            VTABLES["Virtual Tables<br/>(libxsql)"]
        end
    end
    
    subgraph "External Clients"
        WEB["Web Browser / Curl<br/>(REST)"]
        CLAUDE["Claude Desktop<br/>(MCP)"]
        COPILOT["GitHub Copilot<br/>(MCP/REST)"]
    end
    
    WEB -->|"HTTP/JSON"| HTTP
    CLAUDE -->|"SSE/JSON-RPC"| MCP
    COPILOT -->|"HTTP/JSON"| HTTP
    
    HTTP --> EXEC
    MCP --> QUEUE
    EXEC --> QE
    QUEUE --> QE
    QE --> VTABLES
```

**Diagram: Remote Server Architecture**

The server architecture distinguishes between the transport layer (HTTP/MCP) and the execution layer. Requests are typically serialized to ensure thread safety with IDA's non-concurrency-safe database handles [src/common/http_server.cpp:97-99]().

**Sources:** [src/common/http_server.cpp:74-103](), [src/common/mcp_server.cpp:33-38](), [src/common/mcp_server.hpp:37-48]()

---

## HTTP REST API

The HTTP server provides a RESTful interface for executing SQL queries and checking server status. It uses `cpp-httplib` via `libxsql` for transport.

### Endpoints

| Method | Endpoint | Description |
|:-------|:---------|:------------|
| `GET`  | `/`      | Welcome message and version info [src/common/http_server.cpp:22]() |
| `GET`  | `/help`  | API documentation and usage examples [src/common/http_server.cpp:23]() |
| `POST` | `/query` | Execute raw SQL (Body: raw SQL text) [src/common/http_server.cpp:24]() |
| `GET`  | `/status`| Server health and runtime settings [src/common/http_server.cpp:25]() |
| `POST` | `/shutdown`| Stop the server remotely [src/common/http_server.cpp:26]() |

### Response Serialization

Results are returned in a JSON envelope. The server handles complex data types and ensures valid UTF-8 output, escaping non-printable characters [src/common/json_utils.hpp:120-178]().

**JSON Envelope Structure:**
```json
{
  "success": true, 
  "statement_count": 1, 
  "results": [
     {
       "statement_index": 0, 
       "success": true, 
       "columns": ["name", "address"], 
       "rows": [["main", "0x401000"]],
       "row_count": 1, 
       "elapsed_ms": 5
     }
   ],
   "row_count_total": 1, 
   "elapsed_ms_total": 5
}
```
**Sources:** [src/common/http_server.cpp:32-36](), [src/common/json_utils.hpp:199-218]()

---

## Model Context Protocol (MCP) Server

The MCP server implements the Model Context Protocol, allowing AI agents to discover IDASQL as a "tool" they can call. It uses `fastmcpp` for the protocol implementation and Server-Sent Events (SSE) for transport [src/common/mcp_server.cpp:12-13]().

### Tool Definition: `idasql_query`

The primary tool exposed to agents is `idasql_query`. It accepts a `query` string parameter [src/common/mcp_server.cpp:152-164]().

*   **Input Schema:** An object with a `query` property (string) [src/common/mcp_server.cpp:138-147]().
*   **Output:** Text content containing the formatted query results or an error message [src/common/mcp_server.cpp:190-195]().

### Request Queuing & Threading

Because AI agents and MCP clients often operate on background threads, `IDAMCPServer` implements a thread-safe command queue [src/common/mcp_server.hpp:127-129]().

```mermaid
sequenceDiagram
    participant Agent as "AI Agent (MCP Client)"
    participant MCP as "IDAMCPServer (Worker Thread)"
    participant Queue as "pending_commands_"
    participant Main as "IDA Main Thread"

    Agent->>MCP: Call idasql_query(sql)
    MCP->>Queue: push_back(MCPPendingCommand)
    MCP->>MCP: wait_for(done_cv)
    
    Main->>Queue: pop_front()
    Main->>Main: Execute SQL via QueryCallback
    Main->>Queue: Set result + notify_one()
    
    MCP-->>Agent: Return tool result (JSON)
```

**Diagram: MCP Request Flow and Thread Synchronization**

The server respects `runtime_settings` for `max_queue` limits and `queue_admission_timeout_ms` to prevent the IDA process from becoming unresponsive under heavy agent load [src/common/mcp_server.cpp:57-67]().

**Sources:** [src/common/mcp_server.cpp:45-117](), [src/common/mcp_server.hpp:37-48]()

---

## Authentication & Security

### Token-Based Authentication

Both HTTP and MCP servers support token-based authentication. If a token is provided during `start()`, all incoming requests must include it in the `Authorization` header (for HTTP) or protocol metadata [src/common/http_server.cpp:100]().

### Binding & Access Control

*   **Bind Address:** Defaults to `127.0.0.1` (localhost) for security [src/common/http_server.cpp:79]().
*   **Serialization:** Requests can be serialized (`serialize_requests = true`) to prevent concurrent access to the database handle when not using the main thread queue [src/common/http_server.cpp:99]().

**Sources:** [src/common/http_server.cpp:88-103](), [src/common/mcp_server.hpp:74-75]()

---

## Integration with External Tools

### CLI Server Modes

The `idasql` CLI can be used to launch these servers headlessly:

```bash
# Start HTTP REST server
idasql --http 8080 --auth my-secret-token

# Start MCP server for AI agents
idasql --mcp 9000
```

### Display & Formatting

The server provides helper functions to format connection information for the user, including the URL and instructions on how to stop the server [src/common/http_server.cpp:132-151]().

**Sources:** [src/common/http_server.cpp:132-143](), [src/common/mcp_server.hpp:141-152]()

---

# Page: AI Agent

# AI Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompts/idasql_agent.md](prompts/idasql_agent.md)

</details>



The AI Agent provides a natural language query interface for IDASQL, bridging the gap between conversational intent and structured binary analysis. It translates user questions into SQL queries, executes them against the IDA database via the virtual table system, and explains the results in a conversational format.

This page serves as a high-level overview of the AI agent's architecture and capabilities.

---

## Architecture Overview

The AI Agent system sits between the user interface layer and the SQL execution layer. It leverages `libagents` for LLM provider abstraction and uses an embedded system prompt to provide the model with domain-specific knowledge about IDA Pro and the IDASQL schema.

The following diagram illustrates how the system bridges **Natural Language Space** (user intent) to **Code Entity Space** (SQL tables and IDA structures).

### Agent Translation Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        USER["User Intent<br/>'Find all xrefs to main'"]
        PROMPT["System Prompt<br/>prompts/idasql_agent.md"]
    end
    
    subgraph "Agent Glue (src/common/)"
        SESSION_H["Agent Session Handler<br/>session.cpp"]
        EMBED["Embedded Prompt<br/>idasql_agent_prompt.hpp"]
    end
    
    subgraph "AI Provider (external/libagents)"
        LIBAGENTS["libagents Library"]
        LLM["LLM (Claude/Copilot)"]
    end
    
    subgraph "Code Entity Space (SQL)"
        SQL_Q["Generated SQL<br/>SELECT * FROM xrefs..."]
        IDASQL_S["idasql::Session<br/>src/lib/session.h"]
        VT_XREFS["xrefs Table<br/>src/lib/core/xrefs.h"]
        VT_FUNCS["funcs Table<br/>src/lib/core/funcs.h"]
    end

    USER --> SESSION_H
    PROMPT -- "embedded via script" --> EMBED
    SESSION_H --> EMBED
    SESSION_H --> LIBAGENTS
    LIBAGENTS --> LLM
    LLM -- "returns SQL" --> SESSION_H
    SESSION_H --> IDASQL_S
    IDASQL_S --> VT_XREFS
    IDASQL_S --> VT_FUNCS
```
**Sources:** [README.md:31-38](), [prompts/idasql_agent.md:1-22](), [README.md:311-323]()

---

## Core Capabilities

The AI Agent is designed to handle complex reverse engineering tasks through natural language. It understands the following core concepts:

*   **Address Grounding:** Translates names (e.g., `main`, `DriverEntry`) to `ea_t` using `get_name_ea` logic [prompts/idasql_agent.md:26-34]().
*   **Context Awareness:** Can ingest the current IDA UI state (selections, screen location) via `get_ui_context_json()` [prompts/idasql_agent.md:101-115]().
*   **Decompilation Loop:** Can read pseudocode via `decompile()` and perform mutations (renaming, retyping) by generating `UPDATE` statements for `applied_types` or `ctree_lvars` [prompts/idasql_agent.md:81-98]().
*   **Multi-Database Reasoning:** Orchestrates queries across multiple open databases to compare or transfer annotations [README.md:84-98]().

For detailed configuration of these features, see [Overview & Configuration](#5.1).

---

## Providers & Integration

IDASQL supports multiple LLM backends through a provider-agnostic interface. Users can leverage existing CLI tools for authentication or provide their own API keys.

### Provider Connectivity
```mermaid
graph LR
    subgraph "AI Provider Abstraction"
        direction LR
        P_CLAUDE["Claude Code<br/>(System Auth)"]
        P_COPILOT["GitHub Copilot<br/>(CLI Auth)"]
        P_BYOK["BYOK<br/>(Custom API Key)"]
    end

    subgraph "IDASQL Integration"
        CLI["idasql CLI<br/>src/cli/main.cpp"]
        PLUGIN["idasql_plugin<br/>src/plugin/plugin.cpp"]
        SRV["Remote Server<br/>src/plugin/http_server.cpp"]
    end

    P_CLAUDE --> CLI
    P_COPILOT --> CLI
    P_BYOK --> PLUGIN
    CLI -. "MCP/HTTP" .-> SRV
```

*   **Claude Code:** Deep integration with Claude's tool-calling for autonomous analysis.
*   **GitHub Copilot:** Support for Copilot Extensions and CLI-based reasoning.
*   **BYOK (Bring Your Own Key):** Allows connecting to Anthropic, OpenAI, or local inference servers (Ollama, LM Studio).

For setup instructions for each provider, see [Providers & BYOK](#5.2).

**Sources:** [README.md:126-150](), [README.md:327-361]()

---

## Skill Workflow Pattern

The agent operates through "skills"—predefined sets of capabilities that the LLM can invoke. This is particularly powerful in headless environments where the agent acts as the primary orchestrator.

| Skill Group | Code Entity / Table Focus | Purpose |
| :--- | :--- | :--- |
| **Connect** | `welcome` table | Session bootstrap and routing [README.md:154]() |
| **Disassembly** | `funcs`, `instructions`, `blocks` | Control flow and graph analysis [README.md:155]() |
| **Data** | `strings`, `bytes`, `names` | Data identification and reconstruction [README.md:156]() |
| **Decompiler** | `pseudocode`, `ctree`, `lvars` | C-level reasoning and renaming [README.md:158]() |

To see these skills in action with real-world query translations, see [Example Sessions](#5.3).

---

## Child Pages

*   [Overview & Configuration](#5.1) — Detailed runtime settings, PRAGMA idasql configuration, and agent timeouts.
*   [Providers & BYOK](#5.2) — Technical guide to configuring Claude, Copilot, and custom LLM endpoints.
*   [Example Sessions](#5.3) — A collection of natural language prompts and their corresponding SQL translations for common RE tasks.

---

# Page: Overview & Configuration

# Overview & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/idasql_agent.md](prompts/idasql_agent.md)
- [src/lib/include/idasql/runtime_settings.hpp](src/lib/include/idasql/runtime_settings.hpp)
- [src/lib/src/session.cpp](src/lib/src/session.cpp)

</details>



This page explains the AI agent system in IDASQL, how it translates natural language questions into SQL queries, and how to enable and configure it. For provider-specific configuration (Claude, Copilot, BYOK), see [5.2 Providers & BYOK](). For example conversations and usage patterns, see [5.3 Example Sessions]().

## Purpose & Scope

The AI agent provides a natural language interface to IDA databases. Instead of writing SQL queries manually, users can ask questions in plain English. The agent translates these questions into SQL, executes them against the virtual tables, and explains the results in natural language.

This page covers:
- The role of the agent in the IDASQL ecosystem.
- Architecture and data flow between natural language and SQL execution.
- Build-time and runtime activation.
- Configuration settings, including timeouts and queue management.
- The prompt embedding system.

**Sources:** [prompts/idasql_agent.md:1-21](), [src/lib/include/idasql/runtime_settings.hpp:16-23]()

## What is the AI Agent?

The AI agent is an optional component that performs bidirectional translation:

1.  **Natural Language → SQL**: Translates user questions into executable SQL queries against IDA virtual tables.
2.  **SQL Results → Natural Language**: Interprets query results and provides explanatory summaries.

The agent has access to all virtual tables (e.g., `funcs`, `strings`, `xrefs`, `instructions`, `types`) and understands the IDA data model, including addresses (`ea_t`), basic blocks, and decompilation via Hex-Rays.

**Sources:** [prompts/idasql_agent.md:24-98](), [prompts/idasql_agent.md:128-134]()

### Agent Component Architecture

The following diagram bridges the high-level natural language concepts to the specific code entities responsible for processing them.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQ["User Question<br/>'Find large functions'"]
        Response["Natural Language Explanation"]
    end
    
    subgraph "Code Entity Space: src/common/"
        AGENT_HANDLER["Agent Handler<br/>execute_agent_query()"]
        PROMPT_HPP["idasql_agent_prompt.hpp<br/>Embedded System Prompt"]
    end
    
    subgraph "Code Entity Space: src/lib/"
        SESSION["idasql::Session"]
        ENGINE["idasql::QueryEngine"]
        SETTINGS["idasql::RuntimeSettings"]
    end
    
    subgraph "External Providers (libagents)"
        CLAUDE["ClaudeProvider"]
        BYOK["BYOKProvider"]
    end
    
    UserQ --> AGENT_HANDLER
    AGENT_HANDLER --> PROMPT_HPP
    AGENT_HANDLER --> SETTINGS
    AGENT_HANDLER --> CLAUDE
    AGENT_HANDLER --> BYOK
    
    CLAUDE -- "Generates SQL" --> AGENT_HANDLER
    BYOK -- "Generates SQL" --> AGENT_HANDLER
    
    AGENT_HANDLER --> SESSION
    SESSION --> ENGINE
    ENGINE -- "Execute on IDA" --> Response
    
    Response --> UserQ
```

**Sources:** [src/lib/src/session.cpp:186-193](), [src/lib/include/idasql/runtime_settings.hpp:25-42](), [prompts/idasql_agent.md:3-21]()

## Enabling the AI Agent

The AI agent is **optional** and controlled by a CMake build flag. Both the CLI and plugin support agent mode, but it must be enabled at build time.

### Build-Time Configuration

The agent is enabled via the `IDASQL_WITH_AI_AGENT` CMake option. When enabled, the build system performs these steps:

1.  **Dependency Resolution**: Verifies the `external/libagents` submodule.
2.  **Prompt Generation**: Runs `scripts/embed_prompt.py` to convert `prompts/idasql_agent.md` into the C++ header `src/common/idasql_agent_prompt.hpp`.
3.  **Target Linking**: Links the agent handler and provider abstractions into the `idasql` CLI and plugin binaries.

**Sources:** [prompts/idasql_agent.md:137-148]()

### Runtime Activation

After building with agent support, activation varies by interface:

*   **CLI**: Use the `-i --agent` flags for an interactive session or `--prompt "..."` for a one-shot query.
*   **IDA Plugin**: Agent mode is toggled via `.agent` dot commands within the IDASQL command line.

**Sources:** [prompts/idasql_agent.md:152-177]()

## Runtime Configuration & Settings

IDASQL manages execution parameters through the `RuntimeSettings` class, which handles timeouts, queue limits, and feature toggles.

### RuntimeSettings Class

The `RuntimeSettings` class [src/lib/include/idasql/runtime_settings.hpp:25-30]() provides a thread-safe singleton for managing the engine's behavior.

| Setting | Code Symbol | Default | Description |
| :--- | :--- | :--- | :--- |
| Query Timeout | `query_timeout_ms_` | 60,000ms | Max time for a single SQL execution. |
| Queue Timeout | `queue_admission_timeout_ms_` | 120,000ms | Max time a query can wait in the execution queue. |
| Max Queue | `max_queue_` | 64 | Maximum number of concurrent/queued requests. |
| IDA Python | `enable_idapython_` | `false` | Whether the `idapython_snippet` SQL function is enabled. |

**Sources:** [src/lib/include/idasql/runtime_settings.hpp:16-23](), [src/lib/include/idasql/runtime_settings.hpp:69-105]()

### PRAGMA idasql Settings

Users can modify these settings at runtime using SQL `PRAGMA` statements or dot commands. The engine maps these to `RuntimeSettings` method calls like `set_query_timeout_ms()` [src/lib/include/idasql/runtime_settings.hpp:69-76]().

```sql
-- Example PRAGMA usage
PRAGMA idasql_query_timeout = 30000;
PRAGMA idasql_enable_idapython = 1;
```

### PinConfig & Autostart

In the IDA Plugin, the agent and server settings can be "pinned" to the IDB using the `PinConfig` mechanism. This stores configuration in IDA `netnodes`, allowing the IDASQL server or agent to autostart when the database is opened.

**Sources:** [prompts/idasql_agent.md:101-118]()

## Prompt System

The agent's intelligence is grounded in a system prompt that describes the IDA environment.

### Prompt Embedding Data Flow

```mermaid
graph LR
    subgraph "Build Time"
        MD["prompts/idasql_agent.md"]
        PY["scripts/embed_prompt.py"]
        HPP["src/common/idasql_agent_prompt.hpp"]
    end

    subgraph "Runtime: Session::open()"
        SESSION["Session::open()"]
        ENGINE["QueryEngine"]
        VTABLES["Virtual Tables"]
    end

    MD -- "Processed by" --> PY
    PY -- "Generates" --> HPP
    HPP -- "Included in" --> SESSION
    SESSION -- "Registers" --> ENGINE
    ENGINE -- "Exposes" --> VTABLES
```

**Sources:** [src/lib/src/session.cpp:83-158](), [src/lib/src/session.cpp:186-193]()

The prompt in `prompts/idasql_agent.md` defines how the agent should handle:
*   **Addresses**: Resolving names to `ea_t` using `get_name_ea` [prompts/idasql_agent.md:26-33]().
*   **Decompilation**: Using the `decompile(addr)` function as the primary read surface [prompts/idasql_agent.md:87-92]().
*   **UI Context**: Using `get_ui_context_json()` to understand what the user is looking at in the IDA GUI [prompts/idasql_agent.md:101-118]().

### Database Orientation

When a session starts, the agent is instructed to use the `welcome` table to identify the binary (MD5, SHA256, filename) and the `idasql_version` to ensure compatibility.

**Sources:** [prompts/idasql_agent.md:128-134](), [src/lib/src/session.cpp:165-184]()

---
**Sources:**
- `prompts/idasql_agent.md`
- `src/lib/src/session.cpp`
- `src/lib/include/idasql/runtime_settings.hpp`

---

# Page: Providers & BYOK

# Providers & BYOK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/idasql_agent.md](prompts/idasql_agent.md)
- [src/cli/idasql.manifest](src/cli/idasql.manifest)
- [src/common/json_utils.hpp](src/common/json_utils.hpp)
- [src/common/mcp_server.cpp](src/common/mcp_server.cpp)
- [src/common/mcp_server.hpp](src/common/mcp_server.hpp)

</details>



This page documents the LLM provider system, Model Context Protocol (MCP) integration, and Bring Your Own Key (BYOK) configuration for the AI agent. For general agent setup and usage, see [Overview & Configuration](#5.1).

## Purpose and Scope

The AI agent in IDASQL supports multiple LLM providers through an abstraction layer. This page covers:

- Built-in provider authentication (Claude Code, GitHub Copilot).
- Direct API access via BYOK mode.
- Local model integration (Ollama, LM Studio, vLLM).
- **Model Context Protocol (MCP)** server implementation for external AI agents (e.g., Claude Desktop, Cursor).
- Thread-safe command queuing and execution patterns.

## Provider Architecture

IDASQL supports two primary interaction patterns: the internal agent (using `libagents`) and external agents connecting via MCP.

### Internal Agent Flow
The internal agent handles natural language queries within the IDA session. It supports CLI-based authentication (default) and BYOK mode (direct API access).

```mermaid
graph TB
    subgraph "IDASQL Components"
        Agent["AI Agent System<br/>src/common/"]
        Session["idasql::Session"]
    end
    
    subgraph "libagents Abstraction"
        LibAgents["libagents Core"]
        ProviderMgr["Provider Manager"]
    end
    
    subgraph "Authentication Modes"
        CLI_Mode["CLI Mode<br/>(claude / copilot)"]
        BYOK_Mode["BYOK Mode<br/>(Direct API / Local)"]
    end
    
    Agent --> LibAgents
    Session --> Agent
    
    LibAgents --> ProviderMgr
    ProviderMgr -.-> CLI_Mode
    ProviderMgr -.-> BYOK_Mode
    
    subgraph "Configuration"
        Settings["~/.idasql/agent_settings.json"]
    end
    
    Agent -.persists.-> Settings
```

**Sources:** [prompts/idasql_agent.md:137-140](), [README.md:326-331]()

## Model Context Protocol (MCP) Server

IDASQL implements an MCP server that allows external AI agents (like Claude Desktop) to interact with IDA Pro as a "tool". The server is implemented in `IDAMCPServer` using the `fastmcpp` library [src/common/mcp_server.cpp:33-37]().

### MCP Tools
The server exposes the following tools to the LLM:
- `idasql_query`: Executes a SQL query or script against the IDA database [src/common/mcp_server.cpp:152-155]().
- `get_ui_context_json`: Captures the current IDA UI state (selections, focused widget, address) [prompts/idasql_agent.md:103-109]().

### Threading & Command Queuing
Because IDA's SDK is generally not thread-safe for database mutations, the MCP server uses a command queue pattern [src/common/mcp_server.hpp:15-16]().

1. **Request Admission**: When an LLM calls a tool, `IDAMCPServer::queue_and_wait` adds an `MCPPendingCommand` to the internal `pending_commands_` deque [src/common/mcp_server.cpp:45-63]().
2. **Main Thread Processing**: 
   - In **CLI mode**, the main thread calls `run_until_stopped()`, which polls the queue [src/common/mcp_server.hpp:78-81]().
   - In **Plugin mode**, callbacks are typically executed via an `execute_sync()` wrapper [src/common/mcp_server.hpp:20-21]().
3. **Timeouts**: Requests are subject to `PRAGMA idasql.queue_admission_timeout_ms` to prevent the LLM from hanging if IDA is busy [src/common/mcp_server.cpp:67-102]().

```mermaid
sequenceDiagram
    participant LLM as "External LLM (Claude)"
    participant MCP as "IDAMCPServer (Worker Thread)"
    participant Queue as "pending_commands_"
    participant Main as "IDA Main Thread"
    
    LLM->>MCP: Call tool 'idasql_query'
    MCP->>Queue: push(MCPPendingCommand)
    MCP->>MCP: Wait on condition_variable (done_cv)
    Main->>Queue: pop()
    Main->>Main: Execute SQL (query_cb_)
    Main->>Queue: Set result & completed=true
    Main->>MCP: notify_one(done_cv)
    MCP-->>LLM: JSON Tool Response
```

**Sources:** [src/common/mcp_server.cpp:45-117](), [src/common/mcp_server.hpp:37-48]()

## Bring Your Own Key (BYOK)

BYOK mode enables direct communication with LLM APIs, bypassing CLI tools.

### Configuration Parameters

| Command | Description | Example |
|---------|-------------|---------|
| `.agent byok type` | API type: `anthropic`, `openai`, `azure` | `.agent byok type anthropic` |
| `.agent byok key` | API key or authentication token | `.agent byok key sk-ant-...` |
| `.agent byok model` | Model identifier | `.agent byok model claude-3-5-sonnet` |
| `.agent byok endpoint` | Custom API endpoint (for local/enterprise) | `.agent byok endpoint http://localhost:11434/v1` |

### Local Model Integration (Ollama / vLLM)
To use local models, configure the agent to use the `openai` type and point the endpoint to your local server:

```sql
.agent provider copilot
.agent byok enable
.agent byok type openai
.agent byok endpoint http://localhost:11434/v1
.agent byok model llama3
```

**Sources:** [README.md:342-361]()

## Skill Workflow Patterns

The AI agent is designed to follow specific "skills" or patterns when interacting with the database:

### 1. The Context-First Pattern
Before performing analysis, the agent is instructed to query the `welcome` table for database metadata and `get_ui_context_json()` for the user's current focus [prompts/idasql_agent.md:103-134]().

### 2. The Mutation Loop (Decompiler)
For renaming variables or applying types, the agent uses a loop:
1. `SELECT decompile(ea)` to see current code [prompts/idasql_agent.md:87-92]().
2. `UPDATE ctree_lvars` or `UPDATE applied_types` to modify the database [prompts/idasql_agent.md:37-39]().
3. Re-decompile to verify the change.

### 3. Address Grounding
All addresses in SQL output are treated as `ea_t` (unsigned 64-bit integers). The agent is trained to resolve symbols using `get_name_ea` and format output using `printf('0x%X', address)` for human readability [prompts/idasql_agent.md:26-33]().

## Security & Persistence

### Configuration Persistence
Settings are persisted in `~/.idasql/agent_settings.json` [README.md:363](). This includes the `byok_key`, which is stored in plaintext. It is recommended to restrict file permissions (`chmod 600`).

### Data Flow Security
- **CLI Mode**: Authentication is handled by the `claude` or `gh` binaries; IDASQL never sees your credentials.
- **Local Mode**: When using Ollama/vLLM, no data leaves the local machine [README.md:352-361]().
- **JSON Serialization**: The system uses `json_utils.hpp` to safely escape binary data and non-UTF8 strings from IDA (e.g., in `bytes` or `strings` tables) before sending them to the LLM [src/common/json_utils.hpp:120-178]().

**Sources:** [src/common/json_utils.hpp:9-10](), [README.md:263]()

---

# Page: Example Sessions

# Example Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/idasql_agent.md](prompts/idasql_agent.md)
- [src/lib/src/decompiler.cpp](src/lib/src/decompiler.cpp)

</details>



This page provides real-world examples of AI agent sessions within IDASQL. It covers natural language query translation, multi-database analysis, and the mutation loop pattern for modifying IDA databases through the decompiler.

For configuration details, see [Overview & Configuration](5.1). For provider setup, see [Providers & BYOK](5.2).

---

## Skill Workflow Pattern

The IDASQL agent uses a "Skill Workflow" pattern where the LLM identifies the appropriate SQL tool or function based on the user's intent. The following diagram bridges the Natural Language space to the specific C++ entities that facilitate these workflows.

### Agent Workflow Architecture

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant Agent as "idasql::agent_context<br/>(src/common/agent.hpp)"
    participant Provider as "libagents::provider<br/>(Claude/Copilot)"
    participant Session as "idasql::Session<br/>(src/lib/include/idasql/session.hpp)"
    participant IDA as "IDA Pro / Hex-Rays<br/>(src/lib/src/decompiler.cpp)"

    User->>Agent: "Rename v1 to 'buffer' in main"
    Agent->>Provider: Request SQL Translation
    Note over Provider: Identifies Mutation Loop Skill
    Provider-->>Agent: UPDATE ctree_lvars SET name='buffer'...
    Agent->>Session: execute_query()
    Session->>IDA: idasql::decompiler::rename_lvar()
    IDA->>IDA: mark_cfunc_dirty()
    IDA-->>Session: Success
    Session-->>Agent: Row count: 1
    Agent->>Provider: Format Result
    Provider-->>Agent: "Renamed v1 to 'buffer' in main."
    Agent-->>User: "Renamed v1 to 'buffer' in main."
```

**Sources:** [src/common/agent.hpp:10-50](), [src/lib/include/idasql/session.hpp:20-60](), [src/lib/src/decompiler.cpp:205-211]()

---

## Multi-Database Analysis

The agent can operate across multiple open databases or perform comparative analysis when running in server mode.

### Example: Identifying Shared Logic
**User Query:**
> "Find functions with the same MD5 hash across the current database and the exported symbols."

**Agent Response Process:**
1. **Query Translation**: The agent utilizes the `welcome` table to identify the current binary and joins it with analysis results.
2. **SQL Execution**:
```sql
SELECT f.name, f.size 
FROM funcs f
JOIN welcome w ON f.name IS NOT NULL
WHERE w.md5 = (SELECT md5 FROM welcome LIMIT 1);
```

**Sources:** [prompts/idasql_agent.md:128-135]()

---

## The Mutation Loop: Decompiler Modifications

One of the most powerful features of the IDASQL agent is the ability to modify the IDA database through SQL `UPDATE` and `INSERT` statements. This is primarily used for renaming variables, setting types, and adding comments.

### Example: Renaming Local Variables and Setting Types

**User Query:**
> "In the function 'sub_401000', rename the first argument to 'input_ptr' and set its type to 'char *'."

**Agent Translation:**
The agent generates two mutations targeting the `ctree_lvars` and `applied_types` virtual surfaces.

```sql
-- Step 1: Rename the local variable
UPDATE ctree_lvars 
SET name = 'input_ptr' 
WHERE func_addr = 'sub_401000' AND name = 'a1';

-- Step 2: Apply the type declaration
UPDATE applied_types
SET decl = 'char *input_ptr'
WHERE address = 'sub_401000';
```

### Implementation Detail: `mark_cfunc_dirty`
When these SQL commands execute, the `idasql::decompiler` namespace calls `mark_cfunc_dirty` to ensure the Hex-Rays cache is invalidated and the UI reflects the changes.

**Sources:** [prompts/idasql_agent.md:37-41](), [src/lib/src/decompiler.cpp:205-211]()

---

## UI Context Awareness

The agent can "see" what the user is looking at in the IDA GUI using `get_ui_context_json()`.

### Example: Explaining Current View
**User Query:**
> "What is this function doing?"

**Agent Workflow:**
1. **Context Capture**: Calls `get_ui_context_json()`.
2. **Data Retrieval**: If the user is at `0x401050`, the agent retrieves the function name and decompilation.
3. **SQL Execution**:
```sql
SELECT decompile(0x401050);
```
4. **Analysis**: The agent explains the logic based on the returned pseudocode.

### UI Context Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["'this function'"]
        NL2["'what am I looking at?'"]
    end

    subgraph "Code Entity Space"
        UI["get_ui_context_json()<br/>(prompts/idasql_agent.md)"]
        DC["decompile(ea)<br/>(src/lib/src/decompiler.cpp)"]
        VT["pseudocode table<br/>(src/lib/src/decompiler.cpp)"]
    end

    NL --> UI
    NL2 --> UI
    UI --> DC
    UI --> VT
```

**Sources:** [prompts/idasql_agent.md:101-127](), [src/lib/src/decompiler.cpp:87-98]()

---

## Comprehensive String Reference Session

This session demonstrates a complex join across `strings`, `xrefs`, and `funcs`.

**User Query:**
> "List all strings used in 'main' and their addresses in a table."

**Agent Generated SQL:**
```sql
SELECT s.ea AS string_addr, x.frm AS ref_addr, s.str 
FROM strings s
JOIN xrefs x ON s.ea = x.to
JOIN funcs f ON x.frm >= f.start_ea AND x.frm < f.end_ea
WHERE f.name = 'main'
ORDER BY x.frm;
```

**Response Table:**

| String Address | Reference Address | String Content |
|----------------|-------------------|----------------|
| 0x140017410    | 0x140001064       | `--pause`      |
| 0x140017418    | 0x1400010B2       | `-monoff`      |
| 0x140017420    | 0x1400010DA       | `-hibernate`   |

**Sources:** [prompts/idasql_agent.md:53-59](), [prompts/idasql_agent.md:68-88]()

---

## Troubleshooting Sessions

### Handling Missing Context
If a user asks about "this function" while using the CLI, the agent identifies the lack of UI context.

**Agent Response:**
> "I cannot determine 'this function' because I am running in CLI mode. Please provide a function name or address, or use the IDASQL plugin within the IDA GUI."

### Handling Decompiler Failures
If `decompile()` fails, the agent inspects the `hexrays_failure_t` description.

**Sources:** [src/lib/src/decompiler.cpp:40-46](), [prompts/idasql_agent.md:120-127]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/example_basic.cpp](examples/example_basic.cpp)
- [examples/example_custom_vtable.cpp](examples/example_custom_vtable.cpp)
- [examples/example_grep_entities.cpp](examples/example_grep_entities.cpp)
- [examples/example_plugin_style.cpp](examples/example_plugin_style.cpp)
- [src/lib/include/idasql/idasql.hpp](src/lib/include/idasql/idasql.hpp)

</details>



This page provides a comprehensive collection of practical examples demonstrating IDASQL capabilities. Examples cover basic database operations, function analysis, string analysis, instruction patterns, decompiler integration, and custom virtual tables. Each example references specific files and line numbers in the repository.

For configuration of AI agent features, see [AI Agent](#5). For detailed reference of available SQL tables and functions, see [SQL Tables & Functions](#8.1). For CLI command-line options, see [Command-Line Options](#8.2).

## Overview of Example Programs

The repository includes standalone example programs in [examples/](). These programs demonstrate specific IDASQL features using the header-only library interface. All examples are defined and linked using a helper function in the build system [examples/CMakeLists.txt:35-63]().

```mermaid
graph TB
    subgraph "Example Programs [examples/]"
        BASIC["example_basic.cpp<br/>Database Connection & Simple Queries"]
        FUNCS["example_functions.cpp<br/>Function Analysis & Metrics"]
        STRINGS["example_strings.cpp<br/>String Search & References"]
        INSTRS["example_instructions.cpp<br/>Disassembly & Patterns"]
        DECOMP["example_decompiler.cpp<br/>Pseudocode & Hex-Rays"]
        CUSTOM["example_custom_vtable.cpp<br/>Custom Virtual Tables"]
        PLUGIN["example_plugin_style.cpp<br/>Plugin-Style Integration"]
        GREP1["example_grep_search.cpp<br/>Search Logic"]
        GREP2["example_grep_entities.cpp<br/>Grep Table Composability"]
    end
    
    subgraph "Core Library [src/lib/include/idasql/]"
        SESSION["idasql::Session"]
        QE["idasql::QueryEngine"]
        VTABLES["Virtual Table Registration"]
    end
    
    subgraph "Features Demonstrated"
        CONN["Connection Management"]
        EXEC["Query Execution"]
        ITER["Result Iteration"]
        HEXRAYS["Hex-Rays Integration"]
        EXTEND["Extensibility"]
    end
    
    BASIC --> SESSION
    BASIC --> CONN
    BASIC --> EXEC
    
    FUNCS --> QE
    STRINGS --> QE
    INSTRS --> QE
    
    DECOMP --> SESSION
    DECOMP --> HEXRAYS
    
    CUSTOM --> VTABLES
    CUSTOM --> EXTEND
    
    PLUGIN --> QE
    
    GREP2 --> SESSION
    
    SESSION --> QE
```

**Sources**: [examples/CMakeLists.txt:35-63](), [examples/CMakeLists.txt:66-76](), [examples/example_basic.cpp:9-23]()

## Usage Domains

IDASQL capabilities are organized into several analysis domains, each covered by detailed child pages.

### Basic Database Operations
Covers the fundamentals of the three-tier API design (free functions, `QueryEngine`, and `Session`). It demonstrates opening databases in standalone mode versus using the current IDA instance.
For details, see [Basic Database Operations](#6.1).

**Sources**: [examples/example_basic.cpp:35-54](), [examples/example_plugin_style.cpp:28-84]()

### Function Analysis
Demonstrates querying the `funcs`, `blocks`, and `call_graph` tables to extract metrics like function size, complexity, and caller/callee relationships.
For details, see [Function Analysis](#6.2).

**Sources**: [examples/example_basic.cpp:71-92](), [examples/example_plugin_style.cpp:36-40]()

### String Analysis
Focuses on the `strings` table and its relationship with `xrefs`. Examples include searching for sensitive strings (URLs, paths) and identifying the functions that reference them.
For details, see [String Analysis](#6.3).

**Sources**: [examples/example_strings.cpp](), [examples/example_plugin_style.cpp:64-68]()

### Instruction Analysis
Explains how to use the `instructions` and `instruction_operands` tables to perform pattern matching on disassembly, analyze mnemonic distribution, and use the `disasm()` SQL functions.
For details, see [Instruction Analysis](#6.4).

**Sources**: [examples/example_instructions.cpp]()

### Decompiler Integration
Covers working with the Hex-Rays decompiler through the `pseudocode`, `ctree`, and `ctree_lvars` tables. This includes the "mutation loop" pattern for programmatically renaming variables.
For details, see [Decompiler Integration](#6.5).

**Sources**: [examples/example_decompiler.cpp:8-19]()

### Custom Virtual Tables
Demonstrates the extensibility of IDASQL by creating user-defined virtual tables. It uses the `VTableBuilder` fluent API to expose custom data sources to the SQL engine.
For details, see [Custom Virtual Tables](#6.6).

**Sources**: [examples/example_custom_vtable.cpp:38-65]()

## System Integration Diagram

This diagram bridges the Natural Language space (User/Agent intent) to the Code Entity space (IDASQL classes and tables).

```mermaid
graph LR
    subgraph "Natural Language Space"
        USER["User/AI Agent"]
        INTENT["'Find large functions'"]
    end

    subgraph "Code Entity Space"
        SESS["idasql::Session"]
        QE["idasql::QueryEngine"]
        XSQL["xsql::Database"]
        
        subgraph "Virtual Tables"
            T_FUNCS["funcs table"]
            T_GREP["grep table"]
        end
        
        subgraph "IDA SDK"
            SDK_F["get_func_qty()"]
            SDK_N["get_func_name()"]
        end
    end

    USER -- "SQL Query" --> SESS
    SESS -- "Manages" --> QE
    QE -- "Wraps" --> XSQL
    XSQL -- "Queries" --> T_FUNCS
    T_FUNCS -- "Calls" --> SDK_F
    T_FUNCS -- "Calls" --> SDK_N
```

**Sources**: [examples/example_basic.cpp:45-51](), [examples/example_custom_vtable.cpp:90-95](), [examples/example_custom_vtable.cpp:38-65]()

## Initialization Patterns

IDASQL provides different initialization paths depending on whether it is running inside IDA (Plugin) or outside (Standalone/IDALIB).

| Context | Recommended Class | Initialization Method |
| :--- | :--- | :--- |
| **Standalone CLI** | `idasql::Session` | `session.open(path)` [examples/example_basic.cpp:48]() |
| **IDA Plugin** | `idasql::QueryEngine` | Automatic / Free functions [examples/example_plugin_style.cpp:36-44]() |
| **Custom Tool** | `idasql::Session` | `init_library()` + `session.open()` [examples/example_basic.cpp:39-48]() |

### The Grep Table Pattern
The `grep` table provides a high-level, composable interface for searching entities (functions, names, imports) that bridges the gap between raw address lookups and natural language search [examples/example_grep_entities.cpp:9-16]().

```cpp
// Example of Grep table usage for entity discovery
auto result = session.query(
    "SELECT name, kind, address FROM grep "
    "WHERE pattern = 'sub%' AND kind = 'function' "
    "LIMIT 10"
);
```

**Sources**: [examples/example_grep_entities.cpp:48-54](), [examples/example_grep_entities.cpp:71-77]()

## Example Program Reference

| Target Name | Source File | Primary Purpose |
| :--- | :--- | :--- |
| `example_basic` | [examples/example_basic.cpp]() | Basic `Session` usage and scalar queries. |
| `example_plugin_style` | [examples/example_plugin_style.cpp]() | Using `QueryEngine` and free functions as if in a plugin. |
| `example_custom_vtable` | [examples/example_custom_vtable.cpp]() | Implementing and registering new virtual tables. |
| `example_grep_entities` | [examples/example_grep_entities.cpp]() | Composable entity searching and JOINs with `funcs`. |

**Sources**: [examples/CMakeLists.txt:66-76]()

---

# Page: Basic Database Operations

# Basic Database Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_basic.cpp](examples/example_basic.cpp)
- [examples/example_custom_vtable.cpp](examples/example_custom_vtable.cpp)
- [examples/example_grep_entities.cpp](examples/example_grep_entities.cpp)
- [examples/example_plugin_style.cpp](examples/example_plugin_style.cpp)
- [src/lib/include/idasql/database.hpp](src/lib/include/idasql/database.hpp)
- [src/lib/include/idasql/idasql.hpp](src/lib/include/idasql/idasql.hpp)

</details>



This page covers the fundamental operations for working with IDASQL: opening IDA databases, executing SQL queries, and handling results. These operations form the foundation for all IDASQL usage patterns, whether using the CLI tool, IDA plugin, or integrating IDASQL into custom applications.

For AI-powered natural language queries, see [AI Agent](#5). For remote database access via TCP, see [Remote Server](#4.3). For analysis-specific query patterns, see sections [Function Analysis](#6.2) through [Custom Virtual Tables](#6.6).

## Three-Tier API Design

IDASQL is designed with a three-tier API architecture to accommodate different integration scenarios, reflecting IDA's singleton nature where only one database can be open at a time.

| Tier | Component | Best Use Case | Lifecycle Management |
| :--- | :--- | :--- | :--- |
| **Tier 1** | `QueryEngine` | Plugins, IDAPython scripts, or `idalib` apps where IDA is already initialized. | None. Assumes IDA is ready. |
| **Tier 2** | `Session` | Standalone tools (like `idasql.exe`) that manage the IDA lifecycle. | Manages `open_database` and `close`. |
| **Tier 3** | Free Functions | Quick one-liners and simple scripts. | Uses a lazily initialized global engine. |

**Sources:** [src/lib/include/idasql/database.hpp:11-29]()

### Tier 1: QueryEngine
The `QueryEngine` class is the recommended interface for most use cases where IDA is already initialized. It creates the SQLite environment and registers the virtual tables but does not touch the IDA lifecycle.

```cpp
idasql::QueryEngine qe;
auto result = qe.query("SELECT name, size FROM funcs LIMIT 10");
```
**Sources:** [src/lib/include/idasql/database.hpp:133-150](), [examples/example_plugin_style.cpp:53-55]()

### Tier 2: Session
The `Session` class is a wrapper around `QueryEngine` that adds database lifecycle management. It is used when your application needs to open a specific `.i64` or `.idb` file.

```cpp
idasql::Session session;
if (session.open("database.i64")) {
    auto result = session.query("SELECT COUNT(*) FROM funcs");
}
```
**Sources:** [src/lib/include/idasql/database.hpp:18-22](), [examples/example_basic.cpp:45-51]()

### Tier 3: Free Functions
For the simplest access, `idasql::query()`, `idasql::exec()`, and `idasql::scalar()` are provided. These functions use a global `QueryEngine` instance.

```cpp
auto funcs = idasql::query("SELECT name FROM funcs LIMIT 5");
```
**Sources:** [src/lib/include/idasql/database.hpp:23-26](), [examples/example_plugin_style.cpp:30-44]()

## Opening Databases

In standalone applications using the Tier 2 API, the `Session::open()` method is the entry point. It initializes the database handle within the IDA SDK.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Session as "idasql::Session"
    participant IDA as "IDA SDK (idalib)"
    
    App->>App: init_library()
    App->>Session: open("path.i64")
    Session->>IDA: open_database("path.i64")
    IDA-->>Session: success/fail
    Session->>Session: Initialize QueryEngine
    Session-->>App: bool
```

**Sources:** [examples/example_basic.cpp:39-51](), [src/lib/include/idasql/database.hpp:18-22]()

## Executing Queries

IDASQL provides several methods to execute SQL depending on whether you need the resulting data or just want to perform an action.

### Result Set Queries
The `query()` method returns a `QueryResult` structure. It is the primary way to retrieve data from IDA.

```mermaid
graph LR
    subgraph "Code Entity Space"
        QE["idasql::QueryEngine::query()"]
        QR["idasql::QueryResult"]
        Row["idasql::Row"]
    end

    subgraph "Natural Language Space"
        SQL["'SELECT name FROM funcs'"]
        Res["Table of Names"]
    end

    SQL --> QE
    QE --> QR
    QR --> Row
    Row --> Res
```

**Sources:** [src/lib/include/idasql/database.hpp:166-167](), [src/lib/include/idasql/database.hpp:56-75]()

### Scalar Queries
The `scalar()` method is a convenience function for queries that return a single value (e.g., `COUNT(*)`, `MAX()`, or a single field lookup). It returns a `std::string` directly.

```cpp
std::string count = session.scalar("SELECT COUNT(*) FROM funcs");
```
**Sources:** [src/lib/include/idasql/database.hpp:193-196](), [examples/example_basic.cpp:61-65]()

### Action Queries (No Results)
For operations that modify the database (like updating comments in the `comments_live` table) or for performance-sensitive operations where rows are ignored, use `exec()` or `execute()`.

- `exec(sql)`: Returns an `xsql::Status`.
- `execute(sql)`: Returns a simple `bool` indicating success.

**Sources:** [src/lib/include/idasql/database.hpp:168-177]()

## Handling Results

The `QueryResult` structure contains the metadata and data returned by a query.

### QueryResult Structure

| Member / Method | Type | Description |
| :--- | :--- | :--- |
| `success` | `bool` | True if the SQL was valid and executed without error. |
| `columns` | `std::vector<std::string>` | The names of the columns returned. |
| `rows` | `std::vector<Row>` | The actual data rows. |
| `error` | `std::string` | Contains the error message if `success` is false. |
| `row_count()` | `size_t` | Number of rows in the result set. |
| `scalar()` | `std::string` | Returns the first column of the first row. |

**Sources:** [src/lib/include/idasql/database.hpp:66-85]()

### Iterating over Rows
`QueryResult` supports standard C++ iterators, making it compatible with range-based for loops. Each `Row` acts like a vector of strings.

```cpp
auto result = session.query("SELECT name, size FROM funcs");
if (result.success) {
    for (const auto& row : result) {
        std::cout << "Function: " << row[0] << " Size: " << row[1] << "\n";
    }
}
```
**Sources:** [src/lib/include/idasql/database.hpp:86-90](), [examples/example_basic.cpp:86-89]()

## Data Flow Diagram

The following diagram illustrates how a query flows from the API through the SQLite engine to the IDA SDK via virtual tables.

```mermaid
flowDiagram
    participant User as "User Code"
    participant API as "idasql::QueryEngine"
    participant SQLite as "SQLite (libxsql)"
    participant VTable as "Virtual Table (e.g. funcs)"
    participant SDK as "IDA SDK"

    User->>API: query("SELECT name FROM funcs")
    API->>SQLite: sqlite3_prepare_v2()
    SQLite->>VTable: xBestIndex() / xFilter()
    VTable->>SDK: get_func_qty()
    loop for each row
        SQLite->>VTable: xNext()
        VTable->>SDK: getn_func(i)
        VTable->>SDK: get_func_name()
        VTable-->>SQLite: column data
    end
    SQLite-->>API: sqlite3_step() results
    API-->>User: QueryResult
```

**Sources:** [src/lib/include/idasql/database.hpp:133-150](), [examples/example_custom_vtable.cpp:38-65]()

---

# Page: Function Analysis

# Function Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_functions.cpp](examples/example_functions.cpp)
- [examples/example_grep_search.cpp](examples/example_grep_search.cpp)

</details>



This page demonstrates how to analyze functions in IDA databases using IDASQL's SQL interface. It covers querying function metadata, analyzing call graphs, computing complexity metrics, and identifying patterns in function behavior using the `funcs`, `blocks`, `xrefs`, and `instructions` tables.

For basic database connection and query execution, see [Basic Database Operations](6.1). For analyzing pseudocode and local variables, see [Decompiler Integration](6.5).

## Function Data Model

IDASQL exposes function information through the `funcs` virtual table and related tables that provide context about function behavior and structure.

```mermaid
graph TB
    funcs["funcs table<br/>name, address, size, end_address, flags"]
    xrefs["xrefs table<br/>from_ea, to_ea, type, is_code"]
    instructions["instructions table<br/>address, mnemonic, operands, func_addr"]
    blocks["blocks table<br/>start_ea, end_ea, func_ea, size"]
    
    funcs -->|"address = to_ea"| xrefs
    funcs -->|"address = func_addr"| instructions
    funcs -->|"address = func_ea"| blocks
    
    xrefs -->|"Incoming calls<br/>COUNT incoming"| funcs
    xrefs -->|"Outgoing calls<br/>COUNT outgoing"| funcs
    
    instructions -->|"Instruction patterns<br/>call count, mnemonic distribution"| funcs
    blocks -->|"CFG complexity<br/>basic block count"| funcs
```

**Sources:** [examples/example_functions.cpp:8-16]()

### Core Columns

The `funcs` table provides these columns for each function:

| Column | Type | Description |
|--------|------|-------------|
| `name` | TEXT | Function name (mangled or demangled) |
| `address` | INTEGER | Start address of the function |
| `size` | INTEGER | Size in bytes |
| `end_address` | INTEGER | End address (address + size) |
| `flags` | INTEGER | IDA function flags (bitfield) |

**Sources:** [examples/example_functions.cpp:149-151](), [examples/example_functions.cpp:170-170]()

## Basic Function Queries

### Listing Functions

```sql
-- First 10 functions with formatted addresses
SELECT name, printf('0x%X', address) as addr, size 
FROM funcs 
LIMIT 10;
```

**Sources:** [examples/example_functions.cpp:169-175]()

### Size-Based Filtering

```sql
-- Large functions (over 1KB)
SELECT name, printf('0x%X', address) as addr, size
FROM funcs
WHERE size > 1024
ORDER BY size DESC;
```

**Sources:** [examples/example_functions.cpp:48-58]()

### Function Size Distribution

The following query categorizes functions by size ranges to understand the distribution of function complexity. This is useful for initial binary assessment.

```sql
SELECT
  CASE
    WHEN size < 16 THEN '1. tiny (<16)'
    WHEN size < 64 THEN '2. small (16-64)'
    WHEN size < 256 THEN '3. medium (64-256)'
    WHEN size < 1024 THEN '4. large (256-1K)'
    ELSE '5. huge (>1K)'
  END as category,
  COUNT(*) as count,
  SUM(size) as total_bytes
FROM funcs 
GROUP BY category
ORDER BY category;
```

**Sources:** [examples/example_functions.cpp:47-61]()

## Call Graph Analysis

Call graph analysis identifies relationships between functions by examining cross-references. The `xrefs` table records both incoming and outgoing references.

```mermaid
graph LR
    subgraph "Query Pattern"
        SQL["SELECT f.name, COUNT(*)<br/>FROM funcs f<br/>JOIN xrefs x"]
        VTable["xrefs virtual table<br/>libxsql"]
        IDA["IDA SDK<br/>get_first_cref_from<br/>get_next_cref_from"]
    end
    
    subgraph "Analysis Types"
        Incoming["Incoming xrefs<br/>WHERE x.to_ea = f.address<br/>Most called functions"]
        Outgoing["Outgoing xrefs<br/>WHERE x.from_ea IN func<br/>Functions making most calls"]
    end
    
    SQL --> VTable
    VTable --> IDA
    SQL --> Incoming
    SQL --> Outgoing
```

**Sources:** [examples/example_functions.cpp:80-88](), [examples/example_functions.cpp:100-108]()

### Most Called Functions

This query identifies functions with the most incoming calls, useful for finding utility functions or potential hooking targets:

```sql
-- Top 10 most called functions
SELECT f.name, COUNT(*) as callers
FROM funcs f
JOIN xrefs x ON f.address = x.to_ea
WHERE x.is_code = 1
GROUP BY f.address
ORDER BY callers DESC 
LIMIT 10;
```

The `x.is_code = 1` filter ensures only code-to-code references are counted, excluding data references.

**Sources:** [examples/example_functions.cpp:80-88]()

### Functions Making Most Calls

This analysis counts outgoing calls by examining the `instructions` table for `call` mnemonics within the function's scope:

```sql
-- Functions making most calls (outgoing)
SELECT f.name as name, COUNT(*) as calls
FROM instructions i
JOIN funcs f ON i.func_addr = f.address
WHERE i.mnemonic = 'call'
GROUP BY i.func_addr, f.name
ORDER BY calls DESC
LIMIT 10;
```

**Sources:** [examples/example_functions.cpp:100-108]()

### Orphan Functions

Orphan functions have no incoming code references, which may indicate entry points (like `main` or exports), unused code, or indirect dispatch targets:

```sql
-- Functions with no incoming calls
SELECT f.name, printf('0x%X', f.address) as addr 
FROM funcs f
WHERE NOT EXISTS (
  SELECT 1 FROM xrefs x 
  WHERE x.to_ea = f.address AND x.is_code = 1
)
LIMIT 10;
```

**Sources:** [examples/example_functions.cpp:169-176]()

### Leaf Functions

Leaf functions make no calls to other functions. They are terminal nodes in the call graph:

```sql
-- Leaf functions (no outgoing calls)
SELECT f.name, f.size 
FROM funcs f
WHERE NOT EXISTS (
  SELECT 1 FROM instructions i
  WHERE i.func_addr = f.address AND i.mnemonic = 'call'
)
ORDER BY f.size DESC 
LIMIT 10;
```

**Sources:** [examples/example_functions.cpp:148-157]()

## Complexity Metrics

Function complexity can be measured through multiple dimensions: basic block count, instruction count, and control flow patterns.

```mermaid
graph TB
    subgraph "Complexity Dimensions"
        BBCount["Basic Block Count<br/>FROM blocks<br/>GROUP BY func_ea"]
        InsnCount["Instruction Count<br/>FROM instructions<br/>GROUP BY func_addr"]
        ControlFlow["CFG Structure<br/>JOIN funcs ON address"]
    end
    
    subgraph "Analysis Results"
        Complex["Most Complex<br/>ORDER BY blocks DESC"]
        Simple["Simplest<br/>ORDER BY blocks ASC"]
    end
    
    BBCount --> Complex
    InsnCount --> Complex
    BBCount --> Simple
```

**Sources:** [examples/example_functions.cpp:120-129]()

### Basic Block Count

The `blocks` table exposes basic blocks from IDA's control flow graph. Functions with many blocks are typically more complex:

```sql
-- Top 10 functions by basic block count
SELECT 
  (SELECT name FROM funcs WHERE address = b.func_ea) as name,
  COUNT(*) as blocks,
  SUM(b.size) as total_size
FROM blocks b
GROUP BY b.func_ea
ORDER BY blocks DESC
LIMIT 10;
```

**Sources:** [examples/example_functions.cpp:120-129]()

## Entity Search (Grep)

The `grep` virtual table provides a unified way to search for functions and other entities by name patterns.

```sql
-- Search for functions starting with 'sub_'
SELECT name, kind, address, full_name 
FROM grep 
WHERE pattern = 'sub%' 
ORDER BY name 
LIMIT 5;
```

**Sources:** [examples/example_grep_search.cpp:71-77]()

## Complete Analysis Example

The `examples/example_functions.cpp` file demonstrates a comprehensive function analysis workflow:

1. **Session Setup**: Initializes the IDA library and opens a session [examples/example_functions.cpp:29-39]().
2. **Size Distribution**: Categorizes functions into size buckets [examples/example_functions.cpp:47-61]().
3. **Most Called**: Finds functions with most incoming code references [examples/example_functions.cpp:80-88]().
4. **Most Calls**: Identifies functions making most outgoing calls [examples/example_functions.cpp:100-108]().
5. **Complexity**: Ranks by basic block count using the `blocks` table [examples/example_functions.cpp:120-129]().
6. **Leaf/Orphan Detection**: Identifies terminal and entry nodes in the call graph [examples/example_functions.cpp:148-176]().

**Sources:** [examples/example_functions.cpp:1-184]()

---

# Page: String Analysis

# String Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_strings.cpp](examples/example_strings.cpp)
- [src/lib/src/search_bytes.cpp](src/lib/src/search_bytes.cpp)
- [src/lib/src/search_bytes.hpp](src/lib/src/search_bytes.hpp)

</details>



This page documents how to search and analyze strings in IDA databases using IDASQL's SQL interface. String analysis is a critical reverse engineering technique for identifying functionality, finding encryption keys, discovering command-line arguments, and tracing data flow through binaries.

For general query execution patterns, see [Basic Database Operations](6.1). For analyzing functions that reference strings, see [Function Analysis](6.2). For natural language queries about strings, see [AI Agent Example Sessions](5.3).

## The Strings Virtual Table

IDASQL exposes IDA's string database through the `strings` virtual table, which provides direct SQL access to all recognized strings in the binary.

### Schema

| Column | Type | Description |
|--------|------|-------------|
| `address` | INTEGER | String location in binary address space |
| `content` | TEXT | String value (decoded based on encoding) |
| `length` | INTEGER | String length in bytes |
| `type` | INTEGER | IDA string type identifier (0: ASCII, 1: Unicode, etc.) |

The `strings` table is populated by IDA's string recognition algorithms, which identify ASCII, Unicode, and other string encodings during database creation. The table reflects IDA's current string list at query time.

**Sources:** [examples/example_strings.cpp:47-49](), [examples/example_strings.cpp:61-62]()

### String Data Flow

```mermaid
graph TB
    IDB["IDA Database (.i64)<br/>String List Metadata"]
    API["IDA SDK String APIs<br/>get_strlist_qty()<br/>get_strlist_item()"]
    VT["strings virtual table<br/>libxsql::VTableDef"]
    SQLITE["SQLite Engine"]
    SESSION["idasql::Session"]
    
    IDB --> API
    API --> VT
    VT --> SQLITE
    SQLITE --> SESSION
    
    subgraph "Optimization"
        FILTER["WHERE address = X<br/>WHERE content LIKE '%Y%'"]
    end
    
    FILTER -."Constraint Pushdown" .-> VT
```

**Diagram:** String data access architecture. The `strings` virtual table translates SQL queries into IDA SDK API calls. Constraint pushdown optimizations filter strings at the API layer before returning rows to SQLite.

**Sources:** [examples/example_strings.cpp:35-40](), [examples/example_strings.cpp:47-51]()

## Basic String Queries

### Finding Strings by Pattern

The most common string analysis task is searching for specific content patterns. SQL's `LIKE` operator enables flexible pattern matching.

```sql
-- Find strings containing "error", "fail", or "exception"
SELECT printf('0x%X', address) as addr, content 
FROM strings 
WHERE content LIKE '%error%' 
   OR content LIKE '%fail%' 
   OR content LIKE '%warning%' 
   OR content LIKE '%exception%';

-- Find URL or Path strings
SELECT printf('0x%X', address) as addr, content 
FROM strings 
WHERE content LIKE 'http%' 
   OR content LIKE 'https%' 
   OR content LIKE '%.exe%' 
   OR content LIKE '%.dll%' 
   OR content LIKE 'C:\\%';
```

**Sources:** [examples/example_strings.cpp:80-87](), [examples/example_strings.cpp:100-108]()

### String Statistics and Length Analysis

Analyzing string length distributions helps identify categories of strings (short config keys vs. long messages).

```sql
-- General statistics
SELECT COUNT(*) FROM strings;
SELECT AVG(length) FROM strings;

-- Longest strings (potential error messages or debug info)
SELECT printf('0x%X', address) as addr, length, 
       SUBSTR(content, 1, 60) as preview 
FROM strings 
ORDER BY length DESC 
LIMIT 10;
```

**Sources:** [examples/example_strings.cpp:47-52](), [examples/example_strings.cpp:60-66]()

## String Reference Analysis

Understanding which functions reference which strings reveals program behavior. This requires joining the `strings` table with the `xrefs` (cross-references) and `funcs` tables.

### String-to-Function Relationship

```mermaid
graph LR
    STR["strings table<br/>(address, content)"]
    XREF["xrefs table<br/>(from_ea, to_ea, from_func)"]
    FUNC["funcs table<br/>(address, name)"]
    
    STR -- "address = to_ea" --> XREF
    XREF -- "from_func = address" --> FUNC
    
    subgraph "Logic"
        L1["Find String"]
        L2["Find Code Refs"]
        L3["Resolve Function Name"]
    end
```

**Diagram:** Relationship between strings and code entities. The `from_func` column in the `xrefs` table provides a direct link to the `funcs` table, allowing for efficient resolution of which function uses a specific string literal.

**Sources:** [examples/example_strings.cpp:121-129](), [examples/example_strings.cpp:144-153]()

### Most Referenced Strings

Finding heavily-referenced strings reveals important constants or logging infrastructure.

```sql
-- Strings with most references
SELECT s.content, COUNT(x.from_ea) as refs 
FROM strings s 
LEFT JOIN xrefs x ON s.address = x.to_ea 
GROUP BY s.address 
HAVING refs > 0 
ORDER BY refs DESC 
LIMIT 10;
```

**Sources:** [examples/example_strings.cpp:121-129]()

### Functions Using Most Strings

Identifying functions that reference many strings often reveals UI logic, logging, or command parsers.

```sql
-- Functions using most strings
SELECT f.name as func_name, COUNT(DISTINCT s.address) as str_count 
FROM strings s 
JOIN xrefs x ON s.address = x.to_ea 
JOIN funcs f ON x.from_func = f.address 
WHERE x.from_func != 0 
GROUP BY x.from_func, f.name 
ORDER BY str_count DESC 
LIMIT 10;
```

**Sources:** [examples/example_strings.cpp:144-153]()

## Advanced Patterns

### Format String Discovery

Format strings are high-value targets for vulnerability research and understanding program output.

```sql
-- Find potential format strings
SELECT printf('0x%X', address) as addr, content 
FROM strings 
WHERE content LIKE '%\%s%' ESCAPE '\' 
   OR content LIKE '%\%d%' ESCAPE '\' 
   OR content LIKE '%\%x%' ESCAPE '\' 
   OR content LIKE '%\%p%' ESCAPE '\';
```

**Sources:** [examples/example_strings.cpp:165-173]()

### Binary Pattern Search (`byte_search`)

When strings are not recognized by IDA's standard list (e.g., obfuscated or non-standard encodings), the `byte_search` table can be used to find raw sequences.

| Column | Type | Description |
|--------|------|-------------|
| `address` | INTEGER | Match location |
| `matched_hex` | TEXT | Hexadecimal representation of match |
| `pattern` | TEXT | **[Input]** IDA-style binpat (e.g., "48 8B ? 90") |
| `start_ea` | INTEGER | **[Input]** Search start address |
| `end_ea` | INTEGER | **[Input]** Search end address |

The `byte_search` table uses IDA's `bin_search` engine and supports wildcards.

**Sources:** [src/lib/src/search_bytes.cpp:21-28](), [src/lib/src/search_bytes.cpp:104-105](), [src/lib/src/search_bytes.cpp:208-213]()

## Performance Considerations

### Constraint Pushdown

The `strings` and `byte_search` tables implement constraint pushdown. For `byte_search`, the `pattern` must be provided as an equality constraint (`WHERE pattern = '...'`) to trigger the search generator.

```sql
-- Efficient: Pattern search triggered at API level
SELECT address FROM byte_search 
WHERE pattern = 'E8 ? ? ? ?' 
  AND start_ea = 0x401000 
  AND max_results = 5;
```

**Sources:** [src/lib/src/search_bytes.cpp:135-165](), [src/lib/src/search_bytes.cpp:186]()

### String Table Scans

While `SELECT * FROM strings` is generally fast, joining `strings` with `xrefs` on large binaries can be expensive. Always use `LIMIT` or filter by specific addresses or content patterns to minimize the join space.

**Sources:** [examples/example_strings.cpp:60-66](), [examples/example_strings.cpp:121-129]()

---

# Page: Instruction Analysis

# Instruction Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_instructions.cpp](examples/example_instructions.cpp)
- [src/lib/src/address_resolution.cpp](src/lib/src/address_resolution.cpp)
- [src/lib/src/address_resolution.hpp](src/lib/src/address_resolution.hpp)

</details>



This document describes how to analyze disassembled instructions using IDASQL's SQL interface. It covers querying the `instructions` virtual table to find instruction patterns, analyze mnemonic distributions, detect obfuscation, and examine call targets and control flow.

For higher-level function analysis (size, call graphs, complexity metrics), see [6.2 Function Analysis](). For working with decompiled pseudocode, see [6.5 Decompiler Integration]().

## The Instructions Virtual Table

The `instructions` table provides row-level access to every disassembled instruction in the database. Each row represents a single instruction decoded by IDA's processor module.

| Column | Type | Description |
|--------|------|-------------|
| `address` | INTEGER | Virtual address of the instruction |
| `mnemonic` | TEXT | Instruction mnemonic (e.g., `mov`, `call`, `jmp`) |
| `operand0` | TEXT | First operand as formatted text |
| `operand1` | TEXT | Second operand as formatted text |
| `operand2` | TEXT | Third operand as formatted text |
| `itype` | INTEGER | Processor-specific instruction type code |
| `func_addr` | INTEGER | Address of the containing function (0 if not in a function) |
| `size` | INTEGER | Instruction size in bytes |

The table is populated by calling IDA SDK functions such as `decode_insn`, `get_mnem`, and `print_operand` for each instruction in the database. The `func_addr` field enables efficient filtering by function scope.

**Sources:** [examples/example_instructions.cpp:57-63](), [examples/example_instructions.cpp:163-169]()

## Data Flow Architecture

The following diagram shows how instruction data flows from the IDA database through the virtual table layer to SQL queries. The system resolves addresses using the `resolve_address_value` logic to handle numeric EAs or symbol names.

**Address Resolution and Instruction Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL["'Analyze calls in main'"]
    end

    subgraph "Code Entity Space"
        subgraph "Address Resolution (address_resolution.cpp)"
            RESOLVE["resolve_address_value()"]
            PARSE["parse_numeric_ea_text()"]
            GETNAME["get_name_ea()"]
        end

        subgraph "IDA SDK Layer"
            IDB[(".i64 Database")]
            DECODE["decode_insn()"]
            GETMNEM["get_mnem()"]
        end

        subgraph "IDASQL Core"
            SESS["idasql::Session"]
            VTABLE["instructions VTable"]
        end
    end

    NL --> SESS
    SESS --> RESOLVE
    RESOLVE --> PARSE
    RESOLVE --> GETNAME
    GETNAME --> IDB
    
    SESS --> VTABLE
    VTABLE --> DECODE
    VTABLE --> GETMNEM
    DECODE --> IDB
    GETMNEM --> IDB
```

The `resolve_address_value` function [src/lib/src/address_resolution.cpp:37-93]() is critical for instruction analysis as it allows SQL queries to use symbol names (like `main`) which are converted to `ea_t` via `get_name_ea` [src/lib/src/address_resolution.cpp:76-79]().

**Sources:** [src/lib/src/address_resolution.cpp:16-35](), [src/lib/src/address_resolution.cpp:37-93](), [src/lib/src/address_resolution.hpp:18-31]()

## Common Query Patterns

### Mnemonic Distribution Analysis

Analyzing instruction mnemonic frequency identifies common operations and processor usage patterns. The following example demonstrates how to perform this using the `idasql::Session` API.

```cpp
// Example: Get top 20 mnemonics
auto mnemonics = session.query(
    "SELECT mnemonic, COUNT(*) as count "
    "FROM instructions "
    "GROUP BY mnemonic "
    "ORDER BY count DESC "
    "LIMIT 20"
);
```

**Sources:** [examples/example_instructions.cpp:57-63]()

### Call Target Analysis

Identifying frequently called functions reveals hot paths and library dependencies. The `operand0` column for a `call` mnemonic typically contains the target address or name.

```sql
-- Most common call targets
SELECT operand0, COUNT(*) as count 
FROM instructions 
WHERE mnemonic = 'call' 
GROUP BY operand0 
ORDER BY count DESC 
LIMIT 15;
```

**Sources:** [examples/example_instructions.cpp:78-85]()

### Jump Instruction Patterns

Control flow analysis through jump instruction distribution can be performed using SQL pattern matching:

```sql
-- All jump variants
SELECT mnemonic, COUNT(*) as count 
FROM instructions 
WHERE mnemonic LIKE 'j%' 
GROUP BY mnemonic 
ORDER BY count DESC;
```

**Sources:** [examples/example_instructions.cpp:118-124]()

## Instruction Type (itype) Classification

The `itype` field provides processor-specific instruction classification. Values are defined in the IDA SDK's processor module headers. For x86/x64, specific ranges correspond to instruction families.

```sql
-- Calls and common jumps (x86 itypes)
SELECT itype, mnemonic, COUNT(*) as count 
FROM instructions 
WHERE itype IN (16, 17, 18, 56, 57, 58, 59, 60) 
GROUP BY itype 
ORDER BY count DESC;
```

**Sources:** [examples/example_instructions.cpp:160-169]()

## Obfuscation Detection

Unusual instruction patterns can indicate obfuscation, packing, or anti-analysis techniques.

### Excessive NOP Instructions

Functions with many `nop` instructions may contain alignment padding or obfuscated code:

```sql
-- Functions with more than 5 NOPs
SELECT f.name, COUNT(*) as nop_count 
FROM instructions i 
JOIN funcs f ON i.func_addr = f.address 
WHERE i.mnemonic = 'nop' 
GROUP BY i.func_addr 
HAVING nop_count > 5 
ORDER BY nop_count DESC;
```

**Sources:** [examples/example_instructions.cpp:97-106]()

### Unbalanced Stack Operations

Functions with mismatched push/pop ratios may indicate obfuscation or stack manipulation. The query below uses conditional aggregation to calculate the imbalance.

```sql
-- Detect push/pop imbalance
SELECT 
  f.name, 
  SUM(CASE WHEN mnemonic = 'push' THEN 1 ELSE 0 END) as pushes, 
  SUM(CASE WHEN mnemonic = 'pop' THEN 1 ELSE 0 END) as pops 
FROM instructions i 
JOIN funcs f ON i.func_addr = f.address 
GROUP BY i.func_addr 
HAVING pushes > 20 AND ABS(pushes - pops) > 5;
```

**Sources:** [examples/example_instructions.cpp:137-148]()

## Address Resolution in Analysis

When querying instructions by address, IDASQL supports multiple input formats via `resolve_address_value` [src/lib/src/address_resolution.cpp:37-93]().

1.  **Integers:** Direct `ea_t` values [src/lib/src/address_resolution.cpp:52-55]().
2.  **Numeric Strings:** Hex or decimal strings parsed via `strtoull` [src/lib/src/address_resolution.cpp:71-74]().
3.  **Symbol Names:** IDA names (e.g., `main`, `_printf`) resolved via `get_name_ea` [src/lib/src/address_resolution.cpp:76-79]().

**Address Resolution Logic Flow**

```mermaid
graph LR
    subgraph "Input Types"
        INT["SQLITE_INTEGER"]
        STR["SQLITE_TEXT"]
    end

    subgraph "Resolution Logic (address_resolution.cpp)"
        VAL["resolve_address_value()"]
        NUM["parse_numeric_ea_text()"]
        IDA["get_name_ea()"]
    end

    subgraph "Result"
        EA["ea_t (Effective Address)"]
        ERR["SQL Error"]
    end

    INT --> VAL
    STR --> VAL
    VAL --> NUM
    NUM -- "Success" --> EA
    NUM -- "Fail" --> IDA
    IDA -- "Found" --> EA
    IDA -- "Not Found" --> ERR
```

**Sources:** [src/lib/src/address_resolution.cpp:37-93](), [src/lib/src/address_resolution.hpp:20-31]()

## Code Example Walkthrough

The `example_instructions.cpp` file demonstrates a complete workflow using the `idasql::Session` class [examples/example_instructions.cpp:35]().

1.  **Initialize Library:** Call `init_library()` for `idalib` integration [examples/example_instructions.cpp:29]().
2.  **Open Session:** Open the `.i64` database [examples/example_instructions.cpp:36]().
3.  **Find Target:** Use a scalar query to find the largest function [examples/example_instructions.cpp:48]().
4.  **Execute Analysis:** Run mnemonic and jump distribution queries [examples/example_instructions.cpp:57-124]().

**Sources:** [examples/example_instructions.cpp:23-39](), [examples/example_instructions.cpp:48-49]()

---

# Page: Decompiler Integration

# Decompiler Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_decompiler.cpp](examples/example_decompiler.cpp)
- [src/lib/src/decompiler.cpp](src/lib/src/decompiler.cpp)
- [src/lib/src/decompiler.hpp](src/lib/src/decompiler.hpp)

</details>



This page documents IDASQL's integration with the Hex-Rays decompiler, which exposes pseudocode, local variables, and the Abstract Syntax Tree (ctree) through SQL virtual tables. Users can query decompiled output, analyze variable types, and perform automated code mutations like renaming variables or applying types via SQL.

For basic function analysis without decompilation, see [6.2 Function Analysis](). For general instruction-level analysis, see [6.4 Instruction Analysis]().

## Overview

IDASQL provides deep access to Hex-Rays decompiler data through specialized virtual tables and SQL functions. This integration allows bridging the gap between raw binary data and high-level C-like pseudocode.

| Component | Type | Purpose |
|-----------|------|---------|
| `pseudocode` | Virtual Table | Line-by-line access to decompiled code and user comments. |
| `ctree_lvars` | Virtual Table | Local variables, function arguments, and metadata. |
| `ctree` | Virtual Table | Full AST representation (expressions and statements). |
| `ctree_call_args` | Virtual Table | Flattened view of call site arguments. |
| `decompile()` | SQL Function | Returns full decompiled text for a function. |
| `parse_decls()` | SQL Function | Parses C declarations into IDA `tinfo_t` types. |

**Requirements**: These features require a valid Hex-Rays decompiler license for the target architecture. The plugin must be initialized via `init_hexrays()` [src/lib/src/decompiler.cpp:195-203]().

**Sources**: [src/lib/src/decompiler.hpp:8-23](), [examples/example_decompiler.cpp:1-17]()

## Decompiler Architecture

The decompiler integration translates the Hex-Rays `cfunc_t` and `lvar_t` structures into relational rows.

```mermaid
graph TB
    subgraph "SQL Layer"
        Query["SQL Query"]
        SQLite["SQLite Engine"]
    end
    
    subgraph "Virtual Tables"
        PseudoTbl["pseudocode table<br/>line-by-line access"]
        LVarsTbl["ctree_lvars table<br/>variable metadata"]
        CtreeTbl["ctree table<br/>AST Nodes"]
    end
    
    subgraph "IDASQL Decompiler Logic"
        VTableImpl["src/lib/src/decompiler.cpp"]
        MutLoop["Mutation Loop Pattern<br/>Rename/Type Apply"]
    end
    
    subgraph "Hex-Rays SDK"
        HexRaysAPI["decompile_func()"]
        CFunc["cfunc_t Object"]
        Lvars["lvars_t / lvar_t"]
    end
    
    Query --> SQLite
    SQLite --> PseudoTbl
    SQLite --> LVarsTbl
    SQLite --> CtreeTbl
    
    PseudoTbl --> VTableImpl
    LVarsTbl --> VTableImpl
    CtreeTbl --> VTableImpl
    
    VTableImpl --> HexRaysAPI
    HexRaysAPI --> CFunc
    CFunc --> Lvars
    
    MutLoop --> CFunc
    CFunc -- "save_user_lvars()" --> MutLoop
```

**Sources**: [src/lib/src/decompiler.cpp:195-203](), [src/lib/src/decompiler.hpp:112-126](), [src/lib/src/decompiler.hpp:142-175]()

## Local Variables (`ctree_lvars`)

The `ctree_lvars` table provides metadata for all local variables and arguments within a decompiled function.

### Schema Highlights
| Column | Type | Description |
|--------|------|-------------|
| `func_addr` | INTEGER | Address of the function [src/lib/src/decompiler.hpp:114]() |
| `idx` | INTEGER | Variable index in `lvars_t` [src/lib/src/decompiler.hpp:115]() |
| `name` | TEXT | Variable name [src/lib/src/decompiler.hpp:116]() |
| `type` | TEXT | C-style type string [src/lib/src/decompiler.hpp:117]() |
| `is_arg` | BOOLEAN | 1 if the variable is a parameter [src/lib/src/decompiler.hpp:120]() |
| `stkoff` | INTEGER | Stack offset if applicable [src/lib/src/decompiler.hpp:124]() |

### Example: Finding Common Types
```sql
SELECT type, COUNT(*) as count
FROM ctree_lvars
WHERE type != ''
GROUP BY type
ORDER BY count DESC
LIMIT 15;
```

**Sources**: [src/lib/src/decompiler.hpp:113-126](), [examples/example_decompiler.cpp:115-128]()

## Pseudocode and Comments

The `pseudocode` table provides line-by-line text and associates lines with addresses (`ea`) and user comments.

### Mutation Loop: Renaming Variables
IDASQL supports a "Mutation Loop" pattern where users can rename variables or change types by interacting with the decompiler's `lvars_t` [src/lib/src/decompiler.hpp:129-140]().

```mermaid
sequenceDiagram
    participant SQL as SQL Engine
    participant IDASQL as idasql::decompiler
    participant HR as Hex-Rays SDK
    
    SQL->>IDASQL: UPDATE ctree_lvars SET name = 'new_name' WHERE idx = 5
    IDASQL->>HR: decompile_func(ea)
    HR-->>IDASQL: cfunc_t
    IDASQL->>IDASQL: Find lvar at index 5
    IDASQL->>HR: rename_lvar(v, 'new_name')
    IDASQL->>HR: save_user_lvars()
    IDASQL->>IDASQL: invalidate_decompiler_cache(ea)
    IDASQL-->>SQL: Success/Failure Result
```

**Sources**: [src/lib/src/decompiler.cpp:205-211](), [src/lib/src/decompiler.hpp:129-140]()

## The Ctree AST (`ctree`)

The `ctree` table exposes the internal Abstract Syntax Tree of the decompiled function. This is useful for complex analysis like finding all `malloc` calls where the size is a constant.

### AST Structure
The table uses `item_id` and `parent_id` to represent the tree structure. Each row corresponds to a `citem_t` [src/lib/src/decompiler.hpp:142-175]().

| Column | Description |
|--------|-------------|
| `op_name` | The operation (e.g., `cit_if`, `cot_call`, `cot_var`) [src/lib/src/decompiler.hpp:148]() |
| `ea` | Address associated with this AST node [src/lib/src/decompiler.hpp:149]() |
| `num_value` | Numeric value for constants [src/lib/src/decompiler.hpp:157]() |
| `var_name` | Name if the node is a variable access [src/lib/src/decompiler.hpp:161]() |

### Example: Finding Constants in Calls
```sql
SELECT 
    c.func_addr, 
    c.var_name as callee, 
    a.arg_num_value as size
FROM ctree c
JOIN ctree_call_args a ON c.item_id = a.call_item_id
WHERE c.op_name = 'cot_call' 
  AND c.var_name = 'malloc'
  AND a.arg_num_value > 1000;
```

**Sources**: [src/lib/src/decompiler.hpp:142-175](), [src/lib/src/decompiler.hpp:204-222]()

## Advanced Type Manipulation

IDASQL provides helper functions to apply types directly to call sites or parse C declarations.

### `apply_callee_tinfo_at`
Applies an explicit function signature to a call instruction [src/lib/src/decompiler.hpp:63]().

### `parse_callee_decl`
Parses a string like `int __stdcall my_func(char *buf)` into a `tinfo_t` object [src/lib/src/decompiler.cpp:213-231]().

**Sources**: [src/lib/src/decompiler.cpp:213-231](), [src/lib/src/decompiler.hpp:63-72]()

## Orphan Comments

When code is re-decompiled, some user comments may lose their anchors. IDASQL tracks these as "Orphan Comments" [src/lib/src/decompiler.hpp:96-102]().

- **Table**: `orphan_comments`
- **Utility**: Helps recovery of lost analysis notes after changing function signatures or types.
- **Implementation**: Uses `user_cmts_t` maps to compare comment states before and after decompiler actions [src/lib/src/decompiler.cpp:147-172]().

**Sources**: [src/lib/src/decompiler.cpp:147-172](), [src/lib/src/decompiler.hpp:96-110]()

---

# Page: Custom Virtual Tables

# Custom Virtual Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_breakpoints.cpp](examples/example_breakpoints.cpp)
- [src/lib/include/idasql/vtable.hpp](src/lib/include/idasql/vtable.hpp)
- [src/lib/include/idasql/vtable_policy.hpp](src/lib/include/idasql/vtable_policy.hpp)

</details>



This document explains how to create and register custom virtual tables to expose additional data sources beyond the built-in tables. Custom virtual tables allow you to extend IDASQL's query capabilities by mapping your own data structures, algorithms, or computed results into SQL-queryable tables using the `idasql::table`, `idasql::cached_table`, and `idasql::generator_table` patterns.

For information about the built-in virtual tables (funcs, strings, xrefs, etc.), see [SQL Tables & Functions](#8.1). For general query examples using built-in tables, see [Basic Database Operations](#6.1).

**Sources:** [src/lib/include/idasql/vtable.hpp:1-40](), [examples/example_custom_vtable.cpp:1-144]()

---

## Overview

Custom virtual tables in IDASQL use the `libxsql` fluent API to define table schemas and row accessors. The system provides three primary builder patterns through the `idasql` namespace:

1.  **Index-based Tables (`idasql::table`)**: Best for IDA's indexed access (e.g., `getn_func(i)`).
2.  **Cached Tables (`idasql::cached_table<T>`)**: Best for enumeration-based data where the cache is scoped to the query duration.
3.  **Generator Tables (`idasql::generator_table<T>`)**: Best for expensive full scans that require lazy, streaming evaluation without materializing a full cache.

**Sources:** [src/lib/include/idasql/vtable.hpp:16-39](), [src/lib/include/idasql/vtable.hpp:102-127]()

---

## Architecture

```mermaid
graph TB
    subgraph "User Code"
        CustomDef["Custom VTableDef / CachedTableDef<br/>make_user_functions_table()"]
        RowAccessor["Row Accessor Lambdas<br/>[](const RowData& r) -> value"]
    end
    
    subgraph "IDASQL Library (src/lib/include/idasql/)"
        TableBuilder["idasql::table() / cached_table()<br/>Fluent Builder API"]
        VTableDef["idasql::VTableDef / CachedTableDef<br/>Table Definition"]
        RegisterFn["idasql::register_vtable() / register_cached_vtable()<br/>Module Registration"]
        CreateFn["idasql::create_vtable()<br/>Table Instantiation"]
    end
    
    subgraph "libxsql Layer (external/libxsql/)"
        VTableModule["xsql::vtable_module<br/>SQLite Module"]
        VTableInstance["xsql::vtable<br/>Query Executor"]
        CachedCursor["xsql::CachedCursor<br/>Cache Manager"]
    end
    
    subgraph "SQLite Engine"
        SQLiteCore["sqlite3 Core"]
        QueryPlanner["Query Planner"]
    end
    
    subgraph "Data Source"
        IDASDK["IDA SDK APIs<br/>get_func_qty()<br/>getn_func()"]
        CustomData["Custom Data Structures"]
    end
    
    CustomDef --> TableBuilder
    TableBuilder --> VTableDef
    VTableDef --> RegisterFn
    RegisterFn --> VTableModule
    
    VTableDef --> CreateFn
    CreateFn --> VTableInstance
    
    VTableModule --> SQLiteCore
    VTableInstance --> QueryPlanner
    
    QueryPlanner --> VTableInstance
    VTableInstance --> CachedCursor
    CachedCursor --> RowAccessor
    
    RowAccessor --> IDASDK
    RowAccessor --> CustomData
```

**Custom Virtual Table Architecture**

The diagram shows the flow from user-defined table definitions through the IDASQL and libxsql layers to SQLite. The system supports different table types (`VTableDef`, `CachedTableDef`, `GeneratorTableDef`) which all utilize the same underlying SQLite module registration pattern.

**Sources:** [src/lib/include/idasql/vtable.hpp:47-129](), [examples/example_custom_vtable.cpp:25-55]()

---

## Table Definition Patterns

### 1. Index-based Tables
Used when the underlying data source supports fast random access by index.

```cpp
auto funcs_table = idasql::table("funcs")
    .count([]() { return get_func_qty(); })
    .column_int64("address", [](size_t i) { return getn_func(i)->start_ea; })
    .build();
```
**Sources:** [src/lib/include/idasql/vtable.hpp:18-21]()

### 2. Cached Tables
Used for data that must be enumerated (e.g., cross-references). The cache is built at the start of the query and freed immediately after.

```cpp
auto xrefs_table = idasql::cached_table<XrefInfo>("xrefs")
    .estimate_rows([]() { return get_func_qty() * 10; })
    .cache_builder([](auto& cache) { /* populate vector */ })
    .column_int64("from_ea", [](const XrefInfo& r) { return r.from_ea; })
    .build();
```
**Sources:** [src/lib/include/idasql/vtable.hpp:25-31]()

### 3. Generator Tables
Used for streaming data lazily. This avoids high memory usage for large data sets (e.g., decompilation trees).

```cpp
auto ctree_table = idasql::generator_table<CtreeItem>("ctree")
    .generator([]() { return std::make_unique<CtreeGenerator>(); })
    .column_int64("func_addr", [](const CtreeItem& r) { return r.func_addr; })
    .build();
```
**Sources:** [src/lib/include/idasql/vtable.hpp:34-39]()

---

## Column Definition Macros

IDASQL provides convenience macros to define columns with type-safe accessors:

| Macro | SQLite Type | C++ Return Type |
|--------|-------------|-----------------|
| `COLUMN_INT(name, getter)` | `INTEGER` | `int` |
| `COLUMN_INT64(name, getter)` | `INTEGER` | `int64_t` |
| `COLUMN_DOUBLE(name, getter)` | `REAL` | `double` |
| `COLUMN_TEXT(name, getter)` | `TEXT` | `std::string` |

**Sources:** [src/lib/include/idasql/vtable.hpp:135-146]()

---

## Policy and Configuration

Virtual tables can be configured using `idasql::policy`. Policies control behaviors like caching and undo-point creation.

| Policy | Values | Description |
|--------|--------|-------------|
| `cache` | `off`, `session`, `persistent` | Controls result caching duration. |
| `undo` | `off`, `row`, `statement` | Controls how IDA undo points are created for modifications. |

Policies can be passed during table creation:
`CREATE VIRTUAL TABLE funcs USING ida_funcs(cache=off)`

Or set globally:
`SELECT idasql_config('cache', 'session')`

**Sources:** [src/lib/include/idasql/vtable_policy.hpp:37-47](), [src/lib/include/idasql/vtable_policy.hpp:72-116](), [src/lib/include/idasql/vtable_policy.hpp:124-186]()

---

## Registration Workflow

```mermaid
sequenceDiagram
    participant UserCode as "User Code"
    participant Session as "idasql::Session"
    participant RegFn as "idasql::register_vtable()"
    participant SQLite as "sqlite3*"
    
    UserCode->>UserCode: "Define VTableDef<br/>make_user_functions_table()"
    UserCode->>Session: "session.open(db_path)"
    
    UserCode->>Session: "session.handle()"
    Session-->>UserCode: "sqlite3* db"
    
    UserCode->>RegFn: "register_vtable(db, 'mod_name', &def)"
    RegFn->>SQLite: "sqlite3_create_module()"
    
    UserCode->>Session: "session.query('CREATE VIRTUAL TABLE...')"
    Session->>SQLite: "xConnect() / xCreate()"
    
    UserCode->>Session: "session.query('SELECT...')"
    SQLite->>UserCode: "Invoke Accessor Lambdas"
```

**Custom Virtual Table Registration and Query Flow**

The registration process involves passing a pointer to the static `VTableDef` (or `CachedTableDef`) to `register_vtable`. This registers a module name that can then be used in standard `CREATE VIRTUAL TABLE` SQL statements.

**Sources:** [src/lib/include/idasql/vtable.hpp:66-67](), [examples/example_custom_vtable.cpp:82-88]()

---

## Complete Example: Breakpoint Interaction

The `breakpoints` table is a built-in example of a table that supports full CRUD (Create, Read, Update, Delete) operations. Custom tables can similarly implement `INSERT`, `UPDATE`, and `DELETE` by providing the appropriate handlers in the builder.

```cpp
// Querying the table
auto existing = session.query("SELECT address, type_name FROM breakpoints");

// Inserting into the table
session.query("INSERT INTO breakpoints (address) VALUES (0x401000)");

// Updating the table
session.query("UPDATE breakpoints SET enabled = 0 WHERE address = 0x401000");

// Deleting from the table
session.query("DELETE FROM breakpoints WHERE address = 0x401000");
```

**Sources:** [examples/example_breakpoints.cpp:57-61](), [examples/example_breakpoints.cpp:95-97](), [examples/example_breakpoints.cpp:133-135](), [examples/example_breakpoints.cpp:153-155]()

---

## Best Practices

### 1. Lifecycle Management
The `VTableDef` or `CachedTableDef` must be `static` or otherwise persist for the entire lifetime of the database connection, as SQLite holds a pointer to these definitions.

### 2. Result Caching
Use `CachedTableDef` for complex data structures where calculating the size or iterating multiple times is expensive. This ensures the data is fetched once per query.

### 3. Error Handling
Inside accessors, ensure that invalid IDA addresses or null pointers are handled gracefully (e.g., returning `BADADDR` or empty strings).

**Sources:** [src/lib/include/idasql/vtable.hpp:23-25](), [examples/example_custom_vtable.cpp:35-53]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [src/lib/src/entities_dbg.cpp](src/lib/src/entities_dbg.cpp)

</details>



This section provides guidance for developers contributing to or extending IDASQL. It covers the build system architecture, continuous integration pipeline, testing infrastructure, and repository organization.

For instructions on building IDASQL for end-user deployment, see [Building from Source](#2.2). For extending IDASQL with custom virtual tables, see [Custom Virtual Tables](#6.6).

---

## Overview

IDASQL uses CMake as its build system, with multi-platform support for Linux, macOS, and Windows [CMakeLists.txt:1-5](). The project is structured as a header-only core library with separate executable targets for the CLI and IDA plugin. Continuous integration runs on GitHub Actions, performing automated builds and tests across all supported platforms before packaging releases [.github/workflows/build.yml:18-125]().

**Sources:** [CMakeLists.txt:1-20](), [.github/workflows/build.yml:1-125]()

---

## Development Workflow

```mermaid
graph TB
    DEV["Developer"]
    CLONE["git clone + submodule init"]
    SETUP["Set IDASDK environment"]
    CMAKE["cmake -B build"]
    BUILD["cmake --build build"]
    TEST["ctest --test-dir build"]
    COMMIT["git commit + push"]
    
    subgraph "Local Development"
        CLONE --> SETUP
        SETUP --> CMAKE
        CMAKE --> BUILD
        BUILD --> TEST
        TEST --> COMMIT
    end
    
    subgraph "CI/CD Automation"
        COMMIT --> GHA["GitHub Actions Trigger"]
        GHA --> BUILD_JOBS["build-linux<br/>build-macos<br/>build-windows"]
        BUILD_JOBS --> ARTIFACTS["Build Artifacts<br/>plugin-*, cli-*"]
        ARTIFACTS --> TAG_CHECK{"Tag Push?"}
        TAG_CHECK -->|refs/tags/v*| RELEASE["publish-release job"]
        TAG_CHECK -->|No| DONE["Build Complete"]
        RELEASE --> ZIP["Create release zips"]
        ZIP --> GH_RELEASE["GitHub Release"]
    end
    
    DEV --> CLONE
```

**Figure 1: Complete Development and Release Workflow**

The typical development cycle involves cloning the repository, configuring the build with CMake, and building the targets. Upon pushing commits, GitHub Actions automatically builds across all platforms [.github/workflows/build.yml:4-9](). Tagged releases trigger automated packaging and deployment [.github/workflows/build.yml:126-193]().

**Sources:** [CMakeLists.txt:1-13](), [.github/workflows/build.yml:3-16](), [.github/workflows/build.yml:126-193]()

---

## Build System Architecture

### CMake Configuration

The root `CMakeLists.txt` defines the project structure and build options:

| Component | CMake Target | Output Location | Description |
|-----------|--------------|-----------------|-------------|
| Core Library | Header-only | `src/lib/include` | Header-only IDA API wrappers [CMakeLists.txt:78]() |
| CLI Executable | `idasql` | `build/bin/` | Standalone command-line tool [CMakeLists.txt:16]() |
| IDA Plugin | `idasql` | `${IDASDK}/src/bin/plugins/` | In-process IDA plugin [.github/workflows/build.yml:45]() |
| MCP Server | `fastmcpp_core` | Linked into plugin | Optional MCP support [CMakeLists.txt:110]() |

**Sources:** [CMakeLists.txt:16-19](), [CMakeLists.txt:78](), [CMakeLists.txt:110](), [.github/workflows/build.yml:45]()

### Build Options

```mermaid
graph LR
    CMAKE_CONFIG["cmake -B build"]
    
    subgraph "CMake Options"
        BUILD_TYPE["-DCMAKE_BUILD_TYPE=Release"]
        MCP_SUPPORT["-DIDASQL_WITH_MCP=ON"]
        BUILD_EXAMPLES["-DIDASQL_BUILD_EXAMPLES=ON"]
    end
    
    subgraph "Environment Variables"
        IDASDK_ENV["IDASDK=path/to/ida-sdk"]
    end
    
    subgraph "Dependency Resolution"
        LIBXSQL["xsql::xsql target"]
        FASTMCPP["fastmcpp_core target"]
        IDA_CMAKE["ida_cmake"]
    end
    
    CMAKE_CONFIG --> BUILD_TYPE
    CMAKE_CONFIG --> MCP_SUPPORT
    CMAKE_CONFIG --> BUILD_EXAMPLES
    
    IDASDK_ENV --> CMAKE_CONFIG
    
    MCP_SUPPORT --> FASTMCPP
    CMAKE_CONFIG --> LIBXSQL
    CMAKE_CONFIG --> IDA_CMAKE
```

**Figure 2: CMake Configuration and Options**

The build system supports the following configuration options:

- **`IDASQL_WITH_MCP`**: Build with MCP server support via `fastmcpp` (default: ON) [CMakeLists.txt:84]().
- **`IDASQL_BUILD_EXAMPLES`**: Build IDASQL example programs as integration tests (default: ON) [CMakeLists.txt:147]().
- **`XSQL_WITH_THINCLIENT`**: Enables HTTP server support in the underlying `libxsql` [CMakeLists.txt:49]().

**Sources:** [CMakeLists.txt:49-52](), [CMakeLists.txt:84-115](), [CMakeLists.txt:147-150]()

### Dependency Resolution Strategy

```mermaid
graph TB
    START["CMake Configure"]
    
    subgraph "libxsql Resolution"
        CHECK_TARGET{"TARGET xsql::xsql?"}
        CHECK_SIBLING{"Sibling ../libxsql?"}
        FETCH_GH["FetchContent from GitHub"]
        
        ADD_SIBLING["add_subdirectory ../libxsql"]
    end
    
    subgraph "IDA SDK"
        FETCH_IDA_CMAKE["FetchContent ida-cmake"]
        BOOTSTRAP["include bootstrap.cmake"]
        FIND_SDK["find_package idasdk REQUIRED"]
    end
    
    START --> CHECK_TARGET
    CHECK_TARGET -->|Yes| FETCH_IDA_CMAKE
    CHECK_TARGET -->|No| CHECK_SIBLING
    CHECK_SIBLING -->|Yes| ADD_SIBLING
    CHECK_SIBLING -->|No| FETCH_GH
    
    ADD_SIBLING --> FETCH_IDA_CMAKE
    FETCH_GH --> FETCH_IDA_CMAKE
    
    FETCH_IDA_CMAKE --> BOOTSTRAP
    BOOTSTRAP --> FIND_SDK
```

**Figure 3: Dependency Resolution Logic**

The build system resolves dependencies in the following order:

1. **libxsql**: Checks for an existing target, then a sibling directory, and finally fetches from GitHub via `FetchContent` [CMakeLists.txt:58-74]().
2. **IDA SDK**: Bootstraps using `ida-cmake` (fetched from GitHub) to find the IDA SDK installation [CMakeLists.txt:26-35]().
3. **fastmcpp**: Fetched automatically if `IDASQL_WITH_MCP` is enabled [CMakeLists.txt:99-103]().

**Sources:** [CMakeLists.txt:26-35](), [CMakeLists.txt:58-74](), [CMakeLists.txt:99-103]()

### Version Synchronization

The project maintains a single source of truth for versioning in `src/common/idasql_version.hpp` [CMakeLists.txt:121](). The CMake script parses this file to:
1. Set `TOOL_VERSION_MAJOR/MINOR/PATCH` variables [CMakeLists.txt:123-128]().
2. Generate the `ida-plugin.json` manifest used by IDA Pro [CMakeLists.txt:138-141]().
3. Apply `VERSIONINFO` resources to Windows binaries [CMakeLists.txt:133]().

**Sources:** [CMakeLists.txt:118-141]()

---

## CI/CD Pipeline

### GitHub Actions Jobs

The `.github/workflows/build.yml` workflow defines the following jobs:

| Job Name | Runner | Purpose | Artifacts |
|----------|--------|---------|-----------|
| `build-linux` | ubuntu-latest | Build CLI and plugin for Linux | `plugin-linux`, `cli-linux` |
| `build-macos` | macos-latest | Build CLI and plugin for macOS | `plugin-macos`, `cli-macos` |
| `build-windows` | windows-latest | Build CLI and plugin for Windows | `plugin-windows`, `cli-windows` |
| `publish-release` | ubuntu-latest | Package and publish release | Release zips |

**Sources:** [.github/workflows/build.yml:19-125](), [.github/workflows/build.yml:126-193]()

### Build Job Structure

Each platform-specific build job follows the same pattern:
1. Checkout repository and recursive submodules [.github/workflows/build.yml:25-29]().
2. Clone IDA SDK from `HexRaysSA/ida-sdk` [.github/workflows/build.yml:32]().
3. Configure and build using CMake in `Release` mode [.github/workflows/build.yml:35-38]().
4. Upload artifacts (plugin and CLI binaries) [.github/workflows/build.yml:40-52]().

**Sources:** [.github/workflows/build.yml:22-53]()

### Release Automation

The `publish-release` job triggers on tag pushes (e.g., `v1.0.0`) [.github/workflows/build.yml:128](). It aggregates binaries from all platforms, organizes them into a standard directory structure, and creates two primary ZIP archives: `idasql_plugin-{tag}.zip` and `idasql_cli-{tag}.zip` [.github/workflows/build.yml:174-182](). These are then uploaded to a GitHub Release [.github/workflows/build.yml:184-192]().

**Sources:** [.github/workflows/build.yml:126-193]()

---

## Repository Configuration

### Directory Structure

```
idasql/
├── CMakeLists.txt             # Root build configuration
├── CMakePresets.json          # Standard build presets [CMakePresets.json:1-15]
├── src/
│   ├── include/               # Public headers
│   ├── lib/                   # Core library implementation
│   │   ├── include/           # Internal headers [CMakeLists.txt:78]
│   │   └── src/               # Virtual table definitions [src/lib/src/entities_dbg.cpp:96]
│   ├── cli/                   # CLI tool source
│   ├── plugin/                # IDA plugin source
│   └── common/                # Shared versioning and utils [CMakeLists.txt:121]
├── examples/                  # Integration tests/examples [CMakeLists.txt:149]
└── .github/workflows/         # CI/CD pipeline [build.yml:1-193]
```

**Sources:** [CMakeLists.txt:77-78](), [CMakeLists.txt:121](), [CMakeLists.txt:144-149](), [CMakePresets.json:1-15]()

---

## Next Steps

For detailed information on specific development topics, see:

- [Build System](#7.1) — Detailed CMake configuration and FetchContent management.
- [CI/CD Pipeline](#7.2) — GitHub Actions workflows and release automation.
- [Testing](#7.3) — Integration tests and the `examples/` directory harness.
- [Repository Configuration](#7.4) — Workspace settings and Git configuration.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/cli/CMakeLists.txt](src/cli/CMakeLists.txt)
- [src/common/idasql_commands.hpp](src/common/idasql_commands.hpp)
- [src/lib/CMakeLists.txt](src/lib/CMakeLists.txt)
- [src/plugin/CMakeLists.txt](src/plugin/CMakeLists.txt)

</details>



This document describes the CMake-based build system used to compile IDASQL's components across multiple platforms. It covers the project structure, dependency resolution via `FetchContent`, build targets, configuration options, and the version synchronization mechanism.

## CMake Project Structure

IDASQL uses a modular CMake configuration. The root `CMakeLists.txt` coordinates the overall build, handles dependency management, and synchronizes version information across the project.

```mermaid
graph TB
    ROOT["CMakeLists.txt<br/>Root Project<br/>C++20"]
    
    subgraph "Dependency Management (FetchContent)"
        IDA_CMAKE["ida-cmake<br/>Bootstrapping Framework"]
        LIBXSQL["libxsql<br/>Virtual Table Framework"]
        FASTMCPP["fastmcpp<br/>MCP Server Support"]
        HTTPLIB["cpp-httplib<br/>HTTP Server Support"]
    end
    
    subgraph "Source Targets"
        LIB_IDA["src/lib/CMakeLists.txt<br/>libidasql (Static)"]
        CLI_IDA["src/cli/CMakeLists.txt<br/>idasql (CLI/idalib)"]
        PLUGIN_IDA["src/plugin/CMakeLists.txt<br/>idasql (IDA Plugin)"]
    end
    
    subgraph "External Integration"
        SDK["IDA SDK<br/>idasdk::plugin, idasdk::idalib"]
    end

    ROOT --> IDA_CMAKE
    ROOT --> LIBXSQL
    ROOT --> FASTMCPP
    ROOT --> HTTPLIB
    
    ROOT --> LIB_IDA
    ROOT --> CLI_IDA
    ROOT --> PLUGIN_IDA
    
    LIB_IDA --> SDK
    CLI_IDA --> SDK
    PLUGIN_IDA --> SDK
```

**Sources:** [CMakeLists.txt:1-5]() | [src/CMakeLists.txt:1-15]()

## Dependency Management

IDASQL uses CMake's `FetchContent` module to manage external dependencies, ensuring a consistent build environment without requiring manual installation of libraries.

### IDA SDK & ida-cmake
The project bootstraps the IDA SDK integration using `ida-cmake`. It fetches `ida-cmake` directly from GitHub to decouple the build system from specific SDK submodule pins [CMakeLists.txt:25-31]().
- **Bootstrap**: The system includes `bootstrap.cmake` to find the SDK [CMakeLists.txt:34-35]().
- **Global Visibility**: Imported targets like `idasdk::plugin` and `idasdk::idalib` are made globally visible so examples and tests can link against them [CMakeLists.txt:39-43]().

### Core Dependencies
| Dependency | Purpose | Integration Method |
|------------|---------|--------------------|
| **libxsql** | SQLite virtual table framework | Fetched from `0xeb/libxsql.git` [CMakeLists.txt:68-73]() |
| **fastmcpp** | Model Context Protocol (MCP) support | Fetched from `0xeb/fastmcpp.git` [CMakeLists.txt:99-103]() |
| **cpp-httplib** | REST API and HTTP server | Fetched from `yhirose/cpp-httplib.git` [src/cli/CMakeLists.txt:85-91]() |

**Sources:** [CMakeLists.txt:12-74]() | [src/cli/CMakeLists.txt:82-93]()

## Version Synchronization

To prevent version drift between the C++ code, Windows resources, and the IDA plugin manifest, the build system uses `src/common/idasql_version.hpp` as the single source of truth.

1. **Header Parsing**: The root `CMakeLists.txt` reads the version header and extracts `MAJOR`, `MINOR`, and `PATCH` values using regex [CMakeLists.txt:121-131]().
2. **Resource Generation**: It includes `versioninfo.cmake` to generate Windows `VS_VERSION_INFO` resources [CMakeLists.txt:133]().
3. **Manifest Configuration**: It uses `configure_file` to generate the `ida-plugin.json` manifest from a template, injecting the parsed version numbers [CMakeLists.txt:138-141]().

**Sources:** [CMakeLists.txt:118-141]()

## Build Targets

### 1. libidasql (Static Library)
The core logic resides in a static library target named `idasql` (output as `libidasql`).
- **Files**: Includes all domain logic from `src/lib/src/` (e.g., `code_funcs.cpp`, `memory_bytes.cpp`) [src/lib/CMakeLists.txt:3-48]().
- **Precompiled Headers**: Uses `src/ida_headers.hpp` to speed up compilation [src/lib/CMakeLists.txt:76]().
- **Definitions**: Sets `USE_IDA_SDK` and `IDALIB_IMPL` [src/lib/CMakeLists.txt:62-83]().

### 2. idasql CLI
A standalone executable built using `ida_add_idalib` [src/cli/CMakeLists.txt:5]().
- **Output Name**: Set to `idasql` and placed in the IDA binary directory (`${IDABIN}`) to allow headless operation [src/cli/CMakeLists.txt:19-26]().
- **Features**: Links against `fastmcpp_core` if `IDASQL_WITH_MCP` is enabled [src/cli/CMakeLists.txt:62-73]().

### 3. idasql Plugin
The IDA Pro GUI plugin built using `ida_add_plugin` [src/plugin/CMakeLists.txt:5]().
- **Manifest**: A `POST_BUILD` command copies the generated `ida-plugin.json` next to the binary [src/plugin/CMakeLists.txt:16-19]().
- **Threading**: Configured with `USE_DANGEROUS_FUNCTIONS` and `USE_STANDARD_FILE_FUNCTIONS` to allow standard C++ library usage alongside IDA APIs [src/plugin/CMakeLists.txt:36-39]().

### 4. Examples
Example programs serve as integration tests for the library API. They are added via the `add_idasql_example` helper function [examples/CMakeLists.txt:35-63]().

**Sources:** [src/lib/CMakeLists.txt:1-83]() | [src/cli/CMakeLists.txt:1-96]() | [src/plugin/CMakeLists.txt:1-103]() | [examples/CMakeLists.txt:1-76]()

## Platform-Specific Settings

### Windows (MSVC)
- **UTF-8 Support**: CLI includes `idasql.manifest` for Windows 10 1903+ UTF-8 support [src/cli/CMakeLists.txt:29-33]().
- **Big Objects**: Large translation units (common in SQL/IDA integration) use `/bigobj` [src/lib/CMakeLists.txt:66]().
- **Debugger**: Sets `VS_DEBUGGER_ENVIRONMENT` to include `${IDABIN}` in the `PATH` for debugging [src/cli/CMakeLists.txt:44-47]().

### macOS & Linux
- **RPATH**: Configures `INSTALL_RPATH` to look in the executable directory or `$ORIGIN` so the IDA runtime libraries can be found [src/cli/CMakeLists.txt:49-59]().

**Sources:** [src/cli/CMakeLists.txt:42-59]() | [src/lib/CMakeLists.txt:65-71]()

## Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `IDASQL_WITH_MCP` | `ON` | Build with MCP server support via `fastmcpp` [CMakeLists.txt:84](). |
| `IDASQL_BUILD_CLI` | `ON` | Build the standalone `idasql` CLI tool [src/CMakeLists.txt:7](). |
| `IDASQL_BUILD_PLUGIN` | `ON` | Build the IDA Pro plugin [src/CMakeLists.txt:13](). |
| `IDASQL_BUILD_EXAMPLES` | `ON` | Build the example programs in `examples/` [CMakeLists.txt:147](). |

**Sources:** [CMakeLists.txt:84-150]() | [src/CMakeLists.txt:7-13]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.vscode/settings.json](.vscode/settings.json)
- [CMakePresets.json](CMakePresets.json)
- [src/lib/src/entities_dbg.cpp](src/lib/src/entities_dbg.cpp)

</details>



## Purpose and Scope

This document describes the continuous integration and deployment infrastructure for IDASQL. It covers the GitHub Actions workflows that automatically build and release the project across Linux, macOS, and Windows platforms. The pipeline is designed to produce both the IDA Pro plugin and the standalone CLI tool for all supported architectures.

## Overview

The CI/CD pipeline is defined in [.github/workflows/build.yml:1-193](). It orchestrates multi-platform builds and automated releases using GitHub Actions. The workflow runs on every push to any branch, pull requests, and tag creation, ensuring code quality and enabling seamless distribution.

### Workflow Orchestration

The following diagram illustrates the data flow from code triggers to final release assets.

**CI/CD Data Flow**

```mermaid
graph TB
    subgraph "Workflow Triggers [.github/workflows/build.yml:3-9]"
        PUSH["push: branches **"]
        TAG["push: tags v* or V*"]
        PR["pull_request: branches **"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "Parallel Build Jobs"
        BUILD_LINUX["build-linux<br/>ubuntu-latest"]
        BUILD_MACOS["build-macos<br/>macos-latest"]
        BUILD_WINDOWS["build-windows<br/>windows-latest"]
    end
    
    subgraph "Artifact Packaging [.github/workflows/build.yml:40-125]"
        PLUGIN_LINUX["plugin-linux<br/>idasql.so"]
        PLUGIN_MACOS["plugin-macos<br/>idasql.dylib"]
        PLUGIN_WINDOWS["plugin-windows<br/>idasql.dll"]
        CLI_LINUX["cli-linux<br/>idasql"]
        CLI_MACOS["cli-macos<br/>idasql"]
        CLI_WINDOWS["cli-windows<br/>idasql.exe"]
    end
    
    subgraph "Release Job [.github/workflows/build.yml:126-193]"
        PUBLISH["publish-release<br/>if: startsWith(github.ref, 'refs/tags/')"]
        PLUGIN_ZIP["idasql_plugin-version.zip"]
        CLI_ZIP["idasql_cli-version.zip"]
        GITHUB_RELEASE["GitHub Release"]
    end
    
    PUSH --> BUILD_LINUX & BUILD_MACOS & BUILD_WINDOWS
    TAG --> BUILD_LINUX & BUILD_MACOS & BUILD_WINDOWS
    
    BUILD_LINUX --> PLUGIN_LINUX & CLI_LINUX
    BUILD_MACOS --> PLUGIN_MACOS & CLI_MACOS
    BUILD_WINDOWS --> PLUGIN_WINDOWS & CLI_WINDOWS
    
    PLUGIN_LINUX & PLUGIN_MACOS & PLUGIN_WINDOWS --> PUBLISH
    CLI_LINUX & CLI_MACOS & CLI_WINDOWS --> PUBLISH
    
    PUBLISH --> PLUGIN_ZIP & CLI_ZIP --> GITHUB_RELEASE
```

**Sources:** [.github/workflows/build.yml:1-193]()

## Workflow Configuration

### Triggers and Concurrency

The workflow responds to pushes, pull requests, and manual dispatches [.github/workflows/build.yml:3-9](). To optimize resources, the `concurrency` group `ci-${{ github.ref }}` ensures that only one workflow runs per branch at a time, canceling in-progress runs when new commits are pushed [.github/workflows/build.yml:14-16]().

### Permissions

The workflow requires `contents: write` permission [.github/workflows/build.yml:11-12](). This is necessary for the `publish-release` job to upload binary assets to the GitHub Release page using `softprops/action-gh-release@v2` [.github/workflows/build.yml:185-193]().

**Sources:** [.github/workflows/build.yml:3-16](), [.github/workflows/build.yml:185-193]()

## Build Jobs

### Platform Build Matrix

IDASQL builds on three platforms in parallel. Each job follows a standardized sequence: checkout, dependency resolution, CMake configuration, and artifact upload.

| Job Name | Runner | Compiler/Generator | Output Artifacts |
| :--- | :--- | :--- | :--- |
| `build-linux` | `ubuntu-latest` | Default (GCC/Clang) | `plugin-linux`, `cli-linux` |
| `build-macos` | `macos-latest` | Default (Clang) | `plugin-macos`, `cli-macos` |
| `build-windows` | `windows-latest` | MSVC (via CMake) | `plugin-windows`, `cli-windows` |

**Sources:** [.github/workflows/build.yml:19-125]()

### Build Environment and Dependencies

Each build job configures an `IDASDK` environment variable pointing to `${{ github.workspace }}/ida-sdk` [.github/workflows/build.yml:22-23](). 

The build process performs the following setup:
1. **Checkout**: Fetches the source code [.github/workflows/build.yml:25-26]().
2. **Submodules**: Recursively initializes submodules to fetch `libxsql` and `libagents` [.github/workflows/build.yml:28-29]().
3. **IDA SDK**: Performs a shallow clone of the official IDA SDK repository [.github/workflows/build.yml:31-32]().

**Sources:** [.github/workflows/build.yml:22-32](), [.github/workflows/build.yml:57-67](), [.github/workflows/build.yml:92-104]()

### CMake Configuration

The pipeline uses standard CMake commands to configure and build the project. On all platforms, `IDASQL_BUILD_EXAMPLES` is enabled to ensure the library API is validated against example code [.github/workflows/build.yml:35]().

*   **Linux/macOS**: Uses `cmake -B build -DCMAKE_BUILD_TYPE=Release` [.github/workflows/build.yml:35]().
*   **Windows**: Uses `cmake -B build` (defaulting to the generator defined in `CMakePresets.json` if available, or the system default) [.github/workflows/build.yml:107]().

The actual build is triggered via `cmake --build build --config Release` [.github/workflows/build.yml:38](), which targets the `Release` configuration.

**Sources:** [.github/workflows/build.yml:34-39](), [.github/workflows/build.yml:69-74](), [.github/workflows/build.yml:106-110](), [CMakePresets.json:3-13]()

## Release Automation

### Publication Logic

The `publish-release` job is conditional and only runs when a tag starting with `v` or `V` is pushed [.github/workflows/build.yml:128](). It depends on the successful completion of all three platform build jobs [.github/workflows/build.yml:129]().

### Artifact Assembly

The release job downloads artifacts from the previous steps and organizes them into a structured directory layout before compression.

**Release Preparation Mapping**

| Source Artifact | Source File | Destination Path |
| :--- | :--- | :--- |
| `plugin-*` | `idasql.dll` / `.so` / `.dylib` | `release/plugin/` |
| `plugin-*` | `ida-plugin.json` | `release/plugin/` |
| `cli-windows` | `idasql.exe` | `release/cli/windows/` |
| `cli-linux` | `idasql` | `release/cli/linux/` |
| `cli-macos` | `idasql` | `release/cli/macos/` |

**Sources:** [.github/workflows/build.yml:135-173]()

### Packaging and Distribution

The job creates two primary distribution ZIP files:
1.  **Plugin Zip**: `idasql_plugin-${{ github.ref_name }}.zip` containing all platform-specific plugin binaries and the `ida-plugin.json` manifest [.github/workflows/build.yml:174-178]().
2.  **CLI Zip**: `idasql_cli-${{ github.ref_name }}.zip` containing the CLI binaries for Windows, Linux, and macOS organized by folder [.github/workflows/build.yml:179-183]().

These files are then uploaded to the GitHub Release, and release notes are automatically generated from the commit history [.github/workflows/build.yml:184-193]().

**Sources:** [.github/workflows/build.yml:174-193]()

## Build System Integration

The CI/CD pipeline relies on the `CMakePresets.json` and root `CMakeLists.txt` for consistent build behavior.

### CMake Presets

The repository includes a `Release` configure preset for Windows (Visual Studio 17 2022) which sets the `CMAKE_BUILD_TYPE` to `Release` and the binary directory to `${sourceDir}/build` [CMakePresets.json:3-13]().

### Output Paths

The CI pipeline expects binaries to be located in specific subdirectories of the IDA SDK's `bin` folder, which is where the build system places them:
*   **Plugins**: `${{ env.IDASDK }}/src/bin/plugins/` [.github/workflows/build.yml:45-46]().
*   **CLI**: `${{ env.IDASDK }}/src/bin/` [.github/workflows/build.yml:52]().

**Sources:** [CMakePresets.json:1-15](), [.github/workflows/build.yml:40-53]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/example_basic.cpp](examples/example_basic.cpp)
- [examples/example_custom_vtable.cpp](examples/example_custom_vtable.cpp)
- [examples/example_grep_entities.cpp](examples/example_grep_entities.cpp)
- [examples/example_grep_search.cpp](examples/example_grep_search.cpp)
- [examples/example_plugin_style.cpp](examples/example_plugin_style.cpp)
- [src/lib/include/idasql/idasql.hpp](src/lib/include/idasql/idasql.hpp)

</details>



This page documents IDASQL's test infrastructure, which leverages both unit tests via GoogleTest and integration tests via a suite of example programs. The testing environment validates the core library's virtual table implementations and API surface against IDA Pro databases.

## Test Infrastructure Overview

IDASQL employs a dual-layered testing strategy:
1.  **GoogleTest Suite**: Located in the `tests/` directory, these focus on component-level validation and SQL engine correctness.
2.  **Example Harness**: Located in the `examples/` directory, these serve as functional integration tests that demonstrate and verify the IDASQL library API (`Session`, `QueryEngine`, and free functions) in real-world scenarios.

### Examples as Integration Tests

The `examples/` directory contains standalone programs that utilize `idalib` to run headlessly. These programs are built as part of the standard development workflow and verify that the library can successfully open databases, execute complex queries, and process results.

| Example Program | Primary Test Focus | Key API Entities |
|:---|:---|:---|
| `example_basic` | Basic session lifecycle and scalar queries | `idasql::Session` [examples/example_basic.cpp:45](), `session.scalar` [examples/example_basic.cpp:61]() |
| `example_plugin_style` | Global free-function API and QueryEngine | `idasql::query` [examples/example_plugin_style.cpp:36](), `idasql::QueryEngine` [examples/example_plugin_style.cpp:55]() |
| `example_custom_vtable` | Virtual table registration and fluent API | `idasql::VTableDef` [examples/example_custom_vtable.cpp:38](), `db.register_table` [examples/example_custom_vtable.cpp:105]() |
| `example_grep_search` | Pattern matching and pagination | `grep` table [examples/example_grep_search.cpp:49](), `LIMIT/OFFSET` [examples/example_grep_search.cpp:76]() |

**Sources:** [examples/CMakeLists.txt:65-75](), [examples/example_basic.cpp:9-17](), [examples/example_plugin_style.cpp:9-21]()

---

## Integration Test Build Configuration

The examples are integrated into the CMake build system via the `add_idasql_example` helper function [examples/CMakeLists.txt:35-63]().

### Build and Execution Flow

```mermaid
graph TB
    subgraph "Source Space"
        ExCpp["examples/*.cpp<br/>Example Source"]
        LibHpp["idasql.hpp<br/>Library Headers"]
    end
    
    subgraph "Build System (CMake)"
        AddEx["add_idasql_example()<br/>Function"]
        IdaAdd["ida_add_idalib()<br/>Target Creation"]
        LinkLib["target_link_libraries()<br/>Link idasql & xsql"]
    end
    
    subgraph "Binary Space"
        ExExe["example_basic.exe<br/>Headless IDA Executable"]
        IdaLibBin["idalib.dll/so/dylib<br/>IDA Engine"]
    end

    ExCpp --> AddEx
    LibHpp --> AddEx
    AddEx --> IdaAdd
    IdaAdd --> LinkLib
    LinkLib --> ExExe
    ExExe -.->|"loads"| IdaLibBin
```

**Sources:** [examples/CMakeLists.txt:35-41](), [src/lib/include/idasql/idasql.hpp:9-19]()

### Platform-Specific Execution
Because these tests run headlessly using `idalib`, the system must be able to locate the IDA binaries at runtime.

*   **Windows**: The `PATH` must include the IDA SDK/binary directory [examples/CMakeLists.txt:10-11]().
*   **Linux/macOS**: `LD_LIBRARY_PATH` or `RPATH` settings are required to link against the IDA engine [examples/CMakeLists.txt:12](), [examples/CMakeLists.txt:53-62]().

---

## Key Testing Patterns

### 1. Session Lifecycle Testing
The `example_basic.cpp` program tests the `idasql::Session` class, which manages the IDA database lifecycle in standalone applications.

*   **Initialization**: Calls `init_library()` to prepare the IDA engine [examples/example_basic.cpp:39]().
*   **Database Attachment**: Uses `session.open(argv[1])` to load an `.i64` or `.idb` file [examples/example_basic.cpp:48]().
*   **Data Verification**: Runs scalar counts against `funcs` and `segments` to ensure the virtual tables are populated [examples/example_basic.cpp:61-65]().

**Sources:** [examples/example_basic.cpp:39-65]()

### 2. Plugin-Style API Testing
The `example_plugin_style.cpp` program simulates the environment of an IDA plugin where the database is already open.

*   **Free Functions**: Tests `idasql::query()` and `idasql::scalar()` which use a global internal engine [examples/example_plugin_style.cpp:36-43]().
*   **QueryEngine**: Validates that `idasql::QueryEngine` can be instantiated and used independently for grouped queries [examples/example_plugin_style.cpp:55-64]().

**Sources:** [examples/example_plugin_style.cpp:28-84]()

### 3. Custom Virtual Table Verification
The `example_custom_vtable.cpp` serves as a test for the extensibility of the system.

*   **Fluent API**: Uses `idasql::table()` and `column_*` lambdas to define a schema [examples/example_custom_vtable.cpp:39-64]().
*   **Registration**: Accesses the underlying `xsql::Database` from the `QueryEngine` to register new modules [examples/example_custom_vtable.cpp:95-106]().
*   **Join Logic**: Verifies that custom tables can be joined with built-in tables like `xrefs` [examples/example_custom_vtable.cpp:148-156]().

**Sources:** [examples/example_custom_vtable.cpp:38-65](), [examples/example_custom_vtable.cpp:105-156]()

---

## CI/CD Integration

The automated testing pipeline (documented in [CI/CD Pipeline](#7.2)) executes these tests across multiple platforms.

### Test Execution Environment

```mermaid
graph LR
    subgraph "CI Environment"
        Runner["GitHub Actions Runner"]
        IDASDK["IDA SDK"]
    end

    subgraph "Test Process"
        Init["init_library()"]
        Session["idasql::Session"]
        QE["QueryEngine"]
        VTable["Virtual Tables"]
    end

    Runner -->|"-DCMAKE_BUILD_TYPE=Release"| Init
    Init --> Session
    Session --> QE
    QE --> VTable
    VTable -->| "SQL Results" | Runner
```

**Sources:** [.github/workflows/build.yml:155-168](), [examples/example_basic.cpp:39-51]()

### SDK Conflict Workaround
A critical step in the test build process involves renaming the IDA SDK's `regex.h` to `ida_regex.h` to prevent collisions with the C++ Standard Library's `<regex>` header, which is used by IDASQL's dependencies [.github/workflows/build.yml:149-153]().

---

## Running the Example Tests Manually

To run the integration tests locally:

1.  **Build**:
    ```bash
    cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
    cmake --build build --target example_basic
    ```
2.  **Execute**:
    *   **Windows**:
        ```powershell
        $env:PATH="$env:IDASDK\bin;$env:PATH"
        .\build\Release\example_basic.exe path\to\test_db.i64
        ```
    *   **Linux**:
        ```bash
        LD_LIBRARY_PATH=$IDASDK/src/bin ./build/example_basic path/to/test_db.i64
        ```

**Sources:** [examples/CMakeLists.txt:6-12]()

---

# Page: Repository Configuration

# Repository Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This page documents the repository-level configuration files that control environment consistency, version control behavior, and IDE integration for IDASQL. These configurations ensure that line endings remain consistent across platforms (Windows, macOS, Linux), build artifacts are correctly excluded, and the development environment is optimized for C++ development within Visual Studio Code.

## Configuration Files Overview

The repository utilizes several dot-files to manage the development lifecycle and maintain repository hygiene:

| Configuration File | Purpose | Key Responsibilities |
|-------------------|---------|---------------------|
| `.gitattributes` | Line ending normalization | Enforces LF line endings for text and identifies binary formats. |
| `.gitignore` | Version control exclusions | Filters build artifacts, IDE metadata, and temporary files. |
| `.vscode/settings.json` | IDE Workspace Settings | Configures file visibility, search exclusions, and watcher behavior. |
| `LICENSE` | Legal Configuration | Defines the Mozilla Public License 2.0 terms for the codebase. |

**Sources:** [.gitattributes:1-34](), [.gitignore:1-57](), [.vscode/settings.json:1-37](), [LICENSE:1-184]()

## Line Ending and Attribute Configuration

The `.gitattributes` file is configured to enforce a "Unix-style" line ending policy (LF) across all platforms. This is critical for IDASQL because it integrates with shell scripts and cross-platform build tools where CRLF characters can cause execution failures.

### Normalization Policy
The repository uses auto-detection for text files, forcing them to LF in the index:
- `* text=auto eol=lf` [.gitattributes:2]()

### Explicit File Type Mapping
Specific extensions are explicitly mapped to ensure Git treats them as text or binary, regardless of content heuristic:

| Category | File Patterns | Attribute |
|----------|---------------|-----------|
| **Source Code** | `*.cpp`, `*.hpp`, `*.h`, `*.c`, `*.py`, `*.sh` | `text eol=lf` [.gitattributes:4-13]() |
| **Build/Config** | `*.cmake`, `CMakeLists.txt`, `*.json`, `*.md` | `text eol=lf` [.gitattributes:8-14]() |
| **Binaries** | `*.exe`, `*.dll`, `*.so`, `*.dylib`, `*.lib`, `*.a` | `binary` [.gitattributes:16-21]() |
| **IDA Specific** | `*.i64`, `*.idb`, `*.til` | `binary` [.gitattributes:24-26]() |

### Export Management
The file `AGENTS.md` is marked with `export-ignore` [.gitattributes:33](). This prevents the file from being included in `git archive` distributions, keeping internal agent guidance separate from public release packages.

**Sources:** [.gitattributes:1-34]()

## Ignore Patterns and Exclusions

The `.gitignore` file prevents local environment noise and build outputs from being committed. It is organized by functional category.

### Build and Cache Artifacts
IDASQL uses CMake, which generates significant metadata. The following patterns isolate these:
- `_build*/` and `build*/` [.gitignore:1,9]()
- `**/sqlite3.build/*` (Specific to libxsql dependency) [.gitignore:8]()
- `CMakeCache.txt`, `CMakeFiles/`, `Makefile` [.gitignore:37-40]()

### IDE and Tooling Metadata
- **Visual Studio:** `.vs/`, `*.vcxproj`, `*.sln`, `*.suo` [.gitignore:12,42-46]()
- **VS Code:** `.vscode/*` (except `settings.json`) [.gitignore:13-14]()
- **Claude/AI:** `.claude/` and generated prompt headers `src/common/idasql_agent_prompt.hpp` [.gitignore:6,10]()

### Compiled Binaries and IDA Data
While `*.i64` files are typically ignored, the configuration specifically notes they are kept for testing purposes [.gitignore:29](), while other IDA components like `*.id0`, `*.nam`, and `*.til` are excluded [.gitignore:30-34]().

**Sources:** [.gitignore:1-57]()

## VS Code Workspace Configuration

The `.vscode/settings.json` file optimizes the editor experience by hiding internal build folders and dependency internals from the UI and search index.

### File Visibility and Search
The configuration aggressively excludes build and dependency directories to improve performance and reduce clutter:

```mermaid
graph TD
    subgraph "VS Code Settings [.vscode/settings.json]"
        FE["files.exclude"]
        SE["search.exclude"]
        WE["files.watcherExclude"]
    end

    subgraph "Excluded Entities"
        BUILD["build* / out"]
        DEPS["_deps"]
        EXT_DEPS["external/libagents/external"]
        IDE_META[".vs / .cache"]
    end

    FE --> BUILD
    FE --> DEPS
    FE --> IDE_META
    
    SE --> BUILD
    SE --> DEPS
    SE --> EXT_DEPS
    
    WE --> BUILD
    WE --> DEPS
```

### Key Exclusions
- **Dependencies:** `_deps` (CMake FetchContent) and nested `external` folders within submodules are excluded from search to prevent duplicate symbol navigation [.vscode/settings.json:9,26-27]().
- **Build System:** `CMakeFiles`, `CMakeCache.txt`, and platform-specific folders like `x64`, `Debug`, and `Release` are hidden [.vscode/settings.json:7-8,13-15]().
- **File Watcher:** The watcher is disabled for `build` and `_deps` to save CPU cycles on large dependency trees [.vscode/settings.json:31-35]().

**Sources:** [.vscode/settings.json:1-37]()

## Licensing

IDASQL is distributed under the **Mozilla Public License Version 2.0 (MPL-2.0)** [LICENSE:1]().

### Key Implications for Developers
- **Modifications:** Modifications to "Covered Software" (the IDASQL source files) must be made available under the MPL [LICENSE:160-168]().
- **Larger Works:** IDASQL can be combined with other software (e.g., proprietary IDA plugins) to create a "Larger Work" without requiring the larger work to be MPL, provided the IDASQL portions remain compliant [LICENSE:185-190]().
- **Patent Grant:** Contributors provide a royalty-free patent license for their contributions [LICENSE:91-102]().

**Sources:** [LICENSE:1-184]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompts/idasql_agent.md](prompts/idasql_agent.md)

</details>



This page provides comprehensive reference documentation for IDASQL's SQL interface, command-line options, and configuration system. It serves as a quick lookup guide for all tables, functions, flags, and settings available in the system.

For detailed examples of using SQL tables and functions, see [Usage Examples](#6). For AI agent configuration and provider setup, see [AI Agent](#5). For architectural details about how virtual tables work internally, see [Virtual Tables System](#3.2).

## Data Access Model

The following diagram illustrates how SQL queries map to IDA SDK API calls through the virtual table layer:

### SQL to IDA SDK Mapping
```mermaid
graph TB
    subgraph "SQL Layer"
        Query["SQL Query<br/>SELECT, WHERE, JOIN"]
        SQLite["SQLite Engine<br/>Query Parser"]
    end
    
    subgraph "Virtual Table Definitions"
        VT_funcs["funcs table"]
        VT_strings["strings table"]
        VT_xrefs["xrefs table"]
        VT_instructions["instructions table"]
        VT_pseudocode["pseudocode table"]
        VT_blocks["blocks table"]
        VT_types["types table"]
        VT_jump_entities["jump_entities() TVF"]
        VT_segments["segments table"]
        VT_names["names table"]
        VT_imports["imports table"]
        VT_exports["exports table"]
    end
    
    subgraph "IDA SDK APIs"
        API_func["get_func_qty()<br/>getn_func()<br/>get_func_name()"]
        API_str["get_strlist_qty()<br/>get_strlist_item()"]
        API_xref["get_first_cref_from()<br/>get_next_cref_from()<br/>get_first_dref_from()"]
        API_insn["decode_insn()<br/>ua_mnem()<br/>print_operand()"]
        API_hexrays["decompile()<br/>cfunc_t<br/>requires Hex-Rays"]
        API_flowchart["qflow_chart_t<br/>fc.size()"]
        API_til["get_numbered_type()<br/>get_type_by_name()"]
        API_seg["get_segm_qty()<br/>getnseg()"]
        API_name["get_name()<br/>get_nlist_size()"]
        API_import["get_import_module_qty()"]
    end
    
    Query --> SQLite
    SQLite --> VT_funcs
    SQLite --> VT_strings
    SQLite --> VT_xrefs
    SQLite --> VT_instructions
    SQLite --> VT_pseudocode
    SQLite --> VT_blocks
    SQLite --> VT_types
    SQLite --> VT_jump_entities
    SQLite --> VT_segments
    SQLite --> VT_names
    SQLite --> VT_imports
    SQLite --> VT_exports
    
    VT_funcs --> API_func
    VT_strings --> API_str
    VT_xrefs --> API_xref
    VT_instructions --> API_insn
    VT_pseudocode --> API_hexrays
    VT_blocks --> API_flowchart
    VT_types --> API_til
    VT_jump_entities --> API_func
    VT_jump_entities --> API_til
    VT_segments --> API_seg
    VT_names --> API_name
    VT_imports --> API_import
    VT_exports --> API_import
```

**Sources:** [README.md:20-22](), [prompts/idasql_agent.md:16-21]()

## Virtual Tables Reference

IDASQL exposes IDA database contents through SQLite virtual tables. Each table maps to specific IDA SDK APIs and provides constraint pushdown optimization for efficient queries. For a full list of tables, see [SQL Tables & Functions](#8.1).

### Core Tables

| Table Name | Description | Key Columns | Constraint Pushdown |
|------------|-------------|-------------|---------------------|
| `funcs` | Function metadata | `address`, `name`, `size`, `end_ea`, `flags` | `address` (exact match) |
| `segments` | Segment information | `name`, `start_ea`, `end_ea`, `perm`, `class` | `start_ea`, `end_ea` |
| `names` | Named locations | `address`, `name`, `flags` | `address` (exact match) |
| `imports` | Imported functions | `module`, `name`, `address`, `ordinal` | `address`, `module`, `name` |
| `strings` | String literals | `address`, `content`, `length`, `type` | `address` (exact match) |
| `xrefs` | Cross-references | `from_ea`, `to_ea`, `type`, `is_code` | `from_ea`, `to_ea` (exact match) |
| `instructions` | Disassembly | `address`, `mnemonic`, `operand0`, `itype`, `func_addr` | `address`, `func_addr` |
| `blocks` | Basic blocks | `start_ea`, `end_ea`, `func_ea`, `size` | `func_ea` (exact match) |
| `pseudocode` | Decompiled code | `func_addr`, `line_num`, `line` | `func_addr` (exact match) |

**Sources:** [prompts/idasql_agent.md:43-98](), [README.md:22]()

### Address Handling

Everything in a binary has an **address** (`ea_t`). SQL shows these as integers; use `printf('0x%X', address)` for hex display. Address-taking SQL functions accept integer EAs, numeric strings, and global symbol names.

**Sources:** [prompts/idasql_agent.md:26-34]()

## SQL Helper Functions

IDASQL provides custom SQL functions that extend SQLite's capabilities with IDA-specific operations. For a full list, see [SQL Tables & Functions](#8.1).

| Function | Syntax | Description | Return Type |
|----------|--------|-------------|-------------|
| `printf` | `printf(format, ...)` | Format integers as hex addresses | `TEXT` |
| `decompile` | `decompile(ea)` | Decompile function (Primary display surface) | `TEXT` |
| `disasm_at` | `disasm_at(ea)` | Get disassembly for a single EA | `TEXT` |
| `get_ui_context_json` | `get_ui_context_json()` | Get live IDA UI state (plugin only) | `TEXT (JSON)` |

**Sources:** [prompts/idasql_agent.md:27-41](), [prompts/idasql_agent.md:87-92](), [prompts/idasql_agent.md:101-133]()

## Command-Line Interface Overview

The `idasql` CLI provides multiple operation modes and configuration options. Detailed reference is available in [Command-Line Options](#8.2).

### CLI Operation Modes
```mermaid
graph LR
    CLI["idasql executable"]
    
    subgraph "Standalone Mode"
        Single["-q query<br/>Single Query"]
        Interactive["-i<br/>Interactive REPL"]
        Script["-f script.sql<br/>Script Execution"]
    end
    
    subgraph "Server Modes"
        HTTP["--http PORT<br/>REST Server"]
        MCP["--mcp<br/>Model Context Protocol"]
    end
    
    subgraph "Remote Mode"
        RemoteQuery["--remote host:port<br/>Query Remote IDA"]
    end
    
    CLI --> Single
    CLI --> Interactive
    CLI --> Script
    CLI --> HTTP
    CLI --> MCP
    CLI --> RemoteQuery
    
    Single --> IDB[".i64/.idb file<br/>-s database.i64"]
    Interactive --> IDB
    Script --> IDB
    HTTP --> IDB
    MCP --> IDB
```

**Sources:** [README.md:24-28](), [prompts/idasql_agent.md:152-171]()

### Common CLI Patterns

| Task | Command Pattern |
|------|-----------------|
| Single query | `idasql -s DB -q "SQL"` |
| Interactive mode | `idasql -s DB -i` |
| Start HTTP Server | `idasql -s DB --http 8080` |
| Remote query | `idasql --remote HOST:PORT -q "SQL"` |

**Sources:** [prompts/idasql_agent.md:152-171]()

## Configuration System

IDASQL's configuration system manages agent settings, runtime timeouts, and plugin behavior. Detailed reference is available in [Configuration Files](#8.3).

### Configuration Sources
```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>IDASQL_TOKEN<br/>PATH"]
        Netnode["IDA Netnode Storage<br/>PinConfig/autostart"]
        Pragma["SQL PRAGMA<br/>PRAGMA idasql"]
    end
    
    subgraph "Runtime Settings"
        Timeouts["Timeouts<br/>query_timeout_ms"]
        Queue["Queue Limits<br/>max_queue_size"]
        Security["Security<br/>token, enable_idapython"]
    end
    
    EnvVars --> Security
    Netnode --> Timeouts
    Pragma --> RuntimeSettings
```

**Sources:** [README.md:124-151](), [prompts/idasql_agent.md:175-180]()

### Dot Commands

Interactive sessions and the IDA plugin CLI support special dot commands:

| Command | Description |
|---------|-------------|
| `.tables` | List all available virtual tables |
| `.schema` | Show schema for a table |
| `.http` | Start/stop the HTTP server |
| `.mcp` | Start/stop the MCP server |
| `.pin` | Pin/unpin configuration to the IDB |

**Sources:** [README.md:104-122](), [prompts/idasql_agent.md:175-180]()

## Performance & Optimization

### Constraint Pushdown

The virtual table system implements constraint pushdown to avoid full table scans. When `WHERE` clauses filter on indexed columns, the constraints are pushed to the IDA SDK layer.

| Table | Pushdown Columns | Recommendation |
|-------|------------------|----------------|
| `funcs` | `address` | Use `WHERE address = ...` |
| `instructions` | `func_addr`, `address` | Always filter by function or address range |
| `pseudocode` | `func_addr` | Filtering by `func_addr` is mandatory for performance |

**Sources:** [prompts/idasql_agent.md:50-52](), [prompts/idasql_agent.md:93-95]()

---

# Page: SQL Tables & Functions

# SQL Tables & Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakePresets.json](CMakePresets.json)
- [src/common/idasql_version.hpp](src/common/idasql_version.hpp)
- [src/lib/src/decompiler.cpp](src/lib/src/decompiler.cpp)
- [src/lib/src/entities_dbg.cpp](src/lib/src/entities_dbg.cpp)
- [src/lib/src/entities_dbg.hpp](src/lib/src/entities_dbg.hpp)
- [src/lib/src/entities_ext.cpp](src/lib/src/entities_ext.cpp)
- [src/lib/src/entities_search.cpp](src/lib/src/entities_search.cpp)
- [src/lib/src/functions.cpp](src/lib/src/functions.cpp)
- [src/lib/src/ida_compat.hpp](src/lib/src/ida_compat.hpp)
- [src/lib/src/idapython_exec.cpp](src/lib/src/idapython_exec.cpp)
- [src/lib/src/symbols_bookmarks.cpp](src/lib/src/symbols_bookmarks.cpp)
- [src/lib/src/types_bookmarks.cpp](src/lib/src/types_bookmarks.cpp)
- [src/lib/src/ui_context_provider.cpp](src/lib/src/ui_context_provider.cpp)

</details>



This page provides a comprehensive reference for all SQL tables and functions exposed by IDASQL. These tables provide SQL access to IDA Pro database contents through SQLite virtual tables implemented via `libxsql`. 

For information about configuring the AI agent to query these tables using natural language, see [AI Agent](#5). For usage examples and query patterns, see [Usage Examples](#6).

## Architecture Overview

The following diagram shows how SQL queries map to the underlying IDA SDK API layer:

```mermaid
graph TB
    subgraph "SQL Interface Layer"
        Query["SQL Query<br/>(SELECT * FROM funcs)"]
        SQLite["SQLite Engine"]
    end
    
    subgraph "libxsql Virtual Tables"
        VT_Funcs["funcs vtable<br/>xsql::vtable_builder"]
        VT_Strings["strings vtable"]
        VT_Xrefs["xrefs vtable"]
        VT_Instructions["instructions vtable"]
        VT_Other["Other vtables<br/>(segments, imports, etc.)"]
    end
    
    subgraph "IDA SDK API Calls"
        API_GetFuncQty["get_func_qty()"]
        API_GetnFunc["getn_func(n)"]
        API_GetFuncName["get_func_name(ea)"]
        API_GetStrlistQty["get_strlist_qty()"]
        API_XrefCalls["get_first_cref_from()<br/>get_next_cref_from()"]
        API_DecodeInsn["decode_insn(ea)"]
    end
    
    subgraph "IDA Database"
        IDB[(".i64 / .idb file")]
    end
    
    Query --> SQLite
    SQLite --> VT_Funcs
    SQLite --> VT_Strings
    SQLite --> VT_Xrefs
    SQLite --> VT_Instructions
    SQLite --> VT_Other
    
    VT_Funcs --> API_GetFuncQty
    VT_Funcs --> API_GetnFunc
    VT_Funcs --> API_GetFuncName
    VT_Strings --> API_GetStrlistQty
    VT_Xrefs --> API_XrefCalls
    VT_Instructions --> API_DecodeInsn
    
    API_GetFuncQty --> IDB
    API_GetnFunc --> IDB
    API_GetFuncName --> IDB
    API_GetStrlistQty --> IDB
    API_XrefCalls --> IDB
    API_DecodeInsn --> IDB
```

**Sources:** [src/lib/src/functions.cpp:27-32](), [src/lib/src/ida_compat.hpp:71-76]()

The `idasql::Session` class manages the connection and query execution:

```mermaid
graph LR
    subgraph "Client Code"
        Session["idasql::Session"]
        QueryMethod["session.query(sql)"]
        ScalarMethod["session.scalar(sql)"]
    end
    
    subgraph "Result Types"
        QueryResult["xsql::query_result_t<br/>.columns<br/>.rows<br/>.success"]
    end
    
    subgraph "Virtual Table Registry"
        Register["register_all_tables()"]
        FuncsTable["register_funcs_table()"]
        StringsTable["register_strings_table()"]
        XrefsTable["register_xrefs_table()"]
    end
    
    Session --> QueryMethod
    Session --> ScalarMethod
    QueryMethod --> QueryResult
    Session --> Register
    Register --> FuncsTable
    Register --> StringsTable
    Register --> XrefsTable
```

**Sources:** [src/lib/src/symbols_bookmarks.cpp:77-82](), [src/lib/src/types_bookmarks.cpp:105-115]()

## Virtual Tables Reference

All virtual tables are registered when `idasql::Session` is created. Each table maps IDA SDK API calls to SQL-queryable columns with automatic constraint pushdown optimization.

### funcs
Exposes all functions defined in the IDA database.
*   **Columns**: `address` (INTEGER), `name` (TEXT), `size` (INTEGER), `end_ea` (INTEGER), `flags` (INTEGER).
*   **Sources**: [src/lib/src/functions.cpp:212-219]()

### xrefs
Exposes cross-references between code and data locations.
*   **Columns**: `from_ea` (INTEGER), `to_ea` (INTEGER), `type` (INTEGER), `is_code` (INTEGER).
*   **Implementation**: Uses `get_first_cref_from` and `get_next_cref_from` patterns.

### strings
Contains all strings identified in the binary.
*   **Columns**: `address` (INTEGER), `content` (TEXT), `length` (INTEGER), `type` (INTEGER).
*   **Sources**: [src/lib/src/functions.cpp:44-55]() (via rendering logic)

### instructions
Provides disassembly of all instructions.
*   **Columns**: `address` (INTEGER), `mnemonic` (TEXT), `operand0` (TEXT), `operand1` (TEXT), `itype` (INTEGER), `func_addr` (INTEGER).
*   **Sources**: [src/lib/src/functions.cpp:76-102]()

### blocks
Exposes basic blocks (control flow graph nodes).
*   **Columns**: `start_ea` (INTEGER), `end_ea` (INTEGER), `func_ea` (INTEGER), `size` (INTEGER).

### bookmarks
Exposes IDA bookmarks for navigation.
*   **Columns**: `slot` (INTEGER), `address` (INTEGER), `description` (TEXT, RW), `inode` (INTEGER), `folder_path` (TEXT, RW), `full_path` (TEXT).
*   **Sources**: [src/lib/src/symbols_bookmarks.cpp:77-125]()

### local_type_bookmarks
Exposes bookmarks specific to the Local Types window (ordinal-based).
*   **Columns**: `slot` (INTEGER), `ordinal` (INTEGER), `type_name` (TEXT), `description` (TEXT, RW), `inode` (INTEGER), `folder_path` (TEXT, RW).
*   **Sources**: [src/lib/src/types_bookmarks.cpp:105-155]()

### breakpoints
Exposes debugger breakpoints.
*   **Columns**: `address` (INTEGER), `enabled` (INTEGER, RW), `type` (INTEGER, RW), `type_name` (TEXT), `size` (INTEGER, RW), `flags` (INTEGER, RW), `folder_path` (TEXT, RW).
*   **Sources**: [src/lib/src/entities_dbg.cpp:96-182]()

## SQL Functions Reference

IDASQL provides custom SQL scalar functions for common IDA operations.

### disasm
Returns disassembly lines for a given address.
*   **Signature**: `disasm(address [, count])`
*   **Implementation**: Calls `generate_disasm_line` for each head.
*   **Sources**: [src/lib/src/functions.cpp:76-102]()

### disasm_at
Returns the canonical listing line for a head, with optional context.
*   **Signature**: `disasm_at(address [, context_lines])`
*   **Sources**: [src/lib/src/functions.cpp:106-182]()

### disasm_range
Disassembles all heads in an address range.
*   **Signature**: `disasm_range(start, end)`
*   **Sources**: [src/lib/src/functions.cpp:185-200]()

### disasm_func
Disassembles the entire function containing the address.
*   **Signature**: `disasm_func(address)`
*   **Sources**: [src/lib/src/functions.cpp:203-219]()

### load_file_bytes
Loads bytes from a file into the IDB.
*   **Signature**: `load_file_bytes(path, file_offset, address, size [, patchable])`
*   **Sources**: [src/lib/src/functions.cpp:227-229]()

### idapython_snippet
Executes a Python snippet and returns the captured output.
*   **Signature**: `idapython_snippet(code [, sandbox_name])`
*   **Implementation**: Uses `extlang_t::eval_snippet` with a `ScopedCapture` for `ui_msg` events.
*   **Sources**: [src/lib/src/idapython_exec.cpp:213-230]()

### decompile
Decompiles a function and returns the pseudocode as text.
*   **Signature**: `decompile(address)`
*   **Sources**: [src/lib/src/decompiler.cpp:195-203]()

### parse_decls
Parses C declarations and returns a JSON representation of the types.
*   **Signature**: `parse_decls(c_code)`
*   **Sources**: [src/lib/src/decompiler.cpp:213-231]()

## UI Context & Snapshots

The `ui_context` system allows querying the current state of the IDA GUI (active widget, selection, current EA).

```mermaid
graph TD
    subgraph "Python Helper (GUI Thread)"
        AH["_IDASQLCaptureHandler"]
        ACT["activate(ctx)"]
        SNAP["JSON Snapshot"]
    end
    
    subgraph "C++ Provider"
        UCP["ui_context_provider.cpp"]
        CAP["capture_ui_context()"]
    end
    
    CAP -- "execute_sync" --> ACT
    ACT -- "builtins.__idasql_ui_ctx_snapshot_json__" --> SNAP
    SNAP -- "idapython_snippet" --> UCP
```

**Sources**: [src/lib/src/ui_context_provider.cpp:78-180](), [src/lib/src/ui_context_provider.cpp:224-228]()

## Constraint Pushdown Optimization

The `libxsql` library implements constraint pushdown, which means `WHERE` clause filters are pushed down to the IDA SDK API layer before data is fetched. This avoids full table scans and significantly improves query performance.

**Optimized Patterns:**
*   **Address equality**: `WHERE address = 0x401000` (Uses direct lookup).
*   **Address range**: `WHERE address >= 0x401000 AND address < 0x402000`.
*   **Function filter**: `WHERE func_addr = 0x401000` (Filters instructions by function membership).

**Sources**: [src/lib/src/ida_compat.hpp:71-76](), [src/lib/src/symbols_bookmarks.cpp:31-36]()

---

# Page: Command-Line Options

# Command-Line Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/main.cpp](src/cli/main.cpp)
- [src/common/idasql_cli.hpp](src/common/idasql_cli.hpp)
- [src/common/session_handler.hpp](src/common/session_handler.hpp)
- [src/common/sql_script.hpp](src/common/sql_script.hpp)

</details>



## Purpose and Scope

This page provides a comprehensive reference of all command-line options and arguments for the `idasql` CLI tool. The CLI acts as a bridge between standard SQL interfaces and the IDA Pro database, supporting both standalone headless analysis and remote connection to a running IDA instance.

## Operation Modes

The `idasql` CLI operates in two primary modes, determined by the presence of the `--remote` flag. 

| Mode | Trigger | Purpose | Implementation |
|------|---------|---------|-----------------|
| **Standalone Mode** | `-s <file>` | Headless analysis of `.i64`/`.idb` | Uses `idalib` to load the database in a headless IDA instance [src/cli/main.cpp:132-152](). |
| **Remote Mode** | `--remote <host:port>` | Connect to a live IDA session | Connects to the IDA plugin's TCP server using `xsql::thinclient::Client` [src/cli/main.cpp:36](). |

### System Flow: CLI to Code Mapping

The following diagram maps CLI invocation concepts to specific code entities and data flows.

```mermaid
flowchart TD
    subgraph "CLI Entry (main.cpp)"
        START["idasql CLI Invoked"]
        PARSER["Argument Parsing"]
    end

    subgraph "Standalone Backend (idalib)"
        IDALIB_INIT["idalib::init_library()"]
        DB_OPEN["idasql::Database::open()"]
        LOCAL_EXEC["idasql::Database::query()"]
    end

    subgraph "Remote Backend (Thin Client)"
        REMOTE_CONN["xsql::thinclient::Client"]
        AUTH_SEND["Token Authentication"]
        REMOTE_EXEC["Client::query()"]
    end

    subgraph "Execution Layer"
        SESSION["idasql::SessionHandler"]
        CMD_HANDLER["handle_command()"]
        SQL_SCRIPT["run_sql_script()"]
    end

    START --> PARSER
    PARSER -- "-s flag" --> IDALIB_INIT
    IDALIB_INIT --> DB_OPEN
    DB_OPEN --> SESSION
    
    PARSER -- "--remote flag" --> REMOTE_CONN
    REMOTE_CONN --> AUTH_SEND
    AUTH_SEND --> SESSION

    SESSION --> CMD_HANDLER
    CMD_HANDLER -- ".command" --> SESSION
    CMD_HANDLER -- "SQL query" --> SQL_SCRIPT
    SQL_SCRIPT -- "Local" --> LOCAL_EXEC
    SQL_SCRIPT -- "Remote" --> REMOTE_EXEC

    style SESSION fill:#f9f9f9
    style CMD_HANDLER fill:#f9f9f9
```
**Sources:** [src/cli/main.cpp:34-45](), [src/common/session_handler.hpp:31-60](), [src/common/sql_script.hpp:30-47]()

## CLI Flags Reference

### Database and Connection

| Option | Argument | Description |
|--------|----------|-------------|
| `-s`, `--source` | `<path>` | **Standalone only.** Path to the IDA database (`.i64`, `.idb`). |
| `--remote` | `<host:port>` | **Remote only.** Address of the running IDA instance (e.g., `localhost:13337`). |
| `--token` | `<string>` | **Remote only.** Authentication token generated by the IDA plugin. |
| `-w`, `--welcome` | None | Execute the welcome query upon connection [src/common/welcome_query.hpp:12-14](). |

### Execution Modes

| Option | Argument | Description |
|--------|----------|-------------|
| `-q`, `--query` | `<sql>` | Execute a single SQL statement and exit. |
| `-i`, `--interactive` | None | Enter the interactive REPL mode [src/cli/main.cpp:229-231](). |
| `-f`, `--file` | `<path>` | Execute SQL statements from a file [src/common/sql_script.hpp:11-17](). |
| `--prompt` | `<text>` | One-shot natural language query (requires AI agent configuration). |
| `--export` | `<path>` | Export all virtual tables to a SQL file. |
| `--export-tables` | `<list>` | Comma-separated list of specific tables to export. |

### Server and Protocol Options

| Option | Argument | Description |
|--------|----------|-------------|
| `--http` | `[port]` | Start a local HTTP REST server to proxy IDA queries [src/common/http_server.hpp:15-20](). |
| `--mcp` | None | Start a Model Context Protocol (MCP) server for AI agents [src/common/mcp_server.hpp:10-15](). |

**Sources:** [src/cli/main.cpp:34-59](), [src/common/idasql_commands.hpp:20-40]()

## Interactive Dot Commands

When in interactive mode (`-i`), the `SessionHandler` intercepts lines starting with a dot (`.`) to perform meta-operations. These are handled by the `handle_command` function [src/common/idasql_commands.hpp:124-126]().

| Command | Argument | Implementation / Source |
|---------|----------|-------------------------|
| `.tables` | None | Queries `sqlite_master` for table names [src/common/session_handler.hpp:47-49](). |
| `.schema` | `<table>` | Queries `sqlite_master` for the `CREATE TABLE` statement [src/common/session_handler.hpp:50-56](). |
| `.info` | None | Returns database and plugin version info via `PRAGMA database_list` [src/common/session_handler.hpp:57-59](). |
| `.pin` | `<args>` | Manages UI pinning/synchronization [src/common/pin_commands.hpp:15-25](). |
| `.http` | `[port]` | Starts/stops the HTTP server dynamically [src/cli/main.cpp:58](). |
| `.mcp` | None | Starts/stops the MCP server dynamically [src/cli/main.cpp:55-57](). |
| `.quit` / `.exit` | None | Signals the REPL loop to terminate [src/common/idasql_commands.hpp:130-135](). |

**Sources:** [src/common/session_handler.hpp:31-60](), [src/common/idasql_commands.hpp:120-140]()

## Technical Implementation

### Data Flow for CLI Commands

The CLI uses a unified `SessionHandler` to route inputs. The following diagram illustrates the internal processing of a command line.

```mermaid
sequenceDiagram
    participant CLI as main.cpp
    participant SH as SessionHandler
    participant CH as idasql_commands.hpp
    participant DB as Database/Client

    CLI->>SH: process_line(".tables")
    SH->>CH: handle_command(".tables", callbacks)
    CH->>SH: callback: get_tables()
    SH->>DB: query("SELECT name FROM sqlite_master...")
    DB-->>SH: Result JSON/Table
    SH-->>CLI: Formatted String
    
    CLI->>SH: process_line("SELECT * FROM funcs")
    SH->>CH: handle_command("SELECT...", callbacks)
    CH-->>SH: CommandResult::NOT_HANDLED
    SH->>DB: query("SELECT * FROM funcs")
    DB-->>SH: Result JSON/Table
    SH-->>CLI: Formatted String
```
**Sources:** [src/common/session_handler.hpp:72-93](), [src/common/idasql_commands.hpp:124-150]()

### Table Printing Logic

The CLI includes a `TablePrinter` struct that calculates column widths dynamically to ensure readable console output [src/cli/main.cpp:71-75](). It tracks the maximum length of strings in each column and prints a formatted ASCII table [src/cli/main.cpp:98-128]().

### Script Execution

Multiple SQL statements provided via `-f` or piped input are processed by `run_sql_script`. This function splits the input into individual statements and executes them sequentially using the `SqlExecutor` callback [src/common/sql_script.hpp:30-47]().

**Sources:** [src/cli/main.cpp:71-129](), [src/common/sql_script.hpp:11-61]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/http_server.cpp](src/common/http_server.cpp)
- [src/lib/include/idasql/idapython.hpp](src/lib/include/idasql/idapython.hpp)
- [src/lib/include/idasql/runtime_settings.hpp](src/lib/include/idasql/runtime_settings.hpp)
- [src/lib/include/idasql/ui_context_provider.hpp](src/lib/include/idasql/ui_context_provider.hpp)
- [src/lib/src/session.cpp](src/lib/src/session.cpp)

</details>



This page documents all configuration mechanisms in IDASQL, including the agent settings file, environment variables, build-time options, and runtime configuration commands. For command-line options and flags, see [Command-Line Options](#8.2). For AI agent setup instructions, see [Overview & Configuration](#5.1).

## Configuration Overview

IDASQL uses multiple configuration mechanisms depending on the component and use case:

| Configuration Type | Scope | Persistence | Primary Use |
|-------------------|-------|-------------|-------------|
| Agent Settings File | User | Persistent | AI agent provider, BYOK credentials, model selection |
| Environment Variables | System/Session | Session | Build paths (IDASDK), authentication (IDASQL_TOKEN), runtime paths |
| RuntimeSettings | Library | Transient | Timeouts, queue limits, IDAPython enablement |
| Build-Time Options | Binary | Build | Feature flags (AI agent, Hex-Rays), dependency paths |
| Runtime Commands | Session | Transient | Interactive agent configuration (`.agent` commands) |

**Configuration Hierarchy**

```mermaid
graph TB
    User["User"]
    
    subgraph "Persistent Configuration"
        SettingsFile["~/.idasql/agent_settings.json"]
        EnvVars["Environment Variables<br/>IDASDK, IDASQL_TOKEN, PATH"]
    end
    
    subgraph "Build-Time Configuration"
        CMakeOpts["CMake Options<br/>-DIDASQL_WITH_AI_AGENT<br/>-DUSE_HEXRAYS"]
        Binaries["Built Binaries<br/>idasql, idasql_plugin"]
    end
    
    subgraph "Runtime Configuration"
        CLIArgs["CLI Arguments<br/>--agent, --remote, --token"]
        DotCommands[".agent Commands<br/>provider, byok, model"]
        RuntimeSet["RuntimeSettings Class"]
    end
    
    subgraph "Components"
        CLI["idasql CLI"]
        Plugin["idasql_plugin"]
        Session["idasql::Session"]
        Agent["AI Agent"]
    end
    
    User --> SettingsFile
    User --> EnvVars
    User --> CMakeOpts
    User --> CLIArgs
    User --> DotCommands
    
    CMakeOpts --> Binaries
    Binaries --> CLI
    Binaries --> Plugin
    
    EnvVars --> CLI
    EnvVars --> Plugin
    CLIArgs --> CLI
    
    CLI --> Session
    Plugin --> Session
    Session --> Agent
    
    SettingsFile --> Agent
    DotCommands --> Agent
    RuntimeSet --> Session
    
    style SettingsFile fill:#f9f9f9
    style EnvVars fill:#f9f9f9
    style CMakeOpts fill:#f9f9f9
```

**Sources:** [src/lib/include/idasql/runtime_settings.hpp:16-23](), [src/common/http_server.cpp:46-71]()

## RuntimeSettings

The `RuntimeSettings` class [src/lib/include/idasql/runtime_settings.hpp:25-150]() is a thread-safe singleton that manages operational parameters for the SQL engine and the HTTP/MCP servers.

### Configuration Fields
Managed via `RuntimeSettingsSnapshot` [src/lib/include/idasql/runtime_settings.hpp:16-23]():

| Field | Default | Description |
|-------|---------|-------------|
| `query_timeout_ms` | 60,000 | Max time a single SQL query can run before being interrupted. |
| `queue_admission_timeout_ms` | 120,000 | Max time a request can wait in the server queue. |
| `max_queue` | 64 | Maximum number of pending requests in the server queue. |
| `hints_enabled` | `true` | Whether to provide SQL syntax/schema hints in errors. |
| `enable_idapython` | `false` | Whether the `idapython_snippet()` SQL function is active. |

### Usage in Servers
The HTTP server uses these settings dynamically via lambda functions passed to the `xsql::thinclient::http_query_server_config` [src/common/http_server.cpp:54-69](). This ensures that changes made via `PRAGMA idasql` are reflected in the server's behavior without a restart.

### IDAPython Integration
The `enable_idapython` flag controls access to the Python runtime. Before enabling Python-backed SQL functions, the system must call `idasql::idapython::runtime_acquire()` [src/lib/include/idasql/idapython.hpp:28-29]().

**Sources:** [src/lib/include/idasql/runtime_settings.hpp:16-23](), [src/common/http_server.cpp:54-69](), [src/lib/include/idasql/idapython.hpp:28-36]()

## Agent Settings File

The agent settings file stores persistent configuration for the AI agent, including provider selection, BYOK credentials, and model preferences.

**Location:** `~/.idasql/agent_settings.json`

The file is created automatically when agent settings are modified via `.agent` commands in interactive mode or when the agent is first initialized with BYOK configuration.

### File Format

The settings file is a JSON object with the following schema:

```json
{
  "provider": "claude",
  "byok": {
    "enabled": true,
    "type": "anthropic",
    "api_key": "sk-ant-...",
    "model": "claude-sonnet-4-20250514",
    "endpoint": "https://api.anthropic.com"
  }
}
```

### Configuration Fields

| Field | Type | Description | Valid Values |
|-------|------|-------------|--------------|
| `provider` | string | AI provider backend | `"claude"`, `"copilot"` |
| `byok.enabled` | boolean | Enable Bring Your Own Key mode | `true`, `false` |
| `byok.type` | string | API provider type | `"anthropic"`, `"openai"`, `"azure"` |
| `byok.api_key` | string | API authentication key | Provider-specific key format |
| `byok.model` | string | Model identifier | Provider-specific model name |
| `byok.endpoint` | string | API endpoint URL (optional) | Valid HTTP/HTTPS URL |

**Sources:** [src/common/http_server.cpp:60-69]()

## Environment Variables

Environment variables configure build paths, runtime authentication, and system dependencies.

### Runtime Environment

#### IDASQL_TOKEN

**Purpose:** Authentication token for remote server connections.

**Required by:** Plugin (server), CLI (client in `--remote` mode)

The HTTP server implementation [src/common/http_server.cpp:90-103]() consumes this token to secure the `/query` and `/shutdown` endpoints.

#### PATH / LD_LIBRARY_PATH

**Purpose:** Enables runtime loading of IDA SDK libraries.

**Required by:** CLI (Windows/Linux/macOS)

The `Session::open` method [src/lib/src/session.cpp:83-158]() relies on the underlying IDA `open_database` API being available in the process space. If the IDA libraries are not in the system path, the session will fail to initialize.

**Sources:** [src/common/http_server.cpp:100](), [src/lib/src/session.cpp:21-27](), [src/lib/src/session.cpp:152-158]()

## PRAGMA idasql Settings

IDASQL supports runtime configuration via SQLite `PRAGMA` statements. These allow users to inspect and modify `RuntimeSettings` directly through SQL.

| Pragma | Action | Description |
|--------|--------|-------------|
| `PRAGMA idasql_timeout = <ms>` | Set | Updates `query_timeout_ms`. |
| `PRAGMA idasql_max_queue = <n>` | Set | Updates `max_queue` (limit 10,000). |
| `PRAGMA idasql_python = 1\|0` | Set | Enables/Disables IDAPython SQL functions. |
| `PRAGMA idasql_status` | Get | Returns JSON of current runtime settings. |

The status check in the HTTP server [src/common/http_server.cpp:60-69]() uses a snapshot of these settings to report server health.

**Sources:** [src/lib/include/idasql/runtime_settings.hpp:69-105](), [src/common/http_server.cpp:60-69]()

## PinConfig & Autostart

IDASQL uses IDA's `netnode` storage to persist "pinned" configurations within a specific IDB/I64 file. This allows certain settings (like autostarting the HTTP server) to be database-specific.

### Implementation Details
- **Storage:** Data is stored in a `netnode` named `$ idasql`.
- **Autostart:** If a database is "pinned" for HTTP, the plugin will automatically call `IDAHTTPServer::start` [src/common/http_server.cpp:74-84]() upon opening the database.

**Session Lifecycle Association**

```mermaid
graph LR
    subgraph "Session::open"
        OpenDB["open_database()"]
        WaitAA["idasql_auto_wait()"]
        BuildStrings["build_strlist()"]
    end
    
    subgraph "Netnode Storage"
        CheckPin["Check '$ idasql' netnode"]
        LoadPin["Load PinConfig"]
    end
    
    subgraph "Server Startup"
        StartHTTP["IDAHTTPServer::start()"]
    end
    
    OpenDB --> WaitAA
    WaitAA --> BuildStrings
    BuildStrings --> CheckPin
    CheckPin -->|Pinned| LoadPin
    LoadPin --> StartHTTP
```

**Sources:** [src/lib/src/session.cpp:161-184](), [src/common/http_server.cpp:74-84]()

## UI Context Provider

The UI Context system [src/lib/include/idasql/ui_context_provider.hpp]() provides configuration regarding the current IDA GUI state.

- `initialize_capture_helper()` [src/lib/include/idasql/ui_context_provider.hpp:19](): Sets up hooks to track the active window and selection.
- `register_ui_context_sql_functions()` [src/lib/include/idasql/ui_context_provider.hpp:28](): Exposes `get_ui_context()` to SQL, allowing queries to be context-aware (e.g., "Analyze the current function").

**Sources:** [src/lib/include/idasql/ui_context_provider.hpp:10-31]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [prompts/idasql_agent.md](prompts/idasql_agent.md)
- [src/common/http_server.cpp](src/common/http_server.cpp)
- [src/lib/include/idasql/database.hpp](src/lib/include/idasql/database.hpp)
- [src/lib/src/ida_compat.hpp](src/lib/src/ida_compat.hpp)
- [src/lib/src/symbols_bookmarks.cpp](src/lib/src/symbols_bookmarks.cpp)
- [src/lib/src/types_bookmarks.cpp](src/lib/src/types_bookmarks.cpp)
- [src/plugin/main.cpp](src/plugin/main.cpp)

</details>



This glossary defines technical terms, architectural concepts, and domain-specific jargon used within the IDASQL codebase. It serves as a reference for onboarding engineers to understand how IDA Pro concepts map to the SQL interface.

## Core Concepts

### ea_t (Effective Address)
The fundamental unit of location in IDA Pro, representing a 64-bit unsigned integer address. In IDASQL, these are exposed as `address`, `start_ea`, or `from_ea` columns.
*   **Implementation**: Address-taking SQL functions resolve these via `get_name_ea` [prompts/idasql_agent.md:29-33]().
*   **Code Pointers**: `ea_t` is used extensively in row definitions, such as `BookmarkRow::ea` [src/lib/src/symbols_bookmarks.cpp:49-50]().

### Virtual Table (vtable)
A SQLite mechanism that allows C++ code to present external data as a standard SQL table. IDASQL uses `libxsql` to map IDA SDK structures to these tables.
*   **Implementation**: Defined using patterns like `CachedTableDef` or `GeneratorTableDef`.
*   **Code Pointers**: [src/lib/src/symbols_bookmarks.cpp:77-78](), [src/lib/src/types_bookmarks.cpp:110-111]().

### batch_guard_t
An RAII guard used in the IDA Plugin to enable IDA's batch mode. This suppresses GUI dialogs and message boxes, preventing the HTTP/MCP servers from hanging while waiting for user interaction during a query.
*   **Implementation**: Sets the global `batch` variable to `true` and restores it on destruction [src/plugin/main.cpp:102-106]().
*   **Usage**: Wrapped around `engine->query()` calls inside `execute_sync` [src/plugin/main.cpp:119-121]().

---

## Architectural Entities

### QueryEngine
The Tier 1 API component. It provides the SQLite interface to the IDA database without managing the IDA lifecycle. It is the primary entry point for plugins and the CLI.
*   **Role**: Initializes the SQLite environment and registers all virtual tables.
*   **Code Pointers**: `idasql::QueryEngine` class [src/lib/include/idasql/database.hpp:150-153]().

### Session
The Tier 2 API component. Manages the lifecycle of the IDA database (`open_database` and `close`). Because IDA is a singleton, the Session manages *the* active database instance.
*   **Role**: Lifecycle management for standalone tools like the CLI [src/lib/include/idasql/database.hpp:18-22]().

### idasql_plugmod_t
The IDA plugin object that manages the IDASQL lifecycle within the IDA GUI. It hosts the `QueryEngine`, the HTTP server, and the MCP server.
*   **Role**: Bridges IDA's main thread (via `execute_sync`) with background query requests [src/plugin/main.cpp:150-164]().

### Logic to Code Mapping: Query Execution
The following diagram illustrates how a Natural Language intent or SQL string moves through the system to interact with IDA SDK entities.

**Diagram: Query Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User/AI Agent"] -- "Intent: 'Show functions'" --> Agent["LLM / Agent Skills"]
    end

    subgraph "Code Entity Space"
        Agent -- "SQL: SELECT * FROM funcs" --> CLI["idasql_cli.hpp"]
        Agent -- "POST /query" --> HTTP["IDAHTTPServer"]
        
        CLI --> QE["QueryEngine::query()"]
        HTTP --> QE
        
        QE -- "xsql::Database::exec()" --> VTab["Virtual Table (e.g., funcs)"]
        
        subgraph "IDA SDK Integration"
            VTab -- "Enumerate" --> IDASDK["IDA SDK (e.g., get_func)"]
            IDASDK -- "ea_t" --> IDB[".idb / .i64 Database"]
        end
    end
    
    QE -- "QueryResult" --> User
```
**Sources:** [src/lib/include/idasql/database.hpp:165-166](), [src/plugin/main.cpp:166-186](), [src/common/http_server.cpp:88-96](), [README.md:30-38]().

---

## Domain Specific Terms

### Inode
In the context of IDA's `dirtree` (directory tree) system, an inode is a unique identifier for a leaf (e.g., a function or bookmark). In IDASQL, these are often mapped to addresses or ordinals.
*   **Code Pointers**: `BookmarkRow::inode` [src/lib/src/symbols_bookmarks.cpp:57-59]().

### lochist_entry_t
An IDA SDK structure representing an entry in the location history. IDASQL uses this to anchor bookmarks to specific locations or types.
*   **Implementation**: `make_ltype_loc` creates an entry anchored at a local-type ordinal [src/lib/src/types_bookmarks.cpp:22-39]().

### tiplace_t / idaplace_t
IDA SDK "place" classes used to define coordinates in different views (Disassembly vs. Local Types).
*   **Technical Note**: `tiplace_t` virtuals are GUI-side; IDASQL shims these for headless use by cloning templates [src/lib/src/types_bookmarks.cpp:13-17]().

---

## System Components

### HTTP / MCP Servers
IDASQL provides remote access via two protocols:
1.  **HTTP REST**: A standard JSON API for executing queries [src/common/http_server.cpp:18-26]().
2.  **MCP (Model Context Protocol)**: A specialized protocol for AI agents to discover "skills" (tools) [src/plugin/main.cpp:83-85]().

### Mapping: Component Architecture
This diagram bridges the high-level system components to the specific classes implementing them.

**Diagram: System Component Mapping**
```mermaid
graph LR
    subgraph "External Access"
        C1["HTTP Client"] <--> S1["IDAHTTPServer"]
        C2["AI Agent (MCP)"] <--> S2["IDAMCPServer"]
    end

    subgraph "Plugin Lifecycle (main.cpp)"
        S1 --> P["idasql_plugmod_t"]
        S2 --> P
        P --> Q["QueryEngine"]
    end

    subgraph "IDA Runtime"
        Q --> DB["xsql::Database"]
        DB --> VT["VTable (e.g., symbols_bookmarks.cpp)"]
        VT --> SDK["IDA SDK Functions"]
    end
```
**Sources:** [src/plugin/main.cpp:150-164](), [src/common/http_server.cpp:82-83](), [src/lib/include/idasql/database.hpp:209-212]().

---

## Technical Abbreviations
| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **AA** | Auto-Analysis | The background process IDA uses to identify code/data. IDASQL calls `idasql_auto_wait()` to synchronize with this [src/lib/src/ida_compat.hpp:71-76](). |
| **MCP** | Model Context Protocol | Used for AI agent integration [CMakeLists.txt:84-87](). |
| **QE** | Query Engine | The internal shorthand for `idasql::QueryEngine`. |
| **xsql** | Extended SQL | The underlying library (`libxsql`) providing the virtual table framework [CMakeLists.txt:68-74](). |

**Sources:** [src/lib/src/ida_compat.hpp:71-76](), [CMakeLists.txt:84-87](), [src/lib/include/idasql/database.hpp:150-153]().